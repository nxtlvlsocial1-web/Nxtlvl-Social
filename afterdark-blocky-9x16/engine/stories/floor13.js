
// ================================================================ BLOCK STORY 01: Floor 13
// The elevator car at the origin (inside x -1.3..1.3, z -2.6..0, doors at z 0), the hallway beyond it (x -1.6..1.6,
// z 0..22, his door on the end wall), a small lit entry behind that door (z 22..25), and the apartment far off at x 60.
// The same hallway plays floor 13 (green, quiet, flickering) and floor 12 (warm): only the door numbers and light change.

// ---------------------------------------------------------------- people
const HERO = makeBlock({ top: 0x2fa89c, hood: true, hoodC: 0x29968b, pants: 0x34405e, shoe: 0xf4f4f4, skin: 0xe2ad7e, hair: "short", hairC: 0x3a2416, seed: 3 });
const TWIN = makeBlock({ top: 0x2fa89c, hood: true, hoodUp: true, hoodC: 0x29968b, pants: 0x34405e, shoe: 0xf4f4f4, skin: 0xe2ad7e, seed: 9 });
TWIN.faceMat.visible = false;
const PH_HANDS = [-1, 1].map((s) => rb(.75, .72, .75, .15, 0xe2ad7e, s * .7, -.42, -.14, PHONE));

// ---------------------------------------------------------------- textures
const carpetT = pix(256, 256, (g, w, h) => {
  g.fillStyle = "#2f5148"; g.fillRect(0, 0, w, h);
  g.fillStyle = "#264139"; g.fillRect(0, 0, 18, h); g.fillRect(w - 18, 0, 18, h);
  g.fillStyle = "#b99a4c"; g.fillRect(22, 0, 6, h); g.fillRect(w - 28, 0, 6, h);
  for (let y = 0; y < h; y += 64) { g.beginPath(); g.moveTo(w / 2, y + 8); g.lineTo(w / 2 + 34, y + 32); g.lineTo(w / 2, y + 56); g.lineTo(w / 2 - 34, y + 32); g.closePath(); g.fill(); }
  g.fillStyle = "#2f5148"; for (let y = 0; y < h; y += 64) { g.beginPath(); g.moveTo(w / 2, y + 20); g.lineTo(w / 2 + 18, y + 32); g.lineTo(w / 2, y + 44); g.lineTo(w / 2 - 18, y + 32); g.closePath(); g.fill(); }
});
const paperT = stripesTex("#d9cfb2", "#cdc2a2", 6);
const woodT = pix(256, 256, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = ["#9a6a44", "#8e6040", "#a47250", "#946644"][i % 4]; g.fillRect(0, i * 32, w, 32); g.fillStyle = "rgba(0,0,0,.18)"; g.fillRect(0, i * 32 + 30, w, 2); g.fillRect(((i * 97) % 200) + 20, i * 32, 2, 32); } });
const aptWallT = stripesTex("#e6d6bc", "#dfcdb0", 10);
const dotsT = pix(128, 128, (g, w, h) => { g.fillStyle = "#3a3d44"; g.fillRect(0, 0, w, h); g.fillStyle = "#2c2f35"; for (let x = 8; x < w; x += 16) for (let y = 8; y < h; y += 16) { g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill(); } });

