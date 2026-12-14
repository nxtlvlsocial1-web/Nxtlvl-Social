// ---------------------------------------------------------------- explainer FX: arrows, airflow, torque arcs, ghosts, signal pulses
const FXB = 0x3A96FF;   // a deeper blue for glowing FX: the tone mapper lifts it back to the brand blue
const fxMat = (c, k = 1, o = {}) => { const m = glow(c === BLUE || c === BLUE_L ? FXB : c, { transparent: true, opacity: 0, depthWrite: false, ...o }); m.color.multiplyScalar(Math.min(k, 1.05)); return m; };   // the output pass tone-maps: keep FX colours in range or they wash to white
const lineMat = (c, k = 1) => { const m = new THREE.LineBasicMaterial({ color: c === BLUE || c === BLUE_L ? FXB : c, transparent: true, opacity: 0, depthWrite: false, fog: false }); m.color.multiplyScalar(Math.min(k, 1.05)); return m; };

// ---- arrows: a shaft and a cone head along local +Y; len and alpha set per frame
function makeArrow(parent, c, r = .0032, head = .012, k = 1.7) {
  const g = new THREE.Group(); parent.add(g);
  const m = fxMat(c, k);
  const shaft = noAO(new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, 14, 1).translate(0, .5, 0), m)); g.add(shaft);
  const cone = noAO(new THREE.Mesh(new THREE.ConeGeometry(head, head * 2.4, 24).translate(0, head * 1.2, 0), m)); g.add(cone);
  g.userData = { m, shaft, cone, head };
  return g;
}
function setArrow(a, len, alpha, w = 1) {
  a.visible = alpha > .003 && len > .002;
  if (!a.visible) return;
  const { m, shaft, cone, head } = a.userData, hl = head * 2.4 * w;
  shaft.scale.set(w, Math.max(.0001, len - hl), w); cone.position.y = Math.max(0, len - hl); cone.scale.setScalar(w);
  m.opacity = clamp(alpha);
}
const THR = MOT.map((m) => { const a = makeArrow(m.G, BLUE); a.position.y = .045; return a; });
const WGT = makeArrow(scene, OFF, .0034, .013, 1.15); WGT.rotation.z = Math.PI;      // points down, placed at the CG each frame
const BIG = makeArrow(MOT[1].G, BLUE, .0042, .013, 1); BIG.position.y = .05;          // the single-motor thrust arrow (lift chapter)

// ---- airflow: streaks pulled down through each disc, contracting and swirling (instanced, one set per motor)
const FLOW_N = 42;
const flowG = new THREE.CylinderGeometry(.0005, .0005, 1, 5, 1, true);
const FLOW = MOT.map((m) => {
  const mt = fxMat(BLUE, 1, { blending: THREE.AdditiveBlending });
  const im = noAO(new THREE.InstancedMesh(flowG, mt, FLOW_N)); im.frustumCulled = false; m.G.add(im); return im;
});
function placeFlow(i, t, amt, speed = 1, reach = .42) {
  const im = FLOW[i]; im.visible = amt > .01; if (!im.visible) return;
  im.material.opacity = .6 * amt;
  const dir = MOT[i].dir;
  for (let k = 0; k < FLOW_N; k++) {
    const sp = (.55 + hash(k * 2.7) * .5) * speed;
    const ph = (t * sp * .9 + hash(k * 9.1 + i)) % 1;
    const r0 = .025 + Math.sqrt(hash(k * 4.3)) * .09, a0 = hash(k * 6.1) * Math.PI * 2;
    const r = r0 * (1 - .28 * smr(ph)), a = a0 + dir * ph * 1.4;
    const y = .02 - ph * reach;
    const len = (.025 + .05 * ph) * (.6 + .6 * speed) * Math.sin(Math.PI * Math.min(1, ph * 1.15));
    Q.setFromEuler(EU.set(.25 * dir * Math.sin(a), 0, .25 * dir * Math.cos(a)));
    M4.compose(V.set(Math.cos(a) * r, y, -Math.sin(a) * r), Q, V2.set(1, Math.max(.0001, len), 1));
    im.setMatrixAt(k, M4);
  }
  im.instanceMatrix.needsUpdate = true;
}

