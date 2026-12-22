// ================================================================ TRUE FILE 06: THE TUNGUSKA BLAST (30 June 1908, central Siberia)
// Sets, far apart in one world and shown one at a time: the taiga around the epicentre at the origin (the forest, the river,
// the Evenki camp, Lake Cheko, the swamp Kulik dug, the ridge south of the centre); the trading post at Vanavara (x 3000);
// a European street at midnight (x 6000); space and the Earth (x 9000); Chelyabinsk (x 12000); and the indoor sets along
// z -3000: the desk (x 0) and Kulik's office (x 200). The forest's trees are one instanced system that can stand, fall in
// the shock wave, lie flat as Kulik found them in 1927, or grow back as they are today. Shots named r_* are the 9:16 reel's.

const PV = new THREE.Vector3(), RV = new THREE.Vector3(), UPV = new THREE.Vector3(0, 1, 0), AX = new THREE.Vector3(), Q2 = new THREE.Quaternion();
function rod(a, b, r, c, parent, cast = false) {        // a thin rod between two points
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz);
  const o = new THREE.Mesh(GEO[`rod${r}`] ??= new THREE.CylinderGeometry(r, r, 1, 6), pm(c, { roughness: .8 })); o.scale.y = L;
  o.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); o.quaternion.setFromUnitVectors(UPV, RV.set(dx, dy, dz).normalize());
  o.castShadow = cast; o.frustumCulled = false; parent.add(o); return o;
}
function prismG(w, h, d) {                              // a roof: a triangular prism, ridge along x
  const s = new THREE.Shape([new THREE.Vector2(-d / 2, 0), new THREE.Vector2(d / 2, 0), new THREE.Vector2(0, h)]);
  const g = new THREE.ExtrudeGeometry(s, { depth: w, bevelEnabled: false }); g.translate(0, 0, -w / 2); g.rotateY(Math.PI / 2); return g;
}
const lateM = (key, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, ...o }); LATE.push([m, key]); return m; };
const lateE = (key, k = 1, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: k, roughness: .7, ...o }); LATE.push([m, key, "emissiveMap"]); return m; };
function sunGlow(dir, c, k = 1) { skyU.uGlowD.value.set(...dir); skyU.uGlowC.value.set(c); skyU.uGlow.value = k; }
const F2 = (w, p) => (PORT ? p : w);
const BOXG = new THREE.BoxGeometry(1, 1, 1), ICOG = new THREE.IcosahedronGeometry(1, 1);
const addM = (c, o = .9) => new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
const hp = (F, w, h, d, r, c, x, y, z, parent = F.head) => { const o = rb(w, h, d, r, c, x, y, z, parent); o.frustumCulled = false; return o; };
const logT = pix(256, 256, (g, w, h) => { g.fillStyle = "#6a4c34"; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 32) { g.fillStyle = "rgba(30,18,8,.55)"; g.fillRect(0, y, w, 5); g.fillStyle = "rgba(150,110,70,.25)"; g.fillRect(0, y + 8, w, 6); } });

// ---------------------------------------------------------------- puffs: smoke and dust, one pool of soft blobs
const PUFF_N = 160;
const puffM = new THREE.MeshStandardMaterial({ color: 0xb8ac98, transparent: true, opacity: .6, depthWrite: false, roughness: 1, flatShading: true });
const PUFFS = new THREE.InstancedMesh(ICOG, puffM, PUFF_N); PUFFS.frustumCulled = false; PUFFS.visible = false; scene.add(PUFFS);
let PUFF_I = 0;
function puffsBegin(c = 0xb8ac98, o = .6) { PUFFS.visible = true; PUFF_I = 0; puffM.color.set(c); puffM.opacity = o; }
function puff(x, y, z, s) { if (PUFF_I >= PUFF_N) return; M4.compose(PP.set(x, y, z), Q.identity(), SC.set(s, s * .8, s)); PUFFS.setMatrixAt(PUFF_I++, M4); }
function puffsEnd() { for (let i = PUFF_I; i < PUFF_N; i++) { M4.compose(PP.set(0, -1e4, 0), Q.identity(), SC.set(0, 0, 0)); PUFFS.setMatrixAt(i, M4); } PUFFS.instanceMatrix.needsUpdate = true; }
function smoke(x, y, z, t, n = 10, o = {}) {           // a column of smoke rising and drifting
  for (let i = 0; i < n; i++) { const f = ((t * (o.rate ?? .35) + i / n) % 1), s = (o.s ?? .5) + f * (o.g ?? 1.6);
    puff(x + f * (o.dx ?? 2) + Math.sin(i * 2.3 + t) * .3, y + f * (o.h ?? 7), z + f * (o.dz ?? .5), s * (f < .1 ? f * 10 : 1) * (1 - ss(f, .8, 1) * .6)); }
}

// ---------------------------------------------------------------- the sky's clouds (moved to whichever set is shown)
const SKYG = grp(WORLD);
const CL_DAY = cloudField(SKYG, 46, [-1000, 1000], [130, 170], [-1000, 1000], 22, 0xf2f2f4, 3);
const CL_GREY = cloudField(SKYG, 60, [-1000, 1000], [90, 120], [-1000, 1000], 24, 0xb0aca4, 13);
const CL_SETS = [CL_DAY, CL_GREY];

// ================================================================ THE TAIGA: one heightfield; the epicentre at the origin
const RC = 15, TH0 = .39, AB = 72;                       // the standing, stripped centre; the trajectory's heading; the burst's height
const CHX = -45, CHZ = -80, SWX = 26, SWZ = -24, CAMPX = 96, CAMPZ = 58, TELX = -112, TELZ = 72, RGX = 6, RGZ = 226;
const RIVZ = (x) => 168 + 34 * Math.sin(x * .008 + .6) + 12 * Math.sin(x * .021);
const RZ = (th) => 228 - 36 * Math.cos(2 * (th - TH0));   // the edge of the fallen forest: two wings across the path
function TH(x, z) {
  let h = 3.2 * Math.sin(x * .011 + 1) * Math.cos(z * .009 - .4) + 1.8 * Math.sin(x * .023 + z * .017) + .8 * Math.sin(x * .05 - z * .04);
  h += 15 * Math.exp(-((x - RGX) ** 2 + (z - RGZ - 6) ** 2) / 1500);
  h -= 4.5 * Math.exp(-(((z - RIVZ(x)) / 8) ** 2));
  h -= 3.5 * Math.exp(-((x - CHX) ** 2 + (z - CHZ) ** 2) / 140);
  return h;
}
const th3 = (x, dy, z) => [x, TH(x, z) + dy, z];
const TAIGA = grp(WORLD);
const GEOT = new THREE.PlaneGeometry(1700, 1700, 220, 220); GEOT.rotateX(-Math.PI / 2);
const COL = { live: null, dead: null, today: null };
{ const p = GEOT.attributes.position, n = p.count, c = new THREE.Color(); COL.live = new Float32Array(n * 3); COL.dead = new Float32Array(n * 3); COL.today = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const x = p.getX(i), z = p.getZ(i), y = TH(x, z); p.setY(i, y);
    const r = Math.hypot(x, z), zone = 1 - ss(r, RZ(Math.atan2(z, x)) - 20, RZ(Math.atan2(z, x)) + 25), far = ss(r, 330, 360), nz = (hash(x * .37 + z * 1.13) - .5) * .06, rv = Math.exp(-(((z - RIVZ(x)) / 9) ** 2));
    c.set(0x3d4a2c).offsetHSL(0, 0, nz).lerp(c.clone().set(0x22402a), far).lerp(new THREE.Color(0x6a6a4e), rv * .6); c.toArray(COL.live, i * 3);
    c.set(0x3d4a2c).offsetHSL(0, 0, nz).lerp(new THREE.Color(0x5c4c3a).offsetHSL(0, 0, nz), zone).lerp(new THREE.Color(0x22402a), far).lerp(new THREE.Color(0x6a6a4e), rv * .6); c.toArray(COL.dead, i * 3);
    c.set(0x3d4a2c).offsetHSL(0, 0, nz).lerp(new THREE.Color(0x4f6630).offsetHSL(0, 0, nz), zone).lerp(new THREE.Color(0x22402a), far).lerp(new THREE.Color(0x6a6a4e), rv * .6); c.toArray(COL.today, i * 3);
  }
  GEOT.setAttribute("color", new THREE.BufferAttribute(COL.live.slice(), 3)); GEOT.computeVertexNormals(); }
const GROUND = new THREE.Mesh(GEOT, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, flatShading: true })); GROUND.receiveShadow = true; TAIGA.add(GROUND);
function groundMode(m) { if (GROUND.userData.m === m) return; GROUND.userData.m = m; GEOT.attributes.color.array.set(COL[m]); GEOT.attributes.color.needsUpdate = true; }
const waterM = new THREE.MeshStandardMaterial({ color: 0x5a7a8a, map: rep(rippleTex, 40, 2), roughness: .18, metalness: .25 });
{ const v = [], idx = []; let n = 0;
  for (let x = -850; x <= 850; x += 8) { const z = RIVZ(x), y = TH(x, z) + 1.9; v.push(x, y, z - 7, x, y, z + 7); if (n) idx.push(n - 2, n - 1, n, n - 1, n + 1, n); n += 2; }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(v, 3)); g.setIndex(idx); g.computeVertexNormals();
  const uv = []; for (let i = 0; i < n; i += 2) uv.push(i / n, 0, i / n, 1); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  const m = new THREE.Mesh(g, waterM); m.receiveShadow = true; TAIGA.add(m); }
const LAKE = new THREE.Mesh(new THREE.CircleGeometry(11, 28), waterM); LAKE.rotation.x = -Math.PI / 2; LAKE.position.set(CHX, TH(CHX, CHZ) + 2.0, CHZ); TAIGA.add(LAKE);
const SWAMP = grp(TAIGA);
for (const [x, z, r] of [[SWX, SWZ, 3.2], [SWX + 5, SWZ + 2, 2.2], [SWX - 4, SWZ + 3, 2.6], [SWX + 1, SWZ - 4.5, 1.8]]) {
  const m = new THREE.Mesh(new THREE.CircleGeometry(r, 16), pm(0x3a4a3a, { roughness: .2, metalness: .2 })); m.rotation.x = -Math.PI / 2; m.position.set(x, TH(x, z) + .12, z); SWAMP.add(m); }
for (let i = 0; i < 40; i++) { const a = hash(i * 1.7) * 6.28, r = 2 + hash(i * 2.3) * 7, x = SWX + Math.cos(a) * r, z = SWZ + Math.sin(a) * r; bx(.06, .6 + hash(i) * .5, .06, 0x8a8a4a, x, TH(x, z) + .3, z, SWAMP, false); }
const PIT = grp(TAIGA, SWX - 1, TH(SWX - 1, SWZ + 6) , SWZ + 6);   // the hole they dug, with the dirt beside it
{ const m = new THREE.Mesh(new THREE.CircleGeometry(1.4, 12), pm(0x241c14)); m.rotation.x = -Math.PI / 2; m.position.y = .06; PIT.add(m);
  const d = ico(1.3, 1, pm(0x5a4632, { flatShading: true }), 2.2, 0, .3, PIT); d.scale.y = .45; }

// ---------------------------------------------------------------- the trees: one instanced system (a trunk and three tiers each)
const TIERS = [[2.5, 1.5, 2.5], [1.9, 1.3, 3.8], [1.2, 1.1, 5.0]];
const TR = [];
for (let gz = -345; gz <= 345; gz += 7.5) for (let gx = -345; gx <= 345; gx += 7.5) {
  const x = gx + (hash(gx * 1.31 + gz * .71) - .5) * 5.5, z = gz + (hash(gx * .93 + gz * 1.97) - .5) * 5.5, r = Math.hypot(x, z);
  if (r > 348 || Math.abs(z - RIVZ(x)) < 9.5) continue;
  if (Math.hypot(x - CAMPX, z - CAMPZ) < 26 || Math.hypot(x - TELX, z - TELZ) < 9 || Math.hypot(x - CHX, z - CHZ) < 14 || Math.hypot(x - SWX, z - SWZ) < 10) continue;
  const th = Math.atan2(z, x), rz = RZ(th), h1 = hash(x * 3.7 + z * 1.3), p = 1 - ss(r, rz - 45, rz + 8);
  TR.push({ x, z, y: TH(x, z), r, s: .9 + hash(x + z * 7.1) * .55, ux: r > .01 ? x / r : 1, uz: r > .01 ? z / r : 0, yaw: hash(x * 1.9 + z) * 1.5,
    f: r >= RC && h1 < p, fa: (Math.PI / 2 - .05 - hash(z * 2.3 + x) * .08) * (hash(x * 5.1 - z) > .06 ? 1 : .55) + (hash(z * 1.1 + x * 2.9) - .5) * .25 * 0, sk: (hash(x * 2.2 + z * 3.3) - .5) * .3, h2: hash(x * 4.4 + z * .7) });
}
const NT = TR.length;
const trunkM = new THREE.MeshStandardMaterial({ color: 0x5a3e2c, roughness: .9 }), leafM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .85 });
const TRK = new THREE.InstancedMesh(BOXG, trunkM, NT), TIER = TIERS.map(() => new THREE.InstancedMesh(rbg(1, 1, 1, .12), leafM, NT));
{ const col = new THREE.Color();
  TR.forEach((T, i) => { col.set(0x2f5a3a).offsetHSL((hash(i * 7.7) - .5) * .04, 0, (hash(i * 5.3) - .5) * .08); TIER.forEach((m, j) => m.setColorAt(i, col.clone().offsetHSL(0, 0, j * .025))); });
  for (const m of [TRK, ...TIER]) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; TAIGA.add(m); } }
