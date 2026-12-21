
// ================================================================ TRUE FILE 02: FLIGHT 19 (five TBM Avengers out of NAS Fort Lauderdale, 5 Dec 1945)
// Sets, far apart in one world and shown one at a time: the open sea (around the origin; north is -z, east is +x) with the
// Bahamas islands, the Florida coast (x -700), a reef and the Banana River shore; the air station (x -1500), the briefing
// room (x -1700, z 300), the sea floor (x 3000), and the paper sets: the desk (z -3000), the map table (z -3040), the board
// room (x 60, z -3000) and Mrs Taylor's parlour (x 120, z -3000). Shots named r_* are the 9:16 reel's.

const PV = new THREE.Vector3();
const TONE_M = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .36, metalness: .06 });
const WRECK_M = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, metalness: 0 });
function tone(geo, cut, a, b) {                     // two-tone paint by height: a above `cut`, b below
  const p = geo.attributes.position, c = new Float32Array(p.count * 3), A = new THREE.Color(a), B = new THREE.Color(b);
  for (let i = 0; i < p.count; i++) { const k = p.getY(i) > cut ? A : B; c[i * 3] = k.r; c[i * 3 + 1] = k.g; c[i * 3 + 2] = k.b; }
  geo.setAttribute("color", new THREE.BufferAttribute(c, 3)); return geo;
}
const tmesh = (geo, parent, m = TONE_M) => { const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; parent.add(o); return o; };
function slab(pts, depth, parent, rot, pal, m) {        // a flat extruded shape (wings, fins), toned top / bottom after rotation
  const sh = new THREE.Shape(pts.map(([a, b]) => new THREE.Vector2(a, b)));
  const geo = new THREE.ExtrudeGeometry(sh, { depth, bevelEnabled: true, bevelThickness: .05, bevelSize: .05, bevelSegments: 1 }); geo.translate(0, 0, -depth / 2);
  geo.rotateX(rot[0]); geo.rotateY(rot[1]); geo.rotateZ(rot[2]);
  tone(geo, pal.cut ?? 0, pal.top, pal.bot); return tmesh(geo, parent, m);
}
const AW3 = (P, x, y, z) => P.body.localToWorld(PV.set(x, y, z)).toArray();          // a point on a plane (with its pitch and roll), in the world
const AG3 = (P, x, y, z) => P.g.localToWorld(PV.set(x, y, z)).toArray();             // a point in the plane's level frame (heading only)
function aCam(P, A, B, u, d, t, sh = 0, e = sm, lv = true) {                          // a camera move given in a plane's own frame
  P.g.updateMatrixWorld(true); const f = lv ? AG3 : AW3, k = e(clamp(u / d));
  setCam(f(P, ...mix3(A[0], B[0], k)), f(P, ...mix3(A[1], B[1], k)), lerp(A[2], B[2] ?? A[2], k), t, sh);
}

// ---------------------------------------------------------------- the TBM Avenger (nose toward +z; its port wing toward +x)
const GLASS_M = new THREE.MeshStandardMaterial({ color: 0xa8c4dc, transparent: true, opacity: .24, roughness: .05, metalness: .4, depthWrite: false, side: DS });
const DARKGLASS_M = new THREE.MeshStandardMaterial({ color: 0x18221e, roughness: .9 });
const PROPDISC_M = new THREE.MeshBasicMaterial({ color: 0x9aa4b0, transparent: true, opacity: .1, depthWrite: false, side: DS });
const starTex = pix(512, 256, (g, w, h) => {                     // the 1945 insignia: a white star in a blue disc, white bars, a blue outline
  g.fillStyle = "#1d2d5a"; g.fillRect(40, 92, w - 80, 72); g.beginPath(); g.arc(w / 2, h / 2, 118, 0, 7); g.fill();
  g.fillStyle = "#f2f2ec"; g.fillRect(52, 102, w - 104, 52);
  g.fillStyle = "#1d2d5a"; g.beginPath(); g.arc(w / 2, h / 2, 106, 0, 7); g.fill();
  g.fillStyle = "#f2f2ec"; g.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 40 : 104; g.lineTo(w / 2 + Math.cos(a) * r, h / 2 + Math.sin(a) * r); } g.fill();
});
starTex.premultiplyAlpha = false;
const STAR_M = new THREE.MeshStandardMaterial({ map: starTex, transparent: true, roughness: .5, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false });
const AV_PAL = { top: 0x2b4470, bot: 0xb8c4d0, cut: -.25 }, WR_PAL = { top: 0x56604c, bot: 0x6c6a56, cut: -.25 };
function makeAvenger(num, o = {}) {
  const wreck = !!o.wreck, pal = wreck ? WR_PAL : AV_PAL, M = wreck ? WRECK_M : TONE_M;
  const g = grp(WORLD), body = grp(g);
  const fus = (rF, rB, len, zc) => { const geo = new THREE.CylinderGeometry(rF, rB, len, 18); geo.rotateX(Math.PI / 2); geo.scale(1, 1.2, 1); geo.translate(0, 0, zc); tone(geo, pal.cut, pal.top, pal.bot); return tmesh(geo, body, M); };
  fus(1.15, 1.15, 5.8, 1.4); fus(1.15, .42, 5.6, -4.3);
  const cowl = new THREE.CylinderGeometry(1.24, 1.22, 1.35, 22); cowl.rotateX(Math.PI / 2); cowl.translate(0, .02, 4.95); tone(cowl, -10, wreck ? 0x4c5446 : 0x24385e, 0); tmesh(cowl, body, M);
  const ring = cyl(1.02, 1.02, .12, wreck ? 0x2a2e28 : 0x14161a, 0, .02, 5.66, 20, body); ring.rotation.x = Math.PI / 2;
  for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; const c = rb(.3, .3, .3, .08, wreck ? 0x3a3e36 : 0x5a5e66, Math.cos(a) * .7, .02 + Math.sin(a) * .7, 5.6, body, false); c.frustumCulled = false; }
  const prop = grp(body, 0, .02, 5.85);
  const spin = new THREE.Mesh(new THREE.ConeGeometry(.34, .7, 14), pm(wreck ? 0x5a5a4a : 0xe8e6de)); spin.rotation.x = Math.PI / 2; spin.position.z = .3; prop.add(spin);
  const blades = grp(prop);
  for (let i = 0; i < 3; i++) { const bl = grp(blades); bl.rotation.z = i * Math.PI * 2 / 3; const b = rb(.32, 2.05, .07, .04, wreck ? 0x3a3a30 : 0x1a1c20, 0, 1.15, 0, bl); b.rotation.y = .35; if (!wreck) rb(.33, .22, .08, .02, 0xe8c030, 0, 2.08, 0, bl, false).rotation.y = .35; if (wreck) bl.rotation.x = (hash(i + num.length) - .3) * .9; }
  const disc = new THREE.Mesh(new THREE.CircleGeometry(2.3, 32), PROPDISC_M); disc.position.z = .05; prop.add(disc); disc.visible = false;
  // the long greenhouse canopy (the pilot up front, the radioman behind), its frame, the ball turret
  const glass = new THREE.Mesh(rbg(1.78, 1.22, 4.5, .45), wreck ? DARKGLASS_M : GLASS_M); glass.position.set(0, 1.62, .45); glass.renderOrder = 2; body.add(glass);
  const FR = wreck ? 0x40463a : 0x22355a;
  for (const z of [2.62, 1.35, .3, -.8, -1.7]) { const f = rb(1.84, .06, .06, .025, FR, 0, 1.62, z, body, false); f.scale.y = 1; const a = rb(.06, 1.24, .06, .025, FR, .86, 1.62, z, body, false), b = rb(.06, 1.24, .06, .025, FR, -.86, 1.62, z, body, false); a.position.y = b.position.y = 1.62; f.position.y = 2.22; }
  for (const s of [-1, 1]) rb(.06, .06, 4.4, .025, FR, s * .62, 2.18, .45, body, false);
  const turret = new THREE.Mesh(new THREE.SphereGeometry(.72, 18, 12), wreck ? DARKGLASS_M : GLASS_M); turret.position.set(0, 1.55, -2.55); body.add(turret);
  const tr = new THREE.TorusGeometry(.72, .09, 6, 22); const trm = new THREE.Mesh(tr, pm(FR)); trm.rotation.x = Math.PI / 2; trm.position.set(0, 1.45, -2.55); body.add(trm);
  const gun = cyl(.05, .05, 1.1, 0x15161a, 0, 1.68, -3.3, 6, body); gun.rotation.x = Math.PI / 2 - .25;
  // the wings (mid-set, squared tips, a little dihedral), the tail
  for (const s of [-1, 1]) {
    const wg = grp(body, s * 1.0, -.38, .15); wg.rotation.z = s * .05;
    slab([[0, 1.55], [s * 6.9, .85], [s * 6.9, -.75], [0, -1.55]], .3, wg, [Math.PI / 2, 0, 0], pal, M);
    if (!wreck && s > 0) { const st = new THREE.Mesh(new THREE.PlaneGeometry(1.9, .95), STAR_M); st.rotation.set(-Math.PI / 2, 0, Math.PI); st.position.set(s * 4.6, .2, .05); st.renderOrder = 3; wg.add(st); }
    const tip = rb(.14, .14, .3, .05, 0, s * 6.95, 0, .7, wg, false); tip.material = em(s > 0 ? 0xff3030 : 0x30ff70, 0); tip.userData.nav = 1;
  }
  slab([[-5.7, 0], [-6.4, 2.9], [-7.3, 3.0], [-7.5, 0]], .2, body, [0, -Math.PI / 2, 0], { ...pal, cut: -10 }, M).position.y = .65;
  for (const s of [-1, 1]) slab([[0, -6.0], [s * 3.1, -6.7], [s * 3.1, -7.5], [0, -7.6]], .14, body, [Math.PI / 2, 0, 0], pal, M).position.y = .7;
  const tail = rb(.14, .14, .2, .05, 0, 0, 3.6, -7.35, body, false); tail.material = em(0xfff4e0, 0); tail.userData.nav = 1;
  const gear = grp(body);
  for (const s of [-1, 1]) { bx(.18, 1.5, .18, 0x7a828c, s * 2.6, -1.25, 1.25, gear); for (const d of [-.13, .13]) cyl(.56, .56, .2, 0x16161a, s * 2.6 + d, -1.95, 1.25, 16, gear).rotation.z = Math.PI / 2; }
  bx(.12, .7, .12, 0x7a828c, 0, -.85, -6.6, gear); cyl(.22, .22, .14, 0x16161a, 0, -1.22, -6.6, 12, gear).rotation.z = Math.PI / 2;
  // the side number and the star on the fuselage
  const rz = (z) => 1.15 - (-1.5 - z) / 5.6 * .73;
  const numM = new THREE.MeshStandardMaterial({ transparent: true, roughness: .5, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false });
  LATE.push([numM, wreck ? "plate" : `ft${num}`]);
  for (const s of [-1, 1]) {
    const n = new THREE.Mesh(new THREE.PlaneGeometry(2.0, .7), numM); n.position.set(s * (rz(-4.3) + .02), .15, -4.3); n.rotation.y = s * (Math.PI / 2) - .13 * s * -1; n.renderOrder = 3; body.add(n);
    if (!wreck) { const st = new THREE.Mesh(new THREE.PlaneGeometry(1.7, .85), STAR_M); st.position.set(s * (rz(-2.4) + .03), .05, -2.4); st.rotation.y = s * Math.PI / 2; st.renderOrder = 3; body.add(st); }
  }
  // a stand-in crew head for distant shots, and the seat a full figure sits in for close ones
  const seat = grp(body, 0, .26, 1.9);
  const crew = grp(body, 0, 0, 1.95);
  rb(.92, .5, .46, .07, 0x6a4a32, 0, 1.25, 0, crew); rb(.62, .56, .56, .1, 0xe0b088, 0, 1.78, 0, crew); rb(.7, .3, .62, .1, 0x5a3e2a, 0, 2.02, -.02, crew);
  const crew2 = grp(body, 0, 0, -.9); rb(.62, .56, .56, .1, 0xe0b088, 0, 1.74, 0, crew2); rb(.7, .3, .62, .1, 0x5a3e2a, 0, 1.98, -.02, crew2); rb(.92, .5, .46, .07, 0x8a7a5a, 0, 1.22, 0, crew2);
  // the cockpit: panel, the two compasses, a glow for night
  const panel = rb(1.45, .62, .14, .05, 0x1a1c20, 0, 1.45, 2.92, body, false);
  const pFace = new THREE.Mesh(new THREE.PlaneGeometry(1.36, .54), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: .7, roughness: .7 }));
  pFace.position.set(0, 1.45, 2.845); pFace.rotation.y = Math.PI; body.add(pFace); LATE.push([pFace.material, "panel", "emissiveMap"]);
  const comp = grp(body, -.3, 1.45, 2.835); const card = new THREE.Mesh(new THREE.CircleGeometry(.17, 28), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: .9 })); card.rotation.y = Math.PI; comp.add(card); LATE.push([card.material, "compass", "emissiveMap"]);
  const stb = grp(body, .36, 1.45, 2.833);
  const card2 = new THREE.Mesh(new THREE.CircleGeometry(.15, 24), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: .9 })); card2.rotation.y = Math.PI; stb.add(card2); LATE.push([card2.material, "compass", "emissiveMap"]);
  const nav = []; g.traverse((m) => { if (m.isMesh) { m.frustumCulled = false; if (m.userData.nav) nav.push(m); } });
  if (wreck) { for (let i = 0; i < 46; i++) { const z = -6 + hash(i * 3.1 + num.length) * 10, a = (hash(i * 5.7) - .5) * 2.4; const b = rb(.24 + hash(i) * .3, .14, .24 + hash(i * 2) * .3, .06, [0x8a8270, 0x6a7a5a, 0x9a8a6a][i % 3], Math.sin(a) * 1.0, Math.cos(a) * 1.15, z, body, false); b.frustumCulled = false; }
    gear.visible = false; }
  g.visible = false;
  return { g, body, prop, blades, disc, glass, gear, seat, crew, crew2, card, card2, nav, num };
}
const NUMS = ["28", "36", "3", "81", "117"];
const AV = NUMS.map((n) => makeAvenger(n));
const COXP = makeAvenger("74");
const WRECKS = ["a", "b", "c", "d", "e"].map((n) => makeAvenger(n, { wreck: true }));
function poseA(P, x, y, z, ry, o = {}) {        // o: pitch, roll, gear, spin (prop on), lights (night nav lights 0..1), crew
  P.g.visible = true; P.g.position.set(x, y, z); P.g.rotation.set(0, ry, 0);
  P.body.rotation.set(-(o.pitch ?? 0), 0, o.roll ?? 0, "YXZ");
  P.gear.visible = o.gear ?? false; P.crew.visible = o.crew ?? true; P.crew2.visible = o.crew ?? true;
  const sp = o.spin ?? 1; P.blades.rotation.z = -NOW * (sp ? 23 : 0) - P.num.length; P.disc.visible = sp > .5;
  const bl = o.lights ?? 0; P.nav.forEach((m, i) => (m.material.emissiveIntensity = bl * (i === 2 ? (Math.sin(NOW * 5 + x) > .3 ? 3 : .3) : 3)));
  const h = o.head ?? 0; P.card.rotation.z = h; P.card2.rotation.z = h * .8 + .4;
  P.g.updateMatrixWorld(true);
}
const ON_GROUND = { y: 2.29, pitch: .127 };
const FOFF = [[0, 0, 0], [9.5, -.7, -6.5], [-9.5, -.5, -7], [19, -1.2, -13.5], [-19, -1.0, -14]];
function formation(x, y, z, ry, t, o = {}) {      // all five, the leader (FT-28) at x,y,z, the others off its wings
  const n = o.n ?? 5, c = Math.cos(ry), s = Math.sin(ry);
  for (let i = 0; i < n; i++) {
    const [ox, oy, oz] = FOFF[i], sp = o.spread ?? 1, bob = Math.sin(t * 1.1 + i * 1.7) * .3, sw = Math.sin(t * .7 + i * 2.3) * .35;
    const lx = ox * sp + sw, lz = oz * sp;
    poseA(AV[i], x + lx * c + lz * s, y + oy + bob + (o.dy?.[i] ?? 0), z - lx * s + lz * c, ry + (o.yaw?.[i] ?? 0), { roll: (o.roll ?? 0) + Math.sin(t * .9 + i) * .03, pitch: o.pitch?.[i] ?? 0, lights: o.lights, head: o.head?.(i), crew: o.crew });
  }
}

