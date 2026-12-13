// Sensoren, Entfernungskarten und Sichtfeld-Volumen für beide Seiten
const rad = THREE.MathUtils.degToRad;
const TX = Math.tan(rad(34)), TY = Math.tan(rad(26.5));

function sensor(name, pos, az, pitch, lidar) {
  const a = rad(az), p = rad(pitch);
  const f = new THREE.Vector3(Math.sin(a) * Math.cos(p), -Math.sin(p), Math.cos(a) * Math.cos(p));
  const r = new THREE.Vector3(Math.cos(a), 0, -Math.sin(a));
  const u = new THREE.Vector3().crossVectors(f, r);
  if (u.y < 0) u.negate();
  const o = new THREE.Vector3(...pos);
  if (!lidar) o.addScaledVector(u, 3).addScaledVector(f, 2.5);
  const rt = new THREE.WebGLCubeRenderTarget(lidar ? 2048 : 1024, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  return { name, o, f, r, u, lidar, an: true, rt, cam: new THREE.CubeCamera(lidar ? 20 : 6, 12000, rt) };
}

const VARIANTEN = {
  wett: { name: 'Wettbewerb', datei: 'wettbewerb', lidar: [0, 197.8, 213.9], neigung: 20 },
  wsem: { name: 'W-Seminar (kopfüber)', datei: 'wseminar', lidar: [0, 253, 170], neigung: 0, kopfueber: true }
};

// Roboter aus dem CAD, in mm; y = 0 ist der Boden, +z vorne. Jede Gruppe heißt "teil ort farbe art"
function roboter(mesh, schatten) {
  const robot = new THREE.Group(), kopf = new THREE.Group(), gruppen = {};
  robot.add(kopf);
  for (const k in VARIANTEN) {
    gruppen[k] = { kopf: new THREE.Group(), rest: new THREE.Group() };
    kopf.add(gruppen[k].kopf);
    robot.add(gruppen[k].rest);
  }
  const roh = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;
  for (const [key, [v, i]] of Object.entries(mesh)) {
    const [teil, ort, farbe, art] = key.split(' ');
    const pos = Float32Array.from(new Int16Array(roh(v)), x => x / 10);
    for (let k = 0; k < pos.length; k += 3) { pos[k] += 30; pos[k + 1] += 20; }
    let g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(roh(i)), 1));
    g = g.toNonIndexed();
    g.computeVertexNormals();
    const blank = art === 'metall' || art === 'kuppel';
    const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: '#' + farbe, side: THREE.DoubleSide,
      roughness: art === 'kuppel' ? 0.12 : blank ? 0.45 : 0.65, metalness: blank ? 0.45 : 0.05,
      transparent: art === 'glas', opacity: art === 'glas' ? 0.5 : 1 }));
    m.castShadow = m.receiveShadow = schatten;
    (teil === 'robot' ? robot : gruppen[teil][ort]).add(m);
  }
  return { robot, kopf, zeige(name) { for (const k in gruppen) gruppen[k].kopf.visible = gruppen[k].rest.visible = k === name; } };
}

function setzeLidar(s, v) {
  const kipp = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), rad(v.neigung));
  s.o.set(...v.lidar);
  s.f.set(0, 0, 1).applyQuaternion(kipp);
  s.u.set(0, v.kopfueber ? -1 : 1, 0).applyQuaternion(kipp);
  s.r.set(1, 0, 0);
}

// +x ist in Fahrtrichtung links
function alleSensoren() {
  return [
    sensor('LiDAR Mid-360S', [0, 197.8, 213.9], 0, 20, true),
    sensor('ToF rechts', [-52, 145, 11], 270, 20),
    sensor('ToF links', [52, 145, 11], 90, 20),
    sensor('ToF hinten rechts', [-30, 130, -92], 210, 15),
    sensor('ToF hinten links', [30, 130, -92], 150, 15)
  ];
}

const tiefeMat = new THREE.ShaderMaterial({
  side: THREE.DoubleSide,
  uniforms: { o: { value: new THREE.Vector3() } },
  vertexShader: 'varying vec3 w; void main() { vec4 p = modelMatrix * vec4(position, 1.0); w = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
  fragmentShader: 'varying vec3 w; uniform vec3 o; void main() { gl_FragColor = vec4(1.0 - length(w - o) / 20000.0, 0.0, 0.0, 1.0); }'
});

