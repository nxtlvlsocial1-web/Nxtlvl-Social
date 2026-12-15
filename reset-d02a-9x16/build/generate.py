"""Creator Reset 2027, Day 2 of 20, CONCEPT A: "Your 2026 Instagram Wrapped, from Creedom" in Creedom's own UI look.

The real flow, shown as motion graphics: you type "Send my 2026 Wrapped" into Creedom's chat, Cree works through
its status steps (checking your numbers, looking up your reels, laying it out), and the Wrapped comes back as cards.
Look: Creedom's light warm-grey app UI pushed into glass (frosted translucent cards over drifting glass slabs,
chips and rings with light sheens, CSS 3D depth); Creedom accents (logo gradient #E240C7 -> #E16972 -> #E38569, Cree pink #F343A2),
near-black #1A1020 type, Poppins in the UI, Bebas Neue for the spoken headline (the series' system); Cree from the
approved poses only (never redrawn or recoloured). 3D layer (build/three_layer.js): the hook gift, WRAPPED keycaps.

Scenes (times follow plan/words.json; length = last word + 1.5 s):
  s1 hook     a wrapped gift (theirs); "Instagram doesn't" -> the lid pops, the box is empty and deflates;
              "ask Creedom for yours" -> the Creedom logo and Cree pop in
  s2 type     the Creedom chat UI (glass): "Send my 2026 Wrapped" types into the input, send
              then "Cree checks your numbers, looks up your reels, lays it all out": the CREE · ON IT steps tick,
              Cree scans numbers and reels with the magnifying glass
  s4 results  glass result cards in 3D: followers gained, followers lost, your peak month, your most played reel
  s5 twist    "Why didn't my last reel work?" types into the input; Cree is sad; on "stings" a bee stings Cree
  s6 CTA      COMMENT + WRAPPED keycaps, the DM with the Creedom link, Cree waves, DAY 3 tomorrow
  loop        the last beat turns back into the opening gift
Sample account (@your_page) and sample numbers: the owner may swap in real ones.
Writes index.html and plan/sfx_events.json.
"""
import json
import math
import pathlib
import random

P = pathlib.Path(__file__).resolve().parent.parent
WORDS = json.loads((P / "plan/words.json").read_text())
BG, INK, GREY, PINK, LIME = "#F4F2F0", "#1A1020", "#857F7A", "#F343A2", "#CCFB79"
HOT, PEACH, SOFT, BLUSH = "#E240C7", "#E38569", "#FFC6E0", "#FDF1F6"
LINE = "#E8E4E0"
GRAD = f"linear-gradient(100deg, {HOT} 0%, #E16972 55%, {PEACH} 100%)"      # Creedom logo gradient
SPK2 = PEACH

# "|" marks where the on-screen headline changes to its next phrase
SCRIPT_RAW = ('Spotify gives you a Wrapped. | Instagram doesn\'t... | so ask Creedom for yours. | '
              'Type: "Send my 2026 Wrapped." | Cree checks your numbers, | looks up your reels... | and lays it all out. | '
              'Followers gained. | Followers lost. | Your peak month. | Your most played reel. | '
              'Then ask... | "Why didn\'t my last reel work?" | That one stings. | '
              "Comment WRAPPED and I'll send you the link.").split()
SCRIPT, BREAK = [], set()
for tok in SCRIPT_RAW:
    if tok == "|":
        BREAK.add(len(SCRIPT))
    else:
        SCRIPT.append(tok)
assert len(SCRIPT) == len(WORDS), (len(SCRIPT), len(WORDS))
DUR = round(WORDS[-1]["e"] + 1.5, 2)
KEY = {"wrapped", "creedom", "numbers", "reels", "out", "gained", "lost", "peak", "played", "work", "stings"}


def norm(w):
    return w.lower().strip(',.!?:"').replace("’", "'")


def W(word, nth=0):
    """Start time of the nth script word equal to `word` (case-insensitive, punctuation ignored)."""
    hits = [WORDS[i]["s"] for i, w in enumerate(SCRIPT) if norm(w) == word.lower()]
    return hits[nth]


def WE(word, nth=0):
    hits = [WORDS[i]["e"] for i, w in enumerate(SCRIPT) if norm(w) == word.lower()]
    return hits[nth]


S2, S3, S4 = W("type") - 0.08, W("cree") - 0.08, W("followers") - 0.08
S5, S6 = W("then") - 0.08, W("comment") - 0.08

TL, SFX, EARLY = [], [], {}
OVER = []
H, SPK = [], [0]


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
    st(sel, {"opacity": 1}, t)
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


def star(c):
    """A 4-point star as an SVG background (cheaper to composite than a clip-path)."""
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><polygon points='50,0 62,38 100,50 62,62 50,100 38,62 0,50 38,38' "
           f"fill='{c}'/></svg>")
    return "url(&quot;data:image/svg+xml," + svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E") + "&quot;)"


def sparkle(t, x, y, n=7, r=130, col=PINK):
    """A small burst of 4-point stars around (x, y)."""
    k0 = SPK[0]
    rd = random.Random(k0)
    for k in range(n):
        i = k0 + k
        a = 2 * math.pi * k / n + rd.uniform(-0.3, 0.3)
        sz = rd.randint(18, 34)
        c = col if k % 2 else SPK2
        H.append(f'<i class="spk" id="sp{i}" style="left:{x - sz // 2}px;top:{y - sz // 2}px;width:{sz}px;height:{sz}px;background-image:{star(c)}"></i>')
        dx, dy = round(math.cos(a) * r * rd.uniform(0.7, 1.1)), round(math.sin(a) * r * rd.uniform(0.7, 1.1))
        to(f"#sp{i}", {"opacity": 0, "x": 0, "y": 0, "scale": 0.2, "rotation": 0},
           {"opacity": 1, "x": dx * 0.7, "y": dy * 0.7, "scale": 1, "rotation": 90}, t, 0.22, "power2.out")
        to(f"#sp{i}", {"opacity": 1, "x": dx * 0.7, "y": dy * 0.7, "scale": 1, "rotation": 90},
           {"opacity": 0, "x": dx, "y": dy, "scale": 0.3, "rotation": 180}, t + 0.22, 0.35, "power2.in", pre=False)
    SPK[0] += n


def path(id_, d, color=INK, w=6):
    return (f'<path id="{id_}" d="{d}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="butt" stroke-linejoin="round" '
            f'pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1;opacity:0"/>')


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


def jump(sel, t, h=34):
    to(sel, {"y": 0}, {"y": -h}, t, 0.16, "power2.out", pre=False, rep=1)


def cree(id_, pose, x, y, w, z=6, op=0):
    """One approved Cree pose (assets/img/cree_<pose>.png, 820x820 with Cree standing on the bottom edge)."""
    return (f'<img class="cree" id="{id_}" src="assets/img/cree_{pose}.png" '
            f'style="left:{x}px;top:{y}px;width:{w}px;height:{w}px;z-index:{z};opacity:{op}">')


def typer(id_, text, t0, t1, snd=True, gain=-14):
    """Text that types itself between t0 and t1 (each character appears in turn); returns the html."""
    n = len(text)
    out = []
    for i, ch in enumerate(text):
        out.append(f'<span class="ch" id="{id_}c{i}">{ch}</span>')
        st(f"#{id_}c{i}", {"display": "inline"}, t0 + (t1 - t0) * i / max(1, n - 1))
    if snd:
        k, t = 0, t0
        while t < t1:
            sfx("typing", t, gain); t += 0.55; k += 1
    return "".join(out)


def sheen(sel, t, d=0.7):
    """A light band sweeps across a glass card (its <i class="shn">)."""
    to(f"{sel} .shn", {"x": -700}, {"x": 1100}, t, d, "power2.inOut", pre=False)


def glass_in(sel, t, d=0.5, rx=-60, z=-300, y=120):
    """A glass card tilts in from depth and settles."""
    to(sel, {"opacity": 0, "rotationX": rx, "z": z, "y": y, "transformPerspective": 1400},
       {"opacity": 1, "rotationX": 0, "z": 0, "y": 0, "transformPerspective": 1400}, t, d, "back.out(1.3)")
    sheen(sel, t + d * 0.6)


def chk(id_):
    return f'<i class="tk" id="{id_}"><b></b></i>'


# ================================================================== s1 hook: their wrapped gift; Instagram doesn't; ask Creedom
# The gift is 3D (build/three_layer.js, group "gift"); the DOM adds rays, rings, dust, the logo and Cree.
t_wr, t_ig, t_dn, t_so, t_cr, t_yo = W("wrapped"), W("instagram"), W("doesn't"), W("so"), W("creedom"), W("yours")
scene("s1", '<div id="rays1"></div>'
      '<div class="glass" id="lg1"><i class="shn"></i><img src="assets/img/creedom_logo.png"></div>'
      + cree("cr1", "wave", 300, 560, 480, 6) +
      "".join(f'<i class="dst" id="ds{k}"></i>' for k in range(9)), 0, S2, first=True)