// ---- torque arcs: a tube arc with a head that draws on; CW blue, CCW white
const arcCurve = (R, a0, span, dir) => new THREE.CatmullRomCurve3(Array.from({ length: 49 }, (_, k) => { const a = a0 + dir * span * k / 48; return v3(Math.cos(a) * R, 0, -Math.sin(a) * R); }));
function makeArc(parent, R, a0, span, dir, c, r = .0022, k = 1.6) {
  const curve = arcCurve(R, a0, span, dir);
  const m = fxMat(c, k);
  const TS = 120, RS = 8;
  const tube = noAO(new THREE.Mesh(new THREE.TubeGeometry(curve, TS, r, RS, false), m));
  const head = noAO(new THREE.Mesh(new THREE.ConeGeometry(r * 3.4, r * 9, 18).translate(0, r * 4.5, 0), m));
  const g = new THREE.Group(); g.add(tube, head); parent.add(g);
  g.userData = { curve, m, tube, head, TS, RS };
  return g;
}
function setArc(a, prog, alpha) {
  a.visible = alpha > .003 && prog > .005; if (!a.visible) return;
  const { curve, m, tube, head, TS, RS } = a.userData;
  m.opacity = clamp(alpha);
  tube.geometry.setDrawRange(0, Math.floor(clamp(prog) * TS) * RS * 6);
  const u = clamp(prog);
  head.position.copy(curve.getPointAt(u));
  const tg = curve.getTangentAt(u); Q.setFromUnitVectors(V.set(0, 1, 0), tg); head.quaternion.copy(Q);
}
const ARC = MOT.map((m, i) => { const a = makeArc(m.G, .142, (i * 1.7) % 6.28, Math.PI * 1.45, m.dir, m.dir < 0 ? BLUE : OFF, .0021, m.dir < 0 ? 1.7 : 1.05); a.position.y = .034; return a; });
const BODYARC = makeArc(scene, .36, Math.PI * .15, Math.PI * 1.2, 1, OFF, .0034, 1.0);   // the body's reaction twist (CCW), placed at the drone

