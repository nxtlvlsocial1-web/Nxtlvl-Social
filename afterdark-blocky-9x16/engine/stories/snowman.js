// ================================================================ BLOCK STORY 06: The Snowman
// A one-storey house whose front (z 0) faces a snowy yard and the road (z 16..22). My bedroom is the east end of the house
// (x .2..5.8, z -5..-.2, ceiling 3.2) with its window in the front wall (x 1.65..3.15, y 1.0..2.3); the front door and the
// porch are at x -2.6, the living-room window at x -5.4. The snowman moves each night: by the road (Monday), the middle of
// the yard (Tuesday), right under my window (Wednesday). Whatever came inside is never seen: a puddle, a carrot, two coals,
// a trail of water to the closet.

// ---------------------------------------------------------------- people
const KID = makeBlock({ top: 0x6a9ad8, stripe: 0xf4f0e6, pants: 0x6a9ad8, shoe: 0xf2f2f6, skin: 0xf0c49a, hair: "short", hairC: 0x5a3a22, seed: 61, scale: .86 });
const KIDW = makeBlock({ top: 0x2f6ad0, pants: 0x3a4256, shoe: 0x5a3a2a, skin: 0xf0c49a, hair: "short", hairC: 0x5a3a22, seed: 61, scale: .86 });
rb(.74, .3, .68, .1, 0xd03a3a, 0, HH + .05, 0, KIDW.head); rb(.2, .2, .2, .09, 0xf4f0e6, 0, HH + .26, 0, KIDW.head);   // a beanie with a pompom
rb(1.0, .16, .56, .06, 0xf2c040, 0, TOR + .02, 0, KIDW.torso); rb(.2, .42, .06, .04, 0xf2c040, .2, TOR - .2, TD / 2 + .03, KIDW.torso);   // a scarf
const DAD = makeBlock({ top: 0x9a3a3a, stripe: 0xf4f0e6, pants: 0x3a4a6a, shoe: 0x4a3a2a, skin: 0xe8b890, hair: "short", hairC: 0x4a3020, seed: 63 });
const MUG = grp(DAD.arm[1], 0, -.72, .16); cyl(.09, .09, .18, pm(0xf4f0e6), 0, 0, 0, 12, MUG); bx(.04, .1, .08, 0xf4f0e6, .1, 0, 0, MUG);

