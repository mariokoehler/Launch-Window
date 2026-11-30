"""voskhod_eva.py's `out` clip (shots/voskhod.md).

    blender -b --python assets-raw/3d/scripts/vhe_out.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voskhod_eva  # noqa: E402

voskhod_eva.main("out")
