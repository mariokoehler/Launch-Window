"""gemini_space.py's `eva_photo` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/gx_eva_photo.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "gemini"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gemini_space  # noqa: E402

gemini_space.main("eva_photo")
