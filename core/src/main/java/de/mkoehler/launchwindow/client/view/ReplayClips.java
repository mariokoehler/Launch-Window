package de.mkoehler.launchwindow.client.view;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;
import de.mkoehler.launchwindow.rules.MissionStepOutcome;

import java.io.IOException;
import java.io.InputStream;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.function.Function;

/**
 * Which clip the replay's monitor plays for a step ({@code ui-spec.md} &sect;4.7.3). A step id loses
 * its number ({@code 03-launch} is {@code launch}) and any vehicle in front ({@code atv-launch}: the
 * vehicles are listed in {@code assets/content/replay-clips.json}), then the first rule there whose
 * step is the rest, or the rest less a craft's letter ({@code reentry-a}), names the clip; a rule
 * with an {@code after} also needs the step before to be that one, the same way ({@code landing} after
 * {@code powered-descent} is on the Moon, after {@code descent} on a runway), and one with an
 * {@code earlier} needs that step anywhere before it in the season ({@code lander-descent} at Mars), so
 * either goes before a rule for the same step without one. A rule with {@code programs} only matches a
 * step of a configuration in one of them, the craft's own way (a Soyuz-type craft's orbital module), and
 * one with a {@code later} needs that step anywhere after it in the season's plan (which the player sees, so
 * it spoils nothing), and one with a {@code vehicle} only a step behind that vehicle; each goes first the same
 * way. A rule with {@code seasons} ({@code [first, last]}, counted from 1) only matches in those seasons of the
 * mission, and only when the season is known (a long cruise's later seasons nearer its planet); it goes first
 * the same way. Nothing else borrows a clip: {@code lunar-ascent} isn't {@code ascent}. The step's outcome picks the
 * variant, and each variant's sidecar ({@code assets/ui/replay/<clip>-<variant>.json}) gives its length
 * and the second its result may show; the videos are the movie pack's ({@link MoviePack}, {@link #useMovies}).
 * A step with no clip, or a variant missing, gets the no-signal
 * clip.
 *
 * @author Mario Koehler
 */
public final class ReplayClips {

    /** The rules' file, under {@code assets/content/}, outside the content pack like the stories. */
    public static final String FILE = "replay-clips.json";
    /** Where the clips and their sidecars are, under {@code assets/}. */
    public static final String FOLDER = "ui/replay/";
    /** The no-signal clip's name. */
    public static final String NO_SIGNAL = "no-signal";
    /** How long a step with no clip waits before its result shows, in seconds (unconfirmed). */
    public static final float NO_SIGNAL_REVEAL = 1.5f;
    /** How long a step with no clip lasts while playing, in seconds (unconfirmed). */
    public static final float NO_SIGNAL_LENGTH = 3f;

    private static final ObjectMapper JSON = new ObjectMapper()
        .configure(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, false);
    private static ReplayClips standard;
    private static volatile Path movies;

    /**
     * One rule: the steps it matches and the clip they play.
     *
     * @param step  the step, without its number
     * @param clip  the clip's name
     * @param after   the step before it, or {@code null} for any
     * @param earlier a step anywhere before it in the season, or {@code null} for any ({@code lander-descent}
     *                after {@code mars-approach} is at Mars: the step before is {@code lander-entry} at
     *                Venus too)
     * @param programs the programs whose configurations it matches, or {@code null} for any
     * @param later   a step anywhere after it in the season's plan, or {@code null} for any (the LK-700's hop
     *                shows its orbital module only when a jettison is coming that drops it)
     * @param vehicle the vehicle in front of the step's id ({@code atv} for {@code atv-launch}: a Gemini docking
     *                flight's Agena launches as itself), or {@code null} for any, with a vehicle or without
     * @param seasons the mission's seasons it plays in, {@code [first, last]} counted from 1, or {@code null} for
     *                any (Pioneer 11's cruise to Saturn, Saturn nearer season by season)
     */
    public record Rule(String step, String clip, String after, String earlier, List<String> programs, String later,
                       String vehicle, List<Integer> seasons) {

        /**
         * Returns whether the rule plays in a season of the mission.
         *
         * @param season the season, counted from 0, or -1 if unknown
         * @return true with no seasons, or the season known and among them
         */
        public boolean inSeason(int season) {
            return seasons == null || season >= 0 && seasons.size() == 2 && season + 1 >= seasons.get(0)
                && season + 1 <= seasons.get(1);
        }
    }

