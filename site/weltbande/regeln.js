// Spielregeln: rein und wiederholbar. Gleicher Stand + gleicher Eintrag = gleiches Ergebnis auf jedem Gerät.
import { zufallAus } from './vertrag/zufall.js';
import { bot } from './bot.js';

/** @typedef {import('./vertrag/typen').Stand} Stand */
/** @typedef {import('./vertrag/typen').Karte} Karte */
/** @typedef {import('./vertrag/typen').Ereignis} Ereignis */
/** @typedef {import('./vertrag/typen').Erlaubt} Erlaubt */
/** @typedef {import('./vertrag/typen').Mission} Mission */
/** @typedef {ReturnType<typeof zufallAus>} Zufall */
/** Arbeitsumgebung für genau einen Eintrag
 * @typedef {{ s: Stand, karte: Karte, w: Zufall, ev: Ereignis[] }} Lauf */

export const VERSION = 1; // hochzählen, sobald sich ein Ergebnis ändern kann
const STARTTRUPPEN = /** @type {Record<number, number>} */ ({ 2: 40, 3: 35, 4: 30, 5: 25 });
const SATZWERTE = [4, 6, 8, 10, 12, 15];
const PAARE = [['na', 'au'], ['na', 'af'], ['eu', 'au'], ['as', 'sa'], ['as', 'af']];

class Regelfehler extends Error {}
/** @returns {never} */
const nein = grund => { throw new Regelfehler(grund); };
const ganz = (n, min, max) => Number.isInteger(n) && n >= min && n <= max;

// ---------- Kleine Helfer, auch für Bot und Oberfläche ----------
const nachbarCache = new WeakMap();
/** @returns {Map<string, import('./vertrag/typen').Gebiet>} */
export function gebietsMap(/** @type {Karte} */ karte) {
  let m = nachbarCache.get(karte);
  if (!m) nachbarCache.set(karte, m = new Map(karte.gebiete.map(g => [g.id, g])));
  return m;
}
/** Truppen für den n-ten Satz der Partie, n ab 0 */
export const satzWert = n => n < 6 ? SATZWERTE[n] : 15 + 5 * (n - 5);
export const gebieteVon = (/** @type {Stand} */ s, sitz) => Object.keys(s.gebiete).filter(id => s.gebiete[id].sitz === sitz);
export const kontinenteVon = (/** @type {Stand} */ s, sitz, /** @type {Karte} */ karte) =>
  karte.kontinente.filter(k => karte.gebiete.every(g => g.kontinent !== k.id || s.gebiete[g.id]?.sitz === sitz));
/** Verstärkung zu Zugbeginn, ohne Kartensätze */
export const verstaerkung = (/** @type {Stand} */ s, sitz, /** @type {Karte} */ karte) =>
  Math.max(3, Math.floor(gebieteVon(s, sitz).length / 3)) + kontinenteVon(s, sitz, karte).reduce((n, k) => n + k.bonus, 0);
const symbol = (id, karte) => gebietsMap(karte).get(id)?.symbol ?? 'joker';
export function istSatz(/** @type {string[]} */ karten, /** @type {Karte} */ karte) {
  const echt = karten.map(k => symbol(k, karte)).filter(x => x !== 'joker'), arten = new Set(echt).size;
  return karten.length === 3 && (arten <= 1 || arten === echt.length);
}
/** @returns {[string, string, string][]} */
function saetze(hand, karte) {
  const r = /** @type {[string, string, string][]} */ ([]);
  for (let a = 0; a < hand.length; a++) for (let b = a + 1; b < hand.length; b++) for (let c = b + 1; c < hand.length; c++)
    if (istSatz([hand[a], hand[b], hand[c]], karte)) r.push([hand[a], hand[b], hand[c]]);
  return r;
}
/** Alle Gebiete, die über eine Kette eigener Gebiete erreichbar sind (ohne Start) */
function verbunden(/** @type {Stand} */ s, von, /** @type {Karte} */ karte) {
  const sitz = s.gebiete[von].sitz, G = gebietsMap(karte), da = new Set([von]);
  for (const id of da) for (const n of G.get(id).nachbarn) if (s.gebiete[n].sitz === sitz) da.add(n);
  da.delete(von); return [...da];
}
const spieler = (/** @type {Stand} */ s, sitz) => s.spieler.find(p => p.sitz === sitz);
const dabei = (/** @type {Stand} */ s) => s.spieler.filter(p => !p.raus);
/** Zu zweit: es gibt eine neutrale Armee */
const zuZweit = (/** @type {Stand} */ s) => s.spieler.length === 2;
/** Nächster Sitz im Uhrzeigersinn, der noch mitspielt */
function naechster(/** @type {Stand} */ s, sitz) {
  const l = s.spieler, i = l.findIndex(p => p.sitz === sitz);
  for (let k = 1; k <= l.length; k++) { const p = l[(i + k) % l.length]; if (!p.raus) return p.sitz; }
  return sitz;
}
const zahlAuf42 = (n, karte) => Math.ceil(n * karte.gebiete.length / 42); // echte Karte: genau n. Testkarten: verkleinert

