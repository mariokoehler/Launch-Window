"""Circumlunar Gemini's Transtage's `launch-preparations` pad clip (`transtage-saturn-launch-preparations`): pegasus_pad.py's with
the three-stage Saturn IB (saturn1.py's "1b-transtage": the Transtage under the shroud on the S-IVB); shots/lunar-gemini.md, 13.

    blender -b --python assets-raw/3d/scripts/ttsat_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_SATURN"] = "1b-transtage"
os.environ["LW_SAT_PREFIX"] = "transtage-saturn"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pegasus_pad  # noqa: E402

if "--sidecars" in sys.argv:
    pegasus_pad.write_sidecars()
else:
    pegasus_pad.main(pegasus_pad.PREP)