    /**
     * The rules' file.
     *
     * @param rules    the rules, first match wins
     * @param vehicles the prefixes that name a vehicle ({@code gemini-a}, {@code atv}): a step behind
     *                 one plays the step's clip
     */
    public record Rules(List<Rule> rules, List<String> vehicles) {
    }

    /**
     * A sound the clip plays at a moment ({@code ui-spec.md} &sect;4.7.3, "Sound"): sound isn't baked
     * into the video, so the replay's music and room tone run on across steps.
     *
     * @param at     the second it starts, into the clip
     * @param sound  the sound's id in {@link ReplaySounds}
     * @param volume its volume, 0 to 1, or {@code null} for the sound's own
     * @param loop   whether it loops until {@code until} (or the clip's end)
     * @param until  the second a loop stops, or {@code null} for the clip's end
     * @param fade   how long a loop fades out, in seconds, or {@code null} for none
     * @param carry  whether a loop of the same sound still running from the clip before goes on
     *               instead of starting again (a cue at 0 only)
     */
    public record Cue(double at, String sound, Double volume, Boolean loop, Double until, Double fade,
                      Boolean carry) {

        /**
         * Returns whether it loops.
         *
         * @return whether it does
         */
        public boolean loops() {
            return Boolean.TRUE.equals(loop);
        }

        /**
         * Returns whether it carries a running loop on.
         *
         * @return whether it does
         */
        public boolean carries() {
            return Boolean.TRUE.equals(carry);
        }
    }

    /**
     * A clip's sidecar.
     *
     * @param duration its length in seconds
     * @param revealAt the second from which its variant can't turn into another, or {@code null}
     * @param loop     whether it loops
     * @param cues     the sounds it plays, or {@code null} for none
     */
    public record Sidecar(double duration, Double revealAt, Boolean loop, List<Cue> cues) {
    }

    /**
     * What the monitor plays for a step.
     *
     * @param video    the clip, under {@code assets/}
     * @param still    a picture for when no video can play, or {@code null}
     * @param duration how long the step lasts while playing, in seconds
     * @param revealAt when its result shows, in seconds
     * @param loop     whether the clip loops
     * @param signal   whether it's the step's own clip ({@code false}: no signal)
     * @param cues     the sounds it plays, in order of their start
     */
    public record Clip(String video, String still, float duration, float revealAt, boolean loop, boolean signal,
                       List<Cue> cues) {
    }

    private final List<Rule> rules;
    private final List<String> vehicles;
    private final Function<String, Optional<Sidecar>> sidecars;
    private final Map<String, Optional<Sidecar>> cache = new HashMap<>();
    private final Function<String, String> videos;

    private ReplayClips(Rules file, Function<String, Optional<Sidecar>> sidecars) {
        this(file, sidecars, ReplayClips::video);
    }

    /**
     * Plays the clips' videos from a folder (the movie pack's, {@link MoviePack#folder()}) from now on; the
     * no-signal clip stays on the classpath. Until it's set (tests), a video is named under {@value #FOLDER}.
     *
     * @param folder the folder, or {@code null} for the classpath
     */
    public static void useMovies(Path folder) {
        movies = folder;
    }

    /** A clip's video: in the movie folder (an absolute path) when there is one, else under {@value #FOLDER}. */
    private static String video(String name) {
        Path folder = movies;
        return folder == null ? FOLDER + name + ".webm"
            : folder.resolve(name + ".webm").toAbsolutePath().toString();
    }

    private ReplayClips(Rules file, Function<String, Optional<Sidecar>> sidecars, Function<String, String> videos) {
        this.rules = file.rules() == null ? List.of() : List.copyOf(file.rules());
        this.vehicles = file.vehicles() == null ? List.of() : List.copyOf(file.vehicles());
        this.sidecars = sidecars;
        this.videos = videos;
    }

    /**
     * The game's clips, read from the classpath once; with no rules file, every step gets the
     * no-signal clip.
     *
     * @return the clips
     */
    public static synchronized ReplayClips standard() {
        if (standard == null) {
            ClassLoader loader = ReplayClips.class.getClassLoader();
            Rules file = new Rules(List.of(), List.of());
            try (InputStream in = loader.getResourceAsStream("content/" + FILE)) {
                if (in != null) {
                    file = JSON.readValue(in, Rules.class);
                }
            } catch (IOException e) {
                throw new UncheckedIOException(e);
            }
            standard = new ReplayClips(file, name -> {
                try (InputStream in = loader.getResourceAsStream(FOLDER + name + ".json")) {
                    return in == null ? Optional.empty() : Optional.of(JSON.readValue(in, Sidecar.class));
                } catch (IOException e) {
                    return Optional.empty();
                }
            });
        }
        return standard;
    }

