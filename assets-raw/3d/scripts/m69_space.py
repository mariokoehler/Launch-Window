"""Mars M-69 (March and April 1969: two orbiters, both lost when their Protons failed) from the climb to Mars orbit:
`mars-m69-ascent`, `-deployment`, `-tpi` (Luna 15's, the Proton with the Block D), `-earth-mars-transit` (Ranger's coast),
`-mars-approach`, `-mars-orbit-injection`, `-mars-orbit` (planets.py's, as Mariner 9's); three variants each, as frames,
timed to the drawn sidecars. (shots/mars-m69.md)

    blender -b --python assets-raw/3d/scripts/m69_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/m69_space.py -- --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_PROTON"] = "ye8"            # the plain fairing
os.environ["LW_PREFIX"] = "mars-m69"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import luna15_space as l15  # noqa: E402
import mars2  # noqa: E402
import planets  # noqa: E402
import ranger_space as rs  # noqa: E402
import zond5_flight  # noqa: E402


def folded(col, parent=None):
    return mars2.orbiter(col, parent, name="m69", kind="m69")


def opened(col):
    r = mars2.orbiter(col, name="m69", kind="m69")
    mars2.set_open(1.0, "m69")
    return r


zond5_flight.PAYLOAD_BUILD = folded
import craft_models  # noqa: E402
if craft_models.MARS69_ON:  # (the user's M-69 fits the Proton-K model's planetary fairing: 8.1 cm)
    zond5_flight.proton.PLAIN = "model"
l15.SHIP_ROOT = "m69"
rs.SHIP = opened
rs.VIEW = 1.6

l15.CLIPS_OF.clear()
l15.CLIPS_OF.update({"ascent": "mars-m69-ascent", "deploy": "mars-m69-deployment", "tpi": "mars-m69-tpi",
                     "transit": "mars-m69-earth-mars-transit", "approach": "mars-m69-mars-approach",
                     "moi": "mars-m69-mars-orbit-injection", "orbit": "mars-m69-mars-orbit"})
l15.BUILD.update({
    "transit": rs.build_coast, "approach": planets.build_mars_approach,
    "moi": lambda v, n: planets.build_orbit_insertion(v, n, opened, "m69-engine", nozzle_r=0.3, planet="mars", view=1.8),
    "orbit": lambda v, n: planets.build_venus_orbit(v, n, opened, spin=0.0, planet="mars")})


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        l15.write_sidecars()
