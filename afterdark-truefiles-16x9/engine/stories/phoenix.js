// ================================================================ TRUE FILE 12: THE PHOENIX LIGHTS (13 March 1997, Arizona)
// One world, sets shown one at a time. North is -z, east is +x. The Phoenix valley at the origin: a grid of blocks (40 units,
// roads on the block edges), instanced houses, lit windows, pools and streetlights, sprawling out into the desert, ringed by
// ridges; the Sierra Estrella to the south-west (centre about (-430, 430)), and past it the Goldwater range, where the
// flares fall (about (-570, 570) from the city). The Ley family's yard is the hero lot at the origin. Paulden is out in the
// high desert (z -2600), Mitch Stanley's lot is on the east edge (x 470), the airfield ramp at x 2500. The indoor sets sit
// along z -3000: the map desk (x 0), a living room with a TV (x 200), the press room (x 400), the council chamber (x 600)
// and an interview studio (x 800). The V: five lights on a chevron, shown as lights only, as one dark solid craft, or as
// five jets in formation. The flares: a row of orange orbs on parachutes that sink behind the ridge and "blink out".

const PV = new THREE.Vector3(), RV = new THREE.Vector3(), UPV = new THREE.Vector3(0, 1, 0);
const F2 = (w, p) => (PORT ? p : w);
const BOXG = new THREE.BoxGeometry(1, 1, 1), ICOG = new THREE.IcosahedronGeometry(1, 1);
const lateM = (key, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, ...o }); LATE.push([m, key]); return m; };
const lateE = (key, k = 1, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: k, roughness: .7, ...o }); LATE.push([m, key, "emissiveMap"]); return m; };
function sunGlow(dir, c, k = 1) { skyU.uGlowD.value.set(...dir); skyU.uGlowC.value.set(c); skyU.uGlow.value = k; }
function rod(a, b, r, c, parent, cast = false) {
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz);
  const o = new THREE.Mesh(GEO[`rod${r}`] ??= new THREE.CylinderGeometry(r, r, 1, 6), c && c.isMaterial ? c : pm(c, { roughness: .8 })); o.scale.y = Math.max(.001, L);
  o.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); o.quaternion.setFromUnitVectors(UPV, RV.set(dx, dy, dz).normalize());
  o.castShadow = cast; o.frustumCulled = false; parent.add(o); return o;
}
const haloT = pix(128, 128, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(.18, "rgba(255,255,255,.55)"); gr.addColorStop(.5, "rgba(255,255,255,.14)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
function orb(parent, c, core = .5, halo = 4) {         // a glowing light: a bright core and a soft halo sprite
  const g = grp(parent);
  const m = new THREE.Mesh(GEO.orb ??= new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: c, fog: false })); m.material.color.multiplyScalar(2.2); m.scale.setScalar(core); g.add(m);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloT, color: c, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false, opacity: .9 })); s.scale.setScalar(halo); g.add(s);
  g.userData = { core: m, halo: s, c0: core, h0: halo }; g.traverse((o) => (o.frustumCulled = false)); return g;
}
function orbK(o, k, hs = 1) { o.visible = k > .01; o.userData.core.scale.setScalar(o.userData.c0 * Math.max(.01, k)); o.userData.halo.scale.setScalar(o.userData.h0 * hs * Math.max(.01, k)); o.userData.halo.material.opacity = .9 * Math.min(1, k); }

// ---------------------------------------------------------------- the desert: one big plane, scrub, saguaros, the ridges around the valley
const DESERT = grp(WORLD);
const sandT = pix(256, 256, (g, w, h) => { g.fillStyle = "#b8976c"; g.fillRect(0, 0, w, h); for (let k = 0; k < 700; k++) { g.fillStyle = `rgba(${90 + hash(k) * 60},${70 + hash(k * 3) * 40},${40 + hash(k * 5) * 30},.18)`; g.fillRect(hash(k * 7) * w, hash(k * 11) * h, 3 + hash(k * 13) * 8, 2 + hash(k * 17) * 4); } });
{ const gp = plane(6400, 6400, new THREE.MeshStandardMaterial({ map: rep(sandT, 160, 160), roughness: .95 }), 0, -.02, 0, -Math.PI / 2, 0, DESERT); gp.receiveShadow = true; }
const SCRUBN = 2600, SCRUB = new THREE.InstancedMesh(ICOG, pm(0x5a6440, { roughness: .95, flatShading: true }), SCRUBN);
{ let k = 0; for (let i = 0; k < SCRUBN && i < 20000; i++) { const x = (hash(i * 1.37) - .5) * 3000, z = (hash(i * 2.71) - .5) * 3000 - 400;
    if (Math.abs(x) < 430 && Math.abs(z) < 430) continue; const s = .6 + hash(i * 3.3) * 1.1;
    M4.compose(PP.set(x, s * .35, z), Q.identity(), SC.set(s * 1.3, s * .7, s * 1.2)); SCRUB.setMatrixAt(k++, M4); }
  SCRUB.count = k; SCRUB.castShadow = true; SCRUB.receiveShadow = true; SCRUB.frustumCulled = false; DESERT.add(SCRUB); }
const SAGN = 220, SAGM = pm(0x4a6a3e, { roughness: .8 });
const SAGT = new THREE.InstancedMesh(rbg(.7, 1, .7, .3), SAGM, SAGN), SAGA = new THREE.InstancedMesh(rbg(.5, 1, .5, .22), SAGM, SAGN * 2), SAGB = new THREE.InstancedMesh(rbg(.5, .5, 1.1, .22), SAGM, SAGN * 2);
const SAGS = [];
{ for (let i = 0; i < SAGN; i++) { let x, z; const a = hash(i * 4.1) * 6.283, r = 440 + hash(i * 1.9) * 260; x = Math.cos(a) * r; z = Math.sin(a) * r; if (i < 14) { x = 480 + hash(i * 3) * 50; z = -170 + (hash(i * 7) - .5) * 40; } if (i >= 14 && i < 26) { x = -470 - hash(i * 3) * 30; z = -300 + (hash(i * 7) - .5) * 80; } SAGS.push([x, z]);
    const s = 1.6 + hash(i * 2.3) * 1.2, ry = hash(i * 5.5) * 3; Q.setFromAxisAngle(UPV, ry);
    M4.compose(PP.set(x, 2.6 * s, z), Q, SC.set(s, 5.2 * s, s)); SAGT.setMatrixAt(i, M4);
    for (const sd of [0, 1]) { const sg = sd ? 1 : -1, ah = (1.8 + hash(i * 9 + sd) * 1.5) * s, ox = Math.cos(ry) * sg * .85 * s, oz = -Math.sin(ry) * sg * .85 * s;
      M4.compose(PP.set(x + ox * 1.25, ah + .9 * s, z + oz * 1.25), Q, SC.set(s * .9, 1.9 * s, s * .9)); SAGA.setMatrixAt(i * 2 + sd, M4);
      const Qb = new THREE.Quaternion().setFromAxisAngle(UPV, ry + Math.PI / 2); M4.compose(PP.set(x + ox * .6, ah, z + oz * .6), Qb, SC.set(s * .9, s * .9, s)); SAGB.setMatrixAt(i * 2 + sd, M4); } }
  for (const m of [SAGT, SAGA, SAGB]) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; DESERT.add(m); } }
const ESTC = [-430, 430], ESTA = [Math.SQRT1_2, Math.SQRT1_2];        // the Sierra Estrella: its centre and its axis (NW to SE)
const RIDGE_M = new THREE.MeshStandardMaterial({ color: 0x6a5048, roughness: .95, flatShading: true });
const CONEG = new THREE.ConeGeometry(1, 1, 7, 1);
function ridge(cx, cz, ax, az, len, h, n, seed) {
  for (let i = 0; i < n; i++) { const f = (i / (n - 1) - .5) * len, hh = h * (.55 + .45 * Math.sin(i * 1.3 + seed) ** 2 + hash(i + seed) * .25) * (1 - .45 * Math.abs(i / (n - 1) - .5) * 2);
    const m = new THREE.Mesh(CONEG, RIDGE_M); m.position.set(cx + ax * f + (hash(i * 3 + seed) - .5) * 14, hh / 2 - 1, cz + az * f + (hash(i * 5 + seed) - .5) * 14);
    m.scale.set(hh * (1.1 + hash(i * 7 + seed) * .6), hh, hh * (1.0 + hash(i * 9 + seed) * .5)); m.rotation.y = hash(i + seed * 2) * 3; m.receiveShadow = true; m.castShadow = false; DESERT.add(m); }
}
ridge(ESTC[0], ESTC[1], ESTA[0], ESTA[1], 300, 62, 26, 1);         // Sierra Estrella
ridge(-60, 520, 1, .1, 220, 40, 16, 7);                                // South Mountain
ridge(760, -380, .5, .86, 380, 70, 22, 13);                            // the McDowells, north-east
ridge(-820, -90, .1, 1, 420, 60, 22, 19);                              // the White Tanks, west
ridge(80, -900, 1, .05, 700, 80, 30, 23);                              // far north
ridge(900, 700, -.6, .8, 500, 65, 22, 29);                             // south-east
ridge(-1150, 1150, .7, .7, 600, 50, 22, 31);                           // past the Estrella, over the range
ridge(0, -3400, 1, 0, 900, 55, 26, 37);                                // the hills around Paulden

// ================================================================ THE VALLEY: the city grid
const CITY = grp(WORLD);
const BL = 40, NB = 10;                                                // blocks of 40 units, i, j in -10..10
const blockT = pix(256, 256, (g, w, h) => {
  g.fillStyle = "#7a7a5a"; g.fillRect(0, 0, w, h);
  for (let k = 0; k < 300; k++) { g.fillStyle = hash(k) > .5 ? "rgba(70,100,50,.35)" : "rgba(150,130,90,.3)"; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 10 + hash(k * 7) * 30, 8 + hash(k * 9) * 20); }
  const r = w * .075; g.fillStyle = "#b8b0a0"; g.fillRect(0, 0, w, r + 8); g.fillRect(0, h - r - 8, w, r + 8); g.fillRect(0, 0, r + 8, h); g.fillRect(w - r - 8, 0, r + 8, h);
  g.fillStyle = "#34343a"; g.fillRect(0, 0, w, r); g.fillRect(0, h - r, w, r); g.fillRect(0, 0, r, h); g.fillRect(w - r, 0, r, h);
  g.fillStyle = "rgba(230,200,90,.7)"; for (let x = 0; x < w; x += 24) { g.fillRect(x, 0, 12, 2); g.fillRect(x, h - 2, 12, 2); g.fillRect(0, x, 2, 12); g.fillRect(w - 2, x, 2, 12); }
});
{ const gp = plane(BL * (2 * NB + 1), BL * (2 * NB + 1), new THREE.MeshStandardMaterial({ map: rep(blockT, 2 * NB + 1, 2 * NB + 1), roughness: .9 }), 0, 0, 0, -Math.PI / 2, 0, CITY); gp.receiveShadow = true; }
const LOTX = [-12.75, -4.25, 4.25, 12.75], STUCCO = [0xe0cdb0, 0xd8b890, 0xc89a78, 0xeee4d4, 0xe2c2b0, 0xcfbfa0, 0xb88a6a, 0xd4c4a8];
const HOUSES = [];
for (let i = -NB; i <= NB; i++) for (let j = -NB; j <= NB; j++) for (const row of [-1, 1]) LOTX.forEach((lx, s) => {
  if (i === 0 && j === 0 && (s === 1 || s === 2)) return;               // the hero lot (and its backyard) at the origin
  if (i === 0 && j === 0 && row === 1) return;
  if ((i === -1 || i === 0) && j === -1 && row === 1 && (s === 1 || s === 2)) return;   // the Glendale lot, cleared
  const x = i * BL + lx + (hash(i * 7 + j * 3 + s) - .5) * .8, z = j * BL + row * 9, w = 6.2 + hash(i * 3 + j * 11 + s * 5 + row) * 1.0;
  HOUSES.push({ x, z, row, w, h: 3.2 + hash(i + j * 5 + s * 9 + row) * .6, c: STUCCO[Math.floor(hash(i * 13 + j * 17 + s * 3 + row * 7) * 8)], lit: hash(i * 5 + j * 7 + s * 11 + row * 3) > .25, pool: hash(i * 9 + j * 2 + s * 5 + row) > .62 });
});
const NH = HOUSES.length;
const HBODY = new THREE.InstancedMesh(rbg(1, 1, 1, .04), pm(0xffffff, { roughness: .85 }), NH);
const HROOF = new THREE.InstancedMesh(rbg(1, 1, 1, .06), pm(0xffffff, { roughness: .7 }), NH);
const HWIN = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: 0xffffff, fog: true }), NH * 2);
const POOLS = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: 0xffffff }), NH);
{ const col = new THREE.Color(); let np = 0;
  HOUSES.forEach((H, k) => {
    M4.compose(PP.set(H.x, H.h / 2, H.z), Q.identity(), SC.set(H.w, H.h, 6)); HBODY.setMatrixAt(k, M4); HBODY.setColorAt(k, col.set(H.c));
    M4.compose(PP.set(H.x, H.h + .25, H.z), Q.identity(), SC.set(H.w + .6, .5, 6.6)); HROOF.setMatrixAt(k, M4); HROOF.setColorAt(k, col.set(hash(k * 3.3) > .5 ? 0x8a4a36 : 0x7a6a5a));
    for (const s of [0, 1]) { const ry = H.row < 0 ? Math.PI : 0, fz = H.z + H.row * 3.02;
      Q.setFromAxisAngle(UPV, ry); M4.compose(PP.set(H.x + (s ? 1.5 : -1.5), 1.7, fz), Q, SC.set(1.6, 1.1, 1)); HWIN.setMatrixAt(k * 2 + s, M4);
      HWIN.setColorAt(k * 2 + s, H.lit && (s === 0 || hash(k * 7) > .4) ? col.set(hash(k * 11 + s) > .3 ? 0xffc070 : 0xbfd8ff) : col.set(0x20242c)); }
    if (H.pool) { Q.setFromAxisAngle(new THREE.Vector3(1, 0, 0), -Math.PI / 2); M4.compose(PP.set(H.x + (hash(k) - .5) * 2, .04, H.z - H.row * 6.2), Q, SC.set(3.6, 2.2, 1)); POOLS.setMatrixAt(np, M4); POOLS.setColorAt(np++, col.set(0x4ac8e8)); }
  });
  POOLS.count = np;
  for (const m of [HBODY, HROOF]) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; CITY.add(m); }
  for (const m of [HWIN, POOLS]) { m.frustumCulled = false; CITY.add(m); } }
