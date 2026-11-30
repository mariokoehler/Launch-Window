"""`gemini-eor-tli`: the tug's burn for the Moon, docked (tug_space.py's `btm`, the same drawn timings), under the injection's
name (empty_as.py; shots/lunar-gemini.md). Gemini EOR flies to the Moon on the S-IVB tug it docked with.

    blender -b --python assets-raw/3d/scripts/lt_eor_tli.py -- <variant> [first last] [--still t]
"""
import os
import runpy
from pathlib import Path

os.environ["LW_CLIP_AS"] = "gemini-eor-tli"
os.environ["LW_CLIP_SCRIPT"] = "tugs_btm.py"
runpy.run_path(str(Path(__file__).resolve().parent / "empty_as.py"), run_name="__main__")
