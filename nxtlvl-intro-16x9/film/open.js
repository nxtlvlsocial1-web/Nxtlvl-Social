// The opening: the climber runs up the work, one job on every beat, leaps, and lands as the logo.
import { T, W, H, E, F, Scene, clamp, lerp, seg, mv, rnd, font, line, set } from './engine.js';
import { C, face, stepOf, faces, unit, tint, view, mix3, at, tcam, climber, headline, HOME } from './scenes.js';

const JOBS = [['Ideas', C.t], ['Scripts', C.y], ['Reels', C.o], ['Calendar', C.b], ['Replies', '#8CE6A0'], ['Leads', C.p]], BW = 3.7, RISE = 1.5, DEEP = 3.4, TALL = 26, K = 2.7 / 368, BEAT = .5, OFF = 3.02, ON = 4.0;
const land = i => i * BEAT, dark = ['#3A3A44', '#26262D', '#1A1A20'];
/** Where the climber is: on the ground for a blink, in the air for most of the beat, flat when it lands. */
const run = t => { const n = clamp(Math.floor(t / BEAT + 1e-6), 0, 5), u = n < 5 ? (t - n * BEAT) / BEAT : 0, a = seg(u, .2, 1), hit = t - land(n), q = n || t > .02 ? Math.exp(-Math.max(0, hit) / .07) * .9 * (n ? 1 : 0) : 0, crouch = n < 5 ? E.sine(seg(u, .02, .2)) * (1 - E.sine(seg(u, .2, .34))) : E.sine(seg(t, OFF - .3, OFF - .13)) * (1 - E.sine(seg(t, OFF - .11, OFF)));
  return { x: (n + E.lin(a)) * BW, y: (n + a) * RISE + Math.sin(a * Math.PI) * 1.25, q: q + crouch * .8 - Math.sin(a * Math.PI) * .3, turn: lerp(.42, 0, E.soft(seg(t, 2.0, 2.9))) }; };
/** The camera goes up at one even speed and comes to rest under the leap. */
const cam3 = (cam, t) => { const v = t < 2 ? t / BEAT : 4 + 2 * clamp(t - 2) - clamp(t - 2) ** 2, k = E.soft(seg(t, .6, 2.95)), x = v * BW, y = v * RISE, p = mix3([x - 4.7, y + 3.05, 11.6], [x - .35, y + .8, 12.6], k), l = mix3([x + .55, y + .42, 0], [x - .35, y + .8, 0], k); view(cam, p, l, 36); };
const word = (s, c) => { const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 480; const g = cv.getContext('2d'); font(g, F.big(200), -6); const z = Math.min(330, 200 * 960 / g.measureText(s).width); font(g, F.big(z), -.03 * z); g.fillStyle = c; g.textBaseline = 'alphabetic'; g.fillText(s, 32, 30 + z * .74); const tx = new T.CanvasTexture(cv); tx.anisotropy = 8; tx.generateMipmaps = true; tx.minFilter = T.LinearMipmapLinearFilter; return tx; };
const plane = (tx) => { const m = new T.Mesh(new T.PlaneGeometry(BW * .94, BW * .94 * 480 / 1024), new T.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false })); return m; };

