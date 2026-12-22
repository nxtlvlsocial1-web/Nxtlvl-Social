
// ================================================================ TRUE FILE 05: DEAD MOUNTAIN (the Dyatlov Pass incident, 1-2 February 1959)
// Sets, far apart in one world and shown one at a time: the slope of Kholat Syakhl at the origin (downhill, toward the
// forest, is +z; the tent at the origin, the cedar at z 150, the ravine at x -20, z 174); the forest trail and the night
// camp (x 1500); the settlement where Yudin turns back (x 3000); and the indoor sets along z -3000: the desk (x 0), the
// doctor's lab (x 200), the simulation (x 400) and Yudin's room (x 600). Shots named r_* are the 9:16 reel's.
// No bodies are shown: searchers, red flags and the places stand in for them.

const PV = new THREE.Vector3(), RV = new THREE.Vector3(), UPV = new THREE.Vector3(0, 1, 0);
function rod(a, b, r, c, parent, cast = false) {        // a thin rod between two points (poles, probes, ropes)
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz);
  const o = new THREE.Mesh(GEO[`rod${r}`] ??= new THREE.CylinderGeometry(r, r, 1, 6), pm(c, { roughness: .8 })); o.scale.y = L;
  o.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); o.quaternion.setFromUnitVectors(UPV, RV.set(dx, dy, dz).normalize());
  o.castShadow = cast; o.frustumCulled = false; parent.add(o); return o;
}
function prismG(w, h, d) {                              // a tent or a roof: a triangular prism, ridge along x
  const s = new THREE.Shape([new THREE.Vector2(-d / 2, 0), new THREE.Vector2(d / 2, 0), new THREE.Vector2(0, h)]);
  const g = new THREE.ExtrudeGeometry(s, { depth: w, bevelEnabled: false }); g.translate(0, 0, -w / 2); g.rotateY(Math.PI / 2); return g;
}
const lateM = (key, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, ...o }); LATE.push([m, key]); return m; };
const lateE = (key, k = 1, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: k, roughness: .7, ...o }); LATE.push([m, key, "emissiveMap"]); return m; };
function sunGlow(dir, c, k = 1) { skyU.uGlowD.value.set(...dir); skyU.uGlowC.value.set(c); skyU.uGlow.value = k; }
const F2 = (w, p) => (PORT ? p : w);
const BOXG = new THREE.BoxGeometry(1, 1, 1);
const SNOWW = 0xeef2f8;
const flameM = new THREE.MeshBasicMaterial({ color: 0xffb040, transparent: true, opacity: .9, depthWrite: false, blending: THREE.AdditiveBlending });
const flameM2 = new THREE.MeshBasicMaterial({ color: 0xff5a1a, transparent: true, opacity: .85, depthWrite: false, blending: THREE.AdditiveBlending });

// ---------------------------------------------------------------- falling snow: small cubes in a box that follows the camera
const SNOW_N = 1400;
const snowM = new THREE.MeshBasicMaterial({ color: 0xf6f8ff, transparent: true, opacity: .8, depthWrite: false });
const SNOW = new THREE.InstancedMesh(BOXG, snowM, SNOW_N); SNOW.frustumCulled = false; SNOW.visible = false; scene.add(SNOW);
const wrapS = (v, s) => ((((v + s) % (2 * s)) + 2 * s) % (2 * s)) - s;
function snowfall(k = 1, o = {}) {      // call after the camera is set. o.size: half-size of the box; o.speed; o.wind (sideways drift)
  SNOW.visible = k > 0; if (!SNOW.visible) return;
  snowM.opacity = Math.min(.95, .8 * k); snowM.color.set(o.c ?? 0xf6f8ff);
  const sz = o.size ?? 7, sp = o.speed ?? 1.3, wind = o.wind ?? .6, s = (o.scale ?? 1) * .05;
  camera.getWorldDirection(V2);
  const cx = camera.position.x + V2.x * sz * .9, cy = camera.position.y + V2.y * sz * .5, cz = camera.position.z + V2.z * sz * .9;
  for (let i = 0; i < SNOW_N; i++) {
    const f = .7 + hash(i * 9.1) * .6, yy = wrapS(hash(i + 3.3) * 2 * sz - NOW * sp * f, sz);
    PP.set(cx + wrapS((hash(i) - .5) * 2 * sz + NOW * wind * f + Math.sin(NOW * (1 + hash(i)) + i) * .25, sz), cy + yy, cz + wrapS((hash(i + 7.7) - .5) * 2 * sz + Math.cos(NOW * .8 + i) * .2, sz));
    const ddx = PP.x - camera.position.x, ddy = PP.y - camera.position.y, ddz = PP.z - camera.position.z;
    if (ddx * ddx + ddy * ddy + ddz * ddz < (o.near ?? 1.4) ** 2) PP.y -= 1e4;
    M4.compose(PP, Q.identity(), SC.set(s, s, s)); SNOW.setMatrixAt(i, M4);
  }
  SNOW.instanceMatrix.needsUpdate = true;
}

// ---------------------------------------------------------------- blocky snowy pines (instanced boxes): a trunk, four tiers, a cap of snow on each
function pines(parent, spots, o = {}) {
  const n = spots.length, tiers = [[2.3, 1.3, 1.5], [1.75, 1.15, 2.6], [1.15, 1.0, 3.55], [.6, .8, 4.3]];
  const trunk = new THREE.InstancedMesh(BOXG, pm(0x4a3426, { roughness: .9 }), n);
  const tier = tiers.map(() => new THREE.InstancedMesh(BOXG, pm(o.leaf ?? 0x26422f, { roughness: .9 }), n));
  const cap = tiers.map(() => new THREE.InstancedMesh(BOXG, pm(0xf0f4fa, { roughness: .85 }), n));
  spots.forEach(([x, z, s = 1], i) => {
    const y0 = o.gy ? o.gy(x, z) : 0; Q.setFromAxisAngle(UPV, hash(i * 3.1 + (o.seed ?? 0)) * 1.5);
    M4.compose(PP.set(x, y0 + .7 * s, z), Q, SC.set(.34 * s, 1.4 * s, .34 * s)); trunk.setMatrixAt(i, M4);
    tiers.forEach(([w, h, y], j) => {
      M4.compose(PP.set(x, y0 + y * s, z), Q, SC.set(w * s, h * s, w * s)); tier[j].setMatrixAt(i, M4);
      M4.compose(PP.set(x, y0 + (y + h * .5) * s, z), Q, SC.set(w * s * .86, h * s * .24, w * s * .86)); cap[j].setMatrixAt(i, M4);
    });
  });
  for (const m of [trunk, ...tier, ...cap]) { m.castShadow = o.cast ?? true; m.receiveShadow = true; m.frustumCulled = false; parent.add(m); }
}
const SKYG = grp(WORLD);
const CL_DAY = cloudField(SKYG, 40, [-900, 900], [110, 140], [-900, 900], 18, 0xf0f2f6, 3);
const CL_GREY = cloudField(SKYG, 70, [-900, 900], [70, 100], [-900, 900], 20, 0xaab2bc, 13);
const CL_SETS = [CL_DAY, CL_GREY];

// ---------------------------------------------------------------- Kholat Syakhl: one heightfield of snow, the tent at the origin
const CDX = 12, CDZ = 150, RVX = -20, RVZ = 174;
function HM(x, z) {                                     // the slope: falls toward +z, a dome above the tent, a ravine below the cedar
  let y = -.17 * z - .0005 * x * x + 9 * Math.exp(-(((z + 120) / 70) ** 2)) * Math.exp(-((x / 90) ** 2));
  y += .5 * Math.sin(x * .05 + z * .03) + .35 * Math.sin(x * .13 - z * .07) + .18 * Math.sin(x * .31 + z * .23);
  y -= 4.2 * Math.exp(-(((x - RVX) / 4.5) ** 2)) * ss(z, 150, 162) * (1 - ss(z, 196, 212));
  return y;
}
const hm3 = (x, dy, z) => [x, HM(x, z) + dy, z];
const MTN = grp(WORLD);
{ const g = new THREE.PlaneGeometry(560, 560, 170, 170); g.rotateX(-Math.PI / 2); g.translate(0, 0, 40);
  const p = g.attributes.position, c = new Float32Array(p.count * 3), col = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), y = HM(x, z); p.setY(i, y);
    const rock = z < -25 && Math.abs(x) > 9 && Math.sin(x * .09 + z * .05) + Math.sin(x * .21 - z * .17) > 1.25;
    const gully = 4.2 * Math.exp(-(((x - RVX) / 4.5) ** 2)) * ss(z, 150, 162) * (1 - ss(z, 196, 212)) > .8;
    col.set(rock ? 0xc2c8d2 : gully ? 0xd6e0ec : hash(Math.floor(x * .5) * 7.1 + Math.floor(z * .5) * 3.3) > .72 ? 0xe2e9f2 : SNOWW); c.set([col.r, col.g, col.b], i * 3);
  }
  g.setAttribute("color", new THREE.BufferAttribute(c, 3)); g.computeVertexNormals();
  const o = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .88, flatShading: true })); o.receiveShadow = true; o.frustumCulled = false; MTN.add(o); }
for (let i = 0; i < 46; i++) {                          // stones on the upper slope, away from the tent and the climb
  const x = (hash(i * 3.7) - .5) * 130, z = -20 - hash(i * 5.3) * 110; if (Math.abs(x) < 12) continue;
  const r = .6 + hash(i * 7.1) * 1.4, o = ico(r, 0, pm(0x6a6e76, { roughness: .9, flatShading: true }), x, HM(x, z) + r * .25, z, MTN); o.scale.y = .6; o.rotation.y = hash(i) * 3;
}
const PEAKS = grp(MTN);
for (let i = 0; i < 16; i++) {                          // the far Urals: low white domes all round
  const a = i / 16 * 6.283 + hash(i) * .3, r = 330 + hash(i * 3) * 140, s = 50 + hash(i * 5) * 50;
  const o = ico(1, 1, pm(i % 3 ? 0xe4eaf2 : 0xcdd6e2, { roughness: .95, flatShading: true }), Math.sin(a) * r, -60, 40 + Math.cos(a) * r, PEAKS, false); o.scale.set(s * 1.6, s * (.5 + hash(i * 7) * .4), s * 1.2);
}
{ const sp = [];                                        // the forest below the tree line, with room at the cedar and the ravine
  for (let gx = -230; gx <= 230; gx += 6.4) for (let gz = 132; gz <= 330; gz += 6.4) {
    const x = gx + (hash(gx * 3.1 + gz) - .5) * 4.4, z = gz + (hash(gx + gz * 1.7) - .5) * 4.4;
    if (z < 136 + 5 * Math.sin(x * .05)) continue;
    if (Math.hypot(x - CDX, z - CDZ) < 12) continue;
    if (Math.abs(x - RVX) < 9 && z > 150 && z < 206) continue;
    if (x > RVX - 9 && x < CDX + 14 && z > 136 && z < 184) continue;
    sp.push([x, z, .9 + hash(x * 2.3 + z) * .7]);
  }
  pines(MTN, sp, { gy: HM, seed: 5, cast: false }); }
// ---- the cedar at the edge of the trees: a tall trunk, a broad crown, branches snapped off up to 5 m; the ashes of the fire
const CEDAR = grp(MTN, CDX, HM(CDX, CDZ), CDZ);
{ cyl(.5, .8, 15, 0x5a4232, 0, 7.5, 0, 9, CEDAR);
  for (let i = 0; i < 16; i++) { const a = hash(i * 3) * 6.28, r = 1.0 + hash(i * 5) * 1.8, y = 7 + hash(i * 7) * 7.5, s = 1.5 + hash(i * 9) * 1.2;
    const o = ico(s, 1, pm(0x2a4632, { roughness: .9, flatShading: true }), Math.sin(a) * r, y, Math.cos(a) * r, CEDAR); o.scale.y = .62;
    if (i % 2) { const c = ico(s * .8, 1, pm(0xeef2f8, { flatShading: true }), Math.sin(a) * r, y + s * .42, Math.cos(a) * r, CEDAR); c.scale.y = .22; } }
  for (let i = 0; i < 8; i++) { const a = i * 2.3 + .6, y = 2.0 + i * .42, g = grp(CEDAR, 0, y, 0, a);
    const b = cyl(.08, .11, .75, 0x6a5040, 0, 0, .7, 6, g); b.rotation.x = Math.PI / 2 - .2; ico(.1, 0, 0xe0c898, 0, .08, 1.06, g); } }
const FIREP = grp(MTN, CDX - 1.4, HM(CDX - 1.4, CDZ - 2.2) + .02, CDZ - 2.2);
{ cyl(1.0, 1.0, .06, 0x2a2624, 0, 0, 0, 16, FIREP); for (let i = 0; i < 4; i++) { const l = bx(.18, .16, 1.2, 0x1c1816, (hash(i) - .5) * .8, .1, (hash(i * 3) - .5) * .6, FIREP); l.rotation.y = i * .8; }
  for (let i = 0; i < 7; i++) { const x = (hash(i * 11) - .5) * 5, z = -1.6 - hash(i * 13) * 2.4, g = grp(FIREP, x, 0, z, hash(i) * 3);
    rod([0, .05, -.7], [0, .05, .7], .05, 0x5a4232, g); for (let k = 0; k < 3; k++) { const n = ico(.32, 0, pm(0x2e4a36, { flatShading: true }), (k - 1) * .1, .12, (k - 1) * .4, g); n.scale.y = .4; } } }
// ---- the footprints: eight trails of raised snow (the pressed snow stayed when the wind blew the rest away)
const TRAILS = [-2.6, -1.8, -1.0, -.25, .5, 1.25, 2.0, 2.8];
const trailX = (i, z) => TRAILS[i] + Math.sin(z * .035 + i * 1.7) * 1.3 + z * (i - 3.5) * .004;
const PRINTS = (() => { const L = [];
  TRAILS.forEach((x0, i) => { for (let z = 2.8, k = 0; z < 137; z += .62, k++) L.push([trailX(i, z) + (k % 2 ? .13 : -.13), z, i]); });
  const im = new THREE.InstancedMesh(new RoundedBoxGeometry(.22, .16, .34, 1, .05), pm(0xf8fafd, { roughness: .8 }), L.length);
  L.forEach(([x, z, i], j) => { Q.setFromAxisAngle(UPV, Math.cos(z * .035 + i * 1.7) * .05); M4.compose(PP.set(x, HM(x, z) + .05, z), Q, SC.set(1, .7 + hash(j) * .7, 1)); im.setMatrixAt(j, M4); });
  im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; MTN.add(im); return im; })();
