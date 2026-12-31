// Ausrüstung und Skills als reine Daten und Regeln, ohne Grafik. Wird von sim.js benutzt und läuft später auch auf dem Server.
export const SLOTS = { waffe: 'Waffe', schild: 'Schild', helm: 'Helm', ruestung: 'Rüstung', handschuhe: 'Handschuhe', hose: 'Hose', schuhe: 'Schuhe', amulett: 'Amulett', ring: 'Ring' };
export const SELTEN = [
  { name: 'Gewöhnlich', farbe: '#d9d2c4', mal: 1, neben: 0 }, { name: 'Selten', farbe: '#5fb0ff', mal: 1.25, neben: 1 },
  { name: 'Episch', farbe: '#c084ff', mal: 1.5, neben: 2 }, { name: 'Legendär', farbe: '#ff9d3a', mal: 1.8, neben: 2 },
];
// Werte: Anzeige, Einheit, Grundwert und Zuwachs pro Stufe als Nebenwert, Namenszusatz
export const WERTE = {
  schaden: { name: 'Schaden', e: '%', n: [3, .6], zusatz: 'der Wut' }, leben: { name: 'Leben', e: '', n: [6, 2.5], zusatz: 'des Bären' }, schutz: { name: 'Schutz', e: '%', n: [2, .25], zusatz: 'der Wacht' },
  krit: { name: 'Krit-Chance', e: '%', n: [2, .3], zusatz: 'des Falken' }, abkling: { name: 'Skills schneller', e: '%', n: [3, .3], zusatz: 'der Eile' }, ausdauer: { name: 'Ausdauer', e: '', n: [5, 1], zusatz: 'des Windes' }, trank: { name: 'Trankheilung', e: '%', n: [6, 1], zusatz: 'des Lebens' },
  tempo: { name: 'Lauftempo', e: '%', n: [1.5, .15], zusatz: 'des Wolfs' },
};
export const GRENZEN = { schutz: 50, krit: 60, abkling: 40, tempo: 20 };
// Hauptwert je Platz: [Grundwert, Zuwachs pro Stufe]
const HAUPT = { waffe: { schaden: [5, 1.6] }, schild: { schutz: [4, .5] }, helm: { leben: [9, 3] }, ruestung: { leben: [14, 4], schutz: [2, .25] }, handschuhe: { schaden: [2, .6] }, hose: { leben: [7, 2.5], schutz: [1, .2] }, schuhe: { tempo: [3, .3] }, amulett: { abkling: [4, .4] }, ring: { krit: [4, .4] } };
export const EFFEKTE = {
  sonnenfeuer: 'Jeder dritte Schlag entfacht eine Feuerwelle.', sog: 'Du heilst dich um 6 % deines Schadens.', konter: 'Perfektes Blocken löst eine Druckwelle aus.',
  krone: 'Jeder besiegte Gegner verkürzt deine Skills um 1,5 Sekunden.', phoenix: 'Einmal pro Reise stehst du nach dem Tod sofort wieder auf.', glut: 'Der Wuchtschlag macht 40 % mehr Schaden.',
  sturm: 'Ausweichen kostet nur halb so viel Ausdauer.', faust: 'Jeder Treffer mit dem Schwert verkürzt deine Skills um 0,3 Sekunden.', trotz: 'Unter 35 % Leben bekommst du 30 % weniger Schaden.', stern: 'Du heilst dich ständig, auch mitten im Kampf.',
};
// Gewöhnliche Gegenstände: 10 pro Platz, Nummer = Gegenstandsstufe. Kennung: platz_01 bis platz_10.
// [Name, zweiter Wert, Aussehen, Farben: Stahl, Zierrat, Stoff, Leuchten]. Das Aussehen kennt nur ausruestung.js.
export const GEWOEHNLICH = {
  waffe: [['Holzschwert', 'ausdauer', 'holz', '#a87b4a #7d5630 #5a3a24 #ffb12e'], ['Rostiges Kurzschwert', 'krit', 'kurz', '#9a6a4c #6b4a34 #4a3020 #ffb12e'], ['Eisenschwert', 'schutz', 'lang', '#8d979f #6d757c #4a3424 #ffb12e'], ['Krummsäbel', 'krit', 'saebel', '#b9c4cc #b0793a #6b2f2a #ffb12e'], ['Holzfälleraxt', 'schaden', 'axt', '#7d858c #6a6f74 #7a5230 #6a6f74'], ['Streitkolben', 'leben', 'kolben', '#7f8890 #5d656c #4a3020 #ffb12e'], ['Stahlschwert', 'schutz', 'lang', '#b4c0ca #c79a4a #30435e #ffb12e'], ['Breitklinge', 'leben', 'breit', '#93a3b8 #8a93a0 #30435e #7d8ba0'], ['Kriegsaxt', 'schaden', 'axt', '#a4aeb8 #b98a3e #3a2a22 #c79a4a'], ['Ritterschwert', 'krit', 'lang', '#d3dde6 #e0ab3a #1f4fa8 #ffb12e']],
  schild: [['Holzbrett', 'ausdauer', 'brett', '#8a6a48 #6b4a30 #a87b4a #ffb12e'], ['Holzschild', 'leben', 'rund', '#7a5a3c #6b4a30 #96683c #ffb12e'], ['Lederschild', 'ausdauer', 'rund', '#8a6a48 #a9793c #5a3a24 #ffb12e'], ['Eisenrundschild', 'leben', 'rund', '#8d979f #6d757c #7d868e #ffb12e'], ['Wachschild', 'trank', 'turm', '#8494a8 #aab4bd #7a2f24 #c0c8ce'], ['Drachenschild', 'leben', 'drache', '#9aa6b2 #a9793c #2c5a4a #ffb12e'], ['Stahlschild', 'ausdauer', 'drache', '#b4c0ca #8d979f #4a5a70 #ffb12e'], ['Turmschild', 'leben', 'turm', '#9fb0c0 #aab4bd #2c5a4a #d6dde4'], ['Kriegsschild', 'schaden', 'rund', '#a4aeb8 #c79a4a #8a2420 #ffb12e'], ['Ritterschild', 'trank', 'drache', '#d3dde6 #e0ab3a #1f4fa8 #ffb12e']],
  helm: [['Stoffhaube', 'ausdauer', 'haube', '#8a7a62 #6b5a44 #5a4a38 #ffd9a0'], ['Lederkappe', 'krit', 'haube', '#7a5230 #a9793c #5a3a24 #ffd9a0'], ['Nasalhelm', 'schutz', 'haube', '#8d979f #6d757c #4a3424 #ffd9a0'], ['Hörnerhelm', 'schaden', 'horn', '#7f8890 #c9b48c #7a2f24 #ffd9a0'], ['Wachhelm', 'schutz', 'haube', '#8494a8 #c79a4a #7a2f24 #ffd9a0'], ['Kettenhaube', 'schutz', 'topf', '#8d979f #6d757c #7d868e #ffd9a0'], ['Stahlhelm', 'ausdauer', 'haube', '#b4c0ca #d3dde6 #4a5a70 #ffd9a0'], ['Kriegshelm', 'schaden', 'horn', '#5d656c #a9793c #3a2a22 #ffd9a0'], ['Federhelm', 'krit', 'topf', '#a4aeb8 #c79a4a #2c5a4a #ffd9a0'], ['Ritterhelm', 'schutz', 'topf', '#d3dde6 #e0ab3a #1f4fa8 #ffd9a0']],
  ruestung: [['Leinenhemd', 'ausdauer', '', '#8a7a62 #6b5a44 #a89878 #c9b48c'], ['Lederweste', 'krit', '', '#7a5230 #a9793c #5a3a24 #c9b48c'], ['Jägerwams', 'ausdauer', '', '#6b5a3c #a9793c #3f6b38 #c9b48c'], ['Kettenhemd', 'krit', '', '#737c84 #8d979f #4a3424 #d6dde4'], ['Wachpanzer', 'trank', '', '#8494a8 #c79a4a #7a2f24 #ffd9a0'], ['Schuppenpanzer', 'ausdauer', '', '#5f8076 #a9793c #2c4a44 #bfe0c8'], ['Eisenpanzer', 'krit', '', '#7d868e #5d656c #3a4454 #d6dde4'], ['Stahlpanzer', 'trank', '', '#b4c0ca #8d979f #4a5a70 #d6dde4'], ['Kriegspanzer', 'schaden', '', '#5d656c #c79a4a #8a2420 #ffb12e'], ['Ritterpanzer', 'trank', '', '#d3dde6 #e0ab3a #1f4fa8 #ffd9a0']],
  handschuhe: [['Stoffbinden', 'ausdauer', '', '#a89878 #8a7a62 #a89878 #c9b48c'], ['Arbeitshandschuhe', 'leben', '', '#96683c #6b4a30 #5a3a24 #c9b48c'], ['Lederhandschuhe', 'krit', '', '#7a5230 #a9793c #5a3a24 #c9b48c'], ['Jägerhandschuhe', 'krit', '', '#6b5a3c #a9793c #3f6b38 #c9b48c'], ['Kettenhandschuhe', 'schutz', '', '#737c84 #8d979f #4a3424 #d6dde4'], ['Wachhandschuhe', 'leben', '', '#8494a8 #c79a4a #7a2f24 #ffd9a0'], ['Eisenfäuste', 'schutz', '', '#7d868e #5d656c #3a4454 #d6dde4'], ['Stahlhandschuhe', 'schutz', '', '#b4c0ca #8d979f #4a5a70 #d6dde4'], ['Kriegshandschuhe', 'krit', '', '#5d656c #c79a4a #8a2420 #ffb12e'], ['Ritterhandschuhe', 'leben', '', '#d3dde6 #e0ab3a #1f4fa8 #ffd9a0']],
  hose: [['Leinenhose', 'ausdauer', '', '#8a7a62 #6b5a44 #a89878 #c9b48c'], ['Lederhose', 'krit', '', '#7a5230 #a9793c #5a3a24 #c9b48c'], ['Jägerhose', 'ausdauer', '', '#6b5a3c #a9793c #3f6b38 #c9b48c'], ['Kettenhose', 'trank', '', '#737c84 #8d979f #4a3424 #d6dde4'], ['Wachhose', 'ausdauer', '', '#8494a8 #c79a4a #7a2f24 #ffd9a0'], ['Schuppenhose', 'krit', '', '#5f8076 #a9793c #2c4a44 #bfe0c8'], ['Eisenbeinlinge', 'trank', '', '#7d868e #5d656c #3a4454 #d6dde4'], ['Stahlbeinlinge', 'ausdauer', '', '#b4c0ca #8d979f #4a5a70 #d6dde4'], ['Kriegsbeinlinge', 'schaden', '', '#5d656c #c79a4a #8a2420 #ffb12e'], ['Ritterbeinlinge', 'trank', '', '#d3dde6 #e0ab3a #1f4fa8 #ffd9a0']],
  schuhe: [['Strohsandalen', 'ausdauer', '', '#c2a565 #a08446 #a89878 #c9b48c'], ['Bauernschuhe', 'leben', '', '#96683c #6b4a30 #5a3a24 #c9b48c'], ['Wanderstiefel', 'ausdauer', '', '#7a5230 #a9793c #5a3a24 #c9b48c'], ['Jägerstiefel', 'krit', '', '#6b5a3c #a9793c #3f6b38 #c9b48c'], ['Kettenstiefel', 'schutz', '', '#737c84 #8d979f #4a3424 #d6dde4'], ['Wachstiefel', 'leben', '', '#8494a8 #c79a4a #7a2f24 #ffd9a0'], ['Eisenstiefel', 'schutz', '', '#7d868e #5d656c #3a4454 #d6dde4'], ['Stahlstiefel', 'leben', '', '#b4c0ca #8d979f #4a5a70 #d6dde4'], ['Kriegsstiefel', 'ausdauer', '', '#5d656c #c79a4a #8a2420 #ffb12e'], ['Ritterstiefel', 'schutz', '', '#d3dde6 #e0ab3a #1f4fa8 #ffd9a0']],
  amulett: [['Holzanhänger', 'leben', 'scheibe', '#a87b4a #6b4a30 #5a3a24 #7d5630'], ['Knochenkette', 'krit', 'zahn', '#d8cba8 #8a6a48 #5a3a24 #ffb12e'], ['Muschelkette', 'trank', 'zahn', '#f2d6c8 #c9a08c #5a3a24 #ffb12e'], ['Kupferamulett', 'leben', 'scheibe', '#b8703c #8a4f28 #5a3a24 #e09a5c'], ['Wolfszahn', 'schaden', 'zahn', '#e8e4d8 #5d656c #5a3a24 #ffb12e'], ['Mondamulett', 'trank', 'mond', '#c6d2e0 #b9c7dd #30435e #8fb4d8'], ['Eisenmedaillon', 'schutz', 'scheibe', '#7d868e #5d656c #3a4454 #b4c0ca'], ['Bernsteinkette', 'trank', 'tropfen', '#a9793c #a9793c #5a3a24 #e8952a'], ['Silbermond', 'krit', 'mond', '#e4ecf4 #d3dde6 #30435e #d3dde6'], ['Goldmedaillon', 'leben', 'scheibe', '#e0ab3a #c79a4a #5a3a24 #fff0b0']],
  ring: [['Holzring', 'ausdauer', 'reif', '#a87b4a #7d5630 #5a3a24 #ffb12e'], ['Knochenring', 'leben', 'reif', '#e8e4d8 #d8cba8 #5a3a24 #ffb12e'], ['Kupferring', 'trank', 'reif', '#d08a50 #b8703c #5a3a24 #ffb12e'], ['Eisenring', 'schutz', 'reif', '#8d979f #6d757c #3a4454 #ffb12e'], ['Quarzring', 'abkling', 'stein', '#8d979f #8d979f #3a4454 #e4ecf4'], ['Silberring', 'trank', 'stein', '#d3dde6 #c6d2e0 #30435e #8fb4d8'], ['Moosring', 'leben', 'stein', '#a9793c #a9793c #3f6b38 #5fa84a'], ['Bernsteinring', 'ausdauer', 'stein', '#c79a4a #c79a4a #5a3a24 #e8952a'], ['Granatring', 'schaden', 'stein', '#c6d2e0 #b4c0ca #5a3a24 #b8302a'], ['Goldring', 'abkling', 'reif', '#ffe08a #e0ab3a #5a3a24 #ffb12e']],
};
// Legendäre Einzelstücke mit Effekt. Bis auf die Sonnenklinge aus der Truhe fallen sie noch nicht (NUR_GEWOEHNLICH).
export const FORMEN = {
  sonne: { slot: 'waffe', name: 'Sonnenklinge', effekt: 'sonnenfeuer' },
  grab: { slot: 'waffe', name: 'Morvains Grabklinge', effekt: 'sog' },
  sarg: { slot: 'schild', name: 'Sargdeckel', effekt: 'konter' },
  krone: { slot: 'helm', name: 'Krone des Grabfürsten', effekt: 'krone' },
  licht: { slot: 'ruestung', name: 'Phönixpanzer', effekt: 'phoenix' },
  faust: { slot: 'handschuhe', name: 'Fäuste des Zorns', effekt: 'faust' },
  trotz: { slot: 'hose', name: 'Beinkleider des Trotzes', effekt: 'trotz' },
  sturm: { slot: 'schuhe', name: 'Sturmläufer', effekt: 'sturm' },
  stern: { slot: 'amulett', name: 'Sonnenstern', effekt: 'stern' },
  siegel: { slot: 'ring', name: 'Siegel der Glut', effekt: 'glut' },
};
for (const [slot, l] of Object.entries(GEWOEHNLICH)) l.forEach(([name, fest, bild, farben], i) => { FORMEN[slot + '_' + String(i + 1).padStart(2, '0')] = { slot, name, fest, bild, farben: farben.split(' '), stufe: i + 1 }; });
export const NUR_GEWOEHNLICH = true;   // Chef, 2026-12-30: erstmal nur gewöhnliche Teile. Elementwaffen kommen später und fangen bei Selten an.
export const PLATZ = 30;   // so viel passt in die Tasche

