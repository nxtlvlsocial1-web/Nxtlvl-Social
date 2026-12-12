"""MachBizz client review edit (9:16). Writes index.html and plan/sfx_events.json.

Timeline (output seconds):
  0.00-2.40   cold open: "We have received a very positive feedback from our employees" over the team photos
  2.40-22.55  full testimonial (src 0.60-20.75, out = src + 1.80), B-roll in the card, speaker in the bubble
  22.55-25.20 end card: thank you + CTA
"""
import json, random, re, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DUR = 25.20
OFF = 1.80                      # main voice: out = src + OFF
COLD_SRC0, COLD_OUT0, COLD_END = 11.86, 0.0, 2.40
MAIN_END = 22.55

# ---------- words (Whisper large-v3, local) with spelling fixes ----------
raw = json.loads((ROOT / "plan/words_raw.json").read_text())
W = []
for w in raw:
    t = w["w"]
    if t.startswith("MacBizMarketers"):
        mid = (w["s"] + w["e"]) / 2
        W.append(dict(w="MachBizz", s=w["s"], e=mid))
        W.append(dict(w="Marketers.", s=mid, e=w["e"]))
        continue
    t = t.replace("Atharangi", "Atrangi")
    W.append(dict(w=t, s=w["s"], e=w["e"]))

KEY = {"diwali", "gift", "leather", "bag", "too", "good", "positive", "feedback", "employees",
       "on", "time", "best", "product", "mahesh", "machbizz", "marketers", "atrangi", "bing"}


def norm(t):
    return re.sub(r"[^a-z]", "", t.lower())


PHRASES = [3, 3, 2, 2,                                   # cold open
           1, 4, 2, 3, 3, 3, 4, 3, 2, 3, 2, 3, 3, 2, 2,      # main
           3, 3, 2, 4, 3, 3, 4]


def chunk(words, sizes):
    out, i = [], 0
    for n in sizes:
        if i >= len(words):
            break
        out.append(words[i:i + n])
        i += n
    assert i == len(words), (i, len(words))
    return out


def caps_for(words, shift, lo, hi, sizes):
    ws = [dict(w=x["w"], s=x["s"] + shift, e=x["e"] + shift) for x in words]
    ws = [x for x in ws if x["s"] >= lo - .05 and x["e"] <= hi + .3]
    ch = chunk(ws, sizes)
    res = []
    for k, c in enumerate(ch):
        t0 = max(lo, c[0]["s"] - .06)
        t1 = ch[k + 1][0]["s"] - .06 if k + 1 < len(ch) else c[-1]["e"] + .4
        t1 = min(t1, c[-1]["e"] + .6, hi)
        res.append(dict(t0=t0, t1=t1, words=c))
    return res


cold_words = [w for w in W if COLD_SRC0 <= w["s"] < 14.3]
CAPS = caps_for(cold_words, COLD_OUT0 - COLD_SRC0, 0.0, COLD_END, PHRASES[:4]) + \
       caps_for([w for w in W if w["s"] >= 0.6], OFF, COLD_END, MAIN_END, PHRASES[4:])

# ---------- video slots ----------
CARD = [  # (file, out start, dur, media start)
    ("broll", 0.00, 1.55, 19.80), ("broll", 1.55, 1.25, 21.45),
    ("spk_wide", 2.80, 2.30, 1.00),
    ("broll", 5.10, 2.80, 8.57), ("broll", 7.90, 1.40, 12.00), ("broll", 9.30, 0.90, 14.05),
    ("broll", 10.20, 3.40, 15.60), ("broll", 13.60, 1.15, 23.15), ("broll", 14.75, 1.40, 19.85),
    ("spk_wide", 16.15, 1.95, 16.15 - OFF),
    ("broll", 18.10, 1.70, 4.75), ("broll", 19.80, 1.00, 7.00),
    ("spk_wide", 20.80, 1.75, 20.80 - OFF),
]
BUB = [(0.00, 2.40, COLD_SRC0), (5.10, 11.05, 5.10 - OFF), (18.10, 2.70, 18.10 - OFF)]
END_VID = ("broll", MAIN_END, DUR - MAIN_END, 9.00)

