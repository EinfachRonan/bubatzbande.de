/* KERKERZEIT – die eigene Spielmechanik jeder Klasse.
   Magier: Sternsplitter kreisen und werden zur Salve, Meteor, Sternenfall. Assassine: Stiche sammeln, Schattenschritt, im Rauch verschwinden.
   Kämpfer: Wut lädt sich auf bis zur Raserei, Löwensprung, Feuerwelle, Wirbelsturm. Tank: hinter dem Schild Wucht sammeln, Schildsturm, Erdbeben.
   kampf.js ruft die Funktionen über mech(name) auf; fehlt eine, passiert nichts Besonderes. */
'use strict';
(() => {
const V3 = THREE.Vector3, { S, rand, clamp, lerp, pick, IN } = KZ, TAU = Math.PI * 2, G = KZ.gegner, _a = new V3(), _b = new V3(), _c = new V3();
const { nach, treffe, vorne, sammeln, tat, heile, strahl } = IN, ui = () => KZ.ui, abstand = e => Math.hypot(e.x - S.x, e.z - S.z);
const betaeubt = (e, t) => { if (e.boss) return; e.pause = Math.max(e.pause, t); e.taumel = Math.max(e.taumel, t); e.an = null; };
/* Druckwelle um einen Punkt: Schaden, Stoß, Betäubung, Bodenring */
function welle(x, z, r, d, o = {}) { KZ.zeichen('ring', _a.set(x, 0, z), r, o.farbe || 0xffd27a, o.dauer || .5); KZ.beben(o.beben || .2); for (const e of sammeln(x, z, r)) { treffe(e, d, { stoss: o.stoss || 6, keinUlt: o.keinUlt, nah: o.nah, keinElement: o.keinElement }); if (!e.tot && o.starr) betaeubt(e, o.starr); } }

/* gewöhnlicher Vorstoß: S.m.zug = { x, z, v, t } schiebt den Helden */
const vorstoss = () => { const z = S.m.zug; if (z && z.t > 0) return [z.x * z.v, z.z * z.v, 60]; };
const glueh = (r, g, b, k = 1.4) => new THREE.MeshStandardMaterial({ color: new THREE.Color(r, g, b), emissive: new THREE.Color(r, g, b), emissiveIntensity: k, roughness: .3, metalness: 0 });
const kristallG = new THREE.OctahedronGeometry(.1).scale(1, 2, 1), blau = glueh(.12, .55, 1, 1.7), stern = glueh(1, .72, .3, 2);

/* ---------- Magier: Sternsplitter, Meteor, Sternenfall ---------- */
const KR = [], GL = [];
const magier = {
  start() { S.m = { n: 2, halb: 0, glanz: 0 }; },
  kraft: () => S.m.n >= 5 ? 1.15 : 1,
  traf(e, d, o) { const m = S.m; if (o.dot || o.splitter || m.n >= 5) return; m.halb += o.nah ? 1 : .5; if (m.halb >= 1) { m.halb = 0; m.n++; KLANG.ping(); if (m.n === 5) ui().ruf('Fünf Splitter!'); } },
  zwei(an) { if (an && !S.m.n && S.cd2 <= 0) { ui().ruf('Keine Splitter'); KLANG.nein(); return 1; } },
  zweiLos() { const m = S.m, n = m.n; m.n = 0; S.at = .45; tat('zwei', .12); for (let i = 0; i < n; i++) nach(.1 + i * .07, () => { const w = KZ.uniZeit.value * 1.8 + i / 5 * TAU, p = new V3(S.x + Math.sin(w) * .95, S.y + 1.35, S.z + Math.cos(w) * .95), z = IN.zielrichtung(p), k = new THREE.Mesh(kristallG, blau), h = new THREE.Group(); k.rotation.x = Math.PI / 2; k.scale.setScalar(1.3); h.add(k); KLANG.funkel(i); IN.schuss({ netz: h, p, v: z.v.multiplyScalar(24), ziel: z.b, dreht: 1, r: .16, l: 2.4, farbe: [1, 1, 1], frei: 1, spur: 'splitter', trifft: (e, q) => { KZ.funken(q, 14, { farbe: [.35, .8, 1], glut: 1, s: .08, l: .5, z: 3.4, k: 2.6 }); KLANG.frost(); if (e) treffe(e, 46 + n * 5, { stoss: 3, splitter: 1 }); for (const g of sammeln(q.x, q.z, 1.3)) if (g !== e) treffe(g, 24, { splitter: 1 }); } }); }); },
  /* Meteor: kommt vom Himmel, hinterlässt einen glühenden Kreis */
  skill() { const e = IN.naechster(13, .9), f = vorne(new V3()), w = e ? abstand(e) : 6, x = e ? e.x : S.x + f.x * w, z = e ? e.z : S.z + f.z * w; S.at = .5; tat('q', .24); KLANG.funkel(3); KZ.zeichen('warn', _a.set(x, 0, z), 3.2, 0xff8a3a, .62); nach(.24, () => meteor(x, z, { r: 3.2, d: 135, s: 1.5, glut: 1 })); },
  ult() {
    S.unv = 1.4; S.at = .8; const x = S.x, z = S.z, R = 10; nach(.4, () => { KLANG.frost(); KZ.beben(.3); KZ.zeichen('rune', _a.set(x, 0, z), R, 0x4ab8ff, 4.4); for (let i = 0; i < 22; i++) { const w = i / 22 * TAU; if (KZ.schussFrei(x + Math.sin(w) * R, z + Math.cos(w) * R)) KZ.kristallHoch(x + Math.sin(w) * R, z + Math.cos(w) * R, .8 + (i % 3) * .3, 4.2, [.12, .45, .9]); } for (const e of sammeln(x, z, R)) { treffe(e, 60, { keinUlt: 1, splitter: 1 }); e.eis = 4; if (!e.boss) betaeubt(e, 2); } });
    for (let i = 0; i < 18; i++) nach(.8 + i * .18, () => { const L = sammeln(x, z, R), e = L.length && i % 3 ? pick(L) : null, w = rand(0, TAU), r = Math.sqrt(Math.random()) * R * .85; meteor(e ? e.x + rand(-.4, .4) : x + Math.sin(w) * r, e ? e.z + rand(-.4, .4) : z + Math.cos(w) * r, { r: 2.5, d: 112, s: .95, ult: 1 }); }); nach(4.2, () => { S.m.n = 5; });
  },
  lauf(dt) { S.m.glanz = S.m.n / 5; for (let i = GL.length - 1; i >= 0; i--) { const s = GL[i]; s.l -= dt; s.t -= dt; if (Math.random() < dt * 22) KZ.funken(_a.set(s.x + rand(-2, 2), .1, s.z + rand(-2, 2)), 1, { farbe: [1, .5, .14], glut: 1, s: .11, l: .8, z: .2, g: -1.4, k: 2 }); if (s.t <= 0) { s.t = .4; for (const e of sammeln(s.x, s.z, s.r)) treffe(e, 14, { dot: 1, keinUlt: 1 }); } if (s.l <= 0) GL.splice(i, 1); } },
  hud: () => ({ n: S.m.n, von: 5, zeichen: 'kristall', text: S.m.n >= 5 ? 'Volle Ladung' : 'Sternsplitter', voll: S.m.n >= 5 })
};
const sternG = new THREE.IcosahedronGeometry(.34);
function meteor(x, z, o) {
  const h = new THREE.Group(), a = new THREE.Mesh(sternG, stern); a.scale.setScalar(o.s); h.add(a); const v = new V3(rand(-3, 3), -19, rand(-3, 3)), t = 9.5 / 19;
  IN.schuss({ netz: h, dreht: 1, p: new V3(x - v.x * t, 9.6, z - v.z * t), v, r: .3 * o.s, l: 2, farbe: [1, .72, .3], hell: 1, frei: 1, geist: 1, boden: 1, spur: 'feuer', aus: q => { KLANG.knall(); KLANG.beben(); KZ.beben(o.ult ? .16 : .32); KZ.zeichen('ring', _b.set(q.x, 0, q.z), o.r, 0xffa04a, .45); KZ.blitzlicht(_b.setY(1.2), 0xffb060, o.ult ? 3 : 6, .4, 14); KZ.funken(_b.setY(.3), o.ult ? 18 : 36, { farbe: [1, .66, .24], glut: 1, s: .11, l: .8, z: 4.6, hoch: 5, k: 2.2 }); KZ.flaeche(q.x, q.z, o.r, o.d, { stoss: 6, keinUlt: o.ult }); if (o.glut) { GL.push({ x: q.x, z: q.z, r: 3, l: 5, t: .3 }); KZ.zeichen('rune', _b.setY(0), 3, 0xff8a3a, 5); } } });
}
function kreisen() { const n = S.kl === 'magier' && !S.tot ? S.m.n : 0, t = KZ.uniZeit.value; for (let i = 0; i < Math.max(n, KR.length); i++) { let k = KR[i]; if (!k) { k = new THREE.Mesh(kristallG, blau); KZ.scene.add(k); KR.push(k); k.g = 0; } k.g = lerp(k.g, i < n ? 1 : 0, .2); k.visible = k.g > .05; const w = t * 1.8 + i / 5 * TAU; k.position.set(S.x + Math.sin(w) * .95, S.y + 1.35 + Math.sin(t * 2.6 + i * 2) * .12, S.z + Math.cos(w) * .95); k.rotation.y = t * 3; k.scale.setScalar(k.g); } }


/* ---------- Assassine: Stiche und Schatten ---------- */
const rauch = (x, z, n = 26) => KZ.funken(_a.set(x, .8, z), n, { farbe: [.16, .10, .18], s: .55, l: 1.3, z: 2, g: -.4, wachs: 1.3, k: .7, ry: 1.2, r: .4, b: 2 });
const hinter = e => Math.sin(e.dreh) * (S.x - e.x) + Math.cos(e.dreh) * (S.z - e.z) < -.15 * abstand(e);
const hinSpringen = e => { const w = e.dreh + Math.PI, r = e.r + .95; for (const a of [0, .6, -.6, 1.3, -1.3, 2.2, -2.2, Math.PI]) { const x = e.x + Math.sin(w + a) * r, z = e.z + Math.cos(w + a) * r; if (KZ.frei(x, z)) { S.x = x; S.z = z; S.yaw = Math.atan2(S.x - e.x, S.z - e.z); return 1; } } return 0; };
const assassine = {
  start() { S.m = { n: 0, glanz: 0 }; },
  kraft: () => S.unsicht > 0 ? 3 : 1,
  traf(e, d, o) { if (!o.nah || o.meuch) return; const h = hinter(e), m = S.m, v = m.n; m.n = Math.min(5, m.n + (h ? 2 : 1)); if (m.n === 5 && v < 5) { KLANG.ping(); } if (S.unsicht > 0) { ui().ruf('Aus dem Schatten!'); nach(0, () => { S.unsicht = 0; }); } },
  skill() { S.unsicht = 4; S.at = 0; KLANG.schatten(); KLANG.zisch(); rauch(S.x, S.z, 40); KZ.zeichen('ring', S.pos, 4, 0xff4ad0, .5); for (const e of sammeln(S.x, S.z, 4)) betaeubt(e, 1); for (const g of KZ.geschosse) if (!g.frei) g.ziel = null; tat('q', .1); },
  /* Schattenschritt: hinter das Ziel, alle Stiche auf einmal */
  zweiLos() { const e = IN.naechster(11, .9), m = S.m; if (!e) { ui().ruf('Kein Ziel'); KLANG.nein(); S.cd2 = .3; return; } const n = m.n; m.n = 0; rauch(S.x, S.z, 12); S.unv = .5; hinSpringen(e); rauch(S.x, S.z, 8); KLANG.schatten(); S.at = .4; tat('zwei', .08); treffe(e, 42 * (1 + n * .75), { nah: 1, meuch: 1, krit: n > 2, stoss: 2 }); S.unsicht = 0; if (n > 2) S.hs = .1; if (e.tot) { S.cd2 *= .3; m.n = Math.min(5, 1 + (n >> 1)); ui().ruf('Gemeuchelt!'); heile(S.hpm * .08); } },
  ult() { S.tanz = 2; S.unv = 2.1; S.at = 1.9; const x0 = S.x, z0 = S.z; for (let i = 0; i < 14; i++) nach(.2 + i * .115, () => { const L = sammeln(x0, z0, 11), e = L.length ? L[i % L.length] : null; tat(i % 2 ? 'h0' : 'h2', .05); if (e) { const a = new V3(S.x, 1.2, S.z); hinSpringen(e); strahl(a, new V3(S.x, 1.2, S.z), 0xff4ad0, .05); treffe(e, 105, { nah: 1, meuch: 1, keinUlt: 1, keinElement: 1 }); rauch(S.x, S.z, 5); } KLANG.schwung(1.4); for (let j = 0; j < 3; j++) { const w = rand(0, TAU), r = rand(1, 3); strahl(new V3(S.x + Math.sin(w) * r, rand(.4, 2.2), S.z + Math.cos(w) * r), new V3(S.x - Math.sin(w) * r, rand(.4, 2.2), S.z - Math.cos(w) * r), 0xffb0ee, .022); } }); nach(1.95, () => { if (KZ.frei(x0, z0) && Math.hypot(S.x - x0, S.z - z0) > 11) { S.x = x0; S.z = z0; } S.m.n = 5; }); },
  lauf(dt) { S.m.glanz = S.m.n / 5; if (S.unsicht > 0 && Math.random() < dt * 10) KZ.funken(_a.set(S.x, .4, S.z), 1, { farbe: [.18, .1, .2], s: .3, l: .8, z: .4, g: -.5, wachs: 1, k: .5 }); },
  hud: () => ({ n: S.m.n, von: 5, zeichen: 'dolch', text: S.unsicht > 0 ? 'Unsichtbar ' + Math.ceil(S.unsicht) : 'Stiche', voll: S.m.n >= 5 || S.unsicht > 0 })
};

/* ---------- Kämpfer: Wut und Raserei ---------- */
const kaempfer = {
  start() { S.m = { wut: 0, raserei: 0, ruhe: 0, glanz: 0, wirbel: 0 }; },
  kraft: () => S.m.raserei > 0 ? 1.35 : 1 + S.m.wut * .0015,
  wut(n) { const m = S.m; if (m.raserei > 0) return; m.wut = Math.min(100, m.wut + n); m.ruhe = 0; if (m.wut >= 100) { m.raserei = 8; ui().ruf('Raserei!'); KLANG.bruellen(1.2); KLANG.feuer(); KZ.blitzlicht(_a.set(S.x, 1.4, S.z), 0xff6a2a, 5, .5, 13); KZ.zeichen('ring', S.pos, 4, 0xff5a1e, .5); for (const e of sammeln(S.x, S.z, 4)) treffe(e, 30, { stoss: 7, keinElement: 1 }); } },
  traf(e, d, o) { if (o.dot || o.welle) return; if (S.m.raserei > 0) { heile(Math.min(6, d * .05)); e.brand = 3; e.brandD = Math.max(e.brandD || 0, 9 * IN.wuchs()); } else if (o.nah) kaempfer.wut(7); },
  /* Einstecken macht wütend */
  autsch(d) { kaempfer.wut(d * .7); },
  /* Löwensprung: hinein ins Getümmel, die Landung bebt */
  zweiLos() { const e = IN.naechster(11, .8), f = vorne(new V3()); let w = e ? clamp(abstand(e) - .6, 2, 9) : 6; if (e) f.set(e.x - S.x, 0, e.z - S.z).normalize(); const vy = 7.4, t = 2 * vy / 16.5; S.vy = vy; S.y = .02; S.m.satz = { x: f.x * w / t, z: f.z * w / t }; S.unv = Math.max(S.unv, .5); S.at = .2; KLANG.sprung(); KLANG.schwer(); tat('sprung', t); KZ.funken(_a.set(S.x, .15, S.z), 14, { farbe: [.4, .33, .26], s: .16, l: .6, z: 2.4, hoch: 2 }); },
  landung() { const m = S.m; if (!m.satz) return; m.satz = null; S.vx *= .2; S.vz *= .2; S.hs = .07; S.at = .25; KLANG.beben(); const f = vorne(_c), x = S.x + f.x * .9, z = S.z + f.z * .9; KZ.funken(_a.set(x, .1, z), 30, { farbe: [1, .5, .16], glut: 1, s: .12, l: .7, z: 4.4, hoch: 4, k: 2 }); KZ.kristallHoch(x, z, .5, .5, [1, .4, .08]); welle(x, z, 3.5, 105, { stoss: 7, starr: .9, farbe: 0xff8a3a, beben: .4, nah: 1 }); },
  fahrt(mx, mz) { const m = S.m; if (m.satz) return S.y > 0 ? [m.satz.x, m.satz.z, 30] : undefined; if (m.wirbel > 0) { const f = vorne(_c), k = 6.4; return [(mx || f.x * .5) * k, (mz || f.z * .5) * k, 12]; } },
  /* Feuerwelle: läuft über den Boden nach vorne */
  skill() { const e = IN.naechster(12, .8), f = vorne(new V3()); if (e) f.set(e.x - S.x, 0, e.z - S.z).normalize(); S.at = .55; tat('q', .2); const da = new Set(), x0 = S.x, z0 = S.z; nach(.2, () => { KLANG.feuer(); KLANG.schwer(); KZ.beben(.2); }); for (let i = 0; i < 9; i++) nach(.2 + i * .05, () => { const w = 1.4 + i * 1.15, b = 1 + i * .14; if (!KZ.schussFrei(x0 + f.x * w, z0 + f.z * w)) return; for (let k = -2; k <= 2; k++) { const x = x0 + f.x * w - f.z * k * b * .45, z = z0 + f.z * w + f.x * k * b * .45; KZ.funken(_a.set(x, .15, z), 4, { farbe: k ? [1, .34, .06] : [1, .7, .25], glut: 1, s: .22, l: .55, z: .7, hoch: 4.5, g: 1, k: 1.7 }); } KZ.blitzlicht(_a.set(x0 + f.x * w, .8, z0 + f.z * w), 0xff7a2a, 3, .25, 8); for (const g of sammeln(x0 + f.x * w, z0 + f.z * w, b + .4)) if (!da.has(g)) { da.add(g); treffe(g, 92, { stoss: 5 }); if (!g.tot) { g.brand = 4; g.brandD = Math.max(g.brandD || 0, 12 * IN.wuchs()); } } }); },
  ult() { const m = S.m; m.wirbel = 3.6; m.wt = 0; S.unv = 3.6; S.at = 3.5; tat('wirbel', .1); KLANG.bruellen(1.1); },
  lauf(dt) {
    const m = S.m, f = KZ.held.f; if (m.raserei > 0) { m.raserei -= dt; m.wut = m.raserei / 8 * 100; if (m.raserei <= 0) m.wut = 0; } else if ((m.ruhe += dt) > 5) m.wut = Math.max(0, m.wut - dt * 8); m.glanz = m.raserei > 0 ? 1 : m.wut / 260;
    if ((m.raserei > 0 || m.wirbel > 0) && f && f.k.gripR && Math.random() < dt * 45) KZ.funken(_a.set(0, -rand(.2, 1.4), 0).applyMatrix4(f.k.gripR.matrixWorld).setY(rand(.7, 1.7) + S.y), 1, { farbe: [1, .42, .1], glut: 1, s: .13, l: .5, z: .4, g: -1.6, k: 2.2 });
    if (m.wirbel > 0) { m.wirbel -= dt; m.wt -= dt; if (m.wt <= 0) { m.wt = .24; KLANG.schwer(); KZ.zeichen('ring', S.pos, 3.8, 0xff7a2a, .35); KZ.beben(.1); KZ.funken(_a.set(S.x, .3, S.z), 14, { farbe: [1, .46, .12], glut: 1, s: .15, l: .6, z: 5, hoch: 2, k: 1.8 }); for (const e of sammeln(S.x, S.z, 3.8)) { treffe(e, 62, { stoss: 3, keinUlt: 1, keinElement: 1 }); if (!e.boss) { e.sx = (S.x - e.x) * 1.4; e.sz = (S.z - e.z) * 1.4; } } heile(S.hpm * .012); } if (m.wirbel <= 0) { m.wirbel = 0; welle(S.x, S.z, 5, 190, { stoss: 10, starr: 1.2, farbe: 0xff8a3a, beben: .4, keinUlt: 1 }); KLANG.beben(); } }
  },
  hud() { const m = S.m; return { v: m.wut / 100, text: m.raserei > 0 ? 'Raserei!' : 'Wut', voll: m.raserei > 0 }; }
};

/* ---------- Tank: Schild und Wucht ---------- */
const laden = n => { const v = S.m.res; S.m.res = Math.min(100, v + n); if (v < 100 && S.m.res >= 100) { KLANG.ping(); ui().ruf('Volle Wucht!'); } };
/* Schildstoß: die gesammelte Wucht läuft als Bodenwelle nach vorne */
function schildstoss(res) {
  const f = vorne(new V3()), n = 3 + (res / 22 | 0), da = new Set(), x0 = S.x, z0 = S.z; S.at = .45; S.hs = .05; tat('stoss', .08); KLANG.schwer(); KLANG.beben(); KZ.beben(.15 + res * .003); KZ.blitzlicht(_a.set(S.x, 1.4, S.z), 0x6dff7a, 1.5 + res * .04, .45, 13);
  for (let i = 0; i < n; i++) nach(.08 + i * .08, () => { const w = 1.6 + i * 1.7, r = 1.7 + i * .28, x = x0 + f.x * w, z = z0 + f.z * w; if (!KZ.schussFrei(x, z)) return; for (const k of [-.5, .5]) KZ.kristallHoch(x - f.z * k * r, z + f.x * k * r, .45 + i * .08, .7, [.12, .7, .2]); KZ.zeichen('ring', _a.set(x, 0, z), r, 0x6dff7a, .4); KLANG.hieb(); for (const e of sammeln(x, z, r)) if (!da.has(e)) { da.add(e); treffe(e, 40 + res * 2.1, { stoss: 6 + res * .06, schild: 1 }); betaeubt(e, .7 + res * .014); } });
}
const tank = {
  start() { S.m = { res: 0, glanz: 0 }; },
  traf(e, d, o) { if (o.nah && !o.schild) laden(5); },
  zwei(an) {
    if (an && !S.block && S.st > 10 && !(S.m.zug && S.m.zug.t > 0) && !(S.unv > .6)) { S.block = 1; S.blockT = 0; S.at = 0; KLANG.panzer(); tat('schild', .08); }
    else if (!an && S.block) { S.block = 0; const r = S.m.res; if (r >= 20) { S.m.res = 0; schildstoss(r); } } return 1;
  },
  /* Von vorne hält der Schild fast alles, im letzten Moment gehoben wirft er den Angreifer zurück */
  autsch(d, von) {
    if (!S.block) return; const f = vorne(_c); let vor = 1; if (von) { const dx = von.x - S.x, dz = von.z - S.z, l = Math.hypot(dx, dz) || 1; vor = (dx * f.x + dz * f.z) / l > -.1; } if (!vor) { laden(d * .5); return; } _b.set(S.x + f.x * .8, 1.2, S.z + f.z * .8);
    if (S.blockT < .26) { laden(d * 1.6 + 26); KLANG.parade(); KLANG.ping(); KZ.blitzlicht(_b, 0xb0ffb0, 4, .3); KZ.funken(_b, 22, { farbe: [.6, 1, .5], glut: 1, s: .04, l: .45, z: 5, k: 4 }); ui().ruf('Pariert!'); S.ult = Math.min(100, S.ult + 8); S.hs = .1; if (von && von.f) betaeubt(von, 1.8); return false; }
    laden(d * 1.15 + 4); S.st = Math.max(0, S.st - d * .42 - 3); KLANG.block(); KZ.beben(.1); KZ.funken(_b, 9, { farbe: [1, .8, .4], glut: 1, s: .035, l: .35, z: 4, k: 4 }); if (S.st <= 0) { tank.zwei(false); ui().ruf('Schild unten!'); } d *= .1; return d < 2 ? false : d;
  },
  /* Schildsturm: rennt los und schiebt alles vor sich her */
  skill() { S.block = 0; const e = IN.naechster(11, .7), f = vorne(new V3()); if (e) f.set(e.x - S.x, 0, e.z - S.z).normalize(); S.m.zug = { x: f.x, z: f.z, v: 15, t: .62, da: new Set() }; S.at = .7; S.unv = Math.max(S.unv, .65); KLANG.panzer(); KLANG.schwer(); tat('sturm', .08); },
  fahrt: vorstoss,
  lauf(dt) {
    const m = S.m, z = m.zug; m.glanz = m.res / 100; if (S.block) { S.st = Math.max(0, S.st - dt * 7); if (S.st <= 0) tank.zwei(false); } else if (S.letzt > 6 && !S.kampf) m.res = Math.max(0, m.res - dt * 4);
    if (!z || !(z.t > 0)) return; z.t -= dt; if (Math.random() < dt * 40) KZ.funken(_a.set(S.x, .1, S.z), 2, { farbe: [.42, .37, .32], s: .24, l: .6, z: 1, hoch: 1.6, k: .8 });
    const x = S.x + z.x * 1.1, y = S.z + z.z * 1.1; for (const e of sammeln(x, y, 1.6)) { if (!z.da.has(e)) { z.da.add(e); treffe(e, 74, { nah: 1, schild: 1 }); betaeubt(e, 1.3); laden(8); S.hs = .04; KLANG.block(); KZ.beben(.14); } if (!e.boss && !e.tot) { e.sx = z.x * 14; e.sz = z.z * 14; } }
    if (z.t <= 0) { S.vx *= .3; S.vz *= .3; if (z.da.size) welle(x, y, 3, 55, { stoss: 9, starr: .8, farbe: 0x6dff7a, beben: .3 }); }
  },
  sprung: () => 5,
  /* Erdbeben: drei Stampfer, jeder größer als der letzte */
  ult() { S.block = 0; S.unv = 2.6; S.at = 2.4; for (let i = 0; i < 3; i++) nach(i * .72, () => { tat('ult', .4); nach(.4, () => { const r = 5 + i * 2.4; KLANG.beben(); KLANG.knall(); KLANG.schwer(); S.hs = .06; KZ.blitzlicht(_a.set(S.x, 1.6, S.z), 0x7dff8a, 7, .5, r * 2.4); for (let q = 0; q < 2; q++) nach(q * .1, () => KZ.reif(_a.set(S.x, .4 + q * .7, S.z), r, .5, 0, [.8, 3, 1])); const N = 9 + i * 5; for (let k = 0; k < N; k++) { const w = k / N * TAU + i, a = r * (.55 + .35 * (k % 2)); if (KZ.schussFrei(S.x + Math.sin(w) * a, S.z + Math.cos(w) * a)) KZ.kristallHoch(S.x + Math.sin(w) * a, S.z + Math.cos(w) * a, .6 + (k % 3) * .22 + i * .14, 1.1, [.12, .7, .2]); } welle(S.x, S.z, r, 130 + i * 70, { stoss: 9, starr: 1.4, farbe: 0x6dff7a, beben: .5, keinUlt: 1 }); heile(S.hpm * .07); }); }); },
  hud() { return { v: S.m.res / 100, text: 'Wucht', voll: S.m.res >= 100, marke: .2 }; }
};

KZ.MECHANIK = { tank, kaempfer, assassine, magier };
/* frischer Druck auf Angriff (Maus oder Knopf): kurz merken, damit kein Tippen verloren geht */
KZ.druck = () => { S.frisch = .2; };
KZ.mechanikLauf = () => { kreisen(); };
KZ.mechanikWeg = () => { for (const k of KR) k.visible = false; GL.length = 0; S.m = {}; S.lahm = 1; S.block = 0; S.rolle = 0; S.unsicht = 0; };
})();
