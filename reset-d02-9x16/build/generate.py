"""Creator Reset 2027, Day 2 of 20: "Build your own 2026 Instagram Wrapped" (Creedom reels PDF, reel 2).

Same look and systems as Day 1 (reset-d01-9x16): warm off-white #FDF4F4, lime and pink corner glows, a drifting dot
grid, ink #101111 type, hot pink #FD0B68 accent, lime #CCFB79 highlighter; the spoken words are the only headline
(word by word); a three.js layer for the hero objects (build/three_layer.js). Fonts: Bebas Neue + Poppins.

Scenes (times follow plan/words.json; length = last word + 1.5 s):
  S1 hook     a wrapped gift with a music tag (theirs); on "Instagram" it swings away and a flat box net folds itself
              into a new gift with a reel tag (you build your own)
  S2 step 1   a phone: tap the Reels tab, the grid scrolls back, a month card flips DEC -> JAN
  S3 step 2   five top reels get ringed, the screen flashes like a screenshot, each one flies onto a pile
  S4 step 3   an AI chat window: the pile drops in as attachments, the prompt types (blurred), send
  S5 results  three 3D Wrapped cards flip in: BEST HOOK, BEST TOPIC, BIGGEST FLOP (that one flops over)
  S6 twist    a creator asks the question; on "stings" a bee stings them
  S7 CTA      COMMENT + WRAPPED keycaps, a comment bubble, the DM with the prompt, DAY 3 tomorrow
  loop        the last beat turns back into the opening gift
Writes index.html and plan/sfx_events.json.
"""
import json
import math
import pathlib
import random

P = pathlib.Path(__file__).resolve().parent.parent
WORDS = json.loads((P / "plan/words.json").read_text())
BG, INK, GREY, PINK, LIME = "#FDF4F4", "#101111", "#6A6560", "#FD0B68", "#CCFB79"
LINE = "#E9DEDE"
GRAD = "linear-gradient(160deg, #7B3FF2 0%, #D93BE0 45%, #FD0B68 75%, #FF8A5C 100%)"   # our Wrapped gradient

# "|" marks where the on-screen headline changes to its next phrase
SCRIPT_RAW = ('Spotify gives you a Wrapped. | For Instagram... you build your own. | '
              'Open your Reels tab | and scroll back to January. | Screenshot your five | most-viewed reels. | '
              'Paste them into ChatGPT | or Claude with my prompt. | Best hook. | Best topic. | Biggest flop. | '
              'Then ask... | "What should I stop posting?" | That one stings. | '
              "Comment WRAPPED and I'll send you the prompt.").split()
SCRIPT, BREAK = [], set()
for tok in SCRIPT_RAW:
    if tok == "|":
        BREAK.add(len(SCRIPT))
    else:
        SCRIPT.append(tok)
assert len(SCRIPT) == len(WORDS), (len(SCRIPT), len(WORDS))
DUR = round(WORDS[-1]["e"] + 1.5, 2)
KEY = {"wrapped", "own", "january", "five", "prompt", "flop", "stop", "stings"}   # lime highlighter once spoken


def norm(w):
    return w.lower().strip(',.!?:"')


def W(word, nth=0):
    """Start time of the nth script word equal to `word` (case-insensitive, punctuation ignored)."""
    hits = [WORDS[i]["s"] for i, w in enumerate(SCRIPT) if norm(w) == word.lower()]
    return hits[nth]


def WE(word, nth=0):
    hits = [WORDS[i]["e"] for i, w in enumerate(SCRIPT) if norm(w) == word.lower()]
    return hits[nth]


S2, S3, S4 = W("open") - 0.08, W("screenshot") - 0.08, W("paste") - 0.08
S5, S6, S7 = W("best") - 0.08, W("then") - 0.08, W("comment") - 0.08
STEPS = [S2, S3, S4]

TL, SFX, EARLY = [], [], {}
OVER = []      # overlays drawn above the headline
TL, SFX, EARLY = [], [], {}
OVER = []      # overlays drawn above the headline (rule cards)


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


def sfx(kind, t, gain=0.0):
    SFX.append({"kind": kind, "t": round(max(0, t), 3), "gain": gain})


def show(sel, t): st(sel, {"opacity": 1}, t)
def hide(sel, t): st(sel, {"opacity": 0}, t)


def enter(sel, t, y=40, d=0.32, ease="power3.out"):
    to(sel, {"opacity": 0, "y": y}, {"opacity": 1, "y": 0}, t, d, ease)


def pop(sel, t, d=0.3, s0=0.5):
    to(sel, {"opacity": 0, "scale": s0}, {"opacity": 1, "scale": 1}, t, d, "back.out(2)")


def punch(sel, t, s=1.06):
    to(sel, {"scale": s}, {"scale": 1}, t, 0.3, "power2.out")


def shake(t, amp=4, dur=0.24):
    for k in range(8):
        a = amp * (1 - k / 8)
        st("#cam", {"x": round(a * math.sin(k * 2.4), 1), "y": round(a * math.cos(k * 1.9), 1)}, t + k * dur / 8)
    st("#cam", {"x": 0, "y": 0}, t + dur)


def draw(sel, t, d=0.45, ease="power2.inOut"):
    to(sel, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, t, d, ease)


H, SPK = [], [0]


def scene(id_, html, t0, t1, first=False):
    """Scene in: rise + settle; out: lift away. Each cut gets a soft whoosh."""
    H.append(f'<div class="sc" id="{id_}">{html}</div>')
    if not first:
        to(f"#{id_}", {"opacity": 0, "y": 70, "scale": 0.97}, {"opacity": 1, "y": 0, "scale": 1}, t0, 0.34, "power3.out")
        sfx("es_swish", t0 - 0.06, -16)
    to(f"#{id_}", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -60}, t1 - 0.16, 0.16, "power2.in", pre=False)
    hide(f"#{id_}", t1)


def sparkle(t, x, y, n=7, r=130, col=PINK):
    """A small burst of 4-point stars around (x, y)."""
    k0 = SPK[0]
    rd = random.Random(k0)
    for k in range(n):
        i = k0 + k
        a = 2 * math.pi * k / n + rd.uniform(-0.3, 0.3)
        sz = rd.randint(18, 34)
        c = col if k % 2 else LIME
        H.append(f'<i class="spk" id="sp{i}" style="left:{x - sz // 2}px;top:{y - sz // 2}px;width:{sz}px;height:{sz}px;background:{c}"></i>')
        dx, dy = round(math.cos(a) * r * rd.uniform(0.7, 1.1)), round(math.sin(a) * r * rd.uniform(0.7, 1.1))
        to(f"#sp{i}", {"opacity": 0, "x": 0, "y": 0, "scale": 0.2, "rotation": 0},
           {"opacity": 1, "x": dx * 0.7, "y": dy * 0.7, "scale": 1, "rotation": 90}, t, 0.22, "power2.out")
        to(f"#sp{i}", {"opacity": 1, "x": dx * 0.7, "y": dy * 0.7, "scale": 1, "rotation": 90},
           {"opacity": 0, "x": dx, "y": dy, "scale": 0.3, "rotation": 180}, t + 0.22, 0.35, "power2.in", pre=False)
    SPK[0] += n


def path(id_, d, color=INK, w=6):
    return (f'<path id="{id_}" d="{d}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round" '
            f'pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1"/>')


# ================================================================== flat cartoon characters (SVG, animated by part)
INIT = []      # svgOrigin for each rotating part, set before the timeline is built


