import * as THREE from 'three';
import { Raum, TAKT, KRIEGER, NEUER_STAND, epBis } from './sim.js';
import { tageslicht } from './licht.js';
import { ladeWelt, baueKarte, sichtloch, scheinBild, BLICK } from './welt.js';
import { starteGeschichte } from './geschichte.js';
import { Figur, ladeFiguren, ladeGegner } from './wesen.js';
import { ton, tonAn, tonStart } from './ton.js';
import { SKILLS, SELTEN, punkteFrei } from './gegenstaende.js';
import { Krieger, ladeKrieger, vorladen, fliegenderSchild } from './krieger.js';
import { baueTasche, emblem } from './tasche.js';
import { Vorschau } from './vorschau.js';
import { ATLAS } from './symbole.js';

const $ = i => document.getElementById(i), body = document.body;
const klemme = (v, a, b) => Math.max(a, Math.min(b, v)), misch = (a, b, t) => a + (b - a) * t;
const wmisch = (a, b, t) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * t;
const wenigBewegung = matchMedia('(prefers-reduced-motion: reduce)').matches;
const HEISS = window.claude?.hot;   // merkt sich den Spielstand, wenn eine neue Version geladen wird

/* ---------- Bühne ---------- */
let R;
try { R = new THREE.WebGLRenderer({ canvas: $('bild'), antialias: true, powerPreference: 'high-performance' }); }
catch { $('ladetext').textContent = 'Dein Browser zeigt hier kein 3D (WebGL ist aus).'; throw new Error('kein WebGL'); }
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.1;
const S = new THREE.Scene(); S.fog = new THREE.Fog('#a9c0bd', 32, 92);
const K = new THREE.PerspectiveCamera(40, 1, .5, 400);
const himmel = new THREE.HemisphereLight('#b6cdf2', '#6b5f48', 1.7); S.add(himmel); S.background = new THREE.Color('#a9c0bd');
const sonne = new THREE.DirectionalLight('#ffd79c', 3.0); sonne.castShadow = true; sonne.shadow.mapSize.set(1024, 1024);
Object.assign(sonne.shadow.camera, { left: -15, right: 15, top: 15, bottom: -15, near: 1, far: 60 }); sonne.shadow.bias = -.0012; sonne.shadow.normalBias = .04; S.add(sonne, sonne.target);
tageslicht(R, S);
const SONNE = new THREE.Vector3(-13, 21, -7);

const SCHARF = Math.min(devicePixelRatio || 1, 2); let schaerfe = Math.min(SCHARF, 1.5), deckel = SCHARF, B = 1, H = 1;
function groesse() { B = innerWidth; H = innerHeight; R.setPixelRatio(schaerfe); R.setSize(B, H, false); K.aspect = B / H; K.fov = B > H ? 36 : 50; K.updateProjectionMatrix(); sichtloch.uSeite.value = K.aspect; }
addEventListener('resize', groesse); groesse();

/* ---------- Spielzustand ---------- */
const ICH = 'ich', DUMMY = { id: '', zustand: 'schlaf', x: 1e4, z: 1e4, t: 0, leben: 1, maxLeben: 1 };
let stand = NEUER_STAND(), karten, raum, vorschau, ich = { x: 0, z: 0, vx: 0, vz: 0, blick: 0, zustand: 'frei', t: 0 }, feind = DUMMY, ort = 'dorf', G, T = { offen: false };
let spielt = false, zoom = 1, hitstop = 0, wackel = 0, zeit = 0, puffer = 0, welt, held;
const vorher = new Map(); const merke = () => { for (const w of [ich, ...raum.gegner.values()]) { let v = vorher.get(w.id); if (!v) vorher.set(w.id, v = {}); v.x = w.x; v.z = w.z; v.blick = w.blick; } };

/* ---------- Effekte ---------- */
const scheinT = scheinBild();
const MAX = 260, fg = new THREE.BufferGeometry(), fp = new Float32Array(MAX * 3).fill(-99), fc = new Float32Array(MAX * 3), funken = [];
fg.setAttribute('position', new THREE.BufferAttribute(fp, 3)); fg.setAttribute('color', new THREE.BufferAttribute(fc, 3));
const fm = new THREE.Points(fg, new THREE.PointsMaterial({ size: .42, map: scheinT, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); fm.frustumCulled = false; S.add(fm);
let fi = 0; const tf = new THREE.Color();
function spruehe(x, y, z, n, farbe, kraft = 6, a = null, hoch = 1) {
  for (let i = 0; i < n; i++) { const w = a == null ? Math.random() * 6.28 : a + (Math.random() - .5) * 1.7, v = kraft * (.35 + Math.random() * .8);
    funken[fi] = { x, y, z, vx: Math.sin(w) * v, vy: (Math.random() * .9 + .1) * kraft * .6 * hoch, vz: Math.cos(w) * v, t: 0, d: .3 + Math.random() * .4, f: tf.set(farbe).clone() }; fi = (fi + 1) % MAX; }
}
function funkenTakt(dt) {
  for (let i = 0; i < MAX; i++) { const f = funken[i]; if (!f) continue; f.t += dt; if (f.t > f.d) { funken[i] = null; fp[i * 3 + 1] = -99; continue; }
    f.vy -= 14 * dt; f.x += f.vx * dt; f.y = Math.max(.08, f.y + f.vy * dt); f.z += f.vz * dt; f.vx *= .95; f.vz *= .95; const k = 1 - f.t / f.d; fp.set([f.x, f.y, f.z], i * 3); fc.set([f.f.r * k * 2, f.f.g * k * 2, f.f.b * k * 2], i * 3); }
  fg.attributes.position.needsUpdate = fg.attributes.color.needsUpdate = true;
}
// Ringe und Staubwolken
const ringG = new THREE.RingGeometry(.78, 1, 48); ringG.rotateX(-Math.PI / 2);
const ringe = Array.from({ length: 6 }, () => { const m = new THREE.Mesh(ringG, new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); m.visible = false; m.t = 9; S.add(m); return m; }); let ri = 0;
function ring(x, z, r, farbe, dauer = .4, y = .08) { const m = ringe[ri++ % 6]; m.position.set(x, y, z); m.material.color.set(farbe); m.r = r; m.t = 0; m.d = dauer; m.visible = true; }
const staubG = new THREE.IcosahedronGeometry(.3, 1), staub = Array.from({ length: 18 }, () => { const m = new THREE.Mesh(staubG, new THREE.MeshLambertMaterial({ color: '#d8c39a', transparent: true })); m.visible = false; m.t = 9; m.v = new THREE.Vector3(); S.add(m); return m; }); let si = 0;
function wolke(x, z, n, v = 2) { for (let i = 0; i < n; i++) { const m = staub[si++ % 18], a = i / n * 6.28 + Math.random(); m.position.set(x, .2, z); m.v.set(Math.sin(a) * v, .8 + Math.random(), Math.cos(a) * v); m.t = 0; m.visible = true; } }
// Schwertspur
const LEN = 34; class Spur {
  constructor(farbe) { this.p = []; this.g = new THREE.BufferGeometry(); this.a = new Float32Array(LEN * 6); this.c = new Float32Array(LEN * 6); this.g.setAttribute('position', new THREE.BufferAttribute(this.a, 3)); this.g.setAttribute('color', new THREE.BufferAttribute(this.c, 3));
    const ix = []; for (let i = 0; i < LEN - 1; i++) { const q = i * 2; ix.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } this.g.setIndex(ix); this.f = new THREE.Color(farbe); this.m = new THREE.Mesh(this.g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })); this.m.frustumCulled = false; S.add(this.m); }
  takt(fig, an, farbe) { const a = new THREE.Vector3(), b = new THREE.Vector3(); fig.klinge(a, b); if (farbe) this.f.set(farbe); this.p.unshift([a, b, an ? 1 : 0]); this.p.length = Math.min(this.p.length, LEN);
    for (let i = 0; i < LEN; i++) { const q = this.p[Math.min(i, this.p.length - 1)], k = q[2] * (1 - i / (LEN - 1)) ** 1.6 * .42; q[0].toArray(this.a, i * 6); q[1].toArray(this.a, i * 6 + 3); this.c.set([this.f.r * k * .25, this.f.g * k * .25, this.f.b * k * .25, this.f.r * k, this.f.g * k, this.f.b * k], i * 6); }
    this.g.attributes.position.needsUpdate = this.g.attributes.color.needsUpdate = true; }
} let spur;
// Warnflächen des Gegners: gelb = blocken, rot = ausweichen
const warnMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { f: { value: new THREE.Color() }, t: { value: 0 }, b: { value: 1 } },
  vertexShader: 'varying vec2 p; void main(){ p = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
  fragmentShader: 'varying vec2 p; uniform vec3 f; uniform float t; uniform float b; void main(){ float r = length(p), w = abs(atan(p.x, p.y)); if (r > 1. || w > b) discard; float kante = max(smoothstep(.93,.97,r), b > 3. ? 0. : smoothstep(b-.06/max(r,.2), b-.02, w)); float voll = step(r, t); gl_FragColor = vec4(f * (1. + kante * .6), .16 + voll * .3 + kante * .6); }' });
