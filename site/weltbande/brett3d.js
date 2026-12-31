// 3D-Brett: Karte, Figuren und Kampf-Arena. Gleiche Schnittstelle wie das flache SVG-Brett in oberflaeche.js. Kennt keine Regeln.
// Braucht window.THREE (three.min.js), gibt es nur einmal pro Seite, weil Grafikspeicher auf Handys knapp ist.
import { figurMat, figurGeo, figurArt, wuerfelGeo, wuerfelMat, augeOben } from './figuren.js';
import { skins, spielerFarbe, kasten, maleLand, maleMeer, holz, beize, mische, rauschen, RAND } from './skins.js';
import { kontinentSchilder } from './karte.js';
import { fall } from './wurfphysik.js';

export function brett3d({ karte, zeichen }) {
const T = window.THREE, V = (x, y, z) => new T.Vector3(x, y, z);
T.ColorManagement.enabled = true;
const ruhig = matchMedia('(prefers-reduced-motion:reduce)').matches, maus = matchMedia('(hover:hover) and (pointer:fine)').matches;
const el = (tag, klasse, ...kinder) => { const e = document.createElement(tag); if (klasse) e.className = klasse; e.append(...kinder); return e; }; // Namen immer als Text, nie als HTML
const G = new Map(karte.gebiete.map(g => [g.id, g])), P = new Map(karte.gebiete.map(g => [g.id, new Path2D(g.pfad)]));
const welt = ([x, y], h = 0) => V((x - 800) / 10, h, (y - 450) / 10), DICKE = 1.5;
const NS = 'http://www.w3.org/2000/svg';
const siegel = f => { const i = el('i', 'siegel'); i.dataset.farbe = f; if (zeichen[f]) { const v = document.createElementNS(NS, 'svg'), p = document.createElementNS(NS, 'path'); v.setAttribute('viewBox', '0 0 24 24'); p.setAttribute('d', zeichen[f]); v.append(p); i.append(v); } return i; };
const stand = {}; for (const g of karte.gebiete) stand[g.id] = { f: 'frei', n: 0 };
let skin = 'edelholz', von = null, nach = null, kampf = null, tipp = () => {}, kann = () => false, aktiv = false, eile = false, mitte = null, gestellt = false, gemalt = false;
const farbe = f => spielerFarbe(skin, f);

/* ---------- Bühne ---------- */
const bildEl = el('canvas'), liste = el('div', 'nurvorlesen'), feld = el('div', 'brett3d', bildEl, liste);
const r = new T.WebGLRenderer({ canvas: bildEl, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
r.outputEncoding = T.sRGBEncoding; r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap; r.shadowMap.autoUpdate = false; r.autoClear = false;
const handy = Math.min(screen.width, screen.height) < 700;
r.setPixelRatio(Math.min(devicePixelRatio, 2));
const pmrem = new T.PMREMGenerator(r), studio = new T.Scene(); // Lichtkästen für den Glanz
studio.background = new T.Color('#3a3540');
for (const [p, s, k] of [[[-5, 8, 7], [7, .1, 3.5], 9], [[0, 9, -8], [11, .1, 1.2], 2.2], [[-9, 4, 3], [.1, 5, 5], 3], [[9, 3, 1], [.1, 3, 7], 2], [[0, 2, 10], [8, 2, .1], 1.4]]) {
  const m = new T.Mesh(new T.BoxGeometry(...s), new T.MeshBasicMaterial({ color: new T.Color(k, k, k * .95) })); m.position.set(...p); studio.add(m); }
let env = pmrem.fromScene(studio, .03).texture;

const szene = new T.Scene(), cam = new T.PerspectiveCamera(30, 1, 5, 900);
const himmel = new T.HemisphereLight('#ffffff', '#a08a80', .62), sonne = new T.DirectionalLight('#fff4e0', 1);
sonne.position.set(-55, 100, -38); sonne.castShadow = true; sonne.shadow.mapSize.set(handy ? 2048 : 4096, handy ? 2048 : 4096);
Object.assign(sonne.shadow.camera, { left: -116, right: 116, top: 84, bottom: -84, near: 10, far: 240 }); sonne.shadow.bias = -.0006; sonne.shadow.normalBias = .05; sonne.shadow.radius = 3;
szene.add(himmel, sonne);

const LM = handy ? 2.2 : 2.6, landCv = document.createElement('canvas'), meerCv = document.createElement('canvas');
landCv.width = 1600 * LM; landCv.height = 900 * LM; meerCv.width = (1600 + 2 * RAND) * 1.7; meerCv.height = (900 + 2 * RAND) * 1.7;
const tex = c => { const t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; t.anisotropy = Math.min(8, r.capabilities.getMaxAnisotropy()); return t; };
const landTex = tex(landCv), meerTex = tex(meerCv), bump = new T.CanvasTexture(rauschen());
for (const t of [landTex, bump]) { t.repeat.set(1 / 160, 1 / 90); t.offset.set(.5, .5); }

/* Gebiete als dicke Platten */
function formen(pfad) {
  const teile = pfad.split('M').filter(Boolean).map(s => s.replace(/[Zz]/g, '').trim().split(/[\sL,]+/).map(Number)).map(z => { const a = []; for (let i = 0; i + 1 < z.length; i += 2) a.push(new T.Vector2((z[i] - 800) / 10, -(z[i + 1] - 450) / 10)); return a; }).filter(a => a.length > 2);
  const drin = (p, a) => { let c = false; for (let i = 0, j = a.length - 1; i < a.length; j = i++) if (a[i].y > p.y !== a[j].y > p.y && p.x < (a[j].x - a[i].x) * (p.y - a[i].y) / (a[j].y - a[i].y) + a[i].x) c = !c; return c; };
  const aussen = [], loch = []; for (const t of teile) (teile.some(o => o !== t && drin(t[0], o)) ? loch : aussen).push(t);
  return aussen.map(a => { const s = new T.Shape(a); s.holes = loch.filter(l => drin(l[0], a)).map(l => new T.Path(l)); return s; });
}
const platten = new Map(), figuren = new Map(), marken = new Map(), namen = new Map(), seitenMat = new T.MeshStandardMaterial({ roughness: .55, envMap: env });
for (const g of karte.gebiete) {
  const geo = new T.ExtrudeGeometry(formen(g.pfad), { depth: DICKE - .2, bevelEnabled: true, bevelThickness: .2, bevelSize: .13, bevelOffset: -.15, bevelSegments: 2 }).rotateX(-Math.PI / 2);
  const m = new T.Mesh(geo, [new T.MeshPhysicalMaterial({ map: landTex, bumpMap: bump, envMap: env }), seitenMat]);
  m.castShadow = m.receiveShadow = true; m.userData.id = g.id; platten.set(g.id, m); szene.add(m);
  const f = new T.Mesh(undefined, figurMat({ envMap: env })); f.castShadow = true; f.receiveShadow = true; figuren.set(g.id, f); szene.add(f);
  const c = document.createElement('canvas'); c.width = 160; c.height = 112; const s = new T.Sprite(new T.SpriteMaterial({ map: tex(c), depthTest: false, sizeAttenuation: false })); s.renderOrder = 5; s.userData.c = c; marken.set(g.id, s); szene.add(s);
  const nc = document.createElement('canvas'); nc.width = 360; nc.height = 56; const ns = new T.Sprite(new T.SpriteMaterial({ map: tex(nc), depthTest: false, sizeAttenuation: false })); ns.renderOrder = 6; ns.userData.c = nc; ns.center.set(.5, 1 + 8 / 21); namen.set(g.id, ns); szene.add(ns);
}
const meer = new T.Mesh(new T.PlaneGeometry(176, 106).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ map: meerTex, envMap: env, roughness: .95, envMapIntensity: .06 })); meer.receiveShadow = true; szene.add(meer); const meerLicht = meer.material, meerGlatt = new T.MeshBasicMaterial({ map: meerTex }), tischGlatt = new T.MeshBasicMaterial();
const tischCv = document.createElement('canvas'); tischCv.width = tischCv.height = 1024; const tischTex = tex(tischCv); tischTex.wrapS = tischTex.wrapT = T.RepeatWrapping; tischTex.repeat.set(3, 3);
const tisch = new T.Mesh(new T.PlaneGeometry(700, 700).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ roughness: .55, envMap: env, envMapIntensity: .3 })); tisch.position.y = -2.4; tisch.receiveShadow = true; szene.add(tisch); const tischLicht = tisch.material;
const rahmen = new T.Group(), rahmenMat = new T.MeshPhysicalMaterial({ map: tischTex, color: '#c98f58', roughness: .75, clearcoat: .15, clearcoatRoughness: .5, envMap: env, envMapIntensity: .2 });
{ const s = new T.Shape(), a = 93.5, b = 58.5; s.moveTo(-a, -b); s.lineTo(a, -b); s.lineTo(a, b); s.lineTo(-a, b); s.closePath(); const h = new T.Path(); h.moveTo(-87.6, -52.6); h.lineTo(-87.6, 52.6); h.lineTo(87.6, 52.6); h.lineTo(87.6, -52.6); h.closePath(); s.holes.push(h);
  const g = new T.ExtrudeGeometry(s, { depth: 3.6, bevelEnabled: true, bevelThickness: .7, bevelSize: .7, bevelSegments: 5 }).rotateX(-Math.PI / 2), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 90, uv.getY(i) / 90);
  const m = new T.Mesh(g, rahmenMat); m.position.y = -2; m.castShadow = m.receiveShadow = true; rahmen.add(m); szene.add(rahmen); }
