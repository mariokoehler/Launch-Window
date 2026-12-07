"""Pioneer 10 (March 1972, the first to Jupiter) and Pioneer 11 (April 1973, Jupiter, then Saturn) from the climb to the
giants: `pioneer-10-ascent`, `-deployment`, `-tpi` (Surveyor's on the Atlas-Centaur, as Mariner 10's; its third stage, the
TE364-4, not drawn), `-earth-jupiter-transit` (Ranger's coast), `-jupiter-approach`, `-jupiter-flyby` (planets.py's), and
Pioneer 11's `-jupiter-saturn-transit` (the coast with Jupiter behind), `-saturn-approach`, `-saturn-flyby` (planets.py's);
the cruises deep in the transits, the planet ahead growing season by season: `pioneer-10-jupiter-cruise`, `-near`, and
`pioneer-11-saturn-cruise-1` to `-4` (the 3D rules pick them by the mission's season);
three variants each, as frames, timed to the drawn sidecars (Mariner 6's). The probe spins, its booms out.
(shots/pioneer-10.md)

    blender -b --python assets-raw/3d/scripts/p10_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/pioneer10_space.py -- --sidecars
"""
import json
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "centaur"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pioneer10  # noqa: E402
import planets  # noqa: E402
import ranger_space as rs  # noqa: E402
import surveyor_space  # noqa: E402


def opened(col):
    r = pioneer10.build(col)
    pioneer10.set_open(1.0)
    return r


rs.PAYLOAD = dict(build=lambda col, parent: pioneer10.build(col, parent), root="p10", key_open=lambda f, u: pioneer10.key_open(f, u),
                  shroud_r=None if pioneer10.MODEL else 1.65)
if pioneer10.MODEL:                               # (the model brings its own D-1A fairing and stub, Mariner 10's)
    rs.PAYLOAD["shroud"] = pioneer10.craft_models.pioneer10_shroud
rs.SHIP = opened
rs.VIEW = 1.6


def jupiter_behind(variant, n):
    rs.build_coast(variant, n)
    planets.venus_behind("jupiter")


CR_SIZE = {"far": (1.1, 1.25), "near": (3.6, 4.2)}   # Jupiter's width (degrees) at the clip's start and end: far off in the
#                                                     middle seasons, near in the last before the approach (user, 2026-12-07:
#                                                     the cruise showed the Earth departure every season)
CR_SATURN = {"s1": (0.32, 0.36), "s2": (0.7, 0.78), "s3": (1.4, 1.55), "s4": (2.8, 3.1)}   # Saturn's globe (degrees; its
#                                                     rings 2.27 times as wide): Pioneer 11's 14 seasons to Saturn in four
#                                                     steps, the rules' seasons 8-11, 12-15, 16-18, 19-20 (user, 2026-12-07)
CR_DIST = 2.0e5                                       # (Jupiter's distance in the scene; its radius from the width)


