// ================================================================ TRUE STORY 03: the dancing plague, Strasbourg, July 1518
// A street of half-timbered houses that opens into a square, the cathedral's single spire at the end of the street.
// Interiors far above the world: a guild hall (y 300), a chronicle on a desk (y 600), Saint Vitus's chapel (y 900).
// Outdoor sets far out at ground level: the hill shrine (z +700) and a rye field (z -700).
// Shots are functions of (u = time into the shot, d = its length, t = time in the reel).
const D2R = Math.PI / 180;
const DS = THREE.DoubleSide;
const W3 = new THREE.Vector3();
const TOWN = new THREE.Group(); scene.add(TOWN);

// ---------------------------------------------------------------- textures that need no fonts
const PLASTER = ["#e4d4b0", "#d9b68c", "#e6c3aa", "#cfcfb8", "#e0cb9a", "#d3a184", "#e8dfca"];
const BEAM = "#3b2618";
function speck(g, w, h, seed, n = 700, a = .07) { for (let k = 0; k < n; k++) { g.fillStyle = `rgba(70,50,30,${hash(k + seed) * a})`; g.fillRect(hash(k * 3 + seed) * w, hash(k * 7 + seed) * h, 5 + hash(k) * 6, 4 + hash(k * 2) * 5); } }
function leaded(g, x, y, w, h, night) {      // a leaded window: diamond panes, an oak frame, a sill
  g.fillStyle = night ? "#ffae52" : "#262c30"; g.fillRect(x, y, w, h);
  if (!night) { const gr = g.createLinearGradient(x, y, x + w, y + h); gr.addColorStop(0, "rgba(170,190,200,.35)"); gr.addColorStop(.5, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(120,140,150,.2)"); g.fillStyle = gr; g.fillRect(x, y, w, h); }
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.strokeStyle = night ? "rgba(90,50,20,.8)" : "rgba(150,150,140,.6)"; g.lineWidth = 2;
  for (let k = -h; k < w + h; k += 16) { g.beginPath(); g.moveTo(x + k, y); g.lineTo(x + k + h, y + h); g.stroke(); g.beginPath(); g.moveTo(x + k + h, y); g.lineTo(x + k, y + h); g.stroke(); }
  g.restore();
  if (!night) { g.fillStyle = BEAM; g.fillRect(x - 8, y - 8, w + 16, 8); g.fillRect(x - 8, y + h, w + 16, 12); g.fillRect(x + w / 2 - 3, y, 6, h); g.fillRect(x - 8, y, 8, h); g.fillRect(x + w, y, 8, h); }
}
function floorTex(col, seed, ground, night) {      // one floor of a facade, 768 x 320 (about 7 m x 3.1 m)
  return pix(768, 320, (g, w, h) => {
    g.fillStyle = night ? "#000" : col; g.fillRect(0, 0, w, h);
    if (!night) speck(g, w, h, seed);
    if (ground && !night) { g.fillStyle = "#a8806c"; g.fillRect(0, 236, w, h - 236); speck(g, w, 84, seed + 3, 200, .12); }
    const B = (x, y, ww, hh) => { if (!night) { g.fillStyle = BEAM; g.fillRect(x, y, ww, hh); } };
    B(0, 0, w, 18); if (!ground) B(0, h - 22, w, 22);
    const posts = [0, 186, 375, 564, 750];
    posts.forEach((x) => B(x, 0, 18, ground ? 236 : h));
    const kinds = [["w", "x", "w", "x"], ["x", "w", "w", "x"], ["w", "w", "x", "w"], ["x", "w", "x", "w"]][Math.floor(hash(seed * 1.3) * 4)];
    const doorAt = ground ? Math.floor(hash(seed * 2.1) * 4) : -1;
    for (let i = 0; i < 4; i++) {
      const x0 = posts[i] + 18, x1 = posts[i + 1], pw = x1 - x0, cx = (x0 + x1) / 2;
      if (i === doorAt) {
        if (!night) { g.fillStyle = "#4a2e1c"; g.beginPath(); g.moveTo(cx - 58, h); g.lineTo(cx - 58, 110); g.quadraticCurveTo(cx, 50, cx + 58, 110); g.lineTo(cx + 58, h); g.fill();
          g.strokeStyle = "rgba(0,0,0,.35)"; g.lineWidth = 3; for (let k = -40; k <= 40; k += 20) { g.beginPath(); g.moveTo(cx + k, 100); g.lineTo(cx + k, h); g.stroke(); }
          g.fillStyle = "#1e1410"; for (const y of [150, 250]) for (let k = -44; k <= 44; k += 22) g.fillRect(cx + k - 3, y, 6, 6); }
        continue;
      }
      if (kinds[i] === "w") leaded(g, cx - 52, ground ? 70 : 64, 104, ground ? 120 : 150, night);
      else if (!night) {
        g.strokeStyle = BEAM; g.lineWidth = 16; const yb = ground ? 236 : h - 22;
        if (hash(seed + i) > .5) { g.beginPath(); g.moveTo(x0, yb); g.lineTo(x1, 18); g.stroke(); g.beginPath(); g.moveTo(x1, yb); g.lineTo(x0, 18); g.stroke(); }
        else { g.beginPath(); g.moveTo(x0, yb); g.quadraticCurveTo(cx - 20, 90, cx, 22); g.stroke(); g.beginPath(); g.moveTo(x1, yb); g.quadraticCurveTo(cx + 20, 90, cx, 22); g.stroke(); B(x0, 150, pw, 14); }
      }
    }
  });
}
function gableTex(col, seed, night) {     // the gable triangle: apex at the top centre of the canvas
  return pix(512, 512, (g, w, h) => {
    g.fillStyle = night ? "#000" : col; g.fillRect(0, 0, w, h); if (!night) speck(g, w, h, seed + 5, 400);
    if (!night) { g.fillStyle = BEAM; g.fillRect(w / 2 - 9, 0, 18, h); g.fillRect(0, 300, w, 16); g.fillRect(0, h - 18, w, 18);
      g.strokeStyle = BEAM; g.lineWidth = 14; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(w / 2 + s * 120, h - 18); g.lineTo(w / 2 + s * 30, 316); g.stroke(); } }
    for (const s of [-1, 1]) leaded(g, w / 2 + s * 120 - 34, 360, 68, 100, night);
    leaded(g, w / 2 - 26, 170, 52, 80, night);
  });
}
const roofTex = pix(256, 256, (g, w, h) => {
  g.fillStyle = "#4a1e12"; g.fillRect(0, 0, w, h);
  for (let r = 0; r < 10; r++) for (let c = -1; c < 9; c++) {
    const x = c * 30 + (r % 2) * 15, y = r * 26, k = hash(r * 17 + c);
    g.fillStyle = `rgb(${120 + k * 40},${52 + k * 18},${30 + k * 10})`;
    g.beginPath(); g.moveTo(x + 1, y); g.lineTo(x + 29, y); g.lineTo(x + 29, y + 22); g.quadraticCurveTo(x + 15, y + 34, x + 1, y + 22); g.fill();
  }
});
roofTex.wrapS = roofTex.wrapT = THREE.RepeatWrapping; roofTex.repeat.set(3, 4);
const cobTex = pix(512, 512, (g, w, h) => {
  g.fillStyle = "#3e3832"; g.fillRect(0, 0, w, h);
  for (let r = 0; r < 18; r++) for (let c = 0; c < 18; c++) {
    const k = hash(r * 31 + c * 7), x = c * 28.4 + (r % 2) * 14 + (hash(r + c * 3) - .5) * 6, y = r * 28.4 + (hash(r * 5 + c) - .5) * 6;
    const v = 92 + k * 46; g.fillStyle = `rgb(${v + 8},${v},${v - 10})`;
    g.beginPath(); g.ellipse(x + 14, y + 14, 12 + k * 2, 11, k * 3, 0, Math.PI * 2); g.fill();
    g.fillStyle = "rgba(255,240,220,.12)"; g.beginPath(); g.ellipse(x + 12, y + 10, 7, 4, 0, 0, Math.PI * 2); g.fill();
  }
});
cobTex.wrapS = cobTex.wrapT = THREE.RepeatWrapping;
const flagTex = pix(512, 512, (g, w, h) => {
  g.fillStyle = "#2e2a28"; g.fillRect(0, 0, w, h);
  for (let r = 0; r < 6; r++) for (let c = 0; c < 4; c++) { const k = hash(r * 9 + c * 4), v = 96 + k * 34; g.fillStyle = `rgb(${v + 6},${v},${v - 8})`; g.fillRect(c * 128 + 3 + (r % 2) * 64, r * 86 + 3, 122, 80); }
  speck(g, w, h, 9, 900, .12);
});
flagTex.wrapS = flagTex.wrapT = THREE.RepeatWrapping;
const plankTex = pix(256, 512, (g, w, h) => {
  g.fillStyle = "#6a4a30"; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 8; i++) { const k = hash(i * 13); g.fillStyle = `rgb(${96 + k * 30},${66 + k * 20},${40 + k * 12})`; g.fillRect(i * 32 + 1, 0, 30, h); g.fillStyle = "rgba(0,0,0,.35)"; g.fillRect(i * 32, (hash(i) * h) | 0, 32, 2); }
  speck(g, w, h, 4, 400, .1);
});
plankTex.wrapS = plankTex.wrapT = THREE.RepeatWrapping;

