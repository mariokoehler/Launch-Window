"""The S-IVB tug's `ascent` clip (Gemini EOR's, #119): pegasus_ascent.py's with the Saturn IB (saturn1.py's "1b-tug" kind; shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/tug_ascent.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_SATURN"] = "1b-tug"
os.environ["LW_SAT_PREFIX"] = "tug"
runpy.run_path(str(Path(__file__).resolve().parent / "pegasus_ascent.py"), run_name="__main__")
