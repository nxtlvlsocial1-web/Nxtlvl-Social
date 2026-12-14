
// ---------------------------------------------------------------- sky: blue-hour gradient, afterglow low in the west, faint stars high up
const SUNDIR = v3(-1, -.03, -.25).normalize();
const SKY = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: { uSun: { value: SUNDIR }, uHz: { value: HZ }, uTime: { value: 0 }, uStar: { value: 1 } },
  vertexShader: "varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
  fragmentShader: `uniform vec3 uSun, uHz; uniform float uTime, uStar; varying vec3 vD;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){
      vec3 d = normalize(vD); float e = d.y;
      vec3 zen = vec3(.012, .03, .075), mid = vec3(.045, .085, .17), hor = vec3(.15, .2, .3);
      vec3 c = mix(hor, mid, smoothstep(0., .22, e));
      c = mix(c, zen, smoothstep(.18, .85, e));
      float a = max(dot(normalize(d.xz), normalize(uSun.xz)), 0.);
      float ee = max(e, 0.);
      c += vec3(.8, .42, .24) * pow(a, 3.) * exp(-ee * 9.) * .75;
      c += vec3(1., .66, .42) * pow(a, 18.) * exp(-ee * 22.) * .55;
      c += vec3(.25, .18, .3) * exp(-ee * 5.) * .18;                 // a violet band above the haze
      // stars
      vec2 sp = vec2(atan(d.z, d.x), asin(clamp(e, -1., 1.))) * 260.;
      vec2 cell = floor(sp); vec2 f = fract(sp) - .5;
      float r = h(cell);
      float star = step(.9965, r) * smoothstep(.14, .5, e) * smoothstep(.09, 0., length(f)) * (.6 + .4 * sin(uTime * (2. + r * 9.) + r * 40.));
      c += vec3(.8, .88, 1.) * star * 1.6 * uStar;
      c = mix(c, uHz, smoothstep(.02, -.04, e));
      gl_FragColor = vec4(c, 1.);
    }`,
}));
SKY.renderOrder = -10;
scene.add(SKY);

// the valley's towns (x, z, radius, brightness); the observer looks down the valley toward -z
const TOWNS = [{ x: -6, z: -74, r: 13, k: 1 }, { x: 24, z: -128, r: 18, k: 1.1 }, { x: -42, z: -168, r: 22, k: 1 }, { x: 9, z: -47, r: 5, k: .7 },
  { x: 62, z: -92, r: 12, k: .9 }, { x: -72, z: -62, r: 11, k: .8 }, { x: 70, z: -215, r: 20, k: .8 }, { x: -110, z: -250, r: 24, k: .7 },
  { x: -34, z: -34, r: 5, k: .6 }, { x: 36, z: -30, r: 5, k: .6 }, { x: -52, z: 4, r: 6, k: .5 }, { x: 48, z: 12, r: 5, k: .5 }];
