# Writing an episode

An episode is a text file in `episodes/mine/`. The easiest way to start is to copy one from `episodes/shelf/`. The show finds it within a few minutes, and if there's a mistake in it the dashboard says which line.

    kind: myth
    title: About those horns
    source: National Museum of Denmark, Viking helmets | https://en.natmus.dk/...
    panel p = picture | commons:Gjermundbu helmet.jpg | The Gjermundbu helmet | No horns
    ZARA (dry; look=cam): Vikings. Horned helmets. Yes?
    * beat 1
    * show p full
    ZARA (plain; look=wall; std=established): This is a real one. I'd like you to count the horns.

- **In the brackets:** the mood, then `look=` (cam, wall, map, coin, globe, notes), `act=` (gesture, point, hat, lean, coin, map and so on) and `std=` (established, debated, theory, legend). Use `std=legend` for anything that's only a story.
- **Lines with a star** are stage directions: `show`, `hide`, `beat`, `sfx`.
- **Panels:** picture, card, map, timeline, quote, number, compare, list, verdict.
- **Every episode needs at least one source.** It won't load without one.
