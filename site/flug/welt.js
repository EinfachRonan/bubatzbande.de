// ================= WELTEN: Gelände, Objekte, Hindernisse, Münzen =================
const TAU=Math.PI*2;
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
const hsh=(x,y)=>{const s=Math.sin(x*127.1+y*311.7)*43758.5453;return s-Math.floor(s);};
const vnoise=(x,y)=>{const ix=Math.floor(x),iy=Math.floor(y),fx=x-ix,fy=y-iy,u=fx*fx*(3-2*fx),v=fy*fy*(3-2*fy),a=hsh(ix,iy),b=hsh(ix+1,iy),c=hsh(ix,iy+1),d=hsh(ix+1,iy+1);return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v;};
const fbm=(x,y)=>vnoise(x,y)*.55+vnoise(x*2.03+5.2,y*2.03+1.3)*.3+vnoise(x*4.1+9.1,y*4.1+3.7)*.15;
const WELT=[
 {n:'Rübenhof',top:0x1f63c4,bot:0xa9d3f2,gnd:0x5f7a3a,sun:0xffdca6,si:2.9,sc:[.8,.6,.36],dir:[-.85,.62,-.62],fog:.00105,cov:.47,stars:0,aur:0,night:0,exp:.74,temp:[1.02,1,.98],sat:1.24,con:1.1,lift:[0,.004,.012],env:1,lim:62,ceil:125,lb:.8},
 {n:'Goldstadt',top:0x3f74bd,bot:0xf2bd92,gnd:0x6b5a4c,sun:0xffc37a,si:3,sc:[.75,.38,.15],dir:[.5,.36,-1],fog:.00125,cov:.42,stars:0,aur:0,night:.35,exp:.74,temp:[1.05,1,.93],sat:1.16,con:1.06,lift:[.012,.004,.02],env:1.7,lim:62,ceil:150,lb:.8},
 {n:'Kinderzimmer',top:0xffe9d2,bot:0xf0cdbd,gnd:0xa8744a,sun:0xffe0b0,si:2.0,sc:[.5,.32,.2],dir:[.9,.75,-.75],fog:.0019,cov:0,stars:0,aur:0,night:.5,exp:.52,temp:[1.02,1,.98],sat:1.14,con:1.12,lift:[.008,0,.012],env:.72,lim:66,ceil:112,lb:0},
 {n:'Nordlichttal',top:0x0a1636,bot:0x35557e,gnd:0x1c2b46,sun:0xb4ccff,si:1.9,sc:[.3,.42,.7],dir:[-.35,.42,-1],fog:.0014,cov:.3,stars:1.3,aur:.9,night:1,exp:.95,temp:[.94,1,1.1],sat:1.1,con:1.1,lift:[0,.006,.02],env:1.25,lim:62,ceil:140,lb:.6}];
function hoehe(w,x,z){const ax=Math.abs(x);if(w===0)return sstep(75,260,ax)*(fbm(x/150+4,z/150)*62-6)+sstep(20,75,ax)*(vnoise(x/40,z/40)-.5)*3;
 if(w===3){const st=sstep(-60,-260,z);return sstep(48,230,ax)*(Math.pow(1-Math.abs(fbm(x/170+2,z/170)*2-1),1.6)*170+fbm(x/40,z/40)*16)+st*sstep(.45,.8,vnoise(x/60+9,z/75))*15*sstep(90,20,ax)+(vnoise(x/14,z/14)-.5)*1.6;}return 0;}

