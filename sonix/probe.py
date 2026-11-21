"""Report which audio session this desktop exposes and whether the studio can run on it."""
import json
from pathlib import Path
import re
import shutil
import subprocess

TOOLS = ("pactl", "pw-dump", "pw-cli")
PIPEWIRE = re.compile(r"\(on PipeWire ([0-9][0-9.]*)\)")
# PipeWire 1.4 and later load LV2 through a filter-graph plugin. Earlier
# releases build LV2 into the filter-chain module when lilv is linked in.
GRAPH_PLUGIN = Path("spa-0.2/filter-graph/libspa-filter-graph-plugin-lv2.so")
CHAIN_MODULE = Path("pipewire-0.3/libpipewire-module-filter-chain.so")


def library_roots():
    roots = [Path("/usr/lib"), Path("/usr/lib64"), Path("/usr/local/lib")]
    return roots + sorted(Path("/usr/lib").glob("*-linux-gnu*"))


def lv2_filter(roots=None):
    """Return True or False for LV2 filter support, or None when no PipeWire module was found."""
    found = False
    for root in roots or library_roots():
        if (root / GRAPH_PLUGIN).is_file():
            return True
        module = root / CHAIN_MODULE
        if module.is_file():
            found = True
            if b"liblilv" in module.read_bytes():
                return True
    return False if found else None


def classify(info, lv2=None, missing=()):
    """Summarise `pactl -f json info` output; info is None when no server answered."""
    report = {"backend": "unavailable", "version": None, "sample_spec": None,
              "lv2_filter": lv2, "missing_tools": sorted(missing)}
    if info is not None:
        name = str(info.get("server_name", ""))
        match = PIPEWIRE.search(name)
        if match:
            report.update(backend="pipewire", version=match.group(1))
        elif name.lower() == "pulseaudio":
            report.update(backend="pulseaudio", version=info.get("server_version"))
        else:
            report.update(backend="unknown", version=info.get("server_version"))
        report["sample_spec"] = info.get("default_sample_specification")
    report["supported"] = (report["backend"] == "pipewire" and lv2 is True and not missing)
    report["summary"] = summary(report)
    return report


def summary(report):
    backend = report["backend"]
    if backend == "unavailable":
        return "No audio server answered. Start PipeWire with PipeWire-Pulse and WirePlumber."
    if backend == "pulseaudio":
        return "Standalone PulseAudio is running. The studio needs PipeWire with PipeWire-Pulse."
    if backend == "unknown":
        return "The audio server is not PipeWire. The studio needs PipeWire with PipeWire-Pulse."
    if report["missing_tools"]:
        return "PipeWire is running. Install " + ", ".join(report["missing_tools"]) + "."
    if report["lv2_filter"] is False:
        return "PipeWire is running but its filter-chain cannot load LV2 plugins."
    if report["lv2_filter"] is None:
        return "PipeWire is running. LV2 filter support could not be confirmed."
    return "PipeWire is running with LV2 filter support."


def server_info():
    """Return the parsed server information, or None when no server answers."""
    try:
        result = subprocess.run(["pactl", "-f", "json", "info"], capture_output=True,
                                text=True, timeout=4)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode:
        return None
    try:
        info = json.loads(result.stdout)
    except ValueError:
        return None
    return info if isinstance(info, dict) else None


def probe():
    missing = [tool for tool in TOOLS if shutil.which(tool) is None]
    info = None if "pactl" in missing else server_info()
    return classify(info, lv2_filter(), missing)


def render(report):
    def show(value):
        if value is None:
            return "unknown"
        if isinstance(value, bool):
            return "yes" if value else "no"
        return str(value)
    rows = [("Backend", report["backend"]), ("Version", report["version"]),
            ("Default format", report["sample_spec"]), ("LV2 filter", report["lv2_filter"]),
            ("Missing tools", ", ".join(report["missing_tools"]) or "none"),
            ("Studio supported", report["supported"])]
    return "\n".join(f"{label}: {show(value)}" for label, value in rows) + "\n" + report["summary"]
