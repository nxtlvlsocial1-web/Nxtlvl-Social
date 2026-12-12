// Aircraft for the v3 shots: a long-haul jet (generic white livery, tricolour on the fin) and a coast guard helicopter.
// Both are built nose towards +x, origin at the centre of the fuselage.
import * as THREE from "three";
import { Geo, litMat, lerp } from "./engine.js";

let plain = null; const pm = () => (plain = plain || litMat());
const WH = [.93, .94, .95], BELLY = [.78, .8, .83], DARK = [.07, .1, .14], SAFF = [1, .55, .12], GRN = [.07, .53, .2], NAVY = [.06, .14, .36];

// a flat panel with thickness th through 4 corners given top-side (a b c d, counter-clockwise from above)
function slab(g, a, b, c, d, th, col, colB) {
  const dn = (p) => [p[0], p[1] - th, p[2]];
  g.quad(a, b, c, d, col); g.quad(dn(d), dn(c), dn(b), dn(a), colB || col);
  const e = [a, b, c, d, a]; for (let i = 0; i < 4; i++) g.quad(e[i], dn(e[i]), dn(e[i + 1]), e[i + 1], colB || col);
}
// a vertical panel (fin): corners in the x-y plane at z = 0, thickness th
function fin(g, pts, th, cols) {
  const [a, b, c, d] = pts, Z = (p, s) => [p[0], p[1], s * th / 2];
  g.quad(Z(a, 1), Z(b, 1), Z(c, 1), Z(d, 1), cols); g.quad(Z(d, -1), Z(c, -1), Z(b, -1), Z(a, -1), Array.isArray(cols[0]) ? [cols[3], cols[2], cols[1], cols[0]] : cols);
  const e = [a, b, c, d, a]; for (let i = 0; i < 4; i++) g.quad(Z(e[i], -1), Z(e[i], 1), Z(e[i + 1], 1), Z(e[i + 1], -1), WH);
}

export function jet() {
  const g = new Geo(), L = 64, R = 3.1;
  // fuselage: radius along x (nose at +L/2), tail cone lifts
  const N = 40, pts = [];
  for (let i = 0; i <= N; i++) {
    const u = i / N, x = lerp(-L / 2, L / 2, u);
    const y = u < .2 ? lerp(1.6, 0, Math.pow(u / .2, .8)) : 0;
    pts.push([x, y, 0]);
  }
  const rad = (u) => u < .2 ? lerp(.55, R, Math.pow(u / .2, .7)) : u > .9 ? R * Math.sqrt(Math.max(.02, 1 - Math.pow((u - .9) / .1, 2))) : R;
  const col = (u, k) => {
    const a = k * Math.PI * 2, s = Math.cos(a);                         // ring frame for a +x axis: side = -cos a (z), up = sin a (y)
    const yc = Math.sin(a);
    if (u > .93 && yc > -.1 && Math.abs(s) < .75) return DARK;          // windshield
    if (u > .18 && u < .9 && Math.abs(yc - .28) < .07) return DARK;     // window band
    if (u > .18 && u < .9 && Math.abs(yc + .12) < .05) return NAVY;     // cheatline
    return yc < -.35 ? BELLY : WH;
  };
  g.mat = [0, .45]; g.tube(pts, rad, 20, col); g.mat = [0, 0];
  g.ball([L / 2 - .2, 0, 0], .56, WH, { seg: 10, rings: 5, from: .0, to: 1 });
  // wings: swept, slight dihedral
  for (const s of [1, -1]) {
    const r0 = 2.4, x0 = 4.5, span = 29, sweep = 15, ch0 = 13, ch1 = 3.2, dh = 2.2;
    slab(g, [x0, -1.4, s * r0], [x0 - ch0, -1.4, s * r0], [x0 - sweep - ch1, -1.4 + dh, s * span], [x0 - sweep, -1.4 + dh, s * span], .5, WH, BELLY);
    // engine under the wing
    const ex = x0 - 4.5, ez = s * 9.5;
    g.mat = [0, .4]; g.cyl([ex + 3.2, -3.6, ez], [ex - 4.4, -3.6, ez], 1.75, 1.35, 14, [.86, .87, .89], { smooth: true }); g.mat = [0, 0];
    g.cyl([ex + 3.25, -3.6, ez], [ex + 3.1, -3.6, ez], 1.5, 1.5, 14, [.12, .13, .15], { cap: true });
    g.box(ex - 1, -2.3, ez, 4.5, 1.6, .4, WH);
    // horizontal tail
    slab(g, [-L / 2 + 8, .9, s * 1.6], [-L / 2 + 3, .9, s * 1.4], [-L / 2 - .6, 1.9, s * 11], [-L / 2 + 2.6, 1.9, s * 11], .35, WH, BELLY);
  }
  // fin: white with a tricolour band and a navy tip
  fin(g, [[-L / 2 + 9, 2.4], [-L / 2 + 1.5, 2.4], [-L / 2 - 3.2, 13.6], [-L / 2 + .6, 13.6]].map(([x, y]) => [x, y, 0]), .45, WH);
  const bandY = [[5.2, 7.0, GRN], [7.0, 8.8, WH], [8.8, 10.6, SAFF]];   // saffron on top
  const finX = (y, front) => front ? lerp(-L / 2 + 9, -L / 2 + .6, (y - 2.4) / 11.2) : lerp(-L / 2 + 1.5, -L / 2 - 3.2, (y - 2.4) / 11.2);
  for (const [y0, y1, c] of bandY) for (const s of [1, -1]) {
    const z = s * .24, p = (x, y) => [x, y, z];
    if (s > 0) g.quad(p(finX(y0, true), y0), p(finX(y0, false), y0), p(finX(y1, false), y1), p(finX(y1, true), y1), c);
    else g.quad(p(finX(y1, true), y1), p(finX(y1, false), y1), p(finX(y0, false), y0), p(finX(y0, true), y0), c);
  }
  // a small navy wheel (chakra) dot in the white band, each side
  for (const s of [1, -1]) { const y = 7.9, x = (finX(y, true) + finX(y, false)) / 2; g.cyl([x, y, s * .2], [x, y, s * .27], .62, .62, 16, NAVY, { cap: true }); }
  const G = new THREE.Group(); G.add(g.mesh(pm()));
  G.userData = { L };
  return G;
}