// ---- the "start position" ghost of the frame (twist demo) and the turn heading marks
const GHOST = new THREE.Group(); scene.add(GHOST);
{
  const pts = [];
  for (let i = 0; i < 4; i++) { pts.push(0, .006, 0, MP[i].x, .006, MP[i].z); const c = circlePts(.122, 48); for (let k = 0; k < 48; k++) { const [x1, z1] = c[k], [x2, z2] = c[(k + 1) % 48]; pts.push(MP[i].x + x1, .03, MP[i].z + z1, MP[i].x + x2, .03, MP[i].z + z2); } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
  GHOST.add(new THREE.LineSegments(g, lineMat(OFF, .9)));
}
const HEADING = new THREE.Group(); scene.add(HEADING);   // a compass ring under the drone for the turn
{
  const pts = [], R = .34;
  for (let k = 0; k < 120; k++) { const a1 = k / 120 * Math.PI * 2, a2 = (k + 1) / 120 * Math.PI * 2; pts.push(Math.cos(a1) * R, 0, Math.sin(a1) * R, Math.cos(a2) * R, 0, Math.sin(a2) * R); }
  for (let k = 0; k < 72; k++) { const a = k / 72 * Math.PI * 2, l = k % 18 === 0 ? .04 : k % 6 === 0 ? .022 : .01; pts.push(Math.cos(a) * R, 0, Math.sin(a) * R, Math.cos(a) * (R - l), 0, Math.sin(a) * (R - l)); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
  HEADING.add(new THREE.LineSegments(g, lineMat(OFF, .8)));
  const p2 = [0, 0, 0, 0, 0, -R * .92];
  const g2 = new THREE.BufferGeometry(); g2.setAttribute("position", new THREE.Float32BufferAttribute(p2, 3));
  const needle = new THREE.LineSegments(g2, lineMat(BLUE, 1.8)); HEADING.add(needle); HEADING.userData.needle = needle;
}

// ---- wing, rudder and flap ghosts (the "no wings" beat): blue wireframe outlines bolted to the drone, then gone
function outline(loops, c = BLUE, k = 1, r = .0011) {
  const grp = new THREE.Group(); DRONE.add(grp);
  const segs = [];
  for (const L of loops) for (let j = 0; j < L.length - 1; j++) {
    const a = v3(...L[j]), b = v3(...L[j + 1]), len = a.distanceTo(b);
    const g = new THREE.CylinderGeometry(r, r, len, 6, 1, true); g.translate(0, len / 2, 0);
    g.applyMatrix4(new THREE.Matrix4().compose(a, new THREE.Quaternion().setFromUnitVectors(v3(0, 1, 0), b.clone().sub(a).normalize()), v3(1, 1, 1)));
    segs.push(g);
  }
  grp.add(noAO(new THREE.Mesh(mergeGeometries(segs), fxMat(c, k))));
  // a faint fill for each closed loop (flat in its own plane)
  for (const L of loops) {
    if (L.length < 4 || L[0].join() !== L[L.length - 1].join()) continue;
    const P = L.slice(0, -1).map((p) => v3(...p));
    const n = P[1].clone().sub(P[0]).cross(P[2].clone().sub(P[0])).normalize();
    const ax = Math.abs(n.x) > .9 ? ["z", "y"] : ["x", "z"];
    const sh = new THREE.Shape(P.map((p) => new THREE.Vector2(p[ax[0]], p[ax[1]])));
    const g = new THREE.ShapeGeometry(sh); const pos = g.attributes.position;
    for (let i = 0; i < pos.count; i++) { const u = pos.getX(i), w = pos.getY(i); const q = P[0].clone(); q[ax[0]] = u; q[ax[1]] = w; pos.setXYZ(i, q.x, q.y, q.z); }
    const fm = fxMat(c, 1, { side: THREE.DoubleSide }); fm.userData.fill = true;
    grp.add(noAO(new THREE.Mesh(g, fm)));
  }
  return grp;
}
const GH_WING = outline([-1, 1].flatMap((s) => {
  const y = .02, root = [[s * .06, y, -.05], [s * .38, y, .0], [s * .38, y, .06], [s * .06, y, .07], [s * .06, y, -.05]];
  const ribs = [.14, .22, .3].map((x) => { const f = (x - .06) / .32; return [[s * x, y, -.05 + .05 * f], [s * x, y, .07 - .01 * f]]; });
  return [root, ...ribs, [[s * .06, y + .001, .01], [s * .38, y + .001, .03]]];
}));
const GH_RUDDER = outline([[[0, .035, .07], [0, .2, .2], [0, .2, .27], [0, .035, .24], [0, .035, .07]], [[0, .06, .21], [0, .19, .245]], [[0, .11, .14], [0, .11, .255]]]);
const GH_FLAP = outline([-1, 1].flatMap((s) => [[[s * .16, .021, .066], [s * .34, .021, .064], [s * .34, .021, .1], [s * .16, .021, .102], [s * .16, .021, .066]]]), BLUE_L, 2.2);
const GH_TAIL = outline([[[0, .03, .07], [0, .03, .3]], [[-.12, .03, .27], [.12, .03, .27], [.12, .03, .31], [-.12, .03, .31], [-.12, .03, .27]]], BLUE, 1.2);
const PROPRING = MOT.map((m) => { const c = circlePts(.123, 96).map(([x, z]) => [x, .028, z]); c.push(c[0]); const ls = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(c.flatMap((p, k) => k < c.length - 1 ? [...p, ...c[k + 1]] : []), 3)), lineMat(BLUE, 2)); m.G.add(ls); return ls; });

