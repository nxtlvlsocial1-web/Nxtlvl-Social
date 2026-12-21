"""Writes the six Ely Tarot 2027 life-question reels (30 s, 1080x1920) to build/out/<ep>.html and copies one to index.html.
Captions and 3D cue times come from the voiceover's whisper word timings (plan/words_<ep>.json, build/voice.py);
the caption text is the script itself (build/scripts.py). The 3D layer is y27.js; it reads window.__CFG.
python3 build/make.py [preg|job|house|marry|reunion|pressure]   (default preg)"""
import difflib, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import EPISODES, PULL, chunks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, TOTAL = 1080, 1920, 30.0
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


# Extra silence inserted before a chunk (seconds; "lead" = before the first word). Gives the problem and the reveal room to
# breathe; build/mix_audio.py cuts the voiceover at the same points. Every reel runs TOTAL seconds (under 35).
COMMON = {"Ely pulled one card for you.": 0.5, "Ask Ely": 0.5, "Ely Tarot.": 0.7}
STRETCH = {
    "preg": {"lead": 0.9, "Every family function,": 0.5, "The Empress.": 1.0, "New life.": 0.7, "Your story is not late.": 0.4},
    "job": {"lead": 0.9, "Zero replies.": 0.5, "Will 2027 finally be your year at work?": 0.6, "The Wheel of Fortune.": 1.0,
            "The wheel is turning.": 0.7, "A door you stopped watching": 0.4},
    "house": {"lead": 0.9, "Rent going up again.": 0.6, "Will 2027 give you a home of your own?": 0.5, "The Emperor.": 1.0,
              "Strong foundations.": 0.7, "2027 is the year you lay the first brick.": 0.4},
    "marry": {"lead": 0.9, "When is yours?": 0.4, "Will 2027 be your year?": 0.6, "The Lovers.": 1.0, "Not just a match on paper.": 0.7,
              "A real choice,": 0.2},
    "reunion": {"lead": 0.8, "Will 2027 bring you back together?": 0.4, "The Sun.": 1.0, "Warmth returns.": 0.7},
    "pressure": {"lead": 0.8, "Everyone has an opinion.": 0.3, "In 2027, whose life are you living?": 0.5, "Strength.": 1.0,
                 "Quiet courage.": 0.7, "Choosing your own path,": 0.3},
}


def stretch(ep):
    sp = dict(STRETCH.get(ep, {}))
    for k, v in COMMON.items():
        sp.setdefault(k, v)
    return sp


def vo_timing(ep):
    """-> list of (start, end, text, [word starts]) per chunk, in voiceover-file seconds."""
    words = json.load(open(os.path.join(ROOT, f"plan/words_{ep}.json")))
    wt = [norm(w[0]) for w in words]
    ch = chunks(ep)
    toks, owner = [], []
    for ci, (_, txt) in enumerate(ch):
        for w in txt.split():
            toks.append(norm(w)); owner.append(ci)
    m = {}
    for a, b, n in difflib.SequenceMatcher(None, toks, wt, autojunk=False).get_matching_blocks():
        for k in range(n):
            m[a + k] = b + k
    # unmatched script tokens: interpolate between matched neighbours
    st, en = [None] * len(toks), [None] * len(toks)
    for i in range(len(toks)):
        if i in m:
            st[i], en[i] = words[m[i]][1], words[m[i]][2]
    for i in range(len(toks)):
        if st[i] is None:
            prev = next((j for j in range(i - 1, -1, -1) if st[j] is not None), None)
            nxt = next((j for j in range(i + 1, len(toks)) if st[j] is not None), None)
            a = en[prev] if prev is not None else 0.0
            b = st[nxt] if nxt is not None else a + 0.4
            st[i] = en[i] = a + (b - a) * 0.5
    out = []
    for ci, (_, txt) in enumerate(ch):
        idx = [i for i in range(len(toks)) if owner[i] == ci]
        out.append((st[idx[0]], en[idx[-1]], txt, [st[i] for i in idx]))
    return out


