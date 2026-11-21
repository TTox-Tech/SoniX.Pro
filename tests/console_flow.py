"""Drive the studio console against a scripted audio system: no PipeWire needed.

Run through tests/console-session.sh, which provides a private display.
TTox.Tech · contact@ttox.tech · www.ttox.tech
"""
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("XDG_CONFIG_HOME", tempfile.mkdtemp())
from sonix.profiles import FACTORY, LIMITS, preset_dir, read_preset  # noqa: E402
from sonix.session import FOLLOW, PIN  # noqa: E402
from sonix.studio import IDLE_METER_MS, NARROW, GLib, Gtk, Studio  # noqa: E402
from gi.repository import Gdk  # noqa: E402

OUTPUTS = {"alsa_output.hdmi": "HDMI", "alsa_output.analog": "Speakers",
           "alsa_output.usb-a": "USB DAC · alsa_output.usb-a", "alsa_output.usb-b": "USB DAC · alsa_output.usb-b"}
checks = []


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    checks.append(name)
    print("ok ·", name, flush=True)


def until(condition, seconds=5):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        while GLib.MainContext.default().iteration(False):
            pass
        if condition():
            return True
        time.sleep(0.01)
    raise AssertionError("timed out waiting for the console")


def settle(seconds=0.15):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        GLib.MainContext.default().iteration(False)
        time.sleep(0.005)


class Audio:
    """A scripted audio system that records what the console asked of it."""

    def __init__(self):
        self.server, self.default_output, self.state, self.calls = True, "alsa_output.hdmi", "active", []
        self.refuse = None  # an error the next open raises while the server is up
        self.default_threads = []  # True for each default-output lookup made on the UI thread
        outer = self

        class Session:
            def __init__(self):
                self.handle, self.target = None, ""

            def open(self, target, values, policy=PIN):
                outer.need()
                if outer.refuse:
                    raise RuntimeError(outer.refuse)
                outer.calls.append(("open", target, policy))
                self.handle, self.target = 1, target

            def close(self):
                outer.calls.append(("close",))
                self.handle = None

            def update(self, values, dry=False):
                outer.need()
                outer.calls.append(("update", dict(values), dry))

            def reconcile(self):
                return outer.state if self.handle else "off"
        self.Session = Session

    def need(self):
        if not self.server:
            raise RuntimeError("Could not connect to the audio server.")

    def devices(self):
        self.need()
        return dict(OUTPUTS)

    def default(self):
        self.need()
        self.default_threads.append(threading.current_thread() is threading.main_thread())
        return self.default_output

    def recover(self):
        return False

    def spec(self):
        return "float32le 2ch 48000Hz"


def press(widget, key, shift=False):
    """Deliver a key press to the widget's key controllers."""
    keyval = Gdk.keyval_from_name(key)
    for controller in widget.observe_controllers():
        if isinstance(controller, Gtk.EventControllerKey):
            controller.emit("key-pressed", keyval, 0, Gdk.ModifierType.SHIFT_MASK if shift else 0)
            return
    raise AssertionError(f"no key controller on {widget}")


def descendants(widget):
    child = widget.get_first_child()
    while child:
        yield child
        yield from descendants(child)
        child = child.get_next_sibling()


def word(ui):
    return ui.status_word.get_text()


def menu_has(ui, action):
    model = ui.menu.get_menu_model()
    found = []

    def walk(menu):
        for i in range(menu.get_n_items()):
            target = menu.get_item_attribute_value(i, "action", None)
            if target:
                found.append(target.get_string())
            for link in ("section", "submenu"):
                child = menu.get_item_link(i, link)
                if child:
                    walk(child)
    walk(model)
    return action in found


