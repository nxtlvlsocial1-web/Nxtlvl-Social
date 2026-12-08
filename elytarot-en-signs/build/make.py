"""Writes the four compositions of the English Ely Tarot "Signs" reel from one spec:
  build/out/{full,cut30}-{9x16,16x9}.html; index.html (the only root composition) is a copy of one of them, default full-9x16
python3 build/make.py [index-version]      e.g.  python3 build/make.py cut30-16x9   (then check / snapshot see that version)
The 3D layer (cardscene.js) reads window.__CFG, written here per version. Times are seconds on the voiceover
(whisper word timings, plan/SCRIPT_EN.md). Footage: one woman (Ivan S on Pexels) for the opening, credits in plan/credits.md."""
import json, os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NO = 1e4

# ------------------------------------------------------------------ versions
def vid(id_, src, start, dur, ms, pos="50% 50%", land=False):
    return dict(id=id_, src=f"assets/video/pexels/{src}.mp4", start=start, dur=dur, ms=ms, pos=pos, land=land)

def L(cls, text, size, id_=None):
    return (cls, text, size, id_)

def hl(id_, top, lines, lt=None, cls=""):
    return dict(id=id_, top=top, lt=lt, lines=lines, cls=cls)

FULL = dict(
    total=76.0, mix="assets/audio/mix_full.wav",
    T=dict(s3d=15.3, beam=16.9, sanket=19.42, tarot=20.23, madhyam=23.05, ely=25.06, fan=33.2, lifeEnd=34.17,
           gyan=34.52, samajh=36.08, rahasya=37.57, cEnd=39.25, jawab=47.75, universe=48.5, der=49.70, wEnd=50.6,
           phone=51.87, choose=53.10, pick=54.24, dekhiye=56.18, pickEnd=59.09, kismat=59.24, samjhiye=61.71, whEnd=64.4,
           end=69.75, total=76.0),
    LIFE=[["sun", 29.40], ["lovers", 30.20], ["chariot", 31.63], ["wheel", 32.59]],
    FOOT=[[0, 15.3], [39.31, 43.6], [45.4, 47.75], [50.6, 51.87], [64.41, 69.75]],
    RING=[[0, [0, 0, 0, 1, 2.7]], [24.9, [0, 0, 0, 1, 2.7]], [25.8, [0, 0.55, -4.2, 0.45, 2.7]], [39.3, [0, 0.55, -4.2, 0.45, 2.7]],
          [43.6, [0, 0, 0, 1, 2.9]], [45.0, [0, 0, 0, 1, 3.3]], [45.4, [0, 0, 0, 0, 3.3]]],
    SPIN=[[22.5, 25.0, 1.6], [43.6, 45.4, 4.5]],
    CAM=[[15.3, [0, 0.5, 9.8], [0, 0.4, 0]], [16.9, [0, 0.3, 8.8], [0, 0.6, 0]], [21.5, [0, 0.9, 7.9], [0, 0.1, 0]], [24.9, [0, 1.6, 6.3], [0, 0, 0]],
         [25.7, [0, 0.25, 5.4], [0, 0.1, 0]], [34.3, [0, 0.25, 5.0], [0, 0.1, 0]], [35.0, [0, 0.3, 4.95], [0, 0.18, 0]], [39.3, [0, 0.3, 4.6], [0, 0.18, 0]],
         [43.6, [0, 0.6, 8.8], [0, 0, 0]], [44.8, [0, 2.2, 7.4], [0, 0, 0]], [45.4, [0, 3.6, 5.6], [0, 0, -0.5]],
         [47.75, [0, 0, 6.2], [0, 0, 0]], [49.9, [0, 0, 5.1], [0, 0, 0]], [50.6, [0, 0, 4.9], [0, 0, 0]],
         [51.87, [0, 0.2, 5.0], [0, 0.05, 0]], [57.0, [0, 0.2, 4.55], [0, 0.05, 0]], [59.1, [0, 0.2, 4.4], [0, 0.08, 0]],
         [59.24, [0, 0.15, 5.0], [0, 0.05, 0]], [64.4, [0, 0.15, 4.4], [0, 0.05, 0]],
         [69.75, [0, 0.5, 6.0], [0, 0.35, 0]], [76.0, [0, 0.5, 6.4], [0, 0.35, 0]]],
    dropStep=0.16,
    videos=[vid("v1", 6689149, 0, 1.95, 0.5, "50% 35%"), vid("v2", 6689156, 1.95, 2.3, 2.2, "50% 60%"),
            vid("v3", 6689305, 4.25, 1.75, 1.0), vid("v4", 6689311, 6.0, 2.1, 1.0), vid("v5", 6689160, 8.1, 2.9, 3.0, "50% 40%"),
            vid("v6", 6689316, 11.0, 4.3, 6.0, "50% 40%"), vid("v7", 7049146, 39.31, 4.29, 0.5, "50% 40%"),
            vid("v8", 4071182, 45.4, 2.35, 3.0, "62% 50%", land=True), vid("v9", 6689309, 50.6, 1.27, 2.0, "50% 55%"),
            vid("v10", 7179779, 64.41, 1.67, 5.0, land=True), vid("v11", 7689253, 66.08, 3.67, 3.0, land=True)],
    fadeOut=[("v6", 14.95)],
    flashes=[15.25, 25.0, 43.55, 47.7, 59.19, 69.7],
    scenes=[
        (0, 4.25, [hl("h1", 250, [L("wh", "Have you ever felt like this?", 76, "h1a"), L("hh gold", "A THOUSAND QUESTIONS", 96, "h1b")])], "q"),
        (4.25, 1.75, [hl("h2", 960, [L("wh", "Life stuck at", 80), L("hh gold", "A CROSSROADS?", 92, "h2b")])], None),
        (6.0, 5.0, [hl("h3", 250, [L("wh", "What do I do next?", 76, "h3a"), L("hh gold", "WHO DO YOU ASK?", 90, "h3b"), L("wh", "Who can you trust?", 76, "h3c")])], None),
        (11.0, 4.3, [hl("h4", 960, [L("wh", "Reconnect with the energy", 70, "h4a"), L("hh gold", "THAT IS ALWAYS WITH YOU", 80, "h4b")])], None),
        (15.3, 4.9, [hl("h5", 250, [L("wh", "When the universe answers,", 74, "h5a"), L("hh gold", "IT SPEAKS IN SIGNS", 100, "h5b")])], None),
        (20.2, 4.8, [hl("h6", 250, [L("hh gold", "TAROT CARDS", 118, "h6a"), L("sub", "carry its signs and messages to you", 46, "h6b")])], None),
        (25.0, 4.3, [hl("h7", 380, [L("cz", "ELY TAROT", 64, "h7a"), L("sub", "helps you discover", 50, "h7b"), L("hh gold", "WHAT THE SIGNS MEAN", 68, "h7c")], lt=260)], "elyMini"),
        (29.3, 4.9, [hl(f"a{i+1}", 250, [L("hh gold", w, 128), L("cz", c, 38)], cls="area")
                     for i, (w, c) in enumerate([("LIFE", "THE SUN"), ("LOVE", "THE LOVERS"), ("CAREER", "THE CHARIOT"), ("FUTURE", "WHEEL OF FORTUNE")])], None),
        (34.2, 5.1, [hl("h9", 270, [L("sub", "Guided by", 52), L("hh gold", "DEEP INSIGHT", 100)])], None),
        (39.31, 4.29, [hl("h10", 230, [L("sub", "Gain", 56), L("hh gold", "A FRESH PERSPECTIVE", 92, "h10b"), L("sub", "on every question you have", 46, "h10c")])], None),
        (43.6, 1.8, [hl("h11", 300, [L("wh", "Remember...", 100)])], None),
        (45.4, 2.35, [hl("h12", 260, [L("wh", "The answer you've been", 70), L("hh gold", "SEARCHING FOR", 92), L("wh", "all over the world...", 70)])], None),
        (47.75, 2.85, [hl("h13", 240, [L("sub", "The universe", 60), L("hh gold", "ALREADY HAS IT", 100, "h13b")]), hl("h13c", 260, [L("wh", "So why wait?", 100)])], None),
        (50.6, 2.5, [hl("h14", 250, [L("hh gold", "PICK UP YOUR PHONE", 96)]), hl("h14b", 250, [L("wh", "Open", 86), L("cz", "ELY TAROT", 62)], lt=200)], "phone"),
        (53.1, 6.1, [hl("h15", 250, [L("hh gold", "CHOOSE YOUR CARD", 104), L("sub", "with your question in mind", 50)]),
                     hl("h15b", 240, [L("sub", "The universe's message", 54), L("hh gold", "THE STAR", 118), L("pill sub", "Hope · a new light", 40)])], None),
        (59.2, 5.2, [hl("h16", 250, [L("wh", "When the pages of fate", 74), L("hh gold", "DON'T MAKE SENSE", 94)]),
                     hl("h16b", 250, [L("cz", "ELY TAROT", 64), L("hh gold", "HELPS YOU READ THE SIGNS", 84)])], None),
        (64.41, 5.34, [hl("h17", 260, [L("wh", "It's more than a game.", 90)]),
                       hl("h17b", 250, [L("sub", "A mystical way to feel", 54), L("hh gold", "THE SIGNS OF THE UNIVERSE", 86)])], None),
    ],
    labels=(34.2, 5.1, [(2, "Tarot wisdom"), (9, "Spiritual insight"), (17, "Cosmic mysteries")]),
    end=(69.75, 6.25, 71.0),
    caps=[(0.18, 1.8, "Have you ever felt like this?"), (1.95, 4.1, "A <em>thousand questions</em> on your mind,"),
          (4.28, 5.9, "your life stuck at a crossroads,"), (6.02, 8.0, "and no idea what to do next?"),
          (8.18, 10.9, "Who do you ask? Who can you trust?"), (11.04, 15.0, "That's the moment to reconnect with the <em>energy</em> that is always with you."),
          (15.3, 16.85, "Because, they say,"), (16.98, 19.95, "when the universe answers, it speaks through <em>signs</em>."),
          (20.23, 22.95, "And <em>tarot cards</em> are one of the ways"), (23.05, 24.0, "those signs and messages reach you."),
          (25.06, 29.0, "With <em>Ely Tarot</em>, discover what those mysterious signs mean"),
          (29.09, 31.5, "for your life, your relationships,"), (31.63, 33.6, "your career, and your future."),
          (33.73, 37.45, "Drawing on deep tarot wisdom, spiritual insight,"), (37.57, 39.2, "and the mysteries of the cosmos,"),
          (39.31, 43.3, "gain a <em>fresh perspective</em>, and a whole new way to understand your questions."),
          (43.62, 47.6, "Remember... the answer you've been searching for all over the world,"),
          (47.76, 49.5, "the <em>universe</em> already has it."), (49.7, 51.8, "So why wait? Pick up your phone,"),
          (51.87, 53.0, "open <em>Ely Tarot</em>,"), (53.1, 56.0, "and choose your card with your question in mind."),
          (56.18, 59.0, "Then see what message the universe has for you."), (59.24, 61.6, "When the pages of fate don't make sense,"),
          (61.71, 64.2, "let <em>Ely Tarot</em> help you read the signs."), (64.41, 66.0, "It's more than a game."),
          (66.08, 69.5, "It's a mystical way to feel the signs of the universe."), (69.75, 71.85, "<em>Ely Tarot</em>. When you need divine guidance.")],
    anims="""
      tl.fromTo("#h1a", { scale: 1.08 }, { scale: 1, duration: 1.0, ease: "power2.out" }, 0);
      pop("#h1b", 1.9);
      QS.forEach(([s, t], i) => {
        tl.fromTo(s, { opacity: 0, scale: 0.4, rotation: i % 2 ? 20 : -20 }, { opacity: 0.85, scale: 1, rotation: 0, duration: 0.5, ease: "back.out(2)" }, t);
        tl.to(s, { y: -40, duration: 3.4 - t, ease: "sine.inOut" }, t);
      });
      out("#h1", 4.1);
      rise("#h2", 4.3); pop("#h2b", 4.95);
      tl.fromTo("#h2b", { x: 0 }, { x: 8, duration: 0.06, repeat: 5, yoyo: true, ease: "none", immediateRender: false }, 5.4);
      out("#h2", 5.85);
      rise("#h3a", 6.05); pop("#h3b", 8.18); pop("#h3c", 9.44); out("#h3", 10.85);
      rise("#h4a", 11.1); pop("#h4b", 13.4); out("#h4", 15.15);
      rise("#h5a", 16.95); pop("#h5b", 19.42, BIG); out("#h5", 20.05);
      pop("#h6a", 20.27, BIG); rise("#h6b", 23.05); out("#h6", 24.85);
      pop("#elyMini", 25.1, { opacity: 0, scale: 0.3, rotation: -40 });
      rise("#h7a", 25.15); rise("#h7b", 25.6); pop("#h7c", 27.3); out(["#h7", "#elyMini"], 29.15);
      areas([29.40, 30.20, 31.63, 32.59], 34.0);
      rise("#h9", 34.55);
      [["#lb1", 34.52], ["#lb2", 36.08], ["#lb3", 37.57]].forEach(([s, t]) => tl.fromTo(s, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.3, ease: E }, t + 0.35));
      out("#h9", 39.1);
      rise("#h10 .sub", 39.35); pop("#h10b", 39.75); rise("#h10c", 41.3); out(["#h10", "#h10c"], 43.45);
      pop("#h11", 43.65); out("#h11", 45.25);
      rise("#h12", 45.45); out("#h12", 47.6);
      rise("#h13 .sub", 47.8); pop("#h13b", 48.4, BIG); out("#h13", 49.55);
      pop("#h13c", 49.72); out("#h13c", 50.45);
      pop("#h14", 50.62); out("#h14", 51.75);
      phone(51.9, 52.45, 52.95); rise("#h14b", 51.92);
      pop("#h15 .hh", 53.15); rise("#h15 .sub", 54.9); out("#h15", 56.0);
      rise("#h15b .sub", 56.2); pop("#h15b .hh", 56.7, BIG); rise("#h15b .pill", 57.4); out("#h15b", 59.05);
      rise("#h16", 59.3); out("#h16", 61.55); rise("#h16b .cz", 61.75); pop("#h16b .hh", 62.5); out("#h16b", 64.25);
      pop("#h17", 64.45); out("#h17", 65.95); rise("#h17b .sub", 66.1); pop("#h17b .hh", 67.7); out("#h17b", 69.6);
""",
)

