"""`soyuz-duration-level-iii`: ok_duration2.py's pictures under its name (empty_as.py; the same drawn timings as level II).

    blender -b --python assets-raw/3d/scripts/ok_duration_iii.py -- <variant> [first last] [--still t]
"""
import os
import runpy
from pathlib import Path

os.environ["LW_CLIP_AS"] = "soyuz-duration-level-iii"
os.environ["LW_CLIP_SCRIPT"] = "ok_duration2.py"
runpy.run_path(str(Path(__file__).resolve().parent / "empty_as.py"), run_name="__main__")
