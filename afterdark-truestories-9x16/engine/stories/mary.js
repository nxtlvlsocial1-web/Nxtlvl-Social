// ================================================================ TRUE STORY 02: the Mary Celeste, December 1872
// Open sea with two brigantines (the Mary Celeste and the Dei Gratia) that ride the waves, the ship's boat (the yawl),
// and three sets far above the world: the cargo hold (y 300), the 2006 model-hold test (y 600) and Conan Doyle's
// story on a desk (y 900). Shots are functions of (u = time into the shot, d = its length, t = time in the reel).
const D2R = Math.PI / 180;
const DS = THREE.DoubleSide;
const W3 = new THREE.Vector3(), W4 = new THREE.Vector3();

// ---------------------------------------------------------------- a hull from stations: bow at +x, the waterline at y 0
function hullGeo(L, B, Dk, top, C) {
  const NS = 30, NJ = 14, pos = [], col = [], idx = [];
  const hb = (xn) => xn > 0 ? (B / 2) * (1 - Math.pow(xn, 2.3)) : (B / 2) * (1 - .38 * Math.pow(-xn, 2.4));
  const keel = (xn) => -Dk * (1 - .6 * Math.pow(Math.abs(xn), 3));
  const sheer = (xn) => top + .35 * xn * xn + (xn > 0 ? .3 * xn ** 3 : 0);
  const cH = new THREE.Color(C.hull), cS = new THREE.Color(C.stripe), cC = new THREE.Color(C.copper), cI = new THREE.Color(C.inner ?? C.hull);
  for (let i = 0; i <= NS; i++) {
    const xn = -1 + 2 * i / NS, x = xn * L / 2;
    for (let j = 0; j <= NJ; j++) {
      const s = -1 + 2 * j / NJ, a = Math.abs(s);
      const z = hb(xn) * Math.sign(s) * Math.pow(Math.sin(a * Math.PI / 2), .5);
      const y = lerp(keel(xn), sheer(xn), Math.pow(a, 1.7));
      pos.push(x, y, z);
      const c = y < -.12 ? cC : (y > sheer(xn) - .5 && y < sheer(xn) - .28) ? cS : cH;
      col.push(c.r, c.g, c.b);
    }
  }
  for (let i = 0; i < NS; i++) for (let j = 0; j < NJ; j++) {
    const a = i * (NJ + 1) + j, b = a + NJ + 1;
    idx.push(a, b, a + 1, b, b + 1, a + 1);
  }
  // the transom: a fan across the stern station
  const c0 = pos.length / 3; pos.push(-L / 2, (keel(-1) + sheer(-1)) / 2, 0); col.push(cH.r, cH.g, cH.b);
  for (let j = 0; j < NJ; j++) idx.push(c0, j + 1, j);
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  g.userData = { hb, sheer, keel };
  return g;
}
// a sail as a bilinear patch between four corners (bottom-left, bottom-right, top-right, top-left), bellied along n
const sailM = fm(0xe8dfc8, { side: DS, roughness: .95 });
function sail(A, B, C, D, n, depth, parent, m = sailM) {
  const g = new THREE.PlaneGeometry(1, 1, 8, 8), p = g.attributes.position, base = [];
  for (let k = 0; k < p.count; k++) {
    const u = p.getX(k) + .5, v = p.getY(k) + .5;
    const bot = [lerp(A[0], B[0], u), lerp(A[1], B[1], u), lerp(A[2], B[2], u)], tp = [lerp(D[0], C[0], u), lerp(D[1], C[1], u), lerp(D[2], C[2], u)];
    const b = depth * Math.sin(Math.PI * u) * Math.pow(Math.sin(Math.PI * Math.min(1, v * .85 + .1)), .8);
    const q = [lerp(bot[0], tp[0], v) + n[0] * b, lerp(bot[1], tp[1], v) + n[1] * b, lerp(bot[2], tp[2], v) + n[2] * b];
    p.setXYZ(k, ...q); base.push(q[0], q[1], q[2], u, v);
  }
  g.computeVertexNormals();
  const o = new THREE.Mesh(g, m); o.castShadow = true; o.receiveShadow = true; parent.add(o);
  o.userData = { base, n };
  return o;
}
function flutter(o, t, amp, seed = 0) {       // ripple a sail's cloth (more at the free edges)
  const p = o.geometry.attributes.position, b = o.userData.base, n = o.userData.n;
  for (let k = 0; k < p.count; k++) {
    const u = b[k * 5 + 3], v = b[k * 5 + 4];
    const w = amp * (.35 + .65 * (1 - v)) * Math.sin(t * 6.3 + u * 7 + v * 5 + seed) + amp * .4 * Math.sin(t * 11 + u * 13 - v * 3 + seed * 2);
    p.setXYZ(k, b[k * 5] + n[0] * w, b[k * 5 + 1] + n[1] * w, b[k * 5 + 2] + n[2] * w);
  }
  p.needsUpdate = true; o.geometry.computeVertexNormals();
}
const ropeLM = new THREE.LineBasicMaterial({ color: 0x2a2018 });
const woodM = fm(0x7a5a3c), woodD = fm(0x4a3626), woodL = fm(0xa8865e), ironM = fm(0x2a2a2c, { roughness: .6 });
const planks = pix(512, 512, (g, w, h) => {
  g.fillStyle = "#9c7d58"; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 32) { g.fillStyle = `rgba(${90 + hash(y) * 40},${66 + hash(y + 1) * 30},${40 + hash(y + 2) * 20},.35)`; g.fillRect(0, y, w, 32); g.fillStyle = "rgba(40,28,18,.55)"; g.fillRect(0, y, w, 2);
    for (let x = (hash(y * 3) * 300) | 0; x < w; x += 260) g.fillRect(x, y, 2, 32); }
});
planks.wrapS = planks.wrapT = THREE.RepeatWrapping;
const deckM = new THREE.MeshStandardMaterial({ map: planks, roughness: .9, flatShading: true });