const rund = (k, v) => k === 'leben' ? Math.round(v) : Math.round(v * 2) / 2;
// Würfelt einen Gegenstand passend zur Stufe. o: selten (fest), mind (Mindestseltenheit), form (fest), plus (höhere Stufe)
export function wuerfle(zufall, stufe, o = {}) {
  let q = o.selten; if (q == null) { const z = zufall(); q = z < .025 ? 3 : z < .13 ? 2 : z < .45 ? 1 : 0; } q = Math.max(q, o.mind || 0); if (NUR_GEWOEHNLICH) q = 0; if (o.form) q = FORMEN[o.form].effekt ? 3 : NUR_GEWOEHNLICH ? 0 : Math.min(q, 2);
  const wahl = l => l[Math.floor(zufall() * l.length) % l.length]; let f = o.form;
  if (!f) { const slot = wahl(Object.keys(SLOTS)); f = q === 3 ? wahl(Object.keys(FORMEN).filter(k => FORMEN[k].slot === slot && FORMEN[k].effekt)) : slot + '_' + String(Math.max(1, Math.min(10, stufe + (o.plus || 0) - 1 + Math.floor(zufall() * 3)))).padStart(2, '0'); }
  const F = FORMEN[f], S = SELTEN[q], st = F.stufe || stufe, w = {}, plus = (k, v) => { w[k] = rund(k, (w[k] || 0) + v); };
  for (const [k, [a, b]] of Object.entries(HAUPT[F.slot])) plus(k, (a + b * st) * S.mal);
  if (F.fest) { const [a, b] = WERTE[F.fest].n; plus(F.fest, (a + b * st) * .6); }
  const frei = Object.keys(WERTE).filter(k => !(k in w)); let z = '';
  for (let i = 0; i < S.neben; i++) { const k = frei.splice(Math.floor(zufall() * frei.length) % frei.length, 1)[0], [a, b] = WERTE[k].n; plus(k, (a + b * st) * (.7 + S.mal * .3)); if (!z) z = WERTE[k].zusatz; }
  return { f, s: st, q, w, ...(z && !F.effekt ? { z } : {}) };
}
export const nameVon = g => FORMEN[g.f].name + (g.z ? ' ' + g.z : '');
export const machtVon = g => { if (!g) return 0; const W = { schaden: 3, leben: .8, schutz: 4, krit: 3, abkling: 2.2, ausdauer: 1, trank: .8, tempo: 3 }; let m = 0; for (const k in g.w) m += g.w[k] * W[k]; return Math.round(m + (FORMEN[g.f].effekt ? 25 : 0)); };
export const preisVon = g => Math.round((4 + g.s * 1.5) * [1, 2.2, 5, 12][g.q]);
export const kistePreis = stufe => 40 + stufe * 10;

