"""Studio console widgets: icons, faders, knobs, meters and the equalizer curve, drawn with Gtk.Snapshot."""
import math
from pathlib import Path
import re

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Gsk", "4.0")
gi.require_version("Graphene", "1.0")
from gi.repository import GLib, Graphene, Gsk, Gtk

from .meter import CAUTION_DB, FLOOR, Ballistics
from .profiles import FREQUENCIES
from .response import response_db

ICONS = Path(__file__).resolve().parents[1] / "data" / "icons"
_paths = {}


def icon_path(name):
    """The parsed stroke path of a line icon from data/icons/NAME.svg, on a 24 px grid."""
    if name not in _paths:
        svg = (ICONS / f"{name}.svg").read_text()
        width = float(re.search(r'stroke-width="([0-9.]+)"', svg).group(1))
        _paths[name] = (Gsk.Path.parse(re.search(r' d="([^"]*)"', svg).group(1)), width)
    return _paths[name]


def stroke(width, cap=Gsk.LineCap.ROUND):
    line = Gsk.Stroke.new(width)
    line.set_line_cap(cap)
    line.set_line_join(Gsk.LineJoin.ROUND)
    return line


def point(x, y):
    p = Graphene.Point()
    p.init(x, y)
    return p


def rect(x, y, w, h):
    r = Graphene.Rect()
    r.init(x, y, w, h)
    return r


def arc_path(cx, cy, radius, start, end):
    """A circular arc from angle start to end (radians, clockwise on screen)."""
    builder = Gsk.PathBuilder.new()
    steps = max(2, int(abs(end - start) / 0.05))
    for i in range(steps + 1):
        a = start + (end - start) * i / steps
        x, y = cx + radius * math.cos(a), cy + radius * math.sin(a)
        (builder.move_to if i == 0 else builder.line_to)(x, y)
    return builder.to_path()


def signed(value):
    return f"{value:+.1f}" if round(value, 1) else "0.0"


def spoken_db(value):
    sign = "plus " if value > 0 else "minus " if value < 0 else ""
    return f"{sign}{abs(value):.1f} decibels"


class Icon(Gtk.Widget):
    """A line icon that takes the widget's foreground colour, so it follows the theme."""
    __gtype_name__ = "SonixIcon"

    def __init__(self, name, size=16):
        super().__init__(accessible_role=Gtk.AccessibleRole.PRESENTATION)
        self.name, self.size = name, size
        self.set_size_request(size, size)
        self.set_halign(Gtk.Align.CENTER)
        self.set_valign(Gtk.Align.CENTER)

    def do_snapshot(self, snapshot):
        path, width = icon_path(self.name)
        scale = self.size / 24
        snapshot.save()
        snapshot.translate(point((self.get_width() - self.size) / 2, (self.get_height() - self.size) / 2))
        snapshot.scale(scale, scale)
        snapshot.append_stroke(path, stroke(width), self.get_color())
        snapshot.restore()


def tooltip(title, sentence="", key=None):
    markup = f"<b>{GLib.markup_escape_text(title)}</b>"
    if sentence:
        markup += "\n" + GLib.markup_escape_text(sentence)
    if key:
        markup += f"  <tt> {GLib.markup_escape_text(key)} </tt>"
    return markup


def icon_button(name, title, sentence="", key=None, toggle=False, css="icon", size=16):
    """An icon button whose tooltip explains it and whose accessible name is the tooltip title."""
    button = (Gtk.ToggleButton if toggle else Gtk.Button)()
    button.set_child(Icon(name, size))
    button.add_css_class(css)
    button.set_tooltip_markup(tooltip(title, sentence, key))
    button.update_property([Gtk.AccessibleProperty.LABEL], [title])
    button.title = title
    if toggle:
        def named(b, *_):
            b.update_property([Gtk.AccessibleProperty.LABEL], [f"{title}, {'on' if b.get_active() else 'off'}"])
        button.connect("toggled", named)
        named(button)
    return button