STICKERS = [  # (id, text, show, hide, pos, style)
    ("s1", "POSITIVE FEEDBACK", 0.86, 2.30, "tr", "gold"),
    ("s2", "DIWALI GIFT", 6.30, 7.85, "tl", "saff"),
    ("s3", "LEATHER BAG", 8.90, 10.15, "tr", "cream"),
    ("s4", "TOO GOOD", 13.15, 14.45, "big", "gold"),
    ("s5", "POSITIVE FEEDBACK", 14.50, 16.05, "tl", "gold"),
    ("s6", "ON TIME", 19.20, 20.70, "tr", "cream check"),
    ("s7", "BEST PRODUCT", 20.78, 22.40, "tl", "saff"),
]

JS, SFX = [], []


def js(s):
    JS.append(s)


def sfx(name, t, db):
    SFX.append(dict(f=name, t=round(t, 3), db=db))


# ---------- background bokeh + sparkles (seeded) ----------
rnd = random.Random(7)
bok = []
for i in range(24):
    x, y, r = rnd.uniform(-40, 1080), rnd.uniform(0, 1920), rnd.uniform(40, 150)
    a = rnd.uniform(.10, .32)
    bok.append(f'<div class="bk" id="bk{i}" style="left:{x:.0f}px;top:{y:.0f}px;width:{r:.0f}px;height:{r:.0f}px;opacity:{a:.2f}"></div>')
    js(f'tl.to("#bk{i}",{{y:{-rnd.uniform(120, 320):.0f},x:{rnd.uniform(-60, 60):.0f},duration:{DUR},ease:"none"}},0);')
spk = []
for i in range(16):
    x, y, s = rnd.uniform(40, 1040), rnd.uniform(240, 1560), rnd.uniform(22, 46)
    spk.append(f'<svg class="sp" id="sp{i}" style="left:{x:.0f}px;top:{y:.0f}px;width:{s:.0f}px;height:{s:.0f}px" viewBox="0 0 20 20"><path d="M10 0 L12 8 L20 10 L12 12 L10 20 L8 12 L0 10 L8 8Z"/></svg>')
    t = rnd.uniform(0, 1.6)
    while t < DUR - .6:
        js(f'tl.fromTo("#sp{i}",{{opacity:0,scale:.3,rotation:0}},{{opacity:.85,scale:1,rotation:45,duration:.35,ease:"power2.out"}},{t:.2f});')
        js(f'tl.to("#sp{i}",{{opacity:0,scale:.3,rotation:90,duration:.45,ease:"power2.in"}},{t + .4:.2f});')
        t += rnd.uniform(2.2, 4.2)

# ---------- header ----------
STAR = '<svg viewBox="0 0 24 24"><path d="M12 1.8l3.1 6.6 7.2.9-5.3 5 1.4 7.1L12 17.9l-6.4 3.5 1.4-7.1-5.3-5 7.2-.9z"/></svg>'
stars = "".join(f'<span class="st" id="st{i}">{STAR}</span>' for i in range(5))
js('tl.from("#kick",{scale:.6,opacity:0,duration:.3,ease:"back.out(2.2)"},0);')
js('tl.from("#hl1",{y:40,opacity:0,duration:.3,ease:"power3.out"},.06);')
js('tl.from("#hl2",{y:40,opacity:0,duration:.3,ease:"power3.out"},.14);')
js(f'tl.to("#hl",{{y:-30,opacity:0,duration:.16,ease:"power2.in"}},{COLD_END - .16:.2f});')
for i in range(5):
    t = 2.50 + i * .12
    js(f'tl.fromTo("#st{i}",{{scale:0,rotation:-40,opacity:0}},{{scale:1,rotation:0,opacity:1,duration:.32,ease:"back.out(3)"}},{t:.2f});')
    sfx("tick_b", t + .02, -15)
js(f'tl.fromTo("#stsweep",{{xPercent:-120}},{{xPercent:120,duration:.9,ease:"power2.inOut"}},3.3);')
js(f'tl.fromTo("#stsweep",{{xPercent:-120}},{{xPercent:120,duration:.9,ease:"power2.inOut"}},{MAIN_END + .5:.2f});')