// ---------------------------------------------------------------- the PBM Mariner flying boat (nose +z; waterline at y 0)
function makeMariner() {
  const g = grp(WORLD), body = grp(g), pal = { top: 0x2b4470, bot: 0xb8c4d0, cut: 1.0 };
  const hullG = new RoundedBoxGeometry(2.9, 3.4, 17, 3, .95); hullG.translate(0, 1.5, 0); tone(hullG, 1.0, pal.top, pal.bot); tmesh(hullG, body);
  const boomG = new RoundedBoxGeometry(1.7, 2.2, 10, 3, .6); boomG.translate(0, 0, 0); tone(boomG, -.3, pal.top, pal.bot); const boom = tmesh(boomG, body); boom.position.set(0, 2.8, -12); boom.rotation.x = .11;
  for (const [x, z] of [[-.5, 7.6], [.5, 7.6], [-1.0, 7.0], [1.0, 7.0]]) { const w = rb(.5, .34, .5, .08, 0, x, 2.75, z, body, false); w.material = em(0xffe2a8, 0); w.userData.win = 1; }
  for (let i = 0; i < 6; i++) for (const s of [-1, 1]) { const w = rb(.06, .28, .36, .05, 0, s * 1.46, 2.2, 4.4 - i * 1.4, body, false); w.material = em(0xffd9a0, 0); w.userData.win = 1; }
  const wing = (s) => {
    const inner = bx(4.9, .4, 3.4, pal.top, s * 3.55, 4.05, 1.0, body); inner.rotation.z = s * .42;
    const outer = bx(13, .36, 2.9, pal.top, s * 12.4, 5.05, .95, body); outer.material = pm(pal.top);
    const nac = new THREE.CylinderGeometry(.85, .75, 5.2, 16); nac.rotateX(Math.PI / 2); nac.translate(s * 5.9, 5.0, 1.8); tone(nac, -10, pal.top, 0); tmesh(nac, body);
    const p = grp(body, s * 5.9, 5.0, 4.55); const bl = grp(p); for (let i = 0; i < 3; i++) { const b2 = grp(bl); b2.rotation.z = i * 2.094; rb(.3, 1.9, .06, .04, 0x1a1c20, 0, 1.05, 0, b2).rotation.y = .3; }
    const disc = new THREE.Mesh(new THREE.CircleGeometry(2.1, 28), PROPDISC_M); p.add(disc); p.userData = { bl, disc };
    bx(.14, 2.8, .3, 0x8a96a4, s * 13.5, 3.5, 1.0, body); rb(.8, .7, 3.0, .3, pal.bot, s * 13.5, 1.95, 1.1, body);
    const tip = rb(.15, .15, .3, .05, 0, s * 18.9, 5.05, 1.0, body, false); tip.material = em(s > 0 ? 0xff3030 : 0x30ff70, 0); tip.userData.nav = 1;
    return p;
  };
  const props = [wing(1), wing(-1)];
  for (const s of [-1, 1]) { const h = bx(4.6, .26, 2.2, pal.top, s * 2.3, 4.3, -16.4, body); h.rotation.z = s * .26; const f = bx(.22, 3.4, 2.6, pal.top, s * 4.55, 5.5, -16.4, body); f.rotation.z = -s * .2; }
  const nav = []; g.traverse((m) => { if (m.isMesh) { m.frustumCulled = false; if (m.userData.nav || m.userData.win) nav.push(m); } });
  g.visible = false;
  return { g, body, props, nav };
}
const MAR = makeMariner();
function poseM(x, y, z, ry, o = {}) {
  MAR.g.visible = true; MAR.g.position.set(x, y, z); MAR.g.rotation.set(0, ry, 0); MAR.body.rotation.set(-(o.pitch ?? 0), 0, o.roll ?? 0, "YXZ");
  MAR.props.forEach((p, i) => { p.userData.bl.rotation.z = NOW * 21 + i; p.userData.disc.visible = true; });
  MAR.nav.forEach((m) => (m.material.emissiveIntensity = (m.userData.win ? 1.6 : 3) * (o.lights ?? 1)));
  MAR.g.updateMatrixWorld(true);
}

// ---------------------------------------------------------------- ships: the tanker Gaines Mills (a toy stand-in), a search destroyer
function makeTanker() {
  const g = grp(WORLD);
  const hull = new RoundedBoxGeometry(10, 7, 72, 3, .8); hull.translate(0, 2, 0); tone(hull, 0, 0x1e2024, 0x7a2a22); tmesh(hull, g);
  bx(9.4, .2, 70, 0x5a3a30, 0, 5.55, 0, g);
  for (let i = 0; i < 8; i++) cyl(.25, .25, 52, 0x8a8a80, -2 + (i % 2) * 4, 6.0, -4, 8, g).rotation.x = Math.PI / 2;
  const br = grp(g, 0, 5.5, 14); rb(8.4, 3.2, 5, .2, 0xe8e4d8, 0, 1.6, 0, br); rb(9.6, 2.4, 4.4, .2, 0xe8e4d8, 0, 4.2, 0, br); rb(13, .2, 3.0, .05, 0xd8d4c8, 0, 3.0, .2, br);
  for (let i = 0; i < 7; i++) { const w = bx(.8, .6, .1, 0, -3.6 + i * 1.2, 4.4, 2.22, br, false); w.material = em(0xffd8a0, 1.2); }
  const aft = grp(g, 0, 5.5, -28); rb(9, 4.4, 9, .3, 0xe8e4d8, 0, 2.2, 0, aft); cyl(1.2, 1.4, 5, 0x1a1a1e, 0, 6.5, -1.2, 14, aft); rb(2.6, .8, 2.9, .2, 0xb8302c, 0, 8.6, -1.2, aft);
  for (let i = 0; i < 4; i++) { const w = bx(.8, .6, .1, 0, -2.4 + i * 1.6, 3, 4.52, aft, false); w.material = em(0xffd8a0, 1.2); }
  bx(.3, 12, .3, 0x6a6a6a, 0, 11, 30, g); bx(.3, 9, .3, 0x6a6a6a, 0, 10, -6, g);
  const mast = rb(.3, .3, .3, .1, 0, 0, 17.2, 30, g, false); mast.material = em(0xfff4e0, 3);
  for (const s of [-1, 1]) for (let i = 0; i < 18; i++) bx(.08, .8, .08, 0x9a9a90, s * 4.6, 6.0, -34 + i * 4, g, false);
  for (const s of [-1, 1]) bx(.08, .08, 70, 0x9a9a90, s * 4.6, 6.4, 0, g, false);
  g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); g.visible = false; return g;
}
const TANKER = makeTanker();
function makeShip() {
  const g = grp(WORLD);
  const hull = new RoundedBoxGeometry(6.4, 4.4, 44, 3, .6); hull.translate(0, 1.0, 0); tone(hull, -.2, 0x7d8690, 0x4a5058); tmesh(hull, g);
  rb(5.6, .2, 40, .05, 0x6a6e70, 0, 3.25, 0, g);
  rb(4.4, 3.4, 7, .2, 0x8a939c, 0, 5, 8, g); rb(3.6, 1.8, 4.4, .2, 0x8a939c, 0, 7.4, 8.6, g); rb(4.6, .2, 2.2, .05, 0x7a838c, 0, 6.6, 11.4, g);
  for (const z of [1, -6]) cyl(.9, 1.0, 4, 0x6a7078, 0, 5.6, z, 12, g);
  for (const z of [16, -14]) { const tu = grp(g, 0, 3.6, z); rb(2.2, 1.0, 2.6, .3, 0x7a838c, 0, .5, 0, tu); cyl(.12, .12, 2.6, 0x4a4e52, 0, .6, 1.8, 6, tu).rotation.x = Math.PI / 2; }
  bx(.25, 9, .25, 0x5a5e62, 0, 9, 6.5, g); bx(3, .2, .2, 0x5a5e62, 0, 12, 6.5, g);
  for (const s of [-1, 1]) for (let i = 0; i < 12; i++) bx(.07, .7, .07, 0x9a9ea0, s * 2.85, 3.7, -20 + i * 3.6, g, false);
  g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); g.visible = false; return g;
}
const SHIPS = [makeShip(), makeShip()];
function makeSmallPlane(c = 0x2b4470) {             // search planes, far off
  const g = grp(WORLD); rb(1.6, 1.6, 10, .6, c, 0, 0, 0, g); bx(14, .3, 2.4, c, 0, -.1, .8, g); bx(5, .2, 1.4, c, 0, .4, -4.4, g); bx(.2, 2.0, 1.6, c, 0, 1.2, -4.4, g);
  cyl(.9, .9, .9, 0x1a1c24, 0, 0, 5, 14, g).rotation.x = Math.PI / 2;
  g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); g.visible = false; return g;
}
const SEARCHP = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => makeSmallPlane(i % 3 === 2 ? 0x8a8e94 : 0x2b4470));

// ---------------------------------------------------------------- the people
const SKIN = [0xf0c8a4, 0xd8a47c, 0xe8b890, 0xa8724c, 0xf2d2b4, 0xc8946a];
const LEATHER = 0x6a4428, KHAKI = 0xb8a47a, NAVY = 0x1e2a44;
const TAYLOR = makeBlock({ top: LEATHER, pants: KHAKI, shirt: 0xc8b88e, skin: 0xe8b890, hair: "none", shoe: 0x2a1e16, sleeve: LEATHER, seed: 19 });
const COX = makeBlock({ top: 0x5a3c24, pants: KHAKI, shirt: 0xc8b88e, skin: 0xd8a47c, hair: "none", shoe: 0x2a1e16, seed: 74 });
const STU = [0, 1, 2, 3, 4].map((i) => makeBlock({ top: [0x8a7a52, 0x6a4a30, 0x8a7a52, 0x7a5a3a, 0x8a7a52][i], pants: KHAKI, shirt: 0xc8b88e, skin: SKIN[(i + 1) % 6], hair: "short", hairC: [0x3a2a1a, 0x8a5a2a, 0x1a1a1a, 0x6a4a2a, 0xa08050][i], seed: 30 + i }));
const CREWM = [0, 1].map((i) => makeBlock({ top: 0x3a5a8a, pants: 0x2e4a72, skin: SKIN[i * 3], hair: "short", hairC: 0x3a2a1a, seed: 40 + i }));
const SAILOR = makeBlock({ top: 0x2a3444, coat: 0x2a3a4e, pants: 0x2a2e36, skin: 0xe0b088, hair: "short", hairC: 0x5a3a20, seed: 50 });
const DECK = [0, 1].map((i) => makeBlock({ top: 0x3a5a8a, pants: 0x2e4a72, skin: SKIN[i * 2 + 1], hair: "short", hairC: 0x2a1a10, seed: 51 + i }));
const MOTHER = makeBlock({ top: 0x8a6a5a, dress: 0x6a5a7a, pants: 0xe7c4a8, skin: 0xf0c8a4, hair: "bun", hairC: 0xa8a8a8, shoe: 0x2a2026, seed: 60 });
const OFF = [0, 1, 2].map((i) => makeBlock({ top: NAVY, pants: NAVY, shirt: 0xf2f0ea, tie: 0x14141a, lapel: 0x182238, pcap: 0x1a2236, skin: [0xe8b890, 0xd09a70, 0xf0c8a0][i], hair: "short", hairC: [0x6a6a6a, 0x2a2018, 0x5a4030][i], badge: 0xd8b04a, seed: 70 + i }));
function helmet(F, c = 0x5a3a22, gog = true) {     // a leather flying helmet with the goggles pushed up on top; the face stays clear
  const h = F.head, P = (w, hh, d, r, cc, x, y, z) => { const o = rb(w, hh, d, r, cc, x, y, z, h); o.frustumCulled = false; return o; };
  P(HW + .1, .24, HD + .1, .1, c, 0, HH + .03, -.01); P(HW + .1, HH * .7, .2, .08, c, 0, HH * .55, -HD / 2 - .04);
  for (const s of [-1, 1]) P(.08, HH * .62, HD * .7, .04, c, s * (HW / 2 + .045), HH * .5, -.07);
  if (gog) { P(HW + .14, .09, .14, .03, 0x2a2a2a, 0, HH + .1, HD / 2 - .04); for (const s of [-1, 1]) { const l = P(.2, .15, .08, .05, 0x8aa8b8, s * .16, HH + .12, HD / 2 + .02); l.material = pm(0x9ab8c8, { metalness: .5, roughness: .2 }); } }
}
[TAYLOR, COX, ...STU].forEach((F, i) => helmet(F, i === 1 ? 0x4a3020 : 0x5a3a22));
function dixie(F) { const o = rb(.5, .14, .46, .06, 0xf4f2ec, 0, HH + .07, 0, F.head); o.frustumCulled = false; const b = rb(.62, .06, .58, .03, 0xf4f2ec, 0, HH + .02, 0, F.head); b.frustumCulled = false; }
CREWM.forEach(dixie); DECK.forEach(dixie);
{ const o = rb(.68, .2, .62, .09, 0x3a3a42, 0, HH + .07, -.01, SAILOR.head); o.frustumCulled = false; }     // a knit watch cap
const STU_HELM = STU.map((F) => F.head.children.slice(-7));                                                 // students' helmets (off in the classroom)
const BINO = DECK.map((F) => { const b = grp(F.arm[1], 0, -.66, .25); rb(.3, .16, .3, .05, 0x16161a, -.18, 0, 0, b); rb(.3, .16, .3, .05, 0x16161a, .18, 0, 0, b); return b; });
const POINTER = rb(.05, .05, 1.3, .02, 0x6a4a2a, 0, -.7, .55, TAYLOR.arm[1]); POINTER.visible = false;
const PEN = rb(.04, .04, .32, .015, 0x1a1a22, 0, -.72, .12, MOTHER.arm[1]); PEN.visible = false;
const GLOVE = rb(.17, .2, .17, .05, LEATHER, 0, 0, 0, WORLD); GLOVE.visible = false;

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
function seaOn(c, amp, ax, az, o = {}) { SEA_W.visible = true; seaM.color.set(c); SEA_U.uAmp.value = amp; SEA_U.uFoam.value = o.foam ?? .45; SEA_W.position.set(ax ?? camera.position.x, o.y ?? 0, az ?? camera.position.z); SEA_ANCHOR = ax === undefined; }
let SEA_ANCHOR = false;

