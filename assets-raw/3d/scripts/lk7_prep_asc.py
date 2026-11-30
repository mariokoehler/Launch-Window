"""soyuz_space.py's `prep` clip for the LK-700 home from the Moon, its landing stage left there (`lk-700-reentry-preparations-asc`;
shots/lk.md).

    blender -b --python assets-raw/3d/scripts/lk7_prep_asc.py -- <variant> [first last] [--still t] | --sidecars
"""
import json
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "lk700"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ranger_space as rs  # noqa: E402
import soyuz_space  # noqa: E402

CLIP = "lk-700-reentry-preparations-asc"
soyuz_space.CLIPS_OF["prep"] = CLIP
soyuz_space.STAGE["sm"] = False                           # (the landing stage, its retro pack, gone: soyuz_space.craft)
if "--sidecars" in sys.argv:
    for v in ("success", "glitch", "failure"):
        (rs.CLIPS / f"{CLIP}-{v}.json").write_text(json.dumps(rs.drawn(CLIP, v), indent=1) + "\n", encoding="utf-8")
else:
    soyuz_space.main("prep")