let TKEY = "";
function trees(mode, R = 0) {        // live | wave (R: how far the shock front has come) | dead (as Kulik found it) | today (grown back)
  const key = mode + "|" + R.toFixed(2); if (key === TKEY) return; TKEY = key;
  trunkM.color.set(mode === "dead" ? 0xbab2a2 : 0x5a3e2c);
  for (let i = 0; i < NT; i++) {
    const T = TR[i]; let a = 0, strip = false, s = T.s;
    if (mode === "wave") { if (T.r < RC) strip = R > T.r + 3; else if (T.f) a = T.fa * ss(R - T.r, 0, 9); else if (R > T.r) a = .06 * ss(R - T.r, 0, 9); }
    else if (mode === "dead") { if (T.r < RC) strip = true; else if (T.f) { a = T.fa; strip = true; } }
    else if (mode === "today") s = T.s * (.5 + T.h2 * .45);
    AX.set(T.uz, 0, -T.ux); Q2.setFromAxisAngle(AX, a); Q.setFromAxisAngle(UPV, T.yaw); Q.premultiply(Q2);
    const lift = Math.sin(a) * .3 * s;
    PV.set(0, 2.3 * s, 0).applyQuaternion(Q2); M4.compose(PP.set(T.x + PV.x, T.y + PV.y + lift, T.z + PV.z), Q, SC.set(.42 * s, 4.6 * s, .42 * s)); TRK.setMatrixAt(i, M4);
    for (let j = 0; j < 3; j++) { const [w, h, yc] = TIERS[j], k = strip ? 0 : 1; PV.set(0, yc * s, 0).applyQuaternion(Q2);
      M4.compose(PP.set(T.x + PV.x, T.y + PV.y + lift, T.z + PV.z), Q, SC.set(w * s * k, h * s * k, w * s * k)); TIER[j].setMatrixAt(i, M4); }
  }
  TRK.instanceMatrix.needsUpdate = true; TIER.forEach((m) => (m.instanceMatrix.needsUpdate = true));
}
const LOGN = 900, LOGS = new THREE.InstancedMesh(BOXG, pm(0x5e6a40, { roughness: 1 }), LOGN);   // today: the old trunks under the moss
{ let k = 0; for (let i = 0; k < LOGN && i < 9000; i++) { const a = hash(i * 1.37) * 6.28, r = 20 + hash(i * 2.11) * 190, x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (Math.abs(z - RIVZ(x)) < 10 || Math.hypot(x - CHX, z - CHZ) < 13 || Math.hypot(x - TELX, z - TELZ) < 8) continue;
    const s = .8 + hash(i * 3.3) * .5; Q.setFromAxisAngle(UPV, -a + Math.PI / 2 + (hash(i * 5.5) - .5) * .3);
    M4.compose(PP.set(x, TH(x, z) + .15, z), Q, SC.set(.4 * s, .34 * s, 6.5 * s)); LOGS.setMatrixAt(k++, M4); }
  LOGS.count = k; LOGS.castShadow = true; LOGS.receiveShadow = true; LOGS.frustumCulled = false; TAIGA.add(LOGS); }

// ---------------------------------------------------------------- the blast: the fireball, its trail, the flash, the shock dome, the dust front
const FB = grp(TAIGA); { const c = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), addM(0xfff2d0, 1)); FB.add(c); const h = new THREE.Mesh(new THREE.SphereGeometry(2.6, 16, 12), addM(0xffa040, .55)); FB.add(h); }
const TRAILN = 60, TRAIL = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), addM(0xffb060, .45), TRAILN); TRAIL.frustumCulled = false; TAIGA.add(TRAIL);
const FLASHB = new THREE.Mesh(new THREE.SphereGeometry(1, 28, 18), addM(0xfff0d8, 1)); TAIGA.add(FLASHB);
const DOME = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 20, 0, Math.PI * 2, 0, Math.PI / 2), addM(0xffd0a0, .22)); DOME.material.side = DS; TAIGA.add(DOME);
const DUSTN = 300, dustM = new THREE.MeshStandardMaterial({ color: 0xa89a84, transparent: true, opacity: .55, depthWrite: false, roughness: 1, flatShading: true });
const DUST = new THREE.InstancedMesh(ICOG, dustM, DUSTN); DUST.frustumCulled = false; TAIGA.add(DUST);
const TDIR = new THREE.Vector3(Math.cos(TH0), .55, Math.sin(TH0)).normalize();       // where the fireball came from (east-south-east, above)
function fireball(k, o = {}) {      // k 0..1 along the path to the burst point; o.L: how far back it starts
  const L = o.L ?? 520, d = (1 - k) * L;
  FB.visible = k > 0 && k < 1; FB.position.set(TDIR.x * d, AB + TDIR.y * d, TDIR.z * d); FB.scale.setScalar((o.s ?? 3) * (1 + k * .8));
  TRAIL.visible = true;
  for (let i = 0; i < TRAILN; i++) { const f = i / TRAILN, dd = d + f * (o.tl ?? 160), s = (o.s ?? 3) * (1.2 - f) * (.8 + hash(i) * .4) * (k > 0 ? 1 : 0);
    M4.compose(PP.set(TDIR.x * dd + (hash(i * 3) - .5) * 2 * f * 4, AB + TDIR.y * dd + (hash(i * 5) - .5) * f * 6, TDIR.z * dd), Q.identity(), SC.set(s, s, s)); TRAIL.setMatrixAt(i, M4); }
  TRAIL.instanceMatrix.needsUpdate = true; TRAIL.material.opacity = .45 * (o.fade ?? 1);
}
function burst(k) { FLASHB.visible = k > 0 && k < 1; FLASHB.position.set(0, AB, 0); FLASHB.scale.setScalar(8 + 60 * Math.sqrt(k)); FLASHB.material.opacity = 1 - ss(k, .25, 1); }
function shock(R, k = 1) {          // the dome and the ring of dust at radius R
  DOME.visible = R > 2 && k > 0; DOME.position.set(0, -6, 0); DOME.scale.set(R, R * .55, R); DOME.material.opacity = .22 * k * (1 - ss(R, 200, 300));
  DUST.visible = R > 2 && k > 0; dustM.opacity = .55 * k;
  for (let i = 0; i < DUSTN; i++) { const a = i / DUSTN * 6.283 + hash(i) * .02, r = R - 4 + (hash(i * 3) - .5) * 10, x = Math.cos(a) * r, z = Math.sin(a) * r, s = (3 + hash(i * 7) * 4) * (.5 + .5 * ss(R, 0, 60));
    M4.compose(PP.set(x, TH(x, z) + 2 + hash(i * 9) * 3, z), Q.identity(), SC.set(s, s * .7, s)); DUST.setMatrixAt(i, M4); }
  DUST.instanceMatrix.needsUpdate = true;
}

// ---------------------------------------------------------------- the Evenki camp: three chums (conical tents), a fire, the reindeer
const CAMP = grp(TAIGA, CAMPX, TH(CAMPX, CAMPZ), CAMPZ);
const hideM = new THREE.MeshStandardMaterial({ color: 0x9a7a58, roughness: .95, side: DS, flatShading: true });
function chum(x, z, s = 1) {
  const g = grp(CAMP, x, 0, z); const p = grp(g); g.userData.p = p;
  const c = new THREE.Mesh(new THREE.ConeGeometry(2.3, 4.6, 9, 1, true), hideM); c.position.y = 2.3; c.castShadow = c.receiveShadow = true; p.add(c);
  for (let i = 0; i < 8; i++) { const a = i / 8 * 6.28 + .2; rod([Math.cos(a) * 2.2, 0, Math.sin(a) * 2.2], [-Math.cos(a) * .35, 5.6, -Math.sin(a) * .35], .05, 0x4a3424, p, true); }
  bx(.9, 1.5, .06, 0x2a2018, 0, .75, 2.02, p, false).rotation.x = -.42;
  g.scale.setScalar(s); return g;
}
const CHUMS = [chum(-5, -2, 1), chum(4.5, -4, .9), chum(.5, 5.5, 1.05)];
const CFIRE = grp(CAMP, 1.5, 0, .6);
for (let i = 0; i < 4; i++) { const l = cyl(.12, .12, 1.4, 0x3a2418, 0, .1, 0, 6, CFIRE); l.rotation.set(Math.PI / 2, i * .8, 0); }
const CFL = [0, 1, 2].map((i) => { const m = new THREE.Mesh(new THREE.ConeGeometry(.28 - i * .06, .9 - i * .15, 6), addM(i ? 0xffc050 : 0xff7a20, .85)); m.position.set((i - 1) * .14, .45, (i - 1) * .1); CFIRE.add(m); return m; });
function reindeer(x, z, ry) {
  const g = grp(CAMP, x, 0, z, ry), b = grp(g); g.userData.b = b;
  rb(1.5, .66, .6, .14, 0x6a5440, 0, 1.18, 0, b); rb(1.2, .2, .5, .08, 0xd8ccb8, 0, .86, 0, b); rb(.2, .24, .16, .06, 0xf0ece4, -.78, 1.32, 0, b);
  const legs = [[.55, .2], [.55, -.2], [-.5, .2], [-.5, -.2]].map(([lx, lz]) => { const l = grp(b, lx, 1.0, lz); bx(.15, .96, .15, 0x5a4634, 0, -.48, 0, l); bx(.17, .12, .19, 0x2a2018, 0, -.94, .02, l); return l; });
  const neck = grp(b, .66, 1.32, 0); rb(.32, .74, .32, .1, 0x7a6450, .1, .3, 0, neck).rotation.z = -.5; rb(.3, .2, .3, .08, 0xe8e0d0, .12, .12, 0, neck).rotation.z = -.5;
  const head = grp(neck, .36, .66, 0); rb(.56, .3, .3, .1, 0x6a5440, .22, 0, 0, head); bx(.1, .08, .12, 0x1a1410, .5, .02, 0, head);
  for (const s of [-1, 1]) { bx(.05, .05, .05, 0x111111, .2, .08, s * .155, head, false); bx(.1, .16, .04, 0x6a5440, -.02, .18, s * .18, head);
    rod([.0, .14, s * .08], [-.1, .7, s * .32], .03, 0xd8c8a8, head); rod([-.06, .42, s * .2], [.18, .62, s * .26], .025, 0xd8c8a8, head); rod([-.1, .7, s * .32], [.06, .92, s * .3], .025, 0xd8c8a8, head); }
  g.userData.legs = legs; g.userData.neck = neck; g.userData.head = head; return g;
}
const DEER = [[-8, 4, .4], [-6.5, 8, 2.2], [8, 3, -1.1], [9.5, 7, -.4], [-2, 10, 1.5], [6, 10.5, 2.8]].map(([x, z, ry]) => reindeer(x, z, ry));
function graze(D, t, i, o = {}) {     // grazing, or looking up (o.up), or running (o.run: distance along its heading)
  const g = D.userData; const up = o.up ?? 0;
  g.neck.rotation.z = lerp(-.9 + Math.sin(t * .9 + i) * .1, .35, up); g.head.rotation.z = lerp(-.2, .1, up);
  g.legs.forEach((l, j) => (l.rotation.z = o.run ? Math.sin(t * 14 + j * 1.7 + i) * .7 : 0));
  g.b.position.y = o.run ? Math.abs(Math.sin(t * 14 + i)) * .2 : 0;
}

// ---------------------------------------------------------------- the telescope on a clearing (today), and a few props in the forest
const TELE = grp(TAIGA, TELX, TH(TELX, TELZ), TELZ, .7);
{ for (const a of [0, 2.1, 4.2]) rod([Math.cos(a) * .8, 0, Math.sin(a) * .8], [0, 1.6, 0], .04, 0x2a2a2e, TELE, true);
  const tb = grp(TELE, 0, 1.75, 0); tb.rotation.z = .75; cyl(.22, .26, 2.4, 0xe8e8ec, 0, .3, 0, 16, tb); cyl(.27, .27, .2, 0x2a2a2e, 0, 1.5, 0, 16, tb); TELE.userData.tb = tb; }

// ================================================================ VANAVARA: the trading post, 65 km south (x 3000)
const VX = 3000, VAN = grp(WORLD, VX, 0, 0);
function hut(x, z, ry, s = 1) {
  const g = grp(VAN, x, 0, z, ry); g.scale.setScalar(s); const m = new THREE.MeshStandardMaterial({ map: rep(logT, 2, 1), roughness: .9 });
  const b = new THREE.Mesh(BOXG, m); b.scale.set(5, 2.6, 4); b.position.y = 1.3; b.castShadow = b.receiveShadow = true; g.add(b);
  const r = new THREE.Mesh(prismG(5.8, 1.7, 5.0), pm(0x6a5038, { flatShading: true })); r.position.y = 2.6; r.castShadow = true; g.add(r);
  bx(1.0, 1.8, .1, 0x2a1e16, -1.2, .9, 2.02, g); const w = bx(.9, .7, .1, 0x9ab0c0, 1.2, 1.5, 2.02, g); w.material = pm(0x8aa4b4, { roughness: .2, metalness: .3 }); bx(1.0, .1, .2, 0x4a3424, 1.2, 1.1, 2.08, g);
  return g;
}
{ const gp = plane(700, 700, pm(0x5a7a3a, { roughness: .95 }), 0, 0, 0, -Math.PI / 2, 0, VAN); gp.receiveShadow = true;
  waterB(VAN, 700, 40, 0, .08, 52, 0x4a6a7a, [30, 2]);
  hut(7.5, 1.0, Math.PI, 1.05); hut(-9, 6, Math.PI - .2, .95); hut(18, 10, Math.PI + .3, .9); hut(-20, 14, Math.PI + .1); hut(28, -4, Math.PI - .4, .85);
  for (let i = 0; i < 16; i++) bx(.12, 1.0, .12, 0x4a3424, -14 + i * 1.7, .5, 22, VAN); bx(26, .1, .08, 0x4a3424, -1, .8, 22, VAN);
  const sp = []; for (let i = 0; i < 420; i++) { const a = -Math.PI / 2 + (hash(i * 1.3) - .5) * 2.6, r = 34 + hash(i * 2.7) * 140; sp.push([Math.cos(a) * r, Math.sin(a) * r, 1.2 + hash(i * 4.1) * .9]); }
  for (let i = 0; i < 90; i++) { const x = -160 + hash(i * 3.3) * 320, z = 90 + hash(i * 5.7) * 60; sp.push([x, z, 1.2 + hash(i) * .8]); }
  forest(VAN, sp, { seed: 5 }); }
const PORCH = grp(VAN, 0, 0, 0);                         // the porch: a deck, posts, a bench, a little table, breakfast
{ bx(6, .3, 3.2, 0x7a5a3a, 0, .3, -1.2, PORCH); for (let i = 0; i < 9; i++) bx(.12, .7, .12, 0x5a3e28, -2.9 + i * .725, .8, -2.75, PORCH); bx(6, .1, .14, 0x5a3e28, 0, 1.15, -2.75, PORCH);
  bx(2.4, .12, .6, 0x6a4a2e, 0, .95, -.5, PORCH); for (const x of [-1.0, 1.0]) bx(.12, .5, .5, 0x5a3e28, x, .7, -.5, PORCH); }
const TABLE = grp(PORCH, 0, 0, -2.0); { bx(1.4, .1, .9, 0x7a5434, 0, 1.25, 0, TABLE); for (const [x, z] of [[-.6, -.35], [.6, -.35], [-.6, .35], [.6, .35]]) bx(.08, .8, .08, 0x5a3e28, x, .85, z, TABLE);
  cyl(.22, .16, .14, 0xe8e0d0, -.25, 1.37, .1, 12, TABLE); cyl(.09, .08, .2, 0x8a3a2a, .3, 1.4, -.1, 10, TABLE); rb(.5, .12, .22, .05, 0xc89048, .1, 1.36, .25, TABLE); }
const FIREN = grp(VAN, 0, 0, -520);                      // the fire in the northern sky, high and wide over the forest
const fireT = pix(512, 256, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h * .75, 10, w / 2, h * .75, w * .55); gr.addColorStop(0, "rgba(255,250,220,1)"); gr.addColorStop(.25, "rgba(255,190,90,.9)"); gr.addColorStop(.6, "rgba(255,110,40,.45)"); gr.addColorStop(1, "rgba(255,80,20,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
const FIREM = new THREE.MeshBasicMaterial({ map: fireT, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, opacity: 0 });
{ const p = new THREE.Mesh(new THREE.PlaneGeometry(900, 420), FIREM); p.position.y = 150; FIREN.add(p); }

const VFB = grp(WORLD);                                 // the fireball in the sky over Vanavara, placed on screen per shot
{ const c = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), addM(0xfff6e0, 1)); VFB.add(c); const h = new THREE.Mesh(new THREE.SphereGeometry(2.4, 16, 12), addM(0xffa040, .5)); VFB.add(h);
  for (let i = 1; i < 48; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), addM(i < 12 ? 0xffd890 : 0xff9a40, .32 - i * .005)); const s = 1.35 - i * .024; m.scale.setScalar(s); m.position.set(i * .62, i * .26, i * .12); VFB.add(m); } }
