// ================================================================ BLOCK STORY 07: Grandma's Video Call
// My first apartment, at the origin: a living room (x -3.6..3.4, z -2.75..3.2, ceiling 2.9). The couch stands out from the
// back wall (seat z -1.75..-1.0), the tree in the back-left corner, a snowy window in the left wall, and the doorway to
// the hallway in the back wall (x 1.45..2.45). The hallway runs to z -9 (kitchen and closet on its left, bathroom on its
// right, a moonlit window at its end). Grandma's cosy room is its own set at x 60; her end of the call is rendered into
// the phone screen with a second camera, and my end (the little self-view box) with a third.
// The tall man exists only on the phone's front camera: a black block silhouette right behind the couch, his head above
// the top of the picture, until the last shot, when he bends down into it. In the room itself there is never anyone.

// ---------------------------------------------------------------- people
const ME = makeBlock({ top: 0x2f7a4a, stripe: 0xf4f0e6, pants: 0x3a4256, shoe: 0xeeeae2, skin: 0xc68a5e, hair: "short", hairC: 0x2e2018, seed: 71, scale: .9 });
for (const [x, y] of [[-.22, .62], [.2, .3], [.26, .66], [-.18, .26]]) rb(.08, .08, .02, .02, 0xf4f0e6, x, y, TD / 2 + .01, ME.torso, false);   // snowflakes on the sweater
const GRAN = makeBlock({ top: 0xa07ac0, dress: 0x8a64a8, pants: 0x7a6a8a, shoe: 0x5a3a4a, skin: 0xf0c8a8, hair: "bun", hairC: 0xb4b4be, seed: 73 });
{ const gm = pm(0xb8862e, { roughness: .35, metalness: .4 });      // her round glasses: thin rims around the eyes, never over them
  for (const s of [-1, 1]) { const r = new THREE.Mesh(GEO.glass ??= new THREE.TorusGeometry(.078, .011, 6, 20), gm); r.position.set(s * .1, .33, HD / 2 + .02); GRAN.head.add(r); r.frustumCulled = false;
    const arm = bx(.02, .02, .3, gm, s * .335, .345, .16, GRAN.head, false); arm.frustumCulled = false; }
  const br = bx(.06, .016, .016, gm, 0, .345, HD / 2 + .02, GRAN.head, false); br.frustumCulled = false; }
rb(1.0, .2, .5, .06, 0xf2d8a8, 0, TOR - .08, 0, GRAN.torso);       // a cream shawl over her cardigan
const TALL = makeBlock({ top: 0x060609, pants: 0x060609, skin: 0x060609, shoe: 0x060609, hair: "none", seed: 77, scale: 1.25, cast: false });
TALL.faceMat.visible = false;

// ---------------------------------------------------------------- textures
const woodT7 = pix(256, 256, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = ["#9a6a44", "#91623f", "#a2724a", "#956842"][i % 4]; g.fillRect(0, i * 32, w, 32); g.fillStyle = "rgba(0,0,0,.2)"; g.fillRect(0, i * 32 + 30, w, 2); g.fillRect(((i * 97) % 200) + 20, i * 32, 2, 32); } });
const wallT7 = pix(256, 256, (g, w, h) => { g.fillStyle = "#b9c6a6"; g.fillRect(0, 0, w, h); g.fillStyle = "#afbd9c"; for (let x = 0; x < w; x += 32) g.fillRect(x, 0, 14, h); g.fillStyle = "#c8d4b6"; for (let x = 23; x < w; x += 32) for (let y = 14; y < h; y += 36) { g.beginPath(); g.arc(x, y, 2.5, 0, 7); g.fill(); } });
const flowerT = pix(256, 256, (g, w, h) => { g.fillStyle = "#f0dcd0"; g.fillRect(0, 0, w, h);
  for (let k = 0; k < 18; k++) { const x = (k % 6) * 44 + 20 + ((k / 6 | 0) % 2) * 22, y = (k / 6 | 0) * 86 + 40; g.fillStyle = "#e3a8a8"; for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(x + Math.cos(i * 1.257) * 7, y + Math.sin(i * 1.257) * 7, 6, 0, 7); g.fill(); } g.fillStyle = "#f2d27a"; g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill(); g.fillStyle = "#9ab88a"; g.fillRect(x - 1, y + 9, 2, 14); } });
