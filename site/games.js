// Gemeinsame Spiele-Liste + Helfer für die Startseite (index.html).
// Neue Spiele hier eintragen. Ruft draw() der Startseite auf, wenn Daten nachgeladen sind.
'use strict';
// Offene Spiele. Archiv (gesperrt per .htaccess): krieg, match, hof, duell, quiz
// art: eine aus ARTEN, danach sortiert die Startseite
// rel: Tag der Veröffentlichung → das Spiel steht 7 Tage als „Neu“ ganz oben (neuestes zuerst)
const GAMES = [
  { k: 'kr', url: 'thron/', name: 'Königsgold', art: 'Action', img: 'thron/key.jpg', pos: '50% 50%', text: 'Wie King Dies Rich: Der König zaubert Feuer, Frost und Blitz in die Untoten-Horde. Er stirbt – aber reich. Und nochmal.', tag: 'Roguelike · v5.0', neu: 1, rel: '2026-12-31', cls: 'xl' },
  { k: 'wb', url: 'weltbande/', name: 'Feldherr', art: 'Strategie', img: 'weltbande/key.jpg', pos: '50% 50%', text: 'Strategie-Brettspiel für zwei bis fünf: Truppen verteilen, würfeln, Kontinente holen. Online per Raum-Code oder gegen Bots.', tag: 'Brettspiel · v0.5', neu: 1, rel: '2026-12-31', cls: 'xl' },
  { k: 'bw', url: 'bollwerk/', name: 'Bollwerk', art: 'Strategie', img: 'bollwerk/key.jpg', pos: '50% 50%', text: 'Merge-Puzzle-Kampf: Kacheln aufs Feld, Pfad bauen, Waffen und Multiplikatoren sammeln, Kisten knacken – stürm Level für Level den Goblin-Turm.', tag: 'Merge-Kampf · v0.6', neu: 1, rel: '2026-12-15', cls: 'xl' },
  { k: 'kk', url: 'kapital/', name: 'Kronen-Kapitalist', art: 'Aufbau', img: 'kapital/key.jpg', pos: '50% 35%', text: 'Idle-Tycoon wie AdVenture Capitalist: vom Gemüsegarten zum Königreich, dein Hofstaat führt die Geschäfte.', tag: 'Idle · v0.8', rel: '2026-12-03', cls: 'xl' },
  { k: 'mm', url: 'muenzen/', name: 'Münz-Mühle', art: 'Aufbau', img: 'muenzen/key.jpg', pos: '50% 50%', text: 'Münzen springen auf Pads und bringen Geld. Fusionier sie bis zur Kronen-Münze.', tag: 'Idle · v2.2', neu: 1, rel: '2026-12-02', cls: 'xl' },
  { k: 'drill', url: 'drill/', name: 'Galaxie-Bohrer', art: 'Aufbau', img: 'drill/key.jpg', vid: 'drill/preview.mp4', pos: '50% 40%', text: 'Dein Schiff bohrt Planeten, auch offline.', tag: 'Idle', neu: 1, cls: 'big' },
  { k: 'runner', url: 'runner/', name: 'Schatzrenner', art: 'Geschick', img: 'runner/key.jpg', pos: '50% 50%', text: 'Springen, rutschen, Gold sammeln.', tag: 'Endlos', cls: 'tall' },
  { k: 'schach', url: 'schach/', name: 'Schlagabtausch', art: 'Strategie', img: 'krieg/img/koenig.jpg', pos: '50% 25%', text: '3D-Schach mit Ego-Duellen.', tag: 'Online', cls: 'tall' },
  { k: 'kh', url: 'kraeuterhoehle/', name: 'Die Legenden der Kräuterhöhle', art: 'Strategie', img: 'krieg/img/hoehle.jpg', pos: '50% 55%', text: 'Pakete knacken, Helden sammeln, die Höhle verteidigen.', tag: 'Auto-Battler · v0.6', cls: 'xl' },
  { k: 'ernte', url: 'ernte/', name: 'Erntezeit', art: 'Action', img: 'ernte/key.jpg', pos: '50% 40%', text: 'Zombie-Bauern, Traktor-Boss – auch zu zweit im Koop.', tag: 'Shooter · Koop', neu: 1, cls: 'xl' }
];
// Geheim-Spiele: erscheinen nur, wenn per „Code eingeben“ freigeschaltet (mit Konto im Profil, sonst auf diesem Gerät)
const SECRET = [
  { k: 'sf', url: 'sonnfurt/', name: 'Sonnfurt', art: 'Rollenspiel', img: 'sonnfurt/key.jpg', pos: '50% 50%', text: 'Fantasy-Rollenspiel fürs Handy: Hol dir im Dorf deinen Auftrag, schlag, block und roll dich über den alten Grenzweg und leg Grabfürst Morvain.', tag: 'Testphase · v0.5', sec: 1, cls: 'xl' },
  { k: 'kz', url: 'kerker/', name: 'Kerkerzeit', art: 'Rollenspiel', img: 'kerker/key.jpg', pos: '50% 50%', text: 'Starte als Magier, Assassine, Kämpfer oder Tank auf neun Inseln über den Wolken. Erledige Aufträge, sammle Beute und schmiede bessere Waffen. Zehn Gegnerarten, fünf Bosse.', tag: 'Testphase · v0.9', sec: 1, cls: 'xl' },
  { k: 'uf', url: 'flug/', name: 'Überflieger', art: 'Geschick', img: 'flug/key.jpg', pos: '50% 50%', text: 'Flugzeug in der Schleuder zurückziehen, zielen, loslassen – Einkommen, Flugzeug und Schleuder aufrüsten und auf drei Maps bis zum Ziel grinden.', tag: 'Testphase · v0.3.4', sec: 1, cls: 'xl' },
  { k: 'sm', url: 'sturm/', name: 'Festungssturm', art: 'Action', img: 'sturm/key.jpg', pos: '50% 50%', text: 'Lager ausbauen, Trupp sammeln und die Festung der Blechmänner stürmen, mit Käpt’n, Wachtürmen und Pilzpanzern.', tag: 'Testphase · v0.3', sec: 1, cls: 'xl' },
  { k: 'wk', url: 'werk/', name: 'Förderwerk', art: 'Aufbau', img: 'werk/key.jpg', pos: '50% 50%', text: 'Wie Factorio: Erz bohren, Öfen befeuern, Bänder und Greifarme verlegen, forschen. Automatisier alles und starte am Ende die Rakete.', tag: 'Testphase · v0.2', sec: 1, cls: 'xl' },
  { k: 'ol', url: 'oel/', name: 'Ölrausch', art: 'Aufbau', img: 'oel/key.jpg', pos: '50% 50%', text: 'Wie Turmoil: Land ersteigern, Öl suchen, Rohre ziehen – und schneller abpumpen als die gierige Konkurrenz. Die Wagen liefern von selbst.', tag: 'Testphase · v0.3', sec: 1, cls: 'xl' },
  { k: 'kg', url: 'kugel/', name: 'Kugel-Kracher', art: 'Geschick', img: 'kugel/key.jpg', pos: '50% 50%', text: 'Wie Zuma: Kanone in der Mitte, drei gleiche Kugeln platzen. Stopp die Kette vor dem Loch.', tag: 'Testphase · v0.4', sec: 1, cls: 'xl' },
  { k: 'st', url: 'studio/', name: 'Spieleschmiede', art: 'Aufbau', img: 'studio/key.jpg?v=2', pos: '50% 50%', text: 'Wie Game Dev Story: gründe dein Studio, entwickle Spiele, sammle Kritiken, Fans und Preise – schaffst du 20 Jahre?', tag: 'Testphase · v0.3', sec: 1, cls: 'xl' },
  { k: 'fb', url: 'fabrik/', name: 'Fabrikchef', art: 'Aufbau', img: 'fabrik/key.jpg?v=3', pos: '50% 50%', text: 'Idle-Tycoon wie Factory Idle: Fließbänder, Roboter, Qualität – Paletten füllen, LKWs liefern aus und bringen das Geld. Alles aufrüstbar.', tag: 'Testphase · v0.8', sec: 1, cls: 'xl' },
  { k: 'bt', url: 'beet/', name: 'Gartenwacht', art: 'Strategie', img: 'beet/key.jpg', pos: '50% 50%', text: 'Wie Plants vs. Zombies: Helden ins Beet stellen, Sonnenlicht sammeln, Monster aufhalten. 20 Level in 4 Welten, jedes Level ein neuer Held.', tag: 'Testphase · v0.3', sec: 1, cls: 'xl' },
  { k: 'sl', url: 'schleuder/', name: 'Steinschleuder', art: 'Geschick', img: 'schleuder/key.jpg', pos: '50% 50%', text: 'Stein in die Schleuder, zurückziehen, loslassen – Schleuder, Stein und Ertrag aufrüsten, bis du die Zielflagge knackst.', tag: 'Testphase · v0.6', sec: 1, cls: 'xl' },
  { k: 'zk', url: 'zeit/', name: 'Zeitenkrieg', art: 'Strategie', img: 'zeit/key.jpg', pos: '50% 60%', text: 'Wie Age of War: Truppen ausbilden und aufwerten, Türme bauen, Burg ausbauen und durch 5 Zeitalter die feindliche Festung einreißen.', tag: 'Testphase · v0.4', sec: 1, cls: 'xl' },
  { k: 'kl', url: 'klinik/', name: 'Station 666', art: 'Action', img: 'klinik/key.jpg', pos: '50% 50%', text: 'Horror: eine verlassene Klinik, kein Strom – und sie läuft noch durch die Flure.', tag: 'Testphase · v1.4', sec: 1, cls: 'xl' },
  { k: 'kt', url: 'titanen/', name: 'Titanenjäger', art: 'Aufbau', img: 'titanen/key.jpg', pos: '50% 70%', text: 'Tap-Kampf wie Tap Titans: Ritter tippen, Helden anheuern, Bosse vor Ablauf der Zeit legen.', tag: 'Testphase · v0.4', sec: 1, cls: 'xl' },
  { k: 'hl', url: 'hoehlenlauf/', name: 'Höhlenlauf', art: 'Action', img: 'hoehlenlauf/key.jpg', pos: '50% 45%', text: 'Taverne, Begleiter, Energiekerne – kämpf dich durch die Höhle.', tag: 'Testphase · v0.5', sec: 1, cls: 'xl' },
  { k: 'hw', url: 'wacht/', name: 'Höhlenwacht', art: 'Aufbau', img: 'wacht/key.jpg', pos: '50% 0%', text: 'Idle-Auto-Battler: Deine Helden kämpfen allein, du grindest Beute, schmiedest und ziehst dich in die Taverne zurück.', tag: 'Testphase · v6.5', sec: 1, cls: 'xl' },
  { k: 'ks', url: 'schenke/', name: 'Waldschenke', art: 'Aufbau', img: 'schenke/key.jpg', pos: '50% 40%', text: 'Monster jagen, grillen, brauen, Gäste bewirten – bau Garten, Braustube, Team und lange Tafeln aus.', tag: 'Testphase · v4.2', sec: 1, cls: 'xl' },
];
// Marios eigene Spiele (Ordner site/m-*): Liste erzeugt die Mario-Schleuse. Beta = nur per Code, freigeben für alle macht Ronan in mario-frei.json
let MARIO = [], MFREI = [];
const mGame = (g, frei) => ({ k: g.k, url: g.url, name: g.name, img: g.img, pos: '50% 50%', text: g.text || '', tag: (frei ? '' : 'Testphase · ') + (g.art ? g.art + ' · ' : '') + 'v' + g.v + ' · von Mario', art: g.art, sec: frei ? 0 : 1, cls: 'xl' });
Promise.all(['mario-spiele.json', 'mario-frei.json'].map(f => fetch(f + '?' + Math.floor(Date.now() / 60000), { cache: 'no-store' }).then(r => r.ok ? r.json() : []).catch(() => []))).then(([a, f]) => { MARIO = Array.isArray(a) ? a : []; MFREI = Array.isArray(f) ? f : []; (typeof draw === 'function' && draw()); });
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const $ = id => document.getElementById(id);
const B = () => window.BB;
// Update-Zeiten der Spiele-Ordner (Unix-Sekunden)
let UPD = {};
const upT = g => UPD[g.url.replace(/\/.*$/, '')] || 0;
function upF(t) {
  const d = new Date(t * 1000), n = new Date(), hm = d.toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' }) + ' Uhr';
  const day = x => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime(), diff = Math.round((day(n) - day(d)) / 864e5);
  return diff === 0 ? 'heute, ' + hm : diff === 1 ? 'gestern, ' + hm : d.toLocaleDateString('de-DE', { day: '2-digit', month: '2-digit' }) + ', ' + hm;
}
// Persönlich: wie oft der Spieler selbst ein Spiel gespielt hat (Konto-Statistik pl_<ordner>)
const lpMe = g => { try { return (window.BB && BB.lastPlayed) ? BB.lastPlayed(g.url.replace(/\/.*$/, '')) : 0; } catch (e) { return 0; } };
const plMe = g => { try { return (window.BB && BB.plays) ? BB.plays(g.url.replace(/\/.*$/, '')) : 0; } catch (e) { return 0; } };
fetch('updates.json?' + Math.floor(Date.now() / 60000), { cache: 'no-store' }).then(r => r.ok ? r.json() : {}).then(j => { UPD = j || {}; (typeof draw === 'function' && draw()); }).catch(() => {});
// Bestenliste-Knopf an jeder Spiel-Kachel (nur für Spiele mit Bestenliste)
const hasLb = g => { try { const b = window.BB; return !!(b && b.GAMES && b.GAMES[g.k] && !b.GAMES[g.k].off); } catch (e) { return false; } };