// ---------------------------------------------------------------- the elevator car
const LIFT = grp(WORLD);
const steel = pm(0xaab0ba, { metalness: .5, roughness: .34 });
plane(2.6, 2.6, pm(0xffffff, { map: rep(dotsT, 4, 4) }), 0, 0, -1.3, -Math.PI / 2, 0, LIFT);
plane(2.6, 3, steel, 0, 1.5, -2.6, 0, 0, LIFT);
plane(2.6, 3, steel, -1.3, 1.5, -1.3, 0, Math.PI / 2, LIFT);
plane(2.6, 3, steel, 1.3, 1.5, -1.3, 0, -Math.PI / 2, LIFT);
plane(2.6, 2.6, pm(0x8a8e96), 0, 3, -1.3, Math.PI / 2, 0, LIFT);
const liftLight = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 1.7), em(0xf2f6ff, 1.4)); liftLight.position.set(0, 2.98, -1.3); liftLight.rotation.x = Math.PI / 2; LIFT.add(liftLight);
for (const s of [-1, 1]) bx(.5, 3, .1, steel, s * 1.05, 1.5, -.05, LIFT);
bx(1.6, .6, .1, steel, 0, 2.7, -.05, LIFT);
bx(2.5, .07, .07, 0xd8d0b0, 0, 1.0, -2.52, LIFT); for (const s of [-1, 1]) bx(.07, .07, 2.4, 0xd8d0b0, s * 1.22, 1.0, -1.3, LIFT);
const DOORL = [-1, 1].map((s) => rb(.82, 2.4, .06, .02, pm(0xb8bec8, { metalness: .55, roughness: .3 }), s * .41, 1.2, .0, LIFT));
const dispIn = new THREE.Mesh(new THREE.PlaneGeometry(.56, .3), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: 1.3 })); dispIn.position.set(0, 2.68, -.11); dispIn.rotation.y = Math.PI; LIFT.add(dispIn);
const panelM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .35, metalness: .3, emissive: 0xffffff, emissiveIntensity: .9 });
const panel = new THREE.Mesh(new THREE.PlaneGeometry(.5, 1.0), panelM); panel.position.set(1.285, 1.3, -.55); panel.rotation.y = -Math.PI / 2; LIFT.add(panel);
function liftDoors(k) { DOORL.forEach((d, i) => (d.position.x = (i ? 1 : -1) * (.41 + .78 * k))); }
function floorTexD(n, arrow = "") { return signTex(`${arrow}${n}`, { w: 256, h: 140, bg: "#140707", fg: "#ff6a3c", glow: "#ff3a1a", font: MONO(96), size: 96 }); }
function panelTex(lit) {
  return txt(`panel|${lit}`, 256, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, "#9aa0aa"); gr.addColorStop(.5, "#c4c9d2"); gr.addColorStop(1, "#9aa0aa"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = "#1a0a08"; g.fillRect(48, 22, 160, 62); g.fillStyle = "#ff6a3c"; g.font = MONO(46); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(lit ? "▲12" : "13", w / 2, 54);
    for (let i = 0; i < 12; i++) {
      const n = 12 - i, x = n % 2 ? 84 : 172, y = 120 + Math.floor((12 - n) / 2) * 58 + (n % 2 ? 29 : 0);
      g.fillStyle = "#6a707a"; g.beginPath(); g.arc(x, y, 24, 0, 7); g.fill();
      g.fillStyle = lit && n === 12 ? "#ffd27a" : "#e8ecf2"; g.beginPath(); g.arc(x, y, 19, 0, 7); g.fill();
      if (lit && n === 12) { g.strokeStyle = "#ffb03a"; g.lineWidth = 4; g.beginPath(); g.arc(x, y, 23, 0, 7); g.stroke(); }
      g.fillStyle = "#2a2e36"; g.font = FONT(800, 22); g.fillText(String(n), x, y + 1);
    }
    g.fillStyle = "#e8ecf2"; for (const [x, s] of [[84, "< >"], [172, "> <"]]) { g.beginPath(); g.arc(x, 476, 19, 0, 7); g.fill(); g.fillStyle = "#2a2e36"; g.font = FONT(800, 14); g.fillText(s, x, 477); g.fillStyle = "#e8ecf2"; }
  });
}

