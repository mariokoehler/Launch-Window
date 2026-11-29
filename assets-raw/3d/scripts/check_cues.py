"""Checks the 3D clips' own sidecars (assets-raw/3d/clips/): every cue's sound is one the game has
(assets/content/replay-sounds.json), and every cue lies inside its clip. No test in the game guards
these sidecars (they aren't in the repo's assets), so run this after writing them.

    python assets-raw/3d/scripts/check_cues.py [<clip-prefix>]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def main():
    prefix = sys.argv[1] if len(sys.argv) > 1 else ""
    sounds = {s["id"] for s in json.loads((REPO / "assets/content/replay-sounds.json").read_text(encoding="utf-8"))["sounds"]}
    bad = 0
    files = sorted(p for p in (HERE.parent / "clips").glob(f"{prefix}*.json") if p.name != "rules.json")
    for p in files:
        d = json.loads(p.read_text(encoding="utf-8"))
        for c in d.get("cues", []):
            if c["sound"] not in sounds:
                print(f"{p.name}: unknown sound {c['sound']!r}")
                bad += 1
            if not 0 <= c["at"] <= d["duration"]:
                print(f"{p.name}: cue {c['sound']} at {c['at']} outside 0..{d['duration']}")
                bad += 1
        if d.get("revealAt") is not None and d["revealAt"] > d["duration"]:
            print(f"{p.name}: reveal after the end")
            bad += 1
    print(f"{len(files)} sidecars, {bad} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