// ---------------------------------------------------------------- the houses
const FAC = [];                                     // every facade material, so windows can glow at night
const facM = {};
function facMat(ci, ground, seed) {
  const key = `${ci}-${ground ? 1 : 0}-${seed % 2}`;
  if (!facM[key]) {
    const m = new THREE.MeshStandardMaterial({ map: floorTex(PLASTER[ci], ci * 11 + (seed % 2) * 5 + (ground ? 50 : 0), ground, false), emissiveMap: floorTex(PLASTER[ci], ci * 11 + (seed % 2) * 5 + (ground ? 50 : 0), ground, true),
      emissive: 0xffffff, emissiveIntensity: 0, roughness: .92 });
    FAC.push(m); facM[key] = m;
  }
  return facM[key];
}
const gabM = PLASTER.map((c, ci) => { const m = new THREE.MeshStandardMaterial({ map: gableTex(c, ci, false), emissiveMap: gableTex(c, ci, true), emissive: 0xffffff, emissiveIntensity: 0, roughness: .92, side: DS }); FAC.push(m); return m; });
const roofM = new THREE.MeshStandardMaterial({ map: roofTex, roughness: .88 });
const sideM = PLASTER.map((c) => fm(new THREE.Color(c).getHex()));
const beamM = fm(0x3b2618);
const triGeo = (w, h) => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute([-w / 2, 0, 0, w / 2, 0, 0, 0, h, 0], 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, .5, 1], 2)); g.computeVertexNormals(); return g; };
let HS = 1;
function house(x, z, ry, w, n, parent = TOWN) {      // a gable-fronted house, jettied floors, facade on local +z
  const s = HS++, ci = Math.floor(hash(s * 3.7) * PLASTER.length);
  const G = new THREE.Group(); G.position.set(x, 0, z); G.rotation.y = ry; parent.add(G);
  const dep = 11, fh = 3.1, jet = .3;
  for (let i = 0; i < n; i++) {
    const fmat = facMat(ci, i === 0, s + i);
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, fh, dep), [fmat, fmat, sideM[ci], sideM[ci], fmat, fmat]);
    b.position.set(0, fh * (i + .5), -dep / 2 + jet * i); b.castShadow = b.receiveShadow = true; G.add(b);
    if (i > 0) box(w + .04, .22, .34, beamM, 0, fh * i + .02, jet * i - .1, G);
  }
  const top = fh * n, gh = w * (.9 + hash(s) * .2), fz = jet * (n - 1);
  for (const [zz, rot] of [[fz + .001, 0], [fz - dep - .001, Math.PI]]) { const tr = new THREE.Mesh(triGeo(w, gh), gabM[ci]); tr.position.set(0, top, zz); tr.rotation.y = rot; tr.castShadow = tr.receiveShadow = true; G.add(tr); }
  const ang = Math.atan2(gh, w / 2), sl = Math.hypot(w / 2, gh) + .7;
  for (const sd of [-1, 1]) {
    const r = new THREE.Mesh(new THREE.BoxGeometry(sl, .2, dep + .9), roofM);
    r.position.set(sd * (w / 4 + Math.cos(ang) * .35) + sd * Math.sin(ang) * .1, top + gh / 2 - Math.sin(ang) * .35 + Math.cos(ang) * .1, fz - dep / 2);
    r.rotation.z = -sd * ang; r.castShadow = r.receiveShadow = true; G.add(r);
    for (let k = 0; k < 2; k++) if (hash(s * 5 + k + sd) > .35) { const dm = box(.7, .8, .8, sideM[ci], -sl * .1 + k * .1, .45, fz - dep / 2 + (k - .5) * 4, r); dm.rotation.z = 0; }   // little dormers for drying hides
  }
  if (hash(s * 9) > .5) box(.6, 2.2, .6, fm(0x7a4a3a), w * .22, top + gh * .55, fz - dep * .6, G);
  return G;
}
const SW = 4.6, SQ = 15;
function rowOf(x0, x1, z, ry, seed) {
  let x = x0;
  while (x < x1 - 2) { let w = Math.min(x1 - x, 6 + hash(seed + x * .37) * 3); if (x1 - x - w < 4) w = x1 - x; house(x + w / 2, z, ry, w, 3 + (hash(seed + x) > .55 ? 1 : 0)); x += w; }
}
rowOf(-210, -26, -SW, 0, 1); rowOf(-210, -26, SW, Math.PI, 2); rowOf(26, 140, -SW, 0, 3); rowOf(26, 140, SW, Math.PI, 4);
rowOf(-15, 15, -SQ, 0, 5); rowOf(-15, 15, SQ, Math.PI, 6);
for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
  const zc = sz * (SW + SQ) / 2, wd = SQ - SW;
  house(sx * 15, zc - sz * wd / 4, sx < 0 ? Math.PI / 2 : -Math.PI / 2, wd / 2, 3);
  house(sx * 15, zc + sz * wd / 4, sx < 0 ? Math.PI / 2 : -Math.PI / 2, wd / 2, 4);
}
const ground = new THREE.Mesh(new THREE.PlaneGeometry(420, 80), new THREE.MeshStandardMaterial({ map: cobTex, roughness: .95 }));
cobTex.repeat.set(105, 20); ground.rotation.x = -Math.PI / 2; ground.position.set(-60, 0, 0); ground.receiveShadow = true; TOWN.add(ground);
const far = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), fm(0x5a5248)); far.rotation.x = -Math.PI / 2; far.position.y = -.05; TOWN.add(far);
// the cathedral: pink Vosges sandstone, one finished spire on the north tower (it was finished in 1439)
const CX = -300;
const catTex = pix(512, 1024, (g, w, h) => {
  g.fillStyle = "#a8705e"; g.fillRect(0, 0, w, h);
  for (let x = 0; x < w; x += 12) { g.fillStyle = `rgba(${hash(x) > .5 ? "60,30,20" : "230,190,170"},${.12 + hash(x * 3) * .12})`; g.fillRect(x, 0, 3, h); }
  for (const y of [300, 560, 760]) { g.fillStyle = "rgba(60,30,20,.4)"; g.fillRect(0, y, w, 10); }
  g.fillStyle = "#2a1a16"; g.beginPath(); g.arc(w / 2, 420, 108, 0, Math.PI * 2); g.fill();
  g.strokeStyle = "#a8705e"; g.lineWidth = 6; for (let k = 0; k < 16; k++) { const a = k * Math.PI / 8; g.beginPath(); g.moveTo(w / 2, 420); g.lineTo(w / 2 + Math.cos(a) * 108, 420 + Math.sin(a) * 108); g.stroke(); }
  g.beginPath(); g.arc(w / 2, 420, 40, 0, Math.PI * 2); g.stroke();
  for (const [cx, pw] of [[w / 2, 130], [90, 80], [w - 90, 80]]) { g.fillStyle = "#24160f"; g.beginPath(); g.moveTo(cx - pw / 2, h); g.lineTo(cx - pw / 2, h - 170); g.quadraticCurveTo(cx, h - 300, cx + pw / 2, h - 170); g.lineTo(cx + pw / 2, h); g.fill(); }
  for (let x = 40; x < w; x += 54) { g.fillStyle = "rgba(30,15,10,.55)"; g.fillRect(x, 120, 16, 150); g.fillRect(x, 600, 16, 140); }
});
const catM = new THREE.MeshStandardMaterial({ map: catTex, roughness: .9, color: 0xffffff });
const stoneP = fm(0xa8705e, { roughness: .9 });
box(22, 62, 50, catM, CX, 31, 0, TOWN).material = [catM, stoneP, stoneP, stoneP, stoneP, stoneP];   // the west front faces down the street (+x)
box(14, 26, 14, stoneP, CX, 75, 16, TOWN);
cyl(6.4, 6.6, 20, stoneP, CX, 98, 16, 8, TOWN);
cyl(.3, 6.6, 44, stoneP, CX, 130, 16, 8, TOWN);
for (const z of [-16, 0]) box(14, 6, 14, stoneP, CX, 65, z, TOWN);
box(60, 30, 40, stoneP, CX - 38, 15, 0, TOWN);

