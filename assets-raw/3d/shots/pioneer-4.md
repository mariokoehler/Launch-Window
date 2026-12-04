# Shot list: Pioneer 4 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `pioneer-4-flyby`. Clips: the pad's three (the game shares `launch-preparations`,
`countdown`, `launch` among 24 probe programs on eight kinds of rocket: in 3D they are split by rocket
family through `../clips/rules.json`, here `juno2-launch-preparations`, `-countdown`, `-launch`),
`pioneer-4-ascent`, `-deployment`, `-tpi`, `-trans-lunar-coast`, `-lunar-flyby`.

**What happened** (Wikipedia's Pioneer 4 and Juno II; checks marked): launched 3 March 1959 from
Cape Canaveral (LC-5) on a **Juno II**: a Jupiter missile as the first stage (2.67 m across, no fins)
under the same spinning tub of small solid motors as Juno I (11, 3, 1), the last carrying the probe.
Pioneer 4 was a small gold-coated cone (about 51 cm tall, 23 cm across) with a probe antenna on top
*(check)*; it was despun by yo-yo weights after burnout *(check)*, passed the Moon at about 60,000 km
on 4 March (too far for its photoelectric trigger) and went on into orbit round the Sun: the first
American craft to escape the Earth.

## Steps

1-3. **Pad (`juno2-*`):** Explorer's pad clips with the Juno II (LC-26's pad standing in for LC-5,
   its twin): the Jupiter frosting, the tub spinning up, the launch. Same stories.
4. **Ascent:** Explorer's: the long-lens climb; the instrument section parting, the tub's eleven
   lighting. Glitch: one dark, coning. Failure: the booster runs into it.
5. **Deployment:** the last motor burns out; the yo-yo weights unwind and let go; the cone with its
   antenna drifts free of the spent motor. Glitch: a weight late, a wobble. Failure: the spent motor
   bumps the probe, tumbling it.
6. **TPI (the push towards the Moon):** high over the night side, the last stage's burn carries it
   away; the Earth falls behind. Glitch: the burn's short: a lower path (the call-out). Failure: the
   motor fails: it falls back.
7. **Trans-lunar coast:** the tiny cone, spinning, the Earth a disc behind it shrinking, the Moon a
   far crescent ahead. Glitch: signal fades and returns. Failure: the signal is lost.
8. **Lunar flyby:** the Moon sliding past, far off (60,000 km: a large disc, not a looming surface),
   the probe going on. Glitch: it passes further than planned. Failure: it misses entirely, the
   signal gone.

New assets: `juno1.py`'s Juno II variant (the Jupiter booster, Pioneer 4's cone), a Moon (`moon.py`,
a public-domain map, like the Earth's).

## Decided

The defaults above (chosen alone, 2026-11-29; to review). Pad clips per rocket family (a general
rule from here on: the historical rocket, one set of pad clips per family).

## The user's model (2026-12-02)

The user's Pioneer 4 (Launch-Window-3d `Pioneer-4/`, f3befa5; one mesh, nothing moves) replaces our gold cone in all
eight clips (`LW_PIONEER4_MODEL=` for ours): on the Juno II's last motor from the pad through the ascent (juno1.py), on
the fourth stage in space (pioneer4_space.py), its base on the motor's top, as ours. It is 0.51 m tall with its probe
(our cone and antenna reached 0.85 m) and 0.23 m across, the motor's 0.228. Its own despin weights (two blocks on wires
round the battery ring) replace our two yo-yo masses; the yo-yos' empties stay, unseen.
- *To review:* the deployment and the TPI spin the stack at 2 turns a second, 24 degrees a frame, against the model's
  13 stripes 27.7 degrees apart: they seem to creep slowly backwards (a wagon wheel), which reads as a slow spin at the
  game's size; our plain cone showed no spin at all. A slower spin (under about 0.6 turns a second) would turn the right
  way.

## The user's Juno II (2026-12-04)

The user's Juno II (Launch-Window-3d `Juno-II/`, 02fcc59) replaces our Jupiter and tub in the pad clips and the ascent
(`LW_JUNO2_MODEL=` for ours; craft_models.juno2), and its third and fourth stages replace ours in the deployment and the TPI
(craft_models.juno2_stage4, juno2_stage3; the coast and the flyby show the probe alone). Its shroud covers the upper stages on
the pad; in the ascent its kick rocket throws it once the compartment is free (`SHROUD_OFF`, 3.5 s): straight up the 3.35 m the
model needs to clear Pioneer 4, then sideways, turning, gone before the eleven fire. The deployment's camera stands further off
for the model's longer third stage, and in its failure the spent stage knocks the fourth at its cone's mouth.
- *To review:* on the pad the shroud hides the tub, so the countdown's glitch (the tub's spin winding down and starting
  again) no longer shows in the picture: its call-outs carry it. Our Juno II showed the tub bare, which the real one never did.
