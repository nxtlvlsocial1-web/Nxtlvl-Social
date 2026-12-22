"""Creators 100X x Creedom reel: "If your reel could talk" (keyword LISTEN). Lane B (shows Creedom).

Voice: Kokoro-82M af_heart (open source, Apache 2.0), build/vo_kokoro.py. No music (owner rule), quiet Epidemic SFX.
Look: Ethereal (gradient rotation, brands/creators-100x/gradients.md): midnight anchors, violet mist, ice-blue light, grain on
top; Inter for the plain words, Instrument Serif italic for the key words. No series tag, no floating balls.
Every app card is a crop of the owner's own screen recording; the frames are the real reel Creedom checked.

  S1 hook   frame 0: a pearl phone whose reel has a face and talks (lip-synced); a ruler of seconds looks for the one to fix
  S2        it winks, shrinks and drops into Creedom's real upload card
  S3        an eye opens: its iris is the reel's 23 seconds, turning one by one; it blinks on "viewer"
  S4        the reel answers; 0:00 and 0:11 land as glass numerals with the app's own lines
  S5        0:16: one beam of attention meets a prism and splits; the ask goes dark
  S6        the fix: four seconds are cut out of the film strip, the ends join, one beam
  S7        4.4 / 5, the app's own disclaimer, the reel snaps sharp
  S8 CTA    LISTEN keycaps, the reel whispers, the link; loops into frame 0
Writes index.html and plan/sfx_events.json."""
import json, math, pathlib, random
P = pathlib.Path(__file__).resolve().parent.parent
HW = json.loads((P / "plan/heard.json").read_text())
MID, VIO, LAV, ICE, PEARL, ROSE = "#0B1026", "#6B4BC8", "#B9A6F2", "#CFE8FF", "#F4F7FF", "#FF8FC4"
DUR = round(HW[-1]["e"] + 1.45, 2); tlp = DUR - 0.45

# headline chunks: "|" breaks the line, *word* is the serif italic, {n}: spoken words shown elsewhere (3D numerals, keycaps),
# word=n: a written form that covers n spoken words
CH = ["If your last reel | could *talk,*", "it would tell you exactly | *which* *second* to fix.", "So I *let* *it.*", "I gave mine to | CREEDOM", "It watched the | *whole* *reel,*",
      "*second* *by* *second,*", "like a *real* *viewer* | would.", "Then it *answered.*", "{2} Your contrast | *grabs* *attention.*", "{2} The card animations | show *exactly*", "what *people* *get.*",
      "{3} A second feature may | *split* *attention*", "right *before* | *the* *finish.*", "The *fix?*", "*Cut* those | four seconds.", "Keep *one* *focus.*", "It scored it | *4.4*=3 out of *5.*",
      "And it says so *itself:*", "that's *not* a | virality prediction.", "It's how *sharp* | your reel is.", "Comment {1}", "and I'll send you | *the* *link.*"]
wi, chunks = 0, []
for c in CH:
    lines, cur, first = [], [], wi
    for tok in c.split():
        if tok == "|": lines.append(cur); cur = []; continue
        if tok[0] == "{": wi += int(tok[1:-1]); continue
        n = 1
        if "=" in tok: tok, n = tok.split("="); n = int(n)
        it = tok[0] == "*"; cur.append((tok.strip("*"), it, HW[wi]["s"])); wi += n
    lines.append(cur); chunks.append({"t": HW[first]["s"], "lines": lines, "last": HW[wi - 1]["e"]})
assert wi == len(HW), (wi, len(HW))
norm = lambda w: w.lower().strip(",.!?:'")
def W(word, nth=0): return [w["s"] for w in HW if norm(w["w"]) == word][nth]

