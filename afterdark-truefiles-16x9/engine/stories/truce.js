// ================================================================ TRUE FILE 09: THE NIGHT THE WAR STOPPED (the Christmas Truce, 1914)
// Sets, far apart in one world and shown one at a time: the front at the origin (the British trench at z +18, the German
// trench at z -18, no man's land between, wire, craters and shattered trees; the German parapet carries the little
// Christmas trees), the British dugout (x 600), the Vatican study (x -600), the generals' chateau (z 600) and the map desk
// (z -600, also the newspaper, the calendar, the orders and the brass gift box).

const PV = new THREE.Vector3(), RV = new THREE.Vector3(), UPV = new THREE.Vector3(0, 1, 0);
const F2 = (w, p) => (PORT ? p : w);
function rod(a, b, r, c, parent, cast = false) {        // a thin rod between two points (wire, poles, branches)
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz);
  const o = new THREE.Mesh(GEO[`rod${r}`] ??= new THREE.CylinderGeometry(r, r, 1, 6), c && c.isMaterial ? c : pm(c, { roughness: .8 })); o.scale.y = Math.max(.001, L);
  o.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); o.quaternion.setFromUnitVectors(UPV, RV.set(dx, dy, dz).normalize());
  o.castShadow = cast; parent.add(o); return o;
}
const lateM = (key, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, ...o }); LATE.push([m, key]); return m; };
function sunGlow(dir, c, k = 1) { skyU.uGlowD.value.set(...dir); skyU.uGlowC.value.set(c); skyU.uGlow.value = k; }
const use = (...g) => g.forEach((s) => (s.visible = true));
function moonAt(dir, s = 12) { moonG.visible = true; RV.set(...dir).normalize(); moonG.position.copy(camera.position).addScaledVector(RV, 400); moonG.lookAt(camera.position); moonG.scale.setScalar(s); }
const at = (F) => { F.base.updateMatrixWorld(true); return F.head.localToWorld(PV.set(0, HH / 2, 0)).toArray(); };
function keyOn(F, k, c = 0xfff0dc, d = 1.8, h = .3, side = 0, L = PL[2]) {
  const p = at(F); RV.copy(camera.position).sub(PV.set(...p)).setY(0).normalize(); const sx = -RV.z * side, sz = RV.x * side;
  pl(L, p[0] + (RV.x + sx) * d, p[1] + h, p[2] + (RV.z + sz) * d, k, c, 6);
}
function frame(p, tg, fov, t, sh, sx = 0, sy = 0) {    // aim so that the point tg lands at (sx, sy) on screen (-1..1, right and up)
  const D = Math.hypot(tg[0] - p[0], tg[1] - p[1], tg[2] - p[2]); RV.set(tg[0] - p[0], tg[1] - p[1], tg[2] - p[2]).normalize();
  const R = new THREE.Vector3().crossVectors(RV, UPV).normalize(), U = new THREE.Vector3().crossVectors(R, RV), tv = Math.tan(fov * D2R / 2), th = tv * W / H;
  setCam(p, [tg[0] - R.x * sx * D * th - U.x * sy * D * tv, tg[1] - R.y * sx * D * th - U.y * sy * D * tv, tg[2] - R.z * sx * D * th - U.z * sy * D * tv], fov, t, sh);
}
function holdIn(F, obj, o = {}) { obj.visible = true; F.base.updateMatrixWorld(true); F.arm[o.arm ?? 1].localToWorld(PV.set(o.x ?? 0, o.y ?? -.75, o.z ?? .1)); obj.position.copy(PV); obj.rotation.set(o.rx ?? 0, F.base.rotation.y + (o.ry ?? 0), o.rz ?? 0, "YXZ"); }
const mixc = (a, b, k) => tmpC.set(a).lerp(new THREE.Color(b), k).getHex();

// ---------------------------------------------------------------- the front (origin): ground, two trenches, parapets, wire, craters, trees
const FRONT = grp(WORLD);
const BZ = 18.25, GZ = -18.25;                  // trench centres (British south at +z, German north at -z)
const FLOOR = -1.42, STEP = -.25;                // the duckboards and the fire step
const mudM = new THREE.MeshStandardMaterial({ color: 0x4a3a2c, roughness: .95, flatShading: true });
const mudD = new THREE.MeshStandardMaterial({ color: 0x3a2c22, roughness: .95, flatShading: true });
for (const [w, d, z] of [[240, 32, 0], [240, 90, 65.5], [240, 90, -65.5]]) { const g = new THREE.Mesh(new THREE.BoxGeometry(w, 2, d), mudM); g.position.set(0, -1, z); g.receiveShadow = true; FRONT.add(g); }
for (const z of [BZ, GZ]) { const f = new THREE.Mesh(new THREE.BoxGeometry(240, .4, 4.5), mudD); f.position.set(0, -1.95, z); f.receiveShadow = true; FRONT.add(f); }
const revTex = pix(256, 128, (g, w, h) => { g.fillStyle = "#5a4430"; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 16) { g.fillStyle = `rgba(30,20,10,${.3 + hash(y) * .3})`; g.fillRect(0, y, w, 2); } for (let x = 0; x < w; x += 64) { g.fillStyle = "#3a2a1c"; g.fillRect(x, 0, 6, h); } });
const revM = new THREE.MeshStandardMaterial({ map: rep(revTex, 60, 1), roughness: .9 });
for (const [z, ry] of [[16.01, 0], [20.49, Math.PI], [-16.01, Math.PI], [-20.49, 0]]) plane(240, 1.75, revM, 0, -.88, z, 0, ry, FRONT);
{ const r = new THREE.Mesh(new THREE.RingGeometry(105, 880, 48, 1), mudM); r.rotation.x = -Math.PI / 2; r.position.y = -.03; r.receiveShadow = true; FRONT.add(r); }
const TWATER = [BZ, GZ].map((z) => waterB(FRONT, 240, 4.4, 0, -1.55, z, 0x2a3236, [60, 2]));
const slatTex = pix(128, 128, (g, w, h) => { g.fillStyle = "#6a5236"; g.fillRect(0, 0, w, h); g.fillStyle = "#1a140c"; for (let x = 0; x < w; x += 32) g.fillRect(x + 22, 0, 10, h); });
const slatM = new THREE.MeshStandardMaterial({ map: slatTex, roughness: .85 });
const DUCK = new THREE.InstancedMesh(new THREE.BoxGeometry(1.9, .08, .95), slatM, 160); { let i = 0; for (const z of [BZ + .35, GZ - .35]) for (let x = -79; x < 79; x += 2) { M4.compose(PP.set(x, FLOOR - .04, z), Q.set(0, 0, 0, 1), SC.set(1, 1, 1)); DUCK.setMatrixAt(i++, M4); } DUCK.count = i; } DUCK.receiveShadow = DUCK.castShadow = true; FRONT.add(DUCK);
for (const z of [16.4, -16.4]) { const s = new THREE.Mesh(new THREE.BoxGeometry(240, 1.45, .8), mudD); s.position.set(0, -.975, z); s.receiveShadow = s.castShadow = true; FRONT.add(s); }
const bagM = new THREE.MeshStandardMaterial({ color: 0x8a7a5a, roughness: .9 });
const BAGS = new THREE.InstancedMesh(rbg(.92, .3, .5, .1), bagM, 1200); { let i = 0; const col = new THREE.Color();
  for (const z of [15.6, -15.6]) for (let c = 0; c < 4; c++) for (let x = -78; x < 78; x += .95) { if (c === 3 && hash(x * 3 + z) > .55) continue;
    M4.compose(PP.set(x + (c % 2) * .47 + (hash(x + c) - .5) * .06, .15 + c * .29, z + (hash(x * 7 + c) - .5) * .08), Q.setFromAxisAngle(UPV, (hash(x * 5 + c) - .5) * .12), SC.set(1, 1, 1)); BAGS.setMatrixAt(i, M4);
    BAGS.setColorAt(i, col.set(0xffffff).multiplyScalar(.82 + hash(x * 11 + c) * .22)); i++; }
  for (const z of [21.0, -21.0]) for (let x = -78; x < 78; x += .95) { M4.compose(PP.set(x, .15, z), Q.set(0, 0, 0, 1), SC.set(1, 1, 1)); BAGS.setMatrixAt(i, M4); BAGS.setColorAt(i, col.set(0xffffff).multiplyScalar(.85)); i++; }
  BAGS.count = i; } BAGS.castShadow = BAGS.receiveShadow = true; BAGS.frustumCulled = false; FRONT.add(BAGS);
// wire: posts in two belts in front of each trench, three strands, gaps here and there
const wireM = pm(0x2a2622, { roughness: .6, metalness: .3 });
const POSTS = []; for (const z of [11.5, 9.8, -11.5, -9.8]) for (let x = -70; x <= 70; x += 3.2) if (Math.abs(x - 6) > 3 && Math.abs(x + 22) > 2.5) POSTS.push([x + (hash(x + z) - .5) * .6, z + (hash(x * 3 + z) - .5) * .5]);
const POSTI = new THREE.InstancedMesh(new THREE.BoxGeometry(.1, 1.2, .1), pm(0x4a3a2a), POSTS.length); POSTS.forEach(([x, z], i) => { M4.compose(PP.set(x, .55, z), Q.setFromAxisAngle(ZAX, (hash(x) - .5) * .25), SC.set(1, 1, 1)); POSTI.setMatrixAt(i, M4); }); POSTI.castShadow = true; FRONT.add(POSTI);
for (const z of [11.5, 9.8, -11.5, -9.8]) for (const [a, b] of [[-70, 3], [9, 70], [-70, -24.5], [-19.5, 3]]) { if (b <= a) continue; for (const y of [.3, .65, 1.0]) rod([a, y + hash(a + y) * .06, z], [b, y, z], .012, wireM, FRONT); }
// craters with frozen water, low mounds
const craterM = new THREE.MeshStandardMaterial({ color: 0x23292c, roughness: .15, metalness: .2 });
const CRATERS = [[-14, 2, 2.2], [10, -4, 1.8], [24, 5, 2.6], [-30, -3, 2.0], [-4, -7, 1.4], [34, -6, 1.6], [-40, 6, 2.4], [16, 13.6, 1.2], [-22, -13.5, 1.2], [3, 4.5, 1.1], [44, 1, 2.2], [-52, -1, 1.8]];
for (const [x, z, r] of CRATERS) { const w = new THREE.Mesh(new THREE.CircleGeometry(r, 18), craterM); w.rotation.x = -Math.PI / 2; w.position.set(x, .03, z); FRONT.add(w);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(r + .25, .35, 5, 18), mudM); rim.rotation.x = Math.PI / 2; rim.scale.set(1, 1, .45); rim.position.set(x, .02, z); rim.receiveShadow = true; FRONT.add(rim); }
// shattered trees (Plugstreet Wood behind the British line, a few stumps between) and a ruined brewery behind the German line
const stumpM = pm(0x3a3028, { roughness: .9 });
const STUMPS = []; for (let i = 0; i < 46; i++) { const side = i < 24 ? 1 : -1, x = -70 + hash(i * 3.3) * 140, z = side * (30 + hash(i * 7.1) * 38); STUMPS.push([x, z, 3 + hash(i * 1.7) * 6]); }
STUMPS.push([-8, 3, 2.6], [27, -3, 3.4], [-26, 8, 2.0], [38, 9, 2.8]);
STUMPS.forEach(([x, z, h], i) => { const tr = grp(FRONT, x, 0, z, hash(i) * 6); rod([0, 0, 0], [(hash(i * 5) - .5) * .5, h, 0], .18 + hash(i * 9) * .1, stumpM, tr, true);
  for (let k = 0; k < (h > 4 ? 3 : 1); k++) { const y = h * (.45 + k * .18); rod([0, y, 0], [Math.cos(k * 2.3 + i) * (1 + hash(i + k)), y + .6 + hash(k * 3 + i) * .6, Math.sin(k * 2.3 + i) * (1 + hash(i + k))], .06, stumpM, tr, true); } });