/** Hat der Spieler seinen Auftrag erfüllt? */
export function auftragErfuellt(/** @type {Stand} */ s, sitz, /** @type {Karte} */ karte) {
  const m = spieler(s, sitz)?.mission; if (!m) return false;
  if (m.t === 'gegner') return !!spieler(s, m.sitz)?.raus && gebieteVon(s, m.sitz).length === 0;
  if (m.t === 'gebiete') return gebieteVon(s, sitz).filter(id => s.gebiete[id].truppen >= m.mindestTruppen).length >= m.anzahl;
  const hat = new Set(kontinenteVon(s, sitz, karte).map(k => k.id)); return m.ids.every(id => hat.has(id));
}

// ---------- Leerer Stand ----------
/** @returns {Stand} */
export function leer() {
  return { phase: 'leer', runde: 0, optionen: { modus: 'welt', aufbau: 'austeilen', verteidigung: 'selbst' }, spieler: [], beginner: 0, amZug: 0, wartetAuf: null,
    gebiete: {}, neutralVorrat: 0, reserve: 0, kampf: null, eroberungImZug: false, stapel: [], ablage: [], getauschteSaetze: 0, sieger: [] };
}

// ---------- Start und Aufbau ----------
/** Höchster Wurf gewinnt, bei Gleichstand würfeln die Besten nochmal (je Runde ein Ereignis) */
function startwurf(/** @type {Lauf} */ { s, w, ev }) {
  let im = dabei(s).map(p => p.sitz);
  for (;;) {
    const wuerfe = im.map(sitz => ({ sitz, auge: w.wuerfel() })), max = Math.max(...wuerfe.map(x => x.auge));
    ev.push({ t: 'startwurf', wuerfe });
    im = wuerfe.filter(x => x.auge === max).map(x => x.sitz);
    if (im.length === 1) return im[0];
  }
}
function starten(/** @type {Lauf} */ L, a) {
  const { s, karte, w } = L, o = a.optionen, l = a.spieler;
  if (s.phase !== 'leer') nein('laeuftSchon');
  if (a.regelVersion !== VERSION) nein('alteVersion');
  if (a.karte !== karte.id) nein('falscheKarte');
  if (!o || !['welt', 'mission'].includes(o.modus) || !['austeilen', 'waehlen'].includes(o.aufbau) || !['auto', 'selbst'].includes(o.verteidigung)) nein('optionen');
  if (!Array.isArray(l) || !ganz(l.length, 2, 5)) nein('spielerzahl');
  if (!l.every(p => p && ganz(p.sitz, 0, 4) && ganz(p.farbe, 0, 4) && typeof p.name === 'string') || new Set(l.map(p => p.sitz)).size !== l.length || new Set(l.map(p => p.farbe)).size !== l.length) nein('spieler');

  const zwei = l.length === 2;
  // Den Aufbau legt das Original fest, o.aufbau wird darum überschrieben: Aufträge = austeilen, klassisch = frei wählen, zu zweit = austeilen ohne Aufträge.
  const modus = zwei ? 'welt' : o.modus;
  s.optionen = { modus, aufbau: zwei || modus === 'mission' ? 'austeilen' : 'waehlen', verteidigung: o.verteidigung };
  s.spieler = [...l].sort((x, y) => x.sitz - y.sitz).map(p => ({ sitz: p.sitz, name: p.name, farbe: p.farbe, bot: !!p.bot, raus: false, vorrat: STARTTRUPPEN[l.length], karten: [], mission: null, ausgeschaltetVon: null }));
  const ids = karte.gebiete.map(g => g.id);
  for (const id of ids) s.gebiete[id] = { sitz: null, truppen: 0 };
  s.beginner = s.amZug = s.wartetAuf = startwurf(L);

  if (s.optionen.modus === 'mission') {
    const da = new Set(karte.kontinente.map(k => k.id));
    const m = /** @type {Mission[]} */ ([
      { t: 'gebiete', anzahl: zahlAuf42(24, karte), mindestTruppen: 1 }, { t: 'gebiete', anzahl: zahlAuf42(18, karte), mindestTruppen: 2 },
      ...PAARE.filter(p => p.every(k => da.has(k))).map(ids => ({ t: 'kontinente', ids: [...ids] })),
      ...s.spieler.map(p => ({ t: 'gegner', sitz: p.sitz }))]); // nur Farben, die mitspielen
    const gemischt = w.mischen(m);
    s.spieler.forEach((p, i) => { const x = gemischt[i]; p.mission = x.t === 'gegner' && x.sitz === p.sitz ? { t: 'gebiete', anzahl: zahlAuf42(24, karte), mindestTruppen: 1 } : x; });
  }
  if (s.optionen.aufbau === 'austeilen') {
    if (zwei) s.neutralVorrat = STARTTRUPPEN[2];
    const start = s.spieler.findIndex(p => p.sitz === s.beginner), n = zwei ? 3 : l.length;
    w.mischen(ids).forEach((id, i) => {
      const p = i % n === 2 && zwei ? null : s.spieler[(start + i % n) % l.length];
      s.gebiete[id] = { sitz: p ? p.sitz : 'neutral', truppen: 1 };
      if (p) p.vorrat--; else s.neutralVorrat--;
    });
    s.phase = 'aufbauSetzen'; setzRunde(L, s.beginner);
  } else s.phase = 'aufbauWaehlen';
  s.stapel = w.mischen([...ids, 'joker1', 'joker2']);
}
/** Gibt `sitz` (oder dem nächsten mit Vorrat) die Setzrunde. Hat keiner mehr was, geht das Spiel los. */
function setzRunde(/** @type {Lauf} */ L, sitz) {
  const { s } = L;
  for (let i = 0; i < s.spieler.length; i++, sitz = naechster(s, sitz)) {
    const p = spieler(s, sitz); if (p.raus || !p.vorrat) continue;
    s.amZug = s.wartetAuf = sitz; s.reserve = zuZweit(s) ? Math.min(2, p.vorrat) : 0; return;
  }
  // Ausgeteilt: neuer Wurf um den ersten Zug. Frei gewählt oder zu zweit: Wer angefangen hat, macht auch den ersten Zug.
  if (s.optionen.aufbau === 'austeilen' && !zuZweit(s)) s.beginner = startwurf(L);
  else if (spieler(s, s.beginner).raus) s.beginner = naechster(s, s.beginner);
  s.runde = 1; zugBeginn(L, s.beginner);
}
function waehlenWeiter(/** @type {Lauf} */ L, sitz) {
  const { s } = L;
  if (gebieteVon(s, null).length) s.amZug = s.wartetAuf = naechster(s, sitz);
  else { s.phase = 'aufbauSetzen'; setzRunde(L, naechster(s, sitz)); }
}

