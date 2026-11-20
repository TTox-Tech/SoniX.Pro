"""Shared effects and desktop audio transports."""
import shutil
import subprocess
import sys
from uuid import uuid4


PRESETS = {
    "neutral": (),
    "warm": ("bass=f=120:g=3", "treble=f=6500:g=-1"),
    "voice": ("highpass=f=90", "equalizer=f=2600:t=q:w=1.2:g=3"),
    "late-night": ("acompressor=threshold=0.1:ratio=4:attack=10:release=180",),
}


def effects(preset, gain):
    return ",".join((*PRESETS[preset], f"volume={gain:g}dB",
                     "alimiter=limit=0.95:level=0:latency=1"))


def linux_live(ffmpeg, filters, output):
    pactl = shutil.which("pactl")
    if pactl is None:
        raise RuntimeError("Install pactl and start your PulseAudio or PipeWire-Pulse session.")
    if output is None:
        output = subprocess.check_output([pactl, "get-default-sink"], text=True).strip()
    if not output or output.startswith("sonix_pro_"):
        raise ValueError("Select your speakers or headphones with --sink.")

    name = f"sonix_pro_{uuid4().hex}"
    module = subprocess.check_output([
        pactl, "load-module", "module-null-sink", f"sink_name={name}",
        "sink_properties=device.description=SoniX.Pro", "rate=48000", "channels=2",
    ], text=True).strip()
    try:
        print(f"Route apps to SoniX.Pro ({name}). Playback: {output}. Ctrl+C stops.",
              flush=True)
        subprocess.run([
            ffmpeg, "-nostdin", "-v", "error", "-f", "pulse",
            "-fragment_size", "3840", "-i", f"{name}.monitor", "-af", filters,
            "-ar", "48000", "-ac", "2", "-f", "pulse", "-device", output,
            "-stream_name", "SoniX.Pro Playback", "-",
        ], check=True)
    finally:
        cleanup = subprocess.run([pactl, "unload-module", module], check=False)
        if cleanup.returncode:
            print(f"sonix: could not remove virtual sink module {module}", file=sys.stderr)


def windows_live(ffmpeg, filters, device):
    ffplay = shutil.which("ffplay")
    if ffplay is None:
        raise RuntimeError("Windows live mode requires ffplay on PATH.")
    capture = subprocess.Popen([
        ffmpeg, "-nostdin", "-v", "error", "-f", "dshow", "-audio_buffer_size", "50",
        "-i", f"audio={device}", "-af", filters, "-ar", "48000", "-ac", "2",
        "-c:a", "pcm_s16le", "-f", "wav", "pipe:1",
    ], stdout=subprocess.PIPE)
    try:
        with capture.stdout as audio:
            subprocess.run([
                ffplay, "-v", "error", "-nodisp", "-autoexit", "-i", "pipe:0",
            ], stdin=audio, check=True)
        status = capture.wait(timeout=3)
        if status:
            raise subprocess.CalledProcessError(status, capture.args)
    except subprocess.TimeoutExpired as error:
        raise RuntimeError("The playback process closed before capture stopped.") from error
    finally:
        if capture.poll() is None:
            capture.kill()
            capture.wait()