// ---- signal pulses: IMU -> MCU -> ribbon -> ESC -> each motor wire (beads with trails)
const PULSE_PATH = [];
{
  const imu = FC.userData.imu, mcu = FC.userData.mcu;
  for (let i = 0; i < 4; i++) {
    const w = WIREPATH[i].points;
    const pts = [v3(imu.x, imu.y + .0008, imu.z), v3(-.004, FC_Y + .0018, -.004), v3(mcu.x, mcu.y + .0006, mcu.z), v3(0, FC_Y + .0016, -.0125), v3(0, FC_Y + .002, -.0168), v3(0, FC_Y - .003, -.0195), v3(0, .028, -.021), v3(0, ESC_Y + .006, -.0205), v3(0, ESC_Y + .0014, -.012), v3(0, ESC_Y + .0012, 0).lerp(w[0], .6), ...w];
    PULSE_PATH.push(new THREE.CatmullRomCurve3(pts, false, "centripetal"));
  }
}
const BEAD_TRAIL = 9, BEAD_PER = 3;
const beadM = fxMat(BLUE_L, 2.6, { blending: THREE.AdditiveBlending });
const BEADS = noAO(new THREE.InstancedMesh(new THREE.SphereGeometry(.0016, 10, 8), beadM, 4 * BEAD_PER * BEAD_TRAIL)); BEADS.frustumCulled = false; DRONE.add(BEADS);
function placeBeads(t, amt, rate = 1.2) {
  BEADS.visible = amt > .01; if (!BEADS.visible) return;
  beadM.opacity = amt;
  let n = 0;
  for (let i = 0; i < 4; i++) for (let p = 0; p < BEAD_PER; p++) {
    const ph = (t * rate + p / BEAD_PER + i * .013) % 1;
    for (let k = 0; k < BEAD_TRAIL; k++) {
      const u = ph - k * .011;
      if (u < 0 || u > 1) { M4.makeScale(0, 0, 0); BEADS.setMatrixAt(n++, M4); continue; }
      const s = (1 - k / BEAD_TRAIL) * (1 - smr(clamp((u - .93) / .07)));
      M4.compose(PULSE_PATH[i].getPointAt(u), Q.identity(), V2.set(s, s, s)); BEADS.setMatrixAt(n++, M4);
    }
  }
  BEADS.instanceMatrix.needsUpdate = true;
}
// chip highlights: thin glowing frames around the IMU and the MCU
function chipFrame(c, w, y) {
  const g = new THREE.Group(); const m = fxMat(BLUE, 2.2);
  for (const [x, z, sx, sz] of [[0, -w / 2, w, .0004], [0, w / 2, w, .0004], [-w / 2, 0, .0004, w], [w / 2, 0, .0004, w]]) { const b = noAO(new THREE.Mesh(BOX(sx + .0004, .0003, sz + .0004), m)); b.position.set(x, 0, z); g.add(b); }
  g.position.set(c.x, y, c.z); FC.add(g); g.userData.m = m; return g;
}
const IMU_FR = chipFrame(FC.userData.imu, .0062, FC_Y + .0016);
const MCU_FR = chipFrame(FC.userData.mcu, .0138, FC_Y + .0024);
// the gyroscope gizmo: three axis rings over the IMU, they wobble with the drone
const GYRO = new THREE.Group(); FC.add(GYRO); GYRO.position.set(FC.userData.imu.x, FC_Y + .012, FC.userData.imu.z);
for (const [rx, rz] of [[0, 0], [Math.PI / 2, 0], [0, Math.PI / 2]]) {
  const c = circlePts(.0085, 72).map(([x, z]) => v3(x, 0, z).applyEuler(new THREE.Euler(rx, 0, rz)));
  const pts = []; for (let k = 0; k < 72; k++) pts.push(c[k].x, c[k].y, c[k].z, c[(k + 1) % 72].x, c[(k + 1) % 72].y, c[(k + 1) % 72].z);
  GYRO.add(new THREE.LineSegments(new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(pts, 3)), lineMat(BLUE, 2.2)));
}
const setLines = (o, a) => { o.visible = a > .003; o.traverse((c) => { if (c.material) c.material.opacity = clamp(a) * (c.material.userData.fill ? .14 : 1); }); };

// ---- dust motes: tiny specks hanging in the light around the drone; they drift in sim time (so they hang in slow
// motion) and read as soft bokeh in the macro shots
const MOTE_N = 560;
const moteM = glow(0xC9D6E4, { transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
moteM.color.multiplyScalar(.8);
const MOTES = noAO(new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6), moteM, MOTE_N)); MOTES.frustumCulled = false; scene.add(MOTES);
const MOTE0 = Array.from({ length: MOTE_N }, (_, i) => [-.75 + hash(i * 1.31) * 2.4, .2 + hash(i * 2.17) * 2.3, ZW - 1.2 + hash(i * 3.71) * 7.4, .0007 + hash(i * 4.9) ** 3 * .0024, hash(i * 7.3) * 6.28]);
function placeMotes(st, amt) {
  MOTES.visible = amt > .01; if (!MOTES.visible) return;
  moteM.opacity = .6 * amt;
  const cp = camera.position;
  for (let i = 0; i < MOTE_N; i++) {
    const [x, y, z, s, ph] = MOTE0[i];
    V.set(x + .05 * Math.sin(st * .23 + ph) + .015 * Math.sin(st * .9 + ph * 3), y + .035 * Math.sin(st * .17 + ph * 1.7) - .003 * st, z + .05 * Math.cos(st * .19 + ph));
    const d = V.distanceTo(cp), k = s * clamp((d - .05) / .35) * (.75 + .25 * Math.sin(st * 2.1 + ph * 5));
    M4.compose(V, Q.identity(), V2.set(k, k, k)); MOTES.setMatrixAt(i, M4);
  }
  MOTES.instanceMatrix.needsUpdate = true;
}

