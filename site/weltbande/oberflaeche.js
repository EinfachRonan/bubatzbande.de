// Lobby, Spielfeld und Eingabe. Kennt keine Regeln: Was geht, sagt partie.erlaubt(), was passiert ist, sagen die Ereignisse.
import { partie } from './vertrag/partie.js';
import { partieServer } from './partie-server.js';
import { neuerZufall } from './vertrag/zufall.js';
import { auftragText, fehlerText, anleitung } from './texte.js';
import { satzWert } from './regeln.js';
import { skins, holzBereit } from './skins.js';
import { rueckseite, vorderseite, symbolFarbe, symbolVon, symbolBild } from './karten.js';

const FARBNAMEN = ['Rot', 'Gelb', 'Blau', 'Grün', 'Lila'];
const FEHLER = { ...fehlerText, keinRaum: 'Diesen Raum gibt es nicht. Schau nochmal auf den Code.', voll: 'Der Raum ist voll, mehr als fünf gehen nicht.', laeuftSchon: 'Die Partie läuft schon. Warst du dabei? Dann nimm genau den Namen von vorhin.', nochDa: 'Unter diesem Namen spielt gerade noch jemand. Bist du das auf einem anderen Gerät, schließ das Spiel dort und tipp nochmal auf Beitreten.', keinZugang: 'Dein Platz wurde freigegeben oder läuft jetzt auf einem anderen Gerät. Mit Code und deinem Namen kommst du zurück, sobald er frei ist.', veraltet: 'Da war jemand schneller. Der Stand ist jetzt aktuell.', nichtErlaubt: 'Das geht gerade nicht.', zuGross: 'Das war zu viel auf einmal.', offline: 'Keine Verbindung. Wir versuchen es weiter.' };
const STANDARD = { modus: 'welt', aufbau: 'austeilen', verteidigung: 'selbst' };
const NS = 'http://www.w3.org/2000/svg';

