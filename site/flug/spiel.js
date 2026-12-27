// ================= ÜBERFLIEGER – Flugzeug, Physik, Spielablauf =================
const $=i=>document.getElementById(i),T0=performance.now(),rand=(a,b)=>a+(b-a)*Math.random();
const fmt=n=>n<1e4?Math.round(n).toLocaleString('de-DE'):n<1e6?(n/1e3).toFixed(n<1e5?1:0).replace('.',',')+' Tsd':(n/1e6).toFixed(2).replace('.',',')+' Mio';
// ---------- Spielstand ----------
// Drei Upgrades, die für immer bleiben: Einkommen, Flugzeug, Schleuder
const UP=[{k:'e',n:'Einkommen',b:38,g:1.18},{k:'p',n:'Flugzeug',b:34,g:1.185},{k:'s',n:'Schleuder',b:28,g:1.17}];
const SKEY='ueberflieger2';let sv={r:0,m:0,b:[0,0,0],z:[0,0,0],fm:0,c:0,e:0,p:0,s:0,fz:0,fl:0,snd:1};
// Stände aus v0.2 (Level) auf die drei Maps umrechnen: geschaffte Level = geschaffte Maps, nichts geht verloren
const wandle=j=>{if(j.lv&&!j.b){const L=Math.min(3,j.lv);j.r=0;j.m=L-1;j.z=[0,1,2].map(i=>j.lv>i+1&&i<2?1:0);j.b=[0,1,2].map(i=>i===j.lv-1?(j.best||0):0);j.fm=j.fz||0;}delete j.lv;delete j.best;return j;};
try{const s=JSON.parse(localStorage.getItem(SKEY));if(s&&s.p>=0)sv=Object.assign(sv,wandle(s));}catch(e){}
let cloudOk=false;const save=()=>{sv.t=Date.now();try{localStorage.setItem(SKEY,JSON.stringify(sv));}catch(e){}try{if(cloudOk&&window.BB&&BB.loggedIn&&BB.cloud)BB.cloud.put('uf',sv);}catch(e){}};
// Konto (nur bubatzbande.de): weiter gespielter Stand gewinnt
async function cloudLaden(){try{if(!(window.BB&&BB.cloud))return;const lim=(p,ms)=>Promise.race([p,new Promise(r=>setTimeout(()=>r('zeit'),ms))]);if(BB.ready)await lim(BB.ready,4000);if(!BB.loggedIn)return;const c=await lim(BB.cloud.get('uf'),6000);if(c==='zeit')return;const j=c&&(typeof c==='string'?JSON.parse(c):c.d?JSON.parse(c.d):c);cloudOk=true;
  if(j&&j.p>=0)wandle(j);const st=x=>x.r*3+x.z[0]+x.z[1]+x.z[2];if(j&&j.p>=0&&(st(j)>st(sv)||st(j)===st(sv)&&(j.t||0)>(sv.t||0))){if(mode!=='menu')return void(cloudOk=false);Object.assign(sv,j,{snd:sv.snd});try{localStorage.setItem(SKEY,JSON.stringify(sv));}catch(e){}menue();}else save();}catch(e){}}
const lautst=()=>{let v=1;try{const b=window.BB&&BB.vol&&BB.vol();if(b&&typeof b==='object')v=Math.min(1.4,b.s*2);}catch(e){}return sv.snd?.7*v:0;};
// Drei Maps mit je einem Ziel; sind alle drei geschafft, startet die nächste Runde mit längeren Strecken
const KM=2.5,ZIEL=[6000,8800,12000],MAPS=[0,1,2],wi=()=>MAPS[sv.m]; // KM: angezeigte Meter je Einheit
const zielL=m=>Math.round(ZIEL[m===undefined?sv.m:m]*(1+sv.r*.5)),best=()=>sv.b[sv.m],offen=m=>m===0||!!sv.z[m-1]||!!sv.z[m];
const proz=(u,L)=>{const q=clamp(u/L*100,0,100);return(q<10?(Math.floor(q*10)/10).toLocaleString('de-DE'):Math.floor(q))+' %';};
const km=(u,n)=>(u*KM/1000).toLocaleString('de-DE',{minimumFractionDigits:n,maximumFractionDigits:n})+' km';
const preis=i=>Math.round(UP[i].b*Math.pow(UP[i].g,sv[UP[i].k]));
// Flugzeuge: ab bestimmtem Flugzeug-Level frei. m = Motor/Tank, g = Geld
const FZ=[{id:'p1',n:'Klapperkiste',ab:1,m:1,g:1},{id:'p2',n:'Stadtfalke',ab:15,m:1.25,g:1.4},{id:'p3',n:'Brummer',ab:30,m:1.55,g:2},{id:'p4',n:'Nordstern',ab:45,m:1.9,g:2.8}];
const fz=()=>FZ[sv.fz]||FZ[0],frei=i=>i<=sv.fm||sv.p+1>=FZ[i].ab;
// Verdienst: feste Münzen je Strecke und je eingesammelter Münze, alles mal Multiplikator
const PRO_M=.12,PRO_MZ=4,muenzW=()=>(1+sv.e*.16)*fz().g,malT=()=>'×'+muenzW().toLocaleString('de-DE',{minimumFractionDigits:1,maximumFractionDigits:2});
// Bauteile in fester Reihenfolge, ab p = Flugzeug-Level minus 1: am Anfang gibt's nur den nackten Rumpf
const TEILE=[[1,'Reifen'],[3,'Flügel'],[5,'Propeller'],[7,'Heck'],[9,'Cockpit'],[11,'Großflügel'],[13,'Tank'],[16,'Turbomotor'],[19,'Panzerung'],[23,'Extratank'],[27,'Düsen']];
const bau=p=>({fl:p<3?-1:p<11?1:2,ru:p<9?0:p<19?1:2,mo:p<5?0:p<16?1:2,heck:p<7?-1:p<19?0:1,tank:p>=13,gear:p>=1,glass:p>=9,jet:p>=27,spitz:p>=23});