// ---- the red flags where hikers were found (between the cedar and the tent, and two at the cedar)
const flagM = pm(0xd8302a, { side: DS, roughness: .7 });
function flag(x, z) { const g = grp(MTN, x, HM(x, z), z); rod([0, 0, 0], [0, 1.4, 0], .025, 0x3a2e24, g); const f = plane(.46, .3, flagM, .23, 1.24, 0, 0, 0, g); f.castShadow = true; g.userData.f = f; return g; }
const FLAGS = [[9, 120], [6, 102], [4, 87]].map(([x, z]) => flag(x, z));
const FLAGC = [[CDX - 2.6, CDZ - 3.2], [CDX - .4, CDZ - 3.8]].map(([x, z]) => flag(x, z));
function flags(t, s = 1, list = [...FLAGS, ...FLAGC]) { list.forEach((g, i) => { g.visible = true; g.scale.setScalar(s); g.userData.f.rotation.y = Math.sin(t * 3.1 + i * 1.7) * .35; }); }
// ---- the ravine in May: the gully filled with snow, a trench dug down four metres, the floor of branches at the bottom
const RVB = HM(RVX, RVZ), RAV = grp(MTN, RVX, RVB, RVZ); RAV.rotation.x = .168;
const ravY = (dz, ly = 0) => RVB + ly - dz * .17;
{ for (const s of [-1, 1]) { bx(8, 6, 11, 0xe6edf5, s * 5.05, 1, .3, RAV); for (let i = 0; i < 6; i++) ico(.55 + hash(i * 5 + s) * .35, 0, 0xeef2f8, s * (1.35 + hash(i + s * 3) * .4), 4.05, -4.2 + i * 1.8, RAV); }
  bx(18, 6, 1.6, 0xe6edf5, 0, 1, 5.2, RAV);
  plane(2.1, 7.8, pm(0x5a6a78, { roughness: .3 }), 0, .03, .3, -Math.PI / 2, 0, RAV);
  for (let i = 0; i < 8; i++) cyl(.05, .05, .5, i % 2 ? 0xf4f2ee : 0xc8302a, .7, .25 + i * .5, -2.4, 6, RAV); }
const DEN = grp(RAV, 0, .04, -1.0);
{ for (let i = 0; i < 9; i++) { const b = bx(.07, .07, 2.2, 0x6a4c34, -.8 + i * .2, .04, 0, DEN); b.rotation.y = (hash(i) - .5) * .2; }
  for (let i = 0; i < 14; i++) { const n = ico(.34, 0, pm(0x2e4a36, { flatShading: true }), (hash(i * 3) - .5) * 1.7, .14, (hash(i * 5) - .5) * 2.0, DEN); n.scale.y = .35; n.rotation.y = hash(i) * 3; } }
const MELT = grp(MTN);                                  // May: dark ground showing through in patches
for (let i = 0; i < 40; i++) { const x = RVX - 30 + hash(i * 3.3) * 70, z = 112 + hash(i * 5.7) * 90; if (Math.abs(x - RVX) < 5 && z > 160 && z < 196) continue; const o = ico(1.2 + hash(i) * 2.2, 0, pm(0x5a5444, { roughness: 1, flatShading: true }), x, HM(x, z) - .1, z, MTN); o.scale.y = .12; MELT.add(o); }
// ---- the memorial at the pass
const MEMX = -26, MEMZ = -18, MEMY = HM(MEMX, MEMZ), MEM = grp(MTN, MEMX, MEMY, MEMZ, .25);
{ const r = ico(2.3, 1, pm(0x4a4c52, { roughness: .9, flatShading: true }), 0, 1.6, 0, MEM); r.scale.set(1.15, 1.2, .8);
  rb(2.0, 1.4, .3, .06, 0x2a2a2e, 0, 1.9, 1.92, MEM); plane(1.8, 1.2, lateM("plaque", { roughness: .5, metalness: .3 }), 0, 1.9, 2.08, 0, 0, MEM);
  for (let i = 0; i < 7; i++) { ico(.12, 0, [0xd8302a, 0xf0c040, 0xf4f2ee][i % 3], -.8 + i * .26, .12, 2.1 + hash(i) * .3, MEM); rod([-.8 + i * .26, 0, 2.1], [-.8 + i * .26, .1, 2.1], .015, 0x3a6a3a, MEM); }
  [-2.7, -1.8, 1.8, 2.7].forEach((x, i) => ico(.4 + hash(i) * .3, 0, pm(0x5a5c62, { flatShading: true }), x, .2, 1.2 + hash(i * 3) * .6, MEM)); }
// ---- the rock the yeti peeks from (the theories shot)
const YROCK = grp(MTN, 1.8, HM(1.8, 12), 12); { const r = ico(1.4, 1, pm(0x5a5e66, { roughness: .9, flatShading: true }), 0, .8, 0, YROCK); r.scale.set(1.2, 1.1, .9); const c = ico(1.1, 1, pm(SNOWW, { flatShading: true }), 0, 1.75, 0, YROCK); c.scale.set(1.2, .3, .9); }

// ---------------------------------------------------------------- the tent: canvas on poles, ridge along x, the doorway end at -x; cut on the downhill (+z) side
const TW_ = 6.0, TH_ = 2.2, TD_ = 3.2, TY = HM(0, 0) - .1, TTH = Math.atan2(TD_ / 2, TH_);
const TENT = grp(MTN, 0, TY, 0);
bx(TW_ + 1.6, 1.4, TD_ + 1.8, SNOWW, 0, -.7, 0, TENT);
const canvasM = new THREE.MeshStandardMaterial({ color: 0xb4a27a, roughness: .92, side: DS, emissive: 0xffa850, emissiveIntensity: 0 });
function seeThru(on) {                                   // the canvas made see-through, a dollhouse view into the tent
  if (canvasM.transparent === on) return; canvasM.transparent = on; canvasM.opacity = on ? .22 : 1; canvasM.depthWrite = !on; canvasM.needsUpdate = true;
}
const CANV = grp(TENT);
{ const m = new THREE.Mesh(prismG(TW_, TH_, TD_), canvasM); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; CANV.add(m);
  for (const s of [-1, 1]) { rod([s * (TW_ / 2 + .06), 0, -1.0], [s * (TW_ / 2 + .06), TH_ + .2, 0], .04, 0x3a3a3a, CANV, true); rod([s * (TW_ / 2 + .06), 0, 1.0], [s * (TW_ / 2 + .06), TH_ + .2, 0], .04, 0x3a3a3a, CANV, true);
    rod([s * (TW_ / 2 + .06), TH_ + .15, 0], [s * (TW_ / 2 + 1.9), 0, 0], .012, 0xd8d0b8, CANV); bx(.08, .4, .08, 0x5a4a3a, s * (TW_ / 2 + 1.95), .1, 0, CANV); } }
const INSIDE = grp(TENT);
{ bx(TW_ - .2, .04, TD_ - .4, 0x7a6a52, 0, .02, 0, INSIDE, false);
  for (let i = 0; i < 9; i++) { const x = -2.5 + i * .62, c = i % 3 ? 0x2a2420 : 0x5a5650; for (const s of [-1, 1]) { const b = rb(.16, .24, .34, .05, c, x + s * .09, .12, 1.05 + (i % 2) * .12, INSIDE); b.rotation.y = (hash(i * 3 + s) - .5) * .5; } }
  for (let i = 0; i < 6; i++) { const b = rb(.95, .16, .7, .07, [0x4a3a2e, 0x2e3a4a, 0x5a4a3a, 0x3a4a3a, 0x6a3a32, 0x4a4a52][i], -2.4 + i * .95, .12, -.75, INSIDE); b.rotation.y = (hash(i) - .5) * .3; }
  for (let i = 0; i < 3; i++) rb(.55, .7, .4, .08, [0x5a6a4a, 0x7a5a3a, 0x4a5a6a][i], 2.55, .36, -.6 + i * .6, INSIDE);
  for (let i = 0; i < 4; i++) cyl(.09, .09, .16, 0x9aa0a8, -.6 + i * .24, .1, .3, 10, INSIDE); rb(.5, .2, .26, .1, 0xb88a4a, .6, .12, .25, INSIDE);
  sheet(INSIDE, .34, .46, "diary", -1.4, .06, .35, .3); }
const BURY = grp(TENT);                                 // the snow on the tent when it was found, and the sag
for (let i = 0; i < 16; i++) { const x = -3 + (i % 8) * .86 + hash(i) * .3, up = i < 8; const o = ico(1, 1, pm(SNOWW, { flatShading: true }), x, up ? .5 + hash(i * 3) * .5 : 1.75, up ? -1.25 : -.2, BURY); o.scale.set(.75, up ? .55 : .28, up ? .7 : .55); }
const slitM = new THREE.MeshStandardMaterial({ color: 0x0a0806, emissive: 0xffc070, emissiveIntensity: 0, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2 });
const faceAt = (x, y) => [x, y, (TD_ / 2) * (1 - y / TH_) + .015];
const SLITS = [[-1.6, 1.55, 1.25], [-.3, 1.75, 1.6], [1.25, 1.45, 1.0]].map(([x, y, L]) => {
  const p = grp(TENT, ...faceAt(x, y)); p.rotation.x = -TTH; plane(.07, L, slitM, 0, -L / 2, 0, 0, 0, p); p.userData.L = L; return p; });
const TEAR = (() => { const p = grp(TENT, ...faceAt(1.25, 1.0)); p.rotation.x = -TTH; plane(.42, .6, slitM, 0, 0, .002, 0, 0, p); return p; })();
const KNIFE = (() => { const k = grp(TENT, ...faceAt(-.3, 1.75)); k.rotation.x = -TTH; const b = grp(k); bx(.03, .08, .36, pm(0xd8dde4, { metalness: .6, roughness: .25 }), 0, 0, .1, b, false); k.userData.b = b; return k; })();
function tentState(s, k = 1) {     // pitched | rise (k 0..1) | cut | buried | collapsed (k 0..1) | none
  TENT.visible = s !== "none"; BURY.visible = s === "buried"; INSIDE.visible = s !== "rise";
  const cut = s === "cut" || s === "buried" || s === "collapsed"; SLITS.forEach((p) => { p.visible = cut; p.scale.y = 1; }); TEAR.visible = cut; KNIFE.visible = false;
  CANV.scale.set(1, s === "buried" ? .82 : s === "rise" ? lerp(.12, 1, k) : s === "collapsed" ? lerp(1, .5, k) : 1, 1); CANV.position.set(0, 0, 0);
  canvasM.emissiveIntensity = 0; slitM.emissiveIntensity = 0;
}

// ---------------------------------------------------------------- the people: nine hikers and Yudin; the searchers; the doctor; old Yudin; a yeti (theory only)
const hp = (F, w, h, d, r, c, x, y, z, parent = F.head) => { const o = rb(w, h, d, r, c, x, y, z, parent); o.frustumCulled = false; return o; };
function kit(F, o = {}) {        // knit cap or fur hat, a backpack, skis on the feet, poles in the hands
  F.cap = grp(F.head);
  if (o.ush) { hp(F, HW + .16, .3, HD + .14, .12, o.ush, 0, HH + .12, -.01, F.cap); for (const s of [-1, 1]) hp(F, .1, .32, .34, .05, o.ush, s * (HW / 2 + .08), HH * .55, -.02, F.cap); hp(F, HW + .1, .12, .08, .04, o.ush, 0, HH + .03, HD / 2 + .06, F.cap); }
  else { hp(F, HW + .1, .24, HD + .1, .1, o.cap ?? 0xb83a2a, 0, HH + .1, -.01, F.cap); hp(F, HW + .13, .08, HD + .13, .04, o.band ?? 0xf2efe8, 0, HH + .01, -.01, F.cap); ico(.1, 0, o.band ?? 0xf2efe8, 0, HH + .28, -.02, F.cap).frustumCulled = false; }
  F.pack = grp(F.torso); hp(F, .7, .8, .32, .08, o.pack ?? 0x5a6a4a, 0, .45, -TD / 2 - .16, F.pack); hp(F, .74, .18, .3, .08, 0x7a6a52, 0, .92, -TD / 2 - .16, F.pack);
  F.skis = F.leg.map((l) => { const g = grp(l); hp(F, .2, .05, 2.3, .02, o.ski ?? 0x8a5a32, 0, -LEG + .02, .25, g); const tip = hp(F, .2, .05, .34, .02, o.ski ?? 0x8a5a32, 0, -LEG + .1, 1.47, g); tip.rotation.x = -.5; return g; });
  F.poles = F.arm.map((a) => { const g = grp(a); rod([0, -.62, .04], [0, -2.0, -.3], .025, 0x2e2e32, g); ico(.07, 0, 0x2e2e32, 0, -1.92, -.28, g).frustumCulled = false; return g; });
  return F;
}
function gearOn(F, o = {}) { F.cap.visible = o.cap ?? true; F.pack.visible = !!o.pack; F.skis.forEach((g) => (g.visible = !!o.skis)); F.poles.forEach((g) => (g.visible = !!o.poles)); }
const SKIN = [0xf2c9a0, 0xe8b890, 0xf0c8a4, 0xe0b088, 0xf2cfae, 0xd8a47c];
const HIKS = [   // Igor Dyatlov, Zina, Lyuda, Kolevatov, Rustem, Krivonischenko, Doroshenko, Thibeaux-Brignolle, Zolotaryov
  [0x8a3a32, "short", 0x5a3a20, 0xf2efe8, 0x2a4a7a], [0x3a5a8a, "long", 0x6a4a2a, 0xd8302a, 0xf2efe8], [0x6a8a5a, "long", 0x2a1a10, 0xf0c040, 0xb83a2a],
  [0x5a5a62, "short", 0x3a2a1a, 0x2a4a7a, 0xf2efe8], [0x2e4a6a, "short", 0x1a1410, 0xb83a2a, 0x1a1a1a], [0x7a6a4a, "short", 0x6a4a2a, 0x3a6a3a, 0xf0c040],
  [0x4a3a2a, "short", 0x2a1a10, 0xf2efe8, 0xb83a2a], [0x8a7a6a, "short", 0x3a2a1a, 0x5a3a6a, 0xf2efe8], [0x3a4a3a, "short", 0x2a2a2a, 0x8a5a2a, 0x2a2a2a]];
