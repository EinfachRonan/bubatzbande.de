// Eigene 3D-Figuren: Stiefel, Motorrad, Luftschiff. Alles aus Grundformen gebaut, Farben stecken in den Ecken.
const T = window.THREE;
const V = (x, y, z) => new T.Vector3(x, y, z);
function platziere(g, p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1]) {
  return g.applyMatrix4(new T.Matrix4().compose(V(...p), new T.Quaternion().setFromEuler(new T.Euler(...r)), V(...s)));
}
export function verschmelzen(teile) {
  const pos = [], nor = [], col = [];
  for (const [geo, farbe] of teile) {
    const g = geo.index ? geo.toNonIndexed() : geo, c = new T.Color(farbe);
    pos.push(...g.attributes.position.array); nor.push(...g.attributes.normal.array);
    for (let i = 0; i < g.attributes.position.count; i++) col.push(c.r, c.g, c.b);
  }
  const b = new T.BufferGeometry();
  b.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
  b.setAttribute('normal', new T.Float32BufferAttribute(nor, 3));
  b.setAttribute('color', new T.Float32BufferAttribute(col, 3));
  return b;
}
const zyl = (r1, r2, h, n = 24) => new T.CylinderGeometry(r1, r2, h, n);
const kugel = (r, n = 20) => new T.SphereGeometry(r, n, Math.ceil(n * .7));
const stab = (a, b, r) => { const v = b.clone().sub(a), g = zyl(r, r, v.length(), 10);
  return g.applyMatrix4(new T.Matrix4().compose(a.clone().add(b).multiplyScalar(.5), new T.Quaternion().setFromUnitVectors(V(0, 1, 0), v.normalize()), V(1, 1, 1))); };
const platte = (punkte, dicke, rund, kurvig = true) => {
  const s = new T.Shape();
  if (kurvig) { const v = punkte.map(p => new T.Vector2(...p)); s.setFromPoints(new T.SplineCurve([...v, v[0]]).getPoints(48)); }
  else s.setFromPoints(punkte.map(p => new T.Vector2(...p)));
  const g = new T.ExtrudeGeometry(s, { depth: dicke, bevelEnabled: true, bevelThickness: rund, bevelSize: rund, bevelOffset: -rund * .6, bevelSegments: 5, curveSegments: 8 });
  return g.translate(0, 0, -dicke / 2);
};
const sockel = (f, m) => [
  [platziere(zyl(1.62, 1.78, .3, 40), [0, .15, 0]), f.dunkel],
  [platziere(new T.TorusGeometry(1.6, .1, 10, 40), [0, .32, 0], [Math.PI / 2, 0, 0]), m],
  [platziere(zyl(1.5, 1.5, .12, 40), [0, .33, 0]), f.haupt]];

