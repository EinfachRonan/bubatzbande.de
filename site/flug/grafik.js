// ================= GRAFIK (Pipeline aus ERNTEZEIT): HDR · Bloom · God-Rays · Dunst · SSAO · Color-Grading · FXAA =================
const V3=THREE.Vector3,clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t,sstep=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
const LC=h=>new THREE.Color(h).convertSRGBToLinear();
const IS_TOUCH=matchMedia('(pointer:coarse)').matches;
const canvas=document.getElementById('c');
const R=new THREE.WebGLRenderer({canvas,antialias:false,powerPreference:'high-performance'});
R.outputEncoding=THREE.sRGBEncoding;R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.toneMappingExposure=1;R.info.autoReset=false;
const scene=new THREE.Scene();scene.fog=new THREE.FogExp2(0xffffff,.0016);
const camera=new THREE.PerspectiveCamera(62,1,.3,2600);
const sun=new THREE.DirectionalLight(0xffffff,2);sun.castShadow=true;sun.shadow.bias=-.0006;sun.shadow.normalBias=.35;scene.add(sun,sun.target);
{const c=sun.shadow.camera;c.left=-95;c.right=95;c.top=95;c.bottom=-95;c.near=10;c.far=620;}
const G={uTime:{value:0},uSD:{value:new V3(0,1,0)},uSC:{value:new THREE.Color()},uNight:{value:0},uW:{value:0},uPl:{value:new V3(0,-999,0)}};

// ---------- Material-Bausteine: Farbe+Rauheit+Metall stecken in den Vertexfarben ----------
const NOISE=`float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1.,0.)),f.x),mix(h21(i+vec2(0.,1.)),h21(i+vec2(1.,1.)),f.x),f.y);}
float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=vn(p)*a;p=p*2.03+vec2(1.7,9.2);a*=.5;}return s;}\n`;
function patch(m,o){o=o||{};m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,G,o.u||{});
  let v='varying vec3 vWP;uniform float uTime;\n'+(o.vh||'')+'\n'+sh.vertexShader,f='varying vec3 vWP;uniform float uTime,uNight,uW;uniform vec3 uSD,uSC,uPl;\n'+(o.fh||'')+'\n'+sh.fragmentShader;
  if(o.vc)v=v.replace('#include <color_vertex>','vColor=vec4(color.rgb*color.rgb,color.a);\n#ifdef USE_INSTANCING_COLOR\nvColor.rgb*=instanceColor.rgb;\n#endif');
  if(o.vs)v=v.replace('#include <begin_vertex>','#include <begin_vertex>\n'+o.vs);
  if(o.vn)v=v.replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\n'+o.vn);
  v=v.replace('#include <fog_vertex>',`#include <fog_vertex>
#ifdef USE_INSTANCING
vWP=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
#else
vWP=(modelMatrix*vec4(transformed,1.)).xyz;
#endif
`+(o.ve||''));
  // Was zwischen Kamera und Flugzeug gerät, wird gerastert ausgeblendet
  if(!o.fest)f=f.replace('#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>
{vec3 pa=uPl-cameraPosition;float pd=length(pa);pa/=pd;vec3 q=vWP-cameraPosition;float pt=dot(q,pa);if(pt<pd-5.6&&uPl.y>-900.){float la=length(q-pa*max(pt,0.));float kk=smoothstep(3.6,6.,la);if(kk<fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))))discard;}}`);
  if(o.vc)f=f.replace('#include <color_fragment>','diffuseColor.rgb*=vColor.rgb;').replace('#include <roughnessmap_fragment>','float mt=step(.5,vColor.a);float roughnessFactor=clamp(mix(vColor.a/.49,(vColor.a-.51)/.49,mt),.04,1.);').replace('#include <metalnessmap_fragment>','float metalnessFactor=mt;')
    .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=uNight*(1.-mt)*step(roughnessFactor,.12)*step(.25,vColor.r-vColor.b)*vec3(1.,.62,.24)*4.;'+(o.em||''));
  if(o.fc)f=f.replace('#include <color_fragment>',o.fc).replace('#include <roughnessmap_fragment>','float roughnessFactor=gR;').replace('#include <metalnessmap_fragment>','float metalnessFactor=gM;').replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=gE;');
  if(o.fn)f=f.replace('#include <normal_fragment_maps>',o.fn);
  f=f.replace('#include <fog_fragment>','').replace('#include <tonemapping_fragment>',`{float fd=length(vWP-cameraPosition);vec3 wd=(vWP-cameraPosition)/fd;float ff=1.-exp(-fogDensity*fogDensity*fd*fd);float sm=max(dot(wd,uSD),0.);
   gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor+uSC*(pow(sm,5.)*.35+pow(sm,40.)*.5),ff);}\n#include <tonemapping_fragment>`);
  sh.vertexShader=v;sh.fragmentShader=f;};
  m.customProgramCacheKey=()=>'u'+(o.key||'');return m;}
