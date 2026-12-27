/* Schlagabtausch – Anime-Kämpfer aus Blender (tools/blender/schach/). Lädt die Modelle, malt sie im Toon-Look und mischt die Bewegungen. */
(function(){
const T=THREE,KF={bereit:{},ich:null,an:true};window.KF=KF;
const V='?v=1';
/* Palette: 16 Felder (u) x Verlauf (v). Alpha = Oberfläche: 255 normal, 170 Metall, 90 leuchtet */
const LEUCHT=[7,8,9,14];
const TEAMF={
 w:{A:'#f1e4c6',B:'#2f6fd0',M:'#d5dbe8',G:'#f0b53c',L:'#8a5530',U:'#3a4468',Li:'#24498f',gl:'#ffd76a',w:'#8a5a34'},
 b:{A:'#3a3152',B:'#d2263f',M:'#6d6a86',G:'#e0a04a',L:'#5a3030',U:'#241f33',Li:'#8d1830',gl:'#ff5470',w:'#4a3040'}};
const EIGEN={ // Haut, Haar, Iris
 p:{w:['#f6c9a2','#c9682f','#2f9a5c'],b:['#eebd98','#332c44','#d8483a']},
 n:{w:['#eab88e','#8a4a26','#3a78d8'],b:['#dba57e','#e8e4f0','#e04050']},
 b:{w:['#f7d3b4','#e9d08a','#5a6ad8'],b:['#e9c6ae','#5b4a86','#b040c8']},
 r:{w:['#e2ab82','#7a4a2a','#e0a030'],b:['#c99572','#2a2030','#ff4050']},
 q:{w:['#fad7bd','#f2c65a','#3a86d8'],b:['#f0cdbb','#241c30','#d83058']},
 k:{w:['#edb98f','#c8ccd8','#3a70b8'],b:['#d8a683','#b0303c','#e07030']}};
const rgb=h=>[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];
const PAL={};
function palette(t,c){const k=t+c;if(PAL[k])return PAL[k];const F=TEAMF[c],E=EIGEN[t][c],liste=[E[0],F.A,F.B,F.M,F.G,F.L,E[1],F.gl,'#ffffff',E[2],'#1a1220',F.U,'#e88a80',F.w,c==='w'?'#fffaf0':'#efe6ea',F.Li];
  const H=16,d=new Uint8Array(16*H*4);
  for(let u=0;u<16;u++){const a=rgb(liste[u]),un=LEUCHT.includes(u)&&u!==14;for(let v=0;v<H;v++){const s=un?1:Math.min(1,.42+.72*(1-v/(H-1))),i=(v*16+u)*4;
      // Schatten kippt ins Violette, Licht bleibt warm
      const m=1-s;d[i]=Math.min(255,a[0]*(1-m*1.0));d[i+1]=Math.min(255,a[1]*(1-m*1.12));d[i+2]=Math.min(255,a[2]*(1-m*.72)+m*14);d[i+3]=u===3||u===4?170:un?90:255;}}
  const x=new T.DataTexture(d,16,H,T.RGBAFormat);x.encoding=T.sRGBEncoding;x.minFilter=x.magFilter=T.LinearFilter;x.generateMipmaps=false;x.flipY=false;x.needsUpdate=true;return PAL[k]=x;}
const GRAD=(()=>{const x=new T.DataTexture(new Uint8Array([118,118,118,255,178,178,178,255,255,255,255,255,255,255,255,255]),4,1,T.RGBAFormat);x.minFilter=x.magFilter=T.NearestFilter;x.generateMipmaps=false;x.needsUpdate=true;return x;})();
function material(t,c,haut){const m=new T.MeshToonMaterial({color:0xffffff,map:palette(t,c),gradientMap:GRAD,skinning:!!haut});
  m.userData.u={uBlitz:{value:0},uRand:{value:new T.Color(c==='w'?0xfff0c8:0xff8aa0)}};
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,m.userData.u);
    s.fragmentShader='uniform float uBlitz;uniform vec3 uRand;\n'+s.fragmentShader
      .replace('#include <map_fragment>','vec4 tx=mapTexelToLinear(texture2D(map,vUv));float flA=tx.a;diffuseColor.rgb*=tx.rgb;')
      .replace('gl_FragColor = vec4( outgoingLight, diffuseColor.a );',`vec3 nn=normalize(normal),vv=normalize(vViewPosition);float ndv=clamp(dot(nn,vv),0.,1.);
        if(flA<.5)outgoingLight=tx.rgb*1.12;else{
          if(flA<.8){vec3 r=reflect(-vv,nn);float g=smoothstep(.52,.56,r.y)-smoothstep(.80,.84,r.y)*.55;float g2=smoothstep(-.42,-.46,r.y);outgoingLight=outgoingLight*(1.-.30*g2)+tx.rgb*g*.55+vec3(.10)*g;}
          float ri=smoothstep(.70,.76,1.-ndv)*smoothstep(-.15,.35,nn.y+.35*nn.x);outgoingLight+=uRand*tx.rgb*ri*.55;}
        outgoingLight=mix(outgoingLight,vec3(1.,.93,.86),uBlitz);
        gl_FragColor=vec4(outgoingLight,1.);`);};
  m.customProgramCacheKey=()=>'kf1';return m;}