def nudge(adjustment, value):
    adjustment.set_value(min(adjustment.get_upper(), max(adjustment.get_lower(), value)))


def keys(widget, adjustment, origin, step=0.5, fine=0.1, page=3.0):
    """Arrow keys move by step (fine with Shift), Page Up/Down by page and Home resets."""
    controller = Gtk.EventControllerKey()
    controller.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
    names = {"Up": 1, "Right": 1, "KP_Up": 1, "Down": -1, "Left": -1, "KP_Down": -1}

    def pressed(_, keyval, __, state):
        name = Gtk.accelerator_name(keyval, 0)
        if name in names:
            amount = fine if state & 1 else step  # GDK_SHIFT_MASK
            nudge(adjustment, round((adjustment.get_value() + names[name] * amount) * 10) / 10)
        elif name in ("Page_Up", "Page_Down"):
            nudge(adjustment, adjustment.get_value() + (page if name == "Page_Up" else -page))
        elif name in ("Home", "KP_Home"):
            adjustment.set_value(origin)
        else:
            return False
        return True
    controller.connect("key-pressed", pressed)
    widget.add_controller(controller)


class Readout(Gtk.EditableLabel):
    """A numeric readout that accepts a typed value."""

    def __init__(self, adjustment, fmt, unit=""):
        super().__init__()
        self.adjustment, self.fmt = adjustment, fmt
        self.add_css_class("readout")
        self.set_halign(Gtk.Align.CENTER)
        self.set_alignment(0.5)
        self.set_tooltip_text("Click to type a value" + (f" in {unit}" if unit else ""))
        adjustment.connect("value-changed", lambda *_: self.show())
        self.connect("notify::editing", self.committed)
        self.show()

    def show(self):
        if not self.get_editing():
            value = self.adjustment.get_value()
            self.set_text(self.fmt(value) if callable(self.fmt) else self.fmt.format(value))

    def committed(self, *_):
        if self.get_editing():
            return
        typed = self.get_text().replace("−", "-").replace("dB", "").strip()
        try:
            nudge(self.adjustment, round(float(typed) * 10) / 10)
        except ValueError:
            pass
        self.show()


class Fader(Gtk.Box):
    """One equalizer band: signed readout, vertical fader and its frequency."""

    def __init__(self, adjustment, frequency):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=6, hexpand=True)
        self.adjustment, self.frequency = adjustment, frequency
        self.readout = Readout(adjustment, signed, "decibels")
        self.scale = Gtk.Scale(orientation=Gtk.Orientation.VERTICAL, adjustment=adjustment, inverted=True,
                               draw_value=False, vexpand=True, halign=Gtk.Align.CENTER)
        self.scale.add_css_class("fader")
        self.scale.set_size_request(40, 128)
        self.scale.set_round_digits(1)
        name = f"{frequency // 1000}k" if frequency >= 1000 else str(frequency)
        label = Gtk.Label(label=name.upper(), css_classes=["readout", "dim"])
        self.scale.update_property([Gtk.AccessibleProperty.LABEL], [f"{name} hertz band"])
        keys(self.scale, adjustment, 0.0)
        adjustment.connect("value-changed", self.spoken)
        self.spoken(adjustment)
        for child in (self.readout, self.scale, label):
            self.append(child)

    def spoken(self, adjustment):
        self.scale.update_property([Gtk.AccessibleProperty.VALUE_TEXT], [spoken_db(adjustment.get_value())])


