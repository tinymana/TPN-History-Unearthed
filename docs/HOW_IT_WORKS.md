# How it works

**The half hour.** `program.py` builds one half hour at a time, from what's true at that moment. Each one has a welcome, This Day in History, a 60-second story, a longer feature every other time, a documentary a few times a day, and whatever has waited longest. Two programs of the same kind don't run back to back, and an episode rests for nine hours before it can come round again.

**Where the material comes from**

1. *The shelf.* 36 finished episodes and the opening, in `episodes/shelf`. They're always there, even with no internet.
2. *The museum.* 2,288 objects from the Cleveland Museum of Art's open collection, each with its curator's own notes. That's about 28 hours with no object used twice. It costs nothing.
3. *The date.* This Day in History is read fresh each day from Wikipedia. Tragedies that people alive today lived through are left out of that list, because a light list is the wrong place for them.
4. *Claude.* With a key, up to 16 new episodes a day, inside a daily limit in dollars.
5. *Viewers.* Questions that start with `!ask` in the YouTube chat. Each one is checked for safety first. Without Claude she reads out what the reference shelf says and names it.

**A new episode, step by step.** Pick a subject that hasn't been covered. Get the Wikipedia article and at least one museum, archive or university page it links to. If there isn't a second source, stop. Find pictures and read their licenses. Claude writes the script from those pages only. The rules check every name, number and quotation against the pages. A second model reads the script beside the sources and looks for anything invented or overstated. It's compared with everything already aired. Then it's recorded and kept.

**Her voice.** The voice you picked in ElevenLabs is in `show/voices/zara_ref.wav`. Your PC's graphics card speaks in that voice with Chatterbox, the same as the other shows, so recordings cost nothing.

**When something goes wrong.** No internet: the shelf and the museum carry on, and pictures it hasn't got are drawn as a plate. No Claude: same. A crash: it starts again in 15 seconds and remembers where it was. The page freezing: OBS reloads it when the dashboard asks. The emergency button plays only the shelf.

**Settings** are in `settings.json`: `daily_usd` is the most Claude can spend in a day, `new_segments_per_day` is how many it writes (0 now: new episodes are written in the Claude app, and the key is only for answering viewers, with Haiku), `documentaries` turns the long ones on and off, `captions` is for the live picture.
