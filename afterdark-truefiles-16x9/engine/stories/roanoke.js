
// ================================================================ TRUE FILE 03: THE LOST COLONY (Roanoke Island, 1587 to 1590)
// Sets, far apart in one world and shown one at a time: the sea and Roanoke Island at the origin (north is -z; the settlement
// at CX, CZ with its gate to the south, the landing beach on the south shore), the painting beach (x 900), the England quay
// (x -1500), the cottage interior (x 400, z -3000), the paper sets (the desk at z -3000, White's map at x 40, the Outer Banks
// map table at z -3040, the Armada table at x 60, z -3040) and the 2012 dig (x 1600). Shots named r_* are the 9:16 reel's.

const PV = new THREE.Vector3(), RV = new THREE.Vector3(), UPV = new THREE.Vector3(0, 1, 0);
const HULL_M = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62, metalness: 0 });
function tone3(geo, cuts, cols) {                       // vertex colours by height: cols[i] above cuts[i] (cuts high to low), the last below all
  const p = geo.attributes.position, c = new Float32Array(p.count * 3), C3 = cols.map((x) => new THREE.Color(x));
  for (let i = 0; i < p.count; i++) { let k = cuts.findIndex((q) => p.getY(i) > q); if (k < 0) k = cuts.length; c[i * 3] = C3[k].r; c[i * 3 + 1] = C3[k].g; c[i * 3 + 2] = C3[k].b; }
  geo.setAttribute("color", new THREE.BufferAttribute(c, 3)); return geo;
}
function rod(a, b, r, c, parent, cast = false) {        // a thin rod between two points (rigging, poles, pikes)
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz);
  const o = new THREE.Mesh(GEO[`rod${r}`] ??= new THREE.CylinderGeometry(r, r, 1, 6), pm(c, { roughness: .8 })); o.scale.y = L;
  o.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); o.quaternion.setFromUnitVectors(UPV, RV.set(dx, dy, dz).normalize());
  o.castShadow = cast; parent.add(o); return o;
}
function prismG(w, h, d) {                              // a roof: a triangular prism, ridge along x, width w, height h, depth d
  const s = new THREE.Shape([new THREE.Vector2(-d / 2, 0), new THREE.Vector2(d / 2, 0), new THREE.Vector2(0, h)]);
  const g = new THREE.ExtrudeGeometry(s, { depth: w, bevelEnabled: false }); g.translate(0, 0, -w / 2); g.rotateY(Math.PI / 2); return g;
}
const lateM = (key, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, ...o }); LATE.push([m, key]); return m; };
function sunGlow(dir, c, k = 1) { skyU.uGlowD.value.set(...dir); skyU.uGlowC.value.set(c); skyU.uGlow.value = k; }

// ---------------------------------------------------------------- the sea: one wave mesh (shaded in facets), anchored per shot
const SEA_U = { uT: { value: 0 }, uAmp: { value: .6 }, uFoam: { value: .5 } };
const seaM = new THREE.MeshStandardMaterial({ color: 0x2a6a8c, roughness: .32, metalness: .08, flatShading: true });
seaM.onBeforeCompile = (s) => {
  Object.assign(s.uniforms, SEA_U);
  const WV = `float wv(vec2 p, float t){ return sin(p.x*.071 + t*.9)*.55 + sin(p.y*.083 - t*.7 + 1.3)*.45 + sin((p.x+p.y)*.19 + t*1.7)*.22 + sin((p.x-p.y*.6)*.37 - t*2.3)*.12 + sin(p.x*.61 + p.y*.53 + t*3.1)*.06; }`;
  s.vertexShader = "uniform float uT, uAmp; varying float vH;\n" + WV + "\n" + s.vertexShader.replace("#include <begin_vertex>",
    "#include <begin_vertex>\n vec4 wp0 = modelMatrix * vec4(position, 1.); float hh = wv(wp0.xz, uT); vH = hh / 1.4; transformed.z += hh * uAmp;");
  s.fragmentShader = "uniform float uFoam; varying float vH;\n" + s.fragmentShader.replace("#include <color_fragment>",
    "#include <color_fragment>\n diffuseColor.rgb = mix(diffuseColor.rgb * (.82 + .3 * vH), vec3(.86, .9, .93), smoothstep(.62, .95, vH) * uFoam);");
};
const seaGeo = new THREE.PlaneGeometry(2, 2, 210, 210);
{ const p = seaGeo.attributes.position, f = (v) => 1300 * (.12 * v + .88 * v * v * v); for (let i = 0; i < p.count; i++) p.setXY(i, f(p.getX(i)), f(p.getY(i))); }
const SEA_W = new THREE.Mesh(seaGeo, seaM); SEA_W.rotation.x = -Math.PI / 2; SEA_W.receiveShadow = true; SEA_W.frustumCulled = false; scene.add(SEA_W);
let SEA_ANCHOR = false;
function seaOn(c, amp, ax, az, o = {}) { SEA_W.visible = true; seaM.color.set(c); SEA_U.uAmp.value = amp; SEA_U.uFoam.value = o.foam ?? .45; SEA_W.position.set(ax ?? camera.position.x, o.y ?? 0, az ?? camera.position.z); SEA_ANCHOR = ax === undefined; }
const SKYG = grp(WORLD);
const CL_DAY = cloudField(SKYG, 60, [-900, 900], [96, 130], [-900, 900], 16, 0xf4f6f8, 3);
const CL_DUSK = cloudField(SKYG, 60, [-900, 900], [80, 120], [-900, 900], 18, 0x7a5a6a, 23);
const CL_STORM = cloudField(SKYG, 64, [-900, 900], [52, 84], [-900, 900], 17, 0x2a2e3a, 31);
const CL_SETS = [CL_DAY, CL_DUSK, CL_STORM];

// ---------------------------------------------------------------- Roanoke Island: sand, grass, pines, oaks; the settlement at CX, CZ
const IRX = 100, IRZ = 115, CX = 0, CZ = 40, GG = 1.15;
function GYi(x, z) { const q = Math.hypot(x / IRX, z / IRZ); if (q < .92) return GG; if (q < 1) return 1.0; if (q < 1.09) return 1.0 - (q - 1) / .09 * 1.7; return -.7; }
const ISLAND = grp(WORLD);
{ const sg = new THREE.CylinderGeometry(1, 1.09, 1.7, 90); sg.scale(IRX, 1, IRZ); const s = new THREE.Mesh(sg, pm(0xdcc79a, { roughness: .95 })); s.position.y = .15; s.receiveShadow = true; ISLAND.add(s);
  const gg = new THREE.CylinderGeometry(1, 1, .4, 90); gg.scale(IRX * .92, 1, IRZ * .92); const g = new THREE.Mesh(gg, pm(0x5c8a40, { roughness: .95 })); g.position.y = GG - .2; g.receiveShadow = true; ISLAND.add(g);
  const cl = new THREE.Mesh(new THREE.CircleGeometry(30, 40), pm(0x6e9448, { roughness: .95 })); cl.rotation.x = -Math.PI / 2; cl.position.set(CX, GG + .005, CZ + 4); cl.scale.y = 1.15; cl.receiveShadow = true; ISLAND.add(cl);
  const path = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 66), pm(0x9a8a62, { roughness: 1 })); path.rotation.x = -Math.PI / 2; path.position.set(.5, GG + .01, CZ + 50); path.receiveShadow = true; ISLAND.add(path); }
const TREES = [];
for (let i = 0; i < 1400 && TREES.length < 430; i++) {
  const x = (hash(i * 1.71 + 3) - .5) * 2 * IRX, z = (hash(i * 2.93 + 7) - .5) * 2 * IRZ, q = Math.hypot(x / IRX, z / IRZ);
  if (q > .87 || Math.hypot(x - CX, (z - CZ) / 1.15) < 32 || (Math.abs(x - .5) < 6.5 && z > CZ)) continue;
  TREES.push([x, z, 2.1 + hash(i * 5.3) * 1.7]);
}
forest(ISLAND, TREES, { gy: () => GG, seed: 3 });
const leafM = pm(0x4f7d3a, { roughness: .85, flatShading: true });
function oak(parent, x, z, s = 1, y = GG) {             // a broad tree: a thick trunk and a cluster of leafy blobs
  const g = grp(parent, x, y, z); cyl(.42 * s, .6 * s, 4.2 * s, 0x5a4030, 0, 2.1 * s, 0, 10, g);
  for (let k = 0; k < 6; k++) { const m = new THREE.Mesh(GEO.oakL ??= new THREE.IcosahedronGeometry(1, 0), leafM); m.position.set((hash(k + x) - .5) * 2.8 * s, (4.7 + hash(k * 3 + z) * 1.5) * s, (hash(k * 7 + x) - .5) * 2.8 * s); m.scale.setScalar((1.5 + hash(k * 5 + x) * .8) * s); m.castShadow = m.receiveShadow = true; g.add(m); }
  return g;
}
for (let i = 0; i < 9; i++) { const a = 1.0 + i * .52, r = 31 + hash(i * 3) * 4; oak(ISLAND, CX + Math.sin(a) * r, CZ + Math.cos(a) * r * 1.1, .9 + hash(i) * .3); }
const OAKC = oak(ISLAND, -9, 64, 1.15);               // the tree by the path (the sign in 1587, CRO in 1590)
const TUFTS = new THREE.InstancedMesh(new THREE.ConeGeometry(.16, .6, 4), pm(0x6a9a46, { roughness: .9 }), 500);
for (let i = 0; i < 500; i++) { const a = hash(i * 3.1) * 6.28, r = Math.sqrt(hash(i * 5.7)) * 36; M4.compose(PP.set(CX + Math.sin(a) * r, GG + .2, CZ + 6 + Math.cos(a) * r * 1.2), Q.identity(), SC.set(1, .6 + hash(i) * .9, 1)); TUFTS.setMatrixAt(i, M4); }
TUFTS.frustumCulled = false; TUFTS.receiveShadow = true; ISLAND.add(TUFTS);
// carvings on the oak: CRO (1590) and the imagined cross (1587), on patches that wrap the trunk
const CROP_A = Math.PI / 4, crPatch = (key, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9, transparent: !!o.tr, depthWrite: !o.tr, ...o.m }); LATE.push([m, key]);
  const pt = new THREE.Mesh(new THREE.CylinderGeometry(.626, .626, o.h ?? .62, 18, 1, true, CROP_A - .7, 1.4), m); pt.position.set(-9, GG + (o.y ?? 1.8), 64); ISLAND.add(pt); return pt; };
const CRO = crPatch("cro");
const XMARK = crPatch("crossmark", { tr: true, y: 2.5, h: .7, m: { emissive: 0xffd890, emissiveIntensity: 0 } });
const CROW = [-9 + Math.sin(CROP_A) * .62, GG + 1.8, 64 + Math.cos(CROP_A) * .62];      // the carving's centre, and its outward normal
const CRON = [Math.sin(CROP_A), 0, Math.cos(CROP_A)];

// ---- the settlement in 1587: cottages with thatched roofs, chimney smoke
const SET87 = grp(ISLAND);
const ROOF_M = pm(0xb4955a, { roughness: .95, flatShading: true });
function cottage(parent, x, z, ry) {
  const g = grp(parent, x, GG, z, ry), w = 5.2, d = 4, h = 2.4, B = 0x4a3222;
  bx(w, h, d, 0xdccba4, 0, h / 2, 0, g);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) bx(.26, h + .02, .26, B, sx * w / 2, h / 2, sz * d / 2, g);
  for (const sz of [-1, 1]) { bx(w + .1, .24, .26, B, 0, h - .1, sz * d / 2, g); bx(.18, h, .24, B, -.35, h / 2, sz * d / 2, g, false); bx(.18, h, .24, B, 1.9, h / 2, sz * d / 2, g, false); bx(2.25, .16, .24, B, -1.475, 1.0, sz * d / 2, g, false); }
  bx(1.0, 1.75, .12, 0x5a3a24, .9, .875, d / 2 + .07, g); bx(.7, .6, .1, 0x241a12, -1.3, 1.5, d / 2 + .07, g, false);
  const roof = new THREE.Mesh(GEO.roofP ??= prismG(w + .8, 2.2, d + 1.1), ROOF_M); roof.position.y = h; roof.castShadow = roof.receiveShadow = true; g.add(roof);
  bx(w + .9, .22, .34, 0x7a5e34, 0, h + 2.18, 0, g, false); bx(.8, 2.0, .8, 0x8a7a6a, w / 2 - .9, h + 1.7, -.7, g);
  g.userData.chim = [w / 2 - .9, h + 2.8, -.7]; return g;
}
const COTA = [.95, 1.65, 2.35, 3.05, 3.75, 4.45, 5.15];
const COTS = COTA.map((a) => { const x = CX + Math.sin(a) * 15, z = CZ + Math.cos(a) * 15 * 1.05; return cottage(SET87, x, z, face(x, z, CX, CZ)); });
const SMK_M = new THREE.MeshStandardMaterial({ color: 0xd8d8d4, transparent: true, opacity: .5, roughness: 1, depthWrite: false });
const CHSMOKE = []; COTS.forEach((c, j) => { for (let i = 0; i < 4; i++) { const s = new THREE.Mesh(GEO.ico1 ??= new THREE.IcosahedronGeometry(1, 1), SMK_M); SET87.add(s); CHSMOKE.push([s, c, j * 4 + i]); } });
function chimneys(t) { CHSMOKE.forEach(([s, c, i]) => { const ph = (t * .22 + hash(i) * 4) % 1; c.localToWorld(PV.set(...c.userData.chim)); s.position.set(PV.x + ph * 2.5, PV.y + ph * 5, PV.z + ph * 1.2); s.scale.setScalar(.4 + ph * 1.1); }); }
const LOGC = cyl(.24, .24, 4.4, 0x7a5a3c, 0, 0, 0, 8, SET87); LOGC.rotation.z = Math.PI / 2;            // the log two men carry
const HAMMER = grp(WORLD); bx(.08, .5, .08, 0x6a4a2a, 0, -.2, 0, HAMMER); bx(.24, .12, .12, 0x3a3a3e, 0, -.46, 0, HAMMER); HAMMER.visible = false;

// ---- the settlement in 1590: the palisade, the gate post with the word, debris where the houses were, the dug-up chests
const FORT = grp(ISLAND);
const PAL_R = 16, GATE = .21;
{ const A = []; for (let i = 0; i < 150; i++) { const a = i / 150 * Math.PI * 2; if (a > GATE && a < Math.PI * 2 - GATE) A.push(a); }
  const logs = new THREE.InstancedMesh(new THREE.CylinderGeometry(.3, .34, 1, 7), pm(0xffffff, { roughness: .9 }), A.length), tips = new THREE.InstancedMesh(new THREE.ConeGeometry(.31, .8, 7), pm(0xffffff, { roughness: .9 }), A.length);
  const col = new THREE.Color(), E = new THREE.Euler();
  A.forEach((a, i) => { const h = 4.2 + hash(i * 3.3) * .7, x = CX + Math.sin(a) * PAL_R, z = CZ + Math.cos(a) * PAL_R; Q.setFromEuler(E.set((hash(i) - .5) * .05, hash(i * 7) * 3, (hash(i * 5) - .5) * .05));
    M4.compose(PP.set(x, GG + h / 2 - .1, z), Q, SC.set(1, h, 1)); logs.setMatrixAt(i, M4); logs.setColorAt(i, col.set(0x7a5a3c).offsetHSL(0, 0, (hash(i * 9) - .5) * .08));
    M4.compose(PP.set(x, GG + h + .3, z), Q, SC.set(1, 1, 1)); tips.setMatrixAt(i, M4); tips.setColorAt(i, col.set(0x6a4a30)); });
  for (const m of [logs, tips]) { m.castShadow = m.receiveShadow = true; m.frustumCulled = false; FORT.add(m); } }
