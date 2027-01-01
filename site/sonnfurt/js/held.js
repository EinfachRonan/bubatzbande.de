// Charakter mit wechselbarer Ausrüstung. Jedes Teil ist ein eigenes Netz am gemeinsamen Skelett.
import * as THREE from 'three';
import { Arm, GRIFFE, misch, meide } from './haltung.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const LEIB = ['kopf', 'rumpf', 'oberarme', 'arme', 'haende', 'beine', 'fuesse'];
export const GUSS = .3;   // Sekunden vom Ausholen bis der Schuss die Spitze verlässt
export const PLAETZE = ['waffe', 'schild', 'helm', 'ruestung', 'handschuhe', 'hose', 'schuhe'];
let basis; const teile = new Map(), bilder = new THREE.TextureLoader();
let PFAD = 'teile/';

export async function ladeBasis(pfad = 'teile/', koerper = true) {   // koerper false: nur Bewegungen, wenn alle Figuren leicht sind
  PFAD = pfad; const r = await fetch(PFAD + 'bewegung.json' + '?v=0.5'); if (!r.ok) throw new Error('bewegung.json ' + r.status);
  const j = await r.json(), l = new GLTFLoader(), clips = {};
  for (const k of ['UAL1_Standard', 'UAL2_Standard']) { const g = await l.parseAsync(Uint8Array.from(atob(j[k]), c => c.charCodeAt(0)).buffer, ''); for (const a of g.animations) { clips[a.name] = a; for (const t of a.tracks) if (t.name === 'pelvis.position') for (let i = 0; i < t.values.length; i += 3) { t.values[i + 1] -= .007; t.values[i + 2] += .03; } } }   // Figur ist etwas größer als die Vorlage der Bewegungen
  const inv = {}, geh = (n, M) => { const W = M.clone().multiply(new THREE.Matrix4().compose(new THREE.Vector3(...n.t), new THREE.Quaternion(...n.r), new THREE.Vector3(...n.s))); inv[n.n] = W.clone().invert(); n.k.forEach(c => geh(c, W)); }; geh(j.baum, new THREE.Matrix4());
  basis = { baum: j.baum, binde: Object.entries(inv), clips }; if (koerper) await Promise.all(LEIB.map(k => ladeTeil('leib_' + k))); return basis;
}
const blob = b => URL.createObjectURL(new Blob([Uint8Array.from(atob(b), c => c.charCodeAt(0))], { type: 'image/webp' }));
const bild = async (b64, farbe) => { const u = blob(b64), t = await bilder.loadAsync(u); URL.revokeObjectURL(u); t.flipY = false; t.anisotropy = 4; if (farbe) t.colorSpace = THREE.SRGBColorSpace; return t; };
export function ladeTeil(id) {   // lädt Netz und drei Bilder, jedes Teil nur einmal
  if (!teile.has(id)) teile.set(id, (async () => {
    const r = await fetch(`${PFAD}${id}.json` + '?v=0.5'); if (!r.ok) throw new Error(id + ' ' + r.status); const j = await r.json(), [map, normalMap, orm] = await Promise.all([bild(j.farbe, true), bild(j.relief), bild(j.stoff)]);
    const b = Uint8Array.from(atob(j.b), c => c.charCodeAt(0)).buffer, n = j.n, g = new THREE.BufferGeometry(); let o = 0;
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(b, 0, n * 3), 3)); o = n * 12;
    g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(b, o, n * 2), 2)); o += n * 8;
    g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(b, o, n * 3), 3, true)); o += n * 3;
    const namen = basis.binde.map(x => x[0]).concat('umhang_1', 'umhang_2', 'umhang_3'), um = j.knochen.map(k => namen.indexOf(k));
    g.setAttribute('skinIndex', new THREE.BufferAttribute(new Uint8Array(b, o, n * 4).map(i => um[i]), 4)); o += n * 4;
    g.setAttribute('skinWeight', new THREE.BufferAttribute(new Uint8Array(b, o, n * 4), 4, true)); o += n * 4; o += o % 2;
    g.setIndex(new THREE.BufferAttribute(new Uint16Array(b, o, j.i), 1));
    const m = new THREE.MeshStandardMaterial({ map, normalMap, roughnessMap: orm, metalnessMap: orm, metalness: 1, roughness: 1, side: j.zweiseitig ? THREE.DoubleSide : THREE.FrontSide });
    m.normalScale.set(1, 1);
    return { id, g, m, verdeckt: j.verdeckt || [], ohneHaar: j.ohneHaar };
  })());
  return teile.get(id);
}
function leuchten(m, u) {   // Rot im Material-Bild = glüht, dazu Randlicht, damit sich die Figur abhebt
  m.onBeforeCompile = s => { s.uniforms.uPuls = u.puls; s.uniforms.uBlitz = u.blitz; s.uniforms.uRand = u.rand;
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uPuls, uBlitz; uniform vec3 uRand;')
      .replace('#include <opaque_fragment>', `float glueh = texture2D(roughnessMap, vRoughnessMapUv).r; outgoingLight = mix(outgoingLight, diffuseColor.rgb * uPuls, glueh);
      float rl = pow(1. - saturate(dot(normalize(vViewPosition), normal)), 3.5); outgoingLight += uRand * rl * (1. - glueh); outgoingLight = mix(outgoingLight, vec3(1.6, 1.5, 1.35), uBlitz);\n#include <opaque_fragment>`); };
  m.customProgramCacheKey = () => 'held'; return m;
}
const X = new THREE.Vector3(1, 0, 0), HOCH = new THREE.Vector3(0, 1, 0), hv = new THREE.Vector3(), hq = new THREE.Quaternion();
const UNTEN = /^(root|pelvis|thigh|calf|foot|ball)/, halbe = new Map();
function halb(name, unten) { const k = name + unten; if (!halbe.has(k)) { const c = basis.clips[name]; if (!c) throw new Error('Bewegung fehlt: ' + name); halbe.set(k, new THREE.AnimationClip(k, c.duration, c.tracks.filter(t => UNTEN.test(t.name) === unten))); } return halbe.get(k); }

