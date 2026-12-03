"""Circumlunar Gemini's Transtage's `ascent` clip (`transtage-saturn-ascent`): pegasus_ascent.py's with
the three-stage Saturn IB (saturn1.py's "1b-transtage": the Transtage under the shroud on the S-IVB); shots/lunar-gemini.md, 13.

    blender -b --python assets-raw/3d/scripts/ttsat_ascent.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_SATURN"] = "1b-transtage"
os.environ["LW_SAT_PREFIX"] = "transtage-saturn"
runpy.run_path(str(Path(__file__).resolve().parent / "pegasus_ascent.py"), run_name="__main__")
