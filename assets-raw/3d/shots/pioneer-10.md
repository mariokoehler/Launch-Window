# Shot list: Pioneer 10 and 11 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `pioneer-10-flyby` (program `pioneer-10`) and `pioneer-11-flyby` (`pioneer-11`). Clips: `pioneer-10-ascent`,
`-deployment`, `-tpi`, `-earth-jupiter-transit`, `-jupiter-approach`, `-jupiter-flyby`, and Pioneer 11's own
`-jupiter-saturn-transit`, `-saturn-approach`, `-saturn-flyby`; the pad clips through the look's rules as the Atlas-Centaur's.

**What happened** (from recall, not checked tonight: Wikipedia's Pioneer 10, Pioneer 11): Pioneer 10, 3 March 1972, an
Atlas-Centaur with a third stage (the TE364-4); through the asteroid belt and past Jupiter on 4 December 1973, the
first to; then out of the solar system. Pioneer 11, 6 April 1973; past Jupiter in December 1974 and Saturn on
1 September 1979, the first there.

## Steps (defaults, to review)

4-6. Surveyor's ascent, deployment and TPI with the probe under the shroud (its booms folded up, the magnetometer's
   telescoped); the third stage not drawn.
7. **Transit:** Ranger's coast.
8-9. **Jupiter approach and flyby** (planets.py's): a banded Jupiter with its red spot.
10. **Jupiter to Saturn:** the coast with Jupiter falling behind.
11-12. **Saturn approach and flyby** (planets.py's): Saturn with its rings (the Cassini division dark), tilted to the
    cameras.

## As built (2026-11-29 night)

`pioneer10.py`, `planets.py`'s `jupiter()`, `saturn()` (the rings an annulus, banded and partly clear), `banded_material`,
the planets' axes kept up when they ride another body's keys, `pioneer10_space.py` (+ `p10_*.py`). The drawn sidecars kept.

**With the user's Atlas-Centaur model (2026-12-03):** its Atlas and Centaur fly the ascent, deployment and TPI
(`craft_models.atlas_centaur`), turned a quarter so its boosters lie where ours did. The booster section drops at
2.9 s and the four insulation panels hinge off at 4.6 s, after the reveals. The fairing and the Centaur's
separation follow in the deployment, the real order. The model's fairing is Surveyor's and holds none of this
program's craft, so our wider halves stay, on the model's fairing seat. The craft sits on our adapter on the
Centaur's mounting ring. The shared pad clips show the model's own fairing; the user accepted that (2026-12-03).
