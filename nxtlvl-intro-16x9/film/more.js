// Two scenes added after the owner's first look: the AI tools it works with, and the edit looks at full size.
import { T, W, H, X, Y, E, F, Pic, Scene, aim, clamp, lerp, seg, mv, font, fit, letters, line, rr } from './engine.js';
import { C, wallP, WALL } from './scenes.js';
const say = (g, parts, x, y, size, t, t0, t1, o = {}) => line(g, parts, x, y, size, t - t0, { out: t1 == null ? null : t1 - t0, ...o });

// ---- works with: a wheel of names turns through one coloured shape
const NAMES = ['Qwen', 'Mistral', 'Codex', 'Claude', 'Gemini', 'ChatGPT', 'Cursor', 'DeepSeek', 'Ollama'], INK = [C.p, C.p, C.p, C.p, C.b, C.t, C.y, C.y, C.y].map(c => new T.Color(c)), SZ = 158, PX = 1010, PITCH = 224, PH = 206;
const PALE = new T.Color('#F7F5F8'), wide = new Map(), meter = new OffscreenCanvas(8, 8).getContext('2d'), wid = i => { const n = NAMES[i]; if (!wide.has(n)) { font(meter, F.big(SZ), -.03 * SZ); wide.set(n, meter.measureText(n).width + .03 * SZ + 96); } return wide.get(n); };
const pos = t => mv(t, 3, [4.3, 4.94, 4], [4.8, 5.44, 5], [5.3, 5.94, 6]), mixAt = (p, f) => { const a = clamp(Math.floor(p), 0, NAMES.length - 2); return f(a, a + 1, p - a); };
export const pill = t => { const w = mixAt(pos(t), (a, b, k) => lerp(wid(a), wid(b), k)); return [PX + w / 2, 540, w / 2, PH / 2]; };
export const pillInk = t => mixAt(pos(t), (a, b, k) => a === 3 && b === 4 ? (k < .5 ? INK[a].clone().lerp(PALE, k * 2) : PALE.clone().lerp(INK[b], k * 2 - 1)) : INK[a].clone().lerp(INK[b], k)); // pink to blue goes over near-white, never over purple
export const withS = new Scene('with', function (t, g) { this.only2d = true; const p = pos(t), b = pill(t), on = E.sine(seg(t, 2.95, 3.6)) * (1 - E.sine(seg(t, 5.95, 6.35))), x = PX + 48, base = 540 + SZ * .36;
  const names = (c, o) => NAMES.forEach((n, i) => { const d = i - p; if (!n || Math.abs(d) > 3) return; g.globalAlpha = o * (o < 1 ? Math.max(.25, 1 - Math.abs(d) * .28) : 1); letters(g, n, x, base + d * PITCH + (o < 1 ? (1 - E.out(seg(t, 2.9 + Math.abs(d) * .06, 3.8))) * 90 * Math.sign(d || 1) : 0), SZ, { color: c }); g.globalAlpha = 1; });
  if (on > 0) names('#6E6E78', on * .999);
  if (t >= 3.3) { rr(g, b[0] - b[2], b[1] - b[3], b[2] * 2, b[3] * 2, 46, C.k); rr(g, b[0] - b[2], b[1] - b[3], b[2] * 2, b[3] * 2, 46, '#' + pillInk(t).getHexString()); g.save(); g.beginPath(); g.roundRect(b[0] - b[2], b[1] - b[3], b[2] * 2, b[3] * 2, 46); g.clip(); if (t < 4.3) say(g, [['Claude', C.k]], x, base, SZ, t, 3.2, null, { dur: .6, stagger: .02 }); else if (t < 5.98) names(C.k, 1); else say(g, [['Cursor', C.k]], x, base, SZ, t, 0, 5.98); g.restore(); }
  // only Claude has been tried, so only Claude gets "Works"; the word turns to "Soon" with the wheel
  font(g, F.big(SZ), -.03 * SZ); const wx = 120 + g.measureText('Works ').width, sx = wx - g.measureText('Soon ').width;
  say(g, [['Works', C.w]], 120, base, SZ, t, 2.75, 4.28, { dur: .8 }); say(g, [['with', C.w]], wx, base, SZ, t, 2.834, 5.98, { dur: .8 }); say(g, [['Soon', C.w]], sx, base, SZ, t, 4.52, 5.98, { dur: .55 });
  const a = E.sine(seg(t, 3.4, 3.9)) * (1 - E.sine(seg(t, 5.9, 6.25))); if (a > 0) { g.globalAlpha = a * .9; font(g, F.ui(34, 550)); g.fillStyle = C.w; g.textBaseline = 'alphabetic'; g.fillText('Claude first. The others are coming.', 120, 1010); g.globalAlpha = 1; } });

