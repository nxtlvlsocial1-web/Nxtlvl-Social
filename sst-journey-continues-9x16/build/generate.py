"""SST "The Journey Continues" (new brief, 9:16, about 58 s): writes index.html, plan/sfx_events.json, plan/edit.json.

From the client brief (brief/brief.pdf, brief/brief.txt): a restrained, resilience-led documentary brand film. Arc: unseen
work -> reported challenges -> pause -> resolve -> forward movement -> brand. Palette deep navy, matte black, white, with
restrained royal-blue accents; one font family (Montserrat); the official logo exactly as supplied, on a white card.
Owner's changes to the brief: no "far from over" anywhere; the brand is said and shown as "Sports Science Technology"
(the closing line is the name; the end card reads SPORTS SCIENCE TECHNOLOGY / THE JOURNEY CONTINUES., the brief's title).
The allegation stays exactly as the brief attributes it ("A published account describes alleged ..."), with the brief's
on-screen attribution, readable; the disruption visuals are symbolic only (no fake evidence, messages or people).
Footage: Pexels (licence and list in plan/footage.json), graded by build/prep.py.
python3 build/prep.py && python3 build/generate.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(ROOT, "plan", "words.json")))
E = json.load(open(os.path.join(ROOT, "plan", "edl.json")))
DUR, CARD = E["dur"], E["card"]
LW = {}
for w in W:
    LW.setdefault(w["line"], []).append(w)
start = {k: v[0]["t0"] for k, v in LW.items()}
endl = {k: v[-1]["t1"] for k, v in LW.items()}
SENT = json.load(open(os.path.join(ROOT, "plan", "sentences.json")))
JS, SFX, HTML = [], [], []
NAVY, BLACK, ROYAL, WHITE = "#050a1a", "#030407", "#3a66ff", "#ffffff"


def js(s):
    JS.append(s)


def sfx(kind, t):
    SFX.append({"type": kind, "t": round(max(0, t), 3)})


def ft(sel, t, d, frm, to_, ease="power3.out"):
    js(f'tl.fromTo("{sel}", {frm}, {{...{to_}, duration: {d}, ease: "{ease}", immediateRender: false}}, {max(0, t):.3f});')


def to(sel, t, d, props, ease="power2.out"):
    js(f'tl.to("{sel}", {{...{props}, duration: {d}, ease: "{ease}"}}, {max(0, t):.3f});')


def wt(line, word):
    for w in LW[line]:
        if re.sub(r"[^a-z]", "", w["w"].lower()).startswith(word):
            return w["t0"]
    raise SystemExit(f"{word} not in {line}")


# sentence ids (build/relabel.py): j00-j01 S1, j02-j04 S2, j05-j06 S3, j07 the owner's line (S3 end), j08-j09 S4, j10-j11 S5, j12-j14 S6
S3, S4, S5 = start["j05"], start["j08"], start["j10"]

# ------------------------------------------------------------------ footage: each shot on its own track, a slow dissolve in,
# a slow push (scale 1.0 -> 1.07): documentary pace, every shot keeps moving
vids = []
for k, s in enumerate(E["shots"]):
    vids.append(f'<video class="shot" id="{s["id"]}" src="assets/video/{s["id"]}.mp4" data-start="{s["t"]:.3f}" data-duration="{s["d"]:.3f}" '
                f'data-media-start="0" data-track-index="{k + 1}" muted playsinline></video>')
    # the first shot is already half up on frame 0 (the thumbnail) and lifts out of the dark; the rest dissolve in
    ft(f"#{s['id']}", s["t"], 1.2 if k == 0 else .45, "{opacity: .55}" if k == 0 else "{opacity: 0}", "{opacity: 1}", "power1.inOut")
    js(f'tl.fromTo("#{s["id"]}", {{scale: 1.0}}, {{scale: 1.07, duration: {s["d"]:.2f}, ease: "none", immediateRender: false}}, {s["t"]:.3f});')

# ------------------------------------------------------------------ light: the grade darkens through the challenge and the test,
# then the workspace gains light as the work resumes (the brief's "gradual shift toward balanced tones")
HTML.append('<div id="dark"></div><div id="dawn"></div>')
ft("#dark", S3 - .6, 1.6, "{opacity: 0}", "{opacity: 1}", "power1.inOut")
to("#dark", start["j09"] + .4, 3.2, "{opacity: 0}", "power1.inOut")
ft("#dawn", S5 - .4, 6.0, "{opacity: 0}", "{opacity: 1}", "power1.inOut")
to("#dawn", CARD - .4, .5, "{opacity: 0}", "power1.in")

# ------------------------------------------------------------------ symbolic digital disruption (S3 only, restrained): a faint
# network of lines drawing in, scanline flickers and a few small horizontal jolts on the picture. No readable interface.
NET = [(140, 980, 420, 860), (420, 860, 610, 1040), (610, 1040, 900, 930), (420, 860, 520, 620), (520, 620, 830, 700),
       (830, 700, 900, 930), (140, 980, 300, 1210), (300, 1210, 610, 1040), (610, 1040, 760, 1260), (520, 620, 260, 560)]
nodes = sorted({(x, y) for a in NET for x, y in (a[:2], a[2:])})
HTML.append('<svg id="net" viewBox="0 0 1080 1920">'
            + "".join(f'<line class="nl" x1="{a}" y1="{b}" x2="{c}" y2="{d}"/>' for a, b, c, d in NET)
            + "".join(f'<circle class="nn" cx="{x}" cy="{y}" r="6"/>' for x, y in nodes) + "</svg>")
js(f'tl.fromTo("#net .nl", {{strokeDasharray: 420, strokeDashoffset: 420}}, {{strokeDashoffset: 0, duration: 2.4, stagger: .22, ease: "power1.inOut", immediateRender: false}}, {S3 + .6:.3f});')
ft("#net .nn", S3 + 1.0, .5, "{opacity: 0}", "{opacity: 1}", "power1.out")
ft("#net", S3 + .5, .8, "{opacity: 0}", "{opacity: .55}", "power1.out")
# owner: "it needs to stop, for the greater good": on "stop" the disruption visuals cut out, one low hit, and the frame holds still
to("#net", wt("j07", "stop"), .25, "{opacity: 0}", "power2.in")
sfx("thump", wt("j07", "stop"))
HTML.append('<div id="scan"></div>')
flick = [S3 + .9, start["j06"] - .25, wt("j06", "hacking"), wt("j06", "tracking"), wt("j06", "disrupt"), endl["j06"] + .2]
for t in flick:
    ft("#scan", t, .05, "{opacity: 0}", "{opacity: .55}", "none")
    to("#scan", t + .12, .1, "{opacity: 0}", "none")
    sfx("scan_tick", t)
for t in flick[1:5]:                                   # a small jolt on whatever shot is up (transform only)
    js(f'tl.to(".shot", {{x: 14, duration: .04, ease: "none"}}, {t:.3f}); tl.to(".shot", {{x: -8, duration: .04, ease: "none"}}, {t + .04:.3f}); '
       f'tl.to(".shot", {{x: 0, duration: .05, ease: "none"}}, {t + .08:.3f});')
sfx("revbass", S3 - .9)

# ------------------------------------------------------------------ headlines: the brief's on-screen text, two beats each
HEADS = [("EVERY VISION", "HAS A JOURNEY.", 0.0, 1.2, start["j02"]),
         ("YEARS OF WORK.", 'A VISION WITH <em>PURPOSE</em>.', start["j02"], wt("j04", "vision"), S3),
         ("CHALLENGES BEHIND THE SCENES.", "ALLEGATIONS DESCRIBED IN A PUBLISHED ACCOUNT", S3, start["j06"], start["j07"] - .1),
         ("IT NEEDS TO STOP.", 'FOR THE <em>GREATER GOOD</em>.', start["j07"] - .15, wt("j07", "for"), S4),
         ("THE JOURNEY IS TESTED.", 'THE VISION <em>REMAINS</em>.', wt("j08", "tested") - .2, start["j09"], S5),
         ("THE WORK CONTINUES.", 'THE VISION <em>MOVES FORWARD</em>.', S5, start["j11"], CARD)]
for k, (a, b, t0, tb, t1) in enumerate(HEADS):
    cls = " attr" if k == 2 else ""
    HTML.append(f'<div class="hd{cls}" id="hd{k}"><div class="ln a"><span>{a}</span></div><div class="ln b"><span>{b}</span></div><i class="bar"></i></div>')
    if t0:                                             # hidden lines and bar from the start, so nothing shows before its cue
        js(f'tl.set("#hd{k} .a span, #hd{k} .b span", {{yPercent: 110}}, 0); tl.set("#hd{k} .bar", {{scaleX: 0}}, 0);')
    else:
        js(f'tl.set("#hd{k} .b span", {{yPercent: 110}}, 0);')
    js(f'tl.set("#hd{k}", {{opacity: 1}}, {t0:.3f});')
    if t0 == 0:                                        # on screen from frame 0 (the thumbnail carries the hook)
        js(f'tl.set("#hd{k} .a span", {{yPercent: 0}}, 0); tl.set("#hd{k} .bar", {{scaleX: 1}}, 0);')
    else:
        ft(f"#hd{k} .a span", t0, .7, "{yPercent: 110}", "{yPercent: 0}", "power3.out")
    ft(f"#hd{k} .b span", tb - .05, .7, "{yPercent: 110}", "{yPercent: 0}", "power3.out")
    if t0:
        ft(f"#hd{k} .bar", t0 + .15, .8, "{scaleX: 0}", "{scaleX: 1}", "power3.inOut")
        sfx("swish", t0 - .05)
    to(f"#hd{k}", t1 - .45, .4, "{opacity: 0, y: -10}", "power2.in")
for k, t in ((1, wt("j04", "vision") + .35), (3, wt("j07", "greater") + .2), (4, start["j09"] + .35), (5, start["j11"] + .35)):
    ft(f"#hd{k} em", t, .6, "{backgroundSize: '0% 100%'}", "{backgroundSize: '100% 100%'}", "power2.out")

# ------------------------------------------------------------------ subtitles: the exact script, 1-2 lines, on a subtle backing
subs = []
for lid in sorted(LW):
    ws = LW[lid]
    words = SENT[lid].split()
    words = words if len(words) == len(ws) else [w["w"] for w in ws]
    # clauses at commas and ellipses; short clauses join the next; a clause over 52 characters (more than two lines) splits into balanced halves
    pairs, clauses, cur = list(zip(words, ws)), [], []
    for w, t in pairs:
        cur.append((w, t))
        if w[-1] in ",?.…":
            clauses.append(cur); cur = []
    if cur:
        clauses.append(cur)
    L = lambda c: len(" ".join(x for x, _ in c))
    cs = []

    def split(c):
        if len(" ".join(x for x, _ in c)) <= 52 or len(c) < 4:
            cs.append(c); return
        tot, best = len(" ".join(x for x, _ in c)), None
        for i in range(2, len(c) - 1):
            d = abs(len(" ".join(x for x, _ in c[:i])) - tot / 2)
            best = (d, i) if best is None or d < best[0] else best
        split(c[:best[1]]); split(c[best[1]:])
    for c in clauses:
        split(c)
    k = 0                                              # then a fragment under 18 characters joins its neighbour
    while k + 1 < len(cs):
        if L(cs[k]) < 18 and L(cs[k] + cs[k + 1]) <= 52:
            cs[k:k + 2] = [cs[k] + cs[k + 1]]
        else:
            k += 1
    for c in cs:
        subs.append((" ".join(x for x, _ in c), c[0][1]["t0"], c[-1][1]["t1"]))
for k, (txt, t0, t1) in enumerate(subs):
    nxt = subs[k + 1][1] if k + 1 < len(subs) else t1 + .6
    off = min(t1 + .45, nxt - .14)
    HTML.append(f'<div class="sub" id="sb{k}"><span>{txt}</span></div>')
    ft(f"#sb{k}", t0 - .05, .15, "{opacity: 0, y: 8}", "{opacity: 1, y: 0}", "power2.out")
    to(f"#sb{k}", off, .12, "{opacity: 0}", "none")

# ------------------------------------------------------------------ end card: deep navy, a soft blue light sweep, the official
# logo exactly as supplied, one controlled bass impact, then the name and the brief's title line
HTML.append('<div id="card"><i id="sweep"></i><div id="logo"><img src="assets/img/sst_logo.jpg" alt="Sports Science Technology"></div>'
            '<div id="nm">SPORTS SCIENCE TECHNOLOGY</div><div id="tag">THE JOURNEY CONTINUES.</div></div>')
ft("#card", CARD, .9, "{opacity: 0}", "{opacity: 1}", "power2.inOut")
ft("#sweep", CARD + .2, 2.6, "{xPercent: -160}", "{xPercent: 160}", "power2.inOut")
ft("#logo", CARD + .9, 1.0, "{opacity: 0, scale: .95}", "{opacity: 1, scale: 1}", "power3.out")
sfx("impact_low", CARD + .9)
ft("#nm", start["j14"] - .1, .7, "{opacity: 0, y: 14}", "{opacity: 1, y: 0}", "power3.out")
ft("#tag", endl["j14"] + .25, .8, "{opacity: 0, y: 14}", "{opacity: 1, y: 0}", "power3.out")
sfx("riser_low", CARD - 1.0)

CSS = f"""
@font-face {{ font-family: Mont; font-weight: 100 900; src: url("assets/fonts/montserrat.ttf"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {BLACK}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {BLACK}; font-family: Mont; color: {WHITE}; }}
.shot {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; opacity: 0; transform-origin: 50% 45%; }}
#dark {{ position: absolute; inset: 0; pointer-events: none; opacity: 0; background: radial-gradient(90% 70% at 50% 45%, rgba(4,8,22,.35), rgba(2,4,10,.72)); }}
#dawn {{ position: absolute; inset: 0; pointer-events: none; opacity: 0; mix-blend-mode: screen;
  background: radial-gradient(80% 55% at 70% 20%, rgba(170,195,255,.20), rgba(90,120,220,.06) 55%, rgba(0,0,0,0) 80%); }}
