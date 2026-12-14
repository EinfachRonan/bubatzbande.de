# Bubatzbande · Spiele

bubatzbande.de zeigt eine Spielauswahl mit mehreren Spielen:

- **Schlagabtausch** (`site/schach/`): Schach im 3D-Wohnzimmer gegen Herrn Holz. Jedes Schlagen wird als Ego-Duell ausgekämpft. Three.js über CDN, Online-Modus über `net.php`.
- **Bandenkrieg** (`site/krieg/`): Strategie im Stil von Age of War. Die Bubatzbande gegen die Spießer, drei Zeitalter, Allan als Turm, „König ruft" als Spezialangriff.

- **Kräuter-Match** (`site/match/`): Match-3 mit Bande-Helfern, 12 Level und dann endlos.
- **Bubatz-Quiz** (`site/quiz/`): Party-Quiz mit Raum-Code (Host am TV, Antworten am Handy über `room.php`), Solo, Ein-Gerät-Modus, eigene Fragen.
- **Kobold-Runner** (`site/runner/`): Endlos-Runner in der Kräuterhöhle (Canvas, 3 Spuren).
- **Bandenhof** (`site/hof/`): Idle-Aufbau mit Offline-Ertrag, Spielstand auch im Konto.
- **Erntezeit** (`site/ernte/`, seit 20.11.2026 wieder für alle auf der Startseite): Zombie-Shooter auf dem Bauernhof und Friedhof, Klassenwahl, Nahkampfwaffen, Shop zwischen den Wellen, Traktor-Boss. Three.js über CDN.
- **Kneipen-Duell** (`site/duell/`): 1 gegen 1 an einem Handy oder gegen den Wirt: Bier zapfen, Krug schieben, Prost-Duell, Armdrücken.

- **Die Legenden der Kräuterhöhle** (`site/kraeuterhoehle/`, Geheim-Testphase v0.6, von Mario): Höhlenverteidigung mit Paketen, Bande-Helden und Skilltree. Nur spielbar nach „Code eingeben“ in den Einstellungen der Startseite. Mit Konto liegt die Freischaltung im Profil (nur bei diesem Konto), ohne Konto nur auf dem Gerät. Codes stehen als Hash in `site/api/bb.php` (`$SECRET`).

- **Kräuterschenke** (`site/schenke/`, Geheim-Testphase v1.5, Code 0811): Taverne in der Kräuterhöhle mit Marios neuen Figuren (Bilder in site/schenke/img, kopiert aus kraeuterhoehle/fatebreaker). Upgrades nur über Kauf-Felder (Stationen mit Upgrade-Reihen), kleine Braustube neben der Küche, Gartentor, lange Tafeln. Goblins jagen, Fleisch grillen, Gäste bedienen; Räume freischalten (Kräutergarten → Braustube mit Kräuterbier → Pilzbeete & Pilzsuppe), Heldenwahl, Team mit Stufen (Kellner, Jäger, Spüler, Koch, Gärtner), Ausbau-Menü, Inventar + Zutatensack, Gäste-Laune (Wartezeit mindert die Bezahlung), prozedurale mittelalterliche Tavernenmusik (D-Äolisch, Drehleier, Flöte, Laute), Tafelrunde (bis 4 Plätze pro Tisch), Goblin-Barde, 17 Ausbau-Upgrades mit Voraussetzungen. Spielstand im Konto (`gput`/`gget` mit `g = ks`), ohne Konto auf dem Gerät.