/* Messing am Rahmen: Leiste innen, Zierlinie und Ecken */
const messing = new T.Group(), messingMat = new T.MeshStandardMaterial({ color: '#d9a441', metalness: 1, roughness: .28, envMap: env }); {
  const eck = (a, b) => [[-a, -b], [a, -b], [a, b], [-a, b]], leiste = (a, b, d, h, y) => { const s = new T.Shape(eck(a, b).map(p => new T.Vector2(...p))); s.holes.push(new T.Path(eck(a - d, b - d).map(p => new T.Vector2(...p)))); const m = new T.Mesh(new T.ExtrudeGeometry(s, { depth: h, bevelEnabled: true, bevelThickness: .12, bevelSize: .12, bevelSegments: 2 }).rotateX(-Math.PI / 2), messingMat); m.position.y = y; m.castShadow = m.receiveShadow = true; messing.add(m); };
  leiste(87.9, 52.9, .7, 2.3, .05); leiste(91.6, 56.6, .28, .15, 2.18);
  for (const x of [-1, 1]) for (const z of [-1, 1]) { const w = 9, d = 5.4, s = new T.Shape([[0, 0], [w, 0], [w - 1.2, d], [d, d], [d, w - 1.2], [0, w]].map(p => new T.Vector2(...p))), g = new T.ExtrudeGeometry(s, { depth: .3, bevelEnabled: true, bevelThickness: .15, bevelSize: .15, bevelSegments: 3 }).rotateX(Math.PI / 2), m = new T.Mesh(g, messingMat); m.position.set(x * 94.1, 2.75, z * 59.1); m.rotation.y = x < 0 ? (z < 0 ? 0 : Math.PI / 2) : z < 0 ? -Math.PI / 2 : Math.PI; m.castShadow = m.receiveShadow = true; messing.add(m);
    for (const [a, b] of [[2.6, 2.6], [6.9, 2.6], [2.6, 6.9]]) { const n = new T.Mesh(new T.SphereGeometry(.55, 16, 10), messingMat); n.scale.y = .5; n.position.set(x * (94.1 - a), 2.9, z * (59.1 - b)); messing.add(n); } }
  rahmen.add(messing); }
/* Zielringe und Angriffspfeil */
const ringMat = new T.MeshBasicMaterial({ transparent: true }), ringGeo = new T.RingGeometry(2.3, 2.85, 48).rotateX(-Math.PI / 2);
const pfeilMat = new T.MeshStandardMaterial({ roughness: .4, envMap: env }); let pfeil = null;

/* ---------- Ablauf und Animation ---------- */
let brettSteht = false, schmutzig = true, schatten = true; const laeufe = new Set();
const neu = (s = true) => { schmutzig = true; schatten = schatten || s; };
const lauf = (ms, f) => new Promise(ok => { if (ruhig) ms = Math.min(ms, 30); const l = { t0: performance.now(), ms, f, ok, arena: !!kampf }; laeufe.add(l); neu(); });
const warte = ms => new Promise(ok => setTimeout(ok, ruhig ? 30 : ms)), weich = t => t * t * (3 - 2 * t);

const blick = { x: 0, z: 0, d: 100 }, NEIG = .5; let B = 1, H = 1;
const rand = { unten: 0, rechts: 0, kampf: 0 }; // Platz unter dem schwebenden Menü
const halb = () => Math.tan(T.MathUtils.degToRad(cam.fov / 2)), dVoll = () => { const h = halb(); return Math.max(168 * B / ((B - rand.rechts) * 2 * h * cam.aspect), 95 * H / ((H - rand.unten) * 2 * h)); };
const klemm = () => { const v = dVoll(); blick.d = Math.max(75, Math.min(v * 1.02, blick.d)); const h = halb() * blick.d, k = 2 * h / H, rx = rand.rechts * k, rz = rand.unten * k, ax = 84 - h * cam.aspect, az = 50 - h, z = (w, a, r) => a + r / 2 <= 0 ? r / 2 : Math.max(-a, Math.min(a + r, w)); blick.x = z(blick.x, ax, rx); blick.z = z(blick.z, az, rz); };
/** Gebietsnamen stehen gleich groß unter der Truppenzahl. Wo es eng wird, fällt der längere Name weg, beim Reinzoomen kommt er wieder. */
function malNamen() { const papier = skin === 'schatzkarte', sf = skins[skin].schrift; for (const g of karte.gebiete) { const s = namen.get(g.id), x = s.userData.c.getContext('2d'); x.clearRect(0, 0, 360, 56); x.font = sf ? '500 34px Jost, sans-serif' : '700 32px Figtree, sans-serif'; x.textAlign = 'center'; x.lineJoin = 'round'; x.lineWidth = sf ? 8 : 9; x.strokeStyle = papier ? '#fbe9c6' : sf ? 'rgba(24,9,2,.88)' : '#160d22'; x.strokeText(g.name, 180, 39); x.fillStyle = papier ? '#2b150a' : '#fff'; x.fillText(g.name, 180, 39); s.userData.w = x.measureText(g.name).width * .375 + 6; s.material.map.needsUpdate = true; } namenReihe = [...karte.gebiete].sort((a, b) => namen.get(a.id).userData.w - namen.get(b.id).userData.w); }
let namenReihe = [], mass = 1; // mass: Schilder und Namen wachsen auf großen Bildschirmen mit
function namenOrdnen() {
  if (!B || !namenReihe.length) return; cam.updateMatrixWorld(); const box = [], px = p => { const q = p.clone().project(cam); return [(q.x + 1) / 2 * B, (1 - q.y) / 2 * H]; };
  for (const g of karte.gebiete) { const m = marken.get(g.id); if (!m.visible) continue; const [x, y] = px(m.position); box.push([g.id, x - 19 * mass, y - 11 * mass, x + 19 * mass, y + 11 * mass]); const [fx, fy] = px(figuren.get(g.id).position); box.push([g.id, fx - 9, fy - 20, fx + 9, fy]); }
  for (const s of schilder.values()) { const [x, y] = px(s.position), k = Math.abs(px(s.position.clone().add(V(1, 0, 0)))[0] - x); box.push(['', x - 9.25 * k, y - 4 * k, x + 9.25 * k, y + 4 * k]); }
  for (const g of namenReihe) { const s = namen.get(g.id), [x, y] = px(s.position), w = s.userData.w / 2 * mass, b = [g.id, x - w, y + 10 * mass, x + w, y + 24 * mass], frei = !box.some(c => c[0] !== g.id && c[1] < b[3] && b[1] < c[3] && c[2] < b[4] && b[2] < c[4]); s.visible = frei; if (frei) box.push(['', ...b.slice(1)]); }
}
function stelle() { klemm(); cam.position.set(blick.x, Math.cos(NEIG) * blick.d, blick.z + Math.sin(NEIG) * blick.d); cam.lookAt(blick.x, 0, blick.z); namenOrdnen(); neu(false); }
let artAlt = '';
function groesse() {
  const w = feld.clientWidth, h = feld.clientHeight; if (!w || !h) return; B = w; H = h; brettSteht = false; r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
  const art = h < 480 && w > h ? 'quer' : w < 700 || h > w * 1.15 ? 'hoch' : 'pc'; if (art !== artAlt) { artAlt = art; const f = halb(), k = 2 * f / h; blick.d = art === 'hoch' ? (w < 700 ? 58 : 88) / (2 * f * cam.aspect) : art === 'quer' ? 62 / (2 * f) : dVoll(); const m = mitte ?? [0, 0]; blick.x = m[0] + (art === 'pc' ? 0 : rand.rechts * k * blick.d / 2); blick.z = m[1] + (art === 'pc' ? 0 : rand.unten * k * blick.d / 2); }
  mass = art === 'pc' ? Math.max(1, Math.min(1.9, Math.min(w / 1350, h / 760) * 1.12)) : 1; const px = art === 'pc' ? 40 * mass : 38; const k = px * 2 * Math.tan(T.MathUtils.degToRad(cam.fov / 2)) / h; for (const s of marken.values()) s.scale.set(k, k * .7, 1); for (const s of namen.values()) s.scale.set(k / px * 135 * mass, k / px * 21 * mass, 1);
  arenaPlatz(); stelle();
}

function malMarke(id) { const s = marken.get(id), { f, n } = stand[id], c = s.userData.c, x = c.getContext('2d'), S = skins[skin]; x.clearRect(0, 0, 160, 112);
  const nacht = skin === 'neon', [sg, st, sz] = S.schild ?? [nacht ? '#0c0a1a' : '#fff8e8', nacht ? '#fff' : '#231432', '#1d1226']; x.shadowColor = '#0009'; x.shadowBlur = 7; x.shadowOffsetY = 4; x.fillStyle = sg; x.beginPath(); x.roundRect(8, 12, 144, 84, 42); x.fill(); x.shadowColor = 'transparent'; x.lineWidth = S.schild ? 5 : 7; x.strokeStyle = nacht ? farbe(f) : S.kante; x.stroke();
  x.fillStyle = farbe(f); x.beginPath(); x.arc(50, 54, 32, 0, 7); x.fill(); x.save(); x.translate(28, 32); x.scale(1.83, 1.83); x.fillStyle = sz; if (zeichen[f]) x.fill(new Path2D(zeichen[f]), 'evenodd'); x.restore();
  x.fillStyle = st; x.font = S.schrift ? `700 ${n > 9 ? 52 : 60}px Jost, sans-serif` : `${n > 9 ? 50 : 58}px Lilita, sans-serif`; x.textAlign = 'center'; x.fillText(n, 113, n > 9 ? 72 : 75); s.material.map.needsUpdate = true; }
const figGross = { soldat: 1.75, panzer: 1.42, jet: 1.3 };
function setzeFigur(id) { const f = figuren.get(id), { f: s, n } = stand[id]; if (f.visible !== n > 0) { f.visible = marken.get(id).visible = n > 0; namenOrdnen(); } if (!n) return neu(); const S = skins[skin], art = figurArt(n); f.geometry = figurGeo(art, farbe(s), S.metall);
  f.material.envMapIntensity = S.umgebung + .25; f.material.emissive.set(S.leuchten ? farbe(s) : '#000'); f.material.emissiveIntensity = S.leuchten || 0; f.scale.setScalar(figGross[art]); f.rotation.y = -.5; hebe(id); malMarke(id); neu(); }
