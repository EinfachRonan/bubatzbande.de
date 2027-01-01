// Große 3D-Vorschau eines Gegenstands. Zeichnet mit dem Renderer des Spiels über das abgedunkelte Bild, kein zweites WebGL nötig.
import * as THREE from 'three';
import { FORMEN, SELTEN } from './gegenstaende.js';
import { Schaustueck, modellVon, spiegelung } from './krieger.js';
import { schmuck } from './schmuck.js';

// Ausrichtung je Platz: Drehung aus der Grundhaltung, Kippung im Bild, Startwinkel, Größe
const LAGE = { waffe: [[Math.PI / 2, 0, 0], Math.PI * .93, .5, 1], schild: [[Math.PI / 2, 0, 0], Math.PI / 2, -.45, .9], helm: [[0, 0, 0], 0, -.55, 1], ruestung: [[0, 0, 0], 0, -.35, .95], handschuhe: [[.35, 0, 0], .95, .2, .95], hose: [[0, 0, 0], 0, -.35, .95], schuhe: [[0, 0, 0], 0, -.7, 1], ring: [[.35, 0, 0], .12, -.5, .95], amulett: [[0, 0, 0], 0, -.35, .95] };
export class Vorschau {
  constructor(R) {
    this.R = R; this.S = new THREE.Scene(); this.K = new THREE.PerspectiveCamera(24, 1, .1, 30); this.dreher = new THREE.Group(); this.S.add(this.dreher); this.g = null; this.nr = 0; this.w = 0; this.auf = 0; this.halb = new Map();
    const l = new THREE.DirectionalLight('#ffe9c4', 3.6), l2 = new THREE.DirectionalLight('#8fb4ff', 1.6); l.position.set(-2.5, 3, 4); l2.position.set(3, 1, -3); this.S.add(l, l2, new THREE.HemisphereLight('#dbe4ff', '#6b5238', 1.5));
    this.u = { uM: { value: new THREE.Vector2(.25, .5) }, uS: { value: 1 }, uF: { value: new THREE.Color() }, uA: { value: 0 }, uT: { value: 0 } };
    const m = new THREE.ShaderMaterial({ uniforms: this.u, blending: THREE.CustomBlending, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 p; void main(){ p = uv; gl_Position = vec4(position.xy * 2., 0., 1.); }',
      fragmentShader: 'varying vec2 p; uniform vec2 uM; uniform vec3 uF; uniform float uS, uA, uT; void main(){ vec2 d = p - uM; d.x *= uS; float r = length(d), w = atan(d.y, d.x), s = .5 + .25 * sin(w * 7. + uT * .23) + .25 * sin(w * 11. - uT * .17); float g = exp(-r * r * 9.) * .62 + exp(-r * 3.2) * .28 * s; vec3 c = mix(vec3(.030, .020, .014), uF, g * .62); gl_FragColor = vec4(c, uA * mix(.93, .97, g)); }' });
    this.hinten = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m); this.hinten.frustumCulled = false; this.hinten.renderOrder = -9; this.S.add(this.hinten);
  }
  async zeige(g) {
    const nr = ++this.nr, F = FORMEN[g.f], L = LAGE[F.slot], pivot = new THREE.Group(), kipp = new THREE.Group(); kipp.add(pivot); this.g = g; this.dreher.visible = false; this.w = L[2]; this.schwung = 0; this.zeit = 0; this.u.uF.value.set(g.q ? SELTEN[g.q].farbe : '#c98a48');
    let b = new THREE.Box3(); const v = new THREE.Vector3();
    if (F.slot === 'ring' || F.slot === 'amulett') { pivot.add(schmuck(g.f, spiegelung())); pivot.rotation.set(...L[0]); kipp.rotation.z = L[1]; kipp.updateMatrixWorld(true); b.setFromObject(kipp); }
    else {
      if (!modellVon(g.f)) return false;
      if (!this.held) { this.held = new Schaustueck(); this.held.modell.scale.setScalar(1); this.held.u.rand.value.setScalar(0); } const h = this.held; await h.bereit; await h.kleide({ [F.slot]: { f: g.f } }); if (nr !== this.nr) return true;
      const t = [h.netze[F.slot], h.eigen[F.slot]].filter(Boolean); for (const [k, n] of [...Object.entries(h.netze), ...Object.entries(h.eigen)]) if (n) n.visible = t.includes(n);
      if (F.slot === 'handschuhe') { const n = t[0], id = n.geometry.uuid; if (!n.geometry.userData.halb) { if (!this.halb.has(id)) { const q = n.geometry.clone(), ix = q.index.array, p = q.attributes.position, o = []; for (let i = 0; i < ix.length; i += 3) if (p.getX(ix[i]) > 0) o.push(ix[i], ix[i + 1], ix[i + 2]); q.setIndex(o); q.userData.halb = 1; this.halb.set(id, q); } n.geometry = this.halb.get(id); } }
      pivot.add(h.wurzel); pivot.rotation.set(...L[0]); kipp.rotation.z = L[1]; kipp.updateMatrixWorld(true); h.skelett.update();
      for (const n of t) { const p = n.geometry.attributes.position, ix = n.geometry.index, M = n.isSkinnedMesh ? h.modell.matrixWorld : n.matrixWorld, c = ix ? ix.count : p.count; for (let i = 0; i < c; i += 3) b.expandByPoint(v.fromBufferAttribute(p, ix ? ix.getX(i) : i).applyMatrix4(M)); }
    }
    const m = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3()); this.breit = Math.hypot(s.x, s.z); this.hoch = s.y; this.mass = L[3]; this.dreher.clear(); const mitte = new THREE.Group(); mitte.position.copy(m).negate(); mitte.add(kipp); this.dreher.add(mitte); this.dreher.visible = true; this.auf = 0; return true;
  }
  aus() { this.nr++; this.g = null; }
  ziehe(dx) { this.schwung = dx * .012; this.w += this.schwung; this.zieht = .15; }
  male(B, H, hoch, dt) {   // nach dem Bild der Welt aufrufen
    if (!this.g) return; const R = this.R, F = hoch ? [0, .54 * H, B, .46 * H] : [0, 0, B * .47, H]; this.zeit += dt; this.auf = Math.min(1, this.auf + dt * 3.2); this.zieht -= dt;
    if (!(this.zieht > 0)) { this.schwung *= Math.exp(-dt * 3); this.w += this.schwung * dt * 40 + dt * .5 * Math.min(1, Math.max(0, this.zeit - .8)); }
    const a = 1 - (1 - this.auf) ** 3; this.u.uA.value = Math.min(1, this.zeit * 5); this.u.uT.value = this.zeit; this.u.uS.value = B / H; this.u.uM.value.set((F[0] + F[2] / 2) / B, (F[1] + F[3] / 2) / H);
    this.dreher.rotation.set(.1, this.w, 0, 'XYZ'); this.dreher.position.y = Math.sin(this.zeit * 1.5) * .012 * (this.hoch || 1); this.dreher.scale.setScalar(.7 + .3 * a);
    // Bildausschnitt: die Kamera sieht das ganze Bild, der Gegenstand steht in der Mitte des freien Felds
    const K = this.K, T = Math.tan(12 * Math.PI / 180), pad = .86, d = Math.max((this.hoch || 1) / (F[3] / H) / pad, (this.breit || 1) * .92 / (F[2] / H) / pad) / (2 * T) / (this.mass || 1) + (this.breit || 1) / 2; K.aspect = B / H; K.position.set(0, 0, d); K.near = d * .05; K.far = d * 4; K.setViewOffset(B, H, B / 2 - (F[0] + F[2] / 2), (F[1] + F[3] / 2) - H / 2, B, H); 
    const auto = R.autoClear; R.autoClear = false; R.clearDepth(); R.render(this.S, K); R.autoClear = auto;
  }
}