// ---------------------------------------------------------------- textures
const snowT = pix(256, 256, (g, w, h) => { g.fillStyle = "#eef2fa"; g.fillRect(0, 0, w, h); for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(${hash(k) > .5 ? "200,210,235" : "255,255,255"},${.25 + hash(k * 3) * .4})`; const s = 2 + hash(k * 7) * 7; g.fillRect(hash(k * 11) * w, hash(k * 13) * h, s, s * .6); } });
const sidingT = pix(256, 256, (g, w, h) => { g.fillStyle = "#8aa0b8"; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 16) { g.fillStyle = "rgba(0,0,0,.16)"; g.fillRect(0, y + 14, w, 2); g.fillStyle = "rgba(255,255,255,.07)"; g.fillRect(0, y, w, 3); } });
const paperT = pix(256, 256, (g, w, h) => { g.fillStyle = "#9ab4d8"; g.fillRect(0, 0, w, h); g.fillStyle = "#b8cce8"; for (let k = 0; k < 16; k++) { const x = (k % 4) * 64 + 32 + ((k >> 2) % 2) * 32, y = (k >> 2) * 64 + 32; g.beginPath(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 - Math.PI / 2, r = i % 2 ? 5 : 12; g.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); } g.fill(); } });
const woodT6 = pix(256, 256, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = ["#a87a52", "#9e7250", "#b08258", "#a47852"][i % 4]; g.fillRect(0, i * 32, w, 32); g.fillStyle = "rgba(0,0,0,.2)"; g.fillRect(0, i * 32 + 30, w, 2); g.fillRect(((i * 97) % 200) + 20, i * 32, 2, 32); } });
const quiltT = checkTex("#c84a4a", "#f2e2c8", 6);
const scarfT = stripesTex("#c83a3a", "#f4f0e6", 6);
const blobT = (seed) => pix(128, 128, (g, w, h) => { g.fillStyle = "#fff"; g.beginPath(); for (let i = 0; i <= 24; i++) { const a = i / 24 * Math.PI * 2, r = 44 + (hash(seed + i) - .5) * 26 + Math.sin(a * 3 + seed) * 6; g.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r * .8); } g.fill(); });
const flakeT = pix(32, 32, (g, w, h) => { const gr = g.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(.45, "rgba(255,255,255,.75)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });

// ---------------------------------------------------------------- the yard, the road, the neighbours
const YD = grp(WORLD);
const snowM = pm(0xffffff, { map: rep(snowT, 24, 24), roughness: .92 });
plane(90, 42, snowM, 0, 0, 21, -Math.PI / 2, 0, YD);                    // the yard and everything in front of the house
plane(90, 40, snowM, 0, 0, -25.2, -Math.PI / 2, 0, YD);                 // behind it
for (const s of [-1, 1]) plane(39, 5.2, snowM, s * 26.5, 0, -2.6, -Math.PI / 2, 0, YD);
plane(90, 6, pm(0x2a2e38, { roughness: .7 }), 0, .01, 19, -Math.PI / 2, 0, YD);                     // the road
for (const z of [16.2, 21.8]) bx(90, .12, .5, 0xe8eef8, 0, .06, z, YD, false);                       // banks of plowed snow
for (let x = -40; x < 40; x += 4) bx(1.8, .02, .14, 0x8a8a7a, x, .02, 19, YD, false);
plane(1.1, 13.0, pm(0xc8d2e4, { roughness: .95 }), -2.6, .006, 8.6, -Math.PI / 2, 0, YD);            // the shoveled path
// the fence along the road, with a gap for the path; snow on the rails
{ const F = grp(YD);
  for (let x = -12; x <= 12; x += .32) { if (Math.abs(x + 2.6) < .7) continue; bx(.12, .95, .05, 0xf4f0e6, x, .47, 15.2, F); bx(.13, .06, .07, 0xffffff, x, .97, 15.2, F, false); }
  for (const y of [.3, .72]) { bx(10.6, .08, .05, 0xf4f0e6, -8.65, y, 15.17, F); bx(13.7, .08, .05, 0xf4f0e6, 5.15, y, 15.17, F); } }
const MAILBOX = grp(YD, -4.3, 0, 15.6); bx(.1, 1.05, .1, 0x6a4a32, 0, .52, 0, MAILBOX); rb(.36, .3, .55, .1, 0x2a3a5a, 0, 1.15, 0, MAILBOX); bx(.4, .06, .6, 0xffffff, 0, 1.32, 0, MAILBOX, false);
// a street lamp by the road
const SLAMP = grp(YD, 5.6, 0, 15.9); bx(.14, 4.4, .14, 0x2a2c34, 0, 2.2, 0, SLAMP); bx(.14, .14, 1.0, 0x2a2c34, 0, 4.35, .45, SLAMP);
const SLHEAD = rb(.4, .16, .55, .05, 0x2a2c34, 0, 4.25, .9, SLAMP); const SLBULB = plane(.32, .42, em(0xffd08a, 3.2), 0, 4.16, .9, Math.PI / 2, 0, SLAMP);
// pines with snow on every tier
function pine(x, z, s = 1) {
  const g = grp(YD, x, 0, z); g.scale.setScalar(s);
  bx(.3, .8, .3, 0x5a3a22, 0, .4, 0, g);
  [[1.5, 1.8, .6], [1.15, 1.5, 1.7], [.8, 1.2, 2.6]].forEach(([r, h, y]) => {
    const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 7), pm(0x1f4a34, { roughness: .9, flatShading: true })); c.position.y = y + h / 2; c.castShadow = true; g.add(c);
    const sc = new THREE.Mesh(new THREE.ConeGeometry(r * .62, h * .42, 7), pm(0xf4f8ff, { roughness: .9, flatShading: true })); sc.position.y = y + h * .82; g.add(sc);
  });
  return g;
}
[[-9.5, 4.5, 1.2], [8.8, 3.2, 1.1], [10.2, 10.5, 1.3], [-10.5, 11.5, 1.25], [-12.5, -1.5, 1.4], [13, -2.5, 1.3], [-6, 24.5, 1.2], [7, 25, 1.4]].forEach(([x, z, s]) => pine(x, z, s));
// the houses across the road and next door: dark shapes, warm windows, snowy roofs
function nbr(x, z, ry, c, w = 8, lit = [1, 0, 1, 0]) {
  const g = grp(YD, x, 0, z, ry);
  rb(w, 3.4, 6, .06, c, 0, 1.7, -3, g);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(w * .72, 2.4, 4), pm(0xe8eef8, { flatShading: true, roughness: .9 })); roof.rotation.y = Math.PI / 4; roof.scale.set(1, 1, .75); roof.position.set(0, 4.6, -3); g.add(roof);
  [-w * .3, -w * .1, w * .12, w * .32].forEach((wx, i) => { const m = new THREE.Mesh(GEO.nw ??= new THREE.PlaneGeometry(1.1, 1.1), lit[i] ? em(0xffb860, 1.3) : pm(0x1a2030, { roughness: .2 })); m.position.set(wx, 1.8, .02); g.add(m); });
  return g;
}
nbr(-13, 30, Math.PI, 0x6a5a7a); nbr(0, 31, Math.PI, 0x7a6a5a, 9, [0, 1, 0, 1]); nbr(13, 30, Math.PI, 0x5a6a7a, 8, [1, 1, 0, 0]);
nbr(-19, 2, 0, 0x7a7a8a, 9, [0, 0, 1, 0]); nbr(19.5, 2, 0, 0x8a7a6a, 9, [1, 0, 0, 0]);

// ---------------------------------------------------------------- the house
const HS = grp(WORLD);
const sidingM = pm(0xffffff, { map: rep(sidingT, 4, 2), roughness: .8 });
const paperM = pm(0xffffff, { map: rep(paperT, 3, 2), roughness: .85 });
// the front, outside: a hole for my window
const WX0 = 1.65, WX1 = 3.15, WY0 = .8, WY1 = 2.1, WCX = (WX0 + WX1) / 2;
const panel = (x0, x1, y0, y1, z, ry, m, parent = HS) => plane(x1 - x0, y1 - y0, m, (x0 + x1) / 2, (y0 + y1) / 2, z, 0, ry, parent);
panel(-7, WX0, 0, 3.2, 0, 0, sidingM); panel(WX1, 6, 0, 3.2, 0, 0, sidingM); panel(WX0, WX1, 0, WY0, 0, 0, sidingM); panel(WX0, WX1, WY1, 3.2, 0, 0, sidingM);
plane(5.2, 3.2, sidingM, 6, 1.6, -2.6, 0, Math.PI / 2, HS); plane(5.2, 3.2, sidingM, -7, 1.6, -2.6, 0, -Math.PI / 2, HS); plane(13, 3.2, sidingM, -.5, 1.6, -5.2, 0, Math.PI, HS);
// the front door with a wreath, the porch, the porch light, the living-room window
const DOOR = grp(HS, -2.6, 0, .02);
bx(1.3, 2.5, .1, 0xf1ece0, 0, 1.25 + .3, 0, DOOR); rb(1.05, 2.3, .1, .03, 0x7a2a2a, 0, 1.15 + .3, .04, DOOR); rb(.1, .1, .12, .04, 0xd8b45a, .36, 1.3, .12, DOOR);
{ const w = new THREE.Mesh(new THREE.TorusGeometry(.24, .07, 8, 18), pm(0x2f6a3a, { roughness: .9, flatShading: true })); w.position.set(0, 2.15, .12); DOOR.add(w); rb(.16, .12, .06, .03, 0xd03a3a, 0, 1.92, .16, DOOR); }
rb(2.8, .3, 1.7, .03, 0x8a6a52, -2.6, .15, .85, HS); rb(1.5, .15, .5, .03, 0x8a6a52, -2.6, .075, 1.95, HS);
bx(2.8, .04, 1.7, 0xf4f8ff, -2.6, .32, .85, HS, false);
for (const x of [-3.85, -1.35]) bx(.14, 2.65, .14, 0xf1ece0, x, 1.62, 1.6, HS);
bx(3.1, .14, 1.9, 0xf1ece0, -2.6, 2.95, .85, HS); bx(3.1, .1, 1.9, 0xffffff, -2.6, 3.07, .85, HS, false);
const PORCHL = rb(.16, .26, .12, .04, em(0xffc070, 2.2), -3.4, 2.1, .1, HS, false);
const LWIN = grp(HS, -5.4, 1.65, .03);
plane(1.3, 1.3, em(0xffb860, 1.2), 0, 0, 0, 0, 0, LWIN); for (const s of [-1, 1]) plane(.4, 1.3, em(0x9a3a3a, .5), s * .45, 0, .005, 0, 0, LWIN);
bx(1.5, .1, .1, 0xf1ece0, 0, .7, .04, LWIN); bx(1.5, .12, .22, 0xf1ece0, 0, -.7, .08, LWIN); bx(.1, 1.4, .1, 0xf1ece0, -.7, 0, .04, LWIN); bx(.1, 1.4, .1, 0xf1ece0, .7, 0, .04, LWIN);
// my window from outside and in: frame, sills, glass, the mullions
const WIN = grp(HS, WCX, 0, 0);
bx(1.7, .12, .3, 0xf1ece0, 0, WY1 + .06, -.1, WIN); bx(1.8, .1, .5, 0xf1ece0, 0, WY0 - .05, -.05, WIN);
for (const s of [-1, 1]) bx(.1, WY1 - WY0, .3, 0xf1ece0, s * .8, (WY0 + WY1) / 2, -.1, WIN);
const glassM6 = new THREE.MeshStandardMaterial({ color: 0xa8c0e0, transparent: true, opacity: .1, roughness: .05, metalness: .4, depthWrite: false });
plane(1.5, WY1 - WY0, glassM6, 0, (WY0 + WY1) / 2, -.1, 0, 0, WIN).receiveShadow = false;
bx(1.6, .05, .26, 0xffffff, 0, WY0 + .02, .1, WIN, false);                   // snow on the outside sill
// the roof: two slopes, snow on top, gable ends, and a string of Christmas lights along the front eave
{ const run = 2.6, rise = 1.7, L = Math.hypot(run, rise) + .35, a = Math.atan2(rise, run);
  for (const s of [-1, 1]) {
    const r = bx(13.6, .18, L, 0x4a3a3a, -.5, 3.2 + rise / 2 + .02, -2.6 + s * run / 2, HS); r.rotation.x = s * a;
    const sn = bx(13.7, .16, L + .04, 0xf4f8ff, -.5, 3.2 + rise / 2 + .17, -2.6 + s * run / 2, HS, false); sn.rotation.x = s * a;
  }
  const tri = new THREE.Shape([new THREE.Vector2(-2.6, 0), new THREE.Vector2(2.6, 0), new THREE.Vector2(0, rise)]);
  for (const x of [6, -7]) { const m = new THREE.Mesh(new THREE.ShapeGeometry(tri), sidingM); m.position.set(x, 3.2, -2.6); m.rotation.y = x > 0 ? Math.PI / 2 : -Math.PI / 2; HS.add(m); } }
const EAVE = [];
for (let x = -6.8, i = 0; x < 5.9; x += .42, i++) { const m = new THREE.Mesh(GEO.ico1 ??= new THREE.IcosahedronGeometry(1, 1), em([0xff4a4a, 0xffc040, 0x40d070, 0x4a9aff][i % 4], 2.0)); m.scale.setScalar(.06); m.position.set(x, 3.1 - .08 * Math.abs(Math.sin(i * 1.4)), .3); HS.add(m); EAVE.push(m); }
bx(13, .02, .02, 0x1a1a1a, -.5, 3.12, .3, HS, false);
bx(13, .35, .5, 0xffffff, -.5, .17, .45, HS, false);      // a drift along the front of the house (under the window and the porch too)

// ---------------------------------------------------------------- my bedroom
const BR = grp(WORLD);
const BX0 = .2, BX1 = 5.8, BZ0 = -5, BZ1 = -.2, BH = 3.2;
plane(BX1 - BX0, BZ1 - BZ0, pm(0xffffff, { map: rep(woodT6, 3, 3), roughness: .6 }), (BX0 + BX1) / 2, .004, (BZ0 + BZ1) / 2, -Math.PI / 2, 0, BR);
plane(BX1 - BX0, BZ1 - BZ0, pm(0xe8e4dc), (BX0 + BX1) / 2, BH, (BZ0 + BZ1) / 2, Math.PI / 2, 0, BR);
panel(BX0, WX0, 0, BH, BZ1, Math.PI, paperM, BR); panel(WX1, BX1, 0, BH, BZ1, Math.PI, paperM, BR); panel(WX0, WX1, 0, WY0, BZ1, Math.PI, paperM, BR); panel(WX0, WX1, WY1, BH, BZ1, Math.PI, paperM, BR);
plane(BZ1 - BZ0, BH, paperM, BX0, BH / 2, (BZ0 + BZ1) / 2, 0, Math.PI / 2, BR); plane(BZ1 - BZ0, BH, paperM, BX1, BH / 2, (BZ0 + BZ1) / 2, 0, -Math.PI / 2, BR);
// the back wall with the closet doorway (x .65..2.15, up to 2.6)
const CX = 1.4;
plane(.45, BH, paperM, .425, BH / 2, BZ0, 0, 0, BR); plane(BX1 - 2.15, BH, paperM, (2.15 + BX1) / 2, BH / 2, BZ0, 0, 0, BR); plane(1.5, BH - 2.6, paperM, CX, 2.6 + (BH - 2.6) / 2, BZ0, 0, 0, BR);
bx(1.6, 2.8, 1.2, new THREE.MeshBasicMaterial({ color: 0x020203 }), CX, 1.3, BZ0 - .66, BR, false);   // inside the closet: dark
const CLOSET = doorB(BR, CX, 0, BZ0 + .03, 0, 0xf4f0e6, { panel: 0xeae4d6 });
bx(5.6, .14, .04, 0xf1ece0, 3.0, .07, BZ0 + .02, BR, false);
// the bed, head against the east wall, a quilt over the legs; the nightstand and its night-light; a rug; a toy chest; posters
const BED = grp(BR, 4.65, 0, -1.8);
rb(2.2, .45, 1.3, .04, 0x8a5a3a, 0, .225, 0, BED); rb(2.1, .2, 1.2, .06, 0xf4f0e6, 0, .55, 0, BED);
rb(.12, 1.25, 1.35, .04, 0x8a5a3a, 1.08, .62, 0, BED); rb(.12, .75, 1.35, .04, 0x8a5a3a, -1.1, .38, 0, BED);
const QUILT = rb(1.45, .14, 1.26, .06, pm(0xffffff, { map: quiltT, roughness: .9 }), -.33, .7, 0, BED);
const PILLOW = rb(.4, .18, .9, .08, 0xf8f6f0, .78, .72, 0, BED);
const NST = grp(BR, 5.35, 0, -.7); rb(.6, .6, .5, .04, 0x8a5a3a, 0, .3, 0, NST); const NLAMP = lampB(NST, 0, .6, 0, 0xf2e6c8); NLAMP.scale.setScalar(.8);
plane(2.2, 1.6, pm(0x2e4a6a, { roughness: .95 }), 2.7, .008, -2.4, -Math.PI / 2, 0, BR);
rb(.9, .55, .55, .05, 0x3a7a5a, .75, .275, -3.4, BR);
plane(.6, .8, pm(0xe0b040), .21, 1.9, -2.2, 0, Math.PI / 2, BR); plane(.7, .5, pm(0xd04a4a), .21, 1.85, -3.4, 0, Math.PI / 2, BR); plane(.8, .6, pm(0x4a9a6a), 4.2, 2.05, BZ0 + .01, 0, 0, BR);

// ---------------------------------------------------------------- the snowman
const SNOWM = pm(0xf4f8ff, { roughness: .9 }), COAL = pm(0x18181c, { roughness: .45 }), CARROT = pm(0xf07a20, { roughness: .6 });
const SNM = grp(WORLD);
rb(1.0, .9, 1.0, .3, SNOWM, 0, .45, 0, SNM); rb(.76, .68, .76, .25, SNOWM, 0, 1.22, 0, SNM);
for (let i = 0; i < 3; i++) rb(.08, .08, .05, .03, COAL, 0, 1.0 + i * .19, .38, SNM);
for (const s of [-1, 1]) { const a = bx(.05, .05, .85, 0x5a3a22, s * .62, 1.32, 0, SNM); a.rotation.set(0, Math.PI / 2, s * .45); }
const SNHEAD = grp(SNM, 0, 1.56, 0); SNHEAD.rotation.order = "YXZ";
rb(.6, .54, .58, .2, SNOWM, 0, .27, 0, SNHEAD);
const SN_EYES = [-1, 1].map((s) => rb(.09, .09, .05, .03, COAL, s * .12, .36, .29, SNHEAD));
const SN_NOSE = new THREE.Mesh(new THREE.ConeGeometry(.045, .28, 8), CARROT); SN_NOSE.rotation.x = Math.PI / 2; SN_NOSE.position.set(0, .26, .42); SNHEAD.add(SN_NOSE);
for (let i = 0; i < 5; i++) { const a = (i - 2) * .32; rb(.06, .06, .04, .02, COAL, Math.sin(a) * .16, .15 - Math.cos(a) * .02 + Math.abs(i - 2) * .025, .29, SNHEAD); }
cyl(.26, .26, .34, COAL, 0, .72, 0, 14, SNHEAD); cyl(.4, .4, .04, COAL, 0, .55, 0, 18, SNHEAD); cyl(.265, .265, .07, pm(0xc83a3a), 0, .6, 0, 14, SNHEAD);
const SN_SCARF = grp(SNM, 0, 1.55, 0); rb(.82, .13, .8, .06, pm(0xffffff, { map: scarfT }), 0, 0, 0, SN_SCARF); rb(.18, .5, .06, .04, pm(0xffffff, { map: scarfT }), .22, -.27, .4, SN_SCARF);
const SNP = { mon: [WCX, 13.0, 0], tue: [WCX, 7.6, Math.PI], wed: [WCX - .3, 1.9, Math.PI] };
function snowman(k, o = {}) {
  const p = SNP[k]; SNM.visible = true; SNM.position.set(p[0], 0, p[1]); SNM.rotation.y = p[2];
  SNHEAD.rotation.set(o.hp ?? 0, o.hy ?? 0, o.hr ?? 0); SN_NOSE.visible = o.nose ?? true;
}
// where we built him on Monday: a scuffed ring by the fence, and our old prints, snowed over
const OLD = grp(YD);
plane(2.2, 2.2, new THREE.MeshStandardMaterial({ color: 0xc0cce0, roughness: .95, transparent: true, alphaMap: blobT(3), depthWrite: false }), WCX, .007, 13.0, -Math.PI / 2, 0, OLD);
const PRINTM = new THREE.MeshStandardMaterial({ color: 0xb0bed8, roughness: .95, transparent: true, alphaMap: blobT(9), depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
for (let i = 0; i < 26; i++) { const a = hash(i * 3) * 7, r = .9 + hash(i * 5) * 1.3; const p = plane(.22, .32, PRINTM, WCX + Math.cos(a) * r, .009, 13.0 + Math.sin(a) * r * .8, -Math.PI / 2, 0, OLD); p.rotation.z = hash(i) * 3; }
for (let z = 2.4; z < 12; z += .55) { for (const s of [-1, 1]) { const p = plane(.2, .3, PRINTM, -2.6 + s * .2 + (hash(z) - .5) * .1, .009, z + s * .14, -Math.PI / 2, 0, OLD); } }
// under the window on Wednesday: the base pressed into the snow; and on the floor of my room, what was left
const WATER = new THREE.MeshStandardMaterial({ color: 0x6a88a8, emissive: 0x1a2a3a, roughness: .03, metalness: .2, transparent: true, opacity: .75, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3 });
const waterM = (seed) => { const m = WATER.clone(); m.alphaMap = blobT(seed); m.alphaTest = .3; return m; };
const PUD = grp(BR, 3.9, 0, -.75); PUD.visible = false;
plane(1.15, .9, waterM(5), 0, .012, 0, -Math.PI / 2, 0, PUD);
{ const c = new THREE.Mesh(new THREE.ConeGeometry(.045, .28, 8), CARROT); c.rotation.set(0, 0, Math.PI / 2 + .1); c.rotation.order = "YZX"; c.rotation.y = .6; c.position.set(.1, .05, .05); PUD.add(c); }
rb(.09, .08, .09, .03, COAL, -.22, .045, -.12, PUD); rb(.09, .08, .09, .03, COAL, -.08, .045, .2, PUD);
{ const s1 = bx(.55, .03, .14, pm(0xffffff, { map: scarfT }), .25, .025, -.22, PUD); s1.rotation.y = .5; const s2 = bx(.4, .03, .14, pm(0xffffff, { map: scarfT }), -.15, .025, -.32, PUD); s2.rotation.y = -.3; }
const RIPS = [0, 1, 2].map(() => { const m = new THREE.Mesh(new THREE.RingGeometry(.8, 1, 32), new THREE.MeshBasicMaterial({ color: 0xc8dcff, transparent: true, opacity: 0, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.y = .02; PUD.add(m); return m; });
function ripples(u, times) { RIPS.forEach((m, i) => { const a = u - (times[i] ?? 99); const on = a > 0 && a < 1.2; m.visible = on; if (on) { m.scale.setScalar(.03 + a * .22); m.material.opacity = .5 * (1 - a / 1.2); } }); }
const DENT = plane(1.5, 1.5, new THREE.MeshStandardMaterial({ color: 0xa8b6d0, roughness: .95, transparent: true, alphaMap: blobT(41), depthWrite: false }), WCX - .3, .008, 1.9, -Math.PI / 2, 0, YD); DENT.visible = false;
const TRAIL = grp(BR); TRAIL.visible = false;
{ const pts = [[3.4, -.85], [2.8, -1.1], [2.35, -2.0], [1.9, -3.2], [1.55, -4.25], [1.45, -4.85]]; let n = 0;
  for (let i = 0; i < pts.length - 1; i++) { const [ax, az] = pts[i], [bx2, bz] = pts[i + 1], L = Math.hypot(bx2 - ax, bz - az);
    for (let j = 0; j < L / .32; j++) { const f = j / (L / .32), s = .16 + hash(n * 7) * .14; plane(s, s * .8, waterM(20 + (n % 5)), lerp(ax, bx2, f) + (hash(n) - .5) * .12, .011, lerp(az, bz, f) + (hash(n * 3) - .5) * .1, -Math.PI / 2, 0, TRAIL).rotation.z = hash(n * 5) * 3; n++; } } }

// ---------------------------------------------------------------- my phone in the window, recording the yard
const PH_RT = new THREE.WebGLRenderTarget(432, 896, { type: THREE.UnsignedByteType });
const phoneCam = new THREE.PerspectiveCamera(64, .56 / 1.16, .05, 200);
const PSCR = PHONE.children[1];
const REC = plane(.52, .115, new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false }), 0, .5, .046, 0, 0, PHONE); REC.visible = false;
const recTex = (s) => txt(`rec|${s}`, 432, 96, (g, w, h) => { g.fillStyle = "rgba(0,0,0,.35)"; g.fillRect(0, 0, w, h); g.fillStyle = "#ff3030"; g.beginPath(); g.arc(34, h / 2, 12, 0, 7); g.fill(); g.fillStyle = "#fff"; g.font = MONO(30); g.textBaseline = "middle"; g.fillText("REC", 58, h / 2 + 1); g.fillText(s, 168, h / 2 + 1); });
const clock = (sec) => { const s = Math.floor(sec); return `03:${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`; };
function phoneIn(t, rec, o = {}) {         // the phone leaning in my window, screen to the room, its camera on the yard
  PHONE.visible = true; PHONE.scale.setScalar(.3); PHONE.position.set(WCX + .25, WY0 + .2, -.26); PHONE.rotation.set(-.12, Math.PI, 0);
  phoneCam.position.set(WCX + .25, WY0 + .22, .06); phoneCam.lookAt(WCX - .2, o.ty ?? 1.75, 1.9); phoneCam.fov = o.fov ?? 64; phoneCam.updateProjectionMatrix();
  const hk = hemi.intensity, sk = sun.intensity; hemi.intensity = hk * 2.6; sun.intensity = sk * 2.2;
  const kv = KID.base.visible, sv = SNOWF.visible; showB(KID, false); SNOWF.visible = false;
  scene.updateMatrixWorld(true); renderer.setRenderTarget(PH_RT); renderer.render(scene, phoneCam); renderer.setRenderTarget(null);
  hemi.intensity = hk; sun.intensity = sk; showB(KID, kv); SNOWF.visible = sv;
  feedU.tFeed.value = PH_RT.texture; feedU.uT.value = t; feedU.uTint.value.set(0xdde6ff); feedU.uStatic.value = o.stat ?? 0;
  PSCR.material = feedMat; REC.visible = true; setMap(REC.material, recTex(rec));
}

// ---------------------------------------------------------------- snow falling
const SN_N = 2600, SNPOS = new Float32Array(SN_N * 3);
const SNOWF = new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({ size: .07, map: flakeT, transparent: true, depthWrite: false, opacity: .95, color: 0xffffff }));
SNOWF.geometry.setAttribute("position", new THREE.BufferAttribute(SNPOS, 3)); SNOWF.frustumCulled = false; scene.add(SNOWF);
function snowfall(t, c, k = 1) {           // flakes in a 16 x 9 x 16 box around c, only outside the house
  SNOWF.visible = true; SNOWF.material.opacity = .95 * k;
  for (let i = 0; i < SN_N; i++) {
    const fx = c[0] + (hash(i * 1.7) - .5) * 16 + Math.sin(t * .6 + i) * .25, fz = c[1] + (hash(i * 2.3) - .5) * 16 + Math.cos(t * .5 + i * .7) * .2;
    const fy = 9 - ((t * (.45 + hash(i * 3.1) * .35) + hash(i * 4.7) * 9) % 9);
    const out = fz > .25 || fx > 6.2 || fx < -7.2 || fz < -5.4;
    SNPOS[i * 3] = fx; SNPOS[i * 3 + 1] = out ? fy : -50; SNPOS[i * 3 + 2] = fz;
  }
  SNOWF.geometry.attributes.position.needsUpdate = true;
}

// ---------------------------------------------------------------- looks and lights
Object.assign(LOOKS, {
  dusk: { fog: [0x1e2848, 24, 110], sky: [0x0c1230, 0x2a3a74, 0x8a6a98], stars: .25, hemi: [0x9ab0e8, 0x3a3a52, .6], sun: [0xffb890, .35, [.5, .4, -.6]], g: { uSat: .95, uCool: .05, uVig: .42, uGrain: .04, uCon: .06 }, bloom: .7, bth: .7 },
  dawn: { fog: [0x3a4a6c, 18, 90], sky: [0x1a2448, 0x4a5a8a, 0x8a94b8], stars: 0, hemi: [0xb0c0e8, 0x50586c, .7], sun: [0xc8d8ff, .45, [-.4, .6, .5]], g: { uSat: .86, uCool: .12, uVig: .45, uGrain: .05, uCon: .08 }, bloom: .55, bth: .75 },
  night: { fog: [0x0a1022, 18, 85], sky: [0x02040c, 0x0c1630, 0x141c34], stars: .7, hemi: [0x6a80b8, 0x141822, .42], sun: [0x9ab0ff, .5, [-.3, .9, .5]], g: { uSat: .88, uCool: .14, uVig: .5, uGrain: .05, uCon: .08 }, bloom: .7, bth: .7 },
  room: { fog: [0x05060a, 10, 30], sky: [0x02040c, 0x0c1630, 0x141c34], stars: .6, hemi: [0x5a6aa8, 0x0c0e16, .3], sun: [0x8ea8ff, .3, [.1, .7, .7]], g: { uSat: .9, uCool: .12, uVig: .55, uGrain: .06, uCon: .1 }, bloom: .7, bth: .7 },
});
function eave(t, k = 1) { EAVE.forEach((b, i) => (b.material.emissiveIntensity = k * (1.3 + 1.1 * (Math.sin(t * (1.1 + hash(i) * 1.5) + i * 1.9) * .5 + .5)))); }
function outside(t, k = 1) {               // porch light, street lamp, eave lights, a warm glow from my window
  eave(t, k); PORCHL.material.emissiveIntensity = 2.2 * k; SLBULB.material.emissiveIntensity = 3.2 * k;
  pl(poolL[0], -3.3, 2.4, .9, 2.4 * k, 0xffc070, 6); pl(poolL[1], 5.6, 4.0, 16.8, 4.0 * k, 0xffc888, 12); pl(poolL[2], -.5, 2.9, 1.2, 1.2 * k, 0xff9a6a, 5);
}
function nightLight(k = 1) { NLAMP.userData.shade.material.emissiveIntensity = 1.2 * k; pl(PL[1], 5.3, 1.25, -.75, 1.4 * k, 0xffb870, 4.5); }
const headAt = (F) => { F.head.getWorldPosition(W3); return [W3.x, W3.y + .3 * F.sc, W3.z]; };
function sitBed(F, t, o = {}) {             // sitting up in bed, back to the headboard, legs under the quilt
  const br = Math.sin(t * 2.1 + F.seed) * .5 + .5;
  applyB(F, poseB({ x: 5.0, z: -1.8, ry: -Math.PI / 2, y: .64 + .22 - LEG * F.sc + .02, abs: true, lean: o.lean ?? -.08, hy: o.hy ?? 0, hp: o.hp ?? 0, a: o.a ?? [[.45, .1], [.45, .1]], l: [Math.PI / 2, Math.PI / 2] }));
  F.body.position.y = br * .01;
}

// ---------------------------------------------------------------- state between shots
function RESET() {
  baseReset();
  GY = (x, z) => (x > -3.95 && x < -1.25 && z > 0 && z < 1.7 ? .3 : 0);
  SNM.visible = false; DENT.visible = false; SNOWF.visible = false; PUD.visible = false; TRAIL.visible = false; OLD.visible = true; MUG.visible = false;
  swing(CLOSET, 0); PSCR.material = phoneScr; REC.visible = false; feedU.uStatic.value = 0;
  NLAMP.userData.shade.material.emissiveIntensity = 0; PORCHL.material.emissiveIntensity = 0; SLBULB.material.emissiveIntensity = 0; eave(0, 0);
}

// ---------------------------------------------------------------- the shots
const SHOTS = {
  yard(u, d, t) {                    // every morning, closer: the house at dawn, the lights still on, him under my window
    look("dawn"); outside(t, .6); nightLight(1.3); snowfall(t, [WCX - 1, 6], .6);
    snowman("wed", { hp: -.12 });
    showB(KID, true); standB(KID, WCX + .45, -.7, -.2, t, { hp: -.1 }); faceB(KID, { e: "wide", b: "worry", m: "o", noBlink: true });
    pl(PL[0], WCX + .4, 1.6, -1.5, 1.8, 0xffc890, 3);
    dolly([[4.15, 1.6, 12.5], [WCX + .1, 1.5, 0], 40], [[3.7, 1.6, 9.0], [WCX + .1, 1.5, 0], 36], u, d, t, .002);
  },
  build(u, d, t) {                   // Monday, way out by the road: him finishing the face, dad watching
    look("dusk"); outside(t); snowfall(t, [WCX, 14], .8); OLD.visible = false;
    snowman("mon", { nose: u > 1.2 });
    showB(KIDW, true); showB(DAD, true);
    const r = ss(u, .2, 1.0) * (1 - ss(u, 1.4, 2.0));
    standB(KIDW, WCX + .85, 13.3, face(WCX + .85, 13.3, WCX, 13.2) + .35 * ss(u, 1.4, 2.0), t, { a: [[.04, .06], [1.4 * r + .1, .1]], hp: -.1 });
    standB(DAD, WCX - 1.05, 13.55, face(WCX - 1.05, 13.55, WCX, 13.3) - .5, t, { a: [[.2, .5], [.2, .5]] });
    faceB(KIDW, { e: u > 1.4 ? "happy" : "open", b: "n", m: u > 1.4 ? "grin" : "smile" }); faceB(DAD, { e: "happy", b: "n", m: "smile" });
    pl(PL[0], WCX + .3, 2.6, 15.6, 2.2, 0xffd0a0, 5);
    dolly([[WCX + .3, 1.8, 17.9], [WCX, 1.2, 13.1], 44], [[WCX + .2, 1.75, 17.4], [WCX, 1.25, 13.1], 42], u, d, t, .002);
  },
  tue(u, d, t) {                     // Tuesday: from my room, the middle of the yard
    look("dawn"); outside(t, .3);
    snowman("tue");
    dolly([[WCX + .3, 1.75, -3.0], [WCX + .1, 1.0, 7.6], 42], [[WCX + .25, 1.7, -2.5], [WCX + .1, 1.0, 7.6], 38], u, d, t, .002);
  },
  wed(u, d, t) {                     // Wednesday: right under my window; over his shoulder I step back from the glass
    look("dawn"); outside(t, .3); nightLight(1.2);
    snowman("wed", { hp: -.12 });
    showB(KID, true); const b = ss(u, .5, 1.3);
    standB(KID, WCX + .3, -.6 - b * .5, 0, t, { lean: -.1 * b, hp: -.1, a: [[.35 * b, .3 * b], [.35 * b, .3 * b]] });
    faceB(KID, { e: b > .3 ? "wide" : "open", b: "worry", m: b > .3 ? "O" : "o", noBlink: true });
    pl(PL[0], WCX + .3, 1.6, -1.6, 1.8, 0xffc890, 3);
    dolly([[WCX + 1.25, 2.2, 4.6], [WCX + .25, 1.35, 0], 40], [[WCX + 1.2, 2.12, 4.1], [WCX + .25, 1.35, 0], 36], u, d, t, .002);
  },
  tracks(u, d, t) {                  // no tracks: from above my window, over his hat, clean snow all the way back to the fence
    look("dawn"); outside(t, .3);
    snowman("wed", { hp: -.12 });
    const k = sm(clamp(u / d));
    setCam([WCX + .35, 3.5 + .2 * k, .35], [WCX - .1, .2, lerp(8, 10, k)], 48, t, .002);
  },
  dad(u, d, t) {                     // dad on the porch with his coffee: it's just the neighbours' kids
    look("dawn"); outside(t, .3); MUG.visible = true;
    snowman("wed", { hp: -.12 });
    showB(DAD, true); showB(KID, true);
    const talk = u > 2.0 && u < 4.2 && Math.sin(u * 15) > -.2;
    standB(DAD, -1.9, 1.35, face(-1.9, 1.35, WCX, 2.0) - .6, t, { a: [[.1, .06], [.9, .15]], hp: .02 });
    standB(KID, -3.45, .5, face(-3.45, .5, WCX, 2.0) - .35, t, { hp: .05 });
    faceB(DAD, { e: talk ? "open" : "happy", b: "n", m: talk ? "talk" : "smile" }); faceB(KID, { e: "open", b: "worry", m: "flat" });
    pl(PL[0], -1.2, 2.4, 3.4, 1.4, 0xfff0e0, 5);
    dolly([[1.1, 2.05, 8.3], [-2.45, 1.4, .9], 38], [[.9, 2.0, 7.7], [-2.45, 1.4, .9], 36], u, d, t, .002);
  },
  phone(u, d, t) {                   // that night: my phone leaning in the window, recording
    look("room"); nightLight(.9); snowfall(t, [WCX, 4], .7);
    snowman("wed", { hp: -.12 });
    showB(KID, true); const r = 1 - ss(u, 1.6, 2.4);
    standB(KID, WCX + .15, -1.0, 0, t, { hp: .3 * r + .05, a: [[.04, .06], [1.1 * r + .1, .1]] }); faceB(KID, { e: "open", b: "worry", m: "flat", look: 0 });
    phoneIn(t, clock(150 + t % 60));
    pl(PL[0], WCX + .25, 1.3, -.55, 1.6, 0xc8d8ff, 2.2); pl(PL[2], WCX + .2, 1.7, -2.2, .9, 0xffc890, 3);
    dolly([[WCX + 1.0, 1.8, 3.3], [WCX + .15, 1.3, -1.0], 40], [[WCX + .95, 1.75, 2.9], [WCX + .15, 1.3, -1.0], 38], u, d, t, .002);
  },
  glitch(u, d, t) {                  // 3:12 AM: the phone screen, his face outside the glass; then the picture breaks
    look("room"); nightLight(.9); snowfall(t, [WCX, 4], .7);
    snowman("wed", { hp: -.12 });
    const st = ss(u, d - 1.0, d - .45) * (.65 + .35 * hash(Math.floor(t * 24)));
    phoneIn(t, clock(12 * 60 + 2 + u), { stat: st });
    pl(PL[0], WCX + .25, 1.3, -.9, .5, 0xc8d8ff, 1.5);
    const p = [WCX + .25, WY0 + .2, -.26];
    dolly([[p[0], p[1] + .02, p[2] - .86], [p[0], p[1] - .01, p[2]], 36], [[p[0], p[1] + .01, p[2] - .76], [p[0], p[1] - .01, p[2]], 36], u, d, t, .001);
  },
  gone(u, d, t) {                    // when it came back he was gone; pull back to the window: gone out there too
    look("room"); nightLight(.9); snowfall(t, [WCX, 4], .7);
    DENT.visible = true; const st = (1 - ss(u, .1, .5)) * (.7 + .3 * hash(Math.floor(t * 24)));
    phoneIn(t, clock(16 * 60 + 41 + u), { stat: st, ty: 1.0 });
    pl(PL[0], WCX + .25, 1.3, -.9, .5, 0xc8d8ff, 1.5); pl(PL[2], WCX, 2.4, 1.4, 1.2, 0x9ab0ff, 4);
    const p = [WCX + .25, WY0 + .2, -.26];
    dolly([[p[0], p[1] + .01, p[2] - .76], [p[0], p[1] - .01, p[2]], 36], [[p[0] - .5, p[1] + .5, p[2] - 2.4], [p[0] - .2, p[1] + .2, p[2] + 2.0], 44], u - 1.2, d - 1.2, t, .002);
  },
  drip(u, d, t) {                    // then I heard dripping, inside my room: sitting up in bed
    look("room"); nightLight(.8);
    showB(KID, true); const up = ss(u, .2, 1.0);
    sitBed(KID, t, { lean: -.5 + .45 * up, hy: .35 * ss(u, 1.6, 2.4), hp: .1, a: [[.2, .15], [.2, .15]] });
    faceB(KID, { e: "wide", b: "worry", m: up > .5 ? "o" : "flat", noBlink: true });
    const h = headAt(KID); pl(PL[0], h[0] - 1.2, h[1] + .5, h[2] + .9, 1.3, 0x9ab0ff, 3.5);
    PHONE.visible = true; PHONE.scale.setScalar(.3); PHONE.position.set(WCX + .25, WY0 + .2, -.26); PHONE.rotation.set(-.12, Math.PI, 0);
    dolly([[h[0] - 2.4, h[1] + .15, h[2] + .45], [h[0], h[1] - .25, h[2]], 42], [[h[0] - 2.15, h[1] + .1, h[2] + .4], [h[0], h[1] - .25, h[2]], 40], u, d, t, .002);
  },
  puddle(u, d, t) {                  // a puddle by my bed: a carrot, two pieces of coal
    look("room"); nightLight(1.0); PUD.visible = true; TRAIL.visible = true;
    ripples(u, [.4, 1.7, 3.1]);
    pl(PL[0], PUD.position.x + 1.3, 1.9, PUD.position.z + .3, 1.5, 0xc8d8ff, 3.5); pl(PL[2], PUD.position.x - .3, .6, PUD.position.z - .2, .9, 0xffb870, 1.8);
    const c = [PUD.position.x, 0, PUD.position.z];
    dolly([[c[0] - 1.45, 1.55, c[2] + .05], [c[0], .05, c[2]], 42], [[c[0] - 1.15, 1.2, c[2] + .05], [c[0], .05, c[2]], 40], u, d, t, .0015);
  },
  closet(u, d, t) {                  // and a trail of water, into my closet: the door open a crack
    look("room"); nightLight(.9); PUD.visible = true; TRAIL.visible = true; swing(CLOSET, .26);
    pl(PL[0], 2.6, 1.4, -1.9, 1.8, 0xc8d8ff, 4.5); pl(PL[2], 2.1, .6, -3.9, 1.2, 0x9ab0ff, 2.6);
    dolly([[3.55, .45, -.55], [CX + .1, .55, BZ0], 52], [[3.15, .55, -1.25], [CX + .1, .65, BZ0], 48], u, d, t, .002);
  },
  end(u, d, t) {                     // would you open the closet? him on the bed, staring at the door
    look("room"); nightLight(.8); PUD.visible = true; TRAIL.visible = true; swing(CLOSET, .26);
    showB(KID, true); sitBed(KID, t, { lean: .05, hy: -.55, hp: .1, a: [[.3, .18], [.3, .18]] });
    faceB(KID, { e: "wide", b: "worry", m: "flat", noBlink: true, look: 1 });
    const h = headAt(KID); pl(PL[0], h[0] - 1.0, h[1] + .4, h[2] - 1.0, 1.4, 0x9ab0ff, 3.5);
    dolly([[1.55, 1.75, -3.2], [h[0], h[1] - .3, h[2]], 46], [[1.75, 1.7, -2.9], [h[0], h[1] - .3, h[2]], 42], u, d, t, .002);
  },
};
function TEXTURES(T) {}
