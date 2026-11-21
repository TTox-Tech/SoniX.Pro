#!/usr/bin/env bash
# Run the routing checks against a private PipeWire, PipeWire-Pulse and WirePlumber session.
# The route uses PipeWire's built-in copy filter, so LV2 support is not required.
set -eu
script=$(realpath "$0")
cd "$(dirname "$script")/.."
export PYTHONPATH="$PWD"
if [[ ${1:-} != --private ]]; then
    runtime=$(mktemp -d)
    trap 'rm -rf -- "$runtime"' EXIT
    export XDG_RUNTIME_DIR="$runtime" PIPEWIRE_RUNTIME_DIR="$runtime" PIPEWIRE_REMOTE=pipewire-0
    export XDG_CONFIG_HOME="$runtime/config" XDG_STATE_HOME="$runtime/state" XDG_CACHE_HOME="$runtime/cache"
    export PULSE_SERVER="unix:$runtime/pulse/native"
    dbus-run-session -- timeout 120 bash "$script" --private
    exit
fi
[[ "$PULSE_SERVER" == "unix:$XDG_RUNTIME_DIR/pulse/native" ]]
policy=()
if wireplumber --help 2>&1 | grep -q -- --profile; then policy=(-p policy); fi
# The routing test restarts this stack, so it records the current process IDs in this file.
export SONIX_TEST_STACK="$XDG_RUNTIME_DIR/stack.pids" SONIX_TEST_POLICY="${policy[*]}"
pipewire >"$XDG_RUNTIME_DIR/pipewire.log" 2>&1 & server=$!
pipewire-pulse >"$XDG_RUNTIME_DIR/pulse.log" 2>&1 & pulse=$!
wireplumber "${policy[@]}" >"$XDG_RUNTIME_DIR/policy.log" 2>&1 & manager=$!
echo "$manager $pulse $server" >"$SONIX_TEST_STACK"
cleanup() { kill $(cat "$SONIX_TEST_STACK") 2>/dev/null || true; wait || true; }
trap cleanup EXIT
for _ in {1..50}; do if pactl info >/dev/null 2>&1; then break; fi; sleep 0.1; done
python3 tests/routing_flow.py
