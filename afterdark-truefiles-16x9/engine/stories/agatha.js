// ================================================================ TRUE FILE 10: THE ELEVEN DAYS (Agatha Christie's disappearance, December 1926)
// Sets, far apart in one world and shown one at a time: Newlands Corner (the misty downs, the car in the bushes, the chalk
// pit, the searchers) at the origin, the Silent Pool (x -400), Styles outside (x 1000) and in (the drawing room, the hall,
// the study and Rosalind's room at z -400), the Swan Hydro outside (x 3000) and in (z -400), the station (x 4000), the map
// and paper desk (x 0, z -3000), the police room (x -1000, z -3000) and the medium's room (x -1400, z -3000).

const PV = new THREE.Vector3(), RV = new THREE.Vector3(), UPV = new THREE.Vector3(0, 1, 0);
const F2 = (w, p) => (PORT ? p : w);
function rod(a, b, r, c, parent, cast = false) {
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz);
  const o = new THREE.Mesh(GEO[`rod${r}`] ??= new THREE.CylinderGeometry(r, r, 1, 6), c && c.isMaterial ? c : pm(c, { roughness: .8 })); o.scale.y = Math.max(.001, L);
  o.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); o.quaternion.setFromUnitVectors(UPV, RV.set(dx, dy, dz).normalize());
  o.castShadow = cast; parent.add(o); return o;
}
const lateM = (key, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, ...o }); LATE.push([m, key]); return m; };
function sunGlow(dir, c, k = 1) { skyU.uGlowD.value.set(...dir); skyU.uGlowC.value.set(c); skyU.uGlow.value = k; }
const use = (...g) => g.forEach((s) => (s.visible = true));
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
const glowT = pix(128, 128, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(.35, "rgba(255,255,255,.35)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
function halo(parent, c, s, x, y, z, k = 1) { const m = new THREE.Mesh(GEO.halo ??= new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: glowT, color: c, transparent: true, opacity: k, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); m.scale.setScalar(s); m.position.set(x, y, z); parent.add(m); BILL.push(m); return m; }
const BILL = [];
function faceCam(o) { o.getWorldPosition(PV); o.lookAt(camera.position); }

// ---------------------------------------------------------------- mist: soft camera-facing banks of fog that drift
const mistT = pix(256, 128, (g, w, h) => { for (let k = 0; k < 40; k++) { const x = w * (.15 + .7 * hash(k)), y = h * (.35 + .3 * hash(k * 3)), r = 30 + hash(k * 5) * 50; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, "rgba(255,255,255,.22)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); } });
const MIST_N = 22, MISTM = new THREE.MeshBasicMaterial({ map: mistT, color: 0xd8dde4, transparent: true, opacity: .5, depthWrite: false, fog: true });
const MIST = []; for (let i = 0; i < MIST_N; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, .5), MISTM); m.frustumCulled = false; m.renderOrder = 5; scene.add(m); m.visible = false; MIST.push(m); }
function mist(cx, cz, y0, o = {}) {      // banks of mist scattered around (cx, cz) at height y0 (+ GY), facing the camera
  const R = o.r ?? 40, s = o.s ?? 22, n = o.n ?? MIST_N; MISTM.color.set(o.c ?? 0xd8dde4); MISTM.opacity = o.k ?? .5;
  for (let i = 0; i < MIST_N; i++) {
    const m = MIST[i]; m.visible = i < n; if (!m.visible) continue;
    const a = hash(i * 3.7) * 6.283, r = R * (.2 + .8 * hash(i * 1.9)), x = cx + Math.cos(a) * r + Math.sin(NOW * .05 + i) * 2.5, z = cz + Math.sin(a) * r;
    const y = y0 + (o.gy ? o.gy(x, z) : 0) + hash(i * 5.3) * (o.dy ?? 2.5);
    if (Math.hypot(x - camera.position.x, z - camera.position.z) < (o.near ?? 7)) { m.visible = false; continue; }
    m.position.set(x, y, z); m.scale.set(s * (.7 + .6 * hash(i * 7.1)), s * .5 * (.7 + .6 * hash(i * 7.1)), 1);
    m.lookAt(camera.position.x, y, camera.position.z);
  }
}

// ---------------------------------------------------------------- Newlands Corner (origin): a chalk hilltop, the slope, the bushes, the old chalk pit
const HILL = grp(WORLD);
const sst = (x, a, b) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const HG = (x, z) => {
  let y = .5 * Math.sin(x * .05) * Math.cos(z * .04) + .25 * Math.sin(x * .13 + z * .09);
  if (z > -2) y -= (z + 2) * .34;
  if (z > 13) y -= Math.min(7.5, (z - 13) * 2.4) * (1 - sst(Math.abs(x - 2), 11, 16));
  if (z > 30) y -= (z - 30) * .25;
  return y;
};
{ const geo = new THREE.PlaneGeometry(420, 420, 180, 180); geo.rotateX(-Math.PI / 2); geo.translate(0, 0, 40); const p = geo.attributes.position, c = new Float32Array(p.count * 3);
  const G1 = new THREE.Color(0x6a7656), G2 = new THREE.Color(0x58664a), CH = new THREE.Color(0xe2ddd0), TR = new THREE.Color(0xc8c0a8);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), y = HG(x, z); p.setY(i, y);
    const st = Math.abs(HG(x, z + .5) - HG(x, z - .5)); let col = G1.clone().lerp(G2, hash(Math.floor(x * .7) * 13 + Math.floor(z * .7))); if (st > .9) col = CH.clone().lerp(G2, clamp(1.3 - st * .4) * .3);
    if (Math.abs(z + 14) < 1.6) col = TR.clone();
    c[i * 3] = col.r; c[i * 3 + 1] = col.g; c[i * 3 + 2] = col.b; }
  geo.setAttribute("color", new THREE.BufferAttribute(c, 3)); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, flatShading: true })); m.receiveShadow = true; HILL.add(m); }
// box and yew bushes (dark, round), with a thicket where the car stopped
const BU_P = []; for (let i = 0; i < 160; i++) { const x = (hash(i * 2.3) - .5) * 120, z = -40 + hash(i * 4.1) * 70; if (Math.abs(z + 14) < 3 || (z < -17 && Math.abs(x) < 34) || (z > -8 && z < 8 && Math.abs(x - 3) < 8) || (z > 13 && Math.abs(x - 2) < 15)) continue; BU_P.push([x, z, .8 + hash(i * 5.7) * 1.4]); }
for (let i = 0; i < 18; i++) BU_P.push([-2 + (i % 6) * 1.5 + hash(i) * .6, 10.6 + Math.floor(i / 6) * 1.1 + hash(i * 3) * .4, .55 + hash(i * 7) * .35]);
const BUSH = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9, flatShading: true }), BU_P.length);
BU_P.forEach(([x, z, s], i) => { M4.compose(PP.set(x, HG(x, z) + s * .55, z), Q.identity(), SC.set(s * 1.2, s * .9, s)); BUSH.setMatrixAt(i, M4); BUSH.setColorAt(i, new THREE.Color(0x3e5a3a).offsetHSL(0, 0, (hash(i * 9) - .5) * .06)); });
BUSH.castShadow = BUSH.receiveShadow = true; BUSH.frustumCulled = false; HILL.add(BUSH);
const pineSpots = []; for (let i = 0; i < 220; i++) { const x = (hash(i * 1.7) - .5) * 260, z = -90 + hash(i * 2.9) * 70; if (Math.abs(z + 14) < 4 || (Math.abs(x) < 40 && z > -60)) continue; pineSpots.push([x, z, 1.6 + hash(i * 4.1) * 1.2]); }
for (let i = 0; i < 40; i++) { const x = -60 + hash(i * 8.3) * 30, z = -40 + hash(i * 3.3) * 40; pineSpots.push([x, z, 1.4 + hash(i) * 1.0]); }
forest(HILL, pineSpots, { gy: HG, leaf: 0x2c4434, seed: 5 });
function bareTree(parent, x, z, s, c = 0x4a3c34) {      // a winter oak: a trunk and bare branches
  const g = grp(parent, x, HG(x, z), z, hash(x * 3 + z) * 6); g.scale.setScalar(s);
  rod([0, 0, 0], [0, 3.2, 0], .22, c, g, true);
  for (let k = 0; k < 6; k++) { const a = k * 1.1 + hash(k + x) * .6, y0 = 2.0 + k * .25, L = 1.6 + hash(k * 3 + z) * 1.2; const e = [Math.cos(a) * L, y0 + 1.2 + hash(k) * .8, Math.sin(a) * L]; rod([0, y0, 0], e, .08, c, g, true);
    for (let j = 0; j < 2; j++) rod(e, [e[0] * 1.35 + (hash(k * 7 + j) - .5), e[1] + .6 + j * .3, e[2] * 1.35 + (hash(k * 9 + j) - .5)], .035, c, g); }
  return g;
}
for (let i = 0; i < 26; i++) { const x = (hash(i * 6.1) - .5) * 110, z = -34 + hash(i * 2.2) * 50; if (Math.abs(z + 14) < 3 || (z < -17 && Math.abs(x) < 34) || (Math.abs(x - 3) < 10 && z > -6)) continue; bareTree(HILL, x, z, .9 + hash(i * 3) * .5); }
for (const [x, z] of [[-6, 6], [11, 4], [-10, 13], [15, 11]]) bareTree(HILL, x, z, 1.1);

// ---------------------------------------------------------------- the car: a 1920s bullnose tourer, open, nose +z (right-hand drive: the wheel at x -.42)
const CAR_C = 0x2a3448, CAR = grp(WORLD), CB = grp(CAR);
{ bx(1.6, .18, 4.4, 0x15161a, 0, .62, 0, CB);
  for (const [x, z] of [[-.98, 1.5], [.98, 1.5], [-.98, -1.45], [.98, -1.45]]) { const w = cyl(.5, .5, .28, 0x141418, x, .5, z, 18, CB); w.rotation.z = Math.PI / 2; const hub = cyl(.24, .24, .3, 0xd8d0b8, x, .5, z, 12, CB); hub.rotation.z = Math.PI / 2;
    for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; rod([x, .5, z], [x, .5 + Math.cos(a) * .42, z + Math.sin(a) * .42], .025, 0xd8d0b8, CB); }
    const mg = rb(.42, .07, 1.25, .03, 0x15161a, x * 1.02, 1.08, z + (z > 0 ? .05 : -.02), CB); mg.rotation.x = z > 0 ? .12 : -.08; }
  for (const s of [-1, 1]) bx(.36, .06, 1.6, 0x15161a, s * .98, .7, .02, CB);
  rb(1.2, .7, 1.35, .16, CAR_C, 0, 1.2, 1.45, CB);                    // the bonnet
  rb(1.06, .86, .26, .3, 0xc8a040, 0, 1.18, 2.22, CB); rb(.86, .66, .05, .2, 0x2a2a2a, 0, 1.18, 2.36, CB);   // the round brass radiator
  bx(1.6, .62, .3, CAR_C, 0, 1.4, .68, CB);                            // the scuttle
  rb(1.7, .8, 2.5, .12, CAR_C, 0, 1.2, -.6, CB);                       // the tub
  bx(1.42, .1, 2.3, 0x3a2a22, 0, 1.56, -.6, CB);                       // the floor of the tub (seen from above)
  for (const z of [.0, -1.25]) { rb(1.36, .26, .62, .08, 0x5a3a2a, 0, 1.72, z, CB); rb(1.36, .62, .2, .08, 0x5a3a2a, 0, 2.0, z - .36, CB); }
  rb(1.6, .32, .55, .1, 0xb8a888, 0, 1.78, -1.92, CB);                 // the folded hood
  for (const s of [-1, 1]) rod([s * .74, 1.7, .72], [s * .74, 2.35, .62], .025, 0xc8a040, CB);
  const ws = new THREE.Mesh(new THREE.PlaneGeometry(1.48, .62), new THREE.MeshStandardMaterial({ color: 0xc8dce8, transparent: true, opacity: .22, roughness: .1, side: DS, depthWrite: false })); ws.position.set(0, 2.05, .66); ws.rotation.x = -.15; CB.add(ws);
  const sw = new THREE.Mesh(new THREE.TorusGeometry(.2, .03, 6, 16), pm(0x15161a)); sw.position.set(-.42, 2.02, .36); sw.rotation.x = -.9; CB.add(sw); rod([-.42, 2.0, .36], [-.42, 1.6, .62], .03, 0x15161a, CB);
}
const HEADM = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xfff0c8, emissiveIntensity: 0, roughness: .4 });
const TAILM = new THREE.MeshStandardMaterial({ color: 0x3a0a0a, emissive: 0xff3020, emissiveIntensity: 0, roughness: .5 });
const HEADS = [-1, 1].map((s) => { const g = grp(CB, s * .62, 1.42, 2.2); const r = cyl(.19, .17, .24, 0xc8a040, 0, 0, 0, 14, g); r.rotation.x = Math.PI / 2; const l = new THREE.Mesh(new THREE.CircleGeometry(.15, 16), HEADM); l.position.z = .125; g.add(l); return g; });
const HALOS = HEADS.map((g) => { const h = halo(CB, 0xfff0c8, 1.6, g.position.x, g.position.y, g.position.z + .3, .0); return h; });
{ const tl = rb(.14, .14, .08, .04, 0x2a2a2a, .6, 1.1, -1.86, CB); const tln = new THREE.Mesh(new THREE.CircleGeometry(.05, 10), TAILM); tln.position.set(.6, 1.1, -1.91); tln.rotation.y = Math.PI; CB.add(tln); }
const TAILH = halo(CB, 0xff3020, .9, .6, 1.1, -2.0, 0);
const BONNET = grp(CB, .6, 1.55, 1.45); rb(.6, .06, 1.3, .03, CAR_C, -.3, 0, 0, BONNET);     // the bonnet's hinged side panel, raised
// what was left inside: the fur coat, the suitcase, the licence
const COAT = grp(CB, .32, 1.86, .02); { rb(.7, .24, .66, .12, 0x7a5638, 0, 0, 0, COAT); rb(.66, .5, .2, .1, 0x8a6440, 0, .26, -.36, COAT); rb(.28, .14, .56, .07, 0x6a4a30, .3, .06, .24, COAT); rb(.6, .1, .2, .05, 0xa88a68, 0, .5, -.4, COAT); COAT.children.forEach((m) => (m.material = pm(m.material.color.getHex(), { roughness: 1 }))); }
const CASE = grp(CB, -.1, 2.1, -1.25); { rb(.92, .5, .32, .04, 0x6a3a22, 0, 0, 0, CASE); bx(.94, .04, .34, 0xc8a040, 0, .02, 0, CASE); rb(.2, .06, .06, .02, 0x2a1a10, 0, .28, 0, CASE); for (let i = 0; i < 4; i++) rb(.24, .05, .3, .03, [0xe8e0d0, 0x8a6a8a, 0x6a8aa8, 0xd8b8a0][i], -.3 + i * .2, .27, .05 + i * .02, CASE).rotation.z = (hash(i) - .5) * .6; }
const LIC = sheet(CB, .3, .2, "licence", -.3, 1.875, .1, .4);
CAR.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); CAR.visible = false;
function poseCar(x, y, z, ry, o = {}) { CAR.visible = true; CAR.position.set(x, y, z); CAR.rotation.set(o.pitch ?? 0, ry, o.roll ?? 0, "YXZ"); HEADM.emissiveIntensity = (o.lights ?? 0) * 3; HALOS.forEach((h) => { h.material.opacity = (o.lights ?? 0) * .8; }); TAILM.emissiveIntensity = (o.tail ?? 0) * 2.5; TAILH.material.opacity = (o.tail ?? 0) * .6;
  BONNET.visible = !!o.bonnet; BONNET.rotation.z = -1.1; COAT.visible = o.coat ?? true; CASE.visible = o.coat ?? true; LIC.visible = o.coat ?? true; CAR.updateMatrixWorld(true); }
const CW = (x, y, z) => CB.localToWorld(PV.set(x, y, z)).toArray();
const CAR_AT = () => { const x = 3, z = 8.6, y = HG(x, z) - .04; return [x, y, z]; };
const CAR_PITCH = .32;
function carParked(o = {}) { const [x, y, z] = CAR_AT(); poseCar(x, y + .1, z, -.18, { pitch: CAR_PITCH, roll: .05, lights: 1, bonnet: true, ...o }); }
function carHeadLights(k = 1) {              // the two beams into the mist, on the hero spot
  HEADS[0].updateMatrixWorld(true); const a = CW(0, 1.42, 2.4), b = CW(0, 1.1, 9.5);
  headL.position.set(...a); headL.target.position.set(...b); headL.intensity = 18 * k; headL.angle = .5; headL.penumbra = .6; headL.distance = 26; headL.color.set(0xfff0c8);
}

// ---------------------------------------------------------------- the Silent Pool (x -400): a still, clear lake among trees, a rowing boat
const POX = -400, POOL = grp(WORLD, POX, 0, 0);
{ const geo = new THREE.PlaneGeometry(160, 160, 60, 60); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), r = Math.hypot(x / 1.6, z); p.setY(i, r < 14 ? -1.2 : -1.2 + Math.min(3, (r - 14) * .5) + .3 * Math.sin(x * .3) * Math.cos(z * .2)); } geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, pm(0x4a5a40, { roughness: .95, flatShading: true })); m.receiveShadow = true; POOL.add(m); }
const POOLW = waterB(POOL, 60, 34, 0, -.25, 0, 0x2a4a48, [6, 4]);
{ const sp = []; for (let i = 0; i < 120; i++) { const a = hash(i * 3.3) * 6.283, r = 17 + hash(i * 1.7) * 30; sp.push([Math.cos(a) * r * 1.6, Math.sin(a) * r, 1.6 + hash(i) * 1.4]); } forest(POOL, sp, { gy: (x, z) => { const r = Math.hypot(x / 1.6, z); return -1.2 + Math.min(3, (r - 14) * .5); }, leaf: 0x2a4434, seed: 9 }); }
const BOAT = grp(POOL, 0, 0, 0); { rb(1.6, .5, 4.2, .2, 0x6a4a30, 0, 0, 0, BOAT); bx(1.3, .1, 3.8, 0x3a2a1e, 0, .2, 0, BOAT); for (const z of [-1, .6]) bx(1.5, .08, .4, 0x8a6a48, 0, .3, z, BOAT); }
const POLE = grp(BOAT, .5, .3, .6); rod([0, 0, 0], [0, 5.2, 0], .04, 0x8a6a48, POLE); rb(.3, .12, .12, .04, 0x5a5a5a, 0, 0, 0, POLE);
BOAT.traverse((m) => { if (m.isMesh) m.frustumCulled = false; });

// ---------------------------------------------------------------- people
const SKIN = [0xf2c9a0, 0xe8b890, 0xd8a47c, 0xf0c8a4, 0xe0b088, 0xc89070];
const hatOn = (F, c, o = {}) => { const g = grp(F.head, 0, HH + .02, -.02); bx(o.brim ?? .9, .05, o.brim ?? .88, c, 0, .02, 0, g); rb(HW + .04, o.h ?? .3, HD + .04, .1, c, 0, (o.h ?? .3) / 2, 0, g); if (o.band) bx(HW + .06, .06, HD + .06, o.band, 0, .07, 0, g); return g; };
const clocheOn = (F, c, band) => { const g = grp(F.head, 0, HH - .04, -.02); rb(HW + .12, .34, HD + .12, .16, c, 0, .16, -.01, g); rb(HW + .2, .05, HD + .2, .02, c, 0, .0, .01, g); if (band) bx(HW + .14, .06, HD + .14, band, 0, .06, -.01, g); return g; };
const helmetOn = (F) => { const g = grp(F.head, 0, HH - .02, -.01); rb(HW + .1, .4, HD + .1, .18, 0x1c2438, 0, .2, 0, g); rb(.36, .2, .36, .14, 0x1c2438, 0, .46, 0, g); bx(HW + .16, .05, HD + .16, 0x141a28, 0, .01, 0, g); return g; };
const pearls = (F) => { for (let i = 0; i < 7; i++) { const a = -1.1 + i * .37; const b = new THREE.Mesh(GEO.pearl ??= new THREE.SphereGeometry(.035, 8, 6), pm(0xf4f0e8, { roughness: .3 })); b.position.set(Math.sin(a) * .2, TOR - .04 - Math.cos(a) * .08, TD / 2 + .02); F.torso.add(b); } };
const tache = (F, c, w = .3) => { const m = rb(w, .06, .05, .025, c, 0, HH * .41, HD / 2 + .02, F.head); m.frustumCulled = false; };
const AG = makeBlock({ top: 0x5a6a8a, dress: 0x4a5878, pants: 0x4a5878, skin: 0xf0c6a4, hair: "bun", hairC: 0x8a5a38, shoe: 0x2a1e18, sleeve: 0x5a6a8a, seed: 3 }); pearls(AG);
const AGC = makeBlock({ top: 0x5a4030, coat: 0x6a4a32, pants: 0x4a5878, skin: 0xf0c6a4, hair: "bun", hairC: 0x8a5a38, shoe: 0x2a1e18, seed: 3 }); clocheOn(AGC, 0x3a4058, 0x8a3a4a);
const NEELE = makeBlock({ top: 0xb86a7a, dress: 0x9a4a5e, pants: 0x9a4a5e, skin: 0xf0c6a4, hair: "bun", hairC: 0x8a5a38, shoe: 0x3a1a22, sleeve: 0xb86a7a, seed: 4 }); pearls(NEELE);
const ARCHIE = makeBlock({ top: 0x3a3a42, coat: 0x34343c, shirt: 0xf2efe6, tie: 0x6a2a2a, pants: 0x2e2e36, skin: 0xe8b890, hair: "short", hairC: 0x3a2a1e, shoe: 0x141414, seed: 7 });
const ARCHC = makeBlock({ top: 0x4a4a52, coat: 0x5a5448, shirt: 0xf2efe6, tie: 0x6a2a2a, pants: 0x2e2e36, skin: 0xe8b890, hair: "short", hairC: 0x3a2a1e, shoe: 0x141414, seed: 7 }); hatOn(ARCHC, 0x3a3630, { band: 0x1a1a1a, h: .24 });
const ROS = makeBlock({ top: 0xf0e4ec, pants: 0xf0e4ec, skin: 0xf4cfae, hair: "long", hairC: 0x9a6a40, shoe: 0xf0e4ec, scale: .55, seed: 12 });
const MAID = makeBlock({ top: 0x1e1e26, dress: 0x1e1e26, pants: 0x1e1e26, skin: 0xe8c0a0, hair: "bun", hairC: 0x4a3222, shoe: 0x141414, seed: 15 }); rb(.5, .5, .03, .02, 0xf4f2ea, 0, .25, TD / 2 + .02, MAID.torso); bx(.5, .05, .4, 0xf4f2ea, 0, HH + .03, 0, MAID.head);
const POL = [0, 1, 2, 3, 4, 5].map((i) => { const F = makeBlock({ top: 0x1c2438, pants: 0x1c2438, sleeve: 0x1c2438, skin: SKIN[(i * 2 + 1) % 6], hair: "short", hairC: [0x3a2a1e, 0x8a6a3a, 0x1a1410][i % 3], shoe: 0x101010, seed: 30 + i }); for (let k = 0; k < 4; k++) rb(.06, .06, .03, .02, 0xc8c8d0, 0, TOR - .2 - k * .17, TD / 2 + .01, F.torso); helmetOn(F); return F; });
const DET = makeBlock({ top: 0x5a5040, coat: 0x8a7a5a, shirt: 0xf2efe6, tie: 0x2a2a3a, pants: 0x3a3a40, skin: 0xe0b088, hair: "short", hairC: 0x2a1e14, shoe: 0x1a1412, seed: 41 }); hatOn(DET, 0x4a4234, { band: 0x1a1a1a, h: .24 });
const VOL = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((i) => { const top = [0x6a5a4a, 0x4a5a6a, 0x7a4a3a, 0x5a6a4a, 0x8a7a5a, 0x3a4a5a, 0x6a6a5a, 0x7a5a6a, 0x4a4a4a, 0x8a6a4a][i];
  const F = makeBlock({ top, coat: i % 3 === 0 ? top : undefined, sleeve: top, pants: [0x3a3a44, 0x4a4234][i % 2], skin: SKIN[i % 6], hair: i % 4 === 1 ? "bun" : "short", hairC: [0x3a2a1e, 0x8a6a3a, 0x1a1410, 0x6a4a2a][i % 4], shoe: 0x1a1612, seed: 50 + i });
  if (i % 4 !== 1) hatOn(F, [0x3a3630, 0x5a4a3a, 0x2a2a30][i % 3], { h: .18, brim: .82 }); else clocheOn(F, 0x5a3a4a); return F; });
