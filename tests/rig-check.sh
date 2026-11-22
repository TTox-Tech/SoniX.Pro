#!/usr/bin/env bash
# Check on the real rig that the live PipeWire engine plays exactly what the offline maths says.
#
# Usage: bash tests/rig-check.sh PRESET.json
#   1. In SoniX.Pro, enable the route to the headphones, set the sound you listened to and export it
#      as PRESET.json. Pause every other app that makes sound.
#   2. Run this script. It prints the offline report for that preset, then plays a 6 s test signal
#      through the live SoniX.Pro sink, records the output device's monitor, and compares the two.
#   3. Paste the whole output back in the thread.
# The recording is digital (the device monitor), so no cable is needed. Needs pw-play, pw-record,
# pw-link, pactl, python-numpy. TTox.Tech · contact@ttox.tech · www.ttox.tech
set -eu
cd "$(dirname "$(realpath "$0")")/.."
preset=${1:?usage: bash tests/rig-check.sh PRESET.json}
make -s all build/sonix-render
echo "== rig: $(uname -r), $(pactl info | sed -n 's/^Server Name: //p'), default $(pactl info | sed -n 's/^Default Sample Specification: //p')"
python3 tests/metrics.py "$preset"

sink=$(python3 -c 'import json,os,pathlib;p=pathlib.Path(os.getenv("XDG_STATE_HOME") or pathlib.Path.home()/".local/state")/"sonix-pro"/"route.json";print(json.loads(p.read_text())["sink"])')
device=$(pw-link -l -o | awk -v out="${sink}_out:output_FL" '$0 == out {getline; sub(/^ *\|-> */, ""); sub(/:.*/, ""); print; exit}')
[[ -n $device ]] || { echo "SoniX.Pro is not routed to an output. Enable it in the app first."; exit 1; }
echo "== live route: $sink -> $device"
work=build/rig-check
rm -rf -- "$work"; mkdir -p "$work"
python3 tests/rig_signal.py write "$work/test.wav"
pw-record --target "$device" -P '{ stream.capture.sink = true }' --rate 48000 --channels 2 --format f32 "$work/live.wav" &
recorder=$!
sleep 1
pw-play --target "$sink" "$work/test.wav"
sleep 1.5
kill -INT "$recorder"; wait "$recorder" || true
python3 tests/rig_signal.py compare "$work/test.wav" "$work/live.wav" "$preset"
