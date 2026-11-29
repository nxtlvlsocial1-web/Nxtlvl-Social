"""NXTLVLSOCIAL.AI "Same prompt, same Claude, five skills" (9:16, under 40 s): writes index.html, plan/sfx_events.json and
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
TG = json.load(open(os.path.join(ROOT, "plan", "targets.json")))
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
T["split"] = wt("only") - .1; T["b1"] = wt("without"); T["made"] = wt("made"); T["fake"] = wt("fake")
T["b2"] = wt("with", after=T["b1"] + 1.0); T["order"] = wt("order"); T["nothing"] = wt("nothing")
T["b3"] = wt("animate"); T["press"] = wt("press"); T["b4"] = wt("design", after=T["b3"]); T["style"] = wt("style")
T["b5"] = wt("canvas"); T["poster"] = wt("poster"); T["b6"] = wt("and", after=T["poster"]); T["b7"] = wt("send")
T["b8"] = wt("comment"); T["kw"] = wt("design", after=T["b8"]); T["end"] = DUR


def shot(f, w, h, url, t0, box=None, red=False):
    d = {"src": f"assets/img/shots/{f}.png", "w": w, "h": h, "url": url, "t0": round(t0, 3), "red": red}
    if box:
        b = TG[box]; d["box"] = {k: round(b[k], 1) for k in ("x", "y", "w", "h")}
    return d


PLAIN = [shot("plain_top", 2560, 1600, "kettlewick, no skills", 0), shot("t_plain_rating", 2560, 2600, "kettlewick, no skills", T["made"] - .55, "t_plain_rating", True),
         shot("t_plain_review", 2560, 2600, "kettlewick, no skills", T["fake"] - .55, "t_plain_review", True)]
SKILLS = [shot("skills_top", 2560, 1600, "kettlewick, five skills", 0), shot("t_skills_order", 2560, 2600, "kettlewick, five skills", T["order"] - .55, "t_skills_order"),
          shot("t_skills_price", 2560, 2600, "kettlewick, five skills", T["nothing"] - .55, "t_skills_price"),
          shot("t_skills_button", 2560, 2600, "kettlewick, five skills", T["b3"] - .1, "t_skills_button"), shot("skills_top", 2560, 1600, "kettlewick, five skills", T["b4"])]
DNA = {"colors": [{"hex": "#F3EADA"}, {"hex": "#E9DCC7"}, {"hex": "#2942AB"}, {"hex": "#261A12"}, {"hex": "#62554A"}],
       "head": "Grenze Gotisch", "body": "Hanken Grotesk", "style": ["parchment", "ledger", "blackletter"], "motion": "300 ms rise, 120 ms press"}
CODE = [{"t": "index.html  (this video)", "c": "#8a83a8"},
        {"t": f'<div id="root" data-composition-id="main" data-duration="{DUR:.1f}" data-fps="30">', "c": "#c9b8ff"},
        {"t": "$ npx hyperframes render", "c": "#ffffff"}, {"t": "done: nxtlvl_claude-designer_reels_9x16.mp4", "c": "#3ddc84"}]

# ------------------------------------------------------------------ headline band, counter
HEADS = [("Same prompt.", "same Claude", 0.0, "", False), ("No skills", "made-up reviews", T["b1"], "", True),
         ("01  Hallmark", "faked nothing", T["b2"], "01", False), ("02  Animate", "every press tuned", T["b3"], "02", False),
         ("03  Design DNA", "a reusable style", T["b4"], "03", False), ("04  Canvas Design", "from Anthropic", T["b5"], "04", False),
         ("05  HyperFrames", "made this video", T["b6"], "05", False), ("Send this", "to that friend", T["b7"], "05", False),
         ("Comment", "DESIGN", T["b8"], "05", False)]
for k, (a, b, t0, n, red) in enumerate(HEADS):
    t1 = HEADS[k + 1][2] if k + 1 < len(HEADS) else DUR + 1
    HTML.append(f'<div class="hd{" on" if k == 0 else ""}" id="hd{k}"><div class="h1">{a}</div><div class="h2"><span{" class=" + chr(34) + "red" + chr(34) if red else ""}>{b}</span></div></div>')
    if k:
        js(f'tl.set("#hd{k}", {{opacity: 1}}, {t0 - .05:.3f});')
        ft(f"#hd{k} .h1", t0 - .05, .4, "{opacity: 0, y: 30, rotationX: -60}", "{opacity: 1, y: 0, rotationX: 0}", "back.out(1.7)")
        ft(f"#hd{k} .h2 span", t0 + .12, .38, "{opacity: 0, scale: .6, rotation: -4}", "{opacity: 1, scale: 1, rotation: 0}", "back.out(2.2)")
        js(f'tl.call(() => {{ document.querySelector("#cnt b").textContent = "{n or "00"}"; }}, null, {t0:.3f});')
        sfx("whoosh", t0 - .15)
    if t1 < DUR:
        to(f"#hd{k}", t1 - .14, .14, "{opacity: 0, y: -18}", "power2.in")
for b in ("b2", "b3", "b4", "b5", "b6"):
    sfx("revbass", T[b] - 1.25); sfx("bass", T[b])

# ------------------------------------------------------------------ labels riding on the 3D scene
LBL = [("tagPlain", "NO SKILLS", "red"), ("tagSkills", "5 SKILLS", "dark"), ("lblMade", "made-up rating", "red"), ("lblFake", "fake review", "red"),
       ("lblFirst", "order form first", "dark"), ("lblNothing", "faked nothing", "dark"), ("lblMove", "press 120 ms, ease-out", "dark"),
       ("lblPoster", "made by the canvas-design skill", "")]
for lid, txt, cls in LBL:
    HTML.append(f'<div class="lbl {cls}" id="{lid}">{txt}</div>')

# ------------------------------------------------------------------ sound
for i in range(12):                                  # the prompt typing in the terminal
    sfx("click", .2 + i * .12)
sfx("whoosh_big", T["split"] - .1); sfx("pop", T["split"] + .1); sfx("pop", T["split"] + .2)
sfx("buzz", T["made"] + .3); sfx("buzz", T["fake"] + .3)
sfx("scan", T["order"] - .3); sfx("chime", T["order"] + .3); sfx("upgrade", T["nothing"] + .3)
for i in range(4):
    sfx("click", T["b3"] + .4 + i * .9)
sfx("swish", T["press"])
for i in range(5):
    sfx("pop", T["b4"] + .25 + i * .1)
sfx("shimmer_soft", T["style"] - .2)
sfx("flip", T["b5"]); sfx("thump", T["b5"] + .6)
sfx("typing_soft", T["b6"] + .2); sfx("notify", T["b6"] + 1.0)
for i in range(4):
    sfx("pop", T["b7"] + .2 + i * .1)

# ------------------------------------------------------------------ live caption: up to three words, each pops in as spoken
EMPH = {"Claude.": VIOLET, "skills.": VIOLET, "4.9": RED, "fake": RED, "review.": RED, "Hallmark,": VIOLET, "nothing.": VIOLET, "Animate": VIOLET,
        "DNA": VIOLET, "Canvas": VIOLET, "Design,": VIOLET, "HyperFrames": VIOLET, "DESIGN,": VIOLET}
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
tc = T["b8"]
ft("#cbox", tc - .05, .45, "{opacity: 0, y: 50, scale: .92}", "{opacity: 1, y: 0, scale: 1}", "back.out(1.8)")
for i, ch in enumerate("DESIGN"):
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
#tagPlain, #tagSkills {{ font-family: Mono; font-size: 26px; letter-spacing: .1em; padding: 8px 16px; }}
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
    <title>NXTLVL Claude designer 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <script type="importmap">{{"imports":{{"three":"./assets/vendor/three/three.module.min.js","three/addons/":"./assets/vendor/three/addons/"}}}}</script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
      <canvas id="gl" width="1080" height="1920" data-layout-allow-overflow></canvas>
      <div id="topfade"></div>
      <div id="bar"><div id="brand"><i><img src="assets/img/logo-mark.svg" alt=""></i>NXTLVLSOCIAL.AI</div><div id="cnt"><b>00</b> / 05</div></div>
      {chr(10).join(HTML)}
      <div id="cbox"><div class="av"><img src="assets/img/logo-mark.svg" alt=""></div><div class="tx">{"".join(f'<span id="ck{i}">{c}</span>' for i, c in enumerate("DESIGN"))}</div><b id="cpost">Post</b></div>
      <div id="endmark">ALL FIVE SKILLS IN YOUR DMS</div>
    </div>
    <script>window.DS = {json.dumps({"T": {k: round(v, 3) for k, v in T.items()}, "plain": PLAIN, "skills": SKILLS, "dna": DNA, "code": CODE, "poster": "assets/img/poster.png"})};</script>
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
