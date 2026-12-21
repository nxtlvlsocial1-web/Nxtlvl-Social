
// ================================================================ AFTERDARK FILES long-form: props, cast and the scene library
// house index: north (faces the road at z 7) 0..6 at x -27 -18 -9 0 9 18 27; south (faces z -7) 7..12 at x -22.5 -13.5 -4.5 4.5 13.5 22.5
const HOUSE_X = HOUSES.map((h) => h.x);
const winsOf = (i) => WIN.filter((w) => w.side === HOUSES[i].side && Math.abs(w.x - HOUSES[i].x) < 3.3);
const WALL0 = HOUSES.map((h) => h.wallM.color.getHex());
const LEAF0 = TREE_G.map((g) => g.userData.leaf.color.getHex());
const doorZ = (i) => HOUSES[i].side * (7 - .1);

// ---------------------------------------------------------------- looks
const LK = {
  night: { top: 0x070c2a, mid: 0x2a3a7a, bot: 0x0b0e1c, glowC: 0x9fb0ff, glow: .7, stars: 1.2, hz: .55, fog: 0x1a2148, fn: 18, ff: 85, hs: 0x7080d0, hg: 0x1c1c34, hi: .9, sunC: 0xa8bcff, si: 1.0, sun: [.25, 1.0, .85], lamps: 1, win: "one", moon: 1 },
  dusk: { top: 0x2a2a6a, mid: 0xf5966a, bot: 0x3a2a40, glowC: 0xffc070, glow: 1.5, stars: 0, hz: .35, fog: 0xc07a6a, fn: 30, ff: 160, hs: 0xa898e0, hg: 0x4a3240, hi: .7, sunC: 0xffb070, si: 3.6, sun: [1, .22, .1], lamps: .3, win: "one", moon: 0 },
  day: { top: 0x4f93dc, mid: 0xcfe7f7, bot: 0x8aa07a, glowC: 0xfff4d8, glow: .6, stars: 0, hz: .5, fog: 0xc6ddef, fn: 40, ff: 220, hs: 0xd8ecff, hg: 0x6b7a4a, hi: .8, sunC: 0xfff1d6, si: 4.0, sun: [-.6, 1.1, .5], lamps: 0, win: "day", moon: 0 },
  dawn: { top: 0x5a6ab0, mid: 0xf6b8a6, bot: 0x6a5a70, glowC: 0xffd2a0, glow: 1.1, stars: 0, hz: .4, fog: 0xc8a8b8, fn: 25, ff: 150, hs: 0xc8c0ee, hg: 0x5a4a50, hi: .75, sunC: 0xffc8a0, si: 2.8, sun: [-1, .25, .2], lamps: .3, win: "day", moon: 0 },
  autumn: { top: 0x6aa0d8, mid: 0xf2e2c8, bot: 0x8a7a5a, glowC: 0xffe0b0, glow: .7, stars: 0, hz: .5, fog: 0xe0d2c0, fn: 40, ff: 200, hs: 0xf0e4d0, hg: 0x7a5a3a, hi: .85, sunC: 0xffd8a8, si: 3.6, sun: [-.8, .7, .5], lamps: 0, win: "day", moon: 0 },
  fog: { top: 0x101630, mid: 0x2a3458, bot: 0x0b0e1c, glowC: 0x9fb0ff, glow: .3, stars: 0, hz: .5, fog: 0x2a3050, fn: 4, ff: 30, hs: 0x6a78b8, hg: 0x1c1c34, hi: .8, sunC: 0xa8bcff, si: .5, sun: [.2, 1, .6], lamps: 1, win: "one", moon: 0 },
};
LK.footage = { ...LK.night, stars: .4, moon: 0 };
LK.sepia = { ...LK.day, si: 3.4 };
LK.interior = { ...LK.night, hi: .25, si: 0, lamps: 0, moon: 0, fog: 0x0a0806, fn: 6, ff: 34, stars: 0 };

