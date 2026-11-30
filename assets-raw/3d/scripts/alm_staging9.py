"""apollo_lm.py's `staging9` clip (shots/apollo.md).

    blender -b --python assets-raw/3d/scripts/alm_staging9.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apollo_lm  # noqa: E402

apollo_lm.main("staging9")
