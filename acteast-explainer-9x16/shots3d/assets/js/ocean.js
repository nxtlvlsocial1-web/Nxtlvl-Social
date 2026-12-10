// The open-sea world: a container ship, coast guard cutters, a patrol boat, and the link lines between them.
// Every ship is built bow towards +x with its origin amidships on the waterline.
import * as THREE from "three";
import { Geo, litMat, glowMat, rng, lerp, clamp, mul, mix3, hex, canvasTex } from "./engine.js";

const BOXC = [0x8e2a22, 0x1f4f8f, 0x1a7a78, 0xd96a1d, 0x8c9296, 0xdcdad2, 0x2f7a45, 0xd9b01f, 0x6b2f6b, 0x243447].map(hex);
const pick = (R, a) => a[Math.min(a.length - 1, R() * a.length | 0)];
let plain = null; const pm = () => (plain = plain || litMat());

// hull sections: half breadth b(s), deck height D(s); rows from keel to deck edge
function hullSecs(L, B, D, o) {
  const secs = [], n = o.n || 34, x0 = -L / 2, bowS = o.bow || .3, sternS = o.stern || .1;
  for (let i = 0; i <= n; i++) {
    const u = i / n, x = x0 + L * u;
    let b = B / 2;
    if (u > 1 - bowS) b *= Math.pow(1 - Math.pow((u - (1 - bowS)) / bowS, o.bowPow || 1.9), .85) + .012;
    if (u < sternS) b *= lerp(o.sternW || .72, 1, Math.pow(u / sternS, .7));
    const bowness = clamp((u - (1 - bowS * 1.4)) / (bowS * 1.4)), dk = D + (o.sheer || 0) * bowness * bowness, fl = 1 + (o.flare || 0) * bowness;
    const rake = (o.rake || 0) * bowness * bowness;                    // bow overhang grows with height
    secs.push([[x, -o.draft, 0], [x, -o.draft, b * .8], [x, -o.draft * .45, b * .97], [x + rake * .2, 0, b], [x + rake * .45, o.band, b * lerp(1, fl, .4)], [x + rake, dk, b * fl]]);
  }
  return secs;
}
function hull(g, L, B, D, o) {
  const secs = hullSecs(L, B, D, o), n = secs.length - 1;
  const col = (i, k) => (k < 3 ? o.boot : k === 3 ? o.bandCol || o.boot : o.side);
  g.mat = [0, .35];
  g.loft(secs, col, { flip: true });
  g.loft(secs.map((s) => s.map((p) => [p[0], p[1], -p[2]])), col);
  for (let i = 0; i < n; i++) { const a = secs[i][5], b = secs[i + 1][5]; g.quad([a[0], a[1], -a[2]], [b[0], b[1], -b[2]], [b[0], b[1], b[2]], [a[0], a[1], a[2]], o.deck); }   // deck
  const s0 = secs[0]; for (let k = 0; k < 5; k++) g.quad([s0[k][0], s0[k][1], -s0[k][2]], [s0[k][0], s0[k][1], s0[k][2]], [s0[k + 1][0], s0[k + 1][1], s0[k + 1][2]], [s0[k + 1][0], s0[k + 1][1], -s0[k + 1][2]], k < 3 ? o.boot : o.side);   // transom
  // bulwark line along the deck edge
  for (let i = 0; i < n; i++) for (const sg of [1, -1]) { const a = secs[i][5], b = secs[i + 1][5]; g.quad([a[0], a[1], a[2] * sg], [b[0], b[1], b[2] * sg], [b[0], b[1] + o.bul, b[2] * sg], [a[0], a[1] + o.bul, a[2] * sg], o.bulCol || o.side); }
  g.mat = [0, 0];
  return secs;
}
const deckAt = (secs, x) => { for (let i = 0; i < secs.length - 1; i++) if (x >= secs[i][0][0] && x <= secs[i + 1][0][0]) { const u = (x - secs[i][0][0]) / (secs[i + 1][0][0] - secs[i][0][0]); return [lerp(secs[i][5][1], secs[i + 1][5][1], u), lerp(secs[i][5][2], secs[i + 1][5][2], u)]; } return [secs[0][5][1], secs[0][5][2]]; };