// Was beim Rendern der Entfernungen nicht mitzählt, wird kurz ausgeblendet
function nurEntfernung(renderer, scene, ohne, zeichnen) {
  const vorher = ohne.map(o => o.visible), hintergrund = scene.background;
  ohne.forEach(o => o.visible = false);
  scene.background = null;
  scene.overrideMaterial = tiefeMat;
  renderer.setClearColor(0x000000, 1);
  zeichnen();
  renderer.setRenderTarget(null);
  scene.overrideMaterial = null;
  scene.background = hintergrund;
  ohne.forEach((o, i) => o.visible = vorher[i]);
}

function karten(renderer, scene, sensoren, ohne, kopf) {
  for (const s of sensoren) {
    nurEntfernung(renderer, scene, s.lidar ? [...ohne, kopf] : ohne, () => {
      s.cam.position.copy(s.o);
      tiefeMat.uniforms.o.value.copy(s.o);
      s.cam.update(renderer, scene);
    });
  }
}

// Füllt den sichtbaren Raum jedes Sensors, samt Schatten hinter Hindernissen
function volumen(renderer, scene, camera, sensoren) {
  const uni = {
    entf: { value: null }, invProj: { value: new THREE.Matrix4() }, welt: { value: new THREE.Matrix4() }, auge: { value: new THREE.Vector3() },
    lang: { value: 800 }, hoch: { value: 1700 }, dicht: { value: 1 }, lidarDicht: { value: 1 }
  };
  sensoren.forEach((s, i) => Object.assign(uni, { ['o' + i]: { value: s.o }, ['f' + i]: { value: s.f }, ['r' + i]: { value: s.r },
    ['u' + i]: { value: s.u }, ['t' + i]: { value: s.rt.texture }, ['a' + i]: { value: 1 } }));

  const probe = (s, i) => {
    const fov = s.lidar
      ? `float el = dot(d, u${i}) / l; if (el >= -0.1219 && el <= 0.7880 && l > 100.0`
      : `float z = dot(d, f${i}), x = dot(d, r${i}) / (max(z, 1.0) * ${TX.toFixed(5)}), y = dot(d, u${i}) / (max(z, 1.0) * ${TY.toFixed(5)});
          if (z > 0.0 && abs(x) <= 1.0 && abs(y) <= 1.0 && l < lang`;
    // an den Rändern dichter, damit man die Form erkennt
    const farbe = s.lidar ? 'li += (1.0 + 3.0 * (1.0 - smoothstep(0.0, 0.015, min(el + 0.1219, 0.788 - el)))) * (0.92 * exp(-l * l / 270000.0) + 0.08 / (1.0 + l * l / 810000.0));'
      : 'to += 1.0 + 3.0 * smoothstep(0.92, 1.0, max(abs(x), abs(y)));';
    return `{ vec3 d = p - o${i}; float l = length(d); ${fov} && a${i} > 0.5
          && (1.0 - textureCube(t${i}, d).r) * 20000.0 > l - 4.0) { ${farbe} } }`;
  };

  const mat = new THREE.ShaderMaterial({
    uniforms: uni, depthTest: false, depthWrite: false,
    vertexShader: 'varying vec2 v; void main() { v = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `varying vec2 v; uniform sampler2D entf; uniform mat4 invProj, welt; uniform vec3 auge; uniform float lang, hoch, dicht, lidarDicht;
      ${sensoren.map((s, i) => `uniform vec3 o${i}, f${i}, r${i}, u${i}; uniform samplerCube t${i}; uniform float a${i};`).join('\n')}
      void main() {
        vec4 h = invProj * vec4(v * 2.0 - 1.0, 1.0, 1.0);
        vec3 dir = normalize((welt * vec4(h.xyz / h.w, 1.0)).xyz - auge);
        float ende = (1.0 - texture2D(entf, v).r) * 20000.0;
        // nur im Kasten rund um den Roboter abtasten
        vec3 lo = vec3(-2600.0, 0.0, -2500.0), hi = vec3(2600.0, hoch, 2700.0);
        vec3 a = (lo - auge) / dir, b = (hi - auge) / dir;
        vec3 nah = min(a, b), fern = max(a, b);
        float von = max(max(nah.x, nah.y), max(nah.z, 0.0)), bis = min(min(fern.x, fern.y), min(fern.z, ende));
        if (bis <= von) { gl_FragColor = vec4(0.0); return; }
        const int N = 180;
        float ds = (bis - von) / float(N);
        float t = von + ds * fract(sin(dot(v, vec2(12.9898, 78.233))) * 43758.5453);
        vec3 summe = vec3(0.0); float rest = 1.0;
        for (int i = 0; i < N; i++, t += ds) {
          vec3 p = auge + dir * t;
          float li = 0.0, to = 0.0;
          ${sensoren.map(probe).join('\n')}
          float sl = li * 0.00048 * lidarDicht, st = to * 0.0014, sig = (sl + st) * dicht;
          if (sig > 0.0) {
            vec3 c = (vec3(0.15, 0.85, 1.0) * sl + vec3(1.0, 0.66, 0.1) * st) / (sl + st);
            float al = 1.0 - exp(-sig * ds);
            summe += rest * al * c;
            rest *= 1.0 - al;
          }
        }
        gl_FragColor = vec4(summe, 1.0 - rest);
      }`
  });

  const rtE = new THREE.WebGLRenderTarget(2, 2, { type: THREE.FloatType });
  const rtV = new THREE.WebGLRenderTarget(2, 2, { type: THREE.HalfFloatType });
  const flach = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat);
  const misch = new THREE.Mesh(quad.geometry, new THREE.ShaderMaterial({
    uniforms: { bild: { value: rtV.texture } }, transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false,
    vertexShader: mat.vertexShader,
    fragmentShader: 'varying vec2 v; uniform sampler2D bild; void main() { gl_FragColor = texture2D(bild, v); }'
  }));

  return {
    uni,
    zeichne(ohne) {
      sensoren.forEach((s, i) => uni['a' + i].value = s.an ? 1 : 0);
      const size = renderer.getDrawingBufferSize(new THREE.Vector2()).multiplyScalar(0.6).floor();
      rtE.setSize(size.x, size.y);
      rtV.setSize(size.x, size.y);
      nurEntfernung(renderer, scene, ohne, () => {
        tiefeMat.uniforms.o.value.copy(camera.position);
        renderer.setRenderTarget(rtE);
        renderer.clear();
        renderer.render(scene, camera);
      });
      uni.entf.value = rtE.texture;
      uni.invProj.value.copy(camera.projectionMatrixInverse);
      uni.welt.value.copy(camera.matrixWorld);
      uni.auge.value.copy(camera.position);
      renderer.setRenderTarget(rtV);
      renderer.clear();
      renderer.render(quad, flach);
      renderer.setRenderTarget(null);
      renderer.autoClear = false;
      renderer.render(misch, flach);
      renderer.autoClear = true;
    }
  };
}

// Raster der Messzonen, dort wo die Strahlen auftreffen (treffer liefert den Endpunkt)
function zonenLinien(s, nx, ny, treffer) {
  const pts = [];
  const punkt = (x, y) => treffer(s.o, new THREE.Vector3().copy(s.f).addScaledVector(s.r, x * TX).addScaledVector(s.u, y * TY).normalize());
  const linie = fn => {
    let alt = fn(-1);
    for (let k = 1; k <= 24; k++) {
      const neu = fn(-1 + k / 12);
      if (alt && neu) pts.push(alt, neu);
      alt = neu;
    }
  };
  for (let i = 0; i <= nx; i++) linie(t => punkt(-1 + 2 * i / nx, t));
  for (let j = 0; j <= ny; j++) linie(t => punkt(t, -1 + 2 * j / ny));
  return pts;
}

// Grenzen des LiDAR-Sichtfelds (-7° bis 52°) bis zur Entfernung r, im selben Stil wie die ToF-Felder;
// ende liefert, wo ein Strahl am Boden aufhört
function lidarFeld(s, r, farbe, ende) {
  const UNTEN = rad(-7), OBEN = rad(52), rand = [], netz = [];
  const punkt = (a, el, l = r) => ende(s.o, new THREE.Vector3().addScaledVector(s.r, Math.sin(a) * Math.cos(el))
    .addScaledVector(s.f, Math.cos(a) * Math.cos(el)).addScaledVector(s.u, Math.sin(el)), l);
  const linie = (pts, fn, n) => {
    for (let k = 0; k < n; k++) pts.push(fn(k / n), fn((k + 1) / n));
  };
  for (const el of [UNTEN, OBEN]) linie(rand, t => punkt(t * 2 * Math.PI, el), 180);
  for (let k = 1; k < 12; k++) linie(netz, t => punkt(t * 2 * Math.PI, UNTEN + (OBEN - UNTEN) * k / 12), 180);
  for (let k = 0; k < 96; k++) linie(netz, t => punkt(k / 96 * 2 * Math.PI, UNTEN + (OBEN - UNTEN) * t), 24);
  for (let k = 0; k < 4; k++) for (const el of [UNTEN, OBEN]) linie(rand, t => punkt(k / 4 * 2 * Math.PI, el, r * t), 24);
  const feld = new THREE.Group();
  for (const [pts, deckung] of [[rand, 0.85], [netz, 0.22]]) feld.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts),
    new THREE.LineBasicMaterial({ color: farbe, transparent: true, opacity: deckung, depthWrite: false, fog: false })));
  return feld;
}