shake(0.04, 5); sparkle(0.08, 540, 700, n=9, r=300)
sfx("es_boom", 0, -4); sfx("es_glasspop", 0.06, -12)
to("#cam", {"scale": 1.06}, {"scale": 1}, W("gives"), 0.35, "power3.out", pre=False)
sfx("es_glasspop", t_wr, -8); sparkle(t_wr + 0.05, 700, 560, n=6, r=120)
# "Instagram doesn't": the lid pops off, the box is empty, it deflates and drops away
sfx("es_glasspop", t_ig + 0.05, -6); sfx("es_whoosh_tech", t_ig, -14)
sfx("deflate", t_dn + 0.05, -6)
rd = random.Random(5)
for k in range(9):                                       # a little dust puffs out of the empty box
    a = -math.pi / 2 + (k - 4) * 0.32
    to(f"#ds{k}", {"opacity": 0.8, "x": 0, "y": 0, "scale": 0.4}, {"opacity": 0, "x": round(math.cos(a) * rd.randint(120, 230)),
       "y": round(math.sin(a) * rd.randint(110, 200)), "scale": 1.6}, t_ig + 0.25 + 0.03 * k, 0.75, "power2.out", pre=False)
to("#rays1", {"opacity": 0, "scale": 0.5, "rotation": 0}, {"opacity": 0.5, "scale": 1, "rotation": 25}, 0.02, 0.5, "power3.out")
to("#rays1", {"rotation": 25}, {"rotation": 60}, 0.52, t_ig - 0.5, "none", pre=False)
to("#rays1", {"opacity": 0.5}, {"opacity": 0}, t_ig, 0.3, "power2.out", pre=False)
ring("rg1a", 540, 700, 700, 0.04)
# "so ask Creedom for yours": the logo (on a glass pill) and Cree pop in
glass_in("#lg1", t_cr - 0.12, 0.45, -70, -400, 80)
sfx("es_glasspop", t_cr, -4); sfx("shimmer", t_cr + 0.1, -10)
to("#cr1", {"opacity": 0, "scale": 0.2, "y": 260}, {"opacity": 1, "scale": 1, "y": 0}, t_so + 0.1, 0.45, "back.out(1.7)")
sfx("es_swish", t_so + 0.05, -12)
to("#cr1", {"rotation": -5}, {"rotation": 5}, t_so + 0.55, 0.22, "sine.inOut", pre=False, rep=int((S2 - t_so - 0.7) / 0.22))
ring("rg1b", 540, 830, 600, t_so + 0.2, PINK); ring("rg1c", 540, 470, 720, t_cr, HOT)
sparkle(t_yo + 0.05, 540, 800, n=10, r=330); sfx("es_success", t_yo, -12)
punch("#cr1", t_yo, 1.08)
# the Spotify sticker: on screen from frame 0 ("Spotify Wrapped"); on "Instagram" it flips to a plain avatar dot
# (no Instagram mark), on "doesn't" a slash strikes it; it flies off for Creedom. It comes back for the loop.
H.append('<div id="spot"><img id="spl" src="assets/img/spotify_disc.png"><i id="av1"><u></u></i><i id="sl1"></i></div>')
to("#spot", {"scale": 1.18, "rotation": -22}, {"scale": 1, "rotation": -10}, 0.02, 0.4, "back.out(2)")
to("#spot", {"y": 0}, {"y": -12}, 0.45, 0.6, "sine.inOut", pre=False, rep=2)
punch("#spot", t_wr, 1.12)
to("#spl", {"rotationY": 0, "transformPerspective": 900}, {"rotationY": 90, "transformPerspective": 900}, t_ig - 0.04, 0.14, "power2.in", pre=False)
to("#av1", {"rotationY": -90, "opacity": 1, "transformPerspective": 900}, {"rotationY": 0, "opacity": 1, "transformPerspective": 900}, t_ig + 0.1, 0.22, "back.out(2)", pre=False)
sfx("es_toggle", t_ig + 0.08, -10)
to("#sl1", {"scaleX": 0, "rotation": -45, "opacity": 1}, {"scaleX": 1, "rotation": -45, "opacity": 1}, t_dn + 0.02, 0.16, "power3.out", pre=False)
sfx("buzz", t_dn + 0.02, -12); shake(t_dn + 0.04, 6)
to("#spot", {"x": 0, "opacity": 1}, {"x": -420, "opacity": 0, "rotation": -40}, t_so - 0.15, 0.35, "power3.in", pre=False)

# ================================================================== s2 + s3: the Creedom chat (glass), typing, CREE · ON IT
PX, PY, PW, PH = 120, 640, 840, 760
t_snd0, t_wd1 = W("send") - 0.06, WE("wrapped", 1)
t_send = t_wd1 + 0.08
home = ('<div id="ah"><i class="cb" id="hb"><u></u><u></u><u></u></i><b class="acct"><i></i>your_page<em></em></b>'
        '<i class="cb" id="ed"><s></s></i></div>'
        '<div id="home"><div id="grt"><img src="assets/img/cree_stand.png"><b>Evening, your_page.</b></div>'
        '<small class="lbl">START SOMETHING</small>'
        '<div class="tile" id="tl0"><i class="ic sp"></i><p>Ideas tuned to your account</p></div>'
        '<div class="tile" id="tl1"><i class="ic pn"></i><p>Get a script in your voice</p></div></div>')
status = ('<div id="ub2"><span>Send my 2026 Wrapped</span></div>'
          '<div id="on2"><img src="assets/img/cree_stand.png"><small>CREE · ON IT</small></div>'
          + "".join(f'<div class="srow" id="sr{k}"><i class="spn" id="spn{k}"><u></u><u></u><u></u></i>{chk(f"tk{k}")}<p>{txt}</p></div>'
                    for k, txt in enumerate(("Checking your account numbers", "Looking up your reels...", "Laying it out", "Wrapping up"))))
inp = (f'<div id="inp2"><i class="pl">+</i><div id="ph2"><span class="phd" id="phA">What should I post next?</span>'
       f'<span class="tps" id="ty2">{typer("t2", "Send my 2026 Wrapped", t_snd0, t_wd1 - 0.05)}<i class="crt" id="crt2"></i></span></div>'
       '<i class="snd" id="snd2"><u></u></i></div>'
       '<div id="nav2"><b class="on"><i class="bub"></i>Chat</b><b><i class="grd"></i>Tools</b></div>')
NUMS = ["14K", "972K", "40K", "8.9K"]
REELS = [("#F7A8CF", "#E240C7", "4.8K"), ("#FFD0B8", "#E38569", "3K"), ("#D9C9FF", "#9B7BF0", "2.5K"), ("#FFC6E0", "#F343A2", "1.6K")]
belt = ("".join(f'<b class="nch" id="nc{k}">{v}</b>' for k, v in enumerate(NUMS)) +
        "".join(f'<i class="rth" id="rt{k}" style="background:linear-gradient(160deg,{a},{b})"><u></u><em>{v}</em></i>'
                for k, (a, b, v) in enumerate(REELS)))
scene("s2", f'<div class="fg bd slab bk" id="bk2"><i class="gsh"></i></div><div class="glass" id="app2"><i class="shn"></i>{home}{status}{inp}</div>'
      '<div id="cur2"><i></i></div>'
      f'<div class="glass" id="tray3"><i class="shn"></i></div>{belt}'
      + cree("cr3", "mag", 120, 1090, 400, 9) +
      '<i id="lens3"></i>'
      + "".join(f'<div class="glass mini" id="mn{k}"><i class="shn"></i><u></u><s></s></div>' for k in range(4)), S2, S4)
glass_in("#app2", S2 + 0.02, 0.5, -35, -500, 160)
sfx("es_whoosh_tech", S2, -12)
for k in range(2):
    enter(f"#tl{k}", S2 + 0.35 + 0.1 * k, 30, 0.3)
enter("#grt", S2 + 0.25, 20, 0.3)
# typing: the placeholder goes, the line types, the caret blinks
hide("#phA", t_snd0 - 0.02)
to("#crt2", {"opacity": 1}, {"opacity": 0}, S2 + 0.3, 0.14, "none", rep=int((t_send - S2 - 0.3) / 0.14) | 1, pre=False)
to("#cur2", {"opacity": 0, "x": 180, "y": 220}, {"opacity": 1, "x": 0, "y": 0}, t_send - 0.4, 0.34, "power3.out")
to("#cur2 i", {"opacity": 0.8, "scale": 0.3}, {"opacity": 0, "scale": 2.2}, t_send, 0.4, "power2.out", pre=False)
to("#cur2", {"opacity": 1}, {"opacity": 0}, t_send + 0.3, 0.2, "power2.out", pre=False)
punch("#snd2", t_send, 1.3); sfx("click", t_send, 0); sfx("es_whoosh_tech", t_send + 0.04, -12)
# sent: home slides away, the bubble goes up, CREE · ON IT
to("#home", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -120}, t_send + 0.02, 0.28, "power2.in", pre=False)
hide("#ty2", t_send + 0.04)
to("#ub2", {"opacity": 0, "y": 560, "scale": 0.7}, {"opacity": 1, "y": 0, "scale": 1}, t_send + 0.04, 0.42, "back.out(1.4)")
enter("#on2", t_send + 0.3, 16, 0.25)
# s3: the input and nav drop away, the app card shrinks to the status card, Cree scans underneath
to("#inp2, #nav2", {"opacity": 1, "y": 0}, {"opacity": 0, "y": 140}, S3 - 0.05, 0.3, "power2.in", pre=False)
to("#app2", {"height": PH}, {"height": 520}, S3 + 0.1, 0.45, "power3.inOut", pre=False)
glass_in("#tray3", S3 + 0.3, 0.45, -50, -300, 60)
to("#cr3", {"opacity": 0, "x": -260, "rotation": -20}, {"opacity": 1, "x": 0, "rotation": 0}, S3 + 0.25, 0.45, "back.out(1.6)")
sfx("es_swish", S3 + 0.25, -12)
to("#cr3", {"rotation": -3}, {"rotation": 3}, S3 + 0.7, 0.3, "sine.inOut", pre=False, rep=int((S4 - S3 - 1.0) / 0.3))
rows = [(W("checks") - 0.05, WE("numbers") + 0.1), (W("looks") - 0.05, WE("reels") + 0.05),
        (W("lays") - 0.05, WE("out") - 0.05), (W("all") + 0.05, S4 - 0.12)]