const HIK = HIKS.map(([top, hair, hairC, cap, band], i) => kit(makeBlock({ top, sleeve: top, pants: 0x2a2e3a, skin: SKIN[i % 6], hair, hairC, shoe: 0x2a2420, seed: 100 + i }), { cap, band, pack: [0x5a6a4a, 0x7a5a3a, 0x4a5a6a][i % 3] }));
const IGOR = HIK[0];
const YUD = kit(makeBlock({ top: 0x9a6a3a, sleeve: 0x9a6a3a, pants: 0x2a2e3a, skin: 0xf0c8a4, hair: "short", hairC: 0x4a3020, shoe: 0x2a2420, seed: 110 }), { cap: 0x2a4a7a, band: 0xf0c040 });
const SRCH = [0, 1, 2, 3, 4, 5].map((i) => kit(makeBlock({ top: [0x3a3a3a, 0x4a4238, 0x2e3a2e, 0x3a3a44, 0x4a3a2e, 0x3a4440][i], coat: [0x3a3a3a, 0x4a4238, 0x2e3a2e, 0x3a3a44, 0x4a3a2e, 0x3a4440][i], pants: 0x2a2a2e,
  skin: SKIN[(i + 2) % 6], hair: "short", hairC: [0x3a2a1a, 0x6a4a2a, 0x1a1410, 0x8a5a2a, 0x2a1a10, 0x5a3a20][i], shoe: 0x1e1a18, seed: 120 + i }), { ush: [0x6a5038, 0x4a4a4e, 0x7a6048, 0x5a4a3a, 0x3a3a3e, 0x6a5a48][i], pack: 0x4a5040 }));
const PROBE = SRCH.map((F) => { const g = grp(F.arm[0]); const d = [0, Math.cos(.5), Math.sin(.5)]; rod([0, -.66 - d[1] * 1.8, .05 - d[2] * 1.8], [0, -.66 + d[1] * 1.1, .05 + d[2] * 1.1], .022, 0x8a7a5a, g); g.visible = false; return g; });
function shovel(F) { const g = grp(F.arm[0]); rod([0, -.5, .1], [0, -1.6, .5], .03, 0x6a4a2a, g); const b = bx(.3, .04, .36, pm(0x7a7e84, { metalness: .4, roughness: .5 }), 0, -1.68, .58, g); b.rotation.x = -.35; g.visible = false; return g; }
const SHOV = new Map([...[3, 4, 6].map((i) => [HIK[i], shovel(HIK[i])]), [SRCH[0], shovel(SRCH[0])], [SRCH[4], shovel(SRCH[4])]]);
const FLASH = (() => { const g = grp(IGOR.arm[1], 0, -.7, .1); cyl(.06, .06, .28, 0x2a2a2e, 0, 0, .1, 8, g).rotation.x = Math.PI / 2; const l = cyl(.065, .065, .02, 0, 0, 0, .25, 10, g); l.rotation.x = Math.PI / 2; l.material = em(0xfff4d8, 3); g.visible = false; return g; })();
const DIARY = [HIK[1], HIK[5]].map((F) => { const s = plane(.32, .42, lateM("diary", { side: DS }), 0, -.74, .2, -1.1, 0, F.arm[0]); s.visible = false; return s; });
const BREAD = rb(.3, .16, .16, .07, 0xc89048, 0, -.74, .12, HIK[2].arm[1]); BREAD.visible = false;
const DOC = makeBlock({ top: 0xf2f2ee, coat: 0xf2f2ee, shirt: 0xdde4ee, tie: 0x3a4a6a, pants: 0x3a3a44, skin: 0xe8c0a0, hair: "short", hairC: 0x8a8a8a, shoe: 0x2a2a2a, seed: 140 });
const OLDY = makeBlock({ top: 0x6a5a48, sleeve: 0x6a5a48, shirt: 0xe8e4d8, pants: 0x3a3a40, skin: 0xe8c0a0, hair: "short", hairC: 0xdcdcd8, shoe: 0x2a2420, seed: 150 });
const OPHOTO = plane(.36, .27, lateM("yphoto", { side: DS }), 0, -.74, .16, -1.25, 0, OLDY.arm[1]);
const YETI = makeBlock({ top: 0xe6e6ea, sleeve: 0xe6e6ea, pants: 0xdedee4, skin: 0xd4d4dc, hair: "short", hairC: 0xf0f0f4, shoe: 0xc8c8d0, seed: 160, scale: 1.3 });
const PEOPLE = [...HIK, YUD, ...SRCH];

// ---------------------------------------------------------------- the forest trail and the night camp (x 1500)
const FX = 1500, FOR = grp(WORLD, FX, 0, 0);
{ const gm = pm(SNOWW, { roughness: .9 }); const gp = plane(420, 420, gm, 0, 0, 40, -Math.PI / 2, 0, FOR); gp.receiveShadow = true;
  for (const s of [-.35, .35]) plane(.16, 240, pm(0xd8e0ec, { roughness: .9 }), s, .01, 40, -Math.PI / 2, 0, FOR);
  for (let i = 0; i < 60; i++) { const x = (hash(i * 3) - .5) * 70, z = -60 + hash(i * 5) * 200; if (Math.abs(x) < 6) continue; const m = ico(1.2 + hash(i) * 1.6, 1, pm(SNOWW, { flatShading: true }), x, 0, z, FOR); m.scale.y = .3; }
  const sp = []; for (let gz = -80; gz < 200; gz += 4.2) for (let gx = -60; gx <= 60; gx += 4.2) { const x = gx + (hash(gx + gz * 3.1) - .5) * 3, z = gz + (hash(gx * 1.7 + gz) - .5) * 3;
    if (Math.abs(x) < 5.5 || (Math.hypot(x - 20, z - 70) < 11) || (z < 8 && Math.abs(x) < 40)) continue; sp.push([x, z, 1.0 + hash(x + z * 2.3) * .8]); }
  pines(FOR, sp, { seed: 11 }); }
const CAMP = grp(FOR, 20, 0, 70);
const CFL = []; { for (let i = 0; i < 4; i++) { const l = bx(.2, .2, 1.4, 0x3a2a1e, 0, .1, 0, CAMP); l.rotation.y = i * .8; }
  for (let i = 0; i < 7; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.22 + hash(i) * .2, .7 + hash(i * 3) * .6, 6), i % 3 ? flameM : flameM2); c.position.set((hash(i * 5) - .5) * .5, .4, (hash(i * 7) - .5) * .5); CAMP.add(c); CFL.push(c); }
  for (const [x, z, ax] of [[-2.3, .2, 1], [2.3, -.2, 1], [0, 2.4, 0]]) { const l = cyl(.24, .24, 3.2, 0x5a4232, x, .24, z, 8, CAMP); if (ax) l.rotation.set(Math.PI / 2, 0, 0); else l.rotation.set(0, 0, Math.PI / 2); }
  const tc = new THREE.Mesh(prismG(4.4, 1.8, 2.6), pm(0xb4a27a, { side: DS, roughness: .9 })); tc.position.set(-1.5, 0, 6.8); tc.castShadow = true; CAMP.add(tc);
  for (let i = 0; i < 6; i++) rod([3.2 + i * .3, 0, 5.2], [3.1 + i * .3, 2.2, 5.1], .04, 0x8a5a32, CAMP, true); }
function burn(t, k = 1) { CFL.forEach((c, i) => { const f = .7 + .3 * Math.sin(t * (7 + i) + i * 2) + .2 * hash(Math.floor(t * 12) + i); c.scale.set(k, f * k, k); c.position.y = .35 * f * k; }); }

// ---------------------------------------------------------------- the abandoned settlement where Yudin turned back (x 3000)
const VX = 3000, VIL = grp(WORLD, VX, 0, 0);
const logT = pix(256, 256, (g, w, h) => { g.fillStyle = "#6a4c34"; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 32) { g.fillStyle = "rgba(30,18,8,.55)"; g.fillRect(0, y, w, 5); g.fillStyle = "rgba(150,110,70,.25)"; g.fillRect(0, y + 8, w, 6); } });
function hut(x, z, ry, s = 1) {
  const g = grp(VIL, x, 0, z, ry); g.scale.setScalar(s); const m = new THREE.MeshStandardMaterial({ map: rep(logT, 2, 1), roughness: .9 });
  const b = new THREE.Mesh(BOXG, m); b.scale.set(5, 2.6, 4); b.position.y = 1.3; b.castShadow = b.receiveShadow = true; g.add(b);
  const r = new THREE.Mesh(prismG(5.8, 1.7, 5.0), pm(SNOWW, { flatShading: true })); r.position.y = 2.6; r.castShadow = true; g.add(r);
  bx(5.9, .14, .14, 0x3a2a1a, 0, 2.62, 2.5, g); bx(5.9, .14, .14, 0x3a2a1a, 0, 2.62, -2.5, g);
  bx(1.0, 1.8, .1, 0x2a1e16, -1.2, .9, 2.02, g); bx(.9, .7, .1, 0x1a2230, 1.2, 1.5, 2.02, g); bx(1.0, .1, .2, 0x4a3424, 1.2, 1.1, 2.08, g);
  const d = ico(1.6, 1, pm(SNOWW, { flatShading: true }), 2.6, .1, 1.4, g); d.scale.y = .35; return g;
}
{ hut(-6, 0, .2); hut(5, -3, -.3); hut(-14, -6, .5, .9); hut(14, 2, -.6, .95);
  const gp = plane(300, 300, pm(SNOWW, { roughness: .9 }), 0, 0, 0, -Math.PI / 2, 0, VIL); gp.receiveShadow = true;
  for (let i = 0; i < 14; i++) { bx(.12, 1.0, .12, 0x4a3424, -10 + i * 1.6, .5, 8, VIL); } bx(22, .1, .08, 0x4a3424, 1, .8, 8, VIL);
  const sp = []; for (let i = 0; i < 260; i++) { const a = hash(i * 1.3) * 6.28, r = 36 + hash(i * 2.7) * 56; sp.push([Math.cos(a) * r, Math.sin(a) * r - 10, 1 + hash(i * 4.1) * .8]); } pines(VIL, sp, { seed: 17 }); }

// ---------------------------------------------------------------- the indoor sets: the desk, the lab, the simulation, Yudin's room (z -3000)
const DESK = deskB(WORLD, 0, -3000, 16, 10);
const OTOR = sheet(DESK, 4.4, 5.86, "otorten", -4.2, .012, -.6, .05);
const CAL = sheet(DESK, 3.2, 3.6, "cal", 1.6, .013, -2.2, -.04), TELE = sheet(DESK, 3.6, 2.24, "tele", 4.9, .016, -1.0, .08);
const FOLD = grp(DESK, 3.0, 0, 2.3, -.06); rb(4.0, .06, 4.9, .02, 0xc8a868, 0, .03, 0, FOLD);
const CASEP = sheet(FOLD, 3.4, 4.5, "casep", 0, .07, 0, .02);
const CLOSEDM = new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0, roughness: .8, depthWrite: false }); LATE.push([CLOSEDM, "closed"]);
const CLOSED = plane(2.4, 1.2, CLOSEDM, -.1, .08, 1.0, -Math.PI / 2, 0, FOLD); CLOSED.rotation.z = .12;
const STAMP = grp(DESK); { cyl(.22, .26, .5, 0x3a2418, 0, .85, 0, 12, STAMP); ico(.3, 1, 0x3a2418, 0, 1.2, 0, STAMP); rb(1.6, .3, .9, .05, 0x2a1a14, 0, .45, 0, STAMP); bx(1.5, .06, .8, 0x8a1a1a, 0, .28, 0, STAMP); }
const LAMPD = lampB(DESK, 6.6, 0, -3.6); LAMPD.scale.setScalar(2.0);
{ const pen = cyl(.05, .05, 1.6, 0x1a1a1a, -1.0, .06, 3.4, 8, DESK); pen.rotation.set(0, 0, Math.PI / 2); pen.rotation.y = .5; }
const LX = 200, LZ = -3000, LAB = grp(WORLD, LX, 0, LZ);
{ roomB(LAB, 12, 9, 3.6, { floor: new THREE.MeshStandardMaterial({ map: rep(checkTex("#c8ccc4", "#a8aca4", 8), 3, 3), roughness: .6 }), wall: pm(0x9ab0a4, { roughness: .8 }), ceil: pm(0xe4e8e4) });
  bx(12, 1.1, .06, 0x6a8a7a, 0, .55, -4.46, LAB, false); rb(3.3, 2.1, .2, .05, 0x2a2e32, -1.0, 2.0, -4.38, LAB); plane(3.0, 1.8, lateE("xray", 1.15), -1.0, 2.0, -4.27, 0, 0, LAB);
  rb(1.6, .14, .6, .05, 0xf4f8ff, 0, 3.5, -1, LAB).material = em(0xf4f8ff, 1.2);
  bx(2.6, .1, 1.4, 0x6a5040, 2.6, 1.0, -1.0, LAB); for (const [x, z] of [[-1.2, -.6], [1.2, -.6], [-1.2, .6], [1.2, .6]]) bx(.1, 1.0, .1, 0x4a3628, 2.6 + x, .5, -1.0 + z, LAB);
  bx(2.4, .9, 1.0, 0x8a9a90, -4.6, .45, -3.6, LAB); for (let i = 0; i < 3; i++) sheet(LAB, .5, .7, "page", -4.9 + i * .5, .91, -3.6, hash(i) - .5); }