const warnG = new THREE.PlaneGeometry(2, 2); warnG.rotateX(-Math.PI / 2);
const warnungen = Array.from({ length: 4 }, () => { const m = new THREE.Mesh(warnG, warnMat.clone()); m.visible = false; m.renderOrder = 2; S.add(m); return m; });
const zielRing = new THREE.Mesh(ringG, new THREE.MeshBasicMaterial({ color: '#ff5a3c', transparent: true, opacity: .75, depthWrite: false })); zielRing.visible = false; S.add(zielRing);
const ladeRing = new THREE.Mesh(ringG, new THREE.MeshBasicMaterial({ color: '#ffc74a', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); ladeRing.visible = false; S.add(ladeRing);
// Wegweiser-Pfeil am Boden
const pfeilG = new THREE.ShapeGeometry(new THREE.Shape([[0, .7], [.5, -.15], [.2, -.05], [0, -.3], [-.2, -.05], [-.5, -.15]].map(([x, y]) => new THREE.Vector2(x, y)))); pfeilG.rotateX(-Math.PI / 2); pfeilG.rotateY(Math.PI);
const pfeil = new THREE.Mesh(pfeilG, new THREE.MeshBasicMaterial({ color: '#ffd75e', transparent: true, opacity: .9, depthWrite: false, side: THREE.DoubleSide })); pfeil.visible = false; S.add(pfeil);

/* ---------- Zahlen und Texte über den Köpfen ---------- */
const zahlen = Array.from({ length: 14 }, () => { const e = document.createElement('b'); $('zahlen').append(e); return { e, t: 9 }; }); let zi = 0; const v3 = new THREE.Vector3();
function zahl(x, y, z, text, art = '') { const n = zahlen[zi++ % zahlen.length]; Object.assign(n, { x: x + (Math.random() - .5) * .7, y, z, t: 0 }); n.e.textContent = text; n.e.className = art; }
function zahlenTakt(dt) { for (const n of zahlen) { if (n.t > 1) { if (n.e.style.opacity !== '0') n.e.style.opacity = 0; continue; } n.t += dt * 1.15; v3.set(n.x, n.y + n.t * 1.2, n.z).project(K); const s = n.t < .12 ? misch(.4, 1.35, n.t / .12) : n.t < .25 ? misch(1.35, 1, (n.t - .12) / .13) : 1; n.e.style.transform = `translate(${(v3.x + 1) / 2 * B}px,${(1 - v3.y) / 2 * H}px) translate(-50%,-50%) scale(${s})`; n.e.style.opacity = n.t > .7 ? Math.max(0, (1 - n.t) / .3) : 1; } }
let meldT; function meldung(gross, klein = '', art = '') { $('meldung').className = 'da ' + art; $('mg').textContent = gross; $('mk').textContent = klein; clearTimeout(meldT); meldT = setTimeout(() => $('meldung').className = art, 2300); }

/* ---------- Lernhilfe: jeder Tipp verschwindet, sobald man es gemacht hat ---------- */
const TIPPS = [['lauf', 'Links wischen: laufen', 'W A S D: laufen'], ['schlag', 'Schwert tippen: zuschlagen', 'Linksklick: zuschlagen, die Maus zielt'], ['schwer', 'Schwert halten, dann loslassen: Wuchtschlag', 'Linke Maustaste halten, dann loslassen: Wuchtschlag'], ['block', 'Gelbe Fläche: Schild halten', 'Gelbe Fläche: rechte Maustaste halten'], ['rolle', 'Rote Fläche: ausweichen', 'Rote Fläche: Leertaste zum Ausweichen']];
const gelernt = new Set(); let tippJetzt = '';
function tippTakt() {
  const g = feind.zustand, nah = Math.hypot(ich.x - feind.x, ich.z - feind.z) < 9 && g !== 'tot', rot = !!feind.art?.angriffe[feind.angriff]?.radius; let t = '';
  if (ich.zustand === 'tot' || G.offen || T.offen) t = '';
  else if (g === 'ausholen' && !rot && !gelernt.has('block')) t = 'block';
  else if (g === 'ausholen' && rot && !gelernt.has('rolle')) t = 'rolle';
  else if (!gelernt.has('lauf')) t = 'lauf'; else if (nah && !gelernt.has('schlag')) t = 'schlag'; else if (nah && gelernt.has('schlag') && !gelernt.has('schwer')) t = 'schwer';
  if (t !== tippJetzt) { tippJetzt = t; const e = $('tipp'); e.hidden = !t; if (t) e.textContent = TIPPS.find(q => q[0] === t)[pc ? 2 : 1]; for (const b of document.querySelectorAll('.knopf')) b.classList.toggle('zeig', (b.id === 'k-schlag' && (t === 'schlag' || t === 'schwer')) || b.id === 'k-' + t); }
}

/* ---------- Ereignisse aus der Spiellogik ---------- */
const stopp = s => { hitstop = Math.max(hitstop, s); }, ruettel = w => { if (!wenigBewegung) wackel = Math.max(wackel, w); }, brumm = ms => { try { navigator.vibrate?.(ms); } catch { /* egal */ } };
const TUN = {
  schwung: e => ton(e.schwer ? 'schwer' : 'schwung'),
  treffer: e => { const h = figuren.get(e.ziel); if (e.art === 'feuer') { zahl(e.x, 2.2 * (h?.gross || 1), e.z, e.wert, 'feuer'); if (h) h.fig.u.blitz.value = .25; return; } zahl(e.x, 2.4 * (h?.gross || 1), e.z, e.wert, e.krit ? 'krit' : ''); if (h) { h.fig.u.blitz.value = .55; h.seit = 0; zuletzt = e.ziel; } spruehe(e.x, 1.3, e.z, e.art === 'leicht' ? 9 : 20, e.krit ? '#ffd24a' : '#ffb066', e.art === 'leicht' ? 6 : 9, e.a); ton(e.krit || e.art !== 'leicht' ? 'krit' : 'treffer'); stopp(e.art === 'leicht' ? .045 : .1); ruettel(e.art === 'leicht' ? .1 : .28); brumm(12); gelernt.add('schlag'); if (e.art === 'schwer') gelernt.add('schwer'); },
  beben: e => { ring(e.x, e.z, e.r, '#ffc060', .45); wolke(e.x, e.z, 7, 4); ton('beben'); ruettel(.3); },
  gegnerschlag: e => { if (e.r) { ring(e.x, e.z, e.r, '#ff6a4a', .45); wolke(e.x, e.z, 8, 4.5); ton('beben'); ruettel(.4); } else ton('schwung'); },
  ausholen: e => { if (e.art === 'wucht' || e.art === 'runde') ton('gefahr'); },
  schaden: e => { zahl(e.x, 2.3, e.z, '-' + e.wert, 'aua'); held.u.blitz.value = .5; ton('schaden'); ruettel(.35); stopp(.06); brumm(40); $('rot').classList.remove('an'); void $('rot').offsetWidth; $('rot').classList.add('an'); },
  geblockt: e => { zahl(e.x, 2.5, e.z, 'Geblockt', 'blau'); spruehe(e.x - Math.sin(e.a) * .9, 1.2, e.z - Math.cos(e.a) * .9, 14, '#ffe6a8', 6); ton('block'); ruettel(.16); stopp(.05); gelernt.add('block'); held.spiel(0, 'Shield_OneShot', { neu: true, einmal: true, von: .2, tempo: 1.7, blende: .04 }); heldNr = -1; },
  perfekt: e => { zahl(e.x, 2.7, e.z, 'Perfekt!', 'gold'); ring(e.x, e.z, 3, '#fff0b8', .4, 1); spruehe(e.x - Math.sin(e.a) * .9, 1.3, e.z - Math.cos(e.a) * .9, 30, '#fff2c0', 9); ton('perfekt'); stopp(.16); ruettel(.2); gelernt.add('block'); brumm(25); },
  gebrochen: e => { zahl(e.x, 2.6, e.z, 'Schild gebrochen', 'aua'); ton('schaden'); ruettel(.4); },
  ausgewichen: e => { zahl(e.x, 2.4, e.z, 'Ausgewichen', 'blau'); gelernt.add('rolle'); },
  rolle: e => { wolke(e.x, e.z, 5); ton('rolle'); }, 
  skill: e => { const f = SKILLFARBE[e.skill]; if (e.skill === 'wirbel') ton('schwer'); else if (e.skill === 'ruf') { ton('horn'); ring(e.x, e.z, 6, f, .7); spruehe(e.x, 1, e.z, 34, f, 5, null, 2); ruettel(.2); } else if (e.skill === 'wall') { ton('voll'); ring(e.x, e.z, 3, f, .5); spruehe(e.x, .5, e.z, 30, f, 3, null, 3); } else if (e.skill === 'sprung') { ton('rolle'); wolke(e.x, e.z, 7, 3); } else if (e.skill === 'stoss') { ton('schwer'); wolke(e.x, e.z, 5, 2); } else ton('schwung'); },
  betaeubt: e => zahl(e.x, 2.8, e.z, 'Betäubt', 'gold'), wurf: () => ton('schwer'), fang: () => { ton('block'); held.u.blitz.value = .15; },
  welle: e => { ring(e.x, e.z, e.r, e.blau ? '#a9ecff' : '#ffb03a', .4); spruehe(e.x, .5, e.z, 26, e.blau ? '#a9ecff' : '#ff9a2e', 7); ton('beben'); },
  feuer: () => ton('beben'), wallende: e => { ring(e.x, e.z, e.r, '#ffe08a', .5); spruehe(e.x, 1, e.z, 50, '#ffd75e', 9); ton('beben'); ruettel(.3); },
  phoenix: e => { ring(e.x, e.z, 6, '#ff9a2e', .9); spruehe(e.x, .6, e.z, 90, '#ffb03a', 6, null, 3); ton('sieg'); meldung('Phönix', 'Du stehst wieder auf'); },
  fallen: e => beuteBild(e), aufgehoben: e => { if (e.item) vorladen(e.item); beuteWeg(e.nr); ton('fund'); T.fund(e.item, e.gold); G.sichern(); taschenZahl(); },
  voll: e => { ring(e.x, e.z, 1.7, '#ffd75e', .3); ton('voll'); brumm(15); },
  heilung: e => { zahl(e.x, 2.5, e.z, '+' + e.wert, 'gruen'); spruehe(e.x, .5, e.z, 22, '#7dff9a', 2.4, null, 3); ton('trank'); },
  leer: e => { ton('leer'); if (e.skill) return; $('ausdauer').classList.remove('nein'); void $('ausdauer').offsetWidth; $('ausdauer').classList.add('nein'); },
  nachschub: () => meldung('Tränke aufgefüllt'),
  erwacht: e => { const g = raum.gegner.get(e.id); ton('erwacht'); wolke(e.x, e.z, 4, 2.4); if (g.typ === 'boss') { meldung(g.art.name, 'erwacht aus seinem Grab', 'feind'); ruettel(.6); ring(e.x, e.z, 9, '#6ff5e0', 1.2); } },
  besiegt: e => { stopp(e.typ === 'boss' ? .4 : .12); ruettel(e.typ === 'boss' ? .7 : .25); ring(e.x, e.z, e.typ === 'boss' ? 9 : 3, '#6ff5e0', .6); spruehe(e.x, 1.2, e.z, e.typ === 'boss' ? 90 : 26, '#7dffe6', 8); ton('beben'); if (zuletzt === e.id) zuletzt = ''; },
  beute: e => { if (e.gold) { muenzen(e.x, e.z, Math.min(9, 2 + e.gold / 4 | 0)); zahl(e.x, 1.6, e.z, `+${e.gold} Gold`, 'muenze'); } if (e.ep) zahl(e.x, 3, e.z, `+${e.ep} EP`, 'blau'); G.sichern(); },
  aufstieg: e => { ton('sieg'); ring(e.x, e.z, 4, '#ffd75e', .9); ring(e.x, e.z, 2.4, '#fff2c0', .7, 1.2); spruehe(e.x, .4, e.z, 60, '#ffd75e', 4, null, 4); setTimeout(() => meldung(`Stufe ${e.stufe}`, '2 Skillpunkte. Tippe auf die Tasche.'), 350); feier = 1.9; taschenZahl(); },
  trankfund: e => { zahl(e.x, 2, e.z, '+1 Trank', 'gruen'); ton('trank'); },
  immun: e => zahl(e.x, 4, e.z, 'Geschützt', 'blau'),
  ruf: e => { meldung('Erhebt euch!', 'Morvain ruft Knochlinge', 'feind'); ton('erwacht'); ring(e.x, e.z, 8, '#8d6bff', 1); ruettel(.5); },
  rast: e => { ring(e.x, e.z, 4, '#ffd75e', .8); spruehe(e.x, 1, e.z, 30, '#ffc65a', 3, null, 3); ton('voll'); meldung('Wegstein erwacht', 'Leben und Tränke voll. Hier stehst du wieder auf.'); },
  toroffen: () => { meldung('Das Grabtor öffnet sich', 'Morvain wartet dahinter'); ton('beben'); ruettel(.3); },
  truhe: e => { ton('sieg'); const o = raum.karte.orte.truhe; ring(o[0], o[1], 4, '#ffd75e', .9); spruehe(o[0], .8, o[1], 60, '#ffd75e', 5, null, 3); meldung(e.neu ? 'Sonnenklinge gefunden' : 'Truhe geöffnet', e.neu ? '15 % mehr Schaden' : 'Gold und Erfahrung'); feier = 1.9; },
  bosstot: () => { ton('sieg'); feier = 1.9; G.sieg(); },
  gefallen: () => { ton('tod'); setTimeout(() => { $('gefallen').hidden = false; }, 1100); },
  zurueck: () => { $('gefallen').hidden = true; ring(ich.x, ich.z, 3, '#ffe9a0', .6); merke(); kz.set(ich.x, 0, ich.z); },
};
const SKILLFARBE = { wirbel: '#8fe8ff', stoss: '#ffe6a8', sprung: '#ffb13d', wurf: '#cfe6ff', ruf: '#ff7a4a', wall: '#ffd75e' };
// Beute am Boden: Symbol über einem Lichtstrahl in der Farbe der Seltenheit
const beuteB = new Map(), strahlG = new THREE.CylinderGeometry(.1, .3, 3.2, 10, 1, true).translate(0, 1.6, 0); let atlasBild;
function beuteBild(e) {
  const i = ATLAS.namen.indexOf(e.item.f), n = atlasBild.width / ATLAS.spalten, c = document.createElement('canvas'); c.width = c.height = 96; c.getContext('2d').drawImage(atlasBild, i % ATLAS.spalten * n, Math.floor(i / ATLAS.spalten) * n, n, n, 0, 0, 96, 96);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const g = new THREE.Group(), s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, depthWrite: false, color: '#c4c4c4', fog: false, toneMapped: false })), b = new THREE.Mesh(strahlG, new THREE.MeshBasicMaterial({ color: SELTEN[e.item.q].farbe, transparent: true, opacity: .17, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })); s.scale.setScalar(1.15); g.add(s, b); g.position.set(e.x, 0, e.z); g.s = s; g.t = 0; S.add(g); beuteB.set(e.nr, g);
}
function beuteWeg(nr) { const g = beuteB.get(nr); if (!g) return; beuteB.delete(nr); S.remove(g); g.s.material.map.dispose(); g.s.material.dispose(); g.children[1].material.dispose(); }
// Fliegender Schild, Feuerfeld und Sonnenwall
let flieger, fliegerArt = null; const feldM = new THREE.Mesh(new THREE.CircleGeometry(1, 36).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#ff6a1a', transparent: true, opacity: .34, depthWrite: false, blending: THREE.AdditiveBlending })), wallM = new THREE.Mesh(new THREE.SphereGeometry(1.45, 20, 12), new THREE.MeshBasicMaterial({ color: '#ffc94a', transparent: true, opacity: .13, depthWrite: false, blending: THREE.AdditiveBlending })); feldM.visible = wallM.visible = false; S.add(feldM, wallM);
function skillBild(dt, px, pz) {
  const b = raum.geschosse[0], weg = !!b, art = held.netze.schild?.geometry.uuid || ''; held.kleide(stand.an, weg);
  if (weg) { if (fliegerArt !== art && held.netze.schild) { if (flieger) S.remove(flieger); flieger = fliegenderSchild(held); flieger.castShadow = true; const h = new THREE.Group(); flieger.rotation.x = -Math.PI / 2; h.add(flieger); flieger = h; S.add(h); fliegerArt = art; } flieger.position.x += (b.x - flieger.position.x) * (flieger.visible ? Math.min(1, dt * 28) : 1); flieger.position.z += (b.z - flieger.position.z) * (flieger.visible ? Math.min(1, dt * 28) : 1); flieger.position.y = 1.25; flieger.visible = true; flieger.rotation.y += dt * 26; if (bildNr % 2 === 0) spruehe(flieger.position.x, 1.25, flieger.position.z, 1, '#ffe6a8', 1); } else if (flieger) flieger.visible = false;
  const f = raum.felder[0]; feldM.visible = !!f; if (f) { feldM.position.set(f.x, .06, f.z); feldM.scale.setScalar(f.r); feldM.material.opacity = Math.min(.36, (f.dauer - f.t) * .7) * (.8 + Math.sin(zeit * 13) * .2); if (bildNr % 2 === 0) { const w = Math.random() * 6.28, r = Math.sqrt(Math.random()) * f.r; spruehe(f.x + Math.sin(w) * r, .1, f.z + Math.cos(w) * r, 1, '#ff8a2e', 2, null, 4); } }
  wallM.visible = ich.wirktWall > 0; if (wallM.visible) { wallM.position.set(px, 1.05, pz); wallM.scale.setScalar(1 + Math.sin(zeit * 6) * .03); wallM.material.opacity = ich.wirktWall < 1 ? .08 + .1 * (Math.sin(zeit * 22) > 0) : .14; }
  if (ich.wirktRuf > 0 && bildNr % 4 === 0) spruehe(px, .3, pz, 1, '#ff7a4a', 2, null, 4);
  for (const g of beuteB.values()) { g.t += dt; const k = Math.min(1, g.t / .45); g.s.position.y = .85 + Math.sin(k * Math.PI) * 1.1 + Math.sin(g.t * 2.6) * .08; g.children[1].scale.set(1, k, 1); }
}
let feier = 0, zuletzt = '';
// Münzen springen heraus und fliegen zum Helden
const muenzG = new THREE.CylinderGeometry(.17, .17, .05, 10).rotateX(Math.PI / 2), muenzM = new THREE.MeshLambertMaterial({ color: '#f5b83a', emissive: '#7a4a08' }), muenzL = Array.from({ length: 16 }, () => { const m = new THREE.Mesh(muenzG, muenzM); m.visible = false; m.v = new THREE.Vector3(); S.add(m); return m; }); let mi = 0;
function muenzen(x, z, n) { for (let i = 0; i < n; i++) { const m = muenzL[mi++ % 16], a = Math.random() * 6.28, v = 1.5 + Math.random() * 2; m.position.set(x, .8, z); m.v.set(Math.sin(a) * v, 5 + Math.random() * 2, Math.cos(a) * v); m.t = 0; m.visible = true; } }
function muenzTakt(dt) { for (const m of muenzL) if (m.visible) { m.t += dt; m.rotation.y += dt * 9; if (m.t < .75) { m.v.y -= 16 * dt; m.position.addScaledVector(m.v, dt); if (m.position.y < .2) { m.position.y = .2; m.v.y *= -.4; m.v.x *= .6; m.v.z *= .6; } } else { v3.set(ich.x, 1.1, ich.z).sub(m.position); const l = v3.length(); if (l < .5 || m.t > 3) { m.visible = false; ton('muenze'); } else m.position.addScaledVector(v3, Math.min(1, dt * (9 + m.t * 6) / l)); } } }

/* ---------- Zustand -> Bewegung ---------- */
let heldNr = -1, heldZ = '';
const abHit = (spitze, treffer, tempo) => ({ von: Math.max(0, spitze - treffer * tempo), tempo, einmal: true, neu: true, blende: .06 });
// Alle Bewegungsnamen stehen hier: Name, Zeitpunkt der stärksten Schwertbewegung, Tempo
const SCHLAG = [['Sword_Regular_A', .27, 1.35], ['Sword_Regular_B', .27, 1.35], ['Sword_Regular_C', .67, 1.6]];
const HOL = { hieb: ['Sword_Regular_A', .1, .27], doppel: ['Sword_Regular_B', .07, .27], wucht: ['Sword_Attack', .31, .46], runde: ['Sword_Regular_C', .3, .67] };   // Name, Ausholen bis, Treffer
let dreh = 0;
function heldAnim(dt) {
  const p = ich, v = Math.hypot(p.vx, p.vz), neu = p.nr !== heldNr || p.zustand !== heldZ; heldNr = p.nr; heldZ = p.zustand; feier -= dt;
  const nah = !['tot', 'schlaf'].includes(feind.zustand) && Math.hypot(feind.x - p.x, feind.z - p.z) < 8, steh = nah ? 'Sword_Idle' : 'Idle_Loop', e = { neu: true, einmal: true };
  const lauf = i => { if (v > 4) held.spiel(i, 'Sprint_Loop', { tempo: v / 5.4 }); else if (v > 2) held.spiel(i, 'Jog_Fwd_Loop', { tempo: v / 3.6 }); else if (v > .5) held.spiel(i, 'Walk_Loop', { tempo: v / 1.5 }); else held.spiel(i, steh, { blende: .22 }); };
  dreh = p.zustand === 'wirbel' ? Math.min(1, p.t / .84) * Math.PI * 6 : 0; held.modell.rotation.y = -dreh;
  switch (p.zustand) {
    case 'schlag': if (neu) { const [n, s, t] = SCHLAG[p.kombo]; held.ganz(n, abHit(s, KRIEGER.kombo[p.kombo].treffer, t)); } break;
    case 'laden': lauf(1); if (neu) held.spiel(0, 'Sword_Attack', { ...e, tempo: 1.7, halt: .31, blende: .1 }); break;
    case 'schwer': if (neu) held.ganz('Sword_Attack', abHit(.46, KRIEGER.schwer.treffer, 1.05)); break;
    case 'rolle': if (neu) held.ganz('Roll', { ...e, von: .12, tempo: 2.5, blende: .05 }); break;
    case 'wirbel': if (neu) held.ganz('Sword_Idle', { neu: true, tempo: .6, blende: .08 }); break;
    case 'stoss': if (neu) { held.spiel(0, 'Idle_Shield_Loop', { neu: true, blende: .05 }); held.spiel(1, 'Sprint_Loop', { tempo: 1.9, blende: .05 }); } break;
    case 'sprung': if (neu) held.ganz('Sword_Attack', { ...e, tempo: 1.1, halt: .31, blende: .08 }); else if (p.t > SKILLS.sprung.luft - .1 && held.haltBei[0]) { held.haltBei = [null, null]; for (const l of held.lage) l.timeScale = 1.5; } break;
    case 'wurf': lauf(1); if (neu) held.spiel(0, 'Shield_OneShot', { ...e, von: .1, tempo: 1.6, blende: .05 }); break;
    case 'rufen': lauf(1); if (neu) held.spiel(0, 'Sword_Attack', { ...e, halt: .31, tempo: 1.6, blende: .08 }); break;
    case 'treffer': if (neu) held.ganz('Hit_Chest', { ...e, tempo: .9, blende: .04 }); break;
    case 'gebrochen': if (neu) held.ganz('Idle_Shield_Break', { ...e, tempo: .9, blende: .05 }); break;
    case 'tot': if (neu) held.ganz('Death01', { ...e, tempo: 1.25, blende: .1 }); break;
    case 'block': lauf(1); if (held.name[0] !== 'Shield_OneShot' || held.lage[0].time > .7) held.spiel(0, 'Idle_Shield_Loop', { blende: .08 }); break;
    default:
      if (feier > 0 && feier < 1.4 && v < .5) { held.spiel(0, 'Sword_Attack', { einmal: true, halt: .31, tempo: .8 }); held.spiel(1, 'Idle_Loop'); }
      else { lauf(0); lauf(1); }
  }
}
function feindAnim(g, h) {
  const waechter = h.fig, neu = g.nr !== h.nr; h.nr = g.nr; const v = Math.hypot(g.vx, g.vz), e = { neu: true, einmal: true }, A = g.art.angriffe;
  switch (g.zustand) {
    case 'schlaf': if (neu) waechter.ganz('LayToIdle', { neu: true, von: 0, tempo: 0, blende: .01 }); break;
    case 'erwacht': if (neu) waechter.ganz('LayToIdle', { ...e, tempo: 1.1, blende: .01 }); break;
    case 'ruf': if (neu) waechter.ganz('Sword_Attack', { ...e, halt: .31, tempo: .7, blende: .2 }); break;
    case 'ausholen': { const [n, ab, hit] = HOL[g.angriff], T = A[g.angriff].ausholen, zieh = .1; if (neu) waechter.ganz(n, { ...e, tempo: ab / (T * .55), halt: ab, blende: .14 });
      if (g.t > T - zieh) { waechter.haltBei = [null, null]; for (const l of waechter.lage) l.timeScale = (hit - ab) / zieh; } break; }
    case 'schlaegt': if (neu) for (const l of waechter.lage) l.timeScale = 1; if (g.angriff === 'doppel' && g.t > .2 && waechter.name[0] !== 'Sword_Regular_A') waechter.ganz('Sword_Regular_A', { ...abHit(.27, A.doppel.zweiter - .2, .75), blende: .1 }); break;
    case 'zuckt': if (neu) waechter.ganz('Hit_Chest', { ...e, tempo: 1.1, blende: .04 }); break;
    case 'getaumelt': if (neu) waechter.ganz('Idle_Shield_Break', { ...e, tempo: 1, blende: .04 }); break;
    case 'benommen': if (neu) waechter.ganz('Zombie_Idle_Loop', { neu: true, tempo: 1.7, blende: .1 }); break;
    case 'tot': if (neu) waechter.ganz('Death01', { ...e, tempo: 1.7, blende: .06 }); break;
    default: if (v > 2.6) waechter.ganz('Jog_Fwd_Loop', { tempo: v / 3.8 }); else if (v > .4) waechter.ganz('Zombie_Walk_Fwd_Loop', { tempo: v / 1.1 }); else waechter.ganz(g.zustand === 'wache' ? 'Zombie_Idle_Loop' : 'Sword_Idle', { blende: .2 });
  }
}

// Jeder Gegner bekommt eine Figur, aber nur nahe Gegner werden bewegt und gezeichnet
const figuren = new Map(), GROESSE = { knochling: .8, waechter: 1, boss: 1.75 };
function figurFuer(g) {
  let h = figuren.get(g.id); if (h) return h;
  for (const [id, a] of figuren) { const alt = raum.gegner.get(id); if (a.typ === g.typ && (!alt || alt.zustand === 'tot' && alt.t > 4)) { figuren.delete(id); h = a; break; } }
  if (!h) { const fig = new Figur(g.typ, GROESSE[g.typ] || 1); h = { fig, typ: g.typ, gross: (g.art.groesse || 1), sp: new Spur(g.typ === 'boss' ? '#b58aff' : '#ff8a5a') }; h.sp.m.visible = false; S.add(fig.wurzel); }
  h.nr = -1; h.seit = 9; h.fig.wurzel.position.y = 0; figuren.set(g.id, h); return h;
}
// Kleine Lebensbalken über verletzten Gegnern
const balkenL = Array.from({ length: 7 }, () => { const mach = (c, o) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ color: c, depthTest: false, transparent: true, opacity: o })); s.renderOrder = o === 1 ? 6 : 5; s.visible = false; S.add(s); return s; }; return [mach('#160e0a', .8), mach('#f2582f', 1)]; });
const wachZ = g => !['schlaf', 'wache', 'heim', 'tot', 'puppe'].includes(g.zustand);
function gegnerBild(dt, t, px, pz) {
  let wi = 0, bi = 0, best = null, wert = 1e9;
  for (const g of raum.gegner.values()) {
    if (g.typ === 'puppe') continue; const d = Math.hypot(g.x - px, g.z - pz), h0 = figuren.get(g.id);
    if (d > (g.typ === 'boss' ? 30 : 24) || (g.zustand === 'tot' && g.t > 4)) { if (h0) { h0.fig.wurzel.visible = false; h0.sp.m.visible = false; } continue; }
    const h = figurFuer(g), v = vorher.get(g.id) || g, w = h.fig.wurzel, gx = misch(v.x, g.x, t), gz = misch(v.z, g.z, t); w.visible = true; w.position.set(gx, g.zustand === 'tot' && g.t > 2.4 ? -(g.t - 2.4) * .8 : 0, gz); w.rotation.y = wmisch(v.blick, g.blick, t); h.seit += dt;
    feindAnim(g, h); h.fig.waehleStufe(K, H * schaerfe);
    const an = g.zustand === 'schlaegt' && g.t < .2 || g.zustand === 'ausholen' && g.t > g.art.angriffe[g.angriff].ausholen - .12, war = h.an > zeit - .4; if (an) h.an = zeit;
    for (let i = 0, n = an ? Math.max(3, Math.ceil(dt * 160)) : 1; i < n; i++) { if (g.zustand !== 'schlaf' || i === 0 && h.ruht !== g.nr) h.fig.takt(dt / n); if (an || war) { w.updateMatrixWorld(true); h.sp.takt(h.fig, an); } } h.ruht = g.zustand === 'schlaf' ? g.nr : -1; h.sp.m.visible = an || war; if (!an && !war) h.sp.p.length = 0;
    const be = g.zustand === 'benommen' ? .35 + Math.sin(zeit * 14) * .15 : 0; if (g.zustand === 'ruf') h.fig.u.glut.value.setRGB(.3, .2, .9); else if (g.typ === 'boss' && !be) h.fig.u.glut.value.setRGB(.012, .006, .03); else h.fig.u.glut.value.setRGB(.9, .8, .3).multiplyScalar(be);
    const a = g.art.angriffe[g.angriff];
    if (wi < 4 && (g.zustand === 'ausholen' || g.zustand === 'schlaegt' && g.angriff === 'doppel' && !g.getroffen)) { const m = warnungen[wi++], rot = !!a.radius, u = m.material.uniforms; m.visible = true; m.position.set(rot ? g.mx : gx, .05 + wi * .004, rot ? g.mz : gz); m.rotation.y = w.rotation.y; m.scale.setScalar(rot ? a.radius : a.reichweite + .5); u.f.value.set(rot ? '#ff2d1a' : '#ffb81f'); u.b.value = rot ? 4 : a.bogen; u.t.value = g.zustand === 'ausholen' ? g.t / a.ausholen : g.t / a.zweiter; }
    if (wachZ(g)) { const n = d - (g.id === zuletzt ? 4 : 0) - (g.typ === 'boss' ? 9 : 0); if (n < wert) { wert = n; best = g; } if (g.typ !== 'boss' && g.leben < g.maxLeben && bi < 7) { const [u, o] = balkenL[bi++], W = 1.25 * h.gross, f = Math.max(.001, g.leben / g.maxLeben); for (const s of [u, o]) { s.visible = true; s.position.set(gx, 2.45 * h.gross, gz); } u.scale.set(W + .1, .2, 1); o.scale.set(W * f, .11, 1); o.center.set(.5 / f, .5); } }
  }
  for (; wi < 4; wi++) warnungen[wi].visible = false; for (; bi < 7; bi++) for (const s of balkenL[bi]) s.visible = false;
  if (best) feind = best; else if (feind.zustand !== 'tot' || feind.t > 1.4) feind = DUMMY;
}

