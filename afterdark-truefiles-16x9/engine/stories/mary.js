// ================================================================ TRUE FILE 07: THE GHOST SHIP (the Mary Celeste, 1872)
// Sets, far apart in one world and shown one at a time: the open sea at the origin (the two brigantines, the boat, the
// New York skyline, the Rock of Gibraltar and the Haiti reef placed per shot), the New York pier (x -1500, also Genoa),
// the captain's cabin (x 400, z -3000), the hold (x 800, z -3000), the Gibraltar court (x -400, z -3000), Conan Doyle's
// study (x -800, z -3000), the map desk (x 0, z -3000) and the 2006 test (x 1200, z -3000).

const PV = new THREE.Vector3(), RV = new THREE.Vector3(), UPV = new THREE.Vector3(0, 1, 0);
const F2 = (w, p) => (PORT ? p : w);
const HULL_M = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62, metalness: 0 });
function tone3(geo, cuts, cols) {                       // vertex colours by height: cols[i] above cuts[i] (cuts high to low), the last below all
  const p = geo.attributes.position, c = new Float32Array(p.count * 3), C3 = cols.map((x) => new THREE.Color(x));
  for (let i = 0; i < p.count; i++) { let k = cuts.findIndex((q) => p.getY(i) > q); if (k < 0) k = cuts.length; c[i * 3] = C3[k].r; c[i * 3 + 1] = C3[k].g; c[i * 3 + 2] = C3[k].b; }
  geo.setAttribute("color", new THREE.BufferAttribute(c, 3)); return geo;
}
function rod(a, b, r, c, parent, cast = false) {        // a thin rod between two points (rigging, spars, ropes)
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz);
  const o = new THREE.Mesh(GEO[`rod${r}`] ??= new THREE.CylinderGeometry(r, r, 1, 6), pm(c, { roughness: .8 })); o.scale.y = Math.max(.001, L);
  o.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); o.quaternion.setFromUnitVectors(UPV, RV.set(dx, dy, dz).normalize());
  o.castShadow = cast; parent.add(o); return o;
}
function rodTo(o, a, b) {                               // move an existing rod between two new points
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz); o.scale.y = Math.max(.001, L);
  o.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); o.quaternion.setFromUnitVectors(UPV, RV.set(dx, dy, dz).normalize());
}
const lateM = (key, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, ...o }); LATE.push([m, key]); return m; };
function sunGlow(dir, c, k = 1) { skyU.uGlowD.value.set(...dir); skyU.uGlowC.value.set(c); skyU.uGlow.value = k; }
function densify(pts, step) { const o = []; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / step)); for (let k = 0; k < n; k++) o.push([lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)]); } return o; }
const flameM = new THREE.MeshBasicMaterial({ color: 0xffb040, transparent: true, opacity: .9, depthWrite: false, blending: THREE.AdditiveBlending });
const flameM2 = new THREE.MeshBasicMaterial({ color: 0xff5a1a, transparent: true, opacity: .85, depthWrite: false, blending: THREE.AdditiveBlending });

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
function seaOn(c, amp, ax, az, o = {}) { SEA_W.visible = true; seaM.color.set(c); SEA_U.uAmp.value = amp; SEA_U.uT.value = NOW; SEA_U.uFoam.value = o.foam ?? .45; SEA_W.position.set(ax ?? camera.position.x, o.y ?? 0, az ?? camera.position.z); }
const SKYG = grp(WORLD);
const CL_DAY = cloudField(SKYG, 60, [-900, 900], [96, 130], [-900, 900], 16, 0xe8ecf0, 3);
const CL_GREY = cloudField(SKYG, 70, [-900, 900], [70, 105], [-900, 900], 19, 0x8a929c, 11);
const CL_DUSK = cloudField(SKYG, 60, [-900, 900], [80, 120], [-900, 900], 18, 0x7a5a6a, 23);
const CL_SETS = [CL_DAY, CL_GREY, CL_DUSK];

// ---------------------------------------------------------------- the brigantine (bow +z): a flush deck, a cabin house aft, a galley forward,
// a square-rigged foremast and a fore-and-aft mainmast. Deck at y 2.5 above the hull's local origin (the waterline near y 0).
const SAIL_TEX = pix(256, 256, (g, w, h) => { g.fillStyle = "#efe6cc"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(120,100,70,.16)"; for (let x = 0; x < w; x += 32) g.fillRect(x, 0, 3, h); for (let k = 0; k < 200; k++) { g.fillStyle = `rgba(120,100,70,${hash(k) * .05})`; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 8, 3); } });
const TORN_TEX = pix(256, 256, (g, w, h) => {            // the same canvas with ragged holes and a torn lower edge (alpha 0 where it is gone)
  g.drawImage(SAIL_TEX.image, 0, 0); g.globalCompositeOperation = "destination-out";
  g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 16) g.lineTo(x, h * (.62 + .22 * hash(x * .37))); g.lineTo(w, h); g.closePath(); g.fill();
  for (let k = 0; k < 4; k++) { g.beginPath(); const cx = 40 + hash(k * 9) * 176, cy = 40 + hash(k * 13) * 110; for (let a = 0; a < 6.3; a += .7) g.lineTo(cx + Math.cos(a) * (12 + hash(k + a) * 22), cy + Math.sin(a) * (10 + hash(k * 2 + a) * 18)); g.closePath(); g.fill(); }
  g.globalCompositeOperation = "source-over";
});
function quad(A, B, C, D, n, depth, m, parent) {         // a sail between four corners (bottom-left, bottom-right, top-right, top-left), bellied along n
  const g = new THREE.PlaneGeometry(1, 1, 8, 8), p = g.attributes.position, q = [0, 0, 0];
  for (let k = 0; k < p.count; k++) {
    const u = p.getX(k) + .5, v = p.getY(k) + .5, b = depth * Math.sin(Math.PI * u) * Math.sin(Math.PI * Math.min(1, v * .9 + .05));
    for (let i = 0; i < 3; i++) q[i] = lerp(lerp(A[i], B[i], u), lerp(D[i], C[i], u), v) + n[i] * b;
    p.setXYZ(k, q[0], q[1], q[2]);
  }
  g.computeVertexNormals(); const s = new THREE.Mesh(g, m); s.castShadow = true; s.frustumCulled = false; parent.add(s); return s;
}
const hw = (z, y) => 3.7 * (1 - .92 * clamp((z - 3) / 13.4) ** 1.7) * (1 - .3 * clamp((-z - 5) / 9.4)) * (.46 + .54 * clamp((y + 1.7) / 4.2));
const DECK_Y = 2.52;
const plankTex = pix(256, 256, (g, w, h) => { g.fillStyle = "#b89a72"; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 21) { g.fillStyle = `rgba(60,40,20,${.1 + hash(x) * .12})`; g.fillRect(x, 0, w / 12, h); g.fillStyle = "rgba(40,26,14,.55)"; g.fillRect(x, 0, 2, h); } for (let k = 0; k < 40; k++) { g.fillStyle = "rgba(40,26,14,.35)"; g.fillRect(hash(k) * w, hash(k * 3) * h, 2, 10); } });
function makeBrig(o = {}) {
  const g = grp(WORLD), body = grp(g), C = o.col;
  const sh = new THREE.Shape(densify([[-14.3, 2.5], [-14.1, .7], [-12.8, -1.1], [-9.5, -1.7], [8, -1.7], [12.6, -.7], [15.2, 1.2], [16.5, 3.3], [15.1, 2.9], [13, 2.55], [0, 2.5], [-12, 2.5]], .8).map(([a, b]) => new THREE.Vector2(a, b)));
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 2, steps: 5, bevelEnabled: false }); geo.translate(0, 0, -1);
  { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const a = p.getX(i), b = p.getY(i), e = p.getZ(i); p.setXYZ(i, -e * hw(a, b), b, a); } geo.computeVertexNormals(); }
  tone3(geo, [2.05, 1.55, .12], [C.hull, C.stripe, C.hull, C.copper]);
  const hull = new THREE.Mesh(geo, HULL_M); hull.castShadow = hull.receiveShadow = true; body.add(hull);
  const deckM = new THREE.MeshStandardMaterial({ map: rep(plankTex, 1, 3), roughness: .8 });
  for (const [z0, z1] of [[-14, -10], [-10, -6], [-6, -2], [-2, 2], [2, 6], [6, 10], [10, 13.4]]) { const zc = (z0 + z1) / 2; const d = new THREE.Mesh(new THREE.BoxGeometry(2 * hw(zc, 2.5) - .25, .06, z1 - z0), deckM); d.position.set(0, DECK_Y, zc); d.receiveShadow = true; body.add(d); }
  for (const s of [-1, 1]) for (let z = -14; z < 14.8; z += 1.2) {             // the bulwarks and their rail, following the hull's taper
    const x0 = s * (hw(z, 2.5) - .07), x1 = s * (hw(z + 1.2, 2.5) - .07), a = Math.atan2(x1 - x0, 1.2);
    bx(.14, .78, 1.24, C.hull, (x0 + x1) / 2, 2.9, z + .6, body).rotation.y = a; bx(.26, .08, 1.26, C.rail, (x0 + x1) / 2, 3.32, z + .6, body).rotation.y = a; }
  bx(2 * hw(-14.2, 2.5) - .05, .78, .14, C.hull, 0, 2.9, -14.2, body); bx(2 * hw(-14.2, 2.5), .08, .3, C.rail, 0, 3.32, -14.2, body);
  const name = plane(3.6, .62, lateM(o.name, { side: DS }), 0, 1.75, -14.32, 0, Math.PI, body); name.castShadow = false;
  // the cabin house aft, with a door, side windows and a skylight
  const HZ = -8.2; rb(4.6, 1.9, 6.2, .08, C.house, 0, DECK_Y + .95, HZ, body); bx(5.0, .14, 6.6, C.roof, 0, DECK_Y + 1.97, HZ, body);
  rb(1.3, .42, 1.7, .05, C.rail, 0, DECK_Y + 2.2, HZ - .6, body); const sky2 = bx(1.1, .05, 1.5, 0x9ab0b8, 0, DECK_Y + 2.43, HZ - .6, body, false);
  const door = grp(body, -1.1, DECK_Y, HZ + 3.12); bx(1.0, 1.62, .06, 0x5a3a22, .5, .81, 0, door); door.userData.k = 0;
  const win = []; for (const s of [-1, 1]) for (const z of [-1.8, .4]) { const w = bx(.06, .5, .7, 0, s * 2.31, DECK_Y + 1.15, HZ + z, body, false); w.material = em(0xffd08a, 0); win.push(w); }
  // the galley forward, the hatches (fore one open), the empty chocks where the yawl sat, the pump, the wheel and binnacle
  rb(2.4, 1.6, 2.4, .08, C.house, 0, DECK_Y + .8, 12.1, body); bx(2.7, .12, 2.7, C.roof, 0, DECK_Y + 1.64, 12.1, body); cyl(.14, .14, .9, 0x2a2a2a, .6, DECK_Y + 2.05, 12.4, 8, body);
  const coam = (z, w, d, open) => { for (const s of [-1, 1]) { bx(w + .24, .4, .14, C.rail, 0, DECK_Y + .2, z + s * d / 2, body); bx(.14, .4, d, C.rail, s * w / 2, DECK_Y + .2, z, body); }
    if (open) { const hole = plane(w - .05, d - .05, pm(0x050403), 0, DECK_Y + .05, z, -Math.PI / 2, 0, body); hole.receiveShadow = false; } else bx(w, .1, d, 0x8a6a48, 0, DECK_Y + .38, z, body); };
  coam(6.4, 2.6, 2.4, true); coam(1.6, 3.2, 3.4, false); coam(-12.0, 1.2, 1.0, true);
  for (const z of [.4, 2.8]) { bx(2.6, .34, .3, 0x6a4a2a, 0, DECK_Y + .6, z, body); for (const s of [-1, 1]) bx(.3, .3, .32, 0x6a4a2a, s * .95, DECK_Y + .86, z, body); }
  const PUMP = grp(body, 1.4, DECK_Y, -3.9); cyl(.24, .26, 1.1, 0x4a3a2a, 0, .55, 0, 10, PUMP); rod([0, 1.1, 0], [0, 1.3, .9], .05, 0x3a2a1a, PUMP); bx(.12, .12, .3, 0x2a2a2a, 0, 1.0, -.3, PUMP);
  const PUMPX = grp(body, 1.4, DECK_Y, -3.9); cyl(.2, .2, .9, 0x4a3a2a, .9, .2, .3, 10, PUMPX).rotation.z = Math.PI / 2; cyl(.24, .26, .35, 0x4a3a2a, 0, .18, 0, 10, PUMPX);
  rod([-.8, .06, .4], [-.4, .06, 1.3], .05, 0x3a2a1a, PUMPX); bx(.3, .1, .24, 0x2a2a2a, -.5, .06, -.4, PUMPX); bx(.2, .08, .2, 0x6a6a6a, .3, .05, -.6, PUMPX);
  const ROD = grp(body, -.8, DECK_Y + .05, -4.4); rod([0, 0, 0], [0, 0, 1.6], .03, 0x8a8a8a, ROD); rod([0, 0, 1.6], [.5, 0, 2.6], .012, 0xd8d0b8, ROD); ROD.rotation.y = .5;
  const WHEEL = grp(body, 0, DECK_Y + 1.25, -12.9); cyl(.08, .08, .9, 0x5a3a22, 0, 0, .25, 8, WHEEL).rotation.x = Math.PI / 2;
  const wh = grp(WHEEL, 0, 0, -.25); { const tor = new THREE.Mesh(new THREE.TorusGeometry(.62, .05, 6, 20), pm(0x7a5232)); wh.add(tor); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; rod([0, 0, 0], [Math.cos(a) * .82, Math.sin(a) * .82, 0], .035, 0x7a5232, wh); } cyl(.12, .12, .12, 0xd8b04a, 0, 0, 0, 10, wh).rotation.x = Math.PI / 2; }
  bx(.3, 1.25, .3, 0x5a3a22, 0, -.62, .35, WHEEL); rb(.5, .7, .5, .06, 0x6a4a2a, .9, DECK_Y + .35, -12.2, body); const bdome = new THREE.Mesh(new THREE.SphereGeometry(.22, 12, 8, 0, 6.3, 0, 1.6), pm(0xc8a040, { metalness: .6, roughness: .3 })); bdome.position.set(.9, DECK_Y + .7, -12.2); body.add(bdome);
  // masts, yards, the bowsprit
  const MST = 0x6a4a2a, FZ = 9.0, MZ = -2.6;
  cyl(.24, .3, 23, MST, 0, DECK_Y + 11.5, FZ, 9, body); cyl(.24, .32, 25, MST, 0, DECK_Y + 12.5, MZ, 9, body);
  cyl(.8, .6, .3, MST, 0, 13.8, FZ, 10, body); cyl(.7, .5, .3, MST, 0, 15.4, MZ, 10, body);
  rod([0, 3.0, 14.8], [0, 6.8, 25.2], .18, MST, body, true);
  const sailM = new THREE.MeshStandardMaterial({ color: C.sail ?? 0xffffff, map: SAIL_TEX, roughness: .88, side: DS });
  const tornM = new THREE.MeshStandardMaterial({ color: C.sail ?? 0xffffff, map: TORN_TEX, alphaTest: .5, roughness: .88, side: DS });
  const SQ = [[12.5, 13.0, 14.0, 5.4], [18.0, 10.6, 12.2, 5.2], [22.0, 8.0, 9.6, 3.8]], sq = [], sqT = [], furl = [];
  for (const [y, wt, wb, h] of SQ) {
    cyl(.12, .12, wt + .8, MST, 0, y + .05, FZ + .3, 6, body).rotation.z = Math.PI / 2;
    const z = FZ + .45, A = [-wb / 2, y - h, z], B = [wb / 2, y - h, z], C2 = [wt / 2, y, z], D = [-wt / 2, y, z];
    sq.push(quad(A, B, C2, D, [0, 0, 1], 1.1, sailM, body)); sqT.push(quad(A, B, C2, D, [0, 0, 1], .9, tornM, body));
    const f = cyl(.32, .32, wt * .92, 0xe8dcc0, 0, y - .25, FZ + .5, 8, body); f.rotation.z = Math.PI / 2; furl.push(f);
  }
  rod([0, 4.3, MZ - .3], [0, 4.3, -14.6], .13, MST, body, true); rod([0, 15.2, MZ - .3], [0, 16.0, -11.6], .11, MST, body, true);
  const main = quad([0, 4.5, MZ - .4], [0, 4.5, -14.2], [0, 15.9, -11.3], [0, 15.1, MZ - .4], [1, 0, 0], .9, sailM, body);
  const mainT = quad([0, 4.5, MZ - .4], [0, 4.5, -14.2], [0, 15.9, -11.3], [0, 15.1, MZ - .4], [1, 0, 0], .8, tornM, body);
  const mfurl = cyl(.36, .36, 10.6, 0xe8dcc0, 0, 4.75, (MZ - 14.4) / 2, 8, body); mfurl.rotation.x = Math.PI / 2;
  const tops = quad([0, 15.6, MZ - .4], [0, 16.2, -10.4], [0, 25.6, MZ - .3], [0, 25.6, MZ - .3], [1, 0, 0], .5, sailM, body);
  const jibs = [quad([0, 3.6, 15.4], [0, 4.4, 10.6], [0, 19.5, FZ + .3], [0, 19.5, FZ + .3], [1, 0, 0], .6, sailM, body),
    quad([0, 5.0, 20.2], [0, 5.5, 12.6], [0, 22.0, FZ + .3], [0, 22.0, FZ + .3], [1, 0, 0], .6, sailM, body),
    quad([0, 6.2, 24.0], [0, 6.8, 15.8], [0, 24.8, FZ + .2], [0, 24.8, FZ + .2], [1, 0, 0], .5, sailM, body)];
  for (const s of [-1, 1]) { for (const z of [7.6, 8.4, 9.2]) rod([s * .35, 13.8, FZ], [s * (hw(z, 2.5) - .05), 3.3, z], .03, 0x2a2018, body);
    for (const z of [-4.0, -3.2, -2.4]) rod([s * .35, 15.4, MZ], [s * (hw(z, 2.5) - .05), 3.3, z], .03, 0x2a2018, body);
    rod([s * .2, 25.4, MZ], [s * (hw(-11, 2.5) - .05), 3.3, -11], .025, 0x2a2018, body); }
  rod([0, 25.4, FZ], [0, 6.8, 25.2], .03, 0x2a2018, body); rod([0, 23.6, MZ], [0, 14.2, FZ], .03, 0x2a2018, body); rod([0, 27.4, MZ], [0, 22.6, FZ], .03, 0x2a2018, body);
  const peak = grp(body, 0, 16.0, -11.5); const flag = grp(peak); plane(1.9, 1.15, lateM(o.flag, { side: DS }), 0, -.6, -1.0, 0, Math.PI / 2, flag).castShadow = false;
  const lant = rb(.34, .5, .34, .08, 0, 0, 4.2, -14.1, body, false); lant.material = em(0xffc070, 0);
  const halyard = rod([0, 15.6, -11.0], [hw(-11, 2.5), 2.0, -11.5], .045, 0xc8b890, body); halyard.visible = false;
  g.visible = false; g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; });
  const S = { g, body, sq, sqT, furl, main, mainT, mfurl, tops, jibs, flag, win, lant, door, wh, PUMP, PUMPX, ROD, halyard, sky2 };
  S.sail = (k = 1, o2 = {}) => {                       // k 0..1 how much sail is set; o2.torn tears the course and the mainsail; o2.half sets only some
    const torn = !!o2.torn, half = !!o2.half;
    sq.forEach((s, i) => { const on = k > .06 && !(half && i === 2); s.visible = on && !(torn && i < 1); sqT[i].visible = on && torn && i < 1; s.scale.set(1, 1, 1); });
    furl.forEach((f, i) => (f.visible = k < .5 || (half && i === 2)));
    main.visible = k > .06 && !torn; mainT.visible = k > .06 && torn; mfurl.visible = k < .5; tops.visible = k > .5 && !half; jibs.forEach((j, i) => (j.visible = k > .06 && !(half && i === 2)));
  };
  return S;
}
const MC = makeBrig({ col: { hull: 0x1e2024, stripe: 0xe8e2d2, copper: 0x9a4a2a, rail: 0x8a6a48, house: 0xe8e2d2, roof: 0x6a5a48 }, name: "mcname", flag: "usflag" });
const DG = makeBrig({ col: { hull: 0x2a4a3e, stripe: 0xd8c8a0, copper: 0x8a4a2a, rail: 0x7a5a3a, house: 0xe0d6bc, roof: 0x5a4a38, sail: 0xf4ecd8 }, name: "dgname", flag: "redflag" });
const SHIPS = [MC, DG];
function poseShip(S, x, z, ry, t, o = {}) {
  const r = o.rock ?? 1; S.g.visible = true; S.g.position.set(x, (o.y ?? -.3) + Math.sin(t * .9 + x) * .14 * r, z); S.g.rotation.set(0, ry, 0);
  S.body.rotation.set(Math.sin(t * .7 + z) * .02 * r + (o.pitch ?? 0), 0, Math.sin(t * .55 + x) * .035 * r + (o.roll ?? 0), "YXZ");
  S.sail(o.sail ?? 1, o); S.flag.rotation.y = Math.sin(t * 3 + x) * .25; const n = o.night ?? 0; S.win.forEach((w) => (w.material.emissiveIntensity = n * 1.8)); S.lant.material.emissiveIntensity = n * 3;
  S.wh.rotation.z = o.spin ?? 0; S.door.rotation.y = -(o.door ?? 0) * 1.5; S.PUMP.visible = !o.pumpOff; S.PUMPX.visible = !!o.pumpOff; S.ROD.visible = !!o.rod; S.halyard.visible = !!o.halyard;
  S.g.updateMatrixWorld(true);
}
const SW = (S, x, y, z) => S.body.localToWorld(PV.set(x, y, z)).toArray();        // a point on a ship, in the world
function onDeck(F, S, lx, lz, lry, t, o = {}) {           // a figure standing (or walking, with o.walk) on a ship's deck, in the ship's frame
  const p = SW(S, lx, DECK_Y + .03, lz); standB(F, p[0], p[2], S.g.rotation.y + lry, t, { abs: true, y: p[1], ...o }); F.tilt.rotation.set(S.body.rotation.x, 0, S.body.rotation.z);
}
function walkDeck(F, S, pts, k, t, o = {}) {              // walk along deck points [[lx, lz], ...] at fraction k
  const n = pts.length - 1, f = clamp(k) * n, i = Math.min(n - 1, Math.floor(f)), w = f - i, lx = lerp(pts[i][0], pts[i + 1][0], w), lz = lerp(pts[i][1], pts[i + 1][1], w);
  const ry = face(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]), p = SW(S, lx, DECK_Y + .03, lz);
  walkTo(F, [[p[0], p[2]], [p[0] + Math.sin(S.g.rotation.y + ry) * .01, p[2] + Math.cos(S.g.rotation.y + ry) * .01]], k > 0 && k < 1 ? .5 : 1, t, { y: p[1], ry: S.g.rotation.y + ry, hy: o.hy ?? 0, hp: o.hp ?? 0 });
  F.tilt.rotation.set(S.body.rotation.x, 0, S.body.rotation.z);
}
function toyShip(parent, c) { const g = grp(parent); rb(.34, .16, .9, .06, c, 0, .08, 0, g); cyl(.02, .02, .8, 0x3a2a1a, 0, .5, .15, 5, g); cyl(.02, .02, .8, 0x3a2a1a, 0, .5, -.15, 5, g); plane(.42, .36, pm(0xeee4c8, { side: DS }), 0, .55, .17, 0, 0, g).castShadow = true; return g; }

