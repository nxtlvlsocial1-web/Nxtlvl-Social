// The cut: one shape carries each shot into the next. Nothing cuts hard.
import { T, frame, canvas, E, seg, clamp, lerp, W, H, place } from './engine.js';
import * as S from './scenes.js'; import * as N from './more.js'; import * as O from './open.js'; import * as L from './logos.js'; const C = S.C, full = [W / 2, H / 2, W / 2 + 80, H / 2 + 80], col = c => new T.Color(c);
/** from, to: functions giving [centre x, centre y, half width, half height]. fill: the colour it wears on the way (two for a change of colour). solid: it is that colour from the start. hold: it keeps the colour to the end. */
const M = [
  { t: [2.4, 3.75], a: S.helloS, b: S.sayS, from: t => S.stepOf(S.helloPose(t)), to: t => place(S.sayS.view(t), S.sayS.box), r: [27, 32], fill: [C.p, C.p], solid: 1, clear: [.56, .98] },
  { t: [6.02, 7.35], a: S.sayS, b: S.radarS, from: t => place(S.sayS.view(t), S.sayS.send), to: () => [960, 540, 1180, 1180], r: [60, 1180], fill: [C.w, C.t], solid: 1, clear: [.1, .62], edge: C.t, out: [.25, .7], in: [1, 1] },
  { t: [8.62, 9.52], a: S.radarS, b: S.cardS, from: t => S.pillar(t), to: t => place(S.cardS.view(t), S.cardS.card), r: [4, 29], fill: [C.t, C.t], solid: 1, out: [.1, .8], in: [.1, .8], clear: [.62, .98] },
  { t: [9.92, 10.72], a: S.cardS, b: S.scriptS, from: t => place(S.cardS.view(t), S.cardS.make), to: t => S.caret(t), r: [38, 8], fill: [C.w, C.y], solid: 1, hold: 1, out: [0, .7], in: [.22, .7], last: 10.92 },
  { t: [12.95, 13.55], a: S.scriptS, b: S.editS },
  { t: [15.1, 16.4], a: S.editS, b: S.wallS, from: t => place(S.editS.view(t), S.editS.phone), to: t => S.strip(t), r: [20, 20], melt: [.1, .27], out: [0, .2], in: [.2, .45] },
  { t: [18.35, 19.65], a: S.wallS, b: S.yesS, from: t => S.strip(t), to: t => place(S.yesS.view(t), S.yesS.video), r: [20, 22], melt: [.72, 1], out: [0, .4], in: [.5, .95] },
  { t: [22.95, 24.2], a: S.yesS, b: S.planS, from: () => full, to: t => place(S.planS.view(t), S.planS.first, 10), r: [60, 15], fill: [C.g, C.b], solid: 1, back: 1, clear: [.55, 1] },
  { t: [25.65, 26.9], a: S.planS, b: S.repliesS, from: t => place(S.planS.view(t), S.planS.last, 10), to: t => place(S.repliesS.view(t), S.repliesS.row), r: [15, 18], fill: [C.b, C.p, '#F7F5F8'], clear: [.56, .98] },
  { t: [28.52, 29.75], a: S.repliesS, b: S.leadsS, from: t => place(S.repliesS.view(t), S.repliesS.send), to: t => place(S.leadsS.view(t), S.leadsS.from), r: [34, 20], fill: [C.w, C.p], solid: 1, clear: [.68, .99], out: [0, .3], in: [.38, .8] },
  { t: [31.55, 32.75], a: S.leadsS, b: S.creatorsS, from: t => place(S.leadsS.view(t), S.leadsS.to), to: t => place(S.creatorsS.view(t), S.creatorsS.row), r: [20, 4], fill: [C.p, C.p], clear: [.56, .98] },
  { t: [33.65, 34.75], a: S.creatorsS, b: S.skillsS, from: t => place(S.creatorsS.view(t), S.creatorsS.row), to: () => full, r: [20, 40], fill: [C.y, C.y], out: [1, 1], in: [1, 1], clear: [.5, .95] },
  { t: [35.7, 36.85], a: S.skillsS, b: S.resultsS, from: () => S.BAND, to: () => full, r: [0, 0], fill: [C.k, C.k], solid: 1, out: [1, 1], in: [1, 1], clear: [.04, .36] },
  { t: [39.54, 39.95], a: S.resultsS, b: S.endS }];
