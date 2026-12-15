"""Creator Reset 2027, Day 2 of 20, concept B: "Your 2026 Instagram Wrapped, made by Creedom" in the look of a
year-in-review story (dark grain, rippling gradient rings, huge wide type, count-ups with a praise word, story bars,
a share card) in Creedom's colours (logo gradient #E240C7 -> #E16972 -> #E38569, Cree pink #F343A2, soft pink
#FFC6E0, lilac) with Creators 100X lime #CCFB79 as the accent. No Spotify / Instagram / ChatGPT logos or fonts.

Fonts: Unbounded (OFL, assets/fonts) for the big type, Poppins for small text. Cree is used only as the approved
poses (assets/img/cree_*.png, copied from brands/creedom/cree, never redrawn or recoloured).

Scenes (times follow plan/words.json; length = last word + 1.5 s):
  S1 hook     a glossy 3D gradient record with orbiting rings; on "doesn't" it scratches to a stop and goes dark;
              on "Creedom" it flips back to colour, the Creedom logo blooms and Cree pops out waving
  S2 type     "TYPE:" + a dark-glass chat pill types "Send my 2026 Wrapped", send: a 3D "2026" flies at the camera
  S3 Cree     Cree with the magnifier, numbers fly into the lens, reels sweep past, a "CREE · ON IT" status list
              ticks (the real Creedom steps), then four story cards deal out
  C1-C4       story cards: 15,000 followers gained, 2,100 lost (3D count-ups with a praise word), peak month
              (3D bars + "YOUR PEAK"), most played reel (3D reel card + 4.8K plays). Story bars on top.
  S5 twist    "Why didn't my last reel work?" in a glass bubble; on "stings" a bee stings Cree (shock pose)
  S6 CTA      COMMENT + WRAPPED keycaps, the share card, the DM with the link, DAY 3 tomorrow
  loop        the last beat turns back into the opening record
Writes index.html and plan/sfx_events.json.
"""
import json
import math
import pathlib
import random

P = pathlib.Path(__file__).resolve().parent.parent
WORDS = json.loads((P / "plan/words.json").read_text())
BG, WHITE, GREY = "#120E14", "#FFF4F8", "#B9AEB8"
PINK, MAG, CORAL, PEACH, SOFT, LILAC, LIME = "#F343A2", "#E240C7", "#E16972", "#E38569", "#FFC6E0", "#B79CFF", "#CCFB79"
GREEN, VIOLET, BLUE, RED = "#1ED760", "#9B5CFF", "#4B3BFF", "#FF4B3E"   # year-in-review story colours (owner cleared Spotify branding)
GRAD = f"linear-gradient(120deg, {MAG} 0%, {CORAL} 55%, {PEACH} 100%)"      # the Creedom logo gradient

# "|" marks where the on-screen headline changes to its next phrase
SCRIPT_RAW = ('Spotify gives you a Wrapped. | Instagram doesn\'t... | so ask Creedom for yours. | Type: | '
              '"Send my 2026 Wrapped." | Cree checks your numbers, | looks up your reels... | and lays it all out. | '
              'Followers gained. | Followers lost. | Your peak month. | Your most played reel. | Then ask... | '
              '"Why didn\'t my last reel work?" | That one stings. | '
              "Comment WRAPPED and I'll send you the link.").split()
SCRIPT, BREAK = [], set()
for tok in SCRIPT_RAW:
    if tok == "|":
        BREAK.add(len(SCRIPT))
    else:
        SCRIPT.append(tok)
assert len(SCRIPT) == len(WORDS), (len(SCRIPT), len(WORDS))
DUR = round(WORDS[-1]["e"] + 1.5, 2)
KEY = {"wrapped", "creedom", "yours", "2026", "numbers", "reels", "out", "gained", "lost", "peak", "played", "work", "stings"}


def norm(w):
    return w.lower().strip(',.!?:"')


def W(word, nth=0):
    """Start time of the nth script word equal to `word` (case-insensitive, punctuation ignored)."""
    return [WORDS[i]["s"] for i, w in enumerate(SCRIPT) if norm(w) == word.lower()][nth]


def WE(word, nth=0):
    return [WORDS[i]["e"] for i, w in enumerate(SCRIPT) if norm(w) == word.lower()][nth]


S2, S3 = W("type") - 0.08, W("cree") - 0.08
C1, C2, C3, C4 = W("followers") - 0.08, W("followers", 1) - 0.08, W("your", 2) - 0.08, W("your", 3) - 0.08
S5, S6 = W("then") - 0.08, W("comment") - 0.08
tlp = DUR - 0.42
STORY = [(S3, C1), (C1, C2), (C2, C3), (C3, C4), (C4, S5), (S5, S6)]     # story bar segments

TL, SFX, EARLY = [], [], {}
H, OVER, SPK = [], [], [0]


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


def punch(sel, t, s=1.08):
    to(sel, {"scale": s}, {"scale": 1}, t, 0.3, "power2.out", pre=False)


def shake(t, amp=4, dur=0.24):
    for k in range(8):
        a = amp * (1 - k / 8)
        st("#cam", {"x": round(a * math.sin(k * 2.4), 1), "y": round(a * math.cos(k * 1.9), 1)}, t + k * dur / 8)
    st("#cam", {"x": 0, "y": 0}, t + dur)


def bob(sel, t0, t1, amp=8, per=1.2, prop="y"):
    n = int((t1 - t0) / (per / 2))
    if n >= 2:
        to(sel, {prop: 0}, {prop: -amp}, t0, per / 2, "sine.inOut", pre=False, rep=n - 1)


def scene(id_, html, t0, t1, first=False):
    """Story-style cut: in fast (scale settles), out fast."""
    H.append(f'<div class="sc" id="{id_}">{html}</div>')
    if not first:
        to(f"#{id_}", {"opacity": 0, "scale": 1.08}, {"opacity": 1, "scale": 1}, t0, 0.22, "power3.out")
    to(f"#{id_}", {"opacity": 1}, {"opacity": 0}, t1 - 0.1, 0.1, "power2.in", pre=False)
    hide(f"#{id_}", t1)


def sparkle(t, x, y, n=7, r=130, cols=(PINK, LIME)):
    """A burst of 4-point stars around (x, y)."""
    k0 = SPK[0]
    rd = random.Random(k0)
    for k in range(n):
        i = k0 + k
        a = 2 * math.pi * k / n + rd.uniform(-0.3, 0.3)
        sz = rd.randint(18, 36)
        H.append(f'<svg class="spk" id="sp{i}" viewBox="0 0 10 10" style="left:{x - sz // 2}px;top:{y - sz // 2}px;width:{sz}px;height:{sz}px">'
                 f'<path d="M5 0L6.2 3.8L10 5L6.2 6.2L5 10L3.8 6.2L0 5L3.8 3.8Z" fill="{cols[k % len(cols)]}"/></svg>')
        dx, dy = round(math.cos(a) * r * rd.uniform(0.7, 1.1)), round(math.sin(a) * r * rd.uniform(0.7, 1.1))
        to(f"#sp{i}", {"opacity": 0, "x": 0, "y": 0, "scale": 0.2, "rotation": 0},
           {"opacity": 1, "x": dx * 0.7, "y": dy * 0.7, "scale": 1, "rotation": 90}, t, 0.22, "power2.out")
        to(f"#sp{i}", {"opacity": 1, "x": dx * 0.7, "y": dy * 0.7, "scale": 1, "rotation": 90},
           {"opacity": 0, "x": dx, "y": dy, "scale": 0.3, "rotation": 180}, t + 0.22, 0.35, "power2.in", pre=False)
    SPK[0] += n


