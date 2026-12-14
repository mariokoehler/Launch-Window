package de.mkoehler.launchwindow.client.view;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import de.mkoehler.launchwindow.rules.MissionStepOutcome;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Tests for {@link ReplayClips} and the clips in {@code assets/ui/replay}.
 *
 * @author Mario Koehler
 */
class ReplayClipsTest {

    private static final Path ASSETS = Path.of("..", "assets");
    private static final ReplayClips CLIPS = ReplayClips.load(ASSETS);
    /**
     * The matching's own fixture: the rules and the {@code launch} sidecars as they were before the movie pack (the
     * 2D clips' generic rules, which the 3D clips' own replaced), so the tests of how rules match don't follow the
     * content.
     */
    private static final Path MATCHING_ASSETS = Path.of("src", "test", "resources", "replay-matching");
    private static final ReplayClips MATCHING = ReplayClips.load(MATCHING_ASSETS);

    /**
     * Every rule's clip has a success, a glitch and a failure, each with a sidecar whose result shows within its
     * length (the videos are the movie pack's: make_movie_pack.py checks them); the no-signal clip and its still
     * are there.
     */
    @Test
    void everyRuleHasItsThreeVariants() {
        for (ReplayClips.Rule rule : CLIPS.rules()) {
            for (MissionStepOutcome outcome : new MissionStepOutcome[]{MissionStepOutcome.SUCCESSFUL,
                MissionStepOutcome.MINOR_GLITCH, MissionStepOutcome.FAILURE}) {
                ReplayClips.Clip clip = CLIPS.clipFor(stepId(rule), before(rule), later(rule), program(rule),
                    season(rule), outcome);
                assertTrue(clip.signal(), rule.clip() + " has no " + ReplayClips.variant(outcome));
                String own = rule.clip() + "-" + ReplayClips.variant(outcome);
                assertTrue(Files.exists(ASSETS.resolve(ReplayClips.FOLDER + own + ".json")), own + " has no sidecar");
                assertTrue(clip.revealAt() > 0 && clip.revealAt() <= clip.duration(), clip.video());
            }
        }
        assertTrue(Files.exists(ASSETS.resolve(ReplayClips.noSignal().video())));
        assertTrue(Files.exists(ASSETS.resolve(ReplayClips.noSignal().still())));
    }

    /**
     * Every step of every mission in both packs plays a clip of its own, never no-signal: the 3D set covers the game
     * (the movie pack, 2026-12-14).
     */
    @Test
    void everyStepPlaysAClip() throws IOException {
        for (String pack : List.of("standard", "early-era")) {
            JsonNode configurations = new ObjectMapper().readTree(
                Files.readString(ASSETS.resolve("content/" + pack + "/mission-configurations.json")));
            for (JsonNode configuration : configurations) {
                String program = configuration.get("programId").asText();
                int index = 0;
                for (JsonNode season : configuration.get("seasons")) {
                    List<String> ids = new java.util.ArrayList<>();
                    season.get("steps").forEach(step -> ids.add(step.get("id").asText()));
                    for (int i = 0; i < ids.size(); i++) {
                        ReplayClips.Clip clip = CLIPS.clipFor(ids.get(i), ids.subList(0, i), ids.subList(i + 1, ids.size()),
                            program, index, MissionStepOutcome.SUCCESSFUL);
                        assertTrue(clip.signal(), pack + " " + configuration.get("id").asText() + " " + ids.get(i));
                    }
                    index++;
                }
            }
        }
    }