class Knob(Gtk.Widget):
    """A rotary control: vertical drag (fine with Shift), scroll, arrows, double-click resets."""
    __gtype_name__ = "SonixKnob"
    SWEEP = (math.radians(135), math.radians(405))

    def __init__(self, adjustment, origin, theme, spoken, diameter=70):
        super().__init__(accessible_role=Gtk.AccessibleRole.SLIDER, focusable=True)
        self.adjustment, self.origin, self.theme, self.spoken = adjustment, origin, theme, spoken
        self.diameter = diameter
        self.set_size_request(diameter + 16, diameter + 16)
        self.set_halign(Gtk.Align.CENTER)
        self.set_focus_on_click(True)
        adjustment.connect("value-changed", self.changed)
        drag = Gtk.GestureDrag()
        drag.connect("drag-begin", self.begin)
        drag.connect("drag-update", self.drag)
        self.add_controller(drag)
        click = Gtk.GestureClick()
        click.connect("pressed", self.clicked)
        self.add_controller(click)
        scroll = Gtk.EventControllerScroll(flags=Gtk.EventControllerScrollFlags.VERTICAL)
        scroll.connect("scroll", self.scrolled)
        self.add_controller(scroll)
        span = adjustment.get_upper() - adjustment.get_lower()
        keys(self, adjustment, origin, step=span / 64 if span <= 10 else 0.5, fine=0.1, page=span / 8)
        self.update_property([Gtk.AccessibleProperty.VALUE_MIN, Gtk.AccessibleProperty.VALUE_MAX],
                             [adjustment.get_lower(), adjustment.get_upper()])
        self.changed(adjustment)

    def changed(self, adjustment):
        value = adjustment.get_value()
        self.update_property([Gtk.AccessibleProperty.VALUE_NOW, Gtk.AccessibleProperty.VALUE_TEXT],
                             [value, self.spoken(value)])
        self.queue_draw()

    def begin(self, gesture, *_):
        self.grab_focus()
        self.start = self.adjustment.get_value()

    def drag(self, gesture, _, dy):
        fine = gesture.get_current_event_state() & 1  # GDK_SHIFT_MASK
        span = self.adjustment.get_upper() - self.adjustment.get_lower()
        nudge(self.adjustment, round((self.start - dy * span / (1200 if fine else 200)) * 10) / 10)

    def clicked(self, gesture, presses, *_):
        if presses == 2:
            self.adjustment.set_value(self.origin)

    def scrolled(self, _, __, dy):
        nudge(self.adjustment, round((self.adjustment.get_value() - dy * 0.5) * 10) / 10)
        return True

    def fraction(self, value):
        low, high = self.adjustment.get_lower(), self.adjustment.get_upper()
        return (value - low) / (high - low)

    def do_snapshot(self, snapshot):
        w, h = self.get_width(), self.get_height()
        cx, cy, r = w / 2, h / 2, self.diameter / 2
        start, end = self.SWEEP
        angle = lambda v: start + (end - start) * self.fraction(v)
        snapshot.append_stroke(arc_path(cx, cy, r + 4, start, end), stroke(3), self.theme.rgba("line"))
        a0, a1 = sorted((angle(self.origin), angle(self.adjustment.get_value())))
        if a1 - a0 > 0.01:
            snapshot.append_stroke(arc_path(cx, cy, r + 4, a0, a1), stroke(3), self.theme.rgba("accent"))
        body = Gsk.PathBuilder.new()
        body.add_circle(point(cx, cy), r - 6)
        snapshot.append_fill(body.to_path(), Gsk.FillRule.WINDING, self.theme.rgba("cap"))
        knurl = Gsk.PathBuilder.new()
        for i in range(48):
            a = i * math.tau / 48
            knurl.move_to(cx + (r - 9) * math.cos(a), cy + (r - 9) * math.sin(a))
            knurl.line_to(cx + (r - 6) * math.cos(a), cy + (r - 6) * math.sin(a))
        snapshot.append_stroke(knurl.to_path(), stroke(1), self.theme.rgba("line"))
        a = angle(self.adjustment.get_value())
        pointer = Gsk.PathBuilder.new()
        pointer.move_to(cx + (r - 26) * math.cos(a), cy + (r - 26) * math.sin(a))
        pointer.line_to(cx + (r - 13) * math.cos(a), cy + (r - 13) * math.sin(a))
        snapshot.append_stroke(pointer.to_path(), stroke(3), self.theme.rgba("accent"))
        if self.has_visible_focus():
            ring = Gsk.PathBuilder.new()
            ring.add_circle(point(cx, cy), r + 8)
            snapshot.append_stroke(ring.to_path(), stroke(2), self.theme.rgba("focus"))


