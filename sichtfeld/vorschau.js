// Gemeinsamer Teil von explosion.html und roentgen.html: Modell aus mesh.json laden, Bühne aufbauen.
// Koordinaten wie in sensoren.js: Rahmenmitte bei x = 0, Boden bei y = 0, z in Fahrtrichtung.

const roh = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;

// Jede Farbgruppe wird ein Mesh. Pro Eckpunkt die Teilnummer als Attribut „teil“,
// daraus bauen die Seiten ihre eigenen Attribute (Versatz, Kern).
function ladeRoboter(daten, material) {
  const teile = daten.teile.map(t => ({
    mitte: new THREE.Vector3(t[0] + 30, t[1] + 20, t[2]),
    groesse: new THREE.Vector3(t[3], t[4], t[5]),
    kern: t[6] === 1,
  }));
  const gruppe = new THREE.Group(), netze = [];
  for (const g of daten.gruppen) {
    const pos = Float32Array.from(new Int16Array(roh(g.p)), x => x / 10);
    for (let k = 0; k < pos.length; k += 3) { pos[k] += 30; pos[k + 1] += 20; }
    let geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('teil', new THREE.BufferAttribute(Float32Array.from(new Uint16Array(roh(g.t))), 1));
    geo.setIndex(new THREE.BufferAttribute(new Uint32Array(roh(g.i)), 1));
    geo = geo.toNonIndexed();
    geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, material(g.farbe, g.art));
    m.userData = { farbe: g.farbe, art: g.art };
    gruppe.add(m);
    netze.push(m);
  }
  return { gruppe, netze, teile };
}

// Pro Eckpunkt einen Wert aus der Teile-Tabelle ablegen (n = 1 oder 3 Komponenten)
function teilAttribut(geo, name, n, wert) {
  const nr = geo.attributes.teil.array, a = new Float32Array(nr.length * n);
  for (let i = 0; i < nr.length; i++) {
    const w = wert(nr[i]);
    if (n === 1) a[i] = w; else { a[i * 3] = w.x; a[i * 3 + 1] = w.y; a[i * 3 + 2] = w.z; }
  }
  geo.setAttribute(name, new THREE.BufferAttribute(a, n));
}

function standardMaterial(farbe, art) {
  const blank = art === 'metall' || art === 'kuppel';
  return new THREE.MeshStandardMaterial({
    // Farben aus CAD sind sRGB, gerechnet wird linear: sonst wirkt alles blass
    color: new THREE.Color('#' + farbe).convertSRGBToLinear(), side: THREE.DoubleSide,
    roughness: art === 'kuppel' ? 0.12 : blank ? 0.38 : 0.62, metalness: blank ? 0.55 : 0.05,
    transparent: art === 'glas', opacity: art === 'glas' ? 0.45 : 1,
  });
}

function buehne(hintergrund) {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  document.body.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(hintergrund);
  const camera = new THREE.PerspectiveCamera(32, 1, 10, 20000);
  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.enablePan = false;
  const groesse = () => {
    renderer.setSize(innerWidth, innerHeight);
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
  };
  addEventListener('resize', groesse);
  groesse();
  return { renderer, scene, camera, controls };
}

const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
