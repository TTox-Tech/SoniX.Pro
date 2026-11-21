"""Exercise the GTK controls and capture the actual routed PCM signal."""
import json
import math
import os
import signal
import struct
import subprocess
import sys
import threading
import time

from dsp import amplitude, db, render
from sonix.profiles import preset_dir, read_preset
from sonix.session import command
from sonix.studio import Gtk, GLib, Studio

def until(condition, seconds=7):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        while GLib.MainContext.default().iteration(False):
            pass
        if condition():
            return
        time.sleep(0.012)
    raise AssertionError("Timed out waiting for desktop state")

TONE_HZ = (1000, 400)


def compare(label, live, *controls):
    """Render the test tone offline with the same controls and match the live recording per tone."""
    rate, frames = 48000, len(live[0])
    source = [[level * math.sin(2 * math.pi * hz * n / rate) for n in range(rate * 3 // 2)]
              for level, hz in ((0.16, TONE_HZ[0]), (0.05, TONE_HZ[1]))]
    offline = render(*source, rate, *controls)[:2]
    for channel in (0, 1):
        settled = offline[channel][rate * 3 // 4:rate * 3 // 4 + frames]
        for hz in TONE_HZ:
            want, got = amplitude(settled, hz, rate), amplitude(live[channel], hz, rate)
            if want > 0.005:
                assert abs(db(got / want)) < 0.1, (label, channel, hz, got, want)
            else:
                assert abs(got - want) < 5e-4, (label, channel, hz, got, want)
    print(label, "matches the offline chain", flush=True)


def run():
    app = Gtk.Application(application_id="tech.ttox.SoniXPro.Test")
    app.register()
    ui = Studio(app)
    ui.present()
    until(lambda: not ui.busy and ui.power.get_sensitive())
    assert ui.output.get_active_id() == "sonix_test_device"
    args = ["--raw", "--format=float32le", "--channels=2", "--rate=48000", "--latency-msec=20"]
    tone = struct.pack("<960f", *(sample for n in range(480) for sample in
                       (0.16 * math.sin(2*math.pi*1000*n/48000), 0.05 * math.sin(2*math.pi*400*n/48000))))
    player = subprocess.Popen(["pacat", "--playback", *args], stdin=subprocess.PIPE, bufsize=0)
    def feed():
        try:
            while player.poll() is None:
                player.stdin.write(tone)
        except (BrokenPipeError, ValueError):
            pass
    writer = threading.Thread(target=feed, daemon=True)
    writer.start()

    def measure(label, expected=None):
        time.sleep(0.2)
        recorder = subprocess.Popen(["parec", "--device=sonix_test_device.monitor", *args], stdout=subprocess.PIPE)
        try:
            recorder.stdout.read(48000)
            data = struct.unpack("<12000f", recorder.stdout.read(48000))
            peaks = tuple(max(map(abs,data[i::2])) for i in (0,1))
            print(label, tuple(round(x,4) for x in peaks), flush=True)
            assert expected is None or all(abs(x-y)<0.002 for x,y in zip(peaks,expected)), (label,peaks,expected)
            return data[0::2], data[1::2]
        finally:
            recorder.terminate()
            recorder.wait(timeout=4)
            recorder.stdout.close()

    try:
        measure("Already-playing stream", (0.16, 0.05))
        ui.sliders["Master"].set_value(-6)
        ui.power.emit("clicked")
        until(lambda: ui.active and not ui.busy)
        measure("Enable at −6 dB", (0.0802, 0.0251))
        until(lambda: ui.meter.channels[0].hold > -60)
        until(lambda: ui.readouts[0].get_text().startswith("-21."))
        assert abs(float(ui.readouts[0].get_text()) + 21.9) < 0.2, ui.readouts[0].get_text()
        ui.bypass.set_active(True)
        until(lambda: ui.applied == ui.revision and not ui.busy)
        measure("Dry bypass", (0.16, 0.05))
        ui.bypass.set_active(False)
        ui.sliders["Master"].set_value(0)
        ui.sliders["EQ5"].set_value(6)
        until(lambda: ui.applied == ui.revision and not ui.busy)
        compare("Live 1 kHz EQ", measure("Live 1 kHz EQ", (0.3192, 0.0542)), "EQ5=6")
        chain = {"Clarity": 3, "Ambience": 4, "Width": 5, "Dynamics": 4, "Bass": 3, "EQ5": 6, "Master": -3}
        for name, value in chain.items():
            ui.sliders[name].set_value(value)
        until(lambda: ui.applied == ui.revision and not ui.busy)
        compare("Live full chain", measure("Live full chain"), *(f"{k}={v}" for k, v in chain.items()))
        for name in chain:
            ui.sliders[name].set_value(0)
        ui.sliders["EQ5"].set_value(6)
        until(lambda: ui.applied == ui.revision and not ui.busy)

        ui.save_dialog()
        dialog = next(w for w in Gtk.Window.list_toplevels() if isinstance(w,Gtk.Dialog))
        dialog.get_content_area().get_first_child().set_text("Test profile")
        dialog.response(Gtk.ResponseType.OK)
        assert read_preset(preset_dir() / "Test profile.json")["EQ5"] == 6
        ui.presets.set_active_id("Flat")
        ui.presets.set_active_id("Test profile")
        assert ui.sliders["EQ5"].get_value() == 6
        ui.close()
        until(lambda: ui.session.handle is None and not ui.get_visible())
        assert command("pactl", "get-default-sink") == "sonix_test_device"
        measure("Restored after Quit", (0.16, 0.05))
    finally:
        player.terminate()
        player.wait(timeout=4)
        writer.join(timeout=1)
        player.stdin.close()

    # A manual default change made during enhancement belongs to the user.
    from sonix.session import Session
    from sonix.profiles import FLAT
    session = Session()
    spare = command("pactl", "load-module", "module-null-sink", "sink_name=spare_test_device", "channels=2")
    try:
        command("pactl", "set-default-sink", "sonix_test_device")
        session.open("sonix_test_device", FLAT)
        command("pactl", "set-default-sink", "spare_test_device")
        session.close()
        assert command("pactl", "get-default-sink") == "spare_test_device"
        print("Quit preserved an external change of default output.")
    finally:
        session.close()
        command("pactl", "set-default-sink", "sonix_test_device")
        command("pactl", "unload-module", spare)

    # Losing the pinned device must never connect our processed stream to the spare output.
    removable = command("pactl", "load-module", "module-null-sink", "sink_name=removable_test", "channels=2")
    try:
        session.open("removable_test", FLAT)
        command("pactl", "unload-module", removable)
        removable = None
        until(lambda: not session.graph_state()[1])
        graph = json.loads(command("pw-dump"))
        playback = [o["id"] for o in graph if o["type"].endswith(":Node")
                    and o["info"]["props"].get("node.name") == session.name + "_out"]
        assert not any(o["type"].endswith(":Link") and o["info"]["output-node-id"] in playback
                       for o in graph)
        print("Unplugging the selected output left no fallback playback link.")
    finally:
        session.close()
        if removable is not None:
            command("pactl", "unload-module", removable)

    worker = subprocess.Popen([sys.executable, "-u", "-c",
        "from sonix.session import Session; from sonix.profiles import FLAT; import time; "
        "s=Session(); s.open('sonix_test_device',FLAT); print(s.name); time.sleep(30)"], stdout=subprocess.PIPE,text=True)
    try:
        sink = worker.stdout.readline().strip()
        assert sink and command("pactl", "get-default-sink") == sink
        os.kill(worker.pid, signal.SIGKILL)
        worker.wait(timeout=4)
        until(lambda: sink not in command("pactl", "list", "short", "sinks"))
        until(lambda: command("pactl", "get-default-sink") == "sonix_test_device")
        print("Forced exit released the virtual sink and the synthetic output recovered.")
    finally:
        if worker.poll() is None:
            worker.kill()
        worker.wait()
        worker.stdout.close()

if __name__ == "__main__":
    if not os.environ.get("PULSE_SERVER","").startswith("unix:"+os.environ["XDG_RUNTIME_DIR"]+"/pulse/"):
        raise SystemExit("Run tests/studio-session.sh to create a private audio server.")
    run()
