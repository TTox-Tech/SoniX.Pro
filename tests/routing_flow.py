"""Check the owned route against a private audio server. Run through tests/routing-session.sh."""
import json
import math
import os
import signal
import struct
import subprocess
import sys
import threading
import time

from sonix.profiles import FLAT
from sonix.session import FOLLOW, Session, command, configured_default, devices, recover, state_file

RATE = 48000
RAW = ["--raw", "--format=float32le", "--channels=2", f"--rate={RATE}", "--latency-msec=20"]


class CopySession(Session):
    """The owned route with PipeWire's built-in copy filter in place of the LV2 processor."""

    def graph(self, values, dry=False):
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


class Player:
    """Feed a steady stereo tone (left 0.16 at 1 kHz, right 0.05 at 400 Hz) to a sink."""
    PEAKS = (0.16, 0.05)

    def __init__(self, device=None):
        block = struct.pack("<960f", *(x for n in range(480) for x in (
            0.16 * math.sin(2 * math.pi * 1000 * n / RATE), 0.05 * math.sin(2 * math.pi * 400 * n / RATE))))
        target = [f"--device={device}"] if device else []
        self.process = subprocess.Popen(["pacat", "--playback", *RAW, *target],
                                        stdin=subprocess.PIPE, bufsize=0)
        def feed():
            try:
                while self.process.poll() is None:
                    self.process.stdin.write(block)
            except (BrokenPipeError, ValueError, OSError):
                pass
        self.writer = threading.Thread(target=feed, daemon=True)
        self.writer.start()

    def stop(self):
        self.process.terminate()
        self.process.wait(timeout=4)
        self.writer.join(timeout=1)
        self.process.stdin.close()


def peaks(device, seconds=0.25):
    """Return the left and right peak levels arriving at a sink's monitor."""
    size = int(RATE * seconds) * 8
    recorder = subprocess.Popen(["parec", f"--device={device}.monitor", *RAW], stdout=subprocess.PIPE)
    try:
        recorder.stdout.read(size)  # let the stream settle
        data = struct.unpack(f"<{size // 4}f", recorder.stdout.read(size))
    finally:
        recorder.terminate()
        recorder.wait(timeout=4)
        recorder.stdout.close()
    return tuple(round(max(map(abs, data[i::2])), 4) for i in (0, 1))


def near(found, expected, tolerance=0.002):
    return all(abs(a - b) < tolerance for a, b in zip(found, expected))


def streams():
    """Return the sink name each pacat playback stream is connected to."""
    index = {s["index"]: s["name"] for s in json.loads(command("pactl", "-f", "json", "list", "sinks"))}
    return [index.get(i["sink"], "?") for i in json.loads(command("pactl", "-f", "json", "list", "sink-inputs"))
            if i["properties"].get("application.process.binary") == "pacat"]


def owned():
    """Return the names of every node SoniX.Pro registered in the graph."""
    return sorted(o["info"]["props"].get("node.name") for o in graph() if o["type"].endswith(":Node")
                  and str(o["info"]["props"].get("node.name", "")).startswith("sonix_pro_"))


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


def links_from(node_name):
    """Return (output channel, input node name, input channel) for each link leaving a node."""
    objects = graph()
    nodes = {o["id"]: o["info"]["props"].get("node.name") for o in objects if o["type"].endswith(":Node")}
    ports = {o["id"]: o["info"]["props"].get("audio.channel") for o in objects if o["type"].endswith(":Port")}
    return sorted((ports.get(l["output-port-id"]), nodes.get(l["input-node-id"]), ports.get(l["input-port-id"]))
                  for l in (o["info"] for o in objects if o["type"].endswith(":Link"))
                  if nodes.get(l["output-node-id"]) == node_name)


def channels():
    spare = sink("spare", "Spare")
    player = Player()
    session = CopySession()
    try:
        session.open("speakers", FLAT)
        until(lambda: streams() == [session.name])
        assert links_from(session.name + "_out") == [("FL", "speakers", "FL"), ("FR", "speakers", "FR")], \
            links_from(session.name + "_out")
        found = peaks("speakers")
        # A swapped pair reads (0.05, 0.16); a doubled link reads twice the level.
        assert near(found, Player.PEAKS), found
        assert peaks("spare") == (0.0, 0.0)
        check("S02.03 left and right reach the selected output once, and nothing else")
    finally:
        session.close()
        player.stop()
        unload(spare)


def new_streams():
    session = CopySession()
    late = None
    try:
        session.open("speakers", FLAT)
        late = Player()
        until(lambda: streams() == [session.name])
        check("S02.04 a stream started after enable plays through the route")
    finally:
        session.close()
        if late:
            late.stop()