// ---------------------------------------------------------------- the brigantine
const BL = 30, BB = 7.6, YD = 1.15, FX = 6.5, MX = -4.2;
function brig(o = {}) {
  const g = new THREE.Group(); scene.add(g);
  const hg = hullGeo(BL, BB, 3.2, 2.05, { hull: o.hull ?? 0x1d2024, stripe: o.stripe ?? 0xd6caa4, copper: 0x7a4c34 });
  const { hb, sheer } = hg.userData;
  const hull = new THREE.Mesh(hg, fm(0xffffff, { vertexColors: true, side: DS })); hull.castShadow = hull.receiveShadow = true; g.add(hull);
  // the deck, a flat plank floor inside the bulwarks
  const sh = new THREE.Shape(); const N = 40;
  for (let i = 0; i <= N; i++) { const xn = -1 + 2 * i / N; sh[i ? "lineTo" : "moveTo"](xn * BL / 2, hb(xn) * .97); }
  for (let i = N; i >= 0; i--) { const xn = -1 + 2 * i / N; sh.lineTo(xn * BL / 2, -hb(xn) * .97); }
  const dg = new THREE.ShapeGeometry(sh); dg.rotateX(Math.PI / 2); const uv = dg.attributes.uv; for (let k = 0; k < uv.count; k++) uv.setXY(k, uv.getX(k) / 4, uv.getY(k) / 4);
  const deck = new THREE.Mesh(dg, deckM); deck.position.y = YD; deck.receiveShadow = true; g.add(deck);
  // cap rail along the sheer
  for (const s of [-1, 1]) for (let i = 0; i < 20; i++) {
    const x0 = -1 + i / 10, x1 = x0 + .1, a = [x0 * BL / 2, sheer(x0) + .04, s * hb(x0)], b = [x1 * BL / 2, sheer(x1) + .04, s * hb(x1)];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]); if (len < .05) continue;
    const r = box(len + .04, .1, .2, woodL, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, g); r.lookAt(W3.set(b[0], b[1], b[2]).applyMatrix4(g.matrixWorld)); r.rotateY(Math.PI / 2);
  }
  // masts, tops and yards
  const mast = (x, h1, h2) => { cyl(.26, .34, h1, woodM, x, YD + h1 / 2, 0, 10, g); cyl(.15, .2, h2, woodM, x, YD + h1 - 2 + h2 / 2, 0, 8, g); box(1.6, .15, 2.6, woodD, x, YD + h1 - 2.2, 0, g); };
  mast(FX, 15, 12); mast(MX, 16, 12);
  const yards = [[YD + 12.6, 15.2], [YD + 16.6, 12.8], [YD + 20.1, 10.8], [YD + 23.3, 8.6]];
  for (const [y, w] of yards) { const yd = cyl(.13, .13, w, woodD, FX + .32, y, 0, 6, g); yd.rotation.x = Math.PI / 2; }
  const bow = cyl(.2, .28, 13, woodM, BL / 2 + 4.5, sheer(1) + 1.2, 0, 8, g); bow.rotation.z = -Math.PI / 2 + .2;
  const boom = cyl(.13, .16, 12.4, woodD, MX - 6.2, YD + 2.3, 0, 6, g); boom.rotation.z = Math.PI / 2 + .03;
  const gaff = cyl(.11, .14, 9.6, woodD, MX - 4.3, YD + 16.4, 0, 6, g); gaff.rotation.z = Math.PI / 2 + .45;
  // sails: the fore course (set or furled), two topsails, the topgallant, the gaff mainsail and two jibs
  const S = {}, fwd = [1, 0, 0], side = [0, 0, 1];
  const sq = (yt, wt, yb, wb, dep) => sail([FX + .45, yb, wb / 2], [FX + .45, yb, -wb / 2], [FX + .45, yt, -wt / 2], [FX + .45, yt, wt / 2], fwd, dep, g);
  S.course = sq(yards[0][0] - .1, yards[0][1] * .96, YD + 5.4, 15.6, 1.6);
  S.lts = sq(yards[1][0] - .1, yards[1][1] * .95, yards[0][0] + .25, yards[0][1] * .93, 1.3);
  S.uts = sq(yards[2][0] - .1, yards[2][1] * .95, yards[1][0] + .25, yards[1][1] * .93, 1.1);
  S.tg = sq(yards[3][0] - .1, yards[3][1] * .95, yards[2][0] + .25, yards[2][1] * .93, .9);
  S.main = sail([MX - .4, YD + 2.6, 0], [MX - 12.2, YD + 2.85, 0], [MX - 8.6, YD + 20.2, 0], [MX - .4, YD + 14.6, 0], side, 1.3, g);
  S.jib = sail([BL / 2 + 1.4, sheer(1) + 1.1, 0], [BL / 2 + 8.2, sheer(1) + 3.2, 0], [FX + .5, YD + 22.4, 0], [FX + .5, YD + 22.4, 0], side, .8, g);
  S.fjib = sail([BL / 2 + 4.4, sheer(1) + 2.2, 0], [BL / 2 + 10.6, sheer(1) + 4.0, 0], [FX + .5, YD + 25.2, 0], [FX + .5, YD + 25.2, 0], side, .7, g);
  const furl = cyl(.3, .3, 14.6, sailM, FX + .5, yards[0][0] - .2, 0, 8, g); furl.rotation.x = Math.PI / 2; furl.visible = false;
  // rigging
  const L = [];
  const ln = (a, b) => L.push(...a, ...b);
  const hs = (x) => hb(x / (BL / 2)), ys = (x) => sheer(x / (BL / 2));
  for (const [mx, top, tm] of [[FX, YD + 12.8, YD + 25], [MX, YD + 13.8, YD + 26]]) for (const s of [-1, 1]) {
    for (const dx of [-1.8, -.8, .2]) ln([mx, top, s * .3], [mx + dx, ys(mx + dx), s * hs(mx + dx)]);
    ln([mx, tm, 0], [mx - 1, top, s * 1.3]); ln([mx, tm, 0], [mx - 5, ys(mx - 5), s * hs(mx - 5)]);
  }
  ln([FX, YD + 12.8, 0], [BL / 2 + 1.5, sheer(1) + 1.1, 0]); ln([FX, YD + 24.5, 0], [BL / 2 + 10.8, sheer(1) + 4.1, 0]);
  ln([MX, YD + 15, 0], [FX, YD + 3.2, 0]); ln([MX, YD + 25.5, 0], [FX, YD + 22.5, 0]); ln([MX, YD + 15.2, 0], [MX - 8.6, YD + 20.2, 0]);
  for (const [y, w] of yards) for (const s of [-1, 1]) ln([FX + .32, y, s * w / 2], [FX, y + 2.4, 0]);
  const rg = new THREE.BufferGeometry(); rg.setAttribute("position", new THREE.Float32BufferAttribute(L, 3));
  g.add(new THREE.LineSegments(rg, ropeLM));
  // deck furniture: the galley deckhouse, the main hatch and its boat chocks, the cabin trunk, the wheel
  const house = fm(o.house ?? 0xd8cfb8);
  box(4.2, 2.0, 3.4, house, 2.6, YD + 1.0, 0, g); box(4.5, .14, 3.7, woodD, 2.6, YD + 2.05, 0, g);
  box(.8, 1.5, .06, woodD, 1.6, YD + .78, 1.72, g); cyl(.12, .12, 1.2, ironM, 3.6, YD + 2.6, -.8, 6, g);
  for (const z of [-1.71, 1.71]) box(.6, .45, .04, glow(0x2a3038, 1), 3.6, YD + 1.35, z, g, false);
  box(2.6, .5, 2.4, woodD, -1.4, YD + .25, 0, g);
  const chocks = new THREE.Group(); chocks.position.set(-1.4, YD + .5, 0); g.add(chocks);
  for (const x of [-.8, .8]) { box(.22, .32, 1.7, woodL, x, .16, 0, chocks); for (const s of [-1, 1]) { const w = box(.22, .36, .3, woodL, x, .36, s * .62, chocks); w.rotation.x = s * .5; } }
  const lash = new THREE.Group(); lash.position.set(-1.4, YD + .52, 0); g.add(lash);
  for (const [x, z, r] of [[-.3, .55, .26], [.45, -.5, .22]]) { const c = new THREE.Mesh(new THREE.TorusGeometry(r, .04, 5, 16), fm(0xb09a6a)); c.rotation.x = Math.PI / 2; c.position.set(x, .02, z); lash.add(c); }
  { const l1 = cyl(.025, .025, 1.6, 0xb09a6a, .0, .03, .9, 4, lash); l1.rotation.set(Math.PI / 2, 0, .4); }
  box(5, .9, 3.2, house, -8.2, YD + .45, 0, g); box(5.3, .12, 3.5, woodD, -8.2, YD + .95, 0, g);
  box(1.3, .5, 1.0, woodD, -7.6, YD + 1.25, 0, g); box(1.2, .06, .9, glow(0x9fb0bc, .6), -7.6, YD + 1.52, 0, g, false);
  box(1.5, .6, 1.2, woodD, 9.2, YD + .3, 0, g);
  const wheel = new THREE.Group(); wheel.position.set(-12.2, YD + 1.35, 0); g.add(wheel);
  box(.5, 1.0, .5, woodD, -12.55, YD + .5, 0, g);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(.6, .045, 6, 24), woodL); rim.rotation.y = Math.PI / 2; wheel.add(rim); rim.castShadow = true;
  for (let k = 0; k < 8; k++) { const sp = cyl(.025, .025, 1.5, woodL, 0, 0, 0, 5, wheel); sp.rotation.x = k * Math.PI / 8; }
  cyl(.12, .12, .3, woodD, 0, 0, 0, 8, wheel).rotation.z = Math.PI / 2;
  // stores: water casks and provisions by the deckhouse
  const cask = (x, y, z, s = 1, rot = 0) => { const c = new THREE.Mesh(barrelG, barrelM); c.scale.setScalar(s); c.position.set(x, y, z); c.rotation.z = rot; c.castShadow = c.receiveShadow = true; g.add(c); return c; };
  cask(5.4, YD + .62, 1.3, 1.25, Math.PI / 2); cask(5.4, YD + .62, -1.3, 1.25, Math.PI / 2); cask(.1, YD + .45, 1.3, .95, 0); cask(.1, YD + .45, 2.0, .95, 0);
  for (const [x, z, w, h] of [[.6, -1.5, .9, .6], [.2, -2.3, .7, .5], [.7, -2.2, .6, .9]]) box(w, h, .7, woodL, x, YD + h / 2, z, g);
  for (const [x, z] of [[-.4, 2.55], [-.75, 2.1]]) ico(.26, 1, 0xc8b48a, x, YD + .17, z, g).scale.set(1, .6, 1.35);
  // the ship's boat on the chocks (the legend keeps it; the real ship had lost it) and two more on stern davits (legend only)
  const ship = yawl({ hull: o.boat ?? 0xe6e0d0 }); ship.scale.setScalar(.85); ship.position.set(-1.4, YD + .95, 0); g.add(ship);
  const dav = [];
  for (const s of [-1, 1]) { const b = yawl({ hull: 0xe6e0d0 }); b.scale.setScalar(.7); b.position.set(-10.6, sheer(-.7) + 1.2, s * (hb(-.7) + .55)); g.add(b); dav.push(b);
    for (const dx of [-1.6, 1.6]) { const d1 = cyl(.07, .07, 2.6, ironM, -10.6 + dx, sheer(-.7) + 1.0, s * (hb(-.7) + .1), 6, g); d1.rotation.x = -s * .3; dav.push(d1); } }
  // the nameboard on the transom
  const nb = new THREE.Mesh(new THREE.PlaneGeometry(3.6, .62), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .7 }));
  nb.position.set(-BL / 2 - .04, sheer(-1) - .42, 0); nb.rotation.y = -Math.PI / 2; g.add(nb); LATE.push([nb.material, o.nameTex]);
  // a deck lantern (the ghost shot)
  const lant = new THREE.Group(); lant.position.set(-10.85, YD + 1.18, 1.1); g.add(lant);
  box(.24, .34, .24, ironM, 0, 0, 0, lant); const lg = box(.18, .26, .18, glow(0xffc070, 2.4), 0, 0, 0, lant, false);
  g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; });
  g.userData = { S, furl, wheel, ship, dav, chocks, lant, lg, hb, sheer, nb, lash };
  return g;
}
// the barrel: a lathe with staves and hoops painted on
const barrelTex = pix(256, 256, (g, w, h) => {
  g.fillStyle = "#8a5c38"; g.fillRect(0, 0, w, h);
  for (let x = 0; x < w; x += 16) { g.fillStyle = `rgba(${60 + hash(x) * 50},${36 + hash(x + 3) * 24},${20},.35)`; g.fillRect(x, 0, 16, h); g.fillStyle = "rgba(30,18,10,.6)"; g.fillRect(x, 0, 1.5, h); }
  g.fillStyle = "#2a2420"; for (const y of [.08, .2, .8, .92]) g.fillRect(0, y * h - 6, w, 12);
});
const barrelG = new THREE.LatheGeometry([[.22, -.45], [.3, -.32], [.33, 0], [.3, .32], [.22, .45]].map(([r, y]) => new THREE.Vector2(r, y)), 14);
const barrelM = new THREE.MeshStandardMaterial({ map: barrelTex, roughness: .85, flatShading: true });
// the ship's boat (a yawl): white hull, thwarts, four oars
function yawl(o = {}) {
  const g = new THREE.Group();
  const hg = hullGeo(6, 1.9, .55, .45, { hull: o.hull ?? 0xe6e0d0, stripe: 0x6a4a32, copper: o.hull ?? 0xe6e0d0 });
  const h = new THREE.Mesh(hg, fm(0xffffff, { vertexColors: true, side: DS })); h.castShadow = h.receiveShadow = true; g.add(h);
  const fl = box(5.2, .05, 1.3, woodL, -.2, -.05, 0, g); void fl;
  for (const x of [-2.4, -1.3, -.2, 1.0, 2.1]) box(.26, .06, 1.6, woodL, x, .18, 0, g);
  const oars = [];
  for (const [x, s] of [[-.2, 1], [-.2, -1], [1.0, 1], [1.0, -1]]) { const p = new THREE.Group(); p.position.set(x + .4, .5, s * .88); g.add(p); const oar = cyl(.03, .03, 3.6, woodL, 0, 0, s * 1.1, 5, p); oar.rotation.x = Math.PI / 2; const bl = box(.04, .5, .14, woodL, 0, 0, s * 2.7, p); bl.rotation.x = Math.PI / 2; oars.push([p, s]); }
  g.userData = { oars };
  return g;
}

