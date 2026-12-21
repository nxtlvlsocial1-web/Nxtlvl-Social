
// ================================================================ TRUE FILE 01: D.B. COOPER (Northwest Orient Flight 305, 24 Nov 1971)
// Sets, far apart in one world and shown one at a time: the airport (tarmac at the origin), the terminal hall (x -140),
// the storm sky (y 400), the 727's cabin (x 300) and cockpit (x 300, z 60), the forest near Ariel (x -300), Tena Bar on the
// Columbia (z 300), the desk with the case papers (z -300), the map table (z -340), the corkboard (x 30, z -300) and the FBI
// room (x 60, z -300). Shots named r_* are the 9:16 reel's. The jet is a toy 727 built in its own units (PS world units each).

const PS = 2;                                         // the plane's scale: its fuselage is about twice a figure's height
const PV = new THREE.Vector3();

// ---------------------------------------------------------------- the Boeing 727 (nose toward +z, wheels at y 0, belly at 1.15)
function slab(pts, depth, c, parent, rot) {          // a flat extruded shape: wings, fin, tailplanes
  const sh = new THREE.Shape(pts.map(([a, b]) => new THREE.Vector2(a, b)));
  const geo = new THREE.ExtrudeGeometry(sh, { depth, bevelEnabled: true, bevelThickness: .03, bevelSize: .03, bevelSegments: 1 }); geo.translate(0, 0, -depth / 2);
  const m = new THREE.Mesh(geo, pm(c)); m.castShadow = true; m.receiveShadow = true; m.rotation.set(...rot); parent.add(m); return m;
}
const WINDOW_EM = em(0xffd9a0, 0);
function makePlane(sc = PS) {
  const g = grp(WORLD), body = grp(g);
  const WHITE = 0xeef1f4, METAL = 0xb9c0c8, RED = 0xc8342c, DARK = 0x1a1d24;
  const fus = new THREE.Mesh(new THREE.CylinderGeometry(1.05, 1.05, 11, 28), pm(WHITE)); fus.rotation.x = Math.PI / 2; fus.position.set(0, 2.2, -.5); fus.castShadow = fus.receiveShadow = true; body.add(fus);
  const belly = new THREE.Mesh(new THREE.CylinderGeometry(1.06, 1.06, 11, 28, 1, true, Math.PI * .62, Math.PI * .76), pm(METAL, { side: DS })); belly.rotation.x = Math.PI / 2; belly.position.copy(fus.position); body.add(belly);
  const nose = new THREE.Mesh(new THREE.SphereGeometry(1.05, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), pm(WHITE)); nose.rotation.x = Math.PI / 2; nose.scale.set(1, 1.75, 1); nose.position.set(0, 2.2, 5); nose.castShadow = true; body.add(nose);
  const tailc = new THREE.Mesh(new THREE.CylinderGeometry(1.05, .42, 2.8, 28), pm(WHITE)); tailc.rotation.x = Math.PI / 2; tailc.position.set(0, 2.42, -7.4); tailc.castShadow = true; body.add(tailc);
  for (const s of [-1, 1]) bx(.04, .16, 11.2, 0x2a5aa8, s * 1.04, 2.35, -.4, body, false);                  // a blue cheatline
  for (let i = 0; i < 18; i++) for (const s of [-1, 1]) { const w = new THREE.Mesh(GEO.win ??= new RoundedBoxGeometry(.06, .24, .2, 2, .04), WINDOW_EM); w.position.set(s * .975, 2.62, 3.4 - i * .52); body.add(w); }
  for (const [x, z] of [[-.38, 6.04], [0, 6.23], [.38, 6.04]]) bx(.36, .2, .12, DARK, x, 2.98, z, body, false);   // the cockpit windows
  const flaps = [];
  for (const s of [-1, 1]) {                         // the wings (low, swept), with flaps that drop
    const wg = grp(body, s * .8, 1.62, .4); wg.rotation.z = s * .06;
    slab([[0, 1.5], [s * 7.2, -2.4], [s * 7.2, -3.2], [0, -1.6]], .18, WHITE, wg, [Math.PI / 2, 0, 0]);
    const fh = grp(wg, 0, 0, -1.55); slab([[s * .2, 0], [s * 6.6, -1.45], [s * 6.6, -1.95], [s * .2, -.6]], .08, METAL, fh, [Math.PI / 2, 0, 0]); flaps.push(fh);
    const tip = rb(.14, .12, .14, .05, 0, s * 7.25, 0, -2.75, wg, false); tip.material = em(s < 0 ? 0xff3030 : 0x30ff70, 2);
  }
  slab([[-5.6, 0], [-7.4, 3.6], [-8.6, 3.6], [-8.6, 0]], .22, RED, body, [0, -Math.PI / 2, 0]).position.set(0, 3.05, 0);     // the fin
  for (const s of [-1, 1]) slab([[0, -7.2], [s * 3.4, -8.6], [s * 3.4, -9.2], [0, -8.6]], .14, WHITE, body, [Math.PI / 2, 0, 0]).position.set(0, 6.6, 0);   // the T-tail
  for (const s of [-1, 1]) {                         // the three rear engines
    const e = new THREE.Mesh(new THREE.CylinderGeometry(.46, .4, 2.4, 18), pm(METAL)); e.rotation.x = Math.PI / 2; e.position.set(s * 1.72, 2.75, -6.1); e.castShadow = true; body.add(e);
    bx(.7, .14, .9, WHITE, s * 1.25, 2.75, -6.1, body); const ring = cyl(.34, .34, .05, DARK, s * 1.72, 2.75, -4.88, 16, body); ring.rotation.x = Math.PI / 2;
  }
  const ce = new THREE.Mesh(new THREE.CylinderGeometry(.5, .44, 1.6, 18), pm(METAL)); ce.rotation.x = Math.PI / 2; ce.position.set(0, 3.55, -5.2); body.add(ce);
  const gear = grp(body);
  for (const [x, z, r] of [[0, 4.2, .28], [-1.5, -.6, .36], [1.5, -.6, .36]]) { bx(.14, 1.0, .14, METAL, x, .9, z, gear); for (const d of [-.16, .16]) cyl(r, r, .2, DARK, x + d, r, z, 14, gear).rotation.z = Math.PI / 2; }
  // the aft airstair: hinged under the tail; open (1) puts its foot on the ground, more hangs lower in flight
  const stairH = grp(body, 0, 1.36, -6.0), stair = grp(stairH);
  bx(1.0, .08, 3.6, METAL, 0, 0, -1.8, stair); for (const s of [-1, 1]) bx(.06, .3, 3.6, METAL, s * .5, .12, -1.8, stair);
  for (let i = 0; i < 9; i++) bx(.9, .05, .2, 0x7d848c, 0, .07, -.25 - i * .4, stair);
  const hole = bx(1.0, .3, .9, 0x06070a, 0, 1.47, -6.45, body, false);            // the dark opening above the lowered stairs
  const vane = grp(body, .62, 1.3, -7.2); { const v = rb(.08, .36, .5, .03, 0xe0b020, 0, -.15, 0, vane); v.rotation.x = -.3; rb(.18, .1, .3, .03, 0x8a9098, 0, .02, 0, vane); }   // the Cooper vane
  const bea = [rb(.16, .1, .16, .04, 0, 0, 3.28, 0, body, false), rb(.16, .1, .16, .04, 0, 0, 1.13, 1, body, false)];
  bea.forEach((b) => (b.material = em(0xff2a2a, 2)));
  g.traverse((o) => { if (o.isMesh) o.frustumCulled = false; });
  g.visible = false;
  return { g, body, flaps, gear, stairH, stair, hole, vane, bea, sc };
}
const PLANE = makePlane(), PLANE2 = makePlane(), TOY = makePlane(.08);
TOY.g.traverse((o) => (o.castShadow = false));
function poseP(P, x, y, z, ry, o = {}) {      // o: pitch, roll, bump (tail up), stair (0..1.3), flaps (0..1), gear, lights (0..1), vane, hole
  P.g.visible = true; P.g.position.set(x, y, z); P.g.rotation.set(0, ry, 0); P.g.scale.setScalar(P.sc);
  P.body.rotation.set(-(o.pitch ?? 0) + (o.bump ?? 0), 0, o.roll ?? 0, "YXZ");
  const st = o.stair ?? 0; P.stair.visible = st > .02; P.stairH.rotation.x = -st * .387; P.hole.visible = st > .02 && o.hole !== false;
  P.flaps.forEach((f) => (f.rotation.x = -(o.flaps ?? 0) * .35));
  P.gear.visible = o.gear ?? true; P.vane.visible = !!o.vane;
  const bl = o.lights ?? 0; P.bea.forEach((b, i) => (b.material.emissiveIntensity = bl * (Math.sin(NOW * 6.3 + i * 2) > .55 ? 3.5 : .12)));
  P.g.updateMatrixWorld(true);
}
const pW = (P, x, y, z) => P.g.localToWorld(PV.set(x, y, z)).toArray();               // a point in the plane's own units, in the world
const pXZ = (P, x, z) => { const p = pW(P, x, 0, z); return [p[0], p[2]]; };
function pCam(P, A, B, u, d, t, sh = 0, e = sm) {                                     // a camera move given in the plane's own units
  const k = e(clamp(u / d)); setCam(pW(P, ...mix3(A[0], B[0], k)), pW(P, ...mix3(A[1], B[1], k)), lerp(A[2], B[2] ?? A[2], k), t, sh);
}
function stairPt(P, s) { P.stair.updateMatrixWorld(true); return P.stair.localToWorld(PV.set(0, .1, -s)).toArray(); }   // s: 0 (hinge) .. 3.6 (foot)

// ---------------------------------------------------------------- the people
const SUIT = 0x2b2f37;
const COOPER = makeBlock({ top: SUIT, pants: SUIT, shirt: 0xf4f2ec, tie: 0x0c0c10, lapel: 0x23262d, skin: 0xe6b48e, hair: "short", hairC: 0x2a221c, shoe: 0x141416, seed: 71 });
const PACK = grp(COOPER.torso, 0, TOR * .5, -TD / 2 - .16); rb(.7, .74, .3, .09, 0x5d6448, 0, 0, 0, PACK); rb(.5, .1, .06, .02, 0x3a3e30, 0, .2, -.16, PACK);   // the parachute on his back
for (const s of [-1, 1]) rb(.08, .7, .04, .02, 0x3a3e30, s * .26, TOR * .5, TD / 2 + .02, COOPER.torso).visible = false;
const STRAPS = COOPER.torso.children.slice(-2);
const BAG = rb(.64, .38, .32, .1, 0xb8a27e, 0, -.08, TD / 2 + .2, COOPER.hips); BAG.visible = false;                 // the money bag tied at his waist
const CARRY = grp(COOPER.arm[1], 0, -1.02, .05); rb(.14, .62, .9, .04, 0x6a4128, 0, 0, 0, CARRY); rb(.06, .08, .3, .02, 0x3a2418, 0, .36, 0, CARRY);   // his briefcase in hand
const CASE = grp(WORLD);                                                     // the briefcase on his lap (its lid swings open)
rb(1.0, .14, .7, .03, 0x15151a, 0, .07, 0, CASE);
const LID = grp(CASE, 0, .14, -.35); rb(1.0, .12, .7, .03, 0x15151a, 0, .06, .35, LID);
const CASEIN = grp(CASE, 0, .15, 0);
for (let i = 0; i < 6; i++) rb(.11, .11, .5, .04, 0xc8262a, -.36 + i * .12, .06, -.05, CASEIN);
rb(.24, .14, .3, .03, 0x3a3a44, .3, .08, .12, CASEIN);
for (let i = 0; i < 4; i++) { const w = bx(.02, .02, .55, [0xd03030, 0x2a7ad0, 0xe0c030, 0x30a050][i], -.2 + i * .14, .17, .05, CASEIN, false); w.rotation.y = .5 - i * .3; }
const UNIF = 0x2c4a7a;
const FLO = makeBlock({ top: UNIF, dress: UNIF, pants: 0xe7c4a8, shoe: 0x1a1a22, skin: 0xf0c8a4, hair: "bun", hairC: 0x8a5a32, pill: UNIF, seed: 12 });
const TINA = makeBlock({ top: UNIF, dress: UNIF, pants: 0xe7c4a8, shoe: 0x1a1a22, skin: 0xf2cfae, hair: "long", hairC: 0xb08a5a, pill: UNIF, seed: 22 });
const CAPT = makeBlock({ top: 0xf2f2f0, pants: 0x1e2230, tie: 0x1e2230, skin: 0xe8b890, hair: "short", hairC: 0x6a6a6a, pcap: 0x1e2230, seed: 31 });
const FO = makeBlock({ top: 0xf2f2f0, pants: 0x1e2230, tie: 0x1e2230, skin: 0xd8a47c, hair: "short", hairC: 0x3a2a1c, pcap: 0x1e2230, seed: 32 });
const ENG = makeBlock({ top: 0xf2f2f0, pants: 0x1e2230, tie: 0x1e2230, skin: 0xf0c8a0, hair: "short", hairC: 0x8a6a3a, seed: 33 });
const CLERK = makeBlock({ top: 0xb8302c, shirt: 0xf4f2ec, tie: 0x1a2a50, pants: 0x2a2a30, skin: 0xf0c8a4, hair: "bun", hairC: 0x5a3a20, seed: 41 });
const EMP = makeBlock({ top: 0x5a5048, coat: 0x4a5a6a, pants: 0x2a2a30, skin: 0xe0b088, hair: "short", hairC: 0x3a2a1a, hat: 0x3a3a40, seed: 42 });
const MONEYBAG = grp(EMP.arm[1], 0, -1.0, .1); rb(.6, .7, .45, .2, 0xb8a27e, 0, 0, 0, MONEYBAG); rb(.2, .14, .2, .06, 0x8a7a5a, 0, .4, 0, MONEYBAG);
const PAXC = [[0xc8803a, 0x5a4a3a, "short", 0x3a2a1a], [0x2f6a6a, 0x3a3a44, "long", 0x8a5a2a], [0x9a3a3a, 0x40424a, "short", 0x1a1a1a], [0xd8b04a, 0x5a4030, "bun", 0x5a3a20],
  [0x4a6a3a, 0x3a3226, "short", 0x7a5a3a], [0x7a4a8a, 0x2a2a30, "long", 0x2a1a10], [0x3a5a9a, 0x5a5048, "short", 0xa08050], [0xb86a4a, 0x3a3a3a, "short", 0x2a2018]];