function hebe(id, y = platten.get(id).position.y) { platten.get(id).position.y = y; const p = welt(G.get(id).anker, DICKE + y); figuren.get(id).position.copy(p); marken.get(id).position.copy(p).add(V(.2, .6, 2.6)); namen.get(id).position.copy(marken.get(id).position); }
const malen = () => { maleLand(landCv, skin, karte, P, stand, LM); landTex.needsUpdate = true; neu(); };
/** Nur ein Gebiet umfärben: kleiner Ausschnitt statt der ganzen Textur, sonst ruckelt es am Handy */
function maleGebiet(id) {
  const [a, b, c, d] = kasten(G.get(id)), x0 = Math.max(0, Math.floor(a * LM) - 4), y0 = Math.max(0, Math.floor(b * LM) - 4), w = Math.min(landCv.width - x0, Math.ceil(c * LM) + 8), h = Math.min(landCv.height - y0, Math.ceil(d * LM) + 8);
  maleLand(landCv, skin, karte, P, stand, LM, [x0 / LM, y0 / LM, w / LM, h / LM]);
  const k = document.createElement('canvas'); k.width = w; k.height = h; k.getContext('2d').drawImage(landCv, x0, y0, w, h, 0, 0, w, h);
  const t = new T.CanvasTexture(k); t.encoding = T.sRGBEncoding; r.copyTextureToTexture(new T.Vector2(x0, landCv.height - y0 - h), t, landTex); t.dispose(); neu();
}
/* Bonus-Schilder im Meer: ein Punkt je Gebiet in der Farbe seines Besitzers */
const schilder = new Map(karte.kontinente.map(k => { const c = document.createElement('canvas'); c.width = 384; c.height = 168; const s = new T.Sprite(new T.SpriteMaterial({ map: tex(c), depthTest: false })); s.scale.set(18.5, 8.1, 1); s.renderOrder = 4; const [X, Y] = kontinentSchilder[k.id]; s.position.copy(welt([X, Y - 6], .5)); s.userData = { c, k, was: '' }; szene.add(s); return [k.id, s]; }));
function malSchild(id) {
  const s = schilder.get(id), { c, k } = s.userData, f = karte.gebiete.filter(g => g.kontinent === id).map(g => stand[g.id].f).sort((p, q) => String(p).localeCompare(String(q))), was = skin + f; if (was === s.userData.was) return; s.userData.was = was;
  const alle = f.every(x => x === f[0]) && f[0] !== 'frei' && f[0] !== 'neutral', x = c.getContext('2d'), papier = skin === 'schatzkarte', edel = !!skins[skin].schild, sf = edel ? 'Marcellus, serif' : 'Lilita, sans-serif', zf = edel ? '#fff8e8' : '#1d1226'; x.clearRect(0, 0, 384, 168); x.textBaseline = 'middle';
  x.fillStyle = alle ? farbe(f[0]) : papier ? 'rgba(250,232,190,.9)' : edel ? 'rgba(38,18,8,.86)' : 'rgba(20,12,30,.72)'; x.beginPath(); x.roundRect(4, 6, 376, 156, 34); x.fill(); x.lineWidth = edel ? 5 : 8; x.strokeStyle = edel ? '#c9963f' : k.farbe; x.stroke();
  x.fillStyle = k.farbe; x.beginPath(); x.arc(62, 60, 40, 0, 7); x.fill(); x.lineWidth = 5; x.strokeStyle = '#1d1226'; x.stroke(); x.textAlign = 'center'; x.font = edel ? '700 46px Jost, sans-serif' : '44px Lilita, sans-serif'; x.fillStyle = id === 'af' ? '#fff' : '#1d1226'; x.fillText('+' + k.bonus, 60, 63);
  x.fillStyle = alle ? zf : papier ? '#3b2010' : edel ? '#fbe9c6' : '#fff'; x.textAlign = 'left'; let z = edel ? 44 : 41; do x.font = `${--z}px ${sf}`; while (x.measureText(k.name).width > 246 && z > 20); x.fillText(k.name, 116, 62);
  if (alle) { x.save(); x.translate(26, 112); x.scale(1.6, 1.6); x.fill(new Path2D(zeichen[f[0]]), 'evenodd'); x.restore(); x.font = '30px ' + sf; x.fillText('komplett', 78, 132); }
  const n = f.length, d = Math.min(34, 330 / n), x0 = 192 - (n - 1) * d / 2; if (!alle) f.forEach((p, i) => { x.beginPath(); x.arc(x0 + i * d, 130, d * .38, 0, 7); x.fillStyle = farbe(p); x.fill(); x.lineWidth = 3.5; x.strokeStyle = '#1d1226'; x.stroke(); }); s.material.map.needsUpdate = true; neu();
}

function zeigen(ids) { // Karte mitnehmen, wenn das Geschehen nicht im Bild ist
  const z = ids.filter(i => G.has(i)).map(i => welt(G.get(i).anker, DICKE)), l = -1 + .12, re = 1 - .12 - 2 * rand.rechts / B, u = -1 + .2 + 2 * rand.unten / H; if (!z.length || z.every(p => { const q = p.clone().project(cam); return q.x > l && q.x < re && q.y < .78 && q.y > u; })) return;
  const k = 2 * halb() * blick.d / H, m = z.reduce((a, b) => a.add(b), V(0, 0, 0)).divideScalar(z.length), x = blick.x, y = blick.z, zx = m.x + rand.rechts * k / 2, zy = m.z + rand.unten * k / 2; lauf(450, t => { const e = weich(t); blick.x = x + (zx - x) * e; blick.z = y + (zy - y) * e; stelle(); }); }
let schwebtUeber = null, hell = null, ringZiele = [], betont = null, fokus = null; const ringPool = [];
function markiere() {
  const S = skins[skin], nur = betont ? new Set(karte.gebiete.filter(g => g.kontinent === betont).map(g => g.id)) : hell;
  for (const [id, m] of platten) { const a = !nur || nur.has(id) ? 1 : skin === 'neon' ? .45 : .6; m.material[0].color.setScalar(a); if (S.leuchten) m.material[0].emissiveIntensity = a; hebe(id, betont ? (nur.has(id) ? .8 : 0) : id === von ? 1.1 : id === nach || id === schwebtUeber ? .55 : 0); }
  const r = [...new Set([von, nach, fokus, schwebtUeber, ...ringZiele])].filter(Boolean); ringMat.color.set(S.pfeil);
  while (ringPool.length < r.length) { const m = new T.Mesh(ringGeo, ringMat); szene.add(m); ringPool.push(m); }
  ringPool.forEach((m, i) => { m.visible = i < r.length; if (m.visible) { m.position.copy(welt(G.get(r[i]).anker, DICKE + platten.get(r[i]).position.y + .08)); m.scale.setScalar(r[i] === von || r[i] === nach || r[i] === fokus || r[i] === schwebtUeber ? 1 : .8); } });
  if (pfeil) { szene.remove(pfeil); pfeil.children.forEach(c => c.geometry.dispose()); pfeil = null; }
  if (von && nach) { const a = welt(G.get(von).anker), b = welt(G.get(nach).anker), d = b.clone().sub(a); if (Math.abs(d.x) < 90) { const l = d.length(); d.normalize(); a.addScaledVector(d, 2.6); b.addScaledVector(d, -3.4); a.y = b.y = DICKE + 1.4; const m = a.clone().add(b).multiplyScalar(.5); m.y += 2 + l * .12; const k = new T.QuadraticBezierCurve3(a, m, b);
    pfeil = new T.Group(); const t = new T.Mesh(new T.TubeGeometry(k, 24, .34, 10), pfeilMat), s = new T.Mesh(new T.ConeGeometry(1, 1.9, 20), pfeilMat); s.position.copy(b); s.quaternion.setFromUnitVectors(V(0, 1, 0), k.getTangent(1)); t.castShadow = s.castShadow = true; pfeil.add(t, s); szene.add(pfeil); } }
  pfeilMat.color.set(S.pfeil); pfeilMat.emissive.set(S.pfeil); pfeilMat.emissiveIntensity = S.leuchten ? .8 : .15; neu();
}
async function reise(a, b, f0, n0) { // Figur wandert, fährt oder fliegt
  const art = figurArt(n0), kopie = new T.Mesh(figurGeo(art, farbe(f0), skins[skin].metall), figuren.get(a).material); kopie.scale.setScalar(figGross[art]); kopie.castShadow = true; const A = welt(G.get(a).anker, DICKE + platten.get(a).position.y), E = welt(G.get(b).anker, DICKE), d = E.clone().sub(A); szene.add(kopie); kopie.rotation.y = -Math.atan2(d.z, d.x);
  await lauf(1100, t => { const w = weich(t); kopie.position.lerpVectors(A, E, w); kopie.position.y += art === 'soldat' ? Math.abs(Math.sin(w * Math.PI * 4)) * 1.6 : art === 'panzer' ? Math.sin(w * Math.PI) * .5 : Math.sin(w * Math.PI) * 6; });
  szene.remove(kopie); neu();
}
async function plumps(id) { if (!stand[id].n) return; const f = figuren.get(id), y = DICKE + platten.get(id).position.y, g = figGross[figurArt(stand[id].n)]; await lauf(420, t => { const u = 1 - t; f.position.y = y + u * u * 9 * (t < 1 ? 1 : 0); f.scale.setScalar(g * (1 + .16 * Math.sin(t * Math.PI))); }); hebe(id); }

