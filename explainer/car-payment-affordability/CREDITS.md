# Car payment vs affordability reel

`car-payment-affordability-reel.mp4`: 1080x1920, 30 fps, 60.6 s.

- Scenario 1 ($60,000): the presenter's two clips, in upload order, with her own unaltered speech.
- Scenarios 2-5: the same two clips repeat with their original speech. The original figures are replaced by figures recorded separately by the user, played behind full-screen numbers and matched in tone and level (`edit/match.py`). No synthetic voice, lip sync or B-roll.
- Call to action: a still frame from her second clip.
- Music: Mixkit track 745. SFX: Mixkit 3005, 2357, 951. Free licences: https://mixkit.co/license/
- Fonts: Bebas Neue, Inter (SIL OFL).

Rebuild: `edit/match.py`, `edit/tighten.py`, `edit/build.py`, then `edit/mix.py`, with `src/`, `dl/`, `num.json` and `BebasNeue.ttf` one level above `edit/`.
