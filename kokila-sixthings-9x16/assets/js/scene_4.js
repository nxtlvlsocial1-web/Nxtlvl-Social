// Scene 4 KRODH: anger burns the bridge and the reputation.
import { makeStage, THREE, RED } from "./stage.js";
import { FACE, mixFace, withBlink } from "./face2d.js";
export function start() {
  const st = makeStage({ seed: 44, shadowSize: 6 }), { K, S, scene, clamp01, TAU } = st, { geo, mat, basic, add } = K;
  st.run(() => {
    const HX = -1.45, OX = 1.4;
    [[HX - 0.3, 1.45], [OX, 0.95]].forEach(([x, r]) => { add(scene, geo.cyl(r, r * 0.62, 0.7), mat(0x3a3350), x, -0.35, 0); add(scene, geo.cyl(r * 0.96, r * 0.96, 0.05), mat(0x4a5a9a), x, 0.01, 0, { shadow: false }); });
    st.blobShadow(scene, 14, -1.4);
    const hero = K.makeCharacter({ outfit: "polo" }); hero.group.position.set(HX, 0.94, 0.1); scene.add(hero.group);
    const other = K.makeCharacter({ outfit: "kurta", hairStyle: "bob", hair: 0x8a4b22, skin: 0xe8a98a, irisPaint: ["#12352c", "#2f8f6f", "#8fe0b0"], browPaint: "#6a3516" }); other.group.position.set(OX, 0.94, 0); scene.add(other.group);
    // pressure gauge
    const gauge = new THREE.Group(); gauge.position.set(HX - 1.0, 0, -0.15); gauge.rotation.y = 0.25; scene.add(gauge);
    add(gauge, geo.cyl(0.05, 0.07, 1.0), mat(0x8b90b8, { metal: 0.6, rough: 0.35 }), 0, 0.5, 0); add(gauge, geo.cyl(0.25, 0.3, 0.1), mat(0x23264a), 0, 0.05, 0);
    const dial = new THREE.Group(); dial.position.set(0, 1.42, 0); gauge.add(dial);
    add(dial, geo.cyl(0.6, 0.6, 0.16).rotateX(Math.PI / 2), mat(0x23264a), 0, 0, 0);
    const face = new THREE.Mesh(new THREE.CircleGeometry(0.52, 64), new THREE.MeshBasicMaterial({ toneMapped: false, map: st.textTex("", { cw: 512, ch: 512, draw: (g) => { g.fillStyle = "#f4f1fb"; g.beginPath(); g.arc(256, 256, 256, 0, 7); g.fill();
      [["#35d07f", 0.75, 1.25], ["#f5b83d", 1.25, 1.75], ["#e3202b", 1.75, 2.25]].forEach(([c, a, b]) => { g.strokeStyle = c; g.lineWidth = 70; g.beginPath(); g.arc(256, 256, 190, a * Math.PI, b * Math.PI); g.stroke(); }); } }) }));
    face.position.z = 0.085; dial.add(face);
    // the reading is a wedge that fills up behind the needle: its leading edge sweeps, and what it covers stays covered (a bare thin needle would strobe)
    const wedge = new THREE.Mesh(new THREE.CircleGeometry(0.44, 48, 0, 0.01), basic(0x14151f, { transparent: true, opacity: 0.6 })); wedge.position.z = 0.092; dial.add(wedge);
    const needle = new THREE.Group(); needle.position.z = 0.1; dial.add(needle); add(needle, new THREE.BoxGeometry(0.06, 0.46, 0.02), basic(0x14151f), 0, 0.19, 0, { shadow: false }); add(dial, new THREE.SphereGeometry(0.06, 48, 24), basic(0x14151f), 0, 0, 0.11, { shadow: false });
    // glowing bridge
    const planks = Array.from({ length: 5 }, (_, i) => { const x = HX + 1.25 + i * 0.36, m = add(scene, geo.box(0.3, 0.07, 0.8), new THREE.MeshStandardMaterial({ color: 0x9fe8ff, emissive: 0x4fd0ff, emissiveIntensity: 1.2, flatShading: true }), x, 0.014, 0.05, { receive: false }); // 0.014 up: the plank tops are never coplanar with the island tops (z-fighting)
      const gl = st.glow(0x6fdcff, 1.0, 0.35); gl.position.set(x, 0.05, 0.05); scene.add(gl); return { m, gl, x, i, r: st.rnd() - 0.5 }; });
    // five reputation stars
    const starShape = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = (i / 10) * TAU + Math.PI / 2, r = i % 2 ? 0.085 : 0.2; starShape[i ? "lineTo" : "moveTo"](Math.cos(a) * r, Math.sin(a) * r); }
    const starGeo = new THREE.ExtrudeGeometry(starShape, { depth: 0.06, bevelEnabled: false }); starGeo.center();
    const stars = Array.from({ length: 5 }, (_, i) => { const m = add(scene, starGeo, new THREE.MeshStandardMaterial({ color: 0xffd45e, emissive: 0xffb020, emissiveIntensity: 0.9, flatShading: true }), 0, 0, 0);
      const gl = st.glow(0xffe2a0, 0.8, 0.5); scene.add(gl);
      const bits = Array.from({ length: 6 }, (_, k) => ({ m: add(scene, new THREE.OctahedronGeometry(0.09, 0), basic(0xffd45e, { transparent: true }), 0, 0, 0, { shadow: false }), a: (k / 6) * TAU + st.rnd(), v: 1.0 + st.rnd() * 0.9 }));
      return { m, gl, bits, x: HX - 0.72 + i * 0.36, t0: 5.0 + i * 0.11 }; });
    const puffs = Array.from({ length: 8 }, (_, i) => { const m = st.glow(0xffffff, 0.3, 0); scene.add(m); return { m, s: i % 2 ? 1 : -1, o: Math.floor(i / 2) / 4 }; }); // soft steam puffs
    const eBack = st.ease("back.out(2.5)"), hp = new THREE.Vector3();
    const ANNOYED = { openL: 0.8, openR: 0.8, browAng: -0.3, browH: -0.2, curve: -0.5, width: 0.8, gazeX: 0.3 }, CALM = { curve: 0.3, gazeX: -0.5, browH: 0.2 }, WORRIED = { openL: 1.2, openR: 1.2, browAng: 0.8, browH: 0.6, open: 0.25, width: 0.6, curve: -0.7, gazeX: -0.6, pupil: 0.85 };
    return (t) => {
      const rg = S.rage, jit = Math.sin(t * 14) * 0.005 * rg, // rage shiver: 2.2 Hz, a couple of pixels
         f3 = S.f3, f4 = S.f4;
      hero.group.position.set(HX + jit, 0.94, 0.1); hero.group.rotation.set(0.1 * rg - 0.08 * f3, S.hRot, jit);
      hero.aim(hero.armL, -0.3 - 0.25 * f3 + 0.2 * f4, -1 + 0.55 * rg + 0.9 * f3 - 0.7 * f4, 0.35 * rg + 0.3 * S.f2); hero.aim(hero.armR, 0.3 + 0.25 * f3 - 0.2 * f4 + 0.5 * S.f2 * (1 - f3), -1 + 0.55 * rg + 0.9 * f3 - 0.7 * f4 + 0.9 * S.f2 * (1 - f3), 0.35 * rg + 0.6 * S.f2 * (1 - f3));
      hero.head.rotation.set(0.08 * rg - 0.22 * f3 * (1 - f4) - 0.16 * f4, -0.06 * S.f2 * (1 - f3) - Math.max(0, S.hRot - 0.35) - 0.2 * Math.min(0.35, S.hRot), jit * 3 + 0.06 * f4); // the head stays turned to the camera when the body turns to the friend
      hero.head.scale.set(1 + 0.1 * S.pop, 1 - 0.1 * S.pop + 0.05 * f3 * (1 - f4), 1 + 0.1 * S.pop);
      hero.setFlush(S.flush);
      let e = mixFace(ANNOYED, FACE.furious, S.f1); e.vein = Math.min(1, Math.max(0, (S.f1 - 0.8) * 5)) * (1 + 0.1 * Math.sin(t * 8)); e.gazeX = S.gx;
      e = mixFace(e, { ...FACE.shout, gazeX: S.gx, vein: e.vein }, S.f2); e.open *= 1 + 0.06 * Math.sin(t * 11) * S.f2;
      e = mixFace(e, FACE.shocked, f3); e = mixFace(e, FACE.regret, f4);
      hero.setFace(withBlink(e, t, [0.02, 3.05]));
      const o2 = S.o2, tn = S.turn; other.group.rotation.y = -0.85 + tn * 0.2; other.group.position.set(OX + 0.06 * S.o1 * (1 - o2), 0.94 - 0.03 * tn, 0); other.group.rotation.x = -0.06 * S.o1 + 0.1 * tn;
      other.head.rotation.set(0.28 * o2 + 0.1 * tn, 0.43 - 0.22 * tn, -0.08 * o2); other.head.scale.set(1 - 0.06 * S.oPop, 1 + 0.08 * S.oPop, 1 - 0.06 * S.oPop);
      other.aim(other.armL, -0.2, -1 + 0.6 * S.o1, 0.5 * S.o1); other.aim(other.armR, 0.2, -1 + 0.6 * S.o1, 0.5 * S.o1); // the hands stay up, guarding, while the head turns away
      let oe = mixFace(CALM, WORRIED, S.o1); oe = mixFace(oe, { ...FACE.hurt, tearY: S.tearY, tear: Math.min(1, S.tearY * 4 + 0.001) }, o2); oe.open *= 1 + 0.06 * Math.sin(t * 10) * o2; other.setFace(withBlink(oe, t, [3.2]));
      needle.rotation.z = 2.1 - 4.2 * S.needle;
      wedge.geometry.dispose(); wedge.geometry = new THREE.CircleGeometry(0.44, 48, Math.PI / 2 + 2.1 - 4.2 * S.needle, Math.max(0.001, 4.2 * S.needle));
      planks.forEach((p) => { const mid = Math.abs(p.i - 2) / 2, c = S.crack, f = S.brk, side = p.i < 2 ? -1 : p.i > 2 ? 1 : 0;
        p.m.position.set(p.x + side * f * 0.25 * (1 - mid), 0.014 - c * 0.12 * (1 - mid) + Math.sin(t * 13 + p.i) * 0.008 * c * (1 - f) - f * f * (3.2 + (1 - mid) * 2.5), 0.05);
        p.m.rotation.set(f * p.r * 2, 0, side * (c * 0.25 + f * 0.8) * (1 - mid * 0.6) + (side === 0 ? f * 0.8 : 0));
        p.m.material.emissiveIntensity = 1.2 * (1 - clamp01(c * 0.5 + f * 2)); p.gl.material.opacity = 0.35 * (1 - clamp01(c * 0.4 + f * 3)); p.gl.position.y = p.m.position.y; });
      stars.forEach((s, i) => { const pop = eBack(clamp01(S.stars * 2.2 - i * 0.24)), u = t - s.t0, hit = u > 0, y = 2.68 + Math.sin(t * 2 + i) * 0.02, pre = clamp01((u + 0.12) / 0.12);
        s.m.visible = !hit && pop > 0.001; s.m.position.set(s.x, y, 0.3); s.m.scale.setScalar(Math.max(0.001, pop) * 0.85); s.m.rotation.set(0, 0, Math.sin(t * 2 + i) * 0.05);
        s.gl.visible = s.m.visible || (hit && u < 0.4); s.gl.position.set(s.x, y, 0.3); s.gl.material.opacity = hit ? 0.5 * (1 - u / 0.4) : 0.5 * pop; s.gl.scale.setScalar(0.8);
        const w = u / 1.3; s.bits.forEach((b) => { b.m.visible = hit && w < 1; if (!b.m.visible) return; b.m.position.set(s.x + Math.cos(b.a) * b.v * w * 0.22, y + Math.sin(b.a) * 0.2 * w + 0.15 * w - w * w * 0.75, 0.3 + Math.sin(b.a * 2) * 0.2 * w); b.m.rotation.set(w * 1.5, w * 1.2, 0); b.m.material.opacity = 1 - w * w; }); });
      hero.head.getWorldPosition(hp);
      puffs.forEach((p) => { const c = (((t * 0.7 + p.o) % 1) + 1) % 1, a = S.steam * Math.sin(Math.PI * c);
        p.m.position.set(hp.x + p.s * (0.4 + c * 0.25), hp.y + 0.05 + c * 0.7, hp.z - 0.02); p.m.scale.setScalar(0.35 + c * 0.5); p.m.material.opacity = 0.75 * a; });
    };
  });
}
