"""The Veneras on the Proton (Venera 7 on its Molniya is drawn on the Proton too, see shots/venera-7.md) from the climb
to Venus: `<prefix>-ascent`, `-deployment`, `-tpi` (Luna 15's clips, luna15_space.py, with the Venera on the Block D
through zond5_flight's PAYLOAD_BUILD), `-earth-departure` (planets.py's, from the Block D), `-earth-venus-transit`
(Ranger's coast), `-venus-orbit` (planets.py's, holding its attitude: the radar to Venus); three variants each,
as frames, timed to the drawn sidecars. `LW_PREFIX` names the mission (venera-15), `LW_VENERA` the craft's kind
(venera.py: 4v2, 4v1, venera-7). (shots/venera-15.md)

    blender -b --python assets-raw/3d/scripts/v15_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/venera_space.py -- --sidecars
"""
import math
import os
import sys
from pathlib import Path

os.environ["LW_PROTON"] = "ye8"            # the plain fairing
PREFIX = os.environ.setdefault("LW_PREFIX", "venera-15")
KIND = os.environ.setdefault("LW_VENERA", "4v2")

from mathutils import Matrix  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import luna15_space as l15  # noqa: E402
import planets  # noqa: E402
import ranger_space as rs  # noqa: E402
import venera  # noqa: E402
import zond5_flight  # noqa: E402


def folded(col, parent=None):
    return venera.build(col, parent, kind=KIND)


def opened(col):
    r = venera.build(col, kind=KIND)
    venera.set_open(1.0)
    return r


zond5_flight.PAYLOAD_BUILD = folded
l15.SHIP_ROOT = "vn"
rs.SHIP = opened
rs.VIEW = 2.0 if KIND != "venera-7" else 1.2


def block_d(col):
    return planets.upper_stage(col, radius=1.85, length=5.7, name="blockd")


RADAR_DOWN = Matrix.Rotation(math.radians(-90), 4, "Y") @ Matrix.Rotation(math.radians(15), 4, "X")    # along -X, its open side down

l15.CLIPS_OF.clear()
l15.CLIPS_OF.update({"ascent": f"{PREFIX}-ascent", "deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi",
                     "departure": f"{PREFIX}-earth-departure", "evt": f"{PREFIX}-earth-venus-transit", "orbit": f"{PREFIX}-venus-orbit"})
l15.BUILD.update({
    "departure": lambda v, n: planets.build_departure(v, n, folded, venera.key_open, stage=block_d, spin=0.0,
                                                 view=1.6 if KIND != "venera-7" else 1.0),
    "evt": rs.build_coast,
    "orbit": lambda v, n: planets.build_venus_orbit(v, n, opened, spin=0.0, attitude=RADAR_DOWN if KIND == "4v2" else None)})


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        l15.write_sidecars()
