// ================================================================ BLOCK STORY 09: The Christmas Card
// Our living room, at the origin (x -4..4, z -3.5..3.5, ceiling 3.2). The couch stands against the back wall
// (x -2.15..0.35, seat top .59) under a snowy window, the tree in the back-right (2.1, -2.6) with my paper star on top,
// the fireplace in the left wall, the TV on the front wall. The card's photo is a second camera's view of this same
// room (from just in front of the TV, where a person would stand to take it): the Millers posing in front of the tree,
// lit by the flash, and behind them, dim, on our couch under our blanket, the three of us asleep.
// Whoever took it is never seen: only the spot where they stood, and at the very end, a flash.

// ---------------------------------------------------------------- people
const ME = makeBlock({ top: 0x3f8a5a, pants: 0x3a4a6a, shoe: 0xeeeae2, skin: 0xc68e62, hair: "short", hairC: 0x2a1a10, seed: 91, scale: .82, hood: true });
const DAD = makeBlock({ top: 0x8a3a3a, stripe: 0xe8dcc8, pants: 0x3a3a4a, shoe: 0x4a3a30, skin: 0xc68e62, hair: "short", hairC: 0x241810, seed: 93 });
const MOM = makeBlock({ top: 0xe8d8b8, pants: 0x5a4a6a, shoe: 0x6a4a4a, skin: 0xc68e62, hair: "long", hairC: 0x2a1a10, seed: 95 });
// the Millers, in matching sweaters
const MILL = [
  makeBlock({ top: 0xc8303a, stripe: 0xf4f0e6, pants: 0x2e3a5a, shoe: 0x3a2a22, skin: 0xf0c49a, hair: "short", hairC: 0x8a5a2a, seed: 101 }),
  makeBlock({ top: 0xc8303a, stripe: 0xf4f0e6, pants: 0x2e3a5a, shoe: 0x3a2a22, skin: 0xf0c49a, hair: "bun", hairC: 0xc89a5a, seed: 103 }),
  makeBlock({ top: 0xc8303a, stripe: 0xf4f0e6, pants: 0x2e3a5a, shoe: 0xf2f2f6, skin: 0xf0c49a, hair: "long", hairC: 0xc89a5a, seed: 105, scale: .78 }),
  makeBlock({ top: 0xc8303a, stripe: 0xf4f0e6, pants: 0x2e3a5a, shoe: 0xf2f2f6, skin: 0xf0c49a, hair: "short", hairC: 0x8a5a2a, seed: 107, scale: .72 }),
];
for (const F of MILL) for (const [x, y] of [[-.24, .66], [.22, .7], [0, .2]]) rb(.09, .09, .02, .02, 0xf4f0e6, x, y, TD / 2 + .01, F.torso, false);   // snowflakes

// ---------------------------------------------------------------- textures
const woodT9 = pix(256, 256, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = ["#8a5a38", "#82543a", "#92623e", "#875a3a"][i % 4]; g.fillRect(0, i * 32, w, 32); g.fillStyle = "rgba(0,0,0,.2)"; g.fillRect(0, i * 32 + 30, w, 2); g.fillRect(((i * 97) % 200) + 20, i * 32, 2, 32); } });
const wallT9 = pix(256, 256, (g, w, h) => { g.fillStyle = "#3e5a48"; g.fillRect(0, 0, w, h); g.fillStyle = "#466452"; for (let x = 0; x < w; x += 32) g.fillRect(x, 0, 16, h);
  g.fillStyle = "#c8a45a"; for (let x = 8; x < w; x += 32) for (let y = 14; y < h; y += 40) { g.beginPath(); g.arc(x + ((y / 40 | 0) % 2) * 16, y, 2.4, 0, 7); g.fill(); } });
const rugT9 = pix(256, 256, (g, w, h) => { g.fillStyle = "#7a2a2a"; g.fillRect(0, 0, w, h); g.strokeStyle = "#e8c87a"; g.lineWidth = 8; g.strokeRect(12, 12, w - 24, h - 24); g.strokeStyle = "#2e4a3a"; g.lineWidth = 12; g.strokeRect(34, 34, w - 68, h - 68);
  g.fillStyle = "#e8c87a"; for (let k = 0; k < 6; k++) { g.beginPath(); g.arc(128, 128, 14 + k * 12, 0, 7); g.lineWidth = 3; g.strokeStyle = k % 2 ? "#e8c87a" : "#2e4a3a"; g.stroke(); } });