const rugT7 = pix(256, 256, (g, w, h) => { g.fillStyle = "#8a3a3a"; g.fillRect(0, 0, w, h); g.strokeStyle = "#f0d8a0"; g.lineWidth = 8; g.strokeRect(14, 14, w - 28, h - 28); for (let i = 0; i < 6; i++) { g.fillStyle = i % 2 ? "#f0d8a0" : "#2f6a4a"; g.fillRect(40 + i * 30, 120, 18, 18); } });
const knitT = stripesTex("#c84a4a", "#f4ece0", 8, true);
const artT = pix(256, 192, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#28345e"); gr.addColorStop(1, "#6a7ab0"); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = "#e8eef8"; g.beginPath(); g.moveTo(0, h); g.lineTo(70, 90); g.lineTo(120, 140); g.lineTo(180, 70); g.lineTo(w, h); g.fill(); g.fillStyle = "#fff6dc"; g.beginPath(); g.arc(200, 40, 16, 0, 7); g.fill(); });
const famT = pix(160, 128, (g, w, h) => { g.fillStyle = "#f4efe2"; g.fillRect(0, 0, w, h); g.fillStyle = "#a8c8e8"; g.fillRect(10, 10, w - 20, h - 34); g.fillStyle = "#c68a5e"; g.fillRect(38, 46, 26, 26); g.fillRect(32, 72, 38, 30); g.fillStyle = "#f0c8a8"; g.fillRect(92, 40, 26, 26); g.fillRect(86, 66, 38, 36); g.fillStyle = "#dcdce2"; g.fillRect(92, 32, 26, 10); });
const flakeT = pix(32, 32, (g, w, h) => { const gr = g.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(.45, "rgba(255,255,255,.75)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });

// ---------------------------------------------------------------- the apartment: living room
const AP = grp(WORLD);
const RX0 = -3.6, RX1 = 3.4, RZ0 = -2.75, RZ1 = 3.2, RH = 3.1, DX0 = 1.45, DX1 = 2.45, DH = 2.55;
const wallM7 = pm(0xffffff, { map: rep(wallT7, 3, 2), roughness: .85 });
const floorM7 = pm(0xffffff, { map: rep(woodT7, 4, 4), roughness: .55 });
const ceilM7 = pm(0xe8e2d6);
const panel = (x0, x1, y0, y1, z, ry, m, parent = AP) => plane(x1 - x0, y1 - y0, m, (x0 + x1) / 2, (y0 + y1) / 2, z, 0, ry, parent);
plane(RX1 - RX0, RZ1 - RZ0, floorM7, (RX0 + RX1) / 2, 0, (RZ0 + RZ1) / 2, -Math.PI / 2, 0, AP);
plane(RX1 - RX0, RZ1 - RZ0, ceilM7, (RX0 + RX1) / 2, RH, (RZ0 + RZ1) / 2, Math.PI / 2, 0, AP);
panel(RX0, DX0, 0, RH, RZ0, 0, wallM7); panel(DX1, RX1, 0, RH, RZ0, 0, wallM7); panel(DX0, DX1, DH, RH, RZ0, 0, wallM7);   // the back wall, around the doorway
plane(RX1 - RX0, RH, wallM7, (RX0 + RX1) / 2, RH / 2, RZ1, 0, Math.PI, AP);
// the left wall with the window (z -.15..1.35, y .9..2.3)
const WZ0 = -.15, WZ1 = 1.35, WY0 = .9, WY1 = 2.3;
plane(WZ0 - RZ0, RH, wallM7, RX0, RH / 2, (RZ0 + WZ0) / 2, 0, Math.PI / 2, AP); plane(RZ1 - WZ1, RH, wallM7, RX0, RH / 2, (WZ1 + RZ1) / 2, 0, Math.PI / 2, AP);
plane(WZ1 - WZ0, WY0, wallM7, RX0, WY0 / 2, (WZ0 + WZ1) / 2, 0, Math.PI / 2, AP); plane(WZ1 - WZ0, RH - WY1, wallM7, RX0, (WY1 + RH) / 2, (WZ0 + WZ1) / 2, 0, Math.PI / 2, AP);
plane(RZ1 - RZ0, RH, wallM7, RX1, RH / 2, (RZ0 + RZ1) / 2, 0, -Math.PI / 2, AP);
{ const fc = 0xf4f0e6, z = (WZ0 + WZ1) / 2;                 // the window frame, sill and the city at night beyond it
  bx(.16, .12, WZ1 - WZ0 + .24, fc, RX0 + .02, WY1 + .06, z, AP); bx(.3, .1, WZ1 - WZ0 + .34, fc, RX0 + .08, WY0 - .05, z, AP);
  for (const zz of [WZ0 - .06, WZ1 + .06]) bx(.16, WY1 - WY0, .12, fc, RX0 + .02, (WY0 + WY1) / 2, zz, AP);
  bx(.08, WY1 - WY0, .06, fc, RX0 + .01, (WY0 + WY1) / 2, z, AP); bx(.08, .06, WZ1 - WZ0, fc, RX0 + .01, (WY0 + WY1) / 2, z, AP);
  const city = new THREE.Mesh(new THREE.PlaneGeometry(9, 6), new THREE.MeshBasicMaterial({ map: nightSky, fog: false })); city.position.set(RX0 - 4.5, 1.6, z); city.rotation.y = Math.PI / 2; AP.add(city);
  bx(.2, .05, WZ1 - WZ0, 0xffffff, RX0 - .08, WY0 + .02, z, AP, false); }
// baseboards, the doorway frame, a wreath over it
bx(RX1 - RX0, .12, .04, 0xf4f0e6, (RX0 + RX1) / 2, .06, RZ0 + .02, AP, false);
for (const x of [DX0 - .05, DX1 + .05]) bx(.1, DH + .06, .16, 0xf4f0e6, x, (DH + .06) / 2, RZ0, AP);
bx(DX1 - DX0 + .2, .1, .16, 0xf4f0e6, (DX0 + DX1) / 2, DH + .05, RZ0, AP);
{ const w = new THREE.Mesh(new THREE.TorusGeometry(.2, .065, 8, 18), pm(0x2f6a3a, { roughness: .9, flatShading: true })); w.position.set((DX0 + DX1) / 2, DH + .38, RZ0 + .06); AP.add(w); rb(.14, .1, .06, .03, 0xd03a3a, (DX0 + DX1) / 2, DH + .2, RZ0 + .1, AP); }
// the couch (seat top .48), cushions, a knitted blanket over its arm
const CX = -.35, CZ = -1.38, SEAT = .48;
rb(2.4, .4, .78, .08, 0x3e5f86, CX, .24, CZ, AP); rb(2.3, .14, .72, .07, 0x4a6e98, CX, .45, CZ + .02, AP);
rb(2.4, .62, .26, .1, 0x3e5f86, CX, .78, CZ - .5, AP);
for (const s of [-1, 1]) rb(.22, .62, .9, .09, 0x355276, CX + s * 1.25, .38, CZ - .04, AP);
rb(.46, .4, .14, .1, 0xc84a4a, CX - .82, .72, CZ - .31, AP).rotation.z = .15; rb(.42, .38, .14, .1, 0x2f8a4a, CX - .4, .7, CZ - .32, AP).rotation.z = -.1;
rb(.5, .09, .94, .04, pm(0xffffff, { map: knitT, roughness: .95 }), CX - 1.2, .72, CZ - .02, AP);
// the coffee table: a mug, cookies on a plate, a candle
const CT = grp(AP, CX, 0, -.1);
rb(1.3, .08, .7, .03, 0xa87a52, 0, .38, 0, CT); for (const [x, z] of [[-.55, -.27], [.55, -.27], [-.55, .27], [.55, .27]]) bx(.07, .36, .07, 0xa87a52, x, .18, z, CT);
cyl(.06, .06, .14, pm(0xd03a3a), .3, .49, .05, 12, CT); cyl(.2, .2, .02, pm(0xf8f8f4), -.2, .43, .0, 16, CT);
for (let i = 0; i < 5; i++) cyl(.05, .05, .025, pm(0xb87a3a), -.2 + Math.cos(i * 1.3) * .1, .455 + (i % 2) * .02, Math.sin(i * 1.3) * .08, 10, CT);
cyl(.04, .04, .12, pm(0xf4ece0), -.48, .48, .12, 10, CT);
const FLAME = new THREE.Mesh(new THREE.SphereGeometry(.022, 8, 6), em(0xffb040, 3)); FLAME.scale.set(1, 1.8, 1); FLAME.position.set(-.48, .57, .12); CT.add(FLAME);
plane(3.2, 2.2, pm(0xffffff, { map: rugT7, roughness: .95 }), CX, .005, -.3, -Math.PI / 2, 0, AP);
// a side table with a lamp at the left end of the couch, a framed print over the couch, a shelf on the right wall
rb(.5, .55, .5, .04, 0x7a5236, -2.05, .275, -1.55, AP); const LAMP7 = lampB(AP, -2.05, .55, -1.55, 0xf4e2c0);
rb(1.3, .95, .05, .02, 0x5a3a26, CX, 1.75, RZ0 + .03, AP, false); plane(1.18, .83, pm(0xffffff, { map: artT, roughness: .8 }), CX, 1.75, RZ0 + .06, 0, 0, AP);
rb(.3, 1.8, 1.4, .03, 0x8a6a4a, RX1 - .16, .9, -1.0, AP); for (let i = 0; i < 4; i++) rb(.24, .3, .5, .03, [0xd03a3a, 0x3a6ad0, 0xe0b040, 0x2f8a4a][i], RX1 - .2, .35 + i * .45, -1.2 + (i % 2) * .35, AP);
// fairy lights along the top of the back wall and round the window
const FAIRY = [];
for (let x = RX0 + .1, i = 0; x < DX0 - .15; x += .22, i++) { const m = new THREE.Mesh(GEO.ico1 ??= new THREE.IcosahedronGeometry(1, 1), em(0xffd08a, 2.2)); m.scale.setScalar(.035); m.position.set(x, 2.62 - .12 * Math.abs(Math.sin(i * .55)), RZ0 + .05); AP.add(m); FAIRY.push(m); }
for (let z = WZ0 - .1, i = 0; z <= WZ1 + .1; z += .2, i++) { const m = new THREE.Mesh(GEO.ico1, em(0xffd08a, 2.2)); m.scale.setScalar(.035); m.position.set(RX0 + .1, WY1 + .2 - .05 * Math.abs(Math.sin(i * .9)), z); AP.add(m); FAIRY.push(m); }

// ---------------------------------------------------------------- the tree, its lights, presents
function xmasTree(parent, x, z, s, nb = 1) {
  const T = grp(parent, x, 0, z); T.scale.setScalar(s);
  cyl(.3, .36, .3, pm(0xa83a3a), 0, .15, 0, 12, T); cyl(.1, .1, .45, pm(0x5a3a22), 0, .5, 0, 8, T);
  const tiers = [[1.0, 1.1, .55], [.82, 1.0, 1.15], [.62, .85, 1.7], [.42, .7, 2.15]];
  const needle = pm(0x1f5a34, { roughness: .9, flatShading: true });
  tiers.forEach(([r, h, y]) => { const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 9), needle); c.position.y = y + h / 2; c.castShadow = true; T.add(c); });
  const star = new THREE.Mesh(new THREE.OctahedronGeometry(.14), em(0xffd27a, 2.4)); star.position.y = 2.95; star.scale.set(1, 1.3, .5); T.add(star);
  const bulbs = [], C = [0xff4a4a, 0xffc040, 0x40d070, 0x4a9aff, 0xfff0d0];
  tiers.forEach(([r, h, y], ti) => { const n = Math.round((12 - ti * 2) * nb); for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2 + ti * .7, f = .25 + .5 * hash(i * 3 + ti * 11), rr = r * (1 - f) + .03;
    const m = new THREE.Mesh(GEO.ico1 ??= new THREE.IcosahedronGeometry(1, 1), em(C[(i + ti) % 5], 2.2)); m.scale.setScalar(.04);
    m.position.set(Math.cos(a) * rr, y + f * h, Math.sin(a) * rr); T.add(m); bulbs.push(m);
  } });
  for (let i = 0; i < 6; i++) { const a = i * 1.1, b = new THREE.Mesh(GEO.orn ??= new THREE.SphereGeometry(.06, 10, 8), pm([0xd03a3a, 0xe0b040, 0xf4f0e6][i % 3], { roughness: .2, metalness: .3 })); const tr = tiers[i % 4]; b.position.set(Math.cos(a) * tr[0] * .55, tr[2] + tr[1] * .3, Math.sin(a) * tr[0] * .55); T.add(b); }
  return { T, star, bulbs };
}
const TREE7 = xmasTree(AP, -2.85, -1.9, 1.0);
function boxB(parent, x, z, w, h, d, c, rc, ry = 0) {
  const g = grp(parent, x, 0, z, ry);
  rb(w, h, d, .03, c, 0, h / 2, 0, g); bx(w + .012, h + .012, .06, rc, 0, h / 2, 0, g, false); bx(.06, h + .012, d + .012, rc, 0, h / 2, 0, g, false);
  for (const s of [-1, 1]) { const b = rb(.12, .07, .06, .03, rc, s * .05, h + .035, 0, g); b.rotation.z = s * .5; }
  return g;
}
boxB(AP, -2.3, -1.3, .42, .3, .4, 0xd03a3a, 0xf2d27a, .3); boxB(AP, -3.1, -1.05, .36, .26, .36, 0x3a6ad0, 0xf4f0e6, -.2); boxB(AP, -2.55, -.95, .3, .22, .3, 0x2f8a4a, 0xf4f0e6, .6);

// ---------------------------------------------------------------- the hallway: kitchen and closet on the left, bathroom on the right
const HX0 = 1.25, HX1 = 2.65, HZ1 = -9.0;
const HALLW = pm(0xffffff, { map: rep(wallT7, 2, 2), roughness: .85 });
plane(HX1 - HX0, RZ0 - HZ1, floorM7, (HX0 + HX1) / 2, 0, (RZ0 + HZ1) / 2, -Math.PI / 2, 0, AP);
plane(HX1 - HX0, RZ0 - HZ1, ceilM7, (HX0 + HX1) / 2, RH, (RZ0 + HZ1) / 2, Math.PI / 2, 0, AP);
const OPEN = { kit: [HX0, -4.8, -3.8], bath: [HX1, -6.25, -5.35], clo: [HX0, -7.75, -6.85] };
function sideWall(x, ry, gaps) {        // a hallway wall from RZ0 to HZ1 with door openings (z0..z1, up to DH)
  const cuts = [RZ0, ...gaps.flatMap((g) => [g[2], g[1]]), HZ1];
  for (let i = 0; i < cuts.length; i += 2) { const a = cuts[i], b = cuts[i + 1]; plane(a - b, RH, HALLW, x, RH / 2, (a + b) / 2, 0, ry, AP); }
  for (const g of gaps) plane(g[2] - g[1], RH - DH, HALLW, x, (DH + RH) / 2, (g[1] + g[2]) / 2, 0, ry, AP);
}
sideWall(HX0, Math.PI / 2, [OPEN.kit, OPEN.clo]); sideWall(HX1, -Math.PI / 2, [OPEN.bath]);
panel(HX0, DX0, 0, RH, RZ0 - .001, Math.PI, HALLW); panel(DX1, HX1, 0, RH, RZ0 - .001, Math.PI, HALLW); panel(DX0, DX1, DH, RH, RZ0 - .001, Math.PI, HALLW);   // the living-room wall, seen from the hall
// the end wall with a small moonlit window
plane(HX1 - HX0, RH, HALLW, (HX0 + HX1) / 2, RH / 2, HZ1, 0, 0, AP);
const HWIN = plane(.7, .8, new THREE.MeshBasicMaterial({ map: nightSky, fog: false }), (HX0 + HX1) / 2, 1.65, HZ1 + .01, 0, 0, AP);
for (const [w, h, y, x] of [[.9, .08, 2.08, 0], [.9, .1, 1.22, 0], [.08, .86, 1.65, -.42], [.08, .86, 1.65, .42]]) bx(w, h, .1, 0xf4f0e6, (HX0 + HX1) / 2 + x, y, HZ1 + .04, AP);
// what is behind each opening: a little lit room (kitchen, bathroom) or a closet of coats
const ROOMLIT = {};
for (const [k, [x, z0, z1]] of Object.entries(OPEN)) {
  const s = x === HX0 ? -1 : 1, zc = (z0 + z1) / 2, depth = k === "clo" ? .7 : 1.6;
  const back = plane(z1 - z0 + .2, DH + .2, new THREE.MeshBasicMaterial({ color: k === "kit" ? 0xf2e2b8 : k === "bath" ? 0xd8e8f0 : 0x2a2a30 }), x + s * depth, DH / 2, zc, 0, -s * Math.PI / 2, AP);
  for (const zz of [z0 - .1, z1 + .1]) plane(depth, DH + .2, new THREE.MeshBasicMaterial({ color: k === "kit" ? 0xe0cfa0 : k === "bath" ? 0xc4d6e0 : 0x202026 }), x + s * depth / 2, DH / 2, zz, 0, zz < zc ? 0 : Math.PI, AP);
  plane(depth, z1 - z0 + .2, new THREE.MeshBasicMaterial({ color: 0x8a7a6a }), x + s * depth / 2, .002, zc, -Math.PI / 2, 0, AP);
  for (const zz of [z0 - .05, z1 + .05]) bx(.16, DH + .06, .1, 0xf4f0e6, x, (DH + .06) / 2, zz, AP);
  ROOMLIT[k] = back.material;
}
rb(.5, .9, .7, .05, 0xf4f4f0, HX0 - 1.2, .45, -4.0, AP); rb(.5, .05, .9, .02, 0xd8d0c0, HX0 - 1.2, .92, -4.3, AP);     // the kitchen counter
rb(.6, .5, .5, .1, 0xf4f8fa, HX1 + 1.25, .35, -5.8, AP);                                                               // the bathtub's end
for (let i = 0; i < 3; i++) rb(.12, .9, .5, .05, [0x5a3a4a, 0x3a4a5a, 0x6a5a3a][i], HX0 - .35, 1.4, -7.1 - i * .2, AP);   // coats in the closet


// ---------------------------------------------------------------- snow outside the window
const SN_N = 1400, SNPOS = new Float32Array(SN_N * 3);
const SNOWF = new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({ size: .06, map: flakeT, transparent: true, depthWrite: false, opacity: .9, color: 0xffffff }));
SNOWF.geometry.setAttribute("position", new THREE.BufferAttribute(SNPOS, 3)); SNOWF.frustumCulled = false; scene.add(SNOWF);
function snowfall(t) {
  SNOWF.visible = true;
  for (let i = 0; i < SN_N; i++) {
    const fx = RX0 - .25 - hash(i * 1.7) * 5 + Math.sin(t * .6 + i) * .2, fz = -2 + hash(i * 2.3) * 5 + Math.cos(t * .5 + i * .7) * .15;
    SNPOS[i * 3] = fx; SNPOS[i * 3 + 1] = 4 - ((t * (.4 + hash(i * 3.1) * .3) + hash(i * 4.7) * 5) % 5); SNPOS[i * 3 + 2] = fz;
  }
  SNOWF.geometry.attributes.position.needsUpdate = true;
}

