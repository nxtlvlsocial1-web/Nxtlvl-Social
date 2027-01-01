// The tools it works with and the channels it plans for, as one wall: Claude first, then ten marks, then five channels. Every mark is the owner's own or the simple-icons drawing, never bent and never given another colour than black, white or its own.
import { T, W, H, E, F, Scene, clamp, lerp, seg, mv, font, fit, line, rr } from './engine.js';
import { C } from './scenes.js';
const SNOW = '#F7F5F8', INK = '#0D0D0F', img = new Map();
const AI = [[['OpenAI', 'si-openai', C.t, 1, 1], ['Gemini', 'si-gemini', C.b, 1, 1], ['Claude', 'claude-spark-clay', SNOW, 1, 1], ['Mistral', 'si-mistral', C.o, 1, 1], ['DeepSeek', 'si-deepseek-color', SNOW, 1, 1.06]], [['Llama', 'si-llama-color', SNOW, 1, 1.12], ['Qwen', 'si-qwen', C.p, 1, 1], ['Cursor', 'cursor-cube-2d-light', C.y, .877, 1], ['Ollama', 'si-ollama', SNOW, 1, 1], ['OpenRouter', 'openrouter-glyph-ink', '#8CE6A0', 1.403, .86]]];
const NET = [['Instagram', 'si-instagram', C.p, 1, 1, INK], ['Facebook', 'si-facebook-color', SNOW, 1, 1.04, INK], ['YouTube', 'youtube-icon-white', '#FF0033', 1.4275, .84, '#FFFFFF'], ['TikTok', 'si-tiktok', C.y, 1, 1, INK], ['LinkedIn', 'si-linkedin', '#0A66C2', 1, .94, '#FFFFFF']];
export const ready = Promise.all([...AI.flat(), ...NET].map(async ([, f]) => { let s = await (await fetch(`logos/${f}.svg`)).text(); if (f === 'si-linkedin') s = s.replace('<svg ', '<svg fill="#FFFFFF" '); s = s.replace(/<svg([^>]*?)>/, (m, a) => /\swidth=/.test(a) ? m : `<svg${a} width="600" height="600">`); const im = new Image(); im.src = URL.createObjectURL(new Blob([s], { type: 'image/svg+xml' })); await im.decode(); img.set(f, im); }));
// the wall: columns and rows share the room by weight, and a weight that grows pushes the others aside
const GAP = 14, TOP = 318;
const colW = [
  t => mv(t, .0001, [7.3, 8.1, 1], [8.3, 8.8, 1.95], [8.85, 9.35, 1], [9.95, 10.45, 1.9], [10.55, 11.1, 1]),
  t => mv(t, .0001, [7.3, 8.1, 1], [8.85, 9.35, 1.95], [9.4, 9.9, 1], [10.2, 10.7, 1.9], [10.8, 11.35, 1], [13.72, 14.5, .0001]),
  t => mv(t, 1, [10.45, 10.95, 1.9], [11.05, 11.6, 1], [12.3, 12.8, 1.75], [12.9, 13.45, 1], [13.72, 14.5, .0001]),
  t => mv(t, .0001, [7.3, 8.1, 1], [9.35, 9.85, 1.95], [9.95, 10.5, 1], [10.7, 11.2, 1.9], [11.3, 11.85, 1], [13.72, 14.5, .0001]),
  t => mv(t, .0001, [7.3, 8.1, 1], [10.95, 11.45, 1.9], [11.55, 12.1, 1], [13.72, 14.5, .0001])];
