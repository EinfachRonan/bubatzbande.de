// Ausrüstung sichtbar machen: Krieger-Netz in Teile zerlegen, umfärben, eigene Waffen, Schilde, Helme bauen und Symbole fürs Inventar malen.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { figurMat } from './figuren.js';
import { FORMEN, SLOTS } from './gegenstaende.js';

const F = h => new THREE.Color(h), P = Math.PI;
/* ---------- Farben: Stahl, Zierrat, Stoff, Leuchten ---------- */
const FARBEN = {
  normal: ['#8494a8', '#d99a2e', '#1f4fa8', '#ffb12e'],
  sonne: ['#ffe9b0', '#f0a828', '#a8431f', '#ffc83a'], grab: ['#6d6a92', '#3b3560', '#2a1f4a', '#a56bff'], sarg: ['#5d5a7c', '#8d7fc0', '#2c2348', '#a56bff'], krone: ['#6d6a92', '#d8a63a', '#2a1f4a', '#a56bff'], licht: ['#f0e2c0', '#f2ae30', '#c2481c', '#ffd23a'],
  faust: ['#a8432c', '#f0a030', '#6b1710', '#ff6a2a'],
  trotz: ['#5a4a50', '#e08a2a', '#7a1a1a', '#ff5a3a'],
  sturm: ['#9fd8f0', '#e6f4fa', '#2a7fa8', '#7fe8ff'],
  stern: ['#ffe0a0', '#f0a828', '#a8431f', '#ffd23a'],
  siegel: ['#b8482a', '#f0a030', '#6b1710', '#ff8a2a'],
};
for (const f in FORMEN) if (FORMEN[f].farben) FARBEN[f] = FORMEN[f].farben;
const aussehen = f => FORMEN[f].bild || f;
const ZONEN = ['ruestung', 'helm', 'handschuhe', 'hose', 'schuhe', 'schild'];

/* ---------- Krieger-Netz zerlegen: zusammenhängende Stücke nach Knochen zuordnen ---------- */
let teile;
function zerlege(m) {
  if (teile) return teile; const w = m.krieger.scene; w.updateMatrixWorld(true); let netz; w.traverse(o => { if (o.isSkinnedMesh) netz = o; }); netz.skeleton.update();
  const g = netz.geometry, n = g.attributes.position.count, pos = new Float32Array(n * 3), v = new THREE.Vector3(), ix = g.index.array, ids = new Map(), id = new Uint32Array(n), eltern = [], norm = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { netz.getVertexPosition(i, v).applyMatrix4(netz.matrixWorld); v.toArray(pos, i * 3); const k = `${Math.round(v.x * 5e3)},${Math.round(v.y * 5e3)},${Math.round(v.z * 5e3)}`; if (!ids.has(k)) { ids.set(k, eltern.length); eltern.push(eltern.length); } id[i] = ids.get(k); }
  const wurzel = a => { while (eltern[a] !== a) a = eltern[a] = eltern[eltern[a]]; return a; }; for (let i = 0; i < ix.length; i += 3) { eltern[wurzel(id[ix[i]])] = wurzel(id[ix[i + 1]]); eltern[wurzel(id[ix[i + 1]])] = wurzel(id[ix[i + 2]]); }
  const S = g.attributes.skinIndex, G = g.attributes.skinWeight, knochen = netz.skeleton.bones.map(b => b.name), st = new Map();
  for (let i = 0; i < n; i++) { const c = wurzel(id[i]); let s = st.get(c); if (!s) st.set(c, s = { n: 0, box: new THREE.Box3(), k: {} }); s.n++; s.box.expandByPoint(v.fromArray(pos, i * 3)); let b = 0, bw = -1; for (let j = 0; j < 4; j++) { const q = G.getComponent(i, j); if (q > bw) { bw = q; b = S.getComponent(i, j); } } s.k[knochen[b]] = (s.k[knochen[b]] || 0) + 1; }
  const gr = new THREE.Vector3(), mi = new THREE.Vector3();
  for (const s of st.values()) {
    const k = Object.entries(s.k).sort((a, b) => b[1] - a[1])[0][0]; s.box.getSize(gr); s.box.getCenter(mi); s.teil = 'koerper'; s.zone = 0;
    if (k === 'Head') { s.teil = 'helm'; s.zone = 1; }
    else if (k === 'hand_r' && (gr.z > .13 || gr.y > .2 || mi.z < -.16 || mi.z > .005)) { s.teil = 'waffe'; s.zone = 5; }
    else if (k === 'lowerarm_l' && s.box.max.y > 1.578) { s.teil = 'schild'; s.zone = 5; }
    else if (/^(hand|lowerarm)/.test(k)) s.zone = 2; else if (/^(foot|ball)/.test(k) || /^calf/.test(k) && !s.k.pelvis) s.zone = 4; else if (/^(calf|thigh|pelvis|spine_01)/.test(k)) s.zone = 3;
  }
  const zone = new Float32Array(n); for (let i = 0; i < n; i++) zone[i] = st.get(wurzel(id[i])).zone; g.setAttribute('zone', new THREE.BufferAttribute(zone, 1));
  const listen = { koerper: [], waffe: [], schild: [], helm: [] }; for (let i = 0; i < ix.length; i += 3) listen[st.get(wurzel(id[ix[i]])).teil].push(ix[i], ix[i + 1], ix[i + 2]);
  // ruhende Kopie in Grundhaltung für die Symbole
  const N = g.attributes.normal; for (let i = 0; i < n; i++) { v.fromBufferAttribute(N, i); netz.applyBoneTransform(i, Object.assign(v, { w: 0 })); v.normalize().toArray(norm, i * 3); }
  const ruhe = new THREE.BufferGeometry(); ruhe.setAttribute('position', new THREE.BufferAttribute(pos, 3)); ruhe.setAttribute('uv', g.attributes.uv); ruhe.setAttribute('zone', g.attributes.zone);
  return teile = { g, listen, ruhe, zone, stuecke: [...st.values()] };
}
const auswahl = (basis, liste) => { const g = new THREE.BufferGeometry(); for (const k in basis.attributes) g.setAttribute(k, basis.attributes[k]); g.setIndex(liste); return g; };

