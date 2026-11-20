"""Portable control values for the native stereo processor."""
import json
import math
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

FREQUENCIES = (31, 62, 125, 250, 500, 1000, 2000, 4000, 8000, 16000)
EFFECTS = ("Clarity", "Ambience", "Width", "Dynamics", "Bass")
LABELS = ("Clarity", "Ambience", "Surround sound", "Dynamic boost", "Bass boost")
LIMITS = {"Master": (-20, 12), **dict.fromkeys(EFFECTS, (0, 10)),
          **{f"EQ{i}": (-12, 12) for i in range(10)}}
FLAT = dict.fromkeys(LIMITS, 0)
FACTORY = {
    "Flat": FLAT,
    "Warm": {**FLAT, "Master": -2, "Bass": 4, "Clarity": 1, "EQ2": 1},
    "Speech": {**FLAT, "Clarity": 5, "Dynamics": 2, "EQ0": -5, "EQ1": -3},
    "Cinema": {**FLAT, "Master": -3, "Bass": 4, "Ambience": 3, "Width": 5},
}

def validate(values):
    if not isinstance(values, dict) or values.keys() != LIMITS.keys():
        raise ValueError("Unexpected controls in preset.")
    for key, (low, high) in LIMITS.items():
        value = values[key]
        if type(value) not in (float, int) or not math.isfinite(value) or not low <= value <= high:
            raise ValueError(f"Invalid {key} value.")
    return values

def preset_dir():
    return Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config") / "sonix-pro" / "presets"

def read_preset(path):
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Unsupported preset version.")
    return validate(data.get("controls"))

def save_preset(name, values):
    name = name.strip()
    if not name or len(name)>64 or name.startswith(".") or any(c in "/\\" or ord(c)<32 for c in name):
        raise ValueError("Choose a name of 1–64 characters without path separators.")
    if name in FACTORY:
        raise ValueError("Choose a different name for your own preset.")
    directory = preset_dir()
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    dest = directory / (name + ".json")
    with NamedTemporaryFile(dir=directory, mode="w", delete=False) as tmp:
        stage = Path(tmp.name)
        try:
            json.dump({"version": 1, "controls": validate(values)}, tmp, allow_nan=False)
            tmp.flush()
            os.fsync(tmp.fileno())
            try:
                os.link(stage, dest)
            except FileExistsError as error:
                raise ValueError("That preset already exists. Choose another name.") from error
        finally:
            stage.unlink(missing_ok=True)
    return name
