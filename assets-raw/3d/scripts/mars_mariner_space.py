"""Mariner 6 (1969, past Mars) and Mariner 9 (1971, the first craft in orbit round another planet) from the climb to
Mars: `<prefix>-ascent`, `-deployment`, `-tpi` (Surveyor's on the Atlas-Centaur, as Mariner 10's), `-earth-mars-transit`
(Ranger's coast), `-mars-approach` (planets.py's, Mars ahead), then Mariner 6's `-mars-flyby` (planets.py's) or
Mariner 9's `-mars-orbit-injection` (planets.py's: its engine braking it into orbit) and `-mars-orbit` (planets.py's,
holding its attitude over Mars); three variants each, as frames, timed to the drawn sidecars. `LW_PREFIX` names the
mission (mariner-6, mariner-9), the craft's kind the same (mariner4.py). (shots/mariner-6.md, shots/mariner-9.md)

    blender -b --python assets-raw/3d/scripts/mm_<which>.py -- <variant> [first last] [--still t]   (LW_PREFIX set)
    blender -b --python assets-raw/3d/scripts/mars_mariner_space.py -- --sidecars
"""
import json
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "centaur"
PREFIX = os.environ.setdefault("LW_PREFIX", "mariner-6")
KIND = PREFIX

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mariner4  # noqa: E402
import planets  # noqa: E402
import ranger_space as rs  # noqa: E402
import surveyor_space  # noqa: E402


def folded(col, parent=None):
    return mariner4.build(col, parent, kind=KIND)


def opened(col):
    r = mariner4.build(col, kind=KIND)
    mariner4.set_open(1.0)
    return r


rs.PAYLOAD = dict(build=folded, root="m4", key_open=lambda f, u: mariner4.key_open(f, u), shroud_r=1.65)
import craft_models  # noqa: E402
if KIND == "mariner-6" and craft_models.MARINER6_ON:      # (the model flies in the Atlas-Centaur model's own fairing)
    rs.PAYLOAD["shroud_r"] = None
M9_MODEL = KIND == "mariner-9" and craft_models.MARINER9_ON
if M9_MODEL:                                             # (as Mariner 6's)
    rs.PAYLOAD["shroud_r"] = None


def orbiting(col):
    """In Mars orbit: with the model its dish in the second position, the platform turned to Mars."""
    r = opened(col)
    if M9_MODEL:
        craft_models.mariner9_orbit()
    return r
rs.SHIP = opened
rs.VIEW = 1.2

CLIPS_OF = {"ascent": f"{PREFIX}-ascent", "deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi",
            "transit": f"{PREFIX}-earth-mars-transit", "approach": f"{PREFIX}-mars-approach"}
if KIND == "mariner-6":
    CLIPS_OF["flyby"] = f"{PREFIX}-mars-flyby"
else:
    CLIPS_OF.update({"moi": f"{PREFIX}-mars-orbit-injection", "orbit": f"{PREFIX}-mars-orbit"})
surveyor_space.CLIPS_OF.clear()
surveyor_space.CLIPS_OF.update(CLIPS_OF)
surveyor_space.BUILD.update({
    "transit": rs.build_coast, "approach": planets.build_mars_approach,
    "flyby": lambda v, n: planets.build_flyby(v, n, "mars", opened, view=1.3),
    "moi": lambda v, n: planets.build_orbit_insertion(v, n, opened, "m4-engine", nozzle_r=0.12, planet="mars", view=1.0),
    "orbit": lambda v, n: planets.build_venus_orbit(v, n, orbiting, spin=0.0, planet="mars")})


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = rs.deploy_sidecar(clip, v) if which == "deploy" else rs.drawn(clip, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