- **Höhlenwacht** (`site/wacht/`, Geheim-Testphase v1.7, Code 424 oder 422): Idle-Auto-Battler im Mittelalter-Stil mit Marios animierten Pixel-Figuren (Sprites aus der Kräuterhöhle). 13 Bande-Helden (Kobold, Knappe Nille, Grauer Geist, LG3, Marwin, Paladin Patron, Fokuhilamann, Dino, Allan, Molly Magier, Artur, KräuterKönig, König von Deutschland) – erst ab bestimmten Stufen anheuerbar (die letzten drei sehr spät: Artur ab Stufe 60, KräuterKönig ab 80, König ab 100), alle können gleichzeitig kämpfen (Helden auch auf die Bank setzbar); Menü mit Higgsfield-Grafiken (Holz-Gold-Knöpfe, Pergament-Rahmen mit Goldornamenten, Burgmauer; Quellen in `art/roh/hw_ui_*`); Spielstände am 20.11.2026 zurückgesetzt (EPOCH 2, lokal und im Konto); jede/r mit eigener Ult (selten, sehr stark, mit Einblendung). Stufen durchgezählt (Stufe 1, 2, 3 …; eine Stufe = alle Wellen-Punkte + Boss), 5 Wellen pro Stufe als Punkte oben, Boss-Punkt rot; Boss verloren → Welle 4 wiederholen bis ☠-Boss-Knopf; K.O.-Bildschirm (3 s, ohne Klick) erklärt, was passiert. Alle 5 Stufen neues Gebiet mit eigenen Gegnern und Boss (Burghalle/Höhlentroll, Kräuterhöhle/Rattenkönig, Dunkelwald/Moorhexe, Krypta/Fleischkoloss, Glutschmiede/Morgraak, Frostpass/Schattenbestie). Ausrüstung: über 50 benannte Teile in 5 Seltenheiten (Waffe/Rüstung/Amulett), Beute-Einblendung, Kachel zeigt, für wen ein Teil besser ist; schwache Teile verkaufen (Gold), kein Schmieden mehr. Ausbau, Rückzug in die Taverne ab Stufe 25 (Kräuterkerne + Talente), Offline-Ertrag, Helden-Sounds, Lofi-Fightbeat, ⚙ Musik/Sound, PC-Vollbild-Layout. Spielstand im Konto (`g = hw`), ohne Konto auf dem Gerät.

- **Kräuter-Titanen** (`site/titanen/`, Geheim-Testphase v0.3, Code 423): Tap-Kampf im Stil von Tap Titans mit Marios Pixel-Figuren im Höhlenwacht-Look. Tippen = Kobold-Speerangriff, Bande (Grauer Geist, LG3, Marwin, Fokuhilamann) als Auto-Schaden mit eigenen Animationen, 10 Gegner pro Stufe + Boss mit Timer, 4 Skills, Rückzug in die Taverne ab Stufe 40 (Kräuterkerne + Talente), Offline-Gold. Spielstand im Konto (`g = kt`), ohne Konto auf dem Gerät.

- **Station 666** (`site/klinik/`, Geheim-Testphase v0.6, Code 666): Horror in Ego-Perspektive in einer verlassenen Klinik (Three.js über CDN, alles prozedural, keine Bilddateien außer `key.jpg`). Seit v0.6 realistische Grafik: PBR-Materialien mit erzeugten Normal- und Rauheitskarten (Fliesen, abblätternde Farbe, Vinylboden, Rasterdecke), echte Schatten der Taschenlampe, Pfützen, Staub im Lichtkegel, Handläufe/Zargen/Rohre/Leuchtstoffröhren, neues Schwester-Modell; Auto-Qualität senkt Auflösung bzw. schaltet Schatten ab, wenn es ruckelt. Aufgaben: Zettel am Empfang → 3 Sicherungen (Zimmer 2, OP-Saal, Pathologie) → Technikraum → Schlüsselkarte im Chefarzt-Büro → Ausgang. Die Schwester wandert/sucht/jagt (BFS über das Kachelraster, öffnet Türen, hört Rennen, sieht dich mit Lampe weiter); in Spinden verstecken (wenn sie dich reingehen sieht, zieht sie dich raus). Jump Scares: zufallende Tür, Telefon, Erscheinungen in den Seitenfluren, Rollstuhl, OP-Lampe, Leichenschublade, Monitor, Blackout, verfluchter Spind, Gesicht beim Erwischtwerden. Sound live per Web Audio (Drone, Herzschlag, Schreie), Lautstärke aus `BB.vol()`. PC (WASD/Maus/Shift/E/F) und Handy (Joystick, Wischen, Knöpfe). Bestzeit lokal (`kl_best`). `?shot=1` = Titelbild-Ansicht.