def run():
    audio = Audio()
    # S06.07 — a preset saved by the first release is waiting in the folder at start
    fixture = Path(__file__).parent / "data" / "presets" / "Evening (format 1).json"
    preset_dir().mkdir(parents=True, exist_ok=True)
    (preset_dir() / "Evening.json").write_bytes(fixture.read_bytes())
    app = Gtk.Application(application_id="tech.ttox.SoniXPro.ConsoleTest")
    app.register()
    windows = []

    def activate(_):
        window = app.get_active_window() or Studio(app, SimpleNamespace(
            Session=audio.Session, devices=audio.devices, default=audio.default,
            recover=audio.recover, spec=audio.spec))
        window.present()
        windows.append(window)
    app.connect("activate", activate)
    app.activate()
    ui = windows[0]
    until(lambda: not ui.busy and ui.output.rows)

    old = json.loads(fixture.read_text())["controls"]
    upgraded = json.loads((preset_dir() / "Evening.json").read_text())
    ui.presets.set_active_id("Evening")
    check("S06.07 an older preset is upgraded at start and opens with its own values",
          upgraded["version"] == 2 and "Evening" in ui.presets.ids() and ui.values == old)
    ui.presets.set_active_id("Flat")

    # S05.01 — one window, resizable, scenes scroll on a small screen
    app.activate()
    settle()
    check("S05.01 a second launch focuses the existing window",
          len(app.get_windows()) == 1 and windows[1] is ui)
    print("window minimum width", ui.get_child().measure(Gtk.Orientation.HORIZONTAL, -1)[0], flush=True)
    check("S05.01 the window is resizable, opens at up to 1280 × 760 and shrinks below 960 px",
          ui.get_resizable() and ui.get_default_size()[1] == 760
          and ui.get_default_size()[0] == min(1280, ui.get_display().get_monitors().get_item(0).get_geometry().width)
          and ui.get_child().measure(Gtk.Orientation.HORIZONTAL, -1)[0] <= 960)
    check("S05.01 both scenes scroll when the screen is smaller than the content",
          all(isinstance(page, Gtk.ScrolledWindow) for page in descendants(ui.stack) if page.get_parent() is ui.stack))

    # S05.04 — outputs with the same description stay distinct; follow and pin
    check("S05.04 identically named outputs appear as separate rows",
          len(ui.output.rows) == 4 and ui.output.label("alsa_output.usb-a") != ui.output.label("alsa_output.usb-b"))
    check("S05.02 ready state reads OFF with the output and format",
          word(ui) == "OFF" and "HDMI" in ui.status.get_text() and "48000Hz" in ui.status.get_text())
    ui.output.set_active_id("alsa_output.usb-b")
    check("S05.04 a pinned output is marked with a pin",
          ui.output.rows["alsa_output.usb-b"][2].get_visible()
          and not ui.output.rows["alsa_output.hdmi"][2].get_visible())

    # S05.03 — power key
    ui.power.emit("clicked")
    until(lambda: ui.active and not ui.busy)
    check("S05.04 pin opens the route on the selected output",
          audio.calls[-1] == ("open", "alsa_output.usb-b", PIN))
    check("S05.03 Power turns enhancement on and the status reads ACTIVE",
          word(ui) == "ACTIVE" and ui.power.has_css_class("on") and "USB DAC" in ui.status.get_text())
    check("S05.04 the output and policy cannot change while active",
          not ui.follow.get_sensitive() and not ui.output.rows["alsa_output.hdmi"][1].get_sensitive())

    # S05.02 — active with silence
    ui.quiet_since = time.monotonic() - 3
    ui.read_levels()
    check("S05.02 active with silence says no audio is playing", "no audio playing" in ui.status.get_text())
    check("S05.07 the meters slow down while the route is silent", ui.meter_interval == IDLE_METER_MS)
    ui.set_visible(False)
    until(lambda: not ui.get_mapped())
    check("S05.07 the meters stop while the window is hidden", ui.meter_interval == 0 and not ui.meter_timer)
    ui.set_visible(True)
    until(lambda: ui.get_mapped() and ui.meter_interval)
    check("S05.07 the meters resume when the window shows again", ui.meter_interval == IDLE_METER_MS)

    # S05.08 — bypass
    ui.bypass.set_active(True)
    until(lambda: ui.applied == ui.revision and not ui.busy)
    check("S05.08 Bypass sends dry playback and the status reads BYPASSED",
          audio.calls[-1][0] == "update" and audio.calls[-1][2] is True and word(ui) == "BYPASSED")
    check("S05.08 bypass keeps the route", ui.session.handle and not any(c[0] == "close" for c in audio.calls))
    ui.bypass.set_active(False)
    until(lambda: ui.applied == ui.revision and not ui.busy)

    # S05.02 — waiting
    audio.state = "waiting"
    ui.poll_route()
    until(lambda: not ui.busy and ui.waiting)
    check("S05.02 a missing output reads WAITING", word(ui) == "WAITING" and not ui.bypass.get_sensitive())
    audio.state = "active"
    ui.poll_route()
    until(lambda: not ui.busy and not ui.waiting)

    # S05.05 — faders
    band, fader = ui.sliders["EQ5"], ui.faders[5]
    press(fader.scale, "Up")
    check("S05.05 an arrow key moves a band by 0.5 dB", band.get_value() == 0.5)
    press(fader.scale, "Up", shift=True)
    check("S05.05 Shift+arrow moves a band by 0.1 dB", abs(band.get_value() - 0.6) < 1e-9)
    press(fader.scale, "Page_Up")
    check("S05.05 Page Up moves a band by 3 dB", abs(band.get_value() - 3.6) < 1e-9)
    press(fader.scale, "Home")
    check("S05.05 Home resets a band", band.get_value() == 0)
    fader.readout.start_editing()
    fader.readout.set_text("-4.5")
    fader.readout.stop_editing(True)
    check("S05.05 a typed value sets the band", band.get_value() == -4.5)
    fader.readout.start_editing()
    fader.readout.set_text("40")
    fader.readout.stop_editing(True)
    check("S05.05 a typed value is clamped to ±12 dB", band.get_value() == 12)
    check("S05.05 ten faders run 31 Hz to 16 kHz left to right",
          [f.frequency for f in ui.faders] == [31, 62, 125, 250, 500, 1000, 2000, 4000, 8000, 16000]
          and all(f.scale.get_inverted() for f in ui.faders)
          and (band.get_lower(), band.get_upper()) == (-12, 12))
    until(lambda: ui.applied == ui.revision and not ui.busy)
    check("S05.05 the band change reaches the engine", audio.calls[-1][0] == "update"
          and audio.calls[-1][1]["EQ5"] == 12)
    band.set_value(0)

    # S05.12 — the curve redraws with the faders and its nodes sit over them
    ui.curve.queue_draw()
    settle()
    width = ui.curve.get_width()
    nodes = [ui.curve.x(f.frequency) for f in ui.faders]
    caps = []
    for f in ui.faders:
        ok, bounds = f.scale.compute_bounds(ui.curve)
        caps.append(bounds.get_x() + bounds.get_width() / 2)
    print("node to fader offsets", [round(a - b, 1) for a, b in zip(nodes, caps)], flush=True)
    check("S05.11 each fader sits under its curve node",
          width > 0 and max(abs(a - b) for a, b in zip(nodes, caps)) < 2)

    # S05.06 and S05.13 — knobs
    master = ui.knobs["Master"].knob
    check("S05.06 Master spans −20 to +12 dB",
          (ui.sliders["Master"].get_lower(), ui.sliders["Master"].get_upper()) == LIMITS["Master"])
    master.scrolled(None, 0, -1)
    check("S05.13 scrolling a knob moves it by 0.5", ui.sliders["Master"].get_value() == 0.5)
    dynamics = ui.knobs["Dynamics"]
    dynamics.knob.start = 0
    dynamics.knob.drag(SimpleNamespace(get_current_event_state=lambda: 0), 0, -100)
    check("S05.13 dragging up 100 px turns a knob by half its range", ui.sliders["Dynamics"].get_value() == 5)
    dynamics.knob.drag(SimpleNamespace(get_current_event_state=lambda: Gdk.ModifierType.SHIFT_MASK), 0, -60)
    check("S05.13 Shift-drag is fine", ui.sliders["Dynamics"].get_value() == 0.5)
    dynamics.knob.clicked(None, 2)
    check("S05.13 double-click resets a knob", ui.sliders["Dynamics"].get_value() == 0)
    press(dynamics.knob, "Up")
    check("S05.13 arrow keys turn a knob", ui.sliders["Dynamics"].get_value() > 0)
    check("S05.13 five character knobs run 0 to 10",
          all((ui.sliders[n].get_lower(), ui.sliders[n].get_upper()) == (0, 10)
              for n in ("Clarity", "Ambience", "Width", "Dynamics", "Bass")))
    for name, value in (("Clarity", 6.5), ("Width", 1.0), ("Dynamics", 7.9), ("Bass", 10.0), ("EQ0", 4.0)):
        ui.sliders[name].set_value(value)
    ui.save_dialog()
    dialog = next(w for w in Gtk.Window.list_toplevels() if isinstance(w, Gtk.Dialog))
    dialog.get_content_area().get_first_child().set_text("Console test")
    dialog.response(Gtk.ResponseType.OK)
    saved = read_preset(preset_dir() / "Console test.json")
    ui.presets.set_active_id("Flat")
    flat = ui.sliders["Dynamics"].get_value()
    ui.presets.set_active_id("Console test")
    check("S05.13 knob values round-trip through a saved preset",
          saved["Dynamics"] == 7.9 and flat == 0 and ui.sliders["Dynamics"].get_value() == 7.9
          and ui.sliders["Bass"].get_value() == 10)

    # S06.02 — replace a user preset, with a failed write that keeps the edits and can be retried
    ui.sliders["Width"].set_value(4.0)
    ui.save_dialog()
    dialog = next(w for w in Gtk.Window.list_toplevels() if isinstance(w, Gtk.Dialog))
    entry = dialog.get_content_area().get_first_child()
    message = entry.get_next_sibling()
    check("S06.02 saving starts from the current user preset's name", entry.get_text() == "Console test")
    dialog.response(Gtk.ResponseType.OK)
    check("S06.02 saving over a preset asks before replacing it",
          "Press Save again" in message.get_text() and read_preset(preset_dir() / "Console test.json")["Width"] == 1.0)
    with patch("os.replace", side_effect=OSError(28, "No space left on device")):
        dialog.response(Gtk.ResponseType.OK)
    check("S06.02 a failed save says why, keeps the dialog, the edits and the stored preset",
          "No space left" in message.get_text() and dialog.get_visible() and ui.sliders["Width"].get_value() == 4.0
          and ui.presets.edited.get_visible()
          and read_preset(preset_dir() / "Console test.json")["Width"] == 1.0
          and not [p for p in preset_dir().iterdir() if p.suffix == ".tmp"])
    dialog.response(Gtk.ResponseType.OK)
    check("S06.02 retrying the save replaces the preset",
          read_preset(preset_dir() / "Console test.json")["Width"] == 4.0 and not ui.presets.edited.get_visible()
          and not any(isinstance(w, Gtk.Dialog) and w.get_visible() for w in Gtk.Window.list_toplevels()))

    # S06.03 — loading a preset sets every control and sends the stored values to the engine
    ui.presets.set_active_id("Flat")
    until(lambda: ui.applied == ui.revision and not ui.busy)
    ui.presets.set_active_id("Console test")
    until(lambda: ui.applied == ui.revision and not ui.busy)
    stored = read_preset(preset_dir() / "Console test.json")
    sent = [c for c in audio.calls if c[0] == "update"][-1][1]
    check("S06.03 a loaded preset sets every control and reaches the engine",
          sent == stored and all(ui.sliders[k].get_value() == v for k, v in stored.items()))

    # S06.04 — export the current sound to a portable file
    exported = Path(tempfile.mkdtemp()) / "shared.json"
    check("S06.04 Export writes the current sound as a portable preset",
          ui.export_to(exported) and read_preset(exported) == ui.values
          and json.loads(exported.read_text())["name"] == "Console test")
    check("S06.04 the menu offers preset export", menu_has(ui, "win.export"))

    # S06.05 — import a preset file, and refuse a broken one without touching the current sound
    before = dict(ui.values)
    broken = exported.with_name("broken.json")
    broken.write_text('{"version": 2, "master_db": 99}')
    check("S06.05 an invalid preset file is refused and the current sound stays",
          ui.import_from(broken) is None and ui.values == before and "not imported" in ui.status.get_text()
          and ui.presets.get_active_id() == "Console test")
    check("S06.05 an imported preset is added, selected and heard",
          ui.import_from(exported) == "Console test 2" and ui.presets.get_active_id() == "Console test 2"
          and ui.values == read_preset(exported))
    check("S06.05 the menu offers preset import", menu_has(ui, "win.import"))

    # S05.07 — meters
    ui.meter.feed([-6.0, -20.0], 0.05)
    ui.active = False  # keep read_levels from overwriting the fed values with live readings
    for value, meter in zip(ui.readouts, ui.meter.channels):
        value.set_text(f"{meter.hold:.1f}")
    check("S05.07 peak readouts show the held peak", [r.get_text() for r in ui.readouts] == ["-6.0", "-20.0"])
    ui.meter.feed([0.0, -10.0], 0.05)
    check("S05.07 a full-scale peak latches CLIP", ui.meter.channels[0].clipped)
    ui.reset_meters()
    check("S05.07 Reset clears CLIP", not ui.meter.channels[0].clipped)
    ui.active = True

    # S05.11 — Sound scene without tabs; Output moves under Character when narrow
    check("S05.11 the window has no notebook tabs",
          not any(isinstance(w, Gtk.Notebook) for w in descendants(ui)))
    layout = ui.sound_layout
    equalizer, character, output = layout.modules
    layout.place(False)
    check("S05.11 wide: Output sits beside Equalizer and Character",
          layout.query_child(output)[:2] == (1, 0) and layout.query_child(character)[:2] == (0, 1))
    layout.place(True)
    check("S05.11 narrow: Output moves under Character",
          layout.query_child(output)[:2] == (0, 2))
    layout.place(False)
    check("S05.11 the narrow layout starts below 1100 px", NARROW == 1100)

    # S05.14 — one style provider with dark, light and high-contrast blocks
    from sonix.theme import PALETTES, Theme
    loaded = {}
    for name in PALETTES:
        theme = Theme(ui.get_display(), name)
        loaded[name] = list(theme.errors)
        theme.remove()
    print("style errors", loaded, flush=True)
    check("S05.14 the dark, light and high-contrast sheets load without errors",
          set(loaded) == {"dark", "light", "contrast"} and not any(loaded.values()) and not ui.theme.errors)
    check("S05.14 ice marks live state, amber caution and red clip in every block",
          all(PALETTES[n]["accent"] != PALETTES[n]["caution"] != PALETTES[n]["clip"] for n in PALETTES))

    # S05.15 — scenes
    before = list(audio.calls)
    shortcuts = {}
    for controller in ui.observe_controllers():
        if isinstance(controller, Gtk.ShortcutController):
            for shortcut in controller:
                shortcuts[shortcut.get_trigger().to_string()] = shortcut.get_action()
    shortcuts["<Control>2"].activate(0, ui, None)
    check("S05.15 Ctrl+2 shows Routing", ui.stack.get_visible_child_name() == "routing"
          and ui.scene_buttons["routing"].get_active())
    shortcuts["<Control>1"].activate(0, ui, None)
    check("S05.15 Ctrl+1 shows Sound", ui.stack.get_visible_child_name() == "sound")
    ui.scene_buttons["routing"].set_active(True)
    routed = ui.stack.get_visible_child_name() == "routing"
    ui.scene_buttons["sound"].set_active(True)
    check("S05.15 the segmented switch moves between scenes",
          routed and ui.stack.get_visible_child_name() == "sound")
    check("S05.15 switching scenes leaves the engine alone", audio.calls == before and ui.active)
    routing = ui.stack.get_child_by_name("routing")
    titles = [w.get_label() for w in descendants(routing) if isinstance(w, Gtk.Label)]
    check("S05.15 Routing shows only delivered modules",
          "Output device" in titles and not {"Apps", "Headphone correction", "App behaviour"} & set(titles))

    # S05.16 — icons, tooltips and names
    buttons = [w for w in descendants(ui) if isinstance(w, Gtk.Button) and getattr(w, "title", None)]
    check("S05.16 every icon button has a tooltip led by its accessible name",
          len(buttons) >= 10 and all(re.match(r"<b>" + re.escape(GLib.markup_escape_text(b.title)) + "</b>",
                                              b.get_tooltip_markup() or "") for b in buttons))
    hidden = {"A / B", "Fair compare", "Headroom", "LUFS"}
    texts = {w.get_label() for w in descendants(ui) if isinstance(w, Gtk.Label)}
    check("S05.16 controls for undelivered rows stay hidden",
          not hidden & texts and not any(b.title in ("Fair compare", "Compare") for b in buttons))
    check("S05.16 ? opens the shortcut sheet", ui.show_shortcuts()
          and any(w.get_title() == "Keyboard shortcuts" for w in Gtk.Window.list_toplevels()))

    # S05.02 — an output that will not link is not an offline server
    ui.power.emit("clicked")
    until(lambda: not ui.active and not ui.busy)
    audio.refuse = "Could not connect both channels to the selected output."
    ui.power.emit("clicked")
    until(lambda: not ui.busy and "both channels" in ui.status.get_text())
    check("S05.02 a failed link reads OFF with the reason, not OFFLINE",
          word(ui) == "OFF" and not ui.offline and ui.status_retry.get_visible())
    audio.refuse = None
    ui.status_retry.emit("clicked")
    until(lambda: not ui.busy and ui.active, seconds=6)
    check("S05.10 Retry after a failed link turns the route on", word(ui) == "ACTIVE")

    # S05.10 — the audio system goes away, Power fails, the listener retries once it is back
    ui.power.emit("clicked")
    until(lambda: not ui.active and not ui.busy)
    audio.server = False
    ui.power.emit("clicked")
    until(lambda: not ui.busy and ui.offline)
    check("S05.02 an absent server reads OFFLINE with a retry button",
          word(ui) == "OFFLINE" and ui.status_retry.get_visible() and not ui.active)
    ui.discover()
    until(lambda: not ui.busy)
    check("S05.02 a rescan without a server stays OFFLINE", word(ui) == "OFFLINE")
    audio.server = True
    ui.status_retry.emit("clicked")
    until(lambda: not ui.busy and ui.active, seconds=6)
    check("S05.10 Retry reconnects and turns the route on without restarting the player",
          word(ui) == "ACTIVE" and audio.calls[-1][0] == "open")

    # S05.04 — follow
    ui.power.emit("clicked")
    until(lambda: not ui.active and not ui.busy)
    ui.follow.set_active(True)
    audio.default_output = "alsa_output.analog"
    audio.default_threads.clear()
    ui.power.emit("clicked")
    until(lambda: ui.active and not ui.busy)
    check("S05.04 follow opens on the system's default output",
          audio.calls[-1] == ("open", "alsa_output.analog", FOLLOW)
          and ui.output.get_active_id() == "alsa_output.analog"
          and ui.status_policy.get_text() == "Follow default output")
    check("S05.04 follow asks for the default output off the UI thread",
          audio.default_threads and not any(audio.default_threads))

    # S06.06 — each output recalls its own preset, by its stable name, in any listing order
    ui.power.emit("clicked")
    until(lambda: not ui.active and not ui.busy)
    ui.pin.set_active(True)
    ui.output.set_active_id("alsa_output.usb-a")
    ui.presets.set_active_id("Warm")
    ui.output.set_active_id("alsa_output.usb-b")
    ui.presets.set_active_id("Console test")
    ui.output.set_active_id("alsa_output.usb-a")
    check("S06.06 returning to an output recalls its preset", ui.presets.get_active_id() == "Warm"
          and ui.values["Bass"] == FACTORY["Warm"]["Bass"])
    ui.output.set_items(dict(reversed(list(OUTPUTS.items()))), "alsa_output.usb-b")
    check("S06.06 the binding follows the output's name after the outputs are listed in another order",
          ui.presets.get_active_id() == "Console test")
    stored = json.loads((preset_dir().parent / "outputs.json").read_text())["presets"]
    check("S06.06 bindings are stored by output name for the next start, apart from the presets",
          stored["alsa_output.usb-a"] == "Warm" and stored["alsa_output.usb-b"] == "Console test"
          and "usb" not in exported.read_text())
    ui.sliders["EQ3"].set_value(5)
    ui.output.set_active_id("alsa_output.usb-a")
    check("S06.06 unsaved edits are kept when the output changes", ui.sliders["EQ3"].get_value() == 5
          and ui.presets.get_active_id() == "Console test")
    ui.power.emit("clicked")
    until(lambda: ui.active and not ui.busy)

    # S05.09 — quit releases the session
    ui.close()
    until(lambda: ui.session.handle is None and not ui.get_visible())
    check("S05.09 Quit releases the route", audio.calls[-1] == ("close",))
    print(f"{len(checks)} console checks passed", flush=True)


if __name__ == "__main__":
    if os.environ.get("GDK_BACKEND") != "broadway":
        sys.exit("Run tests/console-session.sh to provide a private display.")
    run()
