// Figuren laden, einfärben und animieren. Ober- und Unterkörper laufen getrennt, damit man blockend gehen kann.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';

const GESAMT = 1389211;   // Bytes von modelle.json, für den Ladebalken
export async function ladeModelle(fortschritt) {
  // Figuren und Bewegungen stecken als Base64 in einer JSON-Datei, weil Artefakte keine .glb ausliefern
  const r = await fetch('assets/modelle.json' + '?v=0.3'); if (!r.ok) throw new Error('modelle.json ' + r.status);
  const lader = new GLTFLoader(), aus = {}, text = new TextDecoder(); let da = 0, roh = ''; const l = r.body.getReader();
  for (;;) { const { done, value } = await l.read(); if (done) break; roh += text.decode(value, { stream: true }); da += value.length; fortschritt(Math.min(1, da / GESAMT)); }
  for (const [name, b64] of Object.entries(JSON.parse(roh))) aus[name] = await lader.parseAsync(Uint8Array.from(atob(b64), c => c.charCodeAt(0)).buffer, '');
  const bild = u => new THREE.TextureLoader().loadAsync(u).then(t => { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; });
  [aus.kriegerBild, aus.skelettBild] = await Promise.all([bild('assets/krieger.webp'), bild('assets/skelett.webp')]);
  aus.bewegungen = Object.fromEntries([...aus.bew1.animations, ...aus.bew2.animations].map(c => [c.name, [halb(c, false), halb(c, true)]]));
  return aus;
}

// Dorfbewohner (marta, bram, ylva) und Boss-Krone nachladen, nur wo sie gebraucht werden. Ergänzt das Ergebnis von ladeModelle.
export async function ladeBewohner(m) {
  const r = await fetch('assets/bewohner.json' + '?v=0.3'); if (!r.ok) throw new Error('bewohner.json ' + r.status);
  const lader = new GLTFLoader(), arten = ['marta', 'bram', 'ylva', 'krone'], j = await r.json();
  await Promise.all(arten.map(async n => { m[n] = await lader.parseAsync(Uint8Array.from(atob(j[n]), c => c.charCodeAt(0)).buffer, ''); const t = m[n + 'Bild'] = await new THREE.TextureLoader().loadAsync(`assets/${n}.webp`); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; }));
  return m;
}

// Das Licht ist in die Textur gemalt, darum zählt das echte Licht nur zum Teil. Alpha unter 1 heißt: die Stelle glüht.
// art: '' = nur Textur, 'zonen' = Krieger mit umfärbbaren Bereichen, 'teil' = gebautes Ausrüstungsteil mit Eckfarben
const ZONENCODE = `{ int z = int(vZone + .5); if (uAn[z] > .5) { vec3 c = diffuseColor.rgb; float mx = max(c.r, max(c.g, c.b)) + .001, hell = dot(c, vec3(.3, .59, .11)), blau = smoothstep(.55, .8, (c.b - c.r) / mx), gelb = smoothstep(.45, .7, (c.r - c.b) / mx);
  vec3 f = mix(uStahl[z] * hell / .29, uZier[z] * hell / .4, gelb); f = mix(f, uTuch[z] * (hell / .085), blau); diffuseColor.rgb = mix(f, uLeucht[z], step(.02, leucht)); } }`;
