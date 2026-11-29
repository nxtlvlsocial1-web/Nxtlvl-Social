"""Creedom "The Thumb Test" 3D (HyperFrames + three.js). Writes index.html and plan/sfx_events.json.

Two layers on one GSAP timeline: the pixel-rendered 3D world (build/scene.js, a pure function of t, driven by a setter
tween) and a DOM layer with the pixel-font counter and text. Everything is placed on the analysed beat grid.
"""
import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent
A = json.loads((P / "plan/audiomap.json").read_text())
B, D = A["grid"]["beats_sec"], A["grid"]["downbeats_sec"]
DUR = 29.3
bt = lambda bar, b: B[3 + 4 * bar + b]
S1 = D[1]
COUNT = [B[3 + 2 * k] for k in range(15)]          # 15 -> 0; the 0 lands on D[7]

TL, SFX = [], []


def js(s):
    TL.append(s)


def sfx(kind, t, gain=0):
    SFX.append({"kind": kind, "t": round(t, 3), "gain": gain})


# ---------------------------------------------------------------- text blocks
YEL, PINK = "#ffd84a", "#ff8ccc"
BLOCKS = [
    (0, D[1], "WHY PEOPLE", "", "SKIP YOUR REEL", None),
    (D[1], D[3], "EACH GATE", "", "= 1 SECOND", None),
    (D[3], D[5], "MOST LEAVE", "", "AT 0:02", "EXAMPLE"),
    (D[5], D[6], "INSTAGRAM WON'T", "", "TELL YOU WHY", None),
    (D[6], D[7], "CREEDOM CHECKS", "", "EVERY SECOND", None),
    (D[7], D[8], "FOUND", "", "THE PROBLEM", None),
    (D[8], D[9], "IT SHOWS", "", "THE FIX", None),
    (D[9], D[10], "NOW THEY", "", "STAY", "EXAMPLE"),
    (D[10], DUR + 1, "TEST YOUR REEL", "", "CREEDOM.AI", None),
]
HI = {"SKIP": "#ff5a64", "SECOND": YEL, "WHY": "#ff5a64", "PROBLEM": "#ff5a64", "SCROLL": YEL, "ZERO": YEL, "MOVE": YEL, "VIEWERS'": YEL, "SEC": YEL, "VIEWERS": YEL, "0:02": YEL, "WHERE": YEL,
       "IT?": YEL, "DIDN'T": "#ff5a64", "FIX": PINK, "STAY": YEL, "POST": PINK, "CREEDOM.AI": YEL, "CREEDOM": PINK}


def colour_words(s):
    return " ".join(f'<span style="color:{HI[w]}">{w}</span>' if w in HI else w for w in s.split(" "))


html_blocks = []
for n, (t0, t1, l1, l1b, l2, chip) in enumerate(BLOCKS):
    line1 = colour_words(f"{l1} {l1b}".strip())
    big = len(l2) <= 12
    html_blocks.append(f'<div class="tb" id="tb{n}"><div class="l1">{line1}</div><div class="l2 {"big" if big else ""}">{colour_words(l2)}</div>'
                       + (f'<div class="chip">{chip}</div>' if chip else "") + '</div>')
    first = n == 0
    js(f'tl.fromTo("#tb{n}", {{opacity: {1 if first else 0}, y: {0 if first else 40}}}, {{opacity: 1, y: 0, duration: 0.18, ease: "power3.out", immediateRender: false}}, {max(0, t0 - 0.02):.3f});')
    js(f'tl.set("#tb{n}", {{opacity: 0}}, {t1 - 0.01:.3f});')

# beat pulse on the text and a pop on each counter tick
for k, t in enumerate(B):
    amp = 1.07 if (k - 3) % 4 == 0 else 1.04
    js(f'tl.fromTo("#txt", {{scale: {amp}}}, {{scale: 1, duration: 0.3, ease: "power2.out", immediateRender: false}}, {t:.3f});')
# WATCHING counter: 8 people start, most leave at 0:02, they come back after the fix
js(f'tl.fromTo("#wch", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.2, ease: "power3.out", immediateRender: false}}, {D[1] + 0.1:.3f});')
js(f'tl.set("#wch", {{opacity: 0}}, {D[10] - 0.01:.3f});')
steps = [(bt(3, 0), 6), (bt(3, 1), 5), (bt(3, 2), 4), (bt(3, 3), 2)]
up = [B[3 + 4 * 9 + k] for k in range(4)]
up = [up[0], (up[0] + up[1]) / 2, up[1], (up[1] + up[2]) / 2, up[2], (up[2] + up[3]) / 2]
steps += [(t, 3 + n) for n, t in enumerate(up)]
for t, v in steps:
    col = "#ff5a64" if v <= 4 else ("#ffd84a" if v < 8 else "#fff6fb")
    js(f'tl.set("#wn", {{textContent: "{v}", color: "{col}"}}, {t:.3f});')
    js(f'tl.fromTo("#wn", {{scale: 1.6}}, {{scale: 1, duration: 0.22, ease: "back.out(2)", immediateRender: false}}, {t:.3f});')
    sfx("hurt" if t < D[5] else "coin", t, -11 if t < D[5] else -12)