const lager = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* ohne Speicher geht es auch */ } },
  weg(k) { try { localStorage.removeItem(k); } catch { /* egal */ } },
  codes() { try { return Object.keys(localStorage).filter(k => k.startsWith('wb_zugang_')).map(k => k.slice(10)); } catch { return []; } }
};
/** Element bauen. Texte landen immer als Text im DOM, nie als HTML. */
function h(tag, attr, ...kinder) {
  const e = document.createElement(tag); setze(e, attr); if (e.classList.contains('haupt')) e.classList.add('wb-knopf');
  e.append(...kinder.flat().filter(k => k != null && k !== false)); return e;
}
function s(tag, attr, ...kinder) { const e = document.createElementNS(NS, tag); setze(e, attr); e.append(...kinder.flat().filter(Boolean)); return e; }
function setze(e, attr) {
  for (const [k, v] of Object.entries(attr ?? {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'value') e.value = v; else e.setAttribute(k, v === true ? '' : v);
  }
}
/** Nur für fertige Bausteine aus karte.js, nie für Eingaben von Spielern */
const baustein = html => { const e = document.createElement('div'); e.innerHTML = html; return e.firstElementChild; };
const warte = ms => new Promise(f => setTimeout(f, ms));
/** 3D-Brett laden. Geht es nicht (alter Browser, kein WebGL), spielt man auf der flachen Karte weiter. */
async function lade3d(look) {
  if (!globalThis.THREE) await new Promise((ok, nein) => { const e = document.createElement('script'); e.src = new URL('three.min.js', import.meta.url); e.onload = ok; e.onerror = nein; document.head.append(e); });
  const [{ brett3d }] = await Promise.all([import('./brett3d.js'), document.fonts?.load('20px Lilita').catch(() => {}), document.fonts?.load('700 12px Figtree').catch(() => {}), ...['20px Marcellus', '500 12px Jost', '700 12px Jost'].map(f => document.fonts?.load(f).catch(() => {})), holzBereit]);
  return brett3d(look);
}
const PHASEN = [['Verstärken', 'M12 4v16M4 12h16'], ['Angreifen', 'M4 4l13 13M20 4L7 17M14 20l6-6M10 20l-6-6'], ['Verlegen', 'M3 8h14l-4-4M21 16H7l4 4']];
const truppen = n => n === 1 ? '1 Truppe' : `${n} Truppen`;

/** `look` ist das ganze Modul karte.js: karte, zeichen und die Zeichenbausteine */
export function starten({ wurzel, regeln, look, netz, solo }) {
  const { karte, zeichen: ZE } = look;
  const G = new Map(karte.gebiete.map(g => [g.id, g])), K = new Map(karte.kontinente.map(k => [k.id, k]));
  const punkt = farbe => h('span', { class: 'punkt', 'data-farbe': farbe }, s('svg', { viewBox: '0 0 24 24', 'aria-hidden': 'true' }, s('path', { d: ZE[farbe] })));
  let aufraeumen = () => {}, brett3 = null;
  const brettBereit = lade3d(look).then(b => { brett3 = b; }, e => console.warn('3D geht hier nicht, flache Karte', e));
  // ---------- Look und Kampf-Ansicht, merkt sich das Gerät ----------
  let skin = 'edelholz', lookRaum = null, kampfArt = lager.get('wb_kampf') === 'wuerfel' ? 'wuerfel' : 'figuren';
  /** Jede Partie startet in Edelholz. Umgestellt wird nur im Spiel, das gilt bis zum Ende dieser Partie. */
  function setzeLook(s, merken = true) { skin = s; if (merken && lookRaum) lager.set('wb_look', { raum: lookRaum, look: s }); document.body.dataset.skin = s; skins[s].farben.forEach((f, i) => document.body.style.setProperty('--sp' + i, f)); document.body.style.setProperty('--neutral', skins[s].neutral); }
  const auswahl = (titel, liste, jetzt, f) => { const g = h('div', { class: 'auswahl', role: 'group', 'aria-label': titel }, liste.map(([k, name, farben]) => h('button', { type: 'button', 'data-w': k, 'aria-pressed': String(k === jetzt()), onclick: () => { f(k); g.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.w === jetzt()))); } }, farben && h('i', { style: `background:linear-gradient(135deg,${farben[0]} 50%,${farben[1]} 50%)` }), name))); return g; };
  const lookWahl = () => auswahl('Look', Object.entries(skins).map(([k, v]) => [k, v.name, [k === 'schatzkarte' ? '#e2c68f' : v.grund, v.pfeil]]), () => skin, k => { setzeLook(k); if (brett3?.svg.isConnected) setTimeout(() => brett3.look(k), 30); });
  setzeLook(skin, false);
  const zeige = (...x) => { lookRaum = null; setzeLook('edelholz', false); aufraeumen(); aufraeumen = () => {}; document.querySelectorAll('dialog').forEach(d => d.remove()); wurzel.replaceChildren(...x); };
  const startCode = () => (new URLSearchParams(location.search).get('c') ?? '').toUpperCase().slice(0, 4);
  const meinName = () => lager.get('wb_name') ?? globalThis.BB?.profile?.name ?? '';

  // ---------- Start ----------
  function startSeite(hinweis = '') {
    const name = h('input', { type: 'text', id: 'name', maxlength: 16, autocomplete: 'nickname', value: meinName() });
    const code = h('input', { type: 'text', id: 'code', maxlength: 4, autocomplete: 'off', autocapitalize: 'characters', spellcheck: 'false', value: startCode() });
    const info = h('p', { role: 'status', class: 'leise' }, hinweis);
    let laeuft = false, lauf = 0;
    const los = async (n, tat) => {
      if (laeuft) return; const dieser = ++lauf;
      const wer = name.value.trim() || 'Gast'; lager.set('wb_name', wer); laeuft = true; info.textContent = 'Einen Moment …';
      let a; // Eben erst rausgeflogen: Der alte Platz gilt noch bis zu 45 s als aktiv. So lange von selbst weiterprobieren.
      for (const ende = Date.now() + 60000; ;) {
        try { a = await tat({ name: wer }); } catch { a = { ok: false, grund: 'offline' }; }
        if (a.ok || a.grund !== 'nochDa' || Date.now() > ende) break;
        info.textContent = 'Dein Platz gilt noch als aktiv. Wir holen dich gleich automatisch rein, das dauert höchstens eine Minute …';
        laeuft = false; await new Promise(f => setTimeout(f, 4000)); if (!info.isConnected || dieser !== lauf) return; laeuft = true;
      }
      if (!info.isConnected) return;
      laeuft = false;
      if (!a.ok) { info.textContent = FEHLER[a.grund] ?? a.grund; return; }
      if (n !== solo) lager.set('wb_zugang_' + a.zugang.code, a.zugang);
      raumSeite(n, a.zugang);
    };
    const offen = solo.offen(), codes = netz ? lager.codes() : [];
    const rein = e => { e.preventDefault(); const c = code.value.trim().toUpperCase(), z = lager.get('wb_zugang_' + c); if (z) raumSeite(netz, z); else if (c.length === 4) los(netz, ich => netz.beitreten(c, ich)); else info.textContent = 'Der Code hat vier Buchstaben.'; };
    zeige(h('main', { class: 'seite start' }, h('div', { class: 'blatt' },
      h('h1', {}, 'Weltbande'),
      h('p', {}, 'Verteil deine Truppen, würfel dich durch und hol dir die Karte. Zu zweit bis zu fünft.'),
      offen && h('button', { class: 'haupt', onclick: () => raumSeite(solo, offen) }, 'Partie gegen Bots fortsetzen'),
      codes.length > 0 && h('div', { class: 'zeile' }, codes.map(c => h('button', { class: 'weit', onclick: () => raumSeite(netz, lager.get('wb_zugang_' + c)) }, `Zurück in Raum ${c}`))),
      h('label', { class: 'feld' }, h('span', {}, 'Dein Name'), name),
      netz && h('form', { class: 'feld', onsubmit: rein }, h('label', { for: 'code' }, h('b', {}, 'Raum-Code')), h('div', { class: 'zeile' }, h('div', { class: 'weit' }, code), h('button', { class: startCode() ? 'haupt' : null }, 'Beitreten'))),
      netz && h('button', { class: offen || startCode() ? null : 'haupt', onclick: () => los(netz, ich => netz.erstellen(ich, STANDARD)) }, 'Neuen Raum aufmachen'),
      h('button', { class: netz || offen ? null : 'haupt', onclick: () => los(solo, ich => solo.erstellen(ich, STANDARD)) }, offen ? 'Neue Partie gegen Bots' : 'Allein gegen Bots'),
      globalThis.BB && h('a', { class: 'heim', href: '../' }, 'Zur Bubatzbande'),
      info)));
  }

  // ---------- Raum: Lobby und Spiel teilen sich Verbindung und Takt ----------
  function raumSeite(n, zugang) {
    const P = (n.vertreten ? partieServer : partie)({ netz: n, regeln, karte, zugang });
    let zu = false, bereit = false, uhr, botUhr, ansicht = null, geladen = false, erste = true;
    const raus = (text, vergessen) => { if (vergessen && n !== solo) lager.weg('wb_zugang_' + zugang.code); startSeite(text); };
    const ctx = { P, netz: n, zugang, ich: zugang.sitz, raus, solo: n === solo, get geladen() { return geladen; }, tempo: lager.get('wb_tempo') ?? 1 };

    async function holen() {
      if (!bereit || zu) return; clearTimeout(uhr); let a;
      try { a = await P.laden(); } catch { a = { ok: false, grund: 'offline' }; }
      if (zu) return;
      if (!a.ok && ['keinRaum', 'keinZugang'].includes(a.grund)) return raus(FEHLER[a.grund], true);
      ansicht?.netzweg?.(!a.ok); if (a.ok) geladen = true;
      const eigen = P.raum?.status === 'lobby' || P.stand.wartetAuf === zugang.sitz;
      clearTimeout(uhr);
      uhr = setTimeout(holen, document.hidden ? 20000 : eigen ? 4000 : 1500);
    }
    async function bots() {
      try { if (geladen && !ansicht?.beschaeftigt?.()) await P.vertreten(neuerZufall()); } catch { /* nächster Takt versucht es wieder */ }
      if (!zu) botUhr = setTimeout(bots, P.stand.phase.startsWith('aufbau') ? 120 : ctx.tempo === 2 ? 350 : 1200);
    }
    const weg = P.beiAenderung(x => {
      if (zu || !P.raum) return;
      const art = P.raum.status === 'lobby' ? 'lobby' : 'spiel';
      if (ansicht?.art !== art) { document.querySelectorAll('dialog').forEach(d => d.remove()); ansicht?.stopp?.(); ansicht = art === 'lobby' ? lobby(ctx, holen) : spiel(ctx); wurzel.replaceChildren(ansicht.wurzel); ansicht.da?.();
        if (art === 'spiel' && erste && n !== solo) ansicht.willkommen?.(); erste = false; }
      ansicht.neu(x);
    });
    const abo = n.beiNeuem(zugang, holen), sicht = () => { if (!document.hidden) holen(); };
    document.addEventListener('visibilitychange', sicht); addEventListener('online', holen);
    zeige(h('p', { class: 'laden' }, 'Raum wird geladen …'));
    aufraeumen = () => { zu = true; clearTimeout(uhr); clearTimeout(botUhr); weg(); abo?.(); ansicht?.stopp?.(); document.removeEventListener('visibilitychange', sicht); removeEventListener('online', holen); };
    brettBereit.then(() => { if (zu) return; bereit = true; holen(); bots(); });
  }

  // ---------- Lobby ----------
  function lobby({ P, netz: n, zugang, ich, raus, solo: allein }, holen) {
    const blatt = h('div', { class: 'blatt' }), info = h('p', { role: 'status', class: 'leise' });
    let zuletzt = '', beschaeftigt = false;
    const sagen = t => { info.textContent = t; };
    async function op(o) {
      let a; try { a = await n.lobby(zugang, o); } catch { a = { ok: false, grund: 'offline' }; }
      sagen(a.ok ? '' : FEHLER[a.grund] ?? a.grund); await holen(); return a;
    }
    async function los() {
      if (beschaeftigt) return; beschaeftigt = true;
      try {
        let a;
        for (let i = 0; i < 3; i++) { // 'veraltet' heißt: genau jetzt kam oder ging jemand. Dann mit der neuen Liste nochmal.
          const r = P.raum; if (r.status !== 'lobby' || r.plaetze.length < 2) return;
          a = await P.tun({ t: 'start', karte: karte.id, regelVersion: regeln.version, optionen: r.optionen, spieler: r.plaetze.map(p => ({ sitz: p.sitz, name: p.name, farbe: p.farbe, bot: p.art === 'bot' })) });
          if (a.ok || a.grund !== 'veraltet') break; await P.laden();
        }
        if (!a.ok) sagen(FEHLER[a.grund] ?? a.grund);
      } finally { beschaeftigt = false; holen(); }
    }
    const link = () => { const u = new URL(location.href); u.search = '?c=' + zugang.code; u.hash = ''; return u.href; };
    const wahl = (feld, titel, texte, chef, o) => h('fieldset', { class: 'wahl', disabled: !chef }, h('legend', {}, titel),
      texte.map(([wert, text]) => h('label', {}, h('input', { type: 'radio', name: feld, value: wert, checked: o[feld] === wert, onchange: () => op({ t: 'optionen', optionen: { ...P.raum.optionen, [feld]: wert } }) }), text)));
    function malen() {
      const r = P.raum, neu = JSON.stringify(r.plaetze) + JSON.stringify(r.optionen) + r.host;
      if (neu === zuletzt) return; zuletzt = neu;
      const chef = r.host === ich, mich = r.plaetze.find(p => p.sitz === ich), voll = r.plaetze.length >= 5;
      const fokus = document.activeElement?.closest?.('.blatt') === blatt ? [...blatt.querySelectorAll('button,input')].indexOf(document.activeElement) : -1;
      blatt.replaceChildren(
        allein ? h('h1', {}, 'Gegen Bots') : h('div', { class: 'feld' }, h('h2', {}, 'Raum-Code'), h('div', { class: 'raumcode' }, r.code),
          h('div', { class: 'zeile' }, h('button', { onclick: async () => { const text = n.art === 'artefakt' ? r.code : link(); try { await navigator.clipboard.writeText(text); sagen('Kopiert, ab damit an deine Leute.'); } catch { sagen(text); } } }, n.art === 'artefakt' ? 'Code kopieren' : 'Einladungslink kopieren'))),
        h('div', {}, h('h2', {}, `Mit dabei: ${r.plaetze.length} von 5`), h('ul', { class: 'leute' }, r.plaetze.map(p => h('li', {}, punkt(p.farbe), h('b', {}, p.name + (p.sitz === ich ? ' (du)' : '')),
          h('span', { class: 'leise' }, p.art === 'bot' ? 'Bot' : !p.da ? 'Gerade weg' : p.sitz === r.host && !allein ? 'Gastgeber' : ''),
          chef && p.sitz !== ich && h('button', { class: 'leicht', 'aria-label': `${p.name} entfernen`, onclick: () => op({ t: 'platzFrei', sitz: p.sitz }) }, 'Entfernen')))),
          chef && h('button', { disabled: voll, onclick: () => op({ t: 'botDazu' }) }, voll ? 'Alle Plätze belegt' : 'Bot dazu')),
        h('div', { class: 'feld' }, h('span', {}, 'Deine Farbe'), h('div', { class: 'farben' }, [0, 1, 2, 3, 4].map(f => { const wer = r.plaetze.find(p => p.farbe === f && p.sitz !== ich && !(allein && p.art === 'bot')); return h('button', { 'aria-label': FARBNAMEN[f], 'aria-pressed': String(mich?.farbe === f), disabled: !!wer, onclick: () => op({ t: 'ich', farbe: f }) }, punkt(f)); }))),
        h('div', { class: 'feld' }, wahl('modus', 'Ziel', [['welt', 'Ganze Karte erobern'], ['mission', 'Geheime Aufträge']], chef, r.optionen),
          h('p', { class: 'leise' }, r.plaetze.length === 2 ? 'Zu zweit geht es immer um die ganze Karte, mit einer neutralen Armee dazwischen.' : r.optionen.modus === 'mission' ? 'Die Startgebiete werden ausgeteilt.' : 'Die Startgebiete sucht ihr euch reihum aus.')),
        wahl('verteidigung', 'Verteidigung', [['selbst', 'Würfel selbst wählen'], ['auto', 'Läuft automatisch']], chef, r.optionen),
        chef ? h('button', { class: 'haupt', disabled: r.plaetze.length < 2, onclick: los }, r.plaetze.length < 2 ? 'Mindestens zwei Leute oder Bots' : 'Partie starten') : h('p', {}, `${r.plaetze.find(p => p.sitz === r.host)?.name ?? 'Der Gastgeber'} startet die Partie.`),
        info, h('button', { class: 'leicht', onclick: async () => { if (!allein) { try { await n.lobby(zugang, { t: 'platzFrei', sitz: ich }); } catch { /* Platz läuft dann ab */ } } raus('', true); } }, 'Raum verlassen'));
      if (fokus >= 0) blatt.querySelectorAll('button,input')[fokus]?.focus({ preventScroll: true });
    }
    return { art: 'lobby', wurzel: h('main', { class: 'seite lobby' }, blatt), neu: malen, netzweg: w => { if (w) sagen(FEHLER.offline); else if (info.textContent === FEHLER.offline) sagen(''); } };
  }

  // ---------- Spiel ----------
  function spiel(ctx) {
    const { P, ich, raus } = ctx, gemerkt = lager.get('wb_look');
    lookRaum = ctx.zugang.code + ctx.zugang.schluessel.slice(0, 8); setzeLook(gemerkt?.raum === lookRaum && skins[gemerkt.look] ? gemerkt.look : 'edelholz', false);
    let von = null, nach = null, anzahl = 1, wuerfel = 3, sendet = false, automatik = false, offline = false, gemalt = false, bild = 0, meldUhr, lage = '', endeGezeigt = false, fremd = false;
    const verlauf = [], brett = brett3 ?? kartenBrett(tippen), arena = brett3?.arena;
    if (brett3) { brett3.neu(tippen, bonusSagen, (art, da) => { kampfArt = art; lager.set('wb_kampf', art); if (da) { schlange.push({ tu: () => arena.nochmal() }); pumpen(); } }); brett3.look(skin); arena.art = kampfArt; }
    const maus = matchMedia('(hover:hover) and (pointer:fine)').matches, KLICK = maus ? 'Klick' : 'Tipp';
    let kampfModus = false, laedt = false, pumpt = false, tot = false, schattenStand = null; const schlange = [];
    const spielerListe = h('ul', { class: 'spieler' }), pult = h('section', { class: 'pult', 'aria-label': 'Dein Zug' }), meldung = h('button', { class: 'meldung', hidden: true, title: 'Verlauf ansehen', onclick: verlaufZeigen }), ansage = h('div', { role: 'status' }, meldung);
    const buehne = h('div', { class: 'buehne' }, brett.svg, h('div', { class: 'zoom' }, h('button', { 'aria-label': 'Näher ran', onclick: () => brett.zoom(1.35) }, '+'), h('button', { 'aria-label': 'Weiter weg', onclick: () => brett.zoom(1 / 1.35) }, '−')), ansage, pult);
    const wurzelEl = h('main', { class: brett3 ? 'spiel' : 'spiel flach' }, h('header', { class: 'kopf' }, spielerListe, h('button', { 'aria-label': 'Menü', onclick: menue }, '☰')), buehne);
    const rundum = () => { if (!pult.isConnected) return; const quer = matchMedia('(orientation:landscape) and (max-height:500px)').matches; const gross = matchMedia('(min-width:1200px) and (min-height:640px)').matches; brett.raender?.(quer ? 0 : gross ? 64 : pult.offsetHeight + 16, quer ? pult.offsetWidth + 14 : 0, gross ? pult.getBoundingClientRect().height + 28 : 0); };
    const pultBeob = new ResizeObserver(rundum); pultBeob.observe(pult); pultBeob.observe(buehne);

    const sp = i => P.stand.spieler.find(p => p.sitz === i);
    const name = i => i === 'neutral' ? 'Neutral' : i === ich ? 'Du' : sp(i)?.name ?? '?';
    const farbe = i => i === 'neutral' ? 'neutral' : i == null ? 'frei' : sp(i)?.farbe ?? 'neutral';
    const gn = id => G.get(id)?.name ?? id;
    function melden(t, dauer = 3200, f, extra) { meldung.replaceChildren(...[f != null && punkt(f), h('span', {}, t), extra].filter(Boolean)); meldung.hidden = false; clearTimeout(meldUhr); meldUhr = setTimeout(() => { meldung.hidden = true; }, dauer); }
    /** Bonus antippen: Wer hat wie viel davon? */
    function bonusSagen(id) {
      const k = K.get(id), alle = karte.gebiete.filter(g => g.kontinent === id), z = new Map(); for (const g of alle) { const w = P.stand.gebiete[g.id]?.sitz; if (w != null) z.set(w, (z.get(w) ?? 0) + 1); }
      const l = [...z].sort((a, b) => (b[0] === ich) - (a[0] === ich) || b[1] - a[1]), ganz = l.find(([, n]) => n === alle.length);
      melden(ganz ? `${k.name}: ${name(ganz[0])} ${ganz[0] === ich ? 'bekommst' : 'bekommt'} +${k.bonus} pro Zug` : `${k.name} +${k.bonus}, ${alle.length} Gebiete: ${l.map(([w, n]) => `${name(w)} ${n}`).join(', ')}`, 4500);
    }

    async function tun(aktion) {
      if (sendet) return false; sendet = true; malen();
      let a; try { a = await P.tun(aktion); } catch { a = { ok: false, grund: 'offline' }; }
      sendet = false; if (!a.ok) { automatik = false; melden(FEHLER[a.grund] ?? 'Das geht gerade nicht.'); } malen(); return a.ok;
    }

    function tippen(id) {
      if (sendet || pumpt || arena?.offen || !id) return; const e = P.erlaubt(), st = P.stand;
      if (e.waehlen.includes(id)) return void tun({ t: 'waehlen', gebiet: id });
      if (e.setzen?.gebiete.includes(id)) {
        if (st.phase === 'aufbauSetzen') return void tun({ t: 'setzen', gebiet: id, anzahl: 1 });
        if (von === id) anzahl = Math.min(e.setzen.max, anzahl + 1); else { von = id; anzahl = 1; }
        return malen();
      }
      const quellen = e.angriffe.length ? e.angriffe.map(a => a.von) : e.verlegen.map(v => v.von);
      const ziele = von == null ? [] : e.angriffe.length ? e.angriffe.filter(a => a.von === von).map(a => a.nach) : e.verlegen.find(v => v.von === von)?.nach ?? [];
      if (ziele.includes(id) && id !== von) {
        nach = nach === id ? null : id;
        if (e.angriffe.length) wuerfel = e.angriffe.find(a => a.von === von && a.nach === id).maxWuerfel; else anzahl = e.verlegen.find(v => v.von === von).max;
      } else if (quellen.includes(id)) { von = von === id && !nach ? null : id; nach = null; }
      else if (von != null) { von = nach = null; }
      else { const g = st.gebiete[id]; melden(`${gn(id)}: ${g.sitz == null ? 'noch frei' : name(g.sitz)}, ${truppen(g.truppen)}`, 3200, g.sitz == null || g.sitz === 'neutral' ? null : farbe(g.sitz)); return; }
      malen();
    }

    /** Auswahl wegwerfen, sobald sie nicht mehr passt */
    function pruefen(e) {
      const st = P.stand, neu = [st.phase, st.runde, st.amZug, st.wartetAuf].join();
      if (neu !== lage) {
        const kampfWeiter = st.wartetAuf === ich && st.phase === 'angreifen'; lage = neu;
        if (!kampfWeiter) von = nach = null;
        if (e.nachruecken) anzahl = e.nachruecken.max; else anzahl = 1;
      }
      if (e.setzen) { if (!e.setzen.gebiete.includes(von)) von = null; nach = null; anzahl = Math.max(1, Math.min(anzahl, e.setzen.max)); }
      else if (e.angriffe.length) {
        const a = e.angriffe.find(a => a.von === von && a.nach === nach); if (a) wuerfel = Math.min(wuerfel, a.maxWuerfel); else { nach = null; if (!e.angriffe.some(a => a.von === von)) von = null; }
      } else if (e.verlegen.length) { const v = e.verlegen.find(v => v.von === von); if (!v) von = nach = null; else { if (!v.nach.includes(nach)) nach = null; anzahl = Math.max(1, Math.min(anzahl, v.max)); } }
      else if (e.nachruecken) anzahl = Math.max(e.nachruecken.min, Math.min(anzahl, e.nachruecken.max));
      else von = nach = null;
    }

    function malen() { if (!bild) bild = requestAnimationFrame(() => { bild = 0; jetzt(); }); }
    const partei = id => { const g = schattenStand?.gebiete[id] ?? P.stand.gebiete[id]; return { id, f: farbe(g.sitz), n: g.truppen, name: name(g.sitz), ort: gn(id), du: g.sitz === ich }; };
    const beteiligt = (a, b, wer) => [a, b].some(id => (schattenStand ?? P.stand).gebiete[id]?.sitz === ich) || wer === ich;
    /** Arena auf, solange ich an einem Kampf beteiligt bin */
    function arenaStellen(st) {
      const k = st.phase === 'verteidigen' ? st.kampf : null, meiner = kampfModus && st.phase === 'angreifen' && st.wartetAuf === ich && von && nach;
      const paar = k && beteiligt(k.von, k.nach, st.wartetAuf) ? [k.von, k.nach] : meiner ? [von, nach] : null;
      if (!meiner && !(k && st.amZug === ich)) kampfModus = false;
      if (!paar) return arena.zu(); arena.auf(partei(paar[0]), partei(paar[1])); meldung.hidden = true;
      if (k && st.wartetAuf !== ich) arena.sagen(`${name(st.wartetAuf)} wählt Würfel …`); else if (k) arena.sagen(`${name(st.amZug)} greift mit ${k.angreifer} ${k.angreifer === 1 ? 'Würfel' : 'Würfeln'} an`);
    }
    function jetzt() {
      if (tot || pumpt || laedt) return; // Erst den Kampf zu Ende zeigen, dann das Ergebnis
      const st = P.stand; if (!st || st.phase === 'leer') { if (P.nr > 0) { pult.replaceChildren(h('h2', {}, fremd ? 'Partie stammt aus einer alten Version' : 'Partie lässt sich nicht öffnen'), h('button', { onclick: () => raus('', true) }, 'Zur Startseite')); } return; }
      const e = P.erlaubt(); pruefen(e); gemalt = true; if (arena) arenaStellen(st);
      const quellen = new Set(e.setzen ? e.setzen.gebiete : e.waehlen.length ? e.waehlen : e.angriffe.length ? e.angriffe.map(a => a.von) : e.verlegen.map(v => v.von));
      const ziele = new Set(von == null || e.setzen ? [] : e.angriffe.length ? e.angriffe.filter(a => a.von === von).map(a => a.nach) : e.verlegen.find(v => v.von === von)?.nach ?? []);
      const k = st.kampf;
      brett.malen({ st, ich, farbe, name, kann: id => quellen.has(id) || ziele.has(id), von: k?.von ?? von, nach: k?.nach ?? nach, ziele: k ? new Set([k.nach]) : ziele, waehlt: von != null && !e.setzen });
      spielerListe.replaceChildren(...st.spieler.map(p => {
        const n = Object.values(st.gebiete).filter(g => g.sitz === p.sitz).length, platz = P.raum?.plaetze.find(q => q.sitz === p.sitz), dran = st.wartetAuf === p.sitz;
        return h('li', {}, h('button', { class: [dran && 'dran', p.raus && 'raus'].filter(Boolean).join(' '), 'data-farbe': p.farbe, 'aria-label': `${p.sitz === ich ? 'Du' : p.name}: ${n} Gebiete, ${p.karten.length} Karten${dran ? ', ist dran' : ''}`, onclick: spielerZeigen }, punkt(p.farbe), h('b', {}, p.sitz === ich ? 'Du' : p.name), h('span', {}, p.raus ? 'raus' : platz && !platz.da ? `${n} (Bot)` : n)));
      }));
      pultMalen(st, e);
      if (k && st.wartetAuf === ich) brett.zeigen([k.von, k.nach]);
      if (automatik && !sendet && st.phase.startsWith('aufbau') && st.wartetAuf === ich) tun(regeln.bot(st, ich, karte, neuerZufall()));
      if (st.phase === 'ende' && !endeGezeigt) { endeGezeigt = true; setTimeout(endeZeigen, ctx.geladen ? 900 : 0); }
    }

    // ---------- Pult: ein klarer nächster Schritt ----------
    const phaseNr = st => ({ verstaerken: 0, pflichtTausch: 0, angreifen: 1, verteidigen: 1, nachruecken: 1, verlegen: 2 })[st.phase] ?? null;
    let fokusName = null;
    function knopf(text, f, klasse, extra) { return h('button', { class: klasse, disabled: sendet, 'data-k': text, onclick: f, ...extra }, text); }
    function regler(min, max) {
      const setz = n => { anzahl = Math.max(min, Math.min(max, n)); malen(); };
      return h('div', { class: 'regler' }, h('button', { 'data-k': 'minus', 'aria-label': 'Weniger', disabled: anzahl <= min, onclick: () => setz(anzahl - 1) }, '−'), h('output', {}, anzahl), h('button', { 'data-k': 'plus', 'aria-label': 'Mehr', disabled: anzahl >= max, onclick: () => setz(anzahl + 1) }, '+'),
        max > min && h('button', { class: 'alle', 'data-k': 'alle', disabled: anzahl >= max, onclick: () => setz(max) }, 'Alle'));
    }
    /** Wurfknopf: kurz tippen wirft, gedrückt halten lädt auf. Die Kraft ist nur Show, gewürfelt wird in den Regeln oder auf dem Server. */
    function wurfKnopf(text, seiteNr, anzahlW, aktion, klasse = 'haupt') {
      const los = async () => { arena.loslassen(); laedt = false; b.classList.remove('laedt'); if (!await tun(aktion())) arena.fallenlassen(); };
      const an = () => { laedt = true; b.classList.add('laedt'); arena.laden(seiteNr, anzahlW()); };
      const b = h('button', { class: klasse + ' wurfknopf', disabled: sendet, 'data-k': text, oncontextmenu: e => e.preventDefault(),
        onclick: e => { if (e.detail === 0 && !laedt && !sendet) { an(); los(); } },
        onpointerdown: e => { if (e.button > 0 || laedt || sendet) return; an();
          const ab = x => { if (x.pointerId !== e.pointerId) return; removeEventListener('pointerup', ab); removeEventListener('pointercancel', ab); if (tot) return; if (x.type === 'pointerup') los(); else { laedt = false; b.classList.remove('laedt'); arena.fallenlassen(); malen(); } };
          addEventListener('pointerup', ab); addEventListener('pointercancel', ab); } }, h('span', {}, text), h('small', {}, maus && klasse.includes('haupt') ? 'Leertaste oder halten' : 'oder halten'));
      return Object.assign(b, { halten: an, werfen: los });
    }
    function pultMalen(st, e) {
      const mich = sp(ich), dran = st.wartetAuf === ich, t = [], taten = [];
      const wuerfelWahl = max => h('div', { class: 'anzahl', role: 'group', 'aria-label': 'Würfel' }, Array.from({ length: max }, (_, i) => h('button', { 'data-k': 'w' + (i + 1), 'aria-pressed': String(wuerfel === i + 1), onclick: () => { wuerfel = i + 1; malen(); } }, i + 1)));
      const autoKnopf = () => knopf(automatik ? 'Automatik stoppen' : 'Rest automatisch', () => { automatik = !automatik; malen(); });
      let titel = '';
      if (st.phase === 'ende') { titel = st.sieger.includes(ich) ? 'Du hast gewonnen!' : `${st.sieger.map(name).join(' und ')} gewinnt`; taten.push(knopf('Ergebnis ansehen', endeZeigen, 'haupt')); }
      else if (!dran) {
        titel = mich?.raus ? 'Du bist raus' : st.phase === 'verteidigen' ? `${name(st.wartetAuf)} verteidigt` : `${name(st.wartetAuf)} ist dran`;
        t.push(st.kampf && st.phase === 'verteidigen' ? `${gn(st.kampf.von)} gegen ${gn(st.kampf.nach)}` : mich?.raus ? 'Du kannst noch zuschauen.' : PHASEN[phaseNr(st)]?.[0] ?? 'Aufbau');
      } else if (e.waehlen.length) { titel = 'Such dir ein freies Gebiet aus'; t.push(`${KLICK} es auf der Karte an.`); taten.push(autoKnopf()); }
      else if (e.verteidigen) {
        const k = st.kampf; titel = st.gebiete[k.nach].sitz === ich ? `Verteidige ${gn(k.nach)}` : `Würfle für ${gn(k.nach)}`; if (st.gebiete[k.nach].sitz !== ich) t.push('Du würfelst für die neutrale Armee.'); t.push('Gleichstand gewinnt die Abwehr.');
        for (let i = e.verteidigen.maxWuerfel; i >= 1; i--) { const text = i === 1 ? '1 Würfel' : `${i} Würfel`, akt = () => ({ t: 'verteidigen', wuerfel: i }), kl = i === e.verteidigen.maxWuerfel ? 'haupt' : '';
          taten.push(arena?.offen ? wurfKnopf(text, 1, () => i, akt, kl) : knopf(text, () => tun(akt()), kl)); }
      } else if (e.nachruecken) {
        titel = `${gn(st.kampf?.nach) ?? 'Gebiet'} gehört dir`; t.push('Wie viele Truppen rücken nach?');
        taten.push(regler(e.nachruecken.min, e.nachruecken.max), knopf('Nachrücken', () => tun({ t: 'nachruecken', anzahl }), 'haupt'));
      } else if (e.tauschen?.pflicht) { titel = 'Erst Karten tauschen'; t.push('Du hast zu viele Karten auf der Hand.'); taten.push(knopf('Karten tauschen', kartenZeigen, 'haupt')); }
      else if (e.setzen && st.phase === 'aufbauSetzen') {
        const neutral = st.gebiete[e.setzen.gebiete[0]]?.sitz === 'neutral';
        titel = neutral ? 'Setz eine neutrale Truppe' : 'Setz eine Truppe'; t.push(neutral ? 'Such dir aus, welches graue Gebiet stärker wird.' : `${KLICK} auf ein markiertes Gebiet. Noch ${mich.vorrat} in deinem Vorrat.`);
        taten.push(autoKnopf());
      } else if (e.setzen) {
        titel = `${truppen(st.reserve)} zu setzen`;
        if (von) { t.push(`Verstärkung für ${gn(von)}`); taten.push(regler(1, e.setzen.max), knopf('Setzen', () => tun({ t: 'setzen', gebiet: von, anzahl }), 'haupt')); } else t.push(`${KLICK} auf eins deiner Gebiete.`);
      } else if (st.phase === 'angreifen') {
        if (von && nach) {
          const a = e.angriffe.find(a => a.von === von && a.nach === nach); titel = arena?.offen ? 'Wie viele Würfel?' : `${gn(von)} gegen ${gn(nach)}`;
          if (!arena?.offen) t.push(`${st.gebiete[von].truppen} gegen ${st.gebiete[nach].truppen}`);
          if (arena && !arena.offen) taten.push(knopf('In den Kampf', () => { kampfModus = true; wuerfel = a.maxWuerfel; malen(); }, 'haupt'));
          else {
            const akt = () => ({ t: 'angreifen', von, nach, wuerfel }); taten.push(wuerfelWahl(a.maxWuerfel));
            if (st.optionen.verteidigung === 'auto') taten.push(knopf('Schnell', () => tun({ t: 'angreifen', von, nach, wuerfel: a.maxWuerfel, serie: true }), 'schnell', { title: 'Durchkämpfen bis zur Entscheidung' }));
            taten.push(arena ? wurfKnopf('Würfeln', 0, () => wuerfel, akt) : knopf('Angreifen', () => tun(akt()), 'haupt'));
          }
        } else { titel = von ? 'Wen greifst du an?' : 'Angreifen?'; t.push(von ? `Von ${gn(von)} aus.` : e.angriffe.length ? `${KLICK} auf ein eigenes Gebiet.` : 'Gerade ist kein Angriff möglich.'); }
        if (e.angriffEnde && !arena?.offen && !nach) taten.push(knopf('Verlegen', () => tun({ t: 'angriffEnde' }), !von ? 'haupt' : null));
      } else if (st.phase === 'verlegen') {
        if (von && nach) { titel = `Von ${gn(von)} nach ${gn(nach)}`; t.push('Einmal pro Zug.'); taten.push(regler(1, e.verlegen.find(v => v.von === von).max), knopf('Verlegen', () => tun({ t: 'verlegen', von, nach, anzahl }), 'haupt')); }
        else { titel = von ? 'Wohin damit?' : e.verlegen.length ? 'Truppen verlegen?' : 'Zug fertig'; t.push(von ? `${KLICK} auf ein eigenes Gebiet.` : e.verlegen.length ? 'Einmal, wenn du willst.' : 'Mehr geht in dieser Runde nicht.'); }
      }
      if (dran && e.zugEnde && !(arena?.offen && st.phase === 'angreifen')) taten.push(knopf('Zug beenden', () => tun({ t: 'zugEnde' }), von || st.phase !== 'verlegen' ? null : 'haupt'));
      const n = mich?.karten.length ?? 0, tauschbar = !!e.tauschen, imKampf = arena?.offen && st.phase === 'angreifen' && dran;
      const rechts = imKampf ? knopf('Rückzug', () => { kampfModus = false; von = nach = null; malen(); }, 'rueckzug')
        : mich && !st.phase.startsWith('aufbau') && st.phase !== 'ende' && !arena?.offen ? h('button', { class: 'stapel' + (tauschbar ? ' bereit' : '') + (n ? '' : ' leer'), 'data-k': 'karten', 'aria-label': `Deine Karten: ${n}${tauschbar ? ', Tausch möglich' : ''}`, onclick: kartenZeigen }, ...Array.from({ length: Math.max(1, Math.min(3, n)) }, () => baustein(rueckseite())), h('b', {}, n)) : mich?.mission && st.phase !== 'ende' && !arena?.offen ? knopf('Auftrag', auftragZeigen, 'rueckzug', { disabled: false }) : null;
      if (offline) t.unshift(FEHLER.offline);
      const pn = phaseNr(st), zeichenP = pn == null ? null : h('span', { class: 'phase' + (dran ? ' an' : ''), title: PHASEN[pn][0] }, s('svg', { viewBox: '0 0 24 24', 'aria-hidden': 'true' }, s('path', { d: PHASEN[pn][1] })), h('i', { 'aria-hidden': 'true' }, [0, 1, 2].map(i => h('em', { class: i === pn ? 'da' : null }))));
      fokusName = pult.contains(document.activeElement) ? document.activeElement.dataset.k : null; pult.classList.toggle('dran', dran);
      pult.replaceChildren(...[h('div', { class: 'lage' }, zeichenP, h('div', { class: 'satz' }, h('h2', {}, titel), h('p', { 'aria-live': 'polite' }, t.join(' '))), rechts), taten.length ? h('div', { class: 'taten' }, taten) : null].filter(Boolean));
      if (fokusName) [...pult.querySelectorAll('button')].find(b => b.dataset.k === fokusName)?.focus({ preventScroll: true });
    }

    // ---------- Tastatur am PC ----------
    let haelt = null;
    function taste(e) {
      if (e.ctrlKey || e.metaKey || e.altKey || document.querySelector('dialog[open]') || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;
      const da = k => { const b = [...pult.querySelectorAll('button')].find(b => b.dataset.k === k); return b && !b.disabled ? b : null; }, druck = b => { if (!b) return; e.preventDefault(); if (pult.contains(document.activeElement)) document.activeElement.blur(); b.click(); };
      if (e.key === ' ' || e.key === 'Enter') {
        const f = document.activeElement, haupt = pult.querySelector('.haupt'); if (f?.matches?.('button:focus-visible') && f !== haupt) return; // selbst angesteuerter Knopf geht vor
        e.preventDefault(); if (e.repeat || pult.inert || !haupt || haupt.disabled) return;
        if (!haupt.halten) return druck(haupt); if (!laedt && !sendet) { haelt = haupt; haupt.halten(); } return;
      }
      if (pult.inert || laedt) return;
      if (e.key === 'Escape') { if (da('Rückzug')) druck(da('Rückzug')); else if (von || nach) { von = nach = null; malen(); } }
      else if (/^[123]$/.test(e.key)) druck(da('w' + e.key) ?? da(e.key + ' Würfel'));
      else if (e.key === '+' || e.key === '-') druck(da(e.key === '+' ? 'plus' : 'minus'));
      else if (e.key === 'a' || e.key === 'A') druck(da('alle')); else if (e.key === 's' || e.key === 'S') druck(da('Schnell')); else if (e.key === 'k' || e.key === 'K') druck(da('karten')); else if (e.key === 'm' || e.key === 'M') menue();
      else { const r = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; if (r && brett.schieben) { e.preventDefault(); brett.schieben(...r); } }
    }
    const tasteHoch = e => { if ((e.key === ' ' || e.key === 'Enter') && haelt) { e.preventDefault(); const b = haelt; haelt = null; b.werfen(); } }, tasteWeg = () => { if (haelt) { const b = haelt; haelt = null; b.werfen(); } };
    addEventListener('keydown', taste); addEventListener('keyup', tasteHoch); addEventListener('blur', tasteWeg);
    if (brett3) brett3.info = (id, k) => { const st = schattenStand ?? P.stand; if (!st?.gebiete) return null; if (id) { const g = st.gebiete[id]; return [gn(id), g.sitz == null ? 'Noch frei' : `${name(g.sitz)}, ${truppen(g.truppen)}`]; }
      if (!k) return null; const c = K.get(k), alle = karte.gebiete.filter(g => g.kontinent === k); return [`${c.name}: +${c.bonus} pro Zug`, `Du hast ${alle.filter(g => st.gebiete[g.id].sitz === ich).length} von ${alle.length} Gebieten`]; };

    // ---------- Fenster ----------
    function dialog(titel, ...inhalt) {
      document.querySelectorAll('dialog').forEach(d => d.remove());
      const d = h('dialog', { 'aria-label': titel }), zu = () => { d.close(); d.remove(); };
      d.append(h('div', {}, h('h2', { tabindex: '-1', autofocus: true, style: 'outline:none' }, titel), ...inhalt, h('button', { onclick: zu }, 'Schließen')));
      d.addEventListener('click', x => { if (x.target === d) zu(); }); d.addEventListener('close', () => d.remove());
      document.body.append(d); d.showModal(); return zu;
    }
    const auftrag = m => auftragText(m, P.stand, karte);
    const auftragZeigen = () => dialog('Dein Auftrag', h('p', {}, auftrag(sp(ich).mission)));
    function verlaufZeigen() { dialog('Verlauf', verlauf.length ? h('ol', { class: 'verlauf' }, verlauf.slice(-80).reverse().map(v => h('li', {}, v.f != null && punkt(v.f), h('span', {}, v.text)))) : h('p', {}, 'Noch nichts passiert.')); }
    function spielerZeigen() {
      const st = P.stand; dialog('Wer hat was?', h('ul', { class: 'leute' }, st.spieler.map(p => { const g = Object.entries(st.gebiete).filter(([, x]) => x.sitz === p.sitz), kon = karte.kontinente.filter(k => karte.gebiete.every(q => q.kontinent !== k.id || st.gebiete[q.id].sitz === p.sitz));
        return h('li', {}, punkt(p.farbe), h('div', { class: 'wer' }, h('b', {}, p.name + (p.sitz === ich ? ' (du)' : '')), h('span', { class: 'leise' }, p.raus ? 'Ausgeschieden' : `${g.length} Gebiete, ${truppen(g.reduce((a, [, x]) => a + x.truppen, 0))}`), kon.length > 0 && h('span', { class: 'leise' }, kon.map(k => `${k.name} +${k.bonus}`).join(', '))),
          h('span', { class: 'kzahl', 'aria-label': `${p.karten.length} Karten` }, baustein(rueckseite()), h('b', {}, p.karten.length))); })));
    }
    function kartenZeigen() {
      const gewaehlt = new Set(), mich = sp(ich), e = P.erlaubt(), saetze = e.tauschen?.saetze ?? [], passt = () => gewaehlt.size === 3 && saetze.some(z => z.every(k => gewaehlt.has(k))) ? [...gewaehlt] : null; // Reihenfolge = angetippt
      const wert = satzWert(P.stand.getauschteSaetze), inSatz = new Set(saetze.flat()), extra = h('p', { class: 'leise', role: 'status' });
      const los = h('button', { class: 'haupt', disabled: true, onclick: async () => { const z = passt(); if (!z) return; zu(); await tun({ t: 'tauschen', karten: z }); } }, `Tauschen: +${wert} Truppen`);
      const karten = [...mich.karten].sort((a, b) => symbolVon(a).localeCompare(symbolVon(b))).map((id, i) => { const eigen = P.stand.gebiete[id]?.sitz === ich;
        return h('button', { class: 'karte' + (inSatz.has(id) ? ' tauschbar' : ''), 'aria-pressed': 'false', 'data-karte': id, style: `--i:${i};--sf:${symbolFarbe[symbolVon(id)]}`, onclick: () => { if (!saetze.length) return; if (gewaehlt.has(id)) gewaehlt.delete(id); else if (gewaehlt.size < 3) gewaehlt.add(id); zeichnen(); } }, h('span', { class: 'dreh' }, baustein(rueckseite()), baustein(vorderseite(id))), eigen && h('span', { class: 'plus', title: 'Dein Gebiet: 2 Truppen extra beim Tauschen' }, '+2')); });
      const zeichnen = () => { const ok = !!passt(); karten.forEach(b => { const an = gewaehlt.has(b.dataset.karte); b.setAttribute('aria-pressed', String(an)); b.classList.toggle('passt', an && ok); }); los.disabled = !ok; const eigen = [...gewaehlt].filter(k => P.stand.gebiete[k]?.sitz === ich);
        extra.textContent = !gewaehlt.size ? 'Leuchtende Karten passen in einen Satz.' : !ok ? (gewaehlt.size === 3 ? 'Das ist kein Satz. Drei gleiche oder drei verschiedene.' : 'Such dir drei Karten aus.') : eigen.length ? `Satz passt! 2 Truppen extra gehen nach ${gn(eigen[0])}.` + (eigen.length > 1 ? ' Anderes Gebiet? Tipp dessen Karte zuerst an.' : '') : 'Satz passt!'; };
      const zahl = z => mich.karten.filter(k => symbolVon(k) === z).length;
      // Symbol antippen: Was fehlt noch zum Satz und was bringt er gerade?
      const jok = zahl('joker'), info = h('div', { class: 'satzinfo', role: 'status', hidden: true }), sorten = ['a', 'b', 'c'];
      const reihe = (text, plaetze, da) => { let j = jok; const voll = plaetze.map((z, i) => da[i] ? 'da' : j-- > 0 ? 'joker' : ''), fehlt = voll.filter(v => !v).length;
        return h('div', { class: 'satzreihe' + (fehlt ? '' : ' voll') }, h('span', { class: 'plaetze', 'aria-hidden': 'true' }, plaetze.map((z, i) => h('i', { class: voll[i] || null, style: `--sf:${symbolFarbe[voll[i] === 'joker' ? 'joker' : z]}` }, baustein(symbolBild(voll[i] === 'joker' ? 'joker' : z))))),
          h('span', {}, h('b', {}, text), h('small', {}, fehlt ? `${fehlt === 1 ? 'Fehlt' : 'Fehlen'} noch ${fehlt}` : 'Komplett!')), h('strong', {}, `+${wert}`)); };
      const knoepfe = [...sorten, 'joker'].map(z => h('button', { style: `--sf:${symbolFarbe[z]}`, class: zahl(z) ? null : 'null', 'aria-expanded': 'false', 'aria-label': `${look.symbole[z].name}: ${zahl(z)}, Satz ansehen`, onclick: e => {
        const auf = e.currentTarget.getAttribute('aria-expanded') === 'true'; knoepfe.forEach(b => b.setAttribute('aria-expanded', 'false')); info.hidden = auf; hinweis.hidden = !auf; if (auf) return; e.currentTarget.setAttribute('aria-expanded', 'true');
        info.replaceChildren(...[z !== 'joker' && reihe('3 gleiche', [z, z, z], [1, 2, 3].map(i => zahl(z) >= i)), reihe('3 verschiedene', sorten, sorten.map(s => zahl(s) > 0)),
          h('p', {}, `Jeder Satz bringt gerade ${wert} Truppen, nach dem nächsten Tausch ${satzWert(P.stand.getauschteSaetze + 1)}. ${z === 'joker' ? 'Der' : 'Ein'} Joker ersetzt jedes Symbol. Zeigt eine Karte dein Gebiet, gibt es 2 extra.`)].filter(Boolean)); } }, baustein(symbolBild(z)), h('b', {}, zahl(z))));
      const hinweis = h('p', {}, !karten.length ? 'Noch keine Karten. Eroberst du in deinem Zug ein Gebiet, bekommst du danach eine.' : `Drei gleiche oder drei verschiedene sind ein Satz. Der nächste bringt ${wert} Truppen.`);
      const zu = dialog('Deine Karten',
        h('div', { class: 'zaehler' }, knoepfe), info, hinweis,
        karten.length > 0 && h('div', { class: 'karten' }, karten),
        saetze.length > 0 ? extra : karten.length > 0 && h('p', { class: 'leise' }, P.stand.wartetAuf === ich && P.stand.phase === 'verstaerken' ? 'Noch kein Satz dabei.' : 'Tauschen geht am Anfang deines Zugs.'),
        saetze.length > 0 && h('div', { class: 'taten' }, h('button', { onclick: () => { gewaehlt.clear(); saetze[0].forEach(k => gewaehlt.add(k)); zeichnen(); } }, 'Satz vorschlagen'), los),
        mich.mission && h('p', { class: 'auftrag' }, h('b', {}, 'Dein Auftrag: '), auftrag(mich.mission)));
      if (saetze.length) zeichnen();
    }
    function menue() {
      const st = P.stand, mich = sp(ich); let sicher = false;
      const auf = h('button', { onclick: () => { if (!sicher) { sicher = true; auf.textContent = 'Wirklich aufgeben?'; return; } zu(); tun({ t: 'aufgeben' }); } }, 'Aufgeben');
      const tempo = h('button', { onclick: () => { ctx.tempo = ctx.tempo === 2 ? 1 : 2; lager.set('wb_tempo', ctx.tempo); tempo.textContent = tt(); } }), tt = () => `Bot-Tempo: ${ctx.tempo === 2 ? 'schnell' : 'normal'}`; tempo.textContent = tt();
      const zu = dialog('Menü', h('p', { class: 'leise' }, ctx.solo ? 'Partie gegen Bots, wird auf diesem Gerät gespeichert.' : `Raum ${ctx.zugang.code}, ${st.runde ? `Runde ${st.runde}` : 'Aufbau'}`),
        h('div', { class: 'zeile' }, h('button', { onclick: verlaufZeigen }, 'Verlauf'), mich?.mission && h('button', { onclick: auftragZeigen }, 'Auftrag'),
          h('button', { onclick: () => dialog('So geht’s', h('div', { class: 'anleitung' }, anleitung.map(a => h('section', {}, h('h3', {}, a.titel), a.text.map(x => h('p', {}, x)))))) }, 'Anleitung'),
          h('button', { onclick: () => dialog('Kontinente', h('p', {}, 'Wer einen Kontinent ganz hält, bekommt zu Beginn jedes Zugs Truppen dazu.'), h('dl', { class: 'boni' }, karte.kontinente.map(k => { const alle = karte.gebiete.filter(g => g.kontinent === k.id), mein = alle.filter(g => st.gebiete?.[g.id]?.sitz === ich).length; return h('div', {}, h('i', { style: `background:${k.farbe}` }), h('dt', {}, k.name), h('dd', {}, `+${k.bonus}, du hast ${mein} von ${alle.length}`)); }))) }, 'Kontinente'), tempo),
        h('div', { class: 'feld' }, h('span', {}, 'Look'), lookWahl()),
        brett3 && h('div', { class: 'feld' }, h('span', {}, 'Kampf zeigen als'), auswahl('Kampf', [['figuren', 'Figuren'], ['wuerfel', 'Würfel']], () => kampfArt, k => { kampfArt = k; lager.set('wb_kampf', k); arena.art = k; })),
        h('div', { class: 'zeile' }, h('button', { onclick: () => raus(ctx.solo ? '' : 'Dein Platz bleibt frei. Solange du weg bist, spielt ein Bot für dich.') }, 'Zur Startseite'), mich && !mich.raus && st.phase !== 'ende' && auf));
    }
    function endeZeigen() {
      const st = P.stand; if (st.phase !== 'ende' || !wurzelEl.isConnected) return;
      dialog(st.sieger.includes(ich) ? 'Du hast gewonnen!' : `${st.sieger.map(name).join(' und ')} gewinnt`,
        h('p', {}, `Nach ${st.runde} ${st.runde === 1 ? 'Runde' : 'Runden'} ist die Sache entschieden.`),
        h('ul', { class: 'leute' }, st.spieler.map(p => h('li', {}, punkt(p.farbe), h('div', { style: 'flex:1' }, h('b', { style: 'display:block' }, p.name), h('span', { class: 'leise' }, p.mission ? auftrag(p.mission) : `${Object.values(st.gebiete).filter(g => g.sitz === p.sitz).length} Gebiete`))))),
        h('button', { class: 'haupt', onclick: () => raus('', true) }, 'Neue Partie'));
    }

    // ---------- Ereignisse: Würfel, Blitz, Verlauf ----------
    /** Kämpfe der anderen: kurze Zeile mit kleinen Würfeln statt eigenem Fenster */
    function wurfMelden(x, a, d) {
      const w = (l, art) => l.map(n => baustein(look.wuerfelBild(n, art))), wa = schattenStand?.gebiete[x.von]?.sitz, wd = schattenStand?.gebiete[x.nach]?.sitz;
      melden(`${name(wa)} gegen ${name(wd)}`, 3200, wa === 'neutral' || wa == null ? null : farbe(wa), h('span', { class: 'mini' }, w(a, 'angriff'), h('i', {}, ':'), w(d, 'abwehr')));
    }
    /** Mitgezählter Stand: Der Server schickt mehrere Schritte auf einmal, die Arena braucht aber die Zahlen vor jedem Wurf */
    function mitzaehlen(x) {
      const g = schattenStand?.gebiete; if (!g) return;
      if (x.t === 'gesetzt' && g[x.gebiet]) { g[x.gebiet].truppen += x.anzahl; if (g[x.gebiet].sitz == null) g[x.gebiet].sitz = x.sitz; }
      if (x.t === 'wurf') { g[x.von].truppen -= x.verlustAngriff; g[x.nach].truppen -= x.verlustAbwehr; }
      if (x.t === 'erobert') { g[x.gebiet].sitz = x.sitz; g[x.gebiet].truppen = 0; }
      if (x.t === 'bewegt') { g[x.von].truppen -= x.anzahl; g[x.nach].truppen += x.anzahl; }
    }
    /** Ereignisse nacheinander zeigen. Nur eigene Kämpfe halten die Reihe auf. */
    async function pumpen() {
      if (pumpt) return; pumpt = true;
      while (schlange.length && !tot) { const y = schlange.shift(); let p; try { p = y.tu ? y.tu() : y.stand ? void (schattenStand = structuredClone(y.stand)) : ereignis(y.x, y.live); if (p) { pult.inert = true; await p; } } catch (e) { console.error(e); } }
      pumpt = false; pult.inert = false; malen();
    }
    function ereignis(x, live) {
      const wer = i => name(i), du = i => i === ich; let text = '', p = null, f = x.sitz != null ? sp(x.sitz)?.farbe : null; const zuvor = x.t === 'bewegt' && schattenStand?.gebiete[x.von];
      switch (x.t) {
        case 'startwurf': text = 'Startwurf: ' + x.wuerfe.map(w => `${wer(w.sitz)} ${w.auge}`).join(', '); if (live) melden(text, 4000); break;
        case 'zugBeginn': text = `${wer(x.sitz)}: Zug beginnt mit ${truppen(x.truppen)}`; if (live && du(x.sitz)) melden(`Du bist dran, ${truppen(x.truppen)}`, 3200, f); break;
        case 'gesetzt': text = P.stand.phase?.startsWith('aufbau') ? '' : `${wer(x.sitz)}: ${truppen(x.anzahl)} nach ${gn(x.gebiet)}`; if (live) { brett.blitz(x.gebiet); if (text && !du(x.sitz)) melden(text, 2600, f); } break;
        case 'getauscht': text = `${wer(x.sitz)}: Kartensatz für ${truppen(x.truppen)}`; if (live) melden(text, 3200, f); break;
        case 'wurf': text = `${gn(x.von)} gegen ${gn(x.nach)}: ${x.angriff.join(' ')} zu ${x.abwehr.join(' ')}`; f = sp(schattenStand?.gebiete[x.von]?.sitz)?.farbe;
          if (live && schattenStand) { const a = [...x.angriff].sort((q, r) => r - q), d = [...x.abwehr].sort((q, r) => r - q), offen = schlange.filter(y => y.x?.t === 'wurf').length;
            if (!arena || !beteiligt(x.von, x.nach)) wurfMelden(x, a, d);
            else if (offen < 5) { arena.auf(partei(x.von), partei(x.nach)); meldung.hidden = true; const schnell = offen > 0 || arena.schnell; arena.schnell = offen > 0; p = arena.wurf({ a, d }, schnell).then(() => warte(schnell ? 250 : 900)); } } break;
        case 'erobert': text = `${wer(x.sitz)}: ${gn(x.gebiet)} erobert`; if (live) { brett.blitz(x.gebiet); melden(x.vorher === ich ? `${gn(x.gebiet)} ist weg, ${wer(x.sitz)} hat es erobert.` : text, 3200, f); } break;
        case 'bewegt': text = `${wer(x.sitz)}: ${truppen(x.anzahl)} von ${gn(x.von)} nach ${gn(x.nach)}`; if (live && zuvor && !arena?.offen) brett.reise?.(x.von, x.nach, farbe(x.sitz), zuvor.truppen)?.then(() => brett.blitz(x.nach)); break;
        case 'karteGezogen': text = `${wer(x.sitz)}: eine Karte gezogen`; if (live && du(x.sitz)) melden(`Neue Karte: ${G.get(x.karte)?.name ?? 'Joker'}`); break; // fremde Karten bleiben geheim
        case 'ausgeschieden': text = x.durch == null ? `${wer(x.sitz)}: aufgegeben` : du(x.sitz) ? `${wer(x.durch)} hat dich ausgeschaltet` : `${wer(x.sitz)} ist ausgeschaltet`; if (live) melden(text, 4000); break;
        case 'sieg': text = `Sieg: ${x.sitze.map(wer).join(' und ')}`; break;
      }
      mitzaehlen(x); if (text) { verlauf.push({ text, f }); if (verlauf.length > 300) verlauf.splice(0, 100); }
      return p;
    }
    return {
      art: 'spiel', wurzel: wurzelEl, da: () => brett.start(),
      neu(x) {
        if (x.fehler && x.eintrag?.aktion.t === 'start' && x.eintrag.aktion.regelVersion !== regeln.version) fremd = true;
        const live = ctx.geladen && gemalt && !document.hidden;
        for (const y of x.ereignisse) schlange.push({ x: y, live });
        // Eigenes Protokoll: Stand passt genau zu den Ereignissen. Vom Server kommt er als Paket, da zählt erst der Schluss.
        if (x.stand?.gebiete && (x.eintrag || !x.ereignisse.length)) schlange.push({ stand: x.stand });
        pumpen(); malen();
      },
      willkommen: () => melden('Willkommen zurück, du spielst wieder selbst.', 5000),
      netzweg(w) { if (w !== offline) { offline = w; malen(); } },
      beschaeftigt: () => pumpt && !document.hidden,
      stopp() { tot = true; haelt = null; removeEventListener('keydown', taste); removeEventListener('keyup', tasteHoch); removeEventListener('blur', tasteWeg); schlange.length = 0; cancelAnimationFrame(bild); clearTimeout(meldUhr); pultBeob.disconnect(); brett.stopp(); document.querySelectorAll('dialog').forEach(d => d.remove()); }
    };
  }

  // ---------- Brett: zeichnen, tippen, schieben, zoomen ----------
  function kartenBrett(tipp) {
    const [X, Y, B, H] = karte.viewBox, svg = s('svg', { id: 'brett', role: 'group', 'aria-label': 'Spielkarte' });
    const flaechen = new Map(), marken = new Map(), namen = new Map(), eEbene = s('g'), auswahl = s('g'), blitze = s('g'), nEbene = s('g', { 'aria-hidden': 'true' }), mEbene = s('g', { 'aria-hidden': 'true' }), fokus = s('g'), unten = s('g', { 'aria-hidden': 'true' }), oben = s('g', { 'aria-hidden': 'true' });
    unten.innerHTML = look.schmuckUnten(karte); oben.innerHTML = look.schmuckOben(); // feste Bausteine, keine Eingaben
    const umriss = (id, klasse) => s('path', { class: klasse, d: G.get(id).pfad });
    for (const g of karte.gebiete) {
      const p = s('path', { class: 'gebiet', d: g.pfad, 'data-id': g.id, 'data-kontinent': g.kontinent, role: 'button' });
      p.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); tipp(g.id); } });
      p.addEventListener('focus', () => { if (p.matches(':focus-visible')) { fokus.replaceChildren(umriss(g.id, 'rahmen fokus')); zeigen([g.id]); } }); p.addEventListener('blur', () => fokus.replaceChildren());
      const m = s('g', { class: 'marke' }), n = s('text', { class: 'wb-gname' }, g.name);
      flaechen.set(g.id, p); marken.set(g.id, m); namen.set(g.id, n); eEbene.append(p); mEbene.append(m); nEbene.append(n);
    }
    svg.append(unten, eEbene, oben, blitze, auswahl, fokus, nEbene, mEbene);
    let v = { x: X, y: Y, b: B }, ganz = B, breite = 1, hoehe = 1, letzteU = 0, mitte = null;
    const beob = new ResizeObserver(() => { const r = svg.getBoundingClientRect(); if (!r.width || !r.height) return; const war = v.b / ganz, mx = v.x + v.b / 2, my = v.y + v.b * hoehe / breite / 2, erst = breite === 1; breite = r.width; hoehe = r.height; ganz = Math.max(B, H * breite / hoehe); if (erst) { v.b = Math.min(ganz, H * breite / hoehe); const [mx, my] = mitte ?? [X + B / 2, Y + H / 2]; v.x = mx - v.b / 2; v.y = my - v.b * hoehe / breite / 2; } else { v.b = ganz * war; v.x = mx - v.b / 2; v.y = my - v.b * hoehe / breite / 2; } stellen(); });
    function stellen() {
      v.b = Math.max(ganz / 7, Math.min(ganz, v.b)); const h2 = v.b * hoehe / breite;
      const klemm = (p, g, a, l) => g >= l ? a + l / 2 - g / 2 : Math.max(a, Math.min(a + l - g, p));
      v.x = klemm(v.x, v.b, X, B); v.y = klemm(v.y, h2, Y, H);
      svg.setAttribute('viewBox', `${v.x} ${v.y} ${v.b} ${h2}`);
      const u = v.b / breite; // Karteneinheiten je Bildpunkt
      if (u !== letzteU) {
        letzteU = u; const f = Math.max(.62, Math.min(1.35, .95 * u)), nf = Math.min(1, 1.2 * u);
        for (const g of karte.gebiete) { const [x, y] = g.anker; marken.get(g.id).setAttribute('transform', `translate(${x} ${y}) scale(${f})`); namen.get(g.id).setAttribute('transform', `translate(${x} ${y + 17 * f + 11 * nf}) scale(${nf})`); }
        nEbene.style.display = 1 / u >= .95 ? '' : 'none';
      }
    }
    /** Schiebt die Karte nur, wenn eins der Gebiete nicht zu sehen ist */
    function zeigen(ids) {
      const a = ids.map(i => G.get(i)?.anker).filter(Boolean), h2 = v.b * hoehe / breite, r = v.b * .06;
      if (!a.length || a.every(([x, y]) => x > v.x + r && x < v.x + v.b - r && y > v.y + r && y < v.y + h2 - r)) return;
      v.x = a.reduce((q, p) => q + p[0], 0) / a.length - v.b / 2; v.y = a.reduce((q, p) => q + p[1], 0) / a.length - h2 / 2; stellen();
    }
    const ort = (cx, cy) => { const r = svg.getBoundingClientRect(), u = v.b / breite; return [v.x + (cx - r.left) * u, v.y + (cy - r.top) * u]; };
    function zoom(f, cx, cy) { const r = svg.getBoundingClientRect(); cx ??= r.left + r.width / 2; cy ??= r.top + r.height / 2; const [px, py] = ort(cx, cy); v.b = Math.max(ganz / 7, Math.min(ganz, v.b / f)); const [qx, qy] = ort(cx, cy); v.x += px - qx; v.y += py - qy; stellen(); }
    // Kleine Gebiete am Handy: zählt der nächste spielbare Mittelpunkt im Umkreis eines Fingers
    let kann = () => false;
    function treffer(cx, cy, finger) {
      const direkt = document.elementFromPoint(cx, cy)?.closest?.('.gebiet')?.dataset.id; if (direkt && kann(direkt)) return direkt;
      const [x, y] = ort(cx, cy), u = v.b / breite; let best = null, d = (finger ? 26 : 12) * u;
      for (const g of karte.gebiete) if (kann(g.id)) { const e = Math.hypot(g.anker[0] - x, g.anker[1] - y); if (e < d) { d = e; best = g.id; } }
      return best ?? direkt ?? null;
    }
    const zeiger = new Map(); let bewegt = false, start = null;
    const runter = e => { if (e.button > 0) return; svg.setPointerCapture(e.pointerId); zeiger.set(e.pointerId, [e.clientX, e.clientY]); if (zeiger.size === 1) { bewegt = false; start = [e.clientX, e.clientY]; } else bewegt = true; };
    const zug = e => {
      const alt = zeiger.get(e.pointerId); if (!alt) return; const neu = [e.clientX, e.clientY];
      if (zeiger.size === 1) {
        if (!bewegt && Math.hypot(neu[0] - start[0], neu[1] - start[1]) < 8) return;
        if (!bewegt) { bewegt = true; svg.classList.add('zieht'); }
        const u = v.b / breite; v.x -= (neu[0] - alt[0]) * u; v.y -= (neu[1] - alt[1]) * u; zeiger.set(e.pointerId, neu); stellen();
      } else {
        const [a, b] = [...zeiger.entries()].filter(([i]) => i !== e.pointerId).slice(0, 1).map(([, p]) => [p, alt])[0], dA = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, dN = Math.hypot(a[0] - neu[0], a[1] - neu[1]) || 1;
        const u = v.b / breite; v.x -= (neu[0] - alt[0]) / 2 * u; v.y -= (neu[1] - alt[1]) / 2 * u;
        zeiger.set(e.pointerId, neu); zoom(dN / dA, (a[0] + neu[0]) / 2, (a[1] + neu[1]) / 2);
      }
    };
    const hoch = e => { if (!zeiger.delete(e.pointerId)) return; if (zeiger.size) return; svg.classList.remove('zieht'); if (e.type === 'pointerup' && !bewegt) tipp(treffer(e.clientX, e.clientY, e.pointerType !== 'mouse')); };
    svg.addEventListener('pointerdown', runter); svg.addEventListener('pointermove', zug); svg.addEventListener('pointerup', hoch); svg.addEventListener('pointercancel', hoch);
    svg.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(-Math.max(-60, Math.min(60, e.deltaY)) * .004), e.clientX, e.clientY); }, { passive: false });
    return {
      svg, zoom, zeigen, start: () => beob.observe(svg), stopp: () => beob.disconnect(),
      blitz(id) { const p = s('path', { class: 'blitz', d: G.get(id).pfad }); blitze.append(p); setTimeout(() => p.remove(), 700); },
      malen({ st, ich, farbe, name, kann: k, von, nach, ziele, waehlt }) {
        kann = k;
        if (!mitte) { const m = karte.gebiete.filter(g => st.gebiete[g.id].sitz === ich); if (m.length) mitte = [0, 1].map(i => m.reduce((q, g) => q + g.anker[i], 0) / m.length); }
        for (const g of karte.gebiete) {
          const f = flaechen.get(g.id), m = marken.get(g.id), x = st.gebiete[g.id], fa = farbe(x.sitz), ok = k(g.id);
          f.dataset.farbe = m.dataset.farbe = fa; f.classList.toggle('kann', ok); f.classList.toggle('quelle', g.id === von); f.classList.toggle('ziel', ziele.has(g.id));
          f.classList.toggle('matt', waehlt && !ok && g.id !== von);
          f.setAttribute('aria-label', `${g.name}, ${x.sitz == null ? 'frei' : name(x.sitz)}, ${truppen(x.truppen)}`); if (ok) f.setAttribute('tabindex', '0'); else f.removeAttribute('tabindex');
          const was = fa + '/' + x.truppen; if (m.dataset.was !== was) { m.dataset.was = was; m.innerHTML = x.truppen ? look.markeInnen(fa, x.truppen) : ''; }
        }
        const a = G.get(von), b = G.get(nach), rand = a && b && karte.seewege.some(w => w.pfade.length > 1 && [w.von, w.nach].includes(von) && [w.von, w.nach].includes(nach));
        const kopie = (id, art) => umriss(id, `gebiet nurrand ${art}`); // liegt über den Nachbarn, damit der Rahmen ganz zu sehen ist
        auswahl.replaceChildren(...[...ziele].filter(id => id !== nach).map(id => kopie(id, 'ziel')), ...(a ? [kopie(von, 'quelle')] : []), ...(b ? [kopie(nach, 'quelle')] : []),
          ...(a && b && !rand ? [s('line', { class: 'pfeil', x1: a.anker[0], y1: a.anker[1], x2: b.anker[0], y2: b.anker[1] })] : []));
      }
    };
  }
  startSeite();
}
