// ---------------------------------------------------------------- boot: textures after the fonts load, then render on every hf-seek
async function buildTextures() {
  try { await Promise.all(["600 40px 'IBM Plex Mono'", "500 40px 'IBM Plex Mono'", "700 40px 'Barlow Condensed'", "500 40px Barlow"].map((f) => document.fonts.load(f))); } catch (e) {}
  TEX.batt = cvs(1024, 252, (g, w, h) => {
    g.fillStyle = "#3A4047"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#596069"; g.fillRect(0, 0, 18, h);
    g.font = "700 96px 'Barlow Condensed'"; g.fillStyle = "#D9DDE1"; g.fillText("LiPo 6S", 52, 118);
    g.font = "500 44px 'IBM Plex Mono'"; g.fillStyle = "#A9B0B7"; g.fillText("22.2V  5000mAh", 56, 192);
    g.font = "600 30px 'IBM Plex Mono'"; g.fillStyle = "#8FC4FF"; g.fillText("ZUREL // FLT-01", 640, 224);
    g.strokeStyle = "#A9B0B7"; g.lineWidth = 4; for (let k = 0; k < 6; k++) { g.strokeRect(640 + k * 58, 76, 44, 96); g.fillStyle = k < 5 ? "#A9B0B7" : "#3A4047"; g.fillRect(648 + k * 58, 84, 28, 80); }
  });
  for (const [m, k] of LATE) if (TEX[k]) { m.map = TEX[k]; m.needsUpdate = true; }
}
function renderAt(t) {
  t = clamp(t, 0, DUR);
  frame(t);
  composer.render();
}
const ready = (async () => {
  await buildTextures();
  scene.traverse((o) => { if (o.isMesh) o.frustumCulled = false; });
  renderer.compile(scene, camera);
  renderAt(window.__hfThreeTime || 0);
})();
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["quad"] = ready;
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
window.QUAD = { renderAt, camera, DRONE, T, frame };
