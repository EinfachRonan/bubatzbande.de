// Wie vertrag/partie.js, nur dass der Server spielt: Hier liegt immer bloß die Sicht des eigenen Sitzes.
/** @param {{netz: import('./vertrag/typen').NetzServer, regeln: import('./vertrag/typen').Regeln, karte: import('./vertrag/typen').Karte, zugang: import('./vertrag/typen').Zugang}} o */
export function partieServer({ netz, regeln, karte, zugang }) {
  let stand = regeln.leer(), nr = 0, raum = null, kette = Promise.resolve();
  const hoerer = new Set(), melden = x => hoerer.forEach(f => f(x));
  const nacheinander = f => { const p = kette.then(f); kette = p.catch(() => {}); return p; };

  function nehmen(a) {
    if (!a.ok) return a;
    raum = a.raum;
    if (a.stand && a.n > nr) {
      const neu = a.eintraege.filter(e => e.nr > nr); stand = a.stand; nr = a.n;
      for (const e of neu) melden({ stand, ereignisse: e.ereignisse, eintrag: null, raum });
    }
    melden({ stand, ereignisse: [], eintrag: null, raum }); return a;
  }
  const nachladen = async () => nehmen(await netz.holen(zugang, nr));
  return {
    get stand() { return stand; }, get raum() { return raum; }, get nr() { return nr; }, zugang,
    laden: () => nacheinander(nachladen),
    tun: aktion => nacheinander(async () => {
      if (aktion.t !== 'start') { // Verbotenes geht gar nicht erst raus. Entscheiden tut der Server.
        const probe = regeln.anwenden(stand, { nr: nr + 1, id: 'probe', sitz: zugang.sitz, von: zugang.sitz, zufall: '0'.repeat(32), zeit: 0, aktion }, karte);
        if ('fehler' in probe) return { ok: false, grund: probe.fehler };
      }
      const x = { nach: nr, id: crypto.randomUUID(), aktion };
      let a; for (let i = 0; i < 4; i++) { // gleiche id: doppelt senden kostet nichts
        try { a = await netz.anhaengen(zugang, x); } catch { a = { ok: false, grund: 'offline' }; }
        if (a.ok || a.grund !== 'offline') break; await new Promise(r => setTimeout(r, 400 * 2 ** i));
      }
      if (a.ok) nehmen(a); else await nachladen(); return a;
    }),
    erlaubt: () => regeln.erlaubt(stand, zugang.sitz, karte),
    /** Alle ~1,2 s aufrufen: Der Host bittet den Server um einen Schritt für Bots und Abwesende. */
    vertreten: () => nacheinander(async () => {
      const s = stand.wartetAuf, p = raum?.plaetze.find(p => p.sitz === s);
      if (raum?.status !== 'laeuft' || raum.host !== zugang.sitz || s == null || s === zugang.sitz || !p || (p.art === 'mensch' && p.da)) return null;
      const a = await netz.vertreten(zugang, nr); if (a.ok) nehmen(a); else if (a.grund === 'veraltet') await nachladen(); return a;
    }),
    beiAenderung(f) { hoerer.add(f); return () => hoerer.delete(f); }
  };
}
