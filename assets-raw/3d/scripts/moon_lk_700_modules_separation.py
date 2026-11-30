"""`lk-700-modules-separation-moon`: lk7_separate.py's pictures under the after-the-Moon copy's name (empty_as.py; the same drawn timings).

    blender -b --python assets-raw/3d/scripts/moon_lk_700_modules_separation.py -- <variant> [first last] [--still t]
"""
import os
import runpy
from pathlib import Path

os.environ["LW_CLIP_AS"] = "lk-700-modules-separation-moon"
os.environ["LW_CLIP_SCRIPT"] = "lk7_separate.py"
runpy.run_path(str(Path(__file__).resolve().parent / "empty_as.py"), run_name="__main__")
