// keep the glowing overlays out of the ambient-occlusion buffer (they would darken themselves and what sits behind)
{
  const ov = gtao._overrideVisibility.bind(gtao);
  gtao._overrideVisibility = function () { ov(); const cache = this._visibilityCache; scene.traverse((o) => { if (o.userData.noAO && o.visible) { o.visible = false; cache.push(o); } }); };
}
const noAO = (o) => { o.userData.noAO = true; o.castShadow = false; o.receiveShadow = false; return o; };

// ---------------------------------------------------------------- the floor: a fine procedural grid (reference 2) that fades into the dark
const WORLD = new THREE.Group(); scene.add(WORLD);
const gridMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false,
  uniforms: { uOff: { value: new THREE.Vector2() }, uA: { value: 1 }, uFar: { value: 14 } },
  vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `uniform vec2 uOff; uniform float uA, uFar; varying vec3 vW;
    float line(vec2 p, float s, float wd){ vec2 g = abs(fract(p / s - .5) - .5) * s; vec2 f = fwidth(p); vec2 l = 1. - smoothstep(f * wd * .5, f * wd * 1.5, g); return max(l.x, l.y); }
    void main(){
      vec2 p = vW.xz + uOff;
      float minor = line(p, .25, 1.), major = line(p, 1., 1.6);
      float d = length(vW.xz - cameraPosition.xz);
      float fade = 1. - smoothstep(uFar * .35, uFar, d);
      vec3 c = mix(vec3(.55, .62, .7) * minor * .3, vec3(.75, .85, 1.) * .5, major);
      float a = max(minor * .2, major * .4) * fade * uA;
      gl_FragColor = vec4(c, a);
    }`,
});
gridMat.extensions = { derivatives: true };
const floorY = 0;
const grid = noAO(new THREE.Mesh(new THREE.PlaneGeometry(80, 80), gridMat)); grid.rotation.x = -Math.PI / 2; grid.position.y = floorY + .001; WORLD.add(grid);
const shadowFloor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShadowMaterial({ opacity: .42, color: 0x000000 }));
shadowFloor.rotation.x = -Math.PI / 2; shadowFloor.position.y = floorY; shadowFloor.receiveShadow = true; WORLD.add(shadowFloor);

// ---------------------------------------------------------------- the wireframe terrain from zurelcontracting.com: rolling hills drawn as fine white lines
const TERR = new THREE.Group(); WORLD.add(TERR);
{
  const N = 120, S = 70, pos = [];
  const hgt = (x, z) => {
    const r = Math.hypot(x, z), ring = smr(clamp((r - 6) / 10));
    return ring * (1.6 * Math.sin(x * .19 + 1.3) * Math.cos(z * .16 - .4) + .9 * Math.sin(x * .41 + z * .23) + .5 * Math.cos(z * .55 - x * .12) + 1.2) - .05;
  };
  const P = (i, j) => { const x = (i / N - .5) * S, z = (j / N - .5) * S; return [x, hgt(x, z), z]; };
  for (let i = 0; i <= N; i++) for (let j = 0; j < N; j++) { pos.push(...P(i, j), ...P(i, j + 1)); pos.push(...P(j, i), ...P(j + 1, i)); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  const m = new THREE.LineBasicMaterial({ color: 0xB9C4D0, transparent: true, opacity: .26, fog: true });
  TERR.add(new THREE.LineSegments(g, m)); TERR.userData.mat = m;
}

// ---------------------------------------------------------------- wind streaks (the hook): thin light lines that slide past the drone
const WIND = new THREE.Group(); scene.add(WIND);
const windMat = glow(0xCFE4FF, { transparent: true, opacity: .5, blending: THREE.AdditiveBlending, depthWrite: false });
const windG = new THREE.CylinderGeometry(.0007, .0007, 1, 5, 1, true); windG.rotateZ(Math.PI / 2);
const WIND_N = 46;
const windI = noAO(new THREE.InstancedMesh(windG, windMat, WIND_N)); windI.frustumCulled = false; WIND.add(windI);
function placeWind(t, amt, c) {        // amt 0..1; c: the drone centre the streaks pass
  WIND.visible = amt > .01; if (!WIND.visible) return;
  windMat.opacity = .35 * amt;
  for (let i = 0; i < WIND_N; i++) {
    const sp = 1.6 + hash(i * 3.1) * 1.4, ph = (t * sp / 3.2 + hash(i)) % 1, len = .25 + hash(i * 7.7) * .55;
    const x = c.x + 1.6 - ph * 3.2, y = c.y + (hash(i * 1.9) - .5) * .7, z = c.z + (hash(i * 5.3) - .45) * 1.1;
    const fade = Math.sin(ph * Math.PI);
    M4.compose(V.set(x, y, z), Q.identity(), V2.set(len * fade + .001, 1, 1)); windI.setMatrixAt(i, M4);
  }
  windI.instanceMatrix.needsUpdate = true;
}
