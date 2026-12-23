
// ================================================================ TRUE FILE 04: THE LAST FLIGHT (Amelia Earhart and Fred Noonan, 2 July 1937)
// Sets, far apart in one world and shown one at a time: the Pacific with Howland Island at the origin (north is -z, east
// is +x); the airfield (x -1500: Lae, Hawaii, Miami and California by toggles); the Irish pasture (x 1500); Nikumaroro
// (x 3000); and the indoor sets along z -3000: the desk (x 0), the globe (x 60), the Pacific map (x 120), the sonar screen
// (x 180) and the Itasca's radio room (x 400). Shots named r_* are the 9:16 reel's.

const PV = new THREE.Vector3(), RV = new THREE.Vector3(), UPV = new THREE.Vector3(0, 1, 0);
const TONE_M = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, metalness: .04 });
const HULL_M = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62, metalness: 0 });
function tone3(geo, cuts, cols) {                       // vertex colours by height: cols[i] above cuts[i] (cuts high to low), the last below all
  const p = geo.attributes.position, c = new Float32Array(p.count * 3), C3 = cols.map((x) => new THREE.Color(x));
  for (let i = 0; i < p.count; i++) { let k = cuts.findIndex((q) => p.getY(i) > q); if (k < 0) k = cuts.length; c[i * 3] = C3[k].r; c[i * 3 + 1] = C3[k].g; c[i * 3 + 2] = C3[k].b; }
  geo.setAttribute("color", new THREE.BufferAttribute(c, 3)); return geo;
}
const tmesh = (geo, parent, m) => { const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; parent.add(o); return o; };
function slab(pts, depth, parent, rot, m) {             // a flat extruded shape (wings, fins); see the rotations in use below
  const sh = new THREE.Shape(pts.map(([a, b]) => new THREE.Vector2(a, b)));
  const geo = new THREE.ExtrudeGeometry(sh, { depth, bevelEnabled: true, bevelThickness: .05, bevelSize: .05, bevelSegments: 1 }); geo.translate(0, 0, -depth / 2);
  geo.rotateX(rot[0]); geo.rotateY(rot[1]); geo.rotateZ(rot[2]); return tmesh(geo, parent, m);
}
function rod(a, b, r, c, parent, cast = false) {        // a thin rod between two points (wires, struts, masts)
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
const lateE = (key, k = 1) => { const m = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: k, roughness: .7 }); LATE.push([m, key, "emissiveMap"]); return m; };
function sunGlow(dir, c, k = 1) { skyU.uGlowD.value.set(...dir); skyU.uGlowC.value.set(c); skyU.uGlow.value = k; }
const F2 = (w, p) => (PORT ? p : w);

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
const CL_DAY = cloudField(SKYG, 60, [-900, 900], [100, 135], [-900, 900], 16, 0xf4f6f8, 3);
const CL_LOW = cloudField(SKYG, 90, [-900, 900], [22, 34], [-900, 900], 9, 0xf2f4f6, 11);
const CL_DAWN = cloudField(SKYG, 80, [-900, 900], [20, 32], [-900, 900], 10, 0xd8a090, 17);
const CL_DUSK = cloudField(SKYG, 60, [-900, 900], [80, 120], [-900, 900], 18, 0x7a5a6a, 23);
const CL_NIGHT = cloudField(SKYG, 90, [-900, 900], [16, 26], [-900, 900], 11, 0x3a4462, 29);
const CL_SETS = [CL_DAY, CL_LOW, CL_DAWN, CL_DUSK, CL_NIGHT];
const shallowM = new THREE.MeshStandardMaterial({ color: 0x5ad0d0, transparent: true, opacity: .55, roughness: .25, depthWrite: false });
const surfM = new THREE.MeshStandardMaterial({ color: 0xf4f8fa, transparent: true, opacity: .75, roughness: .6, depthWrite: false });
const frondGeo = new RoundedBoxGeometry(.55, .08, 2.7, 2, .03); frondGeo.translate(0, 0, 1.25);
function palmField(parent, spots, o = {}) {          // instanced palms: a curved trunk of six blocks and seven drooping fronds
  const n = spots.length, trunk = new THREE.InstancedMesh(rbg(.5, .95, .5, .12), pm(0x8a6a48, { roughness: .9 }), n * 6), fr = new THREE.InstancedMesh(frondGeo, pm(0x3f7a3a, { roughness: .8 }), n * 7);
  const col = new THREE.Color(), E = new THREE.Euler();
  spots.forEach(([x, z, s = 1, y0 = 0], i) => {
    const la = hash(i * 3.3 + (o.seed ?? 0)) * 6.28, lk = .12 + hash(i * 1.7) * .14;
    let tx = 0, tz = 0, ty = 0;
    for (let k = 0; k < 6; k++) { tx = Math.cos(la) * lk * k * k * .35 * s; tz = Math.sin(la) * lk * k * k * .35 * s; ty = (k * .9 + .45) * s;
      Q.setFromEuler(E.set(Math.sin(la) * lk * k * .3, 0, -Math.cos(la) * lk * k * .3)); M4.compose(PP.set(x + tx, y0 + ty, z + tz), Q, SC.set(s * (1 - k * .05), s, s * (1 - k * .05))); trunk.setMatrixAt(i * 6 + k, M4); }
    for (let j = 0; j < 7; j++) { Q.setFromEuler(E.set(.35 + hash(i * 7 + j) * .4, j / 7 * 6.28 + hash(i) * 2, 0, "YXZ")); M4.compose(PP.set(x + tx, y0 + ty + .45 * s, z + tz), Q, SC.set(s, s, s)); fr.setMatrixAt(i * 7 + j, M4);
      fr.setColorAt(i * 7 + j, col.set(0x3f7a3a).offsetHSL((hash(i * 9 + j) - .5) * .05, 0, (hash(i * 5 + j) - .5) * .1)); }
  });
  for (const m of [trunk, fr]) { m.castShadow = o.cast ?? true; m.receiveShadow = true; m.frustumCulled = false; parent.add(m); }
}
function scrub(parent, spots, c = 0x5a8a44) {         // low bushes: flattened blobs, instanced
  const im = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), pm(c, { roughness: .9, flatShading: true }), spots.length), col = new THREE.Color();
  spots.forEach(([x, y, z, s], i) => { M4.compose(PP.set(x, y, z), Q.setFromAxisAngle(UPV, hash(i * 3.7) * 6), SC.set(s * 1.3, s * .6, s)); im.setMatrixAt(i, M4); im.setColorAt(i, col.set(c).offsetHSL((hash(i * 5) - .5) * .04, 0, (hash(i * 9) - .5) * .12)); });
  im.castShadow = im.receiveShadow = true; im.frustumCulled = false; parent.add(im); return im;
}

// ---------------------------------------------------------------- the Lockheed Electra 10E, NR16020 (nose toward +z; its left wing toward +x)
const AL_M = new THREE.MeshStandardMaterial({ color: 0xd6dae0, roughness: .3, metalness: .28, side: DS });
const GLASSD_M = new THREE.MeshStandardMaterial({ color: 0x1c2a36, roughness: .08, metalness: .5 });
const GLASS_M = new THREE.MeshStandardMaterial({ color: 0xa8c4dc, transparent: true, opacity: .1, roughness: .05, metalness: .3, depthWrite: false, side: DS });
const PROPDISC_M = new THREE.MeshBasicMaterial({ color: 0x9aa4b0, transparent: true, opacity: .1, depthWrite: false, side: DS });
const REG_M = lateM("reg", { transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, roughness: .4 });
const WALLC = 0x7c8672, FRAMEC = 0x4a5048;
function makeElectra() {
  const g = grp(WORLD), body = grp(g), skin = grp(body), cab = grp(body);
  const prof = [[0, -8.9], [.2, -8.8], [.45, -8.2], [.82, -6.4], [1.22, -4], [1.5, -1.4], [1.6, 1.0], [1.6, 4.4], [1.55, 5.8], [1.35, 6.9], [1.0, 7.7], [.55, 8.2], [0, 8.4]];
  const lg = new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), 30); lg.rotateX(Math.PI / 2); lg.scale(.95, 1.12, 1); tmesh(lg, skin, AL_M);
  const ws = rb(2.2, .62, 1.5, .24, 0, 0, 1.3, 5.75, skin, false); ws.material = GLASSD_M; ws.rotation.x = -.22;
  for (const s of [-1, 1]) { const w = rb(.06, .46, 2.0, .03, 0, s * 1.33, 1.02, 4.9, skin, false); w.material = GLASSD_M; w.rotation.z = s * .38;
    for (const z of [2.2, .8, -.6]) { const c = rb(.06, .42, .55, .03, 0, s * 1.37, .72, z, skin, false); c.material = GLASSD_M; c.rotation.z = s * .3; } }
  const AM = (o) => { o.material = AL_M; return o; };
  // the low wing (a little dihedral), the registration on top of the right wing and under the left one, the nav lights
  const nav = [];
  for (const s of [-1, 1]) {
    const wg = grp(body, s * 1.0, -1.15, 0); wg.rotation.z = s * .05;
    slab([[0, 3.6], [s * 11.4, 2.0], [s * 11.9, 1.4], [s * 11.6, .5], [0, -1.4]], .38, wg, [Math.PI / 2, 0, 0], AL_M);
    const reg = new THREE.Mesh(GEO.reg ??= new THREE.PlaneGeometry(5.6, 1.2), REG_M); reg.renderOrder = 3;
    if (s < 0) { reg.rotation.set(-Math.PI / 2, 0, Math.PI); reg.position.set(-6.4, .25, 1.0); } else { reg.rotation.set(Math.PI / 2, 0, 0); reg.position.set(6.4, -.25, 1.0); }
    wg.add(reg);
    const tip = rb(.16, .16, .32, .05, 0, s * 11.75, 0, 1.4, wg, false); tip.material = em(s > 0 ? 0xff3030 : 0x30ff70, 0); nav.push(tip);
  }
  // the two engines: cowlings, nacelles over the wing, two-blade props
  const props = [];
  for (const s of [-1, 1]) {
    const x0 = s * 3.9;
    const cw = new THREE.CylinderGeometry(.95, .92, 1.3, 22); cw.rotateX(Math.PI / 2); cw.translate(x0, -.85, 4.55); tmesh(cw, body, AL_M);
    const nc = new THREE.CylinderGeometry(.86, .42, 5.0, 18); nc.rotateX(Math.PI / 2); nc.translate(x0, -.92, 1.4); tmesh(nc, body, AL_M);
    const ring = cyl(.78, .78, .1, 0x15161a, x0, -.85, 5.2, 20, body); ring.rotation.x = Math.PI / 2;
    const p = grp(body, x0, -.85, 5.35);
    const sp = new THREE.Mesh(GEO.spin ??= new THREE.ConeGeometry(.3, .62, 14), pm(0xd8dce2, { metalness: .3, roughness: .3 })); sp.rotation.x = Math.PI / 2; sp.position.z = .28; p.add(sp);
    const bl = grp(p); for (let i = 0; i < 2; i++) { const b = grp(bl); b.rotation.z = i * Math.PI; rb(.3, 2.15, .07, .04, 0x2a2c30, 0, 1.15, 0, b).rotation.y = .3; rb(.31, .2, .08, .02, 0xe8c030, 0, 2.15, 0, b, false).rotation.y = .3; }
    const disc = new THREE.Mesh(GEO.pdisc ??= new THREE.CircleGeometry(2.3, 32), PROPDISC_M); disc.position.z = .04; p.add(disc);
    props.push({ p, bl, disc, s });
  }
  // the tail: a stabiliser with two oval fins
  for (const s of [-1, 1]) slab([[0, -6.3], [s * 4.3, -6.9], [s * 4.4, -8.0], [0, -8.5]], .16, body, [Math.PI / 2, 0, 0], AL_M).position.y = .3;
  for (const s of [-1, 1]) { const pts = []; for (let i = 0; i < 22; i++) { const a = i / 22 * 6.283; pts.push([-7.45 + Math.cos(a) * 1.25, .85 + Math.sin(a) * 1.65]); } slab(pts, .16, body, [0, -Math.PI / 2, 0], AL_M).position.x = s * 4.35; }
  const tailL = rb(.14, .14, .2, .05, 0, 0, .5, -8.9, body, false); tailL.material = em(0xfff4e0, 0); nav.push(tailL);
  // the direction-finder loop over the cockpit, the antenna mast and wires to the fins
  bx(.08, .42, .08, 0x3a3e44, 0, 1.95, 3.6, skin); { const lp = new THREE.Mesh(new THREE.TorusGeometry(.36, .05, 6, 22), pm(0x3a3e44)); lp.position.set(0, 2.5, 3.6); lp.rotation.y = Math.PI / 2; skin.add(lp); }
  bx(.07, .8, .07, 0x3a3e44, 0, 2.15, 1.0, skin); for (const s of [-1, 1]) rod([0, 2.5, 1.0], [s * 4.35, 2.45, -7.4], .014, 0x2a2c30, skin);
  // the gear (main wheels under the engines, a tail wheel)
  const gear = grp(body);
  for (const s of [-1, 1]) { bx(.2, 1.1, .2, 0x6a7078, s * 3.9, -2.15, 2.4, gear); cyl(.62, .62, .36, 0x16161a, s * 3.9, -2.75, 2.4, 18, gear).rotation.z = Math.PI / 2; }
  bx(.12, .5, .12, 0x6a7078, 0, -1.2, -7.8, gear); cyl(.25, .25, .16, 0x16161a, 0, -1.4, -7.8, 12, gear).rotation.z = Math.PI / 2;
  // ---- the cockpit inside (only shown with the camera in it): seats, yoke, the panel, the windscreen frame, the cabin with fuel tanks
  bx(2.9, .1, 4.4, 0x34383a, 0, -.98, 4.45, cab); bx(3.0, .1, 4.4, WALLC, 0, 1.72, 4.45, cab);
  for (const s of [-1, 1]) { bx(.1, 1.45, 4.4, WALLC, s * 1.45, -.25, 4.45, cab); bx(.1, .22, 4.4, WALLC, s * 1.45, 1.6, 4.45, cab);
    for (const z of [2.4, 3.7, 5.0, 6.3]) bx(.12, 1.1, .14, FRAMEC, s * 1.45, 1.03, z, cab); }
  bx(2.9, .5, .12, WALLC, 0, -.74, 6.6, cab); bx(2.9, .1, .4, FRAMEC, 0, .58, 6.5, cab); bx(2.9, .16, .16, FRAMEC, 0, 1.62, 6.62, cab); bx(.12, 1.05, .12, FRAMEC, 0, 1.1, 6.64, cab);
  for (const s of [-1, 1]) bx(.14, 1.05, .14, FRAMEC, s * 1.4, 1.1, 6.62, cab);
  { const gl = new THREE.Mesh(GEO.wsg ??= new THREE.PlaneGeometry(2.8, 1.0), GLASS_M); gl.position.set(0, 1.1, 6.66); cab.add(gl); }
  bx(2.8, 1.0, .2, 0x24282a, 0, .05, 6.38, cab);
  const panel = new THREE.Mesh(new THREE.PlaneGeometry(2.7, .9), lateE("epanel", .75)); panel.position.set(0, .05, 6.275); panel.rotation.y = Math.PI; cab.add(panel);
  for (const s of [-1, 1]) { rb(.8, .26, .75, .08, 0x5a3a26, s * .55, -.62, 4.3, cab); rb(.8, .95, .16, .08, 0x5a3a26, s * .55, -.06, 3.88, cab); }
  const yoke = grp(cab, .55, 0, 5.6); bx(.1, 1.05, .1, 0x1a1c1e, 0, -.35, 0, yoke); { const w = new THREE.Mesh(new THREE.TorusGeometry(.22, .035, 6, 18, Math.PI * 1.3), pm(0x1a1c1e)); w.position.set(0, .26, -.05); w.rotation.z = -.82; yoke.add(w); }
  for (const s of [-1, 1]) { bx(1.0, 2.7, .1, WALLC, s * .95, .35, 2.3, cab); }
  bx(1.0, .55, .1, WALLC, 0, 1.45, 2.3, cab);
  bx(2.9, .1, 6.2, 0x34383a, 0, -.98, -.85, cab); bx(3.0, .1, 6.2, WALLC, 0, 1.72, -.85, cab); for (const s of [-1, 1]) bx(.1, 2.7, 6.2, WALLC, s * 1.45, .35, -.85, cab);
  bx(2.9, 2.7, .1, WALLC, 0, .35, -3.9, cab);
  for (const z of [1.3, -.1, -1.5]) for (const s of [-1, 1]) cyl(.55, .55, 1.6, pm(0x9aa2aa, { roughness: .35, metalness: .3 }), s * .82, -.15, z, 16, cab);
  bx(.9, .08, .6, 0x8a6a48, 0, .15, -2.35, cab); bx(.6, .5, .6, 0x5a3a26, 0, -.75, -3.1, cab);
  const glowP = rb(.34, .08, .34, .04, 0, 0, 1.63, 4.0, cab, false); glowP.material = em(0xffd8a0, 0);    // a dome lamp in the cockpit roof, lit at night
  cab.visible = false;
  g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; });
  g.visible = false;
  return { g, body, skin, cab, props, gear, nav, panel, yoke };
}
const EL = makeElectra();
const ON_GROUND = { y: 2.92, pitch: .167 };
const gyE = (p) => 3.37 * Math.cos(p) - 2.4 * Math.sin(p);          // the Electra's height with both main wheels down, at pitch p
function poseE(P, x, y, z, ry, o = {}) {        // o: pitch, roll, gear, spin (props on), lights, inside (the camera is in the cockpit)
  P.g.visible = true; P.g.position.set(x, y, z); P.g.rotation.set(0, ry, 0);
  P.body.rotation.set(-(o.pitch ?? 0), 0, o.roll ?? 0, "YXZ");
  P.gear.visible = o.gear ?? false; P.skin.visible = !o.inside; P.cab.visible = !!o.inside;
  const sp = o.spin ?? 1;
  P.props.forEach((q, i) => { q.bl.rotation.z = -NOW * (sp > .5 ? 26 : sp * 4) - i; q.disc.visible = sp > .5; q.bl.children.forEach((b) => (b.rotation.x = o.bent ? (.5 + i * .3) * (b.rotation.z ? -1 : 1) : 0)); });
  const bl = o.lights ?? 0; P.nav.forEach((m, i) => (m.material.emissiveIntensity = bl * (i === 2 ? (Math.sin(NOW * 5) > .3 ? 3 : .4) : 3)));
  { const gp = P.cab.children.at(-1); gp.material.emissiveIntensity = o.glow ?? 0; gp.visible = (o.glow ?? 0) > 0; }
  P.g.updateMatrixWorld(true);
}
const EW = (P, x, y, z) => P.body.localToWorld(PV.set(x, y, z)).toArray();           // a point on the plane (with its pitch and roll), in the world
const EG = (P, x, y, z) => P.g.localToWorld(PV.set(x, y, z)).toArray();              // a point in the plane's level frame
function aCam(P, A, B, u, d, t, sh = 0, e = sm, lv = true) {                         // a camera move given in a plane's own frame
  P.g.updateMatrixWorld(true); const f = lv ? EG : EW, k = e(clamp(u / d));
  setCam(f(P, ...mix3(A[0], B[0], k)), f(P, ...mix3(A[1], B[1], k)), lerp(A[2], B[2] ?? A[2], k), t, sh);
}
function seatIn(F, P, x, z, t, o = {}) {        // a figure sitting in the Electra (in the plane's frame)
  P.body.add(F.base); showB(F, true); sitB(F, x, z, o.ry ?? 0, -.5, o); F.body.position.y = Math.sin(t * 2 + F.seed) * .006;
}