// ---------- Boden ----------
const bodenFS=[`// Hof
 vec2 p=vWP.xz;vec2 q=mat2(.96,.28,-.28,.96)*p;vec2 cs=vec2(74.,96.);vec2 id=floor(q/cs);q.x+=(h21(vec2(id.y,3.))-.5)*50.;id=floor(q/cs);vec2 f=(fract(q/cs)-.5)*cs;vec2 e=cs*.5-abs(f);float ed=min(e.x,e.y);float r=h21(id+7.);float n=fb(p*.05),n2=fb(p*.6);
 float fade=1.-smoothstep(120.,420.,length(vWP-cameraPosition));vec3 c;float st=(r<.5?f.x:f.y);float row=.5+.5*sin(st*3.4);
 if(r<.28)c=mix(vec3(.13,.24,.045),vec3(.24,.36,.08),n);else if(r<.5)c=mix(vec3(.55,.38,.1),vec3(.7,.52,.16),n)*mix(1.,.72+.4*row,fade);else if(r<.68)c=mix(vec3(.17,.09,.045),vec3(.26,.15,.075),n)*mix(1.,.6+.6*row,fade);else if(r<.86)c=mix(vec3(.1,.2,.04),vec3(.18,.32,.06),row*fade+.5*(1.-fade));else c=mix(vec3(.2,.3,.07),vec3(.34,.42,.12),n);
 c=mix(vec3(.1,.17,.035),c,smoothstep(1.2,3.2,ed+n2*1.5));c*=.72+.55*n2;float R0=.95;
 float tr=abs(p.x+sin(p.y*.011)*9.);float tk=1.-smoothstep(3.2,4.6,tr+n2);c=mix(c,mix(vec3(.36,.25,.14),vec3(.5,.37,.22),n2)*(1.-.25*smoothstep(.7,.2,abs(tr-1.5))),tk);
 float rv=mod(-p.y+sin(p.x*.018)*26.+260.,720.)-360.;float wd=abs(rv)+fb(p*.12)*7.;float wa=1.-smoothstep(19.,20.5,wd);c=mix(c,vec3(.42,.36,.24),(1.-smoothstep(21.,27.,wd)));vec3 gE=vec3(0.);float gM=0.;float gB=n2*.5;
 c=mix(c,mix(vec3(.02,.09,.1),vec3(.05,.17,.16),smoothstep(6.,20.,wd)),wa);float gR=mix(R0,.07,wa);gWa=wa;diffuseColor.rgb=c;`,
`// Stadt
 vec2 p=vWP.xz;float P=46.;float sh=step(.5,fract(floor(p.y/(P*6.))*.5))*P*.5;vec2 q=vec2(p.x+sh+P*.5,p.y);vec2 f=fract(q/P)*P;vec2 a=min(f,P-f);float rw=7.;float rd=min(a.x,a.y);float n=fb(p*.4);float fw=length(vWP-cameraPosition)*.004;
 vec3 as=vec3(.085,.085,.095)*(.75+.5*n);vec3 sw=vec3(.42,.39,.35)*(.8+.3*n)*(.85+.15*step(.08,fract(p.x*.5))*step(.08,fract(p.y*.5)));vec3 c=mix(as,sw,smoothstep(rw-fw,rw+fw,rd));c=mix(c,vec3(.25,.23,.21),smoothstep(.5,.2,abs(rd-rw)));
 float ln=(1.-smoothstep(.12,.2+fw,a.x))*step(.5,fract(p.y/6.))*step(rw+4.,a.y)+(1.-smoothstep(.12,.2+fw,a.y))*step(.5,fract(p.x/6.))*step(rw+4.,a.x);c=mix(c,vec3(.8,.75,.6),clamp(ln,0.,1.));float zb=step(rw+.6,a.y)*step(a.y,rw+3.2)*step(a.x,rw-.6)*step(.5,fract(p.x*.55));zb+=step(rw+.6,a.x)*step(a.x,rw+3.2)*step(a.y,rw-.6)*step(.5,fract(p.y*.55));c=mix(c,vec3(.75),clamp(zb,0.,1.)*.85);
 vec3 gE=vec3(0.);float ca=step(rd,rw);float lane=step(2.,a.x)*step(a.x,3.6)*step(rw+3.,a.y);float cid=floor((p.y+uTime*9.*(f.x>P*.5?1.:-1.))/13.);float cf=fract((p.y+uTime*9.*(f.x>P*.5?1.:-1.))/13.);float car=lane*step(.35,cf)*step(cf,.68)*step(.45,h21(vec2(cid,floor(q.x/P)+f.x*0.)));
 c=mix(c,mix(vec3(.7,.08,.05),mix(vec3(.75,.55,.08),vec3(.7,.72,.75),step(.5,h21(vec2(cid,4.)))),step(.35,h21(vec2(cid,9.))))*(.5+.5*step(.12,abs(cf-.52))),car);float gM=0.;float gR=mix(mix(.62,.85,step(rw,rd)),.25,car);float gB=n*.15;diffuseColor.rgb=c;`,
`// Kinderzimmer
 vec2 p=vWP.xz;float pw=9.;float ix=floor(p.x/pw);float z=p.y+h21(vec2(ix,2.))*80.;float iz=floor(z/80.);float r=h21(vec2(ix,iz));float gr=fb(vec2(p.x*1.2+r*30.,z*.05))+.35*vn(vec2(p.x*7.,z*.12+r*9.));vec3 c=mix(vec3(.36,.17,.07),vec3(.6,.34,.15),gr*.75+r*.25);float fx=min(fract(p.x/pw),1.-fract(p.x/pw))*pw,fz=min(fract(z/80.),1.-fract(z/80.))*80.;float gp=smoothstep(.05,.22,min(fx,fz));c*=.35+.65*gp;float gR=mix(.6,.3+.2*gr,gp);
 vec3 gE=vec3(0.);float gM=0.;float gB=gr*.15;float cz=floor(p.y/420.);vec2 rc=vec2((h21(vec2(cz,5.))-.5)*50.,(cz+.5)*420.);vec2 d=p-rc;float rr=length(d*vec2(1.,.55));float an=vn(p*1.6)*.5+vn(p*4.)*.5;
 if(rr<62.){float k=mod(floor(rr/7.),4.);vec3 rg=k<.5?vec3(.75,.16,.1):k<1.5?vec3(.86,.78,.6):k<2.5?vec3(.1,.3,.62):vec3(.86,.55,.1);rg=mix(rg,vec3(.86,.78,.6),step(59.,rr));c=rg*(.62+.6*an);gR=1.;gB=an*.9;}else c*=mix(.55,1.,smoothstep(62.,66.,rr));diffuseColor.rgb=c;`,
`// Alpen
 vec2 p=vWP.xz;float n=fb(p*.07),n2=fb(p*.9);float sl=normalize(vNW).y;float k=smoothstep(.62,.8,sl+(n-.5)*.35);vec3 rk=mix(vec3(.07,.08,.1),vec3(.17,.18,.21),n2);vec3 c=mix(rk,vec3(.78,.85,.95)*(.86+.16*n2),k);vec3 gE=vec3(0.);float gM=0.;float gR=mix(.9,.55,k);float gB=mix(n2*1.6,n2*.28,k);
 float sp=step(.992,h21(floor(p*5.)))*k*(1.-smoothstep(20.,90.,length(vWP-cameraPosition)));gE+=vec3(.5,.7,1.)*sp*pow(max(0.,sin(uTime*1.5+h21(floor(p*5.)+3.)*40.)),8.)*1.2;
 float rv=abs(p.x+sin(p.y*.009)*26.+sin(p.y*.023)*8.)+fb(p*.14)*6.;float ic=(1.-smoothstep(9.,11.,rv))*step(vWP.y,3.5)*step(60.,-p.y);c=mix(c,mix(vec3(.05,.14,.22),vec3(.3,.45,.55),pow(n,2.)),ic);gR=mix(gR,.08,ic);gB*=1.-ic;diffuseColor.rgb=c;`];