class KnobControl(Gtk.Box):
    """A named knob with its readout below."""

    def __init__(self, name, adjustment, origin, theme, hint, fmt="{:.1f}", unit="", spoken=None):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=4, hexpand=True)
        spoken = spoken or (lambda v: f"{name} {v:.1f} of {adjustment.get_upper():g}")
        self.knob = Knob(adjustment, origin, theme, spoken)
        self.knob.update_property([Gtk.AccessibleProperty.LABEL], [name])
        self.knob.set_tooltip_markup(tooltip(name, hint))
        title = Gtk.Label(label=name, css_classes=["knob-name"])
        self.readout = Readout(adjustment, fmt, unit)
        for child in (self.knob, title, self.readout):
            self.append(child)


class Curve(Gtk.Widget):
    """The equalizer response on a log axis with one node per band, above the band faders.

    The axis runs half an octave beyond the outer bands, so the ten nodes fall at the
    centres of ten equal columns and each fader sits under its node.
    """
    __gtype_name__ = "SonixCurve"
    LOW, HIGH, RANGE = FREQUENCIES[0] / math.sqrt(2), FREQUENCIES[-1] * math.sqrt(2), 12.0

    def __init__(self, adjustments, theme, rate=48000, knobs=None):
        """`knobs` maps the Bass and Clarity keys to their adjustments, so the curve shows them too."""
        super().__init__(accessible_role=Gtk.AccessibleRole.IMG, hexpand=True)
        self.adjustments, self.theme, self.rate = adjustments, theme, rate
        self.knobs = knobs or {}
        self.update_property([Gtk.AccessibleProperty.LABEL], ["Equalizer response"])
        self.set_size_request(400, 150)
        for adjustment in (*adjustments, *self.knobs.values()):
            adjustment.connect("value-changed", lambda *_: self.queue_draw())
        drag = Gtk.GestureDrag()
        drag.connect("drag-begin", self.grab)
        drag.connect("drag-update", self.move)
        self.add_controller(drag)
        self.band = None

    def x(self, frequency):
        return self.get_width() * math.log(frequency / self.LOW) / math.log(self.HIGH / self.LOW)

    def y(self, db):
        return self.get_height() * (0.5 - db / (2 * self.RANGE) * 0.88)

    def gains(self):
        return [a.get_value() for a in self.adjustments]

    def grab(self, _, x, y):
        nearest = min(range(len(FREQUENCIES)), key=lambda i: abs(self.x(FREQUENCIES[i]) - x))
        self.band = nearest if abs(self.x(FREQUENCIES[nearest]) - x) < 24 else None
        self.origin = self.adjustments[nearest].get_value() if self.band is not None else 0

    def move(self, _, __, dy):
        if self.band is not None:
            per_db = self.get_height() * 0.88 / (2 * self.RANGE)
            nudge(self.adjustments[self.band], round((self.origin - dy / per_db) * 10) / 10)

    def do_snapshot(self, snapshot):
        w, h = self.get_width(), self.get_height()
        well = Gsk.RoundedRect()
        well.init_from_rect(rect(0, 0, w, h), 8)
        snapshot.push_rounded_clip(well)
        snapshot.append_color(self.theme.rgba("well"), rect(0, 0, w, h))
        grid = Gsk.PathBuilder.new()
        for db in (-12, -6, 6, 12):
            grid.move_to(0, self.y(db))
            grid.line_to(w, self.y(db))
        for decade in (100, 1000, 10000):
            grid.move_to(self.x(decade), 0)
            grid.line_to(self.x(decade), h)
        snapshot.append_stroke(grid.to_path(), stroke(1), self.theme.rgba("line"))
        zero = Gsk.PathBuilder.new()
        zero.move_to(0, self.y(0))
        zero.line_to(w, self.y(0))
        snapshot.append_stroke(zero.to_path(), stroke(1), self.theme.rgba("faint", 0.6))
        gains = self.gains()
        knobs = {key: a.get_value() for key, a in self.knobs.items()}
        line = Gsk.PathBuilder.new()
        for i in range(int(w) + 1):
            f = self.LOW * (self.HIGH / self.LOW) ** (i / max(w, 1))
            db = max(-self.RANGE * 1.1, min(self.RANGE * 1.1, response_db(gains, f, self.rate, knobs)))
            (line.move_to if i == 0 else line.line_to)(i, self.y(db))
        snapshot.append_stroke(line.to_path(), stroke(2), self.theme.rgba("accent"))
        for hz in FREQUENCIES:
            x, y = self.x(hz), self.y(response_db(gains, hz, self.rate, knobs))
            dot = Gsk.PathBuilder.new()
            dot.add_circle(point(x, y), 4.5)
            snapshot.append_fill(dot.to_path(), Gsk.FillRule.WINDING, self.theme.rgba("well"))
            snapshot.append_stroke(arc_path(x, y, 4.5, 0, math.tau), stroke(1.6), self.theme.rgba("accent"))
        snapshot.pop()