// ---------------------------------------------------------------- the open-sea set: clouds, the Bahamas islands, a reef, the Florida coast, the Banana River shore
const SEA = grp(WORLD);
const CL_DAY = cloudField(SEA, 70, [-900, 900], [96, 130], [-900, 900], 16, 0xf4f6f8, 3);
const CL_LOW = cloudField(SEA, 40, [-900, 900], [46, 62], [-900, 900], 11, 0xe8ecf0, 11);
const CL_DUSK = cloudField(SEA, 70, [-900, 900], [80, 120], [-900, 900], 18, 0x6a5a6a, 23);
const CL_STORM = cloudField(SEA, 60, [-900, 900], [62, 88], [-900, 900], 16, 0x2a2e3a, 31);
const CL_SETS = [CL_DAY, CL_LOW, CL_DUSK, CL_STORM];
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
const ISL = grp(SEA);
const shallowM = new THREE.MeshStandardMaterial({ color: 0x5ad0d0, transparent: true, opacity: .55, roughness: .25, depthWrite: false });
const ISLANDS = [[260, -40, 30, 9], [330, 10, 14, 5], [380, 60, 22, 7], [455, 110, 12, 4], [210, 70, 10, 3], [520, 170, 26, 8], [600, 240, 12, 4], [300, 160, 9, 3]];
const palmSpots = [];
ISLANDS.forEach(([x, z, r, np], i) => {
  const sand = new THREE.Mesh(new THREE.SphereGeometry(1, 18, 8, 0, 6.29, 0, Math.PI / 2), pm(0xe8d8a8, { roughness: .95, flatShading: true })); sand.scale.set(r, 1.6, r * (.45 + hash(i) * .3)); sand.position.set(x, -.2, z); sand.rotation.y = hash(i * 3) * 3; sand.receiveShadow = true; ISL.add(sand);
  const grass = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 8, 0, 6.29, 0, Math.PI / 2), pm(0x5a8a42, { roughness: .9, flatShading: true })); grass.scale.set(r * .72, 1.9, r * .72 * (.45 + hash(i) * .3)); grass.position.set(x, -.1, z); grass.rotation.y = sand.rotation.y; ISL.add(grass);
  const sh = new THREE.Mesh(new THREE.CircleGeometry(r * 1.9, 30), shallowM); sh.rotation.x = -Math.PI / 2; sh.scale.y = .45 + hash(i) * .3 + .3; sh.position.set(x, .7, z); sh.rotation.z = sand.rotation.y; ISL.add(sh);
  for (let k = 0; k < np; k++) { const a = hash(i * 11 + k) * 6.28, rr = hash(i * 13 + k) * r * .45; palmSpots.push([x + Math.cos(a) * rr, z + Math.sin(a) * rr * .5, .9 + hash(k + i) * .5, 1.0]); }
});
palmField(ISL, palmSpots, { seed: 2 });
const REEF = grp(SEA, -80, 0, 30);
for (let i = 0; i < 9; i++) { const s = new THREE.Mesh(new THREE.CircleGeometry(8 + hash(i) * 14, 24), shallowM); s.rotation.x = -Math.PI / 2; s.scale.y = .5 + hash(i * 3) * .5; s.position.set((hash(i * 5) - .5) * 70, .75, (hash(i * 7) - .5) * 40); REEF.add(s); }
const SPLASH = grp(REEF); { const m = new THREE.MeshStandardMaterial({ color: 0xf4f8fa, transparent: true, opacity: .9, roughness: .6 }); for (let i = 0; i < 7; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.6 + hash(i) * .5, 4 + hash(i * 3) * 3, 7, 1, true), m); c.position.set((hash(i * 5) - .5) * 2.5, 2, (hash(i * 7) - .5) * 2.5); c.rotation.set((hash(i) - .5) * .5, 0, (hash(i * 2) - .5) * .5); SPLASH.add(c); } SPLASH.userData.m = m; }
const COAST = grp(SEA, -700, 0, 0);
{ plane(60, 2400, pm(0xe8d8a8, { roughness: .95 }), -20, .9, 0, -Math.PI / 2, 0, COAST); plane(800, 2400, pm(0x5a8a42, { roughness: .95 }), -450, 1.1, 0, -Math.PI / 2, 0, COAST);
  const TOWN = new THREE.InstancedMesh(rbg(1, 1, 1, .08), pm(0xffffff, { roughness: .7 }), 420), col = new THREE.Color();
  for (let i = 0; i < 420; i++) { const x = -70 - hash(i * 3.3) * 220, z = (hash(i * 5.1) - .5) * 1600, h = 3 + hash(i * 7.7) * 7; M4.compose(PP.set(x, 1 + h / 2, z), Q.identity(), SC.set(6 + hash(i) * 8, h, 6 + hash(i * 2) * 8)); TOWN.setMatrixAt(i, M4);
    TOWN.setColorAt(i, col.set([0xf0e8d8, 0xe8d0b0, 0xd8e0e8, 0xf0d8c8, 0xc8d8c0][i % 5])); }
  TOWN.frustumCulled = false; TOWN.castShadow = TOWN.receiveShadow = true; COAST.add(TOWN);
  const cs = []; for (let i = 0; i < 90; i++) cs.push([-30 - hash(i * 2.2) * 30, (hash(i * 4.4) - .5) * 1500, 1.2 + hash(i) * .6, 1.0]); palmField(COAST, cs, { seed: 5 });
}
const SHORE = grp(SEA, 0, 0, -1200);                    // the Banana River at night: a dark shore with a row of lights
{ plane(1200, 300, pm(0x1a2418, { roughness: 1 }), 0, 1.0, -170, -Math.PI / 2, 0, SHORE);
  const lm = em(0xffd08a, 2.6); lm.fog = false; const L = new THREE.InstancedMesh(new THREE.BoxGeometry(.8, .6, .8), lm, 140);
  for (let i = 0; i < 140; i++) { M4.compose(PP.set(-300 + i * 4.3 + (hash(i) - .5) * 2, 1.6 + hash(i * 3) * 2, -32 - hash(i * 5) * 30), Q.identity(), SC.set(1, 1, 1)); L.setMatrixAt(i, M4); }
  L.frustumCulled = false; SHORE.add(L);
  for (let i = 0; i < 24; i++) { const b = bx(10 + hash(i) * 14, 4 + hash(i * 2) * 6, 10, 0x2a3028, -260 + i * 22, 3, -60 - hash(i * 3) * 20, SHORE, false); b.frustumCulled = false; }
  const bea = rb(1, 1, 1, .2, 0, 30, 14, -45, SHORE, false); bea.material = em(0xff3030, 3); bx(1, 13, 1, 0x3a3a3a, 30, 7, -45, SHORE, false);
}
const FLAMES = grp(SEA);                                 // flames and a fuel slick on the night water
const flameM = new THREE.MeshBasicMaterial({ color: 0xffb040, transparent: true, opacity: .9, depthWrite: false, blending: THREE.AdditiveBlending });
const flameM2 = new THREE.MeshBasicMaterial({ color: 0xff5a1a, transparent: true, opacity: .8, depthWrite: false, blending: THREE.AdditiveBlending });
const FL = []; for (let i = 0; i < 16; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.9 + hash(i) * 1.2, 3 + hash(i * 3) * 4, 6), i % 3 ? flameM : flameM2); c.position.set((hash(i * 5) - .5) * 14, 2, (hash(i * 7) - .5) * 8); FLAMES.add(c); FL.push(c); }
const SLICK = new THREE.Mesh(new THREE.CircleGeometry(16, 30), new THREE.MeshStandardMaterial({ color: 0x0a0a0c, roughness: .05, metalness: .6, transparent: true, opacity: .8 })); SLICK.rotation.x = -Math.PI / 2; SLICK.scale.y = .6; SLICK.position.y = 1.3; FLAMES.add(SLICK);
const SMOKE = []; { const m = new THREE.MeshStandardMaterial({ color: 0x1a1a1e, transparent: true, opacity: .55, roughness: 1, depthWrite: false }); for (let i = 0; i < 14; i++) { const s = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 1), m); FLAMES.add(s); SMOKE.push(s); } }
function burn(t, k = 1) {
  FL.forEach((c, i) => { const f = .7 + .3 * Math.sin(t * (7 + i) + i * 2) + .2 * hash(Math.floor(t * 12) + i); c.scale.set(k, f * k, k); c.position.y = 1.3 + f * k * 1.6; });
  SMOKE.forEach((s, i) => { const ph = ((t * .18 + hash(i)) % 1); s.position.set((hash(i * 3) - .5) * 10 + ph * 6, 4 + ph * 26, (hash(i * 5) - .5) * 6 - ph * 4); s.scale.setScalar((2 + ph * 7) * k); });
}
const SPRAY = []; { const m = new THREE.MeshStandardMaterial({ color: 0xe8eef2, transparent: true, opacity: .7, roughness: .8, depthWrite: false }); for (let i = 0; i < 36; i++) { const s = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), m); s.visible = false; WORLD.add(s); SPRAY.push(s); } }
function spray(P, k, t) {                               // white water thrown up behind the Mariner's hull
  SPRAY.forEach((s, i) => { const ph = ((t * 1.6 + hash(i)) % 1), side = i % 2 ? 1 : -1; s.visible = k > .02; const p = P.body.localToWorld(PV.set(side * (1.6 + ph * 5), .4 + Math.sin(ph * Math.PI) * 2.4 * k, 4 - ph * 16)); s.position.copy(p); s.scale.setScalar((.5 + ph * 1.6) * k); });
}