// ---------------------------------------------------------------- the two ships, the boat at sea, the people
const MC = brig({ nameTex: "mcName" });
const DG = brig({ nameTex: "dgName", hull: 0x2c2a26, stripe: 0xb89a62, house: 0xcfc6ae });
DG.userData.ship.visible = true; DG.userData.lash.visible = false; DG.userData.dav.forEach((b) => (b.visible = false)); DG.userData.lg.material.color.set(0x000000);
const YW = yawl(); scene.add(YW); YW.traverse((m) => { if (m.isMesh) m.frustumCulled = false; });
const navy = 0x1f2a44;
const briggs = makeKid({ adult: true, top: navy, pants: 0x1a1d26, inner: 0xe8e2d4, hair: 0x4a3222, cap: true, capC: 0x151a28, seed: 3, cast: true, short: true, beard: true, beardC: 0x3e2a1e, skin: 0xe8b894, skinD: 0xc98f6a, shoe: 0x141414 });
const sarah = makeKid({ adult: true, top: 0x5a2e3e, pants: 0x3a1e28, inner: 0xe8dcc8, hair: 0x6a4630, long: true, bun: true, skirt: true, seed: 8, cast: true, skin: 0xf0c6a4, skinD: 0xd49a7c, shoe: 0x1a1414 });
const sophia = makeKid({ top: 0xe8e0cc, pants: 0xe8e0cc, inner: 0xd8c8b0, hair: 0xa8784a, skirt: true, skirtC: 0xe8e0cc, seed: 12, cast: true, skin: 0xf4cfae, skinD: 0xdca486, shoe: 0x5a3a2a });
const CREWC = [[0x34465a, 0x2a2a30, 0x3a2a1e, 1, 0, 1], [0xd8d2c4, 0x2a3040, 0x1e1a16, 0, 1, 0], [0x5a4632, 0x262626, 0x6a4a2a, 1, 1, 0], [0x8a2e2a, 0x2a3040, 0x2a2420, 0, 0, 1],
  [0x2e3a2e, 0x3a3226, 0x4a3020, 1, 0, 0], [0x46464e, 0x24242a, 0x1a1a1a, 0, 1, 1], [0xc8b48a, 0x2a2a34, 0x7a5a38, 1, 0, 1]];
