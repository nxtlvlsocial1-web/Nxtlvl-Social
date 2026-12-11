"""SST "Become a part of SST" (9:16, 35-40 s): writes index.html, plan/sfx_events.json, plan/edit.json.

From the client brief (brief/brief.pdf): a brand introduction and open invitation. Confident, aspirational, inclusive,
credible; premium, not loud. SST red, blue, white and deep navy; bold sans (Montserrat), one main message per screen;
sharp cuts; the official logo exactly as supplied (on a white card, never redrawn or recoloured). Sentence-case English
subtitles with only the brief's key phrases highlighted. No services, numbers, data screens or claims are shown.
Graphics are restrained: the logo's red/blue diagonal appears only as a quick wipe at the three section changes.
Footage: Pexels (plan/footage.json), cut and graded by build/prep.py.
python3 build/prep.py && python3 build/generate.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(ROOT, "plan", "words.json")))
E = json.load(open(os.path.join(ROOT, "plan", "edl.json")))
DUR, CARD = E["dur"], E["card"]
LW = {}
for w in W:
    LW.setdefault(w["line"], []).append(w)
start = {k: v[0]["t0"] for k, v in LW.items()}
endl = {k: v[-1]["t1"] for k, v in LW.items()}
SENT = json.load(open(os.path.join(ROOT, "plan", "sentences.json")))
JS, SFX, HTML = [], [], []
RED, BLUE, NAVY, INK, WHITE = "#e3141b", "#2b3d9e", "#0a1433", "#04070f", "#ffffff"


def js(s):
    JS.append(s)


def sfx(kind, t):
    SFX.append({"type": kind, "t": round(max(0, t), 3)})


def ft(sel, t, d, frm, to_, ease="power3.out"):
    js(f'tl.fromTo("{sel}", {frm}, {{...{to_}, duration: {d}, ease: "{ease}", immediateRender: false}}, {max(0, t):.3f});')


def to(sel, t, d, props, ease="power2.out"):
    js(f'tl.to("{sel}", {{...{props}, duration: {d}, ease: "{ease}"}}, {max(0, t):.3f});')


def wt(line, word, nth=1):
    hits = [w["t0"] for w in LW[line] if re.sub(r"[^a-z]", "", w["w"].lower()).startswith(word)]
    if len(hits) < nth:
        raise SystemExit(f"{word} x{nth} not in {line}")
    return hits[nth - 1]


# sentence ids (build/relabel.py): j00 hook, j01 intro, j02 who can connect, j03-j04 invitation, j05-j06 CTA
B2, B3, B4 = start["j01"], start["j02"], start["j03"]

# ------------------------------------------------------------------ footage: hard cuts (the brief: sharp transitions), each
# shot on its own track with a slow push; only the last shot dissolves into the end card
vids = []
for k, s in enumerate(E["shots"]):
    vids.append(f'<video class="shot" id="{s["id"]}" src="assets/video/{s["id"]}.mp4" data-start="{s["t"]:.3f}" data-duration="{s["d"]:.3f}" '
                f'data-media-start="0" data-track-index="{k + 1}" muted playsinline></video>')
    js(f'tl.set("#{s["id"]}", {{opacity: 1}}, {s["t"]:.3f});')
    push = 1.08 if k < 4 else 1.05                     # the hook's close-ups push in a little harder
    js(f'tl.fromTo("#{s["id"]}", {{scale: 1.0}}, {{scale: {push}, duration: {s["d"]:.2f}, ease: "none", immediateRender: false}}, {s["t"]:.3f});')
# cut sound: a soft swish on the hook's cuts, nothing on the montage cuts (the music carries them)
for s in E["shots"][1:4]:
    sfx("swish", s["t"] - .04)

# ------------------------------------------------------------------ section wipes: the logo's red/blue diagonal crosses the
# frame once at each section change (3 in the whole film), under the text
HTML.append('<div class="wipe" id="wp"><i class="r"></i><i class="b"></i></div>')
js('tl.set("#wp", {xPercent: -130}, 0);')
for t in (B2 - .18, B3 - .18, B4 - .18):
    ft("#wp", t, .42, "{xPercent: -130}", "{xPercent: 130}", "power2.inOut")
    sfx("whoosh", t + .02)

# ------------------------------------------------------------------ on-screen text, one message per screen
# HOOK: the name from frame 0 (the thumbnail), then "A world of possibilities."
HTML.append('<div class="hd" id="h0"><div class="kick">SPORTS SCIENCE TECHNOLOGY</div><i class="bar"></i>'
            '<div class="big">A world of<br>possibilities.</div></div>')
js('tl.set("#h0", {opacity: 1}, 0); tl.set("#h0 .big", {opacity: 0, y: 24}, 0);')
ft("#h0 .bar", 0.0, .9, "{scaleX: 0}", "{scaleX: 1}", "power3.inOut")
ft("#h0 .big", wt("j00", "more") - .1, .6, "{opacity: 0, y: 24}", "{opacity: 1, y: 0}", "power3.out")
to("#h0", B2 - .35, .25, "{opacity: 0}", "power2.in")

# INTRO: EXPLORE. LEARN. CONNECT. one word per phrase of the voice
HTML.append('<div class="hd" id="h1"><div class="stack"><span class="w">EXPLORE.</span><span class="w">LEARN.</span>'
            '<span class="w">CONNECT.</span></div><i class="bar"></i></div>')
js('tl.set("#h1 .w", {opacity: 0, y: 30}, 0); tl.set("#h1 .bar", {scaleX: 0}, 0);')
js(f'tl.set("#h1", {{opacity: 1}}, {B2:.3f});')
for i, t in enumerate((B2 + .15, wt("j01", "opportunities"), wt("j01", "connect"))):
    ft(f"#h1 .w:nth-child({i + 1})", t, .45, "{opacity: 0, y: 30}", "{opacity: 1, y: 0}", "power3.out")
ft("#h1 .bar", B2 + .3, .7, "{scaleX: 0}", "{scaleX: 1}", "power3.inOut")
to("#h1", B3 - .35, .25, "{opacity: 0}", "power2.in")

# WHO CAN CONNECT: each phrase revealed with the matching picture; the current one sits on the SST blue panel
WHO = [("ATHLETES", wt("j02", "athlete")), ("SPORTS ENTHUSIASTS", wt("j02", "enthusiast") - .15),
       ("SPORTS-FOCUSED MINDS", wt("j02", "someone"))]
HTML.append('<div class="hd" id="h2">' + "".join(f'<div class="chip" id="c{i}"><span>{a}</span></div>' for i, (a, _) in enumerate(WHO)) + '</div>')
js('tl.set("#h2 .chip", {opacity: 0, x: -40}, 0);')
js(f'tl.set("#h2", {{opacity: 1}}, {B3:.3f});')
for i, (_, t) in enumerate(WHO):
    ft(f"#c{i}", t - .05, .4, "{opacity: 0, x: -40}", "{opacity: 1, x: 0}", "power3.out")
    js(f'tl.set("#c{i} span", {{backgroundColor: "{BLUE}"}}, {t - .05:.3f});')
    if i:
        js(f'tl.set("#c{i - 1} span", {{backgroundColor: "rgba(4,7,15,.55)"}}, {t - .05:.3f});')
js(f'tl.set("#c2 span", {{backgroundColor: "rgba(4,7,15,.55)"}}, {wt("j02", "there") - .1:.3f});')
to("#h2", B4 - .35, .25, "{opacity: 0}", "power2.in")

# INVITATION: FIND YOUR WAY / TO BE PART OF SST
HTML.append('<div class="hd" id="h3"><div class="big2"><span class="l1">FIND YOUR WAY</span><span class="l2">TO BE PART OF <b>SST</b></span></div><i class="bar"></i></div>')
js('tl.set("#h3 .l1, #h3 .l2", {opacity: 0, y: 30}, 0); tl.set("#h3 .bar", {scaleX: 0}, 0);')
js(f'tl.set("#h3", {{opacity: 1}}, {B4:.3f});')
ft("#h3 .l1", wt("j04", "find") - .05, .5, "{opacity: 0, y: 30}", "{opacity: 1, y: 0}", "power3.out")
ft("#h3 .l2", wt("j04", "become") - .05, .5, "{opacity: 0, y: 30}", "{opacity: 1, y: 0}", "power3.out")
ft("#h3 .bar", wt("j04", "find") + .1, .7, "{scaleX: 0}", "{scaleX: 1}", "power3.inOut")
to("#h3", CARD - .1, .3, "{opacity: 0}", "power2.in")

# ------------------------------------------------------------------ subtitles: the exact script, sentence case, 1-2 lines, on a
# dark backing; only the brief's key phrases are highlighted (white on SST red)
KEY = ["more than just a name", "possibilities to explore", "a part of the journey", "a part of sports science technology",
       "explore the possibilities"]


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


subs = []
for lid in sorted(LW):
    ws = LW[lid]
    words = SENT[lid].split()
    words = words if len(words) == len(ws) else [w["w"] for w in ws]
    nw = [norm(x) for x in words]
    hot = set()
    for ph in KEY:
        p = [norm(x) for x in ph.split()]
        for i in range(len(nw) - len(p) + 1):
            if nw[i:i + len(p)] == p:
                hot.update(range(i, i + len(p)))
    pairs, clauses, cur = [(w, t, i in hot) for i, (w, t) in enumerate(zip(words, ws))], [], []
    for item in pairs:
        cur.append(item)
        if item[0][-1] in ",?.…":
            clauses.append(cur); cur = []
    if cur:
        clauses.append(cur)
    L = lambda c: len(" ".join(x[0] for x in c))
    cs = []

    def split(c):
        if L(c) <= 40 or len(c) < 4:
            cs.append(c); return
        tot, best = L(c), None
        for i in range(2, len(c) - 1):
            d = abs(L(c[:i]) - tot / 2) + (100 if c[i - 1][2] and c[i][2] else 0)   # never split a key phrase
            best = (d, i) if best is None or d < best[0] else best
        split(c[:best[1]]); split(c[best[1]:])
    for c in clauses:
        split(c)
    k = 0                                              # a fragment under 16 characters joins its neighbour
    while k + 1 < len(cs):
        if L(cs[k]) < 16 and L(cs[k] + cs[k + 1]) <= 44:
            cs[k:k + 2] = [cs[k] + cs[k + 1]]
        else:
            k += 1
    for c in cs:
        html, run = [], []
        for w, _, h in c + [(None, None, None)]:
            if run and (w is None or not h):
                html.append(f'<em>{" ".join(run)}</em>'); run = []
            if w is None:
                break
            (run if h else html).append(w)
        subs.append((" ".join(html), c[0][1]["t0"], c[-1][1]["t1"]))
for k, (txt, t0, t1) in enumerate(subs):
    nxt = subs[k + 1][1] if k + 1 < len(subs) else t1 + .8
    off = min(t1 + .4, nxt - .2)                       # gone before the next one starts: never two on screen
    plain = re.sub(r"<[^>]+>", "", txt)
    HTML.append(f'<div class="sub{" long" if len(plain) > 30 else ""}" id="sb{k}"><span>{txt}</span></div>')
    ft(f"#sb{k}", t0 - .05, .12, "{opacity: 0, y: 6}", "{opacity: 1, y: 0}", "power2.out")
    to(f"#sb{k}", off, .08, "{opacity: 0}", "none")

# ------------------------------------------------------------------ end card (the brief's section 5): deep navy, the logo's
# red/blue diagonal as two edge bars, the official logo exactly as supplied on white, the question, the supporting line
# and the CTA. Held 2.6 s past the last word.
HTML.append('<div id="card"><i class="eb r"></i><i class="eb b"></i>'
            '<div id="logo"><img src="assets/img/sst_logo.jpg" alt="Sports Science Technology"></div>'
            '<div id="q">WOULD YOU LIKE TO BE<br>A PART OF <span>SST</span>?</div>'
            '<div id="sup">Connect with Sports Science Technology</div>'
            '<div id="cta"><span>DM US TO EXPLORE THE POSSIBILITIES</span></div></div>')
ft("#card", CARD, .5, "{opacity: 0}", "{opacity: 1}", "power2.inOut")
ft("#card .eb.r", CARD + .1, .6, "{xPercent: -110}", "{xPercent: 0}", "power3.out")
ft("#card .eb.b", CARD + .2, .6, "{xPercent: 110}", "{xPercent: 0}", "power3.out")
ft("#logo", CARD + .35, .8, "{opacity: 0, scale: .96}", "{opacity: 1, scale: 1}", "power3.out")
sfx("impact_soft", CARD + .35)
ft("#q", start["j05"] + .1, .6, "{opacity: 0, y: 18}", "{opacity: 1, y: 0}", "power3.out")
ft("#sup", start["j06"] - .05, .6, "{opacity: 0, y: 14}", "{opacity: 1, y: 0}", "power3.out")
ft("#cta", wt("j06", "explore") - .05, .6, "{opacity: 0, scale: .94}", "{opacity: 1, scale: 1}", "back.out(1.6)")
sfx("pop", wt("j06", "explore") - .05)
sfx("riser_low", CARD - 1.0)

CSS = f"""
@font-face {{ font-family: Mont; font-weight: 100 900; src: url("assets/fonts/montserrat.ttf"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {INK}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {INK}; font-family: Mont; color: {WHITE}; }}
.shot {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; opacity: 0; transform-origin: 50% 45%; }}
#shade {{ position: absolute; inset: 0; pointer-events: none;
  background: linear-gradient(rgba(4,7,15,.78) 0%, rgba(4,7,15,.22) 30%, rgba(4,7,15,0) 46%, rgba(4,7,15,.18) 64%, rgba(4,7,15,.80) 100%); }}
