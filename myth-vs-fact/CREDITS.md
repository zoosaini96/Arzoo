# Mortgage Facts & Myths: credits and edit notes

`mortgage-facts-and-myths-version-1.mp4` and `-version-2.mp4` are 1080x1920, 30 fps, about 55 s, H.264/AAC. Version 2 shows a text screen instead of the presenter while the AI voice speaks, from the second myth on.

## Third-party media
- **Music** (Mixkit free license): track 33.
- **Sound effects** (Mixkit free license, IDs): 166, 938, 948, 951, 1490, 2354, 2357, 2870, 3005.
- **Fonts** (SIL Open Font License): Inter, Abril Fatface.
- **Hook voice**: generated with the Kokoro text-to-speech model (`edit/voice.py`).

## Rebuild
In `video-edit/`: `prep.sh`, `retouch.py` (skin retouch, per clip), `timeline.py`, `overlay.js`, `mix.py`, `compose.py`; set `VERSION=2` for version 2. Name, title and phone number are at the top of `timeline.py`.
The original camera clips are not stored in this repository.