CUT = dict(
    total=28.0, mix="assets/audio/mix_cut30.wav",
    T=dict(s3d=4.2, beam=4.6, sanket=6.15, tarot=7.66, fan=11.8, lifeEnd=12.6,
           phone=13.8, choose=15.1, pick=16.72, dekhiye=17.9, pickEnd=20.4, end=20.5, total=28.0),
    LIFE=[["lovers", 9.61], ["chariot", 10.28], ["wheel", 11.16]],
    FOOT=[[0, 4.2], [12.6, 13.8]],
    RING=[[0, [0, 0, 0, 1, 2.7]], [8.9, [0, 0, 0, 1, 2.7]], [9.6, [0, 0.55, -4.2, 0.45, 2.7]], [12.5, [0, 0.55, -4.2, 0.45, 2.7]], [12.6, [0, 0.55, -4.2, 0, 2.7]]],
    SPIN=[[6.8, 9.3, 1.6]],
    CAM=[[4.2, [0, 0.5, 9.8], [0, 0.4, 0]], [4.6, [0, 0.3, 8.8], [0, 0.6, 0]], [7.0, [0, 0.9, 7.9], [0, 0.1, 0]], [8.9, [0, 1.6, 6.3], [0, 0, 0]],
         [9.6, [0, 0.25, 5.4], [0, 0.1, 0]], [12.6, [0, 0.25, 5.0], [0, 0.1, 0]], [13.8, [0, 0.2, 5.0], [0, 0.05, 0]],
         [17.5, [0, 0.2, 4.55], [0, 0.05, 0]], [20.4, [0, 0.2, 4.4], [0, 0.08, 0]], [20.5, [0, 0.5, 6.0], [0, 0.35, 0]], [28.0, [0, 0.5, 6.4], [0, 0.35, 0]]],
    dropStep=0.12,
    videos=[vid("v1", 6689156, 0, 2.45, 2.0, "50% 60%"), vid("v2", 6689160, 2.45, 1.75, 3.5, "50% 40%"), vid("v3", 6689309, 12.6, 1.2, 2.0, "50% 55%")],
    fadeOut=[("v2", 3.85)],
    flashes=[4.15, 9.35, 20.45],
    scenes=[
        (0, 2.45, [hl("h1", 250, [L("hh gold", "A THOUSAND QUESTIONS", 112, "h1b")])], "q"),
        (2.45, 1.75, [hl("h2", 250, [L("wh", "And no one to ask?", 92)])], None),
        (4.2, 3.2, [hl("h5", 250, [L("wh", "The universe answers", 76, "h5a"), L("hh gold", "IN SIGNS", 124, "h5b")])], None),
        (7.4, 2.0, [hl("h6", 250, [L("hh gold", "TAROT", 134, "h6a"), L("sub", "helps you read them", 50, "h6b")])], None),
        (9.4, 3.2, [hl(f"a{i+1}", 250, [L("hh gold", w, 128), L("cz", c, 38)], cls="area")
                    for i, (w, c) in enumerate([("LOVE", "THE LOVERS"), ("CAREER", "THE CHARIOT"), ("FUTURE", "WHEEL OF FORTUNE")])], None),
        (12.6, 2.4, [hl("h14b", 250, [L("wh", "Open", 86), L("cz", "ELY TAROT", 62)], lt=200)], "phone"),
        (15.0, 5.5, [hl("h15", 250, [L("sub", "Ask your question", 52), L("hh gold", "PICK A CARD", 116)]),
                     hl("h15b", 240, [L("sub", "The universe's message", 54), L("hh gold", "THE STAR", 118), L("pill sub", "Hope · a new light", 40)])], None),
    ],
    labels=None,
    end=(20.5, 7.5, 21.5),
    caps=[(0.43, 2.1, "A <em>thousand questions</em>..."), (2.59, 3.75, "And no one to ask?"),
          (4.6, 6.9, "They say the universe answers through <em>signs</em>."), (7.66, 9.2, "<em>Tarot</em> helps you read them."),
          (9.61, 11.95, "Love. Career. Your future."), (13.2, 14.6, "Open <em>Ely Tarot</em>."),
          (15.1, 17.4, "Ask your question and pick a card."), (17.9, 20.2, "See what the universe has for you."),
          (20.9, 22.35, "<em>Ely Tarot</em>. When you need divine guidance.")],
    anims="""
      tl.fromTo("#h1b", { scale: 1.14 }, { scale: 1, duration: 1.2, ease: "power2.out" }, 0);
      QS.forEach(([s, t], i) => {
        tl.fromTo(s, { opacity: 0, scale: 0.4, rotation: i % 2 ? 20 : -20 }, { opacity: 0.85, scale: 1, rotation: 0, duration: 0.5, ease: "back.out(2)" }, t * 0.6);
        tl.to(s, { y: -40, duration: 2.4 - t * 0.6, ease: "sine.inOut" }, t * 0.6);
      });
      out("#h1", 2.3);
      pop("#h2", 2.55); out("#h2", 4.05);
      rise("#h5a", 4.6); pop("#h5b", 6.1, BIG); out("#h5", 7.25);
      pop("#h6a", 7.62, BIG); rise("#h6b", 8.2); out("#h6", 9.25);
      areas([9.61, 10.28, 11.16], 12.45);
      rise("#h14b", 13.15);
      phone(13.85, 14.45, 14.95);
      rise("#h15 .sub", 15.1); pop("#h15 .hh", 16.6); out("#h15", 17.75);
      rise("#h15b .sub", 17.9); pop("#h15b .hh", 18.4, BIG); rise("#h15b .pill", 19.1); out("#h15b", 20.35);
""",
)