def timing(ep):
    """Chunks in timeline seconds after the stretch, and the voiceover cut points [(vo_time, extra_silence)]."""
    vt, sp = vo_timing(ep), stretch(ep)
    shift, out, cuts = sp.get("lead", 0.0), [], []
    for i, (a, b, txt, ws) in enumerate(vt):
        e = (sp.get(txt) or next((v for k, v in sp.items() if k != 'lead' and txt.startswith(k)), 0.0)) if i else 0.0
        if e:
            cuts.append(((vt[i - 1][1] + a) / 2, e)); shift += e
        out.append((a + shift, b + shift, txt, [w + shift for w in ws]))
    return out, cuts


def find(tm, text):
    for c in tm:
        if c[2] == text:
            return c
    raise KeyError(text)


# ------------------------------------------------------------------ per-episode overlays and 3D cues
def pick_row(T, keys, top, labels):
    xs = [220, 540, 860]
    extra = "".join(f'        <div class="rowlab" style="left:{x - 80}px; top:{top}px">{n}</div>\n' for n, x in zip(labels, xs))
    anims = [f'tl.fromTo(".rowlab", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.3, stagger: 0.07, ease: E }}, {T[keys[0]] + 0.5:.2f});',
             f'tl.to(".rowlab", {{ opacity: 0, duration: 0.2 }}, {T[keys[1]] - 0.2:.2f});']
    return extra, anims


CARD = {"preg": ("THE EMPRESS", "new life, gentle beginnings"), "job": ("THE WHEEL", "of fortune is turning"),
        "house": ("THE EMPEROR", "strong foundations"), "marry": ("THE LOVERS", "a choice of the heart"),
        "reunion": ("THE SUN", "warmth returns"), "pressure": ("STRENGTH", "quiet courage")}
ASK = {"preg": "about your 2027", "job": "about your career", "house": "about your home", "marry": "about love in 2027",
       "reunion": "about your reunion", "pressure": "for guidance"}
# problem headlines: [(chunk that starts it, lines)]; the first one starts at 0
PROBLEM = {
    "preg": [(None, [("hh gold", "GOOD NEWS", 112), ("hh gold", "IN 2027?", 112)]),
             ("Every family function,", [("hh gold", "THE SAME", 112), ("hh gold", "QUESTION", 112)])],
    "job": [(None, [("hh gold", "50 APPLICATIONS", 84), ("hh gold", "0 REPLIES", 112)]),
            ("Will 2027 finally be your year at work?", [("hh gold", "YOUR YEAR", 112), ("hh gold", "AT WORK?", 112)])],
    "house": [(None, [("hh gold", "SHIFTING", 112), ("hh gold", "AGAIN?", 112)]),
              ("Will 2027 give you a home of your own?", [("hh gold", "A HOME OF", 108), ("hh gold", "YOUR OWN?", 108)])],
    "marry": [(None, [("hh gold", "WHEN IS", 120), ("hh gold", "YOURS?", 120)]),
              ("Will 2027 be your year?", [("hh gold", "YOUR YEAR", 112), ("hh gold", "IN 2027?", 112)])],
    "reunion": [(None, [("hh gold", "SO FAR", 120), ("hh gold", "AWAY", 120)]),
                ("Will 2027 bring you back together?", [("hh gold", "TOGETHER", 112), ("hh gold", "IN 2027?", 112)])],
    "pressure": [(None, [("hh gold", "LOG KYA", 120), ("hh gold", "KAHENGE?", 120), ("wh", "what will people say", 60)]),
                 ("In 2027, whose life are you living?", [("hh gold", "WHOSE LIFE", 108), ("hh gold", "IS IT?", 120)])],
}
MUSIC = {"preg": ("music_hope_piano.mp3", 0.0, -12), "job": ("music_spiritual.mp3", 40.0, -12), "house": ("music_mystical.mp3", 20.0, -13),
         "marry": ("music_hope_piano.mp3", 62.0, -12), "reunion": ("music_spiritual.mp3", 120.0, -12), "pressure": ("music_mystical.mp3", 0.0, -13)}


