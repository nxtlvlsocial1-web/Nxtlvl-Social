"""Story loop reel (Creators 100X x Creedom): "Here's how to write reels that feel impossible to skip."
Visual direction follows the reference reel (black stage, glowing white line art and 3D, infinity-loop track with stations,
bold white titles on top, word-by-word caption pills, a chapter timeline at the bottom), restyled in Creedom's colours
(wordmark gradient #F515E8 -> #F54BA8 -> #F5876C, mascot pink) with Cree (approved poses only) as the mascot.

Beats (times follow plan/words.json, the owner's Eryn recording used as recorded; length = last word + 1.5 s):
  A  hook      frame 0: title + 3D wireframe brain, a phone card whose skip button locks, Cree
  B  study     the Science paper (Fiorillo, Tobler & Schultz 2003): firing is highest at a 50/50 reward; dopamine gauge
  C  contrast  "Not the reward": a slot machine lands 7 7 7, gauge barely moves; "The not knowing": it spins again, gauge maxes
  D  the loop  3D infinity track, four stations; Cree runs to each step
     step 1    stakes: someone to root for, something to lose, a clock ticking
     step 2    the big question: a face-down 3D card, LINE 1 types a question, the answer stays locked
     step 3    the head fake: the path heads for card A, then snaps to card B
     step 4    the station is locked; the runner loops (the re-hook is held back for the guide)
  E  CTA       comment LOOP (3D keys), all four steps unlock, then Creedom: Cree's real rewrite (owner's screen recording,
               2026-12-16 15:49) and a loop drawing itself
Example lines in steps 2-3 and the CTA are Cree's own words from that recording. No series line (owner, Dec 15).
Writes index.html and plan/sfx_events.json.
"""
import json
import math
import pathlib
import random

from PIL import ImageFont

P = pathlib.Path(__file__).resolve().parent.parent
WORDS = json.loads((P / "plan/words.json").read_text())
DUR = round(WORDS[-1]["e"] + 1.5, 2)
BG, PINK, HOT, MID, CORAL = "#050406", "#F343A2", "#F515E8", "#F54BA8", "#F5876C"
SOFTPK = "#FF8AD0"
GRAD = f"linear-gradient(90deg, {HOT} 0%, {MID} 50%, {CORAL} 100%)"
FONT_B = ImageFont.truetype(str(P / "assets/fonts/Poppins-Bold.ttf"), 100)


def norm(w):
    return w.lower().strip(',.!?:"').replace("’", "'")


def W(word, nth=0):
    return [w["s"] for w in WORDS if norm(w["w"]) == word][nth]


def WE(word, nth=0):
    return [w["e"] for w in WORDS if norm(w["w"]) == word][nth]


TL, SFX, EARLY, H, OVER = [], [], {}, [], []


def js(d):
    return "{" + ", ".join(f"{k}: {json.dumps(v) if isinstance(v, str) else v}" for k, v in d.items()) + "}"


def _rec(sel, props, t, kind):
    for k, v in props.items():
        if (sel, k) not in EARLY or t < EARLY[(sel, k)][0]:
            EARLY[(sel, k)] = (t, kind, v)


def to(sel, frm, too, t, d, ease="power3.out", pre=True, rep=0, yoyo=True):
    r = f", repeat: {rep}, yoyo: {'true' if yoyo else 'false'}" if rep else ""
    TL.append(f'tl.fromTo("{sel}", {js(frm)}, {{...{js(too)}, duration: {d:.3f}, ease: "{ease}", immediateRender: false{r}}}, {t:.3f});')
    if pre:
        _rec(sel, frm, t, "from")


def st(sel, props, t):
    TL.append(f'tl.set("{sel}", {js(props)}, {max(0, t):.3f});')
    _rec(sel, props, t, "set")


def cls(sel, c, t):
    TL.append(f'tl.set("{sel}", {{attr: {{class: "{c}"}}}}, {max(0, t):.3f});')


def sfx(kind, t, gain=0.0):
    SFX.append({"kind": kind, "t": round(max(0, t), 3), "gain": gain})


def show(sel, t): st(sel, {"opacity": 1}, t)
def hide(sel, t): st(sel, {"opacity": 0}, t)


def enter(sel, t, y=40, d=0.32, ease="power3.out"):
    to(sel, {"opacity": 0, "y": y}, {"opacity": 1, "y": 0}, t, d, ease)


def pop(sel, t, d=0.3, s0=0.5, snd=None, g=-6):
    to(sel, {"opacity": 0, "scale": s0}, {"opacity": 1, "scale": 1}, t, d, "back.out(2)")
    if snd:
        sfx(snd, t, g)


def punch(sel, t, s=1.06):
    to(sel, {"scale": s}, {"scale": 1}, t, 0.3, "power2.out", pre=False)


def shake(t, amp=6, dur=0.26):
    for k in range(8):
        a = amp * (1 - k / 8)
        st("#cam", {"x": round(a * math.sin(k * 2.4), 1), "y": round(a * math.cos(k * 1.9), 1)}, t + k * dur / 8)
    st("#cam", {"x": 0, "y": 0}, t + dur)


def draw(sel, t, d=0.45, ease="power2.inOut"):
    st(sel, {"opacity": 1}, t)
    to(sel, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, t, d, ease)


def path(id_, d, color="#fff", w=6, extra=""):
    return (f'<path id="{id_}" d="{d}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" '
            f'pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1;opacity:0" {extra}/>')


def bob(sel, t0, t1, amp=8, per=1.2, prop="y"):
    n = int((t1 - t0) / (per / 2))
    if n >= 2:
        to(sel, {prop: 0}, {prop: -amp}, t0, per / 2, "sine.inOut", pre=False, rep=n - 1)


SPK = [0]


def sparkle(t, x, y, n=8, r=150, col=PINK):
    """A burst of 4-point stars (white and pink) around (x, y)."""
    rd = random.Random(SPK[0])
    for k in range(n):
        i = SPK[0] + k
        a = 2 * math.pi * k / n + rd.uniform(-0.3, 0.3)
        sz = rd.randint(18, 34)
        c = col if k % 2 else "#ffffff"
        svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><polygon points='50,0 62,38 100,50 62,62 50,100 38,62 0,50 38,38' "
               f"fill='{c}'/></svg>").replace("#", "%23").replace("<", "%3C").replace(">", "%3E")
        H.append(f'<i class="spk" id="sp{i}" style="left:{x - sz // 2}px;top:{y - sz // 2}px;width:{sz}px;height:{sz}px;'
                 f'background-image:url(&quot;data:image/svg+xml,{svg}&quot;)"></i>')
        dx, dy = round(math.cos(a) * r * rd.uniform(0.7, 1.1)), round(math.sin(a) * r * rd.uniform(0.7, 1.1))
        to(f"#sp{i}", {"opacity": 0, "x": 0, "y": 0, "scale": 0.2, "rotation": 0},
           {"opacity": 1, "x": dx * 0.7, "y": dy * 0.7, "scale": 1, "rotation": 90}, t, 0.22, "power2.out")
        to(f"#sp{i}", {"opacity": 1, "x": dx * 0.7, "y": dy * 0.7, "scale": 1, "rotation": 90},
           {"opacity": 0, "x": dx, "y": dy, "scale": 0.3, "rotation": 180}, t + 0.22, 0.35, "power2.in", pre=False)
    SPK[0] += n


def ring(id_, x, y, size, t, col="#fff", d=0.6):
    H.append(f'<i class="rng" id="{id_}" style="left:{x - size // 2}px;top:{y - size // 2}px;width:{size}px;height:{size}px;border-color:{col}"></i>')
    to(f"#{id_}", {"opacity": 0.9, "scale": 0.25}, {"opacity": 0, "scale": 1.5}, t, d, "power2.out", pre=False)


