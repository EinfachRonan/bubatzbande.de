// Spielkarten von Weltbande, komplett eigener Entwurf: Rückseite mit Kompass, Vorderseite in der Farbe des Truppensymbols.
import { karte, symbole } from './karte.js';
import { kasten } from './skins.js';
export const symbolFarbe = { a: '#2f9e7d', b: '#e2662b', c: '#5a6bdc', joker: '#e6b02e' };
export const symbolVon = id => karte.gebiete.find(g => g.id === id)?.symbol ?? 'joker';
export const symbolBild = s => `<svg class="sy" viewBox="0 0 24 24" aria-hidden="true"><path fill-rule="evenodd" d="${symbole[s].pfad}"/></svg>`;
const strahlen = Array.from({ length: 16 }, (_, i) => `<path d="M50 72 L${i % 2 ? 47.6 : 46} 58 L50 ${i % 2 ? 44 : 34} L${i % 2 ? 52.4 : 54} 58Z" transform="rotate(${i * 22.5} 50 72)"/>`).join('');
export const rueckseite = () => `<svg class="ruecken" viewBox="0 0 100 144" aria-hidden="true"><rect width="100" height="144" rx="11" fill="#fff3d9"/><rect x="5" y="5" width="90" height="134" rx="7" fill="#123f3a"/><rect x="9" y="9" width="82" height="126" rx="5" fill="none" stroke="#e6b02e" stroke-width="1.6"/><g fill="none" stroke="#e6b02e" stroke-opacity=".28"><circle cx="50" cy="72" r="47"/><circle cx="50" cy="72" r="54"/><circle cx="50" cy="72" r="61"/></g><circle cx="50" cy="72" r="29" fill="#6d3470" stroke="#e6b02e" stroke-width="2"/><g fill="#f4cf78">${strahlen}</g><circle cx="50" cy="72" r="13" fill="#123f3a" stroke="#f4cf78" stroke-width="2"/><g fill="#f4cf78" fill-rule="evenodd"><path transform="translate(41 63) scale(.75)" d="${symbole.joker.pfad}"/><path transform="translate(39.5 15) scale(.85)" d="${symbole.c.pfad}"/><path transform="translate(17 110) scale(.8)" d="${symbole.a.pfad}"/><path transform="translate(63 110) scale(.85)" d="${symbole.b.pfad}"/></g></svg>`;
/** id: Gebiet, joker1 oder joker2. Nur feste Kartendaten, keine Eingaben von Spielern */
export function vorderseite(id) {
  const g = karte.gebiete.find(x => x.id === id), s = g?.symbol ?? 'joker', k = g && karte.kontinente.find(x => x.id === g.kontinent);
  if (!g) return `<div class="kv" style="--sf:${symbolFarbe.joker}"><div class="kvb">${symbolBild('joker')}</div><b>Joker</b><small>passt überall</small></div>`;
  const [x, y, b, h] = kasten(g);
  return `<div class="kv" style="--sf:${symbolFarbe[s]}"><div class="kvb">${symbolBild(s)}</div><b>${g.name}</b><small>${symbole[s].name}</small><svg class="um" viewBox="${x - 5} ${y - 5} ${b + 10} ${h + 10}" aria-hidden="true"><path fill="${k.farbe}" fill-rule="evenodd" d="${g.pfad}"/></svg></div>`;
}
