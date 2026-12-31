// Verbindet Netz und Regeln. Die Oberfläche redet nur hiermit.
/** @param {{netz: import('./typen').Netz, regeln: import('./typen').Regeln, karte: import('./typen').Karte, zugang: import('./typen').Zugang}} o */
export function partie({ netz, regeln, karte, zugang }) {
  let stand = regeln.leer(), nr = 0, raum = null, kette = Promise.resolve();
  const hoerer = new Set(), melden = x => hoerer.forEach(f => f(x));
  const nacheinander = f => { const p = kette.then(f); kette = p.catch(() => {}); return p; };

  function spielen(e) {
    if (e.nr !== nr + 1) return false; // schon bekannt oder Lücke
    const r = regeln.anwenden(stand, e, karte); nr = e.nr;
    // Ungültige Einträge ignorieren alle Geräte gleich, so bleiben alle synchron.
    if ('fehler' in r) return melden({ stand, ereignisse: [], eintrag: e, raum, fehler: r.fehler }), r.fehler;
    stand = r.stand; melden({ stand, ereignisse: r.ereignisse, eintrag: e, raum }); return true;
  }
  async function nachladen() {
    const a = await netz.holen(zugang, nr); if (!a.ok) return a;
    raum = a.raum; for (const e of a.eintraege) spielen(e);
    melden({ stand, ereignisse: [], eintrag: null, raum }); return a;
  }
  async function senden(aktion, sitz) {
    // Erst lokal prüfen, damit Verbotenes gar nicht rausgeht.
    if (aktion.t !== 'start') {
      const probe = regeln.anwenden(stand, { nr: nr + 1, id: 'probe', sitz, von: zugang.sitz, zufall: '0'.repeat(32), zeit: 0, aktion }, karte);
      if ('fehler' in probe) return { ok: false, grund: probe.fehler };
    }
    const x = { nach: nr, id: crypto.randomUUID(), sitz, aktion };
    let a; for (let i = 0; i < 4; i++) { // gleiche id: doppelt senden kostet nichts
      try { a = await netz.anhaengen(zugang, x); } catch { a = { ok: false, grund: 'offline' }; }
      if (a.ok || a.grund !== 'offline') break; await new Promise(r => setTimeout(r, 400 * 2 ** i));
    }
    if (a.ok && a.eintrag.nr === nr + 1) { const s = spielen(a.eintrag); return s === true ? a : { ok: false, grund: String(s) }; }
    await nachladen(); return a; // bei 'veraltet' nie blind wiederholen, die Lage hat sich geändert
  }
  return {
    get stand() { return stand; }, get raum() { return raum; }, get nr() { return nr; }, zugang,
    laden: () => nacheinander(nachladen),
    tun: (aktion, sitz = zugang.sitz) => nacheinander(() => senden(aktion, sitz)),
    erlaubt: () => regeln.erlaubt(stand, zugang.sitz, karte),
    /** Alle ~1,2 s aufrufen: spielt genau einen Schritt für Bots und Abwesende. Nur der Host tut etwas. */
    vertreten: zufall => nacheinander(async () => {
      const s = stand.wartetAuf, p = raum?.plaetze.find(p => p.sitz === s);
      if (raum?.status !== 'laeuft' || raum.host !== zugang.sitz || s == null || s === zugang.sitz || !p || (p.art === 'mensch' && p.da)) return null;
      return senden(regeln.bot(stand, s, karte, zufall), s);
    }),
    beiAenderung(f) { hoerer.add(f); return () => hoerer.delete(f); }
  };
}