for k, (ta, tb) in enumerate(rows):
    to(f"#sr{k}", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0}, ta, 0.26, "power3.out")
    to(f"#spn{k}", {"rotation": 0}, {"rotation": 360}, ta, 0.6, "none", pre=False, rep=max(0, int((tb - ta) / 0.6)), yoyo=False)
    hide(f"#spn{k}", tb)
    to(f"#tk{k}", {"opacity": 0, "scale": 0.2}, {"opacity": 1, "scale": 1}, tb, 0.26, "back.out(3)")
    st(f"#sr{k} p", {"color": INK}, tb)
    sfx("es_toggle", tb, -10)
# the magnifier: numbers, then reels ride the tray into Cree's lens
t_nm, t_rl = W("numbers") - 0.25, W("reels") - 0.3
sfx("scan", t_nm, -10); sfx("scan", t_rl, -12)
for k in range(4):
    for grp_, t0 in (("nc", t_nm), ("rt", t_rl)):
        tk = t0 + 0.17 * k
        to(f"#{grp_}{k}", {"opacity": 0, "x": 160, "scale": 0.8}, {"opacity": 1, "x": 0, "scale": 1}, tk, 0.16, "power2.out")
        to(f"#{grp_}{k}", {"x": 0, "scale": 1}, {"x": -430, "scale": 0.55}, tk + 0.16, 0.45, "power2.in", pre=False)
        to(f"#{grp_}{k}", {"opacity": 1}, {"opacity": 0}, tk + 0.55, 0.08, "none", pre=False)
        to("#lens3", {"opacity": 0.9, "scale": 0.6}, {"opacity": 0, "scale": 1.5}, tk + 0.58, 0.3, "power2.out", pre=False)
        sfx("click", tk + 0.58, -16)
to("#cr3", {"y": 0}, {"y": -16}, t_nm + 0.6, 0.12, "power2.out", pre=False, rep=1)
to("#cr3", {"y": 0}, {"y": -16}, t_rl + 0.6, 0.12, "power2.out", pre=False, rep=1)
# "lays it all out": four mini glass tiles fan out of the status card
t_lay = W("lays")
MINI = [(150, 1130), (560, 1130), (150, 1320), (560, 1320)]
for k, (x, y) in enumerate(MINI):
    to(f"#mn{k}", {"opacity": 0, "x": 410 - x, "y": 900 - y, "scale": 0.3, "rotation": (k - 1.5) * 12},
       {"opacity": 1, "x": 0, "y": 0, "scale": 1, "rotation": (k - 1.5) * 2}, t_lay + 0.08 + 0.1 * k, 0.4, "back.out(1.5)")
    sfx("es_glasspop", t_lay + 0.12 + 0.1 * k, -14)
to("#cr3, #tray3", {"opacity": 1}, {"opacity": 0}, t_lay, 0.2, "power2.out", pre=False)
sparkle(WE("out") - 0.1, 540, 1300, n=10, r=380)

# ================================================================== s4 results: the Wrapped comes back as glass cards
t_g, t_l, t_pk, t_mp = W("gained") - 0.35, W("lost") - 0.45, W("peak") - 0.3, W("most") - 0.2
cards4 = (
    '<div id="wh4"><b><img src="assets/img/cree_stand.png">your_page · 2026 Wrapped</b>'
    '</div>'
    '<div class="glass rc" id="rA"><i class="shn"></i><small>Followers gained</small><b id="nA">0</b>'
    '<i class="arw up">&#9650;</i><svg viewBox="0 0 330 70">' + path("lnA", "M6 62 L60 52 L110 56 L160 36 L215 40 L265 18 L324 8", HOT, 8) + '</svg></div>'
    '<div class="glass rc" id="rB"><i class="shn"></i><small>Followers lost</small><b id="nB">0</b>'
    '<i class="arw dn">&#9660;</i><svg viewBox="0 0 330 70">' + path("lnB", "M6 14 L60 22 L110 18 L160 34 L215 30 L265 50 L324 60", PEACH, 8) + '</svg></div>'
    '<div class="glass rc" id="rC"><i class="shn"></i><small>Month by month</small>'
    '<div class="mrow"><b>Top month</b><span class="pk" id="pk4">Your peak</span></div>'
    '<div class="mst"><p><b>972K</b>Views</p><p><b>40K</b>Saves</p><p><b>8.9K</b>New followers</p></div></div>'
    '<div class="glass rc" id="rD"><i class="shn"></i><small>Your top posts · Most played</small>'
    '<i class="cov" id="cov4"><u></u><em>#1</em></i><div class="cap"><i></i><i></i><i></i></div>'
    '<div class="dst4"><p><b>48K</b>plays</p><p><b>1.2K</b>likes</p><p><b>310</b>comments</p></div></div>'
    + cree("cr4", "cheer", 830, 1318, 210, 12))
to("#bk2", {"rotation": -4, "y": 80}, {"rotation": -4, "y": 0}, S2, 0.6, "power3.out")
to("#bk2 .gsh", {"x": -500}, {"x": 1100}, S2 + 0.5, 1.2, "power1.inOut", pre=False)
to("#bk2 .gsh", {"x": -500}, {"x": 1100}, S3 + 0.2, 1.2, "power1.inOut", pre=False)
scene("s4", '<div class="fg slab bk" id="bk4"><i class="gsh"></i></div>' + cards4, S4, S5)
to("#bk4", {"rotation": 3, "y": 60}, {"rotation": 3, "y": 0}, S4, 0.6, "power3.out")
to("#bk4 .gsh", {"x": -500}, {"x": 1100}, S4 + 0.5, 1.2, "power1.inOut", pre=False)
enter("#wh4", S4 + 0.1, 24, 0.3)
glass_in("#rA", t_g, 0.5); glass_in("#rB", t_l, 0.5, -60, -300, 120)
glass_in("#rC", t_pk - 0.1, 0.5); glass_in("#rD", t_mp - 0.1, 0.5)
sfx("es_whoosh_tech", t_g, -12); sfx("es_whoosh_tech", t_l, -14); sfx("es_whoosh_tech", t_pk - 0.1, -14); sfx("es_whoosh_tech", t_mp - 0.1, -14)
for k, v in enumerate(("1.2K", "2.9K", "4.8K", "6.6K", "8.4K", "10K", "12K", "13K", "14K", "15K")):     # count-ups
    st("#nA", {"textContent": "+" + v}, t_g + 0.25 + 0.06 * k)
for k, v in enumerate(("0.3K", "0.7K", "1.1K", "1.4K", "1.7K", "1.9K", "2.1K")):
    st("#nB", {"textContent": "−" + v}, t_l + 0.25 + 0.07 * k)