const GP = (s) => [CX + Math.sin(s * GATE) * PAL_R, CZ + Math.cos(s * GATE) * PAL_R];
cyl(.36, .4, 5.0, 0x6a4a30, GP(-1)[0] - .2, GG + 2.4, GP(-1)[1], 9, FORT);
const POST = grp(FORT, GP(1)[0] + .3, GG, GP(1)[1] + .1, GATE);
bx(1.5, 5.2, .9, 0xb49a72, 0, 2.6, 0, POST); bx(1.62, .18, 1.0, 0x8a7050, 0, 5.25, 0, POST, false);
const WORDM = lateM("croatoan", { roughness: .85 }); const WORD = plane(1.38, .44, WORDM, 0, 1.85, .456, 0, 0, POST);
POST.updateMatrixWorld(true); const WORDP = WORD.getWorldPosition(new THREE.Vector3()).toArray();
const WORDN = [Math.sin(GATE), 0, Math.cos(GATE)];
const WEEDS = new THREE.InstancedMesh(new THREE.ConeGeometry(.2, 1, 4), pm(0x7a9a40, { roughness: .9 }), 420);
for (let i = 0; i < 420; i++) { const a = hash(i * 2.3) * 6.28, r = Math.sqrt(hash(i * 4.1)) * 15.3; M4.compose(PP.set(CX + Math.sin(a) * r, GG + .3, CZ + Math.cos(a) * r), Q.identity(), SC.set(1 + hash(i) * .6, .5 + hash(i * 7) * .9, 1)); WEEDS.setMatrixAt(i, M4); }
WEEDS.frustumCulled = false; WEEDS.castShadow = true; FORT.add(WEEDS);
for (let k = 0; k < 7; k++) {                           // the houses, taken down: low piles of beams, planks and chimney stones
  const a = COTA[k], x = CX + Math.sin(a) * 9.5, z = CZ + Math.cos(a) * 9.5, g = grp(FORT, x, GG, z, hash(k) * 3);
  for (let j = 0; j < 6; j++) { const p = bx(3.6 + hash(j + k) * 1.4, .26, .3, j % 3 ? 0x6a4c30 : 0x5a4028, (hash(j * 3 + k) - .5) * 1.2, .14 + Math.floor(j / 2) * .24, (j % 2 - .5) * .7, g); p.rotation.y = (hash(j * 5 + k) - .5) * .6; }
  for (let j = 0; j < 5; j++) ico(.3 + hash(j * 7 + k) * .25, 0, 0x8a8278, 2.2 + hash(j + k) * 1.2, .2, (hash(j * 9 + k) - .5) * 1.6, g);
}
for (let k = 0; k < 4; k++) { const b = cyl(.12, .12, 1.6, 0x34343a, -4 + k * .5, GG + .12, 34 + k * .3, 8, FORT); b.rotation.z = Math.PI / 2; b.rotation.y = hash(k) * .6; }   // iron bars, a small gun
{ const gun = cyl(.22, .28, 2.0, 0x2c2c30, 5, GG + .3, 33, 10, FORT); gun.rotation.z = Math.PI / 2 - .1; gun.rotation.y = .7; }
const CHESTS = grp(FORT, 13, GG, 62);
{ const pit = new THREE.Mesh(new THREE.CircleGeometry(2.3, 24), pm(0x2e2014, { roughness: 1 })); pit.rotation.x = -Math.PI / 2; pit.position.set(.6, .012, -1.4); pit.scale.y = .7; CHESTS.add(pit);
  for (let j = 0; j < 7; j++) { const a = j / 7 * 6.28; const m = ico(.8 + hash(j) * .3, 1, 0x5a4028, .6 + Math.cos(a) * 2.8, .05, -1.4 + Math.sin(a) * 2.0, CHESTS); m.scale.y = .38; } }
function chest(parent, x, z, ry, open = 1, tip = 0) {
  const g = grp(parent, x, 0, z, ry); g.rotation.z = tip; bx(1.3, .7, .8, 0x5a3a22, 0, .35, 0, g); bx(1.32, .1, .82, 0x2a2420, 0, .62, 0, g, false);
  for (const sx of [-.42, .42]) bx(.08, .72, .84, 0x2a2420, sx, .36, 0, g, false); bx(1.14, .05, .62, 0x1a120c, 0, .705, 0, g, false);
  const lp = grp(g, 0, .7, -.4); rb(1.32, .22, .82, .08, 0x5a3a22, 0, .11, .41, lp); lp.rotation.x = -open * 1.9; return g;
}
chest(CHESTS, -1.0, .6, .2); chest(CHESTS, 1.4, .3, -.35, .7); chest(CHESTS, 2.8, 1.8, 1.2, 0, 1.4);
const PAGES = []; for (let i = 0; i < 16; i++) PAGES.push(sheet(CHESTS, .46, .6, "page", -2.6 + hash(i * 3) * 6.4, .015 + i * .001, 1.6 + hash(i * 5) * 2.4, hash(i * 7) * 6));
for (let i = 0; i < 3; i++) { const b = bx(.5, .1, .66, [0x5a2a22, 0x3a2a1a, 0x2a3a4a][i], -2.0 + i * 1.6, .06, 3.1 - i * .5, CHESTS); b.rotation.y = hash(i) * 2; }
{ const ar = rb(.8, .9, .3, .14, 0x7a4a2a, 3.6, .16, 3.0, CHESTS); ar.rotation.x = -Math.PI / 2; ar.rotation.z = .5; }
const PAINT = grp(CHESTS, -1.0, 0, 1.25);               // the ruined painting, leaning on the open chest
{ for (const [w, h, x, y] of [[.98, .07, 0, .74], [.98, .07, 0, .0], [.07, .8, -.46, .37], [.07, .8, .46, .37]]) bx(w, h, .06, 0x6a4a2a, x, y, 0, PAINT); plane(.86, .68, lateM("ruined"), 0, .37, .02, 0, 0, PAINT); PAINT.rotation.x = -.3; }

// ---------------------------------------------------------------- a fire through the trees at night, and the smoke White sees by day
const FIRE = grp(ISLAND, -14, GG, 80);
const flameM = new THREE.MeshBasicMaterial({ color: 0xffb040, transparent: true, opacity: .9, depthWrite: false, blending: THREE.AdditiveBlending });
const flameM2 = new THREE.MeshBasicMaterial({ color: 0xff5a1a, transparent: true, opacity: .85, depthWrite: false, blending: THREE.AdditiveBlending });
const FL = []; for (let i = 0; i < 10; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.6 + hash(i) * .6, 2 + hash(i * 3) * 2.4, 6), i % 3 ? flameM : flameM2); c.position.set((hash(i * 5) - .5) * 4, 1, (hash(i * 7) - .5) * 3); FIRE.add(c); FL.push(c); }
function burn(t, k = 1) { FL.forEach((c, i) => { const f = .7 + .3 * Math.sin(t * (7 + i) + i * 2) + .2 * hash(Math.floor(t * 12) + i); c.scale.set(k, f * k, k); c.position.y = f * k * 1.1; }); }
const SMOKEC = []; { const m = new THREE.MeshStandardMaterial({ color: 0x8a8a8c, transparent: true, opacity: .55, roughness: 1, depthWrite: false }); for (let i = 0; i < 16; i++) { const s = new THREE.Mesh(GEO.ico1 ??= new THREE.IcosahedronGeometry(1, 1), m); FIRE.add(s); SMOKEC.push(s); } }
function smokeCol(t, k = 1) { SMOKEC.forEach((s, i) => { const ph = (t * .05 + hash(i)) % 1; s.visible = k > 0; s.position.set((hash(i * 3) - .5) * 4 + ph * 14, 4 + ph * 46, (hash(i * 5) - .5) * 4 - ph * 6); s.scale.setScalar((2.2 + ph * 7) * k); }); }

// ---------------------------------------------------------------- ships: the English galleon (bow +z), a toy for the maps, the rowboat
const SAIL_TEX = pix(256, 256, (g, w, h) => { g.fillStyle = "#efe4c8"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(120,100,70,.18)"; for (let x = 0; x < w; x += 32) g.fillRect(x, 0, 3, h); for (let k = 0; k < 200; k++) { g.fillStyle = `rgba(120,100,70,${hash(k) * .05})`; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 8, 3); } });
function sailG(w, h, b) { const g = new THREE.PlaneGeometry(w, h, 8, 6), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) / (w / 2), y = p.getY(i) / (h / 2); p.setZ(i, b * (1 - x * x * .7) * (1 - ((y + .2) / 1.25) ** 2)); } g.computeVertexNormals(); return g; }
const hullHW = (z, y) => 2.4 * (1 - .62 * clamp((z - 3.5) / 6.5) ** 1.4) * (1 - .16 * clamp((-z - 5.4) / 2.7)) * (.68 + .32 * clamp((y + 1.2) / 3.4));
function densify(pts, step) { const o = []; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / step)); for (let k = 0; k < n; k++) o.push([lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)]); } return o; }
function makeShip(o = {}) {
  const g = grp(WORLD), body = grp(g), dark = !!o.dark, SK = o.scale ?? 1.35; g.scale.setScalar(SK);
  const sh = new THREE.Shape(densify([[-8.1, 2.55], [-7.6, -.3], [-6.2, -1.2], [5.0, -1.2], [8.0, .3], [9.9, 2.9], [7.6, 2.55]], 1.0).map(([a, b]) => new THREE.Vector2(a, b)));
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 2, steps: 4, bevelEnabled: false }); geo.translate(0, 0, -1);
  { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const a = p.getX(i), b = p.getY(i), e = p.getZ(i); p.setXYZ(i, -e * hullHW(a, b), b, a); } geo.computeVertexNormals(); }
  tone3(geo, [1.85, .2], dark ? [0x2a2a2e, 0x3a3028, 0x1e1a16] : [0x8a3424, 0x5e3e24, 0x2e241c]);
  const hull = new THREE.Mesh(geo, HULL_M); hull.castShadow = hull.receiveShadow = true; body.add(hull);
  const WOOD = dark ? 0x3a3230 : 0x6a4226, DECKC = dark ? 0x5a4a3a : 0x8a6a48;
  for (const [z0, z1] of [[-7.8, -3.6], [-3.6, .6], [.6, 4.8], [4.8, 8.4]]) { const zc = (z0 + z1) / 2; bx(2 * hullHW(zc, 2.45) - .3, .1, z1 - z0, DECKC, 0, 2.45, zc, body); }
  for (const s of [-1, 1]) for (let z = -4.6; z < 7.6; z += 1.2) {                // the bulwarks, following the hull's taper
    const x0 = s * (hullHW(z, 2.55) - .06), x1 = s * (hullHW(z + 1.2, 2.55) - .06), b = bx(.1, .7, 1.22, WOOD, (x0 + x1) / 2, 2.9, z + .6, body); b.rotation.y = Math.atan2(x1 - x0, 1.2); }
  for (const s of [-1, 1]) for (let k = 0; k < 5; k++) { const z = -3.6 + k * 2.1; bx(.06, .45, .5, 0x16120e, s * (hullHW(z, 1.35) + .02), 1.35, z, body, false); }
  rb(2 * hullHW(-6.4, 2.55) - .1, 1.6, 3.4, .1, WOOD, 0, 3.25, -6.4, body); bx(2 * hullHW(-6.4, 2.55), .12, 3.5, DECKC, 0, 4.06, -6.4, body);
  for (const s of [-1, 1]) bx(.1, .6, 3.4, WOOD, s * (hullHW(-6.4, 2.55) - .05), 4.4, -6.4, body); bx(2 * hullHW(-8, 2.55), .6, .1, WOOD, 0, 4.4, -8.05, body);
  const win = []; for (let i = 0; i < 3; i++) { const w = rb(.5, .45, .08, .04, 0, -.8 + i * .8, 3.25, -8.12, body, false); w.material = em(0xffd08a, 0); win.push(w); }
  rod([0, 4.1, -8.0], [0, 5.3, -8.35], .05, 0x2a2018, body); const lant = rb(.42, .58, .42, .1, 0, 0, 5.55, -8.4, body, false); lant.material = em(0xffc070, 0);
  rb(2 * hullHW(6.4, 2.55) - .1, .9, 2.6, .1, WOOD, 0, 2.95, 6.5, body); rod([0, 2.9, 9.4], [0, 5.4, 14.2], .14, 0x5a3a22, body);
  const MST = 0x6a4a2a, SAILC = dark ? 0x8a8478 : 0xffffff;
  const sailM = new THREE.MeshStandardMaterial({ color: SAILC, map: dark ? null : SAIL_TEX, roughness: .85, side: DS });
  const crossM = o.cross ? lateM("sailx", { roughness: .85, side: DS }) : sailM;
  const masts = [[.8, 15, 2.5], [6.0, 12, 2.5], [-5.6, 8.5, 4.1]], sails = [], furl = [];
  for (const [z, h, y0] of masts) cyl(.2, .26, h, MST, 0, y0 + h / 2, z, 9, body);
  cyl(.75, .5, .45, MST, 0, 12.2, .8, 10, body); cyl(.62, .42, .4, MST, 0, 10.2, 6.0, 10, body);
  const square = (z, yTop, w, h, m) => {                 // a yard and a square sail hanging from it (scale y to furl)
    cyl(.12, .12, w + .6, MST, 0, yTop + .05, z + .25, 6, body).rotation.z = Math.PI / 2;
    const sg = grp(body, 0, yTop, z + .42), s = new THREE.Mesh(sailG(w, h, .9), m); s.position.y = -h / 2; s.castShadow = true; sg.add(s); sails.push(sg);
    const f = cyl(.3, .3, w * .9, 0xe8dcc0, 0, yTop - .2, z + .4, 8, body); f.rotation.z = Math.PI / 2; f.material = pm(dark ? 0x8a8478 : 0xe8dcc0); furl.push(f);
  };
  square(.8, 9.6, 8.6, 5.0, crossM); square(.8, 15.0, 5.6, 2.9, sailM); square(6.0, 8.2, 7.0, 4.0, sailM); square(6.0, 13.6, 4.8, 2.8, sailM);
  { const s = new THREE.Shape([new THREE.Vector2(-2.6, 6.6), new THREE.Vector2(3.0, 11.6), new THREE.Vector2(.4, 5.4)]); const lg = new THREE.ShapeGeometry(s); lg.rotateY(-Math.PI / 2);
    const lat = new THREE.Mesh(lg, sailM); lat.position.set(0, 0, -5.6 + .3); lat.castShadow = true; body.add(lat); sails.push(lat); rod([0, 6.4, -2.4], [0, 11.8, -8.8], .08, MST, body); }
  for (const s of [-1, 1]) for (const z of [-.4, .8, 2.0]) rod([s * .35, 12, .8], [s * (hullHW(z, 2.55) - .05), 2.9, z], .03, 0x2a2018, body);
  for (const s of [-1, 1]) for (const z of [5.2, 6.4]) rod([s * .3, 10.1, 6.0], [s * (hullHW(z, 2.55) - .05), 2.9, z], .03, 0x2a2018, body);
  rod([0, 17.2, .8], [0, 10.2, 6.0], .035, 0x2a2018, body); rod([0, 14.2, 6.0], [0, 5.3, 14.0], .035, 0x2a2018, body); rod([0, 17.2, .8], [0, 4.5, -7.9], .035, 0x2a2018, body);
  rod([0, 17.3, .8], [0, 18.9, .8], .06, MST, body);
  const flag = grp(body, 0, 18.3, .8); { const f = plane(1.9, 1.15, dark ? pm(0x2a2a2e, { side: DS }) : lateM("stgeorge", { side: DS }), 0, 0, 1.0, 0, Math.PI / 2, flag); f.castShadow = false; }
  g.visible = false; g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; });
  const S = { g, body, sails, furl, flag, win, lant, SK };
  S.sail = (k) => { sails.forEach((s, i) => { s.visible = k > .06; if (i < 4) s.scale.y = Math.max(.06, k); }); furl.forEach((f) => (f.visible = k < .5)); };
  return S;
}
const SHIPS = [makeShip({ cross: true }), makeShip({ scale: 1.15 }), makeShip({ scale: .95 })];
const PIRATE = makeShip({ dark: true, scale: 1.25 });
const ALLSHIPS = [...SHIPS, PIRATE];
function poseShip(S, x, z, ry, t, o = {}) {
  const r = o.rock ?? 1; S.g.visible = true; S.g.position.set(x, (o.y ?? -.3) + Math.sin(t * .9 + x) * .12 * r, z); S.g.rotation.set(0, ry, 0);
  S.body.rotation.set(Math.sin(t * .7 + z) * .02 * r + (o.pitch ?? 0), 0, Math.sin(t * .55 + x) * .035 * r + (o.roll ?? 0), "YXZ");
  S.sail(o.sail ?? 1); S.flag.rotation.y = Math.sin(t * 3 + x) * .22; const n = o.night ?? 0; S.win.forEach((w) => (w.material.emissiveIntensity = n * 1.6)); S.lant.material.emissiveIntensity = n * 3;
  S.g.updateMatrixWorld(true);
}
const SW = (S, x, y, z) => S.body.localToWorld(PV.set(x, y, z)).toArray();        // a point on a ship, in the world
function onDeck(F, S, lx, ly, lz, lry, t, o = {}) {      // a figure standing on a ship's deck (in the ship's frame)
  const p = SW(S, lx, ly, lz); standB(F, p[0], p[2], S.g.rotation.y + lry, t, { abs: true, y: p[1], ...o }); F.tilt.rotation.set(S.body.rotation.x, 0, S.body.rotation.z);
}
function toyShip(parent, red) { const g = grp(parent); rb(.34, .16, .9, .06, red ? 0x5a2a1a : 0x5a3a22, 0, .08, 0, g); cyl(.02, .02, .8, 0x3a2a1a, 0, .5, 0, 5, g); plane(.5, .42, pm(red ? 0xb83a2a : 0xeee4c8, { side: DS }), 0, .55, .05, 0, 0, g).castShadow = true; return g; }
// ---- the rowboat (bow +z): a toy hull, two rowers' seats, four oars, a lantern on a pole at the stern
const BOAT = (() => {
  const g = grp(WORLD), body = grp(g);
  const shp = [[-1.15, -3.3], [1.15, -3.3], [1.3, .8], [.6, 2.9], [0, 3.6], [-.6, 2.9], [-1.3, .8]];
  const hg = new THREE.ExtrudeGeometry(new THREE.Shape(shp.map(([a, b]) => new THREE.Vector2(a, b))), { depth: 1.0, bevelEnabled: true, bevelThickness: .12, bevelSize: .12, bevelSegments: 2 });
  hg.rotateX(Math.PI / 2); hg.translate(0, 1.0, 0); tone3(hg, [.55], [0x7a5232, 0x3a2a1e]); const h = new THREE.Mesh(hg, HULL_M); h.castShadow = h.receiveShadow = true; body.add(h);
  const ig = new THREE.ShapeGeometry(new THREE.Shape(shp.map(([a, b]) => new THREE.Vector2(a * .86, b * .9)))); ig.rotateX(Math.PI / 2); const inner = new THREE.Mesh(ig, pm(0x3a2616, { side: DS })); inner.position.y = 1.13; body.add(inner);
  for (const z of [-1.0, .7]) bx(2.3, .12, .45, 0x8a6a48, 0, 1.2, z, body);
  const oars = []; for (const z of [-.75, .95]) for (const s of [-1, 1]) { const p = grp(body, s * 1.32, 1.18, z); bx(4.2, .08, .1, 0xc8a878, s * 1.0, 0, 0, p, false); bx(.6, .04, .26, 0xc8a878, s * 2.9, 0, 0, p, false); p.userData.s = s; oars.push(p); }
  rod([.85, 1.1, -2.95], [.85, 3.6, -3.2], .05, 0x3a2a1a, body); const lant = rb(.3, .42, .3, .08, 0, .85, 3.75, -3.22, body, false); lant.material = em(0xffc070, 0);
  g.visible = false; return { g, body, oars, lant };
})();
function poseBoat(x, z, ry, t, o = {}) {
  BOAT.g.visible = true; BOAT.g.position.set(x, -.35 + Math.sin(t * 1.4 + x) * .06, z); BOAT.g.rotation.set(0, ry, 0); BOAT.body.rotation.set(Math.sin(t * 1.1) * .02, 0, Math.sin(t * .9 + 1) * .03, "YXZ");
  const row = o.row ?? 1, ph = t * 2.4;
  BOAT.oars.forEach((p) => { const s = p.userData.s; p.rotation.set(0, s * (row ? Math.sin(ph) * .42 : .9), -s * (row ? .3 + .14 * Math.max(0, Math.cos(ph)) : .05), "YXZ"); });
  BOAT.lant.material.emissiveIntensity = (o.night ?? 0) * 3; BOAT.g.updateMatrixWorld(true); return ph;
}
const BW = (x, y, z) => BOAT.body.localToWorld(PV.set(x, y, z)).toArray();
function inBoat(F, lx, lz, lry, t, o = {}) {           // standing in the boat (legs hidden in the hull) or rowing on a seat
  const p = BW(lx, o.seat ? .58 : .3, lz), ry = BOAT.g.rotation.y + lry;
  if (o.seat) sitB(F, p[0], p[2], ry, p[1], { a: o.a, lean: o.lean ?? 0, hy: o.hy ?? 0, hp: o.hp ?? 0 });
  else standB(F, p[0], p[2], ry, t, { abs: true, y: p[1], ...o });
  F.tilt.rotation.set(BOAT.body.rotation.x, 0, BOAT.body.rotation.z);
}

