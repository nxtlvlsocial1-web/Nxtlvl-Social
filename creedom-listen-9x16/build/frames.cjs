// 23 real frames of the reel Creedom checked (our Day 2 "Instagram Wrapped with Creedom"), one per second of the 0:23 upload.
// The upload runs at 0.852 of the project's timeline (its cards land at 0:11, its question at 0:16, its CTA at 0:20, as in the app).
//   node build/frames.cjs http://localhost:8790/reset-d02a-9x16/index.html assets/img/fr
const { chromium } = require('playwright');
(async () => { const [url, out] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 0.5 });
  await p.goto(url); await p.waitForTimeout(2500);
  await p.addStyleTag({ content: '.__x{visibility:hidden!important}' });
  await p.evaluate(() => document.querySelectorAll('img').forEach((i) => { if (!i.naturalWidth) i.classList.add('__x'); }));
  for (let s = 0; s < 23; s++) { const t = Math.min(26.4, (s + 0.55) / 0.852);
    await p.evaluate((t) => { window.__timelines.main.seek(t, false); window.dispatchEvent(new CustomEvent('hf-seek', { detail: { time: t } })); if (window.__render3d) window.__render3d(t); }, t);
    await p.waitForTimeout(60); await p.screenshot({ path: `${out}${String(s).padStart(2, '0')}.jpg`, type: 'jpeg', quality: 88 }); }
  await b.close(); })();