// ---------- Flugzeug aus Teilen ----------
const plane=new THREE.Group(),planeIn=new THREE.Group();plane.add(planeIn);scene.add(plane);plane.rotation.order='YXZ';
let PA={},scarf=null;
const pm=(n,x,y,z,g)=>{const m=new THREE.Mesh(geo(n),MAT.obj);m.position.set(x||0,y||0,z||0);m.castShadow=m.receiveShadow=true;(g||planeIn).add(m);return m;};
function baueFlieger(){if(scarf)scarf.geometry.dispose();planeIn.clear();PA={parts:[]};const id=fz().id,I=FLUGINFO[id],T=bau(sv.p),P=m=>{PA.parts.push(m);return m;};
  pm(id+'_body'+T.ru);if(T.glass){const g=new THREE.Mesh(geo(id+'_glass'),MAT.glas);g.renderOrder=6;planeIn.add(g);}
  if(T.heck>=0)P(pm(id+'_tail'+T.heck));if(T.gear)P(pm(id+'_gear'));
  const wt=T.fl;if(wt>=0)for(const s of[1,-1]){const m=P(pm(`${id}_wing${wt}`,0,I.wz,0));m.scale.x=s;m.userData.s=s;PA[s>0?'wr':'wl']=m;}
  const mt=T.mo;if(mt){pm(id+'_mot'+mt);PA.prop=P(pm(id+'_prop'+mt,0,I.nz,-I.ny-(mt===2?.18:.2)));
    const d=new THREE.Mesh(DISKG,PROPM);d.scale.setScalar(mt===2?1.4:1.05);d.position.copy(PA.prop.position);d.position.z-=.08;planeIn.add(d);PA.disk=d;}
  if(T.jet)for(const s of[1,-1]){const u=.42,x=s*(.3+I.sp*u);const j=P(pm(id+'_jet',x,I.wz+I.dih*u-.62,-(I.sw*u)-.2));j.userData.jet=1;(PA.jets=PA.jets||[]).push(j);}
  if(T.tank){const r=I.r;P(pm(id+'_tank',0,-r-.42,.2)).scale.setScalar(lerp(.65,1,Math.min(1,sv.p/20)));}if(T.spitz)for(const s of[1,-1])P(pm(id+'_tank',s*(.3+I.sp*.7),I.wz+I.dih*.7-.48,-(I.sw*.7))).scale.setScalar(.72);
  const pi=pm('pilot',0,I.ck[1]-.02,-I.ck[0]+.05);pi.scale.setScalar(1.05);PA.pilot=pi;
  const N=12,g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(N*6),3));const ix=[];for(let i=0;i<N-1;i++){const a=i*2;ix.push(a,a+1,a+2,a+1,a+3,a+2);}g.setIndex(ix);
  scarf=new THREE.Mesh(g,SCARFM);scarf.position.set(.12,I.ck[1]+.05,-I.ck[0]+.25);scarf.frustumCulled=false;scarf.castShadow=true;planeIn.add(scarf);
  PA.tip=new V3(.3+I.sp*(wt===2?1.1:wt===1?.75:.1),I.wz+I.dih,-I.sw*(wt===2?1:.6));PA.I=I;PA.span=PA.tip.x;}
const DISKG=new THREE.CircleGeometry(1,32);
const PROPM=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,uniforms:{a:{value:0},t:G.uTime},vertexShader:'varying vec2 v;void main(){v=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform float a,t;varying vec2 v;void main(){float r=length(v)*2.;if(r>1.)discard;float s=.5+.5*sin(atan(v.y,v.x)*4.+t*31.);gl_FragColor=vec4(mix(vec3(.12),vec3(.9,.7,.15),step(.88,r)),a*(.1+.16*s+.2*step(.88,r))*step(.14,r));}'});
const SCARFM=std({color:LC(0xe8b32c),side:THREE.DoubleSide,roughness:.85},{key:'schal'});
function schal(t,v){const p=scarf.geometry.attributes.position.array,N=12,k=clamp(v/40,.12,1);for(let i=0;i<N;i++){const s=i/(N-1),z=s*1.9*(.35+.65*k),y=-s*s*1.2*(1-k)+Math.sin(t*(7+v*.12)-s*6)*.2*s,x=Math.sin(t*(5+v*.1)-s*5+1)*.18*s;p.set([x-.02,y+.13,z,x+.02,y-.13,z],i*6);}scarf.geometry.attributes.position.needsUpdate=true;scarf.geometry.computeVertexNormals();}

// ---------- Schleuder & Rampe ----------
const DECK=16,BAHN=22,SPR=18,SPH=4.8,basis=new THREE.Group();scene.add(basis);
const rampe=new THREE.Mesh(geo('rampe'),MAT.obj),schl=new THREE.Mesh(geo('schleuder'),MAT.obj);const bahn=new THREE.Mesh(geo('bahn'),MAT.obj),sprung=new THREE.Mesh(geo('sprung'),MAT.obj);bahn.position.y=sprung.position.y=DECK;sprung.position.z=-BAHN;[rampe,schl,bahn,sprung].forEach(m=>{m.castShadow=m.receiveShadow=true;basis.add(m);});rampe.position.y=DECK;schl.position.set(0,DECK,-1.2);
const bandM=std({color:LC(0x4a1712),roughness:.55},{key:'band'}),baender=[1,-1].map(s=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(.085,.085,1,8),bandM);m.castShadow=true;m.userData.s=s;basis.add(m);return m;});
// Höhe des Rumpfs über der Bahn (ohne Reifen rutscht er auf dem Bauch) und Verlauf der Sprungrampe
const rad=()=>sv.p>=1?1.38:.82,bahnY=z=>{const u=clamp((-BAHN-z)/SPR,0,1);return SPH*u*u;},bahnS=z=>2*SPH/SPR*clamp((-BAHN-z)/SPR,0,1);
const rollen=(o,dt)=>{o.v=Math.max(9,o.v-((sv.p>=1?1.2:9)+9.4*Math.sin(Math.atan(bahnS(o.z)))*.6)*dt);o.z-=o.v*Math.cos(o.th)*dt;o.x=clamp(o.x+(o.lat*.09-o.x)*Math.min(1,dt*3),-2.4,2.4);o.th=Math.atan(bahnS(o.z));o.y=DECK+rad()+bahnY(o.z);return o.z>-BAHN-SPR;};
const _x=new V3(),_y=new V3(),_z=new V3(),UPV=new V3(0,1,0);
function band(px,py,pz){for(const b of baender){const s=b.userData.s;_x.set(s*6.1,DECK+6.9,-1.2);_y.set(px+s*.75,py,pz);_z.subVectors(_y,_x);const l=_z.length();b.position.addVectors(_x,_y).multiplyScalar(.5);b.quaternion.setFromUnitVectors(UPV,_z.normalize());const d=clamp(1.5-l*.035,.55,1.3);b.scale.set(d,l,d);}}

// ---------- Partikel ----------
function Part(n,add){const g=new THREE.BufferGeometry(),P=new Float32Array(n*3),C=new Float32Array(n*4),S=new Float32Array(n);g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('col',new THREE.BufferAttribute(C,4));g.setAttribute('sz',new THREE.BufferAttribute(S,1));
  const m=new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:add?THREE.AdditiveBlending:THREE.NormalBlending,uniforms:{sc:{value:600}},vertexShader:'attribute vec4 col;attribute float sz;uniform float sc;varying vec4 vC;void main(){vC=col;vec4 m=modelViewMatrix*vec4(position,1.);gl_PointSize=min(sz*sc/-m.z,420.);gl_Position=projectionMatrix*m;}',
   fragmentShader:add?'varying vec4 vC;void main(){float d=length(gl_PointCoord-.5)*2.;if(d>1.)discard;gl_FragColor=vec4(vC.rgb*vC.a*pow(1.-d,1.6),1.);}':'varying vec4 vC;void main(){vec2 q=gl_PointCoord-.5;float d=length(q)*2.;if(d>1.)discard;float a=vC.a*smoothstep(1.,.25,d);gl_FragColor=vec4(vC.rgb*(.72-.55*q.y),a);\n#include <tonemapping_fragment>\n#include <encodings_fragment>\n}'}));
  m.frustumCulled=false;m.renderOrder=add?8:7;scene.add(m);const L=[];for(let i=0;i<n;i++)L.push({l:0});let k=0;
  return{m,emit(o){const p=L[k];k=(k+1)%n;Object.assign(p,{x:0,y:0,z:0,vx:0,vy:0,vz:0,l:1,m:1,s:1,gs:0,r:1,g:1,b:1,a:1,gr:0,dr:0},o);p.m=p.l;},upd(dt){for(let i=0;i<n;i++){const p=L[i];if(p.l>0){p.l-=dt;p.vy-=p.gr*dt;const d=1-p.dr*dt;p.vx*=d;p.vy*=d;p.vz*=d;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;p.s+=p.gs*dt;const f=Math.max(0,p.l/p.m);P[i*3]=p.x;P[i*3+1]=p.y;P[i*3+2]=p.z;C[i*4]=p.r;C[i*4+1]=p.g;C[i*4+2]=p.b;C[i*4+3]=p.a*Math.min(1,f*1.6);S[i]=p.s;}else S[i]=0;}g.attributes.position.needsUpdate=g.attributes.col.needsUpdate=g.attributes.sz.needsUpdate=true;m.material.uniforms.sc.value=R.getDrawingBufferSize(new THREE.Vector2()).y*.8;}};}
