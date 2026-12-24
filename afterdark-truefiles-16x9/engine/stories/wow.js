// ================================================================ TRUE FILE 11: 72 SECONDS (the Wow! signal, 15 August 1977)
// Sets, far apart in one world and shown one at a time: the Big Ear field at the origin (the tilting flat reflector at the
// north end, the metal floor, the curved reflector at the south end, the two feed horns, the control hut; in 1998 the crane,
// today the golf course); the computer room (x 0, z -3000); Jerry Ehman's kitchen (x 300, z -3000); the office (x 600,
// z -3000: a 1959 blackboard or a 2024 desk of screens); the desk of documents (x 900, z -3000); space (x 9000); the VLA in
// New Mexico (x 12000). The night sky (stars, the Milky Way, Sagittarius, the beam of the telescope) is one group carried
// with the camera, so the stars can drift through the beam the way they did over Ohio.

const PV = new THREE.Vector3(), RV = new THREE.Vector3(), UPV = new THREE.Vector3(0, 1, 0), AX = new THREE.Vector3(), Q2 = new THREE.Quaternion();
function rod(a, b, r, c, parent, cast = false) {        // a thin rod between two points
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz);
  const o = new THREE.Mesh(GEO[`rod${r}`] ??= new THREE.CylinderGeometry(r, r, 1, 6), c && c.isMaterial ? c : pm(c, { roughness: .6, metalness: .3 })); o.scale.y = Math.max(.001, L);
  o.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); o.quaternion.setFromUnitVectors(UPV, RV.set(dx, dy, dz).normalize());
  o.castShadow = cast; o.frustumCulled = false; parent.add(o); return o;
}
const lateM = (key, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, ...o }); LATE.push([m, key]); return m; };
const lateE = (key, k = 1, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: k, roughness: .7, ...o }); LATE.push([m, key, "emissiveMap"]); return m; };
function sunGlow(dir, c, k = 1) { skyU.uGlowD.value.set(...dir); skyU.uGlowC.value.set(c); skyU.uGlow.value = k; }
const F2 = (w, p) => (PORT ? p : w);
const addM = (c, o = .9) => new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
const use = (...g) => g.forEach((s) => (s.visible = true));
const ICOG = new THREE.IcosahedronGeometry(1, 1);
// country windows (the shared window shows a city at night): a night over fields and trees, and a summer day
const WIN_N = pix(512, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#050a1e"); gr.addColorStop(.75, "#1a2850"); gr.addColorStop(1, "#24305a"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  for (let k = 0; k < 140; k++) { g.fillStyle = `rgba(255,255,255,${.3 + hash(k) * .6})`; g.fillRect(hash(k * 3) * w, hash(k * 7) * h * .72, 2, 2); }
  g.fillStyle = "#070a14"; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 16) g.lineTo(x, h * .8 - hash(x * .37) * 60 - (x % 48 < 16 ? 30 : 0)); g.lineTo(w, h); g.fill(); });
const WIN_D = pix(512, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h * .7); gr.addColorStop(0, "#5a8ad8"); gr.addColorStop(1, "#c8dcf0"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.fillStyle = "#4a7a3a"; g.fillRect(0, h * .72, w, h); g.fillStyle = "#2f5a34"; g.beginPath(); g.moveTo(0, h * .74); for (let x = 0; x <= w; x += 16) g.lineTo(x, h * .7 - hash(x * .37) * 40); g.lineTo(w, h * .74); g.fill();
  g.fillStyle = "rgba(255,255,255,.7)"; for (let i = 0; i < 4; i++) { g.beginPath(); g.ellipse(80 + i * 120, 90 + hash(i) * 60, 50, 16, 0, 0, 7); g.fill(); } });
const winSky = (wg, tex) => setMap(wg.children[0].material, tex);

// ---------------------------------------------------------------- the night sky: stars, the Milky Way, Sagittarius, the beam
const SKYN = grp(scene);                                  // carried with the camera; rotated about the pole for the drift
const POLE = new THREE.Vector3(0, Math.sin(40 * D2R), -Math.cos(40 * D2R)).normalize();   // north is -z; Ohio is near 40 degrees north
const SGR = new THREE.Vector3(0, Math.sin(22 * D2R), Math.cos(22 * D2R)).normalize();     // Sagittarius: due south and low
const BEAMD = SGR.clone();                                // where the telescope's beam points that night
{ const pos = [], pos2 = [];
  for (let i = 0; i < 2600; i++) { const u = hash(i * 1.37) * 2 - 1, a = hash(i * 2.91) * 6.283, r = Math.sqrt(1 - u * u); const p = [r * Math.cos(a) * 400, u * 400, r * Math.sin(a) * 400]; (hash(i * 5.3) > .93 ? pos2 : pos).push(...p); }
  for (const [arr, sz, op] of [[pos, 2.0, .75], [pos2, 3.4, 1]]) { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(arr, 3));
    const p = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: sz, sizeAttenuation: false, transparent: true, opacity: op, depthWrite: false, fog: false })); p.frustumCulled = false; p.renderOrder = -7; SKYN.add(p); } }
const MWT = pix(1024, 512, (g, w, h) => {                // the Milky Way: a soft band along the equator of a sphere, brightest toward Sagittarius
  g.fillStyle = "#000"; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 2600; i++) { const x = hash(i * 3.1) * w, y = h / 2 + (hash(i * 7.7) - .5) * (60 + 70 * Math.exp(-(((x - w * .25) / 140) ** 2))) * (hash(i * 1.9) + .3), r = 6 + hash(i * 5.3) * 26;
    const gr = g.createRadialGradient(x, y, 0, x, y, r); const a = .05 + .07 * Math.exp(-(((x - w * .25) / 160) ** 2)); gr.addColorStop(0, `rgba(200,205,255,${a})`); gr.addColorStop(1, "rgba(200,205,255,0)"); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  g.globalCompositeOperation = "source-over"; g.fillStyle = "rgba(0,0,0,.12)"; for (let i = 0; i < 160; i++) { g.beginPath(); g.ellipse(hash(i * 9.1) * w, h / 2 + (hash(i * 4.3) - .5) * 30, 20 + hash(i) * 50, 3 + hash(i * 2) * 6, 0, 0, 7); g.fill(); }
});
const MW = new THREE.Mesh(new THREE.SphereGeometry(390, 48, 24), new THREE.MeshBasicMaterial({ map: MWT, side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
MW.renderOrder = -8; MW.frustumCulled = false; SKYN.add(MW);
{ // the band runs along the sphere's equator and its bright knot sits at texture u = .25, which is local +z: turn local +y to the
  // band's normal and local +z to Sagittarius
  const n = new THREE.Vector3().crossVectors(SGR, new THREE.Vector3(.55, .83, -.1)).normalize(), x = new THREE.Vector3().crossVectors(n, SGR).normalize();
  MW.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, n, SGR)); }
// Sagittarius' teapot, drawn in faint lines around the spot (the signal came from a little way west of the teapot's handle)
const TEAP = grp(SKYN);
const tpU = new THREE.Vector3().crossVectors(SGR, UPV).normalize(), tpV = new THREE.Vector3().crossVectors(tpU, SGR).normalize();
const skyP = (a, b, R = 380) => SGR.clone().multiplyScalar(R).addScaledVector(tpU, a * R).addScaledVector(tpV, b * R);
const TPS = [[-.06, -.03], [-.035, .02], [-.005, .035], [.02, .02], [.045, .045], [.06, .0], [.035, -.04], [-.01, -.045], [.075, -.025]];
{ const pts = [], seg = [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 0], [1, 7], [3, 6], [5, 8], [6, 8]];
  for (const [a, b] of seg) { pts.push(skyP(...TPS[a]), skyP(...TPS[b])); }
  const lg = new THREE.BufferGeometry().setFromPoints(pts); const lines = new THREE.LineSegments(lg, new THREE.LineBasicMaterial({ color: 0x8ab0ff, transparent: true, opacity: .45, fog: false, depthWrite: false }));
  lines.frustumCulled = false; lines.renderOrder = -6; TEAP.add(lines); TEAP.userData.lines = lines;
  for (const p of TPS) { const s = new THREE.Mesh(new THREE.CircleGeometry(1.6, 12), addM(0xf4f2ff, 1)); s.position.copy(skyP(...p)); s.lookAt(0, 0, 0); TEAP.add(s); } }
TEAP.position.copy(tpU).multiplyScalar(-.13 * 380);    // the teapot sits a little east of the beam spot
const SRC = new THREE.Mesh(new THREE.CircleGeometry(2.4, 16), addM(0xd8f4ff, 1)); SRC.position.copy(BEAMD).multiplyScalar(378); SRC.lookAt(0, 0, 0); SKYN.add(SRC);   // the source
const SRCG = new THREE.Mesh(new THREE.CircleGeometry(9, 24), addM(0x5ad8ff, .5)); SRCG.position.copy(SRC.position).multiplyScalar(.999); SRCG.lookAt(0, 0, 0); SKYN.add(SRCG);
const haloT = pix(128, 128, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(.3, "rgba(255,255,255,.35)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
SRCG.material.map = haloT;
// the beam: one or two soft spots fixed in the sky (not rotating), and the strip they trace
const BEAMG = grp(scene);
const ringT = pix(256, 256, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h / 2, w * .2, w / 2, h / 2, w / 2); gr.addColorStop(0, "rgba(120,220,255,.10)"); gr.addColorStop(.8, "rgba(120,220,255,.35)"); gr.addColorStop(.92, "rgba(170,235,255,.8)"); gr.addColorStop(1, "rgba(120,220,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
const BEAMS = [0, 1].map(() => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: ringT, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, color: 0xffffff })); m.renderOrder = -5; BEAMG.add(m); return m; });
const STRIP = new THREE.Mesh(new THREE.CylinderGeometry(360, 360, 14, 64, 1, true, 0, Math.PI * 2), new THREE.MeshBasicMaterial({ color: 0x5ab8ff, transparent: true, opacity: .05, side: DS, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
STRIP.renderOrder = -6; BEAMG.add(STRIP);
function beam(n = 1, o = {}) {                // show the beam spot(s); o.k: brightness; o.sep: angle between the two horns' beams
  BEAMG.visible = true; const sep = o.sep ?? .05, R = 360;
  BEAMS.forEach((b, i) => { b.visible = i < n; const off = n === 2 ? (i ? -1 : 1) * sep / 2 : 0;
    b.position.copy(BEAMD).multiplyScalar(R).addScaledVector(tpU, off * R); b.quaternion.setFromUnitVectors(ZAX, RV.copy(b.position).normalize().negate()); b.scale.setScalar((o.s ?? 30)); b.material.opacity = (o.k ?? 1) * (o.ki ? o.ki[i] : 1); });
  STRIP.visible = !!o.strip; STRIP.material.opacity = .05 * (o.strip ?? 0);
  STRIP.quaternion.setFromUnitVectors(UPV, POLE); STRIP.position.set(0, 0, 0);
  { const dec = Math.asin(BEAMD.dot(POLE)); STRIP.position.copy(POLE).multiplyScalar(R * Math.sin(dec)); STRIP.scale.set(Math.cos(dec), 1, Math.cos(dec)); }
}
function drift(a) { SKYN.quaternion.setFromAxisAngle(POLE, a); }     // turn the sky (radians; positive carries the stars east to west)
function nsky(k = 1, o = {}) { SKYN.visible = true; MW.material.opacity = (o.mw ?? .9) * k * .42; TEAP.visible = !!o.teapot; TEAP.userData.lines.material.opacity = .45 * (o.teapot ?? 0);
  SRC.visible = !!o.src; SRCG.visible = !!o.src; SRCG.material.opacity = .5 * (o.glow ?? 0); SRC.material.opacity = o.src ?? 0; }

// ---------------------------------------------------------------- radio waves: glowing rings that travel along a path
const RING_N = 16;
const WRINGS = [...Array(RING_N)].map(() => { const m = new THREE.Mesh(new THREE.TorusGeometry(1, .06, 6, 40), addM(0x7ae0ff, .8)); m.visible = false; m.frustumCulled = false; scene.add(m); return m; });
function wavePath(pts, k, o = {}) {           // pts: [[x, y, z], ...]; k: how far the front has come (0..1+); rings follow at o.gap
  const segL = []; let L = 0; for (let i = 0; i < pts.length - 1; i++) { const l = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1], pts[i + 1][2] - pts[i][2]); segL.push(l); L += l; }
  const n = o.n ?? 10, gap = o.gap ?? .035;
  for (let r = 0; r < RING_N; r++) {
    const R = WRINGS[r], f = k - r * gap; R.visible = r < n && f > 0 && f < 1; if (!R.visible) continue;
    let d = f * L, i = 0; while (i < segL.length - 1 && d > segL[i]) { d -= segL[i]; i++; } const w = Math.min(1, d / segL[i]);
    const a = pts[i], b = pts[i + 1]; R.position.set(lerp(a[0], b[0], w), lerp(a[1], b[1], w), lerp(a[2], b[2], w));
    R.lookAt(b[0], b[1], b[2]); const s = (o.s ?? 3) * (o.shrink ? lerp(1, o.shrink, f) : 1); R.scale.set(s, s, s);
    R.material.opacity = (o.op ?? .8) * ss(f, 0, .04) * (1 - ss(f, .94, 1)); R.material.color.set(o.c ?? 0x7ae0ff);
  }
}
const ringsOff = () => WRINGS.forEach((r) => (r.visible = false));

// ================================================================ THE BIG EAR FIELD (origin)
const FIELD = grp(WORLD), EAR = grp(FIELD), GOLF = grp(FIELD), CRANE = grp(FIELD);
const farmT = pix(512, 512, (g, w, h) => { g.fillStyle = "#4a6a32"; g.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? "rgba(90,110,40,.5)" : "rgba(60,80,30,.4)"; g.fillRect(0, i * h / 16, w, h / 32); }
  for (let k = 0; k < 600; k++) { g.fillStyle = `rgba(30,40,20,${hash(k) * .2})`; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 4, 4); } });
const floorT = pix(512, 512, (g, w, h) => { g.fillStyle = "#a8b0b8"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(60,66,76,.55)"; g.lineWidth = 3;
  for (let i = 0; i <= 8; i++) { g.beginPath(); g.moveTo(i * w / 8, 0); g.lineTo(i * w / 8, h); g.stroke(); g.beginPath(); g.moveTo(0, i * h / 8); g.lineTo(w, i * h / 8); g.stroke(); }
  for (let k = 0; k < 300; k++) { g.fillStyle = `rgba(255,255,255,${hash(k) * .08})`; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 30, 2); } });
const meshT = pix(256, 256, (g, w, h) => { g.fillStyle = "#c0c8d0"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(70,78,90,.7)"; g.lineWidth = 2;
  for (let i = 0; i <= 16; i++) { g.beginPath(); g.moveTo(i * w / 16, 0); g.lineTo(i * w / 16, h); g.stroke(); g.beginPath(); g.moveTo(0, i * h / 16); g.lineTo(w, i * h / 16); g.stroke(); }
  g.strokeStyle = "rgba(40,44,52,.9)"; g.lineWidth = 6; g.strokeRect(0, 0, w, h); });
{ const gp = plane(1400, 1400, new THREE.MeshStandardMaterial({ map: rep(farmT, 40, 40), roughness: .95 }), 0, 0, 0, -Math.PI / 2, 0, FIELD); gp.receiveShadow = true;
  const road = plane(8, 900, pm(0x5a5652, { roughness: .9 }), 86, .03, 0, -Math.PI / 2, 0, FIELD); road.receiveShadow = true;
  const sp = []; for (let i = 0; i < 520; i++) { const a = hash(i * 1.31) * 6.283, r = 125 + hash(i * 2.7) * 260, x = Math.cos(a) * r, z = Math.sin(a) * r; if (Math.abs(x - 86) < 10) continue; sp.push([x, z, 1.5 + hash(i * 4.1) * 1.1]); }
  for (let i = 0; i < 40; i++) sp.push([96 + hash(i * 7) * 8, -120 + i * 6, 1.4 + hash(i) * .6]);
  forest(FIELD, sp, { seed: 11, leaf: 0x2f5a34 }); }
// the metal floor
const FLOORZ0 = -52, FLOORZ1 = 62, EARW = 104;
{ const f = plane(EARW, FLOORZ1 - FLOORZ0, new THREE.MeshStandardMaterial({ map: rep(floorT, 13, 14), roughness: .45, metalness: .15 }), 0, .06, (FLOORZ0 + FLOORZ1) / 2, -Math.PI / 2, 0, EAR); f.receiveShadow = true;
  bx(EARW + 2, .3, 1.2, 0x6a6e74, 0, .15, FLOORZ1 + .4, EAR); bx(1.2, .3, FLOORZ1 - FLOORZ0, 0x6a6e74, -EARW / 2 - .5, .15, (FLOORZ0 + FLOORZ1) / 2, EAR); bx(1.2, .3, FLOORZ1 - FLOORZ0, 0x6a6e74, EARW / 2 + .5, .15, (FLOORZ0 + FLOORZ1) / 2, EAR); }