// ---------------------------------------------------------------- the hallway
const HALL = grp(WORLD);
plane(3.2, 22, pm(0xffffff, { map: rep(carpetT, 1, 7), roughness: .95 }), 0, 0, 11, -Math.PI / 2, 0, HALL);
plane(3.2, 22, pm(0xe6e0d2), 0, 3, 11, Math.PI / 2, 0, HALL);
const wallM = pm(0xffffff, { map: rep(paperT, 6, 1), roughness: .8 });
plane(22, 3, wallM, -1.6, 1.5, 11, 0, Math.PI / 2, HALL);
plane(22, 3, wallM, 1.6, 1.5, 11, 0, -Math.PI / 2, HALL);
for (const s of [-1, 1]) { bx(.06, .9, 22, 0x5e4433, s * 1.57, .45, 11, HALL); bx(.08, .06, 22, 0x4a3426, s * 1.56, .92, 11, HALL); }
// the elevator wall (z 0, facing the hallway) with the doorway x -0.8..0.8, y 0..2.4
plane(.8, 3, wallM, -1.2, 1.5, 0, 0, 0, HALL); plane(.8, 3, wallM, 1.2, 1.5, 0, 0, 0, HALL); plane(1.6, .6, wallM, 0, 2.7, 0, 0, 0, HALL);
bx(.1, 2.5, .1, steel, -.85, 1.25, .04, HALL); bx(.1, 2.5, .1, steel, .85, 1.25, .04, HALL); bx(1.8, .1, .1, steel, 0, 2.45, .04, HALL);
const dispOut = new THREE.Mesh(new THREE.PlaneGeometry(.5, .27), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: 1.3 })); dispOut.position.set(0, 2.72, .03); HALL.add(dispOut);
// the end wall (z 22) with his door, and the lit entry behind it
plane(.9, 3, wallM, -1.15, 1.5, 22, 0, Math.PI, HALL); plane(.9, 3, wallM, 1.15, 1.5, 22, 0, Math.PI, HALL); plane(1.4, .45, wallM, 0, 2.775, 22, 0, Math.PI, HALL);
const MYDOOR = doorB(HALL, 0, 0, 21.96, Math.PI, 0x7a2e2a, { panel: 0x6c2824 });
MYDOOR.userData.hinge.position.y = .09;
const plateM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .4, metalness: .3 });
const plate = new THREE.Mesh(new THREE.PlaneGeometry(.5, .25), plateM); plate.position.set(.6, 1.95, .092); MYDOOR.userData.hinge.add(plate);
const VEST = grp(HALL, 0, 0, 22);
plane(1.4, 3, pm(0xa07a54), 0, 0, 1.5, -Math.PI / 2, 0, VEST);
plane(1.4, 3, new THREE.MeshStandardMaterial({ color: 0x302018, emissive: 0xffb060, emissiveIntensity: .55 }), 0, 1.5, 3, 0, Math.PI, VEST);
plane(3, 3, pm(0xe8d8b8), -.7, 1.5, 1.5, 0, Math.PI / 2, VEST); plane(3, 3, pm(0xe8d8b8), .7, 1.5, 1.5, 0, -Math.PI / 2, VEST);
const gapGlow = new THREE.Mesh(new THREE.PlaneGeometry(1.2, .5), em(0xffc078, 3.2)); gapGlow.rotation.x = -Math.PI / 2; gapGlow.position.set(0, .005, .3); VEST.add(gapGlow);
const poolT = pix(256, 256, (g, w, h) => { const gr = g.createRadialGradient(w / 2, 0, 0, w / 2, 0, h); gr.addColorStop(0, "rgba(255,190,110,.9)"); gr.addColorStop(1, "rgba(255,190,110,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
const spill = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.6), new THREE.MeshBasicMaterial({ map: poolT, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: .55 }));
spill.rotation.x = -Math.PI / 2; spill.rotation.z = Math.PI; spill.position.set(0, .012, 21.15); HALL.add(spill);
const FEET = grp(VEST); for (const s of [-1, 1]) bx(.34, .3, .36, pm(0x050403, { roughness: 1 }), s * .2, .15, .22, FEET, false);
const KEY = grp(HALL); rb(.16, .05, .03, .015, 0xe6c35a, 0, 0, 0, KEY); rb(.1, .12, .03, .03, 0xe6c35a, .1, 0, 0, KEY); KEY.position.set(-.39, 1.2, 21.74); KEY.rotation.y = Math.PI / 2; KEY.visible = false;
// side doors with their numbers, a ceiling light every 5 m, a plant by his door
const SIDE = [];
for (let i = 0; i < 4; i++) for (const s of [-1, 1]) {
  const z = 4.2 + i * 4.6, d = doorB(HALL, s * 1.56, 0, z, -s * Math.PI / 2, 0x6a3a2a, { panel: 0x5e3426 });
  const pm2 = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .4, metalness: .3 });
  const p = new THREE.Mesh(new THREE.PlaneGeometry(.4, .2), pm2); p.position.set(0, 1.95, .12); d.add(p);
  SIDE.push({ m: pm2, n: (s < 0 ? 1 : 2) + i * 2 });
}
const FIXZ = [3, 8, 13, 18];
const FIX = FIXZ.map((z) => { const m = new THREE.Mesh(rbg(.9, .07, .9, .03), em(0xffffff, 1.2)); m.position.set(0, 2.97, z); HALL.add(m); return m; });
{ const pot = rb(.5, .55, .5, .08, 0xc8643c, 1.05, .275, 20.9, HALL); for (const [x, y, z, s] of [[0, .8, 0, .5], [.12, 1.1, .05, .38], [-.1, 1.05, -.06, .36], [0, 1.32, 0, .3]]) rb(s, s, s, .1, 0x3f9a4a, 1.05 + x, y, 20.9 + z, HALL); }
function hallFloor(n) {             // door numbers and the lift displays for floor n
  setEm(plateM, null); setMap(plateM, signTex(`${n}07`, { w: 256, h: 128, bg: "#232323", fg: "#e6c46a", font: FONT(800, 92), size: 92 }));
  SIDE.forEach((s) => setMap(s.m, signTex(`${n}0${s.n}`, { w: 256, h: 128, bg: "#232323", fg: "#e6c46a", font: FONT(800, 92), size: 92 })));
  setEm(dispOut.material, floorTexD(n));
}
function hallLights(t, warm, z0 = 0) {     // fixture 13 m flickers; light the three fixtures nearest z0
  const c = warm ? 0xffe2b8 : 0xd8ffe4;
  FIX.forEach((m, i) => { m.material.emissive.set(c); m.material.emissiveIntensity = i === 2 ? 1.3 * flick(t, 3) : 1.3; });
  const near = FIXZ.map((z, i) => [Math.abs(z - z0), i]).sort((a, b) => a[0] - b[0]).slice(0, 3);
  near.forEach(([, i], k) => pl([poolL[0], poolL[1], poolL[2]][k], 0, 2.6, FIXZ[i], (i === 2 ? flick(t, 3) : 1) * 4, c, 9));
  const i0 = near[0][1]; lamp.position.set(0, 2.9, FIXZ[i0]); lamp.target.position.set(0, 0, FIXZ[i0] + .5); lamp.color.set(c); lamp.angle = 1.15; lamp.penumbra = .8; lamp.distance = 8; lamp.decay = 1.2;
  lamp.intensity = (i0 === 2 ? flick(t, 3) : 1) * 6;
}