// Arten (Reihenfolge = Reihenfolge auf der Seite). Marios Spiele ohne passende Art landen bei „Mehr“
const ARTEN = ['Action', 'Strategie', 'Aufbau', 'Rollenspiel', 'Geschick', 'Mehr'];
const art = g => ARTEN.includes(g.art) ? g.art : 'Mehr';
// Spielbilder in start/: <k>.webp (320x240) für Symbole und Kacheln, <k>-g.webp (960x720) groß.
// SHOT = beide da, KLEIN = nur klein (groß kommt dann das Startbild). Ohne Eintrag lädt überall das große Startbild, das kostet am Handy viel Speicher
const SHOT = ['ernte', 'mm', 'drill', 'schach', 'kh'];
const KLEIN = ['bw', 'kk', 'runner', 'wb', 'sf', 'kz', 'uf', 'sm', 'kr', 'wk', 'ol', 'kg', 'st', 'fb', 'bt', 'sl', 'zk', 'kl', 'kt', 'hl', 'hw', 'ks'];
const klein = g => SHOT.includes(g.k) || KLEIN.includes(g.k) ? `start/${g.k}.webp?v=6` : g.img, gross = g => SHOT.includes(g.k) ? `start/${g.k}-g.webp?v=6` : g.img;
// Neue Spiele: 7 Tage lang „Neu“ und ganz oben, das neueste zuerst
const REL_TAGE = 7;
const relT = g => g && g.rel ? new Date(g.rel + 'T00:00:00').getTime() : 0;
const isRel = g => !!relT(g) && Date.now() - relT(g) < REL_TAGE * 864e5;
// „Update“-Schild: 3 Tage lang, aber höchstens an den drei neuesten, damit nach einer großen Runde nicht überall eins klebt
const isUpd = (g, list) => !isRel(g) && Date.now() / 1000 - upT(g) < 3 * 86400 && list.filter(x => !isRel(x) && upT(x) > upT(g)).length < 3;
const sortGames = list => list.map((g, i) => ({ g, i })).sort((x, y) => (isRel(y.g) - isRel(x.g)) || (isRel(x.g) && isRel(y.g) ? relT(y.g) - relT(x.g) : 0) || (upT(y.g) - upT(x.g)) || (x.i - y.i)).map(x => x.g);