export class Held {
  constructor({ rand = '#5a6f9a', haut, haar = 'haar_kurz', bart, laenge, groesse = 1, wesen } = {}) {
    this.u = { puls: { value: 1.6 }, blitz: { value: 0 }, rand: { value: new THREE.Color(rand).multiplyScalar(.5) } }; this.zeit = 0; this.haltBei = [null, null]; this.haar = haar; this.haut = haut;
    this.wurzel = new THREE.Group(); this.modell = new THREE.Group(); this.modell.scale.setScalar(groesse); this.wurzel.add(this.modell); const K = {};
    const bau = n => { const b = new THREE.Bone(); b.name = n.n; b.position.fromArray(n.t); b.quaternion.fromArray(n.r); b.scale.fromArray(n.s); K[n.n] = b; n.k.forEach(c => b.add(bau(c))); return b; };
    this.modell.add(bau(basis.baum)); const inv = basis.binde.map(x => x[1].clone());
    // drei zusätzliche Knochen für Umhänge
    const w = i => new THREE.Matrix4().makeTranslation(0, 1.5 - i * .27, -(.15 + .03 * i)); let vor = K.spine_03, vw = new THREE.Matrix4().copy(inv[basis.binde.findIndex(x => x[0] === 'spine_03')]).invert(); this.umhang = [];
    for (let i = 0; i < 3; i++) { const b = new THREE.Bone(), n = 'umhang_' + (i + 1), ww = w(i); b.name = n; new THREE.Matrix4().copy(vw).invert().multiply(ww).decompose(b.position, b.quaternion, b.scale); vor.add(b); K[n] = b; inv.push(ww.clone().invert()); this.umhang.push({ k: b, ruhe: b.quaternion.clone(), achse: X.clone().applyQuaternion(new THREE.Quaternion().setFromRotationMatrix(vw).invert()) }); vor = b; vw = ww; }
    this.K = K; this.skelett = new THREE.Skeleton([...basis.binde.map(x => K[x[0]]), K.umhang_1, K.umhang_2, K.umhang_3], inv);
    const ruhe = Object.fromEntries(basis.binde.map(([n, i]) => [n, i.clone().invert()])); this.handInv = ruhe.hand_r.clone().invert(); this.hochSpine = new THREE.Vector3(0, 1, 0).applyQuaternion(new THREE.Quaternion().setFromRotationMatrix(ruhe.spine_02).invert());
    this.brustRuhe = new THREE.Quaternion().setFromRotationMatrix(ruhe.spine_03).invert();
    this.hochHals = new THREE.Vector3(0, 1, 0).applyQuaternion(new THREE.Quaternion().setFromRotationMatrix(ruhe.neck_01).invert());
    this.armR = new Arm(this, 'r', ruhe); this.armL = new Arm(this, 'l', ruhe);
    this.netze = {}; this.an = {}; this.mixer = new THREE.AnimationMixer(this.modell); this.lage = [null, null]; this.name = ['', '']; this.war = new THREE.Vector3(); this.heb = 0; this.oben = new THREE.Vector3(0, 1, 0).applyQuaternion(new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().copy(inv[basis.binde.findIndex(x => x[0] === 'spine_03')]))); 
    this.bereit = wesen ? this.netz('wesen', '../wesen/' + wesen) : Promise.all([...LEIB.map(k => this.netz('leib_' + k, 'leib_' + k)), haar && this.netz('haar', haar), bart && this.netz('bart', bart), laenge && this.netz('laenge', laenge)]).then(() => this.zeige());
  }
  async netz(platz, id) { const t = await ladeTeil(id); const alt = this.netze[platz]; if (alt) { this.modell.remove(alt); alt.material.dispose(); }
    const m = leuchten(t.m.clone(), this.u); if (this.haut && platz.startsWith('leib')) m.color.set(this.haut); const n = new THREE.SkinnedMesh(t.g, m); n.bind(this.skelett, new THREE.Matrix4()); n.castShadow = n.receiveShadow = true; n.frustumCulled = false; n.userData.teil = t; this.modell.add(n); return this.netze[platz] = n; }
  // Ein Teil an- oder (id = null) ausziehen. ton: Farbe zum Umfärben, z. B. für Varianten
  async ausruesten(platz, id, { ton } = {}) {
    this.an[platz] = id; if (!id) { const a = this.netze[platz]; if (a) { this.modell.remove(a); a.material.dispose(); delete this.netze[platz]; } return this.zeige(); }
    await ladeTeil(id); if (this.an[platz] !== id) return; const n = await this.netz(platz, id); if (ton) n.material.color.set(ton); this.zeige();
  }
  zeige() { const weg = new Set(PLAETZE.flatMap(p => this.netze[p]?.userData.teil.verdeckt || [])); if (weg.has('haar')) weg.add('laenge'); if (weg.has('leib_kopf')) weg.add('bart'); for (const [k, n] of Object.entries(this.netze)) n.visible = !weg.has(k); }
  get stab() { return this.hatStab || /^waffe_m/.test(this.an.waffe || ''); }
  // Zaubern mit der Waffe. Der Schuss verlässt die Spitze nach GUSS Sekunden (beim() wird dann aufgerufen), danach geht die Waffe zurück.
  zaubere(beim, tempo = 1) { this.guss = { t: 0, beim, tempo }; }
  // Lage der Waffe in der Welt: Klinge unten/oben bzw. Spitze des Stabs
  punkt(ziel, z) { return this.K.hand_r.localToWorld(ziel.set(-.785, 1.425, z).applyMatrix4(this.handInv)); }
  probe(platz, knochen) {   // einige Punkte der Waffe im Raum ihres Knochens, für die Prüfung gegen den Körper
    const n = this.netze[platz] || (platz === 'waffe' && this.eigeneLaenge ? this : null); if (!n || n.visible === false) return null; const L = this.lang, ud = n.userData || (this.eigenDaten ||= {}); if (ud.probe && ud.probeL === L) return ud.probe; ud.probeL = L; const p = n.geometry?.attributes.position, M = this.skelett.boneInverses[this.skelett.bones.indexOf(this.K[knochen])], aus = [];
    if (platz === 'waffe') for (let i = 0; i <= 9; i++) aus.push(new THREE.Vector3(-.785, 1.425, .14 + (this.lang - .14) * i / 9).applyMatrix4(M)); else { const s = Math.max(1, Math.floor(p.count / 40)); for (let i = 0; i < p.count; i += s) aus.push(new THREE.Vector3().fromBufferAttribute(p, i).applyMatrix4(M)); }
    return ud.probe = aus;
  }
  griffProbe() { return this.gp ||= [-.18, -.08, .02, .1].flatMap(z => [-.03, .03].map(y => new THREE.Vector3(-.785, 1.425 + y * (z > 0 ? 3 : 1), z).applyMatrix4(this.handInv))); }
  // eigeneLaenge: für selbst gebaute Waffen an hand_r, Abstand Faust bis Spitze in der Grundhaltung (z. B. .8), sonst null
  get lang() { if (!this.netze.waffe && this.eigeneLaenge) return this.eigeneLaenge; const g = this.netze.waffe?.geometry; if (!g) return .4; if (!g.boundingBox) g.computeBoundingBox(); return g.boundingBox.max.z; }
  klinge(a, b) { this.punkt(a, .16); this.punkt(b, this.lang); }
  spitze(ziel) { return this.punkt(ziel, this.lang - (this.an.waffe === 'waffe_m3' ? .1 : .04)); }
  fuehre(dt) {   // Arme so nachführen, dass nichts durch den Körper geht
    const n = this.name[0], G = GRIFFE, geht = /Jog|Sprint|Walk/.test(this.name[1]), frei = /Death|Roll|Hit_|Break|LayTo/.test(n); let r = null, l = null, hart = 11;
    if (!frei && (this.an.waffe || this.eigeneLaenge)) {
      if (this.stab) { const w = this.an.waffe === 'waffe_m1', st = w ? G.rutenSteh : geht ? G.stabLauf : G.stabSteh; r = st;
        if (this.guss) { const u = this.guss, h = w ? G.rutenHol : G.stabHol, z = w ? G.rutenStoss : G.stabStoss; u.t += dt * u.tempo; const t = u.t; r = t < .17 ? misch(st, h, t / .17) : t < GUSS ? misch(h, z, (t - .17) / (GUSS - .17)) : t < .5 ? z : misch(z, st, Math.min(1, (t - .5) / .3)); hart = 40; if (t >= GUSS && !u.los) { u.los = true; this.schuss = u.beim; } if (t > .8) this.guss = null; } }
      if (this.stab && this.hub > .001) { r = { ...r, p: r.p.clone() }; r.p.y += this.hub; }
      else if (!this.stab && /^(Idle|Jog|Sprint|Walk|Zombie|Shield_OneShot|Sword_Block)/.test(n)) { r = geht ? G.schwertLauf : G.schwertTief; if (geht) { const a = this.lage[1], p = a.time / a.getClip().duration * Math.PI * 2, s = Math.sin(p); r = { ...r, p: r.p.clone() }; r.p.z += s * .05; r.p.y += Math.abs(s) * .02; } }
    }
    if (!frei && (this.an.schild || this.hatSchild) && !/Shield|Block/.test(n)) l = /^(Idle|Jog|Sprint|Walk|Zombie)/.test(n) ? G.schildSeite : G.schildWehr;
    if (this.stab && this.guss) { const t = this.guss.t, d = t < .17 ? -.35 * t / .17 : t < GUSS ? -.35 + .75 * (t - .17) / (GUSS - .17) : .4 * Math.max(0, 1 - Math.max(0, t - .45) / .35); this.K.spine_02.quaternion.multiply(hq.setFromAxisAngle(this.hochSpine, d)); this.K.neck_01.quaternion.multiply(hq.setFromAxisAngle(this.hochHals, -d * .8)); }
 this.modell.updateWorldMatrix(true, false); this.K.root.updateMatrixWorld(true); this.armR.takt(r, dt, hart, this.guss ? 0 : .3); this.armL.takt(l, dt, 11, l === G.schildWehr ? .45 : .4);
    if (frei) return; const pw = this.probe('waffe', 'hand_r'), ps = this.probe('schild', 'lowerarm_l'); if (pw) { meide(this, this.K.hand_r, this.K.hand_r, pw, 1); meide(this, this.K.hand_r, this.K.upperarm_r, this.griffProbe(), 1, .05); } if (ps) meide(this, this.K.lowerarm_l, this.K.upperarm_l, ps, 1, .16, 8);
    if (this.stab) { const y = this.modell.worldToLocal(this.punkt(hv, this.netze.waffe?.geometry.boundingBox?.min.z ?? this.unten ?? -.2)).y; this.hub = Math.max(0, Math.min(.35, (this.hub || 0) + (y < .03 ? .03 - y : -dt * .12))); }
  }
  spiel(ebene, name, o = {}) {
    if (this.name[ebene] === name && !o.neu) { if (o.tempo && !o.einmal) this.lage[ebene].timeScale = o.tempo; return; }
    const clip = halb(name, !!ebene), alt = this.lage[ebene]; let a = this.mixer.clipAction(clip); if (a === alt) { a = this.mixer.clipAction(clip.clone()); }
    a.reset(); a.setLoop(o.einmal ? THREE.LoopOnce : THREE.LoopRepeat, Infinity); a.clampWhenFinished = !!o.einmal; a.time = o.von || 0; a.timeScale = o.tempo ?? 1; a.enabled = true; a.setEffectiveWeight(1); a.play();
    if (alt) a.crossFadeFrom(alt, o.blende ?? .18, false); this.lage[ebene] = a; this.name[ebene] = name; this.haltBei[ebene] = o.halt ?? null;
  }
  ganz(name, o) { this.spiel(0, name, o); this.spiel(1, name, o); }
  takt(dt) {
    this.zeit += dt; for (const i of [0, 1]) if (this.haltBei[i] != null && this.lage[i].time >= this.haltBei[i]) { this.lage[i].time = this.haltBei[i]; this.lage[i].timeScale = 0; } this.mixer.update(dt); this.fuehre(dt); if (this.schuss) { const f = this.schuss; this.schuss = null; this.wurzel.updateMatrixWorld(true); f(this.spitze(new THREE.Vector3())); } this.u.puls.value = 1.7 + Math.sin(this.zeit * 2.4) * .35; this.u.blitz.value = Math.max(0, this.u.blitz.value - dt * 7);
    if (dt > 0) { const v = this.tempo ?? Math.min(9, hv.subVectors(this.wurzel.position, this.war).length() / dt); this.war.copy(this.wurzel.position); this.heb += (v * .1 - this.heb) * Math.min(1, dt * 6);
      hv.set(0, 1, 0).applyQuaternion(this.K.spine_03.getWorldQuaternion(hq).multiply(this.brustRuhe).invert()); const neig = Math.atan2(-hv.z, Math.max(.2, hv.y));
      this.umhang.forEach((u, i) => { const w = (i ? .2 : .42) * this.heb - (i ? 0 : Math.max(-.3, Math.min(1.2, neig)) * .9) + .03 + Math.sin(this.zeit * (1.6 + this.heb * 7) - i * 1.1) * (.02 + this.heb * .09) * (1 + i * .5); u.k.quaternion.setFromAxisAngle(u.achse, w).multiply(u.ruhe); }); }
  }
}

