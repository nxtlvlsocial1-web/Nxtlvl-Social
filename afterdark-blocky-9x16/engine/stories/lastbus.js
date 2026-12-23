// ================================================================ BLOCK STORY 05: The Last Bus
// A night street runs along z (road x -4..4, sidewalks to ±7, houses beyond). The bus drives the right lane (x 2) toward -z.
// The bus is its own group (floor at local y 0): x -1.6..1.6, z -7..7, ceiling 3.3; the front (driver, sign, door) is at -z,
// the door on the right (+x). Five passengers sit on the side benches facing the aisle; I ride on the back bench.
// At the stop the bus halts beside my house (front wall at x 10); someone in my jacket stands in my bedroom window.

// ---------------------------------------------------------------- people
const ME_SP = { top: 0xd89a3a, hood: true, hoodC: 0xc88a2e, pants: 0x3a4a6a, shoe: 0xe8e8ee, skin: 0xe8b88e, hair: "short", hairC: 0x2a1a12, seed: 31 };
const ME = makeBlock(ME_SP), TWIN = makeBlock({ ...ME_SP, seed: 32 });
const DRV = makeBlock({ top: 0x9ab8d8, vest: 0x2a3a5a, pants: 0x2a3a5a, skin: 0xc89070, hat: 0x22304a, hair: "short", hairC: 0x2a2018, seed: 33 });
const PAS = [
  makeBlock({ top: 0x7a4a8a, coat: 0x6a3a7a, pants: 0x4a3a50, skin: 0xf0c8a8, hair: "bun", hairC: 0xc8c8cc, seed: 34 }),
  makeBlock({ top: 0xf0f0f0, coat: 0x3a3e48, pants: 0x30343c, skin: 0xd8a880, hair: "short", hairC: 0x1a1a1a, seed: 35 }),
  makeBlock({ top: 0x2a9a8a, hood: true, pants: 0x2a2a3a, skin: 0xf2d0b0, hair: "long", hairC: 0x6a3a1a, seed: 36 }),
  makeBlock({ top: 0x8a6a4a, coat: 0x6a4a2e, pants: 0x3a3a3a, skin: 0x9a6a4a, hat: 0x3a3a3a, hair: "short", hairC: 0x1a1210, seed: 37 }),
  makeBlock({ top: 0x9ac0e0, pants: 0x6a8aa8, skin: 0xf0c49a, hair: "long", hairC: 0x2a1a10, seed: 38 }),
];
const SEATS = [[-1.27, -2.6, 1], [1.27, -1.3, -1], [-1.27, .9, 1], [1.27, 2.0, -1], [-1.27, 3.5, 1]];   // x, z, side (1 faces +x)
const INBUS = [ME, DRV, ...PAS];

