"""SST "Body understanding & module introduction" (9:16, 40.2 s): writes index.html, plan/sfx_events.json, plan/edit.json.

From the client brief (brief/brief.pdf, brief/brief.txt): client wording preserved for every voiceover line and every
on-screen line; question-led premium sports documentary; SST red #ed0d15 and blue #1c348e (sampled from the official logo)
as accents on deep navy, white type, one font family (Montserrat); the official logo used exactly as supplied, on a white
card, never redrawn or recoloured. Claim boundary: "many players" only; no numbers, names, team marks, performance claims,
dashboards or readings. Footage: Pexels (licence in footage/pexels/pexels.json), graded by build/prep.py.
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
NAVY, RED, BLUE, WHITE = "#060b1c", "#ed0d15", "#1c348e", "#ffffff"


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


# ------------------------------------------------------------------ footage: each shot on its own track, a short dissolve in,
# a slow push (scale 1.0 -> 1.06) so every shot keeps moving
vids = []
for k, s in enumerate(E["shots"]):
    vids.append(f'<video class="shot" id="{s["id"]}" src="assets/video/{s["id"]}.mp4" data-start="{s["t"]:.3f}" data-duration="{s["d"]:.3f}" '
                f'data-media-start="0" data-track-index="{k + 1}" muted playsinline></video>')
    fade = .01 if k == 0 else .3
    ft(f"#{s['id']}", s["t"], fade, "{opacity: 0}", "{opacity: 1}", "none")
    js(f'tl.fromTo("#{s["id"]}", {{scale: 1.0}}, {{scale: 1.06, duration: {s["d"]:.2f}, ease: "none", immediateRender: false}}, {s["t"]:.3f});')
    if k:
        sfx("whoosh_soft", s["t"] - .05) if k in (3, 6, 8, 11) else None

# ------------------------------------------------------------------ headlines: the brief's on-screen text, revealed in two beats
HEADS = [("j00", "WHAT WOULD YOU LIKE TO UNDERSTAND", "ABOUT YOUR BODY?", 0.35, wt("j00", "about"), start["j01"]),
         ("j01", "BUILT FOR INTERNATIONAL CRICKET", "&amp; OTHER SPORTS", start["j01"], wt("j01", "and"), start["j02"]),
         ("j02", "BUT I'M A BEGINNER.", "CAN I USE THE SYSTEM?", start["j02"], wt("j03", "can"), start["j04"]),
         ("j04", 'YES &#8212; IF YOU HAVE THE <em class="r">COMMITMENT</em>', 'TO <em class="b">COMPLETE THE PROCESS</em>.', start["j04"], wt("j04", "complete"), start["j05"]),
         ("j06", "TESTED BY", "MANY PLAYERS", start["j06"] - .05, wt("j07", "many"), CARD)]
for k, (lid, a, b, t0, tb, t1) in enumerate(HEADS):
    HTML.append(f'<div class="hd" id="hd{k}"><div class="ln a"><span>{a}</span></div><div class="ln b"><span>{b}</span></div><i class="bar"></i></div>')
    js(f'tl.set("#hd{k}", {{opacity: 1}}, {t0:.3f});')
    ft(f"#hd{k} .a span", t0, .55, "{yPercent: 110}", "{yPercent: 0}", "power3.out")
    ft(f"#hd{k} .b span", tb - .05, .55, "{yPercent: 110}", "{yPercent: 0}", "power3.out")
    ft(f"#hd{k} .bar", t0 + .1, .6, "{scaleX: 0}", "{scaleX: 1}", "power3.inOut")
    to(f"#hd{k}", t1 - .3, .3, "{opacity: 0, y: -12}", "power2.in")
    sfx("swish", t0 - .05)
# restrained emphasis on the commitment line (the brief: emphasise COMMITMENT and COMPLETE THE PROCESS)
ft("#hd3 em.r", wt("j04", "commitment"), .5, "{backgroundSize: '0% 100%'}", "{backgroundSize: '100% 100%'}", "power2.out")
ft("#hd3 em.b", wt("j04", "complete"), .5, "{backgroundSize: '0% 100%'}", "{backgroundSize: '100% 100%'}", "power2.out")
# the proof line lands with a single understated accent
ft("#hd4 .b span", wt("j07", "many") + .5, .5, "{scale: 1}", "{scale: 1.05, transformOrigin: '0% 50%'}", "power2.out")
sfx("impact_soft", wt("j07", "many")); sfx("riser_low", CARD - 1.0)

# ------------------------------------------------------------------ the body/movement outline (restrained; no readings)
# a thin line figure that draws itself in the hook, beside the question; purely illustrative
FIG = ('<svg id="fig" viewBox="0 0 120 220"><g fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
       '<circle class="p" cx="60" cy="22" r="13"/><path class="p" d="M60 36 L60 104"/><path class="p" d="M60 52 L28 84 M60 52 L94 70"/>'
       '<path class="p" d="M60 104 L36 160 L30 206 M60 104 L84 156 L98 200"/></g>'
       f'<circle class="j" cx="60" cy="52" r="3.6" fill="{RED}"/><circle class="j" cx="60" cy="104" r="3.6" fill="{RED}"/><circle class="j" cx="84" cy="156" r="3.6" fill="{RED}"/></svg>')
HTML.append(FIG)
js(f'tl.fromTo("#fig .p", {{strokeDasharray: 200, strokeDashoffset: 200}}, {{strokeDashoffset: 0, duration: 1.4, stagger: .15, ease: "power2.inOut", immediateRender: false}}, {wt("j00", "body") - .5:.3f});')
ft("#fig .j", wt("j00", "body") + .6, .4, "{scale: 0, transformOrigin: '50% 50%'}", "{scale: 1, transformOrigin: '50% 50%'}", "back.out(2.5)")
to("#fig", start["j01"] - .3, .3, "{opacity: 0}")

# ------------------------------------------------------------------ subtitles: the exact script, 1-2 lines, on a subtle backing
subs = []
for lid in sorted(LW):
    ws = LW[lid]
    words = SENT[lid].split()
    words = words if len(words) == len(ws) else [w["w"] for w in ws]
    chunk, cs = [], []
    for w, t in zip(words, ws):
        chunk.append((w, t))
        if len(" ".join(x for x, _ in chunk)) > 30 or w[-1] in ",?.":
            cs.append(chunk); chunk = []
    if chunk:
        cs.append(chunk)
    for c in cs:
        subs.append((" ".join(x for x, _ in c), c[0][1]["t0"], c[-1][1]["t1"]))
for k, (txt, t0, t1) in enumerate(subs):
    nxt = subs[k + 1][1] if k + 1 < len(subs) else t1 + .6
    off = min(t1 + .45, nxt - .05)
    HTML.append(f'<div class="sub" id="sb{k}"><span>{txt}</span></div>')
    ft(f"#sb{k}", t0 - .05, .15, "{opacity: 0, y: 8}", "{opacity: 1, y: 0}", "power2.out")
    to(f"#sb{k}", off, .12, "{opacity: 0}", "none")

# ------------------------------------------------------------------ end card: the official logo exactly as supplied, the CTA
HTML.append(f'<div id="card"><i class="dr"></i><i class="db"></i><div id="logo"><img src="assets/img/sst_logo.jpg" alt="Sports Science Technology"></div>'
            '<div id="cta1">WANT TO KNOW MORE?</div><div id="cta2">CONNECT WITH SST</div></div>')
ft("#card", CARD, .6, "{opacity: 0}", "{opacity: 1}", "power2.out")
ft("#card .dr", CARD + .1, .8, "{xPercent: -120}", "{xPercent: 0}", "power3.out")
ft("#card .db", CARD + .2, .8, "{xPercent: 120}", "{xPercent: 0}", "power3.out")
ft("#logo", CARD + .35, .8, "{opacity: 0, scale: .94}", "{opacity: 1, scale: 1}", "power3.out")
ft("#cta1", start["j08"], .5, "{opacity: 0, y: 16}", "{opacity: 1, y: 0}", "power3.out")
ft("#cta2", start["j09"], .5, "{opacity: 0, y: 16}", "{opacity: 1, y: 0}", "power3.out")
sfx("whoosh_soft", CARD)

CSS = f"""
@font-face {{ font-family: Mont; font-weight: 100 900; src: url("assets/fonts/montserrat.ttf"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {NAVY}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {NAVY}; font-family: Mont; color: {WHITE}; }}
.shot {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; opacity: 0; transform-origin: 50% 45%; }}
#shade {{ position: absolute; inset: 0; pointer-events: none;
  background: linear-gradient(rgba(6,11,28,.78) 0%, rgba(6,11,28,.15) 32%, rgba(6,11,28,0) 50%, rgba(6,11,28,.2) 66%, rgba(6,11,28,.82) 100%); }}