/* ---------- Eingabe: Joystick links, Knöpfe rechts, zwei Finger = Zoom ---------- */
const ein = { x: 0, z: 0, block: false, halten: false }, tasten = new Set(), stick = { id: null, x: 0, y: 0, dx: 0, dy: 0 };
const zeiger = new Map(); let spreiz = 0;
const stickE = $('stick'), knauf = $('knauf');
function stickZeig() { const l = Math.hypot(stick.dx, stick.dy), k = l > 52 ? 52 / l : 1; knauf.style.transform = `translate(${stick.dx * k}px,${stick.dy * k}px)`; }
function stickLos() { stick.id = null; stick.dx = stick.dy = 0; stickE.classList.remove('an'); stickE.style.left = stickE.style.top = ''; stickZeig(); }
$('flaeche').addEventListener('pointerdown', e => {
  if (!spielt || e.pointerType === 'mouse') return; try { e.currentTarget.setPointerCapture(e.pointerId); } catch { /* egal */ } zeiger.set(e.pointerId, [e.clientX, e.clientY]);
  if (stick.id == null && e.clientX < B * .55) { stick.id = e.pointerId; stick.x = e.clientX; stick.y = e.clientY; stick.dx = stick.dy = 0; stickE.classList.add('an'); stickE.style.left = klemme(e.clientX, 66, B) + 'px'; stickE.style.top = klemme(e.clientY, 60, H - 60) + 'px'; stickZeig(); }
  if (zeiger.size === 2) { const [a, b] = [...zeiger.values()]; spreiz = Math.hypot(a[0] - b[0], a[1] - b[1]); if (spreiz < B * .4 && Math.hypot(stick.dx, stick.dy) < 14) stickLos(); }
});
$('flaeche').addEventListener('pointermove', e => {
  if (!zeiger.has(e.pointerId)) return; zeiger.set(e.pointerId, [e.clientX, e.clientY]);
  if (e.pointerId === stick.id) { stick.dx = e.clientX - stick.x; stick.dy = e.clientY - stick.y; const l = Math.hypot(stick.dx, stick.dy); if (l > 74) { stick.x += stick.dx * (1 - 74 / l); stick.y += stick.dy * (1 - 74 / l); } stickZeig(); }
  else if (zeiger.size === 2 && stick.id == null) { const [a, b] = [...zeiger.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (spreiz) zoom = klemme(zoom * spreiz / d, .72, 1.35); spreiz = d; }
});
const zeigerWeg = e => { zeiger.delete(e.pointerId); if (e.pointerId === stick.id) stickLos(); spreiz = 0; };
for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) $('flaeche').addEventListener(n, zeigerWeg);
addEventListener('wheel', e => { if (T.offen || G?.offen) return; zoom = klemme(zoom * (1 + Math.sign(e.deltaY) * .06), .72, 1.35); }, { passive: true });
function knopf(id, runter, hoch) {
  const b = $(id); let p = null;
  b.addEventListener('pointerdown', e => { e.preventDefault(); if (p != null) return; p = e.pointerId; try { b.setPointerCapture(p); } catch { /* egal */ } b.classList.add('an'); tonStart(); runter(); });
  const los = e => { if (e.pointerId !== p) return; p = null; b.classList.remove('an'); hoch?.(); }; for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, los);
}
knopf('k-schlag', () => { if (G.kontext) { G.tu(); return; } ein.halten = true; raum.aktion(ICH, 'schlag'); }, () => { ein.halten = false; });
knopf('k-block', () => { ein.block = true; }, () => { ein.block = false; });
knopf('k-rolle', () => raum.aktion(ICH, 'rolle')); for (const i of [0, 1, 2]) knopf('k-s' + i, () => { if (stand.plaetze[i]) raum.aktion(ICH, stand.plaetze[i]); }); $('k-tasche').addEventListener('click', () => T.auf(punkteFrei(stand) > 0 && !stand.tasche.some(g => T.besser(g)) ? 'skills' : 'inventar'));
$('ich').addEventListener('click', () => T.auf('werte'));
knopf('k-trank', () => raum.aktion(ICH, 'trank'));
// PC: WASD laufen, Maus zielt, links schlagen (halten = Wuchtschlag), rechts blocken, 1 bis 3 Skills
const TASTE = { KeyJ: 'schlag', Space: 'rolle', KeyQ: 'trank' }, SKILLTASTE = { Digit1: 0, Digit2: 1, Digit3: 2, Numpad1: 0, Numpad2: 1, Numpad3: 2 }, MENUE = { KeyI: 'inventar', KeyB: 'inventar', KeyK: 'skills', KeyC: 'werte' };
const maus = { x: 0, y: 0, da: false }, strahl = new THREE.Raycaster(), boden = new THREE.Plane(new THREE.Vector3(0, 1, 0), -.8), ndc = new THREE.Vector2(); let pc = false;
function pcAn(v) { if (pc === v) return; pc = v; body.classList.toggle('pc', v); if (!v) maus.da = false; tippJetzt = ''; }
if (matchMedia('(hover: hover) and (pointer: fine)').matches) pcAn(true);
addEventListener('pointerdown', e => { if (e.pointerType === 'touch') pcAn(false); }, true);
addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; pcAn(true); Object.assign(maus, { x: e.clientX, y: e.clientY, da: true }); });
$('flaeche').addEventListener('mousedown', e => { if (!spielt || !pc || T.offen || G.offen) return; e.preventDefault(); tonStart(); if (e.button === 0) { if (G.kontext) { G.tu(); return; } ein.halten = true; raum.aktion(ICH, 'schlag'); } else if (e.button === 2) ein.block = true; });
addEventListener('mouseup', e => { if (!pc) return; if (e.button === 0) ein.halten = false; if (e.button === 2) ein.block = false; });
const druecke = s => { for (const b of document.querySelectorAll(s)) if (b.offsetParent && !b.disabled) { b.click(); return true; } return false; };
addEventListener('keydown', e => {
  if (e.metaKey || e.ctrlKey || e.altKey) return; const c = e.code, ja = c === 'Enter' || c === 'KeyE' || c === 'NumpadEnter'; if (e.repeat) { if (c === 'Space' || c.startsWith('Arrow')) e.preventDefault(); return; }
  if (!spielt) { if (c === 'Enter' && body.classList.contains('bereit') && document.activeElement?.id !== 'neu') { e.preventDefault(); pcAn(true); los(); } return; } pcAn(true); tonStart();
  if (T.offen) { if (c === 'Escape') T.zu(); else if (MENUE[c]) { if (T.blatt() === MENUE[c]) T.zu(); else T.zeig(MENUE[c]); } return; }
  if (!$('gefallen').hidden) { if (ja || c === 'Space') { e.preventDefault(); druecke('#weiter'); } return; }
  if (G.offen) { if (ja && document.activeElement?.tagName !== 'BUTTON') { e.preventDefault(); druecke('#dknoepfe button, #fheim'); } else if (c === 'Escape') { druecke('#dknoepfe .leise, #fbleib'); } return; }
  if (MENUE[c]) { T.auf(MENUE[c]); return; } if (c === 'KeyM') { $('laut').click(); return; } if (c === 'KeyE' || c === 'KeyF') { if (G.kontext) G.tu(); else T.fundAnlegen(); return; }
  if (c in SKILLTASTE) { const k = stand.plaetze[SKILLTASTE[c]]; if (k) raum.aktion(ICH, k); return; }
  tasten.add(c); if (TASTE[c] || c.startsWith('Arrow') || c === 'Tab') e.preventDefault(); if (TASTE[c]) raum.aktion(ICH, TASTE[c]); if (c === 'KeyJ') ein.halten = true; if (c === 'ShiftLeft') ein.block = true;
});
addEventListener('keyup', e => { tasten.delete(e.code); if (e.code === 'KeyJ') ein.halten = false; if (e.code === 'ShiftLeft') ein.block = false; });
const allesLos = () => { tasten.clear(); ein.halten = ein.block = false; stickLos(); zeiger.clear(); }; addEventListener('blur', allesLos); document.addEventListener('visibilitychange', () => { if (document.hidden) allesLos(); });
for (const n of ['gesturestart', 'contextmenu', 'dblclick', 'selectstart']) document.addEventListener(n, e => e.preventDefault());
document.addEventListener('touchmove', e => { if (!e.target.closest?.('.rollt')) e.preventDefault(); }, { passive: false });
function eingabeTakt() {
  let x = 0, y = 0; if (G.offen || T.offen) { ein.halten = ein.block = false; ein.x = ein.z = 0; raum.eingabe(ICH, ein); return; } const l = Math.hypot(stick.dx, stick.dy);
  if (l > 7) { const k = Math.min(1, (l - 7) / 38) / l; x = stick.dx * k; y = stick.dy * k; }
  const t = c => tasten.has(c) ? 1 : 0; const tx = t('KeyD') + t('ArrowRight') - t('KeyA') - t('ArrowLeft'), ty = t('KeyS') + t('ArrowDown') - t('KeyW') - t('ArrowUp'); if (tx || ty) { const q = Math.hypot(tx, ty); x = tx / q; y = ty / q; }
  ein.x = x * Math.cos(BLICK) + y * Math.sin(BLICK); ein.z = -x * Math.sin(BLICK) + y * Math.cos(BLICK); ein.ziel = null; if (pc && maus.da) { strahl.setFromCamera(ndc.set(maus.x / B * 2 - 1, 1 - maus.y / H * 2), K); if (strahl.ray.intersectPlane(boden, v3)) ein.ziel = Math.atan2(v3.x - ich.x, v3.z - ich.z); }
  if (x || y) gelernt.add('lauf'); raum.eingabe(ICH, ein);
}
let laut = true; $('laut').addEventListener('click', () => { laut = !laut; tonAn(laut); $('laut').setAttribute('aria-pressed', String(!laut)); $('laut').classList.toggle('stumm', !laut); tonStart(); });
$('weiter').addEventListener('click', () => raum.wiederbeleben(ICH));
function los() { tonStart(); spielt = true; body.classList.add('spielt'); $('start').inert = true; ich.blick = Math.PI + BLICK; setTimeout(() => meldung(raum.karte.titel, G.ankunft()), 900); }
$('los').addEventListener('click', los);