// ---------------------------------------------------------------- NAS Fort Lauderdale (x -1500): the apron, a runway, the hangar, the tower, palms
const BX = -1500;
const BASE = grp(WORLD, BX, 0, 0);
{ const conc = pix(256, 256, (g, w, h) => { g.fillStyle = "#c4bdb0"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(90,80,70,.25)"; g.fillRect(0, 0, w, 3); g.fillRect(0, 0, 3, h); for (let k = 0; k < 400; k++) { g.fillStyle = `rgba(80,70,60,${hash(k) * .12})`; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 3, 3); } });
  plane(1600, 1600, pm(0x6a9a52, { roughness: .95 }), -200, -.02, 0, -Math.PI / 2, 0, BASE);
  plane(240, 120, new THREE.MeshStandardMaterial({ map: rep(conc, 24, 12), roughness: .8 }), 0, 0, -10, -Math.PI / 2, 0, BASE);
  plane(700, 22, pm(0x4a4a4c, { roughness: .7 }), 80, .01, 70, -Math.PI / 2, 0, BASE);
  for (let i = -30; i <= 30; i++) bx(6, .02, .5, 0xf0f0e8, 80 + i * 11, .02, 70, BASE, false);
  plane(30, 40, pm(0x4a4a4c, { roughness: .7 }), 40, .012, 45, -Math.PI / 2, 0, BASE);
  plane(400, 1600, pm(0xe8d8a8, { roughness: .95 }), 560, -.03, 0, -Math.PI / 2, 0, BASE);
}
const HANGAR = grp(BASE, -60, 0, -62);
{ const roof = new THREE.CylinderGeometry(22, 22, 50, 28, 1, false, -Math.PI / 2, Math.PI); roof.rotateZ(Math.PI / 2); roof.rotateY(Math.PI / 2); roof.scale(1, .55, 1);
  const r = new THREE.Mesh(roof, pm(0xb8bcc0, { roughness: .5, metalness: .2 })); r.position.y = 10; r.castShadow = r.receiveShadow = true; HANGAR.add(r);
  bx(44, 10, 50, 0xd8d0c0, 0, 5, 0, HANGAR); bx(30, 9, .4, 0x2a2a2e, 0, 4.5, 25.1, HANGAR);
  for (let i = 0; i < 4; i++) bx(7.4, 8.6, .3, 0x9aa0a6, -11 + i * 7.4 + (i < 2 ? -6 : 6), 4.5, 25.3, HANGAR);
  const sg = plane(30, 3.2, pm(0xffffff, { name: "nas" }), 0, 12.2, 25.4, 0, 0, HANGAR); LATE.push([sg.material, "nas"]); }
const TOWERB = grp(BASE, 60, 0, -50); bx(5, 16, 5, 0xe8e0d0, 0, 8, 0, TOWERB); bx(8, 3.6, 8, 0x34383e, 0, 17.8, 0, TOWERB); { const tw = bx(8.2, 2.2, 8.2, 0, 0, 17.9, 0, TOWERB, false); tw.material = pm(0x9ac8d8, { metalness: .4, roughness: .1 }); } bx(8.8, .4, 8.8, 0xc8c0b0, 0, 19.8, 0, TOWERB);
const FLAG = grp(BASE, 20, 0, -40); cyl(.15, .2, 18, 0xe8e8e8, 0, 9, 0, 8, FLAG); { const f = plane(4, 2.4, pm(0xffffff, { side: DS }), 2.05, 16.6, 0, 0, 0, FLAG); LATE.push([f.material, "flag"]); FLAG.userData.f = f; }
{ const ps = []; for (let i = 0; i < 26; i++) { const a = i < 14 ? [-120 + i * 16, -30 - hash(i) * 6] : [100 + (i - 14) * 12 + hash(i) * 4, -40 - hash(i * 2) * 20]; ps.push([a[0], a[1], 1.6 + hash(i * 3) * .6, 0]); } for (let i = 0; i < 20; i++) ps.push([150 + hash(i) * 260, 120 + hash(i * 3) * 80, 1.5 + hash(i) * .5, 0]); palmField(BASE, ps, { seed: 9 }); }
const JEEP = grp(BASE, 30, 0, 18); rb(3.4, 1.0, 1.8, .2, 0x4a5a3a, 0, .85, 0, JEEP); rb(.1, .7, 1.7, .05, 0x3a4a2a, .9, 1.6, 0, JEEP); for (const [x, z] of [[-1.1, -.9], [1.1, -.9], [-1.1, .9], [1.1, .9]]) cyl(.4, .4, .3, 0x16161a, x, .4, z, 12, JEEP).rotation.x = Math.PI / 2;

// ---------------------------------------------------------------- the briefing room (x -1700, z 300)
const RX = -1700, RZ = 300;
const BRIEF = grp(WORLD, RX, 0, RZ);
roomB(BRIEF, 20, 16, 5.2, { floor: pm(0x8a7058, { roughness: .6 }), wall: pm(0xe2dccb), ceil: pm(0xece6d8) });
const chalk = plane(10, 4, pm(0xffffff, { name: "chalk", roughness: .9 }), 0, 2.8, -7.92, 0, 0, BRIEF); LATE.push([chalk.material, "chalk"]); bx(10.4, .2, .3, 0x6a4a2a, 0, .72, -7.85, BRIEF); bx(10.6, 4.4, .1, 0x5a3a22, 0, 2.8, -7.99, BRIEF, false);
const winB = plane(3.2, 2.4, em(0xfff6e0, 1.3), 9.95, 3, -2, 0, -Math.PI / 2, BRIEF); const winB2 = plane(3.2, 2.4, em(0xfff6e0, 1.3), 9.95, 3, 3, 0, -Math.PI / 2, BRIEF);
const CHAIRS = []; for (let r = 0; r < 2; r++) for (let i = 0; i < 4; i++) { const c = grp(BRIEF, -4.5 + i * 3, 0, -2.2 + r * 2.6); rb(1.2, .14, 1.1, .05, 0x7a5a3a, 0, .62, 0, c); rb(1.2, 1.0, .12, .05, 0x7a5a3a, 0, 1.15, .52, c); bx(.1, .62, .1, 0x3a2a1a, -.5, .31, -.45, c); bx(.1, .62, .1, 0x3a2a1a, .5, .31, -.45, c); bx(.1, .62, .1, 0x3a2a1a, -.5, .31, .45, c); bx(.1, .62, .1, 0x3a2a1a, .5, .31, .45, c); CHAIRS.push(c); }
rb(2.2, 1.1, 1.0, .06, 0x6a4a2a, -3.8, .55, -6.2, BRIEF);
const MAPW = plane(4, 3, pm(0xffffff, { name: "mapwall" }), -7.6, 2.9, -7.9, 0, 0, BRIEF); LATE.push([MAPW.material, "mapwall"]);

// ---------------------------------------------------------------- the paper sets: the desk, the map table, the board room, Mrs Taylor's parlour
const DESK = deskB(WORLD, 0, -3000, 18, 11);
const DOCS = {};
for (const [k, w, h, x, z, rz] of [["report", 3.0, 4.0, -4.6, -1.2, .05], ["news", 3.4, 4.4, 4.4, -1.4, -.04], ["mag", 2.8, 3.8, -.2, -1.0, .03], ["file", 2.8, 3.6, -.4, 2.6, -.06],
  ["photo", 2.6, 1.9, 4.8, 2.9, .08], ["telegram", 2.6, 1.6, -5.0, 3.0, -.1]]) { DOCS[k] = sheet(DESK, w, h, k, x, .012 + hash(x) * .004, z, rz); DOCS[k].userData.wh = [w, h]; }
const LAMPD = lampB(DESK, 7.6, 0, -3.8); LAMPD.scale.setScalar(2.2);
const MAPT = grp(WORLD, 0, 0, -3040);
bx(14, .5, 9.6, 0x3a2414, 0, -.26, 0, MAPT);
sheet(MAPT, 13, 9, "map", 0, .01, 0, 0);
const MW = 1820, MH = 1260, mxz = (px, py) => [(px / MW - .5) * 13, (py / MH - .5) * 9];
const ROUTE_PLAN = routeB(MAPT, [[715, 490], [1030, 503], [1406, 510], [1318, 109], [715, 490]].map((p) => mxz(...p)), { c: 0x2a4a8a, w: .07 });
const ROUTE_WANDER = routeB(MAPT, [[715, 490], [1030, 503], [1250, 508], [1318, 300], [1150, 262], [1255, 190], [1110, 140], [1230, 70], [1290, 6]].map((p) => mxz(...p)), { c: 0xe8463c, w: .09 });
const RING = (c) => { const m = new THREE.Mesh(new THREE.RingGeometry(.62, .78, 44), new THREE.MeshBasicMaterial({ color: c, transparent: true })); m.rotation.x = -Math.PI / 2; MAPT.add(m); return m; };
const RING_KEYS = RING(0xffc23a), RING_BAH = RING(0xe8463c);
{ const a = mxz(420, 935), b = mxz(1260, 330); RING_KEYS.position.set(a[0], .03, a[1]); RING_KEYS.scale.set(1.6, 1, 1); RING_BAH.position.set(b[0], .03, b[1]); RING_BAH.scale.set(1.5, 1, 1); }
const TOYA = makeAvenger("t"); TOYA.g.traverse((m) => (m.castShadow = false));
const BOARD = grp(WORLD, 60, 0, -3000);
roomB(BOARD, 18, 14, 5.4, { floor: pm(0x5a4a3a, { roughness: .5 }), wall: pm(0xcfc8b4), ceil: pm(0xdcd6c8) });
rb(8.4, .2, 2.4, .04, 0x4a3020, 0, 1.4, -1.6, BOARD); bx(8.6, 1.3, .1, 0x3a2414, 0, .7, -.42, BOARD);
for (let i = 0; i < 3; i++) { const c = grp(BOARD, -2.8 + i * 2.8, 0, -3.2); rb(1.3, .16, 1.2, .05, 0x3a2414, 0, .7, 0, c); rb(1.3, 1.8, .16, .05, 0x3a2414, 0, 1.6, -.6, c); }
const BOARDDOC = sheet(BOARD, .9, 1.2, "report", 0, 1.52, -1.2, .05);
const EMB = plane(2.2, 2.2, pm(0xffffff, { name: "anchor" }), 0, 3.6, -6.95, 0, 0, BOARD); LATE.push([EMB.material, "anchor"]);
const FLAGSTD = grp(BOARD, 5.6, 0, -5.8); cyl(.06, .06, 3.6, 0xd8b04a, 0, 1.8, 0, 8, FLAGSTD); { const f = plane(1.6, 1.0, pm(0xffffff, { side: DS }), .82, 3.0, 0, 0, 0, FLAGSTD); LATE.push([f.material, "flag"]); }
const PARL = grp(WORLD, 120, 0, -3000);
{ const wp = pix(256, 256, (g, w, h) => { g.fillStyle = "#c8b49a"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(140,90,70,.25)"; for (let i = 0; i < 8; i++) g.fillRect(i * 32, 0, 10, h); for (let k = 0; k < 40; k++) { g.fillStyle = "rgba(120,80,60,.25)"; g.beginPath(); g.arc((k % 8) * 32 + 21, Math.floor(k / 8) * 52 + 26, 5, 0, 7); g.fill(); } });
  roomB(PARL, 14, 12, 4.6, { floor: pm(0x6a4a32, { roughness: .5 }), wall: new THREE.MeshStandardMaterial({ map: rep(wp, 6, 2), roughness: .8 }), ceil: pm(0xe8e0d0) }); }
rb(4.2, .14, 2.2, .04, 0x5a3a22, 0, 1.45, -1.0, PARL); for (const [x, z] of [[-1.9, -1.9], [1.9, -1.9], [-1.9, -.1], [1.9, -.1]]) bx(.14, 1.4, .14, 0x4a2e1a, x, .7, z, PARL);
const PCHAIR = grp(PARL, -.4, 0, .5); rb(1.2, .14, 1.1, .05, 0x5a3a22, 0, .62, 0, PCHAIR); rb(1.2, 1.3, .14, .05, 0x5a3a22, 0, 1.3, .52, PCHAIR);
const LETTERS = []; for (let i = 0; i < 4; i++) LETTERS.push(sheet(PARL, .7, .95, "letter", -1.4 + i * .55, 1.53 + i * .003, -1.0 + (hash(i) - .5) * .3, (hash(i * 3) - .5) * .5));
const PFRAME = grp(PARL, 1.4, 1.52, -.55); rb(.9, 1.15, .08, .03, 0x7a5a2a, 0, .55, 0, PFRAME); { const ph = plane(.72, .96, pm(0xffffff, { name: "portrait" }), 0, .55, .045, 0, 0, PFRAME); LATE.push([ph.material, "portrait"]); } PFRAME.rotation.set(0, 2.81, 0); PFRAME.scale.setScalar(.85);
const PLAMP = lampB(PARL, -1.6, 1.52, -1.7); PLAMP.scale.setScalar(1.3);
const winPs = plane(2.6, 1.8, em(0xdce8f0, 1.0), 0, 2.6, -5.95, 0, 0, PARL); bx(2.9, .14, .2, 0xf2ece0, 0, 3.55, -5.9, PARL); bx(3.0, .12, .4, 0xf2ece0, 0, 1.65, -5.82, PARL); for (const x of [-1.38, 0, 1.38]) bx(.12, 1.9, .2, 0xf2ece0, x, 2.6, -5.9, PARL); bx(2.8, .08, .16, 0xf2ece0, 0, 2.6, -5.9, PARL);

// ---------------------------------------------------------------- the sea floor (x 3000): sand, rocks, weed, light from above, five wrecks
const SB = 3000;
const BED = grp(WORLD, SB, 0, 0);
const GYb = (x, z) => .8 * Math.sin(x * .07 + 1) * Math.cos(z * .06) + .35 * Math.sin(x * .19 + z * .13);
{ const geo = new THREE.PlaneGeometry(260, 260, 90, 90); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, GYb(p.getX(i), p.getZ(i))); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, pm(0xc8b890, { roughness: 1, flatShading: true })); m.receiveShadow = true; BED.add(m); }
const ROCKS = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), pm(0x6a6a60, { roughness: 1, flatShading: true }), 90);
for (let i = 0; i < 90; i++) { const x = (hash(i * 2.3) - .5) * 160, z = (hash(i * 4.1) - .5) * 160; M4.compose(PP.set(x, GYb(x, z), z), Q.setFromAxisAngle(ZAX, hash(i) * 3), SC.set(.6 + hash(i) * 2, .5 + hash(i * 3) * 1.2, .6 + hash(i * 5) * 2)); ROCKS.setMatrixAt(i, M4); }
ROCKS.frustumCulled = false; ROCKS.castShadow = ROCKS.receiveShadow = true; BED.add(ROCKS);
const WEED = []; for (let i = 0; i < 70; i++) { const x = (hash(i * 6.1) - .5) * 90, z = (hash(i * 7.3) - .5) * 90; const w = grp(BED, x, GYb(x, z), z); const h = 1.2 + hash(i) * 2.4; rb(.18, h, .1, .04, [0x3a6a3a, 0x5a7a2a, 0x2a5a4a][i % 3], 0, h / 2, 0, w, false); w.userData.ph = hash(i * 9) * 6; WEED.push(w); }
const RAYS = []; { const m = new THREE.MeshBasicMaterial({ color: 0x9ae0e8, transparent: true, opacity: .07, depthWrite: false, blending: THREE.AdditiveBlending, side: DS }); for (let i = 0; i < 10; i++) { const r = new THREE.Mesh(new THREE.PlaneGeometry(4 + hash(i) * 5, 60), m); r.position.set((hash(i * 3) - .5) * 60, 28, (hash(i * 5) - .5) * 50); r.rotation.set(0, hash(i) * 3, .25); BED.add(r); RAYS.push(r); } }
const SNOW = new THREE.InstancedMesh(new THREE.BoxGeometry(.05, .05, .05), new THREE.MeshBasicMaterial({ color: 0xd8f0f0, transparent: true, opacity: .6 }), 500); SNOW.frustumCulled = false; scene.add(SNOW); SNOW.visible = false;
function marineSnow(t) {
  SNOW.visible = true; const cx = camera.position.x, cy = camera.position.y, cz = camera.position.z;
  for (let i = 0; i < 500; i++) { const y = (((hash(i * 1.3) * 16 - t * .3) % 16) + 16) % 16 - 8; PP.set(cx + (hash(i * 2.7) - .5) * 16 + Math.sin(t * .4 + i) * .3, cy + y, cz + (hash(i * 3.9) - .5) * 16); M4.compose(PP, Q.identity(), SC.set(1, 1, 1)); SNOW.setMatrixAt(i, M4); }
  SNOW.instanceMatrix.needsUpdate = true;
}
const FISH = new THREE.InstancedMesh(rbg(.5, .26, .14, .06), pm(0xd8c870, { roughness: .4 }), 40); FISH.frustumCulled = false; BED.add(FISH);
function fishSchool(t, cx, cy, cz) { for (let i = 0; i < 40; i++) { const a = t * .35 + hash(i) * 1.2, r = 6 + hash(i * 3) * 3; PP.set(cx + Math.cos(a) * r, cy + (hash(i * 5) - .5) * 2.5 + Math.sin(t + i) * .2, cz + Math.sin(a) * r * .6); Q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), -a); M4.compose(PP, Q, SC.set(1, 1, 1)); FISH.setMatrixAt(i, M4); } FISH.instanceMatrix.needsUpdate = true; }
const WPOS = [[0, 0, .4, .05, .02], [-22, -14, -.9, -.03, .12], [18, -20, 2.2, .04, -.08], [-8, -34, 1.1, -.06, .05], [30, 6, -2.5, .03, .1]];
function placeWrecks() { WRECKS.forEach((P, i) => { const [x, z, ry, pt, rl] = WPOS[i]; const y = GYb(x, z) + 1.55; poseA(P, SB + x, y, z, ry, { pitch: pt, roll: rl, spin: 0, crew: false }); }); }
const ROV = grp(WORLD); rb(1.6, 1.0, 2.0, .2, 0xe8a020, 0, 0, 0, ROV); rb(1.7, .2, 2.1, .05, 0x2a2a2e, 0, .55, 0, ROV); { const l = rb(.3, .3, .1, .08, 0, -.5, -.1, 1.02, ROV, false); l.material = em(0xfff4e0, 3); const l2 = rb(.3, .3, .1, .08, 0, .5, -.1, 1.02, ROV, false); l2.material = em(0xfff4e0, 3); } ROV.visible = false;

const SETS = [SEA, BASE, BRIEF, DESK, MAPT, BOARD, PARL, BED];
const use = (...g) => g.forEach((s) => (s.visible = true));