const ON = [[0, S.helloS], [2.4, S.sayS], [6.02, S.radarS], [8.62, S.cardS], [9.92, S.scriptS], [12.95, S.editS], [15.1, S.wallS], [18.35, S.yesS], [22.95, S.planS], [25.65, S.repliesS], [28.52, S.leadsS], [31.55, S.creatorsS], [33.65, S.skillsS], [35.7, S.resultsS], [39.54, S.endS]];
const mixBox = (a, b, k, q) => [lerp(a[0], b[0], k), lerp(a[1], b[1], q), lerp(a[2], b[2], k), lerp(a[3], b[3], q)];
function first(t) { const m = M.find(x => t >= x.t[0] && t < (x.last ?? x.t[1])); if (!m) { let a; for (const [s, c] of ON) if (t >= s) a = c; return { a }; }
  return carry(m, t); }
function carry(m, t) { const u = seg(t, ...m.t), o = { a: m.a, b: m.b }; if (!m.from) { o.ob = E.sine(u); o.oa = 1 - o.ob; S.live.box = null; return o; }
  const k = E.move(u), q = E.move(clamp(u * 1.06 - .03)); o.box = mixBox(m.from(t), m.to(t), k, q); o.r = Math.min(lerp(m.r[0], m.r[1], k), o.box[2], o.box[3]); S.live.box = o.box; o.oa = m.back ? 0 : 1 - E.sine(seg(u, ...(m.out ?? [.02, .42]))); o.ob = m.back ? 1 : E.sine(seg(u, ...(m.in ?? [.4, .88]))); if (m.out?.[0] === 1) o.oa = 1; if (m.in?.[0] === 1) o.ob = 0;
  if (m.fill) { const c = m.clear ?? [.5, .95], up = m.solid ? 1 : E.sine(seg(u, 0, .16)); o.fa = m.hold ? 1 : up * (1 - E.sine(seg(u, ...c))); o.pi = m.back ? (u > c[0] ? 1 : 0) : m.solid || u > .16 ? 1 : 0; if (m.back) o.fa *= E.sine(seg(u, .06, .36)); o.fill = m.fill[2] ? col(m.fill[0]).lerp(col(m.fill[2]), E.sine(seg(u, .14, .4))).lerp(col(m.fill[1]), E.sine(seg(u, .44, .7))) : col(m.fill[0]).lerp(col(m.fill[1]), E.sine(seg(u, .15, .7))); } else { o.fa = 0; o.pi = E.sine(seg(u, ...m.melt)); }
  if (m.edge) { o.edge = col(m.edge); o.ea = E.sine(seg(u, .1, .35)) * (1 - E.sine(seg(u, .6, .95))); } return o; }
/** The third cut, 60 seconds: a new opening and the wall of logos take the place of the first 6.4 seconds of the second cut, and everything after them comes 8 seconds later. Times inside the older scenes stay as they were. */
const IN = { t: [5.9, 6.85], a: O.openS, b: L.logosS, from: t => S.stepOf(O.openPose(t)), to: t => L.claudeBox(t), r: [27, 30], fill: [C.p, '#F7F5F8'], solid: 1, clear: [.5, .9], out: [.02, .5], in: [.3, .85] };
const OUT = { t: [14.4, 15.55], a: L.logosS, b: S.sayS, from: t => L.instaBox(t), to: t => place(S.sayS.view(t - 12), S.sayS.box), r: [30, 32], fill: [C.p, C.y], clear: [.36, .8], out: [.02, .3], in: [.26, .7] };
const old = t => t < 20.4 ? { ...first(t - 4), ta: t - 4, tb: t - 4 } : t < 26.35 ? { a: N.looksS, ta: t, tb: t } : { ...first(t - 8), ta: t - 8, tb: t - 8 };
export function plan(t) { if (t < 5.9) return { a: O.openS }; if (t < 6.85) return carry(IN, t); if (t < 14.4) return { a: L.logosS }; if (t < 15.75) return { ...carry(OUT, t), tb: t - 12 }; return old(t - 8); }
await Promise.all(['850 100px Archivo', '800 100px Archivo', '780 100px Archivo', '600 30px Geist'].map(f => document.fonts.load(f))); await L.ready;
window.shot = async (f, o) => { await frame(f, plan, o); return canvas.toDataURL('image/jpeg', o?.q ?? .95); }; window.ready = true;
