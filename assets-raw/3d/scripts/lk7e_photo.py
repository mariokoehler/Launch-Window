"""lok_eva.py's `photo` clip for the LK-700 (LW_EVA_CRAFT=lk700; shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/lk7e_photo.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_EVA_CRAFT"] = "lk700"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lok_eva  # noqa: E402

lok_eva.main("photo")