/* ---------- Anzeige ---------- */
const karte = $('karte'), kg = karte.getContext('2d'), alteTexte = {}; const text = (i, t) => { if (alteTexte[i] !== t) { alteTexte[i] = t; $(i).textContent = t; } };
const balken = (i, v) => { const w = v.toFixed(3); if (alteTexte[i] !== w) { alteTexte[i] = w; $(i).style.transform = `scaleX(${w})`; } };
// Laufende Effekte im HUD: [Feld am Helden, Skill]. Effekt-Tränke kommen später hier dazu.
const WIRKT = [['wirktRuf', 'ruf'], ['wirktWall', 'wall']], WERTBILD = ['<path d="M20 3 9 14l-3-1-2 2 2 2-3 3 2 2 3-3 2 2 2-2-1-3L22 5V3Z"/>', '<path d="M12 2q5 3 9 2 0 13-9 18Q3 17 3 4q4 1 9-2Z"/>', '<path d="m12 1 2.500 8L23 12l-8.500 3L12 23l-2.500-8L1 12l8.500-3Z"/>'].map((p, i) => `<svg viewBox="0 0 24 24" fill="${['#ffb27a', '#9fd8ff', '#ffe07a'][i]}">${p}</svg>`);
function skillKnoepfe() { stand.plaetze.forEach((k, i) => { const b = $('k-s' + i); b.hidden = !k; if (k) { b.children[0].innerHTML = emblem(k); b.children[2].textContent = SKILLS[k].name; b.setAttribute('aria-label', SKILLS[k].name); } }); }
function taschenZahl() { const n = stand.tasche.filter(g => T.besser(g)).length + Math.max(0, punkteFrei(stand)), e = $('taschenzahl'); e.hidden = !n; e.textContent = n; }
let traegIch = 1, traegF = 1, traegId = '';
function anzeige(dt) {
  const l = ich.leben / ich.maxLeben, f = feind.leben / feind.maxLeben; traegIch = Math.max(l, traegIch - dt * .5); traegF = Math.max(f, traegF - dt * .5);
  for (let i = 0; i < 3; i++) { const k = stand.plaetze[i]; if (!k) continue; const c = ich.cd[k] || 0, b = $('k-s' + i), v = (c / (SKILLS[k].abkling * (1 - ich.w.abkling / 100))).toFixed(3), z = c > 0 ? String(Math.ceil(c)) : ''; if (alteTexte['cd' + i] !== v) { alteTexte['cd' + i] = v; b.style.setProperty('--cd', v); } if (alteTexte['cz' + i] !== z) { alteTexte['cz' + i] = z; b.children[1].textContent = z; } }
  text('stufetext', 'Stufe ' + stand.stufe); text('az', `${Math.round(ich.ausdauer)} / ${Math.round(ich.maxAusdauer)}`); text('ez', `${stand.ep} / ${epBis(stand.stufe)} EP`);
  const mehr = ich.wirktRuf > 0 ? 1 + ich.rufMehr : 1, ks = `+${Math.round((ich.staerke * mehr - 1) * 100)} %`; for (const [i, t, a] of [['w-schaden', ks, 0], ['w-schutz', `${Math.round(ich.w.schutz)} %`, 1], ['w-krit', `${Math.round(10 + ich.w.krit)} %`, 2]]) if (alteTexte[i] !== t) { alteTexte[i] = t; $(i).innerHTML = WERTBILD[a] + t; }
  const wk = WIRKT.filter(([k]) => ich[k] > 0).map(([k, s]) => s + Math.ceil(ich[k])).join(); if (alteTexte.wirkt !== wk) { alteTexte.wirkt = wk; $('wirkt').replaceChildren(...WIRKT.filter(([k]) => ich[k] > 0).map(([k, s]) => { const e = document.createElement('div'); e.innerHTML = emblem(s) + `<b>${Math.ceil(ich[k])}</b>`; e.setAttribute('aria-label', SKILLS[s].name); return e; })); }
  balken('lb', l); balken('lt', traegIch); balken('ab', ich.ausdauer / ich.maxAusdauer); balken('fb', f); balken('ft', traegF); text('lz', `${Math.ceil(ich.leben)} / ${ich.maxLeben}`);
  const kampf = feind !== DUMMY; $('feind').classList.toggle('da', kampf); if (kampf) { text('feindname', feind.art.name); $('feind').classList.toggle('boss', feind.typ === 'boss'); } if (feind.id !== traegId) { traegId = feind.id; traegF = f; }
  text('stufe', String(stand.stufe)); balken('eb', stand.ep / epBis(stand.stufe)); text('gold', String(stand.gold));
  text('trankzahl', String(ich.traenke)); $('k-trank').classList.toggle('leer', !ich.traenke);
  $('k-rolle').classList.toggle('leer', ich.ausdauer < KRIEGER.rolle.kosten * .5); $('k-schlag').style.setProperty('--lade', ich.zustand === 'laden' ? ich.ladung.toFixed(3) : 0);
  body.classList.toggle('knapp', l < .3 && l > 0);
  G.anzeige();
}
function minikarte() {
  const n = karte.width, m = n / 2, s = n / 44; kg.setTransform(1, 0, 0, 1, 0, 0); kg.clearRect(0, 0, n, n); kg.save(); kg.beginPath(); kg.arc(m, m, m, 0, 7); kg.clip(); kg.fillStyle = '#2b3a36'; kg.fillRect(0, 0, n, n);
  kg.translate(m, m); kg.rotate(BLICK); kg.scale(s, s); kg.translate(-ich.x, -ich.z); const wk = welt.K; kg.drawImage(welt.mini, wk.x0, wk.z0, wk.w, wk.h); kg.restore();
  const punkt = (x0, z0, farbe, r, rand) => { const dx = (x0 - ich.x) * s, dz = (z0 - ich.z) * s, x = dx * Math.cos(BLICK) - dz * Math.sin(BLICK), y = dx * Math.sin(BLICK) + dz * Math.cos(BLICK), d = Math.hypot(x, y); if (d > m - 9 && !rand) return; const k = d > m - 9 ? (m - 9) / d : 1; kg.fillStyle = farbe; kg.strokeStyle = rand ? '#fff' : '#1a1210'; kg.lineWidth = 2; kg.beginPath(); kg.arc(m + x * k, m + y * k, r, 0, 7); kg.fill(); kg.stroke(); };
  for (const g of raum.gegner.values()) if (g.typ !== 'puppe' && g.zustand !== 'tot') punkt(g.x, g.z, g.typ === 'boss' ? '#b06cff' : '#ff4a35', g.typ === 'boss' ? 7 : 5); for (const l of G.leute) punkt(l.x, l.z, '#8fe0ff', 5); if (G.ziel) punkt(G.ziel[0], G.ziel[1], '#ffd24a', 7, true);
  kg.save(); kg.translate(m, m); kg.rotate(-ich.blick + BLICK + Math.PI); kg.fillStyle = '#fff'; kg.strokeStyle = '#123'; kg.lineWidth = 2; kg.beginPath(); kg.moveTo(0, -10); kg.lineTo(7, 8); kg.lineTo(0, 4); kg.lineTo(-7, 8); kg.closePath(); kg.stroke(); kg.fill(); kg.restore();
}