// ---------------------------------------------------------------- people of 1587: John White, Eleanor and Ananias Dare, colonists, sailors, soldiers; 2012 diggers
const SKIN = [0xf2c9a0, 0xe8b890, 0xd8a47c, 0xf0c8a4, 0xe0b088, 0xc89070];
const ruff = (F, c = 0xf4f0e6) => rb(.88, .1, .64, .05, c, 0, TOR + .03, 0, F.torso);
const coif = (F) => rb(.76, .17, .68, .07, 0xf4f0e6, 0, HH + .07, -.02, F.head);
const capK = (F, c) => rb(HW + .08, .22, HD + .08, .1, c, 0, HH + .06, -.01, F.head);
const WHITE = makeBlock({ top: 0x3a3036, coat: 0x2e2a30, pants: 0x2a2420, skin: 0xecc09a, hair: "short", hairC: 0xb8b4ac, hat: 0x1e1a1c, shoe: 0x1a1412, seed: 15 });
ruff(WHITE); rb(.6, .24, .56, .05, 0x1e1a1c, 0, HH + .42, 0, WHITE.head);
const ELEANOR = makeBlock({ top: 0x7a3a3a, dress: 0x5a4a6a, pants: 0x5a4a6a, skin: 0xf2cfae, hair: "long", hairC: 0x8a5a32, shoe: 0x2a1e18, seed: 16 });
coif(ELEANOR); rb(.56, .95, .03, .01, 0xece4d2, 0, .08, TD / 2 + .05, ELEANOR.torso);
const ANANIAS = makeBlock({ top: 0x4a5a3a, pants: 0x3a3226, skin: 0xe0b088, hair: "short", hairC: 0x5a3a20, hat: 0x3a2e22, shoe: 0x2a1e16, seed: 17 }); ruff(ANANIAS, 0xe8e2d4);
const COL = [[0x6a5a3a, 0x3a3226, "short", 0x3a2a1a, 0, 0x4a3a2a], [0x8a4a3a, 0x4a3a5a, "long", 0x6a4a2a, 1], [0x5a6a7a, 0x3a3a3a, "short", 0x2a1a10, 0], [0x7a6a4a, 0x5a3a3a, "bun", 0xa87a4a, 1],
  [0x8a6a3a, 0x3a3226, "short", 0x8a5a2a, 0, 0, .72], [0x6a4a6a, 0x6a4a6a, "long", 0x5a3a20, 1, 0, .72]].map(([top, pants, hair, hairC, w, hat, sc], i) => {
  const F = makeBlock({ top, pants, hair, hairC, dress: w ? pants : undefined, hat: hat || undefined, skin: SKIN[(i * 2 + 1) % 6], scale: sc ?? 1, seed: 20 + i }); if (w) coif(F); return F; });
const SAIL = [0, 1, 2, 3].map((i) => { const F = makeBlock({ top: [0x8a7a6a, 0x5a6a7a, 0x7a5a4a, 0x6a6a5a][i], pants: 0x4a4a52, skin: SKIN[[1, 2, 4, 5][i]], hair: "short", hairC: [0x3a2a1a, 0x8a5a2a, 0x1a1a1a, 0x6a4a2a][i], seed: 30 + i }); capK(F, [0xb83a2a, 0x2a4a7a, 0x6a6a3a, 0xb83a2a][i]); return F; });
const TRUMP = makeBlock({ top: 0x2a4a7a, pants: 0x4a4a52, skin: SKIN[0], hair: "short", hairC: 0x8a5a2a, seed: 35 }); capK(TRUMP, 0xc8a040);
{ const tr = grp(TRUMP.arm[0], 0, -.72, .16); cyl(.035, .035, .62, 0xd8b04a, 0, 0, .3, 8, tr).rotation.x = Math.PI / 2; const bell = cyl(.03, .14, .2, 0xe0b850, 0, 0, .66, 12, tr); bell.rotation.x = Math.PI / 2; TRUMP.trumpet = tr; }
const SOLD = [0, 1, 2, 3].map((i) => { const F = makeBlock({ top: i % 2 ? 0x2a4a7a : 0xa83a2a, pants: 0x3a3a3a, skin: SKIN[(i + 2) % 6], hair: "short", hairC: 0x3a2a1a, seed: 40 + i });
  rb(.98, .05, .9, .02, 0x9aa0a8, 0, HH + .05, 0, F.head); rb(HW + .04, .26, HD + .04, .12, 0xa8aeb6, 0, HH + .2, 0, F.head); rb(.08, .16, .5, .03, 0xa8aeb6, 0, HH + .38, 0, F.head);
  rod([0, -.7, 0], [0, 4.4, 0], .04, 0x6a4a2a, F.arm[1]).position.set(0, 1.0, .12); bx(.12, .5, .04, 0x9aa0a8, 0, 3.6, .12, F.arm[1]); return F; });
const ARCH = [0, 1, 2].map((i) => makeBlock({ top: [0x4a7a9a, 0xd8a03a, 0x6a8a5a][i], pants: [0x8a7a5a, 0x3a4a6a, 0x8a7a5a][i], skin: SKIN[[2, 0, 5][i]], hair: i === 1 ? "bun" : "short", hairC: [0x3a2a1a, 0x8a5a2a, 0x1a1a1a][i], hat: i !== 1 ? 0xd8c8a0 : undefined, seed: 50 + i }));
const TROWEL = grp(ARCH[0].arm[0], 0, -.72, .1); bx(.05, .05, .25, 0x6a4a2a, 0, 0, .1, TROWEL); bx(.16, .02, .22, 0x9aa0a8, 0, 0, .32, TROWEL);
const BRUSH = grp(WHITE.arm[0], 0, -.72, .08); rod([0, 0, 0], [0, .05, .42], .02, 0x6a4a2a, BRUSH); BRUSH.visible = false;
const TORCH = grp(WHITE.arm[1], 0, -.7, .1); rod([0, -.2, 0], [0, .7, .2], .05, 0x5a3a22, TORCH); { const f = new THREE.Mesh(new THREE.ConeGeometry(.16, .55, 6), flameM); f.position.set(0, .9, .26); TORCH.add(f); } TORCH.visible = false;
const LANTH = grp(SAIL[0].arm[1], 0, -.72, .12); rod([0, 0, 0], [0, -.3, 0], .02, 0x2a2018, LANTH); { const l = rb(.26, .34, .26, .07, 0, 0, -.45, 0, LANTH, false); l.material = em(0xffc070, 3); } LANTH.visible = false;
const BABY = grp(WORLD);
{ rb(.62, .34, .36, .15, 0xf4f0e6, 0, 0, 0, BABY); const hd = rb(.3, .28, .28, .1, 0xf6d2b4, .34, .04, 0, BABY); rb(.34, .14, .32, .06, 0xfaf6ee, .36, .17, -.01, BABY);
  const fm2 = new THREE.MeshStandardMaterial({ map: faceTex("closed|n|smile|0"), transparent: true, depthWrite: false, roughness: .55, polygonOffset: true, polygonOffsetFactor: -2 });
  const fc = new THREE.Mesh(new THREE.PlaneGeometry(.26, .26), fm2); fc.position.set(.34, .04, .145); BABY.add(fc); BABY.userData.face = fm2; }
BABY.visible = false;
function holdBaby(F, o = {}) { BABY.visible = true; F.base.updateMatrixWorld(true); F.torso.localToWorld(PV.set(o.x ?? .02, o.y ?? .42, o.z ?? .5)); BABY.position.copy(PV); BABY.rotation.set(o.rx ?? -.35, F.base.rotation.y + (o.ry ?? 0), o.rz ?? 0, "YXZ"); }

// ---------------------------------------------------------------- the painting beach (x 900, 1585): sand, dunes, an easel and a turtle
const PB = grp(WORLD, 900, 0, 0);
{ const sg = new THREE.CylinderGeometry(70, 75, 1.2, 60); const s = new THREE.Mesh(sg, pm(0xe2cfa2, { roughness: .95 })); s.position.set(0, 0, -62); s.receiveShadow = true; PB.add(s);
  for (let i = 0; i < 14; i++) { const d = rb(10 + hash(i) * 8, 3 + hash(i * 3) * 2, 6, 1.4, 0xd8c494, -60 + i * 9, .8, -26 - hash(i * 5) * 10, PB); d.receiveShadow = true; }
  const tf = new THREE.InstancedMesh(new THREE.ConeGeometry(.14, .9, 4), pm(0x8aa050, { roughness: .9 }), 300); for (let i = 0; i < 300; i++) { M4.compose(PP.set((hash(i * 2.1) - .5) * 120, 2.4 + hash(i) * 1.4, -24 - hash(i * 3.3) * 16), Q.identity(), SC.set(1, .6 + hash(i * 7) * .8, 1)); tf.setMatrixAt(i, M4); } tf.frustumCulled = false; PB.add(tf); }
const EASEL = grp(PB, 0, .6, -.6);
{ rod([-.45, 0, .1], [-.2, 2.3, 0], .04, 0x6a4a2a, EASEL); rod([.45, 0, .1], [.2, 2.3, 0], .04, 0x6a4a2a, EASEL); rod([0, 0, -.5], [0, 2.1, 0], .04, 0x6a4a2a, EASEL); bx(1.1, .06, .14, 0x6a4a2a, 0, 1.2, .04, EASEL);
  const p = plane(1.0, .78, lateM("turtle"), 0, 1.62, .06, -.12, Math.PI, EASEL); p.castShadow = true; bx(1.04, .82, .03, 0x8a6a48, 0, 1.62, .08, EASEL).rotation.x = .12; }
const STOOL = grp(PB, 0, .6, -2.05); rb(.7, .1, .6, .03, 0x6a4a2a, 0, .55, 0, STOOL); for (const [x, z] of [[-.25, -.2], [.25, -.2], [-.25, .2], [.25, .2]]) bx(.06, .55, .06, 0x4a3020, x, .27, z, STOOL);
const TURTLE = grp(PB); rb(1.1, .36, 1.3, .18, 0x6a5a34, 0, .3, 0, TURTLE); rb(.36, .26, .4, .1, 0x8a8a5a, 0, .3, .8, TURTLE); for (const [x, z] of [[-.6, .4], [.6, .4], [-.5, -.45], [.5, -.45]]) rb(.5, .1, .26, .05, 0x7a7a4a, x, .16, z, TURTLE).rotation.y = x * z * 1.5;
const TURTLEF = TURTLE.children[1]; { const e = new THREE.MeshStandardMaterial({ map: faceTex("happy|n|smile|0"), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }); const f = new THREE.Mesh(new THREE.PlaneGeometry(.3, .3), e); f.position.set(0, .32, 1.005); TURTLE.add(f); }
const PAINTS = []; for (const [k, x, ry] of [["fish", -1.6, .5], ["plant", -2.5, .2]]) { const g = grp(PB, x, .6, -1.6, ry); bx(.9, .7, .04, 0x8a6a48, 0, .35, 0, g); plane(.82, .62, lateM(k), 0, .35, .025, 0, 0, g); g.rotation.x = -.2; PAINTS.push(g); }

