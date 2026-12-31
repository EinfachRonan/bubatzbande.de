// Gemeinsame Spiele-Liste + Helfer für Startseite (index.html) und Alle-Spiele-Seite (spiele.html).
// Neue Spiele hier eintragen. Ruft draw() der jeweiligen Seite auf, wenn Daten nachgeladen sind.
'use strict';
const IMG = k => 'krieg/img/' + k + '.jpg';
// Aktive Spiele (Erntezeit seit 20.11.2026 wieder für alle). Archiv (vorerst raus, Code bleibt): Bandenkrieg, Kräuter-Match, Bandenhof, Kneipen-Duell, Bubatz-Quiz
// rel: Tag der Veröffentlichung → das Spiel steht 7 Tage als „Neu“ ganz oben (neuestes zuerst)
const GAMES = [
  { k: 'kr', url: 'thron/', name: 'Königsgold', img: 'thron/key.jpg', pos: '50% 50%', text: 'Wie King Dies Rich: Der König zaubert Feuer, Frost und Blitz in die Untoten-Horde. Er stirbt – aber reich. Und nochmal.', tag: 'Roguelike · v5.0', neu: 1, rel: '2026-12-31', cls: 'xl' },
  { k: 'wb', url: 'weltbande/', name: 'Weltbande', img: 'weltbande/key.jpg', pos: '50% 50%', text: 'Strategie-Brettspiel für zwei bis fünf: Truppen verteilen, würfeln, Kontinente holen. Online per Raum-Code oder gegen Bots.', tag: 'Brettspiel · v0.4', neu: 1, rel: '2026-12-31', cls: 'xl' },
  { k: 'bw', url: 'bollwerk/', name: 'Bubatz-Bollwerk', img: 'bollwerk/key.jpg', pos: '50% 50%', text: 'Merge-Puzzle-Kampf: Kacheln aufs Feld, Pfad bauen, Waffen und Multiplikatoren sammeln, Kisten knacken – stürm Level für Level den Goblin-Turm.', tag: 'Merge-Kampf · v0.5', neu: 1, rel: '2026-12-15', cls: 'xl' },
  { k: 'kk', url: 'kapital/', name: 'Kräuter-Kapitalist', img: 'covers/kapital.jpg?v=2', pos: '50% 35%', text: 'Idle-Tycoon wie AdVenture Capitalist: vom Kräutergarten zum Königreich – die Bande führt deine Geschäfte.', tag: 'Idle · v0.8', rel: '2026-12-03', cls: 'xl' },
  { k: 'mm', url: 'muenzen/', name: 'Münz-Mühle', img: 'muenzen/key.jpg', pos: '50% 50%', text: 'Münzen springen auf Pads und bringen Kohle – fusionier sie bis zur Bubatz-Münze.', tag: 'Idle · v2.2', neu: 1, rel: '2026-12-02', cls: 'xl' },
  { k: 'drill', url: 'drill/', name: 'Galaxie-Bohrer', img: 'drill/key.jpg', vid: 'drill/preview.mp4', pos: '50% 40%', text: 'Dein Schiff bohrt Planeten, auch offline.', tag: 'Idle', neu: 1, cls: 'big' },
  { k: 'runner', url: 'runner/', name: 'Kobold-Runner', img: 'krieg/img/kobold.jpg', pos: '50% 25%', text: 'Springen, rutschen, Gold sammeln.', tag: 'Endlos', cls: 'tall' },
  { k: 'schach', url: 'schach/', name: 'Schlagabtausch', img: 'krieg/img/koenig.jpg', pos: '50% 25%', text: '3D-Schach mit Ego-Duellen.', tag: 'Online', cls: 'tall' },
  { k: 'kh', url: 'kraeuterhoehle/', name: 'Die Legenden der Kräuterhöhle', img: 'krieg/img/hoehle.jpg', pos: '50% 55%', text: 'Pakete knacken, Bande sammeln, die Höhle verteidigen.', tag: 'Auto-Battler · v0.6', cls: 'xl' },
  { k: 'ernte', url: 'ernte/', name: 'Erntezeit', img: 'ernte/key.jpg', pos: '50% 40%', text: 'Zombie-Bauern, Traktor-Boss – auch zu zweit im Koop.', tag: 'Shooter · Koop', neu: 1, cls: 'xl' }
];
// Geheim-Spiele: erscheinen nur, wenn per „Code eingeben“ freigeschaltet (mit Konto im Profil, sonst auf diesem Gerät)
const SECRET = [
  { k: 'sf', url: 'sonnfurt/', name: 'Sonnfurt', img: 'sonnfurt/key.jpg', pos: '50% 50%', text: 'Fantasy-Rollenspiel fürs Handy: Hol dir im Dorf deinen Auftrag, schlag, block und roll dich über den alten Grenzweg und leg Grabfürst Morvain.', tag: 'Testphase · v0.4', sec: 1, cls: 'xl' },
  { k: 'kz', url: 'kerker/', name: 'Kerkerzeit', img: 'kerker/key.jpg', pos: '50% 50%', text: 'Starte als Magier, Assassine, Kämpfer oder Tank auf neun Inseln über den Wolken. Erledige Aufträge, sammle Beute und schmiede bessere Waffen. Zehn Gegnerarten, fünf Bosse.', tag: 'Testphase · v0.8', sec: 1, cls: 'xl' },
  { k: 'uf', url: 'flug/', name: 'Überflieger', img: 'flug/key.jpg', pos: '50% 50%', text: 'Flugzeug in der Schleuder zurückziehen, zielen, loslassen – Einkommen, Flugzeug und Schleuder aufrüsten und auf drei Maps bis zum Ziel grinden.', tag: 'Testphase · v0.3.4', sec: 1, cls: 'xl' },
  { k: 'sm', url: 'sturm/', name: 'Bubatz-Sturm', img: 'sturm/key.jpg', pos: '50% 50%', text: 'Lager ausbauen, Kobolde sammeln und die Festung der Blechmänner stürmen – mit Käpt’n, Wachtürmen und Pilzpanzern.', tag: 'Testphase · v0.3', sec: 1, cls: 'xl' },
  { k: 'wk', url: 'werk/', name: 'Bandenwerk', img: 'werk/key.jpg', pos: '50% 50%', text: 'Wie Factorio: Erz bohren, Öfen befeuern, Bänder und Greifarme verlegen, forschen – automatisier alles und starte die Bande-Rakete.', tag: 'Testphase · v0.1', sec: 1, cls: 'xl' },
  { k: 'ol', url: 'oel/', name: 'Ölrausch', img: 'oel/key.jpg', pos: '50% 50%', text: 'Wie Turmoil: Land ersteigern, Öl suchen, Rohre ziehen – und schneller abpumpen als die gierige Konkurrenz. Die Wagen liefern von selbst.', tag: 'Testphase · v0.2', sec: 1, cls: 'xl' },
  { k: 'kg', url: 'kugel/', name: 'Kugel-Kracher', img: 'kugel/key.jpg', pos: '50% 50%', text: 'Wie Zuma: Kanone in der Mitte, die Bande als Kugeln – drei Gleiche platzen, stopp die Kette vor dem Loch.', tag: 'Testphase · v0.3', sec: 1, cls: 'xl' },
  { k: 'st', url: 'studio/', name: 'Spieleschmiede', img: 'studio/key.jpg?v=2', pos: '50% 50%', text: 'Wie Game Dev Story: gründe dein Studio, entwickle Spiele, sammle Kritiken, Fans und Preise – schaffst du 20 Jahre?', tag: 'Testphase · v0.3', sec: 1, cls: 'xl' },
  { k: 'fb', url: 'fabrik/', name: 'Bubatz-Fabrik', img: 'fabrik/key.jpg?v=3', pos: '50% 50%', text: 'Idle-Tycoon wie Factory Idle: Fließbänder, Roboter, Qualität – Paletten füllen, LKWs liefern aus und bringen das Geld. Alles aufrüstbar.', tag: 'Testphase · v0.7', sec: 1, cls: 'xl' },
  { k: 'bt', url: 'beet/', name: 'Bubatz-Beet', img: 'beet/key.jpg', pos: '50% 50%', text: 'Wie Plants vs. Zombies: Bande ins Beet pflanzen, Kräuter sammeln, die Brut aufhalten – 20 Level in 4 Welten, jedes Level ein neuer Held.', tag: 'Testphase · v0.3', sec: 1, cls: 'xl' },
  { k: 'sl', url: 'schleuder/', name: 'Bubatz-Schleuder', img: 'schleuder/key.jpg', pos: '50% 50%', text: 'Stein in die Schleuder, zurückziehen, loslassen – Schleuder, Stein und Ertrag aufrüsten, bis du die Zielflagge knackst.', tag: 'Testphase · v0.5', sec: 1, cls: 'xl' },
  { k: 'zk', url: 'zeit/', name: 'Zeitenkrieg', img: 'zeit/key.jpg', pos: '50% 60%', text: 'Wie Age of War: Bande ausbilden und aufwerten, Türme bauen, Burg ausbauen und durch 5 Zeitalter die feindliche Festung einreißen.', tag: 'Testphase · v0.4', sec: 1, cls: 'xl' },
  { k: 'kl', url: 'klinik/', name: 'Station 666', img: 'klinik/key.jpg', pos: '50% 50%', text: 'Horror: eine verlassene Klinik, kein Strom – und sie läuft noch durch die Flure.', tag: 'Testphase · v1.4', sec: 1, cls: 'xl' },
  { k: 'kt', url: 'titanen/', name: 'Kräuter-Titanen', img: 'titanen/key.jpg', pos: '50% 70%', text: 'Tap-Kampf wie Tap Titans: Kobold tippen, Bande anheuern, Bosse vor Ablauf der Zeit legen.', tag: 'Testphase · v0.3', sec: 1, cls: 'xl' },
  { k: 'hl', url: 'hoehlenlauf/', name: 'Höhlenlauf', img: 'hoehlenlauf/key.jpg', pos: '50% 45%', text: 'Taverne, Begleiter, Energiekerne – kämpf dich durch die Höhle.', tag: 'Testphase · v0.3', sec: 1, cls: 'xl' },
  { k: 'hw', url: 'wacht/', name: 'Höhlenwacht', img: 'wacht/key.jpg', pos: '50% 0%', text: 'Idle-Auto-Battler: die Bande kämpft allein, du grindest Beute, schmiedest und ziehst dich in die Taverne zurück.', tag: 'Testphase · v6.5', sec: 1, cls: 'xl' },
  { k: 'ks', url: 'schenke/', name: 'Kräuterschenke', img: 'schenke/key.jpg', pos: '50% 40%', text: 'Monster jagen, grillen, brauen, Gäste bewirten – bau Garten, Braustube, Team und lange Tafeln aus.', tag: 'Testphase · v4.2', sec: 1, cls: 'xl' },
];
// Marios eigene Spiele (Ordner site/m-*): Liste erzeugt die Mario-Schleuse. Beta = nur per Code, freigeben für alle macht Ronan in mario-frei.json
let MARIO = [], MFREI = [];
const mGame = (g, frei) => ({ k: g.k, url: g.url, name: g.name, img: g.img, pos: '50% 50%', text: g.text || '', tag: (frei ? '' : 'Testphase · ') + (g.art ? g.art + ' · ' : '') + 'v' + g.v + ' · von Mario', sec: frei ? 0 : 1, cls: 'xl' });
Promise.all(['mario-spiele.json', 'mario-frei.json'].map(f => fetch(f + '?' + Math.floor(Date.now() / 60000), { cache: 'no-store' }).then(r => r.ok ? r.json() : []).catch(() => []))).then(([a, f]) => { MARIO = Array.isArray(a) ? a : []; MFREI = Array.isArray(f) ? f : []; (typeof draw === 'function' && draw()); });
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const $ = id => document.getElementById(id);
const B = () => window.BB;
const pic = g => g.art || IMG(g.who);
// Bild oder kurze Spielvorschau (Video, stumm, in Schleife)
const media = (g, lazy) => g.vid ? `<video src="${g.vid}" poster="${g.img}" autoplay muted loop playsinline preload="metadata" style="width:100%;height:100%;object-fit:cover;display:block"></video>` : `<img src="${g.img}" alt=""${lazy ? ' loading="lazy"' : ''} style="object-position:${g.pos}">`;
// Lofi-Radio (selbst erzeugt, kein Copyright) – Knopf im Kopf
const musB = () => { const o = window.BBLofi ? BBLofi.on() : 0; return `<button class="ib mu ${o ? 'on' : ''}" data-mu aria-pressed="${o ? 'true' : 'false'}" aria-label="Lofi-Musik ${o ? 'aus' : 'an'}" title="Lofi-Radio"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true">${o ? '<path class="eq" d="M6 19V9"/><path class="eq" d="M12 19V5"/><path class="eq" d="M18 19V11"/>' : '<path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/>'}</svg></button>`; };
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
['topG', 'games', 'list'].forEach(id => { const el = document.getElementById(id); if (el) el.addEventListener('click', e => { const t = e.target.closest('[data-lb]'); if (!t) return; e.preventDefault(); e.stopPropagation(); try { BB.open('board', t.dataset.lb); } catch (er) {} }); });
const GLOW = { mm: '#ffc62b', drill: '#8b5cff', runner: '#7ad94f', schach: '#f2a93b', kh: '#3fbf7a', ernte: '#e8643a', kl: '#d8364a', kt: '#5fd36a', hl: '#e0a040', hw: '#5aa0ff', ks: '#e0a83a', kk: '#7cf05a', zk: '#ff8a3a', sl: '#14c8f0', bt: '#7ee04a', fb: '#f3c443', st: '#5ef0b0', bw: '#3ea1ff', ol: '#ffb74d', wk: '#f2a93b', kr: '#ffd54a', kz: '#ffb84a', uf: '#4ab4ff', sf: '#f0c667', wb: '#ff7a4d' };
const glow = g => GLOW[g.k] || '#b6f36a';
const chev = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>';

// Neue Spiele: 7 Tage lang „Neu“ und ganz oben, das neueste zuerst
const REL_TAGE = 7;
const relT = g => g && g.rel ? new Date(g.rel + 'T00:00:00').getTime() : 0;
const isRel = g => !!relT(g) && Date.now() - relT(g) < REL_TAGE * 864e5;
const sortGames = list => list.map((g, i) => ({ g, i })).sort((x, y) => (isRel(y.g) - isRel(x.g)) || (isRel(x.g) && isRel(y.g) ? relT(y.g) - relT(x.g) : 0) || (upT(y.g) - upT(x.g)) || (x.i - y.i)).map(x => x.g);
