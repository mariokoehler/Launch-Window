"""Render and publish several clips on the render farm (Flamenco; the 3D README), every variant; then refresh the index.

    python assets-raw/3d/scripts/farm_batch.py <clip>:<script> [<clip>:<script> ...] [--variants success,glitch,failure]
                                               [--keep]

batch.py's twin for the farm. Each variant's scene is built here and saved instead of rendered (launch_clip.farm_save:
a file per shot, everything packed), each shot goes to the Manager as a job of its own (Simple Blender Render, the shot
one task: rendered in one run, as a fresh start blurs less, the README's Findings), and a variant is published here
(publish_clip.py) once all its shots are done and every frame is there. The frames land where render_parallel.py puts
them; the sidecars, the DRAFT mark and publishing are as with batch.py. The job skips frames already there (Flamenco sets
use_overwrite off), so a variant's frames folder is emptied before it is sent.

The batch can be killed (Claude Code's memory reaper); the farm renders on. Its state lives beside the saved files in
`farm\\<run>\\state.json` (the run named after the arguments): run the same command again and it takes up the jobs
already submitted, publishes what is done, and goes on; after a run that ended with failures, it renders just those
again. A run with none puts its state aside (`state-<time>.json`), so the same command later renders everything anew.
A shot handed to more than one worker counts as failed unless the last rendered all of it (provenance()). `--keep` keeps the saved files after publishing
(to compare each worker's frames with this PC's: farm_check.py); otherwise they go once their variant is published.

A file PAUSE beside the renders holds the batch before it builds and submits its next variant, as with batch.py; jobs
already submitted render on (pause them in the Manager's web page, http://localhost:8080/).
"""
import argparse
import ctypes
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
OUT = Path(r"X:\Video\LaunchWindow\replay-3d")
FARM = OUT / "farm"
FRAMES = OUT / "frames"
PAUSE = OUT / "PAUSE"
MANAGER = os.environ.get("LW_FLAMENCO", "http://localhost:8080")
FPS = 30
DONE, BAD = "completed", ("failed", "canceled", "construction-failed")


def api(path, body=None):
    req = urllib.request.Request(MANAGER + path, data=None if body is None else json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="GET" if body is None else "POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8") or "null")


def sidecar(name):
    """As render_parallel.py: the 3D clip's own timing, else the game's."""
    own = HERE.parent / "clips" / f"{name}.json"
    return own if own.exists() else REPO / "assets" / "ui" / "replay" / f"{name}.json"


def run(args, **kw):
    return subprocess.run([sys.executable] + args, cwd=REPO, **kw).returncode


def wait_while_paused():
    if not PAUSE.exists():
        return
    print(f"paused: delete {PAUSE} to go on", flush=True)
    while PAUSE.exists():
        time.sleep(30)
    print("resumed", flush=True)


BUILD_FREE_GB = 12.0   # a build loads its whole scene here, beside this PC's worker rendering another: it waits for room


def free_gb():
    """This PC's free memory (GB)."""
    class Status(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + \
                   [(f, ctypes.c_ulonglong) for f in ("total", "avail", "page_total", "page_avail", "virt_total",
                                                       "virt_avail", "ext_avail")]
    st = Status()
    st.length = ctypes.sizeof(Status)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st))
    return st.avail / 2 ** 30


def wait_for_memory(state, keep):
    """Holds the next build until BUILD_FREE_GB are free, publishing what's done meanwhile (2026-12-03: builds beside
    this PC's worker and other work here ran memory out, and Claude Code's reaper stopped the batch)."""
    if free_gb() >= BUILD_FREE_GB:
        return
    print(f"waiting for {BUILD_FREE_GB:.0f} GB free to build ({free_gb():.1f} GB now)", flush=True)
    while free_gb() < BUILD_FREE_GB:
        settle(state, keep)
        time.sleep(20)
    print(f"building again ({free_gb():.1f} GB free)", flush=True)


def wait_for_out():
    """As batch.py: the shared drive (the NAS) may be away."""
    if OUT.exists():
        return
    print(f"waiting for {OUT} (the NAS)", flush=True)
    while not OUT.exists():
        time.sleep(60)
    print(f"{OUT} is back", flush=True)


class State:
    def __init__(self, folder):
        self.path = folder / "state.json"
        self.data = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}

    def __getitem__(self, key):
        return self.data.setdefault(key, {})

    def save(self):
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, indent=1) + "\n", encoding="utf-8")
        for attempt in range(20):                        # (Windows refuses the swap while something else has the file
            try:                                         # open a moment: it stopped a batch once, 2026-12-03)
                tmp.replace(self.path)
                return
            except PermissionError:
                if attempt == 19:
                    raise
                time.sleep(0.5)


