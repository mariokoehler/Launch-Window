"""Apollo 5's `ascent` clip (#159): pegasus_ascent.py's with the Saturn IB (saturn1.py's "1b-lm" kind; shots/apollo.md).

    blender -b --python assets-raw/3d/scripts/apm_ascent.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_SATURN"] = "1b-lm"
os.environ["LW_SAT_PREFIX"] = "apollo-lm"
runpy.run_path(str(Path(__file__).resolve().parent / "pegasus_ascent.py"), run_name="__main__")
