# The LK's uncrewed Earth-orbit test (#105; Kosmos 379's T2K)

Scripts: `lk.py` (the lander), `r7.py`'s "lk" upper (the Soyuz-L: the R-7 with the Block I, the LK under the Molniya's
fairing), the pad and ascent through `lkp_*.py` (sputnik_*.py's clips), the rest `lk_space.py` (`lks_*.py`). Built:
`lk-launch-preparations`, `-countdown`, `-launch`, `-ascent`, `-insertion`, `-deployment`, `-earth-orbit`,
`-engine-test`, `-staging`, `-high-orbit`. Still to do: the crewed lander test with the LOK (#106).

**Decided alone** *(unconfirmed)*:
1. **The LK** (design.md §1.1; the user's art): the landing unit a braced frame with tanks, no legs (as the T2K flew);
   the Blok E (one main nozzle, the backup's two either side); the cabin a squashed sphere 2.3 m across, its window,
   hatch, Kontakt's plate on top, thruster pods on short booms (kept inside the fairing's 2.7 m).
2. **The insertion:** the Block I's last burn with the LK on it, the fairing gone (1.6 to 2.4 s; glitch cut at 1.95 and
   relit at 2.7; failure: the relight sputters, a burst at 3.27).
3. **The engine test:** the Blok E's three nozzles light at 0.8 s, the backup's two shut down at 1.4, the main burns to
   3.4 and the lander climbs; glitch: the main sputters (0.95) while the backup carries it, steady from 1.6; failure:
   both go out at 1.6. (The 2D clip's sputter began at the light, 0.8, before the fork: here at 0.95.)
4. **The staging:** the ascent stage climbs off the landing unit at 0.8 s, the camera drawing back to keep both; glitch:
   it sputters and climbs off at 1.6; failure: they don't part, the stack tumbles, the engine stops at 2.8.
5. **The high orbit:** the ascent stage alone far out (9,000 km drawn; Kosmos 379 reached about 14,000 km).