const PAX = PAXC.map(([top, pants, hair, hairC], i) => makeBlock({ top, pants, hair, hairC, skin: [0xf0c8a4, 0xd8a47c, 0xa8724c, 0xf2d2b4][i % 4], seed: 50 + i }));
const AGENTS = [0x4a4a52, 0x5a4a3a, 0x3a3e4a].map((c, i) => makeBlock({ top: c, pants: c, shirt: 0xf0f0ea, tie: 0x2a1a1a, lapel: 0x2a2a30, hat: 0x2a2a2e, skin: [0xe8b890, 0xd09a70, 0xf0c8a0][i], hair: "short", hairC: 0x2a2018, seed: 60 + i }));
const SEARCH = [0x5a6040, 0x5a6040, 0xe8702a, 0x5a6040, 0xe8702a, 0x5a6040].map((c, i) => makeBlock({ top: c, pants: c === 0xe8702a ? 0x3a4a6a : 0x4a5034, hat: c === 0xe8702a ? null : 0x4a5034, hair: c === 0xe8702a ? "short" : "none", skin: [0xe8b890, 0xa8724c, 0xf0c8a4, 0xd8a47c][i % 4], hairC: 0x3a2a1a, seed: 80 + i }));
const BOY = makeBlock({ top: 0xc83a32, stripe: 0xf0e8d0, pants: 0x3a5a8a, skin: 0xf2cfae, hair: "short", hairC: 0x8a5a2a, scale: .68, seed: 90 });
const DAD = makeBlock({ top: 0x6a4a3a, coat: 0x4a6a8a, pants: 0x3a3a44, skin: 0xe8b890, hair: "short", hairC: 0x5a3a20, seed: 91 });
const MOM = makeBlock({ top: 0x8a4a5a, coat: 0xc89a5a, pants: 0x3a3a44, skin: 0xf0c8a4, hair: "long", hairC: 0x6a4a2a, seed: 92 });
const STICK = grp(BOY.arm[1], 0, -.7, .1); { const s = bx(.07, .07, 1.3, 0x7a5a32, 0, 0, .55, STICK); s.rotation.x = .2; }

// ---------------------------------------------------------------- the airport: tarmac, terminal, tower, lights (origin)
const TAR = grp(WORLD);
const wetM = new THREE.MeshStandardMaterial({ color: 0x2c2f35, roughness: .3, metalness: .12 });
plane(500, 500, wetM, 0, 0, 0, -Math.PI / 2, 0, TAR);
plane(320, 16, pm(0x22252a, { roughness: .45 }), 0, .005, 40, -Math.PI / 2, 0, TAR);
for (let i = -14; i <= 14; i++) bx(4, .02, .35, 0xe8e8e0, i * 10, .012, 40, TAR, false);                    // the runway's centre line
const edgeL = new THREE.InstancedMesh(new THREE.BoxGeometry(.25, .14, .25), em(0x3a6aff, 2.4), 122);
for (let i = 0; i < 122; i++) { M4.compose(PP.set(-150 + (i % 61) * 5, .07, i < 61 ? 32 : 48), Q.identity(), SC.set(1, 1, 1)); edgeL.setMatrixAt(i, M4); }
edgeL.frustumCulled = false; TAR.add(edgeL);
bx(.3, .02, 60, 0xd8b030, -8, .012, 8, TAR, false);
const TERM = grp(TAR, 0, 0, -48);
bx(110, 9, 14, 0xb3ada2, 0, 4.5, 0, TERM); bx(112, .8, 15, 0x8a847a, 0, 9.3, 0, TERM);
const termWin = new THREE.Mesh(new THREE.PlaneGeometry(106, 3.2), em(0xffd7a0, .6)); termWin.position.set(0, 4.6, 7.02); TERM.add(termWin);
for (let i = -26; i <= 26; i++) bx(.25, 3.4, .2, 0x6a645a, i * 2.05, 4.6, 7.1, TERM, false);
const TOWER = grp(TAR, 44, 0, -36); bx(2.6, 18, 2.6, 0xb3ada2, 0, 9, 0, TOWER); bx(5.4, 2.6, 5.4, 0x30343c, 0, 19.3, 0, TOWER);
const towerWin = bx(5.6, 1.6, 5.6, 0, 0, 19.4, 0, TOWER, false); towerWin.material = em(0x9fe0c8, .8); bx(6, .4, 6, 0x8a847a, 0, 20.8, 0, TOWER);
const POLES = [];
for (let i = 0; i < 6; i++) { const p = grp(TAR, -50 + i * 20, 0, -26); bx(.3, 14, .3, 0x6a6a70, 0, 7, 0, p); bx(2.2, .4, .8, 0x3a3a40, 0, 14, 0, p); const h = bx(2, .1, .6, 0, 0, 13.78, 0, p, false); h.material = em(0xffe6b0, 0); POLES.push(h); }
for (let i = 0; i < 12; i++) bx(30 + hash(i) * 30, 10 + hash(i * 3) * 16, 20, 0x2a3830, -200 + i * 36, 4, -160 - hash(i * 5) * 40, TAR, false);   // far hills
const CAR = grp(TAR); rb(4.2, 1.0, 2.0, .2, 0x2a3a5a, 0, .75, 0, CAR); rb(2.4, .8, 1.8, .2, 0x2a3a5a, -.2, 1.55, 0, CAR);
for (const z of [-.6, .6]) { const l = rb(.1, .3, .5, .05, 0, 2.12, .8, z, CAR, false); l.material = em(0xfff0c0, 2); }
for (const [x, z] of [[-1.4, -1], [1.4, -1], [-1.4, 1], [1.4, 1]]) cyl(.38, .38, .3, 0x111114, x, .38, z, 12, CAR).rotation.x = Math.PI / 2;
const BEACON = rb(.4, .25, .4, .1, 0, -.3, 2.05, 0, CAR, false); BEACON.material = em(0xff2020, 0);

// ---------------------------------------------------------------- the terminal hall and the Northwest counter (x -140)
const HALL = grp(WORLD, -140, 0, 0);
const hallR = roomB(HALL, 24, 14, 6.5, { floor: pm(0x8a8070, { roughness: .35 }), wall: pm(0xd8d0bf), ceil: pm(0xe6e0d4) }); hallR.e.visible = false;
rb(11, 1.25, 1.3, .06, 0x3d6a7a, 0, .62, -3, HALL); rb(11.2, .08, 1.5, .03, 0xe8e2d4, 0, 1.28, -3, HALL);
const nwSign = plane(9, 1.4, pm(0xffffff, { name: "nw" }), 0, 4.4, -6.97, 0, 0, HALL); LATE.push([nwSign.material, "nw"]);
const board = plane(6.4, 2.6, pm(0xffffff, { name: "board" }), -7.6, 3.4, -6.96, 0, 0, HALL); LATE.push([board.material, "board"]);
plane(14, 6.5, new THREE.MeshStandardMaterial({ color: 0x9ab0c0, transparent: true, opacity: .14, roughness: .05, metalness: .3 }), 11.95, 3.25, 0, 0, -Math.PI / 2, HALL);
for (let i = -3; i <= 3; i++) bx(.18, 6.5, .18, 0x5a5650, 11.9, 3.25, i * 2.3, HALL, false);
bx(.3, .4, 14, 0x5a5650, 11.9, .2, 0, HALL, false);
plane(60, 60, wetM, 40, -.02, 0, -Math.PI / 2, 0, HALL);                    // the apron outside the glass
for (let i = 0; i < 3; i++) { cyl(.06, .06, 1.0, 0xc8a040, -3 + i * 3, .5, 1.8, 8, HALL); cyl(.2, .25, .08, 0x2a2a2a, -3 + i * 3, .04, 1.8, 10, HALL); }
for (let i = 0; i < 2; i++) bx(3, .08, .08, 0xb02a2a, -1.5 + i * 3, .92, 1.8, HALL, false);
for (const x of [-9, -5]) { rb(3.2, .5, 1, .1, 0x6a5040, x, .5, 5, HALL); rb(3.2, 1, .3, .1, 0x6a5040, x, 1.1, 5.4, HALL); }

// ---------------------------------------------------------------- the cabin (x 300): rows 13 to 18, the rear bulkhead and its door at z 0
const CX = 300;
const CAB = grp(WORLD, CX, 0, 0);
const SEATX = [-5.15, -3.45, -1.75, 1.75, 3.45, 5.15], ROWZ = (row) => 1.9 + (18 - row) * 1.75;
plane(12.4, 14, pm(0x4a4f5e, { roughness: .9 }), 0, 0, 7, -Math.PI / 2, 0, CAB);
plane(1.8, 14, pm(0x6a3a32, { roughness: .9 }), 0, .005, 7, -Math.PI / 2, 0, CAB);
plane(12.4, 14, pm(0xe8e4dc), 0, 4.0, 7, Math.PI / 2, 0, CAB);
const cabStrip = plane(.6, 13.5, em(0xfff2dc, .9), 0, 3.98, 7, Math.PI / 2, 0, CAB);
const winTexDay = pix(256, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#8f9aa8"); gr.addColorStop(.6, "#c9d0d8"); gr.addColorStop(1, "#aab2bc"); g.fillStyle = gr; g.fillRect(0, 0, w, h); for (let k = 0; k < 14; k++) { g.fillStyle = `rgba(255,255,255,${.2 + hash(k) * .3})`; g.beginPath(); g.ellipse(hash(k * 3) * w, h * (.5 + hash(k * 5) * .4), 40 + hash(k) * 60, 12 + hash(k * 7) * 10, 0, 0, 7); g.fill(); } });
const winTexNight = pix(128, 128, (g, w, h) => { g.fillStyle = "#06080e"; g.fillRect(0, 0, w, h); for (let k = 0; k < 40; k++) { g.fillStyle = `rgba(160,180,220,${.1 + hash(k) * .2})`; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 1, 4 + hash(k) * 8); } });
const cabWinM = new THREE.MeshBasicMaterial({ map: winTexDay });
for (const s of [-1, 1]) {
  plane(14, 4, pm(0xe2ddd2), s * 6.2, 2, 7, 0, -s * Math.PI / 2, CAB);
  bx(2.4, .8, 13.6, 0xdcd6ca, s * 4.9, 3.45, 7, CAB); bx(2.4, .05, 13.6, 0x8a847a, s * 4.9, 3.04, 7, CAB, false);
  for (let r = 13; r <= 18; r++) { const z = ROWZ(r) + .3; rb(.12, 1.08, .8, .12, 0xc8c2b6, s * 6.12, 1.85, z, CAB, false); plane(.58, .86, cabWinM, s * 6.05, 1.85, z, 0, -s * Math.PI / 2, CAB); }
  plane(14, .5, pm(0x5a5f6e), s * 6.15, .25, 7, 0, -s * Math.PI / 2, CAB);
}
const SEATS = {};
for (let r = 13; r <= 18; r++) for (let i = 0; i < 6; i++) {
  const sg = grp(CAB, SEATX[i], 0, ROWZ(r)); SEATS[`${r}${"ABCDEF"[i]}`] = sg;
  rb(1.58, .24, 1.0, .08, 0xc86a32, 0, .5, 0, sg); rb(1.58, 1.55, .26, .1, 0xc86a32, 0, 1.25, -.52, sg); rb(1.2, .36, .29, .08, 0xf2eee4, 0, 1.86, -.52, sg);
  bx(.12, .5, .9, 0x7a7466, -.79, .65, -.02, sg); if (i === 2 || i === 5) bx(.12, .5, .9, 0x7a7466, .79, .65, -.02, sg);
  bx(1.2, .5, .1, 0x5a5650, 0, .25, .3, sg, false);
}
bx(12.4, 4, .3, 0xd8d2c6, 0, 2, -.15, CAB);                                     // the rear bulkhead
bx(12.4, 4, .2, 0xbfb8aa, 0, 2, 13.4, CAB);                                     // the forward bulkhead
const AFTDOOR = grp(CAB, 0, 0, .02);
bx(.18, 2.7, .2, 0xb8b2a6, -.85, 1.35, 0, AFTDOOR); bx(.18, 2.7, .2, 0xb8b2a6, .85, 1.35, 0, AFTDOOR); bx(1.9, .18, .2, 0xb8b2a6, 0, 2.7, 0, AFTDOOR);
plane(1.5, 2.6, new THREE.MeshBasicMaterial({ color: 0x020305 }), 0, 1.3, .005, 0, 0, AFTDOOR);
const aftLeafH = grp(AFTDOOR, -.75, 0, .05); rb(1.5, 2.6, .08, .03, 0x9a958a, .75, 1.3, 0, aftLeafH); rb(.12, .12, .1, .04, 0x5a5650, 1.3, 1.3, .06, aftLeafH);
const JUMP = grp(CAB, -1.6, 0, .3); rb(1.2, .18, .7, .05, 0x5a6070, 0, .53, .1, JUMP); rb(1.2, 1.1, .12, .05, 0x5a6070, 0, 1.2, -.2, JUMP); bx(.1, .5, .1, 0x5a5650, 0, .22, .1, JUMP);
const DRINK = grp(CAB, -2.55, .92, ROWZ(18) + .15); const GLASS = cyl(.08, .07, .22, 0, 0, .11, 0, 12, DRINK); GLASS.material = new THREE.MeshStandardMaterial({ color: 0xd8a860, transparent: true, opacity: .85, roughness: .1 });
rb(.22, .02, .22, .01, 0xf4f0e6, 0, 0, 0, DRINK);
const NOTE = rb(.3, .02, .2, .005, 0xf8f6ee, 0, 0, 0, WORLD); NOTE.visible = false;
const PAD = rb(.34, .03, .46, .01, 0xf4f0e0, 0, 0, 0, WORLD); PAD.visible = false;
const TIEOBJ = grp(WORLD); rb(.14, .04, .12, .02, 0x0c0c10, 0, .02, 0, TIEOBJ); { const b = rb(.11, .03, .82, .02, 0x0c0c10, .05, .02, -.47, TIEOBJ); b.rotation.y = .12; } rb(.07, .02, .3, .01, 0xd0d0d8, .02, .045, -.22, TIEOBJ);