// Gegner und Bewohner: ein einziges Netz am selben Skelett, gleiche Bewegungen und Methoden wie Held.
// Wer eine Waffe trägt, hat sie fest im Netz. lang = Abstand Faust bis Spitze.
export const WESEN = { knochling: { lang: .55, rand: '#5fa39a' }, waechter: { lang: .9, schild: true, rand: '#5fa39a' }, boss: { lang: 1.2, rand: '#5a4490' }, marta: { lang: .75, stab: true, unten: -.86, rand: '#8a7560' }, bram: { lang: .3, rand: '#8a7560' }, ylva: { lang: 0, rand: '#8a7560' } };
export const ladeWesen = art => ladeTeil('../wesen/' + art);
export class Wesen extends Held {
  constructor(art, o = {}) { const w = WESEN[art]; super({ rand: w.rand, ...o, wesen: art }); this.art = art; this.eigeneLaenge = w.lang || null; this.hatSchild = !!w.schild; this.hatStab = !!w.stab; this.unten = w.unten; o.ton && (this.bereit = this.bereit.then(n => { n.material.color.set(o.ton); return n; })); }
  async netz(platz, id) {   // u.glut: Farbe, in der die ganze Figur aufglüht (z. B. beim Ausholen)
    this.u.glut ||= { value: new THREE.Color(0) }; const n = await super.netz(platz, id), m = n.material, davor = m.onBeforeCompile, u = this.u;
    m.onBeforeCompile = s => { davor(s); s.uniforms.uGlut = u.glut; s.fragmentShader = s.fragmentShader.replace('uniform float uPuls', 'uniform vec3 uGlut; uniform float uPuls').replace('#include <opaque_fragment>', 'outgoingLight += uGlut * (.25 + pow(1. - saturate(dot(normalize(vViewPosition), normal)), 3.));\n#include <opaque_fragment>'); };
    m.customProgramCacheKey = () => 'wesen'; return n;
  }
}
