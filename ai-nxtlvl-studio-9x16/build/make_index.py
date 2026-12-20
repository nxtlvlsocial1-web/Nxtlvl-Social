"""Build index.html for the AI.NXTLVL "Studio" reel edit: the Blender render (assets/video/blender.mp4, 40 fps) under
HyperFrames overlays, all timed to the owner's VO (plan/vo_words.json).

Editing style follows the page's own "direct" reel (DhI7VQ9NGy3): a two-line headline at the top in bold sans with the
key word in violet italic serif (underlined), lines that rise in and lift out through a mask, a framed stage with corner
marks, small mono chips, a prompt pill, and a movement / light / camera / sound timeline with a playhead at the bottom
whose tracks switch on as each decision is introduced. No word-by-word captions: the headlines are the captions.

  python3 build/mix_sfx.py && python3 build/make_index.py      -> assets/audio/mix.mp3, index.html
"""
import html
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
from mix_sfx import CUES  # noqa: E402

DUR = 48.0
FPS = 40
WORDS = json.loads((ROOT / "plan/vo_words.json").read_text())

VIOLET = "#b59bff"
TRACK_X, TRACK_W = 150, 730  # inside #hud
LAND = 43.90  # the star lands in the wordmark (anim.py)

# ---------------------------------------------------------------- headlines: (start, line 1, line 2)
# a line is a string or a list of (html, time) segments; the line rises in with its first segment
CARDS = [
    (0.00, "Every Claude &ldquo;studio&rdquo; reel", [("shows you <em>flat shapes.</em>", 2.58)]),
    (5.06, "This is what", [("<em>studio</em> looks like.", 5.84)]),
    (8.16, "Same idea.", [("<em>Directed.</em>", 9.40)]),
    (10.46, "It&rsquo;s not a", [("longer prompt.", 11.02)]),
    (12.10, "It&rsquo;s four decisions", [("on <em>every shot.</em>", 13.82)]),
    (15.54, "One.", [("<em>Movement.</em>", 16.16)]),
    (17.08, "It winds up.", [("<em>Overshoots.</em>", 18.40)]),
    (19.46, "Then it", [("<em>settles.</em>", 19.68)]),
    (20.88, "Two.", [("<em>Light.</em>", 21.56)]),
    (22.32, [("One key.", 22.32), (" One rim.", 23.40)], [("One <em>bright spot.</em>", 24.58)]),
    (26.06, "Three.", [("<em>Camera.</em>", 26.90)]),
    (27.80, "A real lens.", [("<em>One move.</em>", 28.94)]),
    (30.38, "Four.", [("<em>Sound.</em>", 30.88)]),
    (31.80, "Without it,", [("<em>nothing has weight.</em>", 32.78)]),
    (34.42, "All four, in one", [("<em>Claude skill.</em>", 36.00)]),
    (37.00, "It writes the scene,", [("the light, ", 38.20), ("<em>the camera.</em>", 38.84)]),
    (39.58, "And renders it", [("on my <em>laptop.</em>", 40.28)]),
    (41.56, "One idea in.", [("<em>A directed shot out.</em>", 42.70)]),
    (44.46, "Comment <em>STUDIO</em>", [("for the skill.", 45.84)]),
]

# small spec chip at the stage's top-left: (in, out, text); real values from blender/anim.py and build/mix_sfx.py
SPECS = [
    (0.00, 3.30, "3D &middot; Blender &middot; made by Claude"),
    (16.16, 20.78, "wind-up 0.77 s &middot; spin 385&deg;"),
    (21.56, 25.96, "key 3400 W &middot; rim 2600 W"),
    (26.90, 30.28, "85 mm &middot; f/2 to f/1.4"),
    (30.88, 34.30, f"{len(CUES)} sound cues &middot; CC0"),
]
TRACKS = ["movement", "light", "camera", "sound"]
TRACK_ON = [15.54, 20.88, 26.06, 30.38]


def norm(line, t0):
    return [(line, t0)] if isinstance(line, str) else line


EM_N = [0]


