
// ================================================================ TRUE STORY 01: the Flannan Isles lighthouse, December 1900
// Eilean Mor: a cliff-ringed island with the lighthouse on its crown, an east landing (where the Hesperus came in) and the
// west landing ledge (where the storm damage was found, about 33 m above the sea). An interior set (kitchen, clock, hooks)
// sits far above the world. Shots are functions of (u = time into the shot, d = its length, t = time in the reel).
const D2R = Math.PI / 180;
const LH = { x: 10, z: -5 }, LHY = 66;
const IS = { rx: 115, rz: 75 };
function islandQ(x, z) {
  const a = Math.atan2(z / IS.rz, x / IS.rx);
  const n = 1 + .1 * Math.sin(3 * a + 1) + .06 * Math.sin(7 * a + 2) + .03 * Math.sin(13 * a + .5);
  return Math.hypot(x / IS.rx, z / IS.rz) / n;
}
function HT(x, z) {
  const q = islandQ(x, z);
  let top = 44 + 22 * Math.exp(-((x - LH.x) ** 2 + (z - LH.z) ** 2) / (2 * 45 * 45)) + 2.5 * Math.sin(x * .06 + 1) * Math.sin(z * .08);
  top = lerp(LHY, top, ss(Math.hypot(x - LH.x, z - LH.z), 34, 48));
  const c = ss(q, .9, 1.0);
  const rock = Math.sin(x * .9 + z * .3) * Math.sin(z * .7 - x * .2) * 2.5 * c * (1 - c) * 4;
  return lerp(top, -14, c) + rock;
}
GY = HT;
function edgeX(z, y, x0, x1) {           // march from x0 toward x1 until the ground falls below y: the cliff face at height y
  const st = Math.sign(x1 - x0) * .05;
  for (let x = x0; st > 0 ? x < x1 : x > x1; x += st) if (HT(x, z) < y) return x;
  return x1;
}

// ---------------------------------------------------------------- the island
const ISL = new THREE.Group(); scene.add(ISL);
{
  const g = new THREE.PlaneGeometry(360, 250, 250, 172); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) p.setY(i, HT(p.getX(i), p.getZ(i)));
  g.computeVertexNormals();
  const n = g.attributes.normal, col = new Float32Array(p.count * 3);
  const grass = new THREE.Color(0x52703e), grass2 = new THREE.Color(0x6d8a4c), rock = new THREE.Color(0x6a655e), rock2 = new THREE.Color(0x4a4642), wet = new THREE.Color(0x22221f), c = new THREE.Color(), r = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    c.copy(grass).lerp(grass2, hash(Math.floor(x / 4) * 7 + Math.floor(z / 4) * 13) * .7);
    r.copy(rock).lerp(rock2, hash(Math.floor(y / 2.6) + 3));
    c.lerp(r, ss(1 - n.getY(i), .22, .45));
    c.lerp(wet, ss(-y, -9, -3));
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  g.setAttribute("color", new THREE.BufferAttribute(col, 3));
  const m = new THREE.Mesh(g, fm(0xffffff, { vertexColors: true })); m.receiveShadow = true; m.castShadow = false; ISL.add(m);
}

// ---------------------------------------------------------------- the lighthouse and its walled yard
const LHG = new THREE.Group(); LHG.position.set(LH.x, LHY, LH.z); ISL.add(LHG);
const stoneM = fm(0xd6cdb8), slateM = fm(0x3a3f47), blackM = fm(0x15171b, { roughness: .45 }), wallM = fm(0xe4ddcd), doorM = fm(0x2b4a3d), frameM = fm(0xf0ece2);
const glassM = new THREE.MeshStandardMaterial({ color: 0x18202a, roughness: .15, metalness: .4, emissive: 0xffe2a0, emissiveIntensity: 0 });
const winM = new THREE.MeshStandardMaterial({ color: 0x141a22, roughness: .2, metalness: .3, emissive: 0xffc878, emissiveIntensity: 0 });
box(14, 4.2, 7, stoneM, 5, 2.1, 0, LHG);
{
  const sh = new THREE.Shape(); sh.moveTo(-3.6, 0); sh.lineTo(3.6, 0); sh.lineTo(0, 1.9); sh.lineTo(-3.6, 0);
  const g = new THREE.ExtrudeGeometry(sh, { depth: 14, bevelEnabled: false }); g.rotateY(Math.PI / 2); g.translate(-2, 4.2, 0);
  mesh(g, stoneM, 0, 0, 0, LHG);
  for (const s of [-1, 1]) { const rf = box(14.8, .28, 4.4, slateM, 5, 5.18, s * 1.82, LHG); rf.rotation.x = s * .49; }
  box(.6, 1.6, .6, stoneM, 9, 6.4, 0, LHG); box(.6, 1.6, .6, stoneM, 1, 6.4, 0, LHG);
}
for (const s of [-1, 1]) for (let i = 0; i < 4; i++) {               // windows on the long walls
  const x = .4 + i * 3.1;
  box(1.0, 1.3, .08, winM, x, 2.3, s * 3.52, LHG, false); box(1.2, .12, .12, frameM, x, 1.6, s * 3.55, LHG, false); box(1.2, .12, .12, frameM, x, 3.0, s * 3.55, LHG, false);
  box(.08, 1.3, .1, frameM, x, 2.3, s * 3.56, LHG, false);
}
const door = box(1.1, 2.15, .12, doorM, 12.06, 1.08, 0, LHG); door.rotation.y = Math.PI / 2;
box(1.4, .15, 1.4, stoneM, 12.7, .08, 0, LHG);
// the tower
cyl(2.5, 2.2, 19, stoneM, -5, 9.5, 0, 24, LHG);
for (const y of [6, 11, 16]) box(.5, .9, .1, winM, -5, y, 2.36, LHG, false);
cyl(3.0, 2.6, .5, stoneM, -5, 19.2, 0, 24, LHG);
{
  const rail = new THREE.Mesh(new THREE.TorusGeometry(2.9, .05, 4, 32), blackM); rail.rotation.x = Math.PI / 2; rail.position.set(-5, 20.3, 0); LHG.add(rail);
  for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2; cyl(.04, .04, 1.0, blackM, -5 + Math.cos(a) * 2.9, 19.8, Math.sin(a) * 2.9, 4, LHG); }
}
const lantern = cyl(1.7, 1.7, 2.8, glassM, -5, 20.85, 0, 10, LHG);
for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; box(.08, 2.8, .08, blackM, -5 + Math.cos(a) * 1.72, 20.85, Math.sin(a) * 1.72, LHG); }
cyl(1.95, 1.75, .3, blackM, -5, 22.35, 0, 10, LHG);
mesh(new THREE.ConeGeometry(1.9, 1.5, 10), blackM, -5, 23.2, 0, LHG); ico(.25, 1, blackM, -5, 24.1, 0, LHG);
const lampL = new THREE.PointLight(0xffe2a0, 0, 60, 1.6); lampL.position.set(LH.x - 5, LHY + 20.9, LH.z); scene.add(lampL);
// the yard wall with its gate (east)
const WALL = [[-11, -10, 21, -10], [-11, 10, 21, 10], [-11, -10, -11, 10], [21, -10, 21, -1.4], [21, 1.4, 21, 10]];
for (const [x0, z0, x1, z1] of WALL) { const L = Math.hypot(x1 - x0, z1 - z0); const b = box(x0 === x1 ? .5 : L + .5, 1.7, x0 === x1 ? L : .5, wallM, (x0 + x1) / 2, .85, (z0 + z1) / 2, LHG); void b; }
for (const s of [-1, 1]) { box(.7, 2.2, .7, wallM, 21, 1.1, s * 1.6, LHG); ico(.32, 0, wallM, 21, 2.4, s * 1.6, LHG); }
const gate = [];
for (const s of [-1, 1]) {
  const g = new THREE.Group(); g.position.set(21, 0, s * 1.25); LHG.add(g); gate.push(g);
  for (let i = 0; i < 6; i++) box(.05, 1.5, .05, blackM, 0, .85, -s * (.1 + i * .21), g);
  for (const y of [.25, 1.0, 1.55]) box(.06, .06, 1.25, blackM, 0, y, -s * .62, g);
}
// the flagstaff, no flag
const flag = new THREE.Group(); flag.position.set(17, 0, 7); LHG.add(flag);
cyl(.09, .12, 9, frameM, 0, 4.5, 0, 6, flag); box(1.8, .07, .07, frameM, 0, 7.6, 0, flag); ico(.14, 0, frameM, 0, 9.05, 0, flag);
const halyard = box(.015, 8.6, .015, fm(0x9a948a), .14, 4.6, 0, flag);

