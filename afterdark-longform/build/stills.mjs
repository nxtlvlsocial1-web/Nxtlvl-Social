// stills.mjs <outDir> <id[:variant],...|all>: renders scene stills from engine/index.html at 2400x1350
import pw from "/opt/node22/lib/node_modules/playwright/index.js";
import http from "node:http"; import fs from "node:fs"; import path from "node:path";
const { chromium } = pw;
const dir = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..", "engine");
const [out, list] = process.argv.slice(2);
const types = { ".html": "text/html", ".js": "text/javascript", ".ttf": "font/ttf", ".woff2": "font/woff2" };
const srv = http.createServer((q, r) => { const f = path.join(dir, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; } r.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); });
await new Promise((ok) => srv.listen(0, ok));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 2400, height: 1350 } });
page.on("pageerror", (e) => console.log("[pageerror]", e.message));
page.on("console", (m) => { if (m.type() === "error") console.log("[page]", m.text().slice(0, 300)); });
await page.goto(`http://127.0.0.1:${srv.address().port}/index.html`);
await page.waitForFunction(() => window.TOWN, null, { timeout: 180000 });
await page.evaluate(() => window.TOWN.ready);
const ids = list === "all" ? (await page.evaluate(() => Object.keys(window.TOWN.SC))).flatMap((k) => [k + ":a", k + ":b"]) : list.split(",");
fs.mkdirSync(out, { recursive: true });
for (const it of ids) {
  const [id, v = "a"] = it.split(":");
  try { await page.evaluate(([id, v]) => window.TOWN.STILL(id, v), [id, v]); } catch (e) { console.log("FAIL", id, e.message); continue; }
  await page.screenshot({ path: path.join(out, `${id}_${v}.png`) });
  console.log("ok", id, v);
}
await browser.close(); srv.close();
