"""Creator Reset 2027, Day 4 of 20: "Instagram stopped judging reels one at a time" (keyword SERIES).

Script exactly as briefed (owner, Dec 17: no Creedom in the reel; Creedom goes in the SERIES PDF). Voice: the owner's
ElevenLabs Eryn recording, used as recorded (assets/vo/d04_vo.mp3).
Look: the Creators 100X look of Days 1-2 (warm off-white #FDF4F4, lime and pink corner glows, a drifting dot grid, ink
type, hot pink #FD0B68, lime #CCFB79 highlighter), with glass cards; no floating balls (owner, Dec 15); no series tag
(owner, Dec 15). The spoken words are the only headline (word by word). Fonts: Bebas Neue + Poppins.
3D (build/three_layer.js): the reel card that splits into a chain of three, and the SERIES keycaps.

Scenes (times follow plan/words.json; length = last word + 1.5 s):
  S1 hook   frame 0: one reel card under a magnifier (judged alone); "stopped": a no-sign stamps the magnifier away;
            "one at a time": the card splits into three cards and chain links click them together
  S2 proof  the quote card, word for word: "ranks sequences of Reels at a time" (Meta, Q3 2026 earnings call, Oct 21,
            Susan Li, CFO); the chain shrinks under it; "ranked in sequences": the three cards hop and a bracket groups them
  S3 tips   three glass rows build: POST IN PARTS (1/3 2/3 3/3), SAME COVER (three identical covers), NAME THE NEXT
            ONE (an end card reading NEXT: DAY 5, an arrow to the next card)
  S4        "like this series": the camera pulls back to a grid of 20 day tiles, days 1-3 posted, day 4 lit, day 5 next
  S5 take   "Meta didn't share details": a redacted card, NOT SHARED stamp; MY TAKE sticker; a reel ends on
            UP NEXT: PART 2, a tap, the next part slides in
  S6 CTA    COMMENT + SERIES keycaps (3D) in a box that pulses once, a comment bubble, the DM line, DAY 5 tomorrow
  loop      the last beat turns back into the frame-0 card and headline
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
GRAD = "linear-gradient(160deg, #7B3FF2 0%, #D93BE0 45%, #FD0B68 75%, #FF8A5C 100%)"

SCRIPT_RAW = ("Instagram stopped judging | your reels one at a time. | Meta said it in October. | "
              "Reels are ranked in sequences. | So post in parts. | Use the same cover every time. | End each reel | "
              "by naming the next one, | like this series. | Meta didn't share details, | but a series gives people | "
              "a reason to watch the next one. | Comment SERIES for my cover template.").split()
SCRIPT, BREAK = [], set()
for tok in SCRIPT_RAW:
    if tok == "|":
        BREAK.add(len(SCRIPT))
    else:
        SCRIPT.append(tok)
assert len(SCRIPT) == len(WORDS), (len(SCRIPT), len(WORDS))
DUR = round(WORDS[-1]["e"] + 1.5, 2)
KEY = {"judging", "october", "sequences", "parts", "cover", "series", "details", "reason"}


def norm(w):
    return w.lower().strip(',.!?:"').replace("’", "'")


def W(word, nth=0):
    hits = [WORDS[i]["s"] for i, w in enumerate(SCRIPT) if norm(w) == word.lower()]
    return hits[nth]


def WE(word, nth=0):
    hits = [WORDS[i]["e"] for i, w in enumerate(SCRIPT) if norm(w) == word.lower()]
    return hits[nth]


S2, S3, S4 = W("meta") - 0.08, W("so") - 0.08, W("like") - 0.1
S5, S6 = W("meta", 1) - 0.08, W("comment") - 0.08

TL, SFX, EARLY = [], [], {}
H = []
OVER = []
SPK = [0]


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
    to(sel, {"scale": s}, {"scale": 1}, t, 0.3, "power2.out", pre=False)


def shake(t, amp=4, dur=0.24):
    for k in range(8):
        a = amp * (1 - k / 8)
        st("#cam", {"x": round(a * math.sin(k * 2.4), 1), "y": round(a * math.cos(k * 1.9), 1)}, t + k * dur / 8)
    st("#cam", {"x": 0, "y": 0}, t + dur)


def scene(id_, html, t0, t1, first=False):
    H.append(f'<div class="sc" id="{id_}"{" style=\"opacity:1\"" if first else ""}>{html}</div>')
    if not first:
        to(f"#{id_}", {"opacity": 0, "y": 70, "scale": 0.97}, {"opacity": 1, "y": 0, "scale": 1}, t0, 0.34, "power3.out")
        sfx("swish", t0 - 0.06, -16)
    if t1 < DUR:
        to(f"#{id_}", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -60}, t1 - 0.16, 0.16, "power2.in", pre=False)
        hide(f"#{id_}", t1)


def sparkle(t, x, y, n=7, r=130, col=PINK):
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


def ring(id_, x, y, size, t, col=PINK, d=0.6):
    H.append(f'<i class="rng" id="{id_}" style="left:{x - size // 2}px;top:{y - size // 2}px;width:{size}px;height:{size}px;border-color:{col}"></i>')
    to(f"#{id_}", {"opacity": 0.9, "scale": 0.25}, {"opacity": 0, "scale": 1.5}, t, d, "power2.out", pre=False)


def bob(sel, t0, t1, amp=8, per=1.2, prop="y"):
    n = int((t1 - t0) / (per / 2))
    if n >= 2:
        to(sel, {prop: 0}, {prop: -amp}, t0, per / 2, "sine.inOut", pre=False, rep=n - 1)


def chev(id_, x, y, rot, t0, t1, axis="y", amp=16, col=PINK):
    H.append(f'<i class="chv" id="{id_}" style="left:{x}px;top:{y}px"><b style="transform:rotate({rot}deg);border-color:{col}"></b></i>')
    to(f"#{id_}", {"opacity": 0, "scale": 0.4}, {"opacity": 1, "scale": 1}, t0, 0.2, "back.out(2)")
    n = int((t1 - t0 - 0.2) / 0.22)
    if n >= 2:
        to(f"#{id_}", {axis: 0}, {axis: amp}, t0 + 0.2, 0.22, "sine.inOut", pre=False, rep=n - 1)
    to(f"#{id_}", {"opacity": 1}, {"opacity": 0}, max(t1 - 0.15, t0 + 0.4), 0.15, "power2.in", pre=False)


def cursor(id_, x, y, t, fx=160, fy=200):
    """A tap cursor that glides in to (x, y) and taps at t."""
    H.append(f'<div class="cur" id="{id_}" style="left:{x - 32}px;top:{y - 32}px"><i></i></div>')
    to(f"#{id_}", {"opacity": 0, "x": fx, "y": fy}, {"opacity": 1, "x": 0, "y": 0}, t - 0.45, 0.4, "power3.out")
    to(f"#{id_} i", {"opacity": 0.8, "scale": 0.3}, {"opacity": 0, "scale": 2.2}, t, 0.4, "power2.out")
    to(f"#{id_}", {"scale": 1}, {"scale": 0.85}, t - 0.04, 0.08, "power2.in", pre=False)
    to(f"#{id_}", {"scale": 0.85}, {"scale": 1}, t + 0.04, 0.15, "power2.out", pre=False)
    to(f"#{id_}", {"opacity": 1}, {"opacity": 0}, t + 0.45, 0.2, "power2.out", pre=False)


def reel(cls_="", inner="", style=""):
    """A small reel thumbnail (our gradient, a play button)."""
    return f'<div class="rl {cls_}" style="{style}"><i class="tpl"></i>{inner}</div>'


# ================================================================== S1 hook: judged alone -> one at a time
t_st, t_jd, t_one, t_at, t_tm = W("stopped"), W("judging"), W("one"), W("at"), W("time")
OVER.append('<div id="lens"><svg viewBox="0 0 200 200" width="200" height="200"><circle cx="82" cy="82" r="62" fill="rgba(255,255,255,.35)" '
      f'stroke="{INK}" stroke-width="16"/><path d="M128 128 L182 182" stroke="{INK}" stroke-width="26" stroke-linecap="round"/>'
      '<path d="M50 62 Q62 44 84 42" stroke="#fff" stroke-width="9" fill="none" stroke-linecap="round"/></svg>'
      '<div id="score"><small>RATED</small><b>1 REEL</b></div></div>'
      f'<svg id="nos" viewBox="0 0 200 200" width="240" height="240"><circle cx="100" cy="100" r="80" fill="none" stroke="{PINK}" stroke-width="22"/>'
      f'<path d="M44 44 L156 156" stroke="{PINK}" stroke-width="22" stroke-linecap="round"/></svg>')
scene("s1", '<div id="seq1" class="pill ink">SEQUENCE</div>', 0, S2, first=True)
sfx("whoosh_hit", 0, -4); sfx("pop", 0.05, -10)
# frame 0: the lens is already scanning the one card
to("#lens", {"x": -40, "y": 10}, {"x": 40, "y": -10}, 0, 0.19, "sine.inOut", pre=True, rep=1)
st("#score", {"opacity": 1}, 0)
to("#nos", {"opacity": 0, "scale": 1.8, "rotation": -30}, {"opacity": 1, "scale": 1, "rotation": 0}, t_st - 0.06, 0.2, "power4.in")
sfx("stamp", t_st + 0.12, 0); shake(t_st + 0.14, 6)
to("#lens", {"opacity": 1, "y": -10, "rotation": 0}, {"opacity": 0, "y": 700, "rotation": 50}, t_jd + 0.15, 0.55, "power2.in", pre=False)
to("#nos", {"opacity": 1, "y": 0, "rotation": 0}, {"opacity": 0, "y": 700, "rotation": 40}, t_jd + 0.2, 0.55, "power2.in", pre=False)
sfx("swish", t_one - 0.05, -6); sparkle(t_one + 0.2, 540, 720, n=9, r=320)
sfx("chain", t_at + 0.05, -2); sfx("chain", t_tm + 0.05, -2)
sparkle(t_at + 0.1, 395, 720, n=6, r=110); sparkle(t_tm + 0.1, 685, 720, n=6, r=110)
ring("rg1a", 395, 720, 240, t_at + 0.08); ring("rg1b", 685, 720, 240, t_tm + 0.08, LIME)
to("#seq1", {"opacity": 0, "scale": 0.4, "y": 30}, {"opacity": 1, "scale": 1, "y": 0}, WE("time") + 0.1, 0.3, "back.out(2)")
sfx("pop", WE("time") + 0.1, -6)

# ================================================================== S2 proof: the quote card, word for word
t_mt, t_oct, t_rk, t_sq = W("meta"), W("october"), W("ranked"), W("sequences")
scene("s2", '<div class="gl" id="qt"><b id="qm">&ldquo;</b>'
      '<p id="qtx">ranks <span id="qsq">sequences of Reels</span> at a time</p>'
      '<div id="qsrc"><i></i><div><b>Meta</b>, Q3 2026 earnings call<small>Susan Li, CFO</small></div></div></div>'
      '<div id="oct"><small>OCT</small><b>21</b></div>'
      f'<svg id="brk" viewBox="0 0 520 60" width="520" height="60"><path d="M6 6 L6 36 L514 36 L514 6 M260 36 L260 56" stroke="{PINK}" '
      'stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round" pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1"/></svg>'
      '<div id="rkt" class="pill pink">RANKED TOGETHER</div>', S2, S3)
to("#qt", {"opacity": 0, "x": -260, "rotation": -6}, {"opacity": 1, "x": 0, "rotation": 0}, t_mt - 0.02, 0.42, "back.out(1.4)")
sfx("slide", t_mt, -2)
to("#qm", {"opacity": 0, "scale": 0.3}, {"opacity": 1, "scale": 1}, t_mt + 0.25, 0.3, "back.out(2.5)")
to("#oct", {"opacity": 0, "rotationX": -90, "y": 30}, {"opacity": 1, "rotationX": 0, "y": 0}, t_oct - 0.05, 0.35, "back.out(1.8)")
sfx("pop", t_oct, -6); sparkle(t_oct + 0.1, 850, 640, n=6, r=110)
to("#qsq", {"backgroundSize": "0% 40%"}, {"backgroundSize": "100% 40%"}, t_sq, 0.3, "power2.out")
punch("#qt", t_sq, 1.03)
to("#brk path", {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, t_sq + 0.05, 0.4, "power2.inOut")
pop("#rkt", t_sq + 0.35, 0.3, 0.4); sfx("pop", t_sq + 0.35, -4)
for k in range(3):
    sfx("key", t_rk + 0.1 * k, -4)
bob("#oct", t_oct + 0.4, S3, 6, 0.8)

# ================================================================== S3 tips: three glass rows
t_post, t_parts, t_use, t_same, t_every = W("post"), W("parts"), W("use"), W("same"), W("every")
t_end, t_nam, t_nx = W("end"), W("naming"), W("next")
ROWS = [(t_post - 0.05, "POST IN", "PARTS"), (t_use - 0.05, "SAME", "COVER"), (t_end - 0.05, "NAME THE", "NEXT ONE")]
parts = "".join(reel("p3", f'<b class="pt">{k + 1}/3</b>', f"left:{k * 108}px") for k in range(3))
covers = "".join(f'<div class="cv" id="cv{k}" style="left:{k * 106}px"><b>5 HOOK<br>RULES</b><small>PART {k + 1}</small></div>' for k in range(3))
nexts = (reel("n3", '<div id="endc"><small>NEXT</small><b>DAY 5</b></div>', "left:0") +
         f'<svg id="arw" viewBox="0 0 120 60" width="120" height="60"><path d="M6 30 L100 30 M76 8 L104 30 L76 52" stroke="{PINK}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
         '<div class="rl ghost" id="nxt3" style="left:226px"><b>?</b></div>')
rows = ""
for k, (t0, a, b) in enumerate(ROWS):
    vis = (parts, covers, nexts)[k]
    rows += (f'<div class="gl row" id="row{k}" style="top:{640 + k * 268}px"><div class="vis" id="vis{k}">{vis}</div>'
             f'<div class="lab"><small>TIP {k + 1}</small><b>{a}<br><span>{b}</span></b></div></div>')
scene("s3", rows + '<i class="chk" id="ck1"></i>', S3, S4)
for k, (t0, a, b) in enumerate(ROWS):
    to(f"#row{k}", {"opacity": 0, "x": 300}, {"opacity": 1, "x": 0}, t0, 0.36, "back.out(1.3)")
    sfx("pop", t0 + 0.05, -6)
    st(f"#row{k}", {"borderColor": PINK}, t0)
    if k:
        st(f"#row{k - 1}", {"borderColor": "rgba(255,255,255,.9)"}, t0)
        to(f"#row{k - 1}", {"opacity": 1}, {"opacity": 0.62}, t0, 0.25, "power2.out", pre=False)
# row 0: the parts arrive one by one
for k in range(3):
    tk = t_parts - 0.25 + 0.14 * k
    to(f"#vis0 .rl:nth-child({k + 1})", {"opacity": 0, "y": 80, "rotation": -10}, {"opacity": 1, "y": 0, "rotation": 0}, tk, 0.3, "back.out(1.8)")
    sfx("key", tk + 0.05, -4)
# row 1: three covers drop into a stack, then fan out identical
for k in range(3):
    to(f"#cv{k}", {"opacity": 0, "x": -k * 106, "y": -90, "rotation": (k - 1) * 8}, {"opacity": 1, "x": -k * 106 + k * 8, "y": k * 6, "rotation": (k - 1) * 4},
       t_use + 0.1 + 0.12 * k, 0.28, "back.out(1.6)")
    sfx("slide", t_use + 0.1 + 0.12 * k, -6)
    to(f"#cv{k}", {"x": -k * 106 + k * 8, "y": k * 6, "rotation": (k - 1) * 4}, {"x": 0, "y": 0, "rotation": 0}, t_every - 0.1 + 0.06 * k, 0.35, "back.out(1.5)", pre=False)
pop("#ck1", t_every + 0.4, 0.3, 0.3); sfx("pop", t_every + 0.4, -6)
# row 2: the end card says NEXT: DAY 5, an arrow runs to the next card
pop("#vis2 .n3", t_end + 0.15, 0.3, 0.6)
to("#endc", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0}, t_nam - 0.05, 0.3, "back.out(2)")
to("#arw", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0}, t_nx - 0.1, 0.25, "power3.out")
to("#arw", {"x": 0}, {"x": 14}, t_nx + 0.2, 0.22, "sine.inOut", pre=False, rep=3)
to("#nxt3", {"opacity": 0, "scale": 0.6}, {"opacity": 1, "scale": 1}, t_nx + 0.05, 0.3, "back.out(2)")
sfx("swish", t_nx - 0.1, -6); sfx("pop", t_nx + 0.1, -4)

# ================================================================== S4 "like this series": pull back to the 20-day grid
t_ser = W("series")
tiles = ""
for d in range(20):
    c, r = d % 5, d // 5
    cls_ = "done" if d < 3 else ("now" if d == 3 else ("nx" if d == 4 else ""))
    lab = "POSTED" if d < 3 else ("TODAY" if d == 3 else ("NEXT" if d == 4 else ""))
    tiles += (f'<div class="tile {cls_}" id="tl{d}" style="left:{c * 170}px;top:{r * 206}px"><small>DAY</small>'
              f'<b>{d + 1:02d}</b>{f"<em>{lab}</em>" if lab else ""}</div>')
scene("s4", f'<div id="gwrap"><div id="grd">{tiles}</div></div>', S4, S5)
# the camera pulls back: the grid starts close on day 4 and zooms out (scale 2.4 -> 1)
to("#grd", {"scale": 2.6, "x": 260, "y": 260}, {"scale": 1, "x": 0, "y": 0}, S4, 0.7, "expo.out")
sfx("zoom", S4 - 0.05, -2)
punch("#tl3", t_ser, 1.12); sparkle(t_ser + 0.05, 120 + 3 * 170 + 75 - 0 + 0, 640 + 95, n=7, r=140)
to("#tl3", {"boxShadow": "0 0 0 0 rgba(253,11,104,.6)"}, {"boxShadow": "0 0 0 26px rgba(253,11,104,0)"}, t_ser + 0.05, 0.6, "power2.out", pre=False)
sfx("pop", t_ser, -4)

# ================================================================== S5 the honest take
t_mt2, t_det, t_but, t_rsn, t_wch, t_nx2 = W("meta", 1), W("details"), W("but"), W("reason"), W("watch"), W("next", 1)
scene("s5", '<div class="gl" id="doc"><small>HOW IT WORKS FOR CREATORS</small>'
      + "".join(f'<i class="red" style="width:{w}px"></i>' for w in (560, 470, 600, 380)) +
      '<div id="nsh">NOT SHARED</div></div>'
      '<div id="take">MY TAKE</div>'
      '<div id="ph5"><div id="scr5"><div id="pa1" class="pg"><i class="tpl"></i><b>PART 1</b></div>'
      '<div id="pa2" class="pg two"><i class="tpl"></i><b>PART 2</b></div>'
      '<div id="upn"><small>UP NEXT</small><b>PART 2</b><i></i></div>'
      '<div id="bar5"><u id="barf"></u></div></div></div>', S5, S6)
to("#doc", {"opacity": 0, "y": 90, "rotation": 3}, {"opacity": 1, "y": 0, "rotation": 0}, t_mt2 - 0.02, 0.36, "back.out(1.4)")
for k in range(4):
    to(f"#doc .red:nth-of-type({k + 1})", {"scaleX": 0}, {"scaleX": 1}, t_mt2 + 0.15 + 0.12 * k, 0.25, "power3.out")
to("#nsh", {"opacity": 0, "scale": 1.8, "rotation": -18}, {"opacity": 1, "scale": 1, "rotation": -8}, t_det - 0.05, 0.2, "power4.in")
sfx("stamp", t_det + 0.1, 0); shake(t_det + 0.12, 5)
to("#doc", {"opacity": 1, "scale": 1, "y": 0}, {"opacity": 0, "scale": 0.8, "y": -80}, t_but - 0.12, 0.25, "power2.in", pre=False)
to("#take", {"opacity": 0, "scale": 1.7, "rotation": -18}, {"opacity": 1, "scale": 1, "rotation": -6}, t_but - 0.04, 0.2, "power4.in")
sfx("sticker", t_but + 0.1, 2); shake(t_but + 0.12, 4)
to("#ph5", {"opacity": 0, "y": 200, "rotation": 4}, {"opacity": 1, "y": 0, "rotation": 0}, t_but + 0.05, 0.42, "back.out(1.4)")
to("#barf", {"scaleX": 0}, {"scaleX": 1}, t_but + 0.3, t_rsn - t_but - 0.3, "none")
to("#upn", {"opacity": 0, "y": 120}, {"opacity": 1, "y": 0}, t_rsn - 0.05, 0.32, "back.out(1.6)")
sfx("pop", t_rsn, -4)
cursor("cur5", 540, 1290, t_wch + 0.05, 180, 160)
sfx("key", t_wch + 0.05, 0)
punch("#upn", t_wch + 0.05, 1.1)
to("#pa1", {"y": 0}, {"y": -720}, t_nx2 - 0.12, 0.38, "power3.inOut", pre=False)
to("#pa2", {"y": 720}, {"y": 0}, t_nx2 - 0.12, 0.38, "power3.inOut")
to("#upn", {"opacity": 1}, {"opacity": 0}, t_nx2 - 0.12, 0.15, "power2.out", pre=False)
st("#barf", {"scaleX": 0}, t_nx2 + 0.2)
to("#barf", {"scaleX": 0}, {"scaleX": 0.35}, t_nx2 + 0.25, S6 - t_nx2 - 0.3, "none", pre=False)
sfx("swish", t_nx2 - 0.12, -4); sparkle(t_nx2 + 0.25, 540, 1050, n=8, r=260)

# ================================================================== S6 end card: COMMENT SERIES, the DM, day 5 tomorrow
t_cm, t_sr, t_cov = W("comment"), W("series", 2), W("cover", 1)
scene("s6", '<div id="cmt6">COMMENT</div><i id="box6"></i>'
      '<div class="gl" id="dm6"><small>DM · NOW</small><p>I\'ll DM you my cover template</p>'
      '<div class="pill ink" id="tpl6">SERIES COVER · TEMPLATE</div></div>'
      '<div id="cal6"><small>TOMORROW</small><b>DAY 5</b></div>'
      '<div id="nx6">An AI coach roasts my worst reel</div>', S6, DUR + 1)
enter("#cmt6", S6, 20, 0.25)
to("#box6", {"opacity": 0, "scale": 0.9}, {"opacity": 1, "scale": 1}, t_sr + 0.3, 0.25, "back.out(2)")
to("#box6", {"scale": 1}, {"scale": 1.06}, t_sr + 0.62, 0.18, "sine.inOut", pre=False, rep=1)
for i in range(6):
    sfx("key", t_sr - 0.12 + 0.06 * i, -4)
sfx("pop", t_sr + 0.4, 0); sparkle(t_sr + 0.45, 540, 700, n=10, r=380)
to("#dm6", {"opacity": 0, "y": 120, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1}, t_cov - 0.25, 0.4, "back.out(1.6)")
sfx("chime", t_cov - 0.2, -2)
pop("#tpl6", t_cov + 0.25, 0.3)
to("#cal6", {"opacity": 0, "rotationX": -90, "y": 40}, {"opacity": 1, "rotationX": 0, "y": 0}, WE("template") + 0.15, 0.4, "back.out(1.6)")
sfx("pop", WE("template") + 0.2, -8)
enter("#nx6", WE("template") + 0.4, 16, 0.3)

# ================================================================== camera push, wipes, loop
SCN = [("s1", 0, S2), ("s2", S2, S3), ("s3", S3, S4), ("s4", S4, S5), ("s5", S5, S6), ("s6", S6, DUR)]
for sid, a, b in SCN:
    t0 = a + (0.36 if a else 0)
    to(f"#{sid}", {"scale": 1}, {"scale": 1.04}, t0, max(0.5, b - t0), "sine.inOut", pre=(a == 0))
H.append('<i class="wp" id="wpA"></i><i class="wp pk" id="wpB"></i><i class="wp" id="wpC"></i><i class="wp pk" id="wpD"></i>')
to("#wpC", {"x": 0}, {"x": 3000}, S5 - 0.22, 0.44, "power2.inOut")
to("#wpD", {"x": 0}, {"x": 3000}, S5 - 0.16, 0.44, "power2.inOut")
to("#wpA", {"x": 0}, {"x": 3000}, S6 - 0.22, 0.44, "power2.inOut")
to("#wpB", {"x": 0}, {"x": 3000}, S6 - 0.16, 0.44, "power2.inOut")
sfx("swish", S5 - 0.2, -12)
# extras
chev("cv2a", 940, 1300, 180, t_sq + 0.5, S3, "x", -14)
bob("#seq1", WE("time") + 0.5, S2, 6, 0.6)
bob("#take", t_but + 0.4, S6, 5, 0.9)
bob("#cal6", WE("template") + 0.6, DUR - 0.45, 6, 0.8)

tlp = DUR - 0.42
H.append('<div class="hl hk" id="hlloop">' + " ".join(f'<span{" style=\"color:" + PINK + "\"" if w == "INSTAGRAM" else ""}>{w}</span>'
                                                      for w in ("INSTAGRAM", "STOPPED", "JUDGING")) + '</div>')
H.append('<i class="wp" id="wpE"></i><i class="wp pk" id="wpF"></i>')
to("#wpE", {"x": 0}, {"x": 3000}, tlp - 0.2, 0.44, "power2.inOut")
to("#wpF", {"x": 0}, {"x": 3000}, tlp - 0.14, 0.44, "power2.inOut")
hide("#s6", tlp); show("#hlloop", tlp)
st("#lens", {"opacity": 1, "x": -40, "y": 10, "rotation": 0}, tlp); to("#lens", {"scale": 0.6}, {"scale": 1}, tlp, 0.35, "back.out(2)", pre=False)
sfx("swish", tlp - 0.2, -14)

# ================================================================== the one text: spoken words as the headline


def disp(tok):
    w = tok.strip(",.!?:")
    return w.upper(), ("key" if norm(tok) in KEY else "")


caps, CAPT = [], []
cw = [(SCRIPT[i], WORDS[i]["s"], WORDS[i]["e"]) for i in range(len(WORDS)) if WORDS[i]["s"] < S6 - 0.05]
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
    caps.append(f'<div class="hl{" hk" if hook else ""}" id="{cid}"{" style=\"opacity:1\"" if n == 0 else ""}>' +
                " ".join(f'<span id="{cid}w{a}" class="{k}"{" style=\"color:" + PINK + "\"" if n == 0 and a == 0 else ""}>{t}</span>' for a, (t, k) in enumerate(words)) + "</div>")
    t0 = cw[ch[0]][1] - 0.04
    t1 = cw[ch[-1] + 1][1] - 0.04 if ch[-1] + 1 < len(cw) else min(S6 - 0.06, cw[ch[-1]][2] + 0.3)
    if n == 0:
        t0 = 0
    CAPT.append([cid, t0, t1])
    for a, i in enumerate(ch):
        we = cw[i + 1][1] if i + 1 < len(cw) else cw[i][2] + 0.25
        if n == 0:
            punch(f"#{cid}w{a}", max(0, cw[i][1] - 0.02), 1.06)
        else:
            to(f"#{cid}w{a}", {"opacity": 0, "y": 26, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1}, cw[i][1] - 0.03, 0.16, "back.out(2)")
        st(f"#{cid}w{a}", {"color": PINK}, cw[i][1]); st(f"#{cid}w{a}", {"color": INK}, we)
        if words[a][1] == "key":
            to(f"#{cid}w{a}", {"backgroundSize": "0% 38%"}, {"backgroundSize": "100% 38%"}, cw[i][1] + 0.05, 0.25, "power2.out")
# hook chunk 2 is long: it sits where chunk 1 was
for k, (cid, t0, t1) in enumerate(CAPT):
    if k + 1 < len(CAPT):
        t1 = min(t1, CAPT[k + 1][1] - 0.01)
    if k:
        show(f"#{cid}", t0)
    hide(f"#{cid}", min(t1, S6 - 0.06))
# frame 0: the first word is already pink
st("#hl0w0", {"color": PINK}, 0)

# ================================================================== living background
for k, (dx, dy, s) in enumerate(((90, 70, 1.15), (-80, 90, 0.9), (70, -80, 1.1), (-90, -60, 0.95))):
    to(f"#gw{k}", {"x": 0, "y": 0, "scale": 1}, {"x": dx, "y": dy, "scale": s}, 0, DUR / 2, "sine.inOut")
    to(f"#gw{k}", {"x": dx, "y": dy, "scale": s}, {"x": 0, "y": 0, "scale": 1}, DUR / 2, DUR / 2, "sine.inOut", pre=False)
to("#dots", {"y": 0}, {"y": -36 * round(DUR / 3)}, 0, DUR, "none")
for t in (S2, S3, S4, S5, S6):
    to("#glowall", {"opacity": 1.0}, {"opacity": 0.7}, t - 0.05, 0.12, "power2.out", pre=False)
    to("#glowall", {"opacity": 0.7}, {"opacity": 1.0}, t + 0.07, 0.5, "power2.out", pre=False)
for k in range(int(DUR * 12)):
    st("#grain", {"backgroundPosition": f"{random.Random(k).randint(0, 400)}px {random.Random(k + 99).randint(0, 400)}px"}, k / 12)

GLASS = ("background: linear-gradient(150deg, rgba(255,255,255,.78), rgba(255,255,255,.46)); backdrop-filter: blur(22px) saturate(1.5); "
         "-webkit-backdrop-filter: blur(22px) saturate(1.5); border: 2px solid rgba(255,255,255,.9); "
         "box-shadow: 0 30px 70px rgba(120,60,80,.16), inset 0 2px 0 rgba(255,255,255,.95), inset 0 -2px 0 rgba(16,17,17,.04);")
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
.gl {{ position: absolute; border-radius: 40px; {GLASS} opacity: 0; }}
.hl {{ position: absolute; left: 120px; right: 120px; top: 340px; text-align: center; font: 132px Bebas; line-height: .98;
  color: {INK}; opacity: 0; z-index: 15; }}
.hl.hk {{ top: 1150px; font-size: 128px; }}
.hl span {{ display: inline-block; padding: 0 6px; background: linear-gradient({LIME}, {LIME}) no-repeat 0 82% / 0% 38%; }}
#hlloop {{ opacity: 0; }}
.pill {{ position: absolute; font: 700 36px Poppins; border-radius: 40px; padding: 12px 30px; letter-spacing: 1px; opacity: 0; white-space: nowrap; z-index: 6; }}
.pill.lime {{ background: {LIME}; color: {INK}; }} .pill.pink {{ background: {PINK}; color: #fff; }} .pill.ink {{ background: {INK}; color: {LIME}; }}
.spk {{ position: absolute; opacity: 0; clip-path: polygon(50% 0, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0 50%, 38% 38%); z-index: 25; }}
.wp {{ position: absolute; left: -1600px; top: -300px; width: 1300px; height: 2600px; background: {LIME}; transform: skewX(-14deg); z-index: 28; display: block; }}
.wp.pk {{ width: 220px; left: -520px; background: {PINK}; }}
.rng {{ position: absolute; border: 6px solid {PINK}; border-radius: 50%; opacity: 0; z-index: 3; display: block; }}
.chv {{ position: absolute; width: 40px; height: 40px; opacity: 0; z-index: 7; display: block; }}
.chv b {{ position: absolute; inset: 6px; border: solid {PINK}; border-width: 0 9px 9px 0; display: block; }}
.cur {{ position: absolute; width: 64px; height: 64px; border-radius: 50%; background: rgba(16,17,17,.22); border: 4px solid {INK}; z-index: 12; opacity: 0; }}
.cur i {{ position: absolute; inset: -4px; border-radius: 50%; border: 4px solid {PINK}; opacity: 0; display: block; }}
.tpl {{ position: absolute; left: 50%; top: 44%; margin: -18px 0 0 -12px; width: 0; height: 0; border-left: 30px solid rgba(255,255,255,.95);
  border-top: 18px solid transparent; border-bottom: 18px solid transparent; display: block; }}
.rl {{ position: absolute; top: 0; width: 96px; height: 160px; border-radius: 16px; background: {GRAD}; border: 4px solid #fff;
  box-shadow: 0 12px 26px rgba(80,30,60,.22); overflow: hidden; }}
.rl .tpl {{ transform: scale(.7); }}
/* S1 */
#lens {{ position: absolute; left: 600px; top: 400px; width: 240px; height: 240px; z-index: 18; opacity: 1; }}
#lens svg {{ width: 240px; height: 240px; }}
#score {{ position: absolute; left: 170px; top: -30px; {GLASS} border-radius: 24px; padding: 10px 20px; text-align: center; opacity: 1; }}
#score small {{ display: block; font: 600 20px Poppins; letter-spacing: 4px; color: {GREY}; }}
#score b {{ display: block; font: 44px Bebas; color: {INK}; line-height: 1; white-space: nowrap; }}
#nos {{ position: absolute; left: 590px; top: 380px; z-index: 19; opacity: 0; }}
#seq1 {{ left: 352px; top: 960px; }}
/* S2 */
#qt {{ left: 120px; top: 660px; width: 840px; height: 500px; padding: 60px 60px 0 70px; }}
#qm {{ position: absolute; left: 40px; top: -50px; font: 260px Bebas; color: {PINK}; line-height: 1; opacity: 0; }}
#qtx {{ position: relative; font: 600 76px Poppins; line-height: 1.22; color: {INK}; margin-top: 46px; letter-spacing: -1px; }}
#qsq {{ background: linear-gradient({LIME}, {LIME}) no-repeat 0 86% / 0% 40%; }}
#qsrc {{ position: absolute; left: 70px; right: 60px; bottom: 44px; display: flex; align-items: center; gap: 18px; font: 400 28px Poppins; color: {GREY}; }}
#qsrc i {{ width: 54px; height: 6px; border-radius: 3px; background: {PINK}; display: block; flex: none; }}
#qsrc b {{ font-weight: 700; color: {INK}; }}
#qsrc small {{ display: block; font: 600 24px Poppins; color: {GREY}; letter-spacing: 1px; }}
#oct {{ position: absolute; left: 800px; top: 600px; width: 150px; height: 150px; border-radius: 24px; background: #fff; border: 3px solid {LINE}; overflow: hidden;
  box-shadow: 0 14px 30px rgba(120,60,80,.14); text-align: center; opacity: 0; transform-origin: 50% 0; z-index: 4; }}
#oct small {{ display: block; background: {PINK}; color: #fff; font: 700 22px Poppins; letter-spacing: 4px; padding: 8px 0; }}
#oct b {{ display: block; font: 82px Bebas; color: {INK}; line-height: 1.32; }}
#brk {{ position: absolute; left: 280px; top: 1418px; z-index: 16; }}
#rkt {{ left: 0; right: 0; margin: 0 auto; width: max-content; top: 1484px; font-size: 26px; padding: 8px 22px; z-index: 16; }}
/* S3 */
.row {{ left: 120px; width: 840px; height: 236px; border-radius: 36px; }}
.vis {{ position: absolute; left: 36px; top: 36px; width: 420px; height: 164px; }}
.lab {{ position: absolute; left: 470px; right: 24px; top: 0; bottom: 0; display: flex; flex-direction: column; justify-content: center; }}
.lab small {{ font: 600 22px Poppins; letter-spacing: 5px; color: {GREY}; }}
.lab b {{ font: 64px Bebas; line-height: .95; color: {INK}; }}
.lab b span {{ color: {PINK}; }}
.pt {{ position: absolute; left: 0; right: 0; bottom: 8px; text-align: center; font: 700 24px Poppins; color: #fff; }}
.cv {{ position: absolute; top: 0; width: 110px; height: 164px; border-radius: 16px; background: {INK}; border: 4px solid #fff; box-shadow: 0 12px 26px rgba(80,30,60,.25);
  text-align: center; padding-top: 30px; overflow: hidden; }}
.cv:before {{ content: ""; position: absolute; left: 0; right: 0; top: 0; height: 12px; background: {PINK}; }}
.cv b {{ display: block; font: 40px Bebas; line-height: .92; color: {LIME}; }}
.cv small {{ display: block; margin-top: 10px; font: 700 16px Poppins; letter-spacing: 2px; color: #fff; }}
.chk {{ position: absolute; left: 430px; top: 920px; width: 56px; height: 56px; border-radius: 50%; background: {LIME}; opacity: 0; z-index: 8; display: block; border: 4px solid #fff; }}
.chk:after {{ content: ""; position: absolute; left: 17px; top: 8px; width: 12px; height: 24px; border: solid {INK}; border-width: 0 6px 6px 0; transform: rotate(45deg); }}
#endc {{ position: absolute; left: 0; right: 0; bottom: 0; height: 76px; background: {INK}; text-align: center; padding-top: 6px; opacity: 0; }}
#endc small {{ display: block; font: 700 14px Poppins; letter-spacing: 3px; color: {LIME}; }}
#endc b {{ display: block; font: 38px Bebas; color: #fff; line-height: 1; }}
#arw {{ position: absolute; left: 104px; top: 52px; opacity: 0; }}
.rl.ghost {{ background: rgba(255,255,255,.4); border: 4px dashed {PINK}; box-shadow: none; text-align: center; opacity: 0; }}
.rl.ghost b {{ font: 90px Bebas; color: {PINK}; line-height: 160px; }}
/* S4 */
#gwrap {{ position: absolute; left: 120px; top: 640px; width: 840px; height: 830px; perspective: 1600px; }}
#grd {{ position: absolute; left: 0; top: 0; width: 840px; height: 830px; transform-origin: 340px 103px; }}
.tile {{ position: absolute; width: 154px; height: 190px; border-radius: 24px; {GLASS} text-align: center; padding-top: 22px; }}
.tile small {{ display: block; font: 600 18px Poppins; letter-spacing: 4px; color: {GREY}; }}
.tile b {{ display: block; font: 82px Bebas; line-height: 1; color: rgba(16,17,17,.35); }}
.tile em {{ position: absolute; left: 0; right: 0; bottom: 14px; font: normal 700 16px Poppins; letter-spacing: 2px; }}
.tile.done {{ background: {LIME}; border-color: {LIME}; }} .tile.done b {{ color: {INK}; }} .tile.done em {{ color: {INK}; }}
.tile.now {{ background: {PINK}; border-color: {PINK}; }} .tile.now b, .tile.now small, .tile.now em {{ color: #fff; }}
.tile.nx {{ border: 4px dashed {PINK}; }} .tile.nx b {{ color: {INK}; }} .tile.nx em {{ color: {PINK}; }}
/* S5 */
#doc {{ left: 150px; top: 680px; width: 780px; height: 400px; padding: 44px 52px; }}
#doc small {{ display: block; font: 600 24px Poppins; letter-spacing: 4px; color: {GREY}; margin-bottom: 30px; }}
.red {{ display: block; height: 34px; border-radius: 8px; background: {INK}; margin-bottom: 26px; transform-origin: 0 50%; }}
#nsh {{ position: absolute; left: 230px; top: 150px; font: 96px Bebas; letter-spacing: 3px; color: {PINK}; border: 9px solid {PINK}; border-radius: 22px;
  padding: 10px 30px 0; background: rgba(255,255,255,.85); opacity: 0; white-space: nowrap; }}
#take {{ position: absolute; left: 120px; top: 790px; font: 700 34px Poppins; letter-spacing: 6px; color: {INK}; background: {LIME}; border: 6px solid {INK};
  border-radius: 50px; padding: 12px 34px; opacity: 0; z-index: 9; box-shadow: 8px 8px 0 {INK}; white-space: nowrap; }}
#ph5 {{ position: absolute; left: 330px; top: 740px; width: 420px; height: 740px; border: 12px solid {INK}; border-radius: 56px; background: {INK};
  box-shadow: 0 30px 70px rgba(80,30,60,.24); opacity: 0; }}
#scr5 {{ position: absolute; inset: 0; border-radius: 44px; overflow: hidden; }}
.pg {{ position: absolute; inset: 0; background: {GRAD}; }}
.pg.two {{ background: linear-gradient(160deg, #FF8A5C 0%, #FD0B68 40%, #D93BE0 80%, #7B3FF2 100%); }}
.pg .tpl {{ transform: scale(1.6); top: 40%; }}
.pg b {{ position: absolute; left: 0; right: 0; top: 60%; text-align: center; font: 96px Bebas; color: #fff; }}
#upn {{ position: absolute; left: 26px; right: 26px; bottom: 56px; height: 120px; border-radius: 26px; background: rgba(255,255,255,.95); padding: 18px 24px; opacity: 0; }}
#upn small {{ display: block; font: 700 20px Poppins; letter-spacing: 4px; color: {PINK}; }}
#upn b {{ display: block; font: 56px Bebas; color: {INK}; line-height: 1; }}
#upn i {{ position: absolute; right: 24px; top: 30px; width: 60px; height: 60px; border-radius: 50%; background: {PINK}; display: block; }}
#upn i:after {{ content: ""; position: absolute; left: 22px; top: 16px; border-left: 22px solid #fff; border-top: 14px solid transparent; border-bottom: 14px solid transparent; }}
#bar5 {{ position: absolute; left: 0; right: 0; bottom: 0; height: 12px; background: rgba(255,255,255,.35); }}
#barf {{ position: absolute; inset: 0; background: #fff; transform-origin: 0 50%; display: block; }}
/* S6 */
#cmt6 {{ position: absolute; left: 0; right: 0; top: 540px; text-align: center; font: 600 44px Poppins; letter-spacing: 10px; color: {INK}; opacity: 0; }}
#box6 {{ position: absolute; left: 130px; top: 612px; width: 820px; height: 190px; border-radius: 34px; border: 8px solid {PINK}; opacity: 0; display: block; }}
#dm6 {{ left: 170px; top: 880px; width: 740px; padding: 24px 34px 28px; }}
#dm6 small {{ font: 600 24px Poppins; letter-spacing: 5px; color: {GREY}; }}
#dm6 p {{ font: 600 40px Poppins; color: {INK}; margin: 6px 0 18px; line-height: 1.2; }}
#tpl6 {{ position: relative; display: inline-block; font-size: 26px; padding: 10px 24px; }}
#cal6 {{ position: absolute; left: 465px; top: 1170px; width: 150px; height: 140px; border-radius: 22px; background: #fff; border: 3px solid {LINE}; overflow: hidden; opacity: 0;
  box-shadow: 0 14px 30px rgba(120,60,80,.12); text-align: center; transform-origin: 50% 0; }}
#cal6 small {{ display: block; background: {PINK}; color: #fff; font: 700 18px Poppins; letter-spacing: 3px; padding: 8px 0; }}
#cal6 b {{ display: block; font: 62px Bebas; color: {INK}; line-height: 1.3; }}
#nx6 {{ position: absolute; left: 120px; right: 120px; top: 1330px; text-align: center; font: 400 32px Poppins; color: {GREY}; opacity: 0; }}
#grain {{ position: absolute; inset: -100px; background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>");
  opacity: .05; mix-blend-mode: multiply; pointer-events: none; z-index: 30; }}
#gl3d {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 14; pointer-events: none; transform-origin: 50% 50%; }}
"""

