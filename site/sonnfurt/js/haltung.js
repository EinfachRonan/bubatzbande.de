// Waffenhaltung: Arme werden nach der Bewegung so nachgeführt, dass Waffe und Schild nie durch den Körper gehen.
// Ein Griff ist { p: Abstand der Faust von der Schulter, a: Richtung der Waffe, f: Richtung des Unterarms, e: Richtung des Ellbogens }.
// Achsen: +x = links der Figur, +y = oben, +z = vorn. Beim Schild ist a die Richtung, in die die Schildfläche zeigt.
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), M = () => new THREE.Matrix4();
const griff = (p, a, f, e) => ({ p: V(...p), a: V(...a).normalize(), f: V(...f).normalize(), e: V(...e).normalize() });
export const GRIFFE = {
  schwertTief: griff([-.20, -.46, .10], [-.30, -.16, .94], [-.10, -.95, .30], [-.45, -.2, -.85]),
  schwertLauf: griff([-.21, -.40, .13], [-.42, .10, .90], [-.10, -.75, .60], [-.45, -.2, -.85]),
  schildSeite: griff([.13, -.36, .22], [.80, .05, .60], [-.45, -.20, .87], [.75, -.55, -.35]),
  schildWehr: griff([.22, -.22, .34], [.80, .0, .60], [-.30, .10, .95], [.75, -.60, .0]),
  stabSteh: griff([-.17, -.33, .24], [-.05, .995, .06], [-.10, .05, .99], [-.6, -.7, -.4]),
  stabLauf: griff([-.18, -.26, .24], [-.10, .93, .35], [-.10, .05, .99], [-.6, -.7, -.4]),
  stabHol: griff([-.20, -.08, .16], [-.28, .88, -.38], [-.10, .45, .85], [-.75, -.5, -.3]),
  stabStoss: griff([.02, -.14, .43], [.20, .50, .84], [.10, -.35, .90], [-.7, -.7, -.1]),
  rutenSteh: griff([-.13, -.36, .24], [.02, .45, .89], [-.05, -.35, .90], [-.5, -.7, -.5]),
  rutenHol: griff([-.16, .02, .16], [-.20, .92, -.25], [-.10, .60, .75], [-.8, -.5, -.2]),
  rutenStoss: griff([.03, -.05, .45], [.06, .22, .97], [.10, -.35, .90], [-.7, -.7, -.1]),
};
const X = V(), a1 = V(), a2 = V(), a3 = V(), q1 = Q(), q2 = Q(), m1 = M(), m2 = M();
const basis = (f, a, ziel) => { a2.copy(a).normalize(); a1.copy(f).addScaledVector(a2, -f.dot(a2)).normalize(); a3.crossVectors(a1, a2); return ziel.setFromRotationMatrix(m1.makeBasis(a1, a2, a3)); };   // f gibt nach, a bleibt genau
const HOCH = V(0, 1, 0);
export class Arm {
  constructor(held, seite, ruhe) {   // ruhe: Name -> Matrix des Knochens in der Grundhaltung
    const r = seite === 'r', s = r ? -1 : 1; this.h = held; this.r = r; this.n = ['clavicle_', 'upperarm_', 'lowerarm_', 'hand_'].map(n => n + seite); this.k = this.n.map(n => held.K[n]);
    this.rq = this.n.map(n => Q().setFromRotationMatrix(ruhe[n])); const p = this.n.map(n => V().setFromMatrixPosition(ruhe[n])); this.l1 = p[1].distanceTo(p[2]); this.l2 = p[2].distanceTo(p[3]);
    const f = V(s, 0, 0); this.bBeug = basis(f, V(0, -s, 0), Q()).invert(); this.bHand = basis(f, r ? V(0, 0, 1) : V(0, 1, 0), Q()).invert();
    this.faust = V(s * .785, r ? 1.425 : p[3].y, r ? .045 : p[3].z).sub(p[3]); if (!r) this.faust.set(.07, 0, 0); this.w = 0; this.ist = null; this.f = f;
    this.brustRuhe = Q().setFromRotationMatrix(ruhe.spine_03).invert();
  }
  // g: Zielgriff oder null, dt: Zeit, hart: schneller nachführen
  takt(g, dt, hart = 11, mit = .35) {   // mit: wie stark Waffe und Arm der Drehung der Brust folgen
    const ein = Math.min(1, dt * hart); this.w += ((g ? 1 : 0) - this.w) * Math.min(1, dt * 12); if (g) { if (!this.ist || this.w < .02) this.ist = { p: g.p.clone(), a: g.a.clone(), f: g.f.clone(), e: g.e.clone() }; else for (const k in this.ist) { this.ist[k].lerp(g[k], ein); if (k !== 'p') this.ist[k].normalize(); } }
    if (this.w < .01 || !this.ist) return; const [kl, o, u, h] = this.k, mo = this.h.modell; m2.copy(mo.matrixWorld).invert();
    // Drehung der Brust um die Hochachse mitnehmen
    const brust = q1.setFromRotationMatrix(m1.multiplyMatrices(m2, this.h.K.spine_03.matrixWorld)).multiply(this.brustRuhe); X.set(0, 0, 1).applyQuaternion(brust); const gier = Q().setFromAxisAngle(HOCH, Math.atan2(X.x, X.z) * mit);
    const d = k => this.ist[k].clone().applyQuaternion(gier), sch = V().setFromMatrixPosition(m1.multiplyMatrices(m2, o.matrixWorld)), klav = Q().setFromRotationMatrix(m1.multiplyMatrices(m2, kl.matrixWorld));
    const RH = basis(d('f'), d('a'), Q()).multiply(this.bHand), ziel = d('p').add(sch).sub(this.faust.clone().applyQuaternion(RH));   // Handgelenk
    const weg = ziel.clone().sub(sch), L = Math.min(weg.length(), (this.l1 + this.l2) * .985); weg.normalize(); const c = (this.l1 ** 2 + L * L - this.l2 ** 2) / (2 * L), ho = Math.sqrt(Math.max(0, this.l1 ** 2 - c * c));
    const e = d('e'); e.addScaledVector(weg, -e.dot(weg)).normalize(); const ob = weg.clone().multiplyScalar(c).addScaledVector(e, ho), un = weg.clone().multiplyScalar(L).sub(ob); ob.normalize(); un.normalize(); const n = V().crossVectors(ob, un).normalize();
    const RO = basis(ob, n, Q()).multiply(this.bBeug); let RU = basis(un, n, Q()).multiply(this.bBeug);
    // Unterarm zur Hälfte mit der Hand verdrehen, beim Schildarm ganz, weil der Schild am Unterarm sitzt
    if (this.r) { const dq = RH.clone().multiply(RU.clone().invert()), t = 2 * Math.atan2(V(dq.x, dq.y, dq.z).dot(un), dq.w), w = Math.atan2(Math.sin(t), Math.cos(t)); RU.premultiply(Q().setFromAxisAngle(un, w * .5)); } else { const fl = d('a'); fl.addScaledVector(un, -fl.dot(un)); RU = basis(un, fl, Q()).multiply(this.bHand); }
    const QO = RO.multiply(this.rq[1]), QU = RU.multiply(this.rq[2]), QH = (this.r ? RH : RU.clone().multiply(this.rq[2].clone().invert())).multiply(this.rq[3]);
    if (!this.r) QH.copy(QU).multiply(this.rq[2].clone().invert()).multiply(this.rq[3]);
    o.quaternion.slerp(klav.invert().multiply(QO), this.w); u.quaternion.slerp(QO.clone().invert().multiply(QU), this.w); h.quaternion.slerp(QU.clone().invert().multiply(QH), this.w);
  }
}
export const misch = (a, b, t) => { t = t * t * (3 - 2 * t); const o = {}; for (const k in a) { o[k] = a[k].clone().lerp(b[k], t); if (k !== 'p') o[k].normalize(); } return o; };

