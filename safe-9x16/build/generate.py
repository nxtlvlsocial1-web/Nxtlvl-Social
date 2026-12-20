"""Creators 100X reel: "Your subtitles are hidden" (keyword SAFE). Lane A (growth tips, no AI, no Creedom in the reel).

Voice: the owner's ElevenLabs Eryn recording, used exactly as recorded (assets/vo/safe_vo.mp3).
Look: Japanese Swiss (gradient rotation, brands/creators-100x/gradients.md): eggplant anchors the blend, a raspberry band
crosses the lower half, a butter haze fades out at the bottom left, grain on top. Bold cream grotesk (Inter 800, tight,
flush left), mono labels, vertical type on the right edge, airy margins, grid hairlines. No series tag, no balls.
The spoken words are the only headline (word by word); key words stay butter.
3D (build/three_layer.js): a glossy phone whose screen is a reel with the overlay (username, caption, audio line, like /
comment / share column), the subtitle that gets covered, the danger zones and the safe zone; a butter 3D frame lands on
the safe zone; a glass template sheet lays over the edit; SAFE keycaps on the end card.

Scenes (times follow plan/words.json; length = last word + 1.5 s):
  S1 hook   frame 0: the phone, tilted, a subtitle at the bottom; "hidden": the overlay slams on top of it
  S2        the phone moves right; callouts name the username, the caption and the audio line as they are spoken
  S3        "bottom of the screen": the bottom third lights raspberry, a bracket; a card lists what covers your text
  S4        like / comment / share pop and get tagged; the right side lights up
  S5        "put text there": the subtitle drops into the bottom; "covers it": COVERED stamp, hit, glitch
  S6        "safe zone": the zones go solid, the butter 3D frame lands on the safe zone
  S7        the rules: the subtitle moves to the middle; bottom third line, right edge, top; a rules card ticks
  S8        "the easy check": the phone lies back, the template sheet lays over the edit, EXPORT is pressed
  S9 CTA    COMMENT + SAFE keycaps (3D), the template card
  loop      the last beat returns to the frame-0 phone and headline
Writes index.html and plan/sfx_events.json.
"""
import json
import math
import pathlib
import random

P = pathlib.Path(__file__).resolve().parent.parent
WORDS = json.loads((P / "plan/words.json").read_text())
BG, PAPER, BUTTER, RASP, PLUM = "#1C0A1F", "#FFF7E6", "#F6E7A1", "#D7265E", "#5A2350"
DIM = "rgba(255,247,230,.62)"

SCRIPT_RAW = ("Every reel has a safe zone. | Put text | outside it, | and Instagram | hides it. | Open any reel. | Your username, | your caption, | the audio name. | "
              "They all sit | at the bottom | of the screen. | And the like, | comment, and share | buttons run down | the right side. | "
              "Put text there, | and it's covered. | So here's where | the safe zone sits. | Keep your text | in the middle. | "
              "Stay above | the bottom third. | Stay off | the right edge. | And leave room | at the top, too. | The easy check? | "
              "Lay a safe zone template | over your edit | before you export. | Comment SAFE, | "
              "and I'll send you my safe zone template.").split()
SCRIPT, BREAK = [], set()
for tok in SCRIPT_RAW:
    if tok == "|":
        BREAK.add(len(SCRIPT))
    else:
        SCRIPT.append(tok)
assert len(SCRIPT) == len(WORDS), (len(SCRIPT), len(WORDS))
DUR = round(WORDS[-1]["e"] + 1.5, 2)
KEY = {"outside", "hides", "covered", "username", "caption", "audio", "bottom", "like", "comment", "share", "right", "covers",
       "safe", "zone", "middle", "third", "edge", "top", "check", "template", "export"}


def norm(w):
    return w.lower().strip(',.!?:"').replace("’", "'")


def W(word, nth=0):
    return [WORDS[i]["s"] for i, w in enumerate(SCRIPT) if norm(w) == word][nth]


def WE(word, nth=0):
    return [WORDS[i]["e"] for i, w in enumerate(SCRIPT) if norm(w) == word][nth]


S2, S3, S4, S5 = W("open") - 0.08, W("they") - 0.08, W("and", 1) - 0.08, W("put", 1) - 0.08
S6, S7, S8, S9 = W("so") - 0.08, W("keep") - 0.08, W("easy") - 0.22, W("comment", 1) - 0.08
tlp = DUR - 0.42

TL, SFX, EARLY = [], [], {}
H, OVER = [], []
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


def out(sel, t, d=0.2):
    to(sel, {"opacity": 1}, {"opacity": 0}, t, d, "power2.in", pre=False)


def punch(sel, t, s=1.06):
    to(sel, {"scale": s}, {"scale": 1}, t, 0.3, "power2.out", pre=False)


def shake(t, amp=4, dur=0.24):
    for k in range(8):
        a = amp * (1 - k / 8)
        st("#cam", {"x": round(a * math.sin(k * 2.4), 1), "y": round(a * math.cos(k * 1.9), 1)}, t + k * dur / 8)
    st("#cam", {"x": 0, "y": 0}, t + dur)