// the flat reflector: a tilting wall of mesh on a steel frame (hinged at its foot)
const FLAT = grp(EAR, 0, 0, -56), FLATH = 34;
const FLATP = grp(FLAT);                                  // tilts about its base
const FLATCOLS = [];
{ const m = new THREE.MeshStandardMaterial({ map: rep(meshT, 1, 1), roughness: .4, metalness: .5, side: DS });
  for (let i = 0; i < 13; i++) { const col = grp(FLATP, -EARW / 2 + 4 + i * 8, 0, 0); FLATCOLS.push(col);
    for (let j = 0; j < 4; j++) { const p = plane(7.9, FLATH / 4 - .1, m, 0, FLATH / 8 + j * FLATH / 4, 0, 0, 0, col); p.castShadow = true; }
    rod([0, 0, -.4], [0, FLATH, -.4], .22, 0x50565e, col, true); }
  for (let j = 0; j <= 4; j++) rod([-EARW / 2, j * FLATH / 4, -.5], [EARW / 2, j * FLATH / 4, -.5], .2, 0x50565e, FLATP, true);
  for (let i = 0; i < 7; i++) { const x = -EARW / 2 + 8 + i * 14.6; rod([x, 0, -14], [x, FLATH * .62, -1.5], .35, 0x4a4e56, FLAT, true); rod([x, 0, -14], [x, 0, -1], .3, 0x4a4e56, FLAT, true); } }
const flatTilt = (k) => (FLATP.rotation.x = -lerp(.18, .62, k));   // k 0..1: how far back the wall leans
// the curved (paraboloid) reflector at the south end
const PARA = grp(EAR, 0, 0, 0), PARAH = 24;
{ const m = new THREE.MeshStandardMaterial({ map: rep(meshT, 1, 1), roughness: .4, metalness: .5, side: DS });
  for (let i = 0; i < 15; i++) { const x = -EARW / 2 + 3.5 + i * 7.2, z = 70 - x * x / 480, a = Math.atan(x / 240);
    const col = grp(PARA, x, 0, z, -a); for (let j = 0; j < 3; j++) { const p = plane(7.3, PARAH / 3 - .1, m, 0, PARAH / 6 + j * PARAH / 3, 0, .22, Math.PI, col); p.castShadow = true; }
    rod([0, 0, 1.2], [0, PARAH, 1.2 + PARAH * .22], .3, 0x4a4e56, col, true); rod([0, 0, 8], [0, PARAH * .8, 1.2 + PARAH * .17], .3, 0x4a4e56, col, true); } }
// the feed horns, on a little carriage near the foot of the flat reflector, facing the curved one
const HORNS = grp(EAR, 0, 0, -45);
const hornM = pm(0xd8dce2, { roughness: .35, metalness: .45 });
const HORNG = (() => { const g = new THREE.CylinderGeometry(1.5, .35, 2.6, 4, 1, true); g.rotateY(Math.PI / 4); g.rotateX(Math.PI / 2); return g; })();
const HORN = [-1.8, 1.8].map((x) => { const g = grp(HORNS, x, 1.9, 0); const h = new THREE.Mesh(HORNG, new THREE.MeshStandardMaterial({ color: 0xd8dce2, roughness: .35, metalness: .45, side: DS, emissive: 0x3ac8ff, emissiveIntensity: 0 })); h.castShadow = true; g.add(h);
  bx(.6, .6, 1.4, 0xb8bcc4, 0, 0, -1.9, g); return g; });
{ bx(7.4, .5, 3.4, 0x5a5e66, 0, .9, -.6, HORNS); for (const x of [-3.2, 3.2]) for (const z of [-1.8, .6]) bx(.3, .9, .3, 0x4a4e56, x, .45, z, HORNS);
  rod([0, .7, -2.4], [62, .3, 10], .12, 0x2a2a2e, HORNS); }
const CABLE = rod([0, .32, -47.5], [64, .32, -36], .14, addM(0x7ae0ff, 0), EAR); CABLE.visible = false;
// the control hut, off to the east, and the sign by the road
const HUT = grp(EAR, 66, 0, -34, -Math.PI / 2);
{ rb(12, 4.2, 8, .2, 0xc8bca8, 0, 2.1, 0, HUT); bx(12.6, .4, 8.6, 0x6a5e52, 0, 4.3, 0, HUT);
  bx(1.4, 2.6, .1, 0x5a3a2a, -3.5, 1.3, 4.02, HUT); bx(1.4, .14, .3, 0x4a4040, -3.5, 2.7, 4.1, HUT);
  HUT.userData.win = [1.0, 4.0].map((x) => { const w = plane(2.0, 1.3, em(0xffd890, 1.1), x, 2.4, 4.03, 0, 0, HUT); bx(2.2, .12, .2, 0xe8e0d0, x, 1.7, 4.08, HUT); return w; });
  rod([4, 4.5, -2], [4, 9, -2], .06, 0x7a7a80, HUT); const lamp2 = rb(.5, .3, .5, .1, 0x3a3a3e, -3.5, 3.2, 4.2, HUT); lamp2.material = em(0xffe0a0, 1.4); HUT.userData.lamp = lamp2; }
const SIGN = grp(EAR, 80, 0, 22, .96);
{ bx(.3, 2.6, .3, 0x6a4a30, -2.2, 1.3, 0, SIGN); bx(.3, 2.6, .3, 0x6a4a30, 2.2, 1.3, 0, SIGN); bx(5.6, 2.0, .2, 0x2a3a5a, 0, 2.4, 0, SIGN); plane(5.3, 1.8, lateM("sign", { roughness: .6 }), 0, 2.4, .11, 0, 0, SIGN); }
const CAR = grp(EAR, 74, 0, -24, .1);
{ rb(2.0, .8, 4.4, .2, 0x8a3a2a, 0, .75, 0, CAR); rb(1.8, .7, 2.2, .2, 0x8a3a2a, 0, 1.45, -.3, CAR); bx(1.6, .5, .06, 0x2a3440, 0, 1.45, .82, CAR, false);
  for (const [wx, wz] of [[-.95, 1.4], [.95, 1.4], [-.95, -1.4], [.95, -1.4]]) cyl(.4, .4, .3, 0x1a1a1a, wx, .4, wz, 12, CAR).rotation.z = Math.PI / 2; }
// 1998: a crane and a truck; today: the golf course
{ bx(3, 1.4, 6, 0xe0b030, 0, .9, 0, CRANE); bx(2.4, 2, 2.4, 0xe0b030, 0, 2.4, -1.4, CRANE); const boom = grp(CRANE, 0, 3, 0); CRANE.userData.boom = boom;
  for (let i = 0; i < 12; i++) bx(.8, .8, 3.2, 0xe8b830, 0, 0, 1.6 + i * 3, boom); rod([0, 0, 38], [0, -18, 38], .05, 0x2a2a2a, boom);
  const hook = bx(.5, .7, .5, 0x3a3a3a, 0, -18.3, 38, boom); CRANE.userData.hook = hook;
  for (const [wx, wz] of [[-1.6, 2], [1.6, 2], [-1.6, -2], [1.6, -2]]) cyl(.6, .6, .5, 0x1a1a1a, wx, .6, wz, 12, CRANE).rotation.z = Math.PI / 2; }
