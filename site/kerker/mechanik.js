/* KERKERZEIT – die eigene Spielmechanik jedes Helden.
   Vesper: Mondmale setzen und platzen lassen, gleiten. Cantor: im Takt angreifen, Melodie bis zum Vierklang.
   Kampan: in der Glocke Schaden als Resonanz sammeln, läuten, rollen. Bordun: Zunge, schlucken, ausspucken, bebende Landungen.
   kampf.js ruft die Funktionen über mech(name) auf; fehlt eine, passiert nichts Besonderes. */
'use strict';
(() => {
const V3 = THREE.Vector3, { S, rand, clamp, lerp, IN } = KZ, G = KZ.gegner, _a = new V3(), _b = new V3(), _c = new V3();
const { nach, treffe, vorne, sammeln, tat, schwung, heile } = IN, ui = () => KZ.ui, abstand = e => Math.hypot(e.x - S.x, e.z - S.z);
const betaeubt = (e, t) => { if (e.boss) return; e.pause = Math.max(e.pause, t); e.taumel = Math.max(e.taumel, t); e.an = null; };
/* Druckwelle um einen Punkt: Schaden, Stoß, Betäubung, Bodenring */
function welle(x, z, r, d, o = {}) { KZ.zeichen('ring', _a.set(x, 0, z), r, o.farbe || 0xffd27a, o.dauer || .5); KZ.beben(o.beben || .2); for (const e of sammeln(x, z, r)) { treffe(e, d, { stoss: o.stoss || 6, keinUlt: o.keinUlt, nah: o.nah, keinElement: o.keinElement }); if (!e.tot && o.starr) betaeubt(e, o.starr); } }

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
  skill() { S.m.vor = G.filter(e => !e.tot && e.male && abstand(e) < 15).map(e => [e, e.male]); },
  /* der Falterflug zündet alle Male, je mehr, desto schneller ist er wieder bereit */
  nachlass() {
    const L = S.m.vor || []; let summe = 0; L.forEach(([e, n], i) => { summe += n; nach(.22 + i * .05, () => { if (e.tot) return; e.male = 0; _b.set(e.x, (e.y || 0) + e.hoehe * .6, e.z); KZ.klangring(_b, .7 + n * .32, .35); KZ.blitzlicht(_b, 0xffe0a0, 2 + n * .6, .35, 9); KZ.funken(_b, 6 + n * 5, { farbe: [1, .82, .45], glut: 1, s: .08, l: .6, z: 3.6, g: 0, k: 2.6 }); KLANG.note(392 * 2 ** (n / 6)); treffe(e, 22 * n * (1 + n * .13), { mal: 1, stoss: 2 + n, keinElement: 1 }); heile(n * 1.2); }); });
    if (summe >= 5) { ui().ruf(summe + ' Mondmale!'); KZ.beben(Math.min(.35, summe * .03)); } return Math.max(.3, 1 - summe * .07);
  },
  luft(E, dt) { const g = E.sprung && S.vy < 0 && S.y > .15; if (g) { S.vy = Math.max(S.vy, -1.15); if (Math.random() < dt * 26) KZ.funken(_a.set(S.x, S.y + 1.2, S.z), 1, { farbe: [1, .74, .4], glut: 1, s: .06, l: .9, z: .4, g: .4, r: .5, k: 2 }); } S.gleitet = g; },
  hud() { let b = 0, n = 0; for (const e of G) if (!e.tot && e.male) { b = Math.max(b, e.male); n += e.male; } return { n: b, von: 5, zeichen: 'mond', text: n ? n + (n === 1 ? ' Mal' : ' Male') : 'Mondmale', voll: b === 5 }; }
};

/* ---------- Cantor: Takt ---------- */
const P = .62; let ring; const ringG = new THREE.RingGeometry(.94, 1, 56).rotateX(-Math.PI / 2);
const cantor = {
  start() { S.m = { t: 0, mel: 0, still: 0 }; },
  /* Bei jedem frischen Druck: wie nah am Schlag? */
  druck() { const m = S.m, q = m.t % P, w = Math.min(q, P - q); m.gut = w < (KZ.touch ? .155 : .13); m.wann = m.t; },
  angriff() {
    const m = S.m, frisch = m.wann !== undefined && m.t - m.wann < .24; m.still = 0; m.wann = undefined; if (!frisch) return; if (!m.gut) { if (m.mel) { m.mel--; KLANG.nein(); } return; }
    m.mel++; const n = m.mel; KLANG.note([523, 659, 784, 1047][n - 1]); KZ.klangring(_a.set(S.x, 1.1, S.z), 1 + n * .3, .3); S.ult = Math.min(100, S.ult + 1.5);
    if (n < 4) return (s, c) => { IN.feuerball(c.dmg * (1.25 + n * .2), 0, 1 + n * .16); KZ.beben(.05); return true; };
    m.mel = 0; ui().ruf('Vierklang!'); return (s, c) => { [-.3, -.15, 0, .15, .3].forEach(w => IN.feuerball(c.dmg * 1.35, w, 1.45)); [523, 659, 784, 1047].forEach(f => KLANG.note(f / 2)); KZ.beben(.22); KZ.klangring(_a.set(S.x, 1.1, S.z), 5, .5); KZ.blitzlicht(_a, 0xffc866, 5, .4, 14); const e = IN.naechster(16, .9); if (e) { KZ.strahl(IN.handPunkt(new V3()), _b.set(e.x, e.hoehe * .6, e.z), 0xffc866, .06); IN.kette(e, 34 * IN.wuchs(), 4, 6, 1); } return true; };
  },
  /* Fähigkeiten auf dem Schlag laden schneller nach */
  kosten() { const q = S.m.t % P; if (Math.min(q, P - q) < .15) { ui().ruf('Im Takt!'); S.m.mel = Math.min(3, S.m.mel + 1); return .6; } return 1; },
  lauf(dt) {
    const m = S.m, v = Math.floor(m.t / P); m.t += dt; m.still += dt; if (m.still > 5 && m.mel) { m.mel--; m.still = 3.5; } const kampf = G.some(e => !e.tot);
    if (Math.floor(m.t / P) !== v && kampf) KLANG.takt((v + 1) % 4 === 0);
    if (!ring) { ring = new THREE.Mesh(ringG, new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); ring.renderOrder = 3; KZ.scene.add(ring); ring.z = ring.clone(); ring.z.material = ring.material.clone(); KZ.scene.add(ring.z); }
    const q = m.t % P / P, nah = Math.min(q, 1 - q) * P < .13; ring.visible = ring.z.visible = kampf && KZ.dritte; const r = .72 + 1.5 * (1 - q); ring.position.set(S.x, .07 + S.y * .3, S.z); ring.scale.set(r, 1, r); ring.material.color.setRGB(2.2, 1.45, .5).multiplyScalar(.12 + q * .9); ring.z.position.copy(ring.position); ring.z.scale.set(.72, 1, .72); ring.z.material.color.setRGB(3, 2.1, .8).multiplyScalar(nah ? 1.2 : .22);
  },
  hud() { const q = S.m.t % P / P; return { n: S.m.mel, von: 4, zeichen: 'note', text: 'Melodie', takt: q, voll: S.m.mel === 3 }; }
};

/* ---------- Kampan: Resonanz ---------- */
const laden = n => { const v = S.m.res; S.m.res = Math.min(100, v + n); if (v < 100 && S.m.res >= 100) { KLANG.ping(); ui().ruf('Die Glocke bebt!'); } };
function glockenschlag(res) {
  const r = 3 + res * .045; KLANG.glocke(1.35 - res * .006, .35 + res * .004); KZ.beben(.15 + res * .003); S.hs = .05; tat('laeuten', .06);
  for (let i = 0; i < 3; i++) nach(i * .09, () => KZ.klangring(_a.set(S.x, .3 + i * .55, S.z), r * (1 - i * .16), .5)); KZ.blitzlicht(_a.set(S.x, 2.4, S.z), 0xffc866, .7 + res * .008, .45, r * 2);
  welle(S.x, S.z, r, 32 + res * 2.05, { stoss: 5 + res * .06, starr: .7 + res * .015, farbe: 0xffc866, beben: .2 }); if (res >= 60) nach(.4, () => { KLANG.glocke(1.7 - res * .006, .2); welle(S.x, S.z, r * 1.25, res * .75, { stoss: 4, farbe: 0xffa83a, beben: .12 }); });
}
const kampan = {
  start() { S.m = { res: 0, bongT: 0 }; },
  traf(e, d, o) { if (o.nah && !(S.rolle > 0)) laden(5); },
  zwei(an) {
    if (an && !S.block && S.st > 10 && !(S.rolle > 0)) { S.block = 1; S.blockT = 0; S.at = 0; KLANG.panzer(); tat('block', .08); }
    else if (!an && S.block) { S.block = 0; const r = S.m.res; if (r >= 20) { S.m.res = 0; glockenschlag(r); } } return 1;
  },
  /* In der Glocke kommt von allen Seiten kaum etwas durch, der Rest wird Resonanz */
  autsch(d, von) {
    if (S.rolle > 0) { laden(d * .5); KLANG.block(); return false; } if (!S.block) return; const f = vorne(_c); _b.set(S.x, 1, S.z); if (von) _b.set(S.x + (von.x - S.x) * .3, 1, S.z + (von.z - S.z) * .3);
    if (S.blockT < .26) { laden(d * 1.6 + 26); KLANG.parade(); KLANG.glocke(2, .22); KZ.blitzlicht(_b, 0xffe0a0, 4, .3); KZ.funken(_b, 22, { farbe: [1, .8, .4], glut: 1, s: .04, l: .45, z: 5, k: 4 }); ui().ruf('GONG!'); S.ult = Math.min(100, S.ult + 8); S.hs = .1; if (von && von.f) betaeubt(von, 1.8); return false; }
    laden(d * 1.15 + 4); S.st = Math.max(0, S.st - d * .42 - 3); KLANG.block(); KLANG.glocke(rand(1.6, 1.9), .1); KZ.beben(.1); KZ.funken(_b, 9, { farbe: [1, .75, .35], glut: 1, s: .035, l: .35, z: 4, k: 4 }); if (S.st <= 0) { kampan.zwei(false); ui().ruf('Aufgeläutet!'); } d *= .1; return d < 2 ? false : d;
  },
  skill() { S.block = 0; S.rolle = 1.75; S.m.weg = S.yaw; S.m.da = new Map(); S.m.vx = S.x; S.m.vz = S.z; S.m.dong = 0; KLANG.panzer(); tat('rolle', .05); },
  fahrt() { if (!(S.rolle > 0)) return; let a = S.yaw - S.m.weg; a = Math.atan2(Math.sin(a), Math.cos(a)); S.m.weg += clamp(a, -.06, .06); const v = 11 * Math.min(1, S.rolle * 2.4 + .2); return [-Math.sin(S.m.weg) * v, -Math.cos(S.m.weg) * v, 9]; },
  lauf(dt) {
    const m = S.m; if (S.block) { S.st = Math.max(0, S.st - dt * 7); if (S.st <= 0) kampan.zwei(false); } else if (S.letzt > 6 && !G.some(e => !e.tot)) m.res = Math.max(0, m.res - dt * 4);
    if (!(S.rolle > 0)) return; m.bongT -= dt; m.dong -= dt; const f = Math.hypot(S.x - m.vx, S.z - m.vz) / Math.max(dt, .001); m.vx = S.x; m.vz = S.z;
    if (Math.random() < dt * 30) KZ.funken(_a.set(S.x, .1, S.z), 1, { farbe: [.35, .31, .26], s: .22, l: .6, z: .8, hoch: 1.4, k: .8 });
    for (const e of sammeln(S.x, S.z, 1.15)) { if ((m.da.get(e) || 0) > KZ.uniZeit.value) continue; m.da.set(e, KZ.uniZeit.value + .55); treffe(e, 62, { nah: 1, stoss: 13 }); if (!e.tot) betaeubt(e, 1.1); laden(6); S.hs = .04; KZ.beben(.14); if (m.bongT <= 0) { m.bongT = .12; KLANG.glocke(rand(1.4, 1.9), .16); } }
    /* gegen die Wand: Querschläger mit kleiner Schallwelle */
    if (S.rolle < 1.45 && f < 3.2 && m.dong <= 0) { m.dong = .8; KLANG.glocke(1.1, .3); welle(S.x, S.z, 3.4, 45, { stoss: 8, starr: .8, beben: .3 }); m.weg += Math.PI; S.yaw += 0; laden(8); S.rolle = Math.min(S.rolle, .55); }
  },
  sprung: () => 4.9,
  hud() { return { v: S.m.res / 100, text: 'Resonanz', voll: S.m.res >= 100, marke: .2 }; }
};

/* ---------- Bordun: Zunge und Bauch ---------- */
let zunge; const ZN = 12; function zungeBau() { const g = new THREE.CylinderGeometry(1, 1, 1, 9, ZN, true).translate(0, .5, 0), m = new THREE.MeshStandardMaterial({ color: 0xd8485a, roughness: .28, metalness: 0, emissive: 0x5a0f18, emissiveIntensity: .8 }); zunge = new THREE.Group(); const s = new THREE.Mesh(g, m), k = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 10), m); s.frustumCulled = k.frustumCulled = false; zunge.add(s, k); zunge.s = s; zunge.k = k; KZ.scene.add(zunge); }
const maul = o => { const f = KZ.held.f; if (KZ.dritte && f && f.k.jaw) { f.g.updateMatrixWorld(true); return f.k.zunge.getWorldPosition(o); } return IN.handPunkt(o, 0).setY(S.y + 1.25); };
const klein = e => !e.boss && !e.zaeh;
const NAME = { metronom: 'Metronom', fledder: 'Fledder', geigling: 'Geigling', eulchor: 'Eulchor' };
function schluck(e) { const m = S.m; e.tot = true; e.an = null; e.imBauch = 1; e.f.g.visible = false; e.y = 0; if (e.zeichen) e.zeichen.m.visible = false; m.bauch = e; m.verdau = 9; S.cd2 = 0; KLANG.schluck(); ui().ruf('Mahlzeit!'); KZ.beben(.08); S.letzt = 9; heile(6); }
function verdaut() { const m = S.m, e = m.bauch; m.bauch = null; const i = G.indexOf(e); if (i >= 0) G.splice(i, 1); KZ.gibZurueck(e.f); S.kills++; KZ.gold(e.a.gold); heile(34); S.ult = Math.min(100, S.ult + 9); KLANG.ruelps(); ui().ruf('Verdaut: + Leben'); KZ.funken(maul(_a), 16, { farbe: [.45, .8, .2], s: .2, l: 1, z: 1, g: -.8, wachs: 1.2, k: .8 }); KZ.gestorben(e); S.cd2 = S.cd2m = 2; tat('spuck', .1); }
function spucken() {
  const m = S.m, e = m.bauch; m.bauch = null; S.at = .4; S.cd2 = S.cd2m = KZ.KLASSEN.bordun.zwei.cd * IN.cdk(); tat('spuck', .1); schwung({ K: [[0], [.12, .5, -.5, -.5, 10, 0, 0], [.4, .4, -.4, -.7, 0, 0, 0]] }); KLANG.spuck();
  nach(.1, () => {
    const p = maul(new V3()).setY(S.y + 1.25), z = IN.zielrichtung(p, 20); e.f.g.visible = true; e.f.g.scale.setScalar(.8); p.addScaledVector(z.v, .5); const g = IN.schuss({ p, v: z.v.multiplyScalar(21), ziel: z.b, r: .42, l: 9, g: 5, farbe: [.4, 1, .2], hell: 1, unsichtbar: 1, frei: 1, spur: 'gift', trifft: (o, q) => {
      m.flug = null; const x = { x: q.x, z: q.z }; KZ.schiebe(x, e.r); if (KZ.frei(x.x, x.z)) { e.x = x.x; e.z = x.z; } else { e.x = S.x; e.z = S.z; } e.imBauch = 0; e.tot = false; e.auf = 0; e.y = 0; e.f.g.rotation.set(0, e.dreh, 0); e.f.g.position.set(e.x, 0, e.z); IN.stirb(e, { stoss: 9 });
      KLANG.matsch(); KLANG.knall(); KZ.beben(.35); KZ.funken(q, 34, { farbe: [.4, .85, .15], glut: 1, s: .13, l: .7, z: 5, k: 2 }); KZ.zeichen('ring', _b.set(q.x, 0, q.z), 3.2, 0x9dff4a, .4); KZ.blitzlicht(_b.setY(1), 0x9dff4a, 3.5, .35, 11); if (o) treffe(o, 150, { stoss: 10 }); for (const n of sammeln(q.x, q.z, 3)) if (n !== o && n !== e) { treffe(n, 105, { stoss: 8 }); betaeubt(n, .8); } } }); m.flug = { e, g };
  });
}
const bordun = {
  start() { S.m = { bauch: null, verdau: 0, z: null, flug: null, quak: 3 }; },
  zwei(an) {
    if (!an) return 1; const m = S.m; if (m.bauch) { if (S.at <= .15) spucken(); return 1; } if (S.cd2 > 0 || m.z || S.at > .15) return 1;
    const e = IN.naechster(10.5, .75), f = IN.blick(new V3()); m.z = { t: 0, e, da: 0, w: maul(new V3()).addScaledVector(f, 7.5) }; S.at = .42; S.cd2 = S.cd2m = (e ? KZ.KLASSEN.bordun.zwei.cd : 1.2) * IN.cdk(); tat('zunge', .12); KLANG.zunge(); schwung({ K: [[0], [.1, .5, -.6, -.6, 0, 0, 0], [.4, .4, -.5, -.7, 0, 0, 0]] }); return 1;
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
    if (S.rausch > 0) { m.puls = (m.puls || 0) - dt; if (m.puls <= 0) { m.puls = .62; for (let i = 0; i < 2; i++) nach(i * .08, () => KZ.klangring(_a.set(S.x, .5 + i * .7, S.z), 6.4, .5)); KZ.zeichen('ring', S.pos, 6.4, 0xff7a2a, .45); KZ.beben(.13); KZ.blitzlicht(_a.set(S.x, 2.6, S.z), 0xff9a3a, .9, .3, 12); for (const e of sammeln(S.x, S.z, 6.4)) { treffe(e, 38, { stoss: 5, keinUlt: 1, keinElement: 1 }); if (!e.boss && !e.tot) { e.eis = Math.max(e.eis, 1); } } heile(3); } }
    if (!zunge) zungeBau(); const z = m.z; zunge.visible = !!z; if (!z) return; z.t += dt; const raus = .13, heim = .2, p = maul(_a), e = z.e; if (e && !e.tot && !z.da) z.w.set(e.x, (e.y || 0) + e.hoehe * .55, e.z); else if (e && e.tot && !z.da) z.e = null;
    let k = z.t < raus ? (z.t / raus) ** 1.4 : 1 - Math.min(1, (z.t - raus) / heim);
    if (z.t >= raus && !z.da) { z.da = 1; if (z.e) { KLANG.matsch(); if (klein(e)) { z.fang = 1; e.an = null; e.pause = 2; } else { treffe(e, 62, { nah: 1 }); betaeubt(e, .9); m.sog = { e, t: .55 }; S.unv = Math.max(S.unv, .35); KLANG.zunge(); } } }
    const q = _b.lerpVectors(p, z.w, clamp(k, 0, 1)); if (z.fang) { const w = Math.min(1, (z.t - raus) / heim); if (e.tot) { m.z = null; return; } e.x = q.x; e.z = q.z; e.y = Math.max(0, q.y - e.hoehe * .55); e.pause = 1; e.f.g.scale.setScalar(1 - w * .55); if (w >= 1) { schluck(e); m.z = null; return; } } else if (z.t > raus + heim) { m.z = null; return; }
    const l = p.distanceTo(q); zunge.position.copy(p); zunge.quaternion.setFromUnitVectors(_c.set(0, 1, 0), new V3().subVectors(q, p).normalize()); zunge.s.scale.set(.045, l, .045); zunge.k.position.set(0, l, 0); zunge.k.scale.set(.1, .075, .1);
  },
  ult() { S.rausch = 9; S.m.puls = 0; KLANG.dudel(9); heile(S.hpm * .25); },
  hud() { const m = S.m; return m.bauch ? { v: m.verdau / 9, text: 'Im Bauch: ' + NAME[m.bauch.art], voll: true } : { v: 0, text: 'Bauch leer' }; }
};
KZ.MECHANIK = { vesper, cantor, kampan, bordun };
/* frischer Druck auf Angriff (Maus oder Knopf): kurz merken, damit kein Tippen verloren geht */
KZ.druck = () => { S.frisch = .2; const M = KZ.MECHANIK[S.kl]; if (M && M.druck) M.druck(); };
KZ.mechanikLauf = dt => { maleZeigen(dt); if (ring && S.kl !== 'cantor') ring.visible = ring.z.visible = false; if (zunge && S.kl !== 'bordun') zunge.visible = false; };
KZ.mechanikWeg = () => { for (const m of MO) m.visible = false; if (ring) ring.visible = ring.z.visible = false; if (zunge) zunge.visible = false; S.m = {}; S.block = 0; S.rolle = 0; };
})();