// ---------- Zug ----------
function zugBeginn(/** @type {Lauf} */ { s, karte, ev }, sitz) {
  Object.assign(s, { phase: 'verstaerken', amZug: sitz, wartetAuf: sitz, reserve: verstaerkung(s, sitz, karte), kampf: null, eroberungImZug: false });
  ev.push({ t: 'zugBeginn', sitz, truppen: s.reserve });
}
function naechsterZug(/** @type {Lauf} */ L) {
  const { s } = L, l = s.spieler, n = l.length, platz = x => l.findIndex(p => p.sitz === x), abstand = x => (platz(x) - platz(s.beginner) + n) % n;
  const neu = naechster(s, s.amZug);
  if (abstand(neu) <= abstand(s.amZug)) s.runde++;
  zugBeginn(L, neu);
}
function karteZiehen(/** @type {Lauf} */ { s, w, ev }) {
  if (!s.eroberungImZug) return;
  s.eroberungImZug = false;
  if (!s.stapel.length) { s.stapel = w.mischen(s.ablage); s.ablage = []; }
  const k = s.stapel.pop(); if (!k) return;
  spieler(s, s.amZug).karten.push(k); ev.push({ t: 'karteGezogen', sitz: s.amZug, karte: k });
}
function tauschen(/** @type {Lauf} */ { s, karte, ev }, sitz, karten) {
  const p = spieler(s, sitz);
  if (!Array.isArray(karten) || karten.length !== 3 || new Set(karten).size !== 3 || !karten.every(k => p.karten.includes(k))) nein('karten');
  if (!istSatz(karten, karte)) nein('keinSatz');
  const truppen = satzWert(s.getauschteSaetze++);
  p.karten = p.karten.filter(k => !karten.includes(k)); s.ablage.push(...karten); s.reserve += truppen;
  ev.push({ t: 'getauscht', sitz, karten: [...karten], truppen });
  // Zeigt eine Karte ein eigenes Gebiet: 2 extra genau dorthin. Bei mehreren zählt die erste in der gesendeten Reihenfolge.
  const eigen = karten.find(k => s.gebiete[k]?.sitz === sitz);
  if (eigen) { s.gebiete[eigen].truppen += 2; ev.push({ t: 'gesetzt', sitz, gebiet: eigen, anzahl: 2 }); }
}

