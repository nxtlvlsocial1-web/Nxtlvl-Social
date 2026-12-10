// The coastal village world: beach, three streets of painted houses, coconut palms, power lines, fishing boats, a cyclone
// shelter on high ground; plus the things that move in it (rescue boat, people, floating debris).
import * as THREE from "three";
import { Geo, litMat, decalMat, rng, lerp, clamp, sstep, mul, mix3, hex, hT, canvasTex, MOUND } from "./engine.js";

const WALLS = [0xd9a441, 0x4fa3a0, 0xd9778a, 0x6fa8d6, 0xe8dcc0, 0x9cc06a, 0xe9e6dc, 0xc4673f, 0x9a86c9, 0xe2c96b, 0x58a6c9, 0xe58f5a].map(hex);
const TRIMS = [0x2f6f8f, 0x8a3b2e, 0x2e7d5b, 0x6a4a8a, 0xb5732a, 0x274a66].map(hex);
const TIN = [0x6f8795, 0x8a6a55, 0x5d7f73, 0x8f9aa3, 0x7a4b3c].map(hex);
const TILE = [0xb5553a, 0xa84a32, 0xc0603f].map(hex);
const CLOTH = [0xd94a4a, 0xf0c23a, 0x3aa0d9, 0xe9e6dc, 0x58b06a, 0xe07a3a, 0xc85aa0].map(hex);
const SKIN = [[.56, .38, .26], [.48, .32, .22], [.62, .44, .3], [.42, .28, .2]];
const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, a = f * f * (3 - 2 * f), b = g * g * (3 - 2 * g); return lerp(lerp(hash(i, j), hash(i + 1, j), a), lerp(hash(i, j + 1), hash(i + 1, j + 1), a), b); };
const pick = (R, a) => a[Math.min(a.length - 1, R() * a.length | 0)];
export const STREETS = [-10, -36, -62], CROSS = 6, MID = -36, FRONT = 5.4;

function windowAt(g, x, y, z, ry, o = {}) {
  const fw = o.w || 1, fh = o.h || 1.1;
  g.at(x, y, z, ry);
  g.box(0, 0, .02, fw + .2, fh + .2, .06, [.86, .84, .78]);
  if (o.lit) { g.mat = [o.lit, .2]; g.box(0, 0, .04, fw, fh, .06, o.glow || [1, .68, .3]); } else { g.mat = [0, .9]; g.box(0, 0, .04, fw, fh, .06, [.1, .14, .19]); }
  g.mat = [0, 0];
  g.box(0, 0, .06, .05, fh, .05, [.8, .78, .72]); g.box(0, 0, .06, fw, .05, .05, [.8, .78, .72]);
  if (o.shut) { g.box(-fw / 2 - .27, 0, .05, .42, fh, .05, o.shut, { ao: .15 }); g.box(fw / 2 + .27, 0, .05, .42, fh, .05, o.shut, { ao: .15 }); }
  g.box(0, -fh / 2 - .1, .1, fw + .3, .08, .2, [.7, .69, .65]);
  g.pop();
}