function fireSky(k) { skyU.uTop.value.lerp(tmpC.set(0x4a3450), k); skyU.uMid.value.lerp(tmpC.set(0xf09450), k); skyU.uBot.value.lerp(tmpC.set(0xe8a070), k); }
function skyAt(o, sx, sy, D, s = 1) {   // put o at screen point (sx, sy) (-1..1), D away from the camera, facing it
  camera.updateMatrixWorld(); const th = Math.tan(camera.fov * D2R / 2), tw = th * camera.aspect;
  o.position.set(sx * tw * D, sy * th * D, -D).applyMatrix4(camera.matrixWorld); o.quaternion.copy(camera.quaternion); o.scale.setScalar(s); o.visible = true;
}

// ================================================================ EUROPE AT MIDNIGHT (x 6000): a street under a glowing sky
const EX = 6000, EU = grp(WORLD, EX, 0, 0);
{ const st = new THREE.MeshStandardMaterial({ map: rep(checkTex("#5a5a60", "#4e4e54", 8), 30, 3), roughness: .8 }); plane(240, 30, st, 0, 0, 4, -Math.PI / 2, 0, EU).receiveShadow = true;
  bx(240, .2, 3, 0x8a8680, 0, .1, -6.5, EU); bx(240, .2, 3, 0x8a8680, 0, .1, 14.5, EU);
  const fac = [0x8a6a5a, 0x6a6a7a, 0x9a8a6a, 0x7a5a4a, 0x5a6a6a, 0x8a7a6a, 0x6a5a5a];
  for (let i = 0; i < 12; i++) { const x = -66 + i * 12, h = 9 + hash(i * 3.3) * 6, g = grp(EU, x, 0, -12);
    bx(11.6, h, 8, fac[i % 7], 0, h / 2, 0, g); const r = new THREE.Mesh(prismG(11.8, 2.4, 8.4), pm(0x3a3438, { flatShading: true })); r.position.y = h; r.castShadow = true; g.add(r);
    for (let fy = 2; fy < h - 1; fy += 3) for (let fx = -4; fx <= 4; fx += 2.6) { const lit = hash(i * 13 + fy * 3 + fx) > .82; const w = plane(1.1, 1.6, lit ? em(0xffc070, .9) : pm(0x1a1e2a, { roughness: .3 }), fx, fy, 4.02, 0, 0, g); w.receiveShadow = false; } }
  for (let i = 0; i < 7; i++) { const x = -60 + i * 20; bx(.16, 4.2, .16, 0x2a2a2e, x, 2.1, -4.6, EU); const l = rb(.5, .6, .5, .1, 0x2a2a2e, x, 4.4, -4.6, EU); l.material = em(0xffd8a0, .5); }
  const ct = grp(EU, 14, 0, -16); bx(5, 26, 5, 0x7a6a5a, 0, 13, 0, ct); const rf = new THREE.Mesh(new THREE.ConeGeometry(3.8, 5, 4), pm(0x3a4a4a, { flatShading: true })); rf.position.y = 28.5; rf.rotation.y = Math.PI / 4; ct.add(rf);
  plane(3.2, 3.2, lateM("clock", { roughness: .6 }), 0, 21, 2.52, 0, 0, ct); }
const CL_GLOW = cloudField(EU, 18, [-160, 160], [60, 80], [-300, -120], 14, 0xf4d8e0, 21, { alpha: .7 });

// ================================================================ SPACE (x 9000): the Earth, a comet, an asteroid
const SX = 9000, SPACE = grp(WORLD, SX, 0, 0), ER = 60;
const EARTH = new THREE.Mesh(new THREE.SphereGeometry(ER, 64, 40), lateM("globe", { roughness: .7 })); SPACE.add(EARTH); EARTH.rotation.y = -2.2;
const ATMO = new THREE.Mesh(new THREE.SphereGeometry(ER * 1.035, 64, 40), addM(0x5aa0ff, .28)); ATMO.material.side = THREE.BackSide; SPACE.add(ATMO);
const ATMO2 = new THREE.Mesh(new THREE.SphereGeometry(ER * 1.012, 64, 40), addM(0x8ac0ff, .12)); SPACE.add(ATMO2);
const COMET = grp(SPACE); { const n = ico(1.6, 1, pm(0xd8e0e8, { flatShading: true, roughness: .6 }), 0, 0, 0, COMET); COMET.userData.n = n;
  const c = new THREE.Mesh(new THREE.SphereGeometry(3.2, 16, 12), addM(0x9ad8ff, .35)); COMET.add(c); COMET.userData.c = c; }
const CTAILN = 70, CTAIL = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), addM(0xa8e0ff, .2), CTAILN); CTAIL.frustumCulled = false; SPACE.add(CTAIL);
const rockG = (() => { const g = new THREE.IcosahedronGeometry(1, 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const v = PV.fromBufferAttribute(p, i), k = 1 + (hash(Math.round(v.x * 9) + Math.round(v.y * 13) * 7 + Math.round(v.z * 17) * 3) - .5) * .35; p.setXYZ(i, v.x * k, v.y * k * .85, v.z * k); } g.computeVertexNormals(); return g; })();
const rockM = new THREE.MeshStandardMaterial({ color: 0x6a6460, roughness: .95, flatShading: true, emissive: 0xff7a30, emissiveIntensity: 0 });
const ASTER = new THREE.Mesh(rockG, rockM); ASTER.castShadow = true; SPACE.add(ASTER);
const AGLOW = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), addM(0xff9a40, .5)); SPACE.add(AGLOW);
const FRAGS = [...Array(26)].map((_, i) => { const m = new THREE.Mesh(rockG, rockM); m.scale.setScalar(.3 + hash(i * 3) * .4); SPACE.add(m); return m; });
const SFLASH = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 14), addM(0xfff0d8, 1)); SPACE.add(SFLASH);
const SPN = 50, SPARK = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6), addM(0xffb060, .6), SPN); SPARK.frustumCulled = false; SPACE.add(SPARK);
function sparks(c, k, R, dir) {     // a streak of glowing bits behind a burning body: c the head, dir the way it came from
  SPARK.visible = k > 0;
  for (let i = 0; i < SPN; i++) { const f = i / SPN, s = R * (1 - f) * (.6 + hash(i) * .6) * k;
    M4.compose(PP.set(c[0] + dir[0] * f * R * 14 + (hash(i * 3) - .5) * f * R * 2, c[1] + dir[1] * f * R * 14 + (hash(i * 5) - .5) * f * R * 2, c[2] + dir[2] * f * R * 14 + (hash(i * 7) - .5) * f * R), Q.identity(), SC.set(s, s, s)); SPARK.setMatrixAt(i, M4); }
  SPARK.instanceMatrix.needsUpdate = true;
}
const UFO = grp(TAIGA);                                  // a toy flying saucer, for the science-fiction idea
{ const d = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 2.6, .55, 24), pm(0xb8c0c8, { metalness: .5, roughness: .3 })); UFO.add(d);
  const b = new THREE.Mesh(new THREE.CylinderGeometry(2.6, 1.6, .35, 24), pm(0x8a9098, { metalness: .5, roughness: .35 })); b.position.y = -.42; UFO.add(b);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1.0, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x9ae8ff, transparent: true, opacity: .45, roughness: .1, emissive: 0x2a8aaa, emissiveIntensity: .3 })); dome.position.y = .26; UFO.add(dome);
  const al = rb(.5, .46, .44, .14, 0x7ad05a, 0, .55, 0, UFO); for (const s of [-1, 1]) bx(.1, .14, .04, 0x101010, s * .11, .6, .23, UFO, false);
  UFO.userData.lights = [...Array(8)].map((_, i) => { const a = i / 8 * 6.28, m = new THREE.Mesh(new THREE.SphereGeometry(.14, 8, 6), em([0xff4a4a, 0x4aff7a, 0x4ab0ff, 0xffe04a][i % 4], 2)); m.position.set(Math.cos(a) * 2.2, -.22, Math.sin(a) * 2.2); UFO.add(m); return m; }); }

// ================================================================ CHELYABINSK, 15 FEBRUARY 2013 (x 12000)
const CX = 12000, CITY = grp(WORLD, CX, 0, 0);
const flatsT = pix(256, 256, (g, w, h) => { g.fillStyle = "#c8c4bc"; g.fillRect(0, 0, w, h); for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = hash(x * 7 + y * 13) > .85 ? "#e8d8a8" : "#5a6a7a"; g.fillRect(x * 32 + 7, y * 32 + 8, 18, 18); g.fillStyle = "rgba(255,255,255,.5)"; g.fillRect(x * 32 + 7, y * 32 + 8, 18, 2); } });
const GLASSP = [];
{ const gp = plane(800, 800, pm(0xe8ecf2, { roughness: .9 }), 0, 0, 0, -Math.PI / 2, 0, CITY); gp.receiveShadow = true;
  plane(800, 14, pm(0x4a4c52, { roughness: .7 }), 0, .02, 0, -Math.PI / 2, 0, CITY); for (let i = 0; i < 80; i++) plane(3, .3, pm(0xe8e8e0), -400 + i * 10, .03, 0, -Math.PI / 2, 0, CITY);
  for (const side of [-1, 1]) for (let i = 0; i < 10; i++) { const x = -150 + i * 32 + side * 9, h = 16 + hash(i * 3.7 + side) * 16, z = side * 26 + side * hash(i) * 6, w = 26, d = 11;
    const m = new THREE.MeshStandardMaterial({ map: rep(flatsT, w / 4, h / 4), roughness: .8 }); const b = new THREE.Mesh(BOXG, m); b.scale.set(w, h, d); b.position.set(x, h / 2, z); b.castShadow = b.receiveShadow = true; CITY.add(b);
    bx(w + .4, .5, d + .4, 0x8a8a90, x, h + .25, z, CITY); if (side === -1 && i >= 4 && i <= 6) GLASSP.push([x, z + d / 2 + .1, w, h]); }
  const sp = []; for (let i = 0; i < 60; i++) sp.push([-200 + i * 7 + hash(i) * 3, (i % 2 ? 1 : -1) * (12 + hash(i * 3) * 3), .9 + hash(i * 5) * .3]);
  sp.forEach(([x, z, s]) => { const g = grp(CITY, x, 0, z); bx(.3 * s, 3.4 * s, .3 * s, 0x3a2e28, 0, 1.7 * s, 0, g); for (let k = 0; k < 4; k++) rod([0, (2.2 + k * .4) * s, 0], [Math.cos(k * 1.7) * 1.2 * s, (3.4 + k * .3) * s, Math.sin(k * 1.7) * 1.2 * s], .05, 0x3a2e28, g); });
  for (let i = 0; i < 10; i++) { const x = -150 + i * 34; bx(.18, 6, .18, 0x5a5a60, x, 3, 8.5, CITY); bx(1.6, .18, .3, 0x5a5a60, x - .7, 6, 8.5, CITY); } }
function car(x, z, ry, c) { const g = grp(CITY, x, 0, z, ry); rb(1.8, .7, 4.0, .2, c, 0, .7, 0, g); rb(1.6, .6, 2.0, .2, c, 0, 1.3, -.2, g); bx(1.5, .46, .06, 0x2a3440, 0, 1.32, .82, g, false);
  for (const [wx, wz] of [[-.85, 1.3], [.85, 1.3], [-.85, -1.3], [.85, -1.3]]) cyl(.36, .36, .3, 0x1a1a1a, wx, .36, wz, 12, g).rotation.z = Math.PI / 2; return g; }
const CARS = [car(-2.2, 0, 0, 0x8a2a2a), car(2.2, 0, Math.PI, 0x2a4a7a), car(-2.2, 0, 0, 0xd8d8d8), car(2.2, 0, Math.PI, 0x3a3a3a)];
const CHM = grp(CITY); { const c = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), addM(0xffffff, 1)); CHM.add(c); const h = new THREE.Mesh(new THREE.SphereGeometry(3, 16, 12), addM(0xffe0b0, .5)); CHM.add(h); }
const CTRN = 80, CTR = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshStandardMaterial({ color: 0xf4f0ea, transparent: true, opacity: .75, depthWrite: false, roughness: 1 }), CTRN); CTR.frustumCulled = false; CITY.add(CTR);
const GLN = 240, GLASS = new THREE.InstancedMesh(BOXG, new THREE.MeshStandardMaterial({ color: 0xdff0ff, emissive: 0x7a9ab8, emissiveIntensity: .5, roughness: .1, metalness: .2, transparent: true, opacity: .9 }), GLN); GLASS.frustumCulled = false; CITY.add(GLASS);
const DASH = grp(WORLD);                                 // a car's dashboard and windscreen frame, carried with the camera
{ rb(3.4, .3, 1.0, .12, 0x26262c, 0, -.72, -1.25, DASH); bx(3.4, .04, .06, 0x3a3a42, 0, -.56, -1.72, DASH);
  for (const s of [-1, 1]) bx(.16, 1.7, .16, 0x1e1e22, s * 1.3, .1, -1.5, DASH).rotation.z = -s * .28; bx(3.0, .16, .2, 0x1e1e22, 0, F2(.9, 1.4), -1.5, DASH);
  plane(.5, .16, lateE("rec", 1.2), F2(-.62, -.2), F2(.62, .40), -1.38, 0, 0, DASH); }
DASH.traverse((o) => { o.castShadow = false; });

// ================================================================ THE INDOOR SETS (z -3000): the desk, Kulik's office
const DESK = deskB(WORLD, 0, -3000, 18, 11);
const BARO = grp(DESK, -4.4, 0, -.8, .2);
{ rb(3.0, .5, 1.6, .06, 0x6a4a2e, 0, .25, 0, BARO); const drum = new THREE.Mesh(new THREE.CylinderGeometry(.7, .7, 1.3, 32), lateM("baro", { roughness: .6 })); drum.position.set(-.4, 1.15, 0); drum.castShadow = true; BARO.add(drum); BARO.userData.drum = drum;
  cyl(.72, .72, .06, 0x3a3a3e, -.4, 1.82, 0, 24, BARO); cyl(.72, .72, .06, 0x3a3a3e, -.4, .48, 0, 24, BARO);
  const arm = grp(BARO, 1.1, 1.15, 0); rod([0, 0, 0], [-.78, 0, .1], .03, 0x8a8a90, arm, true); bx(.08, .14, .08, 0x2a2a6a, -.8, 0, .1, arm); BARO.userData.arm = arm; cyl(.12, .14, 1.0, 0x8a8a90, 1.1, .7, 0, 10, BARO); }