// ---------------------------------------------------------------- the east landing (a jetty and steps up the cliff)
const EZ = 18, EX = edgeX(EZ, 5, 60, 190);
const ELAND = new THREE.Group(); ISL.add(ELAND);
const concM = fm(0x8d8a84), ironM = fm(0x2a2c30, { roughness: .5 }), woodM = fm(0x6a4a30), ropeM = fm(0xb49a6a);
box(9, 1.2, 7, concM, EX + 2.5, 4.4, EZ, ELAND); box(8.6, 11, 6.6, fm(0x5c5954), EX + 2.5, -1.7, EZ, ELAND);
const STEPS = [];
{
  const N = 170, inst = new THREE.InstancedMesh(new THREE.BoxGeometry(1.6, .26, .42), concM, N); inst.castShadow = inst.receiveShadow = true; ELAND.add(inst);
  for (let k = 0; k < N; k++) {
    const y = 5 + k * .26, z = EZ - 3 - k * .36, x = edgeX(z, y, 40, 175) + .55;
    STEPS.push([x, y, z]); M4.compose(PP.set(x, y - .13, z), Q.identity(), SC.set(1, 1, 1)); inst.setMatrixAt(k, M4);
  }
}
for (let k = 0; k < STEPS.length - 1; k += 6) { const [x, y, z] = STEPS[k]; cyl(.04, .04, 1, ironM, x + .75, y + .5, z, 4, ELAND); }
for (let k = 0; k < 3; k++) { box(.7, .5, .5, woodM, EX + 4 + k * .9, 5.25, EZ + 2.5, ELAND); }   // empty provision boxes

// ---------------------------------------------------------------- the west landing ledge, ~33 m above the sea
const WZ = 14, WX = edgeX(WZ, 33, -40, -170);
const WL = new THREE.Group(); ISL.add(WL);
box(9, 1.2, 8, concM, WX - 2.6, 32.4, WZ, WL);
const crate = new THREE.Group(); WL.add(crate); crate.position.set(WX - 1.6, 33, WZ + 2.2);
const crateB = [];
for (const [w, h, d, x, y, z] of [[1.8, .08, 1.1, 0, .05, 0], [1.8, .9, .08, 0, .5, .52], [1.8, .9, .08, 0, .5, -.52], [.08, .9, 1.1, .88, .5, 0], [.08, .9, 1.1, -.88, .5, 0], [1.9, .08, 1.2, 0, .98, 0]]) crateB.push(box(w, h, d, woodM, x, y, z, crate));
const ropes = [];
for (let k = 0; k < 4; k++) { const r = new THREE.Mesh(new THREE.TorusGeometry(.28 + k * .03, .045, 5, 18), ropeM); r.rotation.x = Math.PI / 2; r.position.set(-.3 + k * .22, .2 + k * .09, (k % 2) * .2); r.castShadow = true; crate.add(r); ropes.push(r); }
const railPosts = [];
for (let k = 0; k < 7; k++) {
  const g = new THREE.Group(); g.position.set(WX - 6.9, 33, WZ - 3.6 + k * 1.2); WL.add(g);
  cyl(.045, .05, 1.1, ironM, 0, .55, 0, 5, g); if (k < 6) { box(.05, .05, 1.2, ironM, 0, 1.05, .6, g); box(.05, .05, 1.2, ironM, 0, .6, .6, g); }
  railPosts.push(g);
}
const crane = new THREE.Group(); crane.position.set(WX - 5.6, 33, WZ - 2.4); WL.add(crane);
cyl(.14, .18, 4.2, ironM, 0, 2.1, 0, 6, crane); { const j = box(.12, .12, 4.5, ironM, -1.6, 3.6, 0, crane); j.rotation.set(0, Math.PI / 2, -.45); }
const boulder = ico(1.0, 1, fm(0x8a847a), WX - 3.8, 33.55, WZ - .8, WL); boulder.scale.set(1.25, .85, 1.05);
const scar = new THREE.Mesh(new THREE.CircleGeometry(1.1, 18), new THREE.MeshStandardMaterial({ color: 0xa8a59e, roughness: 1 })); scar.rotation.x = -Math.PI / 2; scar.position.set(WX - 3.8, 33.02, WZ - .8); scar.scale.set(1.2, 1, 1); WL.add(scar);
const WSTEPS = [];
{
  const N = 120, inst = new THREE.InstancedMesh(new THREE.BoxGeometry(1.5, .26, .42), concM, N); inst.castShadow = inst.receiveShadow = true; WL.add(inst);
  for (let k = 0; k < N; k++) {
    const y = 4 + k * .245, z = WZ - 5 - k * .36, x = edgeX(z, y, -40, -170) - .5;
    WSTEPS.push([x, y, z]); M4.compose(PP.set(x, y - .13, z), Q.identity(), SC.set(1, 1, 1)); inst.setMatrixAt(k, M4);
  }
}
const measure = new THREE.Group(); WL.add(measure);
const measM = glow(0xffb547, 1.6, { fog: false });
cyl(.12, .12, 33, measM, WX - 9.5, 16.5, WZ + 4.5, 6, measure, false);
for (const y of [0, 33]) box(1.6, .14, .14, measM, WX - 9.5, y, WZ + 4.5, measure, false);
function ledgeState(k) {          // 0 = as the keepers left it, 1 = as the search party found it
  const f = clamp(k);
  crateB.forEach((b, i) => { const a = hash(i * 7 + 1), c = hash(i * 3 + 5); b.position.y = lerp([.05, .5, .5, .5, .5, .98][i], .06 + i * .03, f); b.rotation.set(f * (a - .5) * 2.4, f * c * 2, f * (c - .5) * 1.4); b.position.x = lerp([0, 0, 0, .88, -.88, 0][i], (a - .5) * 3.2, f); b.position.z = lerp([0, .52, -.52, 0, 0, 0][i], (c - .5) * 3 + f * 1.2, f); });
  ropes.forEach((r, i) => { r.position.set(lerp(-.3 + i * .22, -1.8 + i * 1.1, f), lerp(.2 + i * .09, .05, f), lerp((i % 2) * .2, -1.5 + i * 1.3, f)); r.scale.set(1, lerp(1, 2.2, f), 1); });
  railPosts.forEach((g, i) => { g.rotation.z = f * (1.05 + hash(i) * .35); g.rotation.x = f * (hash(i * 5) - .5) * .5; });
  boulder.position.set(WX - 3.8 + f * 3.1, 33.55, WZ - .8 + f * 1.4); boulder.rotation.set(f * .9, f * .6, f * 1.3);
  scar.visible = f > .5;
}