/* ---------- Kampf-Arena: zwei Varianten, gleiche Würfel ---------- */
let breit = false, art = 'figuren'; // 'wuerfel' = übersichtliche Würfel, 'figuren' = Figuren kämpfen
const as = new T.Scene(), acam = new T.PerspectiveCamera(30, 1, 1, 200), al = new T.DirectionalLight('#fff2dc', 1.05); al.position.set(-7, 18, 7); al.castShadow = true; al.shadow.mapSize.set(2048, 2048); Object.assign(al.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: 1, far: 60 }); al.shadow.normalBias = .03; al.shadow.radius = 4;
const ah = new T.HemisphereLight('#fff', '#998', .55); as.add(al, ah); as.background = new T.Color();
const bodCv = document.createElement('canvas'); bodCv.width = 1600; bodCv.height = 1200; const bodTex = tex(bodCv), boden = new T.Mesh(new T.PlaneGeometry(80, 60).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ map: bodTex, roughness: .85, envMap: env, envMapIntensity: .15 })); boden.receiveShadow = true; as.add(boden);
const rund = (w, h, c, o = new T.Shape()) => { o.moveTo(-w + c, -h); o.lineTo(w - c, -h); o.quadraticCurveTo(w, -h, w, -h + c); o.lineTo(w, h - c); o.quadraticCurveTo(w, h, w - c, h); o.lineTo(-w + c, h); o.quadraticCurveTo(-w, h, -w, h - c); o.lineTo(-w, -h + c); o.quadraticCurveTo(-w, -h, -w + c, -h); return o; };
const bahnZ = i => -1.5 + i * 2.95, kampfZ = i => breit ? -8.6 + i * 3.1 : -8.6 + i * 3.3, KX = 3.3, // Figuren kämpfen hinten, vorne liegt nur die Würfelschale
  tablett = new T.Group(); as.add(tablett);
// Schale hochkant fast quadratisch, im Querformat breit und flach
const schaleMat = new T.MeshPhysicalMaterial({ roughness: .3, clearcoat: 1, envMap: env, envMapIntensity: .6 }), filzMat = new T.MeshStandardMaterial({ roughness: .95 }), FELDER = [{ x: 0, z: bahnZ(1), hx: 4.5, hz: 4.25, y: .06 }, { x: 0, z: bahnZ(.5), hx: 7.2, hz: 3.35, y: .06 }], feldA = () => FELDER[+breit];
const schalen = FELDER.map(({ z, hx, hz }) => { const g = new T.Group(), s = rund(hx + .5, hz + .5, 1.1); s.holes.push(rund(hx, hz, .8, new T.Path()));
  const r = new T.Mesh(new T.ExtrudeGeometry(s, { depth: .35, bevelEnabled: true, bevelSize: .12, bevelThickness: .12, bevelSegments: 4 }).rotateX(-Math.PI / 2), schaleMat), f = new T.Mesh(new T.ShapeGeometry(rund(hx + .2, hz + .2, .9)).rotateX(-Math.PI / 2), filzMat); r.position.set(0, .1, z); f.position.set(0, .06, z); r.castShadow = r.receiveShadow = f.receiveShadow = true; g.add(r, f); tablett.add(g); return g; });
{ // Holz auf der Schale: Faser im Weltmaß
  for (const g of schalen) { const u = g.children[0].geometry.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) / 60, u.getY(i) / 60); } }
const messingRing = FELDER.map(({ z, hx, hz }, i) => { const s = rund(hx + .1, hz + .1, .85); s.holes.push(rund(hx - .04, hz - .04, .8, new T.Path())); const m = new T.Mesh(new T.ExtrudeGeometry(s, { depth: .42, bevelEnabled: true, bevelSize: .05, bevelThickness: .05, bevelSegments: 2 }).rotateX(-Math.PI / 2), messingMat); m.position.set(0, .12, z); schalen[i].add(m); return m; });
const bahnen = [0, 1].map(i => { const m = new T.Mesh(new T.ShapeGeometry(rund(4.2, 1.33, .5)).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ transparent: true, opacity: .1, depthWrite: false })); m.position.set(0, .09, bahnZ(i)); tablett.add(m); return m; });
const balken = [0, 1].map(i => { const s = new T.Shape(); s.moveTo(-1, -.24); s.lineTo(.2, -.24); s.lineTo(.2, -.7); s.lineTo(1.1, 0); s.lineTo(.2, .7); s.lineTo(.2, .24); s.lineTo(-1, .24); const m = new T.Mesh(new T.ShapeGeometry(s).rotateX(-Math.PI / 2), new T.MeshBasicMaterial()); m.position.set(0, .7, bahnZ(i)); m.scale.setScalar(.62); tablett.add(m); return m; });
const wGeo = wuerfelGeo(), wuerfel = [0, 1, 2, 3, 4].map(() => { const m = new T.Mesh(wGeo); m.castShadow = m.receiveShadow = true; as.add(m); return m; });
// Verglichen wird Paar für Paar: links Angreifer, rechts Verteidiger, der höchste hinten. Übrige Würfel liegen vorne auf ihrer Seite.
const PX = 1.8, wPlatz = i => V(i < 3 ? -PX : PX, 1.15, bahnZ(i % 3));
const funken = Array.from({ length: 22 }, () => { const m = new T.Mesh(new T.SphereGeometry(.26, 10, 8), new T.MeshBasicMaterial({ transparent: true })); m.visible = false; as.add(m); return m; });
let heer = [[], []], kaempfer = [[], []];
const seite = s => s ? 1 : -1, daempf = (m, k) => [].concat(m.material).forEach(x => x.userData.f ? x.color.copy(x.userData.f).multiplyScalar(k) : x.color.setScalar(k));
function figur(artn, f, s, x, z, k) { const S = skins[skin], m = new T.Mesh(figurGeo(artn, farbe(f), S.metall), figurMat({ envMap: env, envMapIntensity: S.umgebung, emissive: S.leuchten ? farbe(f) : '#000', emissiveIntensity: S.leuchten || 0 }));
  m.castShadow = m.receiveShadow = true; m.position.set(seite(s) * x, 0, z); m.rotation.y = s ? Math.PI : 0; m.scale.setScalar(k); m.userData.art = artn; as.add(m); return m; }
function heerAuf() {
  [...heer, ...kaempfer].flat().forEach(m => as.remove(m)); const fk = art === 'figuren'; schalen.forEach((g, i) => g.visible = i === +breit); heer = [[], []]; kaempfer = [[], []];
  [kampf.A, kampf.B].forEach(({ f, n }, s) => { const k = fk ? Math.min(2, s ? n : n - 1) : 0, rest = n - k;
    for (let i = 0; i < k; i++) kaempfer[s].push(figur(i ? 'soldat' : figurArt(n), f, s, KX, kampfZ(i), breit ? .8 : .74));
    const [lx, lz, kx, kz] = breit ? (fk ? [8.6, -8.4, 6.7, -6.2] : [4.2, -5.6, 7.1, -6.6]) : fk ? [4.6, -12, 1.1, -12.9] : [4.9, -6.4, 1.2, -8.2];
    if (rest > 0) { const L = figur(figurArt(rest), f, s, lx, lz, .7); L.rotation.y += s ? .4 : -.4; heer[s].push(L); }
    for (let i = 0; i < Math.min(5, rest - 1); i++) { const m = figur('soldat', f, s, breit ? kx + (i % 3) * 1.6 + (i > 2 ? .8 : 0) : kx + (i % 2) * 1.65 + (i > 3 ? .8 : 0), kz + (breit ? +(i > 2) : i >> 1) * 1.5, .42); m.rotation.y += s ? .4 : -.4; heer[s].push(m); } });
}
let kleidK = '';
function arenaKleid() { const k = skin + kampf.A.f + kampf.B.f; if (k === kleidK) return; kleidK = k; const S = skins[skin], x = bodCv.getContext('2d'), fa = [farbe(kampf.A.f), farbe(kampf.B.f)], zu = (f, a) => '#' + new T.Color(f).lerp(new T.Color(S.arena[1]), a).getHexString();
  if (S.holz) { x.globalAlpha = 1; for (let i = 0; i < 8; i++) { fa.forEach((f, n) => beize(x, mische(f, ['#1c0a03', '#120602', '#220d04', '#170803'][i * 3 % 4], .5), [n * 800, i * 150, 800, 150], { zug: 900, vx: i * 310, vy: i * 83 })); x.fillStyle = '#160802'; x.fillRect(0, i * 150, 1600, 2.5); }
    fa.forEach((f, i) => { const v = x.createRadialGradient(i ? 1130 : 470, 480, 30, i ? 1130 : 470, 480, 640), c = new T.Color(f), k = a => `rgba(${[c.r, c.g, c.b].map(q => Math.round(Math.pow(q, 1 / 2.2) * 255))},${a})`; v.addColorStop(0, k(.4)); v.addColorStop(1, k(0)); x.save(); x.beginPath(); x.rect(i * 800, 0, 800, 1200); x.clip(); x.globalCompositeOperation = 'overlay'; x.fillStyle = v; x.fillRect(0, 0, 1600, 1200); x.restore(); });
    x.fillStyle = '#d9a441'; x.fillRect(797, 0, 6, 1200); } else {
  x.globalAlpha = 1; x.fillStyle = zu(fa[0], .45); x.fillRect(0, 0, 1600, 1200); x.fillStyle = zu(fa[1], .45); x.beginPath(); x.moveTo(860, 0); x.lineTo(1600, 0); x.lineTo(1600, 1200); x.lineTo(740, 1200); x.fill();
  x.strokeStyle = S.pfeil; x.lineWidth = 5; x.beginPath(); x.moveTo(860, 0); x.lineTo(740, 1200); x.stroke();
  if (skin === 'neon') { x.strokeStyle = '#ffffff22'; x.lineWidth = 1.5; for (let i = 0; i < 1600; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1200); x.moveTo(0, i); x.lineTo(1600, i); x.stroke(); } }
  else { x.globalCompositeOperation = 'soft-light'; x.globalAlpha = .5; x.drawImage(rauschen(), 0, 0, 1600, 1200); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; } }
  bodTex.needsUpdate = true; as.background.set(S.arena[1]); filzMat.color.set(S.arena[0]); schaleMat.map = S.holz ? tischTex : null; schaleMat.needsUpdate = true; messingRing.forEach(m => m.visible = !!S.holz); schaleMat.color.set(S.holz ? '#ffffff' : S.rahmen ? '#7a431f' : skin === 'neon' ? '#29e0ff' : skin === 'schatzkarte' ? '#6b3f20' : '#fff0d4');
  bahnen.forEach(b => b.material.color.set(skin === 'schatzkarte' ? '#3b2010' : '#fff'));
  wuerfel.forEach((w, i) => { [].concat(w.material || []).forEach(m => { m.map?.dispose(); m.dispose(); }); const f = fa[i < 3 ? 0 : 1], c = new T.Color(f); w.material = wuerfelMat(f, .3 * c.r + .6 * c.g + .1 * c.b > (S.holz ? .6 : .33) ? '#1d1226' : '#fff6e4', !!S.leuchten, env); }); }
