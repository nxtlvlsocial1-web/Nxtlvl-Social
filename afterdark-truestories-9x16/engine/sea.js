
// ================================================================ the sea: Gerstner waves in the vertex shader, the same waves in JS
// (seaH) so ships ride them; foam on the crests, a fresnel sky tint, a sun glint. Rain and spray as instanced streaks.
const WAVES = [  // direction (x, z), wavelength, steepness, speed scale
  [1, .3, 38, .55, 1], [.7, -.7, 21, .45, 1.1], [-.3, 1, 13, .35, 1.2], [.9, .5, 7.5, .25, 1.35],
];
const SEA = { amp: 1, choppy: 1, t: 0 };
function seaH(x, z, t, amp = SEA.amp) {          // height of the sea at (x, z): used to float ships and place spray
  let y = 0;
  for (const [dx, dz, L, Q, sp] of WAVES) {
    const l = Math.hypot(dx, dz), k = 2 * Math.PI / L, c = Math.sqrt(9.8 / k) * sp, f = k * ((dx / l) * x + (dz / l) * z - c * t);
    y += (Q / k) * Math.sin(f) * amp;
  }
  return y;
}
const seaU = { uT: { value: 0 }, uAmp: { value: 1 }, uDeep: { value: new THREE.Color(0x0c1f26) }, uShal: { value: new THREE.Color(0x2c5a5a) },
  uSky: { value: new THREE.Color(0x8a9aa8) }, uFoam: { value: .6 }, uSunD: { value: new THREE.Vector3(.3, .5, -1) }, uSunC: { value: new THREE.Color(0xfff2d8) },
  uFogC: { value: new THREE.Color(0x7a8a96) }, uFogN: { value: 60 }, uFogF: { value: 600 }, uRX: { value: -9999 }, uRZ: { value: 0 }, uRH: { value: 0 } };
