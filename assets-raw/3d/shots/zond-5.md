# Shot list: Zond 5 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `zond-5-flyby`. Clips: `soyuz-l1-launch-preparations`, `-countdown`, `-launch`, `-ascent`,
`-deployment-stack`, `-tli`, `-tlc`, `-lunar-flyby`, `-tec`, and two shared by every Soyuz mission:
`soyuz-reentry` and `soyuz-descent-and-splashdown`.

**What happened** (Wikipedia's Zond 5, Soyuz 7K-L1, Proton-K; checks marked): launched 14 September
1968 from Baikonur on a Proton-K with the Block D; the Soyuz 7K-L1 (no orbital module, a dish antenna)
went round the Moon at about 1,950 km on 18 September, came home on a ballistic re-entry and splashed
down in the Indian Ocean on 21 September: the first craft back from the Moon, with turtles and other
living things aboard (not shown).

## Steps

1-3. **Pad (`proton_pad.py`):** storable propellants: no frost; thin reddish-brown vents; the mast
   swinging away; six engines, the cloud out of the pit. Glitch: a brown leak; a mast hold; a thrust
   hiccup. Failure: a hypergolic fire; an early start; dead engines.
4. **Ascent:** the long-lens climb; high up, hot staging (the second stage lights through its truss,
   the first falls away), the fairing and escape tower off. Glitch: the second stage lights late.
   Failure: the stages don't part.
5. **Deployment (the stack):** in parking orbit, the Block D with the spacecraft parts from the third
   stage. Glitch: a hang-up. Failure: the third stage bumps the stack.
6. **TLI:** the Block D's burn, the Earth falling away, then the spacecraft let go. Glitch: a short
   burn. Failure: no burn.
7. **Coast out (TLC):** the spacecraft with its panels and dish, the Earth a disc behind. Glitch: it
   drifts and the jets bring it back. Failure: it drifts off its line.
8. **Lunar flyby:** low over the far side, the Earth rising over the Moon's edge. Glitch: a course
   correction. Failure: off its line.
9. **Coast home (TEC):** the Earth ahead, growing. As the coast out.
10. **Re-entry (shared, every Soyuz):** the descent module heat shield first, glowing. Glitch:
    oscillation. Failure: break-up.
11. **Descent and splashdown (shared):** the main chute, the splash, it floats. Glitch: a partial
    chute, a hard splash. Failure: no chute, it sinks.

## Decided

The defaults above (chosen alone, 2026-11-29; to review). New assets: `proton.py`, `site81.py`,
`soyuz.py` (7K-L1 and 7K-OK).

## As built (2026-11-29 night)

- Scripts: `proton_pad.py` (+ `proton_prep`, `_countdown`, `_launch`; `LW_PREFIX` names another
  Proton mission's pad clips), `zond5_flight.py` (+ `zond5_ascent`, `_deploy`, `_tli`, `_tlc`,
  `_flyby`, `_tec`), `soyuz_return.py` (+ `soyuz_reentry`, `soyuz_splash`).
- The pad: no frost and no white venting roar; the vents and the leak are the oxidizer's brown.
- Ascent: the panels and the dish stay stowed (hidden) under the fairing.
- TLI: the Block D and the spacecraft burn together, the Earth sinking away; the spacecraft isn't
  shown parting from the Block D (that happens off camera).
- Flyby: the Moon drawn at 1/20 scale and distance, the camera 55 degrees down at the limb; the
  surface and the Earth both move at 1.4 degrees a second (about 45 times the real rate, so it reads).
- Re-entry: Biosatellite's, with the descent module (shared by every Soyuz mission).
- Descent and splashdown: the drogue, then an 11 m orange-and-white main (the real one is bigger,
  about 1,000 m²); afloat, the canopy lies down on the water downwind.
- `earth.key_moved` moves the globe and keys its air shader's centre with it (the shell's glow is
  computed about a fixed point: moving the shell alone tears it off the limb).