let aR = null;
function arenaPlatz() { if (!kampf) return; const e = arenaEl, quer = B > H && H < 480, fw = B - rand.rechts, fh = H - Math.max(rand.unten, rand.kampf), gross = maus && B >= 1200 && H >= 640, h = Math.min(fh - (gross ? 28 : 12), gross ? 900 : 640), w = gross ? Math.min(fw - 180, 1400, h * 1.62) : Math.min(fw - 16, 900); Object.assign(e.style, { width: w + 'px', height: h + 'px', left: (fw - w) / 2 + 'px', top: (fh - h) / 2 + 'px' });
  const k = e.querySelector('.akopf').offsetHeight + 3; aR = { x: (fw - w) / 2 + 3, y: H - (fh - h) / 2 - h + 3, w: w - 6, h: h - k - 3, k }; const b = aR.w / aR.h > 1.15; if (b !== breit) { breit = b; if (!kampf.laeuft) heerAuf(); else schalen.forEach((g, i) => g.visible = i === +b); }
  const fuss = quer ? 42 : aR.h > 560 ? 68 : 56, hh = aR.h - fuss, fk = art === 'figuren', wi = .66, R = V(0, Math.cos(wi), Math.sin(wi)); acam.aspect = aR.w / hh; acam.setViewOffset(aR.w, hh, 0, 0, aR.w, aR.h);
  const xw = breit ? (fk ? 9.9 : 9.6) : 6.3, hinten = breit ? (fk ? -9 : -6.4) : fk ? -13 : -8.4, pk = [-1, 1].flatMap(x => [[x * (breit ? 8 : 5.3), 0, breit ? 4.3 : 6.6], [x * xw, fk ? 3.7 : 2.6, hinten], [x * xw, 0, hinten]]).map(p => V(...p)); let d = 40, zz = 1;
  const probe = new T.PerspectiveCamera(30, acam.aspect, 1, 300);
  for (let i = 0; i < 14; i++) { const z = V(0, 1, zz); probe.position.copy(z).addScaledVector(R, d); probe.lookAt(z); probe.updateMatrixWorld(); probe.updateProjectionMatrix(); const q = pk.map(p => p.clone().project(probe)), y0 = Math.min(...q.map(p => p.y)), y1 = Math.max(...q.map(p => p.y)), mx = Math.max(...q.map(p => Math.abs(p.x))); zz -= (y0 + y1) / 2 * d * .27 / Math.cos(wi) * .8; d *= 1 + (Math.max(mx, (y1 - y0) / 2) / .95 - 1) * .8; }
  acam.position.copy(probe.position); acam.quaternion.copy(probe.quaternion); acam.updateMatrixWorld(); acam.updateProjectionMatrix(); neu(); }
function minus(s, z) { const p = V(seite(s) * (art === 'figuren' ? KX + 1.2 : PX), 2.6, z).project(acam), e = document.createElement('b'); e.className = 'minus'; e.textContent = '−1'; e.style.cssText = `left:${(p.x + 1) / 2 * aR.w}px;top:${aR.k + Math.max(34, (1 - p.y) / 2 * aR.h)}px`; arenaEl.append(e); setTimeout(() => e.remove(), 1400); }
const kipp = (m, s, ms) => m && lauf(ms, t => { const e = Math.min(1, t * 1.3) ** 2; m.rotation.x = Math.PI / 2 * e; m.position.y = .5 * e; daempf(m, 1 - .5 * e); });
function stieben(p, farbe) { const v = funken.map((m, i) => { m.visible = true; m.material.color.set(i % 3 ? '#fff3d6' : farbe); const a = i * 2.4; return V(Math.cos(a) * (2 + i % 4), 2.5 + i % 5, Math.sin(a) * (2 + i % 3)); }); lauf(520, t => funken.forEach((m, i) => { m.position.copy(p).addScaledVector(v[i], t * .75); m.position.y -= t * t * 3; m.scale.setScalar(1.2 * (1 - t) + .01); m.material.opacity = 1 - t * t; if (t >= 1) m.visible = false; })); }
const geschosse = [0, 1].map(() => { const m = new T.Mesh(new T.CapsuleGeometry(.1, .5, 4, 10).rotateZ(Math.PI / 2), new T.MeshBasicMaterial({ color: '#ffd98a' })); m.visible = false; as.add(m); return m; });
/** Soldat schießt, Panzer feuert mit Rückstoß, Kampfjet fliegt einen Angriff. Alles nur Show, gewonnen haben die Würfel. */
async function duell(i, sieger, ms) {
  const m = [kaempfer[0][i], kaempfer[1][i]], w = m[sieger], l = m[1 - sieger], sw = seite(sieger), z = kampfZ(i), a = w.userData.art, luft = a === 'jet', panzer = a === 'panzer', hoch = luft ? 2.2 : panzer ? 1.35 : 1.75, dick = panzer ? 2.4 : luft ? 1.4 : 1;
  await lauf(ms * .3, t => { const e = weich(t); w.position.set(sw * (KX + (luft ? 1.4 : -.5) * e), luft ? 1.6 * e : Math.abs(Math.sin(t * Math.PI * 2)) * (panzer ? 0 : .35), z); w.rotation.z = luft ? .16 * e : 0; l.position.x = -sw * (KX - .4 * e); });
  const x1 = w.position.x, y1 = w.position.y;
  await lauf(ms * .3, t => { const r = Math.sin(Math.min(1, t * 2.5) * Math.PI) * (panzer ? .55 : luft ? 0 : .18); w.position.x = x1 + sw * r - (luft ? sw * 2.6 * weich(t) : 0); w.position.y = y1 * (luft ? 1 - .25 * t : 1); w.rotation.z = luft ? .16 : panzer ? -.1 * r : -.25 * r;
    geschosse.forEach((g, n) => { const u = Math.max(0, Math.min(1, t * 1.25 - n * .22)), da = u > 0 && u < 1 && !(panzer && n); g.visible = da; if (!da) return; g.scale.setScalar(dick); g.position.set(sw * (KX - 1.6) + (-sw * (KX - .3) - sw * (KX - 1.6)) * u, hoch + (panzer ? Math.sin(u * Math.PI) * .5 : luft ? -.8 * u : 0), z + (luft ? (n - .5) * .7 : 0)); }); });
  geschosse.forEach(g => g.visible = false); l.userData.raus = true; stieben(V(-sw * (KX - .3), 1.5, z), farbe((sieger ? kampf.A : kampf.B).f)); minus(1 - sieger, z); const x0 = w.position.x, y0 = w.position.y, lx = l.position.x;
  await lauf(ms * .4, t => { const e = 1 - (1 - t) ** 2; l.position.x = lx - sw * .9 * e; l.position.y = Math.sin(Math.min(1, t * 1.1) * Math.PI) * 1.5 + .5 * t; l.rotation.z = -Math.PI / 2 * e; daempf(l, 1 - .5 * t); w.position.x = x0 + (sw * KX - x0) * weich(t); w.position.y = y0 * (1 - weich(t)); w.rotation.z *= 1 - t; });
}
/* Fenster der Arena */
const links = el('div'), rechtsEl = el('div'), erg = el('p', 'erg'), wechsel = el('button', 'wechsel'), arenaEl = el('div', 'arena', el('div', 'akopf', links, wechsel, rechtsEl), erg); arenaEl.hidden = true; erg.setAttribute('role', 'status'); wechsel.type = 'button'; feld.append(arenaEl);
const symb = d => { const v = document.createElementNS(NS, 'svg'), p = document.createElementNS(NS, 'path'); v.setAttribute('viewBox', '0 0 24 24'); v.setAttribute('aria-hidden', 'true'); p.setAttribute('d', d); p.setAttribute('fill-rule', 'evenodd'); v.append(p); return v; };
const WUERFELBILD = 'M6 2h12a4 4 0 0 1 4 4v12a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4V6a4 4 0 0 1 4-4zM7.5 5.7a1.8 1.8 0 1 0 0 3.6 1.8 1.8 0 0 0 0-3.6zM12 10.2a1.8 1.8 0 1 0 0 3.6 1.8 1.8 0 0 0 0-3.6zM16.5 14.7a1.8 1.8 0 1 0 0 3.6 1.8 1.8 0 0 0 0-3.6z', SOLDATBILD = 'M12 1.6C7.4 1.6 4.5 4.6 4.3 8.6H2.8v2.2h18.4V8.6h-1.5C19.5 4.6 16.6 1.6 12 1.6zM6.6 12.2c.2 3 2.3 5 5.4 5s5.2-2 5.4-5zM2.8 22.4c.4-3.4 2.4-4.9 5.2-5.3 1.1.9 2.4 1.5 4 1.5s2.9-.6 4-1.5c2.8.4 4.8 1.9 5.2 5.3z';
function akopf() {
  for (const [e, s] of [[links, kampf.A], [rechtsEl, kampf.B]]) e.replaceChildren(siegel(s.f), el('span', '', el('b', '', s.name), s.ort), el('strong', '', String(s.n)));
  wechsel.replaceChildren(symb(art === 'figuren' ? WUERFELBILD : SOLDATBILD)); wechsel.setAttribute('aria-label', art === 'figuren' ? 'Kampf mit Würfeln zeigen' : 'Kampf mit Figuren zeigen'); wechsel.title = wechsel.getAttribute('aria-label');
}
function ruhe() { heerAuf(); balken.forEach(b => b.visible = false); bahnen.forEach(b => b.material.opacity = .07); wuerfel.forEach(w => { w.visible = false; daempf(w, 1); w.scale.setScalar(1); }); neu(); }

