"""`apollo-eva-lm` (#160; shots/apollo.md): the crossing from the command module's side hatch along the outside to the LM's front
hatch, docked (Apollo 9's rehearsal of a crew's way across without the tunnel): lk_crew.py's crossing (the LOK to the LK) with
apollo_moon.py's docked CSM and LM, the hatches named as lk_crew's (`soyuz-om` placed so its hatch point is the CM's,
`lk-hatch` the LM's). Its drawn timing is a little longer (6.0 s; the success's reveal 2.4 s).

    blender -b --python assets-raw/3d/scripts/ae_lm.py -- <variant> [first last] [--still t] | --sidecars
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import apollo_moon  # noqa: E402
import common  # noqa: E402
import lk_crew  # noqa: E402
import ranger_space as rs  # noqa: E402
import saturn5  # noqa: E402

CLIP = "apollo-eva-lm"


def csm_lm_pair(col, name="pair"):
    apollo_moon.FOLDED = False
    root = apollo_moon.csm_lm(col)
    zc = saturn5.CM[0] - saturn5.SM[0]
    common.empty("soyuz-om", col, root, (0.0, -1.6 + 1.2, zc + 0.9 - 1.05))     # (lk_crew reads the hatch at (0, -1.2, 1.05) from it)
    common.empty("lk-hatch", col, bpy.data.objects["gd-ascent"],
                 saturn5.craft_models.LM_HATCH if saturn5.craft_models.APOLLO_LM_ON else (1.9, 0.0, 1.4))
    return root


lk_crew.pair = csm_lm_pair
import astronaut  # noqa: E402
astronaut.DEFAULT_SUIT = apollo_moon.CREW_SUIT                 # (lk_crew builds the walker)
lk_crew.CLIPS_OF["to_lk"] = CLIP
if "--sidecars" in sys.argv:
    for v in ("success", "glitch", "failure"):
        (rs.CLIPS / f"{CLIP}-{v}.json").write_text(json.dumps(rs.drawn(CLIP, v), indent=1) + "\n", encoding="utf-8")
else:
    lk_crew.main("to_lk")
