"""Build index.html for the AI.NXTLVL "Studio" reel edit: the Blender render (assets/video/blender.mp4, 40 fps) under
HyperFrames overlays, all timed to the owner's VO (plan/vo_words.json).

  python3 build/make_index.py      -> index.html
"""
import html
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DUR = 48.0
FPS = 40
WORDS = json.loads((ROOT / "plan/vo_words.json").read_text())
FIX = {1.0: "makes", 1.24: "studio"}  # transcript capitalisation, as spoken
for _x in WORDS:
    _x["w"] = FIX.get(_x["s"], _x["w"])


def w(i):
    return WORDS[i]


def at(word, n=1):
    """Start time of the n-th occurrence of a word (case-insensitive, punctuation stripped)."""
    k = 0
    for x in WORDS:
        if x["w"].strip(".,!?").lower() == word.lower():
            k += 1
            if k == n:
                return x["s"]
    raise KeyError(word)


# ---------------------------------------------------------------- captions
def chunks():
    out, cur = [], []
    for i, x in enumerate(WORDS):
        cur.append(x)
        nxt = WORDS[i + 1] if i + 1 < len(WORDS) else None
        end_punct = x["w"][-1] in ".,!?"
        gap = nxt["s"] - x["e"] if nxt else 9
        if not nxt or len(cur) >= 4 or (end_punct and len(cur) >= 1) or gap > 0.35:
            out.append(cur)
            cur = []
    return out


CAPS = chunks()
CAP_HIDE = 44.40  # the CTA card says it from here


def cap_html():
    rows = []
    for ci, ch in enumerate(CAPS):
        spans = " ".join(f'<span class="cw" id="c{ci}w{wi}">{html.escape(x["w"])}</span>' for wi, x in enumerate(ch))
        rows.append(f'<div class="cap" id="c{ci}">{spans}</div>')
    return "\n        ".join(rows)


def cap_tl():
    t = []
    for ci, ch in enumerate(CAPS):
        s = ch[0]["s"]
        if s >= CAP_HIDE:
            continue
        nxt = CAPS[ci + 1][0]["s"] if ci + 1 < len(CAPS) else DUR
        e = min(nxt, ch[-1]["e"] + 0.6, CAP_HIDE)
        t.append(f'tl.fromTo("#c{ci}", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: 0.14, ease: "power2.out"}}, {s:.3f});')
        for wi, x in enumerate(ch):
            t.append(f'tl.set("#c{ci}w{wi}", {{color: "#c9a8ff"}}, {x["s"]:.3f});')
            t.append(f'tl.set("#c{ci}w{wi}", {{color: "#ffffff"}}, {min(x["e"] + 0.05, e):.3f});')
        t.append(f'tl.to("#c{ci}", {{opacity: 0, duration: 0.1}}, {max(s + 0.15, e - 0.1):.3f});')
    return "\n      ".join(t)


