/* KERKERZEIT – die eigene Spielmechanik jedes Helden.
   Artur: Schärfe heizt den Spieß an. Mollymann: Kristalle kreisen und werden zu Geschossen. Fokuhilamann: Schläge aufladen, Hammer werfen.
   Nille: Stiche sammeln, im Rauch verschwinden. Vesper: Mondmale setzen und platzen lassen, gleiten. Cantor: Sternenring, im richtigen Moment schießen.
   Torvald: im Panzer Schaden als Wucht sammeln, rollen. Grumm: Zunge, schlucken, ausspucken, bebende Landungen.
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
const kristallG = new THREE.OctahedronGeometry(.1).scale(1, 2, 1), violett = glueh(.5, .2, 1, 1.6);

/* ---------- Artur: Schärfe ---------- */
const SO = []; let fleischG; const fleisch = () => { if (!fleischG) { fleischG = new THREE.Group(); const m = (c, r) => new THREE.MeshStandardMaterial({ color: c, roughness: r }), a = new THREE.CylinderGeometry(.42, .3, .95, 11, 5), p = a.attributes.position; for (let i = 0; i < p.count; i++) { const k = 1 + .13 * Math.sin(i * 2.7) + .08 * Math.sin(p.getY(i) * 23); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); } a.computeVertexNormals(); const g = new THREE.Mesh(a, m(0x8a4420, .62)), r = new THREE.Mesh(new THREE.TorusGeometry(.4, .06, 6, 16).rotateX(1.57), m(0x5fae2e, .5)), t = new THREE.Mesh(new THREE.TorusGeometry(.37, .05, 6, 16).rotateX(1.57), m(0xd2362a, .4)), s = new THREE.Mesh(new THREE.CylinderGeometry(.045, .02, 1.7, 7), m(0xd8dce2, .3)); r.position.y = .2; t.position.y = -.16; fleischG.add(g, r, t, s); } return fleischG.clone(); };
const artur = {
  start() { S.m = { scharf: 0, brenn: 0, glanz: 0 }; },
  kraft: () => S.m.brenn > 0 ? 1.3 : 1,
  traf(e, d, o) { const m = S.m; if (o.dot || o.sosse) return; if (m.brenn > 0) { e.brand = 3; e.brandD = Math.max(e.brandD || 0, 9 * IN.wuchs()); return; } if (!o.nah) return; m.scharf = Math.min(100, m.scharf + 8); m.ruhe = 0; if (m.scharf >= 100) { m.brenn = 8; ui().ruf('Extra scharf!'); KLANG.feuer(); KZ.blitzlicht(_a.set(S.x, 1.4, S.z), 0xff6a2a, 4, .5, 12); KZ.zeichen('ring', S.pos, 3.4, 0xff5a1e, .5); } },
  zweiLos() { const e = IN.naechster(9, .7), f = vorne(new V3()); if (e) f.set(e.x - S.x, 0, e.z - S.z).normalize(); S.m.zug = { x: f.x, z: f.z, v: 20, t: .34, da: new Set() }; S.at = .42; S.unv = Math.max(S.unv, .4); tat('zwei', .12); KLANG.schwer(); },
  skill() { const e = IN.naechster(11, .9), f = vorne(new V3()), w = e ? abstand(e) : 5, x = e ? e.x : S.x + f.x * w, z = e ? e.z : S.z + f.z * w; S.at = .4; tat('q', .16); KLANG.spuck(); nach(.16, () => { const p = IN.handPunkt(new V3()), T = .5; IN.schuss({ p, v: new V3((x - p.x) / T, 3.4, (z - p.z) / T), g: 17, r: .2, l: 3, farbe: [1, .22, .05], hell: 1.6, frei: 1, geist: 1, spur: 'feuer', trifft: (t, q) => { KLANG.matsch(); KLANG.zisch(); KZ.funken(q, 26, { farbe: [1, .3, .06], glut: 1, s: .12, l: .7, z: 3.4, hoch: 3, k: 1.8 }); SO.push({ x: q.x, z: q.z, r: 3, l: 6.5, t: 0 }); KZ.zeichen('rune', _b.set(q.x, 0, q.z), 3, 0xff4a1a, 6.5); } }); }); },
  fahrt: vorstoss,
  lauf(dt) {
    const m = S.m, z = m.zug; if (m.brenn > 0) { m.brenn -= dt; m.scharf = m.brenn / 8 * 100; if (Math.random() < dt * 40 && KZ.held.f && KZ.held.f.k.gripR) { const f = KZ.held.f; KZ.funken(_a.set(0, -rand(.1, 1), 0).applyMatrix4(f.k.gripR.matrixWorld).setY(rand(.8, 1.6) + S.y), 1, { farbe: [1, .42, .1], glut: 1, s: .13, l: .5, z: .4, g: -1.6, k: 2.2 }); } } else if ((m.ruhe += dt) > 5) m.scharf = Math.max(0, m.scharf - dt * 9); m.glanz = m.brenn > 0 ? 1 : m.scharf / 260;
    if (z && z.t > 0) { z.t -= dt; for (const e of sammeln(S.x, S.z, 1.5)) if (!z.da.has(e)) { z.da.add(e); treffe(e, 72, { nah: 1, stoss: 7 }); S.hs = .04; } KZ.funken(_a.set(S.x, .3, S.z), 2, { farbe: [1, .5, .15], glut: 1, s: .1, l: .4, z: 1, k: 1.8 }); }
  },
  ult() { S.unv = 1.2; S.at = .7; for (let i = 0; i < 16; i++) nach(.45 + i * .17, () => { const L = sammeln(S.x, S.z, 13), e = L.length ? pick(L) : null, x = e ? e.x + rand(-.5, .5) : S.x + rand(-7, 7), z = e ? e.z + rand(-.5, .5) : S.z + rand(-7, 7), n = fleisch(); n.rotation.set(rand(-.5, .5), rand(0, 6), rand(-.5, .5)); n.scale.setScalar(1.25); IN.schuss({ netz: n, p: new V3(x, 8.2, z), v: new V3(0, -15, 0), r: .4, l: 2, farbe: [1, 1, 1], frei: 1, geist: 1, boden: 1, spur: 'feuer', aus: q => { KLANG.matsch(); KLANG.beben(); KZ.beben(.2); KZ.zeichen('ring', _b.set(q.x, 0, q.z), 2.8, 0xff7a2a, .4); KZ.funken(_b.setY(.4), 26, { farbe: [.5, .22, .08], s: .16, l: .9, z: 4, hoch: 5 }); KZ.funken(_b, 8, { farbe: [.3, .6, .12], s: .12, l: 1, z: 3, hoch: 5 }); KZ.flaeche(q.x, q.z, 2.7, 120, { stoss: 6, keinUlt: 1 }); if (Math.hypot(q.x - S.x, q.z - S.z) < 3) heile(S.hpm * .03); } }); }); },
  hud() { const m = S.m; return { v: m.scharf / 100, text: m.brenn > 0 ? 'Extra scharf!' : 'Schärfe', voll: m.brenn > 0 }; }
};
function sossen(dt) { for (let i = SO.length - 1; i >= 0; i--) { const s = SO[i]; s.l -= dt; s.t -= dt; if (Math.random() < dt * 22) KZ.funken(_a.set(s.x + rand(-2, 2), .1, s.z + rand(-2, 2)), 1, { farbe: [1, .3, .06], glut: 1, s: .12, l: .8, z: .2, g: -1.4, k: 1.8 }); if (s.t <= 0) { s.t = .4; for (const e of sammeln(s.x, s.z, s.r)) { treffe(e, 13, { dot: 1, sosse: 1, keinUlt: 1 }); e.eis = Math.max(e.eis, .6); } } if (s.l <= 0) SO.splice(i, 1); } }

