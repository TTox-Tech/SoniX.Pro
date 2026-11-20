"""Measure the audited Linux CLI using temporary fixtures and a private PipeWire server."""
# TTox.Tech · contact@ttox.tech · https://www.ttox.tech
import math
import os
from pathlib import Path
import select
import signal
import struct
import subprocess
import sys
import tempfile
import time
import wave

REPOSITORY = Path(__file__).resolve().parents[2]


def render_peaks(directory):
    for amplitude in (0.25, 0.99):
        source = directory / f"source-{amplitude}.wav"
        output = directory / f"result-{amplitude}.wav"
        samples = [
            round(32767 * amplitude * math.sin(2 * math.pi * 1000 * i / 48000))
            for i in range(48000)
        ]
        with wave.open(str(source), "wb") as fixture:
            fixture.setparams((1, 2, 48000, 0, "NONE", "uncompressed"))
            fixture.writeframes(struct.pack("<48000h", *samples))
        subprocess.run(
            [sys.executable, "-m", "sonix", "render", str(source), str(output)],
            check=True, cwd=REPOSITORY, timeout=10,
        )
        decoded = subprocess.check_output(
            ["ffmpeg", "-v", "error", "-i", str(output), "-f", "f32le", "pipe:1"],
            timeout=10,
        )
        peak = max(abs(value) for value, in struct.iter_unpack("<f", decoded))
        print(f"input peak {max(map(abs, samples)) / 32768:.8f}, output peak {peak:.8f}, "
              f"frames {len(decoded) // 4}")


def stop_group(process):
    if process.poll() is None:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait(timeout=5)


def inspect_shutdown(directory):
    env = dict(os.environ, XDG_RUNTIME_DIR=str(directory), PIPEWIRE_RUNTIME_DIR=str(directory),
               XDG_CONFIG_HOME=str(directory), XDG_STATE_HOME=str(directory),
               PULSE_SERVER=f"unix:{directory}/pulse/native", PIPEWIRE_REMOTE="pipewire-0")

    def pactl(*args):
        return subprocess.check_output(["pactl", *args], env=env, text=True,
                                       stderr=subprocess.DEVNULL, timeout=3).strip()

    servers = []
    try:
        for command in ("pipewire", "pipewire-pulse"):
            servers.append(subprocess.Popen([command], env=env, stdout=subprocess.DEVNULL,
                                            stderr=subprocess.DEVNULL, start_new_session=True))
            time.sleep(0.4)
        for _ in range(30):
            try:
                pactl("info")
                break
            except subprocess.CalledProcessError:
                time.sleep(0.1)
        else:
            raise RuntimeError("The private audio server did not become ready")
        pactl("load-module", "module-null-sink", "sink_name=audit_reference")
        for termination in (signal.SIGINT, signal.SIGTERM, signal.SIGKILL):
            process = subprocess.Popen(
                [sys.executable, "-u", "-m", "sonix", "live", "--sink", "audit_reference"],
                cwd=REPOSITORY, env=env, text=True, stdout=subprocess.PIPE, start_new_session=True,
            )
            try:
                if not select.select([process.stdout], [], [], 5)[0] or not process.stdout.readline():
                    raise RuntimeError("The prototype did not announce a route")
                time.sleep(0.6)
                if process.poll() is not None or pactl("list", "short", "sinks").count("sonix_pro_") != 1:
                    raise RuntimeError("Expected one live process with one registered virtual sink")
                os.killpg(process.pid, termination)
                process.wait(timeout=5)
                time.sleep(0.3)
                count = pactl("list", "short", "sinks").count("sonix_pro_")
                print(f"{termination.name}: status {process.returncode}, remaining SoniX sinks {count}")
            finally:
                stop_group(process)
                process.stdout.close()
            for module in pactl("list", "short", "modules").splitlines():
                if "sink_name=sonix_pro_" in module:
                    pactl("unload-module", module.split()[0])
    finally:
        for server in reversed(servers):
            stop_group(server)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="sonix-source-audit-") as temp:
        render_peaks(Path(temp))
        inspect_shutdown(Path(temp))
