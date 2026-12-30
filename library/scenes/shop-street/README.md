# Shop street

A drawn list reel, 26.9 seconds, 1080 x 1920, 60 frames a second: "5 reasons people look, then leave." One shop, one
customer for each reason. Each reason is struck out, the shop changes, the customer goes in and a window lights up.
It works without sound or a voice. The words are in `LINES`, the colours in `C`, the people in `FOLK`.

- Watch it: open `street.html` in a browser. `street.html?t=8.6` shows one moment.
- Render a stretch: `node part.cjs FROM_FRAME TO_FRAME 60 OUT.mp4`, then join the stretches with FFmpeg.
- Sound: `node cues.cjs` writes when each foot lands, then `python3 mix.py` places the recordings. The recordings are not in
  git: put the packs named in `library/sources.md` in `snd/oga/<pack>/`.
