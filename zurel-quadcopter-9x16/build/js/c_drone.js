// ---------------------------------------------------------------- the quadcopter: a detailed mid-size X frame, modelled in metres
// motor order: 0 front-left (CW), 1 front-right (CCW), 2 rear-right (CW), 3 rear-left (CCW); nose is -Z
const DRONE = new THREE.Group(); DRONE.rotation.order = "YXZ"; scene.add(DRONE);
PARENT = DRONE;
// a 2x2 carbon twill: drawn once, used as a faint colour weave and a roughness map on the frame plates and arms
const CARBON = (() => {
  const draw = (lo, hi) => (g, w, h) => {
    const n = 16, c = w / n;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      const horiz = Math.floor((i + j) / 2) % 2 === 0, x = i * c, y = j * c;
      const gr = horiz ? g.createLinearGradient(x, y, x, y + c) : g.createLinearGradient(x, y, x + c, y);
      gr.addColorStop(0, `rgb(${lo},${lo},${lo})`); gr.addColorStop(.5, `rgb(${hi},${hi},${hi})`); gr.addColorStop(1, `rgb(${lo},${lo},${lo})`);
      g.fillStyle = gr; g.fillRect(x, y, c, c);
      g.strokeStyle = `rgba(0,0,0,.18)`; g.lineWidth = 1;
      for (let k = 1; k < 4; k++) { g.beginPath(); if (horiz) { g.moveTo(x, y + k * c / 4); g.lineTo(x + c, y + k * c / 4); } else { g.moveTo(x + k * c / 4, y); g.lineTo(x + k * c / 4, y + c); } g.stroke(); }
    }
  };
  const mk = (lo, hi, rep) => { const t = cvs(256, 256, draw(lo, hi)); t.colorSpace = THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); return t; };
  return { col: mk(196, 255, 42), rough: mk(120, 230, 42) };
})();
const MAT = {
  plate: clay(0x656B72, { roughness: .62, map: CARBON.col, roughnessMap: CARBON.rough }),
  arm: clay(0x535960, { roughness: .56, map: CARBON.col, roughnessMap: CARBON.rough }),
  board: clay(0x3A4148, { roughness: .55 }),
  chip: clay(0x1E2226, { roughness: .38 }),
  pin: metal(0xC2C7CC, .3),
  standoff: metal(0xA2A9B0, .3),
  bell: metal(0xB4BAC0, .26, { metalness: .7, side: THREE.DoubleSide }),
  bellDark: metal(0x5C636A, .34),
  wind: metal(0x9C8C7A, .36, { metalness: .55 }),
  prop: clay(0xAFB5BC, { roughness: .45 }),
  batt: clay(0x2E3338, { roughness: .55 }),
  strap: clay(0x23272B, { roughness: .85 }),
  wire: clay(0x2B2F34, { roughness: .5 }),
  skid: clay(0x5C626A, { roughness: .5 }),
  foam: clay(0x2A2E32, { roughness: .92 }),
  puck: clay(0xD6DADE, { roughness: .48 }),
  conn: clay(0xC9CCCF, { roughness: .6 }),
  glass: new THREE.MeshPhysicalMaterial({ color: 0x080B0E, roughness: .06, metalness: 0, clearcoat: 1, clearcoatRoughness: .04 }),
};
// merge many small indexed primitives into one mesh (chips' pins, windings, pads)
function bake(parts) {
  return mergeGeometries(parts.map(([g, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0]) => {
    const k = g.index ? g.clone() : g.clone(); k.applyMatrix4(new THREE.Matrix4().compose(v3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), v3(1, 1, 1))); return k;
  }), false);
}
const BOX = (w, h, d) => new THREE.BoxGeometry(w, h, d);
const circlePts = (r, n = 48, cx = 0, cy = 0) => Array.from({ length: n }, (_, i) => [cx + Math.cos(i / n * Math.PI * 2) * r, cy + Math.sin(i / n * Math.PI * 2) * r]);