const fairT = pix(256, 256, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#5a9a3e" : "#4e8a36"; g.fillRect(i * w / 8, 0, w / 8, h); } });
{ const fw = new THREE.Mesh(new THREE.CircleGeometry(1, 40), new THREE.MeshStandardMaterial({ map: rep(fairT, 8, 1), roughness: .9 })); fw.rotation.x = -Math.PI / 2; fw.scale.set(40, 110, 1); fw.position.set(0, .05, 0); fw.receiveShadow = true; GOLF.add(fw);
  const gr = new THREE.Mesh(new THREE.CircleGeometry(12, 32), pm(0x6ab84a, { roughness: .8 })); gr.rotation.x = -Math.PI / 2; gr.position.set(4, .08, -60); gr.receiveShadow = true; GOLF.add(gr);
  const bk = new THREE.Mesh(new THREE.CircleGeometry(6, 24), pm(0xe8d8a8, { roughness: 1 })); bk.rotation.x = -Math.PI / 2; bk.scale.set(1.4, .7, 1); bk.position.set(-14, .07, -52); GOLF.add(bk);
  rod([4, 0, -60], [4, 4.2, -60], .05, 0xf4f4f4, GOLF, true); const fl = plane(1.6, 1.0, new THREE.MeshStandardMaterial({ color: 0xd8302a, side: DS, roughness: .8 }), 4.8, 3.7, -60, 0, 0, GOLF); GOLF.userData.flag = fl;
  const cart = grp(GOLF, 10, 0, -30, -.6); GOLF.userData.cart = cart; rb(1.6, .8, 2.6, .15, 0xf0f0ea, 0, .7, 0, cart); for (const [x, z] of [[-.7, -1], [.7, -1], [-.7, .9], [.7, .9]]) rod([x, 1, z], [x, 2.3, z], .04, 0x3a3a3a, cart);
  rb(1.8, .12, 2.8, .05, 0x2a6a3a, 0, 2.35, 0, cart); for (const [wx, wz] of [[-.8, .9], [.8, .9], [-.8, -.9], [.8, -.9]]) cyl(.3, .3, .2, 0x1a1a1a, wx, .3, wz, 10, cart).rotation.z = Math.PI / 2; }

// ================================================================ THE COMPUTER ROOM (x 0, z -3000)
const WINS = {};
const RX = 0, RZ = -3000, ROOM = grp(WORLD, RX, 0, RZ);
const rm = (x, y, z) => [RX + x, y, RZ + z];
const RACKL = [];
{ const wall = pix(256, 256, (g, w, h) => { g.fillStyle = "#c8c4b4"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(0,0,0,.05)"; for (let y = 0; y < h; y += 32) g.fillRect(0, y, w, 3); });
  roomB(ROOM, 12, 9, 3.4, { floor: new THREE.MeshStandardMaterial({ map: rep(checkTex("#b8b0a0", "#9a9284", 8), 3, 2.2), roughness: .6 }), wall: new THREE.MeshStandardMaterial({ map: rep(wall, 4, 1.2), roughness: .9 }), ceil: pm(0xe0dcd0) });
  for (const x of [-3, 1, 4]) { const p = plane(2.6, .5, em(0xf4f8ff, 1.3), x, 3.38, -.5, Math.PI / 2, 0, ROOM); p.receiveShadow = false; }
  for (let i = 0; i < 3; i++) { const x = -4.4 + i * 1.6, c = grp(ROOM, x, 0, -3.9); rb(1.5, 2.3, 1.0, .05, i === 1 ? 0x3a5a8a : 0x8a8a84, 0, 1.15, 0, c); bx(1.3, .5, .05, 0x2a2a2e, 0, 1.8, .52, c);
    for (let k = 0; k < 10; k++) { const l = bx(.07, .07, .04, 0x000000, -.5 + (k % 5) * .25, 1.7 + Math.floor(k / 5) * .18, .55, c, false); l.material = em([0xff5040, 0xffd040, 0x50ff70][k % 3], 1.6); RACKL.push(l); }
    if (i !== 1) for (const s of [-1, 1]) { cyl(.28, .28, .06, 0x4a4a4e, s * .32, 1.05, .53, 20, c).rotation.x = Math.PI / 2; cyl(.08, .08, .07, 0xd8d8d0, s * .32, 1.05, .55, 10, c).rotation.x = Math.PI / 2; } }
  const desk = grp(ROOM, -2.8, 0, -1.2); bx(2.6, .1, 1.2, 0x8a7a60, 0, 1.3, 0, desk); for (const [x, z] of [[-1.2, -.5], [1.2, -.5], [-1.2, .5], [1.2, .5]]) bx(.08, 1.3, .08, 0x5a5a5a, x, .65, z, desk);
  const crt = grp(desk, -.4, 1.35, -.2); rb(.9, .75, .8, .08, 0xd8d0b8, 0, .38, 0, crt); plane(.7, .52, em(0x60ff90, .8), 0, .4, .405, 0, 0, crt); rb(1.0, .08, .4, .02, 0xc8c0a8, 0, .02, .55, crt);
  sheet(desk, .7, .9, "prnS", .6, .06, .1, .2);
  const chair = grp(ROOM, -2.8, 0, .1, Math.PI); ROOM.userData.chair = chair; bx(.9, .1, .9, 0x3a4a6a, 0, .95, 0, chair); bx(.9, 1, .1, 0x3a4a6a, 0, 1.5, .42, chair); cyl(.06, .06, .9, 0x5a5a5a, 0, .48, 0, 6, chair); cyl(.45, .45, .05, 0x3a3a3a, 0, .05, 0, 10, chair);
  WINS.room = windowB(ROOM, 3.6, 2.0, -4.46, 0, 1.8, 1.3, { frame: 0xe8e4d8 });
  plane(1.0, 1.0, lateM("clock", { roughness: .5 }), 5.97, 2.55, -1.4, 0, -Math.PI / 2, ROOM); cyl(.54, .54, .05, 0x2a2a2a, 5.99, 2.55, -1.4, 24, ROOM).rotation.z = Math.PI / 2; }
// the line printer, with its paper feeding up out of the top, and the stack it makes on the floor
const PRN = grp(ROOM, 1.8, 0, -2.6);
const feedT = lateM("feed", { side: DS, roughness: .8 });
{ rb(2.0, 1.15, 1.1, .06, 0x5a6a7a, 0, .575, 0, PRN); rb(2.04, .12, 1.14, .04, 0x3a4450, 0, 1.17, 0, PRN); bx(1.6, .3, .06, 0x2a2a2e, 0, .9, .56, PRN);
  for (let k = 0; k < 3; k++) { const l = bx(.06, .06, .04, 0x000000, -.6 + k * .14, .95, .6, PRN, false); l.material = em([0x50ff70, 0xffd040, 0xff5040][k], 1.6); }
  const pap = plane(1.3, 1.2, feedT, 0, 1.78, -.15, -.18, 0, PRN); PRN.userData.paper = pap; pap.castShadow = false;
  const head = bx(.18, .1, .14, 0x2a2a2e, 0, 1.25, -.05, PRN); PRN.userData.head = head; }
const STACK = grp(ROOM, 1.8, 0, -1.4); { const s = rb(1.3, 1, 1.0, .02, 0xece6d4, 0, .5, 0, STACK); STACK.userData.s = s; plane(1.26, .96, lateM("stackTop", { roughness: .8 }), 0, 1.002, 0, -Math.PI / 2, 0, s); }
function stackH(h) { const s = STACK.userData.s; s.scale.y = Math.max(.02, h); s.position.y = h / 2; }

// ================================================================ THE KITCHEN (x 300, z -3000): Ehman reads the printouts
const HX = 300, HZ = -3000, HOME = grp(WORLD, HX, 0, HZ);
const hm = (x, y, z) => [HX + x, y, HZ + z];
{ const wp = pix(256, 256, (g, w, h) => { g.fillStyle = "#d8c89a"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(160,110,60,.18)"; for (let x = 0; x < w; x += 32) for (let y = 0; y < h; y += 32) { g.beginPath(); g.arc(x + 16, y + 16, 6, 0, 7); g.fill(); } });
  roomB(HOME, 10, 8, 3.1, { floor: new THREE.MeshStandardMaterial({ map: rep(checkTex("#c8b890", "#8a6a4a", 8), 3, 2.4), roughness: .6 }), wall: new THREE.MeshStandardMaterial({ map: rep(wp, 4, 1.2), roughness: .9 }), ceil: pm(0xece6d8) });
  WINS.home = windowB(HOME, -1.6, 1.9, -3.96, 0, 1.6, 1.2, { frame: 0xf0ece0 });
  bx(.9, 2.3, .9, 0xe8e4d4, -4.4, 1.15, -3.3, HOME); bx(.04, .6, .05, 0x8a8a8a, -4.0, 1.6, -2.84, HOME);
  for (let i = 0; i < 3; i++) { bx(1.1, 1.3, .8, 0x8a5a3a, -4.55, .65, -1.9 + i * 1.15, HOME); bx(1.2, .08, .9, 0xe8dcc0, -4.5, 1.34, -1.9 + i * 1.15, HOME); bx(.8, .9, .5, 0x8a5a3a, -4.7, 2.4, -1.9 + i * 1.15, HOME); }
  const tb = grp(HOME, 0, 0, -.6); HOME.userData.table = tb; rb(2.6, .1, 1.5, .03, 0x9a6a44, 0, 1.35, 0, tb); for (const [x, z] of [[-1.15, -.6], [1.15, -.6], [-1.15, .6], [1.15, .6]]) bx(.1, 1.3, .1, 0x6a4a2e, x, .65, z, tb);
  const mug = grp(tb, -.85, 1.4, .25); cyl(.12, .11, .24, 0xe8e0d0, 0, .12, 0, 12, mug); cyl(.1, .1, .02, 0x3a2414, 0, .23, 0, 12, mug);
  for (const z of [-1.5, .4]) { const ch = grp(HOME, 0, 0, z - .6); bx(.9, .1, .9, 0x7a5434, 0, .95, 0, ch); for (const [x, zz] of [[-.38, -.38], [.38, -.38], [-.38, .38], [.38, .38]]) bx(.07, .95, .07, 0x5a3e28, x, .47, zz, ch); if (z < 0) bx(.9, 1.0, .08, 0x7a5434, 0, 1.5, -.43, ch); }
  const pend = grp(HOME, .4, 0, -.6); const shade = new THREE.Mesh(new THREE.SphereGeometry(.45, 20, 8, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0xf0d8a8, emissive: 0xffd090, emissiveIntensity: 1.1, side: DS, roughness: .7 })); shade.scale.y = .35; shade.position.y = 3.1; pend.add(shade);
  }
const HDOOR = doorB(HOME, 4.94, 0, 1.6, -Math.PI / 2, 0x7a5a3a, { frame: 0xf0ece0 });
const HOUT = plane(1.24, 2.52, new THREE.MeshBasicMaterial({ map: WIN_D, fog: false }), 0, 1.26, -.04, 0, 0, HDOOR);
const PILE = grp(HOME, .62, 1.4, -1.0);              // the printouts on the table: a fanfold pile and the open sheet
{ for (let i = 0; i < 6; i++) { const s = bx(1.0, .035, .75, 0xf0ead8, (hash(i) - .5) * .04, .02 + i * .036, (hash(i * 3) - .5) * .04, PILE, false); s.rotation.y = (hash(i * 5) - .5) * .06; } }
const OPENM = lateM("prn0", { side: DS, roughness: .85 });
const OPENP = [-.3, 1.415, -1.02];
const OPEN = plane(1.05, .82, OPENM, OPENP[0], OPENP[1], OPENP[2], -Math.PI / 2, 0, HOME); OPEN.rotation.z = .05; OPEN.castShadow = false;
const BOX = grp(WORLD); { rb(1.2, .5, .9, .03, 0xb8946a, 0, 0, 0, BOX); bx(1.0, .05, .7, 0xf0ead8, 0, .27, 0, BOX); } BOX.visible = false;

// ================================================================ THE OFFICE (x 600, z -3000): 1959 (a blackboard) or 2024 (screens)
const OX = 600, OZ = -3000, OFF = grp(WORLD, OX, 0, OZ), P59 = grp(OFF), P24 = grp(OFF);
const of = (x, y, z) => [OX + x, y, OZ + z];
{ const wp = pix(256, 256, (g, w, h) => { g.fillStyle = "#8a9a8a"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(30,40,30,.12)"; for (let x = 0; x < w; x += 16) g.fillRect(x, 0, 5, h); });
  roomB(OFF, 11, 8, 3.4, { floor: pm(0x6a4a34, { roughness: .6 }), wall: new THREE.MeshStandardMaterial({ map: rep(wp, 4, 1.5), roughness: .9 }), ceil: pm(0xd8d4c8) });
  plane(5.4, 2.4, lateM("board", { roughness: .9 }), 0, 1.9, -3.95, 0, 0, P59); bx(5.7, 2.7, .08, 0x5a3a24, 0, 1.9, -3.99, P59); bx(5.4, .1, .2, 0x5a3a24, 0, .66, -3.85, P59);
  const d59 = grp(P59, 2.6, 0, -1.0); bx(2.2, .1, 1.1, 0x6a4a2e, 0, 1.3, 0, d59); bx(2.0, 1.2, 1.0, 0x5a3e28, 0, .65, 0, d59); sheet(d59, .5, .65, "notes", -.4, 1.36, 0, .2); lampB(d59, .7, 1.35, -.2).scale.setScalar(1.1);
  bx(1.4, 2.6, .5, 0x4a3020, -4.6, 1.3, -3.6, P59); for (let i = 0; i < 8; i++) bx(.15, .44, .36, [0x8a3a32, 0x2a4a6a, 0x6a6a3a][i % 3], -5.1 + i * .15, 1.9, -3.5, P59);
  const d24 = grp(P24, 0, 0, -2.4); bx(3.6, .1, 1.3, 0xe8e4dc, 0, 1.3, 0, d24); for (const x of [-1.7, 1.7]) bx(.1, 1.3, 1.2, 0xb8b8b8, x, .65, 0, d24);
  for (const [x, ry, key] of [[-.8, .18, "scr1"], [.8, -.18, "scr2"]]) { const m = grp(d24, x, 1.36, -.25, ry); bx(.12, .5, .12, 0x2a2a2e, 0, .25, -.05, m); rb(1.4, .85, .08, .03, 0x1a1a1e, 0, .85, 0, m); plane(1.32, .76, lateE(key, 1.0), 0, .85, .045, 0, 0, m); }
  bx(.9, .04, .3, 0x2a2a2e, 0, 1.37, .25, d24);
  plane(2.4, 1.6, lateM("poster", { roughness: .7 }), -3.2, 2.0, -3.95, 0, 0, P24); bx(2.5, 1.7, .05, 0x2a2a2e, -3.2, 2.0, -3.98, P24);
  WINS.off = windowB(OFF, 3.4, 2.0, -3.96, 0, 1.6, 1.3, { frame: 0xe8e4d8 }); }

// ================================================================ THE DESK OF DOCUMENTS (x 900, z -3000)
const DX = 900, DZ = -3000, DESK = deskB(WORLD, DX, DZ, 22, 13);
const dk = (x, y, z) => [DX + x, y, DZ + z];
const DOC = {};
for (const [k, w, h, x, z, rz] of [["journal", 4.2, 5.6, -7.0, -2.6, .04], ["code", 4.8, 3.4, -1.4, -3.4, -.03], ["graph", 6.4, 3.8, 5.6, -3.0, .02], ["world", 6.8, 3.6, -6.4, 3.0, -.02],
  ["prnD", 4.2, 3.3, 1.0, 2.8, .03], ["horns2", 5.0, 3.2, 7.4, 3.2, -.04]]) DOC[k] = sheet(DESK, w, h, k, x, .012, z, rz);
const GCOVER = plane(1, 1, pm(0xefe7d4, { roughness: .8 }), 0, .02, 0, -Math.PI / 2, 0, DESK); GCOVER.visible = false;   // hides the graph's curve until it is drawn
const PINS = [[-1.35, -.85], [-2.02, -.68], [2.78, .84], [-1.26, -.36]].map(([x, z]) => { const g = grp(DESK, -6.4 + x, 0, 3.0 + z); rod([0, 0, 0], [0, .5, 0], .03, 0x8a8a8a, g); const b = new THREE.Mesh(new THREE.SphereGeometry(.13, 10, 8), pm(0xd8302a, { roughness: .4 })); b.position.y = .55; g.add(b); g.visible = false; return g; });
const LAMPD = lampB(DESK, 9.6, 0, -5.4); LAMPD.scale.setScalar(2.0);
// 3D bars: the six readings (6 E Q U J 5) and the fifty channels
const BARM = new THREE.MeshStandardMaterial({ color: 0x5ac8ff, roughness: .4, emissive: 0x1a6aa8, emissiveIntensity: .4 });
const BARH = new THREE.MeshStandardMaterial({ color: 0xff6a4a, roughness: .4, emissive: 0xa83a2a, emissiveIntensity: .5 });
const BARS6 = grp(DESK, 1.4, 0, 2.6);
const READ = [6, 14, 26, 30, 19, 5];
const B6 = READ.map((v, i) => { const g = grp(BARS6, -2.5 + i * 1.0, 0, 0); const b = rb(.7, 1, .7, .08, i === 3 ? BARH : BARM, 0, .5, 0, g); g.userData.b = b; const lab = plane(.7, .7, lateM("ch" + i, { roughness: .7 }), 0, .015, .75, -Math.PI / 2, 0, g); return g; });
const BARS50 = grp(DESK, 1.4, 0, -2.2);
const B50 = [...Array(50)].map((_, i) => { const b = bx(.12, 1, .3, 0x5ac8ff, -3.6 + i * .147, .5, 0, BARS50, false); b.material = i === 1 ? BARH : BARM; return b; });
const ARCH = grp(DESK, 1.0, 0, 2.8);                   // today: the printout kept flat under glass, in a frame
{ rb(4.8, .16, 3.9, .04, 0x2a2420, 0, .08, 0, ARCH); const gl = plane(4.4, 3.5, new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: .1, roughness: .05, metalness: .6 }), 0, .2, 0, -Math.PI / 2, 0, ARCH);
  plane(4.2, 3.3, lateM("prnW", { roughness: .85 }), 0, .17, 0, -Math.PI / 2, 0, ARCH); plane(1.6, .4, lateM("tag", { roughness: .8 }), 1.4, .02, 2.4, -Math.PI / 2, 0, ARCH); }
ARCH.visible = false;

// ================================================================ SPACE (x 9000)
const SX = 9000, SPACE = grp(WORLD, SX, 0, 0);
const sp3 = (x, y, z) => [SX + x, y, z];
const EARTH = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), lateM("globe", { roughness: .7 })); EARTH.position.set(0, 0, 0); SPACE.add(EARTH);
const ATMO = new THREE.Mesh(new THREE.SphereGeometry(10.4, 48, 32), addM(0x5aa0ff, .25)); ATMO.material.side = THREE.BackSide; SPACE.add(ATMO);
const ATOM = grp(SPACE, 0, 0, 0);                      // a toy hydrogen atom: a proton and its electron on a ring
{ ATOM.add(new THREE.Mesh(new THREE.SphereGeometry(1, 20, 14), pm(0xff7a5a, { emissive: 0xaa3a2a, emissiveIntensity: .6, roughness: .4 })));
  const orb = new THREE.Mesh(new THREE.TorusGeometry(3.4, .04, 6, 64), addM(0x8ad8ff, .6)); ATOM.add(orb); ATOM.userData.orb = orb;
  const e = new THREE.Mesh(new THREE.SphereGeometry(.35, 12, 10), pm(0x8ae0ff, { emissive: 0x4ab8ff, emissiveIntensity: 1.2 })); ATOM.add(e); ATOM.userData.e = e;
  const g = new THREE.Mesh(new THREE.SphereGeometry(2.2, 16, 12), addM(0xff9a7a, .18)); ATOM.add(g); }
const PLANET = grp(SPACE); { PLANET.add(new THREE.Mesh(new THREE.SphereGeometry(4, 32, 24), pm(0x8a6aa8, { roughness: .8 }))); const st = new THREE.Mesh(new THREE.SphereGeometry(3, 20, 14), glow(0xffe0a0, 1.6)); st.position.set(18, 6, -30); PLANET.add(st);
  const sg = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ map: haloT, color: 0xffd890, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); sg.position.copy(st.position); PLANET.add(sg); PLANET.userData.glow = sg; }
// cold hydrogen clouds: soft blue puffs, one instanced pool
const CL_N = 220, clM = new THREE.MeshBasicMaterial({ color: 0x4a8adf, transparent: true, opacity: .1, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
const CLOUDS = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 8), clM, CL_N); CLOUDS.frustumCulled = false; SPACE.add(CLOUDS);
const CLC = [[0, 0, 0, 1], [-60, 20, -80, .8], [70, -15, -110, .9], [-30, -30, -160, 1.1]];
{ for (let i = 0; i < CL_N; i++) { const c = CLC[i % 4], r = 22 * c[3], a = hash(i * 1.7) * 6.283, b = (hash(i * 2.3) - .5) * 2, d = hash(i * 3.1) ** .7 * r;
    M4.compose(PP.set(c[0] + Math.cos(a) * d, c[1] + b * d * .5, c[2] + Math.sin(a) * d), Q.identity(), SC.setScalar(5 + hash(i * 5.7) * 9)); CLOUDS.setMatrixAt(i, M4); } }
const HOT = new THREE.Mesh(new THREE.SphereGeometry(16, 24, 16), addM(0x9ae8ff, 0)); SPACE.add(HOT);   // the cloud lit up
const HOTG = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), new THREE.MeshBasicMaterial({ map: haloT, color: 0x8ae0ff, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); SPACE.add(HOTG);
const MAG = grp(SPACE, 0, 0, 0);                       // a magnetar: a tiny dead star, its field lines, its flare
{ MAG.add(new THREE.Mesh(new THREE.SphereGeometry(1.4, 20, 14), glow(0xe8f4ff, 1.4)));
  const g = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), new THREE.MeshBasicMaterial({ map: haloT, color: 0xa8c8ff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); MAG.add(g); MAG.userData.g = g;
  const loops = grp(MAG); MAG.userData.loops = loops; for (let i = 0; i < 6; i++) { const l = new THREE.Mesh(new THREE.TorusGeometry(3.2 + (i % 3) * 1.3, .05, 5, 48), addM(0xb88aff, .5)); l.rotation.y = i / 6 * Math.PI; l.position.x = 0; loops.add(l); }
  const jets = grp(MAG); MAG.userData.jets = jets; for (const s of [-1, 1]) { const j = new THREE.Mesh(new THREE.ConeGeometry(1.4, 26, 16, 1, true), addM(0xd8f0ff, .5)); j.position.y = s * 13.5; if (s > 0) j.rotation.z = Math.PI; jets.add(j); } }
const FLARE = new THREE.Mesh(new THREE.CylinderGeometry(.8, 6, 1, 20, 1, true), addM(0xe8f4ff, .5)); FLARE.material.side = DS; SPACE.add(FLARE);   // the burst, stretched toward the cloud
const SWEEP = new THREE.Mesh(new THREE.ConeGeometry(13, 300, 24, 1, true), addM(0xbfe8ff, .12));
const LHS = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshBasicMaterial({ map: haloT, color: 0xd8f0ff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); SPACE.add(LHS); SWEEP.material.side = DS; SPACE.add(SWEEP);      // a lighthouse beam
const SAT = grp(SPACE); { rb(1.2, 1.2, 1.6, .1, 0xd8c890, 0, 0, 0, SAT); for (const s of [-1, 1]) { const p = plane(3.2, 1.1, pm(0x2a3a7a, { metalness: .5, roughness: .3, side: DS }), s * 2.4, 0, 0, 0, 0, SAT); rod([s * .6, 0, 0], [s * .9, 0, 0], .05, 0x8a8a8a, SAT); }
  const d = new THREE.Mesh(new THREE.SphereGeometry(.7, 12, 8, 0, Math.PI * 2, 0, 1.1), pm(0xe8e8e8, { side: DS })); d.position.set(0, -.9, 0); d.rotation.x = Math.PI; SAT.add(d); }
const BEAMUP = new THREE.Mesh(new THREE.CylinderGeometry(.25, .25, 1, 10, 1, true), addM(0xff8a6a, .6)); SPACE.add(BEAMUP);
const COMETS = [0, 1].map((i) => { const g = grp(SPACE); ico(.9, 1, pm(0xd8e0e8, { flatShading: true, roughness: .6 }), 0, 0, 0, g); const c = new THREE.Mesh(new THREE.SphereGeometry(2.4, 16, 12), addM(0x9ad8ff, .3)); g.add(c);
  const tail = new THREE.Mesh(new THREE.ConeGeometry(2.2, 26, 16, 1, true), addM(0xa8e0ff, .18)); tail.material.side = DS; tail.rotation.z = Math.PI / 2; tail.position.x = 13; g.add(tail); return g; });
const VOY = grp(SPACE);                                // Voyager: the dish, the bus, the booms, the golden record
{ const dish = new THREE.Mesh(new THREE.SphereGeometry(2.4, 24, 10, 0, Math.PI * 2, 0, .75), pm(0xf0f0ea, { side: DS, roughness: .5 })); dish.rotation.x = Math.PI; dish.position.y = 1.9; VOY.add(dish);
  rod([0, .3, 0], [0, 2.2, 0], .08, 0xc8c8c8, VOY); const bus = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, .7, 10), pm(0x8a8a84, { metalness: .5, roughness: .4 })); VOY.add(bus);
  const rec = new THREE.Mesh(new THREE.CircleGeometry(.5, 24), lateM("record", { metalness: .8, roughness: .25, emissive: 0x6a4a10, emissiveIntensity: .3 })); rec.position.set(0, 0, 1.09); VOY.add(rec);
  rod([0, 0, 0], [-6.5, -.4, 0], .05, 0xa8a8a8, VOY); rod([0, 0, 0], [3.2, -2.6, 1.4], .07, 0xa8a8a8, VOY); cyl(.35, .35, 1.2, 0x5a5a5a, 3.4, -2.8, 1.5, 10, VOY);
  rod([0, 0, 0], [-2.6, -3.0, -1.4], .05, 0xa8a8a8, VOY); bx(.5, .5, .5, 0xc8a050, -2.8, -3.2, -1.5, VOY); }