def build_cruise(variant, n, stage, planet="jupiter"):
    """Deep in the cruise: the probe from behind its dish (toward the Earth), the planet ahead, growing a little. The
    coast's attitude and jets (glitch: off its line at FORK, the jets bring it back; failure: it stays off, Jupiter
    sliding away)."""
    import math
    import common
    import launch_clip
    import style_tests
    import vostok_flight
    from mathutils import Matrix, Vector
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    rs.black_space(sun_elev=15, sun_rot=300)
    c0, a0 = rs.framed((-12.0, -5.0, 2.5), (10.0, 0.0, 0.0))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.3, 1.0e6
    w0, w1 = (CR_SATURN if planet == "saturn" else CR_SIZE)[stage]
    up = math.tan(math.radians(2.5))
    home = Vector((CR_DIST, 0.0, CR_DIST * up))
    j = getattr(planets, planet)(common.collection("planet"), home, 1.0)
    rg = rs.lone_ranger(common.collection("ranger"), along=Vector((-1, 0, 0)))    # its dish toward the Earth, behind
    r0 = rg.matrix_world.copy()
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / rs.FPS
        w = w0 + (w1 - w0) * min(1.0, t / 6.4)
        j.scale = (CR_DIST * math.tan(math.radians(w) / 2),) * 3
        j.keyframe_insert("scale", frame=f)
        slide = Vector()
        if variant == "failure" and t > rs.FORK:
            slide = Vector((0, CR_DIST * 0.12 * rs.smooth((t - rs.FORK) / 2.5), CR_DIST * 0.03 * rs.smooth((t - rs.FORK) / 2.5)))
        if variant == "glitch" and t > rs.FORK:
            slide = Vector((0, CR_DIST * 0.04 * rs.smooth((t - rs.FORK) / 0.6) * (1 - rs.smooth((t - rs.JETS - 0.3) / 1.0)), 0))
        j.location = home + slide
        j.keyframe_insert("location", frame=f)
        a = rs.attitude(variant, t, "coast")
        turn = (r0 @ rs.spun(t)) if rs.SPIN else (Matrix.Rotation(math.radians(3) * t, 4, "X") @ r0)
        rs.keyed(rg, f, Matrix.Rotation(a, 4, Vector((0.3, 0.4, 1.0)).normalized()) @ turn)
        rs.cam_keys(cam, f, c0 + Vector((0.08, 0.04, 0.0)) * rs.VIEW * t, a0)
    if variant != "success":
        vostok_flight.jets(pcol, "jet", Vector((-1.0, 0.8, 0.4)) * rs.VIEW, int(round(rs.JETS * rs.FPS)), n, Vector((0, 1, 0)), 47)
    rs.blur()


CLIPS_OF = {"ascent": "pioneer-10-ascent", "deploy": "pioneer-10-deployment", "tpi": "pioneer-10-tpi",
            "transit": "pioneer-10-earth-jupiter-transit", "cruise": "pioneer-10-jupiter-cruise",
            "cruise_near": "pioneer-10-jupiter-cruise-near", "japproach": "pioneer-10-jupiter-approach", "jflyby": "pioneer-10-jupiter-flyby",
            "stransit": "pioneer-10-jupiter-saturn-transit", "sapproach": "pioneer-10-saturn-approach", "sflyby": "pioneer-10-saturn-flyby"}
CLIPS_OF.update({f"scruise{k}": f"pioneer-11-saturn-cruise-{k}" for k in (1, 2, 3, 4)})
rs.DRAWN_AS.update({"pioneer-10-jupiter-cruise": "pioneer-10-earth-jupiter-transit",      # (3D only: the transit's
                    "pioneer-10-jupiter-cruise-near": "pioneer-10-earth-jupiter-transit"})  # timing and cues)
rs.DRAWN_AS.update({f"pioneer-11-saturn-cruise-{k}": "pioneer-10-jupiter-saturn-transit" for k in (1, 2, 3, 4)})
surveyor_space.CLIPS_OF.clear()
surveyor_space.CLIPS_OF.update(CLIPS_OF)
surveyor_space.BUILD.update({
    "transit": rs.build_coast, "cruise": lambda v, n: build_cruise(v, n, "far"),
    "cruise_near": lambda v, n: build_cruise(v, n, "near"), "japproach": lambda v, n: planets.build_planet_approach(v, n, "jupiter"),
    "jflyby": lambda v, n: planets.build_flyby(v, n, "jupiter", opened, view=1.4),
    "stransit": jupiter_behind, "sapproach": lambda v, n: planets.build_planet_approach(v, n, "saturn"),
    "sflyby": lambda v, n: planets.build_flyby(v, n, "saturn", opened, view=1.4)})
surveyor_space.BUILD.update({f"scruise{k}": (lambda v, n, k=k: build_cruise(v, n, f"s{k}", "saturn")) for k in (1, 2, 3, 4)})


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = rs.deploy_sidecar(clip, v) if which == "deploy" else rs.drawn(clip, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