// ---------------------------------------------------------------- props
const pr = {};
// porch light (one at a time) by a house's door
pr.porchBox = box(.16, .24, .1, glow(0xffe2a8, 2.2), 0, 0, 0, WORLD, false);
pr.porchL = new THREE.PointLight(0xffc880, 0, 7, 1.3); scene.add(pr.porchL);
function porch(i, on = true) {
  const H = HOUSES[i], side = H.side;
  pr.porchBox.visible = on; pr.porchL.intensity = on ? 9 : 0;
  pr.porchBox.position.set(H.x + (side > 0 ? .85 : -.85), 1.9, side * 6.9 - side * .06);
  pr.porchL.position.set(H.x + (side > 0 ? .85 : -.85), 1.8, side * 6.4);
}
// a warm interior light used to make a lit window glow onto the lawn
pr.winL = new THREE.PointLight(0xffc070, 0, 6, 1.4); scene.add(pr.winL);
// mailboxes with numbers
function mailbox(num) {
  const g = new THREE.Group(); WORLD.add(g);
  cyl(.045, .05, 1.05, 0x4a3a2a, 0, .52, 0, 6, g);
  rbox(.26, .26, .5, .08, 0x2f3a4a, 0, 1.15, 0, g);
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .6, transparent: true }); LATE.push([m, "num" + num]);
  for (const s of [-1, 1]) { const pl = new THREE.Mesh(new THREE.PlaneGeometry(.42, .22), m); pl.position.set(s * .135, 1.15, 0); pl.rotation.y = s * Math.PI / 2; g.add(pl); }
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return g;
}
pr.mb = { 11: mailbox(11), 13: mailbox(13), 15: mailbox(15) };
// house 13: tall, narrow, squeezed between 11 (x 0) and 15 (x 9) in FILE 03; the gap is at x 4.5
pr.h13 = new THREE.Group(); WORLD.add(pr.h13); pr.h13.position.set(4.5, 0, 10.5);
{
  const g = pr.h13, wall = fm(0x5a5468), roof = fm(0x2a2433), trim = fm(0xd8d0c0);
  box(2.4, 6.2, 6, wall, 0, 3.1, 0, g);
  const tri = new THREE.Shape(); tri.moveTo(-1.35, 0); tri.lineTo(1.35, 0); tri.lineTo(0, 1.6); tri.closePath();
  const gb = mesh(new THREE.ExtrudeGeometry(tri, { depth: 6.2, bevelEnabled: false }), roof, 0, 6.2, -3.1, g); void gb;
  box(.95, 2.0, .1, fm(0x3a2a2a), 0, 1.0, -3.04, g); box(1.15, .1, .14, trim, 0, 2.06, -3.05, g);
  pr.h13bell = box(.07, .07, .04, glow(0xffd27a, 3), .62, 1.1, -3.08, g, false);
  for (const y of [3.2, 4.9]) { box(.9, 1.05, .1, trim, 0, y, -3.04, g); const p = mesh(new THREE.PlaneGeometry(.72, .86), glow(0xffc879, 1.3), 0, y, -3.1, g, false); p.rotation.y = Math.PI; }
  box(1.6, .16, .8, fm(0x8a8480), 0, .08, -3.4, g);
  pr.h13door = new THREE.Group(); pr.h13door.position.set(-.46, 1.0, -3.12); g.add(pr.h13door);
  box(.9, 1.96, .06, fm(0x3a2a2a), .45, 0, 0, pr.h13door);
  pr.h13gap = box(.86, 1.9, .02, glow(0xffb860, 1.4), 0, 1.0, -3.0, g, false);
}
// a narrow strip of dark lawn for the empty lot (just grass, already there)
// Gino's car (faces +x)
function car(col, sign) {
  const g = new THREE.Group(); WORLD.add(g);
  rbox(3.6, .7, 1.7, .18, col, 0, .62, 0, g); rbox(2.0, .62, 1.55, .2, col, -.25, 1.2, 0, g);
  box(.04, .45, 1.35, fm(0x1a2230, { roughness: .2 }), .78, 1.2, 0, g); box(1.8, .42, 1.57, fm(0x1a2230, { roughness: .2 }), -.25, 1.22, 0, g);
  for (const wx of [1.15, -1.15]) for (const wz of [-.78, .78]) { const w = cyl(.32, .32, .22, 0x1e1e24, wx, .32, wz, 12, g); w.rotation.x = Math.PI / 2; }
  for (const z of [-.6, .6]) box(.05, .14, .28, glow(0xfff2d0, 2.4), 1.81, .72, z, g, false);
  for (const z of [-.65, .65]) box(.05, .16, .22, glow(0xff3030, 1.6), -1.81, .76, z, g, false);
  if (sign) { const m = new THREE.MeshBasicMaterial({ color: 0xffffff }); LATE.push([m, "gino"]); const sg = new THREE.Mesh(new THREE.BoxGeometry(.9, .3, .14), [fm(0xc63d2f), fm(0xc63d2f), fm(0xc63d2f), fm(0xc63d2f), m, m]); sg.position.set(-.3, 1.66, 0); g.add(sg); }
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return g;
}
pr.gino = car(0xe8e2d4, true);
pr.sedan = car(0x5a6a7a, false);
pr.carL = new THREE.SpotLight(0xfff0d0, 0, 22, .5, .6, 1.1); scene.add(pr.carL, pr.carL.target);
// a golden retriever, sitting
pr.dog = new THREE.Group(); WORLD.add(pr.dog);
{
  const g = pr.dog, fur = fm(0xd9a24a), furD = fm(0xb8802e), nose = fm(0x1a1412);
  const body = ico(.32, 1, fur, 0, .42, -.05, g); body.scale.set(.8, 1.15, 1.0); body.rotation.x = -.5;
  const head = new THREE.Group(); head.position.set(0, .85, .12); g.add(head);
  ico(.2, 1, fur, 0, 0, 0, head); const sn = ico(.1, 1, fur, 0, -.05, .17, head); sn.scale.set(.9, .75, 1.2);
  ico(.035, 1, nose, 0, -.02, .29, head);
  for (const s of [-1, 1]) { const ear = ico(.1, 1, furD, s * .17, -.06, -.02, head); ear.scale.set(.45, 1.2, .8); const e = new THREE.Mesh(new THREE.SphereGeometry(.024, 8, 6), fm(0x1a1412, { roughness: .3 })); e.position.set(s * .075, .05, .16); head.add(e); }
  for (const s of [-1, 1]) { cyl(.05, .045, .42, fur, s * .12, .2, .2, 6, g); const paw = ico(.06, 1, fur, s * .12, .02, .25, g); paw.scale.set(1, .6, 1.3); const hl = ico(.13, 1, fur, s * .16, .18, -.22, g); hl.scale.set(.7, .8, 1.3); }
  const tail = cyl(.04, .02, .45, furD, 0, .12, -.42, 6, g); tail.rotation.x = 1.3;
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
}
// casserole dishes with a light bulb on each lid
pr.cass = new THREE.Group(); WORLD.add(pr.cass);
for (let k = 0; k < 11; k++) {
  const col = [0xc8553d, 0x3d6fc8, 0xe8e2d4, 0x5a9a5a, 0xd9a23a][k % 5];
  const g = new THREE.Group(); g.position.set((k % 4) * .5 - .75 + (Math.floor(k / 4) % 2) * .22, Math.floor(k / 4) * .16, Math.floor(k / 4) * .38); pr.cass.add(g);
  rbox(.38, .12, .26, .04, col, 0, .06, 0, g); rbox(.36, .03, .24, .015, 0xd8d4cc, 0, .135, 0, g);
  ico(.04, 1, glow(0xfff6d0, 1.1), 0, .19, 0, g); cyl(.016, .016, .04, 0x9a9a9a, 0, .155, 0, 6, g);
}
pr.cass.traverse((o) => { if (o.isMesh) o.castShadow = true; });
// tripod and camera
pr.tripod = new THREE.Group(); WORLD.add(pr.tripod);
{
  const g = pr.tripod;
  for (let k = 0; k < 3; k++) { const a = k * Math.PI * 2 / 3, l = cyl(.015, .015, 1.35, 0x22222a, Math.sin(a) * .22, .63, Math.cos(a) * .22, 6, g); l.rotation.set(Math.cos(a) * .32, 0, -Math.sin(a) * .32); }
  rbox(.22, .14, .3, .03, 0x2a2a30, 0, 1.34, 0, g); cyl(.05, .05, .1, 0x111111, 0, 1.34, .18, 10, g).rotation.x = Math.PI / 2;
  box(.03, .03, .02, glow(0xff2020, 3), .08, 1.43, .12, g, false);
}
// the dark patch on the road: a soft flat shadow with nothing to cast it
const blobTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d"); const gr = g.createRadialGradient(128, 128, 10, 128, 128, 126); gr.addColorStop(0, "rgba(0,0,0,.95)"); gr.addColorStop(.55, "rgba(0,0,0,.85)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.beginPath(); for (let a = 0; a < Math.PI * 2; a += .2) { const r = 110 + 14 * Math.sin(a * 3) + 9 * Math.cos(a * 5); g.lineTo(128 + Math.cos(a) * r, 128 + Math.sin(a) * r * .8); } g.fill(); const t = new THREE.CanvasTexture(c); return t; })();
pr.blob = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.8), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false, color: 0x05040a }));
pr.blob.rotation.x = -Math.PI / 2; WORLD.add(pr.blob);
// the truck's open back: a lit interior, furniture, a ramp (TRUCK faces +x; its rear is at local x -2.72)
pr.back = new THREE.Group(); TRUCK.add(pr.back);
{
  const g = pr.back;
  box(.05, 2.1, 1.95, glow(0x2a2018, 1), -2.7, 1.62, 0, g, false);
  pr.ramp = box(2.3, .06, 1.1, fm(0x8a8a92, { metalness: .4, roughness: .5 }), -3.75, .36, 0, g); pr.ramp.rotation.z = .28;
  const couch = rbox(.5, .55, 1.4, .1, 0x7a4a3a, -2.45, .95, 0, g); void couch;
  rbox(.4, .5, .5, .04, 0x9a7a52, -2.4, 1.55, .6, g); rbox(.4, .4, .4, .04, 0x9a7a52, -2.4, 1.55, -.55, g);
  for (const s of [-1, 1]) { const dr = box(.04, 2.0, .98, fm(0xeeeae0), -2.9, 1.62, s * 1.55, g); dr.rotation.y = s * .25; }
}
pr.truckIn = new THREE.PointLight(0xffd8a0, 0, 5, 1.3); TRUCK.add(pr.truckIn); pr.truckIn.position.set(-1.6, 2.2, 0);
// walkie-talkies and a cardboard box (held)
const walkie = () => { const g = new THREE.Group(); WORLD.add(g); rbox(.07, .14, .04, .01, 0x1e1e24, 0, 0, 0, g); cyl(.007, .007, .12, 0x1e1e24, .02, .12, 0, 5, g); box(.03, .02, .005, glow(0x7fff7f, 2), 0, .03, .022, g, false); return g; };
pr.walk1 = walkie(); pr.walk2 = walkie();
pr.cbox = rbox(.5, .36, .4, .03, 0xb8925a, 0, 0, 0, WORLD);
// silhouettes in a lit window: flat cut-outs on the pane
const SIL = {};
function silTex(kind) {
  return pix(512, 512, (g, w, h) => {
    g.clearRect(0, 0, w, h); g.fillStyle = "#07060c";
    const person = (cx, s, arm) => {
      g.beginPath(); g.ellipse(cx, h * .34, 46 * s, 54 * s, 0, 0, Math.PI * 2); g.fill();                     // head
      g.beginPath(); g.moveTo(cx - 105 * s, h); g.quadraticCurveTo(cx - 100 * s, h * .52, cx, h * .5); g.quadraticCurveTo(cx + 100 * s, h * .52, cx + 105 * s, h); g.fill();
      g.lineWidth = 34 * s; g.lineCap = "round"; g.strokeStyle = "#07060c";
      if (arm === "wave") { g.beginPath(); g.moveTo(cx + 70 * s, h * .62); g.lineTo(cx + 120 * s, h * .38); g.lineTo(cx + 150 * s, h * .16); g.stroke(); }
      if (arm === "point") { g.beginPath(); g.moveTo(cx + 70 * s, h * .62); g.lineTo(cx + 150 * s, h * .56); g.lineTo(cx + 215 * s, h * .5); g.stroke(); }
    };
    if (kind === "wave1") person(w * .46, 1.25, "wave");
    if (kind === "wave2") { person(w * .3, 1.1, "wave"); person(w * .68, .95, "wave"); }
    if (kind === "point2") { person(w * .3, 1.1, "point"); person(w * .66, .95, "point"); }
    if (kind === "sit") { g.beginPath(); g.ellipse(w * .5, h * .42, 44, 52, 0, 0, Math.PI * 2); g.fill(); g.beginPath(); g.moveTo(w * .28, h); g.quadraticCurveTo(w * .3, h * .56, w * .5, h * .55); g.quadraticCurveTo(w * .7, h * .56, w * .72, h); g.fill(); g.fillRect(w * .1, h * .78, w * .8, 16); }
  });
}
pr.sil = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false }));
WORLD.add(pr.sil);
function silhouette(i, row, kind, side = 0) {          // on house i's pane: row 1 = the gable (upstairs), row 0 side -1/1 = ground left/right
  const ws = winsOf(i).filter((w) => w.row === row);
  const w = row === 1 ? ws[0] : ws.sort((a, b) => a.x - b.x)[side > 0 ? 1 : 0];
  w.m.getWorldPosition(V);
  const s = HOUSES[i].side;
  pr.sil.visible = true; pr.sil.material.map = SIL[kind]; pr.sil.material.needsUpdate = true;
  pr.sil.position.set(V.x, V.y - (row === 1 ? .04 : .05), V.z - s * .012);
  pr.sil.rotation.set(0, s > 0 ? Math.PI : 0, 0);
  const sc = row === 1 ? .82 : 1.15; pr.sil.scale.set(sc * 1.05, sc, 1);
  return w;
}
// the city: an apartment tower, far from Maple Street (x 300)
pr.city = new THREE.Group(); pr.city.position.set(300, 0, 0); WORLD.add(pr.city);
{
  const g = pr.city;
  box(80, .05, 30, fm(0x3c3d4a), 0, -.02, 0, g, false); box(80, .14, 3, walkM, 0, .07, 5, g, false);
  const tm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, emissive: 0xffffff, emissiveIntensity: 1 }); LATE.push([tm, "tower", "emissiveMap"]); LATE.push([tm, "towerBase"]);
  const tw = mesh(new THREE.BoxGeometry(22, 44, 14), tm, 0, 22, 14, g); void tw;
  for (const x of [-30, 30]) box(16, 26, 12, fm(0x2a2a3a), x, 13, 16, g);
  for (const x of [-14, 0, 14]) { cyl(.08, .1, 4, 0x2c2f3a, x, 2, 6.2, 8, g); box(.5, .14, .5, glow(0xffd08a, 2.4), x, 3.9, 5.8, g, false); }
}
pr.cityL = new THREE.PointLight(0xffb357, 0, 14, 1.2); pr.city.add(pr.cityL); pr.cityL.position.set(0, 3.6, 5.5);
// the hallway of photographs (x -300)
pr.hall = new THREE.Group(); pr.hall.position.set(-300, 0, 0); WORLD.add(pr.hall);
const FRAMES = [];
{
  const g = pr.hall, wall = fm(0x4a3428, { roughness: .95 }), floor = fm(0x3a2418), trim = fm(0x2a1a12);
  box(2.4, .05, 34, floor, 0, 0, -15, g, false); box(2.4, .05, 34, fm(0x2a1e18), 0, 2.7, -15, g, false);
  box(.08, 2.7, 34, wall, -1.2, 1.35, -15, g); box(.08, 2.7, 34, wall, 1.2, 1.35, -15, g); box(2.4, 2.7, .08, fm(0x120c08), 0, 1.35, -32, g);
  for (const s of [-1, 1]) box(.06, .12, 34, trim, s * 1.14, .06, -15, g);
  const runner = box(1.0, .01, 33, fm(0x6a2a24), 0, .03, -15, g, false); void runner;
  for (let k = 0; k < 26; k++) for (const s of [-1, 1]) {
    const z = .2 - k * 1.2 - (s > 0 ? .6 : 0), y = 1.55 + ((k + (s > 0 ? 1 : 0)) % 2) * .12;
    const fr = box(.06, .62, .5, fm(0x6a4a22, { metalness: .3, roughness: .5 }), s * 1.13, y, z, g);
    const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .7 }); LATE.push([m, k === 0 && s < 0 ? "frameEmpty" : "photo" + ((k * 2 + (s > 0 ? 1 : 0)) % 12)]);
    const ph = new THREE.Mesh(new THREE.PlaneGeometry(.4, .52), m); ph.position.set(s * 1.095, y, z); ph.rotation.y = -s * Math.PI / 2; g.add(ph);
    FRAMES.push({ fr, ph, k, s });
    if (k === 0 && s < 0) { const pm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .4, metalness: .5 }); LATE.push([pm, "plate"]); const pl = new THREE.Mesh(new THREE.PlaneGeometry(.3, .07), pm); pl.position.set(s * 1.095, y - .38, z); pl.rotation.y = -s * Math.PI / 2; g.add(pl); }
  }
}
pr.hallL = [0, 1, 2, 3].map((k) => { const l = new THREE.PointLight(0xffb070, 0, 7, 1.5); pr.hall.add(l); l.position.set(0, 2.3, -1 - k * 7); return l; });
// the window we look out of (camera-attached): an interior wall around the opening, a sill, curtains, optionally a desk
pr.frame = new THREE.Group(); scene.add(pr.frame);
{
  const g = pr.frame, wall = fm(0x3a3040, { roughness: .95 }), wood = fm(0xe8e0d0), cur = fm(0x5a4a6a, { side: THREE.DoubleSide });
  const W2 = .37, H2 = .215, T = .03;
  box(3, 1.2, .02, wall, 0, H2 + .6 + T, 0, g, false); box(3, 1.2, .02, wall, 0, -H2 - .6 - T, 0, g, false);
  box(1.2, 2.4, .02, wall, W2 + .6 + T, 0, 0, g, false); box(1.2, 2.4, .02, wall, -W2 - .6 - T, 0, 0, g, false);
  for (const s of [-1, 1]) { box(T * 2, H2 * 2 + T * 4, .05, wood, s * (W2 + T), 0, .01, g, false); box(W2 * 2 + T * 4, T * 2, .05, wood, 0, s * (H2 + T), .01, g, false); }
  box(W2 * 2 + .2, .03, .14, wood, 0, -H2 - T * 2, .07, g, false);
  for (const s of [-1, 1]) { const c = box(.16, H2 * 2 + .2, .02, cur, s * (W2 + .07), 0, .06, g, false); c.rotation.y = s * .2; }
  pr.desk = new THREE.Group(); g.add(pr.desk);
  box(1.4, .03, .5, fm(0x6a4a32), 0, -H2 - .1, .3, pr.desk, false);
  rbox(.36, .02, .26, .01, 0xf4efe4, -.12, -H2 - .075, .26, pr.desk, false);
  cyl(.035, .03, .08, 0xc8553d, .3, -H2 - .045, .28, 10, pr.desk, false);
  const lampG = new THREE.Group(); lampG.position.set(-.48, -H2 - .085, .24); pr.desk.add(lampG);
  cyl(.05, .06, .015, 0x2a2a30, 0, 0, 0, 10, lampG, false); const arm = cyl(.008, .008, .26, 0x2a2a30, 0, .13, 0, 6, lampG, false); arm.rotation.z = .3;
  const shade = mesh(new THREE.ConeGeometry(.06, .07, 10, 1, true), fm(0x2a2a30, { side: THREE.DoubleSide }), -.05, .25, 0, lampG, false); shade.rotation.z = -.7;
  pr.deskBulb = ico(.02, 1, glow(0xffe2a8, 3), -.04, .23, 0, lampG, false);
}
pr.roomL = new THREE.PointLight(0xffc890, 0, 3, 1.5); pr.frame.add(pr.roomL); pr.roomL.position.set(-.4, -.05, .5);
// autumn leaves on the ground
const LEAF_N = 420;
pr.leaves = new THREE.InstancedMesh(new THREE.PlaneGeometry(.12, .09), new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide, roughness: .9 }), LEAF_N);
WORLD.add(pr.leaves);
for (let k = 0; k < LEAF_N; k++) {
  const x = -20 + hash(k) * 40, z = (hash(k * 3) - .5) * 15, air = false;
  Q.setFromEuler(new THREE.Euler(air ? hash(k * 5) * 6 : -Math.PI / 2 + (hash(k * 5) - .5) * .4, hash(k * 9) * 6, 0));
  M4.compose(PP.set(x, air ? .4 + hash(k * 11) * 3 : gy(z) + .015, z), Q, SC.setScalar(.8 + hash(k * 13) * .6)); pr.leaves.setMatrixAt(k, M4);
  pr.leaves.setColorAt(k, tmpC.set([0xd9702a, 0xb84a2a, 0xe8a33a, 0xc8553d][k % 4]));
}