VERSIONS = {"full": FULL, "cut30": CUT}
ASPECTS = {"9x16": dict(W=1080, H=1920, fov=40, off=0, fanY=0.5, k=1.0),
           "16x9": dict(W=1920, H=1080, fov=30, off=400, fanY=0.05, k=0.74)}
QPOS = {"9x16": [(120, 640, 120, 0.3), (860, 560, 150, 0.7), (780, 900, 90, 2.0), (170, 980, 100, 2.4)],
        "16x9": [(1230, 190, 90, 0.3), (1730, 260, 110, 0.7), (1700, 700, 70, 2.0), (1250, 760, 80, 2.4)]}

# ------------------------------------------------------------------ CSS
BASE_CSS = """
@font-face { font-family: "Cinzel"; font-weight: 400 900; src: url("assets/fonts/Cinzel.ttf"); }
@font-face { font-family: "Inter"; font-weight: 100 900; src: url("assets/fonts/Inter.ttf"); }
@font-face { font-family: "Playfair"; font-style: italic; font-weight: 400 900; src: url("assets/fonts/PlayfairItalic.ttf"); }
/* Ely Tarot: site theme #13072E, logo gold -> rose -> violet (brands/elytarot/brand.md); Cinzel titles, Playfair italic, Inter */
:root { --night: #13072e; --gold: #f5c35a; --rose: #f06bb4; --violet: #a678f0; --cream: #fff4e6; }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: __W__px; height: __H__px; overflow: hidden; background: #05030c; }
#root { position: relative; width: 100%; height: 100%; overflow: hidden; font-family: "Inter"; color: var(--cream); background: #05030c; }
.full { position: absolute; inset: 0; }
.abs { position: absolute; }
.shot { position: absolute; inset: 0; width: __W__px; height: __H__px; object-fit: cover; filter: saturate(1.06) contrast(1.06) brightness(.88); transform-origin: 50% 45%; }
#gl { position: absolute; inset: 0; width: __W__px; height: __H__px; display: block; mix-blend-mode: screen; }
#mood { background: radial-gradient(90% 60% at 50% 40%, rgba(240,107,180,.10), rgba(90,40,160,.18) 70%); mix-blend-mode: soft-light; }
#grain { opacity: .05; mix-blend-mode: overlay; }
#flash { background: radial-gradient(circle at __FX__ 48%, #fffaf0 0%, #ffe6b0 40%, rgba(245,195,90,.0) 85%); opacity: 0; mix-blend-mode: screen; }
.line { display: block; }
.hh { font-family: "Cinzel"; font-weight: 800; line-height: 1.08; letter-spacing: .02em; }
.gold { background: linear-gradient(180deg, #fff6d6 0%, #ffd77a 45%, #f0a83a 100%); -webkit-background-clip: text; background-clip: text; color: transparent;
  filter: drop-shadow(0 3px 2px rgba(10,3,30,.9)) drop-shadow(0 0 12px rgba(8,2,24,.8)) drop-shadow(0 0 22px rgba(245,170,60,.45)); }
.wh { font-family: "Playfair"; font-style: italic; font-weight: 600; line-height: 1.15; color: #fff8ec; text-shadow: 0 4px 22px rgba(6,2,20,.85), 0 0 2px rgba(6,2,20,.9); }
.sub { font-family: "Inter"; font-weight: 700; line-height: 1.25; color: #fff8ec; text-shadow: 0 4px 22px rgba(6,2,20,.9); }
.cz { font-family: "Cinzel"; font-weight: 700; letter-spacing: .1em; color: var(--gold); text-shadow: 0 3px 16px rgba(6,2,20,.9); }
.pill { display: inline-block; padding: .25em .75em .2em; border-radius: 999px; background: rgba(12,4,30,.72); border: 1.5px solid rgba(245,195,90,.6); margin-top: .3em; }
.q { position: absolute; font: 800 120px/1 "Cinzel"; color: rgba(255,230,180,.9); text-shadow: 0 0 30px rgba(245,170,60,.8); opacity: 0; }
.cap { position: absolute; text-align: center; opacity: 0; }
.cap span { display: inline-block; border-radius: 22px; background: rgba(12,4,30,.74); border: 1px solid rgba(245,195,90,.22); font-family: "Inter"; font-weight: 600; color: #fff; box-shadow: 0 10px 30px rgba(0,0,0,.3); }
.cap em { font-style: normal; color: var(--gold); }
.lab { position: absolute; left: -999px; top: -999px; width: 0; height: 0; }
.lab b { position: absolute; width: 340px; left: -170px; top: 4px; text-align: center; opacity: 0; }
.lab i { display: inline-block; font-style: normal; border-radius: 999px; background: rgba(12,4,30,.78); border: 1.5px solid rgba(245,195,90,.65); font-family: "Inter"; font-weight: 700; color: var(--gold); white-space: nowrap; }
#phone { position: absolute; left: 0; top: 0; width: 420px; height: 840px; border-radius: 58px; background: #0b0518; border: 10px solid #2a2240;
  box-shadow: 0 0 0 2px rgba(245,195,90,.5), 0 40px 90px rgba(0,0,0,.6), 0 0 80px rgba(166,120,240,.35); overflow: hidden; opacity: 0; }
#screen { position: absolute; inset: 0; background: radial-gradient(120% 70% at 50% 25%, #3a1670 0%, #1a0840 55%, #13072e 100%); }
#notch { position: absolute; left: 140px; top: 14px; width: 120px; height: 30px; border-radius: 20px; background: #05030c; }
#pLogo { position: absolute; left: 135px; top: 120px; width: 130px; height: 130px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
  background: radial-gradient(circle, #fffaf0 0%, #fff1dc 62%, #f6dcae 100%); box-shadow: 0 0 0 3px rgba(245,195,90,.75), 0 0 40px rgba(245,195,90,.6); }
#pLogo img { width: 112px; height: 112px; }
#pName { position: absolute; left: 0; width: 100%; top: 278px; text-align: center; font: 700 40px/1 "Cinzel"; letter-spacing: .12em; }
#pAsk { position: absolute; left: 34px; width: 332px; top: 380px; height: 84px; border-radius: 22px; background: rgba(255,255,255,.08); border: 1.5px solid rgba(245,195,90,.45);
  font: 500 28px/84px "Inter"; color: rgba(255,244,230,.8); padding-left: 24px; white-space: nowrap; overflow: hidden; }
#pBtn { position: absolute; left: 34px; width: 332px; top: 500px; height: 84px; border-radius: 999px; background: linear-gradient(135deg, #ffe39a 0%, #f5c35a 45%, #e08a2a 100%);
  font: 800 32px/84px "Inter"; color: var(--night); text-align: center; }
#pCards { position: absolute; left: 0; width: 100%; top: 630px; display: flex; justify-content: center; gap: 16px; }
#pCards s { width: 78px; height: 130px; border-radius: 8px; background: linear-gradient(160deg, #2c0f5c, #13072e); border: 2px solid #e2b04a; }
#tap { position: absolute; left: 200px; top: 542px; width: 20px; height: 20px; margin: -10px; border-radius: 50%; background: rgba(255,255,255,.75); opacity: 0; }
.disc { display: flex; align-items: center; justify-content: center; border-radius: 50%;
  background: radial-gradient(circle, #fffaf0 0%, #fff1dc 62%, #f6dcae 100%); box-shadow: 0 0 0 3px rgba(245,195,90,.75), 0 0 40px rgba(245,195,90,.6); }
#logoWrap { opacity: 0; box-shadow: 0 0 0 4px rgba(245,195,90,.75), 0 0 60px rgba(245,195,90,.6); }
#btn { display: flex; align-items: center; justify-content: center; border-radius: 999px; background: linear-gradient(135deg, #ffe39a 0%, #f5c35a 40%, #e08a2a 100%); color: var(--night);
  font-family: "Inter"; font-weight: 800; box-shadow: 0 0 0 4px rgba(255,240,200,.25), 0 24px 60px rgba(245,170,60,.45), inset 0 3px 0 rgba(255,255,255,.6); opacity: 0; }
#bio { text-align: center; font-family: "Inter"; font-weight: 700; color: #fff; opacity: 0; }
#bio svg { width: .8em; height: .8em; vertical-align: -.1em; margin-left: .25em; }
"""
PORTRAIT_CSS = """
#tint { background: linear-gradient(180deg, rgba(19,7,46,.74) 0%, rgba(19,7,46,.22) 32%, rgba(40,10,60,.06) 55%, rgba(19,7,46,.5) 76%, rgba(10,3,26,.8) 100%); }
#vignette { background: radial-gradient(115% 75% at 50% 46%, rgba(0,0,0,0) 55%, rgba(4,1,12,.6) 100%); }
.hl { position: absolute; left: 50px; width: 980px; text-align: center; }
.cap { left: 60px; width: 960px; top: 1350px; }
.cap span { padding: 12px 28px 10px; font-size: 42px; line-height: 1.38; }
.lab i { padding: 8px 18px 6px; font-size: 30px; line-height: 1.25; }
#phoneBox { left: 330px; top: 470px; width: 420px; height: 840px; }
#elyMini { left: 490px; top: 250px; width: 100px; height: 100px; } #elyMini img { width: 86px; height: 86px; }
#logoWrap { left: 455px; top: 190px; width: 170px; height: 170px; } #logo { width: 146px; height: 146px; }
#eName { top: 385px; font-size: 70px; }
#eLine { top: 480px; }
#btn { left: 170px; top: 1300px; width: 740px; height: 124px; font-size: 62px; }
#bio { left: 60px; width: 960px; top: 1460px; font-size: 42px; }
"""
LANDSCAPE_CSS = """
#tint { background: linear-gradient(90deg, rgba(19,7,46,.86) 0%, rgba(19,7,46,.62) 30%, rgba(19,7,46,.12) 52%, rgba(19,7,46,0) 70%),
                    linear-gradient(180deg, rgba(10,3,26,0) 70%, rgba(10,3,26,.7) 100%); }
#vignette { background: radial-gradient(90% 95% at 55% 50%, rgba(0,0,0,0) 55%, rgba(4,1,12,.6) 100%); }
.bgv { position: absolute; inset: -40px; width: 2000px; height: 1160px; object-fit: cover; filter: blur(34px) brightness(.6) saturate(1.15); }
.panel { position: absolute; left: 1192px; top: 0; width: 608px; height: 1080px; object-fit: cover; filter: saturate(1.06) contrast(1.06) brightness(.9);
  box-shadow: 0 0 0 2px rgba(245,195,90,.35), 0 0 90px rgba(0,0,0,.7); transform-origin: 50% 45%; }
.hl { position: absolute; left: 80px; width: 800px; text-align: center; }
.cap { left: 200px; width: 1520px; top: 925px; }
.cap span { padding: 10px 26px 9px; font-size: 40px; line-height: 1.34; }
.lab i { padding: 6px 15px 5px; font-size: 25px; line-height: 1.25; }
#phoneBox { left: 1150px; top: 120px; width: 420px; height: 840px; transform: scale(.88); transform-origin: 50% 50%; }
#elyMini { left: 430px; top: 140px; width: 100px; height: 100px; } #elyMini img { width: 86px; height: 86px; }
#logoWrap { left: 395px; top: 120px; width: 170px; height: 170px; } #logo { width: 146px; height: 146px; }
#eName { top: 318px; font-size: 62px; }
#eLine { top: 405px; }
#btn { left: 180px; top: 660px; width: 600px; height: 104px; font-size: 50px; }
#bio { left: 80px; width: 800px; top: 795px; font-size: 36px; }
"""