const std=(p,o)=>patch(new THREE.MeshStandardMaterial(p),o);
const vc=(o,p)=>std(Object.assign({vertexColors:true,envMapIntensity:1},p||{}),Object.assign({vc:1},o));
const MAT={
  obj:vc({key:'obj'}),
  baum:vc({key:'baum',vs:`#ifdef USE_INSTANCING
   vec4 io=instanceMatrix*vec4(0.,0.,0.,1.);float gh=max(position.y,0.);float gw=sin(uTime*1.5+io.x*.3+io.z*.2)*.6+sin(uTime*2.9+io.x*.7+position.y)*.25;transformed.x+=gw*gh*gh*.0035;transformed.z+=gw*.5*gh*gh*.0035;
   #endif`}),
  wolke:vc({key:'wolke',em:'totalEmissiveRadiance+=diffuseColor.rgb*(.18+.5*pow(max(dot(normalize(vWP-cameraPosition),uSD),0.),3.))*(uSC+.25);'},{envMapIntensity:1.1}),
  muenze:vc({key:'muenze',vh:'',vn:`#ifdef USE_INSTANCING
   float sa=uTime*3.2+instanceMatrix[3].z*.12;float sc=cos(sa),ss=sin(sa);objectNormal.xz=mat2(sc,-ss,ss,sc)*objectNormal.xz;
   #endif`,vs:`#ifdef USE_INSTANCING
   float sb=uTime*3.2+instanceMatrix[3].z*.12;float cc=cos(sb),cs=sin(sb);transformed.xz=mat2(cc,-cs,cs,cc)*transformed.xz;transformed.y+=sin(uTime*2.+instanceMatrix[3].z*.1)*.15;
   #endif`,em:'totalEmissiveRadiance+=vec3(.55,.3,.03)*(.35+.4*pow(max(0.,normal.z),2.));'}),
  glas:std({color:LC(0xd6eef8),roughness:.04,metalness:0,transparent:true,opacity:.32,side:THREE.DoubleSide,depthWrite:false},{key:'glas'})};

// ---------- Modelle auspacken ----------
const b64=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u.buffer;};
const geoC={};
function geo(n){if(geoC[n])return geoC[n];const m=MODELLE[n];if(!m)throw Error('Modell fehlt: '+n);const g=new THREE.BufferGeometry(),q=new Int16Array(b64(m.p)),P=new Float32Array(q.length);for(let i=0;i<q.length;i++)P[i]=q[i]/32767*m.e;
  g.setAttribute('position',new THREE.BufferAttribute(P,3));const N=new Int8Array(b64(m.q)),NF=new Float32Array(N.length);for(let i=0;i<N.length;i++)NF[i]=N[i]/127;g.setAttribute('normal',new THREE.BufferAttribute(NF,3));
  g.setAttribute('color',new THREE.BufferAttribute(new Uint8Array(b64(m.c)),4,true));g.setIndex(new THREE.BufferAttribute(m.t?new Uint32Array(b64(m.i)):new Uint16Array(b64(m.i)),1));g.computeBoundingSphere();return geoC[n]=g;}

