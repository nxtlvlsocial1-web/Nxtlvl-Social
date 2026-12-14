
// ---------------------------------------------------------------- boot: render on every hf-seek
function renderAt(t) {
  t = clamp(t, 0, DUR);
  frame(t);
  composer.render();
}
const ready = (async () => {
  try { await Promise.all(["500 24px 'IBM Plex Mono'", "700 40px 'Barlow Condensed'"].map((f) => document.fonts.load(f))); } catch (e) {}
  scene.traverse((o) => { if (o.isMesh || o.isSprite || o.isLine) o.frustumCulled = false; });
  renderer.compile(scene, camera);
  renderAt(window.__hfThreeTime || 0);
})();
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["seen"] = ready;
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
window.SEEN = { renderAt, camera, AC, frame, uAt, SG, U: () => ({ U_EDGE, U_IN, U_OUT }), scr, occ };
