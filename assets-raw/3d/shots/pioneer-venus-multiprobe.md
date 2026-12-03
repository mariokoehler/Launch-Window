# Shot list: Pioneer Venus Multiprobe (written and built 2026-11-29 night, defaults chosen alone)

Missions: `pioneer-venus-multiprobe-entry` (program `pioneer-venus-multiprobe`). Clips: `pioneer-venus-multiprobe-ascent`,
`-deployment`, `-tpi`, `-earth-departure`, `-venus-approach`, `multiprobe-large-release`, `multiprobe-small-release`,
`multiprobe-large-entry`, `-large-descent`, `-small-entry`, `-small-descent`; the pad clips through the look's rules as the
Atlas-Centaur's (`atlas-centaur-*`).

**What happened** (from recall, not checked tonight: Wikipedia's Pioneer Venus Multiprobe): 8 August 1978, an
Atlas-Centaur; the large probe was released on 16 November, the three small ones on 20 November; all four entered
Venus's atmosphere on 9 December 1978, the large one under a parachute (dropped partway down), the small ones
falling free; one small probe kept sending from the surface for about an hour. The bus burned up in the air.

## Steps (defaults, to review)

4-8. The Orbiter's clips (pvo_space.py) with the Multiprobe's bus: the cone carrying the large probe, the three
   small ones round it; the departure with nothing to unfold (the glitch only a second firing, the failure tumbling).
9. **Large release:** the bus spinning, Venus beyond it; the large probe pushed off its nose (0.8 s). Glitch: it
   hangs on until a second firing (2.0 s). Failure: it never parts.
10. **Small release:** the three small probes flung off round the cone (1.6 s). Glitch: one hangs on until
    2.3 s. Failure: one never parts.
11, 13. **Entries** (planets.py's): heat shield first into Venus's air, the glow and the plasma trail. Glitch: it
    oscillates and steadies. Failure: it bursts (3.2 s).
12, 14. **Descents** (planets.py's): down through the yellow clouds, wisps streaming up past; the large probe
    under its parachute, the small ones falling free. Glitch: it swings hard and steadies. Failure: it sinks away
    into the murk below.

## As built (2026-11-29 night)

`pioneer_venus.py`'s multiprobe kind and `probe()`, `planets.py`'s `build_venus_entry`, `clouds_world`,
`build_cloud_descent`, `build_venus_approach` (now shared with Mariner 5 and the Orbiter), `pvm_space.py` (+ `pvm_*.py`).
The drawn sidecars kept.

**With the user's Atlas-Centaur model (2026-12-03):** its Atlas and Centaur fly the ascent, deployment and TPI
(`craft_models.atlas_centaur`), turned a quarter so its boosters lie where ours did. The booster section drops at
2.9 s and the four insulation panels hinge off at 4.6 s, after the reveals. The fairing and the Centaur's
separation follow in the deployment, the real order. The model's fairing is Surveyor's and holds none of this
program's craft, so our wider halves stay, on the model's fairing seat. The craft sits on our adapter on the
Centaur's mounting ring. The shared pad clips show the model's own fairing; the user accepted that (2026-12-03).
