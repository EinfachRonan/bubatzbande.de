// Vier Kleider für dieselbe Karte: gemalt auf eine Land- und eine Meer-Leinwand.
import { kontinentGrenzen } from './karte.js';
export const skins = {
  edelholz: { name: 'Edelholz', neutral: '#8d8478', frei: '#c9a877', grund: '#1a0d07', seite: '#d9a441', metall: '#e3ae4c', farben: ['#cf2a30', '#e2a422', '#2b72c4', '#4d9a42', '#8250bd'], licht: 1.1, umgebung: .5, kante: '#c9963f',
    arena: ['#123f3a', '#2c160b'], wuerfel: [['#c5262d', '#fff'], ['#2a6fbd', '#fff']], pfeil: '#ffd98a', rau: .0, rahmen: true, holz: true, schrift: ['Marcellus', '700', 'Jost', '500'], schild: ['rgba(38,18,8,.94)', '#fbe9c6', '#fff8e8'] },
  klassisch: { name: 'Klassisch', neutral: '#aebbb9', frei: '#e8dcc4', grund: '#0b5563', seite: '#2b1b3d', metall: '#fff0d4', farben: ['#f2557c', '#ffc93f', '#4aa8ff', '#6fd45f', '#b58cff'], licht: 1.05, umgebung: .5, kante: '#231432',
    arena: ['#4a2f69', '#2b1b3d'], wuerfel: [['#ff7a4d', '#2a1020'], ['#fff6e6', '#231432']], pfeil: '#ff7a4d', rau: .42 },
  spieltisch: { name: 'Spieltisch', neutral: '#9a9488', frei: '#d8c7a4', grund: '#2a160c', seite: '#5b3518', metall: '#e3b75c', farben: ['#c8324f', '#e0a01f', '#2f77bf', '#4c9440', '#7d58b8'], licht: 1.1, umgebung: .75, kante: '#3a2010',
    arena: ['#1f5c45', '#5b3518'], wuerfel: [['#b3202f', '#fff3dc'], ['#f7ecd6', '#3a2010']], pfeil: '#f4cf78', rau: .3, rahmen: true },
  neon: { name: 'Neon-Nacht', neutral: '#8f95b8', frei: '#3a3860', grund: '#07060f', seite: '#120f24', metall: '#dff7ff', farben: ['#ff3d7f', '#ffd23d', '#29b6ff', '#5dff7a', '#b36bff'], licht: .5, umgebung: .5, kante: '#07060f',
    arena: ['#15112b', '#0a0818'], wuerfel: [['#ff3d7f', '#ffffff'], ['#17324d', '#9fe8ff']], pfeil: '#ffffff', rau: .35, leuchten: .62 },
  schatzkarte: { name: 'Schatzkarte', neutral: '#9c9384', frei: '#e6d3a6', grund: '#33211a', seite: '#7a5230', metall: '#d8b36a', farben: ['#c4473d', '#d99a26', '#3d7f94', '#6d8b3c', '#815a86'], licht: 1.05, umgebung: .45, kante: '#4a2c1a',
    arena: ['#dcbf8a', '#6b4427'], wuerfel: [['#9c2f28', '#f7e6c0'], ['#f3e2bb', '#3b2415']], pfeil: '#8c1f1a', rau: .5, blatt: true }
};
/** Maserung aus Blender, grau, wird je Fläche eingefärbt. Fehlt das Bild, bleibt die Fläche glatt. */
export const maserung = new Image(); export const holzBereit = new Promise(ok => { maserung.onload = maserung.onerror = () => ok(); maserung.src = new URL('holz.jpg', import.meta.url); });
/** Fläche mit gebeiztem Holz füllen: `dreh` dreht die Faser, `zug` ist die Größe eines Bildes */
export function beize(x, farbe, [X, Y, B, H], { dreh = 0, zug = 420, kraft = 1, vx = 0, vy = 0 } = {}) {
  x.fillStyle = farbe; x.fillRect(X, Y, B, H); if (!maserung.naturalWidth) return; x.save(); x.beginPath(); x.rect(X, Y, B, H); x.clip(); x.globalCompositeOperation = 'multiply'; x.globalAlpha = kraft; x.translate(X + B / 2, Y + H / 2); x.rotate(dreh);
  const r = Math.hypot(B, H) / 2, h = zug * 2 / 3; for (let i = Math.floor((-r - vx) / zug); i * zug + vx < r; i++) for (let j = Math.floor((-r - vy) / h); j * h + vy < r; j++) { x.save(); x.translate(i * zug + vx + zug / 2, j * h + vy + h / 2); x.scale(i & 1 ? -1 : 1, j & 1 ? -1 : 1); x.drawImage(maserung, -zug / 2 - .3, -h / 2 - .3, zug + .6, h + .6); x.restore(); }
  x.restore();
}
export const mische = (a, b, t) => '#' + [1, 3, 5].map(i => Math.round(parseInt(a.slice(i, i + 2), 16) * (1 - t) + parseInt(b.slice(i, i + 2), 16) * t).toString(16).padStart(2, '0')).join('');
const _kasten = new Map();
export function kasten(g) { let k = _kasten.get(g.id); if (!k) { const z = g.pfad.match(/-?[\d.]+/g).map(Number), xs = z.filter((_, i) => i % 2 === 0), ys = z.filter((_, i) => i % 2), x = Math.min(...xs), y = Math.min(...ys); _kasten.set(g.id, k = [x, y, Math.max(...xs) - x, Math.max(...ys) - y]); } return k; }
export const RAND = 80; // Meer ragt über die Karte hinaus
export const spielerFarbe = (skin, f) => skins[skin].farben[f] ?? (f === 'neutral' ? skins[skin].neutral : skins[skin].frei);
const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
let _rauschen;
export function rauschen(w = 1024, h = 576) {
  if (_rauschen) return _rauschen;
  const z = rnd(77), netz = Array.from({ length: 5 }, () => Float32Array.from({ length: 4096 }, z)), c = document.createElement('canvas'); c.width = w; c.height = h;
  const x = c.getContext('2d'), im = x.createImageData(w, h), glatt = t => t * t * (3 - 2 * t);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    let v = 0, a = .5;
    for (let o = 0; o < 5; o++) { const f = (6 << o) / 576, X = i * f, Y = j * f, x0 = X | 0, y0 = Y | 0, u = glatt(X - x0), q = glatt(Y - y0), g = (p, r) => netz[o][((p * 57 + r * 131) & 4095)];
      v += a * ((g(x0, y0) * (1 - u) + g(x0 + 1, y0) * u) * (1 - q) + (g(x0, y0 + 1) * (1 - u) + g(x0 + 1, y0 + 1) * u) * q); a *= .55; }
    const k = (j * w + i) * 4, b = Math.max(0, Math.min(255, (v / 1.1 - .5) * 420 + 128)); im.data[k] = im.data[k + 1] = im.data[k + 2] = b; im.data[k + 3] = 255;
  }
  x.putImageData(im, 0, 0); return _rauschen = c;
}
export function holz(x, w, h, ton, bretter = 5) {
  const z = rnd(41); x.fillStyle = ton[0]; x.fillRect(0, 0, w, h);
  for (let b = 0; b < bretter; b++) { const y0 = b * h / bretter, bh = h / bretter; x.save(); x.beginPath(); x.rect(0, y0, w, bh); x.clip();
    x.globalAlpha = .1 + z() * .22; x.fillStyle = ton[2]; x.fillRect(0, y0, w, bh);
    for (let i = 0; i < 46; i++) { const y = y0 + z() * bh, a = 3 + z() * 9, ph = z() * 6; x.globalAlpha = .06 + z() * .16; x.strokeStyle = ton[1]; x.lineWidth = 1 + z() * 3; x.beginPath();
      for (let u = 0; u <= w; u += w / 40) x.lineTo(u, y + Math.sin(u / w * 5 + ph) * a + Math.sin(u / w * 13 + ph) * a * .3); x.stroke(); }
    x.globalAlpha = .7; x.fillStyle = ton[1]; x.fillRect(0, y0, w, 3); x.restore(); }
  x.globalAlpha = 1;
}
const mal = (x, f, k = 1) => { x.save(); x.globalAlpha = k; f(); x.restore(); };
function rausch(x, art, k, X, Y, W, H) { mal(x, () => { x.globalCompositeOperation = art; x.drawImage(rauschen(), X, Y, W, H); }, k); }

