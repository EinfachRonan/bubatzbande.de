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
    const m = new THREE.MeshBasicMaterial({ vertexColors: true, skinning: !!o.skin, color: new THREE.Color(1, 1, 1).multiplyScalar(o.hell || 1.9) });
    m.userData.u = o.u; if (o.u) patch(m, o.u, true); return m;
  }
  const q = name === 'glut' ? 'fels' : name, orm = tex(q + '-o');
  const m = new THREE.MeshStandardMaterial({ map: tex(q + '-f', 1), normalMap: tex(q + '-n'), roughnessMap: orm, metalnessMap: orm, metalness: 1, roughness: 1, vertexColors: true, skinning: !!o.skin, normalScale: new THREE.Vector2(1, -1), envMapIntensity: o.env === undefined ? .55 : o.env });
  if (o.lm) { m.lightMap = o.lm; m.lightMapIntensity = o.lmi || 1; m.envMapIntensity = name === 'metall' ? .4 : .08; }
  if (name === 'glut') { m.emissiveMap = tex('glut-e', 1); m.emissive.setRGB(1.5, 1.1, 1.0); }
  patch(m, o.u || { uAmb: { value: new THREE.Color(0, 0, 0) }, uFlash: { value: new THREE.Color(0, 0, 0) }, uDis: { value: 0 }, uSonne: { value: 1 } }, false, name === 'glut', !!o.skin && name !== 'glut'); m.userData.u = o.u; return m;
};
/* gebackene Modelle bringen eigene Texturen mit */
function eigenes(v, f) { const m = v.clone(); m.skinning = true; m.envMapIntensity = .4; m.color.setScalar(.55); m.emissiveIntensity = 1.3; m.vertexColors = false; m.side = THREE.DoubleSide; m.metalness = Math.min(1, m.metalness); (f.leucht = f.leucht || []).push(m); for (const t of [m.map, m.normalMap]) if (t) { t.anisotropy = KZ.HANDY ? 2 : 6; t.needsUpdate = true; } patch(m, f.u, false, false, true); return m; }
function patch(m, u, basic, glut, rand) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    let f = 'uniform vec3 uAmb,uFlash;uniform float uDis,uSonne;varying vec3 vRuhe;\nfloat hsh3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}\nfloat ns3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hsh3(i),hsh3(i+vec3(1,0,0)),f.x),mix(hsh3(i+vec3(0,1,0)),hsh3(i+vec3(1,1,0)),f.x),f.y),mix(mix(hsh3(i+vec3(0,0,1)),hsh3(i+vec3(1,0,1)),f.x),mix(hsh3(i+vec3(0,1,1)),hsh3(i+vec3(1,1,1)),f.x),f.y),f.z);}\n' + s.fragmentShader;
    s.vertexShader = 'varying vec3 vRuhe;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvRuhe=position;');
    f = f.replace(VC, VC + '\nfloat dN=uDis>0.?ns3(vRuhe*26.):1.;if(uDis>0.&&dN<uDis)discard;float gM=1.;\n#ifdef USE_COLOR_ALPHA\ngM=vColor.a;\n#endif\ndiffuseColor.a=1.;');
    if (!basic) {
      /* Himmelslicht am Rand der Figur: hebt sie sauber vom Hintergrund ab */
      if (rand) f = f.replace(EM, EM + '\n#if NUM_HEMI_LIGHTS>0\n{float rl=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);vec3 oben=hemisphereLights[0].direction;totalEmissiveRadiance+=hemisphereLights[0].skyColor*(.05+diffuseColor.rgb*.9)*rl*(.25+.75*clamp(dot(normal,oben)*.5+.5,0.,1.))*.55;}\n#endif');
      f = f.replace(EM, EM + (glut ? '\ntotalEmissiveRadiance*=gM;' : '') + '\ntotalEmissiveRadiance+=uFlash*(.35+diffuseColor.rgb);if(uDis>0.)totalEmissiveRadiance+=(uFlash.g>uFlash.r+.02?vec3(.1,1.1,.9):vec3(3.,1.1,.25))*smoothstep(uDis+.09,uDis,dN);');
      f = f.replace('#include <lights_fragment_begin>', KZ.sonnenTeil('uSonne'));
      f = f.replace(AO, AO + '\nreflectedLight.indirectDiffuse+=uAmb*BRDF_Diffuse_Lambert(material.diffuseColor)*PI;');
    }
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => 'kz' + (basic ? 'b' : 's') + (glut ? 'g' : '') + (rand ? 'r' : '');
}
/* ---------- Laden ---------- */
const GL = new THREE.GLTFLoader(); GL.setMeshoptDecoder(MeshoptDecoder);
const VORLAGE = {};
KZ.lade = n => VORLAGE[n] || (VORLAGE[n] = zaehl(fetch('m/' + n + '.glb').then(r => { if (!r.ok) throw new Error('Modell ' + n + ': ' + r.status); return r.arrayBuffer(); }).then(b => new Promise((res, rej) => GL.parse(b, 'm/', res, e => rej(new Error('Modell ' + n + ': ' + (e && e.message))))))));
KZ.uni = () => ({ uAmb: { value: new THREE.Color(.1, .08, .06) }, uFlash: { value: new THREE.Color(0, 0, 0) }, uDis: { value: 0 }, uSonne: { value: 1 } });
/* ---------- Körperbau: große Köpfe und Hände, kurze kräftige Beine. Wird einmal beim Laden in Netz und Skelett eingerechnet ----------
   kopf, hand, fuss, rumpf, waffe: Größe   bein, arm: Länge   dick: Dicke von Armen und Beinen   umh: Länge des Umhangs */
