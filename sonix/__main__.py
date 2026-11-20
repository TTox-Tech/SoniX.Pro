"""SoniX.Pro command line interface."""
import argparse
import json
import math
import platform
from pathlib import Path
import shutil
import subprocess
import sys

from .audio import PRESETS, effects, linux_live, windows_live


def gain_value(text):
    gain = float(text)
    if not math.isfinite(gain) or not -24 <= gain <= 12:
        raise argparse.ArgumentTypeError("expected a gain between -24 and +12 dB")
    return gain


def main():
    parser = argparse.ArgumentParser(prog="sonix", description="SoniX.Pro audio enhancer")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("studio", help="Open the native Linux desktop studio")
    probe = commands.add_parser("probe", help="Report the audio session and studio support")
    probe.add_argument("--json", action="store_true", help="Print the report as JSON")
    render = commands.add_parser("render", help="Apply effects and export a 24-bit WAV")
    render.add_argument("source", type=Path)
    render.add_argument("destination", type=Path)
    live = commands.add_parser("live", help="Process desktop audio in real time")
    live.add_argument("--sink", help="Linux playback sink name")
    live.add_argument("--capture", help="Windows DirectShow virtual cable recording device")

    for command in (render, live):
        command.add_argument("--preset", choices=PRESETS, default="neutral")
        command.add_argument("--gain", type=gain_value, default=0.0, metavar="DB")

    args = parser.parse_args()
    if args.command == "studio":
        try:
            from .studio import run
        except (ImportError, ValueError) as error:
            parser.error(f"GTK 4 and PyGObject are required: {error}")
        return run()
    if args.command == "probe":
        from .probe import probe as inspect, render
        report = inspect()
        print(json.dumps(report, indent=2) if args.json else render(report))
        return 0 if report["supported"] else 1
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        parser.error("FFmpeg must be installed and available on PATH.")
    filters = effects(args.preset, args.gain)

    try:
        system = platform.system()
        if args.command == "render":
            if not args.source.is_file():
                parser.error(f"input file does not exist: {args.source}")
            subprocess.run([
                ffmpeg, "-nostdin", "-v", "error", "-n", "-i", str(args.source.resolve()),
                "-map", "0:a:0", "-af", filters, "-c:a", "pcm_s24le", "-f", "wav",
                str(args.destination.resolve()),
            ], check=True)
        elif system == "Linux":
            if args.capture:
                parser.error("--capture is only supported on Windows.")
            linux_live(ffmpeg, filters, args.sink)
        elif system == "Windows":
            if args.sink or not args.capture:
                parser.error("Windows live mode requires --capture and uses the default playback device.")
            windows_live(ffmpeg, filters, args.capture)
        else:
            parser.error(f"live mode is unavailable on {system}.")
    except KeyboardInterrupt:
        return 130
    except subprocess.CalledProcessError as error:
        print(f"sonix: audio command exited with status {error.returncode}", file=sys.stderr)
        return 1
    except (OSError, ValueError, RuntimeError) as error:
        print(f"sonix: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