// ---------------------------------------------------------------- the cottage interior (x 400, z -3000): a bed, a hearth, a window
const IX = 400, IZ = -3000, INT = grp(WORLD, IX, 0, IZ);
{ const fl = pix(256, 256, (g, w, h) => { g.fillStyle = "#6a4c32"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(30,18,8,.4)"; for (let y = 0; y < h; y += 32) g.fillRect(0, y, w, 3); for (let k = 0; k < 300; k++) { g.fillStyle = `rgba(30,18,8,${hash(k) * .15})`; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 20, 2); } });
  const wl = pix(256, 256, (g, w, h) => { g.fillStyle = "#dccba4"; g.fillRect(0, 0, w, h); for (let k = 0; k < 400; k++) { g.fillStyle = `rgba(120,95,60,${hash(k) * .08})`; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 10, 6); } });
  roomB(INT, 11, 9, 3.6, { floor: new THREE.MeshStandardMaterial({ map: rep(fl, 3, 3), roughness: .7 }), wall: new THREE.MeshStandardMaterial({ map: rep(wl, 3, 1), roughness: .9 }), ceil: pm(0x5a4030) });
  for (let i = -2; i <= 2; i++) bx(11, .3, .3, 0x3a2618, 0, 3.45, i * 1.9, INT); for (const x of [-5.4, 5.4]) for (const z of [-2.2, 2.2]) bx(.3, 3.6, .3, 0x3a2618, x, 1.8, z, INT);
  bx(2.8, 2.0, .9, 0x8a8278, 1.6, 1.0, -4.05, INT); bx(1.6, 1.0, .5, 0x1a1210, 1.6, .55, -3.6, INT, false); bx(1.4, 1.6, .8, 0x8a8278, 1.6, 2.8, -4.1, INT);
  bx(3.4, .55, 1.9, 0x5a3a22, -3.7, .28, -2.8, INT); bx(3.3, .25, 1.8, 0xf2ece0, -3.7, .67, -2.8, INT); bx(.3, 1.4, 1.9, 0x5a3a22, -5.35, .7, -2.8, INT); rb(.5, .3, 1.2, .12, 0xf8f4ec, -4.95, .95, -2.8, INT);
  bx(2.3, .5, 1.85, 0x8a3a3a, -2.95, 1.05, -2.8, INT); bx(1.2, .8, .9, 0x6a4a2a, 2.8, .4, -1.6, INT); bx(.9, .8, 1.6, 0x5a3a22, -4.8, .4, 1.6, INT);
  plane(1.6, 1.3, em(0xfff4dc, 1.4), -5.48, 2.1, .2, 0, Math.PI / 2, INT); bx(.12, 1.4, .12, 0x3a2618, -5.44, 2.1, .2, INT, false); }
const HEARTH = grp(INT, 1.6, .1, -3.55); for (let i = 0; i < 6; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.22 + hash(i) * .12, .6 + hash(i * 3) * .4, 6), i % 2 ? flameM : flameM2); c.position.set((i - 2.5) * .18, .35, 0); HEARTH.add(c); }
const CANDLE = grp(INT, 2.8, .8, -1.6); cyl(.05, .05, .3, 0xf4ecd8, 0, .15, 0, 8, CANDLE); { const f = new THREE.Mesh(new THREE.ConeGeometry(.05, .14, 6), flameM); f.position.y = .38; CANDLE.add(f); }

