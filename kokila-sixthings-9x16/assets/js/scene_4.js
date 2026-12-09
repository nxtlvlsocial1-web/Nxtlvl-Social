// Scene 4 KRODH: anger burns the bridge and the reputation.
import { makeStage, THREE, RED } from "./stage.js";
export function start() {
  const st = makeStage({ seed: 44, shadowSize: 6 }), { K, S, scene, clamp01, TAU } = st, { geo, mat, basic, add } = K;
  st.run(() => {
    const HX = -1.45, OX = 1.4;
    [[HX - 0.3, 1.45], [OX, 0.95]].forEach(([x, r]) => { add(scene, geo.cyl(r, r * 0.62, 0.7), mat(0x3a3350), x, -0.35, 0); add(scene, geo.cyl(r * 0.96, r * 0.96, 0.05), mat(0x4a5a9a), x, 0.01, 0, { shadow: false }); });
    st.blobShadow(scene, 14, -1.4);
    const hero = K.makeCharacter({ pj: 0xfbe3b0 }); hero.group.position.set(HX, 0.94, 0.1); scene.add(hero.group);
    const other = K.makeCharacter({ pj: 0x39b8a6, hair: 0x8a4b22, pants: 0x4a3a6a, skin: 0xe8a98a }); other.group.position.set(OX, 0.94, 0); scene.add(other.group);
    // pressure gauge
    const gauge = new THREE.Group(); gauge.position.set(HX - 1.0, 0, -0.15); gauge.rotation.y = 0.25; scene.add(gauge);
    add(gauge, geo.cyl(0.05, 0.07, 1.5), mat(0x8b90b8, { metal: 0.6, rough: 0.35 }), 0, 0.75, 0); add(gauge, geo.cyl(0.25, 0.3, 0.1), mat(0x23264a), 0, 0.05, 0);
    const dial = new THREE.Group(); dial.position.set(0, 1.9, 0); gauge.add(dial);
    add(dial, geo.cyl(0.6, 0.6, 0.16).rotateX(Math.PI / 2), mat(0x23264a), 0, 0, 0);
    const face = new THREE.Mesh(new THREE.CircleGeometry(0.52, 40), new THREE.MeshBasicMaterial({ toneMapped: false, map: st.textTex("", { cw: 512, ch: 512, draw: (g) => { g.fillStyle = "#f4f1fb"; g.beginPath(); g.arc(256, 256, 256, 0, 7); g.fill();
      [["#35d07f", 0.75, 1.25], ["#f5b83d", 1.25, 1.75], ["#e3202b", 1.75, 2.25]].forEach(([c, a, b]) => { g.strokeStyle = c; g.lineWidth = 70; g.beginPath(); g.arc(256, 256, 190, a * Math.PI, b * Math.PI); g.stroke(); }); } }) }));
    face.position.z = 0.085; dial.add(face);
    const needle = new THREE.Group(); needle.position.z = 0.1; dial.add(needle); add(needle, new THREE.BoxGeometry(0.05, 0.44, 0.02), basic(0x14151f), 0, 0.18, 0, { shadow: false }); add(dial, new THREE.SphereGeometry(0.06, 12, 8), basic(0x14151f), 0, 0, 0.11, { shadow: false });
    // glowing bridge
    const planks = Array.from({ length: 5 }, (_, i) => { const x = HX + 1.25 + i * 0.36, m = add(scene, geo.box(0.3, 0.07, 0.8), new THREE.MeshStandardMaterial({ color: 0x9fe8ff, emissive: 0x4fd0ff, emissiveIntensity: 1.2, flatShading: true }), x, 0, 0.05);
      const gl = st.glow(0x6fdcff, 1.0, 0.35); gl.position.set(x, 0.05, 0.05); scene.add(gl); return { m, gl, x, i, r: st.rnd() - 0.5 }; });
    // five reputation stars
    const starShape = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = (i / 10) * TAU + Math.PI / 2, r = i % 2 ? 0.085 : 0.2; starShape[i ? "lineTo" : "moveTo"](Math.cos(a) * r, Math.sin(a) * r); }
    const starGeo = new THREE.ExtrudeGeometry(starShape, { depth: 0.06, bevelEnabled: false }); starGeo.center();
    const stars = Array.from({ length: 5 }, (_, i) => { const m = add(scene, starGeo, new THREE.MeshStandardMaterial({ color: 0xffd45e, emissive: 0xffb020, emissiveIntensity: 0.9, flatShading: true }), 0, 0, 0);
      const gl = st.glow(0xffe2a0, 0.8, 0.5); scene.add(gl);
      const bits = Array.from({ length: 6 }, (_, k) => ({ m: add(scene, new THREE.OctahedronGeometry(0.07, 0), basic(0xffd45e, { transparent: true }), 0, 0, 0, { shadow: false }), a: (k / 6) * TAU + st.rnd(), v: 1.2 + st.rnd() * 1.4 }));
      return { m, gl, bits, x: HX - 0.9 + i * 0.45, t0: 5.02 + i * 0.1 }; });
    const puffs = Array.from({ length: 10 }, (_, i) => ({ m: add(scene, new THREE.IcosahedronGeometry(0.11, 0), basic(0xf4f1fb, { transparent: true }), 0, 0, 0, { shadow: false }), s: i % 2 ? 1 : -1, o: Math.floor(i / 2) / 5 }));
    const eBack = st.ease("back.out(2.5)"), hp = new THREE.Vector3();
    return (t) => {
      const rg = S.rage, jit = Math.sin(t * 52) * 0.012 * rg;
      hero.group.position.set(HX + jit, 0.94, 0.1); hero.group.rotation.set(0.08 * rg - 0.1 * S.shock, 0.35, jit);
      hero.aim(hero.armL, -0.3 - 0.3 * S.shock, -1 + 0.5 * rg + 1.2 * S.shock, 0.3 * rg); hero.aim(hero.armR, 0.3 + 0.3 * S.shock, -1 + 0.5 * rg + 1.2 * S.shock, 0.3 * rg);
      hero.head.rotation.set(0.05 * rg - 0.25 * S.shock, 0, jit * 3);
      hero.setFlush(S.flush);
      hero.setFace({ eyeL: S.eye, eyeR: S.eye, wide: S.wide, pupil: S.pupil, squeeze: 0.25 * rg, brow: S.brow, open: S.mOpen, w: S.mW, smile: S.smile, teeth: S.teeth });
      other.group.rotation.y = -0.75 + S.turn * 2.6; other.group.position.y = 0.94 - 0.04 * S.turn; other.head.rotation.set(0.3 * S.turn, 0, 0);
      other.setFace({ eyeL: S.oEye, eyeR: S.oEye, brow: S.turn, open: 0, w: 0.6, smile: S.oSmile, teeth: 0 });
      needle.rotation.z = 2.1 - 4.2 * S.needle + (S.needle > 0.99 ? Math.sin(t * 60) * 0.06 : 0); dial.position.x = S.needle > 0.99 ? Math.sin(t * 70) * 0.012 : 0;
      planks.forEach((p) => { const mid = Math.abs(p.i - 2) / 2, c = S.crack, f = S.brk, side = p.i < 2 ? -1 : p.i > 2 ? 1 : 0;
        p.m.position.set(p.x + side * f * 0.25 * (1 - mid), -c * 0.12 * (1 - mid) + Math.sin(t * 60 + p.i) * 0.02 * c * (1 - f) - f * f * (3.2 + (1 - mid) * 2.5), 0.05);
        p.m.rotation.set(f * p.r * 6, 0, side * (c * 0.25 + f * 1.4) * (1 - mid * 0.6) + (side === 0 ? f * 2 : 0));
        p.m.material.emissiveIntensity = 1.2 * (1 - clamp01(c * 0.5 + f * 2)); p.gl.material.opacity = 0.35 * (1 - clamp01(c * 0.4 + f * 3)); p.gl.position.y = p.m.position.y; });
      stars.forEach((s, i) => { const pop = eBack(clamp01(S.stars * 2.2 - i * 0.24)), u = t - s.t0, fall = clamp01(u / 0.3), hit = u > 0.3;
        const y = 3.05 - fall * fall * 2.95; s.m.visible = !hit && pop > 0.001; s.m.position.set(s.x, y, 0.35); s.m.scale.setScalar(Math.max(0.001, pop)); s.m.rotation.set(0, 0, fall * 2.5 * (i % 2 ? 1 : -1) + Math.sin(t * 3 + i) * 0.1);
        s.gl.visible = s.m.visible; s.gl.position.copy(s.m.position); s.gl.material.opacity = 0.5 * pop * (1 - fall * 0.6);
        const w = (u - 0.3) / 0.45; s.bits.forEach((b) => { b.m.visible = hit && w < 1; if (!b.m.visible) return; b.m.position.set(s.x + Math.cos(b.a) * b.v * w * 0.6, 0.1 + Math.abs(Math.sin(b.a)) * b.v * w * 0.9 - w * w * 0.9, 0.35 + Math.sin(b.a * 2) * 0.3 * w); b.m.rotation.set(w * 9, w * 7, 0); b.m.material.opacity = 1 - w; }); });
      hero.head.getWorldPosition(hp);
      puffs.forEach((p) => { const c = (((t * 1.6 + p.o) % 1) + 1) % 1, a = S.steam * Math.sin(Math.PI * c);
        p.m.position.set(hp.x + p.s * (0.38 + c * 0.3), hp.y + 0.02 + c * 0.8, hp.z - 0.02); p.m.scale.setScalar(Math.max(0.001, (0.5 + c * 1.4) * (a > 0 ? 1 : 0))); p.m.material.opacity = 0.9 * a; p.m.rotation.set(c * 3, c * 2, 0); });
    };
  });
}