const rauch=Part(320,false),funk=Part(420,true);
function knall(x,y,z,n,c){for(let i=0;i<n;i++)funk.emit({x,y,z,vx:rand(-16,16),vy:rand(-4,20),vz:rand(-26,8),l:rand(.4,1.1),s:rand(.25,.7),r:c[0],g:c[1],b:c[2],a:2.5,gr:22,dr:.8});}
function staub(x,y,z,n,c,k){for(let i=0;i<n;i++)rauch.emit({x:x+rand(-2,2),y:y+rand(0,1),z:z+rand(-2,2),vx:rand(-7,7),vy:rand(1,8),vz:rand(-14,3),l:rand(.7,1.7),s:rand(1.5,3)*(k||1),gs:5,r:c[0],g:c[1],b:c[2],a:.55,dr:1.4});}
// Kondensstreifen an den Flügelspitzen
const TN=46;const trails=[1,-1].map(s=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(TN*6),3));g.setAttribute('al',new THREE.BufferAttribute(new Float32Array(TN*2),1));const ix=[];for(let i=0;i<TN-1;i++){const a=i*2;ix.push(a,a+1,a+2,a+1,a+3,a+2);}g.setIndex(ix);
  const m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,vertexShader:'attribute float al;varying float a;void main(){a=al;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',fragmentShader:'varying float a;void main(){gl_FragColor=vec4(vec3(1.),a);\n#include <tonemapping_fragment>\n#include <encodings_fragment>\n}'}));m.frustumCulled=false;m.renderOrder=7;scene.add(m);return{m,s,p:[]};});
function trailUpd(dt,k){for(const t of trails){_x.copy(PA.tip);_x.x*=t.s;planeIn.localToWorld(_x);t.p.unshift({x:_x.x,y:_x.y,z:_x.z,k});if(t.p.length>TN)t.p.pop();const P=t.m.geometry.attributes.position.array,A=t.m.geometry.attributes.al.array;for(let i=0;i<TN;i++){const q=t.p[Math.min(i,t.p.length-1)],w=.05+i*.006;P.set([q.x,q.y-w,q.z,q.x,q.y+w,q.z],i*6);A[i*2]=A[i*2+1]=q.k*.6*(1-i/TN)*Math.min(1,i/3);}t.m.geometry.attributes.position.needsUpdate=t.m.geometry.attributes.al.needsUpdate=true;}}

// ---------- Ton (alles erzeugt, keine Dateien) ----------
const Ton=(()=>{let a,mas,wind,wg,wf,eng,eg,ef,nb,ck=0,ct=0;function init(){if(a)return;try{a=new(window.AudioContext||window.webkitAudioContext)();}catch(e){return;}mas=a.createGain();mas.gain.value=lautst();const cp=a.createDynamicsCompressor();mas.connect(cp);cp.connect(a.destination);
  nb=a.createBuffer(1,a.sampleRate*2,a.sampleRate);const d=nb.getChannelData(0);let l=0;for(let i=0;i<d.length;i++){l=l*.6+(Math.random()*2-1)*.4;d[i]=l;}
  wind=a.createBufferSource();wind.buffer=nb;wind.loop=true;wf=a.createBiquadFilter();wf.type='bandpass';wf.Q.value=.6;wf.frequency.value=300;wg=a.createGain();wg.gain.value=0;wind.connect(wf);wf.connect(wg);wg.connect(mas);wind.start();
  eg=a.createGain();eg.gain.value=0;ef=a.createBiquadFilter();ef.type='lowpass';ef.frequency.value=700;eng=[1,1.01,.5].map((k,i)=>{const o=a.createOscillator();o.type=i===2?'square':'sawtooth';o.frequency.value=70*k;o.connect(ef);o.start();o.k=k;return o;});ef.connect(eg);eg.connect(mas);}
  const tone=(f,f2,d,v,ty,dl)=>{if(!a||!sv.snd)return;const t=a.currentTime+(dl||0),o=a.createOscillator(),g=a.createGain();o.type=ty||'sine';o.frequency.setValueAtTime(f,t);if(f2)o.frequency.exponentialRampToValueAtTime(f2,t+d);g.gain.setValueAtTime(0.0001,t);g.gain.linearRampToValueAtTime(v,t+.008);g.gain.exponentialRampToValueAtTime(.0008,t+d);o.connect(g);g.connect(mas);o.start(t);o.stop(t+d+.02);};
  const rausch=(f,f2,d,v,q)=>{if(!a||!sv.snd)return;const t=a.currentTime,s=a.createBufferSource(),b=a.createBiquadFilter(),g=a.createGain();s.buffer=nb;s.loop=true;b.type='bandpass';b.Q.value=q||.8;b.frequency.setValueAtTime(f,t);b.frequency.exponentialRampToValueAtTime(f2,t+d);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+d);s.connect(b);b.connect(g);g.connect(mas);s.start(t,Math.random());s.stop(t+d+.05);};
  return{init(){init();if(a&&a.state!=='running')a.resume();},mute(){if(mas)mas.gain.value=lautst();},pause(p){if(a)p?a.suspend():a.resume();},
   flug(v,m){if(!a)return;const t=a.currentTime;wg.gain.setTargetAtTime(clamp(v/90,0,1)**1.5*.9,t,.1);wf.frequency.setTargetAtTime(200+v*13,t,.1);eg.gain.setTargetAtTime(m?.085:0,t,.12);eng.forEach(o=>o.frequency.setTargetAtTime((58+v*.9+Math.min(sv.p,40)*1.2)*o.k,t,.1));},
   muenze(){const n=performance.now();ck=n-ct<700?Math.min(ck+1,12):0;ct=n;const f=[0,2,4,7,9,12,14,16,19,21,24,26,28][ck];tone(880*2**(f/12),0,.16,.16,'triangle');tone(1760*2**(f/12),0,.12,.06,'sine',.03);},
   ring(){rausch(400,2600,.5,.8);tone(330,1320,.35,.16,'sawtooth');},kan(){tone(520,780,.12,.18,'square');tone(780,1040,.16,.14,'square',.1);},zieh(k){tone(90+k*120,100+k*150,.07,.08,'sawtooth');},los(p){rausch(2200,240,.7,1.4);tone(180,60,.35,.4,'triangle');if(p){[660,880,1320].forEach((f,i)=>tone(f,0,.25,.14,'triangle',i*.07));}},
   krach(){rausch(1400,90,.9,2.6,.4);tone(110,34,.6,.7,'square');tone(70,28,.8,.6);},rums(){rausch(700,160,.28,1.2);tone(120,50,.2,.4);},kauf(){tone(440,660,.09,.16,'square');tone(880,0,.18,.14,'triangle',.08);rausch(3000,1500,.12,.3);},nein(){tone(170,120,.16,.16,'square');},nitro(){rausch(300,3600,1,1.5);tone(120,420,.8,.2,'sawtooth');},
   sieg(){[523,659,784,1047,784,1047,1319].forEach((f,i)=>{tone(f,0,.3,.17,'square',i*.12);tone(f/2,0,.3,.14,'triangle',i*.12);});}};})();

