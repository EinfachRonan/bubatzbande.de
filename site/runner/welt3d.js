'use strict';
/* Schatzrenner – 3D-Bild (three r128). Alle Modelle kommen aus Blender, Bauskripte: tools/blender/runner/.
   Spielwerte: x = Spur in Metern, y = Höhe, z = Abstand nach vorn. In three.js ist vorn -Z. */
const Bild = (() => {
  const T = THREE, V = '1', SEG = 16, SICHT = 58;
  const WELT = [
    { seg: ['hoehle0', 'hoehle1'], waechter: 'waechter_moos', hoch: 'balken', nebel: '#1d3a38', oben: '#0b1a1c', hemi: ['#9fd0c0', '#5a4630', .62], licht: '#ffd9a8', stark: .95, rand: '#3fd8c8', nah: 12, fern: 52, staub: ['#ffd890', .05, .10] },
    { seg: ['wald0', 'wald1'], waechter: 'waechter_wald', hoch: 'ast', nebel: '#3c5480', oben: '#0e1634', hemi: ['#a8c4ff', '#3a4a5a', .66], licht: '#cfdcff', stark: .85, rand: '#7ab8ff', nah: 14, fern: 54, staub: ['#b8ff9a', .07, .25], mond: 1 },
    { seg: ['burg0', 'burg1'], waechter: 'waechter_glut', hoch: 'gitter', nebel: '#6e4a62', oben: '#241838', hemi: ['#d8b8d8', '#a04a28', .66], licht: '#ffd0a8', stark: .95, rand: '#ff8a4a', nah: 16, fern: 56, staub: ['#ff9a3a', .06, .9] }
  ];
  const MODELL = { kobold: 'fips', nille: 'nika', geist: 'bolko', artur: 'funkel' };
  let R, S, K, sonne, hemi, kuppel, mond, boden, stufe = 2, W = 0, H = 0;
  const U = { uB: { value: new T.Vector2(0, .0021) }, uRand: { value: new T.Color('#3fd8c8') }, uZeit: { value: 0 }, uPx: { value: 800 } };
  // ---- Krümmung: die Strecke fällt nach hinten ab und schlängelt sich leicht ----
  const KURVE = `vec4 wp = vec4( transformed, 1.0 );
#ifdef USE_INSTANCING
  wp = instanceMatrix * wp;
#endif
  wp = modelMatrix * wp; float bd = max( 0.0, - wp.z - 3.0 ); wp.y -= bd * bd * uB.y; wp.x += bd * bd * uB.x;
  vec4 mvPosition = viewMatrix * wp; gl_Position = projectionMatrix * mvPosition;`;
  function bieg(m, rand) {
    m.onBeforeCompile = s => {
      s.uniforms.uB = U.uB; s.vertexShader = 'uniform vec2 uB;\n' + s.vertexShader.replace('#include <project_vertex>', KURVE).replace('#include <color_vertex>', '#include <color_vertex>\n#ifdef USE_COLOR\n vColor.rgb *= vColor.rgb;\n#endif');
      if (rand) { s.uniforms.uRand = U.uRand; s.fragmentShader = 'uniform vec3 uRand;\n' + s.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += uRand * ( .30 * pow( 1. - max( 0., dot( normal, normalize( vViewPosition ) ) ), 3. ) ) + diffuseColor.rgb * ' + rand + ';'); }
    };
    m.customProgramCacheKey = () => 'b' + (rand || 0); return m;
  }
  let MAT;
  function material() {
    const d = T.DoubleSide;
    MAT = {
      welt: bieg(new T.MeshBasicMaterial({ vertexColors: true, side: d })),
      matt: bieg(new T.MeshPhongMaterial({ vertexColors: true, side: d, shininess: 14, specular: '#1a1a1a' }), '.10'),
      metall: bieg(new T.MeshPhongMaterial({ vertexColors: true, side: d, shininess: 70, specular: '#8a8a8a' }), '.26'),
      licht: bieg(new T.MeshBasicMaterial({ vertexColors: true, side: d }))
    };
    const s = {}; for (const k of ['matt', 'metall', 'licht']) { const m = MAT[k].clone(); m.skinning = true; s[k] = bieg(m, k === 'matt' ? '.10' : k === 'metall' ? '.26' : 0); } MAT.haut = s;
  }
  // ---- Laden ----
  const P = {}, LADE = new T.GLTFLoader(); LADE.setMeshoptDecoder(MeshoptDecoder);
  const art = o => { const n = (o.material && o.material.name) || ''; return n.startsWith('metall') ? 'metall' : n.startsWith('licht') ? 'licht' : 'matt'; };
  const holen = {};
  function lade(n) {
    return holen[n] = holen[n] || new Promise((ok, nein) => LADE.load(`m/${n}.glb?v=${V}`, g => {
      const welt = /\d$/.test(n);
      g.scene.traverse(o => { if (!o.isMesh) return; o.frustumCulled = false; const a = art(o); if (o.isSkinnedMesh) { o.material = MAT.haut[a]; o.castShadow = a !== 'licht'; } else if (welt) o.material = MAT.welt; else { o.material = MAT[a]; o.castShadow = a !== 'licht'; } });
      if (n === 'dinge') for (const c of [...g.scene.children]) { c.removeFromParent ? c.removeFromParent() : g.scene.remove(c); const h = new T.Group(); h.add(c); P[c.name] = h; }
      else P[n] = g; ok(g);
    }, undefined, nein));
  }
  let GLUEH = {};
  // ---- Glühpunkte: weiche Lichtflecken um Fackeln, Kristalle, Pilze ----
  let glowMat;
  function glowMaterial() {
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.22, 'rgba(255,255,255,.42)'); g.addColorStop(.55, 'rgba(255,255,255,.10)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64);
    glowMat = new T.ShaderMaterial({
      uniforms: { uB: U.uB, uZeit: U.uZeit, uPx: U.uPx, t: { value: new T.CanvasTexture(c) } }, transparent: true, depthWrite: false, blending: T.AdditiveBlending,
      vertexShader: `uniform vec2 uB; uniform float uZeit, uPx; attribute vec3 farbe; attribute vec2 wie; varying vec3 vC;
        void main(){ vec4 wp = modelMatrix * vec4(position,1.); float bd = max(0., -wp.z-3.); wp.y -= bd*bd*uB.y; wp.x += bd*bd*uB.x; vec4 mv = viewMatrix*wp;
        float f = 1. - wie.y*(.14+.12*sin(uZeit*11.+position.y*5.+position.z*3.)+.08*sin(uZeit*23.+position.z)); vC = farbe*f*clamp((54.+mv.z)/22.,0.,1.);
        gl_Position = projectionMatrix*mv; gl_PointSize = min(300., wie.x*f*uPx/max(.5,-mv.z)); }`,
      fragmentShader: 'uniform sampler2D t; varying vec3 vC; void main(){ gl_FragColor = vec4(vC*.62,1.)*texture2D(t,gl_PointCoord).a; }'
    });
  }
  function glowPunkte(L) {
    const g = new T.BufferGeometry(), p = [], f = [], w = [], c = new T.Color();
    for (const [x, y, z, col, s, fl] of L) { p.push(x, z, -y); c.set('#' + col); f.push(c.r, c.g, c.b); w.push(s * 1.5, fl); }
    g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('farbe', new T.Float32BufferAttribute(f, 3)); g.setAttribute('wie', new T.Float32BufferAttribute(w, 2));
    const o = new T.Points(g, glowMat); o.frustumCulled = false; return o;
  }
  // ---- Strecke ----
  const teile = []; const vorrat = {};
  const hatWelt = w => WELT[w].seg.every(n => P[n]);
  const weltFuer = (start, echt) => { const w = echt(Math.max(0, start) + SEG / 2); return hatWelt(w) ? w : 0; };
  function neuesTeil(start, echt) {
    const w = weltFuer(start, echt), i = Math.round(start / SEG), n = WELT[w].seg[((i % 2) + 2) % 2];
    let g = (vorrat[n] = vorrat[n] || []).pop();
    if (!g) { g = new T.Group(); const q = P[n].scene.clone(); g.add(q); g.add(glowPunkte(GLUEH[n] || [])); g.name = n; S.add(g); }
    g.visible = true; const t = { start, g, w, tor: null }; const vw = weltFuer(start - SEG, echt);
    if (start > 0 && vw !== w) { t.tor = P.tor.clone(); t.tor.visible = true; S.add(t.tor); }
    teile.push(t);
  }
  const weg = t => { t.g.visible = false; vorrat[t.g.name].push(t.g); if (t.tor) S.remove(t.tor); };
  function strecke(dist, echt) {
    for (let i = teile.length - 1; i >= 0; i--) if (teile[i].start + SEG < dist - 7 || teile[i].start > dist + SICHT + SEG) { weg(teile[i]); teile.splice(i, 1); }
    let s = Math.floor((dist - 7) / SEG) * SEG; for (; s < dist + SICHT; s += SEG) if (!teile.some(t => t.start === s)) neuesTeil(s, echt);
    for (const t of teile) { t.g.position.z = -(t.start - dist); if (t.tor) t.tor.position.z = t.g.position.z; }
  }
  const streckeLeeren = () => { while (teile.length) weg(teile.pop()); };
  // ---- Hindernisse und Sachen: Modelle aus einem Vorrat ----
  const dingVorrat = {}, aktiv = new Map();
  function dingHolen(n) {
    const L = dingVorrat[n] = dingVorrat[n] || []; let d = L.pop();
    if (!d) {
      if (n.startsWith('waechter')) { const q = P[n] || P.waechter_moos; d = { n, o: T.SkeletonUtils.clone(q.scene) }; d.mix = new T.AnimationMixer(d.o); d.mix.clipAction(q.animations[0]).play(); }
      else d = { n, o: P[n].clone() };
      S.add(d.o);
    }
    d.o.visible = true; return d;
  }
  const dingWeg = d => { d.o.visible = false; d.o.scale.setScalar(1); d.o.rotation.set(0, 0, 0); dingVorrat[d.n].push(d); };
  let gold, goldN, goldBasis;
  const M = new T.Matrix4(), M2 = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler(), v1 = new T.Vector3(), v2 = new T.Vector3();
  function goldBauen() { let m; P.gold.updateMatrixWorld(true); P.gold.traverse(o => { if (o.isMesh) m = o; }); goldBasis = m.matrixWorld.clone(); gold = new T.InstancedMesh(m.geometry, MAT.metall, 140); gold.frustumCulled = false; gold.instanceMatrix.setUsage(T.DynamicDrawUsage); S.add(gold); }
  // ---- Funken ----
  const FN = 220, F = []; let fg, fp, ff, fw, fi = 0;
  function funkenBauen() {
    fg = new T.BufferGeometry(); fp = new Float32Array(FN * 3).fill(-99); ff = new Float32Array(FN * 3); fw = new Float32Array(FN * 2);
    fg.setAttribute('position', new T.BufferAttribute(fp, 3)); fg.setAttribute('farbe', new T.BufferAttribute(ff, 3)); fg.setAttribute('wie', new T.BufferAttribute(fw, 2));
    const o = new T.Points(fg, glowMat); o.frustumCulled = false; S.add(o); for (let i = 0; i < FN; i++) F.push({ l: 0 });
  }
  const fc = new T.Color();
  function funke(x, y, z, vx, vy, vz, farbe, s, l, schwer) { const f = F[fi = (fi + 1) % FN]; fc.set(farbe); Object.assign(f, { x, y, z, vx, vy, vz, r: fc.r, g: fc.g, b: fc.b, s, l, l0: l, schwer: schwer == null ? 6 : schwer }); }
  function funkenRunde(dt) {
    for (let i = 0; i < FN; i++) { const f = F[i]; if (f.l > 0) { f.l -= dt; f.vy -= f.schwer * dt; f.x += f.vx * dt; f.y += f.vy * dt; f.z += f.vz * dt; } const a = Math.max(0, f.l / (f.l0 || 1)); fp.set(f.l > 0 ? [f.x, f.y, f.z] : [0, -99, 0], i * 3); ff.set([f.r * a || 0, f.g * a || 0, f.b * a || 0], i * 3); fw[i * 2] = (f.s || 0) * (.4 + .6 * a); }
    for (const k of ['position', 'farbe', 'wie']) fg.attributes[k].needsUpdate = true;
  }
  const rz = (a, b) => a + Math.random() * (b - a);
  const puff = { // kleine Effekte, die das Spiel auslöst
    gold(x, y, n) { for (let i = 0; i < (n || 5); i++) funke(x + rz(-.15, .15), y + rz(-.1, .25), rz(-.3, .1), rz(-1.4, 1.4), rz(.6, 2.6), rz(-.5, 1), '#ffd24a', rz(.16, .34), rz(.25, .5)); },
    kraft(x, y, farbe) { for (let i = 0; i < 26; i++) { const a = i / 26 * 6.28; funke(x, y, 0, Math.cos(a) * 2.6, Math.sin(a) * 2.6, rz(-1, 1), farbe, .42, .6, 0); } },
    staub(x, farbe) { for (let i = 0; i < 7; i++) funke(x + rz(-.25, .25), .08, rz(0, .4), rz(-1, 1), rz(.3, 1.1), rz(.5, 2), farbe || '#8a7a66', .30, .4, 2); },
    knall(x) { for (let i = 0; i < 40; i++) funke(x, .7, -.3, rz(-4, 4), rz(0, 5), rz(-1, 4), i % 3 ? '#ffb43a' : '#ffffff', rz(.2, .5), rz(.4, .9)); }
  };
  // ---- Kobold ----
  let held, heldArt = '', schildK, rakete, schattenFleck; const helden = {};
  function heldWahl(k) {
    const n = MODELL[k] || 'fips'; if (heldArt === n) return; heldArt = n;
    lade(n).then(g => {
      if (heldArt !== n) return; if (held) held.g.visible = false;
      if (!helden[n]) { const q = new T.Group(); q.add(g.scene); S.add(q); const mix = new T.AnimationMixer(g.scene), A = {}; for (const c of g.animations) { A[c.name] = mix.clipAction(c); if (c.name === 'sturz') { A.sturz.setLoop(T.LoopOnce); A.sturz.clampWhenFinished = true; } } helden[n] = { g: q, mix, A, an: '' }; }
      held = helden[n]; held.g.visible = true; held.an = ''; held.mix.stopAllAction();
    });
  }
  function tu(n, zeit) { if (!held || held.an === n) return; const a = held.A[held.an], b = held.A[n]; if (!b) return; b.reset().setEffectiveWeight(1).play(); if (a) a.crossFadeTo(b, zeit == null ? .1 : zeit, false); held.an = n; }
  // ---- Aufbau ----
  function groesse() {
    W = innerWidth; H = innerHeight; const dpr = Math.min([1, 1.4, 2][stufe], devicePixelRatio || 1);
    R.setPixelRatio(dpr); R.setSize(W, H, false); K.aspect = W / H; const hoch = W < H; K.fov = hoch ? 70 : 52; K.updateProjectionMatrix(); U.uPx.value = H * dpr / Math.tan(K.fov * Math.PI / 360) * .5;
  }
  function stufeSetzen(s) { stufe = s; R.shadowMap.enabled = s > 0; sonne.castShadow = s > 0; boden.visible = s > 0; schattenFleck.material.opacity = s > 0 ? .25 : .5; groesse(); }
  async function start(cv, held0, melde) {
    R = new T.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' }); R.outputEncoding = T.sRGBEncoding; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
    S = new T.Scene(); S.fog = new T.Fog('#1d3a38', 12, 52); K = new T.PerspectiveCamera(60, 1, .1, 140); material(); glowMaterial();
    hemi = new T.HemisphereLight('#fff', '#444', .6); S.add(hemi); sonne = new T.DirectionalLight('#fff', 1); sonne.position.set(-2.6, 7, 4.5); sonne.target.position.set(0, 0, -2.5); S.add(sonne, sonne.target);
    sonne.castShadow = true; sonne.shadow.mapSize.set(1024, 1024); Object.assign(sonne.shadow.camera, { left: -4, right: 4, top: 7, bottom: -5, near: 1, far: 18 }); sonne.shadow.bias = -.002; sonne.shadow.normalBias = .02; sonne.shadow.radius = 3;
    boden = new T.Mesh(new T.PlaneGeometry(4.5, 22, 1, 12).rotateX(-Math.PI / 2), bieg(new T.ShadowMaterial({ opacity: .46, transparent: true, depthWrite: false }))); boden.position.set(0, .035, -6.5); boden.receiveShadow = true; boden.renderOrder = 1; S.add(boden);
    kuppel = new T.Mesh(new T.SphereGeometry(120, 20, 14), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, depthTest: false, uniforms: { a: { value: new T.Color() }, b: { value: new T.Color() }, st: { value: 0 } }, vertexShader: 'varying vec3 p; void main(){ p = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `uniform vec3 a,b; uniform float st; varying vec3 p; float h(vec2 q){ return fract(sin(dot(q,vec2(12.9,78.2)))*43758.5); }
      void main(){ vec3 c = mix(a,b,smoothstep(-.02,.55,p.y)); vec2 q = p.xz/(p.y+.35)*26.; vec2 i = floor(q); float r = h(i); c += st*step(.965,r)*smoothstep(.16,.0,length(fract(q)-.5))*smoothstep(.05,.3,p.y); gl_FragColor = vec4(c,1.); }` })); kuppel.renderOrder = -10; kuppel.frustumCulled = false; S.add(kuppel);
    mond = new T.Group(); const mk = new T.Mesh(new T.CircleGeometry(5.4, 40), new T.MeshBasicMaterial({ color: '#f4f0dc', fog: false, depthTest: false, transparent: true })); mk.renderOrder = -9; mond.add(mk); const mh = new T.Sprite(new T.SpriteMaterial({ map: glowMat.uniforms.t.value, color: '#8fb0ff', blending: T.AdditiveBlending, depthTest: false, depthWrite: false, fog: false, transparent: true })); mh.scale.setScalar(38); mh.renderOrder = -9; mond.add(mh); mond.position.set(-7, 25, -100); S.add(mond);
    schattenFleck = new T.Mesh(new T.CircleGeometry(.42, 24).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: 0, transparent: true, opacity: .25, depthWrite: false, map: glowMat.uniforms.t.value, alphaMap: null })); schattenFleck.scale.setScalar(1.5); schattenFleck.position.y = .04; S.add(schattenFleck);
    schildK = new T.Mesh(new T.SphereGeometry(.95, 28, 18), new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { uZeit: U.uZeit, a: { value: 1 } }, vertexShader: 'varying vec3 n,w; void main(){ vec4 m = modelViewMatrix*vec4(position,1.); n = normalize(normalMatrix*normal); w = normalize(-m.xyz); gl_Position = projectionMatrix*m; }', fragmentShader: 'uniform float uZeit,a; varying vec3 n,w; void main(){ float f = pow(1.-abs(dot(n,w)),2.2); gl_FragColor = vec4(vec3(.35,.72,1.)*(f*.95+.05+.05*sin(uZeit*4.))*a,1.); }' })); schildK.visible = false; S.add(schildK);
    funkenBauen();
    const erst = ['hoehle0', 'hoehle1', 'dinge', 'waechter_moos', MODELL[held0] || 'fips']; let fertig = 0;
    await Promise.all([fetch(`m/gluehen.json?v=${V}`).then(r => r.json()).then(j => GLUEH = j), ...erst.map(n => lade(n).then(() => melde(++fertig / erst.length)))]);
    goldBauen(); rakete = P.rakete.clone(); rakete.visible = false; S.add(rakete); heldWahl(held0); await lade(MODELL[held0] || 'fips'); stimmung(0, 1); addEventListener('resize', groesse); stufeSetzen(2);
    // der Rest lädt im Hintergrund, damit man sofort loslegen kann
    (async () => { for (const n of ['wald0', 'wald1', 'waechter_wald', 'burg0', 'burg1', 'waechter_glut', 'fips', 'nika', 'bolko', 'funkel']) { try { await lade(n); } catch (e) {} } })();
  }
  const cA = new T.Color(); const zu = (c, hex, k) => c.lerp(cA.set(hex).convertSRGBToLinear(), k), zuRoh = (c, hex, k) => c.lerp(cA.set(hex), k);
  function stimmung(w, k) {
    const w_ = WELT[w]; zu(S.fog.color, w_.nebel, k); S.fog.near += (w_.nah - S.fog.near) * k; S.fog.far += (w_.fern - S.fog.far) * k; zu(hemi.color, w_.hemi[0], k); zu(hemi.groundColor, w_.hemi[1], k); hemi.intensity += (w_.hemi[2] - hemi.intensity) * k; zu(sonne.color, w_.licht, k); sonne.intensity += (w_.stark - sonne.intensity) * k; zu(U.uRand.value, w_.rand, k);
    const u = kuppel.material.uniforms; zuRoh(u.a.value, w_.nebel, k); zuRoh(u.b.value, w_.oben, k); u.st.value += ((w_.mond ? .8 : 0) - u.st.value) * k; for (const m of mond.children) m.material.opacity += ((w_.mond ? (m.isSprite ? .5 : 1) : 0) - m.material.opacity) * k; mond.visible = mond.children[0].material.opacity > .02;
  }
  // ---- Ein Bild zeichnen ----
  const kam = new T.Vector3(0, 1.2, 4), blick = new T.Vector3(0, .7, 0); let dreh = 0, neig = 0, zeit = 0, mess = 0, bilder = 0, pruef = 0, sprang = false, staubT = 0;
  function zeichne(G, dt, info) {
    zeit += dt; U.uZeit.value = zeit; const hoch = W < H, menue = !G, dist = G ? G.dist : info.menuDist;
    strecke(dist, info.welt); const w = weltFuer(Math.floor(dist / SEG) * SEG, info.welt); stimmung(w, Math.min(1, dt * 1.6)); U.uB.value.x = G ? Math.sin(dist * .0065) * .0011 : 0;
    // Umgebungsfunken: Staub, Glühwürmchen, Funkenflug
    staubT -= dt; if (staubT < 0) { staubT = .09; const s = WELT[w].staub; funke(rz(-3.4, 3.4), rz(.2, 3.6), rz(-16, 0), rz(-.3, .3), rz(.1, s[2]), G && !G.over ? G.speed * .55 : .2, s[0], rz(.08, .2), rz(1.2, 2.6), -s[1]); }
    // Kobold
    const gx = G ? G.x : 0, gy = G ? G.y : 0;
    if (held) {
      held.g.position.set(gx, gy, 0); let tempo = 1;
      if (menue) { tu(info.jubel > 0 ? 'jubel' : 'stand', .25); dreh += ((info.dreh || 0) - dreh) * Math.min(1, dt * 7); neig = 0; }
      else {
        let n = 'lauf'; if (G.over) n = 'sturz'; else if (G.fly > 0 || gy > .12) n = 'sprung'; else if (G.slide > 0) n = 'rutsch'; else tempo = .9 + G.speed * .062;
        tu(n, n === 'sturz' ? .05 : n === 'lauf' ? .12 : .07); let d = Math.PI - dreh; d = Math.atan2(Math.sin(d), Math.cos(d)); dreh += d * Math.min(1, dt * 12); const zx = (G.lane - 1) * 1.25 - gx; neig += (-zx * .30 - neig) * Math.min(1, dt * 16);
        if (sprang && gy < .01 && !G.over) puff.staub(gx); sprang = gy > .3; if (G.slide > 0 && gy < .05 && Math.random() < dt * 40) puff.staub(gx);
      }
      if (!info.pause) held.mix.update(dt * tempo); held.g.rotation.set(0, dreh + (menue ? 0 : neig * .5), neig); if (info.foto) held.g.rotation.y = info.foto.dreh;
      held.g.visible = !(G && G.safe > 0 && !G.over && Math.floor(zeit * 14) % 2 && !info.pause);
    }
    schattenFleck.position.x = gx; schattenFleck.scale.setScalar(1.5 * Math.max(.35, 1 - gy * .25));
    schildK.visible = !!(G && G.shield && !G.over); schildK.position.set(gx, gy + .66, 0);
    rakete.visible = !!(G && G.fly > 0 && !G.over); if (rakete.visible) { rakete.position.set(gx, gy + .16, .05); rakete.rotation.set(-Math.PI / 2 + .12, 0, neig); rakete.scale.setScalar(2.3); for (let i = 0; i < 2; i++) funke(gx + rz(-.08, .08), gy + .12, .95, rz(-.4, .4), rz(-.6, .2), rz(5, 9), Math.random() < .5 ? '#ffb02a' : '#ff5a1a', rz(.4, .8), .35, 0); }
    // Objekte
    let gi = 0; const da = new Set();
    if (G) for (const o of G.objs) {
      if (o.z > 56 || o.weg) continue; const x = o.type === 'quer' ? 0 : (o.lane - 1) * 1.25;
      if (o.type === 'coin') { if (o.dead || gi >= 140) continue; o.sx = o.sx == null ? x : o.sx + (x - o.sx) * Math.min(1, dt * 14); E.set(0, zeit * 3.4 + o.z * .35, 0); M.compose(v1.set(o.sx, o.y + .05, -o.z), Q.setFromEuler(E), v2.setScalar(1)).multiply(goldBasis); gold.setMatrixAt(gi++, M); continue; }
      const kraft = o.type === 'magnet' || o.type === 'double' || o.type === 'shield' || o.type === 'rocket' || o.type === 'gem'; if (kraft && o.dead) continue;
      let d = aktiv.get(o);
      if (!d) { const wn = WELT[weltFuer(Math.floor((dist + o.z) / SEG) * SEG, info.welt)]; const n = o.type === 'pot' ? o.art || 'kessel' : o.type === 'guard' ? (P[wn.waechter] ? wn.waechter : 'waechter_moos') : o.type === 'beam' ? wn.hoch : { quer: 'querstamm', magnet: 'magnet', double: 'goldregen', shield: 'schild', rocket: 'rakete', gem: 'edelstein' }[o.type]; d = dingHolen(n); aktiv.set(o, d); d.fall = 0; d.ph = Math.random() * 6; }
      da.add(o); const q = d.o; q.position.set(x, 0, -o.z);
      if (kraft) { q.position.y = o.y + .18 + Math.sin(zeit * 3 + d.ph) * .07; q.rotation.y = Math.sin(zeit * 1.8 + d.ph) * .7 + (o.type === 'gem' ? zeit * 2 : 0); q.scale.setScalar(o.type === 'gem' ? 1.25 : 1.75); if (Math.random() < dt * 9) funke(x + rz(-.3, .3), q.position.y + rz(-.3, .3), -o.z, 0, .5, 0, info.farben[o.type] || '#fff', .3, .5, 0); }
      else if (o.dead) { d.fall = Math.min(1, d.fall + dt * 3.2); if (o.type === 'guard' || o.type === 'pot' || o.type === 'quer') { q.rotation.x = -d.fall * 1.45; } else q.position.y = d.fall * 2.4; }
      else if (o.type === 'pot' && (o.art || 'kessel') === 'kessel' && o.z < 30 && Math.random() < dt * 7) funke(x + rz(-.2, .2), .75, -o.z, rz(-.1, .1), rz(.5, 1), 0, '#e070ff', rz(.15, .3), .8, 0);
      if (d.mix && o.z < 40 && !info.pause && !o.dead) d.mix.update(dt * 1.15);
    }
    for (const [o, d] of aktiv) if (!da.has(o)) { dingWeg(d); aktiv.delete(o); }
    gold.count = gi; gold.instanceMatrix.needsUpdate = true;
    if (G && G.magnet > 0 && !G.over) { const a = zeit * 7; for (let i = 0; i < 2; i++) funke(gx + Math.cos(a + i * 3.1) * .8, gy + .55 + Math.sin(a * .7 + i) * .3, Math.sin(a + i * 3.1) * .8, 0, 0, 0, '#9fd8ff', .26, .25, 0); }
    if (!info.pause) funkenRunde(dt);
    // Kamera
    const k = Math.min(1, dt * (menue ? 4 : 9)); let fx, fy, fz, bx, by, bz;
    if (menue) { const o = info.oben; fx = 0; fy = 1.15; fz = hoch ? 4.2 : 4.1; bx = hoch ? 0 : info.seite; by = hoch ? .62 - o : .62; bz = 0; if (!hoch) fx = info.seite; }
    else if (G.over) { fx = gx * .5 + 1.1; fy = 1.7; fz = hoch ? 4.3 : 3.6; bx = gx + (!hoch && G.crashT > 1.2 ? 1.5 : 0); by = hoch ? (G.crashT > 1.2 ? -1.35 : -.1) : .35; bz = -.2; }
    else { const f = Math.min(1, (G.speed - 10) / 16); fx = gx * .62; fy = 2.95 + gy * (G.fly > 0 ? .92 : .55); fz = 4.35 + f * .35; bx = gx * .74; by = 1.0 + gy * .42; bz = -4.2; }
    if (info.foto) { [fx, fy, fz] = info.foto.von; [bx, by, bz] = info.foto.nach; } // nur für das Startbild
    kam.lerp(v1.set(fx, fy, fz), k); blick.lerp(v1.set(bx, by, bz), k); K.position.copy(kam); if (G && G.shake > 0) { K.position.x += rz(-.12, .12) * G.shake; K.position.y += rz(-.1, .1) * G.shake; } K.lookAt(blick); if (G && !G.over) K.rotateZ(-neig * .10); kuppel.position.copy(K.position); mond.position.x = hoch ? -7 : -32;
    R.render(S, K);
    // Zu langsam? Dann Schärfe und Schatten runterdrehen, damit es flüssig bleibt
    if (G && !info.pause && !G.over && document.visibilityState === 'visible') { mess += info.roh; bilder++; if (mess > 2.5) { const fps = bilder / mess; pruef = fps < 42 ? pruef + 1 : 0; if (pruef >= 2 && stufe > 0 && !info.fest) { stufeSetzen(stufe - 1); pruef = 0; } mess = 0; bilder = 0; } } else { mess = 0; bilder = 0; }
  }
  function neu() { for (const [, d] of aktiv) dingWeg(d); aktiv.clear(); streckeLeeren(); sprang = false; if (held) { held.an = ''; held.mix.stopAllAction(); } }
  return { start, zeichne, neu, heldWahl, puff, SEG, get stufe() { return stufe; }, stufeSetzen, info: () => R.info.render };
})();