// ---------- Himmel ----------
const skyU={top:{value:new THREE.Color()},bot:{value:new THREE.Color()},gnd:{value:new THREE.Color()},sc:{value:new THREE.Color()},sd:G.uSD,t:G.uTime,cov:{value:.45},stars:{value:0},aur:{value:0},sunK:{value:1}};
const skyM=new THREE.ShaderMaterial({uniforms:skyU,side:THREE.BackSide,depthWrite:false,depthTest:false,vertexShader:'varying vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*vec4(mat3(modelViewMatrix)*position,1.);gl_Position.z=gl_Position.w*.99999999;}',
 fragmentShader:`uniform vec3 top,bot,gnd,sc,sd;uniform float t,cov,stars,aur,sunK;varying vec3 vP;
float h3(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h3(i),h3(i+vec2(1.,0.)),f.x),mix(h3(i+vec2(0.,1.)),h3(i+vec2(1.,1.)),f.x),f.y);}
float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=vn(p)*a;p=p*2.03+vec2(1.7,9.2);a*=.5;}return s;}
void main(){vec3 d=normalize(vP);float h=clamp(d.y,0.,1.);vec3 c=mix(bot,top,pow(smoothstep(0.,.62,h),.62));float s=max(dot(d,sd),0.);c+=sc*(pow(s,5.)*.35+pow(s,40.)*.5);
 float cl=0.;if(d.y>.015&&cov>0.){vec2 uv=d.xz/(d.y+.1)*1.15+vec2(t*.006,t*.003);float n=fb(uv);cl=smoothstep(1.-cov,1.32-cov,n)*smoothstep(.015,.16,d.y);float n2=fb(uv+normalize(sd.xz+1e-4)*.09);float lit=clamp((n-n2)*4.5+.55,0.,1.);
  vec3 cc=mix(mix(bot,top,.35)*.75,sc*.42+bot*.75,lit);cc+=sc*pow(s,6.)*.5;c=mix(c,cc,cl*.9);}
 if(stars>0.){vec3 q=floor(d*230.);float st=step(.9978,fract(sin(dot(q,vec3(12.9898,78.233,37.719)))*43758.5453));c+=vec3(.8,.88,1.)*st*stars*smoothstep(.02,.25,d.y)*(1.-cl)*(.6+.4*sin(t*2.+q.x));}
 if(aur>0.&&d.y>.04){vec2 p=d.xz/(d.y+.25);float w=fb(p*1.1+vec2(t*.02,0.))*2.4;float b=exp(-pow(abs(p.y*.9+1.9+sin(p.x*1.4+w+t*.05)*.55),1.6)*5.);float b2=exp(-pow(abs(p.y*.9+2.9+sin(p.x*.9-w+t*.04)*.7),1.6)*4.);float ray=.55+.45*vn(vec2(p.x*9.+w*3.,t*.35));
  c+=(vec3(.05,.9,.5)*b+vec3(.35,.2,.85)*b2)*ray*aur*smoothstep(.04,.22,d.y);}
 c+=sc*(smoothstep(.99935,.9997,s)*26.+pow(s,900.)*3.)*sunK*(1.-cl*.9);
 c=mix(c,gnd,smoothstep(0.,-.09,d.y));gl_FragColor=vec4(min(c,vec3(60.)),1.);
 #include <tonemapping_fragment>
 #include <encodings_fragment>
}`});
const sky=new THREE.Mesh(new THREE.SphereGeometry(1,40,24),skyM);sky.frustumCulled=false;sky.renderOrder=-10;scene.add(sky);
const pmrem=new THREE.PMREMGenerator(R);let envRT=null;
function mkEnv(){const s=new THREE.Scene(),m=new THREE.Mesh(sky.geometry,skyM);m.scale.setScalar(50);m.frustumCulled=false;s.add(m);const k=skyU.sunK.value;skyU.sunK.value=0;const tm=R.toneMapping;R.toneMapping=THREE.NoToneMapping;
  const rt=pmrem.fromScene(s,0,.1,100);R.toneMapping=tm;skyU.sunK.value=k;if(envRT)envRT.dispose();envRT=rt;scene.environment=rt.texture;}

