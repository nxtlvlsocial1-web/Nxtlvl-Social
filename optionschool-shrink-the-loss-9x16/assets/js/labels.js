// The Option School reels: labels pinned to points in the 3D shots. Positions come from build/tracks_r<n>.json
// (window.TR), projected by blender/tos.py from the same camera that rendered the plate, so they never slide.
(function () {
  const TR = window.TR, L = window.LB, root = document.getElementById("labels");
  const cl = (x, a, b) => Math.max(a, Math.min(b, x));
  const ss = (x) => { x = cl(x, 0, 1); return x * x * (3 - 2 * x); };
  const back = (x) => { x = cl(x, 0, 1); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
  const els = L.map((l) => {
    const e = document.createElement("div");
    e.className = "lb " + l.c;
    e.innerHTML = l.h;
    e.style.opacity = 0;
    root.appendChild(e);
    return e;
  });
  function at(t) {
    const f = Math.floor(t * TR.fps + 1e-4);
    L.forEach((l, i) => {
      const e = els[i], fr = TR.frames[f];
      if (t < l.a || t >= l.b || !fr || !fr[l.k]) { e.style.opacity = 0; return; }
      const w = l.w, x = cl(fr[l.k][0] + l.dx - w * l.ax, 60, 1020 - w), y = cl(fr[l.k][1] + l.dy, 680, 1356);
      const u = back((t - l.a) / .28);
      e.style.width = w + "px";
      e.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) scale(${(.8 + .2 * u).toFixed(3)})`;
      e.style.opacity = (ss((t - l.a) / .14) * ss((l.b - t) / .12)).toFixed(3);
      if (l.sw) { const on = t >= l.sw; e.querySelector(".old").classList.toggle("cut", on); e.querySelector(".new").style.display = on ? "inline" : "none"; }
    });
    const n = document.getElementById("cnt");
    if (n) { let k = 0; window.TURNS.forEach((q) => { if (t >= q) k++; }); n.textContent = k; }
  }
  window.addEventListener("hf-seek", (e) => at(e.detail.time));
  at(0);
})();