// ---------------------------------------------------------------- the red Lockheed Vega of 1932 (nose +z)
function makeVega() {
  const g = grp(WORLD), body = grp(g), RED = 0xb8262a, GOLD = 0xd8a840;
  const prof = [[0, -5.9], [.26, -5.6], [.52, -4], [.86, -1], [1.0, 2], [1.0, 3.6], [.95, 4.6], [.7, 5.2], [0, 5.4]];
  const lg = new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), 24); lg.rotateX(Math.PI / 2); lg.scale(.88, 1.1, 1); tone3(lg, [.3, .08], [RED, GOLD, RED]); tmesh(lg, body, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .35, side: DS }));
  const cw = cyl(1.04, 1.0, 1.0, pm(0x2a2224, { roughness: .4 }), 0, 0, 5.15, 20, body); cw.rotation.x = Math.PI / 2;
  const p = grp(body, 0, 0, 5.75); const bl = grp(p); for (let i = 0; i < 2; i++) { const b = grp(bl); b.rotation.z = i * Math.PI; rb(.26, 1.7, .06, .04, 0xb8bcc2, 0, .9, 0, b).rotation.y = .3; }
  const disc = new THREE.Mesh(new THREE.CircleGeometry(1.8, 28), PROPDISC_M); p.add(disc);
  slab([[-8.3, 3.0], [0, 3.4], [8.3, 3.0], [8.3, 1.5], [0, .8], [-8.3, 1.5]], .34, body, [Math.PI / 2, 0, 0], pm(RED, { roughness: .35 })).position.y = 1.05;
  slab([[-2.6, -4.6], [2.6, -4.6], [2.4, -5.6], [-2.4, -5.6]], .12, body, [Math.PI / 2, 0, 0], pm(RED, { roughness: .35 })).position.y = .25;
  slab([[-4.4, .4], [-5.1, 2.0], [-5.9, 2.1], [-6.1, .3]], .14, body, [0, -Math.PI / 2, 0], pm(RED, { roughness: .35 }));
  for (const s of [-1, 1]) { const w = rb(.06, .42, .9, .03, 0, s * .82, .45, 3.3, body, false); w.material = GLASSD_M; }
  const gear = grp(body);
  for (const s of [-1, 1]) { rod([s * .5, -.7, 3.0], [s * 1.35, -1.6, 2.8], .06, 0x3a3a3e, gear); rb(.42, .7, 1.1, .2, RED, s * 1.35, -1.75, 2.8, gear); cyl(.36, .36, .2, 0x16161a, s * 1.35, -1.95, 2.8, 14, gear).rotation.z = Math.PI / 2; }
  bx(.1, .4, .1, 0x3a3a3e, 0, -.75, -5.3, gear);
  g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); g.visible = false;
  return { g, body, bl, disc };
}
const VEGA = makeVega();
const V_GROUND = { y: 1.82, pitch: .166 };
function poseV(x, y, z, ry, o = {}) {
  VEGA.g.visible = true; VEGA.g.position.set(x, y, z); VEGA.g.rotation.set(0, ry, 0); VEGA.body.rotation.set(-(o.pitch ?? 0), 0, o.roll ?? 0, "YXZ");
  const sp = o.spin ?? 1; VEGA.bl.rotation.z = -NOW * (sp > .5 ? 24 : sp * 3); VEGA.disc.visible = sp > .5; VEGA.g.updateMatrixWorld(true);
}

// ---------------------------------------------------------------- Navy biplanes (search planes, the carrier's planes): silver with chrome-yellow wings
function makeBiplane(tail = 0xc83a2a, o = {}) {
  const g = grp(WORLD), body = grp(g), Y = 0xe8c030;
  rb(1.0, 1.05, 5.4, .36, 0xb8bcc4, 0, 0, 0, body); const cw = cyl(.62, .6, .7, 0x2a2c30, 0, 0, 2.9, 14, body); cw.rotation.x = Math.PI / 2;
  bx(8.8, .14, 1.4, Y, 0, 1.05, .9, body); bx(8.0, .14, 1.3, Y, 0, -.45, .8, body);
  for (const s of [-1, 1]) for (const z of [.4, 1.3]) bx(.06, 1.5, .06, 0x3a3c40, s * 3.1, .3, z, body, false);
  bx(3.2, .1, 1.0, Y, 0, .2, -2.5, body); rb(.1, 1.25, 1.1, .05, tail, 0, .75, -2.6, body);
  const p = grp(body, 0, 0, 3.3); const bl = grp(p); rb(.18, 2.4, .05, .03, 0x2a2c30, 0, 0, 0, bl);
  const disc = new THREE.Mesh(GEO.bdisc ??= new THREE.CircleGeometry(1.3, 24), PROPDISC_M); p.add(disc);
  rb(.6, .5, .5, .2, 0x2a2c30, 0, .6, -.4, body);
  if (o.float) { rb(.8, .6, 5.2, .28, 0xb8bcc4, 0, -1.8, .6, body); for (const z of [-.5, 1.6]) bx(.06, 1.2, .06, 0x3a3c40, 0, -1.05, z, body, false); }
  else for (const s of [-1, 1]) { rod([s * .3, -.4, 1.4], [s * 1.0, -1.2, 1.5], .04, 0x3a3c40, body); cyl(.32, .32, .16, 0x16161a, s * 1.0, -1.3, 1.5, 12, body).rotation.z = Math.PI / 2; }
  g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); g.visible = false;
  return { g, body, bl, disc };
}
const BIPL = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => makeBiplane([0xc83a2a, 0x2a4a9a, 0xe8e8e8, 0x2a6a3a][i % 4], { float: i < 2 }));
function poseBi(B, x, y, z, ry, o = {}) { B.g.visible = true; B.g.position.set(x, y, z); B.g.rotation.set(0, ry, 0); B.body.rotation.set(-(o.pitch ?? 0), 0, o.roll ?? 0, "YXZ"); const sp = o.spin ?? 1; B.bl.rotation.z = -NOW * (sp > .5 ? 30 : 0) - x; B.disc.visible = sp > .5; B.g.scale.setScalar(o.s ?? 1); }

// ---------------------------------------------------------------- ships: the cutter Itasca, the carrier Lexington, the battleship Colorado
const BUFF = 0xc8a060, WHITE_S = 0xf2f0ea;
function hullG(shp, depth, top, cut, cols) {
  const hg = new THREE.ExtrudeGeometry(new THREE.Shape(shp.map(([a, b]) => new THREE.Vector2(a, b))), { depth, bevelEnabled: true, bevelThickness: .3, bevelSize: .3, bevelSegments: 2 });
  hg.rotateX(Math.PI / 2); hg.translate(0, top, 0); return tone3(hg, cut, cols);
}
function deckG(shp, k, y, c, parent) { const ig = new THREE.ShapeGeometry(new THREE.Shape(shp.map(([a, b]) => new THREE.Vector2(a * k, b * k)))); ig.rotateX(Math.PI / 2); const d = new THREE.Mesh(ig, pm(c, { side: DS, roughness: .8 })); d.position.y = y; d.receiveShadow = true; parent.add(d); return d; }
function makeItasca() {
  const g = grp(WORLD), body = grp(g);
  const shp = [[-3.3, -28], [3.3, -28], [3.7, -12], [3.6, 8], [3.0, 17], [1.8, 23.5], [0, 28.5], [-1.8, 23.5], [-3.0, 17], [-3.6, 8], [-3.7, -12]];
  tmesh(hullG(shp, 5.2, 3.2, [.3], [WHITE_S, 0x7a3428]), body, HULL_M); deckG(shp, .95, 3.52, 0x8a8a84, body);
  rb(5.4, 2.6, 12, .25, WHITE_S, 0, 4.8, 4, body); rb(6.2, 2.0, 4.4, .2, WHITE_S, 0, 7.1, 8.5, body); bx(6.3, .5, 4.5, 0x1a2228, 0, 7.4, 8.5, body); bx(7.2, .2, 5.2, WHITE_S, 0, 8.2, 8.5, body);
  bx(9.6, .16, 1.4, WHITE_S, 0, 6.2, 10.2, body);
  cyl(1.2, 1.35, 6.5, pm(BUFF, { roughness: .6 }), 0, 8.0, -1.5, 16, body); cyl(1.23, 1.23, .8, pm(0x1a1a1a), 0, 11.0, -1.5, 16, body);
  rb(4.8, 2.2, 10, .25, WHITE_S, 0, 4.6, -11, body);
  bx(.32, 15, .32, BUFF, 0, 10.5, 12.5, body); bx(4.2, .2, .2, BUFF, 0, 15, 12.5, body); bx(.28, 12, .28, BUFF, 0, 9, -17, body);
  rod([0, 17.9, 12.5], [0, 14.9, -17], .03, 0x2a2a2a, body); for (const s of [-1, 1]) rod([s * 2, 15, 12.5], [s * 1.2, 14.3, -17], .025, 0x2a2a2a, body);
  rod([0, 16.5, 4], [0, 6.2, 2], .025, 0x2a2a2a, body);
  for (const s of [-1, 1]) { rb(1.6, .9, 5, .4, WHITE_S, s * 3.4, 5.4, -5, body); bx(.12, 1.6, .12, 0x6a6a6a, s * 3.4, 5.5, -7, body); bx(.12, 1.6, .12, 0x6a6a6a, s * 3.4, 5.5, -3, body); }
  const gun = grp(body, 0, 3.6, 19); cyl(.8, .9, .6, 0x8a8a84, 0, .3, 0, 12, gun); rb(.8, .7, 1.2, .2, 0x8a8a84, 0, .9, 0, gun); cyl(.1, .1, 2.2, 0x3a3a3a, 0, 1.0, 1.4, 6, gun).rotation.x = Math.PI / 2;
  const posts = new THREE.InstancedMesh(new THREE.BoxGeometry(.07, .8, .07), pm(0x9a9a94), 64);
  for (let i = 0; i < 64; i++) { const s = i % 2 ? 1 : -1, z = -26 + Math.floor(i / 2) * 1.6, w = z > 17 ? 3.0 - (z - 17) / 11.5 * 3.0 : 3.55; M4.compose(PP.set(s * w, 3.95, z), Q.identity(), SC.set(1, 1, 1)); posts.setMatrixAt(i, M4); }
  posts.frustumCulled = false; body.add(posts);
  bx(.1, 3, .1, 0x6a6a6a, 0, 5, -27.6, body); const fl = plane(1.8, 1.1, lateM("usflag", { side: DS }), .95, 5.9, -27.6, 0, Math.PI / 2, body); fl.castShadow = false;
  const radio = []; for (let i = 0; i < 8; i++) { const w = bx(.55, .4, .1, 0, -2.2 + (i % 4) * 1.45, 4.9, 10.05 - 5.9 * (i >> 2), body, false); w.material = em(0xffe2b0, 0); radio.push(w); }
  g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); g.visible = false;
  return { g, body, flag: fl, stack: [0, 11.6, -1.5] };
}
const ITASCA = makeItasca();
function makeCarrier() {
  const g = grp(WORLD), body = grp(g), GR = 0x7a8088;
  const shp = [[-7, -55], [7, -55], [7.5, -20], [7.4, 30], [5.5, 46], [2.5, 53], [0, 56], [-2.5, 53], [-5.5, 46], [-7.4, 30], [-7.5, -20]];
  tmesh(hullG(shp, 9, 7, [.3], [GR, 0x4a2a24]), body, HULL_M);
  bx(15.5, .5, 116, 0x5a5650, 0, 7.6, -1, body); bx(.3, .02, 110, 0xe8e4d8, 0, 7.86, 0, body, false);
  rb(3, 5, 10, .2, GR, -8.3, 10.6, 8, body); bx(3.05, .6, 6, 0x1a2228, -8.3, 12.4, 9, body); bx(.3, 9, .3, 0x5a5e62, -8.3, 16, 9, body); bx(3.6, .2, .2, 0x5a5e62, -8.3, 18.5, 9, body);
  rb(3.6, 9, 24, .4, GR, -8.5, 12.5, -10, body); bx(3.4, .4, 23, 0x2a2a2a, -8.5, 17.1, -10, body);
  for (const z of [24, 17, -28, -35]) { const tu = grp(body, -8.3, 7.9, z); rb(2.8, 1.5, 3.2, .3, GR, 0, .75, 0, tu); for (const s of [-.45, .45]) cyl(.14, .14, 3.4, 0x4a4e52, s, .9, z > 0 ? 2.6 : -2.6, 6, tu).rotation.x = Math.PI / 2; }
  g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); g.visible = false;
  return { g, body };
}
const LEX = makeCarrier();
function makeBattleship() {
  const g = grp(WORLD), body = grp(g), GR = 0x80868c;
  const shp = [[-5, -40], [5, -40], [5.6, -15], [5.5, 20], [3.6, 32], [0, 40], [-3.6, 32], [-5.5, 20], [-5.6, -15]];
  tmesh(hullG(shp, 6.4, 4.2, [.3], [GR, 0x4a2a24]), body, HULL_M); deckG(shp, .95, 4.52, 0x8a8478, body);
  for (const [z, y] of [[25, 4.6], [17, 6.0], [-20, 6.0], [-28, 4.6]]) { const tu = grp(body, 0, y, z); rb(4, 1.7, 4.4, .4, GR, 0, .85, 0, tu); for (const s of [-.7, .7]) cyl(.18, .18, 6, 0x4a4e52, s, .9, z > 0 ? 4.4 : -4.4, 6, tu).rotation.x = Math.PI / 2; if (y > 5) bx(3, 1.4, 3, GR, 0, -.6, 0, tu); }
  rb(6, 4, 14, .3, GR, 0, 6.5, 3, body); rb(4, 2.5, 5, .2, GR, 0, 9.6, 8, body); cyl(1.6, 1.8, 6, pm(GR), 0, 10, -2, 14, body);
  for (const [z, h] of [[8, 22], [-9, 18]]) { for (const s of [-1, 0, 1]) rod([s * 1.6, 7, z + (s === 0 ? -1.6 : 0)], [0, h, z], .14, 0x6a6e72, body, true); rb(2.6, 1.6, 2.6, .2, GR, 0, h, z, body); }
  g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); g.visible = false;
  return { g, body };
}
const COLO = makeBattleship();
const ALLSHIPS = [ITASCA, LEX, COLO];
function poseShip(S, x, z, ry, t, o = {}) {
  const r = o.rock ?? 1; S.g.visible = true; S.g.position.set(x, (o.y ?? -.3) + Math.sin(t * .9 + x) * .12 * r, z); S.g.rotation.set(0, ry, 0);
  S.body.rotation.set(Math.sin(t * .7 + z) * .012 * r, 0, Math.sin(t * .55 + x) * .02 * r, "YXZ");
  if (S.flag) S.flag.rotation.y = Math.PI / 2 + Math.sin(t * 3 + x) * .18; S.g.updateMatrixWorld(true);
}
const SW = (S, x, y, z) => S.body.localToWorld(PV.set(x, y, z)).toArray();
function onDeck(F, S, lx, ly, lz, lry, t, o = {}) {      // a figure standing on a ship's deck (in the ship's frame)
  const p = SW(S, lx, ly, lz); standB(F, p[0], p[2], S.g.rotation.y + lry, t, { abs: true, y: p[1], ...o }); F.tilt.rotation.set(S.body.rotation.x, 0, S.body.rotation.z);
}
// boiler smoke: dark puffs that rise and drift from a stack
const SMK = []; { for (let i = 0; i < 34; i++) { const m = new THREE.MeshStandardMaterial({ color: 0x5c5f64, transparent: true, opacity: .8, roughness: 1, depthWrite: false }); const s = new THREE.Mesh(GEO.ico2 ??= new THREE.IcosahedronGeometry(1, 2), m); s.visible = false; s.renderOrder = 2; WORLD.add(s); SMK.push(s); } }
function smoke(S, t, k = 1, wind = [-1, 0, .35]) {
  const p = SW(S, ...S.stack);
  SMK.forEach((s, i) => { const ph = (t * .09 + i / SMK.length) % 1; s.visible = k > .02; s.position.set(p[0] + wind[0] * ph * 70 + (hash(i * 3) - .5) * 3, p[1] + ph * 26 + Math.sin(i) * 1.2, p[2] + wind[2] * ph * 70 + (hash(i * 5) - .5) * 3); s.scale.setScalar((1.0 + ph * 5.5) * Math.min(1.1, .55 + k * .5) * (.8 + hash(i) * .4)); s.material.opacity = .85 * Math.min(1, ph * 8) * Math.min(1, (1 - ph) * 3.5); });
}

