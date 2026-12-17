# History Unearthed with Dr. Zara

A 24/7 history channel for [The Puppet Network](https://www.thepuppet.network). True stories from all of human history, dug up by a puppet archaeologist.

Every era has a story. Let's dig in.

## Put it on the streaming PC

The TPN Control Center installs it by itself when the network's schedule says it's ready. To do it by hand, in PowerShell:

    irm https://raw.githubusercontent.com/tinymana/TPN-History-Unearthed/main/install.ps1 | iex

It shares the voices Your Weather Live already installed. Run it again any time to update. Your settings, key and recordings are kept.

| What | Address |
|---|---|
| Dashboard | http://127.0.0.1:8014/ |
| OBS browser source, 1920 x 1080, with "Control audio via OBS" on | http://127.0.0.1:8014/studio/?obs |

The first start records Dr. Zara's episodes, which takes a while. She goes on air as soon as the first ones are ready.

## Look at it without installing anything

`START_DEMO.bat` on Windows, or `./start_demo.sh`, runs the whole channel with captions and no voices. It needs only Python.

## The rules it never breaks

- A fact comes from a named source, or she doesn't say it. Every episode lists its sources.
- A new script is checked against its sources twice: by rules that look for names, numbers and quotations that aren't in them, and by a second AI model. If either finds something, it doesn't air.
- She never makes up a quotation. A quotation that isn't word for word in a source is thrown out.
- What's known, what's argued about, what's a theory and what's a legend are labeled on screen.
- A picture is shown with its credit and its license, or it isn't shown.
- Sad things get no jokes.

## Where things are

| Folder | What's in it |
|---|---|
| `show/` | the engine. `research.py` finds and checks facts and pictures, `program.py` decides what airs, `writer.py` is Claude with the checks, `bible/` is who Dr. Zara is, `dashboard.html` is the dashboard |
| `show/data/` | 2,288 museum objects with their curators' notes, and 439 subjects to write about |
| `episodes/shelf/` | her episodes as plain text. Put your own in `episodes/mine/` |
| `studio/` | the picture: Dr. Zara, her study and the graphics |
| `index.html`, `site/` | the website |
| `web/` | a question box for websites. Not used here: Dr. Zara doesn't take questions |
| `tools/` | turns the Blender files and sounds into what the page uses |

More in [how it works](docs/HOW_IT_WORKS.md), [where the facts come from](docs/DATA_SOURCES.md) and [writing an episode](docs/WRITING_EPISODES.md).

    npm install && npm run build      after changing anything in studio/src
    npm test                          no internet needed