/** Farbband innen am Rand jedes Kontinents, durchsichtig, halbe Auflösung. Zeigt, was für den Bonus zusammengehört. */
let _band;
export function kontinentBand(karte, P) {
  if (_band) return _band;
  const neu = () => { const c = document.createElement('canvas'); c.width = 1600; c.height = 900; return c; }, aus = neu(), x = aus.getContext('2d'), loch = neu(), y = loch.getContext('2d');
  for (const k of karte.kontinente) {
    const teil = new Path2D(), meine = karte.gebiete.filter(g => g.kontinent === k.id); for (const g of meine) teil.addPath(P.get(g.id));
    y.globalCompositeOperation = 'source-over'; y.fillStyle = '#000'; y.fillRect(0, 0, 1600, 900); y.globalCompositeOperation = 'destination-out'; y.lineWidth = 2.5; y.lineJoin = 'round'; y.stroke(teil); for (const g of meine) y.fill(P.get(g.id), 'evenodd');
    x.save(); x.clip(teil, 'evenodd'); x.shadowColor = k.farbe; for (const [b, n] of [[4, 6], [14, 3]]) { x.shadowBlur = b; for (let i = 0; i < n; i++) x.drawImage(loch, 0, 0); } x.restore();
  }
  return _band = aus;
}
/** Land: 1600 x 900 Einheiten, mass = Pixel je Einheit. `nur`: nur dieses Rechteck neu malen */
export function maleLand(cv, skin, karte, P, stand, mass, nur) {
  const S = skins[skin], x = cv.getContext('2d'); x.setTransform(mass, 0, 0, mass, 0, 0); x.save(); if (nur) { x.beginPath(); x.rect(...nur); x.clip(); }
  const trifft = g => { if (!nur) return true; const [a, b, c, d] = kasten(g); return a < nur[0] + nur[2] && a + c > nur[0] && b < nur[1] + nur[3] && b + d > nur[1]; }, gebiete = karte.gebiete.filter(trifft); x.lineJoin = x.lineCap = 'round';
  x.fillStyle = S.seite; x.fillRect(0, 0, 1600, 900);
  const farbe = g => spielerFarbe(skin, stand[g.id].f);
  for (const g of gebiete) { const p = P.get(g.id), f = farbe(g), [ax, ay] = g.anker;
    x.save(); x.clip(p, 'evenodd');
    if (skin === 'edelholz') { // Intarsien: jedes Gebiet ein eigenes Stück Holz mit eigener Faserrichtung
      const k = kasten(g), n = karte.gebiete.indexOf(g), q = [k[0] - 4, k[1] - 4, k[2] + 8, k[3] + 8]; beize(x, mische(f, '#2a0d04', .14), q, { dreh: [-.16, .3, -.42, .1, .5, -.28][n % 6], zug: 460, vx: n * 71 % 400, vy: n * 113 % 280 });
      x.globalCompositeOperation = 'soft-light'; const v = x.createRadialGradient(ax, ay, 8, ax, ay, 130); v.addColorStop(0, 'rgba(255,235,200,.5)'); v.addColorStop(1, 'rgba(30,8,0,.45)'); x.fillStyle = v; x.fillRect(...q); x.globalCompositeOperation = 'source-over';
      x.strokeStyle = 'rgba(28,9,2,.3)'; x.lineWidth = 15; x.stroke(p); x.strokeStyle = 'rgba(28,9,2,.5)'; x.lineWidth = 6; x.stroke(p);
    } else if (skin === 'neon') {
      x.fillStyle = '#0f0c20'; x.fillRect(0, 0, 1600, 900); x.globalAlpha = .26; x.fillStyle = f; x.fillRect(0, 0, 1600, 900);
      for (const [b, a] of [[44, .1], [28, .15], [15, .28], [7, .65]]) { x.globalAlpha = a; x.strokeStyle = f; x.lineWidth = b; x.stroke(p); }
      x.globalAlpha = 1; x.strokeStyle = '#ffffff'; x.lineWidth = 1.6; x.stroke(p);
    } else if (skin === 'schatzkarte') {
      x.fillStyle = '#ecd6a4'; x.fillRect(0, 0, 1600, 900); x.globalAlpha = .5; x.fillStyle = f; x.fillRect(0, 0, 1600, 900);
      x.globalAlpha = .3; x.strokeStyle = f; x.lineWidth = 26; x.stroke(p); x.globalAlpha = .5; x.lineWidth = 12; x.stroke(p);
      x.globalAlpha = 1; x.strokeStyle = '#4a2c1a'; x.lineWidth = 3.4; x.stroke(p);
    } else if (skin === 'spieltisch') {
      const v = x.createRadialGradient(ax, ay, 5, ax, ay, 120); x.fillStyle = f; x.fillRect(0, 0, 1600, 900);
      v.addColorStop(0, 'rgba(255,240,205,.34)'); v.addColorStop(1, 'rgba(40,15,0,.2)'); x.fillStyle = v; x.fillRect(0, 0, 1600, 900);
      x.strokeStyle = 'rgba(40,18,6,.5)'; x.lineWidth = 11; x.stroke(p); x.strokeStyle = '#f0ce82'; x.lineWidth = 4; x.stroke(p);
    } else { x.fillStyle = f; x.fillRect(0, 0, 1600, 900); x.strokeStyle = 'rgba(255,255,255,.3)'; x.lineWidth = 9; x.stroke(p); x.strokeStyle = '#231432'; x.lineWidth = 3; x.stroke(p); }
    x.restore();
  }
  if (skin === 'schatzkarte') { // kleine Tuscheberge
    rausch(x, 'multiply', .38, 0, 0, 1600, 900); const z = rnd(9); x.strokeStyle = '#4a2c1a'; x.lineWidth = 1.5;
    for (const g of gebiete) for (let i = 0; i < 26; i++) { const X = g.anker[0] + (z() - .5) * 190, Y = g.anker[1] + (z() - .5) * 150, d = Math.hypot(X - g.anker[0], Y - g.anker[1]);
      if (d < 42 || Math.abs(Y - g.anker[1] - 34) < 16 || ![[-12, 4], [12, 4], [0, -14]].every(o => x.isPointInPath(P.get(g.id), (X + o[0]) * mass, (Y + o[1]) * mass, 'evenodd'))) continue;
      if (i % 5 > 1) continue; x.globalAlpha = .6; x.beginPath(); x.moveTo(X - 9, Y + 4); x.lineTo(X - 1, Y - 9); x.lineTo(X + 8, Y + 4); x.moveTo(X - 1, Y - 9); x.lineTo(X + 2, Y + 3); x.moveTo(X + 2, Y - 5); x.lineTo(X + 5, Y + 3); x.stroke(); }
    x.globalAlpha = 1;
  }
  if (skin === 'spieltisch') rausch(x, 'soft-light', .55, 0, 0, 1600, 900);
  if (skin === 'klassisch') rausch(x, 'soft-light', .22, 0, 0, 1600, 900);
  x.globalAlpha = skin === 'edelholz' ? .5 : skin === 'schatzkarte' ? .8 : .92; x.drawImage(kontinentBand(karte, P), 0, 0, 1600, 900); x.globalAlpha = 1;
  // Kontinentgrenzen
  x.strokeStyle = { neon: '#ffffff', schatzkarte: '#7c1f18', spieltisch: '#fff0c4', klassisch: '#fff6e6', edelholz: '#ffdf9a' }[skin]; x.lineWidth = skin === 'neon' ? 2.4 : skin === 'edelholz' ? 5 : 4;
  if (skin === 'schatzkarte') x.setLineDash([9, 7]); x.stroke(new Path2D(kontinentGrenzen)); x.setLineDash([]);
  x.restore();
}

