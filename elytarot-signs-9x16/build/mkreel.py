"""Builds an Ely Tarot real-footage reel index.html from a small spec (head CSS reused from elytarot-xmas-real-9x16)."""
import json, sys
spec = json.load(open(sys.argv[1])); out = sys.argv[2]
src = open('/home/user/Nxtlvl-Social/elytarot-xmas-real-9x16/index.html').read()
head = src[:src.index('<body>')].replace('<title>Ask Ely Tarot Christmas real 9x16</title>', f"<title>{spec['title']}</title>")
head = head.replace('#bio svg {', '''.tag { display: inline-block; margin-bottom: 14px; padding: 10px 26px 9px; border-radius: 999px; background: rgba(12,4,30,.7); border: 1.5px solid rgba(245,195,90,.6); font: 700 34px/1 "Cinzel"; letter-spacing: .14em; color: #f5c35a; }
.big { position: absolute; left: 0; width: 1080px; text-align: center; font: 800 260px/1 "Inter"; letter-spacing: .02em; color: #fff3d6; opacity: 0;
  text-shadow: 0 0 30px rgba(255,200,110,.95), 0 0 80px rgba(245,170,60,.75), 0 0 140px rgba(240,107,180,.5); }
#bio svg {''')
T = spec['total']
vids = []
for v in spec['videos']:
    cls = 'clip shot' + (' endBlurCls' if v.get('blur') else '')
    vids.append(f'      <video id="{v["id"]}" class="{cls}" src="assets/video/pexels/{v["f"]}.mp4" muted playsinline data-start="{v["s"]}" data-duration="{v["d"]}" data-media-start="{v["m"]}" data-track-index="0" style="object-position:{v.get("pos","50% 50%")}"></video>')
end = spec['end']
body = f'''<body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="1080" data-height="1920">
{chr(10).join(vids)}
      <div id="endDim" class="clip full" data-start="{end}" data-duration="{round(T-end,2)}" data-track-index="1"></div>
      <div id="mood" class="clip full" data-start="0" data-duration="{T}" data-track-index="2" data-layout-ignore></div>
      <div id="tint" class="clip full" data-start="0" data-duration="{T}" data-track-index="2" data-layout-ignore></div>
      <canvas id="fx" class="clip" width="1080" height="1920" data-start="0" data-duration="{T}" data-track-index="2" data-layout-ignore></canvas>
{spec['scenes']}
      <div id="s_end" class="clip full" data-start="{end}" data-duration="{round(T-end,2)}" data-track-index="4">
        <div id="logoWrap" class="abs"><img id="logo" src="assets/img/logo.png" alt="Ely Tarot logo" /></div>
{spec['endText']}
        <div id="btn" class="abs">elytarot.com</div>
        <div id="bio" class="abs">Link in bio<svg viewBox="0 0 40 40"><path d="M20 6v26M8 21l12 12 12-12" stroke="#f5c35a" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
      </div>
      <div id="caps" class="clip full" data-start="0" data-duration="{T}" data-track-index="6">
{chr(10).join(f'        <div class="cap" data-t="{a},{b}"><span>{t}</span></div>' for a, b, t in spec['caps'])}
      </div>
      <svg id="grain" class="clip full" data-start="0" data-duration="{T}" data-track-index="7" viewBox="0 0 1080 1920" data-layout-ignore>
        <filter id="nz"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="13" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
        <rect width="1080" height="1920" filter="url(#nz)"/>
      </svg>
      <div id="vignette" class="clip full" data-start="0" data-duration="{T}" data-track-index="8" data-layout-ignore></div>
      <audio id="mix" src="assets/audio/mix.wav" data-start="0" data-duration="{T}" data-track-index="9" data-volume="1"></audio>
    </div>

    <script>window.__FX = {json.dumps(spec['fx'])};</script>
    <script type="module" src="realfx.js"></script>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      const E = "power3.out";
      const capEls = Array.from(document.querySelectorAll(".cap"));
      capEls.forEach((c, i) => {{
        const [a, b] = c.dataset.t.split(",").map(Number);
        const next = capEls[i + 1] ? Number(capEls[i + 1].dataset.t.split(",")[0]) : 99;
        tl.fromTo(c, {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.2, ease: E }}, Math.max(0, a - 0.05));
        tl.to(c, {{ opacity: 0, duration: 0.12, ease: "power1.in" }}, Math.min(b + 0.05, next - 0.2));
      }});
      const head = (root, t0, out, lag = 0.35) => {{
        tl.fromTo(root + " .it, " + root + " .tag", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: E }}, t0);
        tl.fromTo(root + " .cz", {{ opacity: 0, scale: 0.75, filter: "blur(8px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "back.out(1.6)", stagger: 0.15 }}, t0 + lag);
        if (out) tl.to(root, {{ opacity: 0, y: -20, duration: 0.22 }}, out);
      }};
{chr(10).join(f'      tl.fromTo("#{v["id"]}", {{ scale: {v.get("z0",1.0)}{", y: "+str(v["y"]) if "y" in v else ""} }}, {{ scale: {v.get("z1",1.08)}{", y: "+str(v["y"]) if "y" in v else ""}, duration: {v["d"]}, ease: "none" }}, {v["s"]});' for v in spec['videos'])}
      tl.to("#endDim", {{ opacity: 1, duration: 0.6, ease: "power2.out" }}, {end});
{spec['js']}
      // end card
      tl.fromTo("#logoWrap", {{ opacity: 0, scale: 0.5, rotation: -30 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.6, ease: "back.out(1.7)" }}, {end + 0.1});
      tl.fromTo("#logoWrap", {{ boxShadow: "0 0 0 4px rgba(245,195,90,.75), 0 0 40px rgba(245,195,90,.4)" }}, {{ boxShadow: "0 0 0 4px rgba(245,195,90,.95), 0 0 80px rgba(245,195,90,.85)", duration: 0.9, ease: "sine.inOut", repeat: 5, yoyo: true, immediateRender: false }}, {end + 0.7});
      tl.fromTo("#btn", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }}, {spec['btn']});
      tl.fromTo("#btn", {{ scale: 1 }}, {{ scale: 1.05, duration: 0.5, ease: "sine.inOut", repeat: 5, yoyo: true, immediateRender: false }}, {spec['btn'] + 0.5});
      tl.fromTo("#bio", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: E }}, {spec['btn'] + 0.5});
      tl.fromTo("#bio svg", {{ y: 0 }}, {{ y: 9, duration: 0.4, ease: "sine.inOut", repeat: 5, yoyo: true }}, {spec['btn'] + 0.8});

      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
open(out, 'w').write(head + body)
print('wrote', out)
