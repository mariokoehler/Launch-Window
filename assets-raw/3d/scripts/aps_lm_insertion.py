"""apollo_space.py's `lm_insertion` clip (shots/apollo.md).

    blender -b --python assets-raw/3d/scripts/aps_lm_insertion.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apollo_space  # noqa: E402

apollo_space.main("lm_insertion")