/** Meer: Karte plus RAND ringsum */
export function maleMeer(cv, skin, karte, P, mass) {
  const S = skins[skin], x = cv.getContext('2d'), W = 1600 + 2 * RAND, H = 900 + 2 * RAND; x.setTransform(mass, 0, 0, mass, RAND * mass, RAND * mass); x.lineJoin = x.lineCap = 'round';
  const alle = new Path2D(); for (const g of karte.gebiete) alle.addPath(P.get(g.id));
  const ring = (f, b, a = 1) => mal(x, () => { x.strokeStyle = f; x.lineWidth = b; x.stroke(alle); }, a);
  x.fillStyle = { klassisch: '#0b5563', spieltisch: '#14444f', neon: '#07060f', schatzkarte: '#e2c68f', edelholz: '#083642' }[skin]; x.fillRect(-RAND, -RAND, W, H);
  if (skin === 'edelholz') { const v = x.createRadialGradient(800, 420, 200, 800, 450, 1050); v.addColorStop(0, '#0d5f6d'); v.addColorStop(1, '#052c3a'); x.fillStyle = v; x.fillRect(-RAND, -RAND, W, H);
    ring('#1a7480', 64, .2); ring('#22838d', 38, .2); ring('#3a9fa3', 16, .22); rausch(x, 'soft-light', .75, -RAND, -RAND, W, H); rausch(x, 'overlay', .25, -500, -300, W * 1.7, H * 1.7);
    x.strokeStyle = 'rgba(227,174,76,.13)'; x.lineWidth = 1.4; for (let i = 0; i <= 1600; i += 160) { x.beginPath(); x.moveTo(i, -40); x.lineTo(i, 940); x.stroke(); } for (let i = 130; i <= 900; i += 160) { x.beginPath(); x.moveTo(-40, i); x.lineTo(1640, i); x.stroke(); }
    mal(x, () => kompass(x, 445, 640, 74, '#e3ae4c', '#0b3a45'), .55); x.strokeStyle = '#d9a441'; x.lineWidth = 4; x.strokeRect(-46, -46, 1692, 992); x.lineWidth = 1.5; x.strokeRect(-37, -37, 1674, 974); }
  if (skin === 'klassisch') { ring('#10626f', 62); ring('#17727f', 38); ring('#2a94a0', 18); }
  if (skin === 'spieltisch') { ring('#1b5561', 66); ring('#236672', 40); ring('#3a8088', 18); rausch(x, 'soft-light', .8, -RAND, -RAND, W, H);
    x.strokeStyle = 'rgba(240,206,130,.16)'; x.lineWidth = 1.5; for (let i = 0; i <= 1600; i += 100) { x.beginPath(); x.moveTo(i, -40); x.lineTo(i, 940); x.stroke(); } for (let i = 0; i <= 900; i += 100) { x.beginPath(); x.moveTo(-40, i); x.lineTo(1640, i); x.stroke(); }
    x.strokeStyle = '#d9b062'; x.lineWidth = 4; x.strokeRect(-46, -46, 1692, 992); x.lineWidth = 1.5; x.strokeRect(-37, -37, 1674, 974); }
  if (skin === 'neon') { x.strokeStyle = 'rgba(92,86,190,.2)'; x.lineWidth = 1.2; for (let i = -RAND; i <= W; i += 40) { x.beginPath(); x.moveTo(i, -RAND); x.lineTo(i, H); x.stroke(); } for (let i = -RAND; i <= H; i += 40) { x.beginPath(); x.moveTo(-RAND, i); x.lineTo(W, i); x.stroke(); }
    for (const [b, a] of [[90, .05], [60, .08], [36, .13], [18, .22]]) ring('#4b5cff', b, a); }
  if (skin === 'schatzkarte') { const cx = 420, cy = 560;
    mal(x, () => { x.strokeStyle = '#7a4a26'; x.lineWidth = 1.2; for (let i = 0; i < 32; i++) { const a = i * Math.PI / 16; x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx + Math.cos(a) * 2200, cy + Math.sin(a) * 2200); x.stroke(); } }, .3);
    ring('#c79f63', 40, .45); ring('#a9763f', 20, .4);
    mal(x, () => { const z = rnd(23); x.strokeStyle = '#6d4322'; x.lineWidth = 1.6; for (let i = 0; i < 210; i++) { const X = z() * 1640 - 20, Y = z() * 920 - 10; x.beginPath(); x.arc(X, Y, 7, 3.6, 5.8); x.arc(X + 13, Y, 7, 3.6, 5.8); x.stroke(); } }, .38);
    rausch(x, 'multiply', .42, -RAND, -RAND, W, H);
    kompass(x, 445, 640, 74);
    const v = x.createRadialGradient(800, 450, 520, 800, 450, 1060); v.addColorStop(0, 'rgba(110,62,20,0)'); v.addColorStop(1, 'rgba(82,40,12,.62)'); x.fillStyle = v; x.fillRect(-RAND, -RAND, W, H);
    x.strokeStyle = '#5a3319'; x.lineWidth = 3; x.strokeRect(-34, -34, 1668, 968); x.setLineDash([26, 26]); x.lineWidth = 7; x.strokeRect(-43, -43, 1686, 986); x.setLineDash([]); }
  // Seewege
  x.strokeStyle = { neon: '#8fe9ff', schatzkarte: '#8c1f1a', spieltisch: '#f0ce82', klassisch: '#fff6e6', edelholz: '#ffd98a' }[skin]; x.lineWidth = 4; x.setLineDash(skin === 'schatzkarte' ? [10, 9] : [.1, 9]);
  for (const s of karte.seewege) for (const p of s.pfade) x.stroke(new Path2D(p)); x.setLineDash([]);
}
function kompass(x, X, Y, r, dunkel = '#4a2612', hellF) { x.save(); x.translate(X, Y); x.strokeStyle = dunkel; x.lineWidth = 2; for (const q of [.62, .7]) { x.beginPath(); x.arc(0, 0, r * q, 0, 7); x.stroke(); }
  for (let i = 0; i < 8; i++) { const l = i % 2 ? r * .62 : r; x.save(); x.rotate(i * Math.PI / 4); for (const s of [-1, 1]) { x.beginPath(); x.moveTo(0, -l); x.lineTo(s * r * .15, -r * .15); x.lineTo(0, 0); x.closePath(); x.fillStyle = s < 0 ? (i ? dunkel : hellF ? dunkel : '#8c1f1a') : hellF ?? '#f0dcae'; x.fill(); x.stroke(); } x.restore(); }
  x.fillStyle = dunkel; x.font = hellF ? '22px Marcellus, serif' : '20px Lilita, sans-serif'; x.textAlign = 'center'; x.fillText('N', 0, -r - 7); x.restore(); }
