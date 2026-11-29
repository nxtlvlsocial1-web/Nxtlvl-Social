// Screenshot a demo page: node build/shoot.cjs <html> <out.png> [fullpage]
const { chromium } = require('playwright');
(async () => {
  const [, , src, out, full] = process.argv;
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 });
  await p.goto('file://' + require('path').resolve(src), { waitUntil: 'networkidle' }); await p.waitForTimeout(2500);
  await p.screenshot({ path: out, fullPage: !!full }); await b.close(); console.log(out);
})();
