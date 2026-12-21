// ================================================================ BLOCK STORY 02: The Night Shift Rules
// A 24-hour corner store at the origin: inside x -8..8, z -12..0, the glass front at z 0 with its door at x 5, eight
// aisles running front to back (aisle n centred at x 2n - 9, shelves from z -7.5 to -2), the counter at the back
// (x -6..-1, z -9.6) with the clerk behind it, and the back wall (z -12), where a doorway and an "AISLE 9" sign appear.
// The parking lot is outside, z 0..20. The man in the coat is only ever seen from behind, from the side or as a
// silhouette: he has no face.

// ---------------------------------------------------------------- people
const CLERK = makeBlock({ top: 0xf2f0ea, vest: 0xd8463a, pants: 0x2e3440, shoe: 0x2a2a30, skin: 0xb07a52, hair: "short", hairC: 0x1a1210, seed: 5 });
const COAT = makeBlock({ top: 0x3a3642, coat: 0x3a3642, pants: 0x24222a, shoe: 0x121214, skin: 0x26222a, hair: "none", hat: 0x2a2830, seed: 11, scale: 1.08 });
COAT.faceMat.visible = false;
const BOSS = makeBlock({ top: 0x3a6ea8, vest: 0xd8463a, pants: 0x3b3b44, shoe: 0x2a2a30, skin: 0xf0c8a0, hair: "bun", hairC: 0x8a4a2a, seed: 7 });