// ---------------------------------------------------------------- the apartment (x 60; room x -4..4, z -3.5..3.5 locally)
const APT = grp(WORLD, 60, 0, 0);
const aw = pm(0xffffff, { map: rep(aptWallT, 4, 1), roughness: .85 });
plane(8, 7, pm(0xffffff, { map: rep(woodT, 3, 3), roughness: .6 }), 0, 0, 0, -Math.PI / 2, 0, APT);
plane(8, 7, pm(0xeee6da), 0, 3, 0, Math.PI / 2, 0, APT);
plane(8, 3, aw, 0, 1.5, -3.5, 0, 0, APT); plane(7, 3, aw, -4, 1.5, 0, 0, Math.PI / 2, APT); plane(7, 3, aw, 4, 1.5, 0, 0, -Math.PI / 2, APT);
plane(.8, 3, aw, -3.6, 1.5, 3.5, 0, Math.PI, APT); plane(5.8, 3, aw, 1.1, 1.5, 3.5, 0, Math.PI, APT); plane(1.4, .45, aw, -2.5, 2.775, 3.5, 0, Math.PI, APT);
plane(1.4, 3, em(0x1a120c, .2), -2.5, 1.5, 4.6, 0, Math.PI, APT);
const ADOOR = doorB(APT, -2.5, 0, 3.5, 0, 0x7a2e2a, { panel: 0x6c2824 });
for (const z of [-3.47, 3.47]) bx(8, .14, .06, 0xf2ece0, 0, .07, z, APT);
// couch, coffee table, rug, the TV on the west wall
const couch = grp(APT, 1.0, 0, -.4, -Math.PI / 2);
rb(2.3, .45, 1.0, .1, 0xd09a3a, 0, .35, 0, couch); rb(2.3, .7, .3, .1, 0xc68e30, 0, .8, -.4, couch);
for (const s of [-1, 1]) rb(.3, .6, 1.0, .1, 0xc68e30, s * 1.15, .55, 0, couch);
for (const s of [-1, 1]) rb(.9, .18, .8, .08, 0xe2ad50, s * .5, .64, .05, couch);
plane(3.2, 2.4, pm(0x7a4a6a), -1.0, .01, -.4, -Math.PI / 2, 0, APT);
rb(1.4, .1, .8, .04, 0x8a5a3a, -1.1, .42, -.4, APT); for (const [x, z] of [[-.6, -.3], [.6, -.3], [-.6, .3], [.6, .3]]) bx(.08, .4, .08, 0x6a4430, -1.1 + x, .2, -.4 + z, APT);
rb(.5, .55, 2.4, .04, 0x3a3a42, -3.7, .28, -.4, APT);
rb(.14, 1.36, 1.76, .04, 0x18181c, -3.82, 1.42, -.4, APT);
const tvScr = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.2), new THREE.MeshBasicMaterial({ color: 0x060608 })); tvScr.position.set(-3.745, 1.42, -.4); tvScr.rotation.y = Math.PI / 2; APT.add(tvScr);
const tvStamp = new THREE.Mesh(new THREE.PlaneGeometry(1.6, .2), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false })); tvStamp.position.set(-3.74, 1.9, -.4); tvStamp.rotation.y = Math.PI / 2; APT.add(tvStamp);
// the kitchen side: table and dinner, a chair, the counter, the shoes by the door, a lamp, a window
rb(1.4, .1, 1.0, .03, 0xf0ece4, 2.4, .82, 1.6, APT); for (const [x, z] of [[-.6, -.4], [.6, -.4], [-.6, .4], [.6, .4]]) bx(.08, .8, .08, 0x6a4430, 2.4 + x, .4, 1.6 + z, APT);
{ const ch = grp(APT, 2.4, 0, .6); rb(.6, .08, .6, .03, 0x2f8f8a, 0, .5, 0, ch); rb(.6, .7, .08, .03, 0x2f8f8a, 0, .9, -.26, ch); for (const [x, z] of [[-.25, -.25], [.25, -.25], [-.25, .25], [.25, .25]]) bx(.06, .5, .06, 0x2a2a2a, x, .25, z, ch); }
cyl(.27, .25, .04, pm(0xfafafa), 2.4, .89, 1.6, 20, APT);
rb(.2, .1, .14, .04, 0xc8743a, 2.32, .95, 1.56, APT); rb(.12, .08, .12, .04, 0x5aa04a, 2.5, .94, 1.66, APT); rb(.14, .07, .1, .03, 0xf2e0a0, 2.44, .94, 1.48, APT);
bx(.04, .02, .3, 0xc8c8cc, 2.72, .88, 1.6, APT);
const STEAM = [0, 1, 2, 3, 4].map(() => { const m = new THREE.Mesh(new THREE.SphereGeometry(.03, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .25, depthWrite: false })); APT.add(m); return m; });
function steam(t) { STEAM.forEach((m, i) => { const ph = (t * .45 + i / 5) % 1; m.position.set(2.4 + Math.sin(t * 2 + i) * .05 + (i - 2) * .03, .98 + ph * .7, 1.6 + Math.cos(t * 1.7 + i) * .04); m.scale.set(.7 + ph, 1.6 + ph * 2, .7 + ph); m.material.opacity = .16 * Math.sin(Math.PI * ph); }); }
rb(.9, 1.0, 3.2, .04, 0xeee8dc, 3.55, .5, -1.7, APT); rb(.95, .06, 3.25, .02, 0x3a3a40, 3.55, 1.02, -1.7, APT);
rb(1.0, 2.2, .9, .06, 0xdfe6ea, 3.5, 1.1, -3.0, APT);
plane(1.0, .6, pm(0x3a5a6a), -1.9, .006, 2.8, -Math.PI / 2, 0, APT);
for (const s of [-1, 1]) { const sh = grp(APT, -1.9 + s * .17, 0, 2.8, .2); rb(.24, .16, .48, .06, 0xf4f4f4, 0, .08, 0, sh); bx(.25, .04, .2, 0x2fa89c, 0, .1, .05, sh); }
rb(.6, .6, .6, .05, 0x6a4a36, 2.2, .3, -2.9, APT); const ALAMP = lampB(APT, 2.2, .6, -2.9);
windowB(APT, -1.2, 1.7, -3.45, 0, 1.8, 1.4);
for (const [z, c] of [[-1.6, 0xe07a5a], [.6, 0x5a8ae0]]) { rb(.06, .8, 1.0, .02, 0x2a2a2a, 3.95, 1.9, z, APT); plane(.86, .66, pm(c), 3.91, 1.9, z, 0, -Math.PI / 2, APT); }

