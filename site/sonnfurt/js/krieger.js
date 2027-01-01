// Verbindet die neuen Figuren (held.js) mit dem Spiel: gleiche Schnittstelle wie Figur und Ausstattung vorher.
import * as THREE from 'three';
import { Held, ladeBasis } from './held.js';
import { LeichterHeld, ladeLeicht, ladeLeichtesTeil } from './leicht.js';
import { FORMEN } from './gegenstaende.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const PLAETZE = ['waffe', 'schild', 'helm', 'ruestung', 'handschuhe', 'hose', 'schuhe'], MASS = 1.25;
// Je Platz: ab welcher Gegenstandsstufe das Eisen-Modell (k2) kommt. Davor Leder, Holz und Stoff (k1).
const AB = { waffe: 2, schild: 4, helm: 3, ruestung: 4, handschuhe: 5, hose: 4, schuhe: 5 };
const weiss = new THREE.Color('#fff');
export function modellVon(f) {   // Gegenstand -> { id, ton }
  if (f === 'sonne') return { id: 'waffe_k3' };
  const F = FORMEN[f]; if (!F?.stufe || !(F.slot in AB)) return null; const eisen = F.stufe >= AB[F.slot], hart = F.slot === 'waffe' || F.slot === 'schild', c = new THREE.Color(F.farben[eisen || hart ? 0 : 2]);
  const m = Math.max(c.r, c.g, c.b), hell = eisen ? .5 + .75 * (.3 * c.r + .59 * c.g + .11 * c.b) ** .5 : 1; c.multiplyScalar(1 / m).lerp(weiss, eisen ? .1 : .3).multiplyScalar(hell);
  return { id: EIGEN[F.bild] ? 'waffe_' + F.bild : `${F.slot}_k${eisen ? 2 : 1}`, ton: c, tuch: eisen ? F.farben[2] : null };
}
const GRUND = { schild: 'schild_k1', hose: 'hose_k1', ruestung: 'ruestung_k1', schuhe: 'schuhe_k1' };   // schlichte Kleidung ohne Gegenstand, ohne Schild kann man nicht blocken
const EIGEN = { saebel: 1, axt: 1, kolben: 1 };   // Waffen mit eigenem Modell: teile/waffe_<Name>
// Aufsätze für den Eisenhelm: Hörner und Federbusch
const AUFSATZ = { helm_04: ['horn', '#cbb68c'], helm_08: ['horn', '#6b5a48'], helm_09: ['feder', '#2f7a5c'], helm_10: ['feder', '#2456b8'] };
function rohr(punkte, dick, flach = 1) {   // rundes Rohr mit wechselnder Dicke
  const k = new THREE.CatmullRomCurve3(punkte.map(p => new THREE.Vector3(...p))), g = new THREE.TubeGeometry(k, 22, 1, 12), p = g.attributes.position, v = new THREE.Vector3(), m = new THREE.Vector3(); for (let i = 0; i <= 22; i++) { k.getPointAt(i / 22, m); for (let j = 0; j <= 12; j++) { const q = i * 13 + j; v.fromBufferAttribute(p, q).sub(m).multiplyScalar(dick(i / 22)); v.x *= flach; p.setXYZ(q, m.x + v.x, m.y + v.y, m.z + v.z); } } g.computeVertexNormals(); return g;
}
function aufsatz(art) {
  if (art === 'feder') return rohr([[0, 1.845, .03], [0, 1.95, .0], [0, 1.985, -.09], [0, 1.93, -.19], [0, 1.8, -.25]], t => .012 + .042 * Math.sin(Math.min(1, t * 1.25) * Math.PI * .5) * (1 - t ** 5), .6);
  const h = s => rohr([[s * .1, 1.775, 0], [s * .165, 1.785, .005], [s * .215, 1.84, .015], [s * .225, 1.92, .03], [s * .2, 1.985, .05]], t => .031 * (1 - t) ** .75 + .002); return mergeGeometries([h(1), h(-1)]);
}
let umwelt; export const spiegelung = () => umwelt;
export function umgebung(r) {   // Spiegelung fürs Metall, nur für die Figur, die Welt bleibt wie sie ist
  const e = new THREE.Scene(), k = new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 p; void main(){ p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
    fragmentShader: `varying vec3 p; float fl(vec3 d, vec3 m, float r){ return smoothstep(cos(r), cos(r*.55), dot(d, normalize(m))); }
    void main(){ vec3 d = normalize(p); vec3 c = mix(vec3(.10,.08,.07), vec3(.20,.24,.32), smoothstep(-.25,.5,d.y)); c = mix(c, vec3(.03), smoothstep(.12,.0,abs(d.y+.02))*.6);
    c += vec3(5.,4.3,3.3)*fl(d, vec3(.7,.75,.6), .5); c += vec3(1.6,2.1,3.)*fl(d, vec3(-.9,.35,-.6), .55); c += vec3(1.1,1.1,1.2)*fl(d, vec3(-.8,.3,.9), .4); c += vec3(.9)*fl(d, vec3(0.,1.,0.), .5); gl_FragColor = vec4(c,1.); }` }));
  e.add(k); const g = new THREE.PMREMGenerator(r); umwelt = g.fromScene(e, .02).texture; g.dispose(); k.geometry.dispose(); k.material.dispose();
}
export async function ladeKrieger(r, an) { umgebung(r); await Promise.all([ladeBasis('teile/', false), ladeLeicht(r)]); await Promise.all(['waffe_k1', ...PLAETZE.map(s => an[s] ? modellVon(an[s].f) : GRUND[s] && { id: GRUND[s] }).filter(Boolean).map(m => m.id)].map(ladeLeichtesTeil)); }