const seaMat = new THREE.ShaderMaterial({
  uniforms: seaU,
  vertexShader: `uniform float uT, uAmp, uRX, uRZ, uRH; varying vec3 vW; varying vec3 vN; varying float vCrest;
    const int NW = 4;
    void main(){
      vec4 W[4]; W[0] = vec4(1., .3, 38., .55); W[1] = vec4(.7, -.7, 21., .45); W[2] = vec4(-.3, 1., 13., .35); W[3] = vec4(.9, .5, 7.5, .25);
      float SP[4]; SP[0] = 1.; SP[1] = 1.1; SP[2] = 1.2; SP[3] = 1.35;
      vec4 wp = modelMatrix * vec4(position, 1.); vec3 p = wp.xyz; vec3 q = p; vec3 tx = vec3(1., 0., 0.), tz = vec3(0., 0., 1.); float crest = 0.;
      for (int i = 0; i < NW; i++) {
        vec2 d = normalize(W[i].xy); float k = 6.2831853 / W[i].z; float c = sqrt(9.8 / k) * SP[i]; float f = k * (dot(d, p.xz) - c * uT);
        float a = W[i].w / k * uAmp, st = W[i].w * uAmp;
        q.x += d.x * a * cos(f) * .6; q.z += d.y * a * cos(f) * .6; q.y += a * sin(f);
        tx += vec3(-d.x * d.x * st * sin(f) * .6, d.x * st * cos(f), -d.x * d.y * st * sin(f) * .6);
        tz += vec3(-d.x * d.y * st * sin(f) * .6, d.y * st * cos(f), -d.y * d.y * st * sin(f) * .6);
        crest += max(0., sin(f)) * W[i].w;
      }
      float rg = uRH * exp(-pow((p.x - uRX) / 24., 2.)) * exp(-pow((p.z - uRZ) / 110., 2.)); q.y += rg; crest += rg * .09;
      tx.y += uRH * -2. * (p.x - uRX) / 576. * exp(-pow((p.x - uRX) / 24., 2.)) * exp(-pow((p.z - uRZ) / 110., 2.));
      vN = normalize(cross(tz, tx)); vW = q; vCrest = crest;
      gl_Position = projectionMatrix * viewMatrix * vec4(q, 1.);
    }`,
  fragmentShader: `uniform vec3 uDeep, uShal, uSky, uSunC, uSunD, uFogC; uniform float uFoam, uFogN, uFogF, uT, uAmp; varying vec3 vW; varying vec3 vN; varying float vCrest;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
    void main(){
      vec3 V = normalize(cameraPosition - vW); vec3 N = normalize(vN);
      N = normalize(N + vec3(n2(vW.xz * .7 + uT * .6) - .5, 0., n2(vW.zx * .7 - uT * .5) - .5) * .25);
      float fr = pow(1. - max(dot(N, V), 0.), 4.);
      vec3 col = mix(uDeep, uShal, clamp(vW.y * .25 * uAmp + .35, 0., 1.));
      col = mix(col, uSky, clamp(fr * .9, 0., .85));
      vec3 H = normalize(normalize(uSunD) + V); col += uSunC * pow(max(dot(N, H), 0.), 140.) * 1.2;
      float foam = smoothstep(.95, 1.45, vCrest * uAmp + (n2(vW.xz * 1.3 + uT) - .5) * .45) * uFoam * smoothstep(.0, .6, uAmp);
      col = mix(col, vec3(.85, .9, .92), foam);
      float d = length(cameraPosition - vW); float fg = smoothstep(uFogN, uFogF, d);
      gl_FragColor = vec4(mix(col, uFogC, fg), 1.);
    }`,
});
const sea = new THREE.Mesh(new THREE.PlaneGeometry(900, 900, 360, 360), seaMat);
sea.rotation.x = -Math.PI / 2; sea.frustumCulled = false; scene.add(sea);
function seaSetup(o) {   // amp, deep, shal, sky, fog, foam
  SEA.amp = o.amp ?? 1; seaU.uAmp.value = SEA.amp; seaU.uFoam.value = o.foam ?? .6;
  if (o.deep) seaU.uDeep.value.set(o.deep); if (o.shal) seaU.uShal.value.set(o.shal); if (o.sky) seaU.uSky.value.set(o.sky);
  seaU.uFogC.value.copy(scene.fog.color); seaU.uFogN.value = scene.fog.near; seaU.uFogF.value = scene.fog.far;
}
// rain / spray: instanced thin streaks falling along the wind, a pure function of t
const RAIN_N = 1400;
const rainM = new THREE.InstancedMesh(new THREE.BoxGeometry(.02, .9, .02), new THREE.MeshBasicMaterial({ color: 0xc8d4e0, transparent: true, opacity: .35, depthWrite: false }), RAIN_N);
rainM.frustumCulled = false; scene.add(rainM);
function rain(t, center, on = 1, r = 26, wind = [.35, 0, .1]) {
  rainM.visible = on > 0; if (!on) return;
  rainM.material.opacity = .32 * on;
  for (let k = 0; k < RAIN_N; k++) {
    const sp = 22 + hash(k * 3) * 8, y = 18 - ((t * sp + hash(k) * 40) % 40);
    PP.set(center.x + (hash(k * 5) - .5) * r * 2 + wind[0] * (18 - y), center.y + y, center.z + (hash(k * 7) - .5) * r * 2 + wind[2] * (18 - y));
    Q.setFromEuler(new THREE.Euler(wind[2] * .8, 0, -wind[0] * .8)); M4.compose(PP, Q, SC.set(1, 1, 1)); rainM.setMatrixAt(k, M4);
  }
  rainM.instanceMatrix.needsUpdate = true;
}
const SPRAY_N = 900;
const sprayM = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.35, 1), new THREE.MeshBasicMaterial({ color: 0xe8f0f4, transparent: true, opacity: .42, depthWrite: false }), SPRAY_N);
sprayM.frustumCulled = false; scene.add(sprayM);
function spray(t, pts, strength = 1) {           // bursts of white water where waves hit rock: pts = [[x, y, z, phase]]
  let k = 0;
  for (const [x, y, z, ph] of pts) for (let j = 0; j < Math.floor(SPRAY_N / pts.length); j++, k++) {
    const per = 3.2 + hash(j + ph) * 1.5, u = ((t + ph * 7 + hash(j) * per) % per) / per;
    const a = hash(j * 3 + ph) * Math.PI * 2, sp = (2 + hash(j * 5) * 5) * strength;
    PP.set(x + Math.cos(a) * sp * u * 1.4, y + (sp * 3.2 * u - 9.8 * u * u * 1.6) * strength, z + Math.sin(a) * sp * u * 1.4);
    M4.compose(PP, Q.identity(), SC.setScalar((1 - u * .7) * (.3 + hash(j * 9) * .7) * Math.sqrt(strength))); sprayM.setMatrixAt(k, M4);
  }
  for (; k < SPRAY_N; k++) sprayM.setMatrixAt(k, ZERO4);
  sprayM.instanceMatrix.needsUpdate = true;
}
const ZERO4 = new THREE.Matrix4().makeScale(0, 0, 0);
function sprayOff() { for (let k = 0; k < SPRAY_N; k++) sprayM.setMatrixAt(k, ZERO4); sprayM.instanceMatrix.needsUpdate = true; }