// ---------------------------------------------------------------- the cast (all optional per scene)
const CAST = {
  henderson: makeKid({ adult: true, top: 0x5a7aa8, inner: 0xe8e2d4, pants: 0xb8a07a, skin: 0xf0c8a8, skinD: 0xddae8c, hair: 0x6a4a32, shoe: 0x3a2a22, cast: true, seed: 31 }),
  okafor: makeKid({ adult: true, top: 0x7a5a48, inner: 0xe8dcc8, pants: 0x4a3a32, skin: 0x6b4630, skinD: 0x5a3a26, hair: 0xb8b8b8, shoe: 0x2a2220, cast: true, seed: 32 }),
  daughter: makeKid({ adult: true, top: 0x3f8a6a, inner: 0xe8e2d4, pants: 0x2a2a3a, skin: 0x7a5038, skinD: 0x664430, hair: 0x1e1612, shoe: 0xe8e2d4, long: true, cast: true, seed: 33 }),
  marcus: makeKid({ adult: true, top: 0xc63d2f, inner: 0xf4efe4, pants: 0x2a2a3a, skin: 0xa8704a, skinD: 0x8e5e40, hair: 0x1e1612, shoe: 0xf4efe4, cap: true, capC: 0x1e1e24, cast: true, seed: 34 }),
  mover1: makeKid({ adult: true, top: 0x3a4250, inner: 0x3a4250, pants: 0x3a4250, skin: 0xd8b090, skinD: 0xc8a080, hair: 0x2a2a2a, shoe: 0x1e1e24, cap: true, capC: 0x2a3a5a, cast: true, seed: 35 }),
  mover2: makeKid({ adult: true, top: 0x3a4250, inner: 0x3a4250, pants: 0x3a4250, skin: 0x9a6a48, skinD: 0x8a5a3a, hair: 0x2a2a2a, shoe: 0x1e1e24, cap: true, capC: 0x2a3a5a, cast: true, seed: 36 }),
  famDad: makeKid({ adult: true, top: 0x6a8a5a, inner: 0xe8e2d4, pants: 0x3a3a4a, skin: 0xf0c8a8, skinD: 0xddae8c, hair: 0x8a6a3a, shoe: 0x2a2220, cast: true, seed: 37 }),
  famMom: makeKid({ adult: true, top: 0x8a5a7a, inner: 0xe8e2d4, pants: 0x2a2a3a, skin: 0xf0c8a8, skinD: 0xddae8c, hair: 0x5a3a22, shoe: 0x2a2220, long: true, cast: true, seed: 38 }),
  owen: makeKid({ top: 0xd9483b, inner: 0xffffff, pants: 0x2f3b5c, skin: 0xf2cfb0, skinD: 0xe2b292, hair: 0xa0642a, shoe: 0xffffff, messy: true, cast: true, seed: 39 }),
  lily: makeKid({ top: 0x7a5ac8, inner: 0xffffff, pants: 0x2e2a3a, skin: 0xc98e64, skinD: 0xb27650, hair: 0x1e1b18, shoe: 0xe8e2d4, long: true, cast: true, seed: 40 }),
};
const CASTL = Object.values(CAST);
const SCN0 = null; void SCN0;

