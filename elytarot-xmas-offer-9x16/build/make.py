"""Writes the Ely Tarot Christmas offer Meta ad (Hindi client VO, 51 s, 1080x1920) to index.html and build/out/offer.audio.json.
Cue and caption times come from a whisper transcript of the client's voiceover (assets/audio/vo_raw.mp3), checked against
silencedetect; the caption text is the spoken line, corrected by hand (whisper's Hindi spelling is rough).
The 3D layer is offer.js; it reads window.__CFG.   python3 build/make.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, TOTAL = 1080, 1920, 51.0

# ---- cue times (voiceover seconds; the VO starts at 0 and is not stretched)
K = dict(q=3.15, love=4.46, shaadi=5.32, career=6.40, atka=7.24, prob=11.19, mushkil=13.57, mehngi=14.8, lekin=19.03, ely=20.44,
         offer=22.64, hamara=24.37, p199=24.9, basic=26.21, sirf=29.8, p21=30.11, jiha=31.47, p21b=32.04, reading=34.66,
         saaf=36.66, sateek=37.44, yaad=39.2, tak0=40.57, christmas=41.63, cta=43.1, link=44.26, book=45.8, jaane=48.24)

# ---- captions: (start, end, text); *word* turns gold. The first line is carried by the hook headline; the CTA card carries the last ones.
CAPS = [
    (3.15, 4.40, "क्या आपके मन में भी"), (4.46, 6.30, "*लव लाइफ़*, *शादी*"), (6.32, 7.20, "या *करियर* को लेकर"),
    (7.24, 8.45, "कोई *सवाल* अटका है"), (8.50, 10.47, "जिसका जवाब आपको नहीं मिल रहा?"),
    (11.19, 12.45, "समस्या ये है कि"), (12.46, 14.35, "सही गाइडेंस मिलना *मुश्किल* है"), (14.80, 16.45, "और ज़्यादातर जगहों पर"),
    (16.47, 18.44, "टैरो रीडिंग बहुत *महंगी* होती है"), (19.03, 20.40, "लेकिन इस *Christmas*"), (20.44, 22.60, "Ely Tarot लाया है आपके लिए"),
    (22.64, 23.89, "एक बेहद *ख़ास ऑफ़र*"), (24.37, 26.20, "हमारा *₹199* वाला"), (26.21, 27.91, "बेसिक टैरो रीडिंग प्लान"),
    (28.32, 29.78, "अब आपको मिल रहा है"), (29.80, 31.22, "सिर्फ़ *₹21* में"), (31.47, 32.00, "जी हाँ,"), (32.04, 34.12, "सिर्फ़ *₹21* में"),
    (34.66, 35.82, "इस रीडिंग में आपको"), (35.84, 37.30, "अपने सवाल का *साफ़*"), (37.34, 38.72, "और *सटीक* जवाब मिलेगा"),
    (39.20, 40.15, "लेकिन याद रखिए,"), (40.57, 42.59, "ये ऑफ़र सिर्फ़ *Christmas तक* ही है"),
]
# ---- headlines: (start, end, top px, [(class, text, size px)])
HEADS = [
    (0.0, K["q"] - 0.25, 262, [("cz", "ELY TAROT", 54), ("hh gold", "CHRISTMAS", 124), ("hh gold", "SPECIAL OFFER", 90)]),
    (K["q"], K["prob"] - 0.2, 262, [("hd gold", "कोई सवाल", 118), ("hd gold", "अटका है?", 118)]),
    (K["prob"], K["mehngi"] - 0.2, 262, [("hd gold", "सही गाइडेंस", 110), ("hd gold", "मिलना मुश्किल", 110)]),
    (K["mehngi"], K["lekin"] - 0.15, 262, [("hd gold", "रीडिंग बहुत", 110), ("hd gold", "महंगी!", 130)]),
    (K["lekin"], K["hamara"] - 0.2, 262, [("hd wht", "इस Christmas", 76), ("hd gold", "ख़ास ऑफ़र", 132)]),
    (K["reading"] - 0.1, K["yaad"] - 0.2, 262, [("hd gold", "साफ़ और सटीक", 104), ("hd gold", "जवाब", 120)]),
    (K["yaad"], K["cta"] - 0.2, 262, [("hd gold", "ऑफ़र सिर्फ़", 110), ("hd gold", "Christmas तक!", 104)]),
]
MUSIC = ("music_box.mp3", 0.0, -15)
SFX = [("fairy", 0.0, -22), ("whoosh", 0.0, -14), ("sleigh", 1.0, -12), ("sparkle", 1.3, -14),
       ("glimmer", K["q"] - 0.1, -16), ("flip", K["love"] - 0.05, -14), ("flip", K["shaadi"] - 0.05, -14), ("flip", K["career"] - 0.05, -14),
       ("whoosh", K["prob"] - 0.1, -22)] + [("flip", K["mehngi"] - 0.3 + i * 0.32, -24) for i in range(6)] + [
       ("whoosh", K["lekin"], -12), ("sleigh", K["lekin"] + 0.3, -16), ("whoosh", K["lekin"] + 0.4, -20),
       ("riserhit", K["offer"] - 0.55, -14), ("chime", K["offer"], -10), ("sparkle", K["offer"] + 0.05, -12), ("bell_long", K["offer"] + 0.1, -18),
       ("flip", K["p199"] - 0.05, -12), ("whoosh", K["sirf"] - 0.05, -18), ("fw_cluster", K["p21"], -10), ("chime", K["p21"] + 0.02, -10),
       ("sleigh", K["p21"] + 0.05, -12), ("sparkle", K["jiha"], -16), ("glimmer", K["p21b"] + 0.4, -16),
       ("whoosh", K["reading"] - 0.1, -16), ("flip", K["saaf"] - 0.35, -8), ("chime", K["saaf"] - 0.25, -12), ("fairy", K["sateek"], -22),
       ("bell_long", K["yaad"], -14), ("flip", K["tak0"], -12), ("sleigh", K["christmas"], -14),
       ("whoosh", K["cta"] - 0.1, -16), ("sparkle", K["link"], -18), ("chime", K["book"] + 0.05, -10), ("sleigh", K["jaane"], -16), ("bell_long", 49.6, -18)]

CSS = """
@font-face { font-family: "Cinzel"; font-weight: 400 900; src: url("assets/fonts/Cinzel.ttf"); }
@font-face { font-family: "Inter"; font-weight: 100 900; src: url("assets/fonts/Inter.ttf"); }
@font-face { font-family: "Playfair"; font-style: italic; font-weight: 400 900; src: url("assets/fonts/PlayfairItalic.ttf"); }
@font-face { font-family: "Baloo"; font-weight: 400 800; src: url("assets/fonts/Baloo2.ttf"); }
@font-face { font-family: "Mukta"; font-weight: 700; src: url("assets/fonts/Mukta-Bold.ttf"); }
@font-face { font-family: "Mukta"; font-weight: 800; src: url("assets/fonts/Mukta-ExtraBold.ttf"); }
/* Ely Tarot: site theme #13072E, logo gold -> rose -> violet (brands/elytarot/brand.md). Latin: Cinzel, Inter. Hindi: Baloo 2 headlines, Mukta captions. */
:root { --night: #13072e; --gold: #f5c35a; --rose: #f06bb4; --violet: #a678f0; --cream: #fff4e6; }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #05030c; }
#root { position: relative; width: 100%; height: 100%; overflow: hidden; font-family: "Inter"; color: var(--cream); background: #05030c; }
.full { position: absolute; inset: 0; }
.abs { position: absolute; }
#gl { position: absolute; inset: 0; width: 1080px; height: 1920px; display: block; }
#topshade { background: linear-gradient(180deg, rgba(8,2,22,.6) 0%, rgba(8,2,22,.18) 22%, rgba(8,2,22,0) 32%, rgba(8,2,22,0) 62%, rgba(8,2,22,.35) 78%, rgba(8,2,22,.65) 100%); }
#grain { opacity: .05; mix-blend-mode: overlay; }
#vignette { background: radial-gradient(115% 75% at 50% 46%, rgba(0,0,0,0) 55%, rgba(4,1,12,.6) 100%); }
.line { display: block; }
.hl { position: absolute; left: 50px; width: 980px; text-align: center; }
.hh { font-family: "Cinzel"; font-weight: 800; line-height: 1.06; letter-spacing: .02em; }
.hd { font-family: "Baloo"; font-weight: 800; line-height: 1.12; }
.wht { color: #fff8ec; text-shadow: 0 4px 22px rgba(6,2,20,.9), 0 0 2px rgba(6,2,20,.9); }
.gold { background: linear-gradient(180deg, #fff6d6 0%, #ffd77a 45%, #f0a83a 100%); -webkit-background-clip: text; background-clip: text; color: transparent;
  filter: drop-shadow(0 3px 2px rgba(10,3,30,.9)) drop-shadow(0 0 12px rgba(8,2,24,.8)) drop-shadow(0 0 22px rgba(245,170,60,.45)); }
.cz { font-family: "Cinzel"; font-weight: 700; letter-spacing: .14em; color: var(--gold); text-shadow: 0 3px 16px rgba(6,2,20,.9); margin-bottom: 6px; }
.cap { position: absolute; left: 60px; width: 960px; top: 1300px; text-align: center; opacity: 0; }
.cap .pill { display: inline-block; padding: 8px 30px 6px; font: 800 52px/1.4 "Mukta", "Inter"; border-radius: 22px; background: rgba(12,4,30,.78);
  border: 1px solid rgba(245,195,90,.28); color: #fff; box-shadow: 0 10px 30px rgba(0,0,0,.3); }
.cap .g { color: #ffd36e; }
/* price reveal */
#pshade { background: radial-gradient(70% 42% at 50% 46%, rgba(8,2,22,.72) 0%, rgba(8,2,22,.35) 60%, rgba(8,2,22,0) 100%); opacity: 0; }
#plab { top: 268px; }
#plab .pl1 { font: 800 96px/1.05 "Cinzel"; letter-spacing: .03em; }
#plab .pl2 { font: 700 50px/1.2 "Inter"; letter-spacing: .2em; color: #fff8ec; margin-top: 10px; text-shadow: 0 3px 16px rgba(6,2,20,.9); }
#p199 { position: absolute; left: 0; width: 1080px; top: 520px; text-align: center; font: 800 210px/1 "Baloo"; color: #fff; text-shadow: 0 6px 30px rgba(6,2,20,.9); opacity: 0; }
#p199 .strike { position: absolute; left: 290px; top: 92px; width: 500px; height: 18px; border-radius: 9px; background: #ff3d5a; box-shadow: 0 0 20px rgba(255,61,90,.8);
  transform-origin: left center; transform: rotate(-9deg) scaleX(0); }
#psirf { position: absolute; left: 0; width: 1080px; top: 790px; text-align: center; font: 800 86px/1 "Baloo"; color: #fff8ec; text-shadow: 0 4px 22px rgba(6,2,20,.9); opacity: 0; }
#p21 { position: absolute; left: 0; width: 1080px; top: 860px; text-align: center; font: 800 400px/1 "Baloo"; opacity: 0; }
#p21 span { background: linear-gradient(180deg, #fff6d6 0%, #ffd77a 42%, #f0a83a 100%); -webkit-background-clip: text; background-clip: text; color: transparent;
  filter: drop-shadow(0 6px 3px rgba(10,3,30,.9)) drop-shadow(0 0 40px rgba(245,170,60,.75)); }
#jiha { position: absolute; left: 770px; top: 500px; width: 260px; height: 260px; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex-direction: column;
  background: radial-gradient(circle, #ff5a7a 0%, #d81b4a 70%); box-shadow: 0 0 0 6px rgba(255,240,200,.85), 0 18px 50px rgba(216,27,74,.55); color: #fff; opacity: 0; transform: rotate(14deg); }
#jiha b { font: 800 76px/1 "Baloo"; } #jiha i { font: 800 30px/1.1 "Inter"; font-style: normal; letter-spacing: .1em; margin-top: 4px; }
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
    T = K
    out = [f'      <div id="world" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-layout-ignore>\n        <canvas id="gl" width="{W}" height="{H}"></canvas>\n      </div>',
           f'      <div id="topshade" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-layout-ignore></div>',
           f'      <div id="heads" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="3">']
    for i, (a, b, top, lines) in enumerate(HEADS):
        out.append(f'        <div id="h{i+1}" class="hl" data-t="{a:.2f},{b:.2f}" style="top:{top}px">')
        out += [f'          <span class="line {c}" style="font-size:{s}px">{t}</span>' for c, t, s in lines]
        out.append("        </div>")
    out.append("      </div>")
    a, b = T["hamara"] - 0.1, T["reading"] - 0.2
    out += [f'      <div id="s_price" class="clip full" data-start="{a:.2f}" data-duration="{b - a:.2f}" data-track-index="4">',
            '        <div id="pshade" class="full"></div>',
            '        <div id="plab" class="hl"><span class="line pl1 gold">BASIC TAROT</span><span class="line pl2">READING PLAN</span></div>',
            '        <div id="p199">₹199<div class="strike"></div></div>',
            '        <div id="psirf">सिर्फ़</div>',
            '        <div id="p21"><span>₹21</span></div>',
            '        <div id="jiha"><b>जी हाँ!</b><i>ONLY ₹21</i></div>',
            "      </div>"]
    e = T["cta"]
    out += [f'      <div id="s_end" class="clip full" data-start="{e:.2f}" data-duration="{TOTAL - e:.2f}" data-track-index="5">',
            '        <div id="logoWrap" class="abs disc"><img id="logo" src="assets/img/logo.png" alt="Ely Tarot logo" /></div>',
            '        <div id="eTop" class="hl"><span class="line old"><s>₹199</s> वाली रीडिंग</span><span class="line now gold">सिर्फ़ ₹21 में</span></div>',
            '        <div id="btn">अभी बुक करें <small>₹21</small></div>',
            '        <div id="link">नीचे दिए गए लिंक पर क्लिक करें<svg viewBox="0 0 40 40"><path d="M20 6v26M8 21l12 12 12-12" stroke="#f5c35a" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>',
            '        <div id="url">ELYTAROT.COM</div>',
            '        <div id="tc">Christmas offer · for reflection and entertainment</div>',
            "      </div>"]
    out.append(f'      <div id="caps" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="6">')
    out += [f'        <div class="cap" data-t="{a:.2f},{b:.2f}"><span class="pill">{cap_html(t)}</span></div>' for a, b, t in CAPS]
    out.append("      </div>")
    out.append(f'      <svg id="grain" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="7" viewBox="0 0 {W} {H}" data-layout-ignore>\n'
               f'        <filter id="nz"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="17" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>\n'
               f'        <rect width="{W}" height="{H}" filter="url(#nz)"/>\n      </svg>')
    out.append(f'      <div id="vignette" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="8" data-layout-ignore></div>')
    out.append(f'      <audio id="mix" src="assets/audio/mix_offer.wav" data-start="0" data-duration="{TOTAL}" data-track-index="9" data-volume="1"></audio>')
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
      document.querySelectorAll(".hl[data-t]").forEach((h) => {{
        const [a, b] = h.dataset.t.split(",").map(Number);
        const kids = h.querySelectorAll(".line");
        tl.fromTo(kids[0], {{ opacity: 0, scale: a < 0.05 ? 1.0 : 0.8, filter: a < 0.05 ? "blur(0px)" : "blur(8px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "back.out(1.6)" }}, a);
        Array.from(kids).slice(1).forEach((k, j) => tl.fromTo(k, {{ opacity: 0, y: 18, scale: 0.9 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.34, ease: "back.out(1.6)" }}, a + 0.16 + j * 0.14));
        tl.to(h, {{ opacity: 0, y: -16, duration: 0.2, ease: "power2.in" }}, b);
      }});
      // price reveal: 199 -> struck -> 21
      tl.fromTo("#pshade", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {T['hamara'] - 0.05:.2f});
      tl.fromTo("#plab .line", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.35, stagger: 0.12, ease: E }}, {T['hamara']:.2f});
      tl.fromTo("#p199", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)" }}, {T['p199'] - 0.1:.2f});
      tl.to("#p199 .strike", {{ scaleX: 1, duration: 0.28, ease: "power2.out" }}, {T['sirf']:.2f});
      tl.to("#p199", {{ opacity: 0.55, scale: 0.78, y: -40, duration: 0.4, ease: E }}, {T['sirf'] + 0.1:.2f});
      tl.fromTo("#psirf", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.25, ease: E }}, {T['sirf'] - 0.05:.2f});
      tl.fromTo("#p21", {{ opacity: 0, scale: 2.4 }}, {{ opacity: 1, scale: 1, duration: 0.42, ease: "back.out(1.4)" }}, {T['p21'] - 0.05:.2f});
      tl.fromTo("#p21", {{ x: 0 }}, {{ x: 10, duration: 0.05, repeat: 5, yoyo: true, ease: "none", immediateRender: false }}, {T['p21'] + 0.37:.2f});
      tl.fromTo("#jiha", {{ opacity: 0, scale: 0.2, rotation: -40 }}, {{ opacity: 1, scale: 1, rotation: 14, duration: 0.45, ease: "back.out(2.2)" }}, {T['jiha'] - 0.05:.2f});
      tl.fromTo("#p21", {{ scale: 1 }}, {{ scale: 1.1, duration: 0.22, repeat: 1, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {T['p21b'] + 0.6:.2f});
      tl.fromTo("#jiha", {{ scale: 1 }}, {{ scale: 1.08, duration: 0.3, repeat: 3, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {T['jiha'] + 0.6:.2f});
      tl.to(["#plab", "#p199", "#psirf", "#p21", "#jiha", "#pshade"], {{ opacity: 0, duration: 0.25, ease: "power1.in" }}, {T['reading'] - 0.5:.2f});
      // end card
      tl.fromTo("#logoWrap", {{ opacity: 0, scale: 0.4, rotation: -30 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.55, ease: "back.out(1.7)" }}, {e + 0.05:.2f});
      tl.fromTo("#eTop", {{ opacity: 0, scale: 0.85, filter: "blur(8px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "back.out(1.6)" }}, {e + 0.25:.2f});
      tl.fromTo("#link", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: E }}, {T['link'] - 0.2:.2f});
      tl.fromTo("#link svg", {{ y: 0 }}, {{ y: 10, duration: 0.4, ease: "sine.inOut", repeat: 15, yoyo: true }}, {T['link'] + 0.2:.2f});
      tl.fromTo("#btn", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }}, {T['book'] - 0.1:.2f});
      tl.fromTo("#btn", {{ scale: 1 }}, {{ scale: 1.06, duration: 0.45, ease: "sine.inOut", repeat: 9, yoyo: true, immediateRender: false }}, {T['book'] + 0.5:.2f});
      tl.fromTo("#url", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {T['book'] + 0.3:.2f});
      tl.fromTo("#tc", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {T['jaane']:.2f});
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);
"""
    cfg = dict(W=W, H=H, ep="offer", T={k: round(v, 3) for k, v in T.items()})
    html = f"""<!doctype html>
<html lang="hi" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>Ely Tarot Christmas offer: Rs 199 reading for Rs 21 (Meta ad, Hindi)</title>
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
    json.dump(dict(music=MUSIC, sfx=SFX, total=TOTAL), open(os.path.join(ROOT, "build/out/offer.audio.json"), "w"), indent=1)
    print("wrote index.html", TOTAL, "s")


if __name__ == "__main__":
    build()