// ---------------------------------------------------------------- the cockpit (x 300, z 60)
const CZ = 60;
const CKP = grp(WORLD, CX, 0, CZ);
plane(6, 6, pm(0x2a2d34), 0, 0, 0, -Math.PI / 2, 0, CKP); plane(6, 6, pm(0x3a3d44), 0, 3.6, 0, Math.PI / 2, 0, CKP);
for (const s of [-1, 1]) plane(6, 3.6, pm(0x4a4d55), s * 3, 1.8, 0, 0, -s * Math.PI / 2, CKP);
plane(6, 3.6, pm(0x4a4d55), 0, 1.8, -3, 0, 0, CKP);
rb(5.4, 1.2, .5, .06, 0x202228, 0, 1.75, 2.4, CKP); const panelFace = plane(5.2, 1.1, em(0xffffff, 1), 0, 1.75, 2.14, 0, Math.PI, CKP); LATE.push([panelFace.material, "panel", "emissiveMap"]);
rb(5.6, .2, .8, .05, 0x15161a, 0, 2.38, 2.3, CKP);
const ckWinM = new THREE.MeshBasicMaterial({ map: winTexDay });
for (const [x, ry] of [[-1.6, .35], [0, 0], [1.6, -.35]]) plane(1.5, .9, ckWinM, x, 2.95, 2.7 - Math.abs(x) * .25, 0, Math.PI + ry, CKP);
bx(6, .5, .2, 0x2a2d34, 0, 3.55, 2.75, CKP, false); bx(6, .3, .2, 0x2a2d34, 0, 2.45, 2.8, CKP, false);
const WARN = rb(.26, .16, .04, .02, 0, .9, 1.95, 2.12, CKP, false); WARN.material = em(0xffa020, 0);
const warnTag = plane(.5, .14, pm(0xffffff, { name: "aftstair" }), .9, 1.78, 2.13, 0, Math.PI, CKP); LATE.push([warnTag.material, "aftstair"]);
rb(.8, .9, 1.4, .06, 0x2a2d34, 0, .8, 1.2, CKP);
for (const [x, z, ry] of [[-.95, .0, 0], [.95, 0, 0], [2.0, -.7, -Math.PI / 2]]) { const sg = grp(CKP, x, 0, z, ry); rb(1.3, .3, 1.1, .1, 0x3a3226, 0, .62, 0, sg); rb(1.3, 1.5, .3, .12, 0x3a3226, 0, 1.4, -.55, sg); }
rb(.2, 1.6, 2.2, .05, 0x202228, 2.86, 1.8, -.6, CKP); const engFace = plane(2.1, 1.5, em(0xffffff, .9), 2.74, 1.8, -.6, 0, -Math.PI / 2, CKP); LATE.push([engFace.material, "panel", "emissiveMap"]);
const HANDSET = rb(.1, .34, .1, .04, 0x1a1a1e, .02, -.7, .08, CAPT.arm[0]); HANDSET.visible = false;
const CKPAPER = rb(.3, .02, .4, .005, 0xf8f6ee, 0, -.74, .2, CAPT.arm[1]); CKPAPER.visible = false;

// ---------------------------------------------------------------- the storm sky (y 400): clouds below and to the sides, a far dark ground with town lights
const SKY_Y = 400;
const SKYS = grp(WORLD, 0, SKY_Y, 0);
const CLOUD_LO = cloudField(SKYS, 80, [-140, 140], [-34, -22], [-200, 400], 10, 0x3a4256, 3);
const CLOUD_MID = [cloudField(SKYS, 20, [-110, -32], [-8, 16], [-200, 400], 7, 0x485068, 9), cloudField(SKYS, 20, [32, 110], [-8, 16], [-200, 400], 7, 0x485068, 19)];
const CLOUD_DAY = cloudField(SKYS, 70, [-160, 160], [-16, -8], [-200, 400], 11, 0xf2f4f8, 21);
const GROUND_FAR = plane(1200, 1200, pm(0x0b100c), 0, -90, 150, -Math.PI / 2, 0, SKYS);
const farLM = em(0xffd08a, 2.4); farLM.fog = false;
const LIGHTS_FAR = new THREE.InstancedMesh(new THREE.BoxGeometry(.8, .4, .8), farLM, 240);
for (let i = 0; i < 240; i++) { const cl = Math.floor(i / 12); M4.compose(PP.set((hash(cl) - .5) * 400 + (hash(i * .7) - .5) * 30, -89.6, hash(cl * 7) * 500 - 100 + (hash(i * 3.1) - .5) * 30), Q.identity(), SC.set(1, 1, 1)); LIGHTS_FAR.setMatrixAt(i, M4); }
LIGHTS_FAR.frustumCulled = false; SKYS.add(LIGHTS_FAR);

// ---------------------------------------------------------------- the forest near Ariel (x -300): hills, pines
const FX = -300;
const FOR = grp(WORLD, FX, 0, 0);
const GYf = (x, z) => 1.6 * Math.sin(x * .045 + 1) * Math.cos(z * .05) + .9 * Math.sin(x * .11 + z * .07);
{ const geo = new THREE.PlaneGeometry(320, 320, 80, 80); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, GYf(p.getX(i), p.getZ(i))); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, pm(0x3a4a30, { roughness: .95, flatShading: true })); m.receiveShadow = true; FOR.add(m); }
const forSpots = []; for (let i = 0; i < 1500; i++) { const x = (hash(i * 1.7) - .5) * 300, z = (hash(i * 2.9) - .5) * 300; if (Math.abs(x) < 8 && z > -60 && z < 30) continue; forSpots.push([x, z, 1.3 + hash(i * 4.1) * 1.4]); }
forest(FOR, forSpots, { gy: GYf, leaf: 0x2e5236, seed: 3 });
const FERN = new THREE.InstancedMesh(rbg(1, .3, 1, .1), pm(0x4a6a38, { roughness: .9 }), 300);
for (let i = 0; i < 300; i++) { const x = (hash(i * 5.5) - .5) * 60, z = (hash(i * 6.6) - .5) * 80; M4.compose(PP.set(x, GYf(x, z) + .1, z), Q.identity(), SC.set(.8 + hash(i) * .8, 1, .8 + hash(i * 2) * .8)); FERN.setMatrixAt(i, M4); }
FERN.frustumCulled = false; FERN.receiveShadow = true; FOR.add(FERN);

// ---------------------------------------------------------------- Tena Bar on the Columbia (z 300): a sandbar, the river, the far bank
const RZ = 300;
const RIV = grp(WORLD, 0, 0, RZ);
const GYr = (x, z) => (z < 6 ? .25 * Math.sin(x * .3) * Math.sin(z * .4) + Math.max(0, -z - 10) * .08 : .3 - (z - 6) * .12);
{ const geo = new THREE.PlaneGeometry(200, 60, 100, 30); geo.rotateX(-Math.PI / 2); geo.translate(0, 0, -14); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, GYr(p.getX(i), p.getZ(i)));
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, pm(0xb7a684, { roughness: .95, flatShading: true })); m.receiveShadow = true; RIV.add(m); }
const RIVER = waterB(RIV, 300, 160, 0, .02, 86, 0x46545e, [20, 10]);
const farSpots = []; for (let i = 0; i < 260; i++) farSpots.push([(hash(i * 3.3) - .5) * 260, 152 + hash(i * 7.7) * 28, 2 + hash(i) * 1.6]);
for (let i = 0; i < 140; i++) farSpots.push([(hash(i * 8.1) - .5) * 200, -32 - hash(i * 9.3) * 11, 1.6 + hash(i * 2) * 1.2]);
plane(320, 40, pm(0x34402c), 0, .4, 168, -Math.PI / 2, 0, RIV);
forest(RIV, farSpots, { gy: (x, z) => (z > 100 ? .4 : GYr(x, z)), leaf: 0x34503a, seed: 7, cast: false });
const LOGS = grp(RIV, -3, 0, -1); for (let i = 0; i < 3; i++) { const l = cyl(.16, .16, 2.4, 0x7a5a3a, 0, .18, i * .4 - .4, 8, LOGS); l.rotation.z = Math.PI / 2; l.rotation.y = i * .6; }
const STONES = grp(RIV, 1.2, 0, -.6); for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; rb(.3, .2, .3, .08, 0x8a8a84, Math.cos(a) * .7, .1, Math.sin(a) * .7, STONES); }
const BUNDLES = [0, 1, 2].map((i) => { const b = rb(.62, .14, .3, .05, 0x7a8a6a, 2.35 + i * .5 - .5, -.2, .6 + (i % 2) * .35, RIV); b.rotation.y = .4 * i - .3; return b; });
for (const b of BUNDLES) rb(.08, .16, .32, .02, 0x6a4a2a, 0, 0, 0, b);
const DIGHOLE = new THREE.Mesh(new THREE.CircleGeometry(.95, 18), pm(0x8a7a5a, { roughness: 1 })); DIGHOLE.rotation.x = -Math.PI / 2; DIGHOLE.position.set(2.35, .075, .75); RIV.add(DIGHOLE);

// ---------------------------------------------------------------- the desk with the case papers (z -300), the map table (z -340), the corkboard, the FBI room
const DESK = deskB(WORLD, 0, -300, 18, 11);
const DOCS = {};
for (const [k, w, h, x, z, rz] of [["ticket", 2.6, 1.15, -5.2, -2.6, .06], ["demands", 2.0, 1.45, -1.2, -2.8, -.04], ["news", 3.2, 4.2, 4.6, -1.8, .05], ["poster", 2.8, 3.7, -4.4, 2.2, -.05],
  ["blue", 4.4, 2.6, 2.2, 2.8, .02], ["file", 2.6, 3.4, -.8, .6, -.08], ["twenty", 1.4, .6, -5.0, -1.2, -.2]]) { DOCS[k] = sheet(DESK, w, h, k, x, .012 + hash(x) * .004, z, rz); DOCS[k].userData.wh = [w, h]; }
const LAMPD = lampB(DESK, 7.6, 0, -3.8); LAMPD.scale.setScalar(2.2);
const PEN = rb(.06, .06, .9, .03, 0x1a1a22, 1.2, .04, -1.6, DESK); PEN.rotation.y = .7;
const MAPT = grp(WORLD, 0, 0, -340);
bx(14, .5, 9.6, 0x3a2414, 0, -.26, 0, MAPT);
sheet(MAPT, 13, 9, "map", 0, .01, 0, 0);
const ROUTE_CIRCLE = routeB(MAPT, Array.from({ length: 49 }, (_, i) => { const a = i / 48 * Math.PI * 2 * 1.5 - 1.2; return [-2.15 + Math.cos(a) * .9, -2.15 + Math.sin(a) * .75]; }), { c: 0xe8463c });
const ROUTE_SOUTH = routeB(MAPT, [[-2.0, -2.1], [-1.6, -1.2], [-1.0, -.3], [-.35, .35], [.05, 1.3], [.3, 2.8], [.5, 4.3]], { c: 0xe8463c, w: .09 });
const ZONE = new THREE.Mesh(new THREE.RingGeometry(.5, .64, 40), new THREE.MeshBasicMaterial({ color: 0xffc23a, transparent: true })); ZONE.rotation.x = -Math.PI / 2; ZONE.position.set(.02, .03, .72); MAPT.add(ZONE);
const CORK = grp(WORLD, 30, 0, -300);
plane(40, 20, pm(0x2a2420), 0, 5, -.2, 0, 0, CORK); plane(40, 30, pm(0x3a302a), 0, 0, 10, -Math.PI / 2, 0, CORK);
const corkB = plane(12, 6.4, pm(0xffffff, { name: "cork" }), 0, 4.2, 0, 0, 0, CORK); LATE.push([corkB.material, "cork"]);
bx(12.6, .3, .2, 0x6a4a2a, 0, 7.45, .05, CORK); bx(12.6, .3, .2, 0x6a4a2a, 0, .95, .05, CORK);
const FBX = 60, FBZ = -300;
const FBI = grp(WORLD, FBX, 0, FBZ);
roomB(FBI, 20, 16, 5.5, { floor: pm(0x6a6a62, { roughness: .6 }), wall: pm(0xc8c4b4), ceil: pm(0xdcd8cc) });
for (let i = -1; i <= 1; i++) plane(1, 6, em(0xf4fbff, 1.2), i * 5, 5.48, 0, Math.PI / 2, 0, FBI);
rb(8, .2, 3.4, .04, 0x7a6a50, 0, 1.4, 0, FBI); for (const [x, z] of [[-3.7, -1.5], [3.7, -1.5], [-3.7, 1.5], [3.7, 1.5]]) bx(.15, 1.4, .15, 0x4a4036, x, .7, z, FBI);
const STACKS = new THREE.InstancedMesh(rbg(.62, .22, .28, .03), pm(0x8fa88a, { roughness: .8 }), 96);
for (let i = 0; i < 96; i++) { const c = i % 12, r = Math.floor(i / 12) % 4, l = Math.floor(i / 48); M4.compose(PP.set(-3.3 + c * .6, 1.62 + l * .22, -1.1 + r * .55), Q.identity(), SC.set(1, 1, 1)); STACKS.setMatrixAt(i, M4); }
STACKS.castShadow = true; STACKS.frustumCulled = false; FBI.add(STACKS);
const BANDS = new THREE.InstancedMesh(new THREE.BoxGeometry(.1, .23, .29), pm(0xf0eadc), 96); for (let i = 0; i < 96; i++) { STACKS.getMatrixAt(i, M4); BANDS.setMatrixAt(i, M4); } BANDS.frustumCulled = false; FBI.add(BANDS);
const CAM35 = grp(FBI, 2.2, 1.5, .9); bx(.1, 2.2, .1, 0x2a2a2e, 0, 1.1, 0, CAM35); rb(.6, .4, .5, .06, 0x1a1a1e, 0, 2.2, .1, CAM35); cyl(.14, .16, .4, 0x2a2a2e, 0, 1.95, .1, 10, CAM35);
const FLASH = rb(.3, .2, .1, .04, 0, .3, 2.45, .1, CAM35, false); FLASH.material = em(0xf4f8ff, 0);
const CHUTES = grp(FBI, 0, 0, 5.2); rb(7, .2, 2.2, .04, 0x6a5a44, 0, 1.4, 0, CHUTES);
for (const [x, z] of [[-3.2, -.9], [3.2, -.9], [-3.2, .9], [3.2, .9]]) bx(.15, 1.4, .15, 0x4a4036, x, .7, z, CHUTES);
for (let i = 0; i < 4; i++) { rb(1.1, .5, 1.3, .14, i < 2 ? 0x5d6448 : 0xe8e4d8, -2.4 + i * 1.6, 1.76, 0, CHUTES); rb(.1, .34, .1, .03, 0xd0c040, -2.4 + i * 1.6 + .3, 2.05, .45, CHUTES); }
const SETS = [TAR, HALL, CAB, CKP, SKYS, FOR, RIV, DESK, MAPT, CORK, FBI];
const use = (...g) => g.forEach((s) => (s.visible = true));

