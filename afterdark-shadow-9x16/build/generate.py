"""The Shadow (AFTERDARK FILES No. 01): writes index.html. 1080x1920, 30 fps, about 53.5 s.
Account: @nxtlvlafterdark (Instagram). A first-person story: a boy is the only one in town without a shadow; at night
the town's shadows get up and play, and he plays with them for four years, until they tell him why: shadows don't
cast shadows. He is the shadow of a boy who moved away. Tonight the boy came back, with no shadow.
No keyword CTA (there is nothing to DM): it ends on a question and the follow prompt.

python3 build/generate.py      (from the project root, after build/voice.py)

The 3D (assets/js/shadow.js) is a storybook low-poly street at dusk and night. This file writes the cues it reads
(window.CT: phrase times and shot starts), the HTML layer (captions, the case-file cards, the end card) and the GSAP
timeline that drives that layer.
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINES = json.load(open(os.path.join(ROOT, "voice", "lines.json")))["lines"]
WORDS = json.load(open(os.path.join(ROOT, "build", "words.json")))
P = [[(ph["s"], ph["e"]) for ph in ln["phrases"]] for ln in LINES]


def s(i, j=0):
    return P[i][j][0]


def e(i, j=-1):
    return P[i][j][1]


END = round(e(12) + 1.7, 2)
# shot starts, in order (the 3D reads these; each shot runs to the next one's start)
SHOTS = [
    ("hookW", 0.0), ("hookC", s(0, 1) - .1), ("sun", s(1, 0) - .1), ("street", s(1, 1) - .08), ("flash", s(1, 2) - .08),
    ("nothing", s(1, 3) - .1), ("nightW", s(2) - .15), ("getup", s(3, 0) - .1), ("play", s(3, 1) - .1), ("roofs", s(3, 2) - .1),
    ("see", s(4, 0) - .1), ("wave", s(4, 1) - .1), ("smile", s(4, 1) + 1.1), ("years", s(5, 0) - .1), ("ask", s(6, 0) - .15),
    ("quiet", s(7, 0) - .1), ("point", s(7, 1) - .1), ("rule", s(8) - .15), ("twist", s(9, 0) - .1), ("moved", s(10) - .2), ("truck", s(11, 0) - .1),
    ("out", s(11, 1) - .1), ("noshadow", s(11, 2) - .05), ("reunion", e(11) + .45), ("outro", s(12, 0) - .1), ("end", s(12, 1) - .25),
]
CT = {"P": P, "shots": [[k, round(v, 3)] for k, v in SHOTS], "end": END}

# ---------------------------------------------------------------- captions: a few words at a time, key words in amber
HOT = {"shadow", "shadows", "except", "me.", "nothing.", "night,", "up.", "see", "waved", "four", "years.", "quiet.", "ground.",
       "boy.", "boy", "away", "no", "shadow.", "sleep?", "file."}
HOT_LINES = {1: {"shadow.", "except", "me."}, 2: {"nothing."}, 4: {"up."}, 5: {"see", "waved"}, 6: {"four", "years."},
             8: {"quiet.", "ground."}, 10: {"shadow", "lost", "boy."}, 11: {"away"}, 12: {"no", "shadow."}, 13: {"sleep?"}}
BIG_LINE = 9                      # "Shadows don't cast shadows." shown as a title, not a caption


def chunks():
    """One caption per phrase; a long phrase splits in two at a comma or the middle, so every caption stays readable."""
    out = []
    for li, ln in enumerate(LINES, start=1):
        for pi, ph in enumerate(ln["phrases"]):
            ws = [w for w in WORDS if w["line"] == li and w["phrase"] == pi]
            if len(ws) <= 5:
                groups = [ws]
            else:
                cut = next((i + 1 for i, w in enumerate(ws[:-2]) if w["w"].endswith(",") and i >= 1), (len(ws) + 1) // 2)
                groups = [ws[:cut], ws[cut:]]
            for g in groups:
                out.append({"line": li, "ws": [w["w"] for w in g], "s": g[0]["s"], "e": g[-1]["e"]})
    for k, c in enumerate(out):                      # hold each caption until the next one (or a short tail)
        nxt = out[k + 1]["s"] if k + 1 < len(out) else c["e"] + .6
        c["off"] = min(nxt - .02, c["e"] + .6)
    return out


CH = chunks()


def cap_html(k, c):
    hot = HOT_LINES.get(c["line"], set())
    words = []
    for w in c["ws"]:
        cls = ' class="hot"' if w.lower().strip("?!") in hot or w.lower() in hot else ""
        words.append(f"<span{cls}>{html.escape(w)}</span>")
    big = " big" if c["line"] == BIG_LINE else ""
    return f'<div class="cap{big}" id="cap{k}">{" ".join(words)}</div>'


A = []


def add(js):
    A.append("      " + js)


def pop(sel, t, frm="y:30,opacity:0", d=.3, ease="back.out(1.8)"):
    add(f'tl.fromTo("{sel}",{{{frm}}},{{opacity:1,x:0,y:0,scale:1,rotation:0,duration:{d},ease:"{ease}",immediateRender:false}},{t:.3f});')


def out(sel, t, d=.25, props="opacity:0,y:-20"):
    add(f'tl.to("{sel}",{{{props},duration:{d},ease:"power2.in"}},{t:.3f});')


SH = dict(SHOTS)
# captions
for k, c in enumerate(CH):
    if c["line"] == BIG_LINE:
        add(f'tl.fromTo("#cap{k}",{{opacity:0,scale:1.08,filter:"blur(6px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.5,ease:"power2.out",immediateRender:false}},{c["s"] - .08:.3f});')
        add(f'tl.to("#cap{k}",{{opacity:0,duration:.3,ease:"power2.in"}},{min(c["off"], SH["twist"] - .05):.3f});')
        continue
    add(f'tl.fromTo("#cap{k}",{{opacity:0,y:14,scale:.97}},{{opacity:1,y:0,scale:1,duration:.13,ease:"power2.out",immediateRender:false}},{c["s"] - .06:.3f});')
    add(f'tl.set("#cap{k}",{{opacity:0}},{c["off"]:.3f});')

# the case-file card: what he tried, crossed out one by one, then the NOTHING stamp
pop(".tested", SH["sun"] + .05)
for k, key in enumerate(["sun", "street", "flash"]):
    pop(f".tr{k}", SH[key] + .02, frm="x:-24,opacity:0", d=.22)
    add(f'tl.fromTo(".tr{k} .x",{{scale:2.4,opacity:0}},{{scale:1,opacity:1,duration:.18,ease:"back.out(3)",immediateRender:false}},{P[1][k][1] - .12:.3f});')
    add(f'tl.fromTo(".tr{k} .strike",{{scaleX:0}},{{scaleX:1,duration:.2,ease:"power2.out",immediateRender:false}},{P[1][k][1] - .1:.3f});')
add(f'tl.fromTo(".stamp",{{scale:2.2,opacity:0,rotation:-4}},{{scale:1,opacity:1,rotation:-9,duration:.2,ease:"back.out(2.5)",immediateRender:false}},{s(1, 3):.3f});')
out(".tested", SH["nightW"] - .2, d=.3)
# YEAR 1 -> 4 counter over the four seasons
YEARS = [SH["years"] + .1 + k * (SH["ask"] - SH["years"] - .2) / 4 for k in range(4)]
for k, t0 in enumerate(YEARS):
    pop(f".yr{k}", t0, frm="y:40,opacity:0", d=.22, ease="back.out(2.4)")
    if k < 3:
        out(f".yr{k}", YEARS[k + 1] - .06, d=.06, props="opacity:0,y:-30")
out(".yr3", SH["ask"] - .05, d=.2)
# flashback and TONIGHT labels
pop(".lab-ago", SH["moved"] + .1, frm="opacity:0,y:-10", d=.3, ease="power2.out")
out(".lab-ago", SH["truck"] - .1, d=.15)
pop(".lab-tonight", SH["truck"] + .15, frm="opacity:0,y:-10", d=.3, ease="power2.out")
out(".lab-tonight", SH["out"] + .3, d=.3)
# end card
pop("#endc", s(12, 1) - .15, frm="opacity:0,y:40,scale:.94", d=.45, ease="power3.out")
pop(".ec-follow", s(12, 1) + .35, frm="opacity:0,y:16", d=.3)
add(f'tl.fromTo(".ec-dot",{{scale:1}},{{scale:1.6,duration:.25,yoyo:true,repeat:3,ease:"sine.inOut",immediateRender:false}},{s(12, 1) + .6:.3f});')
# the top tag fades out under the end card
out(".top", s(12, 1) - .2, d=.3, props="opacity:0")
add(f"tl.set({{}}, {{}}, {END});")

CAPS = "".join(cap_html(k, c) for k, c in enumerate(CH))
TESTED = (
    '<div class="tested"><span class="mono tl" data-layout-ignore>TESTED FOR A SHADOW</span>'
    + "".join(f'<div class="trow tr{k}"><span class="tn">{n}</span><i class="strike"></i><b class="x">&#10005;</b></div>'
              for k, n in enumerate(["Sunlight", "Streetlights", "Mom&rsquo;s flashlight"]))
    + '<div class="stamp mono">NOTHING</div></div>'
)
YEARS_HTML = "".join(f'<div class="yr yr{k} mono">YEAR <b>{k + 1}</b></div>' for k in range(4))

HTML = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>AFTERDARK FILES No. 01: The Shadow</title>
    <script type="importmap">{{"imports":{{"three":"./assets/vendor/three/three.module.min.js","three/addons/":"./assets/vendor/three/addons/"}}}}</script>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
@font-face {{ font-family: "Manrope"; font-weight: 200 800; src: url("assets/fonts/manrope.ttf"); }}
@font-face {{ font-family: "Serif"; font-style: italic; src: url("assets/fonts/InstrumentSerif-Italic.ttf"); }}
@font-face {{ font-family: "JBMono"; font-weight: 700; src: url("assets/fonts/jbmono-bold.ttf"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0b0e1c; }}
body {{ font-family: "Manrope", sans-serif; color: #fff; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #0b0e1c; }}
.clip {{ position: absolute; inset: 0; }}
#gl {{ width: 1080px; height: 1920px; display: block; }}
.mono {{ font-family: "JBMono", monospace; font-weight: 700; }}
#ui {{ z-index: 5; pointer-events: none; }}
.top {{ position: absolute; left: 0; right: 0; top: 262px; display: flex; justify-content: center; }}
.top span {{ display: flex; align-items: center; gap: 14px; padding: 10px 22px; border-radius: 30px; font-size: 24px; letter-spacing: 6px;
  color: #efe8d2; background: rgba(11,14,28,.55); border: 2px solid rgba(239,232,210,.28); }}
.top b {{ width: 12px; height: 12px; border-radius: 50%; background: #ffb547; box-shadow: 0 0 14px #ffb547; }}
.tested, .yr, .lab, #endc, .stamp, .trow {{ opacity: 0; }}
.tested {{ position: absolute; left: 56px; top: 336px; width: 430px; padding: 18px 22px 22px; border-radius: 10px; background: #f1e7d0; color: #1b1712;
  box-shadow: 0 18px 40px rgba(0,0,0,.45); transform: rotate(-2deg); }}
.tested .tl {{ display: block; font-size: 15px; letter-spacing: 2px; color: #7a6a52; margin-bottom: 10px; }}
.trow {{ position: relative; display: flex; justify-content: space-between; align-items: center; padding: 6px 0; font: 800 36px "Manrope"; letter-spacing: -1px; }}
.trow .strike {{ position: absolute; left: -6px; width: 72%; top: 52%; height: 5px; border-radius: 3px; background: #c63d2f; transform-origin: 0 50%; transform: scaleX(0); }}
.trow .x {{ color: #c63d2f; font-size: 46px; opacity: 0; }}
.stamp {{ position: absolute; right: -26px; bottom: -30px; padding: 6px 16px; border: 5px solid #c63d2f; border-radius: 8px; color: #c63d2f; font-size: 40px;
  letter-spacing: 6px; background: rgba(241,231,208,.9); transform: rotate(-9deg); }}
.yr {{ position: absolute; left: 0; right: 0; top: 360px; text-align: center; font-size: 46px; letter-spacing: 10px; color: #efe8d2;
  text-shadow: 0 4px 24px rgba(0,0,0,.6); }}
.yr b {{ font-size: 120px; color: #ffb547; letter-spacing: 0; display: block; line-height: 1; text-shadow: 0 0 40px rgba(255,181,71,.55); }}
.lab {{ position: absolute; left: 0; right: 0; top: 352px; text-align: center; }}
.lab span {{ display: inline-block; padding: 10px 24px; font-size: 34px; letter-spacing: 8px; color: #1b1712; background: #f1e7d0; border-radius: 6px; }}
.lab-tonight span {{ background: #ffb547; }}
#caps {{ z-index: 6; pointer-events: none; }}
.cap {{ position: absolute; left: 48px; right: 48px; top: 1290px; text-align: center; font: 800 64px/1.12 "Manrope"; letter-spacing: -1.5px;
  color: #fff; opacity: 0; -webkit-text-stroke: 0; text-shadow: 0 0 2px #000, 0 3px 0 rgba(0,0,0,.9), 0 6px 22px rgba(0,0,0,.85); }}
.cap .hot {{ color: #ffb547; }}
.cap.big {{ top: 1180px; font: italic 112px/1.02 "Serif"; letter-spacing: 0; color: #efe8d2; text-shadow: 0 6px 40px rgba(0,0,0,.9); }}
#endc {{ position: absolute; left: 70px; right: 70px; top: 430px; text-align: center; }}
.ec-mark {{ display: inline-flex; align-items: center; gap: 16px; font-size: 34px; letter-spacing: 9px; color: #efe8d2; }}
.ec-dot {{ display: inline-block; width: 18px; height: 18px; border-radius: 50%; background: #ffb547; box-shadow: 0 0 22px #ffb547; }}
.ec-h {{ font: italic 92px/1.05 "Serif"; color: #fff; margin-top: 26px; text-shadow: 0 6px 40px rgba(0,0,0,.8); }}
.ec-follow {{ display: inline-block; margin-top: 34px; padding: 16px 34px; border-radius: 40px; background: #ffb547; color: #14110b; font-size: 34px; letter-spacing: 4px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-fps="30" data-width="1080" data-height="1920">
      <canvas id="gl" class="clip" data-start="0" data-duration="{END}" data-track-index="0"></canvas>
      <div id="ui" class="clip" data-start="0" data-duration="{END}" data-track-index="3" data-layout-allow-overflow>
        <div class="top"><span class="mono"><b></b>AFTERDARK FILES &middot; NO. 01</span></div>
        {TESTED}
        {YEARS_HTML}
        <div class="lab lab-ago"><span class="mono">FOUR YEARS AGO</span></div>
        <div class="lab lab-tonight"><span class="mono">TONIGHT &middot; MAPLE STREET</span></div>
        <div id="endc"><div class="ec-mark mono"><i class="ec-dot"></i>AFTERDARK FILES</div><div class="ec-h">What does your shadow do while you sleep?</div><div class="ec-follow mono">FOLLOW @NXTLVLAFTERDARK</div></div>
      </div>
      <div id="caps" class="clip" data-start="0" data-duration="{END}" data-track-index="4">{CAPS}</div>
      <audio id="mix" src="assets/audio/mix.wav" data-start="0" data-duration="{END}" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      window.CT = {json.dumps(CT)};
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(A)}
      window.__timelines["main"] = tl;
    </script>
    <script type="module" src="assets/js/shadow.js"></script>
  </body>
</html>
"""

open(os.path.join(ROOT, "index.html"), "w").write(HTML)
json.dump(CT, open(os.path.join(ROOT, "build", "cues.json"), "w"), indent=1)
print(f"index.html: {END} s, {len(SHOTS)} shots, {len(CH)} caption chunks")
for k, v in SHOTS:
    print(f"  {v:6.2f}  {k}")