// ---------------------------------------------------------------- the people
const DRESS = [0x6a3a2a, 0x3a4a6a, 0x4a5a3a, 0x7a6a5a, 0x8a3a3a, 0x5a3a5a, 0x9a8a6a, 0x2f4a4a, 0x7a4a2a, 0x4a3a2a, 0x6a6a4a, 0x8a5a4a];
const TUNIC = [0x5a4a3a, 0x3a3a4a, 0x6a2a2a, 0x4a5a4a, 0x7a6a4a, 0x2a3a2a, 0x5a2a3a, 0x6a5a3a, 0x3a2a1a, 0x4a4a5a, 0x6a4a3a, 0x2a2a3a];
const SKIN = [[0xe8b896, 0xc88a6a], [0xd9a07a, 0xb87a5a], [0xf0c8a8, 0xd0a080], [0xc8906a, 0xa06a4a], [0xe0b090, 0xc0886a]];
const HAIRC = [0x2a1a10, 0x4a2a18, 0x6a4a2a, 0x1a1410, 0x8a6a3a, 0x5a3a20, 0x3a2414];
const coifM = fm(0xd6cfc0), apronM = fm(0xd8d0bc);
function woman(i, o = {}) {
  const c = o.dress ?? DRESS[i % DRESS.length], sk = SKIN[i % SKIN.length];
  const P = makeKid({ adult: true, skirt: true, top: c, skirtC: c, pants: c, inner: 0xe2d8c4, skin: sk[0], skinD: sk[1], hair: HAIRC[(i * 3) % HAIRC.length], shoe: 0x2a1a12, long: true, bun: i % 2 === 0, cast: true, seed: i * 7 + 3 });
  if (o.coif ?? i % 3 !== 1) { const cf = new THREE.Mesh(new THREE.SphereGeometry(.325, 14, 8, 0, Math.PI * 2, 0, 1.45), coifM); cf.rotation.x = -1.0; cf.position.set(0, .06, -.08); cf.castShadow = true; P.fc.add(cf); }
  if (o.apron ?? i % 2 === 1) { const ap = new THREE.Mesh(new THREE.BoxGeometry(.3, .52, .02), apronM); ap.position.set(0, -.32, .27); ap.rotation.x = -.27; P.hips.add(ap); }
  return P;
}
function man(i, o = {}) {
  const c = o.tunic ?? TUNIC[i % TUNIC.length], sk = SKIN[(i + 2) % SKIN.length], hc = HAIRC[(i * 5) % HAIRC.length];
  const P = makeKid({ adult: true, top: c, pants: o.hose ?? [0x2a2420, 0x3a3028, 0x4a3a2a, 0x2a2a30][i % 4], inner: 0xd8ccb4, skin: sk[0], skinD: sk[1], hair: hc, shoe: 0x2a1a12, short: true, beard: i % 3 === 0, beardC: hc, cast: true, seed: i * 11 + 5, scale: o.scale ?? 1 });
  const hem = new THREE.Mesh(new THREE.CylinderGeometry(.19, .27, .34, 10), P.torso.children[0].material); hem.position.y = -.1; hem.castShadow = true; P.hips.add(hem);
  if (o.hat ?? i % 2 === 0) { const ht = new THREE.Mesh(new THREE.IcosahedronGeometry(.3, 1), fm([0x3a2a1e, 0x6a2a22, 0x2a2a30, 0x5a4a30][i % 4])); ht.scale.set(1.12, .34, 1.1); ht.position.set(0, .22, -.03); ht.rotation.z = .12; ht.castShadow = true; P.fc.add(ht); }
  return P;
}
const TRO = woman(0, { dress: 0xb8862e, coif: true, apron: true });
const WOM = Array.from({ length: 23 }, (_, i) => woman(i + 1));
const MEN = Array.from({ length: 22 }, (_, i) => man(i, i >= 18 ? { scale: 1.1, hat: false } : {}));
const PIPER = man(30, { tunic: 0x7a2a22, hat: true }), DRUM = man(31, { tunic: 0x2a4a6a, hat: true });
const ALL = [TRO, ...WOM, ...MEN, PIPER, DRUM];
// the instruments: a long pipe and a tabor with its stick
const pipe = cyl(.018, .03, .5, fm(0x6a4a2a), 0, 0, 0, 6, PIPER.fc); pipe.position.set(0, -.34, .4); pipe.rotation.x = .62;
const tabor = new THREE.Group(); DRUM.torso.add(tabor); tabor.position.set(-.22, .12, .2);
cyl(.2, .2, .26, fm(0xb89a6a), 0, 0, 0, 14, tabor).rotation.z = Math.PI / 2 - .3;
cyl(.205, .205, .02, fm(0xe8dcc0), .13, .04, 0, 14, tabor).rotation.z = Math.PI / 2 - .3;
const stick = cyl(.012, .012, .34, fm(0x4a3020), 0, -.36, .12, 5, DRUM.el[1]); stick.rotation.x = 1.2;
// red shoes with painted crosses (for the shrine)
const redM = fm(0xb8241c, { roughness: .5 }), crossM = fm(0xf2ead8);
const CROSSES = [], SHOE_G = new THREE.IcosahedronGeometry(.07, 3);
function redShoes(P, on) {
  for (const k of [0, 1]) {
    const sh = P.kn[k].children[1];
    if (!sh.userData.orig) { sh.userData.orig = sh.material; const cg = new THREE.Group(); cg.position.set(0, .06, .02); cg.rotation.x = -.15; sh.add(cg);
      box(.016, .012, .07, crossM, 0, 0, 0, cg, false); box(.05, .012, .016, crossM, 0, 0, .012, cg, false); CROSSES.push(cg); sh.userData.cross = cg; }
    if (!sh.userData.geo) sh.userData.geo = sh.geometry;
    sh.material = on ? redM : sh.userData.orig; sh.geometry = on ? SHOE_G : sh.userData.geo; sh.userData.cross.visible = on;
  }
}

// ---------------------------------------------------------------- motion
function dance(P, x, z, t, k = 1, ry0 = 0, o = {}) {        // a frantic, stamping, arms-up dance; k is how wild it is
  const sd = P.seed, sp = (5 + hash(sd) * 1.8) * (o.speed ?? 1), ph = t * sp + sd * 2.1;
  const s = Math.sin(ph), c = Math.cos(ph), up = .5 + .5 * Math.sin(ph * .21 + sd);
  applyPose(P, pose({ x, z, y: (o.y ?? 0) + Math.abs(s) * .12 * k, ry: ry0 + Math.sin(ph * .19 + sd) * 1.3 * k * (o.yaw ?? 1) + (o.spin ?? 0) * t,
    lean: (.1 * Math.sin(ph * .5 + 1) - .04) * k, tw: .35 * Math.sin(ph * .5 + sd) * k, hr: .22 * Math.sin(ph * .37 + sd) * k, hp: -.18 * k + .1 * Math.sin(ph * .5),
    a: [[lerp(.4, 2.7, up) + .45 * s * k, .5 + .3 * c, .45 + .35 * s], [lerp(.4, 2.7, 1 - up * .7) - .45 * s * k, .5 - .3 * c, .45 - .35 * s]],
    l: [[Math.max(0, s) * .85 * k, Math.max(0, s) * 1.15 * k + .05], [Math.max(0, -s) * .85 * k, Math.max(0, -s) * 1.15 * k + .05]], abs: o.abs }));
  setFace(P, { eyes: o.eyes ?? (hash(sd + 2) > .5 ? "closed" : "half"), mouth: o.mouth ?? (hash(sd + 4) > .4 ? "o" : "flat") });
  show(P, true);
}
function stand(P, x, z, ry, o = {}) {        // onlookers: arms folded or a hand at the mouth
  const v = Math.floor(hash(P.seed * 1.7) * 3);
  const a = o.a ?? [[[.7, .1, 1.9], [.7, .1, 1.9]], [[.1, .14, .2], [1.0, .05, 2.3]], [[.06, .14, .2], [.06, .14, .2]]][v];
  applyPose(P, pose({ x, z, y: o.y ?? 0, ry, a, hy: o.hy ?? 0, hp: o.hp ?? 0, lean: o.lean ?? 0, abs: o.abs }));
  setFace(P, { eyes: o.eyes ?? "wide", mouth: o.mouth ?? "o" }); show(P, true);
}
function sitDown(P, x, z, ry, surf, o = {}) {
  applyPose(P, pose({ x, z, y: surf + .07 - (HIP + .95 * .38) * P.sc, ry, ...SIT, lean: o.lean ?? .35, hp: o.hp ?? .35, abs: o.abs, a: o.a ?? [[.2, .1, .3], [.2, .1, .3]] }));
  setFace(P, { eyes: o.eyes ?? "closed", mouth: o.mouth ?? "flat" }); show(P, true);
}
function collapse(P, x, z, t, k, ry0) {        // the legend: a dancer sinks to the ground (k 0..1)
  if (k <= 0) { dance(P, x, z, t, 1, ry0); return; }
  const f = ss(k, 0, 1);
  applyPose(P, pose({ x, z, ry: ry0, y: lerp(0, .12, f), lean: lerp(0, .3, f), a: [[lerp(1.5, .2, f), lerp(.5, 1.2, f), .3], [lerp(1.5, .2, f), lerp(.5, 1.2, f), .3]], l: [[lerp(.3, 0, f), lerp(.6, .2, f)], [0, .1]] }));
  P.tilt.rotation.x = -1.5 * f; setFace(P, { eyes: "closed", mouth: "flat" }); show(P, true);
}

