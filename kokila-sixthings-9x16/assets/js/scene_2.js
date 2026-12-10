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
    const yp = new THREE.Group(); yp.position.set(-1.25, 1.98, -0.25); yp.rotation.y = 0.35; scene.add(yp);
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
      else { sheet(0.3, 0.5, 0x3b6cff); add(g, new THREE.SphereGeometry(0.07, 10, 8), basic(RED), 0.13, 0.24, 0.03, { shadow: false }); }
      g.traverse((m) => { m.castShadow = false; }); // no card shadows sweeping over his face
      return { g, ph: st.rnd() * 6.28, sp: (0.26 + st.rnd() * 0.22) * (i % 2 ? 1 : -1), r: 1.25 + st.rnd() * 0.75, y: 1.3 + st.rnd() * 1.3, tw: st.rnd() * 6 }; });
    const drops = Array.from({ length: 6 }, (_, i) => ({ m: add(scene, new THREE.SphereGeometry(0.05, 10, 8), basic(0x9fd8ff, { transparent: true, depthWrite: false }), 0, 0, 0, { shadow: false }), a: (i / 6) * TAU + 0.4 }));
    const hp = new THREE.Vector3();
    const BLINKS = [0.95, 3.3, 7.05];
    return (t) => {
      // run cycle: S.phase advances 10.5 rad/s (1.7 strides a second). Limbs swing as sines and the body bob is sin^2, so every reversal is gentle.
      const ph = S.phase, r = S.run, sl = S.slump, sw = Math.sin(ph), bob = sw * sw;
      hero.group.position.set(0, 1.14 + bob * 0.008 * r - sl * 0.12, 0.05 - sl * 0.1);
      hero.group.rotation.set(0.2 * r + sl * 0.3, sw * 0.03 * r, 0);
      hero.legL.pivot.rotation.x = sw * 0.55 * r - sl * 0.45; hero.legR.pivot.rotation.x = -sw * 0.55 * r - sl * 0.45;
      hero.armL.pivot.rotation.set(-sw * 0.16 * r - 0.55 * r - sl * 0.4, 0, Math.PI - 0.2); hero.armR.pivot.rotation.set(sw * 0.16 * r - 0.55 * r - sl * 0.4, 0, Math.PI + 0.2); // tucked runner's arms, short pumps
      hero.head.rotation.set(-0.1 * r - sl * 0.05 - 0.18 * S.gy + 0.12 * S.sigh, 0.2 - sl * 0.1 + 0.25 * S.gx, sl * 0.12);
      const c1 = (t * 0.8) % 1, c2 = (t * 0.5) % 1; // sweat drop on the face: slides down, fades out before it wraps
      const e = mixFace({ ...FACE.frantic, gazeY: S.gy, gazeX: S.gx, sweatY: c1, sweat: Math.min(1, 3 * Math.sin(Math.PI * c1)) }, { ...FACE.exhausted, sweatY: c2, sweat: Math.min(1, 3 * Math.sin(Math.PI * c2)) }, S.ex);
      e.open *= (0.86 + 0.14 * Math.sin(t * 6.3) * (1 - S.ex)) * (1 + 0.5 * S.sigh); e.width *= 1 - 0.2 * S.sigh; hero.setFace(withBlink(e, t, BLINKS));
      hero.head.scale.set(1 + 0.1 * S.pop, 1 - 0.1 * S.pop, 1 + 0.1 * S.pop);
      stripes.forEach((m, i) => { m.position.z = 1.0 - ((((i / 4) * 2.05 + S.belt) % 2.05) + 2.05) % 2.05; });
      fill.scale.x = Math.max(0.001, 2.84 * S.bar); fill.position.x = -1.42 + 1.42 * S.bar;
      pct.material.color.setRGB(1, 1 - 0.85 * S.zero, 1 - 0.85 * S.zero); pct.scale.setScalar(1 + 0.2 * S.zero * (0.85 + 0.15 * Math.sin(t * 7))); pctGlow.material.opacity = 0.55 * S.zero;
      yp.scale.setScalar(Math.max(0.001, S.yearIn)); yNum.material.map = yTex[Math.min(10, Math.floor(S.year + 1e-6))]; // each year holds 5 frames, a clean swap
      items.forEach((it, i) => { const a = it.ph + t * it.sp, pop = clamp01(S.items * 1.3 - i * 0.02);
        const fw = clamp01(Math.sin(a) * 3), yy = it.y + (fw * ((it.y < 1.9 ? 1.15 : Math.max(it.y, 2.75)) - it.y)); // items never cross in front of the face
        const sa = Math.sin(a); it.g.position.set(Math.cos(a) * it.r * 0.95, yy + Math.sin(t * 1.1 + it.tw) * 0.08, sa * it.r * (sa > 0 ? 0.32 : 0.6) + 0.1); it.g.rotation.set(Math.sin(t * 0.8 + it.tw) * 0.2, 0.25 + Math.sin(t * 0.7 + it.tw) * 0.3, Math.sin(t * 0.9 + it.tw) * 0.2); it.g.scale.setScalar(Math.max(0.001, pop)); });
      hero.head.getWorldPosition(hp);
      drops.forEach((d, i) => { const c = (((t * 0.75 + i / 6) % 1) + 1) % 1; d.m.material.opacity = S.sweat * Math.min(1, 2.2 * Math.sin(Math.PI * c)); // drops fade in and out at full size
        const side = i % 2 ? 1 : -1, row = Math.floor(i / 2); // always beside the head, never across the face
        d.m.position.set(hp.x + side * (0.4 + c * 0.3), hp.y + 0.02 + row * 0.17 + c * 0.3 - c * c * 0.5, hp.z - 0.02); d.m.scale.set(1, 1.5, 1); });
    };
  });
}
