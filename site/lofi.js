/* Bubatzbande · Lofi-Radio
   Hintergrundmusik, die live im Browser erzeugt wird (Web Audio API).
   Keine Audiodatei, kein fremder Song → komplett frei von Copyright.
   Lautstärke folgt BB.vol().m (Einstellungen → Musik), An/Aus in localStorage „bb_lofi“. */
(function () {
  'use strict';
  const KEY = 'bb_lofi';
  // Weihnachten: bis einschließlich 25.12.2026 läuft ein eigener Weihnachts-Track (selbst komponiert, kein fremder Song)
  const XMAS = Date.now() < new Date(2026, 11, 26, 0, 0).getTime();
  const BPM = XMAS ? 96 : 72, BEAT = 60 / BPM, STEP = BEAT / 4; // 16tel
  // 4 Takte, je ein Akkord (MIDI). Jede zweite Runde endet auf Am9 statt Cmaj9.
  const PROG = [
    { n: [53, 57, 60, 64, 67], b: 41 }, // Fmaj9
    { n: [52, 55, 59, 62, 69], b: 40 }, // Em7(11)
    { n: [50, 53, 57, 60, 64], b: 38 }, // Dm9
    { n: [48, 52, 55, 59, 62], b: 36 }  // Cmaj9
  ];
  const ALT = { n: [45, 48, 52, 55, 59, 64], b: 45 }; // Am9
  const PENTA = [72, 74, 76, 79, 81, 84];             // C-Dur-Pentatonik für die Melodie
  const KICK = [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0];
  const KICK2 = [1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0];
  const SNARE = [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0];
  const f = m => 440 * Math.pow(2, (m - 69) / 12);


  let ctx = null, master, keysBus, drumBus, melBus, wob, noiseBuf, vinyl, timer = 0;
  let step = 0, bar = 0, next = 0, on = true, started = false;
  try { on = localStorage.getItem(KEY) !== '0'; } catch (e) {}
  let xFirst = false;
  try { if (XMAS && !localStorage.getItem('bb_xmas26')) { xFirst = true; on = true; } } catch (e) {}
  // Beim allerersten Besuch in der Weihnachtszeit: Musik an, Lautstärke 60 %
  function xInit() {
    if (!xFirst) return; xFirst = false;
    try { localStorage.setItem('bb_xmas26', '1'); localStorage.setItem(KEY, '1'); } catch (e) {}
    try { if (window.BB && BB.setVol) BB.setVol('m', 0.6); } catch (e) {}
  }

  function vol() { try { return window.BB && BB.vol ? BB.vol().m : 0.5; } catch (e) { return 0.5; } }
  function level() { return on ? Math.pow(vol(), 1.4) * 0.26 : 0; } // leiser als früher (0,55)

  function build() {
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return false;
    ctx = new AC();
    const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -18; comp.ratio.value = 3;
    master = ctx.createGain(); master.gain.value = 0;
    const warm = ctx.createBiquadFilter(); warm.type = 'lowpass'; warm.frequency.value = XMAS ? 13000 : 5200; // alles etwas „Kassette“
    master.connect(warm); warm.connect(comp); comp.connect(ctx.destination);

    // Tape-Wobble: leichtes Leiern der Tonhöhe
    const lfo = ctx.createOscillator(); lfo.frequency.value = 0.33;
    wob = ctx.createGain(); wob.gain.value = 9; lfo.connect(wob); lfo.start();

    keysBus = ctx.createGain(); keysBus.gain.value = 0.16;
    const kf = ctx.createBiquadFilter(); kf.type = 'lowpass'; kf.frequency.value = 1500; kf.Q.value = 0.4;
    keysBus.connect(kf); kf.connect(master);

    drumBus = ctx.createGain(); drumBus.gain.value = 0.7;
    const df = ctx.createBiquadFilter(); df.type = 'lowpass'; df.frequency.value = 3800;
    drumBus.connect(df); df.connect(master);

    // Melodie mit Echo
    melBus = ctx.createGain(); melBus.gain.value = 0.07;
    const dl = ctx.createDelay(1.5); dl.delayTime.value = BEAT * 0.75;
    const fb = ctx.createGain(); fb.gain.value = 0.38;
    const mf = ctx.createBiquadFilter(); mf.type = 'lowpass'; mf.frequency.value = 2400;
    melBus.connect(mf); mf.connect(master); mf.connect(dl); dl.connect(fb); fb.connect(dl); dl.connect(master);

    // Rauschen (für Snare/Hats) + Vinyl-Knistern
    noiseBuf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
    const nd = noiseBuf.getChannelData(0); for (let i = 0; i < nd.length; i++) nd[i] = Math.random() * 2 - 1;
    const vb = ctx.createBuffer(1, ctx.sampleRate * 4, ctx.sampleRate), vd = vb.getChannelData(0);
    for (let i = 0; i < vd.length; i++) {
      vd[i] = (Math.random() * 2 - 1) * 0.012;
      if (Math.random() < 0.0004) vd[i] += (Math.random() < 0.5 ? -1 : 1) * (0.25 + Math.random() * 0.5);
    }
    vinyl = ctx.createBufferSource(); vinyl.buffer = vb; vinyl.loop = true;
    const vf = ctx.createBiquadFilter(); vf.type = 'bandpass'; vf.frequency.value = 2600; vf.Q.value = 0.6;
    const vg = ctx.createGain(); vg.gain.value = 0.5;
    vinyl.connect(vf); vf.connect(vg); vg.connect(master); vinyl.start();
    return true;
  }

  function env(g, t, a, peak, d, sus, r, len) {
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(peak, t + a);
    g.gain.setTargetAtTime(peak * sus, t + a, d);
    g.gain.setTargetAtTime(0, t + len, r);
  }
  function key(m, t, len, v) {
    const g = ctx.createGain(); g.connect(keysBus);
    env(g, t, 0.025, v, 0.5, 0.45, 0.35, len);
    [['sine', 0], ['triangle', 6]].forEach(([type, det], i) => {
      const o = ctx.createOscillator(); o.type = type; o.frequency.value = f(m); o.detune.value = det;
      wob.connect(o.detune);
      const og = ctx.createGain(); og.gain.value = i ? 0.35 : 1; o.connect(og); og.connect(g);
      o.start(t); o.stop(t + len + 2); o.onended = () => { wob.disconnect(o.detune); o.disconnect(); og.disconnect(); if (!i) g.disconnect(); };
    });
  }
  function chord(c, t, len, v) { c.n.forEach((m, i) => key(m, t + i * 0.022 + Math.random() * 0.01, len, v * (0.85 + Math.random() * 0.3))); }
  function bass(m, t, len) {
    const o = ctx.createOscillator(); o.type = 'triangle'; o.frequency.value = f(m);
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 420;
    const g = ctx.createGain(); env(g, t, 0.02, 0.5, 0.3, 0.6, 0.12, len);
    o.connect(lp); lp.connect(g); g.connect(master); o.start(t); o.stop(t + len + 1);
  }
  function kick(t) {
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.frequency.setValueAtTime(115, t); o.frequency.exponentialRampToValueAtTime(42, t + 0.13);
    g.gain.setValueAtTime(0.9, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.42);
    o.connect(g); g.connect(drumBus); o.start(t); o.stop(t + 0.5);
  }
  function noise(t, type, fr, q, peak, dec) {
    const s = ctx.createBufferSource(); s.buffer = noiseBuf; s.playbackRate.value = 0.9 + Math.random() * 0.2;
    const bf = ctx.createBiquadFilter(); bf.type = type; bf.frequency.value = fr; bf.Q.value = q;
    const g = ctx.createGain(); g.gain.setValueAtTime(peak, t); g.gain.exponentialRampToValueAtTime(0.001, t + dec);
    s.connect(bf); bf.connect(g); g.connect(drumBus); s.start(t, Math.random() * 0.5); s.stop(t + dec + 0.05);
  }
  function snare(t) {
    noise(t, 'bandpass', 1700, 0.8, 0.42, 0.22);
    const o = ctx.createOscillator(), g = ctx.createGain(); o.type = 'triangle'; o.frequency.value = 185;
    g.gain.setValueAtTime(0.22, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.1);
    o.connect(g); g.connect(drumBus); o.start(t); o.stop(t + 0.15);
  }
  function hat(t, v) { noise(t, 'highpass', 7200, 0.5, v, 0.045); }
  function mel(m, t) {
    const o = ctx.createOscillator(); o.type = 'sine'; o.frequency.value = f(m); wob.connect(o.detune);
    const g = ctx.createGain(); env(g, t, 0.03, 1, 0.25, 0.3, 0.3, BEAT * 0.6);
    o.connect(g); g.connect(melBus); o.start(t); o.stop(t + 2.5); o.onended = () => { wob.disconnect(o.detune); o.disconnect(); g.disconnect(); };
  }

  // Glockenspiel (Weihnachts-Melodie) und Schlittenglöckchen
  function bell(m, t, len, v) {
    const g = ctx.createGain(); g.connect(melBus);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + 0.006); g.gain.setTargetAtTime(0, t + 0.01, 0.16 + len * 0.12);
    [[1, 1, 'sine'], [4, 0.18, 'sine'], [2.76, 0.12, 'sine']].forEach(([mul, gg, ty]) => {
      const o = ctx.createOscillator(); o.type = ty; o.frequency.value = f(m) * mul;
      const og = ctx.createGain(); og.gain.value = gg; o.connect(og); og.connect(g); o.start(t); o.stop(t + len + 2);
    });
  }
  function jingle(t, v) { for (let i = 0; i < 3; i++) noise(t + i * 0.011 + Math.random() * 0.006, 'bandpass', 8500 + Math.random() * 2500, 4, v * (1 - i * 0.25), 0.07); }
  // ---------- Weihnachts-Radio: gemeinfreie Weihnachtslieder (xmas-songs.js), jeden Tag im Dezember kommt eins dazu ----------
  const XS = () => (window.XSONGS || []);
  function xUnlocked() { const n = new Date(), d = n.getMonth() === 11 ? n.getDate() : 1; return Math.max(1, Math.min(XS().length, d)); }
  let xq = [], xCur = null, xEnd = 0, xEv = [];
  let xLast = -1;
  function xNext() {
    const n = xUnlocked(), day = new Date().getDate();
    // Erstes Öffnen an dem Tag, an dem ein neues Lied dazukam → das neue Lied zuerst (einmal pro Tag)
    let seen = 0; try { seen = +localStorage.getItem('bb_xnew') || 0; } catch (e) {}
    if (seen !== day && new Date().getMonth() === 11 && day <= XS().length) { try { localStorage.setItem('bb_xnew', String(day)); } catch (e) {} xLast = n - 1; return n - 1; }
    // sonst: zufällig aus allen freigeschalteten, nie zweimal dasselbe hintereinander
    if (!xq.length) { xq = Array.from({ length: n }, (_, i) => i); for (let i = n - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [xq[i], xq[j]] = [xq[j], xq[i]]; } if (n > 1 && xq[0] === xLast) xq.push(xq.shift()); }
    return (xLast = xq.shift());
  }
  function xSong(idx, t0) {
    const S = XS()[idx]; if (!S) return t0 + 1;
    const B = 60 / S.q, six = S.d === 8, bar = S.bar;
    const L = Math.ceil((S.len + 0.001) / bar) * bar, pass = 2, end = t0 + L * B * pass;
    // Nicht alles auf einmal erzeugen (Tausende Klang-Knoten bringen Handys ins Stocken) → Ereignisliste, nach und nach abspielen
    const E = (t, f) => xEv.push([t, f]);
    const chordAt = b => { let c = S.c.length ? S.c[0][1] : [60, 64, 67]; for (const x of S.c) { if (x[0] <= b + 1e-6) c = x[1]; else break; } return c; };
    for (let p = 0; p < pass; p++) {
      const o = t0 + p * L * B;
      S.m.forEach(([st, d, m]) => { const t = o + st * B; E(t, () => { bell(m, t, Math.max(.25, d) * B, p ? .42 : .5); if (p) bell(m - 12, t + .004, d * B, .14); }); });
      // Begleitung: Bass + Akkorde im Takt (Walzer bei 3/4, schwingend bei 6/8)
      const step = six ? 1.5 : 1;
      for (let b = 0; b < L - 1e-6; b += step) {
        const c = chordAt(b), root = c[0] - 24 + (c[0] - 24 < 36 ? 12 : 0), inBar = Math.round(((b % bar) + bar) % bar * 4) / 4, t = o + b * B;
        E(t, () => {
          if (inBar === 0) bass(root, t, step * B * .9); else bass(root + 7, t, step * B * .7);
          if (bar === 3 && !six) { if (inBar > 0) chord({ n: c }, t, B * .8, .26); }
          else if (bar < 4 || Math.round(inBar) % 2 === 0) chord({ n: c }, t, step * B * (inBar === 0 ? 1.8 : 1.2), inBar === 0 ? .32 : .22);
          jingle(t, inBar === 0 ? .16 : .1); if (!six) jingle(t + B / 2, .07);
          if (p && inBar === 0) kick(t);
        });
      }
    }
    xEv.sort((a, b) => a[0] - b[0]);
    xCur = S; try { window.dispatchEvent(new CustomEvent('bb-song', { detail: S.t })); } catch (e) {}
    return end + B * 1.5;
  }
  function xTick() {
    const now = ctx.currentTime;
    if (now > xEnd - 2) xEnd = xSong(xNext(), Math.max(xEnd, now + .2));
    while (xEv.length && xEv[0][0] < now + 1.2) { const [t, f] = xEv.shift(); if (t > now - 0.05) f(); } // nur die nächsten ~1,2 s
  }
  function play(s, t) {
    const loop = Math.floor(bar / 4), bi = bar % 4;
    const c = (bi === 3 && loop % 2) ? ALT : PROG[bi];
    const drums = loop % 8 !== 0 || bar < 4 ? 1 : 0;            // ab und zu 4 Takte nur Keys (Break)
    const sw = (s % 4 === 2) ? STEP * 0.3 : 0;                   // Swing auf den Achteln
    const tt = t + sw;
    if (s === 0) { chord(c, t, BEAT * 2.6, 0.5); bass(c.b, t, BEAT * 1.7); }
    if (s === 10) { chord(c, tt, BEAT * 1.3, 0.3); bass(c.b + (bi % 2 ? 7 : 12), tt, BEAT * 0.8); }
    if (s === 14 && Math.random() < 0.4) bass(c.b + 7, tt, BEAT * 0.4);
    if (drums && bar >= 2) {
      if ((bi % 2 ? KICK2 : KICK)[s]) kick(t);
      if (SNARE[s]) snare(t + 0.012);
      if (s % 2 === 0) hat(tt, s % 4 === 0 ? 0.07 : 0.045);
      else if (Math.random() < 0.12) hat(t, 0.025);
    }
    if (bar >= 4 && s % 2 === 0 && Math.random() < (s % 8 === 0 ? 0.28 : 0.13)) mel(PENTA[Math.floor(Math.random() * PENTA.length)], tt);
  }

  function tick() {
    if (!ctx) return;
    if (XMAS && XS().length) return xTick();
    while (next < ctx.currentTime + 0.15) {
      play(step, next);
      next += STEP; step = (step + 1) % 16; if (!step) bar++;
    }
  }
  function fade(to, sec) {
    if (!ctx) return;
    const g = master.gain, t = ctx.currentTime;
    g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(to, t + (sec || 0.4));
  }
  // iPhone/iPad: Web Audio ist sonst im Lautlos-Modus stumm → Audio-Sitzung auf „Wiedergabe“ stellen
  // Der stumme Ton MUSS eine echte Länge haben: mit 0 Sekunden springt die Schleife zigtausendmal pro Sekunde und legt die Seite lahm
  let stumm = null;
  function stille() {
    const n = 8000 * 10, b = new Uint8Array(44 + n).fill(128), d = new DataView(b.buffer), s = (o, t) => { for (let i = 0; i < t.length; i++) b[o + i] = t.charCodeAt(i); };
    s(0, 'RIFF'); d.setUint32(4, 36 + n, true); s(8, 'WAVEfmt '); d.setUint32(16, 16, true); d.setUint16(20, 1, true); d.setUint16(22, 1, true);
    d.setUint32(24, 8000, true); d.setUint32(28, 8000, true); d.setUint16(32, 1, true); d.setUint16(34, 8, true); s(36, 'data'); d.setUint32(40, n, true);
    return URL.createObjectURL(new Blob([b], { type: 'audio/wav' }));
  }
  function unlockIOS() {
    if (stumm) { if (stumm.paused) { const p = stumm.play(); if (p && p.catch) p.catch(() => {}); } return; }
    try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch (e) {}
    try { const a = stumm = new Audio(stille()); a.loop = true; a.volume = 0; a.setAttribute('playsinline', ''); const pr = a.play(); if (pr && pr.catch) pr.catch(() => {}); } catch (e) {}
  }
  function start() {
    xInit();
    if (!on || !vol()) return;
    unlockIOS();
    if (!ctx && !build()) return;
    if (ctx.state === 'suspended') ctx.resume().catch(() => {});
    // ganz kurzer stiller Ton – „weckt“ den Audio-Ausgang auf iOS sofort beim Antippen
    try { const b = ctx.createBuffer(1, 1, 22050), sr = ctx.createBufferSource(); sr.buffer = b; sr.connect(ctx.destination); sr.start(0); } catch (e) {}
    if (!started) { started = true; next = ctx.currentTime + 0.1; timer = setInterval(tick, 30); } else if (!timer) { next = Math.max(next, ctx.currentTime + 0.1); timer = setInterval(tick, 30); }
    fade(level(), 2.5);
    try { window.dispatchEvent(new CustomEvent('bb-lofi', { detail: on })); } catch (e) {}
  }
  // Radio aus oder Seite im Hintergrund: Takt und stummen Ton anhalten
  function ruh() { clearInterval(timer); timer = 0; if (stumm) stumm.pause(); }
  function stop() {
    if (!ctx) return;
    fade(0, 0.4);
    setTimeout(() => { if (!on && ctx) { ctx.suspend(); ruh(); } }, 500);
  }
  function set(v) {
    on = !!v; try { localStorage.setItem(KEY, on ? '1' : '0'); } catch (e) {}
    on ? start() : stop();
    try { window.dispatchEvent(new CustomEvent('bb-lofi', { detail: on })); } catch (e) {}
  }

  // Browser erlauben Ton erst nach einer Berührung/Taste → beim ersten Antippen starten
  const EV = ['pointerdown', 'pointerup', 'touchstart', 'touchend', 'click', 'keydown'];
  const first = e => { if (e && e.target && e.target.closest && e.target.closest('[data-mu]')) return; start(); if (ctx && ctx.state === 'running') EV.forEach(x => removeEventListener(x, first, true)); };
  EV.forEach(e => addEventListener(e, first, true));
  // Versuch ohne Antippen (klappt nur, wenn der Browser Ton schon erlaubt, z. B. nach vorherigem Besuch)
  addEventListener('load', () => { try { if (on && vol() && (!navigator.userActivation || navigator.userActivation.hasBeenActive)) start(); } catch (e) {} });
  addEventListener('bb-vol', () => { if (!ctx) { start(); return; } if (on && ctx.state === 'suspended' && vol()) start(); fade(level(), 0.15); });
  document.addEventListener('visibilitychange', () => {
    if (!ctx) return;
    if (document.hidden) { ctx.suspend(); ruh(); } else if (on && vol()) start();
  });
  // Beim Wechsel in ein Spiel kurz ausblenden statt hart abschneiden
  addEventListener('pagehide', () => { if (ctx) fade(0, 0.1); });

  window.BBLofi = { xmas: XMAS, song: () => xCur ? xCur.t : '', songs: () => [xUnlocked(), XS().length, XS()[xUnlocked() - 1] ? XS()[xUnlocked() - 1].t : ''], on: () => on, set, toggle: () => { if (on && !started) start(); else set(!on); } };
})();