// ---------------------------------------------------------------- the canvas textures (made after the fonts load)
function sketchHead(g, x, y, s) {           // a pencil sketch of the blocky man: hair, face, a collar and a tie
  g.save(); g.translate(x, y); g.scale(s, s); g.lineWidth = 3; g.strokeStyle = "#2a2622"; g.fillStyle = "rgba(40,36,32,.08)";
  g.beginPath(); g.roundRect(-70, -80, 140, 130, 22); g.fill(); g.stroke();
  g.fillStyle = "rgba(40,36,32,.55)"; g.beginPath(); g.roundRect(-76, -96, 152, 40, 14); g.fill();
  g.fillStyle = "#2a2622"; for (const s2 of [-1, 1]) { g.beginPath(); g.ellipse(s2 * 28, -18, 7, 10, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(s2 * 40, -38); g.lineTo(s2 * 16, -36); g.stroke(); }
  g.beginPath(); g.moveTo(-12, 22); g.lineTo(12, 22); g.stroke();
  g.beginPath(); g.moveTo(-80, 140); g.lineTo(-60, 60); g.lineTo(60, 60); g.lineTo(80, 140); g.stroke();
  g.beginPath(); g.moveTo(-26, 58); g.lineTo(0, 86); g.lineTo(26, 58); g.stroke(); g.fillStyle = "rgba(20,18,16,.8)"; g.beginPath(); g.moveTo(-8, 86); g.lineTo(8, 86); g.lineTo(5, 140); g.lineTo(-5, 140); g.fill();
  for (let k = 0; k < 40; k++) { g.strokeStyle = `rgba(40,36,32,${.05 + hash(k) * .08})`; g.beginPath(); const a = -70 + hash(k * 3) * 140, b = -80 + hash(k * 5) * 120; g.moveTo(a, b); g.lineTo(a + 30, b + 18); g.stroke(); }
  g.restore();
}
function TEXTURES(T) {
  const TYPE = (s) => `700 ${s}px JBMono, monospace`, SERIF = (s) => `${s}px ISerif, serif`;
  T.ticket = paperTex("ticket", 1040, 460, (g, w, h) => {
    g.fillStyle = "#b8302c"; g.fillRect(0, 0, w, 86); g.fillStyle = "#fff"; g.font = FONT(800, 46); g.fillText("NORTHWEST ORIENT", 34, 60); g.font = TYPE(24); g.fillText("PASSENGER TICKET", w - 300, 56);
    [["NAME OF PASSENGER", "COOPER / DAN"], ["FLIGHT", "305"], ["FROM", "PORTLAND"], ["DATE", "24 NOV 71"], ["TO", "SEATTLE"], ["FARE", "$20.00  CASH"]].forEach(([a, b], i) => {
      const x = 40 + (i % 2) * 500, y = 150 + Math.floor(i / 2) * 104; g.fillStyle = "#8a7a6a"; g.font = TYPE(20); g.fillText(a, x, y); g.fillStyle = "#1c1a18"; g.font = TYPE(38); g.fillText(b, x, y + 44); });
  });
  T.twenty = paperTex("twenty", 560, 240, (g, w, h) => { g.strokeStyle = "#3a5a3a"; g.lineWidth = 10; g.strokeRect(14, 14, w - 28, h - 28); g.fillStyle = "#3a5a3a"; g.font = FONT(800, 80); g.fillText("20", 40, 110); g.fillText("20", w - 140, h - 40); g.beginPath(); g.ellipse(w / 2, h / 2, 60, 76, 0, 0, 7); g.lineWidth = 5; g.stroke(); }, { bg: "#d8dccb" });
  T.demands = paperTex("demands", 800, 580, (g, w, h) => {
    g.fillStyle = "#1c1a18"; g.font = FONT(700, 50);
    ["$200,000 IN NEGOTIABLE", "AMERICAN CURRENCY", "4 PARACHUTES", "FUEL TRUCK AT SEATTLE", "NO FUNNY STUFF"].forEach((l, i) => { g.save(); g.translate(56, 110 + i * 98); g.rotate((hash(i) - .5) * .03); g.fillText(l, 0, 0); g.restore(); });
  });
  T.news = paperTex("news", 900, 1180, (g, w, h) => {
    g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(96); g.fillText("The Evening Ledger", w / 2, 110); g.fillRect(40, 132, w - 80, 4); g.font = TYPE(20); g.fillText("FRIDAY, NOVEMBER 26, 1971", w / 2, 166); g.fillRect(40, 182, w - 80, 2);
    g.font = FONT(800, 92); ["SKYJACKER", "'D.B. COOPER'", "JUMPS WITH", "$200,000"].forEach((l, i) => g.fillText(l, w / 2, 290 + i * 96));
    g.strokeStyle = "#1c1a18"; g.lineWidth = 3; g.strokeRect(80, 690, 340, 400); sketchHead(g, 250, 860, 1.25);
    g.fillStyle = "rgba(28,26,24,.55)"; for (let i = 0; i < 26; i++) g.fillRect(460, 700 + i * 15, 360 - hash(i) * 60, 6);
  });
  T.poster = paperTex("poster", 840, 1110, (g, w, h) => {
    g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = FONT(800, 120); g.fillText("WANTED", w / 2, 150); g.font = TYPE(30); g.fillText("FOR AIR PIRACY", w / 2, 210);
    g.strokeStyle = "#1c1a18"; g.lineWidth = 4; g.strokeRect(150, 250, 540, 600); sketchHead(g, w / 2, 520, 2.4);
    g.font = TYPE(30); g.fillText("ALIAS  \"DAN COOPER\"", w / 2, 920); g.font = TYPE(22); g.fillStyle = "#4a4440";
    ["MID-40s  ·  ABOUT 5 FT 10  ·  DARK SUIT, BLACK TIE", "BOARDED FLIGHT 305, PORTLAND, NOV 24, 1971"].forEach((l, i) => g.fillText(l, w / 2, 980 + i * 40));
  }, { bg: "#ece4cf" });
  T.blue = paperTex("blue", 1320, 780, (g, w, h) => {
    g.strokeStyle = "rgba(220,235,255,.18)"; g.lineWidth = 1; for (let x = 0; x < w; x += 30) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y < h; y += 30) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    g.strokeStyle = "#e8f2ff"; g.lineWidth = 4;
    g.beginPath(); g.moveTo(1200, 420); g.quadraticCurveTo(1180, 360, 1090, 350); g.lineTo(340, 350); g.lineTo(170, 330); g.lineTo(80, 160); g.lineTo(30, 160); g.lineTo(70, 380); g.lineTo(240, 450); g.lineTo(1090, 460); g.quadraticCurveTo(1180, 455, 1200, 420); g.stroke();
    g.beginPath(); g.moveTo(140, 450); g.lineTo(70, 600); g.stroke(); for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(135 - i * 11, 462 + i * 23); g.lineTo(115 - i * 11, 462 + i * 23); g.stroke(); }
    g.fillStyle = "#e8f2ff"; g.font = TYPE(26); g.fillText("BOEING 727-100", w - 330, 70); g.fillText("AFT AIRSTAIR", 160, 680); g.beginPath(); g.moveTo(200, 655); g.lineTo(110, 570); g.stroke();
    for (let i = 0; i < 16; i++) g.fillRect(360 + i * 42, 376, 16, 20);
  }, { bg: "#1d4f8a" });
  T.file = paperTex("file", 780, 1020, (g, w, h) => {
    g.fillStyle = "#b8975a"; g.fillRect(0, 0, w, 60);
    g.fillStyle = "#2a2018"; g.font = TYPE(64); g.textAlign = "center"; g.fillText("NORJAK", w / 2, 360); g.font = TYPE(30); g.fillText("CASE FILE", w / 2, 300); g.fillText("NORTHWEST ORIENT FLIGHT 305", w / 2, 430); g.fillText("NOV 24, 1971", w / 2, 480);
    g.strokeStyle = "#7a2a22"; g.lineWidth = 6; g.save(); g.translate(w / 2, 700); g.rotate(-.12); g.strokeRect(-210, -60, 420, 120); g.fillStyle = "#7a2a22"; g.font = FONT(800, 64); g.fillText("INACTIVE", 0, 24); g.restore();
  }, { bg: "#c9a86a" });
  T.map = paperTex("map", 1820, 1260, (g, w, h) => {
    g.fillStyle = "#9cc0cc"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#e7dcbc"; g.beginPath(); g.moveTo(300, 0); g.bezierCurveTo(260, 300, 330, 600, 250, 900); g.lineTo(230, h); g.lineTo(w, h); g.lineTo(w, 0); g.closePath(); g.fill();
    g.fillStyle = "#9cc0cc"; g.beginPath(); g.moveTo(640, 0); g.bezierCurveTo(600, 120, 700, 200, 640, 300); g.bezierCurveTo(600, 380, 720, 420, 660, 500); g.bezierCurveTo(630, 560, 600, 520, 610, 440); g.bezierCurveTo(560, 300, 590, 150, 560, 0); g.closePath(); g.fill();
    g.strokeStyle = "#8ab4c4"; g.lineWidth = 16; g.beginPath(); g.moveTo(250, 880); g.bezierCurveTo(500, 840, 700, 900, 860, 860); g.bezierCurveTo(1000, 830, 1150, 870, 1400, 840); g.lineTo(w, 820); g.stroke();
    g.fillStyle = "#c8d8b0"; for (let k = 0; k < 40; k++) { g.beginPath(); g.ellipse(700 + hash(k) * 1000, 100 + hash(k * 3) * 1000, 30 + hash(k * 5) * 70, 20 + hash(k * 7) * 40, 0, 0, 7); g.fill(); }
    g.fillStyle = "#86a8b8"; g.beginPath(); g.ellipse(930, 770, 70, 18, -.3, 0, 7); g.fill();
    const city = (x, y, n, big) => { g.fillStyle = "#1c1a18"; g.beginPath(); g.arc(x, y, big ? 13 : 9, 0, 7); g.fill(); g.font = big ? FONT(800, 40) : FONT(700, 32); g.fillText(n, x + 22, y + 12); };
    city(640, 230, "SEATTLE", true); city(620, 420, "TACOMA"); city(700, 960, "PORTLAND", true); city(760, 905, "VANCOUVER"); city(900, 700, "ARIEL");
    g.font = FONT(600, 26); g.fillStyle = "#3a5a6a"; g.fillText("LAKE MERWIN", 960, 810);
    g.font = FONT(700, 30); g.fillText("PUGET SOUND", 380, 150); g.fillText("COLUMBIA RIVER", 300, 940); g.fillText("PACIFIC OCEAN", 40, 600);
    g.fillStyle = "#1c1a18"; g.font = TYPE(26); g.fillText("TO RENO", 960, h - 30); g.fillText("WASHINGTON", 1200, 300); g.fillText("OREGON", 1200, 1100);
  });
  T.nw = txt("nw", 900, 140, (g, w, h) => { g.fillStyle = "#f4f0e6"; g.fillRect(0, 0, w, h); g.fillStyle = "#b8302c"; g.fillRect(0, 0, w, 16); g.fillRect(0, h - 16, w, 16); g.font = FONT(800, 74); g.textAlign = "center"; g.fillText("NORTHWEST ORIENT", w / 2, 98); });
  T.board = txt("board", 640, 260, (g, w, h) => { g.fillStyle = "#121212"; g.fillRect(0, 0, w, h); g.fillStyle = "#ffbe3a"; g.font = TYPE(30); g.fillText("FLT  TO         TIME", 26, 48);
    [["305", "SEATTLE", "2:50", "ON TIME"], ["412", "BOISE", "3:15", "ON TIME"], ["88", "SPOKANE", "3:40", "DELAYED"]].forEach(([a, b, c, d], i) => g.fillText(`${a.padEnd(5)}${b.padEnd(11)}${c.padEnd(6)}${d}`, 26, 104 + i * 54)); });
  T.panel = txt("panel", 1024, 220, (g, w, h) => { g.fillStyle = "#16181c"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 22; i++) { const x = 30 + (i % 11) * 90, y = 50 + Math.floor(i / 11) * 110; g.fillStyle = "#e8e8e8"; g.beginPath(); g.arc(x + 30, y + 30, 34, 0, 7); g.fill(); g.fillStyle = "#0c0c0e"; g.beginPath(); g.arc(x + 30, y + 30, 28, 0, 7); g.fill(); g.strokeStyle = "#e8e8e8"; g.lineWidth = 3; g.beginPath(); g.moveTo(x + 30, y + 30); g.lineTo(x + 30 + Math.cos(i) * 22, y + 30 + Math.sin(i) * 22); g.stroke(); }
    g.fillStyle = "#3a8a3a"; for (let i = 0; i < 12; i++) g.fillRect(40 + i * 80, 10, 30, 10); });
  T.aftstair = txt("aftstair", 256, 72, (g, w, h) => { g.fillStyle = "#16181c"; g.fillRect(0, 0, w, h); g.fillStyle = "#e8e8e8"; g.font = TYPE(30); g.textAlign = "center"; g.fillText("AFT STAIR", w / 2, 48); });
  T.cork = txt("cork", 1500, 800, (g, w, h) => {
    g.fillStyle = "#b08a5a"; g.fillRect(0, 0, w, h); for (let k = 0; k < 3000; k++) { g.fillStyle = `rgba(60,40,20,${hash(k) * .25})`; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 3, 3); }
    const pins = [];
    for (let i = 0; i < 24; i++) { const x = 70 + (i % 8) * 180 + (hash(i) - .5) * 40, y = 70 + Math.floor(i / 8) * 250 + (hash(i * 3) - .5) * 40;
      g.save(); g.translate(x + 60, y + 80); g.rotate((hash(i * 5) - .5) * .2); g.fillStyle = "#f0ead8"; g.fillRect(-60, -80, 120, 160);
      g.fillStyle = ["#c8b8a0", "#b8a890", "#d0c0a8"][i % 3]; g.fillRect(-48, -68, 96, 96);
      g.fillStyle = "#2a2622"; g.fillRect(-30, -64, 60, 18); for (const s of [-1, 1]) { g.beginPath(); g.arc(s * 14, -30, 4, 0, 7); g.fill(); } g.fillRect(-8, -12, 16, 3);
      g.font = TYPE(14); g.fillText(`SUSPECT ${String(i + 1).padStart(2, "0")}`, -44, 52); g.restore(); pins.push([x + 60, y + 8]); }
    g.strokeStyle = "#c8262a"; g.lineWidth = 3; for (let i = 0; i < 14; i++) { const a = pins[Math.floor(hash(i * 7) * 24)], b = pins[Math.floor(hash(i * 11) * 24)]; g.beginPath(); g.moveTo(...a); g.lineTo(...b); g.stroke(); }
    g.fillStyle = "#d82a2a"; for (const [x, y] of pins) { g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); }
  });
  T.aerial = txt("aerial", 512, 512, (g, w, h) => { g.fillStyle = "#4a6a4a"; g.fillRect(0, 0, w, h); g.fillStyle = "#5a7a8a"; g.beginPath(); g.moveTo(0, 300); g.bezierCurveTo(150, 260, 260, 360, 512, 320); g.lineTo(512, 512); g.lineTo(0, 512); g.fill();
    g.fillStyle = "#8a8a80"; for (let k = 0; k < 60; k++) g.fillRect(180 + hash(k) * 200, 80 + hash(k * 3) * 160, 12, 8); g.fillStyle = "#d8d0b8"; g.fillRect(60, 120, 160, 16); g.fillRect(90, 100, 16, 60);
    g.fillStyle = "rgba(255,255,255,.35)"; for (let k = 0; k < 8; k++) { g.beginPath(); g.ellipse(hash(k * 9) * w, hash(k * 4) * h, 80, 20, 0, 0, 7); g.fill(); } });
}
const aerialM = new THREE.MeshBasicMaterial({ color: 0xffffff }); LATE.push([aerialM, "aerial"]);

