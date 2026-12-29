// Spiellogik ohne Grafik. Läuft jetzt lokal im Browser und später unverändert in einem Server-Raum:
// Eingaben rein (eingabe / aktion), schritt() mit festem Takt, Zustand und Ereignisse raus.
export const TAKT = 1 / 30;

export const KRIEGER = {
  leben: 120, ausdauer: 100, tempo: 6.4, radius: .55,
  kombo: [
    { dauer: .46, treffer: .17, weiter: .3, schaden: 13, reichweite: 3, bogen: 1.15, schub: 5, stoss: 3 },
    { dauer: .46, treffer: .17, weiter: .3, schaden: 15, reichweite: 3, bogen: 1.25, schub: 5, stoss: 3 },
    { dauer: .66, treffer: .27, weiter: .52, schaden: 24, reichweite: 3.2, bogen: 1, schub: 7, stoss: 8 },
  ],
  schwer: { dauer: .72, treffer: .24, voll: .75, min: 26, max: 58, radius: 3.4, kosten: 18 },
  rolle: { dauer: .46, tempo: 13, schutzAb: .02, schutzBis: .36, kosten: 24 },
  wirbel: { dauer: .95, takte: [.18, .42, .66], schaden: 14, radius: 3.3, abklingzeit: 8 },
  perfekt: .24, trank: { anzahl: 3, heilung: .45, abklingzeit: 1.2 },
};

// Gegnerarten. Alle Werte an einer Stelle, damit neue Gegner nur eine Zeile sind.
export const ARTEN = {
  knochling: { name: 'Knochling', leben: 46, tempo: 5, radius: .5, groesse: .8, sicht: 10, leine: 24, standfest: 24, ep: 12, gold: [3, 7],
    angriffe: { hieb: { ausholen: .64, danach: .75, schaden: 9, reichweite: 2.6, bogen: .95, blockbar: true } } },
  waechter: { name: 'Skelettwächter', leben: 150, tempo: 4.1, radius: .7, groesse: 1, sicht: 11.5, leine: 26, standfest: 58, ep: 30, gold: [9, 15],
    angriffe: {
      hieb: { ausholen: .72, danach: .6, schaden: 17, reichweite: 3.1, bogen: 1.05, blockbar: true },
      doppel: { ausholen: .6, danach: .65, schaden: 13, reichweite: 3.1, bogen: 1.15, blockbar: true, zweiter: .55 },
      wucht: { ausholen: 1.15, danach: 1.15, schaden: 32, radius: 3.1, blockbar: false },
    } },
  boss: { name: 'Grabfürst Morvain', leben: 1050, tempo: 3.7, radius: 1.15, groesse: 1.75, sicht: 12, leine: 30, standfest: 150, ep: 140, gold: [60, 80], ruf: [.62, .3],
    angriffe: {
      hieb: { ausholen: .9, danach: .7, schaden: 22, reichweite: 4.5, bogen: 1.1, blockbar: true },
      doppel: { ausholen: .8, danach: .8, schaden: 17, reichweite: 4.5, bogen: 1.2, blockbar: true, zweiter: .6 },
      wucht: { ausholen: 1.25, danach: 1.2, schaden: 38, radius: 3.8, blockbar: false },
      runde: { ausholen: 1.35, danach: 1.3, schaden: 34, radius: 5.8, blockbar: false, selbst: true },
    } },
  puppe: { name: 'Übungspuppe', leben: 1e6, tempo: 0, radius: .45, groesse: 1, sicht: 0, leine: 0, standfest: 1e9, ep: 0, gold: [0, 0], angriffe: {} },
};
export const NEUER_STAND = () => ({ stufe: 1, ep: 0, gold: 0, waffe: 0, beutel: 0, klinge: false, auftrag: 0, laeufe: 0, siege: 0 });
export const epBis = stufe => 50 + stufe * 40;
export const AUSBAU = { waffe: [40, 90, 160], beutel: [50, 120] };

const winkel = a => Math.atan2(Math.sin(a), Math.cos(a));
const abstand = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const klemme = (v, a, b) => Math.max(a, Math.min(b, v));

