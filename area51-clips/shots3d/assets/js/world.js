// Area 51 shorts: the desert world and its props. One world, several sets:
//   highway (z = HWY_Z, along x), dirt road (x = 0) down to the gate (z = GATE_Z), the base on the dry lake bed (z about -330).
import * as THREE from "three";
import { Geo, litMat, canvasTex, rng, lerp, clamp, sstep, hD, playaK, vn, fbmJ, HWY_Z, GATE_Z, PLAYA, mul, mix3, glowDisc } from "./engine.js";

const SAND = [.64, .51, .36], SAND2 = [.55, .42, .3], PLAYAC = [.74, .7, .61], ROCK = [.54, .38, .29], ROCK2 = [.38, .28, .25];
const FONT = '800 {s}px "Barlow Condensed"';
const font = (ctx, s) => { ctx.font = FONT.replace("{s}", s); };

// ---------------------------------------------------------------- terrain (uniform grid; gy() reads the same grid, so props sit on the mesh)
const TN = 300, TS = 3200, TC = TS / TN, TR = TN + 1;
const TH = new Float32Array(TR * TR);
for (let j = 0; j < TR; j++) for (let i = 0; i < TR; i++) TH[j * TR + i] = hD(-TS / 2 + i * TC, -TS / 2 + j * TC);
export function gy(x, z) {
  const fx = clamp((x + TS / 2) / TC, 0, TN - 1e-4), fz = clamp((z + TS / 2) / TC, 0, TN - 1e-4), i = Math.floor(fx), j = Math.floor(fz), u = fx - i, v = fz - j;
  const a = TH[j * TR + i], b = TH[j * TR + i + 1], c = TH[(j + 1) * TR + i + 1], d = TH[(j + 1) * TR + i];
  return u > v ? a + (b - a) * u + (c - b) * v : a + (c - d) * u + (d - a) * v;
}
function tcol(x, z, h) {
  const n = fbmJ(x * .011 + 5, z * .011 + 2, 3);
  let c = mix3(SAND, SAND2, sstep(.36, .66, n));
  const strata = .5 + .5 * Math.sin(h * .12 + vn(x * .004, z * .004) * 5);
  c = mix3(c, mix3(ROCK, ROCK2, strata), sstep(16, 70, h));
  c = mix3(c, [.86, .8, .72], sstep(220, 330, h) * .45);
  return mix3(c, PLAYAC, sstep(.12, .7, playaK(x, z)));
}
export function buildTerrain() {
  const nV = TN * TN * 6, P = new Float32Array(nV * 3), Nn = new Float32Array(nV * 3), C = new Float32Array(nV * 3), Wd = new Float32Array(nV * 4), M = new Float32Array(nV * 2), UV = new Float32Array(nV * 2);
  const col = new Float32Array(TR * TR * 3), nrm = new Float32Array(TR * TR * 3);
  for (let j = 0; j < TR; j++) for (let i = 0; i < TR; i++) {
    const x = -TS / 2 + i * TC, z = -TS / 2 + j * TC, k = j * TR + i, c = tcol(x, z, TH[k]); col.set(c, k * 3);
    const hx = TH[j * TR + Math.min(i + 1, TN)] - TH[j * TR + Math.max(i - 1, 0)], hz = TH[Math.min(j + 1, TN) * TR + i] - TH[Math.max(j - 1, 0) * TR + i];
    const l = Math.hypot(hx, 2 * TC, hz); nrm.set([-hx / l, 2 * TC / l, -hz / l], k * 3);
  }
  let o = 0;
  const put = (i, j, fn, mat) => { const k = j * TR + i; P[o * 3] = -TS / 2 + i * TC; P[o * 3 + 1] = TH[k]; P[o * 3 + 2] = -TS / 2 + j * TC;
    if (fn) { Nn[o * 3] = fn[0]; Nn[o * 3 + 1] = fn[1]; Nn[o * 3 + 2] = fn[2]; } else { Nn[o * 3] = nrm[k * 3]; Nn[o * 3 + 1] = nrm[k * 3 + 1]; Nn[o * 3 + 2] = nrm[k * 3 + 2]; }
    C[o * 3] = col[k * 3]; C[o * 3 + 1] = col[k * 3 + 1]; C[o * 3 + 2] = col[k * 3 + 2]; M[o * 2] = mat; M[o * 2 + 1] = 0; o++; };
  const face = (a, b, c) => { const ax = (b[0] - a[0]) * TC, ay = TH[b[1] * TR + b[0]] - TH[a[1] * TR + a[0]], az = (b[1] - a[1]) * TC, bx = (c[0] - a[0]) * TC, by = TH[c[1] * TR + c[0]] - TH[a[1] * TR + a[0]], bz = (c[1] - a[1]) * TC;
    let nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx; if (ny < 0) { nx = -nx; ny = -ny; nz = -nz; } const l = Math.hypot(nx, ny, nz); return [nx / l, ny / l, nz / l]; };
  for (let j = 0; j < TN; j++) for (let i = 0; i < TN; i++) {
    const x = -TS / 2 + (i + .5) * TC, z = -TS / 2 + (j + .5) * TC, hm = Math.max(TH[j * TR + i], TH[j * TR + i + 1], TH[(j + 1) * TR + i], TH[(j + 1) * TR + i + 1]);
    const mat = playaK(x, z) > .45 ? -2 : -1, rocky = hm > 26;
    const t1 = [[i, j], [i + 1, j + 1], [i + 1, j]], t2 = [[i, j], [i, j + 1], [i + 1, j + 1]];
    for (const t of [t1, t2]) { const fn = rocky ? face(t[0], t[1], t[2]) : null; for (const v of t) put(v[0], v[1], fn, mat); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.BufferAttribute(Nn, 3)); g.setAttribute("aC", new THREE.BufferAttribute(C, 3));
  g.setAttribute("aW", new THREE.BufferAttribute(Wd, 4)); g.setAttribute("aM", new THREE.BufferAttribute(M, 2)); g.setAttribute("uv", new THREE.BufferAttribute(UV, 2));
  const m = new THREE.Mesh(g, litMat()); m.frustumCulled = false; return m;
}

// ---------------------------------------------------------------- roads
export function buildRoads() {
  const g = new Geo(), mk = new Geo(), AS = [.17, .17, .18], Y = [.86, .68, .14], WH = [.82, .82, .78];
  g.mat = [-3, .06]; mk.mat = [-3, .1];
  const strip = (G, x0, x1, z0, z1, y, c) => G.quad([x0, y, z1], [x1, y, z1], [x1, y, z0], [x0, y, z0], c);
  for (let x = -1500; x < 1500; x += 50) strip(g, x, x + 50, HWY_Z - 3.9, HWY_Z + 3.9, .05, AS);           // highway
  for (let x = -1500; x < 1500; x += 12) strip(mk, x, x + 4.2, HWY_Z - .09, HWY_Z + .09, .07, Y);
  for (const s of [-3.45, 3.45]) for (let x = -1500; x < 1500; x += 100) strip(mk, x, x + 100, HWY_Z + s - .07, HWY_Z + s + .07, .07, WH);
  const d = new Geo(), DC = [.69, .58, .43], DT = [.58, .48, .35]; d.mat = [-1, 0];                          // dirt road: highway down to the gate and on to the base
  for (let z = -300; z < HWY_Z - 3.9; z += 20) { const z1 = Math.min(z + 20, HWY_Z - 3.9); strip(d, -3.2, 3.2, z, z1, .03, DC); for (const s of [-1.2, 1.2]) strip(mk, s - .32, s + .32, z, z1, .05, DT); }
  mk.mat = [-1, 0];
  return [g.mesh(litMat({ offset: 1 })), d.mesh(litMat({ offset: 1 })), mk.mesh(litMat({ offset: 3 }))];
}

// ---------------------------------------------------------------- plants and rocks
const clearOf = (x, z) => playaK(x, z) < .04 && Math.abs(z - HWY_Z) > 7 && !(Math.abs(x) < 6 && z < HWY_Z && z > -330) && Math.hypot(x, z - GATE_Z) > 9 && !(Math.abs(x - 92) < 9 && Math.abs(z - 168) < 9);
export function buildPlants() {
  const g = new Geo(), R = rng(5);
  g.mat = [0, 0];
  for (let i = 0; i < 2300; i++) {                                           // sagebrush, denser round the sets
    let x, z; const k = R();
    if (k < .34) { x = lerp(-420, 420, R()); z = HWY_Z + (R() - .5) * 190; } else if (k < .62) { x = (R() - .5) * 260; z = lerp(60, HWY_Z, R()); } else { x = (R() - .5) * 1500; z = lerp(-250, 900, R()); }
    const y = gy(x, z); if (!clearOf(x, z) || y > 30) continue;
    const s = .5 + R() * .8, c = mix3([.36, .4, .28], [.5, .5, .34], R());
    g.ball([x, y + .22 * s, z], .6 * s, c, { seg: 5, rings: 3, sy: .62, col2: mul(c, .72) });
    if (R() < .6) g.ball([x + (R() - .5) * s, y + .16 * s, z + (R() - .5) * s], .42 * s, mul(c, .9), { seg: 5, rings: 3, sy: .6 });
  }
  for (let i = 0; i < 420; i++) {                                            // rocks
    const x = (R() - .5) * 1300, z = lerp(-200, 880, R()), y = gy(x, z); if (!clearOf(x, z)) continue;
    const s = .25 + R() * R() * 1.6; g.ball([x, y + .1 * s, z], s, mix3(ROCK, [.62, .5, .4], R()), { seg: 5, rings: 3, sy: .55 + R() * .3, col2: mul(ROCK2, .9) });
  }
  for (let i = 0; i < 95; i++) {                                             // joshua trees
    const k = R(); let x, z; if (k < .6) { x = lerp(-380, 380, R()); z = HWY_Z + (R() < .5 ? -1 : 1) * lerp(12, 110, R()); } else { x = (R() < .5 ? -1 : 1) * lerp(10, 150, R()); z = lerp(90, HWY_Z - 20, R()); }
    const y = gy(x, z); if (!clearOf(x, z)) continue;
    const hgt = 2.2 + R() * 2.2, TRK = [.34, .27, .2], LF = mix3([.36, .46, .24], [.46, .52, .28], R());
    g.cyl([x, y - .1, z], [x, y + hgt, z], .2, .15, 6, TRK);
    const nb = 2 + Math.floor(R() * 3);
    for (let b = 0; b < nb; b++) { const a = R() * 6.28, l = .9 + R() * 1.1, hb = y + hgt * (.55 + R() * .4), ex = x + Math.cos(a) * l * .8, ez = z + Math.sin(a) * l * .8, ey = hb + l * .9;
      g.cyl([x, hb, z], [ex, ey, ez], .13, .1, 5, TRK); spike(g, ex, ey, ez, LF, R); }
    spike(g, x, y + hgt + .1, z, LF, R);
  }
  return g.mesh(litMat());
}
function spike(g, x, y, z, c, R) { for (let i = 0; i < 9; i++) { const a = R() * 6.28, e = R() * 1.2 - .1, l = .55 + R() * .3, dx = Math.cos(a) * Math.cos(e), dy = Math.sin(e) + .35, dz = Math.sin(a) * Math.cos(e);
  g.cyl([x, y, z], [x + dx * l, y + dy * l, z + dz * l], .07, .005, 3, mul(c, .8), { col2: c }); } }

// ---------------------------------------------------------------- signs (canvas textures)
const texWarn = () => canvasTex(512, 384, (c, w, h) => {
  c.fillStyle = "#f4f1e8"; c.fillRect(0, 0, w, h); c.fillStyle = "#b3201c"; c.fillRect(0, 0, w, 112); c.strokeStyle = "#1a1a1a"; c.lineWidth = 8; c.strokeRect(4, 4, w - 8, h - 8);
  c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = "#fff"; font(c, 96); c.fillText("WARNING", w / 2, 60);
  c.fillStyle = "#151515"; font(c, 64); c.fillText("RESTRICTED AREA", w / 2, 168); font(c, 50); c.fillText("NO TRESPASSING", w / 2, 238); c.fillText("BEYOND THIS POINT", w / 2, 292);
  c.fillStyle = "#b3201c"; font(c, 40); c.fillText("PHOTOGRAPHY PROHIBITED", w / 2, 346);
});
const texStop = () => canvasTex(256, 256, (c, w, h) => {
  c.clearRect(0, 0, w, h); c.fillStyle = "#b5201d"; c.beginPath(); for (let i = 0; i < 8; i++) { const a = (i + .5) / 8 * Math.PI * 2; c[i ? "lineTo" : "moveTo"](w / 2 + Math.cos(a) * 124, h / 2 + Math.sin(a) * 124); } c.closePath(); c.fill();
  c.strokeStyle = "#f3f0ea"; c.lineWidth = 9; c.beginPath(); for (let i = 0; i < 8; i++) { const a = (i + .5) / 8 * Math.PI * 2; c[i ? "lineTo" : "moveTo"](w / 2 + Math.cos(a) * 110, h / 2 + Math.sin(a) * 110); } c.closePath(); c.stroke();
  c.fillStyle = "#f3f0ea"; c.textAlign = "center"; c.textBaseline = "middle"; font(c, 104); c.fillText("STOP", w / 2, h / 2 + 6);
});
const texHwy = () => canvasTex(768, 256, (c, w, h) => {
  c.fillStyle = "#0e6a43"; c.fillRect(0, 0, w, h); c.strokeStyle = "#f2f2ec"; c.lineWidth = 10; c.strokeRect(12, 12, w - 24, h - 24);
  c.fillStyle = "#f2f2ec"; c.textAlign = "center"; c.textBaseline = "middle"; font(c, 92); c.fillText("EXTRATERRESTRIAL", w / 2, 88); c.fillText("HIGHWAY", w / 2, 178);
});
const texFence = () => { const t = canvasTex(128, 128, (c, w, h) => { c.clearRect(0, 0, w, h); c.strokeStyle = "rgba(150,152,150,1)"; c.lineWidth = 5; for (let i = -1; i < 3; i++) { c.beginPath(); c.moveTo(i * 64, 0); c.lineTo(i * 64 + 128, 128); c.stroke(); c.beginPath(); c.moveTo(i * 64 + 128, 0); c.lineTo(i * 64, 128); c.stroke(); } }); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
// a flat textured panel facing +z (two sided)
function panel(tex, w, h, o = {}) { const g = new Geo(); g.mat = [o.emis || 0, o.gloss || .15]; g.quad([-w / 2, 0, 0], [w / 2, 0, 0], [w / 2, h, 0], [-w / 2, h, 0], [1, 1, 1], { uv: [[0, 0], [1, 0], [1, 1], [0, 1]] }); return g.mesh(litMat({ map: tex, cut: o.cut })); }
export function hwySign() {
  const grp = new THREE.Group(), g = new Geo(); g.mat = [0, .3];
  for (const s of [-1.9, 1.9]) g.cyl([s, 0, -.06], [s, 3.9, -.06], .07, .07, 6, [.5, .5, .48]);
  g.box(0, 3.1, -.03, 5.4, 1.8, .04, [.3, .32, .3]);
  const p = panel(texHwy(), 5.4, 1.8); p.position.set(0, 2.2, 0); grp.add(g.mesh(litMat()), p); return grp;
}

// ---------------------------------------------------------------- the gate: fence, barrier, signs, cameras, beacons
export function buildGate() {
  const grp = new THREE.Group(), g = new Geo(), Z = GATE_Z, STL = [.55, .56, .55], lights = [], noShadow = [];
  g.mat = [0, .3];
  const fz = (x) => Z + Math.sin(x * .011) * 5;
  for (let x = -300; x <= 300; x += 4) { if (Math.abs(x) < 6) continue; const y = gy(x, fz(x)); g.cyl([x, y - .2, fz(x)], [x, y + 3.0, fz(x)], .05, .05, 5, STL); g.cyl([x, y + 3.0, fz(x)], [x, y + 3.5, fz(x) + .4], .04, .04, 4, STL); }
  const mesh = new Geo(); mesh.mat = [0, .2];
  for (let x = -300; x < 300; x += 4) { if (x > -8 && x < 6) continue; const y0 = gy(x, fz(x)), y1 = gy(x + 4, fz(x + 4));
    mesh.quad([x, y0, fz(x)], [x + 4, y1, fz(x + 4)], [x + 4, y1 + 3, fz(x + 4)], [x, y0 + 3, fz(x)], [1, 1, 1], { uv: [[0, 0], [8, 0], [8, 6], [0, 6]] });
    g.cyl([x, y0 + 3, fz(x)], [x + 4, y1 + 3, fz(x + 4)], .03, .03, 4, STL);
    for (const k of [.15, .3, .45]) g.cyl([x, y0 + 3 + k * .9, fz(x) + k * .8], [x + 4, y1 + 3 + k * .9, fz(x + 4) + k * .8], .012, .012, 3, [.4, .4, .4]); }
  const fm = mesh.mesh(litMat({ map: texFence(), cut: true })); noShadow.push(fm);
  // gate posts, guard shack, barrier arm (separate so it can move), bollards
  for (const s of [-6, 6]) g.box(s, 1.9, Z, .5, 3.8, .5, [.78, .76, .7], { ao: .2 });
  g.box(-11.5, 1.5, Z + 1, 3.2, 3.0, 3.2, [.8, .78, .72], { ao: .25, top: [.5, .5, .48] }); g.box(-11.5, 3.08, Z + 1, 3.8, .16, 3.8, [.42, .42, .42]);
  g.mat = [1.4, .8]; g.box(-11.5, 1.9, Z + 2.62, 1.9, .9, .04, [.9, .8, .5]); g.box(-9.88, 1.9, Z + 1, .04, .9, 1.8, [.9, .8, .5]); g.mat = [0, .3];
  for (const s of [-4.6, -2.3, 2.3, 4.6]) { g.cyl([s, 0, Z + 7], [s, 1.05, Z + 7], .16, .16, 8, [.88, .52, .1], { cap: true }); lights.push([s, 1.22, Z + 7, 1]); g.mat = [1.2, .5]; g.ball([s, 1.14, Z + 7], .11, [.9, .12, .08], { seg: 6, rings: 4 }); g.mat = [0, .3]; }
  // camera masts and a floodlight mast
  for (const [x, z, hh] of [[8.5, Z + 2.5, 5.2], [-16, Z + 3, 6]]) { g.cyl([x, 0, z], [x, hh, z], .1, .07, 6, STL); g.box(x, hh - .1, z + .28, .22, .2, .46, [.86, .86, .84]); g.box(x + .32, hh - .55, z + .1, .2, .18, .4, [.86, .86, .84]); g.box(x, hh + .2, z, .5, .1, .32, [.2, .22, .26]); lights.push([x, hh - .1, z + .54, 0]); }
  const row = [];
  for (let i = 0; i < 12; i++) { const x = (i % 2 ? -1 : 1) * (20 + Math.floor(i / 2) * 15), z = fz(x) + 2.2, y = gy(x, z), hh = 5.4;
    g.cyl([x, y - .2, z], [x, y + hh, z], .09, .06, 6, STL); g.box(x, y + hh, z + .2, .24, .2, .56, [.88, .88, .86]); g.box(x, y + hh + .13, z + .24, .3, .03, .7, [.8, .8, .78]);
    g.mat = [0, 1]; g.cyl([x, y + hh, z + .48], [x, y + hh, z + .52], .08, .08, 10, [.03, .03, .04], { cap: true }); g.mat = [0, .3]; g.ball([x, y + hh - .7, z], .26, [.9, .9, .88], { seg: 8, rings: 4, to: .5 });
    row.push([x, y + hh, z + .56]); }
  g.cyl([14, 0, Z - 3], [14, 8.5, Z - 3], .13, .09, 6, STL); g.box(14, 8.6, Z - 3, 1.6, .3, .3, [.3, .3, .3]); g.mat = [2.2, .5]; g.box(14, 8.42, Z - 2.9, 1.4, .08, .2, [1, .95, .8]); g.mat = [0, .3];
  // warning signs and the stop sign
  for (const [x, z, ry] of [[4.1, Z + 6.2, -.14], [-3.9, Z + 7.4, .14]]) { g.cyl([x - 1, 0, z], [x - 1, 2.5, z], .05, .05, 5, STL); g.cyl([x + 1, 0, z], [x + 1, 2.5, z], .05, .05, 5, STL); const p = panel(texWarn(), 2.5, 1.85); p.position.set(x, .75, z + .06); p.rotation.y = ry; grp.add(p); }
  g.cyl([3.5, 0, Z + 12.5], [3.5, 2.3, Z + 12.5], .04, .04, 5, STL); const st = panel(texStop(), 1.1, 1.1, { cut: true }); st.position.set(3.5, 1.55, Z + 12.55); grp.add(st); noShadow.push(st);
  g.box(0, 4.0, Z, 12.5, .3, .4, [.78, .76, .7]); g.box(0, 4.55, Z, 2.6, .8, .5, [.12, .12, .13]);
  const lamps = [[-.8, 4.55, Z + .3, [1, .1, .06]], [0, 4.55, Z + .3, [1, .78, .1]], [.8, 4.55, Z + .3, [.15, 1, .3]]];
  for (const l of lamps) { g.mat = [0, 1]; g.cyl([l[0], l[1], l[2] - .04], [l[0], l[1], l[2]], .26, .26, 12, [.2, .2, .2], { cap: true, capCol: [.25, .25, .25] }); g.mat = [0, .3]; }
  const leafG = new Geo(), leafM = new Geo(); leafG.mat = [0, .3];
  for (const y of [.25, 1.7, 3.2]) leafG.box(0, y, 0, 11.6, .1, .1, STL); for (let x = -5.8; x <= 5.8; x += 1.93) leafG.box(x, 1.7, 0, .1, 3.0, .1, STL); leafG.box(-5.8, .12, 0, .3, .24, .3, [.1, .1, .1]); leafG.box(5.8, .12, 0, .3, .24, .3, [.1, .1, .1]);
  leafM.quad([-5.8, .25, 0], [5.8, .25, 0], [5.8, 3.2, 0], [-5.8, 3.2, 0], [1, 1, 1], { uv: [[0, 0], [22, 0], [22, 6], [0, 6]] });
  const leaf = new THREE.Group(), leafMesh = leafM.mesh(litMat({ map: texFence(), cut: true })); leaf.add(leafG.mesh(litMat()), leafMesh); leaf.position.set(12.2, 0, Z - .5); grp.add(leaf); noShadow.push(leafMesh);
  // barrier arm
  const arm = new Geo(); arm.mat = [0, .4]; arm.box(0, 0, 0, .4, 1.3, .4, [.8, .78, .7]); for (let i = 0; i < 10; i++) arm.box(.2 + i * 1.02 + .51, .95, 0, 1.02, .14, .1, i % 2 ? [.92, .92, .9] : [.78, .12, .1]);
  const armPost = new Geo(); armPost.mat = [0, .3]; armPost.box(-5.2, .65, Z + 3.2, .45, 1.3, .45, [.8, .78, .7], { ao: .2 });
  const armM = new Geo(); armM.mat = [0, .4]; for (let i = 0; i < 10; i++) armM.box(i * 1.02 + .51, 0, 0, 1.02, .14, .1, i % 2 ? [.92, .92, .9] : [.78, .12, .1]);
  const armMesh = armM.mesh(litMat()); armMesh.position.set(-5.2, 1.05, Z + 3.2);
  // the hill with the watching truck gets a mast with sensors too
  const hx = 92, hz = 168, hy = gy(hx, hz), mx = hx + 5, mz = hz + 2, my = hy + 6.4;
  g.cyl([mx, hy - .3, mz], [mx, hy + 6.9, mz], .1, .07, 8, STL); g.box(mx, my - .5, mz, .7, .08, .5, STL);
  g.box(mx, my, mz + .16, .26, .22, .62, [.88, .88, .86]); g.box(mx, my + .14, mz + .22, .32, .03, .78, [.8, .8, .78]);                      // camera housing and sunshield
  g.mat = [0, 1]; g.cyl([mx, my, mz + .47], [mx, my, mz + .53], .085, .085, 12, [.03, .03, .04], { cap: true, capCol: [.05, .07, .12] }); g.mat = [0, .3];
  g.box(mx - .42, my - .1, mz + .05, .2, .18, .4, [.88, .88, .86]); g.mat = [0, 1]; g.cyl([mx - .42, my - .1, mz + .25], [mx - .42, my - .1, mz + .28], .06, .06, 10, [.03, .03, .04], { cap: true }); g.mat = [0, .3];
  g.ball([mx + .45, my - .95, mz + .1], .34, [.9, .9, .88], { seg: 12, rings: 5, to: .5, smooth: true }); g.cyl([mx, my - .95, mz], [mx + .45, my - .95, mz + .1], .03, .03, 4, STL);
  g.at(mx, my - 2.2, mz - .12, 0, -.6, 0); g.mat = [0, .9]; g.box(0, 0, 0, 1.1, .04, .7, [.08, .1, .2]); g.mat = [0, .3]; g.pop();                    // solar panel
  for (const s of [-.2, .2]) g.cyl([mx + s, my + .1, mz - .1], [mx + s * 1.6, my + 1.5, mz - .1], .012, .008, 4, [.2, .2, .2]);                      // whip antennas
  lights.push([mx, my, mz + .56, 0]);
  grp.add(g.mesh(litMat()), fm, armPost.mesh(litMat()), armMesh);
  return { group: grp, arm: armMesh, leaf, lamps, row, lights, noShadow, hill: [hx, hy, hz], mast: [mx, my, mz] };
}

// ---------------------------------------------------------------- the base: hangars, tower, dishes, runway on the lake bed
export function buildBase() {
  const grp = new THREE.Group(), g = new Geo(), mk = new Geo(), lights = [], dishes = [], BZ = -330, MET = [.74, .74, .7], MET2 = [.6, .62, .62], CON = [.62, .6, .56];
  g.mat = [0, .25];
  const hangar = (x, z, w, d, h, c) => {
    g.box(x, h / 2, z, w, h, d, c, { ao: .22, noTop: true });
    const N = 9, secs = [z - d / 2, z + d / 2].map((zz) => Array.from({ length: N + 1 }, (_, i) => { const a = Math.PI * (1 - i / N); return [x + Math.cos(a) * w / 2, h + Math.sin(a) * w * .16, zz]; }));
    g.loft(secs, () => mul(c, .86));
    for (const zz of [z - d / 2, z + d / 2]) for (let i = 0; i < N; i++) g.tri([x, h, zz], secs[0][i].slice(0, 2).concat(zz), secs[0][i + 1].slice(0, 2).concat(zz), c);
    g.box(x, h * .42, z + d / 2 + .06, w * .78, h * .84, .1, mul(c, .62));                            // the door
    for (let k = 1; k < 6; k++) g.box(x - w * .39 + k * w * .13, h * .42, z + d / 2 + .12, .12, h * .84, .04, mul(c, .5));
    return [x, z + d / 2, w, h];
  };
  g.quad([-330, .04, BZ + 78], [330, .04, BZ + 78], [330, .04, BZ - 30], [-330, .04, BZ - 30], CON);       // apron
  const H = [hangar(-250, BZ, 70, 52, 20, MET), hangar(-165, BZ, 58, 46, 17, MET2), hangar(-80, BZ - 4, 90, 60, 26, MET), hangar(30, BZ, 64, 48, 18, [.7, .68, .62]), hangar(115, BZ, 64, 48, 18, MET2), hangar(215, BZ - 6, 104, 66, 30, MET)];
  const R = rng(9);
  for (let i = 0; i < 26; i++) { const x = lerp(-320, 330, R()), z = BZ - 60 - R() * 90, w = 10 + R() * 26, d = 8 + R() * 16, h = 4 + R() * 6; g.box(x, h / 2, z, w, h, d, mix3([.78, .76, .7], [.62, .6, .56], R()), { ao: .25, top: [.5, .5, .48] }); g.mat = [1.1, .6]; for (let k = -w / 2 + 1.5; k < w / 2 - 1.5; k += 3.2) if (R() < .7) g.box(x + k, h * .6, z + d / 2 + .03, 1.6, 1.1, .04, [.95, .8, .5]); g.mat = [0, .25]; }
  // control tower
  g.box(285, 13, BZ + 40, 6, 26, 6, [.78, .77, .72], { ao: .2 }); g.box(285, 27.4, BZ + 40, 10, .8, 10, [.4, .4, .4]); g.mat = [1.1, .9]; g.box(285, 29.6, BZ + 40, 8.6, 3.6, 8.6, [.5, .78, .82]); g.mat = [0, .25]; g.box(285, 31.7, BZ + 40, 10, .6, 10, [.4, .4, .4]);
  lights.push([285, 34, BZ + 40, 1]);
  // masts and tanks
  for (const [x, z, hh] of [[-300, BZ - 50, 46], [150, BZ - 120, 60], [330, BZ - 70, 38]]) { g.cyl([x, 0, z], [x, hh, z], .5, .15, 5, [.72, .3, .26], { col2: [.9, .9, .88] }); lights.push([x, hh + .6, z, 1]); }
  for (const [x, z] of [[-200, BZ - 80], [-188, BZ - 80], [-176, BZ - 80]]) g.cyl([x, 0, z], [x, 9, z], 5, 5, 12, [.86, .85, .82], { cap: true, capCol: [.7, .7, .68] });
  // runway and taxiways on the lake bed
  const RZ = BZ + 170, RW = [.2, .2, .21];
  g.mat = [-3, .05];
  g.quad([-500, .05, RZ + 23], [560, .05, RZ + 23], [560, .05, RZ - 23], [-500, .05, RZ - 23], RW);
  for (const x of [-300, 0, 280]) g.quad([x - 9, .05, RZ - 23], [x + 9, .05, RZ - 23], [x + 9, .05, BZ + 78], [x - 9, .05, BZ + 78], mul(RW, 1.15));
  mk.mat = [-3, .1];
  for (let x = -470; x < 530; x += 46) mk.quad([x, .08, RZ + .5], [x + 26, .08, RZ + .5], [x + 26, .08, RZ - .5], [x, .08, RZ - .5], [.86, .86, .82]);
  for (const s of [-1, 1]) { mk.quad([-500, .08, RZ + s * 21.5 + .4], [560, .08, RZ + s * 21.5 + .4], [560, .08, RZ + s * 21.5 - .4], [-500, .08, RZ + s * 21.5 - .4], [.86, .86, .82]);
    for (const x0 of [-492, 530]) for (let k = 0; k < 6; k++) mk.quad([x0, .08, RZ + s * (3 + k * 3.2) + 1], [x0 + 24, .08, RZ + s * (3 + k * 3.2) + 1], [x0 + 24, .08, RZ + s * (3 + k * 3.2) - 1], [x0, .08, RZ + s * (3 + k * 3.2) - 1], [.86, .86, .82]); }
  for (let x = -500; x <= 560; x += 66) for (const s of [-1, 1]) lights.push([x, .5, RZ + s * 25, 2]);
  for (const h of H) lights.push([h[0], h[3] + 1, h[1] + .5, 3]);
  // radar dishes (turning)
  for (const [x, z, r] of [[-120, BZ - 96, 7], [70, BZ - 86, 5]]) {
    g.mat = [0, .25]; g.cyl([x, 0, z], [x, r * 1.3, z], r * .22, r * .14, 8, [.8, .8, .78]);
    const d = new Geo(); d.mat = [0, .5]; d.ball([0, r * .9, 0], r, [.9, .9, .88], { seg: 16, rings: 5, from: .72, to: 1, col2: [.74, .76, .78] }); d.cyl([0, -.1 * r, 0], [0, r * .75, 0], .08, .08, 4, [.3, .3, .3]);
    const m = d.mesh(litMat()); m.position.set(x, r * 1.3 + r * .25, z); m.rotation.x = -1.0; const piv = new THREE.Group(); piv.position.set(0, 0, 0); m.userData.base = [x, r * 1.55, z]; grp.add(m); dishes.push(m);
  }
  // a dark delta-wing aircraft on the apron and a few vehicles
  const ac = new Geo(); ac.mat = [0, .7]; const K = [.08, .085, .1];
  ac.tri([14, 1.5, 0], [-9, 1.4, -9.5], [-9, 1.4, 9.5], K); ac.tri([14, 1.5, 0], [-9, 1.4, 9.5], [-9, 1.4, -9.5], K);
  ac.tube([[15.5, 1.5, 0], [10, 1.8, 0], [0, 2.1, 0], [-8, 1.9, 0], [-10.5, 1.7, 0]], (t) => .25 + 1.1 * Math.sin(Math.min(1, t * 1.25) * Math.PI) ** .7, 8, K);
  for (const s of [-1, 1]) { ac.tri([-5, 1.9, s * 2.2], [-9.5, 1.9, s * 2.2], [-10.5, 5.2, s * 3.4], K); ac.cyl([-1, 1.4, s * 3], [-1, .35, s * 3], .08, .08, 4, [.3, .3, .3]); } ac.cyl([9, 1.4, 0], [9, .35, 0], .08, .08, 4, [.3, .3, .3]);
  const acm = ac.mesh(litMat()); acm.position.set(-60, 0, BZ + 52); acm.rotation.y = -.5; grp.add(acm);
  grp.add(g.mesh(litMat({ offset: 1 })), mk.mesh(litMat({ offset: 3 })));
  return { group: grp, lights, dishes, hangars: H, BZ, RZ, aircraft: acm };
}

// ---------------------------------------------------------------- vehicles (forward = +x). wheels are separate so they can spin
export function vehicle(o = {}) {
  const grp = new THREE.Group(), g = new Geo(), col = o.col || [.84, .84, .82], GL = [.07, .09, .12], pickup = !!o.pickup;
  g.mat = [0, .55];
  g.box(0, .66, 0, 4.7, .6, 1.86, col, { ao: .28, bottom: true });
  g.box(0, .34, 0, 4.4, .14, 1.7, [.07, .07, .07]);
  const cx0 = pickup ? -.75 : -2.3, top = 1.74, sec = (x, yt, wt) => [[x, .96, -.91], [x, yt, -wt], [x, yt, wt], [x, .96, .91]];
  const secs = [sec(cx0, 1.0, .9), sec(cx0 + (pickup ? .12 : .34), top, .76), sec(.45, top - .02, .76), sec(1.2, .98, .88)];
  g.loft(secs, (i, k) => (k === 1 ? (i === 1 ? col : GL) : (i === 1 ? GL : col)));
  g.mat = [0, 1]; g.loft(secs, (i, k) => GL);
  g.mat = [0, .55];
  for (const s of [-1, 1]) for (const x of pickup ? [cx0 + .12, .45] : [cx0 + .34, -.72, .45]) g.quad([x - .07, .96, s * .915], [x + .07, .96, s * .915], [x + .07, top, s * .765], [x - .07, top, s * .765], col);
  for (const s of [-1, 1]) g.quad([cx0 + .1, 1.02, s * .912], [1.1, 1.02, s * .912], [1.1, .94, s * .925], [cx0 + .1, .94, s * .925], col);
  g.box(1.78, .99, 0, 1.14, .06, 1.8, col);                                                                // hood
  for (const [x, w2] of [[1.5, 1], [-1.45, 1]]) for (const s of [-1, 1]) g.box(x, .62, s * .935, 1.06, .5, .03, [.05, .05, .055]);   // wheel arches
  g.mat = [0, .55];
  if (pickup) { for (const s of [-1, 1]) g.box(-1.55, 1.1, s * .88, 1.6, .3, .08, col); g.box(-2.32, 1.1, 0, .08, .3, 1.84, col); g.box(-1.55, .98, 0, 1.6, .04, 1.7, mul(col, .5)); if (o.bar) { g.box(-.2, 1.84, 0, .12, .12, 1.3, [.1, .1, .1]); g.mat = [1.6, .5]; for (const s of [-.4, 0, .4]) g.box(-.14, 1.84, s, .06, .14, .26, [1, .95, .8]); g.mat = [0, .55]; } }
  else for (const s of [-1, 1]) g.box(-.8, 1.78, s * .6, 2.3, .05, .05, [.1, .1, .1]);
  g.mat = [2.4, .6]; for (const s of [-1, 1]) g.box(2.355, .78, s * .66, .04, .16, .34, [1, .96, .82]);
  g.mat = [1.6, .6]; for (const s of [-1, 1]) g.box(-2.355, .82, s * .7, .04, .14, .3, [.95, .1, .08]);
  g.mat = [0, .5]; g.box(2.36, .5, 0, .08, .2, 1.5, [.1, .1, .1]); g.box(-2.36, .5, 0, .08, .2, 1.5, [.1, .1, .1]);
  grp.add(g.mesh(litMat()));
  const w = new Geo(); w.mat = [0, .2]; w.cyl([0, 0, -.14], [0, 0, .14], .39, .39, 12, [.06, .06, .065], { cap: true, cap2: true, capCol: [.07, .07, .075] }); w.cyl([0, 0, -.15], [0, 0, .15], .2, .2, 8, [.55, .55, .56], { cap: true, cap2: true }); w.box(0, 0, 0, .68, .06, .31, [.3, .3, .3]);
  const wg = w.geometry(), wm = litMat(), wheels = [];
  for (const x of [1.5, -1.45]) for (const s of [-1, 1]) { const m = new THREE.Mesh(wg, wm); m.frustumCulled = false; m.position.set(x, .39, s * .86); grp.add(m); wheels.push(m); }
  grp.userData.wheels = wheels; grp.userData.spin = (dist) => wheels.forEach((m) => { m.rotation.z = -dist / .39; });
  return grp;
}

// ---------------------------------------------------------------- UFO
export function ufo() {
  const grp = new THREE.Group(), g = new Geo(), N = 30, HULL = [.6, .64, .7], DARK = [.24, .27, .33];
  const ring = (r, y) => Array.from({ length: N + 1 }, (_, i) => { const a = i / N * Math.PI * 2; return [r * Math.cos(a), y, r * Math.sin(a)]; });
  g.mat = [0, .95];
  const prof = [[.05, -1.05, 0], [2.3, -.95, 0], [5.3, -.42, 0], [7.5, -.04, 0], [7.5, .06, 1], [5.5, .46, 1], [3.1, .86, 1], [2.55, .9, 1]];
  g.loft(prof.map(([r, y]) => ring(r, y)), (i) => (prof[i][2] ? HULL : DARK));
  g.mat = [.35, 1]; g.loft([ring(7.52, -.04), ring(7.52, .06)], () => [.3, .9, .7]);
  g.mat = [.9, 1]; g.ball([0, .88, 0], 2.5, [.45, .95, .85], { seg: 18, rings: 6, to: .5, sy: .82, smooth: true, col2: [.2, .6, .62] });
  g.mat = [2.6, .4]; const lamps = [];
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.ball([Math.cos(a) * 5.7, -.4, Math.sin(a) * 5.7], .26, [.95, 1, .8], { seg: 6, rings: 4 }); lamps.push([Math.cos(a) * 5.7, -.5, Math.sin(a) * 5.7]); }
  g.mat = [3, .4]; g.cyl([0, -1.05, 0], [0, -1.3, 0], 1.5, 1.1, 14, [.5, 1, .8], { cap: true });
  grp.add(g.mesh(litMat())); grp.userData.lamps = lamps;
  return grp;
}

// ---------------------------------------------------------------- the grey alien (about 1.25 m; head and arms are separate so they can move)
export function alien(o = {}) {
  const grp = new THREE.Group(), SK = o.col || [.52, .62, .52], SK2 = mul(SK, .8), mat = litMat();
  const b = new Geo(); b.mat = [0, .35];
  b.tube([[0, .5, 0], [0, .62, 0], [0, .8, .01], [0, .95, 0], [0, 1.0, 0]], (t) => .1 + .06 * Math.sin(t * Math.PI) + (t < .3 ? .03 : 0), 10, SK2);
  for (const s of [-1, 1]) { b.tube([[s * .07, .52, 0], [s * .1, .3, .02], [s * .1, .05, 0]], (t) => .055 - .02 * t, 7, SK2); b.ball([s * .1, .03, .05], .07, SK2, { seg: 6, rings: 4, sy: .5, sz: 1.5, smooth: true }); }
  b.tube([[0, 1.0, 0], [0, 1.1, 0]], .045, 7, SK2);
  grp.add(b.mesh(mat));
  const h = new Geo(); h.mat = [0, .45];
  h.ball([0, .2, 0], .3, SK, { seg: 16, rings: 10, sy: 1.02, sz: 1.08, smooth: true, col2: mul(SK, .92) });
  h.ball([0, .02, .04], .2, SK, { seg: 14, rings: 8, sy: 1.25, smooth: true });
  h.mat = [0, 1];
  for (const s of [-1, 1]) { h.at(s * .125, .1, .215, s * .32, -.12, s * .5); h.ball([0, 0, 0], .1, [.02, .02, .03], { seg: 12, rings: 8, sy: 1.5, sz: .42, smooth: true }); h.pop(); }
  h.mat = [0, .3]; h.box(0, -.14, .2, .07, .012, .02, mul(SK2, .5));
  const head = h.mesh(mat); head.position.set(0, 1.12, 0); grp.add(head);
  const arms = [-1, 1].map((s) => { const a = new Geo(); a.mat = [0, .35]; a.tube([[0, 0, 0], [s * .06, -.22, .02], [s * .05, -.45, .1]], (t) => .04 - .012 * t, 6, SK2); a.ball([s * .05, -.49, .12], .05, SK, { seg: 6, rings: 4, smooth: true });
    for (let k = -1; k <= 1; k++) a.cyl([s * .05 + k * .025, -.5, .13], [s * .05 + k * .04, -.6, .17], .014, .008, 4, SK);
    const m = a.mesh(mat); m.position.set(s * .15, .96, 0); grp.add(m); return m; });
  grp.userData.head = head; grp.userData.arms = arms;
  return grp;
}

// ---------------------------------------------------------------- a phone (screen is a canvas texture that the shot can redraw)
export function phone(draw) {
  const grp = new THREE.Group(), g = new Geo(), W = 3.7, Hh = 7.8, D = .34;
  g.mat = [0, .9]; g.box(0, 0, 0, W, Hh, D, [.07, .075, .09], { bottom: true });
  g.box(W / 2 + .02, 1.2, 0, .05, .9, .14, [.2, .2, .22]);
  const cv = document.createElement("canvas"); cv.width = 540; cv.height = 1150; const ctx = cv.getContext("2d");
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.NoColorSpace; tex.anisotropy = 4;
  const s = new Geo(); s.mat = [.85, .9]; s.quad([-W / 2 + .14, -Hh / 2 + .14, D / 2 + .004], [W / 2 - .14, -Hh / 2 + .14, D / 2 + .004], [W / 2 - .14, Hh / 2 - .14, D / 2 + .004], [-W / 2 + .14, Hh / 2 - .14, D / 2 + .004], [1, 1, 1], { uv: [[0, 0], [1, 0], [1, 1], [0, 1]] });
  grp.add(g.mesh(litMat()), s.mesh(litMat({ map: tex })));
  grp.userData.redraw = (...a) => { draw(ctx, cv.width, cv.height, ...a); tex.needsUpdate = true; };
  grp.userData.font = font;
  return grp;
}
export { font, glowDisc, PLAYA };

// ---------------------------------------------------------------- the lone alien shop by the highway (a silver hut, a sign, a statue)
const texShop = () => canvasTex(768, 192, (c, w, h) => { c.fillStyle = "#101418"; c.fillRect(0, 0, w, h); c.strokeStyle = "#63ff8f"; c.lineWidth = 8; c.strokeRect(8, 8, w - 16, h - 16); c.fillStyle = "#63ff8f"; c.textAlign = "center"; c.textBaseline = "middle"; font(c, 124); c.fillText("ALIEN GIFT SHOP", w / 2, h / 2 + 8); });
export function shop() {
  const grp = new THREE.Group(), g = new Geo(), N = 12, L = 26, Rr = 7.6, C = [.7, .72, .75];
  g.mat = [0, .7];
  const arc = (z) => Array.from({ length: N + 1 }, (_, i) => { const a = Math.PI * (1 - i / N); return [Math.cos(a) * Rr, Math.sin(a) * Rr * .92, z]; });
  const secs = []; for (let z = -L; z <= 0; z += 1.3) secs.push(arc(z));
  g.loft(secs, (i) => (i % 2 ? C : mul(C, .86)));
  g.mat = [0, .3];
  for (let i = 0; i < N; i++) { const a = arc(0); g.tri([0, 0, 0], a[i], a[i + 1], [.8, .8, .78]); const b = arc(-L); g.tri([0, 0, -L], b[i + 1], b[i], [.7, .7, .68]); }
  g.box(0, 1.25, .06, 2.2, 2.5, .1, [.2, .24, .2]); g.mat = [1.2, .8]; for (const s of [-1, 1]) g.box(s * 3.6, 1.7, .06, 2.2, 1.3, .08, [.6, .9, .7]); g.mat = [0, .3];
  g.quad([-16, .04, 16], [16, .04, 16], [16, .04, -L - 4], [-16, .04, -L - 4], [.6, .56, .5]);
  const sg = panel(texShop(), 8.4, 2.1, { emis: .9 }); sg.position.set(0, 3.2, .12); grp.add(sg);
  g.cyl([9.5, 0, 9], [9.5, 7, 9], .12, .12, 6, [.4, .4, .4]); const s2 = panel(texShop(), 6, 1.5, { emis: .9 }); s2.position.set(9.5, 5.6, 9.1); grp.add(s2);
  g.box(-6.6, .5, 9, 2.6, 1, 2.6, [.5, .5, .5], { ao: .2 });
  const st = alien({ col: [.42, .7, .45] }); st.scale.setScalar(5.2); st.position.set(-6.6, 1, 9); st.rotation.y = .3; grp.add(st);
  grp.add(g.mesh(litMat({ offset: 1 }))); grp.userData.statue = st;
  return grp;
}
// ---------------------------------------------------------------- a souvenir shelf (indoor set: back wall, shelves, alien dolls, toy saucers, mugs)
export function shelf() {
  const grp = new THREE.Group(), g = new Geo(), WOOD = [.46, .32, .2], dolls = [], YS = [.85, 1.95, 3.05];
  g.mat = [0, .15]; g.box(0, 2.6, -.6, 9, 8, .2, [.1, .2, .22]);
  for (const y of YS) { g.box(0, y, 0, 3.0, .09, .95, WOOD, { ao: .1, bottom: true }); g.box(0, y - .2, -.42, 3.0, .3, .06, mul(WOOD, .8)); }
  for (const s of [-1.5, 1.5]) g.box(s, 2.1, 0, .09, 4.2, .95, mul(WOOD, .85));
  g.mat = [0, .8];
  for (const [x, y, c] of [[-1.05, YS[0] + .05, [.85, .85, .8]], [1.0, YS[2] + .05, [.2, .7, .4]], [-.95, YS[2] + .05, [.85, .85, .8]]]) { g.cyl([x, y, .1], [x, y + .3, .1], .13, .13, 12, c, { cap2: true }); g.tube([[x + .13, y + .24, .1], [x + .24, y + .2, .1], [x + .24, y + .1, .1], [x + .13, y + .06, .1]], .022, 5, c); }
  const tg = canvasTex(256, 128, (c, w, h) => { c.fillStyle = "#f3efe2"; c.fillRect(0, 0, w, h); c.fillStyle = "#1c1c1c"; c.textAlign = "center"; c.textBaseline = "middle"; font(c, 60); c.fillText("AREA 51", w / 2, 44); c.fillStyle = "#b3201c"; font(c, 44); c.fillText("SOUVENIRS", w / 2, 96); });
  const tp = panel(tg, 2.2, 1.1, { emis: .25 }); tp.position.set(0, 4.45, -.45); grp.add(tp);
  [[.75, YS[0] + .05, [.5, .66, .5]], [-.7, YS[1] + .05, [.42, .72, .46]], [.6, YS[1] + .05, [.6, .62, .56]], [-.05, YS[2] + .05, [.44, .7, .5]]].forEach(([x, y, c], i) => { const a = alien({ col: c }); a.scale.setScalar(.62 + (i % 2) * .08); a.position.set(x, y, .12); a.rotation.y = (i - 1.5) * .14; grp.add(a); dolls.push(a); });
  const u = ufo(); u.scale.setScalar(.085); u.position.set(-.2, YS[0] + .36, .15); grp.add(u);
  grp.add(g.mesh(litMat())); grp.userData.dolls = dolls; grp.userData.toy = u; grp.userData.toyY = YS[0] + .36;
  return grp;
}
// ---------------------------------------------------------------- a flat screen whose picture is redrawn every frame
export function screenPanel(wu, hu, cw, ch, draw, emis = 1.1) {
  const cv = document.createElement("canvas"); cv.width = cw; cv.height = ch; const ctx = cv.getContext("2d");
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.NoColorSpace; tex.anisotropy = 4;
  const g = new Geo(); g.mat = [emis, .8]; g.quad([-wu / 2, 0, 0], [wu / 2, 0, 0], [wu / 2, hu, 0], [-wu / 2, hu, 0], [1, 1, 1], { uv: [[0, 0], [1, 0], [1, 1], [0, 1]] });
  const m = g.mesh(litMat({ map: tex })); m.userData.redraw = (...a) => { draw(ctx, cw, ch, ...a); tex.needsUpdate = true; };
  return m;
}
// the listening room: a dark room, a wall screen, a desk, the grey one with headphones
export function listenRoom(draw) {
  const grp = new THREE.Group(), g = new Geo(), K = [.07, .08, .1];
  g.mat = [0, .5]; g.box(0, -.05, 0, 16, .1, 12, [.09, .1, .12]); g.mat = [0, .2]; g.box(0, 3, -3.2, 16, 6.2, .2, K); g.box(-8, 3, 0, .2, 6.2, 12, K); g.box(8, 3, 0, .2, 6.2, 12, K);
  g.mat = [0, .6]; g.box(0, .78, -1.1, 4.4, .08, 1.3, [.16, .17, .2]); g.box(-2, .39, -1.1, .1, .78, 1.2, [.12, .13, .15]); g.box(2, .39, -1.1, .1, .78, 1.2, [.12, .13, .15]);
  g.mat = [1.3, .5]; for (let i = 0; i < 9; i++) g.box(-1.6 + i * .4, .835, -.9 + (i % 3) * .14, .22, .02, .1, [[.3, 1, .6], [1, .4, .2], [.3, .7, 1]][i % 3]);
  g.mat = [0, .6]; g.box(0, 3.05, -3.05, 3.2, 4.4, .1, [.03, .03, .04]);
  const scr = screenPanel(3.0, 4.2, 720, 1008, draw, 1.2); scr.position.set(0, .95, -2.98); grp.add(scr);
  const a = alien(); a.position.set(.2, 0, .5); a.rotation.y = Math.PI; a.scale.setScalar(1.3); grp.add(a);
  const hp = new Geo(); hp.mat = [0, .6]; for (const s of [-1, 1]) hp.ball([s * .31, .12, 0], .1, [.1, .1, .12], { seg: 10, rings: 6, sz: 1.2, smooth: true }); hp.tube(Array.from({ length: 9 }, (_, i) => { const t = Math.PI * i / 8; return [Math.cos(t) * .32, .12 + Math.sin(t) * .42, 0]; }), .022, 5, [.1, .1, .12]);
  a.userData.head.add(hp.mesh(litMat()));
  grp.add(g.mesh(litMat())); grp.userData.screen = scr; grp.userData.alien = a;
  return grp;
}