// ---- the hold point (v2 story): a blue position-hold marker where the spec says the drone must stay, a dashed drop line
// to a ground cross, and a white drift line from the marker to the drone when a gust pushes it off
function tubes(segs, r, m) {
  const gs = segs.map(([a, b]) => {
    const len = a.distanceTo(b), g = new THREE.CylinderGeometry(r, r, len, 6, 1, true); g.translate(0, len / 2, 0);
    g.applyMatrix4(new THREE.Matrix4().compose(a, new THREE.Quaternion().setFromUnitVectors(v3(0, 1, 0), b.clone().sub(a).normalize()), v3(1, 1, 1)));
    return g;
  });
  return noAO(new THREE.Mesh(mergeGeometries(gs), m));
}
const HOLD = new THREE.Group(); scene.add(HOLD);
const holdM = fxMat(BLUE, 1.05), holdM2 = fxMat(BLUE, .8);
{
  const R = .36, segs = [], arc = (a0, a1, n = 10) => { for (let k = 0; k < n; k++) { const u0 = a0 + (a1 - a0) * k / n, u1 = a0 + (a1 - a0) * (k + 1) / n; segs.push([v3(Math.cos(u0) * R, 0, Math.sin(u0) * R), v3(Math.cos(u1) * R, 0, Math.sin(u1) * R)]); } };
  for (let q = 0; q < 4; q++) { const c = q * Math.PI / 2 + Math.PI / 4; arc(c - .5, c + .5); }          // four corner brackets of a ring
  for (let q = 0; q < 4; q++) { const a = q * Math.PI / 2; segs.push([v3(Math.cos(a) * (R + .03), 0, Math.sin(a) * (R + .03)), v3(Math.cos(a) * (R - .06), 0, Math.sin(a) * (R - .06))]); }
  segs.push([v3(-.035, 0, 0), v3(.035, 0, 0)], [v3(0, 0, -.035), v3(0, 0, .035)]);
  HOLD.add(tubes(segs, .0024, holdM));
  const H0 = HOLDP.y - .005, drop = []; for (let y = -.06; y > -H0 + .02; y -= .09) drop.push([v3(0, y, 0), v3(0, Math.max(-H0, y - .045), 0)]);
  drop.push([v3(-.14, -H0, 0), v3(.14, -H0, 0)], [v3(0, -H0, -.14), v3(0, -H0, .14)]);
  HOLD.add(tubes(drop, .0018, holdM2));
}
const DRIFT = noAO(new THREE.Mesh(new THREE.CylinderGeometry(.0026, .0026, 1, 6, 1, true).translate(0, .5, 0), fxMat(OFF, .95)));
scene.add(DRIFT);
const DRIFT_DOT = noAO(new THREE.Mesh(new THREE.SphereGeometry(.011, 16, 10), DRIFT.material)); scene.add(DRIFT_DOT);
function placeHold(p, d, a, da) {          // p: hold point, d: drone centre, a: marker alpha, da: drift line alpha
  HOLD.visible = a > .01; HOLD.position.copy(p); holdM.opacity = a; holdM2.opacity = a * .7;
  const len = p.distanceTo(d);
  DRIFT.visible = DRIFT_DOT.visible = da > .01 && len > .01;
  if (!DRIFT.visible) return;
  DRIFT.material.opacity = da; DRIFT.position.copy(p); DRIFT.scale.set(1, len, 1);
  DRIFT.quaternion.setFromUnitVectors(V.set(0, 1, 0), V2.copy(d).sub(p).normalize()); DRIFT_DOT.position.copy(d);
}

