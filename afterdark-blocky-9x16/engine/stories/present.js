// ================================================================ BLOCK STORY 04: The 13th Present
// A double-height living room at the origin (x -4..4, z -3.5..3.5, ceiling y 6). The stairs climb the west wall
// (x -4..-2.7) from z 2.6 (y 0) to z -1.0 (y 3.0); the landing (y 3.0) runs on to the back wall, and my bedroom door is
// in the west wall up there (z -2.6), facing the room. The tree stands at the back on the right (2.2, -2.0), the
// fireplace is in the east wall, a moonlit window in the back wall.
// Whatever was in the black box is never seen: only the box breathing, the paper torn open from inside and its prints.

// ---------------------------------------------------------------- people
const KID = makeBlock({ top: 0xc84a4a, stripe: 0xf4f0e6, pants: 0xc84a4a, shoe: 0xf2f2f6, skin: 0xf0c49a, hair: "short", hairC: 0x3a2618, seed: 21, scale: .86 });
const DAD = makeBlock({ top: 0x8aa8d0, coat: 0x7a4a34, pants: 0x4a5a7a, shoe: 0x5a4a3a, skin: 0xe8b890, hair: "short", hairC: 0x4a3020, seed: 23 });

// ---------------------------------------------------------------- textures
const woodT4 = pix(256, 256, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = ["#7a5236", "#724c32", "#84593a", "#7c5636"][i % 4]; g.fillRect(0, i * 32, w, 32); g.fillStyle = "rgba(0,0,0,.22)"; g.fillRect(0, i * 32 + 30, w, 2); g.fillRect(((i * 97) % 200) + 20, i * 32, 2, 32); } });
const wallT4 = pix(256, 256, (g, w, h) => { g.fillStyle = "#d8c8a8"; g.fillRect(0, 0, w, h); g.fillStyle = "#cdbc9a"; for (let x = 0; x < w; x += 32) g.fillRect(x, 0, 14, h); g.fillStyle = "#bfae8c"; for (let x = 16; x < w; x += 32) for (let y = 12; y < h; y += 44) { g.beginPath(); g.moveTo(x + 6, y - 5); g.lineTo(x + 11, y + 4); g.lineTo(x + 1, y + 4); g.fill(); } });
const rugT4 = pix(256, 256, (g, w, h) => { g.fillStyle = "#2e4a3a"; g.fillRect(0, 0, w, h); g.strokeStyle = "#d8b86a"; g.lineWidth = 8; g.strokeRect(14, 14, w - 28, h - 28); g.strokeStyle = "#7a2a2a"; g.lineWidth = 10; g.strokeRect(36, 36, w - 72, h - 72); g.fillStyle = "#d8b86a"; for (let k = 0; k < 4; k++) { g.beginPath(); g.arc(128, 128, 20 + k * 14, 0, 7); g.lineWidth = 3; g.strokeStyle = "#d8b86a"; g.stroke(); } });
// the black paper, torn: a jagged top edge
const tornT = pix(128, 128, (g, w, h) => { g.fillStyle = "#0e0e12"; g.beginPath(); g.moveTo(0, h); g.lineTo(0, 30); for (let x = 0; x <= w; x += 8) g.lineTo(x, 18 + hash(x * .37) * 46); g.lineTo(w, h); g.closePath(); g.fill(); g.strokeStyle = "rgba(200,205,215,.35)"; g.lineWidth = 2; g.beginPath(); g.moveTo(0, 96); g.lineTo(w, 92); g.stroke(); });
const tagM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8 }); LATE.push([tagM, "tag"]);

