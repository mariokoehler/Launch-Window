"""ranger_space.py's `ascent` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/ranger_ascent.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ranger_space  # noqa: E402

ranger_space.main("ascent")
