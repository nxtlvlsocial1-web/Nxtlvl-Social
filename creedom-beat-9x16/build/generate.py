"""Creedom beat-synced explainer (music only, no voice). 1080x1920, HyperFrames.

Music: Epidemic Sound "Musical, Loop, Synth Arp, Rhythmical, 104 BPM, Ab Major" (licensed via the Higgsfield account),
analysed once with music-to-video/scripts/analyze-beatgrid.py -> plan/audiomap.json (103.4 BPM, 12 bars + a pickup).
Every scene starts on a downbeat; something moves on every beat (metronome pills, dot-grid pulse, words, counters).
"""
import json
import math
import pathlib
import random

P = pathlib.Path(__file__).resolve().parent.parent
A = json.loads((P / "plan/audiomap.json").read_text())
B = A["grid"]["beats_sec"]                 # 48 beats
D = A["grid"]["downbeats_sec"]             # 12 bars
DUR = 29.3
PINK, SOFT, INK, BLUSH = "#F343A2", "#fdf1f6", "#1a1020", "#ffc6e0"


def bt(bar, k):
    """Beat k (0-3) of bar `bar` (0-11); bar -1 = the pickup (beats 0..2)."""
    return B[3 + 4 * bar + k] if bar >= 0 else B[k]


def half(bar, k):
    i = 3 + 4 * bar + k
    return (B[i] + B[i + 1]) / 2 if i + 1 < len(B) else B[i] + 0.29


TL, EARLY = [], {}


def js(d):
    return "{" + ", ".join(f"{k}: {json.dumps(v) if isinstance(v, str) else v}" for k, v in d.items()) + "}"


def _rec(sel, props, t, kind):
    for k, v in props.items():
        if (sel, k) not in EARLY or t < EARLY[(sel, k)][0]:
            EARLY[(sel, k)] = (t, kind, v)


def to(sel, frm, too, t, d, ease="power3.out", pre=True):
    TL.append(f'tl.fromTo("{sel}", {js(frm)}, {{...{js(too)}, duration: {d:.3f}, ease: "{ease}", immediateRender: false}}, {t:.3f});')
    if pre:
        _rec(sel, frm, t, "from")


def st(sel, props, t):
    TL.append(f'tl.set("{sel}", {js(props)}, {max(0, t):.3f});')
    _rec(sel, props, t, "set")


def show(sel, t): st(sel, {"opacity": 1}, t)
def hide(sel, t): st(sel, {"opacity": 0}, t)


def slam(sel, t, s0=2.2, d=0.16):
    to(sel, {"opacity": 0, "scale": s0}, {"opacity": 1, "scale": 1}, t - d, d, "power4.in")


def pop(sel, t, d=0.32, y=40, s0=0.5, rot=0):
    to(sel, {"opacity": 0, "scale": s0, "y": y, "rotation": rot}, {"opacity": 1, "scale": 1, "y": 0, "rotation": 0}, t, d, "back.out(2)")


def rise(sel, t, d=0.35, y=70):
    to(sel, {"opacity": 0, "y": y}, {"opacity": 1, "y": 0}, t, d, "power3.out")


def count(sel, a, b, t, d, dec=1, suffix=""):
    TL.append(f'tl.fromTo(__rv["{sel}"] = __rv["{sel}"] || {{v: {a}}}, {{v: {a}}}, {{v: {b}, duration: {d:.3f}, ease: "power2.out", immediateRender: false, '
              f'onUpdate: () => {{ document.querySelector("{sel}").textContent = __rv["{sel}"].v.toFixed({dec}) + "{suffix}"; }}}}, {t:.3f});')


H = []
SCENES = []


def scene(id_, html, t0, t1, punch=True, bg=None):
    H.append(f'<div class="sc" id="{id_}">{html}</div>')
    show(f"#{id_}", t0); hide(f"#{id_}", t1)
    if punch:
        to(f"#{id_}", {"scale": 1.07}, {"scale": 1}, t0, 0.32, "power3.out")
    if bg:
        st("#bg", {"backgroundColor": bg}, t0)


