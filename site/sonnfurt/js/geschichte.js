// Dorfbewohner, Auftrag, Gespräche, Reisen, Wegweiser. Kennt die Spielwelt nur über das Paket m aus main.js.
import * as THREE from 'three';
import { AUSBAU } from './sim.js';
import { kistePreis, nameVon } from './gegenstaende.js';

const LEUTE = {
  marta: { name: 'Marta', rolle: 'Dorfälteste' },
  bram: { name: 'Bram', rolle: 'Schmied' },
  ylva: { name: 'Ylva', rolle: 'Heilerin' },
};
const SYMBOL = {
  reden: '<svg viewBox="0 0 48 48"><path d="M8 9h32q4 0 4 4v16q0 4-4 4H24l-10 9v-9H8q-4 0-4-4V13q0-4 4-4Z" fill="#fff"/><path d="M13 17h22M13 24h15" stroke="#a5542c" stroke-width="3.5" stroke-linecap="round"/></svg>',
  gehen: '<svg viewBox="0 0 48 48"><path d="M10 44V20Q10 5 24 5t14 15v24Z" fill="#fff"/><path d="M16 44V21q0-10 8-10t8 10v23Z" fill="#a5542c"/><path d="m24 18 6 8h-4v10h-4V26h-4Z" fill="#fff"/></svg>',
  truhe: '<svg viewBox="0 0 48 48"><path d="M6 22q0-12 12-12h12q12 0 12 12Z" fill="#fff"/><path d="M6 25h36v15H6Z" fill="#ffd9a0"/><path d="M20 20h8v11h-8Z" fill="#a5542c"/></svg>',
};

