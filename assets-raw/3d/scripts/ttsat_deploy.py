"""Circumlunar Gemini's Transtage's `deployment` clip (`transtage-saturn-deployment`): sat_lunar.py's, off the S-IVB of
the three-stage Saturn IB (saturn1.py's "1b-transtage": the Transtage under the shroud on the S-IVB); shots/lunar-gemini.md, 13.

    blender -b --python assets-raw/3d/scripts/ttsat_deploy.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_SATURN"] = "1b-transtage"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sat_lunar  # noqa: E402

sat_lunar.main()
