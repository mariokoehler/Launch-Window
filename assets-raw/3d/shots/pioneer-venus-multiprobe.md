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

**With the user's Multiprobe model (2026-12-05):** the bus and its four probes replace ours in every clip
(`LW_PVM_MODEL=` for ours; `craft_models.pvm`, `pvm_probe`).
- On the Centaur under the Orbiter model's D-1A fairing, base ring, equipment cone and attach fitting (`pvo_shroud`:
  the Multiprobe project shares the Orbiter's frame and launch hardware).
- The releases keep their timing: the large probe's holder is `mp-large`, the small probes `mp-small0..2` (PC-403's
  1..3). Each small probe's flyaway clamp swings open with the bus over 0.25 s, then leaves it on a straight line,
  tumbling slowly (no longer turning with the bus: the user's note, 2026-12-05); the probe that never parts keeps its
  clamp shut.
- Entries: the probe alone (the large one whole, the small one with its yo-yos gone), its heat shield charring through
  the glow (the model's `char`, 0 at the glow's start to 1 at its peak's end).
- The large descent: the vessel alone under the model's main chute, open; its canopy hangs 9.3 m up its lines, so the
  camera stands back (planets.build_cloud_descent's `draw_chute=False` and `look`). The small descent: the probe charred,
  its doors and the nephelometer door open.
- Not used: the yo-yos unwinding, the large probe's pilot chute and aft cover coming off (`poses.lp_descent`), the
  probes' spin.

## Earth departure, 2026-12-07

- The departure continues from the TPI, which already parts the probe from its stage: the probe alone, its own model, drifting off over the Earth. The clip no longer draws planets.upper_stage (the old stand-in stage) or a second separation (planets.build_departure; `stage` is ignored now). The drawn timings and cues are kept.
- It flies as the TPI left it (the bus has nothing to unfold): the puff, a pyro (`deploy`), and the same 25 deg turn the deployed probes make; the glitch's latch fires again and it turns late; the failure's turn sticks and it tumbles. It spins up after the pyro (the TPI lets it go without a spin).
