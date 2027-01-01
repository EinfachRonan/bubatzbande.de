// Alle Geräusche werden live erzeugt, keine Audiodateien.
let ctx, aus, rauschen, an = true;
export function tonStart() {
  if (ctx) { ctx.resume(); return; }
  const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
  try {
    ctx = new A(); aus = ctx.createGain(); aus.gain.value = .5; const k = ctx.createDynamicsCompressor(); aus.connect(k).connect(ctx.destination);
    rauschen = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate); const d = rauschen.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; ctx.resume();
  } catch { ctx = null; }
}
export function tonAn(v) { an = v; if (aus) aus.gain.value = v ? .5 : 0; }
function zisch(f1, f2, dauer, laut, q = 1.2, start = 0) {
  const t = ctx.currentTime + start, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = rauschen; f.type = 'bandpass'; f.Q.value = q;
  f.frequency.setValueAtTime(f1, t); f.frequency.exponentialRampToValueAtTime(f2, t + dauer); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(laut, t + dauer * .25); g.gain.exponentialRampToValueAtTime(.0001, t + dauer);
  s.connect(f).connect(g).connect(aus); s.start(t, Math.random() * .5, dauer + .05);
}
function klang(f1, f2, dauer, laut, art = 'sine', start = 0) {
  const t = ctx.currentTime + start, o = ctx.createOscillator(), g = ctx.createGain(); o.type = art; o.frequency.setValueAtTime(f1, t); o.frequency.exponentialRampToValueAtTime(f2, t + dauer);
  g.gain.setValueAtTime(laut, t); g.gain.exponentialRampToValueAtTime(.0001, t + dauer); o.connect(g).connect(aus); o.start(t); o.stop(t + dauer + .02);
}
const T = {
  muenze: () => { klang(1560, 1580, .09, .1, 'triangle'); klang(2340, 2350, .14, .08, 'sine', .04); }, klick: () => klang(520, 700, .07, .16, 'triangle'),
  schwung: () => zisch(700 + Math.random() * 200, 2600, .16, .35),
  schwer: () => zisch(300, 1800, .3, .5),
  treffer: () => { zisch(1800, 300, .12, .8, .8); klang(190, 60, .14, .7, 'triangle'); },
  krit: () => { zisch(2600, 300, .18, 1, .7); klang(240, 45, .24, .9, 'triangle'); klang(1500, 900, .1, .12, 'square'); },
  beben: () => { klang(120, 28, .5, 1.1); zisch(500, 90, .45, .9, .6); },
  block: () => { klang(880, 820, .25, .25, 'triangle'); klang(1370, 1300, .18, .16, 'square'); zisch(3200, 1200, .08, .6); },
  perfekt: () => { klang(1320, 1310, .7, .3, 'triangle'); klang(1980, 1970, .9, .22); klang(2640, 2630, .5, .1, 'square'); zisch(5000, 2000, .1, .7); },
  rolle: () => zisch(400, 900, .28, .4, .7),
  schaden: () => { klang(150, 50, .25, .9, 'sawtooth'); zisch(900, 200, .15, .7, .7); },
  voll: () => { klang(660, 990, .18, .2, 'triangle'); klang(990, 1320, .25, .15, 'sine', .08); },
  trank: () => { for (let i = 0; i < 4; i++) klang(420 + i * 160, 560 + i * 160, .16, .18, 'sine', i * .07); },
  fund: () => { klang(784, 790, .12, .18, 'triangle'); klang(1175, 1180, .2, .16, 'triangle', .08); }, horn: () => { klang(196, 200, .7, .35, 'sawtooth'); klang(294, 300, .7, .22, 'sawtooth', .08); },
  leer: () => klang(150, 110, .12, .2, 'square'),
  erwacht: () => { klang(55, 85, 1.5, .55, 'sawtooth'); for (let i = 0; i < 9; i++) zisch(2200, 900, .05, .35, 4, .15 + i * .15 + Math.random() * .06); },
  gefahr: () => klang(230, 330, .3, .22, 'sawtooth'),
  sieg: () => [392, 523, 659, 784, 1046].forEach((f, i) => { klang(f, f, .7, .2, 'triangle', i * .11); klang(f / 2, f / 2, .7, .12, 'sine', i * .11); }),
  tod: () => [330, 262, 196, 131].forEach((f, i) => klang(f, f * .97, .6, .22, 'triangle', i * .2)),
};
export function ton(n) { if (ctx && an && ctx.state === 'running') try { T[n](); } catch { /* Ton ist nie wichtig genug zum Abstürzen */ } }
