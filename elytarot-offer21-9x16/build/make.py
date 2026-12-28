"""Writes the Ely Tarot ₹21 offer short ad (13.4 s, 1080x1920) to index.html and build/out/short.audio.json.
The voiceover is cut from the client's Hindi Christmas-offer VO (assets/audio/vo_raw.mp3), keeping only lines that are still true
after Christmas: "hamara ₹199 wala basic tarot reading plan ab aapko mil raha hai sirf ₹21 mein" and "to abhi neeche diye gaye link
par click karein, apni ₹21 ki reading book karein". Card and ₹199 are on screen from frame 0 (client ask: both in the first 2 s).
The 3D layer is offer.js (episode "short"); it reads window.__CFG.   python3 build/make.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, TOTAL = 1080, 1920, 13.4

# VO edit: (source start, source end, place at) in seconds of vo_raw.mp3; cuts sit in the VO's own pauses (silencedetect)
VO = [(24.30, 31.40, 0.12), (43.00, 47.95, 7.42)]
# cue times on the new timeline (source word time - 24.18 for the first piece, - 35.58 for the second)
K = dict(hamara=0.19, p199=0.72, basic=2.33, ab=4.15, sirf=5.62, p21=5.93, cta=7.42, to=7.52, link=8.68, apni=10.22, book=11.57)

CAPS = [(0.19, 2.02, "हमारा *₹199* वाला"), (2.03, 3.73, "बेसिक टैरो रीडिंग प्लान"), (4.15, 5.60, "अब आपको मिल रहा है"), (5.62, 7.04, "सिर्फ़ *₹21* में")]
MUSIC = ("music_spiritual.mp3", 14.0, -15)
SFX = [("whoosh", 0.0, -16), ("glimmer", 0.0, -18), ("sparkle", K["p199"] - 0.05, -16), ("flip", K["p199"] - 0.03, -16),
       ("riserhit", K["p21"] - 0.55, -14), ("whoosh", K["sirf"] - 0.1, -18), ("flip", K["sirf"], -12),
       ("fw_cluster", K["p21"], -10), ("chime", K["p21"] + 0.02, -10), ("sparkle", K["p21"] + 0.05, -12),
       ("whoosh", K["cta"] - 0.1, -16), ("sparkle", K["link"], -18), ("chime", K["apni"] + 0.05, -10), ("glimmer", 12.2, -18)]

CSS = """
@font-face { font-family: "Cinzel"; font-weight: 400 900; src: url("assets/fonts/Cinzel.ttf"); }
@font-face { font-family: "Inter"; font-weight: 100 900; src: url("assets/fonts/Inter.ttf"); }
@font-face { font-family: "Playfair"; font-style: italic; font-weight: 400 900; src: url("assets/fonts/PlayfairItalic.ttf"); }
@font-face { font-family: "Baloo"; font-weight: 400 800; src: url("assets/fonts/Baloo2.ttf"); }
@font-face { font-family: "Mukta"; font-weight: 700; src: url("assets/fonts/Mukta-Bold.ttf"); }
@font-face { font-family: "Mukta"; font-weight: 800; src: url("assets/fonts/Mukta-ExtraBold.ttf"); }
/* Ely Tarot: site theme #13072E, logo gold -> rose -> violet (brands/elytarot/brand.md). Latin: Cinzel, Inter. Hindi: Baloo 2 headlines, Mukta captions. */
:root { --night: #13072e; --gold: #f5c35a; --cream: #fff4e6; }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #05030c; }
#root { position: relative; width: 100%; height: 100%; overflow: hidden; font-family: "Inter"; color: var(--cream); background: #05030c; }
.full { position: absolute; inset: 0; }
.abs { position: absolute; }
#gl { position: absolute; inset: 0; width: 1080px; height: 1920px; display: block; }
#topshade { background: linear-gradient(180deg, rgba(8,2,22,.6) 0%, rgba(8,2,22,.18) 22%, rgba(8,2,22,0) 32%, rgba(8,2,22,0) 55%, rgba(8,2,22,.4) 72%, rgba(8,2,22,.7) 100%); }
#grain { opacity: .05; mix-blend-mode: overlay; }
#vignette { background: radial-gradient(115% 75% at 50% 46%, rgba(0,0,0,0) 55%, rgba(4,1,12,.6) 100%); }
.line { display: block; }
.hl { position: absolute; left: 50px; width: 980px; text-align: center; }
.gold { background: linear-gradient(180deg, #fff6d6 0%, #ffd77a 45%, #f0a83a 100%); -webkit-background-clip: text; background-clip: text; color: transparent;
  filter: drop-shadow(0 3px 2px rgba(10,3,30,.9)) drop-shadow(0 0 12px rgba(8,2,24,.8)) drop-shadow(0 0 22px rgba(245,170,60,.45)); }
.cz { font-family: "Cinzel"; font-weight: 700; letter-spacing: .14em; color: var(--gold); text-shadow: 0 3px 16px rgba(6,2,20,.9); margin-bottom: 6px; }
.cap { position: absolute; left: 60px; width: 960px; top: 1392px; text-align: center; opacity: 0; }
.cap .pill { display: inline-block; padding: 8px 30px 6px; font: 800 52px/1.4 "Mukta", "Inter"; border-radius: 22px; background: rgba(12,4,30,.78);
  border: 1px solid rgba(245,195,90,.28); color: #fff; box-shadow: 0 10px 30px rgba(0,0,0,.3); }
.cap .g { color: #ffd36e; }
/* opening: label + ₹199 under the card, from frame 0 */
#lab { top: 262px; }
#lab .l1 { font-size: 44px; } #lab .l2 { font: 800 92px/1.06 "Cinzel"; letter-spacing: .03em; }
#lab .l3 { font: 700 44px/1.2 "Inter"; letter-spacing: .2em; color: #fff8ec; margin-top: 8px; text-shadow: 0 3px 16px rgba(6,2,20,.9); }
#p199 { position: absolute; left: 0; width: 1080px; top: 985px; text-align: center; font: 800 210px/1 "Baloo"; color: #fff; text-shadow: 0 6px 30px rgba(6,2,20,.9); }
#p199 .strike { position: absolute; left: 290px; top: 92px; width: 500px; height: 18px; border-radius: 9px; background: #ff3d5a; box-shadow: 0 0 20px rgba(255,61,90,.8);
  transform-origin: left center; transform: rotate(-9deg) scaleX(0); }
#p21 { position: absolute; left: 0; width: 1080px; top: 975px; text-align: center; white-space: nowrap; opacity: 0; }
#p21 .s { font: 800 100px/1 "Baloo"; color: #fff8ec; text-shadow: 0 4px 22px rgba(6,2,20,.9); margin-right: 18px; }
#p21 .n { font: 800 300px/1 "Baloo"; background: linear-gradient(180deg, #fff6d6 0%, #ffd77a 42%, #f0a83a 100%); -webkit-background-clip: text; background-clip: text; color: transparent;
  filter: drop-shadow(0 6px 3px rgba(10,3,30,.9)) drop-shadow(0 0 40px rgba(245,170,60,.75)); }
/* end card */
.disc { display: flex; align-items: center; justify-content: center; border-radius: 50%;
  background: radial-gradient(circle, #fffaf0 0%, #fff1dc 62%, #f6dcae 100%); box-shadow: 0 0 0 4px rgba(245,195,90,.75), 0 0 60px rgba(245,195,90,.6); }
#logoWrap { left: 470px; top: 262px; width: 140px; height: 140px; opacity: 0; } #logo { width: 120px; height: 120px; }
#eTop { top: 418px; opacity: 0; } #eTop .old { font: 800 64px/1.2 "Baloo"; color: #fff8ec; text-shadow: 0 4px 22px rgba(6,2,20,.9); }
#eTop .old s { text-decoration-color: #ff3d5a; text-decoration-thickness: 8px; }
#eTop .now { font: 800 124px/1.05 "Baloo"; }
#btn { position: absolute; left: 170px; top: 1248px; width: 740px; height: 120px; display: flex; align-items: center; justify-content: center; gap: 18px; border-radius: 999px;
  background: linear-gradient(135deg, #ffe39a 0%, #f5c35a 40%, #e08a2a 100%); color: var(--night); font: 800 66px/1 "Baloo";
  box-shadow: 0 0 0 4px rgba(255,240,200,.25), 0 24px 60px rgba(245,170,60,.45), inset 0 3px 0 rgba(255,255,255,.6); opacity: 0; }
#btn small { font: 800 40px/1 "Inter"; padding: 10px 18px 8px; border-radius: 999px; background: var(--night); color: #ffd77a; }
#link { position: absolute; left: 60px; width: 960px; top: 1392px; text-align: center; font: 800 42px/1.2 "Mukta"; color: #fff; opacity: 0; text-shadow: 0 3px 14px rgba(6,2,20,.9); }
#link svg { width: .9em; height: .9em; vertical-align: -.12em; margin-left: .2em; }
#url { position: absolute; left: 60px; width: 960px; top: 1458px; text-align: center; font: 700 30px/1 "Inter"; letter-spacing: .12em; color: var(--gold); opacity: 0; }
#tc { position: absolute; left: 60px; width: 960px; top: 1500px; text-align: center; font: 600 20px/1 "Inter"; color: rgba(255,248,236,.55); opacity: 0; }
"""


def cap_html(txt):
    return re.sub(r"\*(.+?)\*", r'<span class="g">\1</span>', txt)


def build():
    T, e = K, K["cta"]
    out = [f'      <div id="world" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-layout-ignore>\n        <canvas id="gl" width="{W}" height="{H}"></canvas>\n      </div>',
           f'      <div id="topshade" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-layout-ignore></div>',
           f'      <div id="s_open" class="clip full" data-start="0" data-duration="{e:.2f}" data-track-index="3">',
           '        <div id="lab" class="hl"><span class="line cz l1">ELY TAROT</span><span class="line gold l2">BASIC TAROT</span><span class="line l3">READING PLAN</span></div>',
           '        <div id="p199">₹199<div class="strike"></div></div>',
           '        <div id="p21"><span class="s">सिर्फ़</span><span class="n">₹21</span></div>',
           "      </div>",
           f'      <div id="s_end" class="clip full" data-start="{e:.2f}" data-duration="{TOTAL - e:.2f}" data-track-index="4">',
           '        <div id="logoWrap" class="abs disc"><img id="logo" src="assets/img/logo.png" alt="Ely Tarot logo" /></div>',
           '        <div id="eTop" class="hl"><span class="line old"><s>₹199</s> वाली रीडिंग</span><span class="line now gold">सिर्फ़ ₹21 में</span></div>',
           '        <div id="btn">अभी बुक करें <small>₹21</small></div>',
           '        <div id="link">नीचे दिए गए लिंक पर क्लिक करें<svg viewBox="0 0 40 40"><path d="M20 6v26M8 21l12 12 12-12" stroke="#f5c35a" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>',
           '        <div id="url">ELYTAROT.COM</div>',
           '        <div id="tc">Limited-time offer · for reflection and entertainment</div>',
           "      </div>",
           f'      <div id="caps" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="5">']
    out += [f'        <div class="cap" data-t="{a:.2f},{b:.2f}"><span class="pill">{cap_html(t)}</span></div>' for a, b, t in CAPS]
    out.append("      </div>")
    out.append(f'      <svg id="grain" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="6" viewBox="0 0 {W} {H}" data-layout-ignore>\n'
               f'        <filter id="nz"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="17" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>\n'
               f'        <rect width="{W}" height="{H}" filter="url(#nz)"/>\n      </svg>')
    out.append(f'      <div id="vignette" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="7" data-layout-ignore></div>')
    out.append(f'      <audio id="mix" src="assets/audio/mix_short.wav" data-start="0" data-duration="{TOTAL}" data-track-index="8" data-volume="1"></audio>')
    js = f"""
      const tl = gsap.timeline({{ paused: true }});
      const E = "power3.out";
      const capEls = Array.from(document.querySelectorAll(".cap"));
      capEls.forEach((c, i) => {{
        const [a, b] = c.dataset.t.split(",").map(Number);
        const next = capEls[i + 1] ? Number(capEls[i + 1].dataset.t.split(",")[0]) : 999;
        tl.fromTo(c, {{ opacity: 0, y: 16, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.16, ease: E }}, Math.max(0, a - 0.05));
        tl.to(c, {{ opacity: 0, duration: 0.12, ease: "power1.in" }}, Math.min(b + 0.3, next - 0.14));
      }});
      // opening: label and ₹199 are already on screen at frame 0 and only settle
      tl.fromTo("#lab", {{ scale: 1.04 }}, {{ scale: 1, duration: 0.6, ease: E }}, 0);
      tl.fromTo("#p199", {{ scale: 1.08 }}, {{ scale: 1, duration: 0.6, ease: E }}, 0);
      tl.fromTo("#p199", {{ scale: 1 }}, {{ scale: 1.12, duration: 0.18, repeat: 1, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {T['p199']:.2f});
      tl.to("#p199 .strike", {{ scaleX: 1, duration: 0.26, ease: "power2.out" }}, {T['sirf']:.2f});
      tl.to("#p199", {{ opacity: 0, y: -50, scale: 0.8, duration: 0.3, ease: "power2.in" }}, {T['sirf'] + 0.18:.2f});
      tl.fromTo("#p21", {{ opacity: 0, scale: 2.4 }}, {{ opacity: 1, scale: 1, duration: 0.42, ease: "back.out(1.4)" }}, {T['p21'] - 0.05:.2f});
      tl.fromTo("#p21", {{ x: 0 }}, {{ x: 10, duration: 0.05, repeat: 5, yoyo: true, ease: "none", immediateRender: false }}, {T['p21'] + 0.37:.2f});
      tl.fromTo("#p21", {{ scale: 1 }}, {{ scale: 1.08, duration: 0.22, repeat: 1, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {T['p21'] + 0.75:.2f});
      tl.to(["#lab", "#p21"], {{ opacity: 0, y: -16, duration: 0.22, ease: "power1.in" }}, {e - 0.28:.2f});
      // end card
      tl.fromTo("#logoWrap", {{ opacity: 0, scale: 0.4, rotation: -30 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.55, ease: "back.out(1.7)" }}, {e + 0.05:.2f});
      tl.fromTo("#eTop", {{ opacity: 0, scale: 0.85, filter: "blur(8px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "back.out(1.6)" }}, {e + 0.2:.2f});
      tl.fromTo("#link", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: E }}, {T['link'] - 0.3:.2f});
      tl.fromTo("#link svg", {{ y: 0 }}, {{ y: 10, duration: 0.4, ease: "sine.inOut", repeat: 11, yoyo: true }}, {T['link'] + 0.1:.2f});
      tl.fromTo("#btn", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }}, {T['apni'] - 0.1:.2f});
      tl.fromTo("#btn", {{ scale: 1 }}, {{ scale: 1.06, duration: 0.45, ease: "sine.inOut", repeat: 5, yoyo: true, immediateRender: false }}, {T['apni'] + 0.5:.2f});
      tl.fromTo("#url", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {T['apni'] + 0.3:.2f});
      tl.fromTo("#tc", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {T['book']:.2f});
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);
"""
    cfg = dict(W=W, H=H, ep="short", T={k: round(v, 3) for k, v in T.items()})
    html = f"""<!doctype html>
<html lang="hi" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>Ely Tarot: Rs 199 reading for Rs 21 (13 s Meta ad, Hindi)</title>
    <!-- generated by build/make.py; edit the spec there, not this file -->
    <script src="assets/vendor/gsap.min.js"></script>
    <script type="importmap">
      {{ "imports": {{ "three": "./assets/vendor/three/build/three.module.js", "three/addons/": "./assets/vendor/three/examples/jsm/" }} }}
    </script>
    <style>{CSS}    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{chr(10).join(out)}
    </div>
    <script>window.__CFG = {json.dumps(cfg, separators=(",", ":"))};</script>
    <script type="module" src="offer.js"></script>
    <script>{js}    </script>
  </body>
</html>
"""
    os.makedirs(os.path.join(ROOT, "build/out"), exist_ok=True)
    open(os.path.join(ROOT, "index.html"), "w").write(html)
    json.dump(dict(vo=VO, music=MUSIC, sfx=SFX, total=TOTAL, out="mix_short.wav"), open(os.path.join(ROOT, "build/out/short.audio.json"), "w"), indent=1)
    print("wrote index.html", TOTAL, "s")


if __name__ == "__main__":
    build()
