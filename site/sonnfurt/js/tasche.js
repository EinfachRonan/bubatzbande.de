// Inventar, Werte und Skills. Ändert nichts selbst: jede Aktion geht an den Raum (sim.js), danach wird neu gezeichnet.
import { SLOTS, SELTEN, WERTE, FORMEN, EFFEKTE, SKILLS, MAXRANG, PLATZ, nameVon, machtVon, preisVon, punkteFrei } from './gegenstaende.js';
import { ATLAS } from './symbole.js';

const svg = i => `<svg viewBox="0 0 48 48" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">${i}</svg>`;
export const SKILLBILD = {
  wirbel: svg('<path d="M40 24a16 16 0 1 1-7-13"/><path d="M31 24a7 7 0 1 1-4-6.3"/><path d="M34 3v9h-9"/>'),
  stoss: svg('<path d="M20 8q8 5 16 4 1 19-15 29Q8 31 9 14q6 0 11-6Z" fill="#fff" stroke="none"/><path d="M40 16l5 8-5 8M4 18h2M3 25h3M5 32h3"/>'),
  sprung: svg('<path d="M24 4v24M14 19l10 11 10-11"/><path d="M6 38l8-4M42 38l-8-4M24 44v-5"/>'),
  wurf: svg('<circle cx="29" cy="20" r="12" fill="#fff" stroke="none"/><circle cx="29" cy="20" r="4.5" fill="#6b4a30" stroke="none"/><path d="M4 42q10-2 14-9M4 33q6-1 9-6"/>'),
  ruf: svg('<path d="M8 30V18l20-10v32L8 30Z" fill="#fff"/><path d="M35 17q4 7 0 14M41 12q7 12 0 24"/>'),
  wall: svg('<circle cx="24" cy="24" r="9" fill="#fff"/><path d="M24 4v5M24 39v5M4 24h5M39 24h5M10 10l3.500 3.500M34.500 34.500L38 38M38 10l-3.500 3.500M13.500 34.500L10 38"/>'),
};
export const symbol = f => { const i = ATLAS.namen.indexOf(f), x = i % ATLAS.spalten, y = Math.floor(i / ATLAS.spalten); return `<i class="sym" style="background-position:${x / (ATLAS.spalten - 1) * 100}% ${y / (ATLAS.zeilen - 1) * 100}%"></i>`; };
const LINKS = ['helm', 'amulett', 'ruestung', 'handschuhe', 'hose'], RECHTS = ['waffe', 'schild', 'ring', 'schuhe'];
const zahl = v => String(v).replace('.', ',');

