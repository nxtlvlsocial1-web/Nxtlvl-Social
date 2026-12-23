// ZUREL reel 5, "Urban canyon": the time-driven overlays. Every element is a pure function of time t, set on hf-seek,
// so any frame renders the same in preview and in the render. Screen points come from build/tracks.json (window.TR),
// written by blender/anim.py from the same camera that renders the plate. All numbers are ILLUSTRATIVE.
(function () {
  const TR = window.TR, C = window.CT, T = C.T, SH = C.SH;
  const $ = (id) => document.getElementById(id);
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const ss = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
  const backOut = (x) => { x = clamp(x); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
  const frame = (t) => clamp(Math.floor(t * TR.fps + 1e-4), 0, TR.frames - 1);
  const hash = (i) => { const x = Math.sin(i * 127.1) * 43758.5453; return x - Math.floor(x); };
  const px = (p) => [p[0] * 1080, p[1] * 1920];
  const inShot = (t, k, a = 0, b = 0) => t >= SH[k][0] + a && t < SH[k][1] - b;
  const win = (t, a, b, fi = .2, fo = .2) => ss((t - a) / fi) * ss((b - t) / fo);
  const place = (el, x, y, o) => { el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`; el.style.opacity = o.toFixed(3); };

  // ---------------------------------------------------------------- S2: the GPS receiver on the roof fin
  const fin = $("fin");
  function finMark(t) {
    const a = SH.S2[0] + .15, b = SH.S2[1];
    const p = TR.fin[frame(t)];
    if (t < a || t >= b || !p[2]) { fin.style.opacity = 0; return; }
    const [x, y] = px(p);
    const u = backOut((t - a) / .3);
    place(fin, x, y, win(t, a, b, .12, .12));
    fin.querySelector("em").style.transform = `scale(${(1.6 - .6 * u).toFixed(3)})`;
  }

  // ---------------------------------------------------------------- S3-S5: the signal path readout
  const HITS = T.hits;                          // ends of each beam leg: glass, three tower bounces, the car
  const DELAY = [0, 38, 87, 151, 226];          // extra path delay in ns per bounce (ILLUSTRATIVE)
  const sgD = $("sg_d"), sgE = $("sg_e"), sgB = $("sg_b"), sgL = $("sg_l");
  function readout(t) {
    let n = 0;
    for (let i = 0; i < 4; i++) if (t >= HITS[i]) n = i + 1;
    const t0 = n ? HITS[n - 1] : 0;
    const u = ss((t - t0) / .3);
    const d = DELAY[Math.max(0, n - 1)] + (DELAY[n] - DELAY[Math.max(0, n - 1)]) * u;
    const jit = n > 1 ? (hash(frame(t)) - .5) * 3 : 0;
    sgD.textContent = `+${Math.round(d + jit)} NS`;
    sgE.textContent = `${Math.round((d + jit) * .3)} M`;
    sgD.classList.toggle("bad", n >= 2); sgE.classList.toggle("bad", n >= 2);
    sgB.textContent = n <= 1 ? (n ? "HIT GLASS" : "FROM ORBIT") : `BOUNCES ${n - 1}`;
    const tl = Math.max(HITS[4], T.itslate - .05);
    sgL.style.opacity = t >= tl ? (Math.floor((t - tl) * 8) % 2 && t - tl < .6 ? .4 : 1) : 0;
  }

  // ---------------------------------------------------------------- S6: the GPS fix jumps off the car
  const mkT = $("mk_t"), mkF = $("mk_f"), mkR = $("mk_r"), mkL = $("mk_l"), mkLn = $("mk_ln");
  function gpsMap(t) {
    const a = SH.S6[0] + .1, b = SH.S6[1];
    const f = frame(t), g = TR.ground[f];
    if (t < a || t >= b || !g[2]) { mkT.style.opacity = mkF.style.opacity = mkL.style.opacity = 0; return; }
    const o = win(t, a, b, .2, .1);
    const [gx, gy] = px(g);
    place(mkT, gx, gy, o);
    // before the jumps: the fix wanders round the car, the error growing with "late means wrong"
    const grow = ss((t - T.wrong) / 1.2);
    const r = 30 + 70 * grow;
    const wob = (k) => Math.sin(t * (5.3 + k) + k * 2.1) * .6 + Math.sin(t * (11.7 + k * 3)) * .4;
    let fx = gx + 40 + r * wob(0), fy = gy - 60 - r * wob(1);
    // the wrong fixes are world points, put on screen from the car's point and the top-down scale (straight down)
    const ppm = TR.px_per_m[f], cy = 40 + 14 * t;
    const onMap = (w) => [gx + (w[0] - 5.0) * ppm, gy - (w[1] - cy) * ppm];
    const ws = onMap([-28, 254]), wt = onMap([31, 258]);
    const j1 = clamp((t - LN0("wstreet")) / .08), j2 = clamp((t - LN0("wturn")) / .08);
    if (j1 > 0) { fx += (ws[0] - fx) * j1; fy += (ws[1] - fy) * j1; }
    if (j2 > 0) { fx += (wt[0] - fx) * j2; fy += (wt[1] - fy) * j2; }
    const flick = (j1 > 0 && j1 < 1) || (j2 > 0 && j2 < 1) || (hash(f) > .93) ? .35 : 1;
    place(mkF, fx, fy, o * flick);
    mkR.style.transform = `scale(${(1 + .6 * grow + .15 * Math.sin(t * 9)).toFixed(3)})`;
    mkLn.setAttribute("x1", gx.toFixed(1)); mkLn.setAttribute("y1", gy.toFixed(1));
    mkLn.setAttribute("x2", fx.toFixed(1)); mkLn.setAttribute("y2", fy.toFixed(1));
    mkL.style.opacity = (o * ss((t - T.wrong) / .3)).toFixed(3);
  }
  const LN0 = (k) => T[k];

  // ---------------------------------------------------------------- S8: wheel ticks
  const wh = $("wh"), whTk = $("wh_tk"), whN = $("wh_n");
  function wheel(t) {
    const a = SH.S8[0] + .1, b = SH.S8[1];
    const f = frame(t), p = TR.wheel[f];
    if (t < a || t >= b || !p[2]) { wh.style.opacity = 0; return; }
    const [x, y] = px(p);
    const s = clamp(TR.px_per_m[f] * 1.25, 160, 620);
    wh.style.width = wh.style.height = s + "px";
    place(wh, x - s / 2, y - s / 2, win(t, a, b, .15, .1));
    const ticks = Math.floor((t - SH.S8[0]) * 14 / (2 * Math.PI * .4) * 48);   // 48 ticks a turn at 14 m/s
    whTk.style.transform = `rotate(${(-ticks * 7.5) % 360}deg)`;
    whN.textContent = `TICK ${(18420 + ticks).toLocaleString("en-US")}`;
  }

  // ---------------------------------------------------------------- S10: camera features matched to the map
  const ft = $("ft"), FB = [];
  for (let i = 0; i < 40; i++) { const b = document.createElement("b"); b.style.opacity = 0; ft.appendChild(b); FB.push(b); }
  function feats(t) {
    const f = frame(t), k = f - TR.feat0;
    const pts = k >= 0 && k < TR.feat.length ? TR.feat[k] : [];
    for (let i = 0; i < FB.length; i++) {
      const p = pts[i];
      if (!p || !p[2] || p[0] < .04 || p[0] > .96 || p[1] < .25 || p[1] > .78) { FB[i].style.opacity = 0; continue; }
      const t0 = Math.max(SH.S10[0] + .1, T.matches - .1) + hash(i + 3) * .7;
      const [x, y] = px(p);
      FB[i].style.left = x.toFixed(1) + "px"; FB[i].style.top = y.toFixed(1) + "px";
      FB[i].style.opacity = (ss((t - t0) / .1) * ss((SH.S10[1] - t) / .1) * (hash(i * 7 + f) > .06 ? 1 : .3)).toFixed(3);
      FB[i].style.transform = `scale(${(1.8 - .8 * backOut((t - t0) / .2)).toFixed(3)})`;
    }
  }

  // ---------------------------------------------------------------- S8-S11: the fusion panel values
  const fv = [$("fv1"), $("fv2"), $("fv3")], fd = [$("f1d"), $("f2d"), $("f3d")];
  const rows = [[$("f1"), T.wheels], [$("f2"), T.turn], [$("f3"), T.matches], [$("f4"), T.together + .1]];
  const DR = [1.8, 2.6, 3.4];
  function fusion(t) {
    const f = frame(t);
    rows.forEach(([el, t0]) => { el.style.display = t >= t0 - .01 ? "flex" : "none"; });
    const ticks = Math.max(0, Math.floor((t - T.wheels) * 14 / (2 * Math.PI * .4) * 48));
    fv[0].textContent = `${(18420 + ticks).toLocaleString("en-US")} TICKS`;
    const yaw = t > 19.0 && t < 20.3 ? 9.6 * Math.sin(Math.PI * (t - 19.0) / 1.3) : 0;
    fv[1].textContent = `YAW ${(yaw + (hash(f) - .5) * .2).toFixed(1).replace("-0.0", "0.0")}\u00B0/S`;
    fv[2].textContent = `${Math.max(0, Math.min(212, Math.floor((t - T.matches) * 140)))} MATCHES`;
    // each drifts on its own: the error bars climb from "drifts", then hold as the fused row locks
    const g = ss((t - T.drift) / 1.2);
    for (let i = 0; i < 3; i++) {
      const v = .2 + (DR[i] - .2) * g + (g > 0 ? (hash(f * 3 + i) - .5) * .1 : 0);
      fd[i].textContent = `\u00B1${v.toFixed(1)} M`;
      fd[i].style.opacity = t >= T.drift - .05 ? 1 : 0;
    }
  }

  // ---------------------------------------------------------------- S12: the fused dot holds, street by street
  const mkH = $("mk_h");
  function hold(t) {
    const a = SH.S12[0] + .1, b = SH.S12[1];
    const f = frame(t), g = TR.ground[f];
    if (t < a || t >= b || !g[2]) { mkH.style.opacity = 0; return; }
    const [x, y] = px(g);
    place(mkH, x, y, win(t, a, b, .2, .1));
    mkH.querySelector("em").style.transform = `scale(${(1 + .35 * ((t * 1.6) % 1)).toFixed(3)})`;
    mkH.querySelector("em").style.opacity = (1 - ((t * 1.6) % 1)).toFixed(3);
  }

  function renderAt(t) {
    finMark(t); readout(t); gpsMap(t); wheel(t); feats(t); fusion(t); hold(t);
  }

  const ready = (async () => {
    try { await Promise.all(["500 25px 'IBM Plex Mono'", "800 72px 'Barlow Condensed'", "800 96px 'Barlow Condensed'"].map((f) => document.fonts.load(f))); } catch (e) {}
    renderAt(0);
  })();
  window.__hf = window.__hf || {};
  window.__hf.buildReady = window.__hf.buildReady || {};
  window.__hf.buildReady["overlay"] = ready;
  window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
  window.UC = { renderAt };
})();
