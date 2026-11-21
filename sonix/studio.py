"""Linux desktop playback studio. GTK stays on the UI thread."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import math
import signal
import sys

import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gio, GLib, Gtk

from .profiles import EFFECTS, FACTORY, FREQUENCIES, LABELS, LIMITS, preset_dir, read_preset, save_preset
from .session import BUILD, Session, command, devices, recover

class Studio(Gtk.ApplicationWindow):
    def __init__(self, application):
        super().__init__(application=application, title="SoniX.Pro")
        self.set_default_size(780, 630)
        self.session = Session()
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="audio-control")
        self.active = self.busy = self.closing = self.loading = self.waiting = False
        self.pending = 0
        self.revision = self.applied = 0
        self.values = FACTORY["Flat"].copy()
        self.sliders = {}
        self.meter_library = None
        self.meters = []
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        for edge in ("start", "end", "top", "bottom"):
            getattr(root, "set_margin_" + edge)(18)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_child(root)
        self.set_child(scroll)
        title = Gtk.Label(label="SoniX.Pro", xalign=0)
        title.add_css_class("title-1")
        root.append(title)
        self.status = Gtk.Label(label="Checking audio session…", xalign=0, wrap=True)
        root.append(self.status)
        row = Gtk.Box(spacing=8)
        root.append(row)
        self.output = Gtk.ComboBoxText(hexpand=True)
        self.pair_label(row, "_Output", self.output)
        self.refresh = self.button(row, "Refresh", self.discover)
        row = Gtk.Box(spacing=8)
        root.append(row)
        self.power = self.button(row, "Enable playback", self.toggle)
        self.power.add_css_class("suggested-action")
        self.bypass = Gtk.ToggleButton(label="Dry bypass")
        self.bypass.connect("toggled", self.edited)
        row.append(self.bypass)
        self.button(row, "Quit", lambda *_: self.close())
        row = Gtk.Box(spacing=8)
        root.append(row)
        self.presets = Gtk.ComboBoxText(hexpand=True)
        self.pair_label(row, "_Preset", self.presets)
        for name in FACTORY:
            self.presets.append(name, name)
        for file in sorted(preset_dir().glob("*.json")):
            if file.stem not in FACTORY:
                self.presets.append(file.stem, file.stem)
        self.presets.set_active_id("Flat")
        self.presets.connect("changed", self.select_profile)
        self.button(row, "Save as…", self.save_dialog)
        self.dirty = Gtk.Label(xalign=0)
        root.append(self.dirty)
        # Breeze's 6 px scrollbar thumb, 10 px border and −18 px margins
        # sum to a negative cross-axis request. Keep the long axis themed.
        self.add_css_class("sonix-studio")
        self.scroll_style = Gtk.CssProvider()
        self.scroll_style.load_from_data(
            b".sonix-studio scrollbar.vertical slider { min-width: 8px; }"
            b".sonix-studio scrollbar.horizontal slider { min-height: 8px; }"
        )
        Gtk.StyleContext.add_provider_for_display(
            self.get_display(), self.scroll_style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        pages = Gtk.Notebook()
        root.append(pages)
        for label, entries in [
            ("Effects", list(zip(EFFECTS, LABELS)) + [("Master", "Master gain · dB")]),
            ("Equalizer", [(f"EQ{i}", f"{hz:,} Hz · dB") for i, hz in enumerate(FREQUENCIES)])
        ]:
            grid = Gtk.Grid(column_spacing=12, row_spacing=5, margin_top=12, margin_bottom=12, margin_start=10, margin_end=10)
            for i, (key, text) in enumerate(entries):
                lo, hi = LIMITS[key]
                slider = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, lo, hi, 0.5)
                slider.set_hexpand(True)
                slider.set_draw_value(True)
                slider.set_digits(1)
                slider.set_value_pos(Gtk.PositionType.RIGHT)
                lab = Gtk.Label(label=text, xalign=0)
                lab.set_mnemonic_widget(slider)
                slider.update_property([Gtk.AccessibleProperty.LABEL], [text])
                slider.set_value(self.values[key])
                slider.connect("value-changed", self.slider_changed, key)
                self.sliders[key] = slider
                grid.attach(lab, 0, i, 1, 1)
                grid.attach(slider, 1, i, 1, 1)
            pages.append_page(grid, Gtk.Label(label=label))
        meters = Gtk.Grid(column_spacing=12, row_spacing=4)
        root.append(meters)
        for i, channel in enumerate(("Left", "Right")):
            level = Gtk.LevelBar(min_value=0, max_value=60, hexpand=True)
            lab = Gtk.Label(label=channel + " output", xalign=0)
            reading = Gtk.Label(label="−∞ dBFS", width_chars=10)
            meters.attach(lab, 0, i, 1, 1)
            meters.attach(level, 1, i, 1, 1)
            meters.attach(reading, 2, i, 1, 1)
            self.meters.append((level, reading))
        self.meter_timer = GLib.timeout_add(120, self.read_levels)
        self.connect("close-request", self.request_close)
        self.poll = GLib.timeout_add_seconds(2, self.poll_route)
        self.discover()

    @staticmethod
    def pair_label(row, text, widget):
        label = Gtk.Label(label=text, use_underline=True)
        label.set_mnemonic_widget(widget)
        row.append(label)
        row.append(widget)

    @staticmethod
    def button(row, text, handler):
        btn = Gtk.Button(label=text)
        row.append(btn)
        btn.connect("clicked", handler)
        return btn

    def read_levels(self):
        if self.active and self.meter_library is None:
            self.meter_library = ctypes.CDLL(str(BUILD / "lv2" / "sonix.lv2" / "stereo.so"))
            self.meter_library.sonix_read_peak.argtypes = [ctypes.c_uint]
            self.meter_library.sonix_read_peak.restype = ctypes.c_float
        for channel, (meter, label) in enumerate(self.meters):
            peak = self.meter_library.sonix_read_peak(channel) if self.meter_library else 0
            db = 20 * math.log10(peak) if peak > 0 and self.active else float("-inf")
            meter.set_value(max(0, min(60, db + 60)))
            label.set_text(f"{db:.1f} dBFS" if db > -60 else "−∞ dBFS")
        return True

    def availability(self):
        self.power.set_label("Disable playback" if self.active else "Enable playback")
        self.power.set_sensitive(not self.busy and (self.active or self.output.get_active_id() is not None))
        self.refresh.set_sensitive(not self.busy and not self.active)
        self.output.set_sensitive(not self.active and not self.busy)
        self.bypass.set_sensitive(self.active and not self.waiting)

    def job(self, fn, done):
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
                self.status.set_text(str(error))
            self.availability()
            return False
        self.pool.submit(fn).add_done_callback(lambda f: GLib.idle_add(finish, f))

    def discover(self, *_):
        selected = self.output.get_active_id()
        def found(result):
            outputs, default = result
            self.output.remove_all()
            for key, label in outputs.items():
                self.output.append(key, label)
            self.output.set_active_id(selected if selected in outputs else default)
            if self.output.get_active_id() is None and outputs:
                self.output.set_active(0)
            self.status.set_text("Off · select an output and enable playback." if outputs else "No stereo output found. Connect an output and refresh.")
        def scan():
            recover()  # undo what a killed earlier run left behind
            return devices(), command("pactl", "get-default-sink")
        self.job(scan, found)

    def toggle(self, *_):
        if self.busy:
            return
        starting = not self.active
        self.status.set_text("Connecting stereo route…" if starting else "Restoring playback…")
        target, values, revision = self.output.get_active_id(), self.values.copy(), self.revision
        def work():
            if starting:
                self.session.open(target, values)
            else:
                self.session.close()
        def done(_):
            self.active = starting
            self.waiting = False
            self.bypass.set_active(False)
            self.applied = revision
            self.status.set_text("Active · " + self.output.get_active_text() if starting else "Off · audio route released.")
        self.job(work, done)

    def slider_changed(self, slider, key):
        self.values[key] = slider.get_value()
        if not self.loading:
            self.dirty.set_text("Edited preset")
            self.edited()

    def edited(self, *_):
        self.revision += 1
        if self.pending:
            GLib.source_remove(self.pending)
        self.pending = GLib.timeout_add(65, self.apply)

    def apply(self):
        if self.busy and not self.closing:
            return True
        self.pending = 0
        if self.active and not self.closing:
            revision = self.revision
            values, dry = self.values.copy(), self.bypass.get_active()
            def done(_):
                self.applied = revision
                self.status.set_text(("Dry bypass · " if dry else "Active · ") + self.output.get_active_text())
            self.job(lambda: self.session.update(values, dry), done)
        return False

    def poll_route(self):
        if self.active and not self.busy and not self.closing:
            def checked(state):
                self.waiting = state == "waiting"
                if self.waiting:
                    self.status.set_text("Waiting for selected output · disable to release the route.")
                elif self.applied != self.revision:
                    self.apply()
                else:
                    self.status.set_text(("Dry bypass · " if self.bypass.get_active() else "Active · ") + self.output.get_active_text())
            self.job(self.session.reconcile, checked)
        return True

    def select_profile(self, combo):
        name = combo.get_active_id()
        if not name:
            return
        try:
            values = FACTORY[name] if name in FACTORY else read_preset(preset_dir() / (name + ".json"))
        except (OSError, ValueError) as error:
            self.dirty.set_text(f"Preset load failed · {error}")
            return
        self.loading = True
        for key, slider in self.sliders.items():
            slider.set_value(values[key])
        self.loading = False
        self.dirty.set_text("")
        self.edited()

    def save_dialog(self, *_):
        dialog = Gtk.Dialog(title="Save new preset", transient_for=self, modal=True)
        entry = Gtk.Entry(placeholder_text="Preset name", max_length=64, activates_default=True)
        dialog.get_content_area().append(entry)
        error = Gtk.Label(wrap=True)
        dialog.get_content_area().append(error)
        dialog.add_button("Cancel", Gtk.ResponseType.CANCEL)
        dialog.add_button("Save", Gtk.ResponseType.OK)
        dialog.set_default_response(Gtk.ResponseType.OK)
        def respond(_, response):
            if response == Gtk.ResponseType.OK:
                name = entry.get_text().strip()
                try:
                    name = save_preset(name, self.values)
                except (OSError, ValueError) as exc:
                    error.set_text(str(exc))
                    return
                if not self.presets.set_active_id(name):
                    self.presets.append(name, name)
                    self.presets.set_active_id(name)
                self.dirty.set_text("Saved · " + name)
            dialog.destroy()
        dialog.connect("response", respond)
        dialog.present()

    def request_close(self, *_):
        if not self.closing:
            self.closing = True
            self.set_sensitive(False)
            GLib.source_remove(self.poll)
            GLib.source_remove(self.meter_timer)
            if self.pending:
                GLib.source_remove(self.pending)
            def finished(future):
                try:
                    future.result()
                except Exception as error:
                    print(f"Playback cleanup: {error}", file=sys.stderr)
                self.pool.shutdown(wait=False)
                Gtk.StyleContext.remove_provider_for_display(self.get_display(), self.scroll_style)
                self.destroy()
                return False
            self.pool.submit(self.session.close).add_done_callback(lambda f: GLib.idle_add(finished, f))
        return True

def run():
    app = Gtk.Application(application_id="tech.ttox.SoniXPro", flags=Gio.ApplicationFlags.DEFAULT_FLAGS)
    def activate(_):
        window = app.get_active_window() or Studio(app)
        window.present()
    app.connect("activate", activate)
    def stop():
        if app.get_active_window():
            app.get_active_window().close()
        return False
    for sig in (signal.SIGTERM, signal.SIGINT):
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, sig, stop)
    return app.run([])