/** The logo after the landing: a slow push in, a second hop on the beat, and it makes room for the next shot. */
export const openPose = t => { const z = 1 + .05 * E.sine(seg(t, 3.9, 7)); return { x: 960 + (HOME.x - 960) * z - 200 * E.away(seg(t, 5.9, 6.9)), y: HOME.y, s: HOME.s * z }; };
const BARS = Array.from({ length: 16 }, (_, i) => [C.t, C.y, C.o, C.b, '#8CE6A0', C.p][(i * 5 + 2) % 6]);
/** The landing sends a wave through a row of blocks at the foot of the picture. */
const splash = (g, t, t0, size) => { const u = t - t0; if (u < 0 || u > 1.5) return; const w = W / BARS.length; BARS.forEach((c, i) => { const d = Math.abs((i + .5) * w - 420) / W, v = u - d * .42; if (v <= 0) return; const h = size * (1 - d * .45) * Math.sin(Math.min(1, v / .62) * Math.PI) * (.72 + .28 * rnd(i + 3)); if (h < 1) return; g.fillStyle = c; g.fillRect(Math.round(i * w), H - h, Math.ceil(w) + .5, h + 2); }); };
let from = null;
export const openS = new Scene('open', function (t, g, s, cam) { const P = this.p;
  if (!P.b) { P.b = JOBS.map(([n, c], i) => { const m = new T.Mesh(unit, faces(...dark)); s.add(m); const dim = plane(word(n, '#' + new T.Color(c).multiplyScalar(.52).getHexString())), ink = plane(word(n, '#0D0D0F')); s.add(dim, ink); return { m, dim, ink, c }; }); P.far = Array.from({ length: 12 }, (_, i) => { const m = new T.Mesh(unit, faces('#1D1D22', '#151519', '#111114')); s.add(m); return m; }); P.more = [-3, -2, -1, 6, 7, 8].map(i => { const m = new T.Mesh(unit, faces(...dark)); m.userData.i = i; s.add(m); return m; }); P.c = climber(); s.add(P.c); }
  this.only2d = t > 3.95; if (!this.only2d) { cam3(cam, Math.min(t, 3));
    const gone = i => 24 * E.away(seg(t, OFF + .02 + Math.abs(5 - i) * .035, OFF + .62 + Math.abs(5 - i) * .035)), put = (m, i, z = 0, w = BW, r = RISE) => { m.scale.set(w * .985, TALL, DEEP); m.position.set(i * w, i * r - TALL - gone(i), z); };
    P.b.forEach((b, i) => { const u = t - land(i), on = i ? E.out(seg(u, 0, .22)) : 1, dip = i && u > 0 ? -.16 * Math.exp(-u / .09) * Math.cos(u * 16) : 0; put(b.m, i); b.m.position.y += dip; const L = (d, f) => new T.Color(b.c).multiplyScalar(lerp(d, f, on)); tint(b.m, L(.34, 1.12), L(.23, .96), L(.14, .52)); for (const [p, o] of [[b.dim, 1 - on], [b.ink, on]]) { p.position.set(i * BW, i * RISE - .98 + dip - gone(i), DEEP / 2 + .012); p.material.opacity = o; p.visible = o > .01; } });
    P.more.forEach(m => put(m, m.userData.i)); P.far.forEach((m, i) => { put(m, i - 3, -9, 4.6, 2.05); m.position.y += 1.2; });
    const c = run(t); P.c.visible = t < OFF; P.c.position.set(c.x - .1, c.y, .35); P.c.scale.set(K * (1 + c.q * .16), K * (1 - c.q * .2), K); P.c.rotation.y = c.turn; }
  if (t >= OFF) { if (!from) { cam3(tcam, 3); const c = run(OFF), [x0, y0] = at(tcam, new T.Vector3(c.x - .1, c.y, .8)), [, y1] = at(tcam, new T.Vector3(c.x - .1, c.y + 368 * K, .8)); from = { x: x0, y: (y0 + y1) / 2, s: (y0 - y1) / 368 }; }
    splash(g, t, ON - .02, 250); splash(g, t, 5.0, 120);
    const k = E.soft(seg(t, OFF, ON)), a = Math.sin(seg(t, OFF, ON) * Math.PI), to = openPose(Math.max(t, ON)), hop = E.sine(seg(t, 4.66, 4.84)) - E.soft(seg(t, 4.84, 5.0)), hit = (x, w) => E.sine(seg(t, x - .04, x + .03)) * Math.exp(-Math.max(0, t - x - .03) / w), blink = Math.max(0, 1 - Math.abs(t - 5.45) / .09);
    const p = t < ON ? { x: lerp(from.x, to.x, k), y: lerp(from.y, to.y, k) - a * 185, s: lerp(from.s, to.s, k) } : to; face(g, p, { hop: hop * 58, sq: (t < ON ? -a * .5 : 0) + hit(ON, .1) * 1.25 + hit(5.0, .09) * .7 - hop * .25, blink: Math.min(1, blink) * .95, lx: mv(t, 0, [4.1, 4.5, 9], [5.4, 5.75, 0]), ly: mv(t, 0, [3.1, 3.4, 12], [3.8, 4.1, 0], [5.4, 5.75, 9]), step: t < 5.9 ? 1 : 0 });
    const z = 1 + .05 * E.sine(seg(t, 3.9, 7)); g.save(); g.translate(960, 540); g.scale(z, z); g.translate(-960, -540); set.kern = true; headline(g, t, 3.47, 5.84); set.kern = false; g.restore(); } });