const MAPEU = sheet(DESK, 6.4, 4.2, "mapeu", 1.6, .012, -.8, .02);
const ROUTE = routeB(grp(DESK, 1.6, .03, -.8), [[-2.7, -.62], [-1.2, -.98], [.6, -1.02], [2.24, -.54]], { y: 0, dash: .16, w: .06, c: 0xd8302a });
const MAPSIB = sheet(DESK, 5.6, 4.0, "mapsib", 3.6, .02, 3.4, -.06);
const BUTTER = sheet(DESK, 4.6, 3.7, "butter", -4.0, .022, 3.6, .05);
const PAD = grp(DESK, -7.6, .02, -2.6, -.04); rb(2.6, .12, 3.0, .04, 0x3a2a1e, 0, .06, 0, PAD);
const PAGES = [0, 1].map((i) => { const g = grp(PAD, 0, .13 + i * .01, -1.45); const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, side: DS }); const p = plane(2.4, 2.8, m, 0, 0, 1.4, -Math.PI / 2, 0, g); g.userData.m = m; return g; });
const LAMPD = lampB(DESK, 7.4, 0, -4.0); LAMPD.scale.setScalar(2.0);
const KX = 200, KZ = -3000, OFF = grp(WORLD, KX, 0, KZ);
{ const wp = pix(256, 256, (g, w, h) => { g.fillStyle = "#6a7a6a"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(30,40,30,.18)"; for (let x = 0; x < w; x += 16) g.fillRect(x, 0, 6, h); });
  roomB(OFF, 12, 9, 3.6, { floor: pm(0x5a3a26, { roughness: .6 }), wall: new THREE.MeshStandardMaterial({ map: rep(wp, 4, 1.5), roughness: .9 }), ceil: pm(0xd8d0c0) });
  plane(5.2, 3.2, lateM("mapwall", { roughness: .7 }), -.6, 2.0, -4.46, 0, 0, OFF); bx(5.5, 3.5, .06, 0x3a2418, -.6, 2.0, -4.5, OFF);
  windowB(OFF, 4.2, 2.0, -4.46, 0, 1.8, 1.6, { frame: 0xe8e0d0 });
  bx(3.2, .12, 1.6, 0x6a4a2e, 2.2, 1.05, -2.6, OFF); for (const [x, z] of [[-1.4, -.6], [1.4, -.6], [-1.4, .6], [1.4, .6]]) bx(.1, 1.0, .1, 0x4a3628, 2.2 + x, .5, -2.6 + z, OFF);
  lampB(OFF, 3.3, 1.11, -3.0).scale.setScalar(1.3); sheet(OFF, .9, 1.2, "notes", 1.4, 1.12, -2.5, .2);
  bx(1.4, 2.4, .5, 0x4a3020, -5.0, 1.2, -3.8, OFF); for (let i = 0; i < 7; i++) bx(.16, .44, .36, [0x8a3a32, 0x2a4a6a, 0x6a6a3a][i % 3], -5.5 + i * .17, 1.8, -3.7, OFF); }
const IRON = new THREE.Mesh(rockG, new THREE.MeshStandardMaterial({ color: 0x5a5854, roughness: .45, metalness: .7, flatShading: true })); IRON.scale.set(.28, .22, .24); IRON.position.set(KX + 2.6, 1.3, KZ - 2.5); IRON.castShadow = true; WORLD.add(IRON);

const SETS = [TAIGA, SKYG, VAN, EU, SPACE, CITY, DESK, OFF, DASH, IRON, VFB];
const use = (...g) => g.forEach((s) => (s.visible = true));

// ================================================================ PEOPLE
const SKIN = [0xf2c9a0, 0xe8b890, 0xf0c8a4, 0xe0b088, 0xf2cfae, 0xd8a47c, 0xc89070];
const SEM = makeBlock({ top: 0xece6d6, sleeve: 0xece6d6, vest: 0x4a3a2a, pants: 0x3a3a44, skin: 0xe8bc94, hair: "short", hairC: 0x8a7a6a, shoe: 0x2a2018, seed: 200 });
const SPOON = bx(.05, .05, .32, 0xb8b8c0, 0, -.74, .14, SEM.arm[1], false);
const EVK = [[0x7a5a3a, "short", 0x1a1410], [0x8a4a3a, "long", 0x141010], [0x5a4a3a, "short", 0x241a14]].map(([c, hair, hairC], i) => makeBlock({ top: c, sleeve: c, coat: c, stripe: [0xb83a2a, 0x2a6a8a, 0xd8a83a][i], pants: 0x4a3a2a, skin: SKIN[6 - (i % 2)], hair, hairC, shoe: 0x3a2a1a, seed: 210 + i }));
const KUL = makeBlock({ top: 0x5a5a44, sleeve: 0x5a5a44, pants: 0x3a3a30, skin: 0xe8c0a0, hair: "short", hairC: 0x3a2a1a, hat: 0x6a6048, shoe: 0x2a2018, seed: 220 });
const HELP = [0x6a5a42, 0x3a4a5a].map((c, i) => makeBlock({ top: c, sleeve: c, pants: 0x3a3a34, skin: SKIN[i + 2], hair: "short", hairC: [0x6a4a2a, 0x2a1a10][i], hat: i ? 0x4a4a40 : undefined, shoe: 0x2a2018, seed: 225 + i }));
for (const F of [KUL, ...HELP]) { const g = grp(F.torso); hp(F, .7, .8, .32, .08, 0x5a5a3a, 0, .45, -TD / 2 - .16, g); F.pack = g; }
const SHOVS = HELP.map((F) => { const g = grp(F.arm[0]); rod([0, -.5, .1], [0, -1.6, .5], .03, 0x6a4a2a, g); const b = bx(.3, .04, .36, pm(0x7a7e84, { metalness: .4, roughness: .5 }), 0, -1.68, .58, g); b.rotation.x = -.35; g.visible = false; return g; });
const NOTE = plane(.34, .44, lateM("notes", { side: DS }), 0, -.74, .2, -1.1, 0, KUL.arm[1]);
const VIL = [makeBlock({ top: 0x5a6a7a, sleeve: 0x5a6a7a, pants: 0x3a3a3a, skin: SKIN[1], hair: "short", hairC: 0x5a3a20, shoe: 0x2a2018, seed: 230 }),
  makeBlock({ top: 0x8a3a3a, dress: 0x8a3a3a, pants: 0x8a3a3a, skin: SKIN[0], hair: "bun", hairC: 0x6a4a2a, shoe: 0x2a2018, seed: 231 }),
  makeBlock({ top: 0x6a5a3a, sleeve: 0x6a5a3a, pants: 0x3a3a3a, skin: SKIN[3], hair: "short", hairC: 0x2a1a10, shoe: 0x2a2018, seed: 232, scale: .8 })];
const EUM = makeBlock({ top: 0x3a3a44, coat: 0x3a3a44, shirt: 0xe8e4d8, tie: 0x6a2a2a, pants: 0x2a2a30, skin: SKIN[0], hair: "short", hairC: 0x4a3a2a, hat: 0x2a2a2e, shoe: 0x1a1a1a, seed: 240 });
const EUW = makeBlock({ top: 0x5a3a5a, coat: 0x5a3a5a, dress: 0x5a3a5a, pants: 0x5a3a5a, skin: SKIN[4], hair: "bun", hairC: 0x8a5a2a, shoe: 0x2a1a1a, seed: 241 });
const NEWS = plane(1.0, .7, lateM("news", { side: DS }), 0, .42, TD / 2 + .42, -.22, 0, EUM.torso); NEWS.castShadow = false;
const CHP = [[0x2a3a5a, 0x5a4a3a], [0x8a3a3a, 0x3a3a3e], [0x3a3a3a, 0x6a5038]].map(([c, h], i) => makeBlock({ top: c, coat: c, pants: 0x2a2a30, skin: SKIN[i], hair: "short", hairC: 0x3a2a1a, hat: h, shoe: 0x1a1a1a, seed: 250 + i }));
const AST = makeBlock({ top: 0x3a4a5a, coat: 0x3a4a5a, pants: 0x2a2a30, skin: SKIN[2], hair: "short", hairC: 0x6a4a2a, shoe: 0x1a1a1a, seed: 260 });

// ================================================================ the canvas textures (made after the fonts load)
function TEXTURES(T) {
  const SERIF = (s) => `${s}px ISerif, serif`, TYPE = (s) => `700 ${s}px JBMono, monospace`;
  const paper = (g, w, h, c = "#e8dcc0") => { g.fillStyle = c; g.fillRect(0, 0, w, h); for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(120,90,50,${hash(i) * .05})`; g.fillRect(hash(i * 3) * w, hash(i * 7) * h, 3 + hash(i * 5) * 20, 2); } };
  T.news = txt("news", 512, 360, (g, w, h) => { paper(g, w, h, "#ece6d6"); g.fillStyle = "#1e1a16"; g.textAlign = "center"; g.font = SERIF(54); g.fillText("The Evening Courant", w / 2, 62); g.fillRect(20, 78, w - 40, 3);
    g.font = FONT(800, 40); g.fillText("STRANGE LIGHT", w / 2, 132); g.fillText("IN THE NIGHT SKY", w / 2, 176); g.font = SERIF(22); g.fillText("Sky bright as dusk at midnight", w / 2, 210);
    g.fillStyle = "rgba(30,26,22,.4)"; for (let c = 0; c < 3; c++) for (let i = 0; i < 6; i++) g.fillRect(24 + c * 160, 236 + i * 18, 140 - hash(i + c) * 30, 6); });
  T.clock = txt("clock", 256, 256, (g, w, h) => { g.fillStyle = "#f0e8d0"; g.beginPath(); g.arc(w / 2, h / 2, 120, 0, 7); g.fill(); g.strokeStyle = "#2a2418"; g.lineWidth = 8; g.stroke();
    for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; g.fillStyle = "#2a2418"; g.fillRect(w / 2 + Math.sin(a) * 100 - 4, h / 2 - Math.cos(a) * 100 - 8, 8, 16); }
    g.fillRect(w / 2 - 5, h / 2 - 92, 10, 92); g.fillRect(w / 2 - 7, h / 2 - 66, 14, 66); g.beginPath(); g.arc(w / 2, h / 2, 10, 0, 7); g.fill(); });
  T.baro = txt("baro", 1024, 256, (g, w, h) => { g.fillStyle = "#f2ece0"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(60,90,140,.35)"; g.lineWidth = 1;
    for (let x = 0; x < w; x += 32) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y < h; y += 24) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    g.strokeStyle = "#2a2a7a"; g.lineWidth = 3; g.beginPath(); for (let x = 0; x < w; x += 2) { let y = 140 + Math.sin(x * .01) * 10 + Math.sin(x * .05) * 2; const d = x - 560; if (d > 0 && d < 70) y += Math.sin(d * .35) * 52 * Math.exp(-d * .03); x ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
    g.fillStyle = "#c8302a"; g.font = TYPE(22); g.fillText("30 JUNE 1908", 520, 40); });
  const land = (g, pts, c) => { g.fillStyle = c; g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fill(); };
  T.mapeu = txt("mapeu", 1024, 672, (g, w, h) => { g.fillStyle = "#b8c8cc"; g.fillRect(0, 0, w, h);
    land(g, [[150, 80], [420, 60], [700, 50], [980, 90], [1000, 420], [860, 460], [760, 560], [600, 520], [470, 600], [380, 520], [300, 560], [230, 470], [160, 420], [180, 300], [120, 240]], "#e0d4b0");
    land(g, [[60, 190], [100, 170], [110, 250], [80, 290], [50, 250]], "#e0d4b0"); land(g, [[30, 230], [48, 220], [52, 262], [32, 268]], "#e0d4b0");
    g.strokeStyle = "rgba(90,70,40,.25)"; g.lineWidth = 2; for (let i = 0; i < 12; i++) { g.beginPath(); g.moveTo(0, i * 56); g.lineTo(w, i * 56); g.stroke(); g.beginPath(); g.moveTo(i * 90, 0); g.lineTo(i * 90, h); g.stroke(); }
    g.fillStyle = "#2a2418"; g.font = FONT(800, 26); g.fillText("BRITAIN", 30, 330); g.fillText("EUROPE", 220, 200); g.fillText("SIBERIA", 640, 220);
    g.fillStyle = "#c8302a"; g.beginPath(); g.arc(870, 250, 14, 0, 7); g.fill(); g.font = FONT(800, 24); g.fillText("TUNGUSKA", 800, 296); g.fillStyle = "#2a2418"; g.beginPath(); g.arc(80, 236, 9, 0, 7); g.fill(); });
  T.mapsib = txt("mapsib", 1024, 732, (g, w, h) => { paper(g, w, h, "#e4d8b8"); g.strokeStyle = "#5a8aa8"; g.lineWidth = 7;
    const river = (pts) => { g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); };
    river([[0, 520], [180, 500], [330, 540], [520, 470], [700, 500], [880, 430], [1024, 450]]); g.lineWidth = 4; river([[60, 0], [120, 160], [90, 330], [180, 500]]); river([[1000, 120], [860, 220], [780, 330], [700, 500]]);
    g.fillStyle = "#2a2418"; g.font = SERIF(30); g.fillText("Podkamennaya Tunguska", 360, 590); g.font = FONT(800, 22); g.fillText("CENTRAL SIBERIA", 40, 60);
    g.fillStyle = "rgba(40,90,40,.25)"; for (let i = 0; i < 700; i++) { g.fillRect(hash(i) * w, hash(i * 3) * h, 6, 6); }
    g.fillStyle = "#2a2418"; g.beginPath(); g.arc(520, 560, 10, 0, 7); g.fill(); g.font = FONT(800, 24); g.fillText("VANAVARA", 540, 548);
    g.strokeStyle = "#c8302a"; g.lineWidth = 7; g.beginPath(); g.arc(540, 250, 70, 0, 7); g.stroke(); g.fillStyle = "#c8302a"; g.font = FONT(800, 80); g.fillText("?", 518, 278);
    g.setLineDash([12, 10]); g.lineWidth = 4; g.beginPath(); g.moveTo(525, 548); g.lineTo(538, 322); g.stroke(); g.setLineDash([]); g.font = FONT(800, 22); g.fillText("65 KM", 552, 440); });
  T.butter = txt("butter", 1024, 820, (g, w, h) => { paper(g, w, h, "#e8dcc0"); const cx = 512, cy = 420;
    g.fillStyle = "rgba(140,100,60,.35)"; g.beginPath(); for (let i = 0; i <= 200; i++) { const a = i / 200 * 6.283, r = 300 - 70 * Math.cos(2 * (a - .4)) + 18 * Math.sin(a * 5); g.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r * .9); } g.closePath(); g.fill();
    g.strokeStyle = "#6a4a2a"; g.lineWidth = 4; g.stroke(); g.strokeStyle = "rgba(60,40,20,.55)"; g.lineWidth = 3;
    for (let i = 0; i < 140; i++) { const a = hash(i * 1.7) * 6.283, r = 40 + hash(i * 3.1) * 200; g.beginPath(); g.moveTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r * .9); g.lineTo(cx + Math.cos(a) * (r + 22), cy + Math.sin(a) * (r + 22) * .9); g.stroke(); }
    g.fillStyle = "#c8302a"; g.beginPath(); g.arc(cx, cy, 12, 0, 7); g.fill(); g.font = FONT(800, 26); g.fillText("CENTRE", cx + 20, cy - 16);
    g.strokeStyle = "#c8302a"; g.lineWidth = 5; g.setLineDash([16, 12]); g.beginPath(); g.moveTo(cx + Math.cos(.4) * 470, cy + Math.sin(.4) * 420); g.lineTo(cx, cy); g.stroke(); g.setLineDash([]);
    g.fillStyle = "#2a2418"; g.font = FONT(800, 28); g.fillText("AREA OF FALLEN TREES", 40, 60); g.font = SERIF(24); g.fillText("path of the object", 760, 700); });
  T.mapwall = txt("mapwall", 1024, 640, (g, w, h) => { paper(g, w, h, "#e4d8b8"); g.strokeStyle = "#5a8aa8"; g.lineWidth = 6; g.beginPath(); g.moveTo(0, 420); g.bezierCurveTo(300, 380, 500, 500, 1024, 400); g.stroke();
    g.fillStyle = "#2a2418"; g.font = FONT(800, 34); g.fillText("SIBERIA", 60, 80); g.strokeStyle = "#c8302a"; g.lineWidth = 8; g.beginPath(); g.arc(620, 260, 60, 0, 7); g.stroke();
    g.fillStyle = "#c8302a"; g.font = FONT(800, 70); g.fillText("?", 600, 285); g.fillStyle = "rgba(40,90,40,.25)"; for (let i = 0; i < 500; i++) g.fillRect(hash(i) * w, hash(i * 3) * h, 6, 6); });
  T.notes = txt("notes", 256, 330, (g, w, h) => { paper(g, w, h, "#ece4cf"); g.strokeStyle = "rgba(40,40,90,.6)"; g.lineWidth = 3; for (let i = 0; i < 12; i++) { g.beginPath(); g.moveTo(20, 40 + i * 22); for (let x = 20; x < w - 20 - hash(i) * 60; x += 12) g.lineTo(x, 40 + i * 22 + Math.sin(x * .4 + i) * 3); g.stroke(); } });
  T.rec = txt("rec", 256, 80, (g, w, h) => { g.fillStyle = "#000"; g.fillRect(0, 0, w, h); g.fillStyle = "#ff3030"; g.beginPath(); g.arc(30, 40, 14, 0, 7); g.fill(); g.fillStyle = "#fff"; g.font = TYPE(30); g.fillText("REC 09:20", 54, 51); });
  T.globe = txt("globe", 2048, 1024, (g, w, h) => { g.fillStyle = "#1a4a8a"; g.fillRect(0, 0, w, h);
    const blob = (cx, cy, rx, ry, c, n = 9, s = 1) => { g.fillStyle = c; g.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * 6.283, r = 1 + (hash(Math.round(a * 3) + s) - .5) * .5; g.lineTo(cx + Math.cos(a) * rx * r, cy + Math.sin(a) * ry * r); } g.fill(); };
    const L = "#4a7a3a", D = "#b8a070";
    blob(1100, 260, 520, 150, L, 9, 1); blob(1400, 200, 300, 110, L, 9, 2); blob(980, 330, 90, 80, L, 9, 3); blob(1250, 420, 120, 80, D, 9, 4); blob(1060, 560, 160, 220, L, 9, 5); blob(1080, 480, 120, 70, D, 9, 6);
    blob(1560, 640, 110, 70, D, 9, 7); blob(420, 260, 260, 140, L, 9, 8); blob(560, 640, 110, 220, L, 9, 9); blob(700, 160, 90, 60, "#e8f0f4", 9, 10);
    g.fillStyle = "#eef4f8"; g.fillRect(0, 0, w, 50); g.fillRect(0, h - 80, w, 80);
    g.filter = "blur(7px)"; g.fillStyle = "rgba(255,255,255,.5)"; for (let i = 0; i < 120; i++) { g.beginPath(); g.ellipse(hash(i) * w, 90 + hash(i * 3) * (h - 180), 40 + hash(i * 7) * 110, 10 + hash(i * 9) * 16, (hash(i * 5) - .5) * .4, 0, 7); g.fill(); } g.filter = "none"; });
}

// ================================================================ LOOKS
Object.assign(LOOKS, {
  dawn: { fog: [0xd8cbb8, 140, 880], sky: [0x4a78b8, 0xe8c8a0, 0xd8c8b0], hemi: [0xf4ead8, 0x4a5a3a, 1.0], sun: [0xffe0b8, 1.6, [.65, .32, .5]], g: { uSat: 1.0, uWarm: .05, uVig: .3, uGrain: .03 }, bloom: .3, bth: .82 },
  day: { fog: [0xc8d8e6, 220, 880], sky: [0x3a6ab8, 0xa8c8e8, 0xd8e4ee], hemi: [0xeef4ff, 0x4a5a3a, 1.0], sun: [0xfff0dc, 1.8, [.5, .55, .4]], g: { uSat: 1.0, uVig: .28, uGrain: .03 }, bloom: .28, bth: .85 },
  blast: { fog: [0xe0c8a8, 180, 880], sky: [0x5a6a9a, 0xf0c8a0, 0xe0c0a0], hemi: [0xfff0e0, 0x5a4a3a, 1.1], sun: [0xffe0c0, 1.6, [.5, .4, .5]], g: { uSat: 1.0, uWarm: .08, uVig: .34, uGrain: .04 }, bloom: .55, bth: .7 },
  dust: { fog: [0xb8a890, 50, 520], sky: [0x8a8a8a, 0xc8b8a0, 0xb8a890], hemi: [0xe8dcc8, 0x5a5040, 1.0], sun: [0xffe0c0, 1.1, [.4, .5, .5]], g: { uSat: .85, uWarm: .08, uVig: .38, uGrain: .05 }, bloom: .3, bth: .85 },
  dead: { fog: [0xc8ccc8, 170, 880], sky: [0x6a8aaa, 0xc0ccd4, 0xd0d4d0], hemi: [0xeef0ee, 0x5a5a4a, 1.0], sun: [0xfff4e0, 1.5, [-.4, .6, .5]], g: { uSat: .8, uVig: .32, uGrain: .045, uSepia: .14 }, bloom: .25, bth: .85 },
  golden: { fog: [0xd8b890, 170, 880], sky: [0x3a5a8a, 0xf0b070, 0xe0b890], hemi: [0xffe8cc, 0x4a4030, 1.0], sun: [0xffc890, 1.7, [-.8, .25, .3]], g: { uWarm: .1, uVig: .38, uGrain: .035, uSepia: .08 }, bloom: .35, bth: .8 },
  after: { fog: [0xc4b8a2, 160, 840], sky: [0x6a84a8, 0xd8c8b0, 0xc8b8a0], hemi: [0xf0e4d0, 0x5a5040, 1.0], sun: [0xffe8c8, 1.5, [.4, .5, .5]], g: { uSat: .92, uWarm: .06, uVig: .34, uGrain: .045 }, bloom: .3, bth: .82 },
  glow: { fog: [0x2a2a40, 60, 360], sky: [0x1a2450, 0xa88aa8, 0xf0c098], hemi: [0xb8b0d0, 0x2a2430, 1.05], sun: [0xffd8b8, .7, [0, .3, -1]], g: { uSat: .95, uVig: .45, uGrain: .04 }, bloom: .45, bth: .7, stars: .15 },
  desk: { fog: [0x0a0806, 14, 60], sky: null, hemi: [0x8a7058, 0x140e0a, .5], sun: [0xffe0b8, .9, [-.3, 1, .4]], g: { uSat: .9, uWarm: .14, uVig: .5, uGrain: .04 }, bloom: .4 },
  office: { fog: [0x1a1410, 14, 40], sky: null, hemi: [0xffe8cc, 0x4a3a2a, .75], sun: [0xfff0d8, .8, [-.9, .5, .2]], g: { uSat: .85, uWarm: .08, uVig: .45, uGrain: .045, uSepia: .14 }, bloom: .4, bth: .7 },
  space: { fog: [0x000000, 2000, 4000], sky: [0x000003, 0x01020a, 0x000000], hemi: [0x203050, 0x000000, .2], sun: [0xffffff, 2.4, [-1, .3, .5]], g: { uSat: 1.0, uVig: .4, uGrain: .03 }, bloom: .6, bth: .6, stars: 1.0 },
  summer: { fog: [0xc8d8c8, 170, 880], sky: [0x3a74c0, 0xa8cce4, 0xd8e8e8], hemi: [0xf0f8e8, 0x4a6a3a, 1.05], sun: [0xfff4e0, 1.8, [.5, .6, .4]], g: { uSat: 1.05, uVig: .28, uGrain: .03 }, bloom: .28, bth: .85 },
  tnight: { fog: [0x0c1420, 80, 520], sky: [0x02040a, 0x0c1830, 0x101a28], hemi: [0x8a9ac8, 0x101410, 1.2], sun: [0xa8b8e8, 1.0, [.3, .8, -.4]], g: { uSat: .86, uCool: .14, uVig: .5, uGrain: .05 }, bloom: .55, bth: .6, stars: .7 },
  dusk: { fog: [0xb49088, 170, 880], sky: [0x2a3a64, 0xe89a6a, 0xc8a090], hemi: [0xf0d0c0, 0x3a3a40, .95], sun: [0xffa070, 1.5, [-.85, .18, .3]], g: { uSat: .98, uWarm: .08, uVig: .38, uGrain: .03 }, bloom: .32, bth: .8 },
  winter: { fog: [0xd8dce4, 140, 720], sky: [0x5a84c0, 0xd0dcea, 0xe8ecf0], hemi: [0xeef2ff, 0x8a8a98, 1.05], sun: [0xffe8d0, 1.5, [.7, .25, .4]], g: { uSat: .95, uCool: .04, uVig: .3, uGrain: .03 }, bloom: .3, bth: .85 },
  whatif: { fog: [0x3a2a30, 90, 620], sky: [0x1a1a3a, 0xd07a4a, 0x8a5a4a], hemi: [0xffd8b8, 0x2a2228, 1.0], sun: [0xffc890, 1.6, [0, .5, -1]], g: { uSat: .95, uWarm: .1, uVig: .45, uGrain: .04 }, bloom: .55, bth: .65 },
});

// ================================================================ per-shot reset and helpers
const PEOPLE = [SEM, ...EVK, KUL, ...HELP, ...VIL, EUM, EUW, ...CHP, AST];
function RESET() {
  baseReset();
  SETS.forEach((s) => (s.visible = false)); CL_SETS.forEach((c) => (c.visible = false)); CL_GLOW.visible = true;
  FB.visible = false; TRAIL.visible = false; FLASHB.visible = false; DOME.visible = false; DUST.visible = false; PUFFS.visible = false; LOGS.visible = false; UFO.visible = false;
  CHUMS.forEach((c) => { c.userData.p.quaternion.identity(); c.userData.p.position.set(0, 0, 0); }); DEER.forEach((d) => { d.visible = true; d.userData.b.position.set(0, 0, 0); });
  [COMET, CTAIL, ASTER, AGLOW, SFLASH, SPARK, ...FRAGS].forEach((o) => (o.visible = false)); rockM.emissiveIntensity = 0;
  CHM.visible = false; CTR.visible = false; GLASS.visible = false; FIREM.opacity = 0; ROUTE.show(1); SHOVS.forEach((g) => (g.visible = false));
  SPOON.visible = true; NEWS.visible = true; NOTE.visible = false; PEOPLE.forEach((F) => F.pack && (F.pack.visible = false));
  TABLE.rotation.set(0, 0, 0); TABLE.position.set(0, 0, -2.0); SKYG.position.set(0, 0, 0); PAGES[1].rotation.x = 0; PAGES[1].visible = true;
  moonG.visible = false; SHADOW_EXT = 14; grade.uniforms.uFlash.value = 0; skyU.uGlow.value = 0; skyU.uStars.value = 0;
}
function clouds(k) { if (k === "day" || k === "summer" || k === "dawn" || k === "winter" || k === "dead" || k === "golden") CL_DAY.visible = true; if (k === "dust") CL_GREY.visible = true; }
function taiga(k, mode = "live", R = 0, o = {}) {          // the forest with a look and a state of its trees
  use(TAIGA, SKYG); look(k); clouds(k); trees(mode, R); groundMode(mode === "wave" ? (R > 150 ? "dead" : "live") : mode === "dead" ? "dead" : mode === "today" ? "today" : "live");
  LOGS.visible = mode === "today"; SHADOW_EXT = o.shadow ?? 40; GY = TH; if (LOOKS[k].stars) skyU.uStars.value = LOOKS[k].stars;
}
function van(k, o = {}) { use(VAN, SKYG); look(k); clouds(k); SKYG.position.set(VX, 0, 0); SHADOW_EXT = o.shadow ?? 16; GY = () => 0; }
function moonAt(dir, s = 12) { moonG.visible = true; RV.set(...dir).normalize(); moonG.position.copy(camera.position).addScaledVector(RV, 400); moonG.lookAt(camera.position); moonG.scale.setScalar(s); }
function deskLight(x, z, k = 1) { look("desk"); lamp.position.set(x + 2.5, 9, z + 3); lamp.target.position.set(x, 0, z); lamp.color.set(0xffd8a8); lamp.angle = .55; lamp.penumbra = .7; lamp.distance = 30; lamp.decay = 1; lamp.intensity = 34 * k; }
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
const crouch = (F, x, z, ry, t, o = {}) => standB(F, x, z, ry, t, { y: -.32, l: [.55, .55], lean: .35, hp: o.hp ?? .15, hy: o.hy ?? 0, a: o.a ?? [[.7, .1], [.6, .1]] });
const point = (t) => [[2.3, .18], [.1, .06]];
function dig(F, x, z, ry, t) { const s = Math.sin(t * 3.2 + F.seed); standB(F, x, z, ry, t, { lean: .3 + s * .12, hp: .1, a: [[.55 + s * .4, .12], [.45 + s * .4, .1]] }); SHOVS[HELP.indexOf(F)].visible = true; }
function sitS(F, x, z, ry, seat, o = {}) { applyB(F, poseB({ x, z, ry, y: seat - (LEG - .22) * F.sc, abs: true, lean: o.lean ?? -.05, hy: o.hy ?? 0, hp: o.hp ?? 0, a: o.a ?? [[.5, .06], [.5, .06]], l: [Math.PI / 2, Math.PI / 2] })); }
const CW = (u) => [VX + u[0], u[1], u[2]];               // a point at Vanavara
const SEAT = .95 + .06;
function semSit(t, o = {}) {        // Semyonov on the bench, eating (o.eat), or looking up (o.up)
  showB(SEM, true); const e = o.eat ? Math.max(0, Math.sin(t * 2.4)) : 0;
  sitS(SEM, VX, -.5, Math.PI, SEAT, { a: [[.55, .1], [lerp(.55, 1.25, e) + (o.up ? .4 : 0), .12]], hp: lerp(.12 - e * .1, -.35, o.up ?? 0), hy: o.hy ?? 0, lean: lerp(.08, -.08, o.up ?? 0) });
}
function evkCamp(t, o = {}) {       // the herders about the camp
  const [A, B, C] = EVK, cx = CAMPX, cz = CAMPZ;
  [A, B, C].forEach((F) => showB(F, true));
  if (o.up) { standB(A, cx + 1, cz + 2.5, face(cx + 1, cz + 2.5, cx - 30, cz - 18), t, { hp: -.5, a: point(t) }); standB(B, cx - 2.6, cz + .4, face(cx - 2.6, cz + .4, cx - 30, cz - 18), t, { hp: -.55 }); standB(C, cx + 3.6, cz + 5.2, face(cx + 3.6, cz + 5.2, cx - 30, cz - 18), t, { hp: -.45 }); }
  else { crouch(A, cx + 2.6, cz + .9, face(cx + 2.6, cz + .9, cx + 1.5, cz + .6), t, { hp: .2 }); walkTo(B, [[cx - 6, cz + 6], [cx - 2.2, cz + 2.0]], clamp(t * .08 % 1), t); standB(C, cx + 4.2, cz + 5.6, face(cx + 4.2, cz + 5.6, cx - 1, cz + 7), t, { hp: .1, a: [[.6, .1], [.2, .08]] }); }
  [A, B, C].forEach((F) => faceB(F, o.f ?? { e: "open", m: "smile" }));
}

// ================================================================ SHOTS
const SHOTS = {
  // ---- cold open: Vanavara at 7:14 in the morning; the sky splits; the heat; the blast; the flattened forest
  o_porch(u, d, t) {
    van("dawn"); semSit(t, { eat: true }); faceB(SEM, { e: "open", m: "smile" });
    if (u < 5.6) { const k = sm(clamp(u / 5.6)); setCam(mix3(CW([-26, 22, 58]), CW([-14, 12, 30]), k), CW([0, 1.5, -2]), F2(40, 56), t, .006); }
    else { const k = sm(clamp((u - 5.6) / (d - 5.6))); const f = at(SEM); frame(mix3([f[0] - 1.4, f[1] + .3, f[2] - 4.4], [f[0] - .9, f[1] + .2, f[2] - 3.2], k), f, F2(38, 52), t, .004, F2(.3, 0), F2(-.05, .05)); keyOn(SEM, 1.4, 0xffe8cc, 1.6, .3, .3); }
  },
  o_split(u, d, t) {
    van("dawn"); const k = ss(u, .9, 1.4); semSit(t, { up: ss(u, 1.0, 1.8) }); faceB(SEM, { e: u > 1.2 ? "wide" : "open", m: u > 1.2 ? "o" : "smile", noBlink: u > 1.2 });
    FIREM.opacity = k * .55; fireSky(k * .6); sunGlow([0, .25, -1], 0xffb060, k * 1.2); grade.uniforms.uFlash.value = pulse(u, 1.0, .25) * .35;
    const f = at(SEM); setCam([f[0] + 1.3, f[1] + .1, f[2] + 2.9], [f[0] - .4, f[1] + 2.4, f[2] - 10], F2(50, 64), t, .004 + camShake(u, 1, 1.6, .02));
    if (k > 0) skyAt(VFB, F2(.25, .1), .55, 300, 7 * k);
  },
  o_fire(u, d, t) {
    van("dawn"); FIREM.opacity = .55 + .2 * ss(u, 0, 3); fireSky(.6); sunGlow([0, .25, -1], 0xffa050, 1.4); grade.uniforms.uWarm.value = .14;
    showB(SEM, true); const up = ss(u, .6, 1.6); if (up < 1) semSit(t, { up: 1 }); else standB(SEM, VX, -.9, Math.PI, t, { hp: -.4, a: [[1.4, .2], [.3, .1]] });
    faceB(SEM, { e: "wide", b: "up", m: "O", noBlink: true });
    const k = sm(clamp(u / d)); setCam(mix3(CW([2.6, 1.2, 3.2]), CW([2.0, 1.3, 2.4]), k), CW([-1.2, 6.5, -30]), F2(54, 66), t, .005);
    skyAt(VFB, F2(.3, .15), .5, 300, 8);
  },
  o_heat(u, d, t) {
    van("dawn"); FIREM.opacity = .8; sunGlow([0, .25, -1], 0xff9040, 1.6); grade.uniforms.uWarm.value = .2 + .1 * ss(u, 2, 4.5);
    showB(SEM, true); standB(SEM, VX, -.9, Math.PI, t, { hp: -.1, lean: -.08, a: [[lerp(.3, 1.6, ss(u, 2.8, 3.8)), .35], [lerp(.3, 1.6, ss(u, 2.9, 3.9)), .35]] });
    faceB(SEM, { e: u > 3.5 ? "closed" : "wide", b: "worry", m: "O", noBlink: true });
    const f = at(SEM); frame([f[0] - .5 + Math.sin(t * 30) * .004 * ss(u, 2, 4), f[1] + .05, f[2] - 2.4], f, F2(36, 50), t, .003, F2(.28, 0), F2(-.05, .04));
    pl(PL[0], f[0], f[1] + 1.5, f[2] - 6, 4 + 3 * ss(u, 2, 4.5), 0xff8a3a, 12); pl(PL[1], f[0] - 1, f[1], f[2] - 1.8, .8, 0xffd8b0, 4);
    puffsBegin(0xd8d0c8, .35 * ss(u, 3.4, 4.4)); for (const s of [-1, 1]) smoke(f[0] + s * .45, f[1] - .7, f[2] + .1, t, 4, { h: 1.4, s: .08, g: .25, dx: 0, dz: .2, rate: .8 }); puffsEnd();
  },
  o_throw(u, d, t) {
    van("dawn"); FIREM.opacity = .7 * (1 - ss(u, 1, 2.5)); sunGlow([0, .25, -1], 0xff9040, 1.4); const k = ss(u, .95, 2.0);
    showB(SEM, true); const z = lerp(-.9, 4.6, k), y = Math.sin(k * Math.PI) * 1.3;
    if (k <= 0) standB(SEM, VX, -.9, Math.PI, t, { hp: -.1, a: [[1.5, .35], [1.5, .35]] });
    else { applyB(SEM, poseB({ x: VX, z, ry: Math.PI, y: y + .2 * ss(k, .85, 1), lean: 0, hy: 0, hp: 0, a: [[2.6, .6], [2.6, .6]], l: [.6 * (1 - k), -.4 * (1 - k)] })); SEM.tilt.rotation.x = -lerp(0, 1.45, ss(k, 0, .8)); }
    faceB(SEM, { e: k >= 1 ? "closed" : "wide", b: "worry", m: "O", noBlink: true }); SPOON.visible = false;
    TABLE.position.z = -2.0 + 3.0 * ss(u, 1.0, 1.6); TABLE.rotation.x = -1.4 * ss(u, 1.0, 1.6);
    puffsBegin(0xc8b8a0, .5 * ss(u, .95, 1.3) * (1 - ss(u, 2.3, 3.0))); for (let i = 0; i < 26; i++) { const f = ss(u, .95, 2.6); puff(VX - 16 + i * 1.3, .6 + hash(i) * 1.6 + f * 1.5, -12 + f * 14 + hash(i * 3) * 4, 1.0 + hash(i * 5) * 1.0); } puffsEnd();
    setCam(CW([-8, 2.4, F2(1.0, 1.6)]), CW([0, .9, F2(2.6, 3.9)]), F2(46, 64), t, .006 + camShake(u, .95, 2.0, .09));
  },
  o_flat(u, d, t) {
    taiga("after", "dead", 0, { shadow: 120 }); const k = sm(clamp(u / d));
    puffsBegin(0xa89a88, .22); for (let i = 0; i < 30; i++) { const a = hash(i) * 6.28, r = 40 + hash(i * 3) * 200; puff(Math.cos(a) * r, TH(Math.cos(a) * r, Math.sin(a) * r) + 4 + hash(i * 5) * 6, Math.sin(a) * r, 5 + hash(i * 7) * 6); } puffsEnd();
    setCam(mix3([-60, 60, 110], [-140, 150, 170], k), [10, 0, -10], F2(50, 66), t, .004);
  },
  o_nocrater(u, d, t) {
    taiga("dust", "wave", 400, { shadow: 20 }); const k = sm(clamp(u / d));
    puffsBegin(0x8a7a68, .35); for (let i = 0; i < 16; i++) { const a = hash(i) * 6.28, r = 3 + hash(i * 3) * 18; puff(Math.cos(a) * r, TH(Math.cos(a) * r, Math.sin(a) * r) + .6, Math.sin(a) * r, 1.4 + hash(i * 7) * 1.5); } puffsEnd();
    setCam(mix3(th3(-18, 2.4, 12), th3(-12, 2.2, 6), k), th3(4, 3.5, -4), F2(50, 64), t, .004);
  },
  title(u, d, t) {
    taiga("golden", "dead"); const k = sm(clamp(u / d));
    setCam(mix3([-180, 110, 150], [-150, 130, 110], k), [10, 0, -10], F2(46, 62), t, .004); sunGlow([-.8, .2, .3], 0xffb070, 1.0);
  },

  // ---- 01: the morning
  taiga(u, d, t) {
    taiga("dawn", "live"); const k = sm(clamp(u / d)); sunGlow([.65, .25, .5], 0xffd0a0, .9);
    setCam(mix3([-260, 70, 230], [-120, 52, 196], k), mix3([-60, 0, 150], [60, 0, 160], k), F2(44, 60), t, .004);
  },
  camp(u, d, t) {
    taiga("dawn", "live", 0, { shadow: 20 }); evkCamp(t); DEER.forEach((D, i) => graze(D, t, i));
    CFL.forEach((c, i) => c.scale.set(1, .8 + .3 * Math.sin(t * 9 + i), 1)); puffsBegin(0xb0aaa4, .45); smoke(CAMPX + 1.5, TH(CAMPX, CAMPZ) + .8, CAMPZ + .6, t, 9, { h: 9, dx: 3 }); puffsEnd();
    const k = sm(clamp(u / d)); setCam(mix3(th3(CAMPX - 13, 3.4, CAMPZ + 13), th3(CAMPX - 10, 2.8, CAMPZ + 11), k), th3(CAMPX, 1.4, CAMPZ + 2.5), F2(44, 58), t, .004);
  },
  streak(u, d, t) {
    taiga("dawn", "live", 0, { shadow: 20 }); const up = ss(u, 2.6, 3.6); evkCamp(t, { up: up > .5, f: up > .5 ? { e: "wide", m: "O", noBlink: true } : undefined });
    DEER.forEach((D, i) => graze(D, t, i, { up })); fireball(lerp(.875, .985, ss(u, 2.7, 6.4)), { s: 3.2, tl: 220 });
    sunGlow([-.8, .45, -.5], 0xffc080, 1.4 * ss(u, 2.8, 4)); grade.uniforms.uFlash.value = .08 * ss(u, 3, 4.5);
    setCam(th3(CAMPX + 8, 1.9, CAMPZ + 6), th3(CAMPX - 30, 17, CAMPZ - 18), F2(66, 76), t, .004);
  },
  airburst(u, d, t) {
    taiga(u > 4.8 ? "blast" : "dawn", "live"); fireball(clamp(u / 4.8), { s: 5, L: 560, tl: 220 }); burst(clamp((u - 4.8) / 1.6));
    grade.uniforms.uFlash.value = .9 * Math.exp(-Math.max(0, u - 4.8) * 3) * (u > 4.8 ? 1 : 0); sunGlow([0, .15, -1], 0xffe0b0, u > 4.8 ? 2.5 : .3);
    setCam([-150, 40, 420], [0, 60, 0], F2(50, 66), t, .004 + camShake(u, 4.85, 5.8, .25));
  },
  dome(u, d, t) {
    const R = 8 + 260 * ss(u, 0, d * .95); taiga("blast", "wave", R); burst(clamp(.4 + u / 3)); shock(R, 1 - ss(u, d - 1.5, d));
    grade.uniforms.uFlash.value = .2 * Math.exp(-u * 1.5); sunGlow([0, .12, -1], 0xffd0a0, 1.6 - u * .15); scene.fog.near = 260; scene.fog.far = 1100;
    const k = sm(clamp(u / d)); setCam(mix3([-240, 95, 300], [-290, 125, 350], k), [0, 20, 0], F2(54, 68), t, .006 + camShake(u, 0, d, .02));
  },
  fall_wave(u, d, t) {
    const R = lerp(120, 232, ss(u, 0, d * .92)); taiga("blast", "wave", R, { shadow: 60 }); shock(R, 1);
    const c = [Math.cos(TH0 + 1.6) * 240, 0, Math.sin(TH0 + 1.6) * 240]; c[1] = TH(c[0], c[2]) + 16;
    setCam(c, [c[0] * .2, 8, c[2] * .2], F2(54, 70), t, .008 + camShake(u, 3.4, d, .12));
  },
  camp_blast(u, d, t) {
    const R = lerp(70, 160, ss(u, 0, d * .8)), rc = Math.hypot(CAMPX, CAMPZ), w = ss(R, rc - 6, rc + 6); taiga("dust", "wave", R, { shadow: 22 }); shock(R, .8);
    const ux = CAMPX / rc, uz = CAMPZ / rc; AX.set(uz, 0, -ux);
    CHUMS.forEach((c, i) => { c.userData.p.quaternion.setFromAxisAngle(AX, 1.45 * ss(w, i * .1, .6 + i * .1)); c.userData.p.position.set(ux * 2.5 * w, 0, uz * 2.5 * w); });
    const [A, B, C] = EVK; [A, B, C].forEach((F) => showB(F, true));
    const hk = ss(w, 0, .3); [[A, -3.5, 7.5], [B, -5.6, 4.6], [C, -1.6, 9.4]].forEach(([F, x, z]) => { const ry = face(CAMPX + x, CAMPZ + z, CAMPX - 7.5, CAMPZ + 12.5);
      if (hk > 0) crouch(F, CAMPX + x, CAMPZ + z, ry, t, { hp: .45 * hk, a: [[lerp(.3, 2.6, hk), .4], [lerp(.3, 2.6, hk), .4]] }); else standB(F, CAMPX + x, CAMPZ + z, ry, t, { hp: -.2 }); });
    [A, B, C].forEach((F) => faceB(F, hk > .5 ? { e: "closed", b: "worry", m: "wavy" } : { e: "wide", b: "worry", m: "O" }));
    DEER.forEach((D, i) => { graze(D, t, i, { run: w > .1, up: 1 }); D.position.x = [-8, -6.5, 8, 9.5, -2, 6][i] + ux * 14 * w; D.position.z = [4, 8, 3, 7, 10, 10.5][i] + uz * 14 * w; D.rotation.y = -Math.atan2(uz, ux); });
    puffsBegin(0xa89a84, .32 * w); for (let i = 0; i < 40; i++) { const a = hash(i) * 6.28, r = hash(i * 3) * 16; puff(CAMPX + Math.cos(a) * r, TH(CAMPX, CAMPZ) + .5 + hash(i * 5) * 2.5, CAMPZ + Math.sin(a) * r, .8 + hash(i * 7) * 1.4); } puffsEnd();
    setCam(th3(CAMPX - 7.5, 2.4, CAMPZ + 12.5), th3(CAMPX + 1, 1.3, CAMPZ + 2), F2(50, 64), t, .006 + camShake(u, 1.8, d, .1));
  },
  camp_after(u, d, t) {
    taiga("dust", "wave", 400, { shadow: 22 }); const ux = CAMPX / Math.hypot(CAMPX, CAMPZ), uz = CAMPZ / Math.hypot(CAMPX, CAMPZ); AX.set(uz, 0, -ux);
    CHUMS.forEach((c) => { c.userData.p.quaternion.setFromAxisAngle(AX, 1.45); c.userData.p.position.set(ux * 2.5, 0, uz * 2.5); }); DEER.forEach((D) => (D.visible = false));
    const [A, B, C] = EVK; [[A, -6.5, -6], [B, -8.6, -3.6], [C, -4.4, -8.2]].forEach(([F, x, z]) => { showB(F, true); standB(F, CAMPX + x, CAMPZ + z, face(CAMPX + x, CAMPZ + z, CAMPX - 20, CAMPZ - 14), t, { hp: .25, a: [[.15, .1], [.15, .1]] }); faceB(F, { e: "open", b: "worry", m: "flat" }); });
    puffsBegin(0x9a8a78, .3); for (let i = 0; i < 16; i++) { const a = hash(i) * 6.28, r = 14 + hash(i * 3) * 30; puff(CAMPX + Math.cos(a) * r, TH(CAMPX, CAMPZ) + 4 + hash(i * 5) * 4, CAMPZ + Math.sin(a) * r, 3 + hash(i * 7) * 3); } puffsEnd();
    const k = sm(clamp(u / d)); setCam(mix3(th3(CAMPX - 15, 2.5, CAMPZ - 12.5), th3(CAMPX - 13.5, 2.3, CAMPZ - 11), k), th3(CAMPX - 4, 1.4, CAMPZ - 3), F2(44, 58), t, .004);
    keyOn(A, 1.2, 0xffe8d0, 2.2, .4);
  },
  boom_far(u, d, t) {
    van("day"); const [A, B, C] = VIL; [A, B, C].forEach((F) => showB(F, true)); const k = ss(u, .5, 1.2);
    standB(A, VX - 3, 14, Math.PI + .15, t, { hp: -.2, a: [[lerp(.1, 2.8, k), .5], [lerp(.1, 2.8, k), .5]] }); standB(B, VX - .8, 15.2, Math.PI - .2, t, { hp: -.15, a: [[lerp(.1, 2.8, k), .5], [lerp(.1, 2.8, k), .5]] }); standB(C, VX + 1.4, 14.4, Math.PI - .4, t, { hp: -.3, a: [[.3, .2], [.3, .2]] });
    [A, B, C].forEach((F) => faceB(F, { e: k > .5 ? "closed" : "wide", b: "worry", m: "O" }));
    setCam(CW([1.2, 1.9, 7.6]), CW([-1.2, 1.8, 14.6]), F2(46, 60), t, .004 + camShake(u, .5, 2.0, .06)); keyOn(B, 1.0, 0xfff0dc, 2.2, .3);
  },

  // ---- 02: the glowing nights
  europe(u, d, t) {
    use(EU, SKYG); look("glow"); SKYG.position.set(EX, 0, 0); sunGlow([0, .12, -1], 0xffc890, 1.3); skyU.uStars.value = .15; GY = () => 0; SHADOW_EXT = 16;
    showB(EUM, true); showB(EUW, true); standB(EUM, EX + 2, 1.5, Math.PI - .2 + (u > 9.4 ? Math.PI : 0), t, { hp: u > 9.4 ? .1 : -.45, a: u > 9.4 ? [[1.05, .3], [1.05, .3]] : [[.1, .06], [.1, .06]] }); faceB(EUM, u > 9.4 ? { e: "open", b: "up", m: "smile" } : { e: "wide", m: "o" });
    NEWS.visible = u > 9.4; standB(EUW, EX - 1.2, 2.6, Math.PI + .5, t, { hp: -.5, a: [[.1, .06], [2.4, .2]] }); faceB(EUW, { e: "wide", m: "O" });
    if (u < 5.6) { const k = sm(clamp(u / 5.6)); setCam(mix3([EX - 16, 3, 18], [EX - 10, 2.6, 13], k), [EX + 4, 6, -6], F2(48, 62), t, .004); }
    else if (u < 9.4) { const k = sm(clamp((u - 5.6) / 3.8)); setCam(mix3([EX - 1.5 + F2(0, .2), 1.2 + F2(0, .3), F2(-4.6, -7.4)], [EX - 1.0 + F2(0, .1), 1.3 + F2(0, .2), F2(-3.6, -6.4)], k), [EX + F2(.6, .4), F2(3.2, 2.4), F2(3, 2)], F2(50, 62), t, .004); keyOn(EUW, 1.2, 0xffd8c0, 1.8, .4); keyOn(EUM, 1.2, 0xffd8c0, 1.8, .4, 0, PL[1]); }
    else { const k = sm(clamp((u - 9.4) / (d - 9.4))), f = at(EUM); frame(mix3([f[0] - .5, f[1] - .3, f[2] + F2(2.9, 4.4)], [f[0] - .4, f[1] - .35, f[2] + F2(2.3, 3.9)], k), [f[0], f[1] - .65, f[2]], F2(44, 58), t, .003, F2(-.3, 0), F2(0, -.2)); keyOn(EUM, 1.6, 0xffe8d0, 1.6, .2); }
    pl(PL[0], EX + 1, 8, -30, 2.5, 0xffc8a0, 60);
  },
  barograph(u, d, t) {
    use(DESK); deskLight(-4.4, -3000 - .8, 1.1); const k = sm(clamp(u / d)), dr = BARO.userData.drum; dr.rotation.y = lerp(-1.6, .4, ss(u, .5, 5.5));
    BARO.userData.arm.rotation.y = Math.sin(t * 30) * .01 * ss(u, 3, 5);
    setCam(mix3([-3.2, 3.0, -3000 + 3.6], [-3.6, 2.4, -3000 + 2.6], k), [-4.8, 1.2, -3000 - .9], F2(38, 52), t, .004);
  },
  map_trace(u, d, t) {
    use(DESK); deskLight(1.6, -3000 - .8, 1.1); ROUTE.show(ss(u, .6, 4.2)); const k = sm(clamp(u / d));
    setCam(mix3([1.6, 7.6, -3000 + 3.6], [1.6, 6.6, -3000 + 2.6], k), [1.6, 0, -3000 - .8], F2(42, 62), t, .003);
  },
  map_remote(u, d, t) {
    use(DESK); deskLight(3.6, -3000 + 3.4, 1.1); const k = sm(clamp(u / d));
    setCam(mix3([3.6, 7.4, -3000 + 6.6], [3.75, 4.0, -3000 + 4.6], k), mix3([3.6, 0, -3000 + 3.4], [3.75, 0, -3000 + 2.9], k), F2(42, 58), t, .003);
  },
  calendar(u, d, t) {
    use(DESK); deskLight(-7.6, -3000 - 2.6, .6); const n = 13 * ss(u, .2, d - .5), y0 = Math.floor(n), f = n - y0;
    setMap(PAGES[0].userData.m, signTex(String(1908 + Math.min(13, y0 + 1)), { bg: "#ece4cf", fg: "#2a2418", size: 170, w: 512, h: 600 }));
    setMap(PAGES[1].userData.m, signTex(String(1908 + Math.min(13, y0)), { bg: "#ece4cf", fg: "#2a2418", size: 170, w: 512, h: 600 }));
    PAGES[1].rotation.x = y0 >= 13 ? 0 : -f * 2.6; PAGES[1].visible = y0 < 13;
    setCam([-7.6, 5.2, -3000 + 1.6], [-7.6, 0, -3000 - 2.2], F2(40, 56), t, .003);
  },

  // ---- 03: the expedition
  kulik(u, d, t) {
    use(OFF, IRON); look("office"); GY = () => 0; SHADOW_EXT = 10; showB(KUL, true); pl(PL[0], KX + 3.3, 2.0, KZ - 2.6, 2.4, 0xffd8a8, 7);
    if (u < 6.5) { standB(KUL, KX + 1.6, KZ - 3.2, -.35, t, { hp: -.05, hy: -.4, a: [[.1, .06], [2.3, .35]] }); faceB(KUL, { e: "open", m: "talk", talk: u > 1 && u < 5 });
      const k = sm(clamp(u / 6.5)); frame(mix3([KX + 4.6, 2.1, KZ + 2.4], [KX + 3.8, 2.0, KZ + 1.4], k), [KX - .2, 1.9, KZ - 4.2], F2(46, 60), t, .004, F2(.1, 0), 0); keyOn(KUL, 1.2, 0xfff0dc, 1.8, .3); }
    else { standB(KUL, KX + 2.6, KZ - 1.4, Math.PI, t, { hp: .45, a: [[.8, .1], [.8, .1]] }); faceB(KUL, { e: "open", b: "up", m: "smile" });
      const f = at(KUL), k = sm(clamp((u - 6.5) / (d - 6.5))); frame(mix3([f[0] - .8, f[1] + .2, f[2] - 2.6], [f[0] - .6, f[1] + .1, f[2] - 2.0], k), [f[0], f[1] - .5, f[2] - .5], F2(42, 56), t, .004, F2(-.25, 0), 0); keyOn(KUL, 1.4, 0xffe8cc, 1.6, .2); }
  },
  trek(u, d, t) {
    taiga("dead", "dead", 0, { shadow: 22 }); const P = [[-60, 120], [-46, 108]], k = clamp(u / d);
    [KUL, ...HELP].forEach((F, i) => { showB(F, true); F.pack.visible = true; const q = walkTo(F, P.map(([x, z]) => [x + i * 1.6 - (i ? 2.2 : 0), z + i * 2.4]), clamp(k * .9 + .05 - i * .08), t + i * .4); faceB(F, { e: "open", b: "worry", m: "flat" }); });
    const f = at(KUL); frame([f[0] + 6.5, f[1] + 1.2, f[2] - 2.5], f, F2(46, 60), t, .004, F2(-.15, 0), 0);
  },
  ridge(u, d, t) {
    taiga("dead", "dead", 0, { shadow: 30 }); [[KUL, 0, 0], [HELP[0], -1.6, .9], [HELP[1], 1.5, 1.0]].forEach(([F, x, z]) => { showB(F, true); F.pack.visible = true; standB(F, RGX + x, RGZ + z, Math.PI + x * .05, t, { hp: .05 }); });
    const k = sm(clamp(u / d)); setCam(mix3(th3(RGX + 2, 3.6, RGZ + 6.5), th3(RGX + 2.6, 6.0, RGZ + 9), k), th3(RGX - 4, 0, RGZ - 120), F2(52, 66), t, .004);
  },
  radial(u, d, t) {
    taiga("dead", "dead", 0, { shadow: 200 }); const k = sm(clamp(u / d)), a = lerp(.5, .85, k);
    setCam([Math.cos(a) * 150, 175, Math.sin(a) * 150], [-10, 0, -10], F2(54, 70), t, .003);
  },
  follow(u, d, t) {
    taiga("dead", "dead", 0, { shadow: 22 }); showB(KUL, true); KUL.pack.visible = true; const q = walkTo(KUL, [[44, 30], [18, 12]], clamp(u / d * .9), t); faceB(KUL, { e: "open", m: "flat" });
    const f = at(KUL); setCam([f[0] + 6.5, f[1] + 1.8, f[2] + 4.2], [f[0] - 6, f[1] - .4, f[2] - 4], F2(50, 64), t, .004);
  },
  center(u, d, t) {
    taiga("dead", "dead", 0, { shadow: 24 }); showB(KUL, true); KUL.pack.visible = true; const ry = lerp(-.8, .9, ss(u, .5, 5));
    standB(KUL, 4, 3, ry + Math.PI, t, { hp: lerp(0, -.5, ss(u, 3.5, 4.5)) }); faceB(KUL, { e: "wide", b: "up", m: "O" });
    const k = sm(clamp(u / d)), a = lerp(.6, 1.4, k); setCam([4 + Math.cos(a) * 11, TH(4, 3) + 3.2, 3 + Math.sin(a) * 11], th3(3, 2.6, 1), F2(50, 64), t, .004);
  },
  center_up(u, d, t) {
    taiga("dead", "dead", 0, { shadow: 24 }); CL_DAY.visible = false; showB(KUL, true); KUL.pack.visible = true; standB(KUL, 4, 3, face(4, 3, 6.2, 4.6), t, { hp: -.5 }); faceB(KUL, { e: "wide", b: "up", m: "o" });
    const k = sm(clamp(u / d)); setCam(mix3(th3(6.0, .5, 4.5), th3(6.4, .45, 4.8), k), th3(2.4, 4.6, 1.6), F2(62, 74), t, .004); keyOn(KUL, 1.4, 0xfff0dc, 1.6, .2);
  },
  dig(u, d, t) {
    taiga("dead", "dead", 0, { shadow: 20 }); const [A, B] = HELP; showB(A, true); showB(B, true); dig(A, SWX - 2.6, SWZ + 6.4, face(SWX - 2.6, SWZ + 6.4, SWX - 1, SWZ + 6), t); dig(B, SWX + .6, SWZ + 7.6, face(SWX + .6, SWZ + 7.6, SWX - 1, SWZ + 6), t + .6);
    [A, B].forEach((F) => faceB(F, { e: "open", m: "flat" })); showB(KUL, true); NOTE.visible = true; standB(KUL, SWX + 2.2, SWZ + 3.6, face(SWX + 2.2, SWZ + 3.6, SWX - 1, SWZ + 6), t, { hp: .4, a: [[.2, .1], [1.0, .1]] }); faceB(KUL, { e: "open", b: "worry", m: "flat" });
    const k = sm(clamp(u / d)); setCam(mix3(th3(SWX + 8, 3.4, SWZ + 14), th3(SWX + 6, 2.8, SWZ + 11.5), k), th3(SWX, 1.0, SWZ + 5.4), F2(46, 60), t, .004);
  },
  butterfly(u, d, t) {
    use(DESK); deskLight(-4.0, -3000 + 3.6, 1.1); const k = sm(clamp(u / d));
    setCam(mix3([-4.0, 7.0, -3000 + 6.2], [-4.0, 5.4, -3000 + 5.0], k), [-4.0, 0, -3000 + 3.6], F2(42, 60), t, .003);
  },

  // ---- 04: the theories
  theories(u, d, t) {
    use(SPACE); look("space"); GY = () => 0; skyU.uStars.value = 1; SHADOW_EXT = 80; EARTH.rotation.y = -2.2 + u * .03;
    const k = sm(clamp(u / d)); frame(mix3([SX + 150, 50, 250], [SX + 135, 46, 225], k), [SX, 0, 0], F2(40, 54), t, .003, F2(-.42, 0), 0);
  },
  comet(u, d, t) {
    use(SPACE); look("space"); skyU.uStars.value = 1; SHADOW_EXT = 80; EARTH.rotation.y = -2.0;
    const k = clamp(u / 5.2), c = [lerp(150, 22, k), lerp(115, 60, k), lerp(-40, 14, k)], vap = ss(u, 4.6, 5.6);
    COMET.visible = vap < 1; COMET.position.set(...c); COMET.userData.n.scale.setScalar(2.6 * (1 - vap)); COMET.userData.c.scale.setScalar(2.6 * (1 + vap * 2)); COMET.userData.c.material.opacity = .4 * (1 - vap);
    CTAIL.visible = true; for (let i = 0; i < CTAILN; i++) { const f = i / CTAILN, s = (7 - f * 4.5) * (.7 + hash(i) * .5) * (1 - vap * .7);
      M4.compose(PP.set(c[0] + 6 + f * 110 + (hash(i * 3) - .5) * f * 16, c[1] + f * 22 + (hash(i * 5) - .5) * f * 12, c[2] - f * 40), Q.identity(), SC.set(s, s, s)); CTAIL.setMatrixAt(i, M4); } CTAIL.instanceMatrix.needsUpdate = true; CTAIL.material.opacity = .22 * (1 - vap);
    SFLASH.visible = vap > 0 && vap < 1; SFLASH.position.set(...c); SFLASH.scale.setScalar(4 + vap * 22); SFLASH.material.opacity = 1 - vap; grade.uniforms.uFlash.value = .3 * pulse(u, 5.0, .3);
    setCam([SX + 70, 95, 150], [SX + 60, 70, 0], F2(50, 64), t, .003);
  },
  asteroid(u, d, t) {
    use(SPACE); look("space"); skyU.uStars.value = 1; SHADOW_EXT = 40; EARTH.rotation.y = -2.0;
    const k = clamp(u / 6.4), b = ss(u, 6.3, 7.4), c = [lerp(30, 4, k), lerp(90, 62.5, k), lerp(-20, 6, k)];
    ASTER.visible = b < .15; ASTER.position.set(...c); ASTER.scale.setScalar(2.2); ASTER.rotation.set(t * .5, t * .3, 0); rockM.emissiveIntensity = 1.4 * ss(u, 3.0, 6.0);
    AGLOW.visible = u > 3; AGLOW.position.set(c[0] - .6, c[1] - .9, c[2] + .2); AGLOW.scale.setScalar(2.8 + 1.2 * ss(u, 3, 6)); AGLOW.material.opacity = .5 * ss(u, 3, 5) * (1 - b);
    sparks(c, ss(u, 3.2, 5) * (1 - b), 1.2, [.7, .95, -.9].map((v) => v / 1.5));
    FRAGS.forEach((m, i) => { m.visible = b > 0; const a = hash(i) * 6.28, e = (hash(i * 3) - .5) * 2; m.position.set(c[0] + Math.cos(a) * b * 9, c[1] + e * b * 5 - b * 2, c[2] + Math.sin(a) * b * 9); m.rotation.set(t * 3 + i, t * 2, 0); });
    SFLASH.visible = b > 0 && b < 1; SFLASH.position.set(...c); SFLASH.scale.setScalar(2 + b * 12); SFLASH.material.opacity = 1 - b; grade.uniforms.uFlash.value = .4 * pulse(u, 6.4, .25);
    const f = sm(clamp(u / d)); setCam(mix3([SX + 50, 82, 40], [SX + 38, 76, 34], f), [SX + c[0], c[1] - 2, c[2]], F2(42, 56), t, .003);
  },
  cheko(u, d, t) {
    taiga("summer", "today"); const k = sm(clamp(u / d)), a = lerp(.4, 1.3, k);
    setCam([CHX + Math.cos(a) * 46, TH(CHX, CHZ) + 26, CHZ + Math.sin(a) * 46], th3(CHX, 1, CHZ), F2(44, 58), t, .004);
  },
  ufo(u, d, t) {
    taiga("dawn", "live"); UFO.visible = u < 4.5; const k = clamp(u / 4.4), wob = ss(u, 2.4, 4.4); UFO.scale.setScalar(2.4);
    UFO.position.set(lerp(60, 0, k), 40 - k * 8 + Math.sin(t * 9) * .5 * wob, lerp(70, 30, k)); UFO.rotation.set(Math.sin(t * 7) * .25 * wob, t * 3, Math.cos(t * 6) * .2 * wob);
    UFO.userData.lights.forEach((m, i) => (m.material.emissiveIntensity = 1 + 2 * (Math.floor(t * 8 + i) % 2)));
    puffsBegin(0x6a6a6a, .6); if (u > 2.4) smoke(UFO.position.x, UFO.position.y, UFO.position.z, t, 8, { h: 3, dx: 8, s: 1, g: 2.4, rate: 1.2 });
    if (u > 4.4) { const p = ss(u, 4.4, 5.6); for (let i = 0; i < 18; i++) { const a = hash(i) * 6.28, e = (hash(i * 3) - .5) * 2; puff(Math.cos(a) * p * 10, 32 + e * p * 7, 30 + Math.sin(a) * p * 10, 2 + p * 3); } } puffsEnd();
    FLASHB.visible = u > 4.4 && u < 5.4; FLASHB.position.set(0, 32, 30); FLASHB.scale.setScalar(3 + 16 * ss(u, 4.4, 5.4)); FLASHB.material.opacity = 1 - ss(u, 4.4, 5.4);
    setCam([-8, 26, 100], [lerp(40, 2, sm(k)), 34, lerp(60, 30, sm(k))], F2(44, 58), t, .004);
  },
  skim(u, d, t) {
    use(SPACE); look("space"); skyU.uStars.value = 1; SHADOW_EXT = 40; EARTH.rotation.y = -2.0;
    const k = clamp(u / 8.6), a = lerp(-.9, .9, k), r = ER * 1.06 + 24 * a * a, c = [Math.sin(a) * r, Math.cos(a) * r, 14], hot = Math.exp(-((a / .35) ** 2));
    ASTER.visible = true; ASTER.position.set(...c); ASTER.scale.setScalar(2.0); ASTER.rotation.set(t * .6, t * .4, 0); rockM.emissiveIntensity = 1.6 * hot;
    AGLOW.visible = true; AGLOW.position.set(...c); AGLOW.scale.setScalar(2.8 + hot * 2.6); AGLOW.material.opacity = .55 * hot; sparks(c, hot, 1.1, [-Math.cos(a), Math.sin(a), 0]);
    setCam([SX, 76, 92], [SX, 58, 0], F2(48, 64), t, .003);
  },
  chel(u, d, t) {
    use(CITY, SKYG, DASH); look("winter"); clouds("winter"); SKYG.position.set(CX, 0, 0); GY = () => 0; SHADOW_EXT = 30;
    const cx = -70 + u * 9, k = clamp((u - .6) / 3.0); CARS[0].position.set(cx + 16, 0, -2.2); CARS[0].rotation.y = Math.PI / 2; CARS[1].position.set(cx + 70 - u * 18, 0, 2.2); CARS[1].rotation.y = -Math.PI / 2; CARS[2].position.set(cx + 40, 0, -2.2); CARS[2].rotation.y = Math.PI / 2; CARS[3].position.set(cx + 120 - u * 16, 0, 2.2); CARS[3].rotation.y = -Math.PI / 2;
    const P0 = [cx + 330, 260, -230], P1 = [cx + 210, 120, -40], c = mix3(P0, P1, k); CHM.visible = k > 0 && k < 1; CHM.position.set(...c); CHM.scale.setScalar(3 + 9 * ss(u, 2.4, 3.2) * (1 - ss(u, 3.2, 3.8)));
    CTR.visible = k > 0; for (let i = 0; i < CTRN; i++) { const f = i / CTRN, kk = Math.max(0, k - f * .7), s = k - f * .7 > 0 ? 3 + f * 6 + ss(u - f, 3, 7) * 4 : 0, q = mix3(P0, P1, kk);
      M4.compose(PP.set(q[0] + (u - 3) * .4 * f, q[1] + (hash(i) - .5) * 3, q[2]), Q.identity(), SC.set(s, s, s)); CTR.setMatrixAt(i, M4); } CTR.instanceMatrix.needsUpdate = true;
    grade.uniforms.uFlash.value = .75 * pulse(u, 3.0, .45); sunGlow([.6, .45, -.5], 0xffffff, 3 * pulse(u, 3.0, .5));
    setCam([CX + cx, 1.55, -2.2], [CX + cx + 60, 10, -14], F2(62, 76), t, .002 + camShake(u, 3.0, 4.2, .03));
    DASH.position.copy(camera.position); DASH.quaternion.copy(camera.quaternion);
  },
  chel_glass(u, d, t) {
    use(CITY, SKYG); look("winter"); clouds("winter"); SKYG.position.set(CX, 0, 0); GY = () => 0; SHADOW_EXT = 24; const [px, pz, pw, ph] = GLASSP[1], g = clamp((u - 1.6) / 2.4);
    GLASS.visible = g > 0; for (let i = 0; i < GLN; i++) { const wx = px - 6 + ((i % 16) / 15) * 14, wy = 3 + Math.floor(i / 16) * 1.3, v = 2 + hash(i) * 4, s = .3 + hash(i * 3) * .3;
      const tt2 = g * 1.6; M4.compose(PP.set(wx + (hash(i * 5) - .5) * tt2 * 3, Math.max(.05, wy - 4.9 * tt2 * tt2 + hash(i * 7) * tt2 * 2), pz + .2 + v * tt2), Q.setFromAxisAngle(UPV, i + t * 4), SC.set(s, s * .1 + .02, s)); GLASS.setMatrixAt(i, M4); } GLASS.instanceMatrix.needsUpdate = true;
    CHP.forEach((F, i) => { showB(F, true); const x = CX + px - 3.5 + i * 3.4, z = pz + 4.5 + i * .6, k = ss(u, 1.7, 2.3); if (k > 0) crouch(F, x, z, .2 - i * .2, t, { hp: .6, a: [[lerp(.3, 2.7, k), .45], [lerp(.3, 2.7, k), .45]] }); else standB(F, x, z, Math.PI + (i - 1) * .3, t, { hp: -.3 }); faceB(F, { e: k > .5 ? "closed" : "wide", b: "worry", m: k > .5 ? "wavy" : "O" }); });
    const k = sm(clamp(u / d)); setCam(mix3([CX + px + 6, 2.0, pz + 13], [CX + px + 5, 1.9, pz + 11.5], k), [CX + px - 1, 3.0, pz + 3], F2(50, 64), t, .004 + camShake(u, 1.6, 3.0, .08));
    keyOn(CHP[1], 1.0, 0xfff4e8, 2.2, .4); grade.uniforms.uFlash.value = .15 * pulse(u, 1.6, .3);
  },

  // ---- 05: today
  today(u, d, t) {
    taiga("summer", "today", 0, { shadow: 40 }); const k = sm(clamp(u / d));
    setCam(mix3(th3(44, 10, 62), th3(38, 8.5, 54), k), th3(18, 0, 30), F2(50, 64), t, .004);
  },
  watch(u, d, t) {
    taiga("tnight", "today", 0, { shadow: 14 }); showB(AST, true); standB(AST, TELX - 1.0, TELZ + .8, .7 + Math.PI / 2, t, { hp: -.45, lean: .15, a: [[1.2, .1], [.9, .1]] }); faceB(AST, { e: "closed", m: "smile" });
    const s = clamp((u - 1.6) / 1.2); TRAIL.visible = s > 0 && s < 1; FB.visible = false;
    for (let i = 0; i < TRAILN; i++) { const f = i / TRAILN, kk = Math.max(0, s - f * .25), sz = s > 0 && s < 1 ? (1 - f) * 1.4 : 0; M4.compose(PP.set(TELX - 120 + kk * 160, 170 - kk * 40, TELZ - 260), Q.identity(), SC.set(sz, sz, sz)); TRAIL.setMatrixAt(i, M4); } TRAIL.instanceMatrix.needsUpdate = true;
    const k = sm(clamp(u / d)); setCam(mix3(th3(TELX + 6, 2.0, TELZ + 6), th3(TELX + 4.4, 1.8, TELZ + 4.6), k), th3(TELX - 4, 6, TELZ - 12), F2(54, 68), t, .004); keyOn(AST, 1.0, 0xa8b8e8, 2.0, .4);
  },
  whatif(u, d, t) {
    use(CITY, SKYG); look("whatif"); SKYG.position.set(CX, 0, 0); GY = () => 0; SHADOW_EXT = 30;
    CHM.visible = true; CHM.position.set(30, 170, -160); CHM.scale.setScalar(6 + u * .6); sunGlow([.15, .35, -1], 0xffe0a0, 1.6);
    CHP.forEach((F, i) => { showB(F, true); standB(F, CX - 3 + i * 3, 10 + i * .6, Math.PI + (i - 1) * .2, t, { hp: -.5 }); faceB(F, { e: "wide", b: "worry", m: "O" }); });
    const k = sm(clamp(u / d)); setCam(mix3([CX - 1, 2.4, 24], [CX, 2.2, 19], k), [CX + 8, 20, -60], F2(50, 64), t, .004);
  },
  end(u, d, t) {
    taiga("dusk", "today"); const k = sm(clamp(u / d)); sunGlow([-.85, .14, .3], 0xffa060, 1.1);
    setCam(mix3([140, 60, 300], [160, 90, 360], k), [-40, 10, 120], F2(46, 62), t, .004);
  },

  // ---- the reel's shots
  r_hook(u, d, t) {
    if (u < 3.6) SHOTS.streak(u + 2.4, 6.4, t); else if (u < 6.6) SHOTS.airburst(u - 3.6 + 3.6, 6.0, t); else SHOTS.dome(u - 6.6 + .4, 8.0, t);
  },
  r_heat(u, d, t) { if (u < 4.2) SHOTS.o_heat(u + .4, 5.1, t); else SHOTS.o_throw(u - 4.2 + .5, 3.1, t); },
  r_wave(u, d, t) { SHOTS.fall_wave(u + .6, 5.9, t); },
  r_europe(u, d, t) { SHOTS.europe(u + 5.6, 12.1, t); },
  r_center(u, d, t) { if (u < 4.4) SHOTS.follow(u, 4.4, t); else SHOTS.center(u - 4.4, 6.7, t); },
  r_up(u, d, t) { SHOTS.center_up(u, d, t); },
  r_chel(u, d, t) { SHOTS.chel(u + .2, 7.8, t); },
  r_end(u, d, t) { SHOTS.end(u, d, t); },
  thumb(u, d, t) {
    van("dawn"); FIREM.opacity = .9; fireSky(.75); sunGlow([0, .25, -1], 0xff9040, 1.8); grade.uniforms.uWarm.value = .18; showB(SEM, true); SPOON.visible = false;
    standB(SEM, VX, -.9, -.3, 3, { hp: -.1, hy: -.08, a: [[.45, .28], [.45, .28]] }); faceB(SEM, { e: "wide", b: "worry", m: "O", noBlink: true });
    const f = at(SEM); frame([f[0] - .75, f[1] - .1, f[2] + 2.0], f, 46, 3, 0, -.48, -.08);
    CL_DAY.visible = false; skyAt(VFB, -.16, .56, 300, 10); keyOn(SEM, 2.0, 0xffa860, 1.6, .2, -.3, PL[1]);
  },
};