def spec(ep, tm):
    s = lambda txt: find(tm, txt)[0]
    ch = [c[2] for c in tm]
    name = EPISODES[ep]["chunks"][[i for i, c in enumerate(EPISODES[ep]["chunks"]) if c == PULL][0] + 1][1]
    ask = next(c for c in ch if c.startswith("Ask Ely"))
    T = dict(pull=s("Ely pulled one card for you."), card=s(name), after=tm[ch.index(name) + 1][0], ask=s(ask), end=s("Ely Tarot."))
    # every chunk start, for the 3D cues (c0, c1, ...)
    T.update({f"c{i}": c[0] for i, c in enumerate(tm)})
    hl, prob = [], PROBLEM[ep]
    starts = [0.0] + [s(k) + 0.05 for k, _ in prob[1:]]
    for i, (_, lines) in enumerate(prob):
        b = starts[i + 1] - 0.2 if i + 1 < len(prob) else T["pull"] - 0.2
        hl.append((starts[i], b, lines, 262 if len(lines) > 2 else 270))
    big, small = CARD[ep]
    hl.append((T["card"] + 0.5, T["ask"] - 0.2, [("hh gold", big, 112 if len(big) < 12 else 96), ("wh", small, 60)], 270))
    hl.append((T["ask"] + 0.05, T["end"] - 0.15, [("hh gold", "ASK ELY", 120), ("wh", ASK[ep], 60)], 270))
    extra, anims = "", []
    sfx = [("whoosh", T["pull"] - 0.15, -14), ("glimmer", T["pull"] + 0.3, -12), ("riserhit", T["card"] - 0.7, -16),
           ("flip", T["card"] + 0.05, -8), ("chime", T["card"] + 0.15, -10), ("sparkle", T["ask"], -16),
           ("singing_bowl", T["end"], -12), ("bell_long", T["end"] + 0.2, -20)]
    if ep == "preg":
        sfx += [("flip", 0.9 + i * 0.55, -22) for i in range(7)] + [("fairy", T["after"], -18)]
    elif ep == "job":
        sfx += [("shuffle", 0.4, -16), ("shuffle", 3.0, -20)]
    elif ep == "house":
        sfx += [("shuffle", T["c1"] + 0.1, -10), ("shuffle", T["pull"] + 0.4, -16)]
    elif ep == "marry":
        sfx += [("sparkle", T["c2"], -18), ("glimmer", T["after"] - 0.3, -14)]
    elif ep == "reunion":
        sfx += [("fairy", 0.0, -22), ("glimmer", T["after"], -14)]
    elif ep == "pressure":
        sfx += [("whoosh", T["c1"], -20), ("whoosh", T["c4"], -18), ("riserhit", T["pull"] - 0.4, -18)]
    return T, hl, extra, anims, MUSIC[ep], sfx