const GEIG = grp(LAB, 2.4, 1.05, -1.1, -.3);
{ rb(.9, .5, .6, .06, 0x5a6a4a, 0, .25, 0, GEIG); plane(.5, .3, lateM("gdial"), -.1, .36, .302, -.35, 0, GEIG); bx(.5, .06, .1, 0x2a2a2a, 0, .58, 0, GEIG); bx(.06, .14, .1, 0x2a2a2a, -.22, .52, 0, GEIG); bx(.06, .14, .1, 0x2a2a2a, .22, .52, 0, GEIG); }
const NEEDLE = grp(GEIG, -.1, .27, .32); NEEDLE.rotation.x = -.35; bx(.012, .2, .01, 0xc8202a, 0, .09, 0, NEEDLE, false);
const WAND = grp(LAB); cyl(.07, .07, .7, 0x3a3a3e, 0, 0, 0, 10, WAND).rotation.z = Math.PI / 2;
const SWEAT = rb(1.0, .22, .8, .1, 0x8a3a32, 3.3, 1.16, -.8, LAB);
const SMX = 400, SMZ = -3000, SIM = grp(WORLD, SMX, 0, SMZ);
const gridT = pix(256, 256, (g, w, h) => { g.fillStyle = "#000"; g.fillRect(0, 0, w, h); g.strokeStyle = "#3a7ad8"; g.lineWidth = 3; g.strokeRect(0, 0, w, h); g.strokeStyle = "rgba(58,122,216,.4)"; g.lineWidth = 1; g.beginPath(); g.moveTo(w / 2, 0); g.lineTo(w / 2, h); g.moveTo(0, h / 2); g.lineTo(w, h / 2); g.stroke(); });
{ const fm2 = new THREE.MeshStandardMaterial({ color: 0x06080c, emissive: 0xffffff, emissiveMap: rep(gridT, 24, 24), emissiveIntensity: .7, roughness: .9 }); plane(60, 60, fm2, 0, 0, 0, -Math.PI / 2, 0, SIM);
  const rm = new THREE.MeshStandardMaterial({ color: 0x0a1018, emissive: 0xffffff, emissiveMap: rep(gridT, 6, 4), emissiveIntensity: .5, roughness: .8, side: DS }); const rg = grp(SIM, -4.65, 2.53, 0); rg.rotation.z = -.48; plane(7.8, 6, rm, 0, 0, 0, -Math.PI / 2, 0, rg);
  rb(1.8, .8, 1.0, .2, 0x9aa0a8, 2.4, .4, 0, SIM); }
const SIMC = new THREE.InstancedMesh(BOXG, new THREE.MeshStandardMaterial({ color: 0xdfeaff, emissive: 0x3a6ab8, emissiveIntensity: .35, roughness: .5 }), 240); SIMC.frustumCulled = false; SIMC.castShadow = true; SIM.add(SIMC);
const RMX = 600, RMZ = -3000, ROOM = grp(WORLD, RMX, 0, RMZ);
{ const wp = pix(256, 256, (g, w, h) => { g.fillStyle = "#8a7a5a"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(60,40,20,.22)"; for (let x = 0; x < w; x += 32) for (let y = 0; y < h; y += 32) { g.beginPath(); g.arc(x + 16 + (y % 64 ? 16 : 0), y + 16, 5, 0, 7); g.fill(); } });
  roomB(ROOM, 10, 8, 3.4, { floor: pm(0x5a3a26, { roughness: .6 }), wall: new THREE.MeshStandardMaterial({ map: rep(wp, 4, 1.5), roughness: .9 }), ceil: pm(0xd8d0c0) });
  windowB(ROOM, -.6, 1.9, -3.86, 0, 2.0, 1.7, { frame: 0xe8e0d0 }); bx(1.2, .9, .9, 0x4a3020, 2.8, .45, -2.9, ROOM); lampB(ROOM, 2.8, .9, -2.9).scale.setScalar(1.4);
  bx(2.4, 2.6, .6, 0x4a3020, -3.6, 1.3, -3.6, ROOM); for (let i = 0; i < 12; i++) bx(.14, .5, .4, [0x8a3a32, 0x2a4a6a, 0x6a6a3a, 0x5a3a5a][i % 4], -4.6 + i * .18, 1.95, -3.5, ROOM); for (let i = 0; i < 10; i++) bx(.16, .44, .4, [0x3a5a3a, 0x8a6a3a, 0x3a3a5a][i % 3], -4.5 + i * .2, 1.05, -3.5, ROOM);
  plane(.9, .7, lateM("yphoto"), 2.6, 2.3, -3.955, 0, 0, ROOM); bx(1.0, .8, .04, 0x3a2418, 2.6, 2.3, -3.985, ROOM); }

const SETS = [MTN, SKYG, FOR, VIL, DESK, LAB, SIM, ROOM];
const use = (...g) => g.forEach((s) => (s.visible = true));

// ---------------------------------------------------------------- the canvas textures (made after the fonts load)
function TEXTURES(T) {
  const SERIF = (s) => `${s}px ISerif, serif`, TYPE = (s) => `700 ${s}px JBMono, monospace`;
  const lines = (g, x, y, w, n, step, a = .4) => { g.fillStyle = `rgba(30,26,22,${a})`; for (let i = 0; i < n; i++) g.fillRect(x, y + i * step, w - hash(i * 3 + x) * w * .25, 5); };
  const yeti = (g, x, y, s) => { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = "#3a342c";
    g.fillRect(-40, -30, 80, 90); g.fillRect(-34, -84, 68, 56); g.fillRect(-62, -24, 20, 62); g.fillRect(42, -24, 20, 62); g.fillRect(-34, 60, 26, 34); g.fillRect(8, 60, 26, 34);
    g.fillStyle = "#ece4cf"; g.fillRect(-20, -66, 12, 12); g.fillRect(8, -66, 12, 12); g.fillStyle = "#3a342c"; g.fillRect(-16, -62, 6, 6); g.fillRect(12, -62, 6, 6);
    g.strokeStyle = "#ece4cf"; g.lineWidth = 4; g.beginPath(); g.arc(0, -46, 12, .3, 2.8); g.stroke(); g.restore(); };
  T.otorten = paperTex("otorten", 900, 1200, (g, w, h) => {
    g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(108); g.fillText("Evening Otorten", w / 2, 140);
    g.fillRect(50, 168, w - 100, 6); g.font = TYPE(24); g.fillText("No. 1   ·   FEBRUARY 1, 1959   ·   THE NORTHERN URALS", w / 2, 210); g.fillRect(50, 230, w - 100, 3);
    g.font = FONT(800, 50); g.fillText("SCIENCE:", w / 2, 300); g.fillText("SNOWMEN EXIST", w / 2, 356);
    g.font = TYPE(22); g.fillText("They live in the Northern Urals,", w / 2, 400); g.fillText("near Mount Otorten.", w / 2, 430);
    g.strokeStyle = "#1c1a18"; g.lineWidth = 4; g.strokeRect(80, 460, 340, 360); yeti(g, 250, 650, 1.7);
    lines(g, 460, 470, 380, 14, 26); lines(g, 80, 860, 360, 11, 26); lines(g, 470, 860, 360, 11, 26);
    g.font = FONT(800, 30); g.textAlign = "left"; g.fillText("TODAY'S WEATHER: SNOW", 470, 860 - 30); g.fillText("ON THE TRAIL", 80, 860 - 30);
  }, { bg: "#ece4cf", fold: true });
  T.cal = paperTex("cal", 800, 900, (g, w, h) => {
    g.fillStyle = "#b8282a"; g.fillRect(0, 0, w, 170); g.fillStyle = "#f4efe2"; g.textAlign = "center"; g.font = FONT(800, 86); g.fillText("FEBRUARY", w / 2, 100); g.font = FONT(800, 44); g.fillText("1959", w / 2, 152);
    const D = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]; g.font = FONT(800, 30); D.forEach((d2, i) => { g.fillStyle = i === 6 ? "#b8282a" : "#3a342c"; g.fillText(d2, 70 + i * 110, 230); });
    g.font = FONT(700, 52); for (let n = 1; n <= 28; n++) { const c = (n + 5) % 7, r = Math.floor((n + 5) / 7); const x = 70 + c * 110, y = 320 + r * 118; g.fillStyle = c === 6 ? "#b8282a" : "#2a2622"; g.fillText(String(n), x, y);
      if (n === 12) { g.strokeStyle = "#c8202a"; g.lineWidth = 9; g.beginPath(); g.ellipse(x, y - 18, 58, 46, -.1, 0, 7); g.stroke(); } if (n < 12 && n > 1) { g.strokeStyle = "rgba(40,36,30,.55)"; g.lineWidth = 5; g.beginPath(); g.moveTo(x - 30, y - 40); g.lineTo(x + 30, y + 6); g.stroke(); } }
  }, { bg: "#f4efe2" });
  T.tele = paperTex("tele", 900, 560, (g, w, h) => {
    g.fillStyle = "#3a5a8a"; g.fillRect(0, 0, w, 90); g.fillStyle = "#f4efe2"; g.font = FONT(800, 56); g.textAlign = "center"; g.fillText("TELEGRAM", w / 2, 66);
    g.fillStyle = "#1c1a18"; g.textAlign = "left"; g.font = TYPE(34); ["SVERDLOVSK  .  FEBRUARY 1959", "", "DYATLOV GROUP DUE BACK 12 FEB", "NO WORD RECEIVED", "PLEASE BEGIN SEARCH"].forEach((s, i) => g.fillText(s, 50, 170 + i * 64));
    g.strokeStyle = "rgba(58,90,138,.5)"; g.lineWidth = 3; g.strokeRect(20, 110, w - 40, h - 130);
  }, { bg: "#efe6cf" });
  T.casep = paperTex("casep", 800, 1060, (g, w, h) => {
    g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = TYPE(34); g.fillText("CASE FILE  ·  THE DYATLOV GROUP", w / 2, 100); g.fillRect(60, 124, w - 120, 4);
    g.font = FONT(800, 50); g.fillText("CONCLUSION", w / 2, 220); g.textAlign = "left"; g.font = TYPE(30);
    ["The cause of death of the", "hikers was a compelling", "natural force, which they", "were unable to overcome."].forEach((s, i) => g.fillText(s, 80, 320 + i * 58));
    lines(g, 80, 600, 640, 8, 40, .28); g.font = TYPE(26); g.fillText("MAY 1959", 80, 980);
  }, { bg: "#f2ecdc" });
  T.closed = txt("closed", 512, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = "rgba(196,30,36,.92)"; g.lineWidth = 14; g.strokeRect(20, 30, w - 40, h - 60); g.lineWidth = 4; g.strokeRect(38, 48, w - 76, h - 96);
    g.fillStyle = "rgba(196,30,36,.92)"; g.font = FONT(800, 72); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("CASE CLOSED", w / 2, h / 2 + 4, w - 110); });
  T.diary = paperTex("diary", 240, 320, (g, w, h) => { g.strokeStyle = "rgba(40,40,90,.6)"; g.lineWidth = 3; for (let i = 0; i < 12; i++) { g.beginPath(); g.moveTo(20, 40 + i * 22); for (let x = 20; x < w - 20 - hash(i) * 60; x += 12) g.lineTo(x, 40 + i * 22 + Math.sin(x * .4 + i) * 3); g.stroke(); } }, { bg: "#ece4cf" });
  T.page = paperTex("page", 240, 320, (g, w, h) => lines(g, 24, 30, 190, 16, 17, .35), { bg: "#ece6d8" });
  T.xray = pix(1000, 600, (g, w, h) => {
    g.fillStyle = "#0e1824"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(200,225,245,.85)"; g.lineCap = "round";
    g.save(); g.translate(300, 300); g.lineWidth = 14; g.beginPath(); g.moveTo(0, -220); g.lineTo(0, 220); g.stroke();
    for (let i = 0; i < 7; i++) { const y = -170 + i * 52, wd = 120 + Math.sin(i / 6 * Math.PI) * 60; g.lineWidth = 11; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(0, y); g.quadraticCurveTo(s * wd, y - 30, s * wd * .9, y + 40); g.stroke(); } }
    g.strokeStyle = "#ff9a3a"; g.lineWidth = 6; for (const [x, y] of [[-118, -60], [-112, -8], [-104, 44], [124, 0]]) { g.beginPath(); g.moveTo(x - 14, y - 16); g.lineTo(x + 4, y - 2); g.lineTo(x - 8, y + 8); g.lineTo(x + 12, y + 20); g.stroke(); } g.restore();
    g.save(); g.translate(740, 300); g.strokeStyle = "rgba(200,225,245,.85)"; g.lineWidth = 14; g.beginPath(); g.ellipse(0, -20, 150, 170, 0, 0, 7); g.stroke();
    g.fillStyle = "rgba(200,225,245,.75)"; g.beginPath(); g.ellipse(-55, -10, 34, 40, 0, 0, 7); g.ellipse(55, -10, 34, 40, 0, 0, 7); g.fill();
    g.strokeStyle = "#ff9a3a"; g.lineWidth = 7; g.beginPath(); g.moveTo(-30, -180); g.lineTo(-6, -140); g.lineTo(-24, -110); g.lineTo(4, -70); g.stroke(); g.restore();
    g.fillStyle = "rgba(200,225,245,.7)"; g.font = "700 30px monospace"; g.fillText("1959", 30, 50); });
  T.gdial = pix(400, 240, (g, w, h) => { g.fillStyle = "#f2ecd8"; g.fillRect(0, 0, w, h); g.strokeStyle = "#1c1a18"; g.lineWidth = 4; g.beginPath(); g.arc(w / 2, h - 30, 150, Math.PI * 1.15, Math.PI * 1.85); g.stroke();
    for (let i = 0; i <= 10; i++) { const a = Math.PI * (1.15 + i * .07); g.lineWidth = i % 5 ? 3 : 6; g.beginPath(); g.moveTo(w / 2 + Math.cos(a) * 150, h - 30 + Math.sin(a) * 150); g.lineTo(w / 2 + Math.cos(a) * 128, h - 30 + Math.sin(a) * 128); g.stroke(); }
    g.strokeStyle = "#c8202a"; g.lineWidth = 8; g.beginPath(); g.arc(w / 2, h - 30, 140, Math.PI * 1.68, Math.PI * 1.85); g.stroke(); g.fillStyle = "#1c1a18"; g.font = FONT(800, 30); g.textAlign = "center"; g.fillText("mR/h", w / 2, h - 50); });
  T.plaque = pix(900, 600, (g, w, h) => { g.fillStyle = "#2c2c30"; g.fillRect(0, 0, w, h); g.strokeStyle = "#c8b888"; g.lineWidth = 10; g.strokeRect(24, 24, w - 48, h - 48);
    g.fillStyle = "#e8dcb4"; g.textAlign = "center"; g.font = FONT(800, 64); g.fillText("IN MEMORY OF", w / 2, 150); g.fillText("THE NINE", w / 2, 230); g.font = FONT(700, 40); g.fillText("WHO DIED HERE", w / 2, 300);
    g.fillRect(200, 340, w - 400, 4); g.font = FONT(800, 60); g.fillText("DYATLOV PASS", w / 2, 430); g.font = FONT(800, 52); g.fillText("1959", w / 2, 510); });
  T.yphoto = paperTex("yphoto", 600, 450, (g, w, h) => { g.fillStyle = "#c8bca0"; g.fillRect(24, 24, w - 48, h - 48); g.fillStyle = "#e8e0cc"; g.fillRect(24, 250, w - 48, h - 274);
    for (let i = 0; i < 10; i++) { const x = 70 + i * 50, y = 220 + (i % 2) * 18; g.fillStyle = "#4a4034"; g.fillRect(x - 15, y - 40, 30, 70); g.fillRect(x - 12, y - 66, 24, 24); g.fillStyle = "#6a5a48"; g.fillRect(x - 13, y - 74, 26, 10); }
    g.fillStyle = "#8a8070"; for (let k = 0; k < 6; k++) { g.beginPath(); g.moveTo(60 + k * 90, 140); g.lineTo(90 + k * 90, 70); g.lineTo(120 + k * 90, 140); g.fill(); } }, { bg: "#f2eee4" });
}