sfx("counter", t_g + 0.22, -10); sfx("counter", t_l + 0.22, -14)
draw("#lnA", t_g + 0.3, 0.6); draw("#lnB", t_l + 0.3, 0.6)
pop("#rA .arw", t_g + 0.85, 0.3, 0.2); pop("#rB .arw", t_l + 0.75, 0.3, 0.2)
sparkle(t_g + 0.9, 330, 800, n=7, r=170)
to("#rB .arw", {"y": 0}, {"y": 10}, t_l + 1.05, 0.18, "sine.inOut", pre=False, rep=3)
# peak: the pill stamps on, Cree cheers; most played: the cover gets its #1
to("#pk4", {"opacity": 0, "scale": 1.8, "rotation": -12}, {"opacity": 1, "scale": 1, "rotation": -3}, W("peak") - 0.02, 0.22, "power4.in")
sfx("es_glasspop", W("peak") + 0.15, -6); sparkle(W("peak") + 0.15, 820, 1015, n=7, r=140)
to("#cr4", {"opacity": 0, "y": 160, "scale": 0.5}, {"opacity": 1, "y": 0, "scale": 1}, W("month") - 0.05, 0.35, "back.out(2)")
jump("#cr4", W("month") + 0.35, 30)
to("#cr4", {"rotation": -6}, {"rotation": 6}, W("month") + 0.7, 0.25, "sine.inOut", pre=False, rep=int((S5 - W("month") - 0.9) / 0.25))
to("#cov4 em", {"opacity": 0, "scale": 2, "rotation": -20}, {"opacity": 1, "scale": 1, "rotation": -8}, W("played") - 0.02, 0.22, "power4.in")
punch("#cov4", W("played"), 1.12); sfx("es_success", W("played") + 0.1, -12)
to("#cov4 u", {"scale": 1}, {"scale": 1.18}, W("played") + 0.3, 0.3, "sine.inOut", pre=False, rep=3)
for sel, ta, tb in (("#rA", t_g, t_l), ("#rB", t_l, t_pk - 0.1), ("#rC", t_pk - 0.1, t_mp - 0.1), ("#rD", t_mp - 0.1, S5)):
    to(sel, {"boxShadow": "0 34px 80px rgba(110,40,80,.17)"}, {"boxShadow": "0 30px 90px rgba(243,67,162,.42)"}, ta + 0.35, 0.3, "power2.out", pre=False)
    to(sel, {"boxShadow": "0 30px 90px rgba(243,67,162,.42)"}, {"boxShadow": "0 34px 80px rgba(110,40,80,.17)"}, tb + 0.3, 0.3, "power2.out", pre=False)

# ================================================================== s5 the twist: "Why didn't my last reel work?" ... it stings
t_ask, t_why, t_wk = W("ask") - 0.05, W("why") - 0.05, WE("work")
t_snd5 = t_wk + 0.08
t_bee, t_st = W("that") - 0.25, W("stings") + 0.05
Q = "Why didn't my last reel work?"
scene("s5", f'<div class="glass" id="inp5"><i class="shn"></i><i class="pl">+</i><div id="ph5"><span class="tps">'
      f'{typer("t5", Q, t_why, t_wk - 0.05)}<i class="crt" id="crt5"></i></span></div><i class="snd" id="snd5"><u></u></i></div>'
      f'<div id="ub5"><span>{Q}</span></div>'
      '<div id="on5"><img src="assets/img/cree_stand.png"><small>CREE · ON IT</small><i class="dot"></i><i class="dot"></i><i class="dot"></i></div>'
      + cree("cr5a", "stand", 290, 820, 500, 6, 1) + cree("cr5b", "sad", 290, 820, 500, 6) + cree("cr5c", "shock", 290, 820, 500, 6) +
      '<svg id="bee" viewBox="0 0 120 90"><ellipse class="wg" id="wg1" cx="52" cy="22" rx="20" ry="26" fill="rgba(220,240,255,.9)" stroke="#1A1020" stroke-width="4"/>'
      '<ellipse class="wg" id="wg2" cx="74" cy="24" rx="17" ry="22" fill="rgba(220,240,255,.9)" stroke="#1A1020" stroke-width="4"/>'
      '<ellipse cx="60" cy="54" rx="40" ry="28" fill="#FFD24A" stroke="#1A1020" stroke-width="5"/>'
      '<path d="M48 28 Q40 54 48 80 M66 27 Q58 54 66 81" stroke="#1A1020" stroke-width="10" fill="none"/>'
      '<circle cx="92" cy="48" r="5" fill="#1A1020"/><path d="M20 54 L4 58 L20 62 Z" fill="#1A1020"/></svg>'
      '<i id="ouch5"></i>', S5, S6)
glass_in("#inp5", S5 + 0.05, 0.45, -50, -300, 80)
to("#cr5a", {"opacity": 0, "y": 200, "scale": 0.6}, {"opacity": 1, "y": 0, "scale": 1}, S5 + 0.1, 0.4, "back.out(1.6)")
to("#crt5", {"opacity": 1}, {"opacity": 0}, S5 + 0.3, 0.14, "none", rep=int((t_snd5 - S5 - 0.3) / 0.14) | 1, pre=False)
to("#cr5a", {"rotation": -3}, {"rotation": 3}, S5 + 0.6, 0.35, "sine.inOut", pre=False, rep=int((t_snd5 - S5 - 0.7) / 0.35))
punch("#snd5", t_snd5, 1.3); sfx("click", t_snd5, 0); sfx("es_whoosh_tech", t_snd5 + 0.04, -12)
hide("#ph5 .tps", t_snd5 + 0.04)
to("#ub5", {"opacity": 0, "y": 640, "scale": 0.7}, {"opacity": 1, "y": 0, "scale": 1}, t_snd5 + 0.04, 0.42, "back.out(1.4)")
enter("#on5", t_snd5 + 0.35, 14, 0.25)
for k in range(3):
    to(f"#on5 .dot:nth-of-type({k + 1})", {"y": 0}, {"y": -9}, t_snd5 + 0.5 + 0.1 * k, 0.2, "sine.inOut", pre=False, rep=int((S6 - t_snd5 - 0.7) / 0.2))
# the question lands: Cree goes sad
hide("#cr5a", t_snd5 + 0.15); show("#cr5b", t_snd5 + 0.15)
to("#cr5b", {"scaleY": 1}, {"scaleY": 0.94}, t_snd5 + 0.15, 0.2, "power2.out", pre=False, rep=1)
# the bee flies in and stings on "stings"
BEEPATH = [(1180, 560), (900, 760), (980, 900), (760, 880), (860, 1000), (640, 990)]
for k in range(len(BEEPATH) - 1):
    (x0, y0), (x1, y1) = BEEPATH[k], BEEPATH[k + 1]
    tk = t_bee + (t_st - t_bee) * k / (len(BEEPATH) - 1)
    to("#bee", {"x": x0, "y": y0, "rotation": -8 if k % 2 else 8}, {"x": x1, "y": y1, "rotation": 8 if k % 2 else -8}, tk,
       (t_st - t_bee) / (len(BEEPATH) - 1), "sine.inOut", pre=(k == 0))
to("#wg1, #wg2", {"scaleY": 1}, {"scaleY": 0.3}, t_bee, 0.04, "none", pre=False, rep=int((S6 - t_bee) / 0.04))
sfx("buzz", t_bee, -10)
to("#bee", {"x": 640, "y": 990, "rotation": 0}, {"x": 1200, "y": 300, "rotation": -30}, t_st + 0.15, 0.6, "power2.in", pre=False)
hide("#cr5b", t_st); show("#cr5c", t_st)
to("#ouch5", {"opacity": 0.9, "scale": 0.3}, {"opacity": 0, "scale": 1.8}, t_st, 0.45, "power2.out", pre=False)
jump("#cr5c", t_st + 0.02, 60)
to("#cr5c", {"rotation": -5}, {"rotation": 5}, t_st + 0.05, 0.06, "sine.inOut", pre=False, rep=7)
sfx("es_boom", t_st, -8); shake(t_st + 0.02, 8)

# ================================================================== s6 end card: COMMENT WRAPPED -> the DM with the Creedom link
# WRAPPED keycaps and the comment bubble are 3D (group "keys").
scene("s6", '<div id="cmt6">COMMENT</div><i id="glw6"></i>'
      '<div class="glass" id="dm6"><i class="shn"></i><small>DM · NOW</small><img class="lgs" src="assets/img/creedom_logo.png">'
      '<p>Here\'s your Creedom link</p><b class="go" id="go6">OPEN CREEDOM</b></div>'
      + cree("cr6", "wave", 150, 1130, 360, 8) +
      '<div id="cal6"><small>TOMORROW</small><b>DAY 3</b></div>', S6, DUR + 1)
enter("#cmt6", S6, 20, 0.25)
t_wd = W("wrapped", 2) - 0.12
for i in range(7):
    sfx("click", t_wd + 0.06 * i, -6)
sfx("es_glasspop", t_wd + 0.45, -4); sparkle(t_wd + 0.5, 540, 700, n=10, r=360)
t_dm = W("i'll") - 0.1
glass_in("#dm6", t_dm, 0.45, -60, -300, 120)
sfx("es_notif", t_dm + 0.05, -8)
t_pr = W("link")
pop("#go6", t_pr - 0.05, 0.3); sfx("es_glasspop", t_pr, -8)
to("#go6", {"scale": 1}, {"scale": 1.06}, t_pr + 0.3, 0.3, "sine.inOut", pre=False, rep=int((DUR - t_pr - 0.8) / 0.3))
to("#cr6", {"opacity": 0, "x": -300, "rotation": -25}, {"opacity": 1, "x": 0, "rotation": 0}, t_dm + 0.2, 0.45, "back.out(1.6)")
to("#cr6", {"rotation": -6}, {"rotation": 6}, t_dm + 0.7, 0.22, "sine.inOut", pre=False, rep=int((DUR - t_dm - 1.2) / 0.22))
to("#cal6", {"opacity": 0, "rotationX": -90, "y": 40}, {"opacity": 1, "rotationX": 0, "y": 0}, t_pr + 0.3, 0.4, "back.out(1.6)")
sfx("es_toggle", t_pr + 0.35, -10)
to("#glw6", {"opacity": 0.7, "scale": 1}, {"opacity": 0, "scale": 1.12}, t_wd + 0.6, 0.7, "power2.out", pre=False, rep=int((DUR - t_wd - 0.8) / 0.7))
hearts(t_pr + 0.3, 960, 1250, n=4, spread=30, rise=420, end=DUR - 0.45)