def cree(id_, pose, x, y, w, z=6, op=0, flip=False):
    """One approved Cree pose (assets/img/cree_<pose>.png, square, Cree standing on the bottom edge)."""
    f = "transform:scaleX(-1);" if flip else ""
    return (f'<img class="cree" id="{id_}" src="assets/img/cree_{pose}.png" '
            f'style="left:{x}px;top:{y}px;width:{w}px;height:{w}px;z-index:{z};opacity:{op};{f}">')


def typer(id_, text, t0, t1, snd=True, gain=-14):
    out = []
    n = len(text)
    for i, ch in enumerate(text):
        out.append(f'<span class="ch" id="{id_}c{i}">{ch}</span>')
        st(f"#{id_}c{i}", {"display": "inline"}, t0 + (t1 - t0) * i / max(1, n - 1))
    if snd:
        t = t0
        while t < t1:
            sfx("typing", t, gain)
            t += 0.6
    return "".join(out)


def glass_in(sel, t, d=0.5, rx=-60, z=-300, y=120):
    to(sel, {"opacity": 0, "rotationX": rx, "z": z, "y": y, "transformPerspective": 1400},
       {"opacity": 1, "rotationX": 0, "z": 0, "y": 0, "transformPerspective": 1400}, t, d, "back.out(1.3)")


def scene(id_, html, t0, t1, first=False):
    H.append(f'<div class="sc" id="{id_}"{" style=\"opacity:1\"" if first else ""}>{html}</div>')
    if not first:
        to(f"#{id_}", {"opacity": 0, "y": 70, "scale": 0.96}, {"opacity": 1, "y": 0, "scale": 1}, t0, 0.32, "power3.out")
        sfx("swish", t0 - 0.12, -12)
    else:
        show(f"#{id_}", 0)
    if t1 < DUR:
        to(f"#{id_}", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -60}, t1 - 0.16, 0.16, "power2.in", pre=False)
        hide(f"#{id_}", t1)


# ================================================================== beat times
T_A = 0.0
T_B = W("a") - 0.1                       # 3.44 "A study in Science"
T_C = W("not") - 0.12                    # 8.46 "Not the reward."
T_KN = W("the", 2)                       # 10.10 "The not knowing."
T_D = W("here's", 1) - 0.1               # 11.46 "Here's the loop."
ST = [W("step", k) for k in range(4)]    # "Step 1" ... "Step 4"
T_S1 = W("stakes") - 0.12                # step 1 detail
T_S2 = W("the", 4) - 0.1                 # "The big question" detail
T_S3 = W("the", 6) - 0.1                 # "The head fake" detail
T_E = W("comment") - 0.12                # CTA
T_PL = W("plus") - 0.1                   # "plus the Creedom prompt" (title)
T_APP = W("creedom") - 0.35              # the Creedom card replaces the comment + keys
CUTS = (T_B, T_C, T_D, T_S1, ST[1], T_S2, ST[2], T_S3, ST[3], T_E, W("creedom") - 0.35)
assert abs(T_KN - 10.10) < 0.2 and abs(T_S2 - 19.36) < 0.2 and abs(T_S3 - 24.68) < 0.2, (T_KN, T_S2, T_S3)

# ================================================================== titles (top band, y 300-560)
def fit(text, mx, width=840):
    w = FONT_B.getlength(text) / 100
    return min(mx, int(width / w))


TITLES = [  # (t, small line, big lines)
    (0.0, None, ["REELS THAT FEEL", "IMPOSSIBLE TO SKIP"]),
    (T_B, None, ["A STUDY IN SCIENCE"]),
    (T_C, None, ["NOT THE REWARD."]),
    (T_KN - 0.06, None, ["THE NOT KNOWING."]),
    (T_D, None, ["THE STORY LOOP"]),
    (ST[0] - 0.06, "STEP 1", ["THE STAKES"]),
    (ST[1] - 0.06, "STEP 2", ["THE BIG QUESTION"]),
    (ST[2] - 0.06, "STEP 3", ["THE HEAD FAKE"]),
    (ST[3] - 0.06, "STEP 4", ["LOCKED"]),
    (T_E, None, ["COMMENT LOOP"]),
    (T_PL, None, ["+ THE CREEDOM PROMPT"]),
]
HOOK_WORDS = WORDS[:10]
for k, (t0, small, bigs) in enumerate(TITLES):
    t1 = TITLES[k + 1][0] if k + 1 < len(TITLES) else DUR + 1
    tid = f"tt{k}"
    inner, wid = "", 0
    if small:
        inner += f'<div class="tsm"><span id="{tid}s">{small}</span></div>'
    for li, line in enumerate(bigs):
        fs = fit(line, 108 if k == 0 else 100)
        spans = []
        for wi, wd in enumerate(line.split()):
            sid = f"{tid}w{wid}"
            wid += 1
            c = ' class="g"' if wd in ("SKIP", "LOOP", "CREEDOM", "LOCKED") else ""
            spans.append(f'<span id="{sid}"{c}>{wd}</span>')
        inner += f'<div class="tbg" style="font-size:{fs}px">{" ".join(spans)}</div>'
    H.append(f'<div class="ttl" id="{tid}" style="opacity:{1 if k == 0 else 0}">{inner}</div>')
    if k == 0:
        # frame 0: the whole hook title is there; each word lights as it is spoken, SKIP turns pink and shakes
        for i in range(wid):                    # title word i is spoken word i + 4 ("reels" ... "skip")
            punch(f"#{tid}w{i}", HOOK_WORDS[i + 4]["s"], 1.1)
        to(f"#{tid}w{wid - 1}", {"x": 0}, {"x": 10}, WE("skip") - 0.3, 0.05, "sine.inOut", pre=False, rep=5)
    else:
        show(f"#{tid}", t0)
        n = 0
        if small:
            to(f"#{tid}s", {"opacity": 0, "y": 26}, {"opacity": 1, "y": 0}, t0, 0.24)
            n = 1
        for i in range(wid):
            to(f"#{tid}w{i}", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0}, t0 + 0.04 * (i + n), 0.26, "power3.out")
    if t1 < DUR:
        to(f"#{tid}", {"opacity": 1}, {"opacity": 0}, t1 - 0.1, 0.1, "power2.in", pre=False)
        hide(f"#{tid}", t1)

# ================================================================== caption pills (y ~1300), from 3.4 s (the hook title carries 0-3.4 s)
KEYW = {"science", "dopamine", "uncertain", "knowing", "loop", "stakes", "question", "head", "fake", "snap", "locked", "creedom", "four"}
groups, cur = [], []
for i, w in enumerate(WORDS):
    if w["s"] < 3.3:
        continue
    cur.append(i)
    if w["w"][-1] in ".,?" or len(cur) == 3:
        groups.append(cur)
        cur = []
if cur:
    groups.append(cur)
caps = []
for gi, g in enumerate(groups):
    t0 = WORDS[g[0]]["s"] - 0.08
    t1 = WORDS[groups[gi + 1][0]]["s"] - 0.08 if gi + 1 < len(groups) else DUR
    spans = []
    for i in g:
        txt = WORDS[i]["w"].strip(",.")
        spans.append(f'<span class="w" id="cw{i}">{txt}</span>')
        on = "w on pk" if norm(WORDS[i]["w"]) in KEYW else "w on"
        cls(f"#cw{i}", on, WORDS[i]["s"])
        cls(f"#cw{i}", "w past", max(WORDS[i]["e"], WORDS[i]["s"] + 0.12))
    caps.append(f'<div class="cap" id="cg{gi}">{"".join(spans)}</div>')
    show(f"#cg{gi}", t0)
    to(f"#cg{gi}", {"y": 16, "scale": 0.94}, {"y": 0, "scale": 1}, t0, 0.18, "power2.out")
    hide(f"#cg{gi}", t1)

