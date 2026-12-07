# Shot list: Pioneer Venus Orbiter (written and built 2026-11-29 night, defaults chosen alone)

Missions: `pioneer-venus-orbit` (program `pioneer-venus-orbiter`). Clips: `pioneer-venus-orbiter-ascent`, `-deployment`,
`-tpi`, `-earth-departure`, `-earth-venus-transit`, `-venus-approach`, `-venus-orbit`; the pad clips through the look's
rules as the Atlas-Centaur's (`atlas-centaur-*`).

**What happened** (from recall, not checked tonight: Wikipedia's Pioneer Venus Orbiter): 20 May 1978, an
Atlas-Centaur; into Venus orbit on 4 December 1978, it mapped the surface by radar and watched the clouds for
almost fourteen years, until it burned up in 1992.

## Steps (defaults, to review)

4-6. Surveyor's ascent, deployment and TPI with the drum under the Centaur's shroud.
7. **Earth departure** (planets.py's, shared with the Veneras, the Multiprobe and Mars 2): high over the Earth,
   a puff of the Centaur's jets, the drum let go (1.2 s), spinning up, its magnetometer boom telescoping out
   (2.2 s). Glitch: the boom's latch holds until a second firing (2.5 s), the boom out late (3.1 s). Failure: the boom sticks
   part way out (3.0 s) and the drum starts to tumble (silent at 5.5 s).
8. **Transit:** Ranger's coast.
9. **Approach:** Ranger's, Venus ahead.
10. **Venus orbit** (planets.py's): the drum spinning over the clouds, Venus turning below. Glitch: it wobbles
    and settles. Failure: it tumbles and drifts away.

## As built (2026-11-29 night)

`pioneer_venus.py` (the Orbiter and the Multiprobe's bus), `planets.py`'s `build_departure`, `build_venus_orbit`
(Venus casts no shadow: at its size its shadow map swallowed the probe), `pvo_space.py` (+ `pvo_*.py`). The drawn
sidecars kept.

**With the user's Atlas-Centaur model (2026-12-03):** its Atlas and Centaur fly the ascent, deployment and TPI
(`craft_models.atlas_centaur`), turned a quarter so its boosters lie where ours did. The booster section drops at
2.9 s and the four insulation panels hinge off at 4.6 s, after the reveals. The fairing and the Centaur's
separation follow in the deployment, the real order. The model's fairing is Surveyor's and holds none of this
program's craft, so our wider halves stay, on the model's fairing seat. The craft sits on our adapter on the
Centaur's mounting ring. The shared pad clips show the model's own fairing; the user accepted that (2026-12-03).

**With the user's Pioneer Venus Orbiter model (2026-12-05):** the Orbiter and its launch hardware replace ours in every
Orbiter clip (`LW_PVO_MODEL=` for ours; the Multiprobe keeps ours until its model): the drum, despun mast and dish, the
magnetometer boom and the two whips (`craft_models.pvo`), and on the Atlas-Centaur model the base ring on its fairing
seat, the equipment cone, the attach fitting and the D-1A halves hinged at their feet (`pvo_shroud`, as Mariner 10's).
- The root is the separation plane, turned with the Centaur model as Mariner 10's (the dish's boresight down range).
- The whips spring out first, then the boom's outer hinges unfold and it swings round its root, in the model's order,
  over the earth departure's opening (`craft_models.pvo_set`).
- Not used yet: the despun mast held still while the drum spins (the whole craft spins), the dish's tilt, the thrusters'
  and the orbit-insertion motor's exits.

## Earth departure, 2026-12-07

- The departure continues from the TPI, which already parts the probe from its stage: the probe alone, its own model, drifting off over the Earth. The clip no longer draws planets.upper_stage (the old stand-in stage) or a second separation (planets.build_departure; `stage` is ignored now). The drawn timings and cues are kept.
- It still unfolds here, as before (the TPI lets it go folded): the puff, a pyro (`deploy`), the boom out (2.2 s; the glitch late at 3.1 s; the failure stuck part way, tumbling). It spins up after the pyro (the TPI lets it go without a spin).