// ---------- Kampf ----------
/** Verluste aus zwei Würfelreihen. Höchster gegen höchsten, bei Gleichstand gewinnt die Abwehr. */
export function verluste(/** @type {number[]} */ angriff, /** @type {number[]} */ abwehr) {
  const ab = (x, y) => y - x, a = [...angriff].sort(ab), v = [...abwehr].sort(ab); let va = 0, vv = 0;
  for (let i = 0; i < Math.min(a.length, v.length); i++) if (a[i] > v[i]) vv++; else va++;
  return { angriff: va, abwehr: vv };
}
/** Ein Wurf. true = erobert */
function wurf(/** @type {Lauf} */ L, verteidiger) {
  const { s, w, ev } = L, k = s.kampf, A = s.gebiete[k.von], V = s.gebiete[k.nach], reihe = n => Array.from({ length: n }, w.wuerfel).sort((x, y) => y - x);
  const angriff = reihe(k.angreifer), abwehr = reihe(verteidiger), v = verluste(angriff, abwehr);
  A.truppen -= v.angriff; V.truppen -= v.abwehr; k.verteidiger = verteidiger;
  ev.push({ t: 'wurf', von: k.von, nach: k.nach, angriff, abwehr, verlustAngriff: v.angriff, verlustAbwehr: v.abwehr });
  if (V.truppen > 0) { s.kampf = null; s.phase = 'angreifen'; s.wartetAuf = s.amZug; return false; }

  const vorher = V.sitz, sitz = s.amZug;
  V.sitz = sitz; s.eroberungImZug = true; k.mindestNachruecken = k.angreifer; s.phase = 'nachruecken'; s.wartetAuf = sitz;
  ev.push({ t: 'erobert', sitz, gebiet: k.nach, vorher });
  if (typeof vorher === 'number' && !gebieteVon(s, vorher).length) {
    const p = spieler(s, vorher), ich = spieler(s, sitz);
    p.raus = true; p.ausgeschaltetVon = sitz; ich.karten.push(...p.karten); p.karten = [];
    ev.push({ t: 'ausgeschieden', sitz: vorher, durch: sitz });
  }
  return true;
}
/** Muss oder kann hier niemand wählen, wird sofort gewürfelt. */
function abwehrOhneFrage(/** @type {Stand} */ s, ziel) {
  if (s.optionen.verteidigung === 'auto' || ziel.truppen === 1) return true;
  const p = typeof ziel.sitz === 'number' ? spieler(s, ziel.sitz) : spieler(s, naechster(s, s.amZug)); // neutral: der Gegner würfelt
  return p.raus || p.bot; // Bots und aufgegebene Armeen nehmen immer alle erlaubten Würfel, weniger ist nie besser
}
function nachruecken(/** @type {Lauf} */ { s, ev }, anzahl) {
  const { von, nach } = s.kampf;
  s.gebiete[von].truppen -= anzahl; s.gebiete[nach].truppen += anzahl;
  ev.push({ t: 'bewegt', sitz: s.amZug, von, nach, anzahl });
  s.kampf = null;
  s.phase = spieler(s, s.amZug).karten.length >= 6 ? 'pflichtTausch' : 'angreifen'; // 6+ Karten gibt es hier nur nach einem Ausschalten
}
function nachWurf(/** @type {Lauf} */ L, erobert) {
  const { s } = L; if (!erobert) return;
  // Sieg gilt sofort beim Erobern, die Pflicht-Truppen rücken dabei noch nach
  const probe = structuredClone(s); nachruecken({ ...L, s: probe, ev: [] }, s.kampf.mindestNachruecken);
  if (siegerVon(probe, L.karte).length || s.gebiete[s.kampf.von].truppen - 1 === s.kampf.mindestNachruecken) nachruecken(L, s.kampf.mindestNachruecken);
}