export function cargoShip(seed = 5, pal = {}) {
  const R = rng(seed), g = new Geo(), L = 150, B = 21, D = 7.2;
  const secs = hull(g, L, B, D, { draft: 7, band: 1.3, boot: pal.boot || [.55, .13, .1], side: pal.side || [.07, .12, .2], deck: [.33, .16, .13], bul: 1, sheer: 2.6, flare: .1, rake: 5, bow: .26, stern: .1, n: 40 });
  // containers: bays along the deck
  const cl = 12.2, cw = 2.44, ch = 2.6, nRow = 8, x0 = -40;
  for (let bay = 0; bay < 10; bay++) {
    const bx = x0 + bay * (cl + .7) + (bay > 4 ? 2.5 : 0), [dy, hb] = deckAt(secs, bx + cl / 2);
    const rows = Math.min(nRow, Math.floor((hb * 2 - 1.2) / (cw + .08)));
    if (rows < 2) continue;
    const tiersBase = bay > 7 ? 3 : 5;
    for (let r = 0; r < rows; r++) {
      const tiers = Math.max(2, tiersBase - (R() < .35 ? 1 : 0) - (R() < .12 ? 1 : 0));
      for (let t = 0; t < tiers; t++) {
        const c = mul(mix3(pick(R, BOXC), [.45, .46, .47], .22), .8 + R() * .22), z = (r - (rows - 1) / 2) * (cw + .08);
        g.mat = [0, .3];
        g.box(bx + cl / 2, dy + .25 + ch * (t + .5), z, cl, ch - .06, cw, c, { ao: .18, side: .78, top: mul(c, 1.12) });
        g.mat = [0, 0];
      }
    }
    g.box(bx - .35, dy + 7, 0, .25, 14, rows * (cw + .08) + .4, [.3, .32, .34]);          // lashing bridge
  }
  // superstructure aft
  const sx = -55, [sy] = deckAt(secs, sx), wh = [.9, .9, .87];
  g.box(sx, sy + 9, 0, 11, 18, 19, wh, { ao: .12, side: .92 });
  for (let k = 0; k < 6; k++) { g.mat = [0, .9]; g.box(sx + 5.52, sy + 2.2 + k * 2.8, 0, .1, .9, 17.4, [.1, .15, .2]); g.box(sx, sy + 2.2 + k * 2.8, 9.52, 9.6, .9, .1, [.1, .15, .2]); g.box(sx, sy + 2.2 + k * 2.8, -9.52, 9.6, .9, .1, [.1, .15, .2]); g.mat = [0, 0]; }
  g.box(sx + .5, sy + 19.3, 0, 8, 2.6, 25, wh, { ao: .1 });                              // bridge with wings
  g.mat = [0, .9]; g.box(sx + 4.52, sy + 19.6, 0, .1, 1.2, 24, [.09, .14, .2]); g.mat = [0, 0];
  g.box(sx, sy + 20.75, 0, 9, .3, 26, [.8, .8, .78]);
  g.cyl([sx, sy + 20.9, 0], [sx, sy + 27, 0], .25, .15, 6, [.85, .85, .82]); g.box(sx, sy + 25, 0, .2, .2, 6, [.85, .85, .82]);
  g.box(sx - 8.5, sy + 8, 0, 5, 16, 7, [.16, .18, .22], { ao: .15 }); g.box(sx - 8.5, sy + 12.5, 0, 5.1, 3, 7.1, pal.funnel || [1, .56, .12]);   // funnel
  g.mat = [0, .5]; for (const s of [-1, 1]) g.tube([[sx - 14, sy + 3, s * 7.5], [sx - 11, sy + 3, s * 7.5], [sx - 8.5, sy + 3, s * 7.5]], 1.1, 7, [.98, .42, .06]); g.mat = [0, 0];   // lifeboats
  // forecastle
  const [fy] = deckAt(secs, 66);
  g.cyl([64, fy, 0], [64, fy + 9, 0], .3, .18, 6, [.85, .85, .82]); g.box(62, fy + .6, 3, 2.4, 1.2, 1.6, [.3, .32, .34]); g.box(62, fy + .6, -3, 2.4, 1.2, 1.6, [.3, .32, .34]);
  const G = new THREE.Group(); G.add(g.mesh(pm())); G.userData = { hl: L / 2, hb: B / 2 }; return G;
}

