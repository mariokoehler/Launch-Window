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

## The user's model (2026-12-02)

The user's Zond 5 (Launch-Window-3d `Zond-5/`, d719645) is the 7K-L1 in every clip that builds one
(craft_models.zond5; `LW_ZOND5_MODEL=` for ours): Zond 5's flight from the ascent on, the L1's Earth-orbit tests
(shots/soyuz.md) and its lunar approach. Our empties stay, so the clips move as before:
- **Fitted:** the instrument compartment with its wings under our service module's empty; the descent module, with
  the dish's boom, under our descent module's, moved down 0.37 m to the model's heat shield (2.38 m over the aft
  flange); the support cone (the model's nose: the lattice with its box units) on top, where our adapter ring was. Our
  engine is an empty mesh where the retro flame still hangs, centred on the model's four nozzles.
- **Two poses, nothing unfolds on camera yet:** folded with the cone on, on the Proton, under the fairing (it clears
  the fairing's profile by 8 cm, at the folded boom) and after the fairing goes in the ascent; unfolded with the cone
  gone everywhere in space, on the Block D as alone (as ours were). *To review:* when the wings opened (on the Block D
  in the parking orbit, or only once it let go) and when the cone went (one search result: before the Block D's first
  burn). The model's hinges are rigged (craft_models.zond5_set keys them in its deployment order), so the L1's
  deployment off the Block D could show the unfolding.
- **The dish's boom** hangs from the descent module (the model's bracket), so it rides with it at the modules'
  separation. *To review:* what happened to the dish before the re-entry.
- **The landings keep our capsule:** `soyuz-descent` and `soyuz-landing-and-recovery` serve every Soyuz and follow
  the shared `soyuz-reentry`, whose capsule is ours (the 7K-OK's), so vostok_flight.py builds them with ours. Zond 5's
  own capsule changes look between its modules' separation and its re-entry.
- **Framing:** the model's wings are three panels each, longer than our two. The close coast and flyby shots crop them
  at the frame's top and bottom; their camera is shared with the Gemini's and Apollo's coasts, so it stays.

**With the user's Proton-K model (2026-12-04):** its stages, Block D and adapter replace ours in every clip that shows the Proton (`craft_models.proton_k`, `LW_PROTON_MODEL=` for ours), turned a quarter so its fairings' halves part sideways, as ours did; `proton.py` takes its stations (the spacecraft's plane 47.97). The flames sit on its exits: the six RD-253s, the second stage's four engines' plane, the RD-58 deep in stage 3's adapter. The Proton pad clips show its planetary fairing (no payload on the pad). The Zond flies under its L1 fairing and escape tower; Checked through every frame: the stowed Zond touches neither (Zond-5's fix, 2.3 cm at the closest).

**Site 81 with the user's model (2026-12-06):** `site81_model.py` replaces site81.py's pad (`LW_SITE81_MODEL=` for ours).
- Built in the Proton-K model's frame, turned with it (PK_YAW): the rocket's root on the deck (z 0, its nozzle exits), the
  six supports under the outboard blocks, the two flame trenches along our +-Y, the service tower parked down its track.
- No cable mast on the real pad: the countdown's mast swing is the erector's head lowering from the rocket into its slot
  (the glitch's stall the same). The countdown's first shot, aimed up the rocket where our mast swung, keeps its framing.
- At lift-off (`key_liftoff`, from the rocket's first motion): the docking unit drops and the supports fold into their
  niches; then the covers close; the lid over the deflector only once the unit is down and the rocket 1 m up.
- The launch's cloud pours out of both trenches (r7_fx's pit cloud turned down each).