const crew = CREWC.map(([top, pants, hair, cap, beard, tache], i) => makeKid({ adult: true, top, pants, inner: 0xe0d8c8, hair, cap: !!cap, capC: 0x1e2230, beard: !!beard, beardC: hair, tache: !!tache && !beard,
  short: true, seed: 20 + i * 3, cast: true, skin: [0xe8b894, 0xd8a47e, 0xf0c4a0, 0xc48a64, 0xe0ae88, 0xf2c8a8, 0xd29a74][i], skinD: 0xb8805e, shoe: 0x161412 }));
const PEOPLE = [briggs, sarah, sophia, ...crew];
const onShip = (P, G) => { if (P.base.parent !== G) G.add(P.base); };

// ---------------------------------------------------------------- the hold (y 300): barrels of alcohol in tiers, a lantern
const HOLD = new THREE.Group(); scene.add(HOLD); const HY = 300;
{
  const wall = new THREE.MeshStandardMaterial({ map: planks, color: 0x8a7258, roughness: .95, side: THREE.BackSide, flatShading: true });
  const room = new THREE.Mesh(new THREE.BoxGeometry(24, 3.4, 7.6), wall); room.position.set(0, HY + 1.7, 0); room.receiveShadow = true; HOLD.add(room);
  for (let x = -11; x <= 11; x += 2) { box(.3, .3, 7.6, woodD, x, HY + 3.2, 0, HOLD); }
  box(1.6, .05, 1.6, glow(0xdfe8f0, 1.4), 4, HY + 3.38, 0, HOLD, false);
}
const BAR = [], NINE = [];
for (const z of [-3.15, -2.5, -1.85, 1.85, 2.5, 3.15]) for (let tier = 0; tier < 2; tier++) for (let i = 0; i < 22; i++) {
  const x = -10.4 + i * .98 + tier * .49; if (x > 10.6) continue;
  const p = [x, HY + .34 + tier * .6, z];
  if (z === 1.85 && tier === 1 && i >= 6 && i < 15) NINE.push(p); else BAR.push(p);
}
const barI = new THREE.InstancedMesh(barrelG, barrelM, BAR.length); barI.castShadow = barI.receiveShadow = true; HOLD.add(barI);
BAR.forEach((p, k) => { M4.compose(V.set(...p), Q.setFromEuler(new THREE.Euler(0, 0, Math.PI / 2)), SC.set(1, 1, 1)); barI.setMatrixAt(k, M4); });
const nineM = new THREE.MeshStandardMaterial({ map: barrelTex, color: 0xd88a6a, roughness: .8, flatShading: true, emissive: 0xff7040, emissiveIntensity: 0 });
const nineB = NINE.map((p) => { const b = new THREE.Mesh(barrelG, nineM); b.position.set(...p); b.rotation.z = Math.PI / 2; b.castShadow = b.receiveShadow = true; HOLD.add(b); return b; });
// the seep on the red-oak barrel, and vapour wisps
const weepTex = pix(128, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(.25, "rgba(0,0,0,.9)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr;
  g.beginPath(); g.ellipse(w / 2, h / 2, w * .28, h * .48, 0, 0, Math.PI * 2); g.fill(); });
const stain = new THREE.Mesh(new THREE.PlaneGeometry(.14, .5), new THREE.MeshStandardMaterial({ color: 0x24120a, alphaMap: weepTex, transparent: true, opacity: .8, roughness: .15, depthWrite: false }));
HOLD.add(stain);
const wispTex = pix(128, 128, (g, w, h) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,255,.55)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
const WISP_N = 40;
const wispM = new THREE.InstancedMesh(new THREE.PlaneGeometry(.5, .5), new THREE.MeshBasicMaterial({ map: wispTex, color: 0xd8dccc, transparent: true, opacity: .2, depthWrite: false, side: DS }), WISP_N);
wispM.frustumCulled = false; HOLD.add(wispM);
function wisps(t, at, on) {
  for (let k = 0; k < WISP_N; k++) {
    const ph = (t * .22 + hash(k)) % 1, s = on ? (.3 + ph * 1.2) * (1 - ph) * 1.6 : 0;
    M4.compose(V.set(at[0] + Math.sin(t * .7 + k) * .25 * ph + (hash(k + 4) - .5) * .3, at[1] + ph * 1.3, at[2] + (hash(k + 9) - .5) * .3 + ph * .3), Q.copy(camera.quaternion), SC.set(s, s, s));
    wispM.setMatrixAt(k, M4);
  }
  wispM.instanceMatrix.needsUpdate = true;
}

// ---------------------------------------------------------------- the 2006 test (y 600): a clear model hold, paper cubes, a wave of flame
const LAB = new THREE.Group(); scene.add(LAB); const LY = 600;
box(30, .1, 30, fm(0x16181c), 0, LY - .05, 0, LAB);
box(30, 12, .1, fm(0x1c1f24), 0, LY + 6, -5, LAB);
box(3.2, .9, 1.3, fm(0x3a3d42, { roughness: .6 }), 0, LY + .45, 0, LAB);
const BX = { x: 1.5, y: .52, z: .62 }, BY = LY + .9;
const boxM = new THREE.MeshStandardMaterial({ color: 0xcfe0ea, transparent: true, opacity: .16, roughness: .35, depthWrite: false, side: DS });
const pbox = new THREE.Mesh(new THREE.BoxGeometry(BX.x, BX.y, BX.z), boxM); pbox.position.set(0, BY + BX.y / 2, 0); LAB.add(pbox);
const edges = new THREE.LineSegments(new THREE.EdgesGeometry(pbox.geometry), new THREE.LineBasicMaterial({ color: 0xbcd4e4 })); edges.position.copy(pbox.position); LAB.add(edges);
const cubeM = fm(0xd8d4c8);
for (let i = 0; i < 9; i++) for (const z of [-.15, .15]) for (let tier = 0; tier < 2; tier++) box(.13, .13, .13, cubeM, -.62 + i * .155, BY + .07 + tier * .14, z, LAB);
cyl(.025, .025, .9, fm(0xb08a3a, { metalness: .6, roughness: .4 }), -BX.x / 2 - .4, BY + .3, 0, 8, LAB).rotation.z = Math.PI / 2;
box(.22, .14, .16, fm(0x2a2a2e), -1.25, BY + .07, .25, LAB); cyl(.008, .008, .5, glow(0xc03a2a, 1), -1.0, BY + .1, .2, 4, LAB).rotation.z = Math.PI / 2;
const FL_N = 700;
const flameM = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.05, 1), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .24, depthWrite: false, blending: THREE.AdditiveBlending }), FL_N);
flameM.frustumCulled = false; LAB.add(flameM);
const FCOL = [new THREE.Color(0xffc870), new THREE.Color(0xe8641c), new THREE.Color(0x2848d0)];
function flame(k) {          // k 0..1: the front crosses the box from the gas inlet to the far end; the gas burns behind it, then it is gone
  const fx = lerp(-BX.x / 2, BX.x / 2 + .25, k), on = k > 0 && k < 1.12;
  for (let i = 0; i < FL_N; i++) {
    const back = Math.pow(hash(i * 1.7), 1.8) * .55, x = fx - back, y = BY + .02 + hash(i * 3.1) * (BX.y - .04), z = (hash(i * 5.3) - .5) * (BX.z - .04);
    const inside = x > -BX.x / 2 && x < BX.x / 2, f = 1 - back / .55;
    const s = on && inside ? (.35 + 1.0 * f * f) * (.7 + .6 * hash(i + 9)) * (k > 1 ? 0 : 1) : 0;
    M4.compose(V.set(x + Math.sin(i + k * 40) * .01, y, z), Q.identity(), SC.set(s, s, s)); flameM.setMatrixAt(i, M4);
    tmpC.copy(back < .08 ? FCOL[0] : back < .2 ? FCOL[1] : FCOL[2]).multiplyScalar(back < .2 ? 1 : .6 * f); flameM.setColorAt(i, tmpC);
  }
  flameM.instanceMatrix.needsUpdate = true; if (flameM.instanceColor) flameM.instanceColor.needsUpdate = true;
  return fx;
}

