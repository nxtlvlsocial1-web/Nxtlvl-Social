// Cover base: the reel's own frame at 0.6 s (glossy 3D 5, face-on) with the headline and top labels hidden.
//   node build/cover_base.cjs http://127.0.0.1:8778/index.html renders/cover_base.png   (serve this folder first)
const { chromium } = require("playwright");
(async () => {
  const [url, out] = process.argv.slice(2);
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto(url, { waitUntil: "load" });
  await p.waitForFunction(() => window.__render3d, null, { timeout: 60000 });
  await p.addStyleTag({ content: ".hl, #tag, #prog, #lkp { visibility: hidden !important; }" });
  await p.evaluate(() => { window.__timelines.main.seek(0.6, false); window.__render3d(0.6); });
  await p.waitForTimeout(150);
  await p.screenshot({ path: out });
  await b.close();
})();