# ---------------------------------------------------------------- the flat "one prompt" star
def star_path(r=1.0, n=96, p=3.3, scale=150.0, cx=160.0, cy=160.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        x = math.copysign(abs(c) ** p, c) * r * scale + cx
        y = math.copysign(abs(s) ** p, s) * r * scale + cy
        pts.append(f"{x:.1f},{y:.1f}")
    return "M" + " L".join(pts) + " Z"


# ---------------------------------------------------------------- receipts panel lines (real values from anim.py)
RECEIPTS = [
    ("scene.py", "glass star · ethereal gradient", at("scene")),
    ("light", "key 3400 W · rim 2600 W · one core", at("light", 2)),
    ("camera", "85 mm · f/2 to f/1.4 rack · one dolly", at("camera", 2)),
    ("render", "Blender Cycles · 1080x1920 · 40 fps", at("renders")),
]
PROMPT = '/studio "the nxtlvl star, directed"'


def receipts_html():
    rows = [f'<div class="rl" id="r{i}"><span class="rk">{html.escape(k)}</span><span class="rv">{html.escape(v)}</span>'
            f'<span class="ok">done</span></div>' for i, (k, v, _) in enumerate(RECEIPTS)]
    return "\n            ".join(rows)


def receipts_tl():
    t0 = at("I")
    t = [f'tl.fromTo("#rcp", {{opacity: 0, y: 60}}, {{opacity: 1, y: 0, duration: 0.45, ease: "power3.out"}}, {t0:.3f});',
         f'tl.fromTo("#rcp-chip", {{opacity: 0, scale: 0.8}}, {{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)"}}, {at("skill"):.3f});']
    n = len(PROMPT)
    t.append(f'tl.fromTo("#rcp-typed", {{width: "0ch"}}, {{width: "{n}ch", duration: 1.25, ease: "steps({n})"}}, {t0 + 0.35:.3f});')
    for i, (_, _, s) in enumerate(RECEIPTS):
        t.append(f'tl.fromTo("#r{i}", {{opacity: 0, x: -24}}, {{opacity: 1, x: 0, duration: 0.25, ease: "power2.out"}}, {s:.3f});')
        t.append(f'tl.fromTo("#r{i} .ok", {{opacity: 0}}, {{opacity: 1, duration: 0.12}}, {s + 0.45:.3f});')
    # frame counter, stepped like a real render log
    c0, c1 = at("renders"), at("laptop") + 0.3
    steps = 24
    for k in range(steps + 1):
        f = round(1920 * k / steps)
        t.append(f'tl.set("#rcp-count", {{textContent: "frame {f:04d} / 1920"}}, {c0 + (c1 - c0) * k / steps:.3f});')
    t.append(f'tl.fromTo("#rcp-bar i", {{scaleX: 0}}, {{scaleX: 1, duration: {c1 - c0:.3f}, ease: "none"}}, {c0:.3f});')
    t.append(f'tl.fromTo("#rcp-gpu", {{opacity: 0, y: 10}}, {{opacity: 1, y: 0, duration: 0.25}}, {at("laptop"):.3f});')
    t.append(f'tl.to("#rcp", {{opacity: 0, y: 80, duration: 0.4, ease: "power2.in"}}, {41.56 - 0.1:.3f});')
    return "\n      ".join(t)


# ---------------------------------------------------------------- the four decisions
def title_tl(tid, start, end, tags):
    t = [f'tl.fromTo("#{tid} .num", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.25, ease: "power3.out"}}, {start:.3f});',
         f'tl.fromTo("#{tid} .word", {{opacity: 0, y: 40, clipPath: "inset(0 0 100% 0)"}}, '
         f'{{opacity: 1, y: 0, clipPath: "inset(0 0 0% 0)", duration: 0.4, ease: "power4.out"}}, {start + 0.06:.3f});']
    for i, s in enumerate(tags):
        t.append(f'tl.fromTo("#{tid} .tag:nth-child({i + 1})", {{opacity: 0, y: 16, scale: 0.92}}, '
                 f'{{opacity: 1, y: 0, scale: 1, duration: 0.22, ease: "back.out(2.2)"}}, {s:.3f});')
    t.append(f'tl.to("#{tid}", {{opacity: 0, duration: 0.12}}, {end - 0.12:.3f});')
    return "\n      ".join(t)


def build():
    flat0, flat1 = at("flat"), at("This")
    cut_c, cut_d, cut_e, cut_f, cut_g, cut_h = 10.46, 15.54, 20.88, 26.06, 30.38, 34.42
    land = 43.90
    cta = at("Comment")

    tl = []
    # hook proof on frame 1
    tl.append('tl.set("#hook", {opacity: 1}, 0);')
    tl.append('tl.fromTo("#hook .sub", {opacity: 0}, {opacity: 1, duration: 0.3}, 0.5);')
    tl.append(f'tl.set("#hook", {{opacity: 0}}, {flat0:.3f});')
    # flat star cut, then the split wipe back to the glass star
    tl.append(f'tl.set("#flat", {{opacity: 1}}, {flat0:.3f});')
    tl.append(f'tl.fromTo("#flatstar", {{x: -330, rotation: 0}}, {{x: 330, rotation: 90, duration: {flat1 - flat0 + 0.4:.3f}, ease: "none"}}, {flat0:.3f});')
    tl.append(f'tl.fromTo("#flat", {{clipPath: "inset(0 0 0 0%)"}}, {{clipPath: "inset(0 0 0 100%)", duration: 0.42, ease: "power3.inOut"}}, {flat1:.3f});')
    tl.append(f'tl.set("#wipe", {{opacity: 1}}, {flat1:.3f});')
    tl.append(f'tl.fromTo("#wipe", {{x: 0}}, {{x: 1080, duration: 0.42, ease: "power3.inOut"}}, {flat1:.3f});')
    tl.append(f'tl.set("#wipe", {{opacity: 0}}, {flat1 + 0.43:.3f});')
    tl.append(f'tl.set("#flat", {{opacity: 0}}, {flat1 + 0.43:.3f});')
    # same idea. / directed.
    tl.append(f'tl.fromTo("#same", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: 0.25}}, {at("Same"):.3f});')
    tl.append(f'tl.fromTo("#directed", {{opacity: 0, y: 30, filter: "blur(8px)"}}, {{opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "power3.out"}}, {at("Directed"):.3f});')
    tl.append(f'tl.to("#dir-block", {{opacity: 0, duration: 0.12}}, {cut_c - 0.12:.3f});')
    # not a longer prompt / 4 decisions
    tl.append(f'tl.fromTo("#longer", {{opacity: 0}}, {{opacity: 1, duration: 0.2}}, {at("not"):.3f});')
    tl.append(f'tl.fromTo("#longer .strike", {{scaleX: 0}}, {{scaleX: 1, duration: 0.3, ease: "power2.inOut"}}, {at("prompt") + 0.15:.3f});')
    tl.append(f'tl.to("#longer", {{opacity: 0.0, y: -20, duration: 0.25}}, {at("four") - 0.2:.3f});')
    tl.append(f'tl.fromTo("#four .big4", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)"}}, {at("four"):.3f});')
    tl.append(f'tl.fromTo("#four .fl", {{opacity: 0, y: 24}}, {{opacity: 1, y: 0, duration: 0.3, stagger: 0.12, ease: "power3.out"}}, {at("decisions"):.3f});')
    tl.append(f'tl.to("#four", {{opacity: 0, duration: 0.12}}, {cut_d - 0.12:.3f});')
    # the four titles
    tl.append(title_tl("t1", cut_d, cut_e, [at("winds"), at("overshoots"), at("settles")]))
    tl.append(title_tl("t2", cut_e, cut_f, [at("key"), at("rim"), at("bright")]))
    tl.append(title_tl("t3", cut_f, cut_g, [at("real"), at("move")]))
    tl.append(title_tl("t4", cut_g, cut_h, [at("sound") + 0.0, at("weight")]))
    # sound pulses on the two impacts
    tl.append('tl.set("#pulse", {opacity: 0, scale: 0.2}, 0);')
    for s in (30.88, 33.36):
        tl.append(f'tl.fromTo("#pulse", {{opacity: 0.9, scale: 0.2}}, {{opacity: 0, scale: 1.6, duration: 0.7, ease: "power2.out", immediateRender: false}}, {s:.3f});')
    # receipts
    tl.append(receipts_tl())
    # wordmark letters arrive as the star lands, then the CTA
    tl.append(f'tl.fromTo("#wm", {{opacity: 0, clipPath: "inset(0 100% 0 0)"}}, {{opacity: 1, clipPath: "inset(0 0% 0 0)", duration: 0.55, ease: "power3.out"}}, {land - 0.05:.3f});')
    tl.append(f'tl.fromTo("#flash", {{opacity: 0.55, scale: 0.3}}, {{opacity: 0, scale: 1.4, duration: 0.6, ease: "power2.out"}}, {land:.3f});')
    tl.append(f'tl.fromTo("#cta .c1", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.35, ease: "power3.out"}}, {cta:.3f});')
    tl.append(f'tl.fromTo("#cta .pill", {{opacity: 0, scale: 0.7}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)"}}, {at("studio", 4):.3f});')
    tl.append(f'tl.fromTo("#cta .c3", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.3}}, {at("send"):.3f});')
    tl.append(f'tl.to("#cta .pill", {{scale: 1.05, duration: 0.5, yoyo: true, repeat: 2, ease: "sine.inOut"}}, {at("skill", 2) + 0.3:.3f});')
    tl.append(cap_tl())
    tl.append(f"tl.set({{}}, {{}}, {DUR});")

    page = TEMPLATE
    for k, v in {
        "__DUR__": f"{DUR}", "__FPS__": str(FPS), "__CAPS__": cap_html(), "__STAR__": star_path(),
        "__PROMPT__": html.escape(PROMPT), "__RECEIPTS__": receipts_html(), "__TL__": "\n      ".join(tl),
    }.items():
        page = page.replace(k, v)
    (ROOT / "index.html").write_text(page)
    print("index.html written,", len(CAPS), "caption chunks")


TEMPLATE = r"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>AI.NXTLVL studio 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
@font-face { font-family: "Manrope"; font-weight: 200 800; src: url("assets/fonts/manrope.ttf"); }
@font-face { font-family: "Serif"; font-style: italic; font-weight: 400; src: url("assets/fonts/InstrumentSerif-Italic.ttf"); }
@font-face { font-family: "Mono"; font-weight: 700; src: url("assets/fonts/JetBrainsMono-Bold.ttf"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #07050f; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #07050f; }
#bg { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }
.layer { position: absolute; inset: 0; pointer-events: none; }
.shadow { text-shadow: 0 4px 34px rgba(7,5,15,.7), 0 2px 6px rgba(7,5,15,.5); }
.mono { font: 700 34px/1 "Mono"; letter-spacing: 2px; color: #c9a8ff; text-transform: uppercase; }
.hl { font: 800 92px/1 "Manrope"; color: #fff; letter-spacing: -3px; }
.serif { font: italic 400 150px/0.95 "Serif"; color: #c9a8ff; }
/* hook */
#hook { position: absolute; left: 60px; right: 60px; top: 290px; text-align: center; opacity: 0; }
#hook .sub { margin-top: 26px; }
/* flat star cut */
#flat { position: absolute; inset: 0; background: #262433; opacity: 0; }
#flat .lbl { position: absolute; left: 0; right: 0; top: 300px; text-align: center; color: #9c98b0; }
#flatstar { position: absolute; left: 380px; top: 800px; width: 320px; height: 320px; }
#wipe { position: absolute; left: 0; top: 0; width: 6px; height: 1920px; background: #fff; box-shadow: 0 0 40px #c9a8ff; opacity: 0; }
/* directed */
#dir-block { position: absolute; left: 60px; right: 60px; top: 300px; text-align: center; }
#same { opacity: 0; }
#directed { margin-top: 18px; opacity: 0; }
/* four decisions */
#longer { position: absolute; left: 60px; right: 60px; top: 330px; text-align: center; opacity: 0; }
#longer .t { position: relative; display: inline-block; font: 800 64px/1 "Manrope"; color: #fff; letter-spacing: -2px; }
#longer .strike { position: absolute; left: -8px; right: -8px; top: 50%; height: 7px; background: #c9a8ff; transform-origin: 0 50%; }
#four { position: absolute; left: 60px; right: 60px; top: 300px; text-align: center; }
#four .big4 { font: italic 400 300px/0.85 "Serif"; color: #c9a8ff; opacity: 0; }
#four .fl { font: 800 70px/1.08 "Manrope"; color: #fff; letter-spacing: -2px; opacity: 0; }
/* titles */
.title { position: absolute; left: 60px; right: 60px; top: 290px; text-align: center; }
.title .num { display: inline-block; font: 700 32px/1 "Mono"; color: #fff; background: #7a2ffb; padding: 10px 16px; border-radius: 8px; letter-spacing: 2px; opacity: 0; }
.title .word { display: block; margin-top: 16px; font: 800 132px/1 "Manrope"; color: #fff; letter-spacing: -5px; opacity: 0; }
.title .tags { margin-top: 26px; display: flex; justify-content: center; gap: 14px; flex-wrap: wrap; }
.tag { font: 700 30px/1 "Mono"; color: #e9dcff; padding: 12px 18px; border: 2px solid rgba(201,168,255,.55); border-radius: 40px;
  background: rgba(16,2,44,.55); opacity: 0; letter-spacing: 1px; }
#pulse { position: absolute; left: 290px; top: 760px; width: 500px; height: 500px; border-radius: 50%; border: 6px solid #c9a8ff; opacity: 0; }
/* receipts */
#rcp { position: absolute; left: 60px; right: 60px; top: 955px; padding: 24px 30px 24px; background: rgba(16,2,44,.86);
  border: 2px solid rgba(182,135,249,.45); border-radius: 26px; box-shadow: 0 30px 80px rgba(0,0,0,.45); opacity: 0; }
#rcp .bar { display: flex; align-items: center; gap: 12px; margin-bottom: 16px; }
#rcp .dot { width: 16px; height: 16px; border-radius: 50%; background: #3a2a63; }
#rcp-chip { margin-left: auto; font: 700 24px/1 "Mono"; color: #fff; background: #7a2ffb; padding: 9px 14px; border-radius: 8px; opacity: 0; }
#rcp .prompt { font: 700 30px/1.3 "Mono"; color: #fff; white-space: nowrap; margin-bottom: 18px; }
#rcp .prompt .gt { color: #b687f9; }
#rcp-typed { display: inline-block; overflow: hidden; vertical-align: bottom; white-space: nowrap; width: 0ch; }
.rl { display: flex; gap: 18px; font: 700 25px/1.6 "Mono"; color: #d9ccf5; opacity: 0; white-space: nowrap; }
.rl .rk { width: 150px; color: #b687f9; }
.rl .rv { flex: 1; overflow: hidden; }
.rl .ok { color: #8ff0c4; opacity: 0; }
#rcp .foot { display: flex; align-items: center; gap: 18px; margin-top: 18px; }
#rcp-count { font: 700 28px/1 "Mono"; color: #fff; width: 330px; }
#rcp-bar { flex: 1; height: 10px; border-radius: 6px; background: #2a1a4f; overflow: hidden; }
#rcp-bar i { display: block; height: 100%; background: linear-gradient(90deg, #7a2ffb, #c9a8ff); transform-origin: 0 50%; transform: scaleX(0); }
#rcp-gpu { margin-top: 12px; font: 700 26px/1 "Mono"; color: #8ff0c4; opacity: 0; }
/* finale */
#wm { position: absolute; left: 240px; top: 787px; width: 600px; opacity: 0; }
#flash { position: absolute; left: 697px; top: 730px; width: 200px; height: 200px; border-radius: 50%;
  background: radial-gradient(circle, rgba(220,238,255,.9) 0, rgba(201,168,255,.4) 35%, transparent 70%); opacity: 0; }
#cta { position: absolute; left: 60px; right: 60px; top: 1070px; text-align: center; }
#cta .c1 { font: 800 84px/1 "Manrope"; color: #fff; letter-spacing: -3px; opacity: 0; }
#cta .pill { display: inline-block; margin-top: 22px; font: 800 118px/1 "Manrope"; color: #fff; letter-spacing: -2px;
  background: #7a2ffb; padding: 18px 46px 26px; border-radius: 30px; box-shadow: 0 0 60px rgba(122,47,251,.55); opacity: 0; }
#cta .c3 { margin-top: 30px; opacity: 0; }
/* captions */
#caps { position: absolute; left: 60px; right: 60px; top: 1400px; height: 110px; }
.cap { position: absolute; left: 0; right: 0; top: 0; text-align: center; font: 800 64px/1.1 "Manrope"; color: #fff; letter-spacing: -1.5px; opacity: 0;
  text-shadow: 0 4px 26px rgba(7,5,15,.85), 0 2px 4px rgba(7,5,15,.7); }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="__DUR__" data-fps="__FPS__" data-width="1080" data-height="1920">
      <video id="bg" class="clip" src="assets/video/blender.mp4" data-start="0" data-duration="__DUR__" data-media-start="0" data-track-index="0" muted playsinline></video>
      <div class="layer clip" id="ov" data-start="0" data-duration="__DUR__" data-track-index="1">
        <div id="hook" class="shadow"><div class="hl">Made by Claude.</div><div class="mono sub">no AI video &middot; no After Effects</div></div>
        <div id="dir-block" class="shadow"><div id="same" class="mono">same idea.</div><div id="directed" class="serif">directed.</div></div>
        <div id="longer"><span class="t shadow">not a longer prompt<span class="strike"></span></span></div>
        <div id="four" class="shadow"><div class="big4">4</div><div class="fl">decisions a studio</div><div class="fl">makes on every shot</div></div>
        <div class="title shadow" id="t1"><span class="num">01</span><span class="word">Movement</span><div class="tags"><span class="tag">wind-up</span><span class="tag">overshoot</span><span class="tag">settle</span></div></div>
        <div class="title shadow" id="t2"><span class="num">02</span><span class="word">Light</span><div class="tags"><span class="tag">key</span><span class="tag">rim</span><span class="tag">one bright spot</span></div></div>
        <div class="title shadow" id="t3"><span class="num">03</span><span class="word">Camera</span><div class="tags"><span class="tag">85 mm &middot; f/1.4</span><span class="tag">one move</span></div></div>
        <div class="title shadow" id="t4"><span class="num">04</span><span class="word">Sound</span><div class="tags"><span class="tag">every move</span><span class="tag">weight</span></div></div>
        <div id="pulse"></div>
        <div id="rcp">
          <div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span id="rcp-chip">Claude skill</span></div>
          <div class="prompt"><span class="gt">&gt; </span><span id="rcp-typed">__PROMPT__</span></div>
            __RECEIPTS__
          <div class="foot"><span id="rcp-count">frame 0000 / 1920</span><span id="rcp-bar"><i></i></span></div>
          <div id="rcp-gpu">rendered on a laptop &middot; RTX 3050 4 GB</div>
        </div>
        <div id="flash"></div>
        <img id="wm" src="assets/img/wordmark-letters.png" alt="nxtlvl" />
        <div id="cta" class="shadow"><div class="c1">Comment</div><div class="pill">STUDIO</div><div class="mono c3">and I'll send you the skill</div></div>
        <div id="caps">
        __CAPS__
        </div>
      </div>
      <div class="layer clip" id="flatwrap" data-start="0" data-duration="__DUR__" data-track-index="2">
        <div id="flat"><div class="mono lbl">one prompt</div>
          <svg id="flatstar" viewBox="0 0 320 320"><path d="__STAR__" fill="#8b5cf6" /></svg></div>
        <div id="wipe"></div>
      </div>
      <audio id="mix" src="assets/audio/mix.mp3" data-start="0" data-duration="__DUR__" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });
      __TL__
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""

if __name__ == "__main__":
    build()
