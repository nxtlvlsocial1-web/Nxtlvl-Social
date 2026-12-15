---
workflow: general-video
flow: automation
storyboard: no
message: "The rules here are so strict that you cannot move from one spot to the next without permission"
destination: documentary b-roll (YouTube / landscape edit)
aspect: 1920x1080
language: none (silent; in-world signs in Korean and English)
length: 5.0s (one clip, three quick shots: 1.7 s, 1.7 s, 1.6 s)
angle: story
---

## Intent

One 5-second landscape B-roll clip for a documentary about the Seoul DMZ tour to Dora Observatory. It sits
under the Hindi narration line "Yahan ke rules itne strict the ki bina permission ke hum yahan se wahan
bhi nahi ja sakte the". A tour group walks along the wire, is held at a checkpoint line while the guide
shows the permit, then looks at a North Korean village through the observatory telescopes.

Look (from the owner's reference still): semi-realistic 3D people, night, one warm lamp per shot, cool
blue-grey shadows, desaturated grade. Built in code (Three.js inside HyperFrames) with MakeHuman figures.
No voice, no music, no captions or overlay text: the editor lays the narration and sound over it.

## Shots

1. `0.0-1.7 s` Fence walk. The group walks towards the camera along the chain-link fence and razor wire,
   under a lamp; the camera backs away low in front of them.
2. `1.7-3.4 s` Checkpoint. Over the soldier's shoulder: his palm goes up, the group stops behind the
   정지 STOP barrier, the guide holds up the permit. Slow push in.
3. `3.4-5.0 s` Observatory deck. Visitors bent to the blue telescopes from behind; village lights and a
   red beacon in the dark valley beyond. Slow push in.

## Assets

- assets/mh (MakeHuman figures, CC0 1.0; see assets/mh/CREDITS.md), built by build/mh_pack.py
- assets/fonts/noto-sans-kr-korean-700-normal.woff2 (Noto Sans KR, SIL OFL 1.1)
- assets/fonts/barlow-condensed-latin-700/800-normal.woff2 (Barlow Condensed, SIL OFL 1.1)
- assets/vendor/three (Three.js r181), assets/vendor/gsap.min.js
- No photos, footage or music. The set, lighting and animation are drawn in code.

## Notes

- Illustration, not a reconstruction: distances are compressed, the buildings and signs are stylised, and
  the night setting is a mood choice (the real tour runs in daytime).
- Signs: 지뢰 MINE, 출입통제 RESTRICTED AREA, 촬영금지 NO PHOTOGRAPHY, 정지 STOP, 포토라인 PHOTO LINE.
- No client brand kit; no logo or handle on the footage (clean B-roll).
- Shot boundaries are frame-exact at 30 fps: frames 0-50, 51-101, 102-149.
- The first version (19.2 s, blocky characters) is in git history at commit aca1af8.
