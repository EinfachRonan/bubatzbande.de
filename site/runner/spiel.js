'use strict';
/* Schatzrenner – Spielregeln, Steuerung, Ton und Menüs. Das 3D-Bild macht welt3d.js.
   Schlüssel kobold/nille/geist/artur, kr_prog und kr_best nie umbenennen: daran hängen die Spielstände. */
const $ = s => document.querySelector(s);
const cv = $('#cv');
const ls = { get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
const rnd = (a, b) => a + Math.random() * (b - a);
const buzz = ms => { try { navigator.vibrate && navigator.vibrate(ms); } catch (e) {} };
const LANE = 1.25, FAR = 46, FLUG = 2.7;
const CV = id => window.BB && BB.cardVal ? BB.cardVal(id) : 0;
const bild = n => `<img src="img/${n}.webp?v=1" alt="" draggable="false">`;

// ---------- Ton (im Browser erzeugt, Lautstärke aus den Seiten-Einstellungen) ----------
const Ton = (() => {
  let c = null, aus; const vol = () => { try { const v = window.BB && BB.vol && BB.vol(); return v && typeof v.s === 'number' ? v.s : .5; } catch (e) { return .5; } };
  const wach = () => { try { c = c || new (window.AudioContext || window.webkitAudioContext)(); if (c.state === 'suspended') c.resume(); if (!aus) { aus = c.createGain(); aus.connect(c.destination); } aus.gain.value = vol() * .5; } catch (e) {} };
  function t(f, d, { art = 'sine', v = .3, zu = 0, ab = 0 } = {}) { if (!c || !aus || aus.gain.value === 0) return; const z = c.currentTime + ab, o = c.createOscillator(), g = c.createGain(); o.type = art; o.frequency.setValueAtTime(f, z); if (zu) o.frequency.exponentialRampToValueAtTime(zu, z + d); g.gain.setValueAtTime(0, z); g.gain.linearRampToValueAtTime(v, z + .006); g.gain.exponentialRampToValueAtTime(.001, z + d); o.connect(g); g.connect(aus); o.start(z); o.stop(z + d + .02); }
  let rb; function rausch(d, f, v, zu) { if (!c || !aus || aus.gain.value === 0) return; if (!rb) { rb = c.createBuffer(1, c.sampleRate, c.sampleRate); const a = rb.getChannelData(0); for (let i = 0; i < a.length; i++) a[i] = Math.random() * 2 - 1; } const z = c.currentTime, s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = rb; b.type = 'bandpass'; b.Q.value = .8; b.frequency.setValueAtTime(f, z); if (zu) b.frequency.exponentialRampToValueAtTime(zu, z + d); g.gain.setValueAtTime(v, z); g.gain.exponentialRampToValueAtTime(.001, z + d); s.connect(b); b.connect(g); g.connect(aus); s.start(z, Math.random() * .4); s.stop(z + d); }
  let mk = 0, mt = 0;
  return { wach,
    gold() { const n = performance.now(); mk = n - mt < 420 ? Math.min(11, mk + 1) : 0; mt = n; const f = 880 * Math.pow(2, [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19][mk] / 12); t(f, .12, { art: 'triangle', v: .22 }); t(f * 1.5, .2, { v: .14, ab: .045 }); },
    edel() { [0, 4, 7, 12].forEach((h, i) => t(1046 * Math.pow(2, h / 12), .3, { art: 'triangle', v: .2, ab: i * .05 })); },
    spur() { rausch(.11, 900, .16, 1800); }, sprung() { t(260, .2, { zu: 560, art: 'triangle', v: .2 }); rausch(.16, 500, .14, 1400); }, rutsch() { rausch(.5, 700, .24, 260); },
    kraft() { [0, 5, 9, 12, 17].forEach((h, i) => t(392 * Math.pow(2, h / 12), .28, { art: 'triangle', v: .2, ab: i * .06 })); }, rakete() { rausch(1.4, 240, .5, 1500); t(90, 1.2, { zu: 320, art: 'sawtooth', v: .1 }); },
    schild() { t(620, .5, { zu: 130, art: 'triangle', v: .3 }); rausch(.3, 2400, .3, 500); }, bumm() { t(150, .5, { zu: 36, v: .8 }); rausch(.4, 380, .6, 90); [7, 4, 0].forEach((h, i) => t(294 * Math.pow(2, h / 12), .3, { art: 'triangle', v: .16, ab: .32 + i * .17 })); },
    welt() { [0, 7, 12, 16].forEach((h, i) => t(196 * Math.pow(2, h / 12), 1.4, { v: .18, ab: i * .09 })); }, fertig() { [0, 4, 7, 12].forEach((h, i) => t(523 * Math.pow(2, h / 12), .34, { art: 'triangle', v: .2, ab: i * .09 })); }, klick() { t(520, .07, { art: 'triangle', v: .14 }); }
  };
})();

// ---------- Fortschritt (Missionen, Upgrades, Figuren) ----------
const MT = {
  coinsRun: { t: 'Sammle {n} Gold in einem Lauf', b: 40, s: 15, run: 1, ico: 'gold' },
  distRun: { t: 'Lauf {n} m in einem Lauf', b: 500, s: 250, run: 1, ico: 'fips' },
  jumps: { t: 'Spring {n}-mal', b: 30, s: 15, ico: 'nika' },
  slides: { t: 'Rutsch {n}-mal unter etwas durch', b: 8, s: 4, ico: 'balken' },
  pots: { t: 'Spring über {n} Hindernisse', b: 12, s: 6, ico: 'kessel' },
  guards: { t: 'Lass {n} Steinwächter hinter dir', b: 20, s: 10, ico: 'waechter' },
  power: { t: 'Sammle {n} Power-ups', b: 3, s: 2, ico: 'goldregen' },
  coinsTot: { t: 'Sammle insgesamt {n} Gold', b: 250, s: 120, ico: 'gold' }
};
const UPG = {
  magnet: { n: 'Magnet', d: 'Zieht Münzen länger an', ico: 'magnet', val: l => 10 + l * 2.5, unit: 's' },
  double: { n: 'Goldregen', d: 'Alle Münzen zählen doppelt', ico: 'goldregen', val: l => 8 + l * 2.5, unit: 's' },
  rocket: { n: 'Feuerrakete', d: 'Flieg über alles drüber', ico: 'rakete', val: l => 4 + l * .8, unit: 's' },
  luck: { n: 'Finderglück', d: 'Power-ups tauchen öfter auf', ico: 'edelstein', val: l => 100 + l * 30, unit: '%' }
};
const UCOST = [150, 400, 900, 1800, 3500];
const CHARS = {
  kobold: { n: 'Fips', d: 'Schatzjäger. Sein Rucksack ist nie voll genug.', bild: 'fips', cost: 0, card: null },
  nille: { n: 'Nika', d: 'Schleicherin. Wechselt 35 % schneller die Spur.', bild: 'nika', cost: 1500, card: 'kleine-nille' },
  geist: { n: 'Bolko', d: 'Küchenritter. Startet jeden Lauf mit Schild.', bild: 'bolko', cost: 3000, card: 'der-graue-geist' },
  artur: { n: 'Funkel', d: 'Zauberer. Jede Münze zählt 1,25-fach.', bild: 'funkel', cost: 5000, card: 'artur-king-kebab' }
};
const WORLDS = ['Mooshöhle', 'Dunkelwald', 'Glutfestung'];
const worldAt = d => { const m = d % 3300; return m < 900 ? 0 : m < 2000 ? 1 : 2; };
const weltHier = d => worldAt(Math.floor(d / Bild.SEG) * Bild.SEG + Bild.SEG / 2);
function genMissions(set) {
  const keys = Object.keys(MT).sort(() => Math.random() - .5).slice(0, 3);
  return keys.map(k => ({ k, n: Math.round((MT[k].b + MT[k].s * set) / (MT[k].b >= 100 ? 10 : 1)) * (MT[k].b >= 100 ? 10 : 1), p: 0, done: false }));
}
let PR = ls.get('kr_prog', null);
if (!PR || !PR.missions) PR = { bank: 0, mult: 1, set: 0, missions: genMissions(0), up: { magnet: 0, double: 0, luck: 0 }, chars: { kobold: 1 }, char: 'kobold', t: 0 };
const stand = () => { PR.up = PR.up || {}; for (const k in UPG) PR.up[k] = PR.up[k] || 0; PR.chars = PR.chars || { kobold: 1 }; if (!CHARS[PR.char]) PR.char = 'kobold'; }; stand(); // alte Stände kennen die Rakete noch nicht
const ownChar = k => PR.chars[k] || (CHARS[k].card && window.BB && BB.lvl && BB.lvl(CHARS[k].card) > 0);
function saveProg() { PR.t = Date.now(); ls.set('kr_prog', PR); if (window.BB && BB.cloud) BB.cloud.put('runner', PR); }
function missionTick(k, v, abs) {
  for (const m of PR.missions) {
    if (m.done || m.k !== k) continue;
    m.p = abs ? Math.max(m.p, v) : m.p + v;
    if (m.p >= m.n) { m.done = true; m.p = m.n; tip(`Mission geschafft: ${MT[m.k].t.replace('{n}', m.n.toLocaleString('de-DE'))}`, 2600); Ton.fertig(); buzz([30, 40, 30]); }
  }
  if (PR.missions.every(m => m.done) && !PR._pending) PR._pending = true;
}

// ---------- Zustand ----------
let G = null, best = ls.get('kr_best', 0), last = performance.now(), paused = false, bereit = false;
function newGame() {
  G = {
    t: 0, dist: 0, speed: 10, coins: 0, over: false, crashT: 0,
    lane: 1, x: 0, y: 0, vy: 0, slide: 0, puffer: 0, fly: 0, safe: 0,
    objs: [], next: 18, magnet: 0, double: 0, shield: (PR.char === 'geist' || Math.random() * 100 < CV('der-graue-geist')) ? 1 : 0, flash: 0, shake: 0,
    world: 0, coinAcc: 0, stats: { jumps: 0, slides: 0, pots: 0, guards: 0, power: 0 }
  };
  for (const m of PR.missions) if (MT[m.k].run && !m.done) m.p = 0;
  tip('Wischen: ← → Spur, ↑ springen, ↓ rutschen', 3200);
}

// ---------- Strecke bauen ----------
const TIEF = [['kessel', 'kessel', 'stamm'], ['stamm', 'stamm', 'stachel'], ['stachel', 'stachel', 'kessel']];
function spawnRow(z) {
  const S = G.speed, hard = Math.min(1, (S - 10) / 14), w = weltHier(G.dist + z);
  // ab 500 m: ein Stamm quer über alle Spuren, da hilft nur springen
  if (G.dist > 500 && Math.random() < .05 + hard * .05) {
    G.objs.push({ type: 'quer', lane: 1, z }); const l = Math.floor(Math.random() * 3);
    for (let k = -2; k <= 2; k++) G.objs.push({ type: 'coin', lane: l, z: z + k * 1.2, y: 1.45 - Math.abs(k) * .28 }); return;
  }
  const lanes = [0, 1, 2].sort(() => Math.random() - .5);
  const nBlock = Math.random() < .35 + hard * .45 ? 2 : 1;
  const blocked = lanes.slice(0, nBlock), free = lanes.slice(nBlock);
  for (const l of blocked) {
    const r = Math.random(), wg = w === 2 ? [.28, .72] : w === 1 ? [.42, .62] : [.38, .7];
    let type = r < wg[0] ? 'pot' : r < wg[1] ? 'guard' : 'beam'; if (type === 'beam' && G.fly > 0) type = 'pot';
    // Wächter gehen dir entgegen: so weit dahinter starten, dass sie erst in ihrer Reihe ankommen
    G.objs.push({ type, lane: l, z: type === 'guard' ? z * (1 + 2.2 / S) : z, art: type === 'pot' ? TIEF[w][Math.floor(Math.random() * 3)] : null });
    if (type === 'pot') { const q = Math.random(); if (q < .5) for (let k = -1; k <= 1; k++) G.objs.push({ type: 'coin', lane: l, z: z + k * 1.1, y: 1.15 - Math.abs(k) * .25 }); else if (q < .6) G.objs.push({ type: 'gem', lane: l, z, y: 1.35 }); }
  }
  // Münzen in einer freien Spur
  if (Math.random() < .75) {
    const l = free[Math.floor(Math.random() * free.length)], n = 4 + Math.floor(Math.random() * 4);
    for (let k = 0; k < n; k++) G.objs.push({ type: 'coin', lane: l, z: z - 3 - k * 1.3, y: .45 });
  }
  // Kräfte
  if (Math.random() < .08 * UPG.luck.val(PR.up.luck) / 100) { const pr = Math.random(); G.objs.push({ type: pr < .32 ? 'magnet' : pr < .60 ? 'double' : pr < .84 ? 'shield' : 'rocket', lane: free[0], z: z + 3, y: .6 }); }
}
function abheben() { // Feuerrakete: hoch über alles, oben liegt eine Spur aus Gold
  G.fly = UPG.rocket.val(PR.up.rocket); G.slide = 0; G.objs = G.objs.filter(o => o.type !== 'beam'); let l = G.lane; const weit = G.speed * (G.fly - .5);
  for (let z = 9, k = 0; z < weit; z += 1.9, k++) { if (k && k % 7 === 0) { l = l === 1 ? (Math.random() < .5 ? 0 : 2) : 1; z += 2.5; } G.objs.push({ type: 'coin', lane: l, z, y: FLUG + .5, hoch: 1 }); }
}

// ---------- Eingabe ----------
const darf = () => G && !G.over && !paused;
function move(d) { if (!darf()) return; const l = Math.max(0, Math.min(2, G.lane + d)); if (l !== G.lane) Ton.spur(); G.lane = l; }
function jump() { if (!darf() || G.fly > 0) return; if (G.y <= .001) { G.vy = 9.2; G.slide = 0; G.puffer = 0; G.stats.jumps++; Ton.sprung(); missionTick('jumps', 1); } else if (G.vy < 0) G.puffer = .2; } // kurz vor der Landung gewischt: springt direkt danach
function slide() { if (!darf() || G.fly > 0) return; if (G.slide <= 0) Ton.rutsch(); G.slide = .62; if (G.y > 0) G.vy = -14; }
let sx = 0, sy = 0, st = 0, swiped = false, zieh = false;
cv.addEventListener('pointerdown', e => { Ton.wach(); sx = e.clientX; sy = e.clientY; st = performance.now(); swiped = false; zieh = !G; });
cv.addEventListener('pointermove', e => {
  if (!e.buttons && e.pointerType === 'mouse') return;
  const dx = e.clientX - sx, dy = e.clientY - sy;
  if (!G) { if (zieh) { menueDreh += dx * .012; sx = e.clientX; } return; } // im Menü: Figur drehen
  if (swiped || Math.max(Math.abs(dx), Math.abs(dy)) < 24) return;
  swiped = true;
  if (Math.abs(dx) > Math.abs(dy)) move(dx > 0 ? 1 : -1); else if (dy < 0) jump(); else slide();
});
cv.addEventListener('pointerup', () => { zieh = false; if (G && !swiped && performance.now() - st < 300) jump(); });
addEventListener('keydown', e => {
  const k = e.key; Ton.wach();
  if (['ArrowLeft', 'a', 'A'].includes(k)) move(-1);
  else if (['ArrowRight', 'd', 'D'].includes(k)) move(1);
  else if (['ArrowUp', 'w', 'W', ' '].includes(k)) { if (e.target.closest && e.target.closest('button,a,input,summary') && k === ' ') return; e.preventDefault(); if (darf()) { if (!e.repeat) jump(); } else if ($('#go') && !e.repeat) $('#go').click(); }
  else if (['ArrowDown', 's', 'S'].includes(k)) { if (!darf()) return; e.preventDefault(); if (!e.repeat) slide(); }
  else if (k === 'Escape' || k === 'p' || k === 'P') togglePause();
});
$('#btnPause').onclick = togglePause;
document.addEventListener('visibilitychange', () => { if (document.hidden && G && !G.over && !paused) togglePause(); });
function togglePause() {
  if (!G || G.over) return;
  paused = !paused;
  if (paused) menu('pause'); else { hideMenu(); last = performance.now(); }
}

// ---------- Ablauf ----------
const KRAFTFARBE = { magnet: '#9fd8ff', double: '#ffd24a', shield: '#5ab4ff', rocket: '#ff7a2a', gem: '#ff7ac8' };
// Bei wenig Bildern pro Sekunde in kleinen Schritten rechnen, sonst springen Hindernisse bei Höchsttempo durch den Kobold durch
function schritte(dt) { const n = Math.max(1, Math.ceil(dt / .02)); for (let i = 0; i < n; i++) update(dt / n); }
function update(dt) {
  if (!G || paused || KR.frost) return;
  if (G.over) { G.crashT += dt; G.flash = Math.max(0, G.flash - dt * 2.4); G.shake = Math.max(0, G.shake - dt * 2.4); if (G.y > 0) { G.vy = Math.min(0, G.vy) - 26 * dt; G.y = Math.max(0, G.y + G.vy * dt); } return; }
  G.t += dt;
  G.speed = Math.min(26, 10 + G.t * .14);
  const d = G.speed * dt; G.dist += d; G.shake = Math.max(0, G.shake - dt * 2.4);
  // Spur, Sprung, Rutschen, Flug
  const tx = (G.lane - 1) * LANE; G.x += Math.sign(tx - G.x) * Math.min(Math.abs(tx - G.x), dt * (PR.char === 'nille' ? 17.5 : 13));
  if (G.fly > 0) { G.fly -= dt; G.y += (FLUG - G.y) * Math.min(1, dt * 5); G.vy = 0; if (G.fly <= 0) { G.fly = 0; G.safe = 1.5; } }
  else if (G.y > 0 || G.vy > 0) { G.vy -= 26 * dt; G.y = Math.max(0, G.y + G.vy * dt); if (G.y === 0) { G.vy = 0; if (G.puffer > 0) jump(); } }
  G.puffer = Math.max(0, G.puffer - dt); if (G.slide > 0) G.slide -= dt; if (G.fly <= 0) G.safe = Math.max(0, G.safe - dt);
  G.magnet = Math.max(0, G.magnet - dt); G.double = Math.max(0, G.double - dt); G.flash = Math.max(0, G.flash - dt * 3);
  const w = weltHier(G.dist); if (w !== G.world) { G.world = w; weltTitel(WORLDS[w]); Ton.welt(); }
  missionTick('distRun', Math.floor(G.dist), true);
  // Objekte
  G.next -= d;
  if (G.next <= 0) { spawnRow(FAR); G.next = Math.max(6.5, 14 - G.speed * .28) + rnd(0, 3); }
  const pl = Math.round(G.x / LANE) + 1, oben = G.y > 1.7;
  for (const o of G.objs) {
    o.z -= d + (o.type === 'guard' ? 2.2 * dt : 0);
    if (o.type === 'coin' && G.magnet > 0 && o.z < 7 && o.z > -.5 && (!o.hoch || oben)) { o.lane = pl; o.y += (G.y + .45 - o.y) * Math.min(1, dt * 9); o.mag = true; }
    if (o.type === 'guard' && !o.passed && o.z < -.45) { o.passed = true; if (!o.dead) { G.stats.guards++; missionTick('guards', 1); } }
    if (o.dead || o.z > .55 || o.z < -.45) continue;
    const same = o.type === 'quer' || Math.abs((o.lane - 1) * LANE - G.x) < LANE * .55;
    if (!same && !(o.mag && o.type === 'coin')) continue;
    if (o.type === 'coin' || o.type === 'gem') {
      if (!o.mag && !!o.hoch !== oben) continue; // oben fliegt man über das Gold am Boden weg
      o.dead = true; G.coinAcc += (o.type === 'gem' ? 10 : 1) * (G.double > 0 ? 2 : 1) * (PR.char === 'artur' ? 1.25 : 1); const n = Math.floor(G.coinAcc); if (n) { G.coinAcc -= n; G.coins += n; missionTick('coinsRun', G.coins, true); missionTick('coinsTot', n); }
      if (o.type === 'gem') { Ton.edel(); Bild.puff.kraft(G.x, G.y + .8, '#ff7ac8'); tip('Edelstein! +10 Gold', 1200); } else { Ton.gold(); Bild.puff.gold(G.x, Math.max(G.y + .5, .5)); } continue;
    }
    if (G.fly > 0 || G.safe > 0) continue;
    if (KRAFTFARBE[o.type]) {
      o.dead = true; Bild.puff.kraft(G.x, G.y + .7, KRAFTFARBE[o.type]); missionTick('power', 1); G.stats.power++;
      if (o.type === 'magnet') { G.magnet = UPG.magnet.val(PR.up.magnet) + CV('kleine-nille'); tip('Magnet: Das Gold kommt zu dir', 1500); }
      if (o.type === 'double') { G.double = UPG.double.val(PR.up.double); tip('Goldregen: Münzen zählen doppelt', 1500); }
      if (o.type === 'shield') { G.shield = 1; tip('Schild: hält einen Treffer aus', 1500); }
      if (o.type === 'rocket') { tip('Feuerrakete: Ab nach oben!', 1500); Ton.rakete(); abheben(); break; } Ton.kraft(); continue;
    }
    let hit = false;
    if (o.type === 'pot' || o.type === 'quer') { hit = G.y < (o.type === 'quer' ? .5 : .72) && !(o.z < 0 && o.ok); if (!hit && !o.ok) { o.ok = true; G.stats.pots++; missionTick('pots', 1); } }
    else if (o.type === 'guard') hit = true;
    else if (o.type === 'beam') { hit = G.slide <= 0; if (!hit && !o.ok) { o.ok = true; G.stats.slides++; missionTick('slides', 1); } }
    if (hit) {
      o.dead = true; if (o.type === 'pot' || o.type === 'beam' || o.type === 'quer') o.ok = true;
      if (G.shield) { G.shield = 0; G.flash = 1; G.shake = .5; buzz(60); Ton.schild(); Bild.puff.kraft(G.x, G.y + .7, '#5ab4ff'); tip('Schild weg!', 1000); continue; }
      crash();
      break;
    }
  }
  G.objs = G.objs.filter(o => o.z > -6 && !(o.dead && (o.type === 'coin' || KRAFTFARBE[o.type])));
  hud();
}
function crash() {
  G.over = true; G.shake = 1; G.flash = 1; buzz([80, 40, 140]); Ton.bumm(); Bild.puff.knall(G.x); const g = G;
  setTimeout(() => { if (G === g) gameOver(); }, 1250);
}
function score() { return Math.floor((Math.floor(G.dist) + G.coins * 5) * PR.mult * (1 + CV('der-gruene-kobold') / 100)); }
let hudAlt = '';
function hud() {
  $('#hScore').textContent = score().toLocaleString('de-DE');
  $('#hCoins').textContent = G.coins; $('#hMult').textContent = '×' + PR.mult;
  const L = [['magnet', G.magnet, UPG.magnet.val(PR.up.magnet) + CV('kleine-nille')], ['goldregen', G.double, UPG.double.val(PR.up.double)], ['rakete', G.fly, UPG.rocket.val(PR.up.rocket)], ['schild', G.shield ? 1 : 0, 1]].filter(x => x[1] > 0);
  const k = L.map(x => x[0]).join(); if (k !== hudAlt) { hudAlt = k; $('#hPw').innerHTML = L.map(x => `<span>${bild(x[0])}<i></i></span>`).join(''); }
  L.forEach((x, i) => { const e = $('#hPw').children[i]; if (e) e.lastChild.style.transform = `scaleX(${Math.min(1, x[1] / x[2])})`; });
}
let wtT; function weltTitel(n) { const e = $('#welt'); e.textContent = n; e.classList.add('an'); clearTimeout(wtT); wtT = setTimeout(() => e.classList.remove('an'), 2300); }

// ---------- Bild für Bild ----------
let menueDist = 3, menueDreh = .35, jubel = 0, vorschau = null;
function frame(now) {
  requestAnimationFrame(frame); if (!bereit) return;
  const roh = (now - last) / 1000, dt = Math.min(.04, Math.max(0, roh)); last = now;
  schritte(dt); jubel = Math.max(0, jubel - dt);
  const p = $('#box').getBoundingClientRect(), offen = !$('#ov').classList.contains('hide'), hoch = innerWidth < innerHeight; let oben = 0, seite = 0;
  if (!G && offen) { if (hoch) oben = (.5 - (p.top + 20) / 2 / innerHeight) * 4; else seite = (.5 - p.left / 2 / innerWidth) * 3.4 * innerWidth / innerHeight; }
  Bild.zeichne(G, dt, { welt: worldAt, menuDist: menueDist, dreh: menueDreh, jubel, pause: paused, farben: KRAFTFARBE, oben, seite, roh, fest: KR_FEST, foto: KR.foto });
  $('#blitz').style.opacity = G ? G.flash * (G.over ? .45 : .28) : 0; $('#blitz').style.background = G && G.over ? '#ff5a3c' : '#8fd0ff';
}
const KR_FEST = /[?&]fest/.test(location.search);

// ---------- Menüs ----------
let tipT = null;
function tip(t, ms) { const e = $('#tip'); e.textContent = t; e.style.opacity = 1; clearTimeout(tipT); tipT = setTimeout(() => e.style.opacity = 0, ms || 2000); }
function hideMenu() { $('#ov').classList.add('hide'); document.body.classList.remove('menue', 'ende'); }
let mtab = 'play';
function missionsHtml() {
  return `<div class="mis">${PR.missions.map(m => { const T = MT[m.k]; return `<div class="${m.done ? 'ok' : ''}">${bild(T.ico)}<span>${T.t.replace('{n}', m.n.toLocaleString('de-DE'))}<em><b style="width:${Math.min(100, m.p / m.n * 100)}%"></b></em></span><small>${m.done ? 'Fertig' : Math.floor(m.p).toLocaleString('de-DE') + '/' + m.n.toLocaleString('de-DE')}</small></div>`; }).join('')}</div>`;
}
function claimSet() {
  if (!PR.missions.every(m => m.done)) return false;
  PR.set++; PR.mult = Math.min(20, PR.mult + 1); PR.missions = genMissions(PR.set); PR._pending = false; saveProg();
  if (window.BB && BB.earn) BB.earn(20 + PR.set * 5, 'Runner-Missionen geschafft');
  if (window.BB && PR.mult >= 20) BB.unlock('runner_x20');
  return true;
}
const preis = c => `${bild('gold')}${c.toLocaleString('de-DE')}`;
function menu(kind) {
  $('#ov').classList.remove('hide'); $('#ov').dataset.art = kind; document.body.classList.toggle('menue', kind === 'start'); document.body.classList.toggle('ende', kind === 'over');
  const box = $('#box'), rolle = box.scrollTop;
  if (kind === 'start') {
    const zeig = mtab === 'char' && vorschau ? vorschau : PR.char; Bild.heldWahl(zeig);
    const tabs = `<div class="mt" role="tablist">${[['play', 'Laufen'], ['up', 'Upgrades'], ['char', 'Kobolde']].map(([k, n]) => `<button role="tab" aria-selected="${mtab === k}" data-mt="${k}" class="${mtab === k ? 'on' : ''}">${n}</button>`).join('')}</div>`;
    let body = '';
    if (mtab === 'play') {
      body = `<button class="go" id="go">Losrennen</button><div class="multi"><b>×${PR.mult}</b><span>Punkte-Multiplikator<small>Schaff alle 3 Missionen für +1</small></span><span class="r">${best.toLocaleString('de-DE')}<small>Bestwert</small></span></div>${missionsHtml()}
        <details class="how"><summary>Steuerung</summary><div class="ctrl"><div><b>← →</b>Wischen: Spur wechseln</div><div><b>↑ oder Tippen</b>Springen</div><div><b>↓</b>Rutschen</div><div><b>PC</b>Pfeiltasten oder WASD</div></div></details>`;
    } else if (mtab === 'up') {
      body = Object.entries(UPG).map(([k, u]) => { const l = PR.up[k], c = UCOST[l], z = x => x.toLocaleString('de-DE'); return `<div class="shop">${bild(u.ico)}<span><b>${u.n}</b>${u.d}<small>${z(u.val(l))} ${u.unit}${l < 5 ? ` → <em>${z(u.val(l + 1))} ${u.unit}</em>` : ''}</small><span class="pips">${'<i class="on"></i>'.repeat(l)}${'<i></i>'.repeat(5 - l)}</span></span>${l < 5 ? `<button data-up="${k}" ${PR.bank < c ? 'disabled' : ''}>${preis(c)}</button>` : '<em class="max">Voll</em>'}</div>`; }).join('');
    } else {
      body = `<div class="kob">${Object.entries(CHARS).map(([k, c]) => `<button data-vs="${k}" class="${zeig === k ? 'sel' : ''} ${ownChar(k) ? '' : 'zu'}">${bild(c.bild)}<b>${c.n}</b>${PR.char === k ? '<i>dabei</i>' : ''}</button>`).join('')}</div>` + (() => { const c = CHARS[zeig], own = ownChar(zeig); return `<p class="wer"><b>${c.n}</b>${c.d}</p>${PR.char === zeig ? '<button class="go" id="go">Losrennen</button>' : own ? `<button class="go" data-ch="${zeig}">${c.n} nehmen</button>` : `<button class="go" data-buy="${zeig}" ${PR.bank < c.cost ? 'disabled' : ''}>${preis(c.cost)} freischalten</button>${PR.bank < c.cost ? `<p class="sub">Dir fehlen noch ${(c.cost - PR.bank).toLocaleString('de-DE')} Gold.</p>` : ''}`}`; })();
    }
    box.innerHTML = `${tabs}${body}<div class="fuss">${window.BB ? '<button class="link" id="bbB">Bestenliste</button>' : ''}</div>`;
    $('#bank').innerHTML = `${bild('gold')}<b>${PR.bank.toLocaleString('de-DE')}</b>`;
    if ($('#go')) $('#go').onclick = start;
    box.querySelectorAll('[data-mt]').forEach(b => b.onclick = () => { Ton.wach(); Ton.klick(); mtab = b.dataset.mt; vorschau = null; box.scrollTop = 0; menu('start'); });
    box.querySelectorAll('[data-up]').forEach(b => b.onclick = () => { const k = b.dataset.up, c = UCOST[PR.up[k]]; if (PR.bank >= c) { PR.bank -= c; PR.up[k]++; saveProg(); buzz(20); Ton.wach(); Ton.kraft(); jubel = 1; menu('start'); } });
    box.querySelectorAll('[data-vs]').forEach(b => b.onclick = () => { Ton.wach(); Ton.klick(); vorschau = b.dataset.vs; menueDreh = .35; menu('start'); });
    box.querySelectorAll('[data-ch]').forEach(b => b.onclick = () => { PR.char = b.dataset.ch; saveProg(); Ton.wach(); Ton.fertig(); jubel = 1.5; menu('start'); });
    box.querySelectorAll('[data-buy]').forEach(b => b.onclick = () => { const k = b.dataset.buy; if (PR.bank >= CHARS[k].cost) { PR.bank -= CHARS[k].cost; PR.chars[k] = 1; PR.char = k; saveProg(); buzz(30); Ton.wach(); Ton.fertig(); jubel = 2.5; menu('start'); } });
    box.scrollTop = rolle;
  } else if (kind === 'pause') {
    box.innerHTML = `<h2>Pause</h2>${missionsHtml()}<button class="go" id="go">Weiter</button><button class="go alt" id="quit">Aufgeben</button>`;
    $('#go').onclick = togglePause;
    $('#quit').onclick = () => { paused = false; G.over = true; gameOver(); };
  } else if (kind === 'over') {
    const sc = score(), rec = sc > best;
    if (rec) { best = sc; ls.set('kr_best', best); }
    PR.bank += G.coins;
    const setDone = claimSet();
    saveProg();
    if (window.BB) {
      BB.record('runner', sc, { c: G.coins, m: Math.floor(G.dist) });
      if (sc >= 1000) BB.unlock('runner_1000'); if (sc >= 5000) BB.unlock('runner_5000'); if (sc >= 20000) BB.unlock('runner_20k'); if (G.coins >= 100) BB.unlock('runner_gold');
      BB.stat('runner_coins', G.coins);
      if (BB.earn) BB.earn(Math.floor(G.coins / 4) + Math.floor(G.dist / 250), 'Schatzrenner');
    }
    box.innerHTML = `<h2>${rec ? 'Neuer Rekord!' : 'Erwischt!'}</h2>
      <div class="big">${sc.toLocaleString('de-DE')}</div><p class="sub">Punkte mit ×${setDone ? PR.mult - 1 : PR.mult}${rec ? '' : ` · Bestwert ${best.toLocaleString('de-DE')}`}</p>
      ${setDone ? `<div class="multi up"><b>×${PR.mult}</b><span>Alle Missionen geschafft!<small>Dein Multiplikator steigt. Neue Missionen warten.</small></span></div>` : ''}
      <div class="statsr"><div><b>${Math.floor(G.dist).toLocaleString('de-DE')} m</b><span>${WORLDS[G.world]}</span></div><div><b>${bild('gold')}${G.coins.toLocaleString('de-DE')}</b><span>Beutel: ${PR.bank.toLocaleString('de-DE')}</span></div></div>
      <div class="row"><button class="go alt" id="home">Menü</button><button class="go" id="go">Nochmal</button></div>${missionsHtml()}
      <div class="fuss">${window.BB ? '<button class="link" id="bbB">Bestenliste</button>' : ''}</div>`;
    $('#go').onclick = start; $('#home').onclick = () => { G = null; Bild.neu(); mtab = 'play'; menu('start'); }; box.scrollTop = 0;
  }
  if ($('#bbB')) $('#bbB').onclick = () => BB.open('board', 'runner');
  box.insertAdjacentHTML('beforeend', `${window.BB && BB.home ? BB.home() : '<a class="bb-home" href="../">Zur Startseite</a>'}`);
}
function start() { if (!bereit) return; Ton.wach(); paused = false; vorschau = null; Bild.heldWahl(PR.char); Bild.neu(); newGame(); hudAlt = '-'; hud(); hideMenu(); last = performance.now(); }
function gameOver() { if (!$('#ov').classList.contains('hide') && $('#box .big')) return; menu('over'); }
requestAnimationFrame(frame);
Bild.start(cv, PR.char, p => { $('#lade i').style.transform = `scaleX(${p})`; }).then(() => { bereit = true; last = performance.now(); $('#lade').classList.add('weg'); menu('start'); })
  .catch(e => { console.error(e); $('#lade').innerHTML = '<p>Das 3D-Bild konnte nicht laden. Prüf deine Verbindung und lade die Seite neu.</p><a class="go" href="">Neu laden</a>'; });
if (window.BB && BB.cloud && BB.loggedIn) BB.cloud.get('runner').then(c => { if (c && c.missions && (c.t || 0) > (PR.t || 0)) { PR = c; stand(); ls.set('kr_prog', PR); if (!G && bereit) menu('start'); } }).catch(() => {});
window.KR = { get G() { return G; }, get PR() { return PR; }, get bereit() { return bereit; }, saveProg, move, jump, slide, start, abheben, menu };
