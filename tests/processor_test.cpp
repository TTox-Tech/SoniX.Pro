// Verify the exact LV2 interface that the PipeWire graph loads.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <lv2/core/lv2.h>

constexpr int frames = 4800;
using Audio = std::array<std::array<float, frames>, 4>;
Audio render(int control, float value, bool dry = false) {
    Audio audio{};
    std::array<float, 17> settings{};
    settings[control] = value;
    settings[0] = dry;
    const auto *api = lv2_descriptor(0);
    auto instance = api->instantiate(api, 48000, "", nullptr);
    assert(instance);
    for (int i = 0; i < frames; ++i) {
        audio[0][i] = 0.2f * std::sin(i * 0.13f);
        audio[1][i] = 0.08f * std::sin(i * 0.17f);
    }
    for (unsigned i = 0; i < audio.size(); ++i)
        api->connect_port(instance, i, audio[i].data());
    for (unsigned i = 0; i < settings.size(); ++i)
        api->connect_port(instance, i + 4, &settings[i]);
    api->run(instance, frames);
    api->cleanup(instance);
    return audio;
}
int main() {
    for (int control = 2; control <= 6; ++control) {
        auto a = render(control, 8);
        float delta = 0;
        for (int i = 2400; i < frames; ++i) {
            assert(std::isfinite(a[2][i]));
            delta = std::max(delta, std::abs(a[2][i] - a[0][i]));
        }
        assert(delta > 0.001f);
    }
    auto dry = render(1, -12, true);
    for (int i = 480; i < frames; ++i)
        for (int ch = 0; ch < 2; ++ch)
            assert(dry[ch][i] == dry[ch + 2][i]);
    auto hot = render(1, 12);
    for (float x : hot[2])
        assert(std::abs(x) <= 0.98001f);
}
