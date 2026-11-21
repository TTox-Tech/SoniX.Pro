#!/usr/bin/env bash
# Run the installed audio stack in an isolated desktop session with a synthetic output.
set -eu
script=$(realpath "$0")
cd "$(dirname "$script")/.."
export PYTHONPATH="$PWD"
if [[ ${1:-} != --private ]]; then
    runtime=$(mktemp -d)
    # A portal started on the private bus can mount its document store under the runtime
    # directory; unmount it before removing the directory.
    trap 'fusermount3 -uz "$runtime/doc" 2>/dev/null || fusermount -uz "$runtime/doc" 2>/dev/null || true
          rm -rf -- "$runtime"' EXIT
    export XDG_RUNTIME_DIR="$runtime" PIPEWIRE_RUNTIME_DIR="$runtime" PIPEWIRE_REMOTE=pipewire-0
    export XDG_CONFIG_HOME="$runtime/config" XDG_STATE_HOME="$runtime/state" XDG_CACHE_HOME="$runtime/cache"
    export PULSE_SERVER="unix:$runtime/pulse/native" GDK_BACKEND=broadway BROADWAY_DISPLAY=:19
    # Keep desktop portals out of the test: they outlive the private bus and keep retrying
    # the test's PipeWire after it is gone. The theme is fixed so nothing asks the portal.
    export GDK_DEBUG=no-portals SONIX_THEME=dark
    dbus-run-session -- timeout 90 bash "$script" --private
    exit
fi
[[ "$PULSE_SERVER" == "unix:$XDG_RUNTIME_DIR/pulse/native" && "$GDK_BACKEND" == broadway ]]
pipewire >"$XDG_RUNTIME_DIR/pipewire.log" 2>&1 & server=$!
pipewire-pulse >"$XDG_RUNTIME_DIR/pulse.log" 2>&1 & pulse=$!
wireplumber -p policy >"$XDG_RUNTIME_DIR/policy.log" 2>&1 & policy=$!
gtk4-broadwayd -u "$XDG_RUNTIME_DIR/web.sock" :19 >"$XDG_RUNTIME_DIR/display.log" 2>&1 & display=$!
cleanup() { kill "$display" "$policy" "$pulse" "$server" 2>/dev/null || true; wait || true; }
trap cleanup EXIT
for _ in {1..50}; do if pactl info >/dev/null 2>&1; then break; fi; sleep 0.1; done
pactl load-module module-null-sink sink_name=sonix_test_device channels=2 >/dev/null
python3 tests/studio_flow.py