// ---------------------------------------------------------------- the canvas textures (made after the fonts load)
function sketchPilot(g, x, y, s) {           // a pencil sketch of the blocky pilot: a helmet with goggles on top, a jacket collar
  g.save(); g.translate(x, y); g.scale(s, s); g.lineWidth = 3; g.strokeStyle = "#2a2622"; g.fillStyle = "rgba(40,36,32,.08)";
  g.beginPath(); g.roundRect(-70, -80, 140, 130, 22); g.fill(); g.stroke();
  g.fillStyle = "rgba(70,50,30,.6)"; g.beginPath(); g.roundRect(-80, -104, 160, 52, 18); g.fill(); g.fillStyle = "rgba(120,150,170,.8)"; for (const s2 of [-1, 1]) { g.beginPath(); g.roundRect(s2 * 30 - 22, -100, 44, 26, 8); g.fill(); }
  g.fillStyle = "#2a2622"; for (const s2 of [-1, 1]) { g.beginPath(); g.ellipse(s2 * 28, -18, 7, 10, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(s2 * 40, -38); g.lineTo(s2 * 16, -36); g.stroke(); }
  g.beginPath(); g.arc(0, 14, 14, .2 * Math.PI, .8 * Math.PI); g.stroke();
  g.beginPath(); g.moveTo(-90, 140); g.lineTo(-66, 60); g.lineTo(66, 60); g.lineTo(90, 140); g.stroke(); g.beginPath(); g.moveTo(-40, 60); g.lineTo(-10, 100); g.moveTo(40, 60); g.lineTo(10, 100); g.stroke();
  g.restore();
}
function TEXTURES(T) {
  const TYPE = (s) => `700 ${s}px JBMono, monospace`, SERIF = (s) => `${s}px ISerif, serif`;
  for (const n of [...NUMS, "74", "t"]) T[`ft${n}`] = txt(`ft${n}`, 512, 180, (g, w, h) => { g.fillStyle = "#f2f2ec"; g.font = FONT(800, 128); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(n === "t" ? "" : `FT-${n}`, w / 2, h / 2 + 6); });
  T.plate = txt("plate", 512, 180, (g, w, h) => { g.strokeStyle = "rgba(210,205,180,.6)"; g.lineWidth = 16; g.lineCap = "round"; for (const [a, b, c, d2] of [[60, 50, 60, 140], [100, 50, 150, 50], [210, 60, 240, 140], [300, 130, 330, 50], [380, 50, 380, 140]]) { g.beginPath(); g.moveTo(a, b); g.lineTo(c, d2); g.stroke(); } g.fillStyle = "rgba(110,120,90,.9)"; for (let k = 0; k < 70; k++) { g.beginPath(); g.arc(hash(k) * w, hash(k * 3) * h, 8 + hash(k * 5) * 22, 0, 7); g.fill(); } });
  T.compass = txt("compass", 256, 256, (g, w, h) => { g.fillStyle = "#101214"; g.fillRect(0, 0, w, h); g.fillStyle = "#1a1d20"; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill();
    g.strokeStyle = "#f0ece0"; g.lineWidth = 3; for (let i = 0; i < 72; i++) { const a = i / 72 * Math.PI * 2, r1 = i % 6 ? 104 : 92; g.beginPath(); g.moveTo(128 + Math.sin(a) * r1, 128 - Math.cos(a) * r1); g.lineTo(128 + Math.sin(a) * 118, 128 - Math.cos(a) * 118); g.stroke(); }
    g.fillStyle = "#f0ece0"; g.font = FONT(800, 44); g.textAlign = "center"; g.textBaseline = "middle"; [["N", 0], ["E", 1], ["S", 2], ["W", 3]].forEach(([l, i]) => { const a = i * Math.PI / 2; g.fillStyle = l === "N" ? "#ff6a4a" : "#f0ece0"; g.fillText(l, 128 + Math.sin(a) * 68, 128 - Math.cos(a) * 68); });
    g.fillStyle = "#ffb040"; g.beginPath(); g.moveTo(128, 40); g.lineTo(138, 128); g.lineTo(118, 128); g.fill(); });
  T.panel = txt("panel", 1024, 400, (g, w, h) => { g.fillStyle = "#121416"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 9; i++) { if (i === 4) continue; const x = 90 + (i % 5) * 210 + (i > 4 ? 105 : 0), y = i > 4 ? 290 : 110, r = 70; g.fillStyle = "#d8d4c8"; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.fillStyle = "#0c0d0e"; g.beginPath(); g.arc(x, y, r - 6, 0, 7); g.fill();
      g.strokeStyle = "#d8d4c8"; g.lineWidth = 3; for (let k = 0; k < 12; k++) { const a = k / 12 * 6.28; g.beginPath(); g.moveTo(x + Math.cos(a) * (r - 10), y + Math.sin(a) * (r - 10)); g.lineTo(x + Math.cos(a) * (r - 20), y + Math.sin(a) * (r - 20)); g.stroke(); }
      g.lineWidth = 5; g.strokeStyle = "#f0e8c8"; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(i * 1.7) * (r - 24), y + Math.sin(i * 1.7) * (r - 24)); g.stroke(); } });
  T.nas = txt("nas", 1200, 128, (g, w, h) => { g.fillStyle = "#1d2d5a"; g.fillRect(0, 0, w, h); g.fillStyle = "#f4f0e6"; g.font = FONT(800, 66); g.textAlign = "center"; g.fillText("NAVAL AIR STATION  FORT LAUDERDALE", w / 2, 88); });
  T.flag = txt("flag", 380, 228, (g, w, h) => { for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? "#f4f0e6" : "#b8302c"; g.fillRect(0, i * h / 13, w, h / 13 + 1); } g.fillStyle = "#1d2d5a"; g.fillRect(0, 0, w * .42, h * 7 / 13); g.fillStyle = "#f4f0e6"; for (let i = 0; i < 30; i++) g.fillRect(10 + (i % 6) * 26, 10 + Math.floor(i / 6) * 22, 5, 5); });
  T.anchor = txt("anchor", 256, 256, (g, w, h) => { g.fillStyle = "#cfc8b4"; g.fillRect(0, 0, w, h); g.strokeStyle = "#1d2d5a"; g.lineWidth = 14; g.beginPath(); g.arc(128, 128, 110, 0, 7); g.stroke(); g.lineWidth = 12; g.beginPath(); g.moveTo(128, 60); g.lineTo(128, 200); g.moveTo(84, 92); g.lineTo(172, 92); g.stroke(); g.beginPath(); g.arc(128, 150, 54, .15 * Math.PI, .85 * Math.PI); g.stroke(); g.beginPath(); g.arc(128, 50, 14, 0, 7); g.stroke(); });
  T.chalk = txt("chalk", 1500, 600, (g, w, h) => { g.fillStyle = "#24382e"; g.fillRect(0, 0, w, h); for (let k = 0; k < 600; k++) { g.fillStyle = `rgba(220,230,220,${hash(k) * .04})`; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 30, 3); }
    g.strokeStyle = "rgba(240,244,236,.92)"; g.fillStyle = "rgba(240,244,236,.95)"; g.lineWidth = 6; g.lineCap = "round";
    g.font = FONT(800, 54); g.fillText("NAVIGATION PROBLEM NO. 1", 70, 92); g.font = FONT(700, 36); g.fillText("FLIGHT 19  ·  5 TBM AVENGERS  ·  LT. C. TAYLOR", 70, 150);
    [["1", "091°  56 NM", "HENS AND CHICKENS SHOALS: BOMBING"], ["2", "091°  67 NM", "EAST"], ["3", "346°  73 NM", "NORTH, OVER GRAND BAHAMA"], ["4", "241°  120 NM", "BACK TO BASE"]].forEach(([a, b, c], i) => { g.font = TYPE(40); g.fillText(`${a}.  ${b}`, 80, 250 + i * 80); g.font = FONT(600, 30); g.fillText(c, 520, 250 + i * 80); });
    const P = [[1050, 470], [1210, 470], [1380, 470], [1330, 260], [1050, 470]]; g.beginPath(); P.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke();
    g.font = FONT(700, 28); g.fillText("BASE", 990, 520); g.fillText("SHOALS", 1160, 520); g.fillText("GRAND BAHAMA", 1210, 230); for (const [x, y] of P) { g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); } });
  const drawMap = (g, w, h, o = {}) => {                 // Florida, the Keys and the Bahamas (east is right, north is up)
    const X = (lon) => (lon + 82.5) * 303, Y = (lat) => (27.6 - lat) * 331;
    g.fillStyle = "#9cc8d6"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#b8e0e4"; g.beginPath(); g.ellipse(X(-78.6), Y(24.9), 200, 290, .25, 0, 7); g.fill(); g.beginPath(); g.ellipse(X(-78.3), Y(26.6), 260, 80, -.05, 0, 7); g.fill(); g.beginPath(); g.ellipse(X(-77.2), Y(26.3), 80, 170, .1, 0, 7); g.fill();
    g.fillStyle = "#e7dcbc"; g.beginPath(); g.moveTo(X(-81.2), 0); g.lineTo(X(-80.0), 0); g.bezierCurveTo(X(-80.0), Y(27.0), X(-80.05), Y(26.5), X(-80.12), Y(26.1)); g.bezierCurveTo(X(-80.16), Y(25.8), X(-80.3), Y(25.35), X(-80.5), Y(25.18));
    g.bezierCurveTo(X(-80.9), Y(25.1), X(-81.1), Y(25.2), X(-81.2), Y(25.5)); g.bezierCurveTo(X(-81.7), Y(25.9), X(-81.8), Y(26.4), X(-82.0), Y(26.7)); g.lineTo(X(-82.3), Y(27.2)); g.lineTo(X(-82.5), 0); g.closePath(); g.fill();
    g.lineWidth = 10; g.strokeStyle = "#e7dcbc"; g.lineCap = "round"; g.beginPath(); g.moveTo(X(-80.42), Y(25.2)); g.bezierCurveTo(X(-80.6), Y(24.95), X(-80.95), Y(24.72), X(-81.3), Y(24.66)); g.lineTo(X(-81.8), Y(24.55)); g.stroke();
    const isl = (lon, lat, rx, ry, a) => { g.beginPath(); g.ellipse(X(lon), Y(lat), rx, ry, a, 0, 7); g.fill(); };
    g.fillStyle = "#e7dcbc"; isl(-78.45, 26.62, 175, 16, -.04); isl(-77.12, 26.3, 18, 80, .2); isl(-77.35, 26.85, 40, 12, -.3); isl(-77.95, 24.75, 70, 140, .15); isl(-77.38, 25.05, 16, 9, 0); isl(-79.28, 25.73, 8, 14, 0); isl(-77.8, 25.6, 9, 22, .2); isl(-76.6, 25.2, 9, 60, .5); isl(-76.2, 24.2, 8, 40, .4);
    const dot = (lon, lat, n, big, dx = 22, dy = 12) => { g.fillStyle = "#1c1a18"; g.beginPath(); g.arc(X(lon), Y(lat), big ? 12 : 8, 0, 7); g.fill(); g.font = big ? FONT(800, 34) : FONT(700, 27); g.fillText(n, X(lon) + dx, Y(lat) + dy); };
    dot(-80.14, 26.12, "FORT LAUDERDALE", true, -330, 12); dot(-80.19, 25.77, "MIAMI", false, -120, 12); dot(-79.28, 25.73, "BIMINI", false, 18, 32); dot(-77.35, 25.05, "NASSAU", false, 20, 28);
    g.fillStyle = "#1c1a18"; g.font = FONT(800, 46); g.fillText("FLORIDA", X(-81.9), Y(26.9)); g.font = FONT(700, 32); g.fillText("FLORIDA KEYS", X(-81.6), Y(24.35));
    g.fillText("GRAND BAHAMA", X(-78.9), Y(26.95)); g.fillText("ABACO", X(-76.95), Y(26.0)); g.fillText("ANDROS", X(-77.9), Y(24.0)); g.fillText("THE BAHAMAS", X(-77.3), Y(25.6));
    g.font = FONT(700, 26); g.fillStyle = "#2a5a6a"; g.fillText("HENS AND CHICKENS SHOALS", X(-79.55), Y(26.3)); g.beginPath(); g.arc(X(-79.1), Y(26.08), 8, 0, 7); g.fill();
    g.font = FONT(700, 40); g.fillStyle = "#3a6a7a"; g.fillText("ATLANTIC OCEAN", X(-78.2), Y(27.35)); g.fillText("GULF OF MEXICO", X(-82.4), Y(25.3));
    g.strokeStyle = "rgba(40,60,70,.18)"; g.lineWidth = 2; for (let lon = -82; lon <= -77; lon++) { g.beginPath(); g.moveTo(X(lon), 0); g.lineTo(X(lon), h); g.stroke(); } for (let lat = 24; lat <= 27; lat++) { g.beginPath(); g.moveTo(0, Y(lat)); g.lineTo(w, Y(lat)); g.stroke(); }
    if (o.rose) { g.save(); g.translate(w - 120, h - 140); g.strokeStyle = "#1c1a18"; g.lineWidth = 3; g.beginPath(); g.arc(0, 0, 70, 0, 7); g.stroke(); g.fillStyle = "#1c1a18"; g.beginPath(); g.moveTo(0, -80); g.lineTo(14, 0); g.lineTo(-14, 0); g.fill(); g.font = FONT(800, 34); g.textAlign = "center"; g.fillText("N", 0, -92); g.restore(); }
  };
  T.map = paperTex("map", MW, MH, (g, w, h) => drawMap(g, w, h, { rose: true }));
  T.mapwall = txt("mapwall", 728, 504, (g, w, h) => { g.scale(.4, .4); drawMap(g, MW, MH); });
  T.report = paperTex("report", 900, 1200, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = TYPE(30); g.fillText("UNITED STATES NAVY", w / 2, 90); g.font = FONT(800, 50); g.fillText("BOARD OF INVESTIGATION", w / 2, 170); g.font = TYPE(28); g.fillText("FLIGHT 19  ·  5 DECEMBER 1945", w / 2, 226); g.fillRect(80, 256, w - 160, 3);
    g.textAlign = "left"; g.font = TYPE(24); ["SUBJECT: LOSS OF FIVE TBM-3 AIRCRAFT", "AND ONE PBM-5 AIRCRAFT", "", "FINDINGS:"].forEach((l, i) => g.fillText(l, 90, 320 + i * 44));
    g.fillStyle = "rgba(28,26,24,.5)"; for (let i = 0; i < 16; i++) g.fillRect(90, 520 + i * 32, 700 - hash(i) * 160, 8); g.fillStyle = "#1c1a18"; g.font = TYPE(22); g.fillText("CAUSE: ____________________", 90, 1080); });
  T.news = paperTex("news", 900, 1160, (g, w, h) => { g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(92); g.fillText("The Coastal Herald", w / 2, 108); g.fillRect(40, 128, w - 80, 4); g.font = TYPE(20); g.fillText("THURSDAY, DECEMBER 6, 1945", w / 2, 162); g.fillRect(40, 178, w - 80, 2);
    g.font = FONT(800, 88); ["NAVY PLANES", "LOST AT SEA", "27 MISSING"].forEach((l, i) => g.fillText(l, w / 2, 290 + i * 96));
    g.font = FONT(700, 34); g.fillText("Huge search off the Florida coast", w / 2, 610);
    g.strokeStyle = "#1c1a18"; g.lineWidth = 3; g.strokeRect(80, 660, 360, 420); g.fillStyle = "rgba(28,26,24,.12)"; g.fillRect(84, 664, 352, 412); g.fillStyle = "rgba(28,26,24,.7)";
    for (let i = 0; i < 5; i++) { const x = 160 + (i % 3) * 110 - (i > 2 ? -55 : 0), y = 780 + (i > 2 ? 110 : 0) + (i % 3 === 1 ? -30 : 0); g.fillRect(x - 40, y - 5, 80, 10); g.fillRect(x - 6, y - 26, 12, 50); }
    g.fillStyle = "rgba(28,26,24,.55)"; for (let i = 0; i < 26; i++) g.fillRect(480, 670 + i * 15, 340 - hash(i) * 60, 6); });
  T.mag = paperTex("mag", 860, 1160, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#1a2a4a"); gr.addColorStop(.6, "#3a2a4a"); gr.addColorStop(1, "#0a1a2a"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = "#f2c84a"; g.font = FONT(800, 112); g.textAlign = "center"; g.fillText("STRANGE SEAS", w / 2, 140); g.font = TYPE(24); g.fillStyle = "#f4f0e6"; g.fillText("TRUE TALES OF THE DEEP  ·  35 CENTS", w / 2, 190);
    g.strokeStyle = "#f2c84a"; g.lineWidth = 8; g.beginPath(); g.moveTo(w / 2, 300); g.lineTo(w - 140, 800); g.lineTo(140, 800); g.closePath(); g.stroke();
    g.fillStyle = "#0e1a2c"; g.fillRect(0, 820, w, 120); g.fillStyle = "rgba(255,255,255,.2)"; for (let i = 0; i < 30; i++) g.fillRect(hash(i) * w, 830 + hash(i * 3) * 100, 60, 3);
    g.fillStyle = "#f4f0e6"; for (let i = 0; i < 5; i++) { const x = 300 + i * 70, y = 560 - i * 40; g.fillRect(x - 34, y - 4, 68, 8); g.fillRect(x - 5, y - 20, 10, 40); }
    g.fillStyle = "#f4f0e6"; g.font = FONT(800, 66); g.fillText("THE TRIANGLE", w / 2, 1020); g.font = FONT(700, 40); g.fillText("WHERE PLANES VANISH", w / 2, 1080); });
  T.file = paperTex("file", 780, 1000, (g, w, h) => { g.fillStyle = "#b8975a"; g.fillRect(0, 0, w, 60); g.fillStyle = "#2a2018"; g.font = TYPE(72); g.textAlign = "center"; g.fillText("FLIGHT 19", w / 2, 360); g.font = TYPE(30); g.fillText("CASE FILE", w / 2, 290);
    g.fillText("5 TBM AVENGERS  ·  14 MEN", w / 2, 430); g.fillText("DEC 5, 1945", w / 2, 480);
    g.strokeStyle = "#7a2a22"; g.lineWidth = 6; g.save(); g.translate(w / 2, 700); g.rotate(-.12); g.strokeRect(-200, -60, 400, 120); g.fillStyle = "#7a2a22"; g.font = FONT(800, 66); g.fillText("MISSING", 0, 24); g.restore(); }, { bg: "#c9a86a" });
  T.photo = paperTex("photo", 900, 660, (g, w, h) => { g.fillStyle = "#f4f0e6"; g.fillRect(0, 0, w, h); const gr = g.createLinearGradient(0, 30, 0, h - 90); gr.addColorStop(0, "#5a6068"); gr.addColorStop(1, "#c8ccd0"); g.fillStyle = gr; g.fillRect(30, 30, w - 60, h - 120);
    g.fillStyle = "#2a2c30"; for (let i = 0; i < 5; i++) { const x = 450 + [0, 120, -120, 240, -240][i], y = 260 + [0, 40, 40, 80, 80][i], s = 1 - [0, .1, .1, .2, .2][i]; g.fillRect(x - 70 * s, y - 6 * s, 140 * s, 12 * s); g.fillRect(x - 10 * s, y - 30 * s, 20 * s, 60 * s); g.fillRect(x - 28 * s, y + 24 * s, 56 * s, 7 * s); }
    g.fillStyle = "#2a2622"; g.font = TYPE(26); g.textAlign = "center"; g.fillText("TBM AVENGERS IN FORMATION, 1945", w / 2, h - 40); });
  T.telegram = paperTex("telegram", 900, 560, (g, w, h) => { g.fillStyle = "#c8a040"; g.fillRect(0, 0, w, 70); g.fillStyle = "#1c1a18"; g.font = FONT(800, 46); g.fillText("TELEGRAM", 34, 52);
    g.font = TYPE(30); ["THE NAVY DEPARTMENT DEEPLY REGRETS", "TO INFORM YOU THAT YOUR SON", "LIEUTENANT CHARLES C TAYLOR", "IS MISSING  STOP"].forEach((l, i) => g.fillText(l, 50, 160 + i * 70)); }, { bg: "#efe2bc" });
  T.letter = paperTex("letter", 360, 480, (g, w, h) => { g.strokeStyle = "rgba(30,40,90,.75)"; g.lineWidth = 3; for (let i = 0; i < 14; i++) { g.beginPath(); let x = 30; g.moveTo(x, 50 + i * 30); while (x < w - 40 - hash(i) * 80) { x += 8; g.lineTo(x, 50 + i * 30 + Math.sin(x * .3 + i) * 4); } g.stroke(); } });
  T.portrait = txt("portrait", 360, 480, (g, w, h) => { g.fillStyle = "#e8dcc0"; g.fillRect(0, 0, w, h); sketchPilot(g, w / 2, h / 2 + 10, 1.35); });
}