def char_svg(cid, skin, hair, shirt, style="short", hold=None, shades=False, w=200, x=0, y=0, z=5, css=""):
    """A flat cartoon person, viewBox 220x330. Animated parts: {cid}_aL / _aR arms (rotate about the shoulder),
    _hd head (sways about the neck), _ey eyes (blink), _ec happy closed eyes, mouths _ms smile / _mh laugh /
    _mf frown / _mo shocked, brows _bn neutral / _bw worried, _sw sweat, _fl camera flash.
    hold: None, "phone", "dumbbells" or "camera"."""
    h = round(w * 1.5)
    INIT.extend([(f"#{cid}_aL", "64 240"), (f"#{cid}_aR", "156 240"), (f"#{cid}_hd", "110 200"), (f"#{cid}_ey", "110 130")])
    stroke = f'stroke="{shirt}" stroke-width="30" stroke-linecap="round" fill="none"'
    o = ['<ellipse cx="110" cy="324" rx="80" ry="8" fill="rgba(16,17,17,.13)"/>']
    if style == "long":
        o.append(f'<path d="M42 128 C40 66 78 46 110 46 C144 46 182 66 178 128 L186 250 C150 262 70 262 34 250 Z" fill="{hair}"/>')
    if style == "bun":
        o.append(f'<circle cx="110" cy="50" r="27" fill="{hair}"/>')
    dumb = lambda cx: (f'<rect x="{cx - 24}" y="311" width="48" height="10" rx="4" fill="#4A4A4F"/>'
                       f'<rect x="{cx - 32}" y="296" width="14" height="40" rx="4" fill="{INK}"/><rect x="{cx + 18}" y="296" width="14" height="40" rx="4" fill="{INK}"/>')
    exL = dumb(52) if hold == "dumbbells" else ""
    exR = dumb(168) if hold == "dumbbells" else ""
    if hold == "camera":   # drawn upright for when the arm is raised (-165 deg)
        exR = (f'<g transform="rotate(165 168 316)"><rect x="140" y="292" width="58" height="40" rx="9" fill="{INK}"/>'
               f'<rect x="146" y="285" width="16" height="9" rx="2" fill="{INK}"/>'
               f'<circle cx="169" cy="312" r="13" fill="#B9E3FF" stroke="#fff" stroke-width="4"/>'
               f'<circle id="{cid}_fl" cx="150" cy="290" r="26" fill="#fff" style="opacity:0"/></g>')
    o.append(f'<g id="{cid}_aL"><path d="M64 240 C52 266 48 292 52 314" {stroke}/><circle cx="52" cy="316" r="14" fill="{skin}"/>{exL}</g>')
    armR = f'<g id="{cid}_aR"><path d="M156 240 C168 266 172 292 168 314" {stroke}/><circle cx="168" cy="316" r="14" fill="{skin}"/>{exR}</g>'
    if hold == "phone":
        armR = (f'<g id="{cid}_aR"><path d="M156 240 C184 262 178 290 146 288" {stroke}/>'
                f'<rect x="112" y="232" width="42" height="68" rx="9" fill="{INK}"/><rect x="117" y="239" width="32" height="52" rx="5" fill="#FFD24A"/>'
                f'<circle cx="142" cy="288" r="14" fill="{skin}"/></g>')
    else:
        o.append(armR)
    o.append(f'<rect x="98" y="172" width="24" height="44" rx="10" fill="{skin}"/>')
    o.append(f'<path d="M42 322 C42 244 72 206 110 206 C148 206 178 244 178 322 Z" fill="{shirt}"/>'
             '<path d="M94 208 Q110 230 126 208" fill="none" stroke="rgba(0,0,0,.14)" stroke-width="5"/>')
    if hold == "phone":
        o.append(armR)
    hd = [f'<circle cx="48" cy="132" r="13" fill="{skin}"/><circle cx="172" cy="132" r="13" fill="{skin}"/>',
          f'<circle cx="110" cy="124" r="64" fill="{skin}"/>']
    if style in ("short", "band"):
        hd.append(f'<path d="M46 122 C42 70 76 50 112 52 C150 54 180 78 174 124 C166 104 148 92 126 92 C118 102 100 106 84 98 C70 104 56 110 46 122 Z" fill="{hair}"/>')
    if style == "band":
        hd.append(f'<rect x="48" y="94" width="124" height="16" rx="8" fill="{PINK}"/>')
    if style == "long":
        hd.append(f'<path d="M46 126 C42 68 78 50 110 50 C148 50 180 72 174 126 C160 96 140 84 112 84 C90 92 66 100 46 126 Z" fill="{hair}"/>')
    if style == "bun":
        hd.append(f'<path d="M48 118 C48 74 78 58 110 58 C142 58 172 74 172 118 C150 96 70 96 48 118 Z" fill="{hair}"/>')
    if style == "beanie":
        hd.append(f'<path d="M42 118 C42 56 78 38 110 38 C142 38 178 56 178 118 Z" fill="{hair}"/>'
                  '<rect x="38" y="104" width="144" height="24" rx="12" fill="rgba(0,0,0,.22)"/>'
                  f'<circle cx="110" cy="34" r="15" fill="{hair}"/>')
    if style == "cap":
        hd.append(f'<path d="M48 110 C48 62 80 46 110 46 C140 46 172 62 172 110 Z" fill="{hair}"/>'
                  f'<path d="M150 98 L204 104 C204 116 184 118 164 116 L150 112 Z" fill="{hair}"/>'
                  '<rect x="46" y="100" width="128" height="12" rx="6" fill="rgba(0,0,0,.18)"/>')
    br = 'stroke="rgba(16,17,17,.8)" stroke-width="5" stroke-linecap="round" fill="none"'
    hd.append(f'<g id="{cid}_bn"><path d="M76 106 Q87 99 98 105" {br}/><path d="M122 105 Q133 99 144 106" {br}/></g>'
              f'<g id="{cid}_bw" style="opacity:0"><path d="M76 108 L98 100" {br}/><path d="M144 108 L122 100" {br}/></g>')
    hd.append(f'<g id="{cid}_ey"><ellipse cx="88" cy="130" rx="8" ry="11" fill="{INK}"/><ellipse cx="132" cy="130" rx="8" ry="11" fill="{INK}"/>'
              '<circle cx="91" cy="126" r="3" fill="#fff"/><circle cx="135" cy="126" r="3" fill="#fff"/></g>'
              f'<g id="{cid}_ec" style="opacity:0"><path d="M79 133 Q88 121 97 133" {br}/><path d="M123 133 Q132 121 141 133" {br}/></g>')
    hd.append('<ellipse cx="72" cy="153" rx="12" ry="7" fill="#FF8FB8" opacity=".55"/><ellipse cx="148" cy="153" rx="12" ry="7" fill="#FF8FB8" opacity=".55"/>')
    mo = f'stroke="{INK}" stroke-width="5" stroke-linecap="round" fill="none"'
    smile = "M96 158 Q114 167 127 152" if shades else "M97 156 Q110 168 123 156"
    hd.append(f'<path id="{cid}_ms" d="{smile}" {mo}/>'
              f'<g id="{cid}_mh" style="opacity:0"><path d="M93 151 Q110 182 127 151 Z" fill="{INK}"/><path d="M101 167 Q110 160 119 167 Q110 175 101 167 Z" fill="#FF6B8F"/></g>'
              f'<path id="{cid}_mf" d="M98 166 Q110 154 122 166" {mo} style="opacity:0"/>'
              f'<ellipse id="{cid}_mo" cx="110" cy="163" rx="9" ry="12" fill="{INK}" style="opacity:0"/>')
    if shades:
        hd.append(f'<g><rect x="68" y="114" width="38" height="28" rx="11" fill="{INK}"/><rect x="114" y="114" width="38" height="28" rx="11" fill="{INK}"/>'
                  f'<path d="M104 124 L116 124" stroke="{INK}" stroke-width="5"/><path d="M74 121 L90 121" stroke="#fff" stroke-width="4" opacity=".55"/>'
                  '<path d="M120 121 L136 121" stroke="#fff" stroke-width="4" opacity=".55"/></g>')
    hd.append(f'<path id="{cid}_sw" d="M166 88 Q176 104 166 112 Q156 104 166 88 Z" fill="#7CC8FF" style="opacity:0"/>')
    o.append(f'<g id="{cid}_hd">' + "".join(hd) + "</g>")
    return (f'<div class="chr" id="{cid}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:{z};{css}">'
            f'<svg viewBox="0 0 220 330" width="{w}" height="{h}" overflow="visible">' + "".join(o) + "</svg></div>")


def face(cid, mood, t):
    """smile | laugh (closed eyes, open mouth) | sad (frown, worried brows) | shock (O mouth, worried brows)."""
    m = {"smile": "ms", "laugh": "mh", "sad": "mf", "shock": "mo"}[mood]
    for k in ("ms", "mh", "mf", "mo"):
        st(f"#{cid}_{k}", {"opacity": 1 if k == m else 0}, t)
    worried = mood in ("sad", "shock")
    st(f"#{cid}_bn", {"opacity": 0 if worried else 1}, t); st(f"#{cid}_bw", {"opacity": 1 if worried else 0}, t)
    st(f"#{cid}_ey", {"opacity": 0 if mood == "laugh" else 1}, t); st(f"#{cid}_ec", {"opacity": 1 if mood == "laugh" else 0}, t)


def life(cid, t0, t1, seed=0, sway=3):
    """Idle: the head sways, the eyes blink every 1.4-2.4 s."""
    rd = random.Random(seed)
    per = rd.uniform(1.1, 1.5)
    n = int((t1 - t0) / (per / 2))
    if n >= 2:
        to(f"#{cid}_hd", {"rotation": -sway}, {"rotation": sway}, t0, per / 2, "sine.inOut", pre=False, rep=n - 1)
    t = t0 + rd.uniform(0.3, 0.9)
    while t < t1 - 0.2:
        to(f"#{cid}_ey", {"scaleY": 1}, {"scaleY": 0.1}, t, 0.07, "power1.in", pre=False, rep=1)
        t += rd.uniform(1.4, 2.4)


def arm(cid, side, a0, a1, t, d=0.25, ease="back.out(1.6)"):
    to(f"#{cid}_a{side}", {"rotation": a0}, {"rotation": a1}, t, d, ease, pre=False)


def wave(cid, side, t, n=2):
    up = -150 if side == "R" else 150
    arm(cid, side, 0, up, t, 0.22)
    to(f"#{cid}_a{side}", {"rotation": up}, {"rotation": up + (28 if side == "R" else -28)}, t + 0.22, 0.15, "sine.inOut", pre=False, rep=2 * n - 1)
    arm(cid, side, up, 0, t + 0.22 + 0.3 * n, 0.3, "power2.inOut")


def jump(sel, t, h=34):
    to(sel, {"y": 0}, {"y": -h}, t, 0.16, "power2.out", pre=False, rep=1)




# ================================================================== S1 hook: their wrapped gift; you build your own
# The two gifts are 3D (build/three_layer.js, group "gift"); the DOM adds rays, rings and sparkles.
t_wr, t_ig, t_build, t_own = W("wrapped"), W("instagram"), W("build"), W("own")
scene("s1", '<div id="rays1"></div>', 0, S2, first=True)
shake(0.04, 5); sparkle(0.08, 540, 700, n=9, r=300)
sfx("es_boom", 0, -4); sfx("es_glasspop", 0.06, -12)
to("#cam", {"scale": 1.06}, {"scale": 1}, W("gives"), 0.35, "power3.out", pre=False)
sfx("es_glasspop", t_wr, -8); sparkle(t_wr + 0.05, 700, 560, n=6, r=120)
sfx("es_whoosh_tech", t_ig - 0.1, -10)
for k in range(5):                                       # the box net folds up, panel by panel
    sfx(f"domino{k % 4}", t_build - 0.05 + 0.13 * k, -10)