// ---------- Post-Processing ----------
const GFX=(()=>{
const gl2=R.capabilities.isWebGL2,ext=n=>{try{return !!R.extensions.get(n);}catch(e){return false;}};
const canHalf=gl2&&(ext('EXT_color_buffer_float')||ext('EXT_color_buffer_half_float'));
const LV=['niedrig','mittel','hoch','ultra'];let lv=null,manual=false;try{const s=localStorage.getItem('uf_gfx');if(LV.includes(s)){lv=s;manual=true;}}catch(e){}
if(!lv)lv='hoch';if(!canHalf)lv='niedrig';
const QS={niedrig:{post:0,pr:1.5,sm:1024},mittel:{post:1,pr:1.25,sm:1024,bloom:4,sh:.25,grain:.012},hoch:{post:1,pr:IS_TOUCH?1.6:1.5,sm:2048,bloom:5,vol:1,ao:1,fl:1,ca:1,sh:.3,grain:.014},ultra:{post:1,pr:2,sm:4096,bloom:6,vol:1,ao:1,fl:1,ca:1,sh:.25,grain:.014}};
let q=QS[lv];
const qS=new THREE.Scene(),qC=new THREE.OrthographicCamera(-1,1,1,-1,0,1),quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2));quad.frustumCulled=false;qS.add(quad);
const VS='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',V2=THREE.Vector2;
const SM=(u,f)=>new THREE.ShaderMaterial({uniforms:u,vertexShader:VS,fragmentShader:f,depthTest:false,depthWrite:false});
const pass=(m,t)=>{quad.material=m;R.setRenderTarget(t);R.render(qS,qC);};
const mPre=SM({t:{value:null}},'uniform sampler2D t;varying vec2 vUv;void main(){vec3 c=texture2D(t,vUv).rgb;float br=max(c.r,max(c.g,c.b));float s=clamp(br-.7,0.,1.4);s=s*s/2.8;c*=max(s,br-1.4)/max(br,1e-4);gl_FragColor=vec4(min(c,vec3(30.)),1.);}');
const mDown=SM({t:{value:null},px:{value:new V2()}},'uniform sampler2D t;uniform vec2 px;varying vec2 vUv;void main(){vec3 c=texture2D(t,vUv).rgb*4.;c+=texture2D(t,vUv-px).rgb+texture2D(t,vUv+px).rgb+texture2D(t,vUv+vec2(px.x,-px.y)).rgb+texture2D(t,vUv-vec2(px.x,-px.y)).rgb;gl_FragColor=vec4(c/8.,1.);}');
const mUp=SM({t:{value:null},tc:{value:null},px:{value:new V2()}},'uniform sampler2D t,tc;uniform vec2 px;varying vec2 vUv;void main(){vec2 h=px;vec3 c=texture2D(t,vUv+vec2(-h.x*2.,0.)).rgb+texture2D(t,vUv+vec2(-h.x,h.y)).rgb*2.+texture2D(t,vUv+vec2(0.,h.y*2.)).rgb+texture2D(t,vUv+vec2(h.x,h.y)).rgb*2.+texture2D(t,vUv+vec2(h.x*2.,0.)).rgb+texture2D(t,vUv+vec2(h.x,-h.y)).rgb*2.+texture2D(t,vUv+vec2(0.,-h.y*2.)).rgb+texture2D(t,vUv+vec2(-h.x,-h.y)).rgb*2.;gl_FragColor=vec4(c/12.+texture2D(tc,vUv).rgb,1.);}');
const mOcc=SM({tD:{value:null},uSun:{value:new V2()},uAsp:{value:1},uC:{value:new THREE.Color()}},'uniform sampler2D tD;uniform vec2 uSun;uniform float uAsp;uniform vec3 uC;varying vec2 vUv;void main(){float sky=step(.99999,texture2D(tD,vUv).x);vec2 d=(vUv-uSun)*vec2(uAsp,1.);gl_FragColor=vec4(uC*sky*(exp(-dot(d,d)*60.)*1.4+exp(-dot(d,d)*6.)*.25),1.);}');
const mRay=SM({t:{value:null},uSun:{value:new V2()}},'uniform sampler2D t;uniform vec2 uSun;varying vec2 vUv;void main(){vec2 dir=(vUv-uSun)*(.92/40.);vec2 uv=vUv;float w=1.;vec3 a=vec3(0.);for(int i=0;i<40;i++){uv-=dir;a+=texture2D(t,uv).rgb*w;w*=.95;}gl_FragColor=vec4(a/16.,1.);}');
const AOK=[];for(let i=0;i<10;i++){const a=i*2.4,z=.15+.8*((i*.618)%1),r=Math.sqrt(1-z*z),s=lerp(.15,1,(i/10)**1.5);AOK.push(new V3(Math.cos(a)*r*s,Math.sin(a)*r*s,z*s));}
const cu=()=>({tD:{value:null},uNear:{value:.3},uFar:{value:2600},uTan:{value:new V2()},uPx:{value:new V2()}});
const mAO=SM(Object.assign(cu(),{uK:{value:AOK}}),`uniform sampler2D tD;uniform float uNear,uFar;uniform vec2 uTan,uPx;uniform vec3 uK[10];varying vec2 vUv;
float vz(vec2 uv){float d=texture2D(tD,uv).x;return (uNear*uFar)/((uFar-uNear)*d-uFar);}vec3 vp(vec2 uv){float z=vz(uv);return vec3((uv*2.-1.)*uTan*(-z),z);}
void main(){vec3 P=vp(vUv);if(P.z<-170.){gl_FragColor=vec4(1.);return;}
 vec3 px=vp(vUv+vec2(uPx.x,0.)),py=vp(vUv+vec2(0.,uPx.y)),nx=vp(vUv-vec2(uPx.x,0.)),ny=vp(vUv-vec2(0.,uPx.y));vec3 dx=abs(px.z-P.z)<abs(nx.z-P.z)?px-P:P-nx,dy=abs(py.z-P.z)<abs(ny.z-P.z)?py-P:P-ny;vec3 N=normalize(cross(dx,dy));if(dot(N,P)>0.)N=-N;
 float a=fract(sin(dot(floor(vUv/uPx),vec2(12.9898,78.233)))*43758.5453)*6.2831;vec3 rv=vec3(cos(a),sin(a),0.);vec3 T=normalize(rv-N*dot(rv,N));mat3 M=mat3(T,cross(N,T),N);float r=clamp(-P.z*.05,.35,4.5),occ=0.;
 for(int i=0;i<10;i++){vec3 s=P+M*uK[i]*r;vec2 su=(s.xy/(-s.z))/uTan*.5+.5;if(su.x<0.||su.x>1.||su.y<0.||su.y>1.)continue;float sz=vz(su);occ+=step(s.z+.02+r*.05,sz)*smoothstep(0.,1.,r/abs(P.z-sz));}
 gl_FragColor=vec4(vec3(mix(1.-occ/10.,1.,smoothstep(90.,170.,-P.z))),1.);}`);