SCN = [("s1", 0, S2), ("s2", S2, S4), ("s4", S4, S5), ("s5", S5, S6), ("s6", S6, DUR)]
for sid, a, b in SCN:                                    # slow camera push inside every scene
    t0 = a + (0.36 if a else 0)
    to(f"#{sid}", {"scale": 1}, {"scale": 1.04}, t0, max(0.5, b - t0), "sine.inOut", pre=(a == 0))
# wipes: a Creedom-gradient panel and a white glass stripe sweep into the results and into the end card
H.append('<i class="wp" id="wpA"></i><i class="wp gl" id="wpB"></i><i class="wp" id="wpC"></i><i class="wp gl" id="wpD"></i>')
to("#wpC", {"x": 0}, {"x": 3000}, S4 - 0.22, 0.44, "power2.inOut")
to("#wpD", {"x": 0}, {"x": 3000}, S4 - 0.16, 0.44, "power2.inOut")
to("#wpA", {"x": 0}, {"x": 3000}, S6 - 0.22, 0.44, "power2.inOut")
to("#wpB", {"x": 0}, {"x": 3000}, S6 - 0.16, 0.44, "power2.inOut")
sfx("es_swish", S4 - 0.2, -12); sfx("es_swish", S6 - 0.2, -12)

# loop: the last beat turns back into the opening frame (the 3D gift returns to its frame-0 pose)
_lit = ' style="color:' + PINK + '"'
H.append('<div class="hl hk" id="hlloop">' + " ".join(f'<span{_lit if w == "SPOTIFY" else ""}>{w}</span>'
                                                     for w in ("SPOTIFY", "GIVES", "YOU", "A", "WRAPPED")) + '</div>')
tlp = DUR - 0.42
H.append('<i class="wp" id="wpE"></i><i class="wp gl" id="wpF"></i>')
to("#wpE", {"x": 0}, {"x": 3000}, tlp - 0.2, 0.44, "power2.inOut")
to("#wpF", {"x": 0}, {"x": 3000}, tlp - 0.14, 0.44, "power2.inOut")
hide("#s6", tlp); show("#hlloop", tlp)
st("#spl", {"rotationY": 0}, tlp); st("#av1", {"opacity": 0}, tlp); st("#sl1", {"opacity": 0}, tlp)
to("#spot", {"x": -420, "opacity": 0, "rotation": -40, "scale": 1}, {"x": 0, "opacity": 1, "rotation": -22, "scale": 1.18}, tlp, DUR - tlp, "power3.out", pre=False)
sfx("es_swish", tlp - 0.2, -14)

# owner, Dec 15: no "Creator Reset" series line in the videos or covers

# ================================================================== the one text: spoken words as the headline


def disp(tok):
    w = tok.strip(',.!?:').replace("’", "'")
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
    _op = ' style="opacity:1"' if n == 0 else ""
    caps.append(f'<div class="hl{" hk" if hook else ""}" id="{cid}"{_op}>' +
                " ".join(f'<span id="{cid}w{a}" class="{k}">{t}</span>' for a, (t, k) in enumerate(words)) + "</div>")
    t0 = cw[ch[0]][1] - 0.04
    t1 = cw[ch[-1] + 1][1] - 0.04 if ch[-1] + 1 < len(cw) else min(S6 - 0.06, cw[ch[-1]][2] + 0.3)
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
    show(f"#{cid}", t0); hide(f"#{cid}", min(t1, S6 - 0.06))

# ================================================================== living background: soft glows, glass orbs, dots, grain
for k, (dx, dy, s) in enumerate(((90, 70, 1.15), (-80, 90, 0.9), (70, -80, 1.1), (-90, -60, 0.95))):
    to(f"#gw{k}", {"x": 0, "y": 0, "scale": 1}, {"x": dx, "y": dy, "scale": s}, 0, DUR / 2, "sine.inOut")
    to(f"#gw{k}", {"x": dx, "y": dy, "scale": s}, {"x": 0, "y": 0, "scale": 1}, DUR / 2, DUR / 2, "sine.inOut", pre=False)
# glass decoration (replaces the old glossy orbs): a few large real-backdrop slabs + cheap fake-glass chips, pills,
# a mini-chart tile and rings, all textless, kept in the top band, the side gutters and the bottom band, never in a
# headline zone. They drift with gentle parallax (yoyo, so the loop lands back on frame 0) and catch moving sheens.
# (id, class, left, top, w, h, rotation, depth 0..1, inner html)
DECO = [
    ("gsB", "fg bd slab", 742, -96, 500, 360, 10, 0.35, '<i class="gsh"></i>'),
    ("gsA", "fg bd slab", -170, 1500, 660, 460, -8, 0.5, '<i class="gsh"></i>'),
    ("gsC", "fg slab", 912, 900, 330, 540, 6, 0.25, '<i class="gsh"></i>'),
    ("gsD", "fg slab", -236, 640, 320, 420, -6, 0.3, '<i class="gsh"></i>'),
    ("gc2", "fg chip", 46, 112, 250, 92, -4, 0.7, '<img src="assets/img/cree_stand.png"><i class="dt"></i><i class="dt"></i><i class="dt"></i>'),
    ("gr1", "grg", 560, 70, 140, 140, 0, 0.55, '<i class="arc"></i>'),
    ("gc0", "fg chip", 560, 1588, 360, 98, 4, 0.8, '<i class="gi"></i><u></u><u class="s"></u>'),
    ("gc1", "fg chip", 150, 1668, 240, 112, -5, 0.9, '<i class="up"></i><u></u><u class="s"></u>'),
    ("gc3", "fg tile", 650, 1722, 270, 176, -3, 0.7, "".join(f'<b style="left:{26 + 46 * k}px;height:{h}px"></b>' for k, h in enumerate((44, 70, 58, 104, 82)))),
    ("gr0", "grg", 430, 1752, 170, 170, 0, 0.6, '<i class="arc"></i>'),
    ("gc4", "fg chip", -60, 1000, 170, 80, 8, 0.6, '<i class="dt"></i><i class="dt"></i><u class="s"></u>'),
    ("gc5", "fg chip", 968, 1480, 160, 84, -8, 0.65, '<i class="up"></i><u class="s"></u>'),
]
OB = '<div id="deco">'
for k, (did, cls, x, y, w, h, r, dep, inner) in enumerate(DECO):
    OB += f'<div class="{cls}" id="{did}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{inner}</div>'
    rd = random.Random(70 + k)
    dy, dx, dr = -round(40 + 90 * dep), rd.randint(-24, 24), rd.choice((-1, 1)) * rd.randint(2, 5)
    st(f"#{did}", {"rotation": r}, 0)
    to(f"#{did}", {"y": 0, "x": 0, "rotation": r}, {"y": dy, "x": dx, "rotation": r + dr}, 0, DUR / 2, "sine.inOut")
    to(f"#{did}", {"y": dy, "x": dx, "rotation": r + dr}, {"y": 0, "x": 0, "rotation": r}, DUR / 2, DUR / 2, "sine.inOut", pre=False)
    if "gsh" in inner:                                   # a light band sweeps across the slab every few seconds
        per = 3.6 + 0.5 * k
        to(f"#{did} .gsh", {"x": -500}, {"x": 900}, 0.4 + 0.7 * k, 1.1, "power1.inOut", pre=False, rep=int((DUR - 1.5 - 0.7 * k) / per), yoyo=False)
    if cls == "grg":                                     # the ring's highlight arc turns exactly once per loop
        to(f"#{did} .arc", {"rotation": 0}, {"rotation": 360 if k % 2 else -360}, 0, DUR, "none")
OB += '</div>'
# parallax: on every cut the decoration shifts a little with depth (near pieces more), then settles
for t in (S2, S4, S5, S6):
    for k, (did, cls, x, y, w, h, r, dep, inner) in enumerate(DECO):
        to(f"#{did}", {"scale": 1}, {"scale": 1 + 0.05 * dep}, t - 0.2, 0.22, "power2.out", pre=False)
        to(f"#{did}", {"scale": 1 + 0.05 * dep}, {"scale": 1}, t + 0.02, 0.6, "power3.out", pre=False)
to("#dots", {"y": 0}, {"y": -36 * round(DUR / 3)}, 0, DUR, "none")
for t in (S2, S3, S4, S5, S6):                           # glows breathe on every new beat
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
.glo {{ position: absolute; width: 1000px; height: 1000px; border-radius: 50%; }}
#dots {{ position: absolute; left: 0; top: 0; width: 1080px; height: 3200px;
  background-image: radial-gradient(rgba(26,16,32,.07) 2.2px, transparent 2.8px); background-size: 36px 36px; }}
