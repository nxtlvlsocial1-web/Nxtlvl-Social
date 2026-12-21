// ================================================================ BLOCK STORY 03: Don't Go Downstairs
// The house at the origin: a straight staircase (x -1..1) climbs from the hall (y 0, z -3.92..-8.5) to the upstairs
// landing (y 3, z 0..3). The kitchen opens off the hall's left wall through a wide archway (x -1.05, z -4.6..-6.6); its
// light falls through the arch onto the hall's right wall, and that is where the shadow shows. The front door is on the
// hall's end wall (z -8.5). The bedroom is its own set at x 30, the bed along its west wall.
// The thing in the kitchen is only ever a shadow on the wall or a pair of pink slippers; whoever comes in at the front
// door is a backlit silhouette. Neither ever shows a face.

// ---------------------------------------------------------------- people
const KID = makeBlock({ top: 0x86bff0, stripe: 0xf4f8ff, pants: 0x86bff0, shoe: 0xf2f2f6, skin: 0xf0c49a, hair: "short", hairC: 0x5a3a22, seed: 4, scale: .86 });
const SLIP = makeBlock({ top: 0xc8a0d8, dress: 0xb890cc, pants: 0xe6cef0, shoe: 0xff8cbc, slippers: true, skin: 0xe8b890, hair: "bun", hairC: 0x6a3a22, seed: 13 });
SLIP.faceMat.visible = false;
const MOM = makeBlock({ top: 0x2a2c34, coat: 0x2a2c34, pants: 0x1e1f26, shoe: 0x121214, skin: 0x22232a, hair: "long", hairC: 0x16161a, seed: 15 });
MOM.faceMat.visible = false;
rb(.34, .4, .16, .04, 0x2a2228, 0, -.78, .02, MOM.arm[0], true);       // her work bag
const PH_HANDS = [-1, 1].map((s) => rb(.75, .72, .75, .15, 0xf0c49a, s * .7, -.42, -.14, PHONE));

// ---------------------------------------------------------------- textures
const woodT = pix(256, 256, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = ["#8a5e3e", "#80563a", "#946646", "#86603e"][i % 4]; g.fillRect(0, i * 32, w, 32); g.fillStyle = "rgba(0,0,0,.2)"; g.fillRect(0, i * 32 + 30, w, 2); g.fillRect(((i * 97) % 200) + 20, i * 32, 2, 32); } });
const hallWallT = pix(256, 256, (g, w, h) => { g.fillStyle = "#cfd8c4"; g.fillRect(0, 0, w, h); g.fillStyle = "#c2ccb6"; for (let x = 0; x < w; x += 32) g.fillRect(x, 0, 12, h); g.fillStyle = "#b8c2aa"; for (let x = 16; x < w; x += 32) for (let y = 10; y < h; y += 40) { g.beginPath(); g.arc(x + 6, y, 3, 0, 7); g.fill(); } });
const roomWallT = pix(256, 256, (g, w, h) => {
  g.fillStyle = "#a9c4e4"; g.fillRect(0, 0, w, h); g.fillStyle = "#f6f0d8";
  for (let k = 0; k < 14; k++) { const x = hash(k * 5) * w, y = hash(k * 11) * h, r = 5 + hash(k) * 4; g.beginPath(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 - Math.PI / 2, rr = i % 2 ? r * .45 : r; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); g.fill(); }
});
const tileT = checkTex("#e8e2d2", "#cfc6b0", 8);
const rugT = pix(256, 256, (g, w, h) => { g.fillStyle = "#7a3442"; g.fillRect(0, 0, w, h); g.strokeStyle = "#e6c27a"; g.lineWidth = 6; g.strokeRect(14, 14, w - 28, h - 28); g.strokeStyle = "#5a2432"; g.lineWidth = 10; g.strokeRect(34, 34, w - 68, h - 68); });
const quiltT = pix(256, 256, (g, w, h) => { const C = ["#f2a65a", "#f6d26a", "#7ac7a6", "#f08a8a"]; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.fillStyle = C[(i + j * 3) % 4]; g.fillRect(i * 64, j * 64, 64, 64); g.fillStyle = "rgba(255,255,255,.25)"; g.fillRect(i * 64 + 6, j * 64 + 6, 52, 4); } });
const photoT = (seed) => pix(128, 160, (g, w, h) => { g.fillStyle = "#f4efe2"; g.fillRect(0, 0, w, h); g.fillStyle = ["#9ac4e8", "#f0c890", "#b8e0b0"][seed % 3]; g.fillRect(12, 12, w - 24, h - 40); g.fillStyle = "#f0c49a"; for (const [x, s] of [[44, 1], [84, .8]]) { g.fillRect(x - 14 * s, 96 - 46 * s, 28 * s, 26 * s); g.fillRect(x - 18 * s, 96 - 20 * s, 36 * s, 34 * s); } });