const plaidT = pix(256, 256, (g, w, h) => {          // our blanket: red tartan, green and cream lines
  g.fillStyle = "#b8303a"; g.fillRect(0, 0, w, h);
  g.globalAlpha = .55; g.fillStyle = "#1f4a32"; for (let i = 0; i < 4; i++) { g.fillRect(i * 64 + 8, 0, 22, h); g.fillRect(0, i * 64 + 8, w, 22); }
  g.globalAlpha = .7; g.fillStyle = "#f2e6c8"; for (let i = 0; i < 4; i++) { g.fillRect(i * 64 + 44, 0, 4, h); g.fillRect(0, i * 64 + 44, w, 4); }
  g.globalAlpha = 1;
});
const starT = pix(256, 256, (g, w, h) => {           // my paper star: yellow card, a marker outline, glitter, my scribbles
  g.fillStyle = "#f4c83a"; g.fillRect(0, 0, w, h);
  for (let k = 0; k < 140; k++) { g.fillStyle = ["#fff2a8", "#e8a82a", "#ffffff"][k % 3]; g.fillRect(hash(k * 3) * w, hash(k * 7) * h, 3, 3); }
  g.strokeStyle = "#d07a1a"; g.lineWidth = 6; g.beginPath(); for (let i = 0; i < 20; i++) { const a = i * .31 + .2, r = 40 + 8 * Math.sin(i * 2.3); g.lineTo(128 + Math.cos(a) * r, 128 + Math.sin(a) * r); } g.stroke();
});
const movieT = pix(256, 160, (g, w, h) => {          // on the TV: a snowy cabin at night, a Christmas movie
  const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#14204a"); gr.addColorStop(1, "#4a5a9a"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.fillStyle = "#e8eef8"; g.fillRect(0, h - 40, w, 40); g.fillStyle = "#5a3a2a"; g.fillRect(90, 70, 80, 52); g.fillStyle = "#3a2a2a"; g.beginPath(); g.moveTo(80, 72); g.lineTo(130, 40); g.lineTo(180, 72); g.fill();
  g.fillStyle = "#ffd27a"; g.fillRect(104, 86, 18, 16); g.fillRect(140, 86, 18, 16); g.fillStyle = "#1f4a32"; for (const x of [30, 52, 210, 232]) { g.beginPath(); g.moveTo(x, 122); g.lineTo(x + 12, 80); g.lineTo(x + 24, 122); g.fill(); }
  for (let k = 0; k < 40; k++) { g.fillStyle = "#fff"; g.fillRect(hash(k) * w, hash(k * 5) * h * .8, 2, 2); }
});
const frameArt = (c1, c2) => pix(128, 96, (g, w, h) => { g.fillStyle = c1; g.fillRect(0, 0, w, h); g.fillStyle = c2; g.beginPath(); g.moveTo(0, h); g.lineTo(40, 40); g.lineTo(70, 70); g.lineTo(95, 30); g.lineTo(w, h); g.fill(); g.fillStyle = "#fff6dc"; g.beginPath(); g.arc(98, 22, 9, 0, 7); g.fill(); });

// ---------------------------------------------------------------- the room
const LR = grp(WORLD);
const RX0 = -4, RX1 = 4, RZ0 = -3.5, RZ1 = 3.5, RH = 3.2;
const wallM9 = pm(0xffffff, { map: rep(wallT9, 3, 2), roughness: .85 });
plane(RX1 - RX0, RZ1 - RZ0, pm(0xffffff, { map: rep(woodT9, 4, 4), roughness: .55 }), 0, 0, 0, -Math.PI / 2, 0, LR);
plane(3.6, 2.4, pm(0xffffff, { map: rugT9, roughness: .95 }), -.4, .005, -.8, -Math.PI / 2, 0, LR);
plane(RX1 - RX0, RZ1 - RZ0, pm(0xe6ddd0), 0, RH, 0, Math.PI / 2, 0, LR);
plane(RX1 - RX0, RH, wallM9, 0, RH / 2, RZ0, 0, 0, LR); plane(RX1 - RX0, RH, wallM9, 0, RH / 2, RZ1, 0, Math.PI, LR);
plane(RZ1 - RZ0, RH, wallM9, RX0, RH / 2, 0, 0, Math.PI / 2, LR); plane(RZ1 - RZ0, RH, wallM9, RX1, RH / 2, 0, 0, -Math.PI / 2, LR);
bx(RX1 - RX0, .14, .04, 0xf1ece0, 0, .07, RZ0 + .02, LR, false); bx(.04, .14, RZ1 - RZ0, 0xf1ece0, RX0 + .02, .07, 0, LR, false); bx(.04, .14, RZ1 - RZ0, 0xf1ece0, RX1 - .02, .07, 0, LR, false);
bx(RX1 - RX0, .08, .05, 0xf1ece0, 0, 2.6, RZ0 + .03, LR, false);                    // a picture rail
// the window over the couch, a string of warm lights around it
const WCX9 = -.9, WCY9 = 2.05;
windowB(LR, WCX9, WCY9, RZ0 + .06, 0, 1.5, .9);
const WBULB = [];
for (let i = 0; i < 15; i++) { const f = i / 14, x = WCX9 - .9 + f * 1.8, y = WCY9 + .56 + Math.sin(f * Math.PI) * .06; const b = new THREE.Mesh(GEO.ico1 ??= new THREE.IcosahedronGeometry(1, 1), em(0xffd8a0, 2.2)); b.scale.setScalar(.035); b.position.set(x, y, RZ0 + .16); LR.add(b); WBULB.push(b); }
// the couch (seat top .59), cushions, two pillows
const CX = -.9, CZ = -2.85, couchC = 0x2f4a6a, cushC = 0x3a5a7e;
rb(2.5, .45, 1.0, .08, couchC, CX, .225, CZ, LR); rb(2.5, .66, .3, .1, couchC, CX, .78, -3.3, LR);
for (const s of [-1, 1]) rb(.28, .72, 1.02, .1, couchC, CX + s * 1.39, .36, CZ, LR);
for (let i = -1; i <= 1; i++) { rb(.8, .15, .84, .06, cushC, CX + i * .81, .52, CZ + .04, LR); rb(.78, .5, .2, .08, cushC, CX + i * .81, .86, -3.08, LR); }
{ const p1 = rb(.42, .42, .14, .1, 0xd0a04a, CX - 1.0, .78, -2.92, LR); p1.rotation.set(-.25, .3, .12); const p2 = rb(.42, .42, .14, .1, 0xf2e6c8, CX + 1.02, .78, -2.92, LR); p2.rotation.set(-.25, -.3, -.12); }
// the blanket: folded on the arm in the day, over our knees at night
const plaidM = pm(0xffffff, { map: rep(plaidT, 2, 1), roughness: .95 });
const BLANK_F = rb(.36, .14, .7, .06, plaidM, CX + 1.4, .79, CZ + .05, LR);
const BLANK = grp(LR); BLANK.visible = false;
{ rb(2.3, .07, .95, .035, plaidM, CX, 1.0, -2.6, BLANK); const dr = rb(2.3, .62, .07, .035, plaidM, CX, .7, -2.12, BLANK); dr.rotation.x = .08;
  for (const x of [-.75, 0, .72]) rb(.5, .1, .5, .05, plaidM, CX + x, 1.04, -2.85, BLANK); }
