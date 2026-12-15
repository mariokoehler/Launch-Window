package de.mkoehler.launchwindow.client.view;

import static org.junit.jupiter.api.Assertions.assertEquals;

import de.mkoehler.launchwindow.rules.PersonnelGroup;
import de.mkoehler.launchwindow.rules.ExpectationRose;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * Tests {@link PayTexts}' line for a person's rise.
 *
 * @author Mario Koehler
 */
class PayTextsTest {

    private static String line(String... reasons) {
        return PayTexts.riseLine(new ExpectationRose(PersonnelGroup.ASTRONAUT, "p", "Earl Hawkins", 100, 115, 15,
            List.of(reasons)));
    }

    /** Repeated reasons are counted, the last joined with "and" (user, 2026-12-15). */
    @Test
    void countsRepeatedReasons() {
        assertEquals("expects 15 % more: a console shift and three Firsts.",
            line("FLIGHT:CONTROLLER", "FIRST", "FIRST", "FIRST"));
        assertEquals("expects 15 % more: two ambitions come true.", line("AMBITION", "AMBITION"));
        assertEquals("expects 15 % more: a flight, a First and the Expert trait.", line("FLIGHT", "FIRST", "EXPERT"));
        assertEquals("expects 15 % more: a First.", line("FIRST"));
        assertEquals("expects 15 % more.", line());
    }
}
