/* KERKERZEIT – alle Klänge live erzeugt (Web Audio), keine Audiodateien. */
'use strict';
(() => {
let A = null, aus, mus, rausch, hall; const vol = () => { try { return window.BB && BB.vol ? BB.vol() : null; } catch (e) { return null; } };
const T = () => A.currentTime, R = (a, b) => a + Math.random() * (b - a);
function start() {
  if (A) { if (A.state === 'suspended') A.resume(); return; }
  try { A = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return; }
  aus = A.createGain(); const k = A.createDynamicsCompressor(); k.threshold.value = -16; aus.connect(k); k.connect(A.destination); mus = A.createGain(); mus.connect(k); stell();
  rausch = A.createBuffer(1, A.sampleRate * 2, A.sampleRate); const d = rausch.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  const ir = A.createBuffer(2, A.sampleRate * 1.9, A.sampleRate); for (let c = 0; c < 2; c++) { const q = ir.getChannelData(c); for (let i = 0; i < q.length; i++) q[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / q.length, 3.2); }
  hall = A.createConvolver(); hall.buffer = ir; const hg = A.createGain(); hg.gain.value = .34; hall.connect(hg); hg.connect(aus); hall.connect(mus); musik();
}
function stell() { if (!A) return; const v = vol(); aus.gain.value = v ? v.s * 1.5 : .75; mus.gain.value = v ? v.m * .8 : .4; }
addEventListener('bb-vol', stell);
function huell(g, t, v, an, ab) { g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + an); g.gain.exponentialRampToValueAtTime(.0001, t + an + ab); }
function rau(f0, f1, v, ab, typ = 'bandpass', q = 1, an = .005, t = T(), h = 1) { const s = A.createBufferSource(); s.buffer = rausch; const f = A.createBiquadFilter(); f.type = typ; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + an + ab); const g = A.createGain(); huell(g, t, v, an, ab); s.connect(f); f.connect(g); g.connect(aus); if (h) g.connect(hall); s.start(t, Math.random()); s.stop(t + an + ab + .05); }
function ton(f0, f1, v, ab, typ = 'sine', an = .004, t = T(), ziel = aus) { const o = A.createOscillator(); o.type = typ; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(10, f1), t + an + ab); const g = A.createGain(); huell(g, t, v, an, ab); o.connect(g); g.connect(ziel); g.connect(hall); o.start(t); o.stop(t + an + ab + .05); }
const metall = (v = .2, b = 1) => { for (const m of [1, 1.47, 2.09, 2.83, 3.77]) ton(R(760, 900) * m * b, 700 * m * b, v / m, R(.12, .5), 'triangle'); rau(5200, 2500, v * 1.4, .06, 'highpass'); };
const K = {
  schwung: (s = 1) => { rau(700 * s, 2600 * s, .22, .13, 'bandpass', 1.4, .05); }, schwer: () => rau(320, 1300, .34, .24, 'bandpass', 1.2, .09),
  hieb: () => { rau(1900, 300, .5, .09, 'lowpass'); ton(170, 60, .4, .1); metall(.045, 1.4); }, knack: () => { for (let i = 0; i < 4; i++) { const t = T() + i * R(.02, .05); rau(R(1500, 3200), 700, .32, .035, 'bandpass', 3, .002, t); } ton(230, 80, .22, .07); },
  matsch: () => { rau(900, 140, .55, .13, 'lowpass', 3); ton(120, 45, .35, .12); }, block: () => { metall(.28, .8); ton(150, 60, .35, .12); }, parade: () => { metall(.3, 1.7); metall(.2, 2.4); },
  feuer: () => { rau(420, 1700, .34, .32, 'bandpass', .8, .03); ton(260, 90, .16, .25, 'sawtooth'); }, knall: () => { rau(1500, 70, .9, .5, 'lowpass'); ton(120, 28, .8, .5); }, beben: () => { rau(260, 40, 1., 1., 'lowpass'); ton(70, 24, 1., .9); },
  frost: () => { for (let i = 0; i < 7; i++) ton(R(1800, 4200), R(1500, 3600), .06, R(.1, .4), 'sine', .002, T() + i * .03); rau(3800, 1200, .22, .4, 'highpass'); }, blitz: () => { for (let i = 0; i < 5; i++) rau(R(2500, 6000), 400, .4, .05, 'bandpass', .7, .002, T() + i * R(.02, .06)); ton(90, 40, .5, .3, 'sawtooth'); },
  heil: () => [523, 659, 784, 1047].forEach((f, i) => ton(f, f, .13, .5, 'sine', .02, T() + i * .07)), muenze: () => { ton(1318, 1318, .09, .08, 'square'); ton(1760, 1760, .09, .22, 'square', .004, T() + .06); }, kauf: () => { K.muenze(); ton(392, 392, .12, .3, 'triangle', .01, T() + .08); }, nein: () => { ton(160, 130, .2, .14, 'square'); },
  schmerz: () => { ton(R(170, 200), 105, .32, .2, 'sawtooth', .01); rau(800, 250, .35, .1, 'lowpass'); }, tod: () => { ton(196, 49, .5, 1.8, 'sawtooth', .02); ton(98, 32, .6, 2.2); }, schritt: () => rau(R(260, 420), 120, .1, .07, 'lowpass', 1, .004, T(), 0), sprung: () => rau(500, 900, .1, .1, 'bandpass'),
  tor: () => { for (let i = 0; i < 12; i++) { rau(R(900, 1500), 500, .22, .05, 'bandpass', 4, .003, T() + i * .11); } ton(60, 48, .4, 1.4, 'sawtooth'); }, truhe: () => { ton(110, 170, .15, .5, 'sawtooth', .05); K.heil(); }, amboss: () => [0, .42, .84].forEach(d => { const t = T() + d; for (const m of [1, 1.5, 2.4, 3.3]) ton(1050 * m, 1000 * m, .16 / m, .6, 'triangle', .002, t); }),
  bruellen: (p = 1) => { const t = T(); for (const d of [1, 1.013, .5]) { const o = A.createOscillator(); o.type = 'sawtooth'; o.frequency.setValueAtTime(95 * p * d, t); o.frequency.linearRampToValueAtTime(150 * p * d, t + .25); o.frequency.exponentialRampToValueAtTime(48 * p * d, t + 1.5); const f = A.createBiquadFilter(); f.type = 'bandpass'; f.Q.value = 1.2; f.frequency.setValueAtTime(420 * p, t); f.frequency.linearRampToValueAtTime(900 * p, t + .3); f.frequency.linearRampToValueAtTime(260 * p, t + 1.5); const g = A.createGain(); huell(g, t, .55, .12, 1.5); o.connect(f); f.connect(g); g.connect(aus); g.connect(hall); o.start(t); o.stop(t + 1.8); } rau(600 * p, 180, .5, 1.3, 'bandpass', 1, .12); },
  zisch: () => rau(4200, 6800, .28, .5, 'highpass', 1, .06), geist: () => { ton(R(260, 330), R(140, 190), .08, .6, 'sawtooth', .12); }, welle: () => { [98, 147, 196].forEach((f, i) => ton(f, f, .3, 1.6, 'sawtooth', .04, T() + i * .02)); ton(49, 49, .6, 2); }, sieg: () => [392, 494, 587, 784, 988].forEach((f, i) => ton(f, f, .2, .9, 'triangle', .02, T() + i * .13)), odem: () => { rau(300, 900, .6, 1.8, 'lowpass', 1, .15); rau(1400, 700, .22, 1.8, 'bandpass', .8, .15); }, schatten: () => { ton(420, 110, .16, .35, 'sine', .01); rau(3000, 400, .2, .3, 'bandpass', 1); }, ult: () => { ton(65, 130, .5, .5, 'sawtooth', .2); K.sieg(); K.beben(); }
};
/* Musik: düsterer Bordun, langsame Moll-Harfe, im Kampf Trommeln, beim Boss Chor und Doppelschlag */
let takt = 0, naechst = 0, stufe = 0; const MOLL = [0, 2, 3, 5, 7, 8, 10], AK = [[0, 2, 4], [5, 0, 2], [3, 5, 0], [4, 6, 1]], hz = (g, o) => 73.42 * Math.pow(2, (MOLL[((g % 7) + 7) % 7] + 12 * (o + Math.floor(g / 7))) / 12);
function musik() { naechst = T() + .2; setInterval(() => { if (!A || A.state !== 'running') return; while (naechst < T() + .25) { schlag(naechst); naechst += stufe === 2 ? .2 : .25; takt++; } }, 90); }
function schlag(t) {
  const s = takt % 16, ak = AK[Math.floor(takt / 32) % 4]; if (naechst < T() - 1) naechst = T();
  if (s === 0) for (const g of ak) { const o = A.createOscillator(); o.type = 'sawtooth'; o.frequency.value = hz(g, 0); o.detune.value = R(-7, 7); const f = A.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = stufe === 2 ? 700 : 320; const q = A.createGain(); q.gain.setValueAtTime(.0001, t); q.gain.linearRampToValueAtTime(.085, t + 1.2); q.gain.linearRampToValueAtTime(.0001, t + 4.6); o.connect(f); f.connect(q); q.connect(mus); q.connect(hall); o.start(t); o.stop(t + 4.7); }
  if ([0, 3, 6, 10, 12].includes(s) && (stufe || Math.random() < .55)) ton(hz(ak[(s + takt / 16 | 0) % 3], s % 2 ? 3 : 2), hz(ak[0], 2), .001, .01, 'sine', .01, t, mus), harfe(hz(ak[(s * 7 + (takt >> 4)) % 3], 2 + (s % 4 === 2 ? 1 : 0)), t);
  if (stufe) { if (s % 8 === 0 || s === 6 || (stufe === 2 && (s === 3 || s === 11 || s === 14))) trommel(t, 1); if (s % 8 === 4) trommel(t, .55, 1.7); if (stufe === 2 && s % 2) trommel(t, .18, 3); }
}
function harfe(f, t) { const o = A.createOscillator(); o.type = 'triangle'; o.frequency.value = f; const g = A.createGain(); huell(g, t, .11, .005, 1.3); o.connect(g); g.connect(mus); g.connect(hall); o.start(t); o.stop(t + 1.4); }
function trommel(t, v, p = 1) { const o = A.createOscillator(); o.frequency.setValueAtTime(105 * p, t); o.frequency.exponentialRampToValueAtTime(42 * p, t + .2); const g = A.createGain(); huell(g, t, .5 * v, .003, .32); o.connect(g); g.connect(mus); o.start(t); o.stop(t + .4); }
window.KLANG = new Proxy({}, { get: (_, n) => n === 'start' ? start : n === 'stufe' ? s => { stufe = s; } : n === 'pause' ? p => { if (A) p ? A.suspend() : A.resume(); } : (...a) => { if (A && A.state === 'running' && K[n]) try { K[n](...a); } catch (e) {} } });
})();