// ---- plates: bottom plate (y 0), four arms sandwiched (y .0045), top plate on standoffs (y .035)
const R_ARM = .225, ARM_Y = .0045, ARM_T = .006, ARM_TOP = ARM_Y + ARM_T / 2;
const TOP_Y = .035, TOP_T = .0025, TOP_TOP = TOP_Y + TOP_T / 2;
{
  const holes = [{ box: [-.022, -.056, .044, .02, .006] }, { box: [-.022, .036, .044, .02, .006] }, { box: [-.008, -.024, .016, .048, .006] }];
  for (const [x, y] of [[.03, .03], [-.03, .03], [.03, -.03], [-.03, -.03]]) holes.push({ r: .0016, x, y });
  for (const [x, y] of [[.045, .02], [-.045, .02], [.045, -.02], [-.045, -.02], [.02, .058], [-.02, .058], [.02, -.058], [-.02, -.058]]) holes.push({ r: .0015, x, y });
  mesh(plateGeo(rrect(.12, .15, .014), holes, .003), MAT.plate, 0, 0, 0);
  const th = [{ box: [-.009, .014, .018, .012, .004] }];
  for (const s of [-1, 1]) for (const t of [-1, 1]) th.push({ r: .0016, x: s * .01525, y: t * .01525 });
  for (const [x, y] of [[-.034, -.044], [.034, -.044], [-.034, .044], [.034, .044]]) th.push({ r: .0062, x, y });
  for (const s of [-1, 1]) th.push({ box: [s > 0 ? .026 : -.04, -.012, .014, .024, .005] });
  mesh(plateGeo(rrect(.1, .13, .012), th, TOP_T), MAT.plate, 0, TOP_Y, 0);
  // standoffs and their screw heads
  const sh = [], hd = [];
  for (const [x, z] of [[.045, .02], [-.045, .02], [.045, -.02], [-.045, -.02], [.02, .058], [-.02, .058], [.02, -.058], [-.02, -.058]]) {
    sh.push([new THREE.CylinderGeometry(.0028, .0028, TOP_Y - .0015 - TOP_T / 2, 6), x, (TOP_Y - TOP_T / 2 + .0015) / 2, z]);
    hd.push([new THREE.CylinderGeometry(.0024, .0024, .0012, 16), x, TOP_TOP + .0006, z], [new THREE.CylinderGeometry(.0024, .0024, .0012, 16), x, -.0021, z]);
  }
  mesh(bake(sh), MAT.standoff); mesh(bake(hd), MAT.bellDark);
}
function armOutline() {
  const pts = [], w = .0135, pr = .0215, x0 = .016, aj = Math.asin(w / pr);
  pts.push([x0, -w]);
  for (let i = 0; i <= 36; i++) { const a = Math.PI + aj + i / 36 * (2 * Math.PI - 2 * aj); pts.push([R_ARM + pr * Math.cos(a), pr * Math.sin(a)]); }
  pts.push([x0, w]);
  return pts;
}
const ARM_PHI = [135, 45, -45, -135].map((d) => d * Math.PI / 180);
const DIRS = [-1, 1, -1, 1];                              // rotation sign: -1 CW, +1 CCW (seen from above)
const MP = ARM_PHI.map((f) => v3(R_ARM * Math.cos(f), ARM_TOP, -R_ARM * Math.sin(f)));
const along = (i, r, y = 0, off = 0) => { const f = ARM_PHI[i]; return v3(r * Math.cos(f) + off * Math.sin(f), y, -r * Math.sin(f) + off * Math.cos(f)); };
{
  const holes = [{ r: .0045, x: R_ARM, y: 0 }, { r: .0016, x: .028, y: 0 }, { r: .0016, x: .042, y: 0 }];
  for (const x of [.062, .101, .14]) holes.push({ box: [x, -.0058, .03, .0116, .0048] });
  for (let k = 0; k < 4; k++) { const a = Math.PI / 4 + k * Math.PI / 2; holes.push({ r: .0015, x: R_ARM + Math.cos(a) * .0095, y: Math.sin(a) * .0095 }); }
  const g = plateGeo(armOutline(), holes, ARM_T, .0008);
  for (let i = 0; i < 4; i++) mesh(g, MAT.arm, 0, ARM_Y, 0, { ry: ARM_PHI[i] });
}