sfx("es_success", t_own + 0.1, -10); sparkle(t_own + 0.15, 540, 640, n=10, r=320)
shake(t_own + 0.12, 3)

# ================================================================== S2 + S3: the phone (Reels tab, scroll back, five screenshots)
PX, PY, PW, PH = 230, 650, 470, 860            # phone frame
GX0, GY0 = PX + 12 + 4, PY + 12 + 250          # grid window origin on the frame (screen inset 12, grid 250 down)
TW, TH, GAP = 142, 200, 6
NROWS = 14
WIN = PH - 24 - 250                             # grid window height (586)
SCROLL = NROWS * (TH + GAP) - GAP - WIN         # final scroll so the last rows sit at the bottom
HUES = ["#FFB3D2", "#CCFB79", "#B9E3FF", "#FFD24A", "#C9B6FF", "#FF9F8A", "#9EF0D0", "#F7C6FF"]
rv = random.Random(12)
TOP5 = {(NROWS - 3, 0): "1.2M", (NROWS - 3, 2): "486K", (NROWS - 2, 1): "312K", (NROWS - 1, 0): "208K", (NROWS - 1, 2): "157K"}
thumbs = []
for r in range(NROWS):
    for c in range(3):
        v = TOP5.get((r, c)) or f"{rv.choice([3, 4, 6, 8, 9, 11, 12, 14, 18, 22, 27])}.{rv.randint(1, 9)}K"
        hue = HUES[(r * 3 + c * 5) % len(HUES)]
        top5 = (r, c) in TOP5
        thumbs.append(f'<div class="th{" t5" if top5 else ""}" id="{"tp" + str(list(TOP5).index((r, c))) if top5 else f"th{r}_{c}"}" '
                      f'style="left:{c * (TW + GAP)}px;top:{r * (TH + GAP)}px;background:linear-gradient(165deg,{hue},#fff 140%)">'
                      f'<i class="tpl"></i><b class="vw"><i class="vt"></i>{v}</b></div>')
posts = "".join(f'<i class="pq" style="left:{c * 148}px;top:{r * 148}px;background:{HUES[(r * 2 + c) % 8]}"></i>' for r in range(4) for c in range(3))
phone = (f'<div id="ph"><div id="scr"><i id="notch"></i>'
         '<div id="pfh"><i id="pav"></i><div id="pst">' + "".join(f'<p><b>{n}</b><small>{l}</small></p>' for n, l in (("128", "posts"), ("12.4K", "followers"), ("310", "following"))) +
         '</div><b id="pnm">@your_page</b></div>'
         '<div id="tabs"><i class="tb tgrid"><u></u><u></u><u></u><u></u></i><i class="tb treel" id="treel"><u></u></i><i class="tb ttag"><u></u></i><i id="tind"></i></div>'
         f'<div id="gwin"><div id="posts">{posts}</div><div id="grid">{"".join(thumbs)}</div></div>'
         '<i id="flash"></i></div></div>')
MONTHS = ["DEC", "NOV", "OCT", "SEP", "AUG", "JUL", "JUN", "MAY", "APR", "MAR", "FEB", "JAN"]
scene("s2", phone + '<div id="cur2"><i></i></div>'
      '<div id="mon"><small>2026</small><b id="monb">DEC</b></div>'
      + "".join(f'<div class="shot" id="sh{k}"><i class="tpl"></i><b class="vw">{v}</b></div>' for k, v in enumerate(TOP5.values())) +
      '<b id="pile5">5</b>', S2, S4)
to("#ph", {"opacity": 0, "y": 160, "rotation": -4}, {"opacity": 1, "y": 0, "rotation": 0}, S2 + 0.02, 0.42, "back.out(1.3)")
to("#mon", {"opacity": 0, "rotationX": -90, "y": 30}, {"opacity": 1, "rotationX": 0, "y": 0}, S2 + 0.3, 0.35, "back.out(1.8)")
t_tap = W("reels") - 0.08
to("#cur2", {"opacity": 0, "x": 240, "y": 260}, {"opacity": 1, "x": 0, "y": 0}, t_tap - 0.45, 0.4, "power3.out")
to("#cur2 i", {"opacity": 0.8, "scale": 0.3}, {"opacity": 0, "scale": 2.2}, t_tap, 0.4, "power2.out")
to("#cur2", {"scale": 1}, {"scale": 0.85}, t_tap - 0.04, 0.08, "power2.in", pre=False)
to("#cur2", {"scale": 0.85}, {"scale": 1}, t_tap + 0.04, 0.15, "power2.out", pre=False)
to("#cur2", {"opacity": 1}, {"opacity": 0}, t_tap + 0.45, 0.2, "power2.out", pre=False)
sfx("click", t_tap, 2); sfx("es_toggle", t_tap, -10)
to("#tind", {"x": 0}, {"x": 148}, t_tap + 0.02, 0.25, "power3.out")
st("#treel", {"backgroundColor": PINK}, t_tap)
punch("#treel", t_tap, 1.25)
to("#posts", {"x": 0, "opacity": 1}, {"x": -460, "opacity": 0}, t_tap + 0.05, 0.3, "power3.inOut")
to("#grid", {"x": 460}, {"x": 0}, t_tap + 0.05, 0.3, "power3.inOut")
t_sc0, t_sc1 = W("scroll") - 0.05, W("january") + 0.12
to("#grid", {"y": 0}, {"y": -SCROLL}, t_sc0, t_sc1 - t_sc0, "power2.inOut")
to("#grid", {"filter": "blur(0px)"}, {"filter": "blur(4px)"}, t_sc0 + 0.15, 0.25, "power1.in")
to("#grid", {"filter": "blur(4px)"}, {"filter": "blur(0px)"}, t_sc1 - 0.35, 0.3, "power1.out", pre=False)
sfx("es_whoosh_tech", t_sc0, -10)
for k, m in enumerate(MONTHS[1:], start=1):              # the month card flips back a month at a time
    tk = t_sc0 + 0.1 + (t_sc1 - t_sc0 - 0.15) * (k / (len(MONTHS) - 1)) ** 0.8
    st("#monb", {"textContent": m}, tk)
    to("#monb", {"rotationX": -80}, {"rotationX": 0}, tk, 0.12, "power2.out", pre=False)
    if k % 2 == 0:
        sfx("click", tk, -12)
st("#monb", {"color": PINK}, t_sc1 - 0.05)
punch("#mon", t_sc1 - 0.05, 1.18); sparkle(t_sc1, 835, 960, n=7, r=130)
sfx("es_glasspop", t_sc1 - 0.05, -8)
to("#mon", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -120}, S3 - 0.1, 0.25, "power2.in", pre=False)
# S3: the five most-viewed reels: ring, flash, fly onto the pile
t_ss0, t_ss1 = W("screenshot") + 0.02, W("reels", 1) + 0.25
PILE = [(760, 1080, -8), (772, 1094, 5), (756, 1110, -3), (770, 1124, 7), (762, 1140, -1)]
for k, (rc, v) in enumerate(TOP5.items()):
    r, c = rc
    tk = t_ss0 + (t_ss1 - t_ss0) * k / 4
    sx, sy = GX0 + c * (TW + GAP), GY0 + r * (TH + GAP) - SCROLL
    st(f"#tp{k}", {"outline": f"6px solid {PINK}"}, tk - 0.06)
    punch(f"#tp{k}", tk - 0.06, 1.08)
    to("#flash", {"opacity": 0.95}, {"opacity": 0}, tk, 0.2, "power2.out", pre=False)
    sfx("shutter", tk, -4)
    px, py, pr_ = PILE[k]
    st(f"#sh{k}", {"left": sx, "top": sy}, tk)
    to(f"#sh{k}", {"opacity": 0, "x": 0, "y": 0, "rotation": 0, "scale": 1},
       {"opacity": 1, "x": px - sx, "y": py - sy, "rotation": pr_, "scale": 1.05}, tk + 0.05, 0.38, "power3.out")
    sfx("es_swish", tk + 0.06, -16)
to("#ph", {"x": 0}, {"x": -40}, t_ss0, t_ss1 - t_ss0 + 0.4, "power2.inOut", pre=False)
tmv = W("most-viewed")
for k in range(5):
    st(f"#tp{k} .vw", {"backgroundColor": LIME, "color": INK}, tmv + 0.05 * k)
pop("#pile5", t_ss1 + 0.15, 0.3, 0.2); sfx("es_glasspop", t_ss1 + 0.15, -8)
sparkle(t_ss1 + 0.2, 850, 1180, n=7, r=150)

# ================================================================== S4 step 3: paste into an AI chat with the prompt
mini = "".join(f'<i class="mt" id="mt{k}" style="background:linear-gradient(165deg,{HUES[(k * 3) % 8]},#fff 140%)"></i>' for k in range(5))
lines = "".join(f'<i class="pln" id="pl{k}" style="top:{24 + k * 30}px;width:{w}px"></i>' for k, w in enumerate((520, 470, 540, 300)))
scene("s4", '<div class="card" id="chat"><div id="chh"><i class="spk4"></i><b>AI CHAT</b>'
      '<span class="mdl" id="m0">CHATGPT</span><span class="mdl" id="m1">CLAUDE</span></div>'
      '<div id="chb"><div class="ab" id="ab0"><i style="width:340px"></i><i style="width:250px"></i></div>'
      '<div id="ub"><div id="ubm"></div><i style="width:300px"></i><i style="width:220px"></i></div>'
      '<div class="ab" id="ab1"><i class="dot"></i><i class="dot"></i><i class="dot"></i></div></div>'
      '<div id="hint4"><i class="spk4 big"></i><b>DROP YOUR TOP 5</b><small>+ paste the prompt</small></div>'
      f'<div id="inp"><div id="att">{mini}</div><div id="ptx">{lines}<i id="crt4"></i></div>'
      '<b class="pill lime" id="myp">MY PROMPT</b><i id="snd"><u></u></i></div></div>'
      '<div id="cur4"><i></i></div>'
      + "".join(f'<div class="shot sm" id="ps{k}" style="left:{PILE[k][0]}px;top:{PILE[k][1]}px;transform:rotate({PILE[k][2]}deg)"><i class="tpl"></i></div>' for k in range(5)),
      S4, S5)