/* ---------- Kamera ---------- */
const kz = new THREE.Vector3(ich.x, 0, ich.z), kp = new THREE.Vector3(), kb = new THREE.Vector3(); let flug = 0, weite = 1, blickW = 1, blickN = .8, flugT = 1.5, seite = -1.5;
function kamera(dt, px, pz) {
  const hoch = B < H, nahe = feind !== DUMMY && feind.zustand !== 'tot' ? klemme(1 - (Math.hypot(feind.x - ich.x, feind.z - ich.z) - 6) / 6, 0, 1) : 0;
  const zx = px + ich.vx * .16 + (feind.x - px) * .32 * nahe, zz = pz + ich.vz * .16 + (feind.z - pz) * .32 * nahe, k = 1 - Math.exp(-dt * 5.5); kz.x += (zx - kz.x) * k; kz.z += (zz - kz.z) * k;
  weite += ((feind.typ === 'boss' ? 1.28 : 1) - weite) * Math.min(1, dt * 1.5); const bl = welt.blick(px, pz), kk = Math.min(1, dt * 1.4); blickW += (bl[0] - blickW) * kk; blickN += (bl[1] - blickN) * kk; const d = (hoch ? 18 : 15.6) * zoom * weite * blickW, n = blickN; v3.set(kz.x + Math.sin(BLICK) * d * Math.cos(n), 1 + d * Math.sin(n), kz.z + Math.cos(BLICK) * d * Math.cos(n));
  flug = klemme(flug + (T.offen ? -dt / (wenigBewegung ? .01 : .4) : spielt ? dt / (wenigBewegung ? .01 : flugT) : 0), 0, 1); if (flug === 1) flugT = .4; if (!T.offen && flug === 0) seite = -1.5; else if (T.offen && (flug < .02 || seite < 0)) seite = flug > .5 ? seite : 2.1; if (T.offen && flug > .5) seite = 2.1; const t = flug * flug * (3 - 2 * flug), a = zeit * .05;
  // Startbild: tief und nah am Helden, Blick Richtung Ruine
  const sx = px + Math.sin(BLICK + .25 + Math.sin(a) * .12) * (hoch ? 7.4 : 6.2), sz = pz + Math.cos(BLICK + .25 + Math.sin(a) * .12) * (hoch ? 7.4 : 6.2); kp.set(sx, 1.7, sz).lerp(v3, t); kb.set(px + (hoch ? 0 : seite) * Math.cos(BLICK), hoch ? (seite > 0 ? -.1 : .75) : 1.25, pz - (hoch ? 0 : seite) * Math.sin(BLICK)).lerp(v3.set(kz.x, .7, kz.z + (hoch ? .8 : 0)), t);
  if (wackel > .005) { kp.x += (Math.random() - .5) * wackel; kp.y += (Math.random() - .5) * wackel; kp.z += (Math.random() - .5) * wackel; wackel *= Math.exp(-dt * 11); }
  K.position.copy(kp); K.lookAt(kb);
}

