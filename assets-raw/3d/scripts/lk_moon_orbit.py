"""The LK's tests and the crew's crossings in lunar orbit (#148; shots/lk.md): lk_crew.py's and lk_space.py's Earth-orbit
stories (the same drawn timings) with the Moon below in the Earth's place (eor_moon.py's Moon):
`soyuz-lok-transfer-to-lk-moon`, `-release-lk-moon` (the undocking's story: the LOK lets the LK go), `lk-engine-test-moon`,
`lk-staging-moon`, `soyuz-lok-docking-lk-moon`, `-transfer-from-lk-moon`, `-undocking-lk-moon`.

    blender -b --python assets-raw/3d/scripts/lkm_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/lk_moon_orbit.py -- --sidecars
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import eor_moon  # noqa: E402  (its Moon scene)
import mercury_space as ms  # noqa: E402

ms.capsule_scene = eor_moon.moon_capsule_scene

#   which: (module, its builder's key, the clip)
JOBS = {"to_lk": ("lk_crew", "to_lk", "soyuz-lok-transfer-to-lk-moon"),
        "release": ("lk_crew", "undocking", "soyuz-lok-release-lk-moon"),
        "engine": ("lk_space", "engine", "lk-engine-test-moon"),
        "staging": ("lk_crew", "staging", "lk-staging-moon"),
        "docking": ("lk_crew", "docking", "soyuz-lok-docking-lk-moon"),
        "from_lk": ("lk_crew", "from_lk", "soyuz-lok-transfer-from-lk-moon"),
        "undocking": ("lk_crew", "undocking", "soyuz-lok-undocking-lk-moon")}


def write_sidecars():
    import ranger_space as rs
    for which, (mod, key, clip) in JOBS.items():
        for v in ("success", "glitch", "failure"):
            d = rs.drawn(clip, v)
            if which in ("to_lk", "from_lk"):                 # (the crossings start outside: no hatch opening)
                d = dict(d, cues=[c for c in d["cues"] if c["sound"] != "hatch-open"])
            (rs.CLIPS / f"{clip}-{v}.json").write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", clip, v)


def main(which):
    mod, key, clip = JOBS[which]
    m = __import__(mod)
    ms.capsule_scene = eor_moon.moon_capsule_scene           # (after the import: it may have hooked its own craft in)
    m.CLIPS_OF[key] = clip
    if which == "release":                                # (the whole LK let go, on its way down: legs out)
        m.WHOLE["on"] = True
    m.main(key)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
