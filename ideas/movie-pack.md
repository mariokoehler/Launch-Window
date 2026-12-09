# The movie packs: replay clips outside the repo

**Status: plan, not built** (user, 2026-12-09). To be built before the 3D replay clips go into the game.
Linked from `design.md` §5, M6.

## The idea

The replay clips' videos leave the repo. Their master copy is the renders on X:, which is on the NAS and backed up. Players get them
as release assets, separate from the client: a full install is the client zip plus the movie packs. The repo stops
growing with every re-render, and a client update stays small because the videos rarely change between versions.

## Decisions (user, 2026-12-09)

1. **No history rewrite.** The clips already in git stay in its history; they only stop being added. The repo's
   history was 2.66 GiB on 2026-12-09, most of it the 2D clips. A `git filter-repo` would change every hash, drop
   the commits' GPG signatures and orphan the `v*` tags, so it is not worth it for now.
2. **Two packs, NASA and Soviet.** The whole 3D set was 1.4 GB (4,369 files) on 2026-12-09, so each side stays well
   under GitHub's 2 GiB per-file limit, and a re-rendered program only updates its own side's pack.
3. **`update.cmd` installs them, and the game needs them.** The updater fetches a pack when it is missing or out of
   date. A client that finds a pack missing or of the wrong version refuses to start and says to run `update.cmd`.

## How it would work (proposed, unconfirmed)

- **Releases.** Each pack is its own GitHub Release with its own tag (e.g. `movies-nasa-3`, `movies-soviet-3`),
  independent of the game's `vX.Y.Z`. Movie releases are published with `--latest=false`, so
  `releases/latest/download/LaunchWindow-Client.zip` (what `update.cmd` downloads) keeps pointing at the client.
  Check this against the live release branch's pre-release tags (`ideas/live-release-branch.md`).
- **What's in a pack.** Only the `.webm` files, plus a `movie-pack.json` with its side and version. The sidecars
  (`<clip>-<variant>.json`) stay in the repo and in the client, so `ReplayClipsTest`, the sound cues and
  `check_cues.py` keep working there. The audio (`assets/audio/replay/`, 75 MB) stays in the client too.
- **Which pack a clip goes in.** The side whose craft it shows. The sides share no rockets or payloads, so every
  clip belongs to one (user, 2026-12-09). The pack script works the side out from the programs that reach each clip;
  `replay-clips.json` has fallback rules with no program named, so the script checks those by where they are
  actually reached and fails on a clip it can't place, rather than guessing.
- **Versions.** The client carries the pack versions it was built against, in a small text file next to the jar
  that `update.cmd` can read (e.g. `app/movie-packs.txt`: `nasa=3`, `soviet=3`). The installed pack's
  `movie-pack.json` says what is there. The client compares them at startup, and so does `update.cmd`.
- **The install.** Packs unpack to `<install>/movies/nasa/` and `<install>/movies/soviet/`. `update.cmd` replaces
  only what it owns at the top level, so it must leave `movies/` alone when it swaps the client, then fetch each pack
  whose version differs from the client's file (download and unpack to a stage first, swap only when complete,
  as it does for the client).
- **The client.** `ReplayClips` (`ui/replay/` on the classpath today; the jar carries the clips) reads the videos
  from the install's `movies/` folder instead. The startup check refuses to start, with a plain message naming
  `update.cmd`, when a pack is missing or its version doesn't match.
- **Development.** The dev client, the replayer and `ScreenSnapshot` read the videos from a configurable folder
  (a system property or setting pointing at X: or a local copy). The replayer already reads the 3D renders from X:.
  The startup check is skipped there.
- **The repo.** `.gitignore` the `.webm` files under `assets/ui/replay/`, and remove the 2D videos from `master`: the 3D
  clips replace them outright, and the 2D clips never ship as a pack (user, 2026-12-09). CI keeps building the lean client zip and never needs the videos.
- **Building a pack.** A script (e.g. `assets-raw/replay/make_movie_packs.py`) builds each side's zip from the renders on
  X: (`replay-3d/clean/`), checks that every sidecar in the repo has its video and nothing is extra, bumps the version in the
  client's file, and uploads with `gh release create movies-<side>-<n> --latest=false`. A new pack version needs a
  client release that names it, or `update.cmd` never fetches it.
