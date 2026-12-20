// Cover: the rules frame (subtitle in the safe zone, danger zones lit, the butter frame, the rules card), with the cover title.
//   node build/cover.cjs http://localhost:8793/index.html renders/nxtlvl_safe_reels_9x16_cover.png   (then downscale the .2x.png)
const { chromium } = require('playwright');
(async () => {
  const [url, out] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 });
  await p.goto(url); await p.waitForFunction(() => window.__render3d, null, { timeout: 60000 });
  await p.evaluate(() => window.__hf.buildReady.three3d);
  await p.evaluate(() => {
    const t = 27.0; window.__timelines.main.seek(t, false); window.__render3d(t);
    document.querySelectorAll('.hl').forEach((e) => (e.style.visibility = 'hidden'));
    ['tR'].forEach((id) => (document.getElementById(id).style.visibility = 'hidden'));
    document.getElementById('gl3d').style.transform = 'translateY(110px)';
    document.getElementById('s7').style.transform = 'translateY(110px)';
    const h = document.createElement('div');
    h.className = 'hl'; h.style.cssText = 'opacity:1;visibility:visible;top:330px;font-size:118px;letter-spacing:-5px;line-height:.9';
    h.innerHTML = '<span>EVERY</span> <span>REEL</span> <span>HAS</span> <span>A</span> <span style="color:#F6E7A1">SAFE</span> <span style="color:#F6E7A1">ZONE.</span>';
    document.getElementById('root').appendChild(h);
  });
  await p.waitForTimeout(300);
  await p.screenshot({ path: out + '.2x.png' });
  await b.close();
})();