// ---------------------------------------------------------------- looks
Object.assign(LOOKS, {
  dayRain: { fog: [0x7c8590, 40, 260], sky: [0x6a737e, 0x9aa3ad, 0x7d858c], hemi: [0xc8d0dc, 0x3a3e44, 1.15], sun: [0xdfe6f0, 1.1, [-.4, .8, .5]], g: { uSat: .82, uCool: .1, uVig: .32, uGrain: .035 }, bloom: .3 },
  hall: { fog: [0x7c8590, 60, 260], sky: [0x6a737e, 0x9aa3ad, 0x7d858c], hemi: [0xfff0dc, 0x5a5040, 1.0], sun: [0xdfe6f0, 1.0, [.8, .7, .3]], g: { uSat: .88, uWarm: .08, uVig: .35, uGrain: .035 }, bloom: .3 },
  storm: { fog: [0x0c1018, 50, 260], sky: [0x04060b, 0x111827, 0x0a0d14], hemi: [0x5a6a92, 0x0a0c12, .6], sun: [0x9fb4ff, .7, [.3, .8, -.4]], g: { uSat: .85, uCool: .2, uVig: .48, uGrain: .05, uCon: .06 }, bloom: .6, bth: .6 },
  above: { fog: [0xc8d6e6, 80, 480], sky: [0x3f72b8, 0xa8c2e0, 0xdde6ee], hemi: [0xdfe8f4, 0x8a96a8, 1.1], sun: [0xfff0d8, 2.0, [-.5, .6, .3]], g: { uSat: .95, uVig: .25, uGrain: .025 }, bloom: .3 },
  nightTar: { fog: [0x0b0e16, 40, 260], sky: [0x05070c, 0x10151f, 0x0b0e14], hemi: [0x5a6888, 0x0c0e12, .55], sun: [0x9fb4ff, .35, [.3, .8, .5]], g: { uSat: .88, uCool: .12, uVig: .45, uGrain: .05, uCon: .05 }, bloom: .55, bth: .65 },
  cabin: { fog: [0x202020, 30, 90], sky: null, hemi: [0xfff2e0, 0x6a5a48, 1.05], sun: [0xe8eef6, .8, [.9, .6, .3]], g: { uSat: .92, uWarm: .06, uVig: .32, uGrain: .03 }, bloom: .3 },
  cabinN: { fog: [0x080a10, 20, 60], sky: null, hemi: [0x7a88b8, 0x101018, .5], sun: [0x8ea0d0, .2, [.9, .6, .3]], g: { uSat: .88, uCool: .12, uVig: .5, uGrain: .05, uCon: .05 }, bloom: .55 },
  ckp: { fog: [0x202020, 20, 60], sky: null, hemi: [0xe0e6f0, 0x3a3a40, .95], sun: [0xe8eef6, 1.0, [0, .6, 1]], g: { uSat: .9, uVig: .35, uGrain: .03 }, bloom: .35 },
  ckpN: { fog: [0x05060a, 20, 60], sky: null, hemi: [0x6a74a0, 0x08080c, .5], sun: [0x8ea0d0, .2, [0, .6, 1]], g: { uSat: .9, uCool: .1, uVig: .5, uGrain: .05 }, bloom: .7, bth: .55 },
  desk: { fog: [0x0a0806, 14, 60], sky: null, hemi: [0x8a7058, 0x140e0a, .5], sun: [0xffe0b8, .9, [-.3, 1, .4]], g: { uSat: .9, uWarm: .14, uVig: .5, uGrain: .04 }, bloom: .4 },
  fbi: { fog: [0x30302c, 20, 60], sky: null, hemi: [0xe8eef0, 0x3a3a38, 1.0], sun: [0xf0f4f8, .8, [.2, 1, .3]], g: { uSat: .85, uCool: .06, uVig: .35, uGrain: .035 }, bloom: .35 },
  forDay: { fog: [0x8d969c, 25, 150], sky: [0x7a838c, 0xaab2b8, 0x8a9298], hemi: [0xc8d0d8, 0x3a4030, 1.0], sun: [0xe6ecf0, 1.0, [-.3, .9, .4]], g: { uSat: .85, uCool: .06, uVig: .32, uGrain: .035 }, bloom: .3 },
  dawn: { fog: [0xd8b8b0, 20, 160], sky: [0x4a6a9a, 0xf0b89a, 0xf8d8c0], hemi: [0xf0d0c0, 0x3a3040, .95], sun: [0xffc890, 2.0, [-.8, .22, -.4]], g: { uSat: .95, uWarm: .08, uVig: .35, uGrain: .03 }, bloom: .45 },
  forNight: { fog: [0x0c1220, 20, 150], sky: [0x04060c, 0x18223a, 0x0c111c], hemi: [0x7a8ab8, 0x0a0c10, .85], sun: [0xa8b8e8, .8, [.3, .8, -.4]], g: { uSat: .8, uCool: .2, uVig: .55, uGrain: .06 }, bloom: .5 },
  river: { fog: [0x9aa4aa, 60, 280], sky: [0x7f8a96, 0xc8cdd2, 0xb0b5b8], hemi: [0xd8dde2, 0x4a4a40, 1.05], sun: [0xf4efe6, 1.3, [-.5, .7, .3]], g: { uSat: .88, uVig: .3, uGrain: .03 }, bloom: .3 },
  riverDusk: { fog: [0xb89a90, 50, 260], sky: [0x4a5a80, 0xe0a890, 0xc8a8a0], hemi: [0xe8c8b8, 0x3a3038, .9], sun: [0xffb880, 1.6, [-.9, .25, .5]], g: { uSat: .95, uWarm: .08, uVig: .38, uGrain: .03 }, bloom: .4 },
});

// ---------------------------------------------------------------- per-shot reset and helpers
function RESET() {
  baseReset();
  SETS.forEach((s) => (s.visible = false));
  for (const P of [PLANE, PLANE2, TOY]) P.g.visible = false;
  for (const k in SEATS) SEATS[k].visible = true;
  WINDOW_EM.emissiveIntensity = 0; termWin.material.emissiveIntensity = .6; POLES.forEach((h) => (h.material.emissiveIntensity = 0));
  CASE.visible = false; LID.rotation.x = 0; NOTE.visible = false; PAD.visible = false; TIEOBJ.visible = false; DRINK.visible = true;
  PACK.visible = false; STRAPS.forEach((s) => (s.visible = false)); BAG.visible = false; CARRY.visible = false; MONEYBAG.visible = false; STICK.visible = false;
  HANDSET.visible = false; CKPAPER.visible = false; WARN.material.emissiveIntensity = 0; FLASH.material.emissiveIntensity = 0; BEACON.material.emissiveIntensity = 0;
  cabWinM.map = winTexDay; ckWinM.map = winTexDay; cabStrip.material.emissiveIntensity = .9; aftLeafH.rotation.y = 0;
  CAR.visible = false; ROUTE_CIRCLE.show(0); ROUTE_SOUTH.show(0); ZONE.visible = false; BUNDLES.forEach((b) => (b.position.y = -.2)); DIGHOLE.visible = false;
  CLOUD_LO.visible = true; CLOUD_MID.forEach((c) => (c.visible = true)); CLOUD_DAY.visible = false; GROUND_FAR.visible = true; LIGHTS_FAR.visible = true;
  RAIN.visible = false; SHADOW_EXT = 14; grade.uniforms.uFlash.value = 0;
}
const gearUp = (on) => { PACK.visible = on; STRAPS.forEach((s) => (s.visible = on)); };
const TALK = [[95.72, 99.09], [16.785, 18.045]];                     // when Cooper's own words play (long-form, reel)
const talkAt = (t) => TALK.some(([a, b]) => t > a + .05 && t < b - .05);
function stormFlash(u, at = [], k = 1) {                // lightning: the grade flashes and the clouds light up
  let f = 0; for (const a of at) f += lightning(u, a, k);
  grade.uniforms.uFlash.value = Math.min(.45, f * .3); hemi.intensity += f * 2.4; return f;
}
function inSky(P, z, o = {}) { use(SKYS); poseP(P, o.x ?? 0, SKY_Y + (o.y ?? 0), z, o.ry ?? 0, { gear: true, flaps: .5, lights: 1, ...o }); WINDOW_EM.emissiveIntensity = o.win ?? 1.2; }
function tailGlow(P, k = 1) { pl(PL[0], ...pW(P, 0, 1.0, -6.8), 3.2 * k, 0xffd8a8, 9); }        // warm cabin light spilling out of the open stairs
function cabinLight(night) {
  use(CAB);
  if (night) { look("cabinN"); cabWinM.map = winTexNight; cabStrip.material.emissiveIntensity = .15; pl(PL[0], CX - 1.5, 3.3, 2.4, 1.8, 0xffd8a0, 6); pl(PL[1], CX + 1.5, 3.3, 7, 1.0, 0xffd8a0, 6); }
  else { look("cabin"); pl(PL[0], CX, 3.4, 3, 1.4, 0xfff0d8, 9); pl(PL[1], CX, 3.4, 10, 1.2, 0xfff0d8, 9); }
}
function seatPose(F, seat, o = {}) { SEATS[seat].getWorldPosition(W3); showB(F, true); sitB(F, W3.x, W3.z + .08, 0, .62, o); if (o.tw) F.torso.rotation.y = o.tw; }
const hideSeats = (...ks) => ks.forEach((k) => (SEATS[k].visible = false));
function fillCabin(except = []) {                        // passengers in the rows ahead
  const seats = ["13A", "13E", "14B", "14D", "14F", "15C", "15E", "16A"];
  PAX.forEach((F, i) => { if (except.includes(i) || !SEATS[seats[i]].visible) return; seatPose(F, seats[i], { hy: (hash(i) - .5) * .4 }); faceB(F, { e: "open", m: "smile" }); });
}
function deskLight(x, z, k = 1) {
  use(DESK, MAPT, CORK); look("desk");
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
const nightPoles = (k = 1) => POLES.forEach((h) => (h.material.emissiveIntensity = 2 * k));
function floodOn(P, k = 1) { const a = pW(P, -10, 9, 4), b = pW(P, 0, 1, -4); lamp.position.set(...a); lamp.target.position.set(...b); lamp.color.set(0xffe2b0); lamp.angle = .6; lamp.penumbra = .6; lamp.distance = 90; lamp.decay = 1; lamp.intensity = 70 * k; }
function parked(P, night, o = {}) {                     // the jet on the tarmac, pointing to +x, a little toward the terminal
  use(TAR); look(night ? "nightTar" : "dayRain"); SHADOW_EXT = o.shadow ?? 40;
  poseP(P, o.x ?? 0, 0, o.z ?? 8, o.ry ?? Math.PI / 2 + .45, { stair: o.stair ?? 1, lights: night ? 1 : .4, flaps: o.flaps ?? 0, vane: o.vane });
  if (night) { nightPoles(); termWin.material.emissiveIntensity = 1.4; WINDOW_EM.emissiveIntensity = 1; floodOn(P, o.flood ?? 1); }
}
const fly = (u, v = 14, z0 = -40) => z0 + u * v;
function stairWalk(F, P, s, t, o = {}) {                // a figure on the airstair, s 0 (hinge) .. 3.6 (foot), walking down it (aft)
  const p = stairPt(P, s), wk = walkB(t * 7 + F.seed, o.still ? 0 : .35);
  showB(F, true); applyB(F, poseB({ x: p[0], y: p[1] - .1, z: p[2], ry: P.g.rotation.y + Math.PI, abs: true, a: o.a ?? wk.a, l: wk.l, lean: .05 }));
}
const L3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));       // the jet's course in the sky set