const bodenM=bodenFS.map((fs,i)=>std({color:0xffffff},{key:'b'+i,fest:1,vh:'varying vec3 vNW;',fh:'varying vec3 vNW;float gWa=0.;'+NOISE,vs:'vNW=normal;',fc:fs,fn:`#include <normal_fragment_maps>
 {vec3 dx=dFdx(vWP),dy=dFdy(vWP);float hx=dFdx(gB),hy=dFdy(gB);float fdd=1.-smoothstep(15.,110.,length(vWP-cameraPosition));vec3 nw=normalize(vNW);vec3 ga=cross(dy,nw),gc=cross(nw,dx);float dt=dot(dx,ga);vec3 g=sign(dt)*(hx*ga+hy*gc);nw=normalize(abs(dt)*nw-g*fdd*.9);
 if(gWa>.5){float w1=vn(vWP.xz*.35+uTime*.5)+vn(vWP.zx*.9-uTime*.7)*.5;float w2=vn(vWP.zx*.35-uTime*.4)+vn(vWP.xz*.9+uTime*.6)*.5;nw=normalize(vec3((w1-.75)*.16,1.,(w2-.75)*.16));}normal=normalize((viewMatrix*vec4(nw,0.)).xyz);}`}));
bodenM.forEach(m=>m.extensions={derivatives:true});
const XS=[-900,-640,-470,-360,-285,-225,-180,-145,-118,-96,-78,-64,-52,-42,-32,-24,-16,-8,0,8,16,24,32,42,52,64,78,96,118,145,180,225,285,360,470,640,900],SL=80,SR=10;
const strips=[];const bodenG=new THREE.Group();scene.add(bodenG);
{const I=[];for(let r=0;r<SR;r++)for(let c=0;c<XS.length-1;c++){const a=r*XS.length+c,b=a+XS.length;I.push(a,a+1,b,a+1,b+1,b);}
 for(let i=0;i<16;i++){const g=new THREE.BufferGeometry(),n=(SR+1)*XS.length;g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3));g.setAttribute('normal',new THREE.BufferAttribute(new Float32Array(n*3),3));g.setIndex(I);const m=new THREE.Mesh(g,bodenM[0]);m.receiveShadow=true;m.frustumCulled=false;m.userData.k=1e9;bodenG.add(m);strips.push(m);}}
function fillStrip(m,k,w){m.userData.k=k;const p=m.geometry.attributes.position.array,n=m.geometry.attributes.normal.array;let o=0;const v=new V3();for(let r=0;r<=SR;r++){const z=-k*SL-(r/SR)*SL;for(const x of XS){const h=hoehe(w,x,z),e=2.5;p[o]=x;p[o+1]=h;p[o+2]=z;
  if(w===1||w===2)v.set(0,1,0);else v.set(h-hoehe(w,x+e,z),e,h-hoehe(w,x,z+e)).normalize();n[o]=v.x;n[o+1]=v.y;n[o+2]=v.z;o+=3;}}m.geometry.attributes.position.needsUpdate=m.geometry.attributes.normal.needsUpdate=true;}

// ---------- Hochhäuser (Fenster im Shader) ----------
const hausM=std({color:0xffffff},{key:'haus',vh:'varying vec3 vLP;varying vec3 vLN;varying vec3 vSc;varying float vSd;',fh:'varying vec3 vLP;varying vec3 vLN;varying vec3 vSc;varying float vSd;'+NOISE,
 vs:'vSc=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));vLP=position*vSc;vLN=normal;vSd=fract(instanceMatrix[3].x*.137+instanceMatrix[3].z*.071);',
 fc:`vec3 bc=vec3(.6);
#ifdef USE_INSTANCING_COLOR
 bc=vColor;
#endif
 vec3 gE=vec3(0.);float gM=0.,gR=.8;vec3 c=bc;float hh=vLP.y+vSc.y*.5;
 if(abs(vLN.y)>.5){float n=vn(vWP.xz*.6);c=vec3(.32,.3,.28)*(.7+.5*n);vec2 ee=vSc.xz*.5-abs(vLP.xz);c=mix(bc*.9,c,smoothstep(.5,.7,min(ee.x,ee.y)));}
 else{float u=(abs(vLN.x)>.5?vLP.z:vLP.x),us=(abs(vLN.x)>.5?vSc.z:vSc.x);bool glas=vSd>.45;float cw=glas?us/floor(us/2.2):us/floor(us/3.1),fh=glas?3.4:3.7;vec2 g=vec2(u/cw+.5*floor(us/cw+.5),hh/fh);vec2 id=floor(g),f=fract(g);vec2 fw=fwidth(g)+.001;
  float mx=glas?.05:.2,my=glas?.09:.24;float w=smoothstep(mx-fw.x,mx+fw.x,f.x)*smoothstep(1.-mx+fw.x,1.-mx-fw.x,f.x)*smoothstep(my-fw.y,my+fw.y,f.y)*smoothstep(1.-my*.7+fw.y,1.-my*.7-fw.y,f.y);float av=(1.-2.*mx)*(1.-1.7*my);w=mix(w,av,smoothstep(.35,.9,max(fw.x,fw.y)));
  if(hh<4.6)w*=.6;float band=glas?step(.93,fract(id.y/9.+.01)):step(vSc.y-1.6,hh);w*=1.-band;float hr=h21(mod(id,61.)+floor(vSd*37.)*1.37+.5);vec3 gl=glas?mix(vec3(.24,.42,.55),vec3(.45,.55,.58),vSd):vec3(.22,.3,.36);gl*=.75+.4*hr;
  c=mix(bc*(.82+.2*vn(vec2(u,hh)*.5))*(glas?.7:1.),gl,w);gM=w*.85;gR=mix(glas?.4:.85,.07+.06*hr,w);gE=vec3(1.,.62,.28)*step(.88,hr)*w*uNight*2.;
  c*=.55+.45*smoothstep(0.,14.,hh);}diffuseColor.rgb=c;`});