def moving_streams():
    spare = sink("spare", "Spare")
    playing = Player()
    # PipeWire-Pulse treats a stream addressed to the default output by name as
    # default-following, so the pinned stream names a non-default output.
    pinned = Player("spare")
    session = CopySession()
    try:
        until(lambda: sorted(streams()) == ["spare", "speakers"])
        session.open("speakers", FLAT)
        until(lambda: sorted(streams()) == sorted([session.name, "spare"]))
        check("S02.05 a playing default stream moves to the route; a pinned stream keeps its output")
    finally:
        session.close()
        playing.stop()
        pinned.stop()
        unload(spare)

class Injected(RuntimeError):
    pass


def rollback():
    spare = sink("spare", "Spare")
    playing = Player()
    pinned = Player("spare")
    try:
        until(lambda: sorted(streams()) == ["spare", "speakers"])
        for step in ("filter", "linked", "default"):
            session = CopySession()
            def fail(reached, step=step):
                if reached == step:
                    raise Injected(step)
            session.checkpoint = fail
            try:
                session.open("speakers", FLAT)
                raise AssertionError(f"activation survived a failure after {step}")
            except Injected:
                pass
            assert session.handle is None
            until(lambda: owned() == [] and default() == "speakers")
            until(lambda: sorted(streams()) == ["spare", "speakers"])
            assert near(peaks("speakers"), Player.PEAKS)
            check(f"S02.06 failure after the {step} step restores the default output and streams")
    finally:
        playing.stop()
        pinned.stop()
        unload(spare)


def rebuild_rollback():
    """A failed automatic rebuild restores our default and remains retryable."""
    spare = sink("rebuild_spare", "Rebuild spare")
    session = CopySession()
    session.target = session.previous = "speakers"
    session.values = FLAT.copy()
    session.wanted = True
    try:
        for override in (False, True):
            def fail(step):
                if step == "default":
                    if override:
                        command("pactl", "set-default-sink", "rebuild_spare")
                    raise Injected("rebuild default")

            session.checkpoint = fail
            assert session.reconcile() == "waiting"
            assert session.handle is None and session.wanted
            expected = "rebuild_spare" if override else "speakers"
            until(lambda: owned() == [] and default() == expected)
            if override:
                command("pactl", "set-default-sink", "speakers")

        session.checkpoint = lambda _: None
        assert session.reconcile() == "rebuilt"
        until(lambda: default() == session.name)
        check("S03.06 a failed rebuild restores owned defaults and can retry")
    finally:
        session.close()
        unload(spare)


def follow_rebuild_rollback():
    """A failed Follow transition keeps the listener's new system output."""
    spare = sink("follow_rebuild_spare", "Follow rebuild spare")
    session = CopySession()
    try:
        session.open("speakers", FLAT, FOLLOW)
        command("pactl", "set-default-sink", "follow_rebuild_spare")

        def fail(step):
            if step == "default":
                raise Injected("follow rebuild default")

        session.checkpoint = fail
        assert session.reconcile() == "waiting"
        assert session.handle is None and session.wanted
        until(lambda: owned() == [] and default() == "follow_rebuild_spare")
        session.checkpoint = lambda _: None
        assert session.reconcile() == "rebuilt"
        until(lambda: default() == session.name)
        session.close()
        until(lambda: default() == "follow_rebuild_spare")
        check("S03.01 a failed Follow transition preserves the chosen output and retries")
    finally:
        session.close()
        command("pactl", "set-default-sink", "speakers")
        unload(spare)


def disable():
    spare = sink("spare", "Spare")
    playing = Player()
    try:
        session = CopySession()
        session.open("speakers", FLAT)
        until(lambda: streams() == [session.name])
        session.close()
        session.close()
        until(lambda: owned() == [] and default() == "speakers" and streams() == ["speakers"])
        assert near(peaks("speakers"), Player.PEAKS)
        check("S02.07 disabling twice releases the route and returns the stream to the speakers")

        session = CopySession()
        session.open("speakers", FLAT)
        command("pactl", "set-default-sink", "spare")  # the listener picks another output
        session.close()
        session.close()
        until(lambda: owned() == [] and default() == "spare")
        check("S02.07 disabling keeps an output the listener chose while enhancement was on")
    finally:
        command("pactl", "set-default-sink", "speakers")
        playing.stop()
        unload(spare)


def follow():
    spare = sink("spare", "Spare")
    player = Player()
    session = CopySession()
    try:
        session.open("speakers", FLAT, FOLLOW)
        until(lambda: streams() == [session.name])
        command("pactl", "set-default-sink", "spare")  # the listener picks another output
        states = [session.reconcile() for _ in range(5)]
        assert states == ["moved"] + ["active"] * 4, states
        assert session.target == "spare" and default() == session.name
        until(lambda: streams() == [session.name])
        assert links_from(session.name + "_out") == [("FL", "spare", "FL"), ("FR", "spare", "FR")]
        assert near(peaks("spare"), Player.PEAKS) and peaks("speakers") == (0.0, 0.0)
        session.close()
        until(lambda: owned() == [] and default() == "spare")
        check("S03.01 follow mode makes one move to the newly chosen output and keeps it on disable")
    finally:
        session.close()
        command("pactl", "set-default-sink", "speakers")
        player.stop()
        unload(spare)