// a small steamship (faces +x): hull, deck house, funnel, mast; rides the sea
function steamer(o = {}) {
  const g = new THREE.Group(); scene.add(g);
  const hullM = fm(o.hull ?? 0x1e2228), deckM = fm(0x8a6a4a), cab = fm(o.cabin ?? 0xe8e2d4), fun = fm(o.funnel ?? 0x1a1a1e);
  const sh = new THREE.Shape(); sh.moveTo(-14, -2.2); sh.lineTo(10, -2.2); sh.quadraticCurveTo(16, -1.5, 18.5, 0); sh.quadraticCurveTo(16, 1.5, 10, 2.2); sh.lineTo(-14, 2.2); sh.quadraticCurveTo(-16, 0, -14, -2.2);
  const hull = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 3.4, bevelEnabled: false }), hullM); hull.rotation.x = -Math.PI / 2; hull.position.y = -2.0; g.add(hull);
  const red = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: .9, bevelEnabled: false }), fm(0x8a2a22)); red.rotation.x = -Math.PI / 2; red.position.y = -2.6; red.scale.set(.98, .98, 1); g.add(red);
  box(27, .15, 4.2, deckM, 1, 1.42, 0, g);
  box(7, 2.4, 3.2, cab, -2, 2.6, 0, g); box(3, 1.6, 2.6, cab, -2, 4.4, 0, g);
  for (let i = 0; i < 6; i++) box(.4, .4, .05, glow(0xffd890, o.lit ? 2.2 : .25), -4.6 + i * 1.05, 2.8, 1.62, g, false);
  const f = cyl(.9, 1.0, 5.5, fun, 3.2, 4.4, 0, 12, g); void f; cyl(.92, .92, .7, fm(o.band ?? 0xc8a03a), 3.2, 5.9, 0, 12, g);
  cyl(.12, .14, 12, 0x3a2a22, 10, 7.5, 0, 6, g); cyl(.1, .1, 9, 0x3a2a22, -9, 6, 0, 6, g);
  box(.05, 6, .05, fm(0x2a2a2a), 10, 7, 0, g);
  g.userData.smoke = [];
  g.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
  return g;
}
const SMOKE_N = 60;
const smokeM = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ color: 0xb4b6ba, roughness: 1, transparent: true, opacity: .13, depthWrite: false }), SMOKE_N);
smokeM.frustumCulled = false; scene.add(smokeM);
function smoke(t, from, wind = [-1, 0, .3], on = true) {
  smokeM.visible = on; if (!on) return;
  for (let k = 0; k < SMOKE_N; k++) {
    const u = ((t * .35 + k / SMOKE_N) % 1);
    PP.set(from.x + wind[0] * u * 16 + Math.sin(k * 3 + t) * u, from.y + u * 7, from.z + wind[2] * u * 16 + Math.cos(k * 2) * u * 2);
    M4.compose(PP, Q.identity(), SC.setScalar(.5 + u * 2.2)); smokeM.setMatrixAt(k, M4);
  }
  smokeM.instanceMatrix.needsUpdate = true;
}
function ride(g, x, z, t, heading = 0, amp = SEA.amp) {   // a ship on the waves: height, pitch and roll from the sea
  const y0 = seaH(x, z, t, amp), yb = seaH(x + Math.cos(heading) * 8, z - Math.sin(heading) * 8, t, amp), ys = seaH(x + Math.sin(heading) * 2.5, z + Math.cos(heading) * 2.5, t, amp);
  g.position.set(x, y0 + .2, z); g.rotation.set(0, heading, 0);
  g.rotateZ(Math.atan2(yb - y0, 8) * .8); g.rotateX(Math.atan2(ys - y0, 2.5) * -.6);
}

// ================================================================ the cloud deck (a big fbm plane that follows the camera), the lighthouse beam, lightning
// clouds live in the sky shader: a ray from the camera meets a cloud deck 380 m up (fbm, drifting); the horizon melts into the fog
Object.assign(skyU, { uT: { value: 0 }, uC1: { value: new THREE.Color(0x1a2028) }, uC2: { value: new THREE.Color(0x3a4450) }, uCov: { value: .55 }, uFlash: { value: 0 },
  uFogC: { value: new THREE.Color(0x10161e) }, uClOn: { value: 0 } });
