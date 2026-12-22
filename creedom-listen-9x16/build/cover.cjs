// Cover: the talking reel with the title.  node build/cover.cjs http://localhost:8790/creedom-listen-9x16/index.html <out>.png  (2x; downscale after)
const { chromium } = require('playwright');
(async () => { const [url, out] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 });
  await p.goto(url); await p.waitForFunction(() => window.__render3d, null, { timeout: 60000 }); await p.evaluate(() => window.__hf.buildReady.three3d);
  await p.evaluate(() => { const t = 1.22; window.__timelines.main.seek(t, false); window.__render3d(t);
    document.querySelectorAll('.hl').forEach((e) => (e.style.display = 'none'));
    ['gl3d', 'fxa', 'fxb'].forEach((i) => (document.getElementById(i).style.transform = 'translateY(64px)'));
    const h = document.createElement('div'); h.className = 'hl'; h.style.cssText = 'opacity:1;top:290px;height:320px;font-size:138px;line-height:.98';
    h.innerHTML = '<section><div>If your reel</div><div>could <span class="it">talk</span></div></section>'; document.getElementById('root').appendChild(h); });
  await p.waitForTimeout(300); await p.screenshot({ path: out }); await b.close(); })();
