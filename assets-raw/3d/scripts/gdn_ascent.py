"""`gemini-da-nova-ascent`: apollo_ascent.py's clip (the first stage falls away, the second burns) with the direct-ascent craft on its retrograde module on the Nova (nova.py, `LW_SAT5_KIND=nova`;
the user's, 2026-12-11: the Gemini direct ascent's lunar missions on the Nova, at LC-39A; shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/gdn_ascent.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_SAT_PREFIX"] = "gemini-da-nova"
os.environ["LW_SAT5_KIND"] = "nova"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import apollo_ascent  # noqa: E402,F401  (it runs the clip)