#net {{ position: absolute; inset: 0; width: 1080px; height: 1920px; opacity: 0; }}
#net .nl {{ stroke: {ROYAL}; stroke-width: 2; opacity: .8; }} #net .nn {{ fill: #8fb0ff; opacity: 0; }}
#scan {{ position: absolute; inset: 0; pointer-events: none; opacity: 0; mix-blend-mode: screen;
  background: repeating-linear-gradient(0deg, rgba(120,160,255,.10) 0 2px, rgba(0,0,0,0) 2px 6px), linear-gradient(90deg, rgba(58,102,255,.12), rgba(0,0,0,0) 40%, rgba(58,102,255,.10)); }}
#shade {{ position: absolute; inset: 0; pointer-events: none;
  background: linear-gradient(rgba(3,5,12,.80) 0%, rgba(3,5,12,.18) 32%, rgba(3,5,12,0) 50%, rgba(3,5,12,.22) 66%, rgba(3,5,12,.84) 100%); }}
.hd {{ position: absolute; left: 70px; right: 70px; top: 300px; opacity: 0; }}
.ln {{ overflow: hidden; padding: 4px 0; }} .ln span {{ display: inline-block; font-weight: 800; letter-spacing: .02em; line-height: 1.08; }}
.ln.a span {{ font-size: 60px; }} .ln.b span {{ font-size: 60px; color: #dfe6ff; }}
.hd.attr .ln.b span {{ font-size: 36px; font-weight: 700; letter-spacing: .06em; color: #c9d5ff; margin-top: 10px; }}
.bar {{ display: block; width: 150px; height: 6px; margin-top: 20px; background: {ROYAL}; transform-origin: 0 50%; }}
em {{ font-style: normal; padding: 0 8px; background-repeat: no-repeat; background-position: 0 100%; background-size: 0% 100%;
  background-image: linear-gradient({ROYAL}, {ROYAL}); color: {WHITE}; }}
.sub {{ position: absolute; z-index: 6; left: 80px; right: 80px; top: 1400px; text-align: center; opacity: 0; }}
.sub span {{ display: inline-block; font-weight: 700; font-size: 44px; line-height: 1.3; padding: 10px 22px; border-radius: 12px; background: rgba(3,6,16,.62); }}
#card {{ position: absolute; inset: 0; z-index: 5; background: radial-gradient(70% 45% at 50% 45%, #0d1838, {NAVY} 78%); opacity: 0; overflow: hidden; }}
#sweep {{ position: absolute; top: -200px; left: 0; width: 700px; height: 2400px; transform: rotate(18deg);
  background: linear-gradient(90deg, rgba(58,102,255,0), rgba(90,130,255,.22) 50%, rgba(58,102,255,0)); }}
#logo {{ position: absolute; left: 140px; right: 140px; top: 650px; padding: 32px; border-radius: 24px; background: #fff; box-shadow: 0 30px 80px rgba(0,0,0,.5); opacity: 0; }}
#logo img {{ display: block; width: 100%; }}
#nm, #tag {{ position: absolute; left: 0; right: 0; text-align: center; opacity: 0; font-weight: 800; letter-spacing: .06em; }}
#nm {{ top: 1130px; font-size: 46px; }} #tag {{ top: 1205px; font-size: 40px; color: #b9c8ff; letter-spacing: .08em; }}
"""
html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>SST The Journey Continues 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
      {''.join(vids)}
      <div id="shade"></div>
      {chr(10).join(HTML)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{paused: true}});
      {chr(10).join("      " + j for j in JS).strip()}
      tl.set({{}}, {{}}, {DUR:.2f});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(ROOT, "index.html"), "w").write(html)
SFX.sort(key=lambda e: e["t"])
json.dump(SFX, open(os.path.join(ROOT, "plan", "sfx_events.json"), "w"), indent=0)
json.dump({"dur": DUR}, open(os.path.join(ROOT, "plan", "edit.json"), "w"), indent=1)
print(f"wrote index.html: {DUR:.2f} s, {len(JS)} timeline lines, {len(SFX)} sfx, {len(subs)} subtitles")
