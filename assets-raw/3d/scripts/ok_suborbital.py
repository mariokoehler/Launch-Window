"""soyuz_space.py's `suborbital` clip for the 7K-OK (LW_SOYUZ=ok; shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/ok_suborbital.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "ok"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import soyuz_space  # noqa: E402

soyuz_space.main("suborbital")