// ---------------------------------------------------------------- the surge: a wall of white water climbing the west cliff
const surge = new THREE.Mesh(new THREE.PlaneGeometry(60, 1, 48, 30), new THREE.MeshStandardMaterial({ color: 0xe6eef2, roughness: .55, flatShading: true, transparent: true, opacity: .93 }));
surge.frustumCulled = false; scene.add(surge);
const surgeB = surge.geometry.attributes.position.array.slice();
function surgeAt(k, t) {          // k: 0 (nothing) .. 1 (over the ledge) .. falling back after
  surge.visible = k > 0; if (!k) return;
  const p = surge.geometry.attributes.position, top = 46 * Math.sin(Math.PI * clamp(k) * .62) + 2;
  for (let i = 0; i < p.count; i++) {
    const sx = surgeB[i * 3], v = surgeB[i * 3 + 1] + .5;               // v 0 (sea) .. 1 (crest)
    const z = WZ + sx, y = v * top * (1 - .25 * (sx / 30) ** 2);
    const face = edgeX(z, Math.max(y, 1), -40, -170);
    const n = Math.sin(sx * .7 + t * 3) * Math.sin(v * 9 + t * 5) * 1.4;
    p.setXYZ(i, face - 2.5 - Math.sin(v * Math.PI) * 6 - (1 - v) * 4 + n, y + n * .5, z);
  }
  p.needsUpdate = true; surge.geometry.computeVertexNormals();
}