// ---------------------------------------------------------------- the people
const AMELIA = makeBlock({ top: 0x7a5232, sleeve: 0x7a5232, shirt: 0xf2efe6, pants: 0xb8a88a, skin: 0xf2cfaa, hair: "short", hairC: 0xa8743c, shoe: 0x3a2a1e, seed: 37 });
const NOONAN = makeBlock({ top: 0xeeeae0, shirt: 0xeeeae0, tie: 0x2a2a3a, pants: 0x5a5448, skin: 0xe8b890, hair: "short", hairC: 0x2a1e16, shoe: 0x2a1e16, seed: 41 });
const RADM = [0, 1].map((i) => makeBlock({ top: [0x9ab0c8, 0xeeeee8][i], pants: 0x2a3448, skin: [0xe8b890, 0xd09a70][i], hair: "short", hairC: [0x3a2a1a, 0x1a1410][i], seed: 52 + i }));
const OFFICER = makeBlock({ top: 0xf2f0ea, pants: 0xf2f0ea, shirt: 0xf8f6f0, skin: 0xe8b890, hair: "short", hairC: 0x6a6a6a, pcap: 0xf4f4f0, badge: 0xd8b04a, shoe: 0x1a1a1a, seed: 61 });
const FARMER = makeBlock({ top: 0x5a5040, pants: 0x4a4234, skin: 0xf0c8a4, hair: "short", hairC: 0x8a8a8a, shoe: 0x2a2018, seed: 63 });
const GALL = makeBlock({ top: 0xf2f0ea, pants: 0xf2f0ea, skin: 0xf0c8a0, hair: "short", hairC: 0x8a5a2a, shoe: 0x6a4a2a, seed: 66 });
const WORK = [0, 1].map((i) => makeBlock({ top: [0xe8e0d0, 0x6a8a9a][i], pants: [0x4a5a6a, 0xd8d0c0][i], skin: [0x9a6a44, 0xa8724c][i], hair: "short", hairC: 0x141010, shoe: 0x3a2a1e, seed: 70 + i }));
const MECH = [0, 1, 2].map((i) => makeBlock({ top: [0x8a7a5a, 0x5a6a7a, 0x8a7a5a][i], pants: [0x8a7a5a, 0x5a6a7a, 0x6a5a48][i], skin: [0xe8b890, 0xf0c8a4, 0xa8724c][i], hair: "short", hairC: [0x3a2a1a, 0x8a5a2a, 0x141010][i], seed: 80 + i }));
const DECKC = [0, 1].map((i) => makeBlock({ top: 0x3a5a8a, pants: 0x2e4a72, skin: [0xf0c8a4, 0xd8a47c][i], hair: "short", hairC: 0x2a1a10, seed: 90 + i }));
const hp = (F, w, h, d, r, c, x, y, z) => { const o = rb(w, h, d, r, c, x, y, z, F.head); o.frustumCulled = false; return o; };
function dixie(F) { hp(F, .5, .14, .46, .06, 0xf4f2ec, 0, HH + .07, 0); hp(F, .62, .06, .58, .03, 0xf4f2ec, 0, HH + .02, 0); }
[...RADM, ...DECKC].forEach(dixie);
function headset(F) {                 // a band over the head, a cup over each ear (the face stays clear)
  const g = grp(F.head); const P = (w, h, d, r, c, x, y, z) => { const o = rb(w, h, d, r, c, x, y, z, g); o.frustumCulled = false; };
  P(HW + .16, .07, .1, .03, 0x2a2a2e, 0, HH + .1, -.02); for (const s of [-1, 1]) { P(.07, .26, .08, .03, 0x2a2a2e, s * (HW / 2 + .07), HH * .82, -.02); P(.12, .26, .26, .06, 0x1e1e22, s * (HW / 2 + .07), HH * .42, -.02); }
  return g;
}
const HS_A = headset(AMELIA), HS_R = RADM.map(headset);
{ const s = rb(.64, .12, .5, .05, 0xe8d4b0, 0, TOR + .02, 0, AMELIA.torso); s.frustumCulled = false; }
for (const F of [FARMER, ...MECH.slice(0, 2)]) { hp(F, HW + .1, .12, HD + .12, .05, F === FARMER ? 0x5a5448 : 0x3a3a3a, 0, HH + .06, .01); hp(F, HW, .04, .22, .02, F === FARMER ? 0x5a5448 : 0x3a3a3a, 0, HH + .02, HD / 2 + .1); }
{ const dome = new THREE.Mesh(new THREE.SphereGeometry(.45, 16, 8, 0, 6.29, 0, Math.PI / 2), pm(0xe8dcc0, { roughness: .8 })); dome.scale.set(1, .75, 1.05); dome.position.y = HH - .02; GALL.head.add(dome);
  const brim = cyl(.62, .62, .04, 0xe8dcc0, 0, HH - .02, 0, 20, GALL.head); brim.scale.z = 1.1; brim.frustumCulled = false; }
const MIC = rb(.09, .09, .15, .03, 0x2a2a30, .02, -.76, .1, AMELIA.arm[0]); MIC.visible = false;
const CHART = plane(.9, .65, lateM("chart", { side: DS }), 0, -.75, .35, -1.0, 0, NOONAN.arm[1]); CHART.visible = false;
const SEXT = grp(NOONAN.arm[0], 0, -.72, .2); rb(.3, .3, .06, .03, 0x8a7a4a, 0, 0, 0, SEXT); rb(.08, .08, .32, .03, 0x2a2a2a, 0, .1, .05, SEXT); SEXT.visible = false;
const BINO = grp(OFFICER.arm[1], 0, -.66, .25); rb(.3, .16, .3, .05, 0x16161a, -.18, 0, 0, BINO); rb(.3, .16, .3, .05, 0x16161a, .18, 0, 0, BINO); BINO.visible = false;
const PENC = rb(.04, .04, .3, .015, 0xd8b040, 0, -.72, .12, RADM[0].arm[0]); PENC.visible = false;

// ---------------------------------------------------------------- Howland Island (the origin): flat sand, low scrub, three graded strips, a few huts, birds
const HOW = grp(WORLD), HG = 1.2;
{ const sg = new THREE.CylinderGeometry(1, 1.14, 1.6, 70); sg.scale(15, 1, 40); const s = new THREE.Mesh(sg, pm(0xe2d2a6, { roughness: .95 })); s.position.y = HG - .8; s.receiveShadow = true; HOW.add(s);
  const sh = new THREE.Mesh(new THREE.CircleGeometry(1, 50), shallowM); sh.rotation.x = -Math.PI / 2; sh.scale.set(26, 54, 1); sh.position.y = .32; HOW.add(sh);
  const sf = new THREE.Mesh(new THREE.RingGeometry(.96, 1, 60), surfM); sf.rotation.x = -Math.PI / 2; sf.scale.set(26, 54, 1); sf.position.y = .36; HOW.add(sf);
  for (const [w, d, x, z, r] of [[3, 62, -2, 0, 0], [24, 3, 0, -14, 0], [3, 46, 2, 8, .55]]) { const p = plane(w, d, pm(0xeee2c4, { roughness: 1 }), x, HG + .01, z, -Math.PI / 2, 0, HOW); p.rotation.z = r; }
  const sp = []; for (let i = 0; i < 900 && sp.length < 260; i++) { const x = (hash(i * 1.3) - .5) * 28, z = (hash(i * 2.9) - .5) * 76, q = Math.hypot(x / 14, z / 38); if (q > .9 || Math.abs(x + 2) < 2.6 || Math.abs(z + 14) < 2.6) continue; sp.push([x, HG + .1, z, .7 + hash(i * 5) * 1.0]); }
  scrub(HOW, sp, 0x7a9a50);
  for (let i = 0; i < 5; i++) { const h = grp(HOW, -10.5 + (i % 2) * 1.4, HG, 4 + i * 3.4); rb(2.6, 1.8, 2.2, .1, 0xd8c8a8, 0, .9, 0, h); const r = new THREE.Mesh(GEO.hroof ??= prismG(3.0, 1.0, 2.8), pm(0x8a6a4a)); r.position.y = 1.8; r.castShadow = true; h.add(r); }
  bx(.14, 7, .14, 0xe8e8e8, -9, HG + 3.5, -2, HOW); plane(1.6, 1, lateM("usflag", { side: DS }), -8.2, HG + 6.4, -2, 0, 0, HOW).castShadow = false; }
const BIRDS = new THREE.InstancedMesh(new THREE.BoxGeometry(.9, .06, .34), pm(0x2a2a2e), 70); BIRDS.frustumCulled = false; HOW.add(BIRDS);
function birds(t, cx = 0, cz = 0, y0 = 4) { for (let i = 0; i < 70; i++) { const r = 8 + hash(i * 3) * 30, a = t * (.18 + hash(i * 5) * .2) * (i % 2 ? 1 : -1) + hash(i) * 6.3; M4.compose(PP.set(cx + Math.cos(a) * r * .5, y0 + hash(i * 7) * 14 + Math.sin(t * 2 + i) * .4, cz + Math.sin(a) * r), Q.setFromAxisAngle(UPV, -a), SC.set(1, 1, 1)); BIRDS.setMatrixAt(i, M4); } BIRDS.instanceMatrix.needsUpdate = true; }

// ---------------------------------------------------------------- the airfield (x -1500): grass strip along z, a hangar, palms; Lae's mountains and its sea, by toggles
const FX = -1500, FIELD = grp(WORLD, FX, 0, 0);
{ plane(900, 900, pm(0x6a9a4a, { roughness: .95 }), 0, 0, -250, -Math.PI / 2, 0, FIELD);
  plane(26, 380, pm(0x86a85a, { roughness: .95 }), 0, .01, -20, -Math.PI / 2, 0, FIELD);
  bx(900, 3.7, 6, 0x8a7a5a, 0, -1.86, 203, FIELD); plane(900, 30, pm(0xd8c898, { roughness: .95 }), 0, -3.3, 220, -Math.PI / 2, 0, FIELD); }
const FEXT = grp(FIELD); plane(3000, 3000, pm(0x6a9a4a, { roughness: .95 }), 0, -.04, 0, -Math.PI / 2, 0, FEXT);
const PAVED = grp(FIELD); plane(18, 380, pm(0x5a5a5c, { roughness: .7 }), 0, .02, -20, -Math.PI / 2, 0, PAVED); for (let i = 0; i < 24; i++) bx(.5, .02, 5, 0xf0f0e8, 0, .03, -200 + i * 16, PAVED, false);
const HANG = grp(FIELD, -48, 0, -40, Math.PI / 2);
{ const roof = new THREE.CylinderGeometry(14, 14, 30, 24, 1, false, -Math.PI / 2, Math.PI); roof.rotateZ(Math.PI / 2); roof.rotateY(Math.PI / 2); roof.scale(1, .5, 1);
  const r = new THREE.Mesh(roof, pm(0xb8bcc0, { roughness: .5, metalness: .2 })); r.position.y = 7; r.castShadow = r.receiveShadow = true; HANG.add(r);
  bx(28, 7, 30, 0xd8d0c0, 0, 3.5, 0, HANG); bx(20, 6.4, .4, 0x2a2a2e, 0, 3.2, 15.1, HANG); for (let i = 0; i < 4; i++) bx(5, 6.2, .3, 0x9aa0a6, -12 + i * 8 + (i < 2 ? -2 : 2), 3.2, 15.3, HANG); }
const PALMS_F = grp(FIELD); { const ps = []; for (let i = 0; i < 70; i++) { const side = i % 2 ? 1 : -1; ps.push([side * (40 + hash(i * 3) * 70), -200 + hash(i * 5) * 400, 1.5 + hash(i * 7) * .6, 0]); } for (let i = 0; i < 40; i++) ps.push([-200 + i * 10 + hash(i) * 5, 196 - hash(i * 2) * 8, 1.4 + hash(i * 4) * .6, 0]); palmField(PALMS_F, ps, { seed: 4 }); }
const MOUNT = grp(FIELD); for (let i = 0; i < 16; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(110 + hash(i) * 120, 120 + hash(i * 3) * 150, 7), pm([0x3e6a48, 0x4a7450, 0x36604a][i % 3], { flatShading: true, roughness: .95 })); c.position.set(-500 + i * 80 + hash(i * 5) * 40, 40, -620 - hash(i * 7) * 220); c.rotation.y = hash(i) * 3; MOUNT.add(c); }
const DRUMS = grp(FIELD, 22, 0, -24); for (let i = 0; i < 14; i++) cyl(.55, .55, 1.6, [0x8a3a2a, 0x5a6a5a, 0x9a9a8a][i % 3], (i % 5) * 1.2, .8, Math.floor(i / 5) * 1.25, 12, DRUMS);
const DUST = []; { const m = new THREE.MeshStandardMaterial({ color: 0xd2c4a6, transparent: true, opacity: .3, roughness: 1, depthWrite: false }); for (let i = 0; i < 18; i++) { const s = new THREE.Mesh(GEO.ico2 ??= new THREE.IcosahedronGeometry(1, 2), m); s.visible = false; WORLD.add(s); DUST.push(s); } }
function dust(x, y, z, age, k = 1) { DUST.forEach((s, i) => { const a = hash(i * 3) * 6.28, r = (2 + hash(i * 5) * 6) * (.4 + age * .3); s.visible = k > .02; s.position.set(x + Math.cos(a) * r, y + .5 + hash(i * 7) * 2 + age * .4, z + Math.sin(a) * r); s.scale.setScalar((.6 + age * .3 + hash(i) * .6) * k); }); }

// ---------------------------------------------------------------- the pasture near Derry (x 1500): stone walls, a farmhouse, cows, low hills
const PX = 1500, PAST = grp(WORLD, PX, 0, 0);
{ plane(1400, 1400, pm(0x6e9a46, { roughness: .95 }), 0, 0, 0, -Math.PI / 2, 0, PAST);
  const st = new THREE.InstancedMesh(rbg(1.1, .7, .8, .2), pm(0x8a8a82, { roughness: .95, flatShading: true }), 900); let n = 0;
  const wall = (x0, z0, x1, z1) => { const L = Math.hypot(x1 - x0, z1 - z0), k = Math.floor(L / 1.05); for (let i = 0; i < k && n < 900; i++) for (let j = 0; j < 2 && n < 900; j++) { M4.compose(PP.set(lerp(x0, x1, i / k) + (hash(n) - .5) * .2, .35 + j * .62, lerp(z0, z1, i / k)), Q.setFromAxisAngle(UPV, Math.atan2(x1 - x0, z1 - z0) + Math.PI / 2 + (hash(n * 3) - .5) * .2), SC.set(1, .9 + hash(n * 5) * .2, 1)); st.setMatrixAt(n++, M4); } };
  wall(-200, -45, 200, -45); wall(-200, 60, 200, 60); wall(90, -45, 90, 60); wall(-160, -45, -160, 60); wall(90, -45, 140, -140); st.count = n; st.castShadow = st.receiveShadow = true; st.frustumCulled = false; PAST.add(st);
  const fh = grp(PAST, 60, 0, -70); rb(14, 5.5, 7, .2, 0xf0ece0, 0, 2.75, 0, fh); { const r = new THREE.Mesh(prismG(14.6, 3.2, 7.6), pm(0x3a3e44)); r.position.y = 5.5; r.castShadow = true; fh.add(r); }
  bx(1.2, 2.2, 1.2, 0xf0ece0, 5, 7.5, 0, fh); bx(1.2, 2.2, .1, 0x5a3a22, 0, 1.1, 3.52, fh); for (const x of [-4, 4]) for (const y of [1.8, 4.0]) bx(1.4, 1.1, .1, 0x2a3440, x, y, 3.52, fh);
  for (let i = 0; i < 12; i++) { const h = new THREE.Mesh(GEO.ico1, pm(0x5a8a40, { flatShading: true, roughness: .95 })); h.scale.set(140 + hash(i) * 120, 30 + hash(i * 3) * 30, 90); h.position.set(-700 + i * 130, -6, -420 - hash(i * 5) * 140); PAST.add(h); }
  const hs = []; for (let i = 0; i < 60; i++) hs.push([-200 + i * 7, 1.0, 62 + hash(i) * 2, 1.4 + hash(i * 3) * .6]); scrub(PAST, hs, 0x3e6a34); }