// ---------------------------------------------------------------- Grandma's room (x 60): her armchair, a lamp, a little tree, photos, a snowy window
const GR = grp(WORLD, 60, 0, 0);
const flowerM = pm(0xffffff, { map: rep(flowerT, 2, 2), roughness: .85 });
plane(4, 4, pm(0xffffff, { map: rep(woodT7, 2, 2), roughness: .6 }), 0, 0, 0, -Math.PI / 2, 0, GR);
plane(4, 3, flowerM, 0, 1.5, -1.8, 0, 0, GR); plane(4, 3, flowerM, -1.8, 1.5, 0, 0, Math.PI / 2, GR); plane(4, 3, flowerM, 1.8, 1.5, 0, 0, -Math.PI / 2, GR);
plane(4, 4, pm(0xf0e8dc), 0, 2.8, 0, Math.PI / 2, 0, GR);
bx(4, .1, .04, 0xf4f0e6, 0, 1.0, -1.78, GR, false);
rb(1.2, .5, .9, .1, 0x8a2e3a, 0, .25, -.75, GR); rb(1.2, 1.0, .25, .12, 0x8a2e3a, 0, .95, -1.12, GR);           // the armchair
for (const s of [-1, 1]) rb(.22, .72, .9, .1, 0x7a2632, s * .6, .45, -.75, GR);
rb(.7, .5, .06, .04, 0xf4ece0, 0, 1.25, -.99, GR);                                                               // a doily on its back
rb(.45, .55, .45, .04, 0x7a5236, .95, .275, -.6, GR); const GLAMP = lampB(GR, .95, .55, -.6, 0xf8e8c8);
const GTREE = xmasTree(GR, -1.05, -1.15, .55, .7);
windowB(GR, 1.0, 1.65, -1.75, 0, .9, 1.0);
[[-.55, 1.85, 0], [-.05, 2.0, 1], [-1.3, 1.95, 2]].forEach(([x, y, k]) => { rb(.42, .34, .04, .02, 0x6a4a2a, x, y, -1.76, GR, false); plane(.36, .28, pm(0xffffff, { map: k === 1 ? famT : artT }), x, y, -1.735, 0, 0, GR); });
const GL1 = new THREE.PointLight(0xffc27a, 4.2, 4.5, 1.3); GL1.position.set(60.9, 1.35, -.3); scene.add(GL1);
const GL2 = new THREE.PointLight(0xffe6d0, 2.4, 4, 1.4); GL2.position.set(60.1, 1.7, 1.0); scene.add(GL2);

