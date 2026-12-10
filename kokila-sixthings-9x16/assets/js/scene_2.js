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
    const stripes = Array.from({ length: 8 }, () => add(tm, new THREE.BoxGeometry(0.86, 0.012, 0.07), mat(0x3a3f70), 0, 0.218, 0, { shadow: false }));
    [-1, 1].forEach((s) => { const p = add(tm, geo.box(0.07, 0.9, 0.07), mat(0x8b90b8, { metal: 0.6, rough: 0.35 }), s * 0.52, 0.6, 1.02); p.rotation.x = -0.16; });
    add(tm, geo.box(1.14, 0.09, 0.09), mat(RED), 0, 1.02, 0.95);
    const hero = K.makeCharacter({ pj: 0xfbe3b0 }); scene.add(hero.group);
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
    const yTex = Array.from({ length: 12 }, (_, i) => st.textTex(String(2026 + i), { cw: 512, ch: 220, color: "#15172c" }));
    const yNum = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.52), new THREE.MeshBasicMaterial({ map: yTex[0], transparent: true, toneMapped: false })); yNum.position.set(0, -0.12, 0.06); yp.add(yNum);
    // flying busywork: emails, task cards, phone notifications
    const items = Array.from({ length: 13 }, (_, i) => { const g = new THREE.Group(), k = i % 3; scene.add(g);
      if (k === 0) { add(g, geo.box(0.5, 0.34, 0.03), mat(0xf4f1fb), 0, 0, 0); const f = add(g, new THREE.ConeGeometry(0.2, 0.16, 3), mat(RED), 0, 0.06, 0.02, { shadow: false }); f.rotation.z = Math.PI; f.scale.set(1.25, 1, 0.1); }
      else if (k === 1) { add(g, geo.box(0.4, 0.5, 0.03), mat(0xfff3c9), 0, 0, 0); for (let j = 0; j < 3; j++) { add(g, new THREE.BoxGeometry(0.2, 0.03, 0.01), basic(0x3a3f70), 0.05, 0.13 - j * 0.13, 0.02, { shadow: false }); add(g, new THREE.BoxGeometry(0.05, 0.05, 0.01), basic(RED), -0.12, 0.13 - j * 0.13, 0.02, { shadow: false }); } }
      else { add(g, geo.box(0.28, 0.5, 0.04), mat(0x15172c), 0, 0, 0); add(g, new THREE.BoxGeometry(0.23, 0.42, 0.01), basic(0x3b6cff), 0, 0, 0.022, { shadow: false }); add(g, new THREE.SphereGeometry(0.07, 10, 8), basic(RED), 0.13, 0.24, 0.03, { shadow: false }); }
      return { g, ph: st.rnd() * 6.28, sp: (1.1 + st.rnd() * 1.5) * (i % 2 ? 1 : -1), r: 1.25 + st.rnd() * 0.75, y: 0.7 + st.rnd() * 1.9, tw: st.rnd() * 6 }; });
    const drops = Array.from({ length: 8 }, (_, i) => ({ m: add(scene, new THREE.SphereGeometry(0.045, 10, 8), basic(0x9fd8ff), 0, 0, 0, { shadow: false }), a: (i / 8) * TAU + 0.4 }));
    const hp = new THREE.Vector3();
    return (t) => {
      const ph = S.phase, r = S.run, sl = S.slump, sw = Math.sin(ph);
      hero.group.position.set(0, 1.14 + Math.abs(sw) * 0.07 * r - sl * 0.12, 0.05 - sl * 0.1);
      hero.group.rotation.set(0.2 * r + sl * 0.3, sw * 0.12 * r, 0);
      hero.legL.pivot.rotation.x = sw * 1.15 * r - sl * 0.45; hero.legR.pivot.rotation.x = -sw * 1.15 * r - sl * 0.45;
      hero.armL.pivot.rotation.set(-sw * 1.3 * r - 0.25 * r - sl * 0.4, 0, Math.PI - 0.15); hero.armR.pivot.rotation.set(sw * 1.3 * r - 0.25 * r - sl * 0.4, 0, Math.PI + 0.15);
      hero.head.rotation.set(-0.1 * r - sl * 0.05 + Math.sin(ph * 2) * 0.04 * r - 0.18 * S.gy + 0.12 * S.sigh, 0.2 - sl * 0.1 + 0.25 * S.gx, sl * 0.12);
      const e = mixFace({ ...FACE.frantic, gazeY: S.gy, gazeX: S.gx, sweatY: (t * 0.9) % 1 }, { ...FACE.exhausted, sweatY: (t * 0.5) % 1 }, S.ex);
      e.open *= (0.8 + 0.3 * Math.sin(ph * 0.5) * (1 - S.ex)) * (1 + 0.5 * S.sigh); e.width *= 1 - 0.2 * S.sigh; hero.setFace(withBlink(e, t, 2));
      hero.head.scale.set(1 + 0.1 * S.pop, 1 - 0.1 * S.pop, 1 + 0.1 * S.pop);
      stripes.forEach((m, i) => { m.position.z = 1.0 - ((((i / 8) * 2.05 + ph * 0.11) % 2.05) + 2.05) % 2.05; });
      fill.scale.x = Math.max(0.001, 2.84 * S.bar); fill.position.x = -1.42 + 1.42 * S.bar;
      pct.material.color.setRGB(1, 1 - 0.85 * S.zero, 1 - 0.85 * S.zero); pct.scale.setScalar(1 + 0.25 * S.zero * (0.7 + 0.3 * Math.sin(t * 22))); pctGlow.material.opacity = 0.55 * S.zero;
      yp.scale.setScalar(Math.max(0.001, S.yearIn)); const yi = Math.min(11, Math.floor(S.year)), fr = S.year - yi;
      yNum.material.map = yTex[yi]; yNum.scale.y = S.year >= 11 ? 1 : 0.25 + 0.75 * Math.abs(Math.cos(fr * Math.PI));
      items.forEach((it, i) => { const a = it.ph + t * it.sp, pop = clamp01(S.items * 1.3 - i * 0.02);
        const fw = clamp01(Math.sin(a) * 3), yy = it.y + (fw * ((it.y < 1.9 ? Math.min(it.y, 1.2) : Math.max(it.y, 2.75)) - it.y)); // items never cross in front of the face
        it.g.position.set(Math.cos(a) * it.r * 0.95, yy + Math.sin(t * 2 + it.tw) * 0.12, Math.sin(a) * it.r * 0.75 + 0.1); it.g.rotation.set(Math.sin(t * 1.7 + it.tw) * 0.5, -a + 1.2 + t * 0.6, Math.sin(t * 2.3 + it.tw) * 0.4); it.g.scale.setScalar(Math.max(0.001, pop)); });
      hero.head.getWorldPosition(hp);
      drops.forEach((d, i) => { const c = (((t * 1.9 + i / 8) % 1) + 1) % 1, s = S.sweat * Math.sin(Math.PI * c);
        d.m.position.set(hp.x + Math.cos(d.a) * (0.3 + c * 0.45), hp.y + 0.2 + Math.sin(d.a) * 0.15 + c * 0.5 - c * c * 0.9, hp.z + 0.15 + Math.sin(d.a) * 0.2); d.m.scale.set(s, s * 1.5, s); });
    };
  });
}