// ---------------------------------------------------------------- the interior set (far above the world): kitchen, clock, hooks, bed
const INT = new THREE.Group(); INT.position.set(0, 300, 0); scene.add(INT);
const iWall = fm(0xd8d0bf), iFloor = fm(0x45301f), iWood = fm(0x7a5636), iChair = fm(0xb08a5a), iDark = fm(0x1b1b1e, { roughness: .5 });
box(7.4, .1, 6.4, iFloor, 0, -.05, 0, INT); box(7.4, .1, 6.4, iWall, 0, 3.25, 0, INT);
box(7.4, 3.3, .1, iWall, 0, 1.6, -3.2, INT); box(7.4, 3.3, .1, iWall, 0, 1.6, 3.2, INT);
box(.1, 3.3, 6.4, iWall, -3.7, 1.6, 0, INT);
box(.1, 3.3, 2.0, iWall, 3.7, 1.6, -2.2, INT); box(.1, 3.3, 2.6, iWall, 3.7, 1.6, 1.9, INT); box(.1, 1.0, 1.8, iWall, 3.7, .5, -.3, INT); box(.1, .6, 1.8, iWall, 3.7, 3.0, -.3, INT);
const iWin = box(.04, 1.7, 1.8, new THREE.MeshBasicMaterial({ color: 0x9aaab8 }), 3.78, 1.85, -.3, INT, false);
for (const z of [-1.2, -.3, .6]) box(.08, 1.8, .07, frameM, 3.68, 1.85, z, INT, false);
box(.08, .07, 1.9, frameM, 3.68, 1.85, -.3, INT, false);
box(7.4, .12, .12, iWood, 0, .06, -3.12, INT);
// the range and its flue
box(1.3, .95, .7, iDark, -1.6, .48, -2.8, INT); box(.35, 2.3, .35, iDark, -1.6, 2.1, -2.95, INT); box(1.5, .06, .8, fm(0x3a3a3e), -1.6, .98, -2.78, INT);
// the clock: case, face, hands, pendulum (stopped)
const clock = new THREE.Group(); clock.position.set(1.4, 2.15, -3.12); INT.add(clock);
box(.5, .62, .12, iWood, 0, 0, 0, clock); box(.24, .55, .08, iWood, 0, -.55, 0, clock);
const clockFace = new THREE.Mesh(new THREE.CircleGeometry(.2, 32), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .7 })); clockFace.position.set(0, .06, .065); clock.add(clockFace);
LATE.push([clockFace.material, "clock"]);
const hH = box(.018, .11, .01, iDark, 0, .06, .075, clock); hH.geometry.translate(0, .05, 0); hH.position.y = .06;
const hM = box(.012, .16, .01, iDark, 0, .06, .08, clock); hM.geometry.translate(0, .075, 0); hM.position.y = .06;
hH.rotation.z = -2.2; hM.rotation.z = -4.4;
const pend = new THREE.Group(); pend.position.set(0, -.3, .05); clock.add(pend); box(.015, .4, .01, fm(0xb89a50, { metalness: .6, roughness: .3 }), 0, -.2, 0, pend); cyl(.06, .06, .015, fm(0xc8a858, { metalness: .6, roughness: .3 }), 0, -.42, 0, 16, pend).rotation.x = Math.PI / 2;
// table and chairs (true version: tidy; myth version: a chair on its back and a meal left out)
const table = new THREE.Group(); table.position.set(0, 0, .3); INT.add(table);
box(1.7, .07, 1.0, iWood, 0, .76, 0, table); for (const [x, z] of [[-.75, -.42], [.75, -.42], [-.75, .42], [.75, .42]]) box(.07, .74, .07, iWood, x, .37, z, table);
function chair(x, z, ry) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; INT.add(g);
  box(.46, .05, .44, iChair, 0, .46, 0, g); for (const [a, b] of [[-.2, -.19], [.2, -.19], [-.2, .19], [.2, .19]]) box(.04, .46, .04, iChair, a, .23, b, g);
  box(.46, .5, .04, iChair, 0, .72, -.2, g); return g;
}
const chairs = [chair(-.45, -.35, 0), chair(.45, -.35, 0), chair(0, 1.15, Math.PI)];
const meal = new THREE.Group(); table.add(meal);
for (const [x, z] of [[-.45, -.18], [.45, -.18], [0, .3]]) { cyl(.16, .13, .025, fm(0xeeeae0), x, .81, z, 16, meal); ico(.07, 1, fm(0x8a5a30), x, .84, z, meal).scale.set(1.2, .45, 1); ico(.04, 0, fm(0xd8c080), x + .05, .83, z + .03, meal); cyl(.04, .035, .09, fm(0xe8e4d8), x + .22, .845, z + .05, 10, meal); }
const lampI = new THREE.Group(); table.add(lampI); cyl(.07, .09, .18, fm(0xb89a50, { metalness: .6, roughness: .35 }), .55, .88, .3, 10, lampI); cyl(.05, .06, .2, new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: .35 }), .55, 1.06, .3, 10, lampI);
// the logbook (shown only in the myth shot)
const book = new THREE.Group(); book.position.set(-.1, .8, .1); table.add(book);
const pageM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9 }); LATE.push([pageM, "log"]);
box(.9, .04, .62, fm(0x3a2418), 0, 0, 0, book);
{ const pg = new THREE.Mesh(new THREE.PlaneGeometry(.86, .58), pageM); pg.rotation.x = -Math.PI / 2; pg.position.y = .025; book.add(pg); }
// three hooks by the door, one oilskin still hanging; a sou'wester on the shelf
const hooks = new THREE.Group(); hooks.position.set(-3.62, 0, 1.2); INT.add(hooks);
box(.05, .12, 1.7, iWood, 0, 1.72, .45, hooks);
for (let k = 0; k < 3; k++) { const h = cyl(.025, .02, .14, fm(0x2a2a2a, { metalness: .5 }), .08, 1.74, -.15 + k * .6, 5, hooks); h.rotation.z = Math.PI / 2 - .4; }
const oilM = fm(0xc49a2e, { roughness: .45, flatShading: false });
const coat = new THREE.Group(); coat.position.set(.18, 0, 1.05); hooks.add(coat);
{ const b = cyl(.17, .27, .95, oilM, 0, 1.18, 0, 12, coat); b.scale.set(.55, 1, 1); box(.12, .1, .42, oilM, 0, 1.64, 0, coat); for (const s of [-1, 1]) { const sl = cyl(.06, .08, .7, oilM, .02, 1.3, s * .26, 8, coat); sl.rotation.x = s * .12; } box(.1, .12, .16, oilM, .02, 1.72, 0, coat); }
const hat = new THREE.Group(); hat.position.set(.15, 2.12, .15); hooks.add(hat);
box(.3, .03, 1.7, iWood, -.08, -.05, .3, hat); cyl(.14, .19, .14, oilM, 0, .05, 1.0, 10, hat); cyl(.26, .26, .02, oilM, 0, -.01, 1.0, 14, hat);
// the door (closed), a bed in the corner (unmade)
box(1.0, 2.1, .08, doorM, -2.5, 1.05, 3.14, INT); cyl(.035, .035, .05, fm(0xb89a50, { metalness: .6 }), -2.1, 1.0, 3.08, 8, INT).rotation.x = Math.PI / 2;
const bed = new THREE.Group(); bed.position.set(2.9, 0, 2.0); INT.add(bed);
box(.95, .32, 2.0, iWood, 0, .25, 0, bed); box(.95, .7, .07, iWood, 0, .45, -1.0, bed); box(.85, .1, 1.9, fm(0xe8e2d2), 0, .45, 0, bed);
ico(.22, 1, fm(0xf0ebe0), 0, .55, -.75, bed).scale.set(1.6, .45, .8);
{
  const g = new THREE.PlaneGeometry(1.1, 1.5, 14, 18); g.rotateX(-Math.PI / 2); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, .08 * Math.sin(x * 9 + z * 4) * Math.cos(z * 7) + .1 * Math.exp(-((x + .1) ** 2 + (z - .2) ** 2) * 6) + (Math.abs(x) > .45 ? -(Math.abs(x) - .45) * 2.5 : 0)); }
  g.computeVertexNormals(); const bl = new THREE.Mesh(g, fm(0x6a6f78, { flatShading: false })); bl.position.set(0, .54, .2); bl.rotation.y = .15; bl.castShadow = bl.receiveShadow = true; bed.add(bl);
}
const winL = new THREE.PointLight(0xc8d6e6, 0, 12, 1.2); winL.position.set(3.2, 301.9, -.3); scene.add(winL);

// ---------------------------------------------------------------- ships
const archtor = steamer({ hull: 0x1a1c20, cabin: 0xd8d2c2, funnel: 0x1a1a1e, band: 0xb0302a, lit: true });
const hesperus = steamer({ hull: 0x121416, cabin: 0xe8e4da, funnel: 0xc8a56a, band: 0x121416, lit: false });
const shipLamp = new THREE.PointLight(0xffd090, 0, 40, 1.5); scene.add(shipLamp);

// ---------------------------------------------------------------- the people (soft low-poly adults with friendly faces)
const SK = { skin: 0xf0c6a2, skinD: 0xd9a07e, shoe: 0x1a1614 };
const moore = makeKid({ adult: true, top: 0x2c3442, pants: 0x23262c, inner: 0x3a4250, hair: 0x4a3426, cap: true, capC: 0x1b1e24, seed: 3, cast: true, short: true, tache: true, ...SK });
const ducat = makeKid({ adult: true, top: 0x1e2742, pants: 0x1a1d28, inner: 0xe8e4da, hair: 0x6a4a32, cap: true, capC: 0x151a2a, seed: 5, cast: true, short: true, beard: true, beardC: 0x7a6250, ...SK });
const marsh = makeKid({ adult: true, top: 0x1e2742, pants: 0x1a1d28, inner: 0xe8e4da, hair: 0x2e2420, cap: true, capC: 0x151a2a, seed: 7, cast: true, short: true, tache: true, ...SK, skin: 0xe8b894 });
const macar = makeKid({ adult: true, top: 0x1e2742, pants: 0x1a1d28, inner: 0xe8e4da, hair: 0x8a4a2a, messy: true, seed: 9, cast: true, short: true, tache: true, ...SK });
const ducO = makeKid({ adult: true, top: 0xc49a2e, pants: 0xb08a2a, inner: 0xa8822a, hair: 0x6a4a32, cap: true, capC: 0xb08a2a, seed: 5, cast: true, short: true, beard: true, beardC: 0x7a6250, ...SK });
const marO = makeKid({ adult: true, top: 0xc49a2e, pants: 0xb08a2a, inner: 0xa8822a, hair: 0x2e2420, cap: true, capC: 0xb08a2a, seed: 7, cast: true, short: true, tache: true, ...SK, skin: 0xe8b894 });
const macS = makeKid({ adult: true, top: 0xeae6dc, pants: 0x22252c, inner: 0xd8d2c4, hair: 0x8a4a2a, messy: true, seed: 9, cast: true, short: true, tache: true, ...SK });
const PEOPLE = [moore, ducat, marsh, macar, ducO, marO, macS];
// the two oilskinned keepers at the west-landing crate, side by side on its landward side, facing the camera across it
const MEN = [[ducO, WX - 2.25, WZ + 3.15, Math.PI + .15], [marO, WX - .95, WZ + 3.1, Math.PI - .15]];

