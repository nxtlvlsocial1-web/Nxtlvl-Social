"""Creator Reset 2027, Day 1 of 20: "5 Instagram rules you missed this year" (Creedom reels PDF, reel 1).

v3 (owner feedback):
- Background: back to the Creators 100X look. Warm off-white #FDF4F4, lime and pink corner glows that drift,
  a slowly moving dot grid. Ink #101111 type, hot pink #FD0B68 accent, lime #CCFB79 highlighter and pills.
- One text system: the spoken words are the on-screen headline (word by word); no separate captions or titles.
- More visual detail so every rule reads without sound: a rule tracker (1-5), scene transitions, a tap cursor,
  connector arrows, a reach meter, an editor UI on the laptop, an AI scan, and a comment -> DM ending.
- Rules 2 and 3 rewritten (viewers choose topics / re-uploads get buried). Fonts stay Bebas Neue + Poppins (PDF);
  Monument Extended is a personal-use trial licence, so small labels use Poppins SemiBold, tracked wide.
- Scene times follow the voiceover (plan/words.json); length = voiceover + 0.9 s.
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

# "|" marks where the on-screen headline changes to its next phrase (no one-word orphans)
SCRIPT_RAW = ("Instagram quietly changed five rules | this year, and number five | is killing your reach. | "
              "One: use three to five hashtags, | not 30. | Two: viewers now | choose their topics, | so stick to one niche. | "
              "Three: pages that mostly | re-upload other people's videos | get buried. | "
              "Four: Edits now runs on Mac. | And five: realistic AI visuals | with no AI label | stop getting recommended. | "
              "Comment RESET and I'll send you the checklist.").split()
SCRIPT, BREAK = [], set()
for tok in SCRIPT_RAW:
    if tok == "|":
        BREAK.add(len(SCRIPT))
    else:
        SCRIPT.append(tok)
assert len(SCRIPT) == len(WORDS), (len(SCRIPT), len(WORDS))
DUR = round(WORDS[-1]["e"] + 1.5, 2)
KEY = {"killing", "30", "niche", "buried", "mac", "label", "recommended"}   # lime highlighter once spoken


def W(word, nth=0):
    """Start time of the nth script word equal to `word` (case-insensitive, punctuation ignored)."""
    hits = [WORDS[i]["s"] for i, w in enumerate(SCRIPT) if w.lower().strip(",.!?:") == word.lower()]
    return hits[nth]


S2, S3, S4 = W("one") - 0.08, W("two") - 0.08, W("three", 1) - 0.08
S5, S6, S7 = W("four") - 0.08, W("five", 3) - 0.08, W("comment") - 0.08
RULES = [S2, S3, S4, S5, S6]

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



# ================================================================== S1 hook: the 5, then five rule tiles
tiles = "".join(f'<div class="tile" id="tl{i}"><b>{i + 1}</b></div>' for i in range(4)) + \
    '<div class="tile" id="tl4"><b style="filter:blur(10px);opacity:.55">5</b><i class="lock" id="lk1"><u></u></i></div>'
scene("s1", '<div id="rays1"></div><div id="big5"><b>5</b></div>' f'<div id="tiles">{tiles}</div>'
      '<div class="pill lime" id="mm1">KILLING REACH</div>'
      '<div class="card" id="yr1"><small>THIS YEAR</small><b>2026</b></div>'
      '<div class="card" id="toast1"><i class="bell"></i><div><b>Instagram</b><small>RULES UPDATED</small></div></div>'
      '<div id="rch1"><small>YOUR REACH</small><div class="bar"><i id="rb1"></i></div></div>', 0, S2, first=True)
to("#big5 b", {"scale": 1.35}, {"scale": 1}, 0, 0.3, "expo.out")
shake(0.04, 5); sparkle(0.08, 540, 640, n=9, r=300)
sfx("es_boom", 0, -4); sfx("es_glasspop", 0.06, -12)
t_rules = W("rules")
for i in range(5):
    to(f"#tl{i}", {"opacity": 0, "rotationY": 90, "y": 30}, {"opacity": 1, "rotationY": 0, "y": 0}, t_rules - 0.1 + 0.07 * i, 0.3, "back.out(1.8)")
    sfx("click", t_rules - 0.05 + 0.07 * i, -6)
t_miss = W("number")
for i in range(4):
    to(f"#tl{i}", {"opacity": 1}, {"opacity": 0.35}, t_miss, 0.25, "power2.out", pre=False)
t5 = W("five", 1)
st("#tl4", {"backgroundColor": PINK, "borderColor": PINK, "color": "#fff"}, t5 - 0.04)
to("#tl4", {"scale": 1, "y": 0}, {"scale": 1.25, "y": -14}, t5 - 0.04, 0.25, "back.out(3)", pre=False)
pop("#mm1", t5 + 0.08); sparkle(t5, 776, 1330, n=6, r=110)
sfx("es_glasspop", t5, -8)
punch("#big5 b", t5)

# ================================================================== S2 rule 1: 20 hashtags -> 5, inside a caption card
tags = ["#reels", "#viral", "#fyp", "#explore", "#creator", "#trending", "#instagood", "#reelsdaily", "#growth", "#tips",
        "#contentcreator", "#reelsinstagram", "#explorepage", "#instadaily", "#foryou", "#reelitfeelit", "#creatortips",
        "#socialmedia", "#instagramtips", "#reach"]
KEEP = [10, 16, 18, 1, 8]
rr = random.Random(4)
pos = []
for i in range(20):
    col, row = i % 3, i // 3
    pos.append((150 + col * 262 + rr.randint(-6, 6), 760 + row * 64 + rr.randint(-4, 4)))
pills = "".join(f'<b class="hp" id="pl{i}" style="left:{x}px;top:{y}px">{tags[i]}</b>' for i, (x, y) in enumerate(pos))
rings = "".join(f'<i class="ring" id="rg{i}" style="left:{x + 60}px;top:{y + 4}px"></i>' for i, (x, y) in enumerate(pos))
scene("s2", '<div class="card" id="cap2"><small>CAPTION</small><i class="ln" style="width:420px"></i><i class="ln" style="width:300px;top:96px"></i><i id="crt2"></i></div>'
      + pills + rings +
      '<div id="cnt2"><b id="c2v">30</b><small>HASHTAGS</small></div>'
      '<div class="pill pink" id="tm2">TOO MANY</div><div class="pill lime" id="ok2">3 TO 5</div>' + "".join(f'<i class="ck" id="ck2_{n}" style="top:{766 + n * 78}px"></i>' for n in range(5)), S2, S3)
to("#cap2", {"opacity": 0, "y": 50}, {"opacity": 1, "y": 0}, S2 + 0.02, 0.32, "power3.out")
for i in range(20):
    to(f"#pl{i}", {"opacity": 0, "scale": 0.3, "y": 30}, {"opacity": 1, "scale": 1, "y": 0}, S2 + 0.08 + 0.018 * i, 0.22, "back.out(2.2)")
    if i % 4 == 0:
        sfx("click", S2 + 0.1 + 0.018 * i, -10)
pop("#tm2", S2 + 0.45); sfx("es_toggle", S2 + 0.45, -12)
gone = [i for i in range(20) if i not in KEEP]
t_pop0, t_pop1 = S2 + 0.7, S3 - 0.8
for n, i in enumerate(gone):
    t = t_pop0 + (t_pop1 - t_pop0) * n / (len(gone) - 1)
    to(f"#pl{i}", {"opacity": 1, "scale": 1}, {"opacity": 0, "scale": 0.2}, t, 0.12, "power2.in", pre=False)
    to(f"#rg{i}", {"opacity": 0.9, "scale": 0.3}, {"opacity": 0, "scale": 1.6}, t + 0.04, 0.3, "power2.out", pre=False)
    st("#c2v", {"textContent": str(round(30 - 25 * (n + 1) / len(gone)))}, t)
    if n % 2 == 0:
        sfx("click", t, -3)
to("#tm2", {"opacity": 1, "scale": 1}, {"opacity": 0, "scale": 0.6}, t_pop1 - 0.05, 0.15, "power2.in", pre=False)
pop("#ok2", t_pop1 + 0.05); sparkle(t_pop1 + 0.05, 790, 1252, n=6, r=100)
sfx("es_success", t_pop1, -10)
for n, i in enumerate(KEEP):
    x0, y0 = pos[i]
    to(f"#pl{i}", {"x": 0, "y": 0}, {"x": 400 - x0, "y": 760 + n * 78 - y0}, t_pop1 + 0.05, 0.42, "power3.inOut", pre=False)
    st(f"#pl{i}", {"borderColor": PINK, "color": INK}, t_pop1 + 0.3)
st("#c2v", {"color": PINK}, t_pop1)
punch("#cnt2", t_pop1, 1.12)

# ================================================================== S3 rule 2: viewers choose topics -> one niche
TOP = [("FITNESS", LIME), ("MEMES", "#FFB3D2"), ("TRAVEL", "#B9E3FF")]
chips = "".join(f'<b class="chip" id="ch{i}"><i></i>{t}</b>' for i, (t, c) in enumerate(TOP))
CARD_BG = ("#EFFCDB", "#FFE8F1", "#E6F4FF")
NICHE = [char_svg("k0", "#C98E68", "#1E1A1A", INK, "band", "dumbbells", w=200, x=15, y=108, z=2),
         char_svg("k1", "#F5D2B0", "#E2A33B", "#7C6CFF", "long", "phone", w=200, x=15, y=108, z=2, css="transform-origin:50% 100%"),
         char_svg("k2", "#8D5A3B", "#FFB020", "#2FA36B", "cap", "camera", w=200, x=15, y=108, z=2)]
PROPS = ["", ''.join(f'<b class="ha" id="ha{j}" style="left:{(24, 150, 30)[j]}px;top:{(92, 112, 170)[j]}px">HA</b>' for j in range(3)),
         '<i class="sun" id="sun3"></i><i class="cld" style="left:22px;top:104px"></i>'
         '<svg class="pln" id="pln3" viewBox="0 0 60 40"><path d="M2 22 L58 14 L52 24 L34 24 L22 38 L16 38 L22 24 L8 26 Z" fill="#fff" stroke="#101111" stroke-width="3" stroke-linejoin="round"/></svg>']
vcs = "".join(f'<div class="rc" id="tc{i}" style="left:{120 + i * 305}px;background:{CARD_BG[i]}"><u style="background:{c}"></u><em>{t}</em>'
              f'{PROPS[i]}{NICHE[i]}</div>' for i, (t, c) in enumerate(TOP))
scene("s3", '<div class="card" id="pan3"><div id="who3"><i></i><i></i></div><small>VIEWER\'S TOPICS</small>'
      f'<div id="chips">{chips}</div></div>'
      '<div id="cur3"><i></i></div>' + vcs +
      '<svg class="ov" viewBox="0 0 1080 1920">' + path("ar3", "M240 868 C250 905 450 880 520 900", PINK, 6) + '</svg>'
      '<div class="pill ink" id="sh3">SHOWN TO FITNESS FANS</div>'
      '<div class="stamp" id="sn3">ONE NICHE</div>', S3, S4)
to("#pan3", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0}, S3 + 0.05, 0.32, "power3.out")
for i in range(3):
    pop(f"#ch{i}", S3 + 0.15 + 0.06 * i, 0.25, 0.6)
tch = W("choose") - 0.05
to("#cur3", {"opacity": 0, "x": 260, "y": 200}, {"opacity": 1, "x": 0, "y": 0}, tch - 0.45, 0.4, "power3.out")
to("#cur3 i", {"opacity": 0.8, "scale": 0.3}, {"opacity": 0, "scale": 2.2}, tch, 0.4, "power2.out")
to("#cur3", {"scale": 1}, {"scale": 0.85}, tch - 0.04, 0.08, "power2.in", pre=False)
to("#cur3", {"scale": 0.85}, {"scale": 1}, tch + 0.04, 0.15, "power2.out", pre=False)
st("#ch0", {"backgroundColor": PINK, "borderColor": PINK, "color": "#fff"}, tch); st("#ch0 i", {"opacity": 1}, tch)
punch("#ch0", tch, 1.12); sfx("click", tch, 2); sfx("es_toggle", tch, -10)
to("#cur3", {"opacity": 1}, {"opacity": 0}, tch + 0.5, 0.2, "power2.out", pre=False)
for i in range(3):
    to(f"#tc{i}", {"opacity": 0, "y": 90}, {"opacity": 1, "y": 0}, W("topics") - 0.1 + 0.08 * i, 0.32, "back.out(1.4)")
sfx("es_swish", W("topics") - 0.15, -12)
tni = W("stick") - 0.05
for i in (1, 2):
    to(f"#tc{i}", {"opacity": 1, "y": 0, "rotation": 0}, {"opacity": 0, "y": 220, "rotation": 14 if i == 2 else -10}, tni, 0.42, "power2.in", pre=False)
sfx("es_whoosh_tech", tni, -12)
to("#tc0", {"x": 0, "scale": 1, "borderColor": LINE}, {"x": 305, "scale": 1.15, "borderColor": PINK}, tni + 0.1, 0.45, "power3.inOut", pre=False)
draw("#ar3", tni + 0.45, 0.35)
pop("#sh3", tni + 0.6, 0.3)
to("#sn3", {"opacity": 0, "scale": 1.7, "rotation": -14}, {"opacity": 1, "scale": 1, "rotation": -6}, W("niche") - 0.08, 0.2, "power4.in")
sfx("es_rstamp", W("niche") + 0.1, -4); shake(W("niche") + 0.1, 4); sparkle(W("niche") + 0.1, 800, 1220, n=7, r=170)

# ================================================================== S4 rule 3: re-upload someone's video -> buried
scene("s4", '<small class="lab" id="sl4" style="left:215px">SOMEONE ELSE</small><small class="lab" id="yp4" style="left:660px"><i class="mini"></i>YOUR PAGE</small>'
      '<div class="vc" id="og4"><span class="play"></span><em>@someone_else</em><b class="pill ink" id="orig4">ORIGINAL</b></div>'
      + char_svg("c4a", "#C98E68", "#1E1A1A", LIME, "bun", w=170, x=25, y=983, z=5) +
      '<svg class="ov" viewBox="0 0 1080 1920">' + path("ar4", "M330 780 C420 650 680 650 775 780", PINK, 7) + '</svg>'
      '<div class="pill ink" id="cp4l">COPY + PASTE</div>'
      '<div id="pit4">' + char_svg("c4b", "#F5D2B0", PINK, "#2B2B2E", "beanie", shades=True, w=170, x=470, y=983, z=5) +
      '<div class="vc" id="cpy4"><span class="play"></span><em>@someone_else</em>'
      '<div class="stamp" id="ru4">RE-UPLOAD</div></div></div>'
      '<i id="gnd4"></i>'
      '<div id="rch4"><small>YOUR REACH</small><div class="bar"><i id="rb4"></i></div></div>'
      + "".join(f'<i class="dirt" id="dt{k}"></i>' for k in range(8)), S4, S5)
to("#og4", {"opacity": 0, "scale": 0.8}, {"opacity": 1, "scale": 1}, S4 + 0.05, 0.32, "back.out(1.6)")
enter("#sl4", S4 + 0.15, 16, 0.25)
to("#gnd4", {"scaleX": 0}, {"scaleX": 1}, S4 + 0.15, 0.4, "power3.out")
enter("#rch4", S4 + 0.3, 20, 0.3)
to("#rb4", {"scaleX": 0}, {"scaleX": 1}, S4 + 0.35, 0.5, "power2.out")
tru = W("re-upload") - 0.08
draw("#ar4", tru - 0.1, 0.4)
pop("#cp4l", tru + 0.05, 0.28)
to("#cpy4", {"opacity": 0, "x": -445, "y": -10, "rotation": -8}, {"opacity": 1, "x": 0, "y": 0, "rotation": 4}, tru, 0.5, "power3.out")
sfx("es_swish", tru - 0.05, -8)
enter("#yp4", W("pages") - 0.05, 16, 0.25)
to("#ru4", {"opacity": 0, "scale": 1.8, "rotation": -18}, {"opacity": 1, "scale": 1, "rotation": -9}, W("videos") - 0.05, 0.18, "power4.in")
sfx("es_rstamp", W("videos") + 0.1, -3)
tb = W("buried") - 0.12
to("#cp4l", {"opacity": 1}, {"opacity": 0}, tb - 0.1, 0.2, "power2.out", pre=False)
to("#cpy4", {"y": 0}, {"y": 580}, tb, 0.5, "power3.in", pre=False)
sfx("es_boom", tb + 0.45, -6); shake(tb + 0.45, 6)
to("#rb4", {"scaleX": 1, "backgroundColor": LIME}, {"scaleX": 0.06, "backgroundColor": PINK}, tb + 0.4, 0.5, "power3.out", pre=False)
rd = random.Random(7)
for k in range(8):
    dx, dy = rd.randint(-190, 190), rd.randint(-170, -70)
    to(f"#dt{k}", {"opacity": 0, "x": 0, "y": 0}, {"opacity": 1, "x": dx * 0.6, "y": dy}, tb + 0.45, 0.22, "power2.out")
    to(f"#dt{k}", {"opacity": 1, "x": dx * 0.6, "y": dy}, {"opacity": 0, "x": dx, "y": 10}, tb + 0.67, 0.35, "power2.in", pre=False)

# ================================================================== S5 rule 4: the phone app moves onto a desktop
tracks = "".join(f'<i class="trk" id="tk{i}" style="top:{150 + i * 44}px;left:{40 + i * 30}px;width:{300 - i * 50}px;background:{c}"></i>'
                 for i, c in enumerate((PINK, LIME, "#B9E3FF")))
scene("s5", '<div id="ph5"><i></i><img class="elg" id="elg5" src="assets/img/edits_logo.jpg"><b id="eln5">Edits</b></div>'
      '<div id="lap"><div id="lid"><div id="scr5"><div id="pv5"><span class="play"></span></div>' + tracks +
      '<i id="phd5"></i><i id="cur5"></i><img class="elg" id="elg5b" src="assets/img/edits_logo.jpg">'
      '<small id="els5"><img class="elg" src="assets/img/edits_logo.jpg">EDITS · MAC</small></div></div><i id="base"></i></div>'
      '<div class="pill pink" id="mac5">MAC ONLY</div>' + char_svg("c5", "#E8B48C", "#5A3A2A", "#B9E3FF", "short", w=180, x=60, y=1150, z=5), S5, S6)
to("#ph5", {"opacity": 0, "y": 80}, {"opacity": 1, "y": 0}, S5 + 0.02, 0.3, "back.out(1.6)")
tdk = W("runs") - 0.15
to("#lap", {"opacity": 0, "y": 60}, {"opacity": 1, "y": 0}, tdk - 0.25, 0.3, "power3.out")
to("#lid", {"rotationX": -88}, {"rotationX": 0}, tdk - 0.15, 0.55, "power3.out")
to("#ph5", {"x": 0, "y": 0, "scale": 1, "opacity": 1}, {"x": 0, "y": -10, "scale": 0.35, "opacity": 0}, tdk + 0.1, 0.4, "power3.in", pre=False)
sfx("es_whoosh_tech", tdk - 0.1, -10)
to("#scr5", {"opacity": 0}, {"opacity": 1}, tdk + 0.35, 0.25, "power2.out")
for i in range(3):
    to(f"#tk{i}", {"scaleX": 0}, {"scaleX": 1}, tdk + 0.45 + 0.08 * i, 0.3, "power3.out")
to("#phd5", {"x": 0}, {"x": 470}, tdk + 0.5, S6 - tdk - 0.6, "none")
to("#mac5", {"opacity": 0, "y": -160, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1}, W("mac") - 0.12, 0.32, "back.out(2.2)")
sfx("click", W("mac") + 0.12, 0); sparkle(W("mac") + 0.1, 540, 1236, n=6, r=120)

# ================================================================== S6 rule 5: AI photo, no label -> no reach; label -> back
graph = ('<svg id="gr6" viewBox="0 0 760 220"><path d="M10 200 L750 200" stroke="#D9CCCC" stroke-width="4"/>'
         + path("gl6", "M10 120 C120 100 220 70 330 60 C400 55 430 58 470 60 C520 150 600 190 750 196", PINK, 10)
         + path("gl6b", "M470 60 C560 52 660 40 750 18", "#2FA36B", 10)
         + '<text x="10" y="30" class="gl">REACH</text></svg>')
scene("s6", '<div id="ph6"><div id="phi"></div><i id="scan6"></i><i id="shm6"></i><b class="pill ink" id="aib6">AI</b><small id="phc">AI-MADE PHOTO</small>'
      '<div id="slot6">LABEL?</div></div>'
      '<div class="pill lime" id="ail6">AI LABEL</div>' + graph +
      '<div class="pill pink" id="nr6">NOT RECOMMENDED</div>', S6, S7)
to("#ph6", {"opacity": 0, "scale": 0.92}, {"opacity": 1, "scale": 1}, S6 + 0.1, 0.45, "power3.out")
to("#scan6", {"y": 0, "opacity": 1}, {"y": 400, "opacity": 1}, W("visuals") - 0.3, 0.6, "power1.inOut")
to("#scan6", {"opacity": 1}, {"opacity": 0}, W("visuals") + 0.3, 0.15, "power2.out", pre=False)
sfx("es_riser", S6 + 0.1, -12); sfx("es_whoosh_tech", W("visuals") - 0.3, -14)
t_lab = W("label") - 0.1
to("#slot6", {"opacity": 0, "scale": 0.6}, {"opacity": 1, "scale": 1}, t_lab, 0.25, "back.out(2)")
for k in range(3):
    to("#slot6", {"scale": 1}, {"scale": 1.08}, t_lab + 0.3 + k * 0.3, 0.15, "power2.out", pre=False)
tnr = W("stop") - 0.05
to("#nr6", {"opacity": 0, "scale": 1.6}, {"opacity": 1, "scale": 1}, tnr, 0.2, "power4.in")
sfx("es_boom", tnr + 0.12, -8); shake(tnr + 0.12, 3)
to("#ph6", {"filter": "grayscale(0)"}, {"filter": "grayscale(1)"}, tnr, 0.35, "power2.out")
draw("#gl6", S6 + 0.25, tnr - S6 - 0.1, "power1.inOut")
tai = W("recommended") + 0.15
hide("#slot6", tai)
to("#ail6", {"opacity": 0, "scale": 1.8, "rotation": 12}, {"opacity": 1, "scale": 1, "rotation": 5}, tai, 0.2, "power4.in")
sfx("rev_whoosh", tai - 0.25, -8); sfx("es_success", tai + 0.1, -10)
sparkle(tai + 0.1, 760, 676, n=8, r=140)
to("#ph6", {"filter": "grayscale(1)"}, {"filter": "grayscale(0)"}, tai + 0.05, 0.35, "power2.out", pre=False)
draw("#gl6b", tai + 0.05, 0.45, "power2.out")
to("#gl6", {"opacity": 1}, {"opacity": 0.25}, tai + 0.05, 0.3, "power2.out", pre=False)
hide("#nr6", tai + 0.05)

# ================================================================== S7 end card: COMMENT RESET -> the DM arrives
word = "RESET"
scene("s7", '<div id="cmt7">COMMENT</div><div id="box7"><b>' + "".join(f'<span id="rl{i}">{c}</span>' for i, c in enumerate(word)) + '</b><i id="crt7"></i></div>'
      '<i id="glw7"></i><div id="bub7"><i></i><b id="bdg7">1</b></div>'
      '<div class="card" id="dm7"><small>DM · NOW</small><p>Here\'s your Creator Reset checklist</p>'
      '<div class="cl" id="cl0"><i></i>The 5 rule changes</div><div class="cl" id="cl1"><i></i>One fix for each</div>'
      '<div class="pill ink" id="pdf7">CREATOR RESET 2027 · CHECKLIST</div></div>'
      '<div id="cal7"><small>TOMORROW</small><b>DAY 2</b></div>'
      '<div id="nx7">Build your own Wrapped</div>', S7, DUR + 1)
enter("#cmt7", S7, 20, 0.25)
to("#box7", {"opacity": 0, "scale": 0.8}, {"opacity": 1, "scale": 1}, S7 + 0.02, 0.3, "back.out(1.8)")
t_rs = W("reset") - 0.12
for i in range(len(word)):
    to(f"#rl{i}", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, t_rs + 0.06 * i, 0.12, "power3.out")
    sfx("click", t_rs + 0.06 * i, -6)
to("#crt7", {"x": 0}, {"x": 470}, t_rs, 0.3, "none")
to("#crt7", {"opacity": 1}, {"opacity": 0}, t_rs + 0.35, 0.1, "none", pre=False)
to("#box7", {"scale": 1}, {"scale": 1.06}, t_rs + 0.45, 0.2, "power2.out", pre=False)
to("#box7", {"scale": 1.06}, {"scale": 1}, t_rs + 0.65, 0.3, "power2.inOut", pre=False)
sfx("es_glasspop", t_rs + 0.4, -4); sparkle(t_rs + 0.45, 540, 700, n=10, r=330)
to("#bub7", {"opacity": 0, "y": 80, "scale": 0.4}, {"opacity": 1, "y": 0, "scale": 1}, t_rs + 0.5, 0.4, "back.out(2.5)")
to("#dm7", {"opacity": 0, "y": 120, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1}, W("checklist") - 0.35, 0.4, "back.out(1.6)")
sfx("es_notif", W("checklist") - 0.3, -8)
pop("#pdf7", W("checklist") + 0.1, 0.3)
enter("#nx7", (W("checklist") + 0.6) - 0.05, 16, 0.3)


# ================================================================== VISUAL REFERENCES: show what each line names
# hook: "Instagram changed" -> an update notification; "most creators" -> creator avatars; "missed" -> question marks
to("#toast1", {"opacity": 0, "y": -90}, {"opacity": 1, "y": 0}, W("changed") - 0.1, 0.35, "back.out(1.8)")
to("#toast1 .bell", {"rotation": -16}, {"rotation": 16}, W("changed") + 0.2, 0.1, "sine.inOut", pre=False, rep=5)
to("#toast1", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -90}, W("killing") - 0.3, 0.3, "power2.in", pre=False)
enter("#rch1", W("is") - 0.1, 20, 0.25)
to("#rb1", {"scaleX": 1, "backgroundColor": LIME}, {"scaleX": 0.07, "backgroundColor": PINK}, W("killing"), 0.55, "power3.out")
sfx("es_boom", W("killing"), -8); shake(W("killing") + 0.05, 5)
# rule 2: "viewers" -> the viewer icon jumps
punch("#who3", W("viewers"), 1.5)
# rule 3: "other people's" -> the original pulses
punch("#og4", W("people's"), 1.08)
# rule 5: "AI" -> an AI badge on the photo
pop("#aib6", W("ai") - 0.05, 0.28, 0.3); sfx("click", W("ai"), -8)
# end card: the checklist ticks, a calendar for Day 2
for k in range(2):
    to(f"#cl{k}", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0}, W("checklist") + 0.3 + 0.18 * k, 0.25, "power3.out")
    pop(f"#cl{k} i", W("checklist") + 0.4 + 0.18 * k, 0.22, 0.2)
    sfx("click", W("checklist") + 0.4 + 0.18 * k, -8)
to("#cal7", {"opacity": 0, "rotationX": -90, "y": 40}, {"opacity": 1, "rotationX": 0, "y": 0}, (W("checklist") + 0.45) - 0.1, 0.4, "back.out(1.6)")
sfx("es_toggle", (W("checklist") + 0.45) - 0.05, -10)

# ================================================================== MOTION LAYER: something always moving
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


SCN = [("s1", 0, S2), ("s2", S2, S3), ("s3", S3, S4), ("s4", S4, S5), ("s5", S5, S6), ("s6", S6, S7), ("s7", S7, DUR)]
# slow camera push inside every scene
for sid, a, b in SCN:
    t0 = a + (0.36 if a else 0)
    to(f"#{sid}", {"scale": 1}, {"scale": 1.045}, t0, max(0.5, b - t0), "sine.inOut", pre=(a == 0))
# wipe transitions: a lime panel and a pink stripe sweep across on every cut
H.append('<i class="wp" id="wpA"></i><i class="wp pk" id="wpB"></i>')
to("#wpA", {"x": 0}, {"x": 3000}, S7 - 0.22, 0.44, "power2.inOut")
to("#wpB", {"x": 0}, {"x": 3000}, S7 - 0.16, 0.44, "power2.inOut")

# S1 extras: rotating sunburst, shock rings, bobbing tiles, more sparkle
to("#rays1", {"opacity": 0, "scale": 0.5, "rotation": 0}, {"opacity": 0.55, "scale": 1, "rotation": 25}, 0.02, 0.5, "power3.out")
to("#rays1", {"rotation": 25}, {"rotation": 70}, 0.52, S2 - 0.6, "none", pre=False)
ring("rg1a", 540, 660, 700, 0.04); ring("rg1b", 540, 660, 700, t5 - 0.02, LIME)
ring("rg1c", 778, 1330, 260, t5)
for i in range(5):
    bob(f"#tl{i}", t_rules + 0.35, S2 - 0.2, 7, 0.9 + 0.1 * i)
sparkle(t_miss, 360, 1000, n=6, r=120)
bob("#mm1", t5 + 0.4, S2 - 0.2, 6, 0.6)
chev("cv1a", 720, 1436, 45, W("killing") + 0.3, S2, "y", 14)

# S2 extras: a blinking caret, wiggling hashtags, a shaking warning, ticks on the survivors
for k in range(int((S3 - S2 - 0.4) / 0.25)):
    st("#crt2", {"opacity": k % 2}, S2 + 0.4 + 0.25 * k)
for i in range(20):
    to(f"#pl{i}", {"rotation": -3}, {"rotation": 3}, S2 + 0.35 + 0.01 * i, 0.16, "sine.inOut", pre=(i == 0), rep=int((t_pop1 - S2 - 0.5) / 0.16))
to("#tm2", {"x": -6}, {"x": 6}, S2 + 0.8, 0.07, "sine.inOut", pre=False, rep=int((t_pop1 - S2 - 0.9) / 0.07))
for n in range(5):
    pop(f"#ck2_{n}", t_pop1 + 0.5 + 0.08 * n, 0.25, 0.3)
    sfx("click", t_pop1 + 0.5 + 0.08 * n, -10)
ring("rg2a", 790, 1260, 240, t_pop1 + 0.05, LIME)
bob("#ok2", t_pop1 + 0.4, S3 - 0.2, 6, 0.6)

# S3 extras: idle chips and cards, a pulsing viewer, hearts from the niche reel
for i in range(3):
    bob(f"#ch{i}", S3 + 0.5, tch - 0.05, 5, 0.8 + 0.15 * i)
    bob(f"#tc{i}", W("topics") + 0.3, tni - 0.02, 9, 1.0 + 0.12 * i)
to("#who3", {"scale": 1}, {"scale": 1.18}, S3 + 0.3, 0.3, "sine.inOut", pre=False, rep=int((tch - S3 - 0.4) / 0.3))
ring("rg3a", 240, 828, 160, tch)
hearts(W("niche") + 0.15, 540, 960, n=7, spread=130, end=S4)
bob("#sh3", tni + 0.95, S4 - 0.2, 6, 0.7)

# S4 extras: an ORIGINAL badge, a wobbling copy, chevrons pointing down at the reach bar
pop("#orig4", S4 + 0.45, 0.3)
to("#cpy4", {"rotation": 4}, {"rotation": -3}, W("videos") + 0.15, 0.12, "sine.inOut", pre=False, rep=3)
bob("#og4", S4 + 0.4, S5 - 0.2, 8, 1.3)
chev("cv4a", 880, 1360, 45, tb + 0.5, S5, "y", 14)
chev("cv4b", 840, 1360, 45, tb + 0.58, S5, "y", 14)
ring("rg4a", 800, 1240, 300, tb + 0.45, INK)

# S5 extras: a cursor drags a clip, clips slide, the laptop glows, MAC ONLY floats
to("#cur5", {"opacity": 0, "x": 120, "y": 120}, {"opacity": 1, "x": 0, "y": 0}, tdk + 0.7, 0.3, "power3.out")
to("#cur5", {"x": 0}, {"x": 150}, tdk + 1.05, 0.6, "power2.inOut", pre=False)
to("#tk0", {"x": 0}, {"x": 150}, tdk + 1.05, 0.6, "power2.inOut", pre=False)
to("#tk1", {"x": 0}, {"x": 60}, tdk + 0.9, 0.5, "sine.inOut", pre=False, rep=3)
to("#tk2", {"x": 0}, {"x": -40}, tdk + 1.0, 0.45, "sine.inOut", pre=False, rep=3)
ring("rg5a", 540, 870, 760, tdk + 0.3, LIME, 0.8)
sparkle(tdk + 0.35, 540, 860, n=8, r=380)
bob("#mac5", W("mac") + 0.4, S6 - 0.2, 7, 0.6)
bob("#ph5", S5 + 0.35, tdk + 0.05, 10, 0.8)


# ================================================================== characters in context + the Edits logo
# rule 2: three niches, each doing its thing
ttp = W("topics") - 0.1
st("#k0_aL", {"rotation": 115}, S3); st("#k0_aR", {"rotation": -115}, S3)
nrep = int((tni + 0.5 - ttp) / 0.32)
to("#k0_aL", {"rotation": 115}, {"rotation": 168}, ttp + 0.2, 0.32, "power1.inOut", pre=False, rep=nrep)
to("#k0_aR", {"rotation": -115}, {"rotation": -168}, ttp + 0.2, 0.32, "power1.inOut", pre=False, rep=nrep)
face("k0", "laugh", S3)
to("#k0_sw", {"opacity": 0, "y": 0}, {"opacity": 1, "y": 22}, ttp + 0.5, 0.5, "power1.in", pre=False, rep=6, yoyo=False)
life("k0", ttp + 0.2, S4, 3, 2)
face("k1", "laugh", S3)
to("#k1", {"rotation": -3}, {"rotation": 3}, ttp + 0.25, 0.09, "sine.inOut", pre=False, rep=int((tni + 0.5 - ttp) / 0.09))
for j in range(3):
    to(f"#ha{j}", {"opacity": 0, "scale": 0.4, "y": 0}, {"opacity": 1, "scale": 1, "y": -16}, ttp + 0.3 + 0.18 * j, 0.3, "back.out(2)",
       rep=int((tni - ttp) / 0.3), pre=(j == 0))
arm("k2", "R", 0, -165, ttp + 0.3, 0.3)
for k in range(int((tni + 0.4 - ttp - 0.7) / 0.8)):
    to("#k2_fl", {"opacity": 0.95, "scale": 0.3}, {"opacity": 0, "scale": 1.4}, ttp + 0.7 + 0.8 * k, 0.25, "power2.out", pre=False)
life("k2", ttp + 0.2, S4, 5)
to("#pln3", {"x": -80}, {"x": 300}, ttp, 1.4, "none", rep=3, yoyo=False)
to("#sun3", {"scale": 1}, {"scale": 1.12}, ttp, 0.5, "sine.inOut", pre=False, rep=6)
jump("#k0", W("niche") + 0.1, 30)

# rule 3: the original creator waves, points at their video, worries at the re-upload, cheers at "buried"
pop("#c4a", S4 + 0.1, 0.32, 0.6); sfx("es_glasspop", S4 + 0.12, -16)
life("c4a", S4 + 0.3, S5, 11)
wave("c4a", "R", S4 + 0.35, 2)
arm("c4a", "R", 0, -78, W("people's") - 0.1, 0.25)
arm("c4a", "R", -78, 0, tru + 0.25, 0.3, "power2.inOut")
face("c4a", "sad", tru + 0.3)
to("#c4a_sw", {"opacity": 0, "y": -6}, {"opacity": 1, "y": 0}, tru + 0.35, 0.25, "power2.out")
to("#c4a_hd", {"rotation": -7}, {"rotation": 7}, tru + 0.35, 0.09, "sine.inOut", pre=False, rep=5)
face("c4a", "laugh", tb + 0.45); st("#c4a_sw", {"opacity": 0}, tb + 0.45)
arm("c4a", "L", 0, 155, tb + 0.45, 0.25); arm("c4a", "R", 0, -155, tb + 0.45, 0.25)
jump("#c4a", tb + 0.5, 34); jump("#c4a", tb + 0.85, 24)
sparkle(tb + 0.55, 110, 1010, n=6, r=110)
# the copycat sneaks in, shows off the copy, then sinks with it
to("#c4b", {"opacity": 0, "x": -70}, {"opacity": 1, "x": 0}, W("pages") - 0.05, 0.35, "power2.out")
life("c4b", W("pages") + 0.3, S5, 13)
to("#c4b", {"rotation": -4}, {"rotation": 4}, W("pages") + 0.3, 0.2, "sine.inOut", pre=False, rep=int((tru - W("pages")) / 0.2))
arm("c4b", "R", 0, -80, tru + 0.4, 0.25)
arm("c4b", "L", 0, 40, W("videos"), 0.2)
face("c4b", "shock", tb - 0.05)
arm("c4b", "L", 40, 160, tb - 0.05, 0.2); arm("c4b", "R", -80, -160, tb - 0.05, 0.2)
st("#c4b_sw", {"opacity": 1}, tb - 0.05)
to("#c4b", {"y": 0}, {"y": 600}, tb + 0.02, 0.5, "power3.in", pre=False)

# rule 4: Edits logo on the phone pops on "Edits"; the laptop screen carries it; a creator cheers on "desktop"
ted = W("edits") - 0.06
pop("#elg5", ted, 0.32, 0.2); enter("#eln5", ted + 0.1, 14, 0.2)
ring("rg5b", 540, 840, 300, ted); sfx("click", ted + 0.04, 0); sparkle(ted + 0.05, 540, 840, n=6, r=150)
to("#elg5", {"rotation": -6}, {"rotation": 6}, ted + 0.35, 0.18, "sine.inOut", pre=False, rep=int((tdk - ted - 0.3) / 0.18))
pop("#elg5b", tdk + 0.5, 0.3, 0.2); enter("#els5", tdk + 0.6, 10, 0.25)
pop("#c5", S5 + 0.15, 0.3, 0.6)
life("c5", S5 + 0.4, S6, 17)
face("c5", "laugh", tdk + 0.35)
arm("c5", "L", 0, 155, tdk + 0.35, 0.25); arm("c5", "R", 0, -155, tdk + 0.35, 0.25)
jump("#c5", tdk + 0.4, 34)


# ================================================================== v8 retention pass
# intro beats every ~1-1.5 s: punch on "changed", the 5 jumps on "five", a calendar on "this year", tiles thud
to("#cam", {"scale": 1.07}, {"scale": 1}, W("changed"), 0.35, "power3.out", pre=False)
punch("#big5 b", W("five") - 0.02, 1.14); sfx("es_glasspop", W("five"), -14)
to("#yr1", {"opacity": 0, "rotationX": -90, "y": 30}, {"opacity": 1, "rotationX": 0, "y": 0}, W("this") - 0.12, 0.35, "back.out(1.8)")
to("#yr1", {"opacity": 1, "x": 0}, {"opacity": 0, "x": 160}, W("killing") - 0.3, 0.25, "power2.in", pre=False)
shake(t_rules + 0.38, 3); sfx("es_boom", t_rules + 0.36, -16)
# the locked 5: it shakes on "number five" and stays locked; a badge keeps it in view through rules 1-4
to("#lk1", {"rotation": -14}, {"rotation": 14}, t5 + 0.05, 0.07, "sine.inOut", pre=False, rep=5)
st("#lk1", {"color": "#fff"}, t5 - 0.04)
H.append('<div id="lkp"><i class="lock sm"><u></u></i><b>RULE 5 LOCKED</b></div>')
to("#lkp", {"opacity": 0, "scale": 0.5}, {"opacity": 1, "scale": 1}, S2 + 0.3, 0.3, "back.out(2)")
for t in RULES[1:4]:
    punch("#lkp", t + 0.35, 1.15)
    to("#lkp .lock", {"rotation": -14}, {"rotation": 14}, t + 0.35, 0.07, "sine.inOut", pre=False, rep=3)
to("#lkp", {"opacity": 1, "scale": 1}, {"opacity": 0, "scale": 1.6}, S6 - 0.3, 0.2, "power2.in", pre=False)

# a hard rule card on every new rule: the screen flashes to a giant number for ~0.4 s
OVER.append('<div id="rcd"><small>RULE</small><b id="rcn">1</b><i class="lock big" id="rcl"><u></u></i></div>')
for k, a in enumerate(RULES):
    ta = a - 0.14
    last = k == 4
    st("#rcn", {"textContent": str(k + 1)}, ta)
    st("#rcd", {"backgroundColor": INK if last else PINK}, ta)
    st("#rcn", {"color": PINK if last else "#fff"}, ta)
    to("#rcd", {"y": 1920}, {"y": 0}, ta, 0.13, "power3.out", pre=(k == 0))
    to("#rcn", {"scale": 1.6}, {"scale": 1}, ta + 0.08, 0.2, "back.out(2)", pre=(k == 0))
    sfx("es_rstamp", ta + 0.1, -11)
    out = a + (0.5 if last else 0.28)
    to("#rcd", {"y": 0}, {"y": -1920}, out, 0.16, "power3.in", pre=False)
# rule 5 unlocks on its card
st("#rcl", {"opacity": 1}, S6 - 0.14)
to("#rcl u", {"rotation": 0, "y": 0}, {"rotation": -35, "y": -12}, S6 + 0.08, 0.18, "back.out(2)", pre=False)
sfx("es_success", S6 + 0.08, -10); sparkle(S6 + 0.12, 540, 640, n=10, r=300)
st("#rcl", {"opacity": 0}, S6 + 0.7)

# loop: the last beat turns back into the opening frame, so the replay starts seamlessly
H.append('<div id="loop"><div class="b5"><b>5</b></div></div>')
H.append('<div class="hl hk" id="hlloop">' + " ".join(f'<span>{w}</span>' for w in ("INSTAGRAM", "QUIETLY", "CHANGED", "5", "RULES")) + '</div>')
tlp = DUR - 0.42
to("#wpA", {"x": 0}, {"x": 3000}, tlp - 0.2, 0.44, "power2.inOut", pre=False)
to("#wpB", {"x": 0}, {"x": 3000}, tlp - 0.14, 0.44, "power2.inOut", pre=False)
hide("#s7", tlp); hide("#cv7a", tlp); hide("#cv7b", tlp); show("#loop", tlp); show("#hlloop", tlp)
to("#loop .b5 b", {"scale": 0.8}, {"scale": 1.3}, tlp, 0.42, "power2.out", pre=False)
sfx("es_swish", tlp - 0.2, -14)

# S6 extras: a light shimmer, chevrons down on NOT RECOMMENDED, then up + hearts on the AI label
to("#shm6", {"x": -700}, {"x": 900}, S6 + 0.6, 0.8, "power2.inOut")
to("#shm6", {"x": -700}, {"x": 900}, tai + 0.3, 0.8, "power2.inOut", pre=False)
chev("cv6a", 860, 1150, 45, tnr + 0.1, tai, "y", 14)
chev("cv6b", 860, 1110, 225, tai + 0.15, S7, "y", -14, "#2FA36B")
hearts(tai + 0.1, 510, 760, n=6, spread=220, rise=360, end=S7)
bob("#ail6", tai + 0.4, S7 - 0.2, 6, 0.6)

# S7 extras: chevrons point at RESET, a pulsing glow ring, a DM badge, hearts
chev("cv7a", 110, 686, -45, t_rs + 0.6, DUR + 0.5, "x", 16)
chev("cv7b", 920, 686, 135, t_rs + 0.6, DUR + 0.5, "x", -16)
to("#glw7", {"opacity": 0.7, "scale": 1}, {"opacity": 0, "scale": 1.12}, t_rs + 0.6, 0.7, "power2.out", pre=False, rep=int((DUR - t_rs - 0.8) / 0.7))
pop("#bdg7", W("checklist") - 0.2, 0.3, 0.2)
bob("#bub7", t_rs + 1.0, DUR, 8, 0.7)
hearts((W("checklist") + 0.45) - 0.1, 110, 1250, n=4, spread=30, rise=420, end=DUR - 0.45)
hearts((W("checklist") + 0.45) - 0.05, 960, 1250, n=4, spread=30, rise=420, end=DUR - 0.45)
sparkle(W("checklist"), 760, 1050, n=7, r=150)

# ================================================================== the rule tracker (1-5), top right
segs = "".join(f'<i class="seg" id="sg{k}"><u id="sgf{k}"></u></i>' for k in range(5))
H.append(f'<div id="prog"><small>RULE</small><b id="pgn">1</b>{segs}</div>')
to("#prog", {"opacity": 0, "y": -20}, {"opacity": 1, "y": 0}, S2, 0.3, "power3.out")
for k, t in enumerate(RULES):
    st("#pgn", {"textContent": str(k + 1)}, t)
    to(f"#sgf{k}", {"scaleX": 0}, {"scaleX": 1}, t + 0.05, 0.35, "power3.out")
    if k:
        st(f"#sgf{k - 1}", {"backgroundColor": INK}, t)
    punch("#pgn", t, 1.3)
to("#prog", {"opacity": 1}, {"opacity": 0}, S7 - 0.1, 0.2, "power2.out", pre=False)

H.append('<div id="tag"><i></i>RESET · DAY 01/20</div>')

# ================================================================== the one text: spoken words as the headline
NUM = {"one": "1.", "two": "2.", "three": "3.", "four": "4.", "five": "5."}


def disp(tok):
    w = tok.strip(",.!?:")
    if tok.endswith(":") and w.lower() in NUM:
        return NUM[w.lower()], "num"
    return {"five": "5", "three": "3"}.get(w.lower(), w).upper(), ("key" if w.lower() in KEY else "")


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
        if words[a][1] != "num":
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
for t in RULES + [S7]:                                     # glows breathe on every new rule
    to("#glowall", {"opacity": 1.0}, {"opacity": 0.7}, t - 0.05, 0.12, "power2.out", pre=False)
    to("#glowall", {"opacity": 0.7}, {"opacity": 1.0}, t + 0.07, 0.5, "power2.out", pre=False)
for k in range(int(DUR * 12)):                              # paper grain boils at 12 fps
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
#tag {{ position: absolute; left: 64px; top: 220px; font: 600 26px Poppins; letter-spacing: 4px; color: rgba(16,17,17,.8); z-index: 20; display: flex; align-items: center; gap: 14px; }}
#tag i {{ width: 12px; height: 12px; border-radius: 50%; background: {PINK}; }}
#prog {{ position: absolute; right: 140px; top: 212px; display: flex; align-items: center; gap: 8px; z-index: 20; opacity: 0; }}
#prog small {{ font: 600 22px Poppins; letter-spacing: 4px; color: {GREY}; }}
#prog b {{ font: 46px Bebas; line-height: 1; color: {PINK}; width: 30px; text-align: center; margin-right: 6px; display: inline-block; }}
.seg {{ position: relative; width: 34px; height: 10px; border-radius: 5px; background: rgba(16,17,17,.12); overflow: hidden; }}
.seg u {{ position: absolute; inset: 0; background: {PINK}; transform-origin: 0 50%; transform: scaleX(0); }}
.hl {{ position: absolute; left: 64px; right: 140px; top: 360px; padding-left: 76px; text-align: center; font: 132px Bebas; line-height: .98;
  color: {INK}; opacity: 0; z-index: 15; }}
.hl.hk {{ top: 970px; font-size: 120px; }}
.hl span {{ display: inline-block; padding: 0 6px; background: linear-gradient({LIME}, {LIME}) no-repeat 0 82% / 0% 38%; }}
.hl span.num {{ color: {PINK}; }}
.card {{ position: absolute; background: #fff; border-radius: 34px; box-shadow: 0 24px 60px rgba(120,60,80,.12), 0 2px 0 rgba(16,17,17,.04); border: 2px solid {LINE}; opacity: 0; }}
.card small, .lab {{ font: 600 24px Poppins; letter-spacing: 5px; color: {GREY}; }}
.lab {{ position: absolute; top: 730px; opacity: 0; }}
.pill {{ position: absolute; font: 700 36px Poppins; border-radius: 40px; padding: 12px 30px; letter-spacing: 1px; opacity: 0; white-space: nowrap; z-index: 6; }}
.pill.lime {{ background: {LIME}; color: {INK}; }} .pill.pink {{ background: {PINK}; color: #fff; }} .pill.ink {{ background: {INK}; color: {LIME}; }}
.stamp {{ position: absolute; font: 84px Bebas; color: {PINK}; border: 8px solid {PINK}; border-radius: 14px; padding: 6px 26px 0; letter-spacing: .04em; opacity: 0; white-space: nowrap; background: rgba(253,244,244,.85); z-index: 6; }}
.play {{ position: absolute; width: 0; height: 0; border-left: 56px solid rgba(16,17,17,.18); border-top: 36px solid transparent; border-bottom: 36px solid transparent; }}
.spk {{ position: absolute; opacity: 0; clip-path: polygon(50% 0, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0 50%, 38% 38%); z-index: 25; }}
.ov {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; pointer-events: none; z-index: 4; }}
/* S1 */
#big5 {{ position: absolute; left: 0; width: 1080px; top: 400px; height: 520px; display: flex; justify-content: center; }}
#big5 b {{ display: block; font: 640px Bebas; line-height: 520px; height: 520px; color: {PINK}; transform-origin: 50% 50%; text-shadow: 0 30px 60px rgba(253,11,104,.18); }}
#tiles {{ position: absolute; left: 0; width: 1080px; top: 1270px; display: flex; justify-content: center; gap: 22px; perspective: 900px; }}
.tile {{ width: 104px; height: 120px; border-radius: 22px; background: #fff; border: 3px solid {LINE}; display: flex; align-items: center; justify-content: center;
  font: 80px Bebas; color: {INK}; box-shadow: 0 10px 24px rgba(120,60,80,.10); opacity: 0; }}
#mm1 {{ left: 690px; top: 1196px; font-size: 26px; padding: 8px 20px; transform-origin: 50% 100%; }}
/* S2 */
#cap2 {{ left: 110px; top: 650px; width: 860px; height: 700px; padding: 30px 40px; }}
#cap2 .ln {{ position: absolute; left: 40px; top: 70px; height: 14px; border-radius: 7px; background: #EFE6E6; display: block; }}
.hp {{ position: absolute; font: 600 27px Poppins; color: {INK}; background: #fff; border: 2px solid {LINE}; border-radius: 40px; padding: 7px 18px; white-space: nowrap; opacity: 0; z-index: 3; }}
.ring {{ position: absolute; width: 60px; height: 60px; margin: -10px 0 0 -10px; border-radius: 50%; border: 4px solid {PINK}; opacity: 0; z-index: 2; }}
#cnt2 {{ position: absolute; left: 150px; top: 1220px; display: flex; align-items: baseline; gap: 14px; z-index: 3; }}
#cnt2 b {{ font: 110px Bebas; color: {INK}; line-height: 1; }}
#cnt2 small {{ font: 600 26px Poppins; color: {GREY}; letter-spacing: 4px; }}
#tm2, #ok2 {{ left: 700px; top: 1236px; font-size: 30px; }}
/* S3 */
#pan3 {{ left: 110px; top: 640px; width: 860px; padding: 26px 30px 30px; }}
#pan3 small {{ display: inline-block; margin-left: 66px; margin-bottom: 22px; }}
#who3 {{ position: absolute; left: 30px; top: 18px; width: 50px; height: 50px; }}
#who3 i:nth-child(1) {{ position: absolute; left: 15px; top: 2px; width: 20px; height: 20px; border-radius: 50%; background: {INK}; }}
#who3 i:nth-child(2) {{ position: absolute; left: 6px; top: 26px; width: 38px; height: 20px; border-radius: 20px 20px 6px 6px; background: {INK}; }}
#chips {{ display: flex; gap: 22px; }}
.chip {{ display: flex; align-items: center; gap: 10px; font: 700 34px Poppins; color: {GREY}; border: 3px solid {LINE}; border-radius: 40px; padding: 12px 28px; opacity: 0; background: #fff; }}
.chip i {{ width: 14px; height: 26px; border: solid #fff; border-width: 0 6px 6px 0; transform: rotate(45deg) translateY(-4px); opacity: 0; margin-right: 4px; }}
#cur3 {{ position: absolute; left: 196px; top: 790px; width: 64px; height: 64px; border-radius: 50%; background: rgba(16,17,17,.22); border: 4px solid {INK}; z-index: 8; opacity: 0; }}
#cur3 i {{ position: absolute; inset: -4px; border-radius: 50%; border: 4px solid {PINK}; opacity: 0; }}
.rc {{ position: absolute; top: 940px; width: 230px; height: 400px; border-radius: 26px; background: #fff; border: 3px solid {LINE}; transform-origin: 50% 50%; overflow: hidden; opacity: 0;
  box-shadow: 0 16px 36px rgba(120,60,80,.12); }}
.rc u {{ position: absolute; left: 0; right: 0; top: 0; height: 60px; z-index: 3; }}
.rc em {{ z-index: 4; }}
.chr {{ position: absolute; display: block; }}
.tile {{ position: relative; }}
.lock {{ position: absolute; left: 50%; top: 50%; width: 38px; height: 30px; margin: -4px 0 0 -19px; border-radius: 7px; background: currentColor; color: {INK}; display: block; }}
.lock u {{ position: absolute; left: 7px; top: -19px; width: 24px; height: 24px; border: 6px solid currentColor; border-bottom: none; border-radius: 14px 14px 0 0; transform-origin: 100% 100%; display: block; }}
#lkp {{ position: absolute; right: 140px; top: 266px; display: flex; align-items: center; gap: 12px; background: {INK}; color: {LIME}; border-radius: 30px; padding: 8px 20px 8px 16px; z-index: 20; opacity: 0; transform-origin: 100% 50%; }}
#lkp b {{ font: 700 20px Poppins; letter-spacing: 3px; }}
.lock.sm {{ position: relative; left: auto; top: auto; margin: 8px 0 0; width: 22px; height: 18px; border-radius: 4px; color: {LIME}; }}
.lock.sm u {{ left: 4px; top: -11px; width: 14px; height: 14px; border-width: 4px; }}
#rcd {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: {PINK}; z-index: 27; display: flex; flex-direction: column; align-items: center; justify-content: center; transform: translateY(1920px); }}
#rcd small {{ position: absolute; left: 0; right: 0; top: 330px; text-align: center; font: 600 44px Poppins; letter-spacing: 16px; color: rgba(255,255,255,.85); }}
#rcd b {{ font: 860px Bebas; line-height: .9; color: #fff; display: block; }}
.lock.big {{ left: 540px; top: 470px; margin: 0; transform: translate(-50%, -50%) scale(3.2); color: {LIME}; opacity: 0; }}
#yr1 {{ left: 770px; top: 560px; width: 170px; height: 150px; overflow: hidden; text-align: center; transform-origin: 50% 0; }}
#yr1 small {{ display: block; background: {PINK}; color: #fff; font: 700 18px Poppins; letter-spacing: 3px; padding: 8px 0; }}
#yr1 b {{ display: block; font: 76px Bebas; color: {INK}; line-height: 1.3; }}
#loop {{ position: absolute; inset: 0; opacity: 0; z-index: 2; }}
#loop .b5 {{ position: absolute; left: 0; width: 1080px; top: 400px; height: 520px; display: flex; justify-content: center; }}
#loop .b5 b {{ display: block; font: 640px Bebas; line-height: 520px; height: 520px; color: {PINK}; transform-origin: 50% 50%; text-shadow: 0 30px 60px rgba(253,11,104,.18); }}
.chr svg {{ display: block; overflow: visible; }}
.ha {{ position: absolute; font: 46px Bebas; color: {PINK}; opacity: 0; z-index: 4; }}
.sun {{ position: absolute; left: 160px; top: 80px; width: 52px; height: 52px; border-radius: 50%; background: #FFD24A; box-shadow: 0 0 0 10px rgba(255,210,74,.3); display: block; }}
.cld {{ position: absolute; width: 70px; height: 26px; border-radius: 14px; background: #fff; display: block; }}
.pln {{ position: absolute; left: 0; top: 140px; width: 60px; height: 40px; z-index: 1; }}
.elg {{ display: block; width: 120px; height: 120px; border-radius: 26%; box-shadow: 0 10px 24px rgba(16,17,17,.2); }}
#ph5 {{ flex-direction: column; gap: 14px; }}
#ph5 b {{ font: 600 30px Poppins !important; opacity: 0; }}
#elg5, #elg5b {{ opacity: 0; }}
#elg5b {{ position: absolute; left: 18px; top: 18px; width: 72px; height: 72px; }}
#els5 {{ display: flex; align-items: center; justify-content: center; gap: 10px; opacity: 0; }}
#els5 img {{ width: 30px; height: 30px; border-radius: 8px; box-shadow: none; }}
.rc em {{ position: absolute; left: 18px; top: 18px; font: 700 24px Poppins; font-style: normal; letter-spacing: 3px; color: {INK}; }}
#sh3 {{ left: 350px; top: 1392px; font-size: 26px; padding: 8px 22px; }}
#sn3 {{ left: 610px; top: 1170px; }}
/* S4 */
.vc {{ position: absolute; width: 230px; height: 410px; border-radius: 30px; overflow: hidden; opacity: 0;
  background: linear-gradient(160deg, #6b74ff 0%, #b95cff 55%, #ff7a9a 100%); border: 3px solid rgba(255,255,255,.6); box-shadow: 0 20px 44px rgba(90,60,160,.25); }}
.vc .play {{ left: 90px; top: 170px; border-left-color: rgba(255,255,255,.9); }}
.vc em {{ position: absolute; left: 18px; top: 66px; font-size: 21px !important; font: 700 24px Poppins; font-style: normal; color: #fff; }}
#og4 {{ left: 215px; top: 790px; }}
#cpy4 em {{ top: 20px; }}
#pit4 {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1240px; overflow: hidden; }}
#cpy4 {{ left: 660px; top: 790px; overflow: visible; }}
#ru4 {{ left: -16px; top: 250px; font-size: 62px; padding: 4px 18px 0; }}
#cp4l {{ left: 425px; top: 655px; font-size: 24px; padding: 8px 20px; }}
#gnd4 {{ position: absolute; left: 90px; top: 1238px; width: 900px; height: 8px; border-radius: 4px; background: {INK}; transform-origin: 0 50%; }}
.dirt {{ position: absolute; left: 790px; top: 1220px; width: 22px; height: 22px; border-radius: 50%; background: #8a7f7a; opacity: 0; }}
#rch4 {{ position: absolute; left: 620px; top: 1300px; width: 320px; opacity: 0; }}
#rch1 {{ position: absolute; left: 380px; top: 1430px; width: 320px; opacity: 0; }}
#rch4 small, #rch1 small {{ font: 600 22px Poppins; letter-spacing: 4px; color: {GREY}; }}
#rch4 .bar, #rch1 .bar {{ margin-top: 10px; height: 26px; border-radius: 13px; background: rgba(16,17,17,.08); overflow: hidden; }}
#rb1, #rb4 {{ display: block; height: 100%; background: {LIME}; transform-origin: 0 50%; }}
/* S5 */
#ph5 {{ position: absolute; left: 450px; top: 700px; width: 180px; height: 340px; border: 8px solid {INK}; border-radius: 34px; background: #fff; opacity: 0; z-index: 3;
  display: flex; align-items: center; justify-content: center; }}
#ph5 i {{ position: absolute; left: 60px; top: 10px; width: 44px; height: 8px; border-radius: 4px; background: {INK}; }}
#ph5 b {{ font: 56px Bebas; color: {INK}; }}
#lap {{ position: absolute; left: 190px; top: 680px; width: 700px; height: 470px; perspective: 1200px; opacity: 0; }}
#lid {{ position: absolute; left: 60px; top: 0; width: 580px; height: 380px; border: 8px solid {INK}; border-radius: 22px; transform-origin: 50% 100%; background: {INK}; }}
#scr5 {{ position: absolute; inset: 14px; border-radius: 10px; background: #fff; opacity: 0; overflow: hidden; }}
#pv5 {{ position: absolute; left: 150px; top: 18px; width: 230px; height: 118px; border-radius: 10px; background: linear-gradient(160deg, #6b74ff, #ff7a9a); }}
#pv5 .play {{ left: 98px; top: 34px; border-left: 34px solid rgba(255,255,255,.9); border-top-width: 24px; border-bottom-width: 24px; }}
.trk {{ position: absolute; height: 30px; border-radius: 8px; transform-origin: 0 50%; display: block; }}
#phd5 {{ position: absolute; left: 30px; top: 140px; width: 4px; height: 150px; background: {INK}; display: block; }}
#scr5 small {{ position: absolute; left: 0; right: 0; bottom: 10px; text-align: center; font: 600 20px Poppins; letter-spacing: 6px; color: {GREY}; }}
#base {{ position: absolute; left: 0; top: 380px; width: 700px; height: 34px; background: {INK}; border-radius: 6px 6px 30px 30px; display: block; }}
#mac5 {{ left: 400px; top: 1210px; }}
/* S6 */
#ph6 {{ position: absolute; left: 200px; top: 650px; width: 620px; height: 380px; border-radius: 26px; overflow: hidden; opacity: 0; border: 3px solid {LINE}; box-shadow: 0 20px 44px rgba(120,60,80,.16); }}
#phi {{ position: absolute; inset: 0; background: url(assets/img/d01_ai_photo.png) center/cover, linear-gradient(170deg, #f2b47a 0%, #e07a5a 40%, #6a3e5e 70%, #2a2440 100%); }}
#scan6 {{ position: absolute; left: 0; right: 0; top: -20px; height: 20px; background: {LIME}; box-shadow: 0 0 30px 10px rgba(204,251,121,.7); opacity: 0; display: block; }}
#phc {{ position: absolute; left: 18px; bottom: 14px; font: 600 22px Poppins; letter-spacing: 3px; color: rgba(255,255,255,.85); }}
#slot6 {{ position: absolute; right: 18px; top: 18px; font: 700 24px Poppins; color: #fff; border: 4px dashed #fff; border-radius: 30px; padding: 6px 20px; opacity: 0; }}
#ail6 {{ left: 640px; top: 652px; font-size: 30px; padding: 10px 24px; z-index: 5; }}
#gr6 {{ position: absolute; left: 160px; top: 1080px; width: 760px; height: 220px; }}
.gl {{ font: 600 22px Poppins; fill: {GREY}; letter-spacing: 4px; }}
#nr6 {{ left: 250px; top: 1120px; }}
/* S7 */
#cmt7 {{ position: absolute; left: 0; right: 0; top: 470px; text-align: center; font: 600 44px Poppins; letter-spacing: 10px; color: {INK}; opacity: 0; }}
#box7 {{ position: absolute; left: 190px; top: 550px; width: 700px; height: 300px; border: 6px solid {PINK}; border-radius: 30px; display: flex; align-items: center; justify-content: center; opacity: 0;
  background: #fff; box-shadow: 0 24px 60px rgba(253,11,104,.16); }}
#box7 b {{ font: 260px Bebas; color: {PINK}; line-height: 1; padding-top: 24px; }}
#box7 span {{ display: inline-block; opacity: 0; }}
#crt7 {{ position: absolute; left: 112px; top: 70px; width: 8px; height: 160px; background: {INK}; border-radius: 4px; display: block; }}
#bub7 {{ position: absolute; left: 830px; top: 510px; width: 96px; height: 80px; background: {INK}; border-radius: 26px; opacity: 0; z-index: 3; }}
#bub7 i {{ position: absolute; left: 18px; bottom: -18px; width: 0; height: 0; border-top: 22px solid {INK}; border-right: 26px solid transparent; }}
#dm7 {{ left: 170px; top: 890px; width: 740px; padding: 22px 34px 24px; }}
#dm7 p {{ font: 600 34px Poppins; color: {INK}; margin: 6px 0 14px; }}
#pdf7 {{ position: relative; display: inline-block; font-size: 26px; padding: 10px 24px; }}
#nx7 {{ position: absolute; left: 64px; right: 140px; top: 1446px; text-align: center; font: 400 30px Poppins; color: {GREY}; opacity: 0; padding-left: 76px; }}

.fl {{ position: absolute; display: block; }}
.wp {{ position: absolute; left: -1600px; top: -300px; width: 1300px; height: 2600px; background: {LIME}; transform: skewX(-14deg); z-index: 28; display: block; }}
.wp.pk {{ width: 220px; left: -520px; background: {PINK}; }}
.hrt {{ position: absolute; opacity: 0; z-index: 24; display: block;
  background: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 22'><path d='M12 21s-9-5.6-9-12A5 5 0 0 1 12 5a5 5 0 0 1 9 4c0 6.4-9 12-9 12z' fill='%23FD0B68'/></svg>") center/contain no-repeat; }}
.rng {{ position: absolute; border: 6px solid {PINK}; border-radius: 50%; opacity: 0; z-index: 3; display: block; }}
.chv {{ position: absolute; width: 40px; height: 40px; opacity: 0; z-index: 7; display: block; }}
.chv b {{ position: absolute; inset: 6px; border: solid {PINK}; border-width: 0 9px 9px 0; display: block; }}
#rays1 {{ position: absolute; left: -160px; top: -40px; width: 1400px; height: 1400px; border-radius: 50%; opacity: 0;
  background: repeating-conic-gradient(rgba(204,251,121,.85) 0deg 7deg, rgba(204,251,121,0) 7deg 22deg);
  -webkit-mask-image: radial-gradient(circle, #000 0%, #000 28%, transparent 62%); mask-image: radial-gradient(circle, #000 0%, #000 28%, transparent 62%); }}
#crt2 {{ position: absolute; left: 470px; top: 60px; width: 4px; height: 34px; background: {PINK}; display: block; opacity: 0; }}
.ck {{ position: absolute; left: 680px; width: 42px; height: 42px; border-radius: 50%; background: {LIME}; opacity: 0; z-index: 4; display: block; }}
.ck:after {{ content: ""; position: absolute; left: 15px; top: 7px; width: 10px; height: 20px; border: solid {INK}; border-width: 0 5px 5px 0; transform: rotate(45deg); }}
#orig4 {{ left: 16px; top: 18px; font-size: 20px; padding: 6px 16px; }}
#cur5 {{ position: absolute; left: 160px; top: 150px; width: 0; height: 0; border-left: 16px solid transparent; border-right: 16px solid transparent; border-bottom: 40px solid {INK};
  transform: rotate(-30deg); display: block; opacity: 0; z-index: 5; }}
#shm6 {{ position: absolute; left: 0; top: -100px; width: 140px; height: 600px; background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.55), rgba(255,255,255,0)); transform: rotate(18deg); display: block; }}
#glw7 {{ position: absolute; left: 190px; top: 550px; width: 700px; height: 300px; border-radius: 30px; border: 8px solid {PINK}; opacity: 0; display: block; }}
#bdg7 {{ position: absolute; right: -12px; top: -14px; width: 40px; height: 40px; border-radius: 50%; background: {PINK}; color: #fff; font: 700 24px Poppins; display: flex; align-items: center; justify-content: center; opacity: 0; }}

#toast1 {{ left: 290px; top: 276px; width: 500px; padding: 14px 24px; display: flex; align-items: center; gap: 18px; border-radius: 26px; z-index: 9; }}
#toast1 b {{ display: block; font: 700 28px Poppins; color: {INK}; }}
#toast1 small {{ font: 600 20px Poppins; letter-spacing: 4px; color: {PINK}; }}
.bell {{ position: relative; width: 52px; height: 52px; border-radius: 16px; background: {PINK}; display: block; transform-origin: 50% 20%; flex: none; }}
.bell:before {{ content: ""; position: absolute; left: 14px; top: 11px; width: 24px; height: 22px; border-radius: 12px 12px 4px 4px; background: #fff; }}
.bell:after {{ content: ""; position: absolute; left: 21px; top: 35px; width: 10px; height: 6px; border-radius: 0 0 5px 5px; background: #fff; }}
#avs1 {{ position: absolute; left: 0; width: 1080px; top: 1408px; display: flex; justify-content: center; gap: 18px; }}
.av {{ position: relative; width: 66px; height: 66px; border-radius: 50%; background: #fff; border: 3px solid {LINE}; opacity: 0; }}
.av i:nth-child(1) {{ position: absolute; left: 20px; top: 9px; width: 20px; height: 20px; border-radius: 50%; background: {GREY}; }}
.av i:nth-child(2) {{ position: absolute; left: 11px; top: 33px; width: 38px; height: 20px; border-radius: 20px 20px 6px 6px; background: {GREY}; }}
.av b {{ position: absolute; right: -10px; top: -12px; width: 30px; height: 30px; border-radius: 50%; background: {PINK}; color: #fff; font: 700 20px Poppins; display: flex; align-items: center; justify-content: center; opacity: 0; }}
.mini {{ display: inline-block; width: 22px; height: 22px; border-radius: 50%; background: {PINK}; margin-right: 10px; vertical-align: -4px; }}
#aib6 {{ left: 18px; top: 18px; font-size: 26px; padding: 6px 18px; }}
.cl {{ display: flex; align-items: center; gap: 14px; font: 600 28px Poppins; color: {INK}; margin: 0 0 12px; opacity: 0; }}
.cl i {{ position: relative; width: 34px; height: 34px; border-radius: 50%; background: {LIME}; display: block; opacity: 0; flex: none; }}
.cl i:after {{ content: ""; position: absolute; left: 12px; top: 6px; width: 8px; height: 16px; border: solid {INK}; border-width: 0 4px 4px 0; transform: rotate(45deg); }}
#cal7 {{ position: absolute; left: 465px; top: 1290px; width: 150px; height: 140px; border-radius: 22px; background: #fff; border: 3px solid {LINE}; overflow: hidden; opacity: 0;
  box-shadow: 0 14px 30px rgba(120,60,80,.12); text-align: center; transform-origin: 50% 0; }}
#cal7 small {{ display: block; background: {PINK}; color: #fff; font: 700 18px Poppins; letter-spacing: 3px; padding: 8px 0; }}
#cal7 b {{ display: block; font: 62px Bebas; color: {INK}; line-height: 1.3; }}
#grain {{ position: absolute; inset: -100px; background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>");
  opacity: .05; mix-blend-mode: multiply; pointer-events: none; z-index: 30; }}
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
T3 = {"S2": S2, "S3": S3, "S4": S4, "S5": S5, "S6": S6, "S7": S7, "DUR": DUR, "tlp": tlp, "t_rules": t_rules, "t_num": W("number"),
      "t5": t5, "t_changed": W("changed"), "t_five": W("five"), "t_kill": W("killing"),
      "pops": [t_pop0 + (t_pop1 - t_pop0) * k / 7 for k in range(8)], "tru": tru, "t_videos": W("videos"), "t_people": W("people's"),
      "tb": tb, "ted": ted, "tdk": tdk, "t_rs": t_rs, "t_check": W("checklist")}
T3 = {k: ([round(x, 3) for x in v] if isinstance(v, list) else round(v, 3)) for k, v in T3.items()}
GLYPHS = (P / "plan/glyphs.json").read_text()
# the DOM stand-ins the 3D layer replaces stay in the page (their timing hooks) but are not drawn
CSS += """
#big5, #loop .b5, #tiles, #rcl, #ph5, #lap, #og4, #cpy4, #box7 b, #crt7, #bub7 { visibility: hidden !important; }
/* client feedback, Dec 14: in the hook the caption is the only text; the rule 5 badge is icon-only */
#toast1, #yr1, #mm1, #rch1 small, #lkp b { display: none !important; }
#rch1 .bar { margin-top: 0; }
#lkp { padding: 10px 14px; gap: 0; }
#gl3d { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 26; pointer-events: none; transform-origin: 50% 50%; }
#gl3dfx { position: absolute; left: 220px; top: 600px; width: 640px; height: 640px; z-index: 28; pointer-events: none; }
"""

html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>RESET Day 1: 5 Instagram rules you missed 9x16</title>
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
  <canvas id="gl3dfx" width="640" height="640"></canvas>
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