def build(clip, v, script, folder):
    """Saves the variant's shots; returns them as (blend, meta) after checking they cover every frame."""
    last = int(round(json.loads(sidecar(f"{clip}-{v}").read_text(encoding="utf-8"))["duration"] * FPS))
    shots = folder / f"{clip}-{v}"
    shots.mkdir(parents=True, exist_ok=True)
    for old in shots.glob("*"):
        old.unlink()
    frames = FRAMES / f"{clip}-{v}"
    for old in frames.glob("*.png"):                     # (a longer earlier render's frames would be published too)
        old.unlink()
    log = folder / f"{clip}-{v}-build.log"
    with open(log, "w") as fh:
        code = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", str(HERE / script), "--", v, "0", str(last)],
                              env=dict(os.environ, LW_FARM_SAVE=str(shots)), stdout=fh, stderr=subprocess.STDOUT).returncode
    metas = sorted((json.loads(p.read_text(encoding="utf-8")) for p in shots.glob("*.json")), key=lambda m: m["first"])
    if code or not metas:
        raise RuntimeError(f"build failed (exit {code}); see {log}")
    at = 0
    for m in metas:
        if m["first"] != at or Path(m["frames"]).name != f"{clip}-{v}":
            raise RuntimeError(f"shots don't make the clip: {[(m['first'], m['last'], m['frames']) for m in metas]}")
        at = m["last"] + 1
    if at != last + 1:
        raise RuntimeError(f"the shots end at frame {at - 1}, the clip at {last}")
    return [(shots / f"{clip}-{v}-{m['first']:04d}.blend", m) for m in metas], last


def submit(blend, m, run_id):
    frames = Path(m["frames"])
    job = api("/api/v3/jobs", {
        "name": f"LW {frames.name} {m['first']:04d}", "type": "simple-blender-render", "priority": 50,
        "submitter_platform": "windows",
        "settings": {"frames": f"{m['first']}-{m['last']}", "chunk_size": m["last"] - m["first"] + 1,
                     "blendfile": str(blend), "render_output_root": str(frames), "add_path_components": 0,
                     "render_output_path": str(frames / "####"), "format": "PNG", "image_file_extension": ".png",
                     "scene": m["scene"]},               # (no fps: with one, the job adds a video of the frames)
        "metadata": {"lw.clip": m["clip"], "lw.variant": m["variant"], "lw.first": str(m["first"]), "lw.run": run_id}})
    return job["id"]


def provenance(job_id, first, last):
    """The worker that rendered a job's task (frames first to last), the GPU its log names (launch_clip.FARM_INFO), the
    seconds it took (from the task's log: its last assignment to done, the file's load included), how often it was
    handed to a worker, and whether the last one rendered every frame itself. Handed on (a worker slept "immediately",
    went away, or failed it: a laptop's GPU lost its device on the user's models, 2026-12-03) after the first had saved
    frames, the shot wasn't rendered in one run: the job skips the frames already there, so the next worker starts fresh
    mid-shot (a fresh start blurs less: the README's Findings), and a frame half-written when the first stopped stays.
    Handed on before any frame was written, the last worker rendered it all in one run, which is as good."""
    task = api(f"/api/v3/jobs/{job_id}/tasks")["tasks"][0]
    detail = api(f"/api/v3/tasks/{task['id']}")
    worker = (detail.get("worker") or {}).get("name", "?")
    gpu, secs, handed = "?", None, 1 + len(detail.get("failed_by_workers") or [])
    whole = handed == 1
    try:
        url = api(f"/api/v3/tasks/{task['id']}/log").get("url")
        with urllib.request.urlopen(MANAGER + url, timeout=60) as r:
            lines = r.read().decode("utf-8", "replace").splitlines()
        starts = [i for i, ln in enumerate(lines) if "Task assigned to worker" in ln] or [0]
        mine = lines[starts[-1]:]                        # (the last worker's run)
        gpu = next((ln.split("GPU", 1)[-1].strip() for ln in mine if "LW farm:" in ln), "?")
        stamps = [datetime.fromisoformat(ln.split(" ", 1)[0]) for ln in (mine[0], lines[-1])]
        secs = (stamps[1] - stamps[0]).total_seconds()
        handed = max(handed, len(starts))
        saved = [int(Path(ln.split("Saved:", 1)[1].strip().strip("'\"")).stem) for ln in mine if "Saved:" in ln]
        whole = handed == 1 or saved == list(range(first, last + 1))
    except Exception as e:                               # (the log is only a report; unread, a shot handed on fails)
        gpu = f"? ({e})"
    return worker, gpu, secs, handed, whole


