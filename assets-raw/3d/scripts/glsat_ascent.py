"""Lunar-orbit Gemini's `ascent` clip (`gemini-lpm-saturn-ascent`): pegasus_ascent.py's with
the three-stage Saturn IB (saturn1.py's "1b-lpm": the Centaur, the propulsion module and Gemini on the S-IVB); shots/lunar-gemini.md, 13.

    blender -b --python assets-raw/3d/scripts/glsat_ascent.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_SATURN"] = "1b-lpm"
os.environ["LW_SAT_PREFIX"] = "gemini-lpm-saturn"
runpy.run_path(str(Path(__file__).resolve().parent / "pegasus_ascent.py"), run_name="__main__")