hausM.extensions={derivatives:true};
// ---------- Zimmerwände ----------
const wandM=std({color:0xffffff,side:THREE.DoubleSide},{key:'wand',fest:1,fh:NOISE,fc:`vec3 gE=vec3(0.);float gM=0.,gR=.85;vec3 c;float y=vWP.y,z=vWP.z;
 if(y>116.){c=vec3(.93,.84,.78);}else{vec2 g=vec2(z/16.+.5*mod(floor(y/16.),2.),y/16.);vec2 f=fract(g)-.5;float a=atan(f.y,f.x);float st=smoothstep(.02,.0,length(f)-.13*(1.+.45*cos(a*5.+1.57+h21(floor(g))*6.)));c=mix(vec3(.36,.56,.74),vec3(.95,.86,.55),st);c*=.95+.08*sin(z*.8);
  c=mix(vec3(.86,.82,.74),c,step(31.,y));c*=mix(1.,.82+.18*step(.05,fract(z/6.)),step(y,31.));c=mix(c,vec3(.95,.92,.86),smoothstep(1.4,1.2,abs(y-31.)));c=mix(c,vec3(.95,.92,.86),step(y,6.));
  float wz=mod(z,170.)-85.;if(vWP.x>0.){vec2 w=vec2(abs(wz),abs(y-66.));float fr=step(w.x,33.)*step(w.y,27.),gl=step(w.x,30.)*step(w.y,24.)*step(1.1,w.x)*step(1.1,abs(y-66.));c=mix(c,vec3(.96,.94,.9),fr);if(gl>.5){vec2 q=vec2(z,y)*.03;float cl=smoothstep(.45,.75,fb(q*1.4+uTime*.01));c=vec3(0.);gE=mix(vec3(.45,.95,1.9),vec3(2.4,2.3,2.2),cl)*1.1;}}
  else{vec2 w=vec2(abs(wz),abs(y-66.));float fr=step(w.x,24.)*step(w.y,18.);if(fr>.5){float ii=step(w.x,21.)*step(w.y,15.);float id=h21(vec2(floor(z/170.),2.));vec2 q=vec2(wz,y-66.);vec3 pc=mix(vec3(.95,.6,.2),vec3(.25,.65,.55),id);float s=smoothstep(.4,-.4,length(q-vec2(6.,5.))-4.5);pc=mix(pc,vec3(1.,.9,.5),s);pc=mix(pc,vec3(.2,.4,.6),step(q.y,-4.+sin(q.x*.3)*3.));pc=mix(pc,vec3(.1,.25,.4),step(q.y,-9.+sin(q.x*.2+2.)*2.));c=mix(vec3(.45,.25,.12),pc,ii);}}}
 diffuseColor.rgb=c;`});
const zimmer=new THREE.Group();{const w=new THREE.PlaneGeometry(1600,120,1,1);const l=new THREE.Mesh(w,wandM);l.rotation.y=Math.PI/2;l.position.set(-92,60,0);const r=new THREE.Mesh(w,wandM);r.rotation.y=-Math.PI/2;r.position.set(92,60,0);const d=new THREE.Mesh(new THREE.PlaneGeometry(184,1600),wandM);d.rotation.x=Math.PI/2;d.position.y=120;[l,r,d].forEach(m=>{m.receiveShadow=true;m.frustumCulled=false;zimmer.add(m);});scene.add(zimmer);}
// Lichtstrahlen aus den Fenstern
const strahlM=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:{t:G.uTime},vertexShader:'varying vec2 vU;varying float vD;void main(){vU=uv;vec4 m=modelViewMatrix*vec4(position,1.);vD=-m.z;gl_Position=projectionMatrix*m;}',fragmentShader:'uniform float t;varying vec2 vU;varying float vD;void main(){float a=smoothstep(0.,.18,vU.x)*smoothstep(1.,.82,vU.x)*smoothstep(1.,.1,vU.y)*(.75+.25*sin(vU.x*23.+t*.2));gl_FragColor=vec4(vec3(1.,.8,.55)*a*.075*smoothstep(8.,60.,vD),1.);}'});
const strahlG=new THREE.Group();for(let i=0;i<5;i++)for(let j=0;j<3;j++){const g=new THREE.BufferGeometry();const x0=91,y0=[84,68,52][j],zz=26;g.setAttribute('position',new THREE.Float32BufferAttribute([x0,y0,-zz,x0,y0,zz,x0-130,y0-108,-zz+108,x0-130,y0-108,zz+108],3));g.setAttribute('uv',new THREE.Float32BufferAttribute([0,0,1,0,0,1,1,1],2));g.setIndex([0,1,2,1,3,2]);const m=new THREE.Mesh(g,strahlM);m.userData.i=i;m.frustumCulled=false;m.renderOrder=4;strahlG.add(m);}
scene.add(strahlG);

