"""Lunar-orbit Gemini's parking orbit on its Centaur (`gemini-lpm-saturn-earth-orbit`): lunar_gemini_space.py's `orbit` clip
with the "lpm-centaur" stack (the Centaur, the propulsion module and Gemini; shots/lunar-gemini.md, 13).

    blender -b --python assets-raw/3d/scripts/glsat_orbit.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/glsat_orbit.py -- --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_TITAN_TOP"] = "lpm-centaur"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lunar_gemini_space  # noqa: E402

if "--sidecars" in sys.argv:
    lunar_gemini_space.ms.write_sidecars()
else:
    lunar_gemini_space.main("orbit")
