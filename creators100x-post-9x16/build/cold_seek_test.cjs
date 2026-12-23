// compares each frame reached by ONE cold seek in a fresh page with the same frame reached by stepping through the timeline
const { chromium } = require('playwright');
(async () => { const [url, ...ts] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const open = async () => { const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); await p.route('**/three_layer.js', (r) => r.abort()); await p.goto(url); await p.waitForFunction(() => !!(window.__timelines && window.__timelines.main), null, { timeout: 60000 }); return p; };
  const state = (p, t) => p.evaluate((t) => { window.__timelines.main.seek(t, false); const o = {}; document.querySelectorAll('.hl,.hl span,.ap,.ap span,.ap b,.ap i,.ap u,.ap em,.pl,#sweep').forEach((e, i) => { const c = getComputedStyle(e); o[(e.id || e.parentElement.id + '>' + e.className) + '|' + i] = [(+c.opacity).toFixed(2), c.transform, c.filter].join(' '); }); return o; }, t);
  const seq = await open(); let bad = 0, vis = [];
  for (const t of ts.map(Number)) { for (let q = Math.max(0, t - 1.5); q < t; q += 1 / 10) await seq.evaluate((q) => { window.__timelines.main.seek(q, false); }, q);
    const A = await state(seq, t), p = await open(), B = await state(p, t); await p.close();
    const d = Object.keys(A).filter((k) => A[k] !== B[k]); bad += d.length; if (d.length) console.log(t, d.slice(0, 4).map((k) => k + ' seq=' + A[k] + ' cold=' + B[k]));
    vis.push(t + ':' + Object.keys(B).filter((k) => /^hl/.test(k) && B[k][0] === '1').map((k) => k.split('|')[0])); }
  console.log('differences', bad, '| headline visible after a cold seek ->', vis.join(' ')); await b.close(); })();
