// Scene 3 BHAY: fear shuts every door before it opens.
import { makeStage, THREE, RED } from "./stage.js";
import { FACE, mixFace, withBlink } from "./face2d.js";
export function start() {
  const st = makeStage({ seed: 33, shadowSize: 6 }), { K, S, scene, clamp01, TAU } = st, { geo, mat, basic, add } = K;
  st.run(() => {
    const g0 = new THREE.Group(); scene.add(g0);
    add(g0, geo.box(9.6, 0.34, 2.8), mat(0x3a3350), 0, -0.17, 0.1); add(g0, geo.box(9.6, 3.6, 0.22), mat(0x2c3158, { rough: 0.85 }), 0, 1.65, -1.2, { shadow: false });
    add(g0, geo.box(9.4, 0.14, 0.05), mat(0xe9e4f0), 0, 0.07, -1.07, { shadow: false }); st.blobShadow(g0, 16);
    add(g0, geo.box(9.0, 0.02, 1.0), mat(0x7a2238), 0, 0.012, 0.2, { shadow: false }); // runner carpet
    const DX = [-3, -1.5, 0, 1.5, 3];
    // door leaves are mostly self-lit, so the leaf's thin free edge never reads as a bright strip sweeping across the doorway
    const leafM = new THREE.MeshStandardMaterial({ color: 0x6e4a31, emissive: 0x9a6a46, emissiveIntensity: 0.6, roughness: 0.9, flatShading: true });
    const doors = DX.map((x) => { const g = new THREE.Group(); g.position.set(x, 0, -1.08); scene.add(g);
      add(g, geo.box(1.14, 2.2, 0.06), mat(0xe9e4f0), 0, 1.1, 0, { shadow: false });
      const lightM = basic(0xffb95a, { transparent: true }); add(g, new THREE.BoxGeometry(0.92, 2.0, 0.02), lightM, 0, 1.03, 0.03, { shadow: false, receive: false });
      const gl = st.glow(0xffc46a, 3.0, 0.5); gl.position.set(0, 1.1, 0.25); g.add(gl);
      const hinge = new THREE.Group(); hinge.position.set(-0.46, 0, 0.06); g.add(hinge);
      add(hinge, geo.box(0.92, 2.0, 0.07), leafM, 0.46, 1.03, 0); add(hinge, geo.box(0.6, 0.6, 0.03), mat(0x94623f), 0.46, 1.5, 0.04, { shadow: false }); add(hinge, geo.box(0.6, 0.7, 0.03), mat(0x94623f), 0.46, 0.6, 0.04, { shadow: false });
      add(hinge, geo.sphere(0.05), mat(0xf5b83d, { metal: 0.5 }), 0.8, 1.05, 0.07);
      const lock = new THREE.Group(); lock.position.set(0.02, 1.08, 0.2); g.add(lock);
      add(lock, geo.box(0.3, 0.26, 0.1), mat(0xf5b83d, { metal: 0.5, rough: 0.35 }), 0, 0, 0); add(lock, new THREE.TorusGeometry(0.1, 0.03, 16, 48, Math.PI), mat(0xcfd3e6, { metal: 0.7, rough: 0.3 }), 0, 0.13, 0);
      add(lock, new THREE.BoxGeometry(0.04, 0.09, 0.02), basic(0x1a1420), 0, -0.02, 0.055, { shadow: false });
      return { hinge, lightM, gl, lock }; });
    // the shadow figure on the wall
    const sh = new THREE.Group(); sh.position.set(0, 0, -1.03); scene.add(sh); // 0.01 in front of the door glow planes (z -1.04): never coplanar, so no z-fighting
    const shM = basic(0x05040a, { transparent: true, opacity: 0.86, depthWrite: false });
    const sAdd = (g, x, y, rz = 0, sx = 1, sy = 1) => { const m = new THREE.Mesh(g, shM); m.position.set(x, y, 0); m.rotation.z = rz; m.scale.set(sx, sy, 1); sh.add(m); return m; };
    sAdd(new THREE.CircleGeometry(0.42, 7), 0, 2.05); sAdd(new THREE.CircleGeometry(0.8, 5), 0, 1.0, Math.PI / 2 + 0.63, 1.25, 0.85);
    [-1, 1].forEach((s) => { sAdd(new THREE.PlaneGeometry(0.22, 1.2), s * 0.95, 1.75, -s * 0.9); for (let k = 0; k < 3; k++) sAdd(new THREE.CircleGeometry(0.2, 3), s * (1.42 + k * 0.1), 2.2 + k * 0.08, -s * (0.2 + k * 0.4), 0.5, 1.4);
      sAdd(new THREE.CircleGeometry(0.16, 3), s * 0.22, 2.48, -s * 0.3, 0.7, 1.5); });
    const eyeM = basic(RED, { transparent: true }); const sEyes = [-1, 1].map((s) => { const m = new THREE.Mesh(new THREE.CircleGeometry(0.075, 4), eyeM); m.position.set(s * 0.16, 2.1, 0.005); m.scale.set(1.5, 0.7, 1); m.rotation.z = -s * 0.3; sh.add(m); return m; });
    const hero = K.makeCharacter({ outfit: "hoodie" }); scene.add(hero.group);
    // REGRET stone
    const stone = new THREE.Group(); scene.add(stone);
    add(stone, new THREE.IcosahedronGeometry(0.78, 0), mat(0x6f7387, { rough: 0.9 }), 0, 0, 0).scale.set(1.2, 0.85, 0.9);
    const lab = st.sign("REGRET", 1.25, { cw: 640, ch: 170, stroke: "#14151f", strokeW: 16 }); lab.position.set(-0.05, 0.2, 0.74); stone.add(lab);
    const eBack = st.ease("back.out(2.5)");
    const BLINKS = [0.85, 5.6];
    return (t) => {
      // walk: 4.4 rad/s (about 1.4 steps a second) with small sine swings; the fear tremble is a slow 2 Hz shiver of a few pixels
      const f = S.fear, sad = S.sad, sw = Math.sin(S.walk) * S.step, tr = Math.sin(t * 13) * 0.005 * f;
      hero.group.position.set(S.hx + tr, 0.94 + sw * sw * 0.02 - sad * 0.06, 0.25);
      hero.group.rotation.set(-0.16 * f + sad * 0.22, 0.75 * S.step + 0.12, tr * 2);
      hero.legL.pivot.rotation.x = sw * 0.5; hero.legR.pivot.rotation.x = -sw * 0.5;
      hero.aim(hero.armL, -0.25 + 0.2 * f, -1 + 1.15 * f, 0.85 * f - sw * 0.2); hero.aim(hero.armR, 0.25 - 0.2 * f, -1 + 1.15 * f, 0.85 * f + sw * 0.2);
      hero.head.rotation.set(sad * 0.14 - f * 0.1, -0.55 * S.step + f * 0.05 + 0.2 * S.gx * f, sad * 0.1);
      const c1 = (t * 0.7) % 1;
      let e = mixFace({ ...FACE.hopeful, gazeX: 0.5 * S.step }, { ...FACE.fear, gazeX: S.gx, gazeY: S.gy, sweatY: c1, sweat: 0.8 * Math.min(1, 3 * Math.sin(Math.PI * c1)) }, S.ff); e.open *= 1 + 0.08 * Math.sin(t * 12) * S.ff; e.width *= 1 + 0.03 * Math.sin(t * 10) * S.ff;
      e = mixFace(e, { ...FACE.sad, tearY: S.tearY, tear: Math.min(1, S.tearY * 5 + 0.001) }, sad); hero.setFace(withBlink(e, t, BLINKS));
      hero.head.scale.set(1 - 0.08 * S.pop, 1 + 0.1 * S.pop, 1 - 0.08 * S.pop);
      let closed = 0;
      doors.forEach((d, i) => { const c = S["d" + i], l = S["l" + i]; closed += c / 5; d.hinge.rotation.y = -(1 - c) * 1.25; d.lightM.opacity = 1 - c; d.gl.material.opacity = 0.5 * (1 - c) * (0.9 + 0.1 * Math.sin(t * 3 + i));
        d.lock.scale.setScalar(Math.max(0.001, l)); });
      st.hemi.intensity = 1.35 - 0.45 * closed; st.key.intensity = 2.9 - 0.9 * closed;
      const s = S.shadow; sh.position.x = S.hx + 0.55; sh.scale.set((1.42 + 0.23 * s) * (1 + 0.02 * Math.sin(t * 4)), 1.38 + 0.22 * s, 1); shM.opacity = 0.86 * clamp01(s * 1.7); eyeM.opacity = clamp01(s * 2 - 0.6) * (0.75 + 0.25 * Math.sin(t * 9)); // the shadow looms up: it fades in and swells a little (no fast-moving claws)
      // the stone grows in as it drops the last half unit: every pixel it covers stays covered
      stone.visible = S.stone > 0.001; const sg = 0.25 + 0.75 * S.stone; stone.position.set(0.9, 0.62 * sg + (1 - S.stone) * (1 - S.stone) * 0.5, 0.45); stone.scale.set(sg * (1 + 0.07 * S.land), sg * (1 - 0.09 * S.land), sg * (1 + 0.07 * S.land)); stone.rotation.y = -0.15;
      lab.material.opacity = S.label; // the word fades in once the stone is down
      st.canvas.style.filter = S.grey > 0.001 ? "grayscale(" + S.grey.toFixed(3) + ") brightness(" + (1 + 0.12 * S.grey).toFixed(3) + ")" : "none";
    };
  });
}