const DOYLE = makeBlock({ top: 0x6a5a42, coat: 0x6a5a42, shirt: 0xf2efe6, tie: 0x5a1a1a, pants: 0x4a4234, skin: 0xf0c0a0, hair: "short", hairC: 0xd8d4cc, shoe: 0x2a1e16, scale: 1.08, seed: 61 }); tache(DOYLE, 0xc8c4bc, .36);
const MEDIUM = makeBlock({ top: 0x22222a, coat: 0x22222a, shirt: 0xf2efe6, tie: 0x3a2a5a, pants: 0x22222a, skin: 0xe8c0a0, hair: "short", hairC: 0x2a2018, shoe: 0x111111, seed: 63 });
const SAYERS = makeBlock({ top: 0x4a5a3a, coat: 0x5a6a4a, pants: 0x3a3a3a, skin: 0xf0c8a4, hair: "short", hairC: 0x2a1e18, shoe: 0x1a1412, seed: 65 }); clocheOn(SAYERS, 0x2a2a30);
{ const gg = grp(SAYERS.head, 0, HH * .52, HD / 2 + .03); for (const s of [-1, 1]) { const r = new THREE.Mesh(new THREE.TorusGeometry(.075, .012, 6, 14), pm(0x1a1a1a)); r.position.x = s * .115; gg.add(r); } bx(.07, .015, .015, 0x1a1a1a, 0, 0, 0, gg); }
const BAND = [0, 1, 2].map((i) => { const F = makeBlock({ top: 0xf2efe6, sleeve: 0xf2efe6, shirt: 0xf8f6f0, tie: 0x1a1a1a, pants: 0x1a1a22, skin: SKIN[[0, 3, 4][i]], hair: "short", hairC: [0x2a1e14, 0x6a4a2a, 0x1a1410][i], shoe: 0x111111, seed: 70 + i }); return F; });
const TAPPIN = BAND[0];
const GUEST = [0, 1, 2, 3, 4, 5].map((i) => { const fem = i % 2 === 1; const c = [0x2a2a34, 0x4a6a8a, 0x22222a, 0x6a8a5a, 0x3a2a2a, 0xa88a5a][i];
  const F = makeBlock({ top: c, dress: fem ? c : undefined, coat: fem ? undefined : c, shirt: fem ? undefined : 0xf2efe6, tie: fem ? undefined : 0x1a1a1a, pants: fem ? c : 0x1e1e26, skin: SKIN[(i + 2) % 6], hair: fem ? "bun" : "short", hairC: [0x3a2a1e, 0xc8a060, 0x1a1410, 0x6a3a22, 0x8a8a8a, 0x2a1e14][i], shoe: 0x141414, seed: 80 + i }); if (fem) pearls(F); return F; });
const CLERK = makeBlock({ top: 0x2a2a34, coat: 0x2a2a34, shirt: 0xf2efe6, tie: 0x6a1a1a, pants: 0x1e1e26, skin: 0xe8b890, hair: "short", hairC: 0x1a1410, shoe: 0x111111, seed: 90 });
const DOC = [0, 1].map((i) => makeBlock({ top: [0x3a3a3a, 0x4a4234][i], coat: [0x3a3a3a, 0x4a4234][i], shirt: 0xf2efe6, tie: [0x2a3a5a, 0x5a2a2a][i], pants: 0x2a2a30, skin: SKIN[[1, 3][i]], hair: "short", hairC: [0xb8b4ac, 0x3a2a1e][i], shoe: 0x111111, seed: 92 + i }));
tache(DOC[0], 0x9a968e, .26);
const REP = [0, 1, 2].map((i) => { const F = makeBlock({ top: [0x5a5040, 0x4a4a52, 0x6a5a48][i], coat: [0x7a6a50, 0x4a4a52, 0x5a5040][i], pants: 0x3a3a40, skin: SKIN[(i * 3 + 2) % 6], hair: "short", hairC: 0x2a1e14, shoe: 0x1a1412, seed: 95 + i }); hatOn(F, [0x3a3630, 0x5a4a3a, 0x2a2a30][i], { band: 0x1a1a1a, h: .22 }); return F; });
const BOY = makeBlock({ top: 0x6a4a3a, sleeve: 0x6a4a3a, pants: 0x3a3a44, skin: 0xe0b088, hair: "short", hairC: 0x2a1a10, shoe: 0x1a1412, scale: .82, seed: 98 }); rb(HW + .1, .14, HD + .14, .06, 0x3a3a3a, 0, HH + .07, .03, BOY.head);
// props
const GLOVE = grp(WORLD); { rb(.16, .05, .26, .025, 0xd8c8b0, 0, 0, 0, GLOVE); for (let i = 0; i < 4; i++) rb(.035, .03, .14, .015, 0xd8c8b0, -.06 + i * .04, 0, .18, GLOVE); rb(.04, .03, .1, .015, 0xd8c8b0, .1, 0, .06, GLOVE).rotation.y = -.6; } GLOVE.visible = false;
const BANJO = grp(WORLD); { cyl(.3, .3, .07, 0xe8e0d0, 0, 0, 0, 20, BANJO).rotation.x = Math.PI / 2; const rim = new THREE.Mesh(new THREE.TorusGeometry(.3, .03, 6, 20), pm(0xc8a040)); BANJO.add(rim); bx(.07, .9, .04, 0x5a3a22, 0, .62, 0, BANJO); bx(.1, .16, .05, 0x5a3a22, 0, 1.12, 0, BANJO); } BANJO.visible = false;
const CUE = grp(WORLD); rod([0, 0, 0], [0, 0, 2.2], .025, 0xc8a070, CUE); CUE.visible = false;
const PAPER = grp(WORLD); sheet(PAPER, .9, .62, "newsH", 0, 0, 0, 0, { up: true }); PAPER.visible = false;
const NOTE = grp(WORLD); sheet(NOTE, .34, .44, "letterS", 0, 0, 0, 0, { up: true }); NOTE.visible = false;
const NBOOK = grp(WORLD); rb(.22, .3, .04, .01, 0x2a2a30, 0, 0, 0, NBOOK); NBOOK.visible = false;
const LEASH = rod([0, 0, 0], [0, 1, 0], .015, 0x3a2a1a, WORLD); LEASH.visible = false;
const CAMS = [0, 1, 2].map(() => { const g = grp(WORLD); rb(.36, .3, .28, .03, 0x1a1a1e, 0, 0, 0, g); cyl(.08, .09, .14, 0x2a2a2a, 0, 0, .2, 10, g).rotation.x = Math.PI / 2; const fl = halo(g, 0xffffff, 1.4, 0, .25, .3, 0); g.userData.fl = fl; g.visible = false; return g; });
const SUITC = grp(WORLD); rb(.8, .55, .26, .04, 0x5a3a22, 0, 0, 0, SUITC); rb(.2, .06, .06, .02, 0x2a1a10, 0, .3, 0, SUITC); SUITC.visible = false;
const STETH = grp(WORLD); rb(.5, .3, .26, .05, 0x2a1a14, 0, 0, 0, STETH); STETH.visible = false;
const PHOTO = grp(WORLD); { rb(.34, .42, .04, .02, 0xc8a040, 0, 0, 0, PHOTO); sheet(PHOTO, .26, .34, "mumphoto", 0, 0, .025, 0, { up: true }); } PHOTO.visible = false;

// dogs: a blocky bloodhound with a walk cycle
function makeDog() { const g = grp(WORLD), b = grp(g); const C = 0x8a5a32, Cd = 0x5a3a20;
  rb(.62, .5, 1.25, .16, C, 0, .78, 0, b); const hd = grp(b, 0, 1.02, .72); rb(.42, .42, .5, .14, C, 0, 0, .08, hd); rb(.3, .26, .26, .1, Cd, 0, -.08, .38, hd); rb(.08, .06, .04, .02, 0x141414, 0, .0, .52, hd);
  for (const s of [-1, 1]) { const e = rb(.07, .42, .22, .04, Cd, s * .24, -.12, .06, hd); e.rotation.z = s * .12; const ey = rb(.06, .06, .02, .02, 0x141414, s * .1, .08, .335, hd); }
  const legs = []; for (const [x, z] of [[-.2, .42], [.2, .42], [-.2, -.42], [.2, -.42]]) { const l = grp(b, x, .6, z); rb(.16, .6, .18, .05, C, 0, -.28, 0, l); legs.push(l); }
  const tail = grp(b, 0, .95, -.62); rb(.08, .08, .45, .04, C, 0, .1, -.2, tail); tail.rotation.x = .6;
  g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); g.visible = false; return { g, b, hd, legs, tail }; }
const DOGS = [makeDog(), makeDog()];
function poseDog(D, x, z, ry, t, walk = 1) { D.g.visible = true; D.g.position.set(x, GY(x, z), z); D.g.rotation.y = ry; const ph = t * 8 + x; D.legs.forEach((l, i) => (l.rotation.x = Math.sin(ph + (i % 2 ? Math.PI : 0) + (i > 1 ? Math.PI : 0)) * .5 * walk)); D.hd.rotation.x = .45 + Math.sin(t * 3) * .08; D.tail.rotation.y = Math.sin(t * 9) * .4; }

// the aeroplane: a small biplane, nose +z
const PLANE = grp(WORLD); const PROP = grp(PLANE, 0, 0, 2.7);
{ const C = 0xb8b4a4, D = 0x6a6a5a; rb(.9, .9, 4.8, .3, C, 0, 0, 0, PLANE); rb(.7, .7, .5, .25, D, 0, 0, 2.45, PLANE); for (const y of [-.55, .85]) rb(9, .12, 1.3, .05, C, 0, y, .7, PLANE);
  for (const s of [-1, 1]) for (const x of [1.8, 3.8]) rod([s * x, -.5, .7], [s * x, .8, .7], .04, D, PLANE); rb(3.2, .1, .9, .04, C, 0, .1, -2.2, PLANE); rb(.1, 1.0, .9, .04, C, 0, .6, -2.3, PLANE);
  for (const s of [-1, 1]) { rod([s * .4, -.4, 1.2], [s * .6, -1.2, 1.3], .04, D, PLANE); cyl(.25, .25, .12, 0x141414, s * .62, -1.25, 1.3, 12, PLANE).rotation.z = Math.PI / 2; }
  rb(.12, 2.4, .06, .03, 0x5a3a22, 0, 0, 0, PROP); bx(.5, .05, .5, 0xa83a3a, 0, -.48, -.6, PLANE); }
PLANE.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); PLANE.visible = false;

// ---------------------------------------------------------------- Styles (x 1000): the house, the drive, the lane with a street lamp
const SX0 = 1000, STY = grp(WORLD, SX0, 0, 0);
const plasterM = pm(0xece4d2, { roughness: .9 }), beamC = 0x3a2a20;
const WINM = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffc070, emissiveIntensity: 1.6, roughness: .6 });
{ plane(260, 260, pm(0x4a5a3c, { roughness: .95 }), 0, 0, 0, -Math.PI / 2, 0, STY).receiveShadow = true;
  bx(4.2, .03, 30, 0xb8ad94, 0, .02, 12, STY, false); bx(120, .03, 5, 0x5a5a5a, 0, .025, 28, STY, false);
  const H = grp(STY, 0, 0, -6); rb(16, 6.2, 8, .05, plasterM, 0, 3.1, 0, H); bx(16.2, .3, 8.2, 0x6a5a4a, 0, .15, 0, H);
  for (let x = -7.6; x <= 7.6; x += 1.9) bx(.22, 6.2, .1, beamC, x, 3.1, 4.03, H, false);
  for (const y of [.2, 3.1, 6.0]) bx(16, .22, .1, beamC, 0, y, 4.03, H, false);
  for (const s of [-1, 1]) { const r = bx(17.2, .3, 6.2, 0x4a3a34, 0, 7.4, s * 2.15, H); r.rotation.x = s * .62; }
  bx(16.4, .3, .5, 0x4a3a34, 0, 9.2, 0, H); for (const x of [-5, 4.6]) bx(1, 2.6, 1, 0x7a4a3a, x, 9.6, -1, H);
  for (const [x, y] of [[-5.6, 1.6], [-2.8, 1.6], [3.2, 1.6], [6.0, 1.6], [-5.6, 4.4], [-2.8, 4.4], [.2, 4.4], [3.2, 4.4], [6.0, 4.4]]) { const w = bx(1.3, 1.5, .1, 0, x, y, 4.07, H, false); w.material = WINM; bx(1.5, .14, .2, 0xf4f0e6, x, y - .82, 4.1, H, false); bx(.08, 1.5, .12, 0xf4f0e6, x, y, 4.1, H, false); }
  rb(1.6, 2.6, .2, .04, 0x4a2e1e, .2, 1.3, 4.1, H); const porch = bx(2.6, .2, 1.4, 0x4a3a34, .2, 2.9, 4.6, H); porch.rotation.x = -.2;
  const DOORL = bx(1.2, 2.3, .05, 0, .2, 1.2, 4.22, H, false); DOORL.material = em(0xffc070, 0); STY.userData.door = DOORL; }
const STY_TREES = []; for (let i = 0; i < 70; i++) { const a = hash(i * 2.1) * 6.283, r = 24 + hash(i * 1.3) * 50; STY_TREES.push([Math.cos(a) * r, Math.sin(a) * r - 6, 2 + hash(i) * 1.4]); }
forest(STY, STY_TREES.filter(([x, z]) => !(Math.abs(x) < 8 && z > 0)), { leaf: 0x2a4232, seed: 13 });
for (const [x, z] of [[-9, 6], [9, 8], [-12, -2], [13, -1]]) { const g = bareTree(STY, x, z, 1.2); g.position.y = 0; }
const HEDGE = new THREE.InstancedMesh(rbg(1, 1, 1, .2), pm(0x2a4030, { roughness: .9 }), 60); for (let i = 0; i < 60; i++) { const x = -60 + i * 2; M4.compose(PP.set(x, .7, Math.abs(x) < 3 ? 99 : 25.4), Q.identity(), SC.set(2.1, 1.4, 1.1)); HEDGE.setMatrixAt(i, M4); } HEDGE.castShadow = HEDGE.receiveShadow = true; STY.add(HEDGE);
const SLAMP = grp(STY, 6, 0, 31.2); { rod([0, 0, 0], [0, 4.2, 0], .07, 0x1a1a1e, SLAMP, true); rb(.5, .6, .5, .08, 0x1a1a1e, 0, 4.4, 0, SLAMP); const g = rb(.36, .4, .36, .06, 0, 0, 4.35, 0, SLAMP, false); g.material = em(0xffc070, 3); halo(SLAMP, 0xffc070, 3, 0, 4.35, 0, .5); }