/* ---------- Mollymann: kreisende Kristalle ---------- */
const KR = []; let prisma;
const molly = {
  start() { S.m = { n: 2, halb: 0, glanz: 0, pr: 0 }; },
  kraft: () => S.m.n >= 5 ? 1.15 : 1,
  traf(e, d, o) { const m = S.m; if (o.dot || o.splitter || m.n >= 5) return; m.halb += o.nah ? 1 : .5; if (m.halb >= 1) { m.halb = 0; m.n++; KLANG.ping(); if (m.n === 5) ui().ruf('Fünf Kristalle!'); } },
  zwei(an) { if (an && !S.m.n && S.cd2 <= 0) { ui().ruf('Keine Kristalle'); KLANG.nein(); return 1; } },
  zweiLos() { const m = S.m, n = m.n; m.n = 0; S.at = .45; tat('zwei', .12); for (let i = 0; i < n; i++) nach(.1 + i * .07, () => { const w = KZ.uniZeit.value * 1.8 + i / 5 * TAU, p = new V3(S.x + Math.sin(w) * .95, S.y + 1.35, S.z + Math.cos(w) * .95), z = IN.zielrichtung(p), k = new THREE.Mesh(kristallG, violett), h = new THREE.Group(); k.rotation.x = Math.PI / 2; k.scale.setScalar(1.3); h.add(k); KLANG.funkel(i); IN.schuss({ netz: h, p, v: z.v.multiplyScalar(24), ziel: z.b, dreht: 1, r: .16, l: 2.4, farbe: [1, 1, 1], frei: 1, spur: 'splitter', trifft: (e, q) => { KZ.funken(q, 14, { farbe: [.7, .4, 1], glut: 1, s: .08, l: .5, z: 3.4, k: 2.6 }); KLANG.frost(); if (e) treffe(e, 46 + n * 5, { stoss: 3, splitter: 1 }); for (const g of sammeln(q.x, q.z, 1.3)) if (g !== e) treffe(g, 24, { splitter: 1 }); } }); }); },
  skill() { const f = vorne(new V3()); let x = S.x, z = S.z; for (let i = 0; i < 8; i++) { if (!KZ.frei(x + f.x * .4, z + f.z * .4)) break; x += f.x * .4; z += f.z * .4; } S.at = .5; tat('q', .24); nach(.24, () => { if (!prisma) { prisma = KZ.netz(KZ.teile, 'kristall', KZ.uni()); KZ.scene.add(prisma); } S.m.pr = 10; S.m.px = x; S.m.pz = z; S.m.pt = .3; S.m.p0 = 0; KLANG.frost(); KZ.zeichen('rune', _a.set(x, 0, z), 1.6, 0xb56cff, 10); KZ.blitzlicht(_a.setY(1.4), 0xb56cff, 4, .6, 10); }); },
  ult() {
    S.unv = 1.4; S.at = .8; const x = S.x, z = S.z, R = 9; nach(.4, () => { KLANG.frost(); KZ.beben(.3); KZ.zeichen('rune', _a.set(x, 0, z), R, 0xb56cff, 3); for (let i = 0; i < 26; i++) { const w = i / 26 * TAU, r = i % 2 ? R : R * .62; if (KZ.schussFrei(x + Math.sin(w) * r, z + Math.cos(w) * r)) KZ.kristallHoch(x + Math.sin(w) * r, z + Math.cos(w) * r, .9 + (i % 3) * .3, 2.9, [.35, .15, .8]); } for (const e of sammeln(x, z, R)) { treffe(e, 80, { keinUlt: 1, splitter: 1 }); e.eis = 3; if (!e.boss) { e.pause = 2.6; e.an = null; e.taumel = 2.6; } } });
    nach(2.8, () => { KLANG.knall(); KLANG.frost(); KZ.beben(.5); KZ.blitzlicht(_a.set(x, 2, z), 0xc88cff, 8, .7, 24); for (let i = 0; i < 3; i++) KZ.reif(_a.set(x, .5 + i, z), R * (1 - i * .15), .5, 0, [1.8, .8, 3.4]); for (let i = 0; i < 60; i++) { const w = rand(0, TAU), r = rand(0, R); KZ.funken(_a.set(x + Math.sin(w) * r, rand(.3, 2.4), z + Math.cos(w) * r), 1, { farbe: [.75, .5, 1], glut: 1, s: .13, l: .9, z: 4, k: 2.4 }); } for (const e of sammeln(x, z, R + 1)) treffe(e, 340, { stoss: 8, keinUlt: 1, splitter: 1 }); S.m.n = 5; });
  },
  lauf(dt) {
    const m = S.m, t = KZ.uniZeit.value; m.glanz = m.n / 5; if (m.pr > 0) { m.pr -= dt; m.pt -= dt; m.p0 = Math.min(1, m.p0 + dt * 4); prisma.visible = true; prisma.position.set(m.px, .55 + Math.sin(t * 2) * .12, m.pz); prisma.rotation.y = t * 2.4; prisma.scale.setScalar(1.5 * m.p0 * Math.min(1, m.pr * 3)); prisma.userData.u.uFlash.value.setRGB(.5, .22, 1).multiplyScalar(.7 + .3 * Math.sin(t * 7)); if (m.pt <= 0) { let b = null, bd = 11; for (const e of G) if (!e.tot && (e.zust === 'jagd' || Math.hypot(e.x - m.px, e.z - m.pz) < 6)) { const d = Math.hypot(e.x - m.px, e.z - m.pz); if (d < bd && KZ.sichtFrei({ x: m.px, z: m.pz }, e)) { bd = d; b = e; } } m.pt = b ? .5 : .15; if (b) { strahl(new V3(m.px, 1.5, m.pz), new V3(b.x, b.hoehe * .6, b.z), 0xc08aff, .045); KLANG.ping(); treffe(b, 27, {}); } } } else if (prisma) prisma.visible = false;
  },
  hud: () => ({ n: S.m.n, von: 5, zeichen: 'kristall', text: S.m.n >= 5 ? 'Volle Ladung' : 'Kristalle', voll: S.m.n >= 5 })
};
function kreisen() { const n = S.kl === 'mollymann' && !S.tot ? S.m.n : 0, t = KZ.uniZeit.value; for (let i = 0; i < Math.max(n, KR.length); i++) { let k = KR[i]; if (!k) { k = new THREE.Mesh(kristallG, violett); KZ.scene.add(k); KR.push(k); k.g = 0; } k.g = lerp(k.g, i < n ? 1 : 0, .2); k.visible = k.g > .05; const w = t * 1.8 + i / 5 * TAU; k.position.set(S.x + Math.sin(w) * .95, S.y + 1.35 + Math.sin(t * 2.6 + i * 2) * .12, S.z + Math.cos(w) * .95); k.rotation.y = t * 3; k.scale.setScalar(k.g); } }