// the lamp on the side table, the tree, the presents
rb(.55, .6, .5, .04, 0x6a4026, .75, .3, -3.05, LR); const LAMP9 = lampB(LR, .75, .6, -3.05);
function xmasTree9(parent, x, z, s) {
  const T = grp(parent, x, 0, z); T.scale.setScalar(s);
  cyl(.3, .36, .3, pm(0xa83a3a), 0, .15, 0, 12, T); cyl(.1, .1, .45, pm(0x5a3a22), 0, .5, 0, 8, T);
  const tiers = [[1.0, 1.1, .55], [.82, 1.0, 1.15], [.62, .85, 1.7], [.42, .7, 2.15]];
  const needle = pm(0x1f5a34, { roughness: .9, flatShading: true });
  tiers.forEach(([r, h, y]) => { const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 9), needle); c.position.y = y + h / 2; c.castShadow = true; T.add(c); });
  const bulbs = [], C = [0xff4a4a, 0xffc040, 0x40d070, 0x4a9aff, 0xfff0d0];
  tiers.forEach(([r, h, y], ti) => { const n = 13 - ti * 2; for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2 + ti * .7, f = .25 + .5 * hash(i * 3 + ti * 11), rr = r * (1 - f) + .03;
    const m = new THREE.Mesh(GEO.ico1, em(C[(i + ti) % 5], 2.2)); m.scale.setScalar(.042);
    m.position.set(Math.cos(a) * rr, y + f * h, Math.sin(a) * rr); T.add(m); bulbs.push(m);
  } });
  for (let i = 0; i < 8; i++) { const a = i * 1.3, b = new THREE.Mesh(GEO.orn ??= new THREE.SphereGeometry(.06, 10, 8), pm([0xd03a3a, 0xe0b040, 0xf4f0e6, 0x4a7ad0][i % 4], { roughness: .2, metalness: .3 })); const tr = tiers[i % 4]; b.position.set(Math.cos(a) * tr[0] * .55, tr[2] + tr[1] * .3, Math.sin(a) * tr[0] * .55); T.add(b); }
  return { T, bulbs };
}
const TR9 = xmasTree9(LR, 2.1, -2.6, 1.05);
// my paper star: a flat, slightly crooked cut-out star, glued to a straw
const STAR9 = grp(TR9.T, 0, 2.98, .02);
{ const sh = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? .085 : .21; const px = Math.cos(a) * r * (1 + .06 * hash(i)), py = Math.sin(a) * r; i ? sh.lineTo(px, py) : sh.moveTo(px, py); }
  const geo = new THREE.ExtrudeGeometry(sh, { depth: .015, bevelEnabled: false }); geo.translate(0, 0, -.0075);
  const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 2.2 + .5, uv.getY(i) * 2.2 + .5);
  const m = new THREE.MeshStandardMaterial({ map: starT, color: 0xffffff, emissive: 0xffc850, emissiveIntensity: .25, roughness: .7 });
  const st = new THREE.Mesh(geo, m); st.rotation.z = .14; STAR9.add(st); STAR9.userData.m = m; }
const STARM9 = STAR9.userData.m;
[[1.35, -1.9, .5, .38, .45, 0xd03a3a, 0xf2d27a], [1.85, -1.6, .4, .3, .4, 0x2f8a4a, 0xf4f0e6], [2.75, -1.75, .5, .42, .45, 0x3a6ad0, 0xf2d27a], [2.95, -2.4, .4, .5, .4, 0xe0b040, 0xd03a3a], [1.5, -2.5, .45, .35, .45, 0xa040c0, 0xf4f0e6]]
  .forEach(([x, z, w, h, d, c, rc], i) => { const g = grp(LR, x, 0, z, (hash(i * 5) - .5) * .5); rb(w, h, d, .03, c, 0, h / 2, 0, g); bx(w + .012, h + .012, .06, rc, 0, h / 2, 0, g, false); bx(.06, h + .012, d + .012, rc, 0, h / 2, 0, g, false); });
