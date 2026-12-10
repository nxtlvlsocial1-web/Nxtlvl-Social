#!/usr/bin/env python3
"""Writes scene_1.html .. scene_6.html (the 3D top-half scenes, 1080x1056) from build/scenes/sN.tl.js (+ optional sN.dom.html).
Each HTML registers one paused GSAP timeline (card + scene state S); the 3D code lives in assets/js/scene_N.js.
Run: python3 build/gen_scene_html.py [N ...]"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# start/end on the tight clock; card: flip-in, name-in, english-in, line end (local seconds)
SCENES = {
    1: dict(a=11.93, b=18.47, num="01", name="Nidra", en="Excessive sleep", card=(0.01, 0.66, 1.26, 2.41)),
    2: dict(a=18.52, b=26.48, num="02", name="Tandra", en="Fake busyness", card=(0.14, 0.71, 1.31, 2.35)),
    3: dict(a=26.53, b=34.06, num="03", name="Bhay", en="Fear", card=(0.05, 0.76, 1.20, 1.70)),
    4: dict(a=34.11, b=39.85, num="04", name="Krodh", en="Anger", card=(0.30, 0.58, 1.26, 1.88)),
    5: dict(a=39.90, b=46.22, num="05", name="Alasya", en="Laziness", card=(0.14, 0.65, 1.43, 2.01)),
    6: dict(a=46.28, b=53.63, num="06", name="Dirgha Sutrata", en="Procrastination", card=(0.14, 0.81, 1.97, 3.20)),
}
TPL = r'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1056" />
    <title>Kokila six enemies - scene __N__ __NAME__</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
@font-face { font-family: "Mont"; font-weight: 900; font-style: italic; src: url("assets/fonts/montserrat-latin-900-italic.woff2"); }
@font-face { font-family: "Inter"; font-weight: 800; src: url("assets/fonts/inter-latin-800-normal.woff2"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1056px; overflow: hidden; background: #07080f; }
#root { position: relative; width: 100%; height: 100%; overflow: hidden; }
#top { position: absolute; inset: 0; overflow: hidden; background: radial-gradient(120% 90% at 50% 40%, #2a2a5c 0%, #171733 55%, #08080f 100%); }
#neon { position: absolute; inset: 0; pointer-events: none; background: radial-gradient(60% 40% at 88% 78%, rgba(227,32,43,.2), transparent 70%), radial-gradient(60% 45% at 8% 20%, rgba(58,160,255,.16), transparent 70%); }
#scene3d { position: absolute; left: 0; top: 0; width: 1080px; height: 1056px; display: block; }
#vig { position: absolute; inset: 0; pointer-events: none; background: radial-gradient(95% 85% at 50% 50%, rgba(0,0,0,0) 55%, rgba(4,3,10,.6) 100%); }
#grade { position: absolute; inset: 0; pointer-events: none; background: linear-gradient(180deg, rgba(60,90,200,.10), rgba(255,150,80,.10)); mix-blend-mode: soft-light; }
#labels { position: absolute; inset: 0; pointer-events: none; }
.zz { position: absolute; left: 0; top: 0; width: 80px; height: 80px; margin: -40px 0 0 -40px; opacity: 0;
  font: italic 900 64px/80px "Mont"; text-align: center; color: #fff; text-shadow: 0 4px 0 rgba(20,14,50,.6), 0 8px 22px rgba(0,0,0,.45); }
.olab { position: absolute; left: 0; top: 0; width: 560px; height: 80px; margin: -40px 0 0 -280px; opacity: 0; text-align: center; }
.olab span { display: inline-block; font: italic 900 50px/1 "Mont"; color: #fff; letter-spacing: .01em; padding-bottom: 12px;
  border-bottom: 9px solid #e3202b; text-shadow: 0 3px 0 rgba(12,10,36,.8), 0 8px 24px rgba(0,0,0,.6); }
.ecard { position: absolute; left: 0; right: 0; top: 100px; text-align: center; z-index: 9; opacity: 0; perspective: 1400px; }
.cardout { display: inline-block; transform-style: preserve-3d; }
.card3d { display: inline-flex; align-items: center; gap: 30px; background: #fff; border-radius: 30px; padding: 26px 46px 26px 30px;
  box-shadow: 0 26px 60px rgba(0,0,0,.4), 0 0 0 6px rgba(255,255,255,.25); transform-style: preserve-3d; text-align: left; }
.cnum { width: 150px; height: 150px; border-radius: 26px; background: #e3202b; color: #fff; display: grid; place-items: center;
  font: italic 900 88px/1 "Mont"; box-shadow: inset 0 -10px 0 rgba(0,0,0,.18); }
.csk { font: italic 900 __CSK__px/1 "Mont"; color: #111; letter-spacing: -.01em; white-space: nowrap; }
.cen { font: 800 40px/1.2 "Inter"; color: #e3202b; margin-top: 10px; }
.dots { margin-top: 24px; display: flex; justify-content: center; gap: 14px; }
.dots i { width: 26px; height: 26px; border-radius: 7px; background: rgba(255,255,255,.55); box-shadow: 0 4px 10px rgba(0,0,0,.3); }
.dots i.done { background: #fff; }
.dots i.on { background: #fff; }
__CSS__
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="scene-__N__" data-start="0" data-duration="__DUR__" data-fps="30" data-width="1080" data-height="1056">
      <div id="top">
        <div id="neon"></div>
        <canvas id="scene3d" width="1080" height="1056"></canvas>
        <div id="vig"></div><div id="grade"></div>
        <div id="labels" data-layout-allow-overlap data-layout-allow-overflow>__DOM__</div>
      </div>
      <div class="ecard" id="ec1"><div class="cardout"><div class="card3d"><div class="cnum">__NUM__</div><div class="cbody"><div class="csk">__NAME__</div><div class="cen">__EN__</div></div></div></div><div class="dots">__DOTS__</div></div>
    </div>

    <!-- The one registered timeline: enemy card + the 3D scene state S. Local 0 = tight clock __A__ s.
         No two tweens of the same S property overlap, and the timeline is initialised once, so any seek order gives the same frame. -->
    <script>
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });
      const DUR = __DUR__, D = Math.PI / 180;
      // card: every target is put in its from-state first, and no property of a target is driven by two tweens (the pulse of the current dot is on its own property set)
      gsap.set("#ec1", { opacity: 0 }); gsap.set("#ec1 .card3d", { rotationY: -105, rotationX: 12, z: -300, opacity: 0 }); gsap.set("#ec1 .cnum", { scale: 0, rotation: -40 });
      gsap.set("#ec1 .csk, #ec1 .cen", { x: -40, opacity: 0 }); gsap.set("#ec1 .dots i", { scale: 0 }); gsap.set("#ec1 .dots", { opacity: 1 }); gsap.set("#ec1 .cardout", { rotationY: 0, opacity: 1 });
      { const [cIn, cName, cEn, cEnd] = [__CARD__], cOut = cEnd - 0.32;
        tl.set("#ec1", { opacity: 1 }, cIn); tl.set("#ec1", { opacity: 0 }, cEnd);
        tl.to("#ec1 .card3d", { rotationY: 0, rotationX: 0, z: 0, opacity: 1, duration: .6, ease: "back.out(1.4)" }, cIn);
        tl.to("#ec1 .cnum", { scale: 1, rotation: 0, duration: .4, ease: "back.out(3)" }, cIn + .15);
        tl.to("#ec1 .csk", { x: 0, opacity: 1, duration: .35, ease: "expo.out" }, Math.max(cName, cIn + .25));
        tl.to("#ec1 .cen", { x: 0, opacity: 1, duration: .35, ease: "expo.out" }, cEn);
        tl.to("#ec1 .dots i", { scale: 1, duration: .3, stagger: .04, ease: "back.out(3)" }, cIn + .2);
        tl.to("#ec1 .dots i.on", { backgroundColor: "#e3202b", boxShadow: "0 0 0 5px rgba(227,32,43,.35)", duration: .2 }, cIn + .75);
        tl.to("#ec1 .dots", { opacity: 0, duration: .2 }, cOut);
        tl.to("#ec1 .cardout", { rotationY: 100, opacity: 0, duration: .32, ease: "power2.in" }, cOut); }
      // helpers for the scene state: a camera bump / head squash that rises and settles smoothly (no vibration)
      const bump = (t, k = 1, p = "shake") => { tl.to(S, { [p]: k, duration: 0.1, ease: "sine.out" }, t); tl.to(S, { [p]: 0, duration: 0.45, ease: "sine.inOut" }, t + 0.1); };
      const pop = (t, k = 1) => bump(t, k, "pop");

__TL__
      tl.set({}, {}, DUR);
      tl.time(DUR, true); tl.time(0, true);
      window.__scene = { tl, S, dur: DUR };
      window.__timelines["scene-__N__"] = tl;
    </script>
    <script type="module">
      import { start } from "./assets/js/scene___N__.js";
      start();
    </script>
  </body>
</html>
'''
def read(p):
    return open(p).read() if os.path.exists(p) else ""
for n in ([int(x) for x in sys.argv[1:]] or SCENES):
    s = SCENES[n]; d = os.path.join(ROOT, "build", "scenes")
    dom = read(os.path.join(d, "s%d.dom.html" % n)); css = ""
    if "<style>" in dom:
        css = dom.split("<style>")[1].split("</style>")[0].strip(); dom = dom.split("</style>")[1]
    dots = "".join('<i class="%s"></i>' % ("done" if i < n - 1 else "on" if i == n - 1 else "") for i in range(6))
    out = TPL
    for k, v in dict(N=n, NAME=s["name"], EN=s["en"], NUM=s["num"], DUR="%.2f" % (s["b"] - s["a"]), A="%.2f" % s["a"], CARD=", ".join(map(str, s["card"])),
                     CSK=58 if len(s["name"]) > 8 else 74, CSS=css, DOM=dom.strip(), DOTS=dots, TL=read(os.path.join(d, "s%d.tl.js" % n)).rstrip()).items():
        out = out.replace("__%s__" % k, str(v))
    open(os.path.join(ROOT, "scene_%d.html" % n), "w").write(out)
    print("scene_%d.html" % n, "%.2f s" % (s["b"] - s["a"]))
