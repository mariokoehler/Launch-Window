package de.mkoehler.launchwindow.client.view;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Tests for {@link MoviePack}.
 *
 * @author Mario Koehler
 */
class MoviePackTest {

    /** The client carries a version (assets/ is its classpath; update.cmd reads the same file beside the jar). */
    @Test
    void theClientCarriesAVersion() throws IOException {
        assertTrue(MoviePack.parse(Files.readString(Path.of("..", "assets", MoviePack.VERSION_FILE))) > 0);
        assertEquals(4, MoviePack.parse("4\n"));
        assertEquals(-1, MoviePack.parse("four"));
    }

    /** An installed pack's version is read from its file; no file, or a broken one, is none. */
    /** LW_MOVIES may name an installed game's folder or its movies/ itself. */
    @Test
    void findsTheMoviesOfAnInstalledGame(@TempDir Path game) throws IOException {
        Path movies = Files.createDirectories(game.resolve("movies"));
        assertEquals(game, MoviePack.pointedAt(game));
        Files.writeString(movies.resolve(MoviePack.PACK_FILE), "{\"version\": 1}");
        assertEquals(movies, MoviePack.pointedAt(game));
        assertEquals(movies, MoviePack.pointedAt(movies));
    }

    @Test
    void readsTheInstalledVersion(@TempDir Path folder) throws IOException {
        assertEquals(-1, MoviePack.installedVersion(folder));
        Files.writeString(folder.resolve(MoviePack.PACK_FILE), "{\"version\": 3, \"clips\": 2190}");
        assertEquals(3, MoviePack.installedVersion(folder));
        Files.writeString(folder.resolve(MoviePack.PACK_FILE), "not json");
        assertEquals(-1, MoviePack.installedVersion(folder));
    }

    /** Only exactly the version the client needs lets it start; the message names update.cmd. */
    @Test
    void needsExactlyItsVersion() {
        assertNull(MoviePack.problem(2, 2));
        assertTrue(MoviePack.problem(-1, -1).contains("update.cmd"));
        assertTrue(MoviePack.problem(2, -1).contains("update.cmd"));
        assertTrue(MoviePack.problem(2, 1).contains("version 1"));
        assertTrue(MoviePack.problem(2, 3).contains("needs version 2"));
    }

    /** Outside the installed client nothing is checked. */
    @Test
    void outsideTheInstallNothingIsChecked() {
        assertNull(MoviePack.installFolder());
        assertNull(MoviePack.problem());
    }
}
