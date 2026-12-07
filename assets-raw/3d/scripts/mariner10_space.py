"""Mariner 10 (1973-75: Venus, then Mercury) from the climb to Mercury: `mariner-10-ascent`, `-deployment`, `-tpi`,
`-earth-venus-transit`, `-venus-flyby`, `-venus-mercury-transit`, `-mercury-flyby`; three variants each, as frames,
timed to the drawn sidecars (Surveyor's for the first three, Ranger's coast for the transits, Luna 3's flyby for
the flybys). The Atlas-Centaur (atlas.py's "centaur" kind): Ranger's clips through the PAYLOAD and SHIP hooks.
(shots/mariner-10.md)
- earth-venus transit: Ranger's coast, the Earth falling behind.
- venus-mercury transit: the same with Venus behind (it is nearly the Earth's size).
- flybys: past the planet's lit side, the probe turning its cameras to it. Glitch: its pointing drifts and the
  jets bring it back. Failure: it drifts and the planet slides away. Venus a pale, faintly banded cloud ball;
  Mercury the Moon's far side drawn darker (a stand-in: cratered, without maria).

    blender -b --python assets-raw/3d/scripts/m10_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/mariner10_space.py -- --sidecars
"""
import json
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "centaur"
PREFIX = os.environ.setdefault("LW_PREFIX", "mariner-10")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import craft_models  # noqa: E402
import mariner10  # noqa: E402
import planets  # noqa: E402
import ranger_space as rs  # noqa: E402
import surveyor_space  # noqa: E402

FPS = 30
rs.PAYLOAD = dict(build=lambda col, parent: mariner10.build(col, parent), root="m10", key_open=mariner10.key_open,
                  shroud_r=None if mariner10.MODEL else 1.65)
if mariner10.MODEL:                               # (the model brings its own D-1A fairing and stub)
    rs.PAYLOAD["shroud"] = craft_models.mariner10_shroud
    # the TPI: its booms, panels, dish and scan platform unfold one after another over 4.5 s from 4.9 s (they took 1.2 s,
    # half a second each: user, 2026-12-07), the clip 4 s longer than drawn to hold it; the drawn reveal and cue kept
    rs.PAYLOAD["open_s"] = 4.5
    rs.PAYLOAD["tpi_d"] = {"success": 10.0, "glitch": 10.0, "failure": 6.0}      # (the failure never lets it go)


def _open(col):
    r = mariner10.build(col)
    mariner10.set_open(1.0)
    return r


rs.SHIP = _open
rs.VIEW = 1.2


def build_venus_transit(variant, n):
    """Ranger's coast with Venus where the Earth was."""
    rs.build_coast(variant, n)
    planets.venus_behind()


CLIPS_OF = {"ascent": f"{PREFIX}-ascent", "deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi",
            "evt": f"{PREFIX}-earth-venus-transit", "venus": f"{PREFIX}-venus-flyby", "vmt": f"{PREFIX}-venus-mercury-transit",
            "mercury": f"{PREFIX}-mercury-flyby"}
surveyor_space.CLIPS_OF.clear()
surveyor_space.CLIPS_OF.update(CLIPS_OF)
surveyor_space.BUILD.update({"evt": rs.build_coast, "vmt": build_venus_transit,
                             "venus": lambda v, n: planets.build_flyby(v, n, "venus", _open),
                             "mercury": lambda v, n: planets.build_flyby(v, n, "mercury", _open)})


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = rs.deploy_sidecar(clip, v) if which == "deploy" else rs.drawn(clip, v)
            if which == "tpi" and rs.PAYLOAD.get("tpi_d"):
                d["duration"] = rs.PAYLOAD["tpi_d"][v]
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
