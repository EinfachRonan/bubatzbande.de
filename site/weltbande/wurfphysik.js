// Würfel fallen lassen: kleine Starrkörper-Rechnung für die Kampfanzeige. Das Ergebnis steht vorher fest (Regeln oder Server),
// hier wird nur ausgerechnet, wie die Würfel fallen. Danach wird jeder Würfel so gedreht, dass die richtige Zahl oben landet.
const T = window.THREE, V = (x, y, z) => new T.Vector3(x, y, z);
const G = 62, DT = 1 / 240, BILD = 4, ECKEN = [-1, 1].flatMap(x => [-1, 1].flatMap(y => [-1, 1].map(z => [x, y, z])));
const ACHSEN = { 1: [0, 1, 0], 6: [0, -1, 0], 2: [1, 0, 0], 5: [-1, 0, 0], 3: [0, 0, 1], 4: [0, 0, -1] };

/** start: [{ p, q, v, w }], feld: { x, z, hx, hz, y }, s: Kantenlänge, rund: Radius der Ecken. Liefert Bilder zu je 1/60 s. */
function rechne(start, feld, s, rund) {
  const k = s / 2 - rund, I = s * s / 6, R = s * .62, bilder = [], D = start.map(a => ({ p: a.p.clone(), q: a.q.clone(), v: a.v.clone(), w: a.w.clone(), drin: false }));
  const r = V(0, 0, 0), u = V(0, 0, 0), t = V(0, 0, 0), j = V(0, 0, 0), dq = new T.Quaternion();
  // Stoß an einem Punkt r (vom Mittelpunkt aus) gegen eine Fläche mit Normale n
  const stoss = (d, n, e, mu) => { u.crossVectors(d.w, r).add(d.v); const vn = u.dot(n); if (vn >= 0) return;
    t.crossVectors(r, n); const jn = -(1 + (vn < -3 ? e : 0)) * vn / (1 + t.lengthSq() / I); j.copy(n).multiplyScalar(jn);
    u.addScaledVector(n, -vn); const vt = u.length(); if (vt > 1e-4 && mu) { u.multiplyScalar(1 / vt); t.crossVectors(r, u); j.addScaledVector(u, -Math.min(mu * jn, vt / (1 + t.lengthSq() / I))); }
    d.v.add(j); d.w.addScaledVector(t.crossVectors(r, j), 1 / I); };
  const wand = [[V(1, 0, 0), d => d.p.x - (feld.x - feld.hx)], [V(-1, 0, 0), d => feld.x + feld.hx - d.p.x], [V(0, 0, 1), d => d.p.z - (feld.z - feld.hz)], [V(0, 0, -1), d => feld.z + feld.hz - d.p.z]], oben = V(0, 1, 0);
  let ruhig = 0, schritt = 0;
  for (; schritt < 720; schritt++) {
    if (schritt % BILD === 0) bilder.push(D.map(d => ({ p: d.p.clone(), q: d.q.clone() })));
    let still = true;
    for (const d of D) {
      d.v.y -= G * DT; d.p.addScaledVector(d.v, DT); const wl = d.w.length(); if (wl > 1e-5) d.q.premultiply(dq.setFromAxisAngle(t.copy(d.w).multiplyScalar(1 / wl), wl * DT)).normalize();
      let tief = 0, unten = 0; for (const e of ECKEN) { r.set(e[0] * k, e[1] * k, e[2] * k).applyQuaternion(d.q); const h = d.p.y + r.y - rund - feld.y; if (h < .05) unten++; if (h < .004) { tief = Math.min(tief, h); r.y -= rund; stoss(d, oben, .5, .32); } }
      d.p.y -= tief * .5;
      for (const [n, ab] of wand) { const a = ab(d); if (a > s * .75 || a < -s * 1.5) continue; for (const e of ECKEN) { r.set(e[0] * k, e[1] * k, e[2] * k).applyQuaternion(d.q); const h = a + r.dot(n) - rund; if (h < 0) { r.addScaledVector(n, -rund); stoss(d, n, .5, 0); d.p.addScaledVector(n, -h * .2); } } }
      if (unten) { d.v.multiplyScalar(1 - .9 * DT); d.w.multiplyScalar(1 - 1.6 * DT); } if (unten > 2 && d.v.lengthSq() < .5 && d.w.lengthSq() < .6) { d.v.multiplyScalar(.93); d.w.multiplyScalar(.93); }
      if (unten < 4 || d.v.lengthSq() + d.w.lengthSq() > .06) still = false;
    }
    for (let a = 0; a < D.length; a++) for (let b = a + 1; b < D.length; b++) { const x = D[a], y = D[b]; t.subVectors(y.p, x.p); const l = t.length(); if (l >= 2 * R || l < 1e-4) continue; t.multiplyScalar(1 / l);
      if (Math.abs(t.y) > .5 && x.p.y < s && y.p.y < s * 1.8) { t.y *= .2; t.normalize(); } // nicht aufeinander liegen bleiben
      const vn = u.subVectors(y.v, x.v).dot(t), tiefe = (2 * R - l) * .12; x.p.addScaledVector(t, -tiefe); y.p.addScaledVector(t, tiefe); if (vn < 0) { const m = -.7 * vn; x.v.addScaledVector(t, -m); y.v.addScaledVector(t, m); u.set(t.z, 0, -t.x).multiplyScalar(m * .5); x.w.sub(u); y.w.sub(u); } still = false; }
    ruhig = still ? ruhig + 1 : 0; if (ruhig > 10) break;
  }
  const flach = Math.min(...D.map(d => { r.set(0, 1, 0).applyQuaternion(dq.copy(d.q).invert()); return Math.max(Math.abs(r.x), Math.abs(r.y), Math.abs(r.z)); }));
  const drin = D.every(d => Math.abs(d.p.x - feld.x) < feld.hx && Math.abs(d.p.z - feld.z) < feld.hz && d.p.y - feld.y < s * .6); bilder.push(D.map(d => ({ p: d.p.clone(), q: d.q.clone() })));
  return { bilder, gut: ruhig > 10 && flach > .995 && drin, note: flach + (drin ? 1 : 0) - bilder.length / 500 };
}

