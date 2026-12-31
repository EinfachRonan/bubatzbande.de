// Zufall aus dem Protokoll-Eintrag: gleicher Text rein, gleiche Würfe raus, auf jedem Gerät.
export function zufallAus(hex) {
  if (!/^[0-9a-f]{32}$/.test(hex)) throw new Error('zufall braucht 32 Hex-Zeichen');
  let [a, b, c, d] = [0, 8, 16, 24].map(i => parseInt(hex.slice(i, i + 8), 16) | 0);
  function u32() { // sfc32
    const t = (((a + b) | 0) + d) | 0;
    d = (d + 1) | 0; a = b ^ (b >>> 9); b = (c + (c << 3)) | 0;
    c = (c << 21) | (c >>> 11); c = (c + t) | 0;
    return t >>> 0;
  }
  for (let i = 0; i < 12; i++) u32();
  /** Ganze Zahl 0..n-1, ohne Schieflage */
  function bis(n) {
    const grenze = 4294967296 - (4294967296 % n);
    let x; do x = u32(); while (x >= grenze);
    return x % n;
  }
  return {
    bis,
    wuerfel: () => bis(6) + 1,
    /** Neue, gemischte Liste */
    mischen(liste) {
      const l = [...liste];
      for (let i = l.length - 1; i > 0; i--) { const j = bis(i + 1); [l[i], l[j]] = [l[j], l[i]]; }
      return l;
    }
  };
}
/** Nur für Absender ohne Server (Artefakt, lokal, Bots). */
export function neuerZufall() {
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), x => x.toString(16).padStart(2, '0')).join('');
}