GLOWS = ('<div id="glowall">'
         '<i class="glo" id="gw0" style="left:-330px;top:-300px;background:radial-gradient(circle,rgba(206,251,143,.75),rgba(206,251,143,0) 68%)"></i>'
         '<i class="glo" id="gw1" style="right:-360px;top:-260px;background:radial-gradient(circle,rgba(254,112,179,.5),rgba(254,112,179,0) 68%)"></i>'
         '<i class="glo" id="gw2" style="left:-360px;bottom:-300px;background:radial-gradient(circle,rgba(254,112,179,.45),rgba(254,112,179,0) 68%)"></i>'
         '<i class="glo" id="gw3" style="right:-330px;bottom:-330px;background:radial-gradient(circle,rgba(206,251,143,.7),rgba(206,251,143,0) 68%)"></i>'
         '</div><div id="dots"></div>')

T3 = {"S2": S2, "S3": S3, "S6": S6, "DUR": DUR, "tlp": tlp, "t_st": t_st, "t_jd": t_jd, "t_one": t_one, "t_at": t_at,
      "t_tm": t_tm, "t_rk": t_rk, "t_sq": t_sq, "t_sr": t_sr, "t_cm": t_cm}
T3 = {k: round(v, 3) for k, v in T3.items()}
GLYPHS = (P / "plan/glyphs.json").read_text()

html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>RESET Day 4: Instagram stopped judging reels one at a time 9x16</title>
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
print(f"index.html: {len(TL)} entries, {len(SFX)} sfx, DUR {DUR}, scenes at {[round(x, 2) for x in (S2, S3, S4, S5, S6)]}, {len(CAPT)} headline chunks")