const mAOB=SM({t:{value:null},px:{value:new V2()}},'uniform sampler2D t;uniform vec2 px;varying vec2 vUv;void main(){float a=0.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)a+=texture2D(t,vUv+px*vec2(float(x),float(y))*1.3).r;gl_FragColor=vec4(vec3(a/9.),1.);}');
const mGr=SM({tS:{value:null},tB:{value:null},tR:{value:null},tA:{value:null},tD:{value:null},uB:{value:0},uRk:{value:0},uAO:{value:0},uExp:{value:1},uTemp:{value:new V3(1,1,1)},uSat:{value:1.1},uCon:{value:1.08},uLift:{value:new V3()},uGain:{value:new V3(1,1,1)},uVig:{value:.26},uTime:G.uTime,uGrain:{value:0},uCA:{value:0},uSpd:{value:0},uRes:{value:new V2()},uFl:{value:new V2()},uFlK:{value:0},uAsp:{value:1}},
`uniform sampler2D tS,tB,tR,tA,tD;uniform float uB,uRk,uAO,uExp,uSat,uCon,uVig,uTime,uGrain,uCA,uSpd,uFlK,uAsp;uniform vec2 uFl,uRes;uniform vec3 uTemp,uLift,uGain;varying vec2 vUv;
const mat3 AI=mat3(vec3(.59719,.07600,.02840),vec3(.35458,.90834,.13383),vec3(.04823,.01566,.83777));const mat3 AO=mat3(vec3(1.60475,-.10208,-.00327),vec3(-.53108,1.10813,-.07276),vec3(-.07367,-.00605,1.07602));
vec3 rrt(vec3 v){vec3 a=v*(v+.0245786)-.000090537;vec3 b=v*(.983729*v+.4329510)+.238081;return a/b;}
void main(){vec2 uv=vUv,cc=uv-.5;float r2=dot(cc,cc);vec3 c;float ca=uCA+uSpd*.012;
 if(uSpd>.02){c=vec3(0.);for(int i=0;i<6;i++){float k=float(i)/6.;c+=texture2D(tS,uv-cc*k*uSpd*.16*smoothstep(.03,.35,r2)).rgb;}c/=6.;}
 else if(ca>0.){vec2 o=cc*ca*r2*4.;c=vec3(texture2D(tS,uv+o).r,texture2D(tS,uv).g,texture2D(tS,uv-o).b);}else c=texture2D(tS,uv).rgb;
 if(uAO>0.)c*=mix(1.,texture2D(tA,uv).r,uAO);if(uRk>0.)c+=texture2D(tR,uv).rgb*uRk;if(uB>0.)c+=texture2D(tB,uv).rgb*uB;
 if(uFlK>0.){float oc=step(.99999,texture2D(tD,uFl).x)*.5+step(.99999,texture2D(tD,uFl+vec2(.008,0.)).x)*.25+step(.99999,texture2D(tD,uFl-vec2(.008,0.)).x)*.25;if(oc>0.){vec2 dir=vec2(.5)-uFl;vec3 fl=vec3(0.);
  for(int i=0;i<5;i++){float k=float(i)/4.;vec2 gp=uFl+dir*(.45+k*1.45);float rr=.02+.04*fract(k*7.31+.2);fl+=smoothstep(rr,rr*.35,length((uv-gp)*vec2(uAsp,1.)))*mix(vec3(1.,.62,.3),vec3(.35,.6,1.),k)*.16;}float rg=length((uv-uFl)*vec2(uAsp,1.));fl+=exp(-rg*rg*40.)*vec3(1.,.85,.6)*.2;c+=fl*uFlK*oc;}}
 c*=uTemp*uExp/.6;c=clamp(AO*rrt(AI*c),0.,1.);float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,uSat);c=.18*pow(max(c,vec3(0.))/.18,vec3(uCon));c=clamp(c*uGain+uLift*(1.-c),0.,1.);
 c*=clamp(1.-r2*uVig*2.,0.,1.);c=mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));c+=(fract(sin(dot(uv*uRes+fract(uTime)*91.7,vec2(12.9898,78.233)))*43758.5453)-.5)*uGrain;gl_FragColor=vec4(c,1.);}`);