class Meter(Gtk.Widget):
    """Full-height L/R output meter, −60 to 0 dBFS, with peak hold, release and a CLIP latch."""
    __gtype_name__ = "SonixMeter"
    MARKS = (0, -6, -12, -18, -24, -36, -48, -60)

    def __init__(self, theme):
        super().__init__(accessible_role=Gtk.AccessibleRole.IMG, vexpand=True)
        self.theme = theme
        self.channels = [Ballistics(), Ballistics()]
        self.set_size_request(70, 220)
        self.set_tooltip_markup(tooltip("Output level", "How loud each channel is, in dBFS. "
                                        "CLIP stays lit after a clip until you click the meter."))
        self.update_property([Gtk.AccessibleProperty.LABEL], ["Output level"])
        click = Gtk.GestureClick()
        click.connect("pressed", lambda *_: self.reset())
        self.add_controller(click)

    def feed(self, peaks_db, seconds):
        for meter, peak in zip(self.channels, peaks_db):
            meter.update(peak, seconds)
        self.queue_draw()

    def reset(self):
        for meter in self.channels:
            meter.reset()
        self.queue_draw()

    def y(self, db, top, height):
        return top + height * min(1.0, max(0.0, -db / -FLOOR))

    def do_snapshot(self, snapshot):
        w, h = self.get_width(), self.get_height()
        top, bottom = 22, 18
        height = h - top - bottom
        bar, gap = 12, 10
        left = min(w - 2 * bar - gap - 4, 34)
        layout = self.create_pango_layout("")
        for db in self.MARKS:
            layout.set_text(f"{db}")
            snapshot.save()
            snapshot.translate(point(left - 30, self.y(db, top, height) - 7))
            snapshot.append_layout(layout, self.theme.rgba("faint"))
            snapshot.restore()
        for i, meter in enumerate(self.channels):
            x = left + i * (bar + gap)
            snapshot.append_color(self.theme.rgba("well"), rect(x, top, bar, height))
            if meter.level > FLOOR:
                y = self.y(meter.level, top, height)
                caution = self.y(CAUTION_DB, top, height)
                snapshot.append_color(self.theme.rgba("accent"), rect(x, max(y, caution), bar, top + height - max(y, caution)))
                if y < caution:
                    snapshot.append_color(self.theme.rgba("caution"), rect(x, y, bar, caution - y))
            if meter.hold > FLOOR:
                snapshot.append_color(self.theme.rgba("text"), rect(x, self.y(meter.hold, top, height) - 1, bar, 2))
            layout.set_text("LR"[i])
            snapshot.save()
            snapshot.translate(point(x + 2, h - 15))
            snapshot.append_layout(layout, self.theme.rgba("dim"))
            snapshot.restore()
        if any(m.clipped for m in self.channels):
            layout.set_text("CLIP")
            snapshot.save()
            snapshot.translate(point(left - 4, 0))
            snapshot.append_layout(layout, self.theme.rgba("clip"))
            snapshot.restore()