// ---------------------------------------------------------------- looks
Object.assign(LOOKS, {
  feb26: { fog: [0xd4dce6, 110, 620], sky: [0x6a88b0, 0xc2d0e0, 0xdfe5ec], hemi: [0xe4ecf8, 0x7a8698, 1.0], sun: [0xfff2e4, 1.3, [-.45, .55, .55]], g: { uSat: .9, uCool: .05, uVig: .3, uGrain: .03 }, bloom: .2, bth: .9 },
  clear: { fog: [0xc8d8ea, 150, 760], sky: [0x2f62b0, 0x9cbce0, 0xdce6f0], hemi: [0xe8f0ff, 0x7a8aa0, .95], sun: [0xffe8d0, 1.9, [-.6, .42, .55]], g: { uSat: 1.0, uVig: .26, uGrain: .025 }, bloom: .22, bth: .9 },
  forest: { fog: [0xc4ccd8, 40, 260], sky: [0x8a9ab4, 0xc4ccd8, 0xd8dce2], hemi: [0xe4eaf4, 0x6a7484, 1.05], sun: [0xfff0e0, 1.2, [-.5, .6, .5]], g: { uSat: .9, uCool: .04, uVig: .32, uGrain: .03 }, bloom: .2, bth: .9 },
  storm: { fog: [0xb8c2ce, 6, 70], sky: [0x9aa4b2, 0xbac2cc, 0xc4ccd6], hemi: [0xd8e0ea, 0x7a8494, 1.05], sun: [0xe8eef8, .5, [.2, .8, .3]], g: { uSat: .72, uCool: .12, uVig: .4, uGrain: .06 }, bloom: .18, bth: .9 },
  grey: { fog: [0xb8c0ca, 120, 640], sky: [0x6a7484, 0xaab2bc, 0xc4cad2], hemi: [0xdde2ea, 0x6a7280, 1.05], sun: [0xe8eef8, .8, [.2, .8, .3]], g: { uSat: .78, uCool: .08, uVig: .36, uGrain: .04 }, bloom: .2, bth: .9 },
  dusk: { fog: [0xb4a0a4, 90, 560], sky: [0x2a3a64, 0xd89a7a, 0xbaa2a2], hemi: [0xe8d0d0, 0x4a4a64, .95], sun: [0xffa070, 1.5, [-.85, .2, .3]], g: { uSat: .96, uWarm: .06, uVig: .38, uGrain: .03 }, bloom: .3, bth: .8 },
  photo: { fog: [0xd4dce6, 110, 620], sky: [0x6a88b0, 0xc2d0e0, 0xdfe5ec], hemi: [0xe4ecf8, 0x7a8698, 1.0], sun: [0xfff2e4, 1.3, [-.45, .55, .55]], g: { uSat: .1, uSepia: .55, uVig: .6, uGrain: .1, uCon: .12 }, bloom: .15, bth: .9 },
  eve: { fog: [0x34446a, 60, 420], sky: [0x0a1430, 0x30507c, 0x56688a], hemi: [0x9aaee0, 0x1a2234, 1.1], sun: [0xb8c8f0, .9, [.3, .6, -.5]], g: { uSat: .86, uCool: .14, uVig: .45, uGrain: .045 }, bloom: .45, bth: .7, stars: .25 },
  night: { fog: [0x0c1424, 50, 380], sky: [0x02040a, 0x0c1426, 0x101a2c], hemi: [0x8a9ac8, 0x10141e, 1.25], sun: [0xa8b8e8, 1.1, [.3, .8, -.4]], g: { uSat: .86, uCool: .16, uVig: .5, uGrain: .05, uCon: .04 }, bloom: .55, bth: .6, stars: .6 },
  theoryN: { fog: [0x161a24, 50, 380], sky: [0x04060c, 0x161c2a, 0x1c2230], hemi: [0x9aa0b8, 0x14161e, 1.25], sun: [0xc8c8e0, 1.1, [.4, .7, -.3]], g: { uSat: .45, uSepia: .32, uVig: .5, uGrain: .06, uCon: .05 }, bloom: .55, bth: .6, stars: .4 },
  may: { fog: [0xc4c8c4, 90, 520], sky: [0x7a8a9a, 0xb8c0c6, 0xccd0ce], hemi: [0xecefec, 0x6a6a5a, 1.1], sun: [0xfff4e0, 1.2, [.4, .7, .4]], g: { uSat: .88, uVig: .32, uGrain: .035 }, bloom: .2, bth: .9 },
  desk: { fog: [0x0a0806, 14, 60], sky: null, hemi: [0x8a7058, 0x140e0a, .5], sun: [0xffe0b8, .9, [-.3, 1, .4]], g: { uSat: .9, uWarm: .14, uVig: .5, uGrain: .04 }, bloom: .4 },
  lab: { fog: [0x101418, 16, 44], sky: null, hemi: [0xe0e8f0, 0x3a3a3a, .95], sun: [0xf0f4ff, .9, [.5, .7, .4]], g: { uSat: .9, uCool: .06, uVig: .42, uGrain: .035 }, bloom: .45, bth: .7 },
  sim: { fog: [0x04080e, 20, 80], sky: null, hemi: [0x6a8ab0, 0x0a0c10, .8], sun: [0xc8e0ff, 1.2, [-.4, .8, .3]], g: { uSat: .85, uCool: .2, uVig: .5, uGrain: .04 }, bloom: .6, bth: .5 },
  room: { fog: [0x1a1410, 14, 40], sky: null, hemi: [0xffe8cc, 0x4a3a2a, .65], sun: [0xfff0d8, .7, [-.9, .5, .2]], g: { uSat: .9, uWarm: .1, uVig: .45, uGrain: .04 }, bloom: .45, bth: .7 },
});
const lk = (k, o) => look({ ...LOOKS[k], ...o });

// ---------------------------------------------------------------- per-shot reset and helpers
function RESET() {
  HIK.forEach((F) => (F.sc = 1));
  baseReset();
  SETS.forEach((s) => (s.visible = false)); CL_SETS.forEach((c) => (c.visible = false));
  FIG.forEach((F) => F.leg.forEach((l) => (l.position.z = 0)));
  PEOPLE.forEach((F) => gearOn(F, {})); PROBE.forEach((g) => (g.visible = false)); SHOV.forEach((g) => (g.visible = false));
  FLASH.visible = false; DIARY.forEach((s) => (s.visible = false)); BREAD.visible = false; OPHOTO.visible = true;
  tentState("pitched"); PRINTS.visible = false; [...FLAGS, ...FLAGC].forEach((g) => { g.visible = false; g.scale.setScalar(1); }); MELT.visible = false; RAV.visible = false; MEM.visible = false; YROCK.visible = false;
  SLAB.visible = false; CRACK.visible = false; [...PUFFS, ...ORBS, ...TRAIL].forEach((s) => (s.visible = false)); CLOSEDM.opacity = 0;
  seeThru(false); SNOW.visible = false; RAIN.visible = false; moonG.visible = false; SHADOW_EXT = 14; grade.uniforms.uFlash.value = 0; skyU.uGlow.value = 0; skyU.uStars.value = 0;
}
function clouds(k) { if (k === "clear" || k === "feb26" || k === "photo") CL_DAY.visible = true; if (k === "grey" || k === "may" || k === "forest") CL_GREY.visible = true; if (k === "dusk") sunGlow([-.85, .14, .3], 0xffa060, 1.1); }
function mtnSet(k, o = {}) {      // the mountain with a look; o.ts: the tent's state; o.prints: the footprints
  use(MTN, SKYG); o.look ? look(o.look) : look(k); clouds(k); SHADOW_EXT = o.shadow ?? 26; GY = HM;
  tentState(o.ts ?? "pitched", o.tk ?? 1); PRINTS.visible = !!o.prints; if (LOOKS[k].stars) skyU.uStars.value = LOOKS[k].stars;
}
function forSet(k, o = {}) { use(FOR, SKYG); o.look ? look(o.look) : look(k); clouds(k); SHADOW_EXT = o.shadow ?? 22; GY = () => 0; if (LOOKS[k].stars) skyU.uStars.value = LOOKS[k].stars; }
function vilSet(k) { use(VIL, SKYG); look(k); clouds(k); SHADOW_EXT = 24; GY = () => 0; }
function moonAt(dir, s = 12) { moonG.visible = true; RV.set(...dir).normalize(); moonG.position.copy(camera.position).addScaledVector(RV, 400); moonG.lookAt(camera.position); moonG.scale.setScalar(s); }
function deskLight(x, z, k = 1) { look("desk"); lamp.position.set(x + 2.5, 9, z + 3); lamp.target.position.set(x, 0, z); lamp.color.set(0xffd8a8); lamp.angle = .55; lamp.penumbra = .7; lamp.distance = 30; lamp.decay = 1; lamp.intensity = 34 * k; }
const at = (F) => { F.base.updateMatrixWorld(true); return F.head.localToWorld(PV.set(0, HH / 2, 0)).toArray(); };   // a figure's face, in the world
function keyOn(F, k, c = 0xfff0dc, d = 1.8, h = .3, side = 0, L = PL[2]) {   // a soft key on a face, from the camera side (and a little to one side)
  const p = at(F); RV.copy(camera.position).sub(PV.set(...p)).setY(0).normalize(); const sx = -RV.z * side, sz = RV.x * side;
  pl(L, p[0] + (RV.x + sx) * d, p[1] + h, p[2] + (RV.z + sz) * d, k, c, 6);
}
function frame(p, tg, fov, t, sh, sx = 0, sy = 0) {    // aim so that the point tg lands at (sx, sy) on screen (-1..1, right and up)
  const D = Math.hypot(tg[0] - p[0], tg[1] - p[1], tg[2] - p[2]); RV.set(tg[0] - p[0], tg[1] - p[1], tg[2] - p[2]).normalize();
  const R = new THREE.Vector3().crossVectors(RV, UPV).normalize(), U = new THREE.Vector3().crossVectors(R, RV), tv = Math.tan(fov * D2R / 2), th = tv * W / H;
  setCam(p, [tg[0] - R.x * sx * D * th - U.x * sy * D * tv, tg[1] - R.y * sx * D * th - U.y * sy * D * tv, tg[2] - R.z * sx * D * th - U.z * sy * D * tv], fov, t, sh);
}
function along(P, s) {                                  // a point at arc length s along a polyline [[x, z], ...] (extends past both ends), and the heading
  let i = 0; for (; i < P.length - 2; i++) { const L = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]); if (s <= L) break; s -= L; }
  const a = P[i], b = P[i + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]), w = s / L;
  return [lerp(a[0], b[0], w), lerp(a[1], b[1], w), face(a[0], a[1], b[0], b[1])];
}
function glide(F, x, z, ry, t, o = {}) {                // cross-country skiing: the legs slide, the arms and poles swing
  const ph = t * (o.rate ?? 5.2) + F.seed, s = Math.sin(ph), A = o.amp ?? 1;
  applyB(F, poseB({ x, z, ry, y: Math.abs(Math.cos(ph)) * .025, lean: o.lean ?? .1, hy: o.hy ?? 0, hp: o.hp ?? 0, a: [[.35 - s * .4 * A, .1], [.35 + s * .4 * A, .1]], l: [s * .06 * A, -s * .06 * A] }));
  F.leg[0].position.z = s * .3 * A; F.leg[1].position.z = -s * .3 * A;
}
function skiFile(list, P, lead, gap, t, o = {}) { return list.map((F, i) => { const [x, z, ry] = along(P, lead - i * gap); showB(F, true); gearOn(F, { skis: true, poles: true, pack: true }); glide(F, x, z, ry, t + i * .37, { hy: Math.sin(t * .7 + i) * .2, ...o }); if (o.f) faceB(F, o.f); return [x, z]; }); }
function sitS(F, x, z, ry, seat, o = {}) { applyB(F, poseB({ x, z, ry, y: seat - (LEG - .22) * F.sc, abs: true, lean: o.lean ?? -.05, hy: o.hy ?? 0, hp: o.hp ?? 0, a: o.a ?? [[.5, .06], [.5, .06]], l: [Math.PI / 2, Math.PI / 2] })); }
const crouch = (F, x, z, ry, t, o = {}) => standB(F, x, z, ry, t, { y: -.32, l: [.55, .55], lean: .35, hp: o.hp ?? .15, hy: o.hy ?? 0, a: o.a ?? [[.7, .1], [.6, .1]] });
const wave = (t, s = 0) => [[2.7 + Math.sin(t * 6 + s) * .25, .35], [.1, .06]];
function dig(F, x, z, ry, t, o = {}) { const s = Math.sin(t * 3.2 + F.seed); standB(F, x, z, ry, t, { lean: .3 + s * .12, hp: .1, a: [[.55 + s * .4, .12], [.45 + s * .4, .1]], y: o.y ?? 0, abs: o.abs }); SHOV.get(F).visible = true; }
function probe(F, x, z, ry, t, o = {}) { const s = Math.sin(t * 2.2 + F.seed); standB(F, x, z, ry, t, { lean: .12, hp: .25, hy: o.hy ?? 0, a: [[.5, .1], [.3, .1]], y: o.y ?? 0, abs: o.abs }); PROBE[SRCH.indexOf(F)].visible = true; PROBE[SRCH.indexOf(F)].position.y = s * .18 - .05; }
const HIKP = (i, F) => { showB(F, true); gearOn(F, { pack: true }); return F; };