/* ---------- Bauteile aus einfachen Formen mit Farbverlauf ---------- */
// c = Farbe unten, c2 = Farbe oben (Verlauf entlang y), glut = leuchtet
function teil(g, c, c2 = c, glut = 0) {
  g = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(g.attributes)) if (k !== 'position') g.deleteAttribute(k); g.computeVertexNormals(); g.computeBoundingBox();
  const p = g.attributes.position, n = g.attributes.normal, a = new Float32Array(p.count * 4), A = F(c), B = F(c2), t = new THREE.Color(), b = g.boundingBox, h = Math.max(1e-4, b.max.y - b.min.y);
  for (let i = 0; i < p.count; i++) { t.copy(A).lerp(B, (p.getY(i) - b.min.y) / h); const k = glut ? 1 : .86 + .22 * Math.max(0, n.getY(i)) + .16 * Math.abs(n.getX(i)); a.set([t.r * k, t.g * k, t.b * k, glut ? .5 : 1], i * 4); }
  g.setAttribute('color', new THREE.BufferAttribute(a, 4)); return g;
}
const setz = (g, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(1, 1, 1)));
const flach = (pkt, dick, fase = .012) => { const s = new THREE.Shape(pkt.map(([x, y]) => new THREE.Vector2(x, y))); return new THREE.ExtrudeGeometry(s, { depth: Math.max(.001, dick - fase * 2), bevelThickness: fase, bevelSize: fase, bevelOffset: -fase, bevelSegments: 1, curveSegments: 8 }).translate(0, 0, -dick / 2 + fase); };
const stab = (r1, r2, h, n = 8) => new THREE.CylinderGeometry(r2, r1, h, n), kugel = r => new THREE.IcosahedronGeometry(r, 1), dreh = (p, n = 16) => new THREE.LatheGeometry(p.map(([x, y]) => new THREE.Vector2(x, y)), n);
const spiegel = p => [...p, ...p.slice().reverse().filter(([x]) => Math.abs(x) > 1e-4).map(([x, y]) => [-x, y])];
const horn = (r, l, bogen, n = 7) => { const g = new THREE.CylinderGeometry(.004, r, l, 7, n).translate(0, l / 2, 0), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const t = p.getY(i) / l; p.setX(i, p.getX(i) + Math.sin(t * bogen) * l * .55); p.setY(i, p.getY(i) * (1 - t * bogen * .16)); } return g; };