function house(g, R, o) {
  const { w, d, st, wall, trim } = o, h = st * 3, y0 = .4, lit = o.lit;
  const wopt = () => ({ lit: R() < lit ? .75 + R() * .5 : 0, shut: R() < .6 ? trim : null, glow: R() < .2 ? [.75, .85, 1] : [1, .6, .24] });
  g.box(0, .2, 0, w + .5, .4, d + .5, [.38, .37, .35], { ao: .35 });
  g.box(0, y0 + h / 2, 0, w, h, d, wall, { ao: .32 });
  g.box(0, y0 + .42, 0, w + .05, .84, d + .05, mul(trim, .85), { ao: .3 });
  for (let s = 0; s < st; s++) {
    const fy = y0 + s * 3, nw = Math.max(2, Math.round(w / 2.6));
    if (s > 0) g.box(0, fy, 0, w + .16, .2, d + .16, mul(wall, 1.14));
    for (let i = 0; i < nw; i++) {
      const x = (i + .5) / nw * w - w / 2;
      if (s === 0 && i === o.door) {
        g.box(x, fy + 1.05, d / 2 + .03, 1.15, 2.1, .08, [.85, .83, .77]); g.box(x, fy + 1, d / 2 + .06, .95, 2, .08, o.doorCol, { ao: .25 });
        g.box(x, fy + .06, d / 2 + .5, 1.5, .12, .9, [.45, .44, .42]);
      } else windowAt(g, x, fy + 1.55, d / 2, 0, wopt());
      if (R() < .7) windowAt(g, x, fy + 1.55, -d / 2, Math.PI, wopt());
    }
    const ns = Math.max(1, Math.round(d / 3.2));
    for (let i = 0; i < ns; i++) {
      const z = (i + .5) / ns * d - d / 2;
      if (R() < .75) windowAt(g, w / 2, fy + 1.55, z, Math.PI / 2, wopt());
      if (R() < .75) windowAt(g, -w / 2, fy + 1.55, z, -Math.PI / 2, wopt());
    }
    if (s > 0 && o.balcony) {                                           // balcony over the door
      g.box(0, fy + .05, d / 2 + .7, w * .7, .14, 1.4, [.6, .58, .55]);
      for (let i = 0; i <= 6; i++) g.box(-w * .35 + w * .7 * i / 6, fy + .55, d / 2 + 1.36, .06, .9, .06, mul(trim, 1.1));
      g.box(0, fy + 1, d / 2 + 1.36, w * .7, .07, .07, mul(trim, 1.1));
    }
  }
  const yt = y0 + h;
  if (o.roof === "flat") {
    const pc = mul(wall, 1.1), ph = .55;
    g.box(0, yt + .09, 0, w + .3, .18, d + .3, [.6, .58, .54]);
    g.box(0, yt + .18 + ph / 2, d / 2 + .07, w + .3, ph, .16, pc); g.box(0, yt + .18 + ph / 2, -d / 2 - .07, w + .3, ph, .16, pc);
    g.box(w / 2 + .07, yt + .18 + ph / 2, 0, .16, ph, d, pc); g.box(-w / 2 - .07, yt + .18 + ph / 2, 0, .16, ph, d, pc);
    const tx = (R() < .5 ? -1 : 1) * (w / 2 - 1), tz = -d / 2 + 1;
    g.box(tx, yt + .45, tz, 1.3, .55, 1.3, [.5, .49, .46], { ao: .2 });
    g.mat = [0, .6]; g.cyl([tx, yt + .72, tz], [tx, yt + 1.85, tz], .56, .56, 9, [.07, .07, .08], { cap: true, capCol: [.1, .1, .11] }); g.mat = [0, 0];
    if (R() < .6 && !o.clear) {                                         // clothes line
      const x0 = -tx * .9, z0 = d / 2 - .8, z1 = -d / 2 + .8, ph2 = R() * 6;
      g.cyl([x0, yt + .18, z0], [x0, yt + 2.1, z0], .04, .04, 4, [.3, .3, .3]); g.cyl([x0, yt + .18, z1], [x0, yt + 2.1, z1], .04, .04, 4, [.3, .3, .3]);
      const n = 4;
      for (let i = 0; i < n; i++) {
        const za = lerp(z0, z1, (i + .12) / n), zb = lerp(z0, z1, (i + .88) / n), c = pick(R, CLOTH), top = yt + 2.05, lo = top - lerp(.7, 1.1, R());
        const w0 = [0, 0, ph2, 0], w1 = [0, .35, ph2 + i, .16];
        g.quad([x0, top, za], [x0, top, zb], [x0, lo, zb], [x0, lo, za], [c, c, mul(c, .8), mul(c, .8)], { w: [w0, w0, w1, w1] });
      }
    }
  } else if (o.roof === "thatch") {
    const ov = .8, rh = d * .46, rl = Math.max(.5, (w - d * .75) / 2), ye = yt - .32, tc = o.roofCol, n = 9;
    const E = (u, zz) => [lerp(-w / 2 - ov, w / 2 + ov, u), ye, zz], Rg = (u) => [lerp(-rl, rl, u), yt + rh, 0];
    for (let i = 0; i < n; i++) {
      const u0 = i / n, u1 = (i + 1) / n, c = mul(tc, .88 + .24 * ((i * 7) % 5) / 5), ce = mul(c, .7);
      g.quad(E(u0, d / 2 + ov), E(u1, d / 2 + ov), Rg(u1), Rg(u0), [ce, ce, c, c]);
      g.quad(E(u1, -d / 2 - ov), E(u0, -d / 2 - ov), Rg(u0), Rg(u1), [ce, ce, c, c]);
    }
    for (const sx of [-1, 1]) { const c = mul(tc, .92), ce = mul(c, .7); g.tri([sx * (w / 2 + ov), ye, sx * (d / 2 + ov)], [sx * (w / 2 + ov), ye, -sx * (d / 2 + ov)], [sx * rl, yt + rh, 0], [ce, ce, c]); }
    g.box(0, yt + rh + .05, 0, rl * 2 + .5, .16, .34, mul(tc, .62));
  } else {
    const ov = .55, rh = d * .3, tc = o.roofCol, tot = w + 2 * ov, nsx = Math.round(tot / .6), zr = d / 2 + ov, ye = yt - .1 - ov * rh / (d / 2);
    g.mat = [0, o.roof === "tin" ? .7 : .12];
    for (let i = 0; i < nsx; i++) {
      const xa = -w / 2 - ov + tot * i / nsx, xb = xa + tot / nsx, c = mul(tc, i % 2 ? .92 : 1.05), ce = mul(c, .8);
      g.quad([xa, ye, zr], [xb, ye, zr], [xb, yt + rh, 0], [xa, yt + rh, 0], [ce, ce, c, c]);
      g.quad([xb, ye, -zr], [xa, ye, -zr], [xa, yt + rh, 0], [xb, yt + rh, 0], [ce, ce, c, c]);
    }
    g.mat = [0, 0];
    g.box(0, yt + rh + .03, 0, tot, .12, .3, mul(tc, .7));
    for (const sx of [-1, 1]) g.tri([sx * w / 2, yt, d / 2], [sx * w / 2, yt + rh, 0], [sx * w / 2, yt, -d / 2], [mul(wall, .9), wall, mul(wall, .9)]);
    if (o.porch) {                                                      // lean-to porch over the door
      const pw = w * .62, pz = d / 2 + 1.9, c = mul(tc, .95);
      g.mat = [0, .5]; g.quad([-pw / 2, yt - .75, pz], [pw / 2, yt - .75, pz], [pw / 2, yt - .15, d / 2], [-pw / 2, yt - .15, d / 2], [mul(c, .8), mul(c, .8), c, c]); g.mat = [0, 0];
      g.cyl([-pw / 2 + .15, y0 - .2, pz - .15], [-pw / 2 + .15, yt - .75, pz - .15], .07, .07, 5, mul(trim, .9)); g.cyl([pw / 2 - .15, y0 - .2, pz - .15], [pw / 2 - .15, yt - .75, pz - .15], .07, .07, 5, mul(trim, .9));
    }
  }
  for (let i = 0; i < 3; i++) if (R() < .55) {                          // shrubs against the walls
    const sx = (R() < .5 ? -1 : 1) * (w / 2 + .45), sz = lerp(-d / 2, d / 2, R()), r = lerp(.45, .8, R()), c = mul([.2, .4, .2], .8 + R() * .5);
    g.wind = [0, .15, R() * 6, .05]; g.ball([sx, .4 + r * .5, sz], r, c, { seg: 6, rings: 4, sy: .75, col2: mul(c, .55) }); g.wind = [0, 0, 0, 0];
  }
  if (o.fence) {                                                        // low compound wall on the street side
    const fz = d / 2 + 2.3, c = mul(wall, .82);
    for (const [xa, xb] of [[-w / 2 - .8, -1.1], [1.1, w / 2 + .8]]) g.box((xa + xb) / 2, .45, fz, xb - xa, .9, .18, c, { ao: .35 });
    g.box(-w / 2 - .8, .45, d / 4 + 1.15, .18, .9, d / 2 + 2.3, c, { ao: .35 }); g.box(w / 2 + .8, .45, d / 4 + 1.15, .18, .9, d / 2 + 2.3, c, { ao: .35 });
  }
}