// ================================================================ THE VLA, NEW MEXICO (x 12000)
const VX = 12000, VLA = grp(WORLD, VX, 0, 0);
const vl = (x, y, z) => [VX + x, y, z];
const DISHES = [];
{ const sand = pix(256, 256, (g, w, h) => { g.fillStyle = "#c8a878"; g.fillRect(0, 0, w, h); for (let k = 0; k < 500; k++) { g.fillStyle = `rgba(120,90,50,${hash(k) * .18})`; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 6, 3); } });
  plane(1600, 1600, new THREE.MeshStandardMaterial({ map: rep(sand, 60, 60), roughness: 1 }), 0, 0, 0, -Math.PI / 2, 0, VLA).receiveShadow = true;
  bx(800, .3, 2.2, 0x8a7a64, 0, .15, -4, VLA);
  for (let i = 0; i < 9; i++) { const x = -150 + hash(i * 3) * 300, z = -260 - hash(i * 5) * 160, s = 30 + hash(i * 7) * 40; const m = rb(s * 1.6, s * .35, s, s * .08, 0xa86a4a, x, s * .17, z, VLA); m.castShadow = false; }
  for (let i = 0; i < 6; i++) { const g = grp(VLA, -45 + i * 18, 0, -4); DISHES.push(g);
    bx(1.8, 6.5, 1.8, 0xf0eee8, 0, 3.25, 0, g); bx(3.4, 1.6, 2.6, 0xf0eee8, 0, 6.8, 0, g); const tilt = grp(g, 0, 7.6, 0); g.userData.tilt = tilt;
    const d = new THREE.Mesh(new THREE.SphereGeometry(7, 28, 10, 0, Math.PI * 2, 0, .62), pm(0xf4f2ec, { side: DS, roughness: .5 })); d.rotation.x = Math.PI; d.position.y = 6.6; d.castShadow = true; tilt.add(d);
    for (const a of [0, 2.1, 4.2]) rod([Math.cos(a) * 3.6, 1.8, Math.sin(a) * 3.6], [0, 4.4, 0], .07, 0xd8d8d0, tilt); bx(.5, .9, .5, 0xd8d8d0, 0, 4.6, 0, tilt); } }

const SETS = [FIELD, ROOM, HOME, OFF, DESK, SPACE, VLA, SKYN, BEAMG, BOX];

// ================================================================ PEOPLE
const SKIN = [0xf2c9a0, 0xe8b890, 0xf0c8a4, 0xe0b088, 0xf2cfae, 0xd8a47c, 0xc89070, 0xa8744c];
const EHM = makeBlock({ top: 0xe8e2d2, sleeve: 0xe8e2d2, vest: 0x5a6a4a, pants: 0x3a3a44, skin: SKIN[0], hair: "short", hairC: 0x4a3424, shoe: 0x2a2018, seed: 300 });
const TECH = makeBlock({ top: 0x4a6a8a, sleeve: 0x4a6a8a, pants: 0x3a3a3a, skin: SKIN[2], hair: "short", hairC: 0x8a6a3a, shoe: 0x2a2018, seed: 301 });
const VOL = makeBlock({ top: 0x8a5a3a, sleeve: 0x8a5a3a, pants: 0x3a3a44, skin: SKIN[1], hair: "short", hairC: 0x2a1e16, shoe: 0x2a2018, seed: 302, shirt: 0xe8e4d8 });
const PHY = [makeBlock({ top: 0x3a3a44, coat: 0x3a3a44, shirt: 0xe8e4d8, tie: 0x6a2a2a, pants: 0x2a2a30, skin: SKIN[0], hair: "short", hairC: 0x2a2018, shoe: 0x1a1a1a, seed: 310 }),
  makeBlock({ top: 0x5a4a3a, coat: 0x5a4a3a, shirt: 0xe8e4d8, tie: 0x2a3a6a, pants: 0x2a2a30, skin: SKIN[4], hair: "short", hairC: 0x6a5a4a, shoe: 0x1a1a1a, seed: 311 })];
const GRAY = makeBlock({ top: 0x6a4a34, coat: 0x6a4a34, pants: 0x4a4a52, skin: SKIN[0], hair: "short", hairC: 0x9a9a98, shoe: 0x2a2018, seed: 320 });
const MEN = makeBlock({ top: 0x2a4a7a, sleeve: 0x2a4a7a, pants: 0x3a3a44, skin: SKIN[5], hair: "short", hairC: 0x1a1410, shoe: 0x1a1a1a, seed: 330 });
const GOLFERS = [makeBlock({ top: 0xd84a4a, sleeve: 0xd84a4a, pants: 0xe8e0c8, skin: SKIN[3], hair: "short", hairC: 0x3a2a1a, shoe: 0xf0f0f0, seed: 340 }),
  makeBlock({ top: 0x4aa0d8, sleeve: 0x4aa0d8, pants: 0x3a3a44, skin: SKIN[6], hair: "bun", hairC: 0x2a1a10, shoe: 0xf0f0f0, seed: 341 })];
const WORK = [0, 1].map((i) => { const F = makeBlock({ top: 0xe87a2a, sleeve: 0xe87a2a, pants: 0x3a4a6a, skin: SKIN[i * 3], hair: "short", hairC: 0x3a2a1a, shoe: 0x3a2a1a, seed: 350 + i });
  const hh = rb(HW + .14, .22, HD + .14, .1, 0xf4d030, 0, HH + .1, 0, F.head); hh.frustumCulled = false; rb(HW + .3, .05, HD + .3, .02, 0xf4d030, 0, HH + .01, .02, F.head).frustumCulled = false; return F; });
const PEN = cyl(.035, .035, .34, 0xd8302a, 0, -.74, .12, 8, EHM.arm[1]); PEN.rotation.x = Math.PI / 2 - .4; PEN.frustumCulled = false;
const HELDM = lateM("prn0", { side: DS, roughness: .85, emissive: 0x3a3a3a });
function heldMap(tex) { if (!tex) return; setMap(HELDM, tex); if (HELDM.emissiveMap !== tex) { HELDM.emissiveMap = tex; HELDM.needsUpdate = true; } }
const HELD = plane(.9, .7, HELDM, 0, -.72, .34, -1.25, 0, EHM.arm[1]); HELD.frustumCulled = false;
const HANDG = grp(WORLD); HANDG.visible = false;
{ cyl(.022, .022, .5, 0xd8302a, 0, .27, 0, 10, HANDG); cyl(.007, .022, .045, 0x1a1a1a, 0, .02, 0, 10, HANDG); cyl(.026, .026, .09, 0xf2f2f2, 0, .5, 0, 10, HANDG);
  rb(.17, .16, .2, .06, SKIN[0], .02, .4, .05, HANDG); bx(.26, .26, 1.4, 0xe8e2d2, .02, .5, -.75, HANDG); }
const sheetPt = (px, py) => [HX + OPENP[0] + (px / 1024 - .5) * 1.05, 1.415, HZ + OPENP[2] - (.5 - py / 960) * .82];
function penAt(px, py, lift = 0, side = -1) { HANDG.visible = true; const p = sheetPt(px, py); HANDG.position.set(p[0], p[1] + lift, p[2]); HANDG.rotation.set(-.3, side * .5, side * .8); }
const CIRC = (c) => { const a = -Math.PI / 2 + c * Math.PI * 2.08; return [274 + Math.cos(a) * 34, 564 + Math.sin(a) * 128]; };
const CLUB = grp(GOLFERS[0].arm[1]); rod([0, -.7, .1], [0, -2.1, .4], .03, 0xb8b8c0, CLUB); bx(.12, .14, .3, 0x3a3a3a, 0, -2.15, .5, CLUB);
const PEOPLE = [EHM, TECH, VOL, ...PHY, GRAY, MEN, ...GOLFERS, ...WORK];