// ---------------------------------------------------------------- the room
const LR = grp(WORLD);
const wood4 = pm(0xffffff, { map: rep(woodT4, 2, 2), roughness: .6 });
const wallM4 = pm(0xffffff, { map: rep(wallT4, 3, 2), roughness: .85 });
plane(8, 7, pm(0xffffff, { map: rep(woodT4, 4, 4), roughness: .55 }), 0, 0, 0, -Math.PI / 2, 0, LR);
plane(3.6, 2.6, pm(0xffffff, { map: rugT4, roughness: .95 }), .9, .005, .2, -Math.PI / 2, 0, LR);
plane(8, 7, pm(0xd8d0c0), 0, 6, 0, Math.PI / 2, 0, LR);
plane(8, 6, wallM4, 0, 3, -3.5, 0, 0, LR); plane(7, 6, wallM4, 4, 3, 0, 0, -Math.PI / 2, LR); plane(8, 6, wallM4, 0, 3, 3.5, 0, Math.PI, LR);
// the west wall, with the bedroom doorway up on the landing (z -3.35..-1.85, y 3..5.7)
plane(7, 3, wallM4, -4, 1.5, 0, 0, Math.PI / 2, LR); plane(5.35, 3, wallM4, -4, 4.5, .825, 0, Math.PI / 2, LR);
plane(.15, 3, wallM4, -4, 4.5, -3.425, 0, Math.PI / 2, LR); plane(1.5, .3, wallM4, -4, 5.85, -2.6, 0, Math.PI / 2, LR);
bx(.7, 2.8, 1.6, new THREE.MeshBasicMaterial({ color: 0x030305 }), -4.4, 4.4, -2.6, LR, false);   // my room, dark
const BRDOOR = doorB(LR, -3.97, 3.0, -2.6, Math.PI / 2, 0xf4f0e6, { panel: 0xeae4d6 });
// baseboards and a picture rail
bx(8, .14, .04, 0xf1ece0, 0, .07, -3.47, LR, false); bx(.04, .14, 7, 0xf1ece0, 3.97, .07, 0, LR, false);
// the stairs, a runner, balusters and the handrail
const NST4 = 12, RISE4 = .25, RUN4 = .3, SZ0 = 2.6;
for (let i = 0; i < NST4; i++) {
  const hh = (i + 1) * RISE4, z = SZ0 - (i + .5) * RUN4;
  bx(1.3, hh, RUN4, wood4, -3.35, hh / 2, z, LR);
  bx(.8, .02, RUN4 + .005, 0x7a2a2a, -3.35, hh + .01, z, LR, false);
  bx(.05, .9, .05, 0xf1ece0, -2.75, hh + .45, z, LR);
}
{ const L = Math.hypot(3.6, 3.0), r = bx(.09, .09, L, 0x6a4026, -2.75, 1.5 + .9, SZ0 - 1.8, LR); r.rotation.x = Math.atan2(3.0, 3.6); }
bx(.16, 1.15, .16, 0x6a4026, -2.75, .57, SZ0 + .05, LR);
// the landing, its railing
bx(2.0, .25, 2.5, wood4, -3.0, 2.875, -2.25, LR); bx(2.0, .25, .04, 0xf1ece0, -3.0, 2.875, -1.0, LR, false);
bx(.09, .09, 2.5, 0x6a4026, -2.0, 3.9, -2.25, LR); for (let z = -1.1; z > -3.45; z -= .3) bx(.05, .9, .05, 0xf1ece0, -2.0, 3.45, z, LR);
bx(.75, .09, .09, 0x6a4026, -2.37, 3.9, -1.0, LR); bx(.14, 1.0, .14, 0x6a4026, -2.0, 3.5, -1.0, LR);
bx(.8, .02, 2.4, 0x7a2a2a, -3.35, 3.01, -2.25, LR, false);
// the window in the back wall, a side table with a lamp (off), the fireplace on the east wall
windowB(LR, -1.0, 2.3, -3.44, 0, 1.5, 1.5);
rb(.6, .6, .5, .04, 0x6a4026, -2.0, .3, -3.0, LR); const LAMP4 = lampB(LR, -2.0, .6, -3.0); LAMP4.userData.shade.material.emissiveIntensity = 0;
const FIRE = grp(LR, 3.75, 0, .9);
rb(.5, 1.3, 1.9, .04, 0xa89a88, 0, .65, 0, FIRE); rb(.7, .12, 2.2, .03, 0x6a4026, -.05, 1.36, 0, FIRE);
bx(.06, .7, 1.0, 0x141012, -.26, .45, 0, FIRE, false);
const EMB = new THREE.Mesh(rbg(.3, .12, .7, .05), em(0xff5a1e, 1.6)); EMB.position.set(-.18, .16, 0); FIRE.add(EMB);
[[-.55, 0xd03a3a], [0, 0x2f8a4a], [.55, 0xf4f0e6]].forEach(([z, c]) => { rb(.12, .42, .24, .04, c, -.36, 1.08, z, FIRE); rb(.12, .14, .3, .04, c, -.36, .9, z + .06, FIRE); rb(.13, .08, .26, .03, 0xf4f0e6, -.36, 1.28, z, FIRE, false); });

