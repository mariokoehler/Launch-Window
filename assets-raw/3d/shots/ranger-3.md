# Shot list: Ranger 3 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `ranger-3-impact`. Clips: `ranger-ascent`, `ranger-deployment`, `ranger-tpi`,
`ranger-trans-lunar-coast`, `ranger-lunar-approach`, `ranger-lunar-impact`; the pad clips through the
look's rules as `atlas-agena-launch-preparations`, `-countdown`, `-launch` (the Atlas-Agena family:
Lunar Orbiter's and the Mariners' rockets can share them).

**What happened** (Wikipedia's Ranger 3, Ranger program, Atlas-Agena; checks marked): launched 26
January 1962 from LC-12 at Cape Canaveral (mid-afternoon local time) on an Atlas LV-3 with an Agena B;
the Atlas's guidance overshot, the Agena's burns put the craft on too fast a path, and it passed the Moon
by about 37,000 km two days later. A Block II Ranger: a hexagonal bus, two solar panels, a dish under it,
a tower carrying a balsa-cased capsule with a seismometer and its braking rocket, meant to rough-land
*(check the tower's proportions)*. The clips show the mission meant (the impact), since a player's
Ranger may well hit; the failure of the impact clip is Ranger 3's own: it misses.

## Steps

1-3. **Pad (`atlas_pad.py`):** the Atlas (stainless, its oxygen tank on top frosting white, the boil-off
   valve venting near the Agena), the Agena and its shroud above; the service tower rolls back; the
   countdown's vent shot and engine shot; liftoff on three engines (two boosters and the sustainer,
   the verniers beside). Glitch / failure as the Delta's: a leak at the oxygen coupling, a hold, a
   rough start; the pad fire, the early start, the engines dying in flight.
4. **Ascent:** the long-lens climb from the ground; high, the booster section (two engines in their
   skirt) drops away and the sustainer burns on. Glitch: after staging the rocket drifts off its line
   and the verniers bring it back (Ranger 3's guidance trouble). Failure: the booster section hangs
   up and the rocket breaks apart.
5. **Deployment:** the Agena with the shroud parts from the spent Atlas (its retro rockets push it
   back), the shroud splits away. Glitch: the shroud hangs, then goes. Failure: the Atlas bumps the
   Agena.
6. **TPI:** in parking orbit, the Agena's second burn, then the Ranger springs off. Glitch: a short
   burn. Failure: no burn.
7. **Trans-lunar coast:** the Ranger with its panels out and the dish, the Earth a disc behind.
   Glitch: it drifts and the jets bring it back. Failure: off its line.
8. **Lunar approach:** the Moon ahead, growing. As the coast.
9. **Lunar impact:** diving at the near side, the craters swelling, a flash and dust. Glitch: a last
   correction, then the impact. Failure: the Moon slides past (Ranger 3).

## Decided

The defaults above (chosen alone, 2026-11-29; to review). New assets: `atlas.py` (Atlas LV-3 with
Agena B), `lc12.py`, `atlas_fx.py`, `ranger.py` (Block II).

## As built (2026-11-29 night)

- Scripts: `atlas.py`, `lc12.py` (LC-17's parts at 1.8 times), `atlas_fx.py`, `atlas_pad.py` (+ `atlas_prep`,
  `_countdown`, `_launch`; `biosat_pad.py`'s stories with the Atlas), `ranger.py`, `ranger_space.py`
  (+ `ranger_ascent`, `_deploy`, `_tpi`, `_coast`, `_approach`, `_impact`), `lunar_ground.py` (shared).
- The space clips keep the drawn clips' sidecars as they are (copied by `--sidecars`) and are timed to
  them: staging 2.9 s, the ascent failure's break-up 3.4 s, the Agena's separation 1.0 s (the glitch's
  hanging shroud half goes at 2.3 s, the failure's Atlas bumps the Agena then), the jets 3.033 s, the
  impact 4.033 s.
- Deployment failure: the Atlas's retro rockets don't fire and it catches the Agena's tail.
- Impact: the dive at 60 degrees and 1.5 km/s (the real ones came in near 2.6 km/s: too fast to read),
  the camera braking from 30 m behind to watch from about 800 m; a flash and a low curtain of ejecta on
  straight paths (no air). The failure is a separate scene: the Moon sliding past.
- `lunar_ground.py`: a polar mesh (square cells, 0.6 m at the centre to 60 km out, about 425,000
  vertices), about 85,000 craters in halving sizes from 8 km to 2 m, each size only within 150
  diameters of the centre; building it takes about 30 s.

## With the user's models (2026-12-03)

- **The Atlas-Agena B** (`LW_ATLAS_MODEL=` for ours; craft_models.atlas_agena) in every clip of atlas.py's "agena" kind:
  these, the pad clips, Lunar Orbiter's and Mariner 5's (with our wider two-half shroud: theirs don't fit the model's) and
  the Agena target vehicle's deployment. Its boosters' exits where ours were, so the stack is about 2 m shorter (30.3 m).
  Its ice layer is full on the pad, keyed with the oxygen in the prep clip, gone in space (the climb's high shot, the
  deployment).
- **Deployment:** the spent Atlas backs straight off until the Agena's engine (2.6 m down in the adapter) is clear, then
  tumbles; the one-piece shroud is thrown straight ahead (1.6 m/s) until 4 m clear of the Ranger, then drifts and turns.
- **Climb:** the booster section (its ring 4.6 m up round the tank's foot) drops straight until clear, then tumbles.
- **The Ranger 3** (`LW_RANGER_MODEL=` for ours; craft_models.ranger3), unfolding in stages (design.md §1.1, "How a
  Ranger Block II unfolded"): rolled half a turn on its mount so the dish swings toward the TPI's camera. TPI: let go at
  4.4 s, the panels out from 4.9 s (2 s), the dish from 6.4 s (1.8 s, its rim 2.4 m clear of the Agena by then), the camera
  closing in to watch; 9 s long in the success and glitch (the drawn 6 s; the reveal and cues kept), the failure (no burn,
  never let go) 6 s. Coast: the gamma-ray boom telescopes out (0.4 s, over 2.2 s). Approach: the omni antenna swings off
  the capsule's top (0.4 s) and the radar altimeter deploys (1.2 s), watched from behind on the sunlit side (the craft
  rolled half a turn here too, so both face the camera) in 2 s added at the clip's start; from 2.6 s the camera swings
  round to the drawn view of the Moon by 4.9 s, where the variants part (the drawn 2.9 s; the drawn timeline, its reveal
  and cues 2 s later throughout, the clip 8 s long). Impact: everything out. The capsule's separation isn't
  shown (a proposal: the approach could end on it, or a clip of its own).

**LC-12 with the user's model (2026-12-06):** `lc12_model.py` replaces the LC-17-based stand-in for the Atlas-Agena,
Atlas-Centaur and Mercury-Atlas (`LW_LC12_MODEL=` for ours).
- The model's frame is ours, unturned, lifted 8 m so its ground is at z 0: the rocket's root at 8.55 (its booster exits
  on the pins). Every pad shot moves up with it (5.67 m); the wide shot 5 m more, to see over the LOX dewar.
- Prep: the service tower rolls the last 8 m to its park with the umbilical boom stowed; 1.5 s after it stops the boom
  comes down onto the rocket and its cables connect (the model's rule: the boom lies in the tower's path).
- Each rocket's own cables: the Agena's, the Centaur's (with the tower's Centaur top), the Mercury capsule's.
- Lift-off: the support pins and A-frames swing clear from the first motion, the plugs pull and the boom tilts back.
