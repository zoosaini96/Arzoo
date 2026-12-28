# Mortgage default insurance explainer: edit notes and credits

Both videos are 1080x1920 (9:16), 30 fps, H.264/AAC, -14 LUFS (chosen version 62.7 s, your-order version 61.1 s).

- `mortgage-default-insurance-your-order.mp4`: clips in upload order, earlier blue and yellow style (also uses sound effects 1490 and 2364).
- `mortgage-default-insurance-greeting-first.mp4`: chosen version. Opens with the greeting, cream style in navy and yellow, two added voice recordings shown as full-screen words, thank-you page at the end. The "bigger down payment" and "always compare" lines are cut.

## Third-party media (Mixkit Free License, https://mixkit.co/license/)
- Music: "Happy Home" (track 801)
- B-roll: 24945 (aerial homes), 17051 (signing, only in the your-order version)
- Sound effects: 3005, 1489, 2357, 2870, 951

Graphics, icons and captions are drawn in code with the Inter and DM Serif Display fonts (SIL Open Font License).

## Captions
English. The Punjabi lines (5%/10% down, 20% down, lower rate on insured mortgages) are translated.

## Rebuild
Workspace needs `src/c1.mp4 c2.mov c3.mov c4.mp4 c5.mov c6.mov` and `dl/broll`, `dl/music`, `dl/sfx`, `dl/fonts`.
Run `edit/build.py WORKSPACE render SEGMENT` for each segment, then
`edit/mix.py WORKSPACE NAME SEGMENT...` in the order wanted.

## Voice edits
`edit/fixvoice.py` removes 0.2 s of drawn-out sound between "paindi" and "hai" in clip 1, and matches the tone and room noise of
recordings 5 and 6 to the main microphone. It reads 48 kHz mono copies `tr/r1.wav r4.wav r5.wav r6.wav`; run it before `mix.py`.