/* Würfel in der Hand: schweben und drehen sich, bis das Ergebnis da ist. Kraft wächst beim Halten und ist nur Show. */
let schweb = null, letzter = null;
/** Hier schüttelt eine Seite ihre Würfel, dort fallen sie hin */
const hand3 = s => V(seite(s) * 2.75, 2.6, feldA().z - .2);
/** Liegende Würfel machen Platz, wenn ein Paar seine Plätze braucht: nächste freie Stelle in der Schale */
function ausweichen(liegt, belegt) { const orte = [], frei = (p, l, m) => l.every(q => Math.hypot(p.x - q.x, p.z - q.z) >= m); const F = feldA(), mx = F.hx - 1.2, mz = F.hz - 1.2; for (let x = -mx; x <= mx + .01; x += mx / 6) for (let z = -mz; z <= mz + .01; z += mz / 6) orte.push(V(x, 1.135, F.z + z));
  // Neben dem Paar in derselben Reihe soll nichts liegen, sonst sieht man nicht, wer gegen wen steht
  const reihe = q => belegt.some(b => Math.abs(b.x) < 2 && Math.abs(q.z - b.z) < 1.9), fest = [...belegt], um = new Map(); for (const i of liegt) { const p = wuerfel[i].position; if (frei(p, belegt, 2.75) && !reihe(p)) fest.push(p); }
  for (const i of liegt) { const p = wuerfel[i].position; if (fest.includes(p)) continue; const o = orte.slice().sort((a, b) => a.distanceToSquared(p) - b.distanceToSquared(p)), z = o.find(q => frei(q, fest, 2.6) && !reihe(q)) ?? o.find(q => frei(q, fest, 2.3)) ?? p.clone(); fest.push(z); um.set(i, z); } return um; }
function schwebSchritt(t) {
  const s = schweb, dt = Math.min(50, t - s.t); s.t = t; s.kraft = Math.min(1, s.halten ? s.kraft + dt / 1800 : s.kraft); s.wink += dt / 1000 * (3 + 9 * s.kraft); const an = Math.min(1, (t - s.t0) / 260), k = s.kraft;
  s.ids.forEach((i, n) => { const w = wuerfel[i], q = hand3(i < 3 ? 0 : 1), a = s.wink + n * Math.PI * 2 / s.ids.length, r0 = 1.25 + .5 * k, c = q, zit = k > .55 ? (k - .55) * .5 : 0;
    w.position.set(c.x + Math.cos(a) * r0 + (Math.random() - .5) * zit, q.y + (1.1 + .9 * k) * an + Math.sin(s.wink * 1.7 + n) * .25 + (Math.random() - .5) * zit, c.z + Math.sin(a) * r0 + (Math.random() - .5) * zit);
    w.quaternion.premultiply(new T.Quaternion().setFromAxisAngle(V(Math.sin(n * 2 + 1), .5, Math.cos(n * 2 + 1)).normalize(), dt / 1000 * (5 + 19 * k))); });
  neu();
}
function laden(seiteNr, anzahl) { if (!kampf || kampf.laeuft) return; ruhe(); erg.replaceChildren(); schweb = { ids: Array.from({ length: anzahl }, (_, i) => seiteNr * 3 + i), kraft: 0, halten: true, wink: 0, t: performance.now(), t0: performance.now() }; schweb.ids.forEach(i => { const w = wuerfel[i]; w.visible = true; w.scale.setScalar(1); w.quaternion.copy(augeOben(1 + i)); }); neu(); }
const loslassen = () => { if (schweb) schweb.halten = false; };
function fallenlassen() { if (!schweb) return; schweb = null; ruhe(); }

const sag = (...x) => erg.replaceChildren(...x);
/** x: {a, d} Augen absteigend. Vorher-Zahlen stehen in kampf.A.n und kampf.B.n */
const AUGEN = { 1: [[0, 0]], 2: [[-1, -1], [1, 1]], 3: [[-1, -1], [0, 0], [1, 1]], 4: [[-1, -1], [1, 1], [-1, 1], [1, -1]], 5: [[-1, -1], [1, 1], [-1, 1], [1, -1], [0, 0]], 6: [[-1, -1], [1, 1], [-1, 1], [1, -1], [-1, 0], [1, 0]] };
function augenBild(n, f, weg) { const e = el('i', 'auge' + (weg ? ' weg' : '')); e.innerHTML = `<svg viewBox="0 0 24 24" role="img" aria-label="${n}"><rect x="1" y="1" width="22" height="22" rx="5" fill="${f}" stroke="#1d1226" stroke-width="1.5"/>${AUGEN[n].map(([x, y]) => `<circle cx="${12 + x * 5.5}" cy="${12 + y * 5.5}" r="2.3" fill="#1d1226"/>`).join('')}</svg>`; return e; }
async function wurf(x, schnell, wieder) {
  const { A, B } = kampf; if (wieder) { A.n = wieder.an; B.n = wieder.dn; x = wieder; }
  const { a, d } = x, fk = art === 'figuren', S = skins[skin], kraft = schweb?.kraft ?? .25; letzter = { a, d, an: A.n, dn: B.n }; kampf.laeuft = true;
  const hand = new Set(schweb?.ids ?? []); schweb = null; sag(); akopf(); if (!hand.size) ruhe();
  const werte = [a[0], a[1], a[2], d[0], d[1]], ids = [0, 1, 2, 3, 4].filter(i => werte[i]), paare = Math.min(a.length, d.length), uebrig = ids.filter(i => i % 3 >= paare), knapp = schnell || ruhig;
  wuerfel.forEach((w, i) => { w.visible = !!werte[i]; if (!werte[i]) return; daempf(w, 1); w.scale.setScalar(1); if (!hand.has(i)) { const s = i < 3 ? 0 : 1, n = i % 3 * 2.1; w.position.copy(hand3(s)).add(V(Math.cos(n) * 1.1, .8, Math.sin(n) * 1.1)); w.quaternion.setFromEuler(new T.Euler(n, i * 1.7, n * 2)); } });
  // Gedreht wird beim Aufreihen nur so weit wie nötig
  const zielQ = i => { const von = wuerfel[i].quaternion, q = augeOben(werte[i]); return [0, 1, 2, 3].map(n => new T.Quaternion().setFromAxisAngle(V(0, 1, 0), n * Math.PI / 2 + (Math.random() - .5) * .12).multiply(q)).sort((x, y) => Math.abs(y.dot(von)) - Math.abs(x.dot(von)))[0]; };
  const restPlatz = i => { const s = i < 3 ? -1 : 1, n = uebrig.indexOf(i), zwei = uebrig.length > 1; return breit ? V(s * 5.7, .9, bahnZ(zwei ? n : 1)) : V(s * (PX + (zwei ? 1.5 - 2.4 * n : 0)), .9, bahnZ(2)); };
  const ruecke = (zuege, ms, hoch) => { const st = zuege.map(([i, z, klein]) => ({ i, z, klein, p: wuerfel[i].position.clone(), q0: wuerfel[i].quaternion.clone(), q: zielQ(i), })); return lauf(ms, t => st.forEach(s => { const w = wuerfel[s.i], m = weich(t); w.position.lerpVectors(s.p, s.z, m); w.position.y += Math.sin(Math.PI * t) * hoch(s); w.quaternion.copy(s.q0).slerp(s.q, m); if (s.klein) { w.scale.setScalar(1 - .22 * m); daempf(w, 1 - .5 * m); } })); };
  if (knapp) await ruecke(ids.map(i => uebrig.includes(i) ? [i, restPlatz(i), true] : [i, wPlatz(i)]), 260, () => 1.5);
  else {
    // Hochwerfen, fallen, aufprallen, abspringen, ausrollen. Dann liegen alle kurz still, bevor verglichen wird.
    const z = (x = 1) => (Math.random() - .5) * 2 * x, f = fall(() => ids.map(i => { const s = i < 3 ? 0 : 1; return { p: wuerfel[i].position.clone(), q: wuerfel[i].quaternion.clone(), v: V(-seite(s) * (4 + 4 * kraft) + z(1.5), 11 + 8 * kraft + z(1.5), z(3.5)), w: V(z(9), z(6), seite(s) * (9 + 9 * kraft) + z(4)) }; }), ids.map(i => werte[i]), feldA(), 2.15, .36);
    await lauf(f.ms, t => ids.forEach((i, n) => f.zeige(t, n, wuerfel[i]))); if (!kampf) return;
    ids.forEach((i, n) => { wuerfel[i].position.copy(f.ende[n].p); wuerfel[i].quaternion.copy(f.ende[n].q); }); neu(); await warte(eile ? 60 : 850);
  }
  let va = 0, vd = 0;
  for (let i = 0; i < paare; i++) { if (!kampf) return; const g = a[i] > d[i], s = g ? 0 : 1;
    if (!knapp) { // dieses Paar rückt zusammen, der Rest macht Platz
      const neuB = [i, 3 + i, ...(i ? [] : uebrig)], belegt = [...Array.from({ length: i + 1 }, (_, j) => [wPlatz(j), wPlatz(3 + j)]).flat(), ...uebrig.map(restPlatz)], um = ausweichen(ids.filter(j => j % 3 > i && j % 3 < paare), belegt);
      await ruecke([...neuB.map(j => uebrig.includes(j) ? [j, restPlatz(j), true] : [j, wPlatz(j)]), ...[...um].map(([j, z]) => [j, z])], eile ? 160 : 620, s => s.i % 3 === i ? 2.4 : .5); if (!kampf) return; await warte(eile ? 30 : 380); if (!kampf) return; }
    g ? vd++ : va++; g ? B.n-- : A.n--;
    if (!schnell) sag(a[i] === d[i] ? `${a[i]} gegen ${d[i]}: Gleichstand schützt ${B.du ? 'dich' : B.name}` : g ? (A.du ? `Deine ${a[i]} schlägt die ${d[i]}` : B.du ? `${a[i]} schlägt deine ${d[i]}` : `${A.name}: ${a[i]} schlägt ${d[i]}`) : B.du ? `Deine ${d[i]} hält gegen die ${a[i]}` : `${B.name} hält mit ${d[i]} gegen ${a[i]}`);
    const pw = [wuerfel[i], wuerfel[3 + i]], lw = pw[1 - s], ww = pw[s]; bahnen.forEach((b, j) => b.material.opacity = j === i ? .34 : .1);
    await lauf(schnell ? 60 : 260, t => pw.forEach(w => { w.scale.setScalar(1 + .14 * weich(t)); w.position.y = 1.15 + .6 * weich(t); }));
    balken[i].visible = true; balken[i].rotation.y = g ? 0 : Math.PI; balken[i].material.color.set(farbe((g ? A : B).f));
    const ab = lauf(schnell ? 100 : 420, t => { daempf(lw, 1 - .62 * t); lw.scale.setScalar(1.14 - .34 * weich(t)); lw.position.y = 1.75 - .85 * weich(t); ww.scale.setScalar(1.14 - .1 * t); ww.position.y = 1.75 - .55 * weich(t); });
    if (fk) await duell(i, s, schnell ? 300 : 1100);
    else { minus(1 - s, bahnZ(i)); const l = heer[1 - s], voll = (s ? A : B).n >= 6 ? l[l.length - 1] : l.pop(); await kipp(voll, 1 - s, schnell ? 100 : 450); if (voll && !l.includes(voll)) l.weg = [...(l.weg || []), voll]; }
    await ab; if (!kampf) return; akopf(); if (!schnell) await warte(eile ? 40 : 350); }
  if (!kampf) return; sag(...[[A, va], [B, vd]].map(([s, v]) => el('span', 'v', siegel(s.f), ...(fk ? (s === A ? a : d).map((n, i) => augenBild(n, farbe(s.f), a[i] && d[i] && (a[i] > d[i]) !== (s === A))) : [`${s.name} `]), v ? '−' + v : '±0'))); bahnen.forEach(b => b.material.opacity = .07); heer.forEach(l => (l.weg || []).forEach(m => as.remove(m)));
  if (B.n < 1) sag(`${B.ort} erobert!`); kampf.laeuft = false; neu();
}
const gleich = (p, q) => p.id === q.id && p.f === q.f && p.name === q.name;
const arena = {
  get offen() { return !!kampf; }, get art() { return art; }, set art(v) { art = v === 'wuerfel' ? 'wuerfel' : 'figuren'; if (kampf && !kampf.laeuft) { schweb = null; akopf(); arenaPlatz(); ruhe(); } },
  /** A, B: {id, f, n, name, ort, du}. Läuft derselbe Kampf schon, werden nur die Zahlen nachgezogen. */
  auf(A, B) { if (kampf && gleich(kampf.A, A) && gleich(kampf.B, B)) { if (!kampf.laeuft && (kampf.A.n !== A.n || kampf.B.n !== B.n)) { kampf.A.n = A.n; kampf.B.n = B.n; akopf(); if (!schweb) ruhe(); } return; }
    kampf = { A: { ...A }, B: { ...B }, laeuft: false }; letzter = null; schweb = null; eile = false; arenaEl.hidden = false; feld.classList.add('imkampf'); sag(); akopf(); arenaKleid(); arenaPlatz(); ruhe(); brettSteht = false; neu(); },
  zu() { if (!kampf) return; kampf = null; schweb = null; eile = false; laeufe.forEach(l => { if (l.arena) { laeufe.delete(l); l.ok(); } }); arenaEl.hidden = true; feld.classList.remove('imkampf'); arenaEl.querySelectorAll('.minus').forEach(e => e.remove()); neu(); },
  wurf: (x, schnell) => kampf ? wurf(x, schnell).finally(() => { eile = false; if (kampf) kampf.laeuft = false; }) : Promise.resolve(), laden, loslassen, fallenlassen,
  sagen(t) { if (kampf && !kampf.laeuft) sag(t); },
  get kraft() { return schweb?.kraft ?? 0; },
  nochmal: () => kampf && letzter ? wurf(null, false, letzter).finally(() => { if (kampf) kampf.laeuft = false; }) : Promise.resolve()
};
arenaEl.addEventListener('click', e => { if (!e.target.closest('.wechsel') && kampf?.laeuft) eile = true; }); // Antippen spult vor
let beimWechsel = () => {}; wechsel.onclick = () => { if (!kampf || kampf.laeuft || schweb) return; arena.art = art === 'figuren' ? 'wuerfel' : 'figuren'; beimWechsel(art, !!letzter); };