// ---- the slab of snow (theory), the puff when it lands, the lights in the sky (theory)
const SLA = Math.atan(.19), SLD = [0, -Math.sin(SLA), Math.cos(SLA)];
const SLAB = grp(MTN, 0, HM(0, -4.6) + .1, -4.6); SLAB.rotation.x = SLA; rb(TW_ + 1.8, .6, 4.4, .12, 0xe4ebf4, 0, .3, 0, SLAB); const SLAB0 = SLAB.position.clone();
const CRACK = bx(TW_ + 1.9, .08, .14, 0x1a1e26, 0, .62, -2.0, SLAB, false);
const PUFFS = []; { const m = new THREE.MeshStandardMaterial({ color: 0xf0f4fa, transparent: true, opacity: .7, roughness: 1, depthWrite: false }); for (let i = 0; i < 16; i++) { const s = new THREE.Mesh(GEO.ico1 ??= new THREE.IcosahedronGeometry(1, 1), m); s.visible = false; WORLD.add(s); PUFFS.push(s); } }
function puff(c, k, R = 4) { PUFFS.forEach((s, i) => { s.visible = k > 0 && k < 1; const a = hash(i * 3) * 6.28, r = (.4 + hash(i * 5) * .8) * R * k; s.position.set(c[0] + Math.cos(a) * r, c[1] + .5 + hash(i * 7) * 1.5 * k, c[2] + Math.sin(a) * r * .6); s.scale.setScalar((.5 + hash(i) * .6) * (.4 + k * 1.4)); s.material.opacity = .75 * (1 - k); }); }
const ORBS = [0, 1, 2, 3].map((i) => { const m = new THREE.Mesh(GEO.orb ??= new THREE.SphereGeometry(1, 16, 12), new THREE.MeshBasicMaterial({ color: i === 3 ? 0xfff4e0 : 0xff9a3a, fog: false })); m.visible = false; WORLD.add(m); return m; });
const TRAIL = []; { for (let i = 0; i < 18; i++) { const m = new THREE.Mesh(GEO.orb, new THREE.MeshBasicMaterial({ color: 0xffe0b0, transparent: true, opacity: .6, fog: false, depthWrite: false })); m.visible = false; WORLD.add(m); TRAIL.push(m); } }

// ---------------------------------------------------------------- the shots
const S2 = (k) => SHOTS[k];
const SPATH = [[7.5, 40], [5.5, 6]];                    // the searchers' climb to the tent
function inTent(t, o = {}) {                            // the nine inside the tent at night, scaled to fit, two rows facing
  const A = [[-1.4, -.45, 0], [-.4, -.45, 0], [.6, -.45, 0], [1.6, -.45, 0], [2.6, -.45, 0], [-.9, .45, Math.PI], [.1, .45, Math.PI], [1.1, .45, Math.PI], [2.1, .45, Math.PI]];
  HIK.forEach((F, i) => { F.sc = .72; showB(F, true); gearOn(F, { cap: i % 3 !== 1 }); const [x, z, r0] = A[i], ry = i > 4 && o.bry !== undefined ? o.bry : r0; sitS(F, x, z, ry, 0, { a: [[.6 + Math.sin(t * 1.3 + i) * .08, .1], [.5, .08]], hy: Math.sin(t * .8 + i * 2) * .3, lean: -.02 });
    F.base.position.y += TY + .1; faceB(F, i % 2 ? { e: "happy", m: "grin" } : { e: "open", m: "talk", talk: true }); });
  DIARY.forEach((s) => (s.visible = true)); BREAD.visible = true;
}
function knifeCut(k) { const p = SLITS[1]; p.scale.y = Math.max(.02, k); KNIFE.visible = k > 0 && k < 1; KNIFE.userData.b.position.set(0, -p.userData.L * k, 0); KNIFE.userData.b.rotation.x = Math.sin(NOW * 9) * .08; }
function fileShot(u, d, t, ts) {                        // the case file, a rubber stamp coming down at ts
  use(DESK); deskLight(3, -3000 + 2.3, 1.0); const k = sm(clamp(u / d));
  const dn = ss(u, ts - .35, ts), upk = ss(u, ts + .25, ts + .8);
  STAMP.position.set(2.9, -.17 + (1 - dn) * 2.4 + upk * 7, 3.3); STAMP.rotation.y = .1; CLOSEDM.opacity = u > ts ? 1 : 0;
  const ox = F2(0, -.5); setCam(mix3([3.0 + ox, 6.4, -3000 + 6.8], [3.0 + ox, 5.2, -3000 + 5.4], k), [2.95 + ox, .1, -3000 + 2.6], F2(40, 56), t, .004);
  if (Math.abs(u - ts) < .12) grade.uniforms.uFlash.value = .06;
}
function slabShot(u, d, t, tc, ts, o = {}) {            // the slab theory: a crack at tc, the slide at ts
  mtnSet("theoryN", { ts: "collapsed", tk: ss(u, ts + .15, ts + .5), shadow: 18 }); SLITS.forEach((p) => (p.visible = false)); TEAR.visible = false;
  SLAB.visible = true; CRACK.visible = u > tc; CRACK.scale.x = ss(u, tc, tc + .8);
  const s = ss(u, ts, ts + .55) * 3.0; SLAB.position.set(SLAB0.x, SLAB0.y + SLD[1] * s, SLAB0.z + SLD[2] * s);
  canvasM.emissiveIntensity = .22 * (1 - ss(u, ts + .2, ts + .5));
  const k = sm(clamp(u / d)), sh = camShake(u, ts + .3, ts + 1.1, .05);
  setCam(mix3([F2(12.5, 15), TY + F2(2.6, 3.4), F2(.4, 1.5)], [F2(11.0, 13.5), TY + F2(2.4, 3.2), F2(-.2, 1.0)], k), [0, TY + F2(1.4, 1.6), -1.6], F2(34, 50), t, .004 + sh);
  puff([0, TY + .8, -.6], clamp((u - ts - .3) / 1.4), 4); moonAt([-.6, .5, -1], 11); snowfall(.35, { size: 9, wind: .8 });
}

