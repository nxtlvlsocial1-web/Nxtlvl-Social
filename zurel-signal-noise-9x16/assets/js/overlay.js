// ZUREL reel 4, "Signal in noise": the time-driven overlays. Every element is a pure function of time t, set on
// hf-seek, so any frame renders the same in preview and in the render. The aircraft's screen point and size come from
// build/tracks.json (window.TR), written by blender/signal.py from the same camera that renders the plate.
(function () {
  const TRK = window.TR, C = window.CT, T = C.T;
  const $ = (id) => document.getElementById(id);
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const ss = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
  const backOut = (x) => { x = clamp(x); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
  const frame = (t) => clamp(Math.floor(t * TRK.fps + 1e-4), 0, TRK.frames - 1);
  const hash = (i) => { const x = Math.sin(i * 127.1) * 43758.5453; return x - Math.floor(x); };

  // ---------------------------------------------------------------- the echo count (illustrative)
  // (time, value) keys: a few echoes per pulse, then thousands, then each filter throws most of them away
  const K = [[0, 0], [T.echo, 0], [T.echo + 1.6, 380], [T.rain, 1240], [T.birds, 2050], [T.hills, 4600], [T.thou + .3, 9800],
             [T.thou + 1.6, 12480], [T.kg, 12480], [T.kg + .35, 5310], [T.kw, 5310], [T.kw + .35, 1870], [T.ks, 1870],
             [T.ks + .45, 1], [999, 1]];
  function count(t) {
    let i = 0;
    while (i < K.length - 2 && t >= K[i + 1][0]) i++;
    const [a, va] = K[i], [b, vb] = K[i + 1];
    const u = b > a ? clamp((t - a) / (b - a)) : 1;
    const drop = vb < va;
    let v = va + (vb - va) * (drop ? 1 - Math.pow(1 - u, 3) : ss(u));
    // live jitter while the clutter is still there
    if (v > 50 && t < T.ks + .45) v *= 1 + (hash(frame(t)) - .5) * .02;
    return Math.max(0, Math.round(v));
  }
  const cn = $("cn_v"), chips = [$("ch1"), $("ch2"), $("ch3")], kills = [T.kg, T.kw, T.ks];

  // ---------------------------------------------------------------- the lock brackets on the aircraft
  const lk = $("lock");
  function lock(t) {
    if (t < T.lock || t > C.END - .05) { lk.style.opacity = 0; return; }
    const f = frame(t), p = TRK.plane[f];
    if (!p[2]) { lk.style.opacity = 0; return; }
    const x = p[0] * 1080, y = p[1] * 1920;
    const base = clamp(TRK.psz[f] * .78, 120, 760);
    const u = (t - T.lock) / .28;
    const s = base * (1.7 - .7 * backOut(u));
    const blink = u < 2.2 ? (Math.floor((t - T.lock) * 14) % 2 ? .55 : 1) : 1;
    lk.style.width = s + "px"; lk.style.height = s * .62 + "px";
    lk.style.transform = `translate(${(x - s / 2).toFixed(1)}px, ${(y - s * .31).toFixed(1)}px)`;
    lk.style.opacity = (ss(u * 1.4) * blink * ss((C.END - .05 - t) / .3)).toFixed(3);
  }

  function renderAt(t) {
    const v = count(t);
    cn.textContent = v.toLocaleString("en-US");
    cn.classList.toggle("one", t >= T.ks + .45);
    chips.forEach((c, i) => c.classList.toggle("off", t >= kills[i]));
    lock(t);
  }

  const ready = (async () => {
    try { await Promise.all(["500 25px 'IBM Plex Mono'", "800 92px 'Barlow Condensed'", "800 96px 'Barlow Condensed'"].map((f) => document.fonts.load(f))); } catch (e) {}
    renderAt(0);
  })();
  window.__hf = window.__hf || {};
  window.__hf.buildReady = window.__hf.buildReady || {};
  window.__hf.buildReady["overlay"] = ready;
  window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
  window.SN = { renderAt, count };
})();