to("#chat", {"opacity": 0, "y": 80, "scale": 0.94}, {"opacity": 1, "y": 0, "scale": 1}, S4 + 0.02, 0.36, "back.out(1.4)")
to("#hint4 .spk4", {"rotation": 0, "scale": 1}, {"rotation": 90, "scale": 1.12}, S4 + 0.3, 0.8, "sine.inOut", rep=3, pre=False)
enter("#ab0", S4 + 0.25, 20, 0.28)
t_pa = W("paste") + 0.05
for k in range(5):                                       # the pile drops into the chat as attachments
    to(f"#ps{k}", {"opacity": 1, "x": 0, "y": 0, "scale": 1}, {"opacity": 0, "x": 150 - PILE[k][0] + k * 86, "y": 1180 - PILE[k][1], "scale": 0.45},
       t_pa + 0.06 * k, 0.35, "power3.in")
    pop(f"#mt{k}", t_pa + 0.3 + 0.06 * k, 0.22, 0.4)
    sfx("click", t_pa + 0.3 + 0.06 * k, -6)
sfx("es_swish", t_pa, -10)
for k in (0, 1):
    tm = W(("chatgpt", "claude")[k]) - 0.04
    st(f"#m{k}", {"backgroundColor": INK, "color": LIME, "borderColor": INK}, tm)
    punch(f"#m{k}", tm, 1.15)
    if k == 0:
        st("#m0", {"backgroundColor": "#fff", "color": GREY, "borderColor": LINE}, W("claude") - 0.04)
    sfx("click", tm, -6)
t_ty0, t_ty1 = W("with") - 0.1, W("prompt") + 0.25
for k in range(4):
    a = t_ty0 + (t_ty1 - t_ty0) * k / 4
    to(f"#pl{k}", {"scaleX": 0}, {"scaleX": 1}, a, (t_ty1 - t_ty0) / 4, "none")
    sfx("typing", a, -12)
to("#crt4", {"opacity": 1}, {"opacity": 0}, t_ty0, 0.12, "none", rep=int((t_ty1 - t_ty0) / 0.12) | 1, pre=True)
to("#myp", {"opacity": 0, "scale": 1.6, "rotation": -10}, {"opacity": 1, "scale": 1, "rotation": -4}, W("prompt") - 0.05, 0.2, "power4.in")
sfx("es_rstamp", W("prompt") + 0.1, -8); sparkle(W("prompt") + 0.1, 760, 1250, n=6, r=110)
t_send = t_ty1 + 0.15
to("#cur4", {"opacity": 0, "x": 160, "y": 200}, {"opacity": 1, "x": 0, "y": 0}, t_send - 0.4, 0.35, "power3.out")
to("#cur4 i", {"opacity": 0.8, "scale": 0.3}, {"opacity": 0, "scale": 2.2}, t_send, 0.4, "power2.out")
punch("#snd", t_send, 1.3); sfx("click", t_send, 0); sfx("es_whoosh_tech", t_send + 0.05, -12)
to("#ub", {"opacity": 0, "y": 160, "scale": 0.8}, {"opacity": 1, "y": 0, "scale": 1}, t_send + 0.05, 0.35, "back.out(1.6)")
for k in range(4):
    to(f"#pl{k}", {"opacity": 1}, {"opacity": 0}, t_send + 0.05, 0.15, "power2.out", pre=False)
for k in range(5):
    to(f"#mt{k}", {"opacity": 1}, {"opacity": 0}, t_send + 0.05, 0.15, "power2.out", pre=False)
hide("#myp", t_send + 0.05)
to("#hint4", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -30}, t_send, 0.2, "power2.in", pre=False)
enter("#ab1", t_send + 0.4, 16, 0.25)
for k in range(3):
    to(f"#ab1 .dot:nth-child({k + 1})", {"y": 0}, {"y": -10}, t_send + 0.5 + 0.1 * k, 0.2, "sine.inOut", pre=False, rep=int((S5 - t_send - 0.6) / 0.2))

# ================================================================== S5 results: three 3D Wrapped cards (group "cards")
t_hook, t_topic, t_flop = W("hook"), W("topic"), W("flop")
t_c = [W("best") - 0.06, W("best", 1) - 0.06, W("biggest") - 0.06]
scene("s5", '<i id="bst5"></i>', S5, S6)
for k, t in enumerate(t_c):
    sfx("es_swish", t, -8); sfx("click", t + 0.2, -4)
    sparkle(t + 0.25, (250, 540, 830)[k], 900, n=6, r=120)
sfx("es_boom", t_flop + 0.25, -4); shake(t_flop + 0.25, 7)
to("#bst5", {"opacity": 0, "scale": 0.3, "rotation": 0}, {"opacity": 1, "scale": 1, "rotation": 20}, t_flop + 0.22, 0.2, "back.out(3)")
to("#bst5", {"opacity": 1}, {"opacity": 0}, t_flop + 0.6, 0.25, "power2.out", pre=False)

# ================================================================== S6 the twist: the question, then the sting
scene("s6", char_svg("c6", "#E8B48C", "#5A3A2A", "#B9E3FF", "short", "phone", w=280, x=330, y=1000, z=5)
      + '<div id="qb6"><i class="dot"></i><i class="dot"></i><i class="dot"></i><b id="qm6">?</b></div>'
      '<div id="stop6"><b>STOP</b></div>'
      '<svg id="bee" viewBox="0 0 120 90"><ellipse class="wg" id="wg1" cx="52" cy="22" rx="20" ry="26" fill="rgba(220,240,255,.9)" stroke="#101111" stroke-width="4"/>'
      '<ellipse class="wg" id="wg2" cx="74" cy="24" rx="17" ry="22" fill="rgba(220,240,255,.9)" stroke="#101111" stroke-width="4"/>'
      '<ellipse cx="60" cy="54" rx="40" ry="28" fill="#FFD24A" stroke="#101111" stroke-width="5"/>'
      '<path d="M48 28 Q40 54 48 80 M66 27 Q58 54 66 81" stroke="#101111" stroke-width="10" fill="none"/>'
      '<circle cx="92" cy="48" r="5" fill="#101111"/><path d="M20 54 L4 58 L20 62 Z" fill="#101111"/></svg>'
      '<i id="ouch6"></i>', S6, S7)
pop("#c6", S6 + 0.1, 0.32, 0.6)
life("c6", S6 + 0.3, S7, 21)
t_ask, t_q = W("ask") - 0.05, W("posting") + 0.1
to("#qb6", {"opacity": 0, "scale": 0.4, "y": 40}, {"opacity": 1, "scale": 1, "y": 0}, t_ask, 0.3, "back.out(2)")
sfx("es_glasspop", t_ask, -14)
for k in range(3):
    to(f"#qb6 .dot:nth-child({k + 1})", {"y": 0}, {"y": -10}, t_ask + 0.2 + 0.1 * k, 0.2, "sine.inOut", pre=False, rep=int((t_q - t_ask - 0.3) / 0.2))
    st(f"#qb6 .dot:nth-child({k + 1})", {"opacity": 0}, t_q)
to("#qm6", {"opacity": 0, "scale": 0.3}, {"opacity": 1, "scale": 1}, t_q, 0.3, "back.out(3)")
sfx("click", t_q, -4)
t_stp = W("stop") - 0.05
to("#stop6", {"opacity": 0, "scale": 1.8, "rotation": -20}, {"opacity": 1, "scale": 1, "rotation": -8}, t_stp, 0.2, "power4.in")
sfx("es_rstamp", t_stp + 0.12, -4); shake(t_stp + 0.12, 4)
to("#stop6", {"x": -8}, {"x": 8}, t_stp + 0.25, 0.05, "sine.inOut", pre=False, rep=7)
face("c6", "sad", t_stp + 0.15)
t_bee, t_st = W("that") - 0.25, W("stings") + 0.05
BEEPATH = [(1180, 560), (900, 700), (980, 860), (760, 900), (850, 1040), (640, 1180)]
for k in range(len(BEEPATH) - 1):
    (x0, y0), (x1, y1) = BEEPATH[k], BEEPATH[k + 1]
    tk = t_bee + (t_st - t_bee) * k / (len(BEEPATH) - 1)
    to("#bee", {"x": x0, "y": y0, "rotation": -8 if k % 2 else 8}, {"x": x1, "y": y1, "rotation": 8 if k % 2 else -8}, tk,
       (t_st - t_bee) / (len(BEEPATH) - 1), "sine.inOut", pre=(k == 0))
