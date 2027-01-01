// Eigene 3D-Figuren und Würfel. Die Modelle kommen fertig aus Blender (modelle.js), hier bekommen sie Farbe und Glanz.
import { modelle, werkstoffe, teiler } from './modelle.js';
const T = window.THREE;
const V = (x, y, z) => new T.Vector3(x, y, z);
const roh = new Map(), lies = (s, Art) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new Art(u.buffer); };
function modell(name) {
  if (roh.has(name)) return roh.get(name); const [p, n, a, w, d] = modelle[name], lage = Float32Array.from(lies(p, Int16Array), x => x / 32767 * 8), g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(lage, 3)); g.setAttribute('normal', new T.BufferAttribute(lies(n, Int8Array), 3, true)); g.setIndex(new T.BufferAttribute(lies(d, Uint16Array), 1));
  // Weiche Verschattung aus Blender: Mulden werden dunkler, offene Flächen bleiben, wie sie sind
  const m = { g, hell: Float32Array.from(lies(a, Uint8Array), x => .42 + .58 * Math.min(1, Math.sqrt(x / 255) * 1.35)), w: lies(w, Uint8Array) }; g.computeBoundingSphere(); roh.set(name, m); return m;
}
/* Je Werkstoff: Farbe (oder Teil der Spielerfarbe), Metall, Rauheit */
const GLANZ = { haupt: [0, .34], dunkel: [0, .36], hell: [0, .7], metall: [1, .24], chrom: [1, .16], gummi: [0, .62], naht: [0, .75], schnur: [0, .8], leder: [0, .5], licht: [0, .2], rot: [0, .2], haut: [0, .6], stahl: [1, .4], glas: [0, .08], stoff: [0, .72], stoffd: [0, .75], sockel: [0, .4] };
const FEST = { chrom: '#e3e6ea', gummi: '#1a171d', naht: '#e8d8b4', schnur: '#f4e9d2', leder: '#6b3a1e', licht: '#fff0c0', rot: '#d02020', haut: '#dba27c', stahl: '#565a63', glas: '#1b2c3d', sockel: '#3d1f10' };
function faerben(name, farben) {
  const { g, hell, w } = modell(name), f = werkstoffe.map(x => farben[x] ? new T.Color(farben[x]) : null), c = new Float32Array(w.length * 3), s = new Float32Array(w.length * 2);
  for (let i = 0; i < w.length; i++) { const q = f[w[i]], h = hell[i], z = GLANZ[werkstoffe[w[i]]] ?? [0, .4]; c[i * 3] = q.r * h; c[i * 3 + 1] = q.g * h; c[i * 3 + 2] = q.b * h; s[i * 2] = z[0]; s[i * 2 + 1] = z[1]; }
  const b = new T.BufferGeometry(); b.setIndex(g.index); b.setAttribute('position', g.attributes.position); b.setAttribute('normal', g.attributes.normal); b.setAttribute('color', new T.BufferAttribute(c, 3)); b.setAttribute('glanz', new T.BufferAttribute(s, 2)); b.boundingSphere = g.boundingSphere; return b;
}
/** Metall und Rauheit stecken in den Ecken, so reicht ein Material für Lack, Chrom, Leder und Gummi */
export function figurMat(o = {}) {
  const m = new T.MeshPhysicalMaterial({ vertexColors: true, roughness: 1, metalness: 1, clearcoat: .7, clearcoatRoughness: .1, ...o });
  m.onBeforeCompile = s => { s.vertexShader = 'attribute vec2 glanz; varying vec2 vGlanz;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvGlanz = glanz;');
    s.fragmentShader = 'varying vec2 vGlanz;\n' + s.fragmentShader.replace('#include <roughnessmap_fragment>', 'float roughnessFactor = roughness * vGlanz.y;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = metalness * vGlanz.x;').replace('#include <clearcoat_pars_fragment>', '#include <clearcoat_pars_fragment>').replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat *= smoothstep(.55, .4, vGlanz.y) * (1. - vGlanz.x);'); };
  m.customProgramCacheKey = () => 'wb-figur'; return m;
}
export const figurArt = n => n >= 10 ? 'jet' : n >= 5 ? 'panzer' : 'soldat';
const lager = new Map();
export function figurGeo(art, farbe, metall) {
  const k = art + farbe + metall; if (lager.has(k)) return lager.get(k);
  const c = new T.Color(farbe), mix = (z, a) => '#' + c.clone().lerp(new T.Color(z), a).getHexString();
  const g = faerben(art, { ...FEST, haupt: farbe, stoff: farbe, stoffd: mix('#120818', .45), dunkel: mix('#120818', .5), hell: mix('#ffffff', .6), metall }); lager.set(k, g); return g;
}

/* Würfel: runder Block mit echten Mulden. Zwei Werkstoffe: Block und Augen. */
export function wuerfelGeo() {
  const { g, hell } = modell('wuerfel'), ix = g.index.array, b = g.toNonIndexed(), p = b.attributes.position.array, n = Float32Array.from(b.attributes.normal.array, x => x / 127), c = new Float32Array(p.length); let max = 0; for (const x of p) max = Math.max(max, Math.abs(x));
  // Flache Seiten bekommen überall dieselbe Normale, sonst zieht das Licht Sterne um die Augen
  for (let i = 0; i < p.length; i += 3) { const koerper = i / 3 < teiler; for (let k = 0; k < 3; k++) { c[i + k] = koerper ? 1 : .55 + .45 * hell[ix[i / 3]]; if (koerper && Math.abs(p[i + k]) > max - .012) { n[i] = n[i + 1] = n[i + 2] = 0; n[i + k] = Math.sign(p[i + k]); } } }
  b.setAttribute('normal', new T.BufferAttribute(n, 3)); b.setAttribute('color', new T.BufferAttribute(c, 3)); b.addGroup(0, teiler, 0); b.addGroup(teiler, ix.length - teiler, 1); return b;
}
export function wuerfelMat(flaeche, punkt, leuchten, env) {
  return [flaeche, punkt].map((f, i) => new T.MeshPhysicalMaterial({ color: f, vertexColors: true, roughness: i ? .5 : .22, clearcoat: i ? 0 : 1, clearcoatRoughness: .06, envMap: env, envMapIntensity: i ? .3 : .75, userData: { f: new T.Color(f) }, ...(leuchten ? { emissive: f, emissiveIntensity: i ? .5 : .25 } : {}) }));
}
export const augeOben = a => new T.Quaternion().setFromUnitVectors({ 1: V(0, 1, 0), 6: V(0, -1, 0), 2: V(1, 0, 0), 5: V(-1, 0, 0), 3: V(0, 0, 1), 4: V(0, 0, -1) }[a], V(0, 1, 0));