export function baueTasche(m) {
  const { $ } = m, T = { offen: false }; let blatt = 'inventar', wahl = null, sicher = false;   // wahl: { i } in der Tasche oder { slot } am Körper
  const knopf = (text, tu, art = 'wahl') => { const b = document.createElement('button'); b.className = art; b.textContent = text; b.addEventListener('click', tu); return b; };
  const el = (tag, k, html = '') => { const e = document.createElement(tag); if (k) e.className = k; e.innerHTML = html; return e; };
  const kachel = (g, leer) => { const b = el('button', 'kachel' + (g ? ' q' + g.q : ' leer'), g ? symbol(g.f) + `<b>${g.s}</b>` : leer ? symbol(leer) : ''); return b; };
  const besser = g => machtVon(g) > machtVon(m.stand().an[FORMEN[g.f].slot]); T.besser = besser;
  const fertig = () => { m.sichern(); m.geaendert(); zeichne(); };

  function puppe() {
    const s = m.stand(); for (const [id, l] of [['p-links', LINKS], ['p-rechts', RECHTS]]) $(id).replaceChildren(...l.map(slot => { const g = s.an[slot], b = kachel(g, slot); b.append(el('span', '', SLOTS[slot])); b.setAttribute('aria-label', SLOTS[slot] + (g ? ': ' + nameVon(g) : ', leer')); b.classList.toggle('an', wahl?.slot === slot); b.addEventListener('click', () => { m.ton('klick'); wahl = g ? { slot } : null; blatt = 'inventar'; sicher = false; zeichne(); }); return b; }));
  }
  function inventar(z) {
    const s = m.stand(), R = m.raum(), roll = el('div', 'rollt gitter');
    for (let i = 0; i < PLATZ; i++) { const g = s.tasche[i], b = kachel(g); if (g) { if (g.neu) b.classList.add('neu'); if (besser(g)) b.append(el('em', '', '▲')); b.classList.toggle('an', wahl?.i === i); b.setAttribute('aria-label', nameVon(g) + ', Stufe ' + g.s); b.addEventListener('click', () => { m.ton('klick'); delete g.neu; wahl = { i }; sicher = false; zeichne(); }); } else b.disabled = true; roll.append(b); }
    const fuss = el('div', 'fuss'), g = wahl && (wahl.slot ? s.an[wahl.slot] : s.tasche[wahl.i]);
    if (!g) {
      fuss.append(el('p', 'hinweis', s.tasche.length ? 'Tippe ein Teil an. Der grüne Pfeil heißt: besser als das, was du trägst.' : 'Noch leer. Gegner und Truhen lassen Ausrüstung fallen.'));
      const schlecht = s.tasche.filter(g => !besser(g) && g.q === 0); if (schlecht.length) { const gold = schlecht.reduce((a, g) => a + preisVon(g), 0); fuss.append(knopf(sicher ? `Wirklich? ${schlecht.length} Teile, ${gold} Gold` : 'Schwächere verkaufen', () => { if (!sicher) { sicher = true; zeichne(); return; } sicher = false; for (let i = s.tasche.length - 1; i >= 0; i--) if (schlecht.includes(s.tasche[i])) R.verkaufe('ich', i); m.ton('muenze'); fertig(); }, 'leise')); }
    } else {
      const F = FORMEN[g.f], alt = wahl.slot ? null : s.an[F.slot], q = SELTEN[g.q], d = machtVon(g) - machtVon(alt), info = el('div', 'info', `<h3 style="color:${q.farbe}"></h3><small>${q.name}, ${SLOTS[F.slot]}, Stufe ${g.s}</small>`); info.firstChild.textContent = nameVon(g);
      const w = el('div', 'wert'); for (const k of new Set([...Object.keys(g.w), ...Object.keys(alt?.w || {})])) { const a = g.w[k] || 0, b = alt?.w[k] || 0, u = Math.round((a - b) * 10) / 10; w.append(el('span', '', `${WERTE[k].name} +${zahl(a)}${WERTE[k].e.trim() ? ' %' : ''}${alt && u ? ` <i class="${u > 0 ? 'plus' : 'minus'}">${u > 0 ? '▲' : '▼'}${zahl(Math.abs(u))}</i>` : ''}`)); }
      info.append(w); if (F.effekt) info.append(el('p', 'effekt', EFFEKTE[F.effekt])); if (alt) info.append(el('small', '', `Statt ${nameVon(alt)}: <i class="${d >= 0 ? 'plus' : 'minus'}">${d >= 0 ? 'insgesamt besser' : 'insgesamt schwächer'}</i>`)); const k = el('div', 'tun');
      if (wahl.slot) k.append(knopf('Ablegen', () => { if (R.ablegen('ich', wahl.slot)) { m.ton('klick'); wahl = null; fertig(); } else m.meldung('Tasche ist voll'); }, 'leise'));
      else {
        k.append(knopf('Anlegen', () => { R.anlegen('ich', wahl.i); m.ton('block'); wahl = { slot: F.slot }; fertig(); }));
        k.append(knopf(sicher ? 'Wirklich?' : `Verkaufen, ${preisVon(g)} Gold`, () => { if (g.q > 0 && !sicher) { sicher = true; zeichne(); return; } R.verkaufe('ich', wahl.i); m.ton('muenze'); wahl = null; sicher = false; fertig(); }, 'leise'));
      } fuss.append(info, k);
    }
    z.append(roll, fuss);
  }
  function skills(z) {
    const s = m.stand(), R = m.raum(), frei = punkteFrei(s), kopf = el('div', 'skillkopf', `<b>${frei} ${frei === 1 ? 'Skillpunkt' : 'Skillpunkte'}</b>`); if (Object.values(s.raenge).some(r => r > 1)) kopf.append(knopf('Punkte zurücksetzen', () => { R.verlerne('ich'); m.ton('klick'); fertig(); }, 'leise')); z.append(kopf);
    const roll = el('div', 'rollt liste'); for (const [k, S] of Object.entries(SKILLS)) {
      const r = s.raenge[k] || 0, e = el('div', 'skillzeile' + (r ? '' : ' zu'), `<div class="rund">${SKILLBILD[k]}</div><div class="info"><h3>${S.name}</h3><small>${r ? `Rang ${r} von ${MAXRANG}, alle ${Math.round(S.abkling * (1 - m.ich().w.abkling / 100))} Sekunden` : `Ab Stufe ${S.ab}`}</small><p>${S.text}</p><p class="${r >= 3 ? 'effekt' : 'spaeter'}">Ab Rang 3: ${S.drei}</p></div>`), t = el('div', 'tun');
      if (r) {
        if (r < MAXRANG) { const b = knopf(`Rang ${r + 1}`, () => { if (R.steigere('ich', k)) { m.ton('voll'); fertig(); } }); b.disabled = frei < 1; t.append(b); }
        const p = el('div', 'plaetze'); p.setAttribute('role', 'group'); p.setAttribute('aria-label', 'Auf Knopf legen'); s.plaetze.forEach((q, i) => { const b = knopf(String(i + 1), () => { R.belege('ich', i, k); m.ton('klick'); fertig(); }, 'platz' + (q === k ? ' an' : '')); b.setAttribute('aria-label', `Auf Skill-Knopf ${i + 1} legen`); p.append(b); }); t.append(p);
      } e.append(t); roll.append(e);
    } z.append(roll);
  }
  function werte(z) {
    const p = m.ich(), s = m.stand(), pr = v => zahl(Math.round(v * 10) / 10) + ' %', l = el('dl', 'rollt werte');
    for (const [a, b] of [['Stufe', s.stufe], ['Erfahrung', `${s.ep} von ${m.epBis(s.stufe)}`], ['Leben', p.maxLeben], ['Ausdauer', Math.round(p.maxAusdauer)], ['Schaden', '+' + pr((p.staerke - 1) * 100)], ['Schutz', pr(p.w.schutz)], ['Krit-Chance', pr(10 + p.w.krit)], ['Skills schneller', pr(p.w.abkling)], ['Lauftempo', '+' + pr(p.w.tempo)], ['Trankheilung', '+' + pr(p.w.trank)], ['Tränke', p.maxTraenke], ['Besiegte Gegner', s.siege]]) l.append(el('dt', '', a), el('dd', '', String(b)));
    z.append(l); for (const e of p.eff) z.append(el('p', 'effekt', EFFEKTE[e]));
  }
  function zeichne() {
    if (!T.offen) return; const alt = $('t-blatt').querySelector('.rollt')?.scrollTop || 0; puppe(); const z = $('t-blatt'); z.replaceChildren(); z.className = blatt; ({ inventar, skills, werte })[blatt](z); const r = z.querySelector('.rollt'); if (r && T.war === blatt) r.scrollTop = alt; T.war = blatt;
    for (const b of $('t-reiter').children) b.setAttribute('aria-selected', String(b.dataset.b === blatt)); $('t-gold').textContent = m.stand().gold; $('t-punkte').hidden = punkteFrei(m.stand()) < 1;
  }
  T.zeichne = zeichne; T.blatt = () => blatt; T.zeig = b => { blatt = b; wahl = null; sicher = false; m.ton('klick'); zeichne(); }; T.fundAnlegen = () => $('funde').querySelector('.wahl')?.click();
  T.auf = b => { if (T.offen) return; if (b) blatt = b; wahl = null; sicher = false; T.offen = true; T.war = ''; m.schliess(); $('tasche').hidden = false; document.body.classList.add('taschezu'); m.ton('klick'); zeichne(); };
  T.zu = () => { if (!T.offen) return; T.offen = false; for (const g of m.stand().tasche) delete g.neu; $('tasche').hidden = true; document.body.classList.remove('taschezu'); m.schliess(); m.sichern(); m.ton('klick'); };
  for (const b of $('t-reiter').children) b.addEventListener('click', () => { blatt = b.dataset.b; wahl = null; sicher = false; m.ton('klick'); zeichne(); }); $('t-zu').addEventListener('click', T.zu);
  // Fund-Anzeige: Tipp auf "Anlegen" zieht das Teil sofort an
  T.fund = (g, gold) => {
    const auf = !T.offen && m.stand().tasche.includes(g) && besser(g), e = el('div', 'fund q' + g.q, symbol(g.f) + '<div><b></b><small></small></div>'); e.querySelector('b').textContent = nameVon(g); e.querySelector('small').textContent = gold ? `Tasche voll, etwas verkauft: +${gold} Gold` : auf ? 'Besser als deins' : SLOTS[FORMEN[g.f].slot];
    if (auf) { const b = knopf('Anlegen', () => { const i = m.stand().tasche.indexOf(g); if (i >= 0 && m.raum().anlegen('ich', i)) { m.ton('block'); m.sichern(); m.geaendert(); } e.remove(); }); b.append(el('kbd', '', 'E')); e.append(b); }
    $('funde').append(e); while ($('funde').children.length > 1) $('funde').firstChild.remove(); setTimeout(() => e.remove(), auf ? 6500 : 3200);
  };
  return T;
}