// ---------------------------------------------------------------- Conan Doyle's story on a desk (y 900)
const BOOK = new THREE.Group(); scene.add(BOOK); const KY = 900;
box(4, .12, 2.4, fm(0x3a2618), 0, KY - .06, 0, BOOK);
box(14, 8, .1, fm(0x2a1e16), 0, KY + 3, -2.5, BOOK);
const pageM = [new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9, side: DS }), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9, side: DS })];
LATE.push([pageM[0], "pageL"], [pageM[1], "pageR"]);
for (const s of [-1, 1]) {
  const pg = new THREE.PlaneGeometry(.62, .86, 6, 1), p = pg.attributes.position;
  for (let k = 0; k < p.count; k++) { const x = s > 0 ? p.getX(k) + .31 : .31 - p.getX(k); p.setZ(k, Math.sin(x / .62 * Math.PI) * .03 + x * .06); }   // x: distance from the spine
  pg.computeVertexNormals();
  const m = new THREE.Mesh(pg, pageM[s < 0 ? 0 : 1]); m.rotation.x = -Math.PI / 2; m.position.set(s * .315, KY + .045, 0); m.receiveShadow = true; BOOK.add(m);
}
box(1.32, .04, .92, fm(0x5a2a1e), 0, KY + .02, 0, BOOK);
cyl(.07, .08, .12, fm(0x1a1a22, { roughness: .3 }), .95, KY + .06, -.45, 10, BOOK);
const quill = box(.012, .012, .7, fm(0xe8e0d0), .9, KY + .2, -.3, BOOK); quill.rotation.set(.9, .5, 0);

// ---------------------------------------------------------------- looks
const LOOKS = {
  day: { fog: [0x8e9ca6, 90, 700], sky: [0x6a7c8c, 0xa6b2ba, 0x8e9ca6], cl: [0x7a8792, 0xc2cad0, .7], sea: { deep: 0x10283a, shal: 0x2e5a66, sky: 0x9aa8b2, amp: .42, foam: .45 },
    hemi: [0xd6dee6, 0x4a5258, 2.5], sun: [0xfff4e0, 3.0, [.45, .7, .35]], g: { uSat: .82, uCool: .06, uVig: .36, uGrain: .035, uCon: .06 } },
  ghost: { fog: [0x0e1a1e, 18, 160], sky: [0x04080a, 0x12201f, 0x0e1a1e], cl: [0x081012, 0x1a2a2a, .8], sea: { deep: 0x03090a, shal: 0x0c2222, sky: 0x1a2a2c, amp: .35, foam: .35 },
    hemi: [0x6a9a9a, 0x0e1616, 2.1], sun: [0x8ab4b4, 1.1, [-.3, .6, .4]], g: { uSat: .6, uCool: .3, uVig: .55, uGrain: .06, uCon: .12, uCA: .002 } },
  legend: { fog: [0xc8a878, 120, 800], sky: [0x9a8460, 0xe0c898, 0xc8a878], cl: [0xb09870, 0xf0dcb0, .45], sea: { deep: 0x2a3a3a, shal: 0x6a7a62, sky: 0xd8c098, amp: .25, foam: .3 },
    hemi: [0xffe8c0, 0x5a4a30, 2.4], sun: [0xffe0a8, 3.2, [.5, .55, .4]], g: { uSat: .6, uSepia: .55, uVig: .5, uGrain: .07, uCon: .1, uWarm: .1, uCA: .0015 } },
  fog: { glint: 0x3a3e42, fog: [0x6e7a82, 25, 260], sky: [0x4e5a62, 0x7e8a92, 0x6e7a82], cl: [0x5a666e, 0x8a969c, .9], sea: { deep: 0x0e1e26, shal: 0x2a4a52, sky: 0x7a868e, amp: .4, foam: .4 },
    hemi: [0xb8c4cc, 0x3a4248, 2.2], sun: [0xe8eef2, 1.6, [.3, .7, .4]], g: { uSat: .7, uCool: .12, uVig: .42, uGrain: .045, uCon: .06 } },
  dusk: { glint: 0x50586a, fog: [0x1c1e2e, 60, 600], sky: [0x070a18, 0x1e2238, 0x2a2638], cl: [0x0e1020, 0x2a2a40, .4], sea: { deep: 0x04080e, shal: 0x10202a, sky: 0x24283a, amp: .3, foam: .3 },
    hemi: [0x6a74a0, 0x0e1018, 2.0], sun: [0xaabadf, 2.0, [-.3, .45, -.6]], g: { uSat: .85, uCool: .16, uVig: .48, uGrain: .04, uCon: .08 }, stars: .8 },
  hold: { fog: [0x140e0a, 8, 40], sky: [0, 0, 0], cl: null, sea: null, hemi: [0xc8a880, 0x2a1e14, 1.0], sun: [0xffffff, 0, [.5, .5, .5]], g: { uSat: .8, uVig: .55, uGrain: .05, uCon: .1, uWarm: .08 } },
  lab: { fog: [0x0c0e12, 10, 50], sky: [0, 0, 0], cl: null, sea: null, hemi: [0x8a9ab0, 0x101216, 1.1], sun: [0xffffff, 0, [.5, .5, .5]], g: { uSat: .9, uVig: .5, uGrain: .04, uCon: .1, uCool: .06 } },
};
LOOKS.book = { ...LOOKS.hold, hemi: [0xffe6c0, 0x40301e, 1.4], g: { uSat: .5, uSepia: .8, uVig: .62, uGrain: .085, uCon: .16, uCA: .0025, uWarm: .1 } };
const G0 = { uSat: 1, uVig: .3, uFlash: 0, uCool: 0, uWarm: 0, uCA: .0006, uCon: 0, uSepia: 0, uGrain: .03, uLift: 0, uDark: 0 };
let SUNDIR = new THREE.Vector3(0, 1, 0);
function look(k) {
  const L = LOOKS[k];
  scene.fog.color.set(L.fog[0]); scene.fog.near = L.fog[1]; scene.fog.far = L.fog[2];
  skyU.uTop.value.set(L.sky[0]); skyU.uMid.value.set(L.sky[1]); skyU.uBot.value.set(L.sky[2]); skyU.uGlow.value = 0; skyU.uStars.value = L.stars || 0; skyU.uHz.value = .4;
  skyU.uClOn.value = L.cl ? 1 : 0; skyU.uFogC.value.set(L.fog[0]); if (L.cl) { cloudU.uC1.value.set(L.cl[0]); cloudU.uC2.value.set(L.cl[1]); cloudU.uCov.value = L.cl[2]; }
  sea.visible = !!L.sea; sky.visible = !!L.sea; if (L.sea) { seaSetup(L.sea); seaU.uSunC.value.set(L.glint ?? 0xfff2d8); }
  hemi.color.set(L.hemi[0]); hemi.groundColor.set(L.hemi[1]); hemi.intensity = L.hemi[2];
  sun.color.set(L.sun[0]); sun.intensity = L.sun[1]; SUNDIR.set(...L.sun[2]).normalize();
  for (const k2 in G0) grade.uniforms[k2].value = G0[k2];
  for (const k2 in L.g) grade.uniforms[k2].value = L.g[k2];
  bloom.strength = .32;
}
function flashes(t, list) { let f = 0; for (const t0 of list) f += pulse(t, t0, .045) + .75 * pulse(t, t0 + .14, .04) + .45 * pulse(t, t0 + .32, .07); return clamp(f); }

