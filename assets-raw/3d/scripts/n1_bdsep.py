"""`n1-blok-d-separation`: n1_space.py's, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/n1_bdsep.py -- <variant> [first last] [--still t[,t..]]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import n1_space  # noqa: E402

n1_space.main("bdsep")
