"""`gemini-eor-insertion`: sat_lunar.py's insertion (the S-IVB's J-2 burning, nothing parting) with Gemini EOR's stack on the Saturn IB (saturn1.py's "1b-eor"; the user's, 2026-12-11: the
stack, about 18.3 t, is past the Titan IIIC's lift; shots/lunar-gemini.md). Its uncrewed copy (`geoe_*.py`) shows the same.

    blender -b --python assets-raw/3d/scripts/geo_insertion.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_SATURN"] = "1b-eor"
os.environ["LW_SAT_PREFIX"] = "gemini-eor"
os.environ["LW_SAT_INSERTION"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sat_lunar  # noqa: E402

sat_lunar.main()