// ---------------------------------------------------------------- looks
const LOOKS = {
  storm: { fog: [0x1a232d, 40, 520], sky: [0x0a0e14, 0x26313d, 0x1a232d], cl: [0x10151b, 0x323d49, .78], sea: { deep: 0x060d12, shal: 0x142624, sky: 0x2e3842, amp: .8, foam: .7 },
    hemi: [0x7a8aa4, 0x141a20, 1.9], sun: [0xa8bcdc, 2.0, [-.4, .7, .5]], g: { uSat: .8, uCool: .2, uVig: .42, uGrain: .045, uCon: .08, uLift: .5 } },
  grey: { fog: [0x7f898f, 70, 520], sky: [0x59636e, 0x929ba1, 0x7f898f], cl: [0x4c545c, 0x9aa2a8, .85], sea: { deep: 0x172a2e, shal: 0x3a5a58, sky: 0x8a969c, amp: .55, foam: .6 },
    hemi: [0xc2cad2, 0x4a5054, 2.4], sun: [0xeef0f2, 3.2, [.5, .65, .45]], g: { uSat: .74, uCool: .1, uVig: .38, uGrain: .035, uCon: .06 } },
  gale: { fog: [0x3c464e, 50, 420], sky: [0x262d35, 0x515a62, 0x3c464e], cl: [0x22282e, 0x5a626a, .9], sea: { deep: 0x0c1a1e, shal: 0x2a4644, sky: 0x58646c, amp: 1, foam: .9 },
    hemi: [0x9aa6b4, 0x2a3034, 2.2], sun: [0xd8dee6, 2.4, [-.5, .6, .4]], g: { uSat: .7, uCool: .16, uVig: .45, uGrain: .045, uCon: .1 } },
  night: { fog: [0x0b101a, 40, 500], sky: [0x03050c, 0x0f1626, 0x0b101a], cl: [0x080b12, 0x1a2230, .35], sea: { deep: 0x050d14, shal: 0x122428, sky: 0x1e2a38, amp: .35, foam: .45 },
    hemi: [0x5a6a90, 0x0a0c12, 1.3], sun: [0xaabce0, 1.8, [.3, .55, .6]], g: { uSat: .85, uCool: .2, uVig: .45, uGrain: .04, uCon: .08 }, stars: .9 },
  room: { fog: [0x20242a, 30, 120], sky: [0, 0, 0], cl: null, sea: null, hemi: [0xa8b4c2, 0x3a3430, 1.3], sun: [0xc8d6e6, 0, [.5, .5, .5]], g: { uSat: .72, uCool: .1, uVig: .5, uGrain: .04, uCon: .08 } },
};
LOOKS.sepia = { ...LOOKS.room, hemi: [0xffe6c0, 0x40301e, 1.8], g: { uSat: .5, uSepia: .82, uVig: .62, uGrain: .085, uCon: .16, uCA: .0025, uWarm: .1 } };
const G0 = { uSat: 1, uVig: .3, uFlash: 0, uCool: 0, uWarm: 0, uCA: .0006, uCon: 0, uSepia: 0, uGrain: .03, uLift: 0, uDark: 0 };
let SUNDIR = new THREE.Vector3(0, 1, 0);
function look(k) {
  const L = LOOKS[k];
  scene.fog.color.set(L.fog[0]); scene.fog.near = L.fog[1]; scene.fog.far = L.fog[2];
  skyU.uTop.value.set(L.sky[0]); skyU.uMid.value.set(L.sky[1]); skyU.uBot.value.set(L.sky[2]); skyU.uGlow.value = 0; skyU.uStars.value = L.stars || 0; skyU.uHz.value = .4;
  skyU.uClOn.value = L.cl ? 1 : 0; skyU.uFogC.value.set(L.fog[0]); if (L.cl) { cloudU.uC1.value.set(L.cl[0]); cloudU.uC2.value.set(L.cl[1]); cloudU.uCov.value = L.cl[2]; }
  sea.visible = !!L.sea; if (L.sea) seaSetup(L.sea);
  hemi.color.set(L.hemi[0]); hemi.groundColor.set(L.hemi[1]); hemi.intensity = L.hemi[2];
  sun.color.set(L.sun[0]); sun.intensity = L.sun[1]; SUNDIR.set(...L.sun[2]).normalize();
  for (const k2 in G0) grade.uniforms[k2].value = G0[k2];
  for (const k2 in L.g) grade.uniforms[k2].value = L.g[k2];
  bloom.strength = .32;
}
function flashes(t, list) { let f = 0; for (const t0 of list) f += pulse(t, t0, .045) + .75 * pulse(t, t0 + .14, .04) + .45 * pulse(t, t0 + .32, .07); return clamp(f); }
function lightning(f, seed, at) {          // f 0..1: brighten the world for a strike; at = where the bolt comes down
  if (f <= 0) return;
  grade.uniforms.uFlash.value += f * .22; hemi.intensity += f * 3.2; cloudU.uFlash.value = f; sun.intensity += f * 1.5;
  if (at && f > .25) { boltG.visible = true; bolt(seed, at[0], at[1]); }
}