RNG = [0]


def ripple(x, y, size, t, col=PINK, d=0.6, w=6):
    """An expanding ring (a pulse)."""
    i = RNG[0]; RNG[0] += 1
    H.append(f'<i class="rng" id="rg{i}" style="left:{x - size // 2}px;top:{y - size // 2}px;width:{size}px;height:{size}px;border-color:{col};border-width:{w}px"></i>')
    to(f"#rg{i}", {"opacity": 0.9, "scale": 0.25}, {"opacity": 0, "scale": 1.5}, t, d, "power2.out", pre=False)


def cree(cid, pose, x, y, w, extra=""):
    """An approved Cree pose (PNG, 820x820 with transparent margin). Only moved, scaled or rotated."""
    return f'<img class="cree" id="{cid}" src="assets/img/cree_{pose}.png" style="left:{x}px;top:{y}px;width:{w}px;height:{w}px;{extra}">'


def glass(id_, x, y, w, h, r=40, extra="", inner=""):
    return f'<div class="glass" id="{id_}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{r}px;{extra}">{inner}</div>'


# ================================================================== S1 hook: the record; doesn't; ask Creedom
# The record and its rings are 3D (group "disc"); the DOM adds the logo bloom, Cree and pulses.
t_wr, t_ig, t_dn, t_so, t_cr = W("wrapped"), W("instagram"), W("doesn't"), W("so"), W("creedom")
tiles = "".join(f'<i style="background:linear-gradient(150deg,{a},{b})"></i>' for a, b in
                ((GREY, "#5a5360"), ("#6d6573", GREY), ("#4a4450", "#7b7380"), ("#7b7380", "#4a4450"), (GREY, "#6d6573"),
                 ("#5a5360", GREY), ("#6d6573", "#4a4450"), ("#4a4450", GREY), (GREY, "#5a5360")))
scene("s1", '<div id="glow1"></div><div id="glow1b"></div>'
      f'<div id="ig1"><div id="igh"><i></i><b></b><b></b></div><div id="igg">{tiles}</div><i id="igx"></i></div>'
      '<div id="lgw1"><img id="logo1" src="assets/img/creedom_logo.png"></div>', 0, S2, first=True)
OVER.append(cree("cr1", "wave", 540, 560, 380, "opacity:0"))
sfx("boom", 0, -6); sfx("pop", 0.05, -2)
ripple(540, 690, 900, 0.02, LIME, 0.7); ripple(540, 690, 700, 0.1, GREEN, 0.7)
sfx("pop", t_wr, -2); ripple(540, 690, 1000, t_wr, GREEN, 0.6); sparkle(t_wr + 0.05, 540, 690, n=8, r=380, cols=(GREEN, LIME, VIOLET))
to("#cam", {"scale": 1.05}, {"scale": 1}, t_wr, 0.35, "power3.out", pre=False)
# "Instagram": a generic profile grid (no logo) takes the stage; "doesn't": a red X stamps it; the disc drains
to("#ig1", {"opacity": 0, "x": 420, "rotation": 14, "scale": 0.7}, {"opacity": 1, "x": 0, "rotation": -3, "scale": 1}, t_ig - 0.05, 0.4, "back.out(1.5)")
sfx("whoosh", t_ig - 0.12, -8)
to("#igx", {"opacity": 0, "scale": 2.4, "rotation": -20}, {"opacity": 1, "scale": 1, "rotation": 0}, t_dn + 0.05, 0.22, "power4.in")
sfx("scratch", t_dn - 0.1, -4); sfx("boom", t_dn + 0.26, -14); shake(t_dn + 0.27, 10)
to("#ig1", {"opacity": 1, "y": 0, "rotation": -3}, {"opacity": 0, "y": 700, "rotation": 18}, t_so - 0.1, 0.4, "power3.in", pre=False)
to("#glow1", {"opacity": 0.9}, {"opacity": 0.12}, t_dn - 0.1, 0.4, "power2.out")
to("#glow1", {"opacity": 0.12}, {"opacity": 0}, t_cr, 0.3, "power2.out", pre=False)
to("#glow1b", {"opacity": 0}, {"opacity": 1}, t_cr, 0.35, "power2.out")
to("#lgw1", {"opacity": 0, "scale": 0.4, "y": 40}, {"opacity": 1, "scale": 1, "y": 0}, t_cr + 0.05, 0.45, "back.out(1.8)")
sfx("shimmer", t_cr - 0.05, -8); sparkle(t_cr + 0.15, 540, 1010, n=10, r=330, cols=(MAG, PEACH, LIME))
to("#cr1", {"opacity": 0, "y": 220, "scale": 0.4, "rotation": -12}, {"opacity": 1, "y": 0, "scale": 1, "rotation": 0}, W("for") - 0.1, 0.45, "back.out(1.7)")
sfx("pop", W("for") - 0.05, 0); sfx("swish", W("for") - 0.15, -6)
to("#cr1", {"rotation": -5}, {"rotation": 5}, W("for") + 0.4, 0.3, "sine.inOut", pre=False, rep=int((S2 - W("for") - 0.6) / 0.3))
to("#cr1", {"opacity": 1}, {"opacity": 0}, S2 - 0.12, 0.12, "power2.in", pre=False)
to("#lgw1", {"opacity": 1}, {"opacity": 0}, S2 - 0.12, 0.12, "power2.in", pre=False)
ripple(540, 600, 1100, t_cr, MAG, 0.7, 8)

# ================================================================== S2 type: the glass chat pill, send, 2026 flies out
t_snd = WE("wrapped", 1) + 0.1
scene("s2", glass("pill2", 120, 980, 840, 150, 75, inner='<i id="plus2"></i><i id="crt2"></i><i id="snd2"><u></u></i>')
      + '<div id="sb2"><span>Send my 2026 Wrapped</span></div>'
      + cree("cr2", "phone", 400, 1090, 300), S2, S3)
to("#pill2", {"opacity": 0, "y": 80, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1}, S2 + 0.02, 0.35, "back.out(1.6)")
pop("#cr2", S2 + 0.15, 0.35, 0.6)
to("#cr2", {"rotation": -3}, {"rotation": 3}, S2 + 0.5, 0.25, "sine.inOut", pre=False, rep=int((t_snd - S2 - 0.5) / 0.25))
to("#crt2", {"opacity": 1}, {"opacity": 0}, S2 + 0.3, 0.12, "none", rep=int((t_snd - S2 - 0.3) / 0.12) | 1, pre=False)
sfx("typing", W("send") - 0.02, 2)
to("#snd2", {"scale": 1}, {"scale": 1.12}, S2 + 0.4, 0.3, "sine.inOut", pre=False, rep=int((t_snd - S2 - 0.7) / 0.3) | 1)
punch("#snd2", t_snd, 1.35); sfx("click", t_snd, 4); ripple(888, 1055, 220, t_snd, LIME, 0.45)
to("#sb2", {"opacity": 0, "y": 230, "scale": 0.7}, {"opacity": 1, "y": 0, "scale": 1}, t_snd + 0.02, 0.3, "back.out(1.6)")
sfx("swish", t_snd, -4)
to("#pill2, #cr2", {"opacity": 1, "y": 0}, {"opacity": 0, "y": 120}, t_snd + 0.06, 0.15, "power2.in", pre=False)
sfx("whoosh", t_snd + 0.1, -6)