// ---------------------------------------------------------------- the England quay (x -1500, 1588): stone, townhouses, moored ships
const EX = -1500, ENG = grp(WORLD, EX, 0, 0);
{ const st = pix(256, 256, (g, w, h) => { g.fillStyle = "#8a8478"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(40,36,30,.35)"; g.lineWidth = 3; for (let y = 0; y < h; y += 32) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); for (let x = (y / 32) % 2 * 32; x < w; x += 64) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 32); g.stroke(); } } });
  const q = new THREE.Mesh(new THREE.BoxGeometry(240, 1.4, 44), [pm(0x7a746a), pm(0x7a746a), new THREE.MeshStandardMaterial({ map: rep(st, 30, 6), roughness: .9 }), pm(0x6a645a), pm(0x6a645a), pm(0x6a645a)]);
  q.position.set(0, .7, -12); q.receiveShadow = q.castShadow = true; ENG.add(q); bx(240, .3, 1.2, 0x5a564e, 0, 1.5, 9.5, ENG);
  for (let i = -10; i <= 10; i++) cyl(.3, .36, .9, 0x2a2a2e, i * 9, 1.85, 8.8, 10, ENG); }
function townhouse(parent, x, z, c, h2 = 1) {
  const g = grp(parent, x, 1.4, z), w = 6, d = 6, B = 0x3a2a1e; bx(w, 3.2, d, c, 0, 1.6, 0, g); bx(w + .4, 3.2 * h2, d + .7, c, 0, 3.2 + 1.6 * h2, .35, g);
  for (const y of [3.2, 3.2 + 3.2 * h2]) bx(w + .5, .24, .3, B, 0, y, d / 2 + .72, g, false); for (const xx of [-w / 2, -1, 1, w / 2]) bx(.22, 3.2 * h2, .2, B, xx, 3.2 + 1.6 * h2, d / 2 + .72, g, false);
  for (const xx of [-1.9, 1.9]) bx(1.1, .9, .1, 0x2a2420, xx, 4.8, d / 2 + .74, g, false); bx(1.3, 2.2, .1, 0x4a3020, 0, 1.1, d / 2 + .02, g, false);
  const r = new THREE.Mesh(GEO.roofT ??= prismG(d + 1.6, 3.2, w + 1.0), pm(0x5a4a42, { roughness: .9, flatShading: true })); r.rotation.y = Math.PI / 2; r.position.set(0, 3.2 + 3.2 * h2, .35); r.castShadow = r.receiveShadow = true; g.add(r); return g;
}
[0xe6dcc6, 0xd8c8a0, 0xeee6d6, 0xd4c09a, 0xe2d4b8, 0xdcd0ba, 0xe6dcc6, 0xd8c8a0].forEach((c, i) => townhouse(ENG, -38 + i * 7.6, -18, c, i % 3 === 1 ? 1.25 : 1));
for (let i = 0; i < 9; i++) { const b = cyl(.5, .5, 1.1, 0x7a5232, -20 + hash(i) * 34, 1.95, -6 - hash(i * 3) * 5, 10, ENG); if (i % 3 === 0) bx(1.2, 1.0, 1.2, 0x8a6a42, -18 + hash(i * 5) * 30, 1.9, -3 - hash(i * 7) * 4, ENG); }
const GANG = bx(1.4, .12, 8.4, 0x7a5a3c, -2, 2.25, 12.6, ENG); GANG.rotation.x = -.22;

// ---------------------------------------------------------------- the paper sets: the desk (z -3000), White's map (x 40), the map table (z -3040), the Armada table
const DESK = deskB(WORLD, 0, -3000, 18, 11);
const YEARS = [["y88", -4.4, -.5, .06], ["y89", 0, .35, -.04], ["y90", 4.4, -.4, .05]].map(([k, x, z, rz]) => sheet(DESK, 3.4, 4.4, k, x, .012 + x * .0002 + .003, z, rz));
const LAMPD = lampB(DESK, 7.6, 0, -3.8); LAMPD.scale.setScalar(2.2);
const DESK2 = deskB(WORLD, 40, -3000, 15, 11);
const WMAP = sheet(DESK2, 11, 7.6, "whitemap", 0, .012, 0, 0);
const WMW = 1600, WMH = 1100, wxz = (px, py) => [(px / WMW - .5) * 11, (py / WMH - .5) * 7.6];
const PATCHC = [400, 330], PATCHS = [150, 120];
const PATCHP = grp(DESK2, wxz(PATCHC[0] - PATCHS[0] / 2, 0)[0], .03, wxz(0, PATCHC[1])[1]);
const PATCH = plane(PATCHS[0] / WMW * 11, PATCHS[1] / WMH * 7.6, lateM("patch", { side: DS }), PATCHS[0] / WMW * 11 / 2, 0, 0, -Math.PI / 2, 0, PATCHP); PATCH.castShadow = true;
const RING = (parent, c) => { const m = new THREE.Mesh(new THREE.RingGeometry(.62, .78, 44), new THREE.MeshBasicMaterial({ color: c, transparent: true })); m.rotation.x = -Math.PI / 2; parent.add(m); m.visible = false; return m; };
const RING_FORT = RING(DESK2, 0xffc23a); { const [x, z] = wxz(...PATCHC); RING_FORT.position.set(x, .05, z); RING_FORT.scale.setScalar(.9); }
const MAPT = grp(WORLD, 0, 0, -3040);
bx(14, .5, 9.6, 0x3a2414, 0, -.26, 0, MAPT);
sheet(MAPT, 13, 9, "obmap", 0, .01, 0, 0);
const MW = 1820, MH = 1260, mxz = (px, py) => [(px / MW - .5) * 13, (py / MH - .5) * 9];
const R_IN = routeB(MAPT, [[1820, 600], [1600, 560], [1380, 500], [1225, 466], [1040, 430]].map((p) => mxz(...p)), { c: 0x2a4a8a, w: .08 });
const R_CHES = routeB(MAPT, [[1040, 410], [1090, 330], [1130, 200], [1150, 60]].map((p) => mxz(...p)), { c: 0x6a6a6a, w: .06, dash: .3 });
const R_CRO = routeB(MAPT, [[1030, 505], [1080, 600], [1180, 720], [1290, 840], [1350, 900]].map((p) => mxz(...p)), { c: 0xd8382e, w: .09 });
const R_INL = routeB(MAPT, [[995, 400], [950, 300], [700, 288], [470, 284], [330, 280]].map((p) => mxz(...p)), { c: 0xe8a020, w: .09 });
const RING_RO = RING(MAPT, 0xffc23a), RING_CRO = RING(MAPT, 0xe8463c), RING_X = RING(MAPT, 0xe8a020);
{ const a = mxz(1015, 430), b = mxz(1355, 905), c = mxz(310, 278); RING_RO.position.set(a[0], .03, a[1]); RING_RO.scale.set(.8, 1.3, 1); RING_CRO.position.set(b[0], .03, b[1]); RING_X.position.set(c[0], .03, c[1]); }
const SITEX = plane(2.2, .55, lateM("sitex", { transparent: true, depthWrite: false }), mxz(310, 200)[0], .04, mxz(310, 200)[1], -Math.PI / 2, 0, MAPT); SITEX.visible = false;
const TOYS = toyShip(MAPT, false); TOYS.scale.setScalar(.9); TOYS.visible = false;
const ARM = grp(WORLD, 60, 0, -3040);
bx(14, .5, 9.6, 0x3a2414, 0, -.26, 0, ARM); sheet(ARM, 13, 9, "channel", 0, .01, 0, 0);
const CRES = [], ENGF = [];
for (let i = 0; i < 26; i++) { const ph = -1.15 + i / 25 * 2.3, s = toyShip(ARM, true); s.userData.p = [mxz(520 + 190 * Math.cos(ph), 790 + 190 * Math.sin(ph)), ph]; s.scale.setScalar(.85); CRES.push(s); }
for (let i = 0; i < 8; i++) { const s = toyShip(ARM, false); s.userData.p = [mxz(240 + (i % 4) * 40, 700 + Math.floor(i / 4) * 160 + (i % 2) * 30), 0]; s.scale.setScalar(.8); ENGF.push(s); }

// ---------------------------------------------------------------- the dig (x 1600, 2012): a trench, strings, a sieve, a shade canopy, a woodland
const DX = 1600, DIG = grp(WORLD, DX, 0, 0);
{ const soil = 0x6a4a2e, grassM = pm(0x6a9448, { roughness: .95 });
  for (const [w, d, x, z] of [[80, 38.5, 0, -21.75], [80, 38.5, 0, 21.75], [37, 3, -21.5, 0], [37, 3, 21.5, 0]]) { bx(w, .8, d, soil, x, -.4, z, DIG); const gp = plane(w, d, grassM, x, .005, z, -Math.PI / 2, 0, DIG); gp.receiveShadow = true; }
  bx(6, .1, 3, 0x5a3c24, 0, -.85, 0, DIG);
  for (const [x, z] of [[-3, -1.5], [3, -1.5], [-3, 1.5], [3, 1.5]]) bx(.06, .5, .06, 0xd8c8a0, x, .25, z, DIG);
  rod([-3, .42, -1.5], [3, .42, -1.5], .012, 0xf0e040, DIG); rod([-3, .42, 1.5], [3, .42, 1.5], .012, 0xf0e040, DIG); rod([-3, .42, -1.5], [-3, .42, 1.5], .012, 0xf0e040, DIG); rod([3, .42, -1.5], [3, .42, 1.5], .012, 0xf0e040, DIG);
  const m = ico(2.2, 1, soil, -6, .1, -3.2, DIG); m.scale.y = .45;
  const sv = grp(DIG, 5.2, 0, 2.4); for (const [x, z] of [[-.7, -.5], [.7, -.5], [-.7, .5], [.7, .5]]) bx(.08, 1.0, .08, 0x8a6a48, x, .5, z, sv); bx(1.6, .2, 1.2, 0x8a6a48, 0, 1.05, 0, sv); plane(1.5, 1.1, pm(0x3a3a3a, { side: DS }), 0, 1.06, 0, -Math.PI / 2, 0, sv); DIG.userData.sieve = sv;
  for (const [x, z] of [[-4, -4], [4, -4], [-4, 4], [4, 4]]) rod([x, 0, z], [x, 3.2, z], .05, 0x9aa0a8, DIG); plane(8.4, 8.4, pm(0xf2f0ea, { side: DS }), 0, 3.2, 0, -Math.PI / 2, 0, DIG);
  bx(1.0, .1, .7, 0x2a3a5a, -4.4, .05, 2.6, DIG); for (let i = 0; i < 5; i++) ico(.07, 0, [0xc87a3a, 0x8a6a4a, 0x3a5a4a][i % 3], -4.7 + i * .15, .14, 2.6 + (hash(i) - .5) * .3, DIG);
  cyl(.3, .25, .45, 0x2a6ab8, 4.0, .22, -2.6, 10, DIG); cyl(.3, .25, .45, 0xd83a2a, 4.7, .22, -2.9, 10, DIG);
  const sp = []; for (let i = 0; i < 160; i++) { const a = hash(i * 1.3) * 6.28, r = 16 + hash(i * 2.7) * 22; sp.push([Math.cos(a) * r, Math.sin(a) * r, 2.2 + hash(i * 4.1) * 1.6]); } forest(DIG, sp, { seed: 9, leaf: 0x3a6a3a }); }
const GYd = (x, z) => (Math.abs(x - DX) < 3 && Math.abs(z) < 1.5 ? -.8 : 0);

const SETS = [ISLAND, SKYG, PB, INT, ENG, DESK, DESK2, MAPT, ARM, DIG];
const use = (...g) => g.forEach((s) => (s.visible = true));

// ---------------------------------------------------------------- the canvas textures (made after the fonts load)
function TEXTURES(T) {
  const SERIF = (s) => `${s}px ISerif, serif`, TYPE = (s) => `700 ${s}px JBMono, monospace`;
  const carve = (g, text, w, h, size, dark = "#3a2614", lite = "rgba(255,240,210,.55)") => {      // letters cut into wood: a dark groove with a pale edge
    g.textBaseline = "middle"; let s = size; g.font = FONT(800, s); const tw = () => [...text].reduce((a, c) => a + g.measureText(c).width + s * .06, 0);
    while (tw() > w * .9 && s > 20) { s -= 4; g.font = FONT(800, s); }
    let x = (w - tw()) / 2;
    for (let i = 0; i < text.length; i++) { const c = text[i], cw = g.measureText(c).width; g.save(); g.translate(x + cw / 2, h / 2 + 6 + (hash(i * 3) - .5) * s * .06); g.rotate((hash(i * 7) - .5) * .09);
      g.fillStyle = lite; g.fillText(c, -cw / 2 + s * .025, s * .03); g.fillStyle = dark; g.fillText(c, -cw / 2, 0); g.restore(); x += cw + s * .06; }
  };
  T.croatoan = txt("croatoan", 1024, 320, (g, w, h) => { g.fillStyle = "#cdb48c"; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 3) { g.fillStyle = `rgba(120,90,50,${.06 + .1 * Math.sin(y * .21 + hash(y) * 2) ** 2})`; g.fillRect(0, y, w, 2); } carve(g, "CROATOAN", w, h, 190); });
  T.cro = txt("cro", 512, 256, (g, w, h) => { g.fillStyle = "#4a3424"; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 6) { g.fillStyle = `rgba(20,12,6,${.2 + hash(x) * .3})`; g.fillRect(x, 0, 3, h); }
    g.fillStyle = "#c8ae86"; g.beginPath(); g.ellipse(w / 2, h / 2, 190, 100, 0, 0, 7); g.fill(); g.fillStyle = "rgba(120,90,50,.25)"; for (let y = 30; y < h - 30; y += 4) g.fillRect(90, y, w - 180, 1); g.save(); g.translate((w - 300) / 2, 0); carve(g, "CRO", 300, h, 150); g.restore(); });
  T.crossmark = txt("crossmark", 256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.lineCap = "round"; g.strokeStyle = "rgba(255,236,190,.95)"; g.lineWidth = 26; g.beginPath(); g.moveTo(128, 34); g.lineTo(128, 222); g.moveTo(58, 96); g.lineTo(198, 96); g.stroke(); });
  T.stgeorge = txt("stgeorge", 256, 160, (g, w, h) => { g.fillStyle = "#f4f2ea"; g.fillRect(0, 0, w, h); g.fillStyle = "#c8282a"; g.fillRect(w / 2 - 18, 0, 36, h); g.fillRect(0, h / 2 - 18, w, 36); });
  T.sailx = txt("sailx", 512, 512, (g, w, h) => { g.drawImage(SAIL_TEX.image, 0, 0, w, h); g.fillStyle = "#b8282a"; g.fillRect(w / 2 - 46, 30, 92, h - 60); g.fillRect(40, h / 2 - 70, w - 80, 92); });
  T.page = paperTex("page", 240, 320, (g, w, h) => { g.fillStyle = "rgba(40,30,20,.55)"; for (let i = 0; i < 18; i++) g.fillRect(24, 30 + i * 15, 190 - hash(i) * 60, 5); g.fillStyle = "rgba(110,80,40,.3)"; g.beginPath(); g.arc(160, 230, 60, 0, 7); g.fill(); }, { bg: "#e2d6b8" });
  const turtle = (g, w, h) => { g.save(); g.translate(w / 2, h / 2 + 10); g.fillStyle = "#7a8a5a"; for (const [x, y, r] of [[-120, -70, .6], [120, -70, -.6], [-100, 90, -.4], [100, 90, .4]]) { g.save(); g.translate(x, y); g.rotate(r); g.beginPath(); g.ellipse(0, 0, 60, 22, 0, 0, 7); g.fill(); g.restore(); }
    g.beginPath(); g.ellipse(0, -150, 34, 40, 0, 0, 7); g.fill(); g.fillStyle = "#2a2a1a"; g.beginPath(); g.arc(-14, -160, 5, 0, 7); g.arc(14, -160, 5, 0, 7); g.fill();
    g.fillStyle = "#8a6a3a"; g.beginPath(); g.ellipse(0, 0, 120, 150, 0, 0, 7); g.fill(); g.strokeStyle = "#4a3418"; g.lineWidth = 5; for (const [x, y] of [[0, -70], [0, 10], [0, 90], [-62, -30], [62, -30], [-62, 50], [62, 50]]) { g.beginPath(); for (let k = 0; k < 6; k++) { const a = k / 6 * 6.28; g.lineTo(x + Math.cos(a) * 36, y + Math.sin(a) * 36); } g.closePath(); g.stroke(); } g.restore(); };
  T.turtle = paperTex("turtle", 600, 460, (g, w, h) => { g.save(); g.scale(.9, .9); g.translate(30, 20); turtle(g, w, h); g.restore(); });
  T.ruined = paperTex("ruined", 600, 460, (g, w, h) => { g.save(); g.scale(.9, .9); g.translate(30, 20); turtle(g, w, h); g.restore();
    for (let k = 0; k < 26; k++) { g.fillStyle = `rgba(${70 + hash(k) * 40},${50 + hash(k * 3) * 20},20,${.25 + hash(k * 5) * .35})`; g.beginPath(); g.ellipse(hash(k * 7) * w, hash(k * 9) * h, 20 + hash(k * 11) * 70, 14 + hash(k * 13) * 50, hash(k) * 3, 0, 7); g.fill(); }
    g.fillStyle = "rgba(20,30,20,.5)"; for (let k = 0; k < 300; k++) g.fillRect(hash(k * 17) * w, hash(k * 19) * h, 3, 3); g.fillStyle = "#3a2a1a"; g.beginPath(); g.moveTo(w, 0); g.lineTo(w - 150, 0); g.lineTo(w - 60, 90); g.lineTo(w, 170); g.fill(); });
  T.fish = paperTex("fish", 600, 460, (g, w, h) => { g.fillStyle = "#5a8aa8"; g.beginPath(); g.ellipse(w / 2, h / 2, 210, 80, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(w / 2 + 190, h / 2); g.lineTo(w / 2 + 270, h / 2 - 70); g.lineTo(w / 2 + 270, h / 2 + 70); g.fill();
    g.fillStyle = "#c8d8e0"; g.beginPath(); g.ellipse(w / 2 - 10, h / 2 + 30, 170, 36, 0, 0, 7); g.fill(); g.fillStyle = "#1a1a1a"; g.beginPath(); g.arc(w / 2 - 150, h / 2 - 16, 10, 0, 7); g.fill(); });
  T.plant = paperTex("plant", 600, 460, (g, w, h) => { g.strokeStyle = "#4a7a3a"; g.lineWidth = 10; g.beginPath(); g.moveTo(w / 2, h - 40); g.quadraticCurveTo(w / 2 - 30, h / 2, w / 2, 90); g.stroke(); g.fillStyle = "#5a8a4a";
    for (let i = 0; i < 6; i++) { g.save(); g.translate(w / 2 - 10, h - 90 - i * 50); g.rotate(i % 2 ? .9 : -.9); g.beginPath(); g.ellipse(50, 0, 60, 18, 0, 0, 7); g.fill(); g.restore(); } g.fillStyle = "#d86a8a"; for (let k = 0; k < 6; k++) { g.beginPath(); g.ellipse(w / 2 + Math.cos(k) * 26, 80 + Math.sin(k) * 26, 22, 14, k, 0, 7); g.fill(); } });
  for (const [k, yr, l1, l2] of [["y88", "1588", "THE ARMADA", "NO SHIP MAY LEAVE"], ["y89", "1589", "NO RELIEF", "THE COLONY WAITS"], ["y90", "1590", "THREE YEARS", "WHITE SAILS AT LAST"]])
    T[k] = paperTex(k, 680, 880, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(230); g.fillText(yr, w / 2, 330); g.fillRect(80, 380, w - 160, 4); g.font = FONT(800, 52); g.fillText(l1, w / 2, 480); g.font = TYPE(30); g.fillText(l2, w / 2, 540);
      g.strokeStyle = "rgba(160,40,30,.85)"; g.lineWidth = 9; for (let i = 0; i < 12; i++) { const x = 110 + (i % 6) * 84, y = 640 + Math.floor(i / 6) * 100; g.beginPath(); g.moveTo(x - 20, y - 20); g.lineTo(x + 20, y + 20); g.moveTo(x + 20, y - 20); g.lineTo(x - 20, y + 20); g.stroke(); } });
  // ---- the Outer Banks, 1587 (north up): the mainland, the sounds, the banks, Roanoke Island, Croatoan
  const drawOB = (g, w, h) => {
    g.fillStyle = "#9cc8d6"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#b6dce2"; g.beginPath(); [[200, 0], [1080, 0], [1180, 300], [1250, 560], [1330, 760], [1420, 880], [1300, 950], [1150, 1050], [980, 1160], [860, 1260], [200, 1260]].forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.fill();
    g.fillStyle = "#e3d8b6"; g.beginPath(); [[0, 0], [1000, 0], [1040, 120], [1000, 230], [700, 250], [450, 236], [250, 262], [240, 312], [500, 330], [760, 345], [930, 362], [952, 480], [900, 560], [800, 640], [720, 760], [760, 880], [700, 980], [640, 1100], [560, 1260], [0, 1260]].forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.fill();
    g.fillStyle = "rgba(90,120,60,.22)"; for (let k = 0; k < 160; k++) { const x = hash(k * 3) * 880, y = hash(k * 5) * h; if (y > 230 && y < 340) continue; g.beginPath(); g.arc(x, y, 6 + hash(k) * 8, 0, 7); g.fill(); }
    g.strokeStyle = "#e7dcbc"; g.lineWidth = 20; g.lineCap = "round"; g.lineJoin = "round";
    for (const seg of [[[1080, 0], [1180, 300], [1215, 440]], [[1235, 492], [1250, 560], [1330, 760], [1420, 880], [1300, 950], [1240, 990]], [[1205, 1012], [1150, 1050], [980, 1160], [860, 1260]]]) { g.beginPath(); seg.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); }
    g.fillStyle = "#e7dcbc"; g.beginPath(); g.ellipse(1015, 430, 30, 84, .1, 0, 7); g.fill(); g.fillStyle = "#9ab878"; g.beginPath(); g.ellipse(1015, 430, 18, 66, .1, 0, 7); g.fill();
    g.fillStyle = "#1c1a18"; g.textAlign = "right"; g.font = FONT(800, 36); g.fillText("ROANOKE ISLAND", 970, 444); g.textAlign = "left";
    g.beginPath(); g.arc(1355, 905, 11, 0, 7); g.fill(); g.font = FONT(800, 38); g.fillText("CROATOAN", 1390, 990);
    g.font = FONT(800, 72); g.fillStyle = "rgba(28,26,24,.75)"; g.fillText("VIRGINIA", 180, 720); g.font = FONT(700, 26); g.fillStyle = "#3a5a6a"; g.fillText("ALBEMARLE SOUND", 470, 298);
    g.font = FONT(700, 44); g.fillStyle = "#3a6a7a"; g.fillText("ATLANTIC OCEAN", 1440, 420); g.font = FONT(700, 28); g.fillText("PAMLICO SOUND", 920, 840);
    g.fillStyle = "#1c1a18"; g.font = FONT(700, 28); g.fillText("TO CHESAPEAKE BAY", 1190, 62); g.beginPath(); g.moveTo(1160, 20); g.lineTo(1146, 52); g.lineTo(1174, 52); g.fill();
    g.strokeStyle = "rgba(40,60,70,.16)"; g.lineWidth = 2; for (let x = 0; x < w; x += 182) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y < h; y += 180) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    g.save(); g.translate(w - 130, h - 150); g.strokeStyle = "#1c1a18"; g.lineWidth = 3; g.beginPath(); g.arc(0, 0, 70, 0, 7); g.stroke(); g.fillStyle = "#1c1a18"; g.beginPath(); g.moveTo(0, -84); g.lineTo(14, 0); g.lineTo(-14, 0); g.fill(); g.font = FONT(800, 34); g.textAlign = "center"; g.fillText("N", 0, -96); g.restore();
    g.fillStyle = "rgba(239,231,212,.9)"; g.fillRect(40, 40, 420, 120); g.strokeStyle = "#1c1a18"; g.lineWidth = 4; g.strokeRect(40, 40, 420, 120); g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(54); g.fillText("Virginia, 1587", 250, 118);
  };
  T.obmap = paperTex("obmap", MW, MH, drawOB);
  T.sitex = txt("sitex", 512, 128, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = "#c87a10"; g.font = FONT(800, 78); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("SITE X ?", w / 2, h / 2); });
  // ---- John White's own map, in his style: ink coasts, washed sea, little ships; the fort symbol that the patch hides
  const drawWM = (g, w, h, patch) => {
    g.fillStyle = patch ? "#e8dcbc" : "#eadfc2"; g.fillRect(0, 0, w, h);
    if (!patch) { g.fillStyle = "rgba(110,160,160,.35)"; g.fillRect(860, 0, w - 860, h); for (let k = 0; k < 260; k++) { g.strokeStyle = "rgba(60,90,100,.35)"; g.lineWidth = 2; const x = 900 + hash(k) * 680, y = hash(k * 3) * h; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 10, y - 6, x + 20, y); g.stroke(); }
      g.strokeStyle = "#4a3018"; g.lineWidth = 6; g.beginPath(); [[700, 0], [760, 140], [720, 260], [800, 380], [760, 520], [860, 640], [820, 820], [900, 1000], [880, h]].forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke();
      g.lineWidth = 12; g.strokeStyle = "#c8b080"; g.beginPath(); g.moveTo(980, 0); g.lineTo(1060, 420); g.lineTo(1180, 760); g.lineTo(1100, 900); g.lineTo(980, h); g.stroke();
      g.fillStyle = "#c8b080"; g.beginPath(); g.ellipse(930, 400, 22, 60, .1, 0, 7); g.fill();
      for (let k = 0; k < 40; k++) { const x = 80 + hash(k * 7) * 560, y = 80 + hash(k * 9) * (h - 160); if (Math.hypot(x - PATCHC[0], y - PATCHC[1]) < 110) continue; g.fillStyle = "rgba(70,100,50,.6)"; g.beginPath(); g.moveTo(x, y - 18); g.lineTo(x + 12, y + 8); g.lineTo(x - 12, y + 8); g.fill(); }
      g.strokeStyle = "rgba(60,90,120,.6)"; g.lineWidth = 4; g.beginPath(); g.moveTo(720, 260); g.bezierCurveTo(600, 300, 500, 250, 330, 300); g.stroke();
      for (const [x, y] of [[1300, 300], [1420, 700]]) { g.fillStyle = "#5a3a22"; g.fillRect(x - 40, y, 80, 18); g.fillStyle = "#f4ecd8"; g.fillRect(x - 26, y - 52, 22, 46); g.fillRect(x + 4, y - 44, 18, 38); }
      g.save(); g.translate(1420, 960); g.strokeStyle = "#4a3018"; g.lineWidth = 3; for (let k = 0; k < 16; k++) { const a = k / 16 * 6.28, r = k % 2 ? 40 : 90; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * r, Math.sin(a) * r); g.stroke(); } g.restore();
      g.fillStyle = "rgba(239,231,212,.9)"; g.fillRect(60, 40, 520, 110); g.strokeStyle = "#4a3018"; g.lineWidth = 4; g.strokeRect(60, 40, 520, 110); g.fillStyle = "#3a2410"; g.font = SERIF(60); g.textAlign = "center"; g.fillText("La Virginea Pars", 320, 112);
      g.save(); g.translate(...PATCHC); g.fillStyle = "#c8282a"; g.beginPath(); for (let k = 0; k < 8; k++) { const a = k / 8 * 6.28 - Math.PI / 2, r = k % 2 ? 22 : 46; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fill(); g.fillStyle = "#2a4a9a"; g.beginPath(); g.arc(0, 0, 16, 0, 7); g.fill(); g.restore(); }
    else { for (let k = 0; k < 6; k++) { g.fillStyle = "rgba(70,100,50,.5)"; const x = 20 + hash(k * 3) * (w - 40), y = 30 + hash(k * 5) * (h - 50); g.beginPath(); g.moveTo(x, y - 14); g.lineTo(x + 9, y + 6); g.lineTo(x - 9, y + 6); g.fill(); } }
  };
  T.whitemap = paperTex("whitemap", WMW, WMH, (g, w, h) => drawWM(g, w, h, false), { bg: "#eadfc2" });
  T.patch = paperTex("patch", 300, 240, (g, w, h) => { g.save(); g.scale(2, 2); drawWM(g, w / 2, h / 2, true); g.restore(); }, { bg: "#e6d8b6" });
  // ---- the Channel, 1588: England above, France below, west on the left
  T.channel = paperTex("channel", MW, MH, (g, w, h) => { g.fillStyle = "#9cc8d6"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#e3d8b6"; g.beginPath(); [[0, 0], [w, 0], [w, 360], [1600, 420], [1400, 430], [1200, 470], [1000, 500], [800, 520], [600, 560], [400, 600], [250, 640], [100, 700], [0, 720]].forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.fill();
    g.beginPath(); [[0, h], [w, h], [w, 700], [1700, 760], [1500, 840], [1300, 900], [1100, 880], [950, 920], [800, 960], [700, 1000], [500, 980], [300, 1040], [150, 1000], [0, 1060]].forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.fill();
    g.fillStyle = "#1c1a18"; g.font = FONT(800, 80); g.fillText("ENGLAND", 760, 260); g.fillText("FRANCE", 820, 1180); g.font = FONT(700, 30); g.beginPath(); g.arc(420, 596, 10, 0, 7); g.fill(); g.fillText("PLYMOUTH", 380, 560); g.beginPath(); g.arc(1700, 766, 10, 0, 7); g.fill(); g.fillText("CALAIS", 1640, 820);
    g.fillStyle = "#3a6a7a"; g.font = FONT(700, 40); g.fillText("THE CHANNEL", 1000, 700); g.fillStyle = "rgba(239,231,212,.9)"; g.fillRect(40, 40, 380, 110); g.strokeStyle = "#1c1a18"; g.lineWidth = 4; g.strokeRect(40, 40, 380, 110); g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(54); g.fillText("July 1588", 230, 114); });
}

