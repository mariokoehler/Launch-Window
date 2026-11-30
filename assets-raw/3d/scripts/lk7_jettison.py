"""soyuz_space.py's `jettison` clip for the LK-700 (LW_SOYUZ=lk700; shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/lk7_jettison.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "lk700"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import soyuz_space  # noqa: E402

soyuz_space.main("jettison")