# ================================================================== S3 Cree checks your numbers, looks up your reels, lays it all out
t_ck, t_lk, t_ly = W("checks"), W("looks"), W("lays")
LX, LY = 320 + 440 * 0.27, 690 + 440 * 0.39            # the magnifier lens on screen (pose "mag", 440 px wide)
NUMS = ["+312", "1.2K", "98", "4.8K", "15K", "+27", "2.1K", "640", "+1", "8.9K", "53", "12K"]
rows = [("Checking your account numbers", t_ck), ("Looking up your reels", t_lk), ("Laying it out", t_ly)]
status = ('<div id="st3h"><i></i>CREE · ON IT</div>'
          + "".join(f'<div class="srow" id="sr{k}"><b class="sck"><u></u></b><span>{txt}</span></div>' for k, (txt, _) in enumerate(rows)))
thumbs = "".join(f'<div class="rth" id="rt{k}" style="background:linear-gradient(165deg,{c1},{c2})"><i class="tpl"></i><b>{v}</b></div>'
                 for k, (c1, c2, v) in enumerate(((LILAC, PINK, "12K"), (PEACH, MAG, "4.8K"), (LIME, LILAC, "980"),
                                                  (PINK, PEACH, "2.3K"), (MAG, LILAC, "640"), (CORAL, LIME, "7.1K"))))
deal = [(LIME, "15K"), (PINK, "2.1K"), (PEACH, "OCT"), (LILAC, "4.8K")]
mcards = "".join(f'<div class="mc" id="mc{k}" style="background:linear-gradient(160deg,{c},{BG} 160%)"><b>{v}</b><i></i><i></i></div>'
                 for k, (c, v) in enumerate(deal))
nums = "".join(f'<b class="np" id="np{k}" style="color:{(LIME, SOFT, WHITE, PEACH)[k % 4]}">{v}</b>' for k, v in enumerate(NUMS))
scene("s3", thumbs + cree("cr3", "mag", 320, 690, 440) + nums + glass("st3", 150, 1170, 780, 270, 36, inner=status) + mcards, S3, C1)
pop("#cr3", S3 + 0.05, 0.4, 0.5); sfx("pop", S3 + 0.05, 0)
to("#cr3", {"rotation": -4}, {"rotation": 4}, S3 + 0.5, 0.4, "sine.inOut", pre=False, rep=int((t_ly - S3 - 0.5) / 0.4))
to("#st3", {"opacity": 0, "y": 60}, {"opacity": 1, "y": 0}, t_ck - 0.05, 0.3, "back.out(1.5)")
for k, (txt, tk) in enumerate(rows):
    to(f"#sr{k}", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0}, tk, 0.25, "power3.out")
    tdone = rows[k + 1][1] - 0.05 if k < 2 else tk + 0.45
    to(f"#sr{k} .sck", {"rotation": 0}, {"rotation": 360}, tk, 0.5, "none", pre=False, rep=max(0, int((tdone - tk) / 0.5) - 1), yoyo=False)
    st(f"#sr{k} .sck", {"rotation": 0, "backgroundColor": LIME, "borderColor": LIME}, tdone)
    pop(f"#sr{k} .sck u", tdone, 0.22, 0.2)
    sfx("click", tdone, 2)
rd3 = random.Random(3)
for k in range(len(NUMS)):                                  # numbers stream into the lens
    a = rd3.uniform(0, 2 * math.pi)
    sx, sy = 540 + math.cos(a) * 640, 900 + math.sin(a) * 640
    tk = t_ck + 0.05 + k * (t_lk - t_ck - 0.25) / len(NUMS)
    to(f"#np{k}", {"opacity": 0, "x": sx - LX, "y": sy - LY, "scale": 1.3},
       {"opacity": 1, "x": (sx - LX) * 0.45, "y": (sy - LY) * 0.45, "scale": 1}, tk, 0.16, "power2.out")
    to(f"#np{k}", {"opacity": 1, "x": (sx - LX) * 0.45, "y": (sy - LY) * 0.45, "scale": 1},
       {"opacity": 0, "x": 0, "y": 0, "scale": 0.15}, tk + 0.16, 0.3, "power2.in", pre=False)
sfx("counter", t_ck, -16)
for k in range(6):                                          # reels sweep past behind Cree
    tk = t_lk - 0.05 + k * 0.12
    to(f"#rt{k}", {"opacity": 1, "x": 1180, "rotation": 8}, {"opacity": 1, "x": -260, "rotation": -8}, tk, 0.9, "power1.inOut")
    pop(f"#rt{k} b", tk + 0.35, 0.2, 0.3)
sfx("whoosh", t_lk - 0.1, -14)
to("#st3", {"opacity": 1, "scale": 1}, {"opacity": 0, "scale": 0.85}, t_ly + 0.5, 0.22, "power2.in", pre=False)
to("#cr3", {"y": 0, "scale": 1}, {"y": -90, "scale": 0.85}, t_ly - 0.05, 0.35, "back.out(1.6)", pre=False)
FAN = [(-1.5, -14), (-0.5, -5), (0.5, 5), (1.5, 14)]
for k, (dx, rot) in enumerate(FAN):                         # four story cards deal out of Cree
    tk = t_ly + 0.55 + 0.1 * k
    to(f"#mc{k}", {"opacity": 0, "x": 0, "y": -160, "rotation": 0, "scale": 0.3},
       {"opacity": 1, "x": dx * 190, "y": abs(dx) * 22, "rotation": rot, "scale": 1}, tk, 0.32, "back.out(1.5)")
    sfx("pop", tk, -2)
to("#mc0", {"scale": 1, "x": -285, "y": 33, "rotation": -14}, {"scale": 9, "x": 0, "y": -420, "rotation": 0}, C1 - 0.28, 0.3, "power3.in", pre=False)
sfx("riser", C1 - 1.3, -10); sfx("whoosh", C1 - 0.3, -8)

# ================================================================== story cards (C1-C4): count-ups (3D), peak bars (3D), reel (3D)
PRAISE1 = [("Not bad", 0.0), ("Okay!", 0.35), ("Look at you", 0.75)]
PRAISE2 = [("Eh.", 0.0), ("It happens.", 0.55)]
t_c1, t_c2, t_c4 = W("followers") + 0.02, W("followers", 1) + 0.02, W("most") + 0.05
CNT = 0.95                                                   # count-up length
scene("c1", '<b class="praise" id="pr1">Not bad</b><small class="kick" id="kk1">We kept a tally.</small>', C1, C2)
scene("c2", '<b class="praise" id="pr2">Eh.</b><small class="kick" id="kk2">We counted these too.</small>', C2, C3)
enter("#kk1", C1 + 0.55, 16, 0.3); enter("#kk2", C2 + 0.55, 16, 0.3)
scene("c3", "".join(f'<div class="blab" id="bl{k}" style="left:{x - 110}px"><small>{m}</small><b>{v}</b></div>'
                    for k, (x, m, v) in enumerate(((300, "SEP", "380K"), (540, "OCT", "910K"), (780, "NOV", "290K"))))
      + '<b class="pkp" id="pk3">YOUR PEAK</b><small id="vw3">views per month</small>', C3, C4)