// ---------------------------------------------------------------- looks
Object.assign(LOOKS, {
  base: { fog: [0xcfe0ea, 180, 900], sky: [0x3f7fd0, 0xa8cdea, 0xd8e6ee], hemi: [0xeaf2ff, 0x7a7060, 1.1], sun: [0xfff4e0, 2.3, [-.45, .8, .4]], g: { uSat: 1.0, uWarm: .04, uVig: .25, uGrain: .025 }, bloom: .28 },
  brief: { fog: [0x30302c, 30, 90], sky: null, hemi: [0xfff0dc, 0x5a5040, 1.0], sun: [0xfff0d8, 1.2, [.9, .7, .3]], g: { uSat: .9, uWarm: .08, uVig: .33, uGrain: .03 }, bloom: .35 },
  seaDay: { fog: [0xbfd8e8, 160, 760], sky: [0x3a7ac8, 0xa4cbe6, 0xc8dce8], hemi: [0xe8f0ff, 0x4a6a80, 1.1], sun: [0xfff2dc, 2.4, [-.5, .75, .45]], g: { uSat: 1.0, uVig: .25, uGrain: .025 }, bloom: .3 },
  seaAft: { fog: [0xd0d8e0, 150, 720], sky: [0x3f76c0, 0xb4cce0, 0xd6dce0], hemi: [0xf0ecf0, 0x4a6070, 1.05], sun: [0xffe6c0, 2.3, [-.65, .45, .55]], g: { uSat: 1.0, uWarm: .06, uVig: .28, uGrain: .028 }, bloom: .32 },
  seaDusk: { fog: [0xb88a7c, 110, 620], sky: [0x23305c, 0xe8946a, 0xa87a74], hemi: [0xf0c0a8, 0x2a2838, .95], sun: [0xff9a5a, 1.7, [-.92, .16, .25]], g: { uSat: 1.0, uWarm: .08, uVig: .38, uGrain: .03 }, bloom: .48, bth: .7 },
  seaStorm: { fog: [0x4a4c58, 70, 420], sky: [0x141a2a, 0x5a4c58, 0x34343e], hemi: [0xa8a8c0, 0x1a1a22, .9], sun: [0xd8a088, .9, [-.9, .2, .3]], g: { uSat: .85, uCool: .1, uVig: .45, uGrain: .045, uCon: .05 }, bloom: .45 },
  seaNight: { fog: [0x0c1220, 50, 380], sky: [0x03050a, 0x0e1626, 0x0a0e16], hemi: [0x7a8ab8, 0x10141e, 1.2], sun: [0xa8b8e8, 1.0, [.3, .8, -.4]], g: { uSat: .88, uCool: .16, uVig: .5, uGrain: .05, uCon: .04 }, bloom: .6, bth: .6 },
  seaDawn: { fog: [0xe0c0b0, 130, 700], sky: [0x3a5a8a, 0xf2b890, 0xf4d4c0], hemi: [0xf4d8c8, 0x3a3848, 1.0], sun: [0xffc890, 2.0, [.9, .2, -.25]], g: { uSat: 1.0, uWarm: .08, uVig: .3, uGrain: .028 }, bloom: .45 },
  seabed: { fog: [0x0c3a46, 8, 75], sky: [0x0e4c5a, 0x0c3a46, 0x041820], hemi: [0x6ad0d8, 0x0a1a20, 1.0], sun: [0xa8e8f0, 1.0, [.1, 1, .2]], g: { uSat: .9, uCool: .08, uVig: .45, uGrain: .045 }, bloom: .45 },
  desk: { fog: [0x0a0806, 14, 60], sky: null, hemi: [0x8a7058, 0x140e0a, .5], sun: [0xffe0b8, .9, [-.3, 1, .4]], g: { uSat: .9, uWarm: .14, uVig: .5, uGrain: .04 }, bloom: .4 },
  board: { fog: [0x30302c, 20, 60], sky: null, hemi: [0xf0ece0, 0x3a3a38, 1.0], sun: [0xf0f4f8, .8, [.2, 1, .3]], g: { uSat: .85, uWarm: .04, uVig: .36, uGrain: .035 }, bloom: .35 },
  parlor: { fog: [0x30282a, 20, 60], sky: null, hemi: [0xfff0dc, 0x4a3a30, .95], sun: [0xe8f0f8, .9, [0, .6, 1]], g: { uSat: .9, uWarm: .1, uVig: .38, uGrain: .035 }, bloom: .4 },
});
function sunGlow(dir, c, k = 1) { skyU.uGlowD.value.set(...dir); skyU.uGlowC.value.set(c); skyU.uGlow.value = k; }

// ---------------------------------------------------------------- per-shot reset and helpers
function RESET() {
  baseReset();
  SETS.forEach((s) => (s.visible = false));
  [...AV, COXP, ...WRECKS, TOYA].forEach((P) => (P.g.visible = false)); MAR.g.visible = false; TANKER.visible = false; SHIPS.forEach((s) => (s.visible = false)); SEARCHP.forEach((s) => (s.visible = false));
  SEA_W.visible = false; SEA_ANCHOR = false; CL_SETS.forEach((c) => (c.visible = false)); ISL.visible = true; REEF.visible = false; COAST.visible = false; SHORE.visible = false; FLAMES.visible = false; SPLASH.visible = false;
  SPRAY.forEach((s) => (s.visible = false)); SNOW.visible = false; ROV.visible = false; GLOVE.visible = false; POINTER.visible = false; PEN.visible = false;
  GLASS_M.opacity = .24; ROUTE_PLAN.show(0); ROUTE_WANDER.show(0); RING_KEYS.visible = false; RING_BAH.visible = false;
  STU_HELM.forEach((hs) => hs.forEach((m) => (m.visible = true)));
  BINO.forEach((b) => (b.visible = false)); RAIN.visible = false; SHADOW_EXT = 14; grade.uniforms.uFlash.value = 0;
}
const TALK = PORT ? [[20.09, 22.92]] : [[10.735, 13.185], [146.225, 148.415]];   // when a radio line (or the quoted words) plays, from the timelines
const talkAt = (t) => TALK.some(([a, b]) => t > a + .05 && t < b - .05);
function deskLight(x, z, k = 1) {
  use(DESK, MAPT); look("desk");
  lamp.position.set(x + 2.5, 9, z + 3); lamp.target.position.set(x, 0, z); lamp.color.set(0xffd8a8); lamp.angle = .55; lamp.penumbra = .7; lamp.distance = 30; lamp.decay = 1; lamp.intensity = 34 * k;
}
function docShot(key, u, d, t, o = {}) {                // a slow glide over a paper on the desk, fitted to the frame
  const s = DOCS[key]; s.getWorldPosition(W3); const x = W3.x, z = W3.z, [w, h] = s.userData.wh; deskLight(x, z, o.k ?? 1);
  const vf = PORT ? 50 : 40, hf = 2 * Math.atan(Math.tan(vf * D2R / 2) * W / H);
  const dist = Math.max((w * (o.fit ?? 1.15)) / 2 / Math.tan(hf / 2), (h * (o.fit ?? 1.15)) / 2 / Math.tan(vf * D2R / 2)) * (o.zoom ?? 1);
  const tl = o.tilt ?? .28, pan = (o.pan ?? .25) * w;
  const at = (k, dd) => [[x + lerp(-pan, pan, k) * .5, dd * Math.cos(tl), z + dd * Math.sin(tl)], [x + lerp(-pan, pan, k) * .2, 0, z], vf];
  dolly(at(0, dist * 1.1), at(1, dist * .94), u, d, t);
}
function seaSet(lk, o = {}) {                         // the open sea, with a look, clouds and wave height
  use(SEA); look(lk); SHADOW_EXT = o.shadow ?? 40;
  const c = { seaDay: 0x2a6a8c, seaAft: 0x2f6688, seaDusk: 0x3a4664, seaStorm: 0x2a3440, seaNight: 0x0e1a2a, seaDawn: 0x3a5a78 }[lk];
  seaOn(o.c ?? c, o.amp ?? .7, o.ax, o.az, { foam: o.foam ?? (lk === "seaNight" ? .15 : .45) });
  if (lk === "seaDay" || lk === "seaAft") { CL_DAY.visible = true; CL_LOW.visible = o.low ?? true; }
  if (lk === "seaDusk") { CL_DUSK.visible = true; sunGlow([-.92, .1, .25], 0xffa060, 1.2); }
  if (lk === "seaStorm") { CL_STORM.visible = true; CL_DUSK.visible = true; sunGlow([-.92, .08, .25], 0xd88060, .5); }
  if (lk === "seaNight") { CL_STORM.visible = !!o.clouds; skyU.uStars.value = o.stars ?? .35; }
  if (lk === "seaDawn") { CL_DAY.visible = true; sunGlow([.9, .1, -.25], 0xffb070, 1.3); }
  ISL.visible = !!o.islands;
}
const SPD = 15;                                       // the formation's speed (world units a second)
function cockpit(P, F, o = {}) {                      // a full figure in a plane's front seat, in the plane's own frame
  P.crew.visible = false; P.seat.add(F.base); showB(F, true);
  sitB(F, 0, 0, 0, 0, { a: o.a ?? [[.95, .12], [.9, .1]], hy: o.hy ?? 0, hp: o.hp ?? 0, lean: o.lean ?? -.05 });
  F.base.scale.setScalar(F.sc); F.base.updateMatrixWorld(true);
}
const radioArm = (t, on) => [[on ? 1.45 + Math.sin(t * 3) * .04 : .95, on ? .55 : .12], [.9, .1]];         // a hand up to the headset when he talks
function faceKey(P, k = 2.4, c = 0xfff0dc) { const p = AW3(P, .9, 3.2, 3.6); pl(PL[2], ...p, k, c, 6); }       // a soft key on the pilot's face, from the panel side
function wreckLight(tg, k = 1) {                      // the survey vehicle's lamp: a spotlight from the camera toward the target
  lamp.position.copy(camera.position); lamp.target.position.set(...tg); lamp.color.set(0xe8fff8); lamp.angle = .5; lamp.penumbra = .6; lamp.distance = 60; lamp.decay = 1; lamp.intensity = 60 * k;
}
function bedSet(t) {
  use(BED); look("seabed"); SHADOW_EXT = 30; GY = (x, z) => GYb(x - SB, z); placeWrecks();
  WEED.forEach((w) => (w.rotation.z = Math.sin(t * .8 + w.userData.ph) * .18)); RAYS.forEach((r, i) => (r.material.opacity = .05 + .03 * Math.sin(t * .6 + i)));
}

