"""Pioneer 10 (March 1972, the first to Jupiter) and Pioneer 11 (April 1973, Jupiter, then Saturn) from the climb to the
giants: `pioneer-10-ascent`, `-deployment`, `-tpi` (Surveyor's on the Atlas-Centaur, as Mariner 10's; its third stage, the
TE364-4, not drawn), `-earth-jupiter-transit` (Ranger's coast), `-jupiter-approach`, `-jupiter-flyby` (planets.py's), and
Pioneer 11's `-jupiter-saturn-transit` (the coast with Jupiter behind), `-saturn-approach`, `-saturn-flyby` (planets.py's);
three variants each, as frames, timed to the drawn sidecars (Mariner 6's). The probe spins, its booms out.
(shots/pioneer-10.md)

    blender -b --python assets-raw/3d/scripts/p10_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/pioneer10_space.py -- --sidecars
"""
import json
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "centaur"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pioneer10  # noqa: E402
import planets  # noqa: E402
import ranger_space as rs  # noqa: E402
import surveyor_space  # noqa: E402


def opened(col):
    r = pioneer10.build(col)
    pioneer10.set_open(1.0)
    return r


rs.PAYLOAD = dict(build=lambda col, parent: pioneer10.build(col, parent), root="p10", key_open=lambda f, u: pioneer10.key_open(f, u),
                  shroud_r=None if pioneer10.MODEL else 1.65)
if pioneer10.MODEL:                               # (the model brings its own D-1A fairing and stub, Mariner 10's)
    rs.PAYLOAD["shroud"] = pioneer10.craft_models.pioneer10_shroud
rs.SHIP = opened
rs.VIEW = 1.6


def jupiter_behind(variant, n):
    rs.build_coast(variant, n)
    planets.venus_behind("jupiter")


CLIPS_OF = {"ascent": "pioneer-10-ascent", "deploy": "pioneer-10-deployment", "tpi": "pioneer-10-tpi",
            "transit": "pioneer-10-earth-jupiter-transit", "japproach": "pioneer-10-jupiter-approach", "jflyby": "pioneer-10-jupiter-flyby",
            "stransit": "pioneer-10-jupiter-saturn-transit", "sapproach": "pioneer-10-saturn-approach", "sflyby": "pioneer-10-saturn-flyby"}
surveyor_space.CLIPS_OF.clear()
surveyor_space.CLIPS_OF.update(CLIPS_OF)
surveyor_space.BUILD.update({
    "transit": rs.build_coast, "japproach": lambda v, n: planets.build_planet_approach(v, n, "jupiter"),
    "jflyby": lambda v, n: planets.build_flyby(v, n, "jupiter", opened, view=1.4),
    "stransit": jupiter_behind, "sapproach": lambda v, n: planets.build_planet_approach(v, n, "saturn"),
    "sflyby": lambda v, n: planets.build_flyby(v, n, "saturn", opened, view=1.4)})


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