const brickTex = pix(256, 256, (g, w, h) => { g.fillStyle = "#7a4a3a"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(220,200,180,.3)"; g.lineWidth = 2; for (let y = 0; y < h; y += 16) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); for (let x = (y / 16) % 2 * 16; x < w; x += 32) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 16); g.stroke(); } } });
const brickM = new THREE.MeshStandardMaterial({ map: rep(brickTex, 4, 2), roughness: .9 });
const BREW = grp(FRONT, 18, 0, -40); { const b = new THREE.Mesh(new THREE.BoxGeometry(14, 7, 8), brickM); b.position.y = 3.5; b.castShadow = b.receiveShadow = true; BREW.add(b);
  const ch = new THREE.Mesh(new THREE.BoxGeometry(1.4, 14, 1.4), brickM); ch.position.set(5, 7, -2); ch.castShadow = true; BREW.add(ch);
  for (let k = 0; k < 4; k++) bx(1.4, 2, .2, 0x14161c, -4.5 + k * 3, 3.6, 4.02, BREW, false); bx(8, .5, 9, 0x3a2a24, -2.5, 7.2, 0, BREW).rotation.z = .1; }
// distant flashes: little bursts on the horizon behind each line, and their glow on the sky
const flashM = new THREE.MeshBasicMaterial({ color: 0xffc080, transparent: true, opacity: 0, depthWrite: false, fog: false, blending: THREE.AdditiveBlending });
const FLASHES = [0, 1, 2, 3, 4].map((i) => { const m = new THREE.Mesh(new THREE.CircleGeometry(1, 16), flashM.clone()); m.renderOrder = -5; WORLD.add(m); m.visible = false; return m; });
function flashes(t, k = 1, side = -1) {         // a slow, irregular rhythm of far-off flashes (never near anyone)
  let g = 0;
  FLASHES.forEach((m, i) => {
    const per = 2.3 + hash(i * 3.7) * 2.6, ph = (t + hash(i) * 9) / per, n = Math.floor(ph), f = ph - n, a = Math.exp(-(((f - .1) / .05) ** 2)) * (hash(n * 7 + i) > .35 ? 1 : 0);
    const ang = (hash(n * 13 + i) - .5) * 1.6 + (side < 0 ? Math.PI : 0); m.visible = k > 0;
    m.position.set(Math.sin(ang) * 320, 3 + hash(n + i) * 4, Math.cos(ang) * 320); m.lookAt(camera.position); m.scale.set(9 + 6 * a, 3 + 3 * a, 1); m.material.opacity = a * k;
    if (a > g) { g = a; skyU.uGlowD.value.set(Math.sin(ang), .03, Math.cos(ang)); }
  });
  skyU.uGlowC.value.set(0xff9a50); skyU.uGlow.value = g * .9 * k; return g;
}
// the little Christmas trees on the German parapet, each with its candles
const TREES = [];
const needleM = pm(0x1f4a2c, { roughness: .8 }), trunkM = pm(0x4a3020);
function makeTree(parent, x, y, z, s = 1) {
  const g = grp(parent, x, y, z); g.scale.setScalar(s);
  rb(.12, .3, .12, .03, trunkM, 0, .15, 0, g); rb(.34, .14, .34, .04, 0x6a4a30, 0, .05, 0, g);
  for (const [r, h, yy] of [[.5, .55, .5], [.38, .5, .82], [.25, .45, 1.1]]) { const c = new THREE.Mesh(GEO[`cone${r}`] ??= new THREE.ConeGeometry(r, h, 7), needleM); c.position.y = yy; c.castShadow = true; g.add(c); }
  const fm2 = new THREE.MeshBasicMaterial({ color: 0xffc46a, fog: false }), lit = [];
  for (let k = 0; k < 9; k++) { const a = k * 2.39 + x, lev = k % 3, r = [.4, .3, .19][lev], yy = [.42, .74, 1.02][lev];
    const cd = bx(.035, .09, .035, 0xf4f0e6, Math.cos(a) * r, yy + .02, Math.sin(a) * r, g, false); const fl = new THREE.Mesh(GEO.flame ??= new THREE.SphereGeometry(.035, 6, 4), fm2); fl.position.set(Math.cos(a) * r, yy + .1, Math.sin(a) * r); fl.scale.set(.8, 1.4, .8); g.add(fl); lit.push(fl); }
  const star = rb(.09, .09, .03, .02, 0xe8c860, 0, 1.36, 0, g, false);
  g.userData = { fm: fm2, lit, star }; return g;
}
for (let i = 0; i < 15; i++) TREES.push(makeTree(FRONT, -42 + i * 6 + (hash(i) - .5) * 1.2, 1.1, -15.55));
function treesLit(k, t, near = []) {            // k 0..1: trees light up one by one from the middle out; flames flicker
  TREES.forEach((g, i) => { const order = Math.abs(i - 7) / 8; const on = k > order + .02; g.userData.lit.forEach((f, j) => (f.visible = on && (k > order + .06 || j % 2 === 0)));
    g.userData.fm.color.setRGB(1, .77, .42).multiplyScalar((on ? 1.6 : 0) * (.85 + .15 * Math.sin(t * 9 + i * 3) * Math.sin(t * 5.7 + i))); });
}
const CARRY = [0, 1].map(() => { const g = makeTree(WORLD, 0, 0, 0, .8); g.userData.lit.forEach((f) => (f.visible = false)); g.visible = false; return g; });

// ---------------------------------------------------------------- the men of 1914: British in khaki, Germans in field grey (colours and shapes only)
const SKIN = [0xf2c9a0, 0xe8b890, 0xd8a47c, 0xf0c8a4, 0xe0b088, 0xc89070];
const KHAKI = 0x8a7a50, KHAKI2 = 0x7a6c46, GREY = 0x6d7465, GREY2 = 0x5c6157;
function capBR(F, c = 0x7d6e46) { rb(HW + .1, .2, HD + .1, .08, c, 0, HH + .07, -.01, F.head); bx(HW - .02, .04, .2, 0x3a2a1a, 0, HH - .01, HD / 2 + .07, F.head); }
function capGE(F, visor = false) { rb(HW + .08, .2, HD + .08, .08, GREY, 0, HH + .08, -.01, F.head); bx(HW + .1, .07, HD + .1, 0xa8443a, 0, HH + .0, -.01, F.head); if (visor) bx(HW - .04, .04, .2, 0x1a1a1a, 0, HH - .04, HD / 2 + .07, F.head); }
function helmGE(F) { rb(HW + .14, .3, HD + .16, .13, 0x5e6252, 0, HH + .1, -.01, F.head); bx(HW - .02, .04, .18, 0x3a3a32, 0, HH - .03, HD / 2 + .07, F.head); const sp = new THREE.Mesh(GEO.spike ??= new THREE.ConeGeometry(.06, .22, 6), pm(0x5e6252)); sp.position.set(0, HH + .36, 0); sp.castShadow = true; F.head.add(sp); }
function scarf(F, c) { rb(TW * .78, .14, TD + .08, .06, c, 0, TOR - .02, 0, F.torso); rb(.16, .34, .05, .03, c, .18, TOR - .24, TD / 2 + .03, F.torso); }
const BR = [0, 1, 2, 3, 4, 5, 6].map((i) => { const coat = i % 3 === 1;
  const F = makeBlock({ top: KHAKI, sleeve: coat ? KHAKI2 : KHAKI, coat: coat ? KHAKI2 : undefined, pants: 0x6e6244, skin: SKIN[[0, 1, 3, 2, 4, 5, 0][i]], hair: "short", hairC: [0x3a2618, 0x8a5a2a, 0x2a1a10, 0x6a4a2a, 0x1a1410, 0x4a3222, 0xa87a4a][i], shoe: 0x3a2a1a, seed: 10 + i });
  capBR(F); if (i === 0 || i === 3 || i === 5) scarf(F, [0x9a2a2a, 0, 0, 0x2a4a3a, 0, 0x5a4a8a][i]); return F; });
const GE = [0, 1, 2, 3, 4, 5, 6].map((i) => { const coat = i % 3 === 2;
  const F = makeBlock({ top: GREY, sleeve: coat ? GREY2 : GREY, coat: coat ? GREY2 : undefined, pants: GREY2, skin: SKIN[[3, 0, 2, 1, 5, 4, 3][i]], hair: "short", hairC: [0xc8a060, 0x3a2618, 0x8a6a3a, 0x2a1a10, 0x5a3a20, 0xa88a5a, 0x2a2018][i], shoe: 0x2a2420, seed: 30 + i });
  if (i === 2 || i === 5) helmGE(F); else capGE(F); return F; });
const CAPT = makeBlock({ top: 0x8e7e54, pants: 0x7a6a48, skin: 0xecc09a, hair: "short", hairC: 0x5a3a22, shoe: 0x2a1a10, seed: 51 });
capBR(CAPT, 0x8e7e54); { const b = rb(.08, TOR + .1, .03, .01, 0x5a3418, .02, TOR / 2, TD / 2 + .02, CAPT.torso); b.rotation.z = .6; rb(TW + .02, .08, TD + .02, .02, 0x5a3418, 0, .12, 0, CAPT.torso); }
const GCAPT = makeBlock({ top: GREY, pants: GREY2, skin: 0xf0c8a4, hair: "short", hairC: 0xd8c8a0, shoe: 0x141414, seed: 53 }); capGE(GCAPT, true);
const POPE = makeBlock({ top: 0xf6f4ee, coat: 0xf6f4ee, pants: 0xf6f4ee, skin: 0xf0c8a8, hair: "short", hairC: 0x8a8a8a, shoe: 0x9a2a2a, seed: 61 });
rb(.44, .1, .42, .05, 0xf8f8f4, 0, HH + .08, -.04, POPE.head); rb(.12, .16, .03, .01, 0xd8b04a, 0, TOR - .34, TD / 2 + .05, POPE.torso); rod([0, TOR - .02, TD / 2 + .04], [0, TOR - .26, TD / 2 + .05], .01, 0xd8b04a, POPE.torso);
const GEN = makeBlock({ top: 0x8a7a54, pants: 0x7a6a48, skin: 0xe8b890, hair: "short", hairC: 0xd8d4cc, shoe: 0x2a1a10, seed: 71 });
{ rb(HW + .12, .2, HD + .12, .08, 0x8a7a54, 0, HH + .08, -.01, GEN.head); bx(HW + .14, .07, HD + .14, 0xb8342c, 0, HH + .02, -.01, GEN.head); bx(HW - .04, .04, .2, 0x1a1a1a, 0, HH - .02, HD / 2 + .07, GEN.head);
  for (const s of [-1, 1]) bx(.12, .07, .03, 0xb8342c, s * .2, TOR - .1, TD / 2 + .02, GEN.torso); rb(.3, .07, .05, .03, 0xd8d4cc, 0, HH * .36, HD / 2 + .03, GEN.head); }
const GEN2 = makeBlock({ top: 0x8a7a54, pants: 0x7a6a48, skin: 0xf0c8a4, hair: "short", hairC: 0x8a8a8a, shoe: 0x2a1a10, seed: 73 });
{ rb(HW + .12, .2, HD + .12, .08, 0x8a7a54, 0, HH + .08, -.01, GEN2.head); bx(HW + .14, .07, HD + .14, 0xb8342c, 0, HH + .02, -.01, GEN2.head); bx(HW - .04, .04, .2, 0x1a1a1a, 0, HH - .02, HD / 2 + .07, GEN2.head); for (const s of [-1, 1]) bx(.12, .07, .03, 0xb8342c, s * .2, TOR - .1, TD / 2 + .02, GEN2.torso); }

// ---------------------------------------------------------------- props
const RIFLE = () => { const g = grp(WORLD); bx(.07, .07, 1.5, 0x5a3a22, 0, 0, .1, g); bx(.04, .04, .7, 0x2a2a2e, 0, .03, .95, g); bx(.08, .12, .3, 0x4a3020, 0, -.06, -.6, g); g.visible = false; return g; };
const RIFLES = [0, 1, 2, 3].map(RIFLE);
const CANDLE = grp(WORLD); { cyl(.05, .05, .22, 0xf4f0e6, 0, .11, 0, 8, CANDLE); const f = new THREE.Mesh(new THREE.SphereGeometry(.035, 6, 4), glow(0xffc46a, 2.2)); f.position.y = .27; f.scale.set(.8, 1.5, .8); CANDLE.add(f); cyl(.12, .14, .03, 0x8a8a8a, 0, .015, 0, 10, CANDLE); } CANDLE.visible = false;
const LANT = grp(WORLD); { rod([0, 0, 0], [0, -.2, 0], .015, 0x2a2018, LANT); const l = rb(.2, .28, .2, .05, 0, 0, -.36, 0, LANT, false); l.material = em(0xffc070, 3); } LANT.visible = false;
const PEN = grp(WORLD); rod([0, 0, 0], [0, .03, .26], .012, 0x2a2018, PEN); PEN.visible = false;
const BALL = new THREE.Mesh(new THREE.IcosahedronGeometry(.2, 1), new THREE.MeshStandardMaterial({ color: 0x8a5a2e, roughness: .55, flatShading: true })); BALL.castShadow = true; WORLD.add(BALL); BALL.visible = false;
const BARREL = grp(WORLD); { const bg = new THREE.CylinderGeometry(.42, .42, .95, 14); const p = bg.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i), k = 1 + .1 * Math.cos(y / .48 * Math.PI / 2); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); } bg.computeVertexNormals();
  const b = new THREE.Mesh(bg, fm(0x8a5a32)); b.castShadow = true; BARREL.add(b); for (const y of [-.3, .3]) { const h = new THREE.Mesh(new THREE.TorusGeometry(.45, .03, 4, 16), pm(0x2a2a2a)); h.rotation.x = Math.PI / 2; h.position.y = y; BARREL.add(h); } } BARREL.visible = false;
const PUD = grp(WORLD); { const p = new THREE.Mesh(new THREE.SphereGeometry(.2, 12, 8, 0, 6.3, 0, 1.7), pm(0x3a1c12, { roughness: .7 })); PUD.add(p); const top = new THREE.Mesh(new THREE.SphereGeometry(.205, 12, 4, 0, 6.3, 0, .6), pm(0xf4f0e6)); PUD.add(top); for (const s of [-1, 1]) { const l = rb(.1, .02, .05, .01, 0x2a6a2a, s * .05, .2, 0, PUD); l.rotation.y = s * .5; } ico(.025, 0, 0xc82a2a, 0, .22, .02, PUD); } PUD.visible = false;
const CIGARS = grp(WORLD); for (let i = 0; i < 4; i++) { const c = cyl(.025, .025, .3, 0x6a3a1c, 0, 0, i * .06 - .09, 8, CIGARS); c.rotation.z = Math.PI / 2; } CIGARS.visible = false;
const CHOC = grp(WORLD); rb(.3, .04, .16, .01, 0x3a2016, 0, 0, 0, CHOC); bx(.2, .042, .17, 0xc8b070, -.03, 0, 0, CHOC); CHOC.visible = false;
const BUTTON = grp(WORLD); for (let i = 0; i < 3; i++) { const b = cyl(.04, .04, .015, 0xd8b04a, i * .1 - .1, 0, 0, 12, BUTTON); b.material = pm(0xd8b04a, { metalness: .7, roughness: .3 }); } BUTTON.visible = false;
const SCISS = grp(WORLD); { for (const s of [-1, 1]) { const bl = bx(.025, .015, .2, 0xc8ccd0, s * .02, 0, .08, SCISS); bl.rotation.y = s * .15; const r = new THREE.Mesh(new THREE.TorusGeometry(.035, .01, 4, 10), pm(0x2a2a2a)); r.position.set(s * .04, 0, -.04); r.rotation.x = Math.PI / 2; SCISS.add(r); } } SCISS.visible = false;
const CAM = grp(WORLD); { rb(.3, .34, .4, .03, 0x1a1a1c, 0, 0, 0, CAM); cyl(.07, .08, .08, 0x2a2a2e, 0, .02, .22, 12, CAM).rotation.x = Math.PI / 2; const gl = cyl(.05, .05, .01, 0x6a8aaa, 0, .02, .265, 12, CAM); gl.rotation.x = Math.PI / 2; gl.material = pm(0x6a8aaa, { metalness: .5, roughness: .1 }); } CAM.visible = false;
const SNAP = grp(WORLD); { rb(.34, .46, .02, .01, 0xe8e0cc, 0, 0, 0, SNAP); const p = plane(.28, .36, lateM("snap"), 0, .02, .012, 0, 0, SNAP); p.castShadow = false; } SNAP.visible = false;
const HAIR = grp(WORLD); for (let i = 0; i < 8; i++) bx(.05, .015, .05, 0x8a6a3a, (hash(i) - .5) * .4, 0, (hash(i * 3) - .5) * .4, HAIR, false); HAIR.visible = false;
const CRATE = grp(WORLD); rb(.8, .5, .5, .03, 0x6a5236, 0, .25, 0, CRATE); bx(.82, .06, .52, 0x4a3a26, 0, .4, 0, CRATE); CRATE.visible = false;
const FLAGP = grp(WORLD); { rod([0, 0, 0], [0, 3.2, 0], .035, 0x5a3a22, FLAGP, true); const f = plane(1.9, .95, lateM("flagmc", { side: DS }), .98, 2.7, 0, 0, Math.PI, FLAGP); f.castShadow = true; FLAGP.userData.f = f; } FLAGP.visible = false;
const SHEET = grp(WORLD); { rod([-1.1, 0, 0], [-1.1, 2.6, 0], .03, 0x5a3a22, SHEET, true); rod([1.1, 0, 0], [1.1, 2.6, 0], .03, 0x5a3a22, SHEET, true); const s = plane(2.1, 1.0, lateM("thanks", { side: DS }), 0, 2.1, 0, 0, 0, SHEET); s.castShadow = true; } SHEET.visible = false;
const PISTOL = grp(WORLD); bx(.05, .1, .22, 0x1a1a1c, 0, 0, .06, PISTOL); bx(.05, .16, .07, 0x3a2a1a, 0, -.1, -.03, PISTOL); PISTOL.visible = false;
const MFLASH = new THREE.Mesh(new THREE.SphereGeometry(.12, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffd890, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending })); WORLD.add(MFLASH); MFLASH.visible = false;
const CROSS = grp(WORLD); bx(.1, 1.3, .08, 0x6a5236, 0, .65, 0, CROSS); bx(.6, .1, .08, 0x6a5236, 0, .95, 0, CROSS); CROSS.visible = false;
const CROSS2 = CROSS.clone(); WORLD.add(CROSS2); CROSS2.visible = false;