/* ---------- Look wechseln ---------- */
function kleid(s) { skin = skins[s] ? s : 'edelholz'; s = skin; brettSteht = false; const S = skins[s]; szene.background = new T.Color(S.grund);
  himmel.intensity = s === 'neon' ? .35 : S.holz ? .5 : .62; sonne.intensity = S.licht; ah.intensity = s === 'neon' ? .35 : .55; al.intensity = s === 'neon' ? .6 : 1.15;
  maleMeer(meerCv, s, karte, P, 1.7); meerTex.needsUpdate = true; const x = tischCv.getContext('2d'); if (s === 'spieltisch') holz(x, 1024, 1024, ['#5a3018', '#2a1208', '#8a5226']); else if (S.holz) for (let i = 0; i < 4; i++) { beize(x, ['#6d3719', '#5f2f15', '#753d1d', '#643216'][i], [0, i * 256, 1024, 256], { zug: 900, vx: i * 230, vy: i * 97 }); x.fillStyle = '#1a0a03'; x.fillRect(0, i * 256, 1024, 2.5); } else if (s === 'schatzkarte') holz(x, 1024, 1024, ['#3b241a', '#1c0f0a', '#573626']); tischTex.needsUpdate = true;
  const h = s === 'spieltisch' || s === 'schatzkarte' || !!S.holz; tischLicht.color.set(S.holz ? '#a08a7c' : '#ffffff'); tischLicht.roughness = S.holz ? .85 : .55; tischLicht.envMapIntensity = S.holz ? .04 : .3; tischLicht.map = tischTex; tischGlatt.color.set(S.grund); tisch.material = h ? tischLicht : tischGlatt; meer.material = h ? meerLicht : meerGlatt; rahmen.visible = !!S.rahmen; // ohne Licht läuft das Meer nahtlos in den Hintergrund
  for (const m of platten.values()) { const k = m.material[0]; k.roughness = .5 + S.rau; k.clearcoat = 0; k.clearcoatRoughness = .28; k.envMapIntensity = .12; k.bumpScale = { edelholz: .05, spieltisch: .35, schatzkarte: .12, klassisch: .1, neon: 0 }[s]; k.emissiveMap = S.leuchten ? landTex : null; k.emissive.set(S.leuchten ? '#fff' : '#000'); k.needsUpdate = true; }
  seitenMat.color.set(S.seite); seitenMat.metalness = S.holz ? .8 : 0; seitenMat.roughness = S.holz ? .34 : .55; seitenMat.emissive.set(S.holz ? '#7a4d12' : '#000'); seitenMat.emissiveIntensity = .55; seitenMat.envMapIntensity = S.holz ? 1.4 : 1; messing.visible = !!S.holz; rahmenMat.color.set(S.holz ? '#ffffff' : '#c98f58'); rahmenMat.roughness = S.holz ? .42 : .75; rahmenMat.clearcoat = S.holz ? .6 : .15; rahmenMat.clearcoatRoughness = S.holz ? .25 : .5; rahmenMat.envMapIntensity = .16; meerLicht.roughness = S.holz ? .85 : .95; meerLicht.envMapIntensity = .06; meerLicht.color.set(S.holz ? '#ffffff' : '#ffffff'); malNamen(); if (gemalt) malen(); for (const g of karte.gebiete) setzeFigur(g.id); for (const k of karte.kontinente) malSchild(k.id); markiere(); if (kampf) { arenaKleid(); akopf(); if (!kampf.laeuft) ruhe(); } neu(); }

/* ---------- Ziehen, Zoomen, Tippen ---------- */
const finger = new Map(), strahl = new T.Raycaster(); let wegstrecke = 0, abst = 0, tippK = () => {}, betontUhr;
bildEl.onpointerdown = e => { if (e.button > 0) return; bildEl.setPointerCapture(e.pointerId); finger.set(e.pointerId, [e.clientX, e.clientY]); if (finger.size === 1) wegstrecke = 0; else wegstrecke = 99; abst = 0; };
bildEl.onpointermove = e => { const a = finger.get(e.pointerId); if (!a || kampf) return; const dx = e.clientX - a[0], dy = e.clientY - a[1]; finger.set(e.pointerId, [e.clientX, e.clientY]); wegstrecke += Math.abs(dx) + Math.abs(dy);
  const k = 2 * halb() * blick.d / H; if (wegstrecke > 8) { blick.x -= dx * k / finger.size; blick.z -= dy * k / Math.cos(NEIG) / finger.size; }
  if (finger.size === 2) { const [p, q] = [...finger.values()], d = Math.hypot(p[0] - q[0], p[1] - q[1]); if (abst && d) blick.d *= abst / d; abst = d; } stelle(); };
