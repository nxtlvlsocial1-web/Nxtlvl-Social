"""ActEast / ASEAN explainer, talking-head recut v2 (9:16, 174.1 s): writes index.html, plan/edit.json and
plan/sfx_events.json.

Owner (v2): no split screen. Everything full screen: the edit switches between the owner on camera and the animation
from time to time, with proper transitions. The animation always plays whole and uncropped.

Where the owner is on screen: only where the animation is a static map with just its caption, so no visual beat is
lost (the red-X "ASEAN member nahi", the arcs, the prediction cone, the trade route and every 3D shot stay on the
animation). Boundaries sit on the animation's own cuts or on a new element appearing.

Transitions rotate between three moves, each 0.45 s, centred on the cut: a whip pan (both shots slide sideways with a
motion blur), a zoom-through (the outgoing shot pushes in and fades while the incoming one settles from a slight
pull-back) and a slide-up with parallax. While the owner is on screen the animation's own captions are laid over him
(build/captions.py), so the captions never drop out.

The animated video's voice is the same take as the talking-head recording (loudness envelopes correlate 0.90, 20 ms
apart), so both play from 0 in sync.
python3 build/generate.py
"""
import json
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR = 174.1
TD = .45                                        # transition length
# owner on camera: (start, end, caption band top, caption band height) - the band is where the animation's
# caption sits at that moment (lower for the closing cards)
TH = [(0.0, 2.0, 1140, 220), (30.0, 33.0, 1140, 220), (39.7, 41.6, 1140, 220), (65.8, 69.07, 1140, 220),
      (76.0, 79.07, 1140, 220), (116.0, 120.5, 1140, 220), (125.5, 129.33, 1140, 220), (136.5, 141.6, 1140, 220),
      (161.5, 171.3, 1420, 190)]
STYLES = ["whip", "zoom", "slide"]
FULL3D = [(51.83, 59.27), (87.60, 106.13), (112.00, 114.53), (152.37, 156.97)]
JS, SFX = [], []


def tw(sel, t, d, frm, to_, ease="power3.inOut"):
    JS.append(f'tl.fromTo("{sel}", {frm}, {{...{to_}, duration: {d}, ease: "{ease}", immediateRender: false}}, {max(0, t):.3f});')


def st(sel, t, props):
    JS.append(f'tl.set("{sel}", {props}, {max(0, t):.3f});')


# start: the owner on camera from frame 0 (the hook), the animation parked underneath
st("#thw", 0, "{x: 0, y: 0, scale: 1, opacity: 1, zIndex: 2}")
st("#anim", 0, "{zIndex: 1}")
k = 0
for a, b, _, _ in TH:
    seg = b - a
    tw("#thv", a, round(seg + TD, 2), "{scale: 1.10}", "{scale: 1.16}", "none")    # framed in a little (owner's reference: head, shoulders, mic), slow push
    for edge, t in (("in", a), ("out", b)):
        if edge == "in" and a == 0:
            continue
        s = STYLES[k % 3]
        k += 1
        t0 = t - TD / 2
        SFX.append({"kind": "whip" if s == "whip" else ("zoom" if s == "zoom" else "slide"), "t": round(t0 - .05, 3)})
        inc, out = ("#thw", "#anim") if edge == "in" else ("#anim", "#thw")
        st(inc, t0 - .02, "{zIndex: 2}")                   # the incoming shot always on top
        st(out, t0 - .02, "{zIndex: 1}")
        if s == "whip":
            tw(inc, t0, TD, "{x: 1080}", "{x: 0}")
            tw(out, t0, TD, "{x: 0}", "{x: -1080}")
            tw("#blur", t0, TD / 2, "{opacity: 0}", "{opacity: 1}", "power2.in")
            JS.append(f'tl.to("#blur", {{opacity: 0, duration: {TD / 2}, ease: "power2.out"}}, {t0 + TD / 2:.3f});')
        elif s == "zoom":
            tw(out, t0, TD, "{scale: 1, opacity: 1}", "{scale: 1.35, opacity: 0}", "power2.in")
            tw(inc, t0, TD, "{scale: .88, opacity: 0}", "{scale: 1, opacity: 1}", "power3.out")
            st("#flash", t0 + TD * .35, "{opacity: .35}")
            JS.append(f'tl.to("#flash", {{opacity: 0, duration: .25, ease: "power2.out"}}, {t0 + TD * .35 + .01:.3f});')
        else:
            tw(inc, t0, TD, "{y: 1920}", "{y: 0}")
            tw(out, t0, TD, "{y: 0}", "{y: -560}")
        # park whatever left the frame, so the next move starts clean
        st(out, t0 + TD + .01, "{x: 0, y: 0, scale: 1, opacity: 0}" if out == "#thw" else "{x: 0, y: 0, scale: 1, opacity: 1}")
        if inc == "#thw":
            st("#thw", t0 - .01, "{opacity: 1}")
        else:
            st("#anim", t0 - .01, "{opacity: 1}")