function makeCow(c1, c2) {
  const g = grp(PAST), head = grp(g, 0, 1.55, 1.25);
  rb(1.2, 1.0, 2.2, .25, c1, 0, 1.35, 0, g); rb(1.22, .5, .9, .2, c2, 0, 1.5, -.3, g, false); rb(.62, .6, .7, .2, c1, 0, 0, .2, head); rb(.5, .3, .26, .1, 0xe8b0a8, 0, -.15, .58, head);
  for (const s of [-1, 1]) { rb(.2, .14, .24, .05, c1, s * .38, .25, .1, head); const e = rb(.09, .09, .02, .02, 0x141418, s * .2, .12, .55, head, false); e.frustumCulled = false; }
  for (const [x, z] of [[-.4, .8], [.4, .8], [-.4, -.8], [.4, -.8]]) rb(.24, .9, .24, .06, c1, x, .45, z, g);
  g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); return { g, head };
}
const COWS = [[0x2a2a2e, 0xf2f0ea], [0x7a4a2a, 0xf2f0ea], [0xf2f0ea, 0x2a2a2e], [0x6a3a22, 0x7a4a2a]].map(([a, b]) => makeCow(a, b));
function cows(t, spots) { COWS.forEach((C, i) => { const [x, z, ry] = spots[i]; C.g.position.set(x, 0, z); C.g.rotation.y = ry; C.head.rotation.x = .25 + Math.sin(t * .8 + i) * .2; C.head.rotation.y = Math.sin(t * .5 + i * 2) * .3; }); }

// ---------------------------------------------------------------- Nikumaroro (x 3000): a ring of land around a lagoon, a reef flat, palms and scrub, the wreck of the Norwich City
const NX = 3000, NIKU = grp(WORLD, NX, 0, 0), NG = 1.0;
{ const sg = new THREE.CylinderGeometry(1, 1.08, 1.6, 80); sg.scale(70, 1, 22); const s = new THREE.Mesh(sg, pm(0xe6d8b0, { roughness: .95 })); s.position.y = NG - .8; s.receiveShadow = true; NIKU.add(s);
  const lg = new THREE.Mesh(new THREE.CircleGeometry(1, 60), pm(0x4ab8c0, { roughness: .2 })); lg.rotation.x = -Math.PI / 2; lg.scale.set(58, 14, 1); lg.position.y = NG + .02; NIKU.add(lg);
  const rf = new THREE.Mesh(new THREE.CircleGeometry(1, 60), shallowM); rf.rotation.x = -Math.PI / 2; rf.scale.set(92, 36, 1); rf.position.y = .22; NIKU.add(rf);
  const sf = new THREE.Mesh(new THREE.RingGeometry(.97, 1, 70), surfM); sf.rotation.x = -Math.PI / 2; sf.scale.set(92, 36, 1); sf.position.y = .3; NIKU.add(sf);
  const pal = [], bu = [];
  for (let i = 0; i < 2400; i++) { const a = hash(i * 1.37) * 6.283, q = .8 + hash(i * 2.11) * .17, x = Math.cos(a) * 70 * q, z = Math.sin(a) * 22 * q;
    if ((x / 58) ** 2 + (z / 14) ** 2 < 1.12) continue; if (Math.hypot(x - 55, z - 9) < 6.5) continue; if ([[37, 19.5], [41, 17], [45, 14.5], [49, 12]].some(([a, b]) => Math.hypot(x - a, z - b) < 6)) continue;
    if (i % 3 === 0 && pal.length < 230) pal.push([x, z, 1.3 + hash(i * 3) * .7, NG]); else if (bu.length < 520) bu.push([x, NG + .4, z, 1.0 + hash(i * 5) * 1.4]); }
  palmField(NIKU, pal, { seed: 7 }); scrub(NIKU, bu, 0x3e6e3a);
  const wr = grp(NIKU, -80, 0, -10, .5); wr.rotation.z = .06; const RU = 0x6a3a22;
  rb(5, 5, 32, .5, RU, 0, 1.2, 0, wr); rb(4.4, 2.6, 6, .3, 0x5a3020, 0, 4.8, -4, wr); cyl(.9, 1.0, 4, pm(0x4a2a1a), 0, 6.8, -8, 10, wr); bx(.3, 9, .3, 0x4a2a1a, 0, 7, 9, wr);
  for (let i = 0; i < 10; i++) bx(.6 + hash(i) * 1.4, .4, .8 + hash(i * 3), 0x5a3020, (hash(i * 5) - .5) * 6, .3, 18 + hash(i * 7) * 6, wr); }
const SITE = grp(NIKU, 55, NG, 9);
{ plane(10, 10, pm(0xeee2c4, { roughness: 1 }), 0, .01, 0, -Math.PI / 2, 0, SITE);
  for (let i = 0; i < 9; i++) { const a = i / 9 * 6.28; ico(.17 + hash(i) * .06, 0, 0x6a6a64, Math.cos(a) * .75, .1, Math.sin(a) * .75, SITE); }
  cyl(.55, .6, .06, 0x1e1a18, 0, .03, 0, 12, SITE); for (let i = 0; i < 4; i++) bx(.5, .1, .1, 0x2a221c, (hash(i) - .5) * .5, .1, (hash(i * 3) - .5) * .5, SITE).rotation.y = hash(i * 7) * 3;
  const bxS = grp(SITE, 1.8, 0, -.9, .4); rb(.7, .4, .5, .04, 0x8a5a32, 0, .2, 0, bxS); bx(.24, .1, .02, 0xd8b040, 0, .25, .26, bxS);
  rb(.5, .07, .2, .03, 0x3a2418, -1.6, .04, .9, SITE).rotation.y = .7;
  for (let i = 0; i < 5; i++) { const b = cyl(.065, .075, .4 + hash(i * 3) * .3, 0xfbf7ec, -.6 + hash(i * 5) * 2.4, .05, 1.6 + hash(i * 7) * 1.2, 6, SITE); b.rotation.z = Math.PI / 2; b.rotation.y = hash(i * 9) * 3; } }

// ---------------------------------------------------------------- the indoor sets: the desk, the globe, the Pacific map, the sonar screen, the radio room
const DESK = deskB(WORLD, 0, -3000, 18, 11);
const DOCS = {};
for (const [k, w, h, x, z, rz] of [["news1", 3.6, 4.6, -4.4, -.8, .06], ["news2", 3.6, 4.6, .2, -1.2, -.04], ["news3", 3.6, 4.6, 4.6, -.6, .05], ["decree", 3.0, 4.0, -.3, 2.4, -.05], ["photo", 2.8, 2.0, 4.6, 3.0, .1]]) DOCS[k] = sheet(DESK, w, h, k, x, .012 + hash(x) * .004, z, rz);
const GOGG = grp(DESK, -4.4, 0, 3.0, .5); for (const s of [-1, 1]) { const l = cyl(.32, .32, .16, pm(0x9ab8c8, { metalness: .5, roughness: .2 }), s * .38, .1, 0, 16, GOGG); l.rotation.x = Math.PI / 2; const r = new THREE.Mesh(new THREE.TorusGeometry(.33, .06, 6, 18), pm(0x3a2a1e)); r.position.set(s * .38, .1, 0); GOGG.add(r); } bx(1.9, .04, .12, 0x5a3a22, 0, .06, -.1, GOGG);
const GX = 60, GLOBE = deskB(WORLD, GX, -3000, 12, 8);
const GSTAND = grp(GLOBE, 0, 0, 0); cyl(1.2, 1.4, .3, pm(0x3a2a1e, { roughness: .4 }), 0, .15, 0, 20, GSTAND); bx(.2, 1.0, .2, 0x3a2a1e, 0, .8, 0, GSTAND);
const GTILT = grp(GSTAND, 0, 3.4, 0); GTILT.rotation.z = .41;
{ const mer = new THREE.Mesh(new THREE.TorusGeometry(2.42, .06, 6, 40, Math.PI * 1.15), pm(0xb89848, { metalness: .4, roughness: .35 })); mer.rotation.z = -Math.PI * .57; mer.rotation.y = Math.PI / 2; GTILT.add(mer); }
const GSPIN = grp(GTILT); { const s = new THREE.Mesh(new THREE.SphereGeometry(2.3, 48, 32), lateM("globe", { roughness: .45 })); s.castShadow = true; GSPIN.add(s); }
const GR_R = 2.3;
const llv = (lat, lon, r = GR_R) => { const ph = (lon + 180) / 360 * 2 * Math.PI, th = (90 - lat) / 180 * Math.PI; return new THREE.Vector3(-r * Math.cos(ph) * Math.sin(th), r * Math.cos(th), r * Math.sin(ph) * Math.sin(th)); };
const WAY = [[37.8, -122.3], [25.8, -80.2], [18.4, -66.0], [10.1, -63.1], [5.8, -55.2], [-5.8, -35.2], [14.7, -17.4], [16.3, 0], [12.1, 15.0], [15.6, 32.5], [15.6, 39.4], [24.9, 67.0], [22.6, 88.4], [16.8, 96.2], [13.8, 100.5], [1.35, 103.8], [-6.9, 107.6], [-12.5, 130.8], [-6.7, 147.0], [.8, -176.6], [21.3, -157.9], [37.8, -122.3]];
function globeRoute(c, from, to, o = {}) {        // instanced dashes along great circles between waypoints from..to
  const seg = [];
  for (let i = from; i < to; i++) { const a = llv(...WAY[i], 1).normalize(), b = llv(...WAY[i + 1], 1).normalize(), ang = a.angleTo(b), n = Math.max(2, Math.round(ang * GR_R / .09));
    for (let k = 0; k < n; k++) { const p = new THREE.Vector3().copy(a).lerp(b, (k + .25) / n).normalize().multiplyScalar(GR_R * 1.006), p2 = new THREE.Vector3().copy(a).lerp(b, (k + .75) / n).normalize().multiplyScalar(GR_R * 1.006); seg.push([p, p2, i]); } }
  const im = new THREE.InstancedMesh(new THREE.BoxGeometry(.045, .02, 1), new THREE.MeshBasicMaterial({ color: c }), seg.length), mm = new THREE.Matrix4();
  seg.forEach(([p, p2], i) => { mm.lookAt(p, p2, p.clone().normalize()); Q.setFromRotationMatrix(mm); M4.compose(PP.copy(p).add(p2).multiplyScalar(.5), Q, SC.set(1, 1, p.distanceTo(p2) * 1.0)); im.setMatrixAt(i, M4); });
  im.frustumCulled = false; GSPIN.add(im);
  return { im, seg, n: seg.length, show(k) { im.count = Math.round(seg.length * clamp(k)); }, at(k) { return seg[Math.max(0, Math.min(seg.length - 1, Math.round((seg.length - 1) * clamp(k))))][0]; } };
}
const GROUTE = globeRoute(0xe8463c, 1, 18), GREST = globeRoute(0xf4f0e0, 18, 21), GPRE = globeRoute(0xe8463c, 0, 1);
const GPINS = [1, 18, 19].map((i) => { const m = new THREE.Mesh(GEO.pin ??= new THREE.SphereGeometry(.07, 10, 8), new THREE.MeshBasicMaterial({ color: i === 19 ? 0xffd040 : 0xe8463c })); m.position.copy(llv(...WAY[i], GR_R * 1.01)); GSPIN.add(m); return m; });
function faceGlobe(lat, lon, off = 0) { const p = llv(lat, lon, 1); GSPIN.rotation.y = -Math.atan2(p.x, p.z) + off; }
const MX = 120, MAPT = deskB(WORLD, MX, -3000, 21, 13.6);
const MW = 18, MH = 10.8, mll = (lon, lat) => [-MW / 2 + (((lon + 360) % 360) - 140) / 50 * MW, -MH / 2 + (15 - lat) / 30 * MH];
const PMAP = sheet(MAPT, MW, MH, "pacmap", 0, .012, 0, 0);
const LAE = mll(147.0, -6.7), HOWL = mll(-176.6, .8), NIKUM = mll(-174.5, -4.7), JAL = mll(169.6, 5.9);
const R_HOW = routeB(MAPT, [LAE, mll(160, -3.6), HOWL], { y: .03, w: .09, dash: .2 });
const B157 = [.391, .921], L337 = [[HOWL[0] - B157[0] * 1.8, HOWL[1] - B157[1] * 1.8], [HOWL[0] + B157[0] * 1.6, HOWL[1] + B157[1] * 1.6]];
const R_LINE = routeB(MAPT, L337, { y: .032, w: .09, dash: .16, c: 0xffd040 });
const R_NIKU = routeB(MAPT, [L337[1], NIKUM], { y: .032, w: .09, dash: .16, c: 0xffd040 });
const R_JAP = routeB(MAPT, [HOWL, mll(176, 4), JAL], { y: .032, w: .09, dash: .16, c: 0xe8e4d8 });
const ringM = new THREE.MeshBasicMaterial({ color: 0xffd040, transparent: true, opacity: .9, depthWrite: false });
const mkRing = (p) => { const r = new THREE.Mesh(GEO.ring ??= new THREE.RingGeometry(.3, .38, 32), ringM.clone()); r.rotation.x = -Math.PI / 2; r.position.set(p[0], .04, p[1]); r.visible = false; MAPT.add(r); return r; };
const RING_H = mkRing(HOWL), RING_N = mkRing(NIKUM), RING_J = mkRing(JAL), RIPS = [0, 1, 2].map(() => mkRing(HOWL));
const TOYE = makeElectra(); TOYE.g.scale.setScalar(.06);
const SX = 180, SONAR = grp(WORLD, SX, 0, -3000);
{ plane(40, 30, pm(0x16181c, { roughness: .9 }), 0, 0, 0, -Math.PI / 2, 0, SONAR); rb(12, .4, 6, .1, 0x2a2c30, 0, 2.4, 0, SONAR); for (const x of [-5.6, 5.6]) bx(.3, 2.4, 5.6, 0x2a2c30, x, 1.2, 0, SONAR);
  rb(4.4, 3.6, 3.4, .35, 0xb8b0a0, 0, 4.4, -.8, SONAR); rb(2.4, .3, 2.4, .1, 0xb8b0a0, 0, 2.7, -.8, SONAR); rb(4.0, .2, 1.4, .06, 0xc8c0b0, 0, 2.7, 1.6, SONAR); }
const SCR1 = plane(3.5, 2.7, lateE("sonar1", 1.0), 0, 4.45, .93, 0, 0, SONAR), SCR2 = plane(3.5, 2.7, new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: 1, transparent: true, opacity: 0, roughness: .7 }), 0, 4.45, .94, 0, 0, SONAR);
LATE.push([SCR2.material, "sonar2", "emissiveMap"]);
const SCAN = plane(3.5, .05, new THREE.MeshBasicMaterial({ color: 0x9affd0, transparent: true, opacity: .7 }), 0, 4.45, .95, 0, 0, SONAR);
const RX = 400, RZ = -3000, RADIO = grp(WORLD, RX, 0, RZ);
roomB(RADIO, 9, 7, 3.4, { floor: pm(0x5a4a3a, { roughness: .6 }), wall: pm(0x9aa49c, { roughness: .7 }), ceil: pm(0xa8b0a8) });
{ bx(8.4, .1, 1.5, 0x6a5a48, 0, 1.0, -2.65, RADIO); bx(8.4, .9, .1, 0x5a4a3a, 0, .5, -1.95, RADIO, false);
  for (let i = 0; i < 4; i++) { rb(1.8, 1.0, .9, .05, 0x3a3e42, -3.1 + i * 2.05, 1.55, -3.0, RADIO); rb(1.8, 1.0, .9, .05, 0x34383c, -3.1 + i * 2.05, 2.6, -3.15, RADIO); }
  const rp = plane(8.0, 2.0, lateE("radiopanel", .9), 0, 2.05, -2.54, 0, 0, RADIO); rp.position.z = -2.54;
  rb(.9, .35, .7, .06, 0x2a2a2c, 1.6, 1.22, -2.4, RADIO);
  const por = new THREE.Mesh(new THREE.CircleGeometry(.42, 24), em(0xfff4dc, 2.2)); por.position.set(4.48, 2.1, .6); por.rotation.y = -Math.PI / 2; RADIO.add(por);
  const prt = new THREE.Mesh(new THREE.TorusGeometry(.45, .07, 6, 24), pm(0x8a7a4a, { metalness: .5 })); prt.position.set(4.46, 2.1, .6); prt.rotation.y = -Math.PI / 2; RADIO.add(prt);
  for (const x of [-1.6, 1.6]) { cyl(.35, .35, .1, 0x5a3a26, x, .55, -1.2, 14, RADIO); bx(.08, .55, .08, 0x3a3a3a, x, .27, -1.2, RADIO); }
  bx(1.6, 2.4, .1, 0x7a6a58, -2.5, 1.2, 3.46, RADIO); }
const CLOCK = plane(.8, .8, lateM("clock740"), 1.2, 2.5, 3.44, 0, Math.PI, RADIO), CLOCKM = CLOCK.material;
const CLOCK2 = lateM("clock843");
const LOGP = sheet(RADIO, .9, 1.2, "logpad", -1.6, 1.06, -2.35, .08);
const SETS = [HOW, SKYG, FIELD, PAST, NIKU, DESK, GLOBE, MAPT, SONAR, RADIO];
const use = (...g) => g.forEach((s) => (s.visible = true));

