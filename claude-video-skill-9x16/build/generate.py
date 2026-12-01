"""NXTLVLSOCIAL.AI "This Claude skill makes unlimited videos" (9:16, ~27 s): writes index.html, plan/sfx_events.json and
plan/edit.json.

A real before/after: one identical prompt ("Build a landing page for Kettlewick, a small-batch coffee subscription. One HTML
file, no external images.") was run twice, once with no skills (demo/plain) and once with Hallmark + Animate (demo/skills).
Canvas Design made the poster (demo/poster), Design DNA extracted the skills page's style (demo/dna/design-dna.json), and
HyperFrames renders this video. What the no-skills page invented (a 4.9 / 5 rating from 2,300+ subscribers, a testimonial
from "Maya R.") and what the skills page refused to fake ("price to come") are framed on the real screenshots.
3D stage: assets/js/scene.js. Voice: Kokoro af_heart (build/vo_kok.py). python3 build/generate.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = []
for w in json.load(open(os.path.join(ROOT, "plan", "words.json"))):
    if W and w["w"][:1] in ".,-" and W[-1]["line"] == w["line"]:
        W[-1]["w"] += w["w"]; W[-1]["t1"] = w["t1"]
    else:
        W.append(dict(w))

JS, SFX, HTML = [], [], []
INK, VIOLET, PAPER, RED = "#140a2e", "#6516c7", "#f4f2f8", "#e5484d"


def js(s):
    JS.append(s)


def sfx(kind, t):
    SFX.append({"type": kind, "t": round(max(0, t), 3)})


def ft(sel, t, d, frm, to_, ease="power3.out"):
    js(f'tl.fromTo("{sel}", {frm}, {{...{to_}, duration: {d}, ease: "{ease}", immediateRender: false}}, {max(0, t):.3f});')


def to(sel, t, d, props, ease="power2.out"):
    js(f'tl.to("{sel}", {{...{props}, duration: {d}, ease: "{ease}"}}, {max(0, t):.3f});')


def st(sel, t, props):
    js(f'tl.set("{sel}", {props}, {max(0, t):.3f});')


def key(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def wt(words, n=0, after=0.0):
    words = words if isinstance(words, (list, tuple)) else [words]
    hits = [w for w in W if w["t0"] >= after and any(key(w["w"]).startswith(x) for x in words)]
    if not hits:
        raise SystemExit(f"none of {words} after {after}")
    return hits[min(n, len(hits) - 1)]["t0"]


END = max(w["t1"] for w in W)
DUR = round(END + 1.5, 2)
T = {}
T["unl"] = wt("unlimited"); T["style"] = wt("style"); T["b1"] = wt("and", after=3.4); T["honest"] = wt("honestly"); T["itis"] = wt("it", after=T["honest"])
T["b2"] = wt("our"); T["b3"] = wt("so"); T["hyper"] = wt("hyperframes"); T["b4"] = wt("now"); T["ask"] = wt("ask"); T["whole"] = wt("whole")
T["s1"] = wt("script"); T["s2"] = wt("scenes"); T["s3"] = wt("captions"); T["s4"] = wt("render"); T["b5"] = wt("no", after=T["s4"]); T["chat"] = wt("chat")
T["b6"] = wt("comment"); T["kw"] = wt("video", after=T["b6"]); T["end"] = DUR
REELS = [f"assets/img/reels/r{i}.jpg" for i in range(16)]
SEQ = [f"assets/img/seq/f{i:03d}.jpg" for i in range(1, 46)]

# ------------------------------------------------------------------ headline band
HEADS = [("This Claude skill", "unlimited videos", 0.0, False), ("Making one?", "really hard", T["b1"], True), ("One reel:", "500+ animations", T["b2"], False),
         ("One free skill:", "HyperFrames", T["b3"], False), ("Now I just", "ask Claude", T["b4"], False), ("No editing.", "just one chat", T["b5"], False),
         ("Comment", "VIDEO", T["b6"], False)]
for k, (a, b, t0, red) in enumerate(HEADS):
    t1 = HEADS[k + 1][2] if k + 1 < len(HEADS) else DUR + 1
    HTML.append(f'<div class="hd{" on" if k == 0 else ""}" id="hd{k}"><div class="h1">{a}</div><div class="h2"><span{" class=" + chr(34) + "red" + chr(34) if red else ""}>{b}</span></div></div>')
    if k:
        js(f'tl.set("#hd{k}", {{opacity: 1}}, {t0 - .05:.3f});')
        ft(f"#hd{k} .h1", t0 - .05, .4, "{opacity: 0, y: 30, rotationX: -60}", "{opacity: 1, y: 0, rotationX: 0}", "back.out(1.7)")
        ft(f"#hd{k} .h2 span", (T["hyper"] if b == "HyperFrames" else t0 + .12), .38, "{opacity: 0, scale: .6, rotation: -4}", "{opacity: 1, scale: 1, rotation: 0}", "back.out(2.2)")   # the name lands with the flip
        sfx("whoosh", t0 - .15)
    if t1 < DUR:
        to(f"#hd{k}", t1 - .14, .14, "{opacity: 0, y: -18}", "power2.in")

# ------------------------------------------------------------------ labels on the 3D scene
HTML.append('<div class="lbl big" id="lbl500"><b id="n500">0</b><span>timed animations in one 48-second reel</span></div>')
HTML.append('<div class="lbl dark" id="lblStars">free · 93k GitHub stars</div>')
HTML.append('<div class="lbl dark" id="lblChat">one chat</div>')
js(f'const N5 = {{v: 0}}; tl.to(N5, {{v: 506, duration: 1.1, ease: "power2.out", onUpdate: () => {{ document.getElementById("n500").textContent = Math.round(N5.v); }}}}, {T["b2"] + .25:.3f});')

# ------------------------------------------------------------------ sound
sfx("whoosh_big", 0.0)
for i in range(8):
    sfx("pop", .1 + i * .05)
sfx("shimmer", T["unl"]); sfx("swish", T["style"] - .1); sfx("swish", T["style"] + .2)
sfx("thump", T["b1"])
for i in range(10):
    sfx("tick", T["b1"] + .35 + i * .2)
sfx("revbass", T["itis"] - 1.2); sfx("impact", T["itis"])
sfx("upgrade", T["b2"] + .3)
for i in range(6):
    sfx("coin", T["b2"] + .4 + i * .12)
sfx("whoosh_big", T["b3"]); sfx("flip", T["hyper"] - .45); sfx("bass", T["hyper"]); sfx("shimmer_soft", T["hyper"] + .1)
for i in range(12):
    sfx("click", T["b4"] + .25 + i * .11)
for x in ("s1", "s2", "s3", "s4"):
    sfx("chime_soft", T[x])
sfx("pop", T["whole"])
sfx("buzz", T["b5"] + .4); sfx("impact_soft", T["chat"] - .05); sfx("swish", T["chat"] + .1)

# ------------------------------------------------------------------ live caption: up to three words, each pops in as spoken
EMPH = {"unlimited": VIOLET, "style.": VIOLET, "hard.": RED, "500": VIOLET, "HyperFrames.": VIOLET, "whole": VIOLET, "render.": VIOLET, "editing.": RED,
        "chat.": VIOLET, "VIDEO,": VIOLET}
groups, cur = [], []
for w in W:
    if cur and (len(cur) == 3 or cur[-1]["line"] != w["line"] or cur[-1]["w"][-1:] in ".:?," or w["t0"] - cur[-1]["t1"] > .35):
        groups.append(cur); cur = []
    cur.append(w)
groups.append(cur)
for k, g in enumerate(groups):
    nxt = groups[k + 1][0]["t0"] if k + 1 < len(groups) else g[-1]["t1"] + .4
    nxt = min(nxt, g[-1]["t1"] + .5)
    spans = "".join(f'<span class="cw" id="cw{k}_{j}"{" style=" + chr(34) + "color:" + EMPH[w["w"]] + chr(34) if w["w"] in EMPH else ""}>{w["w"]}</span>' for j, w in enumerate(g))
    HTML.append(f'<div class="cap" id="cp{k}">{spans}</div>')
    st(f"#cp{k}", g[0]["t0"] - .08, "{opacity: 1}")
    for j, w in enumerate(g):
        ft(f"#cw{k}_{j}", w["t0"] - .07, .22, "{opacity: 0, scale: .6, y: 18}", "{opacity: 1, scale: 1, y: 0}", "back.out(2.5)")
        col = EMPH.get(w["w"], INK)
        chip = RED if col == RED else VIOLET
        st(f"#cw{k}_{j}", w["t0"] - .02, f'{{backgroundColor: "{chip}", color: "#ffffff"}}')
        end = g[j + 1]["t0"] - .02 if j + 1 < len(g) else nxt - .08
        st(f"#cw{k}_{j}", end, f'{{backgroundColor: "rgba(101,22,199,0)", color: "{col}"}}')
    to(f"#cp{k}", nxt - .08, .08, "{opacity: 0}", "none")

# ------------------------------------------------------------------ CTA: the comment box
tc = T["b6"]
ft("#cbox", tc - .05, .45, "{opacity: 0, y: 50, scale: .92}", "{opacity: 1, y: 0, scale: 1}", "back.out(1.8)")
for i, ch in enumerate("VIDEO"):
    ft(f"#ck{i}", T["kw"] - .15 + i * .05, .04, "{opacity: 0}", "{opacity: 1}", "none")
    sfx("click", T["kw"] - .15 + i * .05)
ft("#cpost", T["kw"] + .3, .25, "{color: '#8a8299'}", f"{{color: '{VIOLET}'}}", "power2.out")
ft("#endmark", T["kw"] + .3, .5, "{opacity: 0, y: 20}", "{opacity: 1, y: 0}", "back.out(1.6)")
sfx("impact_soft", T["kw"] + .45); sfx("shimmer_soft", T["kw"] + .5)

CSS = f"""
@font-face {{ font-family: Mont; font-weight: 100 900; src: url("assets/fonts/montserrat.ttf"); }}
@font-face {{ font-family: Mono; font-weight: 700; src: url("assets/fonts/JetBrainsMono-Bold.ttf"); }}
@font-face {{ font-family: Inter; font-weight: 600; src: url("assets/fonts/inter-latin-600-normal.woff2"); }}
@font-face {{ font-family: Inter; font-weight: 700; src: url("assets/fonts/inter-latin-700-normal.woff2"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {PAPER}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; font-family: Mont; font-weight: 800; color: {INK}; background: {PAPER}; }}
#gl {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
#topfade {{ position: absolute; left: 0; right: 0; top: 0; height: 500px; background: linear-gradient({PAPER} 72%, rgba(244,242,248,0)); }}
#bar {{ position: absolute; left: 64px; right: 64px; top: 252px; display: flex; justify-content: space-between; align-items: center; }}
#brand {{ display: flex; align-items: center; gap: 14px; font-family: Mono; font-size: 24px; letter-spacing: .14em; color: {INK}; }}
#brand i {{ width: 46px; height: 46px; border-radius: 13px; background: {INK}; display: grid; place-items: center; }}
#brand i img {{ width: 34px; height: 34px; }}
#cnt {{ font-family: Mono; font-size: 24px; letter-spacing: .14em; color: rgba(20,10,46,.55); }} #cnt b {{ color: {VIOLET}; }}
.hd {{ position: absolute; left: 40px; right: 40px; top: 318px; text-align: center; opacity: 0; perspective: 900px; }}
.hd.on {{ opacity: 1; }} .hd .h1, .hd .h2 span {{ opacity: 0; }} .hd.on .h1, .hd.on .h2 span {{ opacity: 1; }}
.h1 {{ font-size: 62px; line-height: 1.08; letter-spacing: -.035em; white-space: nowrap; transform-origin: 50% 100%; }}
.h2 {{ margin-top: 8px; }}
.h2 span {{ display: inline-block; font-size: 50px; letter-spacing: -.02em; line-height: 1.15; padding: 4px 22px 8px; border-radius: 14px; background: {VIOLET}; color: #fff; white-space: nowrap; }}
.h2 span.red {{ background: {RED}; }}
.lbl {{ position: absolute; left: 0; top: 0; opacity: 0; white-space: nowrap; font-family: Inter; font-weight: 700; font-size: 34px; padding: 10px 22px; border-radius: 16px;
  background: #fff; color: {INK}; box-shadow: 0 10px 26px rgba(40,20,90,.16), 0 0 0 2px rgba(101,22,199,.2); }}
.lbl.dark {{ background: {INK}; color: #fff; }} .lbl.red {{ background: {RED}; color: #fff; box-shadow: 0 10px 26px rgba(150,20,30,.25); }}
.lbl.big {{ background: transparent; box-shadow: none; text-align: center; }} .lbl.big b {{ display: block; font-family: Mont; font-weight: 800; font-size: 170px; line-height: 1; letter-spacing: -.04em; color: {VIOLET}; }}
.lbl.big span {{ display: block; font-size: 32px; color: {INK}; margin-top: 8px; }}
.cap {{ position: absolute; left: 50px; right: 50px; top: 1440px; text-align: center; font-family: Inter; font-weight: 700; font-size: 56px; opacity: 0; letter-spacing: -.01em; line-height: 1.2; color: {INK}; }}
.cw {{ display: inline-block; padding: 2px 12px; margin: 0 2px; border-radius: 14px; opacity: 0; transform-origin: 50% 80%; }}
#cbox {{ position: absolute; left: 90px; right: 90px; top: 640px; height: 132px; border-radius: 66px; opacity: 0; display: flex; align-items: center; gap: 24px;
  padding: 0 38px 0 26px; background: #fff; color: {INK}; box-shadow: 0 30px 80px rgba(40,20,90,.22), 0 0 0 3px {VIOLET}; }}
#cbox .av {{ width: 80px; height: 80px; border-radius: 50%; background: {INK}; display: grid; place-items: center; flex: none; }} #cbox .av img {{ width: 54px; }}
#cbox .tx {{ flex: 1; font-size: 54px; letter-spacing: .03em; }} #cbox .tx span {{ opacity: 0; }}
#cpost {{ font-size: 36px; color: #8a8299; }}
#endmark {{ position: absolute; left: 0; right: 0; top: 820px; text-align: center; font-family: Mono; font-size: 30px; letter-spacing: .18em; color: rgba(20,10,46,.7); opacity: 0; }}
"""
html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>NXTLVL Claude video skill 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <script type="importmap">{{"imports":{{"three":"./assets/vendor/three/three.module.min.js","three/addons/":"./assets/vendor/three/addons/"}}}}</script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
      <canvas id="gl" width="1080" height="1920" data-layout-allow-overflow></canvas>
      <div id="topfade"></div>
      <div id="bar"><div id="brand"><i><img src="assets/img/logo-mark.svg" alt=""></i>NXTLVLSOCIAL.AI</div></div>
      {chr(10).join(HTML)}
      <div id="cbox"><div class="av"><img src="assets/img/logo-mark.svg" alt=""></div><div class="tx">{"".join(f'<span id="ck{i}">{c}</span>' for i, c in enumerate("VIDEO"))}</div><b id="cpost">Post</b></div>
      <div id="endmark">THE SKILL + SETUP IN YOUR DMS</div>
    </div>
    <script>window.VS = {json.dumps({"T": {k: round(v, 3) for k, v in T.items()}, "reels": REELS, "seq": SEQ})};</script>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{paused: true}});
      {chr(10).join("      " + j for j in JS).strip()}
      tl.set({{}}, {{}}, {DUR:.2f});
      window.__timelines["main"] = tl;
    </script>
    <script type="module" src="assets/js/scene.js"></script>
  </body>
</html>
"""
open(os.path.join(ROOT, "index.html"), "w").write(html)
SFX.sort(key=lambda e: e["t"])
json.dump(SFX, open(os.path.join(ROOT, "plan", "sfx_events.json"), "w"), indent=0)
json.dump({"dur": DUR}, open(os.path.join(ROOT, "plan", "edit.json"), "w"), indent=1)
print(f"wrote index.html: {DUR:.2f} s, {len(JS)} timeline lines, {len(SFX)} sfx, {len(groups)} caption groups")
print({k: round(v, 2) for k, v in T.items()})
