// Scene 2 TANDRA: sprinting on a treadmill, going nowhere.
import { makeStage, THREE, RED } from "./stage.js";
import { FACE, mixFace, withBlink } from "./face2d.js";
export function start() {
  const st = makeStage({ seed: 22 }), { K, S, scene, clamp01, TAU } = st, { geo, mat, basic, add } = K;
  st.run(() => {
    st.island(5.0, 3.6, {});
    // treadmill (the runner faces +Z)
    const tm = new THREE.Group(); scene.add(tm);
    add(tm, geo.box(1.15, 0.2, 2.4), mat(0x23264a), 0, 0.1, 0); add(tm, geo.box(0.86, 0.03, 2.05), mat(0x0f1020), 0, 0.2, 0);
    const stripes = Array.from({ length: 4 }, () => add(tm, new THREE.BoxGeometry(0.86, 0.012, 0.18), mat(0x3a3f70), 0, 0.218, 0, { shadow: false })); // wide belt marks: they move less than half their width per frame
    [-1, 1].forEach((s) => { const p = add(tm, geo.box(0.07, 0.9, 0.07), mat(0x8b90b8, { metal: 0.6, rough: 0.35 }), s * 0.52, 0.6, 1.02); p.rotation.x = -0.16; });
    add(tm, geo.box(1.14, 0.09, 0.09), mat(RED), 0, 1.02, 0.95);
    const hero = K.makeCharacter({ outfit: "office" }); scene.add(hero.group);
    // PROGRESS sign
    const board = new THREE.Group(); board.position.set(0, 3.15, -1.35); scene.add(board);
    add(board, geo.box(3.3, 1.2, 0.1), mat(0x1b1f44), 0, 0, 0); add(board, geo.box(3.42, 1.32, 0.06), mat(RED), 0, 0, -0.04);
    const title = st.sign("PROGRESS", 1.7, { cw: 640, ch: 128 }); title.position.set(-0.68, 0.26, 0.06); board.add(title);
    add(board, geo.box(2.9, 0.3, 0.04), mat(0x0a0b1c), 0, -0.24, 0.05, { shadow: false });
    const fill = add(board, new THREE.BoxGeometry(1, 0.22, 0.05), basic(0x35d07f), 0, -0.24, 0.07, { shadow: false });
    const pct = st.sign("0%", 0.95, { cw: 320, ch: 160 }); pct.position.set(1.08, 0.27, 0.06); board.add(pct);
    const pctGlow = st.glow(RED, 2.2, 0); pctGlow.position.set(1.08, 0.27, 0.1); board.add(pctGlow);
    // year counter
    const yp = new THREE.Group(); yp.position.set(-1.12, 1.98, -0.25); yp.rotation.y = 0.35; scene.add(yp);
    add(yp, geo.box(1.4, 0.95, 0.1), mat(0xe9e4f0), 0, 0, 0); add(yp, geo.box(1.4, 0.26, 0.11), mat(RED), 0, 0.36, 0);
    const yl = st.sign("YEAR", 0.6, { cw: 320, ch: 110, font: '800 80px "Inter"' }); yl.position.set(0, 0.36, 0.062); yp.add(yl);
    const yTex = Array.from({ length: 11 }, (_, i) => st.textTex(String(2026 + i), { cw: 512, ch: 220, color: "#15172c" }));
    const yNum = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.52), new THREE.MeshBasicMaterial({ map: yTex[0], transparent: true, toneMapped: false })); yNum.position.set(0, -0.12, 0.06); yp.add(yNum);
    // flying busywork: emails, task cards, phone notifications
    // Bold shapes only (no fine print): they stay readable while they move and never strobe.
    const items = Array.from({ length: 11 }, (_, i) => { const g = new THREE.Group(), k = i % 3; scene.add(g);
      const sheet = (w, h, c) => { const m = mat(c); m.side = THREE.DoubleSide; return add(g, new THREE.PlaneGeometry(w, h), m, 0, 0, 0); }; // flat sheets: no thin lit side faces to strobe
      if (k === 0) { sheet(0.5, 0.34, 0xf4f1fb); const f = add(g, new THREE.ConeGeometry(0.2, 0.16, 3), mat(RED), 0, 0.06, 0.02, { shadow: false }); f.rotation.z = Math.PI; f.scale.set(1.25, 1, 0.1); }
      else if (k === 1) { sheet(0.4, 0.5, 0xfff3c9); add(g, new THREE.BoxGeometry(0.4, 0.12, 0.01), basic(RED), 0, 0.19, 0.02, { shadow: false }); add(g, new THREE.BoxGeometry(0.26, 0.09, 0.01), basic(0x3a3f70), 0, -0.02, 0.02, { shadow: false }); }
      else { sheet(0.3, 0.5, 0x3b6cff); add(g, new THREE.SphereGeometry(0.07, 48, 24), basic(RED), 0.13, 0.24, 0.03, { shadow: false }); }
      g.traverse((m) => { m.castShadow = false; }); // no card shadows sweeping over his face
      return { g, tw: st.rnd() * 6 }; });
    // Each prop hovers in its own depth lane (0.19 apart, alternating sides, so same-side neighbours are 0.38 apart) and tilts very little: no two can ever touch.
    const HOME = [[-1.25, 2.25], [1.3, 1.5], [-1.05, 1.3], [1.0, 2.35], [-1.55, 1.75], [1.6, 2.05], [-1.0, 2.1], [1.05, 1.15], [-1.5, 1.05], [1.55, 1.6], [-1.3, 1.55]];
    const BLINKS = [0.95, 3.3, 7.05];
    return (t) => {
      // run cycle: S.phase advances 10.5 rad/s (1.7 strides a second). Limbs swing as sines and the body bob is sin^2, so every reversal is gentle.
      const ph = S.phase, r = S.run, sl = S.slump, sw = Math.sin(ph), bob = sw * sw;
      hero.group.position.set(0, 1.14 + bob * 0.008 * r - sl * 0.12, 0.05 - sl * 0.1);
      hero.group.rotation.set(0.2 * r + sl * 0.3, sw * 0.03 * r, 0);
      hero.legL.pivot.rotation.x = sw * 0.55 * r - sl * 0.45; hero.legR.pivot.rotation.x = -sw * 0.55 * r - sl * 0.45;
      hero.armL.pivot.rotation.set(-sw * 0.16 * r - 0.55 * r - sl * 0.4, 0, Math.PI - 0.2); hero.armR.pivot.rotation.set(sw * 0.16 * r - 0.55 * r - sl * 0.4, 0, Math.PI + 0.2); // tucked runner's arms, short pumps
      hero.head.rotation.set(-0.1 * r - sl * 0.05 - 0.18 * S.gy + 0.12 * S.sigh, 0.24 - sl * 0.1 + 0.25 * S.gx, sl * 0.12);
      const c1 = (t * 0.8) % 1, c2 = (t * 0.5) % 1; // sweat drop on the face: slides down, fades out before it wraps
      const e = mixFace({ ...FACE.frantic, gazeY: S.gy, gazeX: S.gx, sweatY: c1, sweat: Math.min(1, 3 * Math.sin(Math.PI * c1)) }, { ...FACE.exhausted, sweatY: c2, sweat: Math.min(1, 3 * Math.sin(Math.PI * c2)) }, S.ex);
      e.open *= (0.86 + 0.14 * Math.sin(t * 6.3) * (1 - S.ex)) * (1 + 0.5 * S.sigh); e.width *= 1 - 0.2 * S.sigh; hero.setFace(withBlink(e, t, BLINKS));
      hero.head.scale.set(1 + 0.1 * S.pop, 1 - 0.1 * S.pop, 1 + 0.1 * S.pop);
      stripes.forEach((m, i) => { m.position.z = 1.0 - ((((i / 4) * 2.05 + S.belt) % 2.05) + 2.05) % 2.05; });
      fill.scale.x = Math.max(0.001, 2.84 * S.bar); fill.position.x = -1.42 + 1.42 * S.bar;
      pct.material.color.setRGB(1, 1 - 0.85 * S.zero, 1 - 0.85 * S.zero); pct.scale.setScalar(1 + 0.2 * S.zero * (0.85 + 0.15 * Math.sin(t * 7))); pctGlow.material.opacity = 0.55 * S.zero;
      yp.scale.setScalar(Math.max(0.001, S.yearIn)); yNum.material.map = yTex[Math.min(10, Math.floor(S.year + 1e-6))]; // each year holds 5 frames, a clean swap
      items.forEach((it, i) => { const pop = clamp01(S.items * 1.3 - i * 0.02), h = HOME[i], w = it.tw;
        it.g.position.set(h[0] + Math.sin(t * 0.9 + w) * 0.09, h[1] + Math.sin(t * 1.25 + w * 1.7) * 0.11, -1.0 + 0.19 * i);
        it.g.rotation.set(Math.sin(t * 0.8 + w) * 0.08, (h[0] < 0 ? 0.16 : -0.16) + Math.sin(t * 0.7 + w) * 0.1, Math.sin(t * 0.9 + w * 1.3) * 0.16); it.g.scale.setScalar(Math.max(0.001, pop)); });
    };
  });
}