/* ---------- Hauptschleife ---------- */
let schauT = 0, letzte = 0, bildNr = 0, messung = [], ruhig = 0;
function bild(jetzt) {
  requestAnimationFrame(bild); const roh = Math.min(.1, (jetzt - letzte) / 1000 || 0); letzte = jetzt; schritt(roh);
  messung.push(roh * 1000); if (messung.length >= 90) regle();
}
// Bildschärfe nach Bildzeit regeln. Gleichmäßige 30 Bilder/s gelten nicht als Überlastung (Stromsparmodus am iPhone).
function regle() {
  const s = messung.sort((a, b) => a - b), mitte = s[45], lang = s[81]; messung = [];
  $('mess').textContent = `${Math.round(1000 / mitte)} Bilder/s\nBildzeit ${mitte.toFixed(1)} ms\nlangsame ${lang.toFixed(1)} ms\nSchärfe ${schaerfe.toFixed(2)}\n${R.info.render.calls} Aufrufe\n${Math.round(R.info.render.triangles / 1000)}k Dreiecke`;
  const gebremst = mitte > 31 && mitte < 35.5 && lang < 38;
  if (!gebremst && mitte > 21 && schaerfe > 1) { schaerfe = Math.max(1, schaerfe - .25); deckel = schaerfe; ruhig = 0; groesse(); }
  else if (lang < 19 && ++ruhig > 4 && schaerfe < deckel) { schaerfe = Math.min(deckel, schaerfe + .25); ruhig = 0; groesse(); }
}
$('karte').addEventListener('click', () => { $('mess').hidden = !$('mess').hidden; });
function schritt(roh) {
  hitstop -= roh; const dt = hitstop > 0 ? roh * .04 : roh; zeit += dt; eingabeTakt();
  if (spielt && !T.offen) { puffer = Math.min(puffer + dt, TAKT * 4); while (puffer >= TAKT) { merke(); raum.schritt(); puffer -= TAKT; for (const e of raum.leereEreignisse()) TUN[e.t]?.(e); } }
  const t = klemme(puffer / TAKT, 0, 1), a = vorher.get(ICH), px = misch(a.x, ich.x, t), pz = misch(a.z, ich.z, t);
  const lu = SKILLS.sprung.luft, hoehe = ich.zustand === 'sprung' ? Math.sin(klemme((ich.t + puffer) / lu, 0, 1) * Math.PI) * 2.7 : 0; held.wurzel.position.set(px, hoehe, pz); schauT = klemme(schauT + (T.offen ? dt * 6 : -dt * 6), 0, 1); held.wurzel.rotation.y = spielt ? wmisch(wmisch(a.blick, ich.blick, t), BLICK + .1, schauT) : BLICK + .1; heldAnim(dt);
  const hs = ['schlag', 'schwer', 'wirbel'].includes(ich.zustand) && ich.t < .5 + (ich.zustand === 'wirbel' ? .5 : 0) || ich.zustand === 'sprung' && ich.t > .4 && ich.t < .8, hf = ich.zustand === 'schwer' ? '#ffb13d' : ich.zustand === 'wirbel' ? '#8fe8ff' : ich.wirktRuf > 0 ? '#ff8a5a' : stand.an.waffe?.f === 'sonne' ? '#ffd27a' : '#fff0cf';
  // Figur in Teilschritten bewegen, damit die Schwertspur rund bleibt
  for (let i = 0, n = hs ? Math.max(3, Math.ceil(dt * 200)) : 1; i < n; i++) { held.takt(dt / n); held.wurzel.updateMatrixWorld(true); spur.takt(held, hs, hf); }
  gegnerBild(dt, t, px, pz); if (T.offen) for (const h of figuren.values()) h.fig.wurzel.visible = false; skillBild(dt, px, pz); kamera(roh, px, pz);
  const la = ich.zustand === 'laden' ? ich.ladung : 0; held.u.glut.value.setRGB(1, .55, .12).multiplyScalar(la * (.35 + (la >= 1 ? Math.sin(zeit * 24) * .15 + .2 : 0)));
  ladeRing.visible = la > 0; ladeRing.position.set(px, .07, pz); ladeRing.scale.setScalar(misch(2.6, 1.1, la)); ladeRing.material.opacity = .3 + la * .7;
  zielRing.visible = feind !== DUMMY && !['erwacht', 'tot'].includes(feind.zustand); zielRing.position.set(feind.x, .06, feind.z); zielRing.scale.setScalar(1.05 * (feind.art?.groesse || 1));
  if (spielt) G.takt(dt, px, pz); const w = G.richtung; pfeil.visible = spielt && !T.offen && w != null && feind === DUMMY && !G.offen; if (pfeil.visible) { const r = 1.7 + Math.sin(zeit * 5) * .12; pfeil.position.set(px + Math.sin(w) * r, .09, pz + Math.cos(w) * r); pfeil.rotation.y = w; }
  if (bildNr % 5 === 0 && Math.hypot(ich.vx, ich.vz) > 5 && ich.zustand === 'frei') wolke(px, pz, 1, .3);
  for (const m of ringe) if (m.visible) { m.t += dt; const k = m.t / m.d; if (k > 1) m.visible = false; else { m.scale.setScalar(m.r * (1 - (1 - k) ** 3) + .01); m.material.opacity = 1 - k; } }
  for (const m of staub) if (m.visible) { m.t += dt; const k = m.t / .55; if (k > 1) m.visible = false; else { m.position.addScaledVector(m.v, dt); m.v.multiplyScalar(1 - dt * 3); m.scale.setScalar(.35 + k * .9); m.material.opacity = (1 - k) * .55; } }
  funkenTakt(dt); muenzTakt(dt); welt.takt(zeit, dt, raum.offen); stimmung(welt.duester(pz));
  sonne.target.position.set(kz.x, 0, kz.z); sonne.position.copy(sonne.target.position).add(SONNE); sichtloch.uHeld.value.set(px, 0, pz); K.updateMatrixWorld();
  v3.set(px, 1.1, pz).applyMatrix4(K.matrixWorldInverse); const tief = v3.z; v3.applyMatrix4(K.projectionMatrix); sichtloch.uLoch.value.set(v3.x, v3.y, flug > .3 || T.offen ? tief : 50);
  if (spielt) { anzeige(roh); zahlenTakt(roh); tippTakt(); if (bildNr % 3 === 0) minikarte(); } bildNr++;
  if (spielt && (kopfT -= roh) < 0 && !T.offen && ich.zustand === 'frei' && Math.hypot(ich.vx, ich.vz) < .1) kopfBild();
  R.render(S, K); if (T.offen) vorschau.male(B, H, H > B, roh);
}
// Porträt oben links: einmal den Kopf des Helden aufnehmen, wenn sich die Ausrüstung geändert hat
const KK = new THREE.PerspectiveCamera(27, 1, .3, 60), kopfG = $('kopfbild').getContext('2d'); let kopfT = .9;
function kopfBild() {
  kopfT = 1e9; const w = held.wurzel.rotation.y + .42, p = held.K.Head.getWorldPosition(new THREE.Vector3()); p.y += .03; KK.position.set(p.x + Math.sin(w) * 1.3, p.y + .05, p.z + Math.cos(w) * 1.3); KK.lookAt(p); KK.updateMatrixWorld(); const z = sichtloch.uLoch.value.z, pr = R.getPixelRatio(), n = 128 / pr; sichtloch.uLoch.value.z = 50;
  R.setViewport(0, 0, n, n); R.setScissor(0, 0, n, n); R.setScissorTest(true); R.render(S, KK); kopfG.drawImage(R.domElement, 0, R.domElement.height - 128, 128, 128, 0, 0, 128, 128); R.setScissorTest(false); R.setViewport(0, 0, B, H); sichtloch.uLoch.value.z = z;
}