def scene(id_, html, t0, t1, first=False, layer=None):
    (OVER if layer == "over" else H).append(f'<div class="sc{" ov" if layer == "over" else ""}" id="{id_}"{" style=\"opacity:1\"" if first else ""}>{html}</div>')
    if not first:
        to(f"#{id_}", {"opacity": 0, "y": 70}, {"opacity": 1, "y": 0}, t0, 0.34, "power3.out")
    if t1 < DUR:
        to(f"#{id_}", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -60}, t1 - 0.16, 0.16, "power2.in", pre=False)
        hide(f"#{id_}", t1)


def sparkle(t, x, y, n=8, r=130):
    k0 = SPK[0]
    rd = random.Random(k0)
    for k in range(n):
        i = k0 + k
        a = 2 * math.pi * k / n + rd.uniform(-0.3, 0.3)
        sz = rd.randint(16, 30)
        c = RASP if k % 2 else BUTTER
        OVER.append(f'<i class="spk" id="sp{i}" style="left:{x - sz // 2}px;top:{y - sz // 2}px;width:{sz}px;height:{sz}px;background:{c}"></i>')
        dx, dy = round(math.cos(a) * r * rd.uniform(0.7, 1.1)), round(math.sin(a) * r * rd.uniform(0.7, 1.1))
        to(f"#sp{i}", {"opacity": 0, "x": 0, "y": 0, "scale": 0.2, "rotation": 0},
           {"opacity": 1, "x": dx * 0.7, "y": dy * 0.7, "scale": 1, "rotation": 90}, t, 0.22, "power2.out")
        to(f"#sp{i}", {"opacity": 1, "x": dx * 0.7, "y": dy * 0.7, "scale": 1, "rotation": 90},
           {"opacity": 0, "x": dx, "y": dy, "scale": 0.3, "rotation": 180}, t + 0.22, 0.35, "power2.in", pre=False)
    SPK[0] += n


def ring(id_, x, y, size, t, col=BUTTER, d=0.6):
    OVER.append(f'<i class="rng" id="{id_}" style="left:{x - size // 2}px;top:{y - size // 2}px;width:{size}px;height:{size}px;border-color:{col}"></i>')
    to(f"#{id_}", {"opacity": 0.9, "scale": 0.25}, {"opacity": 0, "scale": 1.5}, t, d, "power2.out", pre=False)


def stamp(sel, t, s0=1.8, rot=-10):
    to(sel, {"opacity": 0, "scale": s0, "rotation": rot - 12}, {"opacity": 1, "scale": 1, "rotation": rot}, t, 0.2, "power4.in")


# phone + screen geometry (must match build/three_layer.js): screen 400x866 px; side pose centre (PX, PY)
SW, SH, PX, PY = 400, 866, 700, 1065
L = {"safe": [24, 120, 296, 450], "third": 577, "right": 326, "top": 100, "subY": 770,
     "user": [18, 730], "cap": [18, 772], "aud": [18, 806], "icons": [[364, 520], [364, 600], [364, 680], [364, 750]]}
OX, OY = PX - SW // 2, PY - SH // 2           # screen origin on the frame in the side pose (500, 632)

GLASS = ("background: linear-gradient(150deg, rgba(255,255,255,.16), rgba(255,255,255,.05)); backdrop-filter: blur(26px) saturate(1.4); "
         "-webkit-backdrop-filter: blur(26px) saturate(1.4); border: 1.5px solid rgba(255,255,255,.30); "
         "box-shadow: 0 30px 80px rgba(0,0,0,.30), inset 0 1.5px 0 rgba(255,255,255,.35);")

# ================================================================== frame furniture: labels, grid, vertical type
LABELS = [("01", "SAFE ZONE", 0), ("02", "THE OVERLAY", S2), ("03", "BOTTOM", S3), ("04", "RIGHT SIDE", S4), ("05", "COVERED", S5),
          ("06", "WHERE IT SITS", S6), ("07", "THE RULES", S7), ("08", "THE CHECK", S8), ("09", "TEMPLATE", S9)]
OVER.append('<div id="tL">SUBTITLE SAFE ZONE.</div><div id="tR">' +
            "".join(f'<span id="ix{k}"{" style=\"opacity:1\"" if k == 0 else ""}><b>{n}</b> / {lab}</span>' for k, (n, lab, _) in enumerate(LABELS)) + "</div>")
for k, (_, _, t) in enumerate(LABELS):
    if k:
        to(f"#ix{k}", {"opacity": 0, "y": 26}, {"opacity": 1, "y": 0}, t + 0.05, 0.3, "power3.out")
    t_end = LABELS[k + 1][2] if k + 1 < len(LABELS) else tlp
    to(f"#ix{k}", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -26}, t_end - 0.12, 0.15, "power2.in", pre=False)
st("#ix0", {"opacity": 1, "y": 0}, tlp)
H.insert(0, '<div id="gridl"><i style="left:120px"></i><i style="left:959px"></i><b></b></div>'
            '<div id="vtype">KEEP TEXT IN THE MIDDLE &#8212; 1080 &#215; 1920</div>'
            '<i class="xh" style="left:106px;top:1506px"></i><i class="xh" style="left:946px;top:1506px"></i>')