CSS = """
@font-face { font-family: "Cinzel"; font-weight: 400 900; src: url("assets/fonts/Cinzel.ttf"); }
@font-face { font-family: "Inter"; font-weight: 100 900; src: url("assets/fonts/Inter.ttf"); }
@font-face { font-family: "Playfair"; font-style: italic; font-weight: 400 900; src: url("assets/fonts/PlayfairItalic.ttf"); }
/* Ely Tarot: site theme #13072E, logo gold -> rose -> violet (brands/elytarot/brand.md); Cinzel titles, Playfair italic, Inter */
:root { --night: #13072e; --gold: #f5c35a; --rose: #f06bb4; --violet: #a678f0; --cream: #fff4e6; }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #05030c; }
#root { position: relative; width: 100%; height: 100%; overflow: hidden; font-family: "Inter"; color: var(--cream); background: #05030c; }
.full { position: absolute; inset: 0; }
.abs { position: absolute; }
#gl { position: absolute; inset: 0; width: 1080px; height: 1920px; display: block; }
#topshade { background: linear-gradient(180deg, rgba(8,2,22,.55) 0%, rgba(8,2,22,.15) 20%, rgba(8,2,22,0) 30%, rgba(8,2,22,0) 64%, rgba(8,2,22,.35) 80%, rgba(8,2,22,.6) 100%); }
#grain { opacity: .05; mix-blend-mode: overlay; }
#vignette { background: radial-gradient(115% 75% at 50% 46%, rgba(0,0,0,0) 55%, rgba(4,1,12,.6) 100%); }
.line { display: block; }
.hl { position: absolute; left: 50px; width: 980px; text-align: center; }
.hh { font-family: "Cinzel"; font-weight: 800; line-height: 1.06; letter-spacing: .02em; }
.gold { background: linear-gradient(180deg, #fff6d6 0%, #ffd77a 45%, #f0a83a 100%); -webkit-background-clip: text; background-clip: text; color: transparent;
  filter: drop-shadow(0 3px 2px rgba(10,3,30,.9)) drop-shadow(0 0 12px rgba(8,2,24,.8)) drop-shadow(0 0 22px rgba(245,170,60,.45)); }
.wh { font-family: "Playfair"; font-style: italic; font-weight: 600; line-height: 1.2; margin-top: .15em; color: #fff8ec; text-shadow: 0 4px 22px rgba(6,2,20,.9), 0 0 2px rgba(6,2,20,.9); }
.cz { font-family: "Cinzel"; font-weight: 700; letter-spacing: .1em; color: var(--gold); text-shadow: 0 3px 16px rgba(6,2,20,.9); }
.num { position: absolute; width: 120px; text-align: center; font: 800 112px/1 "Cinzel"; color: #ffe2a0; text-shadow: 0 0 30px rgba(245,170,60,.85), 0 4px 10px rgba(8,2,24,.9); opacity: 0; }
.rowlab { position: absolute; width: 160px; text-align: center; font: 700 30px/1 "Inter"; letter-spacing: .08em; color: var(--gold); opacity: 0; }
.rowlab { padding: 10px 0 8px; border-radius: 999px; background: rgba(12,4,30,.78); border: 1.5px solid rgba(245,195,90,.6); }
.cap { position: absolute; left: 60px; width: 960px; top: 1330px; text-align: center; opacity: 0; }
.cap .pill { display: inline-block; padding: 12px 28px 10px; font-size: 44px; line-height: 1.36; border-radius: 22px; background: rgba(12,4,30,.76); border: 1px solid rgba(245,195,90,.25);
  font-family: "Inter"; font-weight: 600; color: #fff; box-shadow: 0 10px 30px rgba(0,0,0,.3); }
.cap .w { display: inline-block; color: #fff; }
.cnt { position: absolute; left: 340px; top: 700px; width: 400px; text-align: center; font: 900 420px/1 "Cinzel"; color: #ffe6a8; opacity: 0;
  text-shadow: 0 0 40px rgba(245,170,60,.95), 0 0 120px rgba(245,120,40,.6), 0 8px 18px rgba(8,2,24,.9); }
.yr { letter-spacing: .04em; }
.disc { display: flex; align-items: center; justify-content: center; border-radius: 50%;
  background: radial-gradient(circle, #fffaf0 0%, #fff1dc 62%, #f6dcae 100%); box-shadow: 0 0 0 4px rgba(245,195,90,.75), 0 0 60px rgba(245,195,90,.6); }
#logoWrap { left: 460px; top: 262px; width: 160px; height: 160px; opacity: 0; } #logo { width: 138px; height: 138px; }
#eName { top: 440px; font-size: 64px; }
#eLine { top: 530px; }
#btn { position: absolute; left: 190px; top: 1318px; width: 700px; height: 118px; display: flex; align-items: center; justify-content: center; border-radius: 999px;
  background: linear-gradient(135deg, #ffe39a 0%, #f5c35a 40%, #e08a2a 100%); color: var(--night); font: 800 58px/1 "Inter";
  box-shadow: 0 0 0 4px rgba(255,240,200,.25), 0 24px 60px rgba(245,170,60,.45), inset 0 3px 0 rgba(255,255,255,.6); opacity: 0; }
#bio { position: absolute; left: 60px; width: 960px; top: 1462px; text-align: center; font: 700 40px/1 "Inter"; color: #fff; opacity: 0; }
#bio svg { width: .8em; height: .8em; vertical-align: -.1em; margin-left: .25em; }
"""

