"""`gemini-eor-tli-empty`: tugs_btm.py's pictures (the tug's burn) under the uncrewed copy's name (empty_as.py; shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/geoe_tli.py -- <variant> [first last] [--still t]
"""
import os
import runpy
from pathlib import Path

os.environ["LW_CLIP_AS"] = "gemini-eor-tli-empty"
os.environ["LW_CLIP_SCRIPT"] = "tugs_btm.py"
runpy.run_path(str(Path(__file__).resolve().parent / "empty_as.py"), run_name="__main__")