// coast guard cutter. liv: { a: wide stripe colour, b: narrow stripe colour, text, num }
export function cutter(liv) {
  const g = new Geo(), L = 62, B = 9.2, D = 3.9, wh = [.92, .93, .94];
  const o = { draft: 3.2, band: .7, boot: [.16, .18, .22], side: wh, deck: [.42, .45, .47], bul: .7, sheer: 2.3, flare: .22, rake: 4.2, bow: .42, bowPow: 1.6, stern: .12, sternW: .82, n: 40 };
  const secs = hull(g, L, B, D, o);
  // superstructure
  const d0 = D + .0;
  g.box(-2, d0 + 1.6, 0, 26, 3.2, 7.2, wh, { ao: .14, side: .93 });
  g.mat = [0, .9]; for (const s of [1, -1]) g.box(-2, d0 + 2, s * 3.62, 22, .7, .08, [.1, .15, .2]); g.mat = [0, 0];
  g.box(3, d0 + 4.6, 0, 12, 2.8, 6.4, wh, { ao: .1, side: .93 });
  g.box(7, d0 + 7.2, 0, 6.4, 2.5, 7.6, wh, { ao: .08 });                                 // bridge
  g.mat = [0, .9]; g.box(10.22, d0 + 7.45, 0, .08, 1.15, 7.1, [.08, .13, .19]); for (const s of [1, -1]) g.box(7.3, d0 + 7.45, s * 3.82, 5.4, 1.15, .08, [.08, .13, .19]); g.mat = [0, 0];
  g.box(7, d0 + 8.55, 0, 7, .22, 8.2, [.82, .83, .84]);
  // mast and funnel
  for (const [dx, dz] of [[-.5, -.5], [.5, -.5], [-.5, .5], [.5, .5]]) g.cyl([4 + dx, d0 + 8.6, dz], [4 + dx * .2, d0 + 15, dz * .2], .09, .06, 4, [.8, .81, .82]);
  g.box(4, d0 + 12, 0, 1.6, .12, 3.2, [.8, .81, .82]); g.ball([4, d0 + 15.4, 0], .7, [.93, .93, .93], { seg: 8, rings: 5 });
  g.box(-5, d0 + 5.3, 0, 3.4, 4.4, 3, wh, { ao: .12 }); g.box(-5, d0 + 6.6, 0, 3.46, 1.1, 3.06, liv.a); g.box(-5, d0 + 7.7, 0, 3, .5, 2.6, [.12, .13, .15]);
  // gun forward, RHIB aft of the house, helideck
  const [fy] = deckAt(secs, 19);
  g.cyl([19, fy, 0], [19, fy + .9, 0], 1.1, .95, 8, [.62, .66, .68], { cap: true }); g.cyl([19.6, fy + .7, 0], [22.6, fy + 1.1, 0], .12, .09, 5, [.3, .32, .34]);
  g.mat = [0, .5]; g.tube([[-15.5, d0 + 1.5, 2.7], [-12.5, d0 + 1.5, 2.7], [-10.6, d0 + 1.5, 2.7]], .62, 7, [.98, .42, .06]); g.mat = [0, 0];
  g.box(-13, d0 + 2.6, 3.4, .12, 2.6, .12, [.5, .52, .54]);
  for (let i = 0; i <= 10; i++) for (const s of [1, -1]) g.box(-29.5 + i * 1.25, d0 + .5, s * 3.9, .05, 1, .05, [.75, .76, .77]);
  const G = new THREE.Group(); G.add(g.mesh(pm()));
  // helideck marking, hull stripes and lettering as textures
  const hg = new Geo(), ht = canvasTex(256, 256, (c) => { c.fillStyle = "#5d6468"; c.fillRect(0, 0, 256, 256); c.strokeStyle = "#f2efe2"; c.lineWidth = 12; c.beginPath(); c.arc(128, 128, 96, 0, 7); c.stroke(); c.fillStyle = "#f2efe2"; c.font = "800 130px 'Barlow Condensed', sans-serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("H", 128, 138); });
  hg.quad([-29.6, d0 + .06, 3.7], [-18.4, d0 + .06, 3.7], [-18.4, d0 + .06, -3.7], [-29.6, d0 + .06, -3.7], [1, 1, 1], { uv: [[0, 0], [1, 0], [1, 1], [0, 1]] });
  G.add(hg.mesh(litMat({ map: ht })));
  const css = (c) => `rgb(${c.map((v) => Math.round(v * 255)).join(",")})`;
  const tex = canvasTex(2048, 256, (c, w, h) => {
    const hh = h / 2;
    for (const [row, flip] of [[0, false], [1, true]]) {
      c.save(); c.translate(0, row * hh);
      c.fillStyle = "#ebedef"; c.fillRect(0, 0, w, hh);
      const X = (u) => (flip ? w - u * w : u * w), sgn = flip ? -1 : 1;   // u = 0 stern .. 1 bow
      const stripe = (u0, wd, col) => { c.fillStyle = col; c.beginPath(); c.moveTo(X(u0) - sgn * 30, hh); c.lineTo(X(u0 + wd) - sgn * 30, hh); c.lineTo(X(u0 + wd) + sgn * 46, 0); c.lineTo(X(u0) + sgn * 46, 0); c.fill(); };
      stripe(.665, .042, css(liv.a)); stripe(.712, .013, css(liv.b));
      c.fillStyle = css(liv.b); c.font = "800 72px 'Barlow Condensed', sans-serif"; c.textBaseline = "middle"; c.textAlign = "center";
      c.fillText(liv.text || "COAST GUARD", X(.4), hh * .52); c.font = "800 62px 'Barlow Condensed', sans-serif"; c.fillText(liv.num || "71", X(.82), hh * .5);
      c.restore();
    }
  });
  const sgm = new Geo(), n = secs.length - 1;
  for (const sg of [1, -1]) for (let i = 0; i < n; i++) {
    const a = secs[i], b = secs[i + 1], e = .04 * sg, v0 = sg > 0 ? 0 : .5, v1 = v0 + .5;
    // texture v runs top to bottom in the canvas: deck edge = row top
    const P = (s, k) => [s[k][0], s[k][1], s[k][2] * sg + e];
    sgm.quad(P(a, 4), P(b, 4), P(b, 5), P(a, 5), [1, 1, 1], { uv: [[i / n, 1 - v1], [(i + 1) / n, 1 - v1], [(i + 1) / n, 1 - v0], [i / n, 1 - v0]] });
  }
  sgm.mat = [0, .35];
  G.add(sgm.mesh(litMat({ map: tex })));
  // radar bar (rotates)
  const rg = new Geo(); rg.box(0, 0, 0, 3.4, .22, .4, [.85, .86, .87]);
  const radar = rg.mesh(pm()); radar.position.set(7, d0 + 9.3, 0); G.add(radar);
  const pg = new Geo(); pg.cyl([7, d0 + 8.6, 0], [7, d0 + 9.2, 0], .18, .14, 5, [.7, .71, .72]); G.add(pg.mesh(pm()));
  G.userData = { hl: L / 2, hb: B / 2, radar }; return G;
}

// fast patrol boat (rigid inflatable), 9 m
export function patrolBoat() {
  const g = new Geo(), or = [.98, .42, .06], Lh = 4.4, Bh = 1.3, r = .42, path = [];
  for (let i = 0; i <= 8; i++) path.push([-Lh + (Lh + 1.2) * i / 8, .55, -Bh]);
  for (let i = 1; i <= 7; i++) { const a = -Math.PI / 2 + Math.PI * i / 8; path.push([1.2 + Math.cos(a) * 3.2, .55 + Math.pow(Math.cos(a), 2) * .5, Math.sin(a) * Bh]); }
  for (let i = 0; i <= 8; i++) path.push([1.2 - (Lh + 1.2) * i / 8, .55, Bh]);
  g.mat = [0, .5]; g.tube(path, r, 8, or);
  g.quad([-Lh, .3, -Bh], [4, .3, -Bh * .4], [4, .3, Bh * .4], [-Lh, .3, Bh], [.32, .34, .36]);
  g.box(-.6, 1.15, 0, 1.5, 1.5, 1.3, [.9, .91, .92], { ao: .15 }); g.mat = [0, .9]; g.box(.17, 1.6, 0, .06, .5, 1.2, [.08, .13, .19]); g.mat = [0, 0];
  g.box(-.6, 2.0, 0, 1.9, .08, 1.6, [.2, .22, .25]); g.cyl([-1, 2, 0], [-1, 3.1, 0], .05, .04, 4, [.7, .7, .7]);
  g.box(-Lh - .3, .9, .5, .5, .8, .45, [.08, .08, .09]); g.box(-Lh - .3, .9, -.5, .5, .8, .45, [.08, .08, .09]);
  for (const [x, z] of [[-2.2, .4], [-2.2, -.4], [1.4, 0]]) { g.box(x, 1.05, z, .34, .7, .4, [1, .45, .08]); g.ball([x, 1.6, z], .18, [.9, .9, .88], { seg: 6, rings: 4 }); }
  const G = new THREE.Group(); G.add(g.mesh(pm())); G.userData = { hl: 4.6, hb: 1.5 }; return G;
}

// ---------------------------------------------------------------- link lines and pings between ships (unlit, additive)
export function linkLine(n = 40) {
  const pos = new Float32Array(n * 6 * 3), aA = new Float32Array(n * 6), g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("aA", new THREE.BufferAttribute(aA, 1));
  const m = new THREE.Mesh(g, glowMat([.22, .9, .82], 1)); m.frustumCulled = false; m.renderOrder = 30;
  // a to b: an arc of dashes, drawn up to fraction k, with a bright pulse running along it
  m.userData.set = (a, b, k, t, cam, lift = 9, width = .5) => {
    const up = new THREE.Vector3(), side = new THREE.Vector3(), p0 = new THREE.Vector3(), p1 = new THREE.Vector3(), tg = new THREE.Vector3();
    const P = (u, out) => out.set(lerp(a.x, b.x, u), lerp(a.y, b.y, u) + Math.sin(Math.PI * u) * lift, lerp(a.z, b.z, u));
    for (let i = 0; i < n; i++) {
      const u0 = i / n, u1 = (i + .62) / n; P(u0, p0); P(u1, p1);
      tg.copy(p1).sub(p0).normalize(); up.copy(cam.position).sub(p0).normalize(); side.copy(tg).cross(up).normalize().multiplyScalar(width);
      const on = u1 <= k ? 1 : 0, pulse = Math.exp(-Math.pow(((u0 - t * .9) % 1 + 1) % 1 - .5, 2) * 60) * 1.6;
      const al = on * (.32 + pulse * .5), o = i * 18, q = [[p0, -1], [p1, -1], [p1, 1], [p0, -1], [p1, 1], [p0, 1]];
      q.forEach(([p, s], j) => { pos[o + j * 3] = p.x + side.x * s; pos[o + j * 3 + 1] = p.y + side.y * s; pos[o + j * 3 + 2] = p.z + side.z * s; aA[i * 6 + j] = al; });
    }
    g.attributes.position.needsUpdate = true; g.attributes.aA.needsUpdate = true;
  };
  return m;
}
export function pingRing(seg = 48) {
  const g = new Geo();
  const geo = new THREE.RingGeometry(.94, 1, seg); geo.rotateX(-Math.PI / 2);
  const a = new Float32Array(geo.attributes.position.count).fill(1); geo.setAttribute("aA", new THREE.BufferAttribute(a, 1));
  const m = new THREE.Mesh(geo, glowMat([.22, .9, .82], 1)); m.frustumCulled = false; m.renderOrder = 29; return m;
}