// ---------------------------------------------------------------- cameras
const mix3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
function orbit(tg, dist, yaw, pitch) { const y = yaw * D2R, p = pitch * D2R; return [tg[0] + dist * Math.sin(y) * Math.cos(p), tg[1] + dist * Math.sin(p), tg[2] + dist * Math.cos(y) * Math.cos(p)]; }
const CAMT = new THREE.Vector3();
function setCam(p, tg, fov = 38, t = 0, sh = 0) {
  const s = sh ? [Math.sin(t * 1.7) * .6 + Math.sin(t * 4.3 + 1) * .25, Math.sin(t * 2.1 + 2) * .5 + Math.sin(t * 5.1) * .2, Math.sin(t * 1.3 + 4) * .5].map((v) => v * sh) : [0, 0, 0];
  camera.fov = fov; camera.updateProjectionMatrix();
  camera.position.set(p[0] + s[0], p[1] + s[1], p[2] + s[2]);
  CAMT.set(tg[0] + s[0] * .4, tg[1] + s[1] * .4, tg[2] + s[2] * .4); camera.lookAt(CAMT);
}
function dolly(A, B, u, d, t, sh = 0, e = sm) { const k = e(clamp(u / d)); setCam(mix3(A[0], B[0], k), mix3(A[1], B[1], k), lerp(A[2] ?? 38, B[2] ?? A[2] ?? 38, k), t, sh); }
function faceLight(P, k = 2.2, off = [0, 1.6, 1.8]) {            // a soft key on a face, from the camera side
  V.copy(camera.position).sub(P.base.position).setY(0).normalize();
  fill.position.set(P.base.position.x + V.x * off[2], P.base.position.y + off[1], P.base.position.z + V.z * off[2]); fill.intensity = k; fill.distance = 7;
}
const at = (P) => [P.base.position.x, P.base.position.y, P.base.position.z];

// ---------------------------------------------------------------- reset between shots
const WP = (x, z) => [x, HT(x, z), z];
function RESET() {
  ISL.visible = true; INT.visible = false; archtor.visible = hesperus.visible = false; shipLamp.intensity = 0;
  PEOPLE.forEach((P) => { show(P, false); setFace(P, {}); });
  surgeAt(0, 0); rain(0, V, 0); sprayOff(); smoke(0, V, [0, 0, 0], false); boltG.visible = false; beamMat.uniforms.uOn.value = 0;
  lampL.intensity = 0; glassM.emissiveIntensity = 0; winM.emissiveIntensity = 0; winL.intensity = 0; fill.intensity = 0; rim.intensity = 0; lamp.intensity = 0; headL.intensity = 0;
  measure.visible = false; meal.visible = false; book.visible = false; chairs[2].position.set(0, 0, 1.15); chairs[2].rotation.set(0, Math.PI, 0, "XYZ");
  ledgeState(1); seaU.uRX.value = -9999; seaU.uRH.value = 0; cloudU.uFlash.value = 0;
  iWin.material.color.set(0x9aaab8); gate.forEach((g) => (g.rotation.y = 0));
  moonG.visible = false; SHADOW_EXT = 40;
}
let SHADOW_EXT = 40;
function inside(k = "room") { look(k); ISL.visible = false; INT.visible = true; winL.intensity = 7; }