const mFx=SM({t:{value:null},px:{value:new V2()},uSh:{value:0}},`uniform sampler2D t;uniform vec2 px;uniform float uSh;varying vec2 vUv;void main(){vec3 L=vec3(.299,.587,.114);vec3 nw=texture2D(t,vUv+vec2(-1.,-1.)*px).rgb,ne=texture2D(t,vUv+vec2(1.,-1.)*px).rgb,sw=texture2D(t,vUv+vec2(-1.,1.)*px).rgb,se=texture2D(t,vUv+px).rgb,m=texture2D(t,vUv).rgb;
 float a=dot(nw,L),b=dot(ne,L),c=dot(sw,L),d=dot(se,L),e=dot(m,L);float mn=min(e,min(min(a,b),min(c,d))),mx=max(e,max(max(a,b),max(c,d)));vec2 dir=vec2(-((a+b)-(c+d)),(a+c)-(b+d));float rd=max((a+b+c+d)*.03125,1./128.);dir=clamp(dir/(min(abs(dir.x),abs(dir.y))+rd),-8.,8.)*px;
 vec3 A=.5*(texture2D(t,vUv+dir*(1./3.-.5)).rgb+texture2D(t,vUv+dir*(2./3.-.5)).rgb);vec3 B=A*.5+.25*(texture2D(t,vUv-dir*.5).rgb+texture2D(t,vUv+dir*.5).rgb);float lb=dot(B,L);vec3 r=(lb<mn||lb>mx)?A:B;r+=(m-(nw+ne+sw+se)*.25)*uSh;gl_FragColor=vec4(clamp(r,0.,1.),1.);}`);