// ---------------------------------------------------------------- the guild hall (y 300)
const HALL = new THREE.Group(); scene.add(HALL); const HY = 300;
{
  const wallM = new THREE.MeshStandardMaterial({ map: floorTex("#e0d0ae", 77, false, false), roughness: .95, side: THREE.BackSide });
  wallM.map.wrapS = THREE.RepeatWrapping; wallM.map.repeat.set(3, 2);
  const room = new THREE.Mesh(new THREE.BoxGeometry(26, 7, 13), [wallM, wallM, fm(0x3a2a1e, { side: THREE.BackSide }), wallM, wallM, wallM]); room.position.set(0, HY + 3.5, 0); room.receiveShadow = true; HALL.add(room);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(26, 13), new THREE.MeshStandardMaterial({ map: plankTex, roughness: .85 })); plankTex.repeat.set(6, 3); fl.rotation.x = -Math.PI / 2; fl.position.y = HY + .01; fl.receiveShadow = true; HALL.add(fl);
  for (let x = -12; x <= 12; x += 3) { box(.4, .45, 13, beamM, x, HY + 6.6, 0, HALL); }
  for (let x = -10.5; x <= 10.5; x += 7) { box(.45, 6.4, .45, beamM, x, HY + 3.2, -4.2, HALL); box(.45, 6.4, .45, beamM, x, HY + 3.2, 4.2, HALL); box(.3, .3, 1.8, beamM, x, HY + 6.0, -4.2 + .6, HALL).rotation.x = .6; }
  for (let x = -9; x <= 9; x += 4.5) { box(1.4, 2.2, .1, glow(0xfff0d0, 1.05), x, HY + 4.1, -6.45, HALL, false); }
  box(4, .5, 1.2, fm(0x5a3a24), -9.5, HY + .25, -4.6, HALL);
}
const shaftTex = pix(64, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "rgba(255,240,210,.5)"); gr.addColorStop(1, "rgba(255,240,210,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
const shaftM = new THREE.MeshBasicMaterial({ map: shaftTex, transparent: true, opacity: .16, depthWrite: false, blending: THREE.AdditiveBlending, side: DS, fog: false });
const SHAFTS = [];
for (let x = -9; x <= 9; x += 4.5) { const s = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 8), shaftM); s.position.set(x + .9, HY + 2.4, -3.6); s.rotation.set(-.62, 0, .3); HALL.add(s); SHAFTS.push(s); }

// ---------------------------------------------------------------- the chronicle on a desk (y 600)
const BOOK = new THREE.Group(); scene.add(BOOK); const KY = 600;
box(4, .12, 2.4, fm(0x3a2618), 0, KY - .06, 0, BOOK);
box(14, 8, .1, fm(0x22180f), 0, KY + 3, -2.5, BOOK);
const pageM = [new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9, side: DS }), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9, side: DS })];
LATE.push([pageM[0], "pageL"], [pageM[1], "pageR"]);
for (const s of [-1, 1]) {
  const pg = new THREE.PlaneGeometry(.62, .86, 6, 1), p = pg.attributes.position;
  for (let k = 0; k < p.count; k++) { const x = s > 0 ? p.getX(k) + .31 : .31 - p.getX(k); p.setZ(k, Math.sin(x / .62 * Math.PI) * .03 + x * .06); }
  pg.computeVertexNormals();
  const m = new THREE.Mesh(pg, pageM[s < 0 ? 0 : 1]); m.rotation.x = -Math.PI / 2; m.position.set(s * .315, KY + .045, 0); m.receiveShadow = true; BOOK.add(m);
}
box(1.32, .04, .92, fm(0x4a2416), 0, KY + .02, 0, BOOK);
const candleM = fm(0xeee2c4, { roughness: .6 });
cyl(.05, .05, .32, candleM, .95, KY + .16, -.5, 10, BOOK); cyl(.11, .13, .03, fm(0x8a6a3a, { metalness: .5, roughness: .4 }), .95, KY + .015, -.5, 12, BOOK);
const flameG = new THREE.IcosahedronGeometry(.035, 2), flameMat = glow(0xffc060, 3.2);
const bookFlame = new THREE.Mesh(flameG, flameMat); bookFlame.scale.set(.7, 1.7, .7); bookFlame.position.set(.95, KY + .37, -.5); BOOK.add(bookFlame);
const quill = box(.012, .012, .7, fm(0xe8e0d0), .85, KY + .2, .25, BOOK); quill.rotation.set(.9, -.4, 0);

// ---------------------------------------------------------------- Saint Vitus's chapel (y 900)
const CHAPEL = new THREE.Group(); scene.add(CHAPEL); const CY = 900;
{
  const stoneW = new THREE.MeshStandardMaterial({ map: flagTex, color: 0xc8beb4, roughness: .95, side: THREE.BackSide });
  const room = new THREE.Mesh(new THREE.BoxGeometry(10, 9, 16), stoneW); room.position.set(0, CY + 4.5, 0); room.receiveShadow = true; CHAPEL.add(room);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 16), new THREE.MeshStandardMaterial({ map: flagTex, color: 0xb0a89e, roughness: .9 })); fl.rotation.x = -Math.PI / 2; fl.position.y = CY + .01; fl.receiveShadow = true; CHAPEL.add(fl);
  box(2.2, 1.3, 1.4, fm(0x9a9086), 0, CY + .65, -6.4, CHAPEL);
  box(1.2, .12, .5, fm(0x6a4a2a), 0, CY + 1.3, -5.6, CHAPEL);
  box(.5, 2.8, .12, glow(0xd8e4ff, 1.5), 0, CY + 5.6, -7.95, CHAPEL, false);
  for (const s of [-1, 1]) box(.4, 2.4, .12, glow(0xd8e4ff, 1.2), s * 4.95, CY + 5.2, -2, CHAPEL, false).rotation.y = Math.PI / 2;
}
const stoneM = fm(0xbab2a6, { roughness: 1 });
const VITUS = makeKid({ adult: true, skirt: true, mat: stoneM, top: 0, pants: 0, skin: 0, hair: 0, shoe: 0, inner: 0, skinD: 0, short: true, cast: true, seed: 99 });
WORLD.remove(VITUS.base); CHAPEL.add(VITUS.base);
const halo = new THREE.Mesh(new THREE.TorusGeometry(.42, .025, 6, 32), fm(0xc8a040, { metalness: .7, roughness: .35 })); halo.position.set(0, .3, -.14); VITUS.fc.add(halo);
const palm = cyl(.012, .02, .7, stoneM, 0, -.3, 0, 5, VITUS.el[1]); palm.rotation.x = -.3;
const CANDLES = [];
for (let i = 0; i < 14; i++) {
  const x = -1.0 + (i % 7) * .33, z = -5.5 + Math.floor(i / 7) * .32 - (i % 2) * .05, h = .18 + hash(i) * .2;
  cyl(.025, .025, h, candleM, x, CY + 1.36 + h / 2, z, 8, CHAPEL);
  const f = new THREE.Mesh(flameG, flameMat); f.position.set(x, CY + 1.36 + h + .05, z); f.scale.set(.55, 1.3, .55); CHAPEL.add(f); CANDLES.push(f);
}
const shaftC = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 10), new THREE.MeshBasicMaterial({ map: shaftTex, color: 0xb8c8ff, transparent: true, opacity: .26, depthWrite: false, blending: THREE.AdditiveBlending, side: DS, fog: false }));
shaftC.position.set(0, CY + 3.6, -5.2); shaftC.rotation.set(-.5, 0, 0); CHAPEL.add(shaftC);
const DROP_N = 120;
const dropM = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.0045, 1), glow(0xe8f4ff, 1.4, { transparent: true, opacity: .7 }), DROP_N); dropM.frustumCulled = false; CHAPEL.add(dropM);
function drops(t, at, on) {
  for (let k = 0; k < DROP_N; k++) {
    const ph = (t * .9 + hash(k)) % 1, s = on ? 1 : 0;
    M4.compose(V.set(at[0] + (hash(k * 3) - .5) * .9 + ph * .25, at[1] + .9 - ph * ph * 1.1, at[2] + (hash(k * 7) - .5) * .6), Q.identity(), SC.set(s, s * 2.2, s)); dropM.setMatrixAt(k, M4);
  }
  dropM.instanceMatrix.needsUpdate = true;
}

// ---------------------------------------------------------------- the shrine on the hill (z +700): a chapel on the summit, a path up through the woods
const HILL = new THREE.Group(); scene.add(HILL); const HZ = 700;
const hillH = (x, z) => { const dx = x, dz = z - HZ; return 26 * Math.exp(-(dx * dx + dz * dz) / (2 * 34 * 34)) + 2 * Math.sin(x * .05) * Math.cos(z * .04); };
{
  const g = new THREE.PlaneGeometry(600, 600, 120, 120); g.rotateX(-Math.PI / 2); const p = g.attributes.position;
  for (let k = 0; k < p.count; k++) p.setY(k, hillH(p.getX(k), p.getZ(k) + HZ));
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, fm(0x5a7040)); m.position.z = HZ; m.receiveShadow = true; HILL.add(m);
  const ch = new THREE.Group(); ch.position.set(0, hillH(0, HZ) - .3, HZ); HILL.add(ch);
  box(5, 4, 8, fm(0xcfc4b0), 0, 2, 0, ch); const r = box(6.2, .3, 9, fm(0x6a3424), 0, 4.9, 0, ch); r.scale.set(1, 1, 1);
  for (const s of [-1, 1]) { const rf = box(3.8, .25, 9, roofM, s * 1.5, 5.0, 0, ch); rf.rotation.z = -s * .62; }
  r.visible = false;
  box(1.6, 3.2, 1.6, fm(0xcfc4b0), 0, 5.2, 3.2, ch); cyl(.05, 1.25, 2.2, fm(0x4a3a30), 0, 7.9, 3.2, 4, ch);
  box(1, 2, .1, fm(0x3a2418), 0, 1, 4.02, ch);
}
const TREE_N = 260;
const treeM = new THREE.InstancedMesh(new THREE.ConeGeometry(1.8, 6, 7), fm(0x2e4628), TREE_N); treeM.castShadow = true; HILL.add(treeM);
{ let k = 0; for (let i = 0; i < 2000 && k < TREE_N; i++) { const x = (hash(i * 1.3) - .5) * 220, z = HZ + (hash(i * 2.7) - .5) * 220; const r = Math.hypot(x, z - HZ); if (r < 12 || Math.abs(x - pathX(z)) < 4) continue; const s = .8 + hash(i) * .6; M4.compose(V.set(x, hillH(x, z) + 2.6 * s, z), Q.identity(), SC.set(s, s, s)); treeM.setMatrixAt(k++, M4); } treeM.count = k; }
function pathX(z) { return 10 * Math.sin((z - HZ) * .07) * clamp((z - HZ) / 60 + 1, 0, 1); }
const PATH = []; for (let z = HZ + 62; z >= HZ + 4; z -= 2) PATH.push([pathX(z), z]);
{
  const pos = [], idx = [];
  PATH.forEach(([x, z], i) => { for (const s of [-1, 1]) pos.push(x + s * 1.3, hillH(x + s * 1.3, z) + .06, z); if (i) { const a = (i - 1) * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } });
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.Mesh(g, fm(0xa89478, { side: DS })); m.receiveShadow = true; HILL.add(m);
}