// ---------------------------------------------------------------- looks
Object.assign(LOOKS, {
  lift: { fog: [0x0c0e14, 8, 40], sky: null, hemi: [0xdfe8ff, 0x30343c, 1.0], sun: [0xffffff, 0, [0, 1, 0]], g: { uSat: .92, uCool: .08, uVig: .45, uGrain: .04, uCon: .06 } },
  h13: { fog: [0x08100c, 8, 30], sky: null, hemi: [0xb8e8c8, 0x18201a, .5], sun: [0xffffff, 0, [0, 1, 0]], g: { uSat: .8, uCool: .05, uVig: .55, uGrain: .05, uCon: .1 } },
  h12: { fog: [0x120c08, 8, 34], sky: null, hemi: [0xffe2c0, 0x2a2018, .7], sun: [0xffffff, 0, [0, 1, 0]], g: { uSat: .98, uWarm: .08, uVig: .45, uGrain: .04, uCon: .06 } },
  apt: { fog: [0x120c0a, 10, 30], sky: null, hemi: [0xffd8b0, 0x2a2018, .75], sun: [0xffffff, 0, [0, 1, 0]], g: { uSat: .98, uWarm: .1, uVig: .45, uGrain: .04, uCon: .06 } },
  tvroom: { fog: [0x06080e, 10, 30], sky: null, hemi: [0x7080b0, 0x0e1016, .42], sun: [0xffffff, 0, [0, 1, 0]], g: { uSat: .85, uCool: .14, uVig: .55, uGrain: .05, uCon: .1 } },
});