// ---------------------------------------------------------------- the video call: two more cameras, drawn onto the phone screen
const callRT = new THREE.WebGLRenderTarget(360, 744, { type: THREE.UnsignedByteType, samples: 2 });
const selfRT = new THREE.WebGLRenderTarget(360, 480, { type: THREE.UnsignedByteType, samples: 2 });
const callCam = new THREE.PerspectiveCamera(46, 360 / 744, .05, 40);
const selfCam = new THREE.PerspectiveCamera(64, 360 / 480, .05, 40);
const BOX0 = new THREE.Vector4(.6, .735, .94, .953);
const callU = { tMain: { value: callRT.texture }, tSelf: { value: selfRT.texture }, tUI: { value: null }, uBox: { value: BOX0.clone() }, uK: { value: 1.05 }, uStatic: { value: 0 }, uT: { value: 0 }, uLift: { value: 1.35 } };
const CALLM = new THREE.ShaderMaterial({
  uniforms: callU, vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
  fragmentShader: `uniform sampler2D tMain, tSelf, tUI; uniform vec4 uBox; uniform float uK, uStatic, uT, uLift; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    float rbox(vec2 p, vec2 c, vec2 hs, float r){ vec2 q = abs(p - c) - hs + r; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; }
    void main(){
      vec3 c = texture2D(tMain, vUv).rgb;
      vec2 S = vec2(.56, 1.16), bc = (uBox.xy + uBox.zw) * .5, bh = (uBox.zw - uBox.xy) * .5;
      float d = rbox(vUv * S, bc * S, bh * S, .028 * min(1., bh.x * 6.));
      vec2 su = (vUv - uBox.xy) / (uBox.zw - uBox.xy);
      float ab = (bh.x * S.x) / (bh.y * S.y), at = .75;
      if (ab < at) su.x = .5 + (su.x - .5) * ab / at; else su.y = .5 + (su.y - .5) * at / ab;
      su.x = 1. - su.x;
      vec3 s = pow(texture2D(tSelf, su).rgb * uLift, vec3(.92));
      float inB = 1. - smoothstep(-.0015, .0015, d), edge = (1. - smoothstep(0., .005, abs(d))) * step(bh.x, .45);
      c = mix(c, s, inB); c = mix(c, vec3(1.), edge * .75);
      float n = h(vUv * vec2(360., 744.) + floor(uT * 24.) * 7.1);
      c = mix(c, vec3(n) * .8 + vec3(.05, .08, .1), uStatic * step(.5, fract(vUv.y * 40. + uT * 9.) + .3));
      vec4 ui = texture2D(tUI, vUv); c = mix(c, ui.rgb, ui.a);
      gl_FragColor = vec4(c * uK, 1.);
    }`,
});
const PSCR = PHONE.children[1];
const callClock = (sec) => { const s = 754 + Math.floor(sec); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
function uiTex(clock) {
  return txt(`ui|${clock}`, 360, 744, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, 120); gr.addColorStop(0, "rgba(0,0,0,.55)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, 120);
    g.fillStyle = "#fff"; g.font = FONT(800, 30); g.textAlign = "left"; g.fillText("Grandma", 22, 52);
    g.fillStyle = "rgba(255,255,255,.8)"; g.font = FONT(700, 20); g.fillText(clock, 22, 80);
    const gb = g.createLinearGradient(0, h - 130, 0, h); gb.addColorStop(0, "rgba(0,0,0,0)"); gb.addColorStop(1, "rgba(0,0,0,.5)"); g.fillStyle = gb; g.fillRect(0, h - 130, w, 130);
    for (const [x, c] of [[90, "rgba(255,255,255,.28)"], [180, "#e5484d"], [270, "rgba(255,255,255,.28)"]]) { g.fillStyle = c; g.beginPath(); g.arc(x, h - 62, 30, 0, 7); g.fill(); }
    g.strokeStyle = "#fff"; g.lineWidth = 6; g.lineCap = "round"; g.beginPath(); g.moveTo(166, h - 58); g.quadraticCurveTo(180, h - 72, 194, h - 58); g.stroke();
    g.fillStyle = "#fff"; g.fillRect(84, h - 74, 12, 18); g.beginPath(); g.arc(90, h - 56, 9, 0, Math.PI); g.lineWidth = 3; g.strokeStyle = "#fff"; g.stroke();
    g.fillRect(256, h - 70, 20, 15); g.beginPath(); g.moveTo(276, h - 62); g.lineTo(286, h - 70); g.lineTo(286, h - 54); g.fill();
  });
}
function callScreen(t, o = {}) {        // put the call on the phone: Grandma big, me in the little box (o.box grows it)
  PSCR.material = CALLM; callU.uT.value = t; callU.uStatic.value = o.stat ?? 0; callU.uK.value = o.k ?? .78;
  callU.uBox.value.copy(o.box ?? BOX0); callU.tUI.value = uiTex(callClock(t));
}
const SELFL = new THREE.PointLight(0xeaf0ff, 0, 2.6, 1.6); scene.add(SELFL);
function renderCall(o = {}) {           // draw both ends of the call (call at the end of a shot, after posing)
  scene.updateMatrixWorld(true);
  const au = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false;
  const pv = PHONE.visible, hv = ME.head.visible, sv = SNOWF.visible;
  renderer.setRenderTarget(callRT); renderer.render(scene, callCam);
  if (o.self !== false) {
    PHONE.visible = false; ME.head.visible = true; ME.arm[0].visible = false; showB(TALL, o.tall !== false);
    const fk = fill.intensity; fill.intensity = 0;
    { const e = ME.head.getWorldPosition(new THREE.Vector3()); SELFL.position.set(lerp(e.x, selfCam.position.x, .6), e.y + .25, lerp(e.z, selfCam.position.z, .6)); SELFL.intensity = o.key ?? .8; }
    renderer.setRenderTarget(selfRT); renderer.render(scene, selfCam);
    showB(TALL, false); PHONE.visible = pv; ME.head.visible = hv; ME.arm[0].visible = true; fill.intensity = fk; SELFL.intensity = 0;
  }
  SNOWF.visible = sv;
  renderer.setRenderTarget(null); renderer.shadowMap.autoUpdate = au;
}