// ---------------------------------------------------------------- the canvas textures (made after the fonts load)
function TEXTURES(T) {
  const SERIF = (s) => `${s}px ISerif, serif`, TYPE = (s) => `700 ${s}px JBMono, monospace`;
  T.reg = txt("reg", 1024, 220, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = "#16181c"; g.font = FONT(800, 170); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("NR16020", w / 2, h / 2 + 6); });
  T.usflag = pix(256, 160, (g, w, h) => { for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? "#f4f2ec" : "#b8262a"; g.fillRect(0, i * h / 13, w, h / 13 + 1); } g.fillStyle = "#2a3a6a"; g.fillRect(0, 0, w * .42, h * 7 / 13); g.fillStyle = "#f4f2ec"; for (let i = 0; i < 30; i++) g.fillRect(8 + (i % 6) * 17, 6 + Math.floor(i / 6) * 16, 4, 4); });
  const gauge = (g, x, y, r, a, lab, red) => { g.fillStyle = "#0e1012"; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.strokeStyle = "#c8c2b0"; g.lineWidth = 4; g.stroke();
    g.strokeStyle = "#e8e2d0"; g.lineWidth = 3; for (let i = 0; i <= 8; i++) { const q = -2.4 + i * .6; g.beginPath(); g.moveTo(x + Math.cos(q) * r * .78, y + Math.sin(q) * r * .78); g.lineTo(x + Math.cos(q) * r * .92, y + Math.sin(q) * r * .92); g.stroke(); }
    if (red) { g.strokeStyle = "#d8402a"; g.lineWidth = 8; g.beginPath(); g.arc(x, y, r * .85, -2.5, -1.9); g.stroke(); }
    g.strokeStyle = red ? "#ff6040" : "#f4e8c0"; g.lineWidth = 5; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * r * .75, y + Math.sin(a) * r * .75); g.stroke();
    g.fillStyle = "#c8c2b0"; g.font = FONT(800, r * .3); g.textAlign = "center"; g.fillText(lab, x, y + r * .55); };
  T.epanel = pix(1200, 400, (g, w, h) => { g.fillStyle = "#1e2224"; g.fillRect(0, 0, w, h); const L = [["FUEL", -2.25, 1], ["ALT", .6], ["SPEED", -.4], ["CLIMB", -1.57], ["RPM", .2], ["RPM", .25], ["OIL", -.9], ["FUEL", -2.3, 1]];
    L.forEach(([lab, a, red], i) => gauge(g, 90 + i * 146, i % 2 ? 150 : 250, 62, a, lab, red));
    g.fillStyle = "#0e1012"; g.beginPath(); g.arc(1110, 200, 70, 0, 7); g.fill(); g.strokeStyle = "#c8c2b0"; g.lineWidth = 4; g.stroke(); g.strokeStyle = "#f4e8c0"; g.lineWidth = 6; g.beginPath(); g.moveTo(1110, 200); g.lineTo(1110 + Math.cos(-.52) * 40, 200 + Math.sin(-.52) * 40); g.stroke(); g.beginPath(); g.moveTo(1110, 200); g.lineTo(1110 + Math.cos(2.62) * 56, 200 + Math.sin(2.62) * 56); g.stroke(); });
  const clock = (hh, mm) => pix(256, 256, (g, w, h) => { g.fillStyle = "#f4f0e4"; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill(); g.strokeStyle = "#2a2a2a"; g.lineWidth = 12; g.stroke();
    g.fillStyle = "#1a1a1a"; g.font = FONT(800, 30); g.textAlign = "center"; g.textBaseline = "middle"; for (let i = 1; i <= 12; i++) { const a = i / 12 * 6.283 - Math.PI / 2; g.fillText(String(i), 128 + Math.cos(a) * 92, 128 + Math.sin(a) * 92); }
    const ha = ((hh % 12) + mm / 60) / 12 * 6.283 - Math.PI / 2, ma = mm / 60 * 6.283 - Math.PI / 2; g.lineCap = "round"; g.lineWidth = 10; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 + Math.cos(ha) * 55, 128 + Math.sin(ha) * 55); g.stroke();
    g.lineWidth = 6; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 + Math.cos(ma) * 82, 128 + Math.sin(ma) * 82); g.stroke(); g.fillStyle = "#b8262a"; g.beginPath(); g.arc(128, 128, 8, 0, 7); g.fill(); });
  T.clock740 = clock(7, 40); T.clock843 = clock(8, 43);
  T.logpad = paperTex("logpad", 600, 800, (g, w, h) => { g.strokeStyle = "rgba(60,90,140,.35)"; g.lineWidth = 2; for (let y = 120; y < h; y += 46) { g.beginPath(); g.moveTo(20, y); g.lineTo(w - 20, y); g.stroke(); }
    g.fillStyle = "#1c1a24"; g.font = TYPE(28); g.fillText("RADIO LOG   USCG ITASCA", 30, 70); g.font = TYPE(22);
    const L = ["0742  KHAQQ  WE MUST BE ON YOU", "      BUT CANNOT SEE YOU", "      BUT GAS IS RUNNING LOW", "      FLYING AT 1000 FEET", "", "0843  KHAQQ  WE ARE ON THE", "      LINE 157 337", "      RUNNING ON LINE", "      NORTH AND SOUTH"]; L.forEach((s, i) => g.fillText(s, 26, 156 + i * 46));
    g.strokeStyle = "#b8262a"; g.lineWidth = 4; g.strokeRect(14, 156 + 5 * 46 - 34, w - 28, 4 * 46); }, { bg: "#f2ecdc" });
  T.radiopanel = pix(1600, 400, (g, w, h) => { g.fillStyle = "#26292c"; g.fillRect(0, 0, w, h); for (let i = 0; i < 8; i++) { const x = 40 + i * 195; g.fillStyle = "#1a1c1e"; g.fillRect(x, 30, 170, 150); g.fillStyle = "#e8c888"; g.fillRect(x + 20, 50, 130, 60);
    g.fillStyle = "#3a2a14"; for (let k = 0; k < 9; k++) g.fillRect(x + 26 + k * 14, 56, 2, 14 + (k % 2) * 10); g.fillStyle = "#c82a20"; g.fillRect(x + 40 + hash(i) * 90, 52, 3, 56);
    for (let k = 0; k < 3; k++) { g.fillStyle = "#4a4a4c"; g.beginPath(); g.arc(x + 35 + k * 50, 150, 16, 0, 7); g.fill(); g.fillStyle = "#c8c2b0"; g.fillRect(x + 34 + k * 50, 136, 3, 12); }
    g.fillStyle = "#1a1c1e"; g.fillRect(x, 220, 170, 150); g.fillStyle = hash(i * 3) > .5 ? "#ffb040" : "#3a3a3a"; g.beginPath(); g.arc(x + 30, 250, 9, 0, 7); g.fill(); for (let k = 0; k < 4; k++) { g.fillStyle = "#4a4a4c"; g.beginPath(); g.arc(x + 40 + (k % 2) * 80, 300 + Math.floor(k / 2) * 46, 14, 0, 7); g.fill(); } } });
  const paperHead = (g, w, name) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(84); g.fillText(name, w / 2, 110); g.fillRect(40, 134, w - 80, 5); g.fillRect(40, 146, w - 80, 2); };
  const cols = (g, w, y0, h) => { g.fillStyle = "rgba(28,26,24,.55)"; for (let c = 0; c < 3; c++) for (let y = y0; y < h - 30; y += 22) g.fillRect(50 + c * (w - 100) / 3, y, (w - 100) / 3 - 24 - hash(y + c) * 30, 9); };
  const news = (name, head1, head2, sub, date) => paperTex(name, 720, 920, (g, w, h) => { paperHead(g, w, "THE EVENING GAZETTE"); g.font = FONT(700, 22); g.fillText(date, w / 2, 176);
    g.font = FONT(800, 78); g.fillText(head1, w / 2, 280); g.fillText(head2, w / 2, 364); g.font = SERIF(36); g.fillText(sub, w / 2, 424); g.textAlign = "left";
    g.fillStyle = "#b8b0a0"; g.fillRect(60, 460, 280, 210); g.fillStyle = "#6a6458"; g.beginPath(); g.ellipse(200, 560, 110, 26, 0, 0, 7); g.fill(); g.fillRect(120, 520, 160, 8); cols(g, w, 700, h); });
  T.news1 = news("news1", "SHE FLIES", "THE ATLANTIC!", "Amelia Earhart lands alone in an Irish field", "MAY 21, 1932");
  T.news2 = news("news2", "COAST TO", "COAST NONSTOP", "First woman to cross the country solo, nonstop", "AUGUST 1932");
  T.news3 = news("news3", "HAWAII TO", "CALIFORNIA", "Amelia is first to fly it alone", "JANUARY 1935");
  T.decree = paperTex("decree", 600, 800, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(54); g.fillText("ORDER OF THE COURT", w / 2, 110); g.fillRect(70, 132, w - 140, 3);
    g.font = SERIF(34); g.fillText("In the matter of", w / 2, 210); g.font = SERIF(58); g.fillText("Amelia Earhart", w / 2, 280); g.font = SERIF(32); g.fillText("is declared legally dead.", w / 2, 350);
    g.font = SERIF(34); g.fillText("January 5, 1939", w / 2, 440); g.fillStyle = "rgba(28,26,24,.45)"; for (let y = 500; y < 690; y += 26) g.fillRect(80, y, w - 160 - hash(y) * 80, 8);
    g.strokeStyle = "#8a1a1a"; g.lineWidth = 6; g.beginPath(); g.arc(w - 140, h - 120, 62, 0, 7); g.stroke(); g.font = FONT(800, 20); g.fillStyle = "#8a1a1a"; g.fillText("SEAL", w - 140, h - 112); });
  T.photo = paperTex("photo", 560, 400, (g, w, h) => { g.fillStyle = "#6a6a66"; g.fillRect(24, 24, w - 48, h - 48); const gr = g.createLinearGradient(0, 24, 0, h - 24); gr.addColorStop(0, "#b8b8b0"); gr.addColorStop(1, "#7a7a74"); g.fillStyle = gr; g.fillRect(28, 28, w - 56, h - 56);
    g.fillStyle = "#e8e8e2"; g.beginPath(); g.ellipse(w / 2, 220, 190, 30, 0, 0, 7); g.fill(); g.fillRect(60, 214, w - 120, 14); g.beginPath(); g.ellipse(160, 238, 30, 22, 0, 0, 7); g.ellipse(400, 238, 30, 22, 0, 0, 7); g.fill();
    for (const x of [86, 474]) { g.beginPath(); g.ellipse(x, 186, 14, 26, 0, 0, 7); g.fill(); } g.fillStyle = "#3a3a38"; g.fillRect(28, h - 92, w - 56, 64); }, { bg: "#f4f0e8" });
  T.chart = paperTex("chart", 360, 260, (g, w, h) => { g.strokeStyle = "rgba(40,70,110,.5)"; g.lineWidth = 2; for (let x = 0; x < w; x += 40) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y < h; y += 40) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } g.strokeStyle = "#b8262a"; g.lineWidth = 5; g.beginPath(); g.moveTo(30, 200); g.lineTo(320, 60); g.stroke(); });
  // ---- the globe: an old schoolroom globe, cream land on a blue sea, drawn equirectangular (lon -180 on the left)
  T.globe = pix(2048, 1024, (g, w, h) => {
    g.fillStyle = "#4f8fb4"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(255,255,255,.16)"; g.lineWidth = 2; for (let i = 1; i < 12; i++) { g.beginPath(); g.moveTo(i * w / 12, 0); g.lineTo(i * w / 12, h); g.stroke(); } for (let i = 1; i < 6; i++) { g.beginPath(); g.moveTo(0, i * h / 6); g.lineTo(w, i * h / 6); g.stroke(); }
    g.strokeStyle = "rgba(255,230,160,.5)"; g.lineWidth = 3; g.setLineDash([14, 10]); g.beginPath(); g.moveTo(0, h / 2); g.lineTo(w, h / 2); g.stroke(); g.setLineDash([]);
    const X = (lon) => (lon + 180) / 360 * w, Y = (lat) => (90 - lat) / 180 * h;
    const LAND = [
      [[-168, 66], [-162, 70], [-150, 71], [-140, 70], [-128, 70], [-115, 68], [-95, 72], [-82, 73], [-75, 68], [-64, 60], [-56, 52], [-60, 46], [-66, 44], [-70, 41], [-76, 37], [-76, 34], [-81, 31], [-80, 26], [-81, 25], [-83, 29], [-90, 30], [-97, 27], [-97, 22], [-92, 18], [-87, 21], [-88, 16], [-84, 11], [-80, 8], [-78, 8], [-82, 9], [-86, 12], [-92, 14], [-96, 16], [-105, 20], [-106, 23], [-110, 24], [-112, 29], [-115, 31], [-117, 33], [-121, 35], [-124, 40], [-124, 46], [-125, 50], [-132, 55], [-140, 60], [-150, 61], [-158, 58], [-165, 60]],
      [[-80, 8], [-77, 8], [-72, 12], [-62, 11], [-52, 5], [-50, 0], [-44, -2], [-35, -5], [-35, -9], [-39, -15], [-41, -22], [-48, -26], [-53, -34], [-58, -38], [-62, -41], [-65, -45], [-68, -50], [-70, -55], [-74, -52], [-74, -45], [-73, -37], [-71, -30], [-71, -18], [-76, -14], [-81, -6], [-80, -2], [-78, 2]],
      [[-17, 21], [-16, 28], [-10, 30], [-6, 36], [10, 37], [11, 33], [20, 31], [32, 31], [34, 28], [38, 20], [43, 12], [51, 12], [50, 8], [44, 0], [40, -4], [40, -10], [40, -15], [35, -20], [33, -26], [28, -33], [20, -35], [18, -32], [14, -23], [12, -14], [13, -6], [9, -1], [9, 4], [5, 6], [-2, 5], [-8, 4], [-13, 8], [-17, 14]],
      [[-10, 36], [-9, 43], [-2, 44], [-4, 48], [2, 51], [8, 54], [9, 57], [11, 56], [12, 54], [20, 55], [24, 58], [22, 60], [25, 65], [22, 66], [18, 62], [18, 59], [12, 56], [8, 58], [5, 62], [12, 66], [18, 70], [28, 71], [40, 67], [44, 68], [55, 69], [68, 73], [80, 73], [95, 76], [105, 78], [115, 74], [130, 72], [140, 73], [155, 71], [170, 70], [180, 68], [180, 65], [175, 62], [163, 60], [160, 54], [156, 51], [160, 58], [150, 59], [140, 54], [137, 50], [140, 47], [131, 43], [129, 40], [126, 36], [126, 34], [121, 31], [121, 28], [117, 23], [110, 21], [108, 17], [109, 12], [105, 9], [103, 10], [101, 13], [100, 8], [103, 1], [101, 2], [98, 8], [98, 14], [94, 16], [94, 20], [91, 22], [87, 21], [85, 19], [80, 15], [80, 10], [77, 8], [73, 16], [72, 21], [67, 24], [61, 25], [57, 26], [56, 24], [59, 22], [52, 17], [44, 13], [43, 16], [39, 22], [35, 28], [34, 31], [36, 36], [30, 36], [27, 38], [26, 40], [29, 41], [40, 41], [41, 43], [37, 45], [30, 46], [29, 45], [24, 40], [22, 37], [20, 40], [19, 42], [16, 44], [13, 45], [12, 44], [16, 40], [16, 38], [12, 41], [9, 44], [3, 43], [0, 39], [-2, 37], [-6, 36]],
      [[-5, 50], [1, 51], [2, 53], [-1, 55], [-2, 57], [-5, 58], [-6, 56], [-5, 54], [-3, 54], [-5, 52]], [[-10, 52], [-6, 52], [-6, 55], [-8, 55], [-10, 54]],
      [[-55, 60], [-44, 60], [-35, 66], [-22, 70], [-20, 76], [-30, 82], [-50, 82], [-65, 78], [-58, 75], [-53, 70], [-52, 65]], [[-24, 64], [-14, 64], [-14, 66], [-22, 66]],
      [[114, -22], [114, -34], [118, -35], [124, -33], [131, -31], [136, -35], [140, -38], [146, -39], [150, -37], [153, -31], [153, -25], [146, -19], [142, -11], [136, -12], [136, -15], [131, -12], [126, -14], [122, -18]],
      [[131, -1], [138, -2], [141, -3], [146, -6], [148, -8], [150, -10], [144, -9], [141, -9], [138, -8], [135, -4], [132, -3]], [[109, 1], [111, 2], [115, 5], [117, 7], [119, 5], [118, 1], [116, -3], [112, -3], [110, -2]],
      [[95, 5], [98, 4], [104, -2], [106, -6], [103, -5], [100, -1], [96, 3]], [[106, -6], [114, -7], [114, -8], [106, -7]], [[130, 31], [132, 34], [135, 35], [140, 36], [141, 41], [142, 43], [145, 44], [141, 45], [140, 41], [139, 38], [137, 37], [133, 35], [130, 33]],
      [[120, 18], [122, 18], [124, 13], [126, 7], [122, 7], [120, 12]], [[44, -25], [47, -25], [50, -15], [49, -12], [44, -17]], [[-85, 22], [-74, 20], [-77, 20], [-84, 23]], [[172, -34], [178, -38], [174, -41], [168, -46], [166, -45], [172, -40]],
      [[-180, -66], [180, -66], [180, -90], [-180, -90]]];
    g.fillStyle = "#ead9a8"; g.strokeStyle = "#7a5a32"; g.lineWidth = 3; g.lineJoin = "round";
    for (const P of LAND) { g.beginPath(); P.forEach(([lo, la], i) => (i ? g.lineTo(X(lo), Y(la)) : g.moveTo(X(lo), Y(la)))); g.closePath(); g.fill(); g.stroke(); }
    g.fillStyle = "rgba(122,160,90,.45)"; for (let k = 0; k < 500; k++) { const x = hash(k * 3) * w, y = h * .15 + hash(k * 5) * h * .6; const d = g.getImageData(x, y, 1, 1).data; if (d[0] > 200) g.fillRect(x, y, 14, 10); }
    g.fillStyle = "#2a3a4a"; g.font = FONT(800, 34); g.textAlign = "center"; g.fillText("PACIFIC OCEAN", X(-150), Y(-14)); g.fillText("ATLANTIC", X(-35), Y(25)); g.fillText("INDIAN OCEAN", X(78), Y(-20));
    g.fillStyle = "#ffd040"; g.beginPath(); g.arc(X(-176.6), Y(.8), 5, 0, 7); g.fill(); g.fillStyle = "#1c2a36"; g.font = FONT(800, 22); g.fillText("HOWLAND", X(-176.6), Y(.8) - 14);
  });
  // ---- the Pacific map: 140 E to 170 W, 15 N to 15 S, north up (one degree is the same size both ways)
  T.pacmap = paperTex("pacmap", 2048, 1228, (g, w, h) => {
    const X = (lon) => (((lon + 360) % 360) - 140) / 50 * w, Y = (lat) => (15 - lat) / 30 * h;
    g.fillStyle = "#a8cfd8"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(40,70,90,.18)"; g.lineWidth = 2; for (let lo = 140; lo <= 190; lo += 5) { g.beginPath(); g.moveTo(X(lo), 0); g.lineTo(X(lo), h); g.stroke(); } for (let la = -15; la <= 15; la += 5) { g.beginPath(); g.moveTo(0, Y(la)); g.lineTo(w, Y(la)); g.stroke(); }
    g.strokeStyle = "rgba(40,70,90,.5)"; g.setLineDash([16, 12]); g.lineWidth = 3; g.beginPath(); g.moveTo(0, Y(0)); g.lineTo(w, Y(0)); g.stroke(); g.beginPath(); g.moveTo(X(180), 0); g.lineTo(X(180), h); g.stroke(); g.setLineDash([]);
    g.fillStyle = "#3a5a6a"; g.font = FONT(700, 26); g.fillText("EQUATOR", 20, Y(0) - 12); g.save(); g.translate(X(180) + 30, 40); g.rotate(Math.PI / 2); g.fillText("DATE LINE", 0, 0); g.restore();
    g.fillStyle = "#e6d8b0"; g.strokeStyle = "#6a5030"; g.lineWidth = 4; const poly = (P) => { g.beginPath(); P.forEach(([lo, la], i) => (i ? g.lineTo(X(lo), Y(la)) : g.moveTo(X(lo), Y(la)))); g.closePath(); g.fill(); g.stroke(); };
    poly([[140, -2.6], [141, -2.6], [142.5, -3.3], [144, -3.8], [145.8, -5.0], [147.5, -6.2], [147.9, -6.9], [147, -7.4], [148.2, -8.0], [149.5, -9.5], [150.8, -10.3], [147, -10.4], [144, -8.0], [142, -9.2], [140, -9]]);
    poly([[150.2, -4.6], [152.4, -4.2], [153.0, -4.8], [151.8, -5.6], [150.0, -5.4], [148.6, -5.8], [149.2, -5.2]]); poly([[154.6, -5.4], [155.6, -6.2], [155.9, -7.0], [155.2, -6.9]]);
    poly([[156.5, -7.0], [158.4, -7.6], [160.0, -8.6], [159.6, -9.2], [157.8, -8.4]]); poly([[160.5, -9.2], [162.0, -9.8], [161.4, -10.6], [160.0, -9.8]]);
    const dot = (lon, lat, name, dx = 16, dy = -14, big) => { g.fillStyle = "#1c1a18"; g.beginPath(); g.arc(X(lon), Y(lat), big ? 9 : 6, 0, 7); g.fill(); g.font = FONT(800, big ? 34 : 24); g.fillText(name, X(lon) + dx, Y(lat) + dy); };
    for (const [lo, la] of [[169.6, 5.9], [171.9, 6.1], [171.2, 7.1], [168.8, 7.1], [167.7, 8.7], [170.5, 9.7], [171.4, 8.0]]) { g.fillStyle = "#6a5030"; g.beginPath(); g.arc(X(lo), Y(la), 7, 0, 7); g.fill(); }
    for (const [lo, la] of [[173.0, 1.4], [172.9, 3.0], [174.4, -.6], [176.0, -1.3], [175.6, -2.6], [174.8, -1.2]]) { g.fillStyle = "#6a5030"; g.beginPath(); g.arc(X(lo), Y(la), 6, 0, 7); g.fill(); }
    for (const [lo, la] of [[-171.2, -4.5], [-172.2, -4.7], [-171.0, -3.1], [-170.7, -4.7], [-174.5, -4.7]]) { g.fillStyle = "#6a5030"; g.beginPath(); g.arc(X(lo), Y(la), 6, 0, 7); g.fill(); }
    dot(147.0, -6.7, "LAE", 18, 30, true); dot(-176.6, .8, "HOWLAND", 16, -16, true); dot(-176.5, .2, "BAKER", 16, 28); dot(-174.5, -4.7, "NIKUMARORO", -110, 40); dot(166.9, -.5, "NAURU");
    g.fillStyle = "#3a2a1a"; g.font = FONT(800, 30); g.fillText("MARSHALL ISLANDS", X(165), Y(10.6)); g.font = FONT(700, 22); g.fillText("(JAPAN)", X(169.0), Y(9.7)); g.font = FONT(800, 28); g.fillText("GILBERT ISLANDS", X(168.2), Y(-2.2)); g.fillText("PHOENIX ISLANDS", X(-176), Y(-6.4));
    g.font = FONT(800, 54); g.fillStyle = "rgba(28,26,24,.8)"; g.fillText("NEW GUINEA", X(140.4), Y(-11.4)); g.fillStyle = "#2a5a6a"; g.font = FONT(800, 60); g.fillText("PACIFIC OCEAN", X(152), Y(9)); g.font = FONT(700, 28); g.fillText("SOLOMON ISLANDS", X(155.0), Y(-10.6));
    g.save(); g.translate(X(162), Y(-1.2)); g.rotate(-.27); g.fillStyle = "#8a1a14"; g.font = FONT(800, 34); g.fillText("2,556 MILES", 0, 0); g.restore();
    g.fillStyle = "rgba(239,231,212,.92)"; g.fillRect(w - 520, h - 170, 480, 130); g.strokeStyle = "#1c1a18"; g.lineWidth = 4; g.strokeRect(w - 520, h - 170, 480, 130); g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(56); g.fillText("Central Pacific, 1937", w - 280, h - 88);
  });
  // ---- the sonar picture: a grainy side-scan strip with a plane-like shape, and the same spot seen clearly (rocks)
  const sonar = (rocks) => pix(1024, 800, (g, w, h) => { g.fillStyle = "#0a0c08"; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 26000; k++) { const x = hash(k * 1.7) * w, y = hash(k * 3.1) * h, v = 40 + hash(k * 7.3) * 110 * (.6 + .4 * Math.sin(y * .01)); g.fillStyle = `rgba(${v * .9},${v},${v * .6},.8)`; g.fillRect(x, y, 3, 2); }
    g.fillStyle = "#050604"; g.fillRect(w / 2 - 24, 0, 48, h);
    if (!rocks) { g.fillStyle = "rgba(220,230,190,.85)"; g.beginPath(); g.ellipse(640, 400, 210, 22, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(640, 400, 26, 110, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(640, 482, 70, 12, 0, 0, 7); g.fill();
      g.fillStyle = "rgba(0,0,0,.85)"; g.beginPath(); g.ellipse(700, 440, 220, 26, .05, 0, 7); g.fill(); }
    else { for (let k = 0; k < 40; k++) { const x = 520 + hash(k * 3) * 250, y = 330 + hash(k * 5) * 160, r = 10 + hash(k * 7) * 24; g.fillStyle = `rgba(210,220,180,${.6 + hash(k) * .3})`; g.beginPath(); g.ellipse(x, y, r, r * .7, hash(k * 9) * 3, 0, 7); g.fill(); g.fillStyle = "rgba(0,0,0,.8)"; g.beginPath(); g.ellipse(x + r * .9, y + r * .4, r * .9, r * .5, 0, 0, 7); g.fill(); } }
    g.fillStyle = "#9affc0"; g.font = TYPE(24); g.fillText(rocks ? "CLOSER LOOK" : "SONAR  ·  DEC 2023", 24, 40); g.fillText("DEPTH 5,000 M", 24, h - 24); });
  T.sonar1 = sonar(false); T.sonar2 = sonar(true);
}

