"""Lunar-orbit Gemini's `launch-preparations` pad clip (`gemini-lpm-saturn-launch-preparations`): pegasus_pad.py's with
the three-stage Saturn IB (saturn1.py's "1b-lpm": the Centaur, the propulsion module and Gemini on the S-IVB); shots/lunar-gemini.md, 13.

    blender -b --python assets-raw/3d/scripts/glsat_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_SATURN"] = "1b-lpm"
os.environ["LW_SAT_PREFIX"] = "gemini-lpm-saturn"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pegasus_pad  # noqa: E402

if "--sidecars" in sys.argv:
    pegasus_pad.write_sidecars()
else:
    pegasus_pad.main(pegasus_pad.PREP)
