// Netz für eine Person gegen Bots auf einem Gerät. Übersteht Neuladen, weil Raum und Protokoll in localStorage liegen.
import { neuerZufall } from './vertrag/zufall.js';
const PLATZ = 'wb_solo', nein = grund => ({ ok: false, grund }), kopie = x => structuredClone(x);

export function netzSolo({ speicher = (() => { try { return globalThis.localStorage; } catch { return null; } })() } = {}) {
  let r = null; const hoerer = new Set();
  try { r = JSON.parse(speicher?.getItem(PLATZ) ?? 'null'); if (!Array.isArray(r?.log)) r = null; } catch { r = null; }
  const sichern = () => { try { speicher?.setItem(PLATZ, JSON.stringify(r)); } catch { /* voll oder gesperrt: Partie läuft ohne Speichern weiter */ } };
  const neu = () => { r.version++; sichern(); hoerer.forEach(f => queueMicrotask(f)); };
  const sicht = () => kopie({ code: r.code, version: r.version, status: r.status, host: 0, optionen: r.optionen, plaetze: r.plaetze.map(p => ({ ...p, da: true })) });
  const rein = z => !r || z.code !== r.code ? nein('keinRaum') : z.schluessel !== r.schluessel ? nein('keinZugang') : null;
  const frei = feld => [0, 1, 2, 3, 4].find(i => !r.plaetze.some(p => p[feld] === i));
  const dazu = (art, name) => { r.plaetze.push({ sitz: frei('sitz'), farbe: frei('farbe'), art, name }); r.plaetze.sort((a, b) => a.sitz - b.sitz); };
  const sauber = n => String(n).trim().slice(0, 16) || 'Gast';
  return {
    art: 'lokal',
    /** Zugang zur gespeicherten Partie, falls es eine gibt */
    offen: () => r && r.status === 'laeuft' ? { code: r.code, sitz: 0, schluessel: r.schluessel } : null,
    async erstellen(ich, optionen) {
      r = { code: 'SOLO', schluessel: neuerZufall(), version: 0, status: 'lobby', optionen: kopie(optionen), plaetze: [], log: [] };
      dazu('mensch', sauber(ich.name)); dazu('bot', 'Bot 1'); dazu('bot', 'Bot 2'); neu();
      return { ok: true, zugang: { code: r.code, sitz: 0, schluessel: r.schluessel }, raum: sicht() };
    },
    async beitreten() { return nein('keinRaum'); },
    async holen(z, ab) { return rein(z) ?? { ok: true, raum: sicht(), eintraege: kopie(r.log.slice(ab)) }; },
    async anhaengen(z, { nach, id, sitz, aktion }) {
      const f = rein(z); if (f) return f;
      const schon = r.log.find(e => e.id === id); if (schon) return { ok: true, eintrag: kopie(schon) };
      if (aktion.t === 'start' ? r.status !== 'lobby' || r.plaetze.length < 2 : r.status === 'lobby') return nein('nichtErlaubt');
      if (!r.plaetze.some(p => p.sitz === sitz && (sitz === 0 || p.art === 'bot'))) return nein('nichtErlaubt');
      if (nach !== r.log.length) return nein('veraltet');
      const e = { nr: nach + 1, id, sitz, von: 0, zufall: neuerZufall(), zeit: Date.now(), aktion: kopie(aktion) };
      r.log.push(e); if (aktion.t === 'start') r.status = 'laeuft'; neu(); return { ok: true, eintrag: kopie(e) };
    },
    async lobby(z, op) {
      const f = rein(z); if (f) return f; if (r.status !== 'lobby') return nein('laeuftSchon');
      const ich = r.plaetze.find(p => p.sitz === 0);
      if (op.t === 'botDazu') {
        if (r.plaetze.length >= 5) return nein('voll');
        const n = [1, 2, 3, 4].find(i => !r.plaetze.some(p => p.name === 'Bot ' + i)); dazu('bot', 'Bot ' + n);
      } else if (op.t === 'platzFrei') { if (op.sitz === 0) { r = null; try { speicher?.removeItem(PLATZ); } catch {} return nein('keinRaum'); } r.plaetze = r.plaetze.filter(p => p.sitz !== op.sitz); }
      else if (op.t === 'optionen') r.optionen = kopie(op.optionen);
      else {
        if (op.farbe != null) { const q = r.plaetze.find(p => p.farbe === op.farbe && p !== ich); if (q) q.farbe = ich.farbe; ich.farbe = op.farbe; } // Bots tauschen einfach mit
        if (op.name != null) ich.name = sauber(op.name);
      }
      neu(); return { ok: true, raum: sicht() };
    },
    beiNeuem(z, f) { hoerer.add(f); return () => hoerer.delete(f); }
  };
}
