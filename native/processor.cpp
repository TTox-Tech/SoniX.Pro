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
static_assert(std::atomic<float>::is_always_lock_free);
std::array<std::atomic<float>, 2> peaks{};
void publish_peak(int ch, float value) {
    float old = peaks[ch].load(std::memory_order_relaxed);
    while (old < value && !peaks[ch].compare_exchange_weak(old, value, std::memory_order_relaxed)) {
    }
}

constexpr double pi = 3.141592653589793;
constexpr std::array<int, 10> frequencies{31, 62, 125, 250, 500, 1000, 2000, 4000, 8000, 16000};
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
        z1[ch] = b1 * x - a1 * y + z2[ch];
        z2[ch] = b2 * x - a2 * y;
        return y;
    }
};

struct Processor {
    std::array<float *, EqStart + 10> ports{};
    std::array<Peak, 12> filters{};
    std::vector<std::array<float, 2>> delay;
    size_t cursor = 0;
    double rate, envelope = 0, release, wet_mix = 1;
    explicit Processor(double hz)
        : delay(std::max(1, int(hz * 0.041))), rate(hz), release(std::exp(-1 / (hz * 0.09))) {}
    float value(int port) const { return ports[port] ? *ports[port] : 0.0f; }
    void run(unsigned n) {
        for (int i = 0; i < 10; ++i)
            filters[i].tune(value(EqStart + i), frequencies[i], rate);
        filters[10].tune(value(Bass) * 0.85, 95, rate);
        filters[11].tune(value(Clarity) * 0.7, 3400, rate);
        const double master = std::pow(10.0, value(Master) / 20.0);
        const double width = 1 + value(Width) * 0.08, wet = value(Ambience) * 0.032;
        const double drive = 1 + value(Dynamics) * 0.16;
        const bool dry = value(Dry) > 0.5;
        float maximum[2]{};
        const double step = 1.0 / (0.005 * rate);
        for (unsigned i = 0; i < n; ++i) {
            const float left = ports[Left][i], right = ports[Right][i];
            double x[2] = {left, right};
            for (auto &filter : filters)
                for (int ch = 0; ch < 2; ++ch)
                    x[ch] = filter.sample(ch, x[ch]);
            const double mid = (x[0] + x[1]) * 0.5, side = (x[0] - x[1]) * 0.5 * width;
            x[0] = mid + side;
            x[1] = mid - side;
            const auto tail = delay[cursor];
            for (int ch = 0; ch < 2; ++ch) {
                delay[cursor][ch] = x[ch] + 0.24 * tail[1 - ch];
                x[ch] = (x[ch] + wet * tail[1 - ch]) * master * drive;
            }
            if (++cursor == delay.size())
                cursor = 0;
            envelope = std::max({envelope * release, std::abs(x[0]), std::abs(x[1])});
            const double reduction = 1 / std::max(1.0, envelope / 0.98);
            wet_mix = std::clamp(wet_mix + (dry ? -step : step), 0.0, 1.0);
            for (int ch = 0; ch < 2; ++ch) {
                const double input = ch ? right : left;
                const float output = input + wet_mix * (x[ch] * reduction - input);
                ports[OutLeft + ch][i] = output;
                maximum[ch] = std::max(maximum[ch], std::abs(output));
            }
        }
        publish_peak(0, maximum[0]);
        publish_peak(1, maximum[1]);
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
LV2_SYMBOL_EXPORT const LV2_Descriptor *lv2_descriptor(uint32_t i) {
    return i == 0 ? &descriptor : nullptr;
}
