# YEEZUS - 2D pixel-art rhythm game

One chapter per album, one level per song. Chapter 1 is Yeezus; the current level is On Sight.

- `game.html` - game source with a `__DATA__` placeholder
- `data.json` - song data (drum-hit times, drops, tempo) from the audio analysis
- `build.py` - injects `data.json` into `game.html` -> `index.html` (published as a claude.ai artifact)
- Songs are not stored in this repo. Upload your own mp3 on the menu.
- `analysis/` - librosa scripts used for the audio analysis