// the fireplace on the left wall, three stockings
const FIRE9 = grp(LR, RX0 + .25, 0, -.4);
rb(.5, 1.3, 1.9, .04, 0xa89a88, 0, .65, 0, FIRE9); rb(.7, .12, 2.2, .03, 0x6a4026, .05, 1.36, 0, FIRE9);
bx(.06, .7, 1.0, 0x141012, .26, .45, 0, FIRE9, false);
const EMB9 = new THREE.Mesh(rbg(.3, .12, .7, .05), em(0xff5a1e, 1.6)); EMB9.position.set(.18, .16, 0); FIRE9.add(EMB9);
[[-.55, 0xd03a3a], [0, 0x2f8a4a], [.55, 0xf4f0e6]].forEach(([z, c]) => { rb(.12, .42, .24, .04, c, .36, 1.08, z, FIRE9); rb(.12, .14, .3, .04, c, .36, .9, z + .06, FIRE9); rb(.13, .08, .26, .03, 0xf4f0e6, .36, 1.28, z, FIRE9, false); });
for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(GEO.ico1, em([0xff4a4a, 0xffc040, 0x40d070][i % 3], 1.8)); b.scale.setScalar(.03); b.position.set(.12, 1.46, -.95 + i * .24); FIRE9.add(b); }
// the TV on the front wall, a cabinet, pictures on the right wall
rb(1.9, .55, .45, .04, 0x5a3a26, -.7, .275, 3.22, LR);
rb(1.5, .88, .08, .03, 0x0c0c10, -.7, 1.12, 3.3, LR);
const TVS = plane(1.4, .78, new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveMap: movieT, emissiveIntensity: .0, roughness: .4 }), -.7, 1.12, 3.255, 0, Math.PI, LR);
for (const [z, y, a] of [[-1.6, 1.75, ["#28345e", "#6a7ab0"]], [-.4, 1.9, ["#e8d8b0", "#6a8a5a"]], [.7, 1.7, ["#3a2a4a", "#a87a6a"]]]) { rb(.06, .5, .64, .02, 0x6a4a2a, RX1 - .04, y, z, LR, false); plane(.56, .42, pm(0xffffff, { map: frameArt(...a) }), RX1 - .075, y, z, 0, -Math.PI / 2, LR); }

// ---------------------------------------------------------------- the card: a photo on the front, writing on the back
const CW = .36, CH = .5;
const CARD = grp(WORLD); CARD.visible = false;
const cardFrontM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8 }); LATE.push([cardFrontM, "cardFront"]);
const cardBackM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .85 }); LATE.push([cardBackM, "cardBack"]);
bx(CW, CH, .006, 0xf6f0e4, 0, 0, 0, CARD, false);
plane(CW, CH, cardFrontM, 0, 0, .0035, 0, 0, CARD); plane(CW, CH, cardBackM, 0, 0, -.0035, 0, Math.PI, CARD);
const photoRT = new THREE.WebGLRenderTarget(1600, 1200, { type: THREE.UnsignedByteType, samples: 4 });
const PW9 = .3, PH9 = .225, PY9 = .07;
const photoM = new THREE.MeshStandardMaterial({ map: photoRT.texture, emissive: 0xffffff, emissiveMap: photoRT.texture, emissiveIntensity: .5, roughness: .45 });
const PHOTO = plane(PW9, PH9, photoM, 0, PY9, .0045, 0, 0, CARD);
// the red envelope it came in
const ENV = grp(WORLD); ENV.visible = false;
{ const envM = pm(0xb8283a, { roughness: .75 }); bx(.42, .56, .012, envM, 0, 0, 0, ENV, false);
  const fl = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape([new THREE.Vector2(-.21, 0), new THREE.Vector2(.21, 0), new THREE.Vector2(0, -.16)])), pm(0x9a1e2e, { roughness: .75, side: DS }));
  fl.position.set(0, .28, .0075); ENV.add(fl); }

// ---------------------------------------------------------------- the photo: a second camera, rendered once
const PHOTO_CAM = new THREE.PerspectiveCamera(50, 4 / 3, .05, 40);
const PH_POS = [-.55, 1.4, 2.75], PH_TG = [.5, 1.2, -2.6];
const PHL = new THREE.PointLight(0xfff6ea, 0, 7.5, 2); scene.add(PHL);           // the flash
const SEAT = .59, SLEEP = [[DAD, -1.62, .35], [ME, -.92, -.08], [MOM, -.2, -.32]];   // who sleeps where, and how their heads lean
const MILL_AT = [[.6, -1.35], [1.3, -1.45], [.9, -.85], [1.65, -.8]];
const faceTo = (x, z, tx, tz) => Math.atan2(tx - x, tz - z);
function sleepers(t, o = {}) {           // the three of us asleep on the couch, under the blanket
  BLANK.visible = true; BLANK_F.visible = false;
  for (const [F, x, hr] of SLEEP) {
    showB(F, true);
    applyB(F, poseB({ x, z: -2.98, ry: 0, y: SEAT + (.22 - LEG) * F.sc, abs: true, lean: -.2, hp: -.12, hr, a: [[.35, .05], [.35, .05]], l: [Math.PI / 2, Math.PI / 2] }));
    F.body.position.y = Math.sin(t * 1.2 + F.seed) * .006;
    faceB(F, { e: "closed", b: "n", m: o.m ?? "flat" });
  }
}
function sitUp(t, o = {}) {              // the three of us sitting on the couch, awake
  for (const [F, x] of SLEEP) { showB(F, true); applyB(F, poseB({ x, z: -2.92, ry: 0, y: SEAT + (.22 - LEG) * F.sc, abs: true, lean: o.lean ?? .05, hp: o.hp ?? .1, hy: 0, a: [[.45, .08], [.45, .08]], l: [Math.PI / 2, Math.PI / 2] })); F.body.position.y = Math.sin(t * 2 + F.seed) * .008; }
}
let PHOTO_OK = false;
function makePhoto() {                    // pose the night it was taken and draw it into the photo (the same in every frame)
  if (PHOTO_OK) return; PHOTO_OK = true;
  look("photo9"); fill.intensity = 0; rim.intensity = 0; lamp.intensity = 0; headL.intensity = 0; poolL.forEach((l) => (l.intensity = 0)); PL.forEach((l) => (l.intensity = 0));
  FIG.forEach((F) => showB(F, false));
  sleepers(0, { m: "smile" });
  MILL.forEach((F, i) => { const [x, z] = MILL_AT[i]; showB(F, true); standB(F, x, z, faceTo(x, z, PH_POS[0], PH_POS[2]), 0, { a: i < 2 ? [[.12, .25], [.12, .25]] : undefined, hp: -.04 }); F.body.position.y = 0; faceB(F, { e: "open", b: "up", m: "grin", noBlink: true }); });
  treeGlow(1.3, .8); poolL[2].intensity = .25; LAMP9.userData.shade.material.emissiveIntensity = 0; tvGlow(1.0, .5); fireGlow(1.0, .6);
  PHL.position.set(PH_POS[0] + .1, PH_POS[1] + .15, PH_POS[2] - .2); PHL.intensity = 9;
  PHOTO_CAM.position.set(...PH_POS); PHOTO_CAM.lookAt(...PH_TG);
  CARD.visible = false; ENV.visible = false;
  scene.updateMatrixWorld(true);
  const au = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false;
  renderer.setRenderTarget(photoRT); renderer.render(scene, PHOTO_CAM); renderer.setRenderTarget(null);
  renderer.shadowMap.autoUpdate = au; PHL.intensity = 0;
  FIG.forEach((F) => showB(F, false)); BLANK.visible = false; BLANK_F.visible = true;
  poolL.forEach((l) => (l.intensity = 0)); PL.forEach((l) => (l.intensity = 0));
}