// ---- ESC (4-in-1) between the plates, flight controller on top of the top plate
const ESC_Y = .0118, FC_Y = .0432;
const FC = new THREE.Group(); DRONE.add(FC);
{
  rbox(.036, .0016, .036, MAT.board, 0, ESC_Y, 0, .0012);
  const mos = [], pads = [];
  for (let k = 0; k < 8; k++) { const a = k / 8 * Math.PI * 2 + Math.PI / 8; mos.push([BOX(.0046, .0011, .0036), Math.cos(a) * .0105, ESC_Y + .0013, Math.sin(a) * .0105, 0, -a]); }
  mesh(bake(mos), MAT.chip);
  for (let i = 0; i < 4; i++) for (let w = -1; w <= 1; w++) { const p = along(i, .0215, ESC_Y + .0009, w * .0024); pads.push([BOX(.0022, .0004, .0028), p.x, p.y, p.z, 0, ARM_PHI[i]]); }
  mesh(bake(pads), MAT.pin);
  mesh(bake([[BOX(.0062, .001, .0062), 0, ESC_Y + .0013, 0]]), MAT.chip);
  // the big capacitor and the battery leads at the back
  const cap = cyl(.0047, .0047, .017, MAT.puck, .011, ESC_Y + .006, .03, 24, { rx: Math.PI / 2 });
  cyl(.0048, .0048, .0015, MAT.bellDark, .011, ESC_Y + .006, .0217, 24, { rx: Math.PI / 2 });
  for (const s of [-1, 1]) {
    const c = new THREE.CatmullRomCurve3([v3(s * .004, ESC_Y + .001, .017), v3(s * .004, ESC_Y + .002, .045), v3(s * .0045, .006, .066), v3(s * .0045, -.004, .076), v3(s * .0045, -.012, .07)]);
    mesh(new THREE.TubeGeometry(c, 40, .0017, 8), MAT.wire);
  }
  rbox(.017, .008, .011, MAT.conn, 0, -.0075, .078, .0012);
  // flight controller: board, MCU with pins, IMU, baro, crystal, connectors, USB, grommets
  PARENT = FC;
  rbox(.036, .0016, .036, MAT.board, 0, FC_Y, 0, .0012);
  const pinsG = [];
  for (let k = 0; k < 12; k++) {
    const o = -.0044 + k * .0008;
    pinsG.push([BOX(.0004, .0004, .0014), o, FC_Y + .001, .0058], [BOX(.0004, .0004, .0014), o, FC_Y + .001, -.0058 + .004]);
    pinsG.push([BOX(.0014, .0004, .0004), .0058, FC_Y + .001, o + .002], [BOX(.0014, .0004, .0004), -.0058, FC_Y + .001, o + .002]);
  }
  mesh(bake(pinsG), MAT.pin);
  rbox(.0104, .0013, .0104, MAT.chip, 0, FC_Y + .0014, .002, .0004);
  const IMU_P = v3(-.0085, FC_Y + .0012, -.0095);
  rbox(.0036, .0009, .0036, MAT.chip, IMU_P.x, IMU_P.y, IMU_P.z, .0003);
  rbox(.0026, .0008, .0021, MAT.chip, .009, FC_Y + .0012, -.0105, .0002);
  rbox(.0032, .0008, .0013, MAT.pin, -.0105, FC_Y + .0012, .0075, .0002);
  const smd = [];
  for (let k = 0; k < 18; k++) smd.push([BOX(.0011, .0005, .0006), (hash(k * 3.3) - .5) * .028, FC_Y + .001, (hash(k * 7.9) - .5) * .028]);
  mesh(bake(smd), MAT.bellDark);
  const cn = [];
  for (const [x, z, ry] of [[0, -.0155, 0], [.0155, .006, Math.PI / 2], [-.0155, .006, Math.PI / 2], [.008, .0155, 0]]) cn.push([BOX(.0075, .0038, .0032), x, FC_Y + .0027, z, 0, ry]);
  mesh(bake(cn), MAT.conn);
  rbox(.0085, .0028, .006, MAT.standoff, -.0128, FC_Y + .0022, -.001, .0006);
  const gr = [];
  for (const s of [-1, 1]) for (const t of [-1, 1]) { gr.push([new THREE.CylinderGeometry(.0028, .0028, FC_Y - TOP_TOP - .0008, 14), s * .01525, (FC_Y + TOP_TOP) / 2 - .0004, t * .01525]); gr.push([new THREE.CylinderGeometry(.0021, .0021, .0016, 6), s * .01525, FC_Y + .0016, t * .01525]); }
  mesh(bake(gr), MAT.foam);
  // the ribbon from the ESC up through the top plate slot to the FC
  for (let k = 0; k < 6; k++) {
    const x = -.0035 + k * .0014;
    const c = new THREE.CatmullRomCurve3([v3(x, ESC_Y + .001, -.0165), v3(x, ESC_Y + .006, -.021), v3(x, .028, -.021), v3(x, FC_Y - .002, -.019), v3(x, FC_Y + .0022, -.0162)]);
    mesh(new THREE.TubeGeometry(c, 24, .00055, 5), k % 2 ? MAT.wire : MAT.bellDark);
  }
  PARENT = DRONE;
  FC.userData.imu = IMU_P; FC.userData.mcu = v3(0, FC_Y + .0022, .002);
}
// motor wires: three per motor from the ESC pads along the arm; the middle one doubles as the pulse path
const WIREPATH = [];
for (let i = 0; i < 4; i++) {
  for (let w = -1; w <= 1; w++) {
    const o = w * .0024, rs = [[.0215, ESC_Y + .0011], [.03, ARM_TOP + .0022], [.05, ARM_TOP + .0012], [.12, ARM_TOP + .0012], [.185, ARM_TOP + .0012], [.2, ARM_TOP + .0026], [.207, ARM_TOP + .004]];
    const c = new THREE.CatmullRomCurve3(rs.map(([r, y]) => along(i, r, y, o)));
    mesh(new THREE.TubeGeometry(c, 60, .00095, 6), MAT.wire);
    if (w === 0) WIREPATH[i] = c;
  }
  for (const r of [.085, .15]) { const p = along(i, r, ARM_TOP + .0012); mesh(BOX(.0028, .0034, .0095), MAT.foam, p.x, p.y, p.z, { ry: ARM_PHI[i] }); }
}

