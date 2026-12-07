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

**With the user's model (2026-12-06):** `craft_models.pioneer10` replaces ours (`LW_PIONEER10_MODEL=` for ours; Mariner 10's
pattern).
- Our root at the spacecraft's separation plane. On the Centaur, turned with the Atlas-Centaur model: the third stage
  (the TE-M-364-4 with its attach fitting and Pioneer 10's heat shield) under it, leaving with the spacecraft; the spin
  table with its petals and the adapters stay on the Centaur. The D-1A stub and fairing halves are the model's (Mariner
  10's, `pioneer10_shroud`).
- The deployment unfolds on the model's timeline (`pioneer10_open`): the RTG booms slide out, then the magnetometer's
  root swings and its segments unfold in turn; the petals swing back and the clamp band goes as the craft leaves.
- Alone (the coasts and flybys), the spacecraft only, in its cruise configuration. *(The third stage's own burn and its
  separation aren't drawn: the clips go from the Centaur's to the coasts.)*

## The cruise season by season (2026-12-07)

The Earth-Jupiter transit is a step in every season of the cruise (Pioneer 10's six, Pioneer 11's first five), and every
one showed the Earth departure (user). Now three clips, picked by the rules in `clips/rules.json` (the 3D override's;
they join `replay-clips.json` when the 3D clips ship), no code change:
- `pioneer-10-earth-jupiter-transit` (the departure, Ranger's coast): the season with the TPI before it (`earlier: tpi`);
- `pioneer-10-jupiter-cruise-near`: the season with the Jupiter approach planned after it (`later: jupiter-approach`,
  Pioneer 10's sixth), Jupiter 3.6 to 4.2 degrees wide;
- `pioneer-10-jupiter-cruise`: every other season, Jupiter 1.1 to 1.25 degrees wide, far ahead.
The cruise clips (`build_cruise`): the probe from behind its dish (toward the Earth), Jupiter ahead and growing a little,
the coast's attitude and jets after FORK (glitch: back on its line; failure: Jupiter sliding away). They take the
drawn transit's timing and cues (`rs.DRAWN_AS`). Seasons 2 to 5 share one clip: the rules can't tell them apart.

### Pioneer 11's cruises to Jupiter and Saturn (2026-12-07, user)

Pioneer 11 flies 21 seasons: the departure and four of cruise to Jupiter, the approach and flyby (6), fourteen of
cruise to Saturn (7 to 20), the Saturn approach and flyby (21). Its seasons are alike step for step, so a rule may now
name the mission's seasons (`"seasons": [first, last]`, from 1; `ReplayClips.Rule.inSeason`, the replay passing its
season, `make_index.py` likewise). Pioneer 11's rules come first:

| Seasons | Step | Clip |
|---|---|---|
| 1 | earth-jupiter-transit after the TPI | `pioneer-10-earth-jupiter-transit` (the departure) |
| 2-4 | earth-jupiter-transit | `pioneer-10-jupiter-cruise` (Jupiter far) |
| 5 | earth-jupiter-transit | `pioneer-10-jupiter-cruise-near` |
| 7 | jupiter-saturn-transit | `pioneer-10-jupiter-saturn-transit` (Jupiter behind) |
| 8-11 | jupiter-saturn-transit | `pioneer-11-saturn-cruise-1`: Saturn's globe 0.32 to 0.36 degrees |
| 12-15 | jupiter-saturn-transit | `pioneer-11-saturn-cruise-2`: 0.7 to 0.78 |
| 16-18 | jupiter-saturn-transit | `pioneer-11-saturn-cruise-3`: 1.4 to 1.55 |
| 19-20 | jupiter-saturn-transit | `pioneer-11-saturn-cruise-4`: 2.8 to 3.1 (the rings 2.27 times as wide) |

The Saturn cruises are `build_cruise` with Saturn (`CR_SATURN`), timed as the drawn Jupiter-Saturn transit
(`rs.DRAWN_AS`); entry scripts `p11_saturn1.py` to `p11_saturn4.py`.
