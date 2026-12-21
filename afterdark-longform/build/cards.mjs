// cards.mjs: renders the 2D scenes (phone, newspaper, notebook, album, hospital, laptop) and each episode's title and end
// cards as 2400x1350 PNGs into out/stills, from HTML, with the project fonts. Run after the 3D stills exist.
import pw from "/opt/node22/lib/node_modules/playwright/index.js";
import fs from "node:fs"; import path from "node:path";
const { chromium } = pw;
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const OUT = path.join(ROOT, "out", "stills");
const F = path.join(ROOT, "engine", "assets", "fonts");
const img = (n) => "data:image/png;base64," + fs.readFileSync(path.join(OUT, n)).toString("base64");
const font = (n) => "data:font/ttf;base64," + fs.readFileSync(path.join(F, n)).toString("base64");
const css = `
@font-face { font-family: "Manrope"; font-weight: 200 800; src: url("${font("manrope.ttf")}"); }
@font-face { font-family: "Serif"; font-style: italic; src: url("${font("InstrumentSerif-Italic.ttf")}"); }
@font-face { font-family: "JBMono"; font-weight: 700; src: url("${font("jbmono-bold.ttf")}"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 2400px; height: 1350px; overflow: hidden; background: #0b0e1c; font-family: "Manrope"; color: #efe8d2; position: relative; }
.mono { font-family: "JBMono"; font-weight: 700; } .serif { font-family: "Serif"; font-style: italic; }
.bg { position: absolute; inset: -40px; background-size: cover; background-position: center; filter: blur(14px) brightness(.32) saturate(.8); }
.grain { position: absolute; inset: 0; background: radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,.7) 100%); }
`;
const page = (body, extra = "") => `<!doctype html><html><head><meta charset="utf-8"><style>${css}${extra}</style></head><body>${body}</body></html>`;
const STORIES = { "02": ["The One Light Rule", "street_lights_wide_a.png"], "03": ["13 Maple Street", "house13_night_a.png"], "04": ["The October Truck", "truck_dawn_22_a.png"],
  "05": ["The 3 AM Wave", "window_wave_far_a.png"], "06": ["The Snowman Rule", "snowman_yard_night_a.png"], "07": ["The Thirteenth Caroler", "carolers_lamp_a.png"] };
const C = {};
for (const [n, [t, bg]] of Object.entries(STORIES)) {
  C[`title_${n}`] = page(`<div class="bg" style="background-image:url(${img(bg)})"></div><div class="grain"></div>
    <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">
      <div class="mono" style="font-size:44px;letter-spacing:18px;display:flex;align-items:center;gap:26px"><i style="width:26px;height:26px;border-radius:50%;background:#ffb547;box-shadow:0 0 30px #ffb547;display:inline-block"></i>AFTERDARK FILES</div>
      <div class="mono" style="font-size:40px;letter-spacing:14px;color:#ffb547;margin-top:70px">FILE NO. ${n}</div>
      <div class="serif" style="font-size:230px;line-height:1;margin-top:26px;color:#fff;text-shadow:0 10px 60px rgba(0,0,0,.8)">${t}</div>
      <div class="mono" style="font-size:30px;letter-spacing:10px;margin-top:60px;color:rgba(239,232,210,.7)">MAPLE STREET</div></div>`);
  C[`end_${n}`] = page(`<div class="bg" style="background-image:url(${img(bg)})"></div><div class="grain"></div>
    <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">
      <div class="mono" style="font-size:40px;letter-spacing:16px;display:flex;align-items:center;gap:24px"><i style="width:24px;height:24px;border-radius:50%;background:#ffb547;box-shadow:0 0 30px #ffb547;display:inline-block"></i>AFTERDARK FILES</div>
      <div class="serif" style="font-size:150px;line-height:1.05;margin-top:50px;color:#fff">More files from Maple Street<br>every week.</div>
      <div class="mono" style="margin-top:70px;padding:26px 60px;border-radius:60px;background:#ffb547;color:#14110b;font-size:46px;letter-spacing:8px">SUBSCRIBE &middot; @NXTLVLAFTERDARK</div></div>`);
}
C.kitchen_laptop = page(`<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 30% 10%, #5a3a1e 0%, #1c120a 55%, #0a0706 100%)"></div>
  <div style="position:absolute;left:0;right:0;bottom:0;height:430px;background:linear-gradient(#4a321e,#2a1c10)"></div>
  <div style="position:absolute;left:560px;top:150px;width:1280px;height:800px;border-radius:34px;background:#1a1a1e;padding:40px;box-shadow:0 40px 120px rgba(0,0,0,.7)">
    <div style="position:relative;width:100%;height:100%;background:url(${img("footage_street_a.png")}) center/cover;border-radius:6px;overflow:hidden">
      <div class="mono" style="position:absolute;left:40px;top:34px;font-size:44px;color:#ff4a3a">&#9679; REC</div>
      <div class="mono" style="position:absolute;right:40px;top:34px;font-size:40px;color:#fff">03:02:14 AM</div>
      <div class="mono" style="position:absolute;left:40px;bottom:30px;font-size:30px;color:rgba(255,255,255,.8)">CAM 1 &middot; PORCH</div></div></div>
  <div style="position:absolute;left:420px;top:950px;width:1560px;height:70px;background:linear-gradient(#bfbfc6,#8a8a92);clip-path:polygon(6% 0,94% 0,100% 100%,0 100%);border-radius:0 0 20px 20px"></div>
  <div style="position:absolute;left:280px;top:1060px;width:260px;height:120px;border-radius:20px;background:#d8d0c0;opacity:.8"></div>`);