const MENSCH = { kopf: 1.34, bein: .80, dick: 1.12, hand: 1.24, fuss: 1.18 };
const FORM = KZ.FORM = {
  magier: { kopf: 1.17, bein: .90, hand: 1.22, fuss: 1.15, waffe: 1.12 }, assassine: { kopf: 1.36, bein: .82, dick: 1.18, hand: 1.36, fuss: 1.26, waffe: 1.12, umh: .86 }, kaempfer: { kopf: 1.14, bein: .82, dick: 1.10, hand: 1.18, fuss: 1.10, waffe: 1.10, umh: .86 }, tank: { kopf: 1.34, bein: .86, hand: 1.12, fuss: 1.06, waffe: 1.10, umh: .86 },
  koenig: MENSCH, don: MENSCH, kraeuterkoenig: MENSCH, marwin: MENSCH, allan: MENSCH,
  raubritter: { kopf: 1.42, bein: .76, dick: 1.32, hand: 1.45, fuss: 1.35, rumpf: 1.12, waffe: 1.15, umh: .8 }, strohwart: { kopf: 1.36, bein: .78, dick: 1.45, hand: 1.5, fuss: 1.4, rumpf: 1.15, umh: .8 }, fledder: { kopf: 1.42, bein: .72, dick: 1.4, hand: 1.35, fuss: 1.4, rumpf: 1.2 }, frostling: { kopf: 1.35, bein: 1, hand: 1.15 }, glutling: { kopf: 1.35, bein: 1, hand: 1.15 }, glutkoloss: { kopf: 1.35, hand: 1.2 }, wurzelschrat: { kopf: 1.45, bein: .82, dick: 1.12, hand: 1.15 },
  pilzling: { hand: 1.3, fuss: 1.25, dick: 1.2 }, keiler: { kopf: 1.24 }, grollgar: { kopf: 1.45, bein: .85, hand: 1.2 }, corvin: { kopf: 1.45, bein: .84, dick: 1.2, hand: 1.5, waffe: 1.1, umh: .88 }, atropos: { kopf: 1.4, bein: .78, dick: 1.3, hand: 1.3, fuss: 1.25 }, eulmagus: { kopf: 1.45, bein: .80, dick: 1.25, hand: 1.4, waffe: 1.1, umh: .82 } };