// ---------------------------------------------------------------- the British dugout (x 600): timber walls, a crate table, a candle, a bunk, parcels
const DX = 600, DUG = grp(WORLD, DX, 0, 0);
const plankTex = pix(256, 256, (g, w, h) => { g.fillStyle = "#6a4e34"; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 32) { g.fillStyle = `rgba(30,20,10,${.15 + hash(y) * .2})`; g.fillRect(0, y, w, 30); g.fillStyle = "rgba(20,12,6,.6)"; g.fillRect(0, y + 30, w, 2); } });
roomB(DUG, 6, 4.6, 2.5, { floor: new THREE.MeshStandardMaterial({ map: rep(slatTex, 3, 2), roughness: .9 }), wall: new THREE.MeshStandardMaterial({ map: rep(plankTex, 3, 1), roughness: .9 }), ceil: new THREE.MeshStandardMaterial({ map: rep(plankTex, 3, 2), roughness: .9, color: 0x8a7a6a }) });
for (const x of [-2.6, -.9, .9, 2.6]) { bx(.22, 2.5, .22, 0x3a2a1a, x, 1.25, -2.18, DUG); bx(.22, 2.5, .22, 0x3a2a1a, x, 1.25, 2.18, DUG); } for (const x of [-2, 0, 2]) bx(.22, .22, 4.6, 0x3a2a1a, x, 2.38, 0, DUG);
const DTAB = grp(DUG, 0, 0, -.6); rb(1.6, .7, .9, .03, 0x7a5e3e, 0, .35, 0, DTAB); bx(1.62, .05, .92, 0x5a4026, 0, .72, 0, DTAB);
for (const x of [-1.2, 1.2]) rb(.6, .42, .5, .03, 0x6a5236, x, .21, -.6, DUG);
rb(1.1, .5, 2.6, .05, 0x4a3420, -2.35, .25, .6, DUG); rb(1.0, .14, 2.4, .06, 0x5a5a48, -2.35, .56, .6, DUG);
const PARCELS = grp(DUG); for (let i = 0; i < 5; i++) { const p = rb(.36 + hash(i) * .2, .22 + hash(i * 3) * .1, .3, .02, 0xb8946a, 1.9 + (i % 3) * .1, .14 + Math.floor(i / 3) * .3, -1.6 + (i % 3) * .45, DUG); const s = bx(.02, .25, .32, 0xe8e0d0, 0, 0, 0, p, false); s.position.set(0, 0, 0); }
const OPENP = grp(DTAB, .25, .74, .05); { rb(.5, .25, .4, .02, 0xb8946a, 0, .12, 0, OPENP); bx(.46, .02, .36, 0x2a1c12, 0, .24, 0, OPENP); for (let i = 0; i < 3; i++) rb(.13, .08, .3, .03, [0x7a2a2a, 0x2a3a5a, 0xd8c8a0][i], -.14 + i * .14, .28, 0, OPENP); }
const LETTER = sheet(DTAB, .42, .56, "letter", -.3, .76, .05, .12);
const SOCKS = grp(DTAB, -.55, .76, -.2); rb(.12, .06, .4, .03, 0x5a4a3a, 0, 0, 0, SOCKS); rb(.12, .06, .4, .03, 0x7a2a2a, .14, 0, .03, SOCKS);
const CAKE = grp(DTAB, .62, .76, -.25); cyl(.16, .16, .14, 0x8a5a2a, 0, .07, 0, 12, CAKE); cyl(.16, .16, .02, 0xf0e8d8, 0, .15, 0, 12, CAKE);
const DCANDLE = CANDLE.clone(); DTAB.add(DCANDLE); DCANDLE.position.set(-.05, .74, -.28); DCANDLE.visible = true;
const BOXB = grp(DTAB, 0, .74, .05); { const m = pm(0xc8a048, { metalness: .45, roughness: .45 }); rb(.5, .03, .34, .01, m, 0, .015, 0, BOXB); for (const s2 of [-1, 1]) { bx(.5, .1, .02, m, 0, .05, s2 * .16, BOXB); bx(.02, .1, .34, m, s2 * .24, .05, 0, BOXB); } bx(.46, .01, .3, 0x3a2414, 0, .035, 0, BOXB);
  for (let i = 0; i < 6; i++) { const c = cyl(.018, .018, .2, 0xf0ece0, -.16 + i * .04, .058, -.03, 6, BOXB); c.rotation.x = Math.PI / 2; } const crd = plane(.16, .11, lateM("card"), .13, .08, .02, -Math.PI / 2, 0, BOXB);
  const lid = grp(BOXB, 0, .1, -.17); rb(.5, .03, .34, .015, m, 0, 0, .17, lid); plane(.46, .3, lateM("boxlid", { metalness: .35, roughness: .55, color: 0xe8c868 }), 0, .018, .17, -Math.PI / 2, 0, lid); BOXB.userData.lid = lid; } BOXB.visible = false;

// ---------------------------------------------------------------- the Vatican study (x -600): tall window, red drapes, a desk, candlesticks
const VX = -600, VAT = grp(WORLD, VX, 0, 0);
roomB(VAT, 10, 8, 6, { floor: new THREE.MeshStandardMaterial({ map: rep(checkTex("#c8b89a", "#8a6a52", 8), 4, 3), roughness: .5 }), wall: pm(0xe6d8bc, { roughness: .9 }), ceil: pm(0xf0e6d2) });
bx(10, .4, .2, 0xc8a860, 0, 5.7, -3.9, VAT); bx(10, .8, .1, 0x8a2a2a, 0, .4, -3.95, VAT);
{ const win = plane(2.2, 3.8, new THREE.MeshBasicMaterial({ color: 0xf4f0e4, fog: false }), 0, 3.0, -3.98, 0, 0, VAT); win.material.color.multiplyScalar(1.3); bx(2.5, .16, .22, 0xc8a860, 0, 5.0, -3.9, VAT); bx(.12, 3.8, .14, 0xc8a860, 0, 3.0, -3.92, VAT); bx(2.2, .1, .14, 0xc8a860, 0, 3.4, -3.92, VAT);
  for (const s of [-1, 1]) rb(1.1, 4.8, .3, .1, 0x9a2a2a, s * 1.75, 2.9, -3.75, VAT); }
const VBEAM = new THREE.Mesh(new THREE.BoxGeometry(2.0, 8, 1.6), new THREE.MeshBasicMaterial({ color: 0xfff4dc, transparent: true, opacity: .07, depthWrite: false, blending: THREE.AdditiveBlending })); VBEAM.position.set(0, 2.4, -1.6); VBEAM.rotation.x = .7; VAT.add(VBEAM);
const VDESK = grp(VAT, 1.6, 0, -.6); rb(2.4, .12, 1.2, .03, 0x5a3420, 0, .95, 0, VDESK); for (const s of [-1, 1]) rb(.5, .9, 1.1, .03, 0x4a2a18, s * .9, .45, 0, VDESK);
sheet(VDESK, .5, .66, "plea", -.2, 1.02, .15, .1); for (const s of [-1, 1]) { const c = grp(VDESK, s * 1.0, 1.01, -.35); cyl(.06, .09, .35, 0xd8b04a, 0, .17, 0, 8, c); cyl(.03, .03, .2, 0xf4f0e6, 0, .44, 0, 8, c); const f = new THREE.Mesh(new THREE.SphereGeometry(.03, 6, 4), glow(0xffc46a, 2)); f.position.y = .58; f.scale.set(.8, 1.4, .8); c.add(f); }
const VCHAIR = grp(VAT, 1.6, 0, .25); rb(.7, .1, .6, .03, 0x9a2a2a, 0, .55, 0, VCHAIR); rb(.7, 1.1, .1, .04, 0x6a3420, 0, 1.1, .28, VCHAIR); for (const [x, z] of [[-.3, -.25], [.3, -.25], [-.3, .25], [.3, .25]]) bx(.07, .5, .07, 0x5a3420, x, .25, z, VCHAIR);
for (const x of [-3.6, 3.6]) { const fr = grp(VAT, x, 3.2, -3.92); bx(1.6, 2.0, .08, 0xc8a860, 0, 0, 0, fr); plane(1.36, 1.76, new THREE.MeshStandardMaterial({ color: x < 0 ? 0x4a5a6a : 0x6a5a3a, roughness: .9 }), 0, 0, .05, 0, 0, fr); }