// ---------------------------------------------------------------- the rye field (z -700): grain heads, three with ergot
const RYE = new THREE.Group(); scene.add(RYE); const RZ = -700;
{
  const gnd = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), fm(0x6a5a30)); gnd.rotation.x = -Math.PI / 2; gnd.position.z = RZ; gnd.receiveShadow = true; RYE.add(gnd);
}
const STALK_N = 2600;
const stalkM = new THREE.InstancedMesh(new THREE.CylinderGeometry(.006, .009, 1, 4), fm(0xc8a858), STALK_N), earM = new THREE.InstancedMesh(new THREE.CapsuleGeometry(.011, .1, 2, 6), fm(0xd8b868), STALK_N);
RYE.add(stalkM, earM); stalkM.frustumCulled = earM.frustumCulled = false;
const STALKS = [];
for (let i = 0; i < STALK_N; i++) { const r = Math.sqrt(hash(i * 1.1)) * 9, a = hash(i * 2.3) * Math.PI * 2; let z = RZ + Math.sin(a) * r * 1.6 - 4; if (z > RZ + 1.2) z -= 7; STALKS.push([Math.cos(a) * r, z, 1.15 + hash(i * 4.1) * .3, hash(i * 5.7)]); }
function field(t) {
  STALKS.forEach(([x, z, h, ph], i) => {
    const sw = Math.sin(t * 1.3 + x * .6 + z * .3 + ph * 6) * .05;
    M4.compose(V.set(x + sw * h * .5, h / 2, z), Q.setFromEuler(new THREE.Euler(0, 0, -sw)), SC.set(1, h, 1)); stalkM.setMatrixAt(i, M4);
    M4.compose(V.set(x + sw * h, h + .07, z), Q.setFromEuler(new THREE.Euler(.2 * Math.sin(ph * 9), 0, -sw * 2)), SC.set(1, 1, 1)); earM.setMatrixAt(i, M4);
  });
  stalkM.instanceMatrix.needsUpdate = earM.instanceMatrix.needsUpdate = true;
}
// the hero ear, close to the lens: grains in rows, long awns, and the dark curved ergot spurs
const EAR = new THREE.Group(); RYE.add(EAR); EAR.position.set(0, 1.0, RZ + 2);
{
  const grainG = new THREE.IcosahedronGeometry(.01, 1), grM = fm(0xd8b060, { roughness: .7 }), erM = fm(0x24161c, { roughness: .35 });
  cyl(.004, .005, 1.0, fm(0xb89848), 0, -.5, 0, 5, EAR);
  const awn = [];
  for (let i = 0; i < 26; i++) for (const s of [-1, 1]) {
    const y = i * .0085, g = mesh(grainG, grM, s * .007, y, (i % 2) * .004, EAR); g.scale.set(.75, 1.6, .9); g.rotation.z = s * .35;
    awn.push(s * .009, y + .01, 0, s * .03, y + .09, (hash(i) - .5) * .02);
    if ((i === 8 && s < 0) || (i === 13 && s > 0) || (i === 18 && s < 0)) { const e = mesh(new THREE.CapsuleGeometry(.0045, .03, 2, 6), erM, s * .014, y + .01, .004, EAR); e.rotation.z = s * .45; e.rotation.x = .15; }
  }
  const ag = new THREE.BufferGeometry(); ag.setAttribute("position", new THREE.Float32BufferAttribute(awn, 3));
  EAR.add(new THREE.LineSegments(ag, new THREE.LineBasicMaterial({ color: 0xe8d090 })));
}

// ---------------------------------------------------------------- props in the street: a notice on a door, market stalls
const NOTICE = new THREE.Group(); TOWN.add(NOTICE); NOTICE.position.set(39.6, 0, -SW + .02);
{
  box(1.5, 2.6, .12, fm(0x4a2e1c), 0, 1.3, -.02, NOTICE);
  const nm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9 }); LATE.push([nm, "notice"]);
  const pg = new THREE.Mesh(new THREE.PlaneGeometry(.62, .86), nm); pg.position.set(0, 1.6, .06); pg.rotation.z = .025; NOTICE.add(pg);
  for (const [x, y] of [[-.27, 1.98], [.27, 1.98], [-.27, 1.22], [.27, 1.22]]) cyl(.012, .012, .03, fm(0x2a2a2a, { metalness: .6 }), x, y, .08, 6, NOTICE).rotation.x = Math.PI / 2;
  const seal = cyl(.05, .05, .015, fm(0xa01c18, { roughness: .4 }), .17, 1.3, .075, 14, NOTICE); seal.rotation.x = Math.PI / 2;
}
const STALLS = new THREE.Group(); TOWN.add(STALLS);
{
  const woodS = fm(0x6a4a30), cloth = [0x9a8a6a, 0x7a5a4a, 0x8a7a5a];
  for (let i = 0; i < 4; i++) {
    const G = new THREE.Group(); G.position.set(-9 + i * 6, 0, -9.5 + (i % 2) * 1.2); G.rotation.y = (hash(i) - .5) * .3; STALLS.add(G);
    box(2.6, .08, 1.2, woodS, 0, .9, 0, G); for (const [x, z] of [[-1.2, -.5], [1.2, -.5], [-1.2, .5], [1.2, .5]]) box(.08, .9, .08, woodS, x, .45, z, G);
    for (const x of [-1.2, 1.2]) box(.07, 2.2, .07, woodS, x, 1.1, -.55, G);
    const aw = box(2.8, .04, 1.5, fm(cloth[i % 3]), 0, 2.1, -.05, G); aw.rotation.x = .25;
    for (let k = 0; k < 3; k++) { const b = cyl(.22, .16, .2, fm(0x9a7a48), -.8 + k * .8, 1.04, 0, 10, G); b.material.side = DS; }
  }
}