.hd {{ position: absolute; left: 70px; right: 70px; top: 300px; opacity: 0; }}
.ln {{ overflow: hidden; padding: 4px 0; }} .ln span {{ display: inline-block; font-weight: 800; letter-spacing: .02em; line-height: 1.06; }}
.ln.a span {{ font-size: 56px; }} .ln.b span {{ font-size: 70px; }}
.bar {{ display: block; width: 180px; height: 8px; margin-top: 18px; background: linear-gradient(90deg, {RED} 0 50%, {BLUE} 50% 100%); transform-origin: 0 50%; }}
em {{ font-style: normal; padding: 0 8px; background-repeat: no-repeat; background-position: 0 100%; background-size: 0% 100%; }}
em.r {{ background-image: linear-gradient({RED}, {RED}); }} em.b {{ background-image: linear-gradient({BLUE}, {BLUE}); }}
#fig {{ position: absolute; right: 90px; top: 760px; width: 170px; height: 312px; opacity: .9; filter: drop-shadow(0 4px 14px rgba(0,0,0,.5)); }}
.sub {{ position: absolute; left: 80px; right: 80px; top: 1400px; text-align: center; opacity: 0; }}
.sub span {{ display: inline-block; font-weight: 700; font-size: 44px; line-height: 1.3; padding: 10px 22px; border-radius: 12px; background: rgba(6,11,28,.62); }}
#card {{ position: absolute; inset: 0; background: radial-gradient(70% 45% at 50% 45%, #0f1a3d, {NAVY} 75%); opacity: 0; overflow: hidden; }}
#card .dr, #card .db {{ position: absolute; width: 900px; height: 90px; }}
#card .dr {{ left: -220px; top: 360px; background: {RED}; transform: rotate(-32deg); opacity: .9; }}
#card .db {{ right: -220px; bottom: 470px; background: {BLUE}; transform: rotate(-32deg); opacity: .95; }}
#logo {{ position: absolute; left: 120px; right: 120px; top: 640px; padding: 34px; border-radius: 26px; background: #fff; box-shadow: 0 30px 80px rgba(0,0,0,.45); opacity: 0; }}
#logo img {{ display: block; width: 100%; }}
#cta1, #cta2 {{ position: absolute; left: 0; right: 0; text-align: center; opacity: 0; font-weight: 800; letter-spacing: .04em; }}
#cta1 {{ top: 1150px; font-size: 54px; }} #cta2 {{ top: 1230px; font-size: 46px; color: #c8d2ff; }}
"""
html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>SST Body understanding 9x16</title>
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