// ---------------------------------------------------------------- the generals' chateau (z 600): wallpaper, a long table with a map, a telephone
const HZ = 600, HQ = grp(WORLD, 0, 0, HZ);
const paperW = pix(256, 256, (g, w, h) => { g.fillStyle = "#5a6a5a"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(220,210,170,.18)"; for (let y = 0; y < h; y += 64) for (let x = (y / 64) % 2 * 32; x < w; x += 64) { g.beginPath(); g.arc(x + 16, y + 16, 10, 0, 7); g.fill(); } });
roomB(HQ, 10, 8, 4.2, { floor: new THREE.MeshStandardMaterial({ map: rep(plankTex, 3, 3), roughness: .6, color: 0xa88a6a }), wall: new THREE.MeshStandardMaterial({ map: rep(paperW, 6, 3), roughness: .9 }), ceil: pm(0xe8e0d0) });
{ plane(1.8, 2.6, new THREE.MeshBasicMaterial({ color: 0xdce4ec, fog: false }), -4.98, 2.2, -1.2, 0, Math.PI / 2, HQ); bx(.1, 2.8, .14, 0xe8e0d0, -4.95, 2.2, -1.2, HQ); bx(.1, .14, 1.9, 0xe8e0d0, -4.95, 2.2, -1.2, HQ); }
const HTAB = grp(HQ, 0, 0, -.4); rb(4.2, .12, 1.8, .03, 0x5a3a22, 0, .98, 0, HTAB); for (const [x, z] of [[-1.9, -.75], [1.9, -.75], [-1.9, .75], [1.9, .75]]) bx(.14, .98, .14, 0x4a2e18, x, .49, z, HTAB);
sheet(HTAB, 2.6, 1.5, "frontmapS", -.4, 1.05, 0, .02); const HORD = sheet(HTAB, .5, .68, "orders", 1.2, 1.06, .35, -.15);
const PHONE2 = grp(HTAB, 1.5, 1.04, -.5); rb(.26, .1, .3, .03, 0x1a1a1a, 0, .05, 0, PHONE2); cyl(.03, .03, .28, 0x1a1a1a, 0, .12, 0, 6, PHONE2).rotation.z = Math.PI / 2;
const HLAMPq = lampB(HTAB, -1.7, 1.04, -.55);

// ---------------------------------------------------------------- the map desk (z -600): the Western Front map, newspaper, calendar, orders
const DESKZ = -600, DESK = deskB(WORLD, 0, DESKZ, 18, 11);
const MAPS = 9.6, LON0 = -2.5, LON1 = 10.5, LAT0 = 45.2, LAT1 = 53.6, KX = Math.cos(49.5 * D2R);
const mxz = (lon, lat) => [((lon - LON0) / (LON1 - LON0) - .5) * MAPS * 1.0, ((LAT1 - lat) / (LAT1 - LAT0) - .5) * MAPS * .99];
sheet(DESK, MAPS, MAPS * .99, "frontmap", -1.4, .012, 0, 0);
const DM = grp(DESK, -1.4, 0, 0);
const FRONT_LL = [[2.73, 51.15], [2.86, 50.88], [2.95, 50.72], [2.82, 50.55], [2.79, 50.3], [2.66, 50.02], [2.8, 49.72], [3.05, 49.55], [3.4, 49.4], [4.0, 49.34], [4.6, 49.24], [5.3, 49.22], [5.55, 48.9], [6.05, 48.9], [6.6, 48.5], [6.95, 48.1], [7.1, 47.75], [7.05, 47.5]];
const R_FRONT = routeB(DM, FRONT_LL.map(([a, b]) => mxz(a, b)), { c: 0xc8261e, w: .11, dash: .16 });
const ARROWS = grp(DM); { const am = new THREE.MeshBasicMaterial({ color: 0x2a2a30, transparent: true, opacity: .85 });
  for (const [a, b, c2, d2] of [[6.2, 50.9, 4.2, 50.6], [6.4, 50.2, 4.0, 49.6], [6.6, 49.5, 4.6, 48.95], [3.6, 50.3, 2.6, 49.2]]) { const A = mxz(a, b), B = mxz(c2, d2), L = Math.hypot(B[0] - A[0], B[1] - A[1]), ang = Math.atan2(B[0] - A[0], B[1] - A[1]);
    const g = grp(ARROWS, A[0], .03, A[1], ang); const s = new THREE.Mesh(new THREE.BoxGeometry(.14, .01, L * .82), am); s.position.z = L * .41; g.add(s); const hd = new THREE.Mesh(new THREE.ConeGeometry(.2, .45, 3), am); hd.rotation.x = Math.PI / 2; hd.position.z = L * .86; g.add(hd); g.userData.L = L; } }
const RING = new THREE.Mesh(new THREE.RingGeometry(.35, .46, 40), new THREE.MeshBasicMaterial({ color: 0xe8463c, transparent: true })); RING.rotation.x = -Math.PI / 2; { const p = mxz(2.9, 50.75); RING.position.set(p[0], .04, p[1]); } DM.add(RING);
const NEWS = sheet(DESK, 5.2, 6.8, "news", 5.4, .02, -.4, -.06);
const PHOTO_W = 768, PHOTO_H = 512, photoRT = new THREE.WebGLRenderTarget(PHOTO_W, PHOTO_H, { type: THREE.UnsignedByteType, samples: 4 });
const photoCam = new THREE.PerspectiveCamera(36, PHOTO_W / PHOTO_H, .1, 400);
const photoMat = new THREE.ShaderMaterial({ uniforms: { tP: { value: photoRT.texture } }, vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
  fragmentShader: `uniform sampler2D tP; varying vec2 vUv; float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){ vec3 c = texture2D(tP, vUv).rgb; float g = dot(c, vec3(.3, .59, .11)); g = pow(g, .85) * 1.15; vec3 s = vec3(g * 1.05 + .03, g * .92 + .02, g * .72); vec2 q = vUv - .5; s *= 1. - dot(q, q) * 1.1; s += (h(vUv * 600.) - .5) * .06; gl_FragColor = vec4(s * .92, 1.); }` });
const NPHOTO = plane(3.6, 2.4, photoMat, NEWS.position.x + .25, .03, NEWS.position.z + .7, -Math.PI / 2, 0, DESK); NPHOTO.rotation.z = -.06;
const CAL = grp(DESK, -1.0, 0, 1.0); { rb(2.6, .3, .9, .05, 0x3a2a1c, 0, .15, 0, CAL); bx(2.4, 2.1, .08, 0x2a1c12, 0, 1.25, -.12, CAL);
  CAL.userData.pages = ["cal25", "cal26", "cal28", "cal31", "cal1"].map((k, i) => { const hg = grp(CAL, 0, 2.2, -.06 + (4 - i) * .006); const p = plane(2.2, 1.7, lateM(k, { side: DS }), 0, -.85, 0, 0, 0, hg); p.castShadow = true; return hg; }); }
const ORDERS = sheet(DESK, 3.6, 4.8, "orders", 0, .03, 0, .04);
const STAMPM = grp(DESK); rb(.6, .4, .6, .06, 0x3a2414, 0, .2, 0, STAMPM); cyl(.1, .12, .6, 0x4a2a18, 0, .7, 0, 8, STAMPM); STAMPM.visible = false;
const STAMPI = plane(2.6, 1.0, lateM("stampink", { transparent: true, depthWrite: false }), .1, .04, .2, -Math.PI / 2, 0, DESK); STAMPI.rotation.z = .15;
const SETS = [FRONT, DUG, VAT, HQ, DESK];

// ---------------------------------------------------------------- the canvas textures (made after the fonts load)
function TEXTURES(T) {
  const SERIF = (s) => `${s}px ISerif, serif`, HAND = (s) => `italic ${s}px ISerif, serif`, TYPE = (s) => `700 ${s}px JBMono, monospace`;
  T.letter = paperTex("letter", 600, 800, (g, w, h) => { g.strokeStyle = "rgba(60,90,140,.3)"; g.lineWidth = 2; for (let y = 120; y < h - 20; y += 46) { g.beginPath(); g.moveTo(30, y); g.lineTo(w - 30, y); g.stroke(); }
    g.fillStyle = "#1c1a2a"; g.font = HAND(40); g.fillText("Christmas Eve, 1914", 60, 100); g.font = HAND(36); ["Dear Mother,", "It is bitter cold, but the", "sky is clear and full of stars.", "We can hear the Germans", "singing in their trenches..."].forEach((s, i) => g.fillText(s, 60, 160 + i * 46));
    g.fillStyle = "rgba(28,26,42,.45)"; for (let y = 436; y < h - 60; y += 46) g.fillRect(60, y - 12, 380 + hash(y) * 100, 5); });
  T.snap = paperTex("snap", 280, 360, (g, w, h) => { g.fillStyle = "#b8a080"; g.fillRect(0, 0, w, h); g.fillStyle = "#5a4630"; const fig = (x, y, s) => { g.beginPath(); g.arc(x, y, 26 * s, 0, 7); g.fill(); g.fillRect(x - 30 * s, y + 26 * s, 60 * s, 110 * s); };
    fig(90, 120, 1.0); fig(190, 110, 1.05); fig(140, 220, .7); g.fillStyle = "rgba(255,240,210,.25)"; g.fillRect(0, 0, w, 40); }, { bg: "#b8a080" });
  T.card = paperTex("card", 300, 210, (g, w, h) => { g.fillStyle = "#3a2a1a"; g.textAlign = "center"; g.font = HAND(30); g.fillText("With best wishes", w / 2, 80); g.fillText("for a happy Christmas", w / 2, 118); g.fillText("and a victorious New Year", w / 2, 156); });
  T.boxlid = pix(512, 340, (g, w, h) => { g.fillStyle = "#c8a048"; g.fillRect(0, 0, w, h); g.strokeStyle = "#8a6a28"; g.lineWidth = 8; g.strokeRect(14, 14, w - 28, h - 28); g.lineWidth = 3; g.strokeRect(34, 34, w - 68, h - 68);
    g.fillStyle = "#7a5a20"; g.textAlign = "center"; g.font = SERIF(54); g.fillText("CHRISTMAS", w / 2, h / 2 + 70); g.font = SERIF(46); g.fillText("1914", w / 2, h / 2 + 118);
    g.beginPath(); g.ellipse(w / 2, h / 2 - 40, 70, 80, 0, 0, 7); g.lineWidth = 6; g.stroke(); for (let k = 0; k < 12; k++) { const a = k / 12 * 6.283; g.beginPath(); g.arc(w / 2 + Math.cos(a) * 95, h / 2 - 40 + Math.sin(a) * 100, 8, 0, 7); g.fill(); } });
  T.plea = paperTex("plea", 500, 660, (g, w, h) => { g.fillStyle = "#2a1a14"; g.textAlign = "center"; g.font = SERIF(38); g.fillText("A Plea for", w / 2, 90); g.fillText("Christmas Peace", w / 2, 134); g.fillRect(80, 156, w - 160, 2);
    g.fillStyle = "rgba(42,26,20,.5)"; for (let y = 200; y < h - 60; y += 34) g.fillRect(60, y, w - 120 - hash(y) * 80, 5); g.fillStyle = "#2a1a14"; g.font = HAND(34); g.fillText("December 7, 1914", w / 2, h - 50); });
  T.flagmc = pix(512, 256, (g, w, h) => { g.fillStyle = "#f2ece0"; g.fillRect(0, 0, w, h); g.fillStyle = "#9a2a24"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = FONT(800, 62); g.fillText("MERRY", w / 2, 88); g.fillText("CHRISTMAS", w / 2, 170); });
  T.thanks = pix(512, 256, (g, w, h) => { g.fillStyle = "#ece6da"; g.fillRect(0, 0, w, h); g.fillStyle = "#2a2a34"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = FONT(800, 84); g.fillText("THANK YOU", w / 2, h / 2 + 4); for (let k = 0; k < 30; k++) { g.fillStyle = `rgba(90,80,60,${hash(k) * .12})`; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 30, 4); } });
  T.news = paperTex("news", 760, 1000, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(66); g.fillText("THE WEEKLY PICTORIAL", w / 2, 92); g.fillRect(40, 112, w - 80, 4); g.font = TYPE(22); g.fillText("FRIDAY, JANUARY 8, 1915   \u00b7   ONE PENNY", w / 2, 146);
    g.font = FONT(800, 62); g.fillText("THE CHRISTMAS TRUCE", w / 2, 230); g.font = SERIF(36); g.fillText("British and German soldiers photographed together", w / 2, 278);
    g.fillStyle = "rgba(28,26,24,.4)"; for (let c = 0; c < 3; c++) for (let y = 720; y < h - 40; y += 26) g.fillRect(50 + c * 225, y, 200 - hash(y + c) * 30, 6); });
  T.orders = paperTex("orders", 600, 800, (g, w, h) => { g.fillStyle = "#1c1a24"; g.font = TYPE(28); g.textAlign = "center"; g.fillText("ORDER", w / 2, 90); g.font = TYPE(20); g.fillText("BY THE GENERAL COMMANDING", w / 2, 124);
    g.textAlign = "left"; g.font = TYPE(22); ["Friendly intercourse with the", "enemy, unofficial armistices", "and the exchange of tobacco", "and other comforts are", "absolutely prohibited."].forEach((s, i) => g.fillText(s, 60, 220 + i * 40));
    g.fillStyle = "rgba(28,26,36,.35)"; for (let y = 460; y < h - 120; y += 34) g.fillRect(60, y, 420 + hash(y) * 60, 5); g.font = HAND(36); g.fillStyle = "#1c1a24"; g.fillText("December 1914", 330, h - 70); });
  T.stampink = pix(512, 200, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = "rgba(180,30,24,.85)"; g.lineWidth = 12; g.strokeRect(14, 14, w - 28, h - 28); g.fillStyle = "rgba(180,30,24,.85)"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = FONT(800, 96); g.fillText("FORBIDDEN", w / 2, h / 2 + 6); });
  const calp = (k, day, mon) => (T[k] = paperTex(k, 512, 400, (g, w, h) => { g.fillStyle = "#9a2a24"; g.fillRect(0, 0, w, 90); g.fillStyle = "#f4eee2"; g.textAlign = "center"; g.font = FONT(800, 54); g.fillText(mon, w / 2, 66);
    g.fillStyle = "#1c1a18"; g.font = FONT(800, 220); g.fillText(day, w / 2, 300); g.font = SERIF(38); g.fillText(mon === "JANUARY" ? "1915" : "1914", w / 2, 370); }, { bg: "#f4eee2" }));
  calp("cal25", "25", "DECEMBER"); calp("cal26", "26", "DECEMBER"); calp("cal28", "28", "DECEMBER"); calp("cal31", "31", "DECEMBER"); calp("cal1", "1", "JANUARY");
  const drawMap = (g, w, h, small) => {
    const X = (lon) => (lon - LON0) / (LON1 - LON0) * w, Y = (lat) => (LAT1 - lat) / (LAT1 - LAT0) * h;
    g.fillStyle = "#a8c8d0"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(40,70,90,.15)"; g.lineWidth = 2; for (let lo = -2; lo <= 10; lo += 2) { g.beginPath(); g.moveTo(X(lo), 0); g.lineTo(X(lo), h); g.stroke(); } for (let la = 46; la <= 53; la += 1) { g.beginPath(); g.moveTo(0, Y(la)); g.lineTo(w, Y(la)); g.stroke(); }
    g.fillStyle = "#e8dcb8"; g.strokeStyle = "#6a5030"; g.lineWidth = 4; g.lineJoin = "round";
    const poly = (P, fill) => { g.beginPath(); P.forEach(([lo, la], i) => (i ? g.lineTo(X(lo), Y(la)) : g.moveTo(X(lo), Y(la)))); g.closePath(); if (fill) g.fillStyle = fill; g.fill(); g.stroke(); };
    poly([[-2.5, 45.2], [-1.2, 45.2], [-1.25, 46.2], [-2.2, 47.1], [-2.5, 47.3]]);
    poly([[-2.5, 49.6], [-1.6, 49.65], [-1.3, 49.7], [-.2, 49.3], [.1, 49.7], [1.4, 50.1], [1.6, 50.7], [1.9, 51.0], [2.5, 51.1], [3.4, 51.4], [4.2, 51.4], [4.8, 52.5], [5.4, 53.2], [6.9, 53.4], [7.2, 53.3], [8.0, 53.6], [10.5, 53.6], [10.5, 45.2], [-1.2, 45.2], [-1.25, 46.2], [-2.2, 47.1], [-2.5, 47.3]], "#e8dcb8");
    poly([[-2.5, 50.6], [-1.2, 50.8], [.3, 50.8], [1.4, 51.1], [1.4, 51.4], [.9, 51.8], [1.7, 52.6], [1.7, 53.0], [.3, 53.6], [-2.5, 53.6]], "#e0d4b0");
    g.setLineDash([10, 8]); g.lineWidth = 3; g.strokeStyle = "rgba(90,60,30,.7)";
    const line = (P) => { g.beginPath(); P.forEach(([lo, la], i) => (i ? g.lineTo(X(lo), Y(la)) : g.moveTo(X(lo), Y(la)))); g.stroke(); };
    line([[2.55, 51.08], [2.9, 50.75], [3.6, 50.4], [4.2, 50.3], [4.8, 50.1], [5.0, 49.8], [5.9, 49.5], [6.4, 49.5]]); line([[3.4, 51.4], [5.0, 51.4], [5.9, 50.8], [6.1, 50.3], [6.4, 49.9], [6.4, 49.5]]);
    line([[6.4, 49.5], [7.0, 49.1], [8.2, 48.95]]); line([[6.0, 47.4], [7.0, 47.5], [7.6, 47.6], [8.6, 47.7], [9.6, 47.5], [10.5, 47.4]]); line([[8.2, 48.95], [7.6, 48.0], [7.6, 47.6]]); g.setLineDash([]);
    g.fillStyle = "#1c1a18"; g.textAlign = "center"; const lab = (s, lo, la, sz = 34) => { g.font = FONT(800, sz * (small ? .9 : 1)); g.fillText(s, X(lo), Y(la)); };
    lab("FRANCE", 3.0, 47.4, 54); lab("BELGIUM", 4.6, 50.55, 34); lab("GERMANY", 8.5, 50.6, 50); lab("SWITZERLAND", 8.2, 46.6, 40); lab("ENGLAND", -1.0, 52.4, 40); lab("HOLLAND", 6.0, 52.3, 30); lab("LUX.", 6.1, 49.75, 22);
    g.fillStyle = "#2a5a6a"; g.font = FONT(800, 46); g.fillText("NORTH SEA", 3.2, 0); g.fillText("NORTH SEA", X(3.4), Y(52.7));
    g.fillStyle = "#1c1a18"; for (const [s, lo, la] of [["PARIS", 2.35, 48.86], ["LONDON", -.13, 51.5], ["BRUSSELS", 4.35, 50.85], ["YPRES", 2.88, 50.85]]) { g.beginPath(); g.arc(X(lo), Y(la), 9, 0, 7); g.fill(); g.font = FONT(800, 28); g.fillText(s, X(lo) + (s === "YPRES" ? -70 : 0), Y(la) - 18); }
    g.fillStyle = "rgba(239,231,212,.92)"; g.fillRect(w - 600, h - 150, 560, 110); g.strokeStyle = "#1c1a18"; g.lineWidth = 4; g.strokeRect(w - 600, h - 150, 560, 110); g.fillStyle = "#1c1a18"; g.font = SERIF(54); g.fillText("The Western Front, 1914", w - 320, h - 78);
  };
  T.frontmap = paperTex("frontmap", 1600, 1584, (g, w, h) => drawMap(g, w, h, false));
  T.frontmapS = paperTex("frontmapS", 1024, 600, (g, w, h) => { g.save(); g.scale(1, 600 / 1014); drawMap(g, w, 1014, true); g.restore(); });
}

// ---------------------------------------------------------------- looks
Object.assign(LOOKS, {
  night: { fog: [0x0c1224, 30, 190], sky: [0x02040c, 0x0c1430, 0x121a30], stars: 1, hemi: [0x8a9ad8, 0x1a1a26, .62], sun: [0xa8b8e8, .95, [.35, .55, -.75]], g: { uSat: .78, uCool: .16, uVig: .42, uGrain: .045, uLift: .5 }, bloom: .7, bth: .62 },
  frost: { fog: [0x101830, 30, 200], sky: [0x02040c, 0x0e1838, 0x16203a], stars: 1.2, hemi: [0x9aaae0, 0x30344a, .8], sun: [0xc0d0f4, 1.15, [.35, .55, -.75]], g: { uSat: .75, uCool: .14, uVig: .4, uGrain: .045, uLift: .55 }, bloom: .7, bth: .62 },
  rain: { fog: [0x5a6068, 12, 90], sky: [0x3a4048, 0x6a7078, 0x6a7078], hemi: [0xb8c0c8, 0x3a3a34, 1.0], sun: [0xd0d8e0, .55, [.2, .8, .3]], g: { uSat: .62, uCool: .12, uVig: .42, uGrain: .05 }, bloom: .3 },
  grey: { fog: [0x8a9098, 30, 200], sky: [0x5a6470, 0x9aa0a6, 0x9aa0a6], hemi: [0xd0d4da, 0x4a4840, 1.1], sun: [0xe8e4dc, .9, [-.3, .6, .4]], g: { uSat: .7, uCool: .08, uVig: .36, uGrain: .04 }, bloom: .3 },
  dawn: { fog: [0xb4b8c0, 8, 75], sky: [0x8a96a8, 0xd8d0c4, 0xc8c4bc], hemi: [0xe8ecf4, 0x6a6458, 1.25], sun: [0xffd0a0, 1.5, [-.7, .22, .3]], g: { uSat: .78, uCool: .04, uVig: .32, uGrain: .04 }, bloom: .4 },
  day: { fog: [0xc4c8ce, 26, 190], sky: [0x7a8ca8, 0xc8ccd0, 0xd0d0cc], hemi: [0xeef0f6, 0x6a6458, 1.25], sun: [0xfff0dc, 1.9, [-.55, .4, .45]], g: { uSat: .84, uVig: .3, uGrain: .035 }, bloom: .3 },
  dusk: { fog: [0x6a5a6a, 30, 170], sky: [0x1a2448, 0xc07a5a, 0x8a6a6a], hemi: [0xd8b8b0, 0x2a2430, .9], sun: [0xff9a5a, 1.4, [-.9, .15, .2]], g: { uSat: .9, uWarm: .08, uVig: .38, uGrain: .04 }, bloom: .5, bth: .66 },
  dug: { fog: [0x140e0a, 10, 30], sky: null, hemi: [0xffd8b0, 0x2a1a10, .55], sun: [0x8a9ab8, .2, [0, 1, 0]], g: { uSat: .92, uWarm: .12, uVig: .45, uGrain: .045 }, bloom: .55, bth: .62 },
  vat: { fog: [0xe8e0d0, 20, 80], sky: null, hemi: [0xfff4e4, 0x6a5a4a, 1.2], sun: [0xfff0d8, 1.6, [0, .5, 1]], g: { uSat: .95, uWarm: .06, uVig: .3, uGrain: .03 }, bloom: .4, bth: .7 },
  hq: { fog: [0x2a2a2a, 16, 60], sky: null, hemi: [0xe8ecf0, 0x4a4238, .95], sun: [0xe0e8f0, 1.2, [-1, .5, .1]], g: { uSat: .82, uCool: .05, uVig: .38, uGrain: .035 }, bloom: .35 },
  desk: { fog: [0x0a0806, 14, 60], sky: null, hemi: [0x8a7058, 0x140e0a, .5], sun: [0xffe0b8, .9, [-.3, 1, .4]], g: { uSat: .9, uWarm: .14, uVig: .5, uGrain: .04 }, bloom: .4 },
});
const FROST_K = { night: 0, frost: 1, dawn: 1, day: .75, rain: 0, grey: .15, dusk: .2 };