// ---------------------------------------------------------------- looks
const LOOKS = {
  day: { fog: [0xcfbfa2, 120, 760], sky: [0x3f6ea8, 0xb4c2c8, 0xd6c8aa], cl: [0xdcd8d2, 0xffffff, .3], hemi: [0xdfe6ee, 0x6a5a48, 2.0], sun: [0xffefd0, 3.3, [.5, .78, .3]], win: 0,
    g: { uSat: .96, uWarm: .07, uVig: .34, uGrain: .035, uCon: .06 } },
  dusk: { fog: [0x5a4450, 60, 520], sky: [0x18224a, 0xc27a5c, 0xe8a474], cl: [0x4a3858, 0xe8a07a, .4], hemi: [0xb4a0c4, 0x2a2028, 1.7], sun: [0xffa262, 2.2, [-.75, .22, .25]], win: 1.1,
    g: { uSat: .95, uWarm: .06, uVig: .42, uGrain: .04, uCon: .07 } },
  night: { fog: [0x161c40, 60, 900], sky: [0x02040c, 0x1c2654, 0x1e2648], cl: [0x0a0e1e, 0x1a2036, .25], hemi: [0x5a6aa8, 0x0e1018, 1.3], sun: [0x9ab0e8, 1.1, [-.35, .62, .32]], win: 1.5, stars: .9,
    g: { uSat: .85, uCool: .16, uVig: .5, uGrain: .045, uCon: .08 } },
  legend: { fog: [0xc8a878, 120, 700], sky: [0x8a7454, 0xe0c898, 0xc8a878], cl: [0xb09870, 0xf0dcb0, .45], hemi: [0xffe8c0, 0x5a4a30, 2.2], sun: [0xffe0a8, 3.0, [.5, .62, .35]], win: 0,
    g: { uSat: .55, uSepia: .6, uVig: .52, uGrain: .075, uCon: .12, uWarm: .1, uCA: .0018 } },
  grey: { fog: [0x8c8c88, 40, 380], sky: [0x60666c, 0x9c9c98, 0x8c8c88], cl: [0x70767c, 0xa8aaa8, .95], hemi: [0xbcc0c4, 0x4a4a48, 2.3], sun: [0xe8e8e8, .8, [.3, .8, .3]], win: 0,
    g: { uSat: .5, uCool: .08, uVig: .46, uGrain: .05, uCon: .08 } },
  hill: { fog: [0xb4c0b4, 60, 420], sky: [0x4a78b4, 0xc0ccc8, 0xb4c0b4], cl: [0xe0e0dc, 0xffffff, .4], hemi: [0xdce6ee, 0x4a5a38, 2.0], sun: [0xfff0d4, 3.0, [.4, .7, .5]], win: 0,
    g: { uSat: .92, uWarm: .05, uVig: .36, uGrain: .035, uCon: .06 } },
  field: { fog: [0xd8b47a, 8, 60], sky: [0x6a7ea0, 0xe8b880, 0xd8b47a], cl: [0xd8a070, 0xffe0b0, .3], hemi: [0xffe0b8, 0x5a4a28, 1.6], sun: [0xffc070, 3.4, [-.6, .25, -.4]], win: 0,
    g: { uSat: 1.0, uWarm: .1, uVig: .4, uGrain: .04, uCon: .08 } },
  hall: { fog: [0x20160e, 14, 60], sky: null, cl: null, hemi: [0xd8b890, 0x3a2a1a, 1.5], sun: [0xfff0d0, 2.4, [.2, .62, .78]], win: 0, g: { uSat: .92, uVig: .5, uGrain: .045, uCon: .1, uWarm: .08 } },
  book: { fog: [0x140e0a, 8, 40], sky: null, cl: null, hemi: [0xffe6c0, 0x40301e, 1.2], sun: [0xffffff, 0, [.5, .5, .5]], win: 0, g: { uSat: .55, uSepia: .7, uVig: .62, uGrain: .08, uCon: .16, uCA: .0022, uWarm: .1 } },
  chapel: { fog: [0x0e0e14, 10, 50], sky: null, cl: null, hemi: [0x8a90b0, 0x1a1418, 1.0], sun: [0xd8e0ff, 1.6, [0, .75, .66]], win: 0, g: { uSat: .85, uVig: .55, uGrain: .05, uCon: .12, uCool: .04 } },
};
const G0 = { uSat: 1, uVig: .3, uFlash: 0, uCool: 0, uWarm: 0, uCA: .0006, uCon: 0, uSepia: 0, uGrain: .03, uLift: 0, uDark: 0 };
const C1 = new THREE.Color(), C2 = new THREE.Color();
const cmix = (a, b, w) => C1.set(a).lerp(C2.set(b), w).getHex();
function blend(A, B, w) {          // a look between two looks (the time-lapse)
  return { fog: [cmix(A.fog[0], B.fog[0], w), lerp(A.fog[1], B.fog[1], w), lerp(A.fog[2], B.fog[2], w)], sky: A.sky.map((c, i) => cmix(c, B.sky[i], w)),
    cl: [cmix(A.cl[0], B.cl[0], w), cmix(A.cl[1], B.cl[1], w), lerp(A.cl[2], B.cl[2], w)], hemi: [cmix(A.hemi[0], B.hemi[0], w), cmix(A.hemi[1], B.hemi[1], w), lerp(A.hemi[2], B.hemi[2], w)],
    sun: [cmix(A.sun[0], B.sun[0], w), lerp(A.sun[1], B.sun[1], w), A.sun[2].map((v, i) => lerp(v, B.sun[2][i], w))], win: lerp(A.win, B.win, w), stars: lerp(A.stars || 0, B.stars || 0, w),
    g: Object.fromEntries([...new Set([...Object.keys(A.g), ...Object.keys(B.g)])].map((k) => [k, lerp(A.g[k] ?? G0[k], B.g[k] ?? G0[k], w)])) };
}
let SUNDIR = new THREE.Vector3(0, 1, 0);
function look(k) {
  const L = typeof k === "string" ? LOOKS[k] : k;
  scene.fog.color.set(L.fog[0]); scene.fog.near = L.fog[1]; scene.fog.far = L.fog[2];
  sky.visible = !!L.sky; sea.visible = false;
  if (L.sky) { skyU.uTop.value.set(L.sky[0]); skyU.uMid.value.set(L.sky[1]); skyU.uBot.value.set(L.sky[2]); skyU.uGlow.value = 0; skyU.uStars.value = L.stars || 0; skyU.uHz.value = .4; skyU.uFogC.value.set(L.fog[0]); }
  skyU.uClOn.value = L.cl ? 1 : 0; if (L.cl) { cloudU.uC1.value.set(L.cl[0]); cloudU.uC2.value.set(L.cl[1]); cloudU.uCov.value = L.cl[2]; }
  hemi.color.set(L.hemi[0]); hemi.groundColor.set(L.hemi[1]); hemi.intensity = L.hemi[2];
  sun.color.set(L.sun[0]); sun.intensity = L.sun[1]; SUNDIR.set(...L.sun[2]).normalize();
  FAC.forEach((m) => (m.emissiveIntensity = L.win || 0));
  for (const k2 in G0) grade.uniforms[k2].value = G0[k2];
  for (const k2 in L.g) grade.uniforms[k2].value = L.g[k2];
  bloom.strength = .32;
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
function faceLight(P, k = 2.2, off = [0, 1.6, 1.8]) {
  P.base.getWorldPosition(W3); V.copy(camera.position).sub(W3).setY(0).normalize();
  fill.position.set(W3.x + V.x * off[2], W3.y + off[1], W3.z + V.z * off[2]); fill.intensity = k; fill.distance = 7;
}

// ---------------------------------------------------------------- the crowd: places in the square (a loose spiral round Troffea)
const CROWD = [TRO]; for (let i = 0; i < 20; i++) { CROWD.push(WOM[i], MEN[i]); }
const SPOT = CROWD.map((P, i) => { if (!i) return [0, 0]; const r = 1.55 * Math.sqrt(i + .6), a = i * 2.39996; return [r * Math.cos(a) + (hash(i) - .5) * .5, r * Math.sin(a) * .95 + (hash(i * 3) - .5) * .5]; });
const WATCH = [WOM[20], WOM[21], WOM[22], MEN[20], MEN[21]];
const TX = 36;                             // where Troffea dances in the street, east of the square
box(1.8, .35, .5, fm(0x5a4a3a), TX - 1, .175, -SW + .26, TOWN);   // a bench by a door

// ---------------------------------------------------------------- reset between shots
let SHADOW_EXT = 40;
function RESET() {
  TOWN.visible = true; HALL.visible = BOOK.visible = CHAPEL.visible = HILL.visible = RYE.visible = false;
  NOTICE.visible = false; STALLS.visible = false;
  ALL.forEach((P) => { show(P, false); setFace(P, {}); P.tilt.rotation.x = 0; if (P.base.parent !== WORLD) WORLD.add(P.base); });
  redShoes(TRO, false); redShoes(MEN[2], false);
  fill.intensity = 0; rim.intensity = 0; lamp.intensity = 0; headL.intensity = 0; poolL.forEach((l) => (l.intensity = 0));
  moonG.visible = false; SHADOW_EXT = 40; GY = () => 0; drops(0, [0, 0, 0], false);
  rain(0, V, 0); sprayOff(); smoke(0, V, [0, 0, 0], false); boltG.visible = false; beamMat.uniforms.uOn.value = 0;   // the sea module's effects stay off
}
function inside(k, set) { look(k); TOWN.visible = false; set.visible = true; }

// ---------------------------------------------------------------- the shots
const SHOTS = {
  troffea(u, d, t) {                  // the hook: one woman dancing alone in a sunny street, people staring, the spire down the street
    look("day"); SHADOW_EXT = 22;
    dance(TRO, TX, 0, t, .95, Math.PI / 2);
    stand(WATCH[0], TX - 3.6, -3.4, face(TX - 3.6, -3.4, TX, 0)); stand(WATCH[3], TX + 3.2, 3.5, face(TX + 3.2, 3.5, TX, 0));
    stand(WATCH[1], TX - 5.5, 3.6, face(TX - 5.5, 3.6, TX, 0)); stand(WATCH[4], TX + 5.2, -3.6, face(TX + 5.2, -3.6, TX, 0), { eyes: "wide", mouth: "flat" });
    dolly([[TX + 9.5, 1.5, 1.3], [TX - 30, 2.2, 0], 46], [[TX + 7.6, 1.5, 1.1], [TX - 30, 2.2, 0], 44], u, d, t, .05);
    faceLight(TRO, 2.2);
  },
  street(u, d, t) {                   // a crane up over the rooftops: the city around her
    look("day"); SHADOW_EXT = 20;
    dance(TRO, TX, 0, t, .9, Math.PI / 2, { yaw: .3 });
    stand(WATCH[0], TX - 3.6, -3.4, face(TX - 3.6, -3.4, TX, 0)); stand(WATCH[3], TX + 3.2, 3.5, face(TX + 3.2, 3.5, TX, 0));
    stand(WATCH[1], TX - 5.5, 3.6, face(TX - 5.5, 3.6, TX, 0)); stand(WATCH[4], TX + 5.2, -3.6, face(TX + 5.2, -3.6, TX, 0));
    dolly([[TX + 4.2, 1.75, 1.3], [TX - 1, 1.75, 0], 36], [[TX + 3.5, 1.72, 1.1], [TX - 1, 1.75, 0], 34], u, d, t, .03);
    faceLight(TRO, 2.4);
  },
  week(u, d, t) {                     // a time-lapse: a day and a half go by, she dances on; at night she lies down, then gets up again
    const k = u / d, th = (k * 1.5 + .12) * Math.PI * 2, s = Math.sin(th);
    const L = s < .05 ? blend(LOOKS.night, LOOKS.dusk, ss(s, -.35, .05)) : blend(LOOKS.dusk, LOOKS.day, ss(s, .05, .4));
    L.sun = [L.sun[0], L.sun[1] * (s > 0 ? 1 : .5), s > -.05 ? [Math.cos(th) * .9, Math.max(.12, s), .3] : [-.35, .62, .32]];
    look(L); SHADOW_EXT = 26;
    if (s < -.2) sitDown(TRO, TX - 1, -SW + .7, 0, .35, { lean: .45, hp: .5, a: [[.6, .1, 1.4], [.6, .1, 1.4]] });
    else dance(TRO, TX - .5, -1.4, t * 2.4, 1, Math.PI / 2 + .4);
    if (s > .1) for (let i = 0; i < 7; i++) { const P = MEN[i * 2], q = (k * 5 + hash(i) * 3) % 1, dir = i % 2 ? 1 : -1; placeOnPath(P, [[TX - 18 * dir, (i % 3 - 1) * 2.6], [TX + 18 * dir, (i % 3 - 1) * 2.6 + .4]], q, t * 3); setFace(P, { mouth: "flat" }); show(P, true); }
    setCam([TX + 7, 2.2, 1.9], [TX - 1.6, 1.1, -2.6], 42);
    poolL[0].position.set(TX - 1, 2.6, -SW + 1.6); poolL[0].intensity = 5 * (1 - ss(s, -.3, .1)); poolL[0].distance = 6; poolL[0].color.set(0xffb060);
  },
  join(u, d, t) {                     // others join in, in the street
    look("day"); SHADOW_EXT = 22;
    dance(TRO, TX, 0, t, 1, Math.PI / 2);
    const R = [[1.9, -1.3], [-2.0, -1.6], [2.6, 1.5], [-1.7, 1.9], [.4, 2.9], [3.6, -.4], [-3.4, .1], [.2, -2.8], [-3.6, -2.6], [4.3, 2.4]];
    R.forEach(([dx, dz], i) => { const P = i % 2 ? MEN[i] : WOM[i]; const on = u > .25 + i * .12 ? 1 : ss(u, i * .1, .25 + i * .12); dance(P, TX + dx, dz, t, .5 + .5 * on, face(TX + dx, dz, TX, 0)); });
    dolly([orbit([TX, 1.2, 0], 12, 66, 16), [TX - .5, 1.6, 0], 38], [orbit([TX, 1.2, 0], 11, 84, 19), [TX - .5, 1.4, 0], 38], u, d, t, .06);
  },
  crowd(u, d, t) {                    // the square full of dancers, from above, the spire beyond
    look("day"); SHADOW_EXT = 30;
    CROWD.forEach((P, i) => dance(P, SPOT[i][0], SPOT[i][1], t, 1, hash(i) * 6));
    WATCH.forEach((P, i) => stand(P, [-12, 12, -12.5, 12.5, 0][i], [11.5, 11.5, -11.8, -11.6, 12.6][i], face([-12, 12, -12.5, 12.5, 0][i], [11.5, 11.5, -11.8, -11.6, 12.6][i], 0, 0)));
    dolly([[13, 13, 12], [-2, 0, -1.5], 44], [[11, 14.5, 10], [-2.5, 0, -1.5], 46], u, d, t, .1);
  },
  musicians(u, d, t) {               // the city's cure: a piper and a drummer, the dancers behind them
    look("day"); SHADOW_EXT = 16;
    const MX = 0, MZ = 6.5, ph = t * 7.5;
    applyPose(PIPER, pose({ x: MX - .55, z: MZ, ry: Math.PI + .2, a: [[.75, .12, 1.45], [.62, -.05, 1.7]], hp: .1 + Math.sin(ph * .5) * .03, lean: .05 + Math.sin(ph * .5) * .03 })); setFace(PIPER, { eyes: "half", mouth: "o" }); show(PIPER, true);
    applyPose(DRUM, pose({ x: MX + .6, z: MZ - .1, ry: Math.PI - .2, a: [[.5, .25, 1.2], [.9 + Math.max(0, Math.sin(ph)) * .55, .2, 1.0 + Math.sin(ph) * .4]], hp: .05, y: Math.abs(Math.sin(ph * .5)) * .03 })); setFace(DRUM, { eyes: "half", mouth: "smile" }); show(DRUM, true);
    CROWD.slice(0, 14).forEach((P, i) => { const x = -6 + (i % 7) * 2 + (hash(i) - .5) * .6, z = 9.2 + Math.floor(i / 7) * 2.2 + (hash(i * 3) - .5) * .6; dance(P, x, z, t, 1, hash(i) * 6); });
    dolly([[MX + .4, 1.85, MZ - 6.4], [MX, 1.5, MZ + 1], 38], [[MX + .3, 1.8, MZ - 5.6], [MX, 1.5, MZ + 1], 36], u, d, t, .03);
    faceLight(PIPER, 2.4, [0, 1.8, 2.2]);
  },
  hall(u, d, t) {                    // inside a guild hall: music, and strong men holding the dancers up
    inside("hall", HALL); SUNDIR.set(.15, .62, .78); SHADOW_EXT = 14;
    const ph = t * 7.5;
    applyPose(PIPER, pose({ x: -10.2, y: HY + .5, z: -4.5, ry: .5, abs: true, a: [[1.25, .15, 1.75], [1.15, -.05, 1.9]] })); setFace(PIPER, { eyes: "half", mouth: "o" }); show(PIPER, true);
    applyPose(DRUM, pose({ x: -8.8, y: HY + .5, z: -4.6, ry: .2, abs: true, a: [[.5, .25, 1.2], [.9 + Math.max(0, Math.sin(ph)) * .55, .2, 1.0 + Math.sin(ph) * .4]] })); setFace(DRUM, { eyes: "half", mouth: "smile" }); show(DRUM, true);
    const D3 = [[-3.2, .2, WOM[5], MEN[18], MEN[19]], [1.6, -3.0, WOM[6], MEN[20], MEN[21]], [-7.6, -2.6, WOM[7], MEN[16], MEN[17]]];
    D3.forEach(([x, z, P, A, B], i) => {
      const sw = Math.sin(t * 4 + i * 2) * .1;
      applyPose(P, pose({ x: x + sw, z, y: HY + Math.abs(Math.sin(t * 6 + i)) * .05, abs: true, ry: .3, lean: .22, hp: .45, hr: sw * 2, a: [[.4, 1.25, .2], [.4, 1.25, .2]], l: [[.2 + sw, .5], [.1 - sw, .4]] }));
      setFace(P, { eyes: "closed", mouth: "o" }); show(P, true);
      for (const [M, s] of [[A, -1], [B, 1]]) { applyPose(M, pose({ x: x + sw + Math.cos(.3) * s * .72, z: z - Math.sin(.3) * s * .72, y: HY, abs: true, ry: face(x + sw + Math.cos(.3) * s * .72, z - Math.sin(.3) * s * .72, x, z) + s * .25, lean: .12, a: [[1.0, .05, .55], [1.3, .15, .35]], hp: .25 })); setFace(M, { mouth: "flat", eyes: "half" }); show(M, true); }
    });
    CROWD.slice(1, 9).forEach((P, i) => dance(P, -8 + i * 1.9, -4.6 + (i % 2) * .9, t, .9, i, { y: HY, abs: true }));
    dolly([[-1.9, HY + 1.75, 4.3], [-3.3, HY + 1.35, .2], 40], [[-2.1, HY + 1.7, 3.6], [-3.3, HY + 1.35, .2], 38], u, d, t, .04);
    faceLight(WOM[5], 2.4);
    poolL[0].position.set(2, HY + 3.4, 2); poolL[0].intensity = 6; poolL[0].distance = 16; poolL[0].color.set(0xffd8a8);
  },
  ban(u, d, t) {                     // a city order on a door
    look("day"); SHADOW_EXT = 6; NOTICE.visible = true;
    dolly([[39.6 + .9, 1.75, -SW + 2.6], [39.6, 1.62, -SW], 36], [[39.6 + .4, 1.66, -SW + 1.6], [39.6, 1.62, -SW], 34], u, d, t, .02);
    const P = WOM[9]; placeOnPath(P, [[46, -1], [33, -.5]], u / d * .5 + .15, t); setFace(P, { mouth: "flat" }); show(P, true);
  },
  legend(u, d, t) {                  // the legend: dancers dropping, one after another
    look("legend"); SHADOW_EXT = 30;
    CROWD.forEach((P, i) => collapse(P, SPOT[i][0], SPOT[i][1], t, i ? clamp((u - .15 - hash(i * 7) * (d * .8)) / .5) : 0, hash(i) * 6));
    dolly([[12.4, 8.6, 9.6], [-1, .6, 0], 42], [[11, 7.8, 8.2], [-1, .6, 0], 40], u, d, t, .08);
  },
  chronicle(u, d, t) {               // the city's own records
    inside("book", BOOK); SUNDIR.set(.3, 1, .2);
    lamp.position.set(-1.1, KY + 1.7, .9); lamp.target.position.set(-.2, KY, 0); lamp.intensity = 4; lamp.distance = 5; lamp.angle = .8; lamp.color.set(0xffd8a0);
    poolL[0].position.set(.95, KY + .55, -.45); poolL[0].intensity = 2.5 + Math.sin(t * 13) * .25; poolL[0].distance = 3; poolL[0].color.set(0xffb060);
    bookFlame.scale.set(.7, 1.7 + Math.sin(t * 11) * .15, .7);
    dolly([[-.33, KY + 1.55, 1.0], [-.33, KY + .03, .02], 34], [[-.33, KY + 1.38, .86], [-.33, KY + .03, .0], 32], u, d, t, .01);
  },
  vitus(u, d, t) {                   // Saint Vitus, said to curse sinners with dancing
    inside("chapel", CHAPEL); SUNDIR.set(0, .75, .66); SHADOW_EXT = 10;
    show(VITUS, true); applyPose(VITUS, pose({ x: 0, z: -6.4, y: CY + 1.3, abs: true, ry: 0, a: [[.08, .12, .2], [1.1, .15, 1.5]], hp: .18 })); setFace(VITUS, { eyes: "closed", mouth: "flat" }); VITUS.basics.forEach((b) => (b.visible = false));
    CANDLES.forEach((f, i) => f.scale.set(.55, 1.3 + Math.sin(t * 12 + i * 2) * .18, .55));
    poolL[0].position.set(0, CY + 2.0, -5.0); poolL[0].intensity = 5 + Math.sin(t * 13) * .4; poolL[0].distance = 7; poolL[0].color.set(0xffb060);
    poolL[1].position.set(0, CY + 3.6, -4.2); poolL[1].intensity = 2.5; poolL[1].distance = 6; poolL[1].color.set(0xffc890);
    dolly([[.6, CY + 1.0, -1.0], [0, CY + 2.7, -6.4], 36], [[.45, CY + 1.05, -2.2], [0, CY + 2.75, -6.4], 34], u, d, t, .02);
  },
  shrine(u, d, t) {                  // the dancers led up to his shrine in the hills
    look("hill"); TOWN.visible = false; HILL.visible = true; SHADOW_EXT = 40; GY = hillH;
    for (let i = 0; i < 12; i++) { const P = CROWD[i * 3 + 1] || WOM[i]; const q = clamp(.2 + u / d * .18 + i * .045, 0, .98); const r = placeOnPath(P, PATH, q, t, 0, i % 3 ? {} : { a: [[2.2, .4, .4], [1.8, .4, .4]] }); setFace(P, { eyes: "half", mouth: "flat" }); show(P, true); }
    const top = hillH(0, HZ);
    dolly([[30, top - 6, HZ + 60], [0, top - 4, HZ + 14], 40], [[28, top - 4, HZ + 54], [0, top - 3, HZ + 12], 40], u, d, t, .08);
  },
  shoes(u, d, t) {                   // red shoes, crosses painted on them, holy water
    inside("chapel", CHAPEL); SUNDIR.set(0, .75, .66); SHADOW_EXT = 5;
    const P = MEN[2]; redShoes(P, true);
    const ph = t * 5.2;
    applyPose(P, pose({ x: 0, z: -2.5, y: CY + Math.abs(Math.sin(ph)) * .05, abs: true, ry: .4, l: [[Math.max(0, Math.sin(ph)) * .45, Math.max(0, Math.sin(ph)) * .7 + .05], [Math.max(0, -Math.sin(ph)) * .45, Math.max(0, -Math.sin(ph)) * .7 + .05]] }));
    show(P, true);
    poolL[0].position.set(.8, CY + .9, -1.4); poolL[0].intensity = 4; poolL[0].distance = 5; poolL[0].color.set(0xffc080);
    dolly([[.55, CY + .42, -1.25], [0, CY + .16, -2.5], 36], [[.45, CY + .36, -1.5], [0, CY + .14, -2.5], 34], u, d, t, .01);
    CANDLES.forEach((f, i) => f.scale.set(.55, 1.3 + Math.sin(t * 12 + i * 2) * .18, .55));
  },
  over(u, d, t) {                    // it fades: dusk, the street quiet, people walking home
    look("dusk"); SHADOW_EXT = 30;
    sitDown(TRO, TX - 1, -SW + .7, .5, .35, { lean: .18, hp: .02, a: [[.6, .1, 1.4], [.6, .1, 1.4]] });
    placeOnPath(WOM[2], [[TX + 14, -1.0], [TX - 14, -.6]], .45 + u / d * .2, t); setFace(WOM[2], {}); show(WOM[2], true);
    placeOnPath(MEN[3], [[TX - 14, 1.2], [TX + 14, 1.0]], .3 + u / d * .2, t); setFace(MEN[3], {}); show(MEN[3], true);
    dolly([[TX + 5.6, 1.85, .9], [TX - 1.4, 1.0, -3.9], 40], [[TX + 4.6, 1.8, .6], [TX - 1.4, 1.0, -3.9], 38], u, d, t, .04);
    faceLight(TRO, 2.0, [0, 1.4, 1.6]);
  },
  theory(u, d, t) {                  // famine and disease: an empty market under a grey sky
    look("grey"); SHADOW_EXT = 24; STALLS.visible = true;
    sitDown(MEN[4], -4.6, -13.5, .25, .02, { a: [[.6, .2, 1.6], [.6, .2, 1.6]] });
    sitDown(WOM[4], -3.0, -13.7, .1, .02, { lean: .4 });
    sitDown(MEN[6], -1.4, -13.4, -.1, .02, { hp: .5 });
    stand(WOM[8], -1.0, -9.4, .35, { eyes: "half", mouth: "flat", a: [[.7, .1, 1.9], [.7, .1, 1.9]] });
    stand(MEN[9], -3.2, -11.0, .45, { eyes: "half", mouth: "sad", a: [[.1, .14, .2], [1.0, .05, 2.3]] });
    dolly([[1.8, 2.0, -3.4], [-2.6, 1.0, -12.5], 40], [[1.2, 1.9, -4.4], [-2.8, 1.0, -12.5], 38], u, d, t, .05);
  },
  ergot(u, d, t) {                   // rye, and the dark spurs of ergot on it
    look("field"); TOWN.visible = false; RYE.visible = true; SHADOW_EXT = 6; field(t);
    EAR.rotation.z = Math.sin(t * 1.3) * .04;
    dolly([[.0, 1.13, RZ + 2.62], [0, 1.11, RZ + 2], 34], [[.0, 1.12, RZ + 2.48], [0, 1.11, RZ + 2], 32], u, d, t, .004);
  },
  end(u, d, t) {                     // night: one dancer left in the street, under the spire
    look("night"); moonG.visible = true; SHADOW_EXT = 30;
    dance(TRO, TX - 2, 0, t, .8, Math.PI / 2, { eyes: "closed" });
    dolly([[TX + 8, 1.7, 1.2], [TX - 30, 6.4, 0], 40], [[TX + 10, 1.8, 1.3], [TX - 30, 6.8, 0], 40], u, d, t, .04);
    faceLight(TRO, 1.8); rim.position.set(TX - 5, 3.2, -1); rim.intensity = 4; rim.distance = 9;
    moonG.position.copy(camera.position).add(V.set(.08, .2, -1).normalize().applyQuaternion(camera.quaternion).multiplyScalar(320)); moonG.lookAt(camera.position); moonG.scale.setScalar(9);
  },
};

// ---------------------------------------------------------------- canvas textures (built after the fonts load)
function TEXTURES(T) {
  const paper = (g, w, h) => { g.fillStyle = "#e8d8b4"; g.fillRect(0, 0, w, h); for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(120,90,50,${hash(k) * .06})`; g.fillRect(hash(k * 3) * w, hash(k * 7) * h, 3, 3); } };
  const scrib = (g, x, y, len, s, col = "#3a2a1a") => { g.lineWidth = 2.4; g.strokeStyle = col; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < len; k += 7) g.lineTo(x + k, y - 3 - Math.abs(Math.sin(k * .19 + s)) * 7 * (hash(k + s) > .15 ? 1 : 0)); g.stroke(); };
  T.pageL = pix(620, 860, (g, w, h) => {
    paper(g, w, h); g.fillStyle = "#2a1c10"; g.textAlign = "center";
    g.textAlign = "left"; g.fillStyle = "#8a1e16"; g.font = "120px ISerif, serif"; g.fillText("A", 70, 190); const aw = g.measureText("A").width;
    g.fillStyle = "#2a1c10"; g.font = "64px ISerif, serif"; g.fillText("nno 1518", 70 + aw + 2, 190);
    for (let r = 0; r < 15; r++) scrib(g, r < 2 ? 170 : 60, 240 + r * 40, (r < 2 ? 380 : 490) + hash(r) * 30, r);
  });
  T.pageR = pix(620, 860, (g, w, h) => { paper(g, w, h); for (let r = 0; r < 18; r++) scrib(g, 60, 80 + r * 42, 470 + hash(r * 5) * 30, r * 2); });
  T.notice = pix(620, 860, (g, w, h) => {
    paper(g, w, h); g.fillStyle = "#2a1c10"; g.textAlign = "center";
    g.font = "70px ISerif, serif"; g.fillText("Anno 1518", w / 2, 130); g.fillRect(w / 2 - 150, 160, 300, 3);
    for (let r = 0; r < 13; r++) scrib(g, 70, 230 + r * 42, 470 + hash(r * 3) * 20, r * 3);
  });
}