// ---------------------------------------------------------------- state between shots
function RESET() {
  baseReset();
  liftDoors(0); swing(MYDOOR, 0); KEY.visible = false; swing(ADOOR, 0); FEET.visible = false; spill.visible = false; gapGlow.visible = false;
  setEm(dispIn.material, floorTexD(13, "▲")); setMap(panelM, panelTex(false)); setEm(panelM, panelTex(false));
  hallFloor(13); tvScr.material = tvScr.userData.off ??= tvScr.material; tvStamp.visible = false; ALAMP.userData.shade.material.emissiveIntensity = 1.2;
  STEAM.forEach((m) => (m.visible = false)); PHONE.scale.setScalar(.45); PH_HANDS.forEach((h) => (h.visible = false));
}
const WX = (x) => 60 + x;           // apartment local x to world x
function aptLights(k = 1) { pl(PL[0], WX(2.2), 1.5, -2.6, 4 * k, 0xffb868, 9); pl(PL[1], WX(-1), 2.8, 1, 2 * k, 0xffd8a8, 10); }
function liftLights() { pl(PL[0], 0, 2.7, -1.3, 4, 0xeef4ff, 6); lamp.position.set(0, 2.9, -1.3); lamp.target.position.set(0, 0, -1.2); lamp.color.set(0xeef4ff); lamp.angle = 1.2; lamp.penumbra = .8; lamp.distance = 6; lamp.decay = 1.2; lamp.intensity = 3.5; }
function feed(t, floor) {            // the elevator camera: the twin, hood up, riding down
  liftDoors(0); setEm(dispIn.material, floorTexD(floor, "▼"));
  showB(TWIN, true); standB(TWIN, .1, -1.15, .05, t, { hp: .08 });
  feedCam.position.set(1.12, 2.8, -2.42); feedCam.lookAt(-.15, 1.0, -.7); feedCam.fov = 74; feedCam.aspect = 4 / 3; feedCam.updateProjectionMatrix();
  pl(PL[2], 0, 2.7, -1.3, 9, 0xeef4ff, 7);
  renderFeed(null, () => { showB(TWIN, false); PL[2].intensity = 0; });
  feedU.uT.value = t; tvScr.material = feedMat;
  tvStamp.visible = true; setMap(tvStamp.material, feedStamp(`CAM 02  ELEV  23:5${Math.floor(1 + t / 10) % 10}:${String(Math.floor(t * 1) % 60).padStart(2, "0")}`));
}

