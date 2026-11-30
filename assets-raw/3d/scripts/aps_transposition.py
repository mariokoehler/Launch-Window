"""apollo_space.py's `transposition` clip (shots/apollo.md).

    blender -b --python assets-raw/3d/scripts/aps_transposition.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apollo_space  # noqa: E402

apollo_space.main("transposition")