S2, S3, S4 = W("so") - .1, W("it", 2) - .1, W("then") - .1
t_z0, t_z1, t_z2 = W("zero", 0), W("zero", 2), W("zero", 3); S5 = W("and", 0) - .08
S6, S7, S8 = W("the", 3 if False else [i for i, w in enumerate([w for w in HW if norm(w["w"]) == "the"]) if w["s"] > S5 + 4][0]) - .1, [w["s"] for w in HW if norm(w["w"]) == "it" and w["s"] > 27][0] - .08, W("comment") - .1
t = {"talk": W("talk"), "exactly": W("exactly"), "second": W("second"), "ans": W("answered"), "let": W("let"), "gave": W("gave"), "creedom": W("creedom"), "viewer": W("viewer"), "cards": W("animations"), "split": W("split"),
     "finish": W("finish"), "cut": W("cut"), "seconds": W("seconds"), "keep": W("keep"), "says": [w["s"] for w in HW if norm(w["w"]) == "says"][0] - .3, "not": W("not"), "sharp": W("sharp"), "listen": W("listen"), "send": W("send"), "link": W("link")}
TL, SFX, EARLY, H, OVER = [], [], {}, [], []
js = lambda d: "{" + ", ".join(f"{k}: {json.dumps(v) if isinstance(v, str) else v}" for k, v in d.items()) + "}"
def _rec(sel, props, tt, kind):
    for k, v in props.items():
        if (sel, k) not in EARLY or tt < EARLY[(sel, k)][0]: EARLY[(sel, k)] = (tt, kind, v)
def to(sel, a, b, tt, d, ease="power3.out", pre=True):
    TL.append(f'tl.fromTo("{sel}", {js(a)}, {js({**b, "duration": round(d, 3), "ease": ease})[:-1]}, immediateRender: false}}, {max(0, tt):.3f});')
    if pre: _rec(sel, a, tt, "from")
def st(sel, p, tt): TL.append(f'tl.set("{sel}", {js(p)}, {max(0, tt):.3f});'); _rec(sel, p, tt, "set")
def sfx(kind, tt, g=0.0): SFX.append({"kind": kind, "t": round(max(0, tt), 3), "gain": g})

# ---------------------------------------------------------------- captions: the line waits in the mist, each word lights as it is spoken
size = {0: 118, 1: 88, 20: 128}
for k, c in enumerate(chunks):
    t0 = 0 if k == 0 else c["t"] - .1; t1 = chunks[k + 1]["t"] - .12 if k + 1 < len(chunks) else tlp + .05
    n, html = 0, ""
    for ln in c["lines"]:
        row = ""
        for w, it, s in ln:
            inner = '<img src="assets/img/creedom_logo.png">' if w == "CREEDOM" else w
            row += f'<span id="h{k}w{n}" class="{"it" if it else ""}{" lg" if w == "CREEDOM" else ""}">{inner}</span> '
            a, b = {"opacity": .26, "y": 10, "filter": "blur(5px)"}, {"opacity": 1, "y": 0, "filter": "blur(0px)"}
            if not (k == 0 and n == 0): to(f"#h{k}w{n}", a, b, s - .07, .26, "power2.out")
            n += 1
        html += f"<div>{row}</div>"
    OVER.append(f'<div class="hl" id="hl{k}" style="font-size:{size.get(k, 92)}px{";opacity:1" if k == 0 else ""}"><section>{html}</section></div>')
    if k: to(f"#hl{k}", {"opacity": 0, "scale": 1.05}, {"opacity": 1, "scale": 1}, t0, .2)
    to(f"#hl{k}", {"opacity": 1, "scale": 1}, {"opacity": 0, "scale": .97}, t1 - .06, .1, "power2.in", pre=False)
# loop: the first line comes back exactly as in frame 0
st("#hl0", {"opacity": 0}, tlp - .02); to("#hl0", {"opacity": 0, "scale": 1.05}, {"opacity": 1, "scale": 1}, tlp + .05, .3, pre=False)
for n in range(1, sum(len(l) for l in chunks[0]["lines"])): st(f"#h0w{n}", {"opacity": .26, "y": 10, "filter": "blur(5px)"}, tlp)

