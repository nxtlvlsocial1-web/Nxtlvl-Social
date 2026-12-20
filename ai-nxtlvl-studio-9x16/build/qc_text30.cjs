// Text and layout QC for the 30 s cut: steps the timeline every 25 ms (every frame) and checks every visible piece
// of text: inside the safe zone (x 60-1020, y 250-1520), not cut off by its own box, and not overlapping another.
//   node build/qc_text30.cjs PROJECT_DIR      -> prints problems (and exits 1) or "text QC: clean"
const { chromium } = require('playwright');
(async () => {
  const dir = process.argv[2];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + dir + '/index.html', { waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(1500);
  await p.evaluate(async () => { await document.fonts.ready; return 1; });
  const dur = await p.evaluate(() => window.__timelines.main.duration());
  const problems = [];
  for (let f = 0; f <= Math.round(dur * 40); f++) {
    const t = f / 40;
    const r = await p.evaluate((t) => {
      window.__timelines.main.seek(t, false);
      const out = [];
      const vis = (el) => {
        let o = 1;
        for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
          const cs = getComputedStyle(e);
          if (cs.display === 'none' || cs.visibility === 'hidden') return 0;
          o *= parseFloat(cs.opacity);
        }
        return o;
      };
      const items = [];
      // headlines: only lines fully risen (inside their mask) count as on screen
      document.querySelectorAll('#hls .in').forEach((el) => {
        const o = vis(el); if (o < 0.5) return;
        const mask = el.parentElement.getBoundingClientRect(), rc = el.getBoundingClientRect();
        if (rc.top < mask.top - 2 || rc.bottom > mask.bottom + 20) return; // still rising / lifting out
        if (el.scrollWidth > el.clientWidth + 2) out.push(`${el.id}: text wider than its line`);
        // the visible width is the union of segments that have appeared
        let l = 1e9, rr = -1e9, tp = 1e9, bt = -1e9;
        el.querySelectorAll('.sg').forEach((s) => { if (vis(s) < 0.5) return; const q = s.getBoundingClientRect(); l = Math.min(l, q.left); rr = Math.max(rr, q.right); tp = Math.min(tp, q.top); bt = Math.max(bt, q.bottom); });
        if (rr > l) items.push({ id: el.id, g: 'headline', l, r: rr, t: tp, b: bt });
      });
      document.querySelectorAll('.chip, .pill, #card').forEach((el) => {
        if (vis(el) < 0.3) return;
        const q = el.getBoundingClientRect();
        items.push({ id: el.id || el.className, g: el.classList.contains('pill') ? 'pill' : el.id === 'card' ? 'card' : 'chip', l: q.left, r: q.right, t: q.top, b: q.bottom });
        if (el.classList.contains('pill')) { // typed text must stay inside the pill's text window
          const w = el.querySelector('.pw').getBoundingClientRect(), caret = el.querySelector('.caret').getBoundingClientRect();
          if (caret.right > w.right + 1 || caret.left < w.left - 1) out.push(`${el.id}: caret outside the pill`);
        }
      });
      for (const it of items) {
        if (it.l < 60 || it.r > 1020 || it.t < 250 || it.b > 1520) out.push(`${it.id} outside safe zone [${it.l|0},${it.t|0} ${it.r|0},${it.b|0}]`);
      }
      for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
        const a = items[i], c = items[j];
        if (a.g === 'headline' && c.g === 'headline') continue; // two lines of one headline stack by design
        if (a.l < c.r - 2 && c.l < a.r - 2 && a.t < c.b - 2 && c.t < a.b - 2) out.push(`${a.id} overlaps ${c.id}`);
      }
      // two headline cards on screen at once = a transition that did not clear
      const cards = new Set(items.filter((x) => x.g === 'headline').map((x) => x.id.replace(/[ab]$/, '')));
      if (cards.size > 1) out.push(`two headlines on screen: ${[...cards].join(', ')}`);
      return out;
    }, t);
    for (const m of r) problems.push(`${t.toFixed(3)}s  ${m}`);
  }
  await b.close();
  // collapse runs of the same message
  const seen = new Map();
  for (const line of problems) { const k = line.slice(line.indexOf('  ') + 2); if (!seen.has(k)) seen.set(k, []); seen.get(k).push(parseFloat(line)); }
  if (!seen.size) { console.log('text QC: clean'); return; }
  for (const [k, ts] of seen) console.log(`${k}   (${ts.length} frames, ${ts[0].toFixed(2)}-${ts[ts.length - 1].toFixed(2)} s)`);
  process.exit(1);
})();