export class Raum {
  constructor(karte, saat = 7) {
    this.karte = karte; this.zeit = 0; this.saat = saat; this.spieler = new Map(); this.gegner = new Map(); this.ereignisse = []; this.nummer = 0; this.offen = false; this.truhe = false; this.besiegt = 0;
    for (const [typ, x, z, gruppe] of karte.gegner || []) this.neuerGegner(typ, x, z, gruppe);
  }
  neuerGegner(typ, x, z, gruppe, zustand) {
    const id = 'g' + ++this.nummer, art = ARTEN[typ];
    const g = { id, typ, art, gruppe, heim: { x, z }, x, z, vx: 0, vz: 0, blick: .4 + this.nummer, zustand: zustand || (typ === 'puppe' ? 'puppe' : 'schlaf'), t: 0, leben: art.leben, maxLeben: art.leben,
      ziel: null, angriff: null, getroffen: false, wut: 0, zuckPause: 0, taumelPause: 0, pause: 0, kreis: 1, mx: 0, mz: 0, nr: 0, rufe: 0 };
    this.gegner.set(id, g); return g;
  }
  lebend(gruppe) { let n = 0; for (const g of this.gegner.values()) if (g.gruppe === gruppe && g.zustand !== 'tot') n++; return n; }
  zufall() { this.saat = (this.saat * 16807) % 2147483647; return this.saat / 2147483647; }
  melde(t, d) { this.ereignisse.push({ t, ...d }); }
  leereEreignisse() { const e = this.ereignisse; this.ereignisse = []; return e; }

  beitreten(id, stand = NEUER_STAND(), ort = this.karte.orte.start) {
    const p = {
      id, stand, punkt: [ort[0], ort[1]], x: ort[0], z: ort[1], vx: 0, vz: 0, blick: ort[2] ?? Math.PI, zustand: 'frei', t: 0, nr: 0,
      leben: 0, maxLeben: 0, maxTraenke: 0, staerke: 1, ausdauer: KRIEGER.ausdauer, ausdauerPause: 0, traenke: KRIEGER.trank.anzahl, trankCd: 0,
      wirbelCd: 0, kombo: 0, ladung: 0, blockSeit: 9, getroffen: false, takt: 0, wunsch: null, wunschT: 0, kampf: 9, siege: 0,
      ein: { x: 0, z: 0, block: false, halten: false }, haltZeit: 0, laeuft: 0,
    };
    this.werte(p); p.leben = p.maxLeben; p.traenke = p.maxTraenke; this.spieler.set(id, p); return p;
  }
  // Stufe und Ausrüstung in Kampfwerte umrechnen
  werte(p) { const s = p.stand; p.maxLeben = KRIEGER.leben + (s.stufe - 1) * 14; p.staerke = 1 + (s.stufe - 1) * .07 + s.waffe * .1 + (s.klinge ? .15 : 0); p.maxTraenke = KRIEGER.trank.anzahl + s.beutel; }
  belohne(p, ep, gold, x, z) {
    const s = p.stand; s.ep += ep; s.gold += gold; this.melde('beute', { id: p.id, ep, gold, x, z });
    while (s.ep >= epBis(s.stufe)) { s.ep -= epBis(s.stufe); s.stufe++; this.werte(p); p.leben = p.maxLeben; this.melde('aufstieg', { id: p.id, stufe: s.stufe, x: p.x, z: p.z }); }
  }
  kaufe(id, was) {
    const p = this.spieler.get(id), preis = AUSBAU[was][p.stand[was]]; if (preis == null || p.stand.gold < preis) return false;
    p.stand.gold -= preis; p.stand[was]++; this.werte(p); p.traenke = p.maxTraenke; return true;
  }
  oeffneTruhe(id) {
    const p = this.spieler.get(id), o = this.karte.orte.truhe; if (this.truhe || !o || Math.hypot(p.x - o[0], p.z - o[1]) > 3.4) return false;
    this.truhe = true; const neu = !p.stand.klinge; p.stand.klinge = true; this.werte(p); this.belohne(p, 20, 25, o[0], o[1]); this.melde('truhe', { id, neu }); return true;
  }
  eingabe(id, e) { const p = this.spieler.get(id); if (p) Object.assign(p.ein, e); }
  aktion(id, name) { const p = this.spieler.get(id); if (p) { p.wunsch = name; p.wunschT = .28; } }
  setze(w, zustand) { w.zustand = zustand; w.t = 0; w.getroffen = false; w.nr++; }