// ---------------------------------------------------------------- scene helpers
const CAMP = new THREE.Vector3(), CAML = new THREE.Vector3();
function setLook(name) {
  const Lk = LK[name];
  skyU.uTop.value.set(Lk.top); skyU.uMid.value.set(Lk.mid); skyU.uBot.value.set(Lk.bot); skyU.uGlowC.value.set(Lk.glowC);
  skyU.uGlow.value = Lk.glow; skyU.uStars.value = Lk.stars; skyU.uHz.value = Lk.hz;
  scene.fog.color.set(Lk.fog); scene.fog.near = Lk.fn; scene.fog.far = Lk.ff;
  hemi.color.set(Lk.hs); hemi.groundColor.set(Lk.hg); hemi.intensity = Lk.hi;
  sun.color.set(Lk.sunC); sun.intensity = Lk.si;
  const lit = Lk.lamps;
  lampHeadM.color.set(0xffd08a).multiplyScalar(lit > .5 ? 2.4 : lit > 0 ? 1.1 : .5);
  coneM.uniforms.uI.value = lit > .5 ? .07 : 0;
  for (const w of WIN) w.m.material = Lk.win === "day" ? winDay : (hash(w.k * 3.1) < .3 ? winOn : winOff);
  if (Lk.win === "one") HOUSES.forEach((h, i) => { const ws = winsOf(i); ws.forEach((w, j) => (w.m.material = j === Math.floor(hash(i * 5.3) * 3) ? winOn : winOff)); });
  return Lk;
}
function houseWin(i, mode) {          // "on" | "off" | [left, right, gable]
  const ws = winsOf(i).sort((a, b) => (a.row - b.row) || (a.x - b.x) * HOUSES[i].side);
  ws.forEach((w, j) => (w.m.material = (mode === "on" || (Array.isArray(mode) && mode[j])) ? winOn : (LK[CUR.look].win === "day" ? winDay : winOff)));
  return ws;
}
function lampsOn(states) { LAMPS.forEach((L, i) => { const on = states[i]; L.bulb.material = on ? lampHeadM : winOff; L.cone.visible = !!on; }); }
const stand = (P, x, z, ry, o = {}) => { show(P, true); applyPose(P, pose({ x, z, ry, ...o })); setFace(P, o.face || { mouth: "smile" }); };
const holdAt = (obj, P, k, off) => { P.base.updateMatrixWorld(true); P.hand[k].getWorldPosition(V); obj.position.copy(V).add(off); obj.visible = true; };
const CUR = { look: "night" };

