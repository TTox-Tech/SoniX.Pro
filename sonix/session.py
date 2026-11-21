"""Own a stereo PipeWire filter in this process and control it off the audio thread."""
import ctypes
import json
import os
from pathlib import Path
import subprocess
import time
from uuid import uuid4

from .profiles import validate

BUILD = Path(__file__).resolve().parents[1] / "build"
PREFIX = "sonix_pro_"

def command(*args):
    result = subprocess.run(args, capture_output=True, text=True, timeout=4)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"{args[0]} exited with status {result.returncode}")
    return result.stdout.strip()

def eligible(sinks):
    """Map each stereo playback endpoint's node name to a unique label.

    Node names stay distinct when descriptions repeat, so the name is the ID.
    A repeated description gets the node name appended to keep labels apart.
    SoniX.Pro's own sinks and the server's placeholder sink are excluded.
    """
    found = {s["name"]: s.get("description") or s["name"] for s in sinks
             if not s["name"].startswith(PREFIX) and s["name"] != "auto_null"
             and {"front-left", "front-right"} <= set(s["channel_map"].split(","))}
    labels = list(found.values())
    return {name: label if labels.count(label) == 1 else f"{label} · {name}"
            for name, label in found.items()}

def devices():
    return eligible(json.loads(command("pactl", "-f", "json", "list", "sinks")))

FOLLOW, PIN = "follow", "pin"


class Session:
    """One owned route. `pin` keeps the chosen output; `follow` tracks the listener's output choice."""

    def __init__(self):
        self.handle = None
        self.library = None
        self.previous = ""
        self.name = PREFIX + uuid4().hex
        self.target = ""
        self.node = None
        self.policy = PIN
        self.values = None
        self.dry = False

    def graph(self, values, dry=False):
        """Return the filter graph that processes the owned route."""
        return {"nodes": [{"type": "lv2", "name": "studio",
                  "plugin": "https://www.ttox.tech/sonix/stereo", "control": dict(values, Dry=int(dry))}],
                "inputs": ["studio:Left","studio:Right"], "outputs": ["studio:OutLeft","studio:OutRight"]}

    def graph_state(self):
        objects = json.loads(command("pw-dump"))
        nodes = {o["info"]["props"].get("node.name"): o["id"] for o in objects
                 if o["type"].endswith(":Node")}
        ports = {o["id"]: o["info"]["props"].get("audio.channel") for o in objects
                 if o["type"].endswith(":Port")}
        links = [o["info"] for o in objects if o["type"].endswith(":Link")]
        source = nodes.get(self.name + "_out")
        destination = nodes.get(self.target)
        # Linked means exactly left to left and right to right on the selected output.
        pairs = [(ports.get(link["output-port-id"]), ports.get(link["input-port-id"])) for link in links
                 if link["output-node-id"] == source and link["state"] in ("active", "paused")]
        to_target = all(link["input-node-id"] == destination for link in links
                        if link["output-node-id"] == source)
        return nodes.get(self.name), to_target and sorted(pairs) == [("FL", "FL"), ("FR", "FR")]

    def open(self, target, values, policy=PIN):
        validate(values)
        if policy not in (FOLLOW, PIN):
            raise ValueError("Unknown output policy.")
        if self.handle:
            raise RuntimeError("Playback is already enabled.")
        if target not in devices():
            raise RuntimeError("Selected output is unavailable.")
        self.previous = command("pactl", "get-default-sink")
        if self.previous.startswith(PREFIX):
            raise RuntimeError("Another SoniX.Pro route is active.")
        self.policy, self.values, self.dry = policy, dict(values), False
        self.start(target)

    def start(self, target):
        """Create the filter for `target`, wait for both channels and take the default output."""
        self.target = target
        if self.library is None:
            os.environ["LV2_PATH"] = os.pathsep.join(filter(None, (str(BUILD / "lv2"), os.getenv("LV2_PATH"))))
            self.library = ctypes.CDLL(str(BUILD / "session.so"))
            self.library.sonix_open.argtypes = [ctypes.c_char_p]
            self.library.sonix_open.restype = ctypes.c_void_p
            self.library.sonix_close.argtypes = [ctypes.c_void_p]
            self.library.sonix_close.restype = None
        config = {"node.description": "SoniX.Pro", "audio.channels": 2, "audio.position": ["FL","FR"],
                  "filter.graph": self.graph(self.values, self.dry),
                  "capture.props": {"node.name": self.name, "media.class": "Audio/Sink", "priority.session": 1},
                  "playback.props": {"node.name": self.name + "_out", "target.object": target,
                    "node.dont-fallback": True, "node.dont-move": True, "node.passive": True}}
        self.handle = self.library.sonix_open(json.dumps(config).encode())
        if not self.handle:
            raise RuntimeError("Could not create the PipeWire filter. Check the build and PipeWire LV2 support.")
        # Any failure from here on releases the filter and returns the default output.
        try:
            self.checkpoint("filter")
            deadline = time.monotonic() + 4
            while time.monotonic() < deadline:
                self.node, linked = self.graph_state()
                if self.node is not None and linked:
                    break
                time.sleep(0.08)
            else:
                raise RuntimeError("Could not connect both channels to the selected output.")
            self.checkpoint("linked")
            command("pactl", "set-default-sink", self.name)
            self.checkpoint("default")
            if command("pactl", "get-default-sink") != self.name:
                raise RuntimeError("The audio server did not accept SoniX.Pro as the default output.")
        except BaseException:
            self.close()
            raise

    def checkpoint(self, step):
        """Mark a completed activation step. Tests override this to inject failures."""

    def reconcile(self):
        """Bring the route in line with the policy. Returns off, active, waiting or moved.

        Call it periodically off the audio thread. In follow mode an explicit
        choice of another physical output in the system settings moves the
        processed output there once and takes the default back.
        """
        if not self.handle:
            return "off"
        if self.policy == FOLLOW:
            chosen = command("pactl", "get-default-sink")
            if chosen != self.name and chosen != self.target and chosen in devices():
                self.previous = chosen
                self.release()
                self.start(chosen)
                return "moved"
        node, linked = self.graph_state()
        return "active" if node == self.node and linked else "waiting"

    def update(self, values, dry=False):
        validate(values)
        self.values, self.dry = dict(values), dry
        if self.handle:
            # Match the node name again after a server restart to avoid acting on a reused ID.
            node, linked = self.graph_state()
            if node != self.node or not linked:
                raise RuntimeError("Selected output disconnected. Disable and retry when it returns.")
            params = []
            for key, value in dict(values, Dry=int(dry)).items():
                params.extend(["studio:" + key, float(value)])
            command("pw-cli", "set-param", str(node), "Props", json.dumps({"params": params}))

    def release(self):
        """Destroy the filter without touching the default output."""
        if self.handle:
            self.library.sonix_close(self.handle)
            self.handle = self.node = None

    def close(self):
        if self.handle:
            try:
                if command("pactl", "get-default-sink") == self.name and self.previous in devices():
                    command("pactl", "set-default-sink", self.previous)
            finally:
                self.release()
