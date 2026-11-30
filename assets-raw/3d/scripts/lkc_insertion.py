"""lk_crew.py's `insertion` clip (shots/lk.md).

    blender -b --python assets-raw/3d/scripts/lkc_insertion.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lk_crew  # noqa: E402

lk_crew.main("insertion")