// ---------------------------------------------------------------- the scene library: look, camera [pos, target, fov], setup
const SCN = {
  // ---- FILE 02: The One Light Rule (Danny: north house 3 at x 0; the Hendersons, number nine: south house 10 at x 4.5)
  street_lights_wide: { look: "night", cam: [[-15, 7.8, -1.2], [6, 1.6, 2.2], 40], moon: [10, 9] },
  house9_dark: { look: "night", cam: [[4.6, 1.7, 5.0], [4.5, 2.7, -8], 40], moon: [-14, 12], set() { houseWin(10, "off"); } },
  house9_lights_off: { look: "night", cam: [[-3.5, 1.5, -1.0], [5.5, 2.2, -8], 40], moon: [16, 14], set() { houseWin(10, "off"); houseWin(9, [0, 1, 0]); houseWin(11, [1, 0, 0]); } },
  street_dusk: { look: "dusk", cam: [[-7, 1.8, -1.5], [10, 1.5, 4.2], 38] },
  kitchen_window: { look: "night", cam: [[.4, 1.75, 2.2], [-1.6, 1.6, 6.9], 38], moon: null, set() { houseWin(3, [1, 0, 0]); pr.winL.position.set(-2, 1.5, 6.3); pr.winL.intensity = 2; } },
  porch_casserole: { look: "day", cam: [[6.4, 1.25, -3.6], [4.5, .45, -6.7], 34], set() { pr.cass.visible = true; pr.cass.position.set(4.6, .3, -6.95); pr.cass.rotation.y = Math.PI; } },
  truck_house9: { look: "day", cam: [[11.5, 1.7, 3.2], [3.0, 1.5, -3.0], 38], set() {
    TRUCK.visible = true; TRUCK.position.set(4.2, 0, -1.7); TRUCK.rotation.y = 0; pr.back.visible = true; pr.truckIn.intensity = 0;
    stand(CAST.henderson, 6.5, -4.4, face(6.5, -4.4, 11.5, 3.2), { a: [[.1, .2, .3], [.1, 2.2, .4]], face: { mouth: "grin" } });
    stand(CAST.mover1, 1.0, -2.8, 1.2, { a: [[1.2, .2, 1.2], [1.2, .2, 1.2]] }); holdAt(pr.cbox, CAST.mover1, 0, V2.set(.2, .05, .0)); } },
  bedroom_view: { look: "night", cam: [[.3, 4.2, 6.78], [4.5, 2.1, -7], 42], frame: true, moon: [-9, 9], set() { houseWin(10, "off"); } },
  lamps_flicker: { look: "night", cam: [[16, 1.25, 3.2], [-10, 2.1, 4.3], 38], moon: [-6, 12], flicker: true, set() { lampsOn([0, 1, 1, 1, 1, 1, 1]); LAMPS[0].bulb.material = winOff; } },
  dog_lawn: { look: "night", cam: [[5.9, .75, -2.3], [4.6, .55, -6.0], 36], moon: null, set() { houseWin(10, "off"); pr.dog.visible = true; pr.dog.position.set(4.6, .12, -6.1); pr.dog.rotation.y = 0; } },
  front_door_night: { look: "night", cam: [[1.3, 1.45, 3.3], [0, 1.25, 6.9], 38], moon: null, set() { porch(3); pr.porchL.intensity = 5; } },
  house9_porch_light: { look: "night", cam: [[5.7, 1.5, 3.2], [4.5, 1.7, -7], 40], moon: [10, 12], set() { houseWin(10, "off"); porch(10); } },
  camera_tripod: { look: "night", cam: [[6.6, 1.7, -2.6], [4.3, 1.1, -6.8], 36], moon: null, set() {
    houseWin(10, "off"); pr.tripod.visible = true; pr.tripod.position.set(5.3, .28, -6.4); pr.tripod.rotation.y = .4;
    stand(CAST.henderson, 4.2, -6.75, face(4.2, -6.75, 0, 7), { y: .28, abs: true, a: [[.1, .2, .3], [.2, 2.5, .5]], hp: -.35, face: { mouth: "smile" } }); porch(10, false); pr.winL.position.set(5.8, 1.6, -3.2); pr.winL.intensity = 2.5; } },
  footage_street: { look: "footage", cam: [[5.1, 1.15, -6.2], [-4, .3, .5], 50], footage: true, set() { houseWin(10, "off"); pr.blob.visible = true; pr.blob.position.set(-3.6, .03, 2.7); pr.blob.scale.setScalar(1.25); } },
  footage_driveway: { look: "footage", cam: [[5.1, 1.15, -6.2], [4.5, .15, -2.6], 50], footage: true, set() { houseWin(10, "off"); pr.blob.visible = true; pr.blob.position.set(4.7, .16, -4.6); pr.blob.scale.setScalar(.85); } },
  house9_all_lit: { look: "night", cam: [[7.4, 1.9, 3.0], [4.5, 2.1, -7], 40], moon: [12, 12], set() { houseWin(10, "on"); porch(10); pr.winL.position.set(4.5, 1.6, -6.0); pr.winL.intensity = 7; } },
  city_windows: { look: "night", cam: [[306, 1.4, -9], [300, 17, 14], 50], moon: [-18, 12], set() { pr.city.visible = true; pr.cityL.intensity = 10; } },
  // ---- FILE 03: 13 Maple Street (number 11: north house 3 at x 0; number 15: north house 4 at x 9; thirteen squeezes in at x 4.5)
  mailboxes_11_15: { look: "night", cam: [[4.5, 1.25, .6], [4.5, .95, 6.5], 42], moon: [8, 10], set() { TREE_G[1].visible = false; pr.mb[11].visible = pr.mb[15].visible = true; pr.mb[11].position.set(2.4, .12, 5.75); pr.mb[15].position.set(6.6, .12, 5.75); hideLamp(2); } },
  house13_night: { look: "night", cam: [[4.5, 1.6, -.6], [4.5, 3.4, 9], 46], moon: [12, 16], set() { TREE_G[1].visible = false; pr.h13.visible = true; pr.mb[13].visible = pr.mb[11].visible = pr.mb[15].visible = true; pr.mb[13].position.set(5.3, .12, 5.75); pr.mb[11].position.set(2.4, .12, 5.75); pr.mb[15].position.set(6.6, .12, 5.75); hideLamp(2); pr.porchL.position.set(4.5, 2.2, 6.6); pr.porchL.intensity = 8; } },
  empty_lot_night: { look: "night", cam: [[4.5, 1.6, -.6], [4.5, 3.4, 9], 46], moon: [12, 16], set() { TREE_G[1].visible = false; pr.mb[11].visible = pr.mb[15].visible = true; pr.mb[11].position.set(2.4, .12, 5.75); pr.mb[15].position.set(6.6, .12, 5.75); hideLamp(2); } },
  pizza_car_street: { look: "night", cam: [[-2.6, .85, -2.4], [6, 1.0, 1.7], 38], moon: [-10, 12], set() { pr.gino.visible = true; pr.gino.position.set(3.2, 0, 1.75); pr.gino.rotation.y = 0; pr.carL.intensity = 26; pr.carL.position.set(5.1, .75, 1.75); pr.carL.target.position.set(16, 0, 1.75); } },
  house13_door: { look: "night", cam: [[3.7, 1.75, 4.2], [4.5, 1.25, 7.2], 36], moon: null, set() { TREE_G[1].visible = false;
    pr.h13.visible = true; hideLamp(2); pr.porchL.position.set(4.5, 2.2, 6.9); pr.porchL.intensity = 7; pr.h13door.rotation.y = .5; pr.h13gap.visible = true;
    stand(CAST.marcus, 4.35, 6.25, 0, { a: [[.9, .15, 1.0], [.9, .15, 1.0]] }); holdAt(pr.cbox, CAST.marcus, 0, V2.set(.17, .02, .12)); pr.cbox.scale.set(.85, .2, .85); pr.cbox.material = pizzaBoxM; } },
  hallway_photos: { look: "interior", cam: [[-300.35, 1.5, 1.6], [-300.1, 1.45, -12], 40], set() { pr.hall.visible = true; pr.hallL.forEach((l) => (l.intensity = 5)); } },
  // ---- FILE 04: The October Truck (twenty two: north house 4 at x 9, yellow; Lily: south house 11 at x 13.5)
  truck_dawn_22: { look: "dawn", cam: [[1.4, 1.5, -2.9], [9.5, 1.7, 4.5], 40], autumn: true, set() {
    house22(); TRUCK.visible = true; TRUCK.position.set(8.2, 0, 1.75); TRUCK.rotation.y = Math.PI; pr.back.visible = false;
    stand(CAST.mover1, 11.2, 4.4, face(11.2, 4.4, 11.6, 7.2), { a: [[1.2, .2, 1.2], [1.2, .2, 1.2]] }); holdAt(pr.cbox, CAST.mover1, 0, V2.set(.2, .05, .15));
    stand(CAST.mover2, 10.6, 3.4, face(10.6, 3.4, 8, 1.8), { a: [[.1, .15, .3], [.1, .15, .3]] }); } },
  house22_dark: { look: "night", cam: [[9.8, 1.5, -2.0], [9, 2.5, 8], 40], autumn: true, moon: [-12, 12], set() { house22(); houseWin(4, "off"); } },
  street_autumn: { look: "autumn", cam: [[-5, 2.3, -2.6], [11, 1.2, 4.6], 40], autumn: true, set() { house22(); } },
  kids_walkie: { look: "dusk", cam: [[11.6, 1.35, 1.6], [9.3, .85, 4.7], 36], autumn: true, set() {
    house22();
    stand(CAST.lily, 8.75, 4.8, face(8.75, 4.8, 10, 4.6) - .3, { a: [[.1, .15, .3], [.9, .1, 1.7]], hy: .2, face: { mouth: "smile" } }); holdAt(pr.walk1, CAST.lily, 1, V2.set(0, .05, .02));
    stand(CAST.owen, 9.85, 4.55, face(9.85, 4.55, 8.75, 4.8) + .35, { a: [[.9, .1, 1.7], [.1, .15, .3]], face: { mouth: "grin", eyes: "happy" } }); holdAt(pr.walk2, CAST.owen, 0, V2.set(0, .05, .02)); } },
  bedroom_view_22: { look: "night", cam: [[9.4, 4.2, -7.45], [9, 2.2, 7], 42], frame: true, autumn: true, moon: [9, 10], set() { house22(); houseWin(4, [1, 0, 1]); } },
  truck_midnight: { look: "night", cam: [[17.5, 1.6, -1.6], [8.5, 1.3, 3.0], 38], autumn: true, moon: [-10, 11], set() { house22(); houseWin(4, "off"); TRUCK.visible = true; TRUCK.position.set(11.4, 0, 1.75); TRUCK.rotation.y = 0; pr.back.visible = true; pr.truckIn.intensity = 4;
    stand(CAST.mover1, 8.2, 2.85, face(8.2, 2.85, 6.5, 1.8)); stand(CAST.mover2, 8.2, .6, face(8.2, .6, 6.5, 1.8)); } },
  family_ramp: { look: "night", cam: [[1.6, 1.9, 5.0], [8.2, 1.2, 1.9], 38], autumn: true, set() { house22(); houseWin(4, "off"); TRUCK.visible = true; TRUCK.position.set(11.4, 0, 1.75); TRUCK.rotation.y = 0; pr.back.visible = true; pr.truckIn.intensity = 5;
    stand(CAST.mover1, 8.0, 3.0, face(8.0, 3.0, 4, 3)); stand(CAST.mover2, 8.0, .5, face(8.0, .5, 4, 1));
    stand(CAST.famDad, 7.75, 1.75, Math.PI / 2, { y: .38, abs: true, a: [[.6, .1, 1.4], [.1, .15, .3]] }); stand(CAST.famMom, 6.85, 1.9, Math.PI / 2 + .1, { y: .12, abs: true });
    stand(CAST.owen, 6.1, 2.2, Math.PI / 2 + .25, { a: [[.9, .1, 1.7], [.1, .15, .3]], face: { mouth: "flat" } }); holdAt(pr.walk2, CAST.owen, 0, V2.set(0, .05, .02)); } },
  truck_fog: { look: "fog", cam: [[2.5, 1.3, .6], [-30, 1.3, 1.6], 36], autumn: true, set() { TRUCK.visible = true; TRUCK.position.set(-12, 0, 1.75); TRUCK.rotation.y = Math.PI; pr.back.visible = false; } },
  kitchen_boxes: { look: "night", cam: [[16.6, 1.6, -3.2], [15.5, 1.5, -6.95], 30], autumn: true, moon: null, set() { TREE_G[7].visible = false; houseWin(11, [0, 1, 0]); silhouette(11, 0, "sit", 1); pr.winL.position.set(15.5, 1.5, -6.2); pr.winL.intensity = 3; } },
  // ---- FILE 05: The 3 AM Wave (Mr. Okafor: south house 10 at x 4.5, blue; the narrator looks out from the north side)
  window_wave_far: { look: "night", cam: [[4.55, 4.25, 7.6], [4.5, 4.05, -7], 7], frame: true, moon: [-6, 4], set() { okafor(); houseWin(10, [0, 0, 1]); silhouette(10, 1, "wave1"); } },
  okafor_house_dark: { look: "night", cam: [[4.6, 1.7, 3.0], [4.5, 2.8, -8], 40], moon: [12, 12], set() { okafor(); houseWin(10, "off"); } },
  my_window_inside: { look: "night", cam: [[4.55, 4.28, 7.95], [4.5, 3.3, -7], 46], frame: true, desk: true, moon: [-16, 8], set() { okafor(); houseWin(10, "off"); } },
  street_morning_okafor: { look: "day", cam: [[7.0, 1.5, -1.4], [5.9, 1.25, -5.7], 34], set() { okafor(); pr.mb[11].visible = true; pr.mb[11].position.set(6.3, .12, -5.75); pr.mb[11].rotation.y = Math.PI;
    stand(CAST.okafor, 5.8, -5.6, face(5.8, -5.6, 7, -1.4), { a: [[.1, .15, .3], [1.0, .15, .6]], hp: .05, face: { mouth: "flat" } }); } },
  okafor_daughter: { look: "day", cam: [[2.2, 1.45, -.9], [4.6, 1.1, -5.2], 36], set() { okafor(); pr.sedan.visible = true; pr.sedan.position.set(6.4, 0, -4.9); pr.sedan.rotation.y = Math.PI / 2;
    stand(CAST.daughter, 4.3, -5.0, face(4.3, -5.0, 2.2, -.9), { a: [[.55, .25, 1.0], [.55, .25, 1.0]], face: { mouth: "smile" } }); holdAt(pr.cbox, CAST.daughter, 0, V2.set(.2, .0, .1)); } },
  okafor_house_lit: { look: "dusk", cam: [[7.2, 1.7, 2.0], [4.5, 2.2, -7], 40], set() { okafor(); houseWin(10, [1, 1, 0]); porch(10); pr.sedan.visible = true; pr.sedan.position.set(6.4, 0, -4.9); pr.sedan.rotation.y = Math.PI / 2; } },
  window_wave_two: { look: "night", cam: [[4.55, 4.25, 7.6], [4.5, 4.05, -7], 7], frame: true, moon: [-6, 4], set() { okafor(); houseWin(10, [0, 0, 1]); silhouette(10, 1, "wave2"); } },
  window_point: { look: "night", cam: [[4.55, 4.25, 7.6], [4.5, 4.05, -7], 7], frame: true, moon: [-6, 4], set() { okafor(); houseWin(10, [0, 0, 1]); silhouette(10, 1, "point2"); } },
};
const pizzaBoxM = fm(0xf0e6d0);
const cboxM = pr.cbox.material;
function hideLamp(i) { LAMPS[i].g.visible = false; }
function house22() { HOUSES[4].wallM.color.set(0xe8c860); TREE_G[2].userData.leaf.color.set(0xc8452a); TREE_G[1].userData.leaf.color.set(0xd9702a); }
function okafor() { HOUSES[10].wallM.color.set(0x6a8ab8); }


