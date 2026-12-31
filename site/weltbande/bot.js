// Computer-Gegner. Spielt fair: nutzt nie Aufträge, Handkarten (nur deren Anzahl) oder den Stapel der anderen.
import { zufallAus } from './vertrag/zufall.js';
import { regeln, gebietsMap, gebieteVon } from './regeln.js';
/** @typedef {import('./vertrag/typen').Stand} Stand */
/** @typedef {import('./vertrag/typen').Karte} Karte */

/** Grobe Siegchance, wenn a Truppen gegen v Truppen bis zum Ende kämpfen */
const chance = (a, v) => a < 1 ? 0 : 1 / (1 + Math.exp(-1.7 * (a - 0.85 * v - 0.5) / Math.sqrt(0.9 * (a + v))));

/** @returns {import('./vertrag/typen').Aktion} */
export function bot(/** @type {Stand} */ s, /** @type {number} */ sitz, /** @type {Karte} */ karte, /** @type {string} */ zufall) {
  const w = zufallAus(zufall), e = regeln.erlaubt(s, sitz, karte), G = gebietsMap(karte), T = id => s.gebiete[id].truppen, wem = id => s.gebiete[id].sitz;
  const ich = s.spieler.find(p => p.sitz === sitz), m = ich?.mission ?? null, meine = gebieteVon(s, sitz);
  const feinde = id => G.get(id).nachbarn.filter(n => wem(n) !== sitz);
  /** Bestes Element, winziges Rauschen entscheidet bei Gleichstand
   * @template X @param {X[]} l @param {(x: X) => number} f @returns {X} */
  const beste = (l, f) => { let b = l[0], bw = -Infinity; for (const x of l) { const v = f(x) + w.bis(1000) / 5000; if (v > bw) { bw = v; b = x; } } return b; };
  const zweiMin = m?.t === 'gebiete' && m.mindestTruppen > 1;

  const kont = new Map(karte.kontinente.map(k => {
    const alle = karte.gebiete.filter(g => g.kontinent === k.id).map(g => g.id), n = alle.filter(id => wem(id) === sitz).length, erster = wem(alle[0]);
    return [k.id, { bonus: k.bonus, alle, n, anteil: n / alle.length, herr: typeof erster === 'number' && alle.every(id => wem(id) === erster) ? erster : null, ziel: m?.t === 'kontinente' && m.ids.includes(k.id) }];
  }));
  const K = id => kont.get(G.get(id).kontinent);

  /** Wie gern hätte ich dieses fremde Gebiet? */
  function wert(id) {
    const k = K(id), b = wem(id); let v = 1 + 1.5 * k.bonus * ((k.n + 1) / k.alle.length) ** 2 + 6 / k.alle.length;
    if (k.n + 1 === k.alle.length) v += 3 * k.bonus;
    if (k.herr !== null) v += 2 * k.bonus;
    if (k.ziel) v += 5;
    if (typeof b === 'number') {
      const p = s.spieler.find(p => p.sitz === b), rest = gebieteVon(s, b).length;
      if (rest <= 3) v += (4 - rest) * (2 + p.karten.length);
      if (m?.t === 'gegner' && m.sitz === b) v += 6;
    } else v -= 1;
    return v;
  }
  /** Wie wichtig sind mehr Truppen hier? */
  function front(id, dazu) {
    const f = feinde(id); if (!f.length) return -5;
    const angriff = Math.max(...f.map(n => wert(n) * chance(T(id) + dazu - 1, T(n)))), k = K(id);
    const druck = Math.max(0, ...f.filter(n => typeof wem(n) === 'number').map(T)) - T(id);
    return angriff + (k.herr === sitz || (k.ziel && k.n === k.alle.length) ? k.bonus * Math.min(1.5, Math.max(0, druck / 3 + 0.5)) : 0);
  }

  if (e.waehlen.length) return { t: 'waehlen', gebiet: beste(e.waehlen, id => {
    const k = K(id); return 5 * k.anteil + 8 * k.bonus / (k.alle.length ** 1.5) + 0.7 * G.get(id).nachbarn.filter(n => wem(n) === sitz).length + (k.ziel ? 4 : 0) - 0.1 * feinde(id).length;
  }) };

  if (e.tauschen) {
    const { saetze, pflicht } = e.tauschen;
    if (pflicht || s.getauschteSaetze >= 3) {
      const satz = beste(saetze, l => (l.some(k => wem2(k) === sitz) ? 2 : 0) - 3 * l.filter(k => k.startsWith('joker')).length);
      const eigen = satz.filter(k => wem2(k) === sitz), erst = eigen.length ? beste(eigen, k => front(k, 2)) : null; // die erste eigene Karte bekommt die 2 extra
      return { t: 'tauschen', karten: /** @type {[string, string, string]} */ (erst ? [erst, ...satz.filter(k => k !== erst)] : satz) };
    }
  }
  function wem2(k) { return s.gebiete[k]?.sitz; }

  if (e.setzen) {
    const { gebiete, max } = e.setzen;
    if (wem(gebiete[0]) === 'neutral') // Neutrale sollen dem Gegner im Weg stehen, nicht mir
      return { t: 'setzen', anzahl: 1, gebiet: beste(gebiete, id => { const f = G.get(id).nachbarn.map(wem); return f.filter(x => typeof x === 'number' && x !== sitz).length * 2 - f.filter(x => x === sitz).length - 0.4 * T(id); }) };
    if (s.phase === 'aufbauSetzen') return { t: 'setzen', anzahl: 1, gebiet: beste(gebiete, id => (feinde(id).length ? 1 : -5) + 6 * K(id).anteil + 8 * K(id).bonus / K(id).alle.length ** 1.5 + (K(id).ziel ? 3 : 0) - 0.6 * T(id)) };
    if (zweiMin && meine.length >= m.anzahl) { const duenn = gebiete.filter(id => T(id) < 2); if (duenn.length) return { t: 'setzen', gebiet: beste(duenn, () => 0), anzahl: 1 }; }
    return { t: 'setzen', gebiet: beste(gebiete, id => front(id, max)), anzahl: max };
  }
  if (e.verteidigen) return { t: 'verteidigen', wuerfel: e.verteidigen.maxWuerfel };

  if (e.nachruecken) {
    const { min, max } = e.nachruecken, { von, nach } = s.kampf, a = feinde(von).length, b = feinde(nach).length;
    const bleibt = zweiMin && max > min ? 1 : 0; let n = max - bleibt;
    if (a && !b) n = min;
    else if (a && b) { const fa = front(von, max), fb = front(nach, max); n = fa > 1.5 * fb ? min : K(von).herr === sitz ? Math.ceil(max * 0.7) : max - bleibt; }
    return { t: 'nachruecken', anzahl: Math.max(min, Math.min(max, n)) };
  }

  if (s.phase === 'angreifen') {
    let b = null, bw = 0;
    for (const x of e.angriffe) {
      const p = chance(T(x.von) - 1, T(x.nach)), v = wert(x.nach);
      const mut = !s.eroberungImZug ? 0.6 : v > 8 ? 0.62 : 0.74; // eine Karte pro Zug ist es immer wert
      if (p < mut || (T(x.von) < 4 && T(x.nach) > 1)) continue;
      const g = v * p + w.bis(1000) / 2000; if (g > bw) { bw = g; b = x; }
    }
    if (b) return { t: 'angreifen', von: b.von, nach: b.nach, wuerfel: b.maxWuerfel };
    return { t: 'angriffEnde' };
  }
  if (e.verlegen.length) {
    const innen = e.verlegen.filter(x => !feinde(x.von).length && x.nach.some(n => feinde(n).length));
    if (innen.length) { // größter Trupp im Hinterland geht an die beste Front
      const x = beste(innen, x => x.max), nach = beste(x.nach.filter(n => feinde(n).length), n => front(n, x.max));
      const anzahl = zweiMin ? x.max - 1 : x.max; if (anzahl > 0) return { t: 'verlegen', von: x.von, nach, anzahl };
    }
  }
  return { t: 'zugEnde' };
}