# ================================================================== S1 hook: every reel has a safe zone; outside it, Instagram hides it
t_sz, t_outside, t_insta, t_hidden = W("safe"), W("outside"), W("instagram"), W("hides")
HX, HY = 512, 1020                      # the safe zone's centre on the frame in the hook pose (approx.)
OVER.append('<div id="hid">HIDDEN</div><div id="szc">SAFE ZONE</div>')
scene("s1", "", 0, S2, first=True)
sfx("boom", 0, -6); sfx("swish", 0.02, -6); sfx("pop", 0.3, -10)
# "safe zone": the frame punches, a ring burst and sparkles, the SAFE ZONE chip
ring("rg1", HX, HY, 560, t_sz + 0.05); ring("rg1b", HX, HY, 760, t_sz + 0.18, RASP, 0.7)
sparkle(t_sz + 0.08, HX, HY, 12, 320)
pop("#szc", t_sz - 0.02, 0.3, 0.4)
to("#szc", {"opacity": 1}, {"opacity": 0}, t_outside - 0.1, 0.18, "power2.in", pre=False)
sfx("boom", t_sz, -4); sfx("chime", t_sz + 0.05, -8); sfx("pop", t_sz + 0.1, -4)
# "outside it": the subtitle slides out of the zone; "Instagram": the overlay slams; "hides it": HIDDEN
sfx("swish", t_outside - 0.05, -2); sfx("pop", t_outside + 0.3, -6)
sfx("snap", t_insta + 0.05, -4)
stamp("#hid", t_hidden + 0.02, 1.9, -9)
to("#hid", {"opacity": 1}, {"opacity": 0}, S2 - 0.2, 0.18, "power2.in", pre=False)
sfx("stamp", t_hidden, -2); sfx("boom", t_hidden + 0.02, -2); shake(t_hidden + 0.06, 8)
for k in range(int(0.45 * 15)):
    tt = t_hidden + 0.05 + k / 15
    dx = random.Random(int(tt * 1000)).choice((-12, -7, 7, 12))
    st("#gl3d", {"filter": f"drop-shadow({dx}px 0 0 rgba(215,38,94,.9)) drop-shadow({-dx}px 0 0 rgba(246,231,161,.7))"}, tt)
st("#gl3d", {"filter": "none"}, t_hidden + 0.5)
sfx("glitch", t_hidden + 0.05, -6)
sfx("swish", S2 - 0.1, -6)

# ================================================================== S2 callouts: username, caption, audio name
t_user, t_capt, t_audio = W("username"), W("caption"), W("audio")
targets = [(OX + L["user"][0] + 16, OY + L["user"][1]), (OX + L["cap"][0] + 2, OY + L["cap"][1]), (OX + L["aud"][0] + 2, OY + L["aud"][1])]
CY = [1120, 1222, 1324]
lines = "".join(f'<line id="ld{k}" x1="420" y1="{CY[k] + 31}" x2="{x}" y2="{y}" stroke="{BUTTER}" stroke-width="4" stroke-linecap="round" '
                f'stroke-dasharray="400" stroke-dashoffset="400"/><circle id="ldd{k}" cx="{x}" cy="{y}" r="9" fill="{BUTTER}"/>'
                for k, (x, y) in enumerate(targets))
s2 = (f'<svg id="ldsv" width="1080" height="1920" viewBox="0 0 1080 1920">{lines}</svg>'
      + "".join(f'<div class="cpl" id="cp{k}" style="top:{CY[k]}px"><small>0{k + 1}</small>{lab}</div>'
                for k, lab in enumerate(("USERNAME", "CAPTION", "AUDIO NAME"))))
scene("s2", s2, S2, S3, layer="over")
for k, t in enumerate((t_user, t_capt, t_audio)):
    to(f"#cp{k}", {"opacity": 0, "x": -50}, {"opacity": 1, "x": 0}, t - 0.06, 0.28, "power3.out")
    to(f"#ld{k}", {"strokeDashoffset": 400}, {"strokeDashoffset": 0}, t, 0.3, "power2.out")
    pop(f"#ldd{k}", t + 0.25, 0.25, 0.2)
    sfx("pop", t, -6)
sfx("swish", S2 + 0.05, -10)


# ================================================================== S3 + S4 the bottom and the right side
t_bottom, t_screen = W("bottom"), W("screen")
t_like, t_comm, t_share, t_right = W("like"), W("comment"), W("share"), W("right")
s3 = (f'<div id="zfol"><div id="brk" style="left:{OX - 46}px;top:{OY + L["third"]}px;height:{SH - L["third"]}px"><b>BOTTOM 1/3</b></div></div>'
      '<div class="gl" id="wc"><small class="mo" style="left:34px;top:30px">WHAT COVERS IT</small>'
      '<div class="wr" id="wr0"><em>BOTTOM</em>Name, caption, audio</div>'
      '<div class="wr" id="wr1"><em>RIGHT</em>Like, comment, share</div></div>')
scene("s3", s3, S3, S5, layer="over")
enter("#wc", t_bottom - 0.3, 50, 0.35)
to("#brk", {"opacity": 0, "scaleY": 0}, {"opacity": 1, "scaleY": 1}, t_bottom - 0.05, 0.35, "power3.out")
to("#wr0", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0}, t_bottom, 0.3, "power3.out")
sfx("boom", t_bottom - 0.02, -10); sfx("snap", t_bottom, -6)
for t in (t_like, t_comm, t_share):
    sfx("pop", t, -4)