const SHOTS = {
  // ---- cold open, 26 February 1959: the search team climbs toward the tent; the cut; the things inside; the footprints
  o_climb(u, d, t) {
    mtnSet("feb26", { ts: "buried", prints: true, shadow: 40 });
    skiFile(SRCH.slice(0, 5), SPATH, 4 + u * .9, 2.3, t, { f: { e: "open", b: "worry", m: "flat" } });
    SRCH.slice(0, 5).forEach((F) => (F.pack.visible = false));
    const k = sm(clamp(u / d)); setCam(mix3([13, HM(13, 52) + 2.4, 52], [11.5, HM(11.5, 48) + 2.2, 48], k), [2.5, TY + 1.2, 0], F2(40, 50), t, .012);
    snowfall(.35, { size: 10, wind: .9 });
  },
  o_tent(u, d, t) {
    mtnSet("feb26", { ts: "buried", prints: true });
    const S0 = SRCH[0], S1 = SRCH[1]; showB(S0, true); crouch(S0, 4.0, 1.3, face(4.0, 1.3, 0, .6), t, { hp: .25 }); faceB(S0, { e: "wide", b: "worry", m: "o" });
    showB(S1, true); probe(S1, 6.0, 3.0, face(6.0, 3.0, 0, 0), t); faceB(S1, { e: "open", b: "worry", m: "flat" });
    const k = sm(clamp(u / d)); setCam(mix3([6.2, TY + 2.8, 9.5], [1.6, TY + 1.65, 4.4], k), mix3([0, TY + 1.0, 0], [-.3, TY + 1.05, 1.0], k), lerp(F2(38, 52), F2(32, 46), k), t, .006);
    snowfall(.25, { size: 6, wind: .7 });
  },
  o_inside(u, d, t) {
    mtnSet("feb26", { ts: "buried" }); BURY.visible = false;
    const k = sm(clamp(u / d)); setCam(mix3([-2.65, TY + 1.12, .05], [-1.1, TY + .95, -.1], k), [2.9, TY + .45, F2(.1, .15)], F2(62, 74), t, .004);
    pl(PL[0], -.3, TY + 1.0, 1.1, 2.8, 0xdde8ff, 5); pl(PL[1], 1.6, TY + 1.5, -.3, 1.0, 0xe8eeff, 5);
  },
  o_prints(u, d, t) {
    mtnSet("eve", { ts: "cut", prints: true, shadow: 30 }); const k = sm(clamp(u / d)), z = lerp(5, 40, k);
    setCam([lerp(2.4, 5.5, k), HM(lerp(2.4, 5.5, k), z) + lerp(1.0, 6.5, k), z], hm3(lerp(-.2, -1.2, k), lerp(.2, -2, k), z + lerp(18, 60, k)), F2(44, 58), t, .006);
    moonAt([.4, .35, 1], 10); snowfall(.3, { size: 9, wind: 1.0 });
  },
  title(u, d, t) {
    mtnSet("eve", { ts: "pitched", shadow: 40 }); canvasM.emissiveIntensity = .35; pl(PL[0], 0, TY + 1.2, 0, 6, 0xffb060, 8);
    const a = lerp(.2, -.05, sm(clamp(u / d))); setCam([Math.sin(a) * 60, HM(Math.sin(a) * 60, 10 + Math.cos(a) * 60) + 5, 10 + Math.cos(a) * 60], [0, TY + 9, -60], F2(40, 58), t, .006);
    moonAt([-.5, .45, -1], 12); snowfall(.25, { size: 14, wind: .8, scale: 2 });
  },
  // ---- 01 the hike
  ski_line(u, d, t) {
    forSet("clear", { shadow: 30 }); const P = [[FX, -60], [FX + 2, 20], [FX - 1, 90]], lead = 30 + u * 1.5;
    const pos = skiFile([...HIK, YUD], P, lead, 2.5, t, { f: { e: "happy", m: "smile" } });
    const k = sm(clamp(u / d)), L = pos[0], M = pos[5];
    setCam([L[0] + lerp(4.5, 13, k), lerp(1.0, 8.5, k), L[1] + lerp(-2.5, -14, k)], [M[0] * lerp(0, 1, k) + L[0] * lerp(1, 0, k), lerp(1.3, 1.0, k), lerp(L[1] - 1, M[1], k)], F2(40, 54), t, .01);
  },
  group(u, d, t) {
    forSet("clear"); const all = [...HIK, YUD]; const order = [8, 3, 4, 5, 9, 6, 1, 0, 2, 7];
    order.forEach((j, i) => { const F = all[j], row = i < 5 ? 0 : 1, x = FX + (i % 5 - 2) * 1.2 + (row ? 0 : .6), z = 30 + row * 1.5; showB(F, true); gearOn(F, { pack: row === 0 });
      standB(F, x, z, 0, t, { hy: (hash(j) - .5) * .3, a: row ? [[.1, .3], [.1, .3]] : [[.04, .1], [.04, .1]] }); faceB(F, j === 0 ? { e: "happy", m: "grin" } : { e: hash(j * 3) > .5 ? "happy" : "open", m: hash(j * 7) > .4 ? "grin" : "smile" }); });
    const k = sm(clamp(u / d)), f = at(IGOR); frame(mix3([FX + .3, 2.5, 39.5], [f[0] + .2, f[1] + .1, f[2] + 4.2], k), f, F2(40, 50), t, .004, 0, lerp(-.25, 0, k));
  },
  yudin(u, d, t) {
    vilSet("clear"); showB(YUD, true); gearOn(YUD, { pack: true }); standB(YUD, VX - 1.5, 10, .35, t, { lean: .25, hp: .1, a: [[.3, .1], [-.7, .35]] }); faceB(YUD, { e: "closed", b: "worry", m: "flat" });
    showB(IGOR, true); gearOn(IGOR, {}); standB(IGOR, VX - .2, 10.7, face(VX - .2, 10.7, VX - 1.5, 10), t, { a: [[.9, .2], [.1, .1]], hp: .05 }); faceB(IGOR, { e: "open", b: "worry", m: "flat" });
    [HIK[1], HIK[4]].forEach((F, i) => { showB(F, true); gearOn(F, { pack: true }); standB(F, VX - 3.2 + i * .9, 12.3 + i * .8, face(VX - 3.2, 12.3, VX - 1.5, 10), t); faceB(F, { e: "open", b: "worry", m: "flat" }); });
    const k = sm(clamp(u / d)), f = at(YUD); frame(mix3([VX + 1.6, 2.4, 17.0], [VX + 1.0, 2.3, 15.6], k), f, F2(38, 50), t, .004, F2(-.42, 0), F2(-.02, 0));
    keyOn(YUD, 1.0, 0xfff0dc, 2.0, .4, .3);
  },
  goodbye(u, d, t) {
    vilSet("clear"); const k = clamp(u / d);
    showB(YUD, true); gearOn(YUD, { pack: true }); let p = { x: VX - .5, z: 13 };
    if (k < .45) { standB(YUD, p.x, p.z, face(p.x, p.z, VX + 2.5, 9.6), t, { a: wave(t) }); } else p = walkTo(YUD, [[VX - .5, 13], [VX - 4.5, 21]], (k - .45) / .55, t);
    faceB(YUD, { e: "open", b: "worry", m: "smile" });
    HIK.forEach((F, i) => { showB(F, true); gearOn(F, { pack: true }); const x = VX + .8 + (i % 5) * 1.05, z = 9 + Math.floor(i / 5) * 1.3; standB(F, x, z, face(x, z, p.x, p.z), t, { a: i % 2 ? wave(t, i) : [[.1, .1], [.1, .1]] }); faceB(F, { e: "happy", m: "smile" }); });
    setCam([VX + 4.8, 2.3, 20.5], [VX + .6, 1.5, 12.2], F2(44, 56), t, .006);
  },
  ski_forest(u, d, t) {
    forSet("forest"); const P = [[FX + .5, 120], [FX - .5, 0]], lead = 70 + u * 1.5;
    const pos = skiFile(HIK, P, lead, 2.3, t, { f: { e: "happy", m: "smile" } }); const L = pos[0];
    setCam([L[0] + 1.5, 1.9, L[1] - 6.5 + u * .2], [L[0], 1.3, L[1] + 3], F2(40, 54), t, .008); snowfall(.3, { size: 8, wind: .4 });
  },
  campfire(u, d, t) {
    forSet("night"); const C = [FX + 20, 70]; burn(t, 1.1);
    [[0, -2.3, -.05, Math.PI / 2], [1, -2.3, 1.0, Math.PI / 2], [2, 2.3, -.4, -Math.PI / 2], [3, 2.3, .7, -Math.PI / 2], [5, -.6, 2.4, Math.PI]].forEach(([j, x, z, ry], i) => {
      const F = HIK[j]; showB(F, true); gearOn(F, {}); sitS(F, C[0] + x, C[1] + z, ry + (hash(j) - .5) * .4, .48, { a: [[.6, .1], [.5, .1]], hy: Math.sin(t * .9 + i) * .25 });
      faceB(F, i === 1 ? { e: "happy", m: "grin" } : i === 2 ? { e: "open", m: "talk", talk: true } : { e: "happy", m: "smile" }); });
    DIARY[1].visible = true;
    const k = sm(clamp(u / d)); setCam(mix3([C[0] + .4, 1.5, C[1] - 4.6], [C[0] + .2, 1.4, C[1] - 3.8], k), [C[0], .9, C[1] + .8], F2(46, 60), t, .006);
    pl(PL[0], C[0], 1.0, C[1], 7 * (.85 + .15 * Math.sin(t * 11)), 0xff9a40, 12); pl(PL[1], C[0], 2.2, C[1] - 2, 1.2, 0xffc080, 8);
  },
  newspaper(u, d, t) {
    use(DESK); deskLight(-4.2, -3000 - .6, 1.0); const k = sm(clamp(u / d));
    setCam(mix3([-4.6, 6.6, -3000 + 3.6], [-4.3, 4.6, -3000 + 2.0], k), [-4.2, 0, -3000 - .5], F2(40, 54), t, .004);
  },
  // ---- 02 the last camp
  storm_climb(u, d, t) {
    mtnSet("storm", { ts: "none", shadow: 16 }); const P = [[14, 62], [1.5, 4]], lead = 22 + u * .9;
    const pos = skiFile(HIK, P, lead, 2.0, t, { f: { e: "open", b: "worry", m: "flat" }, lean: .2, rate: 4.2 }); const L = pos[0];
    setCam([L[0] - 3.4, HM(L[0] - 3.4, L[1] - 7) + 2.4, L[1] - 7], [L[0] + 1.2, HM(L[0], L[1] + 3) + 1.4, L[1] + 3.5], F2(42, 56), t, .02);
    snowfall(1.0, { size: 7, wind: 4.2, speed: 2.4 }); keyOn(IGOR, .8, 0xe8eeff, 2, .3);
  },
  dead_mtn(u, d, t) {
    mtnSet("grey", { ts: "none", shadow: 200 }); const k = sm(clamp(u / d));
    setCam(mix3(hm3(-92, 7, 122), hm3(-84, 8, 112), k), [0, 22, -110], F2(36, 50), t, .006);
  },
  pitch(u, d, t) {
    mtnSet("dusk", { ts: "rise", tk: ss(u, 3.0, 7.6) }); INSIDE.visible = false;
    [[3, -1.9, -2.5], [4, 0, -2.7], [6, 1.9, -2.5]].forEach(([j, x, z]) => { const F = HIKP(j, HIK[j]); dig(F, x, z, Math.PI + (hash(j) - .5) * .5, t); faceB(F, { e: "open", m: "flat" }); });
    [[0, -3.4, .2, 1], [1, 3.4, -.2, -1]].forEach(([j, x, z, s]) => { const F = HIKP(j, HIK[j]); standB(F, x, z, s > 0 ? Math.PI / 2 : -Math.PI / 2, t, { a: [[1.5 + ss(u, 3, 7.6) * .5, .1], [1.4, .1]] }); faceB(F, { e: "open", m: "smile" }); });
    [[2, 4.2, 2.8], [5, 5.3, 1.6], [7, -4.6, 2.9], [8, -5.6, 1.6]].forEach(([j, x, z], i) => { const F = HIKP(j, HIK[j]); standB(F, x, z, face(x, z, 0, 0), t, { a: [[.2, .1], [.2, .1]] }); faceB(F, { e: "open", m: i % 2 ? "smile" : "flat" }); });
    const k = sm(clamp(u / d)); setCam(mix3([8.2, TY + 3.2, 9.6], [6.4, TY + 2.7, 7.8], k), [0, TY + 1.0, -.6], F2(40, 56), t, .006);
  },
  last_photo(u, d, t) {
    mtnSet("photo", { ts: "rise", tk: .08 }); INSIDE.visible = false; const B = u > d * .5;
    [[3, -1.7, -2.4], [4, .2, -2.6], [6, 2.0, -2.3]].forEach(([j, x, z]) => { const F = HIKP(j, HIK[j]); dig(F, x, z, B ? 0 : Math.PI, B ? 1.1 : .3); faceB(F, { e: "happy", m: "smile", noBlink: true }); });
    [[2, -3.4, -3.4], [5, 2.6, -3.8]].forEach(([j, x, z]) => { const F = HIKP(j, HIK[j]); standB(F, x, z, face(x, z, 0, -5), B ? 1 : .2); faceB(F, { e: "happy", m: "grin", noBlink: true }); });
    if (!B) setCam([-1.6, TY + 2.5, -7.2], [.2, TY + .7, -1.4], F2(44, 56), 0, 0); else setCam([5.2, TY + 1.9, 3.4], [-.4, TY + .9, -2.3], F2(42, 56), 0, 0);
    grade.uniforms.uFlash.value = .5 * (pulse(u, .05, .08) + pulse(u, d * .5 + .05, .08));
  },
  tent_in(u, d, t) {
    mtnSet("night", { ts: "pitched" }); inTent(t, { bry: .5 }); seeThru(true); canvasM.emissiveIntensity = .12; const k = sm(clamp(u / d));
    setCam(mix3([2.9, TY + 3.1, 4.6], [2.2, TY + 2.8, 3.9], k), [.6, TY + .75, 0], F2(40, 54), t, .004);
    pl(PL[0], .4, TY + 2.15, -.2, 3.0 * (.9 + .1 * Math.sin(t * 7)), 0xffb868, 7); pl(PL[1], 2.6, TY + 2.4, 3.2, 1.4, 0xffd8a8, 6);
  },
  tent_cut(u, d, t) {
    mtnSet("night", { ts: "pitched", shadow: 18 }); SLITS.forEach((p, i) => (p.visible = i === 1)); slitM.emissiveIntensity = 2.2;
    if (u < 4.4) {
      canvasM.emissiveIntensity = .32; CANV.position.x = Math.sin(t * 23) * .012 * ss(u, 1.5, 3.5); knifeCut(0); SLITS[1].visible = false;
      const k = sm(clamp(u / 4.4)); setCam(mix3([9.2, TY + 3.6, 12.4], [7.6, TY + 3.0, 10.2], k), [0, TY + 1.0, 0], F2(36, 52), t, .006);
      snowfall(.3, { size: 10, wind: 1 }); moonAt([-.5, .5, -1], 10);
    } else {
      canvasM.emissiveIntensity = .3; const k = ss(u, 4.6, 7.6); knifeCut(k);
      setCam([-.3 + .9, TY + 1.35, 3.4], [-.3, TY + 1.1, .8], F2(40, 56), t, .004);
      pl(PL[0], -.3, TY + 1.0, 1.8, 2.2 * k, 0xffc070, 4); snowfall(.25, { size: 4, wind: .8 });
    }
  },
  // ---- 03 the search
  telegram(u, d, t) {
    use(DESK); deskLight(3.2, -3000 - 1.6, 1.0); const k = sm(clamp(u / d));
    setCam(mix3([1.0, 6.2, -3000 + 2.6], [3.6, 5.0, -3000 + 1.8], k), mix3([1.6, 0, -3000 - 2.2], [4.6, 0, -3000 - 1.0], k), F2(42, 56), t, .004);
  },
  search_line(u, d, t) {
    mtnSet("feb26", { ts: "none", shadow: 40 });
    SRCH.forEach((F, i) => { showB(F, true); gearOn(F, { skis: true, poles: true, pack: i % 2 === 0 }); const x = -11 + i * 4.4, z = 122 - u * 1.1 + hash(i) * 2; glide(F, x, z, Math.PI + (hash(i * 3) - .5) * .2, t + i * .4, { lean: .14 }); faceB(F, { e: "open", b: "worry", m: "flat" }); });
    const k = sm(clamp(u / d)); setCam(mix3([3, HM(3, 98) + 6.5, 98], [2, HM(2, 101) + 5.2, 101], k), hm3(0, 1.2, 120), F2(44, 60), t, .008); snowfall(.25, { size: 12, wind: .8, scale: 1.4 });
  },
  found_tent(u, d, t) {
    mtnSet("feb26", { ts: "buried", prints: true }); const k = clamp(u / d);
    showB(SRCH[0], true); walkTo(SRCH[0], [[4.6, 9.6], [3.4, 4.9]], k * 1.2, t); faceB(SRCH[0], { e: "wide", b: "worry", m: "o" });
    showB(SRCH[2], true); standB(SRCH[2], 5.6, 5.4, face(5.6, 5.4, 0, 0), t, { a: [[1.45, .1], [.1, .1]] }); faceB(SRCH[2], { e: "wide", b: "worry", m: "o" });
    setCam(mix3([9.4, TY + 3.6, 10.4], [8.6, TY + 3.3, 9.4], sm(k)), [.6, TY + 1.0, .4], F2(38, 52), t, .006);
  },
  prints_line(u, d, t) {
    mtnSet("feb26", { ts: "buried", prints: true, shadow: 50 }); const k = sm(clamp(u / d));
    frame(mix3([-3.2, TY + 10.5, -9.5], [-2.2, TY + 9.2, -6.5], k), hm3(1, 0, 60), F2(46, 62), t, .006, F2(-.12, 0), F2(-.05, -.1));
  },
  prints_cu(u, d, t) {
    mtnSet("feb26", { ts: "none", prints: true, shadow: 10 }); const z = 30 + u * .8, x = trailX(3, z);
    setCam([x + .95, HM(x + .95, z) + .42, z], [trailX(3, z + 5.5), HM(trailX(3, z + 5.5), z + 5.5) + .05, z + 5.5], F2(42, 56), t, .004);
  },
  // ---- 04 the cedar
  cedar(u, d, t) {
    mtnSet("feb26", { ts: "none", prints: true, shadow: 30 }); const HC = HM(CDX, CDZ);
    showB(SRCH[0], true); crouch(SRCH[0], CDX - 2.4, CDZ - 1.0, face(CDX - 2.4, CDZ - 1.0, CDX - 1.4, CDZ - 2.2), t); faceB(SRCH[0], { e: "open", b: "worry", m: "flat" });
    showB(SRCH[1], true); standB(SRCH[1], CDX + 2.6, CDZ - 1.6, face(CDX + 2.6, CDZ - 1.6, CDX, CDZ), t, { hp: -.35 }); faceB(SRCH[1], { e: "wide", b: "worry", m: "o" });
    showB(SRCH[2], true); walkTo(SRCH[2], [[CDX - 7, CDZ - 13], [CDX - 4.2, CDZ - 5.2]], clamp(u / d * 1.2), t); faceB(SRCH[2], { e: "open", b: "worry", m: "flat" });
    const k = sm(clamp(u / d)); frame(mix3([CDX + 7.2, HC + 2.6, CDZ - 12.5], [CDX + 5.4, HC + 2.3, CDZ - 9.2], k), [CDX - .6, HC + 2.6, CDZ - 1], F2(42, 56), t, .006, F2(-.2, 0), 0);
  },
  cedar_up(u, d, t) {
    mtnSet("feb26", { ts: "none", shadow: 18 }); const HC = HM(CDX, CDZ), k = sm(clamp(u / d * 1.15));
    frame([CDX + 3.6, HC + lerp(1.3, 3.0, k), CDZ - 5.2], [CDX - lerp(.8, .1, k), HC + lerp(.5, 4.6, k), CDZ - lerp(1.6, .2, k)], F2(46, 60), t, .004, F2(-.3, 0), 0);
  },
  cedar_found(u, d, t) {
    mtnSet("grey", { ts: "none", shadow: 18 }); flags(t, 1, FLAGC); const HC = HM(CDX, CDZ);
    [[0, CDX - 3.4, CDZ - 6.2], [1, CDX - 1.4, CDZ - 6.8], [2, CDX + .8, CDZ - 6.0]].forEach(([j, x, z]) => { const F = SRCH[j]; showB(F, true); gearOn(F, { cap: false }); standB(F, x, z, face(x, z, CDX - 1.5, CDZ - 3.4), t, { hp: .32, a: [[.25, .05], [.25, .05]] }); faceB(F, { e: "closed", b: "worry", m: "flat" }); });
    const k = sm(clamp(u / d)); frame(mix3([CDX - .9, HC + 1.5, CDZ - .9], [CDX - 1.1, HC + 1.6, CDZ - 1.5], k), [CDX - 1.4, HC + 1.6, CDZ - 6.4], F2(44, 58), t, .004, 0, F2(.1, .05));
  },
  flags(u, d, t) {
    mtnSet("grey", { ts: "buried", prints: true, shadow: 30 }); flags(t, 1.2);
    [[3, 3.6, 99.5], [4, 7.6, 98.0], [5, 10.4, 101]].forEach(([j, x, z]) => { const F = SRCH[j]; showB(F, true); probe(F, x, z, face(x, z, 6, 102) + .4, t); faceB(F, { e: "open", b: "worry", m: "flat" }); });
    const k = sm(clamp(u / d)), z = lerp(132, 106, k); setCam([14.5, HM(14.5, z) + 3.4, z], hm3(4.5, .9, z - 16), F2(42, 56), t, .006);
  },
  flags_wide(u, d, t) {
    mtnSet("grey", { ts: "buried", prints: true, shadow: 120 }); flags(t, 3.2, FLAGS); const k = sm(clamp(u / d));
    frame(mix3(hm3(16, 16, 142), hm3(15, 18, 138), k), hm3(3, 0, 78), F2(46, 64), t, .006, 0, F2(.1, 0));
  },
  // ---- 05 the ravine
  ravine(u, d, t) {
    mtnSet("may", { ts: "none", shadow: 30 }); RAV.visible = true; MELT.visible = true; DEN.visible = false;
    const F0 = SRCH[0]; showB(F0, true); gearOn(F0, { cap: true }); dig(F0, RVX, RVZ + 1.4, Math.PI, t, { y: ravY(1.4), abs: true }); faceB(F0, { e: "open", m: "flat" });
    const F1 = SRCH[1]; showB(F1, true); probe(F1, RVX - 1.9, RVZ - 1, Math.PI / 2, t, { y: ravY(-1, 4), abs: true }); faceB(F1, { e: "open", b: "worry", m: "flat" });
    const F4 = SRCH[4]; showB(F4, true); dig(F4, RVX + 1.9, RVZ + 2.2, -Math.PI / 2 + .4, t, { y: ravY(2.2, 4), abs: true }); faceB(F4, { e: "open", m: "flat" });
    const k = sm(clamp(u / d)); frame(mix3([RVX + 1.6, ravY(-7.5, 7.4), RVZ - 7.5], [RVX + 1.2, ravY(-6.5, 6.6), RVZ - 6.5], k), [RVX, ravY(2, .4), RVZ + 2], F2(48, 60), t, .006, 0, 0);
  },
  den(u, d, t) {
    mtnSet("may", { ts: "none", shadow: 10 }); RAV.visible = true; MELT.visible = true; DEN.visible = true;
    const k = sm(clamp(u / d)); setCam(mix3([RVX - .55, ravY(-3.6, 2.8), RVZ - 3.6], [RVX - .45, ravY(-3.1, 2.3), RVZ - 3.1], k), [RVX + .05, ravY(-.9, .15), RVZ - .9], F2(50, 62), t, .004);
    pl(PL[0], RVX, ravY(-2, 2.5), RVZ - 2, 1.6, 0xe8eef8, 6);
  },
  doctor(u, d, t) {
    use(LAB); look("lab"); showB(DOC, true); const k = ss(u, 4.6, 8.0);
    const pt = ss(u, 2.4, 3.4) * (1 - ss(u, 6.0, 7.0)); standB(DOC, LX - 3.7, LZ - 2.7, .55, t, { a: [[.1, .1], [lerp(.1, .25, pt), lerp(.1, 1.2, pt)]], hy: lerp(.8, .1, k) }); faceB(DOC, { e: "open", b: "worry", m: u > 5 ? "talk" : "flat", talk: u > 5.2 && u < 11.8 });
    const f = at(DOC); frame(mix3([LX - 1.0, 2.0, LZ - .9], [LX - 1.3, 2.05, LZ + 1.6], k), mix3([LX - 1.0, 2.0, LZ - 4.4], f, k), F2(46, 58), t, .004, F2(lerp(0, -.5, k), 0), F2(0, lerp(0, .02, k)));
    pl(PL[0], LX - 1.0, 2.0, LZ - 3.4, 2.2, 0xd8eaff, 5); keyOn(DOC, 1.3, 0xfff0dc, 1.8, .3, .2);
  },
  geiger(u, d, t) {
    use(LAB); look("lab"); const k = sm(clamp(u / d)), s = Math.sin(t * 1.8);
    WAND.position.set(3.3 + s * .3, 1.55, -.8); NEEDLE.rotation.z = -.4 - .5 * (.5 + .5 * Math.sin(t * 13)) * (.6 + .4 * hash(Math.floor(t * 9)));
    setCam(mix3([LX + 4.4, 2.2, LZ + 1.4], [LX + 4.0, 2.0, LZ + 1.0], k), [LX + 2.85, 1.25, LZ - .95], F2(40, 54), t, .004); pl(PL[0], LX + 3.6, 2.6, LZ + .6, 1.6, 0xfff0dc, 5);
  },
  file_closed(u, d, t) { fileShot(u, d, t, 3.2); },
  // ---- 06 the answer
  orange_lights(u, d, t) {
    mtnSet("theoryN", { ts: "pitched", shadow: 30 });
    if (u < 9.15) {
      const k = sm(clamp(u / 9.15)); setCam(mix3([14, HM(14, 26) + 2.4, 26], [12, HM(12, 22) + 2.8, 22], k), [-12, 26, -120], F2(46, 60), t, .006);
      const r = ss(u, 4.6, 7.0); if (u > 4.6 && u < 7.6) { const P = (q) => [lerp(-160, 80, q), 30 + Math.sin(q * Math.PI) * 120, lerp(-260, -300, q)]; ORBS[3].visible = true; ORBS[3].position.set(...P(r)); ORBS[3].scale.setScalar(2.4);
        TRAIL.forEach((m, i) => { const q = r - i * .018; m.visible = q > 0; m.position.set(...P(Math.max(0, q))); m.scale.setScalar(2.0 - i * .09); m.material.opacity = .5 * (1 - i / 18); }); }
      const o = ss(u, 6.6, 7.2); if (o > 0) [[-40, 66, -210], [-18, 74, -220], [4, 62, -205]].forEach((p, i) => { ORBS[i].visible = true; ORBS[i].position.set(p[0] + Math.sin(t * .4 + i) * 4, p[1] + Math.sin(t * .7 + i * 2) * 3, p[2]); ORBS[i].scale.setScalar(3.2 * o * (.9 + .1 * Math.sin(t * 5 + i))); });
      snowfall(.2, { size: 10, wind: .6 });
    } else {
      YROCK.visible = true; showB(YETI, true); GY = HM; const pk = ss(u, 9.2, 9.9);
      standB(YETI, 1.9, 10.0, .35, t, { y: lerp(-1.5, -.2, pk), hr: -.12 * pk, a: [[.4, .1], [lerp(.4, 2.6, ss(u, 9.7, 10.2)), .3]] }); faceB(YETI, { e: "happy", b: "up", m: "grin" });
      const f = at(YETI); frame([f[0] + 2.2, f[1] - .1, f[2] + 4.6], f, F2(40, 52), t, .004, F2(.1, 0), 0); keyOn(YETI, 1.4, 0xe8eeff, 2.0, .3);
    }
  },
  slope_day(u, d, t) {
    mtnSet("clear", { ts: "pitched", shadow: 30 }); const k = sm(clamp(u / d));
    setCam(mix3([7.5, TY + 2.0, 11.5], [6.0, TY + 2.5, 9.4], k), mix3([-.6, TY + 1.3, 0], [-1, TY + 4.5, -18], k), F2(40, 56), t, .006);
  },
  slab(u, d, t) { slabShot(u, d, t, 5.6, 10.0); },
  sim(u, d, t) {
    use(SIM); look("sim"); const k = sm(clamp(u / d)), q = Math.max(0, u - .9);
    for (let j = 0; j < 240; j++) { const a = j % 16, b = Math.floor(j / 16), s0 = b * .2, lat = (a - 7.5) * .24, s = s0 + 1.6 * q * q;
      const Lr = 7.6, hx = Math.cos(.48), hy = Math.sin(.48), e = Math.max(0, s - Lr);
      let x = -8 + Math.min(s, Lr) * hx, y = 4.35 - Math.min(s, Lr) * hy + .14, z = lat;
      if (e > 0) { x += e * (.55 + hash(j) * .5); y = Math.max(.1, y - e * 1.2 + Math.sin(Math.min(e * 2, 3)) * .6 * hash(j * 3)) + (x > 1.5 && x < 3.3 ? .7 : 0); z = lat * (1 + e * .25) + (hash(j * 7) - .5) * e * .6; }
      M4.compose(PP.set(x, y, z), Q.setFromAxisAngle(ZAX, e * hash(j * 5) * 2), SC.set(.2, .2, .2)); SIMC.setMatrixAt(j, M4); }
    SIMC.instanceMatrix.needsUpdate = true;
    setCam(mix3([SMX + 6, 5.2, SMZ + 10], [SMX + 2.5, 4.0, SMZ + 10.5], k), [SMX - 1.2, 1.4, SMZ], F2(42, 58), t, .004);
  },
  slab_after(u, d, t) {
    mtnSet("theoryN", { ts: "collapsed", tk: 1 }); SLAB.visible = true; SLAB.position.set(SLAB0.x, SLAB0.y + SLD[1] * 3, SLAB0.z + SLD[2] * 3);
    HIK.forEach((F, i) => { showB(F, true); gearOn(F, { cap: i % 2 === 0 }); const x = -2.6 + i * .65, z0 = 2.2 + hash(i) * 1.5; walkTo(F, [[x, z0], [x * .7, z0 + 9]], clamp(u / d * 1.1 - hash(i * 3) * .1), t, { hp: .1 }); faceB(F, { e: "wide", b: "worry", m: "o" }); });
    const k = sm(clamp(u / d)); setCam(mix3([7, HM(7, 20) + 2.6, 20], [6, HM(6, 17) + 2.3, 17], k), [0, TY + 1.0, 4], F2(42, 56), t, .006); moonAt([-.4, .45, -1], 10); snowfall(.3, { size: 9 });
    keyOn(HIK[4], 2.2, 0xdde4ff, 3, .8, 0); pl(PL[1], 2, TY + 3, 12, 3, 0xc8d4ff, 12);
  },
  doubt(u, d, t) {
    mtnSet("clear", { ts: "buried", shadow: 30 });
    [[0, 3.6, -3.4], [1, 5.0, -1.8]].forEach(([j, x, z]) => { const F = SRCH[j]; showB(F, true); standB(F, x, z, face(x, z, 0, -20), t, { hp: -.2, a: [[-.15, .55], [-.15, .55]], hy: Math.sin(t * .6 + j) * .4 }); faceB(F, { e: "open", b: "worry", m: "flat" }); });
    const k = sm(clamp(u / d)); setCam(mix3([17, TY + 2.4, 5], [15, TY + 2.6, 3], k), [0, TY + 2.4, -6], F2(30, 46), t, .004);
  },
  yudin_old(u, d, t) {
    use(ROOM); look("room"); showB(OLDY, true); const lu = ss(u, 3.5, 5.5); standB(OLDY, RMX - .2, RMZ - 2.7, .5, t, { hp: lerp(.38, .02, lu), hy: lerp(0, -.45, lu), a: [[.1, .1], [1.05, .05]] }); faceB(OLDY, { e: u > 7.5 ? "closed" : "open", b: "worry", m: "flat" });
    const f = at(OLDY), k = sm(clamp(u / d)); frame(mix3([RMX + 2.1, 2.05, RMZ + .5], [RMX + 1.5, 1.95, RMZ - .5], k), f, F2(40, 54), t, .004, F2(-.3, 0), F2(-.02, .02));
    pl(PL[0], RMX + 2.8, 1.9, RMZ - 2.9, 3.0, 0xffc080, 7); keyOn(OLDY, 1.2, 0xffe0c0, 1.6, .3, .3);
  },
  memorial(u, d, t) {
    mtnSet("clear", { ts: "none", shadow: 20 }); MEM.visible = true; const k = sm(clamp(u / d)), c = (MEM.updateMatrixWorld(true), MEM.localToWorld(PV.set(0, 1.9, 2.08)).toArray());
    setCam(mix3([c[0] + 2.4, c[1] + 1.1, c[2] + 6.4], [c[0] + 1.0, c[1] + .7, c[2] + 3.6], k), c, F2(40, 52), t, .004);
  },
  end(u, d, t) {
    mtnSet("night", { ts: "none", shadow: 60 }); const k = sm(clamp(u / d));
    setCam(mix3(hm3(34, 4, 58), hm3(30, 5.5, 52), k), [0, TY + 16, -90], F2(42, 58), t, .006); moonAt([-.35, .3, -1], 14); snowfall(.4, { size: 14, wind: .8, scale: 2 });
  },
  // ---------------------------------------------------------------- the reel's own shots (9:16)
  r_hook(u, d, t) {
    mtnSet("night", { ts: "pitched", shadow: 18 }); SLITS.forEach((p, i) => (p.visible = i === 1)); slitM.emissiveIntensity = 2.4; canvasM.emissiveIntensity = .3;
    if (u < 3.4) { const k = ss(u, .2, 3.0); knifeCut(k); setCam([-.3 + .7, TY + 1.3, 2.9], [-.3, TY + 1.05, .8], 52, t, .004); pl(PL[0], -.3, TY + 1.0, 1.8, 2.2 * k + .4, 0xffc070, 4); snowfall(.25, { size: 4 }); }
    else { const k = sm(clamp((u - 3.4) / (d - 3.4))); frame(mix3([2.6, TY + 2.2, 7.4], [7.6, TY + 5.4, 15.5], k), [0, TY + 1.0, 0], lerp(50, 56, k), t, .006, 0, -.05); moonAt([-.3, .55, -1], 9); snowfall(.35, { size: 9 }); pl(PL[0], 0, TY + 1, 2, 3, 0xffb060, 6); }
  },
  r_inside(u, d, t) { S2("o_inside")(u, d, t); },
  r_prints(u, d, t) { S2("o_prints")(u, d, t); },
  r_cedar(u, d, t) { if (u < d * .45) S2("cedar")(u, d * .45, t); else S2("cedar_found")(u - d * .45, d * .55, t); },
  r_flags(u, d, t) { S2("flags")(u + 3, d + 3, t); },
  r_ravine(u, d, t) { if (u < 4.3) S2("ravine")(u, 4.3, t); else S2("doctor")(u - 4.3 + 6.2, 12.4, t); },
  r_file(u, d, t) { fileShot(u, d, t, .45); },
  r_slab(u, d, t) { slabShot(u, d, t, 1.4, 3.3); },
  r_end(u, d, t) { S2("end")(u, d, t); },
  // ---- the YouTube thumbnail: Igor's face by flashlight in the left third, the cut tent glowing behind him
  thumb(u, d, t) {
    mtnSet("night", { ts: "cut", shadow: 14 }); slitM.emissiveIntensity = 2.4; canvasM.emissiveIntensity = .3;
    showB(IGOR, true); gearOn(IGOR, {}); FLASH.visible = true; standB(IGOR, 1.4, 4.2, face(1.4, 4.2, -2, 12) + .4, 3, { a: [[.2, .1], [.95, .05]], hy: -.35, hp: -.05 }); faceB(IGOR, { e: "wide", b: "worry", m: "o", noBlink: true });
    const f = at(IGOR); setCam([f[0] - .8, f[1] + .1, f[2] + 2.8], [f[0] + 1.35, f[1] - .15, f[2] - 1.0], 42, 3, 0);
    keyOn(IGOR, 1.6, 0xfff0d8, 1.4, -.2, .3, PL[1]); pl(PL[0], -.3, TY + 1.0, 1.9, 2.4, 0xffc070, 5); moonAt([-.3, .5, -1], 9); snowfall(.3, { size: 5 });
  },
};