/* ---------- Fokuhilamann: Schmiedeschlag und Hammerwurf ---------- */
let hammer; const hammerBau = () => { hammer = new THREE.Group(); const s = new THREE.MeshStandardMaterial({ color: 0x5a5f68, roughness: .42, metalness: .7 }), b = new THREE.MeshStandardMaterial({ color: 0xb06a2c, roughness: .36, metalness: .7 }), h = new THREE.MeshStandardMaterial({ color: 0x4a2f1c, roughness: .8 }), M = (g, m, x, y, z) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = true; hammer.add(o); }; M(new THREE.BoxGeometry(.66, .36, .36), s, 0, .4, 0); for (const x of [-.33, .33]) M(new THREE.BoxGeometry(.09, .43, .43), b, x, .4, 0); M(new THREE.CylinderGeometry(.045, .055, 1.05, 9), h, 0, -.15, 0); M(new THREE.OctahedronGeometry(.13), glueh(1, .55, .15, 2), 0, .4, .2); KZ.scene.add(hammer); };
const VOLL = 1.05, MAXL = 1.7, waffeWeg = w => { const f = KZ.held.f; if (f && f.k.gripR) f.k.gripR.scale.setScalar(w ? .001 : 1); };
const foku = {
  start() { S.m = { lad: -1, hitze: 0, ht: 0, glanz: 0, wurf: null, wirbel: 0 }; waffeWeg(0); },
  kraft: () => 1 + S.m.hitze * .12,
  angriff() { if (S.m.wurf) return (s) => { for (const e of sammeln(S.x, S.z, 2.2)) if (IN.imWinkel(e, 1, 2.2)) treffe(e, 22, { nah: 1, stoss: 3 }); return true; }; },
  zwei(an) {
    const m = S.m; if (an) { if (m.lad < 0 && S.at <= .1 && S.cd2 <= 0 && !m.wurf && !(m.wirbel > 0)) { m.lad = 0; m.kling = 0; tat('aushol', .3); KLANG.schwung(.6); } return 1; }
    if (m.lad < 0) return 1; const l = m.lad; m.lad = -1; S.lahm = 1; if (l < .18) { S.cd2 = .2; S.cd2m = .2; KZ.held.f.clip = null; return 1; }
    const k = Math.min(1, l / VOLL), gut = l >= VOLL - .12 && l < VOLL + .24, f = vorne(new V3()), x = S.x + f.x * 1.9, z = S.z + f.z * 1.9; S.at = .55; S.cd2 = S.cd2m = 1.1 * IN.cdk(); tat('zwei', .13);
    nach(.13, () => { const r = 2 + k * 1.7 + (gut ? .9 : 0); if (gut) { m.hitze = Math.min(3, m.hitze + 1); m.ht = 12; ui().ruf(m.hitze === 3 ? 'Weißglut!' : 'Perfekt!'); KLANG.amboss1(); KZ.blitzlicht(_b.set(x, 1, z), 0xffc060, 6, .45, 15); KZ.reif(_b.setY(.5), r * 1.1, .4); } else KLANG.schwer(); KLANG.beben(); S.hs = .06; KZ.funken(_b.set(x, .2, z), 18 + k * 26, { farbe: gut ? [1, .7, .25] : [.36, .31, .25], glut: gut, s: .13, l: .8, z: 4, hoch: 5, k: gut ? 2.4 : 1 }); welle(x, z, r, (55 + 135 * k) * (gut ? 1.55 : 1), { stoss: 5 + k * 5, starr: .5 + k * .9, farbe: 0xffa04a, beben: .2 + k * .25, nah: 1 }); }); return 1;
  },
  skill() { const m = S.m; if (m.wurf || m.wirbel > 0) return 0; m.lad = -1; S.lahm = 1; const e = IN.naechster(13, .7), f = vorne(new V3()); if (e) f.set(e.x - S.x, 0, e.z - S.z).normalize(); S.at = .4; tat('q', .16); nach(.16, () => { if (!hammer) hammerBau(); m.wurf = { t: 0, x: S.x, z: S.z, fx: f.x, fz: f.z, w: e ? clamp(abstand(e) + 2.5, 5, 13) : 10, da: new Map() }; waffeWeg(1); KLANG.schwer(); }); },
  ult() { const m = S.m; m.lad = -1; S.lahm = 1; m.wirbel = 3.4; m.wt = 0; S.unv = 3.4; S.at = 3.3; tat('wirbel', .1); },
  fahrt(mx, mz) { if (S.m.wirbel > 0) { const f = KZ.IN.vorne(_c), k = 6.2; return [(mx || f.x * .5) * k, (mz || f.z * .5) * k, 12]; } },
  lauf(dt) {
    const m = S.m, t = KZ.uniZeit.value; if (m.lad >= 0) { m.lad += dt; S.lahm = .42; if (!m.kling && m.lad >= VOLL - .1) { m.kling = 1; KLANG.ping(); KZ.blitzlicht(_a.set(S.x, 2.3, S.z), 0xffc060, 3, .3, 8); } if (Math.random() < dt * 30 * m.lad) KZ.funken(_a.set(S.x + rand(-.4, .4), 2.3, S.z + rand(-.4, .4)), 1, { farbe: [1, .6, .2], glut: 1, s: .07, l: .5, z: .8, k: 2.4 }); if (m.lad > MAXL || S.tot) foku.zwei(false); }
    if (m.hitze && (m.ht -= dt) <= 0) { m.hitze--; m.ht = 5; } m.glanz = m.hitze / 3 + (m.lad >= 0 ? Math.min(1, m.lad) * .8 : 0);
    const w = m.wurf; if (w) { w.t += dt; const D = .95, k = w.t / D, zur = k > .5, q = Math.sin(Math.min(1, k) * Math.PI); let x = w.x + w.fx * w.w * q, z = w.z + w.fz * w.w * q; if (zur) { const u = (k - .5) * 2; x = lerp(x, S.x, u); z = lerp(z, S.z, u); } if (!zur && !KZ.schussFrei(x, z)) { w.t = D - w.t; KLANG.block(); KZ.beben(.12); } hammer.visible = true; hammer.position.set(x, 1.15, z); hammer.rotation.set(0, t * 22, Math.PI / 2, 'YXZ'); for (const e of sammeln(x, z, 1.05)) if (w.da.get(e) !== zur) { w.da.set(e, zur); treffe(e, 78, { stoss: 5 }); betaeubt(e, .7); KLANG.schwer(); } if (Math.random() < dt * 40) KZ.funken(_a.set(x, 1.1, z), 1, { farbe: [1, .6, .2], glut: 1, s: .1, l: .4, z: .4, k: 2 }); if (k >= 1) { m.wurf = null; hammer.visible = false; waffeWeg(0); KLANG.block(); } } else if (hammer) hammer.visible = false;
    if (m.wirbel > 0) { m.wirbel -= dt; m.wt -= dt; if (m.wt <= 0) { m.wt = .24; KLANG.schwer(); KZ.zeichen('ring', S.pos, 3.6, 0xff9a3a, .35); KZ.beben(.1); KZ.funken(_a.set(S.x, .2, S.z), 10, { farbe: [.4, .34, .26], s: .2, l: .7, z: 5, hoch: 1.6 }); for (const e of sammeln(S.x, S.z, 3.6)) { treffe(e, 62, { stoss: 3, keinUlt: 1, keinElement: 1 }); if (!e.boss) { e.sx = (S.x - e.x) * 1.4; e.sz = (S.z - e.z) * 1.4; } } heile(S.hpm * .015); } if (m.wirbel <= 0) { m.wirbel = 0; welle(S.x, S.z, 5, 190, { stoss: 10, starr: 1.2, farbe: 0xffa04a, beben: .4, keinUlt: 1 }); KLANG.beben(); } }
  },
  hud() { const m = S.m; return m.lad >= 0 ? { v: Math.min(1, m.lad / MAXL), marke: VOLL / MAXL, text: Math.abs(m.lad - VOLL - .06) < .18 ? 'Jetzt!' : 'Aufladen', voll: Math.abs(m.lad - VOLL - .06) < .18 } : { n: m.hitze, von: 3, zeichen: 'flamme', text: m.hitze === 3 ? 'Weißglut' : 'Hitze', voll: m.hitze === 3 }; }
};