to("#wr1", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0}, t_right, 0.3, "power3.out")
sfx("boom", t_right - 0.02, -10); sfx("snap", t_right, -6)
out("#brk", S4 + 0.3)

# ================================================================== S5 put text there, Instagram covers it
t_text, t_covers = W("text", 1), W("covered")
OVER.append('<div id="scan"></div>')
s5 = '<div id="cov">COVERED</div>'
scene("s5", s5, S5, S6, layer="over")
st("#cov", {"left": PX - 170, "top": OY + 640}, S5)
sfx("swish", t_text - 0.1, -6); sfx("stamp", t_text + 0.18, -6)
stamp("#cov", t_covers + 0.02)
sfx("stamp", t_covers, -2); sfx("boom", t_covers + 0.02, -4); shake(t_covers + 0.06, 7)
for (a, b) in ((t_covers + 0.05, t_covers + 0.5),):
    n = int((b - a) * 15)
    for k in range(n):
        tt = a + k / 15
        dx = random.Random(int(tt * 1000)).choice((-10, -6, 6, 10))
        st("#gl3d", {"filter": f"drop-shadow({dx}px 0 0 rgba(215,38,94,.9)) drop-shadow({-dx}px 0 0 rgba(246,231,161,.7))"}, tt)
        st("#scan", {"opacity": random.Random(int(tt * 999)).choice((0.25, 0.5, 0.1))}, tt)
    st("#gl3d", {"filter": "none"}, b); st("#scan", {"opacity": 0}, b)
sfx("glitch", t_covers + 0.05, -6)

# ================================================================== S6 the safe zone
t_safe = W("safe", 1)
SCX, SCY = OX + L["safe"][0] + L["safe"][2] // 2, OY + L["safe"][1] + L["safe"][3] // 2
scene("s6", "", S6, S7)
sfx("swish", t_safe - 0.2, -4); sfx("boom", t_safe + 0.3, -6); sfx("chime", t_safe + 0.32, -10)
ZCY = SCY + 124                          # the safe zone's centre once the camera has pushed in (see SHOTS in three_layer.js)
ring("rg6", SCX, ZCY, 600, t_safe + 0.34)
sparkle(t_safe + 0.36, SCX, ZCY, 10, 330)

# ================================================================== S7 the rules
t_middle, t_above, t_third, t_off, t_edge = W("middle"), W("above"), W("third"), W("off"), W("edge")
t_room, t_top = W("room"), W("top")
RULES = [("ok", "IN THE MIDDLE", t_middle), ("no", "BOTTOM THIRD", t_third), ("no", "RIGHT EDGE", t_edge), ("no", "THE TOP", t_top)]
s7 = ('<div class="gl" id="rc"><small class="mo" style="left:34px;top:30px">SAFE ZONE RULES</small>'
      + "".join(f'<div class="rw" id="rw{k}"><i class="{c}"><u></u></i>{lab}</div>' for k, (c, lab, _) in enumerate(RULES)) + '</div>')
scene("s7", s7, S7, S8, layer="over")
enter("#rc", t_middle - 0.4, 50, 0.35)
for k, (c, lab, t) in enumerate(RULES):
    to(f"#rw{k}", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0}, t - 0.1, 0.28, "power3.out")
    pop(f"#rw{k} u", t + 0.05, 0.25, 0.3)
    sfx("pop", t, -6)
sfx("swish", t_middle - 0.12, -8); sfx("chime", t_middle + 0.35, -12)
# cinematic zoom pushes into each zone (the camera moves live in three_layer.js): a soft whoosh under each one
for tz in (t_bottom - 0.22, S4 - 0.08, t_right - 0.16, t_third - 0.46, t_edge - 0.42, t_top - 0.3):
    sfx("swish", tz, -13)
sfx("snap", t_above + 0.05, -8); sfx("snap", t_off + 0.05, -8)
sparkle(t_middle + 0.38, SCX + 26, ZCY, 8, 230)

# ================================================================== S8 the easy check: template over the edit
t_check, t_lay, t_template, t_export = W("check"), W("lay"), W("template"), W("export")
s8 = '<div id="exb">EXPORT<i>&#8594;</i></div>'
scene("s8", s8, S8, S9, layer="over")
st("#exb", {"left": 540 - 150, "top": 1400}, S8)
pop("#exb", t_check - 0.1, 0.35, 0.6)
to("#exb", {"scale": 1}, {"scale": 0.9}, t_export + 0.05, 0.1, "power2.in", pre=False)
to("#exb", {"scale": 0.9}, {"scale": 1}, t_export + 0.15, 0.3, "back.out(3)", pre=False)
st("#exb", {"backgroundColor": BUTTER}, t_export + 0.1)
ring("rg8", 540, 1440, 360, t_export + 0.12)
sfx("swish", S8 + 0.05, -8); sfx("slide", t_lay - 0.02, -2); sfx("snap", t_template + 0.25, -4)
sfx("key", t_export + 0.05, -4); sfx("chime", t_export + 0.2, -10)