to("#wg1, #wg2", {"scaleY": 1}, {"scaleY": 0.3}, t_bee, 0.04, "none", pre=False, rep=int((S7 - t_bee) / 0.04))
sfx("buzz", t_bee, -10)
to("#bee", {"x": 640, "y": 1180, "rotation": 0}, {"x": 1200, "y": 300, "rotation": -30}, t_st + 0.15, 0.6, "power2.in", pre=False)
face("c6", "shock", t_st)
to("#ouch6", {"opacity": 0.9, "scale": 0.3}, {"opacity": 0, "scale": 1.8}, t_st, 0.45, "power2.out")
jump("#c6", t_st + 0.02, 46); st("#c6_sw", {"opacity": 1}, t_st)
arm("c6", "L", 0, 150, t_st, 0.18)
to("#c6", {"rotation": -4}, {"rotation": 4}, t_st + 0.05, 0.06, "sine.inOut", pre=False, rep=7)
sfx("es_boom", t_st, -8); shake(t_st + 0.02, 8)

# ================================================================== S7 end card: COMMENT WRAPPED -> the DM arrives
# WRAPPED keycaps and the comment bubble are 3D (group "keys").
scene("s7", '<div id="cmt7">COMMENT</div><i id="glw7"></i>'
      '<div class="card" id="dm7"><small>DM · NOW</small><p>Here\'s your Wrapped prompt</p>'
      '<div class="cl" id="cl0"><i></i>The prompt, ready to paste</div><div class="cl" id="cl1"><i></i>Your 6-slide 2026 Wrapped</div>'
      '<div class="pill ink" id="pdf7">2026 WRAPPED · PROMPT</div></div>'
      '<div id="cal7"><small>TOMORROW</small><b>DAY 3</b></div>'
      '<div id="nx7">Your January in one prompt</div>', S7, DUR + 1)
enter("#cmt7", S7, 20, 0.25)
t_wd = W("wrapped", 1) - 0.12
for i in range(7):
    sfx("click", t_wd + 0.06 * i, -6)
sfx("es_glasspop", t_wd + 0.45, -4); sparkle(t_wd + 0.5, 540, 700, n=10, r=360)
t_dm = W("send") - 0.2
to("#dm7", {"opacity": 0, "y": 120, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1}, t_dm, 0.4, "back.out(1.6)")
sfx("es_notif", t_dm + 0.05, -8)
t_pr = W("prompt", 1)
for k in range(2):
    to(f"#cl{k}", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0}, t_pr + 0.1 + 0.18 * k, 0.25, "power3.out")
    pop(f"#cl{k} i", t_pr + 0.2 + 0.18 * k, 0.22, 0.2)
    sfx("click", t_pr + 0.2 + 0.18 * k, -8)
pop("#pdf7", t_pr + 0.55, 0.3)
to("#cal7", {"opacity": 0, "rotationX": -90, "y": 40}, {"opacity": 1, "rotationX": 0, "y": 0}, t_pr + 0.7, 0.4, "back.out(1.6)")
sfx("es_toggle", t_pr + 0.75, -10)
enter("#nx7", t_pr + 0.95, 16, 0.3)

# ================================================================== MOTION LAYER helpers (from Day 1)
def bob(sel, t0, t1, amp=8, per=1.2, prop="y"):
    """Idle float between t0 and t1 (yoyo)."""
    n = int((t1 - t0) / (per / 2))
    if n >= 2:
        to(sel, {prop: 0}, {prop: -amp}, t0, per / 2, "sine.inOut", pre=False, rep=n - 1)


HEART = [0]


def hearts(t, x, y, n=6, spread=160, rise=420, end=None):
    """Hearts float up; all gone by `end` (the scene's cut) so none drift into the next scene."""
    life = 1.0 if end is None else min(1.0, end - t - 0.05 - 0.09 * (n - 1))
    if life < 0.45:
        return
    rd = random.Random(1000 + HEART[0])
    for k in range(n):
        i = HEART[0] + k
        sz = rd.randint(34, 58)
        H.append(f'<i class="hrt" id="ht{i}" style="left:{x - sz // 2 + rd.randint(-spread, spread)}px;top:{y}px;width:{sz}px;height:{sz}px"></i>')
        tk = t + k * 0.09
        to(f"#ht{i}", {"opacity": 0, "y": 0, "scale": 0.3, "rotation": rd.randint(-20, 20)},
           {"opacity": 1, "y": -rise * 0.35, "scale": 1, "rotation": rd.randint(-20, 20)}, tk, life * 0.3, "back.out(2)")
        to(f"#ht{i}", {"opacity": 1, "y": -rise * 0.35}, {"opacity": 0, "y": -rise}, tk + life * 0.3, life * 0.7, "power1.in", pre=False)
    HEART[0] += n


def ring(id_, x, y, size, t, col=PINK, d=0.6):
    H.append(f'<i class="rng" id="{id_}" style="left:{x - size // 2}px;top:{y - size // 2}px;width:{size}px;height:{size}px;border-color:{col}"></i>')
    to(f"#{id_}", {"opacity": 0.9, "scale": 0.25}, {"opacity": 0, "scale": 1.5}, t, d, "power2.out", pre=False)


def chev(id_, x, y, rot, t0, t1, axis="y", amp=16, col=PINK):
    H.append(f'<i class="chv" id="{id_}" style="left:{x}px;top:{y}px"><b style="transform:rotate({rot}deg);border-color:{col}"></b></i>')
    to(f"#{id_}", {"opacity": 0, "scale": 0.4}, {"opacity": 1, "scale": 1}, t0, 0.2, "back.out(2)")
    n = int((t1 - t0 - 0.2) / 0.22)
    if n >= 2:
        to(f"#{id_}", {axis: 0}, {axis: amp}, t0 + 0.2, 0.22, "sine.inOut", pre=False, rep=n - 1)
    to(f"#{id_}", {"opacity": 1}, {"opacity": 0}, max(t1 - 0.15, t0 + 0.4), 0.15, "power2.in", pre=False)



SCN = [("s1", 0, S2), ("s2", S2, S4), ("s4", S4, S5), ("s5", S5, S6), ("s6", S6, S7), ("s7", S7, DUR)]
for sid, a, b in SCN:                                    # slow camera push inside every scene
    t0 = a + (0.36 if a else 0)
    to(f"#{sid}", {"scale": 1}, {"scale": 1.045}, t0, max(0.5, b - t0), "sine.inOut", pre=(a == 0))
# wipes: a lime panel and a pink stripe sweep across into the results and into the end card
H.append('<i class="wp" id="wpA"></i><i class="wp pk" id="wpB"></i><i class="wp" id="wpC"></i><i class="wp pk" id="wpD"></i>')
to("#wpC", {"x": 0}, {"x": 3000}, S5 - 0.22, 0.44, "power2.inOut")
to("#wpD", {"x": 0}, {"x": 3000}, S5 - 0.16, 0.44, "power2.inOut")
to("#wpA", {"x": 0}, {"x": 3000}, S7 - 0.22, 0.44, "power2.inOut")
to("#wpB", {"x": 0}, {"x": 3000}, S7 - 0.16, 0.44, "power2.inOut")
sfx("es_swish", S5 - 0.2, -12)

