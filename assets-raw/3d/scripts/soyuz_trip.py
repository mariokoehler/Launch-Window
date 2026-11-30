"""The Soyuz family's flights to the Moon (#142-154; shots/soyuz.md, shots/lk.md), through lunar_trip.py's builders (the same
drawn timings), the craft by `LW_SOYUZ`:
- `l1`: the 7K-L1's lunar approach (`soyuz-l1-lunar-approach`; Ranger's);
- `lok`: the 7K-LOK's coasts, flyby, approach, lunar orbit and its burns (`soyuz-lok-tlc` and on) *(its own engine burns into
  and out of lunar orbit: the Blok D's part in the braking not drawn)*;
- `lk700`: the LK-700's the same (`lk-700-tlc` and on), its landing stage's engine the one that burns.

    blender -b --python assets-raw/3d/scripts/st_<kind>_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/soyuz_trip.py -- --sidecars      (for the LW_SOYUZ given)
"""
import json
import os
import sys
from pathlib import Path

KIND = os.environ.setdefault("LW_SOYUZ", "lok")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import launch_clip  # noqa: E402
import lunar_gemini as lg  # noqa: E402
import lunar_trip as lt  # noqa: E402
import ranger_space as rs  # noqa: E402
import zond5_flight as zf  # noqa: E402

FPS = 30
PREFIX = {"l1": "soyuz-l1", "lok": "soyuz-lok", "lk700": "lk-700", "lok-n1": "soyuz-lok"}[KIND]   # "lok-n1": the LOK and the LK
                                                                                                   # docked, as on the N1
ASC = KIND == "lk700" and os.environ.get("LW_SOYUZ_ASC") == "1"   # the LK-700 home from the Moon: its landing stage left there


def craft_root(col):
    if KIND == "lok-n1":                                  # (lk_crew.py's pair: the LK upright, the LOK on its plate)
        import lk_crew
        return lk_crew.pair(col)
    if KIND == "lk700":
        import lk700
        root = lk700.build(col, name="lk7")
        if ASC:
            for o in [bpy.data.objects["lk7-landing"]] + list(bpy.data.objects["lk7-landing"].children_recursive):
                o.hide_render = True
        return root
    import soyuz
    return soyuz.build(col, KIND)[0]


lt.ALONE = KIND
lt.craft_root = craft_root
rs.SHIP = craft_root
rs.VIEW = 1.8
lg.ENGINES[KIND] = (["lk7-return-engine"] if ASC else ["lk7-engine"]) if KIND == "lk700" else ["soyuz-engine"]
lg.LENGTH[KIND] = 15.0 if KIND in ("lk700", "lok-n1") else 9.0
if KIND in ("lk700", "lok-n1"):                            # (the coasts' camera drawn back for the longer craft)
    zf.CO_CAM, zf.CO_AIM = zf.CO_CAM * 2.0, zf.CO_AIM * 2.0
    zf.FB_CAM = zf.FB_CAM * 2.0                          # (the flyby's camera too: only its distance, its aim at the limb kept)

WHICH = {"l1": ["approach"], "lok": ["tlc", "approach", "flyby", "tec", "loi", "orbit", "tei"],
         "lk700": ["tlc", "approach", "flyby", "tec", "loi", "orbit", "tei"], "lok-n1": ["tlc", "loi", "orbit"]}[KIND]
if ASC:
    WHICH = ["tei", "tec"]
CLIPS = {"tlc": f"{PREFIX}-tlc", "approach": f"{PREFIX}-lunar-approach", "flyby": f"{PREFIX}-lunar-flyby", "tec": f"{PREFIX}-tec",
         "loi": f"{PREFIX}-loi", "orbit": f"{PREFIX}-lunar-orbit", "tei": f"{PREFIX}-tei"}
if ASC:
    CLIPS = {w: c + "-asc" for w, c in CLIPS.items()}
if KIND == "lok-n1":
    CLIPS = {w: c + "-n1" for w, c in CLIPS.items()}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which in WHICH:
        clip = CLIPS[which]
        for v in ("success", "glitch", "failure"):
            d = lt.SIDECAR[which](v) if which in lt.SIDECAR else rs.drawn(clip, v)
            (rs.CLIPS / f"{clip}-{v}.json").write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", clip, v)


def main(which):
    clip = CLIPS[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round((lt.DURATION[which][variant] if which in lt.DURATION else rs.D(clip)[variant]) * FPS))
    sc.frame_start, sc.frame_end = 0, n
    lt.BUILD[which](variant, n)
    if KIND == "lok-n1" and which == "loi":               # (the pair's LOK rides upside down at its far end: unturned, its
        import math                                       #  engine already leads, braking)
        from mathutils import Matrix
        rs.keyed(bpy.data.objects["pair"], 0, Matrix.Rotation(math.radians(90), 4, "Y"))
    sc.frame_start, sc.frame_end = 0, n
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