// ---- the boat (bow +z): a small hull, two rowers' seats, four oars, a towing rope from the bow
const BOAT = (() => {
  const g = grp(WORLD), body = grp(g);
  const shp = [[-1.15, -3.3], [1.15, -3.3], [1.3, .8], [.6, 2.9], [0, 3.6], [-.6, 2.9], [-1.3, .8]];
  const hg = new THREE.ExtrudeGeometry(new THREE.Shape(shp.map(([a, b]) => new THREE.Vector2(a, b))), { depth: 1.0, bevelEnabled: true, bevelThickness: .12, bevelSize: .12, bevelSegments: 2 });
  hg.rotateX(Math.PI / 2); hg.translate(0, 1.0, 0); tone3(hg, [.55], [0xe8e2d2, 0x3a2a1e]); const h = new THREE.Mesh(hg, HULL_M); h.castShadow = h.receiveShadow = true; body.add(h);
  const ig = new THREE.ShapeGeometry(new THREE.Shape(shp.map(([a, b]) => new THREE.Vector2(a * .86, b * .9)))); ig.rotateX(Math.PI / 2); const inner = new THREE.Mesh(ig, pm(0x5a4026, { side: DS })); inner.position.y = 1.13; body.add(inner);
  for (const z of [-1.0, .7]) bx(2.3, .12, .45, 0x8a6a48, 0, 1.2, z, body);
  const oars = []; for (const z of [-.75, .95]) for (const s of [-1, 1]) { const p = grp(body, s * 1.32, 1.18, z); bx(4.2, .08, .1, 0xc8a878, s * 1.0, 0, 0, p, false); bx(.6, .04, .26, 0xc8a878, s * 2.9, 0, 0, p, false); p.userData.s = s; oars.push(p); }
  const rope = rod([0, 1.2, 3.5], [0, 1.2, 8], .05, 0xc8b890, WORLD); rope.visible = false; rope.frustumCulled = false;
  g.visible = false; return { g, body, oars, rope };
})();
function poseBoat(x, z, ry, t, o = {}) {
  BOAT.g.visible = true; BOAT.g.position.set(x, -.35 + Math.sin(t * 1.4 + x) * .08 * (o.rock ?? 1), z); BOAT.g.rotation.set(0, ry, 0); BOAT.body.rotation.set(Math.sin(t * 1.1) * .03 * (o.rock ?? 1), 0, Math.sin(t * .9 + 1) * .04 * (o.rock ?? 1), "YXZ");
  const row = o.row ?? 1, ph = t * 2.4;
  BOAT.oars.forEach((p) => { const s = p.userData.s; p.rotation.set(0, s * (row ? Math.sin(ph) * .42 : .9), -s * (row ? .3 + .14 * Math.max(0, Math.cos(ph)) : .05), "YXZ"); p.visible = o.oars ?? true; });
  BOAT.g.updateMatrixWorld(true); return ph;
}
const BW = (x, y, z) => BOAT.body.localToWorld(PV.set(x, y, z)).toArray();
function inBoat(F, lx, lz, lry, t, o = {}) {           // standing in the boat (legs hidden in the hull) or rowing on a seat
  const p = BW(lx, o.seat ? .58 : .3, lz), ry = BOAT.g.rotation.y + lry;
  if (o.seat) sitB(F, p[0], p[2], ry, p[1], { a: o.a, lean: o.lean ?? 0, hy: o.hy ?? 0, hp: o.hp ?? 0 });
  else standB(F, p[0], p[2], ry, t, { abs: true, y: p[1], ...o });
  F.tilt.rotation.set(BOAT.body.rotation.x, 0, BOAT.body.rotation.z);
}

// ---------------------------------------------------------------- people of 1872: the Briggs family, the crew, the Dei Gratia's men; Gibraltar; 1884; 2006
const SKIN = [0xf2c9a0, 0xe8b890, 0xd8a47c, 0xf0c8a4, 0xe0b088, 0xc89070];
const capK = (F, c) => rb(HW + .08, .22, HD + .08, .1, c, 0, HH + .06, -.01, F.head);
const BRIGGS = makeBlock({ top: 0x1e2638, coat: 0x1e2638, shirt: 0xf2efe6, tie: 0x141418, pants: 0x1a1d26, skin: 0xe8b890, hair: "short", hairC: 0x4a3222, pcap: 0x1a2030, shoe: 0x141414, seed: 3 });
const SARAH = makeBlock({ top: 0x6a2e3e, dress: 0x4a2232, pants: 0x4a2232, skin: 0xf0c6a4, hair: "bun", hairC: 0x6a4630, shoe: 0x1a1414, seed: 8 });
rb(.5, .12, .05, .02, 0xf0e8dc, 0, TOR - .08, TD / 2 + .02, SARAH.torso);
const SOPHIA = makeBlock({ top: 0xeee6d4, dress: 0xeee6d4, pants: 0xeee6d4, skin: 0xf4cfae, hair: "long", hairC: 0xa8784a, shoe: 0x5a3a2a, scale: .52, seed: 12 });
const CREW = [[0x8a7a6a, 0x3a3a44, 0x3a2a1a, 0xb83a2a], [0x5a6a7a, 0x4a4a52, 0x8a5a2a, 0x2a4a7a], [0x7a5a4a, 0x3a3a44, 0x1a1a1a, 0x6a6a3a], [0x6a6a5a, 0x4a4a52, 0x6a4a2a, 0xb83a2a],
  [0x4a5a6a, 0x3a3a44, 0x2a1a10, 0x2a4a7a], [0x8a6a4a, 0x4a4a52, 0x5a3a20, 0x3a3a3a], [0x5a4a3a, 0x3a3a44, 0x8a6a3a, 0xb83a2a]].map(([top, pants, hairC, cap], i) => {
  const F = makeBlock({ top, sleeve: top, pants, skin: SKIN[(i * 2 + 1) % 6], hair: "short", hairC, shoe: 0x2a2018, seed: 20 + i }); capK(F, cap); return F; });
const MOREH = makeBlock({ top: 0x3a3a40, coat: 0x2e2e34, shirt: 0xf2efe6, tie: 0x2a1a1a, pants: 0x2a2a30, skin: 0xe8b890, hair: "short", hairC: 0x8a8a8a, pcap: 0x1e1e24, shoe: 0x141414, seed: 41 });
const DEVEAU = makeBlock({ top: 0x2a3a5a, sleeve: 0x2a3a5a, pants: 0x2a2a30, skin: 0xe0b088, hair: "short", hairC: 0x1a1410, shoe: 0x1a1412, seed: 43 }); capK(DEVEAU, 0x1e2a40);
const DGM = [0, 1].map((i) => { const F = makeBlock({ top: [0x7a6a4a, 0x5a3a3a][i], pants: 0x3a3a44, skin: SKIN[[0, 4][i]], hair: "short", hairC: [0x8a5a2a, 0x2a1a10][i], seed: 45 + i }); capK(F, [0x4a6a3a, 0x8a2a2a][i]); return F; });
const SOLLY = makeBlock({ top: 0x16161a, coat: 0x16161a, shirt: 0xf6f4ee, pants: 0x16161a, skin: 0xecc09a, hair: "short", hairC: 0xe4e0d8, shoe: 0x111111, seed: 51 });
rb(.16, .22, .03, .01, 0xf6f4ee, 0, TOR - .2, TD / 2 + .06, SOLLY.torso);
const JUDGE = makeBlock({ top: 0x9a2a2a, coat: 0x9a2a2a, shirt: 0xf6f4ee, pants: 0x9a2a2a, skin: 0xe8c0a0, hair: "long", hairC: 0xeeeae0, shoe: 0x111111, seed: 53 });
const DOYLE = makeBlock({ top: 0x6a5a42, coat: 0x6a5a42, shirt: 0xf2efe6, tie: 0x5a1a1a, pants: 0x4a4234, skin: 0xf0c8a4, hair: "short", hairC: 0x6a4a2a, shoe: 0x2a1e16, seed: 61 });
const SELLA = makeBlock({ top: 0x3a5a8a, coat: 0xf4f4f2, shirt: 0x3a5a8a, pants: 0x2a2e3a, skin: 0xe8b890, hair: "short", hairC: 0x3a3a3a, shoe: 0x2a2a2a, seed: 71 });
{ const gg = grp(SELLA.head, 0, HH + .02, 0); bx(HW + .1, .09, HD + .1, 0x2a2a2a, 0, 0, 0, gg); bx(.5, .16, .06, 0x9ac8e8, 0, .03, HD / 2 + .06, gg); }
const DOCK = [0, 1, 2].map((i) => { const F = makeBlock({ top: [0x8a6a4a, 0x5a6a7a, 0x6a5a4a][i], sleeve: [0x8a6a4a, 0x5a6a7a, 0x6a5a4a][i], pants: [0x4a4234, 0x3a3a44, 0x4a4234][i], skin: SKIN[[2, 0, 5][i]], hair: "short", hairC: 0x2a1a10, seed: 80 + i }); capK(F, [0x4a4234, 0x2a2a30, 0x6a4a2a][i]); return F; });
const BIBLE = grp(WORLD); rb(.36, .08, .5, .02, 0x1a1a1e, 0, 0, 0, BIBLE); bx(.34, .06, .02, 0xd8b04a, 0, 0, .24, BIBLE); BIBLE.visible = false;
const LANT = grp(WORLD); { rod([0, 0, 0], [0, -.25, 0], .02, 0x2a2018, LANT); const l = rb(.26, .34, .26, .07, 0, 0, -.42, 0, LANT, false); l.material = em(0xffc070, 3); } LANT.visible = false;
const SCOPE = grp(WORLD); cyl(.07, .1, .9, 0x6a5a3a, 0, 0, 0, 10, SCOPE).rotation.x = Math.PI / 2; cyl(.11, .11, .14, 0xc8a040, 0, 0, .44, 10, SCOPE).rotation.x = Math.PI / 2; SCOPE.visible = false;
const PEN = grp(WORLD); rod([0, 0, 0], [0, .05, .32], .015, 0x2a2018, PEN); PEN.visible = false;
const SWORD = grp(WORLD); { bx(.07, .04, 2.0, 0xc8ccd0, 0, 0, .9, SWORD); bx(.5, .08, .1, 0xc8a040, 0, 0, -.12, SWORD); cyl(.05, .05, .4, 0x3a2a1a, 0, 0, -.35, 8, SWORD).rotation.x = Math.PI / 2;
  for (let i = 0; i < 4; i++) bx(.075, .045, .12 + hash(i) * .1, 0x5a3a2a, 0, .002, .5 + i * .32, SWORD); } SWORD.visible = false;