/* ---------- Nille: Stiche und Schatten ---------- */
const rauch = (x, z, n = 26) => KZ.funken(_a.set(x, .8, z), n, { farbe: [.1, .17, .17], s: .55, l: 1.3, z: 2, g: -.4, wachs: 1.3, k: .7, ry: 1.2, r: .4, b: 2 });
const hinter = e => Math.sin(e.dreh) * (S.x - e.x) + Math.cos(e.dreh) * (S.z - e.z) < -.15 * abstand(e);
const hinSpringen = e => { const w = e.dreh + Math.PI, r = e.r + .95; for (const a of [0, .6, -.6, 1.3, -1.3, 2.2, -2.2, Math.PI]) { const x = e.x + Math.sin(w + a) * r, z = e.z + Math.cos(w + a) * r; if (KZ.frei(x, z)) { S.x = x; S.z = z; S.yaw = Math.atan2(S.x - e.x, S.z - e.z); return 1; } } return 0; };
const nille = {
  start() { S.m = { n: 0, glanz: 0 }; },
  kraft: () => S.unsicht > 0 ? 3 : 1,
  traf(e, d, o) { if (!o.nah || o.meuch) return; const h = hinter(e), m = S.m, v = m.n; m.n = Math.min(5, m.n + (h ? 2 : 1)); if (m.n === 5 && v < 5) { KLANG.ping(); } if (S.unsicht > 0) { ui().ruf('Aus dem Schatten!'); nach(0, () => { S.unsicht = 0; }); } },
  zweiLos() { S.unsicht = 4; S.at = 0; KLANG.schatten(); KLANG.zisch(); rauch(S.x, S.z, 40); KZ.zeichen('ring', S.pos, 4, 0x3affd8, .5); for (const e of sammeln(S.x, S.z, 4)) betaeubt(e, 1); for (const g of KZ.geschosse) if (!g.frei) g.ziel = null; },
  skill() { const e = IN.naechster(10, .9), m = S.m; if (!e) { ui().ruf('Kein Ziel'); KLANG.nein(); return 0; } const n = m.n; m.n = 0; rauch(S.x, S.z, 12); S.unv = .5; hinSpringen(e); rauch(S.x, S.z, 8); KLANG.schatten(); S.at = .4; tat('q', .08); let q = 1; const v = e.hp; treffe(e, 42 * (1 + n * .75), { nah: 1, meuch: 1, krit: n > 2, stoss: 2 }); S.unsicht = 0; if (n > 2) S.hs = .1; if (e.tot) { q = .3; m.n = Math.min(5, 1 + (n >> 1)); ui().ruf('Gemeuchelt!'); heile(S.hpm * .08); } return v ? q : 1; },
  ult() { S.tanz = 2; S.unv = 2.1; S.at = 1.9; const x0 = S.x, z0 = S.z; for (let i = 0; i < 14; i++) nach(.2 + i * .115, () => { const L = sammeln(x0, z0, 11), e = L.length ? L[i % L.length] : null; tat(i % 2 ? 'h0' : 'h2', .05); if (e) { const a = new V3(S.x, 1.2, S.z); hinSpringen(e); strahl(a, new V3(S.x, 1.2, S.z), 0x3affd8, .05); treffe(e, 105, { nah: 1, meuch: 1, keinUlt: 1, keinElement: 1 }); rauch(S.x, S.z, 5); } KLANG.schwung(1.4); for (let j = 0; j < 3; j++) { const w = rand(0, TAU), r = rand(1, 3); strahl(new V3(S.x + Math.sin(w) * r, rand(.4, 2.2), S.z + Math.cos(w) * r), new V3(S.x - Math.sin(w) * r, rand(.4, 2.2), S.z - Math.cos(w) * r), 0x9affea, .022); } }); nach(1.95, () => { if (KZ.frei(x0, z0) && Math.hypot(S.x - x0, S.z - z0) > 11) { S.x = x0; S.z = z0; } S.m.n = 5; }); },
  lauf(dt) { S.m.glanz = S.m.n / 5; if (S.unsicht > 0 && Math.random() < dt * 10) KZ.funken(_a.set(S.x, .4, S.z), 1, { farbe: [.1, .2, .19], s: .3, l: .8, z: .4, g: -.5, wachs: 1, k: .5 }); },
  hud: () => ({ n: S.m.n, von: 5, zeichen: 'dolch', text: S.unsicht > 0 ? 'Unsichtbar ' + Math.ceil(S.unsicht) : 'Stiche', voll: S.m.n >= 5 || S.unsicht > 0 })
};

