// Netz für die Webseite: redet mit netz.php im selben Ordner. Gespielt wird auf dem Server, dazu gehört partie-server.js.
import { neuerZufall } from './vertrag/zufall.js';
const offline = { ok: false, grund: 'offline' };

/** Gibt null zurück, wenn hier kein PHP läuft. @returns {Promise<import('./vertrag/typen').NetzServer | null>} */
export async function netzPhp({ url = 'netz.php', frist = 8000, fetch: hol = (...a) => fetch(...a) } = {}) {
  async function ruf(daten) {
    const stopp = new AbortController(), uhr = setTimeout(() => stopp.abort(), frist);
    try {
      const a = await hol(url, { method: 'POST', cache: 'no-store', signal: stopp.signal, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(daten) });
      const j = await a.json(); return typeof j?.ok === 'boolean' ? j : offline;
    } catch { return offline; } finally { clearTimeout(uhr); }
  }
  // Der Schlüssel entsteht hier. Geht die Antwort verloren, bringt ein neuer Versuch denselben Platz statt eines zweiten.
  const offen = new Map();
  async function rein(wofuer, daten) {
    if (!offen.has(wofuer)) offen.set(wofuer, neuerZufall());
    const schluessel = offen.get(wofuer), a = await ruf({ ...daten, schluessel });
    if (a.ok || a.grund !== 'offline') offen.delete(wofuer);
    return a.ok ? { ...a, zugang: { ...a.zugang, schluessel } } : a;
  }
  try { const a = await hol(url + '?a=ping', { cache: 'no-store', signal: AbortSignal.timeout(frist) }); if (!(await a.json()).ok) return null; }
  catch (e) { if (e instanceof SyntaxError) return null; } // Antwort ist kein JSON: kein PHP. Funkloch: trotzdem weitermachen

  return {
    art: 'php',
    erstellen: (ich, optionen) => rein('neu', { a: 'erstellen', name: ich.name, optionen }),
    beitreten: (code, ich) => { const c = String(code).trim().toUpperCase(); return rein(c, { a: 'beitreten', code: c, name: ich.name }); },
    holen: (z, ab) => ruf({ a: 'holen', z, ab }),
    anhaengen: (z, x) => ruf({ a: 'anhaengen', z, nach: x.nach, id: x.id, aktion: x.aktion }),
    vertreten: (z, nach) => ruf({ a: 'vertreten', z, nach }),
    lobby: (z, op) => ruf({ a: 'lobby', z, op }),
    beiNeuem: () => () => {} // PHP kann nicht anklopfen, die Oberfläche fragt regelmäßig mit holen
  };
}
