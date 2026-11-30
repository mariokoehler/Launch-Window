"""`gemini-eor-empty-ascent`: geo_ascent.py's pictures under the uncrewed copy's name (empty_as.py; shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/geoe_ascent.py -- <variant> [first last] [--still t]
"""
import os
import runpy
from pathlib import Path

os.environ["LW_CLIP_AS"] = "gemini-eor-empty-ascent"
os.environ["LW_CLIP_SCRIPT"] = "geo_ascent.py"
runpy.run_path(str(Path(__file__).resolve().parent / "empty_as.py"), run_name="__main__")