# ================================================================== chapter timeline (y 1405-1500), from 3.3 s
TX0, TX1 = 120, 960
def tx(t): return TX0 + (TX1 - TX0) * t / DUR
CH = [("1", ST[0]), ("2", ST[1]), ("3", ST[2]), ("4", ST[3])]
tlb = '<div id="tlb"><i id="tln"></i><i id="tfill"></i><i id="tdot"></i>'
for k, (lab, t) in enumerate(CH):
    tlb += f'<b class="tab" id="tab{k}" style="left:{tx(t) - 19:.0f}px">{lab}</b><i class="tck" style="left:{tx(t) - 1:.0f}px"></i>'
tlb += f'<b class="tab lp" id="tab4" style="left:{tx(T_E) - 19:.0f}px"><svg viewBox="0 0 40 20"><path d="M20 10 C 14 2, 4 2, 4 10 S 14 18, 20 10 S 26 2, 36 10 S 26 18, 20 10" fill="none" stroke="currentColor" stroke-width="3.4"/></svg></b>'
tlb += f'<i class="tck" style="left:{tx(T_E) - 1:.0f}px"></i>'
mm = int(DUR // 60), int(DUR % 60)
for s in range(int(DUR) + 1):
    tlb += f'<span class="tts" id="ts{s}">{s // 60}:{s % 60:02d} / {mm[0]}:{mm[1]:02d}</span>'
    if s:
        st(f"#ts{s}", {"opacity": 1}, s)
        st(f"#ts{s - 1}", {"opacity": 0}, s)
tlb += '<span id="tlab">THE STORY LOOP</span></div>'
H.append(tlb)
st("#ts0", {"opacity": 1}, 0)
to("#tlb", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, 3.3, 0.4, "power3.out")
to("#tfill", {"scaleX": 0}, {"scaleX": 1}, 0, DUR, "none")
to("#tdot", {"x": 0}, {"x": TX1 - TX0}, 0, DUR, "none")
for k, (lab, t) in enumerate(CH + [("L", T_E)]):
    cls(f"#tab{k}", "tab on" + (" lp" if k == 4 else "") + (" k4" if k == 3 else ""), t)
    punch(f"#tab{k}", t, 1.3)

# ================================================================== A: hook (frame 0)
PH = (380, 940, 280, 320)   # phone card x, y, w, h
a = (f'<div class="neo" id="ph" style="left:{PH[0]}px;top:{PH[1]}px;width:{PH[2]}px;height:{PH[3]}px;border-radius:40px">'
     '<i class="notch"></i>'
     '<svg class="gl" id="play" viewBox="0 0 100 100" style="left:90px;top:90px;width:100px;height:100px"><path d="M30 18 L82 50 L30 82 Z" fill="#fff"/></svg>'
     '<i class="pbar"><i id="pfill"></i></i>'
     '<svg class="gl" id="skp" viewBox="0 0 100 100" style="left:186px;top:228px;width:64px;height:64px">'
     '<path d="M14 22 L52 50 L14 78 Z M50 22 L84 50 L50 78 Z" fill="#fff"/><rect x="84" y="22" width="9" height="56" fill="#fff"/></svg>'
     '<svg id="nope" viewBox="0 0 100 100" style="left:176px;top:218px;width:84px;height:84px;opacity:0">'
     f'<circle cx="50" cy="50" r="42" fill="none" stroke="{PINK}" stroke-width="10"/><path d="M22 78 L78 22" stroke="{PINK}" stroke-width="10"/></svg>'
     '</div>'
     + cree("crA", "shock", 680, 1000, 280, op=1))
scene("sA", a, T_A, T_B, first=True)
to("#ph", {"y": 0}, {"y": -10}, 0.0, 0.8, "sine.inOut", pre=False, rep=3)
to("#pfill", {"scaleX": 0.05}, {"scaleX": 0.9}, 0, T_B, "none")
t_imp, t_skip = W("impossible"), W("skip")
to("#skp", {"scale": 1}, {"scale": 1.35}, t_imp - 0.1, 0.18, "back.out(3)", pre=False)
pop("#nope", t_skip - 0.06, 0.22, 2.0, "buzz", -6)
to("#ph", {"rotation": 0}, {"rotation": -5}, t_skip, 0.05, "sine.inOut", pre=False, rep=5)
st("#ph", {"rotation": 0}, t_skip + 0.32)
shake(t_skip, 7)
sfx("riser", 0.0, -14)
sfx("pop", 0.05, -10)
to("#crA", {"y": 0}, {"y": -16}, t_imp, 0.16, "power2.out", pre=False, rep=1)

# ================================================================== B: the study (Science, 2003)
BARS = [(0, 0.16), (25, 0.6), (50, 1.0), (75, 0.6), (100, 0.16)]    # shape of the finding: highest at p = 0.5
chart = '<div id="chw">'
for k, (p, h) in enumerate(BARS):
    x = 60 + k * 92
    chart += f'<i class="bar" id="br{k}" style="left:{x - 24}px;top:{210 - 170 * h:.0f}px;height:{170 * h:.0f}px;background:{PINK if p == 50 else "#2a2a2a"}"></i>'
chart += '<svg viewBox="0 0 470 250" style="left:0;top:0;width:470px;height:250px">'
chart += '<path d="M30 10 L30 210 L460 210" stroke="#1a1a1a" stroke-width="3" fill="none"/>'
for k, (p, h) in enumerate(BARS):
    chart += f'<text x="{60 + k * 92}" y="240" text-anchor="middle" class="ax">{p}</text>'
pts = [(60 + k * 92, 210 - 170 * h - 14) for k, (p, h) in enumerate(BARS)]
chart += path("crv", "M" + " C".join([f"{pts[0][0]} {pts[0][1]:.0f}"] + [f"{(pts[i - 1][0] + pts[i][0]) / 2} {pts[i - 1][1]:.0f}, {(pts[i - 1][0] + pts[i][0]) / 2} {pts[i][1]:.0f}, {pts[i][0]} {pts[i][1]:.0f}" for i in range(1, 5)]), PINK, 5)
chart += '</svg></div>'
b = ('<div id="pap"><div class="pmh"><b>SCIENCE</b><small>2003</small></div><i class="prl"></i>'
     '<p class="ptl">Discrete coding of reward probability and uncertainty by dopamine neurons</p>'
     '<p class="pau">Fiorillo, Tobler &amp; Schultz</p>' + chart +
     '<p class="pxl">chance of reward (%)</p>'
     f'<i id="pk50"><b>50/50</b></i></div>'
     + cree("crB", "mag", -20, 1020, 230))
scene("sB", b, T_B, T_C)
glass_in("#pap", T_B + 0.02, 0.55, -50, -260, 140)
show("#crB", T_B)
to("#crB", {"x": -120, "opacity": 0}, {"x": 0, "opacity": 1}, T_B + 0.3, 0.4, "back.out(1.6)")
t_fire, t_hard, t_unc = W("fire"), W("hardest"), W("uncertain")
for k in range(5):
    to(f"#br{k}", {"scaleY": 0}, {"scaleY": 1}, t_fire + 0.07 * k, 0.32, "back.out(1.8)")
    sfx("pop", t_fire + 0.07 * k, -14)
punch("#br2", t_hard + 0.1, 1.08)
draw("#crv", t_unc - 0.2, 0.5)
pop("#pk50", t_unc + 0.15, 0.3, 0.4, "shimmer", -8)
sfx("whoosh_tech", T_B - 0.2, -12)

# dopamine gauge: travels from B to C
GG = '<div id="gg"><svg class="gl" viewBox="0 0 240 140" style="left:0;top:0;width:240px;height:140px">'
GG += '<path d="M20 124 A 100 100 0 0 1 220 124" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/>'
for k in range(11):
    an = math.pi * (1 - k / 10)
    x0, y0 = 120 + 86 * math.cos(an), 124 - 86 * math.sin(an)
    x1, y1 = 120 + 74 * math.cos(an), 124 - 74 * math.sin(an)
    GG += f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{PINK if k > 7 else "#fff"}" stroke-width="4"/>'
GG += '</svg><i id="ndl"></i><i id="nhub"></i><b>DOPAMINE</b></div>'
H.append(GG)
st("#gg", {"x": 0, "y": 0}, 0)
enter("#gg", T_B + 0.35, 60, 0.35)
st("#ndl", {"rotation": -70}, 0)
to("#ndl", {"rotation": -70}, {"rotation": -40}, T_B + 0.5, 0.6, "power2.out", pre=False)
to("#ndl", {"rotation": -40}, {"rotation": 72}, t_hard - 0.05, 0.45, "back.out(2.2)", pre=False)
to("#ndl", {"rotation": 72}, {"rotation": 64}, t_hard + 0.4, 0.12, "sine.inOut", pre=False, rep=5)
sfx("heart", t_hard - 0.05, -8)
to("#gg", {"x": 0, "y": 0}, {"x": 30, "y": 80}, T_C - 0.05, 0.35, "power3.inOut", pre=False)       # -> C position
to("#ndl", {"rotation": 64}, {"rotation": -10}, W("reward") - 0.1, 0.5, "power3.out", pre=False)    # "not the reward"
to("#ndl", {"rotation": -10}, {"rotation": 82}, W("knowing") - 0.25, 0.4, "back.out(2.4)", pre=False)  # "the not knowing"
to("#ndl", {"rotation": 82}, {"rotation": 74}, W("knowing") + 0.15, 0.1, "sine.inOut", pre=False, rep=7)
cls("#gg", "hot", W("knowing") - 0.2)
sfx("heart", W("knowing") - 0.2, -6)
to("#gg", {"opacity": 1}, {"opacity": 0}, T_D - 0.16, 0.16, "power2.in", pre=False)
hide("#gg", T_D)

# ================================================================== C: the slot machine
SYM = ["7", "&#9733;", "&#9829;", "?", "7", "&#9830;", "&#9733;", "?", "&#9829;", "7", "&#9830;", "?", "&#9733;", "7", "&#9829;", "?", "&#9830;", "7", "&#9733;", "?"]
reels = ""
for r in range(3):
    reels += f'<div class="win" style="left:{40 + r * 160}px"><div class="strip" id="rl{r}">' + "".join(f"<b>{s}</b>" for s in SYM) + "</div></div>"
c = (f'<div class="neo" id="slot"><i class="sl0"></i>{reels}<i class="sl1"></i><i class="sl2"></i><i class="sl3"></i></div>'
     '<svg class="gl" id="lev" viewBox="0 0 80 300" style="left:730px;top:640px;width:80px;height:300px">'
     f'<path d="M20 280 L20 60" stroke="#fff" stroke-width="10" stroke-linecap="round"/><circle cx="20" cy="44" r="26" fill="{PINK}"/></svg>'
     + cree("crC", "think", 40, 1010, 240))
scene("sC", c, T_C, T_D)
show("#crC", T_C)
to("#crC", {"x": -120, "opacity": 0}, {"x": 0, "opacity": 1}, T_C + 0.25, 0.4, "back.out(1.6)")
to("#lev", {"rotation": 0}, {"rotation": 22}, T_C + 0.05, 0.16, "power2.in", pre=False, rep=1)
st("#lev", {"transformOrigin": "20px 280px"}, 0)
SH = 170   # symbol height
t_rw = W("reward")
for r in range(3):           # spin 1: lands 7 7 7 on "reward" (index 9 / 13 / 17 are "7")
    stop = [9, 13, 17][r]
    to(f"#rl{r}", {"y": 0}, {"y": -SH * stop}, T_C + 0.05, t_rw - T_C + 0.1 + 0.14 * r, "power3.out")
    sfx("flip", t_rw + 0.1 + 0.14 * r, -14)
sfx("slot", T_C + 0.05, -8)
t_kn = W("knowing")
for r in range(3):           # spin 2: "the not knowing": keeps spinning, the last reel flickers on "?"
    stop = [9, 13, 17][r]
    to(f"#rl{r}", {"y": -SH * stop}, {"y": -SH * (stop - 9)}, T_KN - 0.05, 0.001, "none", pre=False)
    to(f"#rl{r}", {"y": -SH * (stop - 9)}, {"y": -SH * (stop + 2)}, T_KN - 0.04, T_D - T_KN + 0.2, "none", pre=False)
    to(f"#rl{r}", {"filter": "blur(0px)"}, {"filter": "blur(3px)"}, T_KN - 0.04, 0.2, "power2.out", pre=False)
sfx("slot", T_KN - 0.05, -8)
cls("#slot", "neo pk", T_KN)
punch("#slot", t_kn, 1.05)
sparkle(t_kn + 0.1, 450, 760, 8, 300)
to("#lev", {"rotation": 0}, {"rotation": 22}, T_KN - 0.08, 0.16, "power2.in", pre=False, rep=1)

# ================================================================== D: the loop track (3D; scenes between the station visits)
OVER.append(cree("runC", "walk", 0, 0, 190, z=16, op=0))
OVER.append('<div id="lk4"><svg viewBox="0 0 100 120"><path d="M28 54 V36 A22 22 0 0 1 72 36 V54" fill="none" stroke="#fff" stroke-width="10"/>'
            f'<rect x="14" y="52" width="72" height="58" rx="12" fill="url(#lg)"/><circle cx="50" cy="78" r="8" fill="#fff"/><rect x="46" y="80" width="8" height="18" rx="3" fill="#fff"/>'
            f'<defs><linearGradient id="lg" x1="0" x2="1"><stop offset="0" stop-color="{HOT}"/><stop offset=".5" stop-color="{MID}"/><stop offset="1" stop-color="{CORAL}"/></linearGradient></defs></svg></div>')
sfx("whoosh_tech", T_D - 0.25, -8)
for k in range(4):
    sfx("pop", T_D + 0.25 + 0.12 * k, -10)
for k in range(4):
    sfx("swish", ST[k] + 0.05, -10)
    sfx("pop", ST[k] + 0.55, -6)
sfx("lock", W("4") - 0.05, -2)
sfx("buzz", W("4"), -12)
sfx("riser", W("keeps") - 1.5, -10)
for k in range(3):
    sfx("whoosh_tech", W("keeps") + 0.32 * k - 0.4, -14)

# ---------------- step 1 detail: three stakes
ROWS = [("SOMEONE", "TO ROOT FOR", W("someone")), ("SOMETHING", "TO LOSE", W("something")), ("A CLOCK", "TICKING", W("a", 1))]
s1 = ""
for k, (l1, l2, t) in enumerate(ROWS):
    y = 600 + 210 * k
    s1 += f'<i class="num" id="nm{k}" style="top:{y + 22}px">{k + 1}</i>'
    s1 += f'<div class="row" id="rw{k}" style="top:{y}px"><b>{l1}</b><b>{l2}</b></div>'
s1 += cree("ic0", "cheer", 280, 560, 190, op=0)
s1 += ('<svg class="gl" id="ic1" viewBox="0 0 120 110" style="left:300px;top:830px;width:150px;height:140px;opacity:0">'
       '<g id="hL"><path d="M60 100 L14 52 A26 26 0 0 1 60 20 L52 46 L64 62 L56 80 Z" fill="none" stroke="#fff" stroke-width="7" stroke-linejoin="round"/></g>'
       f'<g id="hR"><path d="M60 100 L106 52 A26 26 0 0 0 60 20 L52 46 L64 62 L56 80 Z" fill="none" stroke="{PINK}" stroke-width="7" stroke-linejoin="round"/></g></svg>')
s1 += ('<svg class="gl" id="ic2" viewBox="0 0 120 120" style="left:305px;top:1035px;width:140px;height:140px;opacity:0">'
       '<circle cx="60" cy="64" r="48" fill="none" stroke="#fff" stroke-width="7"/><path d="M48 8 H72 M60 8 V16" stroke="#fff" stroke-width="7" stroke-linecap="round"/>'
       f'<g id="hand" style="transform-origin:60px 64px"><path d="M60 64 L60 30" stroke="{PINK}" stroke-width="7" stroke-linecap="round"/></g>'
       '<circle cx="60" cy="64" r="6" fill="#fff"/></svg>')
scene("s1", s1, T_S1, ST[1] - 0.05)
for k in range(3):
    pop(f"#nm{k}", T_S1 + 0.05 + 0.1 * k, 0.28, 0.4, "pop", -12)
for k, (l1, l2, t) in enumerate(ROWS):
    to(f"#rw{k}", {"opacity": 0, "x": 80}, {"opacity": 1, "x": 0}, t - 0.06, 0.3, "power3.out")
    cls(f"#nm{k}", "num on", t - 0.06)
    punch(f"#nm{k}", t - 0.06, 1.2)
    sfx("swish", t - 0.1, -14)
pop("#ic0", ROWS[0][2], 0.36, 0.3)
sparkle(ROWS[0][2] + 0.25, 375, 680, 6, 120)
pop("#ic1", ROWS[1][2], 0.3, 0.4)
to("#hL", {"x": 0, "rotation": 0}, {"x": -10, "rotation": -10}, W("lose") - 0.05, 0.25, "back.out(3)", pre=False)
to("#hR", {"x": 0, "rotation": 0}, {"x": 10, "rotation": 10}, W("lose") - 0.05, 0.25, "back.out(3)", pre=False)
st("#hL", {"transformOrigin": "60px 100px"}, 0)
st("#hR", {"transformOrigin": "60px 100px"}, 0)
sfx("boom", W("lose") - 0.05, -16)
pop("#ic2", ROWS[2][2], 0.3, 0.4)
to("#hand", {"rotation": 0}, {"rotation": 360 * 2}, ROWS[2][2], ST[1] - ROWS[2][2], "none")
for k in range(4):
    sfx("tick", W("clock") + 0.25 * k, -6)

# ---------------- step 2 detail: the big question
Q = "What if your next seven days decide whether your Instagram finally grows?"
s2 = (cree("crQ", "think", 90, 560, 260, op=0) +
      '<div class="neo" id="scr"><small>LINE 1</small><p id="qt">' + typer("qt", Q, W("open"), WE("line") + 0.1) + '</p>'
      '<div id="ans"><small>ANSWER</small><i id="blr"></i>'
      '<svg viewBox="0 0 100 120" id="alk"><path d="M28 54 V36 A22 22 0 0 1 72 36 V54" fill="none" stroke="#fff" stroke-width="10"/>'
      f'<rect x="14" y="52" width="72" height="58" rx="12" fill="{PINK}"/></svg>'
      '<i id="hold"><i id="holdf"></i></i></div></div>')
scene("s2", s2, T_S2, ST[2] - 0.05)
pop("#crQ", T_S2 + 0.1, 0.36, 0.4)
glass_in("#scr", W("open") - 0.3, 0.45, -40, -200, 100)
sfx("flip", W("question") - 0.2, -8)
t_hold = W("hold")
to("#ans", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, t_hold - 0.1, 0.25)
pop("#alk", t_hold, 0.3, 0.3, "lock", -4)
to("#holdf", {"scaleX": 0}, {"scaleX": 1}, t_hold + 0.05, ST[2] - t_hold - 0.1, "none")
to("#alk", {"rotation": 0}, {"rotation": 8}, WE("answer") - 0.1, 0.05, "sine.inOut", pre=False, rep=5)

# ---------------- step 3 detail: the head fake
s3 = ('<i class="lbl" id="exl">WHAT THEY EXPECT</i>'
      '<div class="neo card" id="cA"><b>A</b><p>3 tips everyone gives you</p></div>'
      '<div class="neo card" id="cB"><div id="bq"><b>?</b></div><div id="bf"><b class="g">B</b><p>Forget all three.</p></div></div>'
      '<svg id="pth" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px">'
      + path("pA", "M540 1180 C 540 1100, 340 1090, 340 1010", "#fff", 12, 'class="gls"')
      + path("pB", "M540 1180 C 540 1100, 740 1090, 740 1010", PINK, 12, 'class="glp"') + '</svg>'
      + cree("crW", "walk", 455, 1030, 170, op=0) + cree("crS", "shock", 440, 1020, 200, op=0))
scene("s3", s3, T_S3, ST[3] - 0.05)
enter("#exl", T_S3 + 0.05, 20)
glass_in("#cA", T_S3 + 0.02, 0.45)
glass_in("#cB", T_S3 + 0.1, 0.45)
show("#crW", T_S3)
to("#crW", {"y": 100, "opacity": 0}, {"y": 0, "opacity": 1}, T_S3 + 0.15, 0.3, "back.out(1.6)")
t_gs, t_sn = W("guess"), W("snap")
draw("#pA", t_gs - 0.1, 0.9, "power1.inOut")
cls("#cA", "neo card hi", W("going") - 0.2)
to("#crW", {"x": 0}, {"x": -60}, t_gs, 0.9, "power1.inOut", pre=False)
# the snap
to("#pA", {"opacity": 1}, {"opacity": 0.15}, t_sn - 0.04, 0.1, "power2.out", pre=False)
draw("#pB", t_sn - 0.04, 0.16, "power3.out")
cls("#cA", "neo card dim", t_sn)
cls("#cB", "neo card pk", t_sn)
to("#cB", {"rotationY": 0}, {"rotationY": 90}, t_sn - 0.06, 0.08, "power2.in", pre=False)
hide("#bq", t_sn + 0.02)
show("#bf", t_sn + 0.02)
to("#cB", {"rotationY": -90}, {"rotationY": 0}, t_sn + 0.02, 0.22, "back.out(2)", pre=False)
hide("#crW", t_sn)
show("#crS", t_sn)
to("#crS", {"x": 80}, {"x": 120}, t_sn, 0.2, "power3.out", pre=False)
shake(t_sn, 10)
sfx("boom", t_sn - 0.02, -6)
sfx("whoosh_tech", t_sn - 0.66, -8)
sparkle(t_sn + 0.12, 745, 800, 10, 220)
st("#bf", {"opacity": 0}, 0)

# ================================================================== E: CTA
t_lp = W("loop", 1)
e1 = ('<div class="neo" id="cmt"><i class="av"></i><span id="ph0">Add a comment...</span><span id="lpt">'
      + "".join(f'<b id="lp{i}">{ch}</b>' for i, ch in enumerate("LOOP")) + '</span><i id="snd"><svg viewBox="0 0 40 40">'
      '<path d="M8 20 L32 8 L24 32 L19 22 Z" fill="#fff"/></svg></i></div>'
      '<div id="chips">' + "".join(f'<i class="chp" id="cp{k}"><b>{k + 1}</b></i>' for k in range(4)) + '</div>')
scene("sE1", e1, T_E, T_APP)
glass_in("#cmt", T_E + 0.02, 0.4)
for i in range(4):
    st(f"#lp{i}", {"display": "inline"}, t_lp + 0.09 * i)
    sfx("key", t_lp + 0.09 * i, -2)
hide("#ph0", t_lp)
pop("#snd", WE("loop", 1) + 0.05, 0.3, 0.4, "notif", -8)
for k in range(4):
    pop(f"#cp{k}", W("send") + 0.1 * k, 0.3, 0.3, "pop", -8)
cls("#cp3", "chp ok", W("four") + 0.1)
punch("#cp3", W("four") + 0.1, 1.25)
sparkle(W("four") + 0.15, 816, 1010, 8, 150)
sfx("shimmer", W("four") - 0.5, -10)

CQ = "What if your next seven days decide whether your Instagram finally grows?"
e2 = ('<div id="app"><div class="ahd"><img src="assets/img/creedom_logo.png" class="alg"><span class="acc"><i></i>creators.100x</span></div>'
      '<div class="ubl"><p>Rewrite this reel script using the story loop:</p><p class="bl">1. Stakes: someone to root for, something to lose&hellip;</p>'
      '<p class="bl">2. Big question: open one question in the first line&hellip;</p></div>'
      '<div class="crow" id="crw"><img src="assets/img/cree_stand.png"><span>CREE &middot; ON IT</span></div>'
      '<div class="rep" id="rep"><h4>The Three Instagram Growth Tips That Fail</h4><small>32-36 seconds</small>'
      '<b>HOOK (0-3s)</b><p id="rq">' + typer("rq", CQ, W("prompt") + 0.2, W("script") + 0.1, gain=-18) + '</p></div></div>'
      '<svg class="glp" id="inf" viewBox="0 0 400 200" style="left:130px;top:1140px;width:380px;height:150px">'
      + path("infp", "M200 100 C 160 40, 60 30, 60 100 S 160 160, 200 100 S 240 40, 340 100 S 240 160, 200 100", "url(#ig)", 14)
      + f'<defs><linearGradient id="ig" x1="0" x2="1"><stop offset="0" stop-color="{HOT}"/><stop offset=".5" stop-color="{MID}"/><stop offset="1" stop-color="{CORAL}"/></linearGradient></defs></svg>'
      + cree("crE", "wave", 700, 1080, 240, op=0))
scene("sE2", e2, T_APP, DUR + 1)
glass_in("#app", T_APP + 0.02, 0.5, -50, -280, 140)
sfx("notif", W("creedom") - 0.1, -6)
to("#crw", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0}, W("creedom"), 0.25)
to("#rep", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, W("prompt") - 0.05, 0.3)
draw("#infp", W("into") - 0.1, 1.0, "power2.inOut")
sfx("shimmer", W("into") - 0.4, -8)
pop("#crE", W("rewrites") - 0.1, 0.4, 0.4, "pop", -8)
to("#crE", {"rotation": 0}, {"rotation": 6}, W("loop", 2), 0.2, "sine.inOut", pre=False, rep=5)
st("#crE", {"transformOrigin": "50% 100%"}, 0)
sparkle(WE("loop", 2) + 0.05, 320, 1210, 10, 200)
sfx("pop", WE("loop", 2), -6)

