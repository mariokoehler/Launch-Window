"""eor_space.py's `ll_castoff` clip (shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/geo_ll_castoff.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eor_space  # noqa: E402

eor_space.main("ll_castoff")