// ---------------------------------------------------------------- looks
Object.assign(LOOKS, {
  isDay: { fog: [0xbfd8e8, 150, 760], sky: [0x3a7ac8, 0xa4cbe6, 0xc8dce8], hemi: [0xe8f0ff, 0x4a6a50, 1.1], sun: [0xfff2dc, 2.4, [-.5, .75, .45]], g: { uSat: 1.02, uVig: .25, uGrain: .025 }, bloom: .3 },
  isAft: { fog: [0xd8d4c8, 130, 700], sky: [0x3f76c0, 0xbcd0e0, 0xe0dcd0], hemi: [0xf4ecdc, 0x4a5a40, 1.05], sun: [0xffdcaa, 2.3, [-.6, .5, .6]], g: { uSat: 1.02, uWarm: .07, uVig: .28, uGrain: .028 }, bloom: .32 },
  isMorn: { fog: [0xc8d0cc, 40, 380], sky: [0x5a86b8, 0xc8d4d8, 0xd8dcd8], hemi: [0xe8ecf0, 0x55604a, 1.15], sun: [0xffe8c8, 1.9, [.5, .5, .6]], g: { uSat: .92, uVig: .32, uGrain: .032 }, bloom: .32 },
  isDusk: { fog: [0xb88a7c, 90, 600], sky: [0x23305c, 0xe8946a, 0xa87a74], hemi: [0xf0c0a8, 0x2a2838, 1.0], sun: [0xff9a5a, 1.7, [-.92, .16, .25]], g: { uSat: 1.0, uWarm: .08, uVig: .38, uGrain: .03 }, bloom: .48, bth: .7 },
  isNight: { fog: [0x0c1220, 40, 320], sky: [0x03050a, 0x0e1626, 0x0a0e16], hemi: [0x7a8ab8, 0x10141e, 1.2], sun: [0xa8b8e8, 1.0, [.3, .8, -.4]], g: { uSat: .88, uCool: .14, uVig: .5, uGrain: .05, uCon: .04 }, bloom: .6, bth: .6 },
  isStorm: { fog: [0x4a4c58, 60, 380], sky: [0x141a2a, 0x5a4c58, 0x34343e], hemi: [0xa8a8c0, 0x1a1a22, 1.0], sun: [0xd8a088, 1.0, [-.9, .2, .3]], g: { uSat: .85, uCool: .1, uVig: .45, uGrain: .045, uCon: .05 }, bloom: .45 },
  cottage: { fog: [0x1a1410, 14, 40], sky: null, hemi: [0xffe8cc, 0x4a3a2a, .85], sun: [0xfff0d8, 1.1, [-.9, .5, .2]], g: { uSat: .96, uWarm: .1, uVig: .4, uGrain: .035 }, bloom: .45, bth: .7 },
  england: { fog: [0xb8bcc0, 60, 420], sky: [0x7a8494, 0xb8bec4, 0xc4c8cc], hemi: [0xe0e4e8, 0x5a5850, 1.3], sun: [0xf0ece4, 1.3, [.6, .7, .3]], g: { uSat: .86, uCool: .06, uVig: .3, uGrain: .035 }, bloom: .3 },
  desk: { fog: [0x0a0806, 14, 60], sky: null, hemi: [0x8a7058, 0x140e0a, .5], sun: [0xffe0b8, .9, [-.3, 1, .4]], g: { uSat: .9, uWarm: .14, uVig: .5, uGrain: .04 }, bloom: .4 },
  dig: { fog: [0xd8e4ec, 80, 500], sky: [0x3a7ac8, 0xa8cce6, 0xd0e0ea], hemi: [0xf0f4ff, 0x6a7050, 1.15], sun: [0xfff4e0, 2.5, [-.4, .8, .45]], g: { uSat: 1.04, uVig: .22, uGrain: .025 }, bloom: .28 },
});
const SEA_C = { isDay: 0x2a6a8c, isAft: 0x2f6688, isMorn: 0x4a7080, isDusk: 0x3a4664, isNight: 0x0e1a2a, isStorm: 0x2a3440, england: 0x4a5a5a, dig: 0x2a6a8c };
const lk = (k, o) => look({ ...LOOKS[k], ...o });

// ---------------------------------------------------------------- per-shot reset and helpers
function RESET() {
  baseReset();
  SETS.forEach((s) => (s.visible = false)); ALLSHIPS.forEach((S) => (S.g.visible = false)); BOAT.g.visible = false;
  SEA_W.visible = false; SEA_ANCHOR = false; CL_SETS.forEach((c) => (c.visible = false)); SET87.visible = false; FORT.visible = false; CRO.visible = false; XMARK.visible = false; XMARK.material.opacity = 0;
  FIRE.visible = false; SMOKEC.forEach((s) => (s.visible = false)); LOGC.visible = false; HAMMER.visible = false; BABY.visible = false; TURTLE.visible = false;
  BRUSH.visible = false; TORCH.visible = false; LANTH.visible = false; TRUMP.trumpet.visible = false; TROWEL.visible = false;
  R_IN.show(0); R_CHES.show(0); R_CRO.show(0); R_INL.show(0); [RING_RO, RING_CRO, RING_X, RING_FORT].forEach((r) => (r.visible = false)); SITEX.visible = false; TOYS.visible = false;
  PATCHP.rotation.set(0, 0, 0); RAIN.visible = false; moonG.visible = false; SHADOW_EXT = 14; grade.uniforms.uFlash.value = 0; skyU.uGlow.value = 0;
}
function clouds(k) { if (k === "isDay" || k === "isAft" || k === "dig" || k === "isMorn") CL_DAY.visible = true; if (k === "isDusk") { CL_DUSK.visible = true; sunGlow([-.92, .1, .25], 0xffa060, 1.2); } if (k === "isStorm") { CL_STORM.visible = true; CL_DUSK.visible = true; } if (k === "isNight") skyU.uStars.value = .45; }
function islandSet(k, o = {}) {                         // Roanoke Island with a look; o.era: 1587 (the cottages) or 1590 (the palisade)
  use(ISLAND, SKYG); o.look ? look(o.look) : look(k); clouds(k); SHADOW_EXT = o.shadow ?? 40; GY = GYi;
  seaOn(o.c ?? SEA_C[k], o.amp ?? .5, o.ax, o.az, { foam: o.foam ?? (k === "isNight" ? .12 : .4) });
  if ((o.era ?? 1590) === 1587) SET87.visible = true; else { FORT.visible = true; CRO.visible = true; }
}
function seaSet(k, o = {}) { use(SKYG); o.look ? look(o.look) : look(k); clouds(k); SHADOW_EXT = o.shadow ?? 60; seaOn(o.c ?? SEA_C[k], o.amp ?? .7, o.ax, o.az, { foam: o.foam ?? (k === "isNight" ? .12 : .45) }); if (o.island) { use(ISLAND); FORT.visible = o.era !== 1587; SET87.visible = o.era === 1587; } }
function moonAt(dir, s = 12) { moonG.visible = true; RV.set(...dir).normalize(); moonG.position.copy(camera.position).addScaledVector(RV, 400); moonG.lookAt(camera.position); moonG.scale.setScalar(s); }
function deskLight(x, z, k = 1) { look("desk"); lamp.position.set(x + 2.5, 9, z + 3); lamp.target.position.set(x, 0, z); lamp.color.set(0xffd8a8); lamp.angle = .55; lamp.penumbra = .7; lamp.distance = 30; lamp.decay = 1; lamp.intensity = 34 * k; }
const at = (F) => { F.base.updateMatrixWorld(true); return F.head.localToWorld(PV.set(0, HH / 2, 0)).toArray(); };   // a figure's face, in the world
function keyOn(F, k, c = 0xfff0dc, d = 1.8, h = .3, side = 0, L = PL[2]) {   // a soft key on a face, from the camera side (and a little to one side)
  const p = at(F); RV.copy(camera.position).sub(PV.set(...p)).setY(0).normalize(); const sx = -RV.z * side, sz = RV.x * side;
  pl(L, p[0] + (RV.x + sx) * d, p[1] + h, p[2] + (RV.z + sz) * d, k, c, 6);
}
const wave = (t, s = 0) => [[2.7 + Math.sin(t * 6 + s) * .25, .35], [.1, .06]];
function carry(F, pts, u, t) { return walkTo(F, pts, u, t, { amp: .4 }); }

