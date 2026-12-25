// ================================================================ BLOCK STORY 08: The Lights Next Door
// My house faces the street (front at z 0); my bedroom is its east end (x .2..5.8, z -5..-.2, ceiling 3.2) with one big
// window in the front wall (x 1.5..3.3, y .85..2.2). Across the road (z 16..22) Mr. Hale's two-storey house faces mine,
// its front at z 25, centred on my window. His Christmas lights (the eave, the corners, the door, two bushes) are one
// circuit that blinks Morse: S O S, then N O T  M E. Upstairs, his middle window opens on a small dark room where,
// at the end, a phone screen lights up. Whoever holds it is only ever a darker shape around that light.

// ---------------------------------------------------------------- people
const MAYA = makeBlock({ top: 0xd86a8a, stripe: 0xf6e8ee, pants: 0x6a5aa8, shoe: 0xf2e6f0, skin: 0x8d5a3b, hair: "long", hairC: 0x1c1410, slippers: true, seed: 81, scale: .82 });
const WATCH = makeBlock({ top: 0x0c0d12, pants: 0x0c0d12, skin: 0x0c0d12, shoe: 0x0c0d12, hair: "none", seed: 87, cast: false });
WATCH.faceMat.visible = false;
const PH_HANDS = [-1, 1].map((s) => rb(.75, .72, .75, .15, 0x8d5a3b, s * .7, -.42, -.14, PHONE));
const PSCR = PHONE.children[1];
// her flashlight, in her right hand
const FLASH = grp(MAYA.arm[0], 0, -.74, 0); FLASH.rotation.x = Math.PI;
cyl(.06, .06, .3, pm(0x3a6ad0), 0, 0, 0, 12, FLASH); cyl(.08, .07, .08, pm(0x2a2c34), 0, .18, 0, 12, FLASH);
const LENS = new THREE.Mesh(new THREE.CircleGeometry(.075, 16), em(0xfff4d8, 0)); LENS.position.y = .223; LENS.rotation.x = -Math.PI / 2; FLASH.add(LENS);
const BEAM = new THREE.Mesh(new THREE.CylinderGeometry(.07, .5, 2.2, 20, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff0d0, transparent: true, opacity: .16, blending: THREE.AdditiveBlending, depthWrite: false, side: DS }));
BEAM.position.y = .223 + 1.1; FLASH.add(BEAM);
// the clipboard and pencil she decodes with
const CLIP = grp(WORLD); const PAD = plane(.42, .56, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9 }), 0, 0, .012, 0, 0, CLIP);
rb(.48, .62, .02, .01, 0x9a6a3a, 0, 0, 0, CLIP); rb(.16, .05, .04, .01, 0xb8bcc4, 0, .29, .02, CLIP);
const PENCIL = grp(WORLD); { const p = cyl(.012, .012, .26, pm(0xf2c040), 0, 0, 0, 6, PENCIL); p.rotation.x = Math.PI / 2; }

