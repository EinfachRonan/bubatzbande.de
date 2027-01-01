// Leichte Figuren für viele Spieler: gleiche Methoden wie Held und Wesen, aber ein einziges Netz und zwei gemeinsame Bilder für alle.
// Vorher einmal ladeBasis() und ladeLeicht(renderer). Danach new LeichterHeld(...) statt new Held(...), new LeichtesWesen(...) statt new Wesen(...).
import * as THREE from 'three';
import { Held, Wesen } from './held.js';

const SEITE = 512, PLAETZE_MAX = 16, teile = new Map(), satz = new Map(), bilder = new THREE.ImageLoader();
let PFAD = 'leicht/', plan, R, farbe, stoff; const wartend = [];

export async function ladeLeicht(renderer, pfad = 'leicht/') {
  PFAD = pfad; R = renderer; const r = await fetch(PFAD + 'plan.json' + '?v=0.5'); if (!r.ok) throw new Error('plan.json ' + r.status); const j = await r.json(); plan = j.plan;
  const tafel = srgb => { const t = new THREE.DataArrayTexture(null, SEITE, SEITE, j.felder); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.source.dataReady = false; t.needsUpdate = true; R.initTexture(t); return t; };
  farbe = tafel(true); stoff = tafel(false);
}
const pixel = async b64 => { const u = URL.createObjectURL(new Blob([Uint8Array.from(atob(b64), c => c.charCodeAt(0))], { type: 'image/webp' })), i = await bilder.loadAsync(u); URL.revokeObjectURL(u); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0); return g.getImageData(0, 0, c.width, c.height); };
export function ladeLeichtesTeil(id) {
  if (!teile.has(id)) teile.set(id, (async () => {
    const r = await fetch(`${PFAD}${id}.json` + '?v=0.5'); if (!r.ok) throw new Error(id + ' ' + r.status); const j = await r.json(), b = Uint8Array.from(atob(j.b), c => c.charCodeAt(0)).buffer, n = j.n; let o = 0;
    const nimm = (T, l) => { const a = new T(b, o, l); o += a.byteLength; return a; }, p16 = nimm(Uint16Array, n * 3), uv = nimm(Uint16Array, n * 2), ix = j.i.map(l => nimm(Uint16Array, l)), no = nimm(Int8Array, n * 3), kn = nimm(Uint8Array, n * 4), ge = nimm(Uint8Array, n * 4), tief = nimm(Uint8Array, n);
    const p = new Float32Array(n * 3); for (let i = 0; i < p.length; i++) { const k = i % 3; p[i] = j.bb[0][k] + p16[i] / 65535 * (j.bb[1][k] - j.bb[0][k]); }
    const [f, re, st] = await Promise.all([pixel(j.farbe), pixel(j.relief), pixel(j.stoff)]), a = new Uint8Array(f.data.length), c = new Uint8Array(a.length);
    for (let i = 0; i < a.length; i += 4) { a[i] = f.data[i]; a[i + 1] = f.data[i + 1]; a[i + 2] = f.data[i + 2]; a[i + 3] = st.data[i]; c[i] = re.data[i]; c[i + 1] = re.data[i + 1]; c[i + 2] = st.data[i + 1]; c[i + 3] = st.data[i + 2]; }   // Glühen im Alpha, Rauheit und Metall neben dem Relief
    wartend.push({ id, b: f.width, a, c });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(j.probe ? new Float32Array(j.probe) : p, 3)); g.boundingBox = new THREE.Box3(new THREE.Vector3(...j.bb[0]), new THREE.Vector3(...j.bb[1]));   // für Griff, Klinge und Spitze; beim Schild dieselben Prüfpunkte wie im Original
    return { id, n, p, uv, ix, no, kn, ge, tief, namen: j.knochen, g, verdeckt: j.verdeckt };
  })().catch(e => { teile.delete(id); throw e; }));
  return teile.get(id);
}
function hochladen() {   // neue Bilder in die gemeinsamen Tafeln schreiben, verkleinerte Fassungen erst beim letzten rechnen
  if (!wartend.length) return; const alle = wartend.splice(0), wo = new THREE.Vector3();
  for (const [t, k] of [[farbe, 'a'], [stoff, 'c']]) { alle.forEach((w, i) => { const [feld, x, y] = plan[w.id], q = new THREE.DataTexture(w[k], w.b, w.b); q.colorSpace = t.colorSpace; q.needsUpdate = true; t.generateMipmaps = i === alle.length - 1; R.copyTextureToTexture(q, t, null, wo.set(x * SEITE, y * SEITE, feld)); q.dispose(); }); t.generateMipmaps = true; }
}
function verbinde(l, knochen) {   // sichtbare Teile zu einem Netz mit drei Stufen; gleiche Ausrüstung wird geteilt
  const key = l.map(([, t]) => t.id).join(); let s = satz.get(key); if (s) { s.zahl++; return s; }
  const n = l.reduce((a, [, t]) => a + t.n, 0), P = new Float32Array(n * 3), U = new Uint16Array(n * 2), N = new Int8Array(n * 3), J = new Uint8Array(n * 4), W = new Uint8Array(n * 4), T = new Uint8Array(n * 4), ix = [0, 1, 2].map(i => new (n > 65535 ? Uint32Array : Uint16Array)(l.reduce((a, [, t]) => a + t.ix[i].length, 0))), io = [0, 0, 0]; let o = 0;
  l.forEach(([, t], nr) => { const [feld, x, y, g] = plan[t.id], um = t.namen.map(k => knochen.indexOf(k)), tiefer = t.id === 'leib_arme' && key.includes('ruestung_m') ? 60 : 0; P.set(t.p, o * 3);
    N.set(t.no, o * 3); W.set(t.ge, o * 4);
    for (let i = 0; i < t.n; i++) { U[(o + i) * 2] = x * 65535 + t.uv[i * 2] * g; U[(o + i) * 2 + 1] = y * 65535 + t.uv[i * 2 + 1] * g; T[(o + i) * 4] = feld; T[(o + i) * 4 + 1] = nr; T[(o + i) * 4 + 2] = tiefer || t.tief[i]; } for (let i = 0; i < t.n * 4; i++) J[o * 4 + i] = um[t.kn[i]];
    t.ix.forEach((a, q) => { for (let i = 0; i < a.length; i++) ix[q][io[q] + i] = a[i] + o; io[q] += a.length; }); o += t.n; });
  const at = { position: new THREE.BufferAttribute(P, 3), uv: new THREE.BufferAttribute(U, 2, true), normal: new THREE.BufferAttribute(N, 3, true), skinIndex: new THREE.BufferAttribute(J, 4), skinWeight: new THREE.BufferAttribute(W, 4, true), teil: new THREE.BufferAttribute(T, 4) };
  s = { key, zahl: 1, g: ix.map(a => { const g = new THREE.BufferGeometry(); for (const k in at) g.setAttribute(k, at[k]); g.setIndex(new THREE.BufferAttribute(a, 1)); return g; }) }; satz.set(key, s); return s;
}
const ruhe = [];   // zuletzt abgelegte Netze kurz behalten, z. B. wenn der Schild fliegt und gleich zurückkommt
function gibFrei(s) { if (!s || --s.zahl) return; ruhe.push(s); while (ruhe.length > 6) { const a = ruhe.shift(); if (!a.zahl && satz.get(a.key) === a) { satz.delete(a.key); a.g.forEach(g => g.dispose()); } } }
const weiss = new THREE.Color('#fff'), keinTuch = new THREE.Vector4(0, 0, 0, 0);
// Blauer Stoff im Bild bekommt die Stofffarbe des Gegenstands (tuch: Farbe und Stärke), das Metall nur die Tönung
const TUCH = `{ vec3 c = bF.rgb; float mx = max(c.r, max(c.g, c.b)) + .001, blau = smoothstep(.35, .6, (c.b - c.r) / mx) * vTuch.a; diffuseColor.rgb = mix(diffuseColor.rgb, vTuch.rgb * dot(c, vec3(.3, .59, .11)) / .045, blau); }`;
function material(u) {
  const m = new THREE.MeshStandardMaterial();
  m.onBeforeCompile = s => { Object.assign(s.uniforms, { uPuls: u.puls, uBlitz: u.blitz, uRand: u.rand, uGlut: u.glut, uTon: u.ton, uTuch: u.tuch, uFarbe: { value: farbe }, uStoff: { value: stoff } });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec3 teil; uniform vec3 uTon[${PLAETZE_MAX}]; uniform vec4 uTuch[${PLAETZE_MAX}]; flat varying vec4 vTuch; varying vec2 vBild; flat varying float vFeld; flat varying vec3 vTon;`).replace('#include <uv_vertex>', '#include <uv_vertex>\nvBild = uv; vFeld = teil.x; vTon = uTon[int(teil.y + .5)]; vTuch = uTuch[int(teil.y + .5)];')
      .replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 q = projectionMatrix * vec4(mvPosition.xy, mvPosition.z - teil.z * .001, 1.); gl_Position.z = q.z / q.w * gl_Position.w; }');   // teil.z: untere Schicht, in mm nach hinten
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uPuls, uBlitz; uniform vec3 uRand, uGlut; uniform sampler2DArray uFarbe, uStoff; varying vec2 vBild; flat varying float vFeld; flat varying vec3 vTon; flat varying vec4 vTuch;')
      .replace('#include <map_fragment>', 'vec4 bF = texture(uFarbe, vec3(vBild, vFeld)), bS = texture(uStoff, vec3(vBild, vFeld)); diffuseColor.rgb *= bF.rgb * vTon; float glueh = bF.a;' + TUCH)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = bS.z;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = bS.w;')
      .replace('#include <normal_fragment_maps>', `{ vec2 xy = bS.xy * 2. - 1.; vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 s0 = dFdx(vBild), s1 = dFdy(vBild); vec3 n1 = cross(q1, normal), n0 = cross(normal, q0), T = n1 * s0.x + n0 * s1.x, B = n1 * s0.y + n0 * s1.y; float d = max(dot(T, T), dot(B, B)), k = d == 0. ? 0. : inversesqrt(d) * faceDirection;
      normal = normalize(T * k * xy.x + B * k * xy.y + normal * sqrt(max(0., 1. - dot(xy, xy)))); }`)
      .replace('#include <opaque_fragment>', `outgoingLight = mix(outgoingLight, diffuseColor.rgb * uPuls, glueh); float rl = pow(1. - saturate(dot(normalize(vViewPosition), normal)), 3.5); outgoingLight += uRand * rl * (1. - glueh) + uGlut * (.25 + rl); outgoingLight = mix(outgoingLight, vec3(1.6, 1.5, 1.35), uBlitz);\n#include <opaque_fragment>`); };
  m.customProgramCacheKey = () => 'leicht'; return m;
}
const leicht = Basis => class extends Basis {
  async netz(platz, id) {   // nur merken, gezeichnet wird das gemeinsame Netz aus baue()
    const t = await ladeLeichtesTeil(id.replace('../wesen/', '')), n = this.netze[platz] = { visible: true, geometry: t.g, userData: { teil: t }, material: { color: new THREE.Color(this.haut && platz.startsWith('leib') ? this.haut : '#fff'), dispose() { } } }; return n;
  }
  baue() {
    const l = Object.entries(this.netze).filter(([, n]) => n.visible).map(([p, n]) => [p, n.userData.teil]); if (!l.length) return; const key = l.map(([, t]) => t.id).join();
    if (key !== this.satz?.key) { const alt = this.satz; this.satz = verbinde(l, this.skelett.bones.map(b => b.name)); gibFrei(alt); if (!this.haut3d) { this.u.glut ||= { value: new THREE.Color(0) }; this.u.ton = { value: Array(PLAETZE_MAX).fill(weiss) }; this.u.tuch = { value: Array(PLAETZE_MAX).fill(keinTuch) }; const n = this.haut3d = new THREE.SkinnedMesh(this.satz.g[0], material(this.u)); if (this.umwelt) { n.material.envMap = this.umwelt; n.material.envMapIntensity = 1.4; } n.bind(this.skelett, new THREE.Matrix4()); n.frustumCulled = false; n.receiveShadow = true; this.modell.add(n); } this.setzeStufe(this.stufe || 1); }
    l.forEach(([p], i) => { const m = this.netze[p].material; this.u.ton.value[i] = m.color; this.u.tuch.value[i] = m.tuch || keinTuch; });
  }
  setzeStufe(s) { this.stufe = s; const n = this.haut3d; if (n) { n.geometry = this.satz.g[s - 1]; n.castShadow = s < 3; } }
  // Stufe nach Größe auf dem Bildschirm, wenn keine Schar die Figur führt. hoehe: Bildhöhe in echten Pixeln
  waehleStufe(kamera, hoehe, ab = [230, 105]) { const px = 1.85 * this.modell.scale.x * hoehe * kamera.projectionMatrix.elements[5] / 2 / Math.max(.1, kamera.position.distanceTo(this.wurzel.position)), s = this.stufe || 1, h = q => s <= q ? .88 : 1.12, z = px > ab[0] * h(1) ? 1 : px > ab[1] * h(2) ? 2 : 3; if (z !== s) this.setzeStufe(z); }
  // Ein angelegtes Teil als eigenes Netz ohne Skelett, z. B. der fliegende Schild
  einzeln(platz) {
    const n = this.netze[platz], t = n.userData.teil, [feld, x, y, g] = plan[t.id], q = new THREE.BufferGeometry(), uv = new Float32Array(t.n * 2), te = new Uint8Array(t.n * 2); for (let i = 0; i < t.n; i++) { uv[i * 2] = x + t.uv[i * 2] / 65535 * g; uv[i * 2 + 1] = y + t.uv[i * 2 + 1] / 65535 * g; te[i * 2] = feld; }
    q.setAttribute('position', new THREE.BufferAttribute(t.p.slice(), 3)); q.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); q.setAttribute('normal', new THREE.BufferAttribute(Float32Array.from(t.no, a => a / 127), 3)); q.setAttribute('teil', new THREE.BufferAttribute(te, 2)); q.setIndex(new THREE.BufferAttribute(t.ix[0], 1));
    const m = material({ ...this.u, ton: { value: Array(PLAETZE_MAX).fill(n.material.color) }, tuch: { value: Array(PLAETZE_MAX).fill(n.material.tuch || keinTuch) } }); if (this.umwelt) { m.envMap = this.umwelt; m.envMapIntensity = 1.4; } return new THREE.Mesh(q, m);
  }
  takt(dt) { hochladen(); super.takt(dt); this.baue(); }
  weg() { this.wurzel.removeFromParent(); gibFrei(this.satz); this.satz = null; this.haut3d?.material.dispose(); this.skelett.dispose(); this.mixer.stopAllAction(); }
};
export class LeichterHeld extends leicht(Held) { }
export class LeichtesWesen extends leicht(Wesen) { }