# ---------- card + bubble ----------
def vtag(f, a, d, m, ti):
    return (f'<video id="v{ti}" src="assets/video/{f}.mp4" data-start="{a:.2f}" data-duration="{d:.2f}" data-media-start="{m:.2f}" '
            f'data-track-index="{ti}" muted playsinline></video>')

SEGS = [(f"c{i}", f, m, d) for i, (f, a, d, m) in enumerate(CARD)] + \
       [(f"b{i}", "spk_sq", m, d) for i, (a, d, m) in enumerate(BUB)] + [("e0", END_VID[0], END_VID[3], END_VID[2])]
(ROOT / "plan/segments.json").write_text(json.dumps(SEGS))
card_v = "".join(f'<div class="vs">{vtag(f"seg/c{i}", a, d, 0, 3 + i)}</div>' for i, (f, a, d, m) in enumerate(CARD))
bub_v = "".join(f'<div class="vs">{vtag(f"seg/b{i}", a, d, 0, 20 + i)}</div>' for i, (a, d, m) in enumerate(BUB))
end_v = f'<div class="vs">{vtag("seg/e0", END_VID[1], END_VID[2], 0, 30)}</div>'

js('tl.from("#cardi",{scale:.86,opacity:0,duration:.35,ease:"back.out(1.6)"},0);')
for (f, a, d, m) in CARD[1:]:
    big = a in (2.80,)
    js(f'tl.fromTo("#cardi",{{scale:{1.07 if big else 1.045}}},{{scale:1,duration:.38,ease:"power3.out",immediateRender:false}},{a:.2f});')
    if not big:
        sfx("whoosh_a", a - .06, -21)
js(f'tl.fromTo("#flash",{{opacity:.85}},{{opacity:0,duration:.28,ease:"power2.out",immediateRender:false}},{COLD_END:.2f});')
sfx("whoosh_a", COLD_END - .12, -9)
sfx("trans_a", COLD_END - .2, -15)

# bubble visibility
js('tl.set("#bubi",{scale:0},0);')
for i, (a, d, m) in enumerate(BUB):
    js(f'tl.to("#bubi",{{scale:1,duration:.34,ease:"back.out(2)"}},{a + (.08 if a == 0 else 0):.2f});')
    js(f'tl.to("#bubi",{{scale:0,duration:.14,ease:"power2.in"}},{a + d - .14:.2f});')
    if a > 0:
        sfx("pop", a + .02, -16)
# name tag
js('tl.fromTo("#name",{x:-60,opacity:0},{x:0,opacity:1,duration:.32,ease:"power3.out"},3.30);')
js('tl.to("#name",{x:-40,opacity:0,duration:.18,ease:"power2.in"},4.92);')
sfx("tick_b", 3.32, -17)

# stickers
for sid, txt, a, b, pos, sty in STICKERS:
    rot = {"tl": -6, "tr": 5, "big": -4}[pos]
    js(f'tl.fromTo("#{sid}",{{scale:0,rotation:{rot * 3}}},{{scale:1,rotation:{rot},duration:.36,ease:"back.out(2.6)"}},{a:.2f});')
    js(f'tl.to("#{sid}",{{scale:0,rotation:{-rot},duration:.16,ease:"power2.in"}},{b - .16:.2f});')
    sfx("pop", a, -11 if pos != "big" else -9)
sfx("chime", 13.17, -13)
sfx("shimmer", 13.10, -15)
sfx("chime", 19.22, -17)
# burst stars around TOO GOOD
for i in range(8):
    import math
    ang = i / 8 * math.tau
    js(f'tl.fromTo("#bs{i}",{{x:0,y:0,scale:.2,opacity:1}},{{x:{math.cos(ang) * 300:.0f},y:{math.sin(ang) * 190:.0f},scale:1,opacity:0,duration:.7,ease:"power2.out",immediateRender:false}},13.18);')
burst = "".join(f'<span class="bs" id="bs{i}">{STAR}</span>' for i in range(8))