// Sicherheitsnetz: steckt Waffe oder Schild trotzdem im Körper, wird die Hand bzw. der Arm genau so weit weggedreht
const TEILE = [['Head', 'neck_01', .135, .1], ['spine_03', 'pelvis', .125, 0], ['thigh_l', 'calf_l', .095, 0], ['thigh_r', 'calf_r', .095, 0], ['calf_l', 'foot_l', .07, 0], ['calf_r', 'foot_r', .07, 0]], p1 = V(), p2 = V(), p3 = V(), p4 = V(), p5 = V(), b1 = V(), b2 = V(), dv = V(), q3 = Q();
export function meide(held, knochen, dreher, punkte, stark, nah = .16, runden = 4) {
  for (let runde = 0; runde < runden; runde++) {
    held.K.root.updateMatrixWorld(true); const g = held.modell.getWorldScale(p4).x; let tief = 0, best = null; const mitte = p3.setFromMatrixPosition(dreher.matrixWorld);
    for (const [a, b, r0, hoch] of TEILE) { const r = r0 * g; p1.setFromMatrixPosition(held.K[a].matrixWorld); p2.setFromMatrixPosition(held.K[b].matrixWorld); if (hoch) p1.addScaledVector(dv.subVectors(p1, p2).normalize(), hoch * g); dv.subVectors(p2, p1); const L = dv.lengthSq();
      for (const p of punkte) { p4.copy(p).applyMatrix4(knochen.matrixWorld); const t = Math.max(0, Math.min(1, p5.subVectors(p4, p1).dot(dv) / L)), d = p5.addScaledVector(dv, -t).length(), e = r - d; if (e > tief && p4.distanceTo(mitte) > nah * g) { tief = e; best = true; b1.subVectors(p4, mitte); b2.copy(p5).divideScalar(d || 1); } } }
    if (!best) return; const ax = p4.crossVectors(b1, b2), l = ax.length(); if (l < 1e-4) return; ax.divideScalar(l); dreher.parent.getWorldQuaternion(q3).invert(); ax.applyQuaternion(q3); dreher.quaternion.premultiply(q3.setFromAxisAngle(ax, Math.min(.6, tief / Math.max(.15 * g, l)) * stark));
  }
}