# ================================================================== background life
for t in CUTS:
    to("#glowall", {"opacity": 1.0}, {"opacity": 0.55}, t - 0.05, 0.1, "power2.out", pre=False)
    to("#glowall", {"opacity": 0.55}, {"opacity": 1.0}, t + 0.05, 0.5, "power2.out", pre=False)
to("#gw0", {"x": 0, "y": 0}, {"x": 120, "y": 80}, 0, DUR, "sine.inOut")
to("#gw1", {"x": 0, "y": 0}, {"x": -100, "y": 120}, 0, DUR, "sine.inOut")
to("#spot", {"opacity": 0.8}, {"opacity": 1}, 0, 1.3, "sine.inOut", pre=False, rep=int(DUR / 1.3) - 1)
for k in range(int(DUR * 12)):
    st("#grain", {"backgroundPosition": f"{random.Random(k).randint(0, 400)}px {random.Random(k + 99).randint(0, 400)}px"}, k / 12)

CSS = f"""
@font-face {{ font-family: Poppins; font-weight: 400; src: url("assets/fonts/Poppins-Regular.ttf"); }}
@font-face {{ font-family: Poppins; font-weight: 600; src: url("assets/fonts/Poppins-SemiBold.ttf"); }}
@font-face {{ font-family: Poppins; font-weight: 700; src: url("assets/fonts/Poppins-Bold.ttf"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {BG}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {BG}; color: #fff; font-family: Poppins; }}
#glowall {{ position: absolute; inset: 0; }}
.glo {{ position: absolute; width: 1100px; height: 1100px; border-radius: 50%; }}
#spot {{ position: absolute; left: -100px; top: 380px; width: 1280px; height: 1100px; display: block;
  background: radial-gradient(ellipse at 50% 45%, rgba(255,255,255,.085), rgba(255,255,255,0) 62%); }}
#floor {{ position: absolute; left: 0; top: 1150px; width: 1080px; height: 770px; display: block;
  background: radial-gradient(ellipse at 50% 0%, rgba(255,255,255,.07), rgba(255,255,255,0) 60%), linear-gradient(rgba(255,255,255,.025), rgba(255,255,255,0)); }}
#vig {{ position: absolute; inset: 0; display: block; z-index: 29; pointer-events: none;
  background: radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%); }}
#grain {{ position: absolute; inset: -100px; background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>");
  opacity: .07; mix-blend-mode: screen; pointer-events: none; z-index: 30; }}
#cam {{ position: absolute; inset: 0; }}
.sc {{ position: absolute; inset: 0; opacity: 0; }}
.sc > * {{ position: absolute; }}
.cree {{ position: absolute; display: block; object-fit: contain; filter: drop-shadow(0 0 22px rgba(245,75,168,.35)); }}
.spk {{ position: absolute; display: block; background-size: contain; z-index: 12; opacity: 0; }}
.rng {{ position: absolute; display: block; border-radius: 50%; border: 6px solid #fff; opacity: 0; z-index: 9; }}
svg {{ position: absolute; overflow: visible; }}
.gl {{ filter: drop-shadow(0 0 5px rgba(255,255,255,.9)) drop-shadow(0 0 16px rgba(255,255,255,.35)); }}
.glp, .glp path {{ filter: drop-shadow(0 0 6px rgba(245,75,168,.95)) drop-shadow(0 0 20px rgba(245,21,232,.45)); }}
.gls {{ filter: drop-shadow(0 0 6px rgba(255,255,255,.9)); }}
.neo {{ position: absolute; border: 4px solid #fff; border-radius: 30px; background: rgba(255,255,255,.035);
  box-shadow: 0 0 10px rgba(255,255,255,.75), 0 0 38px rgba(255,255,255,.22), inset 0 0 14px rgba(255,255,255,.3); }}
.neo.pk {{ border-color: #FF8AD0; box-shadow: 0 0 12px rgba(245,75,168,.95), 0 0 50px rgba(245,21,232,.45), inset 0 0 18px rgba(245,75,168,.45); }}
.neo.dim {{ border-color: rgba(255,255,255,.28); box-shadow: none; opacity: .55; }}
.g {{ background: {GRAD}; -webkit-background-clip: text; background-clip: text; color: transparent; }}
/* titles */
.ttl {{ position: absolute; left: 100px; right: 100px; top: 300px; text-align: center; z-index: 20; }}
.tsm {{ font: 700 46px Poppins; letter-spacing: 10px; margin-bottom: 4px; }}
.tsm span {{ display: inline-block; background: {GRAD}; -webkit-background-clip: text; background-clip: text; color: transparent; }}
.tbg {{ font-weight: 700; line-height: 1.04; letter-spacing: -1px; text-shadow: 0 0 26px rgba(255,255,255,.35); white-space: nowrap; }}
.tbg span {{ display: inline-block; }}
.tbg span.g {{ text-shadow: none; filter: drop-shadow(0 0 16px rgba(245,75,168,.6)); }}
/* captions */
.cap {{ position: absolute; left: 60px; right: 60px; top: 1286px; display: flex; justify-content: center; gap: 8px; opacity: 0; z-index: 21; }}
.w {{ font: 600 50px Poppins; padding: 2px 16px 0; border-radius: 14px; color: rgba(255,255,255,.4); }}
.w.on {{ background: #fff; color: #050406; box-shadow: 0 0 22px rgba(255,255,255,.6); }}
.w.on.pk {{ background: {GRAD}; color: #fff; box-shadow: 0 0 24px rgba(245,75,168,.75); }}
.w.past {{ color: #fff; }}
/* timeline */
#tlb {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 21; opacity: 0; pointer-events: none; }}
#tln {{ position: absolute; left: {TX0}px; top: 1458px; width: {TX1 - TX0}px; height: 4px; background: rgba(255,255,255,.22); display: block; border-radius: 2px; }}
#tfill {{ position: absolute; left: {TX0}px; top: 1458px; width: {TX1 - TX0}px; height: 4px; background: #fff; display: block; transform-origin: 0 50%; box-shadow: 0 0 10px rgba(255,255,255,.8); }}
#tdot {{ position: absolute; left: {TX0 - 9}px; top: 1451px; width: 18px; height: 18px; border-radius: 50%; background: #fff; display: block; box-shadow: 0 0 14px #fff; }}
.tab {{ position: absolute; top: 1404px; width: 38px; height: 38px; border-radius: 9px; border: 2px solid rgba(255,255,255,.5); font: 700 20px/34px Poppins;
  text-align: center; color: rgba(255,255,255,.7); }}
.tab.on {{ background: #fff; color: #050406; border-color: #fff; box-shadow: 0 0 14px rgba(255,255,255,.7); }}
.tab.on.k4, .tab.on.lp {{ background: {GRAD}; color: #fff; border-color: #FF8AD0; box-shadow: 0 0 16px rgba(245,75,168,.8); }}
.tab svg {{ position: absolute; left: 4px; top: 8px; width: 26px; height: 16px; }}
.tck {{ position: absolute; top: 1442px; width: 2px; height: 16px; background: rgba(255,255,255,.5); display: block; }}
.tts {{ position: absolute; left: {TX0}px; top: 1474px; font: 600 20px Poppins; letter-spacing: 2px; color: rgba(255,255,255,.6); opacity: 0; }}
#tlab {{ position: absolute; right: {1080 - TX1}px; top: 1474px; font: 700 20px Poppins; letter-spacing: 5px; color: rgba(255,255,255,.75); }}
/* A */
.notch {{ position: absolute; left: 100px; top: 18px; width: 80px; height: 14px; border-radius: 7px; background: rgba(255,255,255,.7); display: block; }}
.pbar {{ position: absolute; left: 26px; right: 26px; top: 214px; height: 6px; border-radius: 3px; background: rgba(255,255,255,.25); display: block; }}
#pfill {{ position: absolute; inset: 0; background: {GRAD}; border-radius: 3px; display: block; transform-origin: 0 50%; }}
/* B */
#pap {{ left: 190px; top: 600px; width: 600px; height: 660px; border-radius: 22px; background: #F4F2EE; color: #121212; z-index: 3;
  box-shadow: 0 0 30px rgba(255,255,255,.35), 0 0 90px rgba(255,255,255,.12); }}
#pap > * {{ position: absolute; }}
.pmh {{ left: 44px; right: 44px; top: 34px; display: flex; justify-content: space-between; align-items: baseline; }}
.pmh b {{ font: 700 40px Poppins; letter-spacing: 4px; }}
.pmh small {{ font: 600 26px Poppins; color: #777; }}
.prl {{ left: 44px; right: 44px; top: 98px; height: 3px; background: #121212; display: block; }}
.ptl {{ left: 44px; right: 44px; top: 122px; font: 600 31px/1.32 Poppins; }}
.pau {{ left: 44px; top: 300px; font: 400 24px Poppins; color: #666; }}
.ax {{ font: 600 20px Poppins; fill: #555; }}
#chw {{ left: 44px; top: 350px; width: 470px; height: 250px; }}
.bar {{ position: absolute; width: 48px; border-radius: 6px; display: block; transform-origin: 50% 100%; }}
.pxl {{ left: 0; right: 0; top: 606px; text-align: center; font: 400 21px Poppins; color: #666; }}
#pk50 {{ left: 228px; top: 316px; width: 120px; height: 52px; border-radius: 26px; background: {GRAD}; display: block; opacity: 0; text-align: center;
  box-shadow: 0 6px 20px rgba(245,75,168,.45); }}
#pk50 b {{ font: 700 26px/52px Poppins; color: #fff; }}
#gg {{ position: absolute; left: 720px; top: 980px; width: 240px; height: 190px; z-index: 8; opacity: 0; }}
#gg b {{ position: absolute; left: 0; right: 0; top: 150px; text-align: center; font: 700 22px Poppins; letter-spacing: 5px; color: #fff; }}
#gg.hot b {{ color: #FF8AD0; }}
#ndl {{ position: absolute; left: 117px; top: 40px; width: 6px; height: 86px; border-radius: 3px; background: #fff; display: block; transform-origin: 3px 84px;
  box-shadow: 0 0 10px #fff; }}
#gg.hot #ndl {{ background: {PINK}; box-shadow: 0 0 14px {PINK}; }}
#nhub {{ position: absolute; left: 108px; top: 112px; width: 24px; height: 24px; border-radius: 50%; background: #fff; display: block; }}
/* C */
#slot {{ left: 190px; top: 600px; width: 540px; height: 460px; border-radius: 40px; }}
.sl0 {{ position: absolute; left: 40px; right: 40px; top: 28px; height: 36px; border-radius: 18px; display: block; background: {GRAD}; opacity: .85;
  box-shadow: 0 0 20px rgba(245,75,168,.6); }}
.win {{ position: absolute; top: 110px; width: 140px; height: 170px; border-radius: 18px; border: 3px solid rgba(255,255,255,.8); overflow: hidden; background: rgba(255,255,255,.05); }}
.strip b {{ display: block; height: 170px; font: 700 104px/170px Poppins; text-align: center; color: #fff; text-shadow: 0 0 16px rgba(255,255,255,.7); }}
.sl1 {{ position: absolute; left: 40px; right: 40px; top: 318px; height: 8px; border-radius: 4px; background: rgba(255,255,255,.55); display: block; }}
.sl2 {{ position: absolute; left: 70px; top: 356px; width: 150px; height: 64px; border-radius: 16px; border: 3px solid rgba(255,255,255,.6); display: block; }}
.sl3 {{ position: absolute; right: 70px; top: 356px; width: 64px; height: 64px; border-radius: 50%; background: {PINK}; display: block; box-shadow: 0 0 18px {PINK}; }}
/* runner + lock (3D-positioned) */
#runC {{ position: absolute; left: 0; top: 0; }}
#lk4 {{ position: absolute; left: 0; top: 0; width: 120px; height: 144px; z-index: 16; opacity: 0; display: block; filter: drop-shadow(0 0 14px rgba(245,75,168,.9)); }}
#lk4 svg {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
/* step 1 */
.num {{ position: absolute; left: 140px; width: 120px; height: 120px; border-radius: 50%; border: 4px dashed rgba(255,255,255,.55); font: 700 54px/112px Poppins;
  text-align: center; color: rgba(255,255,255,.6); display: block; opacity: 0; }}
.num.on {{ border: 4px solid #fff; color: #fff; box-shadow: 0 0 14px rgba(255,255,255,.8), inset 0 0 12px rgba(255,255,255,.4); }}
.row {{ position: absolute; margin-top: 16px; left: 490px; width: 480px; opacity: 0; }}
.row b {{ display: block; font: 700 50px/1.12 Poppins; white-space: nowrap; }}
.row b + b {{ font-weight: 600; font-size: 42px; color: #FF8AD0; }}
/* step 2 */
#scr {{ left: 140px; top: 900px; width: 800px; height: 360px; padding: 26px 40px; }}
#scr small, #ans small {{ display: block; font: 700 22px Poppins; letter-spacing: 6px; color: rgba(255,255,255,.6); }}
#qt {{ margin-top: 8px; font: 600 38px/1.36 Poppins; }}
.ch {{ display: none; }}
#ans {{ position: absolute; left: 40px; right: 40px; top: 254px; opacity: 0; }}
#blr {{ position: absolute; left: 150px; top: -6px; width: 440px; height: 36px; border-radius: 18px; display: block; filter: blur(7px);
  background: repeating-linear-gradient(90deg, rgba(255,255,255,.8) 0 60px, rgba(255,255,255,.2) 60px 80px); }}
#alk {{ left: 640px; top: -26px; width: 56px; height: 68px; opacity: 0; filter: drop-shadow(0 0 10px rgba(245,75,168,.9)); }}
#hold {{ position: absolute; left: 0; right: 0; top: 56px; height: 8px; border-radius: 4px; background: rgba(255,255,255,.2); display: block; }}
#holdf {{ position: absolute; inset: 0; border-radius: 4px; background: {GRAD}; display: block; transform-origin: 0 50%; }}
/* step 3 */
.lbl {{ position: absolute; left: 196px; top: 560px; font: 700 22px Poppins; letter-spacing: 5px; font-style: normal; padding: 6px 18px; border-radius: 10px;
  border: 2px solid rgba(255,255,255,.6); color: #fff; opacity: 0; }}
.card {{ top: 610px; width: 300px; height: 400px; text-align: center; }}
.card b {{ display: block; font: 700 190px/1 Poppins; margin-top: 56px; }}
.card p {{ font: 600 30px/1.3 Poppins; padding: 0 22px; margin-top: 40px; }}
#cA {{ left: 190px; }} #cB {{ left: 590px; }}
.card.hi {{ box-shadow: 0 0 16px rgba(255,255,255,1), 0 0 60px rgba(255,255,255,.4), inset 0 0 20px rgba(255,255,255,.4); }}
#bq b {{ color: rgba(255,255,255,.5); margin-top: 90px; }}
#bf {{ position: absolute; inset: 0; }}
/* CTA */
#cmt {{ left: 140px; top: 620px; width: 800px; height: 120px; border-radius: 60px; }}
#cmt .av {{ position: absolute; left: 22px; top: 22px; width: 68px; height: 68px; border-radius: 50%; background: {GRAD}; display: block; }}
#ph0 {{ position: absolute; left: 112px; top: 34px; font: 400 38px Poppins; color: rgba(255,255,255,.5); }}
#lpt b {{ display: none; }}
#lpt {{ position: absolute; left: 112px; top: 24px; font: 700 52px Poppins; letter-spacing: 4px; }}
#snd {{ position: absolute; right: 18px; top: 18px; width: 76px; height: 76px; border-radius: 50%; background: {GRAD}; display: block; opacity: 0;
  box-shadow: 0 0 20px rgba(245,75,168,.7); }}
#snd svg {{ left: 18px; top: 18px; width: 40px; height: 40px; }}
#chips {{ position: absolute; left: 170px; top: 960px; width: 740px; height: 130px; }}
.chp {{ position: absolute; top: 0; width: 140px; height: 120px; border-radius: 24px; border: 4px solid #fff; display: block; opacity: 0; text-align: center;
  box-shadow: 0 0 12px rgba(255,255,255,.7); background: rgba(255,255,255,.04); }}
.chp b {{ font: 700 64px/112px Poppins; }}
#cp0 {{ left: 0; }} #cp1 {{ left: 200px; }} #cp2 {{ left: 400px; }} #cp3 {{ left: 600px; }}
.chp.ok {{ background: {GRAD}; border-color: #FF8AD0; box-shadow: 0 0 26px rgba(245,75,168,.9); }}
#app {{ left: 150px; top: 590px; width: 780px; height: 575px; border-radius: 40px; background: #F6F6F4; color: #0B0B0B; z-index: 4;
  box-shadow: 0 0 34px rgba(255,255,255,.3), 0 0 110px rgba(245,75,168,.25); overflow: hidden; }}
#app > * {{ position: absolute; }}
.ahd {{ left: 32px; right: 32px; top: 26px; height: 60px; display: flex; justify-content: space-between; align-items: center; }}
.alg {{ height: 52px; width: auto; }}
.acc {{ font: 600 22px Poppins; color: #444; display: flex; align-items: center; gap: 8px; }}
.acc i {{ width: 20px; height: 20px; border-radius: 6px; border: 3px solid {PINK}; display: block; }}
.ubl {{ left: 32px; right: 32px; top: 104px; padding: 18px 24px; border-radius: 22px; background: #1E1E1E; color: #fff; }}
.ubl p {{ font: 400 23px/1.45 Poppins; }}
.ubl p.bl {{ filter: blur(5px); opacity: .85; }}
.crow {{ left: 34px; top: 296px; display: flex; align-items: center; gap: 12px; opacity: 0; }}
.crow img {{ width: 44px; height: 44px; border-radius: 50%; background: #FDE6F1; object-fit: cover; object-position: 50% 25%; }}
.crow span {{ font: 600 20px Poppins; letter-spacing: 4px; color: #8a8a83; }}
.rep {{ left: 34px; right: 34px; top: 356px; opacity: 0; }}
.rep h4 {{ font: 700 28px/1.25 Poppins; white-space: nowrap; }}
.rep small {{ display: block; font: 400 21px Poppins; color: #8a8a83; margin: 2px 0 10px; }}
.rep b {{ display: block; font: 700 21px Poppins; letter-spacing: 1px; }}
.rep p {{ font: 400 23px/1.4 Poppins; margin-top: 4px; }}
#gl3d {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 14; pointer-events: none; transform-origin: 50% 50%; }}
"""