function holdIn(F, obj, o = {}) { obj.visible = true; F.base.updateMatrixWorld(true); F.arm[o.arm ?? 1].localToWorld(PV.set(o.x ?? 0, o.y ?? -.75, o.z ?? .1)); obj.position.copy(PV); obj.rotation.set(o.rx ?? 0, F.base.rotation.y + (o.ry ?? 0), o.rz ?? 0, "YXZ"); }
function carryKid(F, o = {}) { F.base.updateMatrixWorld(true); F.torso.localToWorld(PV.set(o.x ?? .1, o.y ?? .3, o.z ?? .42)); applyB(SOPHIA, poseB({ x: PV.x, y: PV.y - .2, z: PV.z, abs: true, ry: F.base.rotation.y + (o.ry ?? -.4), a: [[1.2, .3], [.6, .2]], l: [1.3, 1.3] })); showB(SOPHIA, true); }

// ---------------------------------------------------------------- the New York pier (x -1500): planks on piles, brick warehouses, barrels, a derrick
const QX = -1500, QUAY = grp(WORLD, QX, 0, 0);
const brickM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9 });
const brickTex = pix(256, 256, (g, w, h) => { g.fillStyle = "#8a4a36"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(230,210,190,.35)"; g.lineWidth = 2; for (let y = 0; y < h; y += 16) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); for (let x = (y / 16) % 2 * 16; x < w; x += 32) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 16); g.stroke(); } } });
brickM.map = rep(brickTex, 6, 3);
{ const pier = new THREE.Mesh(new THREE.BoxGeometry(80, .5, 16), new THREE.MeshStandardMaterial({ map: rep(plankTex, 10, 2), roughness: .85 })); pier.position.set(0, 2.0, -12); pier.receiveShadow = pier.castShadow = true; QUAY.add(pier);
  for (let i = -9; i <= 9; i++) for (const z of [-4.2, -19]) cyl(.32, .32, 4.4, 0x3a2a1e, i * 4.4, -.2, z, 8, QUAY);
  for (let i = -6; i <= 6; i++) cyl(.26, .32, .7, 0x2a2a2e, i * 6, 2.6, -4.6, 8, QUAY);
  for (let i = 0; i < 5; i++) { const w = 9 + hash(i) * 3, h = 7 + hash(i * 3) * 5, x = -26 + i * 11; const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, 9), brickM); b.position.set(x, 2.25 + h / 2, -26); b.castShadow = b.receiveShadow = true; QUAY.add(b);
    bx(w + .4, .5, 9.4, 0x4a3a30, x, 2.25 + h + .2, -26, QUAY); for (let k = 0; k < 3; k++) for (let r = 0; r < 2; r++) bx(1.1, 1.4, .1, 0x1a1a20, x - 3 + k * 3, 4.4 + r * 3.2, -21.45, QUAY, false); bx(2.4, 2.8, .1, 0x3a2a1e, x, 3.65, -21.45, QUAY, false); }
}
const QB = []; for (let i = 0; i < 26; i++) { const b = cyl(.48, .48, 1.15, 0x7a5232, -14 + (i % 9) * 1.05 + hash(i) * .2, 2.25 + .58 + (i >= 18 ? 1.1 : 0), -15 - Math.floor((i % 18) / 9) * 1.05, 12, QUAY); QB.push(b); }
const QB9 = QB.slice(0, 9), QBM = QB[0].material; const RED9 = new THREE.MeshStandardMaterial({ color: 0x6a2a20, emissive: 0xff5a2a, emissiveIntensity: 0, roughness: .6, flatShading: true });
const ROLL = cyl(.48, .48, 1.15, 0x7a5232, 0, 0, 0, 12, QUAY); ROLL.rotation.x = Math.PI / 2;
const DERR = grp(QUAY, 6, 2.25, -9); rod([0, 0, 0], [0, 12, 0], .2, 0x5a3a22, DERR, true); const BOOM = grp(DERR, 0, 1.5, 0); rod([0, 0, 0], [0, 9, 7.5], .14, 0x5a3a22, BOOM, true);
const HOOK = rod([0, 0, 0], [0, -4, 0], .03, 0x2a2018, BOOM); const HB = cyl(.48, .48, 1.15, 0x7a5232, 0, 0, 0, 12, BOOM); HB.rotation.z = Math.PI / 2;
const GANG = bx(1.5, .12, 6.6, 0x7a5a3c, 0, 0, 0, QUAY);
const CITY = grp(WORLD);                                    // a low city on the horizon (for the departure)
for (let i = 0; i < 40; i++) { const h = 6 + hash(i) * 18; bx(8 + hash(i * 3) * 10, h, 8, [0x6a6470, 0x5a5662, 0x7a727a][i % 3], -220 + i * 11, h / 2, -hash(i * 5) * 30, CITY, false); }
for (const x of [-120, -20, 90]) { cyl(.01, 2.4, 22, 0x5a5662, x, 30, -10, 6, CITY, false); bx(5, 18, 5, 0x5a5662, x, 9, -10, CITY, false); }
CITY.visible = false;

// ---------------------------------------------------------------- the captain's cabin (x 400, z -3000): panelled walls, a table, a bunk, a melodeon
const CBX = 400, CBZ = -3000, CAB = grp(WORLD, CBX, 0, CBZ);
const panelTex = pix(256, 256, (g, w, h) => { g.fillStyle = "#7a5636"; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 64) { g.fillStyle = "rgba(40,24,12,.5)"; g.fillRect(x, 0, 4, h); g.fillStyle = "rgba(255,220,170,.06)"; g.fillRect(x + 8, 20, 48, h - 40); g.strokeStyle = "rgba(40,24,12,.35)"; g.lineWidth = 3; g.strokeRect(x + 8, 20, 48, h - 40); } });
roomB(CAB, 8, 6.4, 3.2, { floor: new THREE.MeshStandardMaterial({ map: rep(plankTex, 2, 2), roughness: .8 }), wall: new THREE.MeshStandardMaterial({ map: rep(panelTex, 3, 1), roughness: .7 }), ceil: pm(0x4a3422) });
for (let i = -3; i <= 3; i++) bx(8, .18, .22, 0x3a2614, 0, 3.08, i * .95, CAB);
{ rb(2.8, .12, 1.7, .03, 0x6a4426, 0, .95, .2, CAB); for (const [x, z] of [[-1.2, -.5], [1.2, -.5], [-1.2, .9], [1.2, .9]]) bx(.12, .9, .12, 0x4a2e18, x, .45, z, CAB);
  for (const s of [-1, 1]) { rb(1.8, .1, .5, .03, 0x5a3a20, 0, .5, .2 + s * 1.35, CAB); for (const x of [-.75, .75]) bx(.1, .5, .1, 0x4a2e18, x, .25, .2 + s * 1.35, CAB); } }
{ rb(1.2, .55, 2.6, .05, 0x4a2e18, -3.35, .5, -1.4, CAB); rb(1.05, .22, 2.4, .08, 0xe8e2d2, -3.35, .85, -1.4, CAB); rb(1.08, .14, 1.4, .06, 0x6a3a4a, -3.35, .98, -.9, CAB); rb(.7, .16, .5, .06, 0xf4f0e6, -3.35, 1.0, -2.35, CAB);
  bx(1.3, .12, 2.7, 0x4a2e18, -3.35, 2.2, -1.4, CAB); }
const MELO = grp(CAB, 3.35, 0, -1.6); rb(.9, 1.1, 1.8, .04, 0x3a2414, 0, .55, 0, MELO); const keys = bx(.4, .05, 1.5, 0xf2efe6, -.6, 1.12, 0, MELO); keys.rotation.z = .1; bx(.3, .9, 1.8, 0x3a2414, .25, 1.55, 0, MELO);
const SEWT = grp(CAB, 3.1, 0, 1.6); rb(.9, .08, 1.1, .02, 0x5a3a20, 0, .85, 0, SEWT); for (const [x, z] of [[-.35, -.45], [.35, -.45], [-.35, .45], [.35, .45]]) bx(.08, .85, .08, 0x3a2414, x, .42, z, SEWT);
  rb(.3, .3, .6, .05, 0x1a1a1e, 0, 1.05, 0, SEWT); rb(.3, .12, .2, .04, 0x1a1a1e, 0, 1.25, -.2, SEWT); bx(.04, .02, .4, 0xd8b04a, .16, 1.1, 0, SEWT);
const SHELF = grp(CAB, 1.6, 1.7, -3.1); bx(2.6, .08, .5, 0x4a2e18, 0, 0, .2, SHELF);
const DUST = [[-.7, .55, .45], [.5, .7, .55]].map(([x, w, h]) => { const m = plane(w, h, new THREE.MeshBasicMaterial({ color: 0xd8c8a8, transparent: true, opacity: .32 }), x, h / 2 + .05, .02, 0, 0, SHELF); return m; });
bx(.3, .38, .3, 0x6a4a2a, 1.05, .23, .2, SHELF); bx(.5, .1, .35, 0x3a2a4a, -1.25, .09, .2, SHELF);
const NAV = grp(SHELF); { rb(.5, .36, .4, .03, 0x6a4426, -.7, .22, .2, NAV); rb(.62, .44, .48, .03, 0x5a3a20, .5, .26, .2, NAV); }
for (const x of [-2.6, -1.0]) { const w = plane(.8, .7, new THREE.MeshBasicMaterial({ color: 0xa8b8c8, fog: false }), x, 1.85, -3.18, 0, 0, CAB); bx(.95, .1, .12, 0x3a2414, x, 1.47, -3.14, CAB); }
const PIPES = grp(CAB, .2, 1.0, -.45); for (let i = 0; i < 3; i++) { const p = grp(PIPES, i * .38, 0, hash(i) * .2); rod([0, .04, 0], [0, .04, .3], .02, 0x2a1a10, p); cyl(.06, .05, .12, 0x3a2414, 0, .08, .32, 8, p); p.rotation.y = hash(i * 3) * 2; }
const CDOOR = doorB(CAB, 2.6, 0, 3.17, Math.PI, 0x5a3a22, { frame: 0x3a2414 });
const HOOKS = grp(CAB, -1.5, 0, 3.15); for (let i = 0; i < 3; i++) { bx(.08, .08, .2, 0xc8a040, i * .9, 2.2, -.1, HOOKS); rb(.7, 1.1, .16, .06, [0x2a3a5a, 0x6a5a42, 0x4a2232][i], i * .9, 1.6, -.15, HOOKS); }
for (let i = 0; i < 3; i++) { rb(.24, .4, .48, .06, 0x1e1a16, -2.6 + i * .5, .2, 2.5, CAB); }
const TOYB = grp(CAB, -2.3, 0, -.1); for (let i = 0; i < 5; i++) rb(.22, .22, .22, .03, [0xd84a3a, 0x3a7ad8, 0xe8c040, 0x4aa85a, 0xe8e2d2][i], (hash(i) - .5) * .8, .11 + (i === 4 ? .22 : 0), (hash(i * 3) - .5) * .6, TOYB);
const HLAMP = grp(CAB, 0, 3.0, .2); rod([0, 0, 0], [0, -.7, 0], .015, 0x2a2018, HLAMP); { const l = rb(.26, .34, .26, .07, 0, 0, -.88, 0, HLAMP, false); l.material = em(0xffc070, 2.2); }
const SLATE = sheet(CAB, .9, .62, "logslate", .55, 1.02, .45, -.12); const LOGB = sheet(CAB, 1.2, .8, "logbook", -.6, 1.02, .55, .1);
const MYTH = grp(CAB); { for (const [x, z] of [[-.8, -.1], [0, -.2], [.85, -.05], [-.4, .6], [.6, .65]]) { cyl(.24, .22, .04, 0xf4f0e6, x, 1.03, z, 14, MYTH); cyl(.08, .07, .14, 0xf4f0e6, x + .18, 1.11, z - .12, 10, MYTH); rb(.14, .06, .1, .03, 0xc88a4a, x - .04, 1.07, z, MYTH); } }
const STEAM = [0, 1, 2, 3, 4].map((i) => { const s = new THREE.Mesh(GEO.ico1 ??= new THREE.IcosahedronGeometry(1, 1), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .25, depthWrite: false })); s.scale.setScalar(.06); MYTH.add(s); return s; });
MYTH.visible = false;

// ---------------------------------------------------------------- the hold (x 800, z -3000): rows of barrels on their sides, water, the hatch light
const HX = 800, HZ = -3000, HOLD = grp(WORLD, HX, 0, HZ);
roomB(HOLD, 9, 24, 4.6, { floor: new THREE.MeshStandardMaterial({ map: rep(plankTex, 2, 6), roughness: .9 }), wall: new THREE.MeshStandardMaterial({ map: rep(plankTex, 6, 2), roughness: .9, color: 0x8a7a6a }), ceil: new THREE.MeshStandardMaterial({ map: rep(plankTex, 2, 6), roughness: .9, color: 0x6a5a4a }) });
for (let z = -11; z <= 11; z += 1.6) { bx(9, .3, .3, 0x3a2614, 0, 4.4, z, HOLD); for (const s of [-1, 1]) bx(.3, 4.6, .3, 0x3a2614, s * 4.35, 2.3, z, HOLD); }
const BAR_P = []; for (const x of [-3.6, -2.55, -1.5, 1.5, 2.55, 3.6]) for (let z = -10.4; z <= 10.4; z += 1.2) for (const y of [.47, 1.4]) if (!(Math.abs(z) < 1.4 && Math.abs(x) < 2)) BAR_P.push([x, y, z]);
const barG = new THREE.CylinderGeometry(.47, .47, 1.12, 12); { const p = barG.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i), k = 1 + .1 * Math.cos(y / .56 * Math.PI / 2); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); } barG.computeVertexNormals(); }
const BARS = new THREE.InstancedMesh(barG, new THREE.MeshStandardMaterial({ color: 0x8a5a32, roughness: .7, flatShading: true }), BAR_P.length);
BAR_P.forEach(([x, y, z], i) => { Q.setFromEuler(new THREE.Euler(Math.PI / 2, 0, 0)); M4.compose(PP.set(x, y, z), Q, SC.set(1, 1, 1)); BARS.setMatrixAt(i, M4); }); BARS.castShadow = BARS.receiveShadow = true; HOLD.add(BARS);
const HOOPS = new THREE.InstancedMesh(new THREE.TorusGeometry(.5, .03, 4, 14), pm(0x2a2a2a), BAR_P.length * 2);
BAR_P.forEach(([x, y, z], i) => { for (const s of [-1, 1]) { Q.setFromEuler(new THREE.Euler(0, 0, 0)); M4.compose(PP.set(x, y, z + s * .34), Q, SC.set(1, 1, 1)); HOOPS.setMatrixAt(i * 2 + (s > 0 ? 1 : 0), M4); } }); HOLD.add(HOOPS);
const RED_P = BAR_P.filter(([x, y, z]) => y > 1 && x > 0 && z > -6 && z < 6).slice(0, 9);
const REDB = new THREE.InstancedMesh(barG, RED9, 9); RED_P.forEach(([x, y, z], i) => { Q.setFromEuler(new THREE.Euler(Math.PI / 2, 0, 0)); M4.compose(PP.set(x, y + .002, z), Q, SC.set(1.01, 1.01, 1.01)); REDB.setMatrixAt(i, M4); }); HOLD.add(REDB);
const HWATER = waterB(HOLD, 8.8, 23.8, 0, 1.35, 0, 0x2a3a3a, [3, 8]);
const LADDER = grp(HOLD, 0, 0, 0); for (const s of [-1, 1]) bx(.12, 4.6, .12, 0x6a4a2a, s * .45, 2.3, -.6, LADDER); for (let y = .4; y < 4.5; y += .45) bx(.9, .08, .1, 0x6a4a2a, 0, y, -.6, LADDER);
const SHAFT = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.9, 4.6, 16, 1, true), new THREE.MeshBasicMaterial({ color: 0xc8d4dc, transparent: true, opacity: .12, depthWrite: false, side: DS, blending: THREE.AdditiveBlending }));
SHAFT.position.set(0, 2.3, 0); HOLD.add(SHAFT); plane(2.2, 2.2, new THREE.MeshBasicMaterial({ color: 0xd8e4ec, fog: false }), 0, 4.58, 0, Math.PI / 2, 0, HOLD);