/* ---------- Skills ---------- */
export const MAXRANG = 4, PLAETZE = 3;
export const SKILLS = {
  wirbel: { name: 'Wirbel', ab: 1, abkling: 8, text: 'Dreht sich dreimal und trifft alles rundherum.', drei: 'zieht Gegner zu dir heran', schaden: 14, dauer: .95, takte: [.18, .42, .66], radius: 3.3 },
  stoss: { name: 'Schildstoß', ab: 2, abkling: 7, text: 'Stürmt mit dem Schild vor und betäubt den Gegner.', drei: 'trifft alle Gegner im Weg', schaden: 18, dauer: .5, lauf: .3, tempo: 21, weite: 8 },
  sprung: { name: 'Himmelssturz', ab: 3, abkling: 11, text: 'Springt zum Ziel und schlägt im Umkreis ein.', drei: 'hinterlässt brennenden Boden', schaden: 34, dauer: .95, luft: .55, weite: 8, radius: 3.4 },
  wurf: { name: 'Schildwurf', ab: 4, abkling: 9, text: 'Der Schild fliegt von Gegner zu Gegner und kommt zurück.', drei: 'springt auf 5 statt 3 Gegner', schaden: 20, dauer: .42, los: .16, tempo: 22, sprung: 7.5, ziele: 3 },
  ruf: { name: 'Kriegsruf', ab: 5, abkling: 22, text: 'Heilt dich etwas und gibt 8 Sekunden mehr Schaden.', drei: 'Ausdauer bleibt solange voll', dauer: .6, wirkt: 8, mehr: .2, heil: .12 },
  wall: { name: 'Sonnenwall', ab: 6, abkling: 24, text: 'Schluckt 5 Sekunden lang 60 % Schaden und explodiert dann.', drei: 'heilt dich um den halben geschluckten Schaden', schaden: 26, dauer: .45, wirkt: 5, radius: 4.2 },
};
export const rangMal = r => 1 + (r - 1) * .2;
// Passive Knoten im Skill-Baum: w = Wert je Rang (siehe WERTE), sonst eigene Regel in sim.js
export const PASSIV = {
  hand: { name: 'Schwere Hand', max: 3, w: ['schaden', 3], text: 'Deine Schläge und Skills treffen härter.' },
  auge: { name: 'Falkenauge', max: 3, w: ['krit', 2], text: 'Du triffst öfter die Stelle, an der es wehtut.' },
  henker: { name: 'Gnadenstoß', max: 2, je: 15, einheit: '% Schaden gegen Gegner unter 30 % Leben', text: 'Wer schon wankt, fällt schneller.' },
  haut: { name: 'Eisenhaut', max: 3, w: ['schutz', 2], text: 'Treffer tun dir weniger weh.' },
  fuss: { name: 'Leichter Tritt', max: 2, w: ['tempo', 2.5], text: 'Du läufst schneller, auch in voller Rüstung.' },
  standfest: { name: 'Standfest', max: 2, je: 25, einheit: '% mehr Zeit für den perfekten Block', text: 'Du liest den Schlag, bevor er kommt.' },
  atem: { name: 'Langer Atem', max: 3, w: ['ausdauer', 8], text: 'Mehr Ausdauer zum Blocken und Ausweichen.' },
  herz: { name: 'Löwenherz', max: 3, w: ['leben', 15], text: 'Du hältst mehr aus.' },
  segen: { name: 'Segen der Sonne', max: 3, w: ['abkling', 3], text: 'Deine Skills sind schneller wieder bereit.' },
};
// Der Baum: t = Stufe im Baum, r = Lage quer dazu, von = Voraussetzung, ab = Heldenstufe. Drei Zweige: Klinge, Schild, Sonne
export const BAUM = {
  wirbel: { t: 0, r: 2, ab: 1 },
  stoss: { t: 1, r: 2, von: 'wirbel', ab: 2 }, sprung: { t: 1, r: .5, von: 'wirbel', ab: 3 }, ruf: { t: 1, r: 3.5, von: 'wirbel', ab: 5 },
  wurf: { t: 2, r: 2, von: 'stoss', ab: 4 }, hand: { t: 2, r: 0, von: 'sprung', ab: 4 }, auge: { t: 2, r: 1, von: 'sprung', ab: 5 }, atem: { t: 2, r: 3, von: 'ruf', ab: 6 }, wall: { t: 2, r: 4, von: 'ruf', ab: 6 },
  haut: { t: 3, r: 1.5, von: 'wurf', ab: 5 }, fuss: { t: 3, r: 2.5, von: 'wurf', ab: 6 }, henker: { t: 3, r: .5, von: 'auge', ab: 7 }, herz: { t: 3, r: 3.7, von: 'wall', ab: 7 },
  standfest: { t: 4, r: 1.5, von: 'haut', ab: 7 }, segen: { t: 4, r: 3.7, von: 'herz', ab: 8 },
};
export const rangVon = (s, k) => (k in SKILLS ? s.raenge[k] : s.passiv?.[k]) || 0, rangMax = k => k in SKILLS ? MAXRANG : PASSIV[k].max, knotenName = k => (SKILLS[k] || PASSIV[k]).name;
// 2 Punkte je Stufe, Wirbel Rang 1 ist geschenkt. Alte Spielstände (Skills automatisch, 1 Punkt je Stufe) passen immer hinein.
export const punkteFrei = s => 2 * (s.stufe - 1) + 1 - Object.keys(BAUM).reduce((a, k) => a + rangVon(s, k), 0);
export function sperre(s, k) {   // null = Punkt kann gesetzt werden, sonst der Grund
  const B = BAUM[k]; if (!B) return 'Unbekannt'; if (rangVon(s, k) >= rangMax(k)) return 'Voll ausgebaut'; if (B.von && !rangVon(s, B.von) && !rangVon(s, k)) return `Braucht zuerst ${knotenName(B.von)}`; if (s.stufe < B.ab) return `Ab Stufe ${B.ab}`; return punkteFrei(s) < 1 ? 'Kein Skillpunkt frei' : null;
}

