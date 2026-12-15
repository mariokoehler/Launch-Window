package de.mkoehler.launchwindow.client.view;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * The movie pack: the replay's clips, a download of their own beside the client ({@code ideas/movie-pack.md},
 * {@code design.md} &sect;5, M6). The client carries the pack version it was built for ({@value #VERSION_FILE} on
 * the classpath, the same file beside the jar for {@code update.cmd}); the installed pack's {@value #PACK_FILE}
 * says which is there, in {@code <install>/movies/}. An installed client starts only with exactly that version.
 *
 * <p>The folder is the system property {@value #PROPERTY} when set; else the environment variable {@value #ENV} (an
 * installed game's folder, or its {@code movies/}: for the dev client away from X:); else, in the installed client (jpackage sets
 * {@code jpackage.app-path} to the exe), {@code movies/} beside the exe; else (the dev client, the replayer, the
 * screenshot tool) the renders on X: ({@value #DEV_FOLDER}). Only the installed client checks the pack.</p>
 *
 * @author Mario Koehler
 */
public final class MoviePack {

    /** The pack version the client was built for, on the classpath (under {@code assets/}). */
    public static final String VERSION_FILE = "movie-pack.txt";
    /** The installed pack's own file, in its folder. */
    public static final String PACK_FILE = "movie-pack.json";
    /** The system property naming the folder. */
    public static final String PROPERTY = "launchwindow.movies";
    /** The environment variable naming the folder (an installed game's, or its movies/ itself). */
    public static final String ENV = "LW_MOVIES";
    /** The folder outside the installed client: the clean look's renders. */
    public static final String DEV_FOLDER = "X:\\Video\\LaunchWindow\\replay-3d\\clean";

    private static final ObjectMapper JSON = new ObjectMapper();

    private MoviePack() {
    }

    /**
     * Returns the installed exe's folder, when running as the installed client.
     *
     * @return the install folder, or {@code null} outside it
     */
    public static Path installFolder() {
        String exe = System.getProperty("jpackage.app-path");
        if (exe == null || exe.isBlank()) {
            return null;
        }
        Path parent = Path.of(exe).toAbsolutePath().getParent();
        return parent;
    }

    /**
     * Returns the folder the clips are read from.
     *
     * @return the folder
     */
    public static Path folder() {
        String set = System.getProperty(PROPERTY);
        if (set != null && !set.isBlank()) {
            return Path.of(set);
        }
        String env = System.getenv(ENV);
        if (env != null && !env.isBlank()) {
            return pointedAt(Path.of(env.strip().replace("\"", "")));
        }
        Path install = installFolder();
        return install != null ? install.resolve("movies") : Path.of(DEV_FOLDER);
    }

    /**
     * Returns the pack version this client was built for.
     *
     * @return the version, or -1 when the client carries none
     */
    public static int expectedVersion() {
        try (InputStream in = MoviePack.class.getClassLoader().getResourceAsStream(VERSION_FILE)) {
            return in == null ? -1 : parse(new String(in.readAllBytes(), StandardCharsets.UTF_8));
        } catch (IOException e) {
            return -1;
        }
    }

    /**
     * Reads a version file's number ({@code movie-pack.txt}: the number alone on its first line).
     *
     * @param text the file's text
     * @return the version, or -1 if there is none
     */
    static int parse(String text) {
        try {
            return Integer.parseInt(text.strip().lines().findFirst().orElse("").strip());
        } catch (NumberFormatException e) {
            return -1;
        }
    }

    /** Returns the movies a path points at: an installed game's {@code movies/} when it is that game's folder. */
    static Path pointedAt(Path path) {
        Path inside = path.resolve("movies");
        return Files.isRegularFile(inside.resolve(PACK_FILE)) ? inside : path;
    }

    /**
     * Returns the version of the pack installed in a folder.
     *
     * @param folder the pack's folder
     * @return the version, or -1 when there's no pack or it can't be read
     */
    public static int installedVersion(Path folder) {
        Path file = folder.resolve(PACK_FILE);
        if (!Files.isRegularFile(file)) {
            return -1;
        }
        try {
            JsonNode node = JSON.readTree(Files.readString(file));
            return node.path("version").asInt(-1);
        } catch (IOException e) {
            return -1;
        }
    }

    /**
     * Returns what keeps the installed client from starting, or {@code null} when nothing does (and always outside
     * the installed client).
     *
     * @return the problem, in the player's words, or {@code null}
     */
    public static String problem() {
        if (installFolder() == null) {
            return null;
        }
        return problem(expectedVersion(), installedVersion(folder()));
    }

    /**
     * Returns what's wrong with an installed pack, or {@code null}.
     *
     * @param expected  the version the client needs
     * @param installed the version installed, or -1 for none
     * @return the problem, or {@code null}
     */
    public static String problem(int expected, int installed) {
        if (expected < 0) {
            return "This copy of the game is incomplete (it doesn't say which replay movies it needs). Close it and "
                + "run update.cmd in the game's folder.";
        }
        if (installed == expected) {
            return null;
        }
        String what = installed < 0 ? "The replay movies aren't installed."
            : "The replay movies installed are version " + installed + "; this version of the game needs version "
            + expected + ".";
        return what + " Close the game and run update.cmd in the game's folder: it downloads them (about 1.3 GB, "
            + "once).";
    }
}
