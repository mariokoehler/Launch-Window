# Shot list: Venera 7 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `venera-7-landing` (program `venera-7`). Clips: `venera-7-ascent`, `-deployment`, `-tpi`, `-earth-departure`,
`-earth-venus-transit`, `-venus-approach`, `-probe-release`, `-venus-entry`, `-bus-entry`, `-probe-landing`; the pad clips
through the look's rules as the Molniya's (`r7-molniya-*`: sputnik_prep/countdown/launch with r7.py's "molniya" upper).

**What happened** (from recall, not checked tonight: Wikipedia's Venera 7): 17 August 1970, an 8K78M Molniya from
Baikonur; on 15 December 1970 its lander came down under a parachute that failed part way, hit at about 17 m/s,
probably rolled onto its side, and sent a weak signal from the surface for 23 minutes: the first from another
planet's surface. The bus burned up in the air.

## Steps (defaults, to review)

1-3. The R-7 pad clips with the Molniya: the Block I on the core's truss, a long fairing over the Block L and
   the probe.
4. **Ascent:** the Sputnik's (sputnik_ascent.py) with the Molniya, its own sidecar.
5. **Deployment:** Luna 2's with the Molniya: the Block I lights through its truss and the core falls away; the
   fairing opens.
6. **TPI:** Luna 2's with the Block L alone (the Block I long gone), burning out of parking orbit, the probe let go.
7. **Earth departure** (planets.py's): from the Block L (drawn as a plain short stage), the panels opening.
8-9. **Transit, approach:** Ranger's coast; Venus ahead.
10. **Probe release** (planets.py's): the lander sphere pushed off the bus (0.6 s). Glitch: a second firing
    (1.8 s). Failure: it never parts.
11. **Venus entry** (planets.py's, its timings): the sphere glowing in, the plasma trail. Glitch: it oscillates
    and steadies. Failure: it bursts (3.43 s).
12. **Bus entry:** the bus, no heat shield, burning in; it breaks up at 3.93 s in every variant (it was meant
    to). Glitch: it wobbles from 1.65 s. Failure: the wobble grows.
13. **Landing** (planets.py's): down onto Venus's plain of dark slabs in the orange murk under a small canopy.
    Success: it settles (2.6 s), the canopy let go. Glitch: the canopy let go high, a hard landing (3.2 s), it
    rocks. Failure: it hits hard and rolls onto its side (nothing more comes).

## As built (2026-11-29 night)

`r7.py`'s "molniya" and "molniya-l" uppers (`LW_R7_PROBE`), `molniya_prep`/`_countdown`/`_launch`, `luna2_space.py`'s
`STACK_UPPER`, `CONE_BASE`, `WHIPS`, `venera.py`'s `lander()`, `planets.py`'s `build_probe_release`,
`build_venus_landing`, `venus_ground`, the entry's timing parameters, `venera7_space.py` (+ `v7_*.py`). The drawn
sidecars kept (the ascent's its own).

**The user's R-7 Molniya (2026-12-04):** the model flies the Molniya's pad clips, the ascent, the deployment, the TPI and
the Earth departure (`craft_models.molniya_upper`, `LW_MOLNIYA_MODEL`): its core and blocks, its Block I with its verniers
and three aft segments, the adapter, the Block L with its BOZ truss, and its fairing; Venera 7 on its payload plane
(37.70). In the deployment the Block I's four chambers each burn, its aft segments let go a second after it parts
(pushed out, then tipping away), and the fairing halves swing on their own hinges. The TPI and the departure have the
Block L alone. The deployment's framing is the drawn one, as before: the fairing opens mostly off the frame's right
edge *(to review)*. The Baikonur gantry is shorter than this stack; the user looked at it on the pad and keeps it as it is (2026-12-04).