  schritt() {
    this.zeit += TAKT;
    for (const p of this.spieler.values()) this.spielerSchritt(p);
    for (const g of this.gegner.values()) this.gegnerSchritt(g);
    for (const p of this.spieler.values()) { this.bewege(p, KRIEGER.radius); }
    for (const g of this.gegner.values()) { if (g.typ !== 'puppe') this.bewege(g, g.art.radius); }
    for (const p of this.spieler.values()) if (p.zustand !== 'tot' && p.zustand !== 'rolle') for (const g of this.gegner.values()) {
      if (g.zustand === 'tot' || g.zustand === 'schlaf' || g.zustand === 'puppe') continue;
      const d = abstand(p, g), m = KRIEGER.radius + g.art.radius + .15;
      if (d < m && d > .001) { const k = (m - d) / d; p.x += (p.x - g.x) * k * .8; p.z += (p.z - g.z) * k * .8; g.x -= (p.x - g.x) * k * .2; g.z -= (p.z - g.z) * k * .2; }
    }
    const l = [...this.gegner.values()].filter(g => !['tot', 'schlaf', 'puppe'].includes(g.zustand));   // Gegner stehen nicht ineinander
    for (let i = 0; i < l.length; i++) for (let j = i + 1; j < l.length; j++) { const a = l[i], b = l[j], d = abstand(a, b) || .01, m = a.art.radius + b.art.radius + .35; if (d < m) { const k = (m - d) / d * .5; a.x += (a.x - b.x) * k; a.z += (a.z - b.z) * k; b.x -= (a.x - b.x) * k; b.z -= (a.z - b.z) * k; } }
    const K = this.karte;
    if (!K.sicher && K.orte.tor && !this.offen && !this.lebend(4) && !this.lebend(2)) { this.offen = true; this.melde('toroffen', {}); }
    if (K.orte.punkte) for (const p of this.spieler.values()) K.orte.punkte.forEach(([x, z], i) => { p.rast = p.rast || new Set([0]); if (!p.rast.has(i) && Math.hypot(p.x - x, p.z - z) < 4) { p.rast.add(i); p.punkt = [x + (p.x - x) * .8, z + (p.z - z) * .8]; p.leben = p.maxLeben; p.traenke = p.maxTraenke; this.melde('rast', { id: p.id, x, z }); } });
  }

  bewege(w, r) {
    w.x += w.vx * TAKT; w.z += w.vz * TAKT;
    const K = this.karte;
    for (const [x, z, hr] of K.kreise) {
      const dx = w.x - x, dz = w.z - z, m = hr + r; if (Math.abs(dx) > m || Math.abs(dz) > m) continue; const d = Math.hypot(dx, dz);
      if (d < m && d > .001) { w.x = x + dx / d * m; w.z = z + dz / d * m; }
    }
    const kasten = ([x, z, a, b, ry]) => {
      const dx = w.x - x, dz = w.z - z, m = a + b + r; if (Math.abs(dx) > m || Math.abs(dz) > m) return;
      const c = Math.cos(ry), s = Math.sin(ry); let u = dx * c - dz * s, v = dx * s + dz * c; if (Math.abs(u) >= a + r || Math.abs(v) >= b + r) return;
      const cu = klemme(u, -a, a), cv = klemme(v, -b, b), eu = u - cu, ev = v - cv, d = Math.hypot(eu, ev);
      if (d >= r) return;
      if (d > .001) { u = cu + eu / d * r; v = cv + ev / d * r; } else if (a - Math.abs(u) < b - Math.abs(v)) u = Math.sign(u || 1) * (a + r); else v = Math.sign(v || 1) * (b + r);
      w.x = x + u * c + v * s; w.z = z - u * s + v * c;
    };
    K.kasten.forEach(kasten); if (!K.sicher && K.orte.tor && !this.offen) kasten(K.orte.tor);
    // Laufbereich: Vereinigung breiter Wegstücke. Außerhalb zurück an den nächsten Rand.
    let best = 1e9, bx = 0, bz = 0, bd = 1, br = 0;
    for (const [ax, az, ar, ex, ez, er] of K.wege) {
      const dx = ex - ax, dz = ez - az, t = klemme(((w.x - ax) * dx + (w.z - az) * dz) / (dx * dx + dz * dz || 1), 0, 1), px = ax + dx * t, pz = az + dz * t, rr = ar + (er - ar) * t, d = Math.hypot(w.x - px, w.z - pz);
      if (d - rr < best) { best = d - rr; bx = px; bz = pz; bd = d; br = rr; } if (best < 0) return;
    }
    if (best > 0) { w.x = bx + (w.x - bx) / bd * br; w.z = bz + (w.z - bz) / bd * br; }
  }

