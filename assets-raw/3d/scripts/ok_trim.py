"""soyuz_space.py's `trim` clip for the 7K-OK (LW_SOYUZ=ok), under the game's name for it (`soyuz-reentry-trim-sub`; shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/ok_trim.py -- <variant> [first last] [--still t] | --sidecars
"""
import json
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "ok"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ranger_space as rs  # noqa: E402
import soyuz_space  # noqa: E402

soyuz_space.CLIPS_OF["trim"] = "soyuz-reentry-trim-sub"
if "--sidecars" in sys.argv:
    for v in ("success", "glitch", "failure"):
        (rs.CLIPS / f"soyuz-reentry-trim-sub-{v}.json").write_text(json.dumps(rs.drawn("soyuz-reentry-trim-sub", v), indent=1) + "\n",
                                                                   encoding="utf-8")
else:
    soyuz_space.main("trim")