# ---------------------------------------------------------------- mist on the cuts
OVER.append('<div id="mist"></div>')
for i, tt in enumerate([S2, S3, S4, S5, S6, S7, t["sharp"] - .4, S8]):
    d = 1 if i % 2 else -1
    to("#mist", {"opacity": 0, "x": -420 * d, "scale": .8}, {"opacity": .8, "x": 0, "scale": 1.15}, tt - .16, .17, "power2.in", pre=i == 0)
    to("#mist", {"opacity": .8, "x": 0, "scale": 1.15}, {"opacity": 0, "x": 420 * d, "scale": 1.5}, tt + .01, .5, "power2.out", pre=False)
    sfx("swell" if i in (1, 3, 5) else "air", tt - .34, -7 if i in (1, 3, 5) else -3)

# ---------------------------------------------------------------- real app cards (crops of the owner's recording)
def card(id_, html, top, w, t0, t1, rx=38, cls=""):
    OVER.append(f'<div class="ap {cls}" id="{id_}" style="top:{top}px;width:{w}px;left:{(1080 - w) // 2}px">{html}</div>')
    to(f"#{id_}", {"opacity": 0, "y": 150, "rotationX": rx, "scale": .86, "filter": "blur(16px)"}, {"opacity": 1, "y": 0, "rotationX": 0, "scale": 1, "filter": "blur(0px)"}, t0, .5, "back.out(1.3)")
    d = max(.5, t1 - t0 - .7); to(f"#{id_}", {"y": 0}, {"y": -10}, t0 + .5, d, "sine.inOut", pre=False)
    to(f"#{id_}", {"opacity": 1, "y": -10, "filter": "blur(0px)"}, {"opacity": 0, "y": -70, "filter": "blur(12px)"}, t1 - .2, .2, "power2.in", pre=False); sfx("pop", t0 + .05, 0)
def light(id_, tt, d=.6):      # a slow glint across the card
    to(f"#{id_} .gl", {"x": -500, "skewX": -18}, {"x": 1100, "skewX": -18}, tt, d, "power1.inOut")
GL = '<i class="gl"></i>'
card("cup", f'<img src="assets/img/app_up0.png"><img id="up1" src="assets/img/app_up1.png">{GL}', 1060, 880, t["gave"] - .02, S3 + .02)
to("#up1", {"clipPath": "inset(0 100% 0 0)"}, {"clipPath": "inset(0 0% 0 0)"}, t["creedom"] - .15, .5, "power2.inOut"); sfx("tap", t["gave"] + .02, 6); sfx("shimmer", t["creedom"], -6)
card("cpr", f'<img src="assets/img/app_prompt.png">{GL}', 1258, 820, W("second", 1) - .5, S4 + .02, cls="dk"); light("cpr", W("second", 1) + .1, .8)
for id_, im, a, b in (("cr0", "row_hook", t_z0 + .5, t_z1 - .04), ("cr1", "row_prev", t_z1 + .5, S5 + .02), ("cr2", "row_second", t_z2 + .45, S6 + .02)):
    card(id_, f'<img src="assets/img/app_{im}.png">{GL}', 1290, 932, a, b, cls="row"); light(id_, a + .6)
card("cfx", f'<img src="assets/img/app_fix.png">{GL}', 1230, 900, t["cut"] + .55, S7 + .02, cls="fx"); light("cfx", t["keep"] + .1)
card("csc", f'<img src="assets/img/app_score.png">{GL}', 1098, 860, S7 + .45, t["sharp"] - .42); light("csc", S7 + 1.0)
# the two targets of the split beam
for id_, tx, x, a in (("lb0", "YOUR ASK", 285, 0), ("lb1", "2ND FEATURE", 795, .1)):
    OVER.append(f'<div class="lb" id="{id_}" style="left:{x - 150}px">{tx}</div>')
    to(f"#{id_}", {"opacity": 0, "scale": .5}, {"opacity": 1, "scale": 1}, t["split"] + .3 + a, .3, "back.out(2)"); to(f"#{id_}", {"opacity": 1}, {"opacity": 0}, S6 - .12, .14, "power2.in", pre=False)
