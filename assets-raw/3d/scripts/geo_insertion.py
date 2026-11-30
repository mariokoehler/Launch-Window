"""The `insertion` clip of lunar_gemini_space.py with the eor stack (shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/geo_insertion.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_TITAN_TOP"] = "eor"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lunar_gemini_space  # noqa: E402

lunar_gemini_space.main("insertion")
