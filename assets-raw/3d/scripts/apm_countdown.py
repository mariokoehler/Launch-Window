"""Apollo 5's `countdown` pad clip (#159): pegasus_pad.py's with the Saturn IB (saturn1.py's "1b-lm" kind;
shots/apollo.md).

    blender -b --python assets-raw/3d/scripts/apm_countdown.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_SATURN"] = "1b-lm"
os.environ["LW_SAT_PREFIX"] = "apollo-lm"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pegasus_pad  # noqa: E402

if "--sidecars" in sys.argv:
    pegasus_pad.write_sidecars()
else:
    pegasus_pad.main(pegasus_pad.COUNT)