// ---------------------------------------------------------------- Styles inside (x 1000, z -400): the drawing room, the hall and stairs, the study, Rosalind's room
const IZ = -400, DRAW = grp(WORLD, SX0, 0, IZ), HALLG = grp(WORLD, SX0 + 20, 0, IZ), STUDY = grp(WORLD, SX0 + 40, 0, IZ), BED = grp(WORLD, SX0 + 60, 0, IZ);
const floorM = new THREE.MeshStandardMaterial({ map: rep(woodTex, 2, 2), roughness: .6 });
const wallTex = pix(256, 256, (g, w, h) => { g.fillStyle = "#c8b89a"; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 32) { g.fillStyle = "rgba(120,90,60,.12)"; g.fillRect(x, 0, 14, h); } for (let k = 0; k < 60; k++) { g.fillStyle = "rgba(160,110,90,.15)"; g.beginPath(); g.arc(hash(k) * w, hash(k * 3) * h, 5, 0, 7); g.fill(); } });
const wallM = new THREE.MeshStandardMaterial({ map: rep(wallTex, 3, 1), roughness: .9 });
const wallB = new THREE.MeshStandardMaterial({ map: rep(wallTex, 3, 1), color: 0xa8c0c8, roughness: .9 });
const rug = (parent, w, d, c1, c2, x, z) => { const t = pix(256, 256, (g, W2, H2) => { g.fillStyle = c1; g.fillRect(0, 0, W2, H2); g.strokeStyle = c2; g.lineWidth = 14; g.strokeRect(18, 18, W2 - 36, H2 - 36); g.lineWidth = 5; g.strokeRect(46, 46, W2 - 92, H2 - 92); g.fillStyle = c2; g.beginPath(); g.arc(W2 / 2, H2 / 2, 40, 0, 7); g.fill(); }); const m = plane(w, d, new THREE.MeshStandardMaterial({ map: t, roughness: 1 }), x, .015, z, -Math.PI / 2, 0, parent); return m; };
function chair(parent, x, z, ry, c = 0x6a3a3a) { const g = grp(parent, x, 0, z, ry); rb(1.0, .5, .95, .12, c, 0, .4, 0, g); rb(1.0, .9, .25, .12, c, 0, 1.0, -.38, g); for (const s of [-1, 1]) rb(.2, .55, .95, .08, c, s * .48, .72, 0, g); return g; }
roomB(DRAW, 10, 8, 3.4, { floor: floorM, wall: wallM, ceil: pm(0xf0ebe0) });
rug(DRAW, 5, 3.6, "#6a2a2a", "#c8a060", 0, .4);
const FIRE = grp(DRAW, 0, 0, -3.85); { rb(2.6, 1.7, .5, .04, 0xe8e0d0, 0, .85, 0, FIRE); bx(1.2, .9, .3, 0x0a0806, 0, .5, .12, FIRE); bx(3.0, .14, .7, 0xe8e0d0, 0, 1.75, .1, FIRE); }
const flameM = new THREE.MeshBasicMaterial({ color: 0xffb040, transparent: true, opacity: .9, depthWrite: false, blending: THREE.AdditiveBlending });
const flameM2 = new THREE.MeshBasicMaterial({ color: 0xff5a1a, transparent: true, opacity: .85, depthWrite: false, blending: THREE.AdditiveBlending });
const FFL = []; for (let i = 0; i < 6; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.1 + hash(i) * .06, .32 + hash(i * 3) * .2, 6), i % 3 ? flameM : flameM2); c.position.set((hash(i * 5) - .5) * .7, .25, .2); FIRE.add(c); FFL.push(c); }
const flicker = (t) => FFL.forEach((c, i) => { c.scale.set(1, .7 + .5 * Math.abs(Math.sin(t * (7 + i) + i)), 1); });
chair(DRAW, -2.2, .2, .7); chair(DRAW, 2.2, .2, -.7, 0x3a4a6a);
rb(1.2, .1, .8, .03, 0x4a2e18, 0, .6, .6, DRAW); for (const [x, z] of [[-.5, .3], [.5, .3], [-.5, .9], [.5, .9]]) bx(.08, .6, .08, 0x3a2414, x, .3, z, DRAW);
windowB(DRAW, -3.2, 1.8, -3.96, 0, 1.6, 1.5); windowB(DRAW, 3.2, 1.8, -3.96, 0, 1.6, 1.5);
const DLAMP = lampB(DRAW, -4.2, .0, -2.8); { const st = grp(DRAW, -4.2, 0, -2.8); bx(.5, .9, .5, 0x4a2e18, 0, .45, 0, st); DLAMP.position.y = .9; }
for (let i = 0; i < 5; i++) rb(.5, .5, .1, .02, [0x8a6a4a, 0x4a6a5a, 0x6a4a5a, 0x5a5a7a, 0x8a7a5a][i], -4.95, 2.0 + (i % 2) * .7, -1.5 + i * .8, DRAW).rotation.y = Math.PI / 2;
// the hall: a staircase, the front door, a coat stand
roomB(HALLG, 8, 7, 4.6, { floor: new THREE.MeshStandardMaterial({ map: checkTex("#d8d0c0", "#3a3430", 10), roughness: .5 }), wall: wallB, ceil: pm(0xf0ebe0) });
for (let i = 0; i < 12; i++) rb(1.6, .24, .5, .03, 0x5a3a22, 2.6, .12 + i * .25, -3.2 + i * .42 * 0 - 0, HALLG).position.set(2.8, .12 + i * .24, 3.2 - i * .44);
rod([2.0, 1.0, 3.2], [2.0, 3.9, -1.7], .05, 0x3a2414, HALLG, true); for (let i = 0; i < 12; i += 2) rod([2.0, .24 * i, 3.2 - i * .44], [2.0, .24 * i + .9, 3.2 - i * .44], .025, 0x3a2414, HALLG);
const HDOOR = doorB(HALLG, -1.0, 0, -3.42, 0, 0x4a2e1e, { frame: 0xf0ece0 });
const COATS = grp(HALLG, -3.4, 0, -2.6); rod([0, 0, 0], [0, 2.1, 0], .05, 0x3a2414, COATS, true); rb(.5, 1.0, .3, .1, 0x4a5a6a, .2, 1.5, 0, COATS);
const HLAMP2 = grp(HALLG, 0, 4.6, 0); rod([0, 0, 0], [0, -1.0, 0], .015, 0x2a2018, HLAMP2); { const l = rb(.4, .35, .4, .1, 0, 0, -1.2, 0, HLAMP2, false); l.material = em(0xffd090, 2.0); }
bx(1.2, .9, .5, 0x4a2e18, -3.3, .45, 1.6, HALLG);
// the study: a desk with a typewriter under a lamp, shelves of plain books
roomB(STUDY, 8, 7, 3.4, { floor: floorM, wall: pm(0x5a4a3a, { roughness: .9 }), ceil: pm(0x3a2e24) });
rb(2.6, .12, 1.3, .03, 0x4a2e18, 0, .95, -2.4, STUDY); for (const [x, z] of [[-1.15, -2.95], [1.15, -2.95], [-1.15, -1.85], [1.15, -1.85]]) bx(.12, .95, .12, 0x3a2414, x, .47, z, STUDY);
const TYPEW = grp(STUDY, .1, 1.01, -2.3); { rb(.9, .22, .62, .05, 0x1a1a1e, 0, .11, 0, TYPEW); rb(.82, .16, .3, .04, 0x1a1a1e, 0, .3, -.2, TYPEW); cyl(.06, .06, .9, 0x2a2a2a, 0, .4, -.24, 10, TYPEW).rotation.z = Math.PI / 2; for (let r = 0; r < 3; r++) for (let k = 0; k < 9; k++) cyl(.025, .025, .03, 0xe8e0d0, -.32 + k * .08, .24, .12 + r * .07 - .1, 8, TYPEW); sheet(TYPEW, .42, .5, "typepage", 0, .62, -.3, 0, { up: true, rx: -.25 }); }
const SLAMP2 = lampB(STUDY, .95, .95, -2.75);
for (const sx of [-1, 1]) { const sh = grp(STUDY, sx * 3.7, 0, -.5); bx(.5, 3.0, 3.2, 0x3a2414, 0, 1.5, 0, sh); for (let r = 0; r < 5; r++) for (let i = 0; i < 12; i++) bx(.36, .42 + hash(r * 12 + i + sx) * .14, .2, [0x6a2a2a, 0x2a4a3a, 0x3a3a6a, 0x8a6a3a, 0x5a3a5a][(r + i) % 5], -sx * .05, .4 + r * .55, -1.4 + i * .24, sh); }
rb(.7, .5, .6, .08, 0x5a2a2a, 0, .45, -1.3, STUDY); rb(.7, .9, .14, .06, 0x5a2a2a, 0, 1.1, -1.0, STUDY);
windowB(STUDY, 0, 2.2, -3.46, 0, 1.4, 1.0);
const PAGES = sheet(STUDY, .5, .66, "manus", -.85, 1.02, -2.4, .2);
// Rosalind's room: a small bed, a nightlight, toys
roomB(BED, 7, 6, 3.2, { floor: floorM, wall: pm(0xd8c8d8, { roughness: .9 }), ceil: pm(0xf0ebe0) });
const BEDG = grp(BED, -1.2, 0, -1.4); { rb(1.4, .5, 2.6, .05, 0xf0ece4, 0, .35, 0, BEDG); rb(1.5, 1.1, .16, .05, 0x8a6a4a, 0, .55, -1.32, BEDG); rb(1.5, .7, .16, .05, 0x8a6a4a, 0, .35, 1.32, BEDG); }
const BLANKET = rb(1.42, .22, 1.8, .08, 0xc87a8a, 0, .86, .35, BEDG); const PILLOW = rb(.9, .18, .5, .08, 0xf8f6f0, 0, .62, -.95, BEDG);
const NLAMP = lampB(BED, .4, .5, -2.3); { bx(.6, .5, .5, 0x8a6a4a, .4, .25, -2.3, BED); NLAMP.position.y = .5; }
windowB(BED, 1.8, 1.8, -2.96, 0, 1.2, 1.2);
for (let i = 0; i < 4; i++) rb(.22, .22, .22, .03, [0xd84a3a, 0x3a7ad8, 0xe8c040, 0x4aa85a][i], 1.6 + (i % 2) * .3, .11 + (i > 1 ? .22 : 0), .6, BED);
{ const bear = grp(BED, 2.4, 0, -.2); rb(.4, .45, .3, .15, 0xa8784a, 0, .25, 0, bear); rb(.32, .3, .28, .12, 0xa8784a, 0, .62, 0, bear); for (const s of [-1, 1]) rb(.1, .1, .06, .04, 0xa8784a, s * .12, .78, 0, bear); }

// ---------------------------------------------------------------- the Swan Hydro (x 3000): the long stone front, lit windows, the portico; inside (z -400)
const HX = 3000, HOT = grp(WORLD, HX, 0, 0);
{ plane(300, 300, pm(0x3e4a3a, { roughness: .95 }), 0, 0, 0, -Math.PI / 2, 0, HOT).receiveShadow = true;
  bx(60, .03, 16, 0x8a8478, 0, .02, 8, HOT, false);
  const stoneM = pm(0xc8b490, { roughness: .9 });
  const B = grp(HOT, 0, 0, -8); rb(56, 13, 10, .05, stoneM, 0, 6.5, 0, B); for (const x of [-22, 22]) rb(9, 15, 11, .05, stoneM, x, 7.5, .3, B);
  bx(57, .5, 10.6, 0x8a7a64, 0, 13.2, 0, B); for (const x of [-22, 22]) bx(9.6, .5, 11.6, 0x8a7a64, x, 15.2, .3, B);
  const rf = bx(56, .4, 7, 0x4a4a52, 0, 14.6, -1, B); rf.rotation.x = .5;
  for (let f = 0; f < 3; f++) for (let i = 0; i < 22; i++) { const x = -26 + i * 2.5; if (Math.abs(x) < 3) continue; const w = bx(1.2, 1.9, .1, 0, x, 2.6 + f * 3.6, 5.07, B, false); w.material = hash(i * 7 + f) > .25 ? WINM : pm(0x1a1e28); bx(1.5, .18, .3, 0xe8dcc0, x, 1.6 + f * 3.6, 5.12, B, false); }
  for (const x of [-2.4, -.8, .8, 2.4]) cyl(.32, .36, 5, 0xe8dcc0, x, 2.5, 7.4, 12, B); bx(6.4, .6, 3.4, 0xe8dcc0, 0, 5.3, 6.6, B); const pd = bx(2.6, 3.4, .1, 0, 0, 1.7, 5.1, B, false); pd.material = em(0xffc070, 1.8);
  for (let i = 0; i < 4; i++) bx(6 - i * .2, .2, .6, 0xd8ccb4, 0, .1 + i * .2, 8.8 - i * .5, B); }
const HLAMPS = [-7, 7].map((x) => { const g = grp(HOT, x, 0, 4); rod([0, 0, 0], [0, 3.6, 0], .06, 0x1a1a1e, g, true); const l = rb(.32, .4, .32, .06, 0, 0, 3.8, 0, g, false); l.material = em(0xffc070, 3); halo(g, 0xffc070, 2.6, 0, 3.8, 0, .5); return g; });
const HTREES = []; for (let i = 0; i < 50; i++) HTREES.push([(hash(i * 3.1) - .5) * 160, 10 + hash(i * 1.9) * 60, 1.8 + hash(i) * 1.2]);
forest(HOT, HTREES.filter(([x, z]) => Math.abs(x) > 14 || z > 30), { leaf: 0x2a3e30, seed: 21 });
const HI = grp(WORLD, HX, 0, IZ);
const parqTex = pix(256, 256, (g, w, h) => { for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = (x + y) % 2 ? "#8a5a34" : "#a86e40"; g.fillRect(x * 32, y * 32, 32, 32); g.strokeStyle = "rgba(40,20,10,.4)"; g.strokeRect(x * 32, y * 32, 32, 32); } });
const hallWall = pix(256, 256, (g, w, h) => { g.fillStyle = "#e8d8b8"; g.fillRect(0, 0, w, h); g.fillStyle = "#c8b088"; for (let x = 0; x < w; x += 64) g.fillRect(x, 0, 10, h); g.fillStyle = "#7a5a3a"; g.fillRect(0, h * .72, w, h * .28); g.fillStyle = "#c8a060"; g.fillRect(0, h * .72, w, 6); });
roomB(HI, 30, 20, 6, { floor: new THREE.MeshStandardMaterial({ map: rep(parqTex, 8, 6), roughness: .45 }), wall: new THREE.MeshStandardMaterial({ map: rep(hallWall, 6, 1), roughness: .8 }), ceil: pm(0xf4ecdc) });
const CHAND = [-8, 0, 8].map((x) => { const g = grp(HI, x, 6, -1); rod([0, 0, 0], [0, -1.1, 0], .03, 0xc8a040, g); const r = new THREE.Mesh(new THREE.TorusGeometry(.8, .06, 6, 20), pm(0xc8a040, { metalness: .5, roughness: .4 })); r.rotation.x = Math.PI / 2; r.position.y = -1.3; g.add(r); for (let k = 0; k < 8; k++) { const a = k / 8 * 6.283; const b = rb(.12, .2, .12, .05, 0, Math.cos(a) * .8, -1.15, Math.sin(a) * .8, g, false); b.material = em(0xffe0a0, 3); } halo(g, 0xffe0a0, 4, 0, -1.3, 0, .45); return g; });
const STAGE = grp(HI, 0, 0, -8.2); { rb(9, .6, 3.4, .05, 0x5a2a2a, 0, .3, 0, STAGE); bx(9.4, .12, 3.6, 0xc8a040, 0, .62, 0, STAGE); bx(9, 4, .2, 0x7a2a3a, 0, 2.6, -1.6, STAGE); const piano = grp(STAGE, 2.6, .6, -.4); rb(1.8, 1.3, .7, .04, 0x1a1414, 0, .65, 0, piano); bx(1.6, .06, .3, 0xf2efe6, 0, 1.0, .4, piano); const drum = grp(STAGE, -2.6, .6, -.3); cyl(.45, .45, .5, 0xe8e0d0, 0, .5, 0, 16, drum).rotation.x = Math.PI / 2; cyl(.32, .32, .25, 0xc8a040, .7, .7, 0, 12, drum); }
const CLOTH = pm(0xf8f6f0, { roughness: .8 });
function table(parent, x, z, r = .8) { const g = grp(parent, x, 0, z); cyl(r, r, .06, CLOTH, 0, 1.0, 0, 18, g); cyl(r + .02, r + .06, .5, CLOTH, 0, .76, 0, 18, g); cyl(.08, .1, .8, 0x3a2414, 0, .4, 0, 8, g); return g; }
const TABLES = [[-7, 3.2], [7, 4], [10, 1.6], [4.5, 6.6]].map(([x, z]) => table(HI, x, z));
for (const tb of TABLES) for (let k = 0; k < 2; k++) { const c = cyl(.12, .1, .2, 0xe8e0d0, (k - .5) * .5, 1.13, (k - .5) * .2, 8, tb); }
const DT = table(HI, 10.5, 7.8, .9); const CANDLE = grp(DT, 0, 1.03, 0); { cyl(.04, .04, .35, 0xf4f0e8, 0, .18, 0, 8, CANDLE); const fl = new THREE.Mesh(new THREE.ConeGeometry(.04, .12, 6), flameM); fl.position.y = .42; CANDLE.add(fl); halo(CANDLE, 0xffc070, .8, 0, .42, 0, .7); }
const BIL = grp(HI, -10.5, 0, -2.5); { rb(2.6, .3, 4.6, .06, 0x4a2a18, 0, .85, 0, BIL); bx(2.3, .04, 4.3, 0x2a6a3a, 0, 1.01, 0, BIL); for (const s of [-1, 1]) { bx(.16, .12, 4.5, 0x3a2010, s * 1.23, 1.06, 0, BIL); } for (const s of [-1, 1]) bx(2.6, .12, .16, 0x3a2010, 0, 1.06, s * 2.23, BIL); for (const [x, z] of [[-1.1, -2.1], [1.1, -2.1], [-1.1, 2.1], [1.1, 2.1]]) cyl(.12, .1, .85, 0x3a2010, x, .42, z, 8, BIL);
  for (let i = 0; i < 6; i++) { const b = new THREE.Mesh(GEO.ball ??= new THREE.SphereGeometry(.065, 10, 8), pm([0xf4f0e8, 0xd82a2a, 0xd82a2a, 0xd82a2a, 0xe8c840, 0xd82a2a][i], { roughness: .3 })); b.position.set((hash(i) - .5) * 1.6, 1.09, (hash(i * 3) - .5) * 3); BIL.add(b); } const sl = grp(BIL, 0, 3.4, 0); bx(.8, .2, 3.2, 0x2a4a3a, 0, 0, 0, sl); const sll = bx(.6, .05, 3.0, 0, 0, -.12, 0, sl, false); sll.material = em(0xfff0c8, 2); }
const DESKH = grp(HI, 11.5, 0, -6); { rb(1.2, 1.3, 4.2, .04, 0x5a3a22, 0, .65, 0, DESKH); bx(1.4, .1, 4.4, 0x3a2414, 0, 1.33, 0, DESKH); rb(.5, 3.2, 4, .04, 0x4a2e1a, 1.2, 1.6, 0, DESKH); for (let r = 0; r < 3; r++) for (let k = 0; k < 6; k++) bx(.1, .3, .4, 0x2a1a10, .95, 1.8 + r * .5, -1.5 + k * .6, DESKH); const bell = cyl(.08, .12, .1, 0xc8a040, -.2, 1.43, 1.3, 10, DESKH); }
const REG = sheet(DESKH, .9, .62, "register", -.15, 1.39, -.2, -Math.PI / 2);
const REGC = plane(.62, .1, new THREE.MeshStandardMaterial({ color: 0xf0e6cc, roughness: .9 }), 0, 0, 0, -Math.PI / 2, 0, DESKH); REGC.visible = false;
const PEN = grp(WORLD); rod([0, 0, 0], [0, .05, .3], .012, 0x1a1a1e, PEN); PEN.visible = false;
const STAIRH = grp(HI, -3, 0, 7.6);      // the grand stair climbs along -x by the south wall, open on the north side
for (let i = 0; i < 14; i++) rb(.62, .26 * (i + 1), 3.0, .03, 0x7a2a2a, -i * .55, .13 * (i + 1), 0, STAIRH);
rb(3.2, 3.64, 3.2, .03, 0x7a2a2a, -8.8, 1.82, 0, STAIRH); rod([0, 1.1, -1.55], [-7.2, 4.7, -1.55], .06, 0xc8a040, STAIRH, true); for (let i = 0; i < 14; i += 2) rod([-i * .55, .26 * (i + 1), -1.55], [-i * .55, .26 * (i + 1) + 1.0, -1.55], .03, 0xc8a040, STAIRH);
const LOUNGE = [[-4, 4.5, .6], [1.4, 5.8, -.4], [4, 4.6, -.7]].map(([x, z, r]) => chair(HI, x, z, r, 0x4a5a3a));
for (const x of [-14.95]) for (let k = 0; k < 4; k++) { plane(1.8, 3.4, new THREE.MeshBasicMaterial({ color: 0x24304a, fog: false }), x, 3.0, -7 + k * 4.5, 0, Math.PI / 2, HI); bx(.12, 3.6, .14, 0xe8dcc0, x + .05, 3.0, -7 + k * 4.5, HI); }

// ---------------------------------------------------------------- the station (x 4000): a platform under a canopy, a steam engine and carriages
const TX = 4000, STN = grp(WORLD, TX, 0, 0), STNPOST = [];   // STNPOST: the canopy posts, so a shot can clear one off the camera line
{ plane(400, 300, pm(0x4a4a44, { roughness: .95 }), 0, 0, 0, -Math.PI / 2, 0, STN).receiveShadow = true;
  bx(80, 1.1, 6, 0x8a8478, 0, .55, -4, STN); bx(80, .1, .3, 0xe8e0c8, 0, 1.12, -1.1, STN);
  for (const z of [1.2, 2.6]) bx(400, .14, .14, 0x8a8a8a, 0, .2, z, STN); for (let x = -200; x < 200; x += 1.2) bx(.3, .08, 2.4, 0x3a2a1e, x, .06, 1.9, STN, false);
  for (let x = -30; x <= 30; x += 6) STNPOST.push(rod([x, 1.1, -4.5], [x, 6, -4.5], .14, 0x2a3a2a, STN, true)); const cn = bx(64, .3, 7, 0x3a4a3a, 0, 6.2, -3.4, STN); cn.rotation.x = .08;
  bx(80, 7, .4, 0x7a4a3a, 0, 3.5, -7.2, STN); for (let x = -36; x < 36; x += 4) { const w = bx(1.6, 2, .1, 0, x, 3.2, -6.95, STN, false); w.material = WINM; } }
const TRAIN = grp(WORLD); { const C = 0x2a4a3a; const E = grp(TRAIN, 0, 0, 0);
  cyl(1.0, 1.0, 6, C, 0, 2.3, 1, 16, E).rotation.x = Math.PI / 2; rb(2.2, 2.6, 2.6, .06, C, 0, 2.6, -3.2, E); rb(2.4, .2, 2.8, .04, 0x1a1a1a, 0, 4.0, -3.2, E); cyl(.35, .3, 1.4, 0x1a1a1a, 0, 3.8, 3.2, 10, E); cyl(.4, .4, .3, 0xc8a040, 0, 3.4, 1.0, 10, E); cyl(1.02, 1.02, .4, 0x1a1a1a, 0, 2.3, 4.0, 16, E).rotation.x = Math.PI / 2;
  bx(2.2, .6, 8, 0x1a1a1a, 0, .9, 0, E); for (const z of [-2.6, -.6, 1.4, 3.2]) for (const s of [-1, 1]) cyl(.62, .62, .2, 0x8a1a1a, s * 1.0, .8, z, 16, E).rotation.z = Math.PI / 2;
  const lit = rb(.3, .3, .1, .05, 0, 0, 2.3, 4.25, E, false); lit.material = em(0xfff0c8, 3);
  for (let k = 0; k < 2; k++) { const c = grp(TRAIN, 0, 0, -10 - k * 10.5); rb(2.6, 2.8, 10, .1, 0x5a2a2a, 0, 2.5, 0, c); rb(2.7, .3, 10.1, .1, 0x2a2a2a, 0, 4.0, 0, c); for (let i = 0; i < 6; i++) for (const s of [-1, 1]) { const w = bx(.06, .9, 1.0, 0, s * 1.31, 2.8, -3.8 + i * 1.5, c, false); w.material = WINM; } for (const z of [-3.5, 3.5]) for (const s of [-1, 1]) cyl(.45, .45, .18, 0x1a1a1a, s * 1.0, .6, z, 12, c).rotation.z = Math.PI / 2; } }
TRAIN.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); TRAIN.visible = false;
const SMOKE = [0, 1, 2, 3, 4, 5, 6, 7].map(() => { const s = new THREE.Mesh(GEO.ico1 ??= new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ color: 0xd8d8dc, transparent: true, opacity: .55, roughness: 1, depthWrite: false })); s.frustumCulled = false; scene.add(s); s.visible = false; return s; });
function smoke(t, x, y, z, vx = 0) { SMOKE.forEach((s, i) => { const k = ((t * .45 + i / SMOKE.length) % 1); s.visible = true; s.position.set(x - vx * k * 6 + Math.sin(i) * k, y + k * 4.5, z - k * 3); s.scale.setScalar(.5 + k * 2.2); s.material.opacity = .55 * (1 - k); }); }

