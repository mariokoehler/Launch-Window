# Voskhod (#79-88)

The Vostok's clips with the Voskhod in its place (`LW_VOSKHOD`, set by `scripts/vh_*.py`): `vostok_ship.py` adds the
backup solid retrorocket on the sphere's crown (and, for Voskhod 2's spacewalk, Volga, the inflatable airlock over the
hatch); `r7.py`'s "voskhod" upper puts it on the Molniya's Block I under a fairing over the whole ship (the Voskhod
rocket, 11A57). `vostok_flight.py` and `vostok_extra.py` name their clips `voskhod-*`. Built: the pad clips, ascent,
deployment, earth orbit, suborbital flight, duration, rendezvous, reentry preparations and trim, retrofire, retro
shutdown, modules separation, reentry, descent, landing and recovery.

**Decided alone** *(unconfirmed)*:
1. **The backup retro is gone from the modules' separation on** (the 2D clips let it go with the instrument module; its
   real fate unconfirmed).
2. **The descent ends in the air** (the Vostok's, with no hatch blown: the crew stayed aboard): the landing is its own clip.
   Its failure (the main fails) still hits the ground, as the Vostok's.
3. **The landing and recovery** (`vostok_flight.build_soft`, the drawn reveals 1.2 / 1.8 / 1.8): under the full main,
   the braking rocket in the lines fires at 1.0 s and it settles at 1.1; the recovery helicopter (Gemini's) comes in at
   2.4. Glitch: a gust swings it (0.75), the rocket fires high (0.8), it lands hard (1.1) and tips onto its side.
   Failure: the main tears loose (0.8), it falls and hits (1.05): dust, and it lies dented, no fire.