// ---------------------------------------------------------------- winter (FILE 06, FILE 07): snow, a snowman, Christmas lights, carolers, the oak
LK.snownight = { ...LK.night, hi: 1.15, hs: 0x8090d8, hg: 0x5a6490, fog: 0x2a3466, fn: 20, ff: 90, glow: .8 };
LK.snowday = { ...LK.day, top: 0x9fb4cc, mid: 0xe4ecf2, bot: 0xb8c4d0, glow: .3, hi: 1.0, hs: 0xe8f0ff, hg: 0x9aa4b8, si: 2.4, sun: [-.5, .9, .6], fog: 0xd8e0ea, fn: 30, ff: 160 };
LK.snowdusk = { ...LK.dusk, top: 0x2a3070, mid: 0xe8907a, hi: .9, hg: 0x6a5a78, si: 2.6 };
const WMAT = [lawnM, farLawnM, walkM, curbM];
const WMAT0 = WMAT.map((m) => m.color.getHex());
const ROOF0 = HOUSES.map((h) => h.roofM.color.getHex());
function winterOn(on) {
  const cols = [0xe8eef8, 0xe4eaf6, 0xd4dae6, 0xe0e4ee];
  WMAT.forEach((m, i) => m.color.set(on ? cols[i] : WMAT0[i]));
  HOUSES.forEach((h, i) => h.roofM.color.set(on ? 0xeef2fa : ROOF0[i]));
  if (on) TREE_G.forEach((g) => g.userData.leaf.color.set(0x2f5a44));
}
const FLAKE_N = 900;
pr.flakes = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.022, 0), glow(0xf4f8ff, 1.2), FLAKE_N); WORLD.add(pr.flakes);
function flakesAround(c, r = 9) { for (let k = 0; k < FLAKE_N; k++) { M4.compose(PP.set(c.x + (hash(k) - .5) * r * 2, .2 + hash(k * 3) * 6, c.z + (hash(k * 7) - .5) * r * 2), Q.identity(), SC.setScalar(.6 + hash(k * 9) * .9)); pr.flakes.setMatrixAt(k, M4); } pr.flakes.instanceMatrix.needsUpdate = true; pr.flakes.visible = true; }
// the snowman: friendly coal eyes and a stone smile
pr.snowman = new THREE.Group(); WORLD.add(pr.snowman);
{
  const g = pr.snowman, snowM2 = fm(0xf2f6fc, { roughness: .95 }), coal = fm(0x18161c, { roughness: .4 }), stick = fm(0x5a3e28);
  ico(.5, 2, snowM2, 0, .45, 0, g); ico(.36, 2, snowM2, 0, 1.12, 0, g); const head = ico(.26, 2, snowM2, 0, 1.62, 0, g); void head;
  for (const s2 of [-1, 1]) ico(.035, 1, coal, s2 * .09, 1.69, .225, g);
  for (let k = 0; k < 5; k++) { const a = -.5 + k * .25; ico(.02, 0, coal, Math.sin(a) * .13, 1.55 - Math.cos(a) * .04 + .04, .235 - Math.abs(Math.sin(a)) * .03, g); }
  const nose = mesh(new THREE.ConeGeometry(.04, .22, 8), fm(0xe8742a), 0, 1.62, .34, g); nose.rotation.x = Math.PI / 2;
  for (const s2 of [-1, 1]) { const arm = cyl(.018, .012, .7, stick, s2 * .55, 1.28, 0, 5, g); arm.rotation.z = s2 * -1.0; }
  for (let k = 0; k < 3; k++) ico(.03, 0, coal, 0, .95 + k * .17, .35 - Math.abs(k - 1) * .02, g);
  pr.scarfM = fm(0x8a8a92); const sc = mesh(new THREE.TorusGeometry(.24, .06, 6, 14), pr.scarfM, 0, 1.4, 0, g); sc.rotation.x = Math.PI / 2;
  pr.scarfTail = box(.12, .42, .04, pr.scarfM, .12, 1.2, .26, g);
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
}
// Christmas lights along every eave
const XN = HOUSES.length * 30;
pr.xmas = new THREE.InstancedMesh(new THREE.SphereGeometry(.035, 6, 4), new THREE.MeshBasicMaterial({ color: 0xffffff }), XN); WORLD.add(pr.xmas);
{ let k = 0; for (const H of HOUSES) for (let j = 0; j < 30; j++) { const x = H.x - 3.4 + j * .235; M4.compose(PP.set(x, HWH + .02 - Math.abs(Math.sin(j * 1.3)) * .05, H.side * 6.93), Q.identity(), SC.setScalar(1)); pr.xmas.setMatrixAt(k, M4); pr.xmas.setColorAt(k, tmpC.set([0xff3a3a, 0x3aff6a, 0xffc83a, 0x4a8aff][j % 4]).multiplyScalar(2.2)); k++; } }
// the oak at the bottom of the street, and the stop sign
pr.oak = tree(-31, 5.4, 2.3, 4); pr.oak.visible = false;
pr.stop = new THREE.Group(); pr.stop.position.set(-28.4, 0, 3.95); WORLD.add(pr.stop);
cyl(.04, .05, 2.5, 0x8a8a92, 0, 1.25, 0, 8, pr.stop);
{ const sm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .5 }); LATE.push([sm, "stop"]); const oc = new THREE.Mesh(new THREE.CylinderGeometry(.36, .36, .03, 8), [fm(0xc8302a), sm, sm]); oc.rotation.set(Math.PI / 2, 0, Math.PI / 8); oc.position.y = 2.45; pr.stop.add(oc); }
// carolers: coats and hats, songbooks, candles
const coat = (c, o = {}) => makeKid({ top: c, inner: 0xf0ece4, pants: 0x2a2a36, skin: o.skin ?? 0xf0c8a8, skinD: o.skinD ?? 0xddae8c, hair: o.hair ?? 0x5a3a22, shoe: 0x2a2220, cap: true, capC: o.hat ?? 0xc8302a, cast: true, adult: !!o.adult, long: !!o.long, seed: o.seed ?? 50 });
const CAROL = [
  coat(0x2f5a8a, { adult: true, seed: 51 }), coat(0x8a2f3a, { adult: true, long: true, hat: 0xf0ece4, seed: 52, skin: 0x7a5038, skinD: 0x664430, hair: 0x1e1612 }),
  coat(0x3a6a4a, { adult: true, seed: 53, hat: 0x2a2a36 }), coat(0x6a4a8a, { seed: 54, hat: 0xe8c860 }), coat(0xc8853a, { adult: true, long: true, seed: 55, hat: 0x3a6a4a }),
  coat(0x4a4a5a, { adult: true, seed: 56, skin: 0xa8704a, skinD: 0x8e5e40, hair: 0x1e1612, hat: 0x8a2f3a }), coat(0x2f7a8a, { seed: 57, hat: 0xc8302a }),
  coat(0x8a6a4a, { adult: true, seed: 58, hat: 0x2f5a8a }), coat(0xb83a4a, { adult: true, long: true, seed: 59, hat: 0xf0ece4 }), coat(0x5a7a3a, { seed: 60, hat: 0x6a4a8a }),
  coat(0x3a3a6a, { adult: true, seed: 61, hat: 0xc8853a }), coat(0xd9483b, { seed: 62, hat: 0xd9483b }),               // 11: Leo, red hat
];
const GHOSTM = new THREE.MeshBasicMaterial({ color: 0xc8d4ff, transparent: true, opacity: .22, depthWrite: false });
const GHOST = makeKid({ adult: true, long: true, mat: GHOSTM, seed: 63 });
GHOST.basics.forEach((b) => (b.visible = false)); Object.values(GHOST.MO).forEach((m) => (m.visible = false)); GHOST.hl.forEach((h) => (h.visible = false));
const BOOKS = CAROL.map(() => { const b = rbox(.2, .26, .03, .01, 0x2a3a5a, 0, 0, 0, WORLD); b.castShadow = true; return b; });
const CANDLES = CAROL.map(() => ico(.03, 1, glow(0xffc870, 3), 0, 0, 0, WORLD, false));
pr.candleL = new THREE.PointLight(0xffb060, 0, 8, 1.3); scene.add(pr.candleL);
function carolers(pts, ry, o = {}) {
  CAROL.forEach((P, i) => {
    if (i >= pts.length) return;
    const [x, z] = pts[i];
    stand(P, x, z, typeof ry === "function" ? ry(x, z, i) : ry, { a: [[.95, .12, 1.5], [.95, .12, 1.5]], hp: .25, face: { mouth: i % 3 ? "o" : "smile", eyes: "half" } });
    P.base.updateMatrixWorld(true); P.hand[0].getWorldPosition(V); P.hand[1].getWorldPosition(V2); V.add(V2).multiplyScalar(.5);
    BOOKS[i].visible = true; BOOKS[i].position.copy(V).add(PP.set(0, .08, 0)); BOOKS[i].rotation.set(-.9, P.base.rotation.y, 0);
    if (i % 2 === 0) { CANDLES[i].visible = true; CANDLES[i].position.copy(V).add(PP.set(.12, .18, 0)); }
  });
  const c = new THREE.Vector3(); pts.slice(0, CAROL.length).forEach(([x, z]) => c.add(V.set(x, 1.4, z))); c.multiplyScalar(1 / Math.min(pts.length, CAROL.length));
  pr.candleL.position.copy(c); pr.candleL.intensity = o.candle ?? 6;
}
const LINE = (x0, z0, dx, dz, n = 12) => Array.from({ length: n }, (_, i) => [x0 + dx * i + (hash(i * 3) - .5) * .25, z0 + dz * i + (hash(i * 5) - .5) * .2]);
Object.assign(SCN, {
  // ---- FILE 06: The Snowman Rule (the narrator: north house 3 at x 0)
  snowman_yard_night: { look: "snownight", winter: true, cam: [[2.6, 1.25, 1.2], [1.0, 1.05, 6.2], 36], moon: [-12, 10], set() { snowman(1.0, 6.25, Math.PI); houseWin(3, [0, 0, 1]); } },
  snow_street_wide: { look: "snownight", winter: true, xmas: true, cam: [[-15, 7.8, -1.2], [6, 1.6, 2.2], 40], moon: [10, 9], set() { flakesAround(V.set(-4, 0, 1), 12); } },
  snow_street_day: { look: "snowday", winter: true, cam: [[-7, 1.9, -1.6], [10, 1.4, 4.2], 38], set() { flakesAround(V.set(-3, 0, 0), 10); } },
  snowman_yard_day: { look: "snowday", winter: true, cam: [[2.3, 1.2, 2.6], [.9, 1.15, 6.3], 34], set() { snowman(1.0, 6.25, Math.PI); } },
  porch_neighbors: { look: "snowday", winter: true, cam: [[3.6, 1.6, 2.2], [.2, 1.1, 6.4], 38], set() {
    snowman(2.2, 5.95, Math.PI + .3);
    [[-.7, 6.55], [.1, 6.62], [.85, 6.5], [-1.4, 6.3]].forEach(([x, z], i) => stand([CAST.henderson, CAST.okafor, CAST.famMom, CAST.daughter][i], x, z, face(x, z, 2.2, 5.95), { y: .28, abs: true, a: [[.1, .15, .3], [.1, .15, .3]], face: { mouth: i === 1 ? "flat" : "o" } })); } },
  bedroom_view_snow: { look: "snownight", winter: true, frame: true, cam: [[.3, 4.2, 6.78], [1.2, .6, 4.4], 42], moon: null, set() { snowman(1.0, 6.0, 0); flakesAround(V.set(1, 0, 4), 6); } },
  snowman_closer: { look: "snownight", winter: true, cam: [[2.9, 1.2, 1.6], [.6, 1.0, 6.4], 36], moon: [-14, 12], set() { snowman(.2, 6.45, 0); houseWin(3, [0, 0, 1]); } },
  snowman_window: { look: "snownight", winter: true, cam: [[1.6, .75, 3.6], [-.2, 2.4, 6.9], 40], moon: null, set() { snowman(-.25, 6.62, 0); houseWin(3, [0, 0, 1]); pr.winL.position.set(0, 4.0, 6.2); pr.winL.intensity = 2; } },
  my_house_snow: { look: "snowdusk", winter: true, xmas: true, cam: [[3.2, 1.6, 1.2], [0, 2.0, 7], 40], set() { houseWin(3, [1, 0, 1]); } },
  // ---- FILE 07: The Thirteenth Caroler
  carolers_street: { look: "snownight", winter: true, xmas: true, cam: [[9.5, 1.5, 1.2], [3.0, 1.1, 4.6], 38], moon: [12, 10], set() { carolers(LINE(1.0, 4.65, .62, 0), -Math.PI / 2 + .25); flakesAround(V.set(4, 0, 3), 8); } },
  christmas_lights_wide: { look: "snownight", winter: true, xmas: true, cam: [[-14, 6.5, -1.5], [6, 1.6, 2.6], 40], moon: [12, 8], set() { flakesAround(V.set(-5, 0, 1), 12); } },
  carolers_lamp: { look: "snownight", winter: true, xmas: true, cam: [[4.7, 2.2, -1.4], [4.5, 1.2, 4.2], 42], set() { carolers(LINE(1.2, 4.55, .6, 0), Math.PI, { candle: 5 }); flakesAround(V.set(4.5, 0, 3), 7); } },
  carolers_oak: { look: "snownight", winter: true, cam: [[-24.5, 1.8, -.8], [-30, 1.6, 4.8], 40], moon: [10, 14], set() { pr.oak.visible = true; pr.stop.visible = true;
    const ring = Array.from({ length: 12 }, (_, i) => { const a = -1.2 + i * .22; return [-29.2 + Math.cos(a) * 1.9, 3.9 + Math.sin(a) * 1.4]; }); carolers(ring, (x, z) => face(x, z, -29.2, 3.9)); flakesAround(V.set(-29, 0, 3), 8); } },
  kitchen_window_snow: { look: "snownight", winter: true, xmas: true, cam: [[.4, 1.75, 2.2], [-1.6, 1.6, 6.9], 38], moon: null, set() { houseWin(3, [1, 0, 0]); pr.winL.position.set(-2, 1.5, 6.3); pr.winL.intensity = 2; flakesAround(V.set(-1, 0, 4), 5); } },
  carolers_close: { look: "snownight", winter: true, xmas: true, cam: [[9.6, 1.35, 3.1], [7.4, 1.05, 4.6], 36], set() {
    carolers(LINE(1.0, 4.65, .6, 0), Math.PI, { candle: 4 }); show(GHOST, true); applyPose(GHOST, pose({ x: 8.3, z: 4.75, ry: Math.PI - .3, a: [[.9, .12, 1.4], [.9, .12, 1.4]], hp: .2 })); flakesAround(V.set(8, 0, 4), 4); } },
});
function snowman(x, z, ry) { pr.snowman.visible = true; pr.snowman.position.set(x, gy(z), z); pr.snowman.rotation.y = ry; }

