# Shot list: Luna 17 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `luna-17-landing`. Clips: `luna-17-ascent`, `-deployment`, `-tpi`, `-trans-lunar-coast`, `-lunar-approach`,
`luna-landing-rover`, `lunokhod-deploy`, `lunokhod-drive`; the pad clips through the look's rules as the Proton's
(`proton-*`, Luna 15's).

**What happened** (from recall, not checked tonight: Wikipedia's Luna 17, Lunokhod 1): November 1970, a Proton;
the Ye-8 landed in Mare Imbrium on 17 November, unfolded its ramps and Lunokhod 1 rolled down; it drove about
10 km over eleven lunar days, its lid opened by day for its solar cells and closed at night over the
isotope heater.

## Steps (defaults, to review)

1-8. Luna 15's clips with the Ye-8 carrying the rover (two ramps folded up beside it).
9. **Landing:** Luna 15's landing, the rover on the deck.
10. **Deploy:** the ramps unfold to the ground (0.2-2.6 s), the lid opens (3.0-3.6 s), the rover rolls down the
    front ramp (4.6 s). Glitch: its wheels turn but it sits, dust spitting, and rolls at 5.5 s. Failure: the lid
    never opens and nothing more happens.
11. **Drive:** across the mare, its tracks behind it, past a rock (the same in every variant), the lander's ramps at the frame's edge. Glitch: it stops
    beside the rock, backs off and steers away from it. Failure: it bogs down at 3.2 s, its wheels digging in, nose down,
    and stops.

## As built (2026-11-29 night)

`lunokhod.py`, `ye8.py`'s rover kind (`LW_YE8=rover`), `luna17_space.py` (+ `l17_*.py`, the deploy and drive as
`l17_lkdeploy`, `l17_lkdrive`). The drawn sidecars kept.

**With the user's Proton-K model (2026-12-04):** its stages, Block D and adapter replace ours in every clip that shows the Proton (`craft_models.proton_k`, `LW_PROTON_MODEL=` for ours), turned a quarter so its fairings' halves part sideways, as ours did; `proton.py` takes its stations (the spacecraft's plane 47.97). The flames sit on its exits: the six RD-253s, the second stage's four engines' plane, the RD-58 deep in stage 3's adapter. The Proton pad clips show its planetary fairing (no payload on the pad). The lander keeps our fairing's halves, on the model's adapter (as Luna 15's). Stage 3 no longer tumbles until the Block D is out of the adapter.

**With the user's Luna 17 model (2026-12-04):** Luna 15's KT with the user's rover deck, its four folding rails and Lunokhod 1 replace our lander and rover in every Luna 17 clip (`craft_models.luna17`, `LW_LUNA17_MODEL=` for ours), in the Proton-K's planetary fairing as Luna 15's (it fits by 7.9 cm). The rails stand folded up until the deploy, then unfold to the ground on both hinges (0.2 to 2.6 s); the high-gain antenna swings up off the lid (2.4 to 2.95 s) before the lid opens, in the failure too; the rover rolls off the front rails along the model's own path (its lowest wheel touching), its ninth wheel raised, and drives with it down, every wheel turning with the distance. The model's deck stands 1.70 m up and its rails reach 4.2 m out, so the rover rolls 1.75 times as fast as the drawn timings had it *(to review: about 4 m/s at the end; the real one went 1 to 2 km/h. Our rover ended the success with its front wheels on the ground and its back wheels on the ramp; about 1.35 would end the model's the same way, 1.75 has it clear of the ramp)*; the glitch's late roll ends nose down at the rails' top.

## The roll-off at the drive's speed (2026-12-07)

The rover rolled off at about 4 m/s, against 0.55 m/s in the drive that follows (user). It now rolls at the drive's
speed (DP_V, reached over 0.6 s), from 4.0 s (its cue moved from 4.6) right after the lid opens. The clip is longer than
drawn: 11 s for the success, 12 s for the glitch (it slips on the deck first). It ends with the front wheels on the
ground and the back still on the rails. The failure (the lid stays shut) keeps 6.4 s.
