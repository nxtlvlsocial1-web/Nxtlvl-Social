// Turns the overlay pages into transparent PNGs (needs Playwright).
const { chromium } = require('playwright'), fs = require('fs'), d = __dirname + '/assets/overlays/';
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const f of fs.readdirSync(d).filter((f) => f.endsWith('.html'))) {
    await p.goto('file://' + d + f); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: d + f.replace('.html', '.png'), omitBackground: true });
  }
  await b.close();
})();