# ================================================================== S9 CTA: COMMENT SAFE, the template card
t_cm, t_safeK, t_tpl2 = W("comment", 1), W("safe", 3), W("template", 1)
mini = ('<div id="mini"><i class="mz t"></i><i class="mz r"></i><i class="mz b"></i><i class="ms"></i></div>')
s9 = ('<div id="cm9">COMMENT</div><i id="box9"></i>'
      f'<div class="gl" id="tc9">{mini}<div id="tct"><small class="mo" style="position:static;color:{BUTTER}">FREE TEMPLATE</small>'
      '<b>Safe zone<br>template</b><small class="mo" style="position:static">1080 &#215; 1920 OVERLAY</small>'
      f'<em>IN YOUR DMS &#8594;</em></div></div>')
scene("s9", s9, S9, tlp, layer="over")
enter("#cm9", S9 + 0.04, 30, 0.3)
for k in range(4):
    sfx("key", t_safeK - 0.14 + 0.07 * k + 0.1, -10)
to("#box9", {"opacity": 0, "scale": 1.15}, {"opacity": 1, "scale": 1}, t_safeK + 0.25, 0.3, "back.out(2)")
to("#box9", {"scale": 1}, {"scale": 1.04}, t_safeK + 0.6, 0.35, "sine.inOut", pre=False, rep=3)
enter("#tc9", t_safeK + 0.3, 80, 0.4)
to("#mini .mz", {"opacity": 0}, {"opacity": 1}, t_tpl2 - 0.4, 0.3, "power2.out")
to("#mini .ms", {"opacity": 0, "scale": 1.4}, {"opacity": 1, "scale": 1}, t_tpl2 - 0.1, 0.3, "back.out(2)")
sfx("pop", t_tpl2 - 0.1, -6); sfx("chime", t_tpl2 + 0.2, -8)
sparkle(t_tpl2 + 0.2, 540, 1210, 10, 260)

# ================================================================== camera push, wipes, loop
SCN = [("s1", 0, S2), ("s6", S6, S7), ("s9", S9, tlp)]
for sid, a, b in SCN:
    t0 = a + (0.36 if a else 0)
    to(f"#{sid}", {"scale": 1}, {"scale": 1.03}, t0, max(0.5, b - t0), "sine.inOut", pre=(a == 0))
WIPES = (S5, S8, S9, tlp)
for k, t in enumerate(WIPES):
    OVER.append(f'<i class="wp" id="wpa{k}"></i><i class="wp ra" id="wpb{k}"></i>')
    to(f"#wpa{k}", {"x": 0}, {"x": 3200}, t - 0.22, 0.42, "power2.inOut")
    to(f"#wpb{k}", {"x": 0}, {"x": 3200}, t - 0.16, 0.42, "power2.inOut")
    sfx("swish", t - 0.2, -10)
H.append('<div class="hl" id="hlloop">' + " ".join(f'<span{" style=\"color:" + BUTTER + "\"" if w in ("EVERY", "SAFE", "ZONE.") else ""}>{w}</span>'
                                                  for w in ("EVERY", "REEL", "HAS", "A", "SAFE", "ZONE.")) + '</div>')
hide("#s9", tlp); show("#hlloop", tlp)

# ================================================================== the one text: spoken words as the headline


def disp(tok):
    return tok.upper(), ("key" if norm(tok) in KEY else "")


caps, CAPT = [], []
cw = [(SCRIPT[i], WORDS[i]["s"], WORDS[i]["e"]) for i in range(len(WORDS)) if WORDS[i]["s"] < S9 - 0.05]
chunks, cur = [], []
for i in range(len(cw)):
    if i in BREAK and cur:
        chunks.append(cur); cur = []
    cur.append(i)
if cur:
    chunks.append(cur)
for n, ch in enumerate(chunks):
    cid = f"hl{n}"
    words = [disp(cw[i][0]) for i in ch]
    caps.append(f'<div class="hl" id="{cid}"{" style=\"opacity:1\"" if n == 0 else ""}>' +
                " ".join(f'<span id="{cid}w{a}" class="{k}"{" style=\"color:" + BUTTER + "\"" if n == 0 and a == 0 else ""}>{t}</span>' for a, (t, k) in enumerate(words)) + "</div>")
    t0 = 0 if n == 0 else cw[ch[0]][1] - 0.04
    t1 = cw[ch[-1] + 1][1] - 0.04 if ch[-1] + 1 < len(cw) else min(S9 - 0.06, cw[ch[-1]][2] + 0.3)
    CAPT.append([cid, t0, t1])
    for a, i in enumerate(ch):
        we = cw[i + 1][1] if i + 1 < len(cw) else cw[i][2] + 0.25
        if n == 0:
            punch(f"#{cid}w{a}", max(0, cw[i][1] - 0.02), 1.06)
        else:
            to(f"#{cid}w{a}", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, cw[i][1] - 0.03, 0.16, "power3.out")
        st(f"#{cid}w{a}", {"color": BUTTER}, cw[i][1])
        if words[a][1] != "key":
            st(f"#{cid}w{a}", {"color": PAPER}, we)
