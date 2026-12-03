# Shot list: Mariner 6 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `mariner-6-flyby` (program `mariner-6`). Clips: `mariner-6-ascent`, `-deployment`, `-tpi`, `-earth-mars-transit`,
`-mars-approach`, `-mars-flyby`; the pad clips through the look's rules as the Atlas-Centaur's (`atlas-centaur-*`).

**What happened** (from recall, not checked tonight: Wikipedia's Mariner 6 and 7): 25 February 1969, an Atlas-Centaur;
past Mars on 31 July 1969 at about 3,400 km, with Mariner 7 five days behind it, sending back some 75 pictures of the
equatorial regions.

## Steps (defaults, to review)

4-6. Surveyor's ascent, deployment and TPI with Mariner 6 under the shroud (its four panels folded up).
7. **Transit:** Ranger's coast.
8. **Approach** (planets.py's): Mars ahead: rust with darker markings and white polar caps.
9. **Flyby** (planets.py's, Mariner 10's): past Mars's lit side.

## As built (2026-11-29 night)

`mariner4.py`'s mariner-6 kind (the scan platform), `planets.py`'s `mars()`, `build_mars_approach`, the flyby and the orbit
with a planet, `mars_mariner_space.py` (`LW_PREFIX`; + `m6_*.py`). The drawn sidecars kept.

**With the user's Atlas-Centaur model (2026-12-03):** its Atlas and Centaur fly the ascent, deployment and TPI
(`craft_models.atlas_centaur`), turned a quarter so its boosters lie where ours did. The booster section drops at
2.9 s and the four insulation panels hinge off at 4.6 s, after the reveals. The fairing and the Centaur's
separation follow in the deployment, the real order. The model's fairing is Surveyor's and holds none of this
program's craft, so our wider halves stay, on the model's fairing seat. The craft sits on our adapter on the
Centaur's mounting ring. The shared pad clips show the model's own fairing; the user accepted that (2026-12-03).