/* Umrisslinie: eigene, an harten Kanten geglättete Normalen, sonst reißt die Linie auf */
const LIN={};
function linie(w,haut){const k=w+'_'+!!haut;if(LIN[k])return LIN[k];return LIN[k]=new T.ShaderMaterial({side:T.BackSide,skinning:!!haut,uniforms:{w:{value:w}},
  vertexShader:`uniform float w;attribute vec3 gn;
  #include <common>
  #include <skinning_pars_vertex>
  void main(){vec3 transformed=position;vec3 objectNormal=gn;
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <skinning_vertex>
  vec4 mv=modelViewMatrix*vec4(transformed,1.);vec3 n=normalize(normalMatrix*objectNormal);mv.xyz+=n*w*(clamp(-mv.z,0.,16.)*.075+.45);gl_Position=projectionMatrix*mv;}`,
  fragmentShader:'void main(){gl_FragColor=vec4(.055,.035,.075,1.);}'});}
function glaetten(g){if(g.attributes.gn)return;const p=g.attributes.position,n=g.attributes.normal,M=new Map(),N=p.count,ids=new Uint32Array(N),S=[];
  for(let i=0;i<N;i++){const k=p.getX(i)+'|'+p.getY(i)+'|'+p.getZ(i);let j=M.get(k);if(j===undefined){j=S.length/3;M.set(k,j);S.push(0,0,0);}ids[i]=j;S[j*3]+=n.getX(i);S[j*3+1]+=n.getY(i);S[j*3+2]+=n.getZ(i);}
  const o=new Float32Array(N*3);for(let i=0;i<N;i++){const j=ids[i]*3,l=Math.hypot(S[j],S[j+1],S[j+2])||1;o[i*3]=S[j]/l;o[i*3+1]=S[j+1]/l;o[i*3+2]=S[j+2]/l;}g.setAttribute('gn',new T.BufferAttribute(o,3));}
/* Laden */
let lader=null;const lauf={};
function L(){if(!lader){lader=new T.GLTFLoader();if(window.MeshoptDecoder)lader.setMeshoptDecoder(window.MeshoptDecoder);}return lader;}
const UNTEN=/^(root|pelvis|thigh|shin|foot|toe|cape|t[lr]\d)/;
KF.lade=function(t){if(!T.GLTFLoader||!T.SkeletonUtils||!window.MeshoptDecoder)return Promise.resolve(false);if(lauf[t])return lauf[t];
  return lauf[t]=MeshoptDecoder.ready.then(()=>new Promise(ok=>{const weg=e=>{console.warn('Modell fehlt',t,e);delete lauf[t];ok(false);};
    fetch((KF.pfad||'modelle/')+(t==='ich'?'ich':'kaempfer-'+t)+'.glb'+V).then(r=>{if(!r.ok)throw r.status;return r.arrayBuffer();}).then(b=>L().parse(b,'',g=>{
    g.scene.traverse(o=>{if(o.isMesh)glaetten(o.geometry);});
    if(t==='ich')KF.ich=g;else{const cl={};for(const a of g.animations){const nm=a.name;cl[nm]={u:new T.AnimationClip(nm+'_u',a.duration,a.tracks.filter(k=>UNTEN.test(k.name))),o:new T.AnimationClip(nm+'_o',a.duration,a.tracks.filter(k=>!UNTEN.test(k.name)))};}KF.bereit[t]={g,cl};}
    ok(true);},weg)).catch(weg);})).catch(()=>false);};