// ---------- Zustand ----------
let mode='menu',tm=0,pull=0,shake=0,slow=1,steer={x:0,y:0,on:false,ax:0,ay:0},keys={},trueT=0,evoT=0,camK=0;
const F={x:0,y:0,z:0,v:0,th:0,lat:0,roll:0,yaw:0,fuel:0,fuelM:1,hp:1,nitro:0,nT:0,boost:0,coins:0,earn:0,dead:0,inv:0,max:0,ringN:0,b:0};
const params=()=>{const p=sv.p,s=sv.s,m=fz().m,x=1-Math.exp(-p/13),y=1-Math.exp(-s/16);return{v0:26+58*y+s*.35,sink:p<3?11:9-7.4*x,drag:.0026-.0014*x,thr:p>=5?(3+13*x+Math.min(9,p*.11))*Math.sqrt(m):0,fuel:(1+p*.42+p*p*.008)*m,hp:2+Math.min(7,Math.floor(p/7)),agil:(p<3?.45:p<7?.8:.95)+.2*x};};
const debris=[];
function menue(neu){mode='menu';tm=0;pull=0;F.dead=0;planeIn.rotation.set(0,0,0);debris.splice(0).forEach(d=>scene.remove(d.m));plane.visible=true;if(neu||W.i!==wi()||W.lvl!==sv.r){ladeWelt(wi(),zielL(),sv.r*3+sv.m+1);W.lvl=sv.r;}else{W.col.forEach(c=>c.off=0);W.coins.forEach(c=>c.on=1);W.rings.forEach(c=>c.on=1);W.cans.forEach(c=>c.on=1);W.dirty=1;streame(0,true);}
  baueFlieger();Object.assign(F,{x:0,y:DECK+rad(),z:1.5,v:0,th:0,roll:0,yaw:0,lat:0});trails.forEach(t=>t.p=[]);bestM.visible=best()>20&&best()<zielL()-5;bestM.position.set(-9,hoehe(W.i,-9,-best()),-best());basis.visible=true;$('ui').className='menu';zeigeUp();zeigeFz();W.ci=0;$('lvl').textContent=WELT[wi()].n;$('ziel').textContent=`Map ${sv.m+1} von 3${sv.r?' · Runde '+(sv.r+1):''} · Ziel ${km(zielL(),0)}`;$('ml').disabled=sv.m===0;$('mr').disabled=sv.m===2;$('mr').classList.toggle('zu',sv.m<2&&!offen(sv.m+1));anzeige(best());$('hint').style.display=sv.fl<3?'':'none';GFX.spd=0;zeigeC();}
const zeigeC=()=>{$('cz').textContent=fmt(sv.c+(mode==='flug'||mode==='tot'?F.earn:0));};
function info(i){if(i===0)return'+'+Math.round(sv.e*16)+' % Münzen';if(i===2){const k=x=>26+58*(1-Math.exp(-x/16))+x*.35;return'+'+Math.round((k(sv.s)/k(0)-1)*100)+' % Kraft';}
  const t=TEILE.find(t=>t[0]>sv.p),f=FZ.find((f,k)=>!frei(k));if(t&&(!f||t[0]<f.ab-1))return t[1]+' ab '+(t[0]+1);return f?f.n+' ab '+f.ab:'+ Reichweite';}
function zeigeUp(){UP.forEach((u,i)=>{const b=$('u'+i),l=sv[u.k],p=preis(i);b.classList.toggle('no',p>sv.c);b.querySelector('b').textContent=fmt(p);b.querySelector('small').textContent='Level '+(l+1);b.querySelector('u').textContent=info(i);b.setAttribute('aria-label',`${u.n}, Level ${l+1}, Preis ${p}`);});zeigeC();}
// Anzeige rechts: Fortschritt bis zum Ziel in Prozent
function anzeige(u){const L=zielL(),q=clamp(u/L,0,1)*100;$('pf').style.height=q+'%';$('pp').style.bottom=q+'%';$('pz').textContent=proz(u,L);$('bm').style.bottom=clamp(best()/L*100,0,100)+'%';$('bm').style.display=mode==='flug'&&best()>20?'':'none';$('prog').setAttribute('aria-valuenow',Math.floor(q));}
function karte(d){if(mode!=='menu')return;Ton.init();const m=sv.m+d;if(m<0||m>2)return;if(!offen(m)){Ton.nein();pop(`Erst ${WELT[MAPS[m-1]].n} schaffen`,'r');return;}sv.m=m;save();Ton.kauf();menue(true);kamera(.016,true);}
function zeigeFz(){FZ.forEach((f,i)=>{const b=$('f'+i),zu=!frei(i);b.className=(zu?'zu':'')+(sv.fz===i?' an':'');b.setAttribute('aria-pressed',sv.fz===i);b.querySelector('span').textContent=zu?'Level '+f.ab:f.n;});}
function waehle(i){if(mode!=='menu')return;Ton.init();if(!frei(i)){Ton.nein();pop('Ab Flugzeug-Level '+FZ[i].ab,'r');return;}if(sv.fz===i)return;sv.fz=i;save();Ton.kauf();baueFlieger();zeigeFz();evoT=1;}
function kaufe(i){if(mode!=='menu')return;Ton.init();const p=preis(i);if(sv.c<p){Ton.nein();const b=$('u'+i);b.classList.remove('sh');void b.offsetWidth;b.classList.add('sh');return;}
  const a=JSON.stringify(bau(sv.p));sv.c-=p;sv[UP[i].k]++;save();Ton.kauf();const nf=i===1?FZ.findIndex((f,k)=>k>sv.fm&&sv.p+1>=f.ab):-1;if(nf>0){sv.fm=nf;sv.fz=nf;save();}if(i===1)baueFlieger();zeigeUp();zeigeFz();evoT=1;const big=a!==JSON.stringify(bau(sv.p));
  for(let k=0;k<(big?46:14);k++)funk.emit({x:F.x+rand(-3,3),y:F.y+rand(-.5,1.5),z:F.z+rand(-3,3),vx:rand(-6,6),vy:rand(2,10),vz:rand(-6,6),l:rand(.4,1),s:rand(.2,.5),r:1,g:.75,b:.2,a:2.4,gr:12});if(nf>0){pop('Neu: '+FZ[nf].n,'g');Ton.sieg();shake=.3;}else if(big){const t=TEILE.find(t=>t[0]===sv.p);pop(t?t[1]+'!':'Neues Bauteil!','g');Ton.ring();shake=.25;}}
let popT=0;function pop(t,c){const e=$('pop');e.textContent=t;e.className='';void e.offsetWidth;e.className='on '+(c||'');}

// Schleuder: Flugzeug greifen, zurückziehen, zielen – Richtung und Kraft kommen direkt aus dem Zug
// Zugweg wächst mit der Schleuder bis Level 11, danach gibt's nur noch mehr Kraft
const RUHE=1.5,zugMax=()=>4.6+Math.min(10,sv.s)*.5;const zugV=()=>({k:clamp((F.z-RUHE)/zugMax(),0,1),sx:clamp(-F.x/6,-1,1)});
function abschuss(P){const z=zugV();return{v:P.v0*(.3+.7*z.k),th:0,lat:z.sx*24};}
function start(){const P=params(),A=abschuss(P),k=zugV().k;mode='flug';tm=0;Object.assign(F,{v:A.v,th:A.th,lat:A.lat,frei:.55,bahn:1,rep:700,fuel:P.fuel,fuelM:P.fuel,hp:P.hp,nT:0,boost:0,coins:0,earn:0,dead:0,inv:0,max:0,b:0,thr:0,up:0,P:null});sv.fl++;W.ci=0;
  Ton.los(k>.92);shake=.3+k*.5;$('ui').className='flug';staub(0,DECK+.3,2,14,[.75,.68,.55]);steer.x=steer.y=0;zeigeC();for(const d of punkte)d.visible=false;}