function umformen(gltf, name) {
  const o = FORM[name]; if (!o || gltf.geformt) return gltf; gltf.geformt = 1; const g = Object.assign({ kopf: 1, bein: 1, arm: 1, dick: 1, hand: 1, fuss: 1, rumpf: 1, waffe: 1, umh: 1 }, o), W = {}, N = {}, M = [], V3 = THREE.Vector3; let root = null;
  gltf.scene.traverse(b => { if (b.isBone && b.name === 'root') root = b; if (b.isSkinnedMesh) M.push(b); }); if (!root) return gltf;
  const art = n => /^(head|jaw|neck)/.test(n) ? 'kopf' : /^hand/.test(n) ? 'hand' : /^grip/.test(n) ? 'waffe' : /^foot/.test(n) ? 'fuss' : /^(thigh|shin)/.test(n) ? 'bein' : /^(uarm|farm)/.test(n) ? 'arm' : /^cape/.test(n) ? 'umh' : /^(spine|chest)/.test(n) ? 'rumpf' : n;
  const eltern = {}; const lauf = (b, p, q) => { for (const c of b.children) if (c.isBone) { const w = c.position.clone().add(p), l = c.position.clone(), e = art(b.name); if (e === 'kopf') l.multiplyScalar(g.kopf); else if (e === 'bein') l.z *= g.bein; else if (e === 'arm') l.multiplyScalar(g.arm); else if (e === 'hand') l.multiplyScalar(g.hand); else if (e === 'umh') l.z *= g.umh; else if (e === 'rumpf' && !/^(spine|chest|neck)/.test(c.name)) l.x *= g.rumpf; W[c.name] = w; const n = l.clone().add(q); N[c.name] = n; c.position.copy(l); eltern[c.name] = b.name; lauf(c, w, n); } };
  const nu = new V3(); W.root = nu; N.root = nu; lauf(root, nu, nu);
  /* Hüfte so weit absenken, dass die Sohlen wieder am Boden stehen */
  if (W.footL) { const d = N.footL.z - W.footL.z * g.fuss, h = root.children.find(c => c.isBone); h.position.z -= d; for (const n in N) if (n !== 'root') N[n].z -= d; }
  const zahl = a => { const A = a.isInterleavedBufferAttribute ? a.data.array : a.array, f = a.normalized ? 1 / (A instanceof Int16Array ? 32767 : A instanceof Uint16Array ? 65535 : A instanceof Int8Array ? 127 : 255) : 1; return (i, k) => (k === 0 ? a.getX(i) : k === 1 ? a.getY(i) : k === 2 ? a.getZ(i) : a.getW(i)) * f; };
  const fertigG = new Map(), v = new V3(), n = new V3(), s = new V3(), d = new V3(), P = new V3(), Q = new V3(), nm = new THREE.Matrix3();
  for (const m of M) { const B = m.skeleton.bones, I = m.skeleton.boneInverses, A = m.geometry.attributes, F = new THREE.Matrix4().makeTranslation(...W[B[0].name].toArray()).multiply(I[0]); nm.getNormalMatrix(F); let G = fertigG.get(m.geometry);
    if (!G) { G = m.geometry.clone(); fertigG.set(m.geometry, G); const c = A.position.count, po = new Float32Array(c * 3), no = new Float32Array(c * 3), gp = zahl(A.position), gn = zahl(A.normal), gw = zahl(A.skinWeight), AR = B.map(b => art(b.name));
      for (let i = 0; i < c; i++) { v.set(gp(i, 0), gp(i, 1), gp(i, 2)).applyMatrix4(F); n.set(gn(i, 0), gn(i, 1), gn(i, 2)).applyMatrix3(nm).normalize(); P.set(0, 0, 0); Q.set(0, 0, 0); let sum = 0;
        for (let k = 0; k < 4; k++) { const w = gw(i, k); if (w <= 0) continue; const b = [A.skinIndex.getX(i), A.skinIndex.getY(i), A.skinIndex.getZ(i), A.skinIndex.getW(i)][k], e = AR[b], bn = B[b].name; d.copy(v).sub(W[bn]); s.set(1, 1, 1);
          if (e === 'kopf') s.setScalar(bn === 'neck' ? 1 + (g.kopf - 1) * .5 : g.kopf); else if (e === 'hand') s.setScalar(g.hand); else if (e === 'waffe') s.setScalar(g.waffe); else if (e === 'fuss') s.setScalar(g.fuss); else if (e === 'bein') s.set(g.dick, g.dick, g.bein); else if (e === 'arm') s.set(g.dick, g.dick, g.arm); else if (e === 'umh') s.set(1, 1, g.umh); else if (e === 'rumpf') s.set(g.rumpf, g.rumpf, 1); else if (bn === 'pelvis') s.set(1 + (g.rumpf - 1) * .6, 1 + (g.rumpf - 1) * .6, d.z < 0 ? g.bein : 1);
          P.addScaledVector(d.multiply(s).add(N[bn]), w); Q.x += n.x / s.x * w; Q.y += n.y / s.y * w; Q.z += n.z / s.z * w; sum += w; }
        P.multiplyScalar(1 / (sum || 1)); Q.normalize(); po.set([P.x, P.y, P.z], i * 3); no.set([Q.x, Q.y, Q.z], i * 3); }
      G.setAttribute('position', new THREE.BufferAttribute(po, 3)); G.setAttribute('normal', new THREE.BufferAttribute(no, 3)); G.boundingBox = G.boundingSphere = null; }
    m.geometry = G; m.skeleton.boneInverses = B.map(b => new THREE.Matrix4().makeTranslation(-N[b.name].x, -N[b.name].y, -N[b.name].z)); }
  return gltf;
}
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
  spiele(c, tempo = 1) { if (KZ.BEWEG && KZ.BEWEG.kann(this.name)) { c = c.hel || c; if (!c.neu) return; KZ.BEWEG.spiele(this, c, tempo); } this.clip = { c, t: 0, tempo, w: 0 }; }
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
    this.u.uDis.value = 0; this.u.uFlash.value.setRGB(0, 0, 0); this.clip = null; this.B = null; this.ein = null; this.t = Math.random() * 9; this.weg = Math.random() * 9;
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
  tank: { schritt: 1.35, bein: 28, knie: 42, arm: 7, vor: 4, halt: { uarmR: [-12, 0, 10], farmR: [-34, 0, 0], uarmL: [-20, 0, -6], farmL: [-46, 0, 0], gripL: [66, 0, 0] }, wackel: 8 },
  kaempfer: { schritt: 1.5, bein: 32, knie: 52, arm: 12, vor: 6, halt: { uarmR: [-14, 0, 12], farmR: [-34, 0, 0], uarmL: [-4, 0, -12], farmL: [-26, 0, 0], head: [2, 0, 0] }, wackel: 6, umh: 1 },
  assassine: { schritt: 1.6, bein: 38, knie: 66, arm: 14, vor: 13, halt: { uarmR: [-6, 0, 16], farmR: [-62, 0, 0], uarmL: [-6, 0, -16], farmL: [-62, 0, 0], head: [-10, 0, 0] }, wackel: 5, umh: 1 },
  magier: { schritt: 1.4, bein: 28, knie: 46, arm: 13, vor: 5, halt: { uarmR: [-26, 0, 10], farmR: [-44, 0, 0], uarmL: [-10, 0, -10], farmL: [-34, 0, 0] }, wackel: 5, umh: 1 },
  glutling: { schritt: 1.2, bein: 26, knie: 32, arm: 22, vor: 8, halt: { uarmR: [-6, 0, 6], farmR: [-22, 0, 0], uarmL: [-6, 0, -6], farmL: [-22, 0, 0] }, wackel: 11 },
  glutkoloss: { schritt: 2.6, bein: 26, knie: 34, arm: 20, vor: 9, halt: { uarmR: [-8, 0, 4], farmR: [-20, 0, 0], uarmL: [-8, 0, -4], farmL: [-20, 0, 0] }, wackel: 7 },
  don: { schritt: 1.3, bein: 26, knie: 40, arm: 14, vor: 3, halt: H2, wackel: 4, umh: 1 }
};
for (const n of ['koenig', 'kraeuterkoenig', 'marwin', 'allan']) STIL[n] = STIL.don; STIL.frostling = STIL.glutling;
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
  this.t += dt; if (this.tr) { this.truemmer(dt); return; } if (KZ.BEWEG && KZ.BEWEG.kann(this.name)) { KZ.BEWEG.lauf(this, dt, v); return; }
  const sp = this.k.abd, k = 1 - Math.exp(-dt * (this.steif || 16)); this.kk = k; let P = sp ? spinnePose(this, v) : this.k.vaL ? vierbein(this, v, dt) : zweibein(this, v, dt);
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
/* Schildarm: der Griff dreht gegen, damit der Schild immer nach vorne zeigt */
const SA = { uarmL: [-26, 0, -4], farmL: [-54, 0, 0], gripL: [80, 0, 0] }, SV = { uarmL: [-62, 0, 24], farmL: [-46, 0, 0], gripL: [104, 0, 0] };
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
  /* Tank: Streitkolben mit einer Hand, der Schild bleibt oben */
  tr: { k: [[0, {}], [.15, Object.assign({}, WEIT, SA)], [.29, Object.assign({}, DURCH, SA), 'hart'], [.42, Object.assign({}, DURCH, SA)], [.66, {}]], t: .25 },
  tl: { k: [[0, {}], [.15, Object.assign({}, DURCH, SA, { uarmR: [-96, 0, -62], farmR: [-46, 0, 0] })], [.29, Object.assign({}, WEIT, SA, { farmR: [-10, 0, 0], chest: [8, 0, -40] }), 'hart'], [.42, Object.assign({}, WEIT, SA)], [.66, {}]], t: .25 },
  to: { k: [[0, {}], [.24, Object.assign({}, HOLEN, SA, { _h: [0, 0, .05] })], [.38, Object.assign({}, UNTEN, SA, { thighL: [-40, 0, 0], shinL: [40, 0, 0], thighR: [14, 0, 0], shinR: [26, 0, 0], _h: [0, -.1, -.13] }), 'hart'], [.56, Object.assign({}, UNTEN, SA)], [.86, {}]], t: .34 },
  schild: { halten: 1, k: [[0, {}], [.09, Object.assign({}, SV, { chest: [8, 0, 10], spine: [6, 0, 4], uarmR: [16, 0, 20], farmR: [-50, 0, 0], thighL: [-30, 0, 0], shinL: [34, 0, 0], thighR: [6, 0, 0], shinR: [22, 0, 0], _h: [0, 0, -.06] })]] },
  schildstoss: { k: [[0, SV], [.1, { uarmL: [-84, 0, 14], farmL: [-6, 0, 0], gripL: [70, 0, 0], chest: [16, 0, -24], spine: [10, 0, -10], uarmR: [34, 0, 24], farmR: [-40, 0, 0], thighL: [-50, 0, 0], shinL: [40, 0, 0], thighR: [28, 0, 0], shinR: [14, 0, 0], _h: [0, -.18, -.14] }, 'hart'], [.32, { uarmL: [-80, 0, 14], farmL: [-10, 0, 0], gripL: [70, 0, 0], chest: [14, 0, -20], spine: [8, 0, -8], uarmR: [30, 0, 22], thighL: [-44, 0, 0], shinL: [36, 0, 0], thighR: [24, 0, 0], shinR: [14, 0, 0], _h: [0, -.14, -.12] }], [.6, {}]], t: .1 },
  schildsturm: { halten: 1, k: [[0, {}], [.1, { uarmL: [-66, 0, 22], farmL: [-44, 0, 0], gripL: [72, 0, 0], chest: [22, 0, 8], spine: [18, 0, 4], head: [-28, 0, 0], uarmR: [40, 0, 22], farmR: [-50, 0, 0] }]] },
  /* Kämpfer: Sprung mit dem Schwert über dem Kopf, bei der Landung schlägt es ein */
  loewe: { k: [[0, HOCKE], [.16, Object.assign({}, BEIDE, { uarmR: [-150, 0, 16], gripR: [-40, 0, 0], thighL: [-60, 0, 0], shinL: [80, 0, 0], thighR: [14, 0, 0], shinR: [60, 0, 0] })], [.74, Object.assign({}, BEIDE, { uarmR: [-166, 0, 12], gripR: [-46, 0, 0], thighL: [-70, 0, 0], shinL: [70, 0, 0], thighR: [-10, 0, 0], shinR: [70, 0, 0] })], [.9, WUCHT, 'hart'], [1.12, WUCHT], [1.45, {}]], t: .9 },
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
/* ---------- Vorrat: gleiche Figuren wiederverwenden ---------- */
const VORRAT = {};
KZ.figur = async n => new Figur(umformen(await KZ.lade(n), n), n);
KZ.holeFigur = n => { const v = VORRAT[n] || (VORRAT[n] = { frei: [], gltf: null }); const f = v.frei.pop() || new Figur(v.gltf, n); f.zurueck(); f.g.visible = true; return f; };
KZ.gibZurueck = f => { f.g.visible = false; if (f.g.parent) f.g.parent.remove(f.g); VORRAT[f.name].frei.push(f); };
KZ.da = n => !!(VORRAT[n] && VORRAT[n].gltf);
KZ.bereit = async (n, zahl = 0) => { const g = umformen(await KZ.lade(n), n); (VORRAT[n] = VORRAT[n] || { frei: [] }).gltf = g; while (VORRAT[n].frei.length < zahl) VORRAT[n].frei.push(new Figur(g, n)); };
KZ.netz = (gltf, name, u) => { const o = gltf.scene.getObjectByName(name), g = new THREE.Group(), c = o.clone(true); g.add(c); c.traverse(m => { if (m.isMesh) { const n = m.material.name; m.material = KZ.material(n, { u }); m.castShadow = true; } }); g.userData.u = u; return g; };
})();
