package de.mkoehler.launchwindow.content;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.io.InputStream;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Collection;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.SplittableRandom;

/**
 * The turn report's fact or quote of the day ({@code design.md} &sect;1.1, the user's idea, 2026-12-25): one
 * real tidbit from astronomy or space exploration a turn, the same for every player in the game, so they can
 * talk about it. Flavour only, from any year, the present included. They live in
 * {@code assets/content/daily-facts.json}, outside the frozen content pack, so corrections and additions reach
 * running games; the file is made from {@code assets-raw/daily/}, which holds each entry's sources.
 *
 * <p>The server picks one while resolving a turn and stores only its id in the turn reports; the client looks the
 * text up here. An id this file doesn't know (an entry removed later) shows nothing.</p>
 *
 * @param entries every fact and quote
 * @author Mario Koehler
 */
@JsonIgnoreProperties({"_comment"})
public record DailyFacts(List<Entry> entries) {

    /** The file's name, under the assets' {@code content/} folder. */
    public static final String FILE = "daily-facts.json";

    /** No entries: what a missing file reads as. */
    public static final DailyFacts EMPTY = new DailyFacts(List.of());

    /** Mixed into the game's seed, so the pick never shares another random stream. */
    private static final long PICK_SALT = 0xFAC7_0F_7E_DA_1957L;

    private static volatile DailyFacts standard;

    /** What an entry is. */
    public enum Kind {
        /** Something true and surprising, in our own words. */
        FACT,
        /** Something somebody really said or wrote. */
        QUOTE
    }

    /**
     * One fact or quote.
     *
     * @param id       a stable id, never reused, since reports store it
     * @param kind     fact or quote
     * @param theme    what it's about, as shown ("Stars and galaxies")
     * @param text     the fact, or the quote's words without quotation marks around them
     * @param speaker  who said it, or {@code null} for a fact
     * @param role     who the speaker was, or {@code null} for a fact
     * @param occasion where or to whom it was said, or {@code null} for a fact
     * @param date     when it was said, as shown, or {@code null} for a fact
     */
    public record Entry(String id, Kind kind, String theme, String text, String speaker, String role,
                        String occasion, String date) {

        /**
         * Checks the required fields.
         */
        public Entry {
            Objects.requireNonNull(id, "id must not be null");
            Objects.requireNonNull(kind, "kind must not be null");
            Objects.requireNonNull(theme, "theme must not be null");
            Objects.requireNonNull(text, "text must not be null");
            if (kind == Kind.QUOTE) {
                Objects.requireNonNull(speaker, "a quote needs a speaker");
                Objects.requireNonNull(role, "a quote needs a role");
                Objects.requireNonNull(occasion, "a quote needs an occasion");
                Objects.requireNonNull(date, "a quote needs a date");
            }
        }
    }

    /**
     * Copies the list.
     *
     * @param entries the facts and quotes
     */
    public DailyFacts(@JsonProperty("entries") List<Entry> entries) {
        this.entries = entries == null ? List.of() : List.copyOf(entries);
    }

    /**
     * Returns the entries bundled with the game, read once from the classpath ({@code content/}).
     *
     * @return the entries, or {@link #EMPTY} if the file isn't on the classpath
     */
    public static DailyFacts standard() {
        DailyFacts loaded = standard;
        if (loaded == null) {
            try (InputStream in = DailyFacts.class.getClassLoader().getResourceAsStream("content/" + FILE)) {
                loaded = in == null ? EMPTY : new ObjectMapper().readValue(in, DailyFacts.class);
            } catch (IOException e) {
                throw new UncheckedIOException("Could not read " + FILE, e);
            }
            standard = loaded;
        }
        return loaded;
    }

    /**
     * Reads the entries from a file.
     *
     * @param file the file
     * @return the entries
     * @throws UncheckedIOException if the file can't be read
     */
    public static DailyFacts load(Path file) {
        try {
            return new ObjectMapper().readValue(Files.readString(file), DailyFacts.class);
        } catch (IOException e) {
            throw new UncheckedIOException("Could not read " + file, e);
        }
    }

    /**
     * Returns an entry by its id.
     *
     * @param id the id, or {@code null}
     * @return the entry, or empty if there's none with that id
     */
    public Optional<Entry> byId(String id) {
        return entries.stream().filter(entry -> entry.id().equals(id)).findFirst();
    }

    /**
     * Picks a turn's entry: any of those the game has shown least often, so nothing comes twice before everything
     * has come once, whatever is added to or taken from the file while the game runs. The same inputs give the
     * same entry, so a turn resolved again shows the same one.
     *
     * @param gameSeed the game's seed
     * @param gameTurn the turn being resolved
     * @param shown    the ids of the game's earlier turns, one per turn that had one
     * @return the entry's id, or {@code null} if there are none
     */
    public String pick(long gameSeed, long gameTurn, Collection<String> shown) {
        if (entries.isEmpty()) {
            return null;
        }
        long fewest = entries.stream().mapToLong(entry -> count(shown, entry.id())).min().orElse(0);
        List<Entry> candidates = entries.stream().filter(entry -> count(shown, entry.id()) == fewest).toList();
        SplittableRandom random = new SplittableRandom((gameSeed ^ PICK_SALT) + gameTurn * 0x9E3779B97F4A7C15L);
        return candidates.get(random.nextInt(candidates.size())).id();
    }

    private static long count(Collection<String> shown, String id) {
        return shown.stream().filter(id::equals).count();
    }
}