// ---------------------------------------------------------------- per-shot reset and set helpers
function RESET() {
  baseReset();
  SETS.forEach((s) => (s.visible = false)); FLASHES.forEach((m) => (m.visible = false)); TREES.forEach((g) => (g.visible = true)); treesLit(0, 0);
  [...RIFLES, CANDLE, LANT, PEN, BALL, BARREL, PUD, CIGARS, CHOC, BUTTON, SCISS, CAM, SNAP, HAIR, CRATE, FLAGP, SHEET, PISTOL, MFLASH, CROSS, CROSS2, ...CARRY, STAMPM].forEach((o) => (o.visible = false));
  CARRY.forEach((g) => { g.scale.setScalar(.8); g.userData.lit.forEach((f) => (f.visible = false)); });
  BOXB.visible = false; R_FRONT.show(0); ARROWS.visible = false; RING.visible = false; NEWS.visible = NPHOTO.visible = false; CAL.visible = false; ORDERS.visible = false; STAMPI.visible = false;
  skyU.uGlow.value = 0; grade.uniforms.uFlash.value = 0; RAIN.visible = false; SHADOW_EXT = 14; OPENP.visible = true; LETTER.visible = true; SOCKS.visible = CAKE.visible = DCANDLE.visible = true;
}
function front(k, o = {}) {           // the front in look k; frost tints the mud and the bags white
  use(FRONT); look(o.look ?? k); const fr = o.frost ?? FROST_K[k] ?? 0;
  mudM.color.set(mixc(0x4a3a2c, 0xb8bec8, fr * .8)); mudD.color.set(mixc(0x3a2c22, 0x8a9098, fr * .55)); bagM.color.set(mixc(0x8a7a5a, 0xc8ccd0, fr * .6)); craterM.color.set(mixc(0x23292c, 0x9aa8b8, fr * .7));
  TWATER.forEach((w) => w.material.color.set(mixc(0x2a3236, 0x8a96a4, fr * .7))); revM.color.set(mixc(0xffffff, 0xd8dce4, fr * .4));
  SHADOW_EXT = o.shadow ?? 30; GY = (x, z) => { const a = Math.abs(z); return a > 16.05 && a < 20.45 ? (a < 16.8 ? STEP : FLOOR) : 0; };
  if (LOOKS[k].stars) { skyU.uStars.value = LOOKS[k].stars; }
}
const B = (x, z) => [x, z], wz = (side, dz = 0) => (side > 0 ? BZ + dz : GZ - dz);        // a spot in a trench, measured from its centre towards the back
function stepOn(F, x, side, t, o = {}) {            // a man on the fire step, looking over the parapet towards the other side
  standB(F, x, side * 16.45, side > 0 ? Math.PI : 0, t, o); }
function inTrench(F, x, side, t, o = {}) { standB(F, x, side * (o.dz ?? 18.9), o.ry ?? (side > 0 ? Math.PI : 0), t, o); }
function climbOut(F, x, side, k, t, o = {}) {        // from the fire step over the bags into no man's land, k 0..1
  const z0 = side * 16.45, z1 = side * 15.6, z2 = side * 14.3;
  const a = ss(k, 0, .45), b = ss(k, .45, 1);
  const y = k < .45 ? lerp(STEP, 1.05, a) : lerp(1.05, 0, b) + Math.sin(b * Math.PI) * .25, z = k < .45 ? lerp(z0, z1, a) : lerp(z1, z2, b);
  applyB(F, poseB({ x, y, z, abs: true, ry: side > 0 ? Math.PI : 0, lean: k < .45 ? .5 * Math.sin(a * Math.PI) : .1, a: [[1.4 * (1 - b) + .2, .2], [1.4 * (1 - b) + .2, .2]], l: k < .45 ? [a * 1.2, 0] : [.4 * (1 - b), -.2 * (1 - b)], hy: o.hy ?? 0 }));
}
function nightLights(o = {}) {         // warm glow from the trees on the German parapet near the camera
  const p = o.at ?? [0, 1.6, -15]; pl(PL[0], p[0], p[1], p[2], o.k ?? 6, 0xffb860, o.d ?? 12); }
const deskSet = (k = 1) => { use(DESK); look("desk"); lamp.position.set(2.5, 9, DESKZ + 3); lamp.target.position.set(0, 0, DESKZ); lamp.color.set(0xffd8a8); lamp.angle = .6; lamp.penumbra = .7; lamp.distance = 30; lamp.decay = 1; lamp.intensity = 34 * k; SHADOW_EXT = 10; };
const dsk = (x, y, z) => [x, y, DESKZ + z], dmap = (lon, lat, y = 0) => { const p = mxz(lon, lat); return [p[0] - 1.4, y, DESKZ + p[1]]; };
const dug = (x, y, z) => [DX + x, y, z], vat = (x, y, z) => [VX + x, y, z], hq = (x, y, z) => [x, y, HZ + z];
function dugSet(o = {}) { use(DUG); look("dug"); SHADOW_EXT = 6; const c = dug(-.05, 1.05, -.88); pl(PL[0], ...c, (o.k ?? 3.2) * flick(NOW, 3, .12), 0xffb060, 7); pl(PL[1], ...dug(-2, 1.8, 1.4), .8, 0xffc890, 6); }
function photoShot(setup) {             // render a little scene into the newspaper photograph (sepia), then put the world back
  RESET(); setup(); photoCam.updateProjectionMatrix(); scene.updateMatrixWorld(true);
  sun.target.position.copy(CAMT); sun.position.copy(CAMT).addScaledVector(SUNDIR, 120); Object.assign(sun.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: 1, far: 260 }); sun.shadow.camera.updateProjectionMatrix();
  sky.position.copy(photoCam.position); renderer.setRenderTarget(photoRT); renderer.render(scene, photoCam); renderer.setRenderTarget(null);
}
function poseGroup(t) {                 // British and German soldiers standing together for a photograph
  const L = [[BR[0], -1.6, .2], [GE[0], -.8, -.2], [BR[3], 0, .25], [GE[1], .8, -.15], [BR[2], 1.6, .2], [GE[3], -1.2, -1.1], [BR[1], .4, -1.0], [GE[4], 1.3, -1.1]];
  L.forEach(([F, x, z], i) => { showB(F, true); standB(F, 4 + x, 1 + z, (hash(i) - .5) * .4, t, { a: i % 2 ? [[.1, .4], [.1, .4]] : undefined }); faceB(F, { e: "open", m: i % 3 ? "smile" : "grin", noBlink: true }); });
}