// ---------------------------------------------------------------- the house: stairs, hall, kitchen, front door
const H1 = 3.0, NST = 14, RISE = H1 / NST, RUN = .28, SB = -NST * RUN;          // SB = -3.92: the foot of the stairs
const stairY = (z) => clamp((z - SB) / -SB) * H1;
const HOUSE = grp(WORLD);
const wood = pm(0xffffff, { map: rep(woodT, 2, 2), roughness: .6 });
for (let i = 0; i < NST; i++) {
  const hh = (i + 1) * RISE, z = SB + (i + .5) * RUN;
  bx(2.0, hh, RUN, wood, 0, hh / 2, z, HOUSE);
  bx(1.3, .025, RUN + .01, 0x6a2e3a, 0, hh + .012, z, HOUSE, false);
  bx(2.04, .05, .05, 0x5a3a26, 0, hh - .02, z + RUN / 2 - .02, HOUSE, false);
}
const hallM = pm(0xffffff, { map: rep(hallWallT, 3, 3), roughness: .85 });
// the stairwell walls (x -1.05 and 1.05, up to the upstairs ceiling at 5.8); the left one is boxes so it blocks light
bx(.1, 5.8, 7.2, hallM, -1.05, 2.9, -.6, HOUSE); bx(.1, 5.8, 6.92, hallM, 1.05, 2.9, -.46, HOUSE);
// the entry at the foot of the stairs (x -1.05..3, z -3.92..-6.4): the kitchen arch in its left wall (z -6.0..-4.2),
// the wall that faces the stairs (z -6.4), where the kitchen light lands, the front door in its right wall (x 3)
bx(.1, 3.0, .4, hallM, -1.05, 1.5, -6.2, HOUSE); bx(.1, .1, 1.8, hallM, -1.05, 2.95, -5.1, HOUSE);
for (const z of [-4.2, -6.0]) bx(.16, 2.9, .14, 0xf1ece0, -1.05, 1.45, z, HOUSE);
bx(.16, .1, 1.94, 0xf1ece0, -1.05, 2.9, -5.1, HOUSE, false);
const EWALL = bx(4.2, 3.0, .1, hallM, .975, 1.5, -6.45, HOUSE);
bx(1.95, 3.0, .1, hallM, 2.025, 1.5, -3.87, HOUSE);
bx(.1, 3.0, .63, hallM, 3.05, 1.5, -4.235, HOUSE); bx(.1, 3.0, .35, hallM, 3.05, 1.5, -6.225, HOUSE); bx(.1, .3, 1.5, hallM, 3.05, 2.85, -5.3, HOUSE);
bx(4.1, .12, .04, 0xf1ece0, .975, .06, -6.39, HOUSE, false);
// floors and ceilings
plane(4.1, 2.5, pm(0xffffff, { map: rep(woodT, 3, 2), roughness: .6 }), .975, 0, -5.16, -Math.PI / 2, 0, HOUSE);
plane(2.4, 1.4, pm(0xffffff, { map: rugT, roughness: .9 }), 1.0, .006, -5.15, -Math.PI / 2, 0, HOUSE);
bx(4.1, .25, 2.5, 0xe8e4dc, .975, 3.125, -5.17, HOUSE);
bx(2.0, .2, 3.0, wood, 0, 2.9, 1.5, HOUSE); bx(1.3, .025, 2.9, 0x6a2e3a, 0, 3.012, 1.5, HOUSE, false);
plane(2.1, 7.0, pm(0xe8e4dc), 0, 5.8, -.5, Math.PI / 2, 0, HOUSE);
plane(2.1, 2.8, hallM, 0, 4.4, -3.92, 0, 0, HOUSE);
// the upstairs landing: my door at the end, a moonlit window, a night light
const BRDOOR = doorB(HOUSE, 0, 3.0, 2.95, Math.PI, 0xf4f0e6, { panel: 0xeae4d6 });
plane(2.0, 2.8, pm(0x0c0e18), 0, 4.4, 3.9, 0, Math.PI, HOUSE); for (const s of [-1, 1]) bx(.25, 2.8, .1, hallM, s * .875, 4.4, 3.0, HOUSE);
bx(2.0, .1, .1, hallM, 0, 5.75, 3.0, HOUSE);
windowB(HOUSE, -.9, 4.4, 1.5, Math.PI / 2, 1.0, 1.0);
const NITE = new THREE.Mesh(rbg(.16, .12, .04, .02), em(0xffd27a, 1.6)); NITE.position.set(.98, 3.35, 2.4); NITE.rotation.y = -Math.PI / 2; HOUSE.add(NITE);
// family photos up the stair wall, coat hooks and a coat by the front door, the entry light (off)
[[-.3, 2.3, 0], [-1.6, 3.2, 1], [-2.9, 4.1, 2]].forEach(([z, y, k]) => { rb(.06, .66, .54, .02, 0x5a3a26, 1.0, y + 1.0, z, HOUSE, false); plane(.44, .56, pm(0xffffff, { map: photoT(k) }), .965, y + 1.0, z, 0, -Math.PI / 2, HOUSE); });
for (const x of [2.2, 2.6]) rb(.06, .06, .16, .02, 0x8a8a8a, x, 1.9, -3.95, HOUSE, false);
rb(.4, .9, .12, .06, 0x6a4a5a, 2.4, 1.4, -4.0, HOUSE);
cyl(.22, .22, .06, pm(0xf4f0e6), 1.0, 2.95, -5.1, 16, HOUSE);
// the front door, the porch outside under the night sky
const FRONT = doorB(HOUSE, 3.05, 0, -5.3, -Math.PI / 2, 0x3a5a7a, { panel: 0x34506e });
plane(12, 12, pm(0x2a2c30, { roughness: .95 }), 9.0, -.01, -5.3, -Math.PI / 2, 0, HOUSE);
bx(2.0, .12, 3.0, 0x8a8478, 4.1, .06, -5.3, HOUSE);
const NIGHT = new THREE.Mesh(new THREE.PlaneGeometry(14, 8), new THREE.MeshBasicMaterial({ map: nightSky, fog: false })); NIGHT.position.set(12, 3.0, -5.3); NIGHT.rotation.y = -Math.PI / 2; HOUSE.add(NIGHT);
const PORCH = new THREE.Mesh(rbg(.12, .3, .22, .04), em(0xbfd6ff, 1.8)); PORCH.position.set(3.15, 2.3, -6.3); HOUSE.add(PORCH);
for (const [x, z, s] of [[7.5, -8.5, 1.2], [8.0, -2.5, 1], [9.5, -6.0, .9]]) { bx(.25, 1.4 * s, .25, 0x2a2018, x, .7 * s, z, HOUSE); rb(1.4 * s, 1.4 * s, 1.4 * s, .2, 0x15261c, x, 1.9 * s, z, HOUSE); }
// the kitchen (x -6.05..-1.05, z -1.6..-6.4): tiles, cabinets on the far wall, the fridge, a table with pancakes
const KIT = grp(HOUSE);
plane(5.0, 4.8, pm(0xffffff, { map: rep(tileT, 5, 5), roughness: .5 }), -3.55, 0, -4.0, -Math.PI / 2, 0, KIT);
plane(5.0, 4.8, pm(0xf0ece2), -3.55, 3.0, -4.0, Math.PI / 2, 0, KIT);
const kitW = pm(0xf2e6c6, { roughness: .8 });
plane(5.0, 3.0, kitW, -3.55, 1.5, -6.4, 0, 0, KIT); plane(5.0, 3.0, kitW, -3.55, 1.5, -1.6, 0, Math.PI, KIT); plane(4.8, 3.0, kitW, -6.05, 1.5, -4.0, 0, Math.PI / 2, KIT);
rb(.7, 1.0, 4.4, .03, 0x7ab0a0, -5.65, .5, -4.0, KIT); rb(.76, .06, 4.5, .02, 0xe8e2d4, -5.65, 1.03, -4.0, KIT);
rb(.5, .8, 4.4, .03, 0x7ab0a0, -5.75, 2.3, -4.0, KIT);
rb(.9, 2.4, .9, .08, 0xf4f4f0, -5.5, 1.2, -5.9, KIT);
rb(1.0, .08, 1.0, .03, 0xa87a52, -4.2, .9, -5.7, KIT); for (const [x, z] of [[-4.6, -6.1], [-3.8, -6.1], [-4.6, -5.3], [-3.8, -5.3]]) bx(.07, .86, .07, 0xa87a52, x, .45, z, KIT);
cyl(.26, .26, .03, pm(0xf8f8f8), -4.2, .955, -5.7, 16, KIT); for (let i = 0; i < 4; i++) cyl(.2, .2, .045, pm(0xe0a055), -4.2, .99 + i * .05, -5.7, 16, KIT);

