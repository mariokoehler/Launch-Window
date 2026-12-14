package de.mkoehler.launchwindow.client.screen;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.scenes.scene2d.InputEvent;
import com.badlogic.gdx.scenes.scene2d.ui.Image;
import com.badlogic.gdx.scenes.scene2d.ui.Table;
import com.badlogic.gdx.scenes.scene2d.ui.TextButton;
import com.badlogic.gdx.scenes.scene2d.utils.ClickListener;
import com.badlogic.gdx.utils.Scaling;
import de.mkoehler.launchwindow.client.LaunchWindowGame;
import de.mkoehler.launchwindow.client.ui.Theme;

/**
 * What the installed client shows instead of the Connect screen when the movie pack is missing or of another
 * version ({@code ideas/movie-pack.md}): what's wrong, that {@code update.cmd} fixes it, and a way out.
 *
 * @author Mario Koehler
 */
public class MissingMoviesScreen extends StageScreen {

    private static final float COLUMN_WIDTH = 560f;
    private static final float LOGO_SIZE = 220f;

    /**
     * Creates the screen.
     *
     * @param game    the game
     * @param problem what's wrong, in the player's words ({@code MoviePack.problem})
     */
    public MissingMoviesScreen(LaunchWindowGame game, String problem) {
        super(game);
        TextButton quit = ui.button("Close the game", Theme.ButtonKind.PRIMARY);
        quit.addListener(new ClickListener() {
            @Override
            public void clicked(InputEvent event, float x, float y) {
                Gdx.app.exit();
            }
        });
        Table card = ui.card();
        card.defaults().growX().left().padBottom(Theme.SPACE_4);
        card.add(ui.label("Replay movies needed", Theme.TextStyle.EYEBROW, Theme.NAVY)).row();
        card.add(ui.paragraph(problem, Theme.TextStyle.BODY, Theme.INK)).row();
        card.add(quit).padBottom(0f);
        Table column = new Table();
        column.defaults().width(COLUMN_WIDTH);
        column.add(new Image(ui.logo(), Scaling.fit)).size(LOGO_SIZE).padBottom(Theme.SPACE_5).row();
        column.add(card);
        root.add(column);
    }
}