// ---------------------------------------------------------------- looks and lights
Object.assign(LOOKS, {
  room9: { fog: [0x0c0a0a, 12, 40], sky: null, hemi: [0x9a8a9a, 0x1a1410, .5], sun: [0xffe0c0, .12, [-.3, .8, .6]], g: { uSat: 1.0, uWarm: .06, uVig: .45, uGrain: .04, uCon: .06 }, bloom: .72, bth: .72 },
  night9: { fog: [0x05060a, 9, 30], sky: null, hemi: [0x4a5890, 0x08080c, .3], sun: [0x8ea8ff, .08, [-.3, .8, .6]], g: { uSat: .82, uCool: .14, uVig: .6, uGrain: .07, uCon: .1 }, bloom: .72, bth: .7 },
  photo9: { fog: [0x0a0808, 14, 40], sky: null, hemi: [0x6a6080, 0x141010, .32], sun: [0xffffff, 0, [-.3, .8, .6]], g: {}, bloom: .5, bth: .8 },
});
function treeGlow(t, k = 1) {
  TR9.bulbs.forEach((b, i) => (b.material.emissiveIntensity = k * (1.4 + 1.2 * (Math.sin(t * (1.3 + hash(i) * 1.8) + i * 2.1) * .5 + .5))));
  WBULB.forEach((b, i) => (b.material.emissiveIntensity = k * (1.6 + .5 * Math.sin(t * 1.1 + i * .9))));
  STARM9.emissiveIntensity = .25 + .15 * k;
  pl(poolL[0], 2.0, 1.6, -1.6, 3.2 * k * (.9 + .1 * Math.sin(t * 2.3)), 0xffb060, 6.5);
  pl(poolL[1], 1.4, 1.1, -2.0, 1.2 * k, 0xff5a5a, 3.5);
  pl(poolL[2], WCX9, 2.4, -3.0, 1.0 * k, 0xffd8a0, 3.2);
}
function fireGlow(t, k = 1) { const f = .8 + .2 * Math.sin(t * 7.1) * Math.sin(t * 3.3 + 1); EMB9.material.emissiveIntensity = 1.6 * f * k; pl(PL[2], RX0 + .8, .6, -.4, 1.8 * f * k, 0xff7a3a, 4.5); }
function lampOn(k = 1) { LAMP9.userData.shade.material.emissiveIntensity = 1.2 * k; pl(PL[1], .75, 1.3, -2.85, 2.2 * k, 0xffc890, 4.5); }
function tvGlow(t, k = 1) { const f = .75 + .25 * flick(t, 3, .5) * (.8 + .2 * Math.sin(t * 5.3)); TVS.material.emissiveIntensity = 1.1 * k; pl(PL[0], -.7, 1.3, 2.7, 2.4 * k * f, 0x8aa8ff, 7); }
function cozy(t, k = 1) { look("room9"); treeGlow(t, k); fireGlow(t, k); lampOn(k); }
const eyeAt = (F) => { F.base.updateMatrixWorld(true); return F.head.localToWorld(new THREE.Vector3(0, HH * .55, HD / 2)); };
const headAt = (F) => { F.head.getWorldPosition(W3); return [W3.x, W3.y + .3 * F.sc, W3.z]; };