# ------------------------------------------------------------------ JS shared by every version
JS_HEAD = """
      const tl = gsap.timeline({ paused: true });
      const E = "power3.out";
      const BIG = { opacity: 0, scale: 1.3, filter: "blur(10px)" };
      const capEls = Array.from(document.querySelectorAll(".cap"));
      capEls.forEach((c, i) => {
        const [a, b] = c.dataset.t.split(",").map(Number);
        const next = capEls[i + 1] ? Number(capEls[i + 1].dataset.t.split(",")[0]) : 999;
        tl.fromTo(c, { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.18, ease: E }, Math.max(0, a - 0.05));
        tl.to(c, { opacity: 0, duration: 0.12, ease: "power1.in" }, Math.min(b + 0.08, next - 0.2));
      });
      const pop = (sel, t, from = { opacity: 0, scale: 0.75, filter: "blur(8px)" }) => {
        const { filter, ...rest } = from;
        tl.fromTo(sel, rest, { opacity: 1, scale: 1, rotation: 0, y: 0, duration: 0.42, ease: "back.out(1.6)" }, t);
        if (filter) tl.fromTo(sel, { filter }, { filter: "blur(0px)", duration: 0.32, ease: "power2.out" }, t);
      };
      const rise = (sel, t) => tl.fromTo(sel, { opacity: 0, y: 22 }, { opacity: 1, y: 0, duration: 0.3, ease: E }, t);
      const out = (sel, t) => tl.to(sel, { opacity: 0, y: -18, duration: 0.2, ease: "power2.in" }, t);
      const areas = (AT, tEnd) => AT.forEach((t, i) => {
        pop(`#a${i + 1}`, t - 0.05, { opacity: 0, scale: 1.25, filter: "blur(8px)" });
        if (i < AT.length - 1) tl.to(`#a${i + 1}`, { opacity: 0, scale: 0.85, duration: 0.15 }, AT[i + 1] - 0.18);
        else out(`#a${i + 1}`, tEnd);
      });
      const phone = (tIn, tTap, tOut) => {
        tl.fromTo("#phone", { opacity: 0, y: 160, rotation: -6 }, { opacity: 1, y: 0, rotation: 0, duration: 0.45, ease: "back.out(1.4)" }, tIn);
        tl.fromTo("#pAsk", { borderColor: "rgba(245,195,90,.45)" }, { borderColor: "rgba(245,195,90,1)", duration: 0.3 }, tIn + 0.35);
        tl.fromTo("#tap", { opacity: 0, scale: 0.5 }, { opacity: 0.9, scale: 3, duration: 0.35, ease: "power2.out" }, tTap);
        tl.to("#tap", { opacity: 0, duration: 0.2 }, tTap + 0.35);
        tl.fromTo("#pBtn", { scale: 1 }, { scale: 0.94, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, tTap);
        tl.to(["#phone", "#h14b"], { opacity: 0, y: -30, duration: 0.25, ease: "power2.in" }, tOut);
      };
"""