// Warmer Abend im Dorf, kalte Dämmerung am Grab
const st = (a, b) => [new THREE.Color(a), new THREE.Color(b)], [N0, N1] = st('#b9ab93', '#34344a'), [L0, L1] = st('#ffdcaa', '#a9b0e0'), [O0, O1] = st('#b9cbe6', '#7a86bc'); let duest = -1;
function stimmung(d) { if (Math.abs(d - duest) < .004) return; duest = d; S.fog.color.copy(N0).lerp(N1, d); S.background.copy(S.fog.color); S.fog.near = misch(welt.nebel[0], 19, d); S.fog.far = misch(welt.nebel[1], 58, d); sonne.color.copy(L0).lerp(L1, d); sonne.intensity = misch(3.3, 2.3, d); S.environmentIntensity = misch(.55, .42, d); himmel.color.copy(O0).lerp(O1, d); himmel.intensity = misch(.4, .8, d); }

/* ---------- Kartenwechsel ---------- */
function betrete(name) {
  if (welt) { S.remove(welt.alles); welt.weg(); }
  for (const nr of [...beuteB.keys()]) beuteWeg(nr); for (const h of figuren.values()) { h.fig.wurzel.visible = false; h.sp.m.visible = false; } for (const w of warnungen) w.visible = false; vorher.clear(); feind = DUMMY; zuletzt = ''; puffer = 0;
  ort = name; welt = baueKarte(name); SONNE.set(...welt.sonne); S.add(welt.alles); raum = new Raum(karten[name], 1 + Math.floor(Math.random() * 1e6)); ich = raum.beitreten(ICH, stand); skillKnoepfe(); taschenZahl(); held.kleide(stand.an); merke(); kz.set(ich.x, 0, ich.z); duest = -1; heldNr = -1;
  // Figuren vorab anlegen, damit es mitten im Kampf nicht hakt
  for (const g of raum.gegner.values()) if (g.typ !== 'puppe') figurFuer(g).fig.wurzel.visible = false;
  G.angekommen(); if (window.TEST) Object.assign(window.TEST, { raum, ich, welt });
}