export function starteGeschichte(m) {
  const { $ } = m, figuren = {}, schilder = {}; let schwert = $('k-schlag').querySelector('svg').outerHTML, dialogZu = 0, ankerT = 9, netz = null, startGold = 0, sieg = false;
  const G = { offen: false, kontext: null, ziel: null, richtung: null, leute: [], sieg() { sieg = true; const s = m.stand(); if (s.auftrag < 2) s.auftrag = 2; s.laeufe++; const sek = Math.round(m.raum().zeit); if (!s.zeit || sek < s.zeit) s.zeit = sek; m.sichern(); setTimeout(() => fertig(sek), 3400); }, sichern: m.sichern };

  /* ---------- Gespräche ---------- */
  function zeige(name, rolle, text, knoepfe) {
    G.offen = true; const auf = performance.now(); m.schliess(); $('dname').textContent = name; $('drolle').textContent = rolle; $('dtext').textContent = text; const k = $('dknoepfe'); k.replaceChildren();
    for (const [t, tu, o = {}] of knoepfe) { const b = document.createElement('button'); b.className = o.still ? 'leise' : 'wahl'; b.textContent = t; if (o.preis != null) { const p = document.createElement('span'); p.className = 'preis'; p.textContent = o.preis; b.append(p); } b.disabled = !!o.aus; b.addEventListener('click', () => { if (performance.now() - auf < 350) return; m.ton('klick'); tu(); }); k.append(b); }
    $('dialog').hidden = false;
  }
  const zu = () => { $('dialog').hidden = true; G.offen = false; dialogZu = .35; };
  const gespraech = {
    marta() {
      const s = m.stand(), L = LEUTE.marta;
      if (s.auftrag === 0) zeige(L.name, L.rolle, 'Da bist du ja! Unser Sonnenstein wird jede Nacht schwächer. Auf dem alten Grenzweg ist Grabfürst Morvain erwacht, und seine Knochlinge kommen immer näher. Schlag ihn, bevor das Licht ausgeht.', [['Ich mach das', () => { s.auftrag = 1; m.sichern(); zu(); m.meldung('Neuer Auftrag', 'Besiege Grabfürst Morvain'); m.ton('sieg'); }], ['Später', zu, { still: true }]]);
      else if (s.auftrag === 1) zeige(L.name, L.rolle, 'Das Stadttor steht offen. Folge dem Grenzweg über die Brücke bis zum Grabtor. Es öffnet sich erst, wenn die Wachen davor gefallen sind.', [['Bin schon weg', zu]]);
      else if (s.auftrag === 2) zeige(L.name, L.rolle, 'Der Stein leuchtet wieder! Ganz Sonnfurt hat es gesehen. Nimm das hier, du hast es dir verdient.', [['Belohnung nehmen', () => { s.auftrag = 3; zu(); m.raum().belohne(m.ich(), 60, 80, m.ich().x, m.ich().z); m.meldung('Auftrag erfüllt', 'Sonnfurt ist sicher'); m.ton('sieg'); m.sichern(); }, { preis: '80 Gold' }]]);
      else zeige(L.name, L.rolle, 'Ohne dich wäre es hier dunkel. Alte Knochen bleiben aber nie lange liegen, also schau ruhig wieder auf dem Grenzweg vorbei. ' + (s.klinge ? 'Und die Sonnenklinge steht dir verdammt gut.' : 'Man erzählt sich, bei den Gräbern westlich der Ruine steht noch eine alte Truhe.'), [['Mach ich', zu]]);
    },
    bram() { laden('bram', 'waffe', n => ['Dein Schwert ist stumpf wie ein Löffel. Gib mir Gold, dann beißt es wieder.', 'Schon besser. Aber da geht noch was.', 'Einmal schleife ich noch, dann ist es ein Meisterstück.', 'Mehr kann ich aus der Klinge nicht holen. Die ist perfekt.'][n], n => `Klinge schärfen, 10 % mehr Schaden`, 'Klinge geschärft'); },
    ylva() { laden('ylva', 'beutel', n => ['Drei Tränke sind schnell leer. Mit einem größeren Beutel hältst du länger durch.', 'Noch ein Fach passt hinein.', 'Dein Beutel ist voll ausgebaut. Pass auf dich auf.'][n], () => 'Beutel erweitern, 1 Trank mehr', 'Beutel erweitert'); },
  };
  function laden(wer, was, text, knopf, ok) {
    const s = m.stand(), L = LEUTE[wer], n = s[was], preis = AUSBAU[was][n], k = [];
    if (preis != null) k.push([knopf(n), () => { if (m.raum().kaufe('ich', was)) { zu(); const p = m.ich(); m.ton('sieg'); m.ring(p.x, p.z, 3, '#ffd75e', .7); m.spruehe(p.x, 1, p.z, 30, '#ffc65a', 4, null, 2); m.meldung(ok, was === 'waffe' ? `Stufe ${s.waffe} von ${AUSBAU.waffe.length}` : `${3 + s.beutel} Tränke pro Lauf`); m.sichern(); } }, { preis: `${preis} Gold`, aus: s.gold < preis }]);
    if (wer === 'bram') {
      const kp = kistePreis(s.stufe); k.push(['Ausrüstungskiste, 1 Teil für deine Stufe', () => { const g = m.raum().kiste('ich'); if (g) { zu(); m.sichern(); m.meldung(nameVon(g), 'Aus Brams Kiste'); } }, { preis: `${kp} Gold`, aus: s.gold < kp }]);
      if (s.tasche.length) k.push(['Teile verkaufen', () => { zu(); G.tasche(); }, { still: true }]);
    }
    k.push([preis == null ? 'Danke dir' : s.gold < preis ? 'Ich hol erst Gold' : 'Später', zu, { still: true }]); zeige(L.name, L.rolle, text(n), k);
  }

  /* ---------- Reisen ---------- */
  function reise(ziel) {
    if (G.reist) return; G.reist = true; G.offen = true; m.schliess(); $('blende').classList.add('zu'); m.ton('rolle');
    setTimeout(() => { $('fertig').hidden = true; m.raum().sammleAlles('ich'); m.sichern(); m.betrete(ziel); G.offen = false; $('blende').classList.remove('zu'); G.reist = false; setTimeout(() => m.meldung(m.raum().karte.titel, G.ankunft()), 400); }, 420);
  }
  G.reise = reise;
  G.ankunft = () => m.ort() === 'dorf' ? (m.stand().auftrag === 0 ? 'Sprich mit Marta am Sonnenstein' : 'Hier bist du sicher') : 'Finde den Weg zum Grabtor';
  function fertig(sek) {
    if (m.ort() !== 'level1') return; const p = m.ich(); if (p.zustand === 'tot') return; G.offen = true; m.schliess(); const s = m.stand(), zt = x => `${Math.floor(x / 60)}:${String(x % 60).padStart(2, '0')}`;
    $('fzeit').textContent = zt(sek); $('fbest').textContent = zt(s.zeit); $('fgold').textContent = `+${s.gold - startGold}`; $('fgegner').textContent = String(p.siege); $('ftruhe').textContent = m.raum().truhe ? 'gefunden' : 'noch versteckt'; $('fertig').hidden = false;
  }
  $('fheim').addEventListener('click', () => reise('dorf')); $('fbleib').addEventListener('click', () => { $('fertig').hidden = true; G.offen = false; });

  /* ---------- Karte betreten ---------- */
  G.angekommen = () => {
    const K = m.raum().karte, O = K.orte; netz = baueNetz(K.wege); G.kontext = null; G.leute = []; sieg = false; startGold = m.stand().gold; knopfBild(null);
    for (const [id, L] of Object.entries(LEUTE)) {
      let f = figuren[id], da = !!O[id];
      if (da && !f) { f = figuren[id] = new m.Figur(id); f.ganz('Idle_Loop'); const e = document.createElement('div'); e.className = 'schild'; e.innerHTML = '<i>!</i><b></b><span></span>'; e.children[1].textContent = L.name; e.children[2].textContent = L.rolle; $('namen').append(e); schilder[id] = e; }
      if (f) { m.S.remove(f.wurzel); if (da) { m.S.add(f.wurzel); f.wurzel.position.set(O[id][0], 0, O[id][1]); f.blick = f.wurzel.rotation.y = O[id][2]; f.wurzel.updateMatrixWorld(true); G.leute.push({ id, x: O[id][0], z: O[id][1], f }); } } if (schilder[id]) schilder[id].hidden = !da;
    }
  };

  /* ---------- Wegweiser: kürzester Weg über das Wegenetz der Karte ---------- */
  function baueNetz(wege) {
    const P = [], nahe = (x, z, r) => { P.push({ x, z, r, n: [] }); return P.length - 1; };
    for (const [ax, az, ar, bx, bz, br] of wege) { const a = nahe(ax, az, ar), b = nahe(bx, bz, br), d = Math.hypot(ax - bx, az - bz); P[a].n.push([b, d]); P[b].n.push([a, d]); }
    for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { const d = Math.hypot(P[i].x - P[j].x, P[i].z - P[j].z); if (d < Math.max(P[i].r, P[j].r) * .8) { P[i].n.push([j, d]); P[j].n.push([i, d]); } }
    // Einmündungen: Endpunkte, die mitten auf einem anderen Weg liegen
    wege.forEach(([ax, az, ar, bx, bz, br], w) => { for (let i = 0; i < P.length; i++) { if (i >> 1 === w) continue; const dx = bx - ax, dz = bz - az, t = Math.max(0, Math.min(1, ((P[i].x - ax) * dx + (P[i].z - az) * dz) / (dx * dx + dz * dz || 1))), d = Math.hypot(P[i].x - ax - dx * t, P[i].z - az - dz * t); if (d < (ar + (br - ar) * t) * .8) for (const e of [w * 2, w * 2 + 1]) { const l = Math.hypot(P[i].x - P[e].x, P[i].z - P[e].z); P[i].n.push([e, l]); P[e].n.push([i, l]); } } });
    return P;
  }
  function richtung(x, z, zx, zz) {
    if (Math.hypot(zx - x, zz - z) < 9 || !netz.length) return Math.atan2(zx - x, zz - z); const d = netz.map(p => Math.hypot(p.x - zx, p.z - zz) + (Math.hypot(p.x - zx, p.z - zz) > p.r + 2 ? 60 : 0)), fest = new Set(), vor = [];
    for (let k = 0; k < netz.length; k++) { let b = -1; for (let i = 0; i < netz.length; i++) if (!fest.has(i) && (b < 0 || d[i] < d[b])) b = i; fest.add(b); for (const [j, l] of netz[b].n) if (d[b] + l < d[j]) { d[j] = d[b] + l; vor[j] = b; } }
    let best = -1, w = 1e9; netz.forEach((p, i) => { const e = Math.hypot(p.x - x, p.z - z), q = d[i] + e * (e > p.r + 1 ? 1.6 : 1); if (q < w) { w = q; best = i; } }); while (best != null && Math.hypot(netz[best].x - x, netz[best].z - z) < 5) best = vor[best];
    return best == null ? Math.atan2(zx - x, zz - z) : Math.atan2(netz[best].x - x, netz[best].z - z);
  }
  // Was ist gerade zu tun? Text oben rechts und Zielpunkt
  function aufgabe() {
    const s = m.stand(), r = m.raum(), O = r.karte.orte;
    if (m.ort() === 'dorf') return s.auftrag === 0 ? ['Sprich mit Marta', 'Dorfälteste am Sonnenstein', O.marta] : s.auftrag === 2 ? ['Kehr zu Marta zurück', 'Hol dir deine Belohnung', O.marta] : s.auftrag === 1 ? ['Geh zum Grenzweg', 'durch das Stadttor', O.tor] : ['Sonnfurt ist sicher', 'Grenzweg jederzeit wiederholbar', O.tor];
    if (sieg) return ['Morvain ist besiegt', 'Zurück ins Dorf', [O.boss[0], O.boss[1] + 3]];
    if (r.offen) { const b = [...r.gegner.values()].find(g => g.typ === 'boss'); return ['Besiege Morvain', b.leben < b.maxLeben ? 'Rot heißt ausweichen' : 'Das Grabtor ist offen', [b.x, b.z]]; }
    const p = m.ich(), wach = [...r.gegner.values()].filter(g => (g.gruppe === 2 || g.gruppe === 4) && g.zustand !== 'tot'), dran = wach.some(g => g.gruppe === 2) ? 2 : 4; let z = null, d = 1e9; for (const g of wach) if (g.gruppe === dran) { const e = Math.hypot(g.x - p.x, g.z - p.z); if (e < d) { d = e; z = [g.x, g.z]; } }
    return ['Öffne das Grabtor', wach.length === 1 ? 'Noch 1 Wache' : `Noch ${wach.length} Wachen`, z];
  }
  G.anzeige = () => { const [a, b, z] = aufgabe(); G.ziel = z; if ($('ziel').textContent !== a) $('ziel').textContent = a; if ($('siege').textContent !== b) $('siege').textContent = b; };

  /* ---------- Schwertknopf wird in der Nähe von Leuten, Truhe und Toren zur Aktion ---------- */
  function knopfBild(k) { const b = $('k-schlag'); b.classList.toggle('tat', !!k); $('tat').textContent = k?.text || ''; b.querySelector('svg').outerHTML = k ? SYMBOL[k.bild] : schwert; }
  function suche(x, z) {
    if (G.offen || m.feindDa() || m.ich().zustand === 'tot') return null; const O = m.raum().karte.orte, nah = (o, r) => Math.hypot(o[0] - x, o[1] - z) < r;
    for (const l of G.leute) if (Math.hypot(l.x - x, l.z - z) < 3) return { id: l.id, text: LEUTE[l.id].name, bild: 'reden', tu: gespraech[l.id] };
    if (m.ort() === 'dorf') return nah(O.tor, 4.2) ? { id: 'tor', text: 'Grenzweg', bild: 'gehen', tu: () => m.stand().auftrag ? reise('level1') : zeige('Stadttor', 'Wache', 'Der Grenzweg ist gefährlich geworden. Sprich zuerst mit Marta am Sonnenstein.', [['Alles klar', zu]]) } : null;
    if (!m.raum().truhe && nah(O.truhe, 3.3)) return { id: 'truhe', text: 'Öffnen', bild: 'truhe', tu: () => { m.raum().oeffneTruhe('ich'); m.sichern(); } };
    if (nah(O.zurueck, 3.4) || (sieg && nah(O.boss, 9))) return { id: 'heim', text: 'Heim', bild: 'gehen', tu: () => reise('dorf') };
    return null;
  }
  G.tu = () => { if (dialogZu <= 0 && G.kontext) { const k = G.kontext; G.kontext = null; knopfBild(null); k.tu(); } };

  const v = new THREE.Vector3();
  G.takt = (dt, x, z) => {
    dialogZu -= dt; ankerT += dt; const k = suche(x, z); if (k?.id !== G.kontext?.id) { G.kontext = k; knopfBild(k); }
    if (ankerT > .25) { ankerT = 0; G.richtung = G.ziel && !(m.ort() === 'dorf' && m.stand().auftrag === 3) && Math.hypot(G.ziel[0] - x, G.ziel[1] - z) > 3 ? richtung(x, z, G.ziel[0], G.ziel[1]) : null; }
    const [B, H] = m.B(), s = m.stand();
    for (const l of G.leute) {
      l.f.waehleStufe(m.K, m.R.domElement.height); l.f.takt(dt); const d = Math.hypot(l.x - x, l.z - z), soll = d < 6 ? Math.atan2(x - l.x, z - l.z) : l.f.blick, w = l.f.wurzel; w.rotation.y += Math.atan2(Math.sin(soll - w.rotation.y), Math.cos(soll - w.rotation.y)) * Math.min(1, dt * 4);
      v.set(l.x, 2.55, l.z).project(m.K); const e = schilder[l.id], zeig = !G.offen && d < 16 && Math.abs(v.x) < 1.1 && Math.abs(v.y) < 1.1; e.style.opacity = zeig ? 1 : 0; if (zeig) e.style.transform = `translate(${(v.x + 1) / 2 * B}px,${(1 - v.y) / 2 * H}px) translate(-50%,-100%)`;
      const ruf = l.id === 'marta' ? s.auftrag === 0 || s.auftrag === 2 : l.id === 'bram' ? s.gold >= (AUSBAU.waffe[s.waffe] ?? 1e9) : s.gold >= (AUSBAU.beutel[s.beutel] ?? 1e9); e.classList.toggle('ruf', ruf);
    }
  };
  /* ---------- Startbild ---------- */
  G.startbild = () => { const s = m.stand(); const alt = s.auftrag > 0 || s.ep > 0 || s.tasche?.length || s.stufe > 1; $('los').textContent = alt ? `Weiterspielen, Stufe ${s.stufe}` : 'Spielen'; const n = $('neu'); n.hidden = !alt; let sicher = false; n.addEventListener('click', () => { if (!sicher) { sicher = true; n.textContent = 'Wirklich alles löschen?'; return; } m.neu(); m.sichern(); m.betrete('dorf'); n.hidden = true; $('los').textContent = 'Spielen'; }); };
  return G;
}
