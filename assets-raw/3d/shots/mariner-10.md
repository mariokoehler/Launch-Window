# Shot list: Mariner 10 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `mariner-10-flyby` (program `mariner-10`). Clips: `mariner-10-ascent`, `-deployment`, `-tpi`,
`-earth-venus-transit`, `-venus-flyby`, `-venus-mercury-transit`, `-mercury-flyby`; the pad clips through the look's
rules as the Atlas-Centaur's (`atlas-centaur-*`, Surveyor's).

**What happened** (from recall, not checked tonight: Wikipedia's Mariner 10): 3 November 1973, an Atlas-Centaur;
past Venus on 5 February 1974 (the first gravity assist used to reach another planet), then three passes of
Mercury in 1974-75, the first pictures of it.

## Steps (defaults, to review)

4-6. Surveyor's ascent, deployment and TPI with Mariner 10 under the shroud (its panels and magnetometer boom
   folded up; they open after it is let go).
7. **Earth-Venus transit:** Ranger's coast, the Earth falling behind.
8. **Venus flyby:** past the lit side of a pale, faintly banded cloud ball, the probe turning its cameras to
   it. Glitch: its pointing drifts and the jets bring it back. Failure: it drifts and Venus slides away.
9. **Venus-Mercury transit:** the coast with Venus behind.
10. **Mercury flyby:** the same as Venus's, Mercury drawn from the Moon's far side, darker (a stand-in:
    cratered, without maria).

## As built (2026-11-29 night)

`mariner10.py`, `mariner10_space.py` (+ `m10_ascent`, `_deploy`, `_tpi`, `_evt`, `_venus`, `_vmt`, `_mercury`). The
drawn sidecars kept.

**With the user's Atlas-Centaur model (2026-12-03):** its Atlas and Centaur fly the ascent, deployment and TPI
(`craft_models.atlas_centaur`), turned a quarter so its boosters lie where ours did. The booster section drops at
2.9 s and the four insulation panels hinge off at 4.6 s, after the reveals. The fairing and the Centaur's
separation follow in the deployment, the real order. The model's fairing is Surveyor's and holds none of this
program's craft, so our wider halves stay, on the model's fairing seat. The craft sits on our adapter on the
Centaur's mounting ring. The shared pad clips show the model's own fairing; the user accepted that (2026-12-03).

**The user's Mariner 10 (2026-12-04):** the model flies every clip (`craft_models.mariner10`, `LW_MARINER10_MODEL`).
On the Centaur it sits on its own payload adapter, which stays behind; its own D-1A stub and fairing halves replace
the Atlas-Centaur model's fairing (`craft_models.mariner10_shroud`), the halves opening on their hinge lines on the
stub's top as Surveyor's do. After it is let go it unfolds on the model's own timeline (the sunshade first, then the
panels, the magnetometer boom, the high-gain boom, the dish and the scan platform), squeezed into the TPI's opening.
Alone (the transits and flybys) it is open, turned over so its cameras look along -Z. With the flag off every clip
dumps as before.

## The TPI's unfolding and Mercury (2026-12-07)

- TPI: the model's deployment sequence (the sunshade, booms, panels, dish and scan platform, one after another) ran
  inside the 1.2 s every payload opens in, half a second a part (user). It now takes 4.5 s from 4.9 s (ranger_space's
  PAYLOAD `open_s`), and the success and glitch run 10 s instead of the drawn 6 (`tpi_d`, read by surveyor_space.main and
  written into the sidecars), the drawn reveal and cue kept; the failure never lets go and keeps 6 s. The camera follows
  half the probe's lead on the Centaur, so both stay in the frame.
- Mercury flyby: Mercury was the Moon's far side, and its darkening never applied (the map drives the colour), so it
  read as the Moon (user). planets.mercury_material keeps the Moon's map only as crater detail (its contrast squeezed so
  no maria read), mottles it with noise, tints it warmer and darker (MERCURY_TINT), and turns and tilts the globe to an
  unfamiliar longitude.