const SLN = (2 * NB + 2) * (2 * NB + 2) * 2, STL = new THREE.InstancedMesh(GEO.orb ??= new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffa040 }), SLN);
const POLEN = SLN, POLES = new THREE.InstancedMesh(BOXG, pm(0x5a5a60), POLEN);
{ let k = 0; for (let i = -NB; i <= NB + 1; i++) for (let j = -NB; j <= NB + 1; j++) for (const h of [0, 1]) {
    const x = i * BL - BL / 2 + (h ? BL / 2 : 0) + 3.4, z = j * BL - BL / 2 + (h ? 0 : BL / 2) + 3.4;
    M4.compose(PP.set(x, 6.2, z), Q.identity(), SC.set(.35, .25, .35)); STL.setMatrixAt(k, M4); M4.compose(PP.set(x, 3.1, z), Q.identity(), SC.set(.16, 6.2, .16)); POLES.setMatrixAt(k++, M4); }
  STL.frustumCulled = false; POLES.frustumCulled = false; POLES.castShadow = true; CITY.add(STL, POLES); }
const FARN = 7000, FARL = new THREE.InstancedMesh(BOXG, new THREE.MeshBasicMaterial({ color: 0xffffff }), FARN);   // the city sprawling on, past the blocks we built
{ const col = new THREE.Color(); let k = 0;
  for (let i = 0; k < FARN && i < 60000; i++) { const gx = Math.round((hash(i * 1.13) - .5) * 1700 / 10) * 10, gz = Math.round((hash(i * 2.37) - .5) * 1700 / 10) * 10;
    if (Math.abs(gx) < 440 && Math.abs(gz) < 440) continue; if (Math.hypot(gx - ESTC[0], gz - ESTC[1]) < 240 || Math.hypot(gx - 470, gz + 120) < 70 || gx + gz < -1000 || gz > 900) continue;
    if (hash(Math.floor(gx / 120) * 7 + Math.floor(gz / 120) * 13) < .25) continue;
    const along = hash(i * 5.1) > .5; M4.compose(PP.set(gx + (along ? (hash(i * 7.7) - .5) * 10 : 0), .6, gz + (along ? 0 : (hash(i * 7.7) - .5) * 10)), Q.identity(), SC.set(1.4, 1.2, 1.4));
    FARL.setMatrixAt(k, M4); FARL.setColorAt(k++, col.set(hash(i * 3.9) > .25 ? 0xffb050 : 0xfff0d0)); }
  FARL.count = k; FARL.frustumCulled = false; CITY.add(FARL); }
const PALMS = [];
{ const sp = []; for (let i = -NB; i <= NB; i++) for (let j = -NB; j <= NB; j++) for (let k = 0; k < 3; k++) { if (hash(i * 31 + j * 17 + k * 7) > .55) continue; const x = i * BL + (hash(i * 3 + k + j) - .5) * 30, z = j * BL + (k - 1) * 15.5; sp.push([x, z, 1.1 + hash(i + j * 2 + k) * .4]); }
  sp.push([7.5, 10.5, 1.35], [-12.5, -15, 1.25], [14, -16, 1.4]);
  const frondGeo = new RoundedBoxGeometry(.55, .08, 2.7, 2, .03); frondGeo.translate(0, 0, 1.25);
  const n = sp.length, trunk = new THREE.InstancedMesh(rbg(.5, .95, .5, .12), pm(0x8a6a48, { roughness: .9 }), n * 6), fr = new THREE.InstancedMesh(frondGeo, pm(0x3f7a3a, { roughness: .8 }), n * 7);
  const col = new THREE.Color(), E = new THREE.Euler();
  sp.forEach(([x, z, s], i) => { const la = hash(i * 3.3) * 6.28, lk = .1 + hash(i * 1.7) * .1; let tx = 0, tz = 0, ty = 0;
    for (let k = 0; k < 6; k++) { tx = Math.cos(la) * lk * k * k * .35 * s; tz = Math.sin(la) * lk * k * k * .35 * s; ty = (k * 1.9 + .9) * s;
      Q.setFromEuler(E.set(Math.sin(la) * lk * k * .3, 0, -Math.cos(la) * lk * k * .3)); M4.compose(PP.set(x + tx, ty, z + tz), Q, SC.set(s * (1 - k * .05), s * 2.0, s * (1 - k * .05))); trunk.setMatrixAt(i * 6 + k, M4); }
    PALMS.push([x + tx, ty + .5 * s, z + tz]);
    for (let j = 0; j < 7; j++) { Q.setFromEuler(E.set(.35 + hash(i * 7 + j) * .4, j / 7 * 6.28 + hash(i) * 2, 0, "YXZ")); M4.compose(PP.set(x + tx, ty + .5 * s, z + tz), Q, SC.set(s * 1.2, s, s * 1.2)); fr.setMatrixAt(i * 7 + j, M4);
      fr.setColorAt(i * 7 + j, col.set(0x3f7a3a).offsetHSL((hash(i * 9 + j) - .5) * .05, 0, (hash(i * 5 + j) - .5) * .1)); } });
  for (const m of [trunk, fr]) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; CITY.add(m); } }
function cityLights(k, far = 1) {                       // windows, streetlights, pools and the far grid: off by day, on at night
  HWIN.material.color.setScalar(.25 + 1.0 * k); STL.material.color.set(0xffa040).multiplyScalar(.6 + 2.0 * k); POOLS.material.color.setScalar(.5 + .9 * k);
  FARL.visible = k > .05; FARL.material.color.setScalar((.4 + 1.8 * k) * far);
}

// ---------------------------------------------------------------- the hero lot: the Leys' house and backyard (the house faces the street to the north)
const YARD = grp(CITY);
{ const HX = 0, HZ = -9;
  rb(13, 3.8, 7, .06, 0xe2cbb0, HX, 1.9, HZ, YARD); rb(13.8, .55, 7.8, .08, 0x8a4a36, HX, 4.05, HZ, YARD); rb(4.4, .5, 3.6, .06, 0x8a4a36, HX - 3.2, 3.6, HZ + 4.7, YARD);
  for (const x of [-5, -1.4]) bx(.25, 3.3, .25, 0xd8c4a8, HX + x, 1.65, HZ + 6.3, YARD);
  const door = plane(2.6, 2.3, new THREE.MeshBasicMaterial({ color: 0x9a7a52 }), HX + 1.8, 1.2, HZ + 3.52, 0, 0, YARD); YARD.userData.door = door;
  bx(2.8, .12, .12, 0x6a5a4a, HX + 1.8, 2.42, HZ + 3.55, YARD); bx(.12, 2.4, .12, 0x6a5a4a, HX + 1.8, 1.2, HZ + 3.56, YARD);
  const win = plane(1.8, 1.2, new THREE.MeshBasicMaterial({ color: 0x9a7448 }), HX - 3.6, 1.9, HZ + 3.52, 0, 0, YARD); YARD.userData.win = win;
  plane(6, 5, pm(0xb8aa94, { roughness: .9 }), HX - 2.5, .03, HZ + 6, -Math.PI / 2, 0, YARD);     // the patio
  for (const [x, z, h, w, d] of [[-8.6, 3, 1.8, .4, 22], [8.6, 3, 1.8, .4, 22], [0, 13.8, 1.8, 17.6, .4]]) bx(w, h, d, 0xb8a890, HX + x, h / 2, z, YARD);   // the block wall
  for (let i = 0; i < 2; i++) { const g = grp(YARD, HX - 4.2 + i * 2.4, 0, HZ + 6.5, .3 - i * .6); bx(1.1, .12, 1.1, 0xf2f2ee, 0, .55, 0, g); bx(1.1, .9, .12, 0xf2f2ee, 0, 1.0, -.5, g); for (const [x, z] of [[-.5, -.5], [.5, -.5], [-.5, .5], [.5, .5]]) bx(.08, .55, .08, 0xd8d8d4, x, .27, z, g); }
  const gr = grp(YARD, HX + 5.5, 0, HZ + 5.5); cyl(.5, .5, .7, 0x1a1a1e, 0, 1.0, 0, 12, gr); bx(.06, .9, .06, 0x3a3a3e, 0, .45, 0, gr);
  const pool = plane(5.2, 3.2, new THREE.MeshBasicMaterial({ color: 0x3ac0e8 }), HX - 3.6, .05, HZ + 15.5, -Math.PI / 2, 0, YARD); YARD.userData.pool = pool;
  bx(5.8, .1, .3, 0xd8d0c0, HX - 3.6, .05, HZ + 13.75, YARD); bx(5.8, .1, .3, 0xd8d0c0, HX - 3.6, .05, HZ + 17.25, YARD);
  bx(.7, .06, .9, 0x5a7a3a, HX + 3, .03, HZ + 14, YARD); }
plane(17, 10, pm(0x6a8a4a, { roughness: .95 }), 0, .02, 7.5, -Math.PI / 2, 0, YARD);   // the lawn

// ---------------------------------------------------------------- the V: five lights on a chevron; as lights, as one dark craft, or as five jets
const VG = grp(WORLD);
const VBODY = grp(VG), VLIGHTS = [], VJETS = [];
const vbodyM = new THREE.MeshStandardMaterial({ color: 0x14161e, roughness: .55, metalness: .3, transparent: true, opacity: 1, emissive: 0x24262e, emissiveIntensity: 1 });
for (const s of [-1, 1]) { const arm = new THREE.Mesh(rbg(1, 1, 1, .2), vbodyM); arm.scale.set(7, 1.6, 52); arm.position.set(s * .5 * 25, 0, -.866 * 25); arm.rotation.y = s * Math.PI / 6; VBODY.add(arm); arm.frustumCulled = false; }
{ const n = new THREE.Mesh(rbg(1, 1, 1, .3), vbodyM); n.scale.set(9, 2.0, 9); n.position.set(0, 0, -2); n.rotation.y = Math.PI / 4; VBODY.add(n); n.frustumCulled = false; }
const VPOS = [[-.5 * 44, 0, -.866 * 44], [-.5 * 22, 0, -.866 * 22], [0, 0, 0], [.5 * 22, 0, -.866 * 22], [.5 * 44, 0, -.866 * 44]];
const VARC = [-2, -1, 0, 1, 2].map((k) => { const a = k * .36; return [Math.sin(a) * 40, (Math.cos(a) - 1) * 40 + 4, -20]; });
VPOS.forEach(() => VLIGHTS.push(orb(VG, 0xffd8a0, 1.2, 9)));
function makeJet(c = 0x7c828a) {                        // a generic straight-wing attack jet (no markings): twin engines high at the back, twin fins
  const g = grp(WORLD), b = grp(g); g.userData.b = b;
  rb(1.2, 1.25, 9.5, .45, c, 0, 0, 0, b); rb(.8, .6, 1.6, .3, 0x2a3440, 0, .7, 2.6, b); rb(.6, .5, 1.2, .25, c, 0, -.1, 5.1, b);
  bx(12.5, .22, 2.0, c, 0, -.15, .6, b); bx(4.6, .18, 1.2, c, 0, .35, -4.4, b);
  for (const s of [-1, 1]) { cyl(.55, .5, 2.6, 0x6a7078, s * 1.15, .9, -2.0, 12, b).rotation.x = Math.PI / 2; bx(.18, 1.7, 1.2, c, s * 2.25, 1.05, -4.5, b); }
  const nav = [[-6.3, -.1, .5, 0xff3030], [6.3, -.1, .5, 0x30ff60], [0, .4, -4.9, 0xffffff]].map(([x, y, z, cc]) => { const o = orb(b, cc, .16, 1.6); o.position.set(x, y, z); return o; });
  const land = orb(b, 0xffd8a0, .35, 5); land.position.set(0, -.8, 2.0); g.userData.nav = nav; g.userData.land = land;
  g.traverse((o) => { o.frustumCulled = false; }); g.visible = false; return g;
}
VPOS.forEach(() => { const j = makeJet(); VG.add(j); VJETS.push(j); });
function vcraft(p, ry, s = 1, o = {}) {                // o: solid (0..1, the dark body), planes (0..1, jets in place of the body), arc (0..1, lights in an arc), glow, halo
  VG.visible = true; VG.position.set(...p); VG.rotation.set(o.pitch ?? 0, ry, o.roll ?? 0); VG.scale.setScalar(s);
  const sol = o.solid ?? 0; VBODY.visible = sol > .02; vbodyM.opacity = sol; vbodyM.depthWrite = sol > .5;
  const arc = o.arc ?? 0, gl = o.glow ?? 1;
  VLIGHTS.forEach((L, i) => { const a = VPOS[i], b = VARC[i]; L.position.set(lerp(a[0], b[0], arc), lerp(a[1], b[1], arc) - .9 * (1 - arc), lerp(a[2], b[2], arc)); orbK(L, gl * (o.on ? o.on[i] : 1), o.halo ?? 1); });
  const pk = o.planes ?? 0;
  VJETS.forEach((J, i) => { J.visible = pk > .02; J.position.set(VPOS[i][0], 1.2, VPOS[i][2]); J.scale.setScalar(1.6); J.userData.land.visible = false;
    J.userData.nav.forEach((n, k) => orbK(n, pk * (k < 2 ? 1 : .8) * (Math.floor(NOW * 1.5 + i) % 2 || k < 2 ? 1 : .2), 1)); });
}
const VDIR = new THREE.Vector3(.25, 0, 1).normalize(), VRY = Math.atan2(VDIR.x, VDIR.z);
const vC = (sd, y = 46, s = 1, off = [0, 0]) => vAt(sd - 23 * s, y, off);
const vAt = (sd, y = 46, off = [0, 0]) => [off[0] + VDIR.x * sd, y, off[1] + VDIR.z * sd];      // a point on the V's path (sd: distance along it, 0 over the yard)

// ---------------------------------------------------------------- the flares: a row of orange orbs on parachutes, beyond the Estrella
const FLN = 8, FLARES = [], FLC = [-570, 570];
const chuteM = new THREE.MeshStandardMaterial({ color: 0xe8e4dc, roughness: .8, side: DS, emissive: 0xff8a30, emissiveIntensity: .25 });
for (let i = 0; i < FLN; i++) { const g = grp(WORLD); const o = orb(g, 0xffa040, 1.0, 16); g.userData.o = o;
  const ch = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 6, 0, Math.PI * 2, 0, Math.PI / 2), chuteM); ch.position.y = 6; ch.scale.set(2.6, 1.4, 2.6); g.add(ch); g.userData.ch = ch;
  g.userData.rods = [0, 1, 2, 3].map((k) => { const a = k / 4 * 6.283; return rod([Math.cos(a) * 2.4, 6, Math.sin(a) * 2.4], [0, 1, 0], .03, 0xd8d4cc, g); });
  g.traverse((m) => (m.frustumCulled = false)); g.visible = false; FLARES.push(g); }