C.phone_order = page(`<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 60%, #1a2236 0%, #07080f 70%)"></div>
  <div style="position:absolute;left:0;right:0;bottom:0;height:380px;background:linear-gradient(#141418,#0a0a0c)"></div>
  <div style="position:absolute;left:870px;top:90px;width:660px;height:1180px;border-radius:70px;background:#111;padding:26px;box-shadow:0 0 140px rgba(120,160,255,.25);transform:rotate(-4deg)">
    <div style="width:100%;height:100%;border-radius:50px;background:#f4f1ea;color:#1b1712;padding:60px 46px;overflow:hidden">
      <div class="mono" style="font-size:26px;letter-spacing:4px;color:#c63d2f">GINO'S PIZZA &middot; DRIVER</div>
      <div style="font:800 64px Manrope;margin-top:24px">New order</div>
      <div class="mono" style="font-size:32px;color:#6a6054;margin-top:6px">11:52 PM &middot; PAY AT DOOR</div>
      <div style="height:3px;background:#e0d8c8;margin:40px 0"></div>
      <div style="font:700 44px Manrope">1 &times; Large cheese</div>
      <div style="font:800 52px Manrope;margin-top:30px">13 Maple Street</div>
      <div style="height:3px;background:#e0d8c8;margin:40px 0"></div>
      <div class="mono" style="font-size:24px;letter-spacing:3px;color:#6a6054">DELIVERY NOTES</div>
      <div style="font:700 42px/1.3 Manrope;margin-top:18px;padding:30px;background:#fff6d8;border-radius:18px">Please knock three times. Do not ring the bell. The bell is for him.</div>
      <div style="margin-top:50px;padding:30px;border-radius:30px;background:#c63d2f;color:#fff;text-align:center;font:800 44px Manrope">Accept</div></div></div>`);