// ---------------------------------------------------------------- the shots
const SHOTS = {
  // ---- cold open: Christmas Eve 1914, the frozen front, the lights, the singing, the handshake
  o_line(u, d, t) {
    front("frost"); treesLit(0, t); flashes(t, 1, -1);
    const k = sm(clamp(u / d)); setCam([lerp(10, 6, k), F2(9, 11), lerp(44, 38, k)], [0, F2(0, 1), lerp(-14, -16, k)], F2(42, 64), t, .01);
    moonAt([-.5, .35, -.8], 14); [0, 1].forEach((i) => { showB(BR[i], true); stepOn(BR[i], [-3, 2.2][i], 1, t, { hy: [.2, -.1][i] }); faceB(BR[i], { e: "open", b: "worry", m: "flat" }); }); keyOn(BR[0], .6, 0xa8b8e8, 2.5, .3, 0);
  },
  o_lights(u, d, t) {
    front("frost"); treesLit(ss(u, d * .1, d * .85), t);
    showB(BR[0], true); stepOn(BR[0], 1.4, 1, t, { hy: -.05, hp: -.04 }); faceB(BR[0], { e: u > d * .4 ? "wide" : "open", b: "worry", m: "o" });
    showB(BR[1], true); stepOn(BR[1], -1.2, 1, t, { hy: .1 }); faceB(BR[1], { e: "open", b: "worry", m: "flat" });
    const k = sm(clamp(u / d)); frame([lerp(3.4, 3.1, k), 1.95, lerp(19.4, 18.8, k)], [-2, 1.3, -15.6], F2(38, 30), t, .006, F2(.08, .1), F2(.1, .05));
    moonAt([-.5, .35, -.8], 14); keyOn(BR[0], .7, 0xa8b8e8, 2, .3, 0);
  },
  o_tree(u, d, t) {
    front("frost"); treesLit(1, t); const T0 = TREES[7].position;
    showB(GE[0], true); stepOn(GE[0], T0.x + 1.3, -1, t, { hy: .3, hp: -.1 }); faceB(GE[0], { e: "happy", m: "smile" });
    showB(GE[3], true); stepOn(GE[3], T0.x - 1.4, -1, t, { hy: -.2, hp: -.1 }); faceB(GE[3], { e: "open", m: "smile" });
    const k = sm(clamp(u / d)); frame([T0.x + lerp(1.8, .9, k), 1.9, T0.z + lerp(4.4, 3.2, k)], [T0.x, 1.55, T0.z], F2(40, 56), t, .005, F2(.1, 0), F2(.05, .05));
    pl(PL[0], T0.x, 2.0, T0.z + .8, 5, 0xffb860, 6); keyOn(GE[0], .5, 0xffc890, 1.5, .2, 0, PL[1]); keyOn(GE[3], .5, 0xffc890, 1.5, .2, 0);
  },
  o_listen(u, d, t) {
    front("frost"); treesLit(1, t);
    [0, 2, 5].forEach((j, i) => { const F = BR[j]; showB(F, true); stepOn(F, [-1.0, .1, 1.2][i], 1, t, { hy: [.15, 0, -.15][i], hp: -.05 }); faceB(F, { e: "wide", b: "up", m: i === 1 ? "O" : "o", noBlink: i === 1 }); });
    const k = sm(clamp(u / d)); frame([lerp(.6, .2, k), 2.05, lerp(13.0, 13.7, k)], [.1, 1.7, 16.4], F2(38, 54), t, .006, 0, F2(-.02, -.02));
    pl(PL[0], 0, 2.6, 6, 2.2, 0xffc080, 16); keyOn(BR[2], 1.0, 0xc8d4f4, 1.6, .4, 0); moonAt([-.3, .4, .85], 8);
  },
  o_sing(u, d, t) {
    front("frost"); treesLit(1, t);
    [0, 1, 3, 4].forEach((j, i) => { const F = GE[j]; showB(F, true); inTrench(F, [-2.3, -.8, .8, 2.3][i], -1, t, { dz: [18.4, 18.9, 18.6, 18.3][i], ry: [.4, .15, -.15, -.4][i], hp: -.12, hy: Math.sin(t * .8 + i) * .08 });
      faceB(F, { e: i % 2 ? "closed" : "happy", m: Math.sin(t * 2.6 + i) > 0 ? "O" : "o", noBlink: true }); });
    const k = sm(clamp(u / d)); frame([lerp(-.8, .6, k), .85, -16.55], [F2(0, -.8), .5, -18.6], F2(56, 70), t, .005, 0, F2(0, -.12));
    pl(PL[0], 0, 1.8, -16.6, 4, 0xffb060, 7); pl(PL[1], -3, 1.8, -16.6, 2, 0xffb060, 6);
  },
  o_hands(u, d, t) {
    front("dawn"); const k = clamp(u / d), w = ss(u, 0, d * .55);
    showB(BR[0], true); walkTo(BR[0], [[4.5, .3], [.5, 0]], w, t); showB(GE[0], true); walkTo(GE[0], [[-4.5, -.3], [-.5, 0]], w, t);
    if (w >= 1) { standB(BR[0], .5, 0, -Math.PI / 2 + .5, t, { a: [[0, .04], [.9, .1]] }); standB(GE[0], -.5, 0, Math.PI / 2 - .5, t, { a: [[.9, .1], [0, .04]] }); }
    const shake = w >= 1 ? Math.sin(t * 9) * .12 : 0; if (w >= 1) { BR[0].arm[1].rotation.x = -.9 - shake; GE[0].arm[0].rotation.x = -.9 + shake; }
    faceB(BR[0], { e: w >= 1 ? "happy" : "open", m: w >= 1 ? "grin" : "flat" }); faceB(GE[0], { e: w >= 1 ? "happy" : "open", m: w >= 1 ? "grin" : "flat" });
    const kc = sm(k); frame([lerp(1.2, .4, kc), lerp(2.0, 1.9, kc), lerp(8.5, 6.5, kc)], [0, 1.6, 0], F2(40, 60), t, .006, 0, F2(0, -.04));
    keyOn(BR[0], .8, 0xffe8d0, 2, .3, 0); keyOn(GE[0], .8, 0xffe8d0, 2, .3, 0, PL[1]);
  },
  o_crowd(u, d, t) {
    front("day"); const pairs = [[BR[1], GE[1], -6, 2], [BR[2], GE[2], -2.5, -1], [BR[3], GE[3], 1.5, 1.5], [BR[4], GE[4], 5, -.5], [BR[5], GE[5], 8.5, 1], [BR[6], GE[6], -9.5, -1.5]];
    pairs.forEach(([b, g, x, z], i) => { showB(b, true); showB(g, true); standB(b, x + .55, z + .35, Math.PI + .6 + (hash(i) - .5) * .3, t, { a: [[.2, .1], [.5 + Math.sin(t * 2 + i) * .2, .1]] }); standB(g, x - .55, z - .35, .6 + (hash(i * 3) - .5) * .3, t, { a: [[.5, .1], [.2, .1]] });
      faceB(b, { e: i % 2 ? "happy" : "open", m: i % 3 ? "grin" : "talk", talk: i % 3 === 0 }); faceB(g, { e: i % 2 ? "open" : "happy", m: "grin" }); });
    const k = sm(clamp(u / d)); setCam([lerp(-12, -4, k), F2(7, 9), lerp(16, 15, k)], [lerp(-2, 1, k), F2(.6, 0), 0], F2(40, 60), t, .006);
  },
  title(u, d, t) {
    front("frost"); treesLit(1, t); flashes(t, .5, 1);
    const k = sm(clamp(u / d)); setCam([lerp(-9, 6, k), lerp(2.2, 5.5, k), F2(0, 4) + lerp(-6, -5, k)], [lerp(-3, 2, k), F2(.6, -1.2), -15.6], F2(46, 64), t, .008);
    moonAt([.2, .3, -.9], 16); pl(PL[0], 0, 2.4, -13.5, 6, 0xffb860, 16);
  },
  // ---- 01 over by Christmas: the map, the front line, no man's land, the flooded trenches
  map_war(u, d, t) {
    deskSet(); const k = clamp(u / d); ARROWS.visible = true; ARROWS.children.forEach((g, i) => { const a = ss(u, d * (.15 + i * .1), d * (.4 + i * .1)); g.scale.set(1, 1, Math.max(.001, a)); });
    dolly([dsk(-1.4, 13, 6), dsk(-1.4, 0, -.3), F2(40, 60)], [dsk(-.4, 9.5, 4.5), dsk(-.2, 0, -.6), F2(40, 60)], u, d, t, .004);
  },
  map_line(u, d, t) {
    deskSet(); R_FRONT.show(ss(u, d * .15, d * .8)); const p = R_FRONT.at(ss(u, d * .15, d * .8)), mp = [p[0] - 1.4, 0, DESKZ + p[1]];
    const k = sm(clamp(u / d)); setCam([lerp(-1, mp[0] + 1.2, k * .6), F2(11, 13), DESKZ + lerp(5.5, 4.0, k)], [lerp(-1.2, mp[0], k * .5), 0, DESKZ + lerp(-.5, mp[2] - DESKZ, k * .4)], F2(40, 62), t, .004);
  },
  nml_day(u, d, t) {
    front("grey"); [0, 1].forEach((i) => { showB(BR[i + 3], true); stepOn(BR[i + 3], [6, 9][i], 1, t, { hp: -.05 }); faceB(BR[i + 3], { e: "open", b: "worry", m: "flat" }); });
    const k = sm(clamp(u / d)); setCam([lerp(22, 14, k), F2(12, 15), lerp(32, 28, k)], [lerp(2, -2, k), F2(-1, 0), lerp(-6, -10, k)], F2(44, 66), t, .006);
  },
  close_lines(u, d, t) {
    front("grey"); showB(GE[1], true); stepOn(GE[1], 1.5, -1, t, { hy: .2 }); faceB(GE[1], { e: "open", m: "talk", talk: true }); showB(GE[4], true); stepOn(GE[4], 3.0, -1, t, { hy: -.3 }); faceB(GE[4], { e: "happy", m: "grin" });
    showB(BR[1], true); stepOn(BR[1], .2, 1, t, { hy: -.1 }); faceB(BR[1], { e: "wide", b: "up", m: "o" });
    const k = sm(clamp(u / d)); frame([lerp(-.9, -.7, k), 1.85, 17.9], [2.2, 1.75, -16.4], F2(lerp(9, 8, k), lerp(15, 13, k)), t, .002, F2(.05, 0), F2(0, -.02));
  },
  trench_rain(u, d, t) {
    front("rain"); flowWater(TWATER[0], t, .01, .02);
    [0, 2, 3, 6].forEach((j, i) => { const F = BR[j]; showB(F, true); inTrench(F, [-3.2, -1.4, 1.0, 2.8][i], 1, t, { dz: [18.6, 19.2, 18.5, 19.4][i], ry: Math.PI + [.5, -.2, .3, -.6][i], y: FLOOR - .25, abs: true, hp: .1, a: [[.6, .35], [.6, .35]] });
      F.body.position.y += Math.sin(t * 14 + i) * .006; faceB(F, { e: "half", b: "worry", m: i % 2 ? "wavy" : "flat" }); });
    RIFLES[0].visible = true; RIFLES[0].position.set(-.3, .9, 16.6); RIFLES[0].rotation.set(-1.2, 0, 0);
    const k = sm(clamp(u / d)); frame([lerp(5.5, 4.2, k), .8, lerp(18.9, 18.6, k)], [-.6, -.3, 18.8], F2(48, 64), t, .006, 0, F2(0, -.05));
    rain(1, { size: 7, speed: 18, wind: .15 }); keyOn(BR[3], .9, 0xd8e0e8, 2, .3, 0);
  },
  flashes(u, d, t) {
    front("night"); const g = flashes(t, 1.3, -1); hemi.intensity += g * .25;
    const k = sm(clamp(u / d)); setCam([lerp(-16, -10, k), F2(5, 6), 30], [lerp(-4, 0, k), F2(2.5, 3), -30], F2(40, 62), t, .006); moonAt([.6, .25, -.75], 10);
  },
  // ---- 02 a plea for peace: the Vatican, the governments say no, parcels, the brass box, the trees sent up
  pope(u, d, t) {
    use(VAT); look("vat"); SHADOW_EXT = 8; const k = clamp(u / d); showB(POPE, true); walkTo(POPE, [[VX - .3, -2.6], [VX + 1.0, -1.4]], ss(u, d * .1, d * .7), t, { amp: .25 });
    if (u > d * .7) standB(POPE, VX + 1.0, -1.4, Math.PI * .75, t, { a: [[.4, .1], [.4, .1]], hy: .3 }); faceB(POPE, { e: "open", b: "worry", m: "flat" });
    frame(vat(lerp(-2.6, -2.1, sm(k)), 2.2, lerp(3.6, 3.0, sm(k))), vat(.3, 1.6, -1.8), F2(44, 60), t, .004, F2(.1, 0), F2(0, -.05)); pl(PL[0], ...vat(0, 3, -2.6), 3, 0xfff0d8, 8); keyOn(POPE, 1.2, 0xfff0e0, 1.8, .3, 0);
  },
  pope_cu(u, d, t) {
    use(VAT); look("vat"); SHADOW_EXT = 6; showB(POPE, true); sitB(POPE, VX + 1.6, .25, Math.PI, .6, { a: [[1.1, .05], [1.2, .05]], hp: .12 });
    PEN.visible = true; holdIn(POPE, PEN, { arm: 1, y: -.72, z: .2, rx: .5 }); faceB(POPE, { e: u > d * .5 ? "closed" : "open", b: "worry", m: "flat" });
    const k = sm(clamp(u / d)); frame(vat(lerp(.2, .5, k), 2.0, lerp(-2.6, -2.2, k)), vat(1.6, 1.55, .2), F2(36, 50), t, .003, F2(-.3, 0), F2(.02, -.05)); keyOn(POPE, 1.3, 0xfff0e0, 1.5, .3, 0);
  },
  refused(u, d, t) {
    use(HQ); look("hq"); SHADOW_EXT = 8; showB(GEN, true); standB(GEN, 1.0, HZ + .9, Math.PI, t, { a: [[.2, .1], [lerp(.9, .3, ss(u, d * .35, d * .55)), .1]], hp: .15 }); faceB(GEN, { e: "open", b: "down", m: "flat" });
    showB(GEN2, true); standB(GEN2, -1.5, HZ + .8, Math.PI - .3, t, { hp: .1 }); faceB(GEN2, { e: "open", b: "down", m: "flat" });
    HORD.position.set(1.2, 1.06 + (1 - ss(u, d * .35, d * .55)) * .5, .35); HORD.rotation.set(-Math.PI / 2 + (1 - ss(u, d * .35, d * .55)) * .9, 0, -.15);
    const k = sm(clamp(u / d)); frame(hq(lerp(2.6, 2.2, k), 2.6, lerp(-2.4, -2.0, k)), hq(.2, 1.6, .4), F2(46, 62), t, .004, 0, F2(0, -.05)); keyOn(GEN, 1.2, 0xfff0e0, 1.8, .3, 0); keyOn(GEN2, 1.0, 0xfff0e0, 1.8, .3, 0, PL[1]);
  },
  parcels(u, d, t) {
    dugSet(); BOXB.visible = false; OPENP.visible = true;
    [0, 2, 4].forEach((j, i) => { const F = BR[j]; showB(F, true); sitB(F, DX + [-1.2, 1.2, 0][i], [-.6, -.6, .35][i], [Math.PI / 2, -Math.PI / 2, Math.PI][i], .42, { a: [[1.0, .1], [1.0, .1]], hp: .25 }); faceB(F, { e: "happy", m: i === 1 ? "grin" : "smile" }); });
    const k = sm(clamp(u / d)); frame(dug(lerp(.5, .2, k), 1.95, lerp(-2.0, -1.85, k)), dug(0, 1.0, -.2), F2(56, 72), t, .004, 0, F2(0, -.05)); keyOn(BR[0], .8, 0xffc890, 1.4, .3, 0); keyOn(BR[2], .8, 0xffc890, 1.4, .3, 0, PL[2]);
  },
  brassbox(u, d, t) {
    dugSet({ k: 1.0 }); pl(PL[1], ...dug(.3, 1.9, .6), 1.6, 0xffd8a8, 5); OPENP.visible = false; SOCKS.visible = CAKE.visible = LETTER.visible = DCANDLE.visible = false; BOXB.visible = true; BOXB.userData.lid.rotation.x = -lerp(0, 1.75, ss(u, d * .5, d * .8));
    const k = sm(clamp(u / d)); frame(dug(lerp(.15, .05, k), lerp(1.75, 1.5, k), lerp(.25, .1, k)), dug(0, .8, -.6), F2(36, 50), t, .002, F2(-.3, 0), F2(0, -.05));
  },
  tree_cart(u, d, t) {
    front("dusk", { frost: .2 }); treesLit(0, t); sunGlow([-.9, .12, .2], 0xffa060, 1.0);
    [1, 3, 4].forEach((j, i) => { const F = GE[j]; showB(F, true); const k = clamp(u / d * .8 + i * .12); walkTo(F, [[-12 + i * 1.6, GZ - .5], [6 + i * 1.6, GZ - .5]], k, t, { amp: .4 }); F.arm[0].rotation.x = -1.0; F.arm[1].rotation.x = -1.0; faceB(F, { e: "happy", m: "smile" });
      if (i < 2) { holdIn(F, CARRY[i], { arm: 1, y: -.5, z: .45, x: -.3 }); CARRY[i].rotation.set(0, 0, 0); } });
    const k = sm(clamp(u / d)); frame([lerp(-6, -1, k), 3.6, GZ + 4.2], [lerp(-6, 2, k), -.3, GZ - .5], F2(44, 62), t, .006, 0, F2(0, -.05)); keyOn(GE[3], .8, 0xffc0a0, 2, .3, 0); pl(PL[0], lerp(-6, 2, k), 3, GZ + 1, 5, 0xffc0a0, 16);
  },
  // ---- 03 Christmas Eve: frost, letters, the sentry, the lights, the singing, the shouts
  frost(u, d, t) {
    const fr = ss(u, 0, d * .8); front("frost", { frost: fr, look: { ...LOOKS.frost, fog: [mixc(0x0c1224, 0x101830, fr), 30, 200] } }); treesLit(0, t);
    const k = sm(clamp(u / d)); setCam([lerp(-8, -4, k), lerp(1.2, 2.4, k), lerp(9, 6, k)], [lerp(-2, 2, k), F2(.4, .8), -8], F2(40, 60), t, .004); moonAt([.3, .45, -.8], 13);
  },
  letter(u, d, t) {
    dugSet(); OPENP.visible = false; CANDLE.visible = false; SOCKS.visible = false;
    showB(BR[3], true); sitB(BR[3], DX + 0, .45, Math.PI, .42, { a: [[1.15, .05], [1.25, .05]], hp: .3 }); faceB(BR[3], { e: "half", m: "smile" }); PEN.visible = true; holdIn(BR[3], PEN, { arm: 1, y: -.72, z: .25, rx: .3 });
    showB(BR[5], true); standB(BR[5], DX - 1.6, -1.2, .7, t, { a: [[.3, .1], [.3, .1]], l: [Math.sin(t * 6) * .12, -Math.sin(t * 6) * .12] }); BR[5].body.position.y = Math.abs(Math.sin(t * 6)) * .04; faceB(BR[5], { e: "closed", m: "wavy" });
    const k = sm(clamp(u / d)); frame(dug(lerp(-1.2, -.9, k), 2.0, lerp(-1.9, -1.6, k)), dug(-.2, 1.2, .1), F2(50, 66), t, .003, 0, F2(0, -.05)); keyOn(BR[3], 1.0, 0xffc890, 1.4, .3, 0); keyOn(BR[5], .6, 0xffc890, 1.4, .3, 0, PL[2]);
  },
  letter_cu(u, d, t) {
    dugSet({ k: 1.6 }); OPENP.visible = false; SOCKS.visible = CAKE.visible = false; PEN.visible = true;
    PEN.position.set(DX - .3 + Math.sin(t * 3) * .1, .79 + Math.max(0, Math.sin(t * 11)) * .015, -.55 + .05 + Math.sin(t * .7) * .04); PEN.rotation.set(-.5, 2.6, 0);
    const k = sm(clamp(u / d)); frame(dug(lerp(-.32, -.3, k), lerp(1.75, 1.55, k), lerp(-.05, -.12, k)), dug(-.3, .76, -.55), F2(36, 52), t, .002, 0, F2(0, -.02));
  },
  sentry(u, d, t) {
    front("frost"); treesLit(.3, t); showB(BR[6], true); stepOn(BR[6], 0, 1, t, { hy: lerp(0, -.5, ss(u, d * .4, d * .7)), a: [[.3, .1], [lerp(.1, 1.6, ss(u, d * .5, d * .75)), .3]] }); faceB(BR[6], { e: "wide", b: "up", m: u > d * .5 ? "O" : "o" });
    showB(BR[1], true); inTrench(BR[1], -2.2, 1, t, { dz: 19.0, ry: Math.PI * .75 + ss(u, d * .5, d * .9) * .4 }); faceB(BR[1], { e: "open", b: "worry", m: "flat" });
    const k = sm(clamp(u / d)); frame([lerp(1.9, 1.4, k), 2.0, lerp(12.6, 13.3, k)], [0, 1.75, 16.45], F2(40, 56), t, .005, 0, F2(0, -.04)); keyOn(BR[6], 1.0, 0xc8d4f4, 1.6, .3, 0); pl(PL[0], -6, 1.6, -15, 3, 0xffb860, 30);
  },
  lights_far(u, d, t) {
    front("frost"); treesLit(lerp(.3, .7, clamp(u / d)), t); const k = sm(clamp(u / d));
    frame([0, 1.6, 16.3 - k * .2], [lerp(-6, 4, k), 1.3, -15.6], F2(16, 26), t, .002, 0, F2(-.05, -.1)); moonAt([.3, .45, -.8], 10);
  },
  trick(u, d, t) {
    front("frost"); treesLit(.7, t);
    [0, 2, 4].forEach((j, i) => { const F = BR[j]; showB(F, true); stepOn(F, [-1.6, 0, 1.6][i], 1, t, { hy: [.2, 0, -.2][i], a: [[.3, .1], [.6, .1]] }); faceB(F, { e: "open", b: "worry", m: i === 1 ? "wavy" : "flat" });
      RIFLES[i].visible = true; holdIn(F, RIFLES[i], { arm: 1, y: -.7, z: .15, rx: -Math.PI / 2 + .15 }); });
    const k = sm(clamp(u / d)); frame([lerp(.9, .5, k), 2.1, lerp(12.2, 12.8, k)], [0, 1.7, 16.45], F2(46, 62), t, .005, 0, F2(0, -.04)); keyOn(BR[2], 1.0, 0xc8d4f4, 1.8, .3, 0); keyOn(BR[0], .7, 0xc8d4f4, 1.8, .3, 0, PL[1]); pl(PL[0], 0, 1.8, -14, 3, 0xffb860, 34);
  },
  trees_line(u, d, t) {
    front("frost"); treesLit(1, t); const k = sm(clamp(u / d));
    [0, 1, 3, 4, 6].forEach((j, i) => { const F = GE[j]; showB(F, true); stepOn(F, -12 + i * 6 + 1.5, -1, t, { hp: -.08, hy: Math.sin(t + i) * .1 }); faceB(F, { e: i % 2 ? "happy" : "open", m: "o" }); });
    setCam([lerp(-18, 10, k), 2.0, -9.5], [lerp(-14, 14, k), 1.1, -15.6], F2(40, 58), t, .004); pl(PL[0], lerp(-14, 14, k), 2.2, -13.5, 6, 0xffb860, 10); moonAt([.3, .45, -.8], 12);
  },
  choir(u, d, t) {
    front("frost"); treesLit(1, t);
    [0, 1, 3, 4, 6].forEach((j, i) => { const F = GE[j]; showB(F, true); inTrench(F, [-3, -1.5, 0, 1.5, 3][i], -1, t, { dz: [18.3, 18.8, 18.5, 18.9, 18.3][i], ry: [.45, .2, 0, -.2, -.45][i], hp: -.15 });
      faceB(F, { e: i === 2 ? "closed" : "happy", m: Math.sin(t * 2.1 + i * .4) > -.3 ? "O" : "o", noBlink: true }); });
    const k = sm(clamp(u / d)); frame([lerp(-.4, .4, k), lerp(.95, .75, k), lerp(-16.5, -16.8, k)], [0, .45, -18.6], F2(62, 74), t, .004, 0, F2(0, .02));
    pl(PL[0], 0, 1.9, -16.4, 4.5, 0xffb060, 7); pl(PL[1], -3.5, 1.9, -16.4, 2.2, 0xffb060, 6); pl(PL[2], 3.5, 1.9, -16.4, 2.2, 0xffb060, 6);
  },
  brit_sing(u, d, t) {
    front("frost"); treesLit(1, t); const clap = u < d * .4;
    [0, 2, 3, 5, 6].forEach((j, i) => { const F = BR[j]; showB(F, true); inTrench(F, [-2.6, -1.2, 0, 1.3, 2.6][i], 1, t, { dz: [18.4, 18.9, 18.5, 18.9, 18.4][i], ry: Math.PI + [-.45, -.2, 0, .2, .45][i], hp: -.08,
      a: clap ? [[1.1, -.25 - Math.max(0, Math.sin(t * 16 + i)) * .2], [1.1, -.25 - Math.max(0, Math.sin(t * 16 + i)) * .2]] : undefined });
      faceB(F, { e: "happy", m: clap ? "grin" : Math.sin(t * 2.3 + i) > -.2 ? "O" : "o", noBlink: true }); });
    const k = sm(clamp(u / d)); frame([lerp(.4, -.4, k), lerp(.95, .75, k), lerp(16.5, 16.8, k)], [0, .45, 18.6], F2(62, 74), t, .004, 0, F2(0, .02)); pl(PL[0], 0, 1.9, 16.4, 2.4, 0xffd8b0, 7); pl(PL[1], 0, 2, 13, 1.5, 0xa8b8e8, 9); moonAt([0, .4, -.9], 8);
  },
  shout(u, d, t) {
    front("frost"); treesLit(1, t);
    [0, 3].forEach((j, i) => { const F = GE[j]; showB(F, true); stepOn(F, [-1, 3][i], -1, t, { a: [[2.4, .3], [2.4, .3]] }); faceB(F, { e: "happy", m: "O" }); });
    [1, 4].forEach((j, i) => { const F = BR[j]; showB(F, true); stepOn(F, [-2, 1.5][i], 1, t, { a: i ? [[2.6, .2], [.2, .1]] : undefined }); faceB(F, { e: "happy", m: "grin" }); });
    const k = sm(clamp(u / d)); frame([lerp(3.9, 3.4, k), 2.25, 17.6], [1, 1.75, -16.4], F2(14, 24), t, .002, 0, F2(0, -.04)); pl(PL[0], 0, 2.2, -13.5, 6, 0xffb860, 12); moonAt([.2, .35, -.9], 11);
  },
  noshoot(u, d, t) {
    front("frost"); treesLit(1, t); const F = GE[1]; showB(F, true); stepOn(F, 1.6, -1, t, { a: [[2.2, -.1], [2.2, -.1]], lean: -.05 }); faceB(F, { e: "open", b: "up", m: u > d * .6 ? "O" : "talk", talk: u < d * .6 });
    showB(GE[3], true); stepOn(GE[3], -1.7, -1, t, { hy: .5 }); faceB(GE[3], { e: "open", m: "smile" });
    const k = sm(clamp(u / d)); frame([lerp(2.0, 1.6, k), 2.0, lerp(-11.2, -12.2, k)], [1.2, 1.7, -16.4], F2(38, 52), t, .004, F2(.05, 0), F2(0, -.03)); pl(PL[0], .8, 2.2, -14.6, 3.5, 0xffb860, 6); keyOn(F, .6, 0xc8d4f4, 2, .3, 0, PL[1]);
  },
  quiet(u, d, t) {
    front("frost"); treesLit(1, t); const k = sm(clamp(u / d));
    setCam([lerp(30, 34, k), lerp(14, 22, k), lerp(34, 46, k)], [0, F2(0, 3), -10], F2(40, 60), t, .004); moonAt([-.4, .35, -.85], 16);
  },
  // ---- 04 Christmas Day: mist, climbing out, the handshake, the crowds
  dawn(u, d, t) {
    front("dawn"); const k = sm(clamp(u / d)); setCam([lerp(-2, 3, k), lerp(1.5, 2.2, k), 7], [lerp(5, 9, k), F2(.8, 1.4), -12], F2(42, 62), t, .004); sunGlow([-.7, .1, .3], 0xffc890, .8);
  },
  climb_ge(u, d, t) {
    front("dawn"); const F = GE[0]; showB(F, true); const k = ss(u, d * .05, d * .75);
    if (k < 1) climbOut(F, 0, -1, k, t); else standB(F, 0, -14.3, 0, t, { a: [[2.6, .35], [2.6, .35]] });
    if (k >= 1 || u > d * .6) { F.arm[0].rotation.set(-2.6, 0, -.35); F.arm[1].rotation.set(-2.6, 0, .35); }
    faceB(F, { e: "open", b: "worry", m: "flat" });
    showB(GE[3], true); stepOn(GE[3], -1.8, -1, t, { hy: .5 }); faceB(GE[3], { e: "wide", b: "worry", m: "o" });
    const kc = sm(clamp(u / d)); frame([lerp(3.0, 2.2, kc), 1.3, lerp(-7.5, -8.6, kc)], [0, 1.6, -14.8], F2(40, 58), t, .004, F2(-.05, 0), F2(-.05, -.1)); keyOn(F, 1.0, 0xffe0c0, 2, .3, 0);
  },
  climb_br(u, d, t) {
    front("dawn"); const xs = [.6, -1.6, 2.6, -3.4];
    [0, 2, 4, 1].forEach((j, i) => { const F = BR[j]; showB(F, true); const k = ss(u, d * (.08 + i * .2), d * (.4 + i * .2)); if (k < 1) climbOut(F, xs[i], 1, k, t);
      else walkTo(F, [[xs[i], 14.3], [xs[i] * .5, 10.5]], clamp((u - d * (.4 + i * .2)) / 2.5), t); faceB(F, { e: "open", b: i ? "n" : "worry", m: i ? "smile" : "flat" }); });
    const kc = sm(clamp(u / d)); frame([lerp(-6, -5, kc), lerp(1.6, 2.2, kc), lerp(8.5, 7.5, kc)], [-.2, .8, 14.6], F2(44, 60), t, .004, 0, F2(-.05, -.08));
  },
  meet(u, d, t) {
    front("dawn"); const w = ss(u, 0, d * .9);
    showB(BR[0], true); walkTo(BR[0], [[1.4, 6], [.6, .6]], w, t); showB(GE[0], true); walkTo(GE[0], [[-1.4, -6], [-.6, -.6]], w, t, { hy: 0 });
    faceB(BR[0], { e: "open", m: "smile" }); faceB(GE[0], { e: "open", m: "smile" });
    const k = sm(clamp(u / d)); setCam([lerp(9, 6.5, k), 1.8, lerp(-1, -.5, k)], [0, 1.5, 0], F2(42, 60), t, .004); sunGlow([-.7, .1, .3], 0xffc890, .2); scene.fog.near = 14; scene.fog.far = 90; keyOn(BR[0], .7, 0xffe8d0, 2, .3, 0);
  },
  shake(u, d, t) {
    front("dawn"); standB(BR[0], .5, 0, -Math.PI / 2 + .55, t, { a: [[0, .04], [.95, .1]] }); standB(GE[0], -.5, 0, Math.PI / 2 - .55, t, { a: [[.95, .1], [0, .04]] }); showB(BR[0], true); showB(GE[0], true);
    const s = Math.sin(t * 8) * .14 * (1 - ss(u, d * .7, d)); BR[0].arm[1].rotation.x = -.95 - s; GE[0].arm[0].rotation.x = -.95 + s;
    faceB(BR[0], { e: "happy", m: "grin" }); faceB(GE[0], { e: "happy", m: "grin" });
    const k = sm(clamp(u / d)); frame([lerp(-.4, .3, k), lerp(2.2, 2.1, k), lerp(3.6, 3.0, k)], [0, 1.75, 0], F2(42, 58), t, .003, 0, F2(-.15, -.1)); keyOn(BR[0], .9, 0xffe8d0, 1.6, .3, 0); keyOn(GE[0], .9, 0xffe8d0, 1.6, .3, 0, PL[1]);
  },
  crowd(u, d, t) {
    front("day"); const G = [[BR[1], GE[1], -7, 2], [BR[2], GE[2], -3, -1], [BR[3], GE[3], 1, 1.5], [BR[4], GE[4], 4.5, -.5], [BR[5], GE[5], 8, 1.2], [BR[6], GE[6], 12, -1], [BR[0], GE[0], -11, -.5]];
    G.forEach(([b, g, x, z], i) => { showB(b, true); showB(g, true); standB(b, x + .6, z + .4, Math.PI + .7, t, { a: [[.2, .1], [.6 + Math.sin(t * 2.4 + i) * .25, .1]] }); standB(g, x - .6, z - .4, .7, t, { a: [[.6, .1], [.2, .1]] });
      faceB(b, { e: "happy", m: i % 2 ? "grin" : "talk", talk: i % 2 === 0 }); faceB(g, { e: i % 3 ? "open" : "happy", m: "grin" }); });
    const k = sm(clamp(u / d)); setCam([lerp(-18, 16, k), F2(10, 13), 18], [lerp(-8, 8, k), 0, 0], F2(40, 60), t, .004);
  },
  spread(u, d, t) {
    front("day"); const k = sm(clamp(u / d));
    for (let i = 0; i < 7; i++) { const b = BR[i], g = GE[i], x = -30 + i * 10, on = k * 7 > i; showB(b, on); showB(g, on); if (!on) continue;
      standB(b, x + .5, .4, Math.PI + .6, t); standB(g, x - .5, -.4, .6, t); faceB(b, { e: "happy", m: "grin" }); faceB(g, { e: "happy", m: "grin" }); }
    setCam([lerp(-34, 20, k), F2(13, 18), 22], [lerp(-26, 24, k), 0, -2], F2(40, 60), t, .004);
  },
  // ---- 05 a day of peace: gifts, beer, the barber, photographs, football, the burials
  swap(u, d, t) {
    front("day"); showB(BR[3], true); showB(GE[1], true); standB(BR[3], .5, 0, -Math.PI / 2 + .55, t, { a: [[.2, .1], [1.0, .1]], hp: .25 }); standB(GE[1], -.5, 0, Math.PI / 2 - .55, t, { a: [[1.0, .1], [.2, .1]], hp: .25 });
    faceB(BR[3], { e: "happy", m: "grin" }); faceB(GE[1], { e: "open", m: "smile" });
    const ph = Math.min(4, Math.floor(clamp(u / d) * 5)); const it = [CIGARS, CIGARS, CHOC, PUD, BUTTON][ph];
    holdIn(ph % 2 ? BR[3] : GE[1], it, { arm: ph % 2 ? 1 : 0, y: -.82, z: .3 });
    const k = sm(clamp(u / d)); frame([lerp(-.5, .5, k), 2.15, lerp(F2(3.2, 4.6), F2(2.8, 4.2), k)], [0, 1.5, 0], F2(42, 58), t, .003, F2(-.2, 0), F2(0, -.3));   // 9:16: wider and lower, under the chapter card and list   // 9:16: heads low, under the chapter card and list
    keyOn(BR[3], .8, 0xffe8d0, 1.6, .3, 0); keyOn(GE[1], .8, 0xffe8d0, 1.6, .3, 0, PL[1]);
  },
  beer(u, d, t) {
    front("day"); const k = clamp(u / d), bz = lerp(-12, -1.2, ss(u, d * .05, d * .55));
    BARREL.visible = true; BARREL.position.set(18, .44, bz); BARREL.rotation.set(0, 0, Math.PI / 2); BARREL.rotateOnWorldAxis(new THREE.Vector3(1, 0, 0), (bz + 12) / .45);
    showB(GE[2], true); walkTo(GE[2], [[18, bz - 1.1], [18, bz - 1.0]], u < d * .55 ? .5 : 1, t, { ry: 0 }); GE[2].torso.rotation.x = .4; GE[2].arm[0].rotation.x = -1.4; GE[2].arm[1].rotation.x = -1.4; faceB(GE[2], { e: "happy", m: "grin" });
    showB(CAPT, true); standB(CAPT, 18.6, 2.6, Math.PI, t, { a: [[.2, .1], [lerp(.2, 1.0, ss(u, d * .6, d * .75)), .1]] }); faceB(CAPT, { e: "happy", m: "grin" }); if (u > d * .6) holdIn(CAPT, PUD, { arm: 1, y: -.8, z: .3 });
    showB(GE[5], true); standB(GE[5], 16.4, -3.4, .4, t); faceB(GE[5], { e: "open", m: "smile" });
    const kc = sm(k); frame([lerp(25, 23, kc), 3.2, lerp(-1, 4, kc)], [18, .8, lerp(-6, .4, kc)], F2(40, 56), t, .004, 0, F2(0, -.05)); keyOn(CAPT, .7, 0xffe8d0, 2, .3, 0);
  },
  barber(u, d, t) {
    front("day"); CRATE.visible = true; CRATE.position.set(0, 0, 0); CRATE.rotation.set(0, .3, 0);
    showB(GE[4], true); sitB(GE[4], 0, .05, .3 + Math.PI, .48, { a: [[.5, .08], [.5, .08]], hp: .2 }); faceB(GE[4], { e: "closed", m: "smile" });
    showB(BR[1], true); standB(BR[1], .2, .75 + .25, Math.PI + .3, t, { a: [[1.25, .1], [1.0 + Math.sin(t * 7) * .1, .1]], hp: .5 }); BR[1].torso.rotation.x = .15; faceB(BR[1], { e: "open", b: "up", m: "smile" });
    SCISS.visible = true; holdIn(BR[1], SCISS, { arm: 1, y: -.76, z: .15, rx: -.8 }); SCISS.children[0].rotation.y = .15 + Math.sin(t * 14) * .2;
    HAIR.visible = true; HAIR.position.set(0, .02, -.2);
    [GE[1], BR[4]].forEach((F, i) => { showB(F, true); standB(F, [-1.7, 1.9][i], [1.5, 1.7][i], Math.PI + [-.6, .6][i], t, { a: [[.2, .1], [.2, .1]] }); faceB(F, { e: "happy", m: "grin" }); });
    const k = sm(clamp(u / d)); frame([lerp(-1.0, -.6, k), 2.3, lerp(-3.6, -3.1, k)], [.1, 1.55, .4], F2(44, 60), t, .003, 0, F2(0, -.04)); keyOn(GE[4], .9, 0xffe8d0, 1.6, .3, 0); keyOn(BR[1], .8, 0xffe8d0, 1.6, .3, 0, PL[1]);
  },
  family_photo(u, d, t) {
    front("day"); showB(GE[3], true); showB(BR[0], true); standB(GE[3], -.45, 0, Math.PI / 2 - .45, t, { a: [[1.15, .06], [.9, .1]], hp: .35 }); standB(BR[0], .45, 0, -Math.PI / 2 + .6, t, { a: [[.2, .1], [.3, .1]], hp: .4 });
    holdIn(GE[3], SNAP, { arm: 0, y: -.8, z: .25, rx: -.6 }); faceB(GE[3], { e: "happy", m: "smile" }); faceB(BR[0], { e: "open", b: "up", m: "smile" });
    const k = sm(clamp(u / d)); frame([lerp(.2, -.2, k), 2.15, lerp(3.1, 2.7, k)], [-.05, 1.5, 0], F2(40, 56), t, .003, F2(-.15, 0), F2(0, -.02)); keyOn(GE[3], .8, 0xffe8d0, 1.6, .3, 0); keyOn(BR[0], .8, 0xffe8d0, 1.6, .3, 0, PL[1]);
  },
  camera(u, d, t) {
    front("day"); poseGroup(t); showB(BR[5], true); standB(BR[5], 4, 7.4, Math.PI, t, { a: [[1.0, .1], [1.0, .1]], hp: .3 }); faceB(BR[5], { e: "closed", m: "smile" }); holdIn(BR[5], CAM, { arm: 1, y: -.72, z: .28, x: -.45 });
    const fl = pulse(u, d * .62, .06); grade.uniforms.uFlash.value = fl * .35;
    const k = sm(clamp(u / d)); frame([lerp(10, 9, k), 2.6, lerp(9.5, 9, k)], [4, 1.4, 2.6], F2(40, 58), t, .004, 0, F2(0, -.05));
  },
  paper(u, d, t) {
    photoShot(() => { front("day"); poseGroup(3); photoCam.position.set(4, 1.75, 7.2); photoCam.lookAt(4, 1.45, .9); CAMT.set(4, 1.4, .9); });
    RESET(); deskSet(1.1); NEWS.visible = NPHOTO.visible = true; const k = sm(clamp(u / d));
    frame(dsk(lerp(5.4, 5.6, k), lerp(9.5, 6.2, k), lerp(3.4, 2.4, k)), dsk(5.6, 0, lerp(-.4, .3, k)), F2(40, 56), t, .003, 0, F2(0, -.05));
  },
  ball(u, d, t) {
    front("day"); const F = BR[4]; showB(F, true); standB(F, 0, 0, Math.PI, t, { a: [[lerp(.2, 1.6, ss(u, d * .1, d * .4)), .1], [.2, .1]] }); faceB(F, { e: "happy", m: "grin" });
    BALL.visible = true; if (u < d * .55) holdIn(F, BALL, { arm: 0, y: -.82, z: .2 }); else { const b = clamp((u - d * .55) / .9); BALL.position.set(-.3 - b * 1.2, Math.max(.2, 2.3 - b * 2.1 + Math.sin(b * Math.PI) * .4), -.6); }
    [GE[1], GE[4], BR[2]].forEach((G, i) => { showB(G, true); standB(G, [-1.9, 1.7, -.5][i], [2.6, 2.4, 3.4][i], Math.PI + [-.5, .5, 0][i], t, { a: [[.6, .2], [.6, .2]] }); faceB(G, { e: "wide", b: "up", m: "O" }); });
    const k = sm(clamp(u / d)); frame([lerp(1.3, .9, k), 2.2, lerp(-3.6, -3.1, k)], [0, 1.7, .6], F2(48, 64), t, .003, 0, F2(0, -.04)); keyOn(F, .9, 0xffe8d0, 1.6, .3, 0);
  },
  football(u, d, t) {
    front("day"); const bx0 = Math.sin(t * .9) * 5, bz0 = Math.sin(t * .6 + 1) * 3;
    BALL.visible = true; BALL.position.set(bx0, .2 + Math.abs(Math.sin(t * 3.1)) * .9, bz0); BALL.rotation.set(t * 6, t * 4, 0);
    const P = [...BR.slice(0, 5), ...GE.slice(0, 5)];
    P.forEach((F, i) => { showB(F, true); const a = i * 1.3 + t * .4, r = 2.2 + hash(i) * 3; const x = bx0 + Math.cos(a) * r, z = bz0 + Math.sin(a) * r * .7;
      walkTo(F, [[x, z], [x + Math.cos(a + 1.6) * .2, z + Math.sin(a + 1.6) * .2]], .5, t, { run: 1, ry: face(x, z, bx0, bz0) }); faceB(F, { e: "happy", m: "grin" }); });
    for (const [x, z, k2] of [[-10, -1.2, 0], [-10, 1.2, 1], [10, -1.2, 2], [10, 1.2, 3]]) { const F = [GE[5], GE[6], BR[5], BR[6]][k2]; showB(F, true); standB(F, x, z, x < 0 ? Math.PI / 2 : -Math.PI / 2, t, { a: [[.6, .3], [.6, .3]] }); faceB(F, { e: "open", m: "smile" }); }
    const k = sm(clamp(u / d)); setCam([bx0 * .5 + lerp(-3, 3, k), F2(6, 8), 13], [bx0 * .6, .6, bz0 * .4], F2(44, 64), t, .006);
  },
  football2(u, d, t) {
    front("day"); const k = clamp(u / d), bx0 = lerp(-4, 5, k), bz0 = Math.sin(t * .8) * 1.5;
    BALL.visible = true; BALL.position.set(bx0 + .5, .2 + Math.abs(Math.sin(t * 4)) * .4, bz0); BALL.rotation.set(t * 8, 0, 0);
    showB(GE[0], true); walkTo(GE[0], [[bx0, bz0 - .4], [bx0 + .3, bz0 - .4]], .5, t, { run: 1, ry: Math.PI / 2 }); faceB(GE[0], { e: "happy", m: "grin" });
    showB(BR[0], true); walkTo(BR[0], [[bx0 - 1.2, bz0 + .8], [bx0 - .9, bz0 + .8]], .5, t, { run: 1, ry: Math.PI / 2 }); faceB(BR[0], { e: "happy", m: "grin" });
    showB(BR[2], true); walkTo(BR[2], [[bx0 - 2.4, bz0 - 1], [bx0 - 2.1, bz0 - 1]], .5, t, { run: 1, ry: Math.PI / 2 + .2 }); faceB(BR[2], { e: "open", m: "O" });
    const ck = sm(k); frame([bx0 + lerp(3.5, 4.2, ck), 1.6, bz0 + lerp(5.0, 4.4, ck)], [bx0 - .4, 1.5, bz0], F2(44, 60), t, .006, 0, F2(-.15, -.12)); keyOn(GE[0], .7, 0xffe8d0, 2, .3, 0);
  },
  service(u, d, t) {
    front("dawn", { look: { ...LOOKS.dawn, fog: [0xb8b8bc, 10, 90] } });
    const L = [BR[0], GE[0], BR[1], GE[1], GE[2], BR[2], GE[3], BR[3]];
    L.forEach((F, i) => { showB(F, true); const a = -1.1 + i * (2.2 / 7), x = Math.sin(a) * 3.2, z = -Math.cos(a) * 1.6 + 1.2; standB(F, x, z, face(x, z, 0, 3.2), t, { hp: .38, a: [[.5, -.15], [.5, -.15]] }); faceB(F, { e: "closed", b: "worry", m: "flat" }); });
    const k = sm(clamp(u / d)); frame([lerp(-.6, .6, k), 2.5, lerp(5.6, 5.1, k)], [0, 1.55, .6], F2(46, 64), t, .003, 0, F2(0, -.04)); sunGlow([-.7, .1, .3], 0xffc890, .6);
  },
  // ---- 06 the guns return: the calendar, the generals, the flag, the sheet, 1915, the last tree
  calendar(u, d, t) {
    deskSet(); CAL.visible = true; const pages = CAL.userData.pages, n = pages.length - 1;
    pages.forEach((p, i) => { const a = ss(u, d * (.12 + i * .17), d * (.12 + i * .17) + .45); p.rotation.x = i < n ? a * 2.9 : 0; p.visible = a < .97 || i === n; });
    const k = sm(clamp(u / d)); frame(dsk(-1.0, lerp(2.0, 1.8, k), lerp(5.6, 4.9, k)), dsk(-1.0, 1.3, 1.0), F2(38, 56), t, .003, 0, F2(0, 0));
  },
  generals(u, d, t) {
    use(HQ); look("hq"); SHADOW_EXT = 8; showB(GEN, true); const slam = pulse(u, d * .45, .12);
    standB(GEN, .3, HZ + .75, Math.PI, t, { a: [[lerp(.3, 1.3, ss(u, d * .3, d * .42)) - slam * .3, .1], [.2, .1]], hp: .2, lean: slam * .2 }); faceB(GEN, { e: "open", b: "down", m: "talk", talk: u > d * .5 });
    showB(GEN2, true); standB(GEN2, -1.6, HZ + .6, Math.PI - .4, t, { hp: .1 }); faceB(GEN2, { e: "open", b: "down", m: "flat" });
    const k = sm(clamp(u / d)); frame(hq(lerp(-1.4, -.9, k), 2.3, lerp(-2.6, -2.0, k)), hq(.1, 1.95, .6), F2(44, 58), t, .004 + slam * .02, F2(.1, 0), F2(0, -.08)); keyOn(GEN, 1.3, 0xfff0e0, 1.8, .3, 0); keyOn(GEN2, 1.0, 0xfff0e0, 1.8, .3, 0, PL[1]);
  },
  orders(u, d, t) {
    deskSet(1.1); ORDERS.visible = true; const s = ss(u, d * .3, d * .45), up = s < 1 ? s : 1 - ss(u, d * .45, d * .6);
    STAMPM.visible = true; STAMPM.position.set(.1, .05 + (1 - Math.sin(clamp(u / (d * .45)) * Math.PI / 2)) * 2.5 * (u < d * .45 ? 1 : 0) + ss(u, d * .5, d * .7) * 2.5, .2); STAMPI.visible = u > d * .45;
    const k = sm(clamp(u / d)); frame(dsk(lerp(.5, .3, k), lerp(6.2, 5.2, k), lerp(2.8, 2.2, k)), dsk(0, 0, .1), F2(40, 56), t, .003 + pulse(u, d * .45, .05) * .03, 0, F2(0, -.05));
  },
  flag(u, d, t) {
    front("grey", { frost: .3 }); treesLit(0, t); const F = CAPT; showB(F, true); stepOn(F, 0, 1, t, { a: [[.2, .1], [u < d * .5 ? 2.9 : .3, .15]] }); faceB(F, { e: "open", b: "worry", m: "flat" });
    if (u < d * .5) { PISTOL.visible = true; holdIn(F, PISTOL, { arm: 1, y: -.78, z: .05, rx: -Math.PI / 2 - .2 }); for (const s0 of [.12, .24, .36]) { const fl = pulse(u, d * s0, .04); if (fl > .1) { MFLASH.visible = true; MFLASH.material.opacity = fl; MFLASH.position.copy(PISTOL.position).add(PV.set(0, .3, 0)); MFLASH.scale.setScalar(.8 + fl); } } }
    FLAGP.visible = u > d * .45; FLAGP.position.set(1.2, -.1 + ss(u, d * .45, d * .7) * 1.1, 15.9); FLAGP.userData.f.rotation.y = Math.PI + Math.sin(t * 2.4) * .12;
    showB(BR[3], true); inTrench(BR[3], -1.6, 1, t, { dz: 19.0, ry: Math.PI - .4, hp: -.2 }); faceB(BR[3], { e: "open", m: "flat" });
    const k = sm(clamp(u / d)); frame([lerp(-2.4, -2.0, k), 1.5, lerp(12.6, 13.1, k)], [.5, 2.1, 16.2], F2(46, 62), t, .004, F2(-.05, 0), F2(.05, 0)); keyOn(F, .9, 0xe8ecf0, 2, .3, 0);
  },
  thanks(u, d, t) {
    front("grey", { frost: .3 }); treesLit(0, t); SHEET.visible = true; SHEET.position.set(.5, -.5 + ss(u, 0, d * .25) * 1.2, -15.9);
    const F = GCAPT; showB(F, true); const sal = bump(u, d * .45, d * .7, .2), down = ss(u, d * .72, d * .95);
    standB(F, -1.4, -16.45, 0, t, { y: STEP - down * .9, abs: true, a: [[.2, .1], [sal * 2.6, sal * .5]] }); faceB(F, { e: "open", m: down > .1 ? "flat" : "smile" });
    const k = sm(clamp(u / d)); frame([lerp(1.2, .4, k), 1.4, lerp(-8.6, -9.6, k)], [-.4, 1.8, -16.1], F2(40, 56), t, .004, F2(.05, 0), F2(.05, 0)); keyOn(F, .9, 0xe8ecf0, 2, .3, 0);
  },
  year1915(u, d, t) {
    front("night", { frost: .1 }); TREES.forEach((g) => (g.visible = false)); const g = flashes(t, 1.4, 1); hemi.intensity += g * .3;
    showB(BR[2], true); stepOn(BR[2], .4, 1, t, { hp: -.05 }); faceB(BR[2], { e: "open", b: "worry", m: "flat" });
    const k = sm(clamp(u / d)); frame([lerp(2.4, 1.8, k), 2.0, lerp(12.4, 13.0, k)], [.4, 1.8, 16.45], F2(44, 60), t, .006, 0, F2(0, -.04)); keyOn(BR[2], .9, 0xa8b8e8, 2, .3, 0); pl(PL[0], .4, 2.6, 19.5, g * 6, 0xffa060, 10);
  },
  last(u, d, t) {
    front("frost"); TREES.forEach((g, i) => (g.visible = i === 7)); treesLit(1, t); flashes(t, .25, -1);
    const T0 = TREES[7].position, k = sm(clamp(u / d)); setCam([T0.x + lerp(1.0, 3.5, k), lerp(1.8, 6.5, k), T0.z + lerp(2.6, 11, k)], [T0.x, lerp(1.6, .5, k), T0.z - lerp(0, 4, k)], F2(40, 58), t, .004);
    pl(PL[0], T0.x, 2.0, T0.z + .6, 4, 0xffb860, 6); moonAt([-.2, .4, -.9], 14);
  },
  end(u, d, t) {
    front("frost"); TREES.forEach((g, i) => (g.visible = i === 7)); treesLit(1, t);
    const T0 = TREES[7].position; setCam([T0.x + 4, 7.5 + u * .1, T0.z + 13], [T0.x, F2(-1, 0), T0.z - 6], F2(40, 58), t, .004); pl(PL[0], T0.x, 2.0, T0.z + .6, 4, 0xffb860, 6); moonAt([-.2, .4, -.9], 14);
  },
  thumb(u, d, t) {
    front("frost", { look: { ...LOOKS.frost, hemi: [0x9aaae0, 0x30344a, 1.05] } }); treesLit(1, 2);
    const T0 = TREES[8].position, mz = T0.z + 2.6, X = T0.x;
    const tr = CARRY[0]; tr.visible = true; tr.position.set(X - .9, 0, mz - .9); tr.rotation.set(0, .4, 0); tr.scale.setScalar(1.75); tr.userData.lit.forEach((f) => (f.visible = true)); tr.userData.fm.color.setRGB(1.6, 1.2, .7);
    showB(BR[0], true); standB(BR[0], X + 1.45, mz, -Math.PI / 2 + .55, 2, { a: [[0, .04], [.95, .1]] }); showB(GE[0], true); standB(GE[0], X + .45, mz, Math.PI / 2 - .55, 2, { a: [[.95, .1], [0, .04]] });
    faceB(BR[0], { e: "happy", m: "grin", noBlink: true }); faceB(GE[0], { e: "happy", m: "grin", noBlink: true });
    frame([X + 1.7, 2.05, mz + 6.2], [X + .25, 1.55, mz - .4], 42, 2, 0, -.45, -.02); pl(PL[0], X - .6, 1.8, mz - .2, 5, 0xffb860, 7);
    keyOn(BR[0], 1.3, 0xffd8b0, 1.8, .3, 0, PL[1]); keyOn(GE[0], 1.3, 0xffd8b0, 1.8, .3, 0); moonAt([-.35, .3, -.9], 16);
  },
};