// ---------------------------------------------------------------- cameras
const mix3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
function orbit(tg, dist, yaw, pitch) { const y = yaw * D2R, p = pitch * D2R; return [tg[0] + dist * Math.sin(y) * Math.cos(p), tg[1] + dist * Math.sin(p), tg[2] + dist * Math.cos(y) * Math.cos(p)]; }
const CAMT = new THREE.Vector3();
function setCam(p, tg, fov = 38, t = 0, sh = 0) {
  const s = sh ? [Math.sin(t * 1.7) * .6 + Math.sin(t * 4.3 + 1) * .25, Math.sin(t * 2.1 + 2) * .5 + Math.sin(t * 5.1) * .2, Math.sin(t * 1.3 + 4) * .5].map((v) => v * sh) : [0, 0, 0];
  camera.fov = fov; camera.updateProjectionMatrix();
  camera.position.set(p[0] + s[0], p[1] + s[1], p[2] + s[2]);
  CAMT.set(tg[0] + s[0] * .4, tg[1] + s[1] * .4, tg[2] + s[2] * .4); camera.lookAt(CAMT);
}
function dolly(A, B, u, d, t, sh = 0, e = sm) { const k = e(clamp(u / d)); setCam(mix3(A[0], B[0], k), mix3(A[1], B[1], k), lerp(A[2] ?? 38, B[2] ?? A[2] ?? 38, k), t, sh); }
// a camera fixed to a ship: points in the ship's own frame, so it rides the swell with the deck
const onG = (G, p) => { G.updateMatrixWorld(true); return W4.set(...p).applyMatrix4(G.matrixWorld).toArray(); };
function shipDolly(G, A, B, u, d, t, sh = 0, e = sm) { const k = e(clamp(u / d)); setCam(onG(G, mix3(A[0], B[0], k)), onG(G, mix3(A[1], B[1], k)), lerp(A[2] ?? 38, B[2] ?? A[2] ?? 38, k), t, sh); }
function faceLight(P, k = 2.2, off = [0, 1.6, 1.8]) {
  P.base.getWorldPosition(W3); V.copy(camera.position).sub(W3).setY(0).normalize();
  fill.position.set(W3.x + V.x * off[2], W3.y + off[1], W3.z + V.z * off[2]); fill.intensity = k; fill.distance = 7;
}

// ---------------------------------------------------------------- ship states
function rig(G, st, t) {             // st: "adrift" (some canvas furled, the rest loose), "legend" (all set and crisp), "sailing"
  const S = G.userData.S;
  S.course.visible = st !== "adrift"; G.userData.furl.visible = st === "adrift";
  S.fjib.visible = st !== "adrift";
  const amp = st === "adrift" ? .22 : st === "legend" ? .02 : .06;
  let i = 0; for (const k in S) if (S[k].visible) flutter(S[k], t, amp, i++ * 1.7);
}
function people(v) { PEOPLE.forEach((P) => show(P, v)); }
const deckY = YD;

// ---------------------------------------------------------------- reset between shots
let SHADOW_EXT = 40;
function RESET() {
  MC.visible = true; DG.visible = false; YW.visible = false; HOLD.visible = LAB.visible = BOOK.visible = false;
  PEOPLE.forEach((P) => { show(P, false); setFace(P, {}); onShip(P, WORLD); });
  MC.userData.ship.visible = false; MC.userData.dav.forEach((b) => (b.visible = false)); MC.userData.chocks.visible = true; MC.userData.lash.visible = true; MC.userData.lg.material.color.set(0x000000);
  rain(0, V, 0); sprayOff(); smoke(0, V, [0, 0, 0], false); boltG.visible = false; beamMat.uniforms.uOn.value = 0;
  fill.intensity = 0; rim.intensity = 0; lamp.intensity = 0; headL.intensity = 0; poolL.forEach((l) => (l.intensity = 0));
  nineM.emissiveIntensity = 0; stain.visible = false; wisps(0, [0, 0, 0], false); flame(0);
  moonG.visible = false; SHADOW_EXT = 40; MC.userData.wheel.rotation.x = 0;
}
function inside(k, set) { look(k); MC.visible = false; set.visible = true; }

