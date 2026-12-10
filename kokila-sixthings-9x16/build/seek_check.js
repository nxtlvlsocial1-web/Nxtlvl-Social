// Seek check for a HyperFrames composition: node build/seek_check.js index.html [fps]
// 1. Seeks every frame forward, then in a shuffled order, and lists elements whose state differs (order-dependent).
// 2. Lists pops: an element whose effective opacity (its own times its ancestors') jumps by > .6 and comes back
//    within 3 frames, which reads as a flicker on screen.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const file = path.resolve(process.argv[2] || 'index.html'), fps = +(process.argv[3] || 30);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + file); await p.waitForTimeout(1500);
  const r = await p.evaluate((fps) => {
    const tl = Object.values(window.__timelines)[0], n = Math.round(tl.duration() * fps);
    const els = [...document.querySelectorAll('#root *')].filter(e => !['SCRIPT', 'BR', 'B'].includes(e.tagName));
    const name = e => e.id ? '#' + e.id : (e.parentElement && e.parentElement.id ? '#' + e.parentElement.id + ' ' : '') + '.' + (e.className || e.tagName);
    const N = v => String(v).replace(/-?\d+\.?\d*(e-?\d+)?/g, m => (+m).toFixed(2)).replace('matrix(1.00, 0.00, 0.00, 1.00, 0.00, 0.00)', 'none').replace('blur(0.00px)', 'none');
    const snap = () => els.map(e => { const c = getComputedStyle(e); let o = 1; for (let a = e; a && a.id !== 'root'; a = a.parentElement) o *= +getComputedStyle(a).opacity; return [o, N(c.transform) + N(c.filter) + c.visibility]; });
    const F = []; for (let f = 0; f < n; f++) { tl.time(f / fps, true); F.push(snap()); }
    let s = 11; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
    const order = [...Array(n).keys()].sort(() => rnd() - .5); const order_bad = [];
    for (const f of order) { tl.time(f / fps, true); const x = snap(); x.forEach((v, i) => { if (Math.abs(v[0] - F[f][i][0]) > .02 || v[1] !== F[f][i][1]) order_bad.push((f / fps).toFixed(2) + ' ' + name(els[i])); }); }
    const pops = [];
    els.forEach((e, i) => { for (let f = 1; f < n - 1; f++) { const a = F[f - 1][i][0], c = F[f][i][0];
      if (Math.abs(c - a) > .6) { for (let k = 1; k <= 3 && f + k < n; k++) { if (Math.abs(F[f + k][i][0] - a) < .25) { pops.push((f / fps).toFixed(2) + ' ' + name(e) + ' ' + a.toFixed(2) + '->' + c.toFixed(2) + '->' + F[f + k][i][0].toFixed(2)); break; } } } } });
    return { n, order_bad: [...new Set(order_bad)], pops };
  }, fps);
  console.log(`${r.n} frames; order-dependent: ${r.order_bad.length}; pops: ${r.pops.length}`);
  r.order_bad.slice(0, 30).forEach(x => console.log('  ORDER ' + x)); r.pops.slice(0, 60).forEach(x => console.log('  POP ' + x));
  await b.close();
})();