to("#lb0", {"opacity": 1}, {"opacity": .4}, t["finish"] - .6, .4, pre=False); sfx("glint", t["split"], 2); sfx("boom", t_z2, -6)
# the app's own disclaimer, word for word
q = [("This", 0), ("score", 0), ("isn't", 1), ("a", 0), ("virality", 1), ("prediction.", 1), ("It", 0), ("shows", 0), ("how", 0), ("sharp", 1), ("your", 0), ("reel", 0), ("is.", 0)]
OVER.append('<div class="ap qt" id="qt" style="top:640px;left:110px;width:860px"><small>FROM THE APP, UNDER THE SCORE</small><p>' + " ".join(f'<span id="q{i}"{" class=it" if b else ""}>{w}</span>' for i, (w, b) in enumerate(q)) + "</p></div>")
to("#qt", {"opacity": 0, "y": 160, "rotationX": 40, "scale": .85}, {"opacity": 1, "y": 0, "rotationX": 0, "scale": 1}, t["says"] + .05, .5, "back.out(1.3)"); to("#qt", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -70}, t["sharp"] - .6, .18, "power2.in", pre=False)
for i in range(len(q)): to(f"#q{i}", {"opacity": .25}, {"opacity": 1}, t["says"] + .45 + i * .125, .2, "power1.out")
# CTA: the link lands
OVER.append('<div class="ap dm" id="dm" style="top:1300px;left:150px;width:780px"><b><img src="assets/img/creedom_logo.png"></b><div><small>DM &middot; NOW</small><p>Here&rsquo;s your link</p></div><u>&rarr;</u></div>')
to("#dm", {"opacity": 0, "y": 170, "rotationX": 40, "scale": .8}, {"opacity": 1, "y": 0, "rotationX": 0, "scale": 1}, t["send"] - .12, .46, "back.out(1.5)"); to("#dm", {"opacity": 1, "y": 0}, {"opacity": 0, "y": 60}, tlp - .08, .18, "power2.in", pre=False)
to("#dm u", {"scale": 1}, {"scale": 1.18}, t["link"] + .1, .16, pre=False); to("#dm u", {"scale": 1.18}, {"scale": 1}, t["link"] + .26, .3, pre=False)

# ---------------------------------------------------------------- sound: soft, under the voice
sfx("boom", 0, -8); sfx("shimmer", 0.02, -10); sfx("ring", 0, 6); sfx("buzz", .04, 4); sfx("buzz", .52, 3); sfx("tap", t["talk"] - .12, 8); sfx("connect", t["talk"] - .02, 6); sfx("ff", t["exactly"] - .15, -20); sfx("drop", t["second"] + .1, 4)
sfx("tap", t["let"], 6); sfx("ff", S3 + .3, -18); sfx("drop", t["viewer"], 2); sfx("boom", S4 + .3, -8); sfx("buzz", S4 + .16, 3); sfx("connect", t["ans"] - .02, 6); sfx("shimmer", t["ans"], -8)
for tz in (t_z0, t_z1, t_z2): sfx("glint", tz - .05, 0); sfx("drop", tz, 2)
for i in range(2): sfx("pop", t["cards"] - .05 + .1 * i, 3)
sfx("air", t["finish"] - .6, -6); sfx("drop", S6 + .15, 3); sfx("snip", t["cut"] - .2, 4); sfx("snip", t["cut"] + .04, 4); sfx("air", t["seconds"] - .3, -3); sfx("tap", t["seconds"] + .35, 8); sfx("shimmer", t["keep"], -5)
sfx("boom", S7 + .1, -8); sfx("glint", S7 + 1.05, 0); sfx("tap", t["sharp"] + .12, 9); sfx("glint", t["sharp"] + .1, 1)
for i in range(6): sfx("tap", t["listen"] - .1 + .065 * i, 7)
sfx("shimmer", t["listen"] + .25, -7); sfx("glint", t["link"], 0); sfx("air", tlp - .3, -5)
for k in range(int(DUR * 12)): st("#grain", {"backgroundPosition": f"{random.Random(k).randint(0, 400)}px {random.Random(k + 99).randint(0, 400)}px"}, k / 12)