// Alte Spielstände ergänzen und kaputte Einträge aussortieren
export function pruefeStand(s) {
  const gut = g => g && FORMEN[g.f] && SELTEN[g.q] && g.w && g.s > 0;
  s.tasche = (Array.isArray(s.tasche) ? s.tasche : []).filter(gut).slice(0, PLATZ); s.an = s.an || {}; for (const k of Object.keys(s.an)) if (!SLOTS[k] || !gut(s.an[k]) || FORMEN[s.an[k].f].slot !== k) delete s.an[k];
  s.raenge = s.raenge || {}; s.plaetze = Array.isArray(s.plaetze) ? s.plaetze : ['wirbel', null, null]; while (s.plaetze.length < PLAETZE) s.plaetze.push(null);
  for (const k in s.raenge) if (!SKILLS[k] || !(s.raenge[k] > 0)) delete s.raenge[k]; else s.raenge[k] = Math.min(MAXRANG, s.raenge[k] | 0); s.raenge.wirbel = s.raenge.wirbel || 1;
  s.passiv = s.passiv && typeof s.passiv === 'object' ? s.passiv : {}; for (const k in s.passiv) if (!PASSIV[k] || !(s.passiv[k] > 0)) delete s.passiv[k]; else s.passiv[k] = Math.min(PASSIV[k].max, s.passiv[k] | 0); if (punkteFrei(s) < 0) s.passiv = {};
  s.plaetze = s.plaetze.map((k, i, l) => s.raenge[k] && l.indexOf(k) === i ? k : null); if (!s.plaetze.some(Boolean)) s.plaetze[0] = 'wirbel';
  if (!s.start) { s.start = true; if (!s.an.waffe) s.an.waffe = wuerfle(() => .5, 1, { form: 'waffe_01' }); }   // jeder Krieger beginnt mit dem Holzschwert
  if (s.klinge && !s.klingeDa) { s.klingeDa = true; const g = wuerfle(() => .5, Math.max(2, s.stufe), { form: 'sonne' }); const alt = s.an.waffe; s.an.waffe = g; if (alt) s.tasche.push(alt); }   // Truhe aus Version 0.1
  return s;
}