function palm(g, R, x, z, o = {}) {
  const y = hT(x, z) - .15, Hh = o.h || lerp(6.5, 10.5, R()), ph = R() * 6.28, la = R() * 6.28, lean = lerp(.04, .26, R()) * Hh;
  g.at(x, y, z);
  const top = [Math.cos(la) * lean, Hh, Math.sin(la) * lean], pts = [], n = 8, bend = Hh * .36;
  for (let i = 0; i <= n; i++) { const u = i / n; pts.push([top[0] * u * u, Hh * u, top[2] * u * u]); }
  g.windFn = (pt) => { const u = clamp(pt[1] / Hh); return [u * u * bend, 0, ph, 0]; };
  g.tube(pts, (u) => lerp(.27, .13, u) * (1 + .6 * Math.exp(-u * 12)), 6, (u) => (Math.round(u * 16) % 2 ? [.41, .33, .25] : [.33, .26, .2]));
  g.windFn = null;
  const nf = 11 + (R() * 4 | 0), G1 = [.2, .4, .17], G2 = [.36, .55, .2], GD = [.1, .25, .12], Ls = Math.sqrt(Hh / 8.5);
  for (let f = 0; f < nf; f++) {
    const az = f / nf * 6.283 + R() * .5, el = lerp(-.3, 1.05, R()), L = lerp(2.5, 3.5, R()) * Ls, dx = Math.cos(az), dz = Math.sin(az), ns = 8, S = [];
    for (let j = 0; j <= ns; j++) { const u = j / ns; S.push([top[0] + dx * L * u * Math.cos(el * (1 - u * .5)), Hh + Math.sin(el) * L * u - 1.1 * L * u * u * .62, top[2] + dz * L * u * Math.cos(el * (1 - u * .5))]); }
    const wf = (u) => [bend, Math.pow(u, 1.4) * L * .9, ph, u * .2];
    for (let j = 0; j < ns; j++) {
      const u0 = j / ns, u1 = (j + 1) / ns, a = S[j], b = S[j + 1], um = (u0 + u1) / 2;
      const wd = .66 * Math.pow(Math.sin(Math.PI * (.1 + .9 * um)), .7) * Ls;
      const tip = (s) => [(a[0] + b[0]) / 2 - dz * wd * s + dx * .2, (a[1] + b[1]) / 2 - wd * .6, (a[2] + b[2]) / 2 + dx * wd * s + dz * .2];
      const cs = mix3(G1, G2, um), ct = mix3(GD, G1, um);
      g.tri(a, b, tip(1), [cs, cs, ct], { w: [wf(u0), wf(u1), wf(um + .06)] });
      g.tri(b, a, tip(-1), [cs, cs, ct], { w: [wf(u1), wf(u0), wf(um + .06)] });
    }
  }
  g.wind = [bend, 0, ph, 0];
  for (let i = 0; i < 4; i++) { const a = R() * 6.28; g.ball([top[0] + Math.cos(a) * .28, Hh - .3, top[2] + Math.sin(a) * .28], .17, [.28, .3, .14], { seg: 5, rings: 3 }); }
  g.wind = [0, 0, 0, 0];
  g.pop();
}

function tree(g, R, x, z) {
  const y = hT(x, z) - .1, Hh = lerp(4.5, 7, R()), ph = R() * 6.28;
  g.at(x, y, z);
  g.windFn = (pt) => { const u = clamp(pt[1] / Hh); return [u * u * Hh * .1, 0, ph, 0]; };
  g.cyl([0, 0, 0], [.2, Hh * .62, .1], .3, .18, 6, [.3, .24, .19]);
  g.windFn = null; g.wind = [Hh * .1, .5, ph, .1];
  const c0 = [.16, .32, .16];
  for (let i = 0; i < 4; i++) { const a = i * 1.7 + R(), r = lerp(1.5, 2.3, R()); g.ball([.2 + Math.cos(a) * 1.1, Hh * .7 + R() * 1.2, .1 + Math.sin(a) * 1.1], r, mul(c0, .85 + R() * .4), { seg: 6, rings: 4, sy: .75, col2: mul(c0, .55) }); }
  g.wind = [0, 0, 0, 0]; g.pop();
}