def word(id_, text, y, size=96, colour=INK, extra=""):
    return f'<div class="w" id="{id_}" style="top:{y}px;font-size:{size}px;color:{colour};{extra}">{text}</div>'


# ================================================================== scenes (v2: "How Creedom works in 4 beats")
END = D + [DUR]
STEPS = ["UPLOAD", "SCAN", "FLAG", "FIX"]

# P: pickup (frame one) -- CHECK YOUR REEL IN 4 BEATS; the ring fills a quarter per beat
quarters = ("M 540 560 A 360 360 0 0 1 900 920", "M 900 920 A 360 360 0 0 1 540 1280",
            "M 540 1280 A 360 360 0 0 1 180 920", "M 180 920 A 360 360 0 0 1 540 560")
ring = f'<circle cx="540" cy="920" r="360" stroke="rgba(243,67,162,.15)" stroke-width="34" fill="none"/>' + "".join(
    f'<path id="rg{k}" d="{d}" stroke="{PINK}" stroke-width="34" fill="none" stroke-linecap="round" pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1"/>'
    for k, d in enumerate(quarters))
scene("s0", word("p1", "CHECK YOUR REEL IN", 380, 78) +
      f'<svg viewBox="0 0 1080 1920" style="position:absolute;inset:0">{ring}</svg>' +
      f'<div class="big3" id="b3">4</div>' + word("p2", "BEATS", 1330, 120, PINK), 0, D[0], punch=False)