KF.ladeAlle=async function(){await KF.lade('ich');for(const t of 'pnbrqk')await KF.lade(t);};
/* Figur: {g,tip,update(dt,zustand),spiel(name)} */
KF.figur=function(t,c,o={}){const B=KF.bereit[t];if(!B||!KF.an)return null;
  const g=T.SkeletonUtils.clone(B.g.scene),mat=material(t,c,true),li=linie(o.linie||.011,true);let tip=null;const neu=[];
  g.traverse(x=>{if(x.name==='tip')tip=x;if(x.isSkinnedMesh){x.material=mat;x.castShadow=true;x.receiveShadow=false;x.frustumCulled=false;x.userData.ol=true;neu.push(x);}});
  for(const x of neu){const l=new T.SkinnedMesh(x.geometry,li);l.bind(x.skeleton,x.bindMatrix);l.position.copy(x.position);l.quaternion.copy(x.quaternion);l.scale.copy(x.scale);l.frustumCulled=false;l.userData.ol=true;l.raycast=()=>{};x.parent.add(l);}
  const mx=new T.AnimationMixer(g),ak={};
  for(const n in B.cl){const u=mx.clipAction(B.cl[n].u),ob=mx.clipAction(B.cl[n].o);for(const a of[u,ob]){a.play();a.enabled=true;a.setEffectiveWeight(0);}ak[n]={u,o:ob,gu:0,go:0,d:B.cl[n].u.duration};}
  const F={g,tip,mat,mx,ak,t,einmal:null,et:0,ende:null,vx:0,vz:0};
  const EINMAL=['schlag','spezial','ulti','treffer'],LAUF={stehen:1,vor:1,zurueck:1,links:1,rechts:1,luft:1,halten:1};
  F.spiel=(n,tempo=1)=>{if(!ak[n]||F.ende)return;if(n==='treffer'&&F.einmal&&F.einmal!=='treffer'&&F.et<ak[F.einmal].d*.6)return;F.einmal=n;F.et=0;F.tempo=tempo;};
  F.schluss=n=>{if(F.ende||!ak[n])return;F.ende=n;F.et=0;F.einmal=null;};
  // v: Tempo im Figurenraum (vor=+z, rechts der Figur = -x), luft: springt, halten: Strahl/Kanal
  F.update=(dt,z={})=>{const f=z.vor||0,s=z.seite||0,sp=Math.hypot(f,s),ziel={};
    if(F.ende)ziel[F.ende]=1;else if(z.luft&&ak.luft)ziel.luft=1;
    else if(sp>.35){const k=Math.min(1,(sp-.35)/1.2),a=Math.abs(f)/(Math.abs(f)+Math.abs(s)+1e-6);ziel[f>=0?'vor':'zurueck']=k*a;ziel[s>=0?'rechts':'links']=k*(1-a);ziel.stehen=1-k;}else ziel.stehen=1;
    const mk=1-Math.exp(-dt*14);let eo=0,eu=0;
    if(F.einmal){F.et+=dt*F.tempo;const A=ak[F.einmal],r=A.d-F.et;if(r<=0)F.einmal=null;else{eo=Math.min(1,F.et/.045,r/.14);eu=sp>.8&&!z.luft?eo*.15:eo;}}
    if(z.halten&&!F.ende&&ak.halten&&!F.einmal){eo=1;eu=sp>.8?.1:.9;F.hk=Math.min(1,(F.hk||0)+dt*10);}else F.hk=0;
    if(F.ende)F.et+=dt;
    for(const n in ak){const A=ak[n];if(EINMAL.includes(n)||n==='halten')continue;const w=ziel[n]||0;A.g=(A.g||0)+(w-(A.g||0))*(F.ende===n?1-Math.exp(-dt*22):mk);
      if(n==='tod'||n==='sieg'){A.u.time=A.o.time=n==='tod'?Math.min(F.ende===n?F.et:0,A.d-1e-3):(F.ende===n?Math.min(F.et,A.d-1e-3):0);}
      else if(n!=='stehen'&&LAUF[n]){const v=n==='luft'?1:Math.max(.55,sp/(KF.schritt[t]||3.2));A.u.time=A.o.time=(((F.lt||0))%1)*A.d;A.v=v;}
      else A.u.time=A.o.time=(A.u.time+dt)%A.d;
      A.u.setEffectiveWeight(A.g*(1-eu));A.o.setEffectiveWeight(A.g*(1-eo));}
    F.lt=(F.lt||0)+dt*Math.max(.55,sp/(KF.schritt[t]||3.2))/(ak.vor?ak.vor.d:.6);
    for(const n of[...EINMAL,'halten']){const A=ak[n];if(!A)continue;const an=F.einmal===n||(n==='halten'&&F.hk>0&&!F.einmal);A.u.setEffectiveWeight(an?eu:0);A.o.setEffectiveWeight(an?eo:0);if(an)A.u.time=A.o.time=n==='halten'?((A.o.time+dt)%A.d):Math.min(F.et,A.d-1e-3);}
    mx.update(0);};
  F.blitz=v=>{mat.userData.u.uBlitz.value=v;};
  F.weg=()=>{mx.stopAllAction();mat.dispose();};
  F.update(0);return F;};
KF.schritt={p:4.6,n:4.8,b:4.0,r:3.2,q:4.6,k:3.9};
/* Waffe + Hand in der Ich-Sicht */
KF.hand=function(t,c){if(!KF.ich||!KF.an)return null;let q=null,e=null;KF.ich.scene.traverse(o=>{if(o.name==='ich_'+t)q=o;if(o.name==='spitze_'+t)e=o;});if(!q)return null;
  const g=new T.Group(),mat=material(t,c,false);mat.color.setScalar(.8);const m=new T.Mesh(q.geometry,mat);m.position.copy(q.position);m.quaternion.copy(q.quaternion);m.scale.copy(q.scale);m.userData.ol=true;m.frustumCulled=false;const l=new T.Mesh(q.geometry,linie(.0045,false));l.userData.ol=true;l.frustumCulled=false;m.add(l);g.add(m);
  const tip=new T.Object3D();tip.position.copy(e.position);g.add(tip);return{g,tip,mat};};
})();