const flY0 = (i) => 92 + hash(i * 3.7) * 22;            // where each flare hangs when it lights
function flares(t, o = {}) {                            // o.rate: fall speed; o.scale; o.chute; o.at: [x, z] centre; o.gap
  const c = o.at ?? FLC, gap = o.gap ?? 26, rate = o.rate ?? .25;
  FLARES.forEach((g, i) => { const f = i - (FLN - 1) / 2, y = (o.y0 ? o.y0(i) : flY0(i)) - Math.max(0, t - (o.stagger ? i * o.stagger : 0)) * rate * (1 + hash(i * 5.1) * .5);
    g.visible = (o.on ?? 1) > 0 && y > (o.floor ?? 2); g.position.set(c[0] + ESTA[0] * f * gap + (hash(i * 9) - .5) * 8, y, c[1] + ESTA[1] * f * gap + (hash(i * 11) - .5) * 8);
    g.scale.setScalar(o.scale ?? 1); orbK(g.userData.o, (o.on ?? 1) * (.9 + .15 * Math.sin(NOW * 13 + i * 3)), o.halo ?? 1); g.userData.ch.visible = !!o.chute; g.userData.rods.forEach((m) => (m.visible = !!o.chute)); });
}

// ---------------------------------------------------------------- the jets over the range, and the airfield ramp (day, 2007)
const JETS = [0, 1, 2, 3].map(() => makeJet());
const RAMP = grp(WORLD, 2500, 0, 0);
{ plane(300, 200, pm(0xb8b4aa, { roughness: .85 }), 0, .03, 0, -Math.PI / 2, 0, RAMP); for (let i = 0; i < 12; i++) plane(.3, 18, pm(0xe8d070), -60 + i * 12, .05, 0, -Math.PI / 2, 0, RAMP);
  for (let i = 0; i < 3; i++) { const h = grp(RAMP, -40 + i * 34, 0, -46); rb(28, 12, 20, .3, 0xc8c4b8, 0, 6, 0, h); bx(20, 9, .3, 0x5a6068, 0, 4.5, 10.05, h); } }
const RJET = makeJet(); RAMP.add(RJET);

// ---------------------------------------------------------------- Paulden: open high desert at night, a pickup by the road
const PAUL = grp(WORLD, 0, 0, -2600);
{ plane(10, 600, pm(0x3a3a40, { roughness: .8 }), 0, .04, 0, -Math.PI / 2, 0, PAUL); for (let i = 0; i < 40; i++) plane(.25, 3, pm(0xe8d070), 0, .06, -300 + i * 15, -Math.PI / 2, 0, PAUL);
  const tk = grp(PAUL, 8, 0, 2, -.4); PAUL.userData.truck = tk; rb(2.4, 1.0, 5.6, .2, 0x6a3a2a, 0, 1.0, 0, tk); rb(2.2, 1.0, 2.2, .2, 0x6a3a2a, 0, 1.9, .8, tk); bx(2.0, .7, .06, 0x2a3440, 0, 2.0, 1.92, tk, false);
  for (const [x, z] of [[-1.2, 1.8], [1.2, 1.8], [-1.2, -1.8], [1.2, -1.8]]) cyl(.48, .48, .4, 0x1a1a1a, x, .48, z, 12, tk).rotation.z = Math.PI / 2;
  for (const s of [-1, 1]) { const hl = orb(tk, 0xfff0d0, .16, 1.4); hl.position.set(s * .8, 1.05, 2.82); }
  const sp = []; for (let i = 0; i < 160; i++) sp.push([(hash(i * 3.1) - .5) * 300, (hash(i * 5.3) - .5) * 300 + (hash(i) > .5 ? 0 : -100), .5 + hash(i * 7) * .5]);
  forest(PAUL, sp.filter(([x]) => Math.abs(x) > 12), { leaf: 0x3a4a34, seed: 4 }); }
const PLIGHTS = [0, 1, 2, 3, 4].map(() => orb(WORLD, 0xff7a3a, .8, 7));

// ---------------------------------------------------------------- Mitch Stanley's lot on the east edge, with his telescope
const STAN = grp(WORLD, 470, 0, -120);
const SCOPE = grp(STAN, 0, 0, 0, -.5);
{ rb(1.4, .2, 1.4, .04, 0x8a6a4a, 0, .1, 0, SCOPE); for (const s of [-1, 1]) rb(.12, 1.1, 1.0, .03, 0x8a6a4a, s * .62, .7, 0, SCOPE);
  const tube = grp(SCOPE, 0, 1.15, 0); SCOPE.userData.tube = tube; cyl(.42, .42, 3.4, 0xeeeeea, 0, 1.2, 0, 18, tube); cyl(.45, .45, .2, 0x2a2a2e, 0, 2.9, 0, 18, tube); cyl(.08, .08, .3, 0x1a1a1e, .45, 2.5, 0, 8, tube).rotation.z = Math.PI / 2; }
plane(30, 30, pm(0x9a8060, { roughness: .95 }), 470, .02, -120, -Math.PI / 2, 0, WORLD);

// ---------------------------------------------------------------- the comet Hale-Bopp: a head and two tails, placed on screen per shot
const COMET = grp(WORLD);
const tailT = pix(64, 256, (g, w, h) => { const gr = g.createLinearGradient(0, h, 0, 0); gr.addColorStop(0, "rgba(255,255,255,.9)"); gr.addColorStop(.3, "rgba(255,255,255,.35)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  const hz = g.createLinearGradient(0, 0, w, 0); hz.addColorStop(0, "rgba(0,0,0,1)"); hz.addColorStop(.5, "rgba(0,0,0,0)"); hz.addColorStop(1, "rgba(0,0,0,1)"); g.globalCompositeOperation = "destination-out"; g.fillStyle = hz; g.fillRect(0, 0, w, h); });
{ const hd = orb(COMET, 0xeef4ff, .5, 5); hd.position.set(0, 0, .1);
  const dust = new THREE.Mesh(new THREE.PlaneGeometry(4, 22), new THREE.MeshBasicMaterial({ map: tailT, color: 0xfff0d8, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, opacity: .8 })); dust.position.set(-1.6, 10.5, 0); dust.rotation.z = .2; COMET.add(dust);
  const ion = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 28), new THREE.MeshBasicMaterial({ map: tailT, color: 0x8ab8ff, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, opacity: .6 })); ion.position.set(.6, 13.5, 0); ion.rotation.z = -.05; COMET.add(ion);
  COMET.traverse((o) => (o.frustumCulled = false)); }
function skyAt(o, sx, sy, D, s = 1, rz = 0) {           // put o at screen point (sx, sy) (-1..1), D away from the camera, facing it
  camera.updateMatrixWorld(); const th = Math.tan(camera.fov * D2R / 2), tw = th * camera.aspect;
  o.position.set(sx * tw * D, sy * th * D, -D).applyMatrix4(camera.matrixWorld); o.quaternion.copy(camera.quaternion); o.rotateZ(rz); o.scale.setScalar(s); o.visible = true;
}

// ---------------------------------------------------------------- screen-space masks carried with the camera: a camcorder viewfinder, a telescope eyepiece
const CAMOV = new THREE.Group(); scene.add(CAMOV);
const camovM = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthTest: false, depthWrite: false, fog: false });
const CAMOVP = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), camovM); CAMOVP.renderOrder = 999; CAMOVP.frustumCulled = false; CAMOV.add(CAMOVP); CAMOV.visible = false;
let OVTEX = {};
function camMask(key) {                                 // after setCam: fill the frame with a mask texture
  CAMOV.visible = true; const d = .5, h = 2 * d * Math.tan(camera.fov * D2R / 2), w = h * camera.aspect;
  CAMOV.position.copy(camera.position); CAMOV.quaternion.copy(camera.quaternion); CAMOVP.position.set(0, 0, -d); CAMOVP.scale.set(w, h, 1);
  if (OVTEX[key] && camovM.map !== OVTEX[key]) { camovM.map = OVTEX[key]; camovM.needsUpdate = true; }
}

// ================================================================ THE INDOOR SETS (z -3000)
const DESK = deskB(WORLD, 0, -3000, 20, 13);
const MAPAZ = sheet(DESK, 10, 7.8, "mapaz", 0, .015, 0, .01);
const MW = 10, MH = 7.8, mp = (px, py) => [(px / 1024 - .5) * MW, (py / 800 - .5) * MH];    // a point on the map canvas, on the sheet
const RPTS = [[214, 168], [452, 318], [446, 372], [520, 520], [652, 690]].map(([x, y]) => mp(x, y));
const ROUTE = routeB(grp(DESK, 0, .03, 0), RPTS.slice(0, 4), { y: 0, dash: .2, w: .08, c: 0xd8302a });
const PINS = RPTS.map(([x, z]) => { const g = grp(DESK, x, .05, z); cyl(.12, .12, .05, 0xd8302a, 0, .02, 0, 14, g); const o = orb(g, 0xff5040, .05, .7); o.position.y = .1; return g; });
const CLIP = sheet(DESK, 4.2, 5.2, "clip", -7.2, .02, 1.0, .12);
sheet(DESK, 3.4, 2.4, "photo", 6.8, .02, -2.2, -.15);
const LAMPD = lampB(DESK, 7.6, 0, -4.6); LAMPD.scale.setScalar(2.0);

const LIV = grp(WORLD, 200, 0, -3000);
const TVSCR = new THREE.Mesh(new THREE.PlaneGeometry(1.76, 1.32), feedMat);
{ const wp = pix(256, 256, (g, w, h) => { g.fillStyle = "#c8b49a"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(120,90,60,.12)"; for (let x = 0; x < w; x += 32) g.fillRect(x, 0, 10, h); });
  roomB(LIV, 12, 10, 3.4, { floor: pm(0x6a5a4a, { roughness: .8 }), wall: new THREE.MeshStandardMaterial({ map: rep(wp, 4, 1.4), roughness: .9 }), ceil: pm(0xd8d0c4) });
  const tv = grp(LIV, -3.4, 0, -3.0, .5); LIV.userData.tv = tv; rb(2.6, .9, 1.4, .05, 0x4a3628, 0, .45, 0, tv); rb(2.3, 1.85, 1.9, .14, 0x2a2a30, 0, 1.85, -.1, tv); TVSCR.position.set(0, 1.9, .86); tv.add(TVSCR);
  const bar = plane(1.76, .26, lateE("tvbar", 1.2, { transparent: true }), 0, 1.36, .875, 0, 0, tv); bar.renderOrder = 2;
  const so = grp(LIV, 2.0, 0, 1.4, -2.1); rb(4.2, .7, 1.6, .2, 0x6a4a5a, 0, .55, 0, so); rb(4.2, 1.1, .5, .2, 0x6a4a5a, 0, 1.1, -.6, so); for (const s of [-1, 1]) rb(.5, .9, 1.6, .2, 0x6a4a5a, s * 2.1, .7, 0, so);
  rb(2.0, .5, 1.1, .06, 0x5a4030, -.2, .25, -.4, LIV); lampB(LIV, 4.6, 0, -3.6).scale.setScalar(1.4);
  windowB(LIV, 1.0, 1.9, -4.95, 0, 2.0, 1.4, { frame: 0xe8e0d0 }); }

const PRESS = grp(WORLD, 400, 0, -3000);
{ const cur = pix(256, 256, (g, w, h) => { g.fillStyle = "#2a3a6a"; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 16) { g.fillStyle = `rgba(0,0,0,${.12 + .1 * Math.sin(x)})`; g.fillRect(x, 0, 8, h); } });
  roomB(PRESS, 18, 14, 4.6, { floor: pm(0x5a4a44, { roughness: .8 }), wall: pm(0xd8d0c0, { roughness: .9 }), ceil: pm(0xe0dcd4) });
  plane(12, 4.4, new THREE.MeshStandardMaterial({ map: rep(cur, 6, 1), roughness: .9 }), 0, 2.2, -6.9, 0, 0, PRESS);
  rb(6, .5, 3, .06, 0x6a4a34, 0, .25, -4.8, PRESS);
  const pod = grp(PRESS, 0, .5, -4.4); PRESS.userData.pod = pod; rb(1.3, 1.25, .8, .06, 0x7a5638, 0, .62, 0, pod); rb(1.5, .1, .9, .03, 0x5a3e28, 0, 1.28, -.05, pod).rotation.x = .2;
  rod([0, 1.3, .3], [0, 1.75, .5], .025, 0x2a2a2e, pod); ico(.07, 1, 0x1a1a1a, 0, 1.77, .53, pod);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 6; c++) { const g = grp(PRESS, -5 + c * 2, 0, .5 + r * 2); bx(.9, .1, .9, 0x3a3a44, 0, .6, 0, g); bx(.9, .9, .1, 0x3a3a44, 0, 1.0, .45, g); bx(.08, .6, .08, 0x2a2a30, 0, .3, 0, g); }
  for (const x of [-6.5, 6.5]) { const cam = grp(PRESS, x, 0, 4.2, x < 0 ? Math.PI + .5 : Math.PI - .5); for (let k = 0; k < 3; k++) rod([Math.cos(k * 2.1) * .5, 0, Math.sin(k * 2.1) * .5], [0, 1.6, 0], .03, 0x2a2a2e, cam); rb(.6, .6, 1.2, .08, 0x2a2a30, 0, 1.9, 0, cam); cyl(.2, .22, .4, 0x1a1a1e, 0, 1.9, .75, 12, cam).rotation.x = Math.PI / 2; } }
