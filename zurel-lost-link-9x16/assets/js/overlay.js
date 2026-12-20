// ZUREL reel 3, "Lost link": the tracked overlays. Every element is a pure function of time t, set on hf-seek, so any
// frame renders the same in preview and in the render. Screen points come from build/tracks.json (window.TR), written
// by blender/lostlink.py from the same cameras that render the plate.
(function () {
  const W = 1080, H = 1920, TRK = window.TR, C = window.CT, T = C.T, SH = C.SH;
  const $ = (id) => document.getElementById(id);
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ss = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
  const e5 = (x) => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); };
  const inS = (t, k) => t >= SH[k][0] && t < SH[k][1];
  // a fade window: 0 before a, ramps in over fi, holds, ramps out over fo before b
  const win = (t, a, b, fi = 0.2, fo = 0.2) => Math.min(ss((t - a) / fi), ss((b - t) / fo));
  const backOut = (x) => { x = clamp(x); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };

  function P(k, t) {
    const f = clamp(Math.floor(t * TRK.fps + 1e-4), 0, TRK.frames - 1);
    const p = TRK.pts[k][f];
    return { x: p[0] * W, y: p[1] * H, v: p[2] };
  }

  // ---------------------------------------------------------------- the link line (a gentle bow, controller -> antenna)
  const lk = { glow: $("lk_glow"), core: $("lk_core"), pk: $("lk_pk"), fr: $("lk_fr"), end: $("lk_end"), burst: $("lk_burst"), g: $("g_link") };
  [lk.glow, lk.core, lk.pk].forEach((e) => e.setAttribute("pathLength", "1"));
  const NF = 10, frags = [];
  for (let i = 0; i < NF; i++) {
    const p = document.createElementNS("http://www.w3.org/2000/svg", "path");
    p.setAttribute("fill", "none"); p.setAttribute("stroke-width", "4"); p.setAttribute("stroke-linecap", "round");
    lk.fr.appendChild(p); frags.push(p);
  }
  const rnd = (i, s) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
  function bow(a, b) {
    const dx = b.x - a.x, dy = b.y - a.y, L = Math.hypot(dx, dy) || 1;
    return { a, b, c: { x: (a.x + b.x) / 2 - dy / L * L * 0.1, y: (a.y + b.y) / 2 + dx / L * L * 0.1 } };
  }
  const qp = (q, u) => ({ x: (1 - u) * (1 - u) * q.a.x + 2 * (1 - u) * u * q.c.x + u * u * q.b.x, y: (1 - u) * (1 - u) * q.a.y + 2 * (1 - u) * u * q.c.y + u * u * q.b.y });
  const qd = (q) => `M${q.a.x.toFixed(1)} ${q.a.y.toFixed(1)} Q${q.c.x.toFixed(1)} ${q.c.y.toFixed(1)} ${q.b.x.toFixed(1)} ${q.b.y.toFixed(1)}`;

  function link(t, q, o) {
    // o: {op, draw (0..1 from the controller end), broken (seconds since the break, or -1), col}
    lk.g.style.opacity = o.op;
    const d = qd(q);
    [lk.glow, lk.core, lk.pk].forEach((e) => e.setAttribute("d", d));
    const dr = o.broken >= 0 ? 0 : clamp(o.draw);
    lk.glow.setAttribute("stroke-dasharray", `${dr} 1`); lk.core.setAttribute("stroke-dasharray", `${dr} 1`);
    lk.glow.setAttribute("stroke", o.col || "#73B7FF");
    lk.pk.setAttribute("stroke-dasharray", "0.006 0.07");
    lk.pk.setAttribute("stroke-dashoffset", (-t * 0.55).toFixed(4));
    lk.pk.style.opacity = o.broken >= 0 ? 0 : (dr >= 1 ? 1 : 0);
    const tip = qp(q, dr);
    lk.end.setAttribute("cx", tip.x); lk.end.setAttribute("cy", tip.y);
    lk.end.style.opacity = o.broken >= 0 ? 0 : (dr > 0 ? 1 : 0);
    lk.end.setAttribute("r", (dr >= 1 ? 7 + 3 * Math.sin(t * 9) : 9).toFixed(1));
    // the break: the line falls apart into red pieces
    for (let i = 0; i < NF; i++) {
      const f = frags[i];
      if (o.broken < 0 || o.broken > 1.1) { f.style.opacity = 0; continue; }
      const s = o.broken, u0 = i / NF + 0.012, u1 = (i + 1) / NF - 0.012;
      const vx = (rnd(i, 1) - 0.5) * 260, vy = (rnd(i, 2) - 0.75) * 220, g = 700, rot = (rnd(i, 3) - 0.5) * 2.4 * s;
      const p0 = qp(q, u0), p1 = qp(q, u1), m = { x: (p0.x + p1.x) / 2 + vx * s, y: (p0.y + p1.y) / 2 + vy * s + g * s * s };
      const hx = (p1.x - p0.x) / 2, hy = (p1.y - p0.y) / 2, cr = Math.cos(rot), sr = Math.sin(rot);
      const ax = m.x - (hx * cr - hy * sr), ay = m.y - (hx * sr + hy * cr), bx = m.x + (hx * cr - hy * sr), by = m.y + (hx * sr + hy * cr);
      f.setAttribute("d", `M${ax.toFixed(1)} ${ay.toFixed(1)} L${bx.toFixed(1)} ${by.toFixed(1)}`);
      f.setAttribute("stroke", s < 0.08 ? "#FFFFFF" : "#FF5A52");
      f.style.opacity = (1 - s / 1.1).toFixed(3);
    }
  }

  // ---------------------------------------------------------------- labels, pinned to a point, kept inside the safe area
  const anc = {};
  document.querySelectorAll(".anc").forEach((e) => { anc[e.dataset.anc] = { a: e, l: e.firstElementChild }; });
  function lab(k, x, y, op, sc = 1, align = "l") {
    const o = anc[k];
    if (op <= 0.001) { o.l.style.opacity = 0; return; }
    const w = o.l.offsetWidth, h = o.l.offsetHeight;
    let lx = align === "c" ? x - w / 2 : align === "r" ? x - w : x;
    lx = clamp(lx, 66, W - 66 - w);
    const ly = clamp(y - h / 2, 400, 1500 - h);
    o.a.style.transform = `translate(${lx.toFixed(1)}px, ${ly.toFixed(1)}px)`;
    o.l.style.opacity = op.toFixed(3);
    o.l.style.transform = `scale(${sc.toFixed(3)})`;
  }
  const pop = (t, a) => lerp(0.6, 1, backOut((t - a) / 0.28));

  // ---------------------------------------------------------------- the other marks
  const rings = Array.from($("g_rings").children);
  const sf = { g: $("g_safe"), l: $("sf_line"), gl: $("sf_glow") };
  const up = $("g_up"), hd = { g: $("g_head"), ring: $("hd_ring"), arc: $("hd_arc"), arr: $("hd_arr") };
  const ph = { g: $("g_path"), l: $("ph_line"), gl: $("ph_glow") };
  const brk = { g: $("g_brk"), p: Array.from($("g_brk").children) };
  const pin = { a: $("pin"), i: document.querySelector("#pin .pi") };
  [ph.l, ph.gl].forEach((e) => e.setAttribute("pathLength", "1"));

  function brackets(x, y, s, op, col) {
    brk.g.style.opacity = op;
    if (op <= 0) return;
    brk.g.setAttribute("stroke", col);
    const k = s * 0.32;
    [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([sx, sy], i) => {
      const cx = x + sx * s, cy = y + sy * s;
      brk.p[i].setAttribute("d", `M${cx} ${cy - sy * k} L${cx} ${cy} L${cx - sx * k} ${cy}`);
    });
  }
  function pinAt(x, y, op, drop = 1) {
    pin.a.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
    pin.i.style.opacity = op;
    pin.i.style.transform = `translateY(${(-160 * (1 - drop)).toFixed(1)}px) scale(${lerp(1.2, 1, drop).toFixed(3)})`;
  }

  // ---------------------------------------------------------------- the HUD readout
  const caps = $("caps");
  const hv = { link: $("v_link"), mode: $("v_mode"), lstep: $("l_step"), step: $("v_step"), mlab: $("m_lab"), fill: $("m_fill"), meter: $("meter") };
  function seg(t, rows) { let r = rows[0]; for (const x of rows) if (t >= x[0]) r = x; return r; }
  function setv(el, r, t) {
    if (el.textContent !== r[1]) el.textContent = r[1];
    el.className = r[2] || "";
    const f = clamp(1 - (t - r[0]) / 0.4);
    el.style.textShadow = f > 0 ? `0 0 ${(22 * f).toFixed(1)}px rgba(115,183,255,${(0.9 * f).toFixed(2)})` : "none";
  }
  const brk0 = T.drop + 0.3;
  const LINK = [[0, "OK", "on"], [brk0, "LOST", "red"], [T.reconnect, "BACK", "on"]];
  const MODE = [[0, "PILOT", ""], [brk0, "?", "grey"], [T.drone, "THE PLAN", "on"], [T.pilot, "PILOT", ""]];
  const STEP = [[0, "--", "grey", "STEP"], [SH.E[0], "01 WAIT", "on", "STEP"], [SH.F[0], "02 CLIMB", "on", "STEP"],
    [SH.G[0], "03 RETURN", "on", "STEP"], [SH.I[0], "04 LAND", "on", "STEP"], [T.touch, "LANDED", "on", "STEP"],
    [SH.J[0], "--", "grey", "STEP"], [SH.K[0], "4 OF 4", "on", "PLAN"]];

  function meter(t) {
    let m = null;
    if (inS(t, "E") && t >= T.wait) m = ["WAITING", (t - T.wait) / (SH.E[1] - T.wait)];
    else if (inS(t, "F")) m = ["HEIGHT", e5((t - T.climb0) / (T.climb1 - T.climb0))];
    else if (inS(t, "G") || inS(t, "H")) m = ["TO HOME", (t - SH.G[0]) / (SH.H[1] - SH.G[0])];
    else if (inS(t, "I")) m = ["DESCENT", (t - SH.I[0]) / (T.touch - SH.I[0])];
    hv.meter.style.opacity = m ? 1 : 0;
    if (m) { if (hv.mlab.textContent !== m[0]) hv.mlab.textContent = m[0]; hv.fill.style.width = (clamp(m[1]) * 100).toFixed(1) + "%"; }
  }

  // ---------------------------------------------------------------- one frame
  function renderAt(t) {
    // captions move up out of the way while the chase shot holds the drone low in frame
    caps.style.transform = inS(t, "H") ? "translateY(-560px)" : "none";
    // HUD
    setv(hv.link, seg(t, LINK), t); setv(hv.mode, seg(t, MODE), t);
    const st = seg(t, STEP); setv(hv.step, st, t); if (hv.lstep.textContent !== st[3]) hv.lstep.textContent = st[3];
    meter(t);

    // defaults: everything off, each shot turns on what it uses
    let L = null;
    const labs = {};
    rings.forEach((r) => (r.style.opacity = 0));
    sf.g.style.opacity = 0; up.style.opacity = 0; hd.g.style.opacity = 0; ph.g.style.opacity = 0;
    lk.burst.style.opacity = 0;
    let bk = null, pn = null;

    if (inS(t, "A")) {
      const a = P("ctrl", t), b = P("ant", t), q = bow(a, b);
      let op = 1, broken = -1;
      if (t >= T.drop && t < brk0) { const f = Math.floor(t * 30); op = [1, 0.15, 0.85, 0, 0.6, 0.1, 1, 0][f % 8]; }
      if (t >= brk0) broken = t - brk0;
      L = { q, op, draw: 1, broken };
      if (t >= brk0) {
        const s = clamp((t - brk0) / 0.45);
        lk.burst.setAttribute("cx", b.x); lk.burst.setAttribute("cy", b.y); lk.burst.setAttribute("r", (12 + 90 * e5(s)).toFixed(1));
        lk.burst.style.opacity = (1 - s).toFixed(3);
        labs.lost = [b.x + 46, b.y - 120, win(t, brk0, SH.A[1] + 0.3, 0.05, 0.1), pop(t, brk0)];
      }
    } else if (inS(t, "B")) {
      labs.noin = [540, 690, win(t, SH.B[0] + 0.3, SH.B[1], 0.2, 0.15), pop(t, SH.B[0] + 0.3), "c"];
    } else if (inS(t, "C")) {
      const d = P("drone", t);
      bk = [d.x, d.y, lerp(190, 150, e5((t - SH.C[0]) / 0.4)), win(t, SH.C[0] + 0.05, SH.C[1], 0.15, 0.15), "#F5F7FA"];
      labs.who = [d.x + 120, d.y - 190, win(t, T.now - 0.25, SH.C[1], 0.15, 0.15), pop(t, T.now - 0.25)];
    } else if (inS(t, "D")) {
      const h = P("home", t), a = P("ctrl", t), b = P("ant", t);
      const tp = SH.D[0] + 0.3;
      pn = [h.x, h.y, win(t, tp, SH.D[1], 0.05, 0.15), backOut((t - tp) / 0.45)];
      labs.home = [h.x + 44, h.y - 70, win(t, tp + 0.3, T.told - 0.1, 0.15, 0.15), pop(t, tp + 0.3)];
      L = { q: bow(a, b), op: 0.75 * win(t, SH.D[0] + 0.2, SH.D[1], 0.3, 0.2), draw: 1, broken: -1 };
    } else if (inS(t, "E")) {
      const b = P("ant", t);
      const on = win(t, T.wait, SH.E[1], 0.3, 0.2);
      rings.forEach((r, i) => {
        const ph = ((((t - T.wait) / 1.5 + i / 3) % 1) + 1) % 1;
        r.setAttribute("cx", b.x); r.setAttribute("cy", b.y); r.setAttribute("r", (24 + 230 * ph).toFixed(1));
        r.style.opacity = (on * (1 - ph) * 0.9).toFixed(3);
      });
      labs.listen = [b.x + 70, b.y - 230, win(t, T.hovers, SH.E[1], 0.2, 0.15), pop(t, T.hovers)];
    } else if (inS(t, "F")) {
      const l = P("safeL", t), r = P("safeR", t), d = P("drone", t);
      const k = (r.y - l.y) / ((r.x - l.x) || 1e-6), y0 = l.y + (0 - l.x) * k, y1 = l.y + (W - l.x) * k;
      const draw = e5((t - T.trees) / 0.6);
      const xe = lerp(0, W, draw);
      [sf.l, sf.gl].forEach((e) => { e.setAttribute("x1", 0); e.setAttribute("y1", y0.toFixed(1)); e.setAttribute("x2", xe.toFixed(1)); e.setAttribute("y2", lerp(y0, y1, draw).toFixed(1)); });
      const reach = t >= T.climb1;
      sf.g.style.opacity = win(t, T.trees, SH.F[1], 0.05, 0.2);
      sf.l.setAttribute("stroke", reach ? "#9CCBFF" : "#FFFFFF");
      const ys = y0 + 860 * k - 44;
      labs.safe = [860, ys, win(t, T.trees + 0.4, T.climb1 + 0.1, 0.2, 0.15) * (ys > 420 && ys < 1120 ? 1 : 0), pop(t, T.trees + 0.4), "c"];
      labs.clear = [d.x + 70, d.y - 140, win(t, T.climb1, SH.F[1], 0.15, 0.15), pop(t, T.climb1)];
      // chevrons under the drone while it climbs
      const c = win(t, T.climb0, T.climb1, 0.2, 0.3);
      up.style.opacity = c;
      up.setAttribute("transform", `translate(${d.x.toFixed(1)} ${(d.y + 120 - ((t * 60) % 30)).toFixed(1)})`);
    } else if (inS(t, "G")) {
      const d = P("drone", t), h = P("home", t);
      const ang = Math.atan2(h.y - d.y, h.x - d.x);
      const on = win(t, SH.G[0] + 0.15, SH.G[1], 0.25, 0.15);
      hd.g.style.opacity = on;
      hd.ring.setAttribute("cx", d.x); hd.ring.setAttribute("cy", d.y); hd.ring.setAttribute("r", 150);
      // the arc sweeps from straight ahead (up) to the bearing of home as the drone yaws
      const a0 = -Math.PI / 2, k = e5((t - T.yaw0) / (T.yaw1 - T.yaw0)), a1 = lerp(a0, ang, k), R = 150;
      const big = Math.abs(a1 - a0) > Math.PI ? 1 : 0, sw = a1 > a0 ? 1 : 0;
      hd.arc.setAttribute("d", `M${d.x + R * Math.cos(a0)} ${d.y + R * Math.sin(a0)} A${R} ${R} 0 ${big} ${sw} ${d.x + R * Math.cos(a1)} ${d.y + R * Math.sin(a1)}`);
      hd.arc.style.opacity = t >= T.yaw0 ? 1 : 0;
      hd.arr.setAttribute("transform", `translate(${(d.x + (R + 22) * Math.cos(a1)).toFixed(1)} ${(d.y + (R + 22) * Math.sin(a1)).toFixed(1)}) rotate(${(a1 * 180 / Math.PI).toFixed(1)})`);
      if (h.v && h.x > 40 && h.x < W - 40) pn = [h.x, h.y, on, 1];
      labs.head = [d.x + 150, d.y - 230, win(t, T.yaw1 - 0.25, SH.G[1] + 0.2, 0.15, 0.05), pop(t, T.yaw1 - 0.25)];
    } else if (inS(t, "H")) {
      const d = P("drone", t), h = P("home", t);
      pn = [h.x, h.y, win(t, SH.H[0], SH.H[1], 0.1, 0.15), 1];
      labs.home = [h.x - 30, h.y - 140, win(t, T.spot - 0.2, SH.H[1], 0.2, 0.15), pop(t, T.spot - 0.2), "c"];
      const q = { a: { x: d.x, y: d.y }, b: { x: h.x, y: h.y }, c: { x: (d.x + h.x) / 2, y: (d.y + h.y) / 2 } };
      const dpath = qd(q);
      ph.l.setAttribute("d", dpath); ph.gl.setAttribute("d", dpath);
      const draw = e5((t - SH.H[0] - 0.1) / 0.6);
      ph.l.setAttribute("stroke-dasharray", draw >= 1 ? "0.012 0.03" : `${draw} 1`);
      ph.l.setAttribute("stroke-dashoffset", draw >= 1 ? (t * 0.08).toFixed(4) : "0");
      ph.gl.setAttribute("stroke-dasharray", `${draw} 1`);
      ph.g.style.opacity = win(t, SH.H[0] + 0.1, SH.H[1], 0.1, 0.15);
      labs.path = [d.x, d.y + 90, win(t, T.flies, SH.H[1], 0.2, 0.15), pop(t, T.flies), "c"];
    } else if (inS(t, "I")) {
      const h = P("home", t), done = t >= T.touch;
      bk = [h.x, h.y, done ? lerp(195, 170, e5((t - T.touch) / 0.3)) : 195, win(t, SH.I[0] + 0.25, SH.I[1], 0.25, 0.15), done ? "#73B7FF" : "#F5F7FA"];
      labs.landed = [h.x, h.y - 290, win(t, T.touch + 0.05, SH.I[1], 0.12, 0.15), pop(t, T.touch + 0.05), "c"];
    } else if (inS(t, "J")) {
      const a = P("ctrl", t), b = P("ant", t), q = bow(a, b);
      const draw = e5((t - T.reconnect) / 0.4);
      L = { q, op: t >= T.reconnect ? 1 : 0, draw, broken: -1 };
      if (draw >= 1) {
        const s = clamp((t - T.reconnect - 0.4) / 0.5);
        lk.burst.setAttribute("cx", b.x); lk.burst.setAttribute("cy", b.y); lk.burst.setAttribute("r", (12 + 80 * e5(s)).toFixed(1));
        lk.burst.setAttribute("stroke", "#9CCBFF"); lk.burst.style.opacity = (1 - s).toFixed(3);
      }
      labs.rest = [b.x + 70, b.y - 30, win(t, T.reconnect + 0.35, SH.J[1], 0.15, 0.15), pop(t, T.reconnect + 0.35)];
      labs.ctl = [b.x + 70, b.y + 40, win(t, T.pilot, SH.J[1], 0.15, 0.15), pop(t, T.pilot)];
    }
    if (!inS(t, "A")) lk.burst.setAttribute("stroke", inS(t, "J") ? "#9CCBFF" : "#FF5A52"); else lk.burst.setAttribute("stroke", "#FF5A52");

    if (L) link(t, L.q, L); else lk.g.style.opacity = 0;
    if (bk) brackets(bk[0], bk[1], bk[2], bk[3], bk[4]); else brk.g.style.opacity = 0;
    if (pn) pinAt(pn[0], pn[1], pn[2], pn[3]); else pin.i.style.opacity = 0;
    for (const k in anc) {
      const v = labs[k];
      if (v) lab(k, v[0], v[1], v[2], v[3] == null ? 1 : v[3], v[4] || "l"); else anc[k].l.style.opacity = 0;
    }
  }

  const ready = (async () => {
    try { await Promise.all(["500 25px 'IBM Plex Mono'", "700 40px 'Barlow Condensed'", "700 56px 'Barlow Condensed'"].map((f) => document.fonts.load(f))); } catch (e) {}
    renderAt(0);
  })();
  window.__hf = window.__hf || {};
  window.__hf.buildReady = window.__hf.buildReady || {};
  window.__hf.buildReady["overlay"] = ready;
  window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
  window.LL = { renderAt, P };
})();