def settle(state, keep):
    """Publishes every variant whose shots are all done; marks those with a failed shot. True when none is left."""
    pending = False
    for name, s in state.data.items():
        if s.get("result") or not s.get("shots"):
            continue
        statuses = []
        for shot in s["shots"]:
            if shot.get("status") not in (DONE,) + BAD:
                shot["status"] = api(f"/api/v3/jobs/{shot['job']}")["status"]
                if shot["status"] in (DONE,) + BAD:
                    shot["worker"], shot["gpu"], shot["seconds"], shot["handed"], shot["whole"] = \
                        provenance(shot["job"], shot["first"], shot["last"])
                    took = "" if shot["seconds"] is None else \
                        f", {shot['seconds']:.0f} s, {shot['seconds'] / (shot['last'] - shot['first'] + 1):.2f} s a frame"
                    print(f"{name} frames {shot['first']}-{shot['last']}: {shot['status']} on {shot['worker']} "
                          f"(GPU {shot['gpu']}{took})", flush=True)
            statuses.append(shot["status"])
        split = [sh for sh in s["shots"] if sh.get("handed", 1) > 1 and not sh.get("whole")]
        if any(st in BAD for st in statuses):
            s["result"] = "failed"
            print(f"FAILED {name}: a shot's job {', '.join(sh['job'] for sh in s['shots'] if sh['status'] in BAD)}",
                  flush=True)
        elif split and all(st == DONE for st in statuses):
            s["result"] = "failed"                       # (not in one run: a rerun renders it again; provenance())
            print(f"FAILED {name}: frames {split[0]['first']}-{split[0]['last']} went to {split[0]['handed']} workers, "
                  f"not one run", flush=True)
        elif all(st == DONE for st in statuses):
            got = len(list((FRAMES / name).glob("*.png")))
            if got != s["last"] + 1:
                s["result"] = "failed"
                print(f"FAILED {name}: {got} frames, the clip has {s['last'] + 1}", flush=True)
            elif run([str(HERE / "publish_clip.py"), name]):
                s["result"] = "failed"
                print(f"FAILED {name}: publishing", flush=True)
            else:
                s["result"] = "published"
                if not keep:
                    for shot in s["shots"]:
                        Path(shot["blend"]).unlink(missing_ok=True)
        else:
            pending = True
        state.save()
    return not pending


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jobs", nargs="+")
    ap.add_argument("--variants", default="success,glitch,failure")
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    if run([str(HERE / "check_cues.py")]):
        sys.exit("cue check failed")
    api("/api/v3/version")                               # (the Manager must answer before anything is built)
    run_id = hashlib.sha1(" ".join(a.jobs + [a.variants]).encode("utf-8")).hexdigest()[:10]
    folder = FARM / run_id
    folder.mkdir(parents=True, exist_ok=True)
    state = State(folder)
    print(f"farm run {run_id}: {folder}", flush=True)
    for job in a.jobs:
        clip, script = job.split(":")
        for v in a.variants.split(","):
            s = state[f"{clip}-{v}"]
            if s.get("result") == "failed":              # (a rerun tries the failures again)
                s.clear()
            if s.get("shots") or s.get("result"):
                continue                                 # (submitted by an earlier run of this batch)
            wait_for_out()
            wait_while_paused()
            wait_for_memory(state, a.keep)
            try:
                shots, last = build(clip, v, script, folder)
                s["last"] = last
                s["shots"] = [dict(blend=str(b), first=m["first"], last=m["last"], job=submit(b, m, run_id)) for b, m in shots]
                print(f"{clip}-{v}: {len(shots)} shot(s) submitted", flush=True)
            except Exception as e:
                s["result"] = "failed"
                print(f"FAILED {clip}-{v}: {e}", flush=True)
            state.save()
            settle(state, a.keep)
    while not settle(state, a.keep):
        time.sleep(20)
    run([str(HERE.parent / "shots" / "make_index.py")])
    failed = [n for n, s in state.data.items() if s.get("result") != "published"]
    print("failed:", ", ".join(failed) if failed else "none", flush=True)
    if not failed:                                       # (done: the same command renders everything again)
        state.path.replace(state.path.with_name(f"state-{datetime.now():%Y%m%d-%H%M%S}.json"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