// ---------------------------------------------------------------- the shots
const MCH = .3;                         // the Mary Celeste's heading
const SHOTS = {
  drift(u, d, t) {                      // close over the empty wheel, then up and back: a ship adrift in the open ocean
    look("day"); ride(MC, 0, 0, t, MCH); rig(MC, "adrift", t); SHADOW_EXT = 30;
    MC.userData.wheel.rotation.x = Math.sin(t * .9) * .5;
    dolly([orbit([0, 4, 0], 96, -100, 2), [0, 15, 0], 36], [orbit([0, 4, 0], 70, -124, 7), [0, 14, 0], 34], u, d * 1.05, t, .25);
  },
  ghost(u, d, t) {                      // the legend's version: night, fog, the wheel turning by itself
    look("ghost"); ride(MC, 0, 0, t, MCH); rig(MC, "adrift", t); SHADOW_EXT = 12;
    MC.userData.wheel.rotation.x = t * 1.6; MC.userData.lg.material.color.set(0xffc070).multiplyScalar(2.2);
    poolL[0].position.set(...onG(MC, [-10.85, YD + 1.6, 1.1])); poolL[0].intensity = 12; poolL[0].distance = 9; poolL[0].color.set(0xffc890);
    shipDolly(MC, [[-15.6, YD + 2.4, -1.5], [-11.4, YD + 1.3, .3], 40], [[-15.1, YD + 2.3, -1.2], [-11.4, YD + 1.3, .3], 37], u, d, t, .05);
    grade.uniforms.uCA.value = .002 + .006 * pulse(u, .08, .12);
  },
  deigratia(u, d, t) {                  // from the Dei Gratia's bow: a sail on the horizon
    look("day"); DG.visible = true; ride(DG, 0, 0, t, 0); rig(DG, "sailing", t); ride(MC, 240, -60, t, MCH + 1.2); rig(MC, "adrift", t); SHADOW_EXT = 40;
    const k = sm(clamp(u / d));
    setCam(onG(DG, [11.6, 5.2, -2.4]), mix3([240, 10, -60], [240, 8, -60], k), lerp(36, 18, k), t, .15);
  },
  stern(u, d, t) {                      // the nameboard
    look("day"); ride(MC, 0, 0, t, MCH); rig(MC, "adrift", t); SHADOW_EXT = 20;
    shipDolly(MC, [[-31, 2.6, 4.0], [-15, 1.4, 0], 30], [[-28.5, 2.3, 2.2], [-15, 1.4, 0], 30], u, d, t, .1);
  },
  stores(u, d, t) {                     // water casks and stores, untouched
    look("day"); ride(MC, 0, 0, t, MCH); rig(MC, "adrift", t); SHADOW_EXT = 10;
    shipDolly(MC, [[-4.6, YD + 2.5, 3.0], [.2, YD + .35, 1.2], 40], [[-4.1, YD + 2.35, 3.1], [.3, YD + .35, 1.3], 38], u, d, t, .06);
  },
  empty(u, d, t) {                      // walking the empty deck towards the bow
    look("day"); ride(MC, 0, 0, t, MCH); rig(MC, "adrift", t); SHADOW_EXT = 18;
    shipDolly(MC, [[-11, YD + 1.7, -2.5], [6, YD + 2.4, .6], 44], [[-8.6, YD + 1.65, -2.5], [8, YD + 2.8, .6], 42], u, d, t, .1);
  },
  family(u, d, t, c) {                  // the ten aboard: Briggs, Sarah, Sophia, then seven crew; then the deck is empty
    look("day"); ride(MC, 0, 0, t, MCH); rig(MC, "adrift", t); SHADOW_EXT = 8;
    const m = c.marks, T = (k) => (m[k] ?? 0) - c.s;
    const gone = u > d - .42;
    const place = (P, x, z, ry, extra = {}) => { onShip(P, MC); show(P, !gone); applyPose(P, pose({ x, z, y: YD, abs: true, ry, ...extra })); };
    if (u < T("n2")) {
      place(briggs, -9.0, -2.45, Math.PI / 2 - .2, { a: [[.1, .12, .3], [.1, .12, .3]] }); setFace(briggs, { mouth: "smile" });
      shipDolly(MC, [[-6.0, YD + 1.85, -2.6], [-9.0, YD + 1.72, -2.45], 30], [[-6.5, YD + 1.82, -2.6], [-9.0, YD + 1.72, -2.45], 28], u, T("n2"), t, .03);
      faceLight(briggs, 2.4);
    } else if (u < T("n3")) {
      place(sarah, -8.9, 2.55, Math.PI / 2 + .2, { a: [[.25, .1, 1.2], [.25, .1, 1.2]] }); setFace(sarah, { mouth: "smile" });
      shipDolly(MC, [[-5.9, YD + 1.75, 2.5], [-8.9, YD + 1.66, 2.55], 30], [[-6.3, YD + 1.72, 2.5], [-8.9, YD + 1.66, 2.55], 28], u - T("n2"), T("n3") - T("n2"), t, .03);
      faceLight(sarah, 2.4);
    } else if (u < T("n4")) {
      place(sophia, -8.5, 2.05, Math.PI / 2 + .15, { a: [[.3, .5, .4], [.3, .5, .4]] }); setFace(sophia, { mouth: "smile", eyes: "happy" });
      place(sarah, -8.75, 2.75, Math.PI / 2 + .3, { a: [[.25, .1, 1.2], [.25, .1, 1.2]] }); setFace(sarah, { mouth: "smile" });
      shipDolly(MC, [[-3.9, YD + 1.45, 2.3], [-8.6, YD + 1.2, 2.4], 32], [[-4.2, YD + 1.42, 2.3], [-8.6, YD + 1.2, 2.4], 31], u - T("n3"), T("n4") - T("n3"), t, .03);
      faceLight(sophia, 2.2, [0, 1.0, 1.4]);
    } else {
      crew.forEach((P, i) => { const back = i < 4, j = back ? i : i - 4; place(P, back ? 7.25 : 8.0, back ? -.93 + j * .62 : -.62 + j * .62, Math.PI / 2 + (back ? (j - 1.5) : (j - 1)) * -.08); setFace(P, { mouth: i % 3 ? "smile" : "flat" }); });
      shipDolly(MC, [[14.6, YD + 2.9, .25], [7.6, YD + 1.3, 0], 36], [[14.2, YD + 2.85, .25], [7.6, YD + 1.3, 0], 35], u - T("n4"), d - T("n4"), t, .04);
      fill.position.set(...onG(MC, [11, YD + 2.8, 0])); fill.intensity = 3.2; fill.distance = 9;
    }
    grade.uniforms.uFlash.value += .7 * pulse(u, d - .42, .06);
  },
  storyship(u, d, t) {                  // the legend: everything in its place, boats on deck and on the davits, golden light
    look("legend"); ride(MC, 0, 0, t, MCH); rig(MC, "legend", t);
    MC.userData.ship.visible = true; MC.userData.lash.visible = false; MC.userData.dav.forEach((b) => (b.visible = true)); SHADOW_EXT = 40;
    dolly([orbit([0, 7, 0], 80, -62, 5), [-2, 11, 0], 36], [orbit([0, 7, 0], 72, -50, 7), [-2, 11, 0], 34], u, d, t, .15);
  },
  doyle(u, d, t) {                      // where it comes from: an 1884 short story
    inside("book", BOOK); SUNDIR.set(.3, 1, .2);
    lamp.position.set(-1.1, KY + 1.7, .9); lamp.target.position.set(-.2, KY, 0); lamp.intensity = 6; lamp.distance = 5; lamp.angle = .8; lamp.color.set(0xffd8a0);
    dolly([[-.3, KY + 1.45, .97], [-.3, KY + .03, .03], 34], [[-.3, KY + 1.3, .84], [-.3, KY + .03, .01], 32], u, d, t, .01);
  },
  chocks(u, d, t) {                     // the real ship: the boat's chocks on the main hatch, empty
    look("day"); ride(MC, 0, 0, t, MCH); rig(MC, "adrift", t); SHADOW_EXT = 8;
    shipDolly(MC, [[-6.6, YD + 3.3, 2.9], [-1.3, YD + .5, 0], 36], [[-6.0, YD + 3.1, 2.6], [-1.3, YD + .5, 0], 34], u, d, t, .05);
    fill.position.set(...onG(MC, [-3.4, YD + 2.6, 1.2])); fill.intensity = 4; fill.distance = 8;
  },
  leave(u, d, t) {                      // the boat pulls away from the ship
    look("fog"); ride(MC, 0, 0, t, MCH); rig(MC, "adrift", t); SHADOW_EXT = 40;
    YW.visible = true; const bx = -24 - u * 1.4, bz = 14 + u * 1.2; ride(YW, bx, bz, t, -2.43, .6); row(YW, t, true); inBoat(YW, t);
    dolly([[-44, 17, 46], [-19, 3, 9], 34], [[-45, 16, 46], [-21, 3, 11], 32], u, d, t, .2);
  },
  hold(u, d, t) {                       // 1,701 barrels of alcohol
    inside("hold", HOLD);
    poolL[0].position.set(-2, HY + 2.6, 0); poolL[0].intensity = 14; poolL[0].distance = 14; poolL[0].color.set(0xffb060);
    poolL[1].position.set(5, HY + 2.6, 0); poolL[1].intensity = 8; poolL[1].distance = 12; poolL[1].color.set(0xffb060);
    lamp.position.set(4, HY + 3.4, 0); lamp.target.position.set(3, HY, 0); lamp.intensity = 30; lamp.distance = 8; lamp.angle = .6; lamp.color.set(0xdfe8f0);
    dolly([[8.8, HY + 1.7, -.7], [-1, HY + .7, 2.6], 42], [[6.8, HY + 1.6, -.7], [-3, HY + .7, 2.6], 40], u, d, t, .04);
  },
  nine(u, d, t) {                       // nine of them arrived empty
    SHOTS.hold(u + 3, d + 3, t);
    nineM.emissiveIntensity = .35 * ss(u, .1, .5) * (.75 + .25 * Math.sin(t * 6));
    dolly([[5.4, HY + 3.1, -.2], [.4, HY + .9, 1.85], 40], [[4.6, HY + 3.0, -.1], [.4, HY + .9, 1.85], 38], u, d, t, .03);
  },
  redoak(u, d, t) {                     // red oak: more porous; the seam weeps and the spirit evaporates
    SHOTS.hold(u + 4, d + 4, t);
    const B = NINE[0]; stain.visible = true; stain.position.set(B[0] + .05, B[1] + .1, B[2] - .325); stain.rotation.set(0, Math.PI, 0); stain.scale.setScalar(1 + u * .08);
    wisps(t, [B[0], B[1] + .25, B[2] - .3], true); nineM.emissiveIntensity = .08;
    poolL[2].position.set(B[0] + .6, B[1] + .8, B[2] - 1.4); poolL[2].intensity = 3; poolL[2].distance = 4; poolL[2].color.set(0xffd0a0);
    dolly([[B[0] + 1.3, B[1] + .7, B[2] - 2.7], [B[0], B[1] + .3, B[2]], 34], [[B[0] + 1.1, B[1] + .6, B[2] - 2.3], [B[0], B[1] + .3, B[2]], 32], u, d, t, .015);
  },
  lab(u, d, t) {                        // 2006: a clear model of the hold, paper cubes for barrels, butane for the fumes
    inside("lab", LAB);
    lamp.position.set(.6, LY + 4, 2.2); lamp.target.position.set(0, BY, 0); lamp.intensity = 12; lamp.distance = 9; lamp.angle = .5; lamp.color.set(0xe8f0ff);
    rim.position.set(-2, LY + 2, -1.8); rim.intensity = 4; rim.distance = 6; rim.color.set(0x7aa0ff);
    dolly([[2.7, BY + 1.15, 2.0], [-.2, BY + .2, 0], 40], [[2.3, BY + 1.0, 1.7], [-.2, BY + .2, 0], 38], u, d, t, .02);
  },
  flame(u, d, t) {                      // a wave of flame; behind it, cool air: no soot, nothing scorched
    SHOTS.lab(u + 5, d + 5, t);
    const k = clamp((u - .25) / 1.15), fx = flame(k);
    const on = k > 0 && k < 1;
    poolL[0].position.set(fx, BY + .3, 0); poolL[0].intensity = on ? 7 : 0; poolL[0].distance = 3; poolL[0].color.set(0xff9a40);
    grade.uniforms.uFlash.value += .06 * pulse(u, .3, .12);
    dolly([[2.2, BY + .9, 1.5], [-.2, BY + .2, 0], 40], [[1.0, BY + .42, .72], [-.3, BY + .12, 0], 36], u, d, t, .02, (x) => ss(x, .45, 1));
  },
  theory(u, d, t) {                     // ten people in one small boat, rowing away from a ship that was not sinking
    look("fog"); seaSetup({ ...LOOKS.fog.sea, amp: .2 }); MC.visible = false; YW.visible = true; ride(YW, 0, 0, t, 0, .2); row(YW, t, true); SHADOW_EXT = 6;   // a calmer swell: the boat must never look swamped
    inBoat(YW, t);
    shipDolly(YW, [[-6.9, 4.0, .3], [-.6, .6, 0], 39], [[-6.4, 3.8, .25], [-.6, .6, 0], 37], u, d, t, .12);
    fill.position.set(...onG(YW, [-3.2, 2.4, 0])); fill.intensity = 3.4; fill.distance = 8;
  },
  gone(u, d, t) {                       // the ship, alone in the fog
    look("fog"); ride(MC, 0, 0, t, MCH); rig(MC, "adrift", t);
    dolly([[-120, 2.2, 70], [0, 8, 0], 28], [[-112, 2.0, 66], [0, 8, 0], 27], u, d, t, .25);
  },
  end(u, d, t) {                        // dusk: the ship sails on without them
    look("dusk"); ride(MC, 0, 0, t, MCH); rig(MC, "adrift", t); moonG.visible = true;
    dolly([orbit([0, 6, 0], 165, -112, 2), [0, 33, 0], 30], [orbit([0, 6, 0], 156, -108, 2), [0, 33, 0], 30], u, d, t, .2);
    moonG.position.copy(camera.position).add(V.set(-.06, .14, -1).normalize().applyQuaternion(camera.quaternion).multiplyScalar(320)); moonG.lookAt(camera.position); moonG.scale.setScalar(10);
  },
};
const sitA = (surf) => surf + .07 - (HIP + .95 * .38);
function inBoat(G, t) {               // ten aboard the yawl: Briggs at the stern, Sarah and Sophia, four at the oars, three in the bow; all facing aft
  const sit = (P, x, z, ry, extra = {}, kid = false) => { onShip(P, G); show(P, true); applyPose(P, pose({ x, z, y: (kid ? sitY(.21) : sitA(.21)), abs: true, ry, ...SIT, ...extra })); };
  sit(briggs, -2.4, -.42, -Math.PI / 2 + .25, { a: [[.6, .3, .4], [.3, .1, .6]] }); setFace(briggs, { mouth: "flat" });
  sit(sarah, -1.3, .38, -Math.PI / 2, { a: [[.7, .2, 1.3], [.7, .2, 1.3]] }); setFace(sarah, { mouth: "flat" });
  sit(sophia, -1.3, -.3, -Math.PI / 2 + .15, { hp: -.15 }, true); setFace(sophia, { mouth: "o", eyes: "wide" });
  const ph = t * 3.2;
  crew.slice(0, 4).forEach((P, i) => { sit(P, [-.2, -.2, 1.0, 1.0][i], [.42, -.42, .42, -.42][i], -Math.PI / 2, { lean: .15 + Math.sin(ph) * .22, a: [[.9 + Math.sin(ph) * .4, .1, .5], [.9 + Math.sin(ph) * .4, .1, .5]] }); setFace(P, { mouth: "flat" }); });
  crew.slice(4).forEach((P, i) => { sit(P, 2.1, [-.5, 0, .5][i], -Math.PI / 2); setFace(P, { mouth: "flat" }); });
}
function row(G, t, on) { for (const [p, s] of G.userData.oars) { const ph = t * 3.2; p.rotation.set(0, Math.sin(ph) * .5 * s, (on ? -.25 + Math.cos(ph) * .2 : -.3) * s); } }