const cloudU = skyU;
sky.material.fragmentShader = `uniform vec3 uTop, uMid, uBot, uGlowC, uGlowD, uC1, uC2, uFogC; uniform float uGlow, uStars, uHz, uT, uCov, uFlash, uClOn; varying vec3 vD;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
    float fbm(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 5; i++) { s += a * n2(p); p = p * 2.03 + 17.1; a *= .5; } return s; }
    void main(){ vec3 d = normalize(vD); float hy = d.y;
      vec3 c = mix(uMid, uTop, smoothstep(.04, uHz, hy));
      float g = max(0., dot(d, normalize(uGlowD)));
      c += uGlowC * (pow(g, 6.) * .55 + pow(g, 60.) * 1.4) * uGlow;
      vec3 q = d * 260.; vec3 id = floor(q); float r = fract(sin(dot(id, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
      vec3 f3 = fract(q) - .5; float st = step(.9975, r) * smoothstep(.45, .05, length(f3)) * smoothstep(.06, .35, hy);
      if (uClOn > 0. && hy > 0.) {
        float dist = (380. - cameraPosition.y) / max(hy, .002);
        vec2 p = (cameraPosition.xz + d.xz * dist) * .0045 + vec2(uT * .012, uT * .004);
        float f = fbm(p + fbm(p * 1.7 - uT * .01) * .6);
        float cv = smoothstep(1. - uCov - .15, 1. - uCov + .35, f) * (1. - smoothstep(900., 6000., dist)) * uClOn;
        vec3 cc = mix(uC2, uC1, smoothstep(.3, .9, f)) + vec3(.55, .6, .75) * uFlash * (1. - f * .6);
        c = mix(c, cc, cv); st *= 1. - cv;
      }
      c += st * uStars * (.5 + .9 * fract(r * 91.7));
      c = mix(uFogC, c, smoothstep(0., .07, hy));
      gl_FragColor = vec4(c, 1.); }`;
sky.material.needsUpdate = true;
// the lighthouse beam: two opposed soft cones from the lantern, additive
const beamMat = new THREE.ShaderMaterial({
  uniforms: { uOn: { value: 0 }, uC: { value: new THREE.Color(0xfff1c8) } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false,
  // uv.y is 1 at the apex (the lantern) and 0 at the far open end; the edge term fades the cone's silhouette so it reads as a soft shaft, not a horn
  vertexShader: "varying vec2 vU; varying vec3 vN; varying vec3 vV; void main(){ vU = uv; vec4 mv = modelViewMatrix * vec4(position, 1.); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }",
  fragmentShader: "uniform float uOn; uniform vec3 uC; varying vec2 vU; varying vec3 vN; varying vec3 vV; void main(){ float a = pow(vU.y, 2.4) * pow(abs(dot(normalize(vN), normalize(vV))), 1.8); gl_FragColor = vec4(uC * a * .5 * uOn, 1.); }",
});
const beamG = new THREE.Group(); scene.add(beamG);
for (const s of [1, -1]) {
  const g = new THREE.ConeGeometry(18, 260, 24, 1, true); g.translate(0, -130, 0); g.rotateZ(s * Math.PI / 2);   // apex at the lantern, opening along +-x
  const m = new THREE.Mesh(g, beamMat); m.frustumCulled = false; beamG.add(m);
}
// lightning: a jagged bolt of thin boxes, regenerated per strike
const boltG = new THREE.Group(); scene.add(boltG);
const boltM = glow(0xe8eeff, 3, { transparent: true, opacity: 1, depthWrite: false, fog: false });
function bolt(seed, x, z, top = 380, bottom = 0) {
  boltG.clear(); let px = x, pz = z, py = top;
  const segs = 18;
  for (let i = 0; i < segs; i++) {
    const ny = lerp(top, bottom, (i + 1) / segs), nx = px + (hash(seed + i) - .5) * 40, nz = pz + (hash(seed * 3 + i) - .5) * 20;
    const a = new THREE.Vector3(px, py, pz), b = new THREE.Vector3(nx, ny, nz), len = a.distanceTo(b);
    const m = new THREE.Mesh(new THREE.BoxGeometry(1.6, len, 1.6), boltM); m.position.copy(a).lerp(b, .5);
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()); boltG.add(m);
    px = nx; py = ny; pz = nz;
  }
}