// Alle Figuren schauen nach +x und stehen auf y = 0
const bau = {
  stiefel(f, m) {
    const y = .4, t = sockel(f, m);
    t.push([platziere(platte([[-.95, .3], [-.95, 1.2], [-.86, 2.3], [-.92, 3.15], [-.1, 3.3], [.5, 3.12], [.42, 2.2], [.62, 1.55], [1.25, 1.22], [1.72, .85], [1.7, .35], [.4, .28]], .62, .34), [-.2, y, 0]), f.haupt]);
    t.push([platziere(platte([[-1.05, .06], [-1.08, .34], [.2, .36], [1.7, .36], [1.86, .2], [1.72, .06], [.2, .04]], .82, .24), [-.2, y + .02, 0]), '#2a2030']);
    t.push([platziere(new T.BoxGeometry(.62, .34, 1.12), [-.88, y + .1, 0]), '#2a2030']);
    t.push([platziere(new T.TorusGeometry(.62, .2, 12, 28), [-.42, y + 3.2, 0], [Math.PI / 2, 0, 0], [1.08, .92, 1]), f.hell]);
    t.push([platziere(zyl(.5, .5, .1, 24), [-.42, y + 3.27, 0]), '#2a2030']);
    for (let i = 0; i < 3; i++) t.push([platziere(new T.CapsuleGeometry(.09, .62, 4, 8), [.34 + i * .02 + (i ? 0 : .28), y + 1.62 + i * .44, 0], [Math.PI / 2, 0, 0]), m]);
    t.push([platziere(new T.TorusGeometry(.62, .075, 8, 28), [-.42, y + 2.45, 0], [Math.PI / 2, 0, 0], [1.08, 1, 1]), m]);
    return t;
  },
  motorrad(f, m) {
    const y = .4, t = sockel(f, m), rad = x => {
      t.push([platziere(new T.TorusGeometry(.72, .25, 14, 32), [x, y + .97, 0]), '#241c2b']);
      t.push([platziere(zyl(.5, .5, .2, 28), [x, y + .97, 0], [Math.PI / 2, 0, 0]), m]);
      t.push([platziere(zyl(.3, .3, .3, 20), [x, y + .97, 0], [Math.PI / 2, 0, 0]), f.dunkel]);
      t.push([platziere(new T.TorusGeometry(1.03, .13, 8, 24, Math.PI * .8), [x, y + .97, 0], [0, 0, x < 0 ? .5 : .1], [1, 1, 2.6]), f.haupt]);
    };
    rad(-1.5); rad(1.55);
    t.push([platziere(platte([[-1.5, 1.55], [-.7, 1.9], [.5, 1.95], [.95, 1.5], [.4, .75], [-.55, .72]], .34, .16), [0, y, 0]), f.dunkel]);
    t.push([platziere(kugel(1), [.38, y + 2.15, 0], [0, 0, -.12], [.86, .5, .5]), f.haupt]);
    t.push([platziere(zyl(.13, .13, .12), [.5, y + 2.63, 0], [0, 0, -.12]), m]);
    t.push([platziere(kugel(1), [-.88, y + 2.08, 0], [0, 0, .12], [.95, .24, .46]), '#2f2436']);
    t.push([platziere(new T.BoxGeometry(.62, .6, .72), [.05, y + 1.12, 0], [0, 0, .25]), m]);
    for (let i = 0; i < 3; i++) t.push([platziere(new T.BoxGeometry(.72, .06, .84), [.03 - i * .05, y + 1.0 + i * .18, 0], [0, 0, .25]), '#4a3e52']);
    for (const z of [-.3, .3]) t.push([stab(V(1.55, y + .97, z), V(.98, y + 2.55, z), .085), m]);
    t.push([stab(V(.86, y + 2.75, -.82), V(.86, y + 2.75, .82), .07), m]);
    for (const z of [-.82, .82]) t.push([platziere(new T.CapsuleGeometry(.115, .3, 4, 10), [.8, y + 2.75, z], [Math.PI / 2, 0, 0]), '#2a2030']);
    t.push([platziere(kugel(.34), [1.3, y + 2.3, 0]), f.haupt]);
    t.push([platziere(zyl(.27, .27, .1), [1.6, y + 2.3, 0], [0, 0, Math.PI / 2]), '#fff3c4']);
    for (const z of [-.46, .46]) t.push([stab(V(.2, y + .72, z), V(-1.95, y + .86, z), .12), m]);
    return t;
  },
  luftschiff(f, m) {
    const y = 3.35, t = sockel(f, m), prof = [];
    t.push([stab(V(0, .3, 0), V(0, y - 1.2, 0), .1), m]);
    for (let i = 0; i <= 28; i++) { const a = i / 28 * Math.PI; prof.push(new T.Vector2(Math.max(.001, Math.pow(Math.sin(a), .8) * 1.22 * (1 - .16 * Math.cos(a))), -Math.cos(a) * 2.75)); }
    t.push([platziere(new T.LatheGeometry(prof, 40), [0, y, 0], [0, 0, -Math.PI / 2]), f.haupt]);
    for (const [x, r] of [[-1.3, 1.17], [0, 1.24], [1.3, 1.03]]) t.push([platziere(new T.TorusGeometry(r, .075, 8, 40), [x, y, 0], [0, Math.PI / 2, 0]), f.hell]);
    t.push([platziere(kugel(.3), [2.62, y, 0], [0, 0, 0], [.8, 1, 1]), m]);
    for (let i = 0; i < 4; i++) { const g = platte([[-1.65, .75], [-2.75, 1.65], [-3.1, 1.6], [-2.85, .3], [-2.1, .2]], .06, .06, false); g.rotateX(i * Math.PI / 2); g.translate(0, y, 0); t.push([g, i % 2 ? f.dunkel : f.hell]); }
    t.push([platziere(new T.CapsuleGeometry(.38, 1.25, 6, 14), [.15, y - 1.42, 0], [0, 0, Math.PI / 2]), '#3a2c42']);
    for (let i = 0; i < 4; i++) for (const z of [-.36, .36]) t.push([platziere(kugel(.1, 8), [-.4 + i * .36, y - 1.36, z]), '#fff3c4']);
    for (const z of [-.95, .95]) {
      t.push([platziere(new T.CapsuleGeometry(.17, .4, 4, 10), [-.55, y - 1.05, z], [0, 0, Math.PI / 2]), m]);
      t.push([platziere(new T.BoxGeometry(.05, .95, .13), [-.95, y - 1.05, z], [.6, 0, 0]), '#2a2030']);
    }
    return t;
  }
};
export const figurArt = n => n >= 10 ? 'luftschiff' : n >= 5 ? 'motorrad' : 'stiefel';
const lager = new Map();
export function figurGeo(art, farbe, metall) {
  const k = art + farbe + metall; if (lager.has(k)) return lager.get(k);
  const c = new T.Color(farbe), mix = (z, a) => '#' + c.clone().lerp(new T.Color(z), a).getHexString();
  const g = verschmelzen(bau[art]({ haupt: farbe, dunkel: mix('#120818', .55), hell: mix('#ffffff', .55) }, metall));
  lager.set(k, g); return g;
}