.wipe {{ position: absolute; inset: -200px -400px; z-index: 3; pointer-events: none; }}
.wipe i {{ position: absolute; top: 0; bottom: 0; width: 260px; transform: skewX(-22deg); }}
.wipe .r {{ left: 45%; background: {RED}; }} .wipe .b {{ left: calc(45% + 260px); width: 420px; background: {BLUE}; }}
.hd {{ position: absolute; z-index: 4; left: 72px; right: 72px; top: 300px; opacity: 0; }}
.kick {{ font-weight: 800; font-size: 42px; letter-spacing: .08em; }}
.bar {{ display: block; width: 160px; height: 8px; margin: 22px 0; transform-origin: 0 50%;
  background: linear-gradient(90deg, {RED} 0 50%, {BLUE} 50% 100%); }}
.big {{ font-weight: 800; font-size: 84px; line-height: 1.04; letter-spacing: -.01em; }}
.stack .w {{ display: block; font-weight: 900; font-size: 104px; line-height: 1.02; letter-spacing: .01em; }}
.stack .w:nth-child(2) {{ color: #c9d3ff; }}
.chip {{ margin-bottom: 18px; }}
.chip span {{ display: inline-block; font-weight: 800; font-size: 54px; letter-spacing: .03em; padding: 10px 22px;
  background: rgba(4,7,15,.55); border-left: 8px solid {RED}; }}
.big2 span {{ display: block; font-weight: 900; font-size: 86px; line-height: 1.05; }}
.big2 b {{ color: {WHITE}; background: {RED}; padding: 0 12px; }}
.sub {{ position: absolute; z-index: 6; left: 36px; right: 36px; top: 1420px; text-align: center; opacity: 0; }}
.sub span {{ display: inline-block; font-weight: 700; font-size: 46px; line-height: 1.32; padding: 10px 24px; border-radius: 14px;
  background: rgba(4,7,15,.70); }}
.sub.long span {{ font-size: 40px; }}
.sub em {{ font-style: normal; background: {RED}; border-radius: 8px; padding: 0 8px; box-decoration-break: clone; -webkit-box-decoration-break: clone; }}
#card {{ position: absolute; inset: 0; z-index: 5; opacity: 0; overflow: hidden;
  background: radial-gradient(75% 45% at 50% 40%, #16245c, {NAVY} 70%, #060b1e); }}
.eb {{ position: absolute; height: 26px; width: 620px; transform: skewX(-22deg); }}
.eb.r {{ left: -60px; top: 250px; background: {RED}; }} .eb.b {{ right: -60px; top: 1640px; background: {BLUE}; }}
#logo {{ position: absolute; left: 150px; right: 150px; top: 430px; padding: 30px 34px; border-radius: 26px; background: #fff;
  box-shadow: 0 30px 80px rgba(0,0,0,.45); opacity: 0; }}
#logo img {{ display: block; width: 100%; }}
#q {{ position: absolute; left: 60px; right: 60px; top: 930px; text-align: center; font-weight: 900; font-size: 64px; line-height: 1.12; opacity: 0; }}
#q span {{ background: {RED}; padding: 0 12px; }}
#sup {{ position: absolute; left: 0; right: 0; top: 1110px; text-align: center; font-weight: 600; font-size: 40px; color: #d6defc; opacity: 0; }}
#cta {{ position: absolute; left: 0; right: 0; top: 1220px; text-align: center; opacity: 0; }}
#cta span {{ display: inline-block; font-weight: 800; font-size: 38px; letter-spacing: .04em; padding: 20px 34px; border-radius: 999px;
  background: {BLUE}; border: 3px solid {WHITE}; }}
"""
html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>SST Become a part of SST 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{int(DUR * 1e4) / 1e4:.4f}" data-fps="30" data-width="1080" data-height="1920">
      {''.join(vids)}
      <div id="shade"></div>
      {chr(10).join(HTML)}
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
SFX.sort(key=lambda e: e["t"])
json.dump(SFX, open(os.path.join(ROOT, "plan", "sfx_events.json"), "w"), indent=0)
json.dump({"dur": DUR}, open(os.path.join(ROOT, "plan", "edit.json"), "w"), indent=1)
print(f"wrote index.html: {DUR:.2f} s, {len(JS)} timeline lines, {len(SFX)} sfx, {len(subs)} subtitles")
for t in subs:
    print(f"  {t[1]:6.2f}-{t[2]:6.2f}  {t[0]}")
