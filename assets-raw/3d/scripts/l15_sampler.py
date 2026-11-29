"""luna15_space.py's `sampler` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/l15_sampler.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_PROTON"] = "ye8"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import luna15_space  # noqa: E402

luna15_space.main("sampler")
