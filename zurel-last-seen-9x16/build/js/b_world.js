
// ---------------------------------------------------------------- sky: blue-hour gradient, afterglow low in the west, faint stars high up
const SUNDIR = v3(-1, -.03, -.25).normalize();
const SKY = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: { uSun: { value: SUNDIR }, uHz: { value: HZ }, uTime: { value: 0 }, uStar: { value: 1 } },
  vertexShader: "varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
  fragmentShader: `uniform vec3 uSun, uHz; uniform float uTime, uStar; varying vec3 vD;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
      return mix(mix(h(i), h(i + vec2(1., 0.)), f.x), mix(h(i + vec2(0., 1.)), h(i + vec2(1., 1.)), f.x), f.y); }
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
      // airglow: a faint green-teal band just above the haze
      c += vec3(.03, .07, .06) * exp(-abs(e - .07) * 18.) * .5;
      // the Milky Way: a soft, mottled band arching over the sky
      vec3 mwN = normalize(vec3(.55, .35, -.76));
      float mw = exp(-pow(dot(d, mwN) / .2, 2.));
      vec2 mp = vec2(atan(d.z, d.x) * 3., e * 6.);
      float mn = .5 * vn(mp * 2.) + .3 * vn(mp * 5.3 + 7.) + .2 * vn(mp * 11. + 3.);
      c += vec3(.12, .13, .18) * mw * smoothstep(.3, .8, mn) * smoothstep(.06, .4, e) * .9 * uStar;
      // stars: three layers (many faint, some medium, a few bright with a soft halo), colours from blue-white to warm
      for (int L = 0; L < 3; L++) {
        float fL = float(L), sc = 260. - fL * 70., th = .993 + fL * .0028 - mw * smoothstep(.3, .8, mn) * .004;
        vec2 sp = vec2(atan(d.z, d.x), asin(clamp(e, -1., 1.))) * sc;
        vec2 cell = floor(sp); vec2 f = fract(sp) - .5;
        float r = h(cell + fL * 31.7);
        vec2 jo = vec2(h(cell + 3.1 + fL), h(cell + 7.7 + fL)) - .5;
        float dd = length(f - jo * .6);
        float core = smoothstep(.06 + fL * .03, 0., dd), halo = exp(-dd * dd * 60.) * fL * .18;
        float tw = .7 + .3 * sin(uTime * (1.5 + r * 7.) + r * 40.);
        vec3 sc3 = mix(vec3(.75, .85, 1.), vec3(1., .86, .7), h(cell + 11.3 + fL));
        c += sc3 * step(th, r) * (core + halo) * tw * (.55 + fL * .55) * smoothstep(.1, .45, e) * uStar;
      }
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
        hl *= .62 + .55 * tf(p * 7.) + .25 * (tf(p * 23. + 4.) - .5);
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
        totalEmissiveRadiance += vec3(.045, .06, .075) * (.4 + .7 * tf(vWP.xz * 3.1) + .5 * tf(vWP.xz * 17.)) * (1. - smoothstep(1.5, 9., rr));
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
  const N = 7500, blade = new THREE.BufferGeometry();
  blade.setAttribute("position", new THREE.Float32BufferAttribute([-.006, 0, 0, .006, 0, 0, 0, 1, 0], 3));
  blade.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, .5, 1], 2));
  blade.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({ color: 0x587262, emissive: 0x1C2C32, roughness: .9, side: THREE.DoubleSide });
  const uT = { value: 0 };
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uT = uT;
    sh.vertexShader = "uniform float uT;\n" + sh.vertexShader.replace("#include <begin_vertex>",
      "#include <begin_vertex>\n vec4 ip = instanceMatrix * vec4(0.,0.,0.,1.); float sw = sin(uT * 2.1 + ip.x * 9. + ip.z * 7.) * .5 + sin(uT * 3.7 + ip.x * 23.) * .25; transformed.x += sw * .35 * uv.y * uv.y; transformed.z += sw * .15 * uv.y;");
  };
  const im = new THREE.InstancedMesh(blade, m, N);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3();
  for (let i = 0; i < N; i++) {
    const a = hash(i * 1.37) * Math.PI * 2, r = .35 + 7 * hash(i * 4.41) ** 1.7;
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

// ---------------------------------------------------------------- the stationary observer: an electro-optical sensor head (day lens and
// an infrared window) on a pan-tilt yoke, on a survey tripod, cabled to a rugged field case with an antenna
const OBS = new THREE.Group(); scene.add(OBS);
const EYE = v3(0, .3, 0);                              // the sensor's eye (the observer view is shot from here)
const PAN = new THREE.Group(), TILT = new THREE.Group();
let OBS_LED;
{
  PARENT = OBS;
  const dark = hmetal(0x30363E, .4), alu = hmetal(0x8E98A3, .32), matte = hclay(0x22272D, .75), white = paint({ color: 0xE3E7EB, roughness: .38, clearcoat: .5 }),
    rubber = hclay(0x121417, .9), olive = paint({ color: 0x3E463F, roughness: .6, clearcoat: .2 }), orange = hclay(0xD9822B, .5);
  const top = v3(0, .165, 0);
  // tripod: cast hub, two-section legs with flip locks, spreaders, rubber feet
  cyl(.014, .012, .014, dark, 0, .165, 0, 24);
  for (let k = 0; k < 3; k++) {
    const a = k / 3 * Math.PI * 2 + .4, ca = Math.cos(a), sa = Math.sin(a);
    const f = v3(ca * .115, th(ca * .115, sa * .115), sa * .115), hinge = v3(ca * .012, .162, sa * .012);
    rbox(.008, .012, .01, dark, hinge.x, hinge.y, hinge.z, .002).rotation.y = -a;
    const mid = hinge.clone().lerp(f, .52);
    rod(hinge, mid, .0052, alu);
    rod(mid, f, .0036, dark);
    const lk = rbox(.011, .012, .009, matte, mid.x, mid.y, mid.z, .002); lk.lookAt(f); lk.rotateX(Math.PI / 2);
    cyl(.0055, .0075, .01, rubber, f.x, f.y + .004, f.z, 14);
    rod(hinge.clone().lerp(f, .4), v3(0, .092, 0), .0016, alu);                               // spreader
  }
  cyl(.006, .006, .012, dark, 0, .092, 0, 14);
  // centre column: two telescoping sections with a locking collar
  cyl(.0075, .0075, .06, alu, 0, .2, 0, 20);
  cyl(.0095, .0095, .008, matte, 0, .231, 0, 20);
  cyl(.0062, .0062, .03, alu, 0, .248, 0, 20);
  // pan base: a motor drum with a graduated ring
  cyl(.018, .021, .014, dark, 0, .266, 0, 32);
  cyl(.0215, .0215, .0025, alu, 0, .2715, 0, 40);
  OBS.add(PAN); PAN.position.set(0, .274, 0);
  PARENT = PAN;
  cyl(.02, .02, .006, dark, 0, 0, 0, 32);
  for (const s of [-1, 1]) {
    rbox(.009, .05, .026, dark, s * .047, .022, 0, .004);                                         // yoke arms
    cyl(.015, .015, .012, matte, s * .047, .026, 0, 28, { rz: Math.PI / 2 });                     // tilt motor hubs
    cyl(.009, .009, .0135, alu, s * .047, .026, 0, 24, { rz: Math.PI / 2 });
  }
  rbox(.1, .008, .028, dark, 0, .003, 0, .003);
  PAN.add(TILT); TILT.position.set(0, EYE.y - .274, 0);
  PARENT = TILT;
  rbox(.074, .05, .074, white, 0, 0, .004, .012);                                              // housing
  rbox(.078, .056, .008, matte, 0, 0, -.034, .006);                                            // front bezel
  for (let i = 0; i < 9; i++) rbox(.0022, .007, .05, dark, -.032 + i * .008, .0285, .01, .001); // heat-sink fins
  rbox(.084, .0035, .088, white, 0, .034, -.006, .0017);                                       // sun shield
  rbox(.03, .02, .004, matte, .012, -.004, .042, .002);                                         // back panel
  for (const x of [-.022, -.012]) cyl(.0035, .0035, .008, alu, x, -.014, .044, 14, { rx: Math.PI / 2 });   // cable glands
  // day lens: barrel, hood, coated glass
  const ex = -.013;
  cyl(.0175, .0175, .018, matte, ex, -.001, -.044, 36, { rx: Math.PI / 2 });
  cyl(.0205, .018, .01, matte, ex, -.001, -.056, 36, { rx: Math.PI / 2, open: true });
  cyl(.0182, .0182, .0015, alu, ex, -.001, -.0532, 36, { rx: Math.PI / 2 });
  cyl(.0158, .0158, .0012, hglass(0x0A1526), ex, -.001, -.0535, 36, { rx: Math.PI / 2 });
  cyl(.007, .007, .0008, hglass(0x2A1B48, { envMapIntensity: 2.2 }), ex, -.001, -.0542, 24, { rx: Math.PI / 2 });
  // infrared window (germanium, faintly amber) and a laser-rangefinder port
  rbox(.024, .024, .006, matte, .022, .004, -.04, .003);
  cyl(.0085, .0085, .0012, hglass(0x2A1A0C, { envMapIntensity: 1.8, metalness: .5 }), .022, .004, -.0435, 28, { rx: Math.PI / 2 });
  cyl(.0038, .0038, .002, hglass(0x101820), .022, -.014, -.039, 18, { rx: Math.PI / 2 });
  // a small ID plate
  const ID = cvs(256, 64, (g, w, h) => { g.fillStyle = "#1E242B"; g.fillRect(0, 0, w, h); g.fillStyle = "#C9D2DB"; g.font = "700 34px 'IBM Plex Mono', monospace"; g.textBaseline = "middle"; g.fillText("OBS-01", 18, h / 2 + 2); g.fillStyle = "#73B7FF"; g.fillRect(w - 46, 18, 28, 28); });
  for (const s of [-1, 1]) mesh(new THREE.PlaneGeometry(.032, .008), new THREE.MeshStandardMaterial({ map: ID, roughness: .5 }), s * .0373, .008, .01, { ry: s * Math.PI / 2 });
  OBS_LED = glowSprite(BLUE, .035, TILT); OBS_LED.position.set(-.022, .008, .043);
  mesh(new THREE.SphereGeometry(.0032, 10, 8), glow(BLUE), -.022, .008, .041);
  PARENT = OBS;
  // rugged field case on the ground: ribbed lid, latches, handle, status light and a whip antenna; cabled to the mast
  const cx = .16, cz = .07, cy = th(cx, cz);
  const cs = new THREE.Group(); OBS.add(cs); cs.position.set(cx, cy, cz); cs.rotation.y = -.35;
  PARENT = cs;
  rbox(.086, .036, .058, olive, 0, .018, 0, .007);
  rbox(.088, .014, .06, olive, 0, .041, 0, .007);
  for (const x of [-.03, -.01, .01, .03]) rbox(.004, .004, .056, olive, x, .049, 0, .0015);
  for (const x of [-.026, .026]) rbox(.012, .012, .004, dark, x, .034, .031, .0015);
  rbox(.03, .004, .006, dark, 0, .051, 0, .0015);
  rod(v3(-.016, .05, 0), v3(-.016, .056, 0), .0015, dark); rod(v3(.016, .05, 0), v3(.016, .056, 0), .0015, dark);
  rod(v3(-.016, .056, 0), v3(.016, .056, 0), .0018, rubber);
  cyl(.0035, .0045, .006, dark, .034, .05, -.02, 12);
  rod(v3(.034, .053, -.02), v3(.034, .17, -.024), .0009, rubber);
  rbox(.006, .003, .004, orange, -.034, .036, .031, .001);
  const cl = glowSprite(0x6BFF9A, .008, cs); cl.position.set(-.02, .036, .032); cl.material.opacity = .55;
  PARENT = OBS;
  const cable = new THREE.CatmullRomCurve3([v3(.125, th(.125, .06) + .012, .062), v3(.07, th(.07, .03) + .003, .03), v3(.02, .018, .012), v3(.006, .1, .004), v3(.007, .23, .004)]);
  add(new THREE.Mesh(new THREE.TubeGeometry(cable, 40, .0024, 8), rubber));
  PARENT = scene;
}