/* ---------- Vesper: Mondmale ---------- */
const mondF = new THREE.Shape(); mondF.absarc(0, 0, .085, .9, 5.38, false); mondF.absarc(.046, 0, .07, 5.05, 1.23, true);
const mondG = new THREE.ShapeGeometry(mondF, 10), MO = [];
const mondM = new THREE.MeshBasicMaterial({ color: new THREE.Color(3.4, 2.5, 1.2), transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending });
KZ.mal = (e, n = 1) => { if (e.tot) return; const v = e.male || 0; e.male = Math.min(5, v + n); e.malT = 9; if (e.male === 5 && v < 5) { KLANG.ping(); KZ.blitzlicht(_a.set(e.x, e.hoehe, e.z), 0xffe0a0, 2, .3, 6); } };
function maleZeigen(dt) {
  let n = 0; const t = KZ.uniZeit.value;
  if (S.kl === 'vesper') for (const e of G) {
    if (e.male && ((e.malT -= dt) <= 0 || e.tot)) e.male = 0; if (!e.male || !e.f.g.visible) continue;
    for (let i = 0; i < e.male; i++) { let m = MO[n++]; if (!m) { m = new THREE.Mesh(mondG, mondM); m.renderOrder = 5; KZ.scene.add(m); MO.push(m); } const g = e.boss ? 2.4 : 1.25; m.visible = true; m.position.set(e.x, (e.y || 0) + e.hoehe * (e.boss ? .82 : 1.02) + .2 + Math.sin(t * 3 + i) * .025, e.z); m.quaternion.copy(KZ.cam.quaternion); m.translateX((i - (e.male - 1) / 2) * .19 * g); m.scale.setScalar(g * (e.male === 5 ? 1.15 + .12 * Math.sin(t * 9) : 1)); }
  }
  for (; n < MO.length; n++) MO[n].visible = false;
}
const vesper = {
  traf(e, d, o) { if (o.nah && !o.mal) KZ.mal(e, 1); },
  zweiLos() { S.at = .75; tat('zwei', .45); KLANG.ruf(); KZ.reif(_a.set(S.x, 1.2, S.z), 9, .8); KZ.zeichen('rune', S.pos, 3, 0xffc27a, 1.1); nach(.42, () => { KZ.beben(.1); const f = vorne(new V3()), L = sammeln(S.x, S.z, 10).filter(e => KZ.sichtFrei(S.pos, e)).sort((a, b) => Math.hypot(a.x - S.x, a.z - S.z) - Math.hypot(b.x - S.x, b.z - S.z)); L.forEach((e, i) => { treffe(e, 20, { keinElement: 1 }); KZ.mal(e, 2); if (e.tot) return; e.taumel = e.boss ? 1.2 : 2.6; if (e.boss) return; e.an = null; e.pause = Math.max(e.pause, 2.2); const w = (i % 5 - 2) * .5, m = 2.1 + (i / 5 | 0) * .9 + (i % 2) * .3, zx = S.x + (f.x * Math.cos(w) - f.z * Math.sin(w)) * m, zz = S.z + (f.z * Math.cos(w) + f.x * Math.sin(w)) * m; e.sx = (zx - e.x) * 5.5; e.sz = (zz - e.z) * 5.5; strahl(new V3(e.x, e.hoehe * .6, e.z), new V3(S.x, 1.3, S.z), 0xffc27a, .025); }); }); },
  skill() { S.m.vor = G.filter(e => !e.tot && e.male && abstand(e) < 15).map(e => [e, e.male]); const e = IN.naechster(12, 1), f = vorne(new V3()); KZ.funken(_a.set(S.x, .9, S.z), 24, { farbe: [.5, .4, .28], s: .4, l: .7, z: 1.4, g: -.6, ry: 2, r: .3, k: .7 }); KLANG.schatten(); S.unv = .7; tat('q', .2); if (e) { const w = Math.atan2(S.x - e.x, S.z - e.z); let gut = 0; for (const a of [Math.PI, 2.4, -2.4, 1.6, -1.6, 0]) { const r = e.r + 1.15, x = e.x + Math.sin(w + a) * r, z = e.z + Math.cos(w + a) * r; if (KZ.frei(x, z) && KZ.sichtFrei(e, { x, z })) { S.x = x; S.z = z; gut = 1; break; } } if (gut) S.yaw = Math.atan2(S.x - e.x, S.z - e.z); S.at = 0; nach(.02, () => { tat('h2', .12); if (!e.tot) { treffe(e, 74, { nah: 1, krit: 1, stoss: 2 }); S.hs = .1; } }); if (!e.boss) e.pause = Math.max(e.pause, .7); } else for (let i = 0; i < 12; i++) { const x = S.x + f.x * .45, z = S.z + f.z * .45; if (!KZ.frei(x, z)) break; S.x = x; S.z = z; } KZ.funken(_a.set(S.x, .9, S.z), 18, { farbe: [.5, .4, .28], s: .4, l: .6, z: 1.4, g: -.6, ry: 2, r: .3, k: .7 }); return vesper.nachlass(); },
  ult() { S.unv = 3; S.at = 2.3; S.langsam = .95; for (let i = 0; i < 18; i++) nach(i * .05, () => { const w = rand(0, TAU), m = rand(1.4, 2.6); _a.set(S.x + Math.sin(w) * m, rand(.4, 2.6), S.z + Math.cos(w) * m); KZ.funken(_a, 2, { farbe: [1, .74, .4], glut: 1, s: .09, l: .4, z: .2, g: 0, v: new V3(S.x, 1.5, S.z).sub(_a).multiplyScalar(2.4), k: 3 }); }); for (let i = 0; i < 9; i++) nach(1 + i * .13, () => { const f = IN.blick(new V3()), p = IN.handPunkt(new V3(), 0); f.y *= .5; if (!i) { KZ.beben(.6); KLANG.knall(); KZ.blitzlicht(p, 0xffe0a8, 9, 1.4, 24); } let w = 1.5; for (let m = 1.5; m < 16; m += .5) { if (!KZ.frei(S.x + f.x * m, S.z + f.z * m)) break; w = m; } const b = p.clone().addScaledVector(f, w); KZ.lichtstrahl(p, b, 1); KZ.funken(p, 12, { farbe: [1, .8, .5], glut: 1, s: .16, l: .6, z: 1.6, g: 0, v: f.clone().multiplyScalar(17), k: 2.4 }); KZ.beben(.12); for (const e of G.slice()) { if (e.tot) continue; const dx = e.x - S.x, dz = e.z - S.z, l = dx * f.x + dz * f.z, q = Math.abs(dx * f.z - dz * f.x); if (l > -.5 && l < w + 1.5 && q < 1.5 + e.r + l * .1) treffe(e, 122, { stoss: 2.4, keinUlt: 1, keinElement: 1 }); } heile(2); }); },
  /* der Falterflug zündet alle Male, je mehr, desto schneller ist er wieder bereit */
  nachlass() {
    const L = S.m.vor || []; let summe = 0; L.forEach(([e, n], i) => { summe += n; nach(.22 + i * .05, () => { if (e.tot) return; e.male = 0; _b.set(e.x, (e.y || 0) + e.hoehe * .6, e.z); KZ.reif(_b, .7 + n * .32, .35); KZ.blitzlicht(_b, 0xffe0a0, 2 + n * .6, .35, 9); KZ.funken(_b, 6 + n * 5, { farbe: [1, .82, .45], glut: 1, s: .08, l: .6, z: 3.6, g: 0, k: 2.6 }); KLANG.funkel(n); treffe(e, 22 * n * (1 + n * .13), { mal: 1, stoss: 2 + n, keinElement: 1 }); heile(n * 1.2); }); });
    if (summe >= 5) { ui().ruf(summe + ' Mondmale!'); KZ.beben(Math.min(.35, summe * .03)); } return Math.max(.3, 1 - summe * .07);
  },
  luft(E, dt) { const g = E.sprung && S.vy < 0 && S.y > .15; if (g) { S.vy = Math.max(S.vy, -1.15); if (Math.random() < dt * 26) KZ.funken(_a.set(S.x, S.y + 1.2, S.z), 1, { farbe: [1, .74, .4], glut: 1, s: .06, l: .9, z: .4, g: .4, r: .5, k: 2 }); } S.gleitet = g; },
  hud() { let b = 0, n = 0; for (const e of G) if (!e.tot && e.male) { b = Math.max(b, e.male); n += e.male; } return { n: b, von: 5, zeichen: 'mond', text: n ? n + (n === 1 ? ' Mal' : ' Male') : 'Mondmale', voll: b === 5 }; }
};

