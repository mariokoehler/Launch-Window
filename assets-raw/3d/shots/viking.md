# Shot list: Viking (written and built 2026-11-29 night, defaults chosen alone)

Missions: `viking-orbiter-and-lander` (program `viking`). Clips: `viking-ascent`, `-deployment`, `-tpi`, `-earth-mars-transit`,
`-mars-approach`, `viking-separation`, `mars-entry`, `mars-descent`, `mars-landing`, `mars-surface`, `viking-mars-orbit`; the pad
clips through the look's rules as the Titan IIIE-Centaur's (`titan-centaur-*`: atlas_pad.py with atlas.py's "titan" kind,
on LC-12's pad as a stand-in for LC-41).

**What happened** (from recall, not checked tonight: Wikipedia's Viking 1): 20 August 1975, a Titan IIIE-Centaur; into Mars
orbit on 19 June 1976; the lander separated on 20 July 1976, came in behind its aeroshell, under a parachute, then on
its terminal engines, and landed in Chryse Planitia: the first successful landing on Mars. It worked for over six
years; its sampler dug the soil for the biology experiments.

## Steps (defaults, to review)

1-3. **Pad:** the Titan IIIE (the core between its two solids, the Centaur Standard Shroud over the Centaur and
   Viking) at the Atlas's pad clips' places: no frost (storable propellants; the Centaur's is inside the shroud),
   the Centaur's boil-off through the shroud. *(The core is drawn lit at liftoff with the solids; it lit near their
   burnout.)*
4-6. Surveyor's ascent (the solids drop at staging), deployment and TPI on the Titan.
7-8. **Transit, approach:** Ranger's coast; Mars ahead.
9. **Separation:** over Mars, the capsule let go of the orbiter (0.8 s), its thrusters firing for the de-orbit burn
   (2.3 s). Glitch: the burn stops short and goes again (2.97 s). Failure: it puffs once and nothing more.
10. **Entry** (planets.py's, Venera 7's timings, over Mars): the aeroshell glowing in.
11. **Descent:** in the butterscotch sky, the lander in its backshell under the parachute; it drops free (2.7 s)
    and its engines light. Glitch: it drifts off its attitude and comes back. Failure: the engines never light.
12. **Landing:** down on its engines onto the rock-strewn plain, the dust blowing. Success: it settles (3.3 s).
    Glitch: the engines cut too high (2.4 s), a hard landing (2.8 s). Failure: a leg finds a rock and it tips over.
13. **Surface:** the cameras turning (0.4 s), the sampler's boom reaching out (1.7 s) and scooping. Glitch: the boom
    jams half out. Failure: nothing more moves.
14. **Orbit** (planets.py's): the orbiter over Mars.

## As built (2026-11-29 night)

`atlas.py`'s "titan" kind (`atlas_fx._radius` guarded), `atlas_pad.py`'s Titan shots, `titan_prep`/`_countdown`/`_launch`,
`viking.py` (the orbiter, the capsule, the lander), `planets.py`'s `mars_world`, `mars_ground` (the Venus plain recoloured),
the entry over Mars, `viking_space.py` (+ `vk_*.py`). The drawn sidecars kept.

**Fixed 2026-12-03:** the flight clips had been building the Atlas-Centaur, not the Titan IIIE. `vk_*.py` set the
"titan" kind, but `surveyor_space`, imported first, overrode it; it now only sets a default. Re-rendered on
the Titan IIIE.

**With the user's Titan IIIE-Centaur model (2026-12-04):** the model (TC-4, as it launched Viking 1) replaces our Titan
IIIE in the pad clips, the ascent, the deployment and the TPI (`craft_models.titan3e`, through `atlas.py`'s "titan" kind
with the Centaur on top; `LW_TITAN3E_MODEL=` for ours; the lunar Gemini stacks keep our Titan IIIC). It is turned so its
front (the "4" on the shroud) faces the pads' cameras. At liftoff only the solids burn; at staging each solid goes out and
aft, its nose tipping out. In the deployment the shroud's halves swing out on their own hinge lines to their release
angle (60 degrees), then drift free; the Centaur backs out of the interstage (its RL10s 2.75 m inside) before the core
turns away. The flames sit on the model's exits; the core's two LR87s share one flame between them *(to review)*. The
stack is 1.8 m taller than ours, so it stands above LC-12's umbilical tower *(to review: LC-12 stands in for LC-41)*. In the preparations' close shot (the vent) the shroud's tip touches the frame's top edge *(to review)*.
Viking is still ours, seated on the model's payload plane, until its own model.

**With the user's Viking model (2026-12-05):** Viking 1's orbiter, lander capsule and lander replace ours in every Viking
clip after the shroud opens (`craft_models.viking` and friends, `LW_VIKING_MODEL=` for ours), seated on the Titan IIIE
model's VTA as the model's gate proved; its launch adapter stays on the Centaur. In the deployment and the TPI the
bioshield's cap lifts off, then the solar panels unfold in their two steps, the outer panels, the relay antenna, the
high-gain antenna and the scan platform, on the model's own timeline. The separation, the approach and the transit show it
deployed; the orbit, the orbiter alone (the bioshield's base and the capsule adapter left on it). The entry flies the
aeroshell with the lander folded inside. The descent shows the base cover under the model's parachute: its canopy rides
about 30 m up, so the clip now opens wide on the whole canopy and moves in to the old framing before the lander drops
(1.0 to 2.6 s) *(to review)*. The landing comes down with the legs out and the boom, the mast and the sampler still
folded; the surface has them out, the sampler's shroud gone, the cameras turning about their posts and the boom reaching
16 degrees down to the ground (2.9 m out), the dust where its head lands. Since 713d3742 the model's canopy is the main
in the shared descent and splashdown clips too (`recovery.viking_canopy`, the 3D README); Mercury's will be the
Mercury-Redstone model's own. *(To review: the seat's yaw on the VTA, 37 degrees in the model's frame turned into ours,
was taken from the model's gate, not checked in a close shot here.)*

LC-41 (2026-12-07): the Titan III's pad clips (the IIIE-Centaur's, and the IIIC's with the Transtage or a Gemini stack)
stand on the user's LC-41 (lc41.py, lc41_model.py) in place of lc12's stand-in, the 1966 pad with the IIIE's Centaur
frame, boom and 1975 sign when the Centaur flies. Its platforms are drawn back into the umbilical tower and the service
tower is parked north. The shots are turned a quarter turn, so the rocket stands before its tower with the service tower
aside, and raised with the pad; the tail shot looks over the transporter's railing. At lift-off the umbilical booms
swing open and the supports drop, both before the rocket rises.

TPI fixes (2026-12-07): the Centaur's burn now shows both RL10s' flames, one on each nozzle exit of the Titan IIIE model
(`TC_Exit_Centaur_1` and `_2`). The second flame had only been hung for the Atlas-Centaur model, so Viking burned on
one, off to one side. The struts that stayed floating ahead of the Centaur after the let-go are the model's spacecraft
adapter (`VK_SCAdapter`: four tripods on the VTA, launch only). They belong to the stage and stay on it, as before, but
they were seated with the orbiter's separation plane at the VTA's top, 1.95 m too high: inside the orbiter while
mated, and hanging 1.95 m above the VTA once it left. They now keep their own seat in the model (feet on the VTA, apexes
under the bus), so they ride with the Centaur with no gap (`craft_models.viking`). *(To review: the flames' look side on.)*

The ground (2026-12-07, user): the lander and every stone floated about 25 cm over the plain in the landing and the
surface. planets.venus_ground lowered the displaced ground 0.25 m under its stones and the landers; it is at z 0 now,
level within 3 m of the landing spot, each stone bedded at the ground's height under it. The footpads stand 2 cm into
the soil once down (`LD_SINK`, viking_space.py). The landing's failure tips over the edge between legs 2's and 3's
pads (-42 degrees, `LD_TIP`), leg 1 lifting; it used to turn about a line inside one pad and sink half into the ground.