// Verteilt die Stufen nach Größe auf dem Bildschirm und bewegt ferne Figuren seltener. Einmal je Bild takt() statt h.takt() für jede Figur.
export class Schar {
  constructor({ nah = 5, mittel = 12, ab = [230, 105] } = {}) { Object.assign(this, { nah, mittel, ab, l: new Set(), nr: 0 }); this.f = new THREE.Frustum(); this.m = new THREE.Matrix4(); this.k = new THREE.Sphere(); }
  dazu(h) { h.saal = this.nr++; h.rest = 0; this.l.add(h); } raus(h) { this.l.delete(h); }
  takt(dt, kamera, hoehe) {   // hoehe: Bildhöhe in echten Pixeln
    this.b = (this.b || 0) + 1; kamera.updateMatrixWorld(); this.f.setFromProjectionMatrix(this.m.multiplyMatrices(kamera.projectionMatrix, kamera.matrixWorldInverse), kamera.coordinateSystem); const f = hoehe * kamera.projectionMatrix.elements[5] / 2, sicht = [];
    for (const h of this.l) { const g = 1.85 * h.modell.scale.x; this.k.center.copy(h.wurzel.position); this.k.center.y += g * .5; this.k.radius = g * .85; h.imBild = this.f.intersectsSphere(this.k); h.px = g * f / Math.max(.1, this.k.center.distanceTo(kamera.position)); if (h.imBild) sicht.push(h); }
    sicht.sort((a, b) => b.px - a.px).forEach((h, i) => { const s = h.stufe || 1, halt = q => s <= q ? .88 : 1.12; let z = h.px > this.ab[0] * halt(1) ? 1 : h.px > this.ab[1] * halt(2) ? 2 : 3; if (z === 1 && i >= this.nah + (s === 1)) z = 2; if (z === 2 && i >= this.nah + this.mittel + (s === 2)) z = 3; if (z !== s) h.setzeStufe(z); });
    for (const h of this.l) { h.rest += dt; if (h.haut3d) h.haut3d.visible = h.imBild; const alle = !h.imBild ? 12 : h.guss ? 1 : h.stufe || 1; if ((this.b + h.saal) % alle && h.haut3d) continue; h.takt(Math.min(.25, h.rest)); h.rest = 0; }
  }
}
