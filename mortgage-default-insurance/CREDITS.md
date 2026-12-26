# Mortgage default insurance explainer: edit notes and credits

Both videos are 1080x1920 (9:16), 30 fps, 61.1 s, H.264/AAC, -14 LUFS.

- `mortgage-default-insurance-your-order.mp4`: clips in the order they were uploaded.
- `mortgage-default-insurance-greeting-first.mp4`: same edit, but the "Hi everyone" clip comes first.

## Third-party media (Mixkit Free License, https://mixkit.co/license/)
- Music: "Happy Home" (track 801)
- B-roll: 24945 (aerial homes), 17051 (signing), 33357 (couple with keys)
- Sound effects: 3005, 1490, 1489, 2357, 2364, 2870, 951

Graphics, icons and captions are drawn in code with the Inter font (SIL Open Font License).

## Captions
English. The Punjabi lines (5%/10% down, 20% down, lower rate on insured mortgages) are translated.

## Rebuild
Workspace needs `src/c1.mp4 c2.mov c3.mov c4.mp4` and `dl/broll`, `dl/music`, `dl/sfx`.
Run `edit/build.py WORKSPACE render SEGMENT` for each segment, then
`edit/mix.py WORKSPACE NAME SEGMENT...` in the order wanted.
