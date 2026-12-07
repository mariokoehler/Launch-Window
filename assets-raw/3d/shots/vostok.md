# Shot list: Vostok (Korabl-Sputnik 2 first; written and built 2026-11-29 night, defaults chosen alone)

The `vostok-*` clips serve eight missions: Korabl-Sputnik 2 (the first to need them) and every Vostok
configuration (uncrewed and crewed, suborbital and orbital, the duration and joint flights). So they
show the spacecraft and what it does, never the crew or the animals, and nothing that only one flight
did. Clips: `vostok-launch-preparations`, `-countdown`, `-launch`, `-ascent`, `-deployment`,
`-earth-orbit`, `-reentry-preparations`, `-retrofire`, `-modules-separation`, `-reentry`,
`-descent-and-landing` (the game maps Korabl-Sputnik 2's retrofire jettison and splashdown steps to
the last two).

**What happened** (Wikipedia's Korabl-Sputnik 2, Vostok (spacecraft), Vostok-K and Vostok 1;
russianspaceweb.com's Vostok pages; checks marked): Korabl-Sputnik 2 flew 19 August 1960 on the
Vostok-L (the R-7 with the Block E upper stage) from Site 1, with the dogs Belka and Strelka, and came
home the next day: the first living things back from orbit. The Vostok spacecraft: a 2.3 m sphere (the
descent module, its covering ablative all round) on a biconical instrument module with its ring of
gas bottles and the TDU retro-rocket; metal straps hold them together. In orbit: orientation by sun
sensor and gas jets, the TDU's burn, the modules' separation (on Vostok 1 a cable bundle held them
together and the stack tumbled until it burned through in re-entry), the sphere's ballistic re-entry
(no steering; it settles heat shield down by its offset centre of mass), its hatch blown, a drogue and
a main parachute, a hard landing on the steppe (the cosmonauts ejected and came down on their own
parachutes; not shown: it doesn't serve every flight).

## The rocket and the pad

Site 1 and the R-7 from Sputnik; the Vostok-L/K adds the **Block E** on its open truss over the
core, and the **fairing** over the sphere (the instrument module stays outside it) *(check the
fairing's shape)*. About 38 m.

## Steps

1-4. **Pad to ascent:** Sputnik's clips with the Vostok rocket (frost, masts, trusses; the strap-ons'
cross). Same stories, same glitches and failures.
5. **Deployment:** high above the Earth, the Block E burns out; springs push the spacecraft off, the
   stage falls back. Glitch: a hang-up, freed on the second try. Failure: the stage's residual
   thrust runs it into the spacecraft.
6. **Earth orbit:** the spacecraft over the Earth, close, then wide. Glitch: it passes into the
   Earth's shadow and the telemetry drops, back in the sun. Failure: too low: it glows and breaks up.
7. **Re-entry preparations:** the orientation: puffs of the jets turn it, retro-rocket forward.
   Glitch: it overshoots, the jets correct it. Failure: it can't hold its attitude, turning on.
8. **Retrofire:** the TDU fires, a long steady burn. Glitch: the burn's thrust wavers. Failure: it
   shuts down early (a short burn).
9. **Modules separation:** the straps let go, the sphere and the instrument module part. Glitch
   (history's own, Vostok 1): a cable bundle holds them; they tumble together, then it parts.
   Failure: they don't separate at all and tumble on as one.
10. **Re-entry:** the sphere, ablative all round, glowing in a sheath, a trail, the Earth coming up.
    Glitch: it oscillates. Failure: it breaks up.
11. **Descent and landing:** over the steppe: the hatch cover blows off, the drogue, then the main;
    the sphere lands with a thump and a dust cloud, tipping over. Glitch: the main fills late; a
    hard landing, it rolls. Failure: the main fails; it hits hard.

## Open questions

1. **Showing the animals or the crew** (the dogs, Gagarin's ejection): not shown, as for every
   mission so far. A clip that showed them would serve only one configuration.
2. **A Soviet ground station** for the orbit's cutaway: none built; the orbit stays in space.

## Decided

The defaults above (chosen alone, 2026-11-29; to review).

## Later clips (written and built 2026-11-30 night, defaults chosen alone)

For `vostok-uncrewed-suborbital`, `-suborbital`, `-orbital-duration-1`, `-2`, `-joint-orbital`: `vostok-suborbital-flight`,
`-reentry-trim`, `-duration-level-i`, `-ii`, `-rendezvous` are Mercury's capsule clips (mercury_space.py, the same drawn
timings) with the Vostok through their `CRAFT` hook; `vostok-retro-shutdown` its own: the TDU burning, cut off (1.4 s).
Glitch: late (2.8 s). Failure: it never cuts off. (`vostok_extra.py`, `vx_*.py`.) The Vostok never flew a rendezvous (Vostok 3
and 4 passed within about 5 km on their own orbits); the joint flight's clip is the game's.

## With the user's model (2026-12-03)

The R-7 Vostok and the Vostok spacecraft (`LW_VOSTOK_MODEL=` for ours; craft_models.r7 with `vostok`, craft_models.vostok)
in every Vostok clip (the Voskhod keeps ours). The pad and climb: the model's core and blocks, its Block E and the
one-piece fairing with its window over the entry hatch. In space: its instrument module (the four clamps follow our
straps' hinges, opening like fingers at the separation), its sphere, the entry hatch's cover (blown off at the landing).
The deployment's failure: the model's retro cone sits 1.3 m deep in the Block E's skirt, so the stage catches the
module's flange from below, the ship tips 30 degrees over the rim about the contact, then tumbles free (checked: nothing
passes through the stage's wall). The clamps graze the rising sphere by 1.4 cm on two frames of the separation (not
visible).

## The steppe (2026-12-07)

The landing clips (and Voskhod's, Soyuz's, the LK-700's and Luna 15's, which build on them) land on the user's steppe
(Steppe-Landing-Terrain, approved 2026-12-07) instead of the 40 km noise plane: dense golden grass, shrubs, swells, hills
toward +Y/-X where the cameras look, a far ridge through a gap. The capsule lands at its origin, on its 15 m flat patch.