const punkte=[];{const g=new THREE.SphereGeometry(.3,10,8);for(let i=0;i<16;i++){const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:.95-i*.045,fog:false}));m.visible=false;m.scale.setScalar(1.25-i*.035);scene.add(m);punkte.push(m);}}
function zielbahn(){const P=params(),A=abschuss(P);let x=F.x,y=F.y,z=F.z,v=A.v,th=A.th,l=A.lat;let n=0;const o={x,y,z,v,th:0,lat:l};for(let i=0;i<240&&rollen(o,1/60);i++);({x,y,z,v,th}=o);for(let i=0;i<16*7;i++){const d=1/60;th+=(-.07-th)*d*1.4;v=Math.max(6,v+(-9.4*Math.sin(th)-P.drag*v*v)*d);y+=(v*Math.sin(th)-Math.min(17,P.sink*Math.pow(23/Math.max(8,v),1.35)))*d;x+=l*d;z-=v*Math.cos(th)*d;if(i%7===6){const m=punkte[n++];m.visible=y>1;m.position.set(x,y,z);}}}

function zerlege(kraft){for(const m of PA.parts){m.updateWorldMatrix(true,false);const g=new THREE.Mesh(m.geometry,m.material);m.matrixWorld.decompose(g.position,g.quaternion,g.scale);g.castShadow=true;scene.add(g);debris.push({m:g,v:new V3(rand(-9,9),rand(4,15),-F.v*rand(.15,.6)+rand(-4,4)),w:new V3(rand(-7,7),rand(-7,7),rand(-7,7)),l:9});m.visible=false;}if(PA.disk)PA.disk.visible=false;}
function crash(hart){if(F.dead)return;F.dead=1;Ton.krach();shake=1.6;slow=.25;zerlege();const c=W.i===3?[.85,.9,1]:W.i===2?[.8,.7,.6]:[.5,.42,.33];staub(F.x,F.y,F.z,34,c,1.4);for(let i=0;i<10;i++)rauch.emit({x:F.x,y:F.y,z:F.z,vx:rand(-4,4),vy:rand(3,9),vz:rand(-8,2),l:rand(1,2.4),s:3,gs:4,r:.09,g:.08,b:.08,a:.7,dr:1});knall(F.x,F.y,F.z,70,[1,.5,.12]);F.v*=.35;F.vy=Math.max(5,F.v*.25);try{navigator.vibrate&&navigator.vibrate(60);}catch(e){}}
function ende(z){if(mode==='panel')return;const kr=F.dead;mode='panel';slow=1;const L=zielL(),d=clamp(F.max,0,L),rek=d>best(),erst=z&&!sv.z[sv.m];const st=Math.round(d*KM*PRO_M),mz=F.coins*PRO_MZ,bon=erst?Math.round(L*.35):0,ges=Math.round((st+mz+bon)*muenzW());sv.c+=ges;if(rek)sv.b[sv.m]=d;
  $('pt').textContent=z?`${WELT[wi()].n} geschafft!`:rek&&sv.fl>1?'Neuer Rekord!':kr?'Bruchlandung':'Gelandet';$('pd').textContent=km(d,2);$('p2').textContent=km(best(),2);$('q1').textContent=km(d,2);$('s1').textContent=fmt(st);$('q2').textContent=F.coins;$('s2').textContent=fmt(mz);$('zb').hidden=!bon;$('s3').textContent=fmt(bon);$('mal').textContent=malT();$('neuR').hidden=!(rek&&sv.fl>1);if(rek)try{if(window.BB&&BB.record)BB.record('uf',Math.round(d*KM),{m:sv.m,r:sv.r});}catch(e){}$('p1').textContent='+'+fmt(ges);$('pb').style.width=clamp(d/L*100,2,100)+'%';anzeige(d);
  let tx=`${WELT[wi()].n}: ${proz(d,L)} von ${km(L,0)}`,kn='Weiter';
  if(erst){sv.z[sv.m]=1;
    if(sv.z.every(x=>x)){sv.r++;sv.z=[0,0,0];sv.b=[0,0,0];sv.m=0;tx=`Alle 3 Maps geschafft! Runde ${sv.r+1}: längere Strecken`;kn='Nächste Runde';}else{sv.m=[0,1,2].find(m=>!sv.z[m]);tx=`Neue Map frei: ${WELT[wi()].n}`;kn='Nächste Map';}}
  $('pg').textContent=tx;$('go').textContent=kn;$('ui').className='panel'+(z?' sieg':'');save();$('cz').textContent=fmt(sv.c);Ton.flug(0,0);}
function zielDurch(){F.fin=1;mode='sieg';tm=0;Ton.sieg();pop('Ziel erreicht!','g');shake=.6;}

// ---------- Kollision ----------
function treffer(x,y,z,m){for(let q=W.ci||0;q<W.col.length;q++){const c=W.col[q];if(c.z-z>c.r+20)continue;if(z-c.z>c.r+20)break;if(c.off||y>c.y1+m*.5||y<c.y0-m*.5)continue;if(c.t===0){const dz=z-c.z,dx=x-c.x;if(c.thin){if(Math.abs(dz)<c.thin&&Math.hypot(dx,y-(c.y0+c.y1)/2)<c.r)return c;}else if(dx*dx+dz*dz<(c.r+m*.6)**2)return c;}
   else{const dx=x-c.x,dz=z-c.z,u=dx*c.c-dz*c.s,w=dx*c.s+dz*c.c;if(Math.abs(u)<c.hx+m*.6&&Math.abs(w)<c.hz+m*.6)return c;}}return null;}