// ---------- Ende ----------
/** @returns {number[]} */
function siegerVon(/** @type {Stand} */ s, karte) {
  const l = dabei(s); if (l.length === 1) return [l[0].sitz];
  if (s.optionen.modus !== 'mission' || ['leer', 'aufbauWaehlen', 'aufbauSetzen'].includes(s.phase)) return [];
  return l.filter(p => auftragErfuellt(s, p.sitz, karte)).map(p => p.sitz);
}
/** Aufgeben: Die Truppen bleiben stehen, wehren sich, greifen aber nie mehr an. */
function aufgeben(/** @type {Lauf} */ L, sitz) {
  const { s, karte, ev } = L, p = spieler(s, sitz);
  p.raus = true; p.vorrat = 0; ev.push({ t: 'ausgeschieden', sitz, durch: null });
  if (!gebieteVon(s, sitz).length) // nur beim freien Wählen möglich: niemand kann ihn mehr ausschalten
    for (const q of s.spieler) if (q.mission?.t === 'gegner' && q.mission.sitz === sitz) q.mission = { t: 'gebiete', anzahl: zahlAuf42(24, karte), mindestTruppen: 1 };
  if (dabei(s).length === 1) { if (s.phase === 'nachruecken') nachruecken(L, s.kampf.mindestNachruecken); return; }
  if (s.phase === 'verteidigen' && s.wartetAuf === sitz) return nachWurf(L, wurf(L, Math.min(2, s.gebiete[s.kampf.nach].truppen)));
  if (s.amZug !== sitz) return;
  if (s.phase === 'aufbauWaehlen') return waehlenWeiter(L, sitz);
  if (s.phase === 'aufbauSetzen') return setzRunde(L, naechster(s, sitz));
  if (s.phase === 'nachruecken') nachruecken(L, s.kampf.mindestNachruecken);
  naechsterZug(L);
}

