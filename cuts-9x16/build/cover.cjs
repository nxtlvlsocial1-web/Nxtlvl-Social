// Cover: the frame at "so cut them" (the blade through the timeline), headline swapped for the cover line.
//   node build/cover.cjs http://localhost:8792/index.html renders/nxtlvl_cuts_reels_9x16_cover.png
const { chromium } = require('playwright');
(async () => {
  const [url, out] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 });
  await p.goto(url); await p.waitForFunction(() => window.__render3d, null, { timeout: 60000 });
  await p.evaluate(() => window.__hf.buildReady.three3d);
  await p.evaluate(() => {
    const t = 12.34; window.__timelines.main.seek(t, false); window.__render3d(t);
    document.querySelectorAll('.hl').forEach((e) => (e.style.visibility = 'hidden'));
    document.getElementById('rec').style.visibility = 'hidden'; ['tL', 'tR'].forEach((id) => (document.getElementById(id).style.visibility = 'hidden'));
    const h = document.createElement('div');
    h.className = 'hl'; h.style.cssText = 'opacity:1;visibility:visible;top:330px;font-size:150px;letter-spacing:-6px;line-height:.9';
    h.innerHTML = '<span>CUT</span> <span style="color:#D4F470;background-size:100% 24%">EVERY</span> <span>BREATH.</span>';
    document.getElementById('root').appendChild(h);
    const s = document.createElement('div');
    s.style.cssText = 'position:absolute;left:120px;top:1420px;font:700 34px Mono;letter-spacing:3px;color:#F3F1EA;z-index:20';
    s.textContent = 'THE JUMP CUT TRICK';
    document.getElementById('root').appendChild(s);
  });
  await p.waitForTimeout(200);
  await p.screenshot({ path: out + '.2x.png' });
  await b.close();
})();