export function figurMat(map, u, rand, helle, art = '', zonen = {}) {
  const m = new THREE.MeshLambertMaterial({ map });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uBlitz: u.blitz, uGlut: u.glut, uPuls: u.puls, uRand: { value: new THREE.Color(rand) } }, zonen);
    const nach = art === 'teil' ? '#include <color_fragment>' : '#include <map_fragment>', z = art === 'zonen';
    if (z) s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float zone; varying float vZone;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvZone = zone;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uBlitz, uPuls; uniform vec3 uGlut, uRand; float leucht;' + (z ? 'varying float vZone; uniform float uAn[6]; uniform vec3 uStahl[6], uZier[6], uTuch[6], uLeucht[6];' : ''))
      .replace(nach, nach + '\nleucht = clamp((1. - diffuseColor.a) * 2., 0., 1.); diffuseColor.a = 1.;' + (z ? ZONENCODE : ''))
      .replace('#include <opaque_fragment>', `float ra = pow(1. - abs(dot(normalize(vViewPosition), normal)), 3.); vec3 oben = (viewMatrix * vec4(0., 1., 0., 0.)).xyz;
        outgoingLight = mix(outgoingLight, diffuseColor.rgb * vec3(1.02, 1., 1.06), .34) * ${helle};
        outgoingLight += uRand * ra * (.12 + .75 * max(0., dot(normal, oben))) + uGlut * (.25 + ra);
        outgoingLight = mix(outgoingLight, diffuseColor.rgb * (1.5 + uPuls), leucht);
        outgoingLight = mix(outgoingLight, vec3(1.6, 1.5, 1.35), uBlitz);\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'figur' + helle + art; return m;
}

const UNTEN = /^(root|pelvis|thigh|calf|foot|ball)/;
const halb = (c, unten) => new THREE.AnimationClip(c.name, c.duration, c.tracks.filter(t => UNTEN.test(t.name) === unten));
const X = new THREE.Vector3(1, 0, 0), HOCH = new THREE.Vector3(0, 1, 0), hv = new THREE.Vector3(), hq = new THREE.Quaternion();

export class Figur {
  // o: groesse (Faktor), ton (Farbe, mit der die Textur multipliziert wird), rand (Randlicht), krone (true, braucht ladeBewohner)
  constructor(m, art, o = {}) {
    const held = art === 'krieger'; this.u = { blitz: { value: 0 }, glut: { value: new THREE.Color(0) }, puls: { value: 0 } }; this.zeit = Math.random() * 9;
    this.wurzel = new THREE.Group(); this.modell = clone(m[art].scene); this.modell.scale.setScalar((held ? 1.27 : 1.24) * (o.groesse || 1)); this.wurzel.add(this.modell); this.wurzel.updateMatrixWorld(true);
    const mat = figurMat(m[art + 'Bild'], this.u, o.rand || (art === 'skelett' ? '#7fe0d8' : '#ffd9a0'), art === 'skelett' ? '1.7' : '1.32'); if (o.ton) mat.color.set(o.ton);
    this.modell.traverse(o => { if (o.isMesh) { o.material = mat; o.castShadow = true; o.frustumCulled = false; } });
    // Klinge: Anfang und Ende in der Grundhaltung, umgerechnet auf die Hand
    this.hand = this.modell.getObjectByName('hand_r'); const s = this.modell.scale.x;
    this.k0 = this.hand.worldToLocal(new THREE.Vector3(-.745, 1.425, .3).multiplyScalar(s)); this.k1 = this.hand.worldToLocal(new THREE.Vector3(-.745, 1.425, 1.06).multiplyScalar(s));
    if (o.krone) { const k = m.krone.scene.clone(), km = figurMat(m.kroneBild, this.u, '#7fe0d8', '1.6'); k.traverse(q => { if (q.isMesh) { q.material = km; q.castShadow = true; q.frustumCulled = false; } }); this.modell.add(k); this.wurzel.updateMatrixWorld(true); this.modell.getObjectByName('Head').attach(k); }
    // Umhang: drei Knochen, die nach Tempo und Wind schwingen
    this.umhang = ['umhang_1', 'umhang_2', 'umhang_3'].map(n => this.modell.getObjectByName(n)).filter(Boolean).map(k => { const w = k.parent.getWorldQuaternion(new THREE.Quaternion()); return { k, ruhe: k.quaternion.clone(), achse: X.clone().applyQuaternion(w.invert()) }; });
    this.ruecken = this.modell.getObjectByName('spine_03'); this.oben = HOCH.clone().applyQuaternion(this.ruecken.getWorldQuaternion(new THREE.Quaternion()).invert()); this.heb = 0; this.war = new THREE.Vector3();
    this.mixer = new THREE.AnimationMixer(this.modell); this.clips = m.bewegungen; this.lage = [null, null]; this.name = ['', ''];
  }
  // Ebenen: 0 = Oberkörper, 1 = Beine. o: tempo, von (Startzeit), halt (einfrieren bei Zeit), einmal, blende, neu
  spiel(ebene, name, o = {}) {
    if (this.name[ebene] === name && !o.neu) { if (o.tempo && this.lage[ebene] && !o.einmal) this.lage[ebene].timeScale = o.tempo; return; }
    const clip = this.clips[name][ebene], alt = this.lage[ebene];
    let a = this.mixer.clipAction(clip);
    if (a === alt) { const k = clip.clone(); a = this.mixer.clipAction(k); a.wegwerf = k; }    // gleiche Bewegung noch mal: sauber überblenden
    a.reset(); a.setLoop(o.einmal ? THREE.LoopOnce : THREE.LoopRepeat, Infinity); a.clampWhenFinished = !!o.einmal; a.time = o.von || 0; a.timeScale = o.tempo ?? 1; a.enabled = true; a.setEffectiveWeight(1); a.play();
    const b = o.blende ?? .14; if (alt) { a.crossFadeFrom(alt, b, false); if (alt.wegwerf) setTimeout(() => this.mixer.uncacheClip(alt.wegwerf), 1200); }
    this.lage[ebene] = a; this.name[ebene] = name; this.haltBei = this.haltBei || [null, null]; this.haltBei[ebene] = o.halt ?? null;
  }
  ganz(name, o) { this.spiel(0, name, o); this.spiel(1, name, o); }
  takt(dt) {
    for (const i of [0, 1]) if (this.haltBei?.[i] != null && this.lage[i].time >= this.haltBei[i]) { this.lage[i].time = this.haltBei[i]; this.lage[i].timeScale = 0; }
    this.mixer.update(dt); this.u.blitz.value = Math.max(0, this.u.blitz.value - dt * 7); this.zeit += dt; this.u.puls.value = Math.sin(this.zeit * 2.6) * .22;
    if (this.umhang.length && dt > 0) {
      const v = Math.min(9, hv.subVectors(this.wurzel.position, this.war).length() / dt); this.war.copy(this.wurzel.position); this.heb += (v * .1 - this.heb) * Math.min(1, dt * 7);
      hv.copy(this.oben).applyQuaternion(this.ruecken.getWorldQuaternion(hq)); const y = hv.y; hv.y = 0; const vor = (hv.x * Math.sin(this.wurzel.rotation.y) + hv.z * Math.cos(this.wurzel.rotation.y)), neig = Math.atan2(vor, Math.max(.2, y));
      this.umhang.forEach((u, i) => { const w = (i ? .2 : .42) * this.heb - (i ? Math.max(0, Math.min(1.2, neig)) * .3 : 0) + Math.sin(this.zeit * (2.1 + this.heb * 7) - i * 1.1) * (.03 + this.heb * .09) * (1 + i * .5); u.k.quaternion.setFromAxisAngle(u.achse, w).multiply(u.ruhe); });
    }
  }
  klinge(a, b) { this.hand.localToWorld(a.copy(this.k0)); this.hand.localToWorld(b.copy(this.k1)); }
}
