// frames.mjs: renders a story's frames (or test stills) in headless Chromium with SwiftShader.
//   node build/frames.mjs still <story> <outDir> <shot[@u]>,...           test stills (u = seconds into the shot; default 1.0)
//   node build/frames.mjs frames <story> <cues.json> <outDir> <shard> <shards> [fps]   every frame i with i % shards == shard
import pw from "/opt/node22/lib/node_modules/playwright/index.js";
import http from "node:http"; import fs from "node:fs"; import path from "node:path";
const { chromium } = pw;
const dir = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..", "engine");
const [mode, story, ...rest] = process.argv.slice(2);
const types = { ".html": "text/html", ".js": "text/javascript", ".ttf": "font/ttf" };
const srv = http.createServer((q, r) => { const f = path.join(dir, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; } r.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); });
await new Promise((ok) => srv.listen(0, ok));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on("pageerror", (e) => { console.log("[pageerror]", e.message); process.exit(3); });
page.on("console", (m) => { if (m.type() === "error" || m.type() === "warning") console.log("[page]", m.text().slice(0, 300)); });
await page.goto(`http://127.0.0.1:${srv.address().port}/index.html?story=${story}`);
await page.waitForFunction(() => window.STORY, null, { timeout: 300000 });
await page.evaluate(() => window.STORY.ready);
const grab = async (file) => {
  const url = await page.evaluate((q) => window.STORY.canvas.toDataURL("image/jpeg", q), file.endsWith(".png") ? undefined : .93);
  fs.writeFileSync(file, Buffer.from(url.split(",")[1], "base64"));
};
if (mode === "still") {
  const [out, list] = rest; fs.mkdirSync(out, { recursive: true });
  const tlF = path.join(dir, "..", "out", story, "timeline.json");   // real cue lengths and marks, when the story is voiced
  if (fs.existsSync(tlF)) await page.evaluate((c) => window.STORY.setCues(c), JSON.parse(fs.readFileSync(tlF, "utf8")).cues);
  for (const it of list.split(",")) {
    const [id, u = "1"] = it.split("@"); const t0 = Date.now();
    await page.evaluate(([id, u]) => window.STORY.FRAME(+u, id), [id, u]);
    await grab(path.join(out, `${id}@${u}.jpg`)); console.log("ok", id, u, Date.now() - t0, "ms");
  }
} else {
  const [cuesF, out, shard, shards, fps = "24"] = rest; fs.mkdirSync(out, { recursive: true });
  const cues = JSON.parse(fs.readFileSync(cuesF, "utf8"));
  await page.evaluate((c) => window.STORY.setCues(c.cues), cues);
  const N = Math.round(cues.duration * +fps); let done = 0; const t0 = Date.now();
  for (let i = +shard; i < N; i += +shards) {
    const f = path.join(out, `f${String(i).padStart(5, "0")}.jpg`);
    if (fs.existsSync(f)) continue;
    await page.evaluate((t) => window.STORY.FRAME(t), i / +fps);
    await grab(f + ".tmp.jpg"); fs.renameSync(f + ".tmp.jpg", f);
    if (++done % 24 === 0) console.log(`shard ${shard}: frame ${i}/${N}  ${((Date.now() - t0) / done / 1000).toFixed(2)} s/frame`);
  }
  console.log(`shard ${shard} done`);
}
await browser.close(); srv.close();
