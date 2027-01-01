// Alle Regeltexte in eigenen Worten. Truppenarten und Spielname kommen vom Design, hier stehen keine Markennamen.
/** @typedef {import('./vertrag/typen').Mission} Mission */

const und = l => l.length < 2 ? l.join('') : l.slice(0, -1).join(', ') + ' und ' + l.at(-1);
/** Auftrag als Satz. Namen enthalten Nutzertext: nur mit textContent anzeigen. */
export function auftragText(/** @type {Mission} */ m, /** @type {import('./vertrag/typen').Stand} */ stand, /** @type {import('./vertrag/typen').Karte} */ karte) {
  if (m.t === 'gegner') return `Sorg dafür, dass ${stand.spieler.find(p => p.sitz === m.sitz)?.name ?? 'dein Ziel'} kein Gebiet mehr hat. Wer den letzten Schlag macht, ist egal.`;
  if (m.t === 'kontinente') return `Halte ${und(m.ids.map(id => karte.kontinente.find(k => k.id === id)?.name ?? id))} gleichzeitig komplett.`;
  return m.mindestTruppen > 1 ? `Halte ${m.anzahl} Gebiete mit jeweils mindestens ${m.mindestTruppen} Truppen.` : `Halte ${m.anzahl} beliebige Gebiete.`;
}

/** Kurzer Hinweis, was gerade zu tun ist */
export const phasenText = {
  leer: 'Gleich geht’s los.', aufbauWaehlen: 'Such dir ein freies Gebiet aus.', aufbauSetzen: 'Verstärke deine Startgebiete.',
  verstaerken: 'Setz deine neuen Truppen.', angreifen: 'Greif an oder beende die Angriffe.', verteidigen: 'Du wirst angegriffen. Mit wie vielen Würfeln hältst du dagegen?',
  nachruecken: 'Erobert! Wie viele Truppen rücken nach?', pflichtTausch: 'Zu viele Karten: erst tauschen, dann Truppen setzen.', verlegen: 'Einmal Truppen verlegen oder Zug beenden.', ende: 'Partie vorbei.'
};

/** Zu jedem Fehlercode aus regeln.anwenden */
export const fehlerText = {
  nichtDran: 'Du bist gerade nicht dran.', falschePhase: 'Das geht in diesem Teil des Zuges nicht.', gebiet: 'Dieses Gebiet gibt es nicht.', besetzt: 'Das Gebiet ist schon vergeben.',
  nichtDeins: 'Hier kannst du gerade nichts setzen oder bewegen.', anzahl: 'Diese Truppenzahl passt nicht.', erstTauschen: 'Mit 5 oder mehr Karten musst du erst einen Satz tauschen.',
  karten: 'Diese Karten hast du nicht auf der Hand.', keinSatz: 'Das ist kein gültiger Satz.', genugGetauscht: 'Du hast genug getauscht, der Rest wartet bis zum nächsten Zug.',
  eigenesGebiet: 'Das gehört dir schon.', keinNachbar: 'Die Gebiete grenzen nicht aneinander.', wuerfel: 'So viele Würfel sind hier nicht erlaubt.', serieNurAuto: 'Dauerangriff gibt es nur im Schnellmodus.',
  nichtVerbunden: 'Zwischen den Gebieten fehlt eine Kette aus eigenen Gebieten.', nichtDabei: 'Du bist nicht mehr dabei.', vorbei: 'Die Partie ist vorbei.', nichtGestartet: 'Die Partie läuft noch nicht.',
  laeuftSchon: 'Die Partie läuft schon.', alteVersion: 'Partie stammt aus einer alten Version.', falscheKarte: 'Die Partie wurde auf einer anderen Karte gestartet.',
  optionen: 'Die Einstellungen sind ungültig.', spielerzahl: 'Es braucht 2 bis 5 Spieler.', spieler: 'Mit den Plätzen oder Farben stimmt was nicht.', ungueltig: 'Dieser Zug war kaputt.', unbekannt: 'Diesen Zug gibt es nicht.'
};