GLOWS = ('<div id="glowall"><i id="spot"></i><i id="floor"></i>'
         '<i class="glo" id="gw0" style="left:-520px;top:-380px;background:radial-gradient(circle,rgba(245,21,232,.13),rgba(245,21,232,0) 64%)"></i>'
         '<i class="glo" id="gw1" style="right:-560px;bottom:-300px;background:radial-gradient(circle,rgba(245,135,108,.11),rgba(245,135,108,0) 64%)"></i>'
         '</div>')

T3 = {"DUR": DUR, "T_B": T_B, "T_D": T_D, "ST": ST, "T_S1": T_S1, "T_S2": T_S2, "T_S3": T_S3, "T_E": T_E, "T_PL": T_APP,
      "imp": W("impossible"), "skip": W("skip"), "keeps": W("keeps"), "end": WE("end"), "four": W("4"),
      "q": W("question"), "hold": W("hold"), "lp": t_lp}
T3 = {k: ([round(x, 3) for x in v] if isinstance(v, list) else round(v, 3)) for k, v in T3.items()}
GLYPHS = (P / "plan/glyphs.json").read_text()

html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>The story loop: reels that feel impossible to skip (Creedom) 9x16</title>
<script src="assets/vendor/gsap.min.js"></script>
<script type="importmap">{{"imports": {{"three": "./assets/vendor/three/three.module.min.js", "three/addons/": "./assets/vendor/three/"}}}}</script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
  {GLOWS}
  <div id="cam">{"".join(H)}</div>
  {"".join(caps)}
  <canvas id="gl3d" width="1080" height="1920"></canvas>
  {"".join(OVER)}
  <i id="vig"></i>
  <div id="grain"></div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{paused: true}});
{chr(10).join(TL)}
tl.set({{}}, {{}}, {DUR:.2f});
{chr(10).join(f'gsap.set("{s}", {{{k}: {json.dumps(v) if isinstance(v, str) else v}}});' for (s, k), (t, kind, v) in sorted(EARLY.items()) if kind == "from")}
window.__timelines["main"] = tl;
window.__T = {json.dumps(T3)};
window.__G = {GLYPHS};
</script>
<script type="module" src="build/three_layer.js"></script>
</body>
</html>
"""
(P / "index.html").write_text(html)
(P / "plan/sfx_events.json").write_text(json.dumps(sorted(SFX, key=lambda e: e["t"]), indent=0))
print(f"index.html: {len(TL)} entries, {len(SFX)} sfx, DUR {DUR}, cuts at {[round(x, 2) for x in CUTS]}")
