"""lok_eva.py's `standing` clip for the 7K-OK (LW_EVA_CRAFT=ok; shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/oke_standing.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_EVA_CRAFT"] = "ok"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lok_eva  # noqa: E402

lok_eva.main("standing")