function flugSchritt(dt){const P=F.P||(F.P=params()),D=W.D;let ix=steer.x,iy=steer.y;if(keys.ArrowLeft||keys.a)ix=-1;if(keys.ArrowRight||keys.d)ix=1;if(keys.ArrowDown||keys.s)iy=1;if(keys.ArrowUp||keys.w)iy=-1;
  if(F.dead){F.vy-=20*dt;F.y+=F.vy*dt;F.z-=F.v*dt;F.x+=F.lat*.3*dt;planeIn.rotation.x+=dt*3;planeIn.rotation.z+=dt*2.2;const h=hoehe(W.i,F.x,F.z)+.8;if(F.y<h){F.y=h;if(F.vy<-3){staub(F.x,F.y,F.z,6,[.6,.55,.45]);F.vy*=-.35;}else F.vy=0;F.v*=.86;}F.dT=(F.dT||0)+dt;if(Math.random()<.4)rauch.emit({x:F.x,y:F.y,z:F.z,vy:rand(3,6),vx:rand(-1,1),l:rand(.8,1.6),s:1.2,gs:3,r:.12,g:.11,b:.11,a:.55});if(F.dT>1.7){F.dT=0;ende(false);}return;}
  if(F.bahn){F.roll=0;F.vy=0;if(!rollen(F,dt)){F.bahn=0;shake=.4;Ton.ring();staub(F.x,F.y-1,F.z,8,[.8,.72,.6]);}else if(sv.p<1)for(let i=0;i<2;i++)funk.emit({x:F.x+rand(-.5,.5),y:F.y-.7,z:F.z+1,vx:rand(-4,4),vy:rand(1,6),vz:rand(4,14),l:rand(.2,.5),s:rand(.2,.45),r:1,g:.65,b:.2,a:2.2,gr:14});F.max=Math.max(F.max,-F.z);return;}
  while(W.ci<W.col.length&&W.col[W.ci].z-F.z>90)W.ci++;if(F.frei>0){F.frei-=dt;if(!ix)ix=F.lat/((15+F.v*.3)*P.agil);}
  const slowF=clamp((F.v-9)/14,0,1),thW=iy>0?iy*.62*slowF:iy<0?iy*.72:-.07;F.th+=(thW-F.th)*Math.min(1,dt*(iy?3.2:1.7)*P.agil);
  let a=-9.4*Math.sin(F.th)-P.drag*F.v*F.v-.35;if(F.fuel>0&&P.thr){F.fuel-=dt;a+=P.thr*clamp(1.45-F.v/100,.12,1.2);F.thr=1;}else F.thr=0;
  if(F.nT>0){F.nT-=dt;a+=30;for(let i=0;i<2;i++)funk.emit({x:F.x+rand(-.3,.3),y:F.y+rand(-.2,.2),z:F.z+PA.I.L*.5,vz:rand(10,26),vx:rand(-2,2),vy:rand(-2,2),l:rand(.2,.5),s:rand(.8,1.6),r:.3,g:.65,b:1.6,a:1.6});}if(F.boost>0){F.boost-=dt;a+=22;}
  F.v=clamp(F.v+a*dt,5,125);let vy=F.v*Math.sin(F.th)-Math.min(17,P.sink*Math.pow(23/Math.max(8,F.v),1.35));
  for(const t of W.therm){if(Math.abs(t.z-F.z)<t.r&&Math.hypot(t.x-F.x,t.z-F.z)<t.r&&F.y<t.y+80){F.up=1;}}if(F.up>0){vy+=26*F.up;F.up-=dt*1.1;F.v+=5*dt;}
  if(F.y>D.ceil-14)vy-=(F.y-D.ceil+14)*1.6;
  const lt=ix*(15+F.v*.3)*P.agil;F.lat+=(lt-F.lat)*Math.min(1,dt*3.4);const nx=F.x+F.lat*dt;F.x=clamp(nx,-D.lim,D.lim);if(F.x!==nx)F.lat*=.5;
  F.vy=vy;F.y+=vy*dt;F.z-=F.v*Math.cos(F.th)*dt;F.max=Math.max(F.max,-F.z);if(F.max>F.rep){F.rep+=700;F.hp=Math.min(P.hp,F.hp+1);}F.roll+=(-F.lat/(16+F.v*.3)*.85-F.roll)*Math.min(1,dt*6);if(F.inv>0)F.inv-=dt;
  // Sammeln
  const mag=2.6+PA.span*.25;for(const c of W.coins){if(c.z>F.z+6)continue;if(c.z<F.z-6)break;if(c.on&&Math.abs(c.x-F.x)<mag+PA.span*.45&&Math.abs(c.y-F.y)<mag+.6&&Math.abs(c.z-F.z)<2.4){c.on=0;W.dirty=1;F.coins++;F.earn=Math.round(F.coins*PRO_MZ*muenzW());Ton.muenze();zeigeC();for(let i=0;i<7;i++)funk.emit({x:c.x,y:c.y,z:c.z,vx:rand(-6,6),vy:rand(-4,8),vz:-F.v*.7+rand(-5,5),l:rand(.25,.55),s:rand(.25,.6),r:1,g:.72,b:.15,a:2.6});}}
  for(const c of W.rings)if(c.on&&Math.abs(c.z-F.z)<2.2&&Math.hypot(c.x-F.x,c.y-F.y)<8){c.on=0;W.dirty=1;F.boost=.75;Ton.ring();shake=.35;pop('Turbo','b');for(let i=0;i<26;i++){const q=i/26*TAU;funk.emit({x:c.x+Math.cos(q)*7,y:c.y+Math.sin(q)*7,z:c.z,vx:Math.cos(q)*9,vy:Math.sin(q)*9,vz:-F.v*.8,l:.6,s:.9,r:.2,g:.8,b:1.6,a:1.8});}}
  for(const c of W.cans)if(c.on&&Math.abs(c.z-F.z)<2.6&&Math.hypot(c.x-F.x,c.y-F.y)<4+PA.span*.3){c.on=0;W.dirty=1;Ton.kan();F.hp=Math.min(P.hp,F.hp+1);if(P.thr){F.fuel=Math.min(F.fuelM,Math.max(0,F.fuel)+F.fuelM*.3);pop('Voller Tank','g');}else{F.v+=7;pop('Schwung!','g');}}
  if(-F.z>=W.L){zielDurch();return;}
  // Hindernisse
  if(F.inv<=0){const cr=Math.cos(F.roll)*PA.span*.72,srl=Math.sin(F.roll)*PA.span*.72;let c=treffer(F.x,F.y,F.z-1.5,1),flg=0;if(!c){c=treffer(F.x+cr,F.y+srl,F.z,.2);flg=1;}if(!c){c=treffer(F.x-cr,F.y-srl,F.z,.2);flg=-1;}
    if(c&&F.y>c.y1-3&&c.y1<60&&!c.soft&&!c.thin){F.y=Math.max(F.y,c.y1+1.6);F.th=Math.max(F.th,.12);F.up=Math.max(F.up||0,.45);F.v*=.93;F.inv=.35;shake=.4;Ton.rums();staub(F.x,F.y-1,F.z,6,[.7,.66,.6]);c=null;} // Dach nur gestreift: abprallen statt Schaden
    if(c){if(c.soft||flg||F.hp>1){F.hp--;F.inv=1.1;c.off=1;F.v*=c.soft?.85:.76;shake=1;Ton.rums();const s=Math.sign(F.x-c.x)||1;F.lat=s*24;if(!c.soft){F.th=Math.max(F.th,.34);F.up=Math.max(F.up||0,.85);}if(c.soft)staub(F.x,F.y,F.z,14,W.i===3?[.9,.94,1]:[.2,.32,.1]);else knall(F.x,F.y,F.z,26,[1,.7,.25]);if(F.hp<=0){crash(1);return;}pop(F.hp===1?'Rumpf kaputt!':'Treffer!','r');}else{F.hp=0;crash(1);return;}}}
  // Boden
  const gh=hoehe(W.i,F.x,F.z)+1.35;if(F.y<gh){F.y=gh;const steil=vy<-15||(W.i===3&&F.v>20&&hoehe(W.i,F.x,F.z-6)-hoehe(W.i,F.x,F.z)>4.5);const col=W.i===3?[.9,.94,1]:W.i===0?[.5,.4,.27]:[.6,.56,.5];if(steil){crash();return;}F.b++;F.v*=.74;F.th=clamp(-vy*.022,.02,.2);F.up=0;F.y+=.1;shake=Math.max(shake,.45);Ton.rums();staub(F.x,F.y-1,F.z,9,col);if(F.v<10){F.v=0;mode='steht';tm=0;}}}