// ---------------------------------------------------------------- v3 scenario: the launch pad, the flight path with its two
// waypoints, the heading line off the nose, and water dripping off the wet steel
const PADG = new THREE.Group(); scene.add(PADG); PADG.position.copy(PAD);
{
  const slab = mesh(new RoundedBoxGeometry(.56, .012, .56, 2, .006), clay(0x24282D, { roughness: .8 }), 0, .006, 0, { parent: PADG });
  slab.castShadow = false;
  const ringM = fxMat(OFF, .6), segs = [], R = .19; ringM.opacity = .75;
  for (let k = 0; k < 48; k++) { const a0 = k / 48 * Math.PI * 2, a1 = (k + 1) / 48 * Math.PI * 2; segs.push([v3(Math.cos(a0) * R, .0135, Math.sin(a0) * R), v3(Math.cos(a1) * R, .0135, Math.sin(a1) * R)]); }
  segs.push([v3(-.07, .0135, 0), v3(.07, .0135, 0)], [v3(0, .0135, -.07), v3(0, .0135, .07)]);
  PADG.add(tubes(segs, .0032, ringM));
  const cs = [];                                                             // blue corner brackets
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const c = v3(sx * .25, .0135, sz * .25); cs.push([c, v3(sx * .17, .0135, sz * .25)], [c, v3(sx * .25, .0135, sz * .17)]); }
  const cm = fxMat(BLUE, 1.05); cm.opacity = .9; PADG.add(tubes(cs, .0036, cm));
}
// the dashed flight path: up from the pad to waypoint 01, then along the bottom chord to the hold point (waypoint 02)
const PATHG = new THREE.Group(); scene.add(PATHG);
const pathM = fxMat(BLUE, .9), PATH_D = [];
{
  const legs = [[v3(PAD.x, .05, PAD.z), CLB], [CLB, HOLDP]];
  for (const [a, b] of legs) {
    const len = a.distanceTo(b), n = Math.floor(len / .085);
    for (let k = 0; k < n; k++) {
      const p0 = a.clone().lerp(b, k / n), p1 = a.clone().lerp(b, (k + .55) / n);
      const m = tubes([[p0, p1]], .0034, pathM); PATHG.add(m); PATH_D.push(m);
    }
  }
  for (const c of [CLB, HOLDP]) {                                            // waypoint diamonds
    const d = .055, P = [v3(d, 0, 0), v3(-d, 0, 0), v3(0, d * 1.3, 0), v3(0, -d * 1.3, 0), v3(0, 0, d), v3(0, 0, -d)];
    const e = [[0, 2], [0, 3], [1, 2], [1, 3], [4, 2], [4, 3], [5, 2], [5, 3], [0, 4], [4, 1], [1, 5], [5, 0]];
    const w = tubes(e.map(([i, j]) => [P[i].clone().add(c), P[j].clone().add(c)]), .0026, pathM); PATHG.add(w); w.userData.wp = true;
  }
}
function placePath(prog, a) {                    // prog: how much of the path is drawn (0..1), a: alpha
  PATHG.visible = a > .01; if (!PATHG.visible) return;
  pathM.opacity = .9 * a;
  const n = PATH_D.length;
  PATH_D.forEach((m, k) => { m.visible = k < prog * n; });
  PATHG.children.forEach((c) => { if (c.userData.wp) c.visible = prog > .98; });
}
// the heading line off the nose (drone-local, so it twists with the body): length 1, scaled to reach the target
const HDGL = new THREE.Group(); DRONE.add(HDGL);
{
  const segs = []; for (let z = -.14; z > -1; z -= .06) segs.push([v3(0, .004, z), v3(0, .004, Math.max(-1, z - .032))]);
  HDGL.add(tubes(segs, .0021, fxMat(BLUE, 1.0)));
}
function placeHdg(a, len) { HDGL.visible = a > .01; if (!HDGL.visible) return; HDGL.children[0].material.opacity = a; HDGL.scale.set(1, 1, len); }
// drips: water falling off the wet bottom chord (sim time, so they hang in the slow-motion hook)
const DRIP_N = 90;
const dripM = glow(0xD8E8FF, { transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
const DRIPS = noAO(new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6), dripM, DRIP_N)); DRIPS.frustumCulled = false; scene.add(DRIPS);
const DRIP0 = Array.from({ length: DRIP_N }, (_, i) => [BR.XN + (hash(i * 3.3) < .7 ? .055 : -.055) + (hash(i * 9.1) - .5) * .02, ZW - 2.2 + hash(i * 1.7) * 7.5, 1.1 + hash(i * 5.9) * 1.6, hash(i * 2.3)]);
function placeDrips(st, amt) {
  DRIPS.visible = amt > .01; if (!DRIPS.visible) return;
  dripM.opacity = .55 * amt;
  const y0 = BR.YB - .085, g = 3.2;
  for (let i = 0; i < DRIP_N; i++) {
    const [x, z, per, ph] = DRIP0[i];
    const u = ((st / per + ph) % 1) * per, form = .45;
    let y = y0, sx = .0032, sy = .0042;
    if (u < form) { const f = u / form; sx = sy = .0034 * f + .0004; y = y0 - .002 * f; }
    else { const tf = u - form; y = y0 - .5 * g * tf * tf; const v = g * tf; sy = .0035 + Math.min(.05, v * .012); sx = .0026; if (y < .01) { sx = sy = 0; } }
    M4.compose(V.set(x, y, z), Q.identity(), V2.set(sx, sy, sx)); DRIPS.setMatrixAt(i, M4);
  }
  DRIPS.instanceMatrix.needsUpdate = true;
}
