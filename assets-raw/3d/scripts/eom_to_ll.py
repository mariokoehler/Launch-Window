"""eor_moon.py's `to_ll` clip (shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/eom_to_ll.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eor_moon  # noqa: E402

eor_moon.main("to_ll")
