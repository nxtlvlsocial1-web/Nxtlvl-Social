"""ActEast / ASEAN explainer v3 (9:16, 174.1 s): writes v3.html and plan/sfx_events_v3.json.

v3 is 3D first, in the style of the client's reference reels: the presenter's face only at three beats (12.6 s in all),
everything else is 3D. Picture layers, bottom to top:
  1. the 3D world master (world3d/: the extruded map, the summit hall with the delegations, the arrival at the summit),
     rendered once into assets/video/world3d.mp4. Black outside its shots, where another layer covers it.
  2. the 3D shots (shots3d/): v2's storm village, rescue and ships (assets/video/s3_*.mp4) and v3's jet and joint drill.
  3. the speaker, shown only at the face beats.
Above: the opening title, red pills on the 3D clips (the world master carries its own pills), captions.
Mostly hard cuts, each with a small scale punch and a breath of air. Times are word times from plan/words.json.
  python3 build/generate_v3.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR = 174.1
WORDS = json.load(open(os.path.join(ROOT, "plan", "words.json")))
CAPS = json.load(open(os.path.join(ROOT, "plan", "captions.json")))
JS, HUD, SFX = [], [], []


def wt(word, after=0.0):
    for w in WORDS:
        if w["t0"] >= after and w["w"].lower().strip('.,?!"').startswith(word.lower()):
            return w["t0"]
    raise SystemExit(f"word not found: {word} after {after}")


def js(s):
    JS.append(s)


def sfx(kind, t, end=None, **kw):
    e = {"kind": kind, "t": round(max(0, t), 3)}
    if end:
        e["end"] = round(end, 3)
    e.update(kw)
    SFX.append(e)


# ---------------------------------------------------------------- the 3D clips: (name, start on the timeline, length shown, file)
CLIPS = [("jet", 0.0, 2.6, "s3_jet"), ("storm", 55.95, 2.05, "s3_storm"), ("street1", 58.0, 2.4, "s3_street1"),
         ("village", 82.3, 1.55, "s3_village"), ("shore", 83.85, 2.1, "s3_shore"), ("palms", 86.9, 3.45, "s3_palms"),
         ("flood", 90.35, 3.5, "s3_flood"), ("street2", 93.85, 2.6, "s3_street2"), ("river", 96.45, 3.8, "s3_river"),
         ("drill", 100.25, 3.15, "s3_drill"), ("cargo", 112.85, 2.8, "s3_cargo"), ("port1", 149.95, 2.55, "s3_port1"),
         ("port2", 152.5, 2.3, "s3_port2"), ("cargo2", 154.8, 2.4, "s3_cargo2")]
FACE = [(15.45, 18.95), (29.45, 32.8), (168.45, DUR)]

for n, a, d, _ in CLIPS:                                       # hard cut in, small punch, cut out
    js(f'tl.set("#f_{n}",{{opacity:1}},{a:.3f});')
    js(f'tl.fromTo("#f_{n} video",{{scale:1.07}},{{scale:1,duration:.5,ease:"power3.out",immediateRender:false}},{a:.3f});')
    js(f'tl.set("#f_{n}",{{opacity:0}},{a + d:.3f});')
for a, b in FACE:
    js(f'tl.set("#sp",{{opacity:1}},{a:.3f});')
    js(f'tl.fromTo("#spv",{{scale:1.1}},{{scale:1.03,duration:.45,ease:"power3.out",immediateRender:false}},{a:.3f});')
    js(f'tl.to("#spv",{{scale:1.07,duration:{b - a - .45:.2f},ease:"none"}},{a + .45:.3f});')
    if b < DUR:
        js(f'tl.set("#sp",{{opacity:0}},{b:.3f});')

# every cut between picture sources gets a breath of air; the world master's own shot changes too
WORLD_SHOTS = []
src = open(os.path.join(ROOT, "world3d", "assets", "js", "world.js")).read()
for m in re.finditer(r'\["([amh]_\w+)", ([\d.]+), ([\d.]+)\]', src):
    WORLD_SHOTS.append((m.group(1), float(m.group(2)), float(m.group(3))))
cuts = sorted({round(x, 2) for x in [a for _, a, _ in WORLD_SHOTS] + [a for _, a, _, _ in CLIPS] + [a for a, _ in FACE]} - {0.0})
for i, t in enumerate(cuts):
    sfx("swish_soft" if i % 3 else "swish", t - .08)

# ---------------------------------------------------------------- opening title (reference style: white, a yellow box behind line 2)
HUD.append('<div class="hud" id="g_title"><div class="tt" id="tt1">WHY THE ASEAN SUMMIT</div><div class="tt box" id="tt2">MATTERS FOR INDIA</div></div>')
js('tl.set("#g_title",{opacity:1},0);')
js('tl.fromTo("#tt1",{opacity:0,y:-30},{opacity:1,y:0,duration:.4,ease:"power3.out",immediateRender:false},.12);')
js('tl.fromTo("#tt2",{opacity:0,scale:.7},{opacity:1,scale:1,duration:.42,ease:"back.out(1.8)",immediateRender:false},.42);')
js('tl.to("#g_title",{opacity:0,duration:.2},2.5);')
sfx("boom_soft", .42)

# ---------------------------------------------------------------- pills on the 3D clips (the world master has its own)
PILLS = [  # text, t0, t1, y, style
    ("PM MODI", 2.95, 5.2, 470, "saff"), ("PHILIPPINES", wt("Philippines", 3), 5.2, 300, "red"),
    ("LIVES + PROPERTY", wt("jaan", 56), 60.4, 470, "red"), ("HEAVY LOSS", wt("loss", 58), 60.4, 330, "white"),
    ("VILLAGES NEAR THE SEA", wt("villages", 82), 85.95, 420, "white"),
    ("03  RESCUE", wt("third", 87), 90.35, 420, "red"),
    ("THROUGH THE FLOOD WATER", wt("paani", 90), 93.85, 420, "white"),
    ("LIVES SAVED", wt("zinda", 93), 96.45, 420, "red"),
    ("MINIMAL DAMAGE", wt("minimal", 97), 100.25, 420, "white"),
    ("JOINT EXERCISES", wt("exercises", 100), 103.4, 420, "red"), ("LEARN FROM ASEAN", wt("seekh", 102), 103.4, 560, "white"),
    ("KEY TRADE ROUTE", wt("trade", 113), 115.65, 420, "red"),
    ("COAST GUARDS", wt("coast", 151), 152.5, 420, "red"), ("SHIPS", wt("ships", 152), 154.8, 560, "white"),
    ("COORDINATION", wt("coordination", 153), 154.8, 420, "red"),
    ("SEAFARERS' SECURITY", wt("seafarers", 154.5), 157.2, 420, "red"),
]
for i, (tx, a, b, y, st) in enumerate(PILLS):
    rot = -2.2 if i % 2 else 1.8
    HUD.append(f'<div class="pl {st}" id="pl{i}" style="top:{y}px">{tx}</div>')
    js(f'tl.fromTo("#pl{i}",{{opacity:0,scale:.55,rotation:{rot + 6}}},{{opacity:1,scale:1,rotation:{rot},duration:.4,ease:"back.out(2)",immediateRender:false}},{a:.3f});')
    js(f'tl.to("#pl{i}",{{opacity:0,scale:.9,duration:.15}},{b - .15:.3f});')
    sfx("tick", a)

# ---------------------------------------------------------------- sound for the world master's own events
for m in re.finditer(r'P[H_]*\("([^"]+)", ([\d.]+), ([\d.]+)', src):
    sfx("tick", float(m.group(2)))
for i in range(11):
    sfx("tick", 6.0 + i * .58, g=-4)                         # the eleven members rise
sfx("boom_soft", 13.7)                                       # India rises
sfx("line", 19.15)                                           # jets on their arcs
sfx("boom", 43.12)                                           # ADOPTED stamp
sfx("amb_wind", 47.6, 55.95, fi=1.0, fo=.3, g=-3)            # the cyclone forms over the Bay
for t in (52.3, 53.0, 54.4, 55.3):
    sfx("boom_soft", t, g=-3)                                # states go red
sfx("line", 63.9)                                            # storm tracks draw
sfx("amb_wind", 73.7, 78.8, fi=.5, fo=.3, g=-6)              # the cyclone under the satellite
sfx("line", 107.85)                                          # the sea lane draws
sfx("boom_soft", 118.3)                                      # China rises
for i in range(9):
    sfx("tick", 125.35 + i * .22, g=-3)                      # the claim dashes
sfx("trans", 143.5)                                          # the Act East arrow
sfx("amb_sea", 157.2, 168.45, fi=1.0, fo=1.0, g=-8)          # the recap over the sea
# the jet and the arrival
sfx("amb_jet", 0.0, 2.75, fi=.05, fo=.25)
sfx("amb_wind", 2.6, 5.2, fi=.2, fo=.3, g=-10)
# the drill: cutters and a helicopter
sfx("amb_bow", 100.25, 103.4, fi=.1, fo=.2)
sfx("amb_heli", 100.25, 103.4, fi=.2, fo=.2)
# v2's ambience under its 3D clips, kept where the same clip plays
v2 = json.load(open(os.path.join(ROOT, "plan", "sfx_events.json")))
KEEP = ("amb_", "thunder", "horn")
for n, a, d, _ in CLIPS:
    if n in ("jet", "drill"):
        continue
    for e in v2:
        if e["kind"].startswith(KEEP) and a - .05 <= e["t"] < a + d:
            e2 = dict(e)
            if "end" in e2:
                e2["end"] = round(min(e2["end"], a + d), 3)
                if e2["end"] - e2["t"] < .3:
                    continue
            SFX.append(e2)
sfx("boom", DUR - 5.4, g=-4)                                 # back to the presenter for the close

# ---------------------------------------------------------------- captions (as v2, lower in the frame)
cap_html = []
for c in CAPS:
    key = set(c["key"])
    lines = "".join("<div>" + " ".join(f'<span id="w{i}">{WORDS[i]["w"]}</span>' for i in ln) + "</div>" for ln in c["lines"])
    cap_html.append(f'<div class="cp" id="c{c["i"]}">{lines}</div>')
    js(f'tl.fromTo("#c{c["i"]}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.14,ease:"power2.out",immediateRender:false}},{c["t0"]:.3f});')
    js(f'tl.set("#c{c["i"]}",{{opacity:0}},{c["t1"]:.3f});')
    for ln in c["lines"]:
        for i in ln:
            col = "#FFD23A" if i in key else "#FFFFFF"
            js(f'tl.to("#w{i}",{{color:"{col}",duration:.09,ease:"none"}},{max(c["t0"], WORDS[i]["t0"] - .03):.3f});')

vids = "".join(f'<div class="layer fw" id="f_{n}"><video src="assets/video/{f}.mp4" data-start="{a:.2f}" data-duration="{d:.2f}" data-media-start="0" '
               f'data-track-index="{i + 3}" muted playsinline></video></div>\n      ' for i, (n, a, d, f) in enumerate(CLIPS))
page = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>ActEast explainer v3 9x16</title>
    <link rel="stylesheet" href="assets/css/style.css" />
    <style>
      #wm, #sp {{ opacity: 1; }}
      #sp {{ opacity: 0; }}
      .cp {{ top: 1330px; font-size: 62px; color: rgba(255,255,255,.6); text-shadow: 0 4px 14px rgba(0,0,0,.75), 0 0 2px rgba(0,0,0,.9); }}
      #caps::before {{ content: ""; position: absolute; left: 0; right: 0; top: 1230px; height: 420px; background: linear-gradient(rgba(0,0,0,0), rgba(0,0,0,.32) 45%, rgba(0,0,0,0)); }}
      .hud {{ position: absolute; inset: 0; pointer-events: none; opacity: 0; }}
      #g_title {{ text-align: center; }}
      .tt {{ position: absolute; left: 0; right: 0; font: 800 104px/1 "Barlow Condensed"; letter-spacing: .01em; color: #fff; text-shadow: 0 6px 20px rgba(0,0,0,.55); }}
      #tt1 {{ top: 250px; }}
      #tt2 {{ top: 372px; margin: 0 auto; width: max-content; padding: 10px 34px 14px; white-space: nowrap; transform-origin: 50% 50%; background: #FFD23A; color: #111; text-shadow: none; border-radius: 10px; }}
      .pl {{ position: absolute; left: 0; right: 0; margin: 0 auto; width: max-content; white-space: nowrap; opacity: 0; padding: 14px 40px 16px; border-radius: 26px;
             font: 800 80px/1 "Barlow Condensed"; letter-spacing: .02em; color: #fff; border: 6px solid rgba(255,255,255,.92);
             background: linear-gradient(#f2403a, #c81f1b); box-shadow: 0 12px 26px rgba(0,0,0,.45); }}
      .pl.white {{ background: linear-gradient(#fff, #e9edf2); color: #d8231f; border-color: #f2403a; font-size: 64px; }}
      .pl.saff {{ background: linear-gradient(#ffae4a, #f08a1a); }}
    </style>
    <script src="assets/vendor/gsap.min.js"></script>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
      <div class="layer" id="wm"><video id="wmv" src="assets/video/world3d.mp4" data-start="0" data-duration="{DUR:.2f}" data-media-start="0" data-track-index="2" muted playsinline></video></div>
      {vids}<div class="layer" id="sp"><video id="spv" src="assets/video/speaker.mp4" data-start="0" data-duration="{DUR:.2f}" data-media-start="0" data-track-index="1" muted playsinline></video></div>
      <div id="vig"></div>
      <div id="grain"></div>
      {chr(10).join("      " + h for h in HUD).strip()}
      <div id="caps">{"".join(cap_html)}</div>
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
open(os.path.join(ROOT, "v3.html"), "w").write(page)
SFX.sort(key=lambda e: e["t"])
json.dump(SFX, open(os.path.join(ROOT, "plan", "sfx_events_v3.json"), "w"), indent=0)
print(f"wrote v3.html ({DUR} s, {len(CLIPS)} clips, {len(PILLS)} pills, face {sum(b - a for a, b in FACE):.1f} s) and {len(SFX)} sound cues")