// ---------------------------------------------------------------- the shots
const S2 = (k) => SHOTS[k];
const SHOTS = {
  // ---- cold open: the tail in the storm, the man falling, the jet flying on
  o_tail(u, d, t) {
    look("storm"); const z = fly(u); const b = .05 * pulse(u, 8.5, .22);
    inSky(PLANE, z, { stair: 1.3 - b * 3, bump: b });
    pCam(PLANE, [[-7.5, .2, -16], [0, 1.6, -7.4], 36], [[-6.2, .5, -14], [0, 1.7, -7.2], 34], u, d, t, .04 + b * 2);
    tailGlow(PLANE); rain(.75, { size: 8, speed: 30, wind: .6, len: 1.3, near: 3 }); stormFlash(u, [.8, 4.6]);
  },
  o_fall(u, d, t) {
    look("storm"); use(SKYS); const fall = 2.2 * u + .5 * u * u, y = SKY_Y - 2 - fall, z = 20 - u * .8;
    inSky(PLANE, fly(u, 14, 26), { stair: 1.3 });
    showB(COOPER, true); gearUp(true); BAG.visible = true;
    applyB(COOPER, poseB({ x: 0, y, z, ry: Math.PI + .3 + u * .12, abs: true, a: [[.3, 1.25], [.3, 1.25]], l: [.25, -.25], hp: -.35 }));
    COOPER.tilt.rotation.x = 1.25; faceB(COOPER, { e: "open", b: "worry", m: "flat", noBlink: true });
    setCam([1.5, y - 1.35, z - 2.5], [0, y + .45, z - .1], 46, t, .05);
    pl(PL[1], 1.3, y - .9, z - 2.0, 5, 0xc8d6ff, 7); pl(PL[2], -2.0, y + 2.0, z + .5, 2.5, 0xffd8a8, 7); hemi.intensity += .5;
    rain(.45, { size: 6, speed: -6, wind: .1, len: .6, near: 3 }); stormFlash(u, [1.4, 6.2], 1.1);
  },
  o_away(u, d, t) {
    look("storm"); const z = fly(u, 14, -10);
    inSky(PLANE, z, { stair: 1.3, roll: .04 * Math.sin(u * .7) });
    setCam([17, SKY_Y - 2.2, -42 + u * 10], [0, SKY_Y + 2, z + 2], 30, t, .015);
    pl(PL[2], ...pW(PLANE, -7, 7, 2), 3, 0xbfd0ff, 40);
    tailGlow(PLANE, 1.6); rain(.6, { size: 10, speed: 26, wind: .5, near: 4 }); stormFlash(u, [1.2, 5.4], 1.2);
  },
  title(u, d, t) { docShot("poster", u, d, t, { zoom: 1.05 }); },
  // ---- 01 the passenger
  port_ext(u, d, t) {
    parked(PLANE, false);
    [0, 1, 2].forEach((i) => { const k = clamp(u / d * .95 - i * .07); showB(PAX[i], true); walkTo(PAX[i], [pXZ(PLANE, -6.8 - i * .7, -12.4 - i * .8), pXZ(PLANE, -.35, -10.1)], k, t, { amp: .45 }); faceB(PAX[i], { e: "open", m: "flat" }); });
    pCam(PLANE, [[-3.8, .55, -17], [-1.2, 1.7, -8.6], 40], [[-3.1, .6, -16.2], [-1.0, 1.7, -8.6], 38], u, d, t);
    rain(.8, { size: 9, speed: 18, wind: .12, near: 3 });
  },
  counter(u, d, t) {
    use(HALL); look("hall"); SHADOW_EXT = 16; const hx = -140;
    poseP(PLANE2, hx + 34, 0, -2, -Math.PI / 2 + .25, { stair: 0 });
    const k = clamp(u / (d * .55));
    showB(COOPER, true); walkTo(COOPER, [[hx + 5.5, 4.8], [hx - .6, -1.75]], k, t); CARRY.visible = true;
    if (k >= 1) standB(COOPER, hx - .6, -1.75, Math.PI, t);
    faceB(COOPER, { e: "open", m: "flat" });
    showB(CLERK, true); standB(CLERK, hx - .6, -4.4, 0, t); faceB(CLERK, { e: "open", m: "smile", talk: u > d * .62 && u < d - .5 });
    dolly([[hx - 4.9, 2.75, -5.9], [hx - .2, 1.9, -1.2], 42], [[hx - 4.3, 2.65, -5.6], [hx - .5, 1.95, -2.0], 38], u, d, t);
    fill.position.set(hx - 3, 3.4, -4.5); fill.intensity = 1.6; fill.distance = 10;
  },
  ticket(u, d, t) { docShot("ticket", u, d, t); },
  cabin_sit(u, d, t) {
    cabinLight(false); hideSeats("17A", "17B", "17C"); fillCabin();
    seatPose(COOPER, "18C", { a: [[.55, .05], [.45, .06]], hy: -.15 });
    const k = clamp(u / (d * .5)); showB(FLO, true);
    walkTo(FLO, [[CX + .4, .15], [CX - .15, 1.05]], k, t); if (k >= 1) standB(FLO, CX - .15, 1.05, -1.0, t, { a: [[.6, .1], [.4, .08]] });
    faceB(FLO, { e: k >= 1 ? "happy" : "open", m: "smile" });
    faceB(COOPER, { e: "open", m: u > d * .62 && u < d * .8 ? "talk" : "flat", look: k >= 1 ? 1 : 0 });
    dolly([[CX + .9, 2.75, 6.6], [CX - 1.1, 1.75, 1.5], 42], [[CX + .7, 2.65, 5.8], [CX - 1.15, 1.8, 1.55], 40], u, d, t);
  },
  takeoff(u, d, t) {
    use(TAR); look("dayRain"); SHADOW_EXT = 50; const k = clamp(u / d), x = -50 + k * 110, lift = ss(k, .42, 1) * 16;
    poseP(PLANE, x, lift, 40, Math.PI / 2, { pitch: ss(k, .38, .55) * .17, flaps: .6, lights: .5, gear: k < .8 });
    setCam([x - 22, 2.4, 6], [x + 6, 3 + lift * .7, 40], 34, t, .02);
    rain(1, { size: 9, speed: 18, wind: .15 });
  },
  // ---- 02 the note
  note_pass(u, d, t) {
    cabinLight(false); hideSeats("18D", "18E", "18F", "17D", "17E", "17F"); fillCabin();
    const reach = ss(u, .6, 1.8) * (1 - ss(u, d - 1.6, d - .6));
    seatPose(COOPER, "18C", { tw: .5 * reach, hy: .5 * reach, a: [[.5, .06], [.5 - reach * 1.6, .06 + reach * .35]] }); faceB(COOPER, { e: "open", m: "flat", look: reach > .5 ? 1 : 0 });
    showB(FLO, true); sitB(FLO, CX - 1.6, .4, 0, .62, { a: [[.5, .08], [.5 + reach * .7, .06]], hy: .2 * reach }); faceB(FLO, { e: "open", m: "smile", look: 1 });
    NOTE.visible = reach > .3; COOPER.arm[1].localToWorld(W3.set(0, -.72, 0)); NOTE.position.copy(W3); NOTE.rotation.set(0, .3, 0);
    if (PORT) dolly([[CX + 2.2, 2.4, 1.5], [CX - 1.4, 1.6, 1.15], 46], [[CX + 1.9, 2.3, 1.4], [CX - 1.4, 1.6, 1.15], 42], u, d, t);
    else dolly([[CX + 3.2, 2.5, 1.7], [CX - 1.5, 1.65, 1.1], 42], [[CX + 2.7, 2.4, 1.5], [CX - 1.5, 1.65, 1.1], 38], u, d, t);
  },
  note_pocket(u, d, t) {
    cabinLight(false); fillCabin(); const k = ss(u, 2.0, 3.2);
    seatPose(COOPER, "18C", { hy: .2 }); faceB(COOPER, { e: "open", m: "flat" });
    showB(FLO, true); sitB(FLO, CX - 1.6, .4, 0, .62, { a: [[.6 - k * .5, .1 + k * .15], [.5, .06]] }); faceB(FLO, { e: k > .2 ? "happy" : "open", m: "smile" });
    NOTE.visible = k < .9; FLO.arm[0].localToWorld(W3.set(0, -.72, .05)); NOTE.position.copy(W3); NOTE.rotation.set(0, -.2, 0);
    dolly([[CX - .25, 2.55, 2.45], [CX - 1.6, 1.85, .45], 42], [[CX - .35, 2.5, 2.15], [CX - 1.6, 1.9, .45], 38], u, d, t);
    fill.position.set(CX - .6, 2.6, 1.6); fill.intensity = 1.2; fill.distance = 6;
  },
  lean(u, d, t) {
    cabinLight(false); hideSeats("18D", "18E"); const tl = ss(u, .1, .9);
    seatPose(COOPER, "18C", { tw: .7 * tl, hy: 1.0 * tl, lean: -.05 - .12 * tl, a: [[.5, .06], [.4, .1]] });
    faceB(COOPER, { e: "open", b: "n", m: "flat", talk: talkAt(t) });
    showB(FLO, true); sitB(FLO, CX - 1.6, .4, 0, .62, { hy: .25 }); faceB(FLO, { e: "open", m: "smile" });
    if (PORT) dolly([[CX + .4, 2.32, 1.7], [CX - 1.75, 1.86, 1.95], 44], [[CX + .22, 2.3, 1.76], [CX - 1.75, 1.88, 1.95], 40], u, d, t);
    else dolly([[CX + .05, 2.5, .8], [CX - 1.85, 2.0, 2.15], 38], [[CX - .15, 2.45, .95], [CX - 1.8, 2.05, 2.1], 32], u, d, t);
    fill.position.set(CX - .5, 2.6, 1.4); fill.intensity = 1.4; fill.distance = 5;
  },
  case(u, d, t) {
    cabinLight(false); hideSeats("17A", "17B", "17C");
    seatPose(COOPER, "18C", { a: [[.85, .04], [.85, .04]], hp: .25 }); faceB(COOPER, { e: "open", m: "flat" });
    seatPose(FLO, "18B", { hy: .45, hp: .2, lean: -.12 }); faceB(FLO, { e: "wide", b: "worry", m: "o", noBlink: true });
    CASE.visible = true; CASE.position.set(CX - 1.75, 1.08, ROWZ(18) + .55); CASE.rotation.set(0, 0, 0);
    LID.rotation.x = -ss(u, .6, 2.6) * 1.05;
    dolly([[CX - 2.3, 3.2, 5.0], [CX - 2.45, 1.5, 2.1], 44], [[CX - 2.35, 3.0, 4.5], [CX - 2.45, 1.45, 2.2], 40], u, d, t);
    pl(PL[2], CX - 2.4, 2.6, 3.4, 1.0, 0xfff0d8, 5);
  },
  write(u, d, t) {
    cabinLight(false); hideSeats("17A", "17B", "17C", "16A", "16B", "16C");
    seatPose(COOPER, "18C", { hy: -.45 }); faceB(COOPER, { e: "open", m: "flat", talk: true, look: -1 });
    seatPose(FLO, "18B", { a: [[.95, .12], [.9 + Math.sin(t * 9) * .06, .1]], hp: .3, hy: .1 }); faceB(FLO, { e: "open", b: "worry", m: "flat" });
    PAD.visible = true; FLO.arm[0].localToWorld(W3.set(0, -.6, .2)); PAD.position.set(W3.x + .35, W3.y, W3.z); PAD.rotation.set(.5, 0, 0);
    dolly([[CX - 2.6, 2.7, 5.8], [CX - 2.6, 1.95, 1.9], 38], [[CX - 2.6, 2.65, 5.1], [CX - 2.6, 1.95, 1.9], 34], u, d, t);
  },
  demands(u, d, t) { docShot("demands", u, d, t, { zoom: PORT ? 1 : 1.25 }); },
  cockpit_note(u, d, t) {
    use(CKP); look("ckp");
    showB(CAPT, true); sitB(CAPT, CX - .95, CZ + .1, 0, .77, { a: [[.6, .06], [1.0, .1]], hp: .35, hy: .15 }); faceB(CAPT, { e: "open", b: "worry", m: "flat" }); CKPAPER.visible = true;
    showB(FO, true); sitB(FO, CX + .95, CZ + .1, 0, .77, { hy: -.5 }); faceB(FO, { e: "open", b: "worry", m: "o" });
    showB(FLO, true); standB(FLO, CX + .05, CZ - 1.5, 0, t); faceB(FLO, { e: "open", b: "worry", m: "flat" });
    dolly([[CX + .5, 2.8, CZ + 2.0], [CX - .2, 2.0, CZ - .6], 56], [[CX + .35, 2.75, CZ + 1.85], [CX - .3, 2.0, CZ - .6], 52], u, d, t);
    pl(PL[0], CX, 3.2, CZ + 1.5, 1.4, 0xf0f4ff, 6);
  },
  // ---- 03 the deal
  circle_ext(u, d, t) {
    look("above"); const a = u * .055, R = 160, x = Math.sin(a) * R - R * .3, z = Math.cos(a) * R - 60;
    inSky(PLANE, z, { x, ry: a + Math.PI / 2, roll: .32, gear: false, flaps: 0, lights: .3, win: 0 }); SHADOW_EXT = 30;
    CLOUD_LO.visible = false; CLOUD_MID.forEach((c) => (c.visible = false)); CLOUD_DAY.visible = true; GROUND_FAR.visible = false; LIGHTS_FAR.visible = false;
    pCam(PLANE, [[-13, 4.5, 12], [0, 2.2, -1], 34], [[-14, 4, 7], [0, 2.2, -1.5], 34], u, d, t, .01);
  },
  map_circle(u, d, t) {
    deskLight(0, -340, 1.1); const k = ss(u, .3, d - .6); ROUTE_CIRCLE.show(k);
    const s = ROUTE_CIRCLE.at(k); poseP(TOY, s[0], .3, -340 + s[1], s[2], { gear: false }); TOY.body.rotation.z = -.35;
    if (PORT) dolly([[-2.15, 6.4, -335.6], [-2.15, 0, -342.1], 46], [[-2.15, 5.6, -336.3], [-2.15, 0, -342.1], 44], u, d, t);
    else dolly([[-1.6, 5.8, -336.0], [-1.9, 0, -342.0], 40], [[-1.9, 5.0, -336.6], [-2.1, 0, -342.1], 38], u, d, t);
  },
  money(u, d, t) {
    use(FBI); look("fbi");
    AGENTS.slice(0, 2).forEach((F, i) => { showB(F, true); standB(F, FBX - 1.8 + i * 3.4, FBZ - 2.5, 0, t, { a: [[.5, .08], [.5, .08]], hp: .45 }); faceB(F, { e: "open", b: "n", m: "flat" }); });
    const fl = pulse(u % 1.5, .4, .05); FLASH.material.emissiveIntensity = 8 * fl; pl(PL[0], FBX + 2.5, 3.9, FBZ + 1, 9 * fl, 0xf4f8ff, 8);
    dolly([[FBX - 5.6, 4.4, FBZ + 6.4], [FBX - .8, 1.6, FBZ - .4], 40], [[FBX - 4.4, 4.0, FBZ + 5.4], [FBX - .4, 1.6, FBZ - .4], 36], u, d, t);
    pl(PL[1], FBX - 1.2, 2.6, FBZ + 1.2, 3, 0xfff0d8, 8);
  },
  chutes(u, d, t) {
    use(FBI); look("fbi"); const z = FBZ + 5.2;
    showB(AGENTS[1], true); standB(AGENTS[1], FBX + 4.2, z + .2, -Math.PI / 2 - .4, t, { hp: .3 }); faceB(AGENTS[1], { e: "open", m: "flat" });
    dolly([[FBX - 4.6, 3.3, z - 3.6], [FBX - 1.6, 1.8, z], 40], [[FBX + .2, 3.2, z - 3.8], [FBX + 1.8, 1.8, z], 40], u, d, t);
  },
  window(u, d, t) {
    cabinLight(false); cabWinM.map = aerialM.map || winTexDay; hideSeats("18A", "18B", "17A", "17B", "17C");
    seatPose(COOPER, "18C", { hy: -.9 * ss(u, .3, 1.4), lean: -.1 }); faceB(COOPER, { e: "open", m: "flat", look: -1 });
    dolly([[CX + .45, 2.6, 3.4], [CX - 6, 1.8, 2.15], 44], [[CX + .3, 2.55, 3.1], [CX - 6, 1.8, 2.2], 40], u, d, t);
    fill.position.set(CX - 3.5, 2.4, 2.6); fill.intensity = 1.0; fill.distance = 5;
  },
  land_sea(u, d, t) {
    const k = ss(u, 0, d * .85); parked(PLANE, true, { x: -40 + k * 40, ry: Math.PI / 2 - .45 + k * .9, stair: 0, flaps: .6 });
    setCam([30, 6, 44], [-6, 3, 6], 38, t, .01);
    rain(.8, { size: 10, speed: 18, wind: .1 });
  },
  bag_walk(u, d, t) {
    parked(PLANE, true, { shadow: 30 });
    CAR.visible = true; const c = pXZ(PLANE, -2.2, -18.2); CAR.position.set(c[0], 0, c[1]); CAR.rotation.y = PLANE.g.rotation.y + 1.2;
    showB(EMP, true); MONEYBAG.visible = true; walkTo(EMP, [pXZ(PLANE, -1.4, -16.0), pXZ(PLANE, -.45, -10.1)], clamp(u / (d * .95)), t, { amp: .42 }); faceB(EMP, { e: "open", b: "worry", m: "flat" });
    EMP.arm[1].rotation.z = .25;
    pCam(PLANE, [[-8.4, 1.0, -9.0], [-.8, 1.25, -12.6], 36], [[-8.0, 1.05, -9.4], [-.6, 1.25, -11.6], 34], u, d, t);
    pl(PL[2], ...pW(PLANE, -3.5, 2.4, -11.5), 3, 0xffe2b0, 16);
    rain(.7, { size: 8, speed: 18, wind: .1, near: 3 });
  },
  release(u, d, t) {
    parked(PLANE, true, { shadow: 34 }); tailGlow(PLANE, 1.2);
    PAX.slice(0, 6).forEach((F, i) => {
      const st = i * .75, w = u - st; if (w < 0) return; faceB(F, { e: "open", m: "flat" });
      if (w < 1.5) stairWalk(F, PLANE, 1.5 + w * 1.4, t);
      else { showB(F, true); walkTo(F, [pXZ(PLANE, 0, -9.5), pXZ(PLANE, -5.5 - (i % 3) * .9, -13.5 + (i % 2) * .8)], clamp((w - 1.5) / 3.2), t, { amp: .45 }); }
    });
    pCam(PLANE, [[4.6, .7, -14.4], [-1.2, .9, -10.2], 40], [[4.2, .75, -13.9], [-1.6, .85, -10.6], 38], u, d, t);
    pl(PL[2], ...pW(PLANE, 2.5, 2.4, -12), 2.4, 0xffe2b0, 14);
    rain(.7, { size: 9, speed: 18, wind: .1, near: 3 });
  },
  crew4(u, d, t) {
    use(CKP); look("ckpN"); ckWinM.map = winTexNight;
    showB(CAPT, true); sitB(CAPT, CX - .95, CZ + .1, 0, .77, { hy: .3 }); faceB(CAPT, { e: "open", b: "worry", m: "flat" });
    showB(FO, true); sitB(FO, CX + .95, CZ + .1, 0, .77, { hy: -.4 }); faceB(FO, { e: "open", b: "worry", m: "flat" });
    showB(ENG, true); sitB(ENG, CX + 2.0, CZ - .7, -Math.PI / 2, .77, { hy: -.9 }); faceB(ENG, { e: "open", b: "worry", m: "flat" });
    showB(TINA, true); standB(TINA, CX - .4, CZ - 2.0, 0, t); faceB(TINA, { e: "open", b: "worry", m: "flat" });
    pl(PL[0], CX, 3.0, CZ + 1.8, 1.4, 0xffe0b0, 5); pl(PL[1], CX - .4, 3.2, CZ - 1.2, 1.2, 0xbfd0ff, 5);
    dolly([[CX + .25, 2.9, CZ + 2.2], [CX - .1, 2.0, CZ - .9], 58], [[CX + .15, 2.85, CZ + 2.05], [CX - .1, 2.0, CZ - .9], 54], u, d, t);
  },
  cooper_cu(u, d, t) {
    cabinLight(true); hideSeats("17A", "17B", "17C");
    seatPose(COOPER, "18C", { hy: -.2 }); faceB(COOPER, { e: "open", m: "flat", talk: u > .3 && u < d - .3 });
    dolly([[CX - 1.2, 2.5, 4.2], [CX - 1.75, 2.15, 1.9], 30], [[CX - 1.3, 2.45, 3.8], [CX - 1.75, 2.15, 1.9], 27], u, d, t);
    faceLight(COOPER, 1.4, [0, 2.2, 1.4]);
  },
  specs(u, d, t) { docShot("blue", u, d, t, { zoom: 1.3, pan: -.15 }); if (!PORT) { camera.position.x -= .9; CAMT.x -= .9; camera.lookAt(CAMT); } },
  airstair(u, d, t) {
    parked(PLANE, true, { stair: ss(u, .8, d - 1.6), shadow: 26 }); tailGlow(PLANE, 1.2);
    pCam(PLANE, [[-7.6, .7, -14.5], [0, 1.4, -7.6], 38], [[-7.0, .75, -13.8], [0, 1.3, -7.8], 36], u, d, t);
    rain(.7, { size: 7, speed: 18, wind: .1 });
  },
  // ---- 04 the jump
  takeoff2(u, d, t) {
    use(TAR); look("nightTar"); nightPoles(); termWin.material.emissiveIntensity = 1.4; SHADOW_EXT = 50;
    const k = clamp(u / d), x = -50 + k * 110, lift = ss(k, .42, 1) * 16;
    poseP(PLANE, x, lift, 40, Math.PI / 2, { pitch: ss(k, .38, .55) * .17, flaps: .6, lights: 1, gear: true }); WINDOW_EM.emissiveIntensity = 1.2;
    pl(PL[0], ...pW(PLANE, 0, 2, 12), 5, 0xfff0d0, 30);
    setCam([x - 22, 2.4, 6], [x + 6, 3 + lift * .7, 40], 34, t, .02);
    rain(1, { size: 9, speed: 20, wind: .15 }); stormFlash(u, [d * .6], .8);
  },
  tie_waist(u, d, t) {
    cabinLight(true); hideSeats("16D", "16E", "16F", "17D", "17E", "17F");
    gearUp(true); BAG.visible = u > d * .5; const tie = Math.sin(t * 7) * .18 * (1 - ss(u, d * .5, d * .65));
    showB(COOPER, true); standB(COOPER, CX - .1, 1.15, 0, t, { a: [[.95 + tie, .32], [.95 - tie, .32]], hp: .45 }); faceB(COOPER, { e: "open", m: "flat" });
    showB(TINA, true); walkTo(TINA, [[CX + .2, 2.8], [CX + .3, 8.5]], clamp(u / d), t, { amp: .45 }); faceB(TINA, { e: "open", b: "worry", m: "flat" });
    dolly([[CX + 3.4, 2.9, 6.4], [CX - .1, 1.65, 1.2], 40], [[CX + 3.0, 2.8, 5.6], [CX - .1, 1.65, 1.2], 36], u, d, t);
    faceLight(COOPER, 1.2, [0, 2.4, 1.8]);
  },
  warn(u, d, t) {
    use(CKP); look("ckpN"); ckWinM.map = winTexNight; const on = u > .4 && Math.sin(u * 9) > -.3;
    WARN.material.emissiveIntensity = on ? 1.5 : .1; pl(PL[0], CX + .9, 2.0, CZ + 1.6, on ? .7 : .05, 0xffa020, 2.5);
    showB(CAPT, true); sitB(CAPT, CX - .95, CZ + .1, 0, .77, { hy: .5 * ss(u, 2.0, 2.8) }); faceB(CAPT, { e: "wide", b: "worry", m: "o" });
    showB(FO, true); sitB(FO, CX + .95, CZ + .1, 0, .77, { hp: .2, hy: -.3 }); faceB(FO, { e: "wide", b: "worry", m: "flat" });
    const k = ss(u, 1.6, 3.4);
    setCam(L3([CX + .78, 2.14, CZ + 1.25], [CX + .55, 2.45, CZ + 1.95], k), L3([CX + .9, 1.95, CZ + 2.12], [CX - .95, 2.15, CZ + .15], k), lerp(38, 46, k), t, .01);
    pl(PL[1], CX - .3, 2.9, CZ + 1.3, 1.1, 0xbfd0ff, 5); faceLight(CAPT, .9 * k, [0, 2.2, 1.5]);
  },
  intercom(u, d, t) {
    use(CKP); look("ckpN"); ckWinM.map = winTexNight;
    WARN.material.emissiveIntensity = Math.sin(u * 9) > -.3 ? 5 : .2;
    showB(CAPT, true); HANDSET.visible = true; sitB(CAPT, CX - .95, CZ + .1, 0, .77, { a: [[2.45, .55], [.6, .06]], hy: .25 }); faceB(CAPT, { e: "open", b: "worry", m: "flat", talk: u > .4 && u < 5.2 });
    showB(FO, true); sitB(FO, CX + .95, CZ + .1, 0, .77, { hy: -.5 }); faceB(FO, { e: "open", b: "worry", m: "flat" });
    pl(PL[0], CX + .9, 2.1, CZ + 1.8, 1.4, 0xffa020, 3); pl(PL[1], CX - .3, 3.0, CZ + 1.5, 1.2, 0xbfd0ff, 5);
    dolly([[CX + .5, 2.6, CZ + 2.15], [CX - .95, 2.15, CZ], 44], [[CX + .3, 2.55, CZ + 1.95], [CX - .95, 2.15, CZ], 38], u, d, t);
  },
  jolt(u, d, t, c) {
    look("storm"); const at = c?.id === "r_jolt" ? 5.41 : 2.77, b = .06 * pulse(u, at, .25);
    const z = fly(u); inSky(PLANE, z, { stair: 1.3 - b * 3, bump: b });
    if (PORT) pCam(PLANE, [[-5, -.4, -15], [0, 1.4, -8.2], 50], [[-4.2, -.2, -13.6], [0, 1.4, -8.2], 46], u, d, t, .04 + b * 2);
    else pCam(PLANE, [[-8.5, 1.2, -17], [0, 1.8, -7.6], 34], [[-7.4, 1.3, -15.5], [0, 1.8, -7.6], 32], u, d, t, .04 + b * 2);
    tailGlow(PLANE); rain(.75, { size: 8, speed: 30, wind: .6, len: 1.3, near: 3 }); stormFlash(u, [.6, at - .15]);
  },
  stairs_pov(u, d, t) {
    look("storm"); const z = fly(u); inSky(PLANE, z, { stair: 1.3, hole: false });
    pCam(PLANE, [[0, 1.75, -5.9], [0, -2.5, -10.8], 56], [[.05, 1.7, -6.3], [0, -3.2, -11], 52], u, d, t, .05);
    tailGlow(PLANE, 1.1); rain(.6, { size: 5, speed: 32, wind: .8, len: 1.2, near: 2.5 }); stormFlash(u, [2.2, 5.0], 1.3);
  },
  reno(u, d, t) {
    parked(PLANE, true, { shadow: 30, flood: .9 }); WINDOW_EM.emissiveIntensity = .5;
    CAR.visible = true; const c = pXZ(PLANE, -2.4, -18.4); CAR.position.set(c[0], 0, c[1]); CAR.rotation.y = PLANE.g.rotation.y + 1.2;
    const on = Math.sin(t * 10) > 0; BEACON.material.emissiveIntensity = on ? 5 : .3; pl(PL[1], c[0], 2.6, c[1], on ? 4 : .2, 0xff2020, 14);
    AGENTS.forEach((F, i) => { showB(F, true); walkTo(F, [pXZ(PLANE, -2.2 + i * .7, -16.6 + i * .3), pXZ(PLANE, -.9 + i * .45, -10.4 - i * .2)], clamp(u / (d * .85) - i * .08), t, { run: 1 }); faceB(F, { e: "open", b: "worry", m: "flat" }); });
    pCam(PLANE, [[-8.4, 1.0, -9.0], [-.8, 1.25, -12.8], 36], [[-8.0, 1.05, -9.4], [-.6, 1.25, -12.0], 34], u, d, t);
    pl(PL[2], ...pW(PLANE, -3.5, 2.4, -12), 3, 0xffe2b0, 16);
  },
  tie(u, d, t) {
    cabinLight(true); hideSeats("17A", "17B", "17C"); cabStrip.material.emissiveIntensity = 0; PL[0].intensity = .3; PL[1].intensity = .2; hemi.intensity = .25;
    const x = CX - 1.75, z = ROWZ(18); TIEOBJ.visible = true; TIEOBJ.position.set(x - .05, .63, z + .2); TIEOBJ.rotation.set(0, .7, 0);
    const sweep = lerp(-1.6, 0, ss(u, 0, d * .55));
    lamp.position.set(x + 2.2, 2.7, z + 3.6); lamp.target.position.set(x + sweep, .6, z + .2); lamp.color.set(0xfff4dc); lamp.angle = .2; lamp.penumbra = .5; lamp.distance = 14; lamp.decay = 1; lamp.intensity = 55;
    if (PORT) dolly([[x + .5, 2.3, z + 2.3], [x - .05, .63, z + .15], 44], [[x + .35, 1.85, z + 1.6], [x - .05, .63, z + .15], 36], u, d, t);
    else dolly([[x + 1.3, 2.2, z + 2.6], [x - .1, .68, z + .1], 40], [[x + .9, 1.8, z + 1.8], [x - .05, .64, z + .15], 32], u, d, t);
  },
  // ---- 05 the search
  paper(u, d, t) { docShot("news", u, d, t); },
  map_zone(u, d, t) {
    deskLight(0, -340, 1.1); const k = ss(u, .2, d * .6); ROUTE_SOUTH.show(k); ZONE.visible = u > d * .55; ZONE.material.opacity = .55 + .45 * Math.sin(u * 6) ** 2; ZONE.scale.setScalar(1 + .1 * Math.sin(u * 6));
    const s = ROUTE_SOUTH.at(k); poseP(TOY, s[0], .3, -340 + s[1], s[2], { gear: true });
    dolly([[-.6, 6.4, -334.6], [-.8, 0, -340.2], 40], [[-.3, 5.6, -335.2], [-.4, 0, -339.7], 38], u, d, t);
  },
  search(u, d, t) {
    use(FOR); look("forDay"); SHADOW_EXT = 24; GY = (x, z) => GYf(x - FX, z);
    SEARCH.forEach((F, i) => { showB(F, true); const x = FX - 5.5 + i * 2.2, z0 = -16 + (i % 2) * 1.2; walkTo(F, [[x, z0], [x + .4, z0 + 9]], clamp(u / d), t, { amp: .4, hp: .25 }); faceB(F, { e: "open", b: "worry", m: "flat" }); });
    dolly([[FX + 4, 3.2, 1.0], [FX + .2, 1.4, -10], 40], [[FX + 3.2, 3.0, -1.5], [FX + .2, 1.4, -8], 38], u, d, t);
  },
  suspects(u, d, t) {
    use(CORK); look("desk"); const cx = 30, cz = -300;
    lamp.position.set(cx + 2, 9, cz + 8); lamp.target.position.set(cx, 4, cz); lamp.color.set(0xffd8a8); lamp.angle = .7; lamp.penumbra = .7; lamp.distance = 30; lamp.decay = 1; lamp.intensity = 42;
    showB(AGENTS[0], true); standB(AGENTS[0], cx + 4.4 - u * .12, cz + 3.0, Math.PI + .35, t, { hy: .15 }); faceB(AGENTS[0], { e: "open", b: "worry", m: "flat" });
    dolly([[cx - 4.0, 4.4, cz + 8.5], [cx - 1.5, 4.0, cz], 40], [[cx + 1.6, 4.3, cz + 8.0], [cx + 1.2, 4.0, cz], 40], u, d, t);
  },
  // ---- 06 the money on the beach
  river(u, d, t) {
    use(RIV); look("river"); SHADOW_EXT = 26; GY = (x, z) => GYr(x, z - RZ); flowWater(RIVER, t);
    showB(DAD, true); standB(DAD, -1.6, RZ - .8, .5, t, { hy: .3 }); faceB(DAD, { e: "open", m: "smile" });
    showB(MOM, true); standB(MOM, -3.2, RZ - .2, .8, t, { hy: -.2 }); faceB(MOM, { e: "open", m: "smile", talk: u > 3 && u < 5 });
    showB(BOY, true); walkTo(BOY, [[-2.4, RZ - 1.6], [2.0, RZ + .3]], clamp(u / (d * .75)), t); faceB(BOY, { e: "open", m: "grin" });
    dolly([[-15, 4.4, RZ - 13], [-.5, 1.2, RZ + 1.5], 34], [[-12, 3.8, RZ - 11], [.3, 1.2, RZ + 1.5], 32], u, d, t);
  },
  dig(u, d, t) {
    use(RIV); look("river"); SHADOW_EXT = 12; GY = (x, z) => GYr(x, z - RZ); flowWater(RIVER, t);
    showB(BOY, true); STICK.visible = true; const rk = Math.sin(t * 6) * .25, found = u > d * .55;
    applyB(BOY, poseB({ x: 2.3, y: 0, z: RZ - .55, ry: .05, lean: .4, hp: .4, a: [[1.0 + rk, .1], [1.25 - rk, .1]], l: [.15, -.1] })); faceB(BOY, { e: found ? "wide" : "open", m: found ? "O" : "smile" });
    DIGHOLE.visible = true; BUNDLES.forEach((b, i) => (b.position.y = lerp(-.2, .07, ss(u, d * .3 + i * .45, d * .55 + i * .45))));
    if (PORT) dolly([[3.3, 2.35, RZ + 3.7], [2.3, .6, RZ + .1], 52], [[3.1, 2.15, RZ + 3.3], [2.3, .55, RZ + .2], 48], u, d, t);
    else dolly([[5.6, 2.4, RZ + 3.2], [2.3, .6, RZ + .2], 40], [[4.8, 2.0, RZ + 2.6], [2.4, .4, RZ + .55], 36], u, d, t);
  },
  match(u, d, t) {
    use(RIV); look("river"); SHADOW_EXT = 8; flowWater(RIVER, t); DIGHOLE.visible = true; BUNDLES.forEach((b) => (b.position.y = .07));
    dolly([[2.0, 1.7, RZ + 2.5], [2.35, 0, RZ + .8], 40], [[2.1, 1.25, RZ + 2.0], [2.35, 0, RZ + .8], 34], u, d, t);
  },
  river_wide(u, d, t) {
    use(RIV); look("riverDusk"); SHADOW_EXT = 40; flowWater(RIVER, t); DIGHOLE.visible = true;
    dolly([[-20, 3, RZ - 8], [10, 2, RZ + 40], 38], [[-14, 6, RZ - 10], [12, 3, RZ + 40], 40], u, d, t);
  },
  // ---- 07 still missing
  file_closed(u, d, t) { docShot("file", u, d, t); },
  vane(u, d, t) {
    parked(PLANE, false, { stair: 0, vane: true, shadow: 16 });
    const v = pW(PLANE, .62, 1.15, -7.2); pl(PL[0], v[0] - 3, v[1] - .5, v[2] + 3, 3, 0xfff0d8, 10);
    pCam(PLANE, [[3.6, .35, -11.5], [.62, 1.1, -7.2], 36], [[2.6, .45, -10.2], [.62, 1.12, -7.2], 30], u, d, t);
  },
  dawn(u, d, t) {
    use(FOR); look("dawn"); SHADOW_EXT = 60; GY = (x, z) => GYf(x - FX, z);
    dolly([[FX - 6, 3.5, 22], [FX, 6, -60], 40], [[FX - 4, 11, 16], [FX + 2, 5, -60], 42], u, d, t);
  },
  end(u, d, t) { docShot("poster", u, d, t, { zoom: 1.05 }); },
  // ---------------------------------------------------------------- the reel's own shots (9:16)
  r_hook(u, d, t) {
    look("storm"); const z = fly(u); inSky(PLANE, z, { stair: 1.3, hole: false });
    gearUp(true); BAG.visible = true; showB(COOPER, true);
    const k = ss(u, .2, 6.9), s = lerp(2.0, 3.45, k), off = u > 6.9 ? u - 6.9 : 0;
    const p = stairPt(PLANE, s), wk = walkB(t * 6.5 + 2, k > 0 && k < 1 ? .35 : 0);
    applyB(COOPER, poseB({ x: p[0], y: p[1] - off * off * 9, z: p[2] + off * 9 - off * off * 4, ry: Math.PI, abs: true, a: off ? [[.4, .9], [.4, .9]] : wk.a, l: off ? [.3, -.2] : wk.l, lean: .06 }));
    faceB(COOPER, { e: "open", m: "flat" });
    pCam(PLANE, [[-2.5, -.7, -13.0], [0, 1.45, -8.5], 52], [[-2.2, -.55, -12.4], [0, 1.35, -8.4], 50], u, d, t, .04);
    tailGlow(PLANE, 1.2); pl(PL[1], ...pW(PLANE, -.9, .9, -10.2), 5.5, 0xd8e2ff, 7); pl(PL[2], ...pW(PLANE, .2, 1.6, -7.2), 1.6, 0xffd8a8, 6);
    rain(.7, { size: 6, speed: 30, wind: .7, len: 1.3, near: 2.5 }); stormFlash(u, [1.2, 5.2]);
  },
  r_ticket(u, d, t) { S2("ticket")(u, d, t); },
  r_note(u, d, t) { const h = 1.9; if (u < h) S2("note_pass")(u + 1.8, h + 2.4, t); else S2("lean")(u - h + .9, d - h + .9, t); },
  r_demands(u, d, t) { S2("demands")(u, d, t); },
  r_slow(u, d, t) {
    look("storm"); const z = fly(u, 9); inSky(PLANE, z, { stair: 0, gear: true, flaps: .5 });
    pCam(PLANE, [[-10, .5, 9], [0, 1.6, -1.5], 50], [[-9, .9, 5], [0, 1.6, -2], 46], u, d, t, .02);
    rain(.9, { size: 8, speed: 24, wind: .5 }); stormFlash(u, [d * .7]);
  },
  r_jolt(u, d, t, c) { S2("jolt")(u, d, t, c); },
  r_tie(u, d, t) { S2("tie")(u, d, t); },
  r_dig(u, d, t) { S2("dig")(u, d, t); },
  r_forest(u, d, t) {
    use(FOR); look("forNight"); SHADOW_EXT = 40; GY = (x, z) => GYf(x - FX, z);
    dolly([[FX, 5, 12], [FX, 3, -50], 50], [[FX, 11, 6], [FX, 4, -50], 52], u, d, t);
    rain(.6, { size: 10, speed: 18, wind: .2 });
  },
  r_end(u, d, t) { S2("end")(u, d, t); },
  // ---- the YouTube thumbnail: Cooper on the open airstair in the storm, room on the right for the title
  thumb(u, d, t) {
    look("storm"); inSky(PLANE, 0, { stair: 1.3, hole: false });
    gearUp(true); BAG.visible = true; showB(COOPER, true); const p = stairPt(PLANE, 3.0);
    applyB(COOPER, poseB({ x: p[0], y: p[1] - .1, z: p[2], ry: Math.PI + .35, abs: true, a: [[.3, .22], [1.45, .3]], l: [.05, -.05], hy: .25 }));
    faceB(COOPER, { e: "wide", b: "n", m: "flat", noBlink: true });
    setCam([p[0] - .6, p[1] + 1.95, p[2] - 4.6], [p[0] - 1.55, p[1] + 1.55, p[2]], 38, t, 0);
    tailGlow(PLANE, 1.4); pl(PL[1], p[0] - .8, p[1] + 2.2, p[2] - 2.2, 5, 0xd8e2ff, 7); pl(PL[2], p[0] + 1.2, p[1] + 2.8, p[2] + 1.0, 3, 0xffd8a8, 7);
    rain(.55, { size: 6, speed: 30, wind: .55, len: 1.1, near: 2.5 }); stormFlash(.75, [.7], .7);
  },
};
