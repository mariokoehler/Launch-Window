"""mercury_space.py's `suborbital` clip, as its own script for render_parallel.py (`LW_ATLAS=mercury` for the Atlas's ascent
and deployment: mqa_<ascent|deploy>.py).

    blender -b --python assets-raw/3d/scripts/mq_suborbital.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("LW_ATLAS", "redstone")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mercury_space  # noqa: E402

mercury_space.main("suborbital")