// ---------------------------------------------------------------- the desk (x 0, z -3000): the map of England, papers, cards, books
const DSK = deskB(WORLD, 0, -3000, 18, 11);
sheet(DSK, 9.4, 11.0 * .0 + 9.6, "engmap", -3.6, .012, 0, 0);
const LON0 = -6, LON1 = 2, LAT0 = 50, LAT1 = 55.2, MW = 9.4, MH = 9.6;
const exz = (lon, lat) => [-3.6 + ((lon - LON0) / (LON1 - LON0) - .5) * MW, ((LAT1 - lat) / (LAT1 - LAT0) - .5) * MH];
const P_SUN = exz(-.63, 51.39), P_NEW = exz(-.5, 51.235), P_GOD = exz(-.61, 51.19), P_LON = exz(-.12, 51.51), P_HAR = exz(-1.54, 53.99);
const R_CAR = routeB(DSK, [P_SUN, exz(-.58, 51.32), P_NEW], { c: 0xc82a24, w: .07, dash: .12 });
const R_NORTH = routeB(DSK, [P_LON, exz(-.6, 52.2), exz(-1.1, 53.0), P_HAR], { c: 0x2a4a8a, w: .07, dash: .2 });
const RINGM = (c, r = .22) => { const m = new THREE.Mesh(new THREE.RingGeometry(r, r + .06, 40), new THREE.MeshBasicMaterial({ color: c, transparent: true })); m.rotation.x = -Math.PI / 2; DSK.add(m); m.visible = false; return m; };
const RING_GOD = RINGM(0xc82a24, .16), RING_NEW = RINGM(0xc82a24, .16), RING_HAR = RINGM(0xc82a24, .3);
RING_GOD.position.set(P_GOD[0], .04, P_GOD[1]); RING_NEW.position.set(P_NEW[0], .04, P_NEW[1]); RING_HAR.position.set(P_HAR[0], .04, P_HAR[1]);
const TOYCAR = grp(DSK); { rb(.16, .1, .3, .03, CAR_C, 0, .06, 0, TOYCAR); } TOYCAR.visible = false;
const NEWS = sheet(DSK, 4.2, 5.4, "news", 4.6, .02, 0, .06, { cast: true });
const NEWS2 = sheet(DSK, 3.6, 4.6, "news28", 4.4, .03, -.2, -.05, { cast: true });
const LICB = sheet(DSK, 3.2, 2.2, "licenceB", 4.4, .03, 0, -.04, { cast: true });
const CARDS0 = [["card1", -5.2, -2.2, .06], ["card2", -.2, -2.4, -.04], ["card3", 4.8, -2.1, .05]].map(([k, x, z, r]) => sheet(DSK, 3.8, 2.7, k, x, .04, z, r, { cast: true })), CARDS = CARDS0; CARDS.forEach((c) => (c.userData.p0 = [c.position.clone(), c.rotation.z]));
const XM = plane(2.8, 2.0, lateM("xmark", { transparent: true, depthWrite: false }), 4.8, .06, -2.1, -Math.PI / 2, 0, DSK); XM.visible = false;
const REGP = sheet(DSK, 3.4, 2.4, "regpage", -1.0, .05, 2.4, -.05, { cast: true }); const REGRING = RINGM(0xc82a24, .5); REGRING.scale.set(2.2, 1, .7);
const AUTO = grp(DSK, 0, 0, 0); { rb(5.6, .3, 3.8, .04, 0x7a2a2a, 0, .15, 0, AUTO); for (const s of [-1, 1]) { const p = sheet(AUTO, 2.6, 3.5, s < 0 ? "autoL" : "autoR", s * 1.36, .32, 0, 0); p.rotation.x = -Math.PI / 2; p.rotation.y = s * -.06; } }
const STACKS = grp(DSK); for (let s = 0; s < 7; s++) { const x = -6 + s * 2.0, n = 5 + Math.floor(hash(s) * 8); for (let i = 0; i < n; i++) rb(1.3 + hash(s * 9 + i) * .4, .22, 1.8 + hash(s * 7 + i) * .3, .03, [0x7a2a2a, 0x2a4a6a, 0x3a5a3a, 0x8a6a2a, 0x5a3a5a, 0xc8a060, 0x2a2a3a][(s + i) % 7], x, .11 + i * .22, -.5 + hash(s + i) * .2, STACKS).rotation.y = (hash(s * 3 + i) - .5) * .3; }
const DECREE = sheet(DSK, 3.0, 3.8, "decree", -3.4, .03, .2, .05, { cast: true });
const RINGS = grp(DSK, -1.2, .06, 1.6); { const r = new THREE.Mesh(new THREE.TorusGeometry(.18, .045, 8, 20), pm(0xd8b04a, { metalness: .7, roughness: .3 })); r.rotation.x = Math.PI / 2; RINGS.add(r); }
const TYPEW2 = TYPEW.clone(); DSK.add(TYPEW2); TYPEW2.scale.setScalar(3.2); TYPEW2.position.set(3.6, 0, -.8);
const DSKSETS = [R_CAR, R_NORTH];
// ---------------------------------------------------------------- the police room (x -1000, z -3000) and the medium's room (x -1400, z -3000)
const QX = -1000, QZ = -3000, HQ = grp(WORLD, QX, 0, QZ);
roomB(HQ, 10, 8, 3.6, { floor: pm(0x6a5a4a, { roughness: .9 }), wall: pm(0xc8c4b0, { roughness: .9 }), ceil: pm(0xe8e4d8) });
{ rb(5, 3, .1, .02, 0xb89a6a, 0, 1.9, -3.93, HQ); sheet(HQ, 4.6, 2.7, "hqmap", 0, 1.9, -3.86, 0, { up: true });
  rb(2.6, .12, 1.3, .03, 0x5a3a22, 0, .95, -.6, HQ); for (const [x, z] of [[-1.15, -1.15], [1.15, -1.15], [-1.15, -.05], [1.15, -.05]]) bx(.12, .95, .12, 0x3a2414, x, .47, z, HQ);
  const ph = grp(HQ, .8, 1.01, -.5); rb(.4, .12, .3, .04, 0x1a1a1a, 0, .06, 0, ph); cyl(.04, .05, .4, 0x1a1a1a, 0, .3, -.05, 8, ph); rb(.3, .08, .08, .03, 0x1a1a1a, 0, .52, 0, ph);
  sheet(HQ, .5, .7, "telegram", -.6, 1.02, -.5, .2); const hl = grp(HQ, 0, 3.6, -.6); rod([0, 0, 0], [0, -.9, 0], .015, 0x2a2018, hl); const l = rb(.5, .25, .5, .1, 0, 0, -1.0, 0, hl, false); l.material = em(0xffe0a0, 1.8); }
const MX = -1400, MED = grp(WORLD, MX, 0, QZ);
roomB(MED, 8, 7, 3.2, { floor: pm(0x3a2a2a, { roughness: .9 }), wall: pm(0x3a2a3a, { roughness: .9 }), ceil: pm(0x2a2026) });
{ const tb = grp(MED, 0, 0, 0); cyl(1.0, 1.0, .08, 0x3a2414, 0, .95, 0, 20, tb); cyl(.1, .14, .95, 0x2a1a10, 0, .47, 0, 8, tb); const cl = cyl(1.05, 1.1, .3, 0x4a2a4a, 0, .82, 0, 20, tb);
  const cd = grp(tb, -.3, .99, .2); cyl(.05, .05, .3, 0xf4f0e8, 0, .15, 0, 8, cd); const fl = new THREE.Mesh(new THREE.ConeGeometry(.045, .12, 6), flameM); fl.position.y = .36; cd.add(fl); halo(cd, 0xffc070, 1.0, 0, .36, 0, .8);
  windowB(MED, 0, 1.8, -3.46, 0, 1.2, 1.2); for (const s of [-1, 1]) bx(.8, 2.8, .1, 0x5a1a2a, s * 1.1, 1.6, -3.4, MED); chair(MED, -1.4, .2, Math.PI / 2 + .3, 0x2a2a3a); chair(MED, 1.4, .2, -Math.PI / 2 - .3, 0x2a2a3a); }

const SETS = [HILL, POOL, STY, DRAW, HALLG, STUDY, BED, HOT, HI, STN, DSK, HQ, MED];

// ---------------------------------------------------------------- the canvas textures (made after the fonts load)
function TEXTURES(T) {
  const SERIF = (s) => `${s}px ISerif, serif`, TYPE = (s) => `700 ${s}px JBMono, monospace`, HAND = (s) => `italic ${s}px ISerif, serif`;
  const lines = (g, x0, y0, x1, n, dy, a = .5) => { g.fillStyle = `rgba(28,26,36,${a})`; for (let i = 0; i < n; i++) for (let x = x0; x < x1; x += 30 + hash(i * 7 + x) * 50) g.fillRect(x, y0 + i * dy, 18 + hash(x * 3 + i) * 34, 5); };
  const face = (g, x, y, r, o = {}) => { g.fillStyle = o.bg ?? "#3a3a3a"; g.fillRect(x - r * 1.5, y - r * 1.6, r * 3, r * 3.4); g.fillStyle = "#d8d0c0"; g.beginPath(); g.ellipse(x, y, r * .8, r, 0, 0, 7); g.fill();
    g.fillStyle = "#6a5040"; g.beginPath(); g.ellipse(x, y - r * .55, r * .9, r * .55, 0, Math.PI, 0); g.fill(); g.fillRect(x - r * .9, y - r * .6, r * .25, r * .9); g.fillRect(x + r * .65, y - r * .6, r * .25, r * .9);
    g.fillStyle = "#2a2420"; for (const s of [-1, 1]) { g.beginPath(); g.arc(x + s * r * .3, y - r * .05, r * .09, 0, 7); g.fill(); } g.fillRect(x - r * .2, y + r * .45, r * .4, r * .06); g.fillStyle = "#5a5a6a"; g.fillRect(x - r * 1.1, y + r * .95, r * 2.2, r * .7); };
  T.licence = paperTex("lic", 512, 352, (g, w, h) => { g.fillStyle = "#8a2a24"; g.fillRect(0, 0, w, 60); g.fillStyle = "#f4ead8"; g.font = FONT(800, 34); g.textAlign = "center"; g.fillText("DRIVING LICENCE", w / 2, 42); g.fillStyle = "#1c1a24"; g.font = HAND(36); g.fillText("Agatha M. C. Christie", w / 2, 160); lines(g, 60, 220, w - 60, 3, 36); }, { bg: "#e8dcc4" });
  T.licenceB = paperTex("licB", 1024, 704, (g, w, h) => { g.fillStyle = "#8a2a24"; g.fillRect(0, 0, w, 120); g.fillStyle = "#f4ead8"; g.font = FONT(800, 64); g.textAlign = "center"; g.fillText("DRIVING LICENCE", w / 2, 84);
    g.fillStyle = "#1c1a24"; g.font = SERIF(40); g.textAlign = "left"; g.fillText("Name of licensee", 70, 220); g.font = HAND(72); g.fillText("Agatha Mary Clarissa Christie", 70, 310); g.font = SERIF(40); g.fillText("Address", 70, 400); g.font = HAND(54); g.fillText("Styles, Sunningdale, Berks.", 70, 470);
    g.font = SERIF(40); g.fillText("Expires", 70, 560); g.font = HAND(54); g.fillText("(expired)", 250, 562); g.strokeStyle = "rgba(140,30,24,.75)"; g.lineWidth = 6; g.beginPath(); g.arc(w - 170, h - 150, 90, 0, 7); g.stroke(); g.font = FONT(800, 30); g.fillStyle = "rgba(140,30,24,.75)"; g.textAlign = "center"; g.fillText("SURREY", w - 170, h - 140); }, { bg: "#e8dcc4" });
  T.newsH = paperTex("newsH", 720, 500, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(54); g.fillText("THE EVENING GAZETTE", w / 2, 60); g.fillRect(30, 76, w - 60, 3); g.font = FONT(800, 56); g.fillText("NOVELIST STILL MISSING", w / 2, 150); face(g, 150, 300, 70); lines(g, 280, 220, w - 30, 8, 30, .45); }, { bg: "#e6dcc6" });
  T.news = paperTex("news", 720, 920, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(66); g.fillText("THE EVENING GAZETTE", w / 2, 92); g.fillRect(40, 116, w - 80, 4); g.font = SERIF(26); g.fillText("SATURDAY, DECEMBER 11, 1926", w / 2, 150);
    g.font = FONT(800, 74); g.fillText("MISSING", w / 2, 250); g.fillText("NOVELIST", w / 2, 330); g.font = SERIF(40); g.fillText("Have you seen this woman?", w / 2, 390); face(g, w / 2, 560, 110); g.font = FONT(800, 46); g.fillStyle = "#8a1a14"; g.fillText("£100 REWARD", w / 2, 790); lines(g, 60, 830, w - 60, 3, 28, .4); }, { bg: "#e6dcc6" });
  T.news28 = paperTex("news28", 720, 920, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(66); g.fillText("THE MORNING POST-BAG", w / 2, 92); g.fillRect(40, 116, w - 80, 4); g.font = SERIF(28); g.fillText("FEBRUARY 1928", w / 2, 152);
    g.font = FONT(800, 62); g.fillText("IN HER", w / 2, 250); g.fillText("OWN WORDS", w / 2, 322); g.font = SERIF(40); g.fillText("\u201cMy memory had gone\u201d", w / 2, 386); lines(g, 60, 440, w - 60, 14, 32, .45); }, { bg: "#e6dcc6" });
  T.letterS = paperTex("letterS", 340, 440, (g, w, h) => { g.fillStyle = "rgba(28,26,60,.75)"; g.font = HAND(30); g.fillText("Archie,", 30, 60); for (let i = 0; i < 9; i++) for (let x = 30; x < w - 40; x += 26 + hash(i * 5 + x) * 40) g.fillRect(x, 100 + i * 32, 14 + hash(x + i) * 22, 3); }, { bg: "#f4eee0" });
  T.mumphoto = paperTex("mum", 260, 340, (g, w, h) => { g.fillStyle = "#6a5a48"; g.fillRect(0, 0, w, h); const gr = g.createRadialGradient(w / 2, h / 2, 10, w / 2, h / 2, w * .7); gr.addColorStop(0, "#c8b8a0"); gr.addColorStop(1, "#4a3a2a"); g.fillStyle = gr; g.fillRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#e8dcc8"; g.beginPath(); g.ellipse(w / 2, 140, 52, 64, 0, 0, 7); g.fill(); g.fillStyle = "#5a4a40"; g.beginPath(); g.ellipse(w / 2, 100, 62, 40, 0, Math.PI, 0); g.fill(); g.fillStyle = "#3a2e28"; g.fillRect(w / 2 - 80, 210, 160, 130); }, { bg: "#6a5a48" });
  T.typepage = paperTex("typep", 420, 500, (g, w, h) => { g.fillStyle = "#1c1a24"; g.font = TYPE(22); g.fillText("CHAPTER ONE", 40, 60); for (let i = 0; i < 12; i++) for (let x = 40; x < w - 40; x += 20 + hash(i * 3 + x) * 30) g.fillRect(x, 100 + i * 30, 12 + hash(x * i) * 18, 4); });
  T.manus = paperTex("manus", 400, 530, (g, w, h) => { lines(g, 30, 60, w - 30, 14, 32, .5); });
  T.register = paperTex("reg", 900, 620, (g, w, h) => { g.strokeStyle = "rgba(60,90,140,.4)"; g.lineWidth = 2; for (let y = 120; y < h; y += 70) { g.beginPath(); g.moveTo(20, y); g.lineTo(w - 20, y); g.stroke(); } g.fillStyle = "#8a1a14"; g.fillRect(0, 76, w, 3);
    g.fillStyle = "#1c1a24"; g.font = SERIF(34); g.fillText("Date", 30, 60); g.fillText("Name", 170, 60); g.fillText("Address", 560, 60);
    const rows = [["Dec 2", "Mr & Mrs J. Pettelson", "Leeds"], ["Dec 3", "Miss D. Corbett", "York"], ["Dec 3", "Mr H. W. Liddell", "Bradford"], ["Dec 4", "Mrs Teresa Neele", "Capetown S.A."], ["Dec 5", "Mr & Mrs R. Abel", "Hull"]];
    g.font = HAND(40); rows.forEach(([d, n, a], i) => { g.fillStyle = i === 3 ? "#14122a" : "rgba(28,26,36,.62)"; g.fillText(d, 30, 160 + i * 70); g.fillText(n, 170, 160 + i * 70); g.fillText(a, 560, 160 + i * 70); }); }, { bg: "#efe7d4" });
  T.regpage = T.register;
  T.card1 = paperTex("card1", 720, 512, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = FONT(800, 80); g.fillText("A FUGUE STATE?", w / 2, 220); g.font = SERIF(44); g.fillText("grief, stress, a mind in flight", w / 2, 320); });
  T.card2 = paperTex("card2", 720, 512, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = FONT(800, 80); g.fillText("A PLAN?", w / 2, 220); g.font = SERIF(44); g.fillText("to shame her husband", w / 2, 320); });
  T.card3 = paperTex("card3", 720, 512, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = FONT(800, 80); g.fillText("A STUNT?", w / 2, 220); g.font = SERIF(44); g.fillText("for publicity", w / 2, 320); });
  T.xmark = pix(512, 400, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = "rgba(200,30,24,.92)"; g.lineCap = "round"; g.lineWidth = 46; g.beginPath(); g.moveTo(70, 60); g.lineTo(w - 70, h - 60); g.moveTo(w - 70, 60); g.lineTo(70, h - 60); g.stroke(); });
  T.autoL = paperTex("autoL", 520, 700, (g, w, h) => { g.fillStyle = "#1c1a24"; g.font = SERIF(34); g.fillText("CHAPTER NINE", 40, 70); lines(g, 40, 120, w - 40, 7, 34, .5); g.font = SERIF(28); g.fillStyle = "rgba(28,26,36,.55)"; g.fillText("1926", 40, 420); lines(g, 40, 600, w - 40, 3, 34, .5); }, { bg: "#f2ead8" });
  T.autoR = paperTex("autoR", 520, 700, (g, w, h) => { lines(g, 40, 70, w - 40, 3, 34, .5); g.font = SERIF(28); g.fillStyle = "rgba(28,26,36,.55)"; g.fillText("1928", 40, 520); lines(g, 40, 560, w - 40, 4, 34, .5); }, { bg: "#f2ead8" });
  T.decree = paperTex("decree", 600, 760, (g, w, h) => { g.fillStyle = "#1c1a24"; g.textAlign = "center"; g.font = SERIF(50); g.fillText("DECREE ABSOLUTE", w / 2, 110); g.fillRect(80, 134, w - 160, 3); g.font = SERIF(32); g.fillText("October 1928", w / 2, 190); g.font = HAND(36); g.fillText("Christie  v.  Christie", w / 2, 280); lines(g, 60, 340, w - 60, 9, 34, .4);
    g.strokeStyle = "rgba(140,30,24,.75)"; g.lineWidth = 5; g.beginPath(); g.arc(w - 120, h - 110, 60, 0, 7); g.stroke(); }, { bg: "#ece2cc" });
  T.hqmap = paperTex("hqmap", 920, 540, (g, w, h) => { g.fillStyle = "#c8d8b0"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(60,80,40,.4)"; g.lineWidth = 2; for (let k = 0; k < 14; k++) { g.beginPath(); g.ellipse(w * (.2 + hash(k) * .6), h * (.2 + hash(k * 3) * .6), 40 + hash(k * 5) * 90, 25 + hash(k * 7) * 50, hash(k) * 3, 0, 7); g.stroke(); }
    g.strokeStyle = "#8a6a4a"; g.lineWidth = 6; g.beginPath(); g.moveTo(0, h * .45); g.bezierCurveTo(w * .3, h * .3, w * .6, h * .6, w, h * .4); g.stroke(); g.fillStyle = "#1c1a18"; g.font = FONT(800, 30); g.fillText("NEWLANDS CORNER", w * .4, h * .38); g.fillText("SILENT POOL", w * .7, h * .62); g.fillText("GUILDFORD", w * .1, h * .7);
    for (let k = 0; k < 16; k++) { g.fillStyle = k % 3 ? "#d82a24" : "#2a4ad8"; g.beginPath(); g.arc(w * (.25 + hash(k * 11) * .55), h * (.25 + hash(k * 13) * .5), 9, 0, 7); g.fill(); } });
  T.telegram = paperTex("tel", 360, 500, (g, w, h) => { g.fillStyle = "#1c1a24"; g.font = FONT(800, 30); g.fillText("TELEGRAM", 30, 50); g.font = TYPE(20); ["HOME OFFICE URGES", "RENEWED EFFORTS", "REPORT DAILY STOP"].forEach((s, i) => g.fillText(s, 30, 120 + i * 40)); }, { bg: "#e8d8b0" });
  // ---- England and Wales, 6 W to 2 E, 50 N to 55.2 N
  T.engmap = paperTex("engmap", 1200, 1226, (g, w, h) => {
    const X = (lon) => (lon - LON0) / (LON1 - LON0) * w, Y = (lat) => (LAT1 - lat) / (LAT1 - LAT0) * h;
    g.fillStyle = "#a8c8d4"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(40,70,90,.15)"; g.lineWidth = 2; for (let lo = -6; lo <= 2; lo++) { g.beginPath(); g.moveTo(X(lo), 0); g.lineTo(X(lo), h); g.stroke(); } for (let la = 50; la <= 55; la++) { g.beginPath(); g.moveTo(0, Y(la)); g.lineTo(w, Y(la)); g.stroke(); }
    g.fillStyle = "#e6dcb8"; g.strokeStyle = "#6a5030"; g.lineWidth = 4; g.lineJoin = "round";
    const P = [[-5.7, 50.06], [-5.0, 50.0], [-4.1, 50.35], [-3.5, 50.25], [-3.3, 50.65], [-2.45, 50.6], [-1.8, 50.7], [-1.3, 50.78], [-.8, 50.77], [-.1, 50.8], [.6, 50.85], [1.0, 51.0], [1.4, 51.15], [1.44, 51.38], [.9, 51.45], [.6, 51.55], [.9, 51.75], [1.25, 51.85], [1.6, 52.1], [1.75, 52.5], [1.65, 52.75], [1.3, 52.95], [.6, 52.97], [.2, 52.8], [.35, 53.15], [.15, 53.5], [-.1, 53.6], [-.2, 54.1], [-.6, 54.5], [-1.15, 54.65], [-1.45, 55.05], [-1.6, 55.4], [-1.9, 55.6], [-2.1, 55.8], [-2.6, 56], [-4.5, 56], [-5.2, 55.4], [-4.9, 55.0], [-4.86, 54.63], [-4.4, 54.75], [-3.6, 54.9], [-3.3, 54.95], [-3.65, 54.5], [-3.2, 54.1], [-2.85, 54.08], [-3.05, 53.85], [-3.0, 53.4], [-3.6, 53.3], [-4.3, 53.4], [-4.6, 53.2], [-4.4, 52.95], [-4.75, 52.8], [-4.1, 52.6], [-4.15, 52.3], [-4.6, 52.1], [-5.3, 51.88], [-5.0, 51.7], [-4.3, 51.65], [-3.95, 51.6], [-3.17, 51.42], [-2.7, 51.55], [-2.95, 51.25], [-3.6, 51.2], [-4.2, 51.1], [-4.6, 50.95], [-5.2, 50.4]];
    g.beginPath(); P.forEach(([lo, la], i) => (i ? g.lineTo(X(lo), Y(la)) : g.moveTo(X(lo), Y(la)))); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = "#1c1a18"; g.textAlign = "center"; const lab = (s, lo, la, sz = 30) => { g.font = FONT(800, sz); g.fillText(s, X(lo), Y(la)); };
    const dot = (lo, la, c = "#1c1a18", r = 9) => { g.fillStyle = c; g.beginPath(); g.arc(X(lo), Y(la), r, 0, 7); g.fill(); };
    dot(-.12, 51.51); lab("LONDON", .55, 51.62, 28); dot(-1.54, 53.99, "#8a1a14", 11); lab("HARROGATE", -1.6, 54.16, 30); dot(-.63, 51.39, "#1c1a18", 7); lab("SUNNINGDALE", -1.55, 51.42, 22);
    dot(-.5, 51.235, "#8a1a14", 7); lab("NEWLANDS CORNER", .55, 51.2, 22); dot(-.61, 51.19, "#1c1a18", 6); lab("GODALMING", -1.45, 51.12, 22); dot(-1.08, 53.96); lab("YORK", -.6, 53.92, 22); dot(-1.55, 53.8); lab("LEEDS", -2.05, 53.75, 22);
    g.fillStyle = "#2a5a6a"; g.font = FONT(800, 44); g.fillText("ENGLAND", X(-1.6), Y(52.6)); g.font = FONT(800, 30); g.fillText("WALES", X(-3.6), Y(52.3));
    g.fillStyle = "rgba(239,231,212,.92)"; g.fillRect(40, h - 140, 460, 100); g.strokeStyle = "#1c1a18"; g.lineWidth = 3; g.strokeRect(40, h - 140, 460, 100); g.fillStyle = "#1c1a18"; g.font = SERIF(48); g.fillText("December 1926", 270, h - 72);
  });
}
const REGCOVER = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshStandardMaterial({ color: 0xeee6d2, roughness: .9 })); REG.add(REGCOVER); REGCOVER.visible = false;
function regReveal(k) {          // the hotel register: the name line "Mrs Teresa Neele" written from left to right (k 0..1)
  const xl = -.45 + .9 * 165 / 900, xr = -.45 + .9 * 880 / 900, y = .31 - .62 * 363 / 620, xa = lerp(xl, xr, clamp(k));
  REGCOVER.visible = k < 1; REGCOVER.position.set((xa + xr) / 2, y, .003); REGCOVER.scale.set(Math.max(.001, xr - xa), .058, 1);
  REG.updateMatrixWorld(true); return REG.localToWorld(PV.set(xa, y, .01)).toArray();
}

