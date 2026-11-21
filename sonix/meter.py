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
