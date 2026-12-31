"""Writes the Ely Tarot ₹21 offer Meta ad (39 s, 1080x1920, Hindi; client VO AUD-20261228-WA0164 reading plan/script_30s_hi.md of
elytarot-offer21-9x16) to index.html and build/out/ad38.audio.json. The 3D layer is ad38.js (glossy studio: pedestal, extruded gold
prices, ₹ coins, a phone with a live screen, hourglass, diyas, marigold petals); it reads window.__CFG and window.__GLYPHS.
Cue times K come from the VO's word timings (whisper) checked against its pauses (silencedetect).   python3 build/make.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, TOTAL = 1080, 1920, 39.0

K = dict(p199a=0.36, ab=2.78, sirf1=3.0, p21a=3.42, love=4.88, shaadi=5.62, career=6.42, koi=7.47, lekin=10.42, aur=12.84, mehngi=15.4,
         isliye=16.56, ely=17.45, basic=19.0, keemat=20.84, p199b=21.47, lekin2=23.06, sirf2=24.14, p21b=24.68, sawal=26.05, paaiye=27.6,
         saaf=27.98, sateek=28.6, ghar=29.9, offer=31.05, cta=33.19, abhi=35.45, apni=35.94, p21c=36.25, book=37.5)

CAPS = [(0.02, 2.34, "*₹199* की टैरो रीडिंग..."), (2.77, 4.37, "अब सिर्फ़ *₹21* में!"), (4.86, 6.99, "लव लाइफ़, शादी या करियर..."),
        (7.46, 8.62, "कोई ऐसा सवाल है"), (8.62, 9.98, "जो दिमाग़ से जा ही नहीं रहा?"), (10.41, 12.46, "लेकिन सही गाइडेंस मिलना मुश्किल है"),
        (12.83, 14.18, "और ज़्यादातर जगह"), (14.21, 16.07, "टैरो रीडिंग ~बहुत महंगी~ होती है"), (16.55, 17.1, "इसलिए"),
        (17.43, 18.62, "*Ely Tarot* लाया है"), (18.62, 20.44, "अपना बेसिक टैरो रीडिंग प्लान"), (20.83, 22.66, "कीमत ₹199..."),
        (23.05, 25.53, "लेकिन आपके लिए सिर्फ़ *₹21* में!"), (26.04, 27.2, "अपना सवाल पूछिए"), (27.47, 29.57, "और पाइए साफ़ और सटीक जवाब"),
        (29.89, 30.6, "घर बैठे"), (31.04, 32.76, "यह ऑफ़र सीमित समय के लिए है"), (33.18, 34.93, "नीचे दिए गए लिंक पर क्लिक करें"),
        (35.16, 36.1, "और अभी अपनी"), (36.1, 38.6, "*₹21* की रीडिंग बुक करें")]
MUSIC = ("music_upbeat.mp3", 8.0, -13)
SFX = [("whoosh", 0.0, -16), ("glimmer", 0.0, -18), ("flip", K["ab"], -14), ("shatter", K["sirf1"], -13), ("riserhit", K["p21a"] - 0.55, -15),
       ("kaching", K["p21a"], -8), ("coins", K["p21a"] + 0.08, -12), ("sparkle", K["p21a"] + 0.05, -14),
       ("pop2", K["love"] - 0.04, -10), ("pop2", K["shaadi"] - 0.04, -10), ("pop2", K["career"] - 0.04, -10),
       ("whoosh", K["lekin"] - 0.05, -17), ("coins", 13.1, -15), ("coins", 13.8, -15), ("coins", 14.5, -14), ("coins", 15.2, -14),
       ("whoosh", K["isliye"] - 0.1, -12), ("chime", K["ely"] + 0.1, -10), ("sparkle", K["ely"] + 0.15, -14), ("flip", K["basic"] + 0.15, -14),
       ("flip", K["p199b"] - 0.02, -11), ("flip", K["lekin2"] + 0.1, -16), ("shatter", K["sirf2"], -12), ("riserhit", K["p21b"] - 0.55, -14),
       ("kaching", K["p21b"], -7), ("coins", K["p21b"] + 0.08, -10), ("fw_cluster", K["p21b"] + 0.05, -15), ("sparkle", K["p21b"] + 0.1, -12),
       ("whoosh", K["sawal"] - 0.1, -15), ("tap", 26.35, -16), ("tap", 26.62, -17), ("tap", 26.9, -16), ("tap", 27.15, -17),
       ("tap2", K["paaiye"] - 0.1, -10), ("flip", K["paaiye"] + 0.05, -13), ("sparkle", K["saaf"], -15), ("fairy", K["ghar"], -18),
       ("whoosh", K["offer"] - 0.1, -15), ("flip", K["offer"] + 0.3, -15), ("whoosh", K["cta"] - 0.1, -14), ("glimmer", K["cta"], -18),
       ("kaching2", K["p21c"], -16), ("tap2", K["book"] - 0.05, -8), ("chime", K["book"], -10), ("sparkle", K["book"] + 0.05, -13)]

CSS = """
@font-face { font-family: "Cinzel"; font-weight: 400 900; src: url("assets/fonts/Cinzel.ttf"); }
@font-face { font-family: "Inter"; font-weight: 100 900; src: url("assets/fonts/Inter.ttf"); }
@font-face { font-family: "Playfair"; font-style: italic; font-weight: 400 900; src: url("assets/fonts/PlayfairItalic.ttf"); }
@font-face { font-family: "Baloo"; font-weight: 400 800; src: url("assets/fonts/Baloo2.ttf"); }
@font-face { font-family: "Mukta"; font-weight: 700; src: url("assets/fonts/Mukta-Bold.ttf"); }
@font-face { font-family: "Mukta"; font-weight: 800; src: url("assets/fonts/Mukta-ExtraBold.ttf"); }
/* Ely Tarot: site theme #13072E, logo gold -> rose -> violet (brands/elytarot/brand.md). Latin: Cinzel, Inter. Hindi: Baloo 2 headlines, Mukta captions. */
:root { --night: #13072e; --gold: #f5c35a; --cream: #fff4e6; --red: #ff3d5a; }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #05030c; }
#root { position: relative; width: 100%; height: 100%; overflow: hidden; font-family: "Inter"; color: var(--cream); background: #05030c; }
.full { position: absolute; inset: 0; }
.abs { position: absolute; }
#gl { position: absolute; inset: 0; width: 1080px; height: 1920px; display: block; }
#shade { background: linear-gradient(180deg, rgba(8,2,22,.62) 0%, rgba(8,2,22,.2) 20%, rgba(8,2,22,0) 30%, rgba(8,2,22,0) 62%, rgba(8,2,22,.45) 76%, rgba(8,2,22,.72) 100%); }
#grain { opacity: .045; mix-blend-mode: overlay; }
#vignette { background: radial-gradient(115% 75% at 50% 46%, rgba(0,0,0,0) 58%, rgba(4,1,12,.55) 100%); }
#flash { background: radial-gradient(60% 40% at 50% 52%, rgba(255,236,190,.95), rgba(255,200,120,0) 70%); opacity: 0; mix-blend-mode: screen; }
.line { display: block; }
.hl { position: absolute; left: 50px; width: 980px; text-align: center; opacity: 0; }
.gold { background: linear-gradient(180deg, #fff6d6 0%, #ffd77a 45%, #f0a83a 100%); -webkit-background-clip: text; background-clip: text; color: transparent;
  filter: drop-shadow(0 3px 2px rgba(10,3,30,.9)) drop-shadow(0 0 12px rgba(8,2,24,.8)) drop-shadow(0 0 22px rgba(245,170,60,.45)); }
.wh { color: #fff8ec; text-shadow: 0 4px 22px rgba(6,2,20,.95); }
.cz { font-family: "Cinzel"; font-weight: 700; letter-spacing: .14em; color: var(--gold); text-shadow: 0 3px 16px rgba(6,2,20,.9); }
.big { font: 800 96px/1.08 "Baloo"; } .mid { font: 800 64px/1.15 "Baloo"; } .sm { font-size: 42px; }
.cap { position: absolute; left: 60px; width: 960px; top: 1400px; text-align: center; opacity: 0; }
.cap .pill { display: inline-block; padding: 8px 30px 6px; font: 800 54px/1.38 "Mukta", "Inter"; border-radius: 22px; background: rgba(12,4,30,.8);
  border: 1px solid rgba(245,195,90,.3); color: #fff; box-shadow: 0 10px 30px rgba(0,0,0,.3); }
.cap .g { color: #ffd36e; } .cap .r { color: #ff6b81; }
/* badges */
.badge { position: absolute; display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: 50%; opacity: 0;
  background: radial-gradient(circle at 35% 30%, #ff7a8e 0%, #ff3d5a 55%, #c4123a 100%); color: #fff; text-align: center;
  box-shadow: 0 0 0 6px rgba(255,255,255,.9), 0 0 0 9px rgba(255,61,90,.6), 0 18px 50px rgba(255,61,90,.5); }
.badge b { font: 900 74px/0.95 "Inter"; letter-spacing: -.02em; } .badge i { font: 800 40px/1 "Inter"; font-style: normal; letter-spacing: .12em; }
#off1 { left: 760px; top: 560px; width: 230px; height: 230px; } #off2 { left: 770px; top: 560px; width: 230px; height: 230px; }
.stamp { position: absolute; left: 140px; width: 800px; top: 330px; text-align: center; opacity: 0; }
.stamp span { display: inline-block; padding: 10px 40px 2px; font: 800 104px/1.15 "Baloo"; color: #ff4d66; border: 10px solid #ff4d66; border-radius: 26px;
  transform: rotate(-8deg); text-shadow: 0 0 30px rgba(255,61,90,.5); background: rgba(20,4,20,.55); box-shadow: 0 0 40px rgba(255,61,90,.35); }
.chip { display: inline-flex; align-items: center; gap: 16px; padding: 12px 34px 10px; border-radius: 999px; background: rgba(255,61,90,.92); color: #fff;
  font: 800 52px/1.2 "Baloo"; box-shadow: 0 12px 40px rgba(255,61,90,.45); }
.chip svg { width: 46px; height: 46px; }
.disc { display: flex; align-items: center; justify-content: center; border-radius: 50%;
  background: radial-gradient(circle, #fffaf0 0%, #fff1dc 62%, #f6dcae 100%); box-shadow: 0 0 0 4px rgba(245,195,90,.75), 0 0 60px rgba(245,195,90,.6); }
#h_open { top: 270px; } #h_ely { top: 270px; } #h_plan { top: 270px; } #h_ans { top: 270px; } #h_time { top: 300px; }
#h_end { top: 255px; }
#h_end .row { display: flex; align-items: center; justify-content: center; gap: 22px; margin-bottom: 10px; }
#h_end .disc { width: 96px; height: 96px; } #h_end .disc img { width: 82px; height: 82px; }
#h_end .cz { font-size: 52px; }
#url { position: absolute; left: 60px; width: 960px; top: 1506px; text-align: center; font: 800 34px/1 "Inter"; letter-spacing: .1em; color: var(--gold); opacity: 0;
  text-shadow: 0 3px 14px rgba(6,2,20,.9); }
#url svg { width: 34px; height: 34px; vertical-align: -6px; margin-left: 10px; }
#tc { position: absolute; left: 60px; width: 960px; top: 1556px; text-align: center; font: 600 21px/1 "Inter"; color: rgba(255,248,236,.55); opacity: 0; }
"""


def cap_html(txt):
    txt = re.sub(r"\*(.+?)\*", r'<span class="g">\1</span>', txt)
    return re.sub(r"~(.+?)~", r'<span class="r">\1</span>', txt)


CLOCK = '<svg viewBox="0 0 48 48"><circle cx="24" cy="26" r="18" fill="none" stroke="#fff" stroke-width="5"/><path d="M24 15v12l7 5" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M18 4h12" stroke="#fff" stroke-width="5" stroke-linecap="round"/></svg>'
ARROW = '<svg viewBox="0 0 40 40"><path d="M20 6v26M8 21l12 12 12-12" stroke="#f5c35a" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def build():
    T, e = K, K["cta"]
    out = [f'      <div id="world" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-layout-ignore>\n        <canvas id="gl" width="{W}" height="{H}"></canvas>\n      </div>',
           f'      <div id="shade" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-layout-ignore></div>',
           f'      <div id="flash" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-layout-ignore></div>',
           f'      <div id="heads" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="4">',
           '        <div id="h_open" class="hl"><span class="line cz sm">ELY TAROT</span><span class="line gold big">बेसिक टैरो रीडिंग</span></div>',
           '        <div id="off1" class="badge"><b>89%</b><i>OFF</i></div>',
           '        <div id="h_mehngi" class="stamp"><span>बहुत महंगी!</span></div>',
           '        <div id="h_ely" class="hl"><span class="line wh mid">पेश है</span><span class="line gold big" style="font-family:Cinzel;font-size:104px;letter-spacing:.04em">ELY TAROT</span></div>',
           '        <div id="h_plan" class="hl"><span class="line cz sm">BASIC TAROT READING PLAN</span><span class="line wh mid">आपके लिए खास कीमत</span></div>',
           '        <div id="off2" class="badge"><b>89%</b><i>OFF</i></div>',
           '        <div id="h_ans" class="hl"><span class="line gold big">साफ़ और सटीक जवाब</span><span class="line wh mid">घर बैठे</span></div>',
           f'        <div id="h_time" class="hl"><span class="chip">{CLOCK}सीमित समय का ऑफ़र</span></div>',
           '        <div id="h_end" class="hl"><div class="row"><div class="disc"><img src="assets/img/logo.png" alt="Ely Tarot logo" /></div><span class="cz">ELY TAROT</span></div>'
           '<span class="line gold big">₹21 में रीडिंग बुक करें</span></div>',
           f'        <div id="url">ELYTAROT.COM/READING{ARROW}</div>',
           '        <div id="tc">Limited-time offer · for reflection and entertainment</div>',
           "      </div>",
           f'      <div id="caps" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="5">']
    out += [f'        <div class="cap" data-t="{a:.2f},{b:.2f}"><span class="pill">{cap_html(t)}</span></div>' for a, b, t in CAPS]
    out.append("      </div>")
    out.append(f'      <svg id="grain" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="6" viewBox="0 0 {W} {H}" data-layout-ignore>\n'
               f'        <filter id="nz"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="17" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>\n'
               f'        <rect width="{W}" height="{H}" filter="url(#nz)"/>\n      </svg>')
    out.append(f'      <div id="vignette" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="7" data-layout-ignore></div>')
    out.append(f'      <audio id="mix" src="assets/audio/mix_ad38.wav" data-start="0" data-duration="{TOTAL}" data-track-index="8" data-volume="1"></audio>')

    def show(sel, a, b, how="up"):  # in at a, out at b
        fr = {"up": "{ opacity: 0, y: 30, scale: 0.94 }", "pop": "{ opacity: 0, scale: 0.5 }", "slam": "{ opacity: 0, scale: 2.2 }"}[how]
        ease = "back.out(1.6)" if how != "up" else "power3.out"
        s = f'      tl.fromTo("{sel}", {fr}, {{ opacity: 1, y: 0, scale: 1, duration: {0.3 if how != "slam" else 0.22}, ease: "{ease}" }}, {a:.2f});\n'
        if b is not None:
            s += f'      tl.to("{sel}", {{ opacity: 0, y: -20, duration: 0.2, ease: "power1.in" }}, {b:.2f});\n'
        return s

    heads = (show("#h_open", 0.0, T["love"] - 0.3) + show("#off1", T["p21a"] + 0.12, T["love"] - 0.3, "pop") +
             show("#h_mehngi", T["mehngi"] - 0.12, T["isliye"] - 0.1, "slam") + show("#h_ely", T["ely"] + 0.1, T["keemat"] - 0.25) +
             show("#h_plan", T["keemat"], T["sawal"] - 0.25) + show("#off2", T["p21b"] + 0.12, T["sawal"] - 0.25, "pop") +
             show("#h_ans", T["saaf"], T["offer"] - 0.25) + show("#h_time", T["offer"] + 0.05, T["cta"] - 0.2, "pop") +
             show("#h_end", T["cta"] + 0.1, None) + show("#url", T["cta"] + 0.5, None) + show("#tc", T["book"] - 0.6, None))
    # the open headline is on screen at frame 0 (client ask: card and ₹199 in the first 2 s)
    heads = heads.replace('tl.fromTo("#h_open", { opacity: 0, y: 30, scale: 0.94 }', 'tl.fromTo("#h_open", { opacity: 1, y: 0, scale: 1.04 }')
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
{heads}
      tl.fromTo([".badge"], {{ rotation: -14 }}, {{ rotation: 8, duration: 0.6, ease: "sine.inOut", repeat: -1, yoyo: true, immediateRender: false }}, 0);
      tl.fromTo("#h_time .chip", {{ scale: 1 }}, {{ scale: 1.06, duration: 0.3, ease: "sine.inOut", repeat: 5, yoyo: true, immediateRender: false }}, {T['offer'] + 0.4:.2f});
      tl.fromTo("#url svg", {{ y: 0 }}, {{ y: 10, duration: 0.4, ease: "sine.inOut", repeat: 13, yoyo: true, immediateRender: false }}, {T['cta'] + 0.6:.2f});
      for (const t of [{T['p21a']}, {T['p21b']}, {T['isliye']}]) {{ tl.fromTo("#flash", {{ opacity: 0.85 }}, {{ opacity: 0, duration: 0.45, ease: "power2.out", immediateRender: false }}, t); }}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);
"""
    cfg = dict(W=W, H=H, T={k: round(v, 3) for k, v in T.items()})
    glyphs = open(os.path.join(ROOT, "build/out/glyphs.json")).read()
    html = f"""<!doctype html>
<html lang="hi" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>Ely Tarot: Rs 199 reading for Rs 21 (39 s Meta ad, Hindi, 3D studio)</title>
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
    <script>window.__CFG = {json.dumps(cfg, separators=(",", ":"))}; window.__GLYPHS = {glyphs};</script>
    <script type="module" src="ad38.js"></script>
    <script>{js}    </script>
  </body>
</html>
"""
    os.makedirs(os.path.join(ROOT, "build/out"), exist_ok=True)
    open(os.path.join(ROOT, "index.html"), "w").write(html)
    json.dump(dict(vo=[(0, 38.27, 0)], music=MUSIC, sfx=SFX, total=TOTAL, out="mix_ad38.wav"), open(os.path.join(ROOT, "build/out/ad38.audio.json"), "w"), indent=1)
    print("wrote index.html", TOTAL, "s")


if __name__ == "__main__":
    build()