// ---- battery under the bottom plate, with straps and a printed label
const BATT = new THREE.Group(); DRONE.add(BATT);
{
  PARENT = BATT;
  rbox(.052, .032, .126, MAT.batt, 0, -.0188, 0, .004);
  for (const z of [-.034, .034]) rbox(.0545, .0345, .013, MAT.strap, 0, -.0188, z, .003);
  for (const z of [-.034, .034]) rbox(.012, .002, .016, MAT.bellDark, 0, -.001, z, .0006);
  const lbl = new THREE.Mesh(new THREE.PlaneGeometry(.098, .024), lateMat("batt", new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .6, transparent: true })));
  lbl.position.set(.0262, -.0188, 0); lbl.rotation.y = Math.PI / 2; BATT.add(lbl); lbl.receiveShadow = true;
  const lbl2 = lbl.clone(); lbl2.position.x = -.0262; lbl2.rotation.y = -Math.PI / 2; BATT.add(lbl2);
  PARENT = DRONE;
}

// ---- front camera between the plates, GPS mast at the back, receiver antennas
{
  const CAMG = new THREE.Group(); CAMG.position.set(0, .019, -.062); CAMG.rotation.x = .3; DRONE.add(CAMG); PARENT = CAMG;
  rbox(.019, .019, .016, MAT.chip, 0, 0, 0, .002);
  cyl(.0068, .0072, .009, MAT.bellDark, 0, 0, -.012, 28, { rx: Math.PI / 2 });
  cyl(.0074, .0074, .0016, MAT.standoff, 0, 0, -.0158, 28, { rx: Math.PI / 2 });
  cyl(.0052, .0052, .0008, MAT.glass, 0, 0, -.0166, 28, { rx: Math.PI / 2 });
  PARENT = DRONE;
  for (const s of [-1, 1]) rbox(.0016, .022, .03, MAT.plate, s * .0113, .019, -.058, .0006);
  cyl(.0045, .0055, .004, MAT.bellDark, 0, TOP_TOP + .002, .052, 20);
  cyl(.0024, .0024, .075, MAT.standoff, 0, TOP_TOP + .0395, .052, 14);
  cyl(.0035, .0035, .004, MAT.bellDark, 0, TOP_TOP + .016, .052, 14);
  const pk = cyl(.024, .024, .007, MAT.puck, 0, TOP_TOP + .08, .052, 48);
  const dome = mesh(new THREE.SphereGeometry(.024, 48, 12, 0, Math.PI * 2, 0, Math.PI / 2), MAT.puck, 0, TOP_TOP + .0835, .052); dome.scale.y = .22;
  const arrow = new THREE.Shape(); arrow.moveTo(0, .011); arrow.lineTo(.0065, -.004); arrow.lineTo(0, -.001); arrow.lineTo(-.0065, -.004); arrow.closePath();
  const ag = new THREE.ExtrudeGeometry(arrow, { depth: .0006, bevelEnabled: false }); ag.rotateX(-Math.PI / 2);
  mesh(ag, MAT.bellDark, 0, TOP_TOP + .0889, .052);
  for (const s of [-1, 1]) {
    const a = new THREE.CatmullRomCurve3([v3(s * .03, TOP_TOP, .058), v3(s * .036, TOP_TOP + .02, .07), v3(s * .052, TOP_TOP + .045, .09)]);
    mesh(new THREE.TubeGeometry(a, 20, .0011, 6), MAT.wire);
    const tip = mesh(new THREE.CylinderGeometry(.0017, .0017, .016, 10), MAT.puck, s * .049, TOP_TOP + .041, .087);
    tip.lookAt(DRONE.localToWorld(v3(s * .06, TOP_TOP + .056, .1))); tip.rotateX(Math.PI / 2);
    cyl(.0028, .0028, .007, MAT.bellDark, s * .03, TOP_TOP + .0035, .058, 12);
  }
}