// ---------------------------------------------------------------- the shots
const S2 = (k) => SHOTS[k];
const SHOTS = {
  // ---- cold open: the five over the Atlantic, the compass, into the dark
  o_sea(u, d, t) {
    const z0 = -60 + u * SPD; seaSet("seaAft", { ax: 0, az: 0, islands: false });
    formation(0, 36, z0, 0, t);
    aCam(AV[0], [[-24, 6, 30], [-2, 0, -2], PORT ? 50 : 34], [[-20, 3.5, 16], [-1, .2, -4], PORT ? 48 : 32], u, d, t, .02);
  },
  o_compass(u, d, t) {
    const sw = TALK[0][0] + .3;
    seaSet("seaAft", { ax: 0, az: 120, islands: false });
    const wild = Math.sin(t * 2.6) * 1.4 + Math.sin(t * 7.1) * .6 + t * .8;
    formation(0, 36, 120 + u * SPD, 0, t, { head: () => wild });
    if (t < sw) {                                       // his view: the panel, the compass card swinging, a gloved hand tapping it
      AV[0].crew.visible = false; GLASS_M.opacity = .08;
      aCam(AV[0], [[0, 2.12, 1.62], [-.08, 1.5, 2.85], 40], [[0, 2.06, 1.8], [-.14, 1.46, 2.85], 30], u, Math.max(1, sw - (t - u)), t, .006, sm, false);
      GLOVE.visible = true; const tap = Math.max(0, Math.sin(t * 5.5)) ** 4; GLOVE.position.set(...AW3(AV[0], -.06, 1.38, 2.74 - tap * .05)); GLOVE.rotation.copy(AV[0].g.rotation);
      faceKey(AV[0], 1.6);
    } else {
      cockpit(AV[0], TAYLOR, { a: radioArm(t, true), hy: -.15 }); faceB(TAYLOR, { e: "open", b: "worry", m: "flat", talk: talkAt(t) });
      GLASS_M.opacity = .1; aCam(AV[0], [[1.75, 2.35, 4.6], [0, 1.75, 2.0], 34], [[1.6, 2.3, 4.3], [0, 1.75, 2.0], 32], t - sw, 3, t, .01, sm, false); faceKey(AV[0], 2.6);
    }
  },
  o_dusk(u, d, t) {
    seaSet("seaStorm", { ax: 0, az: 300, amp: 1.1 });
    const z0 = 240 + u * SPD; formation(0, 34 + u * .6, z0, 0, t, { lights: .6 });
    setCam([-26, 30, 220 + u * 6], [0, 38, z0 + 60], 36, t, .015);
    rain(.35, { size: 12, speed: 30, wind: .3, near: 4 });
  },
  title(u, d, t) {
    seaSet("seaDusk", { ax: 0, az: 400, amp: .8 }); const z0 = 380 + u * SPD; formation(0, 36, z0, 0, t);
    const a = lerp(-.55, .2, sm(clamp(u / d)));
    aCam(AV[0], [[Math.sin(a) * 46, 8, Math.cos(a) * 46 + 10], [0, 0, -8], 30], [[Math.sin(a + .1) * 44, 7, Math.cos(a + .1) * 44 + 10], [0, 0, -8], 30], u, d, t, .015);
  },
  // ---- 01 the training flight
  base(u, d, t) {
    use(BASE); look("base"); SHADOW_EXT = 120; seaOn(0x2f7a9a, .3, BX + 400, 0, { y: -.6 });
    AV.forEach((P, i) => poseA(P, BX - 40 + i * 20, ON_GROUND.y, 12, -.55, { pitch: ON_GROUND.pitch, gear: true, spin: 0 }));
    CREWM.forEach((F, i) => { showB(F, true); standB(F, BX - 34 + i * 40, 18, -1.2 + i * .6, t); faceB(F, { e: "open", m: "smile" }); });
    FLAG.userData.f.rotation.y = Math.sin(t * 2) * .12;
    dolly([[BX + 70, 34, 120], [BX - 10, 6, 0], 40], [[BX + 62, 16, 96], [BX - 14, 6, 0], 38], u, d, t);
  },
  avengers(u, d, t) {
    use(BASE); look("base"); SHADOW_EXT = 50; seaOn(0x2f7a9a, .3, BX + 400, 0, { y: -.6 });
    AV.forEach((P, i) => poseA(P, BX - 40 + i * 20, ON_GROUND.y, 12, -.55, { pitch: ON_GROUND.pitch, gear: true, spin: 0 }));
    CREWM.forEach((F, i) => { showB(F, true); const x = BX - 34 + i * 40; standB(F, x, 18, -1.2 + i * .6, t, { a: [[1.2 + Math.sin(t * 4 + i) * .2, .1], [.4, .1]] }); faceB(F, { e: "open", m: "smile" }); });
    if (PORT) dolly([[BX - 64, 3.2, 34], [BX - 30, 3, 10], 52], [[BX - 40, 3.0, 34], [BX - 10, 3, 10], 52], u, d, t);
    else dolly([[BX - 66, 2.6, 30], [BX - 34, 3.2, 10], 36], [[BX - 30, 2.4, 32], [BX + 6, 3.2, 10], 36], u, d, t);
  },
  brief(u, d, t) {
    use(BRIEF); look("brief"); const x0 = RX, z0 = RZ;
    pl(PL[0], x0 + 7, 3.2, z0, 4, 0xfff0d8, 16); pl(PL[1], x0 - 2, 4.6, z0 - 4, 2.4, 0xfff4e0, 10);
    showB(TAYLOR, true); POINTER.visible = true; standB(TAYLOR, x0 + 1.6, z0 - 6.3, -.45, t, { a: [[.2, .1], [1.25 + Math.sin(t * 1.3) * .1, .3]], hy: .3 });
    faceB(TAYLOR, { e: "open", m: "smile", talk: true });
    STU.forEach((F, i) => { if (i > 3) return; STU_HELM[i].forEach((m) => (m.visible = false)); showB(F, true); const c = CHAIRS[[1, 2, 5, 6][i]]; c.getWorldPosition(W3); sitB(F, W3.x, W3.z - .05, Math.PI, .62, { hy: (hash(i) - .5) * .3, a: [[.5, .1], [.5, .1]] }); faceB(F, { e: "open", m: i % 2 ? "smile" : "flat" }); });
    if (PORT) dolly([[x0 + 5.2, 2.6, z0 + 1.0], [x0 + .4, 2.1, z0 - 5.5], 52], [[x0 + 4.6, 2.5, z0 + .2], [x0 + .4, 2.1, z0 - 5.5], 48], u, d, t);
    else dolly([[x0 + 7.4, 3.0, z0 + 3.4], [x0 - .2, 2.2, z0 - 5.0], 44], [[x0 + 6.4, 2.8, z0 + 2.2], [x0 - .2, 2.2, z0 - 5.0], 40], u, d, t);
    fill.position.set(x0 + 3.5, 3.2, z0 - 4.2); fill.intensity = 1.6; fill.distance = 7;
  },
  map_plan(u, d, t, c) {
    deskLight(0, -3040, 1.05); const k = ss(u, .6, d - .8); ROUTE_PLAN.show(k);
    const s = ROUTE_PLAN.at(k); showToy(s, 1);
    const vf = PORT ? 64 : 40;
    dolly([[0, PORT ? 15 : 10.5, -3040 + (PORT ? 5 : 3.6)], [.6, 0, -3040 - .6], vf], [[.6, PORT ? 14 : 9.6, -3040 + (PORT ? 4.6 : 3.2)], [.8, 0, -3040 - .7], vf], u, d, t);
  },
  taylor(u, d, t) {
    use(BASE); look("base"); SHADOW_EXT = 30; seaOn(0x2f7a9a, .3, BX + 400, 0, { y: -.6 });
    AV.forEach((P, i) => poseA(P, BX - 40 + i * 20, ON_GROUND.y, 12, -.55, { pitch: ON_GROUND.pitch, gear: true, spin: 0 }));
    const tx = BX - 36, tz = 20.5; showB(TAYLOR, true); standB(TAYLOR, tx, tz, .35, t, { a: [[.15, .12], [.15, .12]] }); faceB(TAYLOR, { e: u > d * .5 ? "happy" : "open", m: "smile" });
    STU.forEach((F, i) => { if (i > 3) return; showB(F, true); standB(F, tx - 3.2 + i * 2.1 + (i > 1 ? 1.2 : 0), tz - 3.4 - (i % 2) * .8, .2, t); faceB(F, { e: "open", m: "smile" }); });
    if (PORT) dolly([[tx + 2.8, 2.6, tz + 7.2], [tx, 2.1, tz], 40], [[tx + 1.6, 2.4, tz + 4.6], [tx, 2.1, tz], 36], u, d, t);
    else dolly([[tx + 4.6, 2.5, tz + 8.4], [tx - .6, 2.2, tz - 1.0], 36], [[tx + 2.6, 2.4, tz + 5.0], [tx - .2, 2.2, tz], 32], u, d, t);
    faceLight(TAYLOR, 2.2);
  },
  takeoff(u, d, t) {
    use(BASE); look("base"); SHADOW_EXT = 70; seaOn(0x2f7a9a, .3, BX + 400, 0, { y: -.6 });
    let cx = 0;
    AV.forEach((P, i) => { const k = clamp((u - i * 1.1 + 1.5) / 6), x = BX - 60 + k * k * 260, lift = ss(k, .45, 1) * 22, pt = ss(k, .38, .55) * .16;
      poseA(P, x, ON_GROUND.y + lift, 70 + (i % 2 ? 4 : -4), Math.PI / 2, { pitch: (1 - ss(k, .1, .3)) * ON_GROUND.pitch + pt - ss(k, .7, 1) * .1, gear: k < .8 }); if (i === 0) cx = x; });
    setCam([BX + 10, 3, 100], [BX - 20 + u * 16, 4 + u * 1.5, 70], PORT ? 56 : 40, t, .01);
  },
  bombing(u, d, t) {
    seaSet("seaDay", { ax: -80, az: 30, amp: .45 }); REEF.visible = true; SPLASH.visible = true;
    const z0 = -70 + u * SPD; formation(-110 + u * SPD * .9, 34, 30, Math.PI / 2, t, { n: 5, dy: [0, 0, -ss(u, .5, 2) * 16 + ss(u, 2.6, 4.5) * 16, 0, 0], pitch: [0, 0, Math.sin(clamp((u - .5) / 4) * Math.PI) * .32 * (u < 2.6 ? 1 : -1), 0, 0] });
    const sk = clamp((u - 2.8) / 1.6); SPLASH.position.set(10, 0, -3); SPLASH.scale.set(1 + sk, sk * 1.6, 1 + sk); SPLASH.userData.m.opacity = .9 * (1 - ss(sk, .4, 1)); SPLASH.visible = u > 2.8 && sk < 1;
    setCam([-80 + (PORT ? 34 : 40), 22, 30 + (PORT ? 46 : 58)], [-80 + u * 3, 14, 30], PORT ? 50 : 38, t, .01);
  },
  // ---- 02 the compasses
  cox(u, d, t) {
    seaSet("seaAft", { ax: -650, az: 0, amp: .5 }); COAST.visible = true; ISL.visible = false;
    poseA(COXP, -660, 30, 60 - u * SPD, Math.PI, { roll: Math.sin(t * .8) * .03 });
    aCam(COXP, [[-14, 5, 26], [0, 0, -2], PORT ? 52 : 36], [[-12, 4, 18], [0, .5, -2], PORT ? 50 : 34], u, d, t, .015);
    pl(PL[0], ...AG3(COXP, -10, 6, 8), 6, 0xfff0e0, 40);
  },
  taylor_ckp(u, d, t) {
    seaSet("seaAft", { ax: 300, az: 60, amp: .5, islands: true }); const z0 = -20 + u * SPD * .8;
    formation(300, 34, z0, 0, t, { head: () => Math.sin(t * 2.3) * 1.3 + t });
    cockpit(AV[0], TAYLOR, { a: radioArm(t, u > .4 && u < d - .4), hy: .1 }); faceB(TAYLOR, { e: "open", b: "n", m: "flat", talk: u > .6 && u < d * .8 });
    GLASS_M.opacity = .1;
    if (PORT) aCam(AV[0], [[1.4, 2.4, 4.4], [0, 1.6, 2.0], 50], [[1.2, 2.3, 4.0], [0, 1.6, 2.0], 46], u, d, t, .01, sm, false);
    else aCam(AV[0], [[-1.5, 2.45, 4.9], [-.2, 1.7, 1.95], 36], [[-1.4, 2.42, 4.7], [-.2, 1.72, 1.95], 33], u, d, t, .01, sm, false);
    faceKey(AV[0], 2.6);
  },
  map_keys(u, d, t) {
    deskLight(0, -3040, 1.05); ROUTE_PLAN.show(.5); RING_BAH.visible = true; RING_KEYS.visible = u > d * .22;
    RING_KEYS.material.opacity = .55 + .45 * Math.sin(t * 5); const b = mxz(1250, 330), k = mxz(420, 935); showToy([b[0], b[1], 0], 1);
    const p = ss(u, 1, d - 1); const cx = lerp(b[0] - 1, k[0] + 1, p), cz = lerp(b[1] + .5, k[1], p) - 3040;
    setCam([cx, PORT ? 12.5 : 9.2, cz + (PORT ? 3.6 : 3.2)], [cx, 0, cz - .4], PORT ? 60 : 40, t);
  },
  cox_cu(u, d, t) {
    seaSet("seaAft", { ax: -650, az: 0, amp: .5 }); COAST.visible = true; ISL.visible = false;
    poseA(COXP, -660, 30, 40 - u * SPD, Math.PI, { roll: Math.sin(t * .8) * .02 });
    cockpit(COXP, COX, { a: radioArm(t, true), hy: -.2 }); faceB(COX, { e: "open", b: "n", m: "smile", talk: u > .3 && u < d - .4 });
    GLASS_M.opacity = .1;
    if (PORT) aCam(COXP, [[-1.4, 2.4, 4.4], [0, 1.6, 2.0], 50], [[-1.2, 2.3, 4.0], [0, 1.6, 2.0], 46], u, d, t, .01, sm, false);
    else aCam(COXP, [[-1.5, 2.45, 4.9], [-.2, 1.7, 1.95], 36], [[-1.4, 2.42, 4.7], [-.2, 1.72, 1.95], 33], u, d, t, .01, sm, false);
    faceKey(COXP, 2.6);
  },
  islands(u, d, t) {
    seaSet("seaAft", { ax: 380, az: 80, amp: .45, islands: true, low: false });
    formation(380 + Math.sin(.55) * SPD * u, 42, -40 + Math.cos(.55) * SPD * u, .55, t);
    setCam([PORT ? 330 : 300, PORT ? 92 : 80, -10 + u * 8], [395 + u * 6, 20, 70], PORT ? 52 : 40, t, .01);
  },
  // ---- 03 lost
  open_sea(u, d, t) {
    seaSet("seaAft", { ax: 0, az: 600, amp: .8 }); const ry = Math.PI * .85, x0 = Math.sin(ry) * SPD * u, z0 = 600 + Math.cos(ry) * SPD * u;
    formation(x0, 38, z0, ry, t);
    setCam([x0 - 50, 14, z0 - 60], [x0, 34, z0], PORT ? 54 : 40, t, .01);
  },
  map_wander(u, d, t) {
    deskLight(0, -3040, 1.05); ROUTE_PLAN.show(.62); const k = ss(u, .5, d - .4); ROUTE_WANDER.show(.36 + k * .64);
    const s = ROUTE_WANDER.at(.36 + k * .64); showToy(s, 1);
    const tg = mxz(1240, 260);
    dolly([[tg[0], PORT ? 11 : 8.2, -3040 + tg[1] + (PORT ? 3.4 : 3.0)], [tg[0], 0, -3040 + tg[1] - .2], PORT ? 58 : 40], [[tg[0] + .3, PORT ? 10.4 : 7.6, -3040 + tg[1] + (PORT ? 3.2 : 2.8)], [tg[0] + .2, 0, -3040 + tg[1] - .3], PORT ? 58 : 40], u, d, t);
  },
  student(u, d, t) {
    seaSet("seaDusk", { ax: 0, az: 900, amp: 1.0 }); const z0 = 880 + u * SPD; formation(0, 34, z0, 0, t);
    const F = STU[0], P = AV[1]; cockpit(P, F, { a: radioArm(t, talkAt(t) || u > d - .5), hy: talkAt(t) ? 0 : Math.sin(t * .9) * .5 });
    faceB(F, { e: "open", b: "worry", m: "flat", talk: talkAt(t), look: talkAt(t) ? 0 : Math.round(Math.sin(t * .9)) });
    GLASS_M.opacity = .1;
    if (PORT) aCam(P, [[1.4, 2.4, 4.4], [0, 1.6, 2.0], 50], [[1.2, 2.3, 4.0], [0, 1.6, 2.0], 46], u, d, t, .012, sm, false);
    else aCam(P, [[1.5, 2.45, 4.9], [.2, 1.7, 1.95], 36], [[1.4, 2.42, 4.7], [.2, 1.72, 1.95], 33], u, d, t, .012, sm, false);
    faceKey(P, 2.6, 0xffd8c0);
  },
  dusk_sea(u, d, t) {
    seaSet("seaStorm", { ax: 0, az: 1100, amp: 1.5 }); const z0 = 1060 + u * SPD; formation(0, 30, z0, 0, t, { lights: .5 });
    setCam([-30, 22, z0 + 50], [0, 28, z0 - 10], PORT ? 56 : 40, t, .02); pl(PL[0], -14, 42, z0 + 14, 7, 0xd0d4f0, 140);
    rain(.4, { size: 12, speed: 30, wind: .35, near: 4 });
  },
  night_form(u, d, t) {
    seaSet("seaNight", { ax: 0, az: 1300, amp: 1.3, clouds: true }); const z0 = 1280 + u * SPD * .8; formation(0, 30, z0, 0, t, { lights: 1 });
    cockpit(AV[0], TAYLOR, { a: radioArm(t, true), hy: .15 }); faceB(TAYLOR, { e: "open", b: "worry", m: "flat", talk: u > .4 && u < d - .6 });
    GLASS_M.opacity = .08;
    if (PORT) aCam(AV[0], [[1.4, 2.4, 4.4], [0, 1.6, 2.0], 50], [[1.2, 2.3, 4.0], [0, 1.6, 2.0], 46], u, d, t, .012, sm, false);
    else aCam(AV[0], [[-.8, 2.45, 5.0], [-.62, 1.72, 1.95], 38], [[-.75, 2.42, 4.8], [-.58, 1.74, 1.95], 35], u, d, t, .012, sm, false);
    faceKey(AV[0], 3.0, 0xffc890); fill.intensity = 0;
    rain(.3, { size: 6, speed: 30, wind: .3, near: 2.5 });
  },
  night_ditch(u, d, t) {
    seaSet("seaNight", { ax: 0, az: 1500, amp: 1.4, clouds: true, stars: .15 });
    const k = ss(u, .6, d - 1.2); formation(0, 30 - k * 24, 1460 + u * SPD * .7, 0, t, { lights: 1 - ss(u, d * .55, d - .8), spread: 1 + k * .3 });
    const zL = 1460 + u * SPD * .7; setCam([36, 13, zL + 30], [0, 27 - k * 22, zL - 8], PORT ? 60 : 44, t, .01); pl(PL[0], 26, 34, zL + 22, 150, 0xb8c8ff, 160);
  },
  // ---- 04 the rescue
  mariner(u, d, t) {
    seaSet("seaNight", { ax: 0, az: -1150, amp: .35, foam: .05, stars: .3 }); SHORE.visible = true; ISL.visible = false;
    const k = clamp(u / d), x = -70 + k * k * 150, lift = ss(k, .62, 1) * 10;
    poseM(x, .35 + lift, -1150, Math.PI / 2, { pitch: ss(k, .55, .75) * .1 }); spray(MAR, 1 - ss(k, .62, .8), t);
    if (PORT) setCam([x * .4 - 10, 5, -1080], [x + 4, 5 + lift * .5, -1150], 56, t, .01);
    else setCam([x * .5 - 6, 4.2, -1094], [x + 6, 5 + lift * .5, -1150], 40, t, .01);
    pl(PL[0], x + 4, 14, -1140, 10, 0xffe0b0, 50);
  },
  mariner_fly(u, d, t) {
    seaSet("seaNight", { ax: 0, az: -800, amp: 1.0, clouds: true, stars: .25 });
    poseM(0, 40, -900 + u * 12, .12, { roll: Math.sin(t * .6) * .03 });
    const p = AG3(MAR, 0, 0, 0);
    setCam([p[0] - 34, p[1] + 6, p[2] + 30], [p[0], p[1] + 3, p[2] - 2], PORT ? 58 : 38, t, .01);
    pl(PL[0], p[0] - 20, p[1] + 20, p[2] + 10, 9, 0xc8d4ff, 90);
  },
  tanker(u, d, t) {
    seaSet("seaNight", { ax: 200, az: -560, amp: .9, clouds: true, stars: .2 }); TANKER.visible = true; TANKER.position.set(200, -1.2, -500); TANKER.rotation.set(0, Math.PI + .4, Math.sin(t * .5) * .01);
    const FX = [300, 0, -640]; FLAMES.visible = true; FLAMES.position.set(...FX); burn(t, 2.2);
    TANKER.updateMatrixWorld(true); const br = TANKER.localToWorld(PV.set(-5.7, 8.62, 15)).toArray(); showB(SAILOR, true);
    const dx = FX[0] - br[0], dz = FX[2] - br[2], dl = Math.hypot(dx, dz), ux = dx / dl, uz = dz / dl, ry = Math.atan2(ux, uz);
    standB(SAILOR, br[0], br[2], ry, t, { y: br[1], abs: true, a: [[.2, .1], [u > d * .4 ? 1.5 : .2, .2]] });
    faceB(SAILOR, { e: u > d * .25 ? "wide" : "open", b: "worry", m: u > d * .3 ? "o" : "flat", noBlink: u > d * .25 });
    const k = ss(u, d * .5, d - .2), sx = -uz, sz = ux;                      // sx,sz: to his left
    const A = [[br[0] + ux * 3.4 + sx * 1.2, br[1] + 2.4, br[2] + uz * 3.4 + sz * 1.2], [br[0], br[1] + 2.0, br[2]], PORT ? 50 : 38];
    const B = [[br[0] - ux * 2.6 + sx * 1.4, br[1] + 2.9, br[2] - uz * 2.6 + sz * 1.4], [FX[0], 6, FX[2]], PORT ? 46 : 34];
    setCam(mix3(A[0], B[0], k), mix3(A[1], B[1], k), lerp(A[2], B[2], k), t, .01);
    pl(PL[1], br[0] + ux * 1.6, br[1] + 2.6, br[2] + uz * 1.6, 3.0, 0xffc888, 6); pl(PL[0], FX[0], 8, FX[2] + 4, 30, 0xff8a3a, 200);
  },
  flames(u, d, t) {
    seaSet("seaNight", { ax: 330, az: -760, amp: .6, clouds: true, stars: .15 }); FLAMES.visible = true; FLAMES.position.set(330, 0, -760); burn(t, 1.4 - ss(u, 1, d) * .5);
    setCam([330 - 34 + u * 2, 8, -760 + 30], [330, 4, -762], PORT ? 52 : 36, t, .01);
    pl(PL[0], 330, 6, -758, 22 * (1 - ss(u, 1, d) * .4), 0xff8a3a, 120);
  },
  // ---- 05 the search
  search(u, d, t) {
    seaSet("seaDawn", { ax: 0, az: 0, amp: .7 });
    SEARCHP.forEach((s, i) => { s.visible = true; s.position.set(-120 + i * 32 + (i % 2) * 8, 46 + (i % 3) * 4, -30 + (i % 2) * 10 - u * 16); s.rotation.y = Math.PI; });
    SHIPS.forEach((s, i) => { s.visible = true; s.position.set(-60 + i * 130, 0, 80 + i * 40 - u * 3); s.rotation.y = Math.PI + .1; });
    if (PORT) setCam([-60, 45, 250], [0, 12, 0], 62, t, .01);
    else setCam([-80 + u * 4, 40, 260], [0, 10, 0], 40, t, .01);
  },
  search_sea(u, d, t) {
    seaSet("seaDay", { ax: 0, az: 0, amp: .8, low: false }); const S = SHIPS[0]; S.visible = true; S.position.set(0, -.6, 0); S.rotation.set(0, Math.PI * .5, Math.sin(t * .6) * .015); S.updateMatrixWorld(true);
    const down = ss(u, d * .45, d * .6), L = (x, y, z) => S.localToWorld(PV.set(x, y, z)).toArray();
    DECK.forEach((F, i) => { BINO[i].visible = true; const p = L(2.2 - i * .6, 3.35, 12.6 + i * 1.4); showB(F, true);
      const up = 1 - down;
      standB(F, p[0], p[2], S.rotation.y + Math.PI / 2 + (i ? .1 : -.1) + (i ? down * 1.1 : -down * .4), t, { y: p[1], abs: true, a: [[.35 + 1.4 * up, .12 + .13 * up], [.35 + 1.4 * up, .12 + .13 * up]], hp: -.05 * up });
      faceB(F, { e: down > .5 ? "wide" : "open", b: "worry", m: i === 1 && down > .5 ? "o" : "flat", talk: i === 1 && down > .5 && u < d - .4 }); });
    const cut = d * .45;
    if (u < cut) { const k = u / cut; setCam(mix3(L(3.2, 5.5, 19.5), L(3.0, 5.4, 18.8), k), L(2.4, 5.0, 13.2), PORT ? 54 : 40, t, .006); pl(PL[1], ...L(4.5, 7.5, 16), 1.8, 0xfff0dc, 10); }
    else { const k = sm(clamp((u - cut) / (d - cut))); setCam(mix3(L(7.4, 5.1, 13.4), L(6.8, 5.1, 13.4), k), L(1.9, 5.05, 13.3), PORT ? 52 : 38, t, .006); pl(PL[1], ...L(5.5, 7, 13.4), 2.2, 0xfff0dc, 10); }
    SHADOW_EXT = 20;
  },
  report(u, d, t) {
    use(BOARD); look("board"); const x0 = 60, z0 = -3000;
    pl(PL[0], x0, 4.6, z0 - 1, 3.2, 0xfff4e0, 12);
    OFF.forEach((F, i) => { showB(F, true); sitB(F, x0 - 2.8 + i * 2.8, z0 - 3.15, 0, .78, { a: [[.9, .08], [.9, .08]], hy: (i - 1) * -.15 }); faceB(F, { e: "open", b: i === 1 ? "down" : "n", m: "flat", talk: i === 1 && u > d * .3 && u < d * .8 }); });
    if (PORT) dolly([[x0, 2.6, z0 + 4.4], [x0, 2.0, z0 - 3], 56], [[x0, 2.5, z0 + 3.2], [x0, 2.1, z0 - 3], 52], u, d, t);
    else dolly([[x0 + 1.6, 2.7, z0 + 5.6], [x0, 2.0, z0 - 2.6], 40], [[x0 + 1.0, 2.6, z0 + 4.4], [x0, 2.05, z0 - 2.6], 36], u, d, t);
  },
  mother(u, d, t) {
    use(PARL); look("parlor"); const x0 = 120, z0 = -3000;
    pl(PL[0], x0, 3.4, z0 - 4.6, 3.2, 0xe8f0ff, 12); pl(PL[1], x0 - 1.6, 2.6, z0 - 1.4, 1.4, 0xffd8a0, 5);
    const up = ss(u, d * .45, d * .6); showB(MOTHER, true); PEN.visible = true;
    sitB(MOTHER, x0 - .4, z0 + .35, Math.PI, .62, { a: [[1.0 - up * .3, .1], [1.05 + Math.sin(t * 7) * .04 * (1 - up), .05]], hp: .35 - up * .45, hy: up * .15 });
    faceB(MOTHER, { e: "open", b: "worry", m: "flat", look: up > .5 ? 0 : 0 });
    if (PORT) dolly([[x0 + .8, 2.4, z0 - 3.4], [x0 - .3, 1.9, z0 + .2], 50], [[x0 + .6, 2.35, z0 - 2.8], [x0 - .35, 1.95, z0 + .2], 46], u, d, t);
    else dolly([[x0 + 2.6, 2.5, z0 - 4.0], [x0 - .2, 1.8, z0 - .3], 40], [[x0 + 2.0, 2.4, z0 - 3.3], [x0 - .3, 1.85, z0 - .1], 36], u, d, t);
    faceLight(MOTHER, 1.6);
  },
  magazine(u, d, t) { docShot("mag", u, d, t, { zoom: 1.02 }); },
  // ---- 06 the legend
  wreck(u, d, t) {
    bedSet(t); fishSchool(t, SB - 6, 6, -6);
    if (PORT) setCam([SB + 10 - u * 1.5, 7, 24 - u * 2], [SB - 4, 2, -8], 58, t, .01);
    else setCam([SB + 18 - u * 2, 8, 26 - u * 2.4], [SB - 4, 1.6, -8], 46, t, .01);
    wreckLight([SB - 2, 1.5, -6], .7); marineSnow(t);
  },
  wreck_cu(u, d, t) {
    bedSet(t); fishSchool(t, SB + 4, 5, 6);
    if (PORT) dolly([[SB + 7, 3.6, 10], [SB, 2, 0], 52], [[SB + 5.6, 3.2, 8], [SB, 2, 0], 48], u, d, t, .01);
    else dolly([[SB + 9.5, 3.4, 9], [SB, 1.8, -.5], 40], [[SB + 7.5, 3.0, 7.4], [SB, 1.9, -.5], 36], u, d, t, .01);
    wreckLight([SB, 1.8, 0], .9); marineSnow(t);
  },
  wreck_num(u, d, t) {
    bedSet(t); const P = WRECKS[0]; P.g.updateMatrixWorld(true); const m = AW3(P, .7, .15, -4.3);
    if (PORT) dolly([AW3(P, 7.5, 2.4, -1.0), AW3(P, 0, .4, -3.6), 52], [AW3(P, 6.6, 2.0, -1.6), AW3(P, 0, .4, -3.8), 48], u, d, t, .006);
    else dolly([AW3(P, 4.6, 1.2, -2.6), m, 36], [AW3(P, 3.3, .8, -3.4), m, 32], u, d, t, .006);
    wreckLight(m, PORT ? .5 : .8); marineSnow(t);
  },
  file_closed(u, d, t) { docShot("file", u, d, t); },
  dawn_sea(u, d, t) {
    seaSet("seaDawn", { ax: 0, az: 0, amp: .45 }); ISL.visible = false;
    dolly([[0, 6, 40], [80, 10, -200], PORT ? 58 : 40], [[0, 12, 20], [80, 14, -200], PORT ? 58 : 40], u, d, t);
  },
  end(u, d, t) {
    seaSet("seaDusk", { ax: 0, az: 2000, amp: .8 }); const z0 = 1960 + u * SPD; formation(0, 40, z0, 0, t);
    setCam([-20, 34, z0 - 46], [0, 40, z0 + 30], PORT ? 56 : 38, t, .01);
  },
  // ---------------------------------------------------------------- the reel's own shots (9:16)
  r_hook(u, d, t) {
    seaSet("seaDusk", { ax: 0, az: 120, amp: .9 }); const z0 = 150 - u * SPD; formation(0, 26, z0, Math.PI, t);
    setCam([6, 22 + u * .2, z0 - 70 + u * 4], [0, 25, z0 - 10], 46, t, .01);
  },
  r_compass(u, d, t) {
    const sw = d * .45; seaSet("seaAft", { ax: 0, az: 120, amp: .6 }); const wild = Math.sin(t * 2.6) * 1.4 + Math.sin(t * 7.1) * .6 + t * .8;
    formation(0, 36, 120 + u * SPD, 0, t, { head: () => wild });
    if (u < sw) { AV[0].crew.visible = false; GLASS_M.opacity = .08; aCam(AV[0], [[0, 2.12, 1.62], [-.08, 1.5, 2.85], 46], [[0, 2.06, 1.8], [-.14, 1.46, 2.85], 36], u, sw, t, .006, sm, false);
      GLOVE.visible = true; const tap = Math.max(0, Math.sin(t * 5.5)) ** 4; GLOVE.position.set(...AW3(AV[0], -.06, 1.38, 2.74 - tap * .05)); GLOVE.rotation.copy(AV[0].g.rotation); faceKey(AV[0], 1.6); }
    else { cockpit(AV[0], TAYLOR, { a: radioArm(t, true), hy: -.1 }); faceB(TAYLOR, { e: "open", b: "worry", m: "flat", talk: true }); GLASS_M.opacity = .1;
      aCam(AV[0], [[1.4, 2.4, 4.4], [0, 1.6, 2.0], 50], [[1.2, 2.3, 4.0], [0, 1.6, 2.0], 46], u - sw, d - sw, t, .01, sm, false); faceKey(AV[0], 2.6); }
  },
  r_keys(u, d, t) { S2("map_keys")(u, d, t); },
  r_west(u, d, t) { S2("student")(u, d, t); },
  r_night(u, d, t) { if (u < d * .5) S2("night_form")(u, d * .5, t); else S2("night_ditch")(u - d * .5 + 1.2, d * .5 + 1.2, t); },
  r_mariner(u, d, t) { if (u < d * .55) S2("mariner")(u, d * .55, t); else S2("mariner_fly")(u - d * .55, d * .45, t); },
  r_search(u, d, t) { S2("search")(u, d, t); },
  r_wreck(u, d, t) { if (u < d * .5) S2("wreck")(u, d * .5, t); else S2("wreck_num")(u - d * .5, d * .5, t); },
  r_end(u, d, t) { S2("end")(u, d, t); },
  // ---- the YouTube thumbnail: Taylor in the cockpit, the compass spinning, the storm and his flight behind him
  thumb(u, d, t) {
    seaSet("seaStorm", { ax: 0, az: 300, amp: 1.2 }); formation(0, 34, 300, 0, 3.1, { head: () => 2.2 });
    cockpit(AV[0], TAYLOR, { a: radioArm(3, true), hy: -.25 }); faceB(TAYLOR, { e: "wide", b: "worry", m: "o", noBlink: true });
    GLASS_M.opacity = .06; aCam(AV[0], [[.75, 2.2, 3.7], [.42, 1.82, 1.8], 36], [[.75, 2.2, 3.7], [.42, 1.82, 1.8], 36], 1, 1, 3, 0, sm, false);
    faceKey(AV[0], 4.6, 0xffe0c8); pl(PL[1], ...AW3(AV[0], 1.5, 3.2, 3.6), 3, 0xc8d4ff, 6);
    rain(.3, { size: 6, speed: 30, wind: .3, near: 2.5 });
  },
};
function showToy(s, k) {                               // the little Avenger marker on the map, at a route point
  TOYA.g.visible = k > 0; if (!s) return;
  TOYA.g.position.set(s[0], .32, s[1] - 3040); TOYA.g.rotation.set(0, s[2] ?? 0, 0); TOYA.g.scale.setScalar(.045); TOYA.body.rotation.set(0, 0, 0);
  TOYA.gear.visible = false; TOYA.crew.visible = TOYA.crew2.visible = false; TOYA.disc.visible = false;
}
for (const k in SHOTS) { const f = SHOTS[k]; SHOTS[k] = (u, d, t, c) => { f(u, d, t, c); SEA_U.uT.value = NOW; if (SEA_ANCHOR && SEA_W.visible) SEA_W.position.set(camera.position.x, SEA_W.position.y, camera.position.z); }; }