def pinned():
    usb = sink("usb_headphones", "Headphones")
    twin = sink("usb_headphones_2", "Headphones")
    player = Player()
    session = CopySession()
    try:
        session.open("usb_headphones", FLAT)
        until(lambda: streams() == [session.name])
        assert session.reconcile() == "active"
        unload(usb)
        usb = None
        until(lambda: session.reconcile() == "waiting")
        assert links_from(session.name + "_out") == [], links_from(session.name + "_out")
        assert peaks("speakers") == (0.0, 0.0) and peaks("usb_headphones_2") == (0.0, 0.0)
        assert default() == session.name and streams() == [session.name]
        check("S03.02 a pinned output that disappears pauses the route; nothing reaches the speakers")
        usb = sink("usb_headphones", "Headphones")
        until(lambda: session.reconcile() == "active")
        assert links_from(session.name + "_out") == [("FL", "usb_headphones", "FL"),
                                                       ("FR", "usb_headphones", "FR")]
        assert near(peaks("usb_headphones"), Player.PEAKS)
        assert peaks("usb_headphones_2") == (0.0, 0.0)
        check("S03.03 the returning pinned output resumes; its same-name neighbour stays unselected")
    finally:
        session.close()
        player.stop()
        for module in filter(None, (usb, twin)):
            unload(module)