// ---------- Eingabe ----------
let pid=null,gx=0,gz=0,zx=0,zz=0,zt=0;const strahl=new THREE.Raycaster(),ebene=new THREE.Plane(new V3(0,1,0),-(DECK+1.4)),_g=new V3(),_n=new THREE.Vector2();
// Fingerpunkt auf das Startdeck projizieren: das Flugzeug folgt dem Finger 1:1
function greif(e){_n.set(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2);strahl.setFromCamera(_n,camera);const p=strahl.ray.intersectPlane(ebene,_g);return p?{x:p.x,z:p.z}:{x:gx,z:gz};}
function ziehe(q){let dx=(q.x-gx)*1.25,dz=Math.max(0,(q.z-gz)*1.25);const l=Math.hypot(dx,dz);const ZUG=zugMax();if(l>ZUG){dx*=ZUG/l;dz*=ZUG/l;}zx=clamp(dx,-3.1,3.1);zz=dz;const n=Math.floor(l/1.1);if(n!==zt){zt=n;Ton.zieh(clamp(l/zugMax(),0,1));}}
const loslassen=()=>{if(zugV().k>.12)start();else{mode='menu';$('ui').className='menu';for(const d of punkte)d.visible=false;}zx=zz=0;};
canvas.addEventListener('pointerdown',e=>{Ton.init();if(pid!==null)return;pid=e.pointerId;try{canvas.setPointerCapture(pid);}catch(x){}steer.ax=e.clientX;steer.ay=e.clientY;steer.on=true;if(mode==='menu'){const q=greif(e);gx=q.x;gz=q.z;mode='zieh';$('ui').className='zieh';tm=0;}});
canvas.addEventListener('pointermove',e=>{if(e.pointerId!==pid)return;if(mode==='zieh'){ziehe(greif(e));return;}
  const S=74;let dx=e.clientX-steer.ax,dy=steer.ay-e.clientY;const l=Math.hypot(dx,dy);if(l>S*1.25){const k=(l-S*1.25)/l;steer.ax+=dx*k;steer.ay-=dy*k;dx*=1-k;dy*=1-k;}steer.x=clamp(dx/S,-1,1);steer.y=clamp(-dy/S,-1,1); // umgekehrt wie am Steuerknüppel: runterziehen = hoch
});
const los=e=>{if(e.pointerId!==pid)return;pid=null;steer.on=false;steer.x=steer.y=0;if(mode==='zieh')loslassen();};canvas.addEventListener('pointerup',los);canvas.addEventListener('pointercancel',los);
addEventListener('keydown',e=>{const k=e.key.length===1?e.key.toLowerCase():e.key;keys[k]=1;if(k===' '){e.preventDefault();if(e.repeat)return;Ton.init();if(mode==='menu'){mode='zieh';$('ui').className='zieh';keys.sp=1;}else if(mode==='panel')menue();}});
addEventListener('keyup',e=>{const k=e.key.length===1?e.key.toLowerCase():e.key;keys[k]=0;if(k===' '&&mode==='zieh'&&keys.sp){keys.sp=0;loslassen();}});
// Vollbild von allein: als App über das Manifest, im Browser bei der ersten Berührung (Browser verlangen eine Berührung; Safari auf dem iPhone kann es nur als Home-Bildschirm-App)
const alsApp=navigator.standalone||matchMedia('(display-mode: standalone),(display-mode: fullscreen)').matches;
if(IS_TOUCH&&!alsApp){const voll=()=>{const d=document,e=d.documentElement,f=e.requestFullscreen||e.webkitRequestFullscreen;if(!f||d.fullscreenElement||d.webkitFullscreenElement)return;try{const p=f.call(e,{navigationUI:'hide'});if(p&&p.catch)p.catch(()=>{});}catch(x){}};addEventListener('pointerup',voll,true);}
document.addEventListener('contextmenu',e=>e.preventDefault());document.addEventListener('gesturestart',e=>e.preventDefault());document.addEventListener('visibilitychange',()=>Ton.pause(document.hidden));
UP.forEach((u,i)=>$('u'+i).addEventListener('click',()=>kaufe(i)));$('go').addEventListener('click',()=>menue());$('ml').addEventListener('click',()=>karte(-1));$('mr').addEventListener('click',()=>karte(1));FZ.forEach((f,i)=>$('f'+i).addEventListener('click',()=>waehle(i)));$('zahn').addEventListener('click',()=>{const o=$('menuE').hidden;$('menuE').hidden=!o;$('zahn').setAttribute('aria-expanded',o);});canvas.addEventListener('pointerdown',()=>{$('menuE').hidden=true;});
$('snd').addEventListener('click',()=>{sv.snd=sv.snd?0:1;save();Ton.init();Ton.mute();sndT();});const sndT=()=>{$('snd').textContent='Ton: '+(sv.snd?'An':'Aus');};sndT();
const GN={niedrig:'Niedrig',mittel:'Mittel',hoch:'Hoch',ultra:'Ultra'};$('gfx').addEventListener('click',()=>{const L=GFX.LV;GFX.setLevel(L[(L.indexOf(GFX.level)+1)%L.length],true);gfxT();});const gfxT=()=>{$('gfx').textContent='Grafik: '+GN[GFX.level];};gfxT();

// ---------- Kamera ----------
const cp=new V3(0,30,30),cl=new V3(),cpT=new V3(),clT=new V3();
function kamera(dt,first){const as=camera.aspect<.8?1:.8;let k=5,fov=62;
  if(mode==='menu'||mode==='zieh'){const m=zugV().k;cpT.set(0,DECK+10.6,RUHE+23.5*as);clT.set(0,DECK+1.2,-5.5);k=mode==='zieh'?4:3.4;fov=56+m*5;}
  else if(mode==='steht'||mode==='panel'){const t=tm*.25;cpT.set(F.x+Math.sin(t+.6)*17,F.y+7,F.z+Math.cos(t+.6)*17);clT.set(F.x,F.y-1.5,F.z);k=2.2;const h=hoehe(W.i,cpT.x,cpT.z)+3;if(cpT.y<h)cpT.y=h;for(const q of[1,.6,.25]){const c=treffer(lerp(F.x,cpT.x,q),Math.min(cpT.y,8),lerp(F.z,cpT.z,q),5);if(c)cpT.y=Math.max(cpT.y,Math.min(c.y1+7,F.y+34));}}
  else if(mode==='sieg'){cpT.set(F.x+13,F.y+3,F.z-24);clT.set(F.x,F.y+1,F.z);k=2;}
  else{const d=(17.2+F.v*.045)*as;cpT.set(F.x+F.lat*.03,F.y+4.6-F.th*4.5,F.z+d);clT.set(F.x+F.lat*.05,F.y+1.2+F.th*9,F.z-20);k=F.dead?2.2:9;const h=hoehe(W.i,cpT.x,cpT.z)+2;if(cpT.y<h)cpT.y=h;if(W.i===2)cpT.y=Math.min(cpT.y,117);fov=60+clamp(F.v-25,0,90)*.24+(F.nT>0||F.boost>0?6:0);}
  const q=first?1:1-Math.exp(-k*dt);const qx=first?1:1-Math.exp(-20*dt);if(mode==='flug'&&!F.dead){cp.z=cpT.z+(cp.z-cpT.z)*Math.exp(-14*dt);cp.x+=(cpT.x-cp.x)*qx;cp.y+=(cpT.y-cp.y)*q;cl.x+=(clT.x-cl.x)*qx;cl.y+=(clT.y-cl.y)*q;cl.z=clT.z;}else{cp.lerp(cpT,q);cl.lerp(clT,first?1:1-Math.exp(-k*1.3*dt));}
  camera.position.copy(cp);if(shake>.01){camera.position.x+=rand(-1,1)*shake*.35;camera.position.y+=rand(-1,1)*shake*.35;shake*=Math.exp(-4.5*dt);}camera.up.set(0,1,0);camera.lookAt(cl);if(mode==='flug'&&!F.dead)camera.rotateZ(F.roll*.16);if(mode==='menu'&&camera.aspect<1){}
  if(Math.abs(camera.fov-fov)>.05){camera.fov+=(fov-camera.fov)*(first?1:Math.min(1,dt*4));camera.updateProjectionMatrix();}}
