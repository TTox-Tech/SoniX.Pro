"""Read the processor's peak and gain-reduction meters and express them in dBFS."""
import ctypes
import math

FLOOR = -60.0  # readings below this show as silence


def dbfs(peak):
    """Convert a linear sample peak to dBFS, or -inf for silence."""
    return 20 * math.log10(peak) if peak > 0 else float("-inf")


def text(db):
    """Format a dBFS reading for display."""
    return f"{db:.1f} dBFS" if db > FLOOR else "−∞ dBFS"


class Meters:
    """Reads the meters published by the loaded stereo processor. Each read resets that meter."""

    def __init__(self, library_path):
        self.library = ctypes.CDLL(str(library_path))
        for name in ("sonix_read_peak", "sonix_read_input_peak"):
            function = getattr(self.library, name)
            function.argtypes, function.restype = [ctypes.c_uint], ctypes.c_float
        self.library.sonix_read_reduction_db.argtypes = []
        self.library.sonix_read_reduction_db.restype = ctypes.c_float

    def output(self, channel):
        return dbfs(self.library.sonix_read_peak(channel))

    def input(self, channel):
        return dbfs(self.library.sonix_read_input_peak(channel))

    def reduction(self):
        return float(self.library.sonix_read_reduction_db())


HOLD_SECONDS = 1.5
RELEASE_DB_PER_SECOND = 20.0
CAUTION_DB = -6.0  # bars turn amber above this
CLIP_DB = 0.0


class Ballistics:
    """Display dynamics for one meter channel: instant rise, 20 dB/s release, 1.5 s peak hold, clip latch."""

    def __init__(self):
        self.level = self.hold = float("-inf")
        self.held_for = 0.0
        self.clipped = False

    def update(self, peak_db, seconds):
        """Feed the peak measured over the last `seconds` and advance the display."""
        fallen = self.level - RELEASE_DB_PER_SECOND * seconds
        self.level = max(peak_db, fallen if fallen > FLOOR else float("-inf"))
        self.held_for += seconds
        if peak_db >= self.hold or self.held_for >= HOLD_SECONDS:
            self.hold, self.held_for = self.level, 0.0
        if peak_db >= CLIP_DB:
            self.clipped = True

    def reset(self):
        self.__init__()
