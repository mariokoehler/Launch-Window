"""eor_space.py's `to_ll` clip (shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/geo_to_ll.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eor_space  # noqa: E402

eor_space.main("to_ll")
