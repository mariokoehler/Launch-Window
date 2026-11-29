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
