"""The `prep` clip of lunar_gemini_space.py with the lpm stack (3D only: the lunar-orbit Gemini lets its propulsion module go) (shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/glm_reprep.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_TITAN_TOP"] = "lpm"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lunar_gemini_space  # noqa: E402

lunar_gemini_space.main("prep")