C.phone_order_last = page(`<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 60%, #1a2236 0%, #07080f 70%)"></div>
  <div style="position:absolute;left:0;right:0;bottom:0;height:380px;background:linear-gradient(#141418,#0a0a0c)"></div>
  <div style="position:absolute;left:870px;top:90px;width:660px;height:1180px;border-radius:70px;background:#111;padding:26px;box-shadow:0 0 140px rgba(255,120,120,.25);transform:rotate(3deg)">
    <div style="width:100%;height:100%;border-radius:50px;background:#f4f1ea;color:#1b1712;padding:60px 46px;overflow:hidden">
      <div class="mono" style="font-size:26px;letter-spacing:4px;color:#c63d2f">GINO'S PIZZA &middot; DRIVER</div>
      <div style="font:800 64px Manrope;margin-top:24px">New order</div>
      <div class="mono" style="font-size:32px;color:#6a6054;margin-top:6px">11:52 PM &middot; DECEMBER</div>
      <div style="height:3px;background:#e0d8c8;margin:40px 0"></div>
      <div style="font:700 44px Manrope">1 &times; Large cheese</div>
      <div style="font:800 52px Manrope;margin-top:30px">13 Maple Street</div>
      <div style="height:3px;background:#e0d8c8;margin:40px 0"></div>
      <div class="mono" style="font-size:24px;letter-spacing:3px;color:#6a6054">DELIVERY NOTES</div>
      <div style="font:700 42px/1.3 Manrope;margin-top:18px;padding:30px;background:#ffe0d8;border-radius:18px">Last order. Please ring the bell this time, Marcus.</div>
      <div style="margin-top:50px;padding:30px;border-radius:30px;background:#c63d2f;color:#fff;text-align:center;font:800 44px Manrope">Accept</div></div></div>`);
C.newspaper_card = page(`<div style="position:absolute;inset:0;background:#0a0c0a"></div>
  <div style="position:absolute;left:330px;top:90px;width:1740px;height:1170px;background:#d8d2c0;filter:sepia(.3) contrast(1.05);box-shadow:0 0 200px rgba(200,255,200,.12);padding:70px 90px;color:#1c1a16">
    <div style="font:800 40px Manrope;letter-spacing:10px;text-align:center;border-bottom:5px double #1c1a16;padding-bottom:20px">THE COUNTY REGISTER &middot; OCTOBER 9, 1987</div>
    <div style="display:flex;gap:60px;margin-top:50px">
      <div style="flex:2"><div style="font:800 96px/1.02 Manrope;letter-spacing:-2px">MAPLE ST. HOUSE TO BE DEMOLISHED</div>
        <div style="font:500 40px/1.5 Manrope;margin-top:40px;column-count:2;column-gap:50px">The city will tear down the vacant house at 13 Maple Street next week, a year after the family who lived there moved out &ldquo;overnight,&rdquo; leaving no forwarding address. Neighbors say the house has stood empty since last October. Officials said no new building is planned for the lot, which will be seeded with grass.</div></div>
      <div style="flex:1;border-left:3px solid #1c1a16;padding-left:40px"><div style="font:800 38px Manrope;letter-spacing:3px">LOCAL MISSING, 1987</div>
        <div style="font:500 38px/1.6 Manrope;margin-top:24px">A letter carrier, 41. Last seen on his route.<br><br>A newspaper carrier, 14. Last seen on his route.<br><br>A pizza delivery driver, 19. Last seen on a delivery.</div></div></div></div>
  <div style="position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.05) 0 3px,transparent 3px 6px)"></div>`);
C.notebook_card = page(`<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 30%, #3a2c22 0%, #120c08 75%)"></div>
  <div style="position:absolute;left:470px;top:70px;width:1460px;height:1210px;background:#f2ecda;border-radius:10px;box-shadow:0 30px 100px rgba(0,0,0,.6);transform:rotate(1.5deg);background-image:repeating-linear-gradient(#f2ecda 0 66px,#b9cce8 66px 69px);padding:60px 120px;color:#2a2440">
    <div style="position:absolute;left:96px;top:0;bottom:0;width:4px;background:#e8a0a0"></div>
    <div class="serif" style="font-size:96px;line-height:1">The October File</div>
    <div class="serif" style="font-size:52px;line-height:69px;margin-top:40px">22 Maple Street &mdash; every family, every year<br>
      1996 &nbsp;arrived Oct 1st &nbsp;&#10003; &nbsp;gone by next Oct &nbsp;&#10003;<br>1997 &nbsp;arrived Oct 1st &nbsp;&#10003; &nbsp;gone by next Oct &nbsp;&#10003;<br>1998 &nbsp;arrived Oct 1st &nbsp;&#10003; &nbsp;gone by next Oct &nbsp;&#10003;<br>
      &hellip;<br>2023 &nbsp;arrived Oct 1st &nbsp;&#10003; &nbsp;gone by next Oct &nbsp;&#10003;<br>
      <span style="color:#c63d2f">28 families. 28 years. Nobody saw them leave.</span><br>
      <span style="font-size:44px">who moves out without a truck??</span></div></div>`);