for k, (cid, t0, t1) in enumerate(CAPT):
    if k + 1 < len(CAPT):
        t1 = min(t1, CAPT[k + 1][1] - 0.01)
    if k:
        show(f"#{cid}", t0)
    hide(f"#{cid}", min(t1, S9 - 0.06))
st("#hl0w0", {"color": BUTTER}, 0)

# ================================================================== living background: the Japanese Swiss gradient
to("#band", {"x": 0, "y": 0, "rotation": 14}, {"x": -60, "y": -60, "rotation": 9}, 0, DUR / 2, "sine.inOut")
to("#band", {"x": -60, "y": -60, "rotation": 9}, {"x": 0, "y": 0, "rotation": 14}, DUR / 2, DUR / 2, "sine.inOut", pre=False)
to("#haze", {"x": 0, "y": 0, "scale": 1}, {"x": 80, "y": -40, "scale": 1.12}, 0, DUR / 2, "sine.inOut")
to("#haze", {"x": 80, "y": -40, "scale": 1.12}, {"x": 0, "y": 0, "scale": 1}, DUR / 2, DUR / 2, "sine.inOut", pre=False)
to("#plum", {"x": 0, "y": 0, "scale": 1}, {"x": -50, "y": -40, "scale": 1.1}, 0, DUR / 3, "sine.inOut")
to("#plum", {"x": -50, "y": -40, "scale": 1.1}, {"x": 0, "y": 0, "scale": 1}, DUR / 3, DUR / 3, "sine.inOut", pre=False)
to("#plum", {"x": 0, "y": 0, "scale": 1}, {"x": -50, "y": -40, "scale": 1.1}, 2 * DUR / 3, DUR / 3, "sine.inOut", pre=False)
for t in (S2, S3, S4, S5, S6, S7, S8, S9):
    to("#bgall", {"opacity": 1.0}, {"opacity": 0.75}, t - 0.05, 0.12, "power2.out", pre=False)
    to("#bgall", {"opacity": 0.75}, {"opacity": 1.0}, t + 0.07, 0.5, "power2.out", pre=False)
for k in range(int(DUR * 12)):
    st("#grain", {"backgroundPosition": f"{random.Random(k).randint(0, 400)}px {random.Random(k + 99).randint(0, 400)}px"}, k / 12)