// ================================================================ the canvas textures (made after the fonts load)
const ROWS = 24, COLS = 20, SEQ = ["6", "E", "Q", "U", "J", "5"], SEQ0 = 11;    // the printout's grid; channel 2 climbs from row SEQ0
function cellAt(r, c) { if (c === 1 && r >= SEQ0 && r < SEQ0 + 6) return SEQ[r - SEQ0]; const h = hash(r * 31.7 + c * 7.3); return h < .58 ? " " : h < .9 ? "1" : h < .98 ? "2" : "3"; }
function drawPrint(g, w, h, o = {}) {        // o.rows: rows printed; o.circle 0..1; o.wow 0..1; o.hl: highlight the climbing column
  g.fillStyle = "#f2eee0"; g.fillRect(0, 0, w, h);
  g.fillStyle = "rgba(120,170,140,.28)"; for (let r = 0; r < ROWS; r += 2) g.fillRect(0, 60 + r * 36, w, 36);     // the green-bar paper
  g.fillStyle = "rgba(0,0,0,.18)"; for (let y = 20; y < h; y += 44) { g.beginPath(); g.arc(18, y, 7, 0, 7); g.fill(); g.beginPath(); g.arc(w - 18, y, 7, 0, 7); g.fill(); }
  g.font = MONO(26); g.textBaseline = "middle"; const x0 = 230, cw = 36;
  const nr = o.rows ?? ROWS;
  for (let r = 0; r < Math.min(nr, ROWS); r++) { const y = 78 + r * 36; g.fillStyle = "rgba(40,40,60,.75)"; g.fillText(`${String(Math.floor(r / 5) + 1).padStart(2, " ")}${String(r % 5)}`, 120, y);
    for (let c = 0; c < COLS; c++) { const ch = cellAt(r, c); const isS = c === 1 && r >= SEQ0 && r < SEQ0 + 6; g.fillStyle = isS && o.hl ? "#1a1a40" : "rgba(30,30,50,.82)"; if (isS) g.font = MONO(30); g.fillText(ch, x0 + c * cw, y); if (isS) g.font = MONO(26); } }
  g.fillStyle = "rgba(30,30,50,.6)"; g.font = MONO(20); g.fillText("CH  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19 20", x0 - 30, 36);
  const cx = x0 + cw + 8, cy = 78 + (SEQ0 + 2.5) * 36;
  if (o.circle > 0) { g.strokeStyle = "#d8231e"; g.lineWidth = 6; g.lineCap = "round"; g.beginPath(); for (let i = 0; i <= 80 * o.circle; i++) { const a = -Math.PI / 2 + i / 80 * Math.PI * 2.08, rr = 1 + .04 * Math.sin(i * .3); g.lineTo(cx + Math.cos(a) * 34 * rr, cy + Math.sin(a) * 128 * rr); } g.stroke(); }
  if (o.wow > 0) { g.save(); g.beginPath(); g.rect(0, 0, 40 + 150 * o.wow, h); g.clip(); g.fillStyle = "#d8231e"; g.font = `italic 700 58px ISerif, serif`; g.save(); g.translate(56, cy + 18); g.rotate(-.12); g.fillText("Wow!", 0, 0); g.restore(); g.restore(); }
}
// a few fixed printouts are cached; the animated ones (the circle being drawn, "Wow!" being written) share one canvas, redrawn
// only when what it shows changes
const PRDYN = [0, 1].map(() => pix(1024, 960, () => {})); const PRK = ["", ""];
function prnTex(o, slot = 0) {
  const q = { rows: o.rows ?? ROWS, hl: o.hl ? 1 : 0, circle: Math.round((o.circle ?? 0) * 48) / 48, wow: Math.round((o.wow ?? 0) * 24) / 24 };
  const key = JSON.stringify(q);
  if (!(q.circle % 1) && !(q.wow % 1) && (q.rows === ROWS || q.rows >= SEQ0)) return txt(`prn|${key}`, 1024, 960, (g, w, h) => drawPrint(g, w, h, q));
  const T = PRDYN[slot]; if (PRK[slot] !== key) { drawPrint(T.image.getContext("2d"), 1024, 960, q); T.needsUpdate = true; PRK[slot] = key; } return T;
}
function TEXTURES(T) {
  const SERIF = (s) => `${s}px ISerif, serif`;
  const paper = (g, w, h, c = "#ece4cf") => { g.fillStyle = c; g.fillRect(0, 0, w, h); for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(120,90,50,${hash(i) * .05})`; g.fillRect(hash(i * 3) * w, hash(i * 7) * h, 3 + hash(i * 5) * 20, 2); } };
  T.prn0 = prnTex({ hl: 0 }); T.prnW = prnTex({ circle: 1, wow: 1 }); T.prnD = prnTex({ hl: 1 }); T.prnS = prnTex({ rows: 18 });
  T.feed = txt("feed", 512, 512, (g, w, h) => { g.fillStyle = "#f2eee0"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(120,170,140,.3)"; for (let y = 0; y < h; y += 64) g.fillRect(0, y, w, 32);
    g.font = MONO(30); g.fillStyle = "rgba(30,30,50,.85)"; for (let r = 0; r < 16; r++) for (let c = 0; c < 12; c++) g.fillText(cellAt(r + 3, c + 2), 40 + c * 36, 24 + r * 32); });
  T.feed.wrapS = T.feed.wrapT = THREE.RepeatWrapping; T.feed.needsUpdate = true; T.stackTop = T.feed;
  T.clock = txt("clock", 256, 256, (g, w, h) => { g.fillStyle = "#f4f0e4"; g.beginPath(); g.arc(w / 2, h / 2, 124, 0, 7); g.fill();
    g.fillStyle = "#2a2418"; for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; g.fillRect(w / 2 + Math.sin(a) * 104 - 4, h / 2 - Math.cos(a) * 104 - 8, 8, 16); }
    const hand = (a, L, wd) => { g.save(); g.translate(w / 2, h / 2); g.rotate(a); g.fillRect(-wd / 2, -L, wd, L); g.restore(); };
    hand((11 + 16 / 60) / 12 * 6.283, 62, 12); hand(16 / 60 * 6.283, 94, 8); g.beginPath(); g.arc(w / 2, h / 2, 10, 0, 7); g.fill(); });
  T.sign = txt("sign", 512, 172, (g, w, h) => { g.fillStyle = "#2a3a5a"; g.fillRect(0, 0, w, h); g.fillStyle = "#f4f0e4"; g.textAlign = "center"; g.font = FONT(800, 54); g.fillText("BIG EAR", w / 2, 70); g.font = FONT(700, 30); g.fillText("RADIO OBSERVATORY", w / 2, 128); });
  T.journal = txt("journal", 600, 800, (g, w, h) => { paper(g, w, h, "#ece6d4"); g.fillStyle = "#1e1a16"; g.font = SERIF(40); g.fillText("A Journal of Physics", 40, 70); g.fillRect(40, 86, w - 80, 3);
    g.font = FONT(800, 34); g.fillText("SEARCHING FOR", 40, 150); g.fillText("INTERSTELLAR", 40, 192); g.fillText("COMMUNICATIONS", 40, 234); g.font = SERIF(26); g.fillText("Two physicists, 1959", 40, 276);
    g.fillStyle = "rgba(30,26,22,.4)"; for (let c = 0; c < 2; c++) for (let i = 0; i < 16; i++) g.fillRect(40 + c * 270, 320 + i * 26, 240 - hash(i + c) * 50, 8);
    g.strokeStyle = "#c8302a"; g.lineWidth = 5; g.beginPath(); g.ellipse(170, 560, 140, 34, 0, 0, 7); g.stroke(); g.fillStyle = "#1e1a16"; g.font = FONT(800, 30); g.fillText("1420 Mc/s", 92, 571);
    g.fillStyle = "rgba(30,26,22,.4)"; for (let i = 0; i < 6; i++) g.fillRect(40, 630 + i * 26, w - 80 - hash(i * 7) * 120, 8); });
  T.code = txt("code", 800, 560, (g, w, h) => { paper(g, w, h, "#efe8d4"); g.fillStyle = "#1e1a16"; g.font = FONT(800, 40); g.fillText("HOW LOUD?", 40, 70); g.fillRect(40, 86, w - 80, 3);
    const rows = [["(blank)", "quiet"], ["1  2  3 ... 9", "a little louder"], ["A  B  C ...", "10, 11, 12 ..."], ["U", "30 times the noise"]];
    rows.forEach(([a, b], i) => { g.font = MONO(40); g.fillStyle = i === 3 ? "#c8231e" : "#1e1a16"; g.fillText(a, 50, 170 + i * 96); g.font = SERIF(40); g.fillStyle = "#3a3028"; g.fillText(b, 400, 170 + i * 96); }); });
  T.graph = txt("graph", 1024, 608, (g, w, h) => { paper(g, w, h, "#f0e8d4"); g.strokeStyle = "rgba(60,90,140,.3)"; g.lineWidth = 1; for (let x = 80; x < w - 40; x += 48) { g.beginPath(); g.moveTo(x, 60); g.lineTo(x, h - 90); g.stroke(); } for (let y = 60; y < h - 80; y += 40) { g.beginPath(); g.moveTo(80, y); g.lineTo(w - 40, y); g.stroke(); }
    g.strokeStyle = "#1e1a16"; g.lineWidth = 4; g.beginPath(); g.moveTo(80, 50); g.lineTo(80, h - 90); g.lineTo(w - 40, h - 90); g.stroke();
    g.fillStyle = "#1e1a16"; g.font = MONO(26); g.fillText("0 s", 64, h - 50); g.fillText("36 s", w / 2 - 30, h - 50); g.fillText("72 s", w - 110, h - 50); g.font = FONT(800, 28); g.fillText("STRENGTH", 100, 44);
    const px = (i) => 80 + (i + .5) / 6 * (w - 120), py = (v) => h - 90 - v / 32 * (h - 170);
    g.strokeStyle = "#d8231e"; g.lineWidth = 6; g.beginPath(); for (let x = 0; x <= 1; x += .005) { const v = 31 * Math.exp(-(((x - .5) / .2) ** 2)); g.lineTo(80 + x * (w - 120), py(v)); } g.stroke();
    READ.forEach((v, i) => { g.fillStyle = "#1a3a7a"; g.beginPath(); g.arc(px(i), py(v), 11, 0, 7); g.fill(); g.font = MONO(34); g.fillText(SEQ[i], px(i) - 10, py(v) - 24); }); });
  T.world = txt("world", 1024, 544, (g, w, h) => { g.fillStyle = "#a8c0c8"; g.fillRect(0, 0, w, h); const P = (lon, lat) => [(lon + 180) / 360 * w, (90 - lat) / 180 * h];
    const land = (pts) => { g.fillStyle = "#e4d8b4"; g.beginPath(); pts.forEach(([lo, la], i) => { const [x, y] = P(lo, la); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath(); g.fill(); };
    land([[-165, 65], [-140, 70], [-95, 72], [-75, 62], [-60, 50], [-70, 42], [-80, 30], [-82, 25], [-97, 20], [-90, 15], [-83, 9], [-80, 8], [-105, 22], [-115, 30], [-124, 40], [-125, 50], [-150, 60]]);
    land([[-80, 10], [-62, 10], [-35, -6], [-40, -22], [-58, -38], [-70, -55], [-75, -45], [-72, -20], [-81, -5]]); land([[-55, 60], [-25, 70], [-20, 82], [-60, 82]]);
    land([[-10, 36], [-9, 44], [-2, 50], [8, 55], [20, 60], [30, 70], [60, 70], [100, 76], [140, 72], [170, 66], [160, 58], [140, 50], [130, 35], [120, 22], [108, 12], [100, 8], [95, 18], [80, 10], [72, 20], [60, 25], [50, 30], [35, 32], [28, 40], [15, 38], [5, 43]]);
    land([[-17, 21], [-5, 36], [10, 37], [32, 31], [43, 12], [51, 11], [40, -15], [32, -28], [20, -35], [12, -18], [10, 0], [-8, 5]]); land([[114, -22], [130, -12], [143, -11], [153, -27], [150, -38], [140, -38], [130, -32], [115, -34]]);
    land([[144.5, -40.6], [148.3, -40.8], [148, -43.5], [146, -43.6]]); land([[-67.3, 18.5], [-65.6, 18.5], [-65.6, 18.0], [-67.2, 17.9]]);
    g.strokeStyle = "rgba(60,80,90,.25)"; g.lineWidth = 2; for (let i = 0; i <= 12; i++) { g.beginPath(); g.moveTo(i * w / 12, 0); g.lineTo(i * w / 12, h); g.stroke(); } for (let i = 0; i <= 6; i++) { g.beginPath(); g.moveTo(0, i * h / 6); g.lineTo(w, i * h / 6); g.stroke(); }
    g.fillStyle = "#2a2418"; g.font = FONT(800, 18); for (const [t, lo, la] of [["OHIO", -83, 40], ["MASSACHUSETTS", -71.5, 42.5], ["NEW MEXICO", -107, 34], ["TASMANIA", 147, -42], ["PUERTO RICO", -66.5, 18.2]]) { const [x, y] = P(lo, la); g.fillText(t, x + 10, y - 8); }
    const [ox, oy] = P(-83, 40); g.fillStyle = "#2a2418"; g.beginPath(); g.arc(ox, oy, 6, 0, 7); g.fill(); });
  T.horns2 = txt("horns2", 800, 512, (g, w, h) => { paper(g, w, h); g.fillStyle = "#1e1a16"; g.font = FONT(800, 30); g.fillText("HORN A", 40, 70); g.fillText("HORN B", 40, 300);
    for (const [y0, peak] of [[230, 1], [460, 0]]) { g.strokeStyle = "#1e1a16"; g.lineWidth = 3; g.beginPath(); g.moveTo(40, y0); g.lineTo(w - 40, y0); g.stroke(); g.strokeStyle = peak ? "#d8231e" : "#3a3a5a"; g.lineWidth = 5; g.beginPath();
      for (let x = 0; x <= 1; x += .005) { const v = peak ? 130 * Math.exp(-(((x - .3) / .07) ** 2)) : 0; g.lineTo(40 + x * (w - 80), y0 - v - Math.sin(x * 140) * 3); } g.stroke(); }
    g.fillStyle = "#3a3a5a"; g.font = FONT(800, 80); g.fillText("?", 560, 440); });
  T.board = txt("board", 1024, 456, (g, w, h) => { g.fillStyle = "#24382c"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(255,255,255,.05)"; for (let i = 0; i < 60; i++) g.fillRect(hash(i) * w, hash(i * 3) * h, 120, 30);
    g.strokeStyle = "rgba(240,240,230,.85)"; g.fillStyle = "rgba(240,240,230,.9)"; g.lineWidth = 4; g.beginPath(); g.arc(230, 230, 26, 0, 7); g.stroke(); g.beginPath(); g.ellipse(230, 230, 120, 90, 0, 0, 7); g.stroke(); g.beginPath(); g.arc(350, 230, 12, 0, 7); g.fill();
    g.font = FONT(700, 60); g.fillText("H", 210, 252); g.font = FONT(700, 72); g.fillText("1420 MHz", 520, 190); g.font = FONT(700, 44); g.fillText("= 21 cm", 560, 270); g.fillText("?  ->  !", 600, 360); });
  T.scr1 = txt("scr1", 512, 296, (g, w, h) => { g.fillStyle = "#0e1420"; g.fillRect(0, 0, w, h); g.fillStyle = "#8ac8ff"; g.font = MONO(20); g.fillText("ARECIBO  ·  DRIFT SCAN  ·  2020", 20, 32);
    g.strokeStyle = "#5ae0a8"; g.lineWidth = 3; g.beginPath(); for (let x = 0; x < w - 40; x += 2) { const v = 220 - hash(x * 1.3) * 14 - 120 * Math.exp(-(((x - 250) / 6) ** 2)); x ? g.lineTo(20 + x, v) : g.moveTo(20, v); } g.stroke(); g.fillStyle = "#ffd25a"; g.fillText("1420 MHz", 220, 270); });
  T.scr2 = txt("scr2", 512, 296, (g, w, h) => { g.fillStyle = "#0e1420"; g.fillRect(0, 0, w, h); g.fillStyle = "#8ac8ff"; g.font = MONO(20); g.fillText("COLD HYDROGEN CLOUDS", 20, 32);
    for (let i = 0; i < 26; i++) { const x = 40 + hash(i) * 430, y = 70 + hash(i * 3) * 190, r = 8 + hash(i * 5) * 22, gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, "rgba(90,170,255,.9)"); gr.addColorStop(1, "rgba(90,170,255,0)"); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); } });
  T.poster = txt("poster", 512, 340, (g, w, h) => { g.fillStyle = "#1e3a2a"; g.fillRect(0, 0, w, h); g.fillStyle = "#2a5a3a"; for (let i = 0; i < 30; i++) { g.beginPath(); g.arc(hash(i) * w, h * .7 + hash(i * 3) * 80, 40 + hash(i * 5) * 40, 0, 7); g.fill(); }
    g.fillStyle = "#c8ccd0"; g.beginPath(); g.ellipse(w / 2, h * .72, 190, 46, 0, 0, 7); g.fill(); g.fillStyle = "#8a9098"; g.beginPath(); g.ellipse(w / 2, h * .72, 170, 36, 0, 0, 7); g.fill();
    g.strokeStyle = "#e8e8e8"; g.lineWidth = 4; for (const x of [-150, 0, 150]) { g.beginPath(); g.moveTo(w / 2 + x, h * .72 - 10); g.lineTo(w / 2 + x * .9, 70); g.stroke(); } g.fillStyle = "#e8e8e8"; g.fillRect(w / 2 - 70, 110, 140, 30);
    g.font = FONT(800, 30); g.fillText("ARECIBO", 30, 46); });
  T.globe = txt("globe", 1024, 512, (g, w, h) => { g.fillStyle = "#1a4a8a"; g.fillRect(0, 0, w, h); const blob = (cx, cy, rx, ry, c, s) => { g.fillStyle = c; g.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * 6.283, r = 1 + (hash(Math.round(a * 3) + s) - .5) * .5; g.lineTo(cx + Math.cos(a) * rx * r, cy + Math.sin(a) * ry * r); } g.fill(); };
    blob(250, 170, 130, 80, "#4a7a3a", 1); blob(300, 340, 60, 110, "#4a7a3a", 2); blob(560, 150, 220, 70, "#4a7a3a", 3); blob(540, 300, 80, 100, "#b8a070", 4); blob(850, 360, 70, 40, "#b8a070", 5);
    g.fillStyle = "#eef4f8"; g.fillRect(0, 0, w, 26); g.fillRect(0, h - 40, w, 40); g.filter = "blur(5px)"; g.fillStyle = "rgba(255,255,255,.5)"; for (let i = 0; i < 70; i++) { g.beginPath(); g.ellipse(hash(i) * w, 50 + hash(i * 3) * (h - 100), 20 + hash(i * 7) * 60, 6 + hash(i * 9) * 8, 0, 0, 7); g.fill(); } g.filter = "none"; });
  T.record = txt("record", 256, 256, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h / 2, 10, w / 2, h / 2, w / 2); gr.addColorStop(0, "#f8d870"); gr.addColorStop(1, "#b8862a"); g.fillStyle = gr; g.beginPath(); g.arc(w / 2, h / 2, w / 2 - 2, 0, 7); g.fill();
    g.strokeStyle = "rgba(90,60,10,.35)"; g.lineWidth = 1; for (let r = 30; r < 124; r += 4) { g.beginPath(); g.arc(w / 2, h / 2, r, 0, 7); g.stroke(); } g.fillStyle = "#8a6a20"; g.beginPath(); g.arc(w / 2, h / 2, 8, 0, 7); g.fill(); });
  T.tag = txt("tag", 400, 100, (g, w, h) => { g.fillStyle = "#f4f0e4"; g.fillRect(0, 0, w, h); g.fillStyle = "#2a2418"; g.font = FONT(800, 26); g.fillText("WOW! SIGNAL PRINTOUT", 18, 40); g.font = FONT(700, 22); g.fillText("Big Ear, August 1977", 18, 76); });
  T.notes = txt("notes", 256, 330, (g, w, h) => { paper(g, w, h, "#ece4cf"); g.strokeStyle = "rgba(40,40,90,.6)"; g.lineWidth = 3; for (let i = 0; i < 12; i++) { g.beginPath(); g.moveTo(20, 40 + i * 22); for (let x = 20; x < w - 20 - hash(i) * 60; x += 12) g.lineTo(x, 40 + i * 22 + Math.sin(x * .4 + i) * 3); g.stroke(); } });
  for (let i = 0; i < 6; i++) T["ch" + i] = txt("ch" + i, 128, 128, (g, w, h) => { g.fillStyle = "#efe7d4"; g.fillRect(0, 0, w, h); g.fillStyle = i === 3 ? "#c8231e" : "#1e1a16"; g.font = MONO(84); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(SEQ[i], w / 2, h / 2 + 4); });
  Object.assign(LATEX, T);
}

// ================================================================ LOOKS
Object.assign(LOOKS, {
  night: { fog: [0x0c1428, 160, 900], sky: [0x02050e, 0x0e1a36, 0x0a101c], hemi: [0x8a9ad8, 0x141822, 1.25], sun: [0xa8b8f0, 1.15, [.3, .8, .45]], g: { uSat: .9, uCool: .12, uVig: .45, uGrain: .045 }, bloom: .55, bth: .6, stars: .5 },
  dusk: { fog: [0xb48a80, 240, 1000], sky: [0x23345e, 0xe8946a, 0xc89a88], hemi: [0xf0d0c0, 0x3a3a40, 1.0], sun: [0xffa070, 1.7, [-.8, .2, .35]], g: { uSat: 1.0, uWarm: .08, uVig: .36, uGrain: .03 }, bloom: .32, bth: .8 },
  day: { fog: [0xc8d8e6, 300, 1100], sky: [0x3a6ab8, 0xa8c8e8, 0xd8e4ee], hemi: [0xeef4ff, 0x4a5a3a, 1.0], sun: [0xfff0dc, 1.9, [.5, .6, .35]], g: { uSat: 1.0, uVig: .28, uGrain: .03 }, bloom: .28, bth: .85 },
  summer: { fog: [0xc8d8c8, 260, 1100], sky: [0x3a74c0, 0xa8cce4, 0xd8e8e8], hemi: [0xf0f8e8, 0x4a6a3a, 1.05], sun: [0xfff4e0, 1.9, [.5, .6, .4]], g: { uSat: 1.05, uVig: .28, uGrain: .03 }, bloom: .28, bth: .85 },
  room: { fog: [0x101418, 14, 40], sky: null, hemi: [0xe8f0ff, 0x3a3a3a, .85], sun: [0xf0f4ff, .7, [-.3, 1, .4]], g: { uSat: .9, uCool: .05, uVig: .42, uGrain: .045 }, bloom: .42, bth: .72 },
  roomN: { fog: [0x0a0c12, 12, 36], sky: null, hemi: [0x8a98c8, 0x1a1a22, .55], sun: [0xa8b8e8, .35, [-.3, 1, .4]], g: { uSat: .85, uCool: .12, uVig: .5, uGrain: .05 }, bloom: .5, bth: .6 },
  kitchen: { fog: [0x1a120c, 12, 34], sky: null, hemi: [0xffe0c0, 0x3a2a1a, .75], sun: [0xffd8a8, .5, [-.4, 1, .3]], g: { uSat: .95, uWarm: .12, uVig: .45, uGrain: .045 }, bloom: .45, bth: .7 },
  office59: { fog: [0x1a1410, 14, 40], sky: null, hemi: [0xffe8cc, 0x4a3a2a, .8], sun: [0xfff0d8, .8, [-.9, .5, .2]], g: { uSat: .85, uWarm: .08, uVig: .45, uGrain: .045, uSepia: .18 }, bloom: .4, bth: .7 },
  lab: { fog: [0x101420, 14, 40], sky: null, hemi: [0xdce8ff, 0x2a2a34, .8], sun: [0xe8f0ff, .6, [-.6, .8, .3]], g: { uSat: .95, uCool: .06, uVig: .4, uGrain: .035 }, bloom: .45, bth: .7 },
  desk: { fog: [0x0a0806, 14, 60], sky: null, hemi: [0x8a7058, 0x140e0a, .55], sun: [0xffe0b8, .9, [-.3, 1, .4]], g: { uSat: .9, uWarm: .12, uVig: .5, uGrain: .04 }, bloom: .4 },
  space: { fog: [0x000000, 2000, 4000], sky: [0x000003, 0x01020a, 0x000000], hemi: [0x203050, 0x000000, .25], sun: [0xffffff, 2.4, [-1, .3, .5]], g: { uSat: 1.0, uVig: .4, uGrain: .03 }, bloom: .65, bth: .55, stars: 1.0 },
  desert: { fog: [0xe0c8a8, 300, 1200], sky: [0x3a6ab8, 0xb8d0e8, 0xe8dcc8], hemi: [0xfff0e0, 0x8a6a4a, 1.0], sun: [0xfff0d8, 2.0, [.4, .6, .5]], g: { uSat: 1.0, uWarm: .05, uVig: .3, uGrain: .03 }, bloom: .28, bth: .85 },
  dnight: { fog: [0x101420, 200, 900], sky: [0x02040c, 0x101c38, 0x1a1a26], hemi: [0x9aa8d8, 0x2a2420, 1.15], sun: [0xb0c0f0, 1.0, [.3, .8, .5]], g: { uSat: .88, uCool: .12, uVig: .45, uGrain: .045 }, bloom: .55, bth: .6, stars: .8 },
  archive: { fog: [0x080808, 14, 60], sky: null, hemi: [0x9aa0b0, 0x101014, .5], sun: [0xf0f4ff, .7, [.1, 1, .2]], g: { uSat: .9, uVig: .55, uGrain: .035 }, bloom: .4 },
});

// ================================================================ per-shot reset and helpers
function RESET() {
  baseReset();
  SETS.forEach((s) => (s.visible = false)); ringsOff(); SKYN.quaternion.identity(); SKYN.visible = false; BEAMG.visible = false;
  EAR.visible = true; GOLF.visible = false; CRANE.visible = false; P59.visible = false; P24.visible = false; ARCH.visible = false; GCOVER.visible = false;
  flatTilt(.5); FLATCOLS.forEach((c) => { c.visible = true; c.position.y = 0; c.rotation.x = 0; }); HORN.forEach((h) => (h.children[0].material.emissiveIntensity = 0)); CABLE.visible = false;
  HUT.userData.win.forEach((w) => (w.material.emissiveIntensity = 1.1)); CAR.visible = true; PINS.forEach((p) => (p.visible = false));
  B6.forEach((g) => { g.userData.b.scale.y = 1; g.userData.b.position.y = .5; }); BARS6.visible = false; BARS50.visible = false; B50.forEach((b) => { b.scale.y = .2; b.position.y = .1; });
  PEN.visible = false; HELD.visible = false; HELD.scale.y = 1; HANDG.visible = false; CLUB.visible = false; BOX.visible = false; swing(HDOOR, 0); LATEX.prn0 && setMap(OPENM, LATEX.prn0); for (const k in DOC) DOC[k].visible = true; LAMPD.visible = true;
  winSky(WINS.room, WIN_N); winSky(WINS.home, WIN_N); winSky(WINS.off, WIN_D);
  [EARTH, ATMO, ATOM, PLANET, CLOUDS, HOT, HOTG, MAG, FLARE, SWEEP, LHS, SAT, BEAMUP, VOY, ...COMETS].forEach((o) => (o.visible = false)); ATMO.material.opacity = .25; HOT.material.opacity = 0; HOTG.material.opacity = 0; clM.opacity = .1;
  PRN.userData.paper.material.map && (PRN.userData.paper.material.map.offset.y = 0); stackH(.4); RACKL.forEach((l, i) => (l.material.emissiveIntensity = 1.6));
  DISHES.forEach((g) => (g.userData.tilt.rotation.x = -.5)); SHADOW_EXT = 14; grade.uniforms.uFlash.value = 0; skyU.uGlow.value = 0; skyU.uStars.value = 0;
}
function field(k, o = {}) { use(FIELD); look(k); GY = () => 0; SHADOW_EXT = o.shadow ?? 80; if (LOOKS[k].stars) skyU.uStars.value = LOOKS[k].stars;
  if (k === "night" || k === "dnight") nsky(1, o.sky ?? {}); }
function roomSet(k = "room") { use(ROOM); look(k); SHADOW_EXT = 9; pl(PL[0], RX + 1.2, 2.9, RZ - 1.2, k === "roomN" ? 2.2 : .8, 0xb8c8ff, 7); winSky(WINS.room, k === "roomN" ? WIN_N : WIN_D); RACKL.forEach((l, i) => (l.material.emissiveIntensity = hash(i * 3 + Math.floor(NOW * 3)) > .4 ? 1.8 : .15)); }
function homeSet() { use(HOME); look("kitchen"); SHADOW_EXT = 8; pl(PL[0], HX + .4, 2.6, HZ - .6, 5.5, 0xffc880, 7); }
function offSet(y) { use(OFF); SHADOW_EXT = 9; if (y === 59) { P59.visible = true; look("office59"); } else { P24.visible = true; look("lab"); pl(PL[0], OX, 2.1, OZ - 2.0, 2.2, 0x8ab8ff, 4); } }
function deskLight(x, z, k = 1) { use(DESK); look("desk"); lamp.position.set(x + 2.5, 9, z + 3); lamp.target.position.set(x, 0, z); lamp.color.set(0xffd8a8); lamp.angle = .55; lamp.penumbra = .7; lamp.distance = 30; lamp.decay = 1; lamp.intensity = 34 * k; SHADOW_EXT = 12; }
function space(o = {}) { use(SPACE); look("space"); skyU.uStars.value = 1; SKYN.visible = true; nsky(1, { mw: o.mw ?? 1 }); SHADOW_EXT = 40; }
function vlaSet(k) { use(VLA); look(k); GY = () => 0; SHADOW_EXT = 60; if (k === "dnight") { skyU.uStars.value = .8; nsky(1, { mw: .9 }); } }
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
function sitS(F, x, z, ry, seat, o = {}) { applyB(F, poseB({ x, z, ry, y: seat - (LEG - .22) * F.sc, abs: true, lean: o.lean ?? -.05, hy: o.hy ?? 0, hp: o.hp ?? 0, a: o.a ?? [[.5, .06], [.5, .06]], l: [Math.PI / 2, Math.PI / 2] })); }
const SEAT = 1.0;
function ehmSit(t, o = {}) {           // Ehman at the kitchen table, reading (o.read), or with the pen up (o.pen 0..1)
  showB(EHM, true); const pg = o.page ? Math.max(0, Math.sin(t * 1.3)) * .25 : 0, pen = o.pen ?? 0;
  sitS(EHM, HX, HZ - 2.05, 0, SEAT, { lean: o.lean ?? .12, hp: o.hp ?? .38, hy: o.hy ?? 0, a: [[lerp(.75, 1.05, pg), .14], [lerp(.8, 1.15, pen) + (o.lift ?? 0), .1 + pen * .06]] });
  PEN.visible = pen > 0;
}
// the wave's route: down from Sagittarius, off the flat reflector, across the floor, off the curved wall, into the horns
const WSKY = [0, 160, 420], WFLAT = [0, 15, -50], WPARA = [0, 9, 66], WHORN = [-1.8, 2.0, -43.5];
const WAVE_PTS = [WSKY, WFLAT, WPARA, WHORN];
function wave(k, o = {}) { wavePath(o.pts ?? WAVE_PTS, k, { n: o.n ?? 14, gap: o.gap ?? .028, s: o.s ?? 5, shrink: o.shrink ?? .12, op: o.op ?? .85 }); }
function hornGlow(k, i = 0) { HORN[i].children[0].material.emissiveIntensity = k; }
function printTo(o) { setMap(OPENM, prnTex(o)); }
const noDocs = () => { for (const k in DOC) DOC[k].visible = false; };

// ================================================================ SHOTS
const SHOTS = {
  // ---- cold open: 11:16 pm in the field; the signal; the printout; Wow!; never again
  o_field(u, d, t) {
    field("night", { sky: { mw: 1 } }); const k = sm(clamp(u / d)); drift(.02 - u * .002);
    setCam(mix3([F2(-150, -95), F2(70, 80), F2(170, 150)], [F2(-110, -70), F2(42, 50), F2(118, 105)], k), [10, F2(14, 18), -10], F2(46, 64), t, .004);
  },
  o_ctrl(u, d, t) {
    roomSet("roomN"); stackH(.3); const k = sm(clamp(u / d)); PRN.userData.head.position.x = Math.sin(t * 9) * .6;
    setCam(mix3(rm(3.6, 1.9, 3.6), rm(2.6, 1.75, 2.6), k), rm(-.6, 1.3, -2.4), F2(50, 64), t, .003);
  },
  o_wave(u, d, t) {
    field("night", { sky: { mw: 1 } }); wave(ss(u, .1, d * .95) * 1.25, { s: 9, op: 1 }); beam(1, { k: .7 });
    const k = sm(clamp(u / d)); setCam(mix3([F2(-96, -70), 26, F2(-6, 4)], [F2(-86, -62), 22, F2(4, 12)], k), [0, F2(18, 22), 14], F2(52, 66), t, .004);
  },
  o_horn(u, d, t) {
    field("night"); const k = sm(clamp(u / d)); wave(.82 + ss(u, 0, d * .8) * .34, { n: 10 }); hornGlow(1.6 * ss(u, 1.2, 2.2) * (.8 + .2 * Math.sin(t * 20)));
    CABLE.visible = true; CABLE.material.opacity = .7 * ss(u, 2.0, 3.0);
    setCam(mix3([-9, 3.2, -33], [-7, 2.8, -36.5], k), [-1.4, 1.9, -45], F2(44, 58), t, .004);
  },
  o_printer(u, d, t) {
    roomSet("roomN"); PRN.userData.head.position.x = Math.sin(t * 14) * .6; PRN.userData.paper.material.map && (PRN.userData.paper.material.map.offset.y = -u * .35);
    const k = sm(clamp(u / d)); setCam(mix3(rm(3.4, 2.3, -.4), rm(2.8, 2.05, -1.2), k), rm(1.8, 1.4, -2.7), F2(44, 60), t, .003);
  },
  o_code(u, d, t) {                    // the column climbs: 6 E Q U J 5 appear one by one (marks from the word times)
    deskLight(1.0, DZ + 2.8, 1.0); const n = [0, .55, .9, 1.27, 1.63, 2.0].filter((x) => u >= x).length; setMap(DOC.prnD.material, prnTex({ rows: SEQ0 + n, hl: 1 }));
    const k = sm(clamp(u / d)), c = dk(-.35, 0, 2.95); setCam([c[0] + F2(.2, .1), F2(3.0, 3.6) - k * .5, c[2] + F2(1.9, 1.4)], c, F2(36, 50), t, .002);
  },
  o_ehman(u, d, t) {
    homeSet(); ehmSit(t, { page: true }); faceB(EHM, { e: "open", b: "n", m: "flat", look: 0 }); printTo({ hl: 0 });
    const k = sm(clamp(u / d)), f = at(EHM); frame(mix3([f[0] + 2.6, f[1] + .5, f[2] + 4.0], [f[0] + 1.8, f[1] + .3, f[2] + 3.0], k), [f[0], f[1] - .25, f[2]], F2(40, 54), t, .003, F2(-.25, 0), F2(.02, -.12)); keyOn(EHM, 1.6, 0xffd8a8, 1.6, .5, .3);
  },
  o_circle(u, d, t) {                  // an insert: the red pen goes round the six characters
    homeSet(); const cp = ss(u, .3, 2.2); printTo({ circle: cp, hl: 1 }); const [px, py] = CIRC(cp); penAt(px, py, .04 * (1 - ss(u, .1, .3)) + .04 * ss(u, 2.2, 2.6));
    const c = sheetPt(274, 564), k = sm(clamp(u / d)); setCam([c[0] + .05, c[1] + F2(.95, 1.15) - k * .15, c[2] + F2(.5, .42)], [c[0], c[1], c[2] - .02], F2(40, 50), t, .002);
  },
  o_wow(u, d, t) {
    homeSet(); const w = ss(u, .05, 1.0); printTo({ circle: 1, wow: w, hl: 1 }); penAt(56 + 150 * w, 560 + 18 * Math.sin(w * 26), .03 * ss(u, 1.0, 1.3), 1);
    const c = sheetPt(190, 570), k = sm(clamp(u / d)); setCam([c[0] - .05, c[1] + F2(.95, 1.15) - k * .2, c[2] + F2(.5, .42)], [c[0], c[1], c[2]], F2(40, 50), t, .002);
  },
  o_sky(u, d, t) {
    field("night", { sky: { mw: 1, teapot: .6, src: .9, glow: 1 } }); beam(1, { k: .5 }); drift(-.002 * u);
    const k = sm(clamp(u / d)); setCam([-14, 2.4, -14], mix3([0, 10, 60], [0, 60, 200], k), F2(56, 70), t, .003);
  },
  title(u, d, t) {
    field("night", { sky: { mw: 1, teapot: .4 } }); const k = sm(clamp(u / d)); HUT.userData.win.forEach((w) => (w.material.emissiveIntensity = 1.3));
    setCam(mix3([F2(160, 120), 60, F2(-150, -130)], [F2(140, 105), 75, F2(-120, -100)], k), [0, F2(8, 4), 10], F2(48, 66), t, .004);
  },

  // ---- 01: the Big Ear
  ear_wide(u, d, t) {
    field("dusk"); sunGlow([-.8, .2, .35], 0xffb070, 1.0); const k = sm(clamp(u / d)); flatTilt(.4);
    const p = orbit([0, 0, 6], F2(210, 260), lerp(-140, -112, k), lerp(26, 22, k)); setCam(p, [0, 6, 6], F2(44, 60), t, .004);
  },
  ear_name(u, d, t) {
    field("dusk"); sunGlow([-.8, .2, .35], 0xffb070, 1.0); const k = sm(clamp(u / d));
    setCam(mix3([93, 2.2, 31], [91, 2.6, 29], k), [F2(70, 80), F2(6, 4.2), F2(-6, 19)], F2(48, 62), t, .004);
  },
  ear_flat(u, d, t) {
    field("dusk"); sunGlow([-.8, .2, .35], 0xffb070, 1.0); flatTilt(lerp(.15, .7, ss(u, 0, d * .9))); const k = sm(clamp(u / d));
    setCam(mix3([F2(-30, -18), 3.0, -18], [F2(-22, -12), 2.4, -26], k), [0, F2(18, 20), -60], F2(56, 70), t, .004);
  },
  ear_floor(u, d, t) {
    field("dusk"); sunGlow([-.8, .2, .35], 0xffb070, 1.0); const k = sm(clamp(u / d)); wavePath([WFLAT, WPARA], ss(u, 0, d) * 1.3, { n: 8, gap: .07, s: 6, op: .7 });
    setCam(mix3([F2(-18, -10), 2.0, -30], [F2(-14, -8), 2.0, 30], k), [0, 6, 70], F2(50, 66), t, .004);
  },
  ear_curve(u, d, t) {
    field("dusk"); sunGlow([-.8, .2, .35], 0xffb070, 1.0); const k = sm(clamp(u / d)); wavePath([WPARA, WHORN], ss(u, .3, d) * 1.3, { n: 8, gap: .07, s: 6, shrink: .15, op: .7 });
    setCam(mix3([F2(30, 18), 5, 24], [F2(24, 14), 4, 34], k), [0, 10, 70], F2(54, 68), t, .004);
  },
  ear_horns(u, d, t) {
    field("dusk"); sunGlow([-.8, .2, .35], 0xffb070, 1.0); const k = sm(clamp(u / d)); wavePath([WPARA, WHORN], .6 + ss(u, 0, d) * .7, { n: 8, gap: .07, s: 6, shrink: .12, op: .7 });
    hornGlow(.6 * ss(u, 1, 2)); setCam(mix3([7, 3.4, -33], [4, 2.8, -36], k), [0, 1.9, -45], F2(46, 60), t, .003);
  },
  ear_strip(u, d, t) {
    field("night", { sky: { mw: 1 } }); beam(1, { k: .8, strip: 1 }); drift(.08 - .016 * u);
    const k = sm(clamp(u / d)); setCam([F2(-24, -14), 4, -40], mix3([0, 80, 160], [0, 110, 160], k), F2(56, 70), t, .003);
  },
  ear_drift(u, d, t) {
    field("night", { sky: { mw: 1, src: 1, glow: 0 } }); const x = (u - d / 2) / (d / 2); drift(-x * .09); const inb = Math.exp(-((x / .25) ** 2));
    beam(1, { k: .6 + .6 * inb, strip: .6 }); SRCG.visible = true; SRCG.material.opacity = .5 * inb; SRC.scale.setScalar(1 + inb);
    setCam([0, 3, -40], [0, 3 + Math.sin(22 * D2R) * 200, -40 + Math.cos(22 * D2R) * 200], F2(34, 50), t, .002);
  },
  ear_seti(u, d, t) {
    field("dusk"); sunGlow([-.8, .2, .35], 0xffb070, 1.0); const k = sm(clamp(u / d)); HUT.userData.win.forEach((w) => (w.material.emissiveIntensity = 1.4));
    setCam(mix3([F2(130, 110), 34, F2(70, 80)], [F2(118, 100), 28, F2(58, 68)], k), [F2(14, 22), 4, -14], F2(44, 60), t, .004);
  },
  room_day(u, d, t) {                 // the computer room by day: a volunteer by the console, Ehman with a printout
    roomSet("room"); showB(VOL, true); showB(EHM, true); const k = sm(clamp(u / d));
    standB(VOL, RX - 1.8, RZ - .3, face(RX - 1.8, RZ - .3, RX + .2, RZ + 3), t, { hy: .15, a: [[.35, .1], [.2, .08]] }); faceB(VOL, { e: "open", m: "smile", talk: u > .8 && u < 2.8 });
    standB(EHM, RX - .4, RZ - .1, face(RX - .4, RZ - .1, RX - 2.2, RZ + 3), t, { hy: -.15, a: [[.9, .12], [.95, .12]] }); faceB(EHM, { e: "open", m: "smile" }); HELD.visible = true; heldMap(LATEX.prn0);
    setCam(mix3(rm(F2(-1.5, -1.1), 2.0, F2(3.0, 3.9)), rm(F2(-.7, -1.0), 1.95, F2(2.7, 3.6)), k), rm(-1.1, F2(1.55, 1.45), -.3), F2(48, 62), t, .003);
    keyOn(VOL, 1.1, 0xfff0dc, 2.0, .4, -.3); keyOn(EHM, 1.1, 0xfff0dc, 2.0, .4, .3, PL[1]);
  },
  vols(u, d, t) {                    // two volunteers by the door of the control hut at dusk
    field("dusk"); sunGlow([-.8, .2, .35], 0xffb070, 1.0); HUT.userData.win.forEach((w) => (w.material.emissiveIntensity = 1.5));
    showB(EHM, true); showB(VOL, true); HELD.visible = true; heldMap(LATEX.prn0);
    standB(EHM, 60.4, -36.0, face(60.4, -36.0, 55, -39.8), t, { hy: .1, a: [[.9, .12], [.95, .12]] }); faceB(EHM, { e: "open", m: "smile" });
    standB(VOL, 60.2, -38.7, face(60.2, -38.7, 55, -35), t, { hy: -.1 }); faceB(VOL, { e: "open", m: "smile", talk: u > .4 && u < 3.2 });
    const k = sm(clamp(u / d)); setCam(mix3([F2(53.2, 52.4), 2.1, -38.2], [F2(54.2, 53.0), 2.0, -37.9], k), [60.3, F2(1.75, 1.5), -37.4], F2(44, 58), t, .003); keyOn(EHM, 1.2, 0xffd8b0, 2.2, .4); keyOn(VOL, 1.0, 0xffd8b0, 2.2, .4, 0, PL[1]);
  },
  ehman_intro(u, d, t) {
    roomSet("room"); showB(EHM, true); standB(EHM, RX + .4, RZ - 1.2, .5, t, { hp: .05, hy: -.15, a: [[.9, .12], [.95, .12]] }); faceB(EHM, { e: "open", b: "up", m: "smile" }); HELD.visible = true; heldMap(LATEX.prn0);
    const k = sm(clamp(u / d)), f = at(EHM); frame(mix3([f[0] + 1.2, f[1] - .1, f[2] + 2.9], [f[0] + .9, f[1] - .1, f[2] + 2.3], k), [f[0], f[1] - .3, f[2]], F2(40, 52), t, .003, F2(-.3, 0), F2(0, -.16)); keyOn(EHM, 1.6, 0xfff0dc, 1.6, .4, .3);
  },
  sag(u, d, t) {
    field("night", { sky: { mw: 1, teapot: ss(u, .5, 2.5), src: .8, glow: .6 } }); beam(1, { k: .6 }); drift(.004 - u * .001);
    const k = sm(clamp(u / d)); setCam([0, 2.2, -30], mix3([0, 60, 160], [0, 140, 340], k), F2(40, 56), t, .003);
  },

  // ---- 02: the hydrogen line
  journal(u, d, t) {
    deskLight(-7.0, DZ - 2.6, 1.0); const k = sm(clamp(u / d)), c = dk(-7.0, 0, -2.6); setCam([c[0] + .3, F2(6.6, 8.6) - k * 1.4, c[2] + F2(2.2, 1.6)], [c[0], 0, c[2] - .2], F2(42, 52), t, .003);
  },
  physicists(u, d, t) {
    offSet(59); const [A, B] = PHY; showB(A, true); showB(B, true);
    standB(A, OX - 1.2, OZ - 2.6, .35, t, { hy: .3, a: [[lerp(.2, 1.9, ss(u, .5, 1.5)), .15], [.1, .06]] }); faceB(A, { e: "open", b: "up", m: "talk", talk: true });
    standB(B, OX + .9, OZ - 1.9, -.6, t, { hy: -.2, a: [[.3, .1], [.3, .1]] }); faceB(B, { e: "open", m: "smile" });
    const k = sm(clamp(u / d)); setCam(mix3(of(-.2, 1.9, F2(3.2, 3.85)), of(.1, 1.8, F2(2.5, 3.4)), k), of(F2(-.4, -.15), 1.7, -2.6), F2(50, 64), t, .003); keyOn(A, 1.2, 0xffe8cc, 2.0, .4); keyOn(B, 1.2, 0xffe8cc, 2.0, .4, 0, PL[1]);
  },
  hydrogen(u, d, t) {
    space(); ATOM.visible = true; ATOM.position.set(0, 0, 0); ATOM.rotation.set(.5, t * .3, .2); const a = t * 2.2; ATOM.userData.e.position.set(Math.cos(a) * 3.4, 0, Math.sin(a) * 3.4);
    const ps = [[0, 0, 0], [0, 0, 80]]; wavePath(ps, (u * .45) % 1.2, { n: 8, gap: .12, s: 2, op: .45 }); for (const r of WRINGS) if (r.visible) { r.scale.multiplyScalar(1 + r.position.z * .05); r.material.opacity *= 1 - ss(r.position.z, 14, 30); }
    WRINGS.forEach((r) => r.position.x += SX);
    const k = sm(clamp(u / d)); setCam(sp3(lerp(5, 3, k), lerp(3, 2, k), lerp(17, 12, k)), sp3(F2(2.5, 0), F2(0, -1.5), 0), F2(44, 60), t, .003);
  },
  meet(u, d, t) {
    space(); EARTH.visible = true; ATMO.visible = true; EARTH.position.set(F2(-30, -20), 0, 0); ATMO.position.copy(EARTH.position); EARTH.rotation.y = t * .05; PLANET.visible = true; PLANET.position.set(F2(40, 24), 4, -20);
    wavePath([sp3(F2(36, 20), 4, -18), sp3(F2(-20, -10), 0, 0)], (u / d) * 1.4, { n: 10, gap: .08, s: 2.5, op: .7 });
    const k = sm(clamp(u / d)); setCam(sp3(lerp(0, 4, k), F2(14, 20), F2(70, 125)), sp3(F2(4, 2), 2, -6), F2(44, 56), t, .003);
  },
  room_night(u, d, t) {
    roomSet("roomN"); const k = sm(clamp(u / d)); PRN.userData.head.position.x = Math.sin(t * 9) * .6;
    setCam(mix3(rm(-4.6, 2.3, 3.6), rm(-3.4, 2.0, 2.6), k), rm(-2.4, 1.5, -3.6), F2(50, 64), t, .003);
  },
  printing(u, d, t) {
    roomSet("roomN"); PRN.userData.head.position.x = Math.sin(t * 14) * .6; PRN.userData.paper.material.map && (PRN.userData.paper.material.map.offset.y = -u * .3);
    const k = sm(clamp(u / d)); setCam(mix3(rm(F2(3.0, 2.6), 1.8, F2(-.4, -.1)), rm(F2(2.7, 2.4), 1.7, F2(-.8, -.5)), k), rm(1.8, F2(1.4, 1.5), -2.6), F2(42, 58), t, .002);
  },
  code(u, d, t) {
    deskLight(-1.4, DZ - 3.4, 1.0); const k = sm(clamp(u / d)), c = dk(-1.4, 0, -3.4); setCam([c[0] - F2(.2, 0), F2(5.6, 9.8) - k * 1.0, c[2] + F2(2.3, 2.2)], [c[0], 0, c[2] - .1], F2(42, 50), t, .003);
  },
  climb(u, d, t) {
    roomSet("roomN"); PRN.userData.head.position.x = Math.sin(t * 14) * .6; PRN.userData.paper.material.map && (PRN.userData.paper.material.map.offset.y = -u * .3);
    const k = sm(clamp(u / d)); setCam(mix3(rm(4.6, 2.2, 1.2), rm(3.6, 2.0, .2), k), rm(1.6, 1.5, -2.7), F2(44, 60), t, .003);
  },
  climb_cu(u, d, t) {
    deskLight(1.0, DZ + 2.8, 1.0); const n = [0, .5, .83, 1.16, 1.49, 1.81].filter((x) => u >= x).length; setMap(DOC.prnD.material, prnTex({ rows: SEQ0 + n, hl: 1 }));
    const c = dk(-.35, 0, 2.95), k = sm(clamp(u / d)); setCam([c[0] - F2(.3, .1), F2(2.6, 3.2) - k * .4, c[2] + F2(1.6, 1.2)], [c[0], 0, c[2] - .05], F2(36, 48), t, .002);
  },
  meter(u, d, t) {
    deskLight(1.4, DZ + 2.6, 1.0); noDocs(); BARS6.visible = true; B6.forEach((g, i) => { const h = .15 + READ[i] / 30 * 4.2 * ss(u, .2 + i * .25, .9 + i * .25); g.userData.b.scale.y = h; g.userData.b.position.y = h / 2; });
    const k = sm(clamp(u / d)), c = dk(1.4, 0, 2.6); setCam([c[0] - F2(2.5, 1.0), F2(4.0, 5.0), c[2] + F2(7.6, 11.0) - k * 1.2], [c[0] + F2(.4, .05), F2(1.6, 1.9), c[2]], F2(40, 54), t, .003);
  },
  graph(u, d, t) {
    deskLight(5.6, DZ - 3.0, 1.0); const c = dk(5.6, 0, -3.0), w = 6.4 * .9, f = ss(u, .4, d * .85);
    const xa = lerp(-2.55, 2.98, f); GCOVER.visible = f < 1; GCOVER.position.set(5.6 + (xa + 2.98) / 2, .02, -3.15); GCOVER.scale.set(Math.max(.01, 2.98 - xa), 3.0, 1);
    const k = sm(clamp(u / d)); setCam([c[0] + F2(0, .2), F2(6.0, 12.4) - k * .6, c[2] + F2(2.4, 2.2)], [c[0] + F2(0, .2), 0, c[2] - .1], F2(42, 50), t, .002);
  },

  // ---- 03: wow
  beam_pass(u, d, t) {
    field("night", { sky: { mw: 1, src: 1 } }); const x = (u - d / 2) / (d / 2); drift(-x * .08); const inb = Math.exp(-((x / .3) ** 2));
    beam(1, { k: .5 + .8 * inb, strip: .5 }); SRCG.visible = true; SRCG.material.opacity = .7 * inb; SRC.scale.setScalar(1 + 1.4 * inb); hornGlow(1.3 * inb);
    setCam([F2(-24, -14), 3.0, -38], [0, 3 + Math.sin(22 * D2R) * 160, -40 + Math.cos(22 * D2R) * 160], F2(44, 62), t, .002);
  },
  channels(u, d, t) {
    deskLight(1.4, DZ - 2.2, 1.0); noDocs(); BARS50.visible = true; B50.forEach((b, i) => { const h = i === 1 ? .25 + 2.0 * ss(u, 1.0, 2.2) : .2 + hash(i * 7 + Math.floor(t * 6)) * .35; b.scale.y = h; b.position.y = h / 2; });
    const k = sm(clamp(u / d)); setCam(dk(F2(.2, -1.4) - k * .2, 1.9, F2(2.4, 1.6) - k * .3), dk(F2(.2, -1.4), F2(.8, 1.0), -2.2), F2(46, 58), t, .003);
  },
  room_empty(u, d, t) {
    roomSet("roomN"); stackH(lerp(.4, 1.6, ss(u, 0, d))); PRN.userData.head.position.x = Math.sin(t * 14) * .6; PRN.userData.paper.material.map && (PRN.userData.paper.material.map.offset.y = -u * .3);
    const k = sm(clamp(u / d)); setCam(mix3(rm(-1.2, 1.4, 3.8), rm(-.6, 1.6, 3.0), k), rm(1.2, 1.0, -1.6), F2(50, 64), t, .003);
  },
  home_arrive(u, d, t) {
    homeSet(); swing(HDOOR, .85 * ss(u, 0, .8)); showB(TECH, true); showB(EHM, true); BOX.visible = true;
    standB(TECH, HX + 4.3, HZ + 1.6, -Math.PI / 2 + .6, t, { a: [[1.1, .2], [1.1, .2]] }); faceB(TECH, { e: "open", m: "smile", talk: u < 2.5 });
    const g = ss(u, 2.6, 3.6); standB(EHM, HX + F2(2.9, 3.2), HZ + 1.4, Math.PI / 2 - .6, t, { a: [[lerp(.1, 1.1, g), .2], [lerp(.1, 1.1, g), .2]] }); faceB(EHM, { e: "open", b: "up", m: "smile" });
    BOX.position.set(lerp(HX + 3.75, HX + 3.4, g), 1.5, HZ + 1.7); BOX.rotation.y = Math.PI / 2;
    const k = sm(clamp(u / d)); setCam(mix3(hm(F2(3.4, 3.3), 1.95, 3.85), hm(F2(3.5, 3.4), 1.9, 3.6), k), hm(F2(3.7, 3.55), F2(1.65, 1.75), 1.5), F2(50, 72), t, .003); keyOn(EHM, 1.2, 0xffd8b0, 2.0, .3); keyOn(TECH, 1.0, 0xffd8b0, 2.0, .3, 0, PL[1]);
  },
  home_read(u, d, t) {
    homeSet(); ehmSit(t, { page: true, hp: .42 }); faceB(EHM, { e: "open", b: "n", m: "flat" }); printTo({ hl: 0 });
    const k = sm(clamp(u / d)), f = at(EHM); frame(mix3([f[0] - 2.6, f[1] + .9, f[2] + 3.2], [f[0] - 2.0, f[1] + .6, f[2] + 2.6], k), [f[0], f[1] - .45, f[2] + .5], F2(44, 56), t, .003, F2(.15, 0), F2(0, -.1)); keyOn(EHM, 1.5, 0xffd8a8, 1.6, .5, -.3);
  },
  home_see(u, d, t) {
    homeSet(); const s = ss(u, .5, 1.0); ehmSit(t, { hp: lerp(.42, .12, s), lean: lerp(.12, .02, s) }); faceB(EHM, s > .5 ? { e: "wide", b: "up", m: "o", noBlink: true } : { e: "open", m: "flat" });
    const f = at(EHM), k = sm(clamp(u / d)); frame([f[0] + .25, f[1] - .05, f[2] + lerp(2.4, 1.6, k)], f, F2(36, 46), t, .002, 0, F2(0, -.12)); keyOn(EHM, .8, 0xffd8a8, 1.6, .5, .5); PL[0].intensity = 3.2;
  },
  home_pen(u, d, t) {
    homeSet(); const p = ss(u, .2, 1.1); ehmSit(t, { pen: p, hp: .45, lift: .3 * Math.sin(Math.PI * p) }); faceB(EHM, { e: "wide", b: "up", m: "grin", noBlink: true }); printTo({ hl: 1 });
    const f = at(EHM), k = sm(clamp(u / d)); frame(mix3([f[0] + 1.9, f[1] - .2, f[2] + 2.4], [f[0] + 1.5, f[1] - .25, f[2] + 2.0], k), [f[0] + .1, f[1] - .45, f[2] + .3], F2(42, 54), t, .003, F2(-.2, 0), F2(.02, -.1)); keyOn(EHM, 1.6, 0xffd8a8, 1.5, .4, .3);
  },
  circle_cu(u, d, t) {
    homeSet(); const cp = ss(u, .1, 1.6), w = ss(u, d - 1.6, d - .5); printTo({ circle: cp, wow: w, hl: 1 });
    if (w > 0) penAt(56 + 150 * w, 560 + 18 * Math.sin(w * 26), .03 * ss(u, d - .5, d - .2), 1); else { const [px, py] = CIRC(cp); penAt(px, py, .04 * ss(u, 1.6, 2.0)); }
    const c = sheetPt(lerp(274, 200, ss(u, 1.6, d - 1.4)), 566), k = sm(clamp(u / d)); setCam([c[0] + .05, c[1] + F2(1.0, 1.2) - k * .15, c[2] + F2(.52, .44)], [c[0], c[1], c[2]], F2(40, 50), t, .002);
  },

  // ---- 04: only once
  horns2(u, d, t) {
    field("night", { sky: { mw: 1 } }); beam(2, { k: .8, sep: .07 }); hornGlow(.5 + .3 * Math.sin(t * 3), 0); hornGlow(.5 + .3 * Math.sin(t * 3 + 2), 1);
    const k = sm(clamp(u / d)); setCam(mix3([-6, 2.4, -32], [-4, 2.2, -35], k), [0, F2(4, 6), -45], F2(50, 64), t, .003);
  },
  twice(u, d, t) {                    // the source drifts through beam A (it lights up), then through beam B (nothing)
    field("night", { sky: { mw: 1, src: 1 } }); const sep = .07, a = lerp(.085, -.085, clamp(u / d)); drift(a);
    const s = -a * .883, inA = Math.exp(-(((s + sep / 2) / .012) ** 2)), inB = Math.exp(-(((s - sep / 2) / .012) ** 2));
    beam(2, { k: 1, sep, ki: [.5 + .1 * inB, .5 + 1.2 * inA] }); SRCG.visible = true; SRCG.material.opacity = .9 * inA; SRC.scale.setScalar(1 + 1.6 * inA); hornGlow(1.6 * inA, 1);
    setCam([0, 3, -40], [0, 3 + Math.sin(22 * D2R) * 200, -40 + Math.cos(22 * D2R) * 200], F2(30, 46), t, .002);
  },
  lighthouse(u, d, t) {
    space(); EARTH.visible = true; ATMO.visible = true; EARTH.position.set(0, 0, 0); ATMO.position.set(0, 0, 0); EARTH.rotation.y = t * .05;
    // a beam from a far source sweeps across the Earth, the way a lighthouse sweeps a ship
    const a = lerp(-.32, .32, ss(u, .2, d - .2)), S = PV.set(-120, 0, -260), dir = RV.set(120, 0, 260).normalize().applyAxisAngle(UPV, a);
    SWEEP.visible = true; SWEEP.position.copy(S).addScaledVector(dir, 150); SWEEP.quaternion.setFromUnitVectors(UPV, dir.clone().negate());
    LHS.visible = true; LHS.position.copy(S); const hit = Math.exp(-((a / .07) ** 2)); SWEEP.material.opacity = .1 + .04 * hit; ATMO.material.opacity = .25 + .4 * hit;
    grade.uniforms.uFlash.value = .04 * hit;
    setCam(sp3(F2(46, 30), F2(14, 18), F2(44, 70)), sp3(F2(-26, -16), 0, -40), F2(46, 62), t, .003); LHS.lookAt(camera.position);
  },
  listen(u, d, t) {                   // two months of nights: the stars wheel past, the horns wait
    field("night", { sky: { mw: 1 } }); drift(.6 - u * .25); beam(1, { k: .6, strip: .6 });
    const k = sm(clamp(u / d)); setCam(mix3([F2(4.5, 3.2), 2.7, -50.5], [F2(4.0, 2.8), 2.5, -49.5], k), [F2(-1, 0), F2(14, 22), 40], F2(54, 70), t, .003);
  },
  voyager(u, d, t) {
    space(); VOY.visible = true; VOY.position.set(lerp(-8, 8, u / d), 0, 0); VOY.rotation.set(.2, .6 + u * .03, .1); EARTH.visible = true; ATMO.visible = true; EARTH.position.set(-70, -20, -140); ATMO.position.copy(EARTH.position);
    const k = sm(clamp(u / d)), v = { x: SX + VOY.position.x, y: 0, z: 0 }; setCam([v.x + F2(4.5, 3) - k * 1.5, v.y + 1.2, v.z + F2(9.5, 12.5) - k * 2], [v.x - F2(1.2, 0), v.y - .3, v.z], F2(44, 60), t, .003);
  },
  gray_map(u, d, t) {
    deskLight(-6.4, DZ + 3.0, 1.0); noDocs(); DOC.world.visible = true; PINS.forEach((p, i) => (p.visible = i < 3 && u > .6 + i * .7)); const c = dk(-6.4, 0, 3.0), k = sm(clamp(u / d));
    const px = F2(.4, lerp(-1.7, 2.6, ss(u, 1.4, 2.6))); setCam([c[0] + px, F2(5.8, 7.6) - k * .8, c[2] + F2(2.6, 1.7)], [c[0] + F2(0, px), 0, c[2] - .1], F2(42, 52), t, .003);
  },
  vla(u, d, t) {
    vlaSet("desert"); DISHES.forEach((g, i) => (g.userData.tilt.rotation.x = lerp(.5, .75, ss(u, 0, d)))); showB(GRAY, true);
    standB(GRAY, VX - 18, 10, .45, t, { hp: -.05, a: [[.1, .06], [.1, .06]] }); faceB(GRAY, { e: "open", b: "up", m: "smile" });
    const k = sm(clamp(u / d)), f = at(GRAY); frame(mix3([f[0] + 3.4, f[1] - .2, f[2] + 6.2], [f[0] + 3.0, f[1] - .2, f[2] + 5.4], k), f, F2(46, 60), t, .003, F2(-.35, 0), F2(-.1, -.15)); keyOn(GRAY, 1.0, 0xfff0e0, 2.2, .4);
  },
  vla_night(u, d, t) {
    vlaSet("dnight"); DISHES.forEach((g) => (g.userData.tilt.rotation.x = .75)); drift(u * .01);
    const k = sm(clamp(u / d)); setCam(mix3(vl(40, 3, 60), vl(30, 2.6, 48), k), vl(-10, 12, -10), F2(50, 66), t, .003);
  },

  // ---- 05: the theories
  theories(u, d, t) {
    field("night", { sky: { mw: 1, teapot: .4, src: .7, glow: .5 } }); beam(1, { k: .5 });
    const k = sm(clamp(u / d)); setCam(mix3([F2(-60, -40), F2(8, 10), -60], [F2(-55, -36), F2(10, 12), -50], k), [F2(-20, 0), F2(26, 46), 60], F2(56, 70), t, .003);
  },
  bounce(u, d, t) {
    space(); EARTH.visible = true; ATMO.visible = true; EARTH.position.set(0, -12, 0); ATMO.position.copy(EARTH.position); EARTH.rotation.y = t * .04; SAT.visible = true; SAT.position.set(9, 6, 4); SAT.rotation.set(.3, t * .2, .1);
    wavePath([sp3(-3, -2.5, 3), sp3(9, 5.2, 4), sp3(15, -2, 3)], ss(u, .3, d * .8) * 1.2, { n: 8, gap: .05, s: .8, op: .8, c: 0xff8a6a });
    const k = sm(clamp(u / d)); setCam(sp3(F2(4, 4), F2(4, 6), lerp(F2(34, 46), F2(30, 40), k)), sp3(5, F2(2, 1), 2), F2(44, 58), t, .003);
  },
  comets(u, d, t) {
    space(); COMETS.forEach((c, i) => { c.visible = true; c.position.set(lerp(-30, 30, u / d * .7) + i * 14, 4 - i * 7, -10 - i * 12); c.rotation.set(0, .2, -.15); });
    const k = sm(clamp(u / d)); setCam(sp3(lerp(-6, 4, k), 2, F2(40, 56)), sp3(lerp(-2, 8, k), -1, -10), F2(46, 60), t, .003);
  },
  lab(u, d, t) {
    offSet(24); showB(MEN, true); const turn = ss(u, 4.5, 5.5); sitS(MEN, OX, OZ - 1.45, Math.PI, 1.0, { hp: -.05, hy: .55 * turn, a: [[1.2, .1], [1.2, .1]] });
    faceB(MEN, turn > .5 ? { e: "open", b: "up", m: "smile" } : { e: "open", m: "flat" });
    // the camera starts over his shoulder on the screens, then swings round behind him to his left, to his face
    const k = sm(ss(u, 1.5, d - 1)), f = at(MEN), a = lerp(.66, -2.03, k), r = lerp(1.8, 2.2, k) + .5 * Math.sin(Math.PI * k);
    setCam([f[0] + Math.sin(a) * r, lerp(2.4, 1.95, k) + .25 * Math.sin(Math.PI * k), f[2] + Math.cos(a) * r], mix3(of(.2, 1.85, -2.65), [f[0], f[1] - F2(.1, .3), f[2]], ss(k, .3, .9)), F2(46, 60), t, .003); keyOn(MEN, 1.4, 0xbcd8ff, 1.6, .2, -.3);
  },
  cloud(u, d, t) {
    space({ mw: .7 }); CLOUDS.visible = true; CLOUDS.position.set(0, 0, 0); clM.opacity = .1 + .03 * Math.sin(t * 1.3);
    const k = sm(clamp(u / d)); setCam(sp3(lerp(-40, -20, k), lerp(14, 8, k), lerp(90, 66, k)), sp3(0, 0, -40), F2(50, 64), t, .003);
  },
  magnetar(u, d, t) {
    space({ mw: .6 }); MAG.visible = true; MAG.position.set(-60, 10, 30); MAG.rotation.set(.3, t * 1.8, .2); MAG.userData.jets.visible = true; MAG.userData.loops.rotation.y = t * .5;
    const fl = ss(u, d * .55, d * .62) * (1 - ss(u, d * .9, d)); MAG.userData.g.scale.setScalar(1 + 2.5 * fl); grade.uniforms.uFlash.value = .35 * pulse(u, d * .6, .2);
    CLOUDS.visible = true; const k = sm(clamp(u / d)); setCam(sp3(-60 + F2(8, 6), 12, 30 + F2(18, 24) - k * 4), sp3(-60 - F2(2, 0), 10, 30), F2(46, 60), t, .003);
  },
  blaze(u, d, t) {
    space({ mw: .6 }); MAG.visible = true; MAG.position.set(-60, 10, 30); MAG.rotation.set(.3, t * 1.8, .2); MAG.userData.jets.visible = false; CLOUDS.visible = true;
    const fl = ss(u, 0, .6) * (1 - ss(u, 2.4, 3.2)); FLARE.visible = fl > 0; { const a = PV.set(-60, 10, 30), b = RV.set(0, 0, 0); FLARE.position.copy(a).add(b).multiplyScalar(.5); FLARE.scale.set(1, a.distanceTo(b), 1); FLARE.quaternion.setFromUnitVectors(UPV, b.clone().sub(a).normalize()); FLARE.material.opacity = .45 * fl; }
    const hk = ss(u, .5, 1.3) * (1 - .6 * ss(u, d - 1.5, d)); HOT.visible = true; HOT.position.set(0, 0, 0); HOT.material.opacity = .35 * hk; HOT.scale.setScalar(1 + .1 * Math.sin(t * 8));
    HOTG.visible = true; HOTG.position.set(0, 0, 0); HOTG.lookAt(camera.position); HOTG.material.opacity = .9 * hk; grade.uniforms.uFlash.value = .3 * pulse(u, .7, .25);
    wavePath([sp3(0, 0, 0), sp3(24, 6, 70)], ss(u, 1.2, d) * 1.1, { n: 8, gap: .07, s: 4, op: .8 });
    const k = sm(clamp(u / d)); setCam(sp3(lerp(30, 40, k), 16, lerp(90, 110, k)), sp3(-14, 2, 0), F2(50, 66), t, .004 + camShake(u, .5, 1.4, .3));
    HOTG.lookAt(camera.position);
  },
  cloud_fade(u, d, t) {
    space({ mw: .8 }); CLOUDS.visible = true; const hk = .4 * (1 - ss(u, 0, d * .7)); HOT.visible = true; HOT.position.set(0, 0, 0); HOT.material.opacity = .35 * hk;
    HOTG.visible = true; HOTG.position.set(0, 0, 0); HOTG.material.opacity = .9 * hk;
    const k = sm(clamp(u / d)); setCam(sp3(lerp(30, 60, k), lerp(16, 30, k), lerp(110, 200, k)), sp3(-10, 0, -20), F2(50, 64), t, .003); HOTG.lookAt(camera.position);
  },

  // ---- 06: the quiet field
  demolish(u, d, t) {                 // 1998: the reflector comes down
    field("day"); CRANE.visible = true; CRANE.position.set(-30, 0, -30); CRANE.rotation.y = -.5; CRANE.userData.boom.rotation.x = -.55; CAR.visible = false;
    const gone = ss(u, 0, d * .9) * 8; FLATCOLS.forEach((c, i) => { const g = clamp(gone - i * .6); c.visible = g < 1; c.position.y = -g * 6; c.rotation.x = g * .6; });
    const [A, B] = WORK; showB(A, true); showB(B, true);
    standB(A, -12, -19, face(-12, -19, -3, -9), t, { hp: -.1, hy: .3, a: [[2.3, .25], [.15, .1]] }); faceB(A, { e: "open", m: "talk", talk: u > .5 && u < 3 });
    standB(B, -9.5, -17.6, face(-9.5, -17.6, -14, -40), t, { hp: -.35, hy: -.4 }); faceB(B, { e: "open", m: "flat" });
    const k = sm(clamp(u / d)); setCam(mix3([F2(-3, -5.5), 3.0, -8], [F2(-5, -6.5), 2.8, -10], k), [F2(-17, -12), F2(8, 4.2), -40], F2(52, 66), t, .004); keyOn(A, 1.0, 0xfff0e0, 2.5, .5);
  },
  golf(u, d, t) {
    field("summer"); EAR.visible = false; GOLF.visible = true; CLUB.visible = true; const [A, B] = GOLFERS; showB(A, true); showB(B, true);
    const sw = ss(u, .9, 1.5), back = ss(u, .1, .8) * (1 - sw); standB(A, 2, -6, -Math.PI / 2 + .5, t, { lean: .2, hp: .35, a: [[lerp(.6, 2.6, back) - sw * 1.6, .1], [lerp(.6, 2.6, back) - sw * 1.6, .1]] }); faceB(A, { e: "open", m: "smile" });
    standB(B, 5.2, -4.2, -Math.PI / 2 - .4, t, { hp: -.05 }); faceB(B, { e: "happy", m: "grin" });
    const k = sm(clamp(u / d)); setCam(mix3([F2(-1.6, -3.0), F2(2.2, 2.4), F2(-.6, 1.2)], [F2(-1.2, -2.6), F2(2.1, 2.3), F2(-1.1, .6)], k), [F2(2.8, 3.6), 1.5, -5.4], F2(46, 62), t, .003); keyOn(A, 1.0, 0xfff4e0, 2.4, .4);
  },
  printout_today(u, d, t) {
    deskLight(1.0, DZ + 2.8, .9); look("archive"); ARCH.visible = true; DOC.prnD.visible = false; const c = dk(1.0, 0, 2.8), k = sm(clamp(u / d));
    lamp.intensity = 40; setCam([c[0] + lerp(1.2, .4, k), F2(4.0, 5.6) - k * .6, c[2] + F2(2.8, 2.2)], [c[0] - .1, 0, c[2] - .1], F2(42, 52), t, .002);
  },
  far(u, d, t) {
    field("night", { sky: { mw: 1, teapot: .5, src: .8, glow: .6 } }); EAR.visible = false; GOLF.visible = true; GOLF.userData.flag.rotation.y = Math.sin(t * 2) * .2; drift(-.02 + u * .002);
    const k = sm(clamp(u / d)); setCam(mix3([-6, 2.0, -70], [-5, 1.8, -66], k), mix3([4, 3, -60], [0, 90, 200], ss(u, 1, d)), F2(50, 64), t, .003);
  },
  end(u, d, t) {
    field("night", { sky: { mw: 1, teapot: .55, src: 1, glow: .8 } }); EAR.visible = false; GOLF.visible = true; drift(-.015);
    const k = sm(clamp(u / d)); setCam([-5, 1.8, -66], [0, 90 + k * 10, 200], F2(lerp(50, 40, k), lerp(64, 54, k)), t, .003);
  },
  thumb(u, d, t) {
    homeSet(); showB(EHM, true); sitS(EHM, HX, HZ - 2.05, .25, SEAT, { lean: .02, hp: -.02, hy: -.15, a: [[1.25, .14], [1.35, .1]] }); faceB(EHM, { e: "wide", b: "up", m: "O", noBlink: true });
    HELD.visible = true; HELD.scale.y = -1; heldMap(LATEX.prnW); EHM.base.updateMatrixWorld(true); PL[0].intensity = 3.0;
    const f = at(EHM); frame([f[0] + .2, f[1] - .2, f[2] + 2.6], [f[0] + .25, f[1] - .3, f[2]], 46, 3, 0, -.45, -.02); keyOn(EHM, .9, 0xffc890, 1.6, .4, -.4, PL[1]);
  },
};
// after every shot: carry the night sky and the beam with the camera
for (const k in SHOTS) { const f = SHOTS[k]; SHOTS[k] = (u, d, t, c) => { f(u, d, t, c); SKYN.position.copy(camera.position); BEAMG.position.copy(camera.position); }; }