// ---------------------------------------------------------------- poses and helpers
const KX = .2, KZ = CZ - .02;                      // where I sit on the couch
const TALL_AT = [KX - .62, -2.32];                  // where he stands: right behind the couch, behind my shoulder
function povCam(eye, u, d, t, f0 = 47, f1 = 44) {     // my view of the phone: from just behind my (hidden) eyes
  PHONE.getWorldPosition(W3); const dx = W3.x - eye.x, dy = W3.y - eye.y, dz = W3.z - eye.z, L = Math.hypot(dx, dy, dz);
  const b0 = .16, b1 = .1, P = (b) => [eye.x - dx / L * b, eye.y - dy / L * b + .01, eye.z - dz / L * b];
  dolly([P(b0), [W3.x, W3.y, W3.z], f0], [P(b1), [W3.x, W3.y, W3.z], f1], u, d, t, .0012);
}
const headAt = (F) => { F.head.getWorldPosition(W3); return [W3.x, W3.y + .3 * F.sc, W3.z]; };
const _T = new THREE.Vector3(), _E = new THREE.Vector3(), _H = new THREE.Vector3();
function selfie(F, o = {}) {           // the phone up in one hand, at arm's length beside my face, screen to my face; returns the eye position
  F.base.updateMatrixWorld(true);
  const eye = F.head.localToWorld(_E.set(0, HH * .55, HD / 2 - .02)).clone();
  const k = o.arm ?? 0, A = F.arm[k], s = k ? -1 : 1;                 // the arm's direction in torso space: inward, a little up, forward
  const p = new THREE.Vector3(s * (o.ax ?? .42), o.ay ?? .16, o.az ?? .9).normalize();
  A.rotation.set(-Math.atan2(p.z, -p.y), 0, Math.asin(clamp(p.x, -1, 1)));
  A.updateMatrixWorld(true);
  const sh = A.localToWorld(new THREE.Vector3(0, 0, 0)), hand = A.localToWorld(_H.set(0, -.6, .02)).clone(), dir = hand.clone().sub(sh).normalize();
  PHONE.visible = true; PHONE.scale.setScalar(.3);
  PHONE.position.copy(hand).addScaledVector(dir, o.reach ?? .14); PHONE.position.y += .19;
  PHONE.lookAt(eye); PHONE.rotateZ(o.roll ?? 0);
  PHONE.updateMatrixWorld(true);
  // the front camera, at the top of the phone, looking back at me (and whatever is behind me)
  // (placed as if the arm were longer: the blocks' heads are big, a real phone would sit this far in their scale)
  const fy = F.base.rotation.y + F.torso.rotation.y, fx = Math.sin(fy), fz = Math.cos(fy);
  const D = o.far ?? 1.75, S = o.side ?? .15;
  selfCam.position.set(eye.x + fx * D + fz * S, eye.y + (o.up ?? .22), eye.z + fz * D - fx * S);
  selfCam.lookAt(eye.x + (o.sx ?? -.36) - fx * .5, eye.y + (o.sy ?? .3), eye.z + (o.sz ?? 0) - fz * .5); selfCam.fov = o.sfov ?? 68; selfCam.updateProjectionMatrix();
  return eye;
}
function glowOnFace(k = 1) {             // the screen's light on my face
  PHONE.getWorldPosition(W3); const e = ME.head.getWorldPosition(new THREE.Vector3());
  pl(PL[0], lerp(W3.x, e.x, .55), lerp(W3.y, e.y, .5) + .1, lerp(W3.z, e.z, .55), .75 * k, 0xd8e4ff, 1.3);
}
function onCouch(t, o = {}) {            // me on the couch, holding the call up
  showB(ME, true);
  const br = Math.sin(t * 2.1 + ME.seed) * .5 + .5;
  sitS(ME, KX, KZ, o.ry ?? 0, SEAT, { lean: o.lean ?? -.06, hy: o.hy ?? 0, hp: o.hp ?? .1, a: [[.35, .08], [.45 + br * .02, .1]] });
  ME.torso.rotation.y = o.tw ?? 0;
  ME.body.position.y = br * .008;
}
function sitS(F, x, z, ry, seat, o = {}) {   // sitting on a seat of height `seat`, legs straight out (scale-aware sitB)
  applyB(F, poseB({ x, z, ry, y: seat + (.22 - LEG) * F.sc, abs: true, lean: o.lean ?? -.05, hy: o.hy ?? 0, hp: o.hp ?? 0, a: o.a ?? [[.5, .06], [.5, .06]], l: [Math.PI / 2, Math.PI / 2] }));
}
const sinceFx = (u, d, len) => u - (d - .14 - len);           // seconds since an fx line (ending .14 s before the cut) began
const talking = (u, d, len) => { const s = sinceFx(u, d, len); return s > 0 && s < len; };
function granSit(t, o = {}) {           // Grandma in her armchair, facing her tablet
  showB(GRAN, true);
  const lean = o.lean ?? 0;
  sitS(GRAN, 60, -.62 + lean * .25, 0, .5, { lean: lean * .55, hy: o.hy ?? 0, hp: (o.hp ?? .05) - lean * .3, a: o.a ?? [[.5, .06], [.5, .06]] });
  GRAN.head.rotation.z = o.hr ?? 0;
  faceB(GRAN, o.face ?? { e: "happy", b: "n", m: "smile" });
  GLAMP.userData.shade.material.emissiveIntensity = 1.2;
  GTREE.bulbs.forEach((b, i) => (b.material.emissiveIntensity = 1.4 + 1.1 * (Math.sin(t * (1.2 + hash(i) * 1.6) + i * 2.1) * .5 + .5)));
  callCam.position.set(60 + (o.cx ?? 0), 1.88 + (o.cy ?? 0), 1.95 - (o.push ?? 0) * 3); callCam.lookAt(60 + (o.cx ?? 0) * .5, 1.66 + (o.ty ?? 0), -.6); callCam.fov = o.fov ?? 48; callCam.updateProjectionMatrix();
}
function twinkle(t, k = 1) {
  TREE7.bulbs.forEach((b, i) => (b.material.emissiveIntensity = k * (1.4 + 1.2 * (Math.sin(t * (1.3 + hash(i) * 1.8) + i * 2.1) * .5 + .5)))); TREE7.star.material.emissiveIntensity = 2.4 * k;
  FAIRY.forEach((b, i) => (b.material.emissiveIntensity = k * (1.6 + .6 * Math.sin(t * 1.1 + i * .9))));
  FLAME.scale.set(1, 1.8 + .25 * Math.sin(t * 13) * Math.sin(t * 7.3), 1);
}
function cosy(t, k = 1, o = {}) {        // the living room at night: tree, lamp, fairy lights, candle, the window
  twinkle(t, k);
  const w = .9 + .1 * Math.sin(t * 2.3);
  LAMP7.userData.shade.material.emissiveIntensity = 1.2 * (o.lamp ?? k);
  pl(poolL[0], -2.6, 1.4, -1.2, 3.2 * k * w, 0xffb060, 6);            // the tree
  pl(poolL[1], -2.0, 1.0, -1.35, 2.2 * (o.lamp ?? k), 0xffc890, 4.5);  // the lamp
  pl(poolL[2], -.3, 2.4, -2.2, 1.3 * k, 0xffd8a0, 4.2);               // the fairy lights over the couch
  pl(PL[1], RX0 + .4, 1.7, .6, 1.0, 0x8ea8ff, 4);                     // moonlight at the window
}
function hallLight(k = 1) { pl(PL[2], (HX0 + HX1) / 2, 1.8, HZ1 + .6, 1.6 * k, 0x8ea8ff, 5); }