// the shadow on the entry wall: a blocky woman in profile with her hair in a bun, one arm free to wave me down.
// It is drawn, not cast, so it keeps its shape: it only ever appears inside the kitchen light.
function silTex(arm) {                             // body and arm drawn together, so they darken the wall once
  const q = Math.round(arm * 20);
  return txt(`sil|${q}`, 448, 640, (g) => {
    g.filter = "blur(5px)"; g.fillStyle = "#000"; const R = (x, y, ww, hh, r) => { g.beginPath(); g.roundRect(x, y, ww, hh, r); g.fill(); };
    R(52, 20, 160, 166, 26); g.beginPath(); g.arc(46, 78, 38, 0, 7); g.fill();
    R(68, 178, 126, 236, 18); R(52, 360, 158, 96, 16); R(76, 440, 112, 182, 12); R(70, 596, 160, 30, 12);
    g.save(); g.translate(132, 206); g.rotate(-q / 20); R(-46, -14, 92, 250, 26); g.restore();
  });
}
const SILM = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: .84, depthWrite: false });
const SIL = grp(HOUSE, .4, 0, -6.385);
plane(1.94, 2.77, SILM, .416, 1.385, 0, 0, 0, SIL);
const shM = (map) => new THREE.MeshBasicMaterial({ map, color: 0x000000, transparent: true, opacity: .7, depthWrite: false });
const floorShT = pix(64, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(.3, "rgba(0,0,0,1)"); gr.addColorStop(.7, "rgba(0,0,0,1)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
const FLSH = plane(.62, 1, shM(floorShT), 0, .008, 0, -Math.PI / 2, 0, HOUSE);
function shadowAt(x, k = 1, grow = 1, arm = 0) {   // the shadow, centred at x on the entry wall, with its streak across the floor
  SIL.visible = FLSH.visible = k > 0; SIL.position.x = x; SIL.scale.set(1, grow, 1); setMap(SILM, silTex(arm));
  SILM.opacity = .84 * k; FLSH.material.opacity = .7 * k;
  const ax = -1.05, az = -5.25, bz = -6.38, L = Math.hypot(x - ax, bz - az);
  FLSH.position.set((ax + x) / 2, .008, (az + bz) / 2); FLSH.scale.set(1, L, 1); FLSH.rotation.set(-Math.PI / 2, 0, Math.atan2(x - ax, az - bz));
}

// ---------------------------------------------------------------- the bedroom (x 30): bed on the west wall, door on the south wall
const BR = grp(WORLD, 30, 0, 0);
const roomM = pm(0xffffff, { map: rep(roomWallT, 3, 2), roughness: .85 });
plane(5.0, 5.7, pm(0xffffff, { map: rep(woodT, 3, 3), roughness: .6 }), 0, 0, -.35, -Math.PI / 2, 0, BR);
plane(5.0, 5.7, pm(0xe8e4dc), 0, 3.0, -.35, Math.PI / 2, 0, BR);
plane(5.0, 3.0, roomM, 0, 1.5, -3.2, 0, 0, BR); plane(5.7, 3.0, roomM, -2.5, 1.5, -.35, 0, Math.PI / 2, BR); plane(5.7, 3.0, roomM, 2.5, 1.5, -.35, 0, -Math.PI / 2, BR);
plane(3.3, 3.0, roomM, -.85, 1.5, 2.5, 0, Math.PI, BR); plane(.55, 3.0, roomM, 2.22, 1.5, 2.5, 0, Math.PI, BR); plane(1.4, .34, roomM, 1.4, 2.83, 2.5, 0, Math.PI, BR);
const RDOOR = doorB(BR, 1.4, 0, 2.5, Math.PI, 0xf4f0e6, { panel: 0xeae4d6 });
plane(3.0, 3.0, hallM, 1.4, 1.5, 4.2, 0, Math.PI, BR); plane(3.0, 1.7, pm(0x5a3a26, { map: rep(woodT, 2, 1) }), 1.4, .002, 3.35, -Math.PI / 2, 0, BR);
plane(1.7, 3.0, hallM, -.1, 1.5, 3.35, 0, Math.PI / 2, BR); plane(1.7, 3.0, hallM, 2.9, 1.5, 3.35, 0, -Math.PI / 2, BR); plane(3.0, 1.7, pm(0xe8e4dc), 1.4, 3.0, 3.35, Math.PI / 2, 0, BR);
windowB(BR, .6, 1.8, -3.1, 0, 1.5, 1.3);
// the bed: four legs, rails, slats underneath (seen from below), the mattress, a quilt that hangs over the open side
const BU = .95;                                            // the underside of the bed: the kid fits under it, lying down
for (const [x, z] of [[-2.38, -1.68], [.22, -1.68], [-2.38, -.02], [.22, -.02]]) bx(.12, BU + .1, .12, 0x7a5236, x, (BU + .1) / 2, z, BR);
bx(2.72, .12, .08, 0x7a5236, -1.08, BU + .06, -.02, BR); bx(2.72, .12, .08, 0x7a5236, -1.08, BU + .06, -1.68, BR);
plane(2.6, 1.62, pm(0x3a2a20, { roughness: .9, side: DS }), -1.08, BU + .02, -.85, Math.PI / 2, 0, BR);
for (let i = 0; i < 7; i++) bx(.12, .04, 1.62, 0x5a3e2a, -2.2 + i * .38, BU + .0, -.85, BR, false);
rb(2.66, .3, 1.62, .08, 0xf2f2ee, -1.08, BU + .27, -.85, BR);
const quilt = pm(0xffffff, { map: rep(quiltT, 2, 1), roughness: .85 });
rb(1.95, .14, 1.78, .06, quilt, -.68, BU + .48, -.85, BR);
const FLAP = bx(1.95, .62, .07, quilt, -.68, BU + .14, .06, BR);
rb(.14, 1.7, 1.82, .05, 0x8a5e3e, -2.48, .85, -.85, BR);
rb(.56, .22, 1.2, .1, 0xffffff, -2.08, BU + .52, -.85, BR);
const LEGS_UNDER = grp(BR);                                // the kid's legs under the quilt, while sitting up in bed
rb(1.0, .3, .7, .14, quilt, -1.2, BU + .62, -.85, LEGS_UNDER);
// the nightstand and its lamp (off), a toy shelf, a little rug, star stickers glowing on the ceiling
rb(.6, .7, .6, .05, 0xd8b890, -2.1, .35, .5, BR); const NLAMP = lampB(BR, -2.1, .7, .5);
rb(.9, .06, .3, .02, 0xd8b890, 2.2, 1.6, -1.6, BR); rb(.24, .26, .2, .05, 0xf08a8a, 2.2, 1.76, -1.75, BR); rb(.2, .2, .2, .05, 0x7ac7a6, 2.2, 1.73, -1.35, BR);
plane(1.6, 1.0, pm(0xffffff, { map: rugT, roughness: .9 }), .9, .005, .9, -Math.PI / 2, 0, BR);
const GLOWST = new THREE.MeshBasicMaterial({ color: 0xbfffd8, fog: false });
for (let k = 0; k < 12; k++) { const m = new THREE.Mesh(GEO.star ??= new THREE.CircleGeometry(.04, 5), GLOWST); m.position.set(-2.0 + hash(k * 3) * 4, 2.99, -2.8 + hash(k * 7) * 4.5); m.rotation.x = Math.PI / 2; BR.add(m); }

// ---------------------------------------------------------------- looks
Object.assign(LOOKS, {
  room: { fog: [0x070912, 8, 30], sky: null, hemi: [0x5a6aa8, 0x0c0e16, .42], sun: [0x8ea8ff, .45, [-.2, .8, .9]], g: { uSat: .9, uCool: .12, uVig: .5, uGrain: .05, uCon: .08 }, bloom: .6 },
  under: { fog: [0x050608, 4, 14], sky: null, hemi: [0x4a5a90, 0x08080c, .3], sun: [0x8ea8ff, 0, [0, 1, 0]], g: { uSat: .9, uCool: .1, uVig: .62, uGrain: .06, uCon: .1 }, bloom: .6 },
  hall: { fog: [0x08080c, 10, 34], sky: null, hemi: [0x5a6490, 0x0a0a10, .3], sun: [0x8ea8ff, 0, [0, 1, 0]], g: { uSat: .92, uCool: .06, uVig: .52, uGrain: .05, uCon: .08 }, bloom: .55 },
});

// ---------------------------------------------------------------- state between shots
function RESET() {
  baseReset();
  GY = (x, z) => (x > 20 ? 0 : z >= 0 ? H1 : z <= SB ? 0 : stairY(z));
  swing(FRONT, 0); swing(BRDOOR, -.55); swing(RDOOR, .12); FLAP.visible = true; LEGS_UNDER.visible = false;
  PHONE.scale.setScalar(.3); PH_HANDS.forEach((h) => (h.visible = false)); phoneScr.emissiveIntensity = 1.15;
  NLAMP.userData.shade.material.emissiveIntensity = 0; SLIP.base.scale.setScalar(1); shadowAt(0, 0); KID.leg.forEach((l) => (l.visible = true));
}
// the kitchen light: a low spotlight behind the arch, so whatever stands in the kitchen throws its shadow on the hall wall
function kitchen(k = 1) {
  lamp.position.set(-4.4, 2.1, -2.4); lamp.target.position.set(.6, 1.2, -6.4); lamp.color.set(0xffc27a); lamp.angle = .62; lamp.penumbra = .3; lamp.distance = 14; lamp.decay = .9;
  lamp.intensity = 34 * k;
  pl(poolL[0], -3.4, 2.5, -4.6, 3.0 * k, 0xffc27a, 3.6);
}
function moon(k = 1) { pl(poolL[1], -.2, 5.0, 1.5, 3.2 * k, 0x8ea8ff, 9); pl(poolL[2], 2.0, 2.4, -4.6, .7 * k, 0x6a7ab8, 5); }
function holdPhone(F, t, msgs, o = {}) {           // the phone in the kid's hand, its screen toward the face, glowing on it
  F.head.getWorldPosition(V); const ry = F.base.rotation.y;
  PHONE.visible = true; PHONE.scale.setScalar(.3);
  PHONE.position.set(V.x + Math.sin(ry) * .42, V.y + .02 + (o.dy ?? 0), V.z + Math.cos(ry) * .42);
  V.y += .25; PHONE.lookAt(V);
  setEm(phoneScr, chatTex("Mom", msgs, { time: o.time ?? "3:12", avatar: "#e57a9a", typing: o.typing }));
  const lb = o.lb ?? .18; pl(PL[0], PHONE.position.x - Math.sin(ry) * lb, PHONE.position.y + .12 + (o.ly ?? 0), PHONE.position.z - Math.cos(ry) * lb, 1.3 * (o.k ?? 1), 0xbcd4ff, 1.6);
}
function closePhone(p, eye, msgs, o = {}) {        // a close-up on the phone in both hands, seen from the kid's eyes
  PHONE.visible = true; PHONE.scale.setScalar(o.scale ?? .45); PH_HANDS.forEach((h) => (h.visible = true));
  const buzz = (o.buzz ?? 0) * Math.sin(NOW * 90) * .012;
  PHONE.position.set(p[0] + buzz, p[1], p[2]); PHONE.lookAt(...eye); PHONE.rotateX(o.tilt ?? 0);
  setEm(phoneScr, chatTex("Mom", msgs, { time: o.time, avatar: "#e57a9a", typing: o.typing }));
  phoneScr.emissiveIntensity = 1.1;
  pl(PL[0], (p[0] + eye[0]) / 2, (p[1] + eye[1]) / 2 + .1, (p[2] + eye[2]) / 2, 1.2, 0xbcd4ff, 2.2);
}
function doorLight(k) {                            // the hall light coming in at my bedroom door
  lamp.position.set(31.4, 2.2, 4.0); lamp.target.position.set(30.6, 0, .9); lamp.color.set(0xffc27a); lamp.angle = .55; lamp.penumbra = .6; lamp.distance = 9; lamp.decay = 1; lamp.intensity = k * 2.2;
  pl(PL[1], 31.4, 1.5, 3.4, 2.0, 0xffc27a, 4); pl(PL[2], 30.6, .9, 1.6, 2.4 * k / 7, 0xffc89a, 3.2);
  rim.position.set(29.5, .55, .1); rim.color.set(0xffe2d2); rim.intensity = 1.4 * k / 7; rim.distance = 2.4;
}
const underFill = (k) => { fill.position.set(29.55, .62, -.25); fill.intensity = k; fill.distance = 1.8; };
// lying on the tummy under the bed, head up, looking out at the room; (x, zf) is where the face is
function underB(F, x, zf, t, o = {}) {
  F.tilt.rotation.x = Math.PI / 2;
  const br = Math.sin(t * 2.4 + F.seed) * .5 + .5;
  applyB(F, poseB({ x, y: .2, z: zf - 1.72, ry: 0, abs: true, hp: -Math.PI / 2 + (o.hp ?? 0), hy: o.hy ?? 0, hr: o.hr ?? 0, a: [[3.3, .12], [3.3, .12]], l: [0, 0] }));
  F.body.position.z = br * .01;
}
const M1 = ["Come downstairs. I made pancakes.", false], M2 = ["I'm still at work.", false], M3 = ["Whoever is in the kitchen, don't answer.", false];
const M4b = ["I'm home.", false], M5 = ["Where are you?", false];
const BED_X = 29.2, FACE_Z = -1.0;                 // the kid's face, under the bed
const SLIP_AT = [29.95, .85];                      // where the slippers stop, right by the bed

// ---------------------------------------------------------------- the shots
const SHOTS = {
  text1(u, d, t) {                   // 3:12 AM, a text from mom
    look("room"); LEGS_UNDER.visible = true;
    if (u < 3.0) {
      showB(KID, true); KID.leg.forEach((l) => (l.visible = false));
      applyB(KID, poseB({ x: 28.25, z: -.85, ry: Math.PI / 2, y: BU + .3 + .2 - LEG * KID.sc, abs: true, lean: -.12, hp: .34, a: [[.95, .16], [.95, .16]], l: [Math.PI / 2, Math.PI / 2] }));
      faceB(KID, { e: "open", b: "up", m: "o" });
      holdPhone(KID, t, u < 1.3 ? [] : [M1], { typing: u < 1.3, k: .32, dy: -.32, ly: .16, lb: .04 });
      fill.position.set(29.9, 1.9, .5); fill.intensity = .8; fill.distance = 3.2;
      dolly([[32.2, 2.75, 2.2], [28.45, 2.0, -.85], 42], [[31.85, 2.7, 1.9], [28.45, 2.05, -.85], 40], u, 3.0, t);
    } else {
      closePhone([28.95, 2.05, -.85], [28.05, 2.5, -.85], u < 3.35 ? [] : [M1], { time: "3:12", typing: u < 3.35, tilt: .1 });
      setCam([28.0, 2.52, -.85], [28.95, 2.02, -.85], 40, t, .004);
    }
  },
  landing(u, d, t) {                 // the kitchen light was on; somebody humming down there
    look("hall"); kitchen(1); moon(1);
    const w = ss(u, 1.0, 3.3); shadowAt(lerp(-1.4, 2.8, w), w > 0 && w < 1 ? 1 : 0, 1 + Math.abs(Math.sin(t * 8.5)) * .015);
    pl(PL[2], 0, 4.4, -1.6, 1.2, 0x8ea8ff, 6);
    dolly([[.1, 5.35, 2.7], [.4, 1.4, -6.4], 44], [[.1, 5.25, 2.35], [.4, 1.4, -6.4], 42], u, d, t);
  },
  stairs(u, d, t) {                  // halfway down, the phone buzzes again
    look("hall"); kitchen(1); moon(1);
    showB(KID, true);
    const k = ss(u, 0, 1.55), p = walkTo(KID, [[-.25, .1], [-.2, -1.9]], k, t, { amp: .3, hp: .25 });
    const lift = ss(u, 1.55, 1.95);
    if (k >= 1) standB(KID, -.2, -1.9, Math.PI, t, { hp: .25 + lift * .35, a: [[.04 + lift * .9, .08], [.04 + lift * .9, .08]] });
    faceB(KID, lift > .5 ? { e: "wide", b: "up", m: "o" } : { e: "open", b: "worry", m: "flat" });
    if (lift > .02) holdPhone(KID, t, [M1], { dy: -.32 + (1 - lift) * -.3, k: lift * 1.4, time: "3:14" });
    pl(PL[1], .4, 1.0, -4.6, 1.6, 0xffc27a, 5); pl(PL[2], 0, 4.4, -1.0, 1.0, 0x8ea8ff, 6);
    fill.position.set(.6, 3.6, -3.6); fill.intensity = 1.2; fill.distance = 4.5;
    dolly([[.55, 2.25, -4.6], [-.2, 3.2, -1.2], 42], [[.5, 2.35, -4.35], [-.2, 3.05, -1.9], 40], u, d, t);
  },
  text2(u, d, t) {                   // mom: I'm still at work. whoever is in the kitchen, don't answer
    look("hall"); kitchen(1); moon(1);
    const n = u < .45 ? 1 : u < 1.6 ? 2 : 3;
    closePhone([-.2, 2.78, -2.55], [-.2, 3.42, -1.75], [M1, M2, M3].slice(0, n), { time: "3:14", buzz: bump(u, .2, .7, .05) + bump(u, 1.55, 2.0, .05), tilt: .05 });
    setCam([-.2, 3.45, -1.72], [-.2, 2.76, -2.57], 40, t, .004);
  },
  stop(u, d, t) {                    // the humming stopped
    look("hall"); kitchen(1 - .25 * ss(u, .2, .9)); moon(1);
    showB(KID, true); standB(KID, -.2, -1.9, Math.PI, t, { hp: .05 });
    faceB(KID, { e: "wide", b: "worry", m: "flat", noBlink: true });
    pl(PL[1], .3, 2.2, -3.6, 1.8 * (1 - .3 * ss(u, .2, .9)), 0xffc27a, 4);
    fill.position.set(.4, 3.5, -3.2); fill.intensity = .9; fill.distance = 3;
    dolly([[.32, 2.72, -4.05], [-.2, 3.22, -1.9], 50], [[.3, 2.76, -3.8], [-.2, 3.22, -1.9], 48], u, d, t);
  },
  shadow(u, d, t) {                  // it called my name, in her voice: her shadow on the wall, too tall, waving me down
    look("hall"); kitchen(1); moon(1);
    const k = ss(u, .2, 1.4), wave = ss(u, 2.7, 3.1) * (1.15 + .35 * Math.sin((u - 2.7) * 5.5));
    shadowAt(lerp(-1.3, .35, k), k > 0 ? 1 : 0, 1 + .14 * ss(u, 1.0, 4.6) + (k < 1 ? Math.abs(Math.sin(t * 8.5)) * .015 : 0), wave);
    pl(PL[2], 0, 4.4, -1.0, 1.0, 0x8ea8ff, 6);
    dolly([[.3, 3.12, -1.45], [.7, 1.5, -6.4], 46], [[.28, 3.05, -1.85], [.7, 1.55, -6.4], 44], u, d, t);
  },
  runup(u, d, t) {                   // I ran back up
    look("hall"); kitchen(1); moon(1);
    showB(KID, true); walkTo(KID, [[-.1, -2.4], [-.1, .9]], clamp(u / d) * .65, t, { run: 1, amp: .5 });
    faceB(KID, { e: "wide", b: "worry", m: "O", noBlink: true });
    fill.position.set(.4, 4.6, 1.4); fill.intensity = 1.6; fill.distance = 5;
    setCam([.55, 4.75, 2.45], [-.1, 3.75, -1.2], 46, t, .02);
  },
  hide(u, d, t) {                    // and hid under my bed
    look("room");
    showB(KID, true); const k = ss(u, 0, .85);
    underB(KID, BED_X, lerp(.9, FACE_Z, k), t, { hp: .15 * (1 - k) });
    faceB(KID, { e: "wide", b: "worry", m: "O", noBlink: true });
    fill.position.set(30.2, .9, 1.4); fill.intensity = 1.0; fill.distance = 3.5; doorLight(6);
    setCam([30.25, .55, 1.55], [29.25, .5, -.6], 46, t, .012);
  },
  slippers(u, d, t) {                // slow footsteps; her pink slippers stop right by my bed
    look("under"); doorLight(7);
    swing(RDOOR, .12 + .4 * ss(u, 1.2, 2.2));
    if (u < 1.75) {                  // me, under the bed, holding my breath
      showB(KID, true); underB(KID, BED_X, FACE_Z, t, { hy: .12 });
      faceB(KID, { e: "wide", b: "worry", m: "flat", noBlink: true, look: 1 });
      underFill(.75); FLAP.visible = false;
      setCam([29.22, .56, 1.75], [29.2, .5, -1.0], 40, t, .003);
    } else {                         // what I could see from under there
      showB(SLIP, true);
      const k = ss(u, 1.9, 3.75);
      walkTo(SLIP, [[31.35, 3.0], [31.0, 1.6], SLIP_AT], k, t, { amp: .32 });
      if (k >= 1) standB(SLIP, ...SLIP_AT, lerp(face(31.0, 1.6, ...SLIP_AT), Math.PI, ss(u, 3.8, 4.6)), t);
      setCam([BED_X, .42, FACE_Z + .02], [30.1, .3, 1.5], 46, t, .003);
    }
  },
  text3(u, d, t) {                   // my phone lit up. mom: I'm home. where are you?
    look("under"); doorLight(7); swing(RDOOR, .52);
    showB(SLIP, true); standB(SLIP, ...SLIP_AT, Math.PI, t);
    if (u < 1.15) {                  // the glow under the bed, the slippers still there
      pl(PL[0], 29.1, .35, -.6, 2.2 * ss(u, .15, .3), 0xbcd4ff, 2.4);
      setCam([BED_X, .42, FACE_Z + .02], [30.1, .3, 1.5], 46, t, .003);
    } else {
      const n = u < 1.5 ? 0 : u < 2.1 ? 1 : 2;
      closePhone([29.2, .36, -.05], [BED_X, .52, FACE_Z - .05], [M3, M4b, M5].slice(0, 1 + n), { time: "3:16", buzz: bump(u, 1.45, 1.8, .05) + bump(u, 2.05, 2.4, .05) });
      setCam([BED_X, .54, FACE_Z - .08], [29.2, .34, -.05], 40, t, .003);
    }
  },
  front(u, d, t) {                   // downstairs, the front door opened
    look("hall"); kitchen(1); moon(1);
    const o = ss(u, .35, 1.6); swing(FRONT, o * .8);
    showB(MOM, true); standB(MOM, 3.95 - o * .35, -5.3, -Math.PI / 2, t, { a: [[.08, .1], [.04, .06]] });
    headL.position.set(7.5, 2.4, -5.3); headL.target.position.set(.5, 0, -5.3); headL.color.set(0xa8c0ff); headL.angle = .5; headL.penumbra = .6; headL.distance = 14; headL.intensity = 14 * o;
    pl(PL[1], 3.7, 2.4, -6.3, 2.5, 0xbfd6ff, 4);
    dolly([[-.95, 1.7, -4.45], [3.05, 1.5, -5.3], 52], [[-.85, 1.68, -4.55], [3.05, 1.5, -5.3], 50], u, d, t);
  },
  both(u, d, t) {                    // and both of them called my name
    look("under"); doorLight(6); swing(RDOOR, .52); FLAP.visible = false;
    showB(SLIP, true); standB(SLIP, ...SLIP_AT, Math.PI, t);
    showB(KID, true);
    const lk = u < 2.4 ? 0 : u < 2.75 ? -1 : 1;
    underB(KID, BED_X, FACE_Z, t, { hy: lk * .22 });
    faceB(KID, { e: "wide", b: "worry", m: "wavy", noBlink: true, look: lk });
    underFill(.85);
    dolly([[29.2, .56, 2.1], [29.25, .5, -1.0], 40], [[29.2, .55, 1.8], [29.25, .5, -1.0], 38], u, d, t, .004);
  },
  end(u, d, t) {                     // which one would you answer?
    look("under"); doorLight(6); swing(RDOOR, .52); FLAP.visible = false;
    showB(SLIP, true); standB(SLIP, ...SLIP_AT, Math.PI, t);
    showB(KID, true);
    const lk = Math.sin(u * 1.6) > .35 ? 1 : Math.sin(u * 1.6) < -.35 ? -1 : 0;
    underB(KID, BED_X, FACE_Z, t, { hy: lk * .18 });
    faceB(KID, { e: "wide", b: "worry", m: "flat", noBlink: true, look: lk });
    underFill(.85);
    dolly([[29.2, .55, 1.8], [29.25, .5, -1.0], 38], [[29.2, .54, 1.45], [29.25, .5, -1.0], 36], u, d, t, .003);
  },
};
function TEXTURES(T) {}