// ---------------------------------------------------------------- looks
Object.assign(LOOKS, {
  dawn: { fog: [0xb4bcc4, 6, 95], sky: [0x7a8694, 0xbcc2c8, 0xc4c8cc], hemi: [0xdce2e8, 0x4a5046, 1.25], sun: [0xf4e4d0, 1.0, [-.5, .35, .6]], g: { uSat: .72, uCool: .08, uVig: .34, uGrain: .04 }, bloom: .35 },
  grey: { fog: [0xa8b0b6, 20, 200], sky: [0x6a747e, 0xaab2b8, 0xb4bac0], hemi: [0xe4e8ec, 0x4a5046, 1.35], sun: [0xf0ece4, 1.3, [-.4, .6, .5]], g: { uSat: .76, uCool: .06, uVig: .3, uGrain: .035 }, bloom: .3 },
  dusk: { fog: [0x6a6478, 14, 150], sky: [0x232a48, 0xb07a74, 0x8a7480], hemi: [0xd8c0c0, 0x2a2a38, 1.0], sun: [0xffa070, 1.3, [-.9, .14, .35]], g: { uSat: .9, uWarm: .06, uVig: .4, uGrain: .035 }, bloom: .45, bth: .7 },
  night: { fog: [0x1c2434, 6, 60], sky: [0x070a14, 0x161e2e, 0x1c2434], hemi: [0x7a8ab0, 0x0c0e14, 1.0], sun: [0xa8bcd8, .7, [.4, .6, -.5]], g: { uSat: .72, uCool: .14, uVig: .48, uGrain: .05 }, bloom: .6, bth: .55, stars: .25 },
  home: { fog: [0x2a2018, 16, 46], sky: null, hemi: [0xffe8cc, 0x4a3a2a, .95], sun: [0xe0e8f4, .8, [-.3, .6, .8]], g: { uSat: .92, uWarm: .07, uVig: .38, uGrain: .035 }, bloom: .4, bth: .7 },
  homeN: { fog: [0x140e0a, 12, 40], sky: null, hemi: [0xffd8b0, 0x2a1a14, .62], sun: [0x8a9ab8, .25, [0, .5, -1]], g: { uSat: .9, uWarm: .1, uVig: .46, uGrain: .04 }, bloom: .5, bth: .62 },
  hotel: { fog: [0x3a2a1a, 20, 70], sky: null, hemi: [0xffe8c8, 0x5a4030, 1.15], sun: [0xffe0b0, .9, [.3, .8, .4]], g: { uSat: .98, uWarm: .1, uVig: .36, uGrain: .03 }, bloom: .5, bth: .68 },
  hotelX: { fog: [0x4a4a5a, 18, 160], sky: [0x141a2c, 0x5a5a72, 0x6a6a7a], hemi: [0xa8b0d0, 0x2a2a34, .95], sun: [0xc8d0e8, .6, [-.4, .6, .5]], g: { uSat: .84, uCool: .06, uVig: .42, uGrain: .04 }, bloom: .55, bth: .62 },
  station: { fog: [0x9aa0a8, 16, 140], sky: [0x6a727c, 0xa4aab0, 0xb0b4b8], hemi: [0xe4e8ec, 0x4a4a46, 1.3], sun: [0xf0ece4, 1.1, [-.5, .6, .5]], g: { uSat: .74, uCool: .06, uVig: .32, uGrain: .04 }, bloom: .35 },
  desk: { fog: [0x0a0806, 14, 60], sky: null, hemi: [0x8a7058, 0x140e0a, .5], sun: [0xffe0b8, .9, [-.3, 1, .4]], g: { uSat: .9, uWarm: .14, uVig: .5, uGrain: .04 }, bloom: .4 },
  hq: { fog: [0x2a2a26, 16, 50], sky: null, hemi: [0xf0ecdc, 0x4a4a3a, 1.05], sun: [0xe8ecf0, .7, [-.3, .6, .8]], g: { uSat: .82, uVig: .38, uGrain: .04 }, bloom: .4 },
  seance: { fog: [0x0a0608, 8, 30], sky: null, hemi: [0x8a6a7a, 0x0a0608, .38], sun: [0x6a7a9a, .15, [0, .5, -1]], g: { uSat: .86, uWarm: .1, uVig: .55, uGrain: .05 }, bloom: .6, bth: .55 },
  dream: { fog: [0x2a3448, 5, 40], sky: [0x10142a, 0x2a3448, 0x2a3448], hemi: [0xa8b8e0, 0x1a1a2a, 1.15], sun: [0xc8c0f0, .8, [.3, .6, .6]], g: { uSat: .7, uCool: .12, uVig: .5, uGrain: .05, uCA: .002 }, bloom: .7, bth: .5 },
});
const lk = (k, o) => look({ ...LOOKS[k], ...o });

// ---------------------------------------------------------------- per-shot reset and helpers
function RESET() {
  baseReset();
  SETS.forEach((s) => (s.visible = false)); hideCrowd(); CAR.visible = PLANE.visible = TRAIN.visible = false; DOGS.forEach((D) => (D.g.visible = false));
  MIST.forEach((m) => (m.visible = false)); SMOKE.forEach((s) => (s.visible = false));
  [GLOVE, BANJO, CUE, PAPER, NOTE, NBOOK, SUITC, STETH, PHOTO, PEN, TOYCAR].forEach((o) => (o.visible = false)); LEASH.visible = false; CAMS.forEach((c) => { c.visible = false; c.userData.fl.material.opacity = 0; });
  DSKSETS.forEach((r) => r.show(0)); [RING_GOD, RING_NEW, RING_HAR, XM, REGRING].forEach((o) => (o.visible = false));
  [NEWS, NEWS2, LICB, DECREE, REGP, AUTO, STACKS, RINGS, TYPEW2, ...CARDS].forEach((o) => (o.visible = false));
  REGCOVER.visible = false; CARDS.forEach((c) => { c.position.copy(c.userData.p0[0]); c.rotation.z = c.userData.p0[1]; }); swing(HDOOR, 0); STY.userData.door.material.emissiveIntensity = 0; WINM.emissiveIntensity = 1.6;
  SHADOW_EXT = 14; grade.uniforms.uFlash.value = 0; skyU.uGlow.value = 0; skyU.uStars.value = 0; moonG.visible = false; headL.angle = .45;
}
function moonAt(dir, s = 12) { moonG.visible = true; RV.set(...dir).normalize(); moonG.position.copy(camera.position).addScaledVector(RV, 400); moonG.lookAt(camera.position); moonG.scale.setScalar(s); }
function hill(k, o = {}) { use(HILL); o.look ? look(o.look) : look(k); SHADOW_EXT = o.shadow ?? 30; GY = HG; if (LOOKS[k].stars) skyU.uStars.value = LOOKS[k].stars; }
function hillMist(o = {}) { mist(o.x ?? 3, o.z ?? 10, o.y ?? -1, { gy: HG, r: o.r ?? 45, s: o.s ?? 26, k: (o.k ?? .45) * .75, c: o.c ?? scene.fog.color.getHex(), n: o.n, dy: o.dy ?? 3 }); }
const hlp = (x, y, z) => [x, y, z];
const dr = (x, y, z) => [SX0 + x, y, IZ + z], hl = (x, y, z) => [SX0 + 20 + x, y, IZ + z], stu = (x, y, z) => [SX0 + 40 + x, y, IZ + z], bd = (x, y, z) => [SX0 + 60 + x, y, IZ + z];
const hi = (x, y, z) => [HX + x, y, IZ + z], ho = (x, y, z) => [HX + x, y, z], st = (x, y, z) => [TX + x, y, z], dk = (x, y, z) => [x, y, -3000 + z], hq = (x, y, z) => [QX + x, y, QZ + z], md = (x, y, z) => [MX + x, y, QZ + z], sty = (x, y, z) => [SX0 + x, y, z];
function deskLight(x, z, k = 1) { look("desk"); lamp.position.set(x + 2.5, 9, z + 3); lamp.target.position.set(x, 0, z); lamp.color.set(0xffd8a8); lamp.angle = .6; lamp.penumbra = .7; lamp.distance = 30; lamp.decay = 1; lamp.intensity = 34 * k; }
function deskSet(x = 0, z = 0) { use(DSK); deskLight(x, z); SHADOW_EXT = 10; }
function drawSet(k = "home") { use(DRAW); look(k); SHADOW_EXT = 8; flicker(NOW); pl(PL[0], ...dr(0, .8, -3.2), (k === "homeN" ? 6 : 3) * flick(NOW, 2, .12), 0xff9a50, 9); pl(PL[1], ...dr(-4.2, 1.6, -2.6), k === "homeN" ? 3 : 1.5, 0xffc070, 7); }
function hotelSet() { use(HI); look("hotel"); SHADOW_EXT = 14; pl(PL[0], ...hi(0, 4.4, -1), 8, 0xffd8a0, 18); pl(PL[1], ...hi(-8, 4.4, -1), 5, 0xffd8a0, 14); }
function walkB2(F, pts, k, t, o = {}) { walkTo(F, pts, k, t, o); }
function couple(A, B, x, z, t, ph = 0) {     // a slow foxtrot: two dancers turning around their middle
  const a = t * .7 + ph, r = .48, cx = x + Math.sin(t * .4 + ph) * .6, cz = z + Math.cos(t * .33 + ph) * .4;
  const ax = cx + Math.sin(a) * r, az = cz + Math.cos(a) * r, bx2 = cx - Math.sin(a) * r, bz = cz - Math.cos(a) * r;
  const step = Math.sin(t * 5 + ph) * .25;
  applyB(A, poseB({ x: ax, z: az, ry: face(ax, az, bx2, bz), a: [[1.0, .3], [1.5, -.2]], l: [step, -step], y: Math.abs(Math.sin(t * 5 + ph)) * .02 }));
  applyB(B, poseB({ x: bx2, z: bz, ry: face(bx2, bz, ax, az), a: [[1.5, -.2], [1.0, .3]], l: [-step, step], y: Math.abs(Math.sin(t * 5 + ph)) * .02 }));
  showB(A, true); showB(B, true);
}
function drawBand(t, o = {}) {             // the hotel band on its stage: the banjo (Tappin), the piano, the drum
  const sx = HX, sz = IZ - 8.2, top = .62;
  showB(TAPPIN, true); standB(TAPPIN, sx - .2, sz - .2, o.tapRy ?? 0, t, { y: top, abs: true, a: [[1.1 + Math.sin(t * 14) * .08, .35], [1.0, -.25]], hy: o.tapHy ?? 0, hp: o.tapHp ?? 0 });
  faceB(TAPPIN, o.tapFace ?? { e: "open", m: "smile" }); holdIn(TAPPIN, BANJO, { arm: 0, y: -.62, z: .32, rz: -.9, ry: 0, rx: 0 }); BANJO.rotation.set(0, (o.tapRy ?? 0), -.9, "YXZ");
  TAPPIN.base.updateMatrixWorld(true); TAPPIN.torso.localToWorld(PV.set(.05, .45, .42)); BANJO.position.copy(PV);
  showB(BAND[1], true); sitB(BAND[1], sx + 2.6, sz + .5, Math.PI, top + .55, { a: [[1.3 + Math.sin(t * 9) * .1, .1], [1.3 + Math.cos(t * 9) * .1, .1]], hp: .1 }); faceB(BAND[1], { e: "open", m: "smile" });
  showB(BAND[2], true); sitB(BAND[2], sx - 2.6, sz + .9, Math.PI * 0, top + .55, { a: [[1.0 + Math.max(0, Math.sin(t * 8)) * .4, .2], [1.0 + Math.max(0, Math.cos(t * 8)) * .4, .2]] }); faceB(BAND[2], { e: "happy", m: "smile" });
}
const sitIn = (F, x, z, ry, seat, o = {}) => { showB(F, true); sitB(F, x, z, ry, seat, o); };
function sitAt(F) { CAR.updateMatrixWorld(true); const p = CW(-.42, 1.85, -.05); sitB(F, p[0], p[2], CAR.rotation.y, p[1], { a: [[1.2, .1], [1.2, .1]] }); }

// ---------------------------------------------------------------- the crowd: hundreds of far-off searchers (instanced bodies, heads and hats)
const CRN = 420, CRB = new THREE.InstancedMesh(rbg(.9, 1.5, .5, .12), new THREE.MeshStandardMaterial({ roughness: .9 }), CRN), CRH = new THREE.InstancedMesh(rbg(.6, .58, .55, .14), new THREE.MeshStandardMaterial({ roughness: .8 }), CRN), CRT = new THREE.InstancedMesh(rbg(.78, .22, .74, .06), new THREE.MeshStandardMaterial({ roughness: .9 }), CRN);
const CRC = [0x6a5a4a, 0x4a5a6a, 0x7a4a3a, 0x5a6a4a, 0x8a7a5a, 0x3a4a5a, 0x1c2438, 0x6a6a5a, 0x4a4a4a, 0x8a6a4a];
for (let i = 0; i < CRN; i++) { CRB.setColorAt(i, new THREE.Color(CRC[i % CRC.length])); CRH.setColorAt(i, new THREE.Color(SKIN[i % 6])); CRT.setColorAt(i, new THREE.Color([0x3a3630, 0x2a2a30, 0x5a4a3a, 0x1c2438][i % 4])); }
[CRB, CRH, CRT].forEach((m) => { m.castShadow = true; m.frustumCulled = false; m.visible = false; scene.add(m); });
function crowd(list, t) {          // list: [[x, z, ry, walking 0..1, y?], ...] in world coordinates
  const n = Math.min(CRN, list.length); [CRB, CRH, CRT].forEach((m) => { m.count = n; m.visible = n > 0; });
  for (let i = 0; i < n; i++) { const [x, z, ry, w, y0] = list[i], y = (y0 ?? GY(x, z)) + Math.abs(Math.sin(t * 8 + i * 1.7)) * .06 * (w ?? 0); Q.setFromAxisAngle(UPV, ry);
    M4.compose(PP.set(x, y + 1.05, z), Q, SC.set(1, 1, 1)); CRB.setMatrixAt(i, M4); M4.compose(PP.set(x, y + 2.1, z), Q, SC.set(1, 1, 1)); CRH.setMatrixAt(i, M4); M4.compose(PP.set(x, y + 2.46, z), Q, SC.set(1, 1, 1)); CRT.setMatrixAt(i, M4); }
  [CRB, CRH, CRT].forEach((m) => (m.instanceMatrix.needsUpdate = true));
}
function searchLines(t, o = {}) {   // long lines of searchers walking across the downs (+z toward the slope)
  const L = []; const rows = o.rows ?? 5, per = o.per ?? 70, z0 = o.z0 ?? -60, sp = o.sp ?? 2.2, v = o.v ?? .9;
  for (let r = 0; r < rows; r++) for (let i = 0; i < per; i++) { const x = (i - per / 2) * sp + (hash(r * 91 + i) - .5) * 1.2 + (o.x ?? 0), z = z0 - r * 9 + t * v + (hash(i * 7 + r) - .5) * 1.4; if (o.skip && o.skip(x, z)) continue; L.push([x, z, (hash(i + r * 3) - .5) * .4, 1]); }
  crowd(L, t);
}
function stillCrowd(cx, cz, n, R, t, o = {}) { const L = []; for (let i = 0; i < n; i++) { const a = hash(i * 3.1) * 6.283, r = R * Math.sqrt(hash(i * 1.7)); const x = cx + Math.cos(a) * r * (o.sx ?? 1), z = cz + Math.sin(a) * r * (o.sz ?? 1); if (o.skip && o.skip(x, z)) continue; L.push([x, z, o.ry ?? face(x, z, o.fx ?? cx, o.fz ?? cz) + (hash(i) - .5) * .6, 0, o.y]); } crowd(L, t); }
function hideCrowd() { [CRB, CRH, CRT].forEach((m) => (m.visible = false)); }

// ---------------------------------------------------------------- camera helper: a dolly that keeps a point at a screen position
function fd(A, B, u, d, t, o = {}) { const k = (o.e ?? sm)(clamp(u / d)); frame(mix3(A[0], B[0], k), mix3(A[1], B[1], k), lerp(A[2], B[2], k), t, o.sh ?? 0, lerp(o.sx ?? 0, o.sx2 ?? o.sx ?? 0, k), lerp(o.sy ?? 0, o.sy2 ?? o.sy ?? 0, k)); }
const P0 = (o) => (PORT ? o.p ?? o.w : o.w);
function fro(F, dist, yawDeg, dy = 0) { const f = at(F), a = F.base.rotation.y + yawDeg * D2R; return [f[0] + Math.sin(a) * dist, f[1] + dy, f[2] + Math.cos(a) * dist]; }
const up = (p, dy) => [p[0], p[1] + dy, p[2]];