// ---------------------------------------------------------------- looks
Object.assign(LOOKS, {
  apt: { fog: [0x0b0a10, 9, 30], sky: null, hemi: [0x8a7aa8, 0x1a1418, .42], sun: [0x9ab0ff, .25, [-.5, .8, .4]], g: { uSat: 1.0, uWarm: .08, uVig: .45, uGrain: .045, uCon: .06 }, bloom: .7, bth: .72 },
  apt2: { fog: [0x08080e, 8, 26], sky: null, hemi: [0x6a6a98, 0x101016, .32], sun: [0x9ab0ff, .2, [-.5, .8, .4]], g: { uSat: .94, uCool: .06, uVig: .52, uGrain: .05, uCon: .08 }, bloom: .7, bth: .72 },
  hallD: { fog: [0x06070c, 8, 22], sky: null, hemi: [0x5a6aa0, 0x0a0a10, .3], sun: [0x8ea8ff, .1, [0, 1, 0]], g: { uSat: .92, uCool: .1, uVig: .55, uGrain: .055, uCon: .08 }, bloom: .65, bth: .72 },
});

// ---------------------------------------------------------------- state between shots
function RESET() {
  baseReset();
  PSCR.material = phoneScr; SELFL.intensity = 0; ME.head.visible = true; SNOWF.visible = false; showB(TALL, false); 
  for (const k in ROOMLIT) ROOMLIT[k].color.setScalar(k === "clo" ? .03 : .06);
  LAMP7.userData.shade.material.emissiveIntensity = 0; GLAMP.userData.shade.material.emissiveIntensity = 0;
  // his pose (only ever drawn into the front camera): standing right behind the couch, facing my back
  applyB(TALL, poseB({ x: TALL_AT[0], z: TALL_AT[1], ry: .15, a: [[.05, .05], [.05, .05]] }));
}
function granFace(u, d, len, base, talk) { return talking(u, d, len) ? { ...talk, talk: true } : base; }

