# The movie pack: replay clips outside the repo

**Status: in use.** Pack 1 was published on 2026-12-14 with client v0.2.0, pack 2 on 2027-01-02 (the N1 and UR-700 clips; the
next client release names it). Publishing needs the user's go-ahead (the user's plan of 2026-12-09, decided again 2026-12-14).
Linked from `design.md` §5, M6.

## The idea

The replay clips' videos left the repo. Their master copy is the 3D renders on X: (`replay-3d/clean/`), which is on the
NAS and backed up. Players get them as a release asset of their own: a full install is the client zip plus the movie
pack. The repo stops growing with every re-render, and a client update stays small because the videos rarely change.

## Decisions (user)

1. **No history rewrite** (2026-12-09). The 2D clips stay in git's history; they only left `master`. The history was
   2.66 GiB on 2026-12-09. A `git filter-repo` would change every hash, drop the commits' GPG signatures and orphan the
   `v*` tags, so it is not worth it.
2. **One pack, not NASA and Soviet** (2026-12-14). Measured: the whole 3D set is 1.31 GiB (2,190 clips; about 0.55
   Soviet, 0.75 NASA). Splitting would save a player about half a GiB once, and `update.cmd` can't know which agency
   they'll play; one pack is far simpler. Past about 1.8 GiB it would reach GitHub's 2 GiB per-asset limit: then split it
   by side (`make_movie_pack.py` stops there).
3. **`update.cmd` installs it, and the game needs it.** The client starts only with exactly the pack version it was
   built for (2026-12-14: exact, not "or newer"); otherwise it says to run `update.cmd`.
4. **A new player** unzips the client and runs `update.cmd` once, which fetches the pack (2026-12-14).
5. **The 3D set is the game's only set** (2026-12-14): the 3D look's own rules joined `replay-clips.json`, its sidecars
   replaced the game's, and the 2D videos and sidecars left `master`.
6. **The live release branch** (`ideas/live-release-branch.md`): a new pack version ships with a client release, so
   from the first live game it comes from the release branch.

## How it works

- **Releases.** The pack is the GitHub Release `movies-<n>` (asset `LaunchWindow-Movies.zip`), never marked latest, so
  `releases/latest/download/LaunchWindow-Client.zip` (what `update.cmd` downloads) stays the client. Its tag doesn't
  match `v*`, so no workflow runs.
- **What's in it.** The `.webm` of every sidecar in `assets/ui/replay/` (all but no-signal's) and a `movie-pack.json`
  (`version`, `clips`), stored, not deflated. The sidecars (length, reveal, sound cues), the rules and the audio stay in
  the repo and the client, so `ReplayClipsTest` checks them there.
- **The version.** `assets/movie-pack.txt` (the number alone). The jar carries it (`MoviePack.expectedVersion`), and the
  release build copies it beside the jar (`app/movie-pack.txt`, `lwjgl3/pom.xml`) for `update.cmd`.
- **The install.** The pack unpacks to `<install>/movies/`. `update.cmd` swaps only what it owns, so `movies/` survives a
  client update; after the swap it reads the new client's `app/movie-pack.txt` and the installed `movies/movie-pack.json`
  and, if they differ, downloads `releases/download/movies-<n>/LaunchWindow-Movies.zip` with `curl.exe`, unpacks it with
  `tar.exe` (both in Windows 10 and 11) into `movies.new` beside it and swaps it in. `LW_UPDATE_BASE` points both
  downloads at another server (testing). A player's old `update.cmd` installs the new client and starts it; the client
  then asks for `update.cmd` once more, which is the new one and fetches the pack.
- **The client.** `MoviePack` finds the folder: the system property `launchwindow.movies`; else the environment variable `LW_MOVIES` (an installed
  game's folder or its `movies/`, for the dev client away from X:, user 2026-12-15); else `movies/` beside the exe
  in the installed client (jpackage's `jpackage.app-path`); else the renders on X: (the dev client, the replayer,
  `ScreenSnapshot`). `ReplayClips.useMovies` plays the videos from there; no-signal stays in the jar. Only the installed
  client checks the version, showing `MissingMoviesScreen` instead of Connect when it's wrong.
- **The repo.** `.gitignore` keeps `assets/ui/replay/*.webm` out but no-signal's. The 3D pipeline writes its sidecars
  to `assets/ui/replay/` directly (they were in `assets-raw/3d/clips/`); a new clip's rule goes in `replay-clips.json`.
  The scripts that build a 3D sidecar from a drawn clip's timing read the 2D sidecars kept in
  `assets-raw/replay/drawn-sidecars/` (only the videos left).
- **Building it.** `python assets-raw/replay/make_movie_pack.py [--bump] [--publish]` checks that every sidecar has its
  render of the right length, lists the renders no sidecar names, writes
  `X:\Video\LaunchWindow\movie-pack\LaunchWindow-Movies-<n>.zip`, and with `--publish` creates the release. After a
  re-render: `--bump`, commit `assets/movie-pack.txt`, then (with the user's go-ahead) `--publish` the pack first and
  only then tag the client release that names it: a client naming a pack not yet published makes `update.cmd` fail
  and the game refuse to start.
- **Sound and the fork.** The 3D clips' variants part 0.5 s before the first reveal and the picture shows it, so
  `ReplayClipsTest` wants the variants to sound alike only until then (the 2D clips: until the reveal). The orbit
  clips whose failure is a shot of its own from the start are exempt.
