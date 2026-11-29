"""luna17_space.py's `deploy_rover` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/l17_lkdeploy.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_PROTON"] = "ye8"
os.environ["LW_YE8"] = "rover"
os.environ["LW_PREFIX"] = "luna-17"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import luna15_space  # noqa: E402
import luna17_space  # noqa: E402,F401

luna15_space.main("deploy_rover")