function fishingBoat(g, R, x, z, ry, cA, cB) {
  g.at(x, hT(x, z) + .05, z, ry, 0, .08 * (R() - .5) + .1);
  const secs = [], n = 12, Lh = 3.6;
  for (let i = 0; i <= n; i++) {
    const s = i / n * 2 - 1, a = Math.abs(s), b = .78 * (1 - Math.pow(a, 2.4)) + .02, k = .55 * a * a * a, gu = .72 + .55 * Math.pow(a, 2.5);
    secs.push([[s * Lh, gu, -b], [s * Lh, k + .14, -b * .62], [s * Lh, k, 0], [s * Lh, k + .14, b * .62], [s * Lh, gu, b]]);
  }
  g.loft(secs, (i, k) => (k === 0 || k === 3 ? (i % 4 < 2 ? cA : mul(cA, .92)) : cB));
  for (const s of [-.5, 0, .5]) g.box(s * Lh, .62, 0, .28, .06, 1.3, [.5, .4, .28]);
  g.box(0, .5, 0, Lh * 1.2, .05, .9, mul(cB, .7));
  g.pop();
}

function powerLine(g, R, z, xs) {
  const tops = [];
  xs.forEach((x, i) => {
    const y = hT(x, z) - .2, lean = i === 3 ? .24 : (R() - .5) * .05, Hp = 8.2, tx = x + Math.sin(lean) * Hp, ty = y + Math.cos(lean) * Hp;
    g.cyl([x, y, z], [tx, ty, z], .15, .1, 6, [.34, .3, .27], { col2: [.4, .37, .33] });
    g.at(tx, ty - .5, z, 0, 0, -lean);
    g.box(0, 0, 0, .12, .12, 2.1, [.3, .28, .26]);
    for (const s of [-.9, 0, .9]) g.cyl([0, .06, s], [0, .26, s], .06, .05, 5, [.75, .78, .76]);
    if (i % 2 === 0) {                                                   // street lamp
      g.box(.5, -1.2, 0, 1, .07, .07, [.3, .3, .3]); g.box(1, -1.28, 0, .5, .1, .22, [.25, .25, .26]);
      g.mat = [2.4, 0]; g.box(1, -1.35, 0, .4, .05, .16, [1, .8, .5]); g.mat = [0, 0];
    }
    if (i === 2) g.box(-.1, -2.2, 0, .7, .9, .7, [.36, .4, .42], { ao: .3 });
    g.pop();
    tops.push([tx - Math.sin(lean) * .25, ty - .25, z]);
  });
  for (let i = 0; i < tops.length - 1; i++) for (const s of [-.9, 0, .9]) {
    const a = tops[i], b = tops[i + 1], n = 7, ph = i * 1.3 + s, P = [];
    for (let k = 0; k <= n; k++) { const u = k / n; P.push([lerp(a[0], b[0], u), lerp(a[1], b[1], u) - Math.sin(Math.PI * u) * .7, z + s]); }
    for (let k = 0; k < n; k++) {
      const u0 = k / n, u1 = (k + 1) / n, w0 = [0, Math.sin(Math.PI * u0) * .5, ph, Math.sin(Math.PI * u0) * .07], w1 = [0, Math.sin(Math.PI * u1) * .5, ph, Math.sin(Math.PI * u1) * .07], c = [.05, .05, .06], p = P[k], q = P[k + 1], e = .022;
      g.quad([p[0], p[1] - e, p[2]], [q[0], q[1] - e, q[2]], [q[0], q[1] + e, q[2]], [p[0], p[1] + e, p[2]], c, { w: [w0, w1, w1, w0] });
      g.quad([p[0], p[1], p[2] - e], [q[0], q[1], q[2] - e], [q[0], q[1], q[2] + e], [p[0], p[1], p[2] + e], c, { w: [w0, w1, w1, w0] });
    }
  }
}

function autoRick(g, x, z, ry) {
  g.at(x, hT(x, z), z, ry);
  g.box(0, .62, 0, 1.3, .7, 2.5, [.1, .1, .11], { ao: .3 });
  g.mat = [0, .5]; g.box(0, 1.5, -.15, 1.34, .16, 2.3, [.93, .74, .12]); g.mat = [0, 0];
  g.box(0, 1.18, -1.2, 1.3, .55, .1, [.93, .74, .12]);
  for (const s of [-1, 1]) { g.box(s * .62, 1.18, .95, .06, .6, .06, [.1, .1, .1]); g.box(s * .62, 1.18, -.5, .06, .6, .06, [.1, .1, .1]); }
  g.mat = [0, .9]; g.quad([-.6, .98, 1.25], [.6, .98, 1.25], [.5, 1.44, 1.0], [-.5, 1.44, 1.0], [.2, .27, .32]); g.mat = [0, 0];
  g.box(0, .55, 1.45, .7, .5, .5, [.93, .74, .12], { ao: .3 });
  for (const [wx, wz] of [[-.62, -.8], [.62, -.8], [0, 1.5]]) g.cyl([wx - .08, .28, wz], [wx + .08, .28, wz], .28, .28, 8, [.06, .06, .06], { cap: true, cap2: true });
  g.pop();
}