def ems(markup):
    """Give each <em> an id; return (markup, ids)."""
    ids = []

    def rep(_m):
        EM_N[0] += 1
        ids.append(f"e{EM_N[0]}")
        return f'<em id="e{EM_N[0]}">'

    return re.sub(r"<em>", rep, markup), ids


def cards():
    out_html, t = [], []
    for ci, (s, l1, l2) in enumerate(CARDS):
        nxt = CARDS[ci + 1][0] if ci + 1 < len(CARDS) else None
        lines = []
        for li, line in enumerate((norm(l1, s), norm(l2, s))):
            lid = f"k{ci}{'ab'[li]}"
            segs = []
            for si, (mk, ts) in enumerate(line):
                mk, ids = ems(mk)
                segs.append(f'<span class="sg" id="{lid}s{si}">{mk}</span>')
                if si > 0:
                    t.append(f'tl.fromTo("#{lid}s{si}", {{opacity: 0, y: 18}}, {{opacity: 1, y: 0, duration: 0.3, ease: "power2.out"}}, {ts:.3f});')
                for e in ids:
                    t.append(f'tl.fromTo("#{e}", {{clipPath: "inset(-30% 104% -30% -10%)"}}, '
                             f'{{clipPath: "inset(-30% -10% -30% -10%)", duration: 0.55, ease: "power2.out"}}, {ts + 0.06:.3f});')
                    t.append(f'tl.fromTo("#{e}", {{backgroundSize: "0% 3px"}}, {{backgroundSize: "100% 3px", duration: 0.4, ease: "power2.inOut"}}, {ts + 0.32:.3f});')
            t0 = line[0][1]
            if t0 > 0:
                dur = 0.5 if nxt is None else min(0.5, nxt - 0.28 - t0)
                t.append(f'tl.fromTo("#{lid}", {{yPercent: 115}}, {{yPercent: 0, duration: {dur:.3f}, ease: "power3.out"}}, {t0:.3f});')
            if nxt is not None:
                t.append(f'tl.fromTo("#{lid}", {{yPercent: 0}}, {{yPercent: -115, duration: 0.26, ease: "power2.in", immediateRender: false}}, {nxt - 0.27:.3f});')
            lines.append(f'<div class="ln"><span class="in" id="{lid}">{"".join(segs)}</span></div>')
        out_html.append(f'<div class="card" id="k{ci}">{"".join(lines)}</div>')
    return "\n        ".join(out_html), t