let rts=[],S,Lr,occ,ray,ao,ao2,dn=[],up=[],dirty=true;const DB=new V2();
function mk(w,h,hdr,dep){const t=new THREE.WebGLRenderTarget(Math.max(1,w|0),Math.max(1,h|0),{minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,type:hdr?THREE.HalfFloatType:THREE.UnsignedByteType,depthBuffer:!!dep,stencilBuffer:false});t.texture.generateMipmaps=false;if(dep){t.depthTexture=new THREE.DepthTexture(t.width,t.height);t.depthTexture.type=THREE.UnsignedIntType;}rts.push(t);return t;}
function build(){dirty=false;rts.forEach(r=>{r.depthTexture&&r.depthTexture.dispose();r.dispose();});rts=[];dn=[];up=[];S=Lr=occ=ray=ao=ao2=null;if(!q.post)return;R.getDrawingBufferSize(DB);const W=DB.x,H=DB.y;S=mk(W,H,1,1);Lr=mk(W,H);let w=W>>1,h=H>>1;for(let i=0;i<q.bloom&&w>2&&h>2;i++){dn.push(mk(w,h,1));up.push(mk(w,h,1));w>>=1;h>>=1;}
  if(q.vol){occ=mk(W>>2,H>>2,1);ray=mk(W>>2,H>>2,1);}if(q.ao){ao=mk(W>>1,H>>1);ao2=mk(W>>1,H>>1);}}