// ---- landing gear: two skids on splayed legs
{
  const legs = [];
  for (const s of [-1, 1]) {
    for (const z of [-.04, .04]) {
      const c = new THREE.CatmullRomCurve3([v3(s * .045, -.003, z), v3(s * .062, -.05, z * 1.1), v3(s * .083, -.103, z * 1.2)]);
      mesh(new THREE.TubeGeometry(c, 20, .0034, 10), MAT.skid);
      rbox(.014, .006, .014, MAT.bellDark, s * .045, -.0045, z, .0012);
      legs.push([new THREE.CylinderGeometry(.0058, .0058, .012, 14), s * .083, -.104, z * 1.2, Math.PI / 2]);
    }
    cyl(.0042, .0042, .2, MAT.skid, s * .083, -.104, 0, 16, { rx: Math.PI / 2 });
    for (const z of [-.1, .1]) cyl(.0062, .0062, .012, MAT.foam, s * .083, -.104, z, 16, { rx: Math.PI / 2 });
  }
  mesh(bake(legs), MAT.bellDark);
}

// ---- propeller blade: a twisted, cambered airfoil lofted along the span (CCW; mirrored for CW)
function bladeGeo(mir) {
  const N = 30, K = 10, r0 = .006, r1 = .121, pos = [], idx = [], col = [];
  const prof = [];
  for (let k = 0; k < K; k++) prof.push((1 - Math.cos(Math.PI * k / (K - 1))) / 2);
  for (let i = 0; i < N; i++) {
    const t = i / (N - 1), r = lerp(r0, r1, t);
    let c = lerp(.013, .0245, smr(clamp(t / .3))) * (1 - .5 * smr(clamp((t - .35) / .6)));
    if (t > .86) c *= Math.sqrt(Math.max(.02, 1 - ((t - .86) / .14) ** 2));
    const th = Math.min(.68, Math.atan(.114 / (2 * Math.PI * Math.max(r, .02)))), tc = lerp(.15, .075, t), cam = .045;
    const d = [0, Math.sin(th), -Math.cos(th)], n = [0, Math.cos(th), Math.sin(th)];
    const sweep = .004 * t * t;
    const ring = [];
    for (let k = 0; k < K; k++) ring.push([prof[k], 1]);
    for (let k = K - 2; k >= 1; k--) ring.push([prof[k], -1]);
    for (const [u, sd] of ring) {
      const yt = 5 * tc * (.2969 * Math.sqrt(u) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4);
      const yc = cam * 4 * u * (1 - u);
      const a = (.3 - u) * c, b = (yc + sd * yt) * c;
      let z = a * d[2] + b * n[2] + sweep;
      pos.push(r, a * d[1] + b * n[1], mir ? -z : z);
      const tip = t > .8 && t < .87;                         // a painted tip band (blue), like real props
      col.push(...(tip ? [.42, .74, 1.2] : [1, 1, 1]));
    }
  }
  const L = 2 * K - 2;
  for (let i = 0; i < N - 1; i++) for (let j = 0; j < L; j++) {
    const a = i * L + j, b = i * L + (j + 1) % L, c = (i + 1) * L + j, e = (i + 1) * L + (j + 1) % L;
    if (mir) idx.push(a, b, c, b, e, c); else idx.push(a, c, b, b, c, e);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx);
  const g2 = g.clone(); g2.rotateY(Math.PI);
  const m = mergeGeometries([g, g2]); m.computeVertexNormals(); return m;
}
const BLADE = [bladeGeo(false), bladeGeo(true)];      // [CCW, CW]
// a motion-blur disc: a faint film with a trail behind each blade (spread grows with speed)
const discMat = (dir) => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, side: THREE.DoubleSide,
  uniforms: { uA: { value: 0 }, uSpread: { value: .5 }, uDir: { value: dir }, uC: { value: new THREE.Color(0xD5DAE0) } },
  vertexShader: `varying vec2 vP; void main(){ vP = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
  fragmentShader: `uniform float uA, uSpread, uDir; uniform vec3 uC; varying vec2 vP;
    void main(){
      float r = length(vP); float th = atan(vP.y * uDir, vP.x);
      float d = mod(th + 6.2831853, 3.14159265);
      float trail = exp(-d / max(uSpread, .02));
      float rr = smoothstep(.009, .016, r) * (1. - smoothstep(.112, .121, r));
      float tip = smoothstep(.1, .116, r) * (1. - smoothstep(.116, .121, r));
      float a = (trail * .55 + .07 + tip * .12) * rr * uA;
      gl_FragColor = vec4(uC * (.8 + .4 * trail), a);
    }`,
});

// ---- motors with props
const MOT = [];
for (let i = 0; i < 4; i++) {
  const G = new THREE.Group(); G.position.copy(MP[i]); DRONE.add(G); PARENT = G;
  cyl(.0148, .0152, .0028, MAT.bellDark, 0, .0014, 0, 40);
  const wd = [];
  for (let k = 0; k < 12; k++) { const a = k / 12 * Math.PI * 2; wd.push([BOX(.0042, .0072, .0028), Math.cos(a) * .0098, .0068, Math.sin(a) * .0098, 0, -a]); }
  wd.push([new THREE.CylinderGeometry(.0068, .0068, .0074, 24), 0, .0067, 0]);
  mesh(bake(wd), MAT.wind);
  const bell = new THREE.Group(); G.add(bell); PARENT = bell;
  cyl(.0156, .0156, .0092, MAT.bell, 0, .0131, 0, 48, { open: true });
  const capHoles = []; for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; capHoles.push({ r: .0033, x: Math.cos(a) * .0094, y: Math.sin(a) * .0094 }); }
  mesh(plateGeo(circlePts(.0156, 48), capHoles, .0018, .0004), MAT.bell, 0, .0186, 0);
  for (const y of [.0092, .0172]) mesh(new THREE.TorusGeometry(.0157, .00045, 6, 48), MAT.bellDark, 0, y, 0, { rx: Math.PI / 2 });
  cyl(.0028, .0028, .009, MAT.standoff, 0, .0236, 0, 16);
  const prop = new THREE.Group(); prop.position.y = .0262; G.add(prop); PARENT = prop;
  cyl(.0086, .0086, .0066, MAT.prop, 0, 0, 0, 32);
  const bm = MAT.prop.clone(); bm.transparent = true; bm.vertexColors = true;
  const blades = mesh(BLADE[DIRS[i] > 0 ? 0 : 1], bm);
  cyl(.0043, .0043, .005, MAT.standoff, 0, .0055, 0, 6);
  mesh(new THREE.SphereGeometry(.003, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), MAT.standoff, 0, .008, 0);
  const disc = noAO(new THREE.Mesh(new THREE.RingGeometry(.008, .122, 96, 1).rotateX(-Math.PI / 2), discMat(DIRS[i])));
  disc.position.y = .0005; disc.renderOrder = 2; prop.add(disc);
  PARENT = G;
  // FX on the motor: an underglow ring and the arm LED (blue, driven per shot)
  const ringM = glow(BLUE, { transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
  const ring = noAO(mesh(new THREE.TorusGeometry(.0205, .0009, 8, 64), ringM, 0, .0015, 0, { rx: Math.PI / 2 }));
  const discGlowM = glow(BLUE, { transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
  const discGlow = noAO(mesh(new THREE.RingGeometry(.118, .1235, 96).rotateX(-Math.PI / 2), discGlowM, 0, .027, 0));
  PARENT = DRONE;
  const ledM = glow(BLUE, { transparent: true, opacity: .0 });
  const lp = along(i, .17, ARM_Y - ARM_T / 2 - .0009);
  const led = noAO(mesh(BOX(.012, .0016, .0055), ledM, lp.x, lp.y, lp.z, { ry: ARM_PHI[i] }));
  MOT.push({ G, prop, blades, bm, disc, ring, ringM, discGlowM, ledM, dir: DIRS[i] });
}
PARENT = scene;

// drone pose and per-motor looks
const CG = v3(0, .005, 0);                      // centre of mass (local)
function poseDrone(p) {
  DRONE.position.set(p.x, p.y, p.z);
  DRONE.rotation.set(p.pitch || 0, p.yaw || 0, p.roll || 0, "YXZ");      // yaw last: pitch and roll stay in the body frame
  DRONE.updateMatrixWorld(true);
}
function lookMotor(i, angle, blur, glowK, ringK, ledK) {
  const m = MOT[i];
  m.prop.rotation.y = angle * m.dir;
  m.disc.material.uniforms.uA.value = clamp(blur);
  m.disc.material.uniforms.uSpread.value = .15 + 1.3 * clamp(blur);
  m.bm.opacity = 1 - .55 * clamp((blur - .55) / .45);
  m.bm.depthWrite = m.bm.opacity > .95;
  m.ringM.opacity = clamp(ringK); m.discGlowM.opacity = clamp(glowK) * .9;
  m.ledM.color.set(BLUE).multiplyScalar(.12 + .9 * clamp(ledK)); m.ledM.opacity = 1;
}