/* Würfel: abgerundeter Block, Augen auf Leinwand */
export function wuerfelGeo(s = 1.7, r = .3) {
  const g = new T.BoxGeometry(s, s, s, 12, 12, 12), p = g.attributes.position, n = g.attributes.normal, k = s / 2 - r;
  for (let i = 0; i < p.count; i++) {
    const v = V(p.getX(i), p.getY(i), p.getZ(i)), c = V(...v.toArray().map(a => Math.max(-k, Math.min(k, a)))), d = v.clone().sub(c);
    if (d.lengthSq() > 0) { d.normalize(); const q = c.add(d.clone().multiplyScalar(r)); p.setXYZ(i, q.x, q.y, q.z); n.setXYZ(i, d.x, d.y, d.z); }
  }
  return g;
}
const O = .25, augen = { 1: [[0, 0]], 2: [[-1, -1], [1, 1]], 3: [[-1, -1], [0, 0], [1, 1]], 4: [[-1, -1], [1, -1], [-1, 1], [1, 1]], 5: [[-1, -1], [1, -1], [0, 0], [-1, 1], [1, 1]], 6: [[-1, -1], [-1, 0], [-1, 1], [1, -1], [1, 0], [1, 1]] };
export function wuerfelMat(flaeche, punkt, leuchten, env) {
  return [2, 5, 1, 6, 3, 4].map(a => {
    const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d');
    x.fillStyle = flaeche; x.fillRect(0, 0, 256, 256);
    for (const [i, j] of augen[a]) { const px = 128 + i * O * 256, py = 128 + j * O * 256, g = x.createRadialGradient(px - 5, py - 6, 2, px, py, 27);
      g.addColorStop(0, punkt); g.addColorStop(.86, punkt); g.addColorStop(1, 'rgba(0,0,0,.25)'); x.fillStyle = g; x.beginPath(); x.arc(px, py, 27, 0, 7); x.fill(); }
    const t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; t.anisotropy = 4;
    return new T.MeshPhysicalMaterial({ map: t, roughness: .3, clearcoat: 1, clearcoatRoughness: .12, envMap: env, envMapIntensity: .55, ...(leuchten ? { emissiveMap: t, emissive: '#ffffff', emissiveIntensity: .55 } : {}) });
  });
}
export const augeOben = a => new T.Quaternion().setFromUnitVectors({ 1: V(0, 1, 0), 6: V(0, -1, 0), 2: V(1, 0, 0), 5: V(-1, 0, 0), 3: V(0, 0, 1), 4: V(0, 0, -1) }[a], V(0, 1, 0));
