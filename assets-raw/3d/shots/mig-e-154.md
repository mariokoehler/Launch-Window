# Shot list: the OKB-MiG E-154 (written and built 2026-11-30 night, defaults chosen alone)

Missions: `mig-e-154-drop-test`, `-research-flight-1`, `-2` (program `mig-e-154`, the game's own Soviet X-15, design.md §1.2).
Clips: `e154-takeoff`, `-cruise`, `-drop`, `-climb`, `-peak`, `-fast`, `-descent`, `-landing`.

**What it is:** fictional (the game's renaming of BASPM's PKA, rebuilt as the Soviet X-15, user 2026-10-17); drawn as the
user's art shows it (`assets-raw/blueprints/references/mig-e-154-spaceplane.png`): silver, sharply swept wings, a tall
swept fin with a green tip and a red star, a long pitot nose, four rocket chambers in a square, wheeled gear.

## Steps (defaults, to review)

The X-15's clips (x15_clips.py, `LW_PLANE=e154`, the same timings), with these defaults of mine:
- **Its carrier is a Tu-95**, the E-154 semi-recessed under its belly (an era's Soviet bomber; the user's art shows no
  carrier). Its propellers are drawn as translucent discs.
- **The airfield** is a concrete runway on the steppe (a stand-in for a Soviet test centre), low hills round it.
- **Descent:** its late event (the drawn "deploy" cue, 3.6 s; the glitch's 4.0 s) is its landing gear coming down, where
  the X-15 dropped its ventral fin. Its failure breaks up (2.93 s) as the X-15's.
- **Landing:** on its wheels on the concrete.

## As built (2026-11-30 night)

`e154.py` (the E-154 and the Tu-95, named as the X-15 and the NB-52 so the clips fly them), `edwards.py`'s steppe, `x15_clips.py`'s
`LW_PLANE` (+ `e154_*.py`). The drawn sidecars kept.
