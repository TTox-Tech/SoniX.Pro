"""Check the owned route against a private audio server. Run through tests/routing-session.sh."""
import json
import os
import struct
import subprocess
import sys
import threading
import time

from sonix.profiles import FLAT
from sonix.session import Session, command, devices

RATE = 48000
RAW = ["--raw", "--format=float32le", "--channels=2", f"--rate={RATE}", "--latency-msec=20"]


class CopySession(Session):
    """The owned route with PipeWire's built-in copy filter in place of the LV2 processor."""

    def graph(self, values):
        return {"nodes": [{"type": "builtin", "name": "left", "label": "copy"},
                          {"type": "builtin", "name": "right", "label": "copy"}],
                "inputs": ["left:In", "right:In"], "outputs": ["left:Out", "right:Out"]}


def until(condition, seconds=5):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if condition():
            return
        time.sleep(0.05)
    raise AssertionError("Timed out waiting for the audio graph")


def sink(name, description=None):
    args = [f"sink_name={name}", "channels=2"]
    if description:
        args.append(f"sink_properties=device.description={description}")
    return command("pactl", "load-module", "module-null-sink", *args)


def unload(module):
    command("pactl", "unload-module", module)


def default():
    return command("pactl", "get-default-sink")


def sinks():
    return {line.split("\t")[1] for line in command("pactl", "list", "short", "sinks").splitlines()}


def graph():
    return json.loads(command("pw-dump"))


def check(label):
    print("ok ·", label, flush=True)


def endpoints():
    first = sink("twin_a", "Twin")
    second = sink("twin_b", "Twin")
    try:
        until(lambda: {"twin_a", "twin_b"} <= set(devices()))
        found = devices()
        assert found["twin_a"] != found["twin_b"], found
        session = CopySession()
        session.open("twin_a", FLAT)
        try:
            assert session.name not in devices()
            assert not any(name.startswith("sonix_pro_") for name in devices())
        finally:
            session.close()
        check("S02.01 same-name outputs keep distinct IDs; the owned sink is excluded")
    finally:
        unload(first)
        unload(second)


def run():
    sink("speakers", "Speakers")
    until(lambda: default() == "speakers")
    endpoints()


if __name__ == "__main__":
    if not os.environ.get("PULSE_SERVER", "").startswith("unix:" + os.environ["XDG_RUNTIME_DIR"] + "/pulse/"):
        raise SystemExit("Run tests/routing-session.sh to create a private audio server.")
    run()
