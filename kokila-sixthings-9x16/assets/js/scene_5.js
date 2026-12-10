// Scene 5 ALASYA: the dream stays a dream.
import { makeStage, THREE, RED, canvasTex } from "./stage.js";
import { FACE, mixFace, withBlink } from "./face2d.js";
export function start() {
  const st = makeStage({ seed: 55 }), { K, S, scene, clamp01, TAU } = st, { geo, mat, basic, add } = K;
  st.run(() => {
    st.island(5.0, 3.8, { back: 3.4, left: 3.4 });
    add(scene, geo.cyl(1.5, 1.5, 0.04), mat(0x514a78), 0.2, 0.02, 0.4, { shadow: false });
    // couch
    const couch = new THREE.Group(); couch.position.set(0.2, 0, -0.75); scene.add(couch);
    const cM = mat(0x6a48c8), cD = mat(0x4f3596);
    add(couch, geo.box(2.5, 0.42, 1.05), cD, 0, 0.26, 0); add(couch, geo.box(2.5, 1.0, 0.32), cM, 0, 0.75, -0.42); [-1, 1].forEach((s) => { add(couch, geo.box(0.3, 0.72, 1.05), cM, s * 1.25, 0.4, 0); add(couch, geo.box(1.0, 0.16, 0.8), cM, s * 0.52, 0.53, 0.08); });
    add(couch, geo.box(0.5, 0.5, 0.18), mat(RED), -0.85, 0.85, -0.2).rotation.set(-0.25, 0.2, 0.3);
    const hero = K.makeCharacter({ outfit: "tee" }); hero.group.position.set(0.25, 1.08, -0.62); hero.group.rotation.set(-0.42, 0, 0.06); scene.add(hero.group);
    hero.legL.pivot.rotation.set(-1.15, 0.12, 0); hero.legR.pivot.rotation.set(-1.25, -0.2, 0);
    hero.aim(hero.armL, -0.75, -0.6, 0.4);
    // phone in the right hand. `grip` sits at the hand centre and only rotates; the phone body lies flat against the palm
    // (its back 0.005 clear of the hand sphere) and finger tips wrap its edges, so nothing passes through anything at any angle.
    const grip = new THREE.Group(); grip.position.set(0, hero.armR.len, 0); hero.armR.pivot.add(grip);
    const phone = new THREE.Group(); phone.position.set(0, 0.13, -0.1225); grip.add(phone);
    add(phone, geo.box(0.22, 0.4, 0.035), mat(0x2f55d4, { rough: 0.4 }), 0, 0, 0); add(phone, geo.box(0.07, 0.07, 0.012), mat(0x9fb4ff, { rough: 0.3 }), -0.055, 0.14, 0.02, { shadow: false }); add(phone, geo.box(0.2, 0.38, 0.004), mat(0x0f1020), 0, 0, -0.0165, { shadow: false });
    const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.18, 0.35), new THREE.MeshBasicMaterial({ toneMapped: false, map: canvasTex(64, 256, (g) => { ["#3b6cff", "#e3202b", "#35d07f", "#f5b83d", "#b06cff", "#3bd0ff"].forEach((c, i) => { g.fillStyle = "#f4f1fb"; g.fillRect(0, i * 43, 64, 43); g.fillStyle = c; g.fillRect(6, i * 43 + 7, 52, 29); }); }) }));
    scr.material.map.repeat.set(1, 0.5); scr.position.z = -0.0198; scr.rotation.y = Math.PI; phone.add(scr);
    [-0.1, -0.05, 0.0].forEach((y) => { const f = add(phone, K.cg.capsule(0.021, 0.05), hero.skin, -0.092, y, -0.036, { shadow: false }); f.rotation.z = Math.PI / 2; add(phone, K.cg.sphere(0.024), hero.skin, -0.118, y, -0.012, { shadow: false }); });
    { const th = add(phone, K.cg.capsule(0.024, 0.05), hero.skin, 0.088, -0.08, -0.036, { shadow: false }); th.rotation.z = Math.PI / 2 - 0.5; add(phone, K.cg.sphere(0.026), hero.skin, 0.118, -0.1, -0.012, { shadow: false }); }
    const pl = new THREE.PointLight(0x7fb0ff, 1.6, 2.2, 1.6); pl.position.set(0, 0, -0.3); phone.add(pl);
    // dream bubble with a rocket
    const bub = new THREE.Group(); scene.add(bub);
    const shell = new THREE.Mesh(new THREE.SphereGeometry(0.82, 64, 40), new THREE.MeshStandardMaterial({ color: 0xbcd4ff, transparent: true, opacity: 0.2, roughness: 0.3, depthWrite: false })); bub.add(shell);
    const edges = new THREE.LineSegments(new THREE.EdgesGeometry(shell.geometry), new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.3 })); bub.add(edges); edges.visible = false;
    add(bub, geo.box(0.8, 0.1, 0.6), mat(0x8b90b8), -0.25, -0.55, 0); add(bub, geo.box(0.06, 0.7, 0.06), mat(0xe3202b), -0.6, -0.2, 0);
    const rocket = new THREE.Group(); rocket.position.set(-0.25, -0.5, 0); bub.add(rocket);
    add(rocket, geo.cyl(0.14, 0.14, 0.5), mat(0xf4f1fb), 0, 0.33, 0); add(rocket, geo.cone(0.14, 0.26), mat(RED), 0, 0.71, 0); [0, 1, 2].forEach((i) => { const f = add(rocket, geo.box(0.04, 0.2, 0.16), mat(RED), Math.sin((i * TAU) / 3) * 0.15, 0.16, Math.cos((i * TAU) / 3) * 0.15); f.rotation.y = (i * TAU) / 3; });
    add(rocket, new THREE.SphereGeometry(0.05, 48, 24), basic(0x3b6cff), 0, 0.42, 0.135, { shadow: false });
    const fz = Array.from({ length: 6 }, (_, i) => ({ m: add(bub, new THREE.SphereGeometry(0.07, 48, 24), basic(0xb9bdd6, { transparent: true }), 0, 0, 0, { shadow: false }), a: (i / 6) * TAU }));
    const trail = [0.16, 0.11, 0.07].map((r) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 48, 24), shell.material); scene.add(m); return m; });
    // wall calendar with empty pages
    const cal = new THREE.Group(); cal.position.set(1.42, 2.35, -1.66); scene.add(cal);
    add(cal, geo.box(0.95, 1.1, 0.05), mat(0xf4f1fb), 0, 0, 0); add(cal, geo.box(0.95, 0.24, 0.07), mat(RED), 0, 0.45, 0.01);
    // empty pages: the day number in the header counts up (a clean swap that holds) while a soft shade is wiped off each new blank page
    const dayTex = Array.from({ length: 7 }, (_, i) => st.textTex("DAY " + (i + 1), { cw: 512, ch: 130, font: '800 92px "Inter"' }));
    const dayM = new THREE.MeshBasicMaterial({ map: dayTex[0], transparent: true, toneMapped: false }); { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.82, 0.208), dayM); m.position.set(0, 0.45, 0.047); cal.add(m); }
    const shade = new THREE.Mesh(new THREE.PlaneGeometry(0.89, 0.84), basic(0x1b1f44, { transparent: true, opacity: 0.2, depthWrite: false })); shade.position.z = 0.03; cal.add(shade);
    const cEl = ["c3", "c2", "c1"].map((id) => document.getElementById(id)), bp = new THREE.Vector3(), hp = new THREE.Vector3(), np = new THREE.Vector3();
    return (t) => {
      const y = S.yawn, br = Math.sin(t * 2.2);
      hero.head.rotation.set(0.3 - y * 0.36 + br * 0.015 - 0.22 * Math.max(0, S.gy), 0.12 - 0.25 * Math.max(0, S.gy), 0.08 + y * 0.05); hero.group.position.y = 1.08 + br * 0.008;
      const sw = S.show; hero.aim(hero.armR, -0.3 + 0.75 * sw, -0.5 + Math.sin(t * 5.5) * 0.02 * (1 - sw) - 0.15 * sw, 0.8); grip.rotation.order = "ZYX"; grip.rotation.set(-0.9 * (1 - sw), (Math.PI / 2) * sw, (-Math.PI / 4) * sw); // sw: the arm drops and the screen faces camera
      scr.material.map.offset.y = (t * 0.11) % 1; // a slow feed scroll (about one pixel a frame)
      let e = mixFace({ ...FACE.bored, gazeY: S.gy }, FACE.yawn, y); e = mixFace(e, { ...FACE.blank, gazeY: S.gy }, S.bl * (1 - y)); hero.setFace(withBlink(e, t, [0.5, 3.35, 5.7]));
      hero.head.scale.set(1 + 0.07 * S.pop, 1 - 0.1 * S.pop, 1 + 0.07 * S.pop);
      const b = S.bub, bi = S.bubIn; bp.set(-0.78 - b * 0.45, 2.78 + b * 0.4 + Math.sin(t * 1.6) * 0.04, -0.6 - b * 0.4);
      bub.position.copy(bp); bub.scale.setScalar(Math.max(0.001, bi * (1 - 0.52 * b))); bub.rotation.y = 0.25 + Math.sin(t * 0.9) * 0.08; shell.material.opacity = 0.2 * (1 - 0.4 * b); edges.material.opacity = 0.3 * (1 - 0.5 * b);
      hero.head.getWorldPosition(hp); trail.forEach((m, i) => { const k = (i + 1) / 4; m.position.lerpVectors(bp, hp, 0.42 + k * 0.42); m.position.y += 0.25 * (1 - k); m.scale.setScalar(Math.max(0.001, bi * (1 - 0.6 * b))); });
      const f = S.fizz; rocket.rotation.z = -0.16 * clamp01(f * 3); rocket.position.y = -0.5 + Math.sin(clamp01(f * 4) * Math.PI) * 0.06;
      fz.forEach((p) => { p.m.visible = f > 0 && f < 1; p.m.position.set(-0.25 + Math.cos(p.a) * f * 0.35, -0.48 + f * 0.12, Math.sin(p.a) * f * 0.35); p.m.scale.setScalar(0.5 + f * 1.6); p.m.material.opacity = 0.8 * (1 - f); });
      np.copy(bp); np.x += 0.42 * bub.scale.x; np.y += 0.1;
      [S.n3, S.n2, S.n1].forEach((n, i) => st.place(cEl[i], np, 0, clamp01(n), 1)); // the countdown numbers fade in and out at full size
      st.flipShade(shade, S.cal % 1, -0.53, 0.84, S.cal > 0.001 && S.cal < 5.999); dayM.map = dayTex[Math.min(6, Math.floor(S.cal + 1e-6))];
    };
  });
}
