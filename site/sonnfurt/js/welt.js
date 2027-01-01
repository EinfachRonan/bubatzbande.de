// Lädt Bauteile, Texturen und Karten und baut daraus Dorf und Level. Bodenschatten sind vorab in Blender eingerechnet.
import * as THREE from 'three';

export const BLICK = .52;                                   // feste Kamerarichtung (Drehung um y)
const SX = Math.sin(BLICK), SZ = Math.cos(BLICK), F = h => new THREE.Color(h);
let saat = 11; const zz = () => (saat = saat * 16807 % 2147483647) / 2147483647, zw = (a, b) => a + (b - a) * zz();
const glatt = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const hash = (x, z) => { const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return s - Math.floor(s); };
const rausch = (x, z) => { const i = Math.floor(x), j = Math.floor(z), u = x - i, v = z - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return (hash(i, j) * (1 - a) + hash(i + 1, j) * a) * (1 - b) + (hash(i, j + 1) * (1 - a) + hash(i + 1, j + 1) * a) * b; };
const roh = b => Uint8Array.from(atob(b), c => c.charCodeAt(0)).buffer;
const leinwand = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
export const scheinBild = () => leinwand(64, 64, g => { const v = g.createRadialGradient(32, 32, 0, 32, 32, 32); v.addColorStop(0, '#fff'); v.addColorStop(.35, 'rgba(255,255,255,.5)'); v.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = v; g.fillRect(0, 0, 64, 64); });
const bildLaden = u => new Promise((ok, nein) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => nein(new Error(u)); i.src = u; });
function pixel(bild, w = bild.width, h = bild.height) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(bild, 0, 0, w, h); return g.getImageData(0, 0, w, h).data; }

let teile, stapel, relief, boeden, bodenRelief, grasBild; const karten = {}, steuer = {};
export async function ladeWelt(fortschritt) {
  let n = 0; const plus = p => p.then(v => (fortschritt(++n / 14), v)), json = u => plus(fetch(u + '?v=0.5').then(r => { if (!r.ok) throw new Error(u); return r.json(); }));
  const [t, dorf, level1, fb, ma, ...rest] = await Promise.all([json('karten/teile.json'), json('karten/dorf.json'), json('karten/level1.json'), ...['stapel.jpg', 'maske.png', 'boden_gras.jpg', 'boden_erde.jpg', 'boden_stein.jpg', 'boden_tot.jpg', 'dorf.png', 'level1.png', 'relief.jpg', 'boden_relief.jpg', 'gras.png'].map(u => plus(bildLaden('karten/' + u)))]);
  Object.assign(karten, { dorf, level1 });
  // 16 Kacheln in einen Texturstapel: alle Bauteile teilen sich ein einziges Material
  const L = 512, b = pixel(ma);
  const zerlege = (bild, L, sp, alpha) => { const a = pixel(bild), zahl = sp * bild.height / L, d = new Uint8Array(L * L * 4 * zahl); for (let k = 0; k < zahl; k++) for (let y = 0; y < L; y++) { const q = ((k / sp | 0) * L + y) * L * sp * 4 + (k % sp) * L * 4, z = (k * L + y) * L * 4; d.set(a.subarray(q, q + L * 4), z); if (alpha) for (let x = 0; x < L * 4; x += 4) d[z + x + 3] = alpha[q + x]; } return d; };
  const reihe = (daten, n, tiefe, farbig = true) => { const t = new THREE.DataArrayTexture(daten, n, n, tiefe); t.format = THREE.RGBAFormat; if (farbig) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t; };
  stapel = reihe(zerlege(fb, L, 4, b), L, 16); relief = reihe(zerlege(rest[6], 384, 4), 384, 16, false); bodenRelief = reihe(zerlege(rest[7], 512, 2), 512, 4, false);
  grasBild = new THREE.Texture(rest[8]); grasBild.colorSpace = THREE.SRGBColorSpace; grasBild.anisotropy = 4; grasBild.needsUpdate = true; const g = new Uint8Array(1024 * 1024 * 16); rest.slice(0, 4).forEach((r, i) => g.set(pixel(r), i * 1024 * 1024 * 4)); boeden = reihe(g, 1024, 4);
  steuer.dorf = rest[4]; steuer.level1 = rest[5];
  teile = {}; const laub = [t.lagen.indexOf('laub'), t.lagen.indexOf('nadel'), t.lagen.indexOf('ranke')];
  for (const [name, q] of Object.entries(t.teile)) { const p = new Uint16Array(roh(q.p)), u = new Uint16Array(roh(q.u)), P = new Float32Array(p.length), U = new Float32Array(u.length); for (let i = 0; i < p.length; i++) P[i] = p[i] / 65535 * q.sp[i % 3] + q.lo[i % 3]; for (let i = 0; i < u.length; i++) U[i] = u[i] / 65535 * q.usp[i & 1] + q.ulo[i & 1]; teile[name] = { n: q.n, P, U, N: new Int8Array(roh(q.nn)), C: new Uint8Array(roh(q.c)), L: new Uint8Array(roh(q.l)), I: new Uint16Array(roh(q.i)), laub }; }
  return karten;
}

