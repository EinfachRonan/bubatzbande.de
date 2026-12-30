// Inventar, Werte und Skills. Ändert nichts selbst: jede Aktion geht an den Raum (sim.js), danach wird neu gezeichnet.
import { SLOTS, SELTEN, WERTE, FORMEN, EFFEKTE, SKILLS, PASSIV, BAUM, PLATZ, nameVon, machtVon, preisVon, punkteFrei, rangVon, rangMax, knotenName, sperre } from './gegenstaende.js';
import { EMBLEME } from './embleme.js';
import { ATLAS } from './symbole.js';
import { GESCHICHTE } from './item_geschichten.js';

// Metall-Emblem eines Skills oder passiven Knotens, an = vergoldet und glühend
export const emblem = (k, an = true) => `<i class="emblem" style="background-position:${EMBLEME.indexOf(k) / (EMBLEME.length - 1) * 100}% ${an ? 100 : 0}%"></i>`;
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
    const s = m.stand(); for (const [id, l] of [['p-links', LINKS], ['p-rechts', RECHTS]]) $(id).replaceChildren(...l.map(slot => { const g = s.an[slot], b = kachel(g, slot); b.append(el('span', '', SLOTS[slot])); b.setAttribute('aria-label', SLOTS[slot] + (g ? ': ' + nameVon(g) : ', leer')); b.addEventListener('click', () => { m.ton('klick'); if (!g) return; wahl = { slot }; blatt = 'inventar'; sicher = false; zeichne(); }); return b; }));
  }
  function inventar(z) {
    const s = m.stand(), R = m.raum(), roll = el('div', 'rollt gitter');
    for (let i = 0; i < PLATZ; i++) { const g = s.tasche[i], b = kachel(g); if (g) { if (g.neu) b.classList.add('neu'); if (besser(g)) b.append(el('em', '', '▲')); b.setAttribute('aria-label', nameVon(g) + ', Stufe ' + g.s); b.addEventListener('click', () => { m.ton('klick'); delete g.neu; wahl = { i }; sicher = false; zeichne(); }); } else b.disabled = true; roll.append(b); }
    const fuss = el('div', 'fuss'); fuss.append(el('p', 'hinweis', s.tasche.length ? 'Tippe ein Teil an, um es dir anzuschauen. Grüner Pfeil: besser als deins.' : 'Noch leer. Gegner und Truhen lassen Ausrüstung fallen.'));
    const schlecht = s.tasche.filter(g => !besser(g) && g.q === 0); if (schlecht.length) { const gold = schlecht.reduce((a, g) => a + preisVon(g), 0); fuss.append(knopf(sicher ? `Wirklich? ${schlecht.length} Teile, ${gold} Gold` : 'Schwächere verkaufen', () => { if (!sicher) { sicher = true; zeichne(); return; } sicher = false; for (let i = s.tasche.length - 1; i >= 0; i--) if (schlecht.includes(s.tasche[i])) R.verkaufe('ich', i); m.ton('muenze'); fertig(); }, 'leise')); }
    z.append(roll, fuss);
  }
  // Ein Teil im Detail: links dreht sich das 3D-Modell (vorschau.js), rechts das Pergament mit Geschichte und Werten
  const gewaehlt = () => wahl && (wahl.slot ? m.stand().an[wahl.slot] : m.stand().tasche[wahl.i]);
  function zettel(g) {
    const s = m.stand(), R = m.raum(), F = FORMEN[g.f], alt = wahl.slot ? null : s.an[F.slot], q = SELTEN[g.q], d = machtVon(g) - machtVon(alt), z = $('zettel'), roll = el('div', 'rollt brief', '<h2></h2><small></small><p class="sage"></p>'); z.className = 'q' + g.q;
    roll.children[0].textContent = nameVon(g); roll.children[1].textContent = `${q.name}, ${SLOTS[F.slot]}, Stufe ${g.s}`; roll.children[2].textContent = GESCHICHTE[g.f] || '';
    const w = el('dl', 'wert'); for (const k of new Set([...Object.keys(g.w), ...Object.keys(alt?.w || {})])) { const a = g.w[k] || 0, b = alt?.w[k] || 0, u = Math.round((a - b) * 10) / 10, e = WERTE[k].e.trim() ? ' %' : ''; w.append(el('dt', '', WERTE[k].name), el('dd', '', `+${zahl(a)}${e}${alt && u ? ` <i class="${u > 0 ? 'plus' : 'minus'}">${u > 0 ? '▲' : '▼'} ${zahl(Math.abs(u))}</i>` : ''}`)); }
    roll.append(w); if (F.effekt) roll.append(el('p', 'effekt', EFFEKTE[F.effekt])); if (alt) { const e = el('p', 'statt', `<b class="${d >= 0 ? 'plus' : 'minus'}">${d >= 0 ? 'Besser' : 'Schwächer'}</b> als `); e.append(nameVon(alt)); roll.append(e); } else if (wahl.slot) roll.append(el('p', 'statt', 'Trägst du gerade.'));
    const k = el('div', 'tun'); if (wahl.slot) k.append(knopf('Ablegen', () => { if (R.ablegen('ich', wahl.slot)) { m.ton('klick'); zurueck(); fertig(); } else m.meldung('Tasche ist voll'); }, 'leise'));
    else k.append(knopf('Anlegen', () => { R.anlegen('ich', wahl.i); m.ton('block'); zurueck(); fertig(); }), knopf(sicher ? 'Wirklich verkaufen?' : `Verkaufen, ${preisVon(g)} Gold`, () => { if (g.q > 0 && !sicher) { sicher = true; zeichne(); return; } R.verkaufe('ich', wahl.i); m.ton('muenze'); zurueck(); fertig(); }, 'leise'));
    const x = knopf('', () => { m.ton('klick'); zurueck(); zeichne(); }, 'siegel'); x.setAttribute('aria-label', 'Zurück zur Tasche'); z.replaceChildren(roll, k, x);
  }
  function zurueck() { wahl = null; sicher = false; }
  { let x = null; const t = $('tasche'); t.addEventListener('pointerdown', e => { if (wahl && !e.target.closest('#zettel')) x = e.clientX; }); t.addEventListener('pointermove', e => { if (x != null) { m.vorschau.ziehe(e.clientX - x); x = e.clientX; } }); for (const n of ['pointerup', 'pointercancel']) t.addEventListener(n, () => { x = null; }); }
  // Skill-Baum: quer wächst er nach rechts, hochkant nach unten. Links bzw. oben die Knoten, daneben der gewählte Knoten
  let kn = '', neuerKnoten = '';
  function skills(z) {
    const s = m.stand(), R = m.raum(), frei = punkteFrei(s), hoch = innerHeight > innerWidth, ort = k => { const B = BAUM[k], a = 8 + B.t * 21, b = 9 + B.r * 20.5; return hoch ? [b, a] : [a, b]; }, baum = el('div', 'baum');
    if (!kn) kn = Object.keys(BAUM).find(k => !sperre(s, k) && !rangVon(s, k)) || 'wirbel';
    for (const k in BAUM) {
      const r = rangVon(s, k), zu = sperre(s, k), [x, y] = ort(k), i = s.plaetze.indexOf(k), b = el('button', `knoten ${k in SKILLS ? 'aktiv' : 'passiv'} ${r ? 'hat' : zu ? 'zu' : 'offen'}${zu ? '' : ' kann'}${k === kn ? ' gewaehlt' : ''}${k === neuerKnoten ? ' neu' : ''}`, emblem(k, !!r) + `<b>${r}/${rangMax(k)}</b>${i >= 0 ? `<em>${i + 1}</em>` : ''}`); b.style.left = x + '%'; b.style.top = y + '%';
      b.dataset.k = k; b.setAttribute('aria-label', `${knotenName(k)}, Rang ${r} von ${rangMax(k)}${zu && !r ? ', ' + zu : ''}`); b.addEventListener('click', () => { m.ton('klick'); kn = k; sicher = false; zeichne(); }); baum.append(b);
    }
    const S = SKILLS[kn], P = PASSIV[kn], r = rangVon(s, kn), zu = sperre(s, kn), w = el('div', 'wissen'), roll = el('div', 'rollt', `<p class="punkte"><span><b>${frei}</b> ${frei === 1 ? 'Punkt' : 'Punkte'} frei</span></p><h3>${knotenName(kn)}</h3>`), p = (t, k = '') => roll.append(el('p', k, t));
    if (S) { p(`Skill, alle ${Math.round(S.abkling * (1 - m.ich().w.abkling / 100))} Sekunden`, 'art'); p(S.text); if (r) p(`Rang ${r} von ${rangMax(kn)}${r > 1 ? `, ${(r - 1) * 20} % stärker` : ''}`, 'jetzt'); p(`Ab Rang 3: ${S.drei}`, r >= 3 ? 'jetzt' : 'dann'); }
    else { const wert = r => P.w ? `+${zahl(P.w[1] * r)}${WERTE[P.w[0]].e.trim() ? ' %' : ''} ${WERTE[P.w[0]].name}` : `+${P.je * r} ${P.einheit}`; p('Passiv, wirkt immer', 'art'); p(P.text); if (r) p(`Rang ${r} von ${P.max}: ${wert(r)}`, 'jetzt'); if (r < P.max) p(`${r ? 'Nächster Rang' : 'Rang 1'}: ${wert(r + 1)}`, 'dann'); }
    const t = el('div', 'tun');
    if (!zu) t.append(knopf(r ? `Rang ${r + 1} lernen` : 'Lernen', () => { if (R.steigere('ich', kn)) { m.ton('voll'); neuerKnoten = kn; fertig(); } })); else t.append(el('p', 'sperre' + (r >= rangMax(kn) ? ' voll' : ''), zu));
    if (S && r) { const l = el('div', 'plaetze', '<span>Auf Taste</span>'); l.setAttribute('role', 'group'); s.plaetze.forEach((q, i) => { const b = knopf(String(i + 1), () => { R.belege('ich', i, kn); m.ton('klick'); fertig(); }, 'platz' + (q === kn ? ' an' : '')); b.setAttribute('aria-label', `Auf Skill-Knopf ${i + 1} legen`); l.append(b); }); t.append(l); }
    if (frei < 2 * (s.stufe - 1)) roll.firstChild.append(knopf(sicher ? 'Wirklich?' : 'Zurücksetzen', () => { if (!sicher) { sicher = true; zeichne(); return; } sicher = false; R.verlerne('ich'); kn = 'wirbel'; m.ton('klick'); fertig(); }, 'zurueck'));
    w.append(roll, t); z.append(baum, w);
    const B0 = baum.clientWidth / 100, H0 = baum.clientHeight / 100, px = k => { const [x, y] = ort(k); return [+(x * B0).toFixed(1), +(y * H0).toFixed(1)]; }; let linien = ''; for (const [k, B] of Object.entries(BAUM)) if (B.von) { const [x0, y0] = px(B.von), [x1, y1] = px(k), d = hoch ? `M${x0} ${y0}C${x0} ${(y0 + y1) / 2} ${x1} ${(y0 + y1) / 2} ${x1} ${y1}` : `M${x0} ${y0}C${(x0 + x1) / 2} ${y0} ${(x0 + x1) / 2} ${y1} ${x1} ${y1}`, art = rangVon(s, k) ? 'an' : rangVon(s, B.von) && s.stufe >= B.ab ? 'frei' : 'zu'; linien += `<path class="rille" d="${d}"/><path class="${art}${k === neuerKnoten ? ' neu' : ''}" pathLength="1" d="${d}"/>`; }
    baum.insertAdjacentHTML('afterbegin', `<svg aria-hidden="true">${linien}</svg>`); neuerKnoten = '';
  }
  addEventListener('resize', () => { if (T.offen && blatt === 'skills') zeichne(); });
  function werte(z) {
    const p = m.ich(), s = m.stand(), pr = v => zahl(Math.round(v * 10) / 10) + ' %', l = el('dl', 'rollt werte');
    for (const [a, b] of [['Stufe', s.stufe], ['Erfahrung', `${s.ep} von ${m.epBis(s.stufe)}`], ['Leben', p.maxLeben], ['Ausdauer', Math.round(p.maxAusdauer)], ['Schaden', '+' + pr((p.staerke - 1) * 100)], ['Schutz', pr(p.w.schutz)], ['Krit-Chance', pr(10 + p.w.krit)], ['Skills schneller', pr(p.w.abkling)], ['Lauftempo', '+' + pr(p.w.tempo)], ['Trankheilung', '+' + pr(p.w.trank)], ['Tränke', p.maxTraenke], ['Besiegte Gegner', s.siege]]) { const d = el('div'); d.append(el('dt', '', a), el('dd', '', String(b))); l.append(d); }
    z.append(l); for (const e of p.eff) z.append(el('p', 'effekt', EFFEKTE[e]));
  }
  function zeichne() {
    if (!T.offen) return; const G = gewaehlt(); document.body.classList.toggle('schaut', !!G); $('zettel').hidden = !G; if (G) { zettel(G); if (m.vorschau.g !== G) m.vorschau.zeige(G).then(ok => $('zettel').classList.toggle('ohnebild', !ok)); return; } m.vorschau.aus(); document.body.classList.toggle('imbaum', blatt === 'skills'); const alt = $('t-blatt').querySelector('.rollt')?.scrollTop || 0; puppe(); const z = $('t-blatt'); z.replaceChildren(); z.className = blatt; ({ inventar, skills, werte })[blatt](z); const r = z.querySelector('.rollt'); if (r && T.war === blatt) r.scrollTop = alt; T.war = blatt;
    for (const b of $('t-reiter').children) b.setAttribute('aria-selected', String(b.dataset.b === blatt)); $('t-gold').textContent = m.stand().gold; $('t-punkte').hidden = punkteFrei(m.stand()) < 1;
  }
  T.zeichne = zeichne; T.blatt = () => blatt; T.zeig = b => { blatt = b; wahl = null; sicher = false; m.ton('klick'); zeichne(); }; T.fundAnlegen = () => $('funde').querySelector('.wahl')?.click();
  T.auf = b => { if (T.offen) return; if (b) blatt = b; wahl = null; sicher = false; T.offen = true; T.war = ''; m.schliess(); $('tasche').hidden = false; document.body.classList.add('taschezu'); m.ton('klick'); zeichne(); };
  T.zu = () => { if (!T.offen) return; if (gewaehlt()) { m.ton('klick'); zurueck(); zeichne(); return; } T.offen = false; for (const g of m.stand().tasche) delete g.neu; $('tasche').hidden = true; document.body.classList.remove('taschezu', 'imbaum'); m.schliess(); m.sichern(); m.ton('klick'); };
  for (const b of $('t-reiter').children) b.addEventListener('click', () => { blatt = b.dataset.b; wahl = null; sicher = false; m.ton('klick'); zeichne(); }); $('t-zu').addEventListener('click', T.zu);
  // Fund-Anzeige: Tipp auf "Anlegen" zieht das Teil sofort an
  T.fund = (g, gold) => {
    const auf = !T.offen && m.stand().tasche.includes(g) && besser(g), e = el('div', 'fund q' + g.q, symbol(g.f) + '<div><b></b><small></small></div>'); e.querySelector('b').textContent = nameVon(g); e.querySelector('small').textContent = gold ? `Tasche voll, etwas verkauft: +${gold} Gold` : auf ? 'Besser als deins' : SLOTS[FORMEN[g.f].slot];
    if (auf) { const b = knopf('Anlegen', () => { const i = m.stand().tasche.indexOf(g); if (i >= 0 && m.raum().anlegen('ich', i)) { m.ton('block'); m.sichern(); m.geaendert(); } e.remove(); }); b.append(el('kbd', '', 'E')); e.append(b); }
    if (!T.offen && m.stand().tasche.includes(g)) e.firstChild.addEventListener('click', () => { const i = m.stand().tasche.indexOf(g); if (i < 0) return; e.remove(); T.auf('inventar'); delete g.neu; wahl = { i }; zeichne(); });
    $('funde').append(e); while ($('funde').children.length > 1) $('funde').firstChild.remove(); setTimeout(() => e.remove(), auf ? 6500 : 3200);
  };
  return T;
}
