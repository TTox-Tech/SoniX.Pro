// TTox.Tech · contact@ttox.tech · www.ttox.tech
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <lv2/core/lv2.h>
#include <new>
#include <vector>

namespace {
// The GUI and the filter live in the same process. Publish one peak per channel
// per block. The meter reader consumes peaks without taking the audio thread's lock.
// Slots 0 and 1 hold the output channels, 2 and 3 the input channels.
static_assert(std::atomic<float>::is_always_lock_free);
std::array<std::atomic<float>, 4> peaks{};
// Deepest limiter gain reduction since the last read, as a linear gain (1 means none).
std::atomic<float> reduction_floor{1.0f};
void publish_reduction(float gain) {
    float old = reduction_floor.load(std::memory_order_relaxed);
    while (gain < old && !reduction_floor.compare_exchange_weak(old, gain, std::memory_order_relaxed)) {
    }
}
void publish_peak(int ch, float value) {
    float old = peaks[ch].load(std::memory_order_relaxed);
    while (old < value && !peaks[ch].compare_exchange_weak(old, value, std::memory_order_relaxed)) {
    }
}

constexpr double pi = 3.141592653589793;
enum Port {
    Left,
    Right,
    OutLeft,
    OutRight,
    Dry,
    Master,
    Clarity,
    Ambience,
    Width,
    Dynamics,
    Bass,
    EqStart
};

// Decaying filter and echo states would otherwise sink into subnormal numbers after
// playback stops, which the CPU handles many times slower. Anything this small is silence.
inline double flush(double x) { return std::abs(x) < 1e-20 ? 0.0 : x; }

struct Peak {
    double a1 = 0, a2 = 0, b0 = 1, b1 = 0, b2 = 0;
    std::array<double, 2> z1{}, z2{};
    float gain = 1000;
    void tune(float db, double frequency, double rate) {
        if (db == gain)
            return;
        gain = db;
        const double w = 2 * pi * std::min(frequency, rate * 0.46) / rate;
        const double a = std::pow(10.0, db / 40.0), alpha = std::sin(w) / (2 * 1.35);
        const double norm = 1 / (1 + alpha / a);
        b0 = (1 + alpha * a) * norm;
        b1 = a1 = -2 * std::cos(w) * norm;
        b2 = (1 - alpha * a) * norm;
        a2 = (1 - alpha / a) * norm;
    }
    double sample(int ch, double x) {
        const double y = b0 * x + z1[ch];
        z1[ch] = flush(b1 * x - a1 * y + z2[ch]);
        z2[ch] = flush(b2 * x - a2 * y);
        return y;
    }
};

// Live control changes glide to their targets so a slider move never steps the waveform.
// Gains move per sample; filter gains retune every `Retune` samples. Both settle in about 50 ms.
constexpr unsigned Retune = 16;
constexpr double Ceiling = 0.98;  // sample-peak ceiling of the enhanced path
constexpr double Glide = 0.010;  // one-pole time constant in seconds
constexpr double Lookahead = 0.0015;  // limiter look-ahead in seconds; the enhanced path is this much later
constexpr double Hold = 0.020;  // the limiter keeps its deepest recent gain this long before releasing
constexpr double Release = 0.09;  // limiter release time constant in seconds

unsigned lookahead_frames(double rate) { return std::max(1u, unsigned(std::lround(rate * Lookahead))); }

// Smallest value pushed in the last `length` pushes, in constant time per push.
struct WindowMin {
    std::vector<double> value;
    std::vector<size_t> when;
    size_t head = 0, count = 0, now = 0, length;
    explicit WindowMin(size_t n) : value(n + 1), when(n + 1), length(n) {}
    double push(double v) {
        const size_t size = value.size();
        while (count && value[(head + count - 1) % size] >= v)
            --count;
        value[(head + count) % size] = v;
        when[(head + count) % size] = now;
        ++count;
        if (now - when[head] >= length)
            head = (head + 1) % size, --count;
        ++now;
        return value[head];
    }
};

// Look-ahead peak limiter. The gain needed by each sample is known `lookahead` samples
// before that sample is played, and the gain ramps down over that time as the mean of
// the held gains, so peaks are lowered smoothly instead of being bent at the ceiling.
// Every held gain in the ramp is at or below the gain the delayed sample needs, so the
// sample peak never passes the ceiling.
struct Limiter {
    std::vector<std::array<double, 2>> audio;
    std::vector<double> ramp;
    WindowMin held;
    size_t cursor = 0;
    double gain = 1, sum, release;
    Limiter(double rate)
        : audio(lookahead_frames(rate)), ramp(audio.size(), 1.0),
          held(std::max<size_t>(audio.size(), std::lround(rate * Hold))), sum(double(audio.size())),
          release(std::exp(-1 / (rate * Release))) {}
    // Takes the newest stereo sample, returns the gain for the sample it hands back in `out`.
    double run(const double (&in)[2], double (&out)[2]) {
        const double peak = std::max(std::abs(in[0]), std::abs(in[1]));
        const double need = peak > Ceiling ? Ceiling / peak : 1.0;
        gain = std::min(held.push(need), 1 - (1 - gain) * release);
        sum += gain - ramp[cursor];
        ramp[cursor] = gain;
        audio[cursor] = {in[0], in[1]};
        if (++cursor == audio.size()) {
            cursor = 0;
            sum = 0;  // re-add from scratch once per lap so rounding cannot build up
            for (double g : ramp)
                sum += g;
        }
        out[0] = audio[cursor][0];
        out[1] = audio[cursor][1];  // the oldest sample, `lookahead - 1` frames back
        return sum / double(ramp.size());
    }
};

struct Processor {
    std::array<float *, EqStart + 10> ports{};
    std::array<Peak, 12> filters{};
    std::array<double, 12> filter_db{};
    std::vector<std::array<float, 2>> delay;
    Limiter limiter;
    size_t cursor = 0;
    double rate, wet_mix = 1;
    double master = 1, width = 1, wet = 0, drive = 1, follow, filter_follow;
    bool primed = false;
    explicit Processor(double hz)
        : delay(std::max(1, int(hz * 0.041))), limiter(hz), rate(hz),
          follow(1 - std::exp(-1 / (hz * Glide))), filter_follow(1 - std::exp(-double(Retune) / (hz * Glide))) {}
    float value(int port) const { return ports[port] ? *ports[port] : 0.0f; }
    std::array<double, 12> filter_targets() const {
        std::array<double, 12> target{};
        for (int i = 0; i < 10; ++i)
            target[i] = value(EqStart + i);
        target[10] = value(Bass) * 0.85;
        target[11] = value(Clarity) * 0.7;
        return target;
    }
    void retune(const std::array<double, 12> &target, bool jump) {
        static constexpr std::array<double, 12> centre{31, 62, 125, 250, 500, 1000, 2000, 4000, 8000, 16000, 95, 3400};
        for (int i = 0; i < 12; ++i) {
            double &now = filter_db[i];
            now = jump || std::abs(target[i] - now) < 1e-4 ? target[i] : now + (target[i] - now) * filter_follow;
            filters[i].tune(float(now), centre[i], rate);
        }
    }
    void run(unsigned n) {
        const auto target = filter_targets();
        const double master_to = std::pow(10.0, value(Master) / 20.0);
        const double width_to = 1 + value(Width) * 0.08, wet_to = value(Ambience) * 0.032;
        const double drive_to = 1 + value(Dynamics) * 0.16;
        if (!primed) {
            master = master_to, width = width_to, wet = wet_to, drive = drive_to;
            retune(target, true);
            primed = true;
        }
        const bool dry = value(Dry) > 0.5;
        float maximum[2]{}, received[2]{};
        double deepest = 1;
        const double step = 1.0 / (0.005 * rate);
        for (unsigned i = 0; i < n; ++i) {
            if (i % Retune == 0)
                retune(target, false);
            master += (master_to - master) * follow;
            width += (width_to - width) * follow;
            wet += (wet_to - wet) * follow;
            drive += (drive_to - drive) * follow;
            const float left = ports[Left][i], right = ports[Right][i];
            received[0] = std::max(received[0], std::abs(left));
            received[1] = std::max(received[1], std::abs(right));
            double x[2] = {left, right};
            for (auto &filter : filters)
                for (int ch = 0; ch < 2; ++ch)
                    x[ch] = filter.sample(ch, x[ch]);
            const double mid = (x[0] + x[1]) * 0.5, side = (x[0] - x[1]) * 0.5 * width;
            x[0] = mid + side;
            x[1] = mid - side;
            const auto tail = delay[cursor];
            for (int ch = 0; ch < 2; ++ch) {
                delay[cursor][ch] = float(flush(x[ch] + 0.24 * tail[1 - ch]));
                x[ch] = (x[ch] + wet * tail[1 - ch]) * master * drive;
            }
            if (++cursor == delay.size())
                cursor = 0;
            double late[2];
            const double reduction = limiter.run(x, late);
            if (!dry)
                deepest = std::min(deepest, reduction);
            wet_mix = std::clamp(wet_mix + (dry ? -step : step), 0.0, 1.0);
            for (int ch = 0; ch < 2; ++ch) {
                const double input = ch ? right : left;
                // Bypass plays the input as it arrives; only the enhanced path waits for the limiter.
                const double wet = std::clamp(late[ch] * reduction, -Ceiling, Ceiling);  // guards rounding
                const float output = input + wet_mix * (wet - input);
                ports[OutLeft + ch][i] = output;
                maximum[ch] = std::max(maximum[ch], std::abs(output));
            }
        }
        publish_reduction(float(deepest));
        publish_peak(0, maximum[0]);
        publish_peak(1, maximum[1]);
        publish_peak(2, received[0]);
        publish_peak(3, received[1]);
    }
};
LV2_Handle create(const LV2_Descriptor *, double rate, const char *, const LV2_Feature *const *) {
    try {
        return new Processor(rate);
    } catch (...) {
        return nullptr;
    }
}
void connect(LV2_Handle h, uint32_t i, void *data) {
    auto &ports = static_cast<Processor *>(h)->ports;
    if (i < ports.size())
        ports[i] = static_cast<float *>(data);
}
void process(LV2_Handle h, uint32_t n) { static_cast<Processor *>(h)->run(n); }
void destroy(LV2_Handle h) { delete static_cast<Processor *>(h); }
const LV2_Descriptor descriptor = {"https://www.ttox.tech/sonix/stereo",
                                   create,
                                   connect,
                                   nullptr,
                                   process,
                                   nullptr,
                                   destroy,
                                   nullptr};
} // namespace
extern "C" float sonix_read_peak(unsigned channel) {
    return channel < 2 ? peaks[channel].exchange(0.0f, std::memory_order_relaxed) : 0.0f;
}
extern "C" float sonix_read_input_peak(unsigned channel) {
    return channel < 2 ? peaks[channel + 2].exchange(0.0f, std::memory_order_relaxed) : 0.0f;
}
extern "C" unsigned sonix_latency_frames(double rate) { return lookahead_frames(rate) - 1; }
extern "C" float sonix_read_reduction_db() {
    return -20.0f * std::log10(reduction_floor.exchange(1.0f, std::memory_order_relaxed));
}
LV2_SYMBOL_EXPORT const LV2_Descriptor *lv2_descriptor(uint32_t i) {
    return i == 0 ? &descriptor : nullptr;
}
