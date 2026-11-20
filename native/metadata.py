"""Generate LV2 port declarations in processor.cpp port order."""
from pathlib import Path
import sys
from sonix.profiles import LIMITS

bundle = Path(sys.argv[1])
uri = "<https://www.ttox.tech/sonix/stereo>"
prefix = "@prefix lv2: <http://lv2plug.in/ns/lv2core#> .\n"
(bundle / "manifest.ttl").write_text(prefix + "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"
    + f"{uri} a lv2:Plugin ; lv2:binary <stereo.so> ; rdfs:seeAlso <stereo.ttl> .\n")
ports = []
for key in ["Left", "Right", "OutLeft", "OutRight", "Dry", *LIMITS]:
    audio = len(ports) < 4
    direction = "Output" if key.startswith("Out") else "Input"
    props = [f"a lv2:{direction}Port, lv2:{'Audio' if audio else 'Control'}Port",
             f"lv2:index {len(ports)}", f'lv2:symbol "{key}"', f'lv2:name "{key}"']
    if not audio:
        lo, hi = LIMITS.get(key, (0, 1))
        props.extend([f"lv2:minimum {lo}", f"lv2:maximum {hi}", "lv2:default 0"])
    ports.append("[ " + " ; ".join(props) + " ]")
(bundle / "stereo.ttl").write_text(prefix + "@prefix doap: <http://usefulinc.com/ns/doap#> .\n" +
    f'{uri} a lv2:Plugin ; doap:name "SoniX.Pro Stereo" ; lv2:port ' + ",\n".join(ports) + " .\n")