# S1 extras: a rotating sunburst, shock rings, chevrons at the new gift
to("#rays1", {"opacity": 0, "scale": 0.5, "rotation": 0}, {"opacity": 0.55, "scale": 1, "rotation": 25}, 0.02, 0.5, "power3.out")
to("#rays1", {"rotation": 25}, {"rotation": 70}, 0.52, S2 - 0.6, "none", pre=False)
ring("rg1a", 540, 700, 700, 0.04); ring("rg1b", 540, 700, 760, t_own + 0.1, LIME)
ring("rg1c", 540, 700, 420, t_build + 0.2)
chev("cv1a", 165, 700, -45, t_own + 0.3, S2, "x", 16)
chev("cv1b", 875, 700, 135, t_own + 0.3, S2, "x", -16)
# S2/S3 extras: bobbing month card, rings on the shots, a chevron at the pile
bob("#mon", S2 + 0.7, t_sc0, 6, 0.8)
ring("rg2a", 835, 960, 260, t_sc1, LIME)
for k in range(5):
    tk = t_ss0 + (t_ss1 - t_ss0) * k / 4
    r, c = list(TOP5)[k]
    ring(f"rg3{k}", GX0 + c * (TW + GAP) + TW // 2, GY0 + r * (TH + GAP) - SCROLL + TH // 2, 220, tk - 0.05)
bob("#pile5", t_ss1 + 0.5, S4, 6, 0.6)
chev("cv3a", 840, 1400, -135, t_ss1 + 0.3, S4, "y", -14)
# S4 extras: the chat header sparkle spins, the send button breathes
to(".spk4", {"rotation": 0}, {"rotation": 360}, S4, S5 - S4, "none")
to("#snd", {"scale": 1}, {"scale": 1.1}, S4 + 0.5, 0.35, "sine.inOut", pre=False, rep=int((t_send - S4 - 0.6) / 0.35))
ring("rg4a", 860, 1370, 200, t_send, PINK)
# S5 extras: rings under each card, hearts on the best two, a chevron down at the flop
for k, t in enumerate(t_c):
    ring(f"rg5{k}", (250, 540, 830)[k], 1060, 380, t + 0.2, LIME if k < 2 else PINK)
hearts(t_hook + 0.2, 250, 900, n=4, spread=60, rise=300, end=S6)
hearts(t_topic + 0.2, 540, 900, n=4, spread=60, rise=300, end=S6)
chev("cv5a", 810, 1330, 45, t_flop + 0.4, S6, "y", 14)
# S6 extras
bob("#qb6", t_q + 0.3, t_st, 6, 0.6)
ring("rg6a", 640, 1180, 240, t_st)
# S7 extras: chevrons at WRAPPED, a pulsing glow ring, hearts
to("#glw7", {"opacity": 0.7, "scale": 1}, {"opacity": 0, "scale": 1.12}, t_wd + 0.6, 0.7, "power2.out", pre=False, rep=int((DUR - t_wd - 0.8) / 0.7))
hearts(t_pr + 0.3, 110, 1250, n=4, spread=30, rise=420, end=DUR - 0.45)
hearts(t_pr + 0.35, 960, 1250, n=4, spread=30, rise=420, end=DUR - 0.45)

# loop: the last beat turns back into the opening frame (the 3D gift returns to its frame-0 pose)
# same as frame 0: first word lit pink, no full stop after WRAPPED
H.append('<div class="hl hk" id="hlloop">' + " ".join(f'<span{" style=\"color:" + PINK + "\"" if w == "SPOTIFY" else ""}>{w}</span>' for w in ("SPOTIFY", "GIVES", "YOU", "A", "WRAPPED")) + '</div>')
tlp = DUR - 0.42
H.append('<i class="wp" id="wpE"></i><i class="wp pk" id="wpF"></i>')
to("#wpE", {"x": 0}, {"x": 3000}, tlp - 0.2, 0.44, "power2.inOut")
to("#wpF", {"x": 0}, {"x": 3000}, tlp - 0.14, 0.44, "power2.inOut")
hide("#s7", tlp); show("#hlloop", tlp)
sfx("es_swish", tlp - 0.2, -14)

# ================================================================== the step tracker (1-3), top right
segs = "".join(f'<i class="seg" id="sg{k}"><u id="sgf{k}"></u></i>' for k in range(3))
H.append(f'<div id="prog"><small>STEP</small><b id="pgn">1</b>{segs}</div>')
to("#prog", {"opacity": 0, "y": -20}, {"opacity": 1, "y": 0}, S2, 0.3, "power3.out")
for k, t in enumerate(STEPS):
    st("#pgn", {"textContent": str(k + 1)}, t)
    to(f"#sgf{k}", {"scaleX": 0}, {"scaleX": 1}, t + 0.05, 0.35, "power3.out")
    if k:
        st(f"#sgf{k - 1}", {"backgroundColor": INK}, t)
    punch("#pgn", t, 1.3)
to("#prog", {"opacity": 1}, {"opacity": 0}, S5 - 0.1, 0.2, "power2.out", pre=False)

H.append('<div id="tag"><i></i>RESET · DAY 02/20</div>')

# ================================================================== the one text: spoken words as the headline


def disp(tok):
    w = tok.strip(",.!?:")
    return w.upper().replace("CHATGPT", "ChatGPT").upper(), ("key" if norm(tok) in KEY else "")


caps, CAPT = [], []
cw = [(SCRIPT[i], WORDS[i]["s"], WORDS[i]["e"]) for i in range(len(WORDS)) if WORDS[i]["s"] < S7 - 0.05]
chunks, cur = [], []
for i in range(len(cw)):
    if i in BREAK and cur:
        chunks.append(cur); cur = []
    cur.append(i)
if cur:
    chunks.append(cur)
for n, ch in enumerate(chunks):
    cid = f"hl{n}"
    hook = cw[ch[0]][1] < S2 - 0.05
    words = [disp(cw[i][0]) for i in ch]
    caps.append(f'<div class="hl{" hk" if hook else ""}" id="{cid}"{' style="opacity:1"' if n == 0 else ''}>' +
                " ".join(f'<span id="{cid}w{a}" class="{k}">{t}</span>' for a, (t, k) in enumerate(words)) + "</div>")
    t0 = cw[ch[0]][1] - 0.04
    t1 = cw[ch[-1] + 1][1] - 0.04 if ch[-1] + 1 < len(cw) else min(S7 - 0.06, cw[ch[-1]][2] + 0.3)
    CAPT.append([cid, t0, t1])
    for a, i in enumerate(ch):
        we = cw[i + 1][1] if i + 1 < len(cw) else cw[i][2] + 0.25
        if n == 0:     # frame one: the whole phrase is already there, the spoken word lights up
            punch(f"#{cid}w{a}", cw[i][1] - 0.02, 1.06)
        else:
            to(f"#{cid}w{a}", {"opacity": 0, "y": 26, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1}, cw[i][1] - 0.03, 0.16, "back.out(2)")
        st(f"#{cid}w{a}", {"color": PINK}, cw[i][1]); st(f"#{cid}w{a}", {"color": INK}, we)
        if words[a][1] == "key":
            to(f"#{cid}w{a}", {"backgroundSize": "0% 38%"}, {"backgroundSize": "100% 38%"}, cw[i][1] + 0.05, 0.25, "power2.out")
for k, (cid, t0, t1) in enumerate(CAPT):
    if k + 1 < len(CAPT):
        t1 = min(t1, CAPT[k + 1][1] - 0.01)
    show(f"#{cid}", t0); hide(f"#{cid}", min(t1, S7 - 0.06))

# ================================================================== living background
for k, (dx, dy, s) in enumerate(((90, 70, 1.15), (-80, 90, 0.9), (70, -80, 1.1), (-90, -60, 0.95))):
    to(f"#gw{k}", {"x": 0, "y": 0, "scale": 1}, {"x": dx, "y": dy, "scale": s}, 0, DUR / 2, "sine.inOut")
    to(f"#gw{k}", {"x": dx, "y": dy, "scale": s}, {"x": 0, "y": 0, "scale": 1}, DUR / 2, DUR / 2, "sine.inOut", pre=False)
to("#dots", {"y": 0}, {"y": -36 * round(DUR / 3)}, 0, DUR, "none")
for t in STEPS + [S5, S6, S7]:                           # glows breathe on every new beat
    to("#glowall", {"opacity": 1.0}, {"opacity": 0.7}, t - 0.05, 0.12, "power2.out", pre=False)
    to("#glowall", {"opacity": 0.7}, {"opacity": 1.0}, t + 0.07, 0.5, "power2.out", pre=False)
for k in range(int(DUR * 12)):                           # paper grain boils at 12 fps
    st("#grain", {"backgroundPosition": f"{random.Random(k).randint(0, 400)}px {random.Random(k + 99).randint(0, 400)}px"}, k / 12)

CSS = f"""
@font-face {{ font-family: Bebas; src: url("assets/fonts/BebasNeue.otf"); }}
@font-face {{ font-family: Poppins; font-weight: 400; src: url("assets/fonts/Poppins-Regular.ttf"); }}
@font-face {{ font-family: Poppins; font-weight: 600; src: url("assets/fonts/Poppins-SemiBold.ttf"); }}
@font-face {{ font-family: Poppins; font-weight: 700; src: url("assets/fonts/Poppins-Bold.ttf"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {BG}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {BG}; color: {INK}; font-family: Poppins; }}
#glowall {{ position: absolute; inset: 0; overflow: hidden; }}
.glo {{ position: absolute; width: 900px; height: 900px; border-radius: 50%; }}
#dots {{ position: absolute; left: 0; top: 0; width: 1080px; height: 3200px;
  background-image: radial-gradient(rgba(16,17,17,.10) 2.2px, transparent 2.8px); background-size: 36px 36px; }}
#cam {{ position: absolute; inset: 0; }}
.sc {{ position: absolute; inset: 0; opacity: 0; }}
#s1 {{ opacity: 1; }}
#tag {{ position: absolute; left: 120px; top: 220px; font: 600 26px Poppins; letter-spacing: 4px; color: rgba(16,17,17,.8); z-index: 20; display: flex; align-items: center; gap: 14px; }}
#tag i {{ width: 12px; height: 12px; border-radius: 50%; background: {PINK}; }}
#prog {{ position: absolute; right: 170px; top: 212px; display: flex; align-items: center; gap: 8px; z-index: 20; opacity: 0; }}
#prog small {{ font: 600 22px Poppins; letter-spacing: 4px; color: {GREY}; }}
#prog b {{ font: 46px Bebas; line-height: 1; color: {PINK}; width: 30px; text-align: center; margin-right: 6px; display: inline-block; }}
.seg {{ position: relative; width: 40px; height: 10px; border-radius: 5px; background: rgba(16,17,17,.12); overflow: hidden; }}
.seg u {{ position: absolute; inset: 0; background: {PINK}; transform-origin: 0 50%; transform: scaleX(0); }}
.hl {{ position: absolute; left: 120px; right: 120px; top: 340px; text-align: center; font: 132px Bebas; line-height: .98;
  color: {INK}; opacity: 0; z-index: 15; }}
.hl.hk {{ top: 1130px; font-size: 124px; }}
.hl span {{ display: inline-block; padding: 0 6px; background: linear-gradient({LIME}, {LIME}) no-repeat 0 82% / 0% 38%; }}
#hlloop {{ opacity: 0; }}
.card {{ position: absolute; background: #fff; border-radius: 34px; box-shadow: 0 24px 60px rgba(120,60,80,.12), 0 2px 0 rgba(16,17,17,.04); border: 2px solid {LINE}; opacity: 0; }}
.card small {{ font: 600 24px Poppins; letter-spacing: 5px; color: {GREY}; }}
.pill {{ position: absolute; font: 700 36px Poppins; border-radius: 40px; padding: 12px 30px; letter-spacing: 1px; opacity: 0; white-space: nowrap; z-index: 6; }}
.pill.lime {{ background: {LIME}; color: {INK}; }} .pill.pink {{ background: {PINK}; color: #fff; }} .pill.ink {{ background: {INK}; color: {LIME}; }}
.spk {{ position: absolute; opacity: 0; clip-path: polygon(50% 0, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0 50%, 38% 38%); z-index: 25; }}
.ov {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; pointer-events: none; z-index: 4; }}
.chr {{ position: absolute; display: block; }}
.chr svg {{ display: block; overflow: visible; }}
.fl {{ position: absolute; display: block; }}
.wp {{ position: absolute; left: -1600px; top: -300px; width: 1300px; height: 2600px; background: {LIME}; transform: skewX(-14deg); z-index: 28; display: block; }}
.wp.pk {{ width: 220px; left: -520px; background: {PINK}; }}
.hrt {{ position: absolute; opacity: 0; z-index: 24; display: block;
  background: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 22'><path d='M12 21s-9-5.6-9-12A5 5 0 0 1 12 5a5 5 0 0 1 9 4c0 6.4-9 12-9 12z' fill='%23FD0B68'/></svg>") center/contain no-repeat; }}
.rng {{ position: absolute; border: 6px solid {PINK}; border-radius: 50%; opacity: 0; z-index: 3; display: block; }}
.chv {{ position: absolute; width: 40px; height: 40px; opacity: 0; z-index: 7; display: block; }}
.chv b {{ position: absolute; inset: 6px; border: solid {PINK}; border-width: 0 9px 9px 0; display: block; }}
#rays1 {{ position: absolute; left: -160px; top: 0; width: 1400px; height: 1400px; border-radius: 50%; opacity: 0;
  background: repeating-conic-gradient(rgba(204,251,121,.85) 0deg 7deg, rgba(204,251,121,0) 7deg 22deg);
  -webkit-mask-image: radial-gradient(circle, #000 0%, #000 28%, transparent 62%); mask-image: radial-gradient(circle, #000 0%, #000 28%, transparent 62%); }}
.dot {{ display: inline-block; width: 16px; height: 16px; border-radius: 50%; background: {GREY}; margin: 0 4px; }}
/* S2/S3 phone */
#ph {{ position: absolute; left: {PX}px; top: {PY}px; width: {PW}px; height: {PH}px; border: 12px solid {INK}; border-radius: 60px; background: {INK}; opacity: 0;
  box-shadow: 0 30px 70px rgba(80,30,60,.22); z-index: 3; }}
#scr {{ position: absolute; inset: 0; border-radius: 48px; background: #fff; overflow: hidden; }}
#notch {{ position: absolute; left: 168px; top: 14px; width: 110px; height: 30px; border-radius: 15px; background: {INK}; display: block; z-index: 5; }}
#pfh {{ position: absolute; left: 24px; right: 20px; top: 62px; height: 130px; }}
#pav {{ position: absolute; left: 0; top: 0; width: 92px; height: 92px; border-radius: 50%; background: {GRAD}; display: block; }}
#pav:after {{ content: ""; position: absolute; inset: 7px; border-radius: 50%; background: #F3E9E9; border: 4px solid #fff; }}
#pst {{ position: absolute; left: 112px; right: 0; top: 14px; display: flex; justify-content: space-between; }}
#pst p {{ text-align: center; }}
#pst b {{ display: block; font: 700 26px Poppins; color: {INK}; }}
#pst small {{ font: 400 17px Poppins; color: {GREY}; }}
#pnm {{ position: absolute; left: 0; top: 100px; font: 700 22px Poppins; color: {INK}; }}
#tabs {{ position: absolute; left: 0; right: 0; top: 196px; height: 50px; border-top: 2px solid #EFE6E6; }}
.tb {{ position: absolute; top: 10px; width: 30px; height: 30px; display: block; border-radius: 7px; }}
.tgrid {{ left: 59px; border: 3px solid {INK}; }}
.tgrid u {{ position: absolute; background: {INK}; display: block; }}
.tgrid u:nth-child(1) {{ left: 7px; top: 0; width: 3px; height: 24px; }} .tgrid u:nth-child(2) {{ left: 15px; top: 0; width: 3px; height: 24px; }}
.tgrid u:nth-child(3) {{ left: 0; top: 7px; width: 24px; height: 3px; }} .tgrid u:nth-child(4) {{ left: 0; top: 15px; width: 24px; height: 3px; }}
.treel {{ left: 207px; border: 3px solid {INK}; background: #fff; }}
.treel u {{ position: absolute; left: 9px; top: 6px; width: 0; height: 0; border-left: 11px solid {INK}; border-top: 7px solid transparent; border-bottom: 7px solid transparent; display: block; }}
.ttag {{ left: 355px; border: 3px solid {INK}; border-radius: 7px; }}
.ttag u {{ position: absolute; left: 8px; top: 4px; width: 9px; height: 9px; border-radius: 50%; background: {INK}; display: block; }}
#tind {{ position: absolute; left: 44px; top: 46px; width: 60px; height: 4px; border-radius: 2px; background: {INK}; display: block; }}
#gwin {{ position: absolute; left: 4px; right: 4px; top: 250px; bottom: 0; overflow: hidden; }}
#posts {{ position: absolute; left: 0; top: 0; }}
.pq {{ position: absolute; width: 142px; height: 142px; display: block; opacity: .8; }}
#grid {{ position: absolute; left: 0; top: 0; width: 438px; }}
.th {{ position: absolute; width: {TW}px; height: {TH}px; overflow: hidden; }}
.tpl {{ position: absolute; left: 50%; top: 42%; margin: -18px 0 0 -12px; width: 0; height: 0; border-left: 30px solid rgba(255,255,255,.95); border-top: 18px solid transparent; border-bottom: 18px solid transparent; display: block; }}
.vw {{ position: absolute; left: 8px; bottom: 8px; font: 700 21px Poppins; color: #fff; background: rgba(20,16,40,.62); text-shadow: none; padding: 2px 8px; border-radius: 10px; display: flex; align-items: center; gap: 6px; }}
.vt {{ width: 0; height: 0; border-left: 11px solid currentColor; border-top: 7px solid transparent; border-bottom: 7px solid transparent; display: block; }}
.th.t5 {{ outline-offset: -6px; z-index: 2; }}
#flash {{ position: absolute; inset: 0; background: #fff; opacity: 0; display: block; z-index: 8; }}
#cur2, #cur4 {{ position: absolute; width: 64px; height: 64px; border-radius: 50%; background: rgba(16,17,17,.22); border: 4px solid {INK}; z-index: 8; opacity: 0; }}
#cur2 {{ left: {PX + 12 + 207 - 17}px; top: {PY + 12 + 196 - 10}px; }}
#cur2 i, #cur4 i {{ position: absolute; inset: -4px; border-radius: 50%; border: 4px solid {PINK}; opacity: 0; }}
#mon {{ position: absolute; left: 735px; top: 860px; width: 200px; height: 190px; border-radius: 26px; background: #fff; border: 3px solid {LINE}; overflow: hidden; opacity: 0;
  box-shadow: 0 14px 30px rgba(120,60,80,.14); text-align: center; transform-origin: 50% 0; perspective: 400px; }}
#mon small {{ display: block; background: {PINK}; color: #fff; font: 700 22px Poppins; letter-spacing: 4px; padding: 10px 0; }}
#mon b {{ display: block; font: 104px Bebas; color: {INK}; line-height: 1.32; transform-origin: 50% 0; }}
.shot {{ position: absolute; left: 0; top: 0; width: {TW}px; height: {TH}px; border-radius: 12px; overflow: hidden; opacity: 0; z-index: 9;
  background: linear-gradient(165deg, #FFB3D2, #fff 140%); border: 5px solid #fff; box-shadow: 0 16px 34px rgba(80,30,60,.25); }}
.shot:nth-of-type(2n) {{ background: linear-gradient(165deg, #CCFB79, #fff 140%); }}
.shot:nth-of-type(3n) {{ background: linear-gradient(165deg, #C9B6FF, #fff 140%); }}
.shot .vw {{ background: {LIME}; color: {INK}; text-shadow: none; }}
.shot.sm {{ opacity: 1; }}
#pile5 {{ position: absolute; left: 880px; top: 1040px; width: 62px; height: 62px; border-radius: 50%; background: {PINK}; color: #fff; font: 52px Bebas; line-height: 66px; text-align: center; opacity: 0; z-index: 12; }}
/* S4 chat */
#chat {{ left: 140px; top: 650px; width: 800px; height: 800px; overflow: hidden; }}
#chh {{ position: absolute; left: 0; right: 0; top: 0; height: 96px; border-bottom: 2px solid #EFE6E6; display: flex; align-items: center; gap: 14px; padding: 0 28px; }}
#chh b {{ font: 700 28px Poppins; letter-spacing: 3px; color: {INK}; margin-right: auto; }}
.spk4 {{ width: 44px; height: 44px; background: {GRAD}; clip-path: polygon(50% 0, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0 50%, 38% 38%); display: block; }}
.mdl {{ font: 700 22px Poppins; letter-spacing: 2px; color: {GREY}; border: 3px solid {LINE}; border-radius: 30px; padding: 8px 18px; background: #fff; }}
#chb {{ position: absolute; left: 28px; right: 28px; top: 120px; height: 420px; }}
.ab {{ position: relative; width: 420px; background: #F4EEEE; border-radius: 26px 26px 26px 8px; padding: 22px 24px 10px; opacity: 0; margin-bottom: 18px; }}
.ab i:not(.dot) {{ display: block; height: 16px; border-radius: 8px; background: #DCD2D2; margin-bottom: 12px; }}
#ab1 {{ width: 150px; padding: 20px 24px; }}
#hint4 {{ position: absolute; left: 0; right: 0; top: 250px; text-align: center; }}
#hint4 .big {{ width: 92px; height: 92px; margin: 0 auto 18px; opacity: .9; }}
#hint4 b {{ display: block; font: 52px Bebas; letter-spacing: 2px; color: {INK}; }}
#hint4 small {{ display: block; font: 600 26px Poppins; color: {GREY}; margin-top: 4px; }}
#ub {{ position: relative; margin-left: auto; width: 440px; background: {PINK}; border-radius: 26px 26px 8px 26px; padding: 18px 20px 8px; opacity: 0; margin-bottom: 18px; }}
#ub i {{ display: block; height: 16px; border-radius: 8px; background: rgba(255,255,255,.7); margin-bottom: 12px; }}
#ubm {{ height: 72px; margin-bottom: 14px; background: repeating-linear-gradient(90deg, #fff 0 52px, transparent 52px 62px); border-radius: 10px; opacity: .9; }}
#inp {{ position: absolute; left: 22px; right: 22px; top: 560px; height: 220px; border: 3px solid {LINE}; border-radius: 30px; background: #FBF7F7; }}
#att {{ position: absolute; left: 20px; top: 16px; display: flex; gap: 12px; }}
.mt {{ width: 72px; height: 96px; border-radius: 12px; display: block; opacity: 0; border: 3px solid #fff; box-shadow: 0 6px 14px rgba(80,30,60,.18); }}
#ptx {{ position: absolute; left: 22px; right: 120px; top: 120px; height: 90px; filter: blur(5px); }}
.pln {{ position: absolute; left: 0; height: 18px; border-radius: 9px; background: #8F8585; transform-origin: 0 50%; transform: scaleX(0); display: block; }}
#crt4 {{ position: absolute; left: 0; top: 110px; width: 4px; height: 30px; background: {PINK}; display: block; opacity: 0; }}
#myp {{ left: 430px; top: 20px; font-size: 26px; padding: 10px 22px; }}
#snd {{ position: absolute; right: 18px; bottom: 18px; width: 80px; height: 80px; border-radius: 50%; background: {PINK}; display: block; }}
#snd u {{ position: absolute; left: 30px; top: 22px; width: 0; height: 0; border-left: 28px solid #fff; border-top: 18px solid transparent; border-bottom: 18px solid transparent; display: block; }}
#cur4 {{ left: 828px; top: 1338px; }}
/* S5 */
#bst5 {{ position: absolute; left: 670px; top: 870px; width: 320px; height: 320px; background: {PINK}; opacity: 0; z-index: 1; display: block;
  clip-path: polygon(50% 0,60% 30%,92% 12%,72% 42%,100% 55%,68% 64%,80% 96%,50% 74%,22% 98%,32% 64%,0 56%,28% 42%,8% 12%,40% 30%); }}
/* S6 */
#qb6 {{ position: absolute; left: 560px; top: 820px; width: 190px; height: 120px; border-radius: 40px 40px 40px 10px; background: {INK}; display: flex; align-items: center; justify-content: center; opacity: 0; z-index: 6; }}
#qb6 .dot {{ background: #fff; }}
#qm6 {{ position: absolute; inset: 0; text-align: center; font: 112px Bebas; line-height: 128px; color: {PINK}; opacity: 0; }}
#stop6 {{ position: absolute; left: 160px; top: 760px; width: 210px; height: 210px; background: #E5243B; opacity: 0; z-index: 6; display: flex; align-items: center; justify-content: center;
  clip-path: polygon(30% 0,70% 0,100% 30%,100% 70%,70% 100%,30% 100%,0 70%,0 30%); }}
#stop6:before {{ content: ""; position: absolute; inset: 10px; background: #E5243B;
  clip-path: polygon(30% 0,70% 0,100% 30%,100% 70%,70% 100%,30% 100%,0 70%,0 30%); box-shadow: inset 0 0 0 8px #fff; }}
#stop6 b {{ position: relative; font: 92px Bebas; color: #fff; letter-spacing: 2px; padding-top: 8px; }}
#bee {{ position: absolute; left: 0; top: 0; width: 120px; height: 90px; z-index: 12; overflow: visible; }}
.wg {{ transform-box: fill-box; transform-origin: 50% 100%; }}
#ouch6 {{ position: absolute; left: 560px; top: 1100px; width: 160px; height: 160px; border-radius: 50%; border: 10px solid #E5243B; opacity: 0; display: block; z-index: 7; }}
/* S7 */
#cmt7 {{ position: absolute; left: 0; right: 0; top: 520px; text-align: center; font: 600 44px Poppins; letter-spacing: 10px; color: {INK}; opacity: 0; }}
#glw7 {{ position: absolute; left: 130px; top: 610px; width: 820px; height: 190px; border-radius: 34px; border: 8px solid {PINK}; opacity: 0; display: block; }}
#dm7 {{ left: 170px; top: 890px; width: 740px; padding: 22px 34px 24px; }}
#dm7 p {{ font: 600 34px Poppins; color: {INK}; margin: 6px 0 14px; }}
#pdf7 {{ position: relative; display: inline-block; font-size: 26px; padding: 10px 24px; }}
.cl {{ display: flex; align-items: center; gap: 14px; font: 600 28px Poppins; color: {INK}; margin: 0 0 12px; opacity: 0; }}
.cl i {{ position: relative; width: 34px; height: 34px; border-radius: 50%; background: {LIME}; display: block; opacity: 0; flex: none; }}
.cl i:after {{ content: ""; position: absolute; left: 12px; top: 6px; width: 8px; height: 16px; border: solid {INK}; border-width: 0 4px 4px 0; transform: rotate(45deg); }}
#cal7 {{ position: absolute; left: 465px; top: 1290px; width: 150px; height: 140px; border-radius: 22px; background: #fff; border: 3px solid {LINE}; overflow: hidden; opacity: 0;
  box-shadow: 0 14px 30px rgba(120,60,80,.12); text-align: center; transform-origin: 50% 0; }}
#cal7 small {{ display: block; background: {PINK}; color: #fff; font: 700 18px Poppins; letter-spacing: 3px; padding: 8px 0; }}
#cal7 b {{ display: block; font: 62px Bebas; color: {INK}; line-height: 1.3; }}
#nx7 {{ position: absolute; left: 120px; right: 120px; top: 1446px; text-align: center; font: 400 30px Poppins; color: {GREY}; opacity: 0; }}
#grain {{ position: absolute; inset: -100px; background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>");
  opacity: .05; mix-blend-mode: multiply; pointer-events: none; z-index: 30; }}
#gl3d {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 14; pointer-events: none; transform-origin: 50% 50%; }}
"""

FL, FLOAT = random.Random(21), ""
for k in range(16):
    kind = k % 4
    x, y, sz = FL.randint(10, 1030), FL.randint(150, 1800), FL.randint(16, 40)
    col = (PINK, LIME, INK, PINK)[k % 4]
    if kind == 0:
        st_ = f"border:5px solid {col};border-radius:50%;opacity:.35"
    elif kind == 1:
        st_ = f"background:{col};border-radius:50%;opacity:.45"
    elif kind == 2:
        st_ = f"background:{col};opacity:.25;clip-path:polygon(40% 0,60% 0,60% 40%,100% 40%,100% 60%,60% 60%,60% 100%,40% 100%,40% 60%,0 60%,0 40%,40% 40%)"
    else:
        st_ = f"background:{col};opacity:.4;clip-path:polygon(50% 0,62% 38%,100% 50%,62% 62%,50% 100%,38% 62%,0 50%,38% 38%)"
    FLOAT += f'<i class="fl" id="fl{k}" style="left:{x}px;top:{y}px;width:{sz}px;height:{sz}px;{st_}"></i>'
    to(f"#fl{k}", {"y": 0, "rotation": 0}, {"y": -FL.randint(220, 420), "rotation": FL.choice((-1, 1)) * FL.randint(90, 240)}, 0, DUR, "none")
    to(f"#fl{k}", {"x": 0}, {"x": FL.randint(20, 50)}, FL.uniform(0, 1), FL.uniform(1.4, 2.4), "sine.inOut", rep=12)
GLOWS = ('<div id="glowall">'
         '<i class="glo" id="gw0" style="left:-330px;top:-300px;background:radial-gradient(circle,rgba(206,251,143,.75),rgba(206,251,143,0) 68%)"></i>'
         '<i class="glo" id="gw1" style="right:-360px;top:-260px;background:radial-gradient(circle,rgba(254,112,179,.5),rgba(254,112,179,0) 68%)"></i>'
         '<i class="glo" id="gw2" style="left:-360px;bottom:-300px;background:radial-gradient(circle,rgba(254,112,179,.45),rgba(254,112,179,0) 68%)"></i>'
         '<i class="glo" id="gw3" style="right:-330px;bottom:-330px;background:radial-gradient(circle,rgba(206,251,143,.7),rgba(206,251,143,0) 68%)"></i>'
         '</div><div id="dots"></div>' + FLOAT)

# ================================================================== the 3D layer (build/three_layer.js) reads these times
T3 = {"S2": S2, "S4": S4, "S5": S5, "S6": S6, "S7": S7, "DUR": DUR, "tlp": tlp,
      "t_gives": W("gives"), "t_wr": t_wr, "t_ig": t_ig, "t_build": t_build, "t_own": t_own,
      "t_c": t_c, "t_flop": t_flop, "t_wd": t_wd, "t_pr": t_pr}
T3 = {k: ([round(x, 3) for x in v] if isinstance(v, list) else round(v, 3)) for k, v in T3.items()}
GLYPHS = (P / "plan/glyphs.json").read_text()

html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>RESET Day 2: Build your own 2026 Instagram Wrapped 9x16</title>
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
  <div id="grain"></div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
{chr(10).join(f'gsap.set("{s_}", {{svgOrigin: "{o_}"}});' for s_, o_ in INIT)}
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
print(f"index.html: {len(TL)} entries, {len(SFX)} sfx, DUR {DUR}, scenes at {[round(x, 2) for x in (S2, S3, S4, S5, S6, S7)]}, {len(CAPT)} headline chunks")