# ---------- captions ----------
cap_html = []
for k, c in enumerate(CAPS):
    spans = []
    for j, w in enumerate(c["words"]):
        cls = "cw key" if norm(w["w"]) in KEY else "cw"
        spans.append(f'<span id="w{k}_{j}" class="{cls}">{html.escape(w["w"])}</span>')
    cap_html.append(f'<div id="cap{k}" class="clip cap" data-start="{c["t0"]:.3f}" data-duration="{c["t1"] - c["t0"]:.3f}" '
                    f'data-track-index="40"><div id="ci{k}" class="cap-in">{" ".join(spans)}</div></div>')
    js(f'tl.fromTo("#ci{k}",{{scale:.8,y:14}},{{scale:1,y:0,duration:.18,ease:"back.out(2.4)"}},{c["t0"]:.3f});')
    for j, w in enumerate(c["words"]):
        js(f'tl.set("#w{k}_{j}",{{attr:{{class:"{("cw key" if norm(w["w"]) in KEY else "cw")} on"}}}},{max(c["t0"], w["s"] - .03):.3f});')
        nxt = c["words"][j + 1]["s"] - .03 if j + 1 < len(c["words"]) else None
        if nxt:
            js(f'tl.set("#w{k}_{j}",{{attr:{{class:"{("cw key" if norm(w["w"]) in KEY else "cw")}"}}}},{nxt:.3f});')

# ---------- end card ----------
E = MAIN_END
js(f'tl.to("#main",{{opacity:0,scale:.92,duration:.25,ease:"power2.in"}},{E - .05:.2f});')
js(f'tl.set("#end",{{opacity:1}},{E:.2f});')
js(f'tl.from("#pol",{{y:220,rotation:12,opacity:0,duration:.5,ease:"back.out(1.4)"}},{E + .02:.2f});')
js(f'tl.from("#ty1",{{y:30,opacity:0,duration:.3,ease:"power3.out"}},{E + .30:.2f});')
js(f'tl.from("#ty2",{{scale:.7,opacity:0,duration:.36,ease:"back.out(2)"}},{E + .42:.2f});')
js(f'tl.from("#ty3",{{y:20,opacity:0,duration:.3,ease:"power3.out"}},{E + .62:.2f});')
js(f'tl.from("#cta",{{scale:0,duration:.4,ease:"back.out(2.4)"}},{E + .95:.2f});')
js(f'tl.to("#cta",{{scale:1.06,duration:.35,yoyo:true,repeat:1,ease:"sine.inOut"}},{E + 1.5:.2f});')
sfx("whoosh_a", E - .08, -10)
sfx("shimmer", E + .1, -14)
sfx("pop", E + .97, -11)
sfx("shimmer", 0.0, -16)

STK = "".join(
    f'<div class="stk {pos}"><div id="{sid}" class="sticker {sty}">'
    + (f'<svg class="ck" viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5"/></svg>' if "check" in sty else "")
    + f'{txt}</div></div>' for sid, txt, a, b, pos, sty in STICKERS)

page = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>MachBizz client review 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
@font-face {{ font-family: "Clash"; font-weight: 700; src: url("assets/fonts/ClashDisplay-700.woff2") format("woff2"); }}
@font-face {{ font-family: "Poppins"; font-weight: 600; src: url("assets/fonts/poppins-600.woff2") format("woff2"); }}
@font-face {{ font-family: "Poppins"; font-weight: 700; src: url("assets/fonts/poppins-700.woff2") format("woff2"); }}
@font-face {{ font-family: "Poppins"; font-weight: 800; src: url("assets/fonts/poppins-800.woff2") format("woff2"); }}
:root {{ --gold: #FFC94A; --gold2: #F5A623; --cream: #FFF4E0; --maroon: #3A0B18; --ink: #22060E; --saff: #FF7A1A; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #12040a; }}
body {{ font-family: "Poppins", sans-serif; color: #fff; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden;
  background: radial-gradient(120% 70% at 50% 42%, #5a1426 0%, #33091a 45%, #14040b 100%); }}
.bk {{ position: absolute; border-radius: 50%; background: radial-gradient(circle, rgba(255,201,74,.95) 0%, rgba(255,160,40,.35) 45%, rgba(255,160,40,0) 70%); filter: blur(6px); }}
.sp {{ position: absolute; fill: var(--gold); opacity: 0; filter: drop-shadow(0 0 8px rgba(255,201,74,.9)); }}
#vig {{ position: absolute; inset: 0; background: radial-gradient(90% 60% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%); }}
.clip {{ position: absolute; }}
#main {{ position: absolute; inset: 0; transform-origin: 50% 50%; }}
/* header */
#kickw {{ position: absolute; top: 262px; left: 0; right: 0; text-align: center; }}
#kick {{ display: inline-block; padding: 10px 30px 11px; border-radius: 40px; background: linear-gradient(#ffd66b, #f5a623);
  color: var(--ink); font: 800 34px/1 "Poppins"; letter-spacing: .12em; box-shadow: 0 8px 22px rgba(0,0,0,.4); }}
#hl {{ position: absolute; top: 336px; left: 0; right: 0; text-align: center; font: 700 76px/1.02 "Clash"; color: var(--cream);
  text-shadow: 0 6px 22px rgba(0,0,0,.5); }}
#hl b {{ color: var(--gold); font-weight: 700; }}
#stars {{ position: absolute; top: 352px; left: 0; right: 0; display: flex; justify-content: center; gap: 14px; overflow: hidden; height: 120px; padding-top: 14px; }}
.st {{ width: 92px; height: 92px; opacity: 0; display: block; }}
.st svg, .bs svg {{ width: 100%; height: 100%; fill: var(--gold); filter: drop-shadow(0 4px 10px rgba(0,0,0,.45)) drop-shadow(0 0 12px rgba(255,201,74,.55)); }}
#stsweep {{ position: absolute; top: 0; bottom: 0; left: 280px; width: 520px; background: linear-gradient(100deg, rgba(255,255,255,0) 30%, rgba(255,255,255,.55) 50%, rgba(255,255,255,0) 70%); mix-blend-mode: overlay; }}
/* card */
#card {{ position: absolute; left: 60px; top: 574px; width: 960px; height: 540px; transform: rotate(-1.5deg); }}
#cardi {{ position: absolute; inset: 0; border-radius: 30px; overflow: hidden; border: 10px solid var(--cream); background: #000;
  box-shadow: 0 30px 60px rgba(0,0,0,.55), 0 0 0 2px rgba(255,201,74,.5); }}
.vs {{ position: absolute; inset: 0; }}
.vs video {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
#flash {{ position: absolute; inset: 0; background: #fff6e0; opacity: 0; }}
#name {{ position: absolute; left: 96px; top: 978px; padding: 12px 24px 14px; border-radius: 18px; background: rgba(20,4,10,.82);
  border-left: 8px solid var(--gold); opacity: 0; }}
#name .n1 {{ font: 700 46px/1.05 "Clash"; color: var(--gold); }}
#name .n2 {{ font: 600 28px/1.2 "Poppins"; color: var(--cream); }}
/* bubble */
#bub {{ position: absolute; left: 652px; top: 972px; width: 370px; height: 370px; }}
#bubi {{ position: absolute; inset: 0; border-radius: 50%; overflow: hidden; border: 9px solid var(--gold); background: #000;
  box-shadow: 0 20px 44px rgba(0,0,0,.6), 0 0 0 5px rgba(58,11,24,.9); }}