// ---------------------------------------------------------------- the shots
const SHOTS = {
  lift(u, d, t) {                    // inside the car: the floor display ticks past twelve
    look("lift"); liftLights();
    showB(HERO, true); standB(HERO, .3, -.85, -.04, t, { hp: -.1 }); faceB(HERO, { e: "open" });
    setEm(dispIn.material, floorTexD(u < 1.05 ? 12 : 13, "▲"));
    dispIn.material.emissiveIntensity = 1.3 + pulse(u, 1.05, .12) * 2;
    dolly([[.05, 2.82, -2.52], [.12, 1.75, 0], 60], [[.05, 2.78, -2.45], [.12, 1.8, 0], 58], u, d, t);
  },
  doors(u, d, t) {                   // the doors open on "his" hallway
    look("h13"); hallLights(t, false, 2); liftLights(); PL[0].intensity = 1.5;
    liftDoors(ss(u, .1, 1.3));
    showB(HERO, true); const st = ss(u, 1.6, 2.6);
    standB(HERO, 0, -1.4 + st * .7, 0, t, { hy: Math.sin(u * 1.3) * .25 * ss(u, .8, 1.4), hp: -.05 });
    faceB(HERO, { e: "open", b: "worry", m: "flat", look: Math.sin(u * 1.3) > .3 ? 1 : Math.sin(u * 1.3) < -.3 ? -1 : 0 });
    faceLight(HERO, 1.6);
    dolly([[0, 1.85, 5.0], [0, 1.55, -1], 44], [[0, 1.82, 4.3], [0, 1.6, -1], 44], u, d, t, .015);
  },
  hall(u, d, t) {                    // down the hallway, toward camera
    look("h13"); const z = lerp(1.2, 8.8, u / d); hallLights(t, false, z);
    showB(HERO, true); const p = walkTo(HERO, [[0, z - .01], [0, z]], .5, t, { amp: .45 });
    HERO.head.rotation.y = Math.sin(t * 1.1) * .45;
    faceB(HERO, { e: "open", b: "worry", m: "flat", look: Math.sin(t * 1.1) > .2 ? 1 : Math.sin(t * 1.1) < -.2 ? -1 : 0 });
    const wk = walkB(t * 8.5 + HERO.seed, .45); applyB(HERO, poseB({ x: 0, z, y: wk.bob, ry: 0, a: wk.a, l: wk.l, hy: Math.sin(t * 1.1) * .45, lean: .03 }));
    faceLight(HERO, 1.8);
    setCam([.4, 2.15, z + 4.8], [0, 1.45, z - 1], 42, t, .012);
  },
  door(u, d, t) {                    // his door, on the wrong floor
    look("h13"); hallLights(t, false, 19);
    showB(HERO, true); standB(HERO, .62, 20.3, -.12, t, { hy: .15 * ss(u, 1, 2) });
    dolly([[-1.05, 1.95, 15.4], [.0, 1.5, 22], 40], [[-.95, 1.9, 16.3], [.0, 1.5, 22], 38], u, d, t);
  },
  key(u, d, t) {                     // the key fits
    look("h13"); hallLights(t, false, 20);
    showB(HERO, true); applyB(HERO, poseB({ x: .29, z: 21.18, a: [[.86, .02], [.1, .05]], hp: .1 }));
    swing(MYDOOR, -ss(u, .1, d) * .45); KEY.visible = true; gapGlow.visible = true; pl(PL[2], 0, 1.3, 23.5, 5 * ss(u, .3, .8), 0xffb868, 6);
    dolly([[-1.25, 2.05, 18.4], [0, 1.35, 22.4], 40], [[-1.2, 2.0, 18.8], [0, 1.35, 22.4], 40], u, d, t);
  },
  inside(u, d, t) {                  // everything is his
    look("apt"); aptLights();
    swing(ADOOR, -.85);
    showB(HERO, true); const k = ss(u, 0, d * .8);
    const p = walkTo(HERO, [[WX(-2.5), 4.2], [WX(-1.6), 1.8]], k, t, { amp: .42 });
    HERO.head.rotation.y = Math.sin(u * 1.4) * .5 * ss(u, 1, 2);
    faceB(HERO, { e: "open", b: "worry", m: "o", look: Math.sin(u * 1.4) > .3 ? -1 : 0 });
    faceLight(HERO, 1.6);
    dolly([[WX(2.9), 2.15, -2.7], [WX(-1.7), 1.3, 2.0], 42], [[WX(2.5), 2.0, -2.3], [WX(-1.7), 1.35, 2.0], 40], u, d, t);
  },
  dinner(u, d, t) {                  // still warm
    look("apt"); aptLights();
    STEAM.forEach((m) => (m.visible = true)); steam(t);
    showB(HERO, true); applyB(HERO, poseB({ x: WX(1.25), z: 1.62, ry: Math.PI / 2, lean: .12, hp: .3, a: [[.15, .08], [.15, .08]] }));
    faceB(HERO, { e: "open", b: "worry", m: "flat" }); faceLight(HERO, 1.4, [0, 1.9, 1.2]);
    dolly([[WX(4.15), 1.95, 3.4], [WX(1.6), 1.45, 1.4], 44], [[WX(3.95), 1.9, 3.2], [WX(1.6), 1.5, 1.4], 42], u, d, t);
  },
  tv(u, d, t) {                      // the TV switches itself on
    const on = ss(u, .35, .45);
    look("tvroom"); aptLights(.35);
    const st = u > .35 && u < 1.1;
    feed(t, 13); if (u < .35) tvScr.material = tvScr.userData.off; else if (st) feedU.uStatic.value = 1;
    pl(PL[2], WX(-3.2), 1.5, -.4, on * (st ? 7 * flick(t * 3, 5, .5) : 5), 0xb8d0ff, 10);
    showB(HERO, true); const tr = ss(u, .5, 1.1);
    applyB(HERO, poseB({ x: WX(1.2), z: 1.55, ry: lerp(Math.PI / 2, Math.PI * 2 - 1.95, tr), lean: -.06 * tr, a: [[.1, .18 * tr], [.1, .18 * tr]] }));
    faceB(HERO, tr > .4 ? { e: "wide", b: "worry", m: "O" } : { e: "open", b: "worry", m: "flat" });
    setCam([WX(-1.55), 1.62, .35], [WX(1.2), 1.95, 1.5], 38, t);
  },
  feed(u, d, t, c) {                 // the elevator camera, on his TV
    look("tvroom"); aptLights(.2);
    const twelve = c.marks && c.marks.twelve ? c.marks.twelve - c.s : d * .7;
    feed(t, u < twelve - .2 ? 13 : 12);
    pl(PL[2], WX(-3.2), 1.5, -.4, 4, 0xb8d0ff, 8);
    dolly([[WX(.15), 1.42, -.4], [WX(-3.75), 1.42, -.4], 40], [[WX(-.45), 1.42, -.4], [WX(-3.75), 1.42, -.4], 40], u, d, t);
  },
  run(u, d, t) {                     // back to the elevator
    look("h13"); const z = lerp(19, 11.5, u / d); hallLights(t, false, z);
    showB(HERO, true); walkTo(HERO, [[0, z + .01], [0, z]], .5, t, { run: true, amp: .7 });
    const wk = walkB(t * 13 + 3, .7, 1); applyB(HERO, poseB({ x: 0, z, y: wk.bob, ry: Math.PI, a: wk.a, l: wk.l, lean: wk.lean }));
    faceB(HERO, { e: "wide", b: "worry", m: "O", noBlink: true }); faceLight(HERO, 1.8);
    setCam([.3, 1.3, z - 3.6], [0, 1.6, z + 1], 44, t, .05);
  },
  panel(u, d, t) {                   // only twelve buttons
    look("lift"); liftLights();
    const press = ss(u, d - .9, d - .55);
    setMap(panelM, panelTex(press > .5)); setEm(panelM, panelTex(press > .5));
    panelM.emissiveIntensity = .9 + press * .25;
    dolly([[-.55, 1.33, -.55], [1.285, 1.31, -.55], 34], [[-.3, 1.33, -.55], [1.285, 1.31, -.55], 33], u, d, t, .004);
  },
  real(u, d, t) {                    // the real twelfth floor
    look("h12"); hallFloor(12); hallLights(t, true, 3); liftLights(); PL[0].intensity = 1.2;
    setEm(dispIn.material, floorTexD(12));
    liftDoors(ss(u, .05, 1.1));
    showB(HERO, true); const k = ss(u, 1.0, 2.8);
    const wk = walkB(t * 8.5 + 3, .45 * (k > 0 && k < 1 ? 1 : 0));
    applyB(HERO, poseB({ x: 0, z: lerp(-1.3, 1.6, k), y: wk.bob, a: wk.a, l: wk.l }));
    faceB(HERO, u > 2.6 ? { e: u < 3.0 ? "closed" : "open", m: "smile" } : { e: "open", b: "worry", m: "flat" }); faceLight(HERO, 1.6);
    dolly([[.5, 1.95, 6.4], [0, 1.45, -1], 42], [[.4, 1.9, 5.7], [0, 1.5, -1], 42], u, d, t);
  },
  door2(u, d, t) {                   // 1207, and the lights are already on
    look("h12"); hallFloor(12); hallLights(t, true, 19); lamp.intensity *= .7;
    gapGlow.visible = true; spill.visible = true; pl(PL[2], 0, .4, 22.6, 4, 0xffb868, 4);
    showB(HERO, true); standB(HERO, -.56, 19.9, .3, t, { hp: .25 * ss(u, .8, 1.6) });
    faceB(HERO, { e: "open", b: "worry", m: "flat", look: 1 }); faceLight(HERO, 1.2);
    dolly([[1.3, 1.6, 15.0], [-.46, 1.3, 22], 48], [[1.26, 1.57, 15.3], [-.46, 1.29, 22], 47.5], u, d, t);
  },
  phone(u, d, t) {                   // a text from his own number
    look("h12"); hallFloor(12); hallLights(t, true, 19); lamp.intensity *= .6;
    gapGlow.visible = true; spill.visible = true; pl(PL[2], 0, .4, 22.6, 4, 0xffb868, 4);
    const buzz = bump(u, .2, .75, .05) * Math.sin(t * 90) * .012;
    PHONE.visible = true; PHONE.position.set(.15 + buzz, 1.35, 20.2); PHONE.rotation.set(.35, Math.PI + .1, 0); PH_HANDS.forEach((h) => (h.visible = true));
    setEm(phoneScr, chatTex("Me", u < .5 ? [] : [["Don't come in.", false], ["I'm already home.", false]], { time: "11:58", avatar: "#2fa89c" }));
    phoneScr.emissiveIntensity = 1.1;
    pl(PL[1], .1, 1.5, 19.6, 1.5, 0xb8c8ff, 3);
    setCam([.12, 1.68, 19.2], [.15, 1.3, 20.2], 40, t, .006);
  },
  under(u, d, t) {                   // someone on the other side
    look("h12"); hallFloor(12); hallLights(t, true, 19); lamp.intensity *= .5;
    gapGlow.visible = true; spill.visible = true; FEET.visible = true;
    const walk = ss(u, .4, 1.5); FEET.position.x = lerp(-1.4, 0, walk); FEET.position.y = 0;
    pl(PL[2], 0, .4, 22.6, 4, 0xffb868, 4);
    showB(HERO, true); standB(HERO, -.55, 20.0, .1, t);
    dolly([[.3, .1, 20.5], [0, .06, 22], 24], [[.25, .09, 20.9], [0, .06, 22], 22], u, d, t);
  },
  end(u, d, t) {                     // would you open it?
    look("h12"); hallFloor(12); hallLights(t, true, 17); lamp.intensity *= .55;
    gapGlow.visible = true; spill.visible = true; FEET.visible = true; FEET.position.x = 0;
    pl(PL[2], 0, .4, 22.6, 4, 0xffb868, 4);
    showB(HERO, true); const back = ss(u, .3, 1.2) * (1 - ss(u, 1.6, 2.3));
    standB(HERO, -.05, 19.6, Math.PI, t, { hy: back * 1.1 });
    faceB(HERO, { e: "wide", b: "worry", m: "o", look: back > .5 ? 1 : 0 }); faceLight(HERO, 2.0);
    dolly([[.45, 1.6, 14.2], [0, 2.45, 22], 44], [[.35, 1.6, 15.0], [0, 2.4, 22], 42], u, d, t);
  },
};
function TEXTURES(T) {}