// ---------------------------------------------------------------- the Gibraltar court (x -400, z -3000): the bench, the witness box, a lectern, tall windows
const CX2 = -400, CZ2 = -3000, COURT = grp(WORLD, CX2, 0, CZ2);
roomB(COURT, 14, 12, 6.4, { floor: new THREE.MeshStandardMaterial({ map: rep(plankTex, 3, 3), roughness: .8, color: 0xc8b89a }), wall: pm(0xe6dcc6, { roughness: .9 }), ceil: pm(0xece4d2) });
bx(14, 1.2, .2, 0x5a3a22, 0, .6, -5.88, COURT); for (const s of [-1, 1]) bx(.2, 1.2, 12, 0x5a3a22, s * 6.88, .6, 0, COURT);
bx(7, .7, 3, 0x6a4426, 0, .35, -4.4, COURT); rb(6.4, 1.5, .5, .04, 0x5a3a22, 0, 1.45, -3.2, COURT); rb(6.8, .12, .9, .03, 0x4a2e18, 0, 2.24, -3.35, COURT);
rb(1.6, 3.2, .3, .05, 0x5a3a22, 0, 2.3, -5.75, COURT); rb(1.8, .5, .5, .1, 0x5a3a22, 0, 3.9, -5.7, COURT);
const WBOX = grp(COURT, 4.6, 0, -1.0); bx(2.2, .4, 2.2, 0x6a4426, 0, .2, 0, WBOX); for (const [x, z, w, d] of [[0, 1.05, 2.2, .14], [-1.05, 0, .14, 2.2], [1.05, 0, .14, 2.2]]) rb(w, 1.3, d, .03, 0x5a3a22, x, .85, z, WBOX);
const LECT = grp(COURT, -1.2, 0, 1.2); rb(.9, 1.3, .6, .04, 0x5a3a22, 0, .65, 0, LECT); const lt = bx(1.0, .08, .7, 0x4a2e18, 0, 1.36, 0, LECT); lt.rotation.x = -.25;
const CTAB = grp(COURT, 0, 0, -.3); rb(3.2, .12, 1.4, .03, 0x6a4426, 0, 1.0, 0, CTAB); for (const [x, z] of [[-1.4, -.55], [1.4, -.55], [-1.4, .55], [1.4, .55]]) bx(.12, 1.0, .12, 0x4a2e18, x, .5, z, CTAB);
const COINS = grp(CTAB, 1.0, 1.06, .1); for (let i = 0; i < 14; i++) cyl(.11, .11, .03, 0xd8b04a, (hash(i) - .5) * .5, (i % 5) * .03, (hash(i * 3) - .5) * .4, 12, COINS); COINS.visible = false;
for (let r = 0; r < 3; r++) { rb(9, .14, .7, .03, 0x5a3a22, -.5, .6, 3 + r * 1.2, COURT); rb(9, .8, .12, .03, 0x5a3a22, -.5, 1.0, 3.35 + r * 1.2, COURT); }
for (const z of [-3.5, 0, 3.5]) { plane(1.8, 3.6, new THREE.MeshBasicMaterial({ color: 0xe8f0f4, fog: false }), -6.98, 3.6, z, 0, Math.PI / 2, COURT); bx(.12, 3.8, .14, 0x8a7a64, -6.94, 3.6, z, COURT); bx(.12, .14, 1.9, 0x8a7a64, -6.94, 3.6, z, COURT); }
const BEAMS = [-3.5, 0, 3.5].map((z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(1.6, 9, 3.2), new THREE.MeshBasicMaterial({ color: 0xfff4dc, transparent: true, opacity: .07, depthWrite: false, blending: THREE.AdditiveBlending })); b.position.set(-3.2, 2.6, z + .4); b.rotation.z = -.75; COURT.add(b); return b; });

// ---------------------------------------------------------------- Conan Doyle's study (x -800, z -3000), 1884: a desk under a window, books, a fire
const SX = -800, SZ = -3000, STUDY = grp(WORLD, SX, 0, SZ);
roomB(STUDY, 7, 6, 3.2, { floor: new THREE.MeshStandardMaterial({ map: rep(plankTex, 2, 2), roughness: .8, color: 0x8a6a5a }), wall: pm(0x5a3a3a, { roughness: .9 }), ceil: pm(0x3a2a22) });
rb(2.4, .12, 1.2, .03, 0x4a2e18, 0, .95, -2.2, STUDY); for (const [x, z] of [[-1.05, -2.7], [1.05, -2.7], [-1.05, -1.7], [1.05, -1.7]]) bx(.12, .95, .12, 0x3a2414, x, .47, z, STUDY);
rb(.7, .5, .6, .08, 0x5a2a2a, 0, .45, -1.1, STUDY); rb(.7, .9, .14, .06, 0x5a2a2a, 0, 1.1, -.8, STUDY);
windowB(STUDY, 0, 1.95, -2.98, 0, 1.4, 1.2);
const BOOKS = grp(STUDY, -3.38, 0, -.6); bx(.5, 2.6, 2.4, 0x3a2414, 0, 1.3, 0, BOOKS); for (let r = 0; r < 4; r++) for (let i = 0; i < 9; i++) bx(.36, .45 + hash(r * 9 + i) * .15, .2, [0x6a2a2a, 0x2a4a3a, 0x3a3a6a, 0x8a6a3a][(r + i) % 4], .05, .4 + r * .6, -1.0 + i * .24, BOOKS);
const FIREP = grp(STUDY, 3.35, 0, -.6); rb(.6, 1.5, 1.8, .04, 0x6a6a6a, 0, .75, 0, FIREP); bx(.4, .8, 1.0, 0x0a0806, -.12, .45, 0, FIREP); const FFL = []; for (let i = 0; i < 6; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.12 + hash(i) * .08, .4 + hash(i * 3) * .3, 6), i % 3 ? flameM : flameM2); c.position.set(-.2, .25, (hash(i * 5) - .5) * .7); FIREP.add(c); FFL.push(c); }
const MAG = sheet(STUDY, .7, .95, "cornhill", .45, 1.02, -2.15, .15); const MANU = sheet(STUDY, .6, .8, "manuscript", -.35, 1.02, -2.0, -.08);
const SLAMP = lampB(STUDY, -.85, .95, -2.5);

// ---------------------------------------------------------------- the map desk (x 0, z -3000): the North Atlantic, the routes, theory cards
const DESK = deskB(WORLD, 0, -3000, 18, 11);
sheet(DESK, 14, 8.4, "atlmap", 0, .012, 0, 0);
const MAPW = 2048, MAPH = 1229, axz = (lon, lat) => [((lon + 76) / 76 - .5) * 14, ((48 - lat) / 18 - .5) * 8.4];    // 76 W to 0, 48 N to 30 N
const NYC = axz(-74, 40.6), SMA = axz(-25.1, 36.95), FOUND = axz(-17.25, 38.33), GIBP = axz(-5.35, 36.1), AZM = axz(-28, 38.6);
const R_MC = routeB(DESK, [NYC, axz(-60, 39.4), axz(-45, 38.2), AZM, SMA].map((p) => p), { c: 0x2a4a8a, w: .1 });
const R_DG = routeB(DESK, [axz(-74, 40.2), axz(-58, 41.2), axz(-40, 40.4), axz(-24, 38.9), FOUND, GIBP].map((p) => p), { c: 0xb83a2a, w: .08, dash: .3 });
const R_DRIFT = routeB(DESK, [SMA, axz(-22, 37.4), axz(-19.5, 37.9), FOUND], { c: 0xe88a20, w: .12 });
const R_GIB = routeB(DESK, [FOUND, axz(-12, 37.4), axz(-8.5, 36.5), GIBP], { c: 0x2a4a8a, w: .09 });
const RING = (c) => { const m = new THREE.Mesh(new THREE.RingGeometry(.42, .55, 40), new THREE.MeshBasicMaterial({ color: c, transparent: true })); m.rotation.x = -Math.PI / 2; DESK.add(m); m.visible = false; return m; };
const RING_LOG = RING(0x2a4a8a), RING_FOUND = RING(0xe8463c); RING_LOG.position.set(SMA[0], .04, SMA[1]); RING_FOUND.position.set(FOUND[0], .04, FOUND[1]);
const TOY_MC = toyShip(DESK, 0x1e2024), TOY_DG = toyShip(DESK, 0x2a4a3e); [TOY_MC, TOY_DG].forEach((s) => { s.scale.setScalar(.9); s.visible = false; });
const CARDS = [["card1", -4.6, .2, .08], ["card2", 0, -.3, -.05], ["card3", 4.6, .25, .06]].map(([k, x, z, r]) => sheet(DESK, 3.6, 2.6, k, x, .03, z, r, { cast: true }));
const XS = CARDS.slice(0, 2).map((c, i) => { const m = plane(2.6, 2.0, lateM("xmark", { transparent: true, depthWrite: false }), c.position.x, .05, c.position.z, -Math.PI / 2, 0, DESK); m.visible = false; return m; });
const NEWS = sheet(DESK, 4.4, 5.6, "news", 0, .02, 0, .05);

// ---------------------------------------------------------------- the 2006 test (x 1200, z -3000): a bench, a clear model hold with paper cubes, a wave of flame
const LX = 1200, LZ = -3000, LAB = grp(WORLD, LX, 0, LZ);
roomB(LAB, 12, 9, 4, { floor: pm(0x9aa0a8), wall: pm(0xe8ecee), ceil: pm(0xf0f2f4) });
rb(6, .14, 2.2, .03, 0x2a2e34, 0, 1.0, -1.2, LAB); rb(5.8, .9, 2.0, .04, 0x6a7a8a, 0, .45, -1.2, LAB);
const GLASS = new THREE.Mesh(new THREE.BoxGeometry(4.2, 1.1, 1.3), new THREE.MeshStandardMaterial({ color: 0xc8e0f0, transparent: true, opacity: .16, roughness: .05, depthWrite: false })); GLASS.position.set(0, 1.62, -1.2); LAB.add(GLASS);
const gedge = new THREE.LineSegments(new THREE.EdgesGeometry(GLASS.geometry), new THREE.LineBasicMaterial({ color: 0x9ab0c0 })); GLASS.add(gedge);
const CUBES = []; for (let i = 0; i < 12; i++) { const c = rb(.26, .26, .26, .02, 0xf4f2ea, -1.7 + (i % 6) * .68, 1.2, -1.45 + Math.floor(i / 6) * .5, LAB); CUBES.push(c); }
const WAVE = grp(LAB, 0, 1.62, -1.2); { const a = new THREE.Mesh(new THREE.PlaneGeometry(.6, 1.0), new THREE.MeshBasicMaterial({ color: 0x4a8aff, transparent: true, opacity: .75, depthWrite: false, blending: THREE.AdditiveBlending, side: DS }));
  a.rotation.y = Math.PI / 2; WAVE.add(a); for (let i = 0; i < 5; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.12, .45, 6), i % 2 ? flameM : flameM2); c.position.set(-.1, -.1 + hash(i) * .5, -.5 + i * .25); c.rotation.z = -Math.PI / 2; WAVE.add(c); } WAVE.visible = false; }
cyl(.05, .05, 2.6, 0xd8b04a, 2.4, 1.1, -1.2, 8, LAB).rotation.z = Math.PI / 2; rb(.6, .5, .4, .05, 0x3a3a3a, 3.6, 1.32, -1.5, LAB);
rb(1.6, 2.4, .06, .02, 0xd8e8f0, -2.8, 1.2, .4, LAB).material = new THREE.MeshStandardMaterial({ color: 0xd8e8f0, transparent: true, opacity: .2 });

// ---------------------------------------------------------------- Gibraltar, the Haiti reef, the telescope mask
const ROCK = (() => {
  const s = new THREE.Shape(densify([[-70, 0], [-58, 120], [-50, 140], [-30, 128], [-5, 110], [20, 80], [50, 45], [75, 12], [80, 0]], 10).map(([a, b]) => new THREE.Vector2(a, b)));
  const g = new THREE.ExtrudeGeometry(s, { depth: 60, steps: 3, bevelEnabled: true, bevelThickness: 12, bevelSize: 10, bevelSegments: 2 }); g.translate(0, 0, -30);
  { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) + (hash(i * .37) - .5) * 4); p.setY(i, y + (y > 5 ? (hash(i * .91) - .5) * 5 : 0)); } g.computeVertexNormals(); }
  tone3(g, [70, 10], [0x8a9a7a, 0x9a9488, 0x7a7468]);
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, flatShading: true })); m.castShadow = true; WORLD.add(m); m.visible = false;
  return m;
})();
const GTOWN = grp(WORLD); for (let i = 0; i < 26; i++) bx(5 + hash(i) * 4, 4 + hash(i * 3) * 6, 5, [0xf0e8d8, 0xe8d8c0, 0xf4f0e6][i % 3], -60 + i * 4.6, 2.5, hash(i * 7) * 10, GTOWN, false); GTOWN.visible = false;
const REEF = grp(WORLD); { const isl = new THREE.Mesh(new THREE.SphereGeometry(30, 18, 8, 0, 6.3, 0, 1.2), fm(0xe8d8a8)); isl.scale.set(1, .16, .7); isl.position.set(0, -2, 0); REEF.add(isl);
  const gr = new THREE.Mesh(new THREE.SphereGeometry(22, 16, 6, 0, 6.3, 0, 1.0), fm(0x4a8a4a)); gr.scale.set(1, .22, .6); gr.position.set(-2, -1.2, -2); REEF.add(gr);
  for (let i = 0; i < 9; i++) { const x = -16 + i * 4 + hash(i) * 2, z = -4 + hash(i * 3) * 6; const tr = grp(REEF, x, 2.5, z); rod([0, 0, 0], [1.0, 9, 0], .3, 0x8a6a4a, tr, true); for (let k = 0; k < 6; k++) { const l = bx(4.2, .14, .9, 0x3a8a3a, 1 + Math.cos(k) * 1.6, 9.2, Math.sin(k) * 1.6, tr); l.rotation.y = k; l.rotation.z = -.35; } } }
