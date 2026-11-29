"""luna3_space.py's `deploy` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/l3_deploy.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_PREFIX"] = "luna-3"
os.environ["LW_LUNA_PROBE"] = "e2a"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import luna3_space  # noqa: E402

luna3_space.main("deploy")