// ---------------------------------------------------------------- the tree, its lights, the presents
const TREE = grp(LR, 2.2, 0, -2.0);
cyl(.34, .4, .34, pm(0xa83a3a), 0, .17, 0, 12, TREE); cyl(.11, .11, .5, pm(0x5a3a22), 0, .55, 0, 8, TREE);
const TIERS = [[1.35, 1.5, .65], [1.1, 1.35, 1.45], [.85, 1.15, 2.15], [.58, .95, 2.75]];
const needle = pm(0x1f5a34, { roughness: .9, flatShading: true });
TIERS.forEach(([r, h, y]) => { const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 9), needle); c.position.y = y + h / 2; c.castShadow = true; TREE.add(c); });
const STAR = new THREE.Mesh(new THREE.OctahedronGeometry(.17), em(0xffd27a, 2.4)); STAR.position.y = 3.82; STAR.scale.set(1, 1.3, .5); TREE.add(STAR);
const LCOL = [0xff4a4a, 0xffc040, 0x40d070, 0x4a9aff, 0xfff0d0];
const BULBS = [];
TIERS.forEach(([r, h, y], ti) => { const n = 13 - ti * 2; for (let i = 0; i < n; i++) {
  const a = i / n * Math.PI * 2 + ti * .7, f = .25 + .5 * hash(i * 3 + ti * 11), rr = r * (1 - f) + .03;
  const m = new THREE.Mesh(GEO.ico1 ??= new THREE.IcosahedronGeometry(1, 1), em(LCOL[(i + ti) % 5], 2.2)); m.scale.setScalar(.045);
  m.position.set(Math.cos(a) * rr, y + f * h, Math.sin(a) * rr); TREE.add(m); BULBS.push(m);
} });
function twinkle(t, k = 1) { BULBS.forEach((b, i) => (b.material.emissiveIntensity = k * (1.4 + 1.2 * (Math.sin(t * (1.3 + hash(i) * 1.8) + i * 2.1) * .5 + .5)))); STAR.material.emissiveIntensity = 2.4 * k; }
function boxB(parent, x, z, w, h, d, c, rc, ry = 0) {     // a wrapped present with a ribbon cross and a bow
  const g = grp(parent, x, 0, z, ry);
  rb(w, h, d, .03, c, 0, h / 2, 0, g);
  bx(w + .012, h + .012, .06, rc, 0, h / 2, 0, g, false); bx(.06, h + .012, d + .012, rc, 0, h / 2, 0, g, false);
  for (const s of [-1, 1]) { const b = rb(.13, .08, .06, .03, rc, s * .06, h + .04, 0, g); b.rotation.z = s * .5; }
  return g;
}
const PRESENTS = [
  [1.15, -1.35, .55, .40, .50, 0xd03a3a, 0xf2d27a], [1.65, -.85, .40, .32, .40, 0x2f8a4a, 0xf4f0e6], [2.85, -.95, .55, .45, .45, 0x3a6ad0, 0xf2d27a],
  [3.3, -1.5, .45, .60, .45, 0xe0b040, 0xd03a3a], [3.45, -2.2, .50, .35, .50, 0xd03a3a, 0x2f8a4a], [.95, -2.05, .40, .50, .40, 0xa040c0, 0xf4f0e6],
  [1.6, -2.6, .50, .40, .45, 0x3a6ad0, 0xf4f0e6], [2.9, -2.75, .50, .45, .50, 0x2f8a4a, 0xf2d27a], [1.7, -1.55, .35, .28, .35, 0xf4f0e6, 0xd03a3a],
  [2.75, -.45, .35, .26, .30, 0xe0b040, 0x3a6ad0], [1.25, -.6, .30, .24, .30, 0xd03a3a, 0xf4f0e6], [3.45, -.85, .35, .30, .35, 0x2f8a4a, 0xf4f0e6],
].map(([x, z, w, h, d, c, rc], i) => boxB(LR, x, z, w, h, d, c, rc, (hash(i * 5) - .5) * .5));
// the thirteenth: black paper, a silver ribbon, a tag on a string
const BLK_AT = [2.2, -.7];
const BLK = grp(LR, ...BLK_AT.slice(0, 1), 0, BLK_AT[1]);
const BLKIN = grp(BLK);
const blackM = pm(0x0c0c10, { roughness: .35, metalness: .2 });
rb(.55, .5, .55, .03, blackM, 0, .25, 0, BLKIN);
bx(.562, .512, .06, 0xc8ccd6, 0, .25, 0, BLKIN, false); bx(.06, .512, .562, 0xc8ccd6, 0, .25, 0, BLKIN, false);
for (const s of [-1, 1]) { const b = rb(.16, .1, .07, .035, 0xc8ccd6, s * .07, .55, 0, BLKIN); b.rotation.z = s * .5; }
const TAG = grp(BLKIN, .14, .42, .29); TAG.rotation.set(-.15, 0, -.25);
bx(.008, .12, .008, 0xe8e0c8, 0, .06, 0, TAG, false);
plane(.24, .16, tagM, 0, -.06, .005, 0, 0, TAG).castShadow = false;
// the torn paper behind the tree: four flaps bent outward, as if pushed open from inside, and bits of ribbon
const PAPER = grp(LR, 3.55, 0, -3.05); PAPER.visible = false;
{ const pm2 = new THREE.MeshStandardMaterial({ map: tornT, color: 0xb8bcc8, transparent: true, alphaTest: .5, side: DS, roughness: .28, metalness: .3 });
  plane(.5, .5, pm(0x0c0c10, { roughness: .4 }), 0, .004, 0, -Math.PI / 2, 0, PAPER);
  for (let k = 0; k < 4; k++) { const hg = grp(PAPER, 0, 0, 0, k * Math.PI / 2), fl = grp(hg, 0, .01, .25); fl.rotation.x = .55 + hash(k) * .35; plane(.5, .46, pm2, 0, .23, 0, 0, 0, fl); }
  for (const [x, z, r] of [[.45, .25, .4], [-.35, .5, 1.2], [.1, -.5, 2.0]]) { const s = bx(.4, .01, .05, 0xc8ccd6, x, .006, z, PAPER, false); s.rotation.y = r; } }
