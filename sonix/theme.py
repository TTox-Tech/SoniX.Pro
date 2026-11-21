"""Studio colours and the window's style sheet: dark, light and high-contrast blocks."""
import os

from gi.repository import Gdk, Gio, GLib, Gtk

PALETTES = {
    "dark": {
        "chassis": "#0d0f11", "module": "#121518", "well": "#0a0c0e", "line": "#1d2125",
        "text": "#e6e8eb", "dim": "#8d939b", "faint": "#555b63", "cap": "#2a2f35",
        "accent": "#62d6ee", "caution": "#f0a73a", "clip": "#ff5a4a",
        "tip": "#e9ecef", "tip_text": "#111417", "focus": "#62d6ee", "trough": "#060708",
    },
    "light": {
        "chassis": "#e4e7ea", "module": "#f3f5f7", "well": "#ffffff", "line": "#cdd2d7",
        "text": "#15181b", "dim": "#4d545c", "faint": "#7d848c", "cap": "#d5dade",
        "accent": "#1c8da6", "caution": "#a65f00", "clip": "#c8281c",
        "tip": "#1b1f23", "tip_text": "#f3f5f7", "focus": "#1c8da6", "trough": "#b9c0c6",
    },
    "contrast": {
        "chassis": "#000000", "module": "#000000", "well": "#000000", "line": "#ffffff",
        "text": "#ffffff", "dim": "#ffffff", "faint": "#c8c8c8", "cap": "#3a3a3a",
        "accent": "#7fe6ff", "caution": "#ffc14d", "clip": "#ff7a6e",
        "tip": "#ffffff", "tip_text": "#000000", "focus": "#ffff00", "trough": "#9a9a9a",
    },
}

SHEET = """
.sonix-studio {{ background: {chassis}; color: {text}; font-feature-settings: "tnum"; }}
.sonix-studio .header {{ padding: 12px 22px 8px 22px; }}
.sonix-studio .wordmark {{ font-size: 19px; letter-spacing: 7px; font-weight: 300; color: {text}; }}
.sonix-studio .module {{ background: {module}; border-radius: 14px; border: 1px solid {line}; padding: 10px 16px; }}
.sonix-studio .module-title {{ color: {dim}; font-size: 13px; }}
.sonix-studio .num {{ font-family: "JetBrains Mono", "DejaVu Sans Mono", monospace; }}
.sonix-studio .dim {{ color: {dim}; }}
.sonix-studio .faint {{ color: {faint}; }}
.sonix-studio .live {{ color: {accent}; }}
.sonix-studio .caution {{ color: {caution}; }}
.sonix-studio .clip {{ color: {clip}; font-weight: bold; }}
.sonix-studio .readout {{ font-family: "JetBrains Mono", "DejaVu Sans Mono", monospace; font-size: 12px; }}
.sonix-studio .knob-name {{ font-weight: 600; color: {text}; }}
.sonix-studio .status {{ padding: 8px 24px 12px 24px; font-size: 11px; color: {dim}; }}
.sonix-studio .status-word {{ letter-spacing: 3px; font-weight: bold; color: {text}; }}
.sonix-studio .dot {{ color: {faint}; }}
.sonix-studio .dot.live {{ color: {accent}; }}
.sonix-studio .dot.caution {{ color: {caution}; }}

.sonix-studio button.icon {{ min-width: 34px; min-height: 34px; padding: 0; border-radius: 9px;
    background: {module}; border: 1px solid {line}; box-shadow: none; color: {dim}; }}
.sonix-studio button.icon:hover {{ color: {text}; border-color: {faint}; }}
.sonix-studio button.icon:checked, .sonix-studio button.icon.on {{ color: {accent};
    box-shadow: inset 0 -2px {accent}; }}
.sonix-studio button.icon:disabled {{ color: {faint}; }}
.sonix-studio button.power {{ min-width: 38px; min-height: 38px; border-radius: 19px; padding: 0;
    background: {well}; border: 2px solid {line}; color: {dim}; box-shadow: none; }}
.sonix-studio button.power.on {{ border-color: {accent}; color: {accent}; }}
.sonix-studio button.text {{ border-radius: 9px; padding: 4px 12px; background: {module};
    border: 1px solid {line}; color: {dim}; box-shadow: none; }}
.sonix-studio button.text:hover {{ color: {text}; }}

.sonix-studio .scenes {{ background: {well}; border-radius: 11px; padding: 3px; border: 1px solid {line}; }}
.sonix-studio .scenes button {{ background: none; border: none; box-shadow: none; color: {faint};
    padding: 5px 18px; border-radius: 8px; }}
.sonix-studio .scenes button:checked {{ background: {module}; color: {text}; }}
.sonix-studio .scenes button:checked image, .sonix-studio .scenes button:checked label {{ color: {text}; }}
.sonix-studio menubutton > button {{ background: none; border: none; box-shadow: none; color: {dim};
    min-width: 26px; min-height: 34px; padding: 0; }}
.sonix-studio .preset dropdown label {{ color: {text}; }}
.sonix-studio stackswitcher {{ background: {well}; border-radius: 11px; padding: 3px; border: 1px solid {line}; }}
.sonix-studio stackswitcher button {{ background: none; border: none; box-shadow: none; color: {faint};
    padding: 5px 18px; border-radius: 8px; }}
.sonix-studio stackswitcher button:checked {{ background: {module}; color: {text}; }}

.sonix-studio .preset {{ background: {well}; border-radius: 9px; border: 1px solid {line}; padding: 0 10px; }}
.sonix-studio .preset dropdown button, .sonix-studio .preset dropdown > button {{ background: none; border: none; box-shadow: none; }}
.sonix-studio .edited {{ color: {accent}; }}

.sonix-studio scale.fader trough {{ min-width: 3px; background: {trough}; border-radius: 2px; border: none; }}
.sonix-studio scale.fader highlight {{ background: none; }}
.sonix-studio scale.fader slider {{ min-width: 38px; min-height: 16px; margin: 0 -18px; border-radius: 4px;
    background: {cap}; border: 1px solid {line}; box-shadow: inset 0 -2px {accent}; }}
.sonix-studio scale.fader:focus-visible slider {{ outline: 2px solid {focus}; outline-offset: 2px; }}
.sonix-studio editablelabel {{ padding: 0; }}
.sonix-studio editablelabel text {{ background: {well}; color: {text}; }}

.sonix-studio .device-row {{ padding: 8px 6px; border-bottom: 1px solid {line}; }}
.sonix-studio checkbutton radio {{ border-color: {faint}; background: {well}; }}
.sonix-studio checkbutton radio:checked {{ background: {accent}; border-color: {accent}; color: {well}; }}
.sonix-studio *:focus-visible {{ outline: 2px solid {focus}; outline-offset: 2px; }}
.sonix-studio scrollbar.vertical slider {{ min-width: 8px; }}
.sonix-studio scrollbar.horizontal slider {{ min-height: 8px; }}

tooltip {{ background: {tip}; color: {tip_text}; border-radius: 7px; border: none; }}
tooltip label {{ color: {tip_text}; }}
"""