// ---------------------------------------------------------------- textures
const asphT = pix(256, 256, (g, w, h) => { g.fillStyle = "#2a2c30"; g.fillRect(0, 0, w, h); for (let k = 0; k < 900; k++) { g.fillStyle = hash(k) > .5 ? "rgba(255,255,255,.05)" : "rgba(0,0,0,.12)"; g.fillRect(hash(k * 3) * w, hash(k * 7) * h, 2, 2); } });
const walkT = checkTex("#7a7a78", "#727270", 4);
const busFloorT = pix(256, 256, (g, w, h) => { g.fillStyle = "#4a4e56"; g.fillRect(0, 0, w, h); g.fillStyle = "#3e424a"; for (let x = 0; x < w; x += 16) for (let y = (x / 16 % 2) * 8; y < h; y += 16) g.fillRect(x + 4, y + 4, 6, 6); });
const seatT = pix(128, 128, (g, w, h) => { g.fillStyle = "#2a4a8a"; g.fillRect(0, 0, w, h); for (let k = 0; k < 70; k++) { g.fillStyle = ["#e8b84a", "#d84a4a", "#4ab8d8"][k % 3]; g.fillRect(hash(k) * w, hash(k * 5) * h, 7, 3); } });
const poolT = pix(128, 128, (g, w, h) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, "rgba(255,180,100,.5)"); gr.addColorStop(1, "rgba(255,180,100,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
const signAM = new THREE.MeshBasicMaterial({ color: 0xffffff }), signBM = new THREE.MeshBasicMaterial({ color: 0xffffff }), signOM = new THREE.MeshBasicMaterial({ color: 0xffffff });
LATE.push([signAM, "signA"], [signBM, "signB"], [signOM, "signO"]);

// ---------------------------------------------------------------- the street
const ST = grp(WORLD);
plane(8, 420, pm(0xffffff, { map: rep(asphT, 4, 210), roughness: .9 }), 0, 0, -110, -Math.PI / 2, 0, ST);
for (const s of [-1, 1]) {
  bx(3, .2, 420, pm(0xffffff, { map: rep(walkT, 2, 280), roughness: .9 }), s * 5.5, .1, -110, ST, false);
  plane(40, 420, pm(0x1c261c, { roughness: 1 }), s * 27, .01, -110, -Math.PI / 2, 0, ST);
}
for (let z = 98; z > -320; z -= 5) bx(.12, .012, 2.4, 0xd8b84a, 0, .006, z, ST, false);
const poolM = new THREE.MeshBasicMaterial({ map: poolT, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
const LAMPS = [];
for (let k = 0; k < 28; k++) {
  const z = 92 - k * 15, s = k % 2 ? 1 : -1, x = s * 6.4, g = grp(ST, x, 0, z);
  cyl(.08, .11, 5.6, pm(0x3a3a40), 0, 2.8, 0, 8, g); bx(1.3, .08, .08, 0x3a3a40, -s * .6, 5.55, 0, g);
  const hd = new THREE.Mesh(rbg(.5, .12, .28, .04), em(0xffc070, 2.6)); hd.position.set(-s * 1.15, 5.48, 0); g.add(hd);
  const p = plane(7, 7, poolM, -s * 1.6, .03, 0, -Math.PI / 2, 0, g); p.castShadow = false; p.receiveShadow = false;
  LAMPS.push([x - s * 1.15, 5.3, z]);
}
const HZ = -100;                  // the bus's z when it stops
const DOORZ = -5.8;               // the door, in bus coordinates
const HC = HZ + DOORZ;            // my house is centred on the open door
function houseB(x, z, s, c, roofC, lit) {    // a two-storey house whose front faces the road
  const g = grp(ST, x, 0, z, s > 0 ? -Math.PI / 2 : Math.PI / 2);
  rb(8, 6.8, 6, .08, c, 0, 3.4, -3, g);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(5.9, 2.8, 4), pm(roofC, { flatShading: true })); roof.rotation.y = Math.PI / 4; roof.scale.set(1, 1, .78); roof.position.set(0, 8.2, -3); roof.castShadow = true; g.add(roof);
  [[-2.2, 1.7], [2.2, 1.7], [-2.2, 5.0], [2.2, 5.0]].forEach(([wx, wy], i) => {
    const on = lit && hash(x * 3 + z + i) > .55;
    const m = new THREE.Mesh(GEO.win ??= new THREE.PlaneGeometry(1.4, 1.5), on ? em(0xffb860, 1.4) : pm(0x141a26, { roughness: .2 })); m.position.set(wx, wy, .02); g.add(m);
    bx(1.6, .12, .12, 0xeae6dc, wx, wy - .8, .06, g, false);
  });
  bx(1.1, 2.1, .1, 0x5a3a2a, 0, 1.05, .04, g, false);
  return g;
}
const HCOL = [[0x8aa0b8, 0x4a3a3a], [0xc8b090, 0x3a3a4a], [0xa8b8a0, 0x5a3a30], [0xd0c8c0, 0x3a4048], [0xb08a7a, 0x3a3030]];
for (let k = 0; k < 24; k++) for (const s of [-1, 1]) {
  const z = 90 - k * 16 + (s > 0 ? 0 : 8);
  if (s > 0 && Math.abs(z - HC) < 12) continue;
  const [c, r] = HCOL[(k * 2 + (s > 0 ? 1 : 0)) % 5]; houseB(s * 10.5, z, s, c, r, true);
}
// my house: built from planes, so its upstairs window opens into a lit bedroom
const HOME = grp(ST, 10, 0, HC);
{ const wc = pm(0xd8cfc0), W0 = 1.2, W1 = 2.8, Y0 = 4.0, Y1 = 5.9;   // window opening z W0..W1 (house coords), y Y0..Y1
  plane(5.2, 6.8, wc, 0, 3.4, -1.4, 0, -Math.PI / 2, HOME);           // z -4..1.2
  plane(1.2, 6.8, wc, 0, 3.4, 3.4, 0, -Math.PI / 2, HOME);            // z 2.8..4
  plane(1.6, Y0, wc, 0, Y0 / 2, 2.0, 0, -Math.PI / 2, HOME); plane(1.6, 6.8 - Y1, wc, 0, (Y1 + 6.8) / 2, 2.0, 0, -Math.PI / 2, HOME);
  rb(.1, 6.8, 8, .02, wc, 6, 3.4, 0, HOME); rb(6, 6.8, .1, .02, wc, 3, 3.4, -4, HOME); rb(6, 6.8, .1, .02, wc, 3, 3.4, 4, HOME);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(5.9, 2.8, 4), pm(0x3a3440, { flatShading: true })); roof.rotation.y = Math.PI / 4; roof.scale.set(.78, 1, 1); roof.position.set(3, 8.2, 0); HOME.add(roof);
  bx(.1, 2.1, 1.1, 0x2a4a6a, -.04, 1.05, -2.0, HOME, false); bx(.12, 1.5, 1.4, 0x141a26, -.03, 1.7, 1.0, HOME, false); bx(.12, 1.5, 1.4, 0x141a26, -.03, 1.7, -3.0, HOME, false);
  // the bedroom behind the window: floor, back wall, side walls, ceiling, a poster, a lamp glow
  const rw = pm(0xd8b888, { roughness: .9 });
  plane(2.6, 3.0, pm(0x8a6a4a), 1.3, Y0 - .6, 2.0, -Math.PI / 2, 0, HOME);
  plane(3.0, 3.4, rw, 2.6, 5.0, 2.0, 0, -Math.PI / 2, HOME);
  plane(2.6, 3.4, rw, 1.3, 5.0, .5, 0, 0, HOME); plane(2.6, 3.4, rw, 1.3, 5.0, 3.5, 0, Math.PI, HOME); plane(2.6, 3.0, pm(0xd8d0c0), 1.3, 6.6, 2.0, Math.PI / 2, 0, HOME);
  plane(.8, 1.0, pm(0xd84a4a), 2.58, 5.2, 2.6, 0, -Math.PI / 2, HOME);
  bx(.12, .12, 1.85, 0xf4f0e6, -.02, Y1 + .02, 2.0, HOME, false); bx(.3, .1, 1.95, 0xf4f0e6, -.08, Y0 - .03, 2.0, HOME, false);
  bx(.12, Y1 - Y0, .1, 0xf4f0e6, -.02, (Y0 + Y1) / 2, W0, HOME, false); bx(.12, Y1 - Y0, .1, 0xf4f0e6, -.02, (Y0 + Y1) / 2, W1, HOME, false);
  rb(.5, .3, .5, .04, 0x6a4a3a, 2.2, Y0 - .45, 3.0, HOME); const lb = lampB(HOME, 2.2, Y0 - .3, 3.0); }
const TWZ = HC + 2.0, TWX = 10.75;     // where the twin stands, at the window
// a picket fence and a path
for (let z = HC - 4; z <= HC + 4; z += .5) if (Math.abs(z - HC + 2) > .7) bx(.08, .9, .12, 0xeae6dc, 7.6, .45, z, ST, false);
bx(.08, .08, 8, 0xeae6dc, 7.6, .75, HC, ST, false); plane(2.2, 1.2, pm(0x9a9a98), 8.8, .015, HC - 2, -Math.PI / 2, 0, ST);

// ---------------------------------------------------------------- the bus
const BUS = grp(WORLD, 2, .45, 0);
const inWall = pm(0xd8dade), outWall = pm(0xf0eee6), band = pm(0x2a6ad0);
const glassM = new THREE.MeshBasicMaterial({ color: 0x9ab0d0, transparent: true, opacity: .07, side: DS, depthWrite: false });
plane(3.2, 14, pm(0xffffff, { map: rep(busFloorT, 2, 9), roughness: .8 }), 0, 0, 0, -Math.PI / 2, 0, BUS);
plane(3.2, 14, pm(0xe8e8ea), 0, 3.3, 0, Math.PI / 2, 0, BUS);
for (const s of [-1, 1]) {
  const segs = s > 0 ? [[-7, -6.6], [-5.0, 7]] : [[-7, 7]];
  for (const [a, b] of segs) {
    const L = b - a, zc = (a + b) / 2;
    plane(L, 1.35, inWall, s * 1.58, .675, zc, 0, -s * Math.PI / 2, BUS); plane(L, 1.45, outWall, s * 1.66, .6, zc, 0, s * Math.PI / 2, BUS);
    bx(.02, .22, L, band, s * 1.67, 1.0, zc, BUS, false);
    plane(L, 1.4, glassM, s * 1.6, 2.05, zc, 0, s * Math.PI / 2, BUS);
  }
  plane(14, .55, inWall, s * 1.58, 3.025, 0, 0, -s * Math.PI / 2, BUS); plane(14, .6, outWall, s * 1.66, 3.05, 0, 0, s * Math.PI / 2, BUS);
  for (let z = -6; z <= 6; z += 2) if (!(s > 0 && z === -6)) bx(.12, 1.4, .18, 0xb8bcc4, s * 1.62, 2.05, z, BUS);
  cyl(.55, .55, .3, pm(0x1a1a1e), s * 1.5, -.05, -4.6, 16, BUS).rotation.z = Math.PI / 2; cyl(.55, .55, .3, pm(0x1a1a1e), s * 1.5, -.05, 4.4, 16, BUS).rotation.z = Math.PI / 2;
}
bx(.1, 2.8, .14, 0xb8bcc4, 1.62, 1.4, -6.65, BUS); bx(.1, 2.8, .14, 0xb8bcc4, 1.62, 1.4, -4.95, BUS);
const DOORL = [grp(BUS, 1.6, 0, -6.2), grp(BUS, 1.6, 0, -5.4)];
DOORL.forEach((g) => { bx(.06, 2.75, .78, 0xb8bcc4, 0, 1.38, 0, g); const gl = plane(.6, 1.6, new THREE.MeshBasicMaterial({ color: 0x223044, transparent: true, opacity: .35, side: DS, depthWrite: false }), .04, 1.9, 0, 0, Math.PI / 2, g); gl.castShadow = false; });
bx(3.3, .15, 14.3, outWall, 0, 3.4, 0, BUS); bx(3.3, .55, 14.3, 0x2a2a30, 0, -.22, 0, BUS);
// front: the dash, the windshield, the driver's seat and wheel, the next-stop sign, a mirror; back: the rear bench and window
plane(3.2, 1.2, inWall, 0, .6, -6.98, 0, 0, BUS); plane(3.3, 1.3, outWall, 0, .55, -7.06, 0, Math.PI, BUS);
plane(3.2, 1.9, glassM, 0, 2.15, -7.0, 0, 0, BUS); plane(3.2, .2, inWall, 0, 3.2, -6.98, 0, 0, BUS);
const OSIGN = plane(2.2, .32, signOM, 0, 3.15, -7.08, 0, Math.PI, BUS); OSIGN.castShadow = false;
for (const s of [-1, 1]) { const h = new THREE.Mesh(rbg(.4, .22, .05, .04), em(0xfff4d0, 2.2)); h.position.set(s * 1.1, .55, -7.1); BUS.add(h); const r = new THREE.Mesh(rbg(.35, .2, .05, .04), em(0xff2a2a, 1.6)); r.position.set(s * 1.15, .6, 7.12); BUS.add(r); }
rb(1.6, 1.1, .5, .06, 0x2a2c32, -.6, .55, -6.6, BUS);
rb(.6, .12, .6, .04, 0x2a2c32, -.9, .78, -5.3, BUS); rb(.6, .8, .12, .04, 0x2a2c32, -.9, 1.2, -4.98, BUS);
{ const w = new THREE.Mesh(new THREE.TorusGeometry(.28, .035, 8, 24), pm(0x1a1a1e)); w.position.set(-.9, 1.55, -6.15); w.rotation.x = -1.0; BUS.add(w); }
rb(1.3, .38, .1, .03, 0x1a1a1e, 0, 2.98, -6.86, BUS);
const SIGN = plane(1.2, .3, signAM, 0, 2.98, -6.8, 0, 0, BUS); SIGN.castShadow = false;
rb(.7, .22, .06, .05, 0x5a5e66, -.55, 2.72, -6.86, BUS); plane(.62, .16, pm(0xb8c4d0, { metalness: .8, roughness: .1 }), -.55, 2.72, -6.825, 0, 0, BUS);
plane(3.2, 1.5, inWall, 0, .75, 6.98, 0, Math.PI, BUS); plane(3.3, 1.6, outWall, 0, .7, 7.06, 0, 0, BUS); plane(3.2, 1.3, glassM, 0, 2.15, 7.0, 0, Math.PI, BUS);
plane(3.2, .5, inWall, 0, 3.05, 6.98, 0, Math.PI, BUS);
// benches, poles, stop buttons, ceiling lights
const seatM = pm(0xffffff, { map: rep(seatT, 4, 1), roughness: .85 });
for (const s of [-1, 1]) { bx(.62, .14, 8.6, seatM, s * 1.27, .73, .4, BUS); bx(.5, .66, 8.4, 0x3a3e46, s * 1.3, .33, .4, BUS); bx(.12, .8, 8.6, seatM, s * 1.52, 1.22, .4, BUS); }
bx(3.2, .14, .62, seatM, 0, .73, 6.4, BUS); bx(3.0, .66, .5, 0x3a3e46, 0, .33, 6.45, BUS); bx(3.2, .8, .12, seatM, 0, 1.22, 6.88, BUS);
const poleM = pm(0xe8c030, { roughness: .3, metalness: .3 });
const BTN = [];
for (const s of [-1, 1]) for (const z of [-3.9, -.4, 2.8, 5.5]) {
  cyl(.045, .045, 3.3, poleM, s * .78, 1.65, z, 8, BUS);
  const b = new THREE.Mesh(rbg(.1, .14, .08, .03), em(0xc01818, .25)); b.position.set(s * .72, 1.7, z); b.rotation.y = -s * Math.PI / 2; BUS.add(b); BTN.push(b);
}
for (const s of [-1, 1]) { const r = cyl(.04, .04, 12, poleM, s * .78, 2.95, -.4, 8, BUS); r.rotation.x = Math.PI / 2; }
const LSTRIP = [-1, 1].map((s) => { const m = new THREE.Mesh(rbg(.22, .05, 12, .02), em(0xe8f4ff, 1.4)); m.position.set(s * .95, 3.27, 0); BUS.add(m); return m; });
const MYBTN = BTN[7];               // the button on the pole beside the back bench

// ---------------------------------------------------------------- looks, motion, lights
Object.assign(LOOKS, {
  bus: { fog: [0x0a0e18, 16, 70], sky: [0x02040c, 0x0c1630, 0x05070c], stars: .5, hemi: [0x8aa0d0, 0x1a1a22, .5], sun: [0x8ea8ff, .3, [.3, .8, -.4]], g: { uSat: .9, uCool: .1, uVig: .45, uGrain: .05, uCon: .08 }, bloom: .6, bth: .72 },
  street: { fog: [0x0c1424, 20, 110], sky: [0x02040c, 0x101c3a, 0x060810], stars: .8, hemi: [0x6a80b8, 0x10121a, .45], sun: [0x9ab0ff, .55, [-.4, .9, .3]], g: { uSat: .9, uCool: .12, uVig: .48, uGrain: .05, uCon: .08 }, bloom: .7, bth: .7 },
});
const cueS = (id) => (CUES.find((q) => q.id === id) || { s: 30 }).s;
const SPEED = 6;
function busZ(t) {                  // driving, easing into the stop, waiting, then pulling away
  const ts = cueS("doors"), ta = cueS("away") + .55;
  if (t < ts) { const dt = ts - t; return HZ + (dt < 2 ? SPEED * dt * dt / 4 : SPEED * (dt - 1)); }
  if (t < ta) return HZ;
  const dt = t - ta; return HZ - (dt < 3 ? 2.6 * dt * dt : 23.4 + 15.6 * (dt - 3));
}
let BV = 0;
function busSet(t) {
  BUS.position.z = busZ(t); BV = (busZ(t - .05) - BUS.position.z) / .05;
  BUS.position.y = .45 + Math.sin(t * 9.1) * .006 * Math.min(1, BV / 4) + Math.sin(t * 3.3) * .004 * Math.min(1, BV / 4);
  const z = BUS.position.z, L = LAMPS.map((p) => [Math.abs(p[2] - z), p]).sort((a, b) => a[0] - b[0]);
  pl(poolL[0], L[0][1][0], L[0][1][1], L[0][1][2], 5.5, 0xffb060, 13); pl(poolL[1], L[1][1][0], L[1][1][1], L[1][1][2], 4.0, 0xffb060, 12);
}
const bw = (x, y, z) => [BUS.position.x + x, BUS.position.y + y, BUS.position.z + z];
function bcam(p, tg, fov, t, sh = 0) { setCam(bw(...p), bw(...tg), fov, t, sh); }
function bdolly(A, B, u, d, t, sh = 0) { const k = sm(clamp(u / d)); bcam(mix3(A[0], B[0], k), mix3(A[1], B[1], k), lerp(A[2], B[2], k), t, sh); }
function cabin(t, k = 1) {          // the ceiling lights, with a buzz-flicker now and then
  const f = flick(t, 5, .45) * k;
  LSTRIP.forEach((m) => (m.material.emissiveIntensity = 1.0 * f));
  [-4.2, .2, 4.4].forEach((z, i) => { const p = bw(0, 2.55, z); pl(PL[i], p[0], p[1], p[2], 1.1 * f, 0xdcecff, 6.5); });
}
const headAt = (F) => { F.head.getWorldPosition(W3); return [W3.x, W3.y + .3 * F.sc, W3.z]; };
function riders(t, turn = 0) {      // the five, side by side on the benches, staring across the aisle; turn 0..1 looks back at me
  PAS.forEach((F, i) => {
    const [x, z, s] = SEATS[i], k = clamp(turn * 1.15 - i * .03);
    sitB(F, x, z, s * Math.PI / 2, .8, { hy: -s * 1.35 * sm(k), a: [[.55, .08], [.55, .08]] });
    F.torso.rotation.y = -s * .35 * sm(k);
    faceB(F, { e: "open", b: "n", m: "flat", noBlink: true });
  });
}
function driver(t, o = {}) {
  sitB(DRV, -.9, -5.3, Math.PI, .85, { hy: o.hy ?? 0, hp: o.hp ?? 0, a: [[1.05, .12], [1.05, .12]] });
  faceB(DRV, o.f ?? { e: "open", b: "n", m: "flat" });
}
function meSit(t, f, o = {}) { sitB(ME, .2, 6.35, Math.PI, .8, { hy: o.hy ?? 0, hp: o.hp ?? .05, a: [[.4, .1], [.4, .1]] }); faceB(ME, f); }

// ---------------------------------------------------------------- state between shots
function RESET() {
  baseReset();
  INBUS.forEach((F) => { BUS.add(F.base); showB(F, true); }); showB(TWIN, false);
  DOORL[0].position.z = -6.2; DOORL[1].position.z = -5.4; SIGN.material = signAM; MYBTN.material.emissiveIntensity = .25;
}

// ---------------------------------------------------------------- the shots
const SHOTS = {
  ride(u, d, t) {                    // 1:47 AM, the last bus: down the aisle from the front, everyone in their place
    look("bus"); busSet(t); cabin(t); riders(t); driver(t); meSit(t, { e: "open", b: "n", m: "flat" });
    bdolly([[.5, 2.6, -5.0], [0, 1.45, 5.5], 52], [[.45, 2.5, -4.3], [0, 1.45, 5.5], 50], u, d, t, .004);
  },
  stare(u, d, t) {                   // none of them moved, none of them blinked: past their faces
    look("bus"); busSet(t); cabin(t); riders(t); driver(t); meSit(t, { e: "open", b: "n", m: "flat" });
    const z = lerp(-2.9, 3.9, sm(clamp(u / d)));
    bcam([.7, 2.3, z], [-1.3, 2.22, z - .2], 50, t, .003);
  },
  sign(u, d, t) {                    // next stop: Willow Lane
    look("bus"); busSet(t); cabin(t); riders(t); driver(t);
    bdolly([[.15, 2.15, -3.6], [0, 2.98, -6.8], 40], [[.1, 2.3, -4.2], [0, 2.98, -6.8], 36], u, d, t, .003);
  },
  me(u, d, t) {                      // this bus doesn't go to Willow Lane
    look("bus"); busSet(t); cabin(t); riders(t); driver(t);
    meSit(t, { e: "open", b: "worry", m: "flat", look: u < d * .5 ? 0 : -1 }, { hy: u < d * .5 ? 0 : .35, hp: -.05 });
    const h = headAt(ME); faceLight(ME, 1.2, [0, .8, 1.4]);
    bdolly([[.05, 2.25, 2.9], [.2, 2.1, 6.3], 40], [[.05, 2.25, 3.3], [.2, 2.1, 6.3], 38], u, d, t, .003);
  },
  button(u, d, t) {                  // I pressed the stop button
    look("bus"); busSet(t); cabin(t); riders(t); driver(t);
    const r = ss(u, .2, .8);
    standB(ME, .3, 6.0, Math.PI - .5, t, { a: [[1.1 * r + .05, .25 * r + .06], [.06, .06]], hp: .1 });
    faceB(ME, { e: "open", b: "worry", m: "flat" });
    const on = u > .85; if (on) { MYBTN.material.emissiveIntensity = 2.2; SIGN.material = signBM; }
    faceLight(ME, 1.0, [0, .8, 1.3]);
    bdolly([[-.75, 2.15, 3.7], [.6, 1.75, 5.6], 44], [[-.6, 2.1, 4.0], [.6, 1.75, 5.6], 42], u, d, t, .003);
  },
  turn(u, d, t) {                    // every passenger turned and looked at me, all at once (my eyes)
    look("bus"); busSet(t); cabin(t, u > 1.0 && u < 1.25 ? .3 : 1); SIGN.material = signBM; MYBTN.material.emissiveIntensity = 2.2;
    showB(ME, false); riders(t, ss(u, .35, 1.25)); driver(t);
    bcam([.3, 2.35, 5.9], [0, 1.75, -3.0], 48, t, .002);
  },
  driver(u, d, t) {                  // the driver looked at me in his mirror: "Sit down. You already got off."
    look("bus"); busSet(t); cabin(t); SIGN.material = signBM; riders(t, 1);
    const talk = u > 2.0 && u < d - .2 && Math.sin(u * 16) > -.25;
    driver(t, { hy: .08, hp: -.06, f: { e: "open", b: "n", m: talk ? "talk" : "flat", look: u > .6 ? 1 : 0, noBlink: true } });
    const h = headAt(DRV); pl(PL[2], h[0] + .3, h[1] + .5, h[2] - 1.0, 1.2, 0xdcecff, 3);
    bdolly([[-.8, 2.2, -7.8], [-.9, 2.05, -5.3], 46], [[-.82, 2.18, -7.6], [-.9, 2.05, -5.3], 44], u, d, t, .002);
  },
  doors(u, d, t) {                   // the doors opened anyway: my street, my house
    look("street"); busSet(t); cabin(t); riders(t, 1); driver(t);
    const o = ss(u, .2, 1.2); DOORL[0].position.z = -6.2 - .45 * o; DOORL[1].position.z = -5.4 + .45 * o;
    pl(PL[2], TWX, 5.4, TWZ, 2.0, 0xffc070, 5);
    bdolly([[.5, 2.25, -5.8], [8, 4.2, -4.4], 52], [[1.15, 2.35, -5.8], [8, 4.3, -4.3], 48], u, d, t, .002);
  },
  window(u, d, t) {                  // my bedroom light was on; someone stood in my window, in my jacket
    look("street"); busSet(t); cabin(t); riders(t, 1); driver(t);
    showB(TWIN, true); standB(TWIN, TWX, TWZ, -Math.PI / 2, t, { y: 3.4, abs: true, hp: .12 });
    faceB(TWIN, { e: "open", b: "n", m: "smile", noBlink: true });
    pl(PL[2], TWX + .9, 5.6, TWZ + .6, 2.4, 0xffc070, 4.5); pl(PL[1], TWX - 1.6, 5.2, TWZ, 1.0, 0xffd8b0, 3);
    dolly([[5.2, 2.4, TWZ - 1.6], [TWX, 4.95, TWZ], 40], [[6.0, 3.0, TWZ - 1.1], [TWX, 4.95, TWZ], 36], u, d, t, .002);
  },
  wave(u, d, t) {                    // waving goodbye
    look("street"); busSet(t); cabin(t); riders(t, 1); driver(t);
    showB(TWIN, true); const w = Math.sin(t * 7);
    standB(TWIN, TWX, TWZ, -Math.PI / 2, t, { y: 3.4, abs: true, hp: .1, a: [[.05, .06], [2.75, .25 + .3 * w]] });
    faceB(TWIN, { e: "happy", b: "n", m: "grin" });
    pl(PL[2], TWX + .9, 5.6, TWZ + .6, 2.4, 0xffc070, 4.5); pl(PL[1], TWX - 1.4, 5.3, TWZ - .2, 1.2, 0xffd8b0, 3);
    dolly([[7.3, 4.0, TWZ - .75], [TWX, 5.05, TWZ], 42], [[7.6, 4.15, TWZ - .6], [TWX, 5.05, TWZ], 40], u, d, t, .002);
  },
  away(u, d, t) {                    // the doors closed and the bus kept going: from behind him, in my window
    look("street"); busSet(t); cabin(t); riders(t, 1); driver(t);
    showB(TWIN, true); const w = Math.sin(t * 7);
    standB(TWIN, TWX, TWZ, -Math.PI / 2, t, { y: 3.4, abs: true, hp: .05, a: [[.05, .06], [2.75, .25 + .3 * w]] });
    pl(PL[2], TWX + 1.2, 5.8, TWZ + .5, 2.0, 0xffc070, 4.5); pl(PL[1], TWX - 1.3, 5.3, TWZ - .3, 1.6, 0xffd8b0, 3.2);
    const o = 1 - ss(u, 0, .45); DOORL[0].position.z = -6.2 - .45 * o; DOORL[1].position.z = -5.4 + .45 * o;
    const k = sm(clamp(u / d)); setCam([lerp(-4.8, -4.2, k), 2.3, TWZ], [10, lerp(4.6, 4.9, k), TWZ], lerp(42, 38, k), t, .002);
  },
  end(u, d, t) {                     // where do you think it was taking me?
    look("bus"); busSet(t); cabin(t, .85); SIGN.material = signBM; riders(t, 1); driver(t);
    meSit(t, { e: "wide", b: "worry", m: "o", noBlink: true }, { hp: .05 });
    faceLight(ME, 1.2, [0, .8, 1.4]);
    bdolly([[0, 2.1, 2.6], [.2, 1.8, 6.3], 46], [[.05, 2.0, 4.2], [.2, 1.85, 6.3], 40], u, d, t, .003);
  },
};
function TEXTURES(T) {
  const led = (lines, col) => pix(512, 128, (g, w, h) => {
    g.fillStyle = "#050505"; g.fillRect(0, 0, w, h);
    g.fillStyle = col; g.shadowColor = col; g.shadowBlur = 14; g.textAlign = "center"; g.textBaseline = "middle";
    if (lines.length === 1) { g.font = "700 64px JBMono"; g.fillText(lines[0], w / 2, h / 2 + 2); }
    else { g.font = "700 34px JBMono"; g.fillText(lines[0], w / 2, 34); g.font = "700 50px JBMono"; g.fillText(lines[1], w / 2, 88); }
    g.shadowBlur = 0; g.fillStyle = "rgba(0,0,0,.55)"; for (let x = 0; x < w; x += 6) g.fillRect(x, 0, 2, h); for (let y = 0; y < h; y += 6) g.fillRect(0, y, w, 2);
  });
  T.signA = led(["NEXT STOP", "WILLOW LANE"], "#ffa21e");
  T.signB = led(["STOP REQUESTED"], "#ff3a2a");
  T.signO = led(["47  NIGHT"], "#ffa21e");
}