def build(ver, asp):
    S, A = VERSIONS[ver], ASPECTS[asp]
    W, H, k, land = A["W"], A["H"], A["k"], asp == "16x9"
    total = S["total"]
    px = lambda v: int(round(v * k))
    out = []
    # footage
    vids, pushes = [], []
    for v in S["videos"]:
        common = f'src="{v["src"]}" muted playsinline data-start="{v["start"]}" data-duration="{v["dur"]}" data-media-start="{v["ms"]}"'
        if land and not v["land"]:
            vids.append(f'      <video id="{v["id"]}bg" class="clip bgv" {common} data-track-index="0"></video>')
            vids.append(f'      <video id="{v["id"]}" class="clip panel" {common} data-track-index="1" style="object-position:{v["pos"]}"></video>')
        else:
            vids.append(f'      <video id="{v["id"]}" class="clip shot" {common} data-track-index="0" style="object-position:{v["pos"]}"></video>')
        pushes.append([f'#{v["id"]}', v["start"], v["dur"]])
    out += vids
    out.append(f'      <div id="mood" class="clip full" data-start="0" data-duration="{total}" data-track-index="2" data-layout-ignore></div>')
    out.append(f'      <div id="tint" class="clip full" data-start="0" data-duration="{total}" data-track-index="2" data-layout-ignore></div>')
    out.append(f'      <div id="world" class="clip full" data-start="0" data-duration="{total}" data-track-index="3" data-layout-ignore>\n        <canvas id="gl" width="{W}" height="{H}"></canvas>\n      </div>')
    out.append(f'      <div id="flash" class="clip full" data-start="0" data-duration="{total}" data-track-index="3" data-layout-ignore></div>')
    if S["labels"]:
        a, d, labs = S["labels"]
        out.append(f'      <div id="labs" class="clip full" data-start="{a}" data-duration="{d}" data-track-index="4" data-layout-ignore>')
        for i, (c, txt) in enumerate(labs):
            out.append(f'        <div class="lab" data-card3d="{c}"><b id="lb{i+1}"><i>{txt}</i></b></div>')
        out.append("      </div>")
    # headline scenes
    for n, (a, d, hls, extra) in enumerate(S["scenes"]):
        out.append(f'      <div id="s{n+1}" class="clip full" data-start="{a}" data-duration="{d}" data-track-index="5">')
        if extra == "elyMini":
            out.append('        <div id="elyMini" class="abs disc"><img src="assets/img/logo.png" alt="Ely Tarot logo" /></div>')
        if extra == "phone":
            out.append('        <div id="phoneBox" class="abs"><div id="phone">\n          <div id="screen"></div><div id="notch"></div>\n'
                       '          <div id="pLogo"><img src="assets/img/logo.png" alt="" /></div>\n          <div id="pName" class="cz">ELY TAROT</div>\n'
                       '          <div id="pAsk"><span>Your question...</span></div>\n          <div id="pBtn">Pick a card</div>\n'
                       '          <div id="pCards"><s></s><s></s><s></s></div>\n          <div id="tap"></div>\n        </div></div>')
        for h in hls:
            top = (h["lt"] if h["lt"] is not None else 240) if land else h["top"]
            cls = ("hl " + h["cls"]).strip()
            out.append(f'        <div id="{h["id"]}" class="{cls}" style="top:{top}px">')
            for (c, txt, size, id_) in h["lines"]:
                ida = f' id="{id_}"' if id_ else ""
                if c.startswith("pill"):
                    out.append(f'          <span class="line"{ida}><span class="{c}" style="font-size:{px(size)}px">{txt}</span></span>')
                else:
                    out.append(f'          <span class="line {c}"{ida} style="font-size:{px(size)}px">{txt}</span>')
            out.append("        </div>")
        if extra == "q":
            for i, (x, y, fs, _) in enumerate(QPOS[asp]):
                out.append(f'        <span class="q" id="q{i+1}" style="left:{x}px; top:{y}px; font-size:{fs}px">?</span>')
        out.append("      </div>")
    # end card
    ea, ed, eline_t = S["end"]
    out.append(f'      <div id="s_end" class="clip full" data-start="{ea}" data-duration="{ed}" data-track-index="6">')
    out.append('        <div id="logoWrap" class="abs disc"><img id="logo" src="assets/img/logo.png" alt="Ely Tarot logo" /></div>')
    out.append('        <div id="eName" class="hl cz">ELY TAROT</div>')
    out.append(f'        <div id="eLine" class="hl"><span class="line hh gold" style="font-size:{px(84)}px">WHEN YOU NEED</span><span class="line hh gold" style="font-size:{px(84)}px">DIVINE GUIDANCE</span></div>')
    out.append('        <div id="btn" class="abs">elytarot.com</div>')
    out.append('        <div id="bio" class="abs">Link in bio<svg viewBox="0 0 40 40"><path d="M20 6v26M8 21l12 12 12-12" stroke="#f5c35a" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>')
    out.append("      </div>")
    # captions
    out.append(f'      <div id="caps" class="clip full" data-start="0" data-duration="{total}" data-track-index="7">')
    for (a, b, txt) in S["caps"]:
        out.append(f'        <div class="cap" data-t="{a},{b}"><span>{txt}</span></div>')
    out.append("      </div>")
    out.append(f'      <svg id="grain" class="clip full" data-start="0" data-duration="{total}" data-track-index="8" viewBox="0 0 {W} {H}" data-layout-ignore>\n'
               f'        <filter id="nz"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="17" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>\n'
               f'        <rect width="{W}" height="{H}" filter="url(#nz)"/>\n      </svg>')
    out.append(f'      <div id="vignette" class="clip full" data-start="0" data-duration="{total}" data-track-index="9" data-layout-ignore></div>')
    out.append(f'      <audio id="mix" src="{S["mix"]}" data-start="0" data-duration="{total}" data-track-index="10" data-volume="1"></audio>')

    # timeline JS
    js = [JS_HEAD]
    js.append(f"      const QS = {json.dumps([[f'#q{i+1}', q[3]] for i, q in enumerate(QPOS[asp])])};")
    js.append(f"      {json.dumps(pushes)}.forEach(([s, t, d]) => tl.fromTo(s, {{ scale: 1.0 }}, {{ scale: 1.09, duration: d, ease: \"none\" }}, t));")
    for (vid_, t) in S["fadeOut"]:
        sels = [f"#{vid_}"] + ([f"#{vid_}bg"] if land and not next(v for v in S["videos"] if v["id"] == vid_)["land"] else [])
        js.append(f"      tl.to({json.dumps(sels)}, {{ opacity: 0, duration: 0.35, ease: \"power1.in\" }}, {t});")
    js.append(f"      {json.dumps(S['flashes'])}.forEach((t) => {{\n        tl.fromTo(\"#flash\", {{ opacity: 0 }}, {{ opacity: 0.75, duration: 0.1, ease: \"power2.out\", immediateRender: false }}, t);\n        tl.to(\"#flash\", {{ opacity: 0, duration: 0.45, ease: \"power2.in\" }}, t + 0.1);\n      }});")
    for (a, b) in S["FOOT"]:
        if a > 0: js.append(f'      tl.to("#tint", {{ opacity: 1, duration: 0.01 }}, {a - 0.01:.2f});')
        js.append(f'      tl.to("#tint", {{ opacity: 0.55, duration: 0.25 }}, {b:.2f});')
    js.append(S["anims"])
    t0 = ea
    js.append(f"""      tl.fromTo("#logoWrap", {{ opacity: 0, scale: 0.4, rotation: -30 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.6, ease: "back.out(1.7)" }}, {t0 + 0.05:.2f});
      tl.fromTo("#logoWrap", {{ boxShadow: "0 0 0 4px rgba(245,195,90,.7), 0 0 30px rgba(245,195,90,.35)" }}, {{ boxShadow: "0 0 0 4px rgba(245,195,90,.9), 0 0 70px rgba(245,195,90,.8)", duration: 0.9, ease: "sine.inOut", repeat: {int((total - t0 - 0.7) / 0.9) - 1}, yoyo: true, immediateRender: false }}, {t0 + 0.7:.2f});
      rise("#eName", {t0 + 0.2:.2f});
      pop("#eLine", {eline_t:.2f});
      tl.fromTo("#btn", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }}, {eline_t + 1.1:.2f});
      tl.fromTo("#btn", {{ scale: 1 }}, {{ scale: 1.06, duration: 0.45, ease: "sine.inOut", repeat: {int((total - eline_t - 1.8) / 0.45) - 1}, yoyo: true, immediateRender: false }}, {eline_t + 1.6:.2f});
      tl.fromTo("#bio", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: E }}, {eline_t + 1.9:.2f});
      tl.fromTo("#bio svg", {{ y: 0 }}, {{ y: 9, duration: 0.4, ease: "sine.inOut", repeat: 5, yoyo: true }}, {eline_t + 2.3:.2f});
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);""")

    cfg = dict(W=W, H=H, fov=A["fov"], ringScale=0.78 if land else 1, viewOffsetX=A["off"], fanY=A["fanY"], dropStep=S["dropStep"],
               T={**{kk: vv for kk, vv in S["T"].items()}}, LIFE=S["LIFE"], FOOT=S["FOOT"], RING=S["RING"], SPIN=S["SPIN"], CAM=S["CAM"])
    css = (BASE_CSS + (LANDSCAPE_CSS if land else PORTRAIT_CSS)).replace("__W__", str(W)).replace("__H__", str(H)).replace("__FX__", "62%" if land else "50%")
    title = f"Ely Tarot signs EN {ver} {asp}"
    html = f"""<!doctype html>
<html lang="en" data-resolution="{'landscape' if land else 'portrait'}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>{title}</title>
    <!-- generated by build/make.py ({ver} {asp}); edit the spec there, not this file -->
    <script src="assets/vendor/gsap.min.js"></script>
    <script type="importmap">
      {{ "imports": {{ "three": "./assets/vendor/three/build/three.module.js", "three/addons/": "./assets/vendor/three/examples/jsm/" }} }}
    </script>
    <style>{css}    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}">
{chr(10).join(out)}
    </div>
    <script>window.__CFG = {json.dumps(cfg, separators=(",", ":"))};</script>
    <script type="module" src="cardscene.js"></script>
    <script>{''.join(x + chr(10) for x in js)}    </script>
  </body>
</html>
"""
    return html

if __name__ == "__main__":
    pick = sys.argv[1] if len(sys.argv) > 1 else "full-9x16"
    for ver in VERSIONS:
        for asp in ASPECTS:
            os.makedirs(os.path.join(ROOT, "build/out"), exist_ok=True)
            p = os.path.join(ROOT, "build/out", f"{ver}-{asp}.html")
            with open(p, "w") as f:
                f.write(build(ver, asp))
    shutil.copyfile(os.path.join(ROOT, "build/out", f"{pick}.html"), os.path.join(ROOT, "index.html"))
    print("wrote 4 compositions; index.html =", pick)