// ---------- Eine Aktion ausführen ----------
function ausfuehren(/** @type {Lauf} */ L, sitz, /** @type {any} */ a) {
  const { s, karte, ev } = L;
  if (a.t === 'start') return starten(L, a);
  if (s.phase === 'leer') nein('nichtGestartet');
  if (s.phase === 'ende') nein('vorbei');
  if (a.t === 'aufgeben') { const p = spieler(s, sitz); if (!p || p.raus) nein('nichtDabei'); return aufgeben(L, sitz); }
  if (sitz !== s.wartetAuf) nein('nichtDran');
  const p = spieler(s, sitz), gebiet = id => typeof id === 'string' && Object.hasOwn(s.gebiete, id) ? s.gebiete[id] : nein('gebiet');
  const phase = (...x) => { if (!x.includes(s.phase)) nein('falschePhase'); };

  switch (a.t) {
    case 'waehlen': {
      phase('aufbauWaehlen'); const g = gebiet(a.gebiet); if (g.sitz !== null) nein('besetzt');
      g.sitz = sitz; g.truppen = 1; p.vorrat--; ev.push({ t: 'gesetzt', sitz, gebiet: a.gebiet, anzahl: 1 });
      return waehlenWeiter(L, sitz);
    }
    case 'setzen': {
      phase('aufbauSetzen', 'verstaerken', 'pflichtTausch');
      const g = gebiet(a.gebiet), e = regeln.erlaubt(s, sitz, karte).setzen;
      if (!e) nein('erstTauschen');
      if (!e.gebiete.includes(a.gebiet)) nein('nichtDeins');
      if (!ganz(a.anzahl, 1, e.max)) nein('anzahl');
      g.truppen += a.anzahl; ev.push({ t: 'gesetzt', sitz, gebiet: a.gebiet, anzahl: a.anzahl });
      if (s.phase === 'aufbauSetzen') {
        if (g.sitz === 'neutral') s.neutralVorrat--;
        else { p.vorrat -= a.anzahl; if (zuZweit(s)) s.reserve -= a.anzahl; }
        // Zu zweit: erst 2 eigene, dann 1 neutrale, dann ist der andere dran
        if (zuZweit(s) && (s.reserve || (g.sitz !== 'neutral' && s.neutralVorrat))) return;
        return setzRunde(L, naechster(s, sitz));
      }
      s.reserve -= a.anzahl; if (!s.reserve) s.phase = 'angreifen';
      return;
    }
    case 'tauschen':
      phase('verstaerken', 'pflichtTausch');
      if (s.phase === 'pflichtTausch' && p.karten.length <= 4) nein('genugGetauscht');
      return tauschen(L, sitz, a.karten);
    case 'angreifen': {
      phase('angreifen'); const A = gebiet(a.von), V = gebiet(a.nach);
      if (A.sitz !== sitz) nein('nichtDeins'); if (V.sitz === sitz) nein('eigenesGebiet');
      if (!gebietsMap(karte).get(a.von).nachbarn.includes(a.nach)) nein('keinNachbar');
      if (!ganz(a.wuerfel, 1, Math.min(3, A.truppen - 1))) nein('wuerfel');
      if (a.serie && s.optionen.verteidigung !== 'auto') nein('serieNurAuto');
      s.kampf = { von: a.von, nach: a.nach, angreifer: a.wuerfel, verteidiger: null, mindestNachruecken: 0 };
      if (!abwehrOhneFrage(s, V)) { s.phase = 'verteidigen'; s.wartetAuf = typeof V.sitz === 'number' ? V.sitz : naechster(s, sitz); return; }
      const kampf = s.kampf; let erobert = false;
      // Serie: gleiche Würfelzahl wiederholen, bis erobert ist oder die Truppen dafür nicht mehr reichen
      do { s.kampf = kampf; erobert = wurf(L, Math.min(2, V.truppen)); } while (a.serie && !erobert && A.truppen > a.wuerfel);
      return nachWurf(L, erobert);
    }
    case 'verteidigen':
      phase('verteidigen'); if (!ganz(a.wuerfel, 1, Math.min(2, s.gebiete[s.kampf.nach].truppen))) nein('wuerfel');
      return nachWurf(L, wurf(L, a.wuerfel));
    case 'nachruecken':
      phase('nachruecken'); if (!ganz(a.anzahl, s.kampf.mindestNachruecken, s.gebiete[s.kampf.von].truppen - 1)) nein('anzahl');
      return nachruecken(L, a.anzahl);
    case 'angriffEnde': phase('angreifen'); karteZiehen(L); s.phase = 'verlegen'; return;
    case 'verlegen': {
      phase('verlegen'); const A = gebiet(a.von), N = gebiet(a.nach);
      if (A.sitz !== sitz || N.sitz !== sitz) nein('nichtDeins');
      if (!verbunden(s, a.von, karte).includes(a.nach)) nein('nichtVerbunden');
      if (!ganz(a.anzahl, 1, A.truppen - 1)) nein('anzahl');
      A.truppen -= a.anzahl; N.truppen += a.anzahl; ev.push({ t: 'bewegt', sitz, von: a.von, nach: a.nach, anzahl: a.anzahl });
      return zugEnde(L);
    }
    case 'zugEnde': phase('angreifen', 'verlegen'); karteZiehen(L); return zugEnde(L);
    default: nein('unbekannt');
  }
}
/** Erst schauen, ob jemand gewonnen hat (18 Gebiete mit je 2+ kann durchs Verlegen klappen), dann weiter */
function zugEnde(/** @type {Lauf} */ L) { if (!siegerVon(L.s, L.karte).length) naechsterZug(L); }

