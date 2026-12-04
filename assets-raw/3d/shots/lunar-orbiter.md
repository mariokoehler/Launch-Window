# Shot list: Lunar Orbiter (written and built 2026-11-29 night, defaults chosen alone)

Missions: `lunar-orbiter-mapping`. Clips: `lunar-orbiter-ascent`, `-deployment`, `-tpi`, `-trans-lunar-coast`,
`-lunar-approach`, `-lunar-orbit`; the pad clips through the look's rules as the Atlas-Agena's
(`atlas-agena-*`, Ranger's: their shroud is Ranger's slim one, Lunar Orbiter's was wider).

**What happened** (from recall, not checked tonight: Wikipedia's Lunar Orbiter program): five flights,
1966-67, on the Atlas-Agena D from LC-13; a parking orbit, the Agena's second burn to the Moon, the
spacecraft's own engine braking it into lunar orbit; it photographed the near side's candidate Apollo
sites (and nearly all of the Moon) on film, developed aboard and scanned for transmission.

## Steps (defaults, to review)

1-3. **Pad:** the Atlas-Agena's (Ranger's).
4-7. **Ascent, deployment, TPI, coast, approach:** Ranger's clips with Lunar Orbiter on the Agena under a
   wider shroud; it unfolds its four panels, dish and antenna boom after it's let go.
8. **Lunar orbit:** over the Moon, holding its attitude, the lenses down. Glitch: it drifts off and the
   jets bring it back (safe mode). Failure: it tumbles into the Moon's shadow (data lost).

## As built (2026-11-29 night)

`lunar_orbiter.py`, `lunar_orbiter_space.py` (+ `lo_ascent`, `_deploy`, `_tpi`, `_coast`, `_approach`,
`_orbit`); `ranger_space.py`'s `PAYLOAD` and `SHIP` hooks; `atlas.build(shroud_r=...)`. The drawn sidecars
kept (the deployment's with its separation cues, as Ranger's).

**With the user's Lunar Orbiter 4 model (2026-12-04):** it replaces ours in all six clips (`craft_models.lunar_orbiter`, `LW_LO_MODEL=` for ours), its adapter staying on the Agena; its own one-piece shroud flies in place of the Atlas-Agena's, in the ascent too (ranger_space's PAYLOAD `shroud` hook), thrown straight ahead as the Agena model's. In the TPI the panels unfold first, then the antenna booms. In lunar orbit it holds the procedural one's attitude (the engine up, the base toward the Moon): not checked against where the real camera looked.

**Model fixes (2026-12-04):** the ascent carries the model's adapter under its shroud (no open ring at the joint); in the TPI the panels open from 1.6 s after release, over 2 s, once the Agena is clear (they fold under the deck and swing aft past the adapter), the clip 3 s longer as Ranger's (`TPI_D`); in lunar orbit the camera window (-Y) faces the Moon with the thermal door open.