    /**
     * A step matches by its kind, its number, any vehicle in front and a craft's letter dropped;
     * nothing else matches, so a step that only ends like another doesn't borrow its clip.
     */
    @Test
    void matchesStepsByKind() {
        assertEquals("launch", MATCHING.clipName("03-launch").orElseThrow());
        assertEquals("launch", MATCHING.clipName("09-gemini-b-launch").orElseThrow());
        assertEquals("launch", MATCHING.clipName("03-atv-launch").orElseThrow());
        assertEquals("launch-preparations", MATCHING.clipName("01-launch-preparations").orElseThrow());
        assertEquals("launch-preparations", MATCHING.clipName("01-atv-launch-preparations").orElseThrow());
        assertEquals("deployment", MATCHING.clipName("05-soyuz-7k-ok-deployment").orElseThrow());
        assertEquals("deployment", MATCHING.clipName("05-spc-b-deployment").orElseThrow());
        assertEquals("earth-orbit", MATCHING.clipName("06-earth-orbit-a").orElseThrow());
        assertEquals("air-drop", MATCHING.clipName("03-launch-from-drop-plane").orElseThrow());
        assertEquals("air-cruise", MATCHING.clipName("02-pre-launch").orElseThrow());
        // The step before picks among a step's rules: a landing after the powered descent is on the
        // Moon (a robot's after its approach too), after a descent on a runway; with no rule for what came
        // before, no clip.
        assertEquals("lunar-landing", MATCHING.clipName("12-landing", "11-powered-descent").orElseThrow());
        assertEquals("lunar-landing", MATCHING.clipName("09-landing", "08-lunar-approach").orElseThrow());
        assertEquals("runway-landing", MATCHING.clipName("06-landing", "05-descent").orElseThrow());
        assertEquals("probe-landing", MATCHING.clipName("14-landing", "13-lander-descent").orElseThrow());
        assertTrue(MATCHING.clipName("14-landing", "13-no-such-step").isEmpty());
        // A step further back can pick too: the step before a lander's descent is its entry at either
        // planet, but only at Mars did the season start with the approach to Mars.
        assertEquals("mars-descent", MATCHING.clipName("05-lander-descent",
            java.util.List.of("01-earth-mars-transit", "02-mars-approach", "03-lander-detachment", "04-lander-entry")).orElseThrow());
        assertEquals("venus-descent", MATCHING.clipName("12-lander-descent",
            java.util.List.of("09-venus-approach", "10-lander-release", "11-lander-entry")).orElseThrow());
        assertEquals("venus-descent", MATCHING.clipName("12-lander-descent", "11-lander-entry").orElseThrow());
        // So does its landing: Viking's at Mars, Venera's at Venus. Work on Mars's surface is Viking's.
        assertEquals("mars-surface", MATCHING.clipName("07-mars-surface").orElseThrow());
        assertEquals("mars-landing", MATCHING.clipName("06-landing", java.util.List.of("01-earth-mars-transit",
            "02-mars-approach", "03-lander-deployment-and-de-orbit", "04-lander-entry", "05-lander-descent")).orElseThrow());
        assertEquals("probe-landing", MATCHING.clipName("13-landing",
            java.util.List.of("10-venus-approach", "11-lander-entry", "12-lander-descent")).orElseThrow());
        assertTrue(MATCHING.clipName("12-landing").isEmpty());
        // lunar-ascent plays its own clip, never ascent's; ascent plays it only after a lunar liftoff.
        assertEquals("lunar-ascent", MATCHING.clipName("12-lunar-ascent").orElseThrow());
        assertEquals("lunar-ascent", MATCHING.clipName("15-ascent", "14-lunar-liftoff").orElseThrow());
        assertEquals("ascent", MATCHING.clipName("04-ascent", "03-launch").orElseThrow());
        assertEquals("rocket-climb", MATCHING.clipName("04-powered-ascent").orElseThrow());
        assertEquals("undocking", MATCHING.clipName("07-lk-deployment").orElseThrow());
        assertEquals("x15-peak", MATCHING.clipName("05-peak-altitude").orElseThrow());
        assertEquals("lander-engine-test", MATCHING.clipName("05-lem-tests-earth-orbit").orElseThrow());
        // A rule can name the vehicle in front: a Gemini docking flight's Agena launches as itself, its Gemini as
        // Gemini; with no rule for the vehicle, a step behind one plays the step's clip.
        java.util.List<String> none = java.util.List.of();
        assertEquals("agena-launch", MATCHING.clipName("03-atv-launch", none, none, "gemini").orElseThrow());
        assertEquals("gemini-launch", MATCHING.clipName("08-launch", none, none, "gemini").orElseThrow());
        assertEquals("gemini-launch", MATCHING.clipName("09-gemini-b-launch", none, none, "gemini").orElseThrow());
        assertEquals("tug-launch", MATCHING.clipName("03-atv-launch", none, none, "gemini-eor").orElseThrow());
        assertEquals("launch", MATCHING.clipName("03-atv-launch", none, none, "no-such-program").orElseThrow());
    }

    /**
     * The vehicles cover the standard pack: every prefix in front of two of a launch's or a
     * return's steps, or one with a digit (a craft's name), is listed, and every listed one flies.
     */
    @Test
    void vehiclesCoverThePack() throws IOException {
        Set<String> kinds = new TreeSet<>();
        JsonNode configurations = new ObjectMapper().readTree(
            Files.readString(ASSETS.resolve("content/standard/mission-configurations.json")));
        for (JsonNode configuration : configurations) {
            for (JsonNode season : configuration.get("seasons")) {
                for (JsonNode step : season.get("steps")) {
                    kinds.add(ReplayClips.kind(step.get("id").asText()));
                }
            }
        }
        Map<String, Integer> seen = new TreeMap<>();
        for (String kind : kinds) {
            for (String marker : List.of("launch-preparations", "countdown", "launch", "deployment", "retrofire", "reentry")) {
                if (kind.endsWith("-" + marker)) {
                    seen.merge(kind.substring(0, kind.length() - marker.length() - 1), 1, Integer::sum);
                }
            }
        }
        seen.forEach((prefix, count) -> {
            if (count >= 2 || prefix.matches(".*\\d.*")) {
                assertTrue(CLIPS.vehicles().contains(prefix), prefix + " is a vehicle");
            }
        });
        for (String vehicle : CLIPS.vehicles()) {
            assertTrue(kinds.stream().anyMatch(kind -> kind.startsWith(vehicle + "-")), vehicle + " flies no step");
        }
    }