C.photo_album_card = page(`<div style="position:absolute;inset:0;background:#2a1a12"></div>
  <div style="position:absolute;left:230px;top:80px;width:1940px;height:1190px;background:#1c2a3a;border-radius:16px;box-shadow:inset 0 0 120px rgba(0,0,0,.5)"></div>
  <div style="position:absolute;left:760px;top:170px;width:880px;height:990px;background:#f6f2e8;padding:46px 46px 0;transform:rotate(-3deg);box-shadow:0 30px 70px rgba(0,0,0,.6)">
    <div style="width:100%;height:760px;background:url(${img("truck_dawn_22_a.png")}) center/cover;filter:sepia(.45) saturate(.8) contrast(.95)"></div>
    <div class="serif" style="font-size:96px;color:#2a2440;text-align:center;margin-top:40px">October 1st</div></div>
  <div style="position:absolute;left:350px;top:260px;width:300px;height:400px;background:#efe8d8;transform:rotate(6deg);opacity:.9"></div>
  <div style="position:absolute;right:330px;top:640px;width:320px;height:420px;background:#efe8d8;transform:rotate(-7deg);opacity:.9"></div>`);
C.hospital_card = page(`<div style="position:absolute;inset:0;background:linear-gradient(#cfd8e0,#9fb0c0)"></div>
  <div style="position:absolute;left:1250px;top:120px;width:900px;height:760px;background:linear-gradient(#f8e8c8,#e8c898);border:26px solid #e8ecf0;box-shadow:inset 0 0 0 6px #b0bcc8">
    <div style="position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(255,255,255,.75) 0 26px,transparent 26px 52px)"></div></div>
  <div style="position:absolute;left:180px;top:620px;width:1300px;height:360px;background:#eef2f6;border-radius:30px;box-shadow:0 30px 60px rgba(0,0,0,.25)"></div>
  <div style="position:absolute;left:240px;top:540px;width:360px;height:150px;background:#fff;border-radius:60px"></div>
  <div style="position:absolute;left:300px;top:980px;width:1180px;height:180px;background:#c8d2dc"></div>
  <div style="position:absolute;left:280px;top:150px;width:560px;height:330px;background:#0d1a14;border-radius:20px;padding:30px;box-shadow:0 20px 50px rgba(0,0,0,.35)">
    <svg width="500" height="200" viewBox="0 0 500 200"><polyline fill="none" stroke="#5aff9a" stroke-width="6" points="0,120 80,120 110,120 130,40 150,180 170,110 260,110 290,110 310,40 330,180 350,110 500,110"/></svg>
    <div class="mono" style="font-size:44px;color:#5aff9a;text-align:right">72</div></div>
  <div class="mono" style="position:absolute;left:180px;bottom:80px;font-size:40px;letter-spacing:10px;color:#2a3440">ST. MARY'S &middot; ROOM 412</div>`);

const browser = await chromium.launch();
const pg = await browser.newPage({ viewport: { width: 2400, height: 1350 } });
const only = process.argv[2] ? process.argv[2].split(",") : null;
for (const [k, html] of Object.entries(C)) {
  if (only && !only.includes(k)) continue;
  await pg.setContent(html, { waitUntil: "load" });
  await pg.evaluate(() => document.fonts.ready);
  await pg.screenshot({ path: path.join(OUT, `${k}_a.png`) });
  console.log("ok", k);
}
await browser.close();