/* stickers */
.stk {{ position: absolute; top: 518px; }}
.stk.tl {{ left: 58px; }} .stk.tr {{ right: 58px; }}
.stk.big {{ left: 0; right: 0; top: 760px; text-align: center; }}
.sticker {{ display: inline-flex; align-items: center; gap: 12px; padding: 14px 28px 16px; border-radius: 20px; font: 700 54px/1 "Clash";
  letter-spacing: .01em; border: 7px solid #fff; box-shadow: 0 14px 26px rgba(0,0,0,.45); transform: scale(0); white-space: nowrap; }}
.sticker.gold {{ background: linear-gradient(#ffd66b, #f5a623); color: var(--ink); }}
.sticker.saff {{ background: linear-gradient(#ff9a3d, #ef6a10); color: var(--ink); }}
.sticker.cream {{ background: var(--cream); color: var(--maroon); }}
.stk.big .sticker {{ font-size: 120px; padding: 22px 48px 26px; border-width: 10px; border-radius: 30px; }}
.ck {{ width: 52px; height: 52px; fill: none; stroke: #1f9d55; stroke-width: 4; stroke-linecap: round; stroke-linejoin: round; }}
.bs {{ position: absolute; left: 510px; top: 840px; width: 60px; height: 60px; opacity: 0; }}
/* captions */
.cap {{ left: 0; right: 0; top: 1372px; height: 110px; display: flex; justify-content: center; align-items: center; }}
.cap-in {{ font: 800 64px/1 "Poppins"; color: #fff; text-align: center; white-space: nowrap;
  text-shadow: 0 5px 0 rgba(20,4,10,.9), 0 8px 22px rgba(0,0,0,.6); }}
.cw {{ display: inline-block; padding: 6px 10px 10px; border-radius: 14px; }}
.cw.key {{ color: var(--gold); }}
.cw.on {{ background: var(--gold); color: var(--ink); text-shadow: none; transform: scale(1.06); }}
/* end */
#end {{ position: absolute; inset: 0; opacity: 0; }}
#pol {{ position: absolute; left: 170px; top: 520px; width: 740px; height: 470px; padding: 16px 16px 50px; background: var(--cream);
  transform: rotate(-4deg); box-shadow: 0 30px 60px rgba(0,0,0,.55); border-radius: 10px; }}
#pol .ph {{ position: relative; width: 100%; height: 100%; overflow: hidden; border-radius: 4px; background: #000; }}
.endt {{ position: absolute; left: 0; right: 0; text-align: center; }}
#ty1 {{ top: 1046px; font: 600 50px/1 "Poppins"; color: var(--cream); }}
#ty2 {{ top: 1110px; font: 700 92px/1 "Clash"; color: var(--gold); text-shadow: 0 6px 24px rgba(0,0,0,.5); }}
#ty3 {{ top: 1222px; font: 600 38px/1.2 "Poppins"; color: rgba(255,244,224,.88); }}
#ctaw {{ position: absolute; top: 1318px; left: 0; right: 0; text-align: center; }}
#cta {{ display: inline-block; padding: 20px 40px 22px; border-radius: 60px; background: linear-gradient(#4a0f20, #2a0612); border: 6px solid var(--gold);
  font: 800 44px/1 "Poppins"; color: #fff; box-shadow: 0 16px 32px rgba(0,0,0,.45); }}
#cta b {{ color: var(--ink); background: var(--gold); padding: 2px 14px 4px; border-radius: 12px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
      {"".join(bok)}
      <div id="vig"></div>
      {"".join(spk)}
      <div id="main">
        <div id="card"><div id="cardi">{card_v}<div id="flash"></div></div></div>
        <div id="name"><div class="n1">Mahesh</div><div class="n2">MachBizz Marketers</div></div>
        <div id="bub"><div id="bubi">{bub_v}</div></div>
        {STK}
        {burst}
      </div>
      <div id="kickw"><span id="kick">REAL CLIENT REVIEW</span></div>
      <div id="hl"><div id="hl1">THEIR WHOLE TEAM GOT</div><div id="hl2">THIS FOR <b>DIWALI</b></div></div>
      <div id="stars">{stars}<div id="stsweep"></div></div>
      <div id="end">
        <div id="pol"><div class="ph">{end_v}</div></div>
        <div id="ty1" class="endt">Thank you,</div>
        <div id="ty2" class="endt">MachBizz Marketers</div>
        <div id="ty3" class="endt">for trusting us with your team's Diwali gifts</div>
        <div id="ctaw"><span id="cta">Want this for your team? DM <b>GIFT</b></span></div>
      </div>
      {"".join(cap_html)}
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
(ROOT / "index.html").write_text(page)
(ROOT / "plan/sfx_events.json").write_text(json.dumps(sorted(SFX, key=lambda e: e["t"]), indent=1))
(ROOT / "plan/captions.json").write_text(json.dumps([dict(t0=round(c["t0"], 3), t1=round(c["t1"], 3), text=" ".join(w["w"] for w in c["words"])) for c in CAPS], indent=1))
print("caps", len(CAPS), "sfx", len(SFX), "js", len(JS))
for c in CAPS:
    print(f'{c["t0"]:6.2f}-{c["t1"]:6.2f}  {" ".join(w["w"] for w in c["words"])}')
