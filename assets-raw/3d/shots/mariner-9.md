# Shot list: Mariner 9 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `mariner-9-orbit` (program `mariner-9`). Clips: `mariner-9-ascent`, `-deployment`, `-tpi`, `-earth-mars-transit`,
`-mars-approach`, `-mars-orbit-injection`, `-mars-orbit`; the pad clips through the look's rules as the Atlas-Centaur's.

**What happened** (from recall, not checked tonight: Wikipedia's Mariner 9): 30 May 1971, an Atlas-Centaur; into Mars
orbit on 14 November 1971, the first craft to orbit another planet; it waited out a global dust storm, then mapped
the planet: the volcanoes, Valles Marineris.

## Steps (defaults, to review)

4-8. Mariner 6's clips (mars_mariner_space.py) with Mariner 9 (its propulsion module on top).
9. **Orbit insertion** (planets.py's): Mars near, the probe turned to brake, its engine lit at 1.0 s in every
   variant. Success: it burns to 3.7 s. Glitch: it cuts out at 3.3 s (short). Failure: it sputters, cuts out at
   3.3 s and the probe turns off.
10. **Mars orbit** (planets.py's): over Mars, holding its attitude. Glitch: it wobbles and settles. Failure: it
    tumbles and drifts away.

## As built (2026-11-29 night)

`mariner4.py`'s mariner-9 kind, `planets.py`'s `build_orbit_insertion`, `mars_mariner_space.py` (+ `m9_*.py`). The drawn
sidecars kept.

**With the user's Atlas-Centaur model (2026-12-03):** its Atlas and Centaur fly the ascent, deployment and TPI
(`craft_models.atlas_centaur`), turned a quarter so its boosters lie where ours did. The booster section drops at
2.9 s and the four insulation panels hinge off at 4.6 s, after the reveals. The fairing and the Centaur's
separation follow in the deployment, the real order. The model's fairing is Surveyor's and holds none of this
program's craft, so our wider halves stay, on the model's fairing seat. The craft sits on our adapter on the
Centaur's mounting ring. The shared pad clips show the model's own fairing; the user accepted that (2026-12-03).