/** @type {import('./vertrag/typen').Regeln} */
export const regeln = {
  version: VERSION, leer, bot,
  anwenden(stand, e, karte) {
    const s = structuredClone(stand), ev = /** @type {Ereignis[]} */ ([]);
    if (!e?.aktion || typeof e.zufall !== 'string' || !/^[0-9a-f]{32}$/.test(e.zufall)) return { fehler: 'ungueltig' };
    const L = { s, karte, w: zufallAus(e.zufall), ev };
    try { ausfuehren(L, e.sitz, e.aktion); } catch (x) { if (x instanceof Regelfehler) return { fehler: x.message }; throw x; }
    const sieger = siegerVon(s, karte);
    if (sieger.length) { Object.assign(s, { phase: 'ende', wartetAuf: null, kampf: null, reserve: 0, sieger }); ev.push({ t: 'sieg', sitze: [...sieger] }); }
    return { stand: s, ereignisse: ev };
  },
  erlaubt(s, sitz, karte) {
    /** @type {Erlaubt} */
    const r = { waehlen: [], setzen: null, tauschen: null, angriffe: [], verteidigen: null, nachruecken: null, verlegen: [], angriffEnde: false, zugEnde: false };
    if (s.wartetAuf === null || s.wartetAuf !== sitz) return r;
    const p = spieler(s, sitz), meine = gebieteVon(s, sitz), G = gebietsMap(karte), n = p.karten.length;
    switch (s.phase) {
      case 'aufbauWaehlen': r.waehlen = gebieteVon(s, null); break;
      case 'aufbauSetzen':
        r.setzen = !zuZweit(s) ? { gebiete: meine, max: 1 } : s.reserve ? { gebiete: meine, max: s.reserve } : { gebiete: gebieteVon(s, 'neutral'), max: 1 }; break;
      case 'verstaerken': case 'pflichtTausch': {
        const pflicht = n >= 5, l = s.phase === 'verstaerken' || pflicht ? saetze(p.karten, karte) : [];
        if (l.length) r.tauschen = { saetze: l, pflicht };
        if (!pflicht) r.setzen = { gebiete: meine, max: s.reserve };
        break;
      }
      case 'angreifen':
        for (const von of meine) { const t = s.gebiete[von].truppen; if (t > 1) for (const nach of G.get(von).nachbarn) if (s.gebiete[nach].sitz !== sitz) r.angriffe.push({ von, nach, maxWuerfel: /** @type {1|2|3} */ (Math.min(3, t - 1)) }); }
        r.angriffEnde = r.zugEnde = true; break;
      case 'verteidigen': r.verteidigen = { maxWuerfel: s.gebiete[s.kampf.nach].truppen > 1 ? 2 : 1 }; break;
      case 'nachruecken': r.nachruecken = { min: s.kampf.mindestNachruecken, max: s.gebiete[s.kampf.von].truppen - 1 }; break;
      case 'verlegen':
        for (const von of meine) { const max = s.gebiete[von].truppen - 1; if (max > 0) { const nach = verbunden(s, von, karte); if (nach.length) r.verlegen.push({ von, nach, max }); } }
        r.zugEnde = true;
    }
    return r;
  }
};