/** Spielanleitung für die Oberfläche */
export const anleitung = [
  { titel: 'Bedienung', text: ['Tipp auf ein Gebiet, um es auszuwählen. Mit zwei Fingern oder dem Mausrad zoomst du.', 'Würfeln: kurz tippen reicht. Hältst du den Knopf gedrückt, laden sich die Würfel auf und fliegen höher. Das Ergebnis bleibt reines Glück.', 'Der Kartenstapel zeigt deine Hand. Leuchtet er, kannst du einen Satz tauschen.', 'Die Schilder an den Kontinenten zeigen den Bonus und wem die Gebiete gehören. Ob du beim Kampf Figuren oder Würfel siehst, stellst du im Menü ein.', 'Am PC geht es auch mit Tasten: Leertaste oder Enter drückt den großen Knopf (beim Würfeln gedrückt halten zum Aufladen), 1 bis 3 wählt die Würfel, Plus und Minus ändern die Truppen, A nimmt alle, S kämpft schnell durch, K zeigt deine Karten, M öffnet das Menü, Esc bricht ab. Die Pfeiltasten schieben die Karte.'] },
  { titel: 'Worum geht’s?', text: ['Im Modus „Welt“ bleibst du als Letzter übrig.', 'Im Modus „Mission“ hat jeder einen geheimen Auftrag. Wer seinen zuerst erfüllt, gewinnt sofort, auch wenn ein Mitspieler dabei aus Versehen hilft.'] },
  { titel: 'Aufbau', text: ['Zu dritt startet jeder mit 35 Truppen, zu viert mit 30, zu fünft mit 25.', 'Modus „Mission“: Die Gebiete werden zufällig verteilt, danach setzt ihr reihum je eine Truppe. Ein neuer Wurf entscheidet, wer den ersten Zug hat.', 'Modus „Welt“: Der höchste Wurf beginnt. Ihr nehmt euch reihum Gebiete und setzt dann den Rest. Wer angefangen hat, macht auch den ersten Zug.'] },
  { titel: '1. Verstärken', text: ['Du bekommst eine Truppe je 3 Gebiete, abgerundet, aber mindestens 3.', 'Für jeden kompletten Kontinent gibt es seinen Bonus dazu.', 'Kartensätze bringen extra Truppen. Hast du zu Beginn 5 oder 6 Karten, musst du mindestens einen Satz tauschen.'] },
  { titel: '2. Angreifen', text: ['Du darfst so oft angreifen, wie du willst, immer von einem Gebiet mit mindestens 2 Truppen auf ein Nachbargebiet.', 'Angriff: 1 bis 3 Würfel, für jeden brauchst du eine Truppe und eine bleibt immer zurück. Abwehr: 1 oder 2 Würfel, für 2 braucht es 2 Truppen.', 'Verglichen wird der höchste mit dem höchsten und der zweite mit dem zweiten Würfel. Der niedrigere verliert je eine Truppe, bei Gleichstand der Angreifer.', 'Nach einer Eroberung rücken mindestens so viele Truppen nach, wie du zuletzt gewürfelt hast.'] },
  { titel: '3. Karte ziehen', text: ['Hast du in deinem Zug mindestens ein Gebiet erobert, bekommst du genau eine Karte.'] },
  { titel: '4. Verlegen', text: ['Einmal pro Zug darfst du Truppen von einem Gebiet in ein anderes bringen, wenn dazwischen alles dir gehört. Mindestens eine bleibt zurück. Danach ist dein Zug vorbei.'] },
  { titel: 'Kartensätze', text: ['Ein Satz sind drei gleiche oder drei verschiedene Symbole. Ein Joker zählt als jedes Symbol.', 'Der erste Satz der Partie bringt 4 Truppen, dann 6, 8, 10, 12, 15 und danach immer 5 mehr. Es zählen die Sätze aller Spieler.', 'Zeigt eine getauschte Karte ein Gebiet von dir, kommen dort 2 Truppen extra hin.'] },
  { titel: 'Jemanden ausschalten', text: ['Nimmst du jemandem das letzte Gebiet ab, gehören dir seine Karten. Hast du dann 6 oder mehr, tauschst du sofort, bis höchstens 4 übrig sind, und setzt die Truppen gleich ein.'] },
  { titel: 'Zu zweit', text: ['Es gibt eine dritte, neutrale Armee. Alle drei haben 40 Truppen und 14 Gebiete.', 'Im Aufbau setzt du pro Runde 2 eigene Truppen und 1 neutrale.', 'Neutrale greifen nie an und bekommen nie Nachschub. Wird ein neutrales Gebiet angegriffen, würfelt der Gegner für sie. Aufträge gibt es zu zweit nicht.'] },
  { titel: 'Aufgeben', text: ['Wer aufgibt, lässt seine Truppen stehen. Sie wehren sich noch, greifen aber nicht mehr an.'] }
];