const COUN = grp(WORLD, 600, 0, -3000);
{ const pan = pix(256, 256, (g, w, h) => { g.fillStyle = "#7a5236"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(40,24,12,.5)"; g.lineWidth = 6; for (let x = 0; x < w; x += 64) g.strokeRect(x + 6, 10, 52, h - 20); });
  roomB(COUN, 18, 14, 5, { floor: pm(0x3a3a5a, { roughness: .85 }), wall: new THREE.MeshStandardMaterial({ map: rep(pan, 6, 1), roughness: .7 }), ceil: pm(0xd8d0c4) });
  rb(14, .6, 4, .06, 0x5a3c26, 0, .3, -5, COUN); rb(13, 1.3, .3, .05, 0x6a4a30, 0, 1.25, -3.2, COUN); rb(13, .1, 1.4, .03, 0x4a3020, 0, 1.92, -3.9, COUN);
  for (let i = 0; i < 5; i++) { const x = -5 + i * 2.5; bx(.9, .25, .1, 0xe8e0c8, x, 2.1, -3.3, COUN); rod([x + .4, 1.95, -3.6], [x + .4, 2.3, -3.35], .02, 0x2a2a2e, COUN); }
  const lec = grp(COUN, 0, 0, 1.6); COUN.userData.lec = lec; rb(1.2, 1.3, .7, .05, 0x6a4a30, 0, .65, 0, lec); rb(1.3, .1, .8, .03, 0x4a3020, 0, 1.33, 0, lec).rotation.x = -.2;
  for (let k = 0; k < 6; k++) { const s = plane(.5, .66, lateM("report", { side: DS }), -.15 + k * .03, 1.4 + k * .012, -.05 + (hash(k) - .5) * .06, -Math.PI / 2 + .2, 0, lec); s.rotation.z = (hash(k * 3) - .5) * .3; }
  for (let r = 0; r < 2; r++) for (let c = 0; c < 7; c++) { const g = grp(COUN, -6 + c * 2, 0, 4 + r * 2); bx(.9, .1, .9, 0x6a2a2a, 0, .6, 0, g); bx(.9, .9, .1, 0x6a2a2a, 0, 1.0, .45, g); } }
const STU = grp(WORLD, 800, 0, -3000);
{ plane(30, 30, pm(0x18181e, { roughness: .9 }), 0, 0, 0, -Math.PI / 2, 0, STU); plane(30, 9, pm(0x1e1e26, { roughness: .95 }), 0, 4.5, -5, 0, 0, STU);
  for (const [x, ry, c] of [[-1.6, .7, 0x7a3a2a], [1.6, -.7 - Math.PI * 0, 0x3a3a44]]) { const g = grp(STU, x, 0, 0, ry); rb(1.2, .5, 1.1, .12, c, 0, .62, 0, g); rb(1.2, 1.1, .3, .12, c, 0, 1.2, -.5, g); for (const s of [-1, 1]) rb(.2, .5, 1.0, .08, c, s * .6, .95, 0, g); }
  const sb = grp(STU, -4.2, 0, 2.2, 2.3); rod([0, 0, 0], [0, 2.6, 0], .04, 0x2a2a2e, sb); const pnl = plane(1.6, 1.6, new THREE.MeshBasicMaterial({ color: 0xfff4e0 }), 0, 3.1, 0, 0, 0, sb); pnl.material.color.multiplyScalar(1.4); bx(1.8, 1.8, .3, 0x1a1a1e, 0, 3.1, -.2, sb);
  const cam = grp(STU, 3.4, 0, 3.6, -2.4); for (let k = 0; k < 3; k++) rod([Math.cos(k * 2.1) * .5, 0, Math.sin(k * 2.1) * .5], [0, 1.5, 0], .03, 0x2a2a2e, cam); rb(.6, .6, 1.2, .08, 0x2a2a30, 0, 1.8, 0, cam);
  const pl0 = grp(STU, -3, 0, -3.5); cyl(.4, .3, .7, 0x5a4a3a, 0, .35, 0, 10, pl0); for (let k = 0; k < 6; k++) { const l = rb(.25, 1.4, .1, .05, 0x3a6a3a, 0, 1.3, 0, pl0); l.rotation.set(Math.cos(k) * .5, k, Math.sin(k) * .5); } }

const SETS = [DESERT, CITY, VG, DESK, LIV, PRESS, COUN, STU, RAMP, PAUL, STAN, COMET];
const use = (...g) => g.forEach((s) => (s.visible = true));

// ================================================================ PEOPLE
const SKIN = [0xf2c9a0, 0xe8b890, 0xf0c8a4, 0xd8a47c, 0xc89070, 0xa8724c, 0xf2d2b4];
const TIM = makeBlock({ top: 0x4a6a8a, sleeve: 0x4a6a8a, pants: 0x4a4a52, skin: SKIN[1], hair: "short", hairC: 0x9a948c, shoe: 0x3a2a1e, seed: 301 });
const BOB = makeBlock({ top: 0xb85a6a, sleeve: 0xb85a6a, pants: 0x4a4a6a, skin: SKIN[0], hair: "bun", hairC: 0xa8845a, shoe: 0x5a3a3a, seed: 302 });
const HAL = makeBlock({ top: 0x3a6a4a, sleeve: 0x3a6a4a, pants: 0x3a3e4a, skin: SKIN[2], hair: "short", hairC: 0x5a3a20, shoe: 0x2a2a30, seed: 303 });
const DAM = makeBlock({ top: 0xe0a030, sleeve: 0xe0a030, pants: 0x3a4a7a, skin: SKIN[6], hair: "short", hairC: 0x6a4a2a, shoe: 0xe8e8e8, seed: 304, scale: .72 });
const LEYS = [TIM, BOB, HAL, DAM];
const NB_C = [[0x7a3a3a, 0x3a3a3a, 0], [0x3a5a7a, 0x4a4a4a, 3], [0xd8c8a0, 0x5a4a3a, 4], [0x5a7a4a, 0x3a3a44, 5], [0x8a6a9a, 0x3a3a44, 1], [0xc87a3a, 0x2a2a30, 2], [0x2a4a6a, 0x5a5a5a, 3], [0x9a3a5a, 0x3a3a44, 0]];
const NEI = NB_C.map(([c, p, sk], i) => makeBlock({ top: c, sleeve: c, pants: p, skin: SKIN[sk], hair: i % 3 === 1 ? "long" : i % 3 === 2 ? "bun" : "short", hairC: [0x2a1a10, 0x6a4a2a, 0xa88050, 0x1a1a1a][i % 4], shoe: 0x2a2a30, seed: 310 + i, scale: i === 5 ? .75 : 1 }));
function camcorder(F) { const g = grp(F.arm[1], 0, -.72, .14); rb(.28, .5, .32, .06, 0x1e1e24, 0, 0, 0, g); cyl(.1, .12, .2, 0x101014, 0, -.32, .02, 12, g); const r = orb(g, 0xff3030, .03, .25); r.position.set(.1, .2, .17); g.traverse((o) => (o.frustumCulled = false)); g.visible = false; F.cc = g; return g; }
[NEI[0], NEI[1], NEI[3], NEI[6]].forEach(camcorder);
const holdCam = (o = {}) => ({ a: [[1.25, -.12], [1.42, .02]], ...o });
const OFFR = makeBlock({ top: 0x6a5a40, sleeve: 0x6a5a40, pants: 0x3a3a44, skin: SKIN[3], hair: "short", hairC: 0x8a8a84, shoe: 0x2a2018, seed: 330 });
const MITCH = makeBlock({ top: 0x3a4a6a, sleeve: 0x3a4a6a, hood: true, pants: 0x3a3a3a, skin: SKIN[2], hair: "short", hairC: 0x6a4a2a, shoe: 0x2a2a30, seed: 340 });
const BARW = makeBlock({ top: 0x7a2a3a, sleeve: 0x7a2a3a, lapel: 0x5a1e2a, shirt: 0xf0e8e0, pants: 0x2a2a30, skin: SKIN[0], hair: "long", hairC: 0xc8a060, shoe: 0x2a1a1a, seed: 350 });
const COUNM = [0, 1].map((i) => makeBlock({ top: [0x2a2a3a, 0x4a3a2a][i], sleeve: [0x2a2a3a, 0x4a3a2a][i], shirt: 0xf0ece4, tie: [0x3a5a8a, 0x8a3a2a][i], pants: 0x2a2a30, skin: SKIN[i * 3 + 1], hair: "short", hairC: [0x3a2a1a, 0x8a8a8a][i], seed: 355 + i }));
const SYM = makeBlock({ top: 0x2a3444, sleeve: 0x2a3444, pants: 0x2a3444, shirt: 0xf2f0ea, tie: 0x8a2a2a, lapel: 0x222a38, skin: SKIN[2], hair: "short", hairC: 0xb8b0a8, shoe: 0x141418, seed: 360 });
const SYM7 = makeBlock({ top: 0x3a3a44, sleeve: 0x3a3a44, pants: 0x3a3a44, shirt: 0xeef0f4, tie: 0x2a4a7a, lapel: 0x30303a, skin: SKIN[2], hair: "short", hairC: 0xe4e2dc, shoe: 0x141418, seed: 361 });
const AIDE = makeBlock({ top: 0x6aa84a, sleeve: 0x6aa84a, pants: 0x6aa84a, skin: 0x8ad06a, hair: "none", shoe: 0x3a5a2a, seed: 365 });
{ const g = grp(AIDE.head); AIDE.mask = g; rb(.92, .98, .8, .3, 0x8ad06a, 0, .42, .02, g); for (const s of [-1, 1]) { const e = new THREE.Mesh(GEO.orb, pm(0x101014, { roughness: .2 })); e.scale.set(.15, .09, .05); e.position.set(s * .2, .48, .42); e.rotation.z = -s * .45; g.add(e); const hl = new THREE.Mesh(GEO.orb, new THREE.MeshBasicMaterial({ color: 0xffffff })); hl.scale.setScalar(.025); hl.position.set(s * .2 + .05, .52, .465); g.add(hl); }
  const m = rb(.12, .03, .03, .01, 0x2a4a1e, 0, .2, .42, g); m.material = pm(0x3a5a2a); g.traverse((o) => (o.frustumCulled = false)); }
const REP = [[0x5a5a6a, 1], [0x8a6a4a, 0], [0x3a4a3a, 3], [0x6a3a3a, 2], [0x4a5a7a, 4], [0x7a7a7a, 6]].map(([c, sk], i) => makeBlock({ top: c, sleeve: c, pants: 0x2a2a30, skin: SKIN[sk], hair: i % 2 ? "bun" : "short", hairC: [0x2a1a10, 0x6a4a2a, 0x1a1a1a][i % 3], shoe: 0x1a1a1a, seed: 370 + i }));
REP.forEach((F, i) => { if (i % 2 === 0) { const g = grp(F.arm[1], 0, -.7, .16); rb(.3, .22, .3, .04, 0x1a1a1e, 0, 0, 0, g); cyl(.08, .08, .14, 0x0a0a0e, 0, -.15, .05, 10, g); F.camf = g; g.traverse((o) => (o.frustumCulled = false)); } else { const g = grp(F.arm[1], 0, -.7, .16); bx(.24, .3, .03, 0xf0ece0, 0, 0, 0, g); F.pad = g; } });
const PILOT = makeBlock({ top: 0x5a6248, sleeve: 0x5a6248, pants: 0x5a6248, skin: SKIN[1], hair: "short", hairC: 0x4a3a2a, shoe: 0x2a2018, seed: 380 });
const INTV = makeBlock({ top: 0x4a4a52, sleeve: 0x4a4a52, pants: 0x2a2a30, skin: SKIN[4], hair: "bun", hairC: 0x1a1a1a, shoe: 0x1a1a1a, seed: 381 });
const PEOPLE = [...LEYS, ...NEI, OFFR, MITCH, BARW, ...COUNM, SYM, SYM7, AIDE, ...REP, PILOT, INTV];

// ---------------------------------------------------------------- thin cloud over Glendale, the sight-line diagram
const THIN = grp(WORLD); cloudField(THIN, 22, [-260, 260], [150, 175], [-260, 260], 36, 0xb0b0c8, 5, { alpha: .2 }); THIN.visible = false;
const SIGHT = grp(WORLD), SIGHTD = [];
{ const m = new THREE.MeshBasicMaterial({ color: 0xffe080, fog: false, transparent: true, opacity: .95 }); for (let i = 0; i < 70; i++) { const b = new THREE.Mesh(BOXG, m); b.frustumCulled = false; SIGHT.add(b); SIGHTD.push(b); } SIGHT.userData.m = m; SIGHT.visible = false; }
function sightLine(a, b, k = 1, w = 2.2, c = 0xffe080) {      // a dashed line from a to b, drawn to fraction k
  SIGHT.visible = true; SIGHT.userData.m.color.set(c); const L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = SIGHTD.length;
  RV.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(); Q.setFromUnitVectors(new THREE.Vector3(0, 0, 1), RV);
  SIGHTD.forEach((m, i) => { const f = (i + .5) / n; m.visible = f <= k; m.position.set(lerp(a[0], b[0], f), lerp(a[1], b[1], f), lerp(a[2], b[2], f)); m.quaternion.copy(Q); m.scale.set(w, w, L / n * .55); });
}
const EYEM = orb(WORLD, 0x80c8ff, 2.0, 18); EYEM.visible = false;          // the viewer's marker on the diagram

// ================================================================ looks
Object.assign(LOOKS, {
  dusk: { fog: [0xc89888, 220, 880], sky: [0x26386a, 0xf0a070, 0xd8a080], hemi: [0xf0d0c0, 0x3a3a40, .95], sun: [0xffa060, 1.35, [-.85, .16, .35]], g: { uSat: .98, uWarm: .08, uVig: .38, uGrain: .03 }, bloom: .4, bth: .75 },
  eve: { fog: [0x161a2c, 160, 880], sky: [0x03050e, 0x141a3a, 0x4a3438], hemi: [0x8090c0, 0x1a1612, .8], sun: [0xa0b0e0, .45, [.3, .8, -.4]], g: { uSat: .92, uCool: .08, uVig: .48, uGrain: .05 }, bloom: .7, bth: .5, stars: .85 },
  night: { fog: [0x10121e, 160, 880], sky: [0x020308, 0x0e1230, 0x40302e], hemi: [0x7080b0, 0x141210, .7], sun: [0x9aa8d8, .4, [.3, .8, -.4]], g: { uSat: .9, uCool: .1, uVig: .5, uGrain: .05 }, bloom: .75, bth: .5, stars: .9 },
  range: { fog: [0x0c0c16, 200, 880], sky: [0x020308, 0x0c1026, 0x30242a], hemi: [0x5a6488, 0x100c0a, .6], sun: [0x8a98c8, .35, [-.3, .8, -.5]], g: { uSat: .9, uCool: .08, uVig: .5, uGrain: .05 }, bloom: .8, bth: .45, stars: 1 },
  paul: { fog: [0x12121c, 120, 760], sky: [0x02040a, 0x101830, 0x3a2a2a], hemi: [0x8090c0, 0x141210, .8], sun: [0xa0b0e0, .5, [.2, .8, .5]], g: { uSat: .9, uCool: .1, uVig: .5, uGrain: .05 }, bloom: .75, bth: .5, stars: 1 },
  room: { fog: [0x1a1410, 14, 40], sky: null, hemi: [0xffe0c0, 0x3a2a20, .7], sun: [0xffe0c0, .5, [-.3, 1, .4]], g: { uWarm: .1, uVig: .45, uGrain: .05 }, bloom: .45, bth: .7 },
  press: { fog: [0x2a2a30, 24, 70], sky: null, hemi: [0xfff4e8, 0x4a4a50, 1.05], sun: [0xfff4e8, .8, [.2, 1, .6]], g: { uSat: .95, uVig: .35, uGrain: .04, uSepia: .06 }, bloom: .4, bth: .75 },
  council: { fog: [0x1a1410, 24, 70], sky: null, hemi: [0xffe8d0, 0x3a2a20, .95], sun: [0xffe8d0, .7, [.3, 1, .5]], g: { uWarm: .06, uVig: .4, uGrain: .045 }, bloom: .4, bth: .75 },
  studio: { fog: [0x0a0a10, 12, 40], sky: null, hemi: [0x9a9ab8, 0x141418, .55], sun: [0xfff0e0, .6, [-.6, .8, .5]], g: { uVig: .5, uGrain: .03, uCon: .05 }, bloom: .4, bth: .75 },
  day: { fog: [0xd8d0c0, 240, 880], sky: [0x3a6ab8, 0xa8c8e8, 0xe8dcc8], hemi: [0xeef4ff, 0x8a7a5a, 1.0], sun: [0xfff0dc, 1.8, [.5, .6, .4]], g: { uSat: 1.0, uVig: .28, uGrain: .03 }, bloom: .28, bth: .85 },
  desk: { fog: [0x0a0806, 14, 60], sky: null, hemi: [0x8a7058, 0x140e0a, .5], sun: [0xffe0b8, .9, [-.3, 1, .4]], g: { uSat: .9, uWarm: .14, uVig: .5, uGrain: .04 }, bloom: .4 },
  today: { fog: [0xb89090, 220, 880], sky: [0x1e2e5e, 0xe8906a, 0xc89488], hemi: [0xf0d0c8, 0x3a3a44, .9], sun: [0xff9a68, 1.2, [-.85, .12, .4]], g: { uSat: .96, uWarm: .06, uVig: .4, uGrain: .03 }, bloom: .45, bth: .7, stars: .1 },
});

// ================================================================ textures
function TEXTURES(T) {
  const SERIF = (s) => `${s}px ISerif, serif`;
  const paper = (g, w, h, c = "#ece4cc") => { g.fillStyle = c; g.fillRect(0, 0, w, h); for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(120,90,50,${hash(i) * .05})`; g.fillRect(hash(i * 3) * w, hash(i * 7) * h, 3 + hash(i * 5) * 20, 2); } };
  const LON = (lo) => 300 + (lo + 114.05) * 95, LAT = (la) => 60 + (37 - la) * 115;
  T.mapaz = txt("mapaz", 1024, 800, (g, w, h) => {
    paper(g, w, h, "#e8dcbc");
    g.fillStyle = "#d8c8a0"; g.fillRect(0, 0, 300, h);                                  // Nevada and California, to the west
    g.fillStyle = "#e8d2a4"; g.beginPath();
    [[300, 60], [775, 60], [775, 712], [583, 712], [229, 577], [248, 555], [238, 474], [295, 370], [248, 290], [262, 200], [300, 164]].forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fill();
    g.strokeStyle = "#7a5a3a"; g.lineWidth = 5; g.setLineDash([]); g.stroke();
    g.strokeStyle = "#4a7aa8"; g.lineWidth = 6; g.beginPath(); [[300, 164], [262, 200], [248, 290], [295, 370], [238, 474], [248, 555], [229, 577]].forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke();
    g.fillStyle = "rgba(120,90,60,.25)"; for (const [x, y, r] of [[LON(-112.2), LAT(33.2), 20], [LON(-111.9), LAT(33.35), 12], [LON(-111.7), LAT(33.6), 14], [LON(-112.4), LAT(34.6), 16], [LON(-113.3), LAT(32.7), 60]]) { g.beginPath(); g.ellipse(x, y, r * 1.4, r * .7, -.7, 0, 7); g.fill(); }
    g.fillStyle = "rgba(170,60,40,.18)"; g.beginPath(); g.ellipse(LON(-113.2), LAT(32.75), 95, 42, -.15, 0, 7); g.fill();
    g.fillStyle = "#5a3a22"; g.font = FONT(800, 30); g.textAlign = "center";
    g.fillText("ARIZONA", 640, 250); g.fillText("NEVADA", 130, 110);
    g.font = FONT(700, 20); g.fillStyle = "#8a3a2a"; g.fillText("GOLDWATER RANGE", LON(-113.2), LAT(32.75) + 52);
    g.fillStyle = "#6a4a2a"; g.fillText("SIERRA ESTRELLA", LON(-112.2) - 20, LAT(33.2) + 40);
    g.font = FONT(800, 24); g.fillStyle = "#2a1e14";
    for (const [n, lo, la, dx, dy] of [["HENDERSON", -114.98, 36.04, 0, -24], ["PAULDEN", -112.47, 34.88, -82, 8], ["PRESCOTT", -112.47, 34.54, -88, 14], ["PHOENIX", -112.07, 33.45, 78, 8], ["TUCSON", -110.97, 32.22, 68, 8]]) {
      const x = LON(lo), y = LAT(la); g.fillStyle = "#2a1e14"; g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); g.fillText(n, x + dx, y + dy); }
    g.strokeStyle = "rgba(90,60,30,.35)"; g.lineWidth = 2; g.setLineDash([10, 8]); g.strokeRect(14, 14, w - 28, h - 28);
  });
  T.clip = txt("clip", 420, 520, (g, w, h) => { paper(g, w, h, "#efe8d6"); g.fillStyle = "#1e1a16"; g.textAlign = "center"; g.font = SERIF(34); g.fillText("The Valley Daily", w / 2, 50); g.fillRect(16, 64, w - 32, 3);
    g.font = FONT(800, 40); g.fillText("LIGHTS OVER", w / 2, 118); g.fillText("PHOENIX", w / 2, 164); g.font = SERIF(22); g.fillText("Hundreds call in to report a", w / 2, 202); g.fillText("V-shape in the night sky", w / 2, 230);
    g.fillStyle = "#2a2a34"; g.fillRect(30, 252, w - 60, 140); g.fillStyle = "#ffb050"; for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(80 + i * 64, 300 + Math.abs(i - 2) * 22, 7, 0, 7); g.fill(); }
    g.fillStyle = "rgba(30,26,22,.4)"; for (let i = 0; i < 6; i++) g.fillRect(30, 412 + i * 16, w - 60 - hash(i) * 80, 6); });
  T.photo = txt("photo", 340, 240, (g, w, h) => { g.fillStyle = "#f4f0e6"; g.fillRect(0, 0, w, h); g.fillStyle = "#101828"; g.fillRect(14, 14, w - 28, h - 28); g.fillStyle = "#1a1410"; g.beginPath(); g.moveTo(14, h - 14); for (let x = 14; x < w - 14; x += 20) g.lineTo(x, h - 50 - Math.sin(x * .05) * 14 - hash(x) * 10); g.lineTo(w - 14, h - 14); g.fill();
    g.fillStyle = "#ffa040"; g.shadowColor = "#ffa040"; g.shadowBlur = 14; for (let i = 0; i < 6; i++) { g.beginPath(); g.arc(50 + i * 46, 110 + hash(i) * 14, 6, 0, 7); g.fill(); } g.shadowBlur = 0; });
  T.report = txt("report", 256, 340, (g, w, h) => { paper(g, w, h, "#f4f0e4"); g.fillStyle = "#2a2a30"; g.font = FONT(800, 22); g.fillText("SIGHTING REPORT", 20, 40); g.fillStyle = "rgba(30,30,40,.4)"; for (let i = 0; i < 12; i++) g.fillRect(20, 70 + i * 20, w - 40 - hash(i) * 60, 6); });
  const tv = (key, draw) => (T[key] = txt(key, 512, 384, (g, w, h) => { draw(g, w, h); g.fillStyle = "rgba(0,0,0,.12)"; for (let y = 0; y < h; y += 4) g.fillRect(0, y, w, 2); }));
  tv("tvorbs", (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#080c1e"); gr.addColorStop(1, "#24203a"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = "#0a0808"; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 16) g.lineTo(x, 250 - Math.sin(x * .02) * 18 - hash(x) * 12); g.lineTo(w, h); g.fill();
    g.shadowColor = "#ff9a40"; g.shadowBlur = 22; g.fillStyle = "#ffc070"; for (let i = 0; i < 7; i++) { g.beginPath(); g.arc(70 + i * 62, 150 + hash(i * 3) * 30, 9, 0, 7); g.fill(); } g.shadowBlur = 0;
    g.fillStyle = "#b8202a"; g.fillRect(0, 300, w, 50); g.fillStyle = "#fff"; g.font = FONT(800, 30); g.fillText("LIGHTS OVER PHOENIX", 18, 336); g.fillStyle = "#fff"; g.font = FONT(800, 22); g.fillText("LIVE", w - 74, 40); g.fillStyle = "#ff3030"; g.beginPath(); g.arc(w - 90, 32, 8, 0, 7); g.fill(); });
  tv("tvpress", (g, w, h) => { g.fillStyle = "#2a3a6a"; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 24) { g.fillStyle = "rgba(0,0,0,.15)"; g.fillRect(x, 0, 12, h); }
    g.fillStyle = "#7a5638"; g.fillRect(150, 200, 90, 120); g.fillStyle = "#f2c9a0"; g.fillRect(170, 120, 50, 56); g.fillStyle = "#b8b0a8"; g.fillRect(166, 112, 58, 16); g.fillStyle = "#2a3444"; g.fillRect(160, 176, 70, 40);
    g.fillStyle = "#8ad06a"; g.fillRect(300, 110, 64, 70); g.fillStyle = "#101014"; g.beginPath(); g.ellipse(318, 140, 10, 6, -.4, 0, 7); g.fill(); g.beginPath(); g.ellipse(346, 140, 10, 6, .4, 0, 7); g.fill(); g.fillStyle = "#6aa84a"; g.fillRect(296, 180, 72, 120);
    g.fillStyle = "#1a3a8a"; g.fillRect(0, 300, w, 50); g.fillStyle = "#fff"; g.font = FONT(800, 28); g.fillText("GOVERNOR'S PRESS CONFERENCE", 14, 335); });
  const vf = (key, w0, h0) => (OVTEX[key] = txt(key, w0, h0, (g, w, h) => { const m = Math.round(Math.min(w, h) * .07), L = m * 1.4; g.strokeStyle = "rgba(255,255,255,.85)"; g.lineWidth = 6;
    for (const [x, y, sx, sy] of [[m, m, 1, 1], [w - m, m, -1, 1], [m, h - m, 1, -1], [w - m, h - m, -1, -1]]) { g.beginPath(); g.moveTo(x, y + sy * L); g.lineTo(x, y); g.lineTo(x + sx * L, y); g.stroke(); }
    const fs = Math.round(Math.min(w, h) * .05); g.font = MONO(fs); g.fillStyle = "rgba(255,255,255,.92)"; g.fillText("REC", m + L * .9, m + fs * 1.6); g.fillStyle = "#ff3030"; g.beginPath(); g.arc(m + L * .5, m + fs * 1.25, fs * .35, 0, 7); g.fill();
    g.fillStyle = "rgba(255,255,255,.92)"; g.textAlign = "right"; g.fillText("MAR 13 1997", w - m - L * .3, h - m - fs * 1.9); g.fillText("10:04 PM", w - m - L * .3, h - m - fs * .7);
    g.textAlign = "left"; g.fillText("SP", m + L * .3, h - m - fs * .7); g.strokeRect(w - m - L * 1.6, m + fs * .6, L * 1.1, fs * .9); g.fillRect(w - m - L * 1.5, m + fs * .7, L * .7, fs * .7);
    g.strokeStyle = "rgba(255,255,255,.5)"; g.lineWidth = 3; g.beginPath(); g.moveTo(w / 2 - 30, h / 2); g.lineTo(w / 2 + 30, h / 2); g.moveTo(w / 2, h / 2 - 30); g.lineTo(w / 2, h / 2 + 30); g.stroke(); }));
  vf("vf16", 1280, 720); vf("vf9", 720, 1280);
  const eye = (key, w0, h0) => (OVTEX[key] = txt(key, w0, h0, (g, w, h) => { g.fillStyle = "#000"; g.fillRect(0, 0, w, h); const r = Math.min(w, h) * .42; g.globalCompositeOperation = "destination-out";
    const gr = g.createRadialGradient(w / 2, h / 2, r * .86, w / 2, h / 2, r); gr.addColorStop(0, "rgba(0,0,0,1)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.beginPath(); g.arc(w / 2, h / 2, r, 0, 7); g.fill(); g.globalCompositeOperation = "source-over"; }));
  eye("eye16", 1280, 720); eye("eye9", 720, 1280);
}

// ================================================================ per-shot reset and helpers
function RESET() {
  baseReset();
  SETS.forEach((s) => (s.visible = false)); [...JETS, ...FLARES, ...PLIGHTS, THIN, SIGHT, EYEM].forEach((o) => (o.visible = false)); CAMOV.visible = false;
  VJETS.forEach((j) => (j.visible = false)); VBODY.visible = false; VG.scale.setScalar(1); VG.rotation.set(0, 0, 0);
  DESERT.scale.set(1, 1, 1); SHADOW_EXT = 14; grade.uniforms.uFlash.value = 0; skyU.uGlow.value = 0; skyU.uStars.value = 0;
  ROUTE.show(1); PINS.forEach((p) => (p.visible = true)); SCOPE.userData.tube.rotation.set(0, 0, 0);
  PEOPLE.forEach((F) => { if (F.cc) F.cc.visible = false; if (F.camf) F.camf.visible = false; if (F.pad) F.pad.visible = false; });
  YARD.visible = true; cityLights(1);
}
function valley(k, o = {}) {         // the city and the desert with a look; o.lights: window and street light level
  use(DESERT, CITY); look(k); GY = () => 0; SHADOW_EXT = o.shadow ?? 30;
  cityLights(o.lights ?? (k === "dusk" || k === "today" ? .45 : k === "day" ? 0 : 1)); if (LOOKS[k].stars) skyU.uStars.value = LOOKS[k].stars;
  if (k === "dusk" || k === "today") sunGlow([-.85, .12, .4], 0xffa060, 1.2);
  if (k === "eve" || k === "night") sunGlow([-.6, .05, .6], 0xff9a60, .25);
}
const at = (F) => { F.base.updateMatrixWorld(true); return F.head.localToWorld(PV.set(0, HH / 2, 0)).toArray(); };
function keyOn(F, k, c = 0xfff0dc, d = 1.8, h = .3, side = 0, L = PL[2]) {
  const p = at(F); RV.copy(camera.position).sub(PV.set(...p)).setY(0).normalize(); const sx = -RV.z * side, sz = RV.x * side;
  pl(L, p[0] + (RV.x + sx) * d, p[1] + h, p[2] + (RV.z + sz) * d, k, c, 6);
}
function frame(p, tg, fov, t, sh, sx = 0, sy = 0) {    // aim so that the point tg lands at (sx, sy) on screen (-1..1, right and up)
  const D = Math.hypot(tg[0] - p[0], tg[1] - p[1], tg[2] - p[2]); RV.set(tg[0] - p[0], tg[1] - p[1], tg[2] - p[2]).normalize();
  const R = new THREE.Vector3().crossVectors(RV, UPV).normalize(), U = new THREE.Vector3().crossVectors(R, RV), tv = Math.tan(fov * D2R / 2), th = tv * W / H;
  setCam(p, [tg[0] - R.x * sx * D * th - U.x * sy * D * tv, tg[1] - R.y * sx * D * th - U.y * sy * D * tv, tg[2] - R.z * sx * D * th - U.z * sy * D * tv], fov, t, sh);
}
function sitS(F, x, z, ry, seat, o = {}) { applyB(F, poseB({ x, z, ry, y: seat - (LEG - .22) * F.sc, abs: true, lean: o.lean ?? -.05, hy: o.hy ?? 0, hp: o.hp ?? 0, a: o.a ?? [[.5, .06], [.5, .06]], l: [Math.PI / 2, Math.PI / 2] })); }
const point = [[2.3, .18], [.1, .06]];
const lookUp = (F, x, z, tx, tz, t, o = {}) => { showB(F, true); standB(F, x, z, face(x, z, tx, tz), t, { hp: o.hp ?? -.6, hy: o.hy ?? 0, a: o.a, lean: o.lean ?? .04 }); faceB(F, o.f ?? { e: "wide", b: "up", m: "o" }); };
const SPOT = { TIM: [1.0, 5.4], BOB: [2.5, 6.0], HAL: [3.9, 5.0], DAM: [2.0, 4.2] };
function leys(t, tx = -20, tz = -120, o = {}) {           // the family on the lawn, looking up toward (tx, tz)
  const fs = o.f ?? [{ e: "wide", b: "up", m: "o" }, { e: "wide", b: "up", m: "O" }, { e: "open", b: "up", m: "o" }, { e: "wide", b: "up", m: "grin" }];
  [["TIM", TIM], ["BOB", BOB], ["HAL", HAL], ["DAM", DAM]].forEach(([n, F], i) => { const [x, z] = SPOT[n]; lookUp(F, x, z, tx, tz, t + i, { hp: (o.hp ?? -.55) - (n === "DAM" ? .1 : 0), f: fs[i], a: n === "DAM" && o.point !== false ? point : undefined }); });
}
function vSky(sd, y, s, o = {}) { vcraft(vAt(sd, y, o.off), VRY + (o.yaw ?? 0), s, o); }
function nightYard(k = "eve") { valley(k); use(VG); keyOn; }
function homeLight(F, k = 1.4) { keyOn(F, k, 0xffc890, 1.8, .3, .4, PL[2]); }

// ================================================================ SHOTS
const SHOTS = {
  // ---- cold open: 8:30 pm, people in their backyards; the V; the orbs at ten; the whole city
  o_yard(u, d, t) {
    valley("eve"); use(VG); vSky(-420 + u * 9, 70, 2.4, { solid: 0, halo: .9 });
    const out = (F, i, x, z, x0, z0) => { showB(F, true); const k = clamp((u - .6 - i * .5) / 3.2); if (k < 1) { walkTo(F, [[x0, z0], [x, z]], k, t); faceB(F, { e: "open", m: "smile" }); } else lookUp(F, x, z, -60, -260, t + i, { hp: -.5 }); };
    out(TIM, 0, SPOT.TIM[0], SPOT.TIM[1], 1.8, -4.8); out(BOB, 1, SPOT.BOB[0], SPOT.BOB[1], 2.2, -4.8); out(HAL, 2, SPOT.HAL[0], SPOT.HAL[1], 1.4, -4.8); out(DAM, 1.5, SPOT.DAM[0], SPOT.DAM[1], 1.6, -4.6);
    if (u > 4.5) faceB(DAM, { e: "wide", b: "up", m: "grin" });
    const k = sm(clamp(u / d)); frame(mix3([-14, 26, -26], [-4.6, 2.3, -2.2], sm(clamp(u / 6))), [2.4, F2(2.4, 1.6), 5.2], F2(44, 56), t, .004, 0, F2(-.12, -.1));
    homeLight(TIM, 1.6); keyOn(DAM, 1.0, 0xffc890, 1.5, .2, -.4, PL[1]);
  },
  o_v(u, d, t) {
    valley("eve"); use(VG); vSky(-150 + u * 9, 60, 2.2, { solid: 0 });
    const c = vAt(-150 + u * 9, 60); frame([2.2, 1.6, 8.4], c, F2(52, 64), t, .003, F2(-.05, 0), F2(.22, .02));
  },
  o_stars(u, d, t) {
    valley("night"); use(VG); skyU.uStars.value = 1.4; vSky(-60 + u * 8, 70, 2.6, { solid: .96 });
    const c = vC(-60 + u * 8, 70, 2.6); frame([3, 1.6, 10], c, F2(66, 76), t, .002, 0, F2(.08, 0));
  },
  o_orbs(u, d, t) {
    valley("night"); flares(40 + u, { on: 1, stagger: 0, rate: .2 });
    const tg = [FLC[0], 96, FLC[1]]; const k = sm(clamp(u / d));
    frame(mix3([18, 16, -34], [10, 14, -26], k), tg, F2(30, 36), t, .003, F2(-.2, 0), F2(0, -.05));
  },
  o_cam(u, d, t) {
    valley("night"); flares(46 + u, { rate: .2 }); const F = NEI[0]; showB(F, true); F.cc.visible = true;
    standB(F, -1.5, -22, face(-1.5, -22, FLC[0], FLC[1]), t, holdCam({ hp: -.08 })); faceB(F, { e: "wide", b: "up", m: "o" });
    const f = at(F); frame([f[0] - .2, f[1] - .15, f[2] + 2.6], f, F2(42, 54), t, .006, F2(.3, 0), F2(-.02, -.12)); keyOn(F, 1.4, 0xffb070, 1.6, .2, -.3);
  },
  o_city(u, d, t) {
    valley("night"); use(VG); flares(52 + u, { rate: .2 }); vSky(80 + u * 6, 150, 3.4, { solid: 0, halo: 1.2 });
    const k = sm(clamp(u / d)); frame(mix3([180, 90, -240], [230, 150, -330], k), [-60, 40, 120], F2(48, 60), t, .002, F2(-.15, 0), F2(-.05, -.12));
  },
  title(u, d, t) {
    valley("eve"); use(VG); vSky(-520 + u * 10, 120, 3.2, { solid: 0, halo: 1.1 });
    const k = sm(clamp(u / d)); setCam(mix3([30, 14, 60], [26, 16, 50], k), [-20, 70, -260], F2(46, 60), t, .002);
  },

  // ---- the evening: the valley at dusk, the street, the comet, the first reports
  valley(u, d, t) {
    valley("dusk", { shadow: 200 }); const k = sm(clamp(u / d));
    setCam(mix3([260, 140, 320], [180, 110, 260], k), [-60, 0, -40], F2(46, 62), t, .002);
  },
  street(u, d, t) {
    valley("dusk", { lights: .7 }); const A = NEI[2], B = NEI[4], C = NEI[5];
    [A, B, C].forEach((F) => showB(F, true));
    standB(A, -2.4, -16.6, face(-2.4, -16.6, -1.2, -17.8), t, { a: [[.3, .1], [.2, .1]] }); faceB(A, { e: "happy", m: "grin", talk: true });
    standB(B, -1.0, -17.9, face(-1.0, -17.9, -2.4, -16.6), t); faceB(B, { e: "open", m: "smile" });
    walkTo(C, [[-14, -19.2], [-4, -19.2]], clamp(u / 7), t); faceB(C, { e: "happy", m: "grin" });
    const k = sm(clamp(u / d)); frame(mix3([5.0, 2.3, -22.4], [4.4, 2.2, -21.8], k), [-1.7, 1.8, -17.2], F2(48, 58), t, .003, F2(-.05, 0), F2(-.05, -.12));
    keyOn(A, .8, 0xffc890, 1.6, .3, .3);
  },
  comet(u, d, t) {
    valley("dusk", { lights: .8 }); sunGlow([-.8, .06, -.5], 0xff9060, .9); const A = NEI[1], B = NEI[4];
    lookUp(A, -6, -18.6, -240, -240, t, { hp: -.38, a: point, f: { e: "happy", b: "up", m: "grin" } }); lookUp(B, -4.6, -19.4, -240, -240, t + 1, { hp: -.38, f: { e: "wide", b: "up", m: "smile" } });
    const k = sm(clamp(u / d)); frame(mix3([-1.4, 2.0, -14.2], [-1.9, 2.0, -14.8], k), [-5.3, 1.7, -19], F2(44, 56), t, .003, F2(.3, .05), F2(-.18, -.3));
    skyAt(COMET, F2(-.42, -.1), F2(.42, .1), 260, F2(3.6, 3.2), .55); keyOn(A, 1.0, 0xffb080, 1.6, .2, -.2);
  },
  map_hen(u, d, t) {
    use(DESK); deskLight(0, -3000, 1); ROUTE.show(0); const hp = RPTS[0]; PINS.forEach((p, i) => (p.visible = i === 0)); PINS[0].scale.setScalar(1 + .25 * Math.sin(u * 5));
    const k = sm(clamp(u / d)); setCam(mix3([hp[0] + 1.0, 6.4, -3000 + hp[1] + 4.2], [hp[0] + .6, 4.8, -3000 + hp[1] + 3.2], k), [hp[0] + F2(1.4, .6), 0, -3000 + hp[1] + .6], F2(40, 52), t, .002);
  },
  paulden(u, d, t) {
    use(PAUL, DESERT); look("paul"); skyU.uStars.value = 1; GY = () => 0; SHADOW_EXT = 20; const F = OFFR; showB(F, true);
    const py = 22 - u * 1.6; PLIGHTS.forEach((o, i) => { o.visible = py > 0; o.position.set(-30 + i * 14 + Math.sin(i * 2) * 3, py + Math.sin(i * 1.7) * 2.5, -2600 + 330); orbK(o, py > 1 ? 1 : 0, 1.0); });
    if (u < 4.6) { standB(F, 5.2, -2597, face(5.2, -2597, 0, -2270), t, { hp: -.12, a: [[.25, .1], [.2, .1]] }); faceB(F, { e: "wide", b: "worry", m: "o" });
      const f = at(F); frame([f[0] - 1.8, f[1] - .2, f[2] + 3.2], f, F2(40, 52), t, .003, F2(.3, 0), F2(.05, -.15)); keyOn(F, 1.2, 0xffa070, 1.5, .2, .3); }
    else { standB(F, 5.2, -2597, face(5.2, -2597, 0, -2270), t, { hp: -.1, hy: .05 }); faceB(F, { e: "wide", b: "worry", m: "o" });
      const f = at(F); frame([f[0] + 1.4, f[1] + .4, f[2] - 3.6], [-2, 12, -2270], F2(34, 46), t, .003, F2(0, 0), F2(.05, .12)); }
  },
  map_route(u, d, t) {
    use(DESK); deskLight(0, -3000, 1); ROUTE.show(sm(clamp((u - .4) / 5.2))); PINS.forEach((p, i) => (p.visible = i < 4)); PINS[3].scale.setScalar(1 + .3 * bump(u, 5.4, 8, .5) * Math.abs(Math.sin(u * 6)));
    const ph = RPTS[3], k = sm(clamp(u / d)); setCam(mix3([.5, 9.2, -3000 + 6.4], [ph[0] + .5, 6.0, -3000 + ph[1] + 4.6], k), mix3([-.6, 0, -3000 - .4], [ph[0], 0, -3000 + ph[1] + F2(.9, -.6)], k), F2(42, 52), t, .002);
  },

  // ---- the V: the Ley family; five lights in an arc, then a V; it passes right over them
  ley(u, d, t) {
    valley("eve"); use(VG); vSky(-520, 190, 2.4, { arc: 1, solid: 0, halo: .8 }); leys(t, -40, -300, { hp: -.35 });
    if (u < 3) faceB(DAM, { e: "happy", b: "up", m: "grin" });
    const k = sm(clamp(u / d)); frame(mix3([-2.0, 1.85, .6], [-1.5, 1.8, 1.2], k), [2.4, F2(1.9, 1.5), 5.1], F2(44, 58), t, .003, F2(.05, 0), F2(-.1, -.15));
    homeLight(TIM, 1.6); keyOn(HAL, 1.2, 0xffc890, 1.6, .2, -.4, PL[1]);
  },
  ley_pov(u, d, t) {
    valley("eve"); use(VG); const sd = -520 + u * 6; vSky(sd, 190, 2.4, { arc: 1, solid: 0, halo: .8 });
    frame([1.2, 2.2, 5.6], vAt(sd - 20, 175), F2(40, 46), t, .006, 0, F2(.12, .1));
  },
  ley_close(u, d, t) {
    valley("eve"); use(VG); const k = sm(clamp(u / d)), sd = lerp(-420, -260, k); vSky(sd, lerp(190, 150, k), 2.4, { arc: 1 - sm(clamp((u - .6) / 4.4)), solid: 0, halo: .85 });
    leys(t, vAt(sd)[0], vAt(sd)[2], { hp: -.25, point: true });
    const c = vC(sd, lerp(190, 150, k), 2.4); frame(mix3([2.0, 2.5, 9.6], [2.1, 2.45, 9.0], k), c, F2(50, 60), t, .003, F2(-.3, 0), F2(.45, .3));
  },
  ley_over(u, d, t) {
    valley("eve"); use(VG); const sd = -20 + u * 7.5; vSky(sd, 40, 1.4, { solid: .35, halo: .9 });
    const c = vAt(sd, 40); leys(t, c[0], c[2] - 10, { hp: -.9, point: true, f: [{ e: "wide", b: "up", m: "O" }, { e: "wide", b: "up", m: "O" }, { e: "wide", b: "up", m: "o" }, { e: "wide", b: "up", m: "O" }] });
    const k = sm(clamp(u / d)); frame(mix3([6.4, 1.3, -3.6], [6.0, 1.2, -2.8], k), [1.5, F2(8, 7), 5], F2(72, 80), t, .003, F2(-.1, 0), F2(.05, .05));
    homeLight(BOB, 1.8);
  },
  v_solid(u, d, t) {
    valley("night"); use(VG); skyU.uStars.value = 1.3; const sd = 20 + u * 5; vSky(sd, 42, 1.4, { solid: .97 });
    const c = vC(sd, 42, 1.4); frame([2, 1.6, 6], c, F2(74, 84), t, .002, 0, F2(.2, -.1));
  },
  glendale(u, d, t) {
    valley("eve"); use(VG, THIN); THIN.position.set(-40, -75, -20); const sd = 150 + u * 10; vSky(sd, 100, 3.6, { solid: 0, halo: 1.2, off: [-40, -60] }); const vc = vC(sd, 100, 3.6, [-40, -60]);
    NEI.forEach((F, i) => { const x = -30 + (i % 4) * 2.6 + (hash(i) - .5), z = -19.5 + Math.floor(i / 4) * 2.4 + (hash(i * 3) - .5); lookUp(F, x, z, vc[0], vc[2], t + i, { hp: -.75, a: i === 2 ? point : undefined, f: [{ e: "wide", b: "up", m: "o" }, { e: "wide", b: "up", m: "O" }, { e: "happy", b: "up", m: "grin" }][i % 3] }); });
    const k = sm(clamp(u / d)); frame(mix3([-25, 1.5, -27.5], [-25.4, 1.5, -26.8], k), [-26, F2(4.6, 4.2), -16], F2(74, 80), t, .003, 0, F2(0, .05));
  },
  silent(u, d, t) {
    valley("eve"); use(VG); vSky(40 + u * 6, 40, 1.4, { solid: .3, halo: .9 }); leys(t, 12, 60, { hp: -.7, point: false, f: [{ e: "wide", b: "up", m: "flat" }, { e: "wide", b: "up", m: "o" }, { e: "wide", b: "up", m: "flat" }, { e: "wide", b: "up", m: "o" }] });
    const f = at(TIM); frame([f[0] + 1.6, f[1] - .3, f[2] + 4.6], [f[0] + 1.0, f[1] - .3, f[2] + .3], F2(46, 58), t, .002, 0, F2(.25, -.1)); homeLight(TIM, 1.8); keyOn(DAM, 1.0, 0xffc890, 1.4, .2, -.3, PL[1]);
  },

  // ---- ten o'clock: the orbs over the mountains; camcorders; they blink out; the news
  night_city(u, d, t) {
    valley("night"); flares(0, { on: u > 3.4 ? 1 : 0, rate: .2 }); FLARES.forEach((g, i) => (g.visible = g.visible && i === 3));
    const k = sm(clamp(u / d)); frame(mix3([90, 70, -120], [70, 60, -100], k), [FLC[0], 60, FLC[1]], F2(40, 52), t, .002, 0, F2(-.05, -.1));
  },
  orbs_wide(u, d, t) {
    valley("night"); flares(u, { rate: .15 }); FLARES.forEach((g, i) => { const on = clamp((u - i * .45) / .3); g.visible = g.visible && on > 0; orbK(g.userData.o, on); });
    const k = sm(clamp(u / d)); frame(mix3([24, 19, -36], [18, 18.5, -30], k), [FLC[0], 92, FLC[1]], F2(34, 40), t, .003, 0, F2(.05, -.05));
  },
  orbs_cu(u, d, t) {
    valley("night"); flares(6 + u, { rate: .15 }); frame([0, 19, -24], [FLC[0], 96, FLC[1]], F2(9, 14), t, .004, 0, F2(.1, 0));
  },
  camcorders(u, d, t) {
    valley("night"); flares(8 + u, { rate: .15 });
    const P = [[NEI[0], -3.5, -22.5], [NEI[1], -1.4, -23.4], [NEI[3], .8, -22.3], [NEI[6], 2.9, -23.2]];
    P.forEach(([F, x, z], i) => { showB(F, true); F.cc.visible = true; standB(F, x, z, face(x, z, FLC[0], FLC[1]), t + i, holdCam({ hp: -.06 })); faceB(F, { e: "wide", b: "up", m: i % 2 ? "o" : "smile" }); });
    const k = sm(clamp(u / d)); frame(mix3([-4.4, 1.9, -17.8], [-3.8, 1.85, -18.6], k), [-.3, 1.9, -22.8], F2(50, 62), t, .004, F2(.05, 0), F2(-.1, -.18));
    keyOn(NEI[1], 1.2, 0xffb070, 1.6, .2, -.2); keyOn(NEI[3], 1.0, 0xffb070, 1.6, .2, .2, PL[1]);
  },
  viewfinder(u, d, t) {
    valley("night"); flares(12 + u, { rate: .15 });
    frame([0, 19, -24], [FLC[0], 98, FLC[1]], F2(7 - u * .5, 11 - u * .6), t, .03, 0, 0); camMask(PORT ? "vf9" : "vf16");
  },
  blink(u, d, t) {
    valley("night"); flares(20, { rate: 0, y0: (i) => flY0(i) - Math.max(0, u - .6 - i * .38) * 9 });
    frame([0, 19, -24], [FLC[0], 88, FLC[1]], F2(9, 14), t, .003, 0, F2(.25, -.05));
  },
  tv(u, d, t) {
    use(LIV); look("room"); GY = () => 0; const A = NEI[2], B = NEI[4];
    [A, B].forEach((F) => showB(F, true)); sitS(A, 200 + 1.3, -3000 + 1.0, -2.1, .9, { hp: .05 }); sitS(B, 200 + 2.6, -3000 + 1.8, -2.1, .9, { hp: .05, a: [[.9, .1], [.5, .06]] });
    faceB(A, { e: "wide", b: "up", m: "o" }); faceB(B, { e: "wide", b: "worry", m: "O" });
    TVSCR.material = TVM; TVM.emissiveIntensity = 1.3 + .15 * Math.sin(u * 9);
    pl(PL[0], 200 - 2.6, 2.0, -3000 - 1.6, 3.5, 0xa8c0ff, 9); pl(PL[1], 200 + 4.4, 1.2, -3000 - 3.2, 1.6, 0xffc070, 7);
    const k = sm(clamp(u / d)); if (!PORT) frame(mix3([200 - 2.2, 1.8, -3000 + 4.4], [200 - 1.8, 1.75, -3000 + 3.9], k), [200 + .3, 1.4, -3000 - .2], 62, t, .002, 0, -.05);
    else frame(mix3([200 - 2.4, 1.6, -3000 - 1.0], [200 - 2.1, 1.6, -3000 - .7], k), [200 + 1.9, 1.5, -3000 + 1.4], 56, t, .002, 0, -.12);
  },
  conflate(u, d, t) {
    valley("night"); use(VG); flares(30 + u, { rate: .15 }); vSky(-40 + u * 5, 150, 2.6, { solid: 0, halo: 1.1, glow: .8, off: [-180, 60] });
    const k = sm(clamp(u / d)); frame(mix3([30, 30, -40], [22, 32, -32], k), [-300, 80, 260], F2(50, 64), t, .002, 0, F2(-.05, .0));
  },

  // ---- the flares: the jets, the range, the parachutes, the sight line over the Sierra Estrella
  jets(u, d, t) {
    look("dusk"); use(DESERT); sunGlow([-.85, .1, .3], 0xff9050, 1.3); GY = () => 0; SHADOW_EXT = 40;
    const base = [-900 + u * 22, 110, -600];
    JETS.forEach((J, i) => { J.visible = true; J.position.set(base[0] - [0, 14, 14, 28][i], base[1] + [0, 2, -2, 0][i], base[2] + [0, -12, 12, 0][i]); J.rotation.set(0, Math.PI / 2, Math.sin(u * .5 + i) * .03); J.scale.setScalar(1);
      J.userData.nav.forEach((n, k) => orbK(n, .7, 1)); J.userData.land.visible = false; });
    const k = sm(clamp(u / d)); const c = [base[0] - 12, base[1], base[2]]; frame([c[0] + lerp(10, 30, k), c[1] + 6, c[2] + lerp(48, 38, k)], c, F2(40, 52), t, .006, F2(-.2, 0), F2(-.02, -.12));
  },
  flare_drop(u, d, t) {
    look("range"); use(DESERT); valleyStars(); GY = () => 0; const ax = ESTA, c0 = [FLC[0] - ax[0] * 110, 122, FLC[1] - ax[1] * 110];
    const J = JETS[0]; J.visible = true; const jp = [c0[0] + ax[0] * u * 26, 122, c0[2] + ax[1] * u * 26]; J.position.set(...jp); J.rotation.set(0, Math.atan2(ax[0], ax[1]), 0); J.userData.nav.forEach((n) => orbK(n, 1, 1)); J.userData.land.visible = false;
    flares(0, { chute: true, y0: (i) => 119 - Math.max(0, u - (i + .5) * .9) * .6 });
    FLARES.forEach((g, i) => { const ti = u - (i + .5) * .9; g.visible = ti > 0; if (ti > 0) { const f = i - (FLN - 1) / 2; g.position.x = c0[0] + ax[0] * ((i + .5) * .9 * 26) ; g.position.z = c0[2] + ax[1] * ((i + .5) * .9 * 26); orbK(g.userData.o, clamp(ti / .4)); } });
    const k = sm(clamp(u / d)); frame(mix3([FLC[0] - 210, 60, FLC[1] + 40], [FLC[0] - 190, 66, FLC[1] + 20], k), [FLC[0] - 20, 110, FLC[1] - 20], F2(46, 60), t, .003, 0, F2(-.05, .02));
  },
  flare_cu(u, d, t) {
    look("range"); use(DESERT); valleyStars(); GY = () => 0;
    flares(0, { chute: true, y0: (i) => 110 - u * .55 - Math.abs(i - 3.5) * 1.5, gap: 9 }); FLARES.forEach((g, i) => (g.visible = i >= 2 && i <= 5));
    const g = FLARES[3]; const p = g.position.toArray(); const k = sm(clamp(u / d));
    frame([p[0] - 14 + k * 2, p[1] + 1 - u * .5, p[2] + 14 - k * 2], [p[0], p[1] + 2.5, p[2]], F2(42, 54), t, .003, F2(-.3, 0), F2(0, -.05));
  },
  sightline(u, d, t) { sightView(u, d, t, 0); },
  sight_blink(u, d, t) { sightView(u, d, t, 1); },
  pilot(u, d, t) {
    use(RAMP, DESERT); look("day"); GY = () => 0; SHADOW_EXT = 20; RJET.visible = true; RJET.position.set(0, 2.3, 0); RJET.rotation.set(0, -.6, 0); RJET.scale.setScalar(1.4); RJET.userData.nav.forEach((n) => orbK(n, .4, 1));
    const P = PILOT, R = REP[1]; showB(P, true); showB(R, true); R.pad.visible = true;
    standB(P, 2500 + 5.4, 7.6, face(5.4, 7.6, 7.4, 9.4), t, { a: [[.35, .1], [.2, .1]] }); faceB(P, { e: "open", m: "smile", talk: u > 1 && u < 5 });
    standB(R, 2500 + 7.4, 9.4, face(7.4, 9.4, 5.4, 7.6), t, { a: [[.3, .1], [.95, .1]], hp: .08 }); faceB(R, { e: "open", m: "smile" });
    const f = at(P); const k = sm(clamp(u / d)); frame(mix3([f[0] - 1.6, f[1] - .2, f[2] + 6.4], [f[0] - 1.2, f[1] - .2, f[2] + 5.4], k), f, F2(40, 52), t, .002, F2(-.18, 0), F2(.0, -.15));
  },
  v_question(u, d, t) {
    valley("night"); use(VG); const sd = -300 + u * 9; vSky(sd, 120, 2.6, { solid: 0, halo: 1.1 });
    const c = vAt(sd, 120); frame([60, 8, -60 + u * .5], c, F2(44, 56), t, .002, F2(-.1, 0), F2(.3, -.12));
  },

  // ---- the telescope: Mitch Stanley; the eyepiece; planes in formation
  stanley(u, d, t) {
    valley("eve", { lights: .8 }); use(VG, STAN); const sd = -20 + u * 4; vSky(sd, 60, 2.2, { solid: 0, halo: 1.0, off: [470, -150] });
    const c = vC(sd, 60, 2.2, [470, -150]); const tube = SCOPE.userData.tube; SCOPE.rotation.y = face(470, -120, c[0], c[2]) + Math.PI; tube.rotation.x = -lerp(.55, .7, clamp(u / d));
    const F = MITCH; showB(F, true); standB(F, 471.6, -118.6, .35, t, { hp: -.75, hy: -.25, a: [[.3, .1], [1.0, .3]] }); faceB(F, { e: u > 4 ? "wide" : "open", b: "up", m: u > 4 ? "o" : "smile" });
    const f = at(F); frame([f[0] + .8, f[1] - .6, f[2] + 3.4], [f[0] - .4, f[1] + .9, f[2] - 1], F2(62, 72), t, .002, F2(-.3, 0), F2(-.3, -.35)); keyOn(F, 1.2, 0xb0c0ff, 1.6, .3, .3);
  },
  eyepiece(u, d, t) {
    valley("night", { lights: 0 }); use(VG); const sd = 0 + u * 7; vSky(sd, 300, 1.2, { solid: 0, planes: clamp((u - 1.2) / 2.5), halo: .3, glow: .7 }); hemi.groundColor.set(0xa89480); hemi.intensity = 1.3;
    const c = vC(sd, 300, 1.2); setCam([c[0] + 18, 262, c[2] + 46], c, F2(40, 60), t, .02); camMask(PORT ? "eye9" : "eye16");
  },
  formation(u, d, t) {
    valley("night"); use(VG); const sd = -200 + u * 14; vSky(sd, 220, 1.3, { solid: 0, planes: 1, halo: .35, glow: .8 }); hemi.groundColor.set(0xa89480); hemi.intensity = 1.2;
    const c = vC(sd, 220, 1.3); const k = sm(clamp(u / d)); frame([c[0] + lerp(72, 60, k), c[1] + 12, c[2] - lerp(30, 8, k)], c, F2(42, 58), t, .006, F2(.05, 0), F2(.05, .0));
  },
  formation_ground(u, d, t) {
    valley("night"); use(VG); const sd = -160 + u * 9; vSky(sd, 120, 1.3, { solid: 0, planes: .35 * bump(u, 2.4, 6.0, 1), halo: .8 });
    const F = NEI[7], G = NEI[3]; lookUp(F, -3, -21.5, vAt(sd)[0], vAt(sd)[2], t, { hp: -.8 }); lookUp(G, -1.6, -22.4, vAt(sd)[0], vAt(sd)[2], t + 1, { hp: -.8, f: { e: "wide", b: "up", m: "O" } });
    const c = vC(sd, 120, 1.3); frame([-1.2, 2.2, -13.6], c, F2(72, 78), t, .002, 0, F2(.3, .25));
  },
  witness(u, d, t) {
    valley("night"); use(VG); skyU.uStars.value = 1.3; vSky(56 + u * 3, 40, 1.6, { solid: .95 });
    const sp = sm(clamp((u - 2) / 1.5)) * (1 - sm(clamp((u - 7.5) / 1)));
    standB(TIM, 1.4, 5.0, face(1.4, 5.0, -2, 1), t, { a: [[lerp(.1, 1.5, sp), lerp(.06, 1.2, sp)], [lerp(.1, 1.5, sp), lerp(.06, 1.2, sp)]], hp: -.15 }); showB(TIM, true); faceB(TIM, { e: "open", b: "worry", m: "flat", talk: true });
    lookUp(BOB, 3.0, 5.6, 0, -20, t, { hp: -.6, f: { e: "wide", b: "up", m: "o" } });
    const f = at(TIM); frame([f[0] - 2.0, f[1] - .5, f[2] - 3.0], [f[0] + .3, f[1] + .9, f[2] + 1], F2(64, 72), t, .002, F2(-.1, 0), F2(-.3, -.3)); homeLight(TIM, 1.6); keyOn(BOB, 1, 0xffc890, 1.4, .2, -.3, PL[1]);
  },

  // ---- the governor: the council; the press conference; 2007
  council(u, d, t) {
    use(COUN); look("council"); GY = () => 0; const F = BARW, X = 600, Z = -3000; showB(F, true);
    standB(F, X, Z + 2.1, Math.PI, t, { a: [[.5 + .2 * Math.sin(t * 2), .12], [.3, .1]], hp: -.08 }); faceB(F, { e: "open", b: "n", m: "smile", talk: true });
    COUNM.forEach((M, i) => { showB(M, true); sitS(M, X - 3 + i * 6, Z - 4.6, 0, 1.2, { hp: .05 }); faceB(M, { e: "open", m: "flat" }); });
    const f = at(F); const k = sm(clamp(u / d)); frame(mix3([f[0] + 2.4, f[1] - .3, f[2] - 4.2], [f[0] + 1.9, f[1] - .2, f[2] - 3.5], k), f, F2(42, 54), t, .002, F2(-.3, 0), F2(-.1, -.15)); keyOn(F, 1.4, 0xfff0dc, 1.8, .3, .2);
  },
  press(u, d, t) { pressRoom(u, d, t, 0); },
  alien(u, d, t) { pressRoom(u, d, t, 1); },
  press_laugh(u, d, t) { pressRoom(u + 4, d, t, 2); },
  witness_tv(u, d, t) {
    use(LIV); look("room"); GY = () => 0; [TIM, BOB].forEach((F) => showB(F, true));
    sitS(TIM, 200 + 1.3, -3000 + 1.0, -2.1, .9, { hp: .05, a: [[.55, .1], [.4, .06]] }); sitS(BOB, 200 + 2.6, -3000 + 1.8, -2.1, .9, { hp: .1 });
    faceB(TIM, { e: "open", b: "worry", m: "flat" }); faceB(BOB, { e: "open", b: "worry", m: "wavy" });
    TVSCR.material = TVP; TVP.emissiveIntensity = 1.3;
    pl(PL[0], 200 - 2.6, 2.0, -3000 - 1.6, 3.5, 0xa8c0ff, 9); pl(PL[1], 200 + 4.4, 1.2, -3000 - 3.2, 1.6, 0xffc070, 7);
    const f = at(TIM); const k = sm(clamp(u / d)); frame(mix3([f[0] - 2.6, f[1] - .2, f[2] - 1.0], [f[0] - 2.1, f[1] - .2, f[2] - .7], k), [f[0] + .6, f[1] - .2, f[2] + .3], F2(46, 58), t, .002, F2(.12, 0), F2(-.05, -.15));
  },
  sym2007(u, d, t) { studio(u, d, t, 0); },
  sym_memory(u, d, t) {
    valley("night"); use(VG); skyU.uStars.value = 1.2; const sd = 46 + u * 1.5; vSky(sd, 40, 2.2, { solid: .92, halo: .9, off: [-42, -7] });
    const F = SYM; showB(F, true); lookUp(F, -42, -19, -42, -60, t, { hp: -.85, f: { e: "wide", b: "up", m: "o" } });
    const f = at(F); frame([f[0] + .8, f[1] - .7, f[2] - 3.2], [f[0], f[1] + .1, f[2]], F2(64, 72), t, .002, F2(-.35, 0), F2(-.12, -.2)); keyOn(F, 1.4, 0xfff0d0, 1.6, .5, 0);
  },
  sym_quiet(u, d, t) { studio(u, d, t, 1); },

  // ---- today; the theories; the question
  today(u, d, t) {
    valley("today", { shadow: 200 }); const k = sm(clamp(u / d));
    setCam(mix3([-200, 50, -60], [-220, 56, -20], k), [ESTC[0] + 80, 20, ESTC[1] - 40], F2(46, 60), t, .002);
  },
  theories(u, d, t) {
    valley("night"); use(VG); const sd = -60 + u * 5; const m1 = .72, m2 = 2.23, m3 = 5.25;
    const pl1 = clamp((u - m1) / .5) * (1 - clamp((u - m2) / .5)), so = clamp((u - m2) / .5) * (1 - clamp((u - m3) / .5));
    vSky(sd, 70, 1.8, { solid: so * .95, planes: pl1, halo: 1 - pl1 * .5, glow: 1 + .3 * clamp((u - m3) / .5) });
    const c = vC(sd, 70, 1.8); frame([F2(30, 14), 6, 30], c, F2(60, 66), t, .002, F2(-.55, 0), F2(.0, -.35));
  },
  end(u, d, t) {
    valley("night"); use(VG); flares(30 + u, { rate: .15 }); vSky(-300 + u * 7, 130, 2.6, { solid: 0, halo: 1.0 }); const k = sm(clamp(u / d));
    setCam(mix3([14, 6, 24], [18, 12, 34], k), [-40, 46, -60], F2(52, 64), t, .002);
    [TIM, BOB].forEach((F) => showB(F, true)); lookUp(TIM, 1.0, 5.4, -40, -120, t, { hp: -.5 }); lookUp(BOB, 2.4, 6.0, -40, -120, t + 1, { hp: -.5, f: { e: "open", b: "up", m: "o" } });
  },
  thumb(u, d, t) {
    valley("night"); use(VG); skyU.uStars.value = 1.3; vcraft([4, 34, 34], Math.PI + .15, .8, { solid: .85, halo: 1.0 });
    lookUp(TIM, 1.0, 5.4, 1.0, -20, 3, { hp: -.85, f: { e: "wide", b: "up", m: "O", noBlink: true } }); faceB(TIM, { e: "wide", b: "up", m: "O", noBlink: true });
    const f = at(TIM); frame([f[0] + .5, f[1] - .7, f[2] - 2.8], [f[0], f[1] + .1, f[2]], 62, 3, 0, -.5, -.18); homeLight(TIM, 2.4);
  },
};
const TVM = lateE("tvorbs", 1.3), TVP = lateE("tvpress", 1.3);
function valleyStars() { skyU.uStars.value = 1; sunGlow([.6, .04, -.6], 0xff9a60, .25); }
function sightView(u, d, t, sink) {          // the line of sight from Phoenix, over the Sierra Estrella, to the flares
  valley("range", { lights: 1 }); const ys = PORT ? 1 : 3; DESERT.scale.y = ys; const eye = [-20, 2.5, 20];
  flares(0, { y0: (i) => (flY0(i) - (sink ? Math.max(0, u - .8 - i * .5) * 12 : u * .3)) * ys, scale: PORT ? 1 : 2.2, halo: PORT ? 1 : 1.6, rate: 0 });
  const top = FLARES[4].position.toArray(); const ridgeTop = [ESTC[0], 66 * ys, ESTC[1]];
  if (!PORT) { EYEM.visible = true; EYEM.position.set(...eye); sightLine(eye, top, clamp((u - .3) / 1.6), 3.2, top[1] < ridgeTop[1] * (806 / 608) ? 0xff5040 : 0xffe080);
    const mid = [(eye[0] + FLC[0]) / 2, 40, (eye[2] + FLC[1]) / 2]; setCam([mid[0] + 600, 180, mid[2] + 600], [mid[0] - 100, 180, mid[2] + 100], 54, t, .001); }
  else { const F = NEI[0]; showB(F, true); F.cc.visible = true; standB(F, -1.5, -22, face(-1.5, -22, FLC[0], FLC[1]), t, holdCam({ hp: -.06 })); faceB(F, { e: "wide", b: "up", m: "o" });
    const f = at(F); frame([f[0] + 2.0, f[1] + .3, f[2] - 2.0], [FLC[0], 90, FLC[1]], 26, t, .003, 0, -.08); keyOn(F, 1.0, 0xffb070, 1.4, .2, -.3); }
}
function pressRoom(u, d, t, beat) {          // 0: the governor at the podium; 1: the aide walks in as an alien; 2: the reporters laugh
  use(PRESS); look("press"); GY = () => 0; const X = 400, Z = -3000;
  showB(SYM, true); standB(SYM, X, Z - 4.6, 0, t, { y: .5, a: [[.6, .1], [.6, .1]], hp: .04 }); faceB(SYM, { e: "open", m: beat ? "grin" : "smile", talk: beat === 0 });
  REP.forEach((F, i) => { const r = Math.floor(i / 3), c = i % 3; showB(F, true); sitS(F, X - 4 + c * 4 + (r ? 2 : 0), Z + .5 + r * 2, Math.PI, .7, { hp: -.08, a: F.camf ? [[1.3, .1], [1.4, .05]] : [[.5, .06], [.9, .1]] });
    if (F.camf) F.camf.visible = true; if (F.pad) F.pad.visible = true; faceB(F, beat === 2 || (beat === 1 && u > 2.4) ? { e: "happy", m: "grin" } : { e: "open", m: "smile" }); });
  if (beat >= 1) { const A = AIDE; showB(A, true); const k = clamp(u / 2.4); walkTo(A, [[X + 6, Z - 5.5], [X + 2.2, Z - 4.8]], k, t); if (k >= 1) standB(A, X + 2.2, Z - 4.8, .15, t, { a: [[.2, .9], [.2, .9]] }); faceB(A, { e: "happy", m: "smile" }); }
  const fl = (i, a) => bump((u * 1.7 + i * .37) % 1, a, a + .06, .02); pl(PL[0], X - 3, 2.4, Z + 1, 14 * fl(0, .3), 0xffffff, 12); pl(PL[1], X + 3, 2.4, Z + 2.5, 14 * fl(1, .6), 0xffffff, 12);
  grade.uniforms.uFlash.value = .15 * (fl(0, .3) + fl(1, .6));
  if (beat === 0) { const f = at(SYM); const k = sm(clamp(u / d)); frame(mix3([X + 3.0, 2.4, Z + 3.0], [X + 2.4, 2.4, Z + 1.6], k), f, F2(40, 52), t, .002, F2(-.25, 0), F2(-.05, -.18)); keyOn(SYM, 1.2); }
  else if (beat === 1) { const k = sm(clamp(u / d)); frame(mix3([X + 1, 2.6, Z + 3.2], [X + 1.2, 2.6, Z + 2.6], k), [X + 1.2, 2.6, Z - 4.7], F2(44, 60), t, .002, 0, F2(.05, -.12)); keyOn(AIDE, 1.0, 0xfff0dc, 1.6, .3, 0, PL[2]); }
  else { const k = sm(clamp(u / 1.3)); frame([X - 1.5, 2.2, Z - 2.8], [X - 1.0, 1.7, Z + 1.0], F2(48, 62), t, .006, 0, F2(.0, -.1)); }
}
function studio(u, d, t, beat) {             // 2007: the former governor, interviewed
  use(STU); look("studio"); GY = () => 0; const X = 800, Z = -3000; const S = SYM7, I = INTV; showB(S, true); showB(I, true);
  sitS(S, X - 1.6, Z + .1, .7, 1.0, { a: [[.55 + .15 * Math.sin(t * 1.6), .14], [.5, .08]], hp: .02 }); faceB(S, { e: "open", b: beat ? "worry" : "n", m: beat ? "flat" : "smile", talk: true });
  sitS(I, X + 1.6, Z + .1, -.7, 1.0, { a: [[.6, .08], [.6, .08]] }); faceB(I, { e: "open", m: "smile" });
  pl(PL[0], X - 4.2 + 1, 3.0, Z + 2.2, 6, 0xfff0e0, 10); pl(PL[1], X + 3, 3.5, Z - 3, 2.2, 0x8aa0ff, 9);
  const f = at(S); const k = sm(clamp(u / d));
  if (!beat) frame(mix3([f[0] + 2.6, f[1] + .1, f[2] + 4.0], [f[0] + 2.2, f[1] + .05, f[2] + 3.2], k), f, F2(40, 50), t, .002, F2(-.25, 0), F2(-.08, -.15));
  else frame(mix3([f[0] + 1.2, f[1] - .05, f[2] + 2.4], [f[0] + 1.0, f[1] - .05, f[2] + 2.0], k), f, F2(36, 46), t, .002, F2(-.2, 0), F2(-.05, -.12));
  keyOn(S, 1.4, 0xfff0dc, 1.6, .3, .3);
}
function deskLight(x, z, k = 1) { look("desk"); lamp.position.set(x + 2.5, 9, z + 3); lamp.target.position.set(x, 0, z); lamp.color.set(0xffd8a8); lamp.angle = .55; lamp.penumbra = .7; lamp.distance = 30; lamp.decay = 1; lamp.intensity = 34 * k; }