// ---------------------------------------------------------------- textures
const snowT = pix(256, 256, (g, w, h) => { g.fillStyle = "#eef2fa"; g.fillRect(0, 0, w, h); for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(${hash(k) > .5 ? "200,210,235" : "255,255,255"},${.25 + hash(k * 3) * .4})`; const s = 2 + hash(k * 7) * 7; g.fillRect(hash(k * 11) * w, hash(k * 13) * h, s, s * .6); } });
const sidingT = (c) => pix(256, 256, (g, w, h) => { g.fillStyle = c; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 16) { g.fillStyle = "rgba(0,0,0,.16)"; g.fillRect(0, y + 14, w, 2); g.fillStyle = "rgba(255,255,255,.07)"; g.fillRect(0, y, w, 3); } });
const paperT8 = pix(256, 256, (g, w, h) => { g.fillStyle = "#b8a6d8"; g.fillRect(0, 0, w, h); g.fillStyle = "#cbbce4"; for (let k = 0; k < 16; k++) { const x = (k % 4) * 64 + 32 + ((k >> 2) % 2) * 32, y = (k >> 2) * 64 + 32; g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); } });
const woodT8 = pix(256, 256, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = ["#a87a52", "#9e7250", "#b08258", "#a47852"][i % 4]; g.fillRect(0, i * 32, w, 32); g.fillStyle = "rgba(0,0,0,.2)"; g.fillRect(0, i * 32 + 30, w, 2); g.fillRect(((i * 97) % 200) + 20, i * 32, 2, 32); } });
const quiltT8 = checkTex("#3a8a5a", "#f2ecd8", 6);
const flakeT = pix(32, 32, (g, w, h) => { const gr = g.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(.45, "rgba(255,255,255,.75)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
const MORSE = { A: ".-", B: "-...", C: "-.-.", D: "-..", E: ".", F: "..-.", G: "--.", H: "....", I: "..", J: ".---", K: "-.-", L: ".-..", M: "--", N: "-.", O: "---", P: ".--.", Q: "--.-", R: ".-.", S: "...", T: "-", U: "..-", V: "...-", W: ".--", X: "-..-", Y: "-.--", Z: "--.." };
const morseT = pix(384, 512, (g, w, h) => {
  g.fillStyle = "#f4ecd8"; g.fillRect(0, 0, w, h); g.strokeStyle = "#3a6a4a"; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
  g.fillStyle = "#2f5a3e"; g.font = FONT(800, 40); g.textAlign = "center"; g.fillText("MORSE CODE", w / 2, 58);
  g.textAlign = "left"; Object.entries(MORSE).forEach(([k, v], i) => {
    const x = 34 + Math.floor(i / 13) * 176, y = 104 + (i % 13) * 30;
    g.fillStyle = "#2a2a30"; g.font = FONT(800, 24); g.fillText(k, x, y);
    let cx = x + 34; for (const c of v) { if (c === ".") { g.beginPath(); g.arc(cx + 4, y - 8, 5, 0, 7); g.fill(); cx += 16; } else { g.fillRect(cx, y - 12, 22, 8); cx += 30; } }
  });
});
// the clipboard page: S O S from before, then N O T  M E as each letter lands
function padTex(n, ul = 0) {
  return txt(`pad|${n}|${ul.toFixed(2)}`, 420, 560, (g, w, h) => {
    g.fillStyle = "#fbfaf4"; g.fillRect(0, 0, w, h); g.strokeStyle = "#b8cce8"; g.lineWidth = 2;
    for (let y = 90; y < h; y += 52) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    g.strokeStyle = "#e8a0a0"; g.beginPath(); g.moveTo(54, 0); g.lineTo(54, h); g.stroke();
    g.fillStyle = "#3a4a8a"; g.font = "600 30px JBMono"; g.fillText("... --- ...", 76, 74);
    g.font = FONT(800, 34); g.fillText("= SOS", 290, 74);
    const L = ["N", "O", "T", "M", "E"];
    g.fillStyle = "#1e2a6a"; g.font = FONT(800, 100);
    for (let i = 0; i < n; i++) g.fillText(L[i], i < 3 ? 86 + i * 100 : 136 + (i - 3) * 100, i < 3 ? 220 : 360);
    if (ul > 0) { g.strokeStyle = "#d02a2a"; g.lineWidth = 9; g.beginPath(); g.moveTo(80, 244); g.lineTo(80 + 300 * Math.min(1, ul * 2), 248); g.stroke();
      if (ul > .5) { g.beginPath(); g.moveTo(130, 384); g.lineTo(130 + 200 * Math.min(1, (ul - .5) * 2), 388); g.stroke(); } }
  });
}
// the texts with Mr. Hale: an old one (he calls me Maya), mine, his answer (he calls me kiddo), then the last one
const OLD_MSG = "Thanks for shoveling my walk, Maya! Merry Christmas.";
const REPLY = "All good, kiddo! I'm in Florida till New Year's. The lights are on a timer.";
function chat8(o = {}) {
  return txt(`chat8|${JSON.stringify(o)}`, 540, 1120, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#15161e"); gr.addColorStop(1, "#0d0e14"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = "#c9ccd8"; g.font = FONT(700, 28); g.textAlign = "center"; g.fillText(o.time ?? "12:41", w / 2, 50);
    g.fillStyle = "#2a2c38"; g.fillRect(0, 74, w, 140);
    g.fillStyle = "#6a9a5a"; g.beginPath(); g.arc(w / 2, 124, 34, 0, 7); g.fill();
    g.fillStyle = "#fff"; g.font = FONT(800, 34); g.fillText("H", w / 2, 136);
    g.fillStyle = "#e8eaf2"; g.font = FONT(700, 30); g.fillText("Mr. Hale", w / 2, 196);
    let y = 246; const marks = [];
    const day = (s) => { g.textAlign = "center"; g.fillStyle = "#7a7e90"; g.font = FONT(700, 24); g.fillText(s, w / 2, y + 22); y += 50; };
    const bub = (t0, mine, mark) => {
      g.textAlign = "left"; g.font = FONT(700, 36); const words = t0.split(" "), ls = []; let cur = "";
      for (const wd of words) { const tt = cur ? cur + " " + wd : wd; if (g.measureText(tt).width > 380) { ls.push(cur); cur = wd; } else cur = tt; }
      ls.push(cur);
      const bw = Math.max(...ls.map((l) => g.measureText(l).width)) + 44, bh = ls.length * 46 + 28, x = mine ? w - 22 - bw : 22;
      g.fillStyle = mine ? "#3f7cf0" : "#30323f"; g.beginPath(); g.roundRect(x, y, bw, bh, 24); g.fill();
      g.fillStyle = "#fff"; ls.forEach((l, i) => {
        g.fillText(l, x + 22, y + 48 + i * 46);
        if (mark && l.includes(mark)) { const pre = l.slice(0, l.indexOf(mark)); marks.push([x + 22 + g.measureText(pre).width, y + 48 + i * 46, g.measureText(mark).width]); }
      });
      y += bh + 18;
    };
    if (!o.noOld) { day("Sat, Dec 20"); bub(OLD_MSG, false, o.hl ? "Maya!" : null); }
    day("Today 12:41 AM");
    if (o.n >= 1) bub("Mr. Hale, are you okay??", true);
    if (o.n >= 2) bub(REPLY, false, o.hl ? "kiddo!" : null);
    if (o.n >= 3) bub("Why are you still awake?", false);
    if (o.typing) { g.fillStyle = "#30323f"; g.beginPath(); g.roundRect(22, y, 120, 62, 30); g.fill(); g.fillStyle = "#9a9cac"; for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(52 + i * 30, y + 31, 9, 0, 7); g.fill(); } }
    if (o.hl) marks.forEach(([mx, my, mw], i) => {
      const k = Math.min(1, Math.max(0, o.hl * 2 - i)); if (k <= 0) return;
      g.strokeStyle = i ? "#ff4a4a" : "#6ad08a"; g.lineWidth = 6; g.beginPath();
      g.ellipse(mx + mw / 2, my - 12, mw / 2 + 14, 30, 0, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * k); g.stroke();
    });
  });
}

// ---------------------------------------------------------------- the street: yards, road, the neighbours
const YD = grp(WORLD);
const snowM = pm(0xffffff, { map: rep(snowT, 24, 24), roughness: .92 });
plane(90, 42, snowM, 0, 0, 21, -Math.PI / 2, 0, YD);
plane(90, 40, snowM, 0, 0, -25.2, -Math.PI / 2, 0, YD);
for (const s of [-1, 1]) plane(39, 5.2, snowM, s * 26.5, 0, -2.6, -Math.PI / 2, 0, YD);
plane(90, 6, pm(0x2a2e38, { roughness: .7 }), 0, .01, 19, -Math.PI / 2, 0, YD);
for (const z of [16.2, 21.8]) bx(90, .12, .5, 0xe8eef8, 0, .06, z, YD, false);
for (let x = -40; x < 40; x += 4) bx(1.8, .02, .14, 0x8a8a7a, x, .02, 19, YD, false);
plane(1.1, 13.0, pm(0xc8d2e4, { roughness: .95 }), -2.6, .006, 8.6, -Math.PI / 2, 0, YD);
const SLAMP = grp(YD, -4.5, 0, 22.4); bx(.14, 4.4, .14, 0x2a2c34, 0, 2.2, 0, SLAMP); bx(.14, .14, 1.0, 0x2a2c34, 0, 4.35, -.45, SLAMP);
rb(.4, .16, .55, .05, 0x2a2c34, 0, 4.25, -.9, SLAMP); const SLBULB = plane(.32, .42, em(0xffd08a, 3.2), 0, 4.16, -.9, Math.PI / 2, 0, SLAMP);
function pine(x, z, s = 1) {
  const g = grp(YD, x, 0, z); g.scale.setScalar(s);
  bx(.3, .8, .3, 0x5a3a22, 0, .4, 0, g);
  [[1.5, 1.8, .6], [1.15, 1.5, 1.7], [.8, 1.2, 2.6]].forEach(([r, h, y]) => {
    const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 7), pm(0x1f4a34, { roughness: .9, flatShading: true })); c.position.y = y + h / 2; c.castShadow = true; g.add(c);
    const sc = new THREE.Mesh(new THREE.ConeGeometry(r * .62, h * .42, 7), pm(0xf4f8ff, { roughness: .9, flatShading: true })); sc.position.y = y + h * .82; g.add(sc);
  });
}
[[-9.5, 4.5, 1.2], [9.4, 3.2, 1.1], [10.8, 10.5, 1.3], [-10.5, 11.5, 1.25], [-12.5, -1.5, 1.4], [13, -2.5, 1.3], [-6.5, 24.0, 1.1], [11.5, 24.5, 1.3]].forEach(([x, z, s]) => pine(x, z, s));
function nbr(x, z, ry, c, w = 8, lit = [1, 0, 1, 0]) {
  const g = grp(YD, x, 0, z, ry);
  rb(w, 3.4, 6, .06, c, 0, 1.7, -3, g);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(w * .72, 2.4, 4), pm(0xe8eef8, { flatShading: true, roughness: .9 })); roof.rotation.y = Math.PI / 4; roof.scale.set(1, 1, .75); roof.position.set(0, 4.6, -3); g.add(roof);
  [-w * .3, -w * .1, w * .12, w * .32].forEach((wx, i) => { const m = new THREE.Mesh(GEO.nw ??= new THREE.PlaneGeometry(1.1, 1.1), lit[i] ? em(0xffb860, 1.1) : pm(0x1a2030, { roughness: .2 })); m.position.set(wx, 1.8, .02); g.add(m); });
}
nbr(-13, 25.5, Math.PI, 0x6a5a7a); nbr(17, 25.5, Math.PI, 0x5a6a7a, 8, [1, 1, 0, 0]);
nbr(-19, 2, 0, 0x7a7a8a, 9, [0, 0, 1, 0]); nbr(19.5, 2, 0, 0x8a7a6a, 9, [1, 0, 0, 0]);

// ---------------------------------------------------------------- Mr. Hale's house, across the road
const HX = 2.4, HZ = 25, HWD = 9, HHT = 5.6;
const HH8 = grp(WORLD);
const hSide = pm(0xffffff, { map: rep(sidingT("#7a8698"), 4, 3), roughness: .8 });
const panel = (x0, x1, y0, y1, z, ry, m, parent) => plane(x1 - x0, y1 - y0, m, (x0 + x1) / 2, (y0 + y1) / 2, z, 0, ry, parent);
// the front wall (facing my house, normal -z), with a real hole for the middle upstairs window
const PW = [HX - .55, 3.55, 1.1, 1.3];        // centre x, centre y, width, height
{ const x0 = HX - HWD / 2, x1 = HX + HWD / 2, wx0 = PW[0] - PW[2] / 2, wx1 = PW[0] + PW[2] / 2, wy0 = PW[1] - PW[3] / 2, wy1 = PW[1] + PW[3] / 2;
  panel(x0, wx0, 0, HHT, HZ, Math.PI, hSide, HH8); panel(wx1, x1, 0, HHT, HZ, Math.PI, hSide, HH8);
  panel(wx0, wx1, 0, wy0, HZ, Math.PI, hSide, HH8); panel(wx0, wx1, wy1, HHT, HZ, Math.PI, hSide, HH8); }
for (const s of [-1, 1]) plane(1.8, HHT, hSide, HX + s * HWD / 2, HHT / 2, HZ + .9, 0, s * Math.PI / 2, HH8);
rb(HWD, HHT, 5.4, .04, 0x7a8698, HX, HHT / 2, HZ + 1.8 + 2.7, HH8);
// the little dark room behind that window
{ const R = grp(HH8, PW[0], 0, HZ), dm = pm(0x1a1c24, { roughness: .9 });
  plane(2.2, 2.6, dm, 0, PW[1] + .2, 1.5, 0, Math.PI, R); plane(1.5, 2.6, dm, -1.1, PW[1] + .2, .75, 0, Math.PI / 2, R); plane(1.5, 2.6, dm, 1.1, PW[1] + .2, .75, 0, -Math.PI / 2, R);
  plane(2.2, 1.5, dm, 0, PW[1] - PW[3] / 2 - .35, .75, -Math.PI / 2, 0, R); plane(2.2, 1.5, dm, 0, PW[1] + 1.4, .75, Math.PI / 2, 0, R);
  for (const s of [-1, 1]) { const c = rb(.36, PW[3] + .3, .06, .03, 0x5a2a32, s * (PW[2] / 2 - .02), PW[1] - .05, .2, R); c.rotation.y = s * .2; } }
// window frames: the hole, and the dark glass of the others
const hwin = (x, y, w = 1.1, h = 1.3, hole = false) => {
  if (!hole) plane(w, h, pm(0x10141e, { roughness: .15, metalness: .3 }), x, y, HZ - .01, 0, Math.PI, HH8);
  bx(w + .18, .1, .14, 0xeeeae0, x, y + h / 2 + .05, HZ - .05, HH8); bx(w + .26, .1, .26, 0xeeeae0, x, y - h / 2 - .05, HZ - .1, HH8);
  for (const s of [-1, 1]) bx(.09, h, .14, 0xeeeae0, x + s * (w / 2 + .04), y, HZ - .05, HH8);
  if (!hole) { bx(.05, h, .06, 0xeeeae0, x, y, HZ - .04, HH8); bx(w, .05, .06, 0xeeeae0, x, y, HZ - .04, HH8); }
  bx(w + .2, .04, .22, 0xffffff, x, y - h / 2 + .01, HZ - .12, HH8, false);
};
hwin(HX - 2.9, 1.5); hwin(HX - 1.1, 1.5); hwin(HX - 2.9, PW[1]); hwin(PW[0], PW[1], PW[2], PW[3], true); hwin(HX + 1.9, PW[1]);
const PWGLASS = plane(PW[2], PW[3], new THREE.MeshStandardMaterial({ color: 0x8aa0c0, transparent: true, opacity: .08, roughness: .05, metalness: .4, depthWrite: false }), PW[0], PW[1], HZ - .02, 0, Math.PI, HH8);
// his door, a wreath, steps, two bushes
const HDOOR = grp(HH8, HX + 2.0, 0, HZ - .03, Math.PI);
bx(1.3, 2.4, .1, 0xeeeae0, 0, 1.2, 0, HDOOR); rb(1.05, 2.2, .1, .03, 0x2a4a3a, 0, 1.1, .04, HDOOR);
{ const w = new THREE.Mesh(new THREE.TorusGeometry(.24, .07, 8, 18), pm(0x2f6a3a, { roughness: .9, flatShading: true })); w.position.set(0, 1.75, .12); HDOOR.add(w); rb(.16, .12, .06, .03, 0xd03a3a, 0, 1.52, .16, HDOOR); }
rb(2.0, .24, .9, .03, 0x8a8a8a, HX + 2.0, .12, HZ - .45, HH8); bx(2.0, .04, .9, 0xf4f8ff, HX + 2.0, .25, HZ - .45, HH8, false);
const BUSH = [HX + .5, HX + 3.5].map((x) => { const b = rb(1.0, .8, .8, .3, 0x1f4a34, x, .4, HZ - .55, HH8); bx(.9, .1, .7, 0xf4f8ff, x, .82, HZ - .55, HH8, false); return x; });
// the roof: ridge along x, snow on both slopes, gable ends
{ const run = 3.6, rise = 2.3, L = Math.hypot(run, rise) + .4, a = Math.atan2(rise, run), zc = HZ + 3.6;
  for (const s of [-1, 1]) {
    const r = bx(HWD + .6, .18, L, 0x3a3238, HX, HHT + rise / 2, zc + s * run / 2, HH8); r.rotation.x = -s * a;
    const sn = bx(HWD + .7, .16, L + .04, 0xf4f8ff, HX, HHT + rise / 2 + .16, zc + s * run / 2, HH8, false); sn.rotation.x = -s * a;
  }
  const tri = new THREE.Shape([new THREE.Vector2(-run, 0), new THREE.Vector2(run, 0), new THREE.Vector2(0, rise)]);
  for (const s of [-1, 1]) { const m = new THREE.Mesh(new THREE.ShapeGeometry(tri), hSide); m.position.set(HX + s * HWD / 2, HHT, zc); m.rotation.y = s * Math.PI / 2; HH8.add(m); } }
// his Christmas lights: one string, one switch
const HALEB = [], HCOL = [0xff4a4a, 0xffc040, 0x40d070, 0x4a9aff, 0xff6ad0];
const bulb = (x, y, z, i) => { const m = new THREE.Mesh(GEO.ico1 ??= new THREE.IcosahedronGeometry(1, 1), em(HCOL[i % 5], 2.2)); m.scale.setScalar(.075); m.position.set(x, y, z); HH8.add(m); HALEB.push(m); };
{ let i = 0;
  for (let x = HX - HWD / 2 - .1; x <= HX + HWD / 2 + .1; x += .38) bulb(x, HHT - .1 - .08 * Math.abs(Math.sin(i * 1.4)), HZ - .32, i++);
  for (const s of [-1, 1]) for (let y = HHT - .45; y > .3; y -= .38) bulb(HX + s * (HWD / 2 + .08), y, HZ - .1, i++);
  for (let y = .2; y < 2.5; y += .3) for (const s of [-1, 1]) bulb(HX + 2.0 + s * .74, y, HZ - .14, i++);
  for (let x = HX + 1.26; x <= HX + 2.75; x += .3) bulb(x, 2.55, HZ - .14, i++);
  for (const bx0 of BUSH) for (let k = 0; k < 9; k++) bulb(bx0 + (hash(k * 3 + bx0) - .5) * .9, .3 + hash(k * 7 + bx0) * .5, HZ - .95 - hash(k * 5) * .05, i++); }
bx(HWD + .2, .02, .02, 0x1a1a1a, HX, HHT - .1, HZ - .32, HH8, false);
// the phone, and the shape around it, inside the dark room
const HPH = plane(.11, .2, em(0xbcd4ff, 0), PW[0] + .12, PW[1] - .05, HZ + .42, 0, Math.PI, HH8);
const ENDCURT = rb(.5, 1.6, .05, .02, 0x3a1a20, PW[0] + .36, PW[1] + .05, HZ + .42, HH8); ENDCURT.rotation.y = -.35;

// ---------------------------------------------------------------- my house
const HS = grp(WORLD);
const sidingM = pm(0xffffff, { map: rep(sidingT("#d8c8a6"), 4, 2), roughness: .8 });
const paperM = pm(0xffffff, { map: rep(paperT8, 3, 2), roughness: .85 });
const WX0 = 1.5, WX1 = 3.3, WY0 = .85, WY1 = 2.2, WCX = (WX0 + WX1) / 2;
panel(-7, WX0, 0, 3.2, 0, 0, sidingM, HS); panel(WX1, 6, 0, 3.2, 0, 0, sidingM, HS); panel(WX0, WX1, 0, WY0, 0, 0, sidingM, HS); panel(WX0, WX1, WY1, 3.2, 0, 0, sidingM, HS);
plane(5.2, 3.2, sidingM, 6, 1.6, -2.6, 0, Math.PI / 2, HS); plane(5.2, 3.2, sidingM, -7, 1.6, -2.6, 0, -Math.PI / 2, HS); plane(13, 3.2, sidingM, -.5, 1.6, -5.2, 0, Math.PI, HS);
const DOOR = grp(HS, -2.6, 0, .02);
bx(1.3, 2.5, .1, 0xf1ece0, 0, 1.25, 0, DOOR); rb(1.05, 2.3, .1, .03, 0x3a4a7a, 0, 1.15, .04, DOOR);
const PORCHL = rb(.16, .26, .12, .04, em(0xffc070, 2.0), -3.4, 2.1, .1, HS, false);
const LWIN = grp(HS, -5.4, 1.65, .03);
plane(1.3, 1.3, em(0xffb860, .9), 0, 0, 0, 0, 0, LWIN);
bx(1.5, .1, .1, 0xf1ece0, 0, .7, .04, LWIN); bx(1.5, .12, .22, 0xf1ece0, 0, -.7, .08, LWIN); bx(.1, 1.4, .1, 0xf1ece0, -.7, 0, .04, LWIN); bx(.1, 1.4, .1, 0xf1ece0, .7, 0, .04, LWIN);
// my window: one big pane, a frame, sills, a little frost, snow on the outside sill
const WIN = grp(HS, WCX, 0, 0);
bx(WX1 - WX0 + .2, .12, .3, 0xf1ece0, 0, WY1 + .06, -.1, WIN); bx(WX1 - WX0 + .3, .1, .55, 0xf1ece0, 0, WY0 - .05, -.08, WIN);
for (const s of [-1, 1]) bx(.1, WY1 - WY0, .3, 0xf1ece0, s * ((WX1 - WX0) / 2 + .05), (WY0 + WY1) / 2, -.1, WIN);
plane(WX1 - WX0, WY1 - WY0, new THREE.MeshStandardMaterial({ color: 0xa8c0e0, transparent: true, opacity: .07, roughness: .05, metalness: .4, depthWrite: false }), 0, (WY0 + WY1) / 2, -.1, 0, 0, WIN).receiveShadow = false;
bx(WX1 - WX0 + .1, .05, .26, 0xffffff, 0, WY0 + .02, .1, WIN, false);
{ const run = 2.6, rise = 1.7, L = Math.hypot(run, rise) + .35, a = Math.atan2(rise, run);
  for (const s of [-1, 1]) {
    const r = bx(13.6, .18, L, 0x4a3a3a, -.5, 3.2 + rise / 2 + .02, -2.6 + s * run / 2, HS); r.rotation.x = s * a;
    const sn = bx(13.7, .16, L + .04, 0xf4f8ff, -.5, 3.2 + rise / 2 + .17, -2.6 + s * run / 2, HS, false); sn.rotation.x = s * a;
  }
  const tri = new THREE.Shape([new THREE.Vector2(-2.6, 0), new THREE.Vector2(2.6, 0), new THREE.Vector2(0, rise)]);
  for (const x of [6, -7]) { const m = new THREE.Mesh(new THREE.ShapeGeometry(tri), sidingM); m.position.set(x, 3.2, -2.6); m.rotation.y = x > 0 ? Math.PI / 2 : -Math.PI / 2; HS.add(m); } }
const EAVE = [];
for (let x = -6.8, i = 0; x < 5.9; x += .42, i++) { const m = new THREE.Mesh(GEO.ico1, em(0xfff0d0, 1.6)); m.scale.setScalar(.06); m.position.set(x, 3.1 - .08 * Math.abs(Math.sin(i * 1.4)), .3); HS.add(m); EAVE.push(m); }
bx(13, .35, .5, 0xffffff, -.5, .17, .45, HS, false);

// ---------------------------------------------------------------- my bedroom
const BR = grp(WORLD);
const BX0 = .2, BX1 = 5.8, BZ0 = -5, BZ1 = -.2, BH = 3.2;
plane(BX1 - BX0, BZ1 - BZ0, pm(0xffffff, { map: rep(woodT8, 3, 3), roughness: .6 }), (BX0 + BX1) / 2, .004, (BZ0 + BZ1) / 2, -Math.PI / 2, 0, BR);
plane(BX1 - BX0, BZ1 - BZ0, pm(0xe8e4dc), (BX0 + BX1) / 2, BH, (BZ0 + BZ1) / 2, Math.PI / 2, 0, BR);
panel(BX0, WX0, 0, BH, BZ1, Math.PI, paperM, BR); panel(WX1, BX1, 0, BH, BZ1, Math.PI, paperM, BR); panel(WX0, WX1, 0, WY0, BZ1, Math.PI, paperM, BR); panel(WX0, WX1, WY1, BH, BZ1, Math.PI, paperM, BR);
plane(BZ1 - BZ0, BH, paperM, BX0, BH / 2, (BZ0 + BZ1) / 2, 0, Math.PI / 2, BR); plane(BZ1 - BZ0, BH, paperM, BX1, BH / 2, (BZ0 + BZ1) / 2, 0, -Math.PI / 2, BR);
plane(BX1 - BX0, BH, paperM, (BX0 + BX1) / 2, BH / 2, BZ0, 0, 0, BR);
const BDOOR = doorB(BR, 1.4, 0, BZ0 + .03, 0, 0xf4f0e6, { panel: 0xeae4d6 });
bx(5.6, .14, .04, 0xf1ece0, 3.0, .07, BZ0 + .02, BR, false);
// the bed along the east wall, the nightstand with its star night-light, a rug
const BED = grp(BR, 4.65, 0, -2.2);
rb(2.2, .45, 1.3, .04, 0xf0ece4, 0, .225, 0, BED); rb(2.1, .2, 1.2, .06, 0xf4f0e6, 0, .55, 0, BED);
rb(.12, 1.25, 1.35, .04, 0xf0ece4, 1.08, .62, 0, BED); rb(.12, .75, 1.35, .04, 0xf0ece4, -1.1, .38, 0, BED);
rb(1.45, .14, 1.26, .06, pm(0xffffff, { map: quiltT8, roughness: .9 }), -.33, .7, 0, BED); rb(.4, .18, .9, .08, 0xf8f6f0, .78, .72, 0, BED);
const NST = grp(BR, 5.35, 0, -3.3); rb(.6, .6, .5, .04, 0xf0ece4, 0, .3, 0, NST);
const NSTAR = new THREE.Mesh(new THREE.OctahedronGeometry(.13), em(0xffd27a, 1.6)); NSTAR.scale.set(1, 1, .4); NSTAR.position.set(0, .78, 0); NST.add(NSTAR);
plane(2.2, 1.6, pm(0x6a4a8a, { roughness: .95 }), 2.6, .008, -2.6, -Math.PI / 2, 0, BR);
// the desk on the west wall, a little Christmas tree on it
const DESK = grp(BR, .62, 0, -2.4); rb(.8, .08, 1.5, .03, 0xf0ece4, 0, .8, 0, DESK); for (const z of [-.65, .65]) rb(.7, .8, .08, .02, 0xf0ece4, 0, .4, z, DESK);
const MINI = grp(DESK, 0, .84, .3); MINI.scale.setScalar(.38);
cyl(.3, .36, .3, pm(0xa83a3a), 0, .15, 0, 12, MINI);
const MINIB = [];
[[1.0, 1.1, .35], [.75, .95, 1.0], [.5, .8, 1.6]].forEach(([r, h, y], ti) => {
  const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 9), pm(0x1f5a34, { roughness: .9, flatShading: true })); c.position.y = y + h / 2; MINI.add(c);
  for (let i = 0; i < 8 - ti * 2; i++) { const a = i / (8 - ti * 2) * Math.PI * 2 + ti, m = new THREE.Mesh(GEO.ico1, em(HCOL[(i + ti) % 5], 2)); m.scale.setScalar(.07); m.position.set(Math.cos(a) * r * .6, y + h * .35, Math.sin(a) * r * .6); MINI.add(m); MINIB.push(m); }
});
{ const s = new THREE.Mesh(new THREE.OctahedronGeometry(.16), em(0xffd27a, 2.2)); s.position.y = 2.55; MINI.add(s); MINIB.push(s); }
// the Morse chart by the window, a scout sash, fairy lights round the window
plane(.6, .8, pm(0xffffff, { map: morseT, roughness: .85 }), .95, 1.55, BZ1 - .012, 0, Math.PI, BR);
{ const S = grp(BR, 4.1, 1.6, BZ1 - .02, Math.PI); const b = rb(.14, .9, .02, .01, 0x3a7a4a, 0, 0, 0, S); b.rotation.z = .5;
  for (let k = 0; k < 4; k++) { const c = new THREE.Mesh(new THREE.CircleGeometry(.04, 12), pm([0xe0b040, 0xd04a4a, 0x4a8ad8, 0xf4f0e6][k])); c.position.set(-.16 + k * .1, .26 - k * .17, .015); S.add(c); } }
const FAIRY = [];
{ const pts = []; for (let x = WX0 - .1; x <= WX1 + .1; x += .17) pts.push([x, WY1 + .16]); for (let y = WY1; y > WY0 + .1; y -= .17) { pts.push([WX0 - .14, y]); pts.push([WX1 + .14, y]); }
  pts.forEach(([x, y], i) => { const m = new THREE.Mesh(GEO.ico1, em(0xffe2b0, 1.8)); m.scale.setScalar(.035); m.position.set(x, y - .03 * Math.abs(Math.sin(i * 1.7)), BZ1 - .04); BR.add(m); FAIRY.push(m); }); }

// ---------------------------------------------------------------- snow falling
const SN_N = 2600, SNPOS = new Float32Array(SN_N * 3);
const SNOWF = new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({ size: .07, map: flakeT, transparent: true, depthWrite: false, opacity: .95, color: 0xffffff }));
SNOWF.geometry.setAttribute("position", new THREE.BufferAttribute(SNPOS, 3)); SNOWF.frustumCulled = false; scene.add(SNOWF);
function snowfall(t, c, k = 1, sz = 16) {
  SNOWF.visible = true; SNOWF.material.opacity = .95 * k;
  for (let i = 0; i < SN_N; i++) {
    const fx = c[0] + (hash(i * 1.7) - .5) * sz + Math.sin(t * .6 + i) * .25, fz = c[1] + (hash(i * 2.3) - .5) * sz + Math.cos(t * .5 + i * .7) * .2;
    const fy = 9 - ((t * (.45 + hash(i * 3.1) * .35) + hash(i * 4.7) * 9) % 9);
    const out = !(fz < .25 && fz > -5.4 && fx < 6.2 && fx > -7.2) && !(fz > HZ - .1 && fz < HZ + 7.5 && Math.abs(fx - HX) < HWD / 2 + .3);
    SNPOS[i * 3] = fx; SNPOS[i * 3 + 1] = out ? fy : -50; SNPOS[i * 3 + 2] = fz;
  }
  SNOWF.geometry.attributes.position.needsUpdate = true;
}

// ---------------------------------------------------------------- Morse: the schedule of his lights
function morseSeq(code, u) {             // "." one unit on, "-" three on, one off between, " " letter gap, "/" word gap
  const on = [], ends = []; let tq = 0;
  for (const ch of code) {
    if (ch === ".") { on.push([tq, tq + u]); tq += 2 * u; }
    else if (ch === "-") { on.push([tq, tq + 3 * u]); tq += 4 * u; }
    else if (ch === " ") { ends.push(tq - u); tq += 2 * u; }
    else if (ch === "/") { ends.push(tq - u); tq += 6 * u; }
  }
  if (code.trim().slice(-1) !== "/") ends.push(tq - u);
  return { on, ends, len: tq };
}
const SOSQ = morseSeq("... --- ... /", .16);
const SPELL = morseSeq("-. --- - / -- .", .15), SPELL_T0 = 25.95;
const SOSW = [[13.85, 0], [14.27, 0], [14.68, 0], [15.1, 1], [15.52, 1], [15.94, 1], [16.35, 0], [16.77, 0], [17.19, 0]];
const inSeq = (q, t, t0, loop = true) => { let x = t - t0; if (x < 0) return 0; if (loop) x %= q.len; return q.on.some(([a, b]) => x >= a && x < b) ? 1 : 0; };
const LIGHTS_OFF = 40.62, PHONE_ON = 43.55;
function hale(t) {                       // 1 while Mr. Hale's lights are on
  if (t < 7.01) return inSeq(SOSQ, t, 0);
  if (t < 12.53) return 1;
  if (t < 13.8) return inSeq(SOSQ, t, 12.53);
  if (t < 17.84) { for (const [s, l] of SOSW) if (t >= s && t < s + (l ? .36 : .13)) return 1; return 0; }
  if (t < 24.68) return inSeq(SOSQ, t, 17.9);
  if (t < SPELL_T0) return 1;
  if (t < SPELL_T0 + SPELL.len) return inSeq(SPELL, t, SPELL_T0, false);
  if (t < LIGHTS_OFF) return 1;
  return 0;
}
const lettersAt = (t) => SPELL.ends.filter((e) => t >= SPELL_T0 + e).length;

// ---------------------------------------------------------------- looks and lights
Object.assign(LOOKS, {
  night8: { fog: [0x0a1022, 22, 95], sky: [0x02040c, 0x0c1630, 0x141c34], stars: .7, hemi: [0x6a80b8, 0x141822, .5], sun: [0x9ab0ff, .55, [-.3, .9, -.5]], g: { uSat: .9, uCool: .12, uVig: .5, uGrain: .05, uCon: .08 }, bloom: .75, bth: .68 },
  room8: { fog: [0x05060a, 14, 60], sky: [0x02040c, 0x0c1630, 0x141c34], stars: .6, hemi: [0x6a70b0, 0x0c0e16, .34], sun: [0x8ea8ff, .3, [-.1, .7, -.7]], g: { uSat: .92, uCool: .1, uVig: .52, uGrain: .06, uCon: .1 }, bloom: .72, bth: .7 },
});
function haleLights(t, k = 1) {
  const on = hale(t);
  HALEB.forEach((b) => (b.material.emissiveIntensity = on ? 2.4 * k : .04));
  pl(poolL[2], HX, 2.6, HZ - 2.2, on * 7 * k, 0xffc0b0, 13);
  return on;
}
function street(t, k = 1) {               // my porch light and eave, the street lamp, his lights
  EAVE.forEach((b, i) => (b.material.emissiveIntensity = k * (1.4 + .3 * Math.sin(t * 1.3 + i))));
  PORCHL.material.emissiveIntensity = 2.0 * k; SLBULB.material.emissiveIntensity = 3.2 * k;
  pl(poolL[0], -3.3, 2.4, .9, 2.2 * k, 0xffc070, 6); pl(poolL[1], -4.5, 4.0, 21.5, 4.0 * k, 0xffc888, 12);
  return haleLights(t, k);
}
function room(t, k = 1) {                // the little tree, the fairy lights, the star night-light, his lights through the glass
  MINIB.forEach((b, i) => (b.material.emissiveIntensity = k * (1.4 + 1.0 * (Math.sin(t * (1.3 + hash(i) * 1.6) + i * 2.1) * .5 + .5))));
  FAIRY.forEach((b, i) => (b.material.emissiveIntensity = k * (1.5 + .5 * Math.sin(t * 1.1 + i * .9))));
  NSTAR.material.emissiveIntensity = 1.6 * k;
  pl(PL[1], .9, 1.5, -2.2, 1.6 * k, 0xffb070, 4.2);                     // the tree on the desk
  pl(poolL[0], 5.2, 1.1, -3.3, 1.0 * k, 0xffd27a, 3.4);                 // the night-light
  pl(poolL[1], WCX, 2.1, -.5, .9 * k, 0xffe2b0, 2.6);                   // the fairy lights
  const on = haleLights(t);
  pl(PL[2], WCX, 1.6, 1.2, 1.4 * on, 0xffc8c0, 3.2);                    // his blinking, on my face
  return on;
}
const headAt = (F) => { F.head.getWorldPosition(W3); return [W3.x, W3.y + .3 * F.sc, W3.z]; };
const eyeAt = (F) => { F.base.updateMatrixWorld(true); return F.head.localToWorld(new THREE.Vector3(0, HH * .55, HD / 2)); };
const AT = [WCX - .05, -.72];             // where I stand at the window
function atWindow(t, o = {}) {
  showB(MAYA, true);
  standB(MAYA, AT[0] + (o.dx ?? 0), AT[1] + (o.dz ?? 0), o.ry ?? 0, t, { hp: o.hp ?? -.08, hy: o.hy ?? 0, lean: o.lean ?? 0, a: o.a, y: o.y });
  faceB(MAYA, o.face ?? { e: "open", b: "n", m: "flat" });
}
function closePhone(eye, tex, o = {}) {  // the phone in both hands, seen from my eyes
  PHONE.visible = true; PHONE.scale.setScalar(.36); PH_HANDS.forEach((h) => (h.visible = true));
  const fy = MAYA.base.rotation.y, fx = Math.sin(fy), fz = Math.cos(fy);
  const buzz = (o.buzz ?? 0) * Math.sin(NOW * 90) * .01;
  const p = [eye.x + fx * .42 + buzz, eye.y - .26, eye.z + fz * .42];
  PHONE.position.set(...p); PHONE.lookAt(eye.x, eye.y + .1, eye.z); PHONE.rotateX(-.05);
  setEm(phoneScr, tex); phoneScr.emissiveIntensity = .72;
  pl(PL[0], (p[0] + eye.x) / 2, (p[1] + eye.y) / 2 + .1, (p[2] + eye.z) / 2, 1.0, 0xbcd4ff, 2.0);
  return p;
}
function holdPhone(t, tex, o = {}) {      // the phone in my hands at chest height, its light on my face
  MAYA.arm.forEach((a, k) => a.rotation.set(-1.05, 0, k ? -.32 : .32));
  MAYA.base.updateMatrixWorld(true);
  const e = eyeAt(MAYA), fy = MAYA.base.rotation.y;
  const buzz = (o.buzz ?? 0) * Math.sin(NOW * 90) * .012;
  PHONE.visible = true; PHONE.scale.setScalar(.26);
  PHONE.position.set(e.x + Math.sin(fy) * .5 + buzz, e.y - .55, e.z + Math.cos(fy) * .5); PHONE.lookAt(e.x, e.y + .2, e.z);
  setEm(phoneScr, tex); phoneScr.emissiveIntensity = .8;
  pl(PL[0], e.x + Math.sin(fy) * .35, e.y - .35, e.z + Math.cos(fy) * .35, .6 * (o.k ?? 1), 0xbcd4ff, 1.6);
}
function clipboard(t, n, ul = 0, write = 0) {   // the clipboard held up against the glass, the pencil writing
  MAYA.arm[1].rotation.set(-1.2, 0, -.35); MAYA.arm[0].rotation.set(-1.1 - .06 * write * Math.sin(t * 18), 0, .3);
  MAYA.base.updateMatrixWorld(true);
  CLIP.visible = true; CLIP.rotation.order = "YXZ"; CLIP.position.set(AT[0] + .04, 1.36, AT[1] + .46); CLIP.rotation.set(-.55, Math.PI, 0);
  setMap(PAD.material, padTex(n, ul));
  PENCIL.visible = true; const px = AT[0] + .2 + .03 * Math.sin(t * 6) * write;
  PENCIL.position.set(px, 1.26 + .02 * write * Math.sin(t * 11), AT[1] + .36); PENCIL.rotation.set(-.6, .9, 0);
}
function watcher(k = 1) {                 // the shape in his upstairs window, and the phone in its hand
  showB(WATCH, true); standB(WATCH, PW[0] + .1, HZ + .85, Math.PI, 0, { a: [[1.35, .12], [1.35, -.12]], y: PW[1] - PW[3] / 2 - 1.0 });
  HPH.material.emissiveIntensity = 1.6 * k;
  pl(PL[1], PW[0] + .12, PW[1] + .1, HZ + .25, .7 * k, 0xa8c4ff, 1.2);
  pl(PL[0], PW[0] - .3, PW[1] + .6, HZ + 1.45, 1.6 * k, 0x6a7ab8, 1.6);   // a little light on the wall behind him
}

// ---------------------------------------------------------------- state between shots
function RESET() {
  baseReset();
  PSCR.material = phoneScr; PHONE.scale.setScalar(.3); PH_HANDS.forEach((h) => (h.visible = false)); phoneScr.emissiveIntensity = 1.15;
  MAYA.head.visible = true; SNOWF.visible = false; CLIP.visible = false; BEAM.visible = false; PENCIL.visible = false; LENS.material.emissiveIntensity = 0; FLASH.visible = false;
  HPH.material.emissiveIntensity = 0; showB(WATCH, false); ENDCURT.visible = false; NSTAR.material.emissiveIntensity = 0;
  PORCHL.material.emissiveIntensity = 0; SLBULB.material.emissiveIntensity = 0; EAVE.forEach((b) => (b.material.emissiveIntensity = 0));
}

// ---------------------------------------------------------------- the shots
const SHOTS = {
  lights(u, d, t) {                  // across the road, past midnight: his lights blinking, over and over
    look("night8"); street(t); snowfall(t, [HX, 18]);
    dolly([[HX - 2.2, 1.7, 4.0], [HX + .6, 3.3, HZ], 48], [[HX - 1.9, 1.7, 5.6], [HX + .6, 3.4, HZ], 45], u, d, t, .002);
  },
  morse(u, d, t) {                   // I know Morse code from scouts: short flash, long flash
    look("room8"); room(t); snowfall(t, [HX, 8], .8, 18);
    atWindow(t, { dz: -.35, ry: Math.PI - .25, face: { e: u > 2.2 ? "happy" : "open", b: "up", m: u > 2.2 ? "grin" : "smile", talk: u < 2.2 } });
    FLASH.visible = true; const up = ss(u, 1.6, 2.1);
    MAYA.arm[0].rotation.set(-1.45 * up - .05, 0, .1 * up);
    const on = (t > 5.32 && t < 5.52) || (t > 6.09 && t < 6.62);
    LENS.material.emissiveIntensity = on ? 14 : .2; BEAM.visible = on;
    const h = headAt(MAYA);
    dolly([[h[0] + .8, h[1] - .1, h[2] - 3.5], [h[0] + .25, h[1] - .45, h[2]], 48], [[h[0] + .7, h[1] - .1, h[2] - 3.1], [h[0] + .25, h[1] - .45, h[2]], 46], u, d, t, .002);
    faceLight(MAYA, 2.0, [0, 1.3, 1.5]);
    if (on) { FLASH.getWorldPosition(W3); pl(PL[0], W3.x - .1, W3.y, W3.z - .5, 4, 0xfff4d8, 3); }
  },
  eve(u, d, t) {                     // Christmas Eve, past midnight, the snow; then his lights started blinking
    look("room8"); room(t, .95); snowfall(t, [HX, 9], 1, 20);
    atWindow(t, { dx: -.38, face: { e: "open", b: "n", m: "smile" }, a: [[.5, .2], [.5, .2]] });
    dolly([[3.35, 1.95, -4.6], [WCX - .05, 1.7, 0], 50], [[3.1, 1.92, -3.7], [WCX - .05, 1.75, 0], 46], u, d, t, .002);
  },
  sos(u, d, t) {                     // short short short, long long long: over my shoulder, out the window
    look("room8"); room(t); snowfall(t, [HX, 12], 1, 20);
    atWindow(t, { face: { e: "wide", b: "worry", m: "o" }, a: [[.5, .2], [.5, .2]] });
    const h = headAt(MAYA);
    dolly([[h[0] + .62, h[1] + .1, h[2] - .8], [HX + .3, 2.6, HZ], 30], [[h[0] + .6, h[1] + .08, h[2] - .66], [HX + .3, 2.7, HZ], 27], u, d, t, .0015);
  },
  text(u, d, t) {                    // so I texted him; he wrote back right away
    look("room8"); room(t, .9);
    atWindow(t, { ry: Math.PI + .2, hp: .25, face: { e: "open", b: "worry", m: "flat" } });
    const e = eyeAt(MAYA);
    const n = t > 19.15 ? (t > 20.44 ? 2 : 1) : 0, typing = t > 19.75 && t < 20.44;
    closePhone(e, chat8({ n, typing }));
    const fy = MAYA.base.rotation.y, c = [e.x + Math.sin(fy) * .42, e.y - .26, e.z + Math.cos(fy) * .42];
    dolly([[e.x - Math.sin(fy) * .08, e.y + .06, e.z - Math.cos(fy) * .08], [c[0], c[1] - .03, c[2]], 50], [[e.x - Math.sin(fy) * .02, e.y + .03, e.z - Math.cos(fy) * .02], [c[0], c[1] - .04, c[2]], 47], u, d, t, .001);
    MAYA.head.visible = false;
  },
  spell(u, d, t) {                   // two more words, slowly, like somebody doing it by hand: I write each letter down
    look("room8"); room(t); snowfall(t, [HX, 12], 1, 20);
    atWindow(t, { hp: .12, face: { e: "open", b: "worry", m: "flat" } });
    const n = lettersAt(t), wr = n < 5 && t > SPELL_T0 ? 1 : 0;
    clipboard(t, n, 0, wr * (hale(t) ? 0 : 1));
    const e = eyeAt(MAYA); MAYA.head.visible = false;
    dolly([[e.x, e.y + .22, e.z - .72], [e.x + .02, e.y - .62, e.z + 2.0], 54], [[e.x, e.y + .2, e.z - .64], [e.x + .02, e.y - .62, e.z + 2.0], 52], u, d, t, .0015);
  },
  notme(u, d, t) {                   // NOT ME, underlined
    look("room8"); room(t);
    atWindow(t, { hp: .12, face: { e: "wide", b: "worry", m: "o" } });
    clipboard(t, lettersAt(t), ss(u, .5, 1.3), 0);
    const c = CLIP.position;
    MAYA.head.visible = false;
    dolly([[c.x - .02, c.y + .42, c.z - .62], [c.x, c.y - .01, c.z], 42], [[c.x - .02, c.y + .36, c.z - .52], [c.x, c.y - .01, c.z], 40], u, d, t, .001);
    pl(PL[0], c.x - .3, c.y + .6, c.z - .6, .5, 0xfff0e0, 2);
  },
  kiddo(u, d, t) {                   // I read his text again: he wrote Maya before; tonight he wrote kiddo
    look("room8"); room(t, .9);
    atWindow(t, { ry: Math.PI + .2, hp: .25, face: { e: "open", b: "worry", m: "flat" } });
    const e = eyeAt(MAYA), hl = ss(t, 33.9, 34.6) * .5 + ss(t, 35.45, 36.1) * .5;
    closePhone(e, chat8({ n: 2, hl: Math.round(hl * 20) / 20 }));
    const fy = MAYA.base.rotation.y, c = [e.x + Math.sin(fy) * .42, e.y - .26, e.z + Math.cos(fy) * .42];
    dolly([[e.x - Math.sin(fy) * .02, e.y + .03, e.z - Math.cos(fy) * .02], [c[0], c[1] - .02, c[2]], 46], [[e.x + Math.sin(fy) * .02, e.y + .01, e.z + Math.cos(fy) * .02], [c[0], c[1] - .04, c[2]], 42], u, d, t, .001);
    MAYA.head.visible = false;
  },
  buzz(u, d, t) {                    // then my phone buzzed: my face in its light; the new message
    look("room8"); room(t, .85); snowfall(t, [HX, 4], .8, 12);
    const bz = t > 37.0 && t < 37.75 ? 1 : 0;
    if (t < 38.5) {
      atWindow(t, { ry: Math.PI - .1, hp: .15, face: { e: "wide", b: "worry", m: "o", noBlink: true } });
      holdPhone(t, chat8({ n: 2, typing: t > 37.6 }), { buzz: bz, k: 1.1 });
      const h = headAt(MAYA);
      dolly([[h[0] - .25, h[1] - .02, h[2] - 2.7], [h[0], h[1] - .28, h[2]], 44], [[h[0] - .2, h[1] - .02, h[2] - 2.35], [h[0], h[1] - .28, h[2]], 42], u, 38.5 - 36.85, t, .002);
      faceLight(MAYA, .7, [0, .6, 1.2]);
    } else {
      atWindow(t, { ry: Math.PI + .2, hp: .25, face: { e: "wide", b: "worry", m: "o" } });
      const e = eyeAt(MAYA); closePhone(e, chat8({ n: 3, time: "12:53", noOld: true }), { buzz: t < 38.8 ? 1 : 0 });
      const fy = MAYA.base.rotation.y, c = [e.x + Math.sin(fy) * .42, e.y - .26, e.z + Math.cos(fy) * .42];
      setCam([e.x + Math.sin(fy) * .04, e.y + .02, e.z + Math.cos(fy) * .04], [c[0], c[1] - .06, c[2]], 40, t, .001);
      MAYA.head.visible = false;
    }
  },
  glow(u, d, t) {                    // across the street, in his dark window: a phone screen, glowing
    look("night8"); room(t, .8);
    const ph = ss(t, PHONE_ON, PHONE_ON + .25);
    if (ph > 0) watcher(ph);
    const z = ss(u, 1.0, d);
    setCam([WCX - .1, 1.5, -.75], [lerp(HX - .2, PW[0], z), lerp(2.6, PW[1] - .15, z), HZ], lerp(30, 9, z), t, .0012);
  },
  end(u, d, t) {                     // what would you text back? from his window: my window, me sinking out of sight
    look("night8"); room(t, .9); street(t, .7); snowfall(t, [WCX, 12], .9, 22);
    pl(PL[1], PW[0], PW[1] - .4, HZ + .6, .5, 0xa8c4ff, 1.2);            // his phone, low, behind the camera
    const dn = ss(u, .3, 1.6);
    atWindow(t, { dz: .05, y: -.75 * dn, face: { e: "wide", b: "worry", m: "flat", noBlink: true }, a: [[.5, .2], [.5, .2]] });
    pl(PL[2], WCX, 1.5, -2.0, 1.2, 0xffc890, 4); pl(PL[0], WCX, 1.7, .5, 1.0, 0xbcd0ff, 2.6);
    setCam([PW[0] + .05, PW[1] + .05, HZ + .9 - u * .03], [WCX - .4, 1.5, 0], 19 - u * .4, t, .0015);
  },
};
function TEXTURES(T) {}