JS_HEAD = """
      const tl = gsap.timeline({ paused: true });
      const E = "power3.out";
      const capEls = Array.from(document.querySelectorAll(".cap"));
      capEls.forEach((c, i) => {
        const [a, b] = c.dataset.t.split(",").map(Number);
        const next = capEls[i + 1] ? Number(capEls[i + 1].dataset.t.split(",")[0]) : 999;
        tl.fromTo(c, { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.16, ease: E }, Math.max(0, a - 0.05));
        tl.to(c, { opacity: 0, duration: 0.12, ease: "power1.in" }, Math.min(b + 0.25, next - 0.14));
        // karaoke: the word being spoken turns gold
        const ws = Array.from(c.querySelectorAll(".w"));
        ws.forEach((w, j) => {
          const t0 = Number(w.dataset.w);
          tl.fromTo(w, { color: "#ffffff" }, { color: "#ffd36e", duration: 0.08, ease: "none", immediateRender: false }, t0);
          if (ws[j + 1]) tl.to(w, { color: "#ffffff", duration: 0.12, ease: "none" }, Number(ws[j + 1].dataset.w));
        });
      });
      document.querySelectorAll(".hl[data-t]").forEach((h) => {
        const [a, b] = h.dataset.t.split(",").map(Number);
        const kids = h.querySelectorAll(".line");
        tl.fromTo(kids[0], { opacity: 0, scale: a < 0.05 ? 1.0 : 0.8, filter: a < 0.05 ? "blur(0px)" : "blur(8px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "back.out(1.6)" }, a);
        Array.from(kids).slice(1).forEach((k, j) => tl.fromTo(k, { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.32, ease: E }, a + 0.14 + j * 0.12));
        tl.to(h, { opacity: 0, y: -16, duration: 0.2, ease: "power2.in" }, b);
      });
"""