/* ---------- Cantor: Sternenring ---------- */
const P = .62; let ring; const ringG = new THREE.RingGeometry(.94, 1, 56).rotateX(-Math.PI / 2);
const cantor = {
  start() { S.m = { t: 0, mel: 0, still: 0 }; },
  /* Bei jedem frischen Druck: wie nah am Schließen des Rings? */
  druck() { const m = S.m, q = m.t % P, w = Math.min(q, P - q); m.gut = w < (KZ.touch ? .155 : .13); m.wann = m.t; },
  angriff() {
    const m = S.m, frisch = m.wann !== undefined && m.t - m.wann < .24; m.still = 0; m.wann = undefined; if (!frisch) return; if (!m.gut) { if (m.mel) { m.mel--; KLANG.nein(); } return; }
    m.mel++; const n = m.mel; KLANG.funkel(n); KZ.reif(_a.set(S.x, 1.1, S.z), 1 + n * .3, .3); S.ult = Math.min(100, S.ult + 1.5);
    if (n < 4) return (s, c) => { IN.feuerball(c.dmg * (1.25 + n * .2), 0, 1 + n * .16); KZ.beben(.05); return true; };
    m.mel = 0; ui().ruf('Sternenschlag!'); return (s, c) => { [-.3, -.15, 0, .15, .3].forEach(w => IN.feuerball(c.dmg * 1.35, w, 1.45)); KLANG.knall(); KLANG.funkel(5); KZ.beben(.22); KZ.reif(_a.set(S.x, 1.1, S.z), 5, .5); KZ.blitzlicht(_a, 0xffc866, 5, .4, 14); const e = IN.naechster(16, .9); if (e) { KZ.strahl(IN.handPunkt(new V3()), _b.set(e.x, e.hoehe * .6, e.z), 0xffc866, .06); IN.kette(e, 34 * IN.wuchs(), 4, 6, 1); } return true; };
  },
  zweiLos() { S.at = .62; tat('zwei', .3); KLANG.schwung(); const f = vorne(new V3()), x0 = S.x, z0 = S.z, da = new Set(); for (let i = 0; i < 8; i++) nach(.28 + i * .06, () => { const m = 1.8 + i * 1.15, x = x0 + f.x * m, z = z0 + f.z * m; if (!KZ.frei(x, z)) return; if (!i) { KZ.beben(.3); KLANG.beben(); } KLANG.funkel(i); for (const s2 of [-1, 1]) KZ.kristallHoch(x - f.z * s2 * .62, z + f.x * s2 * .62, .7 + (i % 3) * .22, 1.05); KZ.blitzlicht(_a.set(x, 1, z), 0xffb84a, 3, .4, 9); KZ.funken(_a.setY(.2), 9, { farbe: [1, .66, .24], glut: 1, s: .07, l: .6, z: 1.6, hoch: 4, k: 2.4 }); for (const e of sammeln(x, z, 1.5)) if (!da.has(e)) { da.add(e); treffe(e, 68, { stoss: 6, keinElement: 1 }); if (!e.boss) { e.pause = Math.max(e.pause, 1.4); e.taumel = 1.4; e.an = null; } } }); },
  skill() { const e = IN.naechster(15, .8); if (!e) { ui().ruf('Kein Ziel'); KLANG.nein(); return 0; } S.at = .4; tat('q', .14); strahl(IN.handPunkt(new V3()), _b.set(e.x, e.hoehe * .6, e.z), 0xffc866, .07); KZ.blitzlicht(_b, 0xffc866, 5, .35, 16); IN.kette(e, 62 * IN.wuchs(), 6, 6.5, 1); KZ.beben(.1); },
  ult() { S.unv = 2.6; S.at = 2.4; S.langsam = .9; for (let i = 0; i < 9; i++) nach(i * .1, () => { KLANG.funkel(i); KZ.reif(_a.set(S.x, .3 + i * .22, S.z), 3.4 - i * .28, .4, 1); }); [0, 1, 2].forEach(i => nach(.98 + i * .4, () => { const r = 8 + i * 3.5; KZ.beben(.4); KLANG.beben(); KLANG.funkel(i * 2); KZ.reif(_a.set(S.x, .9, S.z), r, .6); KZ.zeichen('ring', S.pos, r, 0xffb84a, .6); KZ.blitzlicht(_a.set(S.x, 2.2, S.z), 0xffc866, 7, .5, 20); for (let j = 0; j < 10; j++) { const w = j / 10 * TAU + i * .3, x = S.x + Math.sin(w) * r * .55, z = S.z + Math.cos(w) * r * .55; if (KZ.frei(x, z)) KZ.kristallHoch(x, z, .6 + (j % 3) * .25, .8); } for (const e of sammeln(S.x, S.z, r)) if (KZ.sichtFrei(S.pos, e) || Math.random() < .5) { treffe(e, 330, { stoss: 9, keinUlt: 1, keinElement: 1 }); if (!e.boss) { e.pause = 1.4; e.an = null; } } })); },
  /* Fähigkeiten im richtigen Moment laden schneller nach */
  kosten() { const q = S.m.t % P; if (Math.min(q, P - q) < .15) { ui().ruf('Perfekt!'); S.m.mel = Math.min(3, S.m.mel + 1); return .6; } return 1; },
  lauf(dt) {
    const m = S.m; m.t += dt; m.still += dt; if (m.still > 5 && m.mel) { m.mel--; m.still = 3.5; } const kampf = S.kampf > 0;
    if (!ring) { ring = new THREE.Mesh(ringG, new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); ring.renderOrder = 3; KZ.scene.add(ring); ring.z = ring.clone(); ring.z.material = ring.material.clone(); KZ.scene.add(ring.z); }
    const q = m.t % P / P, nah = Math.min(q, 1 - q) * P < .13; ring.visible = ring.z.visible = kampf; const r = .72 + 1.5 * (1 - q); ring.position.set(S.x, .07 + S.y * .3, S.z); ring.scale.set(r, 1, r); ring.material.color.setRGB(2.2, 1.45, .5).multiplyScalar(.12 + q * .9); ring.z.position.copy(ring.position); ring.z.scale.set(.72, 1, .72); ring.z.material.color.setRGB(3, 2.1, .8).multiplyScalar(nah ? 1.2 : .22);
  },
  hud() { return { n: S.m.mel, von: 4, zeichen: 'stern', text: 'Sterne', voll: S.m.mel === 3 }; }
};