function shelter(g, R) {                                                // local: front +z, origin at ground centre
  const Wd = 20, Dp = 9, y1 = 3.3, hh = 3.5, cream = [.92, .83, .6], red = [.72, .22, .16], conc = [.6, .59, .56];
  for (let i = 0; i < 5; i++) for (let k = 0; k < 3; k++) g.box(-Wd / 2 + .6 + i * (Wd - 1.2) / 4, y1 / 2, -Dp / 2 + .6 + k * (Dp - 1.2) / 2, .5, y1, .5, conc, { ao: .4 });
  g.box(0, y1 + .15, .9, Wd + .6, .3, Dp + 2.4, conc);
  g.box(0, y1 + .3 + hh / 2, 0, Wd, hh, Dp, cream, { ao: .22 });
  g.box(0, y1 + .3 + .3, 0, Wd + .06, .6, Dp + .06, red); g.box(0, y1 + .3 + hh - .2, 0, Wd + .06, .4, Dp + .06, red);
  for (let i = 0; i < 7; i++) {
    const x = -Wd / 2 + 1.6 + i * (Wd - 3.2) / 6;
    if (i === 3) { g.box(x, y1 + .3 + 1.05, Dp / 2 + .04, 1.3, 2.1, .08, [.85, .83, .77]); g.mat = [1.1, 0]; g.box(x, y1 + .3 + 1, Dp / 2 + .07, 1.1, 2, .08, [1, .7, .34]); g.mat = [0, 0]; }
    else windowAt(g, x, y1 + .3 + 1.7, Dp / 2, 0, { lit: 1.15, w: 1.3, h: 1.2, glow: [1, .66, .3] });
    windowAt(g, x, y1 + .3 + 1.7, -Dp / 2, Math.PI, { lit: i % 2 ? 1 : 0, w: 1.3, h: 1.2 });
  }
  for (let i = 0; i <= 14; i++) g.box(-Wd / 2 - .2 + i * (Wd + .4) / 14, y1 + .3 + .5, Dp / 2 + 2.0, .07, 1, .07, [.8, .8, .78]);
  g.box(0, y1 + .3 + 1, Dp / 2 + 2.0, Wd + .4, .08, .08, [.8, .8, .78]);
  const yt = y1 + .3 + hh;
  g.box(0, yt + .1, 0, Wd + .5, .2, Dp + .5, conc);
  g.box(0, yt + .5, Dp / 2 + .17, Wd + .5, .7, .16, cream); g.box(0, yt + .5, -Dp / 2 - .17, Wd + .5, .7, .16, cream);
  g.box(Wd / 2 + .17, yt + .5, 0, .16, .7, Dp, cream); g.box(-Wd / 2 - .17, yt + .5, 0, .16, .7, Dp, cream);
  g.mat = [0, .6]; g.cyl([6, yt + .7, -2], [6, yt + 2, -2], .8, .8, 9, [.07, .07, .08], { cap: true }); g.mat = [0, 0];
  g.cyl([-7, yt + .2, -2], [-7, yt + 5.2, -2], .07, .05, 5, [.7, .7, .7]);
  g.mat = [3, 0]; g.ball([-7, yt + 5.3, -2], .2, [1, .2, .15], { seg: 6, rings: 4 }); g.mat = [0, 0];
  // stairs on the right side, up to the walkway
  const ns = 14;
  for (let i = 0; i < ns; i++) { const ht = (i + 1) * (y1 + .3) / ns; g.box(Wd / 2 + .3 + (ns - i - .5) * .42, ht / 2, Dp / 2 + 1.2, .44, ht, 1.7, conc, { ao: .2 }); }
}

