"""Mariner 5 (June 1967, past Venus) from the climb to the flyby: `mariner-5-ascent`, `-deployment`, `-tpi`,
`-earth-venus-transit`, `-venus-approach`, `-venus-flyby`; three variants each, as frames, timed to the drawn sidecars
(Lunar Orbiter's for the first three and the approach, Mariner 10's for the transit and the flyby). The Atlas-Agena
D: Lunar Orbiter's clips (lunar_orbiter_space.py) with Mariner 5 on the Agena through Ranger's PAYLOAD and SHIP
hooks. (shots/mariner-5.md)
- transit: Ranger's coast, the Earth falling behind.
- approach: Ranger's, with Venus growing ahead where the Moon was.
- flyby: planets.py's, past Venus's lit side.

    blender -b --python assets-raw/3d/scripts/m5_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/mariner5_space.py -- --sidecars
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import lunar_orbiter_space as los  # noqa: E402
import mariner4  # noqa: E402
import moon  # noqa: E402
import planets  # noqa: E402
import ranger_space as rs  # noqa: E402

PREFIX = "mariner-5"


def _folded(col, parent):
    return mariner4.build(col, parent, kind="mariner-5")


def _open(col):
    r = mariner4.build(col, kind="mariner-5")
    mariner4.set_open(1.0)
    return r


rs.PAYLOAD = dict(build=_folded, root="m4", key_open=lambda f, u: mariner4.key_open(f, u), shroud_r=0.98)
rs.SHIP = _open
rs.VIEW = 1.0


def build_approach(variant, n):
    """Ranger's approach with Venus ahead where the Moon was (a cloud ball half again the drawn Moon's size)."""
    rs.build_approach(variant, n)
    meshes = [o for o in bpy.data.collections["moona"].all_objects if o.type == "MESH"]
    root = next(o for o in bpy.data.collections["moona"].all_objects if o.parent is None)
    v = planets.venus(common.collection("planet"), Vector(), moon.R * 1.5)
    v.parent = root
    v.matrix_parent_inverse = Matrix()
    v.location = (0, 0, 0)
    for o in meshes:
        o.hide_render = True


CLIPS_OF = {"ascent": f"{PREFIX}-ascent", "deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi",
            "evt": f"{PREFIX}-earth-venus-transit", "approach": f"{PREFIX}-venus-approach", "flyby": f"{PREFIX}-venus-flyby"}
los.CLIPS_OF.clear()
los.CLIPS_OF.update(CLIPS_OF)
los.BUILD.update({"evt": rs.build_coast, "approach": build_approach, "flyby": lambda v, n: planets.build_flyby(v, n, "venus", _open)})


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
