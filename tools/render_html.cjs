// Draws frames of a film that is a web page with one clock: window.seek(seconds) draws any frame.
// Called by render.py; it gets the list of frames that are still missing. Each frame is written under a
// temporary name and renamed when it is whole, so a stop never leaves half a picture behind.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: job.width, height: job.height }, deviceScaleFactor: 1 });
  page.on('pageerror', e => { console.error('page error: ' + e.message); process.exitCode = 2; });
  await page.goto('file://' + path.resolve(job.film));
  await page.evaluate(async () => { if (document.fonts && document.fonts.ready) await document.fonts.ready; if (window.ready) await window.ready; });
  if (!(await page.evaluate(() => typeof window.seek === 'function'))) { console.error('The film has no window.seek(seconds).'); process.exit(3); }
  for (const n of job.frames) {
    await page.evaluate(async t => { await window.seek(t); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); }, n / job.fps);
    const out = path.join(job.out, job.name.replace('%04d', String(n).padStart(4, '0'))), tmp = out + '.part.png';
    await page.screenshot({ path: tmp, type: 'png' }); fs.renameSync(tmp, out);
    if (n % 30 === 0) console.log('frame ' + n);
  }
  await browser.close();
})().catch(e => { console.error(e.message); process.exit(1); });