/* ---------- Torvald: Wucht ---------- */
const laden = n => { const v = S.m.res; S.m.res = Math.min(100, v + n); if (v < 100 && S.m.res >= 100) { KLANG.ping(); ui().ruf('Volle Wucht!'); } };
function erdstoss(res) {
  const r = 3 + res * .045; KLANG.beben(); KLANG.schwer(); KZ.beben(.15 + res * .003); S.hs = .05; tat('laeuten', .06);
  for (let i = 0; i < 3; i++) nach(i * .09, () => KZ.reif(_a.set(S.x, .3 + i * .55, S.z), r * (1 - i * .16), .5)); KZ.blitzlicht(_a.set(S.x, 2.4, S.z), 0xffc866, .7 + res * .008, .45, r * 2);
  welle(S.x, S.z, r, 32 + res * 2.05, { stoss: 5 + res * .06, starr: .7 + res * .015, farbe: 0xffc866, beben: .2 }); if (res >= 60) nach(.4, () => { KLANG.beben(); welle(S.x, S.z, r * 1.25, res * .75, { stoss: 4, farbe: 0xffa83a, beben: .12 }); });
}
const torvald = {
  start() { S.m = { res: 0, bongT: 0 }; },
  traf(e, d, o) { if (o.nah && !(S.rolle > 0)) laden(5); },
  zwei(an) {
    if (an && !S.block && S.st > 10 && !(S.rolle > 0)) { S.block = 1; S.blockT = 0; S.at = 0; KLANG.panzer(); tat('block', .08); }
    else if (!an && S.block) { S.block = 0; const r = S.m.res; if (r >= 20) { S.m.res = 0; erdstoss(r); } } return 1;
  },
  /* Im Panzer kommt von allen Seiten kaum etwas durch, der Rest wird zu Wucht */
  autsch(d, von) {
    if (S.rolle > 0) { laden(d * .5); KLANG.block(); return false; } if (!S.block) return; const f = vorne(_c); _b.set(S.x, 1, S.z); if (von) _b.set(S.x + (von.x - S.x) * .3, 1, S.z + (von.z - S.z) * .3);
    if (S.blockT < .26) { laden(d * 1.6 + 26); KLANG.parade(); KLANG.ping(); KZ.blitzlicht(_b, 0xffe0a0, 4, .3); KZ.funken(_b, 22, { farbe: [1, .8, .4], glut: 1, s: .04, l: .45, z: 5, k: 4 }); ui().ruf('Pariert!'); S.ult = Math.min(100, S.ult + 8); S.hs = .1; if (von && von.f) betaeubt(von, 1.8); return false; }
    laden(d * 1.15 + 4); S.st = Math.max(0, S.st - d * .42 - 3); KLANG.block(); KZ.beben(.1); KZ.funken(_b, 9, { farbe: [1, .75, .35], glut: 1, s: .035, l: .35, z: 4, k: 4 }); if (S.st <= 0) { torvald.zwei(false); ui().ruf('Panzer offen!'); } d *= .1; return d < 2 ? false : d;
  },
  skill() { S.block = 0; S.rolle = 1.75; S.m.weg = S.yaw; S.m.da = new Map(); S.m.vx = S.x; S.m.vz = S.z; S.m.dong = 0; KLANG.panzer(); tat('rolle', .05); },
  fahrt() { if (!(S.rolle > 0)) return; let a = S.yaw - S.m.weg; a = Math.atan2(Math.sin(a), Math.cos(a)); S.m.weg += clamp(a, -.06, .06); const v = 11 * Math.min(1, S.rolle * 2.4 + .2); return [-Math.sin(S.m.weg) * v, -Math.cos(S.m.weg) * v, 9]; },
  lauf(dt) {
    const m = S.m; if (S.block) { S.st = Math.max(0, S.st - dt * 7); if (S.st <= 0) torvald.zwei(false); } else if (S.letzt > 6 && !S.kampf) m.res = Math.max(0, m.res - dt * 4);
    if (!(S.rolle > 0)) return; m.bongT -= dt; m.dong -= dt; const f = Math.hypot(S.x - m.vx, S.z - m.vz) / Math.max(dt, .001); m.vx = S.x; m.vz = S.z;
    if (Math.random() < dt * 30) KZ.funken(_a.set(S.x, .1, S.z), 1, { farbe: [.35, .31, .26], s: .22, l: .6, z: .8, hoch: 1.4, k: .8 });
    for (const e of sammeln(S.x, S.z, 1.15)) { if ((m.da.get(e) || 0) > KZ.uniZeit.value) continue; m.da.set(e, KZ.uniZeit.value + .55); treffe(e, 62, { nah: 1, stoss: 13 }); if (!e.tot) betaeubt(e, 1.1); laden(6); S.hs = .04; KZ.beben(.14); if (m.bongT <= 0) { m.bongT = .12; KLANG.block(); } }
    /* gegen die Wand: Querschläger mit kleiner Druckwelle */
    if (S.rolle < 1.45 && f < 3.2 && m.dong <= 0) { m.dong = .8; KLANG.schwer(); welle(S.x, S.z, 3.4, 45, { stoss: 8, starr: .8, beben: .3 }); m.weg += Math.PI; S.yaw += 0; laden(8); S.rolle = Math.min(S.rolle, .55); }
  },
  sprung: () => 4.9,
  ult() { S.unv = 1.4; for (let i = 0; i < 12; i++) nach(.3 + i * .16, () => { const L = sammeln(S.x, S.z, 11), e = L.length ? pick(L) : null, x = e ? e.x : S.x + rand(-6, 6), z = e ? e.z : S.z + rand(-6, 6), p = new V3(x, .2, z); strahl(new V3(x + rand(-.5, .5), 6.5, z), p, 0xffd27a, .22); KZ.zeichen('ring', p, 2.6, 0xffd27a, .4); KZ.blitzlicht(p.setY(1.5), 0xffd27a, 5, .3, 13); KZ.funken(p, 14, { farbe: [1, .8, .35], glut: 1, s: .08, l: .6, z: 4, k: 3 }); KZ.beben(.2); KLANG.blitz(); KZ.flaeche(x, z, 2.4, 95, { stoss: 6, keinUlt: 1 }); heile(3); }); },
  hud() { return { v: S.m.res / 100, text: 'Wucht', voll: S.m.res >= 100, marke: .2 }; }
};