// ---- the looks, each one filling the picture, then back to the wall
const START = { tea: 135, bath: 84, chai: 138, gym: 150, toy: 138, oil: 168 }, LAST = { tea: 485, bath: 395, chai: 474, gym: 449, toy: 419, oil: 395 }, pic = (n, k) => `/cap/st/${n}/${clamp(Math.floor(k), 0, LAST[n])}.jpg`;
/** block: which column holds the name. films: what the other two show, and from which frame; a third number holds the first shot until the clip has landed. */
const LOOKS = [
  { at: 20.78, block: 0, bg: '#0F3B2C', ink: ['#F4EFE2', '#F6C95C'], text: ['One', 'light.'], films: [['tea', 214], ['chai', 322]] },
  { at: 21.78, block: 2, bg: '#F2571F', ink: ['#0D0D0F', '#FFFFFF'], text: ['On', 'every', 'beat.'], films: [['gym', 69.6, 75], ['gym', 150]] },
  { at: 22.78, block: 1, bg: '#F3EBDD', ink: ['#0D0D0F', '#D92B23'], text: ['Cut', 'and', 'paste.'], films: [['toy', 14], ['toy', 221, 222]] },
  { at: 23.78, block: 0, bg: '#F0C4AE', ink: ['#3B2A23', '#1E3F66'], text: ['One day', 'of light.'], films: [['bath', 14], ['bath', 232]] }], BACK = 24.72, GO = [...LOOKS.map(l => l.at), BACK], DIR = [1, -1, 1];
const turn = (t, c) => GO.reduce((s, a) => s + E.move(seg(t, a + c * .07, a + c * .07 + .76)), 0);
export const looksS = new Scene('looks', function (t, g, s, cam) { aim(cam); const P = this.p; P.b ??= WALL.map(([n, i]) => { const q = new Pic(); q.n = n; q.i = i; s.add(q); return q; }); P.c ??= LOOKS.map(() => [0, 1, 2].map(() => { const q = new Pic(); q.renderOrder = 8; s.add(q); return q; }));
  const late = t > 23, old = late ? t - 8 : t - 4, p = wallP(old), e = E.soft(seg(t, 20.44, 21.1)) * (1 - E.soft(seg(t, 24.72, 25.6))), R = Math.round;
  const col = c => ({ x: lerp(960 + p.g + (c - 1) * p.pitch, 320 + c * 640, e), y: lerp(p.y, 540, e), w: lerp(p.w, 640, e), h: lerp(p.h, 1138, e), r: 20 * (1 - e) });
  P.b.forEach(q => { const c = q.i + 1, k = (old - 15.1) * 30 + (q.i === 0 ? 0 : 4) + START[q.n]; if (c >= 0 && c < 3) { const m = col(c), off = ((late ? 5 : 0) - turn(t, c)) * DIR[c] * (m.h + 18 * (1 - e)); q.set(pic(q.n, k), { w: m.w, h: m.h, x: X(m.x), y: Y(m.y + off), r: m.r, o: Math.abs(off) < 1120 ? 1 : 0 }); } else { const x = 960 + p.g + q.i * p.pitch + Math.sign(q.i) * e * 260; q.set(pic(q.n, k), { w: p.w, h: p.h, x: X(x), y: Y(p.y), r: 20, o: e > .97 ? 0 : 1 }); } });
  LOOKS.forEach((l, j) => { let f = 0; [0, 1, 2].forEach(c => { const q = P.c[j][c], m = col(c), off = (j + 1 - turn(t, c)) * DIR[c] * m.h, show = Math.abs(off) < m.h - 1, film = c === l.block ? null : l.films[f++]; if (!show) { q.visible = false; return; }
    const o = j === 3 ? 1 - E.sine(seg(t, 24.98, 25.26)) : 1; if (film) { const z = 1.05 - .05 * E.sine(seg(t, l.at, l.at + 1.7)), v = 1 / z; q.set(pic(film[0], Math.max(film[2] ?? 0, film[1] + (t - l.at) * 30)), { crop: [(1 - v) / 2, (1 - v) / 2, v, v], w: m.w + .6, h: m.h, x: X(m.x), y: Y(m.y + off), r: m.r, o }); return; }
    q.set(null, { w: m.w + .6, h: m.h, x: X(m.x), y: Y(m.y + off), r: m.r, o, tint: l.bg, flat: 1 }); const size = Math.min(...l.text.map(w => fit(g, w, 524, { max: 212 }))), n = l.text.length, lh = size * .94; g.save(); g.globalAlpha = o; g.beginPath(); g.rect(m.x - m.w / 2, m.y + off - m.h / 2, m.w, m.h); g.clip(); l.text.forEach((w, i) => say(g, [[w, l.ink[i === n - 1 ? 1 : 0]]], m.x - 264, 540 + off + size * .36 + (i - (n - 1) / 2) * lh, size, t, l.at + .2 + i * .06, null, { dur: .7, stagger: .016 })); g.restore(); }); });
  say(g, [['No two ', C.w], ['alike.', C.o]], 120, 214, 184, t, 25.14, 26.3); });