// ---------------------------------------------------------------- the whole village as one static mesh
export function buildVillage() {
  const R = rng(2026), g = new Geo(), info = { houses: [], palms: [] };
  // terrain
  const nx = 176, nz = 150, x0 = -200, x1 = 200, z0 = -170, z1 = 74;
  const tcol = (x, z) => {
    const n = vn(x * .06 + 3, z * .06), n2 = vn(x * .31, z * .31);
    let c = mix3([.42, .36, .28], [.26, .39, .2], sstep(.42, .68, n));
    c = mix3(c, [.5, .43, .32], n2 * .35);
    c = mix3(c, [.78, .7, .54], sstep(-3, 9, z + (n - .5) * 6));
    let road = 0;
    for (const sz of STREETS) road = Math.max(road, 1 - sstep(2.9, 4.1, Math.abs(z - sz)));
    if (z < 9 && z > -90) road = Math.max(road, 1 - sstep(2.6, 3.6, Math.abs(x - CROSS)));
    c = mix3(c, [.3, .42, .22], sstep(30, 16, Math.hypot(x - MOUND[0], z - MOUND[1])) * .7);
    if (Math.abs(x) > 96) road *= 1 - sstep(96, 110, Math.abs(x));
    c = mix3(c, mix3([.5, .48, .45], [.44, .42, .4], n2), road * .92);
    return mul(c, .9 + n2 * .16);
  };
  g.mat = [-1, .12];
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
    const xa = lerp(x0, x1, i / nx), xb = lerp(x0, x1, (i + 1) / nx), za = lerp(z0, z1, j / nz), zb = lerp(z0, z1, (j + 1) / nz);
    g.quad([xa, hT(xa, zb), zb], [xb, hT(xb, zb), zb], [xb, hT(xb, za), za], [xa, hT(xa, za), za], [tcol(xa, zb), tcol(xb, zb), tcol(xb, za), tcol(xa, za)]);
  }
  g.mat = [0, 0];
  // houses along the three streets: plan first, pick the two rescue houses, then build
  const plans = [];
  for (const sz of STREETS) for (const side of [1, -1]) {
    for (let x = -88 + R() * 3; x < 88;) {
      const w = lerp(6, 8.6, R()), d = lerp(5.4, 7, R());
      let st = R() < .2 ? 2 : 1, roof = st === 2 ? "flat" : pick(R, ["tin", "tin", "tile", "tile", "flat", "thatch", "thatch"]);
      if (sz === MID && R() < .5) roof = "flat";
      const xc = x + w / 2, zc = sz + side * (FRONT + d / 2) + (R() - .5) * .6, ry = (side > 0 ? Math.PI : 0) + (R() - .5) * .1;
      x += w + lerp(3.2, 5.5, R());
      if (Math.abs(xc - CROSS) < w / 2 + 3.6 || Math.hypot(xc - MOUND[0], zc - MOUND[1]) < 28) continue;
      plans.push({ xc, zc, ry, w, d, st, roof, side, sz, tag: "" });
    }
  }
  const near = (side, x0) => plans.filter((p) => p.sz === MID && p.side === side).sort((a, b) => Math.abs(a.xc - x0) - Math.abs(b.xc - x0))[0];
  const pa = near(-1, -16), pb = near(1, 22); pa.tag = "A"; pb.tag = "B"; pa.st = pb.st = 1; pa.roof = pb.roof = "flat";
  for (const p of plans) {
    const { xc, zc, ry, w, d, st, roof } = p;
    const y = Math.min(hT(xc - w / 2, zc), hT(xc + w / 2, zc), hT(xc, zc)) - .1, wall = roof === "thatch" ? pick(R, [[.72, .58, .44], [.86, .82, .72], [.66, .5, .38]]) : pick(R, WALLS), trim = pick(R, TRIMS);
    const o = { w, d, st, wall, trim, roof, roofCol: roof === "tin" ? pick(R, TIN) : roof === "thatch" ? pick(R, [[.66, .54, .3], [.58, .47, .27], [.7, .6, .36]]) : pick(R, TILE), door: R() * Math.max(2, Math.round(w / 2.6)) | 0, doorCol: mul(pick(R, TRIMS), .8),
      lit: .42, porch: R() < .45, fence: R() < .4 && !p.tag, balcony: R() < .7, clear: !!p.tag };
    g.at(xc, y, zc, ry); house(g, R, o); g.pop();
    info.houses.push({ x: xc, z: zc, y, w, d, ry, st, roof, top: y + .4 + st * 3 + (roof === "flat" ? .18 : 0), tag: p.tag, side: p.side, sz: p.sz });
  }
  const free = (x, z, m = 1.2) => !info.houses.some((h) => Math.abs(x - h.x) < h.w / 2 + m && Math.abs(z - h.z) < h.d / 2 + m + 1.5) && !STREETS.some((s) => Math.abs(z - s) < 4.6) && Math.abs(x - CROSS) > 4.2 && Math.hypot(x - MOUND[0], z - MOUND[1]) > 17;
  // palms: beach strip, among the houses, far background
  for (const [x, z, hh] of [[-24, 9, 10.5], [-19.5, 12.5, 9], [-14, 8, 11.5], [-9.5, 12, 9.5], [-3.5, 9.5, 10.5], [-29, 13.5, 8.5]]) { palm(g, R, x, z, { h: hh }); info.palms.push([x, z]); }
  for (let i = 0; i < 30; i++) { const x = lerp(-95, 95, R()), z = lerp(5.5, 16, R()); if (Math.abs(x - CROSS) > 5 && !(x > -34 && x < 2)) { palm(g, R, x, z); info.palms.push([x, z]); } }
  for (let i = 0; i < 70; i++) { const x = lerp(-92, 92, R()), z = lerp(-80, 3, R()); if (free(x, z)) { palm(g, R, x, z); info.palms.push([x, z]); } }
  for (let i = 0; i < 60; i++) { const a = R() < .5, x = a ? lerp(-190, 190, R()) : (R() < .5 ? -1 : 1) * lerp(96, 190, R()), z = a ? lerp(-160, -84, R()) : lerp(-80, 12, R()); if (Math.hypot(x - MOUND[0], z - MOUND[1]) > 24) palm(g, R, x, z, { h: lerp(7, 12, R()) }); }
  for (let i = 0; i < 40; i++) { const x = lerp(-150, 150, R()), z = lerp(-150, -2, R()); if (free(x, z, 2.5) && Math.hypot(x - MOUND[0], z - MOUND[1]) > 22) tree(g, R, x, z); }
  // power line along the beach road, another along the middle street
  powerLine(g, R, STREETS[0] - 3.7, [-88, -66, -44, -22, 0, 22, 44, 66, 88]);
  powerLine(g, R, MID + 3.8, [-80, -58, -36, -14, 12, 34, 56, 78]);
  // fishing boats on the beach
  const BC = [[0x2f7fb5, 0xe9e6dc], [0xd9a441, 0x2e7d5b], [0xc4463a, 0xe9e6dc], [0x2e9c8f, 0xf0c23a], [0xe9e6dc, 0x2f6f8f], [0x6a4a8a, 0xe2c96b]];
  [[-58, 15], [-46, 17.5], [-22, 16], [17, 17], [31, 15.5], [52, 17.5], [70, 15], [-80, 17]].forEach(([x, z], i) => fishingBoat(g, R, x, z, Math.PI / 2 + (R() - .5) * .7, hex(BC[i % 6][0]), hex(BC[i % 6][1])));
  autoRick(g, -3.5, MID + 2.2, 1.35); autoRick(g, 31, STREETS[0] - 2.2, -1.5);
  // the cyclone shelter on its mound
  const SX = MOUND[0] - 3, SZ = MOUND[1] - 2, SRY = .95;
  g.at(SX, hT(SX, SZ) - .3, SZ, SRY); shelter(g, R); g.pop();
  info.shelter = { x: SX, z: SZ, y: hT(SX, SZ) - .3, ry: SRY };
  const mesh = g.mesh(litMat({ wind: true }));
  const group = new THREE.Group(); group.add(mesh);
  // contact shade on the ground: around every house, under palms and boats
  const dg = new Geo(), IN = [.46, .46, .5], OUT = [1, 1, 1], gy = (x, z) => hT(x, z) + .05;
  for (const h of info.houses) {
    const cs = Math.cos(h.ry), sn = Math.sin(h.ry), n = 5, ring = (e) => { const P = [], a = h.w / 2 + e, b = h.d / 2 + e; for (const [sx, sz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const lx = sx * a, lz = sz * b, x = h.x + lx * cs + lz * sn, z = h.z - lx * sn + lz * cs; P.push([x, z]); } return P; };
    const A = ring(.2), B = ring(2.6);
    for (let k = 0; k < 4; k++) for (let i = 0; i < n; i++) {
      const u0 = i / n, u1 = (i + 1) / n, k2 = (k + 1) % 4, P = (r, u) => { const x = lerp(r[k][0], r[k2][0], u), z = lerp(r[k][1], r[k2][1], u); return [x, gy(x, z), z]; };
      dg.quad(P(A, u0), P(A, u1), P(B, u1), P(B, u0), [IN, IN, OUT, OUT]);
    }
  }
  for (const [x, z] of info.palms) for (let i = 0; i < 8; i++) { const a0 = i / 8 * 6.283, a1 = (i + 1) / 8 * 6.283, r = 1.5; dg.tri([x, gy(x, z), z], [x + Math.cos(a0) * r, gy(x + Math.cos(a0) * r, z + Math.sin(a0) * r), z + Math.sin(a0) * r], [x + Math.cos(a1) * r, gy(x + Math.cos(a1) * r, z + Math.sin(a1) * r), z + Math.sin(a1) * r], [[.55, .55, .58], OUT, OUT]); }
  const decals = dg.mesh(decalMat()); decals.renderOrder = 1; group.add(decals); info.decals = decals;
  // the shelter's sign (textured)
  const sg = new Geo(), tex = canvasTex(1024, 128, (c, w, h) => { c.fillStyle = "#1d4f8f"; c.fillRect(0, 0, w, h); c.fillStyle = "#f4f1e6"; c.font = "800 86px 'Barlow Condensed', sans-serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("CYCLONE SHELTER", w / 2, h / 2 + 6); });
  g2: { const bg = new Geo(); bg.at(SX, info.shelter.y, SZ, SRY); bg.box(0, 8.75, 4.6, 10.2, 1.35, .12, [.11, .31, .56]); bg.box(-4, 8, 4.6, .12, .5, .12, [.5, .5, .5]); bg.box(4, 8, 4.6, .12, .5, .12, [.5, .5, .5]); bg.pop(); group.add(bg.mesh(litMat())); }
  sg.at(SX, info.shelter.y, SZ, SRY); sg.mat = [.35, 0];
  sg.quad([-5, 8.15, 4.72], [5, 8.15, 4.72], [5, 9.35, 4.72], [-5, 9.35, 4.72], [1, 1, 1], { uv: [[0, 0], [1, 0], [1, 1], [0, 1]] }); sg.pop();
  group.add(sg.mesh(litMat({ map: tex })));
  return { group, info };
}

// ---------------------------------------------------------------- people
const plainMat = () => (plainMat.m = plainMat.m || litMat());
export function figure(o = {}) {
  const R = o.R || rng(o.seed || 1), skin = o.skin || pick(R, SKIN), top = o.top || pick(R, CLOTH), bot = o.bot || mul(pick(R, TRIMS), .7), G = new THREE.Group(), b = new Geo();
  if (o.skirt) b.tube([[0, .06, 0], [0, .45, 0], [0, .82, 0]], (u) => lerp(.27, .17, u), 8, (u) => mul(top, .78 + u * .2), { flat: .8 });
  b.tube([[0, .76, 0], [0, .95, 0], [0, 1.2, 0], [0, 1.4, 0]], (u) => lerp(.17, .205, Math.sin(u * 2.6)), 8, top, { flat: .7 });
  b.ball([0, 1.4, 0], .2, top, { seg: 8, rings: 3, sy: .4, sz: .7, to: .5, smooth: true });
  if (o.vest) { b.tube([[0, .9, 0], [0, 1.1, 0], [0, 1.42, 0]], .228, 8, (u) => (u < .5 ? [.9, .9, .84] : [1, .42, .06]), { flat: .78 }); b.box(0, 1.2, .17, .2, .34, .06, [1, .5, .1]); }
  b.cyl([0, 1.4, 0], [0, 1.5, 0], .06, .06, 6, skin);
  b.ball([0, 1.6, 0], .155, skin, { seg: 8, rings: 6, smooth: true });
  if (o.helmet) { b.ball([0, 1.63, 0], .185, o.helmet, { seg: 8, rings: 4, to: .52, smooth: true }); b.box(0, 1.62, .15, .26, .03, .14, o.helmet); }
  else b.ball([0, 1.62, -.015], .168, o.hair || [.07, .06, .06], { seg: 8, rings: 4, to: o.skirt ? .62 : .5, smooth: true });
  const body = b.mesh(plainMat()); G.add(body);
  const limb = (x, y, len, r0, r1, c0, c1, foot) => {
    const l = new Geo(); l.cyl([0, 0, 0], [0, -len * .52, 0], r0, (r0 + r1) / 2, 6, c0); l.cyl([0, -len * .52, 0], [0, -len, 0], (r0 + r1) / 2, r1, 6, c1);
    if (foot) l.box(0, -len - .03, .05, .12, .08, .24, [.12, .1, .1]); else l.ball([0, -len - .04, 0], .058, skin, { seg: 5, rings: 3 });
    const m = l.mesh(plainMat()); m.position.set(x, y, 0); G.add(m); return m;
  };
  const sleeve = o.vest ? top : (R() < .5 ? top : skin);
  const armL = limb(.255, 1.36, .56, .062, .048, sleeve, skin), armR = limb(-.255, 1.36, .56, .062, .048, sleeve, skin);
  let legL = null, legR = null;
  if (!o.skirt) { legL = limb(.1, .79, .74, .09, .07, bot, bot, true); legR = limb(-.1, .79, .74, .09, .07, bot, bot, true); }
  G.userData = { armL, armR, legL, legR, body };
  armL.rotation.z = .12; armR.rotation.z = -.12;
  return G;
}
// poses: called every frame with the figure and a phase
export const pose = {
  stand(f) { const u = f.userData; u.armL.rotation.set(0, 0, .12); u.armR.rotation.set(0, 0, -.12); if (u.legL) { u.legL.rotation.set(0, 0, 0); u.legR.rotation.set(0, 0, 0); } },
  wave(f, t, both = true) { const u = f.userData, a = Math.sin(t * 7) * .45; u.armL.rotation.set(0, 0, 2.6 + a); u.armR.rotation.set(0, 0, both ? -2.6 + a : -.12); },
  walk(f, t) { const u = f.userData, a = Math.sin(t * 6.5) * .6; if (u.legL) { u.legL.rotation.set(a, 0, 0); u.legR.rotation.set(-a, 0, 0); } u.armL.rotation.set(-a * .7, 0, .12); u.armR.rotation.set(a * .7, 0, -.12); f.position.y += Math.abs(Math.cos(t * 6.5)) * .03; },
  sit(f) { const u = f.userData; if (u.legL) { u.legL.rotation.set(-1.45, 0, .08); u.legR.rotation.set(-1.45, 0, -.08); } u.armL.rotation.set(-.5, 0, .2); u.armR.rotation.set(-.5, 0, -.2); },
  reach(f, k = 1) { const u = f.userData; u.armL.rotation.set(-2.2 * k, 0, .25); u.armR.rotation.set(-2.2 * k, 0, -.25); },
};

// ---------------------------------------------------------------- the orange inflatable rescue boat (bow towards +x)
export function rescueBoat() {
  const g = new Geo(), or = [.98, .4, .06], Lh = 2.3, Bh = .78, r = .27;
  const path = [];
  for (let i = 0; i <= 8; i++) path.push([-Lh + (Lh + .5) * i / 8, .3, -Bh]);
  for (let i = 1; i <= 7; i++) { const a = -Math.PI / 2 + Math.PI * i / 8; path.push([.5 + Math.cos(a) * 1.7 * (1 - .0), .3 + Math.pow(Math.cos(a), 2) * .22, Math.sin(a) * Bh]); }
  for (let i = 0; i <= 8; i++) path.push([.5 - (Lh + .5) * i / 8, .3, Bh]);
  g.mat = [0, .55];
  g.tube(path, r, 8, (u) => (Math.abs(u - .5) < .035 || (u > .14 && u < .17) || (u > .83 && u < .86) ? [.9, .9, .86] : or));
  g.ball([-Lh, .3, -Bh], r, [.25, .25, .26], { seg: 8, rings: 4 }); g.ball([-Lh, .3, Bh], r, [.25, .25, .26], { seg: 8, rings: 4 });
  g.mat = [0, .2];
  g.quad([-Lh, .14, -Bh], [1.9, .14, -Bh * .55], [1.9, .14, Bh * .55], [-Lh, .14, Bh], [.3, .31, .33]);
  g.box(-Lh + .05, .38, 0, .1, .5, Bh * 2 - .4, [.3, .3, .32]);
  g.box(-.3, .3, 0, .3, .1, Bh * 2 - .5, [.42, .4, .36]); g.box(.75, .3, 0, .3, .1, Bh * 2 - .6, [.42, .4, .36]);
  g.mat = [0, .7];
  g.box(-Lh - .22, .72, 0, .34, .5, .3, [.08, .08, .09]); g.box(-Lh - .2, .2, 0, .12, .7, .12, [.16, .16, .17]); g.box(-Lh + .25, .8, .12, .7, .05, .05, [.1, .1, .1]);
  const G = new THREE.Group(); G.add(g.mesh(plainMat())); return G;
}

// ---------------------------------------------------------------- floating debris (each its own small mesh so it can bob)
export function floaters(R) {
  const list = [], mk = (fn) => { const g = new Geo(); fn(g); const m = g.mesh(plainMat()); list.push(m); return m; };
  const drum = (c) => mk((g) => { g.mat = [0, .5]; g.cyl([-.45, 0, 0], [.45, 0, 0], .29, .29, 9, c, { cap: true, cap2: true }); g.box(-.2, 0, 0, .04, .6, .6, mul(c, .7)); g.box(.2, 0, 0, .04, .6, .6, mul(c, .7)); });
  const plank = () => mk((g) => g.box(0, 0, 0, lerp(1.6, 2.8, R()), .06, .22, [.5, .4, .28], { bottom: true }));
  const sheet = () => mk((g) => { g.mat = [0, .7]; for (let i = 0; i < 6; i++) g.quad([-1 + i * .33, .02 * (i % 2), -.5], [-1 + (i + 1) * .33, .02 * ((i + 1) % 2), -.5], [-1 + (i + 1) * .33, .02 * ((i + 1) % 2), .5], [-1 + i * .33, .02 * (i % 2), .5], mul([.5, .56, .6], i % 2 ? .9 : 1.05)); });
  const crate = () => mk((g) => g.box(0, 0, 0, .7, .5, .5, [.55, .43, .27], { ao: .3, bottom: true }));
  drum([.1, .32, .62]); drum([.1, .32, .62]); drum([.78, .2, .15]); plank(); plank(); plank(); plank(); sheet(); sheet(); crate(); crate(); plank();
  return list;
}
