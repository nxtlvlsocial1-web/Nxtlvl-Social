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


# ================================================================== scenes
END = D + [DUR]

# P: pickup (frame one) -- YOUR REEL HAS 3 SECONDS
ring = "".join(
    f'<path id="rg{k}" d="{d}" stroke="{PINK}" stroke-width="34" fill="none" stroke-linecap="round"/>'
    for k, d in enumerate(("M 540 560 A 360 360 0 0 1 851.8 1100", "M 838 1120 A 360 360 0 0 1 242 1120", "M 228.2 1100 A 360 360 0 0 1 525 560")))
scene("s0", word("p1", "YOUR REEL HAS", 380, 78) +
      f'<svg id="ring" viewBox="0 0 1080 1920" style="position:absolute;inset:0">{ring}</svg>' +
      f'<div class="big3" id="b3">3</div>' + word("p2", "SECONDS", 1330, 120, PINK), 0, D[0], punch=False)
to("#b3", {"scale": 1.25}, {"scale": 1}, 0, 0.3, "power3.out")
slam("#p2", bt(-1, 1))
for k in range(3):
    to(f"#rg{k}", {"opacity": 1, "scale": 1}, {"opacity": 0.12, "scale": 1}, bt(-1, k), 0.12, "power2.out")
to("#b3", {"scale": 1}, {"scale": 1.12}, bt(-1, 2), 0.12, "power2.out")
to("#b3", {"scale": 1.12}, {"scale": 1}, bt(-1, 2) + 0.12, 0.25, "power2.out")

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
    t = hits[n % 4] + 0.04 * (n // 4)
    to(f"#pp{k}", {"y": 0, "opacity": 1}, {"y": 420, "opacity": 0}, t, 0.35, "power2.in")

# 2: INSTAGRAM SHOWS YOU WHERE.
graph = (f'<svg id="gr" viewBox="0 0 900 520" style="position:absolute;left:90px;top:760px;width:900px;height:520px">'
         f'<path id="gax" d="M60 20 L60 470 L870 470" stroke="#c9a9bd" stroke-width="10" fill="none" pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1"/>'
         f'<path id="gln" d="M60 60 L180 80 L260 380 L420 420 L600 440 L860 455" stroke="{PINK}" stroke-width="16" fill="none" stroke-linejoin="round" '
         f'stroke-linecap="round" pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1"/>'
         f'<circle id="gdot" cx="260" cy="380" r="26" fill="{INK}" stroke="#fff" stroke-width="8"/>'
         f'<text x="60" y="510" class="gt">0:00</text><text x="230" y="510" class="gt">0:02</text><text x="800" y="510" class="gt">0:15</text></svg>')
scene("s2", word("g1", "INSTAGRAM SHOWS YOU", 420, 78) + word("g2", "WHERE.", 520, 170, PINK) + graph, D[1], D[2])
rise("#g1", bt(1, 0) - 0.05, 0.25)
to("#gax", {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, bt(1, 0), 0.3, "power2.out")
to("#gln", {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, bt(1, 1) - 0.05, bt(1, 3) - bt(1, 1), "power1.inOut")
slam("#g2", bt(1, 2))
pop("#gdot", bt(1, 3), 0.3, 0, 0.2)

# 3: NOT WHY. ...AND ONLY AFTER YOU POST
qs = "".join(f'<b class="q" id="q{k}" style="left:{x}px;top:{y}px;font-size:{s}px;transform:rotate({r}deg)">?</b>'
             for k, (x, y, s, r) in enumerate(((110, 1050, 200, -14), (820, 980, 240, 12), (200, 1180, 150, 8), (760, 1170, 170, -10), (480, 1150, 120, 4))))
scene("s3", word("n1", "NOT", 520, 200, "#fff") + word("n2", "WHY.", 720, 260, PINK) + qs +
      word("n3", "AND ONLY <u>AFTER</u> YOU POST", 1430, 58, BLUSH), D[2], D[3], bg=INK)
slam("#n1", bt(2, 0))
slam("#n2", bt(2, 1))
snr = [e["t"] for e in A["events"] if e["drum"] == "snare" and D[2] < e["t"] < D[3]]
qt = sorted(set([bt(2, 2), bt(2, 3)] + snr))[:5]
for k, t in enumerate(qt):
    pop(f"#q{k}", t, 0.25, 0, 0.2, rot=-30)
rise("#n3", bt(2, 3) - 0.08, 0.3, 40)

# 4: CREEDOM reveal on the energy lift
burst = "".join(f'<i class="ray" style="transform:rotate({k * 15}deg)"></i>' for k in range(24))
scene("s4", f'<div id="rays">{burst}</div><div class="logo-card" id="lc"><img src="assets/img/logo_creedom.png"></div>' +
      word("c1", "WATCHES YOUR REEL", 1080, 74, "#fff") + word("c2", "SECOND", 1200, 150, "#fff") + word("c3", "BY SECOND", 1360, 150, INK),
      D[3], D[4], bg=PINK)
to("#flash", {"opacity": 0.9}, {"opacity": 0}, D[3] - 0.02, 0.25, "power2.out", pre=False)
slam("#lc", bt(3, 0), 2.6, 0.18)
to("#rays", {"rotation": 0, "opacity": 0}, {"rotation": 40, "opacity": 1}, D[3], D[4] - D[3], "none")
rise("#c1", bt(3, 1) - 0.05, 0.25)
slam("#c2", bt(3, 2))
slam("#c3", bt(3, 3))

# 5 + 6: scan every second, find the exact moment
thumbs = "".join(
    f'<div class="th" id="th{k}" style="left:{60 + k * 122}px"><i style="background:linear-gradient(160deg,{a},{b})"></i><small>0:0{k + 1}</small></div>'
    for k, (a, b) in enumerate([("#ff8a50", PINK), ("#ff9a60", "#f05aa8"), ("#7a5af0", "#c64ad8"), ("#4a6ee6", "#28c8be"),
                                ("#ffaa3c", "#f0505a"), ("#3cc8a0", "#3c8ce6"), ("#ff8a50", PINK), ("#9650dc", "#4a6ee6")]))
scene("s5", word("sc1", "SCANS EVERY SECOND", 420, 82) + f'<div id="strip">{thumbs}<i id="scanbar"></i></div>' +
      word("sc2", "FINDS THE EXACT MOMENT", 420, 70, PINK, "opacity:0") +
      '<div class="flag" id="flag"><i>0:02</i><b>Weak hook</b></div><div class="fix" id="fix">Fix: show the result first</div>',
      D[4], D[6])
rise("#sc1", bt(4, 0) - 0.05, 0.25)
steps = [bt(4, 0), half(4, 0), bt(4, 1), half(4, 1), bt(4, 2), half(4, 2), bt(4, 3), half(4, 3)]
for k, t in enumerate(steps):
    to("#scanbar", {"x": k * 122}, {"x": (k + 1) * 122}, t, steps[k + 1] - t if k < 7 else 0.29, "none")
    to(f"#th{k}", {"y": 0}, {"y": -18}, t, 0.1, "power2.out")
    to(f"#th{k}", {"y": -18}, {"y": 0}, t + 0.1, 0.18, "power2.in")
    st(f"#th{k} small", {"color": PINK}, t)
hide("#scanbar", D[5])
hide("#sc1", D[5] - 0.02); slam("#sc2", bt(5, 0))
to("#th1", {"y": 0, "scale": 1}, {"y": -150, "scale": 1.5}, bt(5, 1) - 0.08, 0.3, "back.out(1.8)")
st("#th1", {"zIndex": 5}, bt(5, 1) - 0.08)
st("#th1 i", {"outline": f"12px solid {PINK}"}, bt(5, 1) - 0.08)
for k in (0, 2, 3, 4, 5, 6, 7):
    to(f"#th{k}", {"opacity": 1}, {"opacity": 0.35}, bt(5, 1) - 0.08, 0.2, "power2.out")
pop("#flag", bt(5, 2), 0.3, 50, 0.4)
rise("#fix", bt(5, 3) - 0.05, 0.3, 40)

# 7: SCORES IT 4.2 / 5 (EXAMPLE)
stars = "".join(f'<i class="star" id="sr{k}"></i>' for k in range(5))
scene("s7", word("so1", "SCORES YOUR REEL", 420, 82) + '<div class="score"><b id="scv">0.0</b><span>/ 5</span></div>' +
      f'<div class="stars">{stars}</div><div class="ex" id="ex">EXAMPLE</div>', D[6], D[7])
rise("#so1", bt(6, 0) - 0.05, 0.25)
count("#scv", 0, 4.2, bt(6, 0), bt(6, 3) - bt(6, 0))
for k in range(4):
    pop(f"#sr{k}", bt(6, k), 0.25, 0, 0.2)
to("#sr4", {"opacity": 0, "scale": 0.2}, {"opacity": 0.45, "scale": 1}, half(6, 3), 0.25, "back.out(2)")
slam("#ex", bt(6, 3), 1.8)

# 8: BEFORE YOU POST
scene("s8", word("bp1", "BEFORE YOU POST", 420, 92) + '<div class="btn" id="btn"><span id="bt1">Check my reel</span><span id="bt2">✓ Checked</span></div>' +
      "".join(f'<i class="cf" id="cf{k}"></i>' for k in range(12)), D[7], D[8])
rise("#bp1", bt(7, 0) - 0.05, 0.25)
pop("#btn", bt(7, 0), 0.3, 60, 0.6)
to("#btn", {"scale": 1}, {"scale": 0.9}, bt(7, 1) - 0.06, 0.06, "power2.in")
to("#btn", {"scale": 0.9}, {"scale": 1}, bt(7, 1), 0.25, "back.out(3)")
st("#btn", {"backgroundColor": INK}, bt(7, 2)); hide("#bt1", bt(7, 2)); show("#bt2", bt(7, 2))
rr = random.Random(9)
for k in range(12):
    a = rr.uniform(0, 2 * math.pi); d = rr.uniform(240, 460)
    to(f"#cf{k}", {"opacity": 1, "x": 0, "y": 0, "rotation": 0}, {"opacity": 0, "x": round(math.cos(a) * d), "y": round(math.sin(a) * d), "rotation": rr.randint(-180, 180)},
       bt(7, 2), 0.7, "power3.out", pre=False)

# 9: calm bar -- FIX IT. POST IT.
scene("s9", word("f1", "FIX IT.", 700, 190) + word("f2", "POST IT.", 920, 190, PINK), D[8], D[9], punch=False, bg=SOFT)
rise("#f1", bt(8, 0), 0.6, 50)
rise("#f2", bt(8, 2), 0.6, 50)
to("#s9", {"scale": 1}, {"scale": 1.05}, D[8], D[9] - D[8], "none")

# 10: KEEP THEM PAST 0:03 (the dots stay this time)
crowd2 = "".join(f'<i class="pp" id="pq{k}" style="left:{150 + (k % 5) * 170}px;top:{820 + (k // 5) * 150}px"></i>' for k in range(25))
scene("s10", word("k1", 'KEEP THEM PAST <b class="pill">0:03</b>', 440, 96) + crowd2 + '<div class="ex" id="ex2" style="top:1600px">EXAMPLE</div>', D[9], D[10])
slam("#k1", bt(9, 0))
waves = [bt(9, 0), half(9, 0), bt(9, 1), half(9, 1), bt(9, 2)]
for k in range(25):
    pop(f"#pq{k}", waves[k // 5] + 0.03 * (k % 5), 0.25, 30, 0.3)
for k in (3, 17):
    to(f"#pq{k}", {"y": 0, "opacity": 1}, {"y": 300, "opacity": 0}, bt(9, 3), 0.35, "power2.in")
pop("#ex2", bt(9, 3), 0.25, 0, 0.5)

# 11: everything in Creedom, one chip per beat
chips = ["Check a reel before you post", "Free account audit", "Scripts in your voice", "DMs to your comments"]
scene("s11", word("a1", "ALL IN CREEDOM", 400, 92) +
      "".join(f'<div class="chip" id="ch{k}" style="top:{620 + k * 190}px"><i></i>{c}</div>' for k, c in enumerate(chips)), D[10], D[11])
rise("#a1", bt(10, 0) - 0.05, 0.25)
for k in range(4):
    to(f"#ch{k}", {"opacity": 0, "x": -260 if k % 2 == 0 else 260}, {"opacity": 1, "x": 0}, bt(10, k) - 0.05, 0.25, "back.out(1.6)")

# 12: END
scene("s12", '<div class="logo-card big" id="lc2"><img src="assets/img/logo_creedom.png"></div>' +
      word("e1", "Check your next reel", 1080, 66) + word("e2", "before you post", 1170, 66, PINK) +
      '<div class="url" id="url">creedom.ai</div>', D[11], DUR, bg=SOFT)
slam("#lc2", D[11], 2.4, 0.18)
to("#flash", {"opacity": 0.8}, {"opacity": 0}, D[11] - 0.02, 0.3, "power2.out", pre=False)
rise("#e1", D[11] + 0.25, 0.35)
rise("#e2", D[11] + 0.45, 0.35)
pop("#url", D[11] + 0.7, 0.35, 30, 0.6)

# ================================================================== rhythm layer on every beat
for i, t in enumerate(B):
    k = (i - 3) % 4                      # beat in bar (pickup = beats 1..3 of bar -1)
    for j in range(4):
        st(f"#m{j}", {"backgroundColor": PINK if j == k else "rgba(26,16,32,.14)", "scale": 1.25 if j == k else 1}, t)
    st(f"#m{k}", {"scale": 1}, t + 0.12)
    to("#dots", {"scale": 1.035 if k == 0 else 1.018}, {"scale": 1}, t, 0.3, "power2.out")
# metronome goes white on the dark and pink bars
for t0, t1, c in ((D[2], D[3], "rgba(255,255,255,.22)"), (D[3], D[4], "rgba(255,255,255,.35)")):
    st("#metro", {"filter": "brightness(1.6)"}, t0); st("#metro", {"filter": "none"}, t1)
st("#bg", {"backgroundColor": SOFT}, D[4])
st("#dots", {"opacity": 0.25}, D[2]); st("#dots", {"opacity": 1}, D[4])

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
.cf {{ position: absolute; left: 530px; top: 910px; width: 26px; height: 26px; opacity: 0; background: {PINK}; border-radius: 6px; }}
.cf:nth-child(3n) {{ background: {INK}; }} .cf:nth-child(3n+1) {{ background: #ffb84a; }}
.chip {{ position: absolute; left: 80px; right: 80px; height: 150px; background: #fff; border-radius: 75px; display: flex; align-items: center;
  font-size: 44px; padding-left: 36px; gap: 26px; white-space: nowrap; box-shadow: 0 18px 36px rgba(0,0,0,.12); opacity: 0; }}
.chip i {{ width: 70px; height: 70px; border-radius: 50%; background: {PINK}; flex: none; }}
.url {{ position: absolute; left: 0; right: 0; top: 1300px; text-align: center; font-size: 110px; color: {PINK}; opacity: 0; }}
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