def build(ep):
    tm, cuts = timing(ep)
    T, hl, extra, anims, music, sfx = spec(ep, tm)
    end = T["end"]
    out = []
    out.append(f'      <div id="world" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-layout-ignore>\n        <canvas id="gl" width="{W}" height="{H}"></canvas>\n      </div>')
    out.append(f'      <div id="topshade" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-layout-ignore></div>')
    out.append(f'      <div id="heads" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="3">')
    for i, (a, b, lines, top) in enumerate(hl):
        out.append(f'        <div id="h{i+1}" class="hl" data-t="{a:.2f},{b:.2f}" style="top:{top}px">')
        for cls, txt, size in lines:
            out.append(f'          <span class="line {cls}" style="font-size:{size}px">{txt}</span>')
        out.append("        </div>")
    out.append(extra.rstrip("\n")) if extra else None
    out.append("      </div>")
    out.append(f'      <div id="s_end" class="clip full" data-start="{end:.2f}" data-duration="{TOTAL - end:.2f}" data-track-index="4">')
    out.append('        <div id="logoWrap" class="abs disc"><img id="logo" src="assets/img/logo.png" alt="Ely Tarot logo" /></div>')
    out.append('        <div id="eName" class="hl cz">ELY TAROT</div>')
    out.append('        <div id="eLine" class="hl"><span class="line hh gold" style="font-size:80px">WHEN YOU NEED</span><span class="line hh gold" style="font-size:80px">DIVINE GUIDANCE</span></div>')
    out.append('        <div id="btn">elytarot.com</div>')
    out.append('        <div id="bio">Link in bio<svg viewBox="0 0 40 40"><path d="M20 6v26M8 21l12 12 12-12" stroke="#f5c35a" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>')
    out.append("      </div>")
    out.append(f'      <div id="caps" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="5">')
    for (a, b, txt, wst) in tm:
        if a >= end - 0.05:
            break  # the end card carries the tagline
        ws = " ".join(f'<span class="w" data-w="{w:.2f}">{t}</span>' for t, w in zip(txt.split(), wst))
        out.append(f'        <div class="cap" data-t="{a:.2f},{b:.2f}"><span class="pill">{ws}</span></div>')
    out.append("      </div>")
    out.append(f'      <svg id="grain" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="6" viewBox="0 0 {W} {H}" data-layout-ignore>\n'
               f'        <filter id="nz"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="17" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>\n'
               f'        <rect width="{W}" height="{H}" filter="url(#nz)"/>\n      </svg>')
    out.append(f'      <div id="vignette" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="7" data-layout-ignore></div>')
    out.append(f'      <audio id="mix" src="assets/audio/mix_{ep}.wav" data-start="0" data-duration="{TOTAL}" data-track-index="8" data-volume="1"></audio>')
    js = [JS_HEAD] + ["      " + a for a in anims]
    el = end + 0.75
    js.append(f"""      tl.fromTo("#logoWrap", {{ opacity: 0, scale: 0.4, rotation: -30 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.6, ease: "back.out(1.7)" }}, {end + 0.05:.2f});
      tl.fromTo("#logoWrap", {{ boxShadow: "0 0 0 4px rgba(245,195,90,.7), 0 0 30px rgba(245,195,90,.35)" }}, {{ boxShadow: "0 0 0 4px rgba(245,195,90,.9), 0 0 70px rgba(245,195,90,.8)", duration: 0.9, ease: "sine.inOut", repeat: {int((TOTAL - end - 0.7) / 0.9) - 1}, yoyo: true, immediateRender: false }}, {end + 0.7:.2f});
      tl.fromTo("#eName", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: E }}, {end + 0.25:.2f});
      tl.fromTo("#eLine", {{ opacity: 0, scale: 0.8, filter: "blur(8px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "back.out(1.6)" }}, {el:.2f});
      tl.fromTo("#btn", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }}, {el + 0.9:.2f});
      tl.fromTo("#btn", {{ scale: 1 }}, {{ scale: 1.06, duration: 0.45, ease: "sine.inOut", repeat: {int((TOTAL - el - 1.6) / 0.45) - 1}, yoyo: true, immediateRender: false }}, {el + 1.4:.2f});
      tl.fromTo("#bio", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: E }}, {el + 1.6:.2f});
      tl.fromTo("#bio svg", {{ y: 0 }}, {{ y: 9, duration: 0.4, ease: "sine.inOut", repeat: 5, yoyo: true }}, {el + 2.0:.2f});
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);""")
    cfg = dict(W=W, H=H, ep=ep, T={k: round(v, 3) for k, v in T.items()}, card=EPISODES[ep]["card"])
    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>Ely Tarot 2027 {ep}: {EPISODES[ep]["title"]}</title>
    <!-- generated by build/make.py ({ep}); edit the spec there, not this file -->
    <script src="assets/vendor/gsap.min.js"></script>
    <script type="importmap">
      {{ "imports": {{ "three": "./assets/vendor/three/build/three.module.js", "three/addons/": "./assets/vendor/three/examples/jsm/" }} }}
    </script>
    <style>{CSS}    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{chr(10).join(o for o in out if o)}
    </div>
    <script>window.__CFG = {json.dumps(cfg, separators=(",", ":"))};</script>
    <script type="module" src="y27.js"></script>
    <script>{''.join(x + chr(10) for x in js)}    </script>
  </body>
</html>
"""
    audio = dict(music=music, sfx=sfx, total=TOTAL, lead=stretch(ep).get("lead", 0.0), cuts=cuts)
    return html, audio


if __name__ == "__main__":
    pick = sys.argv[1] if len(sys.argv) > 1 else "preg"
    os.makedirs(os.path.join(ROOT, "build/out"), exist_ok=True)
    for ep in EPISODES:
        html, audio = build(ep)
        open(os.path.join(ROOT, "build/out", f"{ep}.html"), "w").write(html)
        json.dump(audio, open(os.path.join(ROOT, "build/out", f"{ep}.audio.json"), "w"), indent=1)
    shutil.copyfile(os.path.join(ROOT, "build/out", f"{pick}.html"), os.path.join(ROOT, "index.html"))
    print("wrote", len(EPISODES), "compositions; index.html =", pick)
