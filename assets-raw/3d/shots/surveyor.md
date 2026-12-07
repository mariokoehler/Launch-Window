# Shot list: Surveyor (written and built 2026-11-29 night, defaults chosen alone)

Missions: `surveyor-landing`. Clips: `surveyor-ascent`, `-deployment`, `-tpi`, `-trans-lunar-coast`,
`-lunar-approach`, `-landing`; the pad clips through the look's rules as `atlas-centaur-launch-preparations`,
`-countdown`, `-launch`.

**What happened** (from recall, not checked tonight: Wikipedia's Surveyor program, Surveyor 1, Surveyor 3):
seven landers, 1966-68, on the Atlas-Centaur from LC-36; five landed. Each braked with its solid retro
motor high above the Moon, dropped it, and came down the last stretch on three throttled verniers, cutting
them a few metres up. Surveyor 3's verniers didn't cut off: it bounced twice before settling. Surveyor 2
tumbled when a vernier failed; Surveyor 4 went silent during its descent.

## Steps (defaults, to review)

1-3. **Pad:** the Atlas pad's clips (`atlas_pad.py`) with the Atlas-Centaur, framed a fifth wider.
4-7. **Ascent, deployment, TPI, coast, approach:** Ranger's clips with the Centaur and Surveyor (legs
   folded under a bulbous fairing, opening after it's let go).
8. **Landing:** low over a level mare on three verniers, the dust starting to fly; touchdown at 2.4 s in
   every variant. Success: it settles and the camera's mirror turns. Glitch: the verniers keep firing and it
   bounces, down again at 3.8 s (Surveyor 3). Failure: a hard touchdown, a leg folds and it tips onto its side.

## As built (2026-11-29 night)

`surveyor.py`, `atlas.py`'s "centaur" kind (`LW_ATLAS`; the Agena unchanged, checked object by object),
`centaur_prep`, `_countdown`, `_launch`, `surveyor_space.py` (+ `sv_ascent`, `_deploy`, `_tpi`, `_coast`,
`_approach`, `_landing`), `lunar_ground.build(relief=...)` for a level site. The drawn sidecars kept.

**With the user's Atlas-Centaur model (2026-12-03):** the pad clips show it with its own fairing. The flight
clips stay as rendered, with our rocket, until Surveyor's own model is in. The model's fairing is built for
that model, so Surveyor will fly in it (`PAYLOAD`'s `shroud_r` to None). Until then the source builds the
model's rocket with our halves, as the other Centaur programs do.

**With the user's Surveyor 3 model (2026-12-04):** it replaces ours in all six flight clips (`craft_models.surveyor` through surveyor.build, `LW_SURVEYOR_MODEL=` for ours), flying in the Atlas-Centaur model's own fairing (`shroud_r` None), its two adapters staying on the Centaur. The fairing's halves open on their hinge pins and fly off in the deployment (ranger_space's `fairing_halves`). Stowed under the fairing (legs, booms and scoop folded), cruise after the TPI (the solar panel at its cruise angle); alone, turned so leg 1 is our leg 0 (+X), the leg that folds in the failure (its `collapse_deg`); the camera hood pans its `landed_turn_deg`; the flames hang from its vernier exits.

**Fixes (user, 2026-12-07):** the model's adapter sat up inside the lander in the TPI (and under the fairing): its root
is 1.184 m under the separation plane in the model and was placed on the plane (`craft_models.surveyor`), so it now
reaches from the plane down to the Centaur. The landing's height (`A(1-u) + B(1-u)^P`) now slows to 0.5 m/s at
touchdown (was 3 m/s, with no slowing); touchdown is still at 2.4 s.