// Blauer Stoff im Bild bekommt die Stofffarbe des Gegenstands, das Metall nur die Tönung
const TUCH = `{ vec3 c = diffuseColor.rgb / max(diffuse, vec3(.01)); float mx = max(c.r, max(c.g, c.b)) + .001, blau = smoothstep(.35, .6, (c.b - c.r) / mx) * uTuch.a; diffuseColor.rgb = mix(diffuseColor.rgb, uTuch.rgb * dot(c, vec3(.3, .59, .11)) / .045, blau); }`;
// Teil schon beim Aufheben laden, damit es beim Anlegen sofort da ist
export const vorladen = g => { const m = modellVon(g.f); if (m) ladeLeichtesTeil(m.id).catch(() => {}); };
const krieger = Basis => class extends Basis {
  constructor() {
    super({ haar: 'haar_kurz', rand: '#e8c890' }); this.umwelt = umwelt; this.modell.scale.setScalar(MASS); this.hand = this.K.hand_r; this.ohneSchild = false; this.k0 = new THREE.Vector3(); this.k1 = new THREE.Vector3(0, .8, 0);
    this.u.glut = { value: new THREE.Color(0) }; this.handInv = this.skelett.boneInverses[this.skelett.bones.indexOf(this.hand)]; this.zeichen = {}; this.eigen = {};
  }
  async netz(platz, id) {
    const n = await super.netz(platz, id); if (n && platz === 'waffe') { // Griff und Spitze der Klinge, umgerechnet auf die Hand
      if (!n.geometry.boundingBox) n.geometry.computeBoundingBox(); const b = n.geometry.boundingBox, x = (b.min.x + b.max.x) / 2, y = (b.min.y + b.max.y) / 2; this.k0.set(x, y, .05).applyMatrix4(this.handInv); this.k1.set(x, y, b.max.z).applyMatrix4(this.handInv); }
    return n;
  }
  zeige() { super.zeige(); if (this.netze.schild) this.netze.schild.visible = !this.ohneSchild; }
  spiel(ebene, name, o = {}) { super.spiel(ebene, name, { blende: .14, ...o }); }
  klinge(a, b) { this.hand.localToWorld(a.copy(this.k0)); this.hand.localToWorld(b.copy(this.k1)); }
  bau(s, f) {   // Hörner oder Federbusch an den Kopf hängen
    if (s !== 'helm') return; const alt = this.eigen.helm, auf = AUFSATZ[f]; if (alt) { alt.parent.remove(alt); alt.geometry.dispose(); alt.material.dispose(); delete this.eigen.helm; } if (!auf) return;
    const b = this.K.Head, u = this.u, mat = new THREE.MeshStandardMaterial({ color: auf[1], roughness: .6, envMap: umwelt, envMapIntensity: 1.4, side: THREE.DoubleSide }), n = new THREE.Mesh(aufsatz(auf[0]), mat);
    mat.onBeforeCompile = q => { q.uniforms.uGlut = u.glut; q.uniforms.uBlitz = u.blitz; q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uGlut; uniform float uBlitz;').replace('#include <opaque_fragment>', 'outgoingLight = mix(outgoingLight + uGlut * .5, vec3(1.6, 1.5, 1.35), uBlitz);\n#include <opaque_fragment>'); }; mat.customProgramCacheKey = () => 'eigen';
    n.matrixAutoUpdate = false; n.matrix.copy(this.skelett.boneInverses[this.skelett.bones.indexOf(b)]); n.castShadow = true; n.frustumCulled = false; b.add(n); this.eigen.helm = n;
  }
  kleide(an, ohneSchild = false) {   // an = stand.an; lädt nur, was sich geändert hat
    if (ohneSchild !== this.ohneSchild) { this.ohneSchild = ohneSchild; this.zeige(); }
    const l = []; for (const s of PLAETZE) { const f = an[s]?.f || ''; if ((this.zeichen[s] ?? null) === f) continue; this.zeichen[s] = f; this.bau(s, f); const m = f ? modellVon(f) : GRUND[s] && { id: GRUND[s] }; l.push(this.ausruesten(s, m ? m.id : null, m || {}).then(() => { const n = this.netze[s]; if (n && m?.tuch && this.zeichen[s] === f) { const c = new THREE.Color(m.tuch); (n.material.tuch ||= new THREE.Vector4()).set(c.r, c.g, c.b, 1); } })); }
    return l.length ? Promise.all(l) : null;
  }
};
// Im Spiel: leichte Fassung, ein Netz für die ganze Figur
export class Krieger extends krieger(LeichterHeld) { }
// Für die große Ansicht im Inventar: nur das gezeigte Teil, dafür in voller Auflösung
export class Schaustueck extends krieger(Held) {
  async netz(platz, id) {
    if (platz !== this.nur) return null; const n = await super.netz(platz, id), m = n.material, davor = m.onBeforeCompile, u = this.u; m.tuch = new THREE.Vector4(0, 0, 0, 0); m.envMap = umwelt; m.envMapIntensity = 1.4;
    m.onBeforeCompile = s => { davor(s); s.uniforms.uGlut = u.glut; s.uniforms.uTuch = { value: m.tuch }; s.fragmentShader = s.fragmentShader.replace('uniform float uPuls', 'uniform vec3 uGlut; uniform vec4 uTuch; uniform float uPuls').replace('#include <map_fragment>', '#include <map_fragment>\n' + TUCH).replace('outgoingLight += uRand', 'outgoingLight += uGlut * (.25 + rl); outgoingLight += uRand'); }; m.customProgramCacheKey = () => 'krieger'; return n;
  }
  kleide(an) { this.nur = Object.keys(an)[0]; return super.kleide(an); }
}
export function fliegenderSchild(h) {   // Schild ohne Skelett, Mitte im Ursprung, Vorderseite nach +Z
  const n = h.einzeln('schild'); n.geometry.rotateX(Math.PI / 2); n.geometry.center(); n.geometry.scale(1.2, 1.2, 1.2); return n;
}