const RROCK = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), fm(0x7a6a5a), 40); for (let i = 0; i < 40; i++) { const a = i / 40 * 6.28, r = 9 + hash(i) * 5; M4.compose(PP.set(Math.cos(a) * r * 1.6, -.3, 60 + Math.sin(a) * r), Q.set(0, 0, 0, 1), SC.set(1 + hash(i * 3) * 1.5, .6 + hash(i * 5) * .7, 1 + hash(i * 7))); RROCK.setMatrixAt(i, M4); } REEF.add(RROCK);
const FOAM = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshBasicMaterial({ color: 0xf4f8fa, transparent: true, opacity: .8 }), 30); REEF.add(FOAM);
REEF.visible = false;
const MASK = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, depthWrite: false, fog: false })); LATE.push([MASK.material, "scopemask"]); MASK.renderOrder = 999; MASK.frustumCulled = false; scene.add(MASK); MASK.visible = false;
function scopeMask() { MASK.visible = true; camera.getWorldDirection(PV); const d = NEAR * 4; MASK.position.copy(camera.position).addScaledVector(PV, d); MASK.quaternion.copy(camera.quaternion); const h = 2 * d * Math.tan(camera.fov * D2R / 2); MASK.scale.set(h * W / H * 1.02, h * 1.02, 1); }
const SETS = [QUAY, CAB, HOLD, COURT, STUDY, DESK, LAB, SKYG];
const use = (...g) => g.forEach((s) => (s.visible = true));

// ---------------------------------------------------------------- the canvas textures (made after the fonts load)
function TEXTURES(T) {
  const SERIF = (s) => `${s}px ISerif, serif`, TYPE = (s) => `700 ${s}px JBMono, monospace`, HAND = (s) => `italic ${s}px ISerif, serif`;
  const board = (name, l1, l2) => pix(1024, 176, (g, w, h) => { g.fillStyle = "#1a1612"; g.fillRect(0, 0, w, h); g.strokeStyle = "#c8a040"; g.lineWidth = 6; g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#e8c860"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = SERIF(92); g.fillText(l1, w / 2, l2 ? 70 : h / 2 + 4); if (l2) { g.font = SERIF(40); g.fillText(l2, w / 2, 136); } });
  T.mcname = board("mc", "MARY CELESTE", "NEW YORK"); T.dgname = board("dg", "DEI GRATIA", "");
  T.usflag = pix(256, 160, (g, w, h) => { for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? "#f4f2ec" : "#b8262a"; g.fillRect(0, i * h / 13, w, h / 13 + 1); } g.fillStyle = "#2a3a6a"; g.fillRect(0, 0, w * .42, h * 7 / 13); g.fillStyle = "#f4f2ec"; for (let i = 0; i < 30; i++) g.fillRect(8 + (i % 6) * 17, 6 + Math.floor(i / 6) * 16, 4, 4); });
  T.redflag = pix(256, 160, (g, w, h) => { g.fillStyle = "#b8262a"; g.fillRect(0, 0, w, h); g.fillStyle = "#24305a"; g.fillRect(0, 0, w * .45, h * .5); g.fillStyle = "#f4f2ec"; g.fillRect(w * .19, 0, w * .07, h * .5); g.fillRect(0, h * .21, w * .45, h * .08); });
  T.logslate = pix(720, 500, (g, w, h) => { g.fillStyle = "#6a4a2a"; g.fillRect(0, 0, w, h); g.fillStyle = "#2a2e30"; g.fillRect(26, 26, w - 52, h - 52);
    g.fillStyle = "rgba(240,240,232,.88)"; g.font = HAND(46); g.fillText("Monday, Nov. 25th", 60, 110); g.font = HAND(40); g.fillText("At 8, Eastern Pt. bore", 60, 200); g.fillText("S.S.W., 6 miles distant.", 60, 260);
    g.strokeStyle = "rgba(240,240,232,.3)"; g.lineWidth = 3; for (let k = 0; k < 6; k++) { g.beginPath(); g.moveTo(60 + k * 90, 330 + hash(k) * 60); g.lineTo(130 + k * 90, 350 + hash(k * 3) * 50); g.stroke(); } });
  T.logbook = paperTex("logbook", 900, 600, (g, w, h) => { g.strokeStyle = "rgba(60,90,140,.35)"; g.lineWidth = 2; for (let y = 120; y < h; y += 44) { g.beginPath(); g.moveTo(20, y); g.lineTo(w - 20, y); g.stroke(); } g.fillStyle = "#8a1a14"; g.fillRect(w / 2 - 2, 0, 4, h);
    g.fillStyle = "#1c1a24"; g.font = SERIF(40); g.fillText("Log of the Mary Celeste", 40, 76); g.font = HAND(28); ["Nov. 23  Fresh breeze, all well", "Nov. 24  Wind NE, steady", "Nov. 25  8 AM  Santa Maria in sight"].forEach((s, i) => g.fillText(s, 40, 150 + i * 44));
    g.fillStyle = "rgba(28,26,36,.25)"; for (let y = 150; y < h - 40; y += 44) g.fillRect(w / 2 + 30, y - 18, 300 + hash(y) * 80, 6); }, { bg: "#efe6d0" });
  T.cornhill = paperTex("cornhill", 560, 760, (g, w, h) => { g.fillStyle = "#c86a3a"; g.fillRect(0, 0, w, h); g.strokeStyle = "#2a1a10"; g.lineWidth = 6; g.strokeRect(24, 24, w - 48, h - 48);
    g.fillStyle = "#1c1410"; g.textAlign = "center"; g.font = SERIF(44); g.fillText("THE", w / 2, 120); g.font = SERIF(72); g.fillText("CORNHILL", w / 2, 200); g.font = SERIF(54); g.fillText("MAGAZINE", w / 2, 262);
    g.font = SERIF(30); g.fillText("JANUARY, 1884", w / 2, 330); g.fillRect(90, 360, w - 180, 3); g.font = SERIF(32); g.fillText("J. Habakuk Jephson's", w / 2, 440); g.fillText("Statement", w / 2, 482);
    g.beginPath(); g.arc(w / 2, 600, 60, 0, 7); g.stroke(); }, { bg: "#c86a3a" });
  T.manuscript = paperTex("manuscript", 480, 640, (g, w, h) => { g.strokeStyle = "rgba(60,90,140,.3)"; g.lineWidth = 2; for (let y = 90; y < h; y += 38) { g.beginPath(); g.moveTo(16, y); g.lineTo(w - 16, y); g.stroke(); }
    g.fillStyle = "#1c1a24"; g.font = HAND(34); g.fillText("the Marie Celeste", 40, 80); g.fillStyle = "rgba(28,26,36,.6)"; for (let y = 125; y < h - 30; y += 38) for (let x = 30; x < w - 60; x += 40 + hash(x + y) * 40) g.fillRect(x, y - 10, 24 + hash(x * y) * 30, 4); });
  T.card1 = paperTex("card1", 720, 520, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = FONT(800, 96); g.fillText("PIRATES?", w / 2, 230); g.font = SERIF(46); g.fillText("Nothing was taken", w / 2, 330); });
  T.card2 = paperTex("card2", 720, 520, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = FONT(800, 96); g.fillText("MUTINY?", w / 2, 230); g.font = SERIF(46); g.fillText("No sign of a fight", w / 2, 330); });
  T.card3 = paperTex("card3", 720, 520, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = FONT(800, 88); g.fillText("THE CARGO?", w / 2, 230); g.font = SERIF(46); g.fillText("1,701 barrels of alcohol", w / 2, 330); });
  T.xmark = pix(512, 400, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = "rgba(200,30,24,.92)"; g.lineCap = "round"; g.lineWidth = 46; g.beginPath(); g.moveTo(70, 60); g.lineTo(w - 70, h - 60); g.moveTo(w - 70, 60); g.lineTo(70, h - 60); g.stroke(); });
  T.news = paperTex("news", 720, 920, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(70); g.fillText("THE EVENING GAZETTE", w / 2, 100); g.fillRect(40, 124, w - 80, 4); g.font = FONT(800, 70); g.fillText("THE GHOST", w / 2, 240); g.fillText("SHIP", w / 2, 320); });
  T.scopemask = pix(Math.round(W / 2), Math.round(H / 2), (g, w, h) => { g.fillStyle = "#000"; g.fillRect(0, 0, w, h); const r = Math.min(w, h) * .44;
    const gr = g.createRadialGradient(w / 2, h / 2, r * .82, w / 2, h / 2, r); gr.addColorStop(0, "rgba(0,0,0,1)"); gr.addColorStop(1, "rgba(0,0,0,0)");
    g.globalCompositeOperation = "destination-out"; g.fillStyle = gr; g.beginPath(); g.arc(w / 2, h / 2, r, 0, 7); g.fill(); g.globalCompositeOperation = "source-over";
    g.strokeStyle = "rgba(120,96,48,.7)"; g.lineWidth = 6; g.beginPath(); g.arc(w / 2, h / 2, r * 1.01, 0, 7); g.stroke(); });
  // ---- the North Atlantic, 76 W to 0, 48 N to 30 N (one degree of longitude drawn the same size as one of latitude)
  T.atlmap = paperTex("atlmap", MAPW, MAPH, (g, w, h) => {
    const X = (lon) => (lon + 76) / 76 * w, Y = (lat) => (48 - lat) / 18 * h;
    g.fillStyle = "#a8cfd8"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(40,70,90,.18)"; g.lineWidth = 2; for (let lo = -75; lo <= 0; lo += 5) { g.beginPath(); g.moveTo(X(lo), 0); g.lineTo(X(lo), h); g.stroke(); } for (let la = 30; la <= 48; la += 5) { g.beginPath(); g.moveTo(0, Y(la)); g.lineTo(w, Y(la)); g.stroke(); }
    g.fillStyle = "#e6d8b0"; g.strokeStyle = "#6a5030"; g.lineWidth = 4; g.lineJoin = "round";
    const poly = (P) => { g.beginPath(); P.forEach(([lo, la], i) => (i ? g.lineTo(X(lo), Y(la)) : g.moveTo(X(lo), Y(la)))); g.closePath(); g.fill(); g.stroke(); };
    poly([[-76, 48], [-64.5, 48], [-61, 46.9], [-63.5, 44.6], [-65.8, 43.6], [-67, 44.6], [-70, 43.6], [-70.6, 42.6], [-70, 41.8], [-71, 41.5], [-72, 41.1], [-73.9, 40.6], [-74.0, 39.6], [-75, 38.8], [-75.5, 38], [-76, 37]]);
    poly([[-59.4, 48], [-59.3, 47.6], [-56, 47.6], [-55.4, 46.9], [-53.6, 46.6], [-52.6, 47.5], [-52.8, 48]]);
    poly([[0, 48], [-4.8, 48], [-4.6, 47.8], [-2, 47.3], [-1.2, 46.2], [-1.5, 43.4], [-8, 43.7], [-9.3, 43.0], [-8.9, 42], [-8.7, 41], [-9.4, 39.4], [-9.5, 38.7], [-8.8, 38], [-8.9, 37], [-7.4, 37.2], [-6.3, 36.5], [-5.6, 36.0], [-5.35, 36.15], [-4.5, 36.7], [-2, 36.8], [-.5, 38.3], [0, 38.7]]);
    poly([[0, 35.8], [-2, 35.1], [-5.3, 35.9], [-5.9, 35.8], [-6.4, 34.6], [-7.6, 33.6], [-9.6, 30.4], [-9.8, 30], [0, 30]]);
    for (const [lo, la, r] of [[-25.1, 36.95, 7], [-25.5, 37.8, 12], [-27.2, 38.7, 9], [-28.4, 38.5, 7], [-28.1, 38.65, 8], [-28, 39.05, 6], [-31.2, 39.45, 7], [-31.1, 39.7, 5], [-16.9, 32.7, 9]]) { g.beginPath(); g.ellipse(X(lo), Y(la), r * 1.6, r, 0, 0, 7); g.fill(); g.stroke(); }
    g.fillStyle = "#1c1a18"; g.textAlign = "center"; const lab = (s, lo, la, sz = 34) => { g.font = FONT(800, sz); g.fillText(s, X(lo), Y(la)); };
    lab("NEW YORK", -70.5, 39.1, 40); lab("AZORES", -28.2, 40.6, 40); lab("SANTA MARIA", -25.1, 36.1, 26); lab("GIBRALTAR", -5.4, 34.9, 30); lab("PORTUGAL", -7.6, 40.2, 30); lab("SPAIN", -4.4, 41.2, 34); lab("MOROCCO", -5.6, 32.2, 30); lab("MADEIRA", -16.9, 31.6, 24);
    g.fillStyle = "#2a5a6a"; g.font = FONT(800, 76); g.fillText("ATLANTIC OCEAN", X(-45), Y(33.5)); g.fillStyle = "#8a1a14"; g.font = FONT(800, 30); g.fillText("TO GENOA", X(-3.2), Y(37.6)); g.beginPath(); g.moveTo(X(-1.4), Y(37.4)); g.lineTo(X(-.4), Y(37.6)); g.lineTo(X(-1.4), Y(37.8)); g.fill();
    g.fillStyle = "rgba(239,231,212,.92)"; g.fillRect(w - 560, h - 170, 520, 130); g.strokeStyle = "#1c1a18"; g.lineWidth = 4; g.strokeRect(w - 560, h - 170, 520, 130); g.fillStyle = "#1c1a18"; g.font = SERIF(56); g.fillText("North Atlantic, 1872", w - 300, h - 88);
  });
}

// ---------------------------------------------------------------- looks
Object.assign(LOOKS, {
  atl: { fog: [0x9aa6ae, 110, 640], sky: [0x5a6a7a, 0x9aa8b2, 0xaab4ba], hemi: [0xdce4ea, 0x3a4a52, 1.2], sun: [0xf0ece4, 1.6, [-.4, .6, .5]], g: { uSat: .86, uCool: .06, uVig: .32, uGrain: .035 }, bloom: .3 },
  atlRough: { fog: [0x7a8690, 70, 420], sky: [0x3a4652, 0x7a8690, 0x8a949c], hemi: [0xc8d0d8, 0x2a3a42, 1.15], sun: [0xe0e4e8, 1.2, [-.3, .7, .4]], g: { uSat: .8, uCool: .1, uVig: .38, uGrain: .04 }, bloom: .3 },
  gib: { fog: [0xc8d8e4, 200, 1100], sky: [0x3a7ac8, 0xa8cbe6, 0xd0e0ea], hemi: [0xf0f4ff, 0x4a6a6a, 1.15], sun: [0xfff2dc, 2.4, [-.5, .65, .4]], g: { uSat: 1.02, uVig: .24, uGrain: .025 }, bloom: .3 },
  isDusk: { fog: [0xb88a7c, 100, 620], sky: [0x23305c, 0xe8946a, 0xa87a74], hemi: [0xf0c0a8, 0x2a2838, 1.0], sun: [0xff9a5a, 1.7, [-.92, .16, .25]], g: { uSat: 1.0, uWarm: .08, uVig: .38, uGrain: .03 }, bloom: .48, bth: .7 },
  ghost: { fog: [0x1a2a2e, 30, 260], sky: [0x04080a, 0x14221f, 0x1a2a2e], hemi: [0x8aa8b8, 0x0a1010, 1.15], sun: [0xb8d0e0, 1.1, [.4, .7, -.4]], g: { uSat: .7, uCool: .16, uVig: .52, uGrain: .05, uCon: .06 }, bloom: .6, bth: .6 },
  tropic: { fog: [0xc8e4ee, 170, 820], sky: [0x2a7ad0, 0x9ad0ee, 0xd0e8f0], hemi: [0xf0f8ff, 0x5a7a60, 1.15], sun: [0xfff4dc, 2.6, [-.3, .85, .35]], g: { uSat: 1.08, uVig: .22, uGrain: .025 }, bloom: .28 },
  quay: { fog: [0xb8bcc4, 70, 460], sky: [0x6a7a8c, 0xb4bcc4, 0xc4c8cc], hemi: [0xe0e4ea, 0x5a5850, 1.3], sun: [0xf4ece0, 1.6, [.5, .6, .45]], g: { uSat: .88, uCool: .04, uVig: .3, uGrain: .035 }, bloom: .3 },
  genoa: { fog: [0xe0c8a8, 80, 520], sky: [0x5a86c0, 0xe8c8a0, 0xe8d0b0], hemi: [0xfff0dc, 0x6a5a48, 1.25], sun: [0xffd8a0, 2.2, [-.6, .45, .5]], g: { uSat: 1.04, uWarm: .1, uVig: .3, uGrain: .03 }, bloom: .35 },
  cabin: { fog: [0x1a1410, 14, 40], sky: null, hemi: [0xffe8cc, 0x4a3a2a, .8], sun: [0xd8e4f0, .6, [-.2, .5, -.9]], g: { uSat: .92, uWarm: .08, uVig: .42, uGrain: .04 }, bloom: .45, bth: .7 },
  hold: { fog: [0x0e0c0a, 8, 34], sky: null, hemi: [0x8a7a6a, 0x140e0a, .45], sun: [0xc8d8e8, .25, [0, 1, 0]], g: { uSat: .85, uVig: .55, uGrain: .05, uCon: .06 }, bloom: .5, bth: .6 },
  court: { fog: [0xe8e0d0, 20, 80], sky: null, hemi: [0xfff4e4, 0x6a5a4a, 1.25], sun: [0xfff0d8, 1.4, [-.8, .55, .2]], g: { uSat: .94, uWarm: .04, uVig: .3, uGrain: .03 }, bloom: .35 },
  study: { fog: [0x140e0a, 12, 40], sky: null, hemi: [0xffd8b0, 0x2a1a14, .6], sun: [0x8a9ab8, .3, [0, .5, -1]], g: { uSat: .95, uWarm: .12, uVig: .45, uGrain: .04 }, bloom: .5, bth: .65 },
  desk: { fog: [0x0a0806, 14, 60], sky: null, hemi: [0x8a7058, 0x140e0a, .5], sun: [0xffe0b8, .9, [-.3, 1, .4]], g: { uSat: .9, uWarm: .14, uVig: .5, uGrain: .04 }, bloom: .4 },
  lab: { fog: [0xdce4ea, 30, 90], sky: null, hemi: [0xf4f8ff, 0x6a7078, 1.3], sun: [0xffffff, 1.2, [.3, .8, .5]], g: { uSat: .95, uCool: .05, uVig: .28, uGrain: .025 }, bloom: .4 },
  legend: { fog: [0x1a1a12, 14, 40], sky: null, hemi: [0xd8e0b8, 0x2a2a1a, .85], sun: [0xc8d8b0, .6, [-.2, .5, -.9]], g: { uSat: .55, uSepia: .35, uVig: .55, uGrain: .06, uCon: .05 }, bloom: .55, bth: .6 },
});
const SEA_C = { atl: 0x2a4a5a, atlRough: 0x24404e, gib: 0x2a6a8c, isDusk: 0x3a4664, ghost: 0x0c1a1e, tropic: 0x2aa0b0, quay: 0x3a4a50, genoa: 0x2a6a7c };
const lk = (k, o) => look({ ...LOOKS[k], ...o });