// ---------- Ringe & Aufwinde ----------
const ub=new THREE.BoxGeometry(1,1,1),ringFG=new THREE.CircleGeometry(7,40);
const ringGeo=new THREE.TorusGeometry(7,.42,12,48);
const ringM=new THREE.ShaderMaterial({uniforms:{t:G.uTime},vertexShader:'varying vec3 vN,vV;varying vec2 vU;void main(){vU=uv;vec4 m=viewMatrix*modelMatrix*instanceMatrix*vec4(position,1.);vN=normalize(normalMatrix*mat3(instanceMatrix)*normal);vV=normalize(-m.xyz);gl_Position=projectionMatrix*m;}',fragmentShader:'uniform float t;varying vec3 vN,vV;varying vec2 vU;void main(){float f=pow(1.-max(dot(vN,vV),0.),1.5);float s=.5+.5*sin(vU.x*37.7-t*9.);vec3 c=mix(vec3(.05,.75,1.6),vec3(1.2,2.4,3.2),s*.6+f*.6);gl_FragColor=vec4(c,1.);\n#include <tonemapping_fragment>\n#include <encodings_fragment>\n}'});
const ringF=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,uniforms:{t:G.uTime},vertexShader:'varying vec2 vP;void main(){vP=position.xy;gl_Position=projectionMatrix*viewMatrix*modelMatrix*instanceMatrix*vec4(position,1.);}',fragmentShader:'uniform float t;varying vec2 vP;void main(){float r=length(vP)/7.;float a=smoothstep(.2,1.,r)*.35*(.6+.4*sin(r*16.-t*7.));gl_FragColor=vec4(vec3(.15,.6,1.)*a,1.);}'});
const thermM=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,uniforms:{t:G.uTime},vertexShader:'varying vec2 vU;void main(){vU=uv;vec3 p=position;gl_Position=projectionMatrix*viewMatrix*modelMatrix*instanceMatrix*vec4(p,1.);}',
 fragmentShader:'uniform float t;varying vec2 vU;float h(float x){return fract(sin(x*127.1)*43758.5);}void main(){float c=floor(vU.x*26.);float y=fract(vU.y*1.2-t*(.35+.5*h(c))+h(c+3.));float s=smoothstep(0.,.5,y)*smoothstep(1.,.92,y)*smoothstep(.5,.1,abs(fract(vU.x*26.)-.5))*step(.35,h(c+7.));float f=smoothstep(0.,.1,vU.y)*smoothstep(1.,.55,vU.y);gl_FragColor=vec4(vec3(.7,.95,1.)*(s*.55+.05)*f,1.);}'});
const thermGeo=new THREE.CylinderGeometry(11,8,1,40,1,true);thermGeo.translate(0,.5,0);

