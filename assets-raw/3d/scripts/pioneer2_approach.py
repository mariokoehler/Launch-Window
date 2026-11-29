"""pioneer2_space.py's `approach` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/pioneer2_approach.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_DELTA"] = "thor-able"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pioneer2_space  # noqa: E402

pioneer2_space.main("approach")