// ---------------------------------------------------------------- the shots
const S2 = (k) => SHOTS[k];
const SHOTS = {
  // ---- cold open, 18 August 1590: the boat comes in, the walk up from the beach, the gate post
  o_row(u, d, t) {
    islandSet("isAft", { look: { ...LOOKS.isAft, sun: [...LOOKS.isAft.sun.slice(0, 2), [-.35, .55, -.65]] }, amp: .35 });
    const zB = lerp(158, 137, u / d); const ph = poseBoat(1.5, zB, Math.PI, t);
    showB(WHITE, true); inBoat(WHITE, 0, 2.3, 0, t, { hp: -.05 }); faceB(WHITE, { e: "open", b: "up", m: "smile" });
    [SAIL[0], SAIL[1]].forEach((F, i) => { showB(F, true); inBoat(F, 0, [-.95, .75][i], Math.PI, t, { seat: true, a: [[1.15 + Math.sin(ph) * .35, .25], [1.15 + Math.sin(ph) * .35, .25]], lean: -.1 + Math.cos(ph) * .18 }); });
    poseShip(SHIPS[0], -40, 330, -.4, t, { sail: .2 });
    dolly([[5.2, 2.6, zB - 12.5], [1.2, 2.0, zB + 1.5], 36], [[3.6, 2.4, zB - 8.8], [1.3, 2.3, zB + .8], 34], u, d, t, .01);
    keyOn(WHITE, 2.0, 0xffe8cc, 2.2, .3, -.4);
  },
  o_walk(u, d, t) {
    islandSet("isAft", { look: { ...LOOKS.isAft, sun: [0xffdcaa, 2.1, [-.4, .55, -.7]] } });
    const zW = lerp(98, 76, u / d);
    showB(WHITE, true); walkTo(WHITE, [[.6, zW + .5], [.6, zW]], .5, t, { hy: Math.sin(t * .9) * .25 }); faceB(WHITE, { e: "open", b: "worry", m: "flat" });
    [SAIL[0], SAIL[2]].forEach((F, i) => { showB(F, true); walkTo(F, [[.6 + (i ? 1.6 : -1.4), zW + 4.2 + i * 1.2], [.6 + (i ? 1.6 : -1.4), zW + 3.7 + i * 1.2]], .5, t); faceB(F, { e: "open", m: "flat" }); });
    setCam([2.2, 3.3, zW - 6.4], [.4, 2.5, zW + 1.2], 36, t, .01); keyOn(WHITE, 1.6, 0xffe8cc, 2.0, .4, .3);
  },
  o_post(u, d, t) {
    islandSet("isAft", { look: { ...LOOKS.isAft, sun: [0xffdcaa, 2.3, [-.85, .4, .35]] } });
    showB(WHITE, true); standB(WHITE, -.8, 61.0, face(-.8, 61.0, WORDP[0], WORDP[2]), t, { hy: -.1, hp: -.08 }); faceB(WHITE, { e: "wide", b: "worry", m: "o" });
    const k = sm(clamp(u / d));
    setCam(mix3([5.8, 3.5, 68.5], [WORDP[0] + WORDN[0] * 2.0, 3.05, WORDP[2] + WORDN[2] * 2.0], k), mix3([0, 2.9, 56.5], WORDP, k), lerp(36, 28, k), t, .008);
    keyOn(WHITE, 1.4, 0xffe8cc, 1.8, .3, .2);
  },
  title(u, d, t) {
    islandSet("isDusk", { shadow: 120 }); const a = lerp(-.45, .05, sm(clamp(u / d)));
    setCam([CX + Math.sin(a) * 92, 46 - u * .4, CZ + Math.cos(a) * 92], [CX, 4, CZ], PORT ? 54 : 38, t, .01);
  },
  // ---- 01 the colony
  ships(u, d, t) {
    seaSet("isDay", { ax: 0, az: -400, amp: .65 }); const x = -u * 3.2;
    poseShip(SHIPS[0], -6 + x, -404, -Math.PI / 2, t); poseShip(SHIPS[1], -42 + x, -432, -Math.PI / 2 + .06, t + 1.3); poseShip(SHIPS[2], 22 + x, -446, -Math.PI / 2 - .05, t + 2.1);
    dolly([[30, 7, -350], [-10, 7.5, -415], 40], [[24, 6, -354], [-14, 7.5, -416], 38], u, d, t, .02);
  },
  white(u, d, t) {
    use(PB, SKYG); lk("isAft", { sun: [0xffdcaa, 2.2, [.35, .6, .7]] }); clouds("isAft"); SHADOW_EXT = 14; seaOn(SEA_C.isAft, .35, 900, 60); GY = () => .6;
    showB(WHITE, true); BRUSH.visible = true; sitB(WHITE, 900, -2.05, 0, 1.15, { a: [[1.05 + Math.sin(t * 2.6) * .12, .12 + Math.sin(t * 3.1) * .05], [.5, .08]], hp: .1 });
    WHITE.base.scale.setScalar(1); faceB(WHITE, { e: "open", b: "n", m: "smile" });
    TURTLE.visible = true; TURTLE.position.set(3.4 - u * .12, .6, 1.6 - u * .05); TURTLE.rotation.y = -1.9;
    if (u < d * .5) dolly([[905.2, 3.4, -7.6], [900.4, 1.6, -.6], 38], [[904.4, 3.1, -6.6], [900.4, 1.6, -.6], 36], u, d * .5, t);
    else dolly([[904.6, 2.2, 1.8], [900.3, 1.75, -1.4], 36], [[904.1, 2.15, 1.4], [900.3, 1.75, -1.4], 34], u - d * .5, d * .5, t);
    keyOn(WHITE, 1.4, 0xfff0dc, 1.8, .3, 0);
  },
  map_plan(u, d, t) {
    use(MAPT); deskLight(0, -3040, 1.05); const k1 = ss(u, .3, d * .45), k2 = ss(u, d * .5, d * .8); R_IN.show(k1); R_CHES.show(k2 * .55); RING_RO.visible = u > d * .45;
    TOYS.visible = true; const s = k2 > 0 ? R_CHES.at(k2 * .55) : R_IN.at(k1); TOYS.position.set(s[0], .02, s[1]); TOYS.rotation.y = s[2];
    const a = mxz(1100, 520); dolly([[a[0] + 1.6, 9.6, -3040 + a[1] + 6.4], [a[0] + .8, 0, -3040 + a[1] - .4], 40], [[a[0] + .4, 6.0, -3040 + a[1] + 3.8], [a[0] - .1, 0, -3040 + a[1] - 1.2], 38], u, d, t);
  },
  settle(u, d, t) {
    islandSet("isAft", { era: 1587, shadow: 50 }); chimneys(t);
    const W2 = [[-9, 50], [7, 33]], k = (u / d * .8) % 1; LOGC.visible = true;
    const p0 = carry(COL[0], W2, k, t), p1 = carry(COL[2], W2.map(([x, z]) => [x - 2.3 * (W2[1][0] - W2[0][0]) / 23.3, z - 2.3 * (W2[1][1] - W2[0][1]) / 23.3]), k, t);
    [COL[0], COL[2]].forEach((F) => { showB(F, true); F.arm[0].rotation.set(-2.9, 0, -.2); faceB(F, { e: "open", m: "smile" }); });
    LOGC.position.set((p0.x + p1.x) / 2, GG + 2.0, (p0.z + p1.z) / 2); LOGC.rotation.set(0, p0.ry + Math.PI / 2, Math.PI / 2, "YXZ");
    showB(COL[1], true); walkTo(COL[1], [[6, 49], [-8, 41]], (u / d) * .9, t); faceB(COL[1], { e: "open", m: "smile" });
    showB(COL[3], true); const c = COTS[2]; c.localToWorld(PV.set(-2.0, 0, 2.6)); standB(COL[3], PV.x, PV.z, c.rotation.y + Math.PI, t, { a: [[2.4 + Math.max(0, Math.sin(t * 7)) * .5, .1], [.3, .1]] }); faceB(COL[3], { e: "open", m: "flat" });
    COL.slice(4).forEach((F, i) => { showB(F, true); const a = t * .9 + i * Math.PI; walkTo(F, [[CX + Math.sin(a) * 3.5, CZ + 2 + Math.cos(a) * 3.5], [CX + Math.sin(a + .1) * 3.5, CZ + 2 + Math.cos(a + .1) * 3.5]], .5, t, { run: true }); faceB(F, { e: "happy", m: "grin" }); });
    showB(WHITE, true); standB(WHITE, 3, 44, -.4, t, { a: [[.2, .1], [1.5, .3]] }); faceB(WHITE, { e: "open", m: "smile", talk: true });
    showB(ANANIAS, true); standB(ANANIAS, 1.5, 46, .5, t); faceB(ANANIAS, { e: "open", m: "smile" });
    dolly([[15, 15, 82], [0, 2.2, 41], 40], [[12, 12, 76], [0, 2.2, 41], 38], u, d, t);
  },
  // ---- 02 Virginia
  birth(u, d, t) {
    use(INT); look("cottage"); SHADOW_EXT = 10; burn(t, .8);
    pl(PL[0], IX + 1.6, 1.4, IZ - 3.0, 6 * flick(t, 2, .2), 0xffa050, 9); pl(PL[1], IX - 4.4, 2.4, IZ + .4, 4, 0xfff4dc, 9);
    showB(ELEANOR, true); sitB(ELEANOR, IX - 4.6, IZ - 2.8, Math.PI / 2 - (PORT ? .45 : 0), .8, { a: [[1.05, .42], [1.05, .42]], hp: .25, hy: .15 }); faceB(ELEANOR, { e: "happy", m: "smile" });
    holdBaby(ELEANOR, { y: .36, z: .5, rx: -.5 });
    showB(WHITE, true); standB(WHITE, PORT ? IX - 3.3 : IX - 2.5, IZ - 4.1, PORT ? .1 : -.45, t, { hp: .25, hy: -.15 }); faceB(WHITE, { e: "happy", m: "grin" });
    showB(ANANIAS, !PORT); standB(ANANIAS, IX - 1.1, IZ - 2.5, -1.15, t, { hp: .2 }); faceB(ANANIAS, { e: "happy", m: "smile" });
    if (PORT) dolly([[IX - 2.2, 2.9, IZ + 2.2], [IX - 3.92, 1.8, IZ - 3.03], 58], [[IX - 2.4, 2.8, IZ + 1.6], [IX - 3.95, 1.8, IZ - 3.03], 55], u, d, t);
    else dolly([[IX - .2, 2.8, IZ + 2.9], [IX - 3.0, 1.5, IZ - 2.9], 40], [[IX - .5, 2.6, IZ + 2.0], [IX - 3.1, 1.5, IZ - 2.9], 37], u, d, t);
    keyOn(ELEANOR, 1.8, 0xffe8cc, 1.6, .3, 0);
  },
  baby_cu(u, d, t) {
    use(INT); look("cottage"); SHADOW_EXT = 8; burn(t, .8); pl(PL[0], IX + 1.6, 1.4, IZ - 3.0, 5 * flick(t, 2, .2), 0xffa050, 9);
    showB(ELEANOR, true); sitB(ELEANOR, IX - 4.6, IZ - 2.8, Math.PI / 2, .8, { a: [[1.05 + Math.sin(t * 1.6) * .05, .42], [1.05 + Math.sin(t * 1.6) * .05, .42]], hp: .32, hy: .1 }); faceB(ELEANOR, { e: "happy", m: "smile" });
    holdBaby(ELEANOR, { y: .36, z: .5, rx: -.5, rz: Math.sin(t * 1.6) * .05 });
    const f = at(ELEANOR); dolly([[f[0] + 3.0, f[1] + .5, f[2] + .75], [f[0] + .3, f[1] - .38, f[2] + .05], 34], [[f[0] + 2.6, f[1] + .42, f[2] + .6], [f[0] + .3, f[1] - .4, f[2] + .05], 32], u, d, t);
    keyOn(ELEANOR, 1.8, 0xffe8cc, 1.4, .25, 0);
  },
  council(u, d, t) {
    islandSet("isAft", { era: 1587, look: { ...LOOKS.isAft, sun: [0xffdcaa, 2.2, [-.3, .55, .75]] } }); chimneys(t);
    showB(WHITE, true); standB(WHITE, 2, 45.4, .15, t, { hp: .05, hy: -.15 }); faceB(WHITE, { e: "open", b: "worry", m: "flat" });
    showB(ELEANOR, true); standB(ELEANOR, 4.4, 45.0, -.25, t, { a: [[1.05, .42], [1.05, .42]], hp: .2 }); faceB(ELEANOR, { e: "open", b: "worry", m: "flat" }); holdBaby(ELEANOR, { y: .36, z: .5 });
    const ring = [[-1.8, 49.2], [-.3, 50.9], [3.9, 50.6], [6.4, 48.8], [-3.6, 46.9]];
    [COL[0], COL[1], COL[2], COL[3], ANANIAS].forEach((F, i) => { showB(F, true); const [x, z] = ring[i]; standB(F, x, z, face(x, z, 2, 45.4), t, { a: i === 0 ? [[.3, .1], [1.3 + Math.sin(t * 3) * .25, .25]] : undefined }); faceB(F, { e: "open", b: "worry", m: i === 0 ? "flat" : "flat", talk: i === 0 }); });
    dolly([[1.2, 3.6, 57.5], [2.8, 2.3, 45.4], 36], [[1.6, 3.4, 55.8], [2.9, 2.4, 45.4], 34], u, d, t);
    keyOn(WHITE, 1.4, 0xffe8cc, 2.0, .4, .2);
  },
  white_sad(u, d, t) {
    islandSet("isAft", { era: 1587, look: { ...LOOKS.isAft, sun: [0xffcf98, 2.0, [-.3, .45, .8]] } }); chimneys(t);
    showB(WHITE, true); standB(WHITE, 2, 45.4, .15, t, { hp: .28, hy: -.12 }); faceB(WHITE, { e: "open", b: "worry", m: "flat" });
    showB(ELEANOR, true); standB(ELEANOR, 4.6, 43.2, -.6, t, { a: [[1.05, .42], [1.05, .42]], hp: .2 }); faceB(ELEANOR, { e: "open", b: "worry", m: "flat" }); holdBaby(ELEANOR, { y: .36, z: .5 });
    const f = at(WHITE); dolly([[f[0] - .9, f[1] + .15, f[2] + 3.1], [f[0] + .5, f[1] - .1, f[2]], 34], [[f[0] - .7, f[1] + .05, f[2] + 2.5], [f[0] + .45, f[1] - .12, f[2]], 32], u, d, t);
    keyOn(WHITE, 1.8, 0xffe8cc, 1.6, .3, .3);
  },
  sign(u, d, t) {
    islandSet("isAft", { era: 1587, look: { ...LOOKS.isAft, sun: [0xffdcaa, 2.1, [.2, .55, .8]] } }); chimneys(t);
    CRO.visible = false; XMARK.visible = true; XMARK.material.opacity = ss(u, d * .58, d * .7) * (1 - ss(u, d - .5, d)) * .9; XMARK.material.emissiveIntensity = XMARK.material.opacity * .8;
    showB(WHITE, true); standB(WHITE, -5.9, 64.2, face(-5.9, 64.2, -4.2, 70), t, { a: [[.2, .1], [1.25 + Math.sin(t * 1.5) * .08, -.35]], hy: -.35 }); faceB(WHITE, { e: "open", b: "worry", m: "flat", talk: u < d * .55 });
    showB(ANANIAS, !PORT); standB(ANANIAS, -9.7, 65.9, face(-9.7, 65.9, CROW[0], CROW[2]), t, { a: [[1.5 + Math.sin(t * 2) * .05, .1], [.2, .1]], hy: .45 }); faceB(ANANIAS, { e: "open", m: "flat" });
    if (PORT) dolly([[-3.4, 3.2, 73.4], [-6.84, 2.6, 65.1], 52], [[-4.0, 3.1, 72.0], [-7.0, 2.6, 65.0], 48], u, d, t);
    else dolly([[-2.6, 3.1, 72.4], [-7.0, 2.4, 64.6], 38], [[-3.4, 3.0, 70.8], [-7.1, 2.4, 64.5], 35], u, d, t);
    keyOn(WHITE, 1.3, 0xffe8cc, 1.8, .3, 0);
  },
  depart(u, d, t) {
    islandSet("isAft", { era: 1587, look: { ...LOOKS.isAft, sun: [0xffc890, 2.0, [-.7, .3, .4]] }, shadow: 30 }); sunGlow([-.7, .15, .5], 0xffb070, .8);
    const row = [[-4.6, 115.6, COL[0]], [-2.4, 116.6, COL[1]], [.2, 116.2, ELEANOR], [2.6, 116.8, COL[3]], [4.8, 115.4, COL[2]], [-1.0, 118.0, COL[4]], [1.4, 118.4, COL[5]]];
    row.forEach(([x, z, F], i) => { showB(F, true); standB(F, x, z, (hash(i) - .5) * .3, t, { a: F === ELEANOR ? [[1.05, .42], [1.05, .42]] : (i % 2 ? wave(t, i) : [[.3, .1], [2.7 + Math.sin(t * 6 + i) * .25, .35]]), hy: (hash(i * 3) - .5) * .4 }); faceB(F, { e: "open", b: "worry", m: "flat" }); });
    holdBaby(ELEANOR, { y: .36, z: .5 });
    poseShip(SHIPS[0], -10 + u * 2.4, 215 + u * 3, .5, t);
    dolly([[1.4, 3.6, 106.5], [-2, 5, 190], 40], [[1.0, 3.4, 107.5], [-2, 5.2, 190], 38], u, d, t);
  },
  // ---- 03 the wait
  england(u, d, t) {
    use(ENG, SKYG); look("england"); clouds("isDay"); CL_DAY.visible = true; SHADOW_EXT = 40; seaOn(SEA_C.england, .25, EX, 60, { foam: .2 }); GY = (x, z) => 1.4;
    poseShip(SHIPS[1], EX - 6, 20, Math.PI / 2, t, { sail: 0, rock: .4 }); poseShip(SHIPS[2], EX + 26, 19, Math.PI / 2, t + 2, { sail: 0, rock: .4 });
    showB(WHITE, true); walkTo(WHITE, [[EX - 10, 2.6], [EX + 4, 2.6]], u / d, t); faceB(WHITE, { e: "open", b: "worry", m: "flat" });
    SOLD.forEach((F, i) => { showB(F, true); const off = (i >> 1) * 2.4, z = -4.2 - (i % 2) * 1.6; walkTo(F, [[EX - 30 + off, z], [EX - 6 + off, z]], u / d, t, { amp: .45 }); F.arm[1].rotation.set(-.3, 0, .05); faceB(F, { e: "open", m: "flat" }); });
    dolly([[EX + 15, 3.1, 1.6], [EX - 8, 2.7, .6], 36], [[EX + 13, 3.0, 1.8], [EX - 6, 2.7, .8], 34], u, d, t);
    keyOn(WHITE, 1.2, 0xffffff, 2.0, .4, 0);
  },
  armada(u, d, t) {
    use(ARM); deskLight(60, -3040, 1.0); const mv = u * .14;
    CRES.forEach((s, i) => { const [[x, z], ph] = s.userData.p; s.position.set(x + mv, .02 + Math.sin(t * 2 + i) * .01, z); s.rotation.y = Math.PI / 2; });
    ENGF.forEach((s, i) => { const [[x, z]] = s.userData.p; s.position.set(x + mv * 1.3, .02, z); s.rotation.y = Math.PI / 2; });
    const c = mxz(640, 790); dolly([[60 + c[0] + 5.6, 2.6, -3040 + c[1] + 2.4], [60 + c[0] - .4, .2, -3040 + c[1]], 40], [[60 + c[0] + 4.4, 1.9, -3040 + c[1] + 1.7], [60 + c[0] - .6, .2, -3040 + c[1]], 38], u, d, t);
  },
  pirates(u, d, t) {
    seaSet("isDusk", { ax: 300, az: -300, amp: .8 }); const z0 = -300 - u * 2.5;
    poseShip(SHIPS[1], 300, z0, Math.PI, t); poseShip(PIRATE, 314, z0 - 4, Math.PI - .12, t + 1.7);
    const shots = [.15, .32, .5, .66, .82].map((f) => f * d); let fl = 0;
    PUFFS.forEach((s, i) => { const at0 = shots[i % 5], age = u - at0; s.visible = age > 0; if (age <= 0) return; const p = SW(PIRATE, -2.6, 1.4, -3.6 + (i % 5) * 2.1); s.position.set(p[0] - age * (2 + hash(i) * 2) - 1, p[1] + age * .8, p[2] + age * .5); s.scale.setScalar(.8 + age * 1.4); });
    shots.forEach((a) => (fl += pulse(u, a + .02, .06)));
    pl(PL[0], ...SW(PIRATE, -4, 2, 0), 40 * fl, 0xffb060, 30); grade.uniforms.uFlash.value = fl * .25;
    dolly([[274, 9, z0 - 34], [306, 6, z0], 40], [[276, 8, z0 - 30], [306, 6, z0], 38], u, d, t, .02);
  },
  calendar(u, d, t) {
    use(DESK); deskLight(0, -3000, 1.0); YEARS.forEach((s, i) => { const k = ss(u, d * (.08 + i * .27), d * (.08 + i * .27) + .35); s.visible = k > 0; s.position.y = .012 + i * .003 + (1 - k) * .6; });
    dolly([[0, 9.8, -3000 + 5.0], [0, 0, -3000 - .4], 40], [[0, 8.8, -3000 + 4.2], [0, 0, -3000 - .2], 40], u, d, t);
  },
  // ---- 04 the return
  return_ship(u, d, t) {
    seaSet("isAft", { island: true, amp: .55 }); FIRE.visible = true; smokeCol(t); FL.forEach((c) => (c.visible = false));
    const z0 = 300 - u * 3.4; poseShip(SHIPS[0], 18, z0, Math.PI + .08, t);
    dolly([[44, 10, z0 + 24], [-6, 14, 70], 38], [[40, 9, z0 + 20], [-8, 16, 70], 36], u, d, t, .015);
    SMOKEC.forEach((s) => (s.visible = true));
  },
  night_boat(u, d, t) {
    islandSet("isNight", { shadow: 30 }); FIRE.visible = true; burn(t, 1.2); SMOKEC.forEach((s) => (s.visible = false));
    pl(PL[0], -14, 5, 80, 60 * flick(t, 3, .2), 0xff8a30, 70);
    const zB = lerp(196, 170, u / d), ph = poseBoat(2, zB, Math.PI, t, { night: 1 });
    showB(WHITE, true); inBoat(WHITE, 0, -2.4, 0, t, { hp: -.05 }); faceB(WHITE, { e: "open", b: "up", m: "flat" });
    showB(TRUMP, true); TRUMP.trumpet.visible = true; inBoat(TRUMP, 0, 2.3, 0, t, { a: [[1.55, .08], [1.4, -.1]], hp: -.25 }); faceB(TRUMP, { e: "closed", m: "o" });
    [SAIL[0], SAIL[1]].forEach((F, i) => { showB(F, true); inBoat(F, 0, [-.95, .75][i], Math.PI, t, { seat: true, a: [[1.15 + Math.sin(ph) * .35, .25], [1.15 + Math.sin(ph) * .35, .25]], lean: -.1 + Math.cos(ph) * .18 }); faceB(F, { e: "open", m: "talk" }); });
    pl(PL[1], ...BW(.85, 3.7, -3.2), 9, 0xffb860, 14);
    if (u < d * .45) setCam([5, 2.6, zB + 11 - u * .4], [-6, 3.6, 84], PORT ? 56 : 40, t, .01);
    else { const k = (u - d * .45) / (d * .55); setCam(BW(5.2 - k * .4, 2.6, 1.4), BW(0, 2.2, 0), PORT ? 56 : 40, t, .01); }
    moonAt([-.3, .35, -1], 10);
  },
  night_shore(u, d, t) {
    islandSet("isNight", { shadow: 24 }); FIRE.visible = true; burn(t, 1.0); pl(PL[0], -14, 5, 80, 40 * flick(t, 3, .2), 0xff8a30, 60);
    poseBoat(1.5, 128, Math.PI, t, { row: 0, night: 1 }); BOAT.g.position.y = -.15;
    showB(WHITE, true); standB(WHITE, .6, 113.6, Math.PI + .1, t, { a: [[.2, .1], [2.6, .4]], hy: Math.sin(t * .8) * .3 }); faceB(WHITE, { e: "open", b: "worry", m: "talk" });
    showB(SAIL[0], true); LANTH.visible = true; standB(SAIL[0], 2.4, 114.6, Math.PI - .3, t, { a: [[.2, .1], [1.3, .1]] }); faceB(SAIL[0], { e: "open", b: "worry", m: "flat" });
    showB(TRUMP, true); standB(TRUMP, -1.4, 114.9, Math.PI + .3, t, { hy: -.3 }); faceB(TRUMP, { e: "open", b: "worry", m: "flat" });
    pl(PL[1], ...BW(.85, 3.7, -3.2), 6, 0xffb860, 12); SAIL[0].base.updateMatrixWorld(true); LANTH.children[1].getWorldPosition(W3); pl(PL[2], W3.x, W3.y + .3, W3.z - 1.2, 8, 0xffc070, 8);
    dolly([[-1.4, 3.0, 104.6], [.8, 2.5, 114.2], PORT ? 52 : 36], [[-1.0, 2.9, 105.4], [.8, 2.5, 114.2], PORT ? 50 : 34], u, d, t, .008);
    moonAt([.2, .3, 1], 10);
  },
  empty(u, d, t) {
    islandSet("isMorn", { shadow: 50 });
    [[WHITE, 0], [SAIL[0], 1], [SAIL[1], 2]].forEach(([F, i]) => { showB(F, true); const x = .6 + [0, -1.6, 1.8][i], z0 = 63 + i * 1.8; walkTo(F, [[x, z0], [x, z0 - 11]], ss(u, 0, d * .85), t); faceB(F, { e: "open", b: "worry", m: "flat" }); });
    const k = sm(clamp(u / d));
    if (PORT) setCam(mix3([4, 2.8, 72], [2, 22, 76], k), mix3([.5, 2.8, 58], [0, 0, 42], k), 56, t, .01);
    else setCam(mix3([6, 2.6, 71], [10, 18, 78], k), mix3([.5, 2.8, 57], [0, 0, 42], k), 38, t, .01);
  },
  chests(u, d, t) {
    islandSet("isMorn", { shadow: 20 });
    showB(WHITE, true); standB(WHITE, 12.2, 60.4, -.15, t, { hp: .42, a: [[.25, .12], [.25, .12]] }); faceB(WHITE, { e: "open", b: "worry", m: "flat" });
    showB(SAIL[1], true); standB(SAIL[1], 16.6, 62.0, -.9, t, { hp: .3 }); faceB(SAIL[1], { e: "open", b: "worry", m: "flat" });
    if (PORT) dolly([[12.6, 3.3, 70.5], [12.4, 1.6, 61.8], 54], [[12.6, 3.0, 68.8], [12.4, 1.7, 61.8], 50], u, d, t);
    else dolly([[9.6, 3.2, 70.0], [13.2, 1.7, 61.6], 38], [[10.4, 3.0, 68.4], [13.2, 1.7, 61.6], 36], u, d, t);
    keyOn(WHITE, 1.6, 0xfff0dc, 2.0, .5, 0);
  },
  carving(u, d, t) {
    islandSet("isMorn", { look: { ...LOOKS.isMorn, sun: [0xffe8c8, 1.9, [.75, .4, .5]] }, shadow: 20 });
    if (u < d * .7) {
      showB(WHITE, !PORT); standB(WHITE, -10.0, 65.5, face(-10.0, 65.5, CROW[0], CROW[2]), t, { hp: -.12, hy: .25 }); faceB(WHITE, { e: "wide", b: "worry", m: "o" });
      const k = sm(clamp(u / (d * .7)));
      if (PORT) setCam(mix3([-2.6, 3.0, 70.6], [CROW[0] + CRON[0] * 2.5, CROW[1] + .05, CROW[2] + CRON[2] * 2.5], k), mix3([-7.0, 2.6, 64.6], CROW, k), lerp(52, 40, k), t, .008);
      else setCam(mix3([-2.6, 3.0, 70.6], [CROW[0] + CRON[0] * 2.6, CROW[1] + .2, CROW[2] + CRON[2] * 2.6], k), mix3([-7.0, 2.6, 64.6], [CROW[0] - .35, CROW[1] + .1, CROW[2] + .25], k), lerp(38, 32, k), t, .008);
      pl(PL[0], CROW[0] + 1.6, CROW[1] + .8, CROW[2] + .3, 3, 0xfff0d8, 6); keyOn(WHITE, 1.2, 0xfff0dc, 1.8, .3, 0, PL[1]);
    } else {
      showB(WHITE, true); standB(WHITE, 1.4, 59.2, face(1.4, 59.2, WORDP[0], WORDP[2]), t); faceB(WHITE, { e: "open", b: "worry", m: "flat" });
      dolly([[8.6, 3.4, 63.4], [3.2, 2.9, 56.4], PORT ? 52 : 36], [[8.0, 3.3, 62.6], [3.3, 2.9, 56.4], PORT ? 50 : 34], u - d * .7, d * .3, t);
    }
  },
  post_cu(u, d, t) {
    islandSet("isMorn", { look: { ...LOOKS.isMorn, sun: [0xffe8c8, 1.9, [.85, .35, .3]] }, shadow: 12 });
    const k = sm(clamp(u / d)), dd = lerp(PORT ? 4.6 : 2.4, PORT ? 3.6 : 1.35, k), sx = lerp(.5, .05, k);
    setCam([WORDP[0] + WORDN[0] * dd + sx * WORDN[2], WORDP[1] + .05, WORDP[2] + WORDN[2] * dd - sx * WORDN[0]], WORDP, PORT ? 40 : 30, t, .004);
    pl(PL[0], WORDP[0] + 1.4, WORDP[1] + .5, WORDP[2] + .4, 2.4, 0xfff0d8, 5);
  },
  map_croatoan(u, d, t) {
    use(MAPT); deskLight(0, -3040, 1.05); const k = ss(u, .3, d * .75); R_CRO.show(k); RING_RO.visible = true; RING_CRO.visible = u > d * .7;
    const a = mxz(1180, 670);
    if (PORT) { const b = mxz(1290, 730); dolly([[b[0], 13.2, -3040 + b[1] + 4.2], [b[0], 0, -3040 + b[1] - .2], 52], [[b[0], 11.8, -3040 + b[1] + 3.6], [b[0], 0, -3040 + b[1]], 50], u, d, t); }
    else dolly([[a[0] + 1.0, 8.4, -3040 + a[1] + 5.0], [a[0] + .2, 0, -3040 + a[1] - .2], 40], [[a[0] + .6, 6.4, -3040 + a[1] + 3.8], [a[0] + .3, 0, -3040 + a[1]], 38], u, d, t);
  },
  // ---- 05 the storm
  storm_ship(u, d, t) {
    seaSet("isStorm", { island: true, amp: 1.5 }); const fl = lightning(u, 2.2) + lightning(u, 5.6, .8);
    poseShip(SHIPS[0], 40, 250, -Math.PI / 2 + .3, t * 1.6, { rock: 4, sail: .35, pitch: Math.sin(t * 1.3) * .06 });
    grade.uniforms.uFlash.value = fl * .5; pl(PL[0], 40, 60, 280, fl * 300, 0xc8d8ff, 200);
    if (PORT) setCam([66, 10, 300], [40, 9, 250], 56, t, .03); else setCam([72, 9, 288 - u * .4], [36, 8, 250], 40, t, .03);
    rain(.9, { size: 14, speed: 34, wind: .4, near: 4 });
  },
  white_rail(u, d, t) {
    seaSet("isStorm", { island: true, amp: 1.2 }); const fl = lightning(u, 1.4, .6);
    const S = SHIPS[0]; poseShip(S, 22, 262 + u * 2, .1, t, { rock: 2.4, sail: .5 });
    showB(WHITE, true); onDeck(WHITE, S, .3, 4.12, -7.0, Math.PI, t, { hp: -.05 }); faceB(WHITE, { e: "open", b: "worry", m: "flat" });
    grade.uniforms.uFlash.value = fl * .4;
    if (u < d * .55 || PORT) { const f = at(WHITE); setCam(SW(S, 2.5, 5.5, -10.3), [f[0], f[1] - .05, f[2]], PORT ? 46 : 32, t, .02); }
    else setCam(SW(S, 3.4, 6.0, -4.2), SW(S, -1.2, 4.6, -14), 40, t, .02);
    keyOn(WHITE, 2.0, 0xd8e0ff, 1.8, .4, .3); pl(PL[1], ...SW(S, 0, 5.55, -8.4), 3, 0xffc070, 8); S.lant.material.emissiveIntensity = 2.0;
    rain(.8, { size: 8, speed: 34, wind: .4, near: 2.5 });
  },
  ship_away(u, d, t) {
    seaSet("isStorm", { island: true, amp: 1.0, look: { ...LOOKS.isStorm, sun: [0xd8a088, 1.3, [-.9, .2, .3]] } }); sunGlow([-.9, .08, .3], 0xd88060, .6);
    const z0 = 250 + u * 4; poseShip(SHIPS[0], 30 + u * 1.5, z0, .35, t, { rock: 2, sail: .6 });
    if (PORT) setCam([-26, 34, 380], [20, 4, 230], 60, t, .01); else setCam([-60, 26, 360 - u * .8], [10, 4, 222], 40, t, .01);
    rain(.5, { size: 14, speed: 30, wind: .35, near: 4 });
  },
  // ---- 06 the clues
  theories(u, d, t) {
    use(MAPT); deskLight(0, -3040, 1.05); RING_RO.visible = true; R_CRO.show(ss(u, .3, d * .45)); RING_CRO.visible = u > d * .45; R_INL.show(ss(u, d * .5, d * .85)); RING_X.visible = SITEX.visible = u > d * .82;
    const a = mxz(830, 560); dolly([[a[0], 11.8, -3040 + a[1] + 6.0], [a[0], 0, -3040 + a[1] - .4], 40], [[a[0], 10.8, -3040 + a[1] + 5.4], [a[0], 0, -3040 + a[1] - .4], 40], u, d, t);
  },
  map_patch(u, d, t) {
    use(DESK2); deskLight(40, -3000, 1.05); const k = ss(u, d * .4, d * .7); PATCHP.rotation.z = k * 2.7; RING_FORT.visible = u > d * .7; RING_FORT.material.opacity = .5 + .5 * Math.sin(t * 4);
    const [px, pz] = wxz(...PATCHC); const tg = [40 + px + .1, 0, -3000 + pz];
    dolly([[40 + 1.6, 8.6, -3000 + 4.6], [40 + .8, 0, -3000 - .2], 40], [[tg[0] + .2, 2.7, tg[2] + 1.5], tg, 36], u, d, t);
  },
  digs(u, d, t) {
    use(DIG, SKYG); look("dig"); clouds("dig"); SHADOW_EXT = 16; GY = GYd;
    showB(ARCH[0], true); TROWEL.visible = true; standB(ARCH[0], DX - .8, -.2, Math.PI * .1, t, { lean: .42, a: [[1.3 + Math.sin(t * 5) * .15, .1], [.6, .1]], hp: .35 }); faceB(ARCH[0], { e: "open", m: "smile" });
    showB(ARCH[1], true); const sv = DIG.userData.sieve; sv.position.x = 5.2 + Math.sin(t * 9) * .06; standB(ARCH[1], DX + 5.2, 1.3, 0, t, { a: [[1.2, .3], [1.2, .3]], hp: .3 }); faceB(ARCH[1], { e: "open", m: "smile" });
    showB(ARCH[2], true); standB(ARCH[2], DX - 3.9, 3.2, Math.PI * .85, t, { a: [[1.0, .15], [.3, .1]], hp: .4 }); faceB(ARCH[2], { e: "open", m: "flat" });
    dolly([[DX + 7.5, 4.4, 9.6], [DX + .2, .6, 0], 38], [[DX + 6.4, 3.8, 8.4], [DX + .4, .7, 0], 36], u, d, t);
  },
  post_end(u, d, t) {
    islandSet("isDusk", { shadow: 30 }); const k = sm(clamp(u / d));
    setCam(mix3([WORDP[0] + WORDN[0] * 1.8, 3.05, WORDP[2] + WORDN[2] * 1.8], [12, 14, 84], k), mix3(WORDP, [0, 2, 46], k), lerp(30, 40, k), t, .006);
    pl(PL[0], WORDP[0] + 1.4, WORDP[1] + .6, WORDP[2] + .6, 2.0 * (1 - k), 0xffd0a0, 5);
  },
  dusk_island(u, d, t) {
    islandSet("isDusk", { shadow: 150, amp: .7 }); const a = lerp(.3, -.1, sm(clamp(u / d)));
    setCam([CX + Math.sin(a) * 230, 70 - u, CZ + Math.cos(a) * 230], [CX, 0, CZ - 10], PORT ? 58 : 40, t, .01);
  },
  end(u, d, t) {
    islandSet("isNight", { shadow: 150, amp: .6 }); const a = lerp(.5, .3, sm(clamp(u / d)));
    setCam([CX + Math.sin(a) * 150, 60, CZ + Math.cos(a) * 150], [CX, 0, CZ], PORT ? 58 : 40, t, .01);
    moonAt([-.4, .3, -1], 14); pl(PL[0], CX, 40, CZ + 40, 120, 0x9aaaff, 160);
  },
  // ---------------------------------------------------------------- the reel's own shots (9:16)
  r_hook(u, d, t) {
    islandSet("isMorn", { shadow: 40 });
    showB(WHITE, true); standB(WHITE, .4, 43, Math.sin(t * .7) * .5, t, { hy: Math.sin(t * 1.1) * .45, a: [[.15, .12], [.15, .12]] }); faceB(WHITE, { e: "wide", b: "worry", m: "o" });
    const k = sm(clamp(u / d)); setCam(mix3([2.4, 6.6, 54], [1.4, 4.0, 50.4], k), mix3([.4, 2.3, 42.6], [.4, 2.9, 43], k), 52, t, .008);
    keyOn(WHITE, 1.6, 0xfff0dc, 2.0, .4, 0);
  },
  r_baby(u, d, t) { S2("birth")(u, d, t); },
  r_sign(u, d, t) { S2("sign")(u, d, t); },
  r_empty(u, d, t) { if (u < d * .5) S2("empty")(u, d * .5, t); else S2("chests")(u - d * .5, d * .5, t); },
  r_post(u, d, t) { if (u < d * .55) S2("carving")(u, d * .55 / .7, t); else S2("post_cu")(u - d * .55, d * .45, t); },
  r_storm(u, d, t) { if (u < d * .45) S2("map_croatoan")(u, d * .45, t); else S2("storm_ship")(u - d * .45, d * .55, t); },
  r_away(u, d, t) { if (u < d * .5) S2("white_rail")(u, d * .5, t); else S2("ship_away")(u - d * .5, d * .5, t); },
  r_end(u, d, t) { S2("end")(u, d, t); },
  // ---- the YouTube thumbnail: White's face by torchlight in the left third, the gate post with the word behind him
  thumb(u, d, t) {
    islandSet("isDusk", { look: { ...LOOKS.isDusk, hemi: [0x9a8ab8, 0x1a1828, .8], sun: [0xff8a50, 1.0, [-.92, .16, .25]] }, shadow: 14 });
    showB(WHITE, true); TORCH.visible = true; standB(WHITE, 1.2, 58.6, .55, 3, { a: [[.2, .1], [1.25, .05]], hy: -.2, hp: -.05 }); faceB(WHITE, { e: "wide", b: "worry", m: "o", noBlink: true });
    const f = at(WHITE); setCam([f[0] + .3, f[1] + .15, f[2] + 2.6], [f[0] + 1.05, f[1] - .1, f[2] - .4], 40, 3, 0);
    TORCH.children[1].getWorldPosition(W3); pl(PL[0], W3.x + .3, W3.y + .2, W3.z + .6, 2.4, 0xffa050, 6); keyOn(WHITE, 1.1, 0xffd8b0, 1.8, .3, .4, PL[1]);
    pl(PL[2], WORDP[0] + 1.0, WORDP[1] + .4, WORDP[2] + .8, 3.0, 0xffc890, 5);
  },
};
const PUFFS = []; { const m = new THREE.MeshStandardMaterial({ color: 0xd8d4cc, transparent: true, opacity: .6, roughness: 1, depthWrite: false }); for (let i = 0; i < 15; i++) { const s = new THREE.Mesh(GEO.ico1 ??= new THREE.IcosahedronGeometry(1, 1), m); s.visible = false; WORLD.add(s); PUFFS.push(s); } }
for (const k in SHOTS) { const f = SHOTS[k]; SHOTS[k] = (u, d, t, c) => { PUFFS.forEach((s) => (s.visible = false)); f(u, d, t, c); SEA_U.uT.value = NOW; if (SEA_ANCHOR && SEA_W.visible) SEA_W.position.set(camera.position.x, SEA_W.position.y, camera.position.z); }; }
