// Scene 6 DIRGHA SUTRATA: later quietly turns to never.
import { makeStage, THREE, RED } from "./stage.js";
import { FACE, mixFace, withBlink } from "./face2d.js";
export function start() {
  const st = makeStage({ seed: 66 }), { K, S, scene, clamp01, TAU } = st, { geo, mat, basic, add } = K;
  st.run(() => {
    st.island(5.2, 3.8, { back: 4.2 });
    // desk + chair back
    const desk = new THREE.Group(); desk.position.set(0, 0, 0.35); scene.add(desk);
    add(desk, geo.box(3.3, 0.12, 1.25), mat(0xb07a52), 0, 1.0, 0); add(desk, geo.box(3.1, 0.75, 0.08), mat(0x94623f), 0, 0.58, 0.5); [-1, 1].forEach((s) => add(desk, geo.box(0.12, 0.95, 1.1), mat(0x94623f), s * 1.5, 0.47, 0));
    add(scene, geo.box(0.9, 1.5, 0.14), mat(0x4f3596), 0, 1.25, -0.75);
    const hero = K.makeCharacter({ outfit: "vest" }); hero.group.position.set(0, 1.12, -0.42); scene.add(hero.group);
    // task cards standing in a row + the tomorrow tray
    const lineTex = st.textTex("", { cw: 256, ch: 320, bg: "#fff8dc", radius: 18, draw: (g) => { g.fillStyle = "#e3202b"; g.fillRect(0, 0, 256, 46); g.fillStyle = "#3a3f70"; [100, 160, 220, 280].forEach((y, i) => { g.fillRect(70, y - 12, i % 2 ? 120 : 150, 14); g.strokeStyle = "#3a3f70"; g.lineWidth = 6; g.strokeRect(24, y - 22, 30, 30); }); } });
    const tasks = Array.from({ length: 4 }, (_, i) => { const g = new THREE.Group(); scene.add(g);
      add(g, geo.box(0.46, 0.58, 0.03), mat(0xfff8dc), 0, 0, 0); const f = new THREE.Mesh(new THREE.PlaneGeometry(0.44, 0.56), new THREE.MeshBasicMaterial({ map: lineTex, toneMapped: false })); f.position.z = 0.017; g.add(f);
      const stamp = st.sign("LATER", 0.44, { cw: 420, ch: 150, color: "#e3202b", draw: (c, w, h) => { c.strokeStyle = "#e3202b"; c.lineWidth = 14; c.beginPath(); c.roundRect(10, 10, w - 20, h - 20, 22); c.stroke(); } }); stamp.position.set(0, -0.02, 0.03); stamp.rotation.z = 0.22 - i * 0.07; g.add(stamp);
      return { g, stamp, x0: -1.32 + i * 0.52, rz: (st.rnd() - 0.5) * 0.5, vx: 0.6 + st.rnd() * 1.6, vz: 0.5 + st.rnd() * 1.2 }; });
    const tray = new THREE.Group(); tray.position.set(1.05, 1.06, 0.55); scene.add(tray);
    add(tray, geo.box(0.8, 0.06, 0.6), mat(0x23264a), 0, 0.03, 0); const tl2 = st.sign("TOMORROW", 0.74, { cw: 640, ch: 130, bg: "#e3202b", radius: 20 }); tl2.position.set(0, 0.2, -0.34); tray.add(tl2);
    const todo = st.sign("TO-DO", 0.6, { cw: 420, ch: 130, bg: "#14151f", radius: 24 }); todo.position.set(-0.55, 0.86, 0.985); scene.add(todo);
    // wall calendar flipping TOMORROW
    const cal = new THREE.Group(); cal.position.set(1.65, 2.75, -1.66); scene.add(cal);
    add(cal, geo.box(1.25, 1.1, 0.05), mat(0xf4f1fb), 0, 0, 0); add(cal, geo.box(1.25, 0.24, 0.07), mat(RED), 0, 0.45, 0.01);
    const pTex = st.textTex("TOMORROW", { cw: 640, ch: 420, bg: "#ffffff", color: "#14151f", font: 'italic 900 104px "Mont"' });
    const base = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 0.78), new THREE.MeshBasicMaterial({ map: pTex, toneMapped: false })); base.position.set(0, -0.1, 0.03); cal.add(base);
    const page = new THREE.Group(); page.position.set(0, 0.3, 0.045); cal.add(page); const pageM = new THREE.MeshBasicMaterial({ map: pTex, toneMapped: false, side: THREE.DoubleSide, transparent: true }), pm = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 0.78), pageM); pm.position.y = -0.4; page.add(pm);
    // LATER / NEVER block
    const block = new THREE.Group(); scene.add(block);
    const bm = add(block, geo.box(2.7, 0.95, 0.95), mat(0x23264a), 0, 0, 0);
    const fL = st.sign("LATER", 2.5, { cw: 800, ch: 270 }); fL.position.z = 0.48; block.add(fL);
    const fN = st.sign("NEVER", 2.62, { cw: 800, ch: 280, bg: "#e3202b", radius: 0 }); fN.position.y = 0.48; fN.rotation.x = -Math.PI / 2; block.add(fN);
    const bGlow = st.glow(RED, 5, 0); block.add(bGlow);
    const eBack = st.ease("back.out(2.5)");
    return (t) => {
      const sh = S.shrug, sk = S.shock, br = Math.sin(t * 2.4);
      hero.group.position.set(0, 1.12 + sh * 0.05 + br * 0.006, -0.42 - sk * 0.08); hero.group.rotation.set(-0.12 * sk, 0, 0); hero.group.scale.set(1, 1 + sh * 0.03, 1);
      hero.aim(hero.armL, -0.25 - 0.75 * sh - 0.5 * sk, -1 + 1.25 * sh + 1.9 * sk, 0.35 * sh + 0.2 * sk); hero.aim(hero.armR, 0.25 + 0.75 * sh + 0.5 * sk, -1 + 1.25 * sh + 1.9 * sk, 0.35 * sh + 0.2 * sk);
      hero.head.rotation.set(0.22 * S.look - 0.3 * sk - 0.2 * S.up * (1 - sk), -0.45 * S.look, 0.16 * sh);
      let e = mixFace({ ...FACE.bored, gazeX: -0.7 * S.look, gazeY: -0.5 * S.look, curve: 0.1 }, FACE.easy, S.ez); e = mixFace(e, { ...FACE.easy, gazeY: 0.8, openL: 0.9, openR: 0.9 }, S.up); e = mixFace(e, { ...FACE.shocked, gazeY: 0.6 }, sk);
      hero.setFace(withBlink(e, t, [0.9, 2.8, 5.75])); hero.head.scale.set(1 - 0.08 * S.pop, 1 + 0.1 * S.pop, 1 - 0.08 * S.pop);
      tasks.forEach((k, i) => { const s = S["s" + i], m = S["m" + i], f = S.fall;
        k.stamp.scale.setScalar(Math.max(0.001, s) * (1 + 0.6 * (1 - clamp01(s)))); k.stamp.visible = s > 0.01;
        const px = 1.05 + (i - 1.5) * 0.03, py = 1.11 + i * 0.035, x = k.x0 + (px - k.x0) * m, y = 1.36 + (py - 1.36) * m + Math.sin(m * Math.PI) * 0.55, z = 0.9 + (0.55 - 0.9) * m;
        k.g.position.set(x + f * k.vx * (i % 2 ? 1 : 0.4), y + f * 0.5 - f * f * 2.4 * m, z + f * k.vz); k.g.rotation.set(-0.28 + (-Math.PI / 2 + 0.28) * m + f * 0.9 * (i % 2 ? 1 : -1), k.rz * m + f * 0.7, f * 0.8 * k.rz); });
      st.dropPage(page, pageM, S.cal >= 7 ? 0 : S.cal % 1, 0.3); // TOMORROW pages drop off one after another
      const bi = S.blockIn; block.visible = bi > 0.001; block.position.set(0, 3.16 + Math.sin(t * 1.8) * 0.04 * (1 - sk), 0.1); block.scale.setScalar(Math.max(0.001, bi) * 0.8);
      block.rotation.set(S.rot * Math.PI / 2, 0, 0); bGlow.material.opacity = 0.4 * clamp01((S.rot - 0.7) * 3.3); bm.material.color.set(0x23264a).lerp(new THREE.Color(0x7a1220), clamp01((S.rot - 0.5) * 2));
    };
  });
}