// ---------------------------------------------------------------- render one still: STILL(id, variant) (variant "b" moves in closer)
const MOONTMP = new THREE.Euler();
function STILL(id, variant = "a") {
  const sp = SCN[id]; if (!sp) throw new Error("no scene " + id);
  CUR.look = sp.look;
  // reset
  for (const P of CASTL) show(P, false); for (const P of CAROL) show(P, false); show(GHOST, false);
  BOOKS.forEach((b) => (b.visible = false)); CANDLES.forEach((c) => (c.visible = false)); pr.candleL.intensity = 0;
  [pr.flakes, pr.snowman, pr.xmas, pr.oak, pr.stop].forEach((o) => (o.visible = false)); winterOn(false);
  [pr.cass, pr.tripod, pr.blob, pr.dog, pr.gino, pr.sedan, pr.h13, pr.city, pr.hall, pr.frame, pr.desk, pr.sil, pr.walk1, pr.walk2, pr.cbox, pr.leaves, TRUCK].forEach((o) => (o.visible = false));
  Object.values(pr.mb).forEach((m) => { m.visible = false; m.rotation.y = 0; });
  RINGS.forEach((r) => (r.g.visible = false)); ball.visible = false; partM.visible = false; snow.visible = false;
  pr.cbox.scale.set(1, 1, 1); pr.cbox.material = cboxM; pr.h13door.rotation.y = 0; pr.h13gap.visible = false;
  porch(0, false); pr.winL.intensity = 0; pr.carL.intensity = 0; pr.cityL.intensity = 0; pr.truckIn.intensity = 0; pr.hallL.forEach((l) => (l.intensity = 0));
  HOUSES.forEach((h, i) => h.wallM.color.set(WALL0[i])); TREE_G.forEach((g) => (g.visible = true)); TREE_G.forEach((g, i) => g.userData.leaf.color.set(LEAF0[i]));
  LAMPS.forEach((L) => { L.g.visible = true; L.bulb.material = lampHeadM; L.cone.visible = true; });
  const Lk = setLook(sp.look);
  WORLD.visible = true;
  // camera
  const [p, l, fov] = sp.cam;
  CAMP.set(...p); CAML.set(...l);
  if (variant === "b") { CAMP.lerp(CAML, sp.frame ? .0 : .3); CAML.x += (hash(id.length) - .5) * .4; }
  camera.position.copy(CAMP); camera.fov = variant === "b" && sp.frame ? fov * .7 : fov; camera.updateProjectionMatrix(); camera.lookAt(CAML); camera.updateMatrixWorld();
  sky.position.copy(camera.position);
  // lights
  lamp.intensity = 0; fill.intensity = 0; rim.intensity = 0; headL.intensity = 0; poolL.forEach((x) => (x.intensity = 0));
  if (Lk.lamps > .5) {
    lamp.color.set(0xffb357); lamp.angle = .95; lamp.penumbra = .55; lamp.distance = 16; lamp.decay = 1.1; lamp.intensity = 40;
    const near = LAMPS.slice().sort((a, b) => a.head.distanceTo(CAML) - b.head.distanceTo(CAML));
    lamp.position.copy(near[0].head); lamp.target.position.set(near[0].x, 0, near[0].side * 3.0);
    near.slice(1, 4).forEach((L, i) => { poolL[i].position.copy(L.head).add(V.set(0, -.3, 0)); poolL[i].intensity = 11; });
  }
  if (sp.autumn) { pr.leaves.visible = true; pr.leaves.instanceMatrix.needsUpdate = true; pr.leaves.instanceColor.needsUpdate = true; if (sp.look !== "night" && sp.look !== "fog") TREE_G.forEach((g, i) => g.userData.leaf.color.set([0xc8452a, 0xd9702a, 0xe8a33a][i % 3])); }
  if (sp.winter) winterOn(true);
  if (sp.xmas) { pr.xmas.visible = true; pr.xmas.instanceColor.needsUpdate = true; }
  if (sp.set) sp.set();
  if (sp.autumn) house22();
  // the window we look through
  if (sp.frame) {
    pr.frame.visible = true; pr.frame.position.copy(camera.position); pr.frame.quaternion.copy(camera.quaternion);
    pr.frame.translateZ(-.7); pr.frame.scale.setScalar(camera.fov / 42); pr.desk.visible = !!sp.desk; pr.roomL.intensity = sp.desk ? 1.2 : .5;
  }
  fill.intensity = sp.frame ? 0 : .8; fill.position.copy(camera.position).add(V.set(0, .6, 0));
  // moon
  moonG.visible = !!Lk.moon && sp.moon !== null;
  if (moonG.visible) { const [yaw, pitch] = sp.moon || [0, 14]; MOONTMP.set(THREE.MathUtils.degToRad(pitch), THREE.MathUtils.degToRad(-yaw), 0, "YXZ"); const dir = V2.set(0, 0, -1).applyEuler(MOONTMP).applyQuaternion(camera.quaternion); moonG.position.copy(camera.position).addScaledVector(dir, 300); moonG.lookAt(camera.position); moonG.scale.setScalar(13); }
  // sun / moon light, framed on the action
  V.set(...Lk.sun).normalize();
  sun.target.position.copy(CAML); sun.position.copy(CAML).addScaledVector(V, 30);
  skyU.uGlowD.value.copy(V); if (sp.look === "dusk" || sp.look === "dawn") skyU.uGlowD.value.set(V.x, .08, V.z);
  const ext = clamp(CAMP.distanceTo(CAML) * 1.3, 8, 26);
  Object.assign(sun.shadow.camera, { left: -ext, right: ext, top: ext, bottom: -ext, near: 1, far: 90 });
  sun.shadow.camera.updateProjectionMatrix();
  // grade
  const foot = !!sp.footage, sep = sp.look === "sepia";
  grade.uniforms.uFlash.value = 0; grade.uniforms.uSat.value = foot ? .55 : 1.04; grade.uniforms.uCool.value = sp.look === "night" || sp.look === "fog" ? .12 : 0;
  grade.uniforms.uWarm.value = sp.look === "dusk" || sp.look === "dawn" ? .15 : sp.look === "interior" ? .3 : 0;
  grade.uniforms.uSepia.value = sep ? .7 : foot ? .25 : 0; grade.uniforms.uGrain.value = foot ? .06 : .025; grade.uniforms.uCon.value = foot ? .12 : .05;
  grade.uniforms.uVig.value = foot ? .6 : .38; grade.uniforms.uCA.value = foot ? .002 : .0006; grade.uniforms.uTime.value = id.length * .37; grade.uniforms.uDark.value = 0;
  const fd = camera.position.distanceTo(CAML);
  cocPass.uniforms.uF.value = fd; cocPass.uniforms.uAp.value = clamp(.8 / fd, .04, .35); dofPass.uniforms.uMaxR.value = 14;
  bloom.strength = Lk.lamps > .5 ? .45 : .25;
  scene.updateMatrixWorld(true);
  renderer.setRenderTarget(sceneRT); renderer.render(scene, camera); renderer.setRenderTarget(null);
  composer.render();
}

