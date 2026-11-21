#!/usr/bin/env bash
# Install into a scratch prefix the way `make install` does for a normal user, then check
# that the menu entry, icon and launcher work from there and that uninstall removes them.
# TTox.Tech · contact@ttox.tech · www.ttox.tech
set -eu
cd "$(dirname "$(realpath "$0")")/.."
root=$(mktemp -d)
trap 'rm -rf -- "$root"' EXIT
make -s install DESTDIR="$root" PREFIX=/usr >/dev/null
python3 - "$root/usr" <<'PY'
import os, stat, subprocess, sys
from pathlib import Path
import gi
from gi.repository import GLib
prefix = Path(sys.argv[1])
entry = GLib.KeyFile()
entry.load_from_file(str(prefix / "share/applications/tech.ttox.SoniXPro.desktop"), GLib.KeyFileFlags.NONE)
group = "Desktop Entry"
get = lambda key: entry.get_string(group, key)
assert get("Type") == "Application" and get("Name") == "SoniX.Pro" and get("Terminal") == "false"
assert get("Categories").endswith(";") and "Audio" in get("Categories").split(";")
assert get("StartupWMClass") == "tech.ttox.SoniXPro", "the window must match its menu entry"
launcher = prefix / "bin" / get("Exec").split()[0]
assert launcher.is_file() and os.access(launcher, os.X_OK), launcher
assert (prefix / "share/icons/hicolor/scalable/apps" / (get("Icon") + ".svg")).is_file()
print("ok · S06.08 the menu entry names an installed launcher and icon")
app = prefix / "lib/sonix-pro"
assets = subprocess.run([sys.executable, "-c",
    "from sonix.widgets import ICONS; from sonix.session import BUILD; "
    "print(all(p.is_file() for p in (ICONS / 'power.svg', BUILD / 'session.so', "
    "BUILD / 'lv2/sonix.lv2/stereo.so', BUILD / 'lv2/sonix.lv2/manifest.ttl')))"],
    cwd=app, capture_output=True, text=True)
assert assets.stdout.strip() == "True", assets.stderr
help_text = subprocess.run([str(launcher), "--help"], capture_output=True, text=True)
assert help_text.returncode == 0 and "usage" in help_text.stdout, help_text.stderr
print("ok · S06.08 the installed launcher starts the studio from its own folder with its icons and engine")
special = [p for p in prefix.rglob("*") if p.is_file() and p.stat().st_mode & (stat.S_ISUID | stat.S_ISGID)]
assert not special, special
print("ok · S06.08 nothing installed asks for raised privileges")
PY
make -s uninstall DESTDIR="$root" PREFIX=/usr >/dev/null
left=$(find "$root" -type f | wc -l)
[[ $left -eq 0 ]] || { find "$root" -type f; exit 1; }
echo "ok · S06.08 uninstall removes every installed file"
