// Render a stereo float WAV through the SoniX.Pro LV2 processor, block by block, as the live graph does.
// Usage: sonix-render IN.wav OUT.wav [--block N] [[@FRAME:]CONTROL=VALUE ...]
// A control without @FRAME applies from the start; with it, from the first block at or after FRAME.
// TTox.Tech · contact@ttox.tech · www.ttox.tech
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iterator>
#include <lv2/core/lv2.h>
#include <map>
#include <string>
#include <vector>

extern "C" float sonix_read_peak(unsigned channel);
extern "C" float sonix_read_input_peak(unsigned channel);
extern "C" float sonix_read_reduction_db();
extern "C" unsigned sonix_latency_frames(double rate);

namespace {
const std::vector<std::string> controls{"Dry", "Master", "Clarity", "Ambience", "Width", "Dynamics", "Bass",
                                        "EQ0", "EQ1", "EQ2", "EQ3", "EQ4", "EQ5", "EQ6", "EQ7", "EQ8", "EQ9"};

struct Change {
    long frame;
    int control;
    float value;
};

[[noreturn]] void fail(const std::string &message) {
    std::fprintf(stderr, "sonix-render: %s\n", message.c_str());
    std::exit(2);
}

uint32_t u32(const std::vector<char> &b, size_t at) {
    uint32_t v;
    std::memcpy(&v, b.data() + at, 4);
    return v;
}

std::vector<float> read_wav(const char *path, uint32_t &rate) {
    std::ifstream file(path, std::ios::binary);
    std::vector<char> blob((std::istreambuf_iterator<char>(file)), {});
    if (blob.size() < 12 || std::memcmp(blob.data(), "RIFF", 4) || std::memcmp(blob.data() + 8, "WAVE", 4))
        fail("input is not a WAV file");
    std::vector<float> samples;
    bool format = false;
    for (size_t at = 12; at + 8 <= blob.size();) {
        const uint32_t size = u32(blob, at + 4);
        if (at + 8 + size > blob.size())
            fail("truncated WAV chunk");
        if (!std::memcmp(blob.data() + at, "fmt ", 4)) {
            uint16_t tag, channels, bits;
            std::memcpy(&tag, blob.data() + at + 8, 2);
            std::memcpy(&channels, blob.data() + at + 10, 2);
            std::memcpy(&bits, blob.data() + at + 22, 2);
            rate = u32(blob, at + 12);
            if (tag != 3 || channels != 2 || bits != 32)
                fail("expected stereo 32-bit float samples");
            format = true;
        } else if (!std::memcmp(blob.data() + at, "data", 4)) {
            samples.resize(size / 4);
            std::memcpy(samples.data(), blob.data() + at + 8, samples.size() * 4);
        }
        at += 8 + size + (size & 1);
    }
    if (!format)
        fail("missing fmt chunk");
    return samples;
}

void write_wav(const char *path, const std::vector<float> &samples, uint32_t rate) {
    auto put = [](std::string &s, uint32_t v, int bytes) { s.append(reinterpret_cast<char *>(&v), bytes); };
    const uint32_t data = samples.size() * 4;
    std::string out = "RIFF";
    put(out, 4 + 8 + 18 + 8 + 4 + 8 + data, 4);
    out += "WAVEfmt ";
    put(out, 18, 4);
    put(out, 3, 2);
    put(out, 2, 2);
    put(out, rate, 4);
    put(out, rate * 8, 4);
    put(out, 8, 2);
    put(out, 32, 2);
    put(out, 0, 2);
    out += "fact";
    put(out, 4, 4);
    put(out, samples.size() / 2, 4);
    out += "data";
    put(out, data, 4);
    out.append(reinterpret_cast<const char *>(samples.data()), data);
    std::ofstream(path, std::ios::binary).write(out.data(), out.size());
}
} // namespace

int main(int argc, char **argv) {
    if (argc < 3)
        fail("usage: sonix-render IN.wav OUT.wav [--block N] [[@FRAME:]CONTROL=VALUE ...]");
    unsigned block = 256;
    std::vector<Change> changes;
    for (int i = 3; i < argc; ++i) {
        std::string arg = argv[i];
        if (arg == "--block" && i + 1 < argc) {
            block = std::max(1, std::atoi(argv[++i]));
            continue;
        }
        long frame = 0;
        if (arg[0] == '@') {
            const auto colon = arg.find(':');
            if (colon == std::string::npos)
                fail("expected @FRAME:CONTROL=VALUE");
            frame = std::atol(arg.substr(1, colon - 1).c_str());
            arg = arg.substr(colon + 1);
        }
        const auto equals = arg.find('=');
        const auto found = std::find(controls.begin(), controls.end(), arg.substr(0, equals));
        if (equals == std::string::npos || found == controls.end())
            fail("unknown control in " + arg);
        changes.push_back({frame, int(found - controls.begin()), std::stof(arg.substr(equals + 1))});
    }
    uint32_t rate = 0;
    const auto input = read_wav(argv[1], rate);
    const size_t frames = input.size() / 2;
    std::vector<float> output(input.size());
    std::array<float, 17> settings{};
    std::vector<float> in_l(block), in_r(block), out_l(block), out_r(block);

    const auto *api = lv2_descriptor(0);
    auto instance = api->instantiate(api, rate, "", nullptr);
    if (!instance)
        fail("could not instantiate the processor");
    float *audio[4] = {in_l.data(), in_r.data(), out_l.data(), out_r.data()};
    for (unsigned i = 0; i < 4; ++i)
        api->connect_port(instance, i, audio[i]);
    for (unsigned i = 0; i < settings.size(); ++i)
        api->connect_port(instance, i + 4, &settings[i]);
    for (unsigned ch = 0; ch < 2; ++ch) {
        sonix_read_peak(ch);
        sonix_read_input_peak(ch);
    }
    sonix_read_reduction_db();
    for (size_t start = 0; start < frames; start += block) {
        for (const auto &c : changes)
            if (c.frame <= long(start))
                settings[c.control] = c.value;
        const unsigned n = std::min<size_t>(block, frames - start);
        for (unsigned i = 0; i < n; ++i) {
            in_l[i] = input[2 * (start + i)];
            in_r[i] = input[2 * (start + i) + 1];
        }
        api->run(instance, n);
        for (unsigned i = 0; i < n; ++i) {
            output[2 * (start + i)] = out_l[i];
            output[2 * (start + i) + 1] = out_r[i];
        }
    }
    api->cleanup(instance);
    write_wav(argv[2], output, rate);
    const float left = sonix_read_peak(0), right = sonix_read_peak(1);
    const float in_left = sonix_read_input_peak(0), in_right = sonix_read_input_peak(1);
    std::printf("{\"input_peak\": [%.9g, %.9g], \"output_peak\": [%.9g, %.9g], \"reduction_db\": %.9g, \"latency\": %u}\n",
                in_left, in_right, left, right, sonix_read_reduction_db(), sonix_latency_frames(rate));
}
