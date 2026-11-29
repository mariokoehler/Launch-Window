"""pioneer6_space.py's `deploy` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/p6_deploy.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_DELTA"] = "delta-e"
os.environ["LW_PREFIX"] = "pioneer-6"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pioneer2_space  # noqa: E402
import pioneer6_space  # noqa: E402,F401

pioneer2_space.main("deploy")