# ---------------------------------------------------------------- sound cues on the animation's visible events
# (cues that would fall while the owner is on screen are dropped: nothing on screen to hit)
DIFF = np.load(os.path.join(ROOT, "cache", "fr", "diff15.npy"))


def snap(t):
    i0, i1 = max(0, int((t - .8) * 15)), min(len(DIFF), int((t + .6) * 15))
    rise = DIFF[i0 + 1:i1] - DIFF[i0:i1 - 1]
    return round((i0 + 1 + int(np.argmax(rise)) + 1) / 15, 3)


def on_cam(t):
    return any(a - TD / 2 <= t <= b + TD / 2 for a, b, _, _ in TH)


EXACT = {4.97, 13.40, 16.13, 24.67, 29.23, 39.70, 69.07, 70.93, 79.07, 80.93, 93.17, 129.33, 141.60}
CUES = [("line", 3.6), ("swish", 4.97), ("tick", 7.0), ("swish", 13.40), ("tick", 15.0),
        ("swish", 16.13), ("line", 17.0), ("tick", 19.0), ("tick", 20.0), ("swish", 24.67), ("tick", 26.0),
        ("boom", 29.23), ("tick", 33.0), ("tick", 34.0), ("swish_soft", 42.6), ("tick", 46.0),
        ("tick", 60.0), ("swish_soft", 62.5), ("boom_soft", 69.07), ("swish", 70.93), ("boom_soft", 79.07),
        ("swish", 80.93), ("tick", 83.0), ("tick", 84.0), ("boom_soft", 93.17), ("line", 108.5), ("tick", 124.0),
        ("swish", 129.33), ("tick", 133.3), ("tick", 134.3), ("boom", 141.60), ("tick", 144.5), ("tick", 145.5),
        ("tick", 148.5), ("tick", 158.0), ("tick", 159.0), ("boom_soft", 171.5)]
for kind, t in CUES:
    tt = t if t in EXACT else snap(t)
    if not on_cam(tt):
        SFX.append({"kind": kind, "t": tt})
SFX.append({"kind": "boom", "t": 0.0})                     # the open
for a, b in FULL3D:                                         # into and out of each 3D shot
    SFX.append({"kind": "trans", "t": round(a - .25, 3)})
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
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #anim, #thw {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform-origin: 50% 50%; }}
      #thw {{ overflow: hidden; }}
      #thv {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform-origin: 50% 22%; }}
      #blur {{ position: absolute; inset: 0; opacity: 0; pointer-events: none; backdrop-filter: blur(22px); -webkit-backdrop-filter: blur(22px); }}
      #flash {{ position: absolute; inset: 0; opacity: 0; pointer-events: none; background: #fff; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
      <video id="anim" src="assets/video/anim.mp4" data-start="0" data-duration="{DUR:.2f}" data-media-start="0" data-track-index="1" muted playsinline></video>
      <div id="thw"><video id="thv" src="assets/video/th_full.mp4" data-start="0" data-duration="{DUR:.2f}" data-media-start="0" data-track-index="2" muted playsinline></video></div>
      <div id="blur"></div>
      <div id="flash"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{paused: true}});
      {chr(10).join("      " + j for j in JS).strip()}
      tl.set({{}}, {{}}, {DUR:.2f});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(ROOT, "index.html"), "w").write(html)
json.dump({"dur": DUR, "td": TD, "talking_head": [{"a": a, "b": b, "band_y": y, "band_h": h} for a, b, y, h in TH]},
          open(os.path.join(ROOT, "plan", "edit.json"), "w"), indent=1)
json.dump(SFX, open(os.path.join(ROOT, "plan", "sfx_events.json"), "w"), indent=0)
print(f"wrote index.html ({DUR} s, {len(TH)} on-camera stretches, {k} transitions) and {len(SFX)} sound cues")