// ---------- Welt bauen ----------
const W={i:-1,g:new THREE.Group(),inst:[],col:[],dyn:[],coins:[],rings:[],therm:[],cans:[]};scene.add(W.g);
const zielM=new THREE.Mesh(geo('ziel'),MAT.obj);zielM.scale.setScalar(2.1);zielM.castShadow=true;scene.add(zielM);
const bestM=new THREE.Group();{const p=new THREE.Mesh(new THREE.CylinderGeometry(.18,.18,1,8),std({color:LC(0xffffff),roughness:.4},{key:'p'}));p.scale.y=22;p.position.y=11;const f=new THREE.Mesh(new THREE.PlaneGeometry(7,4,10,1),std({color:LC(0xf2b52c),side:THREE.DoubleSide,roughness:.6,emissive:LC(0xf2b52c),emissiveIntensity:.35},{key:'fl',vs:'transformed.z+=sin(position.x*1.1-uTime*6.)*.4*(position.x+3.5)/7.;'}));f.position.set(3.6,19.6,0);bestM.add(p,f);scene.add(bestM);}
function ladeWelt(i,L,seed){
  const r=rng(seed*7919+13),D=WELT[i],rr=(a,b)=>a+(b-a)*r(),pick=a=>a[r()*a.length|0];
  W.g.traverse(o=>{if(o.isInstancedMesh)o.dispose();});W.g.clear();W.i=i;W.L=L;W.D=D;W.inst=[];W.dyn=[];W.t0=1e9;const col=[],B={};
  const put=(n,x,z,s,ry,o)=>{o=o||{};const y=o.y!==undefined?o.y:hoehe(i,x,z)+(o.dy||0);(B[n]=B[n]||[]).push({x,y,z,ry:ry||0,s:s||1,sy:o.sy||1,sv:o.sv,c:o.c,rx:o.rx||0,rz:o.rz||0});return y;};
  const cy=(x,z,rad,y0,y1,soft)=>col.push({t:0,x,z,r:rad,y0,y1,soft}),bx=(x,z,hx,hz,y0,y1,ry)=>col.push({t:1,x,z,hx,hz,y0,y1,c:Math.cos(ry||0),s:Math.sin(ry||0),r:Math.hypot(hx,hz)});
  const far=L+900,free=(x,z,m)=>{for(const c of col)if(Math.abs(c.z-z)<c.r+m&&Math.abs(c.x-x)<c.r+m)return false;return true;};
  const river=(x,z)=>{const v=((-z+Math.sin(x*.018)*26+260)%720+720)%720-360;return Math.abs(v)<30;};
  if(i===0){
    for(let z=-130;z>-far;z-=rr(150,230)){ // Höfe
      const sx=r()<.5?-1:1,x=sx*rr(18,46),ry=rr(-.3,.3)+(r()<.5?Math.PI/2:0);if(river(x,z)||z<-L+60&&z>-L-60)continue;put('scheune',x,z,1.15,ry);bx(x,z,6.6,9.9,0,13,ry);const x2=x+sx*rr(15,20),z2=z+rr(-8,8);put('silo',x2,z2,1.1,rr(0,6));cy(x2,z2,2.8,0,17);
      const hz=z-rr(24,34);if(!river(-sx*20,hz)){const hx=x-sx*rr(-4,20);put('haus1',hx,hz,1.1,rr(0,6));cy(hx,hz,5.4,0,10);}for(let k=0;k<5;k++){const bx_=x+rr(-26,26),bz=z+rr(-28,28);if(free(bx_,bz,2)&&!river(bx_,bz))put('ballen',bx_,bz,rr(.9,1.1),rr(0,6));}}
    for(let z=-260;z>-far;z-=rr(170,320)){const x=(r()<.5?-1:1)*rr(6,40);if(river(x,z)||!free(x,z,10))continue;const s=rr(1.7,2.2);put('muehle',x,z,s,0);cy(x,z,2.6*s,0,16*s);W.dyn.push({n:'fluegelrad',x,y:13.2*s,z:z+3.6*s,s,rad:1,sp:rr(.5,.9)});col.push({t:0,x,z:z+3.6*s,r:6.6*s,y0:13.2*s-6.6*s,y1:13.2*s+6.6*s,thin:1.2});}
    for(let z=-60;z>-far;z-=5.5){for(let k=0;k<2;k++){const near=r()<.24,x=(r()<.5?-1:1)*(near?rr(9,62):rr(66,330)),zz=z+rr(-3,3);if(river(x,zz)||!free(x,zz,4))continue;const n=pick(['baum1','baum1','baum2','baum2','baum3']),s=rr(.85,1.45);put(n,x,zz,s,rr(0,6),{sy:rr(.9,1.15),dy:-.4});if(near)cy(x,zz,(n==='baum2'?2.4:3.2)*s,0,(n==='baum2'?15:11.5)*s,1);}}
    for(let z=-320;z>-far;z-=rr(120,240)){const x=rr(-52,52),y=rr(24,62),s=rr(1.2,1.6);if(!free(x,z,8))continue;W.dyn.push({n:pick(['ballon1','ballon2']),x,y,z,s,bob:rr(0,6)});col.push({t:0,x,z,r:4.2*s,y0:y-.5,y1:y+12.6*s});}
  }
  if(i===1){const P=46,F=[0xb8a68e,0xd8cbb4,0x9a6a50,0x8a94a0,0xc9b7a4,0x6f7d8c,0xe2d8c6,0xa87f5e];
    for(let bz=-1;bz>-far/P;bz--){const zc=(bz+.5)*P,sh=((Math.floor(zc/(P*6))%2)+2)%2*P*.5;for(let k=-7;k<=7;k++){const xc=k*P-sh;if(Math.abs(xc)>320)continue;const ax=Math.abs(xc);if(Math.abs(zc+L)<40&&ax<60)continue;if(zc>-90&&ax<50)continue;const sg=((Math.floor(-zc/P)%6)+6)%6;if((sg===5||sg===0)&&ax<62){for(let q=0;q<5;q++)put(pick(['baum1','baum3','baum2']),xc+rr(-13,13),zc+rr(-13,13),rr(.55,.85),rr(0,6));continue;}
      let h=ax<75?(r()<(ax<40?.1:.3)?rr(62,130):rr(9,22)):rr(40,190);if(ax<12)h=r()<.08?rr(60,110):rr(9,22);if(zc>-560)h=Math.min(h,ax<60?22:80);const c=new THREE.Color(pick(F)).convertSRGBToLinear();const w=rr(23,31),d=rr(23,31);
      const seg=h>60&&r()<.7?3:1;let y=0,ww=w,dd=d;for(let q=0;q<seg;q++){const hh=seg===1?h:h*[.5,.32,.18][q];(B.haus=B.haus||[]).push({x:xc,y:y+hh/2,z:zc,ry:0,s:1,sv:[ww,hh,dd],c});if(ax<82)bx(xc,zc,ww/2,dd/2,y,y+hh);y+=hh;ww*=.76;dd*=.76;}
      if(h>90&&r()<.6)put('mast',xc,zc,.9,0,{y});else if(h<50){const q=r();if(q<(ax<62?.14:.35)){const tx=xc+rr(-6,6),tz=zc+rr(-6,6);put('wasserturm',tx,tz,.9,rr(0,6),{y});if(ax<82)cy(tx,tz,3,y,y+12);}else for(let a=0;a<3;a++)put('klima',xc+rr(-8,8),zc+rr(-8,8),rr(.8,1.3),(r()*4|0)*Math.PI/2,{y});}}}
    for(let z=-420;z>-far;z-=rr(230,420)){const s=(r()<.5?-1:1),x=s*rr(30,55);if(!free(x,z,3)||Math.abs(z+L)<60)continue;put('kran',x,z,1.25,s>0?Math.PI+rr(-.4,.4):rr(-.4,.4));cy(x,z,1.8,0,84);}
    for(let z=-60;z>-far;z-=23){for(const s of[-1,1]){const x=s*(38+rr(-1,1));}}
  }
  if(i===2){
    for(let z=-150;z>-far;z-=rr(48,84)){const x=rr(-66,66);if(!free(x,z,13)||Math.abs(z+L)<50)continue;const q=r();
      if(q<.4){const s=rr(1.3,1.9),ry=rr(0,6);const n=1+(r()*(z<-400?4:3)|0);for(let k=0;k<n;k++)put(pick(['klotzA','klotzB','klotzZ','klotzU']),x+rr(-1,1),z+rr(-1,1),s,ry+rr(-.4,.4),{y:k*10*s});cy(x,z,6*s,0,n*10*s);}
      else if(q<.6){const s=rr(1.5,2.5);for(let k=0;k<3;k++){const xx=x+k*7*s*.6-6,zz=z+rr(-5,5);put('stift'+(1+k),xx,zz,s,rr(0,6),{sy:rr(.8,1.05)});cy(xx,zz,2.2*s,0,40*s);}}
      else if(q<.78){const s=rr(1.4,1.9);put('buecher',x,z,s,rr(-.5,.5));cy(x,z,10*s,0,16.5*s);}else if(q<.9){const s=rr(1.4,2.3);put('ball',x,z,s,rr(0,6),{rz:rr(0,2)});cy(x,z,6.4*s,0,14*s);}else{const s=rr(1.8,2.6);put('rakete',x,z,s,rr(0,6));cy(x,z,5*s,0,27*s);}}
    for(let z=-300;z>-far;z-=rr(80,150)){const x=rr(-55,55),y=rr(45,85),s=rr(1.1,1.7);if(!free(x,z,8))continue;const n=pick(['planet1','planet2','planet3']);W.dyn.push({n,x,y,z,s,swing:rr(0,6)});col.push({t:0,x,z,r:(n==='planet2'?8.5:6.4)*s,y0:y-6*s,y1:y+6*s});}
  }
  if(i===3){
    for(let z=-60;z>-far;z-=5)for(let k=0;k<2;k++){const near=r()<.13,x=(r()<.5?-1:1)*(near?rr(12,64):rr(60,300)),zz=z+rr(-2,2),y=hoehe(3,x,zz);if(y>95||!free(x,zz,3))continue;const s=rr(1,1.9);put('tanneS',x,zz,s,rr(0,6),{dy:-.6,sy:rr(.95,1.2)});if(near)cy(x,zz,2.3*s,y,y+12*s,1);}
    for(let z=-140;z>-far;z-=rr(70,130)){const x=(r()<.5?-1:1)*rr(16,52);if(!free(x,z,7)||Math.abs(z+L)<40)continue;const ry=rr(0,6),y=put('huette',x,z,1.2,ry,{dy:-.5});cy(x,z,6,y,y+10);}
    for(let z=-300;z>-far;z-=rr(80,160)){const x=rr(-50,50),s=rr(8,15);if(!free(x,z,s))continue;const y=hoehe(3,x,z),t=rr(1.5,2.7);put('felsS',x,z,s,rr(0,6),{sy:t,y:y+s*.2});cy(x,z,s*.72,y,y+s*t*.85);}
    for(let z=-450;z>-far;z-=rr(260,420)){const x=(r()<.5?-1:1)*rr(8,40);if(!free(x,z,3))continue;const y=put('mast',x,z,2.4,0);cy(x,z,2.4,y,y+60);}
  }
  if(i!==2){for(let z=-100;z>-far-600;z-=rr(26,60)){const x=(r()<.5?-1:1)*rr(80,520),y=rr(i===1?120:62,190);put(pick(['wolke1','wolke2']),x,z,rr(1.3,3.4),rr(-.5,.5),{y,sy:rr(.8,1.1)});}}
  col.sort((a,b)=>b.z-a.z);W.col=col;
  const hit=(x,y,z,m)=>{for(const c of col){if(Math.abs(c.z-z)>c.r+m)continue;if(y>c.y1+m||y<c.y0-m)continue;if(Math.hypot(c.x-x,c.z-z)<c.r+m)return true;}return y<hoehe(i,x,z)+4;};
  // freie Bahn voraus? (nichts Hohes auf den nächsten Metern)
  const klar=(x,z,len,top)=>{for(const c of col)if(!c.soft&&c.y1>top&&c.z<z+5&&c.z>z-len&&Math.abs(c.x-x)<(c.hx||c.r)+6)return false;return true;};
  // Münzspuren
  W.coins=[];W.rings=[];W.therm=[];W.cans=[];
  for(let z=-45;z>-L+30;){const n=6+(r()*6|0);const lo=z>-260;let x=lo?rr(-10,10):rr(-46,46),y=lo?lerp(20,9,clamp(-z/260,0,1))+rr(-2,8):rr(9,54),dx=rr(-1.4,1.4),am=rr(-7,9);const T=[];for(let k=0;k<n;k++){const zz=z-k*6.5,xx=clamp(x+dx*k,-56,56),yy=y+Math.sin(k/(n-1)*Math.PI)*am;if(!hit(xx,yy,zz,2.2))T.push({x:xx,y:yy,z:zz,on:1});}if(T.length>n*.6)W.coins.push(...T);z-=lo?rr(26,44):rr(30,62);}
  for(let z=-230;z>-L+80;z-=rr(240,430)){for(let q=0;q<8;q++){const x=rr(-40,40),y=rr(14,48);if(!hit(x,y,z,8)&&!hit(x,y,z-22,5)&&(q>5||klar(x,z,130,y-4))){W.rings.push({x,y,z,on:1});break;}}}
  for(let z=-330;z>-L+100;z-=rr(420,760)){for(let q=0;q<8;q++){const x=rr(-38,38);if(free(x,z,10)&&klar(x,z,170,45)){W.therm.push({x,z,y:hoehe(i,x,z),r:10});break;}}}
  for(let z=-520;z>-L+60;z-=rr(620,980)){for(let q=0;q<8;q++){const x=rr(-42,42),y=rr(12,44);if(!hit(x,y,z,3)){W.cans.push({x,y,z,on:1});break;}}}
  // Instancing-Fenster anlegen
  const add=(n,arr,g,m,sh)=>{arr.sort((a,b)=>b.z-a.z);let cap=1,lo=0;for(let k=0;k<arr.length;k++){while(arr[lo].z-arr[k].z>VIEW+240)lo++;cap=Math.max(cap,k-lo+1);}const im=new THREE.InstancedMesh(g,m,cap);im.frustumCulled=false;im.castShadow=sh;im.receiveShadow=sh;im.count=0;if(arr[0]&&arr[0].c)im.setColorAt(0,arr[0].c);W.g.add(im);W.inst.push({im,arr,n});return im;};
  for(const n in B)if(n==='haus')add(n,B[n],ub,hausM,true);else add(n,B[n],geo(n),/^baum|^tanne/.test(n)?MAT.baum:/^wolke/.test(n)?MAT.wolke:MAT.obj,!/^wolke|klima/.test(n));
  W.dyn.forEach(d=>{const m=new THREE.Mesh(geo(d.n),MAT.obj);m.scale.setScalar(d.s);m.position.set(d.x,d.y,d.z);m.castShadow=m.receiveShadow=true;W.g.add(m);d.m=m;});
  const mc=(g,m,arr,cap)=>{const im=new THREE.InstancedMesh(g,m,Math.max(1,Math.min(cap,arr.length)));im.frustumCulled=false;im.count=0;W.g.add(im);return im;};
  W.cIM=mc(geo('muenze'),MAT.muenze,W.coins,170);W.cIM.castShadow=true;W.kIM=mc(geo('kanister'),MAT.muenze2||(MAT.muenze2=vc({key:'kan',vs:MAT.spinV,em:'totalEmissiveRadiance+=diffuseColor.rgb*.35;'})),W.cans,8);W.rIM=mc(ringGeo,ringM,W.rings,12);W.rIF=mc(ringFG,ringF,W.rings,12);W.rIF.renderOrder=5;W.tIM=mc(thermGeo,thermM,W.therm,6);W.tIM.renderOrder=5;
  // Licht & Stimmung
  const d=G.uSD.value.set(...D.dir).normalize();skyU.top.value.copy(LC(D.top));skyU.bot.value.copy(LC(D.bot));skyU.gnd.value.copy(LC(D.gnd));skyU.sc.value.setRGB(...D.sc);G.uSC.value.setRGB(...D.sc);skyU.cov.value=D.cov;skyU.stars.value=D.stars;skyU.aur.value=D.aur;skyU.sunK.value=i===2?0:i===3?.35:1;G.uNight.value=D.night;
  scene.fog.color.copy(LC(D.bot));scene.fog.density=D.fog;sun.color.copy(LC(D.sun));sun.intensity=D.si;const U=GFX.U;U.uExp.value=D.exp;R.toneMappingExposure=D.exp;U.uTemp.value.set(...D.temp);U.uSat.value=D.sat;U.uCon.value=D.con;U.uLift.value.set(...D.lift);GFX.sunVis=D.lb;
  zimmer.visible=strahlG.visible=i===2;mkEnv();for(const k in MAT)if(MAT[k].isMaterial)MAT[k].envMapIntensity=D.env;hausM.envMapIntensity=i===1?1.6:1.15;bodenM.forEach(m=>m.envMapIntensity=D.env);wandM.envMapIntensity=.55;
  strips.forEach(m=>{m.material=bodenM[i];m.userData.k=1e9;});zielM.position.set(0,hoehe(i,0,-L)-1,-L);zielM.scale.setScalar(i===1?1.35:2.1);streame(0,true);}