// ---------------------------------------------------------------- holding the card
const ME_AT = [.05, .25];                // where I stand to open it, facing the couch and the tree
function holdCard(F, o = {}) {           // the card in both hands in front of me, its front toward me (o.flip turns it over)
  const e = eyeAt(F), fy = F.base.rotation.y + (F.head.rotation.y || 0) * .3, sc = F.sc;
  const dist = (o.dist ?? .5) * sc / .82, dy = (o.dy ?? -.3) * sc / .82;
  const p = new THREE.Vector3(e.x + Math.sin(fy) * dist, e.y + dy, e.z + Math.cos(fy) * dist);
  CARD.visible = true; CARD.position.copy(p); CARD.lookAt(e.x, e.y + dy * .2, e.z); CARD.rotateX(o.tilt ?? .12); CARD.rotateY((o.flip ?? 0) * Math.PI); CARD.rotateZ(o.roll ?? 0);
  const up = o.arm ?? 1.15; F.arm[0].rotation.set(-up, 0, -.3); F.arm[1].rotation.set(-up, 0, .3);
  return { e, p, fy };
}
const photoPt = (ux, uy) => { CARD.updateMatrixWorld(true); return PHOTO.localToWorld(new THREE.Vector3((ux - .5) * PW9, (uy - .5) * PH9, 0)); };
function photoCam(ux, uy, w, t, sh = .0005, fov = 30) {     // look straight at a spot on the photo; w: how much of the photo's width fills the frame
  const c = photoPt(ux, uy), n = new THREE.Vector3(0, 0, 1).transformDirection(PHOTO.matrixWorld);
  const hf = Math.atan(Math.tan(fov * D2R / 2) * 9 / 16), d = (w * PW9 / 2) / Math.tan(hf);
  setCam([c.x + n.x * d, c.y + n.y * d, c.z + n.z * d], [c.x, c.y, c.z], fov, t, sh);
}
function cardLight(k = 1) { CARD.updateMatrixWorld(true); const c = photoPt(.5, .3), n = new THREE.Vector3(0, 0, 1).transformDirection(CARD.matrixWorld); pl(PL[1], c.x + n.x * .7, c.y + .45, c.z + n.z * .7, 1.4 * k, 0xffe8cc, 2.4); }

// ---------------------------------------------------------------- state between shots
function RESET() {
  baseReset();
  CARD.visible = false; ENV.visible = false; BLANK.visible = false; BLANK_F.visible = true; PHL.intensity = 0;
  LAMP9.userData.shade.material.emissiveIntensity = 0; TVS.material.emissiveIntensity = 0; EMB9.material.emissiveIntensity = .3;
  ME.head.visible = true; CARD.scale.setScalar(1); MUG.visible = false; photoM.emissiveIntensity = .5; photoM.color.setScalar(1); STARM9.emissiveIntensity = .3;
}

