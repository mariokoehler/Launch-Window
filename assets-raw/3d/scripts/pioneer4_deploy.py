"""pioneer4_space.py's `deploy` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/pioneer4_deploy.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pioneer4_space  # noqa: E402

pioneer4_space.main("deploy")