const rowW = [t => mv(t, 1, [8.3, 8.8, 1.5], [8.85, 9.35, .68], [9.4, 9.9, 1]), t => mv(t, .0001, [7.3, 8.1, 1], [8.3, 8.8, .68], [8.85, 9.35, 1.5], [9.4, 9.9, 1])];
const split = (ws, a, b) => { const sum = ws.reduce((x, y) => x + y, 0), g = ws.map((w, i) => i === ws.length - 1 ? 0 : GAP * Math.min(1, Math.min(w, ws[i + 1]) / sum * (b - a) / 90)), room = b - a - g.reduce((x, y) => x + y, 0); let p = a; return ws.map((w, i) => { const q = [p, room * w / sum]; p += q[1] + g[i]; return q; }); };
const cols = t => split(colW.map(f => f(t)), GAP, W - GAP), rows = t => split(rowW.map(f => f(t)), TOP, H - GAP);
const boxOf = (c, r) => [c[0] + c[1] / 2, r[0] + r[1] / 2, c[1] / 2, r[1] / 2];
export const claudeBox = t => boxOf(cols(t)[2], rows(t)[0]), instaBox = t => boxOf(cols(t)[0], [TOP, H - GAP - TOP]);
/** One mark with its name. Wide room puts them side by side, other room one under the other; in between they travel. */
function mark(g, [x, y, hw, hh], [name, file, bg, ratio, size, ink = INK], { pop = 1, tall = 0, r = 30, turn = 0 } = {}) { if (hw < 3 || hh < 3) return; rr(g, x - hw, y - hh, hw * 2, hh * 2, r, bg); if (pop <= 0) return; g.save(); g.beginPath(); g.roundRect(x - hw, y - hh, hw * 2, hh * 2, Math.min(r, hw, hh)); g.clip();
  const side = E.sine(seg(hw / hh, 1.55, 2.25)), u = Math.min(hw * (tall ? 1.1 : 1), hh * (tall ? .62 : 1)), ms = lerp(u * .98, Math.min(hh * 1.16, hw * .5), side) * size, a = Math.sqrt(ratio), mw = ms * a, mh = ms / a; font(g, F.big(100), -3); const nw = g.measureText(name).width / 100, nz = lerp(Math.min(u * .34, hw * 1.62 / nw), Math.min(hh * .8, hw * 1.02 / nw), side), gap = lerp(u * .2, hh * .2, side), fullW = mw + gap + nw * nz, fullH = mh + gap + nz * .72;
  const mx = lerp(x, x - fullW / 2 + mw / 2, side), my = lerp(y - fullH / 2 + mh / 2, y, side), tx = lerp(x - nw * nz / 2, x - fullW / 2 + mw + gap, side), ty = lerp(y + fullH / 2, y + nz * .36, side), up = (1 - pop) * hh * 1.1; g.save(); g.translate(mx, my + up); if (turn) g.rotate(turn); const k = .7 + .3 * pop; g.drawImage(img.get(file), -mw / 2 * k, -mh / 2 * k, mw * k, mh * k); g.restore(); font(g, F.big(nz), -.03 * nz); g.fillStyle = ink; g.textBaseline = 'alphabetic'; g.globalAlpha *= clamp(pop * 1.6 - .6); g.fillText(name, tx, ty + up * 1.5); g.restore(); }
const beatUp = (t, t0) => t < t0 ? 0 : Math.exp(-(t - t0) / .16) * E.sine(seg(t, t0 - .03, t0 + .05));
export const logosS = new Scene('logos', function (t, g) { this.only2d = true; const c = cols(t), r = rows(t), room = H - GAP - TOP + GAP * 2;
  c.forEach((cx, i) => { const roll = E.move(seg(t, 9.9 + i * .25, 10.62 + i * .25)), dy = -room * roll; g.save(); g.beginPath(); g.rect(cx[0] - 1, TOP - 1, cx[1] + 2, H - TOP + 2); g.clip();
    if (roll < 1) r.forEach((ry, j) => { const b = boxOf(cx, ry), a = AI[j][i], claude = a[0] === 'Claude'; b[1] += dy; mark(g, b, a, { pop: claude ? E.out(seg(t, 6.35, 7.15)) : E.out(seg(t, 7.55 + Math.abs(i - 2) * .07 + j * .06, 8.3 + Math.abs(i - 2) * .07 + j * .06)), turn: claude ? -1.5 * (1 - E.out(seg(t, 6.3, 7.5))) : 0 }); });
    if (roll > 0) { const b = boxOf(cx, [TOP, H - GAP - TOP]); b[1] += room + dy; mark(g, b, NET[i], { pop: E.out(seg(t, 10.2 + i * .25, 10.95 + i * .25)), tall: 1 }); } g.restore(); });
  const say = (p, t0, t1, z) => line(g, p, 120, 234, z, t - t0, { out: t1 - t0 }); say([['Works with ', C.w], ['your AI.', C.p]], 6.3, 9.86, 178); say([['Your channels. ', C.w], ['One plan.', C.b]], 10.08, 13.92, fit(g, 'Your channels. One plan.', 1680, { max: 172 })); });