// ---------------------------------------------------------------- the shots
const SHOTS = {
  hook(u, d, t) {
    look("storm"); const L0 = [LH.x - 5, LHY + 21, LH.z], tg = [LH.x - 5, 64, LH.z];
    const eo = (x) => 1 - (1 - x) ** 3;
    dolly([orbit(L0, 7, -38, 6), L0, 40], [orbit(tg, 150, -36, -7), tg, 32], u, d * 1.15, t, .45, eo);
    rain(t, camera.position, 1);
    const f = flashes(u, [.35, d - .9]); lightning(f, 7, [LH.x + 200, LH.z - 300]);
  },
  mythflash(u, d, t) {
    inside("sepia"); meal.visible = true; lamp.position.set(.3, 302.4, .8); lamp.target.position.set(0, 300.3, .9); lamp.intensity = 14; lamp.distance = 6; lamp.angle = .9; chairs[2].rotation.set(-Math.PI / 2, Math.PI, 0, "YXZ"); chairs[2].position.set(.15, .23, 1.45);
    dolly([[1.9, 301.5, 2.95], [.1, 300.4, 1.1], 40], [[1.4, 301.3, 2.7], [.1, 300.4, 1.1], 36], u, d, t, .08);
    grade.uniforms.uCA.value = .002 + .006 * pulse(u, .1, .12) + .006 * pulse(u, d - .5, .15);
  },
  archtor(u, d, t) {
    look("storm"); archtor.visible = true;
    const S = [-340, 0, 70 - u * 3.2]; ride(archtor, S[0], S[2], t, Math.PI / 2);
    shipLamp.position.set(S[0] - 2, 6, S[2]); shipLamp.intensity = 5;
    smoke(t, new THREE.Vector3(S[0], 9.5, S[2] - 3.2), [.2, 0, .9]);
    setCam([S[0] - 95, 16 + seaH(S[0] - 95, S[2] + 10, t) * .3, S[2] + 10], [0, 8, -10], 38, t, .45);
    rain(t, camera.position, .8);
    const f = flashes(u, [d * .45]); lightning(f, 21, [120, -190]);
  },
  hesperus(u, d, t) {
    look("grey"); hesperus.visible = true;
    const S = [310 - u * 4.2, 0, 34]; ride(hesperus, S[0], S[2], t, Math.PI);
    smoke(t, new THREE.Vector3(S[0] - 3.2, 9.5, S[2]), [.9, 0, -.2]);
    setCam([S[0] + 60, 12 + seaH(S[0] + 60, S[2] + 14, t) * .35, S[2] + 14], [130, 26, 10], 38, t, .35);
  },
  flag(u, d, t) {
    look("grey"); const F = [LH.x + 17, LHY, LH.z + 7];
    halyard.rotation.z = Math.sin(t * 2.3) * .04; halyard.rotation.x = Math.sin(t * 1.7) * .03;
    dolly([[F[0] + 2.6, LHY + 1.5, F[2] + 2.4], [F[0] - 20, LHY + 13, F[2] - 6], 40], [[F[0] + 2.2, LHY + 1.4, F[2] + 2.1], [F[0] - 20, LHY + 14, F[2] - 6], 38], u, d, t, .12);
  },
  jetty(u, d, t) {
    look("grey");
    const p = [EX + 24, 11 + seaH(EX + 24, EZ + 9, t) * .5, EZ + 9];
    setCam(p, [EX + 1, 6.5 + u * .3, EZ - 3], 40, t, .5);
  },
  climb(u, d, t) {
    look("grey"); show(moore, true);
    const k = lerp(14, 34, u / d), i = Math.floor(k), w = k - i, A = STEPS[i], B = STEPS[i + 1];
    const x = lerp(A[0], B[0], w), y = lerp(A[1], B[1], w), z = lerp(A[2], B[2], w);
    const wk = walkP(t * 7 + 1, .5);
    applyPose(moore, pose({ x: x - .1, y: y + wk.bob * .5 + .02, z, abs: true, ry: Math.PI, lean: .18, a: wk.a, l: [[wk.l[0][0] + .35, wk.l[0][1] + .2], [wk.l[1][0] + .35, wk.l[1][1] + .2]], hp: -.25 }));
    setFace(moore, { mouth: "flat" }); faceLight(moore, 1.6);
    setCam([x + 5.5, y + .6, z + 2.4], [x, y + 1.25, z - .4], 38, t, .2);
  },
  gate(u, d, t) {
    look("grey"); show(moore, true); const G = [LH.x + 21, LHY, LH.z];
    const k = sm(clamp(u / (d * .8))), mx = lerp(G[0] + 6.5, G[0] + .75, k);
    const wk = walkP(t * 8 + 2, .5 * (1 - k * k));
    applyPose(moore, pose({ x: mx, y: wk.bob, z: G[2] - .3, ry: -Math.PI / 2, a: k > .9 ? [[.06, .14, .2], [1.2 * ss(u, d * .8, d * .95), .1, .3]] : wk.a, l: wk.l, hy: .15 }));
    setFace(moore, { mouth: "flat" });
    setCam([mx + 2.3, LHY + 1.95, G[2] + .1], [G[0] - 8, LHY + 1.2, G[2] - .4], 40, t, .12);
  },
  clock(u, d, t) {
    inside(); pend.rotation.z = 0;
    dolly([[1.2, 302.12, -1.9], [1.4, 302.16, -3.1], 30], [[1.33, 302.15, -2.5], [1.4, 302.18, -3.1], 28], u, d, t, .03);
  },
  hooks(u, d, t) {
    inside();
    dolly([[-2.75, 301.62, -.6], [-3.62, 301.45, 2.3], 38], [[-2.8, 301.55, .1], [-3.62, 301.4, 2.4], 36], u, d, t, .03);
  },
  coat(u, d, t) {
    inside(); const f = flashes(u, [d * .55]);
    iWin.material.color.setRGB(.6 + f * .9, .67 + f * .9, .72 + f * .9); winL.intensity = 7 + f * 30;
    dolly([[.6, 301.6, -1.9], [-2.9, 301.1, 2.7], 40], [[.1, 301.55, -1.2], [-2.9, 301.1, 2.7], 38], u, d, t, .03);
  },
  keepers(u, d, t, c) {
    look("grey"); const z = 7.2, xs = [13.9, 15.0, 16.1], m = c.marks || {}, T = (k, dflt) => (m[k] !== undefined ? m[k] - c.s : dflt);
    const n2 = T("n2", d * .2), n3 = T("n3", d * .4), gone = T("gone", d * .7), who = u < n2 ? 0 : u < n3 ? 1 : u < gone - .55 ? 2 : -1;
    const PS = [ducat, marsh, macar];
    PS.forEach((P, i) => {
      show(P, u < gone);
      applyPose(P, pose({ x: xs[i], z, ry: Math.sin(t * .4 + i) * .05, hy: Math.sin(t * .6 + i * 2) * .1, hp: .03, a: [[.05, .12, .15], [.05, .12, .15]] }));
      setFace(P, { mouth: "smile" });
    });
    if (who >= 0) {
      const P = PS[who], hx = xs[who], k = (u - [0, n2, n3][who]) * .06;
      fill.position.set(hx + .8, LHY + 2.2, z + 2.2); fill.intensity = 4; fill.distance = 6;
      setCam([hx + .25 - k, LHY + 1.62, z + 2.3 - k], [hx, LHY + 1.55, z], 34, t, .03);
    } else {
      fill.position.set(15, LHY + 2.6, 11); fill.intensity = 3; fill.distance = 9;
      grade.uniforms.uFlash.value += flashes(u, [gone - .05]) * .4;
      const k = clamp((u - gone + .55) / 2);
      setCam([15.0, LHY + 1.5 - k * .2, 13.2 + k * 1.2], [14.6, LHY + 2.8, -2], 38, t, .05);
    }
  },
  myth(u, d, t) {
    inside("sepia"); meal.visible = true; lamp.position.set(.3, 302.4, .8); lamp.target.position.set(0, 300.3, .9); lamp.intensity = 14; lamp.distance = 6; lamp.angle = .9; chairs[2].rotation.set(-Math.PI / 2, Math.PI, 0, "YXZ"); chairs[2].position.set(.15, .23, 1.45);
    dolly([[2.2, 301.65, 2.95], [-.1, 300.6, .6], 40], [[1.4, 301.5, 3.0], [-.1, 300.6, .5], 38], u, d, t, .03);
  },
  logbook(u, d, t) {
    inside("sepia"); book.visible = true; meal.visible = false;
    dolly([[.13, 302.1, .66], [.13, 300.825, .44], 34], [[.13, 301.95, .64], [.13, 300.825, .44], 33], u, d, t, .02);
  },
  westledge(u, d, t) {
    look("grey"); SUNDIR.set(-.62, .55, .3).normalize(); measure.visible = true; SHADOW_EXT = 70;
    dolly([[WX - 80, 9, WZ + 30], [WX - 2, 21, WZ + 1], 38], [[WX - 66, 10, WZ + 24], [WX - 2, 21, WZ + 1], 38], u, d, t, .3);
  },
  rail(u, d, t) {
    look("grey"); SUNDIR.set(-.62, .55, .3).normalize(); SHADOW_EXT = 14;
    dolly([[WX - 2.6, 34.9, WZ + 5.4], [WX - 7.2, 33.3, WZ - .2], 38], [[WX - 3.2, 34.7, WZ + 4.6], [WX - 7.2, 33.3, WZ - 1.2], 38], u, d, t, .06);
  },
  rock(u, d, t) {
    look("grey"); SUNDIR.set(-.62, .55, .3).normalize(); SHADOW_EXT = 14;
    dolly([[WX - 5.8, 35.9, WZ + 3.6], [WX - 2.3, 33.2, WZ - .1], 40], [[WX - 5.3, 35.5, WZ + 3.1], [WX - 2.3, 33.2, WZ - .1], 38], u, d, t, .05);
  },
  wavemen(u, d, t) {
    look("gale"); SUNDIR.set(-.62, .55, .3).normalize(); SHADOW_EXT = 12; ledgeState(0);
    MEN.forEach(([P, x, z, ry], i) => {
      show(P, true); applyPose(P, pose({ x, z, y: 33, abs: true, ry, lean: .32 + Math.sin(t * 2.2 + i) * .07, a: [[.95 + Math.sin(t * 3 + i) * .15, .1, .6], [.9, .1, .6]], l: [[.25, .4], [.1, .2]], hp: -.15 }));
      setFace(P, { mouth: "flat" });
    });
    fill.position.set(WX - 1.2, 36, WZ - 1); fill.intensity = 3; fill.distance = 9;
    spray(t, [[WX - 9, 26, WZ - 4, 1], [WX - 9, 24, WZ + 8, 2]], .9);
    dolly([[WX - 1.9, 36.3, WZ - 3.4], [WX - 1.6, 34.3, WZ + 3.0], 38], [[WX - 1.8, 36.0, WZ - 2.7], [WX - 1.6, 34.4, WZ + 3.0], 36], u, d, t, .25);
    rain(t, camera.position, .8, 14);
  },
  wave(u, d, t) {
    look("gale"); SUNDIR.set(-.62, .55, .3).normalize(); SHADOW_EXT = 40;
    const hit = d * .55;
    ledgeState(ss(u, hit + .25, hit + .7));
    seaU.uRX.value = lerp(WX - 200, WX - 4, ss(u, 0, hit + .1)); seaU.uRZ.value = WZ; seaU.uRH.value = 10 * (1 - ss(u, hit + .2, hit + 1.2));
    surgeAt(u < hit - .25 ? 0 : clamp((u - hit + .25) / 1.4), t);
    if (u > hit - .1) spray(t, [[WX - 3, 33, WZ - 3, 1], [WX - 3, 33, WZ + 2, 2], [WX - 3, 36, WZ + 6, 3], [WX - 3, 30, WZ - 7, 4]], 2.2 * (1 - ss(u, hit + 1.2, d)));
    const gone = u > hit + .35;
    MEN.forEach(([P, x, z, ry], i) => {
      show(P, !gone); applyPose(P, pose({ x, z, y: 33, abs: true, ry: ry + (u > hit - 1 ? -1.2 : 0), lean: .2, a: [[.4, .3, .5], [.4, .3, .5]], hp: -.2 }));
    });
    grade.uniforms.uFlash.value += .85 * ss(u, hit + .05, hit + .3) * (1 - ss(u, hit + .3, hit + 1.1));
    dolly([[WX - 72, 13, WZ + 34], [WX - 6, 22, WZ + 2], 38], [[WX - 62, 15, WZ + 29], [WX - 6, 24, WZ + 2], 38], u, d, t, .45 + 1.2 * pulse(u, hit + .2, .5));
    rain(t, camera.position, .7);
  },
  shirt(u, d, t) {
    look("storm"); show(macS, true); winM.emissiveIntensity = 1.6; SHADOW_EXT = 14;
    const x0 = LH.x + 13.2, x1 = LH.x + 19.5, k = clamp(u / d), x = lerp(x0, x1, k), z = LH.z + .4;
    const wk = walkP(t * 10 + 1, .6, .25);
    applyPose(macS, pose({ x, z, y: wk.bob, ry: Math.PI / 2, lean: wk.lean + .08, a: [[.4, .5, 1.1], [.4, .5, 1.1]], l: wk.l, hy: u > d * .55 ? -.6 * ss(u, d * .55, d * .8) : 0 }));
    setFace(macS, { mouth: "o", eyes: "wide" });
    rim.position.set(LH.x + 12.5, LHY + 2.5, LH.z + 4.5); rim.intensity = 6; rim.distance = 12; rim.color.set(0xffc878);
    const f = flashes(u, [d * .5]); lightning(f, 33, [LH.x - 300, LH.z + 220]);
    setCam([x - 4.6, LHY + 1.9, z + 1.6], [x + 6, LHY + 1.3, z - .6], 40, t, .18);
    rain(t, camera.position, 1, 12);
  },
  end(u, d, t) {
    look("night"); moonG.visible = true;
    glassM.emissiveIntensity = 2.4; lampL.intensity = 40; beamMat.uniforms.uOn.value = 1; winM.emissiveIntensity = 1.2;
    beamG.position.set(LH.x - 5, LHY + 20.9, LH.z); beamG.rotation.y = t * .9;
    const tg = [LH.x - 4, 74, LH.z];
    dolly([orbit(tg, 200, 30, 2), tg, 34], [orbit(tg, 180, 40, 3), [LH.x - 4, 76, LH.z], 34], u, d, t, .25);
    moonG.position.copy(camera.position).add(V.set(-120, 210, -260)); moonG.lookAt(camera.position); moonG.scale.setScalar(14);
  },
};