#bk2 {{ left: 64px; top: 600px; width: 952px; height: 880px; z-index: 1; opacity: .9; }}
#bk4 {{ left: 76px; top: 690px; width: 928px; height: 800px; z-index: 0; opacity: .85; }}
#deco {{ position: absolute; inset: 0; }}
.fg {{ position: absolute; display: block; overflow: hidden; border-radius: 34px;
  background: linear-gradient(150deg, rgba(255,255,255,.64), rgba(255,255,255,.22) 55%, rgba(255,236,246,.36));
  border: 2px solid rgba(255,255,255,.88);
  box-shadow: 0 26px 60px rgba(110,40,80,.11), inset 0 2px 0 rgba(255,255,255,.95), inset 0 0 34px rgba(255,198,224,.42), inset 0 -2px 8px rgba(226,64,199,.07); }}
.fg:before {{ content: ""; position: absolute; inset: 0; pointer-events: none;
  background: linear-gradient(125deg, rgba(255,255,255,.6) 0%, rgba(255,255,255,0) 38%, rgba(255,255,255,0) 70%, rgba(255,214,236,.35) 100%); }}
.fg.bd {{ backdrop-filter: blur(16px) saturate(1.45); -webkit-backdrop-filter: blur(16px) saturate(1.45); }}
.fg.slab {{ border-radius: 56px; }}
.gsh {{ position: absolute; left: 0; top: -30%; width: 120px; height: 160%; display: block; transform: translateX(-500px) skewX(-20deg);
  background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.7), rgba(255,255,255,0)); }}