bildEl.onpointerup = bildEl.onpointercancel = e => { const da = finger.delete(e.pointerId); abst = 0; if (!da || finger.size || wegstrecke > 8 || kampf || e.type !== 'pointerup') return; const t = treffer(e); if (t.id) return tipp(t.id); if (t.k) { kontinentZeigen(t.k); tippK(t.k); } };
/** Was liegt unter dem Finger oder Mauszeiger? Figuren und Zahlen zählen mit, spielbare Gebiete haben Vorrang. */
function treffer(e) { const q = bildEl.getBoundingClientRect(), x = e.clientX - q.left, y = e.clientY - q.top, d0 = e.pointerType === 'mouse' ? 18 * mass : 27; let nah = d0, id = null;
  const suche = f => { for (const g of karte.gebiete) if (f(g.id)) for (const h of [.4, 3.5]) { const p = welt(g.anker, DICKE + h).project(cam), d = Math.hypot((p.x + 1) / 2 * B - x, (1 - p.y) / 2 * H - y); if (d < nah) { nah = d; id = g.id; } } };
  strahl.setFromCamera(new T.Vector2(x / B * 2 - 1, 1 - y / H * 2), cam); const direkt = strahl.intersectObjects([...platten.values()])[0]?.object.userData.id;
  suche(i => stand[i].n > 0 && nah > 0); if (id && !kann(id)) { if (direkt && kann(direkt)) id = direkt; else { const alt = id; id = null; nah = d0; suche(kann); id ??= alt; } } else if (!id) { if (direkt && kann(direkt)) id = direkt; else { suche(kann); id ??= direkt; } }
  return { id, k: id ? null : strahl.intersectObjects([...schilder.values()])[0]?.object.userData.k.id }; }
/* Maus: Info am Zeiger, spielbare Gebiete leuchten beim Drüberfahren */
const zettel = el('div', 'zettel'); zettel.hidden = true; zettel.setAttribute('aria-hidden', 'true'); feld.append(zettel); let mausE = null, zettelInfo = null;
function mausWeg() { mausE = null; zettel.hidden = true; bildEl.style.cursor = ''; if (schwebtUeber) { schwebtUeber = null; markiere(); } }
function mausHin() { const e = mausE; mausE = null; if (!e) return; if (kampf || finger.size) return mausWeg(); const { id, k } = treffer(e), spielbar = id && kann(id); bildEl.style.cursor = spielbar || k ? 'pointer' : 'grab';
  const neuU = spielbar ? id : null; if (neuU !== schwebtUeber) { schwebtUeber = neuU; markiere(); } const info = zettelInfo?.(id, k); zettel.hidden = !info; if (!info) return;
  zettel.replaceChildren(el('b', '', info[0]), el('span', '', info[1])); const q = bildEl.getBoundingClientRect(), x = e.clientX - q.left, y = e.clientY - q.top, w = zettel.offsetWidth, h = zettel.offsetHeight; zettel.style.transform = `translate(${Math.round(Math.min(B - w - 8, x + 18))}px,${Math.round(y + h + 26 > H ? y - h - 12 : y + 20)}px)`; }
if (maus) { bildEl.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; if (!mausE) requestAnimationFrame(mausHin); mausE = e; }); bildEl.addEventListener('pointerdown', () => { zettel.hidden = true; bildEl.style.cursor = 'grabbing'; }); bildEl.addEventListener('pointerleave', mausWeg); }
bildEl.addEventListener('wheel', e => { e.preventDefault(); if (kampf) return; const q = bildEl.getBoundingClientRect(), n = new T.Vector2((e.clientX - q.left) / B * 2 - 1, 1 - (e.clientY - q.top) / H * 2), ort = () => { strahl.setFromCamera(n, cam); const { origin: o, direction: d } = strahl.ray; return o.clone().addScaledVector(d, -o.y / d.y); }, a = ort(); blick.d *= Math.exp(Math.max(-60, Math.min(60, e.deltaY)) * .003); stelle(); cam.updateMatrixWorld(); const b = ort(); blick.x += a.x - b.x; blick.z += a.z - b.z; stelle(); }, { passive: false });
function kontinentZeigen(id) { clearTimeout(betontUhr); betont = betont === id ? null : id; markiere(); if (betont) betontUhr = setTimeout(() => { betont = null; markiere(); }, 4000); }

/* Unsichtbare Knöpfe für Tastatur und Vorleseprogramme, nur für Gebiete, mit denen gerade etwas geht */
liste.setAttribute('role', 'group'); liste.setAttribute('aria-label', 'Spielbare Gebiete');
const knoepfe = new Map(karte.gebiete.map(g => { const b = el('button'); b.type = 'button'; b.dataset.id = g.id; b.hidden = true; b.onclick = () => tipp(g.id); b.onfocus = () => { if (!b.matches(':focus-visible')) return; fokus = g.id; markiere(); zeigen([g.id]); }; b.onblur = () => { if (fokus) { fokus = null; markiere(); } }; liste.append(b); return [g.id, b]; }));

/* ---------- Bildschleife: malt nur, wenn sich etwas geändert hat ---------- */
let rahmenNr = 0;
function bild(t) { if (!aktiv) return; rahmenNr = requestAnimationFrame(bild);
  if (schweb && kampf) schwebSchritt(t);
  for (const l of [...laeufe]) { const u = Math.min(1, (t - l.t0) / (l.ms * (eile && l.arena ? .3 : 1))); l.f(Math.max(0, u)); neu(); if (u >= 1) { laeufe.delete(l); l.ok(); } }
  if (!schmutzig || !B) return; schmutzig = false;
  // Im Kampf bleibt das fertige Brett stehen, nur die Arena wird neu gezeichnet
  if (!kampf || !brettSteht) { r.setScissorTest(false); r.setViewport(0, 0, B, H); if (schatten) r.shadowMap.needsUpdate = true; r.clear(); r.render(szene, cam); brettSteht = !!kampf; }
  if (kampf && aR) { r.setScissorTest(true); r.setScissor(aR.x, aR.y, aR.w, aR.h); r.setViewport(aR.x, aR.y, aR.w, aR.h); if (schatten) r.shadowMap.needsUpdate = true; r.clearDepth(); r.render(as, acam); } schatten = false; }
// iPhones werfen den Grafikspeicher im Hintergrund gern weg: danach alles neu aufbauen
bildEl.addEventListener('webglcontextlost', e => e.preventDefault());
bildEl.addEventListener('webglcontextrestored', () => { env = new T.PMREMGenerator(r).fromScene(studio, .03).texture; for (const s of [szene, as]) s.traverse(o => [].concat(o.material ?? []).forEach(m => { if (m.envMap) { m.envMap = env; m.needsUpdate = true; } })); kleidK = ''; kleid(skin); });

const beob = new ResizeObserver(groesse);
return {
  svg: feld, arena, zeigen, dreid: true,
  /** Neue Partie: Rückrufe setzen, Auswahl leeren */
  neu(f, fk, fw) { tipp = f; tippK = fk ?? tippK; beimWechsel = fw ?? beimWechsel; arena.zu(); mitte = null; artAlt = ''; von = nach = betont = fokus = null; hell = null; ringZiele = []; },
  look(s) { if (s !== skin || !gemalt) kleid(s); }, get skin() { return skin; },
  raender(u, re, ku = 0) { if (rand.unten === u && rand.rechts === re && rand.kampf === ku) return; rand.unten = u; rand.kampf = ku; rand.rechts = re; if (B > 1) { arenaPlatz(); stelle(); } },
  zoom(f) { blick.d /= f; stelle(); },
  schieben(x, z) { if (kampf) return; blick.x += x * blick.d * .06; blick.z += z * blick.d * .06; stelle(); },
  set info(f) { zettelInfo = f; },
  start() { if (aktiv) return; aktiv = true; beob.observe(feld); groesse(); rahmenNr = requestAnimationFrame(bild); },
  stopp() { aktiv = false; cancelAnimationFrame(rahmenNr); beob.disconnect(); arena.zu(); laeufe.forEach(l => l.ok()); laeufe.clear(); clearTimeout(betontUhr); finger.clear(); mausWeg(); },
  blitz: id => plumps(id), reise,
  malen({ st, ich, farbe: fa, name, kann: k, von: v, nach: n, ziele, waehlt }) {
    kann = k; const anders = [], voll = [];
    for (const g of karte.gebiete) { const x = st.gebiete[g.id], f = x.truppen ? fa(x.sitz) : 'frei', s = stand[g.id], b = knoepfe.get(g.id), ok = k(g.id); if (s.f !== f) voll.push(g.id); if (s.f !== f || s.n !== x.truppen) { s.f = f; s.n = x.truppen; anders.push(g.id); }
      if (b.hidden === ok) b.hidden = !ok; if (ok) { const t = `${g.name}, ${x.sitz == null ? 'frei' : name(x.sitz)}, ${x.truppen} Truppen`; if (b.textContent !== t) b.textContent = t; } }
    if (!gemalt || voll.length > 8) { gemalt = true; malen(); } else voll.forEach(maleGebiet); anders.forEach(setzeFigur); if (voll.length || anders.length) karte.kontinente.forEach(c => malSchild(c.id));
    if (!mitte) { const m = karte.gebiete.filter(g => st.gebiete[g.id].sitz === ich); if (m.length) { const z = m.map(g => welt(g.anker)); mitte = [z.reduce((q, p) => q + p.x, 0) / z.length, z.reduce((q, p) => q + p.z, 0) / z.length]; artAlt = ''; if (aktiv) groesse(); } }
    von = v; nach = n; ringZiele = [...ziele]; hell = waehlt ? new Set([v, ...karte.gebiete.filter(g => k(g.id)).map(g => g.id)]) : null; markiere();
  }
};
}
