"""Builds the movie pack: the replay's clips as one release asset beside the client (ideas/movie-pack.md).

    python assets-raw/replay/make_movie_pack.py [--bump] [--publish]

The clips are the game's sidecars (assets/ui/replay/<clip>-<variant>.json, every one but no-signal's) and their videos,
the clean look's renders (X:\\Video\\LaunchWindow\\replay-3d\\clean, the master copy). It checks that every sidecar has
its video and that each video is as long as its sidecar says, lists the renders no sidecar names (left out), then
writes X:\\Video\\LaunchWindow\\movie-pack\\LaunchWindow-Movies-<n>.zip: the videos and a movie-pack.json with the
version, stored (WebM doesn't compress). The version is assets/movie-pack.txt's, the one the client is built for;
--bump raises it first (a pack that changed needs a new number, and a client release that names it, or update.cmd
never fetches it). --publish uploads it as the GitHub release movies-<n> (asset LaunchWindow-Movies.zip), never
marked latest, so releases/latest stays the client's. Ask the user before publishing.
"""
import argparse
import concurrent.futures
import json
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SIDECARS = REPO / "assets" / "ui" / "replay"
VERSION = REPO / "assets" / "movie-pack.txt"
RENDERS = Path(r"X:\Video\LaunchWindow\replay-3d\clean")
OUT = Path(r"X:\Video\LaunchWindow\movie-pack")
ASSET = "LaunchWindow-Movies.zip"
FPS = 30


def length(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0",
                          "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(video)],
                         capture_output=True, text=True, check=True).stdout.strip()
    return (int(out) - 1) / FPS                   # (frames 0..n: publish_clip.py's length)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bump", action="store_true", help="raise the version first")
    ap.add_argument("--publish", action="store_true", help="upload it as the GitHub release movies-<n>")
    args = ap.parse_args()

    names = sorted(p.stem for p in SIDECARS.glob("*.json") if not p.stem.startswith("no-signal"))
    missing = [n for n in names if not (RENDERS / f"{n}.webm").exists()]
    if missing:
        sys.exit(f"{len(missing)} sidecars without a render, e.g. {missing[:5]}")
    extra = sorted(p.stem for p in RENDERS.glob("*.webm") if p.stem not in set(names))
    if extra:
        print(f"{len(extra)} renders no sidecar names, left out: {', '.join(extra)}")

    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        lengths = dict(zip(names, pool.map(lambda n: length(RENDERS / f"{n}.webm"), names)))
    wrong = []
    for n in names:
        want = json.loads((SIDECARS / f"{n}.json").read_text(encoding="utf-8"))["duration"]
        if abs(lengths[n] - want) > 1.5 / FPS:
            wrong.append(f"{n} ({lengths[n]:.3f} s, the sidecar says {want})")
    if wrong:
        sys.exit(f"{len(wrong)} videos of the wrong length: " + "; ".join(wrong[:10]))

    version = int(VERSION.read_text(encoding="utf-8").split()[0])
    if args.bump:
        version += 1
        VERSION.write_text(f"{version}\n", encoding="utf-8", newline="\n")
        print(f"version {version} (assets/movie-pack.txt: commit it with the client release that ships it)")
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"LaunchWindow-Movies-{version}.zip"
    part = out.with_suffix(".part")
    size = 0
    with zipfile.ZipFile(part, "w", zipfile.ZIP_STORED) as z:
        z.writestr("movie-pack.json", json.dumps({"version": version, "clips": len(names)}, indent=1) + "\n")
        for n in names:
            video = RENDERS / f"{n}.webm"
            z.write(video, f"{n}.webm")
            size += video.stat().st_size
    part.replace(out)
    print(f"{out}: version {version}, {len(names)} clips, {out.stat().st_size / 2**30:.2f} GiB")
    if out.stat().st_size >= 2 * 2**30 - 2**25:
        sys.exit("too big for one GitHub release asset (2 GiB): split the pack (ideas/movie-pack.md)")

    if args.publish:
        tag = f"movies-{version}"
        upload = out.with_name(ASSET)
        upload.unlink(missing_ok=True)
        try:
            upload.hardlink_to(out)
        except OSError:                                 # (a share without hard links: a copy)
            import shutil
            shutil.copyfile(out, upload)
        subprocess.run(["gh", "release", "create", tag, f"{upload}#{ASSET}", "--latest=false",
                        "--title", f"Replay movies {version}",
                        "--notes", f"The replay's movie pack, version {version}. update.cmd installs it; "
                                   f"don't download it by hand."], cwd=REPO, check=True)
        upload.unlink()
        print(f"published {tag}")


if __name__ == "__main__":
    main()