// ---------------------------------------------------------------- textures (after the fonts)
function buildTextures() {
  const T = {};
  T.sign = pix(512, 110, (g, w, h) => { g.fillStyle = "#1f6a44"; g.fillRect(0, 0, w, h); g.strokeStyle = "#f4f1e6"; g.lineWidth = 6; g.strokeRect(8, 8, w - 16, h - 16); g.fillStyle = "#f4f1e6"; g.font = FONT(800, 64); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("MAPLE ST", w / 2, h / 2 + 3); });
  T.truckSide = pix(680, 180, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = "#2f5f8a"; g.font = FONT(800, 92); g.textBaseline = "middle"; g.fillText("MOVING", 18, h / 2 + 4); g.fillStyle = "#e0803a"; g.beginPath(); g.arc(w - 70, h / 2, 46, 0, Math.PI * 2); g.fill(); });
  T.noShadow = pix(400, 100, (g) => g.clearRect(0, 0, 400, 100));
  for (const n of [11, 13, 15]) T["num" + n] = pix(256, 132, (g, w, h) => { g.fillStyle = "#2f3a4a"; g.fillRect(0, 0, w, h); g.fillStyle = n === 13 ? "#d9b45a" : "#f4f1e6"; g.font = FONT(800, 96); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(String(n), w / 2, h / 2 + 4); });
  T.gino = pix(300, 100, (g, w, h) => { g.fillStyle = "#c63d2f"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff6e8"; g.font = FONT(800, 58); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("GINO'S", w / 2, h / 2 + 3); });
  T.tower = pix(512, 1024, (g, w, h) => { g.fillStyle = "#000"; g.fillRect(0, 0, w, h); for (let i = 0; i < 10; i++) for (let j = 0; j < 22; j++) { const r = hash(i * 31 + j * 7); if (r > .25) { g.fillStyle = r > .7 ? "#ffd08a" : r > .45 ? "#ffe9c4" : "#9fb4e0"; g.globalAlpha = .55 + .45 * hash(i + j * 3); g.fillRect(14 + i * 50, 16 + j * 46, 30, 26); } } g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(14 + 4 * 50, 16 + 15 * 46, 30, 26); g.fillRect(14 + 5 * 50, 16 + 15 * 46, 30, 26); });
  T.towerBase = pix(64, 64, (g) => { g.fillStyle = "#3a3448"; g.fillRect(0, 0, 64, 64); });
  T.plate = pix(300, 70, (g, w, h) => { g.fillStyle = "#b8963a"; g.fillRect(0, 0, w, h); g.fillStyle = "#2a1e10"; g.font = MONO(40); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("MARCUS", w / 2, h / 2 + 2); });
  T.stop = pix(256, 256, (g, w, h) => { g.fillStyle = "#c8302a"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; g.font = FONT(800, 84); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("STOP", w / 2, h / 2 + 4); });
  T.frameEmpty = pix(200, 260, (g, w, h) => { g.fillStyle = "#f4efe4"; g.fillRect(0, 0, w, h); });
  for (let k = 0; k < 12; k++) T["photo" + k] = pix(200, 260, (g, w, h) => {
    const age = k / 11; const bg = `rgb(${200 - age * 40},${190 - age * 50},${170 - age * 70})`;
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.fillStyle = `rgba(40,30,20,${.75})`; g.beginPath(); g.ellipse(w / 2, h * .34, 26, 30, 0, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.moveTo(w * .2, h); g.quadraticCurveTo(w * .22, h * .52, w / 2, h * .5); g.quadraticCurveTo(w * .78, h * .52, w * .8, h); g.fill();
    g.fillStyle = ["#c8a060", "#e8e0d0", "#a07850"][k % 3]; g.fillRect(w * .32, h * .66, w * .36, h * .2);           // what they hold: a box, papers, a bag
    g.strokeStyle = "#f4efe4"; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
  });
  for (const k of ["wave1", "wave2", "point2", "sit"]) SIL[k] = silTex(k);
  for (const [m, key, prop] of LATE) { if (T[key]) { m[prop || "map"] = T[key]; m.needsUpdate = true; } }
}

const ready = (async () => {
  try { await Promise.all([document.fonts.load("800 40px Manrope"), document.fonts.load("700 30px JBMono")]); } catch (e) { /* fall back */ }
  buildTextures();
  scene.traverse((o) => { if (o.isMesh || o.isInstancedMesh) o.frustumCulled = false; });
  STILL("street_lights_wide");
  await renderer.compileAsync(scene, camera);
})();
window.TOWN = { STILL, SC: SCN, ready };