// ---------------------------------------------------------------- the shots
const SHOTS = {
  // ======== cold open: Newlands Corner, Saturday morning
  o_hill(u, d, t) {
    hill("dawn"); carParked(); carHeadLights(.8); sunGlow([-.5, .15, .7], 0xf4d8b8, .5);
    fd(F2([[-9, 8, -9], [3, -3.2, 8.6], 40], [[-7, 9, -10], [3, -3.2, 8.6], 56]), F2([[-4, 4.6, -2.5], [3, -3.4, 8.6], 34], [[-3, 5, -3], [3, -3.4, 8.6], 50]), u, d, t, { sx: F2(-.1, 0), sy: F2(-.1, -.12) });
    hillMist({ k: .5, r: 40, s: 26, near: 9 });
  },
  o_lights(u, d, t) {
    hill("dawn"); carParked(); carHeadLights(1); sunGlow([-.5, .15, .7], 0xf4d8b8, .4);
    const h = CW(0, 1.42, 2.3);
    fd([[h[0] + F2(5.0, 4.0), h[1] + 1.0, h[2] + 2.4], h, F2(34, 50)], [[h[0] + F2(4.0, 3.2), h[1] + .8, h[2] + 1.9], h, F2(30, 46)], u, d, t, { sx: F2(-.15, 0), sy: F2(-.05, -.05) });
    hillMist({ k: .42, r: 30, s: 20, near: 8 });
  },
  o_inside(u, d, t) {
    hill("dawn"); carParked(); carHeadLights(.8); sunGlow([-.5, .15, .7], 0xf4d8b8, .4);
    fd([CW(1.9, 4.4, -2.8), CW(0, 1.9, -.4), F2(40, 56)], [CW(1.3, 3.7, -1.8), CW(0, 1.9, -.2), F2(36, 52)], u, d, t, { sx: F2(-.15, 0), sy: F2(0, -.05) });
    const c = CW(.2, 3.4, -1.2); pl(PL[2], ...c, 3.0, 0xe8eef4, 7);
    hillMist({ k: .35, r: 30, near: 8 });
  },
  o_licence(u, d, t) {
    deskSet(4.4, 0); LICB.visible = true;
    fd([dk(4.4, 6.2, 2.6), dk(4.4, 0, 0), F2(36, 56)], [dk(4.3, 4.4, 1.3), dk(4.3, 0, .1), F2(34, 52)], u, d, t, { sx: F2(-.12, 0), sy: F2(0, -.05) });
  },
  o_missing(u, d, t) {
    hill("night"); skyU.uStars.value = .2; moonAt([.4, .3, -.6], 10); hemi.intensity = 1.5;
    const k = clamp(u / d); showB(AGC, true); const p = walkTo(AGC, [[-1, -14], [-3, -22]], k * .7, t, {}); faceB(AGC, { e: "open", b: "worry", m: "flat" });
    const tg = [p.x, HG(p.x, p.z) + 1.4, p.z];
    fd([[p.x + 2.4, tg[1] + 1.0, p.z + 5.4], tg, F2(36, 52)], [[p.x + 2.0, tg[1] + 1.2, p.z + 6.6], tg, F2(34, 50)], u, d, t, { sx: F2(-.2, 0), sy: F2(-.05, -.1) });
    scene.fog.near = lerp(5, 2, k); scene.fog.far = lerp(34, 20, k);
    pl(PL[2], p.x + 1.4, tg[1] + 1.5, p.z + 2.5, 6, 0xaabbe0, 8); pl(PL[1], p.x - 1, tg[1] + 1, p.z - 2, 4, 0x8aa0d0, 6);
    hillMist({ x: p.x, z: p.z - 6, k: .5, r: 18, s: 16, near: 5 });
  },
  o_search(u, d, t) {
    hill("grey"); sunGlow([-.4, .2, .6], 0xe8e0d8, .3);
    searchLines(u, { rows: 4, per: 60, z0: -26, v: 1.0 });
    for (let i = 0; i < 3; i++) { const F = POL[i]; showB(F, true); walkTo(F, [[-3 + i * 2.6, -20.5], [-3 + i * 2.6, -16]], clamp(u / d), t, {}); faceB(F, { e: "open", b: "n", m: "flat" }); }
    fd([[3, 2.6, -9], [0, .6, -24], F2(44, 62)], [[2.4, 3.6, -10.5], [0, .4, -26], F2(46, 64)], u, d, t, { sy: F2(-.05, -.08) });
    hillMist({ x: 0, z: -40, k: .38, r: 40, s: 30 });
  },
  o_register(u, d, t) {
    hotelSet(); const k = clamp(u / d * 1.3 - .1);
    const pp = regReveal(k); PEN.visible = true; PEN.position.set(pp[0] - .02, pp[1] + .01, pp[2] + .02); PEN.rotation.set(-.6, -.3, .2);
    const r = REG.localToWorld(PV.set(.05, -.05, 0)).toArray();
    const q = REG.localToWorld(PV.set(-.45 + .9 * 430 / 900, .31 - .62 * 363 / 620, 0)).toArray(); fd([[q[0] - .55, q[1] + 1.0, q[2] + .12], q, F2(32, 48)], [[q[0] - .42, q[1] + .78, q[2] + .08], q, F2(30, 46)], u, d, t, { sx: F2(-.1, 0), sy: F2(0, -.05) });
    pl(PL[2], r[0] - .4, r[1] + 1.4, r[2] + .6, 1.0, 0xffe0b0, 5); hemi.intensity = .9;
  },
  title(u, d, t) {
    hill("dusk"); carParked({ lights: 1 }); carHeadLights(1); sunGlow([-.9, .12, .3], 0xffa070, .8);
    fd([[-22, 13, -24], [3, -3, 8], F2(40, 60)], [[-27, 17, -31], [3, -3, 7], F2(42, 62)], u, d, t, { sy: F2(-.5, -.45) });
    hillMist({ k: .4, r: 60, s: 36, near: 12 });
  },
  // ======== 01 Styles
  styles_ext(u, d, t) {
    use(STY); look("dusk"); sunGlow([-.9, .12, .3], 0xffa070, .7); SHADOW_EXT = 30; STY.userData.door.material.emissiveIntensity = 1.4;
    fd([sty(-14, 4.5, 26), sty(0, 4, -4), F2(40, 62)], [sty(-6, 3.4, 20), sty(0, 4, -4), F2(38, 58)], u, d, t, { sx: F2(-.1, 0), sy: F2(.05, 0) });
    pl(PL[0], ...sty(0, 3, 0), 6, 0xffc070, 14);
  },
  styles_win(u, d, t) {
    use(STY); look("dusk"); sunGlow([-.9, .12, .3], 0xffa070, .5); SHADOW_EXT = 30; const k = clamp((u - .15) / Math.max(.5, d * .75));
    WINM.emissiveIntensity = 1.6 * (1 - sm(k) * .85); STY.userData.door.material.emissiveIntensity = 1.4 * (1 - k);
    fd([sty(4, 3.6, 12), sty(1.5, 4.2, -2), F2(34, 56)], [sty(3, 3.8, 9), sty(1.5, 4.4, -2), F2(30, 52)], u, d, t, { sy: F2(0, -.05) });
    pl(PL[0], ...sty(0, 3, 0), 6 * (1 - k), 0xffc070, 14);
  },
  study(u, d, t) {
    use(STUDY); look("homeN"); SHADOW_EXT = 8; showB(AG, true);
    sitB(AG, ...stu(.1, 0, -1.35).filter((_, i) => i !== 1), Math.PI, .7, { lean: .12, a: [[1.25 + Math.sin(t * 16) * .06, .1], [1.25 + Math.cos(t * 15) * .06, .1]], hp: .18 }); faceB(AG, { e: "open", b: "n", m: "smile" });
    const f = at(AG); fd([[f[0] + F2(-2.4, -.5), f[1] + .5, f[2] - 2.6], [f[0] + .2, f[1] - .3, f[2] - .4], F2(40, 56)], [[f[0] + F2(-1.9, -.4), f[1] + .4, f[2] - 2.1], [f[0] + .2, f[1] - .3, f[2] - .4], F2(38, 54)], u, d, t, { sx: F2(-.35, 0), sy: F2(-.05, -.1) });
    pl(PL[0], ...stu(-.9, 1.8, -2.4), 5, 0xffc070, 7); keyOn(AG, 2.0, 0xffe0b8, 1.6, .3);
  },
  mother(u, d, t) {
    drawSet("homeN"); showB(AG, true);
    sitB(AG, ...dr(-2.15, 0, .25).filter((_, i) => i !== 1), .7, .66, { lean: .18, a: [[1.0, .15], [1.0, -.1]], hp: .35 }); faceB(AG, { e: "open", b: "worry", m: "flat" });
    AG.base.updateMatrixWorld(true); AG.torso.localToWorld(PV.set(0, .25, .62)); PHOTO.visible = true; PHOTO.position.copy(PV); PHOTO.rotation.set(-.7, AG.base.rotation.y, 0, "YXZ");
    const f = at(AG); fd([fro(AG, 2.6, 30, .25), up(f, -.3), F2(38, 54)], [fro(AG, 2.0, 24, .15), up(f, -.3), F2(34, 50)], u, d, t, { sx: F2(-.3, 0), sy: F2(-.02, -.06) });
    keyOn(AG, 2.6, 0xffb070, 1.4, .2, -.6);
  },
  archie(u, d, t) {
    drawSet("home"); showB(AG, true); showB(ARCHIE, true);
    sitB(AG, ...dr(-2.15, 0, .25).filter((_, i) => i !== 1), .45, .66, { lean: .05, a: [[.5, .1], [.5, .1]], hy: .25 }); faceB(AG, { e: "open", b: "worry", m: "flat", look: 1 });
    standB(ARCHIE, ...dr(.1, 0, 1.6).filter((_, i) => i !== 1), face(.1, 1.6, -2.15, .25) - .6, t, { a: [[.2, .1], [.6 + Math.sin(t * 2) * .1, .2]], hy: .3 }); faceB(ARCHIE, { e: "open", b: "down", m: "flat", talk: u > .3 && u < 5 });
    const m = F2(dr(-1.0, 1.55, .9), dr(-1.7, 1.45, .5)); fd([F2(dr(-2.7, 2.0, 3.85), dr(1.8, 2.1, 1.0)), m, F2(48, 54)], [F2(dr(-2.4, 1.9, 3.6), dr(1.5, 2.0, .95)), m, F2(46, 52)], u, d, t, { sx: F2(-.25, 0), sy: F2(0, -.05) });
    keyOn(AG, 1.8, 0xffe0b8, 1.6, .3); keyOn(ARCHIE, 1.6, 0xffe0b8, 1.6, .3, 0, PL[1]);
  },
  divorce(u, d, t) {
    drawSet("homeN"); showB(AG, true); showB(ARCHIE, true);
    sitB(AG, ...dr(-2.15, 0, .25).filter((_, i) => i !== 1), 1.0, .66, { lean: .05, a: [[.5, .1], [.5, .1]], hp: .12 }); faceB(AG, { e: "open", b: "worry", m: "flat" });
    const k = clamp(u / d); walkTo(ARCHIE, [[-.2, 1.4], [3.2, 2.8]].map(([x, z]) => [SX0 + x, IZ + z]), k * .8, t, {}); faceB(ARCHIE, { e: "open", b: "down", m: "flat" });
    const f = at(AG); fd([[f[0] + 1.7, f[1] + .2, f[2] + 1.0], f, F2(34, 48)], [[f[0] + 1.25, f[1] + .1, f[2] + .75], f, F2(30, 44)], u, d, t, { sx: F2(-.3, 0), sy: F2(-.02, -.06) });
    keyOn(AG, 2.4, 0xffb070, 1.2, .2, .5);
  },
  quarrel(u, d, t) {
    use(HALLG); look("home"); SHADOW_EXT = 8; pl(PL[0], ...hl(0, 3.3, 0), 6, 0xffd8a0, 10);
    showB(ARCHC, true); showB(AG, true); const k = clamp((u - 2.6) / 2.4);
    standB(ARCHC, ...hl(-1.0, 0, -2.3).filter((_, i) => i !== 1), face(-1, -2.3, 2.0, 1.4) - .3 + sm(k) * 2.4, t, { a: [[.1, .1], [.15, .1]] }); faceB(ARCHC, { e: "open", b: "down", m: "flat", talk: u < 2.2 });
    holdIn(ARCHC, SUITC, { arm: 1, y: -.86, z: 0, ry: Math.PI / 2 }); swing(HDOOR, sm(clamp((u - 3) / 2)) * .8);
    standB(AG, ...hl(1.8, 0, 1.2).filter((_, i) => i !== 1), face(1.8, 1.2, -1, -2.3) + .3, t, { a: [[.3, .1], [.3, .1]] }); faceB(AG, { e: "open", b: "worry", m: "flat", talk: u > 2.2 && u < 4 });
    if (PORT) {                          // 9:16: Archie while he speaks, then Agatha as he goes
      const one = u < 2.8, F = one ? ARCHC : AG, uu = one ? u : u - 2.8, dd = one ? 2.8 : d - 2.8;
      frame(fro(F, (one ? 3.1 : 2.6) - .3 * clamp(uu / dd), one ? -14 : -20, .05), up(at(F), -.3), 50, t, 0, 0, -.08);
    } else { const m = hl(.2, 1.6, -.6); fd([hl(-2.6, 2.0, 2.6), m, 50], [hl(-2.3, 2.0, 2.2), m, 48], u, d, t, { sx: -.05 }); }
    keyOn(AG, 1.8, 0xffe0b8, 1.5, .3); keyOn(ARCHC, 2.0, 0xffe0b8, 1.5, .3, 0, PL[1]);
  },
  rosalind(u, d, t) {
    use(BED); look("homeN"); SHADOW_EXT = 6; NLAMP.userData.shade.material.emissiveIntensity = 1.6; pl(PL[0], ...bd(.4, 1.3, -2.1), 3.2, 0xffb070, 6);
    showB(ROS, true); standB(ROS, ...bd(-1.2, 0, -1.25).filter((_, i) => i !== 1), 0, t, {}); ROS.tilt.rotation.x = -Math.PI / 2; ROS.base.position.set(...bd(-1.2, .74, -1.18)); ROS.body.position.y = 0; faceB(ROS, { e: "closed", m: "smile", noBlink: true });
    showB(AG, true); const lean = .2 + bump(u, 1.2, d - .8, .8) * .3; standB(AG, ...bd(-.15, 0, -2.2).filter((_, i) => i !== 1), -Math.PI / 2, t, { lean, a: [[.6, .1], [.4, .1]] }); faceB(AG, { e: "open", b: "n", m: "smile" });
    fd([bd(-3.0, 1.9, -.3), bd(-.9, .95, -2.1), F2(42, 58)], [bd(-2.9, 1.75, -.7), bd(-.9, 1.0, -2.1), F2(38, 54)], u, d, t, { sx: F2(-.15, 0), sy: F2(-.05, -.08) });
    keyOn(AG, 1.6, 0xffd0a0, 1.4, .4); pl(PL[1], ...bd(-2.0, 2.0, -1.2), 1.8, 0xffd8b0, 4);
  },
  maid(u, d, t) {
    use(HALLG); look("homeN"); SHADOW_EXT = 8; pl(PL[0], ...hl(0, 3.3, 0), 4, 0xffd8a0, 10);
    showB(AGC, true); showB(MAID, true);
    standB(AGC, ...hl(-.4, 0, -1.6).filter((_, i) => i !== 1), face(-.4, -1.6, 1.4, -.4) - .3, t, {}); faceB(AGC, { e: "open", b: "n", m: "flat", talk: u < 3.2 });
    standB(MAID, ...hl(1.4, 0, -.4).filter((_, i) => i !== 1), face(1.4, -.4, -.4, -1.6) + .6, t, { a: [[.4, .05], [.4, .05]] }); faceB(MAID, { e: "open", b: "n", m: "smile", look: -1 });
    const m = hl(.5, 1.75, -1.0); fd([hl(-1.6, 1.9, 2.8), m, F2(46, 62)], [hl(-1.4, 1.85, 2.3), m, F2(42, 58)], u, d, t, { sy: F2(0, -.05) });
    keyOn(AGC, 1.8, 0xffe0b8, 1.5, .3); keyOn(MAID, 1.4, 0xffe0b8, 1.5, .3, 0, PL[1]);
  },
  drive(u, d, t) {
    use(STY); look("night"); skyU.uStars.value = .35; SHADOW_EXT = 14; STY.userData.door.material.emissiveIntensity = 1.4;
    const k = clamp((u - .3) / 2.6);
    poseCar(...sty(.8, 0, 3.2), 0, { lights: u > 3.2 ? 1 : 0, tail: u > 3.2 ? 1 : 0, coat: false });
    showB(AGC, true); if (k < 1) walkTo(AGC, [[SX0 + .2, -1.6], [SX0 - .9, 1.2], [SX0 - .9, 3.0]], k, t, {}); else sitAt(AGC);
    faceB(AGC, { e: "open", b: "worry", m: "flat" });
    if (u > 3.2) { const a = CW(0, 1.4, 2.4), b = CW(0, .5, 12); headL.position.set(...a); headL.target.position.set(...b); headL.intensity = 16; headL.angle = .5; headL.penumbra = .6; headL.distance = 26; }
    fd([sty(6.5, 2.2, 11), sty(-.2, 1.3, 1.8), F2(38, 56)], [sty(5.5, 2.0, 9.5), sty(-.2, 1.3, 2.2), F2(36, 54)], u, d, t, { sx: F2(-.1, 0), sy: F2(0, -.08) });
    pl(PL[0], ...sty(.2, 2.6, -1.0), 5, 0xffc070, 8); pl(PL[2], ...sty(2, 2.4, 5), 2.0, 0x9ab0e0, 8);
  },
  drive_away(u, d, t) {
    use(STY); look("night"); skyU.uStars.value = .35; SHADOW_EXT = 20; STY.userData.door.material.emissiveIntensity = 1.4;
    const k = clamp(u / (d + .4)), z = lerp(3.2, 26, sm(k)), turn = clamp((z - 22) / 4);
    poseCar(SX0 + .8 + turn * 2, 0, z + turn * 1.5, turn * 1.2, { lights: 1, tail: 1, coat: false }); showB(AGC, true); sitAt(AGC); faceB(AGC, { e: "open", b: "worry", m: "flat" });
    const a = CW(0, 1.4, 2.4), b = CW(0, .5, 12); headL.position.set(...a); headL.target.position.set(...b); headL.intensity = 16; headL.angle = .5; headL.distance = 26;
    fd([sty(-3, 2.0, -1), sty(.8, 1.2, 10), F2(40, 58)], [sty(-2.4, 2.2, -.4), sty(1.2, 1.2, 20), F2(34, 52)], u, d, t, { sy: F2(-.05, -.12) });
    pl(PL[0], ...sty(.2, 2.6, -1.5), 4, 0xffc070, 8); mist(SX0 + 4, 30, 0, { r: 30, s: 22, k: .3, c: 0x2a3650, near: 8 });
  },
  // ======== 02 The empty car
  found_car(u, d, t) {
    deskSet(-2.6, 1.6); const k = clamp((u - .3) / (d * .7)); R_CAR.show(k); RING_NEW.visible = k > .98; TOYCAR.visible = true; const s = R_CAR.at(k); TOYCAR.position.set(s[0], .03, s[1]); TOYCAR.rotation.y = s[2];
    fd([dk(-2.4, 5.6, 4.4), dk(-2.6, 0, 1.6), F2(36, 52)], [dk(-2.5, 4.0, 3.4), dk(-2.6, 0, 1.7), F2(32, 48)], u, d, t, { sx: F2(-.2, 0), sy: F2(0, -.12) });
  },
  chalk(u, d, t) {
    hill("grey"); carParked(); carHeadLights(.6); sunGlow([-.4, .2, .6], 0xe8e0d8, .3);
    const c = CW(0, 1.3, .5);
    fd([[c[0] + F2(13, 10), c[1] + 2.0, c[2] + 6], [c[0], c[1] - 1.6, c[2] + 2.8], F2(40, 58)], [[c[0] + F2(10, 8), c[1] + 2.2, c[2] + 4.2], [c[0], c[1] - 1.4, c[2] + 2.4], F2(38, 56)], u, d, t, { sx: F2(-.15, 0), sy: F2(0, -.06) });
    hillMist({ k: .3, r: 40, near: 9 });
  },
  coat(u, d, t) {
    hill("grey"); carParked(); carHeadLights(.6); showB(POL[0], true);
    const c = CW(.32, 1.9, .0), s = CW(1.95, 0, -.1); standB(POL[0], s[0], s[2], -Math.PI / 2 - .18, t, { a: [[.2, .1], [.9, .1]], hp: .12 }); faceB(POL[0], { e: "open", b: "worry", m: "o", look: -1 });
    const f = at(POL[0]), m = [lerp(c[0], f[0], .65), lerp(c[1], f[1], .7), lerp(c[2], f[2], .65)];
    fd([CW(F2(-2.4, -3.0), 4.1, .5), m, F2(40, 58)], [CW(F2(-2.0, -2.7), 3.9, .4), m, F2(38, 56)], u, d, t, { sx: F2(-.05, 0), sy: F2(0, -.06) });
    keyOn(POL[0], 1.8, 0xe8eef4, 1.6, .3); pl(PL[1], ...CW(-.6, 3.4, .3), 1.8, 0xe8eef4, 5);
    hillMist({ k: .3, r: 30, near: 8 });
  },
  pool(u, d, t) {
    use(POOL); look("grey"); scene.fog.near = 10; scene.fog.far = 120; SHADOW_EXT = 20; flowWater(POOLW, t, .002, .006);
    BOAT.position.set(-2 + u * .25, -.35 + Math.sin(t * 1.3) * .03, 1); BOAT.rotation.set(0, .6, Math.sin(t * 1.1) * .02);
    POLE.rotation.set(0, 0, -.45 - Math.sin(t * .8) * .12);
    for (let i = 0; i < 2; i++) { const F = POL[i + 1]; showB(F, true); F.base.parent !== BOAT && BOAT.add(F.base); F.base.position.set(i ? -.2 : .2, -.05, i ? -1.0 : .9); F.base.rotation.y = i ? .9 : Math.PI - .4; F.leg.forEach((l) => (l.rotation.x = 0)); F.arm.forEach((a) => a.rotation.set(-.9, 0, 0)); faceB(F, { e: "open", b: "n", m: "flat" }); }
    fd([[POX - 6.8, 1.9, 6.6], [POX - 1.9, .6, 1], F2(40, 58)], [[POX - 5.8, 1.7, 5.4], [POX - 1.8, .6, 1], F2(38, 56)], u, d, t, { sx: F2(-.1, 0), sy: F2(0, -.1) });
    pl(PL[2], POX - 4, 2.5, 4, 2.4, 0xe8eef4, 9);
    mist(POX, 0, -.5, { r: 22, s: 18, k: .25, dy: 1.6, near: 7, c: 0xa8b0b6 });
  },
  archie_police(u, d, t) {
    drawSet("home"); showB(ARCHIE, true); showB(DET, true); showB(POL[3], true);
    standB(ARCHIE, ...dr(-1.4, 0, .9).filter((_, i) => i !== 1), face(-1.4, .9, 1.2, .6), t, { a: [[.15, .1], [.15, .1]] }); faceB(ARCHIE, { e: "open", b: "worry", m: "flat" });
    standB(DET, ...dr(1.2, 0, .6).filter((_, i) => i !== 1), face(1.2, .6, -1.4, .9), t, { a: [[.6, .2], [.2, .1]] }); faceB(DET, { e: "open", b: "down", m: "flat", talk: true });
    standB(POL[3], ...dr(2.6, 0, -.8).filter((_, i) => i !== 1), face(2.6, -.8, -1.4, .9), t, {}); faceB(POL[3], { e: "open", b: "n", m: "flat" });
    const m = F2(dr(-.1, 1.6, .5), dr(-1.05, 1.6, .8)); fd([dr(F2(-.4, -.5), 1.9, F2(5.4, 5.0)), m, F2(44, 56)], [dr(F2(-.2, -.6), 1.9, F2(4.4, 4.2)), m, F2(40, 54)], u, d, t, { sy: F2(0, -.06) });
    keyOn(ARCHIE, 1.8, 0xffe0b8, 1.6, .3); keyOn(DET, 1.4, 0xffe0b8, 1.6, .3, 0, PL[1]);
  },
  map_godalming(u, d, t) {
    deskSet(-2.6, 1.6); R_CAR.show(1); RING_NEW.visible = true; RING_GOD.visible = u > 1.5; RING_GOD.scale.setScalar(1 + bump(u, 1.5, 2.6, .5) * .6);
    const m = dk((P_NEW[0] + P_GOD[0]) / 2 + 2.6, 0, (P_NEW[1] + P_GOD[1]) / 2 - 1.6);
    const c = dk((P_NEW[0] + P_GOD[0]) / 2, 0, (P_NEW[1] + P_GOD[1]) / 2);
    fd([[c[0] + .4, 4.6, c[2] + 2.4], c, F2(34, 50)], [[c[0] + .3, 3.0, c[2] + 1.6], c, F2(32, 48)], u, d, t, { sy: F2(-.05, -.12) });
  },
  letter(u, d, t) {
    drawSet("homeN"); showB(ARCHIE, true); const k = clamp((u - 1.8) / 1.6);
    standB(ARCHIE, ...dr(.9, 0, -2.5).filter((_, i) => i !== 1), Math.PI + .5, t, { a: [[.3, .1], [.9 - k * .3, .1]], hp: .2 }); faceB(ARCHIE, { e: "open", b: "worry", m: "flat" });
    if (k < 1) { holdIn(ARCHIE, NOTE, { arm: 1, y: -.72, z: .12, rx: -1.1 }); const tgt = dr(.15, .5, -3.6); NOTE.position.lerp(PV.set(...tgt), sm(k)); NOTE.scale.setScalar(1 - k * .7); }
    const f = at(ARCHIE); fd([fro(ARCHIE, 3.0, 50, 0), up(f, -.4), F2(42, 58)], [fro(ARCHIE, 2.6, 45, -.05), up(f, -.45), F2(40, 56)], u, d, t, { sx: F2(-.2, 0), sy: F2(0, -.06) });
    keyOn(ARCHIE, 2.6, 0xffa050, 1.2, -.3, -.8); pl(PL[0], ...dr(0, .8, -3.2), 6 + k * 6 * flick(t, 4, .3), 0xff8a40, 9);
  },
  tail(u, d, t) {
    use(STY); look("night"); skyU.uStars.value = .3; SHADOW_EXT = 16; const k = clamp(u / d);
    showB(ARCHC, true); showB(DET, true);
    const a = walkTo(ARCHC, [[SX0 - 1, 28.2], [SX0 + 9, 28.4]], k, t, {}); faceB(ARCHC, { e: "open", b: "worry", m: "flat" });
    walkTo(DET, [[SX0 - 6, 28.6], [SX0 + 4.5, 28.8]], k, t, { amp: .4 }); faceB(DET, { e: "open", b: "down", m: "flat" });
    lamp.position.set(SX0 + 6, 4.3, 31.2); lamp.target.position.set(SX0 + 5, 0, 28.6); lamp.angle = .9; lamp.penumbra = .6; lamp.distance = 16; lamp.decay = 1; lamp.intensity = 30; lamp.color.set(0xffc070);
    const m = [a.x - 2.4, 1.5, 28.5]; frame([m[0] + 1.5, 2.2, F2(35.2, 39.5)], m, F2(40, 58), t, 0, 0, F2(-.05, -.1)); hemi.intensity = 1.3;
    pl(PL[2], a.x + .6, 2.4, a.z + 2.2, 2.6, 0x9ab0e0, 6); pl(PL[1], a.x - 5, 2.4, a.z + 2.2, 2.0, 0x9ab0e0, 6); mist(SX0, 32, 0, { r: 24, s: 18, k: .25, c: 0x2a3650, near: 7 });
  },
  suspect(u, d, t) {
    use(STY); look("night"); skyU.uStars.value = .3; SHADOW_EXT = 10;
    showB(ARCHC, true); showB(DET, true); const k = clamp((u - .3) / 1.4);
    standB(ARCHC, SX0 + 10, 28.4, Math.PI / 2 - sm(k) * 2.2, t, {}); faceB(ARCHC, { e: "open", b: "worry", m: "o" });
    standB(DET, SX0 + 5.2, 28.9, Math.PI / 2, t, { hp: .15 }); faceB(DET, { e: "open", b: "down", m: "flat" });
    lamp.position.set(SX0 + 6, 4.3, 31.2); lamp.target.position.set(SX0 + 5, 0, 28.8); lamp.angle = .9; lamp.penumbra = .6; lamp.distance = 16; lamp.decay = 1; lamp.intensity = 30; lamp.color.set(0xffc070);
    const a = at(ARCHC), b = at(DET); hemi.intensity = 1.3; fd([[a[0] - .4, a[1] + .1, a[2] + 3.8], [lerp(a[0], b[0], F2(.22, .1)), a[1] - .2, a[2]], F2(40, 56)], [[a[0] - .7, a[1] + .1, a[2] + 3.1], [lerp(a[0], b[0], F2(.2, .08)), a[1] - .2, a[2]], F2(38, 54)], u, d, t, { sx: F2(0, 0), sy: F2(0, -.06) });
    keyOn(ARCHC, 1.3, 0xffc890, 1.4, .3); pl(PL[1], b[0] + .5, b[1] + .4, b[2] + 1.8, 1.4, 0x9ab0e0, 5);
  },
  // ======== 03 The manhunt
  hunt_wide(u, d, t) {
    hill("grey"); sunGlow([-.4, .2, .6], 0xe8e0d8, .3); searchLines(u, { rows: 6, per: 70, z0: -24, v: 1.2 });
    fd([[-34, 26, -6], [0, 0, -40], F2(44, 64)], [[-30, 22, -14], [0, 0, -42], F2(46, 66)], u, d, t, { sy: F2(-.05, -.1) });
    hillMist({ x: 0, z: -40, k: .35, r: 60, s: 36, near: 14 });
  },
  police_line(u, d, t) {
    hill("grey"); sunGlow([-.4, .2, .6], 0xe8e0d8, .3); const k = clamp(u / d);
    POL.forEach((F, i) => { showB(F, true); const x = -6.5 + i * 2.6; walkTo(F, [[x, -36], [x, -30]], k, t, { amp: .45 }); faceB(F, { e: "open", b: "n", m: "flat", look: (i % 3) - 1 }); });
    searchLines(u, { rows: 2, per: 40, z0: -44, v: 1.2, skip: (x, z) => Math.abs(x) < 9 && z > -42 });
    fd([[1.5, 1.6 + HG(0, -24), -24], [0, HG(0, -33) + 1.4, -33], F2(40, 60)], [[1.0, 1.7 + HG(0, -25), -25.5], [0, HG(0, -32) + 1.4, -32], F2(38, 58)], u, d, t, { sx: F2(-.1, 0), sy: F2(-.05, -.08) });
    pl(PL[2], 0, HG(0, -28) + 3, -28, 2.2, 0xe8eef4, 10); hillMist({ x: 0, z: -46, k: .32, r: 30, near: 9 });
  },
  vol_line(u, d, t) {
    hill("grey"); sunGlow([-.4, .2, .6], 0xe8e0d8, .3); const k = clamp(u / d);
    VOL.forEach((F, i) => { showB(F, true); const x = -10 + i * 2.3, z0 = -38 - (i % 2) * .8; walkTo(F, [[x, z0], [x + 1, z0 + 6]], k, t, { amp: .45 }); faceB(F, { e: "open", b: i % 3 ? "n" : "worry", m: i % 2 ? "flat" : "smile" }); });
    searchLines(u, { rows: 4, per: 80, z0: -46, v: 1.0 });
    fd([[-16, HG(-16, -24) + 3.6, -24], [-2, HG(0, -36) + 1.0, -36], F2(44, 64)], [[-12, HG(-12, -26) + 3.0, -26.5], [-1, HG(0, -34) + 1.0, -34], F2(42, 62)], u, d, t, { sx: F2(-.1, 0), sy: F2(-.05, -.08) });
    hillMist({ x: 0, z: -60, k: .32, r: 40, near: 9 });
  },
  plane(u, d, t) {
    hill("grey"); sunGlow([-.4, .2, .6], 0xe8e0d8, .3); const k = clamp(u / d);
    PLANE.visible = true; PLANE.position.set(lerp(-46, 30, k), 15 + Math.sin(t * .8) * .3, -24 + lerp(-10, 6, k)); PLANE.rotation.set(0, Math.PI / 2 - .2, -.08); PROP.rotation.z = t * 40;
    searchLines(u, { rows: 3, per: 60, z0: -26, v: 1.0 });
    const p = PLANE.position.toArray();
    fd([[-6, 2.2 + HG(-6, -6), -6], [p[0] * .5 - 10, 9, -26], F2(48, 66)], [[-6, 2.2 + HG(-6, -6), -6], [p[0] * .6, 10, -26], F2(46, 64)], u, d, t, { sy: F2(.0, .02) });
    frame([-6, 2.2 + HG(-6, -6), -6], p, F2(48, 66), t, 0, F2(.1, 0), F2(.2, .1));
    hillMist({ x: 0, z: -40, k: .3, r: 50, near: 12 });
  },
  dogs(u, d, t) {
    hill("grey"); sunGlow([-.4, .2, .6], 0xe8e0d8, .2); scene.fog.far = 80; const k = clamp(u / d);
    const x0 = -22, z0 = -27; showB(POL[4], true);
    const p = walkTo(POL[4], [[x0, z0 - 5], [x0 + 1, z0 + 1]], k, t, { amp: .45 }); faceB(POL[4], { e: "open", b: "n", m: "smile" });
    DOGS.forEach((D, i) => { const dx = p.x + (i ? 1.1 : -.9), dz = p.z + 2.4 + i * .5; poseDog(D, dx, dz, .15 + .05 * Math.sin(t + i), t, 1); });
    LEASH.visible = false;
    const f = [p.x, HG(p.x, p.z) + 1.2, p.z + 1.4];
    fd([[f[0] + 3.4, f[1] + .6, f[2] + 6.0], f, F2(42, 60)], [[f[0] + 2.8, f[1] + .5, f[2] + 4.8], f, F2(40, 58)], u, d, t, { sx: F2(-.15, 0), sy: F2(0, -.08) });
    keyOn(POL[4], 1.4, 0xe8eef4, 1.8, .3); hillMist({ x: x0, z: z0 - 12, k: .3, r: 20, s: 16, near: 7 });
  },
  news(u, d, t) {
    deskSet(4.6, 0); NEWS.visible = true;
    fd([dk(4.6, 8.0, 3.4), dk(4.6, 0, .1), F2(40, 56)], [dk(4.6, 5.6, 2.2), dk(4.6, 0, -.2), F2(38, 54)], u, d, t, { sx: F2(-.15, 0), sy: F2(0, -.1) });
  },
  hq(u, d, t) {
    use(HQ); look("hq"); SHADOW_EXT = 8; showB(DET, true); showB(POL[5], true);
    standB(DET, ...hq(-.3, 0, -1.6).filter((_, i) => i !== 1), 0, t, { a: [[2.4, .45], [.3, .1]], hy: .2 }); faceB(DET, { e: "wide", b: "worry", m: "talk", talk: true });
    standB(POL[5], ...hq(1.8, 0, -2.6).filter((_, i) => i !== 1), -.6, t, { hy: -.3 }); faceB(POL[5], { e: "open", b: "worry", m: "flat", look: -1 });
    const m = hq(.4, 1.7, -1.8); fd([hq(F2(-1.6, -1.0), 1.9, F2(2.6, 3.6)), m, F2(44, 60)], [hq(F2(-1.2, -.8), 1.9, F2(2.0, 2.9)), m, F2(42, 58)], u, d, t, { sx: F2(.05, 0), sy: F2(0, -.05) });
    keyOn(DET, 2.0, 0xfff0dc, 1.5, .3); pl(PL[0], ...hq(0, 2.4, -.6), 3, 0xffe0a0, 7);
  },
  doyle(u, d, t) {
    use(MED); look("seance"); SHADOW_EXT = 6; showB(DOYLE, true); showB(MEDIUM, true); const k = sm(clamp((u - .8) / 2));
    sitIn(DOYLE, ...md(-1.35, 0, .2).filter((_, i) => i !== 1), Math.PI / 2 - .2, .66, { a: [[.6 + k * .7, .1], [.5, .1]], lean: .05 }); faceB(DOYLE, { e: "open", b: "n", m: "smile", talk: u < 2 });
    sitIn(MEDIUM, ...md(1.35, 0, .2).filter((_, i) => i !== 1), -Math.PI / 2 + .2, .66, { a: [[.6 + k * .5, .1], [.5, .1]] }); faceB(MEDIUM, { e: "open", b: "n", m: "flat" });
    GLOVE.visible = true; const g = md(lerp(-.5, .1, k), 1.04, .1); GLOVE.position.set(...g); GLOVE.rotation.y = .4;
    const m = md(0, 1.5, .2); fd([md(-.4, 2.0, F2(4.0, 4.8)), m, F2(42, 60)], [md(-.3, 1.9, F2(3.3, 4.0)), m, F2(40, 58)], u, d, t, { sy: F2(0, -.05) });
    pl(PL[0], ...md(-.3, 1.4, .2), 3.4 * flick(t, 3, .2), 0xffb060, 5); keyOn(DOYLE, 1.0, 0xffc080, 1.4, .2, 0, PL[1]); keyOn(MEDIUM, 1.0, 0xffc080, 1.4, .2);
  },
  medium(u, d, t) {
    use(MED); look("seance"); SHADOW_EXT = 6; showB(MEDIUM, true);
    sitIn(MEDIUM, ...md(1.35, 0, .2).filter((_, i) => i !== 1), -Math.PI / 2 + .2, .66, { a: [[1.1, .15], [1.1, -.15]], hp: -.1 }); faceB(MEDIUM, { e: u > 2.6 ? "open" : "closed", b: "up", m: u > 2.6 ? "smile" : "flat", talk: u > 3, noBlink: true });
    GLOVE.visible = true; MEDIUM.base.updateMatrixWorld(true); MEDIUM.torso.localToWorld(PV.set(0, .05, .62)); GLOVE.position.copy(PV); GLOVE.rotation.set(0, MEDIUM.base.rotation.y, 0);
    const f = at(MEDIUM); fd([[f[0] - 2.0, f[1] + .1, f[2] + 1.0], [f[0], f[1] - .3, f[2]], F2(36, 52)], [[f[0] - 1.5, f[1], f[2] + .7], [f[0], f[1] - .3, f[2]], F2(32, 48)], u, d, t, { sx: F2(-.3, 0), sy: F2(0, -.06) });
    pl(PL[0], ...md(-.3, 1.4, .2), 3.4 * flick(t, 3, .2), 0xffb060, 5); keyOn(MEDIUM, 1.4, 0xffc080, 1.2, .1);
  },
  sayers(u, d, t) {
    hill("grey"); sunGlow([-.4, .2, .6], 0xe8e0d8, .3); showB(SAYERS, true); const k = clamp(u / d);
    const p = walkTo(SAYERS, [[-4, -12.5], [-1.5, -9]], k * .9, t, { amp: .4, hy: Math.sin(t * .8) * .3 }); faceB(SAYERS, { e: "open", b: "n", m: "flat", look: 1 });
    NBOOK.visible = true; holdIn(SAYERS, NBOOK, { arm: 0, y: -.7, z: .2, rx: -.8 });
    const f = at(SAYERS); fd([[f[0] + 3.6, f[1] + .3, f[2] + 4.4], f, F2(38, 56)], [[f[0] + 2.7, f[1] + .2, f[2] + 3.4], f, F2(36, 54)], u, d, t, { sx: F2(-.3, 0), sy: F2(-.02, -.06) });
    keyOn(SAYERS, 1.6, 0xe8eef4, 1.6, .3); hillMist({ x: -2, z: -18, k: .35, r: 26, near: 8 });
  },
  sayers_mist(u, d, t) {
    hill("grey"); sunGlow([-.4, .2, .6], 0xe8e0d8, .5); showB(SAYERS, true);
    standB(SAYERS, -1.4, -9.2, Math.PI + .3, t, { hp: -.15 }); faceB(SAYERS, { e: "open", b: "worry", m: "flat" });
    const f = at(SAYERS); fd([[f[0] + 1.8, f[1] + .4, f[2] + 3.4], f, F2(40, 58)], [[f[0] + 6, f[1] + 18, f[2] + 18], [f[0], f[1] + 8, f[2] - 40], F2(48, 66)], u, d, t, { sx: F2(-.2, 0), sy: F2(-.02, -.06), e: (x) => x * x * (3 - 2 * x) });
    keyOn(SAYERS, 1.4, 0xe8eef4, 1.6, .3); hillMist({ x: f[0], z: f[2] - 20, k: .5, r: 50, s: 40, near: 9, y: 1 });
  },
  no_sign(u, d, t) {
    hill("dusk"); sunGlow([-.9, .12, .3], 0xffa070, .6); const k = clamp(u / d);
    const L = []; for (let i = 0; i < 40; i++) { const x = -20 + i * 1.1 + (hash(i) - .5), z = -24 - k * 4 - hash(i * 3) * 6; L.push([x, z, Math.PI + (hash(i) - .5) * .4, 1]); } crowd(L, u);
    VOL.slice(0, 3).forEach((F, i) => { showB(F, true); const x = -2 + i * 1.8; walkTo(F, [[x, -16], [x + .3, -22]], k, t, { amp: .35 }); });
    fd([[2, HG(2, -8) + 2.2, -8], [0, HG(0, -22), -22], F2(42, 62)], [[2.4, HG(2, -8) + 2.6, -7], [0, HG(0, -24), -24], F2(44, 64)], u, d, t, { sy: F2(-.05, -.08) });
    hillMist({ x: 0, z: -30, k: .4, r: 40, near: 9 });
  },
  banjo_tease(u, d, t) {
    hotelSet(); const k = clamp((u - .6) / 1.6);
    drawBand(t * (1 - k * .9), { tapHy: sm(k) * .5, tapFace: { e: k > .5 ? "wide" : "open", b: k > .5 ? "up" : "n", m: k > .5 ? "o" : "smile", noBlink: k > .5 } });
    const f = at(TAPPIN); fd([[f[0] + 2.4, f[1] - .2, f[2] + 4.8], f, F2(40, 56)], [[f[0] + 1.0, f[1] - .05, f[2] + 2.4], f, F2(34, 50)], u, d, t, { sx: F2(-.25, 0), sy: F2(-.02, -.06) });
    keyOn(TAPPIN, 2.2, 0xffe0b8, 1.6, .3); pl(PL[1], f[0], f[1] + 2.6, f[2] + .5, 3, 0xffd8a0, 6);
  },
  // ======== 04 Mrs Neele
  harrogate(u, d, t) {
    deskSet(-2.4, -1.2); R_CAR.show(1); const k = clamp((u - .3) / (d * .75)); R_NORTH.show(k); RING_HAR.visible = k > .97;
    const c0 = dk(...P_SUN.slice(0, 1), 0, P_SUN[1]), c1 = dk(P_HAR[0], 0, P_HAR[1]); const c = mix3([P_SUN[0], 0, -3000 + P_SUN[1]], [P_HAR[0], 0, -3000 + P_HAR[1]], sm(clamp(u / d)));
    frame([c[0] + .2, 5.2, c[2] + 3.0], c, F2(38, 56), t, 0, F2(-.1, 0), F2(0, -.1));
  },
  lobby(u, d, t) {
    use(HOT); look("hotelX"); skyU.uStars.value = .2; SHADOW_EXT = 20; const k = clamp(u / d);
    showB(AGC, true); const p = walkTo(AGC, [[HX + 3.5, 13], [HX + .6, 5.4]], k * .95, t, { amp: .45 }); faceB(AGC, { e: "open", b: "worry", m: "flat" });
    holdIn(AGC, SUITC, { arm: 1, y: -.86, z: 0, ry: Math.PI / 2 });
    fd([ho(-7, 2.4, 20), ho(0, 4, -2), F2(44, 64)], [ho(-4, 2.0, 15), [p.x, 2.0, p.z], F2(40, 60)], u, d, t, { sx: F2(0, 0), sy: F2(0, -.05) });
    pl(PL[0], ...ho(0, 4, 6), 8, 0xffc070, 14); keyOn(AGC, 1.6, 0xffd0a0, 1.6, .4, 0, PL[2]);
    mist(HX, 16, 0, { r: 30, s: 22, k: .28, c: 0x5a5a72, near: 9 });
  },
  register(u, d, t) {
    hotelSet(); showB(AGC, true); showB(CLERK, true); const k = clamp((u - 1.0) / 3.4);
    standB(AGC, HX + 10.65, IZ - 6.2, Math.PI / 2 - .6, t, { lean: .2, a: [[.95, .1], [.4, .05]] }); faceB(AGC, { e: "open", b: "n", m: "flat" });
    standB(CLERK, HX + 12.4, IZ - 5.4, -Math.PI / 2 - .5, t, { a: [[.3, .1], [.3, .1]] }); faceB(CLERK, { e: "open", b: "n", m: "smile" });
    const pp = regReveal(k); PEN.visible = true; PEN.position.set(pp[0] - .02, pp[1] + .01, pp[2] + .02); PEN.rotation.set(-.6, -.3, .2);
    const f = at(AGC); const r = REG.localToWorld(PV.set(0, 0, 0)).toArray();
    if (u < 1.6) fd([[HX + 11.6, 2.0, IZ - 2.8], [lerp(f[0], r[0], .4), f[1] - .4, lerp(f[2], r[2], .4)], F2(40, 58)], [[HX + 11.5, 2.0, IZ - 3.1], [lerp(f[0], r[0], .4), f[1] - .4, lerp(f[2], r[2], .4)], F2(38, 56)], u, 1.6, t, { sx: F2(-.1, 0), sy: F2(0, -.05) });
    else { showB(AGC, false); showB(CLERK, false); const q = REG.localToWorld(PV.set(-.45 + .9 * 430 / 900, .31 - .62 * 363 / 620, 0)).toArray(); fd([[q[0] - .55, q[1] + 1.0, q[2] + .12], q, F2(32, 48)], [[q[0] - .42, q[1] + .78, q[2] + .08], q, F2(30, 46)], u - 1.6, d - 1.6, t, { sy: F2(0, -.05) }); }
    keyOn(AGC, 1.8, 0xffe0b8, 1.6, .3); pl(PL[1], r[0] - .4, r[1] + 1.4, r[2] + .4, u < 1.6 ? 2.0 : .8, 0xffe0b0, 4); if (u >= 1.6) hemi.intensity = .9;
  },
  neele(u, d, t) {
    deskSet(-1.0, 2.4); REGP.visible = true; const k = clamp((u - .2) / 1.0); REGRING.visible = true; REGRING.material.opacity = k;
    REGRING.position.set(-1.05, .07, 2.58); REGRING.scale.set(1.6 * (1.2 - .2 * sm(k)), 1, .36 * (1.2 - .2 * sm(k)));
    fd([dk(-.9, 4.6, 4.8), dk(-.95, 0, 2.6), F2(36, 52)], [dk(-.9, 3.4, 3.9), dk(-.95, 0, 2.6), F2(32, 48)], u, d, t, { sx: F2(-.15, 0), sy: F2(0, -.12) });
  },
  dance(u, d, t) {
    hotelSet(); drawBand(t); couple(NEELE, GUEST[0], HX - .5, IZ - 3.2, t, -1.31 + .12 * (u - d / 2) - .7 * t);   // she stays turned three-quarters to the camera couple(GUEST[1], GUEST[2], HX + 3.4, IZ - 4.6, t, 1.6); couple(GUEST[3], GUEST[4], HX - 4, IZ - 4.4, t, 3.1);
    faceB(NEELE, { e: "happy", b: "n", m: "smile" }); [0, 1, 2, 3, 4].forEach((i) => faceB(GUEST[i], { e: i % 2 ? "happy" : "open", m: "smile" }));
    const f = at(NEELE); fd([[f[0] + 4.4, 2.6, f[2] + 6.4], [f[0], 1.6, f[2] - .6], F2(40, 58)], [[f[0] + 3.0, 2.3, f[2] + 4.8], [f[0], 1.7, f[2] - .4], F2(36, 54)], u, d, t, { sx: F2(-.15, 0), sy: F2(-.02, -.06) });
    keyOn(NEELE, 2.0, 0xffe0b8, 1.6, .4);
  },
  billiards(u, d, t) {
    hotelSet(); showB(NEELE, true); showB(GUEST[0], true); showB(GUEST[3], true); const k = clamp((u - .6) / 1.2);
    standB(NEELE, HX - 10.1, IZ + .25, Math.PI, t, { lean: .5 - sm(k) * .2, a: [[1.2, .1], [1.0, .25]], hp: -.25 }); faceB(NEELE, { e: "open", b: "n", m: k > .9 ? "grin" : "smile" });
    holdIn(NEELE, CUE, { arm: 1, y: -.7, z: .1, rx: .2, ry: Math.PI - .15 }); CUE.position.z -= .3 * bump(u, .8, 1.6, .2);
    standB(GUEST[0], HX - 12.4, IZ - 1.2, face(-12.4, -1.2, -10.1, .25), t, {}); faceB(GUEST[0], { e: "open", m: "smile" });
    standB(GUEST[3], HX - 8.4, IZ - .8, face(-8.4, -.8, -10.1, .25), t, {}); faceB(GUEST[3], { e: "happy", m: "grin" });
    const f = at(NEELE); fd([[f[0] + .4, f[1] + .5, f[2] - 5.6], [f[0], f[1] - .5, f[2] - 1.2], F2(40, 58)], [[f[0] + .3, f[1] + .3, f[2] - 4.6], [f[0], f[1] - .5, f[2] - 1.2], F2(38, 56)], u, d, t, { sx: F2(-.15, 0), sy: F2(0, -.06) });
    keyOn(NEELE, 2.0, 0xffe0b8, 1.4, .3); pl(PL[1], HX - 10.5, 2.6, IZ - 2.5, 3, 0xfff0c8, 6);
  },
  papers(u, d, t) {
    hotelSet(); showB(NEELE, true); showB(GUEST[5], true);
    sitIn(NEELE, HX - 4, IZ + 4.5, .6, .65, { a: [[1.1, .2], [1.1, -.2]], hp: .15 }); faceB(NEELE, { e: "open", b: "n", m: "flat" });
    PAPER.visible = true; NEELE.base.updateMatrixWorld(true); NEELE.torso.localToWorld(PV.set(0, .3, .78)); PAPER.position.copy(PV); PAPER.rotation.set(-.1, NEELE.base.rotation.y, 0, "YXZ"); PAPER.children[0].rotation.set(0, 0, 0);
    standB(GUEST[5], HX - 2.3, IZ + 3.9, face(-2.3, 3.9, -4, 4.5), t, { a: [[.3, .1], [.6, .1]] }); faceB(GUEST[5], { e: "open", m: "smile", talk: u > 1 && u < 4 });
    const f = at(NEELE); fd([fro(NEELE, 2.8, -10, .45), up(f, -.35), F2(42, 58)], [fro(NEELE, 2.4, -10, .35), up(f, -.35), F2(40, 56)], u, d, t, { sx: F2(-.2, 0), sy: F2(0, -.06) });
    keyOn(NEELE, 2.0, 0xffe0b8, 1.4, .5); keyOn(GUEST[5], 1.4, 0xffe0b8, 1.4, .3, 0, PL[1]);
  },
  band(u, d, t) {
    hotelSet(); drawBand(t, { tapRy: .25, tapFace: { e: "open", b: "worry", m: "flat", look: 1 } }); couple(NEELE, GUEST[0], HX + 1.5, IZ - 3.6, t, 0); faceB(NEELE, { e: "happy", m: "smile" });
    const f = at(TAPPIN); fd([[f[0] - 2.6, f[1] - .3, f[2] + 4.6], [f[0] + .8, f[1] - .4, f[2] + 1], F2(42, 60)], [[f[0] - 2.0, f[1] - .2, f[2] + 3.8], [f[0] + .8, f[1] - .4, f[2] + 1], F2(40, 58)], u, d, t, { sx: F2(-.2, 0), sy: F2(0, -.06) });
    keyOn(TAPPIN, 2.0, 0xffe0b8, 1.6, .3);
  },
  tappin(u, d, t) {
    use(HOT); look("hotelX"); skyU.uStars.value = .2; SHADOW_EXT = 14; showB(TAPPIN, true); showB(POL[2], true);
    const k = clamp(u / 2); walkTo(TAPPIN, [[HX - 3.6, 5.8], [HX - 6.0, 4.6]], k, t, {}); if (k >= 1) standB(TAPPIN, HX - 6.0, 4.6, -Math.PI / 2 + .7, t, { a: [[.2, .1], [1.4, .2]] });
    faceB(TAPPIN, { e: "open", b: "worry", m: "flat", talk: u > 2 });
    standB(POL[2], HX - 7.4, 4.2, Math.PI / 2 - .7, t, {}); faceB(POL[2], { e: "open", b: "up", m: "o" });
    const m = ho(-6.6, 1.8, 4.4); fd([ho(-6.0, 2.0, F2(9.4, 10.5)), m, F2(40, 58)], [ho(-6.2, 2.0, F2(8.0, 9)), m, F2(38, 56)], u, d, t, { sy: F2(0, -.06) });
    keyOn(TAPPIN, 1.6, 0xffc890, 1.6, .3); keyOn(POL[2], 1.6, 0xffc890, 1.6, .3, 0, PL[1]); mist(HX - 6, 12, 0, { r: 20, s: 18, k: .2, c: 0x4a4a5a, near: 8 });
  },
  // ======== 05 Found
  train(u, d, t) {
    use(STN); look("station"); scene.fog.near = 10; scene.fog.far = 110; SHADOW_EXT = 24; const k = clamp(u / d); STNPOST.forEach((p) => (p.visible = true));
    TRAIN.visible = true; const x = TX + 70 + k * 30; TRAIN.position.set(x, 0, 1.9); TRAIN.rotation.y = Math.PI / 2;
    smoke(t, x + 3.2, 4.2, 1.9, 1);
    fd([[TX + 100, 2.2, 14], [x - 6, 2.2, 1.9], F2(42, 60)], [[TX + 108, 2.6, 13], [x - 2, 2.4, 1.9], F2(40, 58)], u, d, t, { sy: F2(0, -.08), sh: .04 });
    mist(TX + 100, 0, 0, { r: 40, s: 26, k: .32, c: 0xc8ccd0, near: 9 });
  },
  stairs(u, d, t) {
    hotelSet(); showB(NEELE, true); showB(ARCHIE, true); const k = clamp((u - .2) / 3.8);
    const n = 12 * (1 - k), sx = HX - 3 - n * .55, sy = .26 * (n + 1);
    standB(NEELE, sx, IZ + 6.9, Math.PI / 2, t, { y: sy + Math.abs(Math.sin(k * 40)) * .03, abs: true }); faceB(NEELE, { e: "open", b: "n", m: "smile" });
    standB(ARCHIE, HX - 1.4, IZ + 7.3, -Math.PI / 2, t, { a: [[.1, .1], [.1, .1]], hp: -.1 }); faceB(ARCHIE, { e: u > 3 ? "wide" : "open", b: u > 3 ? "up" : "n", m: u > 3 ? "o" : "flat" });
    const f = at(ARCHIE); fd([hi(-6.6, 4.6, 9.2), [f[0] - 1.4, f[1] - .2, f[2] - .2], F2(40, 58)], [hi(-5.8, 4.1, 9.1), [f[0] - 1.0, f[1] - .2, f[2] - .2], F2(38, 56)], u, d, t, { sx: F2(.05, 0), sy: F2(-.05, -.08) });
    keyOn(ARCHIE, 2.2, 0xffe0b8, 1.6, .3); keyOn(NEELE, 1.6, 0xffe0b8, 1.6, .3, 0, PL[1]);
  },
  dinner(u, d, t) {
    hotelSet(); showB(NEELE, true); showB(ARCHIE, true);
    const cx = 10.5, cz = 7.8;
    sitIn(NEELE, HX + cx - 1.05, IZ + cz, Math.PI / 2, .6, { a: [[.9, .1], [.9, .1]], hy: .1 }); faceB(NEELE, { e: "open", b: "worry", m: "flat", look: 1 });
    sitIn(ARCHIE, HX + cx + 1.05, IZ + cz, -Math.PI / 2, .6, { a: [[.9, .1], [.9, .1]] }); faceB(ARCHIE, { e: "open", b: "worry", m: "flat", talk: u > .5 && u < 2.5 });
    const f = at(NEELE); fd([F2([f[0] + 1.0, f[1] + .2, f[2] - 2.6], [f[0] + 3.0, f[1] + .3, f[2] - .9]), [f[0] + F2(.9, 0), f[1] - .2, f[2]], F2(42, 50)], [F2([f[0] + .9, f[1] + .1, f[2] - 2.1], [f[0] + 2.7, f[1] + .25, f[2] - .8]), [f[0] + F2(.9, 0), f[1] - .2, f[2]], F2(40, 48)], u, d, t, { sx: F2(-.1, 0), sy: F2(0, -.05) });
    pl(PL[0], HX + cx, 1.6, IZ + cz, 2.6 * flick(t, 5, .15), 0xffb060, 4); keyOn(NEELE, 1.6, 0xffd8a8, 1.3, .3, 0, PL[1]); keyOn(ARCHIE, 1.2, 0xffd8a8, 1.3, .3);
  },
  doctors(u, d, t) {
    hotelSet(); showB(NEELE, true); DOC.forEach((F) => showB(F, true));
    sitIn(NEELE, HX + 4, IZ + 4.6, -.7, .65, { a: [[.5, .1], [.5, .1]] }); faceB(NEELE, { e: "open", b: "worry", m: "flat" });
    standB(DOC[0], HX + 4.67, IZ + 5.81, face(4.67, 5.81, 4, 4.6), t, { a: [[.9, .2], [.2, .1]], lean: .1 }); faceB(DOC[0], { e: "open", b: "n", m: "smile", talk: u < 2 });
    standB(DOC[1], HX + 2.69, IZ + 4.15, face(2.69, 4.15, 4, 4.6), t, { a: [[.2, .1], [.4, .1]] }); faceB(DOC[1], { e: "open", b: "n", m: "flat" });
    holdIn(DOC[1], STETH, { arm: 1, y: -.85, z: 0 });
    const f = at(NEELE); fd([fro(NEELE, 4.4, 0, .5), up(f, -.2), F2(44, 62)], [fro(NEELE, 3.6, 0, .4), up(f, -.2), F2(42, 60)], u, d, t, { sx: F2(-.15, 0), sy: F2(0, -.06) });
    keyOn(NEELE, 1.8, 0xffe0b8, 1.4, .3); keyOn(DOC[0], 1.4, 0xffe0b8, 1.4, .3, 0, PL[1]);
  },
  station(u, d, t) {
    use(STN); look("station"); SHADOW_EXT = 18; STNPOST.forEach((p) => (p.visible = PORT || Math.abs(p.position.x) > 7));   // 16:9: the camera tracks behind the posts, and the near ones swept across faces
    TRAIN.visible = true; TRAIN.position.set(TX + 10, 0, 1.9); TRAIN.rotation.y = Math.PI / 2; smoke(t, TX + 13.2, 4.2, 1.9, .2); WINM.emissiveIntensity = .6;
    const k = clamp(u / d); showB(AGC, true); showB(ARCHC, true);
    const ax = lerp(TX - 5, TX - 1, k); walkTo(AGC, [[ax, -3.6], [ax + .1, -3.6]], .5, t, { y: 1.1, ry: Math.PI / 2, hy: .55 }); faceB(AGC, { e: "open", b: "worry", m: "flat" });
    walkTo(ARCHC, [[ax - .7, -2.6], [ax - .6, -2.6]], .5, t, { y: 1.1, ry: Math.PI / 2, hy: .3 }); faceB(ARCHC, { e: "open", b: "down", m: "flat" });
    REP.forEach((F, i) => { showB(F, true); const x = ax + 2.4 + i * 1.1, z = -3.0 - i * .9; standB(F, x, z, face(x, z, ax, -3.6), t, { y: 1.1, abs: true, a: [[1.3, .15], [1.3, -.15]] }); faceB(F, { e: "open", b: "up", m: "o" });
      const C = CAMS[i]; C.visible = true; F.base.updateMatrixWorld(true); F.torso.localToWorld(PV.set(0, .7, .62)); C.position.copy(PV); C.rotation.set(0, F.base.rotation.y, 0); const fl = bump(u, .6 + i * 1.3, .9 + i * 1.3, .05); C.userData.fl.material.opacity = fl; if (fl > .5) grade.uniforms.uFlash.value = Math.max(grade.uniforms.uFlash.value, fl * .25); });
    stillCrowd(ax + 1, -4.6, 70, 6, t, { y: 1.1, sx: 2.2, sz: .45, fx: ax, fz: -3.6, skip: (x, z) => Math.abs(x - ax) < 4.2 || z > -1.6 || z < -6.8 });
    const f = at(AGC); fd([[f[0] + 1.4, f[1] + .6, -6.7], [f[0] + F2(1.4, .6), f[1] - .3, f[2] + .2], F2(50, 62)], [[f[0] + 1.2, f[1] + .5, -6.5], [f[0] + F2(1.4, .6), f[1] - .3, f[2] + .2], F2(48, 60)], u, d, t, { sx: F2(-.15, 0), sy: F2(0, -.06) });
    keyOn(AGC, 1.6, 0xf0f4f8, 1.6, .3);
  },
  // ======== 06 The theories
  theories(u, d, t) {
    deskSet(-4, -1); [[-6.6, -3.4, .06], [-2.6, -1.6, -.05], [-6.2, 1.4, .04]].forEach(([x, z, r], i) => { const c = CARDS[i]; c.visible = u > .2 + i * .5; c.position.set(x + (PORT ? 1.6 : 0), .04 + i * .01, z); c.rotation.z = r; });
    fd(F2([dk(-4.6, 13, 4.0), dk(-4.6, 0, -1.0), 40], [dk(-3.0, 16, 5.0), dk(-3.0, 0, -1.0), 58]), F2([dk(-4.6, 12, 3.6), dk(-4.6, 0, -1.0), 40], [dk(-3.0, 15, 4.6), dk(-3.0, 0, -1.0), 58]), u, d, t, { sx: F2(-.42, 0), sy: F2(0, -.3) });
  },
  fugue(u, d, t) {
    hill("dream"); skyU.uStars.value = .3; const k = clamp(u / d), sw = u > d * .72;
    const F = sw ? NEELE : AGC; showB(F, true); walkTo(F, [[-2, -12], [-4, -20]], k * .7, t, { amp: .35 }); faceB(F, { e: "open", b: sw ? "n" : "worry", m: sw ? "smile" : "flat" });
    grade.uniforms.uFlash.value = bump(u, d * .72 - .15, d * .72 + .15, .12) * .6;
    const f = at(F); const o = orbit(f, 4.4, F.base.rotation.y / D2R + 35 - k * 50, 8); frame(o, [f[0], f[1] - .2, f[2]], F2(36, 52), t, 0, F2(-.25, 0), F2(-.02, -.06));
    keyOn(F, 2.2, 0xc8c0f0, 1.6, .3); hillMist({ x: f[0], z: f[2], k: .5, r: 20, s: 16, near: 5, c: 0x6a78a8 });
  },
  plan(u, d, t) {
    deskSet(-.2, -1.5); CARDS[1].visible = true; REGP.visible = true; REGRING.visible = true; REGRING.material.opacity = 1; REGRING.position.set(-1.0 + .3, .07, 2.42); REGRING.scale.set(2.2, 1, .62);
    fd([dk(-.4, 6.6, 3.2), dk(-.4, 0, -.6), F2(40, 58)], [dk(-.6, 4.6, 4.6), dk(-.6, 0, 1.8), F2(36, 52)], u, d, t, { sx: F2(-.12, 0), sy: F2(0, -.1) });
  },
  stunt(u, d, t) {
    deskSet(4.8, -2.1); CARDS[2].visible = true; const k = clamp((u - 2.2) / .5); XM.visible = k > 0; XM.material.opacity = k; XM.scale.setScalar(1.25 - .25 * sm(k));
    fd([dk(4.8, 5.4, 1.0), dk(4.8, 0, -2.1), F2(40, 58)], [dk(4.8, 4.4, .4), dk(4.8, 0, -2.1), F2(36, 54)], u, d, t, { sx: F2(-.2, 0), sy: F2(0, -.12) });
  },
  interview(u, d, t) {
    deskSet(4.4, -.2); NEWS2.visible = true;
    fd([dk(4.4, 7.4, 3.4), dk(4.4, 0, -.3), F2(40, 56)], [dk(4.4, 5.2, 2.0), dk(4.4, 0, -.9), F2(38, 54)], u, d, t, { sx: F2(-.15, 0), sy: F2(0, -.1) });
  },
  autobio(u, d, t) {
    deskSet(0, 0); AUTO.visible = true;
    fd([dk(-.6, 7.2, 4.6), dk(0, 0, 0), F2(40, 58)], [dk(-.3, 5.0, 3.0), dk(0, 0, .1), F2(38, 56)], u, d, t, { sx: F2(-.15, 0), sy: F2(0, -.1) });
  },
  after(u, d, t) {
    use(STUDY); look("home"); SHADOW_EXT = 8; showB(AG, true);
    sitB(AG, ...stu(.1, 0, -1.35).filter((_, i) => i !== 1), Math.PI, .7, { lean: .1, a: [[1.25 + Math.sin(t * 16) * .06, .1], [1.25 + Math.cos(t * 15) * .06, .1]], hp: .1 }); faceB(AG, { e: "happy", b: "n", m: "smile" });
    const f = at(AG); fd([[f[0] + F2(2.6, 1.6), f[1] + .4, f[2] - 2.4], [f[0] - .2, f[1] - .3, f[2] - .3], F2(40, 56)], [[f[0] + F2(2.0, 1.3), f[1] + .3, f[2] - 1.9], [f[0] - .2, f[1] - .3, f[2] - .3], F2(38, 54)], u, d, t, { sx: F2(-.3, 0), sy: F2(-.05, -.1) });
    pl(PL[0], ...stu(-.9, 1.8, -2.4), 4, 0xffc070, 7); keyOn(AG, 2.0, 0xfff0dc, 1.6, .3); sunGlow([0, .5, -1], 0xffffff, 0);
  },
  legacy(u, d, t) {
    deskSet(0, -.5); deskLight(0, -.5, 1.8); STACKS.visible = true;
    fd([dk(-7, 3.0, 4.6), dk(-2, 1.0, -.5), F2(40, 60)], [dk(5, 3.4, 4.8), dk(2, 1.0, -.5), F2(40, 60)], u, d, t, { sx: F2(-.15, 0), sy: F2(-.05, -.1) });
  },
  hill_end(u, d, t) {
    hill("dawn"); sunGlow([-.5, .15, .7], 0xf4d8b8, .8);
    fd([[-3, 3, -5], [3, -3.4, 9], F2(40, 58)], [[-7, 6, -14], [3, -3, 8], F2(44, 62)], u, d, t, { sy: F2(-.1, -.12) });
    hillMist({ k: .4, r: 40, s: 28, near: 9 });
  },
  end(u, d, t) {
    hill("dusk"); sunGlow([-.9, .12, .3], 0xffa070, .7); showB(AGC, true);
    standB(AGC, -1, -9.5, Math.PI - .5, t, {}); faceB(AGC, { e: "open", b: "n", m: "flat" });
    const f = at(AGC); fd([[f[0] + F2(4, 3), f[1] + .6, f[2] + F2(9, 12)], [f[0], f[1] - .6, f[2]], F2(38, 50)], [[f[0] + F2(4.6, 3.4), f[1] + 1.0, f[2] + F2(10.5, 13.5)], [f[0], f[1] - .6, f[2]], F2(38, 50)], u, d, t, { sx: F2(-.3, 0), sy: F2(-.1, -.12) });
    keyOn(AGC, 1.4, 0xffc8a0, 1.6, .3); hillMist({ x: f[0], z: f[2] - 14, k: .4, r: 40, s: 30, near: 9 });
  },
  thumb(u, d, t) {
    hill("night"); skyU.uStars.value = .25; carParked(); carHeadLights(1.2); moonAt([.4, .35, -.6], 10);
    const c = CW(-1.3, 0, .3); showB(AGC, true); standB(AGC, c[0] - .9, c[2] - 1.0, face(c[0] - .9, c[2] - 1.0, c[0] - 6, c[2] - 8), t, { hy: .3 }); faceB(AGC, { e: "open", b: "worry", m: "flat", noBlink: true });
    const f = at(AGC); frame([f[0] - 3.6, f[1] + .2, f[2] - 4.6], [f[0] + 1.6, f[1] - .3, f[2] + 1.0], 46, 3, 0, -.27, .02);
    keyOn(AGC, 4.6, 0xd8e4ff, 1.6, .4, -.4); pl(PL[1], f[0] + 1.2, f[1] - .4, f[2] + 1.4, 3.6, 0xfff0c8, 5); hemi.intensity *= 1.8;
    hillMist({ k: .3, r: 30, s: 22, near: 7 });
  },
};