  // Zielhilfe: nächster Gegner in Reichweite, bevorzugt in Stick-Richtung
  ziel(p, weite) {
    let best = null, wert = 1e9; const s = Math.hypot(p.ein.x, p.ein.z);
    for (const g of this.gegner.values()) {
      if (g.zustand === 'tot' || g.zustand === 'schlaf') continue;
      const d = abstand(p, g); if (d > weite) continue;
      const w = s > .3 ? Math.abs(winkel(Math.atan2(g.x - p.x, g.z - p.z) - Math.atan2(p.ein.x, p.ein.z))) : 0;
      if (w > 1.7) continue;
      if (d + w * 2 < wert) { wert = d + w * 2; best = g; }
    }
    return best;
  }

  verbrauche(p, k) { if (p.ausdauer < k * .5) { this.melde('leer', { id: p.id }); return false; } p.ausdauer = Math.max(0, p.ausdauer - k); p.ausdauerPause = .55; return true; }

  spielerSchritt(p) {
    p.t += TAKT; p.wunschT -= TAKT; if (p.wunschT <= 0) p.wunsch = null;
    p.trankCd = Math.max(0, p.trankCd - TAKT); p.wirbelCd = Math.max(0, p.wirbelCd - TAKT); p.kampf += TAKT; p.ausdauerPause -= TAKT;
    if (p.ausdauerPause <= 0) p.ausdauer = Math.min(KRIEGER.ausdauer, p.ausdauer + (p.zustand === 'block' ? 14 : 34) * TAKT);
    p.haltZeit = p.ein.halten ? p.haltZeit + TAKT : 0;
    const imLager = !!this.karte.sicher;
    if (p.zustand !== 'tot' && p.kampf > 5) p.leben = Math.min(p.maxLeben, p.leben + (imLager ? 30 : 5) * TAKT);
    if (imLager && p.kampf > 4 && p.traenke < p.maxTraenke) { p.traenke = p.maxTraenke; this.melde('nachschub', { id: p.id }); }
    const s = Math.min(1, Math.hypot(p.ein.x, p.ein.z)), rx = s > .12 ? p.ein.x : 0, rz = s > .12 ? p.ein.z : 0;
    const bremse = k => { p.vx *= k; p.vz *= k; };
    const geh = f => { const a = .35; p.vx += (rx * KRIEGER.tempo * f - p.vx) * a; p.vz += (rz * KRIEGER.tempo * f - p.vz) * a; };
    const dreh = (soll, k) => { p.blick = winkel(p.blick + winkel(soll - p.blick) * k); };
    p.laeuft = Math.hypot(p.vx, p.vz);

    if (p.zustand === 'tot') { bremse(.8); return; }
    if (p.wunsch === 'trank') {
      p.wunsch = null;
      if (p.traenke > 0 && p.trankCd <= 0 && p.leben < p.maxLeben) {
        p.traenke--; p.trankCd = KRIEGER.trank.abklingzeit; const h = Math.min(p.maxLeben - p.leben, p.maxLeben * KRIEGER.trank.heilung);
        p.leben += h; this.melde('heilung', { id: p.id, x: p.x, z: p.z, wert: Math.round(h) });
      } else this.melde('leer', { id: p.id });
    }
    if (p.zustand === 'treffer' || p.zustand === 'gebrochen') {
      bremse(.82); if (p.t > (p.zustand === 'treffer' ? .34 : 1.05)) this.setze(p, 'frei'); else return;
    }
    const kannAbbrechen = p.zustand === 'frei' || p.zustand === 'block' || p.zustand === 'laden' || (p.zustand === 'schlag' && p.t > KRIEGER.kombo[p.kombo].treffer + .04) || (p.zustand === 'schwer' && p.t > .5);
    if (p.wunsch === 'rolle' && kannAbbrechen) {
      p.wunsch = null;
      if (this.verbrauche(p, KRIEGER.rolle.kosten)) {
        if (s > .2) p.blick = Math.atan2(rx, rz);
        this.setze(p, 'rolle'); this.melde('rolle', { id: p.id, x: p.x, z: p.z });
      }
    }
    if (p.wunsch === 'wirbel' && kannAbbrechen) {
      p.wunsch = null;
      if (p.wirbelCd <= 0) { p.wirbelCd = KRIEGER.wirbel.abklingzeit; p.takt = 0; this.setze(p, 'wirbel'); this.melde('wirbel', { id: p.id }); }
      else this.melde('leer', { id: p.id });
    }

    switch (p.zustand) {
      case 'rolle': {
        const k = KRIEGER.rolle, v = k.tempo * (p.t < .3 ? 1 : .45);
        p.vx = Math.sin(p.blick) * v; p.vz = Math.cos(p.blick) * v;
        if (p.t >= k.dauer) this.setze(p, 'frei');
        break;
      }
      case 'schlag': {
        const k = KRIEGER.kombo[p.kombo]; bremse(.8);
        if (!p.getroffen && p.t >= k.treffer) { p.getroffen = true; this.schlagTrifft(p, k.reichweite, k.bogen, k.schaden, k.stoss, p.kombo === 2 ? 'wucht' : 'leicht'); }
        if (p.t >= k.weiter && p.wunsch === 'schlag') { this.beginneSchlag(p, (p.kombo + 1) % 3); break; }
        if (p.t >= k.weiter && p.haltZeit > .3) { this.setze(p, 'laden'); p.ladung = 0; break; }
        if (p.t >= k.dauer) this.setze(p, 'frei');
        break;
      }
      case 'laden': {
        geh(.38); const z = this.ziel(p, 7);
        if (z) dreh(Math.atan2(z.x - p.x, z.z - p.z), .3); else if (s > .12) dreh(Math.atan2(rx, rz), .3);
        const vor = p.ladung; p.ladung = Math.min(1, p.ladung + TAKT / KRIEGER.schwer.voll);
        if (vor < 1 && p.ladung >= 1) this.melde('voll', { id: p.id, x: p.x, z: p.z });
        if (!p.ein.halten) {
          if (p.ladung > .25 && this.verbrauche(p, KRIEGER.schwer.kosten)) {
            if (z) { const d = abstand(p, z), v = klemme((d - 1.7) / .3, 0, 15); p.vx = Math.sin(p.blick) * v; p.vz = Math.cos(p.blick) * v; }
            this.setze(p, 'schwer'); this.melde('schwung', { id: p.id, schwer: true });
          } else this.setze(p, 'frei');
        }
        break;
      }
      case 'schwer': {
        const k = KRIEGER.schwer; bremse(p.t < k.treffer ? .97 : .6);
        if (!p.getroffen && p.t >= k.treffer) {
          p.getroffen = true; const cx = p.x + Math.sin(p.blick) * 1.7, cz = p.z + Math.cos(p.blick) * 1.7;
          this.melde('beben', { x: cx, z: cz, r: k.radius * (.6 + .4 * p.ladung), id: p.id });
          for (const g of this.gegner.values()) if (Math.hypot(g.x - cx, g.z - cz) < k.radius * (.6 + .4 * p.ladung) + g.art.radius)
            this.gegnerTreffen(g, p, Math.round(k.min + (k.max - k.min) * p.ladung), 13 * (.5 + p.ladung * .5), 'schwer');
        }
        if (p.t >= k.dauer) this.setze(p, 'frei');
        break;
      }
      case 'wirbel': {
        const k = KRIEGER.wirbel; geh(.75);
        if (p.takt < k.takte.length && p.t >= k.takte[p.takt]) {
          p.takt++; this.melde('schwung', { id: p.id });
          for (const g of this.gegner.values()) if (abstand(p, g) < k.radius + g.art.radius) this.gegnerTreffen(g, p, k.schaden, p.takt === 3 ? 9 : 2, p.takt === 3 ? 'wucht' : 'leicht');
        }
        if (p.t >= k.dauer) this.setze(p, 'frei');
        break;
      }
      default: {
        if (p.wunsch === 'schlag') { this.beginneSchlag(p, 0); break; }
        if (p.haltZeit > .3 && !p.ein.block) { this.setze(p, 'laden'); p.ladung = 0; break; }
        if (p.ein.block) {
          if (p.zustand !== 'block') { this.setze(p, 'block'); p.blockSeit = 0; } else p.blockSeit += TAKT;
          const z = this.ziel({ ...p, ein: { x: 0, z: 0 } }, 8); geh(.42);
          if (z) dreh(Math.atan2(z.x - p.x, z.z - p.z), .5); else if (s > .12) dreh(Math.atan2(rx, rz), .3);
        } else {
          if (p.zustand !== 'frei') this.setze(p, 'frei');
          geh(1); if (s > .12) dreh(Math.atan2(rx, rz), .42);
        }
      }
    }
  }

