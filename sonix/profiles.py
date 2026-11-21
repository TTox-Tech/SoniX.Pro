"""Portable control values for the native stereo processor."""
import json
import math
import os
from pathlib import Path
import tempfile

FREQUENCIES = (31, 62, 125, 250, 500, 1000, 2000, 4000, 8000, 16000)
Q = 1.35  # every band's peaking filter in the processor
FORMAT, VERSION = "sonix-pro-preset", 2
EFFECTS = ("Clarity", "Ambience", "Width", "Dynamics", "Bass")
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
            raise ValueError(f"{key} must be a number from {low:g} to {high:g}.")
    return dict(values)


def preset_dir():
    return Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config") / "sonix-pro" / "presets"


def preset_path(name):
    return preset_dir() / (name + ".json")

def number(value, what):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(f"{what} must be a finite number.")
    return value


def encode(values, name=""):
    """The portable preset document: self-describing bands, effects and master, nothing local."""
    values = validate(values)
    return {
        "format": FORMAT, "version": VERSION, "name": name,
        "master_db": values["Master"],
        "effects": {key: values[key] for key in EFFECTS},
        "bands": [{"frequency_hz": hz, "gain_db": values[f"EQ{i}"], "q": Q} for i, hz in enumerate(FREQUENCIES)],
    }


def decode(data):
    """Control values from a preset document of any version this build reads.

    Raises ValueError naming the first problem, so a bad file never reaches the engine."""
    if not isinstance(data, dict):
        raise ValueError("This is not a SoniX.Pro preset.")
    version = data.get("version")
    if type(version) is not int:
        raise ValueError("The preset has no format version.")
    if version > VERSION:
        raise ValueError(f"This preset uses format {version}, made by a newer SoniX.Pro. Update to open it.")
    if version == 1:
        return validate(data.get("controls"))
    if version != VERSION or data.get("format") != FORMAT:
        raise ValueError("This is not a SoniX.Pro preset.")
    effects, bands = data.get("effects"), data.get("bands")
    if not isinstance(effects, dict) or effects.keys() != set(EFFECTS):
        raise ValueError(f"The preset must set exactly these effects: {', '.join(EFFECTS)}.")
    if not isinstance(bands, list) or len(bands) != len(FREQUENCIES):
        raise ValueError(f"The preset must have {len(FREQUENCIES)} equalizer bands.")
    values = {"Master": number(data.get("master_db"), "Master gain"), **effects}
    for i, (band, hz) in enumerate(zip(bands, FREQUENCIES)):
        if not isinstance(band, dict) or band.keys() != {"frequency_hz", "gain_db", "q"}:
            raise ValueError(f"Band {i + 1} must give frequency_hz, gain_db and q.")
        frequency = number(band["frequency_hz"], f"Band {i + 1} frequency")
        q = number(band["q"], f"Band {i + 1} Q")
        if frequency <= 0 or q <= 0:
            raise ValueError(f"Band {i + 1} frequency and Q must be above zero.")
        if abs(frequency - hz) > 0.5 or abs(q - Q) > 1e-6:
            raise ValueError(f"Band {i + 1} is {frequency:g} Hz at Q {q:g}; this version plays "
                             f"{hz} Hz at Q {Q:g} only.")
        values[f"EQ{i}"] = band["gain_db"]
    return validate(values)


def parse(text):
    """Decode preset JSON text. NaN and Infinity, which JSON itself does not allow, are rejected."""
    def constant(name):
        raise ValueError(f"The preset contains {name}, which is not a number.")
    try:
        data = json.loads(text, parse_constant=constant)
    except json.JSONDecodeError as error:
        raise ValueError(f"The preset is not valid JSON: {error.msg}.") from error
    return decode(data)


def read_preset(path):
    return parse(path.read_text())

class PresetExists(ValueError):
    """A user preset of that name is already saved; saving again with replace=True replaces it."""


def check_name(name):
    name = name.strip()
    if not name or len(name) > 64 or name.startswith(".") or any(c in "/\\" or ord(c) < 32 for c in name):
        raise ValueError("Choose a name of 1–64 characters without path separators.")
    if name in FACTORY:
        raise ValueError("Choose a different name for your own preset.")
    return name