// ---------------------------------------------------------------- the shots
const SHOTS = {
  card(u, d, t) {                    // the family who lived here before sent us a card: out of its red envelope
    makePhoto(); cozy(t);
    showB(ME, true); standB(ME, ME_AT[0], ME_AT[1], Math.PI, t, { hp: .32 });
    faceB(ME, { e: "open", b: "up", m: "o" });
    const rise = ss(u, .3, 1.5);
    const h = holdCard(ME, { dy: -.32 + .12 * rise, tilt: .1 });
    ENV.visible = u < 2.2; if (ENV.visible) { ENV.position.copy(h.p); ENV.quaternion.copy(CARD.quaternion); ENV.translateY(-.02 - .3 * rise - .6 * ss(u, 1.6, 2.2)); ENV.translateZ(.012); CARD.translateY(-.04 * (1 - rise)); }
    ME.head.visible = false; cardLight(1.1);
    const e = h.e, fy = h.fy;
    dolly([[e.x - Math.sin(fy) * .55 + Math.cos(fy) * .12, e.y + .16, e.z - Math.cos(fy) * .55 - Math.sin(fy) * .12], [h.p.x, h.p.y + .02, h.p.z], 50],
          [[e.x - Math.sin(fy) * .4 + Math.cos(fy) * .08, e.y + .1, e.z - Math.cos(fy) * .4 - Math.sin(fy) * .08], [h.p.x, h.p.y + .04, h.p.z], 46], u, d, t, .0015);
  },
  photo(u, d, t) {                   // the photo inside was taken in our living room
    makePhoto(); cozy(t);
    showB(ME, true); standB(ME, ME_AT[0], ME_AT[1], Math.PI, t, { hp: .32 });
    holdCard(ME, { dy: -.2, tilt: .1 }); ME.head.visible = false; cardLight(1.2);
    const k = sm(clamp(u / d));
    photoCam(.5, lerp(.38, .5, ss(u, 0, 1.2)), lerp(1.55, .98, ss(u, 0, 1.6)) - .06 * k, t, .0008);
  },
  eve(u, d, t) {                     // Christmas Eve; the Millers moved out three years ago; we never met them
    makePhoto(); cozy(t);
    showB(ME, true); showB(DAD, true); showB(MOM, true);
    standB(ME, .6, -.7, faceTo(.6, -.7, -.2, -2.92), t, { hp: .3 });
    holdCard(ME, { dy: -.32, dist: .45 });
    faceB(ME, { e: "open", b: "worry", m: "flat" });
    const look2 = ss(u, 4.2, 4.8);
    standB(DAD, -1.3, -1.45, .9 - 1.4 * look2, t, { hp: .05, a: [[.15, .3], [.15, .3]] });
    faceB(DAD, look2 > .5 ? { e: "open", b: "worry", m: "flat" } : { e: "open", b: "up", m: "o" });
    applyB(MOM, poseB({ x: -.2, z: -2.92, ry: 0, y: SEAT + (.22 - LEG), abs: true, lean: .12, hp: .05, hy: -.5 + .9 * look2, a: [[.9, .1], [.5, .06]], l: [Math.PI / 2, Math.PI / 2] }));
    faceB(MOM, { e: "open", b: "worry", m: "flat" });
    { MOM.arm[0].updateMatrixWorld(true); const hp = MOM.arm[0].localToWorld(new THREE.Vector3(0, -.62, .12)); MUG.visible = true; MUG.position.copy(hp); }
    faceLight(ME, 1.0, [0, 1.4, 1.5]);
    dolly([[1.3, 2.55, 3.25], [-.6, .95, -1.9], 52], [[1.15, 2.4, 2.75], [-.6, 1.0, -1.9], 49], u, d, t, .002);
  },
  tree(u, d, t) {                    // smiling in front of our tree, with my paper star on top; I made it this year
    makePhoto(); cozy(t);
    if (t < 18.3) {
      showB(ME, true); standB(ME, ME_AT[0], ME_AT[1], Math.PI, t, { hp: .32 });
      holdCard(ME, { dy: -.2, tilt: .1 }); ME.head.visible = false; cardLight(1.2);
      const a = ss(u, 0, 2.9), b = ss(t, 17.55, 18.25);
      photoCam(lerp(lerp(.45, .68, a), .75, b), lerp(.6, .84, b), lerp(.8, .3, b), t, .0006);
    } else {
      showB(ME, true); standB(ME, 1.15, -1.2, faceTo(1.15, -1.2, 2.1, -2.6), t, { hp: -.45 });
      faceB(ME, { e: "happy", b: "up", m: "smile" });
      const v = t - 18.3; STARM9.emissiveIntensity = .55;
      pl(PL[0], 1.6, 3.0, -1.6, 1.6, 0xffe0b0, 3);
      setCam([1.55, 2.3 + v * .03, -1.15], [2.08, 2.9, -2.58], 42 - v * 1.2, t, .0015);
    }
  },
  dad(u, d, t) {                     // Dad laughed, but not really: somebody's messing with us, bud
    makePhoto(); cozy(t);
    showB(DAD, true);
    const lau = ss(u, .15, .4) * (1 - ss(u, 1.6, 2.0)), talk = u > 2.05 && u < 4.8;
    standB(DAD, -.35, -.6, .45, t, { hp: .12 - .1 * lau, y: .02 * lau * Math.abs(Math.sin(u * 14)), a: [[.2, .35], [.2, .35]] });
    faceB(DAD, lau > .3 ? { e: "happy", b: "n", m: "grin" } : talk ? { e: "open", b: "worry", m: "flat", talk: true } : { e: "open", b: "worry", m: "flat" });
    const h = headAt(DAD), fy = DAD.base.rotation.y, fx = Math.sin(fy), fz = Math.cos(fy); faceLight(DAD, 1.5, [0, 1.2, 1.4]);
    const at = (D, S) => [h[0] + fx * D + fz * S, h[1] - .12, h[2] + fz * D - fx * S];
    dolly([at(3.6, -.4), [h[0], h[1] - .42, h[2]], 44], [at(3.1, -.34), [h[0], h[1] - .42, h[2]], 42], u, d, t, .0015);
  },
  back(u, d, t) {                    // on the back, in neat handwriting: thanks for having us again!
    makePhoto(); cozy(t);
    showB(ME, true); standB(ME, ME_AT[0], ME_AT[1], Math.PI, t, { hp: .32 });
    const fl = ss(u, .1, .9);
    const h = holdCard(ME, { dy: -.22, tilt: .1, flip: fl, roll: Math.sin(fl * Math.PI) * .08 }); ME.head.visible = false;
    { const c = CARD.position, n = new THREE.Vector3(h.e.x - c.x, 0, h.e.z - c.z).normalize(); pl(PL[1], c.x + n.x * .7, c.y + .45, c.z + n.z * .7, 1.5, 0xffe8cc, 2.4); }
    const e = h.e, fy = h.fy, k = sm(clamp(u / d)), dd = lerp(.55, .42, k);
    setCam([e.x - Math.sin(fy) * lerp(.36, .26, k), e.y + .06, e.z - Math.cos(fy) * lerp(.36, .26, k)], [h.p.x, h.p.y, h.p.z], 46, t, .0012);
  },
  night(u, d, t) {                   // last night we all fell asleep on the couch, watching a Christmas movie
    makePhoto(); look("night9"); treeGlow(t, .8); tvGlow(t, 1);
    sleepers(t);
    pl(PL[1], WCX9, 2.5, -3.3, .35, 0x8ea8ff, 2.6);
    const k = sm(clamp(u / d));
    setCam(mix3(PH_POS, [-.6, 1.4, 1.95], k), mix3(PH_TG, [-.5, .95, -2.6], k), lerp(50, 44, k), t, .0015);
  },
  zoom(u, d, t) {                    // so I looked at the photo again, really close
    makePhoto(); cozy(t, .95);
    showB(ME, true);
    applyB(ME, poseB({ x: -.92, z: -2.92, ry: 0, y: SEAT + (.22 - LEG) * ME.sc, abs: true, lean: .05 + .12 * ss(u, .8, 2.4), hp: .32, a: [[1.2, .3], [1.2, .3]], l: [Math.PI / 2, Math.PI / 2] }));
    faceB(ME, { e: "open", b: "worry", m: u > 2.2 ? "o" : "flat" });
    holdCard(ME, { dy: -.32, dist: .4 - .08 * ss(u, .8, 2.4), tilt: .25 });
    const h = headAt(ME); faceLight(ME, 1.6, [0, 1.0, 1.4]);
    pl(PL[0], h[0], h[1] + .1, h[2] + .6, .3, 0xffe0c0, 1.6);
    dolly([[h[0] + .4, h[1] + .05, h[2] + 3.4], [h[0], h[1] - .42, h[2]], 40], [[h[0] + .3, h[1] + .02, h[2] + 2.9], [h[0], h[1] - .4, h[2]], 38], u, d, t, .0015);
  },
  couch(u, d, t) {                   // behind the Millers, on our couch, under our blanket
    makePhoto(); cozy(t, .9);
    showB(ME, true); applyB(ME, poseB({ x: -.92, z: -2.92, ry: 0, y: SEAT + (.22 - LEG) * ME.sc, abs: true, lean: .17, hp: .32, a: [[1.2, .3], [1.2, .3]], l: [Math.PI / 2, Math.PI / 2] }));
    holdCard(ME, { dy: -.32, dist: .32, tilt: .25 }); ME.head.visible = false; cardLight(.35);
    photoM.emissiveIntensity = .55 + .2 * ss(u, 1, d); photoM.color.setScalar(.6);
    const k = sm(clamp(u / d));
    photoCam(lerp(.62, .28, k), lerp(.72, .58, k), lerp(.5, .42, k), t, .0005);
  },
  us(u, d, t) {                      // was us, fast asleep
    makePhoto(); cozy(t, .9);
    showB(ME, true); applyB(ME, poseB({ x: -.92, z: -2.92, ry: 0, y: SEAT + (.22 - LEG) * ME.sc, abs: true, lean: .17, hp: .32, a: [[1.2, .3], [1.2, .3]], l: [Math.PI / 2, Math.PI / 2] }));
    holdCard(ME, { dy: -.32, dist: .32, tilt: .25 }); ME.head.visible = false; cardLight(.35);
    photoM.emissiveIntensity = .78; photoM.color.setScalar(.6);
    const k = sm(clamp(u / d));
    photoCam(.3, .57, lerp(.38, .31, k), t, .0005);
  },
  end(u, d, t) {                     // so who took the picture? from where they stood: the three of us look up, and a flash
    makePhoto(); cozy(t, .85);
    sitUp(t, { lean: .12, hp: .25 });
    const up = ss(u, 1.4, 2.0);
    for (const [F] of SLEEP) { F.head.rotation.x = .25 - .35 * up; faceB(F, up > .4 ? { e: "wide", b: "worry", m: "o", noBlink: true } : { e: "open", b: "worry", m: "flat" }); }
    DAD.arm[0].rotation.set(-1.0, 0, -.35); DAD.arm[1].rotation.set(-1.0, 0, .35);
    { DAD.base.updateMatrixWorld(true); const p = DAD.base.localToWorld(new THREE.Vector3(.05, LEG + .45, .7)); CARD.visible = true; CARD.position.copy(p); CARD.rotation.set(-1.0, Math.PI, 0); CARD.scale.setScalar(1); }
    const k = sm(clamp(u / d));
    setCam(mix3(PH_POS, [-.6, 1.36, 2.2], k), mix3([-.8, 1.6, -2.6], [-.88, 1.6, -2.6], k), lerp(48, 42, k), t, .002);
    const f = ss(u, 2.55, 2.6) * (1 - ss(u, 2.62, 3.4));
    grade.uniforms.uFlash.value = f * .95; if (f > 0) pl(PL[0], PH_POS[0], PH_POS[1], PH_POS[2] - .3, 9 * f, 0xffffff, 9);
  },
};
const MUG = grp(WORLD); MUG.visible = false;
cyl(.07, .065, .14, pm(0xd03a3a), 0, .07, 0, 12, MUG); cyl(.06, .06, .01, pm(0x6a3a22), 0, .135, 0, 12, MUG);