/** werfen: () => start. werte: Augen je Würfel. Liefert { ms, zeige(anteil, i, mesh), ende: [{p, q}] } */
export function fall(werfen, werte, feld, s, rund) {
  let best = null; for (let n = 0; n < 8; n++) { const x = rechne(werfen(), feld, s, rund); if (!best || (x.gut && !best.gut) || (x.gut === best.gut && x.note > best.note)) best = x; if (best.gut && best.bilder.length < 126) break; } // höchstens gut 2 s
  const B = best.bilder, letzt = B[B.length - 1], auf = V(0, 1, 0);
  const dreh = letzt.map((d, i) => { const l = auf.clone().applyQuaternion(d.q.clone().invert()), a = l.toArray(), n = a.reduce((m, x, j) => Math.abs(x) > Math.abs(a[m]) ? j : m, 0), o = [0, 0, 0]; o[n] = Math.sign(a[n]);
    // Rest-Schräge zum Schluss ausgleichen
    d.q.premultiply(new T.Quaternion().setFromUnitVectors(V(...o).applyQuaternion(d.q).normalize(), auf)); d.p.y = feld.y + s / 2; return new T.Quaternion().setFromUnitVectors(V(...ACHSEN[werte[i]]), V(...o)); });
  return { ms: (B.length - 1) * 1000 / 60, gut: best.gut, ende: letzt.map((d, i) => ({ p: d.p.clone(), q: d.q.clone().multiply(dreh[i]) })),
    zeige(t, i, m) { const f = Math.min(1, t) * (B.length - 1), n = Math.min(B.length - 2, f | 0), a = B[n][i], b = B[n + 1][i]; m.position.lerpVectors(a.p, b.p, f - n); m.quaternion.slerpQuaternions(a.q, b.q, f - n).multiply(dreh[i]); } };
}