    /**
     * Both glitches play the glitch; a catastrophe plays the failure while the step has no
     * catastrophic clip; a step without a clip plays no signal.
     */
    @Test
    void picksTheVariant() {
        assertTrue(MATCHING.clipFor("03-launch", MissionStepOutcome.MINOR_GLITCH_SOLVED).video().endsWith("launch-glitch.webm"));
        assertTrue(MATCHING.clipFor("03-launch", MissionStepOutcome.CATASTROPHIC).video().endsWith("launch-failure.webm"));
        ReplayClips.Clip none = MATCHING.clipFor("07-no-such-step", MissionStepOutcome.SUCCESSFUL);
        assertFalse(none.signal());
        assertTrue(none.loop());
        assertEquals(ReplayClips.NO_SIGNAL_REVEAL, none.revealAt());
    }

    /**
     * How long before the earliest reveal the 3D clips' variants part (the clip scripts' forks: "the variants
     * part 0.5 s before the first reveal"); the picture shows the parting, so the sound may follow it.
     */
    private static final float FORK_LEAD = 0.5f;
    /** The clips whose failure is a shot of its own from the start (an orbit decaying): no fork to keep. */
    private static final Set<String> PARTS_FROM_START = Set.of("biosatellite-earth-orbit", "explorer-1-earth-orbit",
        "pegasus-earth-orbit", "sputnik-1-earth-orbit", "sputnik-2-earth-orbit");

    /**
     * Every cue names a sound in the pool and fits its clip, and a clip's variants sound the same
     * until they part (FORK_LEAD before the earliest of their reveals): the sound tells nothing the picture
     * doesn't.
     */
    @Test
    void cuesNameKnownSoundsAndSpoilNothing() {
        ReplaySounds sounds = ReplaySounds.load(ASSETS);
        for (ReplayClips.Rule rule : CLIPS.rules()) {
            java.util.List<ReplayClips.Clip> variants = java.util.stream.Stream.of(MissionStepOutcome.SUCCESSFUL,
                MissionStepOutcome.MINOR_GLITCH, MissionStepOutcome.FAILURE, MissionStepOutcome.CATASTROPHIC)
                .map(outcome -> CLIPS.clipFor(stepId(rule), before(rule), later(rule), program(rule), season(rule),
                    outcome)).toList();
            if (PARTS_FROM_START.contains(rule.clip())) {
                continue;
            }
            float reveal = (float) variants.stream().mapToDouble(ReplayClips.Clip::revealAt).min().orElse(0) - FORK_LEAD;
            java.util.List<ReplayClips.Cue> before = null;
            for (ReplayClips.Clip clip : variants) {
                for (ReplayClips.Cue cue : clip.cues()) {
                    assertTrue(sounds.sound(cue.sound()).isPresent(), clip.video() + ": " + cue.sound());
                    assertTrue(cue.at() >= 0 && cue.at() < clip.duration(), clip.video() + ": " + cue);
                    assertTrue(cue.until() == null || cue.until() > cue.at(), clip.video() + ": " + cue);
                    assertTrue(!cue.carries() || cue.at() == 0, clip.video() + ": " + cue);
                }
                // What's heard before the reveal: a loop that stops (its fade starts) at or after it
                // sounds there as one that plays on, so an engine may cut later in one variant. Times are
                // compared as the reveal is, in float: a cue at exactly the reveal is after it.
                java.util.List<ReplayClips.Cue> early = clip.cues().stream().filter(cue -> (float) cue.at() < reveal)
                    .map(cue -> cue.until() != null && (float) cue.until().doubleValue() >= reveal
                        ? new ReplayClips.Cue(cue.at(), cue.sound(), cue.volume(), cue.loop(), null, null, cue.carry())
                        : cue)
                    .toList();
                if (before != null) {
                    assertEquals(before, early, clip.video() + " sounds different before the reveal");
                }
                before = early;
            }
        }
    }

    /** The steps a rule needs before its own: its earlier step, then the one right before. */
    /** The steps a rule needs after it, as a season planned after the step. */
    private static java.util.List<String> later(ReplayClips.Rule rule) {
        return rule.later() == null ? java.util.List.of() : java.util.List.of("09-" + rule.later());
    }

    /** A step a rule matches: behind its vehicle, if it names one. */
    private static String stepId(ReplayClips.Rule rule) {
        return "03-" + (rule.vehicle() == null ? "" : rule.vehicle() + "-") + rule.step();
    }

