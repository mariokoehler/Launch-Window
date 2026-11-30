"""The `deploy` clip of lunar_gemini_space.py with the gemini-transtage stack (shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/gtt_deploy.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_TITAN_TOP"] = "gemini-transtage"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lunar_gemini_space  # noqa: E402

lunar_gemini_space.main("deploy")