// ---------------------------------------------------------------- looks
Object.assign(LOOKS, {
  isDay: { fog: [0xc4dcec, 160, 820], sky: [0x2f72c4, 0x9cc8ea, 0xc8dcea], hemi: [0xeaf2ff, 0x4a6a6a, 1.15], sun: [0xfff2dc, 2.4, [-.4, .8, .45]], g: { uSat: 1.04, uVig: .24, uGrain: .025 }, bloom: .3 },
  isMorn: { fog: [0xd8e0e4, 130, 660], sky: [0x3a78c0, 0xbcd4e6, 0xe4e4dc], hemi: [0xf0ecdc, 0x4a5a64, 1.15], sun: [0xffe4b8, 2.3, [.75, .4, .3]], g: { uSat: 1.0, uWarm: .05, uVig: .26, uGrain: .026 }, bloom: .32 },
  isDawn: { fog: [0xd09a80, 100, 560], sky: [0x23355e, 0xf0a070, 0xc8826a], hemi: [0xf0c0a0, 0x2a2838, 1.05], sun: [0xffa860, 1.9, [.95, .14, .1]], g: { uSat: 1.02, uWarm: .1, uVig: .36, uGrain: .03 }, bloom: .5, bth: .7 },
  isDusk: { fog: [0xb88a7c, 100, 620], sky: [0x23305c, 0xe8946a, 0xa87a74], hemi: [0xf0c0a8, 0x2a2838, 1.0], sun: [0xff9a5a, 1.7, [-.92, .16, .25]], g: { uSat: 1.0, uWarm: .08, uVig: .38, uGrain: .03 }, bloom: .48, bth: .7 },
  isNight: { fog: [0x0c1220, 60, 420], sky: [0x03050a, 0x0e1626, 0x0a0e16], hemi: [0x7a8ab8, 0x10141e, 1.25], sun: [0xa8b8e8, 1.0, [.3, .8, -.4]], g: { uSat: .88, uCool: .14, uVig: .5, uGrain: .05, uCon: .04 }, bloom: .6, bth: .6 },
  ireland: { fog: [0xb8c4c8, 80, 460], sky: [0x7a8a9a, 0xbcc6cc, 0xc8ccce], hemi: [0xe4eae8, 0x4a5a40, 1.35], sun: [0xf4f0e4, 1.5, [.5, .7, .4]], g: { uSat: .94, uVig: .3, uGrain: .032 }, bloom: .3 },
  tropic: { fog: [0xc8e4ee, 170, 820], sky: [0x2a7ad0, 0x9ad0ee, 0xd0e8f0], hemi: [0xf0f8ff, 0x5a7a60, 1.15], sun: [0xfff4dc, 2.6, [-.3, .85, .35]], g: { uSat: 1.08, uVig: .22, uGrain: .025 }, bloom: .28 },
  theory: { fog: [0xd8d4c4, 150, 760], sky: [0x6a8aa8, 0xc8d0d0, 0xd8d8d0], hemi: [0xf0ece0, 0x5a6a5a, 1.2], sun: [0xfff0d8, 2.2, [-.3, .8, .4]], g: { uSat: .62, uSepia: .32, uVig: .36, uGrain: .045 }, bloom: .3 },
  radio: { fog: [0x101418, 14, 40], sky: null, hemi: [0xd8e0e8, 0x3a3a3a, .9], sun: [0xfff0d8, 1.0, [.9, .45, .2]], g: { uSat: .92, uCool: .04, uVig: .42, uGrain: .035 }, bloom: .42, bth: .7 },
  desk: { fog: [0x0a0806, 14, 60], sky: null, hemi: [0x8a7058, 0x140e0a, .5], sun: [0xffe0b8, .9, [-.3, 1, .4]], g: { uSat: .9, uWarm: .14, uVig: .5, uGrain: .04 }, bloom: .4 },
  sonar: { fog: [0x05070a, 12, 40], sky: null, hemi: [0x5a6a7a, 0x0a0c10, .5], sun: [0x8ab0d0, .4, [-.3, 1, .4]], g: { uSat: .8, uCool: .15, uVig: .55, uGrain: .05 }, bloom: .6, bth: .55 },
});
const SEA_C = { isDay: 0x2a6a9c, isMorn: 0x2f6e96, isDawn: 0x3a4a6a, isDusk: 0x3a4664, isNight: 0x0e1a2a, tropic: 0x1f78a8, theory: 0x3a7080, ireland: 0x4a6a74 };
const lk = (k, o) => look({ ...LOOKS[k], ...o });

// ---------------------------------------------------------------- per-shot reset and helpers
function RESET() {
  baseReset();
  SETS.forEach((s) => (s.visible = false)); ALLSHIPS.forEach((S) => (S.g.visible = false)); [EL, TOYE].forEach((P) => (P.g.visible = false)); VEGA.g.visible = false; BIPL.forEach((B) => (B.g.visible = false));
  SEA_W.visible = false; SEA_ANCHOR = false; CL_SETS.forEach((c) => (c.visible = false)); SMK.forEach((s) => (s.visible = false)); DUST.forEach((s) => (s.visible = false));
  FEXT.visible = false; PAVED.visible = false; MOUNT.visible = true; PALMS_F.visible = true; DRUMS.visible = true; HANG.visible = true;
  [HS_A, ...HS_R].forEach((h) => (h.visible = false)); MIC.visible = CHART.visible = SEXT.visible = BINO.visible = PENC.visible = false;
  GROUTE.show(1); GREST.show(1); GPRE.show(1); GPINS.forEach((p) => (p.visible = true)); R_HOW.show(0); R_LINE.show(0); R_NIKU.show(0); R_JAP.show(0); [RING_H, RING_N, RING_J, ...RIPS].forEach((r) => (r.visible = false));
  SCR2.material.opacity = 0; CLOCK.material = CLOCKM; RAIN.visible = false; moonG.visible = false; SHADOW_EXT = 14; grade.uniforms.uFlash.value = 0; skyU.uGlow.value = 0;
}
function clouds(k) { if (k === "isDay" || k === "isMorn" || k === "tropic" || k === "theory") { CL_DAY.visible = true; CL_LOW.visible = true; } if (k === "isDawn") { CL_DAWN.visible = true; sunGlow([.95, .12, .1], 0xffa060, 1.3); } if (k === "isDusk") { CL_DUSK.visible = true; sunGlow([-.92, .1, .25], 0xffa060, 1.2); } if (k === "isNight") { CL_NIGHT.visible = true; skyU.uStars.value = .55; } if (k === "isMorn") sunGlow([.75, .3, .3], 0xffe0b0, .6); }
function seaSet(k, o = {}) { use(SKYG); o.look ? look(o.look) : look(k); clouds(k); SHADOW_EXT = o.shadow ?? 60; seaOn(o.c ?? SEA_C[k], o.amp ?? .6, o.ax, o.az, { foam: o.foam ?? (k === "isNight" ? .12 : .45), y: o.sy }); if (o.how) { use(HOW); GY = () => HG; } }
function fieldSet(k, o = {}) { use(FIELD, SKYG); o.look ? look(o.look) : look(k); clouds(k); SHADOW_EXT = o.shadow ?? 30; MOUNT.visible = o.mount ?? true; FEXT.visible = !!o.ext; PAVED.visible = !!o.paved; if (o.sea ?? !o.ext) seaOn(SEA_C[k] ?? 0x2a6a9c, .4, undefined, undefined, { y: -3.5 }); }
function moonAt(dir, s = 12) { moonG.visible = true; RV.set(...dir).normalize(); moonG.position.copy(camera.position).addScaledVector(RV, 400); moonG.lookAt(camera.position); moonG.scale.setScalar(s); }
function deskLight(x, z, k = 1, key = "desk") { look(key); lamp.position.set(x + 2.5, 9, z + 3); lamp.target.position.set(x, 0, z); lamp.color.set(0xffd8a8); lamp.angle = .55; lamp.penumbra = .7; lamp.distance = 30; lamp.decay = 1; lamp.intensity = 34 * k; }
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
const flyX = (u, x0, v) => x0 + u * v;
function amelia(t, o = {}) {           // Amelia in the left seat of the Electra, headset on; o.mic 0..1 brings the microphone up
  seatIn(AMELIA, EL, .55, 4.3, t, { a: [[lerp(1.05, 1.32, o.mic ?? 0), lerp(.08, -.42, o.mic ?? 0)], [1.05, .08]], hy: o.hy ?? 0, hp: o.hp ?? 0, lean: o.lean ?? -.02 });
  HS_A.visible = true; MIC.visible = (o.mic ?? 0) > .05; faceB(AMELIA, o.f ?? { e: "open", b: "n", m: "flat" });
}
function inCockpit(k, t, x0, o = {}) {   // the Electra in flight with the camera inside: returns nothing; poses the plane heading east
  seaSet(k, { shadow: 6, amp: .7, ...o.sea }); poseE(EL, x0, o.y ?? 46, o.z ?? 0, Math.PI / 2, { inside: true, pitch: .02, roll: Math.sin(t * .6) * .015, lights: k === "isNight" ? 1 : 0, glow: o.glow ?? 0 });
}

