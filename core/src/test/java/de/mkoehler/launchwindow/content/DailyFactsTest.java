package de.mkoehler.launchwindow.content;

import de.mkoehler.launchwindow.client.ui.Theme;
import org.junit.jupiter.api.Test;

import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Tests for {@link DailyFacts} and its bundled facts and quotes.
 *
 * @author Mario Koehler
 */
class DailyFactsTest {

    private static final DailyFacts FACTS = DailyFacts.load(Path.of("..", "assets", "content", DailyFacts.FILE));

    /**
     * Every entry has a unique id, text that fits its card, a speaker if it's a quote and none if it isn't, and
     * only letters the game's fonts can draw.
     */
    @Test
    void theBundledEntriesAreWellFormed() {
        assertTrue(FACTS.entries().size() >= 100, "a hundred days without a repeat");
        Set<String> ids = new HashSet<>();
        for (DailyFacts.Entry entry : FACTS.entries()) {
            assertTrue(ids.add(entry.id()), "duplicate id " + entry.id());
            assertTrue(entry.text().length() <= 240, entry.id() + " text too long");
            assertEquals(entry.kind() == DailyFacts.Kind.QUOTE, entry.speaker() != null, entry.id());
            assertFalse(entry.kind() == DailyFacts.Kind.QUOTE && entry.text().contains("\""),
                entry.id() + ": the card sets double quotation marks around it, so inner ones are single");
            Stream.of(entry.theme(), entry.text(), entry.speaker(), entry.role(), entry.occasion(), entry.date())
                .filter(text -> text != null)
                .forEach(text -> text.chars().forEach(c -> assertTrue(c == ' ' || Theme.CHARACTERS.indexOf(c) >= 0,
                    entry.id() + " uses '" + (char) c + "', which the fonts lack")));
        }
    }

    /**
     * Nothing comes twice before everything has come once; then a second round begins.
     */
    @Test
    void nothingRepeatsBeforeEverythingHasBeenShown() {
        List<String> shown = new ArrayList<>();
        int size = FACTS.entries().size();
        for (int turn = 1; turn <= 2 * size; turn++) {
            shown.add(FACTS.pick(42, turn, shown));
        }
        assertEquals(size, new HashSet<>(shown.subList(0, size)).size());
        assertEquals(size, new HashSet<>(shown.subList(size, 2 * size)).size());
        assertNotEquals(shown.subList(0, size), shown.subList(size, 2 * size), "each round has its own order");
    }

    /**
     * The same turn of the same game always gets the same entry; another game has another order; an entry added
     * while a game runs comes before any repeat; one taken out is forgotten.
     */
    @Test
    void thePickIsStableAndTakesChangesInItsStride() {
        assertEquals(FACTS.pick(42, 5, List.of()), FACTS.pick(42, 5, List.of()));
        Set<String> firsts = new HashSet<>();
        for (long seed = 0; seed < 50; seed++) {
            firsts.add(FACTS.pick(seed, 1, List.of()));
        }
        assertTrue(firsts.size() > 20, "games start differently");
        DailyFacts three = new DailyFacts(List.of(fact("a"), fact("b"), fact("new")));
        assertEquals("new", three.pick(42, 3, List.of("a", "b", "gone")));
        assertNull(DailyFacts.EMPTY.pick(42, 1, List.of()));
        assertTrue(FACTS.byId(null).isEmpty());
        assertTrue(FACTS.byId("no-such-entry").isEmpty());
    }

    private static DailyFacts.Entry fact(String id) {
        return new DailyFacts.Entry(id, DailyFacts.Kind.FACT, "Physics", "Text.", null, null, null, null);
    }
}