js(f'tl.set("#wn", {{textContent: "8", color: "#fff6fb"}}, {D[9] - 0.05:.3f});') if False else None

# flashes: into the phone, the zero, the fix, back out
for t, a in ((S1 - 0.03, 0.95), (D[7], 0.5), (D[8], 0.6), (D[10], 0.9)):
    js(f'tl.fromTo("#flash", {{opacity: {a}}}, {{opacity: 0, duration: 0.28, ease: "power2.out", immediateRender: false}}, {t:.3f});')

# the 3D layer follows the timeline
js(f'(() => {{ let cur = 0; const R = {{ t(v) {{ if (v === undefined) return cur; cur = v; window.__render3 && window.__render3(v); }} }}; '
   f'tl.fromTo(R, {{t: 0}}, {{t: {DUR:.2f}, duration: {DUR:.2f}, ease: "none", immediateRender: false}}, 0); }})();')

# ---------------------------------------------------------------- sound events (mixed by build/mix.py)
sfx("jump", bt(0, 2), -8)
sfx("jump", D[6] - 0.2, -7)
for b in (2, 3):
    sfx("coin", bt(6, b), -12)
sfx("hurt", D[7], -6)
sfx("powerup", D[8], -6)
sfx("complete", D[10], -5)

CSS = """
@font-face { font-family: Pix; src: url("assets/fonts/PressStart2P.woff2"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #1d1030; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #1d1030; font-family: Pix; }
#gl3d { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; image-rendering: pixelated; }
#hdr { position: absolute; left: 0; right: 0; top: 0; height: 760px; background: linear-gradient(rgba(18,8,32,.94) 0%, rgba(18,8,32,.86) 62%, rgba(18,8,32,0) 100%); }
#scan { position: absolute; inset: 0; background: repeating-linear-gradient(rgba(0,0,0,0) 0 3px, rgba(0,0,0,.12) 3px 4px); pointer-events: none; }
#vig { position: absolute; inset: 0; background: radial-gradient(80% 60% at 50% 50%, rgba(0,0,0,0) 60%, rgba(10,4,20,.45) 100%); }
#txt { position: absolute; left: 0; right: 0; top: 410px; height: 260px; transform-origin: 540px 120px; }
.tb { position: absolute; left: 40px; right: 40px; top: 0; text-align: center; opacity: 0; color: #fff6fb;
  text-shadow: 6px 6px 0 #1a1020, -3px -3px 0 #1a1020, 3px -3px 0 #1a1020, -3px 3px 0 #1a1020; }
.l1 { font-size: 40px; line-height: 1.3; }
.l2 { font-size: 56px; line-height: 1.4; margin-top: 10px; }
.l2.big { font-size: 72px; }
.chip { display: inline-block; margin-top: 18px; font-size: 22px; background: #F343A2; color: #fff; padding: 10px 18px 8px; text-shadow: none; }
#wch { position: absolute; left: 0; right: 0; top: 250px; text-align: center; opacity: 0; }
#wch span { display: block; font-size: 26px; color: #ffc6e0; text-shadow: 4px 4px 0 #1a1020; }
#wn { display: inline-block; margin-top: 8px; font-size: 96px; font-weight: normal; color: #fff6fb; text-shadow: 8px 8px 0 #F343A2, -4px -4px 0 #1a1020, 4px -4px 0 #1a1020, -4px 4px 0 #1a1020; transform-origin: 50% 50%; }
#cnt { display: none; position: absolute; left: 0; right: 0; top: 250px; text-align: center; font-size: 120px; color: #fff6fb;
  text-shadow: 9px 9px 0 #F343A2, -4px -4px 0 #1a1020, 4px -4px 0 #1a1020, -4px 4px 0 #1a1020; transform-origin: 540px 60px; }
#flash { position: absolute; inset: 0; background: #fff; opacity: 0; }
"""
SCENE = (P / "build/scene.js").read_text()
C = {"beats": B, "downs": D, "dur": DUR}
html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>Creedom: The Thumb Test 3D 9x16</title>
<script src="assets/vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="42" data-width="1080" data-height="1920">
  <canvas id="gl3d" width="360" height="640"></canvas>
  <div id="hdr"></div><div id="scan"></div><div id="vig"></div>
  <div id="wch"><span>WATCHING</span><b id="wn">8</b></div>
  <div id="txt">{"".join(html_blocks)}</div>
  <div id="flash"></div>
</div>
<script>
window.__hf = window.__hf || {{}}; window.__hf.buildReady = window.__hf.buildReady || {{}};
window.__hf.buildReady.scene3d = new Promise((r) => {{ window.__sceneReady = r; }});
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{paused: true}});
{chr(10).join(TL)}
tl.set({{}}, {{}}, {DUR:.2f});
gsap.set(".tb", {{opacity: 0}}); gsap.set("#tb0", {{opacity: 1}});
window.__timelines["main"] = tl;
</script>
<script type="module">
const C = {json.dumps(C)};
{SCENE}
</script>
</body>
</html>
"""
(P / "index.html").write_text(html)
(P / "plan/sfx_events.json").write_text(json.dumps(sorted(SFX, key=lambda e: e["t"]), indent=0))
print(f"index.html: {len(TL)} timeline entries, {len(SFX)} sfx, duration {DUR}")