to("#b3", {"scale": 1.25}, {"scale": 1}, 0, 0.3, "power3.out")
to("#p2", {"scale": 1.18}, {"scale": 1}, bt(-1, 1), 0.25, "power2.out")
for k, t in enumerate([bt(-1, 0), bt(-1, 1), bt(-1, 2), D[0] - 0.12]):
    to(f"#rg{k}", {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, t, 0.18, "power2.out")

# 1: LOSE THEM AT 0:02?
crowd = "".join(f'<i class="pp" id="pp{k}" style="left:{150 + (k % 5) * 170}px;top:{820 + (k // 5) * 150}px"></i>' for k in range(25))
scene("s1", word("l1", "LOSE THEM", 420, 120) + word("l2", 'AT <b class="pill">0:02</b>?', 560, 120) + crowd, D[0], D[1])
rise("#l1", bt(0, 0) - 0.05, 0.25)
slam("#l2", bt(0, 1))
for k in range(25):
    pop(f"#pp{k}", bt(0, 0) + 0.02 * (k % 5) + 0.03 * (k // 5), 0.25, 30, 0.3)
leave = [k for k in range(25) if k not in (2, 6, 13, 19, 21)]
random.Random(4).shuffle(leave)
hits = [bt(0, 2), half(0, 2), bt(0, 3), half(0, 3)]
for n, k in enumerate(leave):
    to(f"#pp{k}", {"y": 0, "opacity": 1}, {"y": 420, "opacity": 0}, hits[n % 4] + 0.04 * (n // 4), 0.35, "power2.in")

# 2: INSTAGRAM WON'T TELL YOU WHY (dark flip)
qs = "".join(f'<b class="q" id="q{k}" style="left:{x}px;top:{y}px;font-size:{s}px">?</b>'
             for k, (x, y, s) in enumerate(((110, 1080, 200), (820, 1000, 240), (230, 1300, 150), (760, 1290, 170))))
scene("s2", word("n0", "INSTAGRAM WON'T", 470, 96, "#fff") + word("n1", "TELL YOU", 600, 150, "#fff") + word("n2", "WHY.", 760, 280, PINK) + qs,
      D[1], D[2], bg=INK)
rise("#n0", bt(1, 0) - 0.05, 0.25)
slam("#n1", bt(1, 1))
slam("#n2", bt(1, 2))
for k, t in enumerate([bt(1, 3), half(1, 3), bt(1, 3) + 0.15, half(1, 3) + 0.12]):
    pop(f"#q{k}", t, 0.25, 0, 0.2, rot=-30)

# 3: HERE'S HOW -- 1 2 3 4 on the four beats (still dark, building to the lift)
nums = "".join(f'<b class="cnt" id="cn{k}" style="left:{90 + k * 235}px">{k + 1}</b>' for k in range(4))
scene("s3", word("h1", "HERE'S HOW CREEDOM", 520, 86, "#fff") + word("h2", "WORKS", 630, 150, PINK) + nums, D[2], D[3])
rise("#h1", bt(2, 0) - 0.05, 0.25)
slam("#h2", bt(2, 0) + 0.1)
for k in range(4):
    slam(f"#cn{k}", bt(2, k), 2.4, 0.12)

# step tracker (bars 3-6)
H.append('<div id="steps">' + "".join(f'<div class="stp" id="stp{k}"><b>{k + 1}</b>{n}</div>' for k, n in enumerate(STEPS)) + '</div>')
show("#steps", D[3]); hide("#steps", D[7])
for k in range(4):
    st(f"#stp{k}", {"backgroundColor": PINK, "color": "#fff"}, D[3 + k])
    to(f"#stp{k}", {"scale": 1.3}, {"scale": 1}, D[3 + k], 0.3, "back.out(2)")


def step_label(id_, k):
    return f'<div class="stl" id="{id_}"><b>{k + 1}</b>{STEPS[k]}</div>'


# 4: STEP 1 UPLOAD (on the energy lift)
scene("s4", step_label("u0", 0) +
      '<div class="up" id="up"><img src="assets/img/logo_creedom.png"><div class="drop" id="drop"><span>Upload from phone</span><span>Paste a link</span></div>'
      '<div class="pbar"><i id="upb"></i></div><div class="upok" id="upok">Uploaded ✓</div></div>'
      '<div class="reelcard" id="rc"><b>your next reel</b></div>', D[3], D[4], bg=SOFT)
to("#flash", {"opacity": 0.9}, {"opacity": 0}, D[3] - 0.02, 0.25, "power2.out", pre=False)
slam("#u0", bt(3, 0))
pop("#up", bt(3, 0) + 0.05, 0.3, 60, 0.6)
to("#rc", {"opacity": 0, "y": 700, "rotation": 12, "scale": 1}, {"opacity": 1, "y": 0, "rotation": -4, "scale": 1}, bt(3, 1) - 0.25, 0.25, "power3.out")
to("#rc", {"scale": 1}, {"scale": 0.2, "y": -260}, bt(3, 2) - 0.15, 0.15, "power3.in")
st("#rc", {"opacity": 0}, bt(3, 2))
to("#drop", {"backgroundColor": "rgba(243,67,162,0)"}, {"backgroundColor": "rgba(243,67,162,.18)"}, bt(3, 2) - 0.05, 0.1, "none")
to("#upb", {"scaleX": 0}, {"scaleX": 1}, bt(3, 2), bt(3, 3) - bt(3, 2), "none")
pop("#upok", bt(3, 3), 0.25, 20, 0.6)

# 5 + 6: STEP 2 SCAN, STEP 3 FLAG (one strip, continuous)
thumbs = "".join(
    f'<div class="th" id="th{k}" style="left:{60 + k * 122}px"><i style="background:linear-gradient(160deg,{a},{b})"></i><small>0:0{k + 1}</small></div>'
    for k, (a, b) in enumerate([("#ff8a50", PINK), ("#ff9a60", "#f05aa8"), ("#7a5af0", "#c64ad8"), ("#4a6ee6", "#28c8be"),
                                ("#ffaa3c", "#f0505a"), ("#3cc8a0", "#3c8ce6"), ("#ff8a50", PINK), ("#9650dc", "#4a6ee6")]))
scene("s5", step_label("sc1", 1) + step_label("sc2", 2) + f'<div id="strip">{thumbs}<i id="scanbar"></i></div>' +
      '<div class="note" id="sn">every second, like a viewer</div>' +
      '<div class="flag" id="flag"><i>0:02</i><b>Weak hook</b></div><div class="fix" id="fl2">this is where they leave</div>', D[4], D[6])
slam("#sc1", bt(4, 0))
steps = [bt(4, 0), half(4, 0), bt(4, 1), half(4, 1), bt(4, 2), half(4, 2), bt(4, 3), half(4, 3)]
for k, t in enumerate(steps):
    to("#scanbar", {"x": k * 122}, {"x": (k + 1) * 122}, t, (steps[k + 1] - t) if k < 7 else 0.29, "none")
    to(f"#th{k}", {"y": 0}, {"y": -18}, t, 0.1, "power2.out")
    to(f"#th{k}", {"y": -18}, {"y": 0}, t + 0.1, 0.18, "power2.in")
    st(f"#th{k} small", {"color": PINK}, t)
rise("#sn", bt(4, 1), 0.3, 30)
hide("#scanbar", D[5]); hide("#sn", D[5]); hide("#sc1", D[5] - 0.02)
slam("#sc2", bt(5, 0))
to("#th1", {"y": 0, "scale": 1}, {"y": -90, "scale": 1.4}, bt(5, 1) - 0.08, 0.3, "back.out(1.8)")
st("#th1", {"zIndex": 5}, bt(5, 1) - 0.08)
st("#th1 i", {"outline": "12px solid #e5333a"}, bt(5, 1) - 0.08)
for k in (0, 2, 3, 4, 5, 6, 7):
    to(f"#th{k}", {"opacity": 1}, {"opacity": 0.35}, bt(5, 1) - 0.08, 0.2, "power2.out")
pop("#flag", bt(5, 2), 0.3, 50, 0.4)
rise("#fl2", bt(5, 3) - 0.05, 0.3, 40)

# 7: STEP 4 FIX -- the hook gets rewritten on the beat
scene("s6", step_label("fx0", 3) +
      '<div class="hook"><small>YOUR HOOK AT 0:00</small><div class="old" id="old">"wait for it..."<i id="strike"></i></div>'
      '<div class="new" id="new">"Here\'s the result first"</div></div><div class="fix" id="fx2" style="top:1320px">Fix: show the result first</div>',
      D[6], D[7])
slam("#fx0", bt(6, 0))
to("#strike", {"scaleX": 0}, {"scaleX": 1}, bt(6, 1) - 0.05, 0.18, "power2.out")
to("#old", {"opacity": 1, "y": 0}, {"opacity": 0.35, "y": 0}, bt(6, 1) + 0.1, 0.2, "power2.out")
slam("#new", bt(6, 2), 1.8)
rise("#fx2", bt(6, 3) - 0.05, 0.3, 30)

# 8: recap -- one step lights per beat
icons = "".join(f'<div class="rk" id="rk{k}" style="left:{70 + k * 240}px"><b>{k + 1}</b><span>{n}</span></div>' for k, n in enumerate(STEPS))
scene("s7", word("r1", "4 BEATS.", 470, 170) + word("r2", "EVERY REEL.", 650, 110, PINK) + icons, D[7], D[8])
slam("#r1", bt(7, 0))
rise("#r2", bt(7, 0) + 0.15, 0.25)
for k in range(4):
    to(f"#rk{k}", {"opacity": 0.25, "scale": 0.8, "backgroundColor": "#ffffff"}, {"opacity": 1, "scale": 1, "backgroundColor": PINK}, bt(7, k) - 0.04, 0.2, "back.out(2)")

# 9: calm bar -- the tension before the score
scene("s8", word("t1", "AND YOUR SCORE IS", 760, 92) + '<div id="dr"><i id="drf"></i></div>', D[8], D[9], punch=False)
rise("#t1", bt(8, 0), 0.6, 40)
to("#drf", {"scaleX": 0}, {"scaleX": 1}, bt(8, 0), D[9] - bt(8, 0) - 0.05, "power1.in")
to("#s8", {"scale": 1}, {"scale": 1.06}, D[8], D[9] - D[8], "none")

# 10: THE DROP -- 4.2 / 5 (EXAMPLE)
stars = "".join(f'<i class="star" id="sr{k}"></i>' for k in range(5))
scene("s9", '<div class="scard" id="scd"><small>HOOK SCORE</small><div class="score"><b id="scv">0.0</b><span>/ 5</span></div>'
      f'<div class="stars">{stars}</div><div class="ex" id="ex">EXAMPLE</div></div>' + "".join(f'<i class="cf" id="cf{k}"></i>' for k in range(16)),
      D[9], D[10], bg=PINK)
to("#flash", {"opacity": 1}, {"opacity": 0}, D[9] - 0.02, 0.3, "power2.out", pre=False)
slam("#scd", bt(9, 0), 1.6, 0.16)
count("#scv", 0, 4.2, bt(9, 0), 0.55)
for k in range(4):
    pop(f"#sr{k}", bt(9, k), 0.25, 0, 0.2)
to("#sr4", {"opacity": 0, "scale": 0.2}, {"opacity": 0.45, "scale": 1}, half(9, 3), 0.25, "back.out(2)")
slam("#ex", bt(9, 1), 1.8)
rr = random.Random(9)
for k in range(16):
    a = rr.uniform(0, 2 * math.pi); d = rr.uniform(320, 620)
    to(f"#cf{k}", {"opacity": 1, "x": 0, "y": 0, "rotation": 0}, {"opacity": 0, "x": round(math.cos(a) * d), "y": round(math.sin(a) * d), "rotation": rr.randint(-180, 180)},
       bt(9, 0), 0.9, "power3.out", pre=False)

# 11: BEFORE YOU POST
scene("s10", word("bp1", "ALL BEFORE YOU POST", 420, 86) + '<div class="btn" id="btn"><span id="bt1">Check my reel</span><span id="bt2">✓ Checked</span></div>',
      D[10], D[11], bg=SOFT)
rise("#bp1", bt(10, 0) - 0.05, 0.25)
pop("#btn", bt(10, 0), 0.3, 60, 0.6)
to("#btn", {"scale": 1}, {"scale": 0.9}, bt(10, 1) - 0.06, 0.06, "power2.in")
to("#btn", {"scale": 0.9}, {"scale": 1}, bt(10, 1), 0.25, "back.out(3)")
st("#btn", {"backgroundColor": INK}, bt(10, 2)); hide("#bt1", bt(10, 2)); show("#bt2", bt(10, 2))

# 12: END
scene("s11", '<div class="logo-card big" id="lc2"><img src="assets/img/logo_creedom.png"></div>' +
      word("e1", "Check your reel in 4 beats", 1080, 62) + '<div class="url" id="url">creedom.ai</div>', D[11], DUR, bg=SOFT)
slam("#lc2", D[11], 2.4, 0.18)
to("#flash", {"opacity": 0.8}, {"opacity": 0}, D[11] - 0.02, 0.3, "power2.out", pre=False)
rise("#e1", D[11] + 0.25, 0.35)
pop("#url", D[11] + 0.6, 0.35, 30, 0.6)

# ================================================================== rhythm layer on every beat
for i, t in enumerate(B):
    k = (i - 3) % 4                      # beat in bar (pickup = beats 1..3 of bar -1)
    for j in range(4):
        st(f"#m{j}", {"backgroundColor": PINK if j == k else "rgba(26,16,32,.14)", "scale": 1.25 if j == k else 1}, t)
    st(f"#m{k}", {"scale": 1}, t + 0.12)
    to("#dots", {"scale": 1.035 if k == 0 else 1.018}, {"scale": 1}, t, 0.3, "power2.out")
# metronome brightens on the dark and pink bars
for t0, t1 in ((D[1], D[3]), (D[9], D[10])):
    st("#metro", {"filter": "brightness(1.8)"}, t0); st("#metro", {"filter": "none"}, t1)
st("#dots", {"opacity": 0.25}, D[1]); st("#dots", {"opacity": 1}, D[3])
st("#dots", {"opacity": 0.35}, D[9]); st("#dots", {"opacity": 1}, D[10])

CSS = f"""
@font-face {{ font-family: Poppins; font-weight: 600; src: url("assets/fonts/Poppins-SemiBold.ttf"); }}
@font-face {{ font-family: Poppins; font-weight: 700; src: url("assets/fonts/Poppins-Bold.ttf"); }}
@font-face {{ font-family: Poppins; font-weight: 800; src: url("assets/fonts/Poppins-ExtraBold.ttf"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {SOFT}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; font-family: Poppins; font-weight: 800; color: {INK}; }}
#bg {{ position: absolute; inset: 0; background: {SOFT}; }}
#dots {{ position: absolute; inset: -60px; background-image: radial-gradient(rgba(243,67,162,.22) 4px, transparent 4.5px); background-size: 46px 46px; }}
.sc {{ position: absolute; inset: 0; opacity: 0; transform-origin: 540px 900px; }}
#s0 {{ opacity: 1; }}
.w {{ position: absolute; left: 40px; right: 40px; text-align: center; line-height: 1.02; letter-spacing: -.01em; white-space: nowrap; }}
.pill {{ background: {PINK}; color: #fff; padding: 0 24px; border-radius: 26px; }}
.big3 {{ position: absolute; left: 0; right: 0; top: 520px; text-align: center; font-size: 640px; line-height: 1; color: {INK}; }}
.pp {{ position: absolute; width: 96px; height: 120px; opacity: 0; }}
.pp:before {{ content: ""; position: absolute; left: 26px; top: 0; width: 44px; height: 44px; border-radius: 50%; background: {INK}; }}
.pp:after {{ content: ""; position: absolute; left: 8px; top: 52px; width: 80px; height: 62px; border-radius: 40px 40px 14px 14px; background: {PINK}; }}
.gt {{ font: 700 30px Poppins; fill: #8a6a86; }}
.q {{ position: absolute; color: {PINK}; opacity: 0; font-weight: 800; }}
#rays {{ position: absolute; left: 540px; top: 760px; width: 0; height: 0; }}
.ray {{ position: absolute; left: -16px; top: -1400px; width: 32px; height: 1400px; transform-origin: 16px 1400px;
  background: linear-gradient(rgba(255,255,255,0), rgba(255,255,255,.22)); }}
.logo-card {{ position: absolute; left: 140px; top: 600px; width: 800px; height: 320px; background: #fff; border-radius: 60px; display: flex;
  align-items: center; justify-content: center; box-shadow: 0 40px 80px rgba(110,10,70,.35); opacity: 0; }}
.logo-card img {{ width: 620px; }}
.logo-card.big {{ top: 640px; }}
#strip {{ position: absolute; left: 0; top: 820px; width: 1080px; height: 360px; }}
.th {{ position: absolute; top: 0; width: 110px; }}
.th i {{ display: block; width: 110px; height: 196px; border-radius: 18px; box-shadow: 0 10px 20px rgba(0,0,0,.18); }}
.th small {{ display: block; text-align: center; margin-top: 12px; font: 700 30px Poppins; color: #a88aa2; }}
#scanbar {{ position: absolute; left: 48px; top: -24px; width: 14px; height: 244px; border-radius: 7px; background: {PINK}; box-shadow: 0 0 30px {PINK}; }}
.flag {{ position: absolute; left: 150px; top: 1250px; display: flex; align-items: center; gap: 26px; background: #fff; padding: 26px 36px; border-radius: 34px;
  box-shadow: 0 20px 40px rgba(0,0,0,.15); opacity: 0; }}
.flag i {{ font-style: normal; background: {PINK}; color: #fff; font-size: 52px; padding: 8px 22px; border-radius: 20px; }}
.flag b {{ font-size: 64px; }}
.fix {{ position: absolute; left: 0; right: 0; top: 1430px; text-align: center; font: 700 48px Poppins; color: #8a3a72; opacity: 0; }}
.score {{ position: absolute; left: 0; right: 0; top: 640px; text-align: center; }}
.score b {{ font-size: 380px; line-height: 1; }}
.score span {{ font-size: 120px; color: #b48aa8; }}
.stars {{ position: absolute; left: 0; right: 0; top: 1150px; display: flex; justify-content: center; gap: 30px; }}
.star {{ width: 110px; height: 110px; background: {PINK}; opacity: 0;
  clip-path: polygon(50% 0, 61% 35%, 98% 35%, 68% 57%, 79% 91%, 50% 70%, 21% 91%, 32% 57%, 2% 35%, 39% 35%); }}
.ex {{ position: absolute; left: 50%; top: 1340px; margin-left: -150px; width: 300px; text-align: center; background: {INK}; color: {BLUSH};
  font-size: 44px; padding: 12px 0; border-radius: 40px; opacity: 0; }}
.btn {{ position: absolute; left: 160px; top: 820px; width: 760px; height: 200px; border-radius: 100px; background: {PINK}; color: #fff; font-size: 76px;
  display: flex; align-items: center; justify-content: center; box-shadow: 0 30px 60px rgba(243,67,162,.4); opacity: 0; }}
.btn span {{ position: absolute; }} #bt2 {{ opacity: 0; color: {BLUSH}; }}
.cf {{ position: absolute; left: 530px; top: 980px; width: 26px; height: 26px; opacity: 0; background: {PINK}; border-radius: 6px; }}
.cf:nth-child(3n) {{ background: {INK}; }} .cf:nth-child(3n+1) {{ background: #ffb84a; }}
.chip {{ position: absolute; left: 80px; right: 80px; height: 150px; background: #fff; border-radius: 75px; display: flex; align-items: center;
  font-size: 44px; padding-left: 36px; gap: 26px; white-space: nowrap; box-shadow: 0 18px 36px rgba(0,0,0,.12); opacity: 0; }}
.chip i {{ width: 70px; height: 70px; border-radius: 50%; background: {PINK}; flex: none; }}
.url {{ position: absolute; left: 0; right: 0; top: 1300px; text-align: center; font-size: 110px; color: {PINK}; opacity: 0; }}
.cnt {{ position: absolute; top: 900px; width: 200px; text-align: center; font-size: 300px; color: #fff; opacity: 0; line-height: 1; }}
#steps {{ position: absolute; left: 60px; right: 60px; top: 340px; display: flex; gap: 14px; z-index: 40; opacity: 0; }}
.stp {{ flex: 1; text-align: center; background: #fff; color: #b48aa8; border-radius: 30px; font-size: 32px; padding: 12px 0; box-shadow: 0 8px 16px rgba(0,0,0,.08); }}
.stp b {{ margin-right: 8px; }}
.stl {{ position: absolute; left: 0; right: 0; top: 470px; text-align: center; font-size: 120px; opacity: 0; }}
.stl b {{ display: inline-block; width: 140px; height: 140px; line-height: 146px; border-radius: 50%; background: {PINK}; color: #fff; margin-right: 26px; font-size: 96px; vertical-align: middle; }}
.up {{ position: absolute; left: 140px; top: 760px; width: 800px; height: 600px; background: #fff; border-radius: 50px; box-shadow: 0 30px 60px rgba(110,10,70,.18); opacity: 0; padding: 40px; }}
.up img {{ height: 64px; display: block; margin: 0 auto; }}
.drop {{ margin: 34px auto 0; height: 270px; border: 6px dashed #f2a7cf; border-radius: 34px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px; }}
.drop span {{ font: 700 40px Poppins; color: #8a6a86; }}
.pbar {{ margin-top: 34px; height: 30px; border-radius: 15px; background: #f6d6e7; overflow: hidden; }}
.pbar i {{ display: block; height: 100%; background: {PINK}; transform-origin: 0 50%; transform: scaleX(0); }}
.upok {{ position: absolute; right: 40px; bottom: 20px; font-size: 44px; color: {PINK}; opacity: 0; }}
.reelcard {{ position: absolute; left: 400px; top: 820px; width: 280px; height: 500px; border-radius: 34px; background: linear-gradient(150deg,#3c64e6,#22c4b6); z-index: 6;
  box-shadow: 0 30px 50px rgba(0,0,0,.3); opacity: 0; display: flex; align-items: center; justify-content: center; }}
.reelcard b {{ background: #fff; font: 800 30px Poppins; padding: 14px 18px; border-radius: 16px; }}
.note {{ position: absolute; left: 0; right: 0; top: 1240px; text-align: center; font: 700 46px Poppins; color: #8a3a72; opacity: 0; }}
.hook {{ position: absolute; left: 90px; right: 90px; top: 760px; background: #fff; border-radius: 50px; padding: 50px; box-shadow: 0 30px 60px rgba(110,10,70,.18); text-align: center; }}
.hook small {{ display: block; font: 700 34px Poppins; color: #b48aa8; letter-spacing: .06em; }}
.old {{ position: relative; display: inline-block; margin-top: 30px; font-size: 76px; color: #8a6a86; }}
.old i {{ position: absolute; left: -10px; right: -10px; top: 52%; height: 12px; background: #e5333a; transform-origin: 0 50%; transform: scaleX(0); }}
.new {{ margin-top: 30px; font-size: 72px; color: {PINK}; opacity: 0; }}
.rk {{ position: absolute; top: 950px; width: 220px; height: 260px; border-radius: 40px; text-align: center; padding-top: 30px; box-shadow: 0 16px 30px rgba(0,0,0,.1); }}
.rk b {{ display: block; font-size: 110px; line-height: 1; color: {INK}; }}
.rk span {{ display: block; margin-top: 20px; font-size: 38px; color: {INK}; }}
#dr {{ position: absolute; left: 190px; right: 190px; top: 920px; height: 36px; border-radius: 18px; background: rgba(243,67,162,.18); overflow: hidden; }}
#drf {{ display: block; height: 100%; background: {PINK}; transform-origin: 0 50%; transform: scaleX(0); }}
.scard {{ position: absolute; left: 90px; right: 90px; top: 560px; height: 860px; background: #fff; border-radius: 60px; box-shadow: 0 40px 80px rgba(110,10,70,.35); opacity: 0; }}
.scard small {{ position: absolute; left: 0; right: 0; top: 70px; text-align: center; font: 700 44px Poppins; color: #b48aa8; letter-spacing: .08em; }}
.scard .score {{ top: 150px; }} .scard .stars {{ top: 600px; }} .scard .ex {{ top: 740px; }}
#metro {{ position: absolute; left: 50%; top: 280px; margin-left: -150px; width: 300px; display: flex; gap: 20px; z-index: 50; }}
#metro i {{ flex: 1; height: 18px; border-radius: 9px; background: rgba(26,16,32,.14); }}
#flash {{ position: absolute; inset: 0; background: #fff; opacity: 0; z-index: 60; }}
"""

html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>Creedom: beat-synced explainer 9x16</title>
<script src="assets/vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="42" data-width="1080" data-height="1920">
  <div id="bg"></div><div id="dots"></div>
  {"".join(H)}
  <div id="metro"><i id="m0"></i><i id="m1"></i><i id="m2"></i><i id="m3"></i></div>
  <div id="flash"></div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const __rv = {{}};
const tl = gsap.timeline({{paused: true}});
{chr(10).join(TL)}
{chr(10).join(f'gsap.set("{s}", {{{k}: {json.dumps(v) if isinstance(v, str) else v}}});' for (s, k), (t, kind, v) in sorted(EARLY.items()) if kind == "from")}
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
(P / "index.html").write_text(html)
print(f"index.html: {len(TL)} entries, bars at {[round(x, 2) for x in D]}, duration {DUR}")
