"""`soyuz-lok-blok-d-separation-moon` (#144; shots/soyuz.md): the Block D letting the LOK and the LK go at the Moon after the
braking: soyuz_space.py's Block D deployment (the same drawn timings) with lk_crew.py's docked pair on the stage and the Moon
below in the Earth's place.

    blender -b --python assets-raw/3d/scripts/bd_n1_sep.py -- <variant> [first last] [--still t] | --sidecars
"""
import json
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "lok"
os.environ["LW_PROTON"] = "lk700"                          # (zond5_flight's plain-fairing payload hook carries the pair)
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector  # noqa: E402

import common  # noqa: E402
import ranger_space as rs  # noqa: E402
import soyuz_space  # noqa: E402
import vostok_flight  # noqa: E402
import zond5_flight  # noqa: E402

CLIP = "soyuz-lok-blok-d-separation-moon"


def _pair(col, parent):
    root = __import__("lk_crew").pair(col)
    root.parent = parent
    return root


def _moon_space(altitude, over, clouds=0.7):
    """The Moon below in the Earth's place, the sun and black sky; an empty for the air (earth_turn turns both)."""
    import moon
    import style_tests
    rs.black_space(sun_elev=25, sun_rot=210, below="moon")
    h = 1.2e5 * rs.MOON_SCALE
    c = Vector((0, 0, -(moon.R * rs.MOON_SCALE + h)))
    m = moon.build(common.collection("moono"), c, Vector((0, 0, 1)), turn=20.0)
    m.scale = (rs.MOON_SCALE,) * 3
    style_tests.render_settings(samples=24)
    return m, common.empty("no-air", common.collection("moono", clear=False))


zond5_flight.PAYLOAD_BUILD = _pair
vostok_flight.space = _moon_space
soyuz_space.SHIP = "pair"
soyuz_space.CLIPS_OF["deploy"] = CLIP
if "--sidecars" in sys.argv:
    for v in ("success", "glitch", "failure"):
        (rs.CLIPS / f"{CLIP}-{v}.json").write_text(json.dumps(rs.drawn(CLIP, v), indent=1) + "\n", encoding="utf-8")
else:
    soyuz_space.main("deploy")