// ---------------------------------------------------------------- per-shot reset and helpers
const CHRONO = grp(WORLD); rb(.42, .3, .36, .03, 0x6a4426, 0, 0, 0, CHRONO); bx(.3, .02, .24, 0xd8b04a, 0, .16, 0, CHRONO); CHRONO.visible = false;
function RESET() {
  baseReset();
  SETS.forEach((s) => (s.visible = false)); SHIPS.forEach((S) => (S.g.visible = false)); BOAT.g.visible = false; BOAT.rope.visible = false;
  SEA_W.visible = false; CL_SETS.forEach((c) => (c.visible = false)); CITY.visible = ROCK.visible = GTOWN.visible = REEF.visible = MASK.visible = MYTH.visible = false;
  [BIBLE, LANT, SCOPE, PEN, SWORD, CHRONO].forEach((o) => (o.visible = false)); WAVE.visible = false; COINS.visible = false; REDB.visible = false; RED9.emissiveIntensity = 0;
  [R_MC, R_DG, R_DRIFT, R_GIB].forEach((r) => r.show(0)); [RING_LOG, RING_FOUND, TOY_MC, TOY_DG, NEWS, ...XS].forEach((o) => (o.visible = false)); CARDS.forEach((c) => (c.visible = false));
  NAV.visible = true; DUST.forEach((m) => (m.visible = false)); HWATER.visible = true; brickM.color.set(0xffffff); swing(CDOOR, 0);
  moonG.visible = false; SHADOW_EXT = 14; grade.uniforms.uFlash.value = 0; skyU.uGlow.value = 0; HB.visible = false; HOOK.visible = false; QB9.forEach((b) => (b.material = QBM)); ROLL.visible = false; GANG.visible = false;
}
function clouds(k) { if (k === "atl" || k === "gib" || k === "tropic" || k === "quay" || k === "genoa") CL_DAY.visible = true; if (k === "atl" || k === "atlRough") CL_GREY.visible = true;
  if (k === "isDusk") { CL_DUSK.visible = true; sunGlow([-.92, .1, .25], 0xffa060, 1.2); } if (k === "ghost") skyU.uStars.value = .35; }
function seaSet(k, o = {}) { use(SKYG); o.look ? look(o.look) : look(k); clouds(k); SHADOW_EXT = o.shadow ?? 60; seaOn(o.c ?? SEA_C[k], o.amp ?? .7, o.ax, o.az, { foam: o.foam ?? (k === "ghost" ? .15 : .45) }); }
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
const cab = (x, y, z) => [CBX + x, y, CBZ + z], hold = (x, y, z) => [HX + x, y, HZ + z], crt = (x, y, z) => [CX2 + x, y, CZ2 + z], stu = (x, y, z) => [SX + x, y, SZ + z], lab = (x, y, z) => [LX + x, y, LZ + z], dsk = (x, y, z) => [x, y, -3000 + z];
function cabinSet(k = "cabin", o = {}) { use(CAB); look(k); SHADOW_EXT = 8; HLAMP.rotation.z = Math.sin(NOW * .9) * .12; HLAMP.rotation.x = Math.sin(NOW * .7 + 1) * .06;
  const lp = cab(Math.sin(HLAMP.rotation.z) * -.88, 2.1, .2); pl(PL[0], ...lp, (o.lamp ?? 1) * 5 * flick(NOW, 3, .15), 0xffb860, 9); }
const sway = (t, a = 1) => [Math.sin(t * .8) * .15 * a, Math.sin(t * 1.1 + 1) * .1 * a, 0];
const add3 = (a, b) => a.map((v, i) => v + b[i]);
function crewOnDeck(S, t, n = 7, o = {}) {              // the Mary Celeste's crew at their places (for the voyage)
  const P = o.p ?? [[2.2, 11.2, Math.PI], [-1.8, 7.2, .4], [1.6, 4.4, -.6], [-2.2, .2, 1.5], [2.4, -1.4, -1.2], [-1.2, -4.6, .2], [.4, -13.6, Math.PI]];
  CREW.slice(0, n).forEach((F, i) => { showB(F, true); onDeck(F, S, P[i][0], P[i][1], P[i][2], t, { a: i === 6 ? [[.9, .1], [.9, .1]] : undefined }); faceB(F, { e: "open", m: o.m ?? "smile" }); });
}

