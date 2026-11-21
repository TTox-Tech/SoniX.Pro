#!/usr/bin/env bash
# Run the console checks on a private display with a scripted audio system.
set -eu
cd "$(dirname "$(realpath "$0")")/.."
export PYTHONPATH="$PWD"
runtime=$(mktemp -d)
trap 'kill "${display:-}" 2>/dev/null || true; rm -rf -- "$runtime"' EXIT
export XDG_RUNTIME_DIR="$runtime" XDG_CONFIG_HOME="$runtime/config" XDG_STATE_HOME="$runtime/state"
export GDK_BACKEND=broadway BROADWAY_DISPLAY=:21 GSETTINGS_BACKEND=memory
gtk4-broadwayd -u "$runtime/web.sock" :21 >"$runtime/display.log" 2>&1 & display=$!
sleep 0.5
timeout 60 python3 tests/console_flow.py
