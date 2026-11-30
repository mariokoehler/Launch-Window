"""tug_space.py's `approach` clip (shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/tugs_approach.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tug_space  # noqa: E402

tug_space.main("approach")