// Waffe: Griff im Ursprung, Klinge nach +y, Fläche zeigt nach z
function waffe(f) {
  const [st, zi, sf, gl] = FARBEN[f]; f = aussehen(f); const T = [teil(stab(.023, .021, .19), sf, '#6b4a30').translate(0, -.04, 0), teil(kugel(.038).translate(0, -.15, 0), zi)], hell = F(st).lerp(F('#ffffff'), .35).getStyle();
  const kreuz = (b, d = .05) => T.push(teil(flach(spiegel([[b, .035], [b * 1.08, .07], [b * .4, .08], [0, .095]]), d), zi));
  if (f === 'holz') { T.push(teil(flach(spiegel([[.05, .07], [.052, .72], [0, .84]]), .045, .008), st, '#c49a66')); T.push(teil(flach(spiegel([[.012, .1], [.012, .66]]), .05, .003), zi)); T.push(teil(flach([[-.14, .03], [.14, .03], [.14, .075], [-.14, .075]], .055, .008), zi)); }
  else if (f === 'kurz') { T.push(teil(flach(spiegel([[.055, .08], [.06, .5], [0, .72]]), .034, .014), st, hell)); kreuz(.1); }
  else if (f === 'lang') { T.push(teil(flach(spiegel([[.052, .08], [.05, .84], [0, 1.02]]), .036, .015), st, hell)); T.push(teil(flach(spiegel([[.01, .12], [.009, .7]]), .042, .003), zi)); kreuz(.16); }
  else if (f === 'kolben') { T.push(teil(stab(.022, .02, .66), sf, '#8a6238').translate(0, .3, 0)); T.push(teil(kugel(.085).translate(0, .68, 0), st, hell)); for (let i = 0; i < 6; i++) T.push(teil(setz(flach([[.05, .56], [.13, .62], [.15, .7], [.12, .77], [.04, .81]], .03, .008), 0, 0, 0, 0, i * P / 3), st, hell)); T.push(teil(stab(.034, .034, .05).translate(0, .54, 0), zi)); }
  else if (f === 'saebel') { T.push(teil(flach([[-.035, .08], [-.05, .35], [-.02, .62], [.07, .86], [.2, 1.03], [.13, .8], [.075, .58], [.05, .34], [.045, .08]], .03), st, hell)); T.push(teil(flach([[-.12, .03], [-.13, .08], [0, .065], [.13, .02], [.1, -.02], [0, .02]], .05), zi)); }
  else if (f === 'breit') { T.push(teil(flach(spiegel([[.075, .09], [.1, .2], [.11, .82], [.07, .97], [0, 1.1]]), .045, .018), st, hell)); T.push(teil(flach(spiegel([[.012, .16], [.012, .7], [0, .76]]), .056, .004), gl, gl, 1)); T.push(teil(flach(spiegel([[.17, .03], [.19, .075], [.06, .09], [0, .11]]), .06), zi)); }
  else if (f === 'axt') {
    T.push(teil(stab(.022, .02, .8), sf, '#8a6238').translate(0, .36, 0)); T.push(teil(flach([[-.02, .55], [.1, .57], [.23, .43], [.29, .62], [.27, .82], [.2, .95], [.1, .78], [-.02, .8]], .055, .02), st, hell)); T.push(teil(flach([[.02, .57], [-.08, .6], [-.2, .68], [-.08, .76], [.02, .78]], .045, .014), st)); T.push(teil(stab(.036, .036, .06).translate(0, .84, 0), zi)); T.push(teil(stab(.034, .034, .05).translate(0, .5, 0), zi)); T.push(teil(flach([[.08, .64], [.16, .62], [.18, .7], [.08, .72]], .064, .004), gl, gl, 1));
  } else if (f === 'sonne') {
    T.push(teil(flach(spiegel([[.05, .1], [.085, .18], [.05, .28], [.07, .42], [.045, .55], [.06, .7], [.035, .86], [0, 1.1]]), .034, .013), st, '#ffffff')); T.push(teil(flach(spiegel([[.014, .12], [.012, .74], [0, .84]]), .044, .004), gl, gl, 1));
    for (let i = 0; i < 8; i++) if (i !== 4) T.push(teil(setz(flach([[-.022, .05], [0, .15], [.022, .05]], .03, .006), 0, .055, 0, 0, 0, i / 8 * P * 2), zi)); T.push(teil(setz(stab(.066, .066, .045, 14), 0, .055, 0, P / 2), zi)); T.push(teil(setz(stab(.042, .042, .06, 12), 0, .055, 0, P / 2), gl, gl, 1));
  } else {
    T.push(teil(flach([[-.06, .09], [-.1, .2], [-.06, .27], [-.1, .4], [-.055, .47], [-.085, .62], [-.045, .7], [0, 1.08], [.05, .72], [.09, .66], [.055, .52], [.1, .45], [.06, .32], [.1, .24], [.06, .09]], .04, .014), st, '#b7b2e6')); T.push(teil(flach(spiegel([[.016, .14], [.01, .72], [0, .8]]), .05, .004), gl, gl, 1));
    for (const x of [-1, 1]) T.push(teil(setz(horn(.03, .2, .9), x * .02, .05, 0, 0, x > 0 ? 0 : P, x > 0 ? -1.2 : 1.2 - 2.4), zi, '#d8cba8')); T.push(teil(kugel(.045).translate(0, .06, 0), '#d8cba8')); for (const x of [-1, 1]) T.push(teil(kugel(.012).translate(x * .016, .066, .038), gl, gl, 1));
  }
  return mergeGeometries(T);
}
// Schild: Mitte im Ursprung, oben = +y, Vorderseite = +z, Griffseite hinten
function schild(f) {
  const [st, zi, sf, gl] = FARBEN[f]; f = aussehen(f); const T = [], heller = (c, k = .22) => F(c).lerp(F('#fff'), k).getStyle(), woelb = (g, k = .9) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) - k * (p.getX(i) ** 2)); return g; };
  if (f === 'rund') {
    T.push(teil(setz(dreh([[0, -.02], [.31, -.02], [.335, 0], [.31, .035], [.28, .03], [0, .06]], 18), 0, 0, 0, P / 2), zi)); T.push(teil(setz(dreh([[.285, .03], [.2, .06], [.09, .08], [0, .08]], 18), 0, 0, 0, P / 2), sf, heller(sf))); T.push(teil(setz(dreh([[.1, .07], [.09, .1], [.05, .13], [0, .14]], 14), 0, 0, 0, P / 2), st));
    for (let i = 0; i < 4; i++) T.push(teil(setz(flach([[-.02, .1], [-.028, .29], [.028, .29], [.02, .1]], .03, .006), 0, 0, .065, 0, 0, i * P / 2 + P / 4), zi)); for (let i = 0; i < 8; i++) T.push(teil(kugel(.018).translate(Math.sin(i * P / 4) * .305, Math.cos(i * P / 4) * .305, .035), st));
  } else if (f === 'brett') {
    for (let i = -2; i <= 2; i++) T.push(teil(flach([[-.048, -.3 - (i % 2) * .02], [.048, -.3], [.048, .3 + (i % 2) * .025], [-.048, .3]], .045, .008).translate(i * .1, 0, 0), i % 2 ? sf : st, heller(sf, .1))); for (const y of [-.17, .17]) { T.push(teil(flach([[-.25, -.03], [.25, -.03], [.25, .03], [-.25, .03]], .03, .006).translate(0, y, .03), zi)); for (const x of [-.2, 0, .2]) T.push(teil(kugel(.013).translate(x, y, .05), '#8d979f')); }
  } else if (f === 'drache') {
    const a = [...spiegel([[.12, -.24], [.25, .1], [.25, .3], [.12, .34], [0, .36]])]; a[0] = [.13, -.22]; a.unshift([0, -.45]); const b = a.map(([x, y]) => [x * .84, y * .86 + .01]); T.push(teil(woelb(flach(a, .05)), zi)); T.push(teil(woelb(flach(b, .05)).translate(0, 0, .022), sf, heller(sf))); T.push(teil(woelb(flach(spiegel([[.026, -.33], [.026, .29]]), .05)).translate(0, 0, .036), st)); T.push(teil(woelb(flach([[-.2, .06], [.2, .06], [.2, .11], [-.2, .11]], .05)).translate(0, 0, .034), st)); T.push(teil(setz(stab(.055, .07, .05, 12), 0, .085, .07, P / 2), st, heller(st)));
  } else if (f === 'turm') {
    const a = spiegel([[.2, -.42], [.25, -.38], [.25, .34], [.13, .42], [0, .45]]), b = a.map(([x, y]) => [x * .84, y * .88]); T.push(teil(woelb(flach(a, .05)), zi)); T.push(teil(woelb(flach(b, .05)).translate(0, 0, .022), sf, heller(sf))); T.push(teil(woelb(flach(spiegel([[.03, -.36], [.03, .36]]), .05)).translate(0, 0, .036), st)); T.push(teil(woelb(flach([[-.2, .04], [.2, .04], [.2, .1], [-.2, .1]], .05)).translate(0, 0, .034), st)); T.push(teil(setz(new THREE.OctahedronGeometry(.055), 0, .07, .075), gl, gl, 1));
  } else {
    const a = spiegel([[.13, -.46], [.24, .18], [.15, .44], [0, .47]]), b = a.map(([x, y]) => [x * .82, y * .88]); T.push(teil(woelb(flach(a, .06)), st, '#8b87b0')); T.push(teil(woelb(flach(b, .05)).translate(0, 0, .026), sf, '#4a3c78')); T.push(teil(woelb(flach(spiegel([[.022, -.3], [.022, .06], [.12, .07], [.12, .12], [.022, .13], [.022, .3], [0, .34]]), .045)).translate(0, 0, .044), zi));
    T.push(teil(kugel(.06).scale(1, 1.1, .8).translate(0, .1, .09), '#d8cba8')); for (const x of [-1, 1]) T.push(teil(kugel(.016).translate(x * .022, .108, .134), gl, gl, 1)); for (const [x, y] of [[-.17, .26], [.17, .26], [-.1, -.36], [.1, -.36]]) T.push(teil(new THREE.OctahedronGeometry(.026).translate(x, y, .035), gl, gl, 1));
  }
  return mergeGeometries(T);
}
// Helm: Ursprung in Kopfmitte, Gesicht nach +z, oben +y
function helm(f) {
  const [st, zi, sf, gl] = FARBEN[f]; f = aussehen(f); const T = [], hell = F(st).lerp(F('#fff'), .3).getStyle(), augen = (y, z) => { for (const x of [-1, 1]) T.push(teil(kugel(.016).scale(1.5, .55, .7).translate(x * .045, y, z), gl, gl, 1)); };
  if (f === 'haube') {
    T.push(teil(dreh([[.128, -.19], [.15, -.15], [.158, -.03], [.16, .05], [.135, .115], [.07, .165], [0, .2]], 14).scale(.95, 1, 1.05), st, hell)); T.push(teil(dreh([[.158, .012], [.172, .02], [.172, .05], [.158, .06]], 14).scale(.95, 1, 1.05), zi)); T.push(teil(flach([[-.085, .0], [.085, .0], [.075, -.07], [.05, -.17], [-.05, -.17], [-.075, -.07]], .05, .004).translate(0, 0, .143), '#0c0f1c')); augen(-.035, .172); T.push(teil(flach([[-.016, .05], [.016, .05], [.02, -.09], [-.02, -.09]], .035, .006).translate(0, 0, .178), zi));
    for (const x of [-1, 1]) T.push(teil(flach([[x * .05, -.05], [x * .11, -.03], [x * .105, -.17], [x * .045, -.19]].sort((a, b) => x * 0 || 0), .05, .008).translate(0, 0, .128), sf));
  } else if (f === 'horn') {
    T.push(teil(dreh([[.125, -.15], [.15, -.12], [.165, -.03], [.165, .05], [.14, .12], [.08, .165], [0, .175]], 16).scale(.95, 1, 1.05), st, hell)); T.push(teil(dreh([[.165, -.012], [.182, 0], [.182, .035], [.165, .047]], 16).scale(.95, 1, 1.05), zi)); T.push(teil(flach([[-.09, -.012], [.09, -.012], [.09, -.06], [-.09, -.06]], .05, .006).translate(0, .0, .15), '#0c0f1c')); T.push(teil(flach([[-.022, .06], [.022, .06], [.018, -.13], [0, -.15], [-.018, -.13]], .04).translate(0, 0, .18), zi)); augen(-.035, .178);
    T.push(teil(flach(spiegel([[.1, -.06], [.09, -.17], [.03, -.2], [0, -.16]]), .05).translate(0, 0, .135), st)); for (const x of [-1, 1]) { T.push(teil(setz(stab(.055, .048, .05, 9), x * .16, .06, 0, 0, 0, -x * 1.15), zi)); const h = horn(.044, .3, 1.35); if (x > 0) h.scale(-1, 1, 1); const i = h.toNonIndexed(); if (x > 0) { const p = i.attributes.position; for (let k = 0; k < p.count; k += 3) for (let c = 0; c < 3; c++) { const q = p.array[k * 3 + c]; p.array[k * 3 + c] = p.array[(k + 1) * 3 + c]; p.array[(k + 1) * 3 + c] = q; } } T.push(teil(setz(i, x * .17, .062, 0, 0, 0, -x * 1.15), '#e8dcbc', '#8a6a48')); }
  } else if (f === 'topf') {
    T.push(teil(dreh([[.15, -.19], [.165, -.17], [.16, .06], [.15, .11], [.1, .15], [0, .16]], 14).scale(.93, 1, 1.06), st, hell)); T.push(teil(dreh([[.163, .02], [.174, .03], [.172, .055], [.16, .065]], 14).scale(.93, 1, 1.06), zi)); T.push(teil(flach([[-.1, .014], [.1, .014], [.1, -.024], [-.1, -.024]], .06, .004).translate(0, 0, .145), '#0c0f1c')); augen(-.004, .176); T.push(teil(flach(spiegel([[.016, -.19], [.016, .14], [0, .15]]), .05).translate(0, 0, .162), zi));
    for (let i = 0; i < 6; i++) T.push(teil(kugel(.009).translate((i % 2 ? 1 : -1) * .05, -.07 - (i >> 1) * .035, .166), '#0c0f1c')); T.push(teil(setz(flach([[-.16, 0], [-.13, .1], [-.02, .15], [.1, .11], [.17, -.05], [.12, -.02], [0, .04], [-.1, .0]], .05), 0, .14, 0, 0, P / 2), sf, F(sf).lerp(F('#fff'), .3).getStyle()));
  } else {
    T.push(teil(dreh([[.12, -.17], [.15, -.12], [.16, 0], [.15, .08], [.09, .14], [0, .155]], 16).scale(.95, 1, 1.05), st, '#8b87b0')); T.push(teil(flach([[-.1, .03], [-.02, -.01], [.02, -.01], [.1, .03], [.085, -.05], [.02, -.06], [.014, -.16], [-.014, -.16], [-.02, -.06], [-.085, -.05]], .06, .004).translate(0, 0, .138), '#0c0f1c')); augen(-.022, .172); T.push(teil(dreh([[.16, .03], [.182, .04], [.186, .085], [.168, .09]], 16).scale(.95, 1, 1.05), zi));
    for (let i = 0; i < 9; i++) { const a = i / 9 * P * 2, h = i === 0 ? .2 : i % 2 ? .1 : .14; T.push(teil(setz(flach([[-.03, 0], [-.01, h * .6], [0, h], [.01, h * .6], [.03, 0]], .024, .005), Math.sin(a) * .168, .08, Math.cos(a) * .185, 0, a), zi, '#ffe9a0')); } T.push(teil(setz(new THREE.OctahedronGeometry(.032).scale(.8, 1.3, .6), 0, .085, .2), gl, gl, 1)); for (const a of [1.4, -1.4, 2.8]) T.push(teil(setz(new THREE.OctahedronGeometry(.018), Math.sin(a) * .178, .062, Math.cos(a) * .196), gl, gl, 1));
  }
  return mergeGeometries(T);
}
// Schmuck gibt es nur als Symbol
function schmuck(f) {
  const [st, zi, , gl] = FARBEN[f], istRing = FORMEN[f].slot === 'ring'; f = aussehen(f); const T = [];
  if (f === 'reif') { T.push(teil(setz(new THREE.TorusGeometry(.2, .05, 8, 26), 0, 0, 0), zi, st)); for (let i = 0; i < 10; i++) T.push(teil(kugel(.022).translate(Math.sin(i * P / 5) * .2, Math.cos(i * P / 5) * .2, .045), st)); }
  else if (istRing) {
    T.push(teil(setz(new THREE.TorusGeometry(.2, f === 'siegel' ? .05 : .036, 8, 26), 0, -.05, 0), zi, st)); T.push(teil(stab(.05, .08, .06).translate(0, .16, 0), zi)); if (f === 'siegel') { T.push(teil(setz(stab(.12, .12, .05, 8), 0, .2, .02, P / 2), zi)); T.push(teil(setz(stab(.075, .075, .08, 6), 0, .2, .02, P / 2), gl, gl, 1)); } else T.push(teil(new THREE.OctahedronGeometry(.085).scale(1, .9, .8).translate(0, .235, 0), gl, F(gl).lerp(F('#fff'), .5).getStyle(), 1));
  } else {
    for (let i = 0; i < 17; i++) { const a = (i - 8) / 8 * 1.25 + P; T.push(teil(kugel(.021).translate(Math.sin(a) * .24, .1 - Math.cos(a) * .24 - .1 + (i - 8) ** 2 * .0002, 0).scale(1, -1, 1), zi, st)); }
    if (f === 'zahn') for (let i = -2; i <= 2; i++) T.push(teil(setz(flach([[-.028, 0], [.028, 0], [.02, -.1], [0, -.18 + Math.abs(i) * .03]], .04, .008), i * .075, -.14 + i * i * .022, .01, 0, 0, i * .22), '#f0e6c8', '#c9b48c'));
    else if (f === 'mond') { T.push(teil(flach(Array.from({ length: 13 }, (_, i) => { const a = -2.3 + i / 12 * 4.6; return [Math.sin(a) * .13, -Math.cos(a) * .13]; }).concat(Array.from({ length: 9 }, (_, i) => { const a = 1.9 - i / 8 * 3.8; return [Math.sin(a) * .085, .035 - Math.cos(a) * .085]; })), .04, .008).translate(0, -.2, 0), st, '#ffffff')); T.push(teil(kugel(.042).translate(0, -.17, .01), gl, gl, 1)); }
    else if (f === 'scheibe') { T.push(teil(setz(stab(.12, .12, .04, 18), 0, -.21, 0, P / 2), zi, st)); T.push(teil(setz(stab(.09, .09, .055, 18), 0, -.21, 0, P / 2), st)); T.push(teil(setz(flach([[0, -.06], [.05, 0], [0, .06], [-.05, 0]], .03, .006), 0, -.21, .035), gl)); }
    else if (f === 'tropfen') { for (let i = -1; i <= 1; i++) T.push(teil(kugel(i ? .045 : .075).scale(1, 1.35, .7).translate(i * .13, -.2 + Math.abs(i) * .04, 0), gl, F(gl).lerp(F('#fff'), .4).getStyle(), 1)); }
    else { for (let i = 0; i < 8; i++) T.push(teil(setz(flach([[-.035, .05], [0, i % 2 ? .13 : .18], [.035, .05]], .035, .008), 0, -.2, 0, 0, 0, i * P / 4), zi, st)); T.push(teil(kugel(.07).scale(1, 1, .6).translate(0, -.2, .02), gl, gl, 1)); }
  }
  return mergeGeometries(T);
}
const lager = new Map(); export const form = f => { if (!lager.has(f)) lager.set(f, { waffe, schild, helm, amulett: schmuck, ring: schmuck }[FORMEN[f].slot](f)); return lager.get(f); };