// tiny wet footprints from the paper round the tree, across the room, up the stairs and along the landing to my door
const PRINT_M = new THREE.MeshStandardMaterial({ color: 0x1c2a34, emissive: 0x0a141a, roughness: .12, metalness: 0, transparent: true, opacity: .9, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
const printT = pix(64, 96, (g, w, h) => { g.fillStyle = "#fff"; g.beginPath(); g.ellipse(32, 60, 17, 28, 0, 0, 7); g.fill(); for (let k = 0; k < 4; k++) { g.beginPath(); g.arc(14 + k * 12, 20 - (k === 0 ? 0 : 3), 6 - k * .6, 0, 7); g.fill(); } });
PRINT_M.alphaMap = printT; PRINT_M.alphaTest = .3;
const PRINTS = grp(LR); PRINTS.visible = false;
{ const step = (x, y, z, ry, s) => { const p = plane(.11, .17, PRINT_M, x, y + .032, z, -Math.PI / 2, 0, PRINTS); p.rotation.order = "YXZ"; p.rotation.set(-Math.PI / 2, ry, 0); p.scale.x = s; p.castShadow = false; };
  const path = [[3.6, -2.75], [3.75, -1.0], [3.0, .3], [-2.2, 2.95], [-3.35, 2.95]];
  let side = 1;
  for (let i = 0; i < path.length - 1; i++) {
    const [ax, az] = path[i], [bx2, bz] = path[i + 1], L = Math.hypot(bx2 - ax, bz - az), ry = Math.atan2(bx2 - ax, bz - az), n = Math.floor(L / .24);
    for (let j = 0; j < n; j++) { const f = j / n, x = lerp(ax, bx2, f) + Math.cos(ry) * .05 * side, z = lerp(az, bz, f) - Math.sin(ry) * .05 * side; step(x, 0, z, ry + Math.PI, side); side = -side; }
  }
  for (let i = 0; i < NST4; i++) { step(-3.35 + .06 * side, (i + 1) * RISE4, SZ0 - (i + .55) * RUN4, Math.PI, side); side = -side; }
  for (let j = 0; j < 6; j++) { const z = -1.15 - j * .25; step(-3.35 - j * .07 + .05 * side, 3.0, z, Math.PI + .25, side); side = -side; }
}

// ---------------------------------------------------------------- looks and lights
Object.assign(LOOKS, {
  tree: { fog: [0x07080e, 10, 30], sky: null, hemi: [0x5a6aa8, 0x0c0e16, .38], sun: [0x8ea8ff, .3, [-.3, .8, .6]], g: { uSat: .98, uCool: .06, uVig: .5, uGrain: .05, uCon: .08 }, bloom: .75, bth: .7 },
  dark: { fog: [0x050609, 8, 24], sky: null, hemi: [0x4a5890, 0x08080c, .3], sun: [0x8ea8ff, .2, [-.3, .8, .6]], g: { uSat: .9, uCool: .1, uVig: .58, uGrain: .06, uCon: .1 }, bloom: .7, bth: .7 },
});
function treeGlow(t, k = 1) {
  twinkle(t, k);
  const w = .9 + .1 * Math.sin(t * 2.3);
  pl(poolL[0], 2.2, 1.5, -.75, 3.6 * k * w, 0xffb060, 7);
  pl(poolL[1], 1.25, 1.1, -1.4, 1.5 * k, 0xff5a5a, 4);
  pl(poolL[2], 3.1, 1.9, -1.2, 1.5 * k, 0x5a90ff, 4);
}
function fireGlow(t, k = 1) { const f = .8 + .2 * Math.sin(t * 7.1) * Math.sin(t * 3.3 + 1); EMB.material.emissiveIntensity = 1.6 * f * k; pl(PL[2], 3.3, .6, .9, 1.6 * f * k, 0xff7a3a, 4.5); }
function moon4(k = 1) { pl(PL[1], -1.0, 2.4, -2.6, 1.3 * k, 0x8ea8ff, 5); }
const headAt = (F) => { F.head.getWorldPosition(W3); return [W3.x, W3.y + .3 * F.sc, W3.z]; };
function sitFloor(F, x, z, ry, t, o = {}) {        // sitting on the floor, legs out in front
  const br = Math.sin(t * 2.1 + F.seed) * .5 + .5;
  applyB(F, poseB({ x, z, ry, y: .2 - LEG * F.sc, abs: true, lean: o.lean ?? .05, hy: o.hy ?? 0, hp: o.hp ?? 0, a: o.a ?? [[.25, .12], [.25, .12]], l: [Math.PI / 2, Math.PI / 2] }));
  F.body.position.y = br * .01;
}

// ---------------------------------------------------------------- state between shots
function RESET() {
  baseReset();
  GY = (x, z) => (x < -2.0 && z <= -1.0 ? 3.0 : x < -2.7 && z < SZ0 ? clamp((SZ0 - z) / 3.6) * 3.0 : 0);
  swing(BRDOOR, .08); BLK.visible = true; BLK.scale.setScalar(1); BLKIN.scale.set(1, 1, 1); PAPER.visible = false; PRINTS.visible = false;
  LAMP4.userData.shade.material.emissiveIntensity = 0;
}

// ---------------------------------------------------------------- the shots
const SHOTS = {
  sneak(u, d, t) {                   // 2:58 AM, creeping down the stairs toward the camera, lit by the tree
    look("tree"); treeGlow(t); fireGlow(t); moon4();
    showB(KID, true);
    const k = ss(u, 0, d * .8); walkTo(KID, [[-3.35, -.4], [-3.35, 2.0]], k, t, { amp: .22, hp: .1, hy: .35 + .3 * ss(u, d * .8, d * .95) });
    faceB(KID, { e: "open", b: "up", m: "o", look: .6 });
    const h = headAt(KID);
    pl(PL[0], h[0] + 1.4, h[1] + .3, h[2] + 1.2, 1.5, 0xffb070, 4);
    setCam([lerp(-1.6, -1.3, k), lerp(h[1] + .2, 2.3, k), lerp(2.6, 3.2, k)], [h[0] + .1, h[1] - .35, h[2]], 46, t, .003);
  },
  count(u, d, t) {                   // ten, eleven, twelve, thirteen: over his shoulder, a finger counting
    look("tree"); treeGlow(t); fireGlow(t);
    showB(KID, true);
    const n = Math.min(3, Math.floor(u / .6)), bob = Math.sin(clamp(u / .6 - n) * Math.PI) * .12;
    sitFloor(KID, 1.85, .75, Math.PI + .15, t, { hp: .25, a: [[.2, .1], [1.2 + bob, .05]] });
    faceB(KID, { e: n >= 3 ? "wide" : "open", b: n >= 3 ? "worry" : "up", m: n >= 3 ? "o" : "flat" });
    pl(PL[0], 2.3, 1.2, .2, 1.1, 0xffd0a0, 3);
    dolly([[3.05, 2.55, 2.45], [2.05, .3, -1.1], 46], [[2.95, 2.4, 2.25], [2.1, .3, -1.1], 44], u, d, t, .003);
  },
  count2(u, d, t) {                  // mom said we only bought twelve
    look("tree"); treeGlow(t, 1.1); fireGlow(t);
    showB(KID, true); sitFloor(KID, 1.85, .75, Math.PI + .15, t, { hp: .12, hy: .1 * Math.sin(u * 2) });
    faceB(KID, { e: "wide", b: "worry", m: "flat", noBlink: true });
    const h = headAt(KID); pl(PL[0], h[0] + .5, h[1] + .4, h[2] - 1.6, .8, 0xffc890, 3);
    dolly([[h[0] + .3, h[1] + .05, h[2] - 2.6], [h[0], h[1] - .3, h[2]], 40], [[h[0] + .25, h[1] + .02, h[2] - 2.25], [h[0], h[1] - .28, h[2]], 38], u, d, t, .003);
  },
  tag(u, d, t) {                     // the thirteenth: black paper, a silver ribbon
    look("tree"); treeGlow(t);
    pl(PL[0], 2.5, 1.1, .3, 1.8, 0xffd0a0, 2.8);
    dolly([[2.05, .95, .75], [2.2, .28, -.7], 44], [[2.08, .85, .4], [2.2, .3, -.7], 42], u, d, t, .002);
  },
  tagcu(u, d, t) {                   // the tag: my name, in my handwriting
    look("tree"); treeGlow(t);
    TAG.updateMatrixWorld(true); const p = TAG.localToWorld(new THREE.Vector3(0, -.06, 0)).toArray();
    pl(PL[0], p[0] + .1, p[1] + .3, p[2] + .6, 1.2, 0xffd8b0, 2);
    dolly([[p[0] - .02, p[1] + .05, p[2] + .62], p, 40], [[p[0] - .01, p[1] + .03, p[2] + .46], p, 38], u, d, t, .0015);
  },
  breathe(u, d, t) {                 // then the box breathed: the box big in front, him behind it
    look("tree"); treeGlow(t, .95);
    const br = ss(u, .4, .9) * (Math.sin((u - .4) * 2.6 - Math.PI / 2) * .5 + .5);
    BLKIN.scale.set(1 + .06 * br, 1 + .1 * br, 1 + .06 * br);
    showB(KID, true); const back = ss(u, 1.2, 2.0);
    sitFloor(KID, 1.85, .75 + back * .4, Math.PI + .15, t, { lean: -.15 * back, hp: .1, a: [[.6 * back, .3], [.6 * back, .3]] });
    faceB(KID, back > .1 ? { e: "wide", b: "worry", m: "O", noBlink: true } : { e: "open", b: "worry", m: "o" });
    const h = headAt(KID); pl(PL[0], h[0] + .4, h[1] + .4, h[2] - 1.2, 1.0, 0xffc890, 3); pl(PL[1], 2.5, .9, -.2, .9, 0xffd0a0, 1.6);
    setCam([3.05, .95, -1.75], [1.95, .75, .6], 46, t, .002 + .006 * br);
  },
  run(u, d, t) {                     // I ran upstairs: from the landing, him racing up toward us
    look("tree"); treeGlow(t, .8); moon4();
    showB(KID, true); walkTo(KID, [[-3.35, 2.9], [-3.35, -.5]], .25 + .75 * clamp(u / d), t, { run: 1, amp: .5 });
    faceB(KID, { e: "wide", b: "worry", m: "O", noBlink: true });
    const h = headAt(KID); pl(PL[0], -2.7, h[1] + .9, h[2] - 1.3, 2.2, 0xffc890, 4.5);
    setCam([-3.0, 4.55, -2.15], [h[0], h[1] - .45, h[2]], 46, t, .012);
  },
  twelve(u, d, t) {                  // back down: only twelve presents, then the two of them staring
    look("tree"); treeGlow(t); fireGlow(t); BLK.visible = false;
    showB(KID, true); showB(DAD, true);
    if (u < 1.7) {
      const k = ss(u, 0, 1.7);
      walkTo(KID, [[.9, 3.1], [1.9, 1.6]], k, t, { amp: .25 }); walkTo(DAD, [[1.6, 3.3], [2.55, 1.85]], k, t, { amp: .3 });
      pl(PL[0], 2.2, 1.6, .4, 1.2, 0xffd0a0, 3);
      setCam([2.1, 1.5, 1.35], [2.2, .25, -.9], 46, t, .002);
    } else {
      standB(KID, 1.9, 1.6, face(1.9, 1.6, 2.2, -.7), t, { hp: .35 }); standB(DAD, 2.55, 1.85, face(2.55, 1.85, 2.2, -.7), t, { hp: .3 });
      faceB(KID, { e: "wide", b: "worry", m: "o" }); faceB(DAD, { e: "open", b: "up", m: "flat" });
      pl(PL[0], 2.2, .9, -.2, 1.3, 0xffc890, 3.5);
      dolly([[2.2, .7, -.45], [2.22, 1.55, 1.7], 56], [[2.2, .72, -.35], [2.22, 1.6, 1.7], 54], u - 1.7, d - 1.7, t, .002);
    }
  },
  dad(u, d, t) {                     // dad said I was dreaming: the middle of the room, the tree glowing behind
    look("tree"); treeGlow(t); fireGlow(t); BLK.visible = false;
    showB(KID, true); showB(DAD, true);
    const g = ss(u, 2.3, 2.8) * (1 - ss(u, 4.0, 4.6));
    standB(KID, -.35, .7, 2.05, t, { hp: -.08 });
    standB(DAD, .4, 1.05, -2.55, t, { hp: .22, a: [[.1, .05], [.9 * g + .05, .2 * g + .06]] });
    faceB(KID, { e: "open", b: "worry", m: "flat" });
    const talk = u > 2.3 && u < 4.4 && Math.sin(u * 15) > -.2;
    faceB(DAD, u < 1.4 ? { e: "closed", b: "n", m: "O" } : { e: talk ? "open" : "happy", b: "n", m: talk ? "talk" : "smile" });
    pl(PL[0], .1, 2.4, -1.0, 1.8, 0xffc890, 4.5);
    dolly([[.1, 1.95, -2.75], [.02, 1.45, .85], 50], [[.08, 1.92, -2.5], [.02, 1.45, .85], 48], u, d, t, .002);
  },
  paper(u, d, t) {                   // then I saw the black paper behind the tree. torn open, from the inside
    look("tree"); treeGlow(t); BLK.visible = false; PAPER.visible = true; PRINTS.visible = true;
    if (u < 1.6) {
      showB(KID, true); standB(KID, 1.9, 1.6, Math.PI - .2, t, { hy: -.45 * ss(u, .2, .9), hp: .1 });
      faceB(KID, { e: "wide", b: "worry", m: "o", look: 1 });
      const h = headAt(KID); pl(PL[0], h[0] + .4, h[1] + .4, h[2] - 1.5, .9, 0xffc890, 3);
      setCam([h[0] - .45, h[1] + .05, h[2] - 2.5], [h[0], h[1] - .3, h[2]], 40, t, .002);
    } else {
      pl(PL[0], 3.1, 1.4, -2.2, 2.6, 0xffb070, 3.2); pl(PL[1], 3.6, .8, -2.4, 1.2, 0xc8d8ff, 2);
      dolly([[2.85, 1.25, -1.6], [3.55, .15, -3.0], 44], [[3.0, 1.05, -1.9], [3.55, .15, -3.05], 42], u - 1.6, d - 1.6, t, .002);
    }
  },
  prints(u, d, t) {                  // tiny wet footprints, up the stairs
    look("tree"); treeGlow(t, .9); BLK.visible = false; PAPER.visible = true; PRINTS.visible = true;
    const k = sm(clamp(u / d));
    pl(PL[0], lerp(2.0, -1.5, k), lerp(1.4, 3.3, k), lerp(1.2, 1.6, k), 2.4, 0xffc890, 5); moon4(1.4);
    pl(PL[2], lerp(.5, -3.0, k), lerp(.9, 2.2, k), lerp(2.6, 2.0, k), 1.8, 0xffd8b0, 3.5);
    setCam(mix3([2.4, 1.5, 1.6], [-1.5, 2.9, 3.05], k), mix3([.3, 0, 2.4], [-3.35, 1.4, 1.3], k), 46, t, .002);
  },
  room(u, d, t) {                    // straight to my room: the prints along the landing, the door easing open
    look("dark"); treeGlow(t, .7); BLK.visible = false; PRINTS.visible = true;
    swing(BRDOOR, .08 + .32 * ss(u, .5, 2.2));
    pl(PL[0], -2.6, 4.4, -1.4, 2.0, 0xffb070, 4); moon4(1.3);
    dolly([[-2.2, 4.25, -1.1], [-3.7, 3.55, -2.5], 58], [[-2.35, 4.15, -1.35], [-3.75, 3.6, -2.55], 54], u, d, t, .002);
  },
  end(u, d, t) {                     // what do you think was inside?
    look("dark"); treeGlow(t, .8); BLK.visible = false; PRINTS.visible = true; swing(BRDOOR, .26);
    showB(KID, true); showB(DAD, true);
    standB(KID, -3.3, 3.15, Math.PI, t, { hp: -.4 }); standB(DAD, -2.55, 3.35, Math.PI + .2, t, { hp: -.35, a: [[.1, .05], [.6, .35]] });
    faceB(KID, { e: "wide", b: "worry", m: "o", noBlink: true }); faceB(DAD, { e: "wide", b: "worry", m: "flat", noBlink: true });
    pl(PL[0], -2.2, 2.4, 1.8, 1.1, 0xffb070, 4); moon4(1.2);
    dolly([[-3.2, 3.55, -.4], [-2.95, 1.5, 3.2], 42], [[-3.2, 3.45, -.2], [-2.95, 1.5, 3.2], 40], u, d, t, .002);
  },
};
function TEXTURES(T) {
  T.tag = pix(240, 160, (g, w, h) => {
    g.fillStyle = "#efe6cc"; g.fillRect(0, 0, w, h); g.fillStyle = "#d8cca8"; g.beginPath(); g.arc(24, 24, 9, 0, 7); g.fill();
    const word = (s, x, y, sz, seed) => { g.font = `700 ${sz}px Manrope`; let cx = x; for (let i = 0; i < s.length; i++) { g.save(); g.translate(cx, y + (hash(seed + i) - .5) * 7); g.rotate((hash(seed + i * 3) - .5) * .3); g.fillStyle = "#23306e"; g.fillText(s[i], 0, 0); g.restore(); cx += g.measureText(s[i]).width + sz * .06 + (s[i] === " " ? sz * .1 : 0); } };
    g.textBaseline = "middle"; word("TO: SAM", 40, 62, 40, 3); word("FROM: ME", 40, 116, 32, 9);
  });
}
