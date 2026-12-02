# Shot list: Sputnik 2 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `sputnik-2-orbit` (its own seven clips, no other mission shares them):
`sputnik-2-launch-preparations`, `-countdown`, `-launch`, `-ascent`, `-deployment`, `-earth-orbit`,
`-biometric-data-transmission`.

**What happened** (Wikipedia's Sputnik 2; russianspaceweb.com's Sputnik 2 pages; checks marked):
launched 3 November 1957 from Site 1 on the 8K71PS, a month after Sputnik 1. The satellite, about 4 m
tall on a conical frame: at the top a sphere like Sputnik 1's (its radio), below it an instrument for
the Sun's radiation and cosmic rays, at the bottom the pressurized cabin with the dog Laika. **It was
not meant to separate**: the satellite stayed on the core stage, and the whole core went into orbit.
Telemetry carried Laika's heartbeat, breathing and the cabin's temperature; the cabin overheated and
she died within hours *(check: about 5 to 7 hours)*. Not shown, and the clips stay with the craft.

## Steps

1-4. **Pad to ascent:** Sputnik 1's clips with Sputnik 2's longer fairing (frost, masts, trusses, the
   strap-ons' cross). Same stories, glitches and failures.
5. **Deployment:** in orbit, the core's engines cut off; the nose fairing comes off in two halves and
   Sputnik 2 shows on top of the core, which stays with it (no separation, as it flew). Glitch: one
   half hangs on and goes late, tumbling past. Failure: a half fouls the satellite, bending the
   sphere's antennas.
6. **Earth orbit:** the core with the satellite on it over the sunlit Earth; cut, the town at dusk
   (as Sputnik 1's: the core a bright moving star). Glitch: the point fades in the Earth's shadow.
   Failure: too low: a streak breaking up.
7. **Biometric data transmission:** close on the satellite over the night side and into sunrise
   (`advanced_clip.py`'s sky), the telemetry blips. Glitch: the data drop out, then return. Failure:
   the signal fails and stays silent (the overheating is not shown).

## Open questions

1. **Laika:** not shown, as with every animal so far.

## Decided

The defaults above (chosen alone, 2026-11-29; to review).

## The user's model (2026-12-02)

The user's Sputnik 2 (Launch-Window-3d `Sputnik-2/`, 5419d25) stands on the R-7's model in all seven clips (with the R-7's
model only: its adapter is fitted to that core; `LW_SPUTNIK2_MODEL=` for ours):
- **On the core:** a conical adapter (0.95 m, the rocket's grey-green, designed by the model's session) from the core's
  top to the satellite's 2 m base; the satellite and the fairing about 4 m over it, 0.5 m taller than ours. The adapter
  and the satellite never move.
- **The fairing is one piece** (the user's brief, from the museum mock-up's photos; russianspaceweb.com's diagram names a
  fairing release mechanism and a pyro-pneumatic lock, design.md section 1.1): two locks hold it on the transfer cone's
  rim, at 0 and 180 degrees, and a spring at its top pushes it straight off along the axis once they let go. So the
  deployment changed (`deploy_model`; ours parting in two halves stays for `LW_SPUTNIK2_MODEL=`):
  - *Success:* both locks puff, the fairing slides off at 1.2 m/s and only starts turning, slowly, once it is 2.84 m out,
    clear of the satellite (the model's README).
  - *Glitch:* one lock puffs and the fairing stays; the other lets go 0.9 s later and it goes, straight.
  - *Failure:* one lock lets go and the other holds: the spring cocks the fairing 3 degrees on it and its far side knocks
    into the satellite near the top (a puff and a few chips of the fairing, 0.2 s in); the lock tears out and the
    fairing goes off crooked, tumbling once clear. It overlaps the satellite for about 0.4 s round the knock, hidden by
    the puff.
- **Biometric data:** the stack slides back along its axis by the adapter's 0.95 m, so the satellite fills the close-up
  as ours did (its top ran off the frame's edge).
- **The pad:** Baikonur's gantries and masts clear the model's adapter and fairing in every frame of the preparations
  and the countdown (checked mesh against mesh).
- **No whips:** the model's sphere has no antennas, so the deployment's failure no longer bends them, and the earth
  orbit's failure burns none off.
- **The earth orbit's failure:** its glow sat inside our open frame, where the model is solid, so it was hidden: it now
  piles up ahead of the nose, turning with the stack, and streams back over the satellite, the light there with it.