/* ---------- Am Krieger anbringen ---------- */
const lage = (x, y, z, X, Y, Z, s) => new THREE.Matrix4().makeBasis(new THREE.Vector3(...X), new THREE.Vector3(...Y), new THREE.Vector3(...Z)).setPosition(x, y, z).scale(new THREE.Vector3(s, s, s));
// Lage in der Grundhaltung: Knochen, Matrix von Bauteil nach Modell
const ORT = { waffe: ['hand_r', lage(-.745, 1.425, -.062, [0, 1, 0], [0, 0, 1], [1, 0, 0], 1)], schild: ['lowerarm_l', lage(.60, 1.6, -.03, [0, 0, 1], [1, 0, 0], [0, 1, 0], 1.18)], helm: ['Head', lage(0, 1.715, -.008, [1, 0, 0], [0, 1, 0], [0, 0, 1], 1.17)] };
const teilMat = u => { const m = figurMat(null, u, '#ffd9a0', '1.32', 'teil'); m.vertexColors = true; return m; };
export class Ausstattung {
  constructor(fig, m) {   // direkt nach new Figur aufrufen, solange die Grundhaltung stimmt
    const T = zerlege(m); this.fig = fig; this.u = fig.u; fig.modell.traverse(o => { if (o.isSkinnedMesh) this.netz = o; }); this.netz.geometry = auswahl(T.g, [...T.g.index.array]); this.T = T;
    this.zonen = { uAn: { value: new Float32Array(6) }, uStahl: { value: ZONEN.map(() => new THREE.Color()) }, uZier: { value: ZONEN.map(() => new THREE.Color()) }, uTuch: { value: ZONEN.map(() => new THREE.Color()) }, uLeucht: { value: ZONEN.map(() => new THREE.Color()) } };
    this.netz.material = figurMat(m.kriegerBild, this.u, '#ffd9a0', '1.32', 'zonen', this.zonen); this.mat = teilMat(this.u); this.teile = {}; fig.wurzel.updateMatrixWorld(true); const inv = fig.modell.matrixWorld;
    for (const [k, [b, M]] of Object.entries(ORT)) { const kn = fig.modell.getObjectByName(b), n = this.teile[k] = new THREE.Mesh(undefined, this.mat); n.matrixAutoUpdate = false; n.matrix.copy(kn.matrixWorld).invert().multiply(inv).multiply(M); n.castShadow = true; n.frustumCulled = false; n.visible = false; kn.add(n); }
    this.zeige({});
  }
  zeige(an, ohneSchild = false) {
    const k = ZONEN.map(s => an[s]?.f || '').join() + (an.waffe?.f || '') + ohneSchild; if (k === this.stand) return; this.stand = k; const L = this.T.listen, ix = [...L.koerper];
    for (const s of ['waffe', 'schild', 'helm']) { const f = an[s]?.f, n = this.teile[s]; n.visible = !!f && !(s === 'schild' && ohneSchild); if (f) n.geometry = form(f); else if (!(s === 'schild' && ohneSchild)) for (const i of L[s]) ix.push(i); }
    this.netz.geometry.setIndex(ix);
    ZONEN.forEach((s, i) => faerbe(this.zonen, i, an[s]?.f));
  }
}
function faerbe(z, i, f) { z.uAn.value[i] = f ? 1 : 0; const c = FARBEN[f] || FARBEN.normal; z.uStahl.value[i].set(c[0]); z.uZier.value[i].set(c[1]); z.uTuch.value[i].set(c[2]); z.uLeucht.value[i].set(c[3]); }
export const glutFarbe = an => FARBEN[an.waffe?.f || '']?.[3];
export function fliegenderSchild(m, an, u) {   // Netz für den Schildwurf, Mitte im Ursprung
  const f = an.schild?.f; if (f) return new THREE.Mesh(form(f), teilMat(u)); const g = auswahl(zerlege(m).ruhe, zerlege(m).listen.schild).toNonIndexed(); g.applyMatrix4(ORT.schild[1].clone().invert()); g.computeVertexNormals(); return new THREE.Mesh(g, figurMat(m.kriegerBild, u, '#ffd9a0', '1.32'));
}