// ---------- Schleife ----------
let lt=performance.now(),acc=0,ui=0;const FIX=1/60;
function frame(now){requestAnimationFrame(frame);if(window.__halt)return;const raw=Math.min(.1,(now-lt)/1000);lt=now;tick(raw);GFX.render(mode==='flug');}
function tick(raw){const t=G.uTime.value=((performance.now()-T0)/1000)+(window.__tt||0);slow+=(1-slow)*Math.min(1,raw*1.4);const dt=raw*slow;tm+=dt;
  if(mode==='menu'){F.y=DECK+rad();F.z+=(1.5-F.z)*Math.min(1,dt*8);F.x*=.9;plane.rotation.set(0,0,0);planeIn.rotation.set(0,0,0);}
  if(mode==='zieh'){if(keys.sp){zz=Math.min(zugMax(),zz+dt*7);if(keys.ArrowLeft||keys.a)zx=Math.max(-3.1,zx-dt*5);if(keys.ArrowRight||keys.d)zx=Math.min(3.1,zx+dt*5);}F.z+=(RUHE+zz-F.z)*Math.min(1,dt*22);F.x+=(zx-F.x)*Math.min(1,dt*22);F.y=DECK+rad();const z=zugV();plane.rotation.set(.05+z.k*.12,-z.sx*.42*.6,0);zielbahn();if(z.k>.95)shake=Math.max(shake,.04);}
  if(mode==='flug'){acc+=dt;while(acc>=FIX&&mode==='flug'){acc-=FIX;flugSchritt(FIX);}}
  if(mode==='sieg'){F.z-=F.v*dt*.8;F.y+=dt*7;F.roll+=dt*4.5;F.th=.15;F.v=Math.max(30,F.v*(1-dt*.3));if(Math.random()<.8){const h=Math.random();funk.emit({x:F.x+rand(-14,14),y:F.y+rand(2,14),z:F.z+rand(-14,6),vy:rand(-2,4),vx:rand(-4,4),l:rand(.6,1.4),s:rand(.4,1),r:h<.4?1.4:.2,g:h>.3?.9:.2,b:h>.6?1.5:.2,a:1.8,gr:7});}if(tm>2.8){F.max=W.L;ende(true);}}
  if(mode==='steht'&&tm>1.1)ende(false);
  if(mode!=='menu'&&mode!=='zieh'){plane.position.set(F.x,F.y,F.z);plane.rotation.set(F.dead?0:F.th*1.05+(F.v<16&&mode==='flug'?-.05:0),F.dead?0:-F.lat*.009,F.dead?0:F.roll);}else plane.position.set(F.x,F.y,F.z);
  evoT=Math.max(0,evoT-raw*2.6);planeIn.scale.setScalar(1+Math.sin(evoT*Math.PI)*.16);
  band(...(mode==='menu'||mode==='zieh'?[F.x,F.y-.3,F.z-PA.I.L*.44+zugV().k*1.2]:[0,DECK+5+Math.sin(tm*26)*3*Math.exp(-tm*3),-1.2+Math.cos(tm*26)*6*Math.exp(-tm*3)]));if(F.z<-260)basis.visible=false;
  const spin=mode==='flug'&&F.thr?1:mode==='sieg'?1:0;if(PA.prop){PA.prop.rotation.z+=dt*(spin?34:mode==='flug'?F.v*.25:1.2);PROPM.uniforms.a.value+=((spin?1:0)-PROPM.uniforms.a.value)*Math.min(1,dt*6);PA.disk.visible=PROPM.uniforms.a.value>.02&&!F.dead;}
  if(mode==='menu'||mode==='zieh')G.uPl.value.y=-999;else G.uPl.value.set(F.x,F.y,F.z);
  schal(t,mode==='flug'?F.v:mode==='zieh'?6:9);
  if(mode==='flug'&&!F.dead&&F.thr&&PA.jets&&Math.random()<.9)for(const j of PA.jets){j.getWorldPosition(_x);funk.emit({x:_x.x,y:_x.y,z:_x.z+1.1,vz:rand(4,10),l:.12,s:rand(.7,1.1),r:1,g:.5,b:.2,a:1.3});}
  if(mode==='flug'&&F.hp===1&&F.P&&F.P.hp>1&&!F.dead&&Math.random()<.4)rauch.emit({x:F.x,y:F.y+.3,z:F.z+1,vy:1,vz:3,l:1,s:.8,gs:3,r:.15,g:.15,b:.15,a:.4});
  trailUpd(dt,(mode==='flug'||mode==='sieg')&&!F.dead?clamp((F.v-24)/40,0,1)*(.35+Math.abs(F.roll)):0);
  for(const d of debris){d.l-=dt;d.v.y-=20*dt;d.m.position.addScaledVector(d.v,dt);d.m.rotation.x+=d.w.x*dt;d.m.rotation.z+=d.w.z*dt;const h=hoehe(W.i,d.m.position.x,d.m.position.z)+.3;if(d.m.position.y<h){d.m.position.y=h;d.v.y*=-.35;d.v.x*=.7;d.v.z*=.7;d.w.multiplyScalar(.6);}}
  rauch.upd(dt);funk.upd(dt);kamera(raw,false);const sz=Math.min(F.z,camera.position.z);streame(camera.position.z);weltFrame(t,camera.position);
  const sd=G.uSD.value;_x.set(F.x*.5,Math.max(0,F.y*.35),F.z-42);_x.x=Math.round(_x.x/2)*2;_x.z=Math.round(_x.z/2)*2;sun.target.position.copy(_x);sun.position.copy(_x).addScaledVector(sd,320);
  GFX.spd+=((mode==='flug'&&!F.dead?clamp((F.v-48)/70,0,.7)+(F.nT>0||F.boost>0?.35:0):0)-GFX.spd)*Math.min(1,raw*5);
  Ton.flug(mode==='flug'&&!F.dead?F.v:0,mode==='flug'&&F.thr&&!F.dead);
  if((ui+=raw)>.05&&(mode==='flug'||mode==='sieg')){ui=0;$('dm').textContent=km(F.max,2);anzeige(F.max);$('tk').style.width=clamp(F.fuel/F.fuelM,0,1)*100+'%';$('tank').style.display=F.P&&F.P.thr?'':'none';}}
// ---------- Start ----------
GFX.apply();menue(true);kamera(.016,true);$('lade').remove();requestAnimationFrame(frame);
if(window.AUFSEITE){$('home').hidden=false;$('home').addEventListener('click',()=>{save();try{window.BB&&BB.cloud&&BB.cloud.flush&&BB.cloud.flush();}catch(e){}location.href='../';});cloudLaden();}
else if(/\.github\.io$|^localhost$|^127\./.test(location.hostname)){if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});if(navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{});}
window.__u={F,W,sv,params,start,kaufe,preis,menue,tick,GFX,steer,ladeWelt,get mode(){return mode;},set mode(m){mode=m;},setPull(p,q){F.z=RUHE+zugMax()*p;F.x=-(q||0)*6;},waehle,karte,ende2:ende,flugSchritt,treffer,keys,cp,cl,ende,kamera,setUI:zeigeUp,noSh(){shake=0;}};
