/* KERKERZEIT – der sichtbare Held: Figur, Bewegungen zu den Angriffen, Schulterkamera, Lichteffekte. */
'use strict';
(() => {
const V3 = THREE.Vector3, { S, clamp, lerp } = KZ, _a = new V3(), _b = new V3(), _q = new THREE.Quaternion(), HOEHE = { vesper: .86, cantor: .87, torvald: 1.08 };
let fern = 0; try { fern = +localStorage.getItem('kerker_fern') || 0; } catch (e) {}
KZ.sichtWechsel = () => { fern = fern ? 0 : 1; try { localStorage.setItem('kerker_fern', fern); } catch (e) {} };
/* Bewegung je Angriff. Fertige Figuren: [Clip, Trefferzeit im Clip, Startzeit, Ende]; eigene Skelette: Name in KZ.CLIP */
const TAT = {
  vesper: { h0: ['Schlag_1', .42, .16, .8], h1: ['Schlag_2', .4, .14, .76], h2: ['Schlag_3', .62, .22, 1.15], zwei: ['Lockruf', .8, .1, 2], q: ['Springen', .7, .42, 1.25], ult: ['Morgenlicht_Start', .5, 0, .53] },
  cantor: { h0: ['Dreiklang_1', .42, .12, .85], h1: ['Dreiklang_2', .34, .06, .84], h2: ['Dreiklang_3_Geweihstoss', .42, .04, 1.1], zwei: ['Pfeifengasse', .66, .2, 1.5], q: ['Dreiklang_2', .34, .06, .9], ult: ['Crescendo_Laden', 1.4, 0, 1.5] },
  torvald: { h0: 'kr', h1: 'kl', h2: 'ko', rolle: 'rolle', block: 'block', laeuten: 'laeuten', ult: 'laeuten' },
  grumm: { h0: 'pr', h1: 'pl', h2: 'bauch', zunge: 'zunge', spuck: 'spuck', satz: 'satz', lande: 'lande', ult: 'stampf' },
  artur: { h0: 'hr', h1: 'hl', h2: 'ho', zwei: 'stich', q: 'links', ult: 'rufen' },
  mollymann: { h0: 'zauber1', h1: 'zauber2', h2: 'stabhoch', zwei: 'zauber2', q: 'stabhoch', ult: 'rufen' },
  fokuhila: { h0: 'kr', h1: 'kl', h2: 'ko', aushol: 'aushol', zwei: 'ko', q: 'kr', wirbel: 'wirbel' },
  nille: { h0: 'hr', h1: 'links', h2: 'doppel', h3: 'stich', zwei: 'doppel', q: 'stich', ult: 'doppel' }
};
KZ.HOEHE = HOEHE; const HD = KZ.held = { f: null, dreh: 0, waffen: [], abst: 3 };
/* Alle tragen ihre Waffe am Körper; eine bessere Waffe lässt die Leuchtteile heller glühen */
KZ.bewaffne = (f, kl, st) => { for (const m of f.leucht || []) m.emissiveIntensity = (f.fertig ? .95 : .9) + .4 * st; };
KZ.heldBau = () => {
  if (HD.f && HD.f.name !== S.kl) { KZ.gibZurueck(HD.f); HD.f = null; } if (!HD.f) { HD.f = KZ.holeFigur(S.kl); HD.f.flink = 42; HD.f.g.userData.mensch = 1; KZ.scene.add(HD.f.g); HD.dreh = S.yaw; HD.kipp = 0; } HD.f.g.scale.setScalar(HOEHE[S.kl] || 1); KZ.bewaffne(HD.f, S.kl, S.waffe || 0); HD.halt = null;
};
KZ.heldWeg = () => { if (HD.f) { KZ.gibZurueck(HD.f); HD.f = null; } };
/* gehaltene Bewegungen: laufen, solange die Bedingung gilt */
const HALT = { block: () => S.block, rolle: () => S.rolle > 0, aushol: () => S.m.lad >= 0, wirbel: () => S.m.wirbel > 0 };
/* t: Sekunden bis zum Treffer */
KZ.tat = (n, t, o = {}) => {
  const f = HD.f, T = f && TAT[S.kl][n]; if (!T) return; HD.kampf = .9 + t;
  if (!f.fertig) { const c = KZ.CLIP[T]; f.spiele(c, c.t ? Math.max(.7, c.t / t) : 1); HD.halt = HALT[T] ? T : null; return; }
  const v = (T[1] - T[2]) / t; f.aktion(T[0], { ab: T[2], bis: T[3], tempo: v });
  if (n === 'ult') { const L = S.kl === 'vesper' ? [[.5, 'Morgenlicht_Laden', 0], [1, 'Morgenlicht_Loslassen', 1]] : [[.55, 'Crescendo_Halten', 0], [.92, 'Crescendo_Loslassen', 1]]; for (const [z, m, los] of L) KZ.nach(z, () => { if (HD.f === f) f.aktion(m, los ? { tempo: S.kl === 'vesper' ? .72 : 1 } : { halten: 1 }); }); }
};
/* Leuchtspur in der Welt */
const TN = 16, SP = [0, 1].map(() => { const g = new THREE.BufferGeometry(), p = new Float32Array(TN * 6), a = new Float32Array(TN * 2), ii = []; for (let i = 0; i < TN - 1; i++) ii.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('a', new THREE.BufferAttribute(a, 1)); g.setIndex(ii); const m = new THREE.Mesh(g, KZ.spurM); m.frustumCulled = false; m.visible = false; KZ.fest3(m); return { m, p, a, L: [] }; });
function spur(o, an, A, B, dt) { if (an) o.L.unshift([A.clone(), B.clone(), 1]); for (const s of o.L) s[2] -= dt * 6; while (o.L.length && (o.L[o.L.length - 1][2] <= 0 || o.L.length > TN)) o.L.pop(); o.m.visible = o.L.length > 1; if (!o.m.visible) return; const h = KZ.hoehe(S.x, S.z); for (let i = 0; i < TN; i++) { const s = o.L[Math.min(i, o.L.length - 1)]; o.p.set([s[0].x, s[0].y + h, s[0].z, s[1].x, s[1].y + h, s[1].z], i * 6); o.a[i * 2] = Math.max(0, s[2]); o.a[i * 2 + 1] = Math.max(0, s[2]) * .12; } o.m.geometry.attributes.position.needsUpdate = o.m.geometry.attributes.a.needsUpdate = true; }
KZ.heldFigurLauf = (dt) => {
  const f = HD.f; if (!f) return; f.g.visible = HD.abst > .95; HD.kampf = Math.max(0, (HD.kampf || 0) - dt);
  const v = Math.hypot(S.vx, S.vz), zu = HD.kampf > 0 || S.block || S.at > 0; let ziel = S.yaw + Math.PI; if (!zu && v > .6 && !S.tot) ziel = Math.atan2(S.vx, S.vz); else if (!zu && v <= .6 && HD.ruhe !== undefined) { const d = Math.atan2(Math.sin(ziel - HD.dreh), Math.cos(ziel - HD.dreh)); if (Math.abs(d) < 1.1) ziel = HD.dreh; } HD.ruhe = 1;
  let d = ziel - HD.dreh; d = Math.atan2(Math.sin(d), Math.cos(d)); HD.dreh += d * (1 - Math.exp(-dt * (zu ? 22 : 11)));
  if (HD.halt && !HALT[HD.halt]()) { f.clip = null; HD.halt = null; }
  const sterb = S.tot ? 1 : 0; if (sterb && !HD.tot) { HD.tot = 1; if (!f.fertig) f.spiele(KZ.CLIP.sterben); } if (!sterb) HD.tot = 0; HD.kipp = f.fertig ? lerp(HD.kipp || 0, sterb, 1 - Math.exp(-dt * 4)) : 0;
  if (S.m.wirbel > 0) HD.dreh += dt * 15 * Math.min(1, S.m.wirbel * 2); if (S.rolle > 0) { HD.dreh = S.m.weg + Math.PI; HD.roll = (HD.roll || 0) + dt * v * 1.25; } else if (HD.roll) { HD.roll %= Math.PI * 2; HD.roll = HD.roll > 6 || HD.roll < .05 ? 0 : HD.roll + dt * 16; } const ro = HD.roll || 0, mitte = .5; f.g.rotation.set(ro - HD.kipp * 1.45, HD.dreh, 0, 'YXZ'); f.g.position.set(S.x, S.y - HD.kipp * .02, S.z); if (ro) { _a.set(0, mitte, 0).applyEuler(f.g.rotation); f.g.position.x -= _a.x; f.g.position.y += mitte - _a.y; f.g.position.z -= _a.z; }
  if (S.kl === 'torvald') { f.einzugZ = S.block || S.rolle > 0 ? 1 : 0; const r = (S.m.res || 0) / 100; if (f.leucht) for (const m of f.leucht) m.emissiveIntensity = .75 + r * r * 5 + (r >= 1 ? Math.sin(KZ.uniZeit.value * 14) * 1.2 : 0); } if (S.kl === 'grumm') { f.vollZ = S.m.bauch ? 1 : 0; f.blasZ = S.rausch > 0 ? 1 : 0; f.luftZ = S.y > .1 && !f.clip ? .8 : 0; }
  const gl = S.m.glanz; if (gl !== undefined && f.leucht) for (const m of f.leucht) m.emissiveIntensity = .9 + .4 * (S.waffe || 0) + gl * 2.4; f.u.uDis.value = lerp(f.u.uDis.value, S.unsicht > 0 ? .42 : 0, 1 - Math.exp(-dt * 9));
  f.bewege(dt, S.y > .05 ? v * .4 : v); if (S.y > .05 && f.fertig && !HD.luft && !f.ein.some(e => !e.weg)) f.aktion('Springen', { ab: .45, bis: 1.35, tempo: 1.2 }); HD.luft = S.y > .05;
  KZ.probe(S.x, S.z, f.u.uAmb.value);  if (S.treff > .8) f.u.uFlash.value.setRGB(.55, .08, .05); else f.u.uFlash.value.multiplyScalar(Math.exp(-dt * 9)); if (S.unsicht > 0) f.u.uFlash.value.setRGB(0, .12, .1); if (S.rausch > 0) f.u.uFlash.value.r = Math.max(f.u.uFlash.value.r, .04 + .03 * Math.sin(KZ.uniZeit.value * 9));
  KZ.spurM.uniforms.f.value.set(S.rune ? KZ.RUNEN[S.rune].f : KZ.KLASSEN[S.kl].farbe); f.g.updateMatrixWorld(true);
  const c = KZ.KLASSEN[S.kl], nah = !c.combo[0].fern, an = nah && f.g.visible && S.at > .12 && !S.block; if (f.k.gripR) { const l = { torvald: 1.1, artur: 1.05, fokuhila: 1.05, nille: .6 }[S.kl] || .22, m = f.k.gripR.matrixWorld, n = f.k.gripL.matrixWorld; spur(SP[0], an, _a.set(0, -l, 0).applyMatrix4(m), _b.set(0, l > 1 ? -.5 : .06, 0).applyMatrix4(m), dt); spur(SP[1], an && l < 1, _a.set(0, -l, 0).applyMatrix4(n), _b.set(0, .06, 0).applyMatrix4(n), dt); } else [['HandR', 'LowerArmR'], ['HandL', 'LowerArmL']].forEach(([h, u], i) => { if (!f.k[h]) { spur(SP[i], false, _a, _b, dt); return; } f.k[h].getWorldPosition(_a); f.k[u].getWorldPosition(_b); _b.subVectors(_a, _b); const A = _a.clone().addScaledVector(_b, 1.15); spur(SP[i], an, A, _a.clone(), dt); });
};
/* Schulterkamera: rechts hinter dem Helden, rückt vor Häusern und Hängen heran */
const frei3 = (x, z) => !KZ.wand(x, z) && !KZ.wand(x + .18, z) && !KZ.wand(x - .18, z) && !KZ.wand(x, z + .18) && !KZ.wand(x, z - .18);
const WEIT = { torvald: 1.05, grumm: .7, fokuhila: .4 }; KZ.kameraSetzen = () => { HD.h = undefined; HD.abst = 3; };
KZ.schulter = (cam, dt) => {
  const h = KZ.hoch, s = Math.sin(S.yaw), c = Math.cos(S.yaw), cp = Math.cos(S.pitch), sp = Math.sin(S.pitch), bo = KZ.hoehe(S.x, S.z); HD.h = HD.h === undefined ? bo : lerp(HD.h, bo, 1 - Math.exp(-dt * 12)); const py = HD.h + S.y * .8 + 1.62;
  HD.gross = lerp(HD.gross || 0, S.at > .6 && S.unv > .3 || S.m.wirbel > 0 ? 1 : 0, 1 - Math.exp(-dt * 4)); HD.fern = lerp(HD.fern || 0, fern, 1 - Math.exp(-dt * 5)); HD.boss = lerp(HD.boss || 0, KZ.boss ? 1 : 0, 1 - Math.exp(-dt * 2));
  const rechts = ((h ? .42 : .86) + (S.kl === 'torvald' ? .2 : 0) + HD.gross * (h ? .3 : .75)) * (1 - HD.fern * .5), weit = (h ? 3.9 : 3.5) + (WEIT[S.kl] || 0) + HD.gross * 1.3 + HD.fern * 2.8 + (S.rolle > 0 ? 1.1 : 0) + (S.m.satz ? .8 : 0) + HD.boss * 1.9; let r = 0; while (r < rechts && frei3(S.x + c * (r + .08), S.z - s * (r + .08))) r += .08; HD.r = lerp(HD.r === undefined ? r : HD.r, r, 1 - Math.exp(-dt * 10));
  const X = S.x + c * HD.r, Z = S.z - s * HD.r, y0 = py + .28 + HD.fern * .5 + HD.boss * .75; let w = .4; while (w < weit) { const n = w + .12, x = X + s * cp * n, z = Z + c * cp * n; if (!frei3(x, z)) break; w = n; } HD.abst = w < HD.abst ? lerp(HD.abst, w, 1 - Math.exp(-dt * 30)) : lerp(HD.abst, w, 1 - Math.exp(-dt * 5)); const a = HD.abst;
  const x = X + s * cp * a, z = Z + c * cp * a; cam.position.set(x, Math.max(y0 - sp * a, KZ.hoehe(x, z) + .35), z);
};
/* ---------- Effekte ---------- */
/* Reif: heller Ring in der Luft, der sich ausdehnt (oder zusammenzieht) */
const kg = new THREE.TorusGeometry(1, .018, 5, 48).rotateX(Math.PI / 2), KR = []; KZ.reif = (p, r, d, rein, f) => { let o = KR.find(x => x.t <= 0); if (!o) { o = { m: new THREE.Mesh(kg, new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })) }; KZ.scene.add(o.m); KR.push(o); } o.m.position.set(p.x, p.y, p.z); o.r = r; o.t = o.d = d; o.rein = rein; o.f = f || [3.2, 2.1, .85]; o.m.visible = true; };
/* Kristalle schießen aus dem Boden */
const PF = []; KZ.kristallHoch = (x, z, s = 1, d = 1, f = [.5, .32, .1]) => { let o = PF.find(p => p.t <= 0); if (!o) { if (PF.length > 46) return; const u = KZ.uni(); o = { u, m: KZ.netz(KZ.teile, 'kristall', u) }; KZ.scene.add(o.m); PF.push(o); } o.t = o.d = d; o.s = s * 1.9; o.f = f; o.m.visible = true; o.m.position.set(x, -3, z); o.m.rotation.set((Math.random() - .5) * .3, Math.random() * 6.28, (Math.random() - .5) * .3); o.m.scale.setScalar(o.s); KZ.probe(x, z, o.u.uAmb.value); KZ.funken(_a.set(x, .1, z), 5, { farbe: [.3, .26, .24], s: .14, l: .6, z: 1.4, hoch: 3 }); };
/* Lichtstrahl */
const lg = new THREE.CylinderGeometry(2.6, 1, 1, 22, 1, true).rotateX(Math.PI / 2).translate(0, 0, .5), LS = [.2, .62].map((r, i) => { const m = new THREE.Mesh(lg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { a: { value: 0 }, z: KZ.uniZeit }, vertexShader: 'varying vec3 p;varying vec3 n;varying vec3 b;void main(){p=position;n=normalize(normalMatrix*normal);vec4 q=modelViewMatrix*vec4(position,1.);b=normalize(-q.xyz);gl_Position=projectionMatrix*q;}', fragmentShader: 'varying vec3 p;varying vec3 n;varying vec3 b;uniform float a,z;void main(){float q=abs(dot(n,b)),k=' + (i ? '.16+pow(q,1.6)*1.4' : '.7+q*.5') + ';float w=.75+.25*sin(p.z*40.-z*50.+p.x*4.);gl_FragColor=vec4(vec3(1.,' + (i ? '.62,.28' : '.9,.68') + ')*k*w*a*smoothstep(0.,.05,p.z)*' + (i ? '1.1' : '4.') + ',1.);}' })); m.visible = false; m.frustumCulled = false; KZ.fest3(m); return { m, r }; }); let lst = 0;
KZ.lichtstrahl = (a, b) => { lst = .3; for (const { m, r } of LS) { m.visible = true; const h = KZ.hoehe(S.x, S.z); m.position.copy(a); m.position.y += h; m.lookAt(b.x, b.y + h, b.z); m.scale.set(r, r, a.distanceTo(b)); } };
KZ.effekte = dt => {
  for (const o of KR) { if (o.t <= 0) { o.m.visible = false; continue; } o.t -= dt; const k = clamp(1 - o.t / o.d, 0, 1), r = Math.max(.05, o.rein ? o.r * (1 - k) : o.r * (1 - (1 - k) ** 2)); o.m.scale.set(r, Math.min(3, .6 + r * .3), r); o.m.material.color.setRGB(...o.f).multiplyScalar(o.rein ? k : 1 - k); }
  for (const o of PF) { if (o.t <= 0) { o.m.visible = false; continue; } o.t -= dt; const k = 1 - o.t / o.d, h = k < .16 ? 1 - (1 - k / .16) ** 2 : k > .72 ? 1 - ((k - .72) / .28) ** 2 : 1; o.m.position.y = -1.1 * o.s * (1 - h); o.u.uFlash.value.setRGB(...o.f).multiplyScalar(.35 + Math.max(0, 1 - k * 3)); }
  if (lst > 0) { lst -= dt; for (const { m } of LS) { m.material.uniforms.a.value = clamp(lst * 6, 0, 1); m.visible = lst > 0; } }
};
KZ.effekteWeg = () => { for (const o of KR) o.t = 0; for (const o of PF) o.t = 0; lst = 0; for (const o of LS) o.m.visible = false; KZ.effekte(0); };
})();