    /** A season (from 0) a rule matches: its first, or -1 for any. */
    private static int season(ReplayClips.Rule rule) {
        return rule.seasons() == null ? -1 : rule.seasons().get(0) - 1;
    }

    /** A program a rule matches, or null for any. */
    private static String program(ReplayClips.Rule rule) {
        return rule.programs() == null ? null : rule.programs().get(0);
    }

    private static java.util.List<String> before(ReplayClips.Rule rule) {
        java.util.List<String> ids = new java.util.ArrayList<>();
        if (rule.earlier() != null) {
            ids.add("01-" + rule.earlier());
        }
        if (rule.after() != null) {
            ids.add("02-" + rule.after());
        }
        return ids;
    }

    /**
     * An override folder's clip wins where both its video and its sidecar are there, as an absolute
     * path with the override's timing; a video without its sidecar is ignored, and every other clip
     * stays the game's own.
     */
    @Test
    void anOverrideFolderWinsWhereItHasAClip(@TempDir Path looks) throws IOException {
        Files.writeString(looks.resolve("launch-success.webm"), "");
        Files.writeString(looks.resolve("launch-success.json"), "{\"duration\": 9.5, \"revealAt\": 4.0}");
        Files.writeString(looks.resolve("launch-glitch.webm"), "");
        ReplayClips clips = ReplayClips.load(MATCHING_ASSETS, looks);

        ReplayClips.Clip success = clips.clipFor("03-launch", List.of(), null, MissionStepOutcome.SUCCESSFUL);
        assertEquals(looks.resolve("launch-success.webm").toAbsolutePath().toString(), success.video());
        assertEquals(9.5f, success.duration());
        assertEquals(4.0f, success.revealAt());

        ReplayClips.Clip glitch = clips.clipFor("03-launch", List.of(), null, MissionStepOutcome.MINOR_GLITCH);
        assertEquals(ReplayClips.FOLDER + "launch-glitch.webm", glitch.video());
        assertEquals(MATCHING.clipFor("03-launch", List.of(), null, MissionStepOutcome.MINOR_GLITCH), glitch);
    }

    /**
     * An override folder's {@code rules.json} comes before the game's rules: a program can play a clip
     * of its own there that the game's rules don't name yet; every other step keeps the game's.
     */
    @Test
    void anOverrideFoldersRulesComeFirst(@TempDir Path looks) throws IOException {
        Files.writeString(looks.resolve("rules.json"),
            "{\"rules\": [{\"step\": \"launch\", \"programs\": [\"pegasus\"], \"clip\": \"pegasus-launch\"}],"
                + " \"vehicles\": []}");
        Files.writeString(looks.resolve("pegasus-launch-success.webm"), "");
        Files.writeString(looks.resolve("pegasus-launch-success.json"), "{\"duration\": 8.0}");
        ReplayClips clips = ReplayClips.load(MATCHING_ASSETS, looks);

        assertEquals(java.util.Optional.of("pegasus-launch"), clips.clipName("03-launch", List.of(), List.of(), "pegasus"));
        ReplayClips.Clip own = clips.clipFor("03-launch", List.of(), List.of(), "pegasus", MissionStepOutcome.SUCCESSFUL);
        assertEquals(looks.resolve("pegasus-launch-success.webm").toAbsolutePath().toString(), own.video());
        assertEquals(MATCHING.clipName("03-launch", List.of(), List.of(), "apollo"),
            clips.clipName("03-launch", List.of(), List.of(), "apollo"));
    }

    /**
     * A rule with seasons plays only in those seasons of the mission (counted from 1), and only when the
     * season is known; elsewhere the next rule for the step does.
     */
    @Test
    void aRuleWithSeasonsPlaysOnlyInThem(@TempDir Path looks) throws IOException {
        Files.writeString(looks.resolve("rules.json"),
            "{\"rules\": [{\"step\": \"launch\", \"programs\": [\"pegasus\"], \"seasons\": [3, 5],"
                + " \"clip\": \"pegasus-late\"}], \"vehicles\": []}");
        ReplayClips clips = ReplayClips.load(MATCHING_ASSETS, looks);
        java.util.Optional<String> game = MATCHING.clipName("03-launch", List.of(), List.of(), "pegasus");

        assertEquals(java.util.Optional.of("pegasus-late"), clips.clipName("03-launch", List.of(), List.of(), "pegasus", 2));
        assertEquals(java.util.Optional.of("pegasus-late"), clips.clipName("03-launch", List.of(), List.of(), "pegasus", 4));
        assertEquals(game, clips.clipName("03-launch", List.of(), List.of(), "pegasus", 1));
        assertEquals(game, clips.clipName("03-launch", List.of(), List.of(), "pegasus", 5));
        assertEquals(game, clips.clipName("03-launch", List.of(), List.of(), "pegasus"));
    }
}