  beginneSchlag(p, n) {
    p.wunsch = null; p.kombo = n; const k = KRIEGER.kombo[n], z = this.ziel(p, 5.6); let v = k.schub;
    if (z) { p.blick = Math.atan2(z.x - p.x, z.z - p.z); v = klemme((abstand(p, z) - 1.15 - z.art.radius) / .16, 0, 17); }
    else if (Math.hypot(p.ein.x, p.ein.z) > .2) p.blick = Math.atan2(p.ein.x, p.ein.z);
    p.vx = Math.sin(p.blick) * v; p.vz = Math.cos(p.blick) * v;
    this.setze(p, 'schlag'); this.melde('schwung', { id: p.id, n });
  }
  schlagTrifft(p, weite, bogen, schaden, stoss, art) {
    for (const g of this.gegner.values()) {
      const d = abstand(p, g) - g.art.radius;
      if (d < weite && Math.abs(winkel(Math.atan2(g.x - p.x, g.z - p.z) - p.blick)) < bogen) this.gegnerTreffen(g, p, schaden, stoss, art);
    }
  }

  gegnerTreffen(g, p, schaden, stoss, art) {
    if (['tot', 'schlaf', 'erwacht'].includes(g.zustand)) return;
    if (g.zustand === 'ruf') { this.melde('immun', { x: g.x, z: g.z }); return; }
    const benommen = g.zustand === 'benommen', krit = benommen || this.zufall() < .1;
    schaden = Math.round(schaden * p.staerke * (krit ? 1.5 : 1) * (.92 + this.zufall() * .16));
    const a0 = Math.atan2(g.x - p.x, g.z - p.z);
    if (g.zustand === 'puppe') { this.melde('treffer', { ziel: g.id, x: g.x, z: g.z, wert: schaden, krit, art, a: a0 }); return; }
    g.leben -= schaden; p.kampf = 0; g.ziel = p.id; g.wut += schaden;
    const a = Math.atan2(g.x - p.x, g.z - p.z), wind = g.zustand === 'ausholen';
    if ((!wind && g.zustand !== 'schlaegt') || art === 'schwer') { g.vx = Math.sin(a) * stoss; g.vz = Math.cos(a) * stoss; }
    this.melde('treffer', { ziel: g.id, x: g.x, z: g.z, wert: schaden, krit, art, a });
    if (g.leben <= 0) {
      g.leben = 0; this.setze(g, 'tot'); g.vx = Math.sin(a) * 6; g.vz = Math.cos(a) * 6; p.siege++; this.besiegt++; this.melde('besiegt', { id: g.id, typ: g.typ, durch: p.id, x: g.x, z: g.z });
      const [u, o] = g.art.gold; this.belohne(p, g.art.ep, u + Math.round(this.zufall() * (o - u)), g.x, g.z); p.stand.siege++;
      if (g.typ === 'boss') { for (const h of this.gegner.values()) if (h.gruppe === 9 && h.zustand !== 'tot') { h.leben = 0; this.setze(h, 'tot'); } this.melde('bosstot', { x: g.x, z: g.z }); }
      else if (this.zufall() < .16 && p.traenke < p.maxTraenke) { p.traenke++; this.melde('trankfund', { x: g.x, z: g.z }); }
    } else if (benommen) { /* bleibt benommen */ }
    else if (art === 'schwer' || (g.wut >= g.art.standfest && g.taumelPause <= 0)) { g.wut = 0; g.taumelPause = 5; this.setze(g, 'getaumelt'); }
    else if (!wind && g.zustand === 'jagt' && g.zuckPause <= 0) { g.zuckPause = 2.4; this.setze(g, 'zuckt'); } // sonst kontert er: kein Dauer-Lähmen
  }