// ---------------------------------------------------------------- terrain: the observer's hilltop, a valley, ridges on the horizon
function th(x, z) {
  const r = Math.hypot(x, z);
  const hill = -5.5 * (1 - Math.exp(-((r / 22) ** 2)));
  const ridge = (fbm(x * .008 + 3.1, z * .008 + 7.3, 5) * 2 - .75) * 15 * ss(r, 70, 230) + 5 * ss(r, 120, 420);
  const det = (fbm(x * .09, z * .09, 4) - .5) * 1.3 * ss(r, 2.5, 30);
  const knoll = (fbm(x * .7, z * .7, 3) - .5) * .05 * ss(r, .4, 2.5);
  return hill + ridge + det + knoll;
}
{
  const RINGS = 170, SEG = 240, pos = [], col = [], idx = [];
  const rOf = (i) => i === 0 ? 0 : .12 * Math.pow(1.051, i) - .1;
  for (let i = 0; i <= RINGS; i++) {
    const r = rOf(i);
    for (let j = 0; j < SEG; j++) {
      const a = j / SEG * Math.PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r, y = th(x, z);
      pos.push(x, y, z);
      const n = fbm(x * .3 + 9, z * .3 + 2, 3), k = clamp((n - .35) * 2.2);
      const c = new THREE.Color(0x0E1A1B).lerp(new THREE.Color(0x1C222B), k).multiplyScalar(.9 + .2 * hash(i * 977 + j));
      col.push(c.r, c.g, c.b);
    }
  }
  for (let i = 0; i < RINGS; i++) for (let j = 0; j < SEG; j++) {
    const a = i * SEG + j, b = i * SEG + (j + 1) % SEG, c = (i + 1) * SEG + j, d = (i + 1) * SEG + (j + 1) % SEG;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  const tm = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .96, metalness: 0 });
  tm.onBeforeCompile = (sh) => {
    sh.uniforms.uTowns = { value: TOWNS.map((c) => new THREE.Vector4(c.x, c.z, c.r, c.k)) };
    sh.vertexShader = "varying vec3 vWP;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.)).xyz;");
    sh.fragmentShader = `varying vec3 vWP; uniform vec4 uTowns[${TOWNS.length}];
      float th1(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float tn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
        return mix(mix(th1(i), th1(i + vec2(1., 0.)), f.x), mix(th1(i + vec2(0., 1.)), th1(i + vec2(1., 1.)), f.x), f.y); }
      float tf(vec2 p){ return .5 * tn(p) + .27 * tn(p * 2.03 + 5.1) + .15 * tn(p * 4.1 + 1.7) + .08 * tn(p * 8.3 + 9.2); }
      ` + sh.fragmentShader.replace("#include <color_fragment>", `#include <color_fragment>
      {
        vec2 p = vWP.xz; float r = length(p);
        // patchwork fields in the valley, hedgerows between them, furrows inside
        vec2 q = mat2(.866, -.5, .5, .866) * p + vec2(tf(p * .02) * 9.);
        vec2 cs = vec2(15., 9.5), cl = floor(q / cs), f = fract(q / cs);
        float hc = th1(cl);
        vec3 fc = mix(vec3(.052, .078, .062), vec3(.095, .098, .074), hc);
        if (hc > .72) fc = vec3(.078, .082, .098);                         // bare, ploughed
        if (hc < .16) fc = vec3(.11, .115, .1);                            // pale stubble
        float ed = min(min(f.x, 1. - f.x), min(f.y, 1. - f.y));
        fc *= mix(.42, 1., smoothstep(.0, .05, ed));
        fc *= .9 + .1 * sin((hc > .5 ? q.x : q.y) * 4.2);
        float fm = smoothstep(14., 30., r) * (1. - smoothstep(260., 380., r));
        // woods: dark, lumpy patches
        float w = tf(p * .028 + 3.);
        vec3 wc = vec3(.03, .045, .04) * (.75 + .5 * tn(p * .9));
        fc = mix(fc, wc, smoothstep(.56, .62, w));
        diffuseColor.rgb = mix(diffuseColor.rgb, fc * 2.3, fm);
        // the observer's hill: rough moonlit pasture, tussocks and bare patches, paths worn into it
        float hn = tf(p * 1.7), hb = tf(p * .23 + 7.);
        vec3 hl = mix(vec3(.055, .075, .07), vec3(.12, .13, .12), hn) * (.75 + .5 * hb);
        hl = mix(hl, vec3(.13, .125, .115), smoothstep(.62, .7, tf(p * .5 + 2.)) * .7);
        diffuseColor.rgb = mix(diffuseColor.rgb, hl * 2.5, 1. - smoothstep(16., 30., r));
      }`).replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
      {
        // the towns light the ground around them (sodium orange), fading with distance from their centres
        for (int i = 0; i < ${TOWNS.length}; i++) {
          vec2 d = vWP.xz - uTowns[i].xy; float k = exp(-dot(d, d) / (uTowns[i].z * uTowns[i].z));
          totalEmissiveRadiance += vec3(1., .55, .22) * k * .055 * uTowns[i].w;
        }
        // moonlit grass on the observer's hilltop, so the crest under the camera is not a black slab
        float rr = length(vWP.xz);
        totalEmissiveRadiance += vec3(.045, .06, .075) * (.6 + .8 * tf(vWP.xz * 3.1)) * (1. - smoothstep(1.5, 9., rr));
      }`);
  };
  scene.add(new THREE.Mesh(g, tm));
}

// ---------------------------------------------------------------- the night valley: street grids and windows, a highway with moving cars,
// a river holding the sky, low mist, red warning lights on the far ridges
const TOWN = [];                                       // (kept for the old twinkle loop; the lights below twinkle in their shader)
const gy = (x, z) => th(x, z);
const LIGHTS = (() => {
  const P = [], C = [], S = [], F = [];
  const add = (x, y, z, c, s, ph) => { P.push(x, y, z); C.push(c.r, c.g, c.b); S.push(s); F.push(ph); };
  const sod = new THREE.Color(1, .62, .28), whi = new THREE.Color(1, .92, .78), win = new THREE.Color(1, .78, .45), led = new THREE.Color(.75, .85, 1);
  let n = 0;
  // towns: a rotated street grid, lamps along the streets, warm windows in between
  TOWNS.forEach((T0, ti) => {
    const rot = hash(ti * 9.1) * Math.PI, cr = Math.cos(rot), sr = Math.sin(rot), st = 3.2 + 1.4 * hash(ti * 3.3);
    const span = Math.ceil(T0.r * 1.6 / st);
    for (let i = -span; i <= span; i++) for (let j = -span; j <= span; j++) {
      for (let k = 0; k < 3; k++, n++) {
        const lx = i * st + (k === 1 ? st * .5 : 0), lz = j * st + (k === 2 ? st * .5 : 0);
        const dx = lx * cr - lz * sr, dz = lx * sr + lz * cr, d = Math.hypot(dx, dz) / T0.r;
        if (hash(n * 1.7 + ti) > Math.exp(-d * d * 1.6) * 1.15) continue;
        const x = T0.x + dx + (hash(n * 3.9) - .5) * .6, z = T0.z + dz + (hash(n * 5.1) - .5) * .6;
        const c = d < .35 && hash(n * 2.3) > .6 ? whi : hash(n * 7.7) > .85 ? led : sod;
        add(x, gy(x, z) + .25, z, c, .2 + .1 * hash(n * 4.4), hash(n * 6.6));
        // windows: dimmer and smaller, scattered between the lamps
        if (hash(n * 8.8) > .35) { const wx = x + (hash(n * 1.1) - .5) * st * .8, wz = z + (hash(n * 2.2) - .5) * st * .8; add(wx, gy(wx, wz) + .12, wz, win, .09, hash(n * 9.9) * 3 + 5); }
      }
    }
  });
  // houses dotted down the hill's lower slopes, all the way round
  for (let i = 0; i < 260; i++) {
    const a = hash(i * 21.7) * Math.PI * 2, r = 34 + 30 * hash(i * 23.9), x = Math.cos(a) * r, z = Math.sin(a) * r;
    add(x, gy(x, z) + .15, z, hash(i * 2.1) > .4 ? win : sod, .1 + .06 * hash(i * 3.3), hash(i * 4.9) * 3);
  }
  // farms: lone yard lights across the fields
  for (let i = 0; i < 700; i++) {
    const a = -Math.PI / 2 + (hash(i * 13.1) - .5) * (i < 300 ? 2.2 : 5.5), r = (i < 300 ? 32 : 20) + 300 * hash(i * 17.3) ** 1.5, x = Math.cos(a) * r, z = Math.sin(a) * r;
    add(x, gy(x, z) + .2, z, hash(i * 3.7) > .5 ? sod : whi, .16 + .08 * hash(i), hash(i * 5.5) * 3);
  }
  return { P, C, S, F };
})();
// roads (x, z control points): a highway down the valley and a county road; lamps every few units
const ROADS = [
  [[-150, -30], [-90, -48], [-40, -64], [-6, -74], [26, -96], [24, -128], [38, -175], [70, -215], [110, -280]],
  [[-6, -74], [-14, -108], [-42, -168], [-75, -215], [-110, -250]],
  [[9, -47], [-2, -60], [-6, -74]],
  [[24, -128], [62, -92], [110, -70]],
].map((pts) => new THREE.CatmullRomCurve3(pts.map(([x, z]) => v3(x, 0, z)), false, "centripetal"));
for (const R of ROADS) {
  const L = R.getLength();
  for (let d = 0; d < L; d += 2.6) {
    const p = R.getPointAt(d / L);
    const side = (Math.floor(d / 2.6) % 2 ? 1 : -1) * .5, tg = R.getTangentAt(d / L);
    const x = p.x - tg.z * side, z = p.z + tg.x * side;
    LIGHTS.P.push(x, gy(x, z) + .3, z); LIGHTS.C.push(1, .6, .26); LIGHTS.S.push(.17); LIGHTS.F.push(hash(d));
  }
}
const NCAR = 70;
const LMAT = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false,
  uniforms: { uT: { value: 0 }, uScale: { value: 2600 } },
  vertexShader: `attribute float aS, aF; attribute vec3 aC; uniform float uT, uScale; varying vec3 vC; varying float vA;
    void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * mv;
      float d = max(-mv.z, .1), px = aS * uScale / d; gl_PointSize = clamp(px, 1.7, 14.);
      float tw = aF > 4.5 ? step(.25, fract(aF * 3.1)) : .82 + .18 * sin(uT * (1.3 + aF * 2.) + aF * 37.);
      vA = tw * exp(-d * .0032) * clamp(px / 1.7, .3, 1.); vC = aC; }`,
  fragmentShader: `varying vec3 vC; varying float vA;
    void main(){ float r = length(gl_PointCoord - .5) * 2.; float a = exp(-r * r * 5.) + .35 * exp(-r * r * 1.2) * step(r, 1.);
      gl_FragColor = vec4(vC * a * vA * 1.6, 1.); }`,
});
const LGEO = new THREE.BufferGeometry();
{
  const n0 = LIGHTS.S.length, n = n0 + NCAR;
  const P = new Float32Array(n * 3), C = new Float32Array(n * 3), S = new Float32Array(n), F = new Float32Array(n);
  P.set(LIGHTS.P); C.set(LIGHTS.C); S.set(LIGHTS.S); F.set(LIGHTS.F);
  for (let i = 0; i < NCAR; i++) {
    const head = i % 2 === 0;                       // one way you see headlights, the other way taillights
    C.set(head ? [1, .97, .9] : [1, .16, .1], (n0 + i) * 3); S[n0 + i] = head ? .26 : .2; F[n0 + i] = 2 + hash(i);
  }
  LGEO.setAttribute("position", new THREE.BufferAttribute(P, 3));
  LGEO.setAttribute("aC", new THREE.BufferAttribute(C, 3));
  LGEO.setAttribute("aS", new THREE.BufferAttribute(S, 1));
  LGEO.setAttribute("aF", new THREE.BufferAttribute(F, 1));
  LGEO.userData.n0 = n0;
}
const VALLEY = new THREE.Points(LGEO, LMAT); VALLEY.renderOrder = 3; scene.add(VALLEY);
// the river: a ribbon on the valley floor that holds the sky (a cold sheen with the west's afterglow) and a few glints
const RIVER = (() => {
  const R = new THREE.CatmullRomCurve3([[-190, -120], [-120, -104], [-70, -98], [-34, -116], [4, -108], [44, -140], [90, -150], [160, -132]].map(([x, z]) => v3(x, 0, z)), false, "centripetal");
  const N = 260, pos = [], uv = [], idx = [];
  for (let i = 0; i <= N; i++) {
    const u = i / N, p = R.getPointAt(u), tg = R.getTangentAt(u), w = 2.2 + 1.6 * Math.sin(u * 17) ** 2;
    for (const sd of [-1, 1]) { const x = p.x - tg.z * w * sd, z = p.z + tg.x * w * sd; pos.push(x, gy(x, z) + .35, z); uv.push(u * 60, sd * .5 + .5); }
    if (i < N) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8,
    uniforms: { uT: { value: 0 } },
    vertexShader: "varying vec2 vU; varying vec3 vW; void main(){ vU = uv; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }",
    fragmentShader: `uniform float uT; varying vec2 vU; varying vec3 vW;
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      void main(){
        float edge = smoothstep(0., .25, vU.y) * smoothstep(1., .75, vU.y);
        float west = smoothstep(60., -160., vW.x);
        vec3 c = mix(vec3(.16, .21, .32), vec3(.5, .33, .26), west * .55);
        float rip = .75 + .25 * sin(vU.x * 9. + uT * 1.6 + sin(vU.x * 2.3) * 2.) * sin(vU.y * 13. - uT * .9);
        float gl = step(.985, h(floor(vec2(vU.x * 8., vU.y * 6.) + floor(uT * 3.)))) * .9;
        float d = length(vW - cameraPosition);
        gl_FragColor = vec4(c * rip + vec3(1., .85, .7) * gl, edge * .85 * exp(-d * .0028));
      }`,
  });
  const k = new THREE.Mesh(g, m); k.renderOrder = 2; scene.add(k);
  return m;
})();
// low mist lying in the valley: big soft sheets just above the floor, lit warm over the towns
const MIST = (() => {
  const tx = cvs(512, 512, (g, w) => {
    const im = g.createImageData(w, w);
    for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) {
      const dx = x / w - .5, dy = y / w - .5, rr = Math.hypot(dx, dy) * 2;
      const n = fbm(x / 70, y / 70, 5), a = clamp(1 - rr) ** 1.5 * clamp((n - .3) * 1.8);
      const i = (y * w + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = 255; im.data[i + 3] = 255 * a;
    }
    g.putImageData(im, 0, 0);
  });
  const out = [];
  [[-20, -90, 150, -3.8, .34], [30, -150, 200, -2.8, .3], [-70, -190, 220, -1.8, .26], [10, -60, 90, -4.6, .22], [80, -240, 240, -.5, .22]].forEach(([x, z, sz, y, a], i) => {
    const m = new THREE.MeshBasicMaterial({ map: tx, color: i % 2 ? 0x46506A : 0x5A5568, transparent: true, opacity: a, depthWrite: false, fog: true });
    const k = new THREE.Mesh(new THREE.PlaneGeometry(sz, sz * .6), m);
    k.rotation.set(-Math.PI / 2, 0, hash(i * 4.1) * 3); k.position.set(x, y, z); k.renderOrder = 4;
    scene.add(k); out.push(k);
  });
  return out;
})();
// red warning lights on masts along the far ridges (aviation obstruction lights), blinking slowly
const MASTS = [[-30, -300], [55, -330], [-95, -360], [120, -290], [5, -390]].map(([x, z], i) => {
  const s = glowSprite(0xFF2A1F, 3.2, scene); s.position.set(x, gy(x, z) + 5, z); s.material.fog = false; return [s, i * .37];
});
// per frame: cars along the roads, twinkle, the point size scale, the river, the mast blink
function placeWorld(t) {
  LMAT.uniforms.uT.value = t;
  LMAT.uniforms.uScale.value = H / (2 * Math.tan(camera.fov * Math.PI / 360));
  RIVER.uniforms.uT.value = t;
  const P = LGEO.attributes.position, n0 = LGEO.userData.n0;
  for (let i = 0; i < NCAR; i++) {
    const R = ROADS[i % 3 === 2 ? 1 : 0], L = R.getLength(), dir = i % 2 === 0 ? 1 : -1;
    const u = ((hash(i * 7.3) + dir * t * (3 + 1.5 * hash(i * 2.9)) / L) % 1 + 1) % 1;
    const p = R.getPointAt(u, V), tg = R.getTangentAt(u, V2), off = dir * .9;
    const x = p.x - tg.z * off, z = p.z + tg.x * off;
    P.setXYZ(n0 + i, x, gy(x, z) + .35, z);
  }
  P.needsUpdate = true;
  for (const [s, ph] of MASTS) s.material.opacity = ((t * .8 + ph) % 1) < .45 ? .95 : .08;
}

// ---------------------------------------------------------------- grass and rocks around the post (seen in the outside shots)
const GRASS = (() => {
  const N = 3200, blade = new THREE.BufferGeometry();
  blade.setAttribute("position", new THREE.Float32BufferAttribute([-.004, 0, 0, .004, 0, 0, 0, 1, 0], 3));
  blade.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, .5, 1], 2));
  blade.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({ color: 0x4A6058, emissive: 0x16222A, roughness: .9, side: THREE.DoubleSide });
  const uT = { value: 0 };
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uT = uT;
    sh.vertexShader = "uniform float uT;\n" + sh.vertexShader.replace("#include <begin_vertex>",
      "#include <begin_vertex>\n vec4 ip = instanceMatrix * vec4(0.,0.,0.,1.); float sw = sin(uT * 2.1 + ip.x * 9. + ip.z * 7.) * .5 + sin(uT * 3.7 + ip.x * 23.) * .25; transformed.x += sw * .35 * uv.y * uv.y; transformed.z += sw * .15 * uv.y;");
  };
  const im = new THREE.InstancedMesh(blade, m, N);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3();
  for (let i = 0; i < N; i++) {
    const a = hash(i * 1.37) * Math.PI * 2, r = .5 + 7 * hash(i * 4.41) ** 1.3;
    const x = Math.cos(a) * r, z = Math.sin(a) * r, h = .02 + .035 * hash(i * 9.1);
    Q.setFromEuler(new THREE.Euler((hash(i * 2.9) - .5) * .5, hash(i * 6.6) * Math.PI, (hash(i * 3.3) - .5) * .5));
    M.compose(v3(x, th(x, z) - .003, z), Q, S.set(1, h, 1));
    im.setMatrixAt(i, M);
  }
  scene.add(im);
  return uT;
})();
for (let i = 0; i < 26; i++) {
  const a = hash(i * 8.8) * Math.PI * 2, r = .35 + 5 * hash(i * 1.9), x = Math.cos(a) * r, z = Math.sin(a) * r, s = .02 + .07 * hash(i * 4.4);
  const k = mesh(new THREE.DodecahedronGeometry(s, 0), clay(0x56606B, { roughness: .9, flatShading: true }), x, th(x, z) + s * .2, z);
  k.scale.set(1, .55, 1.2); k.rotation.set(hash(i) * 3, hash(i * 2) * 3, 0);
}

// ---------------------------------------------------------------- the stationary observer: a sensor head on a pan-tilt mount, on a tripod
const OBS = new THREE.Group(); scene.add(OBS);
const EYE = v3(0, .3, 0);                              // the sensor's eye (the observer view is shot from here)
const PAN = new THREE.Group(), TILT = new THREE.Group();
let OBS_LED;
{
  PARENT = OBS;
  const dark = metal(0x3A4047, .45), matte = clay(0x262B31, { roughness: .8 }), white = clay(0xD6DADE, { roughness: .45 }), rubber = clay(0x15181B, { roughness: .9 });
  const top = v3(0, .165, 0);
  for (let k = 0; k < 3; k++) {
    const a = k / 3 * Math.PI * 2 + .4, f = v3(Math.cos(a) * .11, th(Math.cos(a) * .11, Math.sin(a) * .11), Math.sin(a) * .11);
    rod(top, f, .0042, dark);
    const mid = top.clone().lerp(f, .55);
    rod(mid, v3(0, .085, 0), .0022, dark);                      // spreader
    cyl(.007, .009, .008, rubber, f.x, f.y + .004, f.z);
  }
  cyl(.012, .012, .018, matte, 0, .165, 0);
  cyl(.0065, .0065, .1, dark, 0, .215, 0);                       // mast
  cyl(.017, .019, .012, matte, 0, .268, 0);                      // pan base
  OBS.add(PAN); PAN.position.set(0, .274, 0);
  PARENT = PAN;
  cyl(.02, .02, .006, dark, 0, 0, 0, 24);
  rbox(.008, .042, .022, dark, -.042, .022, 0, .003);           // yoke arms
  rbox(.008, .042, .022, dark, .042, .022, 0, .003);
  rbox(.092, .007, .024, dark, 0, .003, 0, .003);
  PAN.add(TILT); TILT.position.set(0, EYE.y - .274, 0);
  PARENT = TILT;
  rbox(.074, .046, .066, white, 0, 0, .004, .008);              // housing
  rbox(.078, .012, .07, matte, 0, .026, .002, .004);            // sun shield
  cyl(.017, .017, .02, matte, 0, 0, -.034, 28, { rx: Math.PI / 2 });          // lens barrel
  cyl(.0145, .0145, .002, new THREE.MeshStandardMaterial({ color: 0x0A1A2C, roughness: .05, metalness: .2, envMapIntensity: 1 }), 0, 0, -.0445, 28, { rx: Math.PI / 2 });
  cyl(.019, .017, .008, matte, 0, 0, -.046, 28, { rx: Math.PI / 2, open: true });
  rbox(.03, .02, .006, matte, .015, -.005, .038, .002);         // back panel
  OBS_LED = glowSprite(BLUE, .035, TILT); OBS_LED.position.set(-.022, .008, .039);
  mesh(new THREE.SphereGeometry(.0032, 10, 8), glow(BLUE), -.022, .008, .037);
  PARENT = OBS;
  // a field case on the ground, cabled to the mast
  rbox(.08, .045, .055, clay(0x3B4249, { roughness: .7 }), .16, th(.16, .07) + .022, .07, .006);
  rbox(.05, .006, .02, dark, .16, th(.16, .07) + .047, .07, .003);
  const cable = new THREE.CatmullRomCurve3([v3(.13, th(.13, .06) + .01, .06), v3(.07, th(.07, .03) + .002, .03), v3(.02, .02, .01), v3(.004, .12, 0), v3(.004, .2, 0)]);
  add(new THREE.Mesh(new THREE.TubeGeometry(cable, 30, .0022, 6), rubber));
  PARENT = scene;
}