// ---------------------------------------------------------------- canvas textures (built after the fonts load)
function TEXTURES(T) {
  const board = (txt) => pix(1024, 176, (g, w, h) => {
    g.fillStyle = "#14110e"; g.fillRect(0, 0, w, h); g.strokeStyle = "#b8924a"; g.lineWidth = 6; g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#e2bc6a"; g.font = "800 104px Manrope, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, w / 2, h / 2 + 6);
  });
  T.mcName = board("MARY CELESTE"); T.dgName = board("DEI GRATIA");
  const paper = (g, w, h) => { g.fillStyle = "#ecdfbf"; g.fillRect(0, 0, w, h); for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(120,90,50,${hash(k) * .05})`; g.fillRect(hash(k * 3) * w, hash(k * 7) * h, 3, 3); } };
  const scrib = (g, x, y, len, s) => { g.lineWidth = 2.4; g.strokeStyle = "#3a2a1a"; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < len; k += 7) g.lineTo(x + k, y - 3 - Math.abs(Math.sin(k * .19 + s)) * 7 * (hash(k + s) > .15 ? 1 : 0)); g.stroke(); };
  T.pageL = pix(620, 860, (g, w, h) => {
    paper(g, w, h); g.fillStyle = "#2a1c10"; g.textAlign = "center";
    g.font = "64px ISerif, serif"; g.fillText("J. Habakuk", w / 2, 150); g.fillText("Jephson's", w / 2, 222); g.fillText("Statement", w / 2, 294);
    g.fillRect(w / 2 - 90, 336, 180, 3); g.font = "40px ISerif, serif"; g.fillText("1884", w / 2, 396);
    for (let r = 0; r < 9; r++) scrib(g, 70, 470 + r * 40, 440 + hash(r) * 30, r);
  });
  T.pageR = pix(620, 860, (g, w, h) => {
    paper(g, w, h);
    for (let r = 0; r < 18; r++) { if (r === 5) { g.fillStyle = "#2a1c10"; g.font = "italic 44px ISerif, serif"; g.textAlign = "left"; g.fillText("the Marie Celeste", 60, 80 + r * 42); continue; } scrib(g, 60, 80 + r * 42, 470 + hash(r * 5) * 30, r * 2); }
  });
}