// ---------------------------------------------------------------- the shots
const S2 = (k) => SHOTS[k];
const SHOTS = {
  // ---- cold open: over the Pacific, 2 July 1937, about 7:40 in the morning
  o_cockpit(u, d, t) {
    inCockpit("isMorn", t, flyX(u, -620, 14)); const m = ss(u, 1.2, 4.0);
    amelia(t, { mic: m, hy: lerp(.05, -.25, ss(u, 3, 6)), f: { e: "open", b: m > .5 ? "worry" : "n", m: "flat" } });
    aCam(EL, [[-1.05, 1.0, 6.05], [.45, .82, 4.3], 44], [[-.9, .95, 5.7], [.5, .9, 4.35], 40], u, d, t, .006, sm, false);
    keyOn(AMELIA, 1.6, 0xfff0dc, 1.4, .3, -.3);
  },
  o_radio(u, d, t) {
    inCockpit("isMorn", t, flyX(u, -500, 14));
    amelia(t, { mic: 1, hy: -.35, f: { e: "open", b: "worry", m: "flat", talk: u > .25 && u < d - .6 } });
    EL.g.updateMatrixWorld(true); const f = at(AMELIA), c = EW(EL, -1.25, 1.05, 6.15);
    frame(c, f, F2(38, 64), t, .004, F2(-.45, 0), F2(-.3, -.04)); keyOn(AMELIA, 1.8, 0xfff0dc, 1.2, .3, -.2);
  },
  o_itasca(u, d, t) {
    seaSet("isMorn", { how: true, shadow: 30, amp: .5 }); CL_LOW.visible = false; poseShip(ITASCA, -62, 22, Math.PI, t); smoke(ITASCA, t, .35);
    showB(OFFICER, true); BINO.visible = true; onDeck(OFFICER, ITASCA, -4.2, 6.35, 10.3, -.3, t, { a: [[.85, .1], [.85, .1]], hp: -.3, hy: Math.sin(t * .4) * .2 });
    faceB(OFFICER, { e: "open", b: "worry", m: "flat" }); birds(t);
    const k = sm(clamp(u / d)), o = at(OFFICER);
    setCam(mix3([-17, 40, 74], [o[0] + 3.4, o[1] + .2, o[2] - 5.6], k), mix3([-62, 6, 22], o, k), lerp(F2(44, 60), F2(34, 50), k), t, .008);
    keyOn(OFFICER, 1.6 * k, 0xfff0dc, 1.8, .3, .2);
  },
  o_away(u, d, t) {
    seaSet("isMorn", { shadow: 60, amp: .7 }); const x = flyX(u, -300, 16);
    poseE(EL, x, 42, -6, Math.PI / 2 + .05, { roll: Math.sin(t * .5) * .03 });
    setCam([-332 + u * 6, 50, -16], [x + 8, 41, -6], F2(30, 44), t, .006);
  },
  title(u, d, t) {
    seaSet("isDawn", { shadow: 100, amp: .7 }); const x = flyX(u, -160, 15); poseE(EL, x, 58, 40, Math.PI / 2, {});
    setCam([-150 + u * 9, 72 - u * .6, 120], [x + 30, 54, 30], F2(40, 58), t, .008);
  },
  // ---- 01 the flyer: May 1932, Northern Ireland
  vega(u, d, t) {
    use(PAST, SKYG); look("ireland"); CL_DAY.visible = CL_LOW.visible = true; SHADOW_EXT = 40; cows(t, [[30, 20, 2.4], [38, 26, 2.0], [26, 34, 2.7], [60, -10, 1.2]]);
    const k = clamp(u / (d * .72)), x = PX + lerp(-170, -20, sm(k) * .4 + k * .6), y = k < 1 ? lerp(30, V_GROUND.y, ss(k, 0, 1) ** .7) + bump(k, .82, .92, .08) * 1.4 : V_GROUND.y, roll = (k < .9 ? Math.sin(t * 1.4) * .06 : 0);
    const xs = k < 1 ? x : PX - 20 + (u - d * .72) * 3 * Math.max(0, 1 - (u - d * .72) / 3);
    poseV(xs, y, 6, Math.PI / 2, { pitch: lerp(.02, V_GROUND.pitch, ss(k, .7, .95)), roll, spin: 1 });
    setCam([PX + 10, 3.2, 40], [xs, y + 1, 6], F2(38, 56), t, .006);
  },
  pasture(u, d, t) {
    use(PAST, SKYG); look("ireland"); CL_DAY.visible = CL_LOW.visible = true; SHADOW_EXT = 22; cows(t, [[18, 22, 2.6], [26, 27, 2.2], [14, 32, 2.9], [40, 8, 1.5]]);
    poseV(PX - 6, V_GROUND.y, 6, Math.PI / 2 + .3, { pitch: V_GROUND.pitch, spin: 0 });
    showB(AMELIA, true); walkTo(AMELIA, [[PX - 4.2, 9.4], [PX - 2.2, 15.0]], ss(u, .6, d * .5), t); faceB(AMELIA, { e: "happy", b: "up", m: "grin" });
    if (u > d * .5) standB(AMELIA, PX - 2.2, 15.0, face(PX - 2.2, 15.0, PX + 2.6, 16.6) - .8, t, { a: [[.2, .1], [2.5, .2 + Math.sin(t * 7) * .1]] });
    showB(FARMER, true); walkTo(FARMER, [[PX + 9, 21], [PX + 2.6, 16.6]], ss(u, 0, d * .6), t); if (u > d * .6) standB(FARMER, PX + 2.6, 16.6, face(PX + 2.6, 16.6, PX - 2.2, 15.0) + .8, t); faceB(FARMER, { e: "wide", b: "up", m: "o" });
    const k = sm(clamp(u / d)); frame(mix3(F2([PX - 2.2, 2.8, 23.5], [PX - 3.4, 3.3, 29.5]), F2([PX - 1.6, 2.7, 22.2], [PX - 2.4, 3.1, 28.0]), k), F2([PX + .2, 2.4, 15.8], [PX - 1.4 + k * 1.7, 2.5, 14.6]), F2(40, 58), t, .006, F2(-.05, 0), F2(.02, -.1));
    keyOn(AMELIA, 1.5, 0xfff0dc, 2.0, .4, .3);
  },
  fame(u, d, t) {
    use(DESK); deskLight(0, -3000, 1.1); const k = sm(clamp(u / d));
    setCam(mix3([-6.5, 6.2, -2994], [5.0, 5.8, -2995.4], k), mix3([-4.4, 0, -3000.6], [4.2, 0, -3000.8], k), F2(40, 56), t, .004);
  },
  globe_spin(u, d, t) {
    use(GLOBE); deskLight(GX, -3000, 1.1); GSPIN.rotation.y = -u * 1.1 + 1.6; GROUTE.show(1); GREST.show(1);
    setCam([GX + F2(0, 0), 4.2, -3000 + F2(8.4, 11.5)], [GX, 3.2, -3000], F2(32, 44), t, .004);
  },
  // ---- 02 around the world: the Electra, Fred Noonan, the crash in Hawaii, Miami, the route, Lae
  electra(u, d, t) {
    fieldSet("isDay", { mount: false, ext: true, paved: true, sea: false }); poseE(EL, FX + 6, ON_GROUND.y, -10, -.5, { gear: true, spin: 0, pitch: ON_GROUND.pitch });
    showB(MECH[0], true); standB(MECH[0], FX + 12, -3, face(FX + 12, -3, FX + 6, -10), t); faceB(MECH[0], { e: "happy", m: "smile" });
    const a = lerp(-1.2, .25, sm(clamp(u / d))); setCam([FX + 6 + Math.sin(a) * 19, 3.2 + u * .25, -10 + Math.cos(a) * 19], [FX + 6, 2.6, -10], F2(38, 56), t, .006);
  },
  noonan(u, d, t) {
    fieldSet("isDay", { mount: false, ext: true, paved: true, sea: false, shadow: 14 }); poseE(EL, FX + 6, ON_GROUND.y, -10, -.5, { gear: true, spin: 0, pitch: ON_GROUND.pitch });
    showB(NOONAN, true); CHART.visible = true; standB(NOONAN, FX - .2, -4.2, .5, t, { a: [[.25, .1], [.95, -.1]], hy: lerp(-.3, .25, ss(u, 1, 3)) }); faceB(NOONAN, { e: "open", b: "up", m: "smile", talk: u > 1 && u < d - 1 });
    showB(AMELIA, true); standB(AMELIA, FX + 1.7, -4.9, -.3, t, { hy: -.35 }); faceB(AMELIA, { e: "happy", m: "smile" });
    const f = at(NOONAN); frame([f[0] - 1.6, f[1] + .1, f[2] + 6.8 - u * .12], f, F2(34, 50), t, .004, F2(-.2, 0), F2(.1, -.15)); keyOn(NOONAN, 1.6, 0xfff0dc, 2.0, .3, -.2); keyOn(AMELIA, 1.0, 0xfff0dc, 2.0, .3, .2, PL[1]);
  },
  crash(u, d, t) {
    fieldSet("isMorn", { mount: true, ext: true, paved: true, sea: false, shadow: 30 }); HANG.visible = false; DRUMS.visible = false;
    poseE(EL, FX + 3, 1.9, 20, .9, { gear: false, spin: 0, pitch: -.03, roll: .07, bent: true }); dust(FX + 3, 0, 20, u + 1.5, lerp(1, .5, clamp(u / d)));
    MECH.forEach((F, i) => { showB(F, true); walkTo(F, [[FX - 22 + i * 3, 6 - i * 4], [FX - 6 + i * 1.5, 14 - i * 2]], clamp(u / d * 1.2), t, { run: true }); faceB(F, { e: "wide", b: "worry", m: "O" }); });
    const k = sm(clamp(u / d)); setCam(mix3([FX - 30, 5, 2], [FX - 22, 4.4, 6], k), [FX + 1, 1.8, 18], F2(40, 58), t, .008);
  },
  miami(u, d, t) {
    fieldSet("isDawn", { mount: false, ext: true, paved: true, sea: false, shadow: 40 }); HANG.visible = false;
    const k = clamp(u / d), z = lerp(-120, 60, k * k), p = z > 0 ? lerp(0, .1, ss(z, 0, 30)) : lerp(ON_GROUND.pitch, 0, ss(z, -110, -60)), y = gyE(z > 0 ? 0 : p) + Math.max(0, z) * .09;
    poseE(EL, FX, y, z, 0, { gear: z < 30, pitch: p, lights: 1 });
    setCam([FX - 26, 2.4, 40], [FX, y + 1, z], F2(38, 56), t, .008);
  },
  globe_route(u, d, t) {
    use(GLOBE); deskLight(GX, -3000, 1.15); const k = ss(u, .3, d - .6); GROUTE.show(k); GREST.show(0); GPINS[1].visible = GPINS[2].visible = false;
    const p = GROUTE.at(k); GSPIN.rotation.y = -Math.atan2(p.x, p.z) + .15;
    frame([GX, 4.0, -3000 + F2(8.6, 11.5)], [GX, 3.25, -3000], F2(30, 44), t, .004, F2(-.3, 0), 0);
  },
  lae(u, d, t) {
    fieldSet("tropic", { look: { ...LOOKS.tropic, sun: [0xffecc8, 2.4, [-.5, .7, .45]] }, shadow: 26 }); clouds("tropic");
    poseE(EL, FX + 4, ON_GROUND.y, -14, -.45, { gear: true, spin: 0, pitch: ON_GROUND.pitch });
    showB(AMELIA, true); standB(AMELIA, FX - 3.0, -6.4, .4, t, { hy: .2 }); faceB(AMELIA, { e: "open", b: "n", m: "smile" });
    showB(NOONAN, true); standB(NOONAN, FX - 1.2, -7.4, .1, t, { hy: -.2 }); faceB(NOONAN, { e: "open", m: "smile" });
    showB(WORK[0], true); walkTo(WORK[0], [[FX + 20, -20], [FX + 11, -15]], clamp(u / d), t); faceB(WORK[0], { e: "open", m: "smile" });
    const k = sm(clamp(u / d)); frame(mix3([FX - 8, 3.2, 9], [FX - 6, 3.6, 7], k), [FX - 1.4, 2.4, -7], F2(46, 62), t, .006, F2(-.3, 0), F2(.05, -.12)); keyOn(AMELIA, 1.2, 0xfff0dc, 2.0, .3, 0);
  },
  // ---- 03 Howland
  map_howland(u, d, t) {
    use(MAPT); deskLight(MX, -3000, 1.2); const k = ss(u, .3, d - 1); R_HOW.show(k); RING_H.visible = k > .95; RING_H.scale.setScalar(1 + Math.sin(t * 5) * .1);
    const s = R_HOW.at(Math.max(k, .02)); setCam([MX + s[0] - 1.2, F2(8.5, 11), -3000 + s[1] + F2(5.4, 6)], [MX + s[0] + .5, 0, -3000 + s[1]], F2(38, 52), t, .004);
  },
  howland(u, d, t) {
    seaSet("tropic", { how: true, shadow: 80, amp: .45 }); birds(t); const k = ss(u, 0, d);
    setCam([lerp(40, 46, k), lerp(600, 28, k ** .6), lerp(160, 70, k)], [0, 0, lerp(0, -6, k)], F2(36, 54), t, .006);
  },
  stars(u, d, t) {
    seaSet("isNight", { shadow: 6, amp: .7 }); poseE(EL, flyX(u, -700, 14), 46, 0, Math.PI / 2, { inside: true, lights: 1, glow: 2.5 });
    seatIn(NOONAN, EL, 0, -3.1, t, { a: [[1.25, -.15], [1.1, .05]], hp: lerp(.2, -.2, ss(u, 1, 3)) }); SEXT.visible = true; faceB(NOONAN, { e: "open", b: "worry", m: "flat" });
    EL.g.updateMatrixWorld(true); const f = at(NOONAN); setCam(EW(EL, .05, 1.05, -1.0 - u * .05), f, F2(44, 60), t, .004); pl(PL[0], ...EW(EL, .4, 1.3, -2.2), 2.4, 0xffd8a0, 5);
  },
  itasca_wait(u, d, t) {
    seaSet("isMorn", { how: true, shadow: 50, amp: .5 }); CL_LOW.visible = false; poseShip(ITASCA, -62, 22, Math.PI, t); smoke(ITASCA, t, .3); birds(t);
    DECKC.forEach((F, i) => { showB(F, true); onDeck(F, ITASCA, [-2, 2][i], 3.6, [-6, -14][i], [-Math.PI / 2, Math.PI / 2][i], t, { hy: Math.sin(t * .5 + i) * .3 }); faceB(F, { e: "open", m: "smile" }); });
    const k = sm(clamp(u / d)); setCam(mix3([-82, 5, -12], [-84, 9, 30], k), mix3([-62, 7, 8], [-62, 9, 22], k), F2(40, 58), t, .008);
  },
  takeoff(u, d, t) {
    fieldSet("tropic", { shadow: 40 }); clouds("tropic"); const k = clamp(u / d), z = lerp(-150, 230, k ** 1.6), p = z > 120 ? lerp(0, .06, ss(z, 120, 150)) : lerp(ON_GROUND.pitch, 0, ss(z, -150, -90)), y = gyE(z > 120 ? 0 : p) + Math.max(0, z - 120) * .05;
    poseE(EL, FX, y, z, 0, { gear: z < 175, pitch: p }); if (z < 60) dust(FX, 0, z - 9, 1, .35);
    setCam([FX - 30, 4, lerp(60, 120, k)], [FX, y + 1, z], F2(36, 54), t, .008);
  },
  // ---- 04 the radio
  night_flight(u, d, t) {
    seaSet("isNight", { shadow: 60, amp: .6 }); const x = flyX(u, -400, 14); poseE(EL, x, 40, 0, Math.PI / 2, { lights: 1 });
    moonAt([-.3, .35, -1], 13); pl(PL[0], x + 8, 46, 0, 3, 0xffd8a0, 8);
    aCam(EL, [[-8, 2.5, -16], [1, 0, 2], F2(40, 56)], [[-11, 3.5, -12], [1, 0, 2], F2(40, 56)], u, d, t, .006);
  },
  dawn_flight(u, d, t) {
    seaSet("isDawn", { shadow: 60, amp: .7 }); const x = flyX(u, -300, 15); poseE(EL, x, 40, 0, Math.PI / 2, {});
    aCam(EL, [[-11, 3.5, -26], [3, 1, 20], F2(40, 56)], [[-9, 3, -22], [3, 1, 20], F2(40, 56)], u, d, t, .006);
  },
  radio_room(u, d, t) {
    use(RADIO); look("radio"); SHADOW_EXT = 8; pl(PL[0], RX, 3.1, RZ, 6, 0xffe2b8, 9);
    RADM.forEach((F, i) => { showB(F, true); HS_R[i].visible = true; sitB(F, RX + [-1.6, 1.6][i], RZ - 1.2, Math.PI, .6, { a: [[1.2, .1], [1.25, .1]], hp: .06, hy: i ? -.15 : .1 }); faceB(F, { e: "open", b: "worry", m: i ? "flat" : "o" }); });
    showB(OFFICER, true); standB(OFFICER, RX + .2, RZ + .6, Math.PI, t, { hp: .15 }); faceB(OFFICER, { e: "open", b: "worry", m: "flat" });
    const k = sm(clamp(u / d)); setCam(mix3([RX - .9, 1.9, RZ - 2.5], [RX + .6, 2.0, RZ - 2.3], k), [RX, 1.75, RZ], F2(48, 64), t, .004);
    keyOn(RADM[0], 1.2, 0xfff0dc, 1.6, .3, 0); keyOn(RADM[1], 1.0, 0xfff0dc, 1.6, .3, 0, PL[1]);
  },
  ckpt_radio(u, d, t) {
    inCockpit("isMorn", t, flyX(u, -380, 14));
    amelia(t, { mic: 1, hy: -.3, f: { e: "wide", b: "worry", m: "flat", talk: u > d * .3 } });
    EL.g.updateMatrixWorld(true);
    if (u < d * .3) { const k = sm(u / (d * .3)); setCam(EW(EL, .85, .38, 5.35 + k * .15), EW(EL, 1.12, -.06, 6.27), F2(30, 44), t, .002); }
    else { const f = at(AMELIA), c = EW(EL, -1.25, 1.05, 6.15); frame(c, f, F2(38, 64), t, .004, F2(-.42, 0), F2(-.12, -.04)); keyOn(AMELIA, 1.8, 0xfff0dc, 1.2, .3, -.2); }
  },
  smoke(u, d, t) {
    seaSet("isMorn", { how: true, shadow: 60, amp: .5 }); CL_LOW.visible = false; poseShip(ITASCA, -62, 22, Math.PI, t); smoke(ITASCA, t, 1.1); birds(t);
    const k = sm(clamp(u / d)); setCam(mix3([-120, 8, 60], [-128, 14, 40], k), mix3([-62, 14, 20], [-60, 24, 16], k), F2(40, 58), t, .008);
  },
  last_call(u, d, t) {
    use(RADIO); look("radio"); SHADOW_EXT = 8; pl(PL[0], RX, 3.1, RZ, 6, 0xffe2b8, 9); CLOCK.material = CLOCK2;
    RADM.forEach((F, i) => { showB(F, true); HS_R[i].visible = true; sitB(F, RX + [-1.6, 1.6][i], RZ - 1.2, Math.PI, .6, { a: [[1.2 + (i ? 0 : Math.sin(t * 9) * .05), i ? .1 : -.05], [1.25, .1]], hp: .25 }); faceB(F, { e: "open", b: "worry", m: "flat" }); });
    PENC.visible = true; showB(OFFICER, true); standB(OFFICER, RX + .2, RZ + .6, Math.PI, t, { hp: .2 }); faceB(OFFICER, { e: "open", b: "worry", m: "flat" });
    if (u < d * .35) setCam([RX + .6, 2.1, RZ + 1.6], [RX + 1.2, 2.45, RZ + 3.44], 30, t, .002);
    else { const k = sm((u - d * .35) / (d * .65)); setCam(mix3([RX - .7, 2.6, RZ - 1.45], [RX - .9, 2.4, RZ - 1.65], k), [RX - 1.6, 1.06, RZ - 2.38], F2(40, 56), t, .002); }
    keyOn(RADM[0], 1.0, 0xfff0dc, 1.6, .3, 0);
  },
  silence(u, d, t) {
    seaSet("isMorn", { how: true, shadow: 26, amp: .5 }); CL_LOW.visible = false; poseShip(ITASCA, -62, 22, Math.PI, t); smoke(ITASCA, t, .5);
    showB(OFFICER, true); BINO.visible = true; const k = ss(u, .5, 2.5); onDeck(OFFICER, ITASCA, -4.2, 6.35, 10.3, -.3, t, { a: [[lerp(.85, .15, k), .1], [lerp(.85, .15, k), .1]], hp: lerp(-.3, .22, k) });
    faceB(OFFICER, { e: k > .5 ? "closed" : "open", b: "worry", m: "flat", noBlink: true });
    const o = at(OFFICER); frame([o[0] + 3.0, o[1] + .3, o[2] - 5.2], o, F2(36, 52), t, .004, F2(-.4, 0), F2(-.05, -.15)); keyOn(OFFICER, 1.4, 0xfff0dc, 1.8, .3, .2);
  },
  // ---- 05 the search
  search_ships(u, d, t) {
    seaSet("isDay", { shadow: 120, amp: .7, ax: 0, az: 300 }); poseShip(COLO, -30, 300, Math.PI / 2, t); poseShip(ITASCA, 60, 340, Math.PI / 2 + .1, t + 2);
    for (let i = 0; i < 3; i++) poseBi(BIPL[i + 2], -60 + u * 14 + i * 26, 34 + i * 3, 260 + i * 18, Math.PI / 2, { roll: .05 });
    const k = sm(clamp(u / d)); setCam(mix3([-120, 46, 200], [-90, 40, 210], k), [10, 4, 320], F2(40, 58), t, .008);
  },
  carrier(u, d, t) {
    seaSet("isDay", { shadow: 120, amp: .7, ax: 0, az: -300 }); poseShip(LEX, 0, -300, Math.PI / 2, t, { rock: .4 });
    for (let i = 0; i < 4; i++) poseBi(BIPL[4 + i], -40 + i * 7, 8.6, -300 + [-3, 3, -3, 3][i], Math.PI / 2, { spin: 1, s: .6, pitch: .1 });
    const k = clamp(u / d), lx = lerp(-20, 70, k ** 1.3); poseBi(BIPL[2], lx, 8.6 + Math.max(0, lx - 48) * .25, -300, Math.PI / 2, { s: .6, pitch: lx > 48 ? .15 : .1 });
    poseBi(BIPL[3], 40 + u * 18, 40, -330, Math.PI / 2, { s: .7, roll: -.1 });
    setCam([lerp(-70, -40, sm(k)), 22, -232], [0, 8, -300], F2(40, 58), t, .008);
  },
  search_sea(u, d, t) {
    seaSet("isDay", { shadow: 60, amp: .8 }); const x = flyX(u, -200, 14); poseBi(BIPL[0], x, 22, 0, Math.PI / 2, { roll: Math.sin(t * .6) * .1 });
    setCam([x - 16, 26, 7], [x + 30, 6, -4], F2(44, 62), t, .008);
  },
  desk_dead(u, d, t) {
    use(DESK); deskLight(0, -3000, 1.05); const k = sm(clamp(u / d));
    setCam(mix3([-1.4, 7.5, -2992], [-.6, 5.6, -2995.2], k), [-.3, 0, -2997.6], F2(36, 52), t, .003);
  },
  // ---- 06 the theories
  map_sink(u, d, t) {
    use(MAPT); deskLight(MX, -3000, 1.2); R_HOW.show(1); const k = ss(u, d * .35, d - 1);
    TOYE.g.visible = true; poseE(TOYE, MX + HOWL[0] - .6, lerp(.45, -.4, k), -3000 + HOWL[1] + .4, Math.PI / 2 + .3, { pitch: -k * .5, roll: k * .3, spin: k < .3 ? 1 : 0 }); TOYE.g.scale.setScalar(.06);
    RIPS.forEach((r, i) => { const a = (u - d * .5 - i * .5) / 1.6; r.visible = a > 0 && a < 1; r.scale.setScalar(1 + a * 3); r.material.opacity = (1 - a) * .9; r.position.set(HOWL[0] - .6, .04, HOWL[1] + .4); });
    setCam([MX + HOWL[0] - 2.4, F2(4.6, 6.2), -3000 + HOWL[1] + 4.0], [MX + HOWL[0] - .6, 0, -3000 + HOWL[1] + .3], F2(36, 52), t, .003);
  },
  map_line(u, d, t) {
    use(MAPT); deskLight(MX, -3000, 1.2); RING_H.visible = true; const k1 = ss(u, .4, d * .45), k2 = ss(u, d * .5, d - 1.2); R_LINE.show(k1); R_NIKU.show(k2); RING_N.visible = k2 > .95; RING_N.scale.setScalar(1 + Math.sin(t * 5) * .12);
    const c = mix3([HOWL[0], 0, HOWL[1]], [NIKUM[0], 0, NIKUM[1]], sm(k2)); setCam([MX + c[0] - 1.0, F2(6.4, 8.8), -3000 + c[2] + F2(4.2, 4.8)], [MX + c[0] + .2, 0, -3000 + c[2]], F2(36, 52), t, .003);
  },
  niku(u, d, t) {
    use(NIKU, SKYG); look("tropic"); clouds("tropic"); SHADOW_EXT = 24; GY = () => NG; seaOn(SEA_C.tropic, .5, undefined, undefined, { foam: .5 });
    const sx = NX + 55, sz = 9;
    showB(GALL, true); walkTo(GALL, [[sx - 10, sz - 2], [sx - 1.8, sz - .6]], clamp(u / (d * .8)), t); if (u > d * .8) standB(GALL, sx - 1.8, sz - .6, face(sx - 1.8, sz - .6, sx, sz), t, { lean: .2, hp: .3 }); faceB(GALL, { e: "open", b: "worry", m: "o" });
    WORK.forEach((F, i) => { showB(F, true); walkTo(F, [[sx - 13 - i * 1.6, sz - 3 + i * 2], [sx - 4.2 - i * 1.2, sz - 2 + i * 2.6]], clamp(u / (d * .8)), t); faceB(F, { e: "open", m: "flat" }); });
    const k = sm(clamp(u / d)); frame(mix3([sx - 16, 4.2, sz + 9], [sx - 9, 3.4, sz + 6.5], k), [sx - 3, NG + 1.6, sz - .5], F2(42, 60), t, .006, F2(-.12, 0), F2(.1, -.12)); keyOn(GALL, 1.2, 0xfff0dc, 2.0, .3, 0);
  },
  niku_bones(u, d, t) {
    use(NIKU, SKYG); look("tropic"); clouds("tropic"); SHADOW_EXT = 8; GY = () => NG; seaOn(SEA_C.tropic, .5);
    const sx = NX + 55, sz = 9; showB(GALL, true); standB(GALL, sx - 1.6, sz - .5, face(sx - 1.6, sz - .5, sx, sz), t, { lean: .35, hp: .35, a: [[.7, .1], [.7, .1]] }); faceB(GALL, { e: "open", b: "worry", m: "flat" });
    const k = sm(clamp(u / d)); if (PORT) setCam(mix3([sx + .35, NG + 6.6, sz + 5.0], [sx + .3, NG + 6.0, sz + 4.6], k), [sx + .2, NG, sz + 2.0], 46, t, .003); else setCam(mix3([sx + 2.4, NG + 3.6, sz + 4.6], [sx + 1.6, NG + 2.4, sz + 3.6], k), [sx + .3, NG + .2, sz + .8], F2(40, 56), t, .003); keyOn(GALL, 1.0, 0xfff0dc, 2.0, .3, 0);
  },
  reef(u, d, t) {
    use(NIKU, SKYG); look("theory"); clouds("theory"); SHADOW_EXT = 40; seaOn(SEA_C.theory, .6, undefined, undefined, { foam: .6 });
    poseE(EL, NX - 30, .22 + ON_GROUND.y, -30.5, .3, { gear: true, spin: 0, pitch: ON_GROUND.pitch });
    showB(AMELIA, true); GY = () => .22; standB(AMELIA, NX - 24.5, -27.5, face(NX - 24.5, -27.5, NX - 12, -23), t, { a: [[.2, .1], [.2, .1]], hy: -.45 }); faceB(AMELIA, { e: "open", b: "worry", m: "flat" });
    const k = sm(clamp(u / d)); setCam(mix3([NX - 7, 4.4, -24.5], [NX - 11, 3.8, -25.8], k), [NX - 27, 2.4, -29.2], F2(40, 58), t, .008); keyOn(AMELIA, 1.2, 0xfff0dc, 2.4, .4, 0);
  },
  map_japan(u, d, t) {
    use(MAPT); deskLight(MX, -3000, 1.2); RING_H.visible = true; const k = ss(u, .3, d - 1.2); R_JAP.show(k); RING_J.visible = k > .95; RING_J.scale.setScalar(1.2 + Math.sin(t * 5) * .12);
    const c = mix3([HOWL[0], 0, HOWL[1]], [JAL[0], 0, JAL[1]], sm(k)); setCam([MX + c[0] + .4, F2(6.6, 9), -3000 + c[2] + F2(4.4, 5)], [MX + c[0], 0, -3000 + c[2]], F2(36, 52), t, .003);
  },
  sonar(u, d, t) {
    use(SONAR); look("sonar"); SHADOW_EXT = 8; pl(PL[0], SX, 5, -2997, 2.5, 0x9affd0, 9);
    const r = ss(u, d - 2.6, d - 1.6); SCR2.material.opacity = r; SCAN.position.y = 4.45 + 1.3 - ((u * .45) % 1) * 2.6;
    SCR1.material.emissiveIntensity = .9 + Math.sin(t * 40) * .05; const k = sm(clamp(u / d));
    setCam(mix3([SX - 1.2, 5.2, -2992.5], [SX - .2, 4.6, -2995.8], k), [SX + .1, 4.45, -2999.1], F2(36, 52), t, .002);
  },
  dusk_sea(u, d, t) {
    seaSet("isDusk", { how: true, shadow: 120, amp: .55 }); birds(t); const a = lerp(.6, .3, sm(clamp(u / d)));
    setCam([Math.sin(a) * 160, 44 - u, Math.cos(a) * 160], [0, 0, 0], F2(38, 56), t, .008);
  },
  end(u, d, t) {
    seaSet("isNight", { how: true, shadow: 150, amp: .6 }); const a = lerp(.5, .3, sm(clamp(u / d)));
    setCam([Math.sin(a) * 150, 60, Math.cos(a) * 150], [0, 0, 0], F2(40, 58), t, .01); moonAt([-.4, .3, -1], 14); pl(PL[0], 0, 40, 40, 120, 0x9aaaff, 160);
  },
  // ---------------------------------------------------------------- the reel's own shots (9:16)
  r_hook(u, d, t) {
    inCockpit("isMorn", t, flyX(u, -560, 14)); amelia(t, { mic: ss(u, .5, 2.5), hy: -.3, f: { e: "wide", b: "worry", m: "flat" } });
    EL.g.updateMatrixWorld(true); const f = at(AMELIA), k = sm(clamp(u / d)); frame(EW(EL, lerp(-1.25, -1.1, k), 1.02, lerp(6.15, 5.95, k)), f, 62, t, .004, 0, -.02); keyOn(AMELIA, 1.8, 0xfff0dc, 1.2, .3, -.2);
  },
  r_takeoff(u, d, t) {                  // the reel's take-off: the camera runs beside the Electra down the strip and lifts with it
    fieldSet("tropic", { shadow: 30 }); clouds("tropic"); const k = clamp(u / d), z = lerp(-60, 210, k ** 1.5), p = z > 120 ? lerp(0, .06, ss(z, 120, 150)) : lerp(ON_GROUND.pitch, 0, ss(z, -60, -10)), y = gyE(z > 120 ? 0 : p) + Math.max(0, z - 120) * .05;
    poseE(EL, FX, y, z, 0, { gear: z < 175, pitch: p }); if (z < 60) dust(FX, 0, z - 9, 1, .3);
    setCam([FX - 15, 3.4 + Math.max(0, z - 120) * .035, z + 16 - k * 7], [FX, y + 1, z - 1], 56, t, .008);
  },
  r_itasca(u, d, t) { S2("itasca_wait")(u, d, t); },
  r_radio(u, d, t) { S2("o_radio")(u, d, t); },
  r_smoke(u, d, t) { S2("smoke")(u, d, t); },
  r_line(u, d, t) { if (u < d * .4) S2("ckpt_radio")(u + 4, d + 4, t); else S2("last_call")(u - d * .4 + d * .35 * 1.6, d * 1.6, t); },
  r_search(u, d, t) { S2("search_sea")(u, d, t); },
  r_niku(u, d, t) { if (u < d * .45) S2("map_line")(u * 1.6, d * .45 * 1.6, t); else S2("niku_bones")(u - d * .45, d * .55, t); },
  r_end(u, d, t) { S2("end")(u, d, t); },
  // ---- the YouTube thumbnail: Amelia in the cockpit, worried, microphone up, the empty sea through the window behind her
  thumb(u, d, t) {
    inCockpit("isMorn", 3, -500); amelia(3, { mic: 1, hy: -.25, f: { e: "wide", b: "worry", m: "o", noBlink: true } });
    EL.g.updateMatrixWorld(true); const f = at(AMELIA); frame(EW(EL, -1.2, 1.02, 6.1), f, 34, 3, 0, -.45, -.08); keyOn(AMELIA, 2.0, 0xfff0dc, 1.2, .3, -.2);
  },
};
for (const k in SHOTS) { const f = SHOTS[k]; SHOTS[k] = (u, d, t, c) => { f(u, d, t, c); SEA_U.uT.value = NOW; if (SEA_ANCHOR && SEA_W.visible) SEA_W.position.set(camera.position.x, SEA_W.position.y, camera.position.z); }; }
