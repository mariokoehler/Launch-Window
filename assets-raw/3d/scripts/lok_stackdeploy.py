"""`soyuz-lok-deployment`: zond5_flight.py's deployment with the LOK on the Block D (LW_SOYUZ=lok; shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/lok_stackdeploy.py -- <variant> [first last] [--still t] | --sidecars
"""
import json
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "lok"
os.environ["LW_PREFIX"] = "soyuz-lok"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import zond5_flight  # noqa: E402

if "--sidecars" in sys.argv:
    import ranger_space as rs
    for v in ("success", "glitch", "failure"):
        p = rs.CLIPS / f"soyuz-lok-deployment-{v}.json"
        p.write_text(json.dumps(zond5_flight.deploy_sidecar(v), indent=1) + "\n", encoding="utf-8")
        print("wrote", p)
else:
    zond5_flight.main("deploy")