CSS = f"""
@font-face {{ font-family: Inter; font-weight: 500; src: url("assets/fonts/inter-latin-500-normal.woff2"); }}
@font-face {{ font-family: Inter; font-weight: 600; src: url("assets/fonts/inter-latin-600-normal.woff2"); }}
@font-face {{ font-family: Inter; font-weight: 700; src: url("assets/fonts/inter-latin-700-normal.woff2"); }}
@font-face {{ font-family: Mono; font-weight: 700; src: url("assets/fonts/JetBrainsMono-Bold.ttf"); }}
@font-face {{ font-family: ISerif; font-weight: 400; font-style: italic; src: url("assets/fonts/instrument-serif-latin-400-italic.woff2"); }}
@font-face {{ font-family: ISerif; font-weight: 400; font-style: normal; src: url("assets/fonts/instrument-serif-latin-400-normal.woff2"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {MID}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {MID}; color: {PEARL}; font-family: Inter; }}
canvas {{ position: absolute; left: 0; top: 0; width: 1080px !important; height: 1920px !important; pointer-events: none; }}
#fxa {{ z-index: 10; }} #gl3d {{ z-index: 14; }} #fxb {{ z-index: 16; }}
.hl {{ position: absolute; left: 70px; width: 940px; top: 268px; height: 250px; display: flex; align-items: center; justify-content: center; text-align: center; font-weight: 600; line-height: 1.02; letter-spacing: -.042em;
  opacity: 0; z-index: 22; text-shadow: 0 4px 34px rgba(11,16,38,.75), 0 0 44px rgba(185,166,242,.35); }}
.hl span {{ display: inline-block; }}
.hl .it {{ font-family: ISerif; font-style: italic; font-weight: 400; font-size: 1.36em; letter-spacing: -.02em; line-height: .78; color: {ICE}; padding: 0 .04em; }}
.hl .lg img {{ height: 104px; margin-top: 18px; filter: drop-shadow(0 0 26px rgba(255,255,255,.55)); }}
#mist {{ position: absolute; left: -500px; top: 200px; width: 2080px; height: 1700px; background: radial-gradient(ellipse 50% 46% at 50% 50%, rgba(233,240,255,.95), rgba(185,166,242,.6) 42%, rgba(107,75,200,0) 72%); opacity: 0; z-index: 18; }}
.ap {{ position: absolute; opacity: 0; z-index: 19; border-radius: 46px; overflow: hidden; background: #fff; transform-origin: 50% 100%; transform-perspective: 1200px;
  box-shadow: 0 0 0 9px rgba(244,247,255,.22), 0 0 90px rgba(207,232,255,.55), 0 40px 90px rgba(11,16,38,.5); }}
.ap > img {{ width: 100%; display: block; }} #up1 {{ position: absolute; left: 0; top: 0; }}
.ap .gl {{ position: absolute; top: -20%; left: 0; width: 220px; height: 140%; background: linear-gradient(90deg, rgba(185,166,242,0), rgba(185,166,242,.38), rgba(207,232,255,0)); display: block; }}
.dk {{ background: #0B0B0C; border-radius: 52px 52px 18px 52px; }} .row {{ padding: 26px 26px 14px; }} .fx {{ background: #FFF4F6; }}
.lb {{ position: absolute; top: 1205px; width: 300px; height: 56px; line-height: 58px; border-radius: 28px; text-align: center; font: 700 28px/58px Mono; letter-spacing: 1px; background: {PEARL}; color: #2B1B63; opacity: 0; z-index: 17; box-shadow: 0 12px 40px rgba(11,16,38,.45); }}
#lb1 {{ background: {ROSE}; color: #3A0F2C; }}
.qt {{ background: linear-gradient(150deg, rgba(255,255,255,.26), rgba(207,232,255,.10)); backdrop-filter: blur(24px) saturate(1.3); padding: 44px 52px 50px; border: 1.5px solid rgba(255,255,255,.45); box-shadow: 0 30px 90px rgba(11,16,38,.4), inset 0 2px 0 rgba(255,255,255,.4); }}
.qt small, .dm small {{ display: block; font: 700 28px Mono; letter-spacing: 1px; color: #fff; }}
.qt p {{ margin-top: 22px; font-weight: 600; font-size: 60px; line-height: 1.1; letter-spacing: -.035em; }} .qt .it {{ font-family: ISerif; font-style: italic; font-weight: 400; font-size: 1.32em; line-height: .78; color: {ICE}; letter-spacing: -.01em; }}
.dm {{ display: flex; align-items: center; gap: 28px; padding: 26px 34px; border-radius: 60px; }} .dm b {{ width: 190px; height: 104px; border-radius: 40px; background: #F6F2FF; display: flex; align-items: center; justify-content: center; }} .dm b img {{ width: 156px; }}
.dm small {{ color: #6A56AE; font-size: 28px; }} .dm p {{ font-weight: 700; font-size: 42px; letter-spacing: -.03em; color: #1B1440; margin-top: 4px; white-space: nowrap; }} .dm u {{ margin-left: auto; width: 84px; height: 84px; border-radius: 50%; background: {VIO}; color: #fff; font: 700 44px/84px Inter; text-align: center; text-decoration: none; }}
#grain {{ position: absolute; inset: -100px; background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>"); opacity: .15; mix-blend-mode: overlay; pointer-events: none; z-index: 30; }}
"""
T3 = {"S2": S2, "S3": S3, "S4": S4, "S5": S5, "S6": S6, "S7": S7, "S8": S8, "DUR": DUR, "tlp": tlp, "t_z0": t_z0, "t_z1": t_z1, "t_z2": t_z2, **{f"t_{k}": v for k, v in t.items()}}
T3 = {k: round(v, 3) for k, v in T3.items()}; T3["WORDS"] = [[w["s"], w["e"]] for w in HW]
html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>If your reel could talk 9x16</title>
<script src="assets/vendor/gsap.min.js"></script>
<script type="importmap">{{"imports": {{"three": "./assets/vendor/three/three.module.min.js", "three/addons/": "./assets/vendor/three/"}}}}</script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
  <canvas id="fog" width="270" height="480"></canvas>
  <canvas id="fxa" width="1080" height="1920"></canvas>
  <canvas id="gl3d" width="1080" height="1920"></canvas>
  <canvas id="fxb" width="1080" height="1920"></canvas>
  {"".join(OVER)}
  <div id="grain"></div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{paused: true}});
{chr(10).join(TL)}
tl.set({{}}, {{}}, {DUR:.2f});
{chr(10).join(f'gsap.set("{s}", {{{k}: {json.dumps(v) if isinstance(v, str) else v}}});' for (s, k), (tt, kind, v) in sorted(EARLY.items()) if kind == "from")}
window.__timelines["main"] = tl;
window.__T = {json.dumps(T3)};
window.__V = {(P / "plan/voice.json").read_text()};
window.__G = {(P / "plan/glyphs.json").read_text()};
</script>
<script type="module" src="build/three_layer.js"></script>
</body>
</html>
"""
(P / "index.html").write_text(html); (P / "plan/sfx_events.json").write_text(json.dumps(sorted(SFX, key=lambda e: e["t"]), indent=0))
print(f"{len(TL)} entries, {len(SFX)} sfx, DUR {DUR}", {k: v for k, v in T3.items() if k != "WORDS"})