def unrelated():
    player = Player()
    session = CopySession()
    try:
        session.open("speakers", FLAT)
        until(lambda: streams() == [session.name])
        before = (session.node, [i for i, _ in session.inventory()[4]])
        size = RATE * 8  # one second of stereo float
        recorder = subprocess.Popen(["parec", "--device=speakers.monitor", *RAW], stdout=subprocess.PIPE)
        try:
            recorder.stdout.read(RATE // 4 * 8)
            def hotplug():
                for _ in range(3):
                    unload(sink("hdmi", "HDMI"))
            events = threading.Thread(target=hotplug)
            events.start()
            data = struct.unpack(f"<{size // 4}f", recorder.stdout.read(size))
            events.join()
        finally:
            recorder.terminate()
            recorder.wait(timeout=4)
            recorder.stdout.close()
        window = RATE // 100 * 2  # 10 ms of interleaved samples
        quietest = min(max(map(abs, data[i:i + window:2])) for i in range(0, len(data) - window, window))
        assert quietest > 0.15, quietest  # left carries 0.16; a gap would read near zero
        assert session.reconcile() == "active"
        assert (session.node, [i for i, _ in session.inventory()[4]]) == before
        check("S03.04 unrelated outputs coming and going leave the route and its audio untouched")
    finally:
        session.close()
        player.stop()


def stale():
    spare = sink("spare", "Spare")
    player = Player()
    try:
        command("pactl", "set-default-sink", "spare")
        until(lambda: streams() == ["spare"])
        worker = subprocess.Popen([sys.executable, "-c", WORKER, "flowing", "SIGKILL"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        try:
            name = worker.stdout.readline().strip()
            until(lambda: streams() == [name])
            worker.kill()
            worker.wait(timeout=4)
        finally:
            worker.stdin.close()
            worker.stdout.close()
        until(lambda: owned() == [])
        assert configured_default() == name and state_file().exists()
        assert recover() is True
        until(lambda: default() == "spare" and configured_default() == "spare" and streams() == ["spare"])
        assert not state_file().exists() and recover() is False
        session = CopySession()
        session.open("speakers", FLAT)
        session.close()
        until(lambda: owned() == [] and default() == "spare")
        check("S03.05 after a killed engine the listener's output returns and a relaunch is clean")
    finally:
        command("pactl", "set-default-sink", "speakers")
        player.stop()
        unload(spare)


def restart_stack():
    """Stop this test's private audio server and start it again. Only the recorded PIDs are touched."""
    stack = os.environ["SONIX_TEST_STACK"]
    for pid in map(int, open(stack).read().split()):
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    until(lambda: subprocess.run(["pactl", "info"], capture_output=True).returncode != 0)
    logs = os.environ["XDG_RUNTIME_DIR"]
    server = subprocess.Popen(["pipewire"], stdout=open(f"{logs}/pipewire.log", "a"), stderr=subprocess.STDOUT)
    pulse = subprocess.Popen(["pipewire-pulse"], stdout=open(f"{logs}/pulse.log", "a"), stderr=subprocess.STDOUT)
    manager = subprocess.Popen(["wireplumber", *os.environ.get("SONIX_TEST_POLICY", "").split()],
                               stdout=open(f"{logs}/policy.log", "a"), stderr=subprocess.STDOUT)
    open(stack, "w").write(f"{manager.pid} {pulse.pid} {server.pid}")
    until(lambda: subprocess.run(["pactl", "info"], capture_output=True).returncode == 0)


def restart():
    session = CopySession()
    try:
        session.open("speakers", FLAT)
        restart_stack()
        assert session.reconcile() == "waiting"  # the output is not back yet
        sink("speakers", "Speakers")
        states = []
        until(lambda: states.append(session.reconcile()) or states[-1] == "active", seconds=10)
        assert "rebuilt" in states, states
        assert default() == session.name
        player = Player()
        try:
            until(lambda: streams() == [session.name])
            assert near(peaks("speakers"), Player.PEAKS)
        finally:
            player.stop()
        session.close()
        until(lambda: owned() == [] and default() == "speakers")
        check("S03.06 after an audio server restart the route is rebuilt on the same output")
    finally:
        session.close()


def levels():
    """Return {sink: (volume percents, muted)} for the physical outputs."""
    return {s["name"]: (tuple(v["value_percent"] for v in s["volume"].values()), s["mute"])
            for s in json.loads(command("pactl", "-f", "json", "list", "sinks"))
            if not s["name"].startswith("sonix_pro_")}


def volumes():
    quiet = sink("quiet", "Quiet")
    session = CopySession()
    try:
        wanted = {"speakers": (("70%", "70%"), False), "quiet": (("10%", "10%"), True)}

        def applied():
            # The session manager may give a new output its stored or default volume a moment
            # after it appears, so set the levels until they stay put.
            command("pactl", "set-sink-volume", "speakers", "70%")
            command("pactl", "set-sink-volume", "quiet", "10%")
            command("pactl", "set-sink-mute", "quiet", "1")
            time.sleep(0.3)
            now = levels()
            return all(now.get(name) == level for name, level in wanted.items())
        until(lambda: "quiet" in sinks())
        until(applied)
        time.sleep(0.5)
        expected = levels()
        assert all(expected[name] == level for name, level in wanted.items()), expected
        session.open("speakers", FLAT, FOLLOW)
        for turn in range(20):
            chosen = "quiet" if turn % 2 == 0 else "speakers"
            command("pactl", "set-default-sink", chosen)
            assert session.reconcile() == "moved" and session.target == chosen
            assert levels() == expected, (turn, levels())
        check("S03.07 twenty output switches keep each output's volume and mute exactly as set")
    finally:
        session.close()
        command("pactl", "set-default-sink", "speakers")
        command("pactl", "set-sink-volume", "speakers", "100%")
        unload(quiet)


WORKER = """
import os, sys, time
sys.path.insert(0, "tests")
from routing_flow import CopySession
from sonix.profiles import FLAT
phase, ending = sys.argv[1:]
session = CopySession()
def hold():
    print(session.name, flush=True)
    if ending == "exit":
        sys.stdin.readline()
        os._exit(0)  # leave without closing the session
    time.sleep(30)
if phase == "activation":
    session.graph_state = hold  # stop while activation waits for its links
session.open("speakers", FLAT)
hold()
"""


def lifetime():
    before = owned()
    for phase in ("activation", "flowing"):
        for ending in ("exit", "SIGTERM", "SIGKILL"):
            player = Player() if phase == "flowing" else None
            worker = subprocess.Popen([sys.executable, "-c", WORKER, phase, ending],
                                      stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            try:
                name = worker.stdout.readline().strip()
                until(lambda: name in owned())
                if phase == "flowing":
                    until(lambda: streams() == [name])
                    assert near(peaks("speakers"), Player.PEAKS), "audio did not flow through the route"
                if ending == "exit":
                    worker.stdin.write("\n")
                    worker.stdin.flush()
                else:
                    worker.send_signal(getattr(signal, ending))
                worker.wait(timeout=4)
                until(lambda: owned() == before and name not in sinks())
            finally:
                if worker.poll() is None:
                    worker.kill()
                    worker.wait()
                worker.stdin.close()
                worker.stdout.close()
                if player:
                    player.stop()
            check(f"S02.02 owned sink removed after {ending} during {phase}")


def run():
    sink("speakers", "Speakers")
    until(lambda: default() == "speakers")
    endpoints()
    channels()
    new_streams()
    moving_streams()
    rollback()
    rebuild_rollback()
    follow_rebuild_rollback()
    disable()
    follow()
    pinned()
    unrelated()
    volumes()
    lifetime()
    stale()
    restart()


if __name__ == "__main__":
    if not os.environ.get("PULSE_SERVER", "").startswith("unix:" + os.environ["XDG_RUNTIME_DIR"] + "/pulse/"):
        raise SystemExit("Run tests/routing-session.sh to create a private audio server.")
    run()