CSS = f"""
@font-face {{ font-family: Inter; font-weight: 500; src: url("assets/fonts/inter-latin-500-normal.woff2"); }}
@font-face {{ font-family: Inter; font-weight: 600; src: url("assets/fonts/inter-latin-600-normal.woff2"); }}
@font-face {{ font-family: Inter; font-weight: 700; src: url("assets/fonts/inter-latin-700-normal.woff2"); }}
@font-face {{ font-family: Inter; font-weight: 800; src: url("assets/fonts/inter-latin-800-normal.woff2"); }}
@font-face {{ font-family: Mono; font-weight: 700; src: url("assets/fonts/JetBrainsMono-Bold.ttf"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {BG}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {BG}; color: {PAPER}; font-family: Inter; }}
#bgall {{ position: absolute; inset: 0; overflow: hidden; }}
#bgall i {{ position: absolute; display: block; }}
#band {{ left: -560px; top: 980px; width: 2200px; height: 1000px;
  background: radial-gradient(ellipse 50% 50% at 50% 50%, rgba(215,38,94,1) 0%, rgba(215,38,94,.9) 30%, rgba(160,28,80,.5) 52%, rgba(90,20,60,0) 72%); }}
#plum {{ left: 420px; top: 700px; width: 1100px; height: 900px; background: radial-gradient(ellipse 50% 50% at 50% 50%, rgba(120,50,130,.75), rgba(120,50,130,0) 68%); }}
#haze {{ left: -700px; top: 1560px; width: 2300px; height: 760px; background: radial-gradient(ellipse 50% 50% at 50% 50%, rgba(246,231,161,1) 0%, rgba(246,231,161,.85) 28%, rgba(246,231,161,0) 66%); }}
#shade {{ left: 0; top: 0; width: 1080px; height: 1920px; background: linear-gradient(180deg, {BG} 0%, {BG} 34%, rgba(28,10,31,.55) 46%, rgba(28,10,31,0) 58%); }}
#gridl {{ position: absolute; inset: 0; pointer-events: none; }}
#gridl i {{ position: absolute; top: 296px; width: 1.5px; height: 1224px; background: rgba(255,255,255,.12); display: block; }}
#gridl b {{ position: absolute; left: 120px; top: 296px; width: 840px; height: 1.5px; background: rgba(255,255,255,.14); display: block; }}
#vtype {{ position: absolute; left: 990px; top: 660px; transform-origin: 0 0; transform: rotate(90deg); font: 700 20px Mono; letter-spacing: 4px; color: rgba(255,247,230,.45); white-space: nowrap; }}
.xh {{ position: absolute; width: 28px; height: 28px; display: block; }}
.xh:before, .xh:after {{ content: ""; position: absolute; background: rgba(255,247,230,.6); }}
.xh:before {{ left: 13px; top: 0; width: 2px; height: 28px; }} .xh:after {{ top: 13px; left: 0; height: 2px; width: 28px; }}
#tL, #tR {{ position: absolute; top: 258px; font: 700 22px Mono; letter-spacing: 1px; color: {DIM}; z-index: 20; }}
#tL {{ left: 120px; }}
#tR {{ right: 120px; width: 400px; height: 30px; }}
#tR span {{ position: absolute; right: 0; top: 0; white-space: nowrap; opacity: 0; }}
#tR b {{ color: {BUTTER}; }}
#cam {{ position: absolute; inset: 0; }}
.sc {{ position: absolute; inset: 0; opacity: 0; }}
.sc.ov {{ z-index: 18; }}
.gl {{ position: absolute; border-radius: 34px; {GLASS} opacity: 0; }}
.mo {{ position: absolute; font: 700 22px Mono; letter-spacing: 2px; color: {DIM}; }}
.hl {{ position: absolute; left: 116px; width: 860px; top: 410px; text-align: left; font: 800 88px Inter; line-height: .95;
  letter-spacing: -3.5px; color: {PAPER}; opacity: 0; z-index: 15; }}
.hl span {{ display: inline-block; padding: 0 4px; }}
#hlloop {{ opacity: 0; }}
.spk {{ position: absolute; opacity: 0; clip-path: polygon(50% 0, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0 50%, 38% 38%); z-index: 25; }}
.wp {{ position: absolute; left: -1500px; top: -100px; width: 1300px; height: 2200px; background: {BUTTER}; z-index: 28; display: block; }}
.wp.ra {{ width: 240px; left: -440px; background: {RASP}; }}
.rng {{ position: absolute; border: 6px solid {BUTTER}; border-radius: 50%; opacity: 0; z-index: 16; display: block; }}
/* S1 */
#hid {{ position: absolute; left: 330px; top: 1300px; width: 380px; text-align: center; font: 800 74px Inter; letter-spacing: -2px; color: {PAPER};
  background: {RASP}; padding: 6px 0 12px; border-radius: 16px; border: 5px solid {PAPER}; opacity: 0; z-index: 19; box-shadow: 0 24px 60px rgba(0,0,0,.4); }}
#szc {{ position: absolute; left: 0; right: 0; margin: 0 auto; width: max-content; top: 668px; font: 700 30px Mono; letter-spacing: 4px; color: {BG};
  background: {BUTTER}; padding: 10px 22px 8px; border-radius: 12px; opacity: 0; z-index: 19; box-shadow: 0 16px 40px rgba(0,0,0,.35); }}
/* S2 */
#ldsv {{ position: absolute; left: 0; top: 0; }}
#ldsv circle {{ opacity: 0; transform-box: fill-box; transform-origin: 50% 50%; }}
.cpl {{ position: absolute; left: 120px; width: 300px; height: 62px; border-radius: 16px; background: {BUTTER}; color: {BG}; font: 800 30px Inter;
  letter-spacing: -.5px; line-height: 62px; padding-left: 20px; opacity: 0; white-space: nowrap; }}
.cpl small {{ font: 700 20px Mono; margin-right: 14px; color: {RASP}; }}
/* S3 / S4 */
#zfol {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform-origin: 0 0; pointer-events: none; }}
#brk {{ position: absolute; width: 26px; border: 5px solid {RASP}; border-right: 0; border-radius: 10px 0 0 10px; transform-origin: 50% 100%; opacity: 0; }}
#brk b {{ position: absolute; left: -48px; top: 50%; transform: translate(-50%, -50%) rotate(-90deg); font: 700 22px Mono; letter-spacing: 2px; color: {PAPER};
  background: {RASP}; padding: 6px 14px 4px; border-radius: 8px; white-space: nowrap; }}
#wc {{ left: 120px; top: 680px; width: 330px; height: 330px; }}
.wr {{ position: absolute; left: 34px; right: 20px; font: 700 31px Inter; letter-spacing: -.8px; line-height: 1.08; color: {PAPER}; opacity: 0; }}
.wr em {{ display: block; font: normal 700 20px Mono; letter-spacing: 2px; color: {PAPER}; background: {RASP}; width: max-content; padding: 5px 12px 3px; border-radius: 7px; margin-bottom: 10px; }}
#wr0 {{ top: 86px; }} #wr1 {{ top: 200px; }}
/* S5 */
#cov {{ position: absolute; width: 340px; text-align: center; font: 800 62px Inter; letter-spacing: -2px; color: {PAPER}; background: {RASP};
  padding: 6px 0 10px; border-radius: 14px; border: 4px solid {PAPER}; opacity: 0; z-index: 18; box-shadow: 0 20px 50px rgba(0,0,0,.35); }}
#scan {{ position: absolute; inset: 0; background: repeating-linear-gradient(0deg, rgba(255,255,255,.07) 0 2px, rgba(0,0,0,0) 2px 7px); opacity: 0; z-index: 17; pointer-events: none; }}
/* S7 */
#rc {{ left: 120px; top: 680px; width: 340px; height: 400px; }}
.rw {{ position: absolute; left: 30px; right: 10px; height: 64px; font: 700 31px Inter; letter-spacing: -.8px; line-height: 64px; color: {PAPER}; padding-left: 62px; opacity: 0; white-space: nowrap; }}
.rw i {{ position: absolute; left: 0; top: 11px; width: 42px; height: 42px; border-radius: 10px; display: block; }}
.rw i.ok {{ background: {BUTTER}; }} .rw i.no {{ background: {RASP}; }}
.rw i.ok u {{ position: absolute; left: 13px; top: 4px; width: 11px; height: 22px; border: solid {BG}; border-width: 0 6px 6px 0; transform: rotate(45deg); display: block; opacity: 0; }}
.rw i.no u {{ position: absolute; inset: 0; display: block; opacity: 0; }}
.rw i.no u:before, .rw i.no u:after {{ content: ""; position: absolute; left: 19px; top: 8px; width: 5px; height: 26px; background: {PAPER}; border-radius: 3px; transform: rotate(45deg); }}
.rw i.no u:after {{ transform: rotate(-45deg); }}
#rw0 {{ top: 84px; }} #rw1 {{ top: 160px; }} #rw2 {{ top: 236px; }} #rw3 {{ top: 312px; }}
/* S8 */
#exb {{ position: absolute; width: 300px; height: 84px; border-radius: 42px; background: {PAPER}; color: {BG}; font: 800 38px Inter; letter-spacing: 1px;
  text-align: center; line-height: 84px; opacity: 0; z-index: 18; box-shadow: 0 20px 50px rgba(0,0,0,.35); }}
#exb i {{ font-style: normal; margin-left: 14px; }}
/* S9 */
#cm9 {{ position: absolute; left: 0; right: 0; top: 680px; text-align: center; font: 700 40px Mono; letter-spacing: 14px; color: {PAPER}; opacity: 0; }}
#box9 {{ position: absolute; left: 172px; top: 748px; width: 736px; height: 196px; border-radius: 34px; border: 6px solid {BUTTER}; opacity: 0; display: block; }}
#tc9 {{ left: 150px; top: 1000px; width: 780px; height: 420px; }}
#mini {{ position: absolute; left: 44px; top: 40px; width: 158px; height: 342px; border-radius: 26px; border: 4px solid {PAPER}; background: rgba(28,10,31,.6); overflow: hidden; }}
#mini .mz {{ position: absolute; background: repeating-linear-gradient(45deg, rgba(215,38,94,.85) 0 6px, rgba(215,38,94,.45) 6px 12px); opacity: 0; display: block; }}
#mini .t {{ left: 0; right: 0; top: 0; height: 38px; }}
#mini .r {{ right: 0; top: 38px; width: 28px; height: 190px; }}
#mini .b {{ left: 0; right: 0; bottom: 0; height: 114px; }}
#mini .ms {{ position: absolute; left: 10px; top: 48px; width: 112px; height: 168px; border: 4px dashed {BUTTER}; border-radius: 10px; opacity: 0; display: block; }}
#tct {{ position: absolute; left: 240px; top: 46px; right: 30px; display: flex; flex-direction: column; gap: 14px; }}
#tct b {{ font: 800 66px Inter; letter-spacing: -3px; line-height: .95; color: {PAPER}; }}
#tct em {{ font: normal 700 28px Mono; letter-spacing: 3px; color: {BUTTER}; margin-top: 8px; }}
#grain {{ position: absolute; inset: -100px; background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>");
  opacity: .16; mix-blend-mode: overlay; pointer-events: none; z-index: 30; }}
#gl3d {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 14; pointer-events: none; transform-origin: 50% 50%; }}
"""

