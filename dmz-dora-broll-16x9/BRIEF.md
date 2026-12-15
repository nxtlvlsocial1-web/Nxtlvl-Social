---
workflow: general-video
flow: automation
storyboard: no
message: "The rules here are so strict that you cannot move from one spot to the next without permission"
destination: documentary b-roll (YouTube / landscape edit)
aspect: 1920x1080
language: none (silent; in-world signs in Korean and English)
length: 19.2s (three shots: 6.0 s, 6.2 s, 7.0 s)
angle: story
---

## Intent

Three landscape B-roll shots for a documentary about the Seoul DMZ tour to Dora Observatory. They sit
under the Hindi narration line "Yahan ke rules itne strict the ki bina permission ke hum yahan se wahan
bhi nahi ja sakte the". A tour group is walked along the wire, held at a checkpoint line until their
permit is checked, then looks at a North Korean village through the observatory telescopes.

Stylised 3D built in code (Three.js inside HyperFrames), house blocky character rig. No voice, no music,
no captions or overlay text: the editor lays the narration and sound over it.

## Shots

1. `0.0-6.0 s` Fence walk. Opens on a red MINE sign on the chain-link fence, racks focus to the group
   walking behind the wire (guide with a yellow flag), then lifts over the razor wire to follow them
   towards the observatory on the hill.
2. `6.0-12.2 s` Checkpoint. Low angle: boots arrive at the yellow STOP line, one tourist steps too far.
   Cut to over the soldier's shoulder: palm up, the guide shows the permit, a nod, the barrier lifts,
   the group is waved through.
3. `12.2-19.2 s` Observatory deck. Dolly along the row of blue telescopes into a free eyepiece; through
   the lens, pan across the village and tilt up the flag tower to the flag.

## Assets

- assets/fonts/noto-sans-kr-korean-700-normal.woff2 (Noto Sans KR, SIL OFL 1.1)
- assets/fonts/barlow-condensed-latin-700/800-normal.woff2 (Barlow Condensed, SIL OFL 1.1)
- assets/vendor/three (Three.js r181), assets/vendor/gsap.min.js
- No photos, footage or music. Everything on screen is drawn in code.

## Notes

- Illustration, not a reconstruction: distances are compressed, the buildings and signs are stylised.
- Signs: 지뢰 MINE, 도라전망대 DORA OBSERVATORY, 분단의 끝, 통일의 시작 (End of separation, beginning of
  unification), 출입통제 RESTRICTED AREA, 촬영금지 NO PHOTOGRAPHY, 정지 STOP, 포토라인 PHOTO LINE.
- No client brand kit; no logo or handle on the footage (clean B-roll).
- Clip boundaries are frame-exact at 30 fps: frames 0-179, 180-365, 366-575.
