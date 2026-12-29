/* KERKERZEIT – Bewegungen der vier Helden.
   Füße: feste Tritte am Boden, Knie und Hüfte rechnen sich daraus aus (kein Rutschen, auch seitwärts und rückwärts).
   Hände: Ziel als Winkel um die Schulter, dadurch laufen Hiebe auf echten Bögen. Der Körper zieht vor, Arm und Waffe ziehen nach.
   Achsen im Skelett: x = links, -y = vorne, z = oben. Winkel in Grad.
   HR/HL: Hand [seitlich, hoch, Streckung 0..1, Ellbogen]   KR/KL: Waffe [seitlich, hoch, Rolle]   FL/FR: Fuß [x, y, z, Neigung, Drehung]   h: Hüfte verschieben */
'use strict';
(() => {
const D = Math.PI / 180, TAU = Math.PI * 2, V = THREE.Vector3, Q = THREE.Quaternion;
const klemm = (x, a, b) => x < a ? a : x > b ? b : x, mix = (a, b, t) => a + (b - a) * t, glatt = t => (t = klemm(t, 0, 1), t * t * (3 - 2 * t)), dw = d => Math.atan2(Math.sin(d), Math.cos(d));
const dg = d => d - 360 * Math.round(d / 360);
const v1 = new V(), v2 = new V(), v3 = new V(), v4 = new V(), v5 = new V(), q1 = new Q(), q2 = new Q(), q3 = new Q(), qB = new Q(), m1 = new THREE.Matrix4(), eu = new THREE.Euler(), X = new V(), Y = new V(), Z = new V();
const drehung = (q, x, y, z) => q.setFromEuler(eu.set(x * D, y * D, z * D, 'ZYX'));
/* ---------- Zwei Knochen auf ein Ziel ---------- */
const rahmen = (q, d, n) => { X.copy(d).normalize(); Y.copy(n).addScaledVector(X, -n.dot(X)).normalize(); Z.crossVectors(X, Y); return q.setFromRotationMatrix(m1.makeBasis(X, Y, Z)); };
class Glied {
  constructor(a, b) { this.a = a.clone(); this.b = b.clone(); this.l1 = a.length(); this.l2 = b.length(); this.l = this.l1 + this.l2; const n = new V().crossVectors(a, b); this.ia = rahmen(new Q(), a, n).invert(); this.ib = rahmen(new Q(), b, n).invert(); this.qa = new Q(); this.qb = new Q(); this.qu = new Q(); }
  /* z: Ziel, p: Richtung des Knies, beides im Raum des Elternknochens */
  loese(z, p) {
    const d = klemm(z.length(), Math.abs(this.l1 - this.l2) + .02, this.l * .997), r = v3.copy(z).normalize(), c = klemm((this.l1 ** 2 + d * d - this.l2 ** 2) / (2 * this.l1 * d), -1, 1), s = Math.sqrt(1 - c * c), o = v4.copy(p).addScaledVector(r, -p.dot(r)).normalize(), n = v5.crossVectors(o, r);
    const k = v1.copy(r).multiplyScalar(c * this.l1).addScaledVector(o, s * this.l1), u = v2.copy(r).multiplyScalar(d).sub(k); rahmen(this.qa, k, n).multiply(this.ia); rahmen(this.qu, u, n).multiply(this.ib); this.qb.copy(this.qa).invert().multiply(this.qu);
  }
}
/* ---------- Feder ---------- */
class Feder { constructor(f, z) { this.w = f * TAU; this.z = z; this.x = 0; this.v = 0; } lauf(ziel, dt) { let r = dt; while (r > 1e-5) { const h = Math.min(r, .012); this.v += ((ziel - this.x) * this.w * this.w - 2 * this.z * this.w * this.v) * h; this.x += this.v * h; r -= h; } return this.x; } }
/* ---------- Stil je Klasse ---------- */
const STIL = {
  tank: { l0: .62, l1: .17, breit: .20, hoch: .15, bob: .040, sway: .050, roll: 5, yaw: 7, brust: 7, vor: 7, tief: .035, zehe: 34, stand: [.235, -.09, .235, .07], aussen: 20, atem: .8, puls: 1.5, schwer: 1.5,
    H: { HR: [34, -62, .86, 0], KR: [12, 22, 0], HL: [2, -32, .64, 10], KL: [-6, 0, 0] }, L: { HR: [30, -60, .84, 0], KR: [18, 30, 0], HL: [4, -26, .62, 14], KL: [-8, 2, 0] }, schwung: [15, 4], h0: 'tr' },
  kaempfer: { l0: .62, l1: .20, breit: .15, hoch: .24, bob: .055, sway: .035, roll: 5, yaw: 11, brust: 12, vor: 16, tief: .03, zehe: 48, stand: [.215, -.13, .205, .11], aussen: 24, atem: 1.2, puls: 1.8, schwer: 1.1,
    H: { HR: [36, -58, .86, 0], KR: [20, -16, 20], HL: [32, -64, .82, 0], KL: [0, 0, 0] }, L: { HR: [52, -84, .90, -10], KR: [128, 6, 30], HL: [18, -58, .70, 0], KL: [0, 0, 0] }, schwung: [12, 42] },
  assassine: { l0: .60, l1: .19, breit: .085, hoch: .26, bob: .030, sway: .018, roll: 4, yaw: 12, brust: 9, vor: 27, tief: .085, zehe: 55, stand: [.15, -.17, .16, .16], aussen: 26, atem: .9, puls: 2.1, schwer: .7, duck: 9, kopf: 24,
    H: { HR: [30, -44, .62, -14], KR: [-24, 16, 0], HL: [24, -30, .66, -14], KL: [-24, 24, 0] }, L: { HR: [44, -128, .84, 20], KR: [152, 4, 0], HL: [44, -128, .84, 20], KL: [152, 4, 0] }, schwung: [9, 9] },
  magier: { l0: .50, l1: .15, breit: .08, hoch: .085, huefte: 84, bob: .024, sway: .016, roll: 3, yaw: 8, brust: 7, vor: 8, tief: .015, zehe: 24, stand: [.12, -.04, .12, .05], aussen: 16, atem: 1.1, puls: 1.3, schwer: .9,
    H: { HR: [34, -34, .82, 0], KR: [4, 82, 0], HL: [40, -58, .80, 0], KL: [0, 10, 0] }, L: { HR: [30, -30, .78, 0], KR: [2, 66, 0], HL: [34, -62, .78, 0], KL: [0, 10, 0] }, schwung: [9, 26] }
};
const KANAL = { pelvis: 3, spine: 3, chest: 3, head: 3, jaw: 3, HR: 4, HL: 4, KR: 3, KL: 3, FL: 5, FR: 5, h: 3 }, NAMEN = Object.keys(KANAL);
/* Wer zuerst zieht: Hüfte vor Rumpf vor Arm vor Waffe */
const NACH = { pelvis: -.022, h: -.018, FL: -.03, FR: -.03, spine: -.010, chest: 0, head: .012, jaw: 0, HR: .006, HL: .006, KR: .016, KL: .016 };
/* Spur: [[zeit, wert], …], dazwischen eine glatte Kurve ohne Ecken und ohne Überschwinger */
function spur(L) {
  const n = L.length, T = L.map(k => k[0]), W = L.map(k => k[1]), m = W.map(w => w.map(() => 0));
  for (let c = 0; c < W[0].length; c++) for (let i = 1; i < n - 1; i++) { const a = (W[i][c] - W[i - 1][c]) / (T[i] - T[i - 1]), b = (W[i + 1][c] - W[i][c]) / (T[i + 1] - T[i]); m[i][c] = a * b <= 0 ? 0 : klemm((a * (T[i + 1] - T[i]) + b * (T[i] - T[i - 1])) / (T[i + 1] - T[i - 1]), -3 * Math.min(Math.abs(a), Math.abs(b)), 3 * Math.min(Math.abs(a), Math.abs(b))); }
  return (t, z) => { if (t <= T[0]) { for (let c = 0; c < z.length; c++) z[c] = W[0][c] || 0; return z; } if (t >= T[n - 1]) { for (let c = 0; c < z.length; c++) z[c] = W[n - 1][c] || 0; return z; } let i = 0; while (T[i + 1] <= t) i++; const h = T[i + 1] - T[i], s = (t - T[i]) / h, s2 = s * s, s3 = s2 * s; for (let c = 0; c < z.length; c++) z[c] = c < W[i].length ? (2 * s3 - 3 * s2 + 1) * W[i][c] + (s3 - 2 * s2 + s) * h * m[i][c] + (3 * s2 - 2 * s3) * W[i + 1][c] + (s3 - s2) * h * m[i + 1][c] : 0; return z; };
}
/* Bewegung: t Treffer, d Dauer, ein Einblenden, aus Beginn des Ausblendens, S Spuren, halten bis Abbruch */
const tat = (o, S) => { const c = Object.assign({ neu: 1, ein: Math.min(.12, (o.t || .3) * .6) }, o, { s: {} }); if (c.aus === undefined) c.aus = c.d * .62; for (const k in S) { if (S[k].some(x => x[1].length > KANAL[k])) throw new Error('Spur ' + k); c.s[k] = spur(S[k]); } return c; };
KZ.TAT = tat;
/* ---------- Gang ---------- */
const FU = { L: [0, 0, 0, 0, 0], R: [0, 0, 0, 0, 0] };
function gang(B, s, dt, e, P) {
  /* Geschwindigkeit im Raum der Figur, geglättet */
  const k = 1 - Math.exp(-dt * 14), ax = e.vx - B.vx, ay = e.vy - B.vy; B.vx += ax * k; B.vy += ay * k; const v = Math.hypot(B.vx, B.vy), a = glatt((v - .12) / 1.1), r = glatt((v - 1.7) / 2);
  const ri0 = B.ri, zu0 = B.zur; if (v > .15) B.ri = Math.atan2(B.vx, B.vy); const w = B.ri / D; if (Math.abs(w) > 112) B.zur = 1; else if (Math.abs(w) < 98) B.zur = 0; if (B.zur !== zu0 || Math.abs(dw(B.ri - ri0)) > .6) B.um = 1;
  let hz = B.zur ? w - Math.sign(w) * 180 : w; hz = klemm(hz, -(s.huefte || 62), s.huefte || 62) * a; B.hy += (hz - B.hy) * (1 - Math.exp(-dt * 11));
  const vw = B.zur ? -1 : 1, L = (s.l0 + s.l1 * v) * (B.zur ? .8 : 1), be = Math.min(mix(.62, .36, r), B.lg * .50 / L), A = L * be; B.ph = (B.ph + v * dt / (2 * L)) % 1; const ph = B.ph, C = Math.cos(TAU * ph), Cs = Math.cos(TAU * (ph - be / 2)), C2 = Math.cos(2 * TAU * (ph - be / 2)), t = B.t, rx = Math.sin(B.ri), ry = -Math.cos(B.ri);
  { const k = 1 - Math.exp(-dt * 7); B.nick = (B.nick || 0) + (e.nick - (B.nick || 0)) * k; B.kampf = (B.kampf || 0) + (e.kampf - (B.kampf || 0)) * (1 - Math.exp(-dt * (e.kampf ? 14 : 5))); B.blick = (B.blick || 0) + (e.blick - (B.blick || 0)) * k; }
  /* Füße */
  for (const [q, g] of [['L', 1], ['R', -1]]) {
    const F = FU[q], p = (ph + (g > 0 ? 0 : .5)) % 1; let l, z = 0, n; const auf = mix(16, 5, r), ab = s.zehe * mix(.75, 1, r);
    if (p < be) { const u = p / be; l = A * (1 - 2 * u); n = -auf * (1 - glatt(u / .22)) + ab * glatt((u - .52) / .48) ** 1.3; }
    else { const u = (p - be) / (1 - be), m = -2 * A * (1 - be) / be * .32, u2 = u * u, u3 = u2 * u; l = (2 * u3 - 3 * u2 + 1) * -A + (u3 - 2 * u2 + u) * m + (3 * u2 - 2 * u3) * A + (u3 - u2) * m; z = s.hoch * mix(.42, 1, r) * Math.sin(Math.PI * u ** .78) ** 1.15; n = mix(ab * (1 + .25 * r * Math.sin(Math.PI * Math.min(1, u * 1.6))), -auf, glatt(u * 1.12)); }
    if (vw < 0) n = p < be ? 14 * (1 - glatt(p / be / .3)) - 8 * glatt((p / be - .7) / .3) : 14 * glatt((p - be) / (1 - be)); l -= .05 * r * vw; const br = mix(s.breit, s.breit * .72, r) * g; const hy = B.hy * D, x = br * Math.cos(hy), y = br * Math.sin(hy);
    F[0] = x + rx * l; F[1] = y + ry * l; F[2] = z; F[3] = n; F[4] = B.hy + g * mix(9, 4, r);
    /* Stand: Füße bleiben beim Umdrehen stehen und setzen einzeln nach */
    const i = g > 0 ? 0 : 2, f = B.fuss[q]; let o = dw(f.y - e.dreh); if (a > .6) { f.y = e.dreh; f.s = 1; o = 0; } else if (f.s >= 1 && Math.abs(o) > 24 * D && B.fuss[g > 0 ? 'R' : 'L'].s >= .6) { f.s = 0; f.v = f.y; } let hb = 0;
    if (f.s < 1) { f.s = Math.min(1, f.s + dt / .26); f.y = f.v + dw(e.dreh - f.v) * glatt(f.s); o = dw(f.y - e.dreh); hb = Math.sin(Math.PI * f.s); } o = klemm(o, -75 * D, 75 * D); const c = Math.cos(o), si = Math.sin(o), sx = s.stand[i] * g, sy = s.stand[i + 1]; const S = [sx * c - sy * si, sx * si + sy * c, hb * .07, hb * 14, s.aussen * g + o / D];
    for (let j = 0; j < 5; j++) F[j] = mix(S[j], F[j], a);
  }
  /* Rumpf */
  const at = Math.sin(t * s.puls), at2 = Math.sin(t * s.puls - .5), ge = Math.sin(t * .47), ru = 1 - a, vv = Math.min(1.35, v / 5), fw = Math.cos(B.ri);
  B.bx.lauf(klemm(ax * 2.2, -7, 7), dt); B.by.lauf(klemm(ay * 2.6, -9, 9), dt); B.bz.lauf(0, dt); B.kl.lauf(klemm(e.gier * v * .5, -9, 9), dt);
  const vor = s.vor * vv * (fw > 0 ? fw : fw * .45) + B.by.x + (s.duck || 0) * (1 - .4 * a), sei = B.bx.x * .8 + B.kl.x + s.vor * .35 * vv * Math.sin(B.ri), hy = B.hy - s.yaw * mix(.6, 1, r) * C * a * vw;
  P.h[0] = s.sway * mix(1, .4, r) * Cs * a + ge * .022 * ru; P.h[1] = -.012 * vor / 10; P.h[2] = -s.tief * mix(.6, 1, a) + mix(.014, -s.bob, r) * C2 * a - .035 * r + at * .005 * ru + B.bz.x;
  P.pelvis[0] = vor * .30; P.pelvis[1] = -s.roll * Cs * a * mix(1, .6, r) + ge * 1.8 * ru + sei * .4; P.pelvis[2] = hy;
  P.spine[0] = vor * .34 + at * .5 * s.atem * ru; P.spine[1] = -P.pelvis[1] * .6 + sei * .3; P.spine[2] = -hy * .5 + s.brust * .45 * C * a * vw;
  P.chest[0] = vor * .36 + at * 1.5 * s.atem - 1.2 * C2 * a; P.chest[1] = -P.pelvis[1] * .5 + sei * .5; P.chest[2] = -hy * .5 + s.brust * .55 * C * a * vw + ge * 1.5 * ru;
  P.head[0] = -vor * .88 - at2 * 1.1 * s.atem + 1.4 * C2 * a + B.nick; P.head[1] = -sei * .8; P.head[2] = -s.brust * C * a * vw + ru * (Math.sin(t * .31) * 7 + Math.sin(t * .83 + 1) * 3) + B.blick;
  /* Arme: gegen die Beine, Unterarm zieht nach */
  for (const [q, g, i] of [['L', 1, 1], ['R', -1, 0]]) { const sw = Math.cos(TAU * ph - .35) * g * vw, H = P['H' + q], K = P['K' + q], a0 = s.H['H' + q], b0 = s.L['H' + q], a1 = s.H['K' + q], b1 = s.L['K' + q], am = s.schwung[i] * a * mix(.7, 1.1, r); const l = glatt((v - 1.2) / 2.2) * (B.zur ? .25 : 1) * (1 - B.kampf * .75);
    H[0] = mix(a0[0], b0[0], l); H[1] = mix(a0[1], b0[1], l) - sw * am + at2 * 1.5 * ru; H[2] = mix(a0[2], b0[2], l) - Math.max(0, -sw) * am * .0022 + at * .006 * ru; H[3] = mix(a0[3], b0[3], l); K[0] = mix(a1[0], b1[0], l) + sei * .5; K[1] = mix(a1[1], b1[1], l) - Math.cos(TAU * ph - .9) * g * vw * am * .5 + C2 * 2.5 * a * r + at2 * 1.2 * ru; K[2] = mix(a1[2], b1[2], l); }
  P.jaw[0] = P.jaw[1] = P.jaw[2] = 0; for (let j = 0; j < 5; j++) { P.FL[j] = FU.L[j]; P.FR[j] = FU.R[j]; }
  /* Luft: Knie anziehen, vor der Landung wieder strecken */
  B.lu += ((e.luft > .04 ? 1 : 0) - B.lu) * (1 - Math.exp(-dt * (e.luft > .04 ? 16 : 26))); if (B.lu > .01) { const u = B.lu, h = klemm(e.steig / 5, -1, 1), au = Math.max(0, h), ab = Math.max(0, -h), F = [[.12, -.16 - .06 * au, .30 - .12 * ab, 22, 6], [-.12, .22 - .12 * ab, .16 - .08 * ab, 46 - 30 * ab, -6]]; for (let j = 0; j < 5; j++) { P.FL[j] = mix(P.FL[j], F[0][j], u); P.FR[j] = mix(P.FR[j], F[1][j], u); } P.spine[0] += (6 + 8 * ab) * u; P.chest[0] += (4 - 10 * au) * u; P.head[0] += (-6 - 8 * ab) * u; for (const q of ['L', 'R']) { P['H' + q][1] += (14 + 22 * ab) * u; P['H' + q][0] += 12 * u; } }
  return a;
}
/* ---------- Figur mit neuem Bewegungsapparat ---------- */
const qz = new THREE.Quaternion();
const leer = () => { const P = {}; for (const n of NAMEN) P[n] = new Array(KANAL[n]).fill(0); return P; }, EIN = { vx: 0, vy: 0, dreh: 0, gier: 0, luft: 0, steig: 0, nick: 0, blick: 0, kampf: 0, boden: null };
function bau(f) {
  const k = f.k, p = n => k[n].userData.p0, B = { f, alt: {}, s: STIL[f.name], vx: 0, vy: 0, ri: 0, hy: 0, ph: 0, zur: 0, t: Math.random() * 20, lu: 0, fuss: { L: { y: 0, s: 1, v: 0 }, R: { y: 0, s: 1, v: 0 } }, bx: new Feder(2.4, .6), by: new Feder(2.2, .55), bz: new Feder(2.6, .5), kl: new Feder(2, .8), P: leer(), aus: leer(), rest: leer(), zs: 1, zd: .2, q: leer(), start: 1, eigen: 5, U: [0, 0], c: [] };
  for (const q of ['L', 'R']) { B['bein' + q] = new Glied(p('shin' + q), p('foot' + q)); B['arm' + q] = new Glied(p('farm' + q), p('hand' + q)); } B.lg = B.beinL.l; { const b = (KZ.FORM && KZ.FORM[f.name] || {}).bein || 1; if (b !== 1) { B.s = Object.assign({}, B.s); B.s.l0 *= .35 + .65 * b; B.s.l1 *= b; B.s.hoch *= b; } } B.kn = p('pelvis').z + p('thighL').z + p('shinL').z + p('footL').z;
  /* lose Teile: Umhang, Schweif */
  for (const [i, n] of ['cape1', 'cape2', 'cape3'].entries()) if (k[n]) B.c.push({ k: k[n], x: new Feder(2.4 - i * .45, .42), y: new Feder(2 - i * .35, .38) }); B.hb = new Q(); B.hz = new V(); return B;
}
const fz = new V(), pol = new V(), hf = new V(), zw = new V();
function zeichne(B, P, bodenL, bodenR) {
  const f = B.f, k = f.k, pe = k.pelvis; drehung(pe.quaternion, ...P.pelvis); const p0 = pe.userData.p0; pe.position.set(p0.x + P.h[0], p0.y + P.h[1], p0.z + P.h[2]);
  /* Füße und Reichweite */
  const T = [];
  for (const [q, g, bo] of [['L', 1, bodenL], ['R', -1, bodenR]]) { const F = P['F' + q], n = F[3] * D, y = F[4] * D, h = B.kn, b = .115, c = .07; let dy, dz; if (n >= 0) { dy = -b + b * Math.cos(n) - h * Math.sin(n); dz = b * Math.sin(n) + h * Math.cos(n); } else { dy = c - c * Math.cos(n) - h * Math.sin(n); dz = -c * Math.sin(n) + h * Math.cos(n); } T.push([new V(F[0] - Math.sin(y) * dy, F[1] + Math.cos(y) * dy, F[2] + dz + bo), q, g, F]); }
  let runter = 0; for (const [z, q, , F] of T) { hf.copy(k['thigh' + q].userData.p0).applyQuaternion(pe.quaternion).add(pe.position); const w = Math.hypot(z.x - hf.x, z.y - hf.y), m = B.lg * .985, hh = Math.sqrt(Math.max(.05, m * m - w * w)), u = hf.z - z.z - hh; if (u > 0) runter = Math.max(runter, u * (1 - glatt((F[2] - .03) / .1))); } pe.position.z -= Math.min(.3, runter);
  qB.copy(pe.quaternion).invert();
  for (const [z, q, g, F] of T) { const L = B['bein' + q]; hf.copy(k['thigh' + q].userData.p0).applyQuaternion(pe.quaternion).add(pe.position); zw.copy(z).sub(hf); const l = L.l * .995; if (zw.length() > l) zw.setLength(l); zw.applyQuaternion(qB); const y = (F[4] * .55 + P.pelvis[2] * .45) * D; pol.set(Math.sin(y) + g * .10, -Math.cos(y), .15).applyQuaternion(qB); L.loese(zw, pol); k['thigh' + q].quaternion.copy(L.qa); k['shin' + q].quaternion.copy(L.qb); q3.copy(pe.quaternion).multiply(L.qu).invert(); k['foot' + q].quaternion.copy(q3).multiply(drehung(q1, F[3], 0, F[4])); }
  { const m = B.s.kopf; if (m && P.head[0] < 0) P.head[0] = -m * Math.tanh(-P.head[0] / m); }
  drehung(k.spine.quaternion, ...P.spine); drehung(k.chest.quaternion, ...P.chest); if (k.neck) drehung(k.neck.quaternion, P.head[0] * .35, P.head[1] * .35, P.head[2] * .4); drehung(k.head.quaternion, P.head[0] * .65, P.head[1] * .65, P.head[2] * .6); if (k.jaw) drehung(k.jaw.quaternion, ...P.jaw);
  for (const [q, g] of [['L', 1], ['R', -1]]) {
    const H = P['H' + q], K = P['K' + q], L = B['arm' + q], a = H[0] * D, e = H[1] * D, r = klemm(H[2], .3, .99) * L.l; zw.set(g * Math.sin(a) * Math.cos(e), -Math.cos(a) * Math.cos(e), Math.sin(e)); /* Ellbogen: dreht mit dem Arm, kippt deshalb nie um */ pol.set(g * .5, 0, -.87).applyAxisAngle(fz.set(1, 0, 0), -e).applyAxisAngle(fz.set(0, 0, 1), g * a).applyAxisAngle(zw, g * H[3] * D); zw.multiplyScalar(r); L.loese(zw, pol); k['uarm' + q].quaternion.copy(L.qa); k['farm' + q].quaternion.copy(L.qb);
    /* Waffe: Richtung im Raum der Brust; das Handgelenk geht mehr als die Hälfte mit */
    q1.setFromAxisAngle(fz.set(0, 0, 1), g * K[0] * D).multiply(q2.setFromAxisAngle(fz.set(1, 0, 0), -K[1] * D)).multiply(q2.setFromAxisAngle(fz.set(0, 1, 0), g * K[2] * D)); q2.copy(L.qu).invert().multiply(q1); if (q2.w < 0) q2.set(-q2.x, -q2.y, -q2.z, -q2.w);
    k['hand' + q].quaternion.identity().slerp(q2, .62); k['grip' + q].quaternion.copy(k['hand' + q].quaternion).invert().multiply(q2);
  }
}
KZ.BEWEG = {
  STIL, kann: n => !!STIL[n],
  /* laufende Bewegung sofort loslassen, die Haltung läuft weich in den Stand oder Lauf */
  los(f, t = .3) { if (f.B) KZ.BEWEG.spiele(f, { t: t * 1.25 }, 1); f.clip = null; },
  /* Treffer: Oberkörper federt weg, Knie geben nach */
  stoss(f, x, y, z) { const B = f.B; if (B) { B.bx.v += x; B.by.v += y; B.bz.v += z; } },
  /* neue Bewegung beginnt: der Rest der alten läuft weich aus */
  spiele(f, c, tempo) { const B = f.B; if (B) { for (const n of NAMEN) for (let i = 0; i < KANAL[n]; i++) B.rest[n][i] = B.aus[n][i]; B.zs = 0; B.zd = Math.min(c.neu ? .2 : 1, Math.max(.1, (c.t || .3) / tempo * .8)); } },
  lauf(f, dt, v) {
    const B = f.B || (f.B = bau(f)), s = B.s, e = f.ein || EIN, P = B.P; B.t += dt; const sc = f.g.scale.x || 1; let a;
    if (f.ein) { const m = Object.assign({}, e, { vx: e.vx / sc, vy: e.vy / sc }); if (B.start) { B.fuss.L.y = B.fuss.R.y = e.dreh; B.start = 0; } a = gang(B, s, dt, m, P); if (B.war > .04 && e.luft <= .04) B.bz.v -= Math.min(2.6, 1 + Math.abs(B.st) * .22) * s.schwer; B.war = e.luft; B.st = e.steig; } else a = gang(B, s, dt, Object.assign({}, EIN, { vy: v / sc }), P);
    /* plötzlich andere Richtung: weich hinüber statt umspringen */
    if (B.um) { B.um = 0; KZ.BEWEG.spiele(f, { t: .24, neu: 1 }, 1); }
    /* Eigenart im Stehen */
    if (!f.clip && a < .1 && !e.kampf && !(e.luft > .04)) { B.eigen -= dt; if (B.eigen < 0) { B.eigen = 9 + Math.random() * 6; const c = KZ.CLIP['ruhe_' + f.name]; if (c) f.spiele(c); } } else if (a > .3 && B.eigen < 3) B.eigen = 3;
    if (f.clip && f.clip.c.ruhe && (a > .2 || e.kampf)) KZ.BEWEG.los(f, .25);
    const C = f.clip; if (C) { C.t += dt * C.tempo; const c = C.c; 
      const end = c.halten ? 1 : 1 - glatt((C.t - c.aus) / (c.d - c.aus)), w = glatt(C.t / c.ein) * end;
      for (const n in c.s) { const z = c.s[n](C.t - NACH[n], B.q[n]), p = P[n], m = w * (n === 'FL' || n === 'FR' ? c.fuss ? 1 : 1 - Math.max(a * (c.luft ? 1 - B.lu : 1), B.lu * (c.luft ? 0 : 1)) : n === 'h' ? 1 - a * .7 : n === 'pelvis' ? 1 - a * .55 : 1), plus = n === 'pelvis' || n === 'spine' || n === 'chest' || n === 'head' || n === 'h'; for (let i = 0; i < p.length; i++) p[i] = plus ? p[i] * (1 - m * .55) + z[i] * m : mix(p[i], c.kreis && n[0] === 'K' && i < 2 ? p[i] + dg(z[i] - p[i]) : z[i], m); }
      if (!c.halten && C.t >= c.d) f.clip = null; }
    /* Übergang: Abstand zur vorigen Haltung klingt ab */
    if (B.zs === 0) { for (const n of NAMEN) for (let i = 0; i < KANAL[n]; i++) B.rest[n][i] = n[0] === 'K' && i < 2 ? dg(B.rest[n][i] - P[n][i]) : B.rest[n][i] - P[n][i]; B.zs = 1e-4; } if (B.zs < 1) { B.zs = Math.min(1, B.zs + dt / B.zd); const w = 1 - glatt(B.zs); for (const n of NAMEN) for (let i = 0; i < KANAL[n]; i++) P[n][i] += B.rest[n][i] * w; }
    for (const n of NAMEN) for (let i = 0; i < KANAL[n]; i++) B.aus[n][i] = P[n][i];
    /* Boden unter jedem Fuß */
    if (e.boden && e.luft <= .04) { const c = Math.cos(e.dreh), si = Math.sin(e.dreh); for (const [i, F] of [P.FL, P.FR].entries()) { const x = F[0] * sc, y = -F[1] * sc, h = klemm(e.boden(x * c + y * si, -x * si + y * c) / sc, -.28, .28); B.U[i] += (h - B.U[i]) * (1 - Math.exp(-dt * 18)); } P.h[2] += Math.min(0, Math.min(B.U[0], B.U[1])) * .85; } else { B.U[0] *= .85; B.U[1] *= .85; }
    zeichne(B, P, B.U[0], B.U[1]);
    /* kein Gelenk darf in einem Bild umspringen: Drehtempo begrenzt */
    if (dt > 1e-4) for (const n of ['uarmL', 'farmL', 'handL', 'gripL', 'uarmR', 'farmR', 'handR', 'gripR', 'thighL', 'shinL', 'thighR', 'shinR']) { const b = f.k[n]; if (!b) continue; const z = B.alt[n]; if (z) { qz.copy(b.quaternion); b.quaternion.copy(z).rotateTowards(qz, dt * (n[0] === 't' || n[0] === 's' ? 40 : 34)); z.copy(b.quaternion); } else B.alt[n] = b.quaternion.clone(); }
    /* Umhang und Schweif hängen nach */
    if (B.c.length) { const v2_ = Math.hypot(B.vx, B.vy), g = e.gier || 0, vz = B.vy, hz = P.h[2], sp = dt > 1e-4 ? (hz - (B.hv || hz)) / dt : 0; B.hv = hz; const co = P.chest[0] + P.spine[0] + P.pelvis[0], tw = P.chest[2] + P.spine[2] + P.pelvis[2], dtw = dt > 1e-4 ? klemm((tw - (B.tw === undefined ? tw : B.tw)) / dt, -500, 500) : 0; B.tw = tw; for (const [i, c] of B.c.entries()) { const t = B.t, wi = Math.min(1, v2_ / 4); const x = c.x.lauf((i ? 0 : -co * .75) + klemm(vz, -2, 8) * (i ? 3.2 : 4.6) - klemm(sp, -3, 3) * 9 - e.steig * (e.luft > .04 ? 4 : 0) + Math.sin(t * (1.7 + 4 * wi) - i * 1.1) * (1.5 + 3 * wi) * (i + 1) * .6, dt), y = c.y.lauf(klemm(-g * 5 - dtw * .035, -26, 26) + Math.sin(t * 1.3 - i * .9) * 2.2 - B.vx * 2, dt); drehung(c.k.quaternion, klemm(x, i ? -14 : -6, 62), y * .5, y * .6); } }
  }
};
})();