/* ---------- Grumm: Zunge und Bauch ---------- */
let zunge; const ZN = 12; function zungeBau() { const g = new THREE.CylinderGeometry(1, 1, 1, 9, ZN, true).translate(0, .5, 0), m = new THREE.MeshStandardMaterial({ color: 0xd8485a, roughness: .28, metalness: 0, emissive: 0x5a0f18, emissiveIntensity: .8 }); zunge = new THREE.Group(); const s = new THREE.Mesh(g, m), k = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 10), m); s.frustumCulled = k.frustumCulled = false; zunge.add(s, k); zunge.s = s; zunge.k = k; KZ.scene.add(zunge); }
const maul = o => { const f = KZ.held.f; if (f && f.k.jaw) { f.g.updateMatrixWorld(true); return f.k.zunge.getWorldPosition(o); } return IN.handPunkt(o, 0).setY(S.y + 1.25); };
const klein = e => !e.boss && !e.zaeh && e.art !== 'keiler';
function schluck(e) { const m = S.m; e.tot = true; e.an = null; e.imBauch = 1; e.f.g.visible = false; e.y = 0; if (e.zeichen) e.zeichen.m.visible = false; m.bauch = e; m.verdau = 9; S.cd2 = 0; KLANG.schluck(); ui().ruf('Mahlzeit!'); KZ.beben(.08); S.letzt = 9; heile(6); }
function verdaut() { const m = S.m, e = m.bauch; m.bauch = null; const i = G.indexOf(e); if (i >= 0) G.splice(i, 1); KZ.gibZurueck(e.f); S.kills++; heile(34); S.ult = Math.min(100, S.ult + 9); KLANG.ruelps(); ui().ruf('Verdaut: + Leben'); KZ.funken(maul(_a), 16, { farbe: [.45, .8, .2], s: .2, l: 1, z: 1, g: -.8, wachs: 1.2, k: .8 }); KZ.gestorben(e); S.cd2 = S.cd2m = 2; tat('spuck', .1); }
function spucken() {
  const m = S.m, e = m.bauch; m.bauch = null; S.at = .4; S.cd2 = S.cd2m = KZ.KLASSEN.grumm.zwei.cd * IN.cdk(); tat('spuck', .1); KLANG.spuck();
  nach(.1, () => {
    const p = maul(new V3()).setY(S.y + 1.25), z = IN.zielrichtung(p, 20); e.f.g.visible = true; e.f.g.scale.setScalar(.8); p.addScaledVector(z.v, .5); const g = IN.schuss({ p, v: z.v.multiplyScalar(21), ziel: z.b, r: .42, l: 9, g: 5, farbe: [.4, 1, .2], hell: 1, unsichtbar: 1, frei: 1, spur: 'gift', trifft: (o, q) => {
      m.flug = null; const x = { x: q.x, z: q.z }; KZ.schiebe(x, e.r); if (KZ.frei(x.x, x.z)) { e.x = x.x; e.z = x.z; } else { e.x = S.x; e.z = S.z; } e.imBauch = 0; e.tot = false; e.y = 0; e.f.g.rotation.set(0, e.dreh, 0); e.f.g.position.set(e.x, 0, e.z); IN.stirb(e, { stoss: 9 });
      KLANG.matsch(); KLANG.knall(); KZ.beben(.35); KZ.funken(q, 34, { farbe: [.4, .85, .15], glut: 1, s: .13, l: .7, z: 5, k: 2 }); KZ.zeichen('ring', _b.set(q.x, 0, q.z), 3.2, 0x9dff4a, .4); KZ.blitzlicht(_b.setY(1), 0x9dff4a, 3.5, .35, 11); if (o) treffe(o, 150, { stoss: 10 }); for (const n of sammeln(q.x, q.z, 3)) if (n !== o && n !== e) { treffe(n, 105, { stoss: 8 }); betaeubt(n, .8); } } }); m.flug = { e, g };
  });
}
const grumm = {
  start() { S.m = { bauch: null, verdau: 0, z: null, flug: null, quak: 3 }; },
  zwei(an) {
    if (!an) return 1; const m = S.m; if (m.bauch) { if (S.at <= .15) spucken(); return 1; } if (S.cd2 > 0 || m.z || S.at > .15) return 1;
    const e = IN.naechster(10.5, .75), f = IN.blick(new V3()); m.z = { t: 0, e, da: 0, w: maul(new V3()).addScaledVector(f, 7.5) }; S.at = .42; S.cd2 = S.cd2m = (e ? KZ.KLASSEN.grumm.zwei.cd : 1.2) * IN.cdk(); tat('zunge', .12); KLANG.zunge(); return 1;
  },
  autsch(d) { if (S.m.bauch) return d * .78; },
  skill() {
    const e = IN.naechster(11, .8), f = vorne(new V3()); let w = e ? clamp(abstand(e) - .4, 2.5, 9.5) : 6.5; if (e) { f.set(e.x - S.x, 0, e.z - S.z).normalize(); } const vy = 8.6, t = 2 * vy / 16.5; S.vy = vy; S.y = .02; S.m.satz = { x: f.x * w / t, z: f.z * w / t }; S.unv = .5; S.at = 0; KLANG.quak(1.5); KLANG.sprung(); tat('satz', .2); KZ.funken(_a.set(S.x, .15, S.z), 16, { farbe: [.35, .3, .25], s: .16, l: .7, z: 2.6, hoch: 3 });
  },
  fahrt(mx, mz) {
    const m = S.m; if (m.satz) return S.y > 0 ? [m.satz.x, m.satz.z, 30] : undefined; if (m.sog) { const e = m.sog.e, d = abstand(e); if (e.tot || d < e.r + 1.5 || (m.sog.t -= .016) < 0) { m.sog = null; return; } return [(e.x - S.x) / d * 17, (e.z - S.z) / d * 17, 30]; }
  },
  sprung() { if (S.st < 10) return 5.4; S.st -= 13; KLANG.quak(1.8); return 7; },
  landung(f) { const m = S.m; if (m.satz) { m.satz = null; S.vx *= .2; S.vz *= .2; S.hs = .08; KLANG.beben(); KZ.funken(_a.set(S.x, .1, S.z), 34, { farbe: [.36, .31, .25], s: .15, l: .9, z: 4.4, hoch: 5 }); welle(S.x, S.z, 3.9, 118, { stoss: 8, starr: 1.3, farbe: 0xff8a3a, beben: .5, nah: 0 }); tat('lande', .02); } else if (f > 5.5) { welle(S.x, S.z, 2.5, 24, { stoss: 5, farbe: 0xff8a3a, beben: .12, dauer: .35, keinElement: 1 }); KLANG.hieb(); tat('lande', .02); } },
  lauf(dt) {
    const m = S.m; if (m.bauch && (m.verdau -= dt) <= 0) verdaut(); if (m.flug) { const { e, g } = m.flug; e.f.g.position.set(g.p.x, g.p.y - .6, g.p.z); e.f.g.rotation.x += dt * 17; e.f.g.rotation.z += dt * 9; }
    if ((m.quak -= dt) <= 0) { m.quak = rand(6, 12); if (!S.tot) KLANG.quak(rand(.8, 1.1), .12); }
    if (S.rausch > 0) { m.puls = (m.puls || 0) - dt; if (m.puls <= 0) { m.puls = .62; tat('lande', .05); KLANG.beben(); for (let i = 0; i < 2; i++) nach(i * .08, () => KZ.reif(_a.set(S.x, .5 + i * .7, S.z), 6.4, .5)); KZ.zeichen('ring', S.pos, 6.4, 0xff7a2a, .45); KZ.beben(.13); KZ.blitzlicht(_a.set(S.x, 2.6, S.z), 0xff9a3a, .9, .3, 12); for (const e of sammeln(S.x, S.z, 6.4)) { treffe(e, 38, { stoss: 5, keinUlt: 1, keinElement: 1 }); if (!e.boss && !e.tot) { e.eis = Math.max(e.eis, 1); } } heile(3); } }
    if (!zunge) zungeBau(); const z = m.z; zunge.visible = !!z; if (!z) return; z.t += dt; const raus = .13, heim = .2, p = maul(_a), e = z.e; if (e && !e.tot && !z.da) z.w.set(e.x, (e.y || 0) + e.hoehe * .55, e.z); else if (e && e.tot && !z.da) z.e = null;
    let k = z.t < raus ? (z.t / raus) ** 1.4 : 1 - Math.min(1, (z.t - raus) / heim);
    if (z.t >= raus && !z.da) { z.da = 1; if (z.e) { KLANG.matsch(); if (klein(e)) { z.fang = 1; e.an = null; e.pause = 2; } else { treffe(e, 62, { nah: 1 }); betaeubt(e, .9); m.sog = { e, t: .55 }; S.unv = Math.max(S.unv, .35); KLANG.zunge(); } } }
    const q = _b.lerpVectors(p, z.w, clamp(k, 0, 1)); if (z.fang) { const w = Math.min(1, (z.t - raus) / heim); if (e.tot) { m.z = null; return; } e.x = q.x; e.z = q.z; e.y = Math.max(0, q.y - e.hoehe * .55); e.pause = 1; e.f.g.scale.setScalar(1 - w * .55); if (w >= 1) { schluck(e); m.z = null; return; } } else if (z.t > raus + heim) { m.z = null; return; }
    const l = p.distanceTo(q); zunge.position.copy(p); zunge.quaternion.setFromUnitVectors(_c.set(0, 1, 0), new V3().subVectors(q, p).normalize()); zunge.s.scale.set(.045, l, .045); zunge.k.position.set(0, l, 0); zunge.k.scale.set(.1, .075, .1);
  },
  ult() { S.rausch = 9; S.m.puls = 0; KLANG.bruellen(1.3); KLANG.beben(); heile(S.hpm * .25); },
  hud() { const m = S.m; return m.bauch ? { v: m.verdau / 9, text: 'Im Bauch: ' + m.bauch.a.name, voll: true } : { v: 0, text: 'Bauch leer' }; }
};
KZ.MECHANIK = { artur, mollymann: molly, fokuhila: foku, nille, vesper, cantor, torvald, grumm };
/* frischer Druck auf Angriff (Maus oder Knopf): kurz merken, damit kein Tippen verloren geht */
KZ.druck = () => { S.frisch = .2; const M = KZ.MECHANIK[S.kl]; if (M && M.druck) M.druck(); };
KZ.mechanikLauf = dt => { maleZeigen(dt); sossen(dt); kreisen(); if (ring && S.kl !== 'cantor') ring.visible = ring.z.visible = false; if (zunge && S.kl !== 'grumm') zunge.visible = false; };
KZ.mechanikWeg = () => { for (const m of MO) m.visible = false; for (const k of KR) k.visible = false; for (const o of [prisma, hammer, zunge]) if (o) o.visible = false; if (ring) ring.visible = ring.z.visible = false; SO.length = 0; waffeWeg(0); S.m = {}; S.lahm = 1; S.block = 0; S.rolle = 0; S.unsicht = 0; };
})();