    /**
     * Replaces the clips {@link #standard()} returns: the dev tools' replayer reads them fresh from
     * the repository's folders before every replay, so a clip rendered a minute ago plays.
     *
     * @param clips the clips
     */
    public static synchronized void setStandard(ReplayClips clips) {
        standard = java.util.Objects.requireNonNull(clips, "clips must not be null");
    }

    /**
     * Reads the clips from the repository's folders (tests and tools).
     *
     * @param assets the {@code assets} folder
     * @return the clips
     */
    public static ReplayClips load(Path assets) {
        return load(assets, null);
    }

    /**
     * Reads the clips from the {@code assets} folder, with a clip and its sidecar taken instead from
     * {@code override} wherever both are there (named as in {@code ui/replay/}): the dev tools'
     * replayer plays clips not in the repository yet that way (the 3D experiment's,
     * {@code assets-raw/3d/README.md}). Such a clip's video is an absolute path. A {@code rules.json} in
     * the override (as {@value #FILE}, its vehicles ignored) puts its rules before the game's: a clip the
     * game doesn't name yet (one rocket's own launch where the game shares another's) plays there.
     *
     * @param assets   the {@code assets} folder
     * @param override a folder of clips that win, or {@code null} for none
     * @return the clips
     */
    public static ReplayClips load(Path assets, Path override) {
        if (override != null) {
            ReplayClips base = load(assets, null);
            List<Rule> rules = base.rules;
            Path extra = override.resolve("rules.json");
            if (Files.exists(extra)) {
                try {
                    rules = new java.util.ArrayList<>(JSON.readValue(Files.readString(extra), Rules.class).rules());
                } catch (IOException e) {
                    throw new UncheckedIOException(e);
                }
                rules.addAll(base.rules);
            }
            Function<String, Boolean> replaced = name -> Files.exists(override.resolve(name + ".webm"))
                && Files.exists(override.resolve(name + ".json"));
            return new ReplayClips(new Rules(rules, base.vehicles), name -> {
                if (!replaced.apply(name)) {
                    return base.sidecar(name);
                }
                try {
                    return Optional.of(JSON.readValue(Files.readString(override.resolve(name + ".json")), Sidecar.class));
                } catch (IOException e) {
                    throw new UncheckedIOException(e);
                }
            }, name -> replaced.apply(name) ? override.resolve(name + ".webm").toAbsolutePath().toString()
                : video(name));
        }
        try {
            Rules file = JSON.readValue(Files.readString(assets.resolve("content").resolve(FILE)), Rules.class);
            return new ReplayClips(file, name -> {
                Path sidecar = assets.resolve(FOLDER + name + ".json");
                try {
                    return Files.exists(sidecar) ? Optional.of(JSON.readValue(Files.readString(sidecar), Sidecar.class))
                        : Optional.empty();
                } catch (IOException e) {
                    throw new UncheckedIOException(e);
                }
            });
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    /**
     * Returns the rules, in order.
     *
     * @return the rules
     */
    public List<Rule> rules() {
        return rules;
    }

    /**
     * Returns the prefixes that name a vehicle.
     *
     * @return the vehicles
     */
    public List<String> vehicles() {
        return vehicles;
    }

    /**
     * Returns a step's kind: its id without the number ({@code 09-gemini-b-launch} is
     * {@code gemini-b-launch}).
     *
     * @param stepId the step's id
     * @return its kind
     */
    public static String kind(String stepId) {
        return stepId.replaceFirst("^\\d+-", "");
    }

    /**
     * Returns the clip a step plays, if a rule names one, whatever came before it.
     *
     * @param stepId the step's id
     * @return the clip's name
     */
    public Optional<String> clipName(String stepId) {
        return clipName(stepId, (String) null);
    }

    /**
     * Returns the clip a step plays, if a rule names one.
     *
     * @param stepId     the step's id
     * @param previousId the id of the step before it in the season, or {@code null} for the first
     * @return the clip's name
     */
    public Optional<String> clipName(String stepId, String previousId) {
        return clipName(stepId, previousId == null ? List.of() : List.of(previousId));
    }

    /**
     * Returns the clip a step plays, if a rule names one.
     *
     * @param stepId   the step's id
     * @param earlier  the ids of the steps before it in the season, in order (the step before last)
     * @return the clip's name
     */
    public Optional<String> clipName(String stepId, List<String> earlier) {
        return clipName(stepId, earlier, null);
    }

    /**
     * Returns the clip a step plays, if a rule names one.
     *
     * @param stepId    the step's id
     * @param earlier   the ids of the steps before it in the season, in order (the step before last)
     * @param programId the program of the step's configuration, or {@code null} if unknown (no rule with
     *                  programs matches)
     * @return the clip's name
     */
    public Optional<String> clipName(String stepId, List<String> earlier, String programId) {
        return clipName(stepId, earlier, List.of(), programId);
    }

    /**
     * Returns the clip a step plays, if a rule names one.
     *
     * @param stepId    the step's id
     * @param earlier   the ids of the steps before it in the season, in order (the step before last)
     * @param later     the ids of the steps planned after it in the season, in order
     * @param programId the program of the step's configuration, or {@code null} if unknown (no rule with
     *                  programs matches)
     * @return the clip's name
     */
    public Optional<String> clipName(String stepId, List<String> earlier, List<String> later, String programId) {
        return clipName(stepId, earlier, later, programId, -1);
    }

    /**
     * Returns the clip's name for a step, if a rule names one.
     *
     * @param stepId    the step's id
     * @param earlier   the ids of the steps before it in the season, in order (the step before last)
     * @param later     the ids of the steps planned after it in the season, in order
     * @param programId the program of the step's configuration, or {@code null} if unknown (no rule with
     *                  programs matches)
     * @param season    the season of the mission, counted from 0, or -1 if unknown (no rule with seasons
     *                  matches)
     * @return the clip's name
     */
    public Optional<String> clipName(String stepId, List<String> earlier, List<String> later, String programId,
                                     int season) {
        String step = step(stepId);
        String vehicle = vehicle(stepId);
        List<String> after = later.stream().map(this::step).toList();
        List<String> before = earlier.stream().map(this::step).toList();
        String previous = before.isEmpty() ? null : before.get(before.size() - 1);
        return rules.stream()
            .filter(rule -> is(step, rule.step()) && (rule.after() == null || previous != null && is(previous, rule.after()))
                && (rule.earlier() == null || before.stream().anyMatch(b -> is(b, rule.earlier())))
                && (rule.programs() == null || programId != null && rule.programs().contains(programId))
                && (rule.later() == null || after.stream().anyMatch(a -> is(a, rule.later())))
                && (rule.vehicle() == null || rule.vehicle().equals(vehicle)) && rule.inSeason(season))
            .map(Rule::clip).findFirst();
    }

    /** A step's kind less the vehicle in front: the longest that fits (soyuz-7k-ok before a shorter one). */
    private String step(String stepId) {
        String kind = kind(stepId);
        String vehicle = vehicle(stepId);
        return vehicle.isEmpty() ? kind : kind.substring(vehicle.length() + 1);
    }

    /** The vehicle in front of a step's kind, the longest that fits, or "" for none. */
    private String vehicle(String stepId) {
        String kind = kind(stepId);
        String vehicle = "";
        for (String v : vehicles) {
            if (kind.startsWith(v + "-") && v.length() > vehicle.length()) {
                vehicle = v;
            }
        }
        return vehicle;
    }

    /** Whether a step is a rule's, or it with a craft's letter. */
    private static boolean is(String step, String rule) {
        return step.equals(rule) || step.equals(rule + "-a") || step.equals(rule + "-b");
    }

    /**
     * Returns the variant an outcome plays: a glitch, solved or not, goes on.
     *
     * @param outcome the step's outcome
     * @return the variant's name
     */
    public static String variant(MissionStepOutcome outcome) {
        return switch (outcome) {
            case SUCCESSFUL -> "success";
            case MINOR_GLITCH_SOLVED, MINOR_GLITCH -> "glitch";
            case FAILURE -> "failure";
            case CATASTROPHIC -> "catastrophic";
        };
    }

    /**
     * Returns what the monitor plays for a step and its outcome, whatever came before it.
     *
     * @param stepId  the step's id
     * @param outcome its outcome
     * @return the clip
     */
    public Clip clipFor(String stepId, MissionStepOutcome outcome) {
        return clipFor(stepId, (String) null, outcome);
    }

    /**
     * Returns what the monitor plays for a step and its outcome: its own clip, or no signal. A
     * catastrophe plays the failure until the step has a catastrophic clip of its own.
     *
     * @param stepId     the step's id
     * @param previousId the id of the step before it in the season, or {@code null} for the first
     * @param outcome    its outcome
     * @return the clip
     */
    public Clip clipFor(String stepId, String previousId, MissionStepOutcome outcome) {
        return clipFor(stepId, previousId == null ? List.of() : List.of(previousId), outcome);
    }

    /**
     * Returns what the monitor plays for a step and its outcome: its own clip, or no signal. A
     * catastrophe plays the failure until the step has a catastrophic clip of its own.
     *
     * @param stepId  the step's id
     * @param earlier the ids of the steps before it in the season, in order (the step before last)
     * @param outcome its outcome
     * @return the clip
     */
    public Clip clipFor(String stepId, List<String> earlier, MissionStepOutcome outcome) {
        return clipFor(stepId, earlier, null, outcome);
    }

    /**
     * Returns what the monitor plays for a step and its outcome: its own clip, or no signal. A
     * catastrophe plays the failure until the step has a catastrophic clip of its own.
     *
     * @param stepId    the step's id
     * @param earlier   the ids of the steps before it in the season, in order (the step before last)
     * @param programId the program of the step's configuration, or {@code null} if unknown
     * @param outcome   its outcome
     * @return the clip
     */
    public Clip clipFor(String stepId, List<String> earlier, String programId, MissionStepOutcome outcome) {
        return clipFor(stepId, earlier, List.of(), programId, outcome);
    }

    /**
     * Returns what the monitor plays for a step and its outcome: its own clip, or no signal. A
     * catastrophe plays the failure until the step has a catastrophic clip of its own.
     *
     * @param stepId    the step's id
     * @param earlier   the ids of the steps before it in the season, in order (the step before last)
     * @param later     the ids of the steps planned after it in the season, in order
     * @param programId the program of the step's configuration, or {@code null} if unknown
     * @param outcome   its outcome
     * @return the clip
     */
    public Clip clipFor(String stepId, List<String> earlier, List<String> later, String programId,
                        MissionStepOutcome outcome) {
        return clipFor(stepId, earlier, later, programId, -1, outcome);
    }

    /**
     * Returns what the monitor plays for a step and its outcome: its own clip, or no signal. A
     * catastrophe plays the failure until the step has a catastrophic clip of its own.
     *
     * @param stepId    the step's id
     * @param earlier   the ids of the steps before it in the season, in order (the step before last)
     * @param later     the ids of the steps planned after it in the season, in order
     * @param programId the program of the step's configuration, or {@code null} if unknown
     * @param season    the season of the mission, counted from 0, or -1 if unknown
     * @param outcome   its outcome
     * @return the clip
     */
    public Clip clipFor(String stepId, List<String> earlier, List<String> later, String programId, int season,
                        MissionStepOutcome outcome) {
        Optional<String> name = clipName(stepId, earlier, later, programId, season);
        if (name.isEmpty()) {
            return noSignal();
        }
        String variant = variant(outcome);
        Optional<Sidecar> sidecar = sidecar(name.get() + "-" + variant);
        if (sidecar.isEmpty() && outcome == MissionStepOutcome.CATASTROPHIC) {
            variant = "failure";
            sidecar = sidecar(name.get() + "-" + variant);
        }
        if (sidecar.isEmpty()) {
            return noSignal();
        }
        Sidecar s = sidecar.get();
        float duration = (float) s.duration();
        float reveal = s.revealAt() == null ? duration : (float) Math.min(s.revealAt(), s.duration());
        List<Cue> cues = s.cues() == null ? List.of() : s.cues().stream()
            .sorted(java.util.Comparator.comparingDouble(Cue::at)).toList();
        return new Clip(videos.apply(name.get() + "-" + variant), null, duration, reveal,
            Boolean.TRUE.equals(s.loop()), true, cues);
    }

    private Optional<Sidecar> sidecar(String name) {
        return cache.computeIfAbsent(name, sidecars);
    }

    /**
     * Returns the no-signal clip: a loop, the result after a pause, the move on a little later.
     *
     * @return the clip
     */
    public static Clip noSignal() {
        return new Clip(FOLDER + NO_SIGNAL + ".webm", FOLDER + NO_SIGNAL + ".png", NO_SIGNAL_LENGTH,
            NO_SIGNAL_REVEAL, true, false, List.of());
    }
}