- **Kugel-Kracher** (`site/kugel/`, Geheim-Testphase v0.2, fürs Handy-Hochformat optimiert, Code 7777): Zuma-Klon im Canvas. Kanone in der Mitte, Kugeln sind die Profilbilder der Bande (`bande/img/`), Spiralkette, 3 Gleiche platzen, Kettenreaktionen, Level mit mehr Farben und Tempo. Bestwert über `BB.record('kg')`. `?shot=1` = Titelbild-Ansicht.

- **Bubatz-Schleuder** (`site/schleuder/`, Geheim-Testphase v0.5, Code 187): Schleuder-Spiel in 3D (Three.js über CDN, alles prozedural außer `key.jpg`). Stein zurückziehen und loslassen, fliegt und rollt über die Dschungelwiese bis zur Zielflagge (Konfetti, nächstes Level wird länger). Tacho, Fortschrittsbalken mit Bestmarke, Boost-Pads, Rampen, Schlammlöcher, Felsen, Münzen auf der Strecke. Upgrades: Schleuder (Abschuss), Stein (rollt weiter), Ertrag (Münz-Multiplikator). Spielstand im Konto (`g = sl`), ohne Konto auf dem Gerät. `?shot=1` = Titelbild-Ansicht.

- **Bubatz-Fabrik** (`site/fabrik/`, Geheim-Testphase v0.7, Code 555): Idle-Tycoon im Stil von „Factory: Idle & Tycoon“. Isometrische Fabrik im Canvas (alles prozedural, eigenes Design: Arbeiter mit Helm, LKWs holen die Kisten an jeder Linie ab). Geld gibt's erst bei Auslieferung: Produktion → Palette (Limit, bei voll steht das Band) → LKW (Ladung pro Fahrt); Palette und LKW aufrüstbar, alle 15 Stufen ×1,15 Geldbonus. Pro Linie Tempo, Roboter, Nachschub, Qualität + Meilensteine; Ziele/Level, Großaufträge, Booster mit Kristallen, Börsengang als Prestige. Spielstand im Konto unter `fb`.

**Mario-Schleuse:** Mario pusht nur auf den Branch `mario`; `.github/workflows/mario-schleuse.yml` übernimmt davon ausschließlich `site/kraeuterhoehle/` nach master (Regeln in `CLAUDE.md`).

**Lofi-Radio (Startseite):** `site/lofi.js` erzeugt Lofi-Hintergrundmusik live per Web Audio (keine Audiodatei, kein Copyright). Startet beim ersten Antippen, 🎵-Knopf oben zum An/Aus (`bb_lofi`), Lautstärke = Musik-Regler.

**Einstellungen (Zahnrad auf der Startseite):** Sound- und Musik-Lautstärke für alle Spiele (`BB.vol()` / `BB.setVol()`, gespeichert in `bb_vol`, Event `bb-vol`), dazu „Code eingeben“.

**Konten & Bestenliste:** `site/bb.js` (Anmeldung, Profil mit Name und Profilbild, Erfolge, Bestenlisten) und `site/api/bb.php`. Konten liegen auf dem Server in `site/api/data/` (nicht im Repo, wird beim Deploy nicht gelöscht).

Die Titelbilder aller Spiele kommen aus `site/art.js` (Startseite und Spielmenüs).

Die Startseite ist `site/index.html`. Alles ist statisch, ohne Build-Schritt.

Jeder Push auf `master` lädt den Ordner `site/` per SFTP auf STRATO hoch (siehe `.github/workflows/deploy-strato.yml`).
Das alte Bubatzbande-Kartenspiel liegt im Branch `bubatzbande-backup`.