def variant():
    """Follow the desktop: dark unless it asks for light, high contrast when it asks for it."""
    forced = os.environ.get("SONIX_THEME")
    if forced in PALETTES:
        return forced
    scheme = contrast = 0
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SESSION)
        for key in ("color-scheme", "contrast"):
            reply = bus.call_sync("org.freedesktop.portal.Desktop", "/org/freedesktop/portal/desktop",
                                  "org.freedesktop.portal.Settings", "Read",
                                  GLib.Variant("(ss)", ("org.freedesktop.appearance", key)),
                                  None, Gio.DBusCallFlags.NONE, 500, None)
            value = reply.unpack()[0]
            while isinstance(value, GLib.Variant):
                value = value.unpack()
            if key == "color-scheme":
                scheme = int(value)
            else:
                contrast = int(value)
    except (GLib.Error, TypeError, ValueError):
        pass
    settings = Gtk.Settings.get_default()
    name = (settings.props.gtk_theme_name or "").lower() if settings else ""
    if contrast == 1 or "highcontrast" in name:
        return "contrast"
    return "light" if scheme == 2 else "dark"


class Theme:
    """One style provider for the studio, loaded with the active palette."""

    def __init__(self, display, name=None):
        self.display, self.name = display, name or variant()
        self.provider = Gtk.CssProvider()
        self.errors = []
        self.provider.connect("parsing-error", lambda _, section, error: self.errors.append(
            f"{section.to_string()}: {error.message}"))
        self.provider.load_from_string(SHEET.format(**self.palette))
        Gtk.StyleContext.add_provider_for_display(display, self.provider,
                                                  Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    @property
    def palette(self):
        return PALETTES[self.name]

    def rgba(self, key, alpha=1.0):
        colour = Gdk.RGBA()
        colour.parse(self.palette[key])
        colour.alpha = alpha
        return colour

    def remove(self):
        Gtk.StyleContext.remove_provider_for_display(self.display, self.provider)
