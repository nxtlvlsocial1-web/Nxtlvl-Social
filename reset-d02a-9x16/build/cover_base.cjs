// Cover base: the reel's own frame (3D gift, Spotify sticker, glass layers) with the headline, tag and story bars hidden, at 2x for a sharp cover.
//   node build/cover_base.cjs http://127.0.0.1:8784/index.html renders/cover_base.png 0.6   (serve this folder first)
const { chromium } = require("playwright");
(async () => {
  const [url, out, t = "0.6"] = process.argv.slice(2);
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 });
  await p.goto(url, { waitUntil: "load" });
  await p.waitForFunction(() => window.__render3d, null, { timeout: 60000 });
  await p.addStyleTag({ content: ".hl, #tag, #prog { visibility: hidden !important; }" });
  await p.evaluate(t => { window.__timelines.main.seek(t, false); window.__render3d(t); }, Number(t));
  await p.waitForTimeout(200);
  await p.screenshot({ path: out });
  await b.close();
})().then(() => process.exit(0), e => { console.error(e); process.exit(1); });
