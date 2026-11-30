# The Soyuz's Earth-orbit clips (#89-94, and the family's descent and landing)

`scripts/soyuz_space.py` (`LW_SOYUZ`: "l1", the 7K-L1 without its orbital module; "ok" for the 7K-OK later), entry
scripts `sz_*.py`. Built: `soyuz-l1-deployment`, `-suborbital-flight`, `-earth-orbit`, `-duration-level-i`,
`-reentry-preparations`, `-reentry-trim`, `-retrofire`, `-modules-separation`; `soyuz-descent`,
`soyuz-landing-and-recovery`.

**Decided alone** *(unconfirmed)*:
1. **The capsule clips** are Mercury's (mercury_space.py, the same drawn timings) with the Soyuz in its place; the
   retrofire is the main engine's one burn (1.0 to 4.4 s); glitch: it cuts out at 2.4 and relights at 2.9; failure: it
   cuts out at 2.6.
2. **The modules' separation, descent and soft landing** are the Vostok's and Voskhod's (vostok_flight.py, through
   `SEP_SHIP` and `lander`): the descent module pulls away from the service module (glitch: a cable holds them; failure:
   they stay together, as on Soyuz 5); the descent ends in the air; the soft landing fires the engines under the heat
   shield just before the touch (glitch: early, hard, tipped over; failure: the main torn loose).
3. **The deployment:** the L1 on Zond 5's Block D (the third stage hidden), the bolts at 1.0 s; glitch: a second try at
   2.3; failure: it never parts.