function TEXTURES(T) {
  T.cardFront = pix(360, 500, (g, w, h) => {
    g.fillStyle = "#f6f0e4"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#9a1e2e"; g.fillRect(0, 0, w, 30); g.fillRect(0, h - 30, w, 30);
    for (let x = 12; x < w; x += 30) { g.fillStyle = "#e8c87a"; g.beginPath(); g.arc(x, 15, 4, 0, 7); g.fill(); g.beginPath(); g.arc(x + 15, h - 15, 4, 0, 7); g.fill(); }
    g.fillStyle = "#ffffff"; g.fillRect(24, 64, w - 48, (w - 48) * .75 + 12);
    g.fillStyle = "#9a1e2e"; g.textAlign = "center"; g.font = "italic 46px ISerif"; g.fillText("Merry Christmas", w / 2, 380);
    g.fillStyle = "#2e4a3a"; g.font = FONT(700, 24); g.fillText("LOVE, THE MILLERS", w / 2, 428);
    g.fillStyle = "#2e6a3a"; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(w / 2 + s * 120, 420, 12, 6, s * .5, 0, 7); g.fill(); }
  });
  T.cardBack = pix(360, 500, (g, w, h) => {
    g.fillStyle = "#f6f0e4"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "rgba(154,30,46,.35)"; g.lineWidth = 3; g.strokeRect(14, 14, w - 28, h - 28);
    const hand = (s, x, y, sz, seed) => { g.font = `italic ${sz}px ISerif`; let cx = x; for (let i = 0; i < s.length; i++) { g.save(); g.translate(cx, y + (hash(seed + i) - .5) * 4); g.rotate((hash(seed + i * 3) - .5) * .12); g.fillStyle = "#1e2a5a"; g.fillText(s[i], 0, 0); g.restore(); cx += g.measureText(s[i]).width + .5; } };
    g.textBaseline = "alphabetic";
    hand("Thanks for", 44, 150, 50, 3); hand("having us", 44, 215, 50, 11); hand("again!", 44, 280, 54, 19);
    hand("See you next year,", 44, 360, 30, 29); hand("the Millers", 44, 402, 30, 37);
    g.strokeStyle = "#b8283a"; g.lineWidth = 4; g.beginPath(); const hx = 268, hy = 268; g.moveTo(hx, hy + 14); g.bezierCurveTo(hx - 26, hy - 6, hx - 10, hy - 26, hx, hy - 10); g.bezierCurveTo(hx + 10, hy - 26, hx + 26, hy - 6, hx, hy + 14); g.stroke();
  });
}
