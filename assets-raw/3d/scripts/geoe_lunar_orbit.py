"""`gemini-eor-lunar-orbit-empty`: lt_eor_orbit.py's pictures under the uncrewed copy's name (empty_as.py; shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/geoe_lunar_orbit.py -- <variant> [first last] [--still t]
"""
import os
import runpy
from pathlib import Path

os.environ["LW_CLIP_AS"] = "gemini-eor-lunar-orbit-empty"
os.environ["LW_CLIP_SCRIPT"] = "lt_eor_orbit.py"
runpy.run_path(str(Path(__file__).resolve().parent / "empty_as.py"), run_name="__main__")