BGH = ('<div id="bgall"><i id="band"></i><i id="plum"></i><i id="haze"></i><i id="shade"></i></div>')

T3 = {"S2": S2, "S3": S3, "S4": S4, "S5": S5, "S6": S6, "S7": S7, "S8": S8, "S9": S9, "DUR": DUR, "tlp": tlp,
      "t_hidden": t_hidden, "t_sz": t_sz, "t_outside": t_outside, "t_insta": t_insta, "t_user": t_user, "t_capt": t_capt, "t_audio": t_audio, "t_bottom": t_bottom,
      "t_like": t_like, "t_comm": t_comm, "t_share": t_share, "t_right": t_right, "t_text": t_text, "t_covers": t_covers,
      "t_safe": t_safe, "t_middle": t_middle, "t_above": t_above, "t_third": t_third, "t_edge": t_edge, "t_top": t_top,
      "t_lay": t_lay, "t_template": t_template, "t_export": t_export, "t_safeK": t_safeK, "PX": PX, "PY": PY, "SW": SW, "SH": SH}
T3 = {k: round(v, 3) for k, v in T3.items()}
T3["L"] = L
T3["SUB"] = {}
T3["WORDS"] = [[round(w["s"], 2), round(w["e"], 2)] for w in json.loads((P / "plan/words.json").read_text())]
GLYPHS = (P / "plan/glyphs.json").read_text()

html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>Your subtitles are hidden 9x16</title>
<script src="assets/vendor/gsap.min.js"></script>
<script type="importmap">{{"imports": {{"three": "./assets/vendor/three/three.module.min.js", "three/addons/": "./assets/vendor/three/"}}}}</script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
  {BGH}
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
print(f"index.html: {len(TL)} entries, {len(SFX)} sfx, DUR {DUR}, scenes at {[round(x, 2) for x in (S2, S3, S4, S5, S6, S7, S8, S9)]}, "
      f"{len(CAPT)} headline chunks")