.fg.chip {{ border-radius: 999px; display: flex; align-items: center; gap: 14px; padding: 0 22px; }}
.fg.chip img {{ width: 58px; height: 58px; border-radius: 50%; background: {BLUSH}; border: 2px solid #fff; object-fit: cover; object-position: 50% 30%; }}
.fg.chip u {{ display: block; width: 120px; height: 16px; border-radius: 8px; background: rgba(26,16,32,.16); }}
.fg.chip u.s {{ width: 70px; background: {GRAD}; opacity: .75; }}
.fg .dt {{ display: block; width: 14px; height: 14px; border-radius: 50%; background: {PINK}; opacity: .7; }}
.fg .gi {{ display: block; width: 58px; height: 58px; border-radius: 16px; background: {GRAD}; position: relative; flex: none; }}
.fg .gi:before {{ content: ""; position: absolute; left: 25px; top: 0; width: 8px; height: 58px; background: rgba(255,255,255,.85); }}
.fg .gi:after {{ content: ""; position: absolute; left: 0; top: 25px; width: 58px; height: 8px; background: rgba(255,255,255,.85); }}
.fg .up {{ display: block; width: 58px; height: 58px; border-radius: 50%; background: {LIME}; position: relative; flex: none; }}
.fg .up:after {{ content: ""; position: absolute; left: 17px; top: 16px; border: solid transparent; border-width: 0 12px 20px 12px; border-bottom-color: {INK}; }}
.fg.tile {{ border-radius: 30px; }}
.fg.tile b {{ position: absolute; bottom: 30px; width: 30px; border-radius: 10px 10px 4px 4px; background: {GRAD}; opacity: .7; display: block; }}
.grg {{ position: absolute; display: block; border-radius: 50%; border: 14px solid rgba(255,255,255,.5);
  box-shadow: 0 18px 40px rgba(110,40,80,.1), inset 0 0 18px rgba(255,198,224,.5); }}
.grg .arc {{ position: absolute; inset: -14px; border-radius: 50%; border: 14px solid transparent; border-top-color: rgba(255,255,255,.98); border-right-color: rgba(255,255,255,.45); display: block; }}
#cam {{ position: absolute; inset: 0; }}
.sc {{ position: absolute; inset: 0; opacity: 0; }}
#s1 {{ opacity: 1; }}
#tag {{ position: absolute; left: 120px; top: 262px; font: 600 26px Poppins; letter-spacing: 4px; color: rgba(26,16,32,.8); z-index: 20; display: flex; align-items: center; gap: 14px; }}
#tag i {{ width: 12px; height: 12px; border-radius: 50%; background: {GRAD}; }}
.hl {{ position: absolute; left: 120px; right: 120px; top: 340px; text-align: center; font: 124px Bebas; line-height: .98;
  color: {INK}; opacity: 0; z-index: 15; }}
.hl.hk {{ top: 1130px; font-size: 124px; }}
.hl span {{ display: inline-block; padding: 0 6px; background: linear-gradient({SOFT}, {SOFT}) no-repeat 0 82% / 0% 38%; }}
#hlloop {{ opacity: 0; }}
.spk {{ position: absolute; opacity: 0; background-size: 100% 100%; background-repeat: no-repeat; z-index: 25; display: block; }}
.wp {{ position: absolute; left: -1600px; top: -300px; width: 1300px; height: 2600px; background: {GRAD}; transform: skewX(-14deg); z-index: 28; display: block; }}
.wp.gl {{ width: 220px; left: -520px; background: rgba(255,255,255,.92); box-shadow: 0 0 60px rgba(255,255,255,.9); }}
.hrt {{ position: absolute; opacity: 0; z-index: 24; display: block;
  background: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 22'><path d='M12 21s-9-5.6-9-12A5 5 0 0 1 12 5a5 5 0 0 1 9 4c0 6.4-9 12-9 12z' fill='%23F343A2'/></svg>") center/contain no-repeat; }}
.rng {{ position: absolute; border: 6px solid {PINK}; border-radius: 50%; opacity: 0; z-index: 3; display: block; }}
.dot {{ display: inline-block; width: 14px; height: 14px; border-radius: 50%; background: {GREY}; margin: 0 4px; }}
.cree {{ position: absolute; display: block; transform-origin: 50% 96%; pointer-events: none; }}
/* glass */
.glass {{ position: absolute; border-radius: 40px; overflow: hidden; opacity: 0;
  background: linear-gradient(150deg, rgba(255,255,255,.80), rgba(255,255,255,.46) 60%, rgba(255,240,248,.55));
  backdrop-filter: blur(26px) saturate(1.5); -webkit-backdrop-filter: blur(26px) saturate(1.5);
  box-shadow: 0 34px 80px rgba(110,40,80,.17), 0 3px 8px rgba(110,40,80,.06), inset 0 2px 0 rgba(255,255,255,.95), inset 0 -3px 10px rgba(226,64,199,.06); }}
.glass:after {{ content: ""; position: absolute; inset: 0; border-radius: inherit; padding: 2.5px; pointer-events: none;
  background: linear-gradient(140deg, rgba(255,255,255,1), rgba(255,198,224,.7) 38%, rgba(226,64,199,.28) 68%, rgba(255,255,255,.9));
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite: xor; mask-composite: exclude; }}
.glass:before {{ content: ""; position: absolute; left: -10%; top: -60%; width: 70%; height: 120%; pointer-events: none;
  background: radial-gradient(ellipse, rgba(255,255,255,.55), rgba(255,255,255,0) 65%); }}
.shn {{ position: absolute; left: 0; top: -20%; width: 160px; height: 140%; display: block; pointer-events: none; z-index: 5;
  background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.75), rgba(255,255,255,0)); transform: translateX(-700px) skewX(-18deg); }}
.glass.mini {{ width: 370px; height: 155px; border-radius: 30px; }}
.mini u {{ position: absolute; left: 26px; top: 28px; width: 130px; height: 18px; border-radius: 9px; background: rgba(26,16,32,.18); display: block; }}
.mini s {{ position: absolute; left: 26px; top: 66px; width: 170px; height: 54px; border-radius: 14px; background: {GRAD}; opacity: .85; display: block; }}
#mn0 {{ left: 140px; top: 1185px; }} #mn1 {{ left: 570px; top: 1185px; }} #mn2 {{ left: 140px; top: 1360px; }} #mn3 {{ left: 570px; top: 1360px; }}
/* s1 */
#rays1 {{ position: absolute; left: -160px; top: 0; width: 1400px; height: 1400px; border-radius: 50%; opacity: 0;
  background: repeating-conic-gradient(rgba(255,198,224,.95) 0deg 7deg, rgba(255,198,224,0) 7deg 22deg);
  -webkit-mask-image: radial-gradient(circle, #000 0%, #000 28%, transparent 62%); mask-image: radial-gradient(circle, #000 0%, #000 28%, transparent 62%); }}
#lg1 {{ left: 200px; top: 360px; width: 680px; height: 176px; border-radius: 88px; display: flex; align-items: center; justify-content: center; }}
#lg1 img {{ width: 540px; height: auto; display: block; position: relative; z-index: 2; }}
.dst {{ position: absolute; left: 515px; top: 600px; width: 50px; height: 50px; border-radius: 50%; display: block; opacity: 0; z-index: 16;
  background: radial-gradient(circle, rgba(190,175,180,.85), rgba(190,175,180,0) 70%); }}
#spot {{ position: absolute; left: 112px; top: 318px; width: 236px; height: 236px; border-radius: 50%; z-index: 15;
  background: linear-gradient(150deg, rgba(255,255,255,.92), rgba(255,255,255,.6)); border: 3px solid #fff;
  box-shadow: 0 30px 70px rgba(30,20,40,.22), inset 0 2px 0 #fff; }}
#spl {{ position: absolute; left: 23px; top: 23px; width: 190px; height: 190px; display: block; }}
#av1 {{ position: absolute; left: 23px; top: 23px; width: 190px; height: 190px; border-radius: 50%; background: {GRAD}; display: block; opacity: 0; }}
#av1 u {{ position: absolute; left: 12px; top: 12px; width: 166px; height: 166px; border-radius: 50%; display: block; border: 6px solid #fff; box-sizing: border-box;
  background: radial-gradient(circle at 50% 38%, #fff 0 18%, transparent 19%), radial-gradient(ellipse at 50% 100%, #fff 0 38%, transparent 39%), #D6CDD2; }}
#sl1 {{ position: absolute; left: -6px; top: 108px; width: 248px; height: 20px; border-radius: 10px; background: {INK}; display: block; opacity: 0;
  box-shadow: 0 0 0 5px #fff; }}
/* s2 app */
#app2 {{ left: {PX}px; top: {PY}px; width: {PW}px; height: {PH}px; z-index: 4; }}
#ah {{ position: absolute; left: 24px; right: 24px; top: 24px; height: 66px; }}
.cb {{ position: absolute; top: 0; width: 66px; height: 66px; border-radius: 50%; background: rgba(255,255,255,.85); border: 2px solid {LINE}; display: block; }}
#hb {{ left: 0; }} #ed {{ right: 0; }}
#hb u {{ position: absolute; left: 21px; width: 22px; height: 3px; border-radius: 2px; background: {INK}; display: block; }}
#hb u:nth-child(1) {{ top: 24px; }} #hb u:nth-child(2) {{ top: 31px; }} #hb u:nth-child(3) {{ top: 38px; }}
#ed s {{ position: absolute; left: 20px; top: 20px; width: 24px; height: 24px; border: 3px solid {INK}; border-radius: 6px; display: block; }}
.acct {{ position: absolute; left: 50%; top: 2px; transform: translateX(-50%); height: 62px; padding: 0 26px 0 18px; border-radius: 31px; background: rgba(255,255,255,.88);
  border: 2px solid {LINE}; display: flex; align-items: center; gap: 12px; font: 600 28px Poppins; color: {INK}; white-space: nowrap; }}
.acct i {{ width: 34px; height: 34px; border-radius: 50%; background: {SOFT}; border: 3px solid {PINK}; display: block; }}
.acct em {{ width: 12px; height: 12px; border: solid {GREY}; border-width: 0 3px 3px 0; transform: rotate(45deg) translateY(-4px); display: block; }}
#home {{ position: absolute; left: 24px; right: 24px; top: 118px; }}
#grt {{ display: flex; align-items: center; gap: 16px; }}
#grt img, #on2 img, #on5 img, #wh4 img {{ width: 72px; height: 72px; border-radius: 50%; background: {BLUSH}; border: 2px solid #fff; object-fit: cover; object-position: 50% 30%; }}
#grt b {{ font: 600 40px Poppins; color: {INK}; }}
.lbl {{ display: block; margin: 30px 0 14px 4px; font: 600 20px Poppins; letter-spacing: 4px; color: {GREY}; }}
.tile {{ position: absolute; top: 170px; width: 384px; height: 196px; border-radius: 30px; background: rgba(255,255,255,.72); border: 2px solid {LINE}; padding: 26px; }}
#tl0 {{ left: 0; }} #tl1 {{ right: 0; }}
.tile p {{ font: 600 30px Poppins; line-height: 1.25; color: {INK}; margin-top: 18px; }}
.ic {{ width: 44px; height: 44px; display: block; }}
.ic.sp {{ background: {GRAD}; clip-path: polygon(50% 0, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0 50%, 38% 38%); }}
.ic.pn {{ background: {GRAD}; clip-path: polygon(70% 0, 100% 30%, 35% 95%, 0 100%, 5% 65%); }}
#inp2 {{ position: absolute; left: 24px; right: 24px; top: {PH - 206}px; height: 104px; border-radius: 52px; background: rgba(255,255,255,.92); border: 2px solid {LINE};
  box-shadow: 0 10px 30px rgba(110,40,80,.10); }}
#inp5 {{ left: 120px; top: 1380px; width: 840px; height: 110px; border-radius: 55px; opacity: 0; z-index: 7; }}
.pl {{ position: absolute; left: 18px; top: 50%; margin-top: -34px; width: 68px; height: 68px; border-radius: 50%; background: #F1EDEA; font: 400 44px/66px Poppins; text-align: center; color: {INK}; display: block; z-index: 2; }}
#ph2, #ph5 {{ position: absolute; left: 106px; right: 110px; top: 50%; transform: translateY(-50%); font: 400 32px Poppins; color: {INK}; white-space: pre; z-index: 2; }}
.phd {{ color: #A39C97; }}
#ph2 .tps {{ position: absolute; left: 0; top: 0; }}
.ch {{ display: none; }}
.crt {{ display: inline-block; width: 3px; height: 38px; background: {PINK}; vertical-align: -7px; margin-left: 2px; opacity: 0; }}
.snd {{ position: absolute; right: 16px; top: 50%; margin-top: -36px; width: 72px; height: 72px; border-radius: 50%; background: {INK}; display: block; z-index: 2; }}
.snd u {{ position: absolute; left: 25px; top: 20px; width: 22px; height: 22px; border: solid #fff; border-width: 5px 0 0 5px; transform: rotate(45deg); display: block; }}
.snd u:after {{ content: ""; position: absolute; left: 3px; top: 3px; width: 5px; height: 30px; background: #fff; transform: rotate(-45deg); transform-origin: 0 0; }}
#nav2 {{ position: absolute; left: 50%; bottom: 20px; margin-left: -190px; width: 380px; height: 80px; border-radius: 40px; background: {INK}; display: flex; align-items: center; justify-content: space-around; padding: 0 8px; }}
#nav2 b {{ display: flex; align-items: center; gap: 10px; font: 600 28px Poppins; color: #fff; padding: 12px 26px; border-radius: 30px; }}
#nav2 b.on {{ background: rgba(255,255,255,.14); }}
.bub {{ width: 26px; height: 22px; border: 3px solid {PINK}; border-radius: 12px; display: block; }}
.grd {{ width: 24px; height: 24px; display: block; background: linear-gradient(#fff 0 0) 0 0 / 10px 10px no-repeat, linear-gradient(#fff 0 0) 14px 0 / 10px 10px no-repeat,
  linear-gradient(#fff 0 0) 0 14px / 10px 10px no-repeat, linear-gradient(#fff 0 0) 14px 14px / 10px 10px no-repeat; opacity: .8; }}
#ub2, #ub5 {{ position: absolute; right: 24px; top: 116px; opacity: 0; }}
#ub5 {{ right: 120px; top: 650px; z-index: 7; }}
#ub2 span, #ub5 span {{ display: block; background: {INK}; color: #fff; font: 600 30px Poppins; padding: 20px 30px; border-radius: 34px 34px 10px 34px; white-space: nowrap; }}
#on2, #on5 {{ position: absolute; left: 24px; top: 210px; display: flex; align-items: center; gap: 14px; opacity: 0; }}
#on5 {{ left: 120px; top: 760px; z-index: 7; }}
#on2 img, #on5 img {{ width: 54px; height: 54px; }}
#on2 small, #on5 small {{ font: 700 22px Poppins; letter-spacing: 4px; color: {PINK}; }}
.srow {{ position: absolute; left: 32px; right: 24px; display: flex; align-items: center; gap: 18px; opacity: 0; }}
#sr0 {{ top: 288px; }} #sr1 {{ top: 342px; }} #sr2 {{ top: 396px; }} #sr3 {{ top: 450px; }}
.srow p {{ font: 400 28px Poppins; color: {GREY}; }}
.spn, .tk {{ position: relative; width: 34px; height: 34px; flex: none; display: block; }}
.spn u {{ position: absolute; width: 8px; height: 8px; border-radius: 50%; background: {PINK}; display: block; }}
.spn u:nth-child(1) {{ left: 13px; top: 0; }} .spn u:nth-child(2) {{ left: 1px; top: 21px; opacity: .6; }} .spn u:nth-child(3) {{ left: 25px; top: 21px; opacity: .3; }}
.tk {{ position: absolute; left: 0; top: 50%; margin-top: -17px; border-radius: 50%; background: {GRAD}; opacity: 0; }}
.tk b {{ position: absolute; left: 12px; top: 6px; width: 9px; height: 17px; border: solid #fff; border-width: 0 4px 4px 0; transform: rotate(45deg); display: block; }}
#cur2 {{ position: absolute; left: {PX + PW - 24 - 16 - 36 - 32}px; top: {PY + PH - 206 + 52 - 32}px; width: 64px; height: 64px; border-radius: 50%; background: rgba(26,16,32,.22); border: 4px solid {INK}; z-index: 8; opacity: 0; }}
#cur2 i {{ position: absolute; inset: -4px; border-radius: 50%; border: 4px solid {PINK}; opacity: 0; display: block; }}
#tray3 {{ left: 300px; top: 1170px; width: 660px; height: 132px; border-radius: 66px; z-index: 3; }}
.nch {{ position: absolute; left: 790px; top: 1186px; width: 150px; height: 100px; border-radius: 26px; background: #fff; border: 2px solid {LINE}; opacity: 0; z-index: 5;
  font: 700 40px/96px Poppins; text-align: center; color: {INK}; box-shadow: 0 10px 24px rgba(110,40,80,.12); }}
.rth {{ position: absolute; left: 820px; top: 1176px; width: 88px; height: 120px; border-radius: 16px; opacity: 0; z-index: 5; border: 4px solid #fff; display: block; box-shadow: 0 10px 24px rgba(110,40,80,.18); }}
.rth u {{ position: absolute; left: 32px; top: 36px; width: 0; height: 0; border-left: 24px solid #fff; border-top: 15px solid transparent; border-bottom: 15px solid transparent; display: block; }}
.rth em {{ position: absolute; left: 6px; bottom: 6px; font: 700 18px Poppins; font-style: normal; color: #fff; background: rgba(26,16,32,.5); border-radius: 8px; padding: 0 6px; }}
#lens3 {{ position: absolute; left: 196px; top: 1160px; width: 120px; height: 120px; border-radius: 50%; border: 6px solid {PINK}; opacity: 0; display: block; z-index: 10; }}
/* s4 results */
#wh4 {{ position: absolute; left: 120px; right: 120px; top: 612px; text-align: center; opacity: 0; }}
#wh4 b {{ display: inline-flex; align-items: center; gap: 12px; font: 700 34px Poppins; color: {INK}; }}
#wh4 img {{ width: 50px; height: 50px; }}
.rc {{ border-radius: 34px; z-index: 4; }}
.rc > small {{ position: absolute; left: 26px; top: 22px; font: 600 26px Poppins; color: {GREY}; }}
#rA {{ left: 120px; top: 732px; width: 410px; height: 220px; }} #rB {{ left: 550px; top: 732px; width: 410px; height: 220px; }}
#rC {{ left: 120px; top: 970px; width: 840px; height: 220px; }} #rD {{ left: 120px; top: 1208px; width: 840px; height: 220px; }}
#nA, #nB {{ position: absolute; left: 24px; top: 60px; font: 700 84px Poppins; line-height: 1; letter-spacing: -2px; color: {INK}; }}
.rc svg {{ position: absolute; left: 22px; bottom: 16px; width: 366px; height: 56px; overflow: visible; }}
.arw {{ position: absolute; right: 22px; top: 22px; width: 58px; height: 58px; border-radius: 50%; font: 700 26px/56px Poppins; font-style: normal; text-align: center; opacity: 0; display: block; }}
.arw.up {{ background: {LIME}; color: {INK}; }} .arw.dn {{ background: {SOFT}; color: {PINK}; }}
.mrow {{ position: absolute; left: 26px; right: 26px; top: 62px; display: flex; align-items: center; gap: 18px; }}
.mrow b {{ font: 700 36px Poppins; color: {INK}; }}
.pk {{ font: 600 26px Poppins; color: {PINK}; background: {BLUSH}; border: 2px solid {SOFT}; border-radius: 30px; padding: 6px 20px; opacity: 0; display: inline-block; }}
.mst, .dst4 {{ position: absolute; left: 26px; right: 26px; top: 124px; display: flex; gap: 16px; }}
.mst p, .dst4 p {{ flex: 1; background: rgba(255,255,255,.7); border: 2px solid {LINE}; border-radius: 20px; padding: 8px 18px; font: 400 21px Poppins; color: {GREY}; }}
.mst b, .dst4 b {{ display: block; font: 700 34px Poppins; color: {INK}; line-height: 1.2; }}
.dst4 {{ left: 170px; right: 230px; top: 116px; }}
.cov {{ position: absolute; left: 24px; top: 64px; width: 122px; height: 136px; border-radius: 18px; display: block; background: linear-gradient(160deg, #FFC6E0, {HOT}); border: 4px solid #fff;
  box-shadow: 0 10px 24px rgba(110,40,80,.18); }}
.cov u {{ position: absolute; left: 46px; top: 44px; width: 0; height: 0; border-left: 34px solid #fff; border-top: 22px solid transparent; border-bottom: 22px solid transparent; display: block; }}
.cov em {{ position: absolute; right: -16px; top: -16px; width: 52px; height: 52px; border-radius: 50%; background: {INK}; color: #fff; font: 700 22px/52px Poppins; font-style: normal; text-align: center; opacity: 0; }}
.cap {{ position: absolute; left: 170px; top: 72px; width: 400px; }}
.cap i {{ display: block; height: 14px; border-radius: 7px; background: rgba(26,16,32,.16); margin-bottom: 10px; }}
.cap i:nth-child(2) {{ width: 80%; }} .cap i:nth-child(3) {{ display: none; }}
/* s5 */
#bee {{ position: absolute; left: 0; top: 0; width: 120px; height: 90px; z-index: 12; overflow: visible; }}
.wg {{ transform-box: fill-box; transform-origin: 50% 100%; }}
#ouch5 {{ position: absolute; left: 600px; top: 950px; width: 160px; height: 160px; border-radius: 50%; border: 10px solid #E5243B; opacity: 0; display: block; z-index: 7; }}
/* s6 */
#cmt6 {{ position: absolute; left: 0; right: 0; top: 520px; text-align: center; font: 600 44px Poppins; letter-spacing: 10px; color: {INK}; opacity: 0; }}
#glw6 {{ position: absolute; left: 130px; top: 610px; width: 820px; height: 190px; border-radius: 34px; border: 8px solid {PINK}; opacity: 0; display: block; }}
#dm6 {{ left: 140px; top: 880px; width: 800px; height: 228px; padding: 24px 34px; }}
#dm6 small {{ position: relative; z-index: 2; font: 600 22px Poppins; letter-spacing: 5px; color: {GREY}; }}
#dm6 .lgs {{ position: absolute; right: 34px; top: 22px; width: 170px; height: auto; z-index: 2; }}
#dm6 p {{ position: relative; z-index: 2; font: 600 38px Poppins; color: {INK}; margin: 12px 0 16px; }}
.go {{ position: relative; z-index: 2; display: inline-block; font: 700 28px Poppins; letter-spacing: 2px; color: #fff; background: {GRAD}; border-radius: 34px; padding: 14px 34px; opacity: 0;
  box-shadow: 0 10px 24px rgba(226,64,199,.3); }}
#cal6 {{ position: absolute; left: 620px; top: 1240px; width: 170px; height: 156px; border-radius: 24px; background: rgba(255,255,255,.9); border: 3px solid {LINE}; overflow: hidden; opacity: 0;
  box-shadow: 0 14px 30px rgba(110,40,80,.12); text-align: center; transform-origin: 50% 0; }}
#cal6 small {{ display: block; background: {GRAD}; color: #fff; font: 700 20px Poppins; letter-spacing: 3px; padding: 9px 0; }}
#cal6 b {{ display: block; font: 70px Bebas; color: {INK}; line-height: 1.38; }}
#grain {{ position: absolute; inset: -100px; background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>");
  opacity: .05; mix-blend-mode: multiply; pointer-events: none; z-index: 30; }}
#gl3d {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 14; pointer-events: none; transform-origin: 50% 50%; }}
"""

GLOWS = ('<div id="glowall">'
         '<i class="glo" id="gw0" style="left:-380px;top:-320px;background:radial-gradient(circle,rgba(226,64,199,.30),rgba(226,64,199,0) 66%)"></i>'
         '<i class="glo" id="gw1" style="right:-400px;top:-200px;background:radial-gradient(circle,rgba(227,133,105,.34),rgba(227,133,105,0) 66%)"></i>'
         '<i class="glo" id="gw2" style="left:-400px;bottom:-320px;background:radial-gradient(circle,rgba(243,67,162,.28),rgba(243,67,162,0) 66%)"></i>'
         '<i class="glo" id="gw3" style="right:-380px;bottom:-360px;background:radial-gradient(circle,rgba(178,150,255,.30),rgba(178,150,255,0) 66%)"></i>'
         '</div><div id="dots"></div>' + OB)

# ================================================================== the 3D layer (build/three_layer.js) reads these times
T3 = {"S2": S2, "S4": S4, "S5": S5, "S6": S6, "DUR": DUR, "tlp": tlp,
      "t_gives": W("gives"), "t_wr": t_wr, "t_ig": t_ig, "t_dn": t_dn, "t_so": t_so, "t_wd": t_wd, "t_pr": t_pr}
T3 = {k: ([round(x, 3) for x in v] if isinstance(v, list) else round(v, 3)) for k, v in T3.items()}
GLYPHS = (P / "plan/glyphs.json").read_text()

html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>RESET Day 2 (concept A): your 2026 Instagram Wrapped from Creedom 9x16</title>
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