scene("c4", '<b id="pl4">PLAYS</b>', C4, S5)
for sel, pr, t0 in (("#pr1", PRAISE1, t_c1), ("#pr2", PRAISE2, t_c2)):
    to(sel, {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, t0, 0.25, "back.out(2)")
    for txt, dt in pr[1:]:
        st(sel, {"textContent": txt}, t0 + dt * CNT / 0.75)
        punch(sel, t0 + dt * CNT / 0.75, 1.18)
        sfx("click", t0 + dt * CNT / 0.75, 0)
sfx("counter", t_c1, -8); sfx("pop", t_c1 + CNT, 0); sparkle(t_c1 + CNT, 540, 830, n=10, r=430, cols=(LIME, PINK, PEACH))
sfx("counter", t_c2, -8); sfx("pop", t_c2 + CNT, 0)
t_pk = W("peak")
for k in range(3):
    enter(f"#bl{k}", C3 + 0.15 + 0.1 * k, 20, 0.3)
    sfx("click", C3 + 0.12 + 0.1 * k, -2)
to("#pk3", {"opacity": 0, "y": 40, "scale": 0.5}, {"opacity": 1, "y": 0, "scale": 1}, t_pk + 0.1, 0.35, "back.out(2.4)")
st("#bl1 b", {"color": LIME}, t_pk + 0.1); punch("#bl1", t_pk + 0.1, 1.15)
sfx("success", t_pk + 0.1, -4); sparkle(t_pk + 0.2, 540, 640, n=9, r=240, cols=(LIME, PINK))
enter("#vw3", C3 + 0.5, 10, 0.3)
to("#pl4", {"opacity": 0, "x": 30}, {"opacity": 1, "x": 0}, t_c4 + 0.2, 0.3, "power3.out")
sfx("whoosh", C4 - 0.05, -10); sfx("counter", t_c4, -10); sfx("pop", t_c4 + CNT, 0)
sparkle(t_c4 + CNT, 770, 760, n=8, r=200, cols=(PEACH, LIME))
for c in (C1, C2, C3, C4):
    sfx("swish", c - 0.12, -6)
    ripple(540, 900, 1300, c, (LIME, PINK, PEACH, LILAC)[[C1, C2, C3, C4].index(c)], 0.6, 10)
sfx("riser", S5 - 1.4, -16)

# ================================================================== S5 the twist: the question; on "stings" a bee stings Cree
t_ask, t_q, t_bee, t_st = W("ask") - 0.05, W("why") - 0.05, W("that") - 0.3, W("stings") + 0.05
scene("s5", glass("qb5", 120, 480, 840, 420, 48, inner='<i id="qt5"></i><small id="qy5">YOU · NOW</small>')
      + cree("cr5", "sad", 340, 900, 400) + cree("cr5s", "shock", 340, 900, 400, "opacity:0")
      + '<svg id="bee" viewBox="0 0 120 90"><ellipse class="wg" id="wg1" cx="52" cy="22" rx="20" ry="26" fill="rgba(230,240,255,.85)" stroke="#120E14" stroke-width="4"/>'
      '<ellipse class="wg" id="wg2" cx="74" cy="24" rx="17" ry="22" fill="rgba(230,240,255,.85)" stroke="#120E14" stroke-width="4"/>'
      '<ellipse cx="60" cy="54" rx="40" ry="28" fill="#FFD24A" stroke="#120E14" stroke-width="5"/>'
      '<path d="M48 28 Q40 54 48 80 M66 27 Q58 54 66 81" stroke="#120E14" stroke-width="10" fill="none"/>'
      '<circle cx="92" cy="48" r="5" fill="#120E14"/><path d="M20 54 L4 58 L20 62 Z" fill="#120E14"/></svg>'
      '<i id="ouch5"></i>', S5, S6)
to("#qb5", {"opacity": 0, "y": 80, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1}, t_q - 0.2, 0.35, "back.out(1.6)")
enter("#qy5", t_q - 0.05, 10, 0.25)
sfx("pop", t_q - 0.2, 0); sfx("typing", t_q, -6)
pop("#cr5", S5 + 0.1, 0.35, 0.6); sfx("pop", S5 + 0.1, -4)
to("#cr5", {"rotation": -3}, {"rotation": 3}, S5 + 0.5, 0.45, "sine.inOut", pre=False, rep=int((t_st - S5 - 0.5) / 0.45))
BEEPATH = [(1180, 620), (900, 760), (980, 920), (760, 980), (820, 1080), (640, 1100)]
for k in range(len(BEEPATH) - 1):
    (x0, y0), (x1, y1) = BEEPATH[k], BEEPATH[k + 1]
    tk = t_bee + (t_st - t_bee) * k / (len(BEEPATH) - 1)
    to("#bee", {"x": x0, "y": y0, "rotation": -8 if k % 2 else 8}, {"x": x1, "y": y1, "rotation": 8 if k % 2 else -8}, tk,
       (t_st - t_bee) / (len(BEEPATH) - 1), "sine.inOut", pre=(k == 0))
to("#wg1, #wg2", {"scaleY": 1}, {"scaleY": 0.3}, t_bee, 0.04, "none", pre=False, rep=int((S6 - t_bee) / 0.04))
sfx("buzz", t_bee, -6)
to("#bee", {"x": 640, "y": 1100, "rotation": 0}, {"x": 1200, "y": 300, "rotation": -30}, t_st + 0.15, 0.6, "power2.in", pre=False)
st("#cr5", {"opacity": 0}, t_st); st("#cr5s", {"opacity": 1}, t_st)
to("#cr5s", {"y": 0}, {"y": -60}, t_st + 0.02, 0.16, "power2.out", pre=False, rep=1)
to("#cr5s", {"rotation": -5}, {"rotation": 5}, t_st + 0.35, 0.06, "sine.inOut", pre=False, rep=7)
to("#ouch5", {"opacity": 0.95, "scale": 0.3}, {"opacity": 0, "scale": 1.9}, t_st, 0.45, "power2.out")
sfx("boom", t_st, -8); sfx("glitch", t_st, -6); shake(t_st + 0.02, 9)
for k in range(6):                                          # the question glitches on the sting
    st("#hl13", {"x": (-14, 12, -8, 6, -3, 0)[k], "textShadow": ("6px 0 #E240C7, -6px 0 #CCFB79" if k < 5 else "none")}, t_st + 0.05 * k)

# ================================================================== S6 end card: COMMENT WRAPPED -> the share card -> the DM
t_wd, t_dm, t_lk2 = W("wrapped", 2) - 0.12, W("send") - 0.2, W("link")
stats = "".join(f'<div class="sm"><small>{l}</small><b>{v}</b></div>' for l, v in
                (("FOLLOWERS GAINED", "15K"), ("FOLLOWERS LOST", "2.1K"), ("PEAK MONTH", "OCT"), ("MOST PLAYED", "4.8K")))
scene("s6", '<div id="cmt6">COMMENT</div><i id="glw6"></i>'
      f'<div id="sum6"><div id="sumh"><b>@your_page</b><small>2026 WRAPPED</small></div><div id="sumg">{stats}</div>'
      '<div id="sumf"><b class="lgo"></b></div></div>'
      + cree("cr6", "cheer", 720, 440, 240)
      + glass("dm6", 150, 1300, 780, 112, 56, inner='<i id="dmav"></i><div id="dmt"><small>DM · NOW</small><b>Here\'s your Wrapped link</b></div><i id="dmar"></i>')
      + '<b id="d36">TOMORROW · DAY 3</b>', S6, DUR + 1)
enter("#cmt6", S6, 20, 0.25)
to("#sum6", {"opacity": 0, "y": 160, "rotation": -6, "scale": 0.85}, {"opacity": 1, "y": 0, "rotation": -2, "scale": 1}, S6 + 0.15, 0.45, "back.out(1.5)")
sfx("whoosh", S6 + 0.1, -10)
to("#cr6", {"opacity": 0, "y": 160, "scale": 0.4}, {"opacity": 1, "y": 0, "scale": 1}, S6 + 0.45, 0.4, "back.out(1.8)")
sfx("pop", S6 + 0.45, 0)
to("#cr6", {"rotation": -6}, {"rotation": 6}, S6 + 0.9, 0.35, "sine.inOut", pre=False, rep=int((tlp - S6 - 1.0) / 0.35))
for k in range(4):
    to(f".sm:nth-child({k + 1})", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, S6 + 0.4 + 0.08 * k, 0.25, "power3.out")
for i in range(7):
    sfx("click", t_wd + 0.06 * i, 0)
sfx("pop", t_wd + 0.45, 2); sparkle(t_wd + 0.5, 540, 430, n=10, r=380)
to("#dm6", {"opacity": 0, "y": 80, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1}, t_dm, 0.35, "back.out(1.6)")
sfx("notif", t_dm + 0.05, -2)
to("#dmar", {"x": 0}, {"x": 10}, t_lk2, 0.2, "sine.inOut", pre=False, rep=int((tlp - t_lk2) / 0.2) - 1)
to("#d36", {"opacity": 0, "scale": 0.6}, {"opacity": 1, "scale": 1}, t_lk2 + 0.25, 0.3, "back.out(2)")
sfx("pop", t_lk2 + 0.25, -4)
to("#glw6", {"opacity": 0.7, "scale": 1}, {"opacity": 0, "scale": 1.12}, t_wd + 0.6, 0.7, "power2.out", pre=False, rep=int((tlp - t_wd - 0.8) / 0.7))

# loop: a gradient wipe, then the opening frame again (the 3D record returns to its frame-0 pose)
H.append('<i class="wp" id="wpE"></i><i class="wp lm" id="wpF"></i>')
to("#wpE", {"x": 0}, {"x": 3000}, tlp - 0.2, 0.44, "power2.inOut")
to("#wpF", {"x": 0}, {"x": 3000}, tlp - 0.14, 0.44, "power2.inOut")
hide("#s6", tlp)
sfx("whoosh", tlp - 0.22, -10)

# ================================================================== story bars (top) + series tag + honest note
segs = "".join(f'<i class="seg"><u id="sgf{k}"></u></i>' for k in range(len(STORY)))
H.append(f'<div id="bars">{segs}</div>')
# owner, Dec 15: no "Creator Reset" series line in the videos or covers (the Creedom logo stays, top right)
H.append('<div id="tag"><span></span><b class="lgo"></b></div>')
to("#bars", {"opacity": 0}, {"opacity": 1}, S3, 0.25, "power2.out")
to("#bars", {"opacity": 1}, {"opacity": 0}, S6 - 0.1, 0.2, "power2.out", pre=False)
for k, (a, b) in enumerate(STORY):
    to(f"#sgf{k}", {"scaleX": 0}, {"scaleX": 1}, a, b - a, "none")
to("#tag", {"opacity": 0}, {"opacity": 1}, S2, 0.3, "power2.out")
to("#tag", {"opacity": 1}, {"opacity": 0}, S6 - 0.1, 0.2, "power2.out", pre=False)

# ================================================================== background palettes (rippling rings + blobs), crossfaded per beat
PAL = {   # name: (ring colours top, ring colours bottom, blob colours)
    "S": ((GREEN, LIME, VIOLET, GREEN), (VIOLET, GREEN, BLUE, LIME), (GREEN, VIOLET, LIME)),
    "A": ((MAG, CORAL, PEACH, SOFT), (PEACH, MAG, LILAC, CORAL), (MAG, PEACH, LILAC)),
    "B": ((LILAC, PINK, SOFT, MAG), (PINK, LILAC, MAG, SOFT), (LILAC, PINK, MAG)),
    "C": ((LIME, GREEN, MAG, VIOLET), (MAG, LIME, GREEN, PINK), (LIME, GREEN, MAG)),
    "D": ((PEACH, RED, SOFT, BLUE), (BLUE, PEACH, RED, SOFT), (RED, BLUE, PEACH)),
}
SEQ = [(0, "S"), (W("creedom"), "A"), (S3, "B"), (C1, "C"), (C2, "B"), (C3, "D"), (C4, "C"), (S5, "B"), (S6, "A"), (tlp, "S")]


def rgba(h, a):
    return f"rgba({int(h[1:3], 16)},{int(h[3:5], 16)},{int(h[5:7], 16)},{a})"


BGL = []
for name, (top, bot, blobs) in PAL.items():
    def rip(cols, cid):
        stops = ", ".join(f"{rgba(c, 0.72)} {k * 60}px" for k, c in enumerate(cols + cols[:1]))
        return f'<i class="rip" id="{cid}" style="background:repeating-radial-gradient(circle, {stops})"></i>'
    bl = "".join(f'<i class="blob" id="bb{name}{k}" style="background:radial-gradient(circle,{rgba(c, .75)},{rgba(c, 0)} 66%)"></i>'
                 for k, c in enumerate(blobs))
    BGL.append(f'<div class="bgl" id="bg{name}">{rip(list(top), "rt" + name)}{rip(list(bot), "rb" + name)}{bl}</div>')
    to(f"#rt{name}", {"scale": 1, "rotation": 0}, {"scale": 1.14, "rotation": 6}, 0, 1.6, "sine.inOut", rep=int(DUR / 1.6) + 1)
    to(f"#rb{name}", {"scale": 1.1, "rotation": 0}, {"scale": 1, "rotation": -6}, 0, 1.9, "sine.inOut", rep=int(DUR / 1.9) + 1)
    for k, (dx, dy) in enumerate(((160, 60), (-140, -80), (120, -60))):
        to(f"#bb{name}{k}", {"x": 0, "y": 0, "scale": 1}, {"x": dx, "y": dy, "scale": 1.25}, 0.2 * k, 2.2 + 0.4 * k, "sine.inOut", rep=int(DUR / 2.2) + 1)
cur = "S"
st("#bgS", {"opacity": 1}, 0)
for t, name in SEQ[1:]:
    if name != cur:
        to(f"#bg{name}", {"opacity": 0}, {"opacity": 1}, t - 0.1, 0.3, "power2.out", pre=False)
        to(f"#bg{cur}", {"opacity": 1}, {"opacity": 0}, t - 0.1, 0.3, "power2.out", pre=False)
        cur = name
for t in (t_dn - 0.1,):                                     # "doesn't": the colour drains for a beat
    to("#bgall", {"opacity": 1}, {"opacity": 0.25}, t, 0.35, "power2.out", pre=False)
    to("#bgall", {"opacity": 0.25}, {"opacity": 1}, t_cr, 0.3, "power2.out", pre=False)
for k in range(int(DUR * 12)):                               # film grain boils at 12 fps
    st("#grain", {"backgroundPosition": f"{random.Random(k).randint(0, 400)}px {random.Random(k + 99).randint(0, 400)}px"}, k / 12)

# ================================================================== the spoken words as the headline (wide type, centred)
#                 chunk: (top px, font px, style)  style: hl = headline, pill = typed into the chat pill, q = in the glass bubble
CH_STYLE = {0: (1130, 80, "hl"), 1: (1130, 80, "hl"), 2: (1130, 80, "hl"), 3: (560, 150, "hl"), 4: (1031, 44, "pill"),
            5: (330, 66, "hl"), 6: (330, 66, "hl"), 7: (330, 66, "hl"), 8: (1010, 84, "lab"), 9: (1010, 84, "lab"),
            10: (340, 84, "hl"), 11: (1150, 76, "lab"), 12: (330, 84, "hl"), 13: (560, 66, "q"), 14: (330, 84, "hl")}


def disp(tok, style):
    if style == "pill":
        return tok.strip('".'), ""
    w = tok.strip(',!?:"')
    if w.endswith(".") and not w.endswith("..."):
        w = w[:-1]
    return w.upper(), ("key" if norm(tok) in KEY else "")


caps, CAPT = [], []
cw = [(SCRIPT[i], WORDS[i]["s"], WORDS[i]["e"]) for i in range(len(WORDS)) if WORDS[i]["s"] < S6 - 0.05]
chunks, cur_ = [], []
for i in range(len(cw)):
    if i in BREAK and cur_:
        chunks.append(cur_); cur_ = []
    cur_.append(i)
if cur_:
    chunks.append(cur_)
for n, ch in enumerate(chunks):
    cid = f"hl{n}"
    top, fs, style = CH_STYLE[n]
    words = [disp(cw[i][0], style) for i in ch]
    caps.append(f'<div class="hl {style}" id="{cid}" style="top:{top}px;font-size:{fs}px;{"opacity:1" if n == 0 else ""}">' +
                " ".join(f'<span id="{cid}w{a}" class="{k}">{t}</span>' for a, (t, k) in enumerate(words)) + "</div>")
    t0 = cw[ch[0]][1] - 0.04
    t1 = cw[ch[-1] + 1][1] - 0.04 if ch[-1] + 1 < len(cw) else min(S6 - 0.06, cw[ch[-1]][2] + 0.3)
    if style == "pill":
        t1 = t_snd + 0.02
    if n == 13:
        t1 = S6 - 0.06                                      # the question stays in its bubble to the end of the scene
    CAPT.append([cid, t0, t1])
    for a, i in enumerate(ch):
        we = cw[i + 1][1] if i + 1 < len(cw) else cw[i][2] + 0.25
        if n == 0:     # frame one: the whole phrase is already there, the spoken word lights up
            punch(f"#{cid}w{a}", cw[i][1] - 0.02, 1.06)
        elif style == "pill":
            to(f"#{cid}w{a}", {"opacity": 0}, {"opacity": 1}, cw[i][1] - 0.02, 0.06, "none")
        else:
            to(f"#{cid}w{a}", {"opacity": 0, "y": 30, "scale": 0.85}, {"opacity": 1, "y": 0, "scale": 1}, cw[i][1] - 0.03, 0.18, "back.out(2)")
        if style != "pill":
            on = LIME if style != "lab" else WHITE
            off = LIME if words[a][1] == "key" or style == "lab" else WHITE
            st(f"#{cid}w{a}", {"color": on}, cw[i][1]); st(f"#{cid}w{a}", {"color": off}, we)
for k, (cid, t0, t1) in enumerate(CAPT):
    if n_keep := {3: t_snd - 0.02, 12: W("that") - 0.05, 13: S6 - 0.06}.get(k):
        t1 = n_keep
    elif k + 1 < len(CAPT):
        t1 = min(t1, CAPT[k + 1][1] - 0.01)
    show(f"#{cid}", t0); hide(f"#{cid}", min(t1, S6 - 0.06))
# the hook headline is back for the loop (same as frame 0: first word lit)
H.append('<div class="hl hl" id="hlloop" style="top:1130px;font-size:80px">' + " ".join(
    f'<span{" style=\"color:" + LIME + "\"" if w == "SPOTIFY" else ""}>{w}</span>' for w in ("SPOTIFY", "GIVES", "YOU", "A", "WRAPPED")) + '</div>')
show("#hlloop", tlp)

CSS = f"""
@font-face {{ font-family: UB; font-weight: 700; src: url("assets/fonts/unbounded-latin-700-normal.woff"); }}
@font-face {{ font-family: UB; font-weight: 800; src: url("assets/fonts/unbounded-latin-800-normal.woff"); }}
@font-face {{ font-family: UB; font-weight: 900; src: url("assets/fonts/unbounded-latin-900-normal.woff"); }}
@font-face {{ font-family: Poppins; font-weight: 400; src: url("assets/fonts/Poppins-Regular.ttf"); }}
@font-face {{ font-family: Poppins; font-weight: 600; src: url("assets/fonts/Poppins-SemiBold.ttf"); }}
@font-face {{ font-family: Poppins; font-weight: 700; src: url("assets/fonts/Poppins-Bold.ttf"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {BG}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {BG}; color: {WHITE}; font-family: Poppins; }}
#bgall {{ position: absolute; inset: 0; }}
.bgl {{ position: absolute; inset: 0; opacity: 0; }}
#bgS {{ opacity: 1; }}
.rip {{ position: absolute; left: -540px; width: 2160px; height: 2160px; border-radius: 50%; display: block;
  -webkit-mask-image: radial-gradient(circle, transparent 0 34%, #000 47%, #000 58%, transparent 70%); mask-image: radial-gradient(circle, transparent 0 34%, #000 47%, #000 58%, transparent 70%); }}
.rip[id^=rt] {{ top: -1540px; }}
.rip[id^=rb] {{ top: 1300px; }}
.blob {{ position: absolute; width: 1000px; height: 1000px; border-radius: 50%; display: block; }}
.blob[id$="0"] {{ left: -460px; top: -420px; }}
.blob[id$="1"] {{ right: -480px; bottom: -380px; }}
.blob[id$="2"] {{ right: -520px; top: -300px; opacity: .7; }}
#vig {{ position: absolute; inset: 0; background: radial-gradient(ellipse 62% 44% at 50% 50%, rgba(18,14,20,.92) 0%, rgba(18,14,20,.55) 60%, rgba(18,14,20,0) 100%); }}
#cam {{ position: absolute; inset: 0; }}
.sc {{ position: absolute; inset: 0; opacity: 0; }}
#s1 {{ opacity: 1; }}
.glass {{ position: absolute; background: rgba(255,255,255,.07); border: 2px solid rgba(255,255,255,.2); opacity: 0;
  box-shadow: inset 0 2px 0 rgba(255,255,255,.18), 0 30px 80px rgba(0,0,0,.4); backdrop-filter: blur(22px) saturate(150%); -webkit-backdrop-filter: blur(22px) saturate(150%); }}
.cree {{ position: absolute; display: block; z-index: 4; transform-origin: 50% 85%; }}
.hl {{ position: absolute; left: 120px; right: 120px; text-align: center; font-family: UB; font-weight: 800; line-height: 1.08; letter-spacing: -1px;
  color: {WHITE}; opacity: 0; z-index: 15; text-wrap: balance; }}
.hl span {{ display: inline-block; padding: 0 4px; }}
.hl.lab span {{ color: {LIME}; }}
.hl.pill {{ left: 232px; right: 230px; text-align: left; font-family: Poppins; font-weight: 600; letter-spacing: 0; white-space: nowrap; }}
.hl.pill span {{ padding: 0 2px; }}
.hl.q {{ left: 170px; right: 170px; line-height: 1.12; }}
#hlloop {{ opacity: 0; }}
.spk {{ position: absolute; opacity: 0; z-index: 25; overflow: visible; }}
.rng {{ position: absolute; border: 6px solid {PINK}; border-radius: 50%; opacity: 0; z-index: 3; display: block; }}
.wp {{ position: absolute; left: -1600px; top: -300px; width: 1300px; height: 2600px; background: {GRAD}; transform: skewX(-14deg); z-index: 28; display: block; }}
.wp.lm {{ width: 220px; left: -520px; background: {LIME}; }}
#bars {{ position: absolute; left: 120px; right: 120px; top: 262px; display: flex; gap: 10px; z-index: 20; opacity: 0; }}
.seg {{ flex: 1; height: 7px; border-radius: 4px; background: rgba(255,255,255,.22); overflow: hidden; position: relative; display: block; }}
.seg u {{ position: absolute; inset: 0; background: {WHITE}; transform-origin: 0 50%; transform: scaleX(0); display: block; }}
#tag {{ position: absolute; left: 120px; right: 120px; top: 290px; display: flex; justify-content: space-between; align-items: center; z-index: 20; opacity: 0; }}
#tag span {{ font: 600 22px Poppins; letter-spacing: 4px; color: rgba(255,244,248,.75); display: flex; align-items: center; gap: 12px; }}
#tag span i {{ width: 10px; height: 10px; border-radius: 50%; background: {LIME}; display: block; }}
#tag .lgo {{ display: block; width: 161px; height: 30px; background: url(assets/img/creedom_logo.png) center / contain no-repeat; }}
/* S1 */
#glow1, #glow1b {{ position: absolute; left: 40px; top: 190px; width: 1000px; height: 1000px; border-radius: 50%; background: radial-gradient(circle, rgba(30,215,96,.42), rgba(155,92,255,.16) 45%, rgba(18,14,20,0) 70%); opacity: .9; }}
#glow1b {{ top: 100px; background: radial-gradient(circle, rgba(226,64,199,.45), rgba(227,133,105,.18) 45%, rgba(18,14,20,0) 70%); opacity: 0; }}
#ig1 {{ position: absolute; left: 330px; top: 420px; width: 420px; height: 540px; border-radius: 44px; background: rgba(40,34,44,.92); border: 2px solid rgba(255,255,255,.16);
  box-shadow: 0 40px 90px rgba(0,0,0,.5); opacity: 0; z-index: 5; }}
#igh {{ position: relative; height: 120px; }}
#igh i {{ position: absolute; left: 30px; top: 30px; width: 66px; height: 66px; border-radius: 50%; background: #7b7380; display: block; }}
#igh b {{ position: absolute; left: 116px; top: 42px; width: 200px; height: 14px; border-radius: 7px; background: #6d6573; display: block; }}
#igh b + b {{ top: 68px; width: 130px; }}
#igg {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 0 22px; }}
#igg i {{ display: block; height: 128px; border-radius: 10px; }}
#igx {{ position: absolute; left: 60px; top: 120px; width: 300px; height: 300px; display: block; opacity: 0;
  background: linear-gradient(45deg, transparent 44%, {RED} 44% 56%, transparent 56%), linear-gradient(-45deg, transparent 44%, {RED} 44% 56%, transparent 56%);
  filter: drop-shadow(0 10px 20px rgba(0,0,0,.5)); }}
#lgw1 {{ position: absolute; left: 0; right: 0; top: 960px; text-align: center; opacity: 0; z-index: 5; }}
#logo1 {{ width: 540px; filter: drop-shadow(0 0 30px rgba(226,64,199,.55)); }}
/* S2 */
#plus2 {{ position: absolute; left: 24px; top: 28px; width: 90px; height: 90px; border-radius: 50%; background: rgba(255,255,255,.1); display: block; }}
#plus2:before, #plus2:after {{ content: ""; position: absolute; left: 43px; top: 27px; width: 4px; height: 36px; background: {WHITE}; border-radius: 2px; }}
#plus2:after {{ transform: rotate(90deg); }}
#crt2 {{ position: absolute; left: 112px; top: 46px; width: 4px; height: 56px; background: {LIME}; display: block; opacity: 0; }}
#snd2 {{ position: absolute; right: 22px; top: 22px; width: 102px; height: 102px; border-radius: 50%; background: {GRAD}; display: block; }}
#snd2 u {{ position: absolute; left: 49px; top: 28px; width: 5px; height: 48px; background: #fff; border-radius: 3px; display: block; }}
#snd2 u:before, #snd2 u:after {{ content: ""; position: absolute; top: -3px; width: 5px; height: 28px; background: #fff; border-radius: 3px; transform-origin: 50% 3px; }}
#snd2 u:before {{ transform: rotate(45deg); }} #snd2 u:after {{ transform: rotate(-45deg); }}
#sb2 {{ position: absolute; right: 120px; top: 740px; background: {GRAD}; border-radius: 46px 46px 12px 46px; padding: 26px 36px; opacity: 0; z-index: 3;
  box-shadow: 0 24px 60px rgba(226,64,199,.35); }}
#sb2 span {{ font: 600 42px Poppins; color: #fff; white-space: nowrap; }}
/* S3 */
.np {{ position: absolute; left: {LX - 60:.0f}px; top: {LY - 25:.0f}px; width: 120px; text-align: center; font: 800 40px UB; opacity: 0; z-index: 6; }}
.rth {{ position: absolute; left: 0; top: 760px; width: 150px; height: 260px; border-radius: 20px; opacity: 0; z-index: 1; box-shadow: 0 20px 40px rgba(0,0,0,.35); }}
.rth b {{ position: absolute; left: 10px; bottom: 10px; font: 700 22px Poppins; background: rgba(18,14,20,.65); color: {LIME}; padding: 2px 10px; border-radius: 10px; opacity: 0; }}
.tpl {{ position: absolute; left: 50%; top: 44%; margin: -20px 0 0 -12px; width: 0; height: 0; border-left: 34px solid rgba(255,255,255,.95); border-top: 20px solid transparent; border-bottom: 20px solid transparent; display: block; }}
#st3h {{ margin: 30px 0 12px 36px; font: 700 22px Poppins; letter-spacing: 5px; color: {SOFT}; display: flex; align-items: center; gap: 12px; }}
#st3h i {{ width: 12px; height: 12px; border-radius: 50%; background: {PINK}; display: block; }}
.srow {{ display: flex; align-items: center; gap: 18px; margin: 0 0 14px 36px; font: 500 32px Poppins; color: {WHITE}; opacity: 0; }}
.sck {{ position: relative; width: 40px; height: 40px; border-radius: 50%; border: 4px solid rgba(255,255,255,.35); border-top-color: {LIME}; display: block; flex: none; }}
.sck u {{ position: absolute; left: 11px; top: 3px; width: 10px; height: 20px; border: solid {BG}; border-width: 0 5px 5px 0; transform: rotate(45deg); opacity: 0; display: block; }}
.mc {{ position: absolute; left: 455px; top: 1160px; width: 170px; height: 290px; border-radius: 22px; opacity: 0; z-index: 7; border: 2px solid rgba(255,255,255,.25);
  box-shadow: 0 20px 50px rgba(0,0,0,.45); overflow: hidden; }}
.mc b {{ display: block; margin: 40px 0 0; text-align: center; font: 800 44px UB; color: {BG}; }}
.mc i {{ display: block; height: 10px; border-radius: 5px; background: rgba(18,14,20,.35); margin: 22px 26px 0; }}
.mc i + i {{ width: 70px; margin-top: 12px; }}
/* cards */
.kick {{ position: absolute; left: 120px; right: 120px; top: 1236px; text-align: center; font: 500 32px Poppins; color: {SOFT}; opacity: 0; }}
.praise {{ position: absolute; left: 120px; right: 120px; top: 560px; text-align: center; font: 700 52px UB; color: {SOFT}; opacity: 0; z-index: 15; }}
.blab {{ position: absolute; top: 1252px; width: 220px; text-align: center; opacity: 0; }}
.blab small {{ display: block; font: 600 26px Poppins; letter-spacing: 2px; color: rgba(255,244,248,.75); }}
.blab b {{ display: block; font: 800 38px UB; color: {WHITE}; margin-top: 4px; }}
.pkp {{ position: absolute; left: 430px; top: 590px; width: 220px; text-align: center; font: 700 26px Poppins; letter-spacing: 3px; color: {PINK}; background: {SOFT};
  border-radius: 30px; padding: 10px 0; opacity: 0; z-index: 16; }}
#vw3 {{ position: absolute; left: 0; right: 0; top: 1376px; text-align: center; font: 500 24px Poppins; color: rgba(255,244,248,.55); opacity: 0; }}
#pl4 {{ position: absolute; left: 610px; top: 860px; width: 320px; text-align: center; font: 700 34px Poppins; letter-spacing: 8px; color: {PEACH}; opacity: 0; }}
/* S5 */
#qt5 {{ position: absolute; left: 60px; bottom: -34px; width: 70px; height: 50px; background: rgba(255,255,255,.12); clip-path: polygon(0 0, 100% 0, 10% 100%); display: block; }}
#qy5 {{ position: absolute; left: 44px; top: 28px; font: 700 22px Poppins; letter-spacing: 5px; color: {SOFT}; opacity: 0; }}
#bee {{ position: absolute; left: 0; top: 0; width: 120px; height: 90px; z-index: 12; overflow: visible; }}
.wg {{ transform-box: fill-box; transform-origin: 50% 100%; }}
#ouch5 {{ position: absolute; left: 560px; top: 1020px; width: 160px; height: 160px; border-radius: 50%; border: 10px solid {LIME}; opacity: 0; display: block; z-index: 7; }}
/* S6 */
#cmt6 {{ position: absolute; left: 0; right: 0; top: 296px; text-align: center; font: 600 40px Poppins; letter-spacing: 12px; color: {WHITE}; opacity: 0; }}
#glw6 {{ position: absolute; left: 140px; top: 360px; width: 800px; height: 150px; border-radius: 30px; border: 6px solid {LIME}; opacity: 0; display: block; }}
#sum6 {{ z-index: 3; position: absolute; left: 190px; top: 560px; width: 700px; height: 650px; border-radius: 40px; background: {GRAD}; opacity: 0; overflow: hidden;
  box-shadow: 0 40px 90px rgba(226,64,199,.35); }}
#sum6:before {{ content: ""; position: absolute; inset: 0; background: radial-gradient(circle at 80% 0%, rgba(255,255,255,.35), rgba(255,255,255,0) 50%); }}
#sumh {{ position: relative; margin: 44px 48px 0; }}
#sumh b {{ display: block; font: 700 30px Poppins; color: #fff; }}
#sumh small {{ display: block; font: 800 46px UB; color: {BG}; margin-top: 4px; }}
#sumg {{ position: relative; display: grid; grid-template-columns: 1fr 1fr; gap: 40px 20px; margin: 50px 48px 0; }}
.sm small {{ display: block; font: 700 22px Poppins; letter-spacing: 2px; color: rgba(18,14,20,.7); }}
.sm b {{ display: block; font: 800 66px UB; color: #fff; line-height: 1.1; white-space: nowrap; }}
#sumf {{ position: absolute; left: 48px; right: 48px; bottom: 40px; height: 82px; border-radius: 41px; background: #fff; display: flex; align-items: center; justify-content: center; }}
#sumf .lgo {{ display: block; width: 247px; height: 46px; background: url(assets/img/creedom_logo.png) center / contain no-repeat; }}
#dmav {{ position: absolute; left: 22px; top: 20px; width: 70px; height: 70px; border-radius: 50%; background: {GRAD}; display: block; }}
#dmt {{ position: absolute; left: 112px; top: 18px; }}
#dmt small {{ display: block; font: 700 20px Poppins; letter-spacing: 4px; color: {SOFT}; }}
#dmt b {{ display: block; font: 600 34px Poppins; color: {WHITE}; }}
#dmar {{ position: absolute; right: 40px; top: 38px; width: 30px; height: 30px; border: solid {LIME}; border-width: 6px 6px 0 0; transform: rotate(45deg); display: block; }}
#d36 {{ position: absolute; left: 340px; top: 1440px; width: 400px; text-align: center; font: 700 26px UB; letter-spacing: 1px; color: {BG}; background: {LIME};
  border-radius: 30px; padding: 12px 0; opacity: 0; }}
#grain {{ position: absolute; inset: -100px; background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>");
  opacity: .16; mix-blend-mode: overlay; pointer-events: none; z-index: 30; }}
#gl3d {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 14; pointer-events: none; transform-origin: 50% 50%; }}
#over {{ position: absolute; inset: 0; z-index: 16; pointer-events: none; }}
"""

# ================================================================== the 3D layer (build/three_layer.js) reads these times
T3 = {"S2": S2, "S3": S3, "C1": C1, "C2": C2, "C3": C3, "C4": C4, "S5": S5, "S6": S6, "DUR": DUR, "tlp": tlp,
      "t_gives": W("gives"), "t_wr": t_wr, "t_ig": t_ig, "t_dn": t_dn, "t_so": t_so, "t_cr": t_cr, "t_snd": t_snd,
      "t_c1": t_c1, "t_c2": t_c2, "t_c4": t_c4, "CNT": CNT, "t_pk": t_pk, "t_wd": t_wd, "t_lk2": t_lk2}
T3 = {k: round(v, 3) for k, v in T3.items()}
GLYPHS = (P / "plan/glyphs.json").read_text()

html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>RESET Day 2 (B): Spotify Wrapped, but for your Instagram (Creedom) 9x16</title>
<script src="assets/vendor/gsap.min.js"></script>
<script type="importmap">{{"imports": {{"three": "./assets/vendor/three/three.module.min.js", "three/addons/": "./assets/vendor/three/"}}}}</script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
  <div id="bgall">{"".join(BGL)}</div>
  <div id="vig"></div>
  <div id="cam">{"".join(H)}</div>
  {"".join(caps)}
  <canvas id="gl3d" width="1080" height="1920"></canvas>
  <div id="over">{"".join(OVER)}</div>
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
print(f"index.html: {len(TL)} entries, {len(SFX)} sfx, DUR {DUR}, scenes at "
      f"{[round(x, 2) for x in (S2, S3, C1, C2, C3, C4, S5, S6)]}, {len(CAPT)} headline chunks")