/* ---------- Symbole: jedes Teil einmal in 3D fotografieren. Läuft nur beim Bauen (bau/symbole.mjs), das Spiel lädt das fertige Bild. ---------- */
export const bilder = {};   // Form oder Platzname -> Bild-Adresse
export function maleSymbole(m) {
  const N = 144, L = document.createElement('canvas'), R = new THREE.WebGLRenderer({ canvas: L, antialias: true, alpha: true, preserveDrawingBuffer: true }); R.setPixelRatio(1); R.setSize(N, N, false); R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.15;
  const S = new THREE.Scene(), K = new THREE.OrthographicCamera(-1, 1, 1, -1, -5, 5), li = new THREE.DirectionalLight('#fff0d0', 3.2), u = () => ({ blitz: { value: 0 }, glut: { value: new THREE.Color(0) }, puls: { value: 0 } }); li.position.set(-2, 3, 4); S.add(li, new THREE.HemisphereLight('#cfe0ff', '#6b5f48', 2)); const T = zerlege(m), pivot = new THREE.Group(); S.add(pivot);
  const foto = (g, mat, name, rx, ry, rz) => {
    const n = new THREE.Mesh(g, mat); pivot.add(n); pivot.rotation.set(rx, ry, rz); pivot.updateMatrixWorld(true); const b = new THREE.Box3(), p = g.attributes.position, v = new THREE.Vector3(); if (g.index) for (const i of g.index.array) b.expandByPoint(v.fromBufferAttribute(p, i).applyMatrix4(n.matrixWorld)); else for (let i = 0; i < p.count; i++) b.expandByPoint(v.fromBufferAttribute(p, i).applyMatrix4(n.matrixWorld));
    const c = b.getCenter(new THREE.Vector3()), s = b.getSize(v), r = Math.max(s.x, s.y) * .54; Object.assign(K, { left: c.x - r, right: c.x + r, top: c.y + r, bottom: c.y - r }); K.updateProjectionMatrix(); R.render(S, K); bilder[name] = L.toDataURL(); pivot.remove(n);
  };
  const DREH = { waffe: [0, .25, -.75], schild: [.1, -.35, 0], helm: [.12, -.5, 0], ring: [.25, -.4, 0], amulett: [0, -.15, 0] }, tm = teilMat(u());
  for (const f in FORMEN) if (DREH[FORMEN[f].slot]) foto(form(f), tm, f, ...DREH[FORMEN[f].slot]);
  // Kleidung: Stücke des Kriegers in passender Farbe
  const zonenListe = (z, extra) => T.listen.koerper.filter((_, i, a) => { const q = i - i % 3; return T.zone[a[q]] === z && (!extra || extra(T.ruhe.attributes.position, a[q])); });
  const LISTE = { ruestung: zonenListe(0, (p, i) => p.getZ(i) > -.2), handschuhe: zonenListe(2, (p, i) => p.getX(i) > 0), hose: zonenListe(3), schuhe: zonenListe(4), schild: T.listen.schild, helm: T.listen.helm, waffe: T.listen.waffe };
  const KD = { ruestung: [.05, -.35, 0], handschuhe: [.4, .2, 1.1], hose: [.05, -.35, 0], schuhe: [.25, -.7, 0] };
  const kleid = (slot, f) => { const g = auswahl(T.ruhe, LISTE[slot]).toNonIndexed(); if (ORT[slot] && !f) g.applyMatrix4(ORT[slot][1].clone().invert()); g.computeVertexNormals(); const z = { uAn: { value: new Float32Array(6) }, uStahl: { value: ZONEN.map(() => new THREE.Color()) }, uZier: { value: ZONEN.map(() => new THREE.Color()) }, uTuch: { value: ZONEN.map(() => new THREE.Color()) }, uLeucht: { value: ZONEN.map(() => new THREE.Color()) } }; ZONEN.forEach((s, i) => faerbe(z, i, f)); const mat = figurMat(m.kriegerBild, u(), '#ffd9a0', '1.32', 'zonen', z); foto(g, mat, f || slot, ...(DREH[slot] || KD[slot])); g.dispose(); mat.dispose(); };
  for (const f in FORMEN) if (['ruestung', 'handschuhe', 'hose', 'schuhe'].includes(FORMEN[f].slot)) kleid(FORMEN[f].slot, f); for (const s of Object.keys(SLOTS)) if (LISTE[s]) kleid(s, null);
  foto(form('amulett_01'), tm, 'amulett', ...DREH.amulett); foto(form('ring_04'), tm, 'ring', ...DREH.ring);
  tm.dispose(); R.dispose(); R.forceContextLoss();
}
