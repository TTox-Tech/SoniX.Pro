"""SoniX.Pro studio console: the Sound and Routing scenes. GTK stays on the UI thread."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import signal
import sys
import time
from types import SimpleNamespace

import gi
gi.require_version("Gdk", "4.0")
gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gio, GLib, Gtk

from .meter import FLOOR, Meters, text
from .probe import server_info
from .profiles import (EFFECTS, FACTORY, FREQUENCIES, LIMITS, PresetExists, bind_output, export_preset, import_preset,
                       output_presets, preset_dir, upgrade_presets,
                       read_preset, save_preset)
from .session import BUILD, FOLLOW, PIN, Session, command, devices, recover
from .theme import Theme
from .widgets import Curve, Fader, Icon, KnobControl, Meter, icon_button, signed, spoken_db, tooltip

NARROW = 1100  # below this window width the Output module moves under Character
SILENCE_SECONDS = 2.0
METER_MS, IDLE_METER_MS = 50, 250  # meter refresh while sound plays, and while it is silent
HINTS = {
    "Clarity": "Brings voices and detail forward.",
    "Ambience": "Adds a sense of room around the sound.",
    "Width": "Makes the stereo image wider.",
    "Dynamics": "Adds punch and lifts quiet detail.",
    "Bass": "Adds warmth and weight to the low end.",
}
SHORTCUTS = (("Ctrl+1", "Sound scene"), ("Ctrl+2", "Routing scene"), ("Ctrl+E", "Turn SoniX.Pro on or off"),
             ("B", "Hear the original sound"), ("Ctrl+S", "Save preset"), ("Ctrl+L", "Speak the output levels"),
             ("?", "Show this sheet"), ("Ctrl+Q", "Quit"),
             ("Arrows", "Move a fader or knob by 0.5 (Shift: 0.1)"), ("Page Up/Down", "Move by a larger step"),
             ("Home", "Reset a fader or knob"))


def backend():
    """The audio system the studio drives. Tests pass their own."""
    def default():
        return command("pactl", "get-default-sink")

    def spec():
        info = server_info()
        return info.get("default_sample_specification", "") if info else ""
    return SimpleNamespace(Session=Session, devices=devices, default=default, recover=recover, spec=spec)


def device_icon(name):
    name = name.lower()
    if "bluez" in name or "headphone" in name or "headset" in name:
        return "headphones"
    if "hdmi" in name or "displayport" in name:
        return "monitor"
    if "usb" in name:
        return "usb"
    return "speaker"


class OutputList(Gtk.Box):
    """One row per stereo output: radio, device icon and name."""

    def __init__(self, changed):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.rows, self.changed = {}, changed

    def set_items(self, outputs, selected):
        for name, (row, _, _) in list(self.rows.items()):
            self.remove(row)
        self.rows, group = {}, None
        for name, label in outputs.items():
            row = Gtk.Box(spacing=12, css_classes=["device-row"])
            radio = Gtk.CheckButton(group=group)
            group = group or radio
            radio.update_property([Gtk.AccessibleProperty.LABEL], [label])
            radio.connect("toggled", lambda b: b.get_active() and self.changed())
            text_label = Gtk.Label(label=label, xalign=0, hexpand=True, ellipsize=3)
            pin = Icon("pin", 14)
            pin.add_css_class("live")
            pin.set_visible(False)
            for child in (radio, Icon(device_icon(name), 16), text_label, pin):
                row.append(child)
            self.append(row)
            self.rows[name] = (row, radio, pin)
        if not self.set_active_id(selected) and self.rows:
            next(iter(self.rows.values()))[1].set_active(True)

    def get_active_id(self):
        return next((n for n, (_, radio, _) in self.rows.items() if radio.get_active()), None)

    def get_active_text(self):
        name = self.get_active_id()
        return self.label(name) if name else ""

    def label(self, name):
        row = self.rows.get(name)
        return row[0].get_last_child().get_prev_sibling().get_label() if row else name

    def set_active_id(self, name):
        if name in self.rows:
            self.rows[name][1].set_active(True)
            return True
        return False

    def mark_pinned(self, name):
        for key, (_, _, pin) in self.rows.items():
            pin.set_visible(key == name)

    def lock(self, locked):
        for _, radio, _ in self.rows.values():
            radio.set_sensitive(not locked)


class PresetPicker(Gtk.Box):
    """‹ name ● ▾ ›: step through presets or pick one from the list."""

    def __init__(self, changed):
        super().__init__(spacing=6)
        self.names, self.changed = Gtk.StringList(), changed
        self.previous = icon_button("chevron-left", "Previous preset", size=14)
        self.following = icon_button("chevron-right", "Next preset", size=14)
        self.dropdown = Gtk.DropDown(model=self.names, hexpand=True)
        self.dropdown.update_property([Gtk.AccessibleProperty.LABEL], ["Preset"])
        self.dropdown.set_tooltip_markup(tooltip("Preset", "Choose saved settings."))
        self.edited = Gtk.Label(label="●", css_classes=["edited"], visible=False)
        self.edited.set_tooltip_text("Edited since the preset was loaded")
        display = Gtk.Box(spacing=8, css_classes=["preset"], hexpand=True)
        display.set_size_request(170, -1)
        display.append(self.dropdown)
        display.append(self.edited)
        for child in (self.previous, display, self.following):
            self.append(child)
        self.previous.connect("clicked", lambda *_: self.step(-1))
        self.following.connect("clicked", lambda *_: self.step(1))
        self.dropdown.connect("notify::selected", lambda *_: self.changed(self))

    def append_name(self, name):
        self.names.append(name)

    def ids(self):
        return [self.names.get_string(i) for i in range(self.names.get_n_items())]

    def get_active_id(self):
        item = self.dropdown.get_selected_item()
        return item.get_string() if item else None

    def set_active_id(self, name):
        if name not in self.ids():
            return False
        self.dropdown.set_selected(self.ids().index(name))
        return True

    def step(self, direction):
        count = self.names.get_n_items()
        if count:
            self.dropdown.set_selected((self.dropdown.get_selected() + direction) % count)


class SoundLayout(Gtk.Grid):
    """Equalizer and Character on the left, Output on the right; Output drops under Character when narrow."""
    __gtype_name__ = "SonixSoundLayout"

    def __init__(self, equalizer, character, output):
        super().__init__(column_spacing=14, row_spacing=12)
        self.modules, self.narrow = (equalizer, character, output), None
        self.place(False)

    def place(self, narrow):
        if narrow == self.narrow:
            return
        self.narrow = narrow
        equalizer, character, output = self.modules
        for module in self.modules:
            if module.get_parent():
                self.remove(module)
        self.attach(equalizer, 0, 0, 1, 1)
        self.attach(character, 0, 1, 1, 1)
        if narrow:
            self.attach(output, 0, 2, 1, 1)
        else:
            self.attach(output, 1, 0, 1, 2)


def module(title, icon):
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, css_classes=["module"])
    head = Gtk.Box(spacing=8)
    head.append(Icon(icon, 15))
    head.append(Gtk.Label(label=title, xalign=0, css_classes=["module-title"]))
    box.append(head)
    box.head = head
    return box


class Studio(Gtk.ApplicationWindow):
    def __init__(self, application, audio=None):
        super().__init__(application=application, title="SoniX.Pro")
        self.audio = audio or backend()
        self.set_default_size(1280, 760)
        self.add_css_class("sonix-studio")
        icons = Gtk.IconTheme.get_for_display(self.get_display())
        icons.add_search_path(str(Path(__file__).resolve().parents[1] / "desktop"))  # running from source
        self.set_icon_name("tech.ttox.SoniXPro")
        self.theme = Theme(self.get_display())
        self.session = self.audio.Session()
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="audio-control")
        self.active = self.busy = self.closing = self.loading = self.waiting = False
        self.offline = self.wanted = False
        self.failure = None  # why the last Power press failed, until the next one
        self.pending = 0
        self.revision = self.applied = 0
        self.values = FACTORY["Flat"].copy()
        self.sample_spec = ""
        self.meter_library = None
        self.quiet_since = None
        self.last_read = time.monotonic()
        self.meter_timer = self.meter_interval = 0  # no refresh until the window is on screen
        self.sliders = {}  # one Gtk.Adjustment per preset key
        for key, (low, high) in LIMITS.items():
            adjustment = Gtk.Adjustment(value=self.values[key], lower=low, upper=high,
                                        step_increment=0.5, page_increment=3)
            adjustment.connect("value-changed", self.slider_changed, key)
            self.sliders[key] = adjustment

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_child(root)
        status = self.build_status()  # first, because building the controls reports state
        self.bypass = None
        root.append(self.build_header())
        self.stack = Gtk.Stack(vexpand=True, transition_duration=150)
        settings = Gtk.Settings.get_default()
        self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE
                                       if settings is None or settings.props.gtk_enable_animations
                                       else Gtk.StackTransitionType.NONE)
        self.stack.add_named(self.scroller(self.build_sound()), "sound")
        self.stack.add_named(self.scroller(self.build_routing()), "routing")
        root.append(self.stack)
        root.append(status)
        self.scene("sound")
        self.install_shortcuts()

        for signal_name in ("map", "unmap"):
            self.connect(signal_name, self.pace_meters)
        self.connect("realize", lambda *_: self.get_surface().connect("notify::state", self.pace_meters))
        self.connect("close-request", self.request_close)
        self.connect("notify::default-width", lambda *_: GLib.idle_add(self.reflow))
        self.connect("notify::maximized", lambda *_: GLib.idle_add(self.reflow))
        self.poll = GLib.timeout_add_seconds(2, self.poll_route)
        self.discover()

    # Layout ---------------------------------------------------------------------------------

    @staticmethod
    def scroller(child):
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.AUTOMATIC,
                                    vscrollbar_policy=Gtk.PolicyType.AUTOMATIC)
        for edge in ("start", "end"):
            getattr(child, "set_margin_" + edge)(22)
        child.set_margin_top(4)
        scroll.set_child(child)
        return scroll

    def build_header(self):
        header = Gtk.Box(spacing=14, css_classes=["header"])
        wordmark = Gtk.Label(css_classes=["wordmark"])
        wordmark.set_markup("<b>SONIX</b>PRO")
        wordmark.set_margin_end(18)
        header.append(wordmark)
        switch = Gtk.Box(css_classes=["linked", "scenes"])
        self.scene_buttons = {}
        group = None
        for name, icon, label, title, sentence, key in (
                ("sound", "sliders", "Sound", "Sound", "Shape the sound", "Ctrl+1"),
                ("routing", "route", "Routing", "Routing", "Choose outputs and behaviour", "Ctrl+2")):
            content = Gtk.Box(spacing=8)
            content.append(Icon(icon, 14))
            content.append(Gtk.Label(label=label))
            button = Gtk.ToggleButton(child=content, group=group, css_classes=["scene"])
            button.set_tooltip_markup(tooltip(title, sentence, key))
            button.connect("toggled", lambda b, n=name: b.get_active() and self.scene(n))
            group = group or button
            self.scene_buttons[name] = button
            switch.append(button)
        header.append(switch)
        upgrade_presets()  # presets from an earlier release open in the current format
        self.presets = PresetPicker(self.select_profile)
        for name in FACTORY:
            self.presets.append_name(name)
        for file in sorted(preset_dir().glob("*.json")):
            if file.stem not in FACTORY:
                self.presets.append_name(file.stem)
        self.presets.set_active_id("Flat")
        self.presets.set_margin_start(18)
        header.append(self.presets)
        header.append(Gtk.Box(hexpand=True))
        self.bypass = icon_button("bypass", "Bypass", "Hear the original sound.", "B", toggle=True)
        self.bypass.connect("toggled", self.edited)
        self.save = icon_button("save", "Save preset", "Keep these settings under a name.", "Ctrl+S")
        self.save.connect("clicked", self.save_dialog)
        self.power = icon_button("power", "Power", "Turn SoniX.Pro on or off.", "Ctrl+E", css="power", size=18)
        self.power.connect("clicked", self.toggle)
        menu = Gio.Menu()
        files = Gio.Menu()
        files.append("Import preset…", "win.import")
        files.append("Export preset…", "win.export")
        menu.append_section(None, files)
        menu.append("Shortcuts", "win.shortcuts")
        menu.append("About SoniX.Pro", "win.about")
        menu.append("Quit", "win.quit")
        self.menu = Gtk.MenuButton(menu_model=menu, child=Icon("menu", 16), css_classes=["flat"])
        self.menu.set_tooltip_markup(tooltip("Menu", "Preset files, shortcuts, About and Quit."))
        self.menu.update_property([Gtk.AccessibleProperty.LABEL], ["Menu"])
        for child in (self.bypass, self.save, self.power, self.menu):
            header.append(child)
        return header

    def build_sound(self):
        eq = module("Equalizer", "wave")
        eq.head.append(Gtk.Box(hexpand=True))
        flat = icon_button("flat", "Flat", "Set every band to 0 dB.", size=14)
        flat.connect("clicked", lambda *_: [self.sliders[f"EQ{i}"].set_value(0) for i in range(10)])
        eq.head.append(flat)
        bands = [self.sliders[f"EQ{i}"] for i in range(10)]
        column = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, hexpand=True)
        self.curve = Curve(bands, self.theme, knobs={key: self.sliders[key] for key in ("Bass", "Clarity")})
        column.append(self.curve)
        row = Gtk.Box(homogeneous=True)
        self.faders = [Fader(a, hz) for a, hz in zip(bands, FREQUENCIES)]
        for fader in self.faders:
            row.append(fader)
        column.append(row)
        eq.append(column)

        character = module("Character", "dial")
        knobs = Gtk.Box(homogeneous=True, spacing=8)
        self.knobs = {}
        for name in EFFECTS:
            control = KnobControl(name, self.sliders[name], 0.0, self.theme,
                                  HINTS[name] + " Double-click to reset.")
            self.knobs[name] = control
            knobs.append(control)
        character.append(knobs)

        output = module("Output", "speaker")
        output.set_size_request(300, -1)
        master = KnobControl("Master", self.sliders["Master"], 0.0, self.theme,
                             "Overall level after processing. Your system volume stays as it is. "
                             "Double-click to reset.", fmt=lambda v: signed(v) + " dB", unit="decibels",
                             spoken=lambda v: f"Master {spoken_db(v)}")
        self.knobs["Master"] = master
        output.append(master)
        meters = Gtk.Box(spacing=16, vexpand=True)
        self.meter = Meter(self.theme)
        meters.append(self.meter)
        readings = Gtk.Grid(row_spacing=8, column_spacing=14, valign=Gtk.Align.START)
        self.readouts = []
        for i, channel in enumerate(("PEAK L", "PEAK R")):
            readings.attach(Gtk.Label(label=channel, xalign=0, css_classes=["readout", "dim"]), 0, i, 1, 1)
            value = Gtk.Label(label="−∞", xalign=1, width_chars=6, css_classes=["readout"])
            readings.attach(value, 1, i, 1, 1)
            self.readouts.append(value)
        reset = icon_button("refresh", "Reset meters", "Clear the held peaks and the CLIP light.", size=14)
        reset.connect("clicked", lambda *_: self.reset_meters())
        readings.attach(reset, 0, 2, 2, 1)
        meters.append(readings)
        output.append(meters)
        self.sound_layout = SoundLayout(eq, character, output)
        eq.set_hexpand(True)
        character.set_hexpand(True)
        return self.sound_layout

    def build_routing(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        devices_module = module("Output device", "speaker")
        devices_module.head.append(Gtk.Box(hexpand=True))
        self.follow = icon_button("follow", "Follow default output",
                                  "Play through whichever output you choose in your system settings.", toggle=True)
        self.pin = icon_button("pin", "Pin this output", "Always play through the output selected below.",
                               toggle=True)
        self.pin.set_group(self.follow)
        self.pin.set_active(True)
        for button in (self.follow, self.pin):
            button.connect("toggled", lambda *_: self.policy_changed())
            devices_module.head.append(button)
        self.output = OutputList(self.output_changed)
        devices_module.append(self.output)
        footer = Gtk.Box(spacing=10)
        self.policy_note = Gtk.Label(xalign=0, wrap=True, hexpand=True, css_classes=["dim"])
        footer.append(Icon("info", 14))
        footer.append(self.policy_note)
        self.refresh = icon_button("refresh", "Retry", "Look for outputs and reconnect to the audio system.")
        self.refresh.connect("clicked", self.retry)
        footer.append(self.refresh)
        devices_module.append(footer)
        page.append(devices_module)
        self.policy_changed()
        return page

    def build_status(self):
        bar = Gtk.Box(spacing=14, css_classes=["status"])
        self.status_dot = Gtk.Label(label="●", css_classes=["dot"])
        self.status_word = Gtk.Label(label="CHECKING", css_classes=["status-word"])
        self.status = Gtk.Label(xalign=0, ellipsize=3, hexpand=True)
        self.status_retry = icon_button("refresh", "Retry", "Reconnect to the audio system.", size=14)
        self.status_retry.connect("clicked", self.retry)
        self.status_retry.set_visible(False)
        self.status_policy = Gtk.Label(xalign=1, css_classes=["dim"])
        for child in (self.status_dot, self.status_word, self.status, self.status_retry, self.status_policy):
            bar.append(child)
        return bar

    def install_shortcuts(self):
        for name, handler in (("import", self.import_dialog), ("export", self.export_dialog),
                              ("shortcuts", self.show_shortcuts), ("about", self.show_about),
                              ("quit", lambda *_: self.close())):
            action = Gio.SimpleAction.new(name, None)
            action.connect("activate", handler)
            self.add_action(action)
        controller = Gtk.ShortcutController()
        controller.set_scope(Gtk.ShortcutScope.MANAGED)
        for trigger, callback in (
                ("<Control>1", lambda *_: self.scene("sound")), ("<Control>2", lambda *_: self.scene("routing")),
                ("<Control>e", lambda *_: self.toggle()), ("<Control>s", lambda *_: self.save_dialog()),
                ("<Control>l", lambda *_: self.speak_levels()), ("<Control>q", lambda *_: self.close()),
                ("b", lambda *_: self.bypass.is_sensitive() and self.bypass.set_active(not self.bypass.get_active())),
                ("question", lambda *_: self.show_shortcuts())):
            controller.add_shortcut(Gtk.Shortcut(trigger=Gtk.ShortcutTrigger.parse_string(trigger),
                                                 action=Gtk.CallbackAction.new(lambda *a, c=callback: c() or True)))
        self.add_controller(controller)

    def scene(self, name):
        self.stack.set_visible_child_name(name)
        if not self.scene_buttons[name].get_active():
            self.scene_buttons[name].set_active(True)
        return True

    def reflow(self):
        self.sound_layout.place(self.get_width() < NARROW if self.get_width() else False)
        return False

    def do_size_allocate(self, width, height, baseline):
        Gtk.ApplicationWindow.do_size_allocate(self, width, height, baseline)
        if (width < NARROW) != self.sound_layout.narrow:
            GLib.idle_add(self.reflow)

    def show_shortcuts(self, *_):
        sheet = Gtk.Window(title="Keyboard shortcuts", transient_for=self, modal=True, css_classes=["sonix-studio"])
        grid = Gtk.Grid(row_spacing=10, column_spacing=24, margin_top=20, margin_bottom=20,
                        margin_start=24, margin_end=24)
        for row, (key, meaning) in enumerate(SHORTCUTS):
            grid.attach(Gtk.Label(label=key, xalign=0, css_classes=["readout", "live"]), 0, row, 1, 1)
            grid.attach(Gtk.Label(label=meaning, xalign=0), 1, row, 1, 1)
        sheet.set_child(grid)
        sheet.present()
        return True

    def show_about(self, *_):
        Gtk.AboutDialog(transient_for=self, modal=True, program_name="SoniX.Pro",
                        comments="Linux audio studio", website="https://www.ttox.tech",
                        copyright="TTox.Tech · contact@ttox.tech").present()

    # State and status -----------------------------------------------------------------------

    def target(self):
        return self.output.get_active_id()

    def policy(self):
        return FOLLOW if self.follow.get_active() else PIN

    def policy_changed(self):
        follow = self.policy() == FOLLOW
        self.policy_note.set_text(
            "SoniX.Pro moves with the output you choose in your system settings. If an output disconnects, "
            "the route waits until you choose another." if follow else
            "SoniX.Pro stays on the selected output. If it disconnects, playback pauses until it returns, "
            "and nothing plays through your speakers by surprise.")
        self.output.mark_pinned(None if follow else self.target())
        self.show_status()

    def output_changed(self):
        self.output.mark_pinned(None if self.policy() == FOLLOW else self.target())
        self.recall_preset()
        self.show_status()

    def recall_preset(self):
        """Load the preset last chosen for the selected output, unless there are unsaved edits."""
        output = self.target()
        name = output_presets().get(output) if output else None
        if (not name or name == self.presets.get_active_id() or self.presets.edited.get_visible()
                or (name not in FACTORY and not (preset_dir() / (name + ".json")).exists())):
            return
        self.presets.set_active_id(name)

    def remember_preset(self, name):
        output = self.target() if hasattr(self, "output") else None
        if output:
            try:
                bind_output(output, name)
            except OSError as error:
                self.show_status(f"Could not remember the preset for this output · {error}")

    def show_status(self, message=None):
        """Show the engine state in the status line: word, output, format and policy."""
        if self.bypass is None or not hasattr(self, "output") or not hasattr(self, "follow"):
            return  # still building the window
        if self.offline:
            word, tone = "OFFLINE", "caution"
        elif self.active and self.waiting:
            word, tone = "WAITING", "caution"
        elif self.active and self.bypass.get_active():
            word, tone = "BYPASSED", "caution"
        elif self.active:
            word, tone = "ACTIVE", "live"
        else:
            word, tone = "OFF", None
        self.status_word.set_text(word)
        for css in ("live", "caution"):
            self.status_dot.remove_css_class(css)
        if tone:
            self.status_dot.add_css_class(tone)
        if message is None:
            name = self.output.label(self.session.target if self.active and self.session.target else self.target())
            if self.offline:
                message = "No audio server answered. Start PipeWire, then retry."
            elif self.failure and not self.active:
                message = self.failure
            elif self.active and self.waiting:
                message = f"{name} · waiting for the output to return"
            elif self.active and self.bypass.get_active():
                message = f"{name} · playing the original sound"
            elif self.active and self.quiet_since and time.monotonic() - self.quiet_since >= SILENCE_SECONDS:
                message = f"{name} · no audio playing"
            elif self.active:
                message = name
            elif self.output.rows:
                message = f"{name} · ready, press Power to turn on"
            else:
                message = "No stereo output found. Connect an output and retry."
            if self.sample_spec and not self.offline:
                message += " · " + self.sample_spec
        self.status.set_text(message)
        self.status_retry.set_visible(self.offline or bool(self.failure and not self.active))
        self.status_policy.set_text("Follow default output" if self.policy() == FOLLOW
                                    else "Pinned output")

    def availability(self):
        self.power.set_sensitive(not self.busy and (self.active or self.target() is not None))
        if self.active:
            self.power.add_css_class("on")
        else:
            self.power.remove_css_class("on")
        self.power.update_property([Gtk.AccessibleProperty.LABEL], [f"Power, {'on' if self.active else 'off'}"])
        self.refresh.set_sensitive(not self.busy and not self.active)
        self.status_retry.set_sensitive(not self.busy)
        self.output.lock(self.active or self.busy)
        self.follow.set_sensitive(not self.active and not self.busy)
        self.pin.set_sensitive(not self.active and not self.busy)
        self.bypass.set_sensitive(self.active and not self.waiting)
        if hasattr(self, "meter"):
            self.pace_meters()  # every state change passes here, and the meter pace follows the state

    def read_levels(self):
        now = time.monotonic()
        seconds, self.last_read = now - self.last_read, now
        if self.active and self.meter_library is None:
            self.meter_library = Meters(BUILD / "lv2" / "sonix.lv2" / "stereo.so")
        peaks = [self.meter_library.output(ch) if self.meter_library else float("-inf") for ch in (0, 1)]
        if not self.active:
            peaks = [float("-inf")] * 2
        self.meter.feed(peaks, seconds)
        for value, meter in zip(self.readouts, self.meter.channels):
            value.set_text(f"{meter.hold:.1f}" if meter.hold > FLOOR else "−∞")
        quiet = all(p <= FLOOR for p in peaks)
        if self.active and quiet:
            if self.quiet_since is None:
                self.quiet_since = now
            elif now - self.quiet_since >= SILENCE_SECONDS and not self.busy and not self.waiting:
                self.show_status()
        else:
            if self.quiet_since is not None and now - self.quiet_since >= SILENCE_SECONDS:
                self.quiet_since = None
                self.show_status()
            self.quiet_since = None
        if self.meter_pace() == self.meter_interval:
            return True
        self.meter_timer = 0  # returning False ends this timer, and pace_meters starts the next
        self.pace_meters()
        return False

    def on_screen(self):
        if not self.get_mapped():
            return False
        surface = self.get_surface()
        state = surface.get_state() if isinstance(surface, Gdk.Toplevel) else 0
        away = Gdk.ToplevelState.MINIMIZED | getattr(Gdk.ToplevelState, "SUSPENDED", 0)
        return not state & away

    def meter_pace(self):
        """Meter refresh in ms, 0 for none: the meters move only while the window shows and audio is live,
        and slow down once the route has been silent and the meters have fallen to the floor."""
        if self.closing or not self.on_screen():
            return 0
        settled = all(m.level <= FLOOR and m.hold <= FLOOR for m in self.meter.channels)
        if not self.active:
            return 0 if settled else METER_MS
        quiet = self.quiet_since is not None and time.monotonic() - self.quiet_since >= SILENCE_SECONDS
        return IDLE_METER_MS if quiet and settled else METER_MS

    def pace_meters(self, *_):
        interval = self.meter_pace()
        if interval == self.meter_interval:
            return
        if self.meter_timer:
            GLib.source_remove(self.meter_timer)
        if interval and not self.meter_interval and self.meter_library:
            for ch in (0, 1):
                self.meter_library.output(ch)  # drop peaks held while the meters were stopped
        self.meter_interval = interval
        self.meter_timer = GLib.timeout_add(interval, self.read_levels) if interval else 0

    def reset_meters(self):
        self.meter.reset()

    def speak_levels(self):
        words = []
        for side, meter in zip(("Left", "Right"), self.meter.channels):
            words.append(f"{side} {text(meter.level).replace(' dBFS', '')} dBFS" if meter.level > FLOOR
                         else f"{side} silent")
        self.announce(", ".join(words), Gtk.AccessibleAnnouncementPriority.MEDIUM)
        return True

    # Engine control -------------------------------------------------------------------------

    def job(self, fn, done, failed=None):
        self.busy = True
        self.availability()

        def finish(future):
            self.busy = False
            if self.closing:
                return False
            try:
                done(future.result())
            except Exception as error:
                self.active = bool(self.session.handle)
                if failed:
                    failed(error)
                else:
                    self.show_status(str(error))
            self.availability()
            return False
        self.pool.submit(fn).add_done_callback(lambda f: GLib.idle_add(finish, f))

    def discover(self, *_, then=None):
        selected = self.target()

        def scan():
            self.audio.recover()  # undo what a killed earlier run left behind
            return self.audio.devices(), self.audio.default(), self.audio.spec()

        def found(result):
            outputs, default, spec = result
            self.offline, self.sample_spec = False, spec
            self.output.set_items(outputs, selected if selected in outputs else default)
            self.output_changed()
            self.show_status()
            if then:
                GLib.idle_add(then)

        def lost(error):
            self.offline = True
            self.show_status()
        self.job(scan, found, lost)

    def retry(self, *_):
        """Reconnect after the audio system was interrupted, and resume the route if it was wanted."""
        resume = self.wanted and not self.active
        self.discover(then=(lambda: self.toggle() and False) if resume else None)

    def toggle(self, *_):
        if self.busy or (not self.active and self.target() is None):
            return False
        starting = not self.active
        self.wanted = starting
        self.show_status("Connecting the stereo route…" if starting else "Restoring direct playback…")
        policy = self.policy()
        follow = starting and policy == FOLLOW and not self.offline
        chosen, values, revision = self.target(), self.values.copy(), self.revision

        def work():
            # Asking the system for its default output can block, so it runs here, off the UI thread.
            target = self.audio.default() if follow else chosen
            if starting:
                self.session.open(target, values, policy)
            else:
                self.session.close()
            return target

        def done(target):
            self.active, self.waiting, self.offline = starting, False, False
            self.bypass.set_active(False)
            self.applied = revision
            self.quiet_since = None
            if starting and target != self.target():
                self.output.set_active_id(target)
            self.show_status()

        def failed(error):
            self.active = bool(self.session.handle)
            self.failure = f"Could not turn on: {error}" if starting else str(error)
            self.show_status()
            self.discover()  # a rescan tells a missing server apart from a missing output
        self.failure = None
        self.job(work, done, failed)
        return True

    def slider_changed(self, adjustment, key):
        self.values[key] = adjustment.get_value()
        if not self.loading:
            self.presets.edited.set_visible(True)
            self.edited()

    def edited(self, *_):
        self.revision += 1
        if self.pending:
            GLib.source_remove(self.pending)
        self.pending = GLib.timeout_add(65, self.apply)
        self.show_status()

    def apply(self):
        if self.busy and not self.closing:
            return True
        self.pending = 0
        if self.active and not self.closing:
            revision = self.revision
            values, dry = self.values.copy(), self.bypass.get_active()

            def done(_):
                self.applied = revision
                self.show_status()
            self.job(lambda: self.session.update(values, dry), done)
        return False

    def poll_route(self):
        if self.active and not self.busy and not self.closing:
            def checked(state):
                self.waiting = state == "waiting"
                if state == "moved":
                    self.output.set_active_id(self.session.target)
                if not self.waiting and self.applied != self.revision:
                    self.apply()
                self.show_status()
            self.job(self.session.reconcile, checked)
        return True

    # Presets --------------------------------------------------------------------------------

    def select_profile(self, picker):
        name = picker.get_active_id()
        if not name:
            return
        try:
            values = FACTORY[name] if name in FACTORY else read_preset(preset_dir() / (name + ".json"))
        except (OSError, ValueError) as error:
            self.show_status(f"Preset load failed · {error}")
            return
        self.loading = True
        for key, adjustment in self.sliders.items():
            adjustment.set_value(values[key])
        self.loading = False
        self.presets.edited.set_visible(False)
        self.remember_preset(name)
        self.edited()

    def save_dialog(self, *_):
        current = self.presets.get_active_id()
        user = current if current and current not in FACTORY else ""
        dialog = Gtk.Dialog(title="Save preset", transient_for=self, modal=True)
        entry = Gtk.Entry(placeholder_text="Preset name", max_length=64, activates_default=True, text=user)
        dialog.get_content_area().append(entry)
        error = Gtk.Label(wrap=True, max_width_chars=40)
        dialog.get_content_area().append(error)
        dialog.add_button("Cancel", Gtk.ResponseType.CANCEL)
        dialog.add_button("Save", Gtk.ResponseType.OK)
        dialog.set_default_response(Gtk.ResponseType.OK)
        confirmed = {"name": None}  # a name the listener chose to replace by pressing Save again
        entry.connect("changed", lambda *_: (error.set_text(""), confirmed.update(name=None)))

        def respond(_, response):
            if response == Gtk.ResponseType.OK:
                name = entry.get_text().strip()
                try:
                    name = save_preset(name, self.values, replace=confirmed["name"] == name)
                except PresetExists as exc:
                    confirmed["name"] = name
                    error.set_text(f"{exc} Press Save again to replace it.")
                    return
                except (OSError, ValueError) as exc:
                    # The dialog stays open and the edits stay in place, so Save can simply be retried.
                    error.set_text(str(exc))
                    self.show_status(f"Preset not saved · {exc}")
                    return
                if not self.presets.set_active_id(name):
                    self.presets.append_name(name)
                    self.presets.set_active_id(name)
                self.presets.edited.set_visible(False)
                self.show_status("Saved · " + name)
            dialog.destroy()
        dialog.connect("response", respond)
        dialog.present()
        return True

    def import_dialog(self, *_):
        dialog = Gtk.FileDialog(title="Import preset")
        only = Gtk.FileFilter(name="SoniX.Pro presets")
        only.add_pattern("*.json")
        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(only)
        dialog.set_filters(filters)

        def chosen(_, result):
            try:
                file = dialog.open_finish(result)
            except GLib.Error:
                return  # cancelled
            if file and file.get_path():
                self.import_from(Path(file.get_path()))
        dialog.open(self, None, chosen)

    def import_from(self, path):
        """Add a validated preset file to the presets and load it. An invalid file changes nothing."""
        try:
            name = import_preset(path)
        except (OSError, ValueError) as error:
            self.show_status(f"Preset not imported · {error}")
            return None
        self.presets.append_name(name)
        self.presets.set_active_id(name)  # loads it like any other preset
        self.show_status(f"Imported · {name}")
        return name

    def preset_name(self):
        """The name a file of the current sound should carry: the preset, marked when edited."""
        name = self.presets.get_active_id() or "Preset"
        return f"{name} (edited)" if self.presets.edited.get_visible() else name

    def export_dialog(self, *_):
        dialog = Gtk.FileDialog(title="Export preset", initial_name=f"{self.preset_name()}.json")

        def chosen(_, result):
            try:
                file = dialog.save_finish(result)
            except GLib.Error:
                return  # cancelled
            if file and file.get_path():
                self.export_to(Path(file.get_path()))
        dialog.save(self, None, chosen)

    def export_to(self, path):
        """Write the current sound to a portable preset file. Returns True when written."""
        try:
            export_preset(self.values, self.preset_name(), path)
        except (OSError, ValueError) as error:
            self.show_status(f"Preset not exported · {error}")
            return False
        self.show_status(f"Exported · {path.name}")
        return True

    # Quit -----------------------------------------------------------------------------------

    def request_close(self, *_):
        if not self.closing:
            self.closing = True
            self.set_sensitive(False)
            GLib.source_remove(self.poll)
            if self.meter_timer:
                GLib.source_remove(self.meter_timer)
                self.meter_timer = 0
            if self.pending:
                GLib.source_remove(self.pending)

            def finished(future):
                try:
                    future.result()
                except Exception as error:
                    print(f"Playback cleanup: {error}", file=sys.stderr)
                self.pool.shutdown(wait=False)
                self.theme.remove()
                self.destroy()
                return False
            self.pool.submit(self.session.close).add_done_callback(lambda f: GLib.idle_add(finished, f))
        return True


def run():
    app = Gtk.Application(application_id="tech.ttox.SoniXPro", flags=Gio.ApplicationFlags.DEFAULT_FLAGS)

    def activate(_):
        window = app.get_active_window() or Studio(app)
        window.present()  # a second launch focuses the running window
    app.connect("activate", activate)

    def stop():
        if app.get_active_window():
            app.get_active_window().close()
        return False
    for sig in (signal.SIGTERM, signal.SIGINT):
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, sig, stop)
    return app.run([])