// ---------------------------------------------------------------- textures
const prodT = pix(512, 256, (g, w, h) => {      // shelves of products: rows of bright boxes and bottles
  g.fillStyle = "#e9ece8"; g.fillRect(0, 0, w, h);
  const C = ["#e2483c", "#f2b632", "#3a86d8", "#4bb36a", "#f07fa8", "#8a5ad8", "#f28a2e", "#2fb5b0", "#f4e04a", "#d8d8d8"];
  for (let r = 0; r < 4; r++) {
    const y0 = r * 64; g.fillStyle = "#9aa2a8"; g.fillRect(0, y0 + 58, w, 6);
    let x = 4, k = r * 31 + 1;
    while (x < w - 12) {
      const bw = 16 + Math.floor(hash(k) * 24), bh = 26 + Math.floor(hash(k * 3) * 26);
      g.fillStyle = C[Math.floor(hash(k * 5) * C.length)]; g.fillRect(x, y0 + 58 - bh, bw, bh);
      g.fillStyle = "rgba(255,255,255,.35)"; g.fillRect(x + 3, y0 + 62 - bh, bw - 6, 5);
      x += bw + 3; k++;
    }
  }
});
const tileT = checkTex("#e8eae6", "#d2d6d2", 8);
const asphaltT = pix(256, 256, (g, w, h) => { g.fillStyle = "#2a2c31"; g.fillRect(0, 0, w, h); for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(255,255,255,${hash(k) * .06})`; g.fillRect(hash(k * 3) * w, hash(k * 7) * h, 2, 2); } });
function aisleTex(n) {
  return txt(`aisle|${n}`, 256, 176, (g, w, h) => {
    g.fillStyle = "#1f4fa8"; g.beginPath(); g.roundRect(4, 4, w - 8, h - 8, 18); g.fill();
    g.strokeStyle = "#ffffff"; g.lineWidth = 5; g.beginPath(); g.roundRect(14, 14, w - 28, h - 28, 12); g.stroke();
    g.fillStyle = "#fff"; g.textAlign = "center"; g.textBaseline = "middle";
    g.font = FONT(800, 34); g.fillText("AISLE", w / 2, 50); g.font = FONT(800, 92); g.fillText(String(n), w / 2, 118);
  });
}
const clockTex = (s) => signTex(s, { w: 256, h: 110, bg: "#0a0606", fg: "#ff3a2a", glow: "#ff2010", font: MONO(78), size: 78 });
function noteTex(four = 0) {                     // the rules, taped to the counter; `four` letters of a fourth rule
  return txt(`note|${four}`, 512, 680, (g, w, h) => {
    g.fillStyle = "#f6f0d8"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "rgba(90,130,200,.35)"; g.lineWidth = 2; for (let y = 150; y < h; y += 52) { g.beginPath(); g.moveTo(24, y); g.lineTo(w - 24, y); g.stroke(); }
    g.fillStyle = "rgba(240,220,150,.85)"; g.fillRect(w / 2 - 70, 0, 140, 34);
    g.fillStyle = "#16203a"; g.textAlign = "center"; g.font = FONT(800, 44); g.fillText("NIGHT SHIFT RULES", w / 2, 94);
    g.textAlign = "left"; g.font = "38px ISerif"; g.strokeStyle = "#1e2a4a"; g.lineWidth = 1.4;
    const L = [["1. There are 8 aisles.", 0], ["Never go into aisle 9.", 1], ["2. Cam 4 shows an empty store.", 0], ["If it doesn't, don't turn around.", 1],
      ["3. At 4:44, lights off. Hide", 0], ["until the bell rings twice.", 1]];
    L.forEach(([s, ind], i) => { const x = 30 + ind * 28, y = 150 + i * 52 + Math.floor(i / 2) * 22; g.fillText(s, x, y); g.strokeText(s, x, y); });
    if (four) { const s4 = "4. See you tonight.".slice(0, four); g.fillStyle = g.strokeStyle = "#c81e1e"; g.lineWidth = 2; g.font = "58px ISerif"; g.fillText(s4, 30, 150 + 6 * 52 + 3 * 22 + 36); g.strokeText(s4, 30, 150 + 6 * 52 + 3 * 22 + 36); }
  });
}
const hoursTex = () => txt("hours", 256, 300, (g, w, h) => {
  g.fillStyle = "rgba(255,255,255,.94)"; g.beginPath(); g.roundRect(4, 4, w - 8, h - 8, 14); g.fill();
  g.fillStyle = "#1f4fa8"; g.fillRect(4, 4, w - 8, 66); g.fillStyle = "#fff"; g.textAlign = "center"; g.font = FONT(800, 32); g.fillText("STORE HOURS", w / 2, 50);
  g.fillStyle = "#1a1d24"; g.font = FONT(800, 30); g.fillText("EVERY DAY", w / 2, 122);
  g.font = FONT(800, 50); g.fillText("6 AM", w / 2, 186); g.font = FONT(700, 26); g.fillText("to", w / 2, 222); g.font = FONT(800, 50); g.fillText("11 PM", w / 2, 274);
});
const neonTex = () => txt("neon", 512, 256, (g, w, h) => {
  g.textAlign = "center"; g.textBaseline = "middle"; g.shadowColor = "#ff2a6a"; g.shadowBlur = 22; g.strokeStyle = "#ff6a9a"; g.lineWidth = 7; g.lineJoin = "round";
  g.font = FONT(800, 96); g.strokeText("OPEN", w / 2, 78); g.font = FONT(800, 62); g.strokeText("24 HOURS", w / 2, 182);
  g.shadowBlur = 0; g.strokeStyle = "#fff0f4"; g.lineWidth = 2.5; g.font = FONT(800, 96); g.strokeText("OPEN", w / 2, 78); g.font = FONT(800, 62); g.strokeText("24 HOURS", w / 2, 182);
});
const nameTex = () => signTex("MOONSTOP", { w: 1024, h: 256, bg: "#14203c", fg: "#ffe9a8", glow: "#ffcf5a", font: FONT(800, 170), size: 170 });

// ---------------------------------------------------------------- the store
const STORE = grp(WORLD);
plane(16, 12, pm(0xffffff, { map: rep(tileT, 8, 6), roughness: .5 }), 0, 0, -6, -Math.PI / 2, 0, STORE);
plane(16, 12, pm(0xe2e4e0), 0, 3.2, -6, Math.PI / 2, 0, STORE);
const wallS = pm(0xd6e2d8, { side: DS, roughness: .8 });
plane(12, 3.2, wallS, -8, 1.6, -6, 0, Math.PI / 2, STORE); plane(12, 3.2, wallS, 8, 1.6, -6, 0, -Math.PI / 2, STORE);
// the back wall, with a hole for the doorway (x -3.1..-1.9, y 0..2.3) and the patch that hides it until it appears
plane(4.9, 3.2, wallS, -5.55, 1.6, -12, 0, 0, STORE); plane(9.9, 3.2, wallS, 3.05, 1.6, -12, 0, 0, STORE); plane(1.2, .9, wallS, -2.5, 2.75, -12, 0, 0, STORE);
const PATCH = plane(1.2, 2.3, wallS, -2.5, 1.15, -11.99, 0, 0, STORE);
const HOLE = grp(STORE, -2.5, 0, -12);
plane(1.2, 2.3, new THREE.MeshBasicMaterial({ color: 0x020203 }), 0, 1.15, -2.2, 0, 0, HOLE);
for (const s of [-1, 1]) plane(2.2, 2.3, pm(0x0c0b0e, { side: DS }), s * .6, 1.15, -1.1, 0, Math.PI / 2, HOLE);
plane(1.2, 2.2, pm(0x0e0c10), 0, .005, -1.1, -Math.PI / 2, 0, HOLE);
bx(.1, 2.4, .12, 0x9aa0a6, -.65, 1.2, .04, HOLE); bx(.1, 2.4, .12, 0x9aa0a6, .65, 1.2, .04, HOLE); bx(1.4, .1, .12, 0x9aa0a6, 0, 2.35, .04, HOLE);
// the front: a low wall, glass, the door at x 5, the facade and its sign above
const glassM = new THREE.MeshStandardMaterial({ color: 0x9fb8c8, transparent: true, opacity: .16, roughness: .08, side: DS, depthWrite: false });
bx(12.4, .6, .2, 0x9aa2aa, -1.8, .3, 0, STORE); bx(2.4, .6, .2, 0x9aa2aa, 6.8, .3, 0, STORE);
plane(12.4, 2.1, glassM, -1.8, 1.65, 0, 0, 0, STORE); plane(2.4, 2.1, glassM, 6.8, 1.65, 0, 0, 0, STORE);
for (const x of [-8, -4, 0, 4.4, 5.6, 8]) bx(.12, 2.6, .16, 0x8a9098, x, 1.5, 0, STORE);
bx(16.4, .14, .2, 0x8a9098, 0, 2.72, 0, STORE);
bx(16.6, 1.1, .3, 0xe8e4da, 0, 3.35, .05, STORE);
const NAME = plane(4.0, 1.0, new THREE.MeshStandardMaterial({ emissive: 0xffffff, emissiveIntensity: 1.0, roughness: .5 }), 3.4, 3.35, .22, 0, 0, STORE);
const NEON = plane(1.9, .95, new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }), 2.0, 1.95, .03, 0, 0, STORE);
NEON.material.color.setScalar(1.7);
bx(16.6, .2, 12.6, 0x6a6e74, 0, 3.95, -6, STORE);
for (const s of [-1, 1]) bx(.2, 3.9, 12.4, 0xd8d4ca, s * 8.12, 1.95, -6, STORE);
// the door: a glass leaf on its hinge at x 4.4, a bar, the hours sticker, the bell above it inside
const FDOOR = grp(STORE, 4.42, 0, 0);
{ const leaf = grp(FDOOR); leaf.position.x = 0; FDOOR.userData.leaf = leaf;
  plane(1.12, 2.5, glassM, .58, 1.3, 0, 0, 0, leaf);
  for (const [w, hh, x, y] of [[1.16, .08, .58, .05], [1.16, .08, .58, 2.55], [.07, 2.5, .02, 1.3], [.07, 2.5, 1.14, 1.3]]) bx(w, hh, .06, 0x8a9098, x, y, 0, leaf);
  bx(.6, .05, .05, 0xc8ccd2, .62, 1.05, .07, leaf);
  FDOOR.userData.hours = plane(.34, .4, new THREE.MeshBasicMaterial({ transparent: true }), .58, 1.42, .035, 0, 0, leaf);
}
const BELL = grp(STORE, 5.0, 2.62, -.18);
{ const b = cyl(.05, .09, .12, pm(0xd8b45a, { metalness: .6, roughness: .3 }), 0, -.08, 0, 12, BELL); }
const EXIT = plane(.5, .2, em(0x3aff8a, 1.6), 5.0, 2.95, -.12, 0, Math.PI, STORE);
// eight aisles: shelves between them, shelves along the side walls, a hanging sign at the front of each
const shelfM = pm(0xffffff, { map: rep(prodT, 2.3, 1), roughness: .6 }), capM = pm(0xb8bec4);
for (let k = 1; k <= 7; k++) {
  const s = new THREE.Mesh(new THREE.BoxGeometry(.7, 1.7, 5.5), [shelfM, shelfM, capM, capM, capM, capM]);
  s.position.set(-8 + 2 * k, .85, -4.75); s.castShadow = s.receiveShadow = true; STORE.add(s);
}
for (const s of [-1, 1]) { const m = new THREE.Mesh(new THREE.BoxGeometry(.45, 1.9, 6.5), [shelfM, shelfM, capM, capM, capM, capM]); m.position.set(s * 7.75, .95, -4.75); STORE.add(m); }
const SIGNS = [];
for (let n = 1; n <= 8; n++) {
  const m = new THREE.MeshStandardMaterial({ emissive: 0xffffff, emissiveIntensity: .35, roughness: .6 });
  for (const r of [0, Math.PI]) SIGNS.push([plane(.62, .43, m, 2 * n - 9, 2.62, -2.2 + (r ? -.004 : .004), 0, r, STORE), n]);
  for (const s of [-1, 1]) bx(.02, .36, .02, 0x8a9098, 2 * n - 9 + s * .25, 3.02, -2.2, STORE, false);
}
const NINEM = new THREE.MeshStandardMaterial({ emissive: 0xffffff, emissiveIntensity: .35, roughness: .6 });
const NINE = grp(STORE, -2.5, 2.66, -11.75);
for (const r of [0, Math.PI]) plane(.62, .43, NINEM, 0, 0, r ? -.004 : .004, 0, r, NINE);
for (const s of [-1, 1]) bx(.02, .32, .02, 0x8a9098, s * .25, .38, 0, NINE, false);
// the counter, the register, the CCTV monitor (its screen faces the clerk), the rules note, the clock, the shelf behind
rb(5.0, 1.0, .8, .03, 0xc9cfd6, -3.5, .5, -9.6, STORE); rb(5.1, .06, .9, .02, 0x3a4048, -3.5, 1.03, -9.6, STORE);
rb(.5, .25, .4, .03, 0x2a2d33, -4.6, 1.18, -9.6, STORE); rb(.42, .18, .06, .02, 0x2a2d33, -4.6, 1.38, -9.72, STORE);
const MON = grp(STORE, -1.75, 1.06, -9.5, .18);
rb(.66, .52, .36, .03, 0x22252a, 0, .34, 0, MON); bx(.08, .1, .08, 0x22252a, 0, .05, 0, MON);
const monOff = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0x1a2a22, emissiveIntensity: 1 });
const monScr = plane(.56, .42, monOff, 0, .34, -.185, 0, Math.PI, MON);
const monStamp = plane(.56, .07, new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false }), 0, .51, -.19, 0, Math.PI, MON);
const noteM = new THREE.MeshStandardMaterial({ color: 0xc4bfb0, roughness: .95 });
const NOTE = plane(.3, .4, noteM, -3.2, 1.065, -9.78, -Math.PI / 2, 0, STORE); NOTE.rotation.set(-Math.PI / 2, 0, Math.PI - .08);
const clockM = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: 1.3 });
rb(1.0, .42, .12, .04, 0x1a1a1e, -5.2, 2.6, -11.92, STORE); const CLOCK = plane(.84, .34, clockM, -5.2, 2.6, -11.855, 0, 0, STORE);
{ const m = new THREE.Mesh(new THREE.BoxGeometry(4.2, 1.9, .45), [capM, capM, capM, capM, shelfM, capM]); m.position.set(-5.4, .95, -11.75); STORE.add(m);
  const m2 = new THREE.Mesh(new THREE.BoxGeometry(2.0, 1.9, .45), [capM, capM, capM, capM, shelfM, capM]); m2.position.set(-.7, .95, -11.75); STORE.add(m2); }
// fluorescent fixtures
const FIXT = [[-6, -4.5, 0], [-2, -4.5, 0], [2, -4.5, 0], [6, -4.5, 0], [-3.5, -10, 1], [-4, -1, 1], [4, -1, 1]].map(([x, z, r]) => {
  const m = new THREE.Mesh(r ? rbg(2.4, .06, .3, .02) : rbg(.3, .06, 3.0, .02), em(0xf4fff6, 1.4)); m.position.set(x, 3.16, z); STORE.add(m); return m;
});

// ---------------------------------------------------------------- outside: the lot, a lamp post, a parked car, trees
plane(60, 34, pm(0xffffff, { map: rep(asphaltT, 12, 7), roughness: .95 }), 0, -.01, 4, -Math.PI / 2, 0, WORLD);
bx(18, .12, 1.6, 0x8a8c90, 0, .06, .85, WORLD);
for (let k = -3; k <= 3; k++) plane(.12, 4.2, pm(0xe8e8e0), k * 2.8 + 1.4, .005, 5.0, -Math.PI / 2, 0, WORLD);
const POST = grp(WORLD, 9.2, 0, 7.0);
bx(.16, 5.2, .16, 0x3a3d44, 0, 2.6, 0, POST); bx(1.2, .1, .16, 0x3a3d44, -.55, 5.15, 0, POST);
const postLamp = new THREE.Mesh(rbg(.5, .1, .3, .03), em(0xffd9a0, 2.4)); postLamp.position.set(-1.0, 5.07, 0); POST.add(postLamp);
const CAR = grp(WORLD, -.8, 0, 6.6, .08);
rb(1.9, .7, 4.0, .16, 0x3a6a8a, 0, .62, 0, CAR); rb(1.7, .6, 2.1, .14, 0x34607e, 0, 1.22, -.2, CAR);
plane(1.5, .45, pm(0x1a2230, { roughness: .1 }), 0, 1.25, .86, -.35, 0, CAR);
for (const [x, z] of [[-.9, 1.25], [.9, 1.25], [-.9, -1.3], [.9, -1.3]]) { const w = cyl(.34, .34, .26, pm(0x18181a), x, .34, z, 14, CAR); w.rotation.z = Math.PI / 2; }
for (const s of [-1, 1]) plane(.3, .12, em(0xfff2c8, .8), s * .6, .66, 2.01, 0, 0, CAR);
for (const [x, z, s] of [[-12, -4, 1.2], [-11, 2, 1], [12.5, -6, 1.3], [13.5, 1, 1]]) { bx(.3, 1.6 * s, .3, 0x3a2a20, x, .8 * s, z, WORLD); rb(1.6 * s, 1.6 * s, 1.6 * s, .2, 0x1f3a2a, x, 2.1 * s, z, WORLD); }

// ---------------------------------------------------------------- looks
Object.assign(LOOKS, {
  ext: { fog: [0x0a0d18, 18, 70], sky: [0x04060e, 0x0f1830, 0x1a2238], stars: .7, hemi: [0x7080b8, 0x0c0e14, .32], sun: [0x8ea8ff, .35, [-.4, 1, .6]], g: { uSat: .92, uCool: .1, uVig: .5, uGrain: .04, uCon: .08 }, bloom: .6 },
  store: { fog: [0x101410, 16, 45], sky: null, hemi: [0xf4fff6, 0x3a3e38, .95], sun: [0xffffff, 0, [0, 1, 0]], g: { uSat: .92, uVig: .42, uGrain: .04, uCon: .06, uCool: .03 } },
  dark: { fog: [0x05060a, 6, 26], sky: null, hemi: [0x3a4a80, 0x06060a, .16], sun: [0xffffff, 0, [0, 1, 0]], g: { uSat: .85, uCool: .12, uVig: .6, uGrain: .06, uCon: .1 }, bloom: .65 },
  morning: { fog: [0xd8dde0, 20, 60], sky: null, hemi: [0xffffff, 0x5a5a52, 1.15], sun: [0xffffff, 0, [0, 1, 0]], g: { uSat: 1.0, uWarm: .06, uVig: .3, uGrain: .03 } },
  extday: { fog: [0xb8c8d8, 25, 90], sky: [0x6a9ad8, 0xe8d8c8, 0x8a8a90], stars: 0, hemi: [0xdce8ff, 0x605848, .9], sun: [0xffe0b8, 2.2, [.6, .8, .9]], g: { uSat: 1.0, uWarm: .05, uVig: .3, uGrain: .03 } },
});

// ---------------------------------------------------------------- state between shots
function RESET() {
  baseReset();
  PATCH.visible = true; HOLE.visible = false; NINE.visible = false; NINEM.emissiveIntensity = .35;
  monScr.material = monOff; monStamp.visible = false; setMap(noteM, noteTex(0));
  SIGNS.forEach(([p, n]) => { setMap(p.material, aisleTex(n)); setEm(p.material, aisleTex(n)); }); setMap(NINEM, aisleTex(9)); setEm(NINEM, aisleTex(9));
  setMap(NAME.material, nameTex()); setEm(NAME.material, nameTex()); setMap(NEON.material, neonTex()); NEON.material.color.setScalar(1.7); setMap(FDOOR.userData.hours.material, hoursTex());
  setEm(clockM, clockTex("2:00")); NEON.visible = true; NAME.material.emissiveIntensity = 1.0; postLamp.material.emissiveIntensity = 2.4;
  FDOOR.rotation.y = 0; BELL.rotation.z = 0; EXIT.material.emissiveIntensity = 1.6;
}
function storeLights(t, k = 1, flk = 0) {
  const f = flk ? flick(t, 4, .7) : 1;
  FIXT.forEach((m, i) => (m.material.emissiveIntensity = 1.4 * k * (i === 4 ? f : 1)));
  pl(poolL[0], -4, 2.9, -4.5, 4 * k, 0xf0fff4, 11); pl(poolL[1], 4, 2.9, -4.5, 4 * k, 0xf0fff4, 11); pl(poolL[2], 0, 2.9, -1.2, 3 * k, 0xf0fff4, 9);
  lamp.position.set(-3.2, 3.1, -9.0); lamp.target.position.set(-3.0, 0, -10.0); lamp.color.set(0xf4fff4); lamp.angle = 1.1; lamp.penumbra = .8; lamp.distance = 9; lamp.decay = 1.2;
  lamp.intensity = 5.5 * k * f;
}
function ring(t, a) { BELL.rotation.z = Math.sin((t - a) * 22) * .5 * Math.exp(-(t - a) * 3) * (t > a ? 1 : 0); }
function sign9(on = 1, t = 0) { PATCH.visible = false; HOLE.visible = true; NINE.visible = on > 0; NINEM.emissiveIntensity = .35 + on * .4; pl(PL[2], -2.5, 1.3, -12.9, 2.4 * on, 0xff3a2a, 3.6); }
function cam4(t, ghost, after) {               // camera four, high in the front corner, looking at the counter
  feedCam.position.set(1.4, 2.95, -6.6); feedCam.lookAt(-3.0, 1.05, -10.9); feedCam.fov = 64; feedCam.aspect = 4 / 3; feedCam.updateProjectionMatrix();
  renderFeed(() => { if (ghost) { showB(COAT, true); standB(COAT, -2.55, -11.25, 0, t, { hp: .14 }); } }, () => { showB(COAT, false); after && after(); });
  feedU.uT.value = t; monScr.material = feedMat;
  monStamp.visible = true; setMap(monStamp.material, feedStamp(`CAM 4  0${ghost ? "3:30" : "3:29"}:${String(Math.floor(t) % 60).padStart(2, "0")}`));
}
const CLERK_AT = [-2.6, -10.3];

// ---------------------------------------------------------------- the shots
const SHOTS = {
  store(u, d, t) {                   // the store at night, open 24 hours
    look("ext"); storeLights(t, 1);
    pl(PL[0], 8.2, 4.8, 7.0, 14, 0xffc888, 14); pl(PL[1], 2.0, 1.9, 1.2, 3, 0xff4a7a, 5); fill.position.set(3.4, 3.0, 3.0); fill.intensity = 3; fill.distance = 7;
    showB(CLERK, true); standB(CLERK, ...CLERK_AT, 0, t);
    dolly([[4.7, 1.45, 9.4], [3.4, 2.15, 0], 52], [[4.4, 1.5, 7.9], [3.4, 2.15, 0], 52], u, d, t);
  },
  list(u, d, t) {                    // the rules, taped to the counter
    look("store"); storeLights(t, 1); lamp.intensity *= .45;
    dolly([[-3.2, 2.02, -10.08], [-3.2, 1.06, -9.77], 36], [[-3.2, 1.92, -10.04], [-3.2, 1.06, -9.77], 36], u, d, t);
  },
  aisles(u, d, t) {                  // eight aisles, and no ninth
    look("store"); storeLights(t, 1);
    showB(CLERK, true); standB(CLERK, 6.75, -3.4, Math.PI / 2, t, { hy: -.7 * ss(u, 2.6, 3.3) });
    faceB(CLERK, { e: "open", b: "worry", m: "flat", look: -1 }); faceLight(CLERK, 1.0);
    const x = lerp(1.0, 7.0, eio(clamp(u / d)));
    setCam([x, 1.95, 1.6], [x + .3, 2.15, -6], 44, t);
  },
  coat(u, d, t) {                    // 2 AM: the man in the long coat
    look("store"); storeLights(t, 1);
    showB(CLERK, true); standB(CLERK, ...CLERK_AT, 0, t);
    const ask = u > 4.6;
    faceB(CLERK, ask ? { e: "open", b: "up", m: "o" } : { e: "open", m: "smile" }); faceLight(CLERK, 1.4);
    showB(COAT, true); rim.position.set(-2.4, 2.8, -10.6); rim.intensity = 2.5; rim.distance = 6;
    const k = ss(u, 0, 3.9), path = [[-1, -4.2], [-1, -7.6], [-2.25, -8.7]];
    const p = walkTo(COAT, path, k, t, { amp: .4, ry: Math.PI + .6 * ss(k, .62, .74) * (1 - ss(u, 3.4, 4.3)) });
    const cp = [p.x + 1.6, 3.0, p.z + 4.2], ce = [.8, 2.2, -7.2];
    const e = ss(u, 2.6, 4.6);
    setCam(mix3(cp, ce, e), mix3([p.x - .3, 1.3, p.z - 3.5], [-2.6, 1.95, -10.3], e), 44, t);
  },
  point(u, d, t) {                   // "we don't have one" ... he points behind me
    look("store"); storeLights(t, 1);
    showB(CLERK, true); const turn = ss(u, 2.5, 3.1);
    standB(CLERK, ...CLERK_AT, 0, t, { hy: -turn * .7 });
    faceB(CLERK, u < 1.4 ? { e: "open", m: "smile", talk: true } : { e: "open", b: "up", m: "o", look: turn > .4 ? -1 : 0 }); faceLight(CLERK, 1.3);
    showB(COAT, true); rim.position.set(-2.4, 2.8, -10.6); rim.intensity = 2.5; rim.distance = 6;
    const r = ss(u, 1.6, 2.1);
    standB(COAT, -2.25, -8.7, Math.PI, t, { a: [[.04, .06], [r * 1.9, .04 + r * .3]], hp: .05 });
    dolly([[.8, 2.2, -7.2], [-2.6, 1.95, -10.3], 44], [[.72, 2.18, -7.4], [-2.6, 1.95, -10.3], 42], u, d, t);
  },
  sign(u, d, t) {                    // over the back wall, a new sign
    look("store"); storeLights(t, 1, 1);
    const on = u < 1.2 ? 0 : u < 1.5 ? (Math.sin(u * 60) > 0 ? 1 : .1) : 1;
    sign9(on, t);
    showB(CLERK, true); standB(CLERK, -2.8, -10.1, Math.PI, t, { hp: -.28 * ss(u, .8, 1.6) });
    dolly([[-1.35, 1.95, -7.4], [-2.5, 2.25, -11.9], 46], [[-1.42, 2.0, -7.8], [-2.5, 2.3, -11.9], 44], u, d, t);
  },
  monitor(u, d, t) {                 // rule two: camera four shows an empty store
    look("store"); storeLights(t, 1); sign9(1, t); setEm(clockM, clockTex("3:29"));
    showB(CLERK, true); standB(CLERK, -2.85, -10.3, 0, t, { hp: .32, hy: -.3 });
    faceB(CLERK, { e: "open", b: "worry", m: "flat" });
    cam4(t, false);
    pl(PL[0], -1.9, 1.45, -9.95, 1.4, 0xbfe8c8, 2.5);
    dolly([[-1.9, 2.15, -11.3], [-1.75, 1.5, -9.5], 40], [[-1.88, 2.1, -11.15], [-1.75, 1.48, -9.5], 38], u, d, t);
  },
  cam4(u, d, t) {                    // 3:30: someone standing right behind me
    look("store"); storeLights(t, 1); sign9(1, t); setEm(clockM, clockTex("3:30"));
    showB(CLERK, true); standB(CLERK, ...CLERK_AT, 0, t, { hp: .32, hy: -.25 }); faceB(CLERK, { e: "wide", b: "worry", m: "o", noBlink: true });
    cam4(t, true, () => showB(CLERK, false));
    feedU.uStatic.value = pulse(u, .1, .08) * .8;
    dolly([[-1.98, 1.45, -10.85], [-1.75, 1.36, -9.5], 50], [[-1.94, 1.44, -10.65], [-1.75, 1.36, -9.5], 50], u, d, t);
  },
  freeze(u, d, t) {                  // I didn't turn around
    look("store"); storeLights(t, .85, 1); sign9(1, t); setEm(clockM, clockTex("3:30"));
    showB(CLERK, true); standB(CLERK, ...CLERK_AT, 0, t, { hp: .05 });
    faceB(CLERK, { e: "wide", b: "worry", m: "wavy", noBlink: true }); faceLight(CLERK, 1.8, [0, 1.6, 1.4]);
    pl(PL[0], -1.9, 1.45, -9.7, 1.2, 0xbfe8c8, 2.5);
    dolly([[-2.6, 2.05, -7.9], [-2.6, 1.9, -10.3], 40], [[-2.6, 2.02, -8.3], [-2.6, 1.92, -10.3], 38], u, d, t, .004);
  },
  clock(u, d, t) {                   // rule three: 4:44
    look("store"); storeLights(t, 1); sign9(1, t);
    const flip = u > 1.0; setEm(clockM, clockTex(flip ? "4:44" : "4:43")); clockM.emissiveIntensity = 1.3 + pulse(u, 1.0, .15) * 1.5;
    dolly([[-5.2, 2.05, -9.6], [-5.2, 2.95, -11.9], 32], [[-5.2, 2.15, -10.1], [-5.2, 2.95, -11.9], 30], u, d, t);
  },
  hide(u, d, t) {                    // lights off, hide
    const off = u > .3;
    look(off ? "dark" : "store"); storeLights(t, off ? 0 : 1); sign9(1, t); setEm(clockM, clockTex("4:44"));
    pl(PL[0], -1.9, 1.3, -9.8, .9, 0xbfe8c8, 3); pl(PL[1], 1, 2.2, 1.5, 4, 0x6a8cff, 14);
    showB(CLERK, true); const s = ss(u, .3, 1.0);
    if (s < .5) standB(CLERK, -3.2, -10.25, Math.PI, t, { lean: s * .6 }); else sitB(CLERK, -3.2, -10.25, Math.PI, .26, { a: [[.9, .3], [.9, .3]], hp: .1 });
    faceB(CLERK, { e: "wide", b: "worry", m: "flat", noBlink: true }); faceLight(CLERK, off ? 1.0 : 1.2, [0, 1.0, 1.2]);
    dolly([[-4.9, 1.45, -11.42], [-3.2, 1.55, -10.3], 46], [[-4.8, 1.43, -11.4], [-3.2, 1.55, -10.3], 44], u, d, t);
  },
  once(u, d, t) {                    // the bell rings once; footsteps, all the way to the back
    look("dark"); storeLights(t, 0); sign9(1, t);
    FDOOR.rotation.y = -bump(u, .05, 1.4, .4) * .5; ring(u, .15);
    pl(PL[0], 1.0, 2.3, 1.6, 7, 0x6a8cff, 16); pl(PL[1], 1.2, 1.6, -8.4, .5, 0xff5a4a, 4);
    showB(COAT, true); const k = ss(u, .5, d);
    walkTo(COAT, [[1.7, -1.0], [1.0, -1.6], [1.0, -5.6]], k, t, { amp: .32, ry: Math.PI + .86 * (1 - ss(k, .08, .3)) });
    dolly([[.45, 1.5, -9.7], [1.0, 1.75, -1.5], 42], [[.45, 1.5, -9.55], [1.0, 1.8, -1.5], 41], u, d, t, .006);
  },
  morning(u, d, t) {                 // six: "who are you?"
    look("morning"); storeLights(t, 1); setEm(clockM, clockTex("6:00")); NEON.visible = false;
    pl(PL[1], 1, 2.4, 1.0, 5, 0xfff2dc, 16);
    showB(CLERK, true); standB(CLERK, -.7, -9.35, .55, t, { hp: .05 }); faceB(CLERK, { e: "open", b: "worry", m: "flat", look: 1 });
    showB(BOSS, true); standB(BOSS, .95, -7.3, Math.PI + .7, t, { a: [[.35, .45], [.35, .45]], hr: .12 * ss(u, .5, 1.2) });
    faceB(BOSS, { e: "open", b: "up", m: "o", talk: u > .4 && u < 2.6 }); faceLight(BOSS, 1.6);
    dolly([[-2.7, 2.15, -9.9], [.95, 1.95, -7.3], 40], [[-2.6, 2.12, -9.8], [.95, 1.95, -7.3], 38], u, d, t);
  },
  never(u, d, t) {                   // this store has never had a night shift
    look("extday"); storeLights(t, .4); NEON.visible = true; NEON.material.color.setScalar(.25); NAME.material.emissiveIntensity = .25; postLamp.material.emissiveIntensity = .2;
    dolly([[5.02, 1.46, 2.3], [5.0, 1.44, 0], 36], [[5.02, 1.45, 2.05], [5.0, 1.44, 0], 36], u, d, t);
  },
  end(u, d, t) {                     // so who wrote the rules?
    look("morning"); storeLights(t, 1); lamp.intensity *= .45; NEON.visible = false; setEm(clockM, clockTex("6:01"));
    setMap(noteM, noteTex(Math.floor(clamp((u - .7) / 1.3) * 19)));
    dolly([[-3.2, 2.6, -10.36], [-3.2, 1.06, -9.77], 36], [[-3.2, 2.5, -10.33], [-3.2, 1.06, -9.77], 36], u, d, t);
  },
};
function TEXTURES(T) {}