// Alles, was zwischen Kamera und Held steht, löst sich gerastert auf
export const sichtloch = { uLoch: { value: new THREE.Vector3(0, 0, -50) }, uZeit: { value: 0 }, uHeld: { value: new THREE.Vector3() }, uSeite: { value: 1 } };
// Normale aus dem Relief drehen, Tangenten kommen aus den Bildableitungen (spart Daten je Eckpunkt)
const KIPPEN = `vec3 kippen(vec3 N, vec3 p, vec2 uv, vec2 n){ vec3 a = dFdx(p), b = dFdy(p); vec2 c = dFdx(uv), d = dFdy(uv); vec3 bs = cross(b, N), as = cross(N, a), T = bs * c.x + as * d.x, B = bs * c.y + as * d.y; float m = max(dot(T, T), dot(B, B)); if (m < 1e-12) return N; m = inversesqrt(m); return normalize(T * n.x * m + B * n.y * m + N * sqrt(max(.05, 1. - dot(n, n)))); }
`;
let wmat; function weltMat() {
  if (wmat) return wmat; const m = wmat = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, sichtloch, { uStapel: { value: stapel }, uRelief: { value: relief } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 farbe; attribute vec2 kachel; attribute float lage; uniform float uZeit; varying vec4 vKlip, vFarbe; varying float vTiefe; varying vec2 vK; flat out float vL;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vFarbe = farbe * 2.; vK = kachel; vL = lage; if (lage > 10.5 && lage < 13.5) { float ph = dot(position.xz, vec2(.35, .28)); transformed.xz += vec2(sin(uZeit * 1.3 + ph), cos(uZeit * 1.1 + ph)) * .07 * clamp(position.y * .4, 0., 1.); }`)
      .replace('#include <project_vertex>', '#include <project_vertex>\nvKlip = gl_Position; vTiefe = mvPosition.z;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + KIPPEN + 'uniform sampler2DArray uStapel, uRelief; uniform vec3 uLoch; uniform float uSeite; varying vec4 vKlip, vFarbe; varying float vTiefe; varying vec2 vK; flat in float vL;')
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
        { vec2 q = vKlip.xy / vKlip.w - uLoch.xy; q.x *= uSeite; float d = length(q), r = fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715))));
          if (vTiefe > uLoch.z + 1.4 && smoothstep(.3, .56, d) < r) discard; }`)
      .replace('#include <map_fragment>', 'vec4 tx = texture(uStapel, vec3(vK, vL)), rl = texture(uRelief, vec3(vK, vL)); bool blatt = vL > 10.5 && vL < 13.5; if (blatt) { vec2 lg = dFdx(vK) * 512.; tx.a *= 1. + max(0., .5 * log2(max(dot(lg, lg), 1.))) * .3; } if (tx.a < .45) discard; float mt = blatt ? 0. : step(rl.b, .485); if (vL > 4.5 && vL < 5.5 && vFarbe.b > vFarbe.r * 1.7) tx.rgb = vec3(dot(tx.rgb, vec3(1.25, .7, .3))); vec3 vf = vFarbe.rgb; if (vL > 8.5 && vL < 9.5) vf = max(vec3(0.), mix(vec3(dot(vf, vec3(.3, .59, .11))), vf, 1.3)) * .92; if (vL > 8.5 && vL < 9.5 && vFarbe.b > vFarbe.r * 1.7) vf = vec3(.07, .155, .60) * (.35 + vFarbe.b * .8); diffuseColor.rgb = tx.rgb * vf;')
      // beidseitige Blätter immer wie von außen beleuchten
      .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal; normal = kippen(normal, -vViewPosition, vK, (rl.rg - .502) * 2.);')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(clamp((rl.b - .5) * 2., .3, 1.), max(.22, rl.b * 2.1), mt);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = mt;')
      .replace('#include <opaque_fragment>', 'outgoingLight = mix(outgoingLight, diffuseColor.rgb * 1.9, min(1., vFarbe.a * .55));\n#include <opaque_fragment>');
  };
  return m;
}
function verschmelze(liste) {
  let nv = 0, ni = 0; for (const [n] of liste) { nv += teile[n].n; ni += teile[n].I.length; }
  const P = new Float32Array(nv * 3), N = new Int8Array(nv * 3), U = new Float32Array(nv * 2), C = new Uint8Array(nv * 4), L = new Uint8Array(nv), I = new Uint32Array(ni); let v = 0, k = 0;
  for (const [n, x, y, z, ry, sc] of liste) {
    const t = teile[n], c = Math.cos(ry), s = Math.sin(ry), ton = /^(baum|tanne|busch)/.test(n) ? [.86 + hash(x, z) * .3, .9 + hash(z, x) * .16, .85 + hash(x + 3, z) * .2] : null;
    for (let i = 0; i < t.n; i++) {
      const a = t.P[i * 3] * sc, b = t.P[i * 3 + 1] * sc, d = t.P[i * 3 + 2] * sc, e = t.N[i * 3], g = t.N[i * 3 + 2], q = (v + i) * 3;
      P[q] = x + a * c + d * s; P[q + 1] = y + b; P[q + 2] = z - a * s + d * c; N[q] = e * c + g * s; N[q + 1] = t.N[i * 3 + 1]; N[q + 2] = -e * s + g * c;
      if (ton) { for (let j = 0; j < 3; j++) C[(v + i) * 4 + j] = Math.min(255, t.C[i * 4 + j] * ton[j]); C[(v + i) * 4 + 3] = t.C[i * 4 + 3]; }
    }
    if (!ton) C.set(t.C, v * 4); U.set(t.U, v * 2); L.set(t.L, v); for (let i = 0; i < t.I.length; i++) I[k + i] = t.I[i] + v; v += t.n; k += t.I.length;
  }
  const g = new THREE.BufferGeometry(), at = (n, a, s, norm) => g.setAttribute(n, new THREE.BufferAttribute(a, s, norm)); at('position', P, 3); at('normal', N, 3, true); at('kachel', U, 2); at('farbe', C, 4, true); at('lage', L, 1); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); return g;
}
export function einzelteil(name) { return new THREE.Mesh(verschmelze([[name, 0, 0, 0, 0, 1]]), weltMat()); }

