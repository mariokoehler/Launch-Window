"""sputnik2_space.py's `deploy` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/sputnik2_deploy.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sputnik2_space  # noqa: E402

sputnik2_space.main("deploy")