HEISS?.snapshot?.(() => ({ stand, gelernt: [...gelernt], spielt, ort }));
(async () => {
  try {
    const alt = await Promise.race([new Promise(r => HEISS?.ready ? HEISS.ready(r) : r(HEISS?.data)), new Promise(r => setTimeout(r, 1200))]) || {};
    let gut = null; try { gut = JSON.parse(localStorage.getItem('sonnfurt') || 'null'); } catch { /* kein Speicher erlaubt */ } if (alt.stand) gut = alt; if (gut?.stand) Object.assign(stand, gut.stand); for (const t of gut?.gelernt || []) gelernt.add(t);
    const anteil = [0, 0], zeig = (i, v) => { anteil[i] = v; $('ladebalken').style.transform = `scaleX(${anteil[0] * .35 + anteil[1] * .65})`; };
    atlasBild = new Image(); atlasBild.src = 'assets/symbole.webp'; [, karten] = await Promise.all([ladeKrieger(R, stand.an).then(() => ladeFiguren(v => zeig(0, v))), ladeWelt(v => zeig(1, v)), atlasBild.decode()]);
    held = new Krieger(); await held.bereit; await held.kleide(stand.an); S.add(held.wurzel); spur = new Spur('#fff0cf');
    G = starteGeschichte({ $, S, K, R, Figur, stand: () => stand, neu: () => { for (const k of Object.keys(stand)) delete stand[k]; Object.assign(stand, NEUER_STAND()); gelernt.clear(); }, raum: () => raum, ich: () => ich, welt: () => welt, ort: () => ort, feindDa: () => feind !== DUMMY, betrete, meldung, ton, ring, spruehe, kz, B: () => [B, H], schliess: allesLos,
      sichern() { try { localStorage.setItem('sonnfurt', JSON.stringify({ stand, gelernt: [...gelernt] })); } catch { /* egal */ } } });
    vorschau = new Vorschau(R); T = baueTasche({ $, vorschau, stand: () => stand, raum: () => raum, ich: () => ich, epBis, ton, meldung, schliess: allesLos, sichern: G.sichern, geaendert: () => { held.kleide(stand.an); kopfT = .6; skillKnoepfe(); taschenZahl(); } }); G.tasche = () => T.auf('inventar');
    if (location.hash.startsWith('#test')) window.TEST = { held, ein, schritt, K, R, S, los, betrete, stand, G, T, sichtloch }; betrete('dorf');
    R.compile(S, K); schritt(.016); body.classList.add('bereit'); ladeGegner(); G.startbild(); if (alt.spielt) los(); requestAnimationFrame(bild);
  } catch (e) { console.error(e); $('ladetext').textContent = 'Laden hat nicht geklappt. Lade die Seite bitte neu.'; }
})();
