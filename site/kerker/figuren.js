/* KERKERZEIT – Materialien, Modelle laden, Posen und Bewegungen.
   Alle Knochen stehen in der Ruhepose achsgleich (Blender-Achsen: x = links der Figur, -y = vorne, z = oben).
   Eine Pose ist deshalb einfach { knochen: [x, y, z] } in Grad: x negativ = Arm/Bein nach vorne, x positiv = Rumpf nach vorne. */
'use strict';
window.KZ = window.KZ || {};
(() => {
const TX = {}, loader = new THREE.TextureLoader();
KZ.uniZeit = { value: 0 };
KZ.fortschritt = () => {};
let offen = 0, fertig = 0;
const zaehl = p => { offen++; KZ.fortschritt(fertig, offen); return p.then(r => { fertig++; KZ.fortschritt(fertig, offen); return r; }); };
function tex(n, farbe) {
  if (TX[n]) return TX[n];
  let ok; const p = new Promise((res, rej) => { ok = res; TX[n] = loader.load('t/' + n + '.webp', res, undefined, () => rej(new Error('Textur ' + n))); });
  zaehl(p); (KZ._warten = KZ._warten || []).push(p);
  const t = TX[n]; t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = KZ.HANDY ? 2 : 8; if (farbe) t.encoding = THREE.sRGBEncoding; return t;
}
KZ.tex = tex;
/* ---------- Materialien ---------- */
const VC = '#include <color_fragment>', EM = '#include <emissivemap_fragment>', AO = '#include <aomap_fragment>';
KZ.material = (name, o = {}) => {
  if (name === 'licht') {
    const m = new THREE.MeshBasicMaterial({ vertexColors: true, skinning: !!o.skin, color: new THREE.Color(1, 1, 1).multiplyScalar(o.hell || 2.6) });
    m.userData.u = o.u; if (o.u) patch(m, o.u, true); return m;
  }
  const q = name === 'glut' ? 'fels' : name, orm = tex(q + '-o');
  const m = new THREE.MeshStandardMaterial({ map: tex(q + '-f', 1), normalMap: tex(q + '-n'), roughnessMap: orm, metalnessMap: orm, metalness: 1, roughness: 1, vertexColors: true, skinning: !!o.skin, normalScale: new THREE.Vector2(1, -1), envMapIntensity: o.env === undefined ? .55 : o.env });
  if (o.lm) { m.lightMap = o.lm; m.lightMapIntensity = o.lmi || 1; m.envMapIntensity = name === 'metall' ? .4 : .08; }
  if (name === 'glut') { m.emissiveMap = tex('glut-e', 1); m.emissive.setRGB(1.5, 1.1, 1.0); }
  patch(m, o.u || { uAmb: { value: new THREE.Color(0, 0, 0) }, uFlash: { value: new THREE.Color(0, 0, 0) }, uDis: { value: 0 }, uSonne: { value: 1 } }, false, name === 'glut'); m.userData.u = o.u; return m;
};
/* fertige Modelle (Vesper, Cantor) bringen eigene Texturen mit */
function eigenes(v, f) { const m = v.clone(); m.skinning = true; m.envMapIntensity = .4; m.color.setScalar(.55); m.emissiveIntensity = 1.3; m.vertexColors = false; m.side = THREE.DoubleSide; m.metalness = Math.min(1, m.metalness); (f.leucht = f.leucht || []).push(m); patch(m, f.u, false); return m; }
function patch(m, u, basic, glut) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    let f = 'uniform vec3 uAmb,uFlash;uniform float uDis,uSonne;varying vec3 vRuhe;\nfloat hsh3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}\nfloat ns3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hsh3(i),hsh3(i+vec3(1,0,0)),f.x),mix(hsh3(i+vec3(0,1,0)),hsh3(i+vec3(1,1,0)),f.x),f.y),mix(mix(hsh3(i+vec3(0,0,1)),hsh3(i+vec3(1,0,1)),f.x),mix(hsh3(i+vec3(0,1,1)),hsh3(i+vec3(1,1,1)),f.x),f.y),f.z);}\n' + s.fragmentShader;
    s.vertexShader = 'varying vec3 vRuhe;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvRuhe=position;');
    f = f.replace(VC, VC + '\nfloat dN=uDis>0.?ns3(vRuhe*26.):1.;if(uDis>0.&&dN<uDis)discard;float gM=1.;\n#ifdef USE_COLOR_ALPHA\ngM=vColor.a;\n#endif\ndiffuseColor.a=1.;');
    if (!basic) {
      f = f.replace(EM, EM + (glut ? '\ntotalEmissiveRadiance*=gM;' : '') + '\ntotalEmissiveRadiance+=uFlash*(.35+diffuseColor.rgb);if(uDis>0.)totalEmissiveRadiance+=(uFlash.g>uFlash.r+.02?vec3(.1,1.1,.9):vec3(3.,1.1,.25))*smoothstep(uDis+.09,uDis,dN);');
      f = f.replace('#include <lights_fragment_begin>', KZ.sonnenTeil('uSonne'));
      f = f.replace(AO, AO + '\nreflectedLight.indirectDiffuse+=uAmb*BRDF_Diffuse_Lambert(material.diffuseColor)*PI;');
    }
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => 'kz' + (basic ? 'b' : 's') + (glut ? 'g' : '');
}
/* ---------- Laden ---------- */
const GL = new THREE.GLTFLoader(); GL.setMeshoptDecoder(MeshoptDecoder);
const VORLAGE = {};
KZ.lade = n => VORLAGE[n] || (VORLAGE[n] = zaehl(fetch('m/' + n + '.glb').then(r => { if (!r.ok) throw new Error('Modell ' + n + ': ' + r.status); return r.arrayBuffer(); }).then(b => new Promise((res, rej) => GL.parse(b, 'm/', res, e => rej(new Error('Modell ' + n + ': ' + (e && e.message))))))));
KZ.uni = () => ({ uAmb: { value: new THREE.Color(.1, .08, .06) }, uFlash: { value: new THREE.Color(0, 0, 0) }, uDis: { value: 0 }, uSonne: { value: 1 } });
const D = Math.PI / 180, _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _e = new THREE.Euler(), _v = new THREE.Vector3(), _v2 = new THREE.Vector3();
/* ---------- Figur: eigenes Skelett, eigene Uniforms ---------- */
class Figur {
  constructor(gltf, name) {
    this.name = name; this.g = new THREE.Group(); this.u = KZ.uni(); this.k = {}; this.cur = {}; this.neu = {}; this.t = 0; this.weg = 0; this.clip = null; this.tr = null;
    const s = THREE.SkeletonUtils.clone(gltf.scene); this.g.add(s); this.s = s;
    s.traverse(o => {
      if (o.isBone) { this.k[o.name] = o; o.userData.p0 = o.position.clone(); o.userData.eltern = o.parent; this.cur[o.name] = [0, 0, 0]; }
      if (o.isMesh) { o.frustumCulled = false; o.castShadow = true; const n = o.material.name; o.material = o.material.map ? eigenes(o.material, this) : KZ.material(n, { skin: o.isSkinnedMesh, u: this.u }); }
    });
    this.arm = {}; for (const n in this.k) if (/^(uarm|farm)/.test(n)) this.arm[n] = -1; // Arme: z positiv = nach außen (rechts) gedacht
    this.root = this.k.root; this.bl = Object.keys(this.k); this.rootZ = 0; this.hoehe = 0;
  }
  /* Pose anwenden: weich zum Ziel */
  setze(P, k = 1) {
    for (const n of this.bl) { if (n === 'root') continue; const c = this.cur[n], z = P[n]; for (let i = 0; i < 3; i++) c[i] += ((z ? z[i] : 0) - c[i]) * k; this.k[n].quaternion.setFromEuler(_e.set(c[0] * D, c[1] * D, c[2] * D * (this.arm[n] || 1), 'ZYX')); }
    const h = this.k.pelvis || this.k.body; if (h) { const p = P._h || [0, 0, 0], u = h.userData; u.h = u.h || [0, 0, 0]; for (let i = 0; i < 3; i++) u.h[i] += (p[i] - u.h[i]) * k; h.position.set(u.p0.x + u.h[0], u.p0.y + u.h[1], u.p0.z + u.h[2]); }
  }
  spiele(c, tempo = 1) { this.clip = { c, t: 0, tempo, w: 0 }; }
  /* Knochen als lose Teile: jedes fliegt für sich */
  zerfall(stoss, kraft = 1) {
    this.g.updateMatrixWorld(true); const inv = _m.copy(this.root.parent.matrixWorld).invert(); this.tr = [];
    const L = this.bl.filter(n => n !== 'root').map(n => ({ b: this.k[n], p: this.k[n].getWorldPosition(new THREE.Vector3()), q: this.k[n].getWorldQuaternion(new THREE.Quaternion()) }));
    const pq = this.root.parent.getWorldQuaternion(new THREE.Quaternion());
    for (const o of L) { this.root.parent.add(o.b); o.v = new THREE.Vector3((Math.random() - .5) * 2.4 * kraft + stoss.x * (1 + Math.random()), (1 + Math.random() * 2.6) * kraft, (Math.random() - .5) * 2.4 * kraft + stoss.z * (1 + Math.random())); o.w = new THREE.Vector3(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(13); o.r = .05 * kraft; this.tr.push(o); }
    this.trM = inv.clone(); this.trQ = pq.invert();
  }
  truemmer(dt) {
    for (const o of this.tr) {
      if (o.ruh) continue; o.v.y -= 15 * dt; o.p.addScaledVector(o.v, dt); const f = (this.boden || 0) + o.r;
      if (o.p.y < f) { o.p.y = f; if (Math.abs(o.v.y) < .8 && o.v.lengthSq() < 1.2) { o.ruh = 1; } o.v.y *= -.34; o.v.x *= .6; o.v.z *= .6; o.w.multiplyScalar(.5); }
      const l = o.w.length(); if (l > .01) o.q.premultiply(_q.setFromAxisAngle(_v.copy(o.w).divideScalar(l), l * dt));
      o.b.position.copy(o.p).applyMatrix4(this.trM); o.b.quaternion.copy(o.q).premultiply(this.trQ);
    }
  }
  zurueck() {
    this.tr = null; for (const n of this.bl) { const b = this.k[n]; b.userData.eltern.add(b); b.position.copy(b.userData.p0); b.quaternion.identity(); this.cur[n] = [0, 0, 0]; b.userData.h = null; } if (this.root) this.root.rotation.set(-Math.PI / 2, 0, 0);
    this.u.uDis.value = 0; this.u.uFlash.value.setRGB(0, 0, 0); this.clip = null; this.einzugZ = this.vollZ = this.blasZ = this.luftZ = this.einzug = this.voll = this.blas = 0; this.t = Math.random() * 9; this.weg = Math.random() * 9;
  }
}
const _m = new THREE.Matrix4();
KZ.Figur = Figur;
/* ---------- Bewegungen ---------- */
const add = (P, n, x, y = 0, z = 0) => { const a = P[n] || (P[n] = [0, 0, 0]); a[0] += x; a[1] += y; a[2] += z; };
const sm = t => t * t * (3 - 2 * t);
/* Clip: [[zeit, pose, 'h'?], ...]; dazwischen weich */
function clipPose(c, t) {
  const K = c.k; let i = 0; while (i < K.length - 1 && K[i + 1][0] <= t) i++;
  if (i >= K.length - 1) return K[K.length - 1][1];
  const a = K[i][1], b = K[i + 1][1]; let f = (t - K[i][0]) / (K[i + 1][0] - K[i][0]); f = K[i + 1][2] === 'hart' ? f * f * f : sm(f); const R = {};
  for (const n of new Set([...Object.keys(a), ...Object.keys(b)])) { const x = a[n] || N0, y = b[n] || N0; R[n] = [x[0] + (y[0] - x[0]) * f, x[1] + (y[1] - x[1]) * f, x[2] + (y[2] - x[2]) * f]; } return R;
}
const N0 = [0, 0, 0];
/* Gehen/Rennen für Zweibeiner. o: Stil */
const H1 = { uarmR: [-28, 0, 8], farmR: [-62, 0, 0], uarmL: [-14, 0, -8], farmL: [-38, 0, 0] }, H2 = { uarmR: [-14, 0, 8], farmR: [-34, 0, 0], uarmL: [-10, 0, -8], farmL: [-22, 0, 0] };
const STIL = {
  strohwart: { schritt: 1.25, bein: 30, knie: 30, arm: 18, vor: 6, halt: Object.assign({ head: [-4, 0, 0] }, H1), wackel: 9, umh: 1 },
  fledder: { schritt: 1.5, bein: 40, knie: 62, arm: 34, vor: 16, halt: { uarmR: [-30, 0, 10], farmR: [-24, 0, 0], uarmL: [-30, 0, -10], farmL: [-24, 0, 0], head: [-26, 0, 0] }, wackel: 9 },
  raubritter: { schritt: 1.3, bein: 26, knie: 40, arm: 8, vor: 4, halt: { uarmR: [-24, 0, 6], farmR: [-60, 0, 0], uarmL: [-14, 0, -8], farmL: [-52, 0, 0] }, wackel: 3, umh: 1 },
  eulmagus: { schritt: 1.1, bein: 16, knie: 22, arm: 5, vor: 3, halt: { uarmR: [-30, 0, 4], farmR: [-46, 0, 0], uarmL: [-26, 0, -12], farmL: [-58, 0, 12] }, wackel: 3, umh: 1 },
  pilzling: { schritt: .7, bein: 34, knie: 30, arm: 26, vor: 2, halt: H2, wackel: 16 },
  wurzelschrat: { schritt: 1.9, bein: 24, knie: 30, arm: 20, vor: 10, halt: { uarmR: [-10, 0, 6], farmR: [-20, 0, 0], uarmL: [-10, 0, -6], farmL: [-20, 0, 0] }, wackel: 8 },
  corvin: { schritt: 2.3, bein: 25, knie: 40, arm: 9, vor: 4, halt: { uarmR: [-16, 0, 10], farmR: [-46, 0, 0], uarmL: [-12, 0, -12], farmL: [-34, 0, 0], head: [6, 0, 0] }, wackel: 4, umh: 1 },
  grollgar: { schritt: 2.6, bein: 26, knie: 34, arm: 20, vor: 9, halt: { uarmR: [-8, 0, 4], farmR: [-20, 0, 0], uarmL: [-8, 0, -4], farmL: [-20, 0, 0] }, wackel: 7 },
  atropos: { schritt: 2.5, bein: 27, knie: 42, arm: 12, vor: 7, halt: { uarmR: [-14, 0, 14], farmR: [-44, 0, 0], uarmL: [-14, 0, -14], farmL: [-44, 0, 8], head: [6, 0, 0] }, wackel: 5 },
  torvald: { schritt: .92, bein: 24, knie: 30, arm: 9, vor: 2, halt: { uarmR: [-6, 0, 6], farmR: [-14, 0, 0], uarmL: [4, 0, -4], farmL: [-8, 0, 0] }, wackel: 10 },
  artur: { schritt: 1.5, bein: 32, knie: 52, arm: 16, vor: 5, halt: { uarmR: [-16, 0, 8], farmR: [-40, 0, 0], uarmL: [-6, 0, -8], farmL: [-22, 0, 0], head: [2, 0, 0] }, wackel: 4, umh: 1 },
  mollymann: { schritt: 1.4, bein: 30, knie: 50, arm: 15, vor: 6, halt: { uarmR: [-26, 0, 10], farmR: [-44, 0, 0], uarmL: [-10, 0, -10], farmL: [-34, 0, 0] }, wackel: 6, umh: 1 },
  fokuhila: { schritt: 1.5, bein: 30, knie: 48, arm: 12, vor: 5, halt: { uarmR: [-12, 0, 10], farmR: [-26, 0, 0], uarmL: [-4, 0, -12], farmL: [-24, 0, 0] }, wackel: 7, umh: 1 },
  nille: { schritt: 1.6, bein: 38, knie: 66, arm: 14, vor: 13, halt: { uarmR: [-6, 0, 16], farmR: [-62, 0, 0], uarmL: [-6, 0, -16], farmL: [-62, 0, 0], head: [-10, 0, 0] }, wackel: 5, umh: 1 },
  don: { schritt: 1.3, bein: 26, knie: 40, arm: 14, vor: 3, halt: H2, wackel: 4, umh: 1 }
};
for (const n of ['koenig', 'kraeuterkoenig', 'marwin', 'allan']) STIL[n] = STIL.don;
function zweibein(f, v, dt) {
  const s = STIL[f.name] || STIL.don, P = {}; f.weg += v * dt / s.schritt * Math.PI; const a = Math.min(1, v / (s.schritt * 1.3)), ph = f.weg, S = Math.sin(ph), C = Math.cos(ph), at = Math.sin(f.t * 1.9), H = f.g.scale.x;
  for (const n in s.halt) add(P, n, ...s.halt[n]);
  for (const [q, g] of [['L', 1], ['R', -1]]) {
    const x = S * g, l = Math.max(0, C * g);
    add(P, 'thigh' + q, -s.bein * x * a - s.knie * .28 * l * a - (1 - a) * 6, 0, 0); add(P, 'shin' + q, (s.knie * l + 9) * a + (1 - a) * 11); add(P, 'foot' + q, (-7 * l + 12 * Math.max(0, -x)) * a - (1 - a) * 5);
    add(P, 'uarm' + q, s.arm * x * a + at * 1.6, 0, 0); add(P, 'farm' + q, -Math.max(0, -x) * s.arm * .5 * a);
  }
  add(P, 'pelvis', 0, S * s.wackel * .5 * a, S * 7 * a); add(P, 'spine', s.vor * (.4 + a * .6) + at * .8, -S * s.wackel * .6 * a, -S * 6 * a); add(P, 'chest', s.vor * .5 + at * 1.4, 0, -S * 6 * a); add(P, 'head', -s.vor * .8 - at, 0, S * 4 * a);
  P._h = [0, 0, (-Math.abs(S) * .035 + .012) * a * s.schritt * .8 + at * .006 - .01];
  if (s.umh) { const w = Math.min(34, v * 7); add(P, 'cape1', w * .55 + at * 2, 0, 0); add(P, 'cape2', w * .4 + Math.sin(f.t * 2.3) * (2 + w * .16), 0, 0); add(P, 'cape3', w * .3 + Math.sin(f.t * 2.9 + 1) * (3 + w * .2), 0, 0); }
  if (f.name === 'atropos') {
    const fl = f.flug || 0, w = Math.sin(f.t * (3 + fl * 6)); for (const [q, g] of [['L', 1], ['R', -1]]) { add(P, 'wa' + q, 0, g * (-8 + w * (5 + fl * 26)), g * (24 - fl * 24)); add(P, 'wb' + q, 0, g * (18 + w * (6 + fl * 22) - fl * 16), g * (30 - fl * 30)); add(P, 'wc' + q, 0, g * (26 - fl * 24 + w * 8), 0); }
    for (let i = 0; i < 4; i++) add(P, 'tail' + i, Math.sin(f.t * 1.6 - i * .7) * 7 - 5, 0, Math.sin(f.t * 1.25 - i * .8) * 15);
    if (fl) { add(P, 'thighL', 30 * fl); add(P, 'thighR', 22 * fl); add(P, 'shinL', 34 * fl); add(P, 'shinR', 44 * fl); }
  }
  if (f.k.schwanz) { add(P, 'schwanz', -8 - 12 * a + at * 3, 0, Math.sin(f.t * 1.7) * 10 + S * 12 * a); add(P, 'schwanz2', -6, 0, Math.sin(f.t * 1.7 - .8) * 14 + C * 10 * a); }
  if (f.rede > 0) { f.rede -= dt; add(P, 'jaw', 5 + 9 * Math.abs(Math.sin(f.t * 9) * Math.sin(f.t * 3.1))); add(P, 'head', Math.sin(f.t * 2.3) * 4, 0, Math.sin(f.t * 1.4) * 6); add(P, 'farmR', -26 - 14 * Math.sin(f.t * 2.1)); add(P, 'uarmR', -16, 0, 6); } else if (f.k.jaw && !f.g.userData.mensch) add(P, 'jaw', 4 + Math.max(0, Math.sin(f.t * 2.7)) * 6);
  return P;
}
/* Torvald: alter, schwerer Gang. Der Hals wippt nach, Laternen und Tuch schwingen, im Panzer zieht er alles ein */
function schildkroete(f, v, dt) {
  const P = zweibein(f, v, dt), a = Math.min(1, v / 1.2), S = Math.sin(f.weg), C = Math.cos(f.weg), t = f.t, e = f.einzug = (f.einzug || 0) + ((f.einzugZ || 0) - (f.einzug || 0)) * (1 - Math.exp(-dt * (f.einzugZ ? 20 : 10)));
  add(P, 'neck', S * 0 + Math.sin(t * .9) * 2.5 - Math.abs(C) * 7 * a, 0, Math.sin(t * .47) * 7); add(P, 'neck2', Math.sin(t * .9 - .7) * 2 + Math.abs(C) * 6 * a, 0, Math.sin(t * .47 - .5) * 6); add(P, 'head', -Math.sin(t * .9 - 1.2) * 3, 0, Math.sin(t * .47 - .9) * 8); add(P, 'jaw', 3 + Math.max(0, Math.sin(t * .8)) * 3);
  const sw = f.pendel = f.pendel || [0, 0], z = S * 13 * a + Math.sin(t * 1.3) * 3; sw[1] += ((z - sw[0]) * 26 - sw[1] * 2.2) * dt; sw[0] += sw[1] * dt; for (const q of ['L', 'R']) add(P, 'lat' + q, Math.sin(t * 1.7 + (q === 'L')) * 5 - 6 * a, sw[0] * 1.5, 0);
  add(P, 'bart', Math.sin(t * 1.1) * 3 + 9 * a, 0, sw[0] * .6); add(P, 'tuch', -Math.max(S, -S) * 16 * a + Math.sin(t * 1.4) * 2, 0, -S * 4 * a); add(P, 'tuch2', 10 * a + Math.sin(t * 1.2) * 2);
  const k = Math.max(.03, 1 - e * .97); for (const n of ['uarmL', 'uarmR', 'thighL', 'thighR', 'neck']) f.k[n].scale.setScalar(k); f.k.tuch.scale.setScalar(k); f.k.tuch2.scale.setScalar(k); return P;
}
/* Grumm: hüpft statt zu laufen, hockt im Stand, bläht den Kehlsack */
const buckel = (x, a, b) => x <= a || x >= b ? 0 : Math.sin((x - a) / (b - a) * Math.PI);
function kroete(f, v, dt) {
  const P = {}, a = Math.min(1, v / 1.4), t = f.t; f.weg += Math.min(2.5, v / 1.9) * dt; const p = f.weg % 1, luft = Math.max(f.luftZ || 0, buckel(p, .2, .86) * a), duck = Math.max(buckel(p, .84, 1.2) + buckel(p + 1, .84, 1.2), 0) * a, st = Math.max(0, Math.sin((p - .2) / .3 * Math.PI)) * (p > .2 && p < .5 ? 1 : 0) * a, at = Math.sin(t * 1.5);
  const streck = Math.max(st, f.luftZ || 0);
  for (const [q, g] of [['L', 1], ['R', -1]]) { add(P, 'thigh' + q, 52 * streck - 14 * duck + 6 * luft, 0, g * 6 * luft); add(P, 'shin' + q, -46 * streck + 18 * duck + 14 * luft * (1 - streck)); add(P, 'foot' + q, 44 * streck - 6 * duck); add(P, 'uarm' + q, -34 * luft + 12 * duck + at * 2, 0, 10 * luft * (g > 0 ? -1 : 1)); add(P, 'farm' + q, -14 * luft + 10 * duck); add(P, 'hand' + q, 18 * luft); }
  add(P, 'pelvis', 10 * luft - 6 * duck); add(P, 'chest', at * 1.2 - 5 * luft + 8 * duck); add(P, 'head', -10 * luft + 6 * duck + Math.sin(t * .7) * 2, 0, Math.sin(t * .53) * 9 * (1 - a)); add(P, 'spine', at * .8);
  P._h = [0, 0, luft * .24 * (f.luftZ ? .2 : 1) - duck * .11 + at * .006];
  const w = f.federn = f.federn || [0, 0], z = luft * 16 - duck * 18; w[1] += ((z - w[0]) * 60 - w[1] * 5) * dt; w[0] += w[1] * dt; for (let i = 0; i < 3; i++) add(P, 'pf' + i, w[0] * .55 + Math.sin(t * 2 + i) * 1.2, 0, (i - 1) * w[0] * .3); add(P, 'balg', w[0] * .3);
  /* Kehlsack: ruhiges Pumpen, ab und zu ein dicker Quaker, in der Stampfwut voll */
  const zy = (t * .23) % 1, qu = zy > .8 ? Math.abs(Math.sin((zy - .8) / .2 * Math.PI * 3)) : 0, voll = f.voll = (f.voll || 0) + ((f.vollZ || 0) - (f.voll || 0)) * (1 - Math.exp(-dt * 7)), bl = f.blas = (f.blas || 0) + ((f.blasZ || 0) - (f.blas || 0)) * (1 - Math.exp(-dt * 6)), dud = bl * (.5 + .5 * Math.sin(t * 10.1));
  const s = 1 + .07 * Math.sin(t * 5.2) + qu * .42 + dud * .5; f.k.sack.scale.set(s, s * 1.05, s); add(P, 'jaw', qu * 5 + dud * 7); const b = 1 + voll * .17 + voll * .035 * Math.sin(t * 7); f.k.spine.scale.set(b, b, 1 + voll * .03); f.k.chest.scale.set(1 / (1 + (b - 1) * .75), 1 / (1 + (b - 1) * .75), 1); const lg = 1 + bl * .1 * Math.sin(t * 10.1 + 2) + bl * .1; f.k.balg.scale.set(lg, lg, lg); return P;
}
/* Keiler: Trab über Kreuz, im Sturm Galopp */
function vierbein(f, v, dt) {
  const P = {}, a = Math.min(1, v / 1.4), g = Math.max(0, Math.min(1, (v - 4) / 3)); f.weg += v * dt / (1.0 + g * .7) * Math.PI; const t = f.t, B = (n, ph, vo) => { const x = Math.sin(ph) * (30 + 14 * g) * a, l = Math.max(0, Math.cos(ph)) * a; add(P, n[0], -x); add(P, n[1], vo ? l * 48 : -l * 30 + Math.max(0, x) * .5); };
  const p = f.weg; B(['vaL', 'vbL'], p, 1); B(['vaR', 'vbR'], p + Math.PI - g * 2.2, 1); B(['haL', 'hbL'], p + Math.PI + g * .4, 0); B(['haR', 'hbR'], p + g * .4 + g * 2.6, 0);
  add(P, 'pelvis', Math.sin(p) * 5 * g, 0, Math.sin(p) * 3 * a); add(P, 'chest', Math.sin(t * 1.6) * .8 - Math.sin(p) * 4 * g); add(P, 'neck', Math.sin(t * .8) * 4 + 6 * a + 10 * g, 0, Math.sin(t * .5) * 9 * (1 - a)); add(P, 'head', (1 - a) * (9 + Math.sin(t * 1.3) * 7) + Math.sin(p * 2) * 3 * a); add(P, 'tail', Math.sin(t * 5) * 6, 0, Math.sin(t * 7) * 22); add(P, 'jaw', 3 + Math.max(0, Math.sin(t * 2.2)) * 5); P._h = [0, 0, Math.abs(Math.sin(p)) * (.02 + .05 * g) * a]; return P;
}
/* Spinne: acht Beine im Wechselschritt */
const WI = [32, 66, 108, 146], _ax = new THREE.Vector3(), _z = new THREE.Vector3(0, 0, 1);
function spinne(f, v, dt, P) {
  f.weg += v * dt * (f.name === 'spinnling' ? 5.2 : 2.3); const a = Math.min(1, v / 1.2), C = f.clip, at = Math.sin(f.t * 1.7);
  for (let i = 0; i < 4; i++) for (const [q, g] of [['L', 1], ['R', -1]]) {
    const ph = f.weg + (i % 2 ? 0 : Math.PI) + (g > 0 ? 0 : Math.PI), sw = Math.sin(ph) * 17 * a, li = Math.max(0, Math.cos(ph)) * 20 * a, w = WI[i] * D * g; _ax.set(Math.cos(w), Math.sin(w), 0);
    const X = P['bein' + i] || N0, A = f.k['la' + i + q], B = f.k['lb' + i + q], E = f.k['lc' + i + q], hoch = X[0] + li + at * 1.2;
    const k = f.kk || 1, s = A.userData.s || (A.userData.s = [0, 0, 0]); s[0] += (hoch - s[0]) * k; s[1] += (X[1] - li * .55 - at * 1.5 - s[1]) * k; s[2] += (sw * g + X[2] * g - s[2]) * k;
    A.quaternion.setFromAxisAngle(_ax, -s[0] * D).premultiply(_q.setFromAxisAngle(_z, s[2] * D)); B.quaternion.setFromAxisAngle(_ax, -s[1] * D); E.quaternion.setFromAxisAngle(_ax, s[1] * .3 * D);
  }
}
function spinnePose(f, v) {
  const P = {}, at = Math.sin(f.t * 1.7), z = Math.sin(f.t * 9) * 4; add(P, 'abd', at * 3 + 2, 0, Math.sin(f.weg * .5) * 5); add(P, 'fangL', z, 0, 4); add(P, 'fangR', -z, 0, -4); add(P, 'palpL', z * 2, 0, z); add(P, 'palpR', -z * 2, 0, -z); P._h = [0, 0, at * .025]; return P;
}
Figur.prototype.bewege = function (dt, v = 0) {
  this.t += dt; if (this.tr) { this.truemmer(dt); return; }
  const sp = this.k.abd, k = 1 - Math.exp(-dt * (this.steif || 16)); this.kk = k; let P = sp ? spinnePose(this, v) : this.k.vaL ? vierbein(this, v, dt) : this.name === 'torvald' ? schildkroete(this, v, dt) : this.name === 'grumm' ? kroete(this, v, dt) : zweibein(this, v, dt);
  if (this.clip) {
    const c = this.clip; c.t += dt * c.tempo; const Q = clipPose(c.c, c.t), e = c.c.d || c.c.k[c.c.k.length - 1][0], ein = Math.min(1, c.t / .09), aus = c.c.halten ? 1 : Math.max(0, Math.min(1, (e - c.t) / .16)), w = ein * aus;
    for (const n in Q) { const p = P[n] || N0, q = Q[n], s = c.c.plus && n !== '_h' && !c.c.plus.includes(n) ? 0 : 1; P[n] = [p[0] * (1 - w * s) + q[0] * w, p[1] * (1 - w * s) + q[1] * w, p[2] * (1 - w * s) + q[2] * w]; }
    if (c.t >= e && !c.c.halten) this.clip = null;
  }
  this.setze(P, this.clip ? 1 - Math.exp(-dt * (this.flink || 26)) : k); if (sp) spinne(this, v, dt, P);
};
/* ---------- Clips ---------- */
const HOLEN = { uarmR: [-168, 0, 14], farmR: [-52, 0, 0], chest: [-14, 0, -22], spine: [-8, 0, -10], uarmL: [-30, 0, -26], farmL: [-50, 0, 0] }, UNTEN = { uarmR: [-50, 0, -14], farmR: [-6, 0, 0], gripR: [16, 0, 0], chest: [26, 0, 22], spine: [18, 0, 10], uarmL: [18, 0, -30], farmL: [-30, 0, 0] };
const WEIT = { uarmR: [-78, 0, 82], farmR: [-34, 0, 0], gripR: [58, 0, 0], chest: [4, 0, -46], spine: [4, 0, -26], pelvis: [0, 0, -14], uarmL: [-50, 0, -10], farmL: [-60, 0, 0] }, DURCH = { uarmR: [-84, 0, -58], farmR: [-12, 0, 0], gripR: [70, 0, 0], chest: [12, 0, 48], spine: [8, 0, 28], pelvis: [0, 0, 14], uarmL: [26, 0, -34], farmL: [-20, 0, 0] };
const BEIDE = { uarmR: [-172, 0, 10], farmR: [-34, 0, 0], uarmL: [-172, 0, -10], farmL: [-34, 0, 0], chest: [-20, 0, 0], spine: [-16, 0, 0], head: [14, 0, 0], _h: [0, .04, .04] }, WUCHT = { uarmR: [-48, 0, -6], farmR: [-6, 0, 0], uarmL: [-48, 0, 6], farmL: [-6, 0, 0], gripR: [20, 0, 0], chest: [38, 0, 0], spine: [32, 0, 0], head: [-30, 0, 0], thighL: [-46, 0, 0], thighR: [-34, 0, 0], shinL: [66, 0, 0], shinR: [56, 0, 0], _h: [0, -.05, -.2] };
const HOCKE = { thighL: [-62, 0, 0], thighR: [-56, 0, 0], shinL: [92, 0, 0], shinR: [88, 0, 0], footL: [-26, 0, 0], footR: [-26, 0, 0], chest: [22, 0, 0], spine: [22, 0, 0], uarmR: [40, 0, 14], farmR: [-40, 0, 0], uarmL: [40, 0, -14], farmL: [-40, 0, 0], _h: [0, 0, -.34] };
const BRUELL = { uarmR: [-30, 0, 74], farmR: [-60, 0, 0], uarmL: [-30, 0, -74], farmL: [-60, 0, 0], chest: [-22, 0, 0], spine: [-14, 0, 0], head: [-24, 0, 0], jaw: [34, 0, 0] }, WERF = { uarmR: [-70, 0, -8], farmR: [-14, 0, 0], uarmL: [-88, 0, 10], farmL: [-6, 0, 0], chest: [12, 0, 20], spine: [6, 0, 8] };
const BZ = P => ({ uarmL: [P.uarmR[0], 0, P.uarmR[2] * .5 - 10], farmL: [-40, 0, 30], gripR: [60, 0, 0] });
/* zusammengezogen in der Panzer: der Panzer kippt nach vorne, die Öffnung zeigt zum Boden */
const KAPSEL = { pelvis: [18, 0, 0], spine: [24, 0, 0], chest: [26, 0, 0], _h: [0, .16, -1.02] };
const KWEIT = { uarmR: [-34, 0, 74], farmR: [-10, 0, 0], gripR: [-20, 0, 40], chest: [2, 0, -34], spine: [2, 0, -20], pelvis: [0, 0, -10], neck: [0, 0, 26], uarmL: [-30, 0, -20] }, KDURCH = { uarmR: [-58, 0, -40], farmR: [6, 0, 0], gripR: [4, 0, -40], chest: [10, 0, 36], spine: [6, 0, 22], pelvis: [0, 0, 12], neck: [0, 0, -30], uarmL: [30, 0, -30] };
const KHOCH = { uarmR: [-140, 0, 20], farmR: [-40, 0, 0], gripR: [-50, 0, 0], uarmL: [-120, 0, -10], farmL: [-40, 0, 0], chest: [-16, 0, -10], spine: [-10, 0, 0], neck: [14, 0, 0], _h: [0, .04, .05] }, KTIEF = { uarmR: [-44, 0, -12], farmR: [16, 0, 0], gripR: [24, 0, 0], uarmL: [-30, 0, 6], chest: [26, 0, 10], spine: [20, 0, 0], neck: [-26, 0, 0], head: [-10, 0, 0], thighL: [-30, 0, 0], thighR: [-24, 0, 0], shinL: [40, 0, 0], shinR: [36, 0, 0], jaw: [16, 0, 0], _h: [0, -.05, -.12] };
KZ.CLIP = {
  hieb: { k: [[0, {}], [.55, HOLEN], [.72, HOLEN], [.84, UNTEN, 'hart'], [1.05, UNTEN], [1.35, {}]], t: .8 },
  seite: { k: [[0, {}], [.5, WEIT], [.68, WEIT], [.84, DURCH, 'hart'], [1.05, DURCH], [1.35, {}]], t: .78 },
  kralle: { k: [[0, {}], [.34, { uarmR: [-150, 0, 40], farmR: [-40, 0, 0], uarmL: [-150, 0, -40], farmL: [-40, 0, 0], chest: [-24, 0, 0], head: [-10, 0, 0], jaw: [30, 0, 0] }], [.46, { uarmR: [-140, 0, 34], farmR: [-40, 0, 0], uarmL: [-140, 0, -34], farmL: [-40, 0, 0], chest: [-20, 0, 0], jaw: [34, 0, 0] }], [.58, { uarmR: [-48, 0, -30], farmR: [-10, 0, 0], uarmL: [-48, 0, 30], farmL: [-10, 0, 0], chest: [30, 0, 0], jaw: [0, 0, 0] }, 'hart'], [.75, { uarmR: [-30, 0, -20], uarmL: [-30, 0, 20], chest: [20, 0, 0] }], [.95, {}]], t: .54 },
  wurf: { k: [[0, {}], [.55, { uarmR: [-120, 0, 24], farmR: [-60, 0, 0], uarmL: [-110, 0, -40], farmL: [-40, 0, 0], chest: [-12, 0, -18] }], [.8, { uarmR: [-130, 0, 24], farmR: [-60, 0, 0], uarmL: [-126, 0, -40], farmL: [-40, 0, 0], chest: [-16, 0, -20] }], [.92, WERF, 'hart'], [1.15, WERF], [1.4, {}]], t: .9 },
  treffer: { k: [[0, {}], [.07, { chest: [-22, 0, 12], spine: [-10, 0, 6], head: [-18, 0, 10], uarmR: [-10, 0, 30], uarmL: [-10, 0, -30] }], [.34, {}]] },
  sterben: { halten: 1, k: [[0, {}], [.25, { chest: [-26, 0, 10], head: [-30, 0, 0], uarmR: [-40, 0, 60], uarmL: [-40, 0, -60], thighL: [-20, 0, 0], shinL: [50, 0, 0], thighR: [-10, 0, 0], shinR: [50, 0, 0], _h: [0, .05, -.12] }], [.62, { pelvis: [-34, 0, 0], thighL: [-60, 0, 10], shinL: [120, 0, 0], thighR: [-52, 0, -10], shinR: [124, 0, 0], chest: [12, 0, 0], uarmR: [-6, 0, 50], uarmL: [-6, 0, -50], head: [24, 0, 0], _h: [0, .1, -.48] }], [1.0, { pelvis: [-86, 6, 8], thighL: [-14, 0, 14], shinL: [34, 0, 0], thighR: [-30, 0, -10], shinR: [60, 0, 0], chest: [-4, 0, 0], uarmR: [10, 0, 76], farmR: [-30, 0, 0], uarmL: [10, 0, -70], farmL: [-20, 0, 0], head: [-10, 20, 0], _h: [0, .5, -.8] }, 'hart']] },
  auf: { k: [[0, HOCKE], [.5, HOCKE], [1.1, {}]] },
  spalter: { k: [[0, {}], [.7, BEIDE], [.98, BEIDE], [1.12, WUCHT, 'hart'], [1.55, WUCHT], [1.95, {}]], t: 1.1 },
  sprung: { k: [[0, {}], [.55, HOCKE], [.72, HOCKE], [.86, Object.assign({}, BEIDE, { thighL: [-40, 0, 0], shinL: [70, 0, 0], thighR: [-10, 0, 0], shinR: [60, 0, 0] })], [1.3, Object.assign({}, BEIDE, { thighL: [-50, 0, 0], shinL: [60, 0, 0], thighR: [-20, 0, 0], shinR: [50, 0, 0] })], [1.42, WUCHT, 'hart'], [1.95, WUCHT], [2.35, {}]], t: 1.42 },
  bruell: { k: [[0, {}], [.4, BRUELL], [1.3, BRUELL], [1.7, {}]], t: .5 },
  schlagab: { k: [[0, {}], [.45, WEIT], [.62, WEIT], [.76, DURCH, 'hart'], [.98, DURCH], [1.2, HOLEN], [1.36, HOLEN], [1.48, UNTEN, 'hart'], [1.8, UNTEN], [2.1, {}]], t: .72 },
  faust: { k: [[0, {}], [.75, Object.assign({}, BEIDE, { uarmR: [-165, 0, 16], uarmL: [-165, 0, -16] })], [1.05, Object.assign({}, BEIDE, { uarmR: [-170, 0, 16], uarmL: [-170, 0, -16] })], [1.17, { uarmR: [-62, 0, -4], farmR: [0, 0, 0], uarmL: [-62, 0, 4], farmL: [0, 0, 0], chest: [44, 0, 0], spine: [30, 0, 0], head: [-34, 0, 0], thighL: [-40, 0, 0], thighR: [-40, 0, 0], shinL: [50, 0, 0], shinR: [50, 0, 0], _h: [0, -.05, -.12] }, 'hart'], [1.7, { uarmR: [-62, 0, -4], uarmL: [-62, 0, 4], chest: [44, 0, 0], spine: [30, 0, 0], head: [-34, 0, 0], thighL: [-40, 0, 0], thighR: [-40, 0, 0], shinL: [50, 0, 0], shinR: [50, 0, 0], _h: [0, -.05, -.12] }], [2.1, {}]], t: 1.15 },
  heben: { k: [[0, {}], [.5, { uarmR: [-40, 0, 0], uarmL: [-40, 0, 0], chest: [44, 0, 0], spine: [36, 0, 0], thighL: [-40, 0, 0], thighR: [-40, 0, 0], shinL: [60, 0, 0], shinR: [60, 0, 0], _h: [0, 0, -.16] }], [.9, Object.assign({}, BEIDE, { uarmR: [-176, 0, 4], uarmL: [-176, 0, -4] })], [1.2, Object.assign({}, BEIDE, { uarmR: [-180, 0, 4], uarmL: [-180, 0, -4] })], [1.34, { uarmR: [-70, 0, 0], uarmL: [-70, 0, 0], chest: [26, 0, 0], spine: [16, 0, 0] }, 'hart'], [1.6, { uarmR: [-50, 0, 0], uarmL: [-50, 0, 0], chest: [20, 0, 0] }], [1.95, {}]], t: 1.32 },
  ansturm: { k: [[0, {}], [.6, { chest: [34, 0, 0], spine: [24, 0, 0], head: [-34, 0, 0], uarmR: [40, 0, 14], uarmL: [40, 0, -14] }], [2.2, { chest: [40, 0, 0], spine: [26, 0, 0], head: [-38, 0, 0], uarmR: [54, 0, 14], uarmL: [54, 0, -14] }], [2.7, {}]], t: .75, plus: [] },
  odem: { k: [[0, {}], [.6, { chest: [-30, 0, 0], spine: [-16, 0, 0], head: [-30, 0, 0], jaw: [10, 0, 0], uarmR: [20, 0, 40], uarmL: [20, 0, -40] }], [.85, { chest: [18, 0, 0], spine: [14, 0, 0], head: [-6, 0, 0], jaw: [44, 0, 0], uarmR: [30, 0, 50], uarmL: [30, 0, -50] }], [2.7, { chest: [22, 0, 0], spine: [14, 0, 0], head: [-8, 0, 0], jaw: [46, 0, 0], uarmR: [30, 0, 50], uarmL: [30, 0, -50] }], [3.1, {}]], t: .85 },
  beschwoer: { k: [[0, {}], [.6, { uarmR: [-150, 0, 40], farmR: [-20, 0, 0], uarmL: [-150, 0, -40], farmL: [-20, 0, 0], chest: [-18, 0, 0], head: [-20, 0, 0], jaw: [30, 0, 0] }], [1.5, { uarmR: [-164, 0, 34], farmR: [-10, 0, 0], uarmL: [-164, 0, -34], farmL: [-10, 0, 0], chest: [-22, 0, 0], head: [-26, 0, 0], jaw: [34, 0, 0] }], [1.95, {}]], t: 1.0 },
  biss: { k: [[0, {}], [.5, { body: [-22, 0, 0], bein0: [52, -20, 0], bein1: [10, 0, 0], abd: [16, 0, 0], fangL: [-34, 0, 14], fangR: [-34, 0, -14], _h: [0, .35, .12] }], [.72, { body: [-26, 0, 0], bein0: [58, -24, 0], bein1: [12, 0, 0], abd: [18, 0, 0], fangL: [-40, 0, 16], fangR: [-40, 0, -16], _h: [0, .4, .14] }], [.84, { body: [16, 0, 0], bein0: [-6, 10, 0], fangL: [26, 0, 0], fangR: [26, 0, 0], _h: [0, -.75, -.16] }, 'hart'], [1.1, { body: [10, 0, 0], fangL: [10, 0, 0], fangR: [10, 0, 0], _h: [0, -.4, -.1] }], [1.4, {}]], t: .82 },
  netz: { k: [[0, {}], [.45, { body: [14, 0, 0], abd: [-64, 0, 0], _h: [0, 0, .1] }], [.72, { body: [18, 0, 0], abd: [-92, 0, 0], _h: [0, 0, .14] }], [.84, { body: [10, 0, 0], abd: [-104, 0, 0], _h: [0, -.1, .1] }, 'hart'], [1.2, { abd: [-60, 0, 0] }], [1.5, {}]], t: .82 },
  brut: { k: [[0, {}], [.5, { body: [-16, 0, 0], bein0: [40, 0, 0], abd: [30, 0, 0], _h: [0, .1, -.3] }], [1.4, { body: [-18, 0, 0], bein0: [46, 0, 0], abd: [36, 0, 0], _h: [0, .1, -.36] }], [1.8, {}]], t: .9 },
  spinnsatz: { k: [[0, {}], [.55, { bein0: [22, -24, 0], bein1: [22, -24, 0], bein2: [22, -24, 0], bein3: [22, -24, 0], _h: [0, 0, -.5] }], [.72, { bein0: [24, -26, 0], bein1: [24, -26, 0], bein2: [24, -26, 0], bein3: [24, -26, 0], _h: [0, 0, -.54] }], [.9, { bein0: [-24, 26, 0], bein1: [-20, 26, 0], bein2: [-20, 26, 0], bein3: [-24, 26, 0], _h: [0, 0, .1] }], [1.36, { bein0: [6, 10, 0], bein1: [6, 10, 0], bein2: [6, 10, 0], bein3: [6, 10, 0] }], [1.44, { bein0: [22, -22, 0], bein1: [22, -22, 0], bein2: [22, -22, 0], bein3: [22, -22, 0], _h: [0, 0, -.45] }, 'hart'], [1.9, {}]], t: 1.42 },
  spinnetot: { halten: 1, k: [[0, {}], [.3, { body: [-14, 20, 0], bein0: [30, -10, 0], bein1: [40, -30, 0], bein2: [40, -30, 0], bein3: [30, -20, 0], _h: [0, 0, .2] }], [1.0, { body: [6, 12, 0], abd: [-12, 0, 0], bein0: [34, -96, 0], bein1: [34, -96, 0], bein2: [34, -96, 0], bein3: [34, -96, 0], fangL: [20, 0, 0], fangR: [20, 0, 0], _h: [0, 0, -.72] }, 'hart']] },
  /* Hiebe der Helden: kurz ausholen, durchziehen, zurück */
  hr: { k: [[0, {}], [.11, WEIT], [.24, DURCH, 'hart'], [.36, DURCH], [.56, {}]], t: .2 }, hl: { k: [[0, {}], [.1, Object.assign({}, DURCH, { uarmR: [-96, 0, -62], farmR: [-46, 0, 0] })], [.24, Object.assign({}, WEIT, { farmR: [-10, 0, 0], chest: [8, 0, -40] }), 'hart'], [.36, WEIT], [.56, {}]], t: .2 },
  ho: { k: [[0, {}], [.17, Object.assign({}, HOLEN, { _h: [0, 0, .05] })], [.3, Object.assign({}, UNTEN, { thighL: [-40, 0, 0], shinL: [40, 0, 0], thighR: [14, 0, 0], shinR: [26, 0, 0], _h: [0, -.1, -.13] }), 'hart'], [.46, UNTEN], [.74, {}]], t: .26 },
  links: 0, doppel: { k: [[0, {}], [.14, { uarmR: [-120, 0, 60], farmR: [-60, 0, 0], uarmL: [-120, 0, -60], farmL: [-60, 0, 0], chest: [-14, 0, 0], _h: [0, .04, .04] }], [.26, { uarmR: [-70, 0, -46], farmR: [-6, 0, 0], uarmL: [-70, 0, 46], farmL: [-6, 0, 0], gripR: [50, 0, 0], gripL: [50, 0, 0], chest: [26, 0, 0], spine: [14, 0, 0], thighL: [-40, 0, 0], shinL: [36, 0, 0], thighR: [16, 0, 0], shinR: [26, 0, 0], _h: [0, -.14, -.12] }, 'hart'], [.4, { uarmR: [-60, 0, -50], uarmL: [-60, 0, 50], chest: [22, 0, 0], spine: [12, 0, 0], _h: [0, -.1, -.08] }], [.6, {}]], t: .22 },
  stich: { k: [[0, {}], [.09, { uarmR: [40, 0, 14], farmR: [-100, 0, 0], chest: [0, 0, -34], spine: [0, 0, -16], gripR: [40, 0, 0] }], [.2, { uarmR: [-84, 0, -6], farmR: [-4, 0, 0], gripR: [78, 0, 0], chest: [18, 0, 30], spine: [12, 0, 18], uarmL: [40, 0, -26], thighL: [-54, 0, 0], shinL: [44, 0, 0], thighR: [30, 0, 0], shinR: [14, 0, 0], _h: [0, -.2, -.16] }, 'hart'], [.42, { uarmR: [-80, 0, -6], farmR: [-6, 0, 0], gripR: [76, 0, 0], chest: [16, 0, 26], spine: [12, 0, 16], uarmL: [36, 0, -26], thighL: [-50, 0, 0], shinL: [40, 0, 0], thighR: [28, 0, 0], shinR: [14, 0, 0], _h: [0, -.18, -.14] }], [.62, {}]], t: .18 },
  zauber1: { k: [[0, {}], [.1, { uarmR: [-60, 0, 34], farmR: [-90, 0, 0], chest: [-4, 0, -22] }], [.2, { uarmR: [-86, 0, -8], farmR: [-10, 0, 0], gripR: [30, 0, 0], chest: [10, 0, 20], spine: [6, 0, 8], uarmL: [10, 0, -30] }, 'hart'], [.34, { uarmR: [-80, 0, -6], farmR: [-14, 0, 0], gripR: [28, 0, 0], chest: [8, 0, 16] }], [.52, {}]], t: .15 },
  zauber2: { k: [[0, {}], [.1, { uarmR: [-70, 0, -40], farmR: [-80, 0, 0], chest: [0, 0, 28] }], [.2, { uarmR: [-86, 0, 24], farmR: [-10, 0, 0], gripR: [20, 0, 0], uarmL: [-70, 0, -14], farmL: [-20, 0, 0], chest: [8, 0, -16] }, 'hart'], [.34, { uarmR: [-80, 0, 22], farmR: [-14, 0, 0], uarmL: [-60, 0, -14], chest: [6, 0, -14] }], [.52, {}]], t: .15 },
  stabhoch: { k: [[0, {}], [.18, { uarmR: [-150, 0, 10], farmR: [-20, 0, 0], gripR: [40, 0, 0], uarmL: [-120, 0, -30], farmL: [-30, 0, 0], chest: [-16, 0, 0], head: [-12, 0, 0], jaw: [16, 0, 0], _h: [0, .03, .05] }], [.3, { uarmR: [-54, 0, 0], farmR: [-20, 0, 0], gripR: [-10, 0, 0], uarmL: [-60, 0, -26], chest: [16, 0, 0], spine: [10, 0, 0], jaw: [20, 0, 0], _h: [0, -.05, -.1] }, 'hart'], [.5, { uarmR: [-50, 0, 0], farmR: [-20, 0, 0], uarmL: [-50, 0, -20], chest: [12, 0, 0], spine: [8, 0, 0], _h: [0, -.04, -.08] }], [.75, {}]], t: .28 },
  aushol: { halten: 1, k: [[0, {}], [.3, { uarmR: [-150, 0, 22], farmR: [-60, 0, 0], gripR: [-40, 0, 0], uarmL: [-140, 0, 6], farmL: [-60, 0, 0], chest: [-20, 0, -16], spine: [-12, 0, -8], thighL: [-26, 0, 0], shinL: [30, 0, 0], thighR: [10, 0, 0], shinR: [24, 0, 0], _h: [0, .06, -.05] }]] },
  wirbel: { halten: 1, k: [[0, {}], [.15, { uarmR: [-80, 0, 78], farmR: [-6, 0, 0], gripR: [66, 0, 0], uarmL: [-70, 0, -60], farmL: [-10, 0, 0], chest: [8, 0, 0], head: [-16, 0, 0], jaw: [18, 0, 0], thighL: [-30, 0, 8], shinL: [44, 0, 0], thighR: [-26, 0, -8], shinR: [40, 0, 0], _h: [0, 0, -.14] }]] },
  kopfnuss: { k: [[0, {}], [.36, { neck: [-24, 0, 0], head: [-14, 0, 0], chest: [-10, 0, 0], jaw: [24, 0, 0], _h: [0, .12, .02] }], [.5, { neck: [-26, 0, 0], head: [-16, 0, 0], chest: [-12, 0, 0], jaw: [26, 0, 0], _h: [0, .14, .02] }], [.6, { neck: [26, 0, 16], head: [-30, 0, 20], chest: [8, 0, 0], jaw: [6, 0, 0], _h: [0, -.3, 0] }, 'hart'], [.8, { neck: [-10, 0, 10], head: [-20, 0, 0], _h: [0, -.16, 0] }], [1.0, {}]], t: .58 },
  scharren: { k: [[0, {}], [.2, { neck: [30, 0, 0], head: [10, 0, 0], vaL: [30, 0, 0], vbL: [40, 0, 0] }], [.4, { neck: [32, 0, 0], head: [10, 0, 0], vaL: [-20, 0, 0] }], [.6, { neck: [34, 0, 0], head: [8, 0, 0], vaL: [34, 0, 0], vbL: [40, 0, 0] }], [.85, { neck: [36, 0, 0], head: [6, 0, 0] }], [2.1, { neck: [34, 0, 0], head: [4, 0, 0] }], [2.4, {}]], t: .85, plus: ['neck', 'head'] },
  keilertot: { halten: 1, k: [[0, {}], [.25, { chest: [-14, 0, 0], neck: [-24, 0, 0], jaw: [30, 0, 0], _h: [0, .1, .06] }], [.7, { pelvis: [0, 86, 0], vaL: [-30, 0, 0], vaR: [-10, 0, 0], haL: [24, 0, 0], haR: [6, 0, 0], neck: [-16, 0, 0], jaw: [20, 0, 0], _h: [0, 0, -.36] }, 'hart']] },
  /* Torvald: in den Panzer ducken, rollen, Wucht entladen */
  block: { halten: 1, k: [[0, {}], [.09, KAPSEL]] }, rolle: { halten: 1, k: [[0, {}], [.08, KAPSEL]] },
  laeuten: { k: [[0, KAPSEL], [.12, { spine: [-10, 0, 0], chest: [-16, 0, 0], neck: [-14, 0, 0], uarmR: [-60, 0, 60], uarmL: [-60, 0, -60], jaw: [22, 0, 0], _h: [0, 0, .05] }, 'hart'], [.3, { spine: [-6, 0, 0], chest: [-10, 0, 8], uarmR: [-50, 0, 60], uarmL: [-50, 0, -60], jaw: [18, 0, 0] }], [.6, {}]] },
  /* Grumm: Patscher links und rechts, Bauchplatscher, Zunge, Ausspucken, Landung, Stampfwut */
  pr: { k: [[0, {}], [.09, { uarmR: [-40, 0, 62], farmR: [-40, 0, 0], handR: [-30, 0, 0], chest: [-4, 0, -30], spine: [0, 0, -14], head: [0, 0, 24] }], [.2, { uarmR: [-86, 0, -34], farmR: [8, 0, 0], handR: [26, 0, 0], chest: [14, 0, 34], spine: [8, 0, 18], head: [-12, 0, -30], _h: [0, -.12, 0] }, 'hart'], [.3, { uarmR: [-70, 0, -48], chest: [12, 0, 38], spine: [8, 0, 18], head: [-10, 0, -30], _h: [0, -.1, 0] }], [.5, {}]], t: .18 },
  pl: { k: [[0, {}], [.09, { uarmL: [-40, 0, -62], farmL: [-40, 0, 0], handL: [-30, 0, 0], chest: [-4, 0, 30], spine: [0, 0, 14], head: [0, 0, -24] }], [.2, { uarmL: [-86, 0, 34], farmL: [8, 0, 0], handL: [26, 0, 0], chest: [14, 0, -34], spine: [8, 0, -18], head: [-12, 0, 30], _h: [0, -.12, 0] }, 'hart'], [.3, { uarmL: [-70, 0, 48], chest: [12, 0, -38], spine: [8, 0, -18], head: [-10, 0, 30], _h: [0, -.1, 0] }], [.5, {}]], t: .18 },
  bauch: { k: [[0, {}], [.17, { spine: [-14, 0, 0], chest: [-22, 0, 0], head: [-8, 0, 0], uarmR: [-90, 0, 70], uarmL: [-90, 0, -70], thighL: [40, 0, 0], thighR: [40, 0, 0], shinL: [-46, 0, 0], shinR: [-46, 0, 0], footL: [20, 0, 0], footR: [20, 0, 0], _h: [0, .05, .34] }], [.3, { spine: [16, 0, 0], chest: [10, 0, 0], head: [-26, 0, 0], jaw: [16, 0, 0], uarmR: [-30, 0, 78], uarmL: [-30, 0, -78], thighL: [-16, 0, -10], thighR: [-16, 0, 10], shinL: [24, 0, 0], shinR: [24, 0, 0], _h: [0, -.2, -.17] }, 'hart'], [.46, { spine: [14, 0, 0], chest: [8, 0, 0], head: [-20, 0, 0], uarmR: [-24, 0, 70], uarmL: [-24, 0, -70], thighL: [-14, 0, -8], thighR: [-14, 0, 8], shinL: [20, 0, 0], shinR: [20, 0, 0], _h: [0, -.18, -.14] }], [.74, {}]], t: .3 },
  zunge: { k: [[0, {}], [.05, { head: [10, 0, 0], neck: [6, 0, 0], jaw: [10, 0, 0], _h: [0, .06, -.04] }], [.12, { head: [-14, 0, 0], neck: [10, 0, 0], chest: [10, 0, 0], jaw: [40, 0, 0], uarmR: [10, 0, 10], uarmL: [10, 0, -10], _h: [0, -.12, 0] }, 'hart'], [.3, { head: [-14, 0, 0], neck: [10, 0, 0], chest: [10, 0, 0], jaw: [42, 0, 0], _h: [0, -.1, 0] }], [.38, { jaw: [0, 0, 0], head: [8, 0, 0], chest: [-6, 0, 0] }, 'hart'], [.6, {}]], t: .12 },
  spuck: { k: [[0, {}], [.07, { chest: [-16, 0, 0], head: [-14, 0, 0], jaw: [0, 0, 0], _h: [0, .08, .02] }], [.13, { chest: [16, 0, 0], head: [-10, 0, 0], neck: [12, 0, 0], jaw: [46, 0, 0], uarmR: [20, 0, 20], uarmL: [20, 0, -20], _h: [0, -.14, -.02] }, 'hart'], [.3, { chest: [12, 0, 0], head: [-8, 0, 0], jaw: [30, 0, 0], _h: [0, -.1, 0] }], [.5, {}]], t: .1 },
  satz: { k: [[0, { thighL: [-20, 0, 0], thighR: [-20, 0, 0], shinL: [20, 0, 0], shinR: [20, 0, 0], _h: [0, 0, -.12] }], [.12, { thighL: [70, 0, 6], thighR: [70, 0, -6], shinL: [-64, 0, 0], shinR: [-64, 0, 0], footL: [60, 0, 0], footR: [60, 0, 0], pelvis: [26, 0, 0], uarmR: [-70, 0, 20], uarmL: [-70, 0, -20], head: [-26, 0, 0] }, 'hart'], [.6, { thighL: [30, 0, 14], thighR: [30, 0, -14], shinL: [-16, 0, 0], shinR: [-16, 0, 0], footL: [30, 0, 0], footR: [30, 0, 0], pelvis: [4, 0, 0], uarmR: [-96, 0, 50], uarmL: [-96, 0, -50], head: [-10, 0, 0], jaw: [18, 0, 0] }], [1.05, { thighL: [-20, 0, 10], thighR: [-20, 0, -10], shinL: [16, 0, 0], shinR: [16, 0, 0], uarmR: [-60, 0, 60], uarmL: [-60, 0, -60], jaw: [22, 0, 0] }], [1.3, {}]], t: .12 },
  lande: { k: [[0, { spine: [12, 0, 0], chest: [10, 0, 0], head: [-16, 0, 0], jaw: [14, 0, 0], uarmR: [-10, 0, 50], uarmL: [-10, 0, -50], thighL: [-20, 0, -8], thighR: [-20, 0, 8], shinL: [28, 0, 0], shinR: [28, 0, 0], _h: [0, 0, -.2] }], [.14, { spine: [10, 0, 0], chest: [8, 0, 0], uarmR: [-8, 0, 44], uarmL: [-8, 0, -44], thighL: [-16, 0, 0], thighR: [-16, 0, 0], shinL: [22, 0, 0], shinR: [22, 0, 0], _h: [0, 0, -.16] }], [.42, {}]] },
  stampf: { k: [[0, {}], [.3, { chest: [-18, 0, 0], spine: [-10, 0, 0], head: [-14, 0, 0], jaw: [20, 0, 0], uarmR: [-60, 0, 50], farmR: [-60, 0, 0], uarmL: [30, 0, -30], farmL: [-90, 0, 0], _h: [0, 0, .08] }], [.9, { chest: [-14, 0, 0], spine: [-8, 0, 0], head: [-18, 0, 0], jaw: [26, 0, 0], uarmR: [-70, 0, 56], farmR: [-60, 0, 0], uarmL: [36, 0, -30], farmL: [-96, 0, 0], _h: [0, 0, .06] }], [1.3, {}]], t: .3 },
  /* Schwere Hämmer: schwer ausholen, der Kopf der Waffe zieht nach */
  kr: { k: [[0, {}], [.17, KWEIT], [.32, KDURCH, 'hart'], [.46, KDURCH], [.72, {}]], t: .28 }, kl: { k: [[0, {}], [.17, KDURCH], [.32, KWEIT, 'hart'], [.46, KWEIT], [.72, {}]], t: .28 },
  ko: { k: [[0, {}], [.27, KHOCH], [.44, KTIEF, 'hart'], [.62, KTIEF], [.95, {}]], t: .4 },
  rufen: { k: [[0, {}], [.4, { uarmR: [-150, 0, 34], farmR: [-20, 0, 0], uarmL: [-130, 0, -40], farmL: [-30, 0, 0], chest: [-20, 0, 0], head: [-22, 0, 0] }], [1.1, { uarmR: [-164, 0, 26], farmR: [-8, 0, 0], uarmL: [-140, 0, -40], farmL: [-20, 0, 0], chest: [-24, 0, 0], head: [-26, 0, 0] }], [1.5, {}]], t: .4 },
  jubel: { k: [[0, {}], [.4, { uarmR: [-150, 0, 16], farmR: [-20, 0, 0], chest: [-10, 0, 0], head: [-10, 0, 0] }], [1.3, { uarmR: [-156, 0, 16], farmR: [-16, 0, 0], chest: [-12, 0, 0], head: [-12, 0, 0] }], [1.8, {}]] },
};
KZ.CLIP.spinnsatz.d = 1.9;
/* Spiegelbild einer Bewegung für den linken Arm */
const spiegel = c => Object.assign({}, c, { k: c.k.map(([t, P, h]) => [t, Object.fromEntries(Object.entries(P).map(([n, v]) => n === '_h' ? [n, v] : [/[LR]$/.test(n) ? n.slice(0, -1) + (n.endsWith('L') ? 'R' : 'L') : n, [v[0], -v[1], -v[2]]])), h].filter(x => x !== undefined)) });
KZ.CLIP.links = spiegel(KZ.CLIP.hr);
/* ---------- Fertige Figuren mit eigenen Bewegungen (Vesper, Cantor) ---------- */
/* Jede Bewegung wird in Ober- und Unterkörper geteilt: so läuft die Figur weiter, während sie oben zuschlägt. */
const UNTENK = /^(Root|Wurzel|Hips|Huefte|UpperLeg|LowerLeg|Foot|Toe|Oberschenkel|Unterschenkel|Mittelfuss|Huf_|Schurz|Tuch|Hinterleib|Schoss|Stola)/;
class Fertig extends Figur {
  constructor(gltf, name) {
    super(gltf, name); this.fertig = 1; this.mix = new THREE.AnimationMixer(this.s); this.akt = {}; this.ein = []; this.lauf = 0; this.gang = { Stehen: 1, Gehen: 0, Rennen: 0 };
    for (const a of gltf.animations) { const T = [[], []]; for (const t of a.tracks) { const k = t.name.split('.')[0]; if (/^(Root|Wurzel)$/.test(k) && t.name.endsWith('position')) continue; T[UNTENK.test(k) ? 1 : 0].push(t); } this.akt[a.name] = T.map((t, i) => { const c = this.mix.clipAction(new THREE.AnimationClip(a.name + i, a.duration, t)); c.enabled = true; c.setEffectiveWeight(0); return c; }); this.akt[a.name].d = a.duration; }
    for (const n in this.gang) this.akt[n].forEach(c => c.play());
  }
  /* o: tempo, ab (Startzeit im Clip), bis (Ende), halten (Schleife bis zur nächsten Bewegung) */
  aktion(n, o = {}) { const A = this.akt[n]; if (!A) return; for (const e of this.ein) e.weg = 1; let e = this.ein.find(x => x.n === n); if (!e) this.ein.push(e = { n, w: 0 }); Object.assign(e, { t: o.ab || 0, tempo: o.tempo || 1, bis: o.bis || A.d, halten: o.halten, weg: 0 }); A.forEach(c => c.play()); return e; }
  spiele(c) { if (c === KZ.CLIP.jubel) this.aktion(this.akt.Lockruf ? 'Lockruf' : 'Crescendo_Laden', { tempo: 1 }); }
  bewege(dt, v = 0) {
    this.t += dt; const l = clampN(v / 1.2), g = this.gang, r = clampN((v - 2.2) / 1.6), k = 1 - Math.exp(-dt * 11), kk = 1 - Math.exp(-dt * 24); let sum = 0; this.lauf += (l - this.lauf) * k;
    g.Stehen += (1 - l - g.Stehen) * k; g.Gehen += (l * (1 - r) - g.Gehen) * k; g.Rennen += (l * r - g.Rennen) * k;
    for (const e of this.ein) { e.t += dt * e.tempo; const A = this.akt[e.n]; if (e.halten) { if (e.t > e.bis) e.t = e.ab0 || 0; } else if (e.t > e.bis - .14 * e.tempo) e.weg = 1; e.w += ((e.weg ? 0 : 1) - e.w) * (e.weg ? 1 - Math.exp(-dt * 13) : kk); A.forEach(c => { c.time = Math.min(e.t, A.d - .001); c.timeScale = 0; }); sum += e.w; }
    this.ein = this.ein.filter(e => { if (e.weg && e.w < .02) { this.akt[e.n].forEach(c => { c.setEffectiveWeight(0); c.stop(); }); return false; } return true; }); const n = Math.max(1, sum), oben = 1 - Math.min(1, sum), u = 1 - this.lauf * .92;
    for (const e of this.ein) { const A = this.akt[e.n], w = e.w / n; A[0].enabled = A[1].enabled = true; A[0].setEffectiveWeight(w); A[1].setEffectiveWeight(w * u); } const uw = 1 - Math.min(1, sum) * u, st = this.schritt || 4.1;
    for (const q in g) { const A = this.akt[q]; A[0].setEffectiveWeight(g[q] * oben); A[1].setEffectiveWeight(g[q] * uw); const ts = q === 'Stehen' ? 1 : Math.max(.6, v / (q === 'Rennen' ? st : 1.5)); A.forEach(c => { c.timeScale = ts; }); }
    this.mix.update(dt);
  }
  zurueck() { this.u.uDis.value = 0; this.u.uFlash.value.setRGB(0, 0, 0); for (const e of this.ein) this.akt[e.n].forEach(c => { c.setEffectiveWeight(0); c.stop(); }); this.ein = []; }
}
const clampN = x => Math.max(0, Math.min(1, x)), neueFigur = (g, n) => g.animations && g.animations.length ? new Fertig(g, n) : new Figur(g, n);
/* ---------- Vorrat: gleiche Figuren wiederverwenden ---------- */
const VORRAT = {};
KZ.figur = async n => neueFigur(await KZ.lade(n), n);
KZ.holeFigur = n => { const v = VORRAT[n] || (VORRAT[n] = { frei: [], gltf: null }); const f = v.frei.pop() || neueFigur(v.gltf, n); f.zurueck(); f.g.visible = true; return f; };
KZ.gibZurueck = f => { f.g.visible = false; if (f.g.parent) f.g.parent.remove(f.g); VORRAT[f.name].frei.push(f); };
KZ.da = n => !!(VORRAT[n] && VORRAT[n].gltf);
KZ.bereit = async (n, zahl = 0) => { const g = await KZ.lade(n); (VORRAT[n] = VORRAT[n] || { frei: [] }).gltf = g; while (VORRAT[n].frei.length < zahl) VORRAT[n].frei.push(neueFigur(g, n)); };
KZ.netz = (gltf, name, u) => { const o = gltf.scene.getObjectByName(name), g = new THREE.Group(), c = o.clone(true); g.add(c); c.traverse(m => { if (m.isMesh) { const n = m.material.name; m.material = KZ.material(n, { u }); m.castShadow = true; } }); g.userData.u = u; return g; };
})();
