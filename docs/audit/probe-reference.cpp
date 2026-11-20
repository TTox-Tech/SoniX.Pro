// TTox.Tech · contact@ttox.tech · https://www.ttox.tech
#include "DfxDsp.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <filesystem>

int main(int argc, char** argv)
{
    if (argc != 2) {
        std::fprintf(stderr, "Usage: probe-reference PATH_TO_PRESET\n");
        return 2;
    }

    constexpr int sample_rate = 48000;
    constexpr int frames = 480;
    constexpr int channels = 2;
    constexpr double pi = 3.141592653589793;
    std::array<float, frames * channels> input{};
    for (int frame = 0; frame < frames; ++frame) {
        const float sample = 0.25f * std::sin(2 * pi * 1000 * frame / sample_rate);
        input[channels * frame] = input[channels * frame + 1] = sample;
    }

    DfxDsp engine;
    if (engine.loadPreset(std::filesystem::path(argv[1]).wstring()) != 0 ||
        engine.setSignalFormat(32, channels, sample_rate, 32) != 0) {
        std::fprintf(stderr, "Could not load preset or configure float stereo input\n");
        return 3;
    }
    engine.eqOn(true);
    engine.powerOn(false);

    for (const float gain : {0.0f, -6.0f}) {
        engine.setMasterGain(gain);
        std::array<float, frames * channels> output;
        for (int block = 0; block < 30; ++block) {
            output = input;
            // The facade selects float samples from the negotiated 32-bit format.
            auto* samples = reinterpret_cast<short*>(output.data());
            if (engine.processAudio(samples, samples, frames, 0) != 0) {
                std::fprintf(stderr, "Could not process block %d\n", block);
                return 4;
            }
        }
        float peak = 0.0f;
        for (const float value : output) {
            if (!std::isfinite(value)) {
                std::fprintf(stderr, "Non-finite sample in output\n");
                return 5;
            }
            peak = std::max(peak, std::fabs(value));
        }
        std::printf("power off, EQ enabled, master %.1f dB, output peak %.8f, input peak 0.25\n",
                    gain, peak);
    }
}