  spielerTreffen(p, g, a) {
    if (p.zustand === 'tot') return;
    const r = KRIEGER.rolle;
    if (p.zustand === 'rolle' && p.t >= r.schutzAb && p.t <= r.schutzBis) { this.melde('ausgewichen', { id: p.id, x: p.x, z: p.z }); p.ausdauer = Math.min(100, p.ausdauer + 14); return; }
    p.kampf = 0; const w = Math.atan2(p.x - g.x, p.z - g.z);
    const vorne = Math.abs(winkel(w + Math.PI - p.blick)) < 1.5;
    if (p.zustand === 'block' && vorne && a.blockbar) {
      if (p.blockSeit <= KRIEGER.perfekt) {
        p.ausdauer = Math.min(100, p.ausdauer + 20); this.setze(g, 'benommen'); g.wut = 0; g.vx = -Math.sin(w) * 5; g.vz = -Math.cos(w) * 5;
        this.melde('perfekt', { id: p.id, x: p.x, z: p.z, a: w }); return;
      }
      p.ausdauer -= a.schaden * 1.5; p.ausdauerPause = .8; p.vx = Math.sin(w) * 5; p.vz = Math.cos(w) * 5;
      if (p.ausdauer <= 0) { p.ausdauer = 0; this.setze(p, 'gebrochen'); this.melde('gebrochen', { id: p.id, x: p.x, z: p.z }); }
      else { p.nr++; this.melde('geblockt', { id: p.id, x: p.x, z: p.z, a: w }); }
      return;
    }
    const schaden = Math.round(a.schaden * (.92 + this.zufall() * .16)); p.leben -= schaden;
    p.vx = Math.sin(w) * (a.blockbar ? 6 : 11); p.vz = Math.cos(w) * (a.blockbar ? 6 : 11);
    this.melde('schaden', { id: p.id, x: p.x, z: p.z, wert: schaden, a: w });
    if (p.leben <= 0) { p.leben = 0; this.setze(p, 'tot'); this.melde('gefallen', { id: p.id }); }
    else if (p.zustand !== 'wirbel') this.setze(p, 'treffer');
  }

