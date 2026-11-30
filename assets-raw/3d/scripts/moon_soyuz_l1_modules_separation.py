"""`soyuz-l1-modules-separation-moon`: sz_separate.py's pictures under the after-the-Moon copy's name (empty_as.py; the same drawn timings).

    blender -b --python assets-raw/3d/scripts/moon_soyuz_l1_modules_separation.py -- <variant> [first last] [--still t]
"""
import os
import runpy
from pathlib import Path

os.environ["LW_CLIP_AS"] = "soyuz-l1-modules-separation-moon"
os.environ["LW_CLIP_SCRIPT"] = "sz_separate.py"
runpy.run_path(str(Path(__file__).resolve().parent / "empty_as.py"), run_name="__main__")
