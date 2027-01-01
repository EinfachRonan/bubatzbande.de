// Gegner und Bewohner im Spiel: leichte Fassung aus leicht/, gleiche Methoden wie der Krieger
import { LeichtesWesen, ladeLeichtesTeil as ladeWesen } from './leicht.js';
const MASS = 1.25, RAND = { knochling: '#b8fff0', waechter: '#9ff0e2' };   // helles Randlicht, damit man Gegner von oben gut erkennt
export async function ladeFiguren(fortschritt) { let n = 0; const l = ['marta', 'bram', 'ylva']; await Promise.all(l.map(a => ladeWesen(a).then(() => fortschritt(++n / l.length)))); }
export const ladeGegner = () => Promise.all(['knochling', 'waechter', 'boss'].map(ladeWesen)).catch(e => console.error(e));   // im Hintergrund, solange man noch in der Stadt ist
export class Figur extends LeichtesWesen {
  constructor(art, groesse = 1) { super(art, { groesse: MASS * groesse, ...(RAND[art] && { rand: RAND[art] }) }); }
  spiel(ebene, name, o = {}) { super.spiel(ebene, name, { blende: .14, ...o }); }
}