def write_atomically(dest, document, replace=False):
    """Write JSON so that `dest` holds either its previous content or the whole new document.

    The document goes to a hidden temporary file in the same folder, is flushed to disk, then
    takes the destination name in one step. Any failure leaves the previous file untouched and
    removes the temporary file."""
    directory = dest.parent
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    stage = None
    try:
        handle, stage = tempfile.mkstemp(dir=directory, prefix=".", suffix=".tmp")
        with os.fdopen(handle, "w") as tmp:
            json.dump(document, tmp, allow_nan=False, indent=2)
            tmp.flush()
            os.fsync(tmp.fileno())
        if replace:
            os.replace(stage, dest)
        else:
            os.link(stage, dest)  # fails instead of overwriting a file saved meanwhile
        folder = os.open(directory, os.O_RDONLY)
        try:
            os.fsync(folder)  # the new name itself survives a power cut
        finally:
            os.close(folder)
    except FileExistsError as error:
        raise PresetExists(f"A preset named {dest.stem} already exists.") from error
    except OSError as error:
        raise OSError(error.errno, f"Could not save {dest.stem}: {error.strerror or error}") from error
    finally:
        if stage:
            Path(stage).unlink(missing_ok=True)


def save_preset(name, values, replace=False):
    """Save values as a named user preset. An existing preset is replaced only when asked."""
    name = check_name(name)
    write_atomically(preset_path(name), encode(values, name), replace)
    return name


MAX_PRESET_BYTES = 64 * 1024  # far above any real preset; anything larger is not one


def export_preset(values, name, path):
    """Write a portable preset file anywhere the listener chooses. It holds only the sound."""
    write_atomically(Path(path), encode(values, name), replace=True)


def import_preset(path):
    """Validate a preset file and add it to the user presets. Returns the name it was saved under.

    Nothing is written unless the whole file is valid. A name already in use gets a number."""
    path = Path(path)
    if path.stat().st_size > MAX_PRESET_BYTES:
        raise ValueError("The file is too large to be a preset.")
    text = path.read_text(encoding="utf-8")
    values = parse(text)
    stated = json.loads(text).get("name")  # parse() has already proved the text is a preset object
    base = stated if isinstance(stated, str) and stated.strip() else path.name.split(".")[0]
    base = base.strip()[:60]
    if base in FACTORY:
        base += " (imported)"
    try:
        base = check_name(base)
    except ValueError:
        base = "Imported preset"
    for number in range(1, 1000):
        name = base if number == 1 else f"{base} {number}"
        if name in FACTORY or preset_path(name).exists():
            continue
        try:
            return save_preset(name, values)
        except PresetExists:
            continue  # saved by someone else meanwhile; try the next number
    raise ValueError("Too many presets share that name.")


def outputs_file():
    return preset_dir().parent / "outputs.json"


def output_presets():
    """The preset last chosen for each output, keyed by the output's stable PipeWire node name.

    The node name stays the same across restarts and however the outputs are listed."""
    try:
        data = json.loads(outputs_file().read_text())
    except (OSError, ValueError):
        return {}
    presets = data.get("presets") if isinstance(data, dict) else None
    if not isinstance(presets, dict):
        return {}
    return {output: name for output, name in presets.items() if isinstance(output, str) and isinstance(name, str)}


def bind_output(output, preset):
    """Remember `preset` for `output`. This lives apart from the presets, so exports never carry it."""
    presets = output_presets()
    if presets.get(output) != preset:
        presets[output] = preset
        write_atomically(outputs_file(), {"version": 1, "presets": presets}, replace=True)


def upgrade_presets():
    """Rewrite user presets saved in an older format in the current one, keeping their values.

    The original file stays beside it as NAME.json.v1. A file that cannot be read is left alone,
    so a damaged preset is never lost. Returns the names that were upgraded."""
    upgraded = []
    for path in sorted(preset_dir().glob("*.json")):
        try:
            text = path.read_text(encoding="utf-8")
            data = json.loads(text)
            if not isinstance(data, dict) or data.get("version") != 1:
                continue
            values = parse(text)
            backup = path.with_name(path.name + ".v1")
            if not backup.exists():
                write_atomically(backup, data)
            write_atomically(path, encode(values, path.stem), replace=True)
        except (OSError, ValueError):
            continue
        upgraded.append(path.stem)
    return upgraded
