"""Own a stereo PipeWire filter in this process and control it off the audio thread."""
import ctypes
import json
import os
from pathlib import Path
import re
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

def state_file():
    root = os.getenv("XDG_STATE_HOME") or Path.home() / ".local" / "state"
    return Path(root) / "sonix-pro" / "route.json"

def configured_default():
    """Return the output the listener configured as default, even when it no longer exists."""
    found = re.search(r"value:'(.*)' type:", command("pw-metadata", "-n", "default", "0",
                                                      "default.configured.audio.sink"))
    try:
        return json.loads(found.group(1)).get("name", "") if found else ""
    except ValueError:
        return ""

def recover():
    """Undo what a SoniX.Pro route left behind when its process died without closing.

    The route records its sink and the previous default while it holds the default.
    If that sink is gone and the configured default still names it, the previous
    default comes back. Returns True when it restored something.
    """
    path = state_file()
    try:
        state = json.loads(path.read_text())
    except (OSError, ValueError):
        return False
    owned, previous = state.get("sink", ""), state.get("previous", "")
    present = json.loads(command("pactl", "-f", "json", "list", "sinks"))
    if any(s["name"] == owned for s in present):
        return False  # still running in another process
    restored = False
    if owned.startswith(PREFIX) and configured_default() == owned and previous in devices():
        command("pactl", "set-default-sink", previous)
        restored = True
    path.unlink(missing_ok=True)
    return restored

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
        self.wanted = False  # the listener asked for the route, whether or not it exists now

    def graph(self, values, dry=False):
        """Return the filter graph that processes the owned route."""
        return {"nodes": [{"type": "lv2", "name": "studio",
                  "plugin": "https://www.ttox.tech/sonix/stereo", "control": dict(values, Dry=int(dry))}],
                "inputs": ["studio:Left","studio:Right"], "outputs": ["studio:OutLeft","studio:OutRight"]}

    def inventory(self):
        """Return this route's nodes, ports and links from one graph snapshot."""
        objects = json.loads(command("pw-dump"))
        nodes = {o["info"]["props"].get("node.name"): o["id"] for o in objects
                 if o["type"].endswith(":Node")}
        ports = {o["id"]: (o["info"]["props"].get("node.id"), o["info"].get("direction"),
                           o["info"]["props"].get("audio.channel"), o["info"]["props"].get("port.monitor"))
                 for o in objects if o["type"].endswith(":Port")}
        source, destination = nodes.get(self.name + "_out"), nodes.get(self.target)
        links = [(o["id"], o["info"]) for o in objects if o["type"].endswith(":Link")
                 and o["info"]["output-node-id"] == source]
        return nodes.get(self.name), source, destination, ports, links

    def graph_state(self):
        node, _, destination, ports, links = self.inventory()
        # Linked means exactly left to left and right to right on the selected output.
        pairs = [(ports.get(l["output-port-id"], ())[2:3], ports.get(l["input-port-id"], ())[2:3])
                 for _, l in links if l["state"] in ("active", "paused")]
        to_target = all(l["input-node-id"] == destination for _, l in links)
        return node, to_target and sorted(pairs) == [(("FL",), ("FL",)), (("FR",), ("FR",))]

    def link(self):
        """Link the processed output to the selected output, channel by channel.

        The owned output never autoconnects, so the session manager cannot move it to a
        fallback device when the selected output disappears. Stray links are removed.
        """
        _, source, destination, ports, links = self.inventory()
        for link_id, l in links:
            if l["input-node-id"] != destination:
                command("pw-link", "-d", str(link_id))
        if source is None or destination is None:
            return
        present = {(l["output-port-id"], l["input-port-id"]) for _, l in links}
        for channel in ("FL", "FR"):
            out = [i for i, p in ports.items() if p[:3] == (source, "output", channel)]
            into = [i for i, p in ports.items() if p[:3] == (destination, "input", channel) and not p[3]]
            if out and into and (out[0], into[0]) not in present:
                command("pw-link", str(out[0]), str(into[0]))

    def open(self, target, values, policy=PIN):
        validate(values)
        if policy not in (FOLLOW, PIN):
            raise ValueError("Unknown output policy.")
        if self.handle:
            raise RuntimeError("Playback is already enabled.")
        recover()
        if target not in devices():
            raise RuntimeError("Selected output is unavailable.")
        self.previous = command("pactl", "get-default-sink")
        if self.previous.startswith(PREFIX):
            raise RuntimeError("Another SoniX.Pro route is active.")
        self.policy, self.values, self.dry = policy, dict(values), False
        self.start(target)
        self.wanted = True

    def start(self, target, rollback=True):
        """Create the filter for `target`, wait for both channels and take the default output.

        On failure the filter is released; with rollback the default output is returned too.
        """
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
                  "playback.props": {"node.name": self.name + "_out", "node.autoconnect": False,
                    "node.dont-move": True, "node.passive": True}}
        self.handle = self.library.sonix_open(json.dumps(config).encode())
        if not self.handle:
            raise RuntimeError("Could not create the PipeWire filter. Check the build and PipeWire LV2 support.")
        # Any failure from here on releases the filter and returns the default output.
        try:
            self.checkpoint("filter")
            deadline = time.monotonic() + 4
            while time.monotonic() < deadline:
                self.link()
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
            self.remember()
        except BaseException:
            if rollback:
                self.close()
            else:
                self.release()
            raise

    def remember(self):
        """Record the owned sink and the default to restore if this process dies."""
        path = state_file()
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        stage = path.with_suffix(".tmp")
        stage.write_text(json.dumps({"sink": self.name, "previous": self.previous}))
        os.replace(stage, path)

    def checkpoint(self, step):
        """Mark a completed activation step. Tests override this to inject failures."""

    def reconcile(self):
        """Bring the route in line with the policy. Returns off, active, waiting, moved or rebuilt.

        Call it periodically off the audio thread. In follow mode an explicit
        choice of another physical output in the system settings moves the
        processed output there once and takes the default back. After an audio
        server restart the route is rebuilt on the same output when it returns.
        """
        if not self.wanted:
            return "off"
        try:
            if self.handle and self.graph_state()[0] is None:
                self.release()  # the server restarted and took the filter with it
            if not self.handle:
                if self.target not in devices():
                    return "waiting"
                self.start(self.target, rollback=False)
                return "rebuilt"
            if self.policy == FOLLOW:
                chosen = command("pactl", "get-default-sink")
                if chosen != self.name and chosen != self.target and chosen in devices():
                    self.previous = chosen
                    self.release()
                    self.start(chosen, rollback=False)
                    return "moved"
            node, linked = self.graph_state()
            if node == self.node and not linked:
                self.link()  # a returning pinned output, or a stray link to remove
                node, linked = self.graph_state()
        except RuntimeError:
            return "waiting"  # no server yet, or the output is not ready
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
        self.wanted = False
        if self.handle:
            try:
                if command("pactl", "get-default-sink") == self.name and self.previous in devices():
                    command("pactl", "set-default-sink", self.previous)
            finally:
                self.release()
                try:
                    if json.loads(state_file().read_text()).get("sink") == self.name:
                        state_file().unlink()
                except (OSError, ValueError):
                    pass