  wiederbeleben(id) {
    const p = this.spieler.get(id); if (!p || p.zustand !== 'tot') return;
    Object.assign(p, { x: p.punkt[0], z: p.punkt[1], vx: 0, vz: 0, blick: Math.PI, leben: p.maxLeben, ausdauer: 100, traenke: p.maxTraenke, wirbelCd: 0, kampf: 9 });
    this.setze(p, 'frei'); this.melde('zurueck', { id });
  }

  gegnerSchritt(g) {
    g.t += TAKT; g.pause -= TAKT; g.zuckPause -= TAKT; g.taumelPause -= TAKT; const W = g.art, p = this.spieler.get(g.ziel);
    const halt = k => { g.vx *= k; g.vz *= k; };
    const dreh = (x, z, k) => { g.blick = winkel(g.blick + winkel(Math.atan2(x - g.x, z - g.z) - g.blick) * k); };
    const geh = (x, z, v) => { const d = Math.hypot(x - g.x, z - g.z) || 1; g.vx += ((x - g.x) / d * v - g.vx) * .2; g.vz += ((z - g.z) / d * v - g.vz) * .2; };
    if (g.zustand === 'puppe') return;
    const heim = g.heim, nah = W.angriffe.hieb.reichweite - .1;
    if (g.zustand === 'tot') {
      halt(.86);
      return;
    }
    if (g.zustand === 'schlaf') {
      for (const s of this.spieler.values()) if (s.zustand !== 'tot' && abstand(s, g) < W.sicht && g.t > .5) { g.ziel = s.id; this.wecke(g, s); for (const h of this.gegner.values()) if (h.gruppe === g.gruppe && h.zustand === 'schlaf' && abstand(h, g) < 13) this.wecke(h, s); break; }
      return;
    }
    if (g.zustand === 'erwacht') { if (g.t > (g.typ === 'boss' ? 2.6 : 2)) { this.setze(g, 'jagt'); g.pause = .5; } return; }
    if (g.zustand === 'ruf') { halt(.7); if (g.t > 2.6) { this.setze(g, 'jagt'); g.pause = .6; } return; }
    if (W.ruf && p && g.rufe < W.ruf.length && g.leben < g.maxLeben * W.ruf[g.rufe] && g.zustand !== 'schlaegt') {   // Boss ruft Helfer und ist dabei geschützt
      g.rufe++; this.setze(g, 'ruf'); this.melde('ruf', { id: g.id, x: g.x, z: g.z });
      for (const s of [-1, 1]) { const h = this.neuerGegner('knochling', heim.x + s * 6, heim.z + 5, 9, 'erwacht'); h.ziel = g.ziel; this.melde('erwacht', { id: h.id, x: h.x, z: h.z }); }
      return;
    }
    if (g.zustand === 'zuckt' || g.zustand === 'getaumelt' || g.zustand === 'benommen') {
      halt(.84); if (g.t > { zuckt: .32, getaumelt: 1.05, benommen: 2.1 }[g.zustand]) { this.setze(g, 'jagt'); g.pause = .15 + this.zufall() * .3; } return;
    }
    if (g.zustand === 'heim') {
      g.leben = Math.min(g.maxLeben, g.leben + 90 * TAKT); geh(heim.x, heim.z, W.tempo * 1.4); dreh(heim.x, heim.z, .3);
      if (abstand(g, heim) < 1) { this.setze(g, 'wache'); g.ziel = null; } return;
    }
    if (g.zustand === 'wache') {
      halt(.7); g.leben = Math.min(g.maxLeben, g.leben + 60 * TAKT);
      for (const s of this.spieler.values()) if (s.zustand !== 'tot' && abstand(s, g) < W.sicht) { g.ziel = s.id; this.setze(g, 'jagt'); g.pause = .3; }
      return;
    }
    if (!p || p.zustand === 'tot' || abstand(g, heim) > W.leine) { if (g.zustand !== 'schlaegt') { this.setze(g, 'heim'); return; } }
    if (!p) return;
    const d = abstand(g, p);
    if (g.zustand === 'jagt') {
      p.kampf = Math.min(p.kampf, 1); dreh(p.x, p.z, .22);
      if (d > nah) geh(p.x, p.z, W.tempo);
      else { // seitlich umkreisen, bis die Pause vorbei ist
        const a = Math.atan2(g.x - p.x, g.z - p.z) + g.kreis * .5; geh(p.x + Math.sin(a) * (nah - .3), p.z + Math.cos(a) * (nah - .3), 1.7);
      }
      if (g.pause <= 0 && d < nah + 2.7) {
        let aktiv = 0; for (const h of this.gegner.values()) if (h !== g && (h.zustand === 'ausholen' || h.zustand === 'schlaegt')) aktiv++;
        if (aktiv >= 2 && g.typ !== 'boss') { g.pause = .35; return; }                       // nie mehr als zwei Angriffe gleichzeitig
        const z = this.zufall(), A = W.angriffe; let n = null;
        if (d > nah + .6) n = A.wucht && z < .5 ? 'wucht' : null;
        else if (!A.wucht) n = 'hieb'; else if (A.runde && z > .76) n = 'runde'; else n = z < .34 ? 'hieb' : z < .56 ? 'doppel' : 'wucht';
        if (n) { g.angriff = n; g.mx = A[n].selbst ? g.x : p.x; g.mz = A[n].selbst ? g.z : p.z; this.setze(g, 'ausholen'); this.melde('ausholen', { id: g.id, art: n }); } else g.pause = .5;
      }
      return;
    }
    const a = W.angriffe[g.angriff];
    if (g.zustand === 'ausholen') {
      const rest = a.ausholen - g.t;
      if (a.selbst) halt(.6);
      else if (g.angriff === 'wucht') {
        if (rest > .5) { g.mx = p.x; g.mz = p.z; }                          // Ziel rastet ein: ab jetzt ausweichbar
        dreh(g.mx, g.mz, .35); const dm = Math.hypot(g.mx - g.x, g.mz - g.z);
        if (rest < .35 && dm > 1 + W.radius * .5) { const v = Math.min(14, (dm - 1 - W.radius * .5) / .3); g.vx = Math.sin(g.blick) * v; g.vz = Math.cos(g.blick) * v; } else halt(.8);
      } else { if (rest > .2) dreh(p.x, p.z, .2); halt(.75); if (d > nah - .8 && rest > .1) { g.vx = Math.sin(g.blick) * 2.6; g.vz = Math.cos(g.blick) * 2.6; } }
      if (rest <= 0) { this.setze(g, 'schlaegt'); this.gegnerSchlag(g, a); }
      return;
    }
    if (g.zustand === 'schlaegt') {
      halt(.75);
      if (a.zweiter) { if (g.t < a.zweiter - .15) dreh(p.x, p.z, .25); if (!g.getroffen && g.t >= a.zweiter) { g.getroffen = true; this.gegnerSchlag(g, a); if (g.zustand !== 'schlaegt') return; } }
      if (g.t >= a.danach + (a.zweiter || 0)) { this.setze(g, 'jagt'); g.pause = .2 + this.zufall() * .6; g.kreis = this.zufall() < .5 ? -1 : 1; }
    }
  }
  wecke(g, s) { g.ziel = s.id; g.blick = Math.atan2(s.x - g.x, s.z - g.z); this.setze(g, 'erwacht'); this.melde('erwacht', { id: g.id, x: g.x, z: g.z }); }
  gegnerSchlag(g, a) {
    if (a.selbst) { g.mx = g.x; g.mz = g.z; }
    this.melde('gegnerschlag', { id: g.id, art: g.angriff, x: a.radius ? g.mx : g.x, z: a.radius ? g.mz : g.z, r: a.radius });
    for (const p of this.spieler.values()) {
      if (a.radius) { if (Math.hypot(p.x - g.mx, p.z - g.mz) < a.radius + .2) this.spielerTreffen(p, g, a); }
      else if (abstand(p, g) - KRIEGER.radius < a.reichweite && Math.abs(winkel(Math.atan2(p.x - g.x, p.z - g.z) - g.blick)) < a.bogen) this.spielerTreffen(p, g, a);
    }
  }
}
