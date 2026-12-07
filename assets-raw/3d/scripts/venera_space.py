"""The Veneras on the Proton (Venera 7 on its Molniya is drawn on the Proton too, see shots/venera-7.md) from the climb
to Venus: `<prefix>-ascent`, `-deployment`, `-tpi` (Luna 15's clips, luna15_space.py, with the Venera on the Block D
through zond5_flight's PAYLOAD_BUILD), `-earth-departure` (planets.py's, the probe alone), `-earth-venus-transit`
(Ranger's coast), `-venus-orbit` (planets.py's, holding its attitude: the radar to Venus); for the 4V-1 (Venera 9) also
`-probe-release`, `-venus-flyby`, `-venus-approach`, `-venus-entry` (the lander's 2.4 m shell), `-venus-descent` (the
lander under its disc brake), `-probe-landing` (planets.py's); three variants each, as frames, timed to the drawn
sidecars. `LW_PREFIX` names the mission (venera-15, venera-9), `LW_VENERA` the craft's kind (venera.py: 4v2, 4v1).
(shots/venera-15.md, shots/venera-9.md)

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

import bpy  # noqa: E402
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


def bus_only(col):
    """The bus with its lander gone (the flyby, the orbit)."""
    r = opened(col)
    if V9_MODEL:
        craft_models.venera9_straps(1.0, "vn")              # (they let the descent vehicle go)
    for nm in ("vn-lander", "vn-truss"):
        o = bpy.data.objects.get(nm)
        if o is not None:
            for x in [o] + list(o.children_recursive):
                x.hide_render = True
    return r


def shell(col):
    return venera.lander(col, kind=KIND)


def surface(col):
    return venera.surface_lander(col)


V9_MODEL = KIND == "4v1" and __import__("craft_models").VENERA9_ON
REL_STRAPS = (0.4, 0.65)    # the model's straps swing open, alike in every variant (before the release's fork, 0.7 s)
LD_UNPACK = {"success": 3.4, "glitch": 4.3}     # on the ground: the model's camera cover off, the densitometer down


def release(v, n):
    planets.build_probe_release(v, n, opened, "vn-lander", view=1.6)
    if V9_MODEL:
        for t, u in ((0.0, 0.0), (REL_STRAPS[0], 0.0), (REL_STRAPS[1], 1.0)):
            craft_models.venera9_straps(u, "vn", int(round(t * planets.FPS)))


def landing(v, n):
    planets.build_venus_landing(v, n, surface, chute=None, size=1.0, rest=0.0, tip="rim")
    if V9_MODEL and v in LD_UNPACK:
        craft_models.venera9_unpack(LD_UNPACK[v], "vs", planets.FPS)


zond5_flight.PAYLOAD_BUILD = folded
zond5_flight.proton.PLAIN = "model"     # (the Venera fits the user's Proton-K's planetary fairing: 0.36 m to spare)
l15.SHIP_ROOT = "vn"
rs.SHIP = opened
rs.VIEW = 2.0 if KIND != "venera-7" else 1.2


def block_d(col):
    return planets.upper_stage(col, radius=1.85, length=5.7, name="blockd")


RADAR_DOWN = Matrix.Rotation(math.radians(-90), 4, "Y") @ Matrix.Rotation(math.radians(15), 4, "X")    # along -X, its open side down
import craft_models  # noqa: E402
if KIND == "4v2" and craft_models.VENERA15_ON:      # (the user's 4V-2 beams along its +Z: away from the camera, tipped 35 deg down towards Venus)
    RADAR_DOWN = Matrix.Rotation(math.radians(-125), 4, "X") @ Matrix.Translation((0, 0, -3.2))    # (about its middle)

ENTRY = dict(glow=(0.8, 1.8, 3.6, 4.467), osc=2.95, brk=3.433, damp=4.0)        # Venera 7's and 9's drawn entries

l15.CLIPS_OF.clear()
l15.CLIPS_OF.update({"ascent": f"{PREFIX}-ascent", "deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi",
                     "departure": f"{PREFIX}-earth-departure", "evt": f"{PREFIX}-earth-venus-transit", "orbit": f"{PREFIX}-venus-orbit"})
if KIND == "4v1":
    l15.CLIPS_OF.update({"release": f"{PREFIX}-probe-release", "flyby": f"{PREFIX}-venus-flyby", "approach": f"{PREFIX}-venus-approach",
                         "entry": f"{PREFIX}-venus-entry", "descent": f"{PREFIX}-venus-descent", "landing": f"{PREFIX}-probe-landing"})
l15.BUILD.update({
    "departure": lambda v, n: planets.build_departure(v, n, folded, venera.key_open, spin=0.0, opened=True,
                                                 view=1.6 if KIND != "venera-7" else 1.0),
    "evt": rs.build_coast,
    "orbit": lambda v, n: planets.build_venus_orbit(v, n, opened if KIND == "4v2" else bus_only, spin=0.0,
                                                    attitude=RADAR_DOWN if KIND == "4v2" else None),
    "release": release,
    "flyby": lambda v, n: planets.build_flyby(v, n, "venus", bus_only, view=1.8),
    "approach": planets.build_venus_approach,
    "entry": lambda v, n: planets.build_venus_entry(v, n, shell, 1.2, 1.2, view=1.8, **ENTRY),
    "descent": lambda v, n: planets.build_cloud_descent(v, n, surface, chute=None, size=1.0, flip=False),
    "landing": landing})


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        l15.write_sidecars()