MAT.spinV='#ifdef USE_INSTANCING\nfloat sb=uTime*1.8;float cc=cos(sb),cs=sin(sb);transformed.xz=mat2(cc,-cs,cs,cc)*transformed.xz;\n#endif';
const VIEW=1000,_o=new THREE.Object3D();
function streame(z,force){const st=Math.floor(-z/40);if(force||st!==W.st){W.st=st;const za=z+70,zb=z-VIEW;
    for(const I of W.inst){let n=0;const big=I.n[0]==='w'&&I.n[1]==='o'?500:0;for(const a of I.arr){if(a.z>za)continue;if(a.z<zb-big*0)break;if(n>=I.im.instanceMatrix.count)break;_o.position.set(a.x,a.y,a.z);_o.rotation.set(a.rx||0,a.ry,a.rz||0);if(a.sv)_o.scale.set(a.sv[0],a.sv[1],a.sv[2]);else _o.scale.set(a.s,a.s*a.sy,a.s);_o.updateMatrix();I.im.setMatrixAt(n,_o.matrix);if(a.c)I.im.setColorAt(n,a.c);n++;}I.im.count=n;I.im.visible=n>0;I.im.instanceMatrix.needsUpdate=true;if(I.im.instanceColor)I.im.instanceColor.needsUpdate=true;}
    for(const d of W.dyn)d.m.visible=d.z<za&&d.z>zb;
    const k0=Math.floor(-za/SL)-1;const need=[];for(let k=k0;k<k0+16;k++)if(!strips.some(s=>s.userData.k===k))need.push(k);for(const s of strips)if((s.userData.k<k0||s.userData.k>=k0+16)&&need.length)fillStrip(s,need.shift(),W.i);}
  // Sammelzeug jede Frame (wenig)
  const fill=(im,arr,cb,far)=>{let n=0;for(const a of arr){if(!a.on&&a.on!==undefined)continue;if(a.z>z+40)continue;if(a.z<z-far||n>=im.instanceMatrix.count)break;cb(a);_o.updateMatrix();im.setMatrixAt(n++,_o.matrix);}im.count=n;im.visible=n>0;im.instanceMatrix.needsUpdate=true;};
  if(force||(W.t0=(W.t0+1)%6)===0||W.dirty){W.dirty=0;_o.rotation.set(0,0,0);fill(W.cIM,W.coins,a=>{_o.position.set(a.x,a.y,a.z);_o.scale.setScalar(1.25);},520);fill(W.kIM,W.cans,a=>{_o.position.set(a.x,a.y,a.z);_o.scale.setScalar(2);},700);fill(W.rIM,W.rings,a=>{_o.position.set(a.x,a.y,a.z);_o.scale.setScalar(1);},900);fill(W.rIF,W.rings,a=>{_o.position.set(a.x,a.y,a.z);_o.scale.setScalar(1);},900);fill(W.tIM,W.therm,a=>{_o.position.set(a.x,a.y,a.z);_o.scale.set(1,85,1);},900);}}
function weltFrame(t,cam){for(const d of W.dyn){if(!d.m.visible)continue;if(d.rad)d.m.rotation.z=t*d.sp;if(d.bob!==undefined){d.m.position.y=d.y+Math.sin(t*.5+d.bob)*1.2;d.m.rotation.y=t*.1+d.bob;}if(d.swing!==undefined){d.m.rotation.y=t*.25+d.swing;d.m.position.x=d.x+Math.sin(t*.6+d.swing)*2;}}
  sky.position.copy(cam);if(W.i===2){zimmer.position.z=Math.round(cam.z/170)*170;strahlG.children.forEach(m=>{m.position.z=(Math.floor(cam.z/170)-m.userData.i+1)*170+85;});}}