// ---------------------------------------------------------------- canvas textures (built after the fonts load)
function TEXTURES(T) {
  T.clock = pix(512, 512, (g, w, h) => {
    g.fillStyle = "#efe6cf"; g.fillRect(0, 0, w, h); g.strokeStyle = "#2a2218"; g.lineWidth = 10; g.beginPath(); g.arc(w / 2, h / 2, w / 2 - 14, 0, Math.PI * 2); g.stroke();
    g.fillStyle = "#2a2218"; g.font = "64px ISerif, serif"; g.textAlign = "center"; g.textBaseline = "middle";
    const R = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"];
    R.forEach((s, i) => { const a = i / 12 * Math.PI * 2 - Math.PI / 2; g.fillText(s, w / 2 + Math.cos(a) * 180, h / 2 + Math.sin(a) * 180 + 4); });
    for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2; g.lineWidth = i % 5 ? 2 : 5; g.beginPath(); g.moveTo(w / 2 + Math.cos(a) * 226, h / 2 + Math.sin(a) * 226); g.lineTo(w / 2 + Math.cos(a) * (i % 5 ? 216 : 208), h / 2 + Math.sin(a) * (i % 5 ? 216 : 208)); g.stroke(); }
  });
  T.log = pix(1024, 690, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, "#d9cba6"); gr.addColorStop(.48, "#efe4c6"); gr.addColorStop(.5, "#b9aa86"); gr.addColorStop(.52, "#efe4c6"); gr.addColorStop(1, "#d6c7a0");
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = "rgba(90,110,140,.35)"; g.lineWidth = 2; for (let y = 70; y < h - 20; y += 44) { g.beginPath(); g.moveTo(20, y); g.lineTo(w - 20, y); g.stroke(); }
    g.fillStyle = "#3a2414"; g.strokeStyle = "#3a2414"; g.font = "38px ISerif, serif"; g.textBaseline = "alphabetic";
    const scrib = (x, y, len, s) => { g.lineWidth = 2.2; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < len; k += 6) g.lineTo(x + k, y - 6 - Math.abs(Math.sin(k * .21 + s)) * 9 * (hash(k + s) > .2 ? 1 : 0)); g.stroke(); };
    for (let r = 0; r < 12; r++) { if (r === 0) { g.fillText("Dec. 12", 34, 62); continue; } scrib(34, 62 + r * 44, 380 + hash(r) * 60, r); }
    g.fillText("Dec. 15", 548, 62);
    for (let r = 1; r < 6; r++) scrib(548, 62 + r * 44, 360 + hash(r * 9) * 70, r * 3);
    g.font = "44px ISerif, serif"; g.fillText("Storm ended, sea calm.", 548, 62 + 7 * 44); g.fillText("God is over all.", 548, 62 + 8 * 44);
  });
}
