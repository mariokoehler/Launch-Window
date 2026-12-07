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

**With the user's E-154 and Tu-95K models (2026-12-06):** both replace ours in every E-154 clip (`LW_E154_MODEL=` for
ours): `craft_models.e154`, `craft_models.tu95`.
- The E-154 sits in e154.e154's frame with its nose at 8.6 m and its wheels' bottom at -1.58 m with the gear down
  (`E154_AT`); the Tu-95K with its ground at the takeoff's height (`TU95_AT`), the E-154 on the model's
  `TU95_Seat_E154`, semi-recessed in the bay, the bay doors open (the model's carry pose).
- The propellers turn, 50 deg a frame, the front and rear halves counter-rotating (keyed and extrapolated); the Tu-95K's
  gear up in the cruise and the drop (`tu95_gear`).
- The cruise is seen from below and close (`CR_LOOK`): semi-recessed, the E-154 hides from the old view.
- The descent's gear swings down on the model's hinges, its ventral fin folding with it (`e154_gear`), not our scaling;
  the landing on the gear, the fin folded.
- The flames from the model's four chamber exits. The model's exit empties sit at twice their chambers' offsets (their
  parent inverse missing: about 5 m behind the tail); `craft_models.e154` sets the inverse so they land on the chambers'
  exits (to fix in the model). The fast glitch's hot spot sits on the model's ventral fin.
- Not used: the cradle lowering before the release (the E-154 falls from the seat), the airbrakes, the canopy.

## The ground and the drop, 2026-12-07 (user)

- The airfield's runway takes Edwards' concrete and paint (`edwards.concrete_material`, `runway_markings`: 7.5 m
  panels with tar joints, tyre-darkened middle, white edge lines, 36 m dashes every 60 m, threshold stripes): its old
  25 m dashes every 200 m on plain concrete barely showed the motion.
- The Tu-95K turns about its rear bogies (local x 0.42, z -2.9) by 6 degrees over 0.9 s; its limit there is 9.3
  degrees (the tail, local x -24.5). It never struck (its old pivot sat over the bogies).
- The drop's glitch coughs as the X-15's does (x-15.md, `DR_COUGHS`): all four chambers' flames together.

## The high clips' sky and the descent's airflow, as the X-15's (2026-12-07)

The user's review: the Earth in the climb and descent read as a brown plain under black, and the descent's steep nose-up
looked odd. `high_scene` now thickens the air's veil over the ground (`HS_VEIL` 0.2, orbit's is 0.08) and gives the
camera an in-air sky (`air_sky`): a pale blue band along the horizon, below level by the dip, fading up into dark blue
that thins with height (climb, peak, fast and descent). The orbit look's glowing shell is drawn for a camera outside it.

The descent's attitude follows the record (design.md 1.1): a constant angle of attack (`DS_AOA` 22 degrees) down a path
steepening from -34 to -18 degrees (`DS_PATH`), so the nose starts about 12 degrees below the horizon and comes up to
level, not pitched up 22 degrees. The air shows as white vapour, not plasma (`airflow.py`): wisps streaming past from
ahead and below, trails off the wingtips and fin, and a glow on the windward faces, growing with the thicker air
(`DS_AIR`) and fading as the failure breaks up. A bow-wave cone was tried and dropped (hard straight edges).
