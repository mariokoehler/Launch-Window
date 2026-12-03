"""Lunar-orbit Gemini's `deployment` clip (`gemini-lpm-saturn-deployment`): sat_lunar.py's, off the S-IVB of
the three-stage Saturn IB (saturn1.py's "1b-lpm": the Centaur, the propulsion module and Gemini on the S-IVB); shots/lunar-gemini.md, 13.

    blender -b --python assets-raw/3d/scripts/glsat_deploy.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_SATURN"] = "1b-lpm"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sat_lunar  # noqa: E402

sat_lunar.main()
