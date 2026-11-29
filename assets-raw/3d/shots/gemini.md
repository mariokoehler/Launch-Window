# Shot list: Gemini (written and built 2026-11-30 night, defaults chosen alone)

Missions: `gemini-uncrewed-suborbital` ... `gemini-orbital-duration-3` (program `gemini`). Clips so far: the pad's (`gemini-launch-
preparations`, `-countdown`, `-launch`), `gemini-ascent`, `-deployment`, `-suborbital-flight`, `-earth-orbit`, `-duration-level-ii`,
`-reentry-trim`, `-reentry-preparations`, `-retrofire`, `-retrofire-jettison`, `-reentry`, `-descent-and-splashdown`, `-recovery`,
`-rendezvous-target-approach`, `-rendezvous`, `-target-approach`, `-docking`, `-insertion`, `agena-deployment`; the Agena target's pad
clips and ascent through the look's rules (vehicle `atv`: `atlas-agena-*`, `ranger-3-ascent`); the spacewalks: `gemini-eva-setup`,
`-eva-experiments`, `-eva-teardown`, `-eva-out`, `-eva-pair`, `-eva-standup-docked`, `-eva-out-docked`, `-eva-photo-docked`.

**What happened** (from recall, not checked tonight: Wikipedia's Project Gemini): 1964-66, the Titan II GLV from LC-19; two
uncrewed flights, then ten crewed: the first American spacewalk (Gemini 4), two weeks in orbit (Gemini 7), the first
rendezvous (6A and 7) and docking (Gemini 8, with an Agena target), high orbits on the Agena's engine (10, 11). In orbit
the equipment section was dropped before the retrofire, the retro section after it; the capsule came down under one main
parachute into the sea, a flotation collar fitted by swimmers, a helicopter picking up the crew.

## Steps (defaults, to review)

1-3. **Pad:** the Atlas pad's clips with the Gemini-Titan II (`atlas.py`'s "gemini" kind: white, its two stages, no frost,
   vapour or venting: storable propellants), LC-12's pad standing in for LC-19 (its erector not drawn).
4-5. **Ascent, deployment:** Ranger's: the first stage drops at the staging cue (the second lit already: hot staging).
6-12. Mercury's capsule clips (mercury_space.py) with Gemini: the retrofire's four retrorockets fire in turn; the trims let
   the equipment section go (3.6 s; the glitch 4.6 s; the failure never); the retro jettison drops the retro section.
13. **Re-entry, splashdown:** Mercury's (Biosatellite's and the Soyuz's), the re-entry module alone.
14. **Recovery:** the capsule afloat, leaning, in its orange flotation collar, a helicopter over it. Glitch: it lists. Failure:
    it sinks (Mercury 4's fate, drawn for any capsule).

15. **Rendezvous** (two Geminis): the chaser's burn closing on the other (glitch short, failure drifting away); station
    keeping 10 m off (glitch drifts and comes back, failure drifts off).
16. **Target approach, docking** (the Agena): closing and braking (glitch too fast and a hard brake, failure sliding past);
    nose into the docking cone (glitch bounces and goes in again, failure backs away).
17. **Insertion:** docked, the Agena's engine raising the orbit (glitch cut short, failure sputtering and a burst).
18. **The Agena's deployment:** Ranger's, the shroud opening on the docking cone.
19. **Spacewalks** (a suited figure, drawn simply; the Gemini lying along its orbit, its hatches up): the hatch opens
    (0.3 s), the astronaut stands up in it (setup; glitch sticks half out, failure goes back in and the hatch closes);
    works by the adapter (glitch drifts off on the umbilical and back, failure lets a tool float away); floats out on the
    umbilical (glitch tumbles on it, failure goes back in; the pair's two astronauts); back in, the hatch closing (glitch
    jams half way then closes, failure won't close: Gemini 4's trouble); docked to the Agena: stands up in the hatch
    (glitch the hatch stiff, failure can't), out along the stack, photographing (failure: the camera floats away).

## As built (2026-11-30 night)

`gemini.py` (the spacecraft, `capsule_only`, the Agena target), `atlas.py`'s "gemini" kind, `atlas_pad.py`'s `STORABLE`,
`gt_*.py` (the pads), `mercury_space.py`'s hooks (`RETROS`, `PACK`, `RV_CRAFT`, `RV_TOP`, `SHIELD_R`), `gemini_space.py`
(+ `gx_*.py`; a helicopter). The drawn sidecars kept.
