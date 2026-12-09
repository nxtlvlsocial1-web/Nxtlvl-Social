"""ActEast / ASEAN explainer, talking-head recut (9:16, 174.1 s): writes index.html and plan/sfx_events.json.

Owner's brief: drop the animated video's song and sound effects, make it a talking-head video with the owner's
recording; split screen whenever the animation is 2D, the animation full screen whenever it is 3D; new sound effects
from free sources that don't sound like stock AI filler.

Layout. Split: the whole animation, uncropped (owner: "fit without missing any details"), scaled into the top panel
(1080 x 1240, so 697 px wide, centred on the map's deep navy); the talking head in the bottom panel (1080 x 680).
Full: the animation at 1080 x 1920, the talking head slid away. The switch is one move: the animation grows to full
frame while the talking head slides down, and back.

Timing. The animated video's voice is the same take as the talking-head recording (loudness envelopes correlate
0.90, 20 ms apart), so both play from 0 in sync. 3D sections found by scene cuts (scdet) and checked by eye on a
1-frame-per-second sheet.
python3 build/generate.py
"""
import json
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR = 174.1
PANEL = 1240                                   # animation panel height in split; talking head gets the rest
S = PANEL / 1920                               # animation scale in split (whole frame, no crop)
NAVY = "#0e1c33"
YELLOW = "#f5c518"                             # the animation's own title yellow
# 3D sections -> full screen. 93.17-95.03 is the animation's own full-bleed "3 RESCUE" number card between two 3D
# shots; it stays full screen rather than flicking to split for 1.9 s.
FULL = [(51.83, 59.27), (87.60, 106.13), (112.00, 114.53), (152.37, 156.97)]
JS, SFX = [], []

# ---------------------------------------------------------------- layout switches
for a, b in FULL:
    JS.append(f'tl.to("#anim", {{scale: 1, duration: .5, ease: "power3.inOut"}}, {a - .3:.3f});')
    JS.append(f'tl.to("#th", {{y: {1920 - PANEL}, duration: .5, ease: "power3.inOut"}}, {a - .3:.3f});')
    JS.append(f'tl.to("#rule", {{scaleX: 0, duration: .3, ease: "power2.in"}}, {a - .3:.3f});')
    JS.append(f'tl.to("#anim", {{scale: {S:.5f}, duration: .5, ease: "power3.inOut"}}, {b - .15:.3f});')
    JS.append(f'tl.to("#th", {{y: 0, duration: .5, ease: "power3.inOut"}}, {b - .15:.3f});')
    JS.append(f'tl.to("#rule", {{scaleX: 1, duration: .4, ease: "power2.out"}}, {b + .1:.3f});')

# ---------------------------------------------------------------- sound design: each cue sits on a visible event.
# Times marked exact come from scene cuts; the rest were read off the 1 fps sheet and are snapped to the frame where
# the picture changes most within -0.8 / +0.6 s (cache/fr/diff15.npy, 15 fps frame differences).
DIFF = np.load(os.path.join(ROOT, "cache", "fr", "diff15.npy"))


def snap(t):
    i0, i1 = max(0, int((t - .8) * 15)), min(len(DIFF), int((t + .6) * 15))
    rise = DIFF[i0 + 1:i1] - DIFF[i0:i1 - 1]
    return round((i0 + 1 + int(np.argmax(rise)) + 1) / 15, 3)


EXACT = {4.97, 13.40, 16.13, 24.67, 29.23, 39.70, 69.07, 70.93, 79.07, 80.93, 93.17, 129.33, 141.60}
CUES = [("boom", 0.0), ("line", 3.6), ("swish", 4.97), ("tick", 7.0), ("swish", 13.40), ("tick", 15.0),
        ("swish", 16.13), ("line", 17.0), ("tick", 19.0), ("tick", 20.0), ("swish", 24.67), ("tick", 26.0),
        ("boom", 29.23), ("tick", 33.0), ("tick", 34.0), ("swish", 39.70), ("swish_soft", 42.6), ("tick", 46.0),
        ("tick", 60.0), ("swish_soft", 62.5), ("boom_soft", 69.07), ("swish", 70.93), ("boom_soft", 79.07),
        ("swish", 80.93), ("tick", 83.0), ("tick", 84.0), ("boom_soft", 93.17), ("line", 108.5), ("tick", 115.2),
        ("swish_soft", 121.0), ("tick", 124.0), ("swish", 129.33), ("tick", 133.3), ("tick", 134.3),
        ("boom", 141.60), ("tick", 144.5), ("tick", 145.5), ("tick", 148.5), ("tick", 158.0), ("tick", 159.0),
        ("boom_soft", 172.0)]
for kind, t in CUES:
    SFX.append({"kind": kind, "t": t if (t in EXACT or t == 0) else snap(t)})
for a, b in FULL:                              # the layout move itself, and the way back
    SFX.append({"kind": "trans", "t": round(a - .3, 3)})
    SFX.append({"kind": "trans_back", "t": round(b - .15, 3)})
# real ambience under the 3D shots, faded in and out with the layout
AMB = [("amb_wind", 51.83, 59.27), ("amb_rain", 51.83, 59.27), ("amb_flood", 52.3, 59.27),
       ("amb_rain", 87.60, 106.13), ("amb_boat", 88.0, 93.17), ("amb_boat", 95.03, 106.13),
       ("amb_sea", 112.00, 114.53), ("amb_sea", 152.37, 156.97)]
for kind, a, b in AMB:
    SFX.append({"kind": kind, "t": a, "end": b})
SFX.append({"kind": "horn", "t": 112.4})
SFX.sort(key=lambda e: e["t"])

html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>ActEast talking head 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {NAVY}; }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {NAVY}; }}
      #anim {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform-origin: 50% 0; }}
      #th {{ position: absolute; left: 0; top: {PANEL}px; width: 1080px; height: {1920 - PANEL}px; overflow: hidden; }}
      #thv {{ position: absolute; left: 0; top: 0; width: 1080px; height: {1920 - PANEL}px; }}
      #rule {{ position: absolute; left: 0; top: {PANEL - 3}px; width: 1080px; height: 6px; background: {YELLOW}; transform-origin: 50% 50%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
      <video id="anim" src="assets/video/anim.mp4" data-start="0" data-duration="{DUR:.2f}" data-media-start="0" data-track-index="1" muted playsinline></video>
      <div id="th"><video id="thv" src="assets/video/th.mp4" data-start="0" data-duration="{DUR:.2f}" data-media-start="0" data-track-index="2" muted playsinline></video></div>
      <div id="rule"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{paused: true}});
      tl.set("#anim", {{scale: {S:.5f}}}, 0);
      {chr(10).join("      " + j for j in JS).strip()}
      tl.set({{}}, {{}}, {DUR:.2f});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(ROOT, "index.html"), "w").write(html)
json.dump(SFX, open(os.path.join(ROOT, "plan", "sfx_events.json"), "w"), indent=0)
print(f"wrote index.html ({DUR} s, {len(FULL)} full-screen sections) and {len(SFX)} sound cues")
