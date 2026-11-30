"""lok_eva.py's `out` clip (shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/loke_out.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lok_eva  # noqa: E402

lok_eva.main("out")