export function heli() {
  const g = new Geo(), W = [.95, .95, .96], OR = [.98, .42, .06];
  g.mat = [0, .4];
  g.ball([0, 0, 0], 2.2, W, { seg: 14, rings: 8, sy: .78, sz: .72, smooth: true });
  g.ball([1.5, -.25, 0], 1.45, DARK, { seg: 12, rings: 6, sy: .7, sz: .72, from: .05, to: .55, smooth: true });   // canopy
  g.cyl([-1.6, .2, 0], [-9.5, .9, 0], .75, .28, 10, W, { smooth: true });
  g.cyl([-1.2, -.35, 0], [-4.6, .25, 0], .95, .6, 10, OR, { smooth: true });                                      // orange band
  g.mat = [0, 0];
  fin(g, [[-8.4, .7], [-9.9, .7], [-10.6, 3.2], [-9.6, 3.2]].map(([x, y]) => [x, y, 0]), .25, OR);
  slab(g, [-8.2, .9, 0], [-9.2, .9, 0], [-9.2, .9, 1.8], [-8.6, .9, 1.8], .12, W); slab(g, [-8.2, .9, -1.8], [-8.6, .9, -1.8], [-9.2, .9, 0], [-8.2, .9, 0], .12, W);
  for (const s of [1, -1]) { g.cyl([2.2, -2.1, s * 1.2], [-2.4, -2.1, s * 1.2], .1, .1, 6, [.3, .32, .34]); g.cyl([1, -1.3, s * .9], [1, -2.1, s * 1.2], .08, .08, 5, [.3, .32, .34]); g.cyl([-1.4, -1.3, s * .9], [-1.4, -2.1, s * 1.2], .08, .08, 5, [.3, .32, .34]); }
  g.cyl([0, 1.6, 0], [0, 2.3, 0], .3, .25, 8, [.4, .42, .44]);
  const G = new THREE.Group(); G.add(g.mesh(pm()));
  // main rotor: four blades (spun in the shot) and a faint disc for the blur
  const rg = new Geo(); for (let i = 0; i < 4; i++) { rg.at(0, 0, 0, i * Math.PI / 2); rg.box(3.9, 0, 0, 7.6, .06, .42, [.12, .12, .13]); rg.pop(); }
  const rotor = rg.mesh(pm()); rotor.position.set(0, 2.35, 0); G.add(rotor);
  const disc = new THREE.Mesh(new THREE.CircleGeometry(7.8, 48), new THREE.MeshBasicMaterial({ color: 0x222222, transparent: true, opacity: .16, depthWrite: false, side: THREE.DoubleSide }));
  disc.rotation.x = -Math.PI / 2; disc.position.set(0, 2.36, 0); G.add(disc);
  const tg = new Geo(); for (let i = 0; i < 2; i++) { tg.at(0, 0, 0, 0, 0, i * Math.PI); tg.box(0, .8, 0, .05, 1.6, .2, [.12, .12, .13]); tg.pop(); }
  const tail = tg.mesh(pm()); tail.position.set(-9.8, 1.6, .25); G.add(tail);
  G.userData = { rotor, tail };
  return G;
}