// ---------------------------------------------------------------- the shots
const SHOTS = {
  call(u, d, t) {                    // Grandma on the phone, me on the couch, the tree twinkling, the dark gap behind the couch
    look("apt"); cosy(t); snowfall(t);
    onCouch(t, { hp: .14 }); faceB(ME, { e: "happy", b: "n", m: "grin" });
    selfie(ME, {}); glowOnFace(.8); callScreen(t);
    granSit(t, { face: { e: "open", b: "up", m: "talk", talk: true } });
    const h = headAt(ME);
    dolly([[h[0] + 1.35, h[1] + .1, h[2] + 3.6], [h[0] - .3, h[1] - .38, h[2] - .2], 42], [[h[0] + 1.15, h[1] + .08, h[2] + 3.2], [h[0] - .3, h[1] - .38, h[2] - .2], 40], u, d, t, .002);
    faceLight(ME, 1.4, [0, 1.0, 1.4]);
    renderCall();
  },
  alone(u, d, t) {                   // I live alone: the whole apartment from up in the corner, one of me, one mug
    look("apt"); cosy(t); snowfall(t);
    onCouch(t, { hp: .14 }); faceB(ME, { e: "open", b: "n", m: "smile" });
    selfie(ME, {}); glowOnFace(.8); callScreen(t);
    granSit(t, { face: { e: "happy", b: "n", m: "smile" } });
    dolly([[3.0, 2.75, 3.0], [-.75, .62, -1.3], 56], [[2.95, 2.72, 2.85], [-.75, .62, -1.3], 54], u, d, t, .0015);
    renderCall();
  },
  tree(u, d, t) {                    // Christmas Eve, my first in my own place: from beside the tree, I hold her up to see it
    look("apt"); cosy(t); snowfall(t);
    const k = ss(u, .4, 1.6);
    onCouch(t, { hp: .1, hy: -.5 * k, tw: -.25 * k }); faceB(ME, { e: u > 1.6 ? "happy" : "open", b: "up", m: "grin" });
    selfie(ME, { ax: lerp(.42, -.3, k), ay: lerp(.16, .3, k), az: .9 }); glowOnFace(.6 * (1 - k));
    PHONE.rotateY(Math.PI * k * .85);                                      // turned round, the back camera to the tree
    callScreen(t); granSit(t, { face: { e: "happy", b: "up", m: "grin" } });
    const h = headAt(ME);
    { const q = ss(u, 1.5, 2.5), A = [[-1.15, 1.6, 1.15], [-2.8, 1.45, -1.9]], B = [[-1.7, 1.75, 2.1], [h[0] - .55, h[1] - .35, h[2]]];
      setCam(mix3(A[0], B[0], q), mix3(A[1], B[1], q), 46 - u * .4, t, .002); }
    faceLight(ME, 1.3, [0, 1.0, 1.2]);
    renderCall();
  },
  lean(u, d, t) {                    // she leaned right up to her screen: the phone in my hand, seen from my eyes
    look("apt"); cosy(t);
    onCouch(t, { hp: .14 }); faceB(ME, { e: "open", b: "n", m: "smile" });
    const eye = selfie(ME, {}); glowOnFace(1);
    const L = 2.105, lean = ss(u, .5, 1.9);
    granSit(t, { lean, hp: .1, face: granFace(u, d, L, lean > .5 ? { e: "half", b: "up", m: "flat", look: 1 } : { e: "happy", b: "n", m: "smile" }, { e: "open", b: "up", m: "smile", look: 1 }),
      push: lean * .1, ty: -lean * .08 });
    callScreen(t);
    ME.head.visible = false; povCam(eye, u, d, t);
    renderCall();
  },
  turn(u, d, t) {                    // I turned around: we are right behind the couch, where he stands; I look straight at us, and see nobody
    look("apt"); cosy(t);
    const k = ss(u, .15, .85);
    onCouch(t, { hp: .05 - .25 * k, hy: 1.0 * k, tw: .85 * k, lean: -.06 + .06 * k }); faceB(ME, { e: "wide", b: "worry", m: k > .5 ? "o" : "flat", noBlink: true });
    selfie(ME, { ay: -.2, az: .8 }); glowOnFace(.4); callScreen(t); granSit(t, { face: { e: "open", b: "up", m: "flat" } });
    const h = headAt(ME);
    dolly([[1.3, 2.05, -2.45], [h[0] - .1, h[1] - .18, h[2]], 56], [[1.25, 2.03, -2.4], [h[0] - .1, h[1] - .18, h[2]], 54], u, d, t, .003);
    faceLight(ME, 1.2, [0, .8, .9]);
    renderCall();
  },
  hall(u, d, t) {                    // just my tree, and the dark hallway: what I saw over the couch
    look("apt2"); cosy(t, .9); hallLight(.8);
    dolly([[1.8, 1.8, -1.45], [(DX0 + DX1) / 2, 1.3, -6.5], 46], [[1.82, 1.8, -1.7], [(DX0 + DX1) / 2, 1.3, -6.5], 42], u, d, t, .002);
  },
  past(u, d, t) {                    // she kept looking past me; "he's smiling": then his view, from right behind the couch
    look("apt"); cosy(t, .95);
    onCouch(t, { hp: .14 }); faceB(ME, { e: "open", b: "worry", m: "flat" });
    const eye = selfie(ME, {}); glowOnFace(1);
    const L = 2.565, wave = talking(u, d, L) ? ss(sinceFx(u, d, L), 1.2, 1.6) : 0;
    granSit(t, { lean: .3, hp: .05, hy: .12, face: granFace(u, d, L, { e: "open", b: "worry", m: "flat", look: 1 }, { e: "happy", b: "up", m: "smile", look: 1 }),
      a: [[.5, .06], [.5 + 1.6 * wave, .06 + .2 * wave]], push: .1, cx: -.04, ty: .05 });
    callScreen(t);
    if (u < d - 1.55) {
      ME.head.visible = false; povCam(eye, u, d - 1.55, t);
    } else {                         // his eye height, right behind me, looking down over my shoulder at the call
      const h = headAt(ME); PHONE.getWorldPosition(W3);
      const v = u - (d - 1.55);
      setCam([TALL_AT[0] - .1, 2.72 - v * .05, TALL_AT[1] + .02 + v * .06], [W3.x, W3.y - .05, W3.z], 46, t, .004);
      pl(PL[2], -.2, 2.5, -1.9, 1.1, 0xffe0c0, 3);
    }
    renderCall();
  },
  walk(u, d, t) {                    // through every room, the call held out in front of me: all empty
    look("hallD"); hallLight(1); twinkle(t, .8);
    const lit = (k, a) => { const on = ss(u, a, a + .15); ROOMLIT[k].color.setScalar(.06 + .94 * on); return on; };
    const z0 = RZ0 - .2, z1 = -5.5, k = ss(u, .1, d - .6);
    const kitOn = lit("kit", 1.0), bathOn = lit("bath", 2.15), cloOn = ss(u, 2.9, 3.4); 
    showB(ME, true);
    const look1 = bump(u, .9, 1.9, .25) * -.9 + bump(u, 2.0, 2.9, .25) * .9 + bump(u, 3.0, 3.9, .25) * -.9;
    walkTo(ME, [[(HX0 + HX1) / 2 + .1, z0], [(HX0 + HX1) / 2 + .05, z1]], k, t, { amp: .32, hy: look1 });
    faceB(ME, { e: "open", b: "worry", m: "flat", look: look1 > .3 ? -1 : look1 < -.3 ? 1 : 0 });
    ME.base.updateMatrixWorld(true);
    { const A = ME.arm[0]; A.rotation.set(-1.35, 0, -.25); A.updateMatrixWorld(true); const hp = A.localToWorld(new THREE.Vector3(0, -.62, .02)); PHONE.visible = true; PHONE.scale.setScalar(.3); PHONE.position.copy(hp); PHONE.position.y += .1; PHONE.rotation.set(0, ME.base.rotation.y + Math.PI, 0); }
    callScreen(t); granSit(t, { lean: .2, face: { e: "open", b: "worry", m: "flat" } });
    pl(PL[0], HX0 - .5, 1.5, -4.3, 2.2 * kitOn, 0xffe0a8, 3.4); pl(PL[1], HX1 + .5, 1.5, -5.8, 2.2 * bathOn, 0xe0f0ff, 3.4);
    const h = headAt(ME);
    setCam([(HX0 + HX1) / 2 - .1, 1.85, -8.6 + .15 * sm(clamp(u / d))], [h[0], h[1] - .45, h[2]], 50, t, .003);
    faceLight(ME, 1.2, [0, .8, 1.3]);
    renderCall({ self: false });
  },
  follow(u, d, t) {                  // "he's following you": his view again, behind me and above me, down the hall
    look("hallD"); hallLight(1); twinkle(t, .8);
    ROOMLIT.kit.color.setScalar(1); ROOMLIT.bath.color.setScalar(1); 
    showB(ME, true);
    const k = ss(u, 0, d - 1.3) * .5;
    const p = walkTo(ME, [[(HX0 + HX1) / 2, -6.6], [(HX0 + HX1) / 2 - .05, -3.4]], k, t, { amp: .3 });
    faceB(ME, { e: "open", b: "worry", m: "flat" });
    const eye = selfie(ME, {}); callScreen(t); glowOnFace(.9);
    granSit(t, { lean: .45, hp: .15, face: talking(u, d, 1.76) ? { e: "wide", b: "worry", m: "talk", talk: true, look: 1 } : { e: "wide", b: "worry", m: "flat", look: 1 }, push: .2, ty: .08 });
    pl(PL[0], HX0 - .5, 1.5, -4.3, 2.0, 0xffe0a8, 3.4); pl(PL[1], HX1 + .5, 1.5, -5.8, 1.8, 0xe0f0ff, 3.4);
    PHONE.getWorldPosition(W3);
    { const ry = ME.base.rotation.y, fx = Math.sin(ry), fz = Math.cos(ry);
      setCam([p.x - fx * 1.6 - fz * .55, 2.75, p.z - fz * 1.6 + fx * .55], [p.x + fx * 1.4 - fz * .15, 1.3, p.z + fz * 1.4 + fx * .15], 56, t, .005); }
    pl(PL[2], p.x - .3, 2.6, p.z - 1.2, 1.2, 0xffe0c0, 3);
    { const ry = ME.base.rotation.y; applyB(TALL, poseB({ x: p.x - Math.sin(ry) * 1.05 + .15, z: p.z - Math.cos(ry) * 1.05, ry, lean: .12, a: [[.05, .05], [.05, .05]] })); }
    renderCall();
  },
  glitch(u, d, t) {                  // I said it was a glitch: back on the couch, a smile that isn't working
    look("apt"); cosy(t, .9);
    onCouch(t, { hp: .08 }); faceB(ME, { e: "open", b: "worry", m: "wavy" });
    selfie(ME, {});
    const st = bump(u, .35, 1.4, .1) * (.6 + .4 * hash(Math.floor(t * 24)));
    glowOnFace(1 - .5 * st); callScreen(t, { stat: st }); granSit(t, { face: { e: "open", b: "worry", m: "flat" } });
    const h = headAt(ME);
    dolly([[h[0] + .6, h[1] + .08, h[2] + 2.9], [h[0] - .2, h[1] - .2, h[2]], 40], [[h[0] + .5, h[1] + .06, h[2] + 2.55], [h[0] - .2, h[1] - .2, h[2]], 38], u, d, t, .002);
    faceLight(ME, 1.5, [0, 1.0, 1.3]);
    renderCall();
  },
  roommate(u, d, t) {                // she laughed: he's in every call. "I thought he was your roommate!"
    look("apt"); cosy(t, .9);
    onCouch(t, { hp: .14 }); faceB(ME, { e: "open", b: "worry", m: "flat" });
    const eye = selfie(ME, {}); glowOnFace(1);
    const L = 1.885, laugh = Math.sin(u * 9) * .5 + .5;
    const wave = talking(u, d, L) ? ss(sinceFx(u, d, L), .3, .7) : 0;
    granSit(t, { lean: .1, hp: -.05 + .06 * laugh * (u < 2.2 ? 1 : 0), face: talking(u, d, L) ? { e: "happy", b: "up", m: "talk", talk: true, look: 1 } : { e: "happy", b: "up", m: "grin" },
      a: [[.5, .06], [.5 + 1.7 * wave, .1 + .15 * wave]], push: .05 });
    callScreen(t);
    ME.head.visible = false; povCam(eye, u, d, t);
    renderCall();
  },
  self(u, d, t) {                    // the little box in the corner, the one that shows me: it grows; he bends down into it
    look("apt2"); cosy(t, .85);
    onCouch(t, { hp: .14 }); faceB(ME, { e: "wide", b: "worry", m: "o", noBlink: true });
    const eye = selfie(ME, {}); glowOnFace(1.1);
    granSit(t, { face: { e: "happy", b: "n", m: "smile" } });
    const g = ss(u, .6, 2.1), box = new THREE.Vector4(lerp(BOX0.x, 0, g), lerp(BOX0.y, 0, g), lerp(BOX0.z, 1, g), lerp(BOX0.w, 1, g));
    callScreen(t, { box });
    const bend = ss(u, 2.6, 4.6);
    applyB(TALL, poseB({ x: TALL_AT[0], z: TALL_AT[1], ry: .15 + .25 * bend, lean: .62 * bend, hp: .2 * bend, hr: .25 * bend, a: [[.05 + .15 * bend, .05], [.05, .05]] }));
    ME.head.visible = false; PHONE.getWorldPosition(W3);
    const p0 = PHONE.localToWorld(new THREE.Vector3(.151, .4, .041)), p1 = PHONE.localToWorld(new THREE.Vector3(0, 0, .041));
    const c = mix3(p0.toArray(), p1.toArray(), g);
    { const dx = W3.x - eye.x, dy = W3.y - eye.y, dz = W3.z - eye.z, L = Math.hypot(dx, dy, dz), P = (b) => [eye.x - dx / L * b, eye.y - dy / L * b + .01, eye.z - dz / L * b];
      const k = ss(u, 0, 2.4); setCam(mix3(P(.1), P(.02), k), c, lerp(44, 40, k), t, .0012); }
    renderCall();
  },
  end(u, d, t) {                     // would you turn around? me, frozen on the couch; behind me, the dark
    look("apt2"); cosy(t, .8, { lamp: .8 * flick(t, 5, .5) });
    onCouch(t, { hp: .12 }); faceB(ME, { e: "wide", b: "worry", m: "flat", noBlink: true });
    selfie(ME, {}); glowOnFace(1.1); callScreen(t, { box: new THREE.Vector4(0, 0, 1, 1) });
    granSit(t, {});
    applyB(TALL, poseB({ x: TALL_AT[0], z: TALL_AT[1], ry: .4, lean: .62, hp: .2, hr: .25, a: [[.2, .05], [.05, .05]] }));
    const h = headAt(ME);
    dolly([[h[0] + .15, h[1] + .1, h[2] + 3.8], [h[0] + .05, h[1] - .25, h[2] - .5], 40], [[h[0] + .12, h[1] + .08, h[2] + 3.3], [h[0] + .05, h[1] - .25, h[2] - .5], 38], u, d, t, .002);
    faceLight(ME, 1.3, [0, 1.0, 1.4]);
    renderCall();
  },
};
function TEXTURES(T) {}
