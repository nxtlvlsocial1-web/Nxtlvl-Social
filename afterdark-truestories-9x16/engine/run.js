
// ================================================================ runtime: the frame dispatcher (shared by every story)
let CUES = [{ id: Object.keys(SHOTS)[0], s: 0, e: 5 }];
function render() {
  scene.updateMatrixWorld(true);
  renderer.setRenderTarget(sceneRT); renderer.render(scene, camera); renderer.setRenderTarget(null);
  composer.render();
}
function FRAME(t, only) {
  NOW = t;
  let c = CUES[0];
  if (only) c = CUES.find((q) => q.id === only) || { id: only, s: 0, e: 5 };
  else for (const q of CUES) if (q.s <= t + 1e-6) c = q;
  RESET();
  const u = only ? t : t - c.s, d = c.e - c.s;
  SHOTS[c.id](u, d, only ? c.s + t : t, c);
  sky.position.copy(camera.position); 
  sea.position.set(Math.round(camera.position.x / 2.5) * 2.5, 0, Math.round(camera.position.z / 2.5) * 2.5);
  seaU.uT.value = t; cloudU.uT.value = t; grade.uniforms.uTime.value = t;
  sun.target.position.copy(CAMT); sun.position.copy(CAMT).addScaledVector(SUNDIR, 120);
  Object.assign(sun.shadow.camera, { left: -SHADOW_EXT, right: SHADOW_EXT, top: SHADOW_EXT, bottom: -SHADOW_EXT, near: 1, far: 260 }); sun.shadow.camera.updateProjectionMatrix();
  render();
}
const ready = (async () => {
  try { await Promise.all([document.fonts.load("800 40px Manrope"), document.fonts.load("40px ISerif"), document.fonts.load("700 30px JBMono")]); } catch (e) { /* fall back */ }
  const T = {}; TEXTURES(T);
  for (const [m, key, prop] of LATE) if (T[key]) { m[prop || "map"] = T[key]; m.needsUpdate = true; }
  FRAME(0); FRAME(.5);
})();
window.STORY = { ready, FRAME, setCues: (c) => (CUES = c), shots: Object.keys(SHOTS), canvas, ev: (s) => eval(s) };