# ---------------------------------------------------------------- the flat "one prompt" star
def star_path(r=1.0, n=96, p=3.3, scale=150.0, cx=160.0, cy=160.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        pts.append(f"{math.copysign(abs(c) ** p, c) * r * scale + cx:.1f},{math.copysign(abs(s) ** p, s) * r * scale + cy:.1f}")
    return "M" + " L".join(pts) + " Z"


# ---------------------------------------------------------------- track drawings (HUD and the skill card)
def wave_svg(w, h, periods, amp, sw, cls=""):
    pts = [(x, h / 2 + amp * math.sin(2 * math.pi * periods * x / w)) for x in np.linspace(0, w, 160)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    length = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    return (f'<svg class="{cls}" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><path d="{d}" fill="none" stroke="{VIOLET}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-dasharray="{length:.0f}" stroke-dashoffset="0" /></svg>'), length


def envelope(n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "assets/audio/mix.mp3"), "-ac", "1", "-ar", "8000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    chunks = np.array_split(a[: int(DUR * 8000)], n)
    r = np.array([math.sqrt(float(np.mean(c * c))) for c in chunks])
    return r / (r.max() + 1e-9)


def bars_svg(w, h, env, bw, gap, cls="", bid=""):
    out = []
    for i, v in enumerate(env):
        bh = max(2.0, (0.12 + 0.88 * v) * h)
        out.append(f'<rect {f"class={bid!r}" if bid else ""} x="{i * (bw + gap):.1f}" y="{(h - bh) / 2:.1f}" width="{bw}" height="{bh:.1f}" rx="{bw / 2}" fill="{VIOLET}" />')
    return f'<svg class="{cls}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(out)}</svg>'


def hud():
    wave, wl = wave_svg(TRACK_W, 26, 5, 7, 2.2, "trk")
    env = envelope(146)
    rows = [
        f'<div class="tr" id="tr0">{wave}</div>',
        '<div class="tr" id="tr1"><i class="lbar"></i></div>',
        '<div class="tr" id="tr2"><i class="cline"></i><i class="cdot" id="cd0"></i><i class="cdot" id="cd1"></i><i class="cdot" id="cd2"></i></div>',
        f'<div class="tr" id="tr3">{bars_svg(TRACK_W, 24, env, 3, 2.0, "trk", "sb")}</div>',
    ]
    labels = "".join(f'<div class="hl" id="hl{i}">{n}</div>' for i, n in enumerate(TRACKS))
    markup = (f'<div id="hud" data-layout-ignore><div class="labs">{labels}</div><div class="trks">{"".join(rows)}</div>'
              f'<div id="ph"><i class="pd"></i></div></div>')
    t = ['tl.fromTo("#ph", {x: 0}, {x: %d, duration: %.2f, ease: "none"}, 0);' % (TRACK_W, DUR)]
    # "four decisions": the labels light up one by one, then wait for their turn
    for i, s in enumerate([12.56, 12.90, 13.24, 13.58]):
        t.append(f'tl.fromTo("#hl{i}", {{color: "#5d5770"}}, {{color: "#ffffff", duration: 0.12}}, {s:.3f});')
        t.append(f'tl.fromTo("#hl{i}", {{color: "#ffffff"}}, {{color: "#5d5770", duration: 0.3, immediateRender: false}}, 14.80);')
    for i, s in enumerate(TRACK_ON):
        t.append(f'tl.fromTo("#hl{i}", {{color: "#5d5770"}}, {{color: "#ffffff", duration: 0.2, immediateRender: false}}, {s:.3f});')
    # movement: the easing curve draws on
    t.append(f'tl.fromTo("#tr0 path", {{strokeDashoffset: {wl:.0f}}}, {{strokeDashoffset: 0, duration: 1.4, ease: "power2.inOut"}}, {TRACK_ON[0]:.3f});')
    # light: one step per light (key, rim, core)
    t.append(f'tl.fromTo("#tr1 .lbar", {{scaleX: 0}}, {{scaleX: 0.08, duration: 0.3}}, {TRACK_ON[1]:.3f});')
    for k, s in enumerate([22.32, 23.40, 24.58]):
        t.append(f'tl.fromTo("#tr1 .lbar", {{scaleX: {0.08 + 0.92 * k / 3:.3f}}}, {{scaleX: {0.08 + 0.92 * (k + 1) / 3:.3f}, duration: 0.35, ease: "power3.out", immediateRender: false}}, {s:.3f});')
    # camera: the line, focus on the mote, rack to the star, then the dolly
    t.append(f'tl.fromTo("#tr2 .cline", {{scaleX: 0}}, {{scaleX: 1, duration: 0.8, ease: "power2.inOut"}}, {TRACK_ON[2]:.3f});')
    t.append('tl.fromTo("#cd0", {opacity: 0, scale: 0}, {opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)"}, 26.90);')
    t.append('tl.fromTo("#cd1", {opacity: 0, scale: 0}, {opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)"}, 27.80);')
    t.append('tl.fromTo("#cd2", {opacity: 0}, {opacity: 1, duration: 0.1}, 28.94);')
    t.append(f'tl.fromTo("#cd2", {{x: 0}}, {{x: {TRACK_W * 0.35:.0f}, duration: 1.44, ease: "power1.inOut", immediateRender: false}}, 28.94);')
    # sound: the real waveform of the mix rises left to right
    t.append(f'tl.fromTo("#tr3 .sb", {{scaleY: 0}}, {{scaleY: 1, duration: 0.25, ease: "power2.out", stagger: 0.006, transformOrigin: "50% 50%"}}, {TRACK_ON[3]:.3f});')
    return markup, t


# ---------------------------------------------------------------- the skill card (34.42-41.4)
LOG = [("scene", "glass star &middot; gradient", 37.52), ("light", "key 3400 W &middot; rim 2600 W", 38.26),
       ("camera", "85 mm &middot; f/2 to f/1.4", 38.94)]
RENDER_T0, RENDER_T1 = 39.80, 40.95


def card():
    wave, _ = wave_svg(300, 18, 3, 5, 2)
    mini = [wave, '<i class="mbar"></i>', '<i class="mline"></i>', bars_svg(300, 18, envelope(60), 3, 2.0)]
    rows = "".join(f'<div class="cr"><span class="cl">{n}</span><span class="cm">{m}</span></div>' for n, m in zip(TRACKS, mini))
    logs = "".join(f'<div class="lr" id="lr{i}"><span class="lk">{k}</span><span class="lv">{v}</span><span class="ok">done</span></div>'
                   for i, (k, v, _) in enumerate(LOG))
    markup = f'''<div id="card"><i class="fold"></i>
          <div class="st" id="stA" data-layout-ignore>{rows}<div class="ct">Studio</div><div class="cs">Claude skill</div></div>
          <div class="st" id="stB">{logs}
            <div class="lr" id="lr3"><span class="lk">render</span><span class="lv">Cycles &middot; 1080x1920 &middot; 40 fps</span></div>
            <div class="cnt"><span id="cnum">0</span><span class="of"> / 1,920 frames</span></div>
            <div class="rbar"><i></i></div>
            <div id="gpu">on a laptop &middot; RTX 3050 4 GB</div></div>
        </div>'''
    t = ['tl.fromTo("#card", {opacity: 0, y: 50, scale: 0.96}, {opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "power3.out"}, 34.42);',
         'tl.fromTo("#stA .cr", {opacity: 0, x: -20}, {opacity: 1, x: 0, duration: 0.3, stagger: 0.12, ease: "power2.out"}, 34.66);',
         'tl.fromTo("#stA .ct, #stA .cs", {opacity: 0, y: 14}, {opacity: 1, y: 0, duration: 0.35, stagger: 0.08, ease: "power2.out"}, 36.00);',
         'tl.fromTo("#stA", {opacity: 1}, {opacity: 0, duration: 0.25, immediateRender: false}, 36.80);',
         'tl.fromTo("#stB", {opacity: 0}, {opacity: 1, duration: 0.25}, 37.00);']
    for i, (_, _, s) in enumerate(LOG):
        t.append(f'tl.fromTo("#lr{i}", {{opacity: 0, x: -20}}, {{opacity: 1, x: 0, duration: 0.25, ease: "power2.out"}}, {s:.3f});')
        t.append(f'tl.fromTo("#lr{i} .ok", {{opacity: 0}}, {{opacity: 1, duration: 0.12}}, {s + 0.4:.3f});')
    t.append(f'tl.fromTo("#lr3, #stB .cnt, #stB .rbar", {{opacity: 0, y: 12}}, {{opacity: 1, y: 0, duration: 0.25, stagger: 0.06}}, {RENDER_T0:.3f});')
    steps = 24
    for k in range(steps + 1):
        f = round(1920 * k / steps)
        t.append(f'tl.set("#cnum", {{textContent: "{f:,}"}}, {RENDER_T0 + (RENDER_T1 - RENDER_T0) * k / steps:.3f});')
    t.append(f'tl.fromTo("#stB .rbar i", {{scaleX: 0}}, {{scaleX: 1, duration: {RENDER_T1 - RENDER_T0:.3f}, ease: "none"}}, {RENDER_T0:.3f});')
    t.append('tl.fromTo("#gpu", {opacity: 0, y: 10}, {opacity: 1, y: 0, duration: 0.25}, 40.58);')
    t.append('tl.fromTo("#card", {opacity: 1, y: 0}, {opacity: 0, y: 40, duration: 0.35, ease: "power2.in", immediateRender: false}, 41.20);')
    return markup, t


# ---------------------------------------------------------------- prompt pills
PILLS = [  # id, text, top, type from, type to, strike at, out at
    ("p1", "cinematic, 4k, epic, glowing, smooth, realistic, masterpiece", 760, 10.62, 11.30, 11.40, 11.95),
    ("p2", "/studio &quot;the nxtlvl star, directed&quot;", 1090, 41.62, 42.20, None, 42.95),
    ("p3", "STUDIO", 560, 44.80, 45.15, None, None),
]


CH = 27 * 0.6  # JetBrains Mono advance at 27 px
PILL_VIS = 780 - 32 - 14 - 56 - 16 - 8  # text room inside the pill


def pills():
    out, t = [], []
    for pid, text, top, a, b, strike, end in PILLS:
        n = len(html.unescape(text))
        sk = '<i class="strike"></i>' if strike else ""
        out.append(f'<div class="pill" id="{pid}" style="top:{top}px"><span class="pw"><span class="pt">'
                   f'<span class="ty" id="{pid}t">{text}</span><i class="caret"></i>{sk}</span></span>'
                   f'<span class="send"><svg width="26" height="26" viewBox="0 0 26 26"><path d="M13 20V6M7 12l6-6 6 6" '
                   f'stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></span></div>')
        t.append(f'tl.fromTo("#{pid}", {{opacity: 0, y: 24, scale: 0.97}}, {{opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "power3.out"}}, {a - 0.2:.3f});')
        t.append(f'tl.fromTo("#{pid}t", {{width: "0ch"}}, {{width: "{n}ch", duration: {b - a:.3f}, ease: "steps({n})"}}, {a:.3f});')
        fit = int(PILL_VIS // CH)  # characters that fit; past that the text scrolls left as it types
        if n > fit:
            k0 = a + (b - a) * fit / n
            t.append(f'tl.fromTo("#{pid} .pt", {{x: 0}}, {{x: {-(n - fit) * CH:.1f}, duration: {b - k0:.3f}, ease: "steps({n - fit})"}}, {k0:.3f});')
        t.append(f'tl.fromTo("#{pid} .send", {{scale: 1}}, {{scale: 1.18, duration: 0.14, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false}}, {b + 0.12:.3f});')
        if strike:
            t.append(f'tl.fromTo("#{pid} .strike", {{scaleX: 0}}, {{scaleX: 1, duration: 0.3, ease: "power2.inOut"}}, {strike:.3f});')
            t.append(f'tl.fromTo("#{pid}t", {{color: "#ffffff"}}, {{color: "#7d7690", duration: 0.3, immediateRender: false}}, {strike:.3f});')
        if end:
            t.append(f'tl.fromTo("#{pid}", {{opacity: 1}}, {{opacity: 0, duration: 0.25, immediateRender: false}}, {end:.3f});')
    return "\n        ".join(out), t


def build():
    k_html, k_tl = cards()
    h_html, h_tl = hud()
    c_html, c_tl = card()
    p_html, p_tl = pills()
    tl = []
    # split comparison: flat "one prompt" star on the left, the directed render revealed by the handle
    tl.append('tl.fromTo("#flat", {opacity: 0, clipPath: "inset(0 90px 0 0)"}, {opacity: 1, clipPath: "inset(0 90px 0 0)", duration: 0.02}, 3.40);')
    tl.append('tl.fromTo("#flatstar", {x: -300, rotation: 0}, {x: 300, rotation: 90, duration: 2.70, ease: "none"}, 3.40);')
    tl.append('tl.fromTo("#slider", {opacity: 0}, {opacity: 1, duration: 0.15}, 3.40);')
    tl.append('tl.fromTo("#flat", {clipPath: "inset(0 90px 0 0)"}, {clipPath: "inset(0 1040px 0 0)", duration: 1.0, ease: "power2.inOut", immediateRender: false}, 5.06);')
    tl.append('tl.fromTo("#slider", {x: 0}, {x: -950, duration: 1.0, ease: "power2.inOut", immediateRender: false}, 5.06);')
    tl.append('tl.fromTo("#slider, #flat", {opacity: 1}, {opacity: 0, duration: 0.2, immediateRender: false}, 6.10);')
    tl.append('tl.fromTo("#chipA", {opacity: 0, y: 8}, {opacity: 1, y: 0, duration: 0.2}, 3.40);')
    tl.append('tl.fromTo("#chipB", {opacity: 0, y: 8}, {opacity: 1, y: 0, duration: 0.2}, 3.52);')
    tl.append('tl.fromTo("#chipB", {scale: 1}, {scale: 1.12, duration: 0.18, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false}, 9.40);')
    tl.append('tl.fromTo("#chipA, #chipB", {opacity: 1}, {opacity: 0, duration: 0.25, immediateRender: false}, 10.20);')
    # spec chips
    for i, (a, b, _) in enumerate(SPECS):
        if a > 0:
            tl.append(f'tl.fromTo("#sp{i}", {{opacity: 0, y: 8}}, {{opacity: 1, y: 0, duration: 0.22, ease: "power2.out"}}, {a:.3f});')
        tl.append(f'tl.fromTo("#sp{i}", {{opacity: 1}}, {{opacity: 0, duration: 0.18, immediateRender: false}}, {b:.3f});')
    # sound: thin rings on the two impacts
    for i, s in enumerate((30.88, 33.36)):
        tl.append(f'tl.fromTo("#ring{i}", {{opacity: 0.85, scale: 0.25}}, {{opacity: 0, scale: 1.5, duration: 0.8, ease: "power2.out", immediateRender: false}}, {s:.3f});')
    tl += k_tl + h_tl + c_tl + p_tl
    # the star lands in the wordmark
    tl.append(f'tl.fromTo("#wm", {{opacity: 0, clipPath: "inset(0 100% 0 0)"}}, {{opacity: 1, clipPath: "inset(0 0% 0 0)", duration: 0.55, ease: "power3.out"}}, {LAND - 0.05:.3f});')
    tl.append(f'tl.fromTo("#flash", {{opacity: 0.55, scale: 0.3}}, {{opacity: 0, scale: 1.4, duration: 0.6, ease: "power2.out", immediateRender: false}}, {LAND:.3f});')
    tl.append(f"tl.set({{}}, {{}}, {DUR});")

    specs = "".join(f'<div class="chip spec" id="sp{i}">{s}</div>' for i, (_, _, s) in enumerate(SPECS))
    page = TEMPLATE
    for k, v in {"__DUR__": f"{DUR}", "__FPS__": str(FPS), "__STAR__": star_path(), "__CARDS__": k_html, "__HUD__": h_html,
                 "__CARD__": c_html, "__PILLS__": p_html, "__SPECS__": specs, "__TL__": "\n      ".join(tl)}.items():
        page = page.replace(k, v)
    (ROOT / "index.html").write_text(page)
    print("index.html written,", len(CARDS), "headlines")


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
/* split comparison */
#flat { position: absolute; inset: 0; background: #17151e; opacity: 0; }
#flatstar { position: absolute; left: 380px; top: 760px; width: 320px; height: 320px; }
#slider { position: absolute; left: 989px; top: 560px; width: 2px; height: 720px; background: rgba(255,255,255,.85); opacity: 0; }
#slider .knob { position: absolute; left: -27px; top: 332px; width: 56px; height: 56px; border-radius: 50%; border: 2px solid #fff;
  background: rgba(20,16,30,.85); color: #fff; font: 700 22px/52px "Mono"; text-align: center; letter-spacing: -2px; }
/* stage frame */
.brk { position: absolute; width: 38px; height: 38px; border-color: rgba(255,255,255,.26); border-style: solid; border-width: 0; }
.brk.tl { left: 100px; top: 560px; border-left-width: 2px; border-top-width: 2px; }
.brk.tr { right: 100px; top: 560px; border-right-width: 2px; border-top-width: 2px; }
.brk.bl { left: 100px; top: 1242px; border-left-width: 2px; border-bottom-width: 2px; }
.brk.br { right: 100px; top: 1242px; border-right-width: 2px; border-bottom-width: 2px; }
.chip { position: absolute; top: 586px; font: 700 28px/1 "Mono"; letter-spacing: 0; padding: 9px 14px; border-radius: 7px; opacity: 0; white-space: nowrap; }
#chipA { left: 124px; background: #3b3944; color: #e2dfe9; }
#chipB { right: 124px; background: #7a2ffb; color: #fff; transform-origin: 100% 50%; }
.spec { left: 124px; background: rgba(16,8,36,.62); color: #e9dcff; border: 1px solid rgba(181,155,255,.35); }
#sp0 { opacity: 1; }
/* headlines */
#hls { position: absolute; left: 40px; right: 40px; top: 300px; height: 200px; }
.card { position: absolute; left: 0; right: 0; top: 0; text-align: center; }
.ln { display: block; overflow: hidden; padding: 6px 40px 16px; margin: -6px -40px -16px; }
.in { display: inline-block; font: 800 66px/1.12 "Manrope"; color: #fff; letter-spacing: -2.2px; white-space: nowrap;
  text-shadow: 0 3px 26px rgba(7,5,15,.55); }
.sg { display: inline-block; white-space: pre; }
.in em { display: inline-block; font: italic 400 80px/0.9 "Serif"; color: #b59bff; letter-spacing: -0.5px; padding: 0 6px 8px 2px;
  background-image: linear-gradient(#b59bff, #b59bff); background-repeat: no-repeat; background-position: 4px 100%; background-size: 100% 3px; }
/* prompt pills */
.pill { position: absolute; left: 150px; width: 780px; height: 84px; border-radius: 42px; background: rgba(14,9,28,.86);
  border: 1.5px solid rgba(181,155,255,.32); box-shadow: 0 20px 60px rgba(0,0,0,.35); display: flex; align-items: center; padding: 0 14px 0 32px; opacity: 0; }
.pw { flex: 1; overflow: hidden; display: flex; margin-right: 16px; }
.pt { position: relative; display: inline-flex; align-items: center; white-space: nowrap; flex: none; }
.pill .ty { display: inline-block; overflow: hidden; white-space: nowrap; width: 0ch; font: 700 27px/1.3 "Mono"; color: #fff; }
.pill .caret { display: inline-block; width: 3px; height: 32px; background: #b59bff; margin-left: 3px; }
.pill .strike { position: absolute; left: -4px; right: 0; top: 50%; height: 4px; background: #b59bff; transform-origin: 0 50%; transform: scaleX(0); }
.pill .send { width: 56px; height: 56px; border-radius: 50%; background: #7a2ffb; display: flex; align-items: center; justify-content: center;
  box-shadow: 0 0 30px rgba(122,47,251,.6); flex: none; }
/* rings */
.ring { position: absolute; left: 290px; top: 830px; width: 500px; height: 500px; border-radius: 50%; border: 3px solid rgba(201,168,255,.9); opacity: 0; }
/* bottom timeline */
#hud { position: absolute; left: 100px; top: 1336px; width: 880px; height: 116px; }
#hud .labs { position: absolute; left: 0; top: 0; }
.hl { height: 29px; font: 700 20px/26px "Mono"; color: #5d5770; letter-spacing: .5px; }
#hud .trks { position: absolute; left: 150px; top: 0; width: 730px; }
.tr { position: relative; height: 29px; }
.tr::before { content: ""; position: absolute; left: 0; right: 0; top: 13px; height: 1px; background: rgba(255,255,255,.12); }
.tr svg.trk { position: absolute; left: 0; top: 0; }
#tr3 svg.trk { top: 1px; }
.lbar { position: absolute; left: 0; top: 10px; width: 730px; height: 7px; border-radius: 4px; transform-origin: 0 50%; transform: scaleX(0);
  background: linear-gradient(90deg, rgba(181,155,255,.12), #b59bff 70%, #efe6ff); }
.cline { position: absolute; left: 0; top: 12px; width: 730px; height: 2px; transform-origin: 0 50%; transform: scaleX(0);
  background: repeating-linear-gradient(90deg, #b59bff 0 10px, transparent 10px 18px); }
.cdot { position: absolute; top: 6px; width: 14px; height: 14px; border-radius: 50%; background: #fff; box-shadow: 0 0 14px #b59bff; opacity: 0; }
#cd0 { left: 150px; background: transparent; border: 2px solid #b59bff; } #cd1 { left: 400px; } #cd2 { left: 460px; width: 10px; height: 10px; top: 8px; }
#ph { position: absolute; left: 150px; top: -16px; width: 2px; height: 136px; background: rgba(255,255,255,.75); }
#ph .pd { position: absolute; left: -5px; top: -5px; width: 12px; height: 12px; border-radius: 50%; background: #fff; box-shadow: 0 0 12px rgba(255,255,255,.8); }
/* skill card */
#card { position: absolute; left: 190px; top: 965px; width: 700px; height: 350px; border-radius: 24px; background: rgba(16,8,36,.84);
  border: 1.5px solid rgba(181,155,255,.45); box-shadow: 0 30px 80px rgba(0,0,0,.45); opacity: 0; overflow: hidden; }
#card .fold { position: absolute; right: 0; top: 0; width: 46px; height: 46px; background: linear-gradient(225deg, #07050f 50%, rgba(181,155,255,.55) 50%); }
.st { position: absolute; left: 34px; right: 34px; top: 30px; }
.cr { display: flex; align-items: center; height: 36px; opacity: 0; }
.cl { width: 140px; font: 700 18px/1 "Mono"; color: #9b93b3; }
.cm { position: relative; width: 300px; height: 18px; }
.cm svg { position: absolute; left: 0; top: 0; }
.mbar { position: absolute; left: 0; top: 5px; width: 300px; height: 7px; border-radius: 4px; background: linear-gradient(90deg, rgba(181,155,255,.12), #b59bff 70%, #efe6ff); }
.mline { position: absolute; left: 0; top: 8px; width: 300px; height: 2px; background: repeating-linear-gradient(90deg, #b59bff 0 10px, transparent 10px 18px); }
.ct { margin-top: 18px; font: 800 52px/1 "Manrope"; color: #fff; letter-spacing: -1.5px; opacity: 0; }
.cs { margin-top: 8px; font: 700 20px/1 "Mono"; color: #b59bff; opacity: 0; }
#stB { opacity: 0; }
.lr { display: flex; gap: 16px; font: 700 26px/1.5 "Mono"; color: #ddd2f5; white-space: nowrap; opacity: 0; }
.lr .lk { width: 120px; color: #b59bff; }
.lr .lv { flex: 1; overflow: hidden; }
.lr .ok { color: #8ff0c4; opacity: 0; }
#stB .cnt { margin-top: 10px; opacity: 0; }
#cnum { font: italic 400 64px/1 "Serif"; color: #fff; }
#stB .of { font: 700 26px/1 "Mono"; color: #9b93b3; }
#stB .rbar { margin-top: 10px; height: 8px; border-radius: 5px; background: #2a1a4f; overflow: hidden; opacity: 0; }
#stB .rbar i { display: block; height: 100%; background: linear-gradient(90deg, #7a2ffb, #c9a8ff); transform-origin: 0 50%; transform: scaleX(0); }
#gpu { margin-top: 10px; font: 700 26px/1 "Mono"; color: #8ff0c4; opacity: 0; }
/* finale */
#wm { position: absolute; left: 240px; top: 787px; width: 600px; opacity: 0; }
#flash { position: absolute; left: 697px; top: 730px; width: 200px; height: 200px; border-radius: 50%;
  background: radial-gradient(circle, rgba(220,238,255,.9) 0, rgba(201,168,255,.4) 35%, transparent 70%); opacity: 0; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="__DUR__" data-fps="__FPS__" data-width="1080" data-height="1920">
      <video id="bg" class="clip" src="assets/video/blender.mp4" data-start="0" data-duration="__DUR__" data-media-start="0" data-track-index="0" muted playsinline></video>
      <div class="layer clip" id="ov" data-start="0" data-duration="__DUR__" data-track-index="1">
        <div id="flat"><svg id="flatstar" viewBox="0 0 320 320"><path d="__STAR__" fill="#8e8a9c" /></svg></div>
        <div id="slider"><span class="knob">&lsaquo;&rsaquo;</span></div>
        <i class="brk tl"></i><i class="brk tr"></i><i class="brk bl"></i><i class="brk br"></i>
        <div class="chip" id="chipA">one prompt</div><div class="chip" id="chipB">directed</div>
        __SPECS__
        <div class="ring" id="ring0"></div><div class="ring" id="ring1"></div>
        __CARD__
        __PILLS__
        <div id="flash"></div>
        <img id="wm" src="assets/img/wordmark-letters.png" alt="nxtlvl" />
        __HUD__
        <div id="hls" data-layout-allow-overlap>
        __CARDS__
        </div>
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