function apply(){q=QS[lv];R.toneMapping=q.post?THREE.NoToneMapping:THREE.ACESFilmicToneMapping;size();if(sun.shadow.mapSize.x!==q.sm){sun.shadow.mapSize.set(q.sm,q.sm);if(sun.shadow.map){sun.shadow.map.dispose();sun.shadow.map=null;}}scene.traverse(o=>{if(o.material&&o.material.isMaterial)o.material.needsUpdate=true;});}
function size(){const w=innerWidth,h=innerHeight;R.setPixelRatio(Math.min(devicePixelRatio||1,q.pr));R.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();dirty=true;}
addEventListener('resize',size);
const _a=new V3(),_b=new V3();let fT=0,fN=0,low=0,last=performance.now();
const api={U:mGr.uniforms,spd:0,LV,get level(){return lv;},setLevel(l,man){lv=l;if(man){manual=true;try{localStorage.setItem('uf_gfx',l);}catch(e){}}apply();},
render(playing){const now=performance.now(),dt=(now-last)/1000;last=now;R.info.reset();if(dirty)build();camera.updateMatrixWorld();
  if(!q.post){R.setRenderTarget(null);R.render(scene,camera);}
  else{const U=mGr.uniforms;R.setRenderTarget(S);R.render(scene,camera);const W=S.width,H=S.height,ty=Math.tan(camera.fov*Math.PI/360);U.tD.value=S.depthTexture;U.uAsp.value=camera.aspect;
    U.uAO.value=0;if(ao){const a=mAO.uniforms;a.tD.value=S.depthTexture;a.uNear.value=camera.near;a.uFar.value=camera.far;a.uTan.value.set(ty*camera.aspect,ty);a.uPx.value.set(1/ao.width,1/ao.height);pass(mAO,ao);mAOB.uniforms.t.value=ao.texture;mAOB.uniforms.px.value.copy(a.uPx.value);pass(mAOB,ao2);U.tA.value=ao2.texture;U.uAO.value=.75;}
    U.uRk.value=0;U.uFlK.value=0;camera.getWorldDirection(_b);const face=_b.dot(G.uSD.value);
    if(face>.05&&api.sunVis>0){_a.copy(G.uSD.value).multiplyScalar(1500).add(camera.position).project(camera);const sx=_a.x*.5+.5,sy=_a.y*.5+.5,vis=sstep(.3,.8,face)*api.sunVis;
      if(occ&&vis>.01){const o=mOcc.uniforms;o.tD.value=S.depthTexture;o.uSun.value.set(sx,sy);o.uAsp.value=camera.aspect;o.uC.value.copy(skyU.sc.value).multiplyScalar(2.2);pass(mOcc,occ);mRay.uniforms.t.value=occ.texture;mRay.uniforms.uSun.value.set(sx,sy);pass(mRay,ray);U.tR.value=ray.texture;U.uRk.value=vis*.5;}
      if(q.fl&&sx>0&&sx<1&&sy>0&&sy<1){U.uFl.value.set(sx,sy);U.uFlK.value=vis*.8;}}
    mPre.uniforms.t.value=S.texture;pass(mPre,dn[0]);for(let i=1;i<dn.length;i++){mDown.uniforms.t.value=dn[i-1].texture;mDown.uniforms.px.value.set(1/dn[i-1].width,1/dn[i-1].height);pass(mDown,dn[i]);}
    let s=dn[dn.length-1];for(let i=dn.length-2;i>=0;i--){mUp.uniforms.t.value=s.texture;mUp.uniforms.tc.value=dn[i].texture;mUp.uniforms.px.value.set(.5/s.width,.5/s.height);pass(mUp,up[i]);s=up[i];}
    U.tB.value=s.texture;U.uB.value=.62/dn.length;U.tS.value=S.texture;U.uGrain.value=q.grain;U.uCA.value=q.ca?.002:0;U.uSpd.value=api.spd;U.uRes.value.set(W,H);pass(mGr,Lr);mFx.uniforms.t.value=Lr.texture;mFx.uniforms.px.value.set(1/W,1/H);mFx.uniforms.uSh.value=q.sh;pass(mFx,null);}
  if(playing&&!manual&&dt<.3){fT+=dt;fN++;if(fT>3){const f=fN/fT;fT=fN=0;const i=LV.indexOf(lv);if(f<40&&i>0){if(++low>=2){low=0;api.setLevel(LV[i-1]);}}else low=0;}}},
sunVis:1,apply};return api;})();