// ---------------------------------------------------------------- the shots
const SHOTS = {
  // ---- cold open, 4 December 1872: the Dei Gratia's bow, the wheel nobody holds, boarding, the empty cabin
  o_spot(u, d, t) {
    seaSet("atl", { ax: 0, az: 60 }); poseShip(DG, 0, 0, 0, t); const yaw = .5 + Math.sin(t * .35) * .35;
    poseShip(MC, 34, 190, yaw, t + 2, { sail: 1, torn: true, half: true, rock: 1.3 });
    showB(DGM[0], true); onDeck(DGM[0], DG, .6, 14.0, .25, t, { a: [[2.7, .25], [.2, .08]], hy: -.25 }); faceB(DGM[0], { e: "wide", b: "worry", m: "o" });
    showB(DGM[1], true); onDeck(DGM[1], DG, -1.0, 12.6, .5, t, { hy: .45 }); faceB(DGM[1], { e: "open", b: "worry", m: "flat" });
    showB(MOREH, true); onDeck(MOREH, DG, .9, 12.2, -.2, t, { hy: -.6, hp: -.05 }); faceB(MOREH, { e: "open", b: "worry", m: "flat" });
    const k = sm(clamp(u / d)); setCam(SW(DG, ...mix3([5.4, 5.2, 18.6], [4.6, 5.0, 19.4], k)), SW(DG, ...mix3([-1.2, 3.6, 8.0], [0, 3.8, 9.0], k)), F2(48, 64), t, .015);
    keyOn(MOREH, 1.3, 0xf4f0e8, 1.6, .3, 0); keyOn(DGM[0], 1.0, 0xf4f0e8, 1.6, .3, 0, PL[1]);
  },
  o_wheel(u, d, t) {
    seaSet("atl", { ax: 0, az: 0 }); poseShip(MC, 0, 0, 0, t, { sail: 1, torn: true, half: true, rock: 1.4, spin: Math.sin(t * .8) * .7 + Math.sin(t * 2.1) * .12, door: .6 });
    const k = sm(clamp(u / d)); setCam(SW(MC, ...mix3([2.6, 4.9, -17.2], [1.5, 4.5, -15.4], k)), SW(MC, ...mix3([0, 3.8, -11.4], [0, 3.9, -7.5], k)), F2(40, 58), t, .01);
  },
  o_board(u, d, t) {
    seaSet("atl", { ax: 0, az: 0 }); poseShip(MC, 0, 0, 0, t, { sail: 1, torn: true, half: true, door: .5 });
    poseBoat(5.6, -1.2, 0, t, { row: 0, oars: false }); showB(DGM[1], true); inBoat(DGM[1], 0, -.8, -Math.PI / 2, t, { seat: true, a: [[1.1, .2], [1.1, .2]] }); faceB(DGM[1], { e: "open", b: "worry", m: "flat" });
    const k = sm(clamp(u / (d * .6))); showB(DEVEAU, true); onDeck(DEVEAU, MC, lerp(2.6, 1.7, k), lerp(-.9, -.4, k), -.75, t, { y: SW(MC, 0, DECK_Y + .03 + (1 - k) * .55, 0)[1], hy: Math.sin(t * .9) * .4 * k }); faceB(DEVEAU, { e: "open", b: "worry", m: "flat" });
    const kc = sm(clamp(u / d)); setCam(SW(MC, ...mix3([-1.6, 4.9, 4.4], [-1.2, 4.7, 3.8], kc)), SW(MC, 2.0, 3.7, -1.0), F2(42, 60), t, .01);
    keyOn(DEVEAU, 1.4, 0xf4f0e8, 1.8, .3, 0);
  },
  o_cabin(u, d, t) {
    cabinSet("cabin", { lamp: 0 }); swing(CDOOR, .85);
    showB(DEVEAU, true); standB(DEVEAU, CBX + 2.3, CBZ + 2.4, Math.PI + .55, t, { a: [[.2, .1], [1.25, .15]], hy: Math.sin(t * .6) * .35 }); faceB(DEVEAU, { e: "wide", b: "worry", m: "o" });
    holdIn(DEVEAU, LANT, { arm: 1, y: -.78, z: .25 }); LANT.rotation.set(0, 0, 0); const lp = LANT.localToWorld(PV.set(0, -.42, 0)).toArray(); pl(PL[1], ...lp, 5 * flick(t, 5, .2), 0xffb860, 10);
    dolly([cab(F2(-.6, -.2), 1.75, -1.9), cab(1.9, 1.6, 2.2), F2(46, 64)], [cab(F2(-.2, .1), 1.7, -1.4), cab(2.0, 1.65, 2.3), F2(42, 60)], u, d, t, .006);
    keyOn(DEVEAU, 1.2, 0xffd8a8, 1.4, .3, 0);
  },
  title(u, d, t) {
    seaSet("isDusk", { ax: 0, az: 0, shadow: 80 }); poseShip(MC, 0, 0, .5 + u * .02, t, { sail: 1, torn: true, half: true });
    const a = lerp(-.4, .15, sm(clamp(u / d))); setCam([Math.sin(a) * 78, 30 - u * .4, Math.cos(a) * 78], [0, 9, 0], F2(36, 56), t, .01);
  },
  // ---- 01 the voyage: the New York pier, the barrels, Briggs, his family, the departure, the routes
  quay(u, d, t) {
    use(QUAY, SKYG); look("quay"); clouds("quay"); SHADOW_EXT = 40; seaOn(SEA_C.quay, .22, QX, 30, { foam: .2 });
    poseShip(MC, QX, -.1, Math.PI / 2, t, { sail: 0, rock: .3 }); GANG.visible = true; GANG.position.set(3, 2.7, -5.0); GANG.rotation.set(-.27, 0, 0); GANG.scale.set(1, 1, .5);
    const L = 2 + 3 * (.5 + .5 * Math.sin(t * .5)); HOOK.visible = HB.visible = true; rodTo(HOOK, [0, 9, 7.5], [0, 9 - L, 7.5]); HB.position.set(0, 9 - L - .6, 7.5);
    DOCK.forEach((F, i) => { showB(F, true); const k = ((u / d) * .6 + i * .33) % 1; walkTo(F, [[QX - 18 + i * 3, -9 - i * 1.5], [QX + 1, -8 - i * .5]], k, t, { amp: .4, y: 2.25 }); faceB(F, { e: "open", m: "smile" }); F.arm[0].rotation.x = -1.1; F.arm[1].rotation.x = -1.1; });
    crewOnDeck(MC, t, 3); showB(BRIGGS, true); onDeck(BRIGGS, MC, 1.2, -6.4, Math.PI / 2, t); faceB(BRIGGS, { e: "open", m: "smile" });
    dolly([[QX + 26, 15, 34], [QX - 2, 4, -8], F2(38, 56)], [[QX + 20, 12, 28], [QX - 1, 4, -8], F2(36, 54)], u, d, t);
  },
  barrels(u, d, t) {
    use(QUAY, SKYG); look("quay"); clouds("quay"); SHADOW_EXT = 16; seaOn(SEA_C.quay, .22, QX, 30, { foam: .2 }); poseShip(MC, QX, -.1, Math.PI / 2, t, { sail: 0, rock: .3 });
    const k = clamp(u / d), bxp = lerp(-11, -5.5, k); ROLL.visible = true; ROLL.position.set(bxp, 2.73, -9.2); ROLL.rotation.set(Math.PI / 2, 0, 0); ROLL.rotateOnWorldAxis(new THREE.Vector3(0, 0, 1), -bxp / .48);
    showB(DOCK[0], true); walkTo(DOCK[0], [[QX + bxp - 1.1, -9.2], [QX + bxp - 1.0, -9.2]], .5, t, { amp: .35, ry: Math.PI / 2, y: 2.25 }); DOCK[0].torso.rotation.x = .35; DOCK[0].arm[0].rotation.x = -1.5; DOCK[0].arm[1].rotation.x = -1.5; faceB(DOCK[0], { e: "open", m: "smile" });
    showB(DOCK[1], true); standB(DOCK[1], QX - 9.6, -13.2, .6, t, { y: 2.25, a: [[2.2 + Math.sin(t * 2) * .2, .2], [2.2, .2]] }); faceB(DOCK[1], { e: "open", m: "grin" });
    frame([QX - 4.2 + u * .1, 4.4, -3.0], [QX - 9.5, 2.8, -12.4], F2(42, 58), t, .006, F2(-.28, 0), .05);
    keyOn(DOCK[0], 1.0, 0xf4f0e8, 2.0, .3, 0);
  },
  briggs(u, d, t) {
    use(QUAY, SKYG); look("quay"); clouds("quay"); SHADOW_EXT = 14; seaOn(SEA_C.quay, .22, QX, 30, { foam: .2 }); poseShip(MC, QX, -.1, Math.PI / 2, t, { sail: 0, rock: .3 });
    showB(BRIGGS, true); onDeck(BRIGGS, MC, .6, -1.6, -Math.PI / 2 - .25, t, { a: [[.9, .15], [.2, .08]], hp: .05 }); faceB(BRIGGS, { e: "open", b: "n", m: "smile" });
    holdIn(BRIGGS, BIBLE, { arm: 0, y: -.72, z: .22, rx: -.5 });
    const p = at(BRIGGS); frame(add3(p, [-.6 - u * .05, .1, 3.9 - u * .08]), p, F2(30, 48), t, .004, F2(-.3, 0), -.12);
    keyOn(BRIGGS, 1.8, 0xf4f0e8, 1.6, .3, -.3);
  },
  family(u, d, t) {
    cabinSet("cabin", { lamp: 1.0 }); pl(PL[2], ...cab(-1.6, 2.2, -1.2), 3, 0xffe4c0, 7);
    showB(SARAH, true); sitB(SARAH, CBX - 3.0, CBZ - 1.0, Math.PI / 2 + .35, .98, { a: [[.9, .25], [.9, .25]], hy: .25 }); faceB(SARAH, { e: "happy", m: "smile" });
    showB(SOPHIA, true); standB(SOPHIA, CBX - 2.0, CBZ - .2, -2.2, t, { a: [[1.0 + Math.sin(t * 3) * .2, .2], [.3, .1]], hy: .3 }); faceB(SOPHIA, { e: "happy", m: "grin" });
    showB(BRIGGS, true); sitB(BRIGGS, CBX + .6, CBZ + 1.55, -2.18, .55, { a: [[1.2, .2], [1.2, .2]], hp: .1, hy: -.6 }); faceB(BRIGGS, { e: "happy", m: "smile" });
    BIBLE.visible = true; BIBLE.position.set(...cab(.4, 1.05, .9)); BIBLE.rotation.set(0, .4, 0);
    dolly([cab(F2(1.9, 1.0), 2.15, -2.6), cab(-1.7, 1.55, .2), F2(52, 68)], [cab(F2(1.6, .8), 2.1, -2.3), cab(-1.7, 1.55, .2), F2(49, 64)], u, d, t);
    keyOn(SARAH, 1.6, 0xffe8cc, 1.6, .3, 0); keyOn(BRIGGS, 1.0, 0xffe8cc, 1.6, .3, 0, PL[1]);
  },
  depart(u, d, t) {
    seaSet("atl", { ax: 0, az: u * 4 }); CITY.visible = true; CITY.position.set(-360, 0, 60); CITY.rotation.y = Math.PI / 2;
    const z = u * 4.2; poseShip(MC, 0, z, 0, t, { sail: 1 }); crewOnDeck(MC, t, 7);
    dolly([[36, 6, z - 6], [0, 10, z + 2], F2(40, 60)], [[34, 7, z + 4], [0, 10, z + 6], F2(38, 58)], u, d, t, .01);
  },
  map_route(u, d, t) {
    use(DESK); deskLight(0, -3000, 1.05); const k1 = ss(u, .3, d * .5), k2 = ss(u, d * .45, d * .9); R_MC.show(k1); R_DG.show(k2 * .72);
    TOY_MC.visible = true; const s1 = R_MC.at(k1); TOY_MC.position.set(s1[0], .02, s1[1]); TOY_MC.rotation.y = s1[2];
    TOY_DG.visible = k2 > 0; const s2 = R_DG.at(k2 * .72); TOY_DG.position.set(s2[0], .02, s2[1]); TOY_DG.rotation.y = s2[2];
    dolly([dsk(0, 12.5, 6.2), dsk(0, 0, .2), F2(42, 66)], [dsk(-1.2, 10.2, 4.6), dsk(-1.2, 0, -.2), F2(40, 64)], u, d, t);
  },
  // ---- 02 the empty ship: Morehouse and his telescope, the drifting ship, the boat, the search, the hold, the cabins
  spot(u, d, t) {
    seaSet("atl", { ax: 0, az: 40 }); poseShip(DG, 0, 0, 0, t); poseShip(MC, 22, 150, .7 + Math.sin(t * .35) * .3, t + 2, { torn: true, half: true, rock: 1.3 });
    showB(MOREH, true); const k = ss(u, .4, d * .55); onDeck(MOREH, DG, .3, 13.4, .15, t, { a: [[.2, .1], [lerp(.4, 2.05, k), lerp(.1, -.35, k)]], hy: .05, hp: -.04 }); faceB(MOREH, { e: k > .8 ? "closed" : "open", b: "worry", m: "flat" });
    holdIn(MOREH, SCOPE, { arm: 1, y: -.74, z: .26, rx: lerp(-1.2, -.05, k), ry: .12 });
    const p = at(MOREH); frame(SW(DG, F2(3.0, 2.4), 5.0, F2(17.4, 16.8)), p, F2(34, 50), t, .008, F2(.22, 0), -.05);
    keyOn(MOREH, 1.6, 0xf4f0e8, 1.8, .3, .2);
  },
  scope(u, d, t) {
    seaSet("atl", { ax: 0, az: 30 }); poseShip(DG, 0, 0, 0, t); poseShip(MC, 10, 64, .12 + Math.sin(t * .35) * .08, t + 2, { torn: true, half: true, rock: 1.3 });
    const eye = SW(DG, .4, 5.0, 10.6), tg = SW(MC, 0, 2.2, -14.3); setCam(eye, add3(tg, sway(t, .6)), F2(9, 14), t, .02); scopeMask();
  },
  drift(u, d, t) {
    seaSet("atl", { ax: 0, az: 0, amp: .8 }); const ry = .3 + u * .035 + Math.sin(t * .3) * .12; poseShip(MC, 0, 0, ry, t, { torn: true, half: true, rock: 1.5 });
    const a = lerp(40, 78, sm(clamp(u / d))); setCam(orbit([0, 7, 0], F2(52, 66), a, 5), [0, F2(9, 11), 0], F2(40, 62), t, .015);
  },
  row(u, d, t) {
    seaSet("atl", { ax: 0, az: 0 }); poseShip(MC, 0, 0, .3, t, { torn: true, half: true, rock: 1.2 });
    const k = clamp(u / d), bx2 = lerp(20, 11, k), bz = lerp(-34, -18, k), ry = face(bx2, bz, 4, -2); const ph = poseBoat(bx2, bz, ry, t);
    showB(DEVEAU, true); inBoat(DEVEAU, 0, 2.3, 0, t, { hp: -.04 }); faceB(DEVEAU, { e: "open", b: "worry", m: "flat" });
    DGM.forEach((F, i) => { showB(F, true); inBoat(F, 0, [-.95, .75][i], Math.PI, t, { seat: true, a: [[1.15 + Math.sin(ph) * .35, .25], [1.15 + Math.sin(ph) * .35, .25]], lean: -.1 + Math.cos(ph) * .18 }); faceB(F, { e: "open", m: "flat" }); });
    const back = [Math.sin(ry), 0, Math.cos(ry)]; frame([bx2 - back[0] * 9 + back[2] * 3.2, 3.6, bz - back[2] * 9 - back[0] * 3.2], [bx2 + back[0] * 2, 2.6, bz + back[2] * 2], F2(42, 60), t, .012, 0, -.2);
    keyOn(DEVEAU, 1.2, 0xf4f0e8, 2, .3, 0);
  },
  search(u, d, t) {
    seaSet("atl", { ax: 0, az: 0 }); poseShip(MC, 0, 0, 0, t, { torn: true, half: true, rock: 1.2, door: .6, rod: true });
    const k = clamp(u / d); showB(DEVEAU, true); walkDeck(DEVEAU, MC, [[1.3, 4.6], [1.5, -.6]], k * .9, t, { hy: Math.sin(t * 1.3) * .5 }); faceB(DEVEAU, { e: "wide", b: "worry", m: "flat" });
    showB(DGM[0], true); onDeck(DGM[0], MC, -1.2, 6.6, Math.PI - .5, t, { lean: .25, hp: .3 }); faceB(DGM[0], { e: "open", b: "worry", m: "o" });
    const p = at(DEVEAU); frame(SW(MC, -1.8, 4.5, lerp(-4.6, -5.2, k)), p, F2(44, 60), t, .01, F2(.1, 0), -.1);
    keyOn(DEVEAU, 1.3, 0xf4f0e8, 1.8, .3, 0);
  },
  hold(u, d, t) {
    use(HOLD); look("hold"); SHADOW_EXT = 10; flowWater(HWATER, t, .006, .02);
    const k = sm(clamp(u / d)); showB(DEVEAU, true); walkTo(DEVEAU, [[HX + .05, HZ - .4], [HX + .05, HZ + 2.6]], k, t, { amp: .25, hy: Math.sin(t * .7) * .4 }); DEVEAU.arm[1].rotation.x = -1.25; faceB(DEVEAU, { e: "wide", b: "worry", m: "o" });
    holdIn(DEVEAU, LANT, { arm: 1, y: -.78, z: .25 }); LANT.rotation.set(0, 0, 0); const lp = LANT.localToWorld(PV.set(0, -.42, 0)).toArray(); pl(PL[1], ...lp, 7 * flick(t, 7, .2), 0xffb860, 12);
    pl(PL[0], ...hold(0, 4.2, 0), 3, 0xc8d8e8, 8);
    const p = at(DEVEAU); frame(hold(F2(.8, -.3), 2.3, lerp(6.6, 6.0, k)), p, F2(46, 64), t, .006, F2(-.3, 0), -.05);
    keyOn(DEVEAU, 1.3, 0xffd8a8, 1.4, .3, 0);
  },
  cabin(u, d, t) {
    cabinSet("cabin", { lamp: 0 }); swing(CDOOR, .85); const k = sm(clamp(u / d));
    showB(DEVEAU, true); standB(DEVEAU, CBX - .4, CBZ + 2.2, 2.25 + k * .5, t, { a: [[.2, .1], [1.25, .15]], hy: lerp(-.4, .3, k) }); faceB(DEVEAU, { e: "open", b: "worry", m: "flat" });
    holdIn(DEVEAU, LANT, { arm: 1, y: -.78, z: .25 }); LANT.rotation.set(0, 0, 0); const lp = LANT.localToWorld(PV.set(0, -.42, 0)).toArray(); pl(PL[1], ...lp, 6 * flick(t, 5, .2), 0xffb860, 10);
    frame(cab(lerp(2.6, 2.2, k), 1.95, -2.2), cab(lerp(-1.6, -2.4, k), 1.2, lerp(.6, -.2, k)), F2(54, 70), t, .004, F2(-.15, 0), -.05);
    keyOn(DEVEAU, 1.0, 0xffd8a8, 1.4, .3, 0);
  },
  missing(u, d, t) {
    if (u < d * .5) {
      seaSet("atl", { ax: 0, az: 0 }); poseShip(MC, 0, 0, 0, t, { torn: true, half: true, rock: 1.1 });
      showB(DEVEAU, true); onDeck(DEVEAU, MC, 2.6, 1.6, -Math.PI / 2, t, { lean: .3, hp: .3 }); faceB(DEVEAU, { e: "open", b: "worry", m: "flat" });
      const tg = SW(MC, .6, 3.0, 1.6); frame(SW(MC, -3.2 + u * .1, 6.2, 5.4), tg, F2(40, 58), t, .008, F2(-.28, 0), -.05);
    } else {
      cabinSet("cabin", { lamp: .6 }); NAV.visible = false; DUST.forEach((m) => (m.visible = true)); pl(PL[1], ...cab(1.0, 2.0, -1.6), 3, 0xffb860, 6);
      frame(cab(1.9, 1.95, -1.2 + (u - d * .5) * .06), cab(1.4, 1.95, -3.1), F2(40, 58), t, .004, F2(.3, 0), 0);
    }
  },
  log(u, d, t) {
    cabinSet("cabin", { lamp: 1 }); pl(PL[1], ...cab(.2, 1.8, .4), 3, 0xffc880, 5);
    frame(cab(.6 - u * .02, 2.4 - u * .03, 1.7), cab(.55, .96, .45), F2(34, 50), t, .003, F2(-.32, 0), .05);
  },
  map_drift(u, d, t) {
    use(DESK); deskLight(0, -3000, 1.05); R_MC.show(1); RING_LOG.visible = true; const k = ss(u, d * .18, d * .75); R_DRIFT.show(k); RING_FOUND.visible = k > .97;
    TOY_MC.visible = true; const s = k > 0 ? R_DRIFT.at(k) : R_MC.at(1); TOY_MC.position.set(s[0], .02, s[1]); TOY_MC.rotation.y = s[2];
    const c = [(SMA[0] + FOUND[0]) / 2, (SMA[1] + FOUND[1]) / 2]; dolly([dsk(c[0] - 1, 6.4, c[1] + 4.6), dsk(c[0], 0, c[1] - .2), F2(40, 62)], [dsk(c[0] - .4, 5.2, c[1] + 3.6), dsk(c[0], 0, c[1] - .2), F2(38, 60)], u, d, t);
  },
  // ---- 03 Gibraltar: the ship sailed in, the court, the sword, the reward
  gib(u, d, t) {
    seaSet("gib", { ax: 0, az: 80 }); ROCK.visible = true; ROCK.position.set(-60, -2, 560); ROCK.rotation.set(0, .35, 0); GTOWN.visible = true; GTOWN.position.set(-30, 0, 470); GTOWN.rotation.y = .35;
    const z = u * 3.4; poseShip(MC, 0, z, -.05, t, { sail: 1, half: true }); poseShip(DG, -30, z - 46, -.05, t + 1.3, { sail: 1 });
    showB(DEVEAU, true); onDeck(DEVEAU, MC, .1, -12.0, 0, t, { a: [[1.0, .2], [1.0, .2]] }); faceB(DEVEAU, { e: "open", m: "smile" });
    DGM.forEach((F, i) => { showB(F, true); onDeck(F, MC, [1.8, -1.6][i], [4.0, -1.0][i], [.2, -.3][i], t); faceB(F, { e: "open", m: "smile" }); });
    dolly([[30, 9, z - 40], [0, 16, z + 70], F2(44, 62)], [[24, 8, z - 30], [-4, 18, z + 90], F2(42, 60)], u, d, t, .01);
  },
  court(u, d, t) {
    use(COURT); look("court"); SHADOW_EXT = 14;
    showB(JUDGE, true); sitB(JUDGE, CX2, CZ2 - 4.4, 0, 1.45, { a: [[.9, .15], [.9, .15]], hp: .1 }); faceB(JUDGE, { e: "open", b: "n", m: "flat" });
    showB(SOLLY, true); standB(SOLLY, CX2 - 1.2, CZ2 + .55, Math.PI - .15, t, { a: [[2.4 + Math.sin(t * 3) * .15, .1], [.3, .1]] }); faceB(SOLLY, { e: "open", b: "down", m: "flat", talk: true });
    showB(DEVEAU, true); standB(DEVEAU, CX2 + 4.6, CZ2 - 1.0, -Math.PI / 2 - .4, t, { y: .4, abs: true }); faceB(DEVEAU, { e: "open", b: "worry", m: "flat" });
    showB(MOREH, true); sitB(MOREH, CX2 + 1.6, CZ2 + 2.7, Math.PI, .6, { hy: .2 }); faceB(MOREH, { e: "open", b: "worry", m: "flat" });
    dolly([crt(F2(-4.6, -3.0), 3.4, 5.8), crt(.2, 1.8, -1.6), F2(46, 66)], [crt(F2(-3.8, -2.4), 3.0, 4.8), crt(.0, 1.8, -1.8), F2(44, 64)], u, d, t);
    keyOn(SOLLY, 1.4, 0xfff4e4, 1.6, .3, .2); keyOn(DEVEAU, 1.0, 0xfff4e4, 1.6, .3, 0, PL[1]);
  },
  court_dg(u, d, t) {
    use(COURT); look("court"); SHADOW_EXT = 12;
    showB(SOLLY, true); standB(SOLLY, CX2 + 1.0, CZ2 + .9, face(1.0, .9, 4.6, -1.0), t, { a: [[.3, .1], [2.3 + Math.sin(t * 2.4) * .1, -.1]] }); faceB(SOLLY, { e: "open", b: "down", m: "flat", talk: true });
    showB(DEVEAU, true); standB(DEVEAU, CX2 + 4.6, CZ2 - 1.0, face(4.6, -1.0, 1.0, .9), t, { y: .4, abs: true, hy: -.1 }); faceB(DEVEAU, { e: "wide", b: "worry", m: "o" });
    frame(crt(2.9 - u * .03, 2.6, 5.4), crt(2.9, 1.9, -.1), F2(44, 62), t, .005, 0, 0);
    keyOn(DEVEAU, 1.6, 0xfff4e4, 1.6, .3, 0); keyOn(SOLLY, .8, 0xfff4e4, 1.6, .3, 0, PL[1]);
  },
  sword(u, d, t) {
    use(COURT); look("court"); SHADOW_EXT = 6; SWORD.visible = true; SWORD.position.set(...crt(-.4, 1.08, -.35)); SWORD.rotation.set(0, 1.3, 0);
    showB(SOLLY, true); standB(SOLLY, CX2 - .2, CZ2 + 1.15, Math.PI - .3, t, { a: [[1.2, .1], [.3, .1]], lean: .15, hp: .35 }); faceB(SOLLY, { e: "open", b: "down", m: "flat" });
    frame(crt(-1.2 + u * .02, 1.9, -1.4), crt(-.3, 1.45, -.1), F2(50, 64), t, .003, 0, 0);
    pl(PL[1], ...crt(-.6, 2.2, -1.0), 2.4, 0xfff4e4, 5); keyOn(SOLLY, 1.0, 0xfff4e4, 1.6, .3, 0);
  },
  verdict(u, d, t) {
    use(COURT); look("court"); SHADOW_EXT = 12; COINS.visible = true;
    showB(JUDGE, true); sitB(JUDGE, CX2, CZ2 - 4.4, 0, 1.45, { a: [[.9, .15], [.9, .15]], hp: .1 }); faceB(JUDGE, { e: "open", m: "flat", talk: u < d * .5 });
    showB(DEVEAU, true); standB(DEVEAU, CX2 + 1.3, CZ2 + .9, Math.PI - .3, t, { hy: -.3 }); faceB(DEVEAU, { e: "happy", m: "smile" });
    showB(MOREH, true); standB(MOREH, CX2 + 2.4, CZ2 + 1.1, Math.PI - .6, t, { hy: -.5 }); faceB(MOREH, { e: "open", m: "smile" });
    showB(DGM[0], true); standB(DGM[0], CX2 + .2, CZ2 + 1.4, Math.PI, t); faceB(DGM[0], { e: "open", m: "flat" });
    dolly([crt(F2(3.4, 2.4), 2.9, 4.6), crt(1.0, 1.7, -.6), F2(46, 64)], [crt(F2(2.9, 2.0), 2.7, 3.8), crt(.9, 1.7, -.8), F2(44, 62)], u, d, t);
    keyOn(DEVEAU, 1.3, 0xfff4e4, 1.6, .3, 0); keyOn(MOREH, .9, 0xfff4e4, 1.6, .3, 0, PL[1]);
  },
  // ---- 04 the legend: Conan Doyle, the myth, Haiti
  doyle(u, d, t) {
    use(STUDY); look("study"); SHADOW_EXT = 8; FFL.forEach((c, i) => { const f = .7 + .3 * Math.sin(t * (7 + i) + i * 2); c.scale.set(1, f, 1); });
    pl(PL[0], ...stu(3.0, .8, -.6), 5 * flick(t, 2, .2), 0xffa050, 9); pl(PL[1], ...stu(-.85, 1.8, -2.4), 4, 0xffd8a0, 6);
    showB(DOYLE, true); sitB(DOYLE, SX, SZ - 1.1, Math.PI, .7, { a: [[1.25 + Math.sin(t * 5) * .05, .1], [1.1, .15]], hp: .3, lean: .12 }); faceB(DOYLE, { e: "open", b: "n", m: "smile" });
    holdIn(DOYLE, PEN, { arm: 0, y: -.72, z: .15, rx: .6 });
    const p = at(DOYLE); frame(stu(F2(1.7, 1.4), 2.0, lerp(-2.7, -2.8, clamp(u / d))), p, F2(50, 64), t, .004, F2(.2, 0), -.15);
    keyOn(DOYLE, 2.4, 0xffd8a8, 1.5, .3, 0);
  },
  legend(u, d, t) {
    cabinSet("legend", { lamp: .9 }); MYTH.visible = true; STEAM.forEach((s, i) => { const p = MYTH.children[i * 3 + 1].position, f = ((t * .4 + i * .23) % 1); s.position.set(p.x, p.y + .12 + f * .5, p.z); s.scale.setScalar(.025 + f * .04); s.material.opacity = .14 * (1 - f) * Math.min(1, f * 5); });
    dolly([cab(F2(2.4, 1.6), 2.4, 2.4), cab(0, 1.0, .1), F2(44, 62)], [cab(F2(1.8, 1.2), 2.0, 1.8), cab(0, 1.0, .1), F2(40, 58)], u, d, t, .004);
  },
  haiti(u, d, t) {
    seaSet("tropic", { ax: 0, az: 40, amp: .5, foam: .55 }); REEF.visible = true; REEF.position.set(-40, 0, -50); REEF.rotation.y = 0;
    for (let i = 0; i < 30; i++) { const a = i / 30 * 6.28 + t * .05, r = 10 + Math.sin(t * 1.5 + i) * 1.5; M4.compose(PP.set(Math.cos(a) * r * 1.5, -.2, 60 + Math.sin(a) * r * .8), Q.set(0, 0, 0, 1), SC.set(1.6 + hash(i) * 1.2, .3 + .2 * Math.sin(t * 2 + i), 1.2)); FOAM.setMatrixAt(i, M4); } FOAM.instanceMatrix.needsUpdate = true;
    poseShip(MC, -40, 10, .9, t, { sail: .3, torn: true, rock: .15, roll: .22, pitch: -.05, y: -.9 });
    dolly([[38, 12, 46], [-38, 7, 8], F2(40, 62)], [[32, 10, 40], [-38, 7, 8], F2(38, 60)], u, d, t, .006);
  },
  // ---- 05 the theories: the cards, the pump, nine empty barrels, the 2006 test, the flight to the boat, the rope, the boat alone
  theories(u, d, t) {
    use(DESK); deskLight(0, -3000, 1.05); CARDS.forEach((c) => (c.visible = true)); XS[0].visible = u > d * .42; XS[1].visible = u > d * .7;
    XS.forEach((x, i) => { const k = ss(u, d * [.42, .7][i], d * [.42, .7][i] + .25); x.scale.setScalar(lerp(1.5, 1, k)); x.material.opacity = k; });
    dolly([dsk(0, 11, 5.4), dsk(0, 0, 0), F2(44, 70)], [dsk(0, 9.4, 4.4), dsk(0, 0, 0), F2(42, 68)], u, d, t);
  },
  pump(u, d, t) {
    if (u < d * .4) {
      seaSet("atl", { ax: 0, az: 0 }); poseShip(MC, 0, 0, 0, t, { torn: true, half: true, rock: 1.2, pumpOff: true, rod: true });
      frame(SW(MC, 2.1, 4.0, -1.3 + u * .04), SW(MC, 1.3, 2.8, -4.0), F2(42, 60), t, .008, F2(.1, 0), -.05);
    } else {
      seaSet("atlRough", { ax: 0, az: 0, amp: 1.1 }); poseShip(MC, 0, 0, 0, t, { sail: 1, rock: 1.8 });
      showB(BRIGGS, true); onDeck(BRIGGS, MC, -.4, -4.6, .6, t, { a: [[1.6, .2], [.5 + Math.sin(t * 2) * .2, .3]], hy: .3 }); faceB(BRIGGS, { e: "wide", b: "worry", m: "o", talk: true });
      holdIn(BRIGGS, LANT, { arm: 0, y: -.7, z: .2 }); LANT.visible = false;
      CREW.slice(0, 2).forEach((F, i) => { showB(F, true); onDeck(F, MC, [2.4, .5][i], [-4.1, -3.0][i], [-1.4, Math.PI][i], t, { a: [[1.5 + Math.sin(t * 5 + i * 3) * .5, .1], [1.5 + Math.sin(t * 5 + i * 3) * .5, .1]], lean: .2 }); faceB(F, { e: "open", b: "worry", m: "flat" }); });
      const p = at(BRIGGS); frame(SW(MC, -3.2, 5.2, -1.2), p, F2(40, 58), t, .02, F2(-.2, 0), -.1); keyOn(BRIGGS, 1.4, 0xf4f0e8, 1.6, .3, 0);
    }
  },
  empty9(u, d, t) {
    use(QUAY, SKYG); look("genoa"); clouds("genoa"); SHADOW_EXT = 20; seaOn(SEA_C.genoa, .2, QX, 30, { foam: .2 }); brickM.color.set(0xe8b878);
    poseShip(MC, QX, -.1, Math.PI / 2, t, { sail: 0, rock: .3 }); QB9.forEach((b) => (b.material = RED9)); RED9.emissiveIntensity = .03 + .03 * Math.sin(t * 3);
    showB(DOCK[0], true); standB(DOCK[0], QX - 9.2, -13.0, .4, t, { y: 2.25, a: [[1.6 + Math.max(0, Math.sin(t * 6)) * .4, .1], [.3, .1]], lean: .2 }); faceB(DOCK[0], { e: "wide", b: "up", m: "o" });
    showB(DOCK[1], true); standB(DOCK[1], QX - 10.9, -12.0, .7, t, { y: 2.25, hy: .3 }); faceB(DOCK[1], { e: "open", b: "worry", m: "flat" });
    frame([QX - 3.2 + u * .05, 5.4, -4.6], [QX - 10.2, 2.9, -15.4], F2(42, 60), t, .005, F2(-.25, 0), 0); keyOn(DOCK[0], 1.0, 0xfff0dc, 2, .3, 0);
  },
  lab(u, d, t) {
    use(LAB); look("lab"); SHADOW_EXT = 8; const f0 = d * .42, k = clamp((u - f0) / 1.4);
    WAVE.visible = k > 0 && k < 1; WAVE.position.x = lerp(-2.0, 2.0, k); WAVE.scale.set(1, .9 + .2 * Math.sin(t * 30), 1);
    const fl = k > 0 && k < 1 ? 1 : Math.max(0, 1 - (u - f0 - 1.4) * 2) * (k >= 1 ? 1 : 0); pl(PL[0], ...lab(WAVE.position.x, 1.7, -1.0), 14 * fl, 0x6a9aff, 8); grade.uniforms.uFlash.value = fl * .08;
    showB(SELLA, true); standB(SELLA, LX + 2.9, LZ - 2.7, -.55, t, { a: [[.3, .1], [u > f0 - .6 && u < f0 + .4 ? 1.3 : .4, .2]], hy: k > 0 ? -.5 : 0 }); faceB(SELLA, { e: k > 0 && k < 1 ? "wide" : "open", b: k > 0 ? "up" : "n", m: k > 0 && k < 1.5 ? "O" : "smile" });
    frame(lab(F2(.2, .6), 2.2, 3.6), lab(.6, 1.6, -1.4), F2(42, 62), t, .004, 0, -.08); keyOn(SELLA, 1.0, 0xffffff, 1.8, .3, 0);
  },
  flee(u, d, t) {
    seaSet("atl", { ax: 0, az: 0, amp: .9 }); poseShip(MC, 0, 0, 0, t, { sail: 1, rock: 1.4 }); const fl = pulse(t, NOW - u + d * .12, .25);
    pl(PL[0], ...SW(MC, 0, 3.4, 6.4), 30 * (fl + .4 * pulse(t, NOW - u + d * .3, .15)), 0x6a9aff, 16); grade.uniforms.uFlash.value = fl * .1;
    const k = clamp(u / d); poseBoat(SW(MC, 6.2, 0, -3)[0], SW(MC, 6.2, 0, -3)[2], 0, t, { row: 0, oars: false });
    showB(BRIGGS, true); walkDeck(BRIGGS, MC, [[.4, 5.2], [1.6, -1.0]], k * 1.05, t, { hy: -.3 }); faceB(BRIGGS, { e: "wide", b: "worry", m: "o" }); holdIn(BRIGGS, CHRONO, { arm: 1, y: -.7, z: .3 });
    showB(SARAH, true); walkDeck(SARAH, MC, [[-.8, 3.8], [1.0, -1.6]], k * 1.05, t); faceB(SARAH, { e: "wide", b: "worry", m: "flat" }); carryKid(SARAH, { x: .36, y: .08 }); faceB(SOPHIA, { e: "open", b: "worry", m: "flat" });
    CREW.slice(0, 3).forEach((F, i) => { showB(F, true); walkDeck(F, MC, [[[-1.4, 1.6, .4][i], [7.6, 7.2, 9.0][i]], [[-.4, 2.0, 1.0][i], [.6, .2, 1.8][i]]], k * 1.1 - i * .05, t); faceB(F, { e: "wide", b: "worry", m: "o" }); });
    frame(SW(MC, -1.6, 4.9, -1.2), SW(MC, .4, 3.5, 4.0), F2(52, 66), t, .015, 0, -.12); keyOn(SARAH, 1.0, 0xf4f0e8, 1.8, .3, 0); keyOn(BRIGGS, 1.0, 0xf4f0e8, 1.8, .3, 0, PL[1]);
  },
  rope(u, d, t) {
    seaSet("atlRough", { ax: 0, az: 0, amp: 1.0 }); const sz = u * 2.2; poseShip(MC, 0, sz, 0, t, { sail: 1, rock: 1.6, halyard: u > d * .6 });
    const snap = d * .58, back = u < snap ? 0 : (u - snap) * (u - snap) * .9 + (u - snap) * 1.2, bz = sz - 28 - back; poseBoat(1.2, bz, 0, t, { row: 0, rock: 1.6 });
    const A = SW(MC, 0, 2.2, -14.3), B = BW(0, 1.3, 3.5); BOAT.rope.visible = true;
    if (u < snap) rodTo(BOAT.rope, A, B); else { const k2 = clamp((u - snap) / 1.2); rodTo(BOAT.rope, B, [B[0], .1, lerp(B[2] + 9, B[2] + 3, k2)]); }
    const F = [BRIGGS, SARAH, CREW[0], CREW[1], CREW[2]]; F.forEach((P, i) => { showB(P, true); inBoat(P, [0, -.5, .5, -.5, .5][i], [2.2, .4, .4, -1.8, -1.8][i], 0, t, { hp: -.08, hy: Math.sin(t + i) * .2 }); faceB(P, { e: u > snap ? "wide" : "open", b: "worry", m: u > snap ? "o" : "flat" }); });
    carryKid(SARAH, { x: .36, y: .1 }); faceB(SOPHIA, { e: "open", b: "worry", m: "flat" });
    frame([10.5, 5.4, bz - 7 + u * .4], [1.2, 3.0, bz + 6], F2(44, 62), t, .015, F2(-.1, 0), -.05); keyOn(BRIGGS, 1.0, 0xf4f0e8, 2, .3, 0);
  },
  alone(u, d, t) {
    seaSet("isDusk", { ax: 0, az: 0, amp: .8 }); poseShip(MC, -30, 150 + u * 2, .25, t, { sail: 1, torn: true, half: true });
    poseBoat(0, 0, 2.6, t, { row: 0, rock: 1.4, oars: false }); [BRIGGS, SARAH, CREW[0], CREW[1]].forEach((P, i) => { showB(P, true); inBoat(P, [0, -.5, .5, 0][i], [1.6, .2, .2, -1.6][i], Math.PI, t, { hy: .2 }); faceB(P, { e: "open", b: "worry", m: "flat" }); });
    const k = sm(clamp(u / d)); setCam([lerp(9, 24, k), lerp(4, 22, k), lerp(-12, -40, k)], [lerp(0, -8, k), lerp(1.5, 4, k), lerp(4, 40, k)], F2(40, 58), t, .01);
  },
  end(u, d, t) {
    seaSet("ghost", { ax: 0, az: 0, amp: .6 }); poseShip(MC, 0, 0, .9, t, { torn: true, half: true, rock: 1.1 }); moonAt([-.5, .45, -.6], 16);
    setCam([28, F2(6, 9), 46 - u * .3], [0, F2(14, 17), 0], F2(40, 62), t, .01); sunGlow([-.5, .45, -.6], 0xa8c8d8, .6);
  },
  thumb(u, d, t) {
    seaSet("ghost", { ax: 0, az: 0, amp: .7, look: { ...LOOKS.ghost, sun: [0xc8dcea, 1.9, [-.55, .55, .6]], hemi: [0x9ab8c8, 0x0a1010, 1.35] } }); CL_GREY.visible = false;
    poseShip(MC, 0, 0, .75, 3, { torn: true, half: true, rock: 1.2 });
    const cp = [-26, 7, 34]; frame(cp, [0, 9, 0], 46, 3, 0, -.27, .02); moonAt([.5, .3, -.81], 22); sunGlow([.5, .3, -.81], 0xa8c8d8, 1.1);
    pl(PL[0], ...SW(MC, 0, 4.2, -9.0), 10, 0xffb860, 14); pl(PL[1], ...SW(MC, -3, 5, 6), 6, 0x9ac0d8, 18);
  },
};