export function baueKarte(name) {
  const K = karten[name], alles = new THREE.Group(), { x0, z0, w, h } = K, H = new Uint8Array(roh(K.hoehe));
  const hoehe = (x, z) => { const a = Math.max(0, Math.min(w - .001, x - x0)), b = Math.max(0, Math.min(h - .001, z - z0)), i = a | 0, j = b | 0, u = a - i, v = b - j, q = (i, j) => H[j * (w + 1) + i] * .05 - 4; return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v; };
  // Bauteile nach Kacheln zusammenfassen
  const felder = new Map(), G = 22; for (const p of K.teile) { const k = Math.floor((p[1] - x0) / G) + '_' + Math.floor((p[3] - z0) / G); if (!felder.has(k)) felder.set(k, []); felder.get(k).push(p); }
  for (const f of felder.values()) alles.add(new THREE.Mesh(verschmelze(f), weltMat()));

  // Boden: vier gemalte Kacheln, gemischt nach Steuerbild (rot = Erde, grün = Pflaster, blau = eingerechnetes Licht)
  const st = new THREE.Texture(steuer[name]); st.flipY = false; st.colorSpace = THREE.NoColorSpace; st.anisotropy = 4; st.needsUpdate = true; const sw = steuer[name].width, sh = steuer[name].height, sp = pixel(steuer[name]);
  const lies = (x, z) => { const i = Math.max(0, Math.min(sw - 1, (x - x0) / w * sw | 0)), j = Math.max(0, Math.min(sh - 1, (z - z0) / h * sh | 0)); return (j * sw + i) * 4; };
  const RAND = 60, tot = name === 'level1', kanal = K.wasser;
  { const B = new THREE.PlaneGeometry(w + RAND * 2, h + RAND * 2, Math.round((w + RAND * 2) / 1.5), Math.round((h + RAND * 2) / 1.5)); B.rotateX(-Math.PI / 2); B.translate(x0 + w / 2, 0, z0 + h / 2); const p = B.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, hoehe(p.getX(i), p.getZ(i))); B.computeVertexNormals();
    const m = new THREE.MeshLambertMaterial();   // Boden füllt das halbe Bild, darum die sparsame Beleuchtung
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, { uBoden: { value: boeden }, uRelief: { value: bodenRelief }, uDreh: { value: kanal ? new THREE.Vector2(SZ, SX) : new THREE.Vector2(1, 0) }, uSteuer: { value: st }, uFeld: { value: new THREE.Vector4(x0, z0, w, h) }, uTot: { value: tot ? 1 : 0 } });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = position;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        ${KIPPEN} uniform sampler2DArray uBoden, uRelief; uniform vec2 uDreh; vec4 brl; vec2 dreh(vec2 p){ return vec2(p.x * uDreh.x - p.y * uDreh.y, p.x * uDreh.y + p.y * uDreh.x); } uniform sampler2D uSteuer; uniform vec4 uFeld; uniform float uTot; varying vec3 vW; vec3 ctl;
        vec3 kach(float l, float g){ vec3 a = texture(uBoden, vec3(vW.xz / g, l)).rgb; return a; }
        float hell(vec3 c){ return dot(c, vec3(.3, .59, .11)); }`)
        .replace('#include <map_fragment>', `ctl = texture2D(uSteuer, (vW.xz - uFeld.xy) / uFeld.zw).rgb; vec2 rr = smoothstep(vec2(-6.), vec2(0.), min(vW.xz - uFeld.xy, uFeld.xy + uFeld.zw - vW.xz)); ctl.b = mix(.35, ctl.b, rr.x * rr.y);
          float gross = texture(uBoden, vec3(vW.xz / 41., 0.)).g, t = uTot * smoothstep(4., -34., vW.z + (gross - .2) * 60.);
          vec2 pw = dreh(vW.xz) / 4.6; float fern = texture(uBoden, vec3(vW.zx / 23., 1.)).g;
          vec3 gr = mix(kach(0., 3.4), texture(uBoden, vec3(dreh(vW.zx) / 7.9, 0.)).rgb, .4) * (.62 + gross * 3.), er = kach(1., 4.2) * (.8 + fern * 1.1), sn = texture(uBoden, vec3(pw, 2.)).rgb * (.72 + fern * 1.6);
          vec4 rg = texture(uRelief, vec3(vW.xz / 3.4, 0.)), re = vec4(.502, .502, 1., 1.), rs = texture(uRelief, vec3(pw, 2.)), rt = uTot > .5 ? texture(uRelief, vec3(vW.xz / 5., 3.)) : rg;
          rs.xy = vec2((rs.x - .502) * uDreh.x + (rs.y - .502) * uDreh.y, -(rs.x - .502) * uDreh.y + (rs.y - .502) * uDreh.x) + .502;
          gr = mix(gr, (uTot > .5 ? kach(3., 5.) * 1.25 : gr), t); rg = mix(rg, rt, t); er = mix(er, er * vec3(.86, .88, 1.), t); sn = mix(sn, sn * vec3(.86, .9, 1.04), t);
          float m1 = smoothstep(.34, .6, ctl.r + (hell(er) - .14) * 1.3 + (gross - .13) * .6), m2 = smoothstep(.4, .52, ctl.g + (hell(sn) - .2) * 1.1); vec3 c = mix(mix(gr, er, m1), sn, m2); brl = mix(mix(rg, re, m1), rs, m2);
          c = mix(c, vec3(.17, .16, .15) * (.6 + gross * 2.4), smoothstep(1.4, 3.6, vW.y) * .55); c = mix(c, vec3(.12, .12, .11) * (.7 + gross * 1.6), smoothstep(-.25, -.9, vW.y)); diffuseColor.rgb = c;`).replace('#include <normal_fragment_maps>', 'normal = kippen(normal, -vViewPosition, vW.xz, (brl.rg - .502) * 2.3);')
        .replace('#include <opaque_fragment>', 'outgoingLight *= mix(vec3(.40, .45, .60), vec3(1.1, 1.06, .98), smoothstep(.05, .8, ctl.b));\n#include <opaque_fragment>');
    };
    m.customProgramCacheKey = () => 'boden'; const b = new THREE.Mesh(B, m); b.receiveShadow = true; b.frustumCulled = false; alles.add(b); }

  alles.add(gras(K, hoehe, sp, lies, tot));
  let wasser; if (tot || kanal) {
    const g = kanal ? new THREE.PlaneGeometry(kanal[3], kanal[4], 40, 1) : new THREE.PlaneGeometry(w + 80, 12, 90, 1); g.rotateX(-Math.PI / 2); const p = g.attributes.position; if (!kanal) for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) + 19 + 2.2 * Math.sin(p.getX(i) * .09 + 1.1)); g.computeBoundingSphere();
    wasser = new THREE.ShaderMaterial({ transparent: true, uniforms: { t: sichtloch.uZeit }, vertexShader: 'varying vec3 p; varying vec2 u; void main(){ p = position; u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: `varying vec3 p; varying vec2 u; uniform float t; float n(vec2 q){ return sin(q.x) * sin(q.y); }
        void main(){ vec2 q = p.xz * vec2(.7, 1.5) + vec2(t * .9, sin(p.x * .5) * .6); float a = n(q + n(q * 1.7 + t * .4)) , b = n(q * 2.3 - vec2(t * 1.1, 0.)); float r = abs(u.y - .5) * 2.; vec3 c = mix(vec3(.035, .10, .115), vec3(.10, .20, .21), smoothstep(-.6, 1., a)); c += vec3(.8, .78, .66) * smoothstep(.70, .92, a * .6 + b * .45) * .28; float sch = smoothstep(.40, .5, r + a * .05) * (1. - smoothstep(.56, .66, r)); c = mix(c, vec3(.42, .46, .42), sch * .35); gl_FragColor = vec4(c, .9);
        #include <colorspace_fragment>
      }` });
    const m = new THREE.Mesh(g, wasser); m.position.y = -.78; if (kanal) { m.position.set(kanal[0], kanal[5], kanal[1]); m.rotation.y = kanal[2]; } alles.add(m);
  }
  // Feuer und Leuchten
  const flammen = [], schein = scheinBild(), kegel = new THREE.ConeGeometry(.3, 1, 7, 3); kegel.translate(0, .5, 0);
  const licht = (x, y, z, s, farbe, o) => { const q = new THREE.Sprite(new THREE.SpriteMaterial({ map: schein, color: farbe, transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending })); q.position.set(x, y, z); q.scale.setScalar(s); q.o = o; alles.add(q); return q; };
  const scheine = [];
  for (const [x, y, z, s] of K.feuer || []) {
    for (const [i, f, g] of [[0, '#ff7a22', 1], [1, '#ffd25a', .62]]) { const m = new THREE.Mesh(kegel, new THREE.MeshBasicMaterial({ color: f, transparent: true, opacity: .9, depthWrite: false, blending: i ? THREE.AdditiveBlending : THREE.NormalBlending })); m.position.set(x, y, z); m.g = s * g; m.i = i + x; m.renderOrder = 1 + i; alles.add(m); flammen.push(m); }
    scheine.push(licht(x, y + .5 * s, z, 4.4 * s + 1, '#ff9a48', .4)); const b = new THREE.Mesh(new THREE.PlaneGeometry(7 * s + 2, 7 * s + 2).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: schein, color: '#c8702c', transparent: true, opacity: .38, depthWrite: false, blending: THREE.AdditiveBlending })); b.position.set(x, .05, z); alles.add(b);
  }
  for (const [n, x, y, z, , s] of K.teile) { if (n === 'sonnenstein') { scheine.push(licht(x, 3.2, z, 11, '#ffb04a', .42)); } if (n === 'wegstein') scheine.push(licht(x, 1.2, z, 3.6, '#ffb04a', .4)); if (n === 'kaltstein') scheine.push(licht(x, 1.6 * s, z, 5.5 * s, '#38d8cc', .38)); if (n === 'torbogen') scheine.push(licht(x, 8.1, z, 3, '#ffb04a', .4)); }
  for (const [x, y, z, s] of K.licht || []) scheine.push(licht(x, y, z, s, '#ffb35a', .5));
  // Rauch über der Esse, Funken über der Glut
  const wolken = []; for (const [x, y, z] of K.rauch || []) for (let i = 0; i < 7; i++) { const q = new THREE.Sprite(new THREE.SpriteMaterial({ map: schein, color: '#6d6870', transparent: true, depthWrite: false })); q.x = x; q.y0 = y; q.z = z; q.i = i / 7; alles.add(q); wolken.push(q); }
  // Pferde: Rumpf steht, Kopf und Schweif bewegen sich
  const pferde = (K.pferde || []).map(([nr, x, z, ry, s, frisst], i) => { const g = new THREE.Group(), teil = (n, y, v) => { const m = einzelteil(n + nr); m.position.set(0, y, v); g.add(m); return m; }; teil('pferd', 0, 0); const kopf = teil('pferdkopf', 1.4, .75), schweif = teil('pferdschweif', 1.45, -.95); g.position.set(x, 0, z); g.rotation.y = ry; g.scale.setScalar(s); alles.add(g); return { kopf, schweif, frisst, i }; });
  let gitter; if (K.orte.tor && K.gegner && tot) { gitter = einzelteil('gitter'); gitter.position.set(K.orte.tor[0], 0, K.orte.tor[1]); gitter.rotation.y = K.orte.tor[4]; alles.add(gitter); }

  const n = 140, pg = new THREE.BufferGeometry(), pp = new Float32Array(n * 3); for (let i = 0; i < n; i++) pp.set([zw(-18, 18), zw(.4, 6), zw(-18, 18)], i * 3); pg.setAttribute('position', new THREE.BufferAttribute(pp, 3));
  const pollen = new THREE.Points(pg, new THREE.PointsMaterial({ size: .15, map: schein, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: '#ffe0a0', opacity: .8 })); pollen.frustumCulled = false; alles.add(pollen);
  const HE = F('#ffe0a0'), KA = F('#5fe8dc');
  // Kartenbild für die Minimap
  const mini = document.createElement('canvas'); mini.width = w * 4; mini.height = h * 4; { const g = mini.getContext('2d'); g.scale(4, 4); g.translate(-x0, -z0); g.lineCap = g.lineJoin = 'round'; for (const [farbe, mehr] of [['#8a7a5c', .9], ['#6f7f52', 0]]) { for (const [ax, az, ar, bx, bz, br] of K.wege) { const l = Math.hypot(bx - ax, bz - az), s = Math.max(1, Math.ceil(l / .6)); g.fillStyle = farbe; for (let i = 0; i <= s; i++) { const t = i / s; g.beginPath(); g.arc(ax + (bx - ax) * t, az + (bz - az) * t, ar + (br - ar) * t + mehr, 0, 7); g.fill(); } } } g.fillStyle = '#4a4540'; for (const [x, z, a, b, ry] of K.kasten) { g.save(); g.translate(x, z); g.rotate(-ry); g.fillRect(-a, -b, a * 2, b * 2); g.restore(); } for (const [x, z, r] of K.kreise) { g.beginPath(); g.arc(x, z, r, 0, 7); g.fill(); } }
  return {
    alles, K, hoehe, mini, gitter,
    sonne: K.sonne || [-13, 21, -7],
    nebel: K.blicke ? [60, 190] : [30, 88],
    // Kamera-Empfehlung [Weite, Neigung]: vor großen Bauwerken weiter weg und flacher
    blick(x, z) { let w = 1, n = .8; for (const [bx, bz, r, bw, bn] of K.blicke || []) { const t = glatt(r, r * .55, Math.hypot(x - bx, z - bz)); w += (bw - w) * t; n += (bn - n) * t; } return [w, n]; },
    weg() { const g = new Set(), a = new Set(); alles.traverse(o => { if (o.geometry && !o.isSprite) g.add(o.geometry); if (o.isInstancedMesh) o.dispose(); if (o.material && o.material !== wmat) a.add(o.material); }); for (const x of g) x.dispose(); for (const x of a) x.dispose(); schein.dispose(); st.dispose(); },
    duester: z => tot ? glatt(12, -40, z) : 0,
    helligkeit: (x, z) => glatt(.05, .8, sp[lies(x, z) + 2] / 255),
    takt(zeit, dt, offen) {
      sichtloch.uZeit.value = zeit; const h = sichtloch.uHeld.value;
      flammen.forEach(m => { const i = m.i; m.scale.set(m.g * (1 + Math.sin(zeit * 11 + i) * .12), m.g * (1.3 + Math.sin(zeit * 9 + i * 2) * .2 + Math.sin(zeit * 17 + i) * .1), m.g * (1 + Math.cos(zeit * 13 + i) * .12)); m.rotation.y = zeit * (1 + m.g); });
      scheine.forEach((q, i) => { q.material.opacity = q.o * (.86 + Math.sin(zeit * 2.1 + i * 1.7) * .14); });
      for (const q of wolken) { const k = (zeit * .16 + q.i) % 1; q.position.set(q.x + k * 2.2 + Math.sin(k * 5 + q.i * 9) * .3, q.y0 + k * 6, q.z - k * .8); q.scale.setScalar(1.2 + k * 3.6); q.material.opacity = Math.min(1, k * 6) * (1 - k) * .5; }
      for (const p of pferde) { const t = zeit * .5 + p.i * 2.3, tief = p.frisst ? glatt(-.2, .5, Math.sin(t * .55)) : 0; p.kopf.rotation.x = tief * 1.25 + Math.sin(t * 1.7) * .06 + tief * Math.sin(zeit * 5) * .03; p.kopf.rotation.y = (1 - tief) * Math.sin(t * .8 + p.i) * .28; p.schweif.rotation.z = Math.sin(zeit * 1.9 + p.i) * .22; p.schweif.rotation.x = Math.sin(zeit * 1.3 + p.i) * .08; }
      pollen.position.set(h.x + Math.sin(zeit * .1) * 2, Math.sin(zeit * .3) * .4, h.z + Math.cos(zeit * .08) * 2); pollen.material.color.copy(HE).lerp(KA, tot ? glatt(-10, -45, h.z) : 0);
      if (gitter) gitter.position.y += ((offen ? -4.75 : 0) - gitter.position.y) * Math.min(1, dt * 1.6);
    },
  };
}

function gras(K, hoehe, sp, lies, tot) {
  // Büschel: drei gekreuzte Karten mit vielen feinen Halmen
  const v = [], k = [], uv = [], ix = []; for (let i = 0; i < 3; i++) { const a = i * 1.05 + .3, x = Math.cos(a) * .42, z = Math.sin(a) * .42, n = i * 4, o = (i & 1) * .5; v.push(-x, 0, -z, x, 0, z, -x, .72, -z, x, .72, z); k.push(0, 0, 1, 1); uv.push(o, 0, o + .5, 0, o, 1, o + .5, 1); ix.push(n, n + 1, n + 2, n + 1, n + 3, n + 2); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(v.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('spitze', new THREE.Float32BufferAttribute(k, 1)); g.setIndex(ix);
  const abst = (x, z) => { let m = 1e9; for (const [ax, az, ar, bx, bz, br] of K.wege) { const dx = bx - ax, dz = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))); m = Math.min(m, Math.hypot(x - ax - dx * t, z - az - dz * t) - ar - (br - ar) * t); } return m; };
  const feld = new Map(), gruppe = new THREE.Group(), o = new THREE.Object3D(), c = new THREE.Color(), ziel = tot ? 10500 : 7500; let da = 0;
  for (let i = 0; i < 90000 && da < ziel; i++) {
    const x = K.x0 + zz() * K.w, z = K.z0 + zz() * K.h, d = abst(x, z); if (d > 11 || (d > 3 && zz() < .55)) continue; const q = lies(x, z); if (sp[q] > 95 || sp[q + 1] > 80 || rausch(x * .33 + 7, z * .33) < .3 + zz() * .25) continue; const y = hoehe(x, z); if (y < -.7) continue;
    const s = Math.floor(x / 13) + '_' + Math.floor(z / 13); if (!feld.has(s)) feld.set(s, []); feld.get(s).push([x, y, z, sp[q + 2] / 255]); da++;
  }
  const mat = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, map: grasBild, alphaTest: .38 });
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, sichtloch);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float spitze; varying float vSp; uniform float uZeit; uniform vec3 uHeld;').replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3(0., 1., 0.);')
      .replace('#include <project_vertex>', `vSp = spitze; vec4 wp = instanceMatrix * vec4(transformed, 1.); vec2 ws = wp.xz;
        float bo = sin(uZeit * 1.6 + ws.x * .35 + ws.y * .22) * .5 + sin(uZeit * 3.1 + ws.x * 1.3) * .2; wp.xz += vec2(.2, .1) * bo * spitze;
        vec2 weg = ws - uHeld.xz; float na = 1. - smoothstep(.2, 1.25, length(weg)); wp.xz += normalize(weg + .001) * na * .5 * spitze; wp.y -= na * .22 * spitze;
        vec4 mvPosition = viewMatrix * modelMatrix * wp; gl_Position = projectionMatrix * mvPosition;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vSp;').replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= mix(1.15, 1.3, vSp);').replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;');
  };
  const gr = F('#a3b48a'), gr2 = F('#c9c69c'), to = F('#a89f94'), bl = [F('#ffe9b0'), F('#f2d8a8')];
  for (const teil of feld.values()) { const m = new THREE.InstancedMesh(g, mat, teil.length);
    teil.forEach(([x, y, z, l], i) => { o.position.set(x, y, z); o.rotation.y = zz() * 6.28; const s = zw(.75, 1.45); o.scale.set(s, s * zw(.8, 1.2), s); o.updateMatrix(); m.setMatrixAt(i, o.matrix); c.copy(gr).lerp(gr2, rausch(x * .16, z * .16)); if (tot) c.lerp(to, glatt(4, -34, z)); else if (zz() < .035) c.copy(bl[zz() * 2 | 0]); if (tot && z > 6 && zz() < .03) c.copy(bl[zz() * 2 | 0]); const f = .42 + glatt(.05, .8, l) * .5; m.setColorAt(i, c.multiplyScalar(f * zw(.92, 1.08))); });
    m.receiveShadow = true; m.computeBoundingSphere(); gruppe.add(m); }
  return gruppe;
}
