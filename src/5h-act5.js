// ================================================================ ACT V — «Последний прилив»: the systems of the act
// The sea comes back for its own: the lock on the Sleeper was people, every coastal person carries a share of His memory, the last share is in Edward.
// This file: state A5, water (level, depth, currents, swimming, rings), vertical physics with platforms, floating bodies, hinged falls, people of the act,
// the guarded scene runner, skies and light, sound. Episodes 1–3 and the boat: 5i-tide.js; the laboratory, belfry, sea bed, the Sleeper and the epilogue: 5j-last.js.
const A5={on:false,ph:null,t:0,wl:.45,wt:.45,wr:.02,rw:0,rt:0,rr:.02,glow:0,glowT:0,chop:.5,flow:1,deep:0,dep:0,swim:false,vy:0,fy:0,busy:null,talk:0,snd:{},cut:null,safe:null,trail:[],
  ride:null,cx:0,cz:0,k:{},hint:0,breath:1,ev:{},push:[0,0],lant:0,rec:0,hudFn:null,storm:.3,shotY:0};
const ACT5ST=['act5_quay','act5_church','act5_walter','act5_flood','act5_lab','act5_boat','act5_bell','act5_road','act5_last','act5_epilogue'];STAGES.push(...ACT5ST);
const WTR='Уолтер',WV=VO.wal={pitch:142},SHV={pitch:50,vol:.24};
HUMS.vill_walter={skin:'#cfa68a',sl:'#6a5236',k:1.05,kz:1.02,shw:1.06,tr:'#34383e',w:'wpn_club'};
const VW=folk('vill_walter');
const a5m=(n,o)=>A5.k[n]||(A5.k[n]=modelMesh(n,o)||M_rblk||(M_rblk=mesh((()=>{const g=new Geo(.05);g.bx(0,0,0,1,1,1,PAL.wood);return g;})())));   // a missing model never stops a scene
const a5Away=()=>!!S.inside&&S.inside.startsWith('a5'),hsv=()=>VO.hero;
// ---------------------------------------------------------------- rooms of the act (each far to the east of the others, drawn only while the hero is there)
Object.assign(ROOMS,{a5post:{x0:340,z0:-6,x1:356,z1:6},a5school:{x0:370,z0:-7,x1:390,z1:7},a5lab:{x0:410,z0:-9,x1:434,z1:9},a5bell:{x0:456,z0:-4,x1:464,z1:4},a5sea:{x0:900,z0:-60,x1:1100,z1:520},a5hill:{x0:1360,z0:-60,x1:1440,z1:60}});
const A5R={};   // room → {m: static mesh, base(x,z), draw(t)}
// ---------------------------------------------------------------- water
const a5WL=()=>S.inside?A5.rw:A5.wl;
const a5WaveY=(x,z)=>(sin(x*.47+R.t*1.15)*.5+sin(z*.61-R.t*.93+x*.2)*.5)*A5.chop*.16;
// currents in the streets, m/s: the sea pulls down the cross streets; along the main road the water goes west together with the hero
function a5TownCur(x,z){let cx=0,cz=.2;const box=(x0,x1,z0,z1,e=2)=>sstep(x0-e,x0,x)*(1-sstep(x1,x1+e,x))*sstep(z0-e,z0,z)*(1-sstep(z1,z1+e,z));
  cz+=1.8*box(-67,-61,-1,42);cz+=1.5*box(-104,-96,15,42);cz+=1.55*box(-114,-106,-30,-11);cx-=.75*box(-100,-32,-11,-5);cx+=.5*box(-140,-114,-12,-5);return[cx,cz];}
function a5Cur(x,z){const r=A5R[S.inside];if(S.inside)return r&&r.cur?r.cur(x,z):[0,0];const c=a5TownCur(x,z);return[c[0]*A5.flow,c[1]*A5.flow];}
const a5Grid=(x0,x1,z0,z1,st,cur,foam)=>{const g=new Geo(0),nx=Math.ceil((x1-x0)/st),nz=Math.ceil((z1-z0)/st),P_=[],C_=[],up=[0,1,0];
  for(let j=0;j<=nz;j++)for(let i=0;i<=nx;i++){const x=x0+i*st,z=z0+j*st,c=cur?cur(x,z):[0,0];P_.push([x,0,z]);C_.push([.5+clamp(c[0],-3.9,3.9)/8,.5+clamp(c[1],-3.9,3.9)/8,foam?foam(x,z):0,0]);}
  for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){const a=j*(nx+1)+i,b=a+nx+1;for(const v of[a,b,b+1,a,b+1,a+1])g.vert(P_[v],up,C_[v],up);}return mesh(g,true);};
let M_tide=null,M_a5pool=null,M_sheet=null;
function a5WaterMeshes(){if(M_tide)return;
  const near=(x,z)=>{let d=9;for(const c of cols){if(c.h<4||c.x0>70)continue;const dx=x-clamp(x,c.x0,c.x1),dz=z-clamp(z,c.z0,c.z1);d=min(d,hypot(dx,dz));}return .75*(1-sstep(.2,1.7,d));};
  M_tide=a5Grid(-150,66,-50,47,1.8,a5TownCur,near);M_a5pool=a5Grid(-.5,.5,-.5,.5,1/16);
  const g=new Geo(0),n=[-1,0,0],nx=30,ny=8;   // a wall of water: unit sheet in the plane x = 0, facing −x
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const z=k=>k/nx-.5,y=k=>k/ny,c=k=>[.5,.5,sstep(.7,1,k/ny)*.9+(k?0:.6),0],q=[[z(i),y(j),j],[z(i+1),y(j),j],[z(i+1),y(j+1),j+1],[z(i),y(j+1),j+1]];for(const t of[0,2,1,0,3,2])g.vert([0,q[t][1],q[t][0]],n,c(q[t][2]),n);
    for(const t of[0,1,2,0,2,3])g.vert([.01,q[t][1],q[t][0]],[1,0,0],c(q[t][2]),[1,0,0]);}M_sheet=mesh(g,true);}
const RNG=[];for(let i=0;i<8;i++)RNG.push([0,0,99,0]);let rgi=0;
function a5Ring(x,z,h=.5){const r=RNG[rgi=(rgi+1)%8];r[0]=x;r[1]=z;r[2]=0;r[3]=h;}
function a5Splash(x,z,k=1){const y=a5WL();for(let i=0,n=10+22*k;i<n;i++){const a=Math.random()*6.28,q=Math.random()*k*.6;PT.add(1,x+cos(a)*q,y+.05,z+sin(a)*q,cos(a)*(1+k)*Math.random()*1.6,1.6+Math.random()*2.4*k,sin(a)*(1+k)*Math.random()*1.6,.05+Math.random()*.08*k,.8+Math.random()*.6,[.7,.8,.8,.75],9);}
  if(k>1.5)for(let i=0;i<8*k;i++)PT.add(4,x+rr(-1,1)*k,y+.3,z+rr(-1,1)*k,rr(-1,1),1+Math.random()*2,rr(-1,1),.6+Math.random()*k*.5,1.6,[.6,.7,.7,.35],.6);a5Ring(x,z,.35+.4*k);}
// ---------------------------------------------------------------- vertical physics: floors, platforms, falls, wading and swimming
const A5P=[];   // {room,x0,z0,x1,z1,h | fn(x,z) | fl: floating body}
const a5Plat=(room,x0,z0,x1,z1,h,o)=>{const p=Object.assign({room,x0,z0,x1,z1},typeof h==='function'?{fn:h}:{h},o);A5P.push(p);return p;};
const DEEPZ=[[-113,-13,-101.5,-4.6],[-69,8.5,-60,23]];   // washed-out ground: no bottom (episode 3)
function a5Base(x,z){if(S.inside){const r=A5R[S.inside];return r&&r.base?r.base(x,z):0;}let b=0;if(A5.deep)for(const d of DEEPZ){const e=min(x-d[0],d[2]-x,z-d[1],d[3]-z);if(e>0)b=min(b,-1.9*sstep(0,1.6,e)*A5.deep);}return b;}
function a5Local(f,x,z){const c=cos(f.rot),s=sin(f.rot),dx=x-f.x,dz=z-f.z;return[c*dx-s*dz,s*dx+c*dz];}
function a5Floor(x,z,reach){let b=a5Base(x,z);A5.on_=null;for(const p of A5P){if(p.off||(p.room||null)!==(S.inside||null))continue;let h;
    if(p.fl){const l=a5Local(p.fl,x,z);if(abs(l[0])>p.hw||abs(l[1])>p.hd)continue;h=p.fl.y+p.top;}
    else{if(x<p.x0||x>p.x1||z<p.z0||z>p.z1)continue;h=p.fn?p.fn(x,z):p.h;}
    if(h<=reach&&h>b){b=h;A5.on_=p;}}return b;}
const a5Reach=()=>A5.swim||A5.clT>0?max(A5.fy,a5WL())+.62:A5.dep>.7?max(A5.fy+.62,a5WL()+.45):A5.fy+.62;   // the water helps him up onto a log or a raft
function a5Hit(x,z,r){const up=a5Reach();for(let i=0;i<cols.length;i++){const c=cols[i];if(c.off||(c.top!=null&&c.top<=up)||(c.bot!=null&&c.bot>A5.fy+1.75))continue;const dx=x-clamp(x,c.x0,c.x1),dz=z-clamp(z,c.z0,c.z1);if(dx*dx+dz*dz<r*r)return true;}return false;}
function a5Slide(dx,dz){const n=Math.max(1,Math.ceil(max(abs(dx),abs(dz))/.16));for(let i=0;i<n;i++){if(dx&&!a5Hit(P.x+dx/n,P.z,.36))P.x+=dx/n;if(dz&&!a5Hit(P.x,P.z+dz/n,.36))P.z+=dz/n;}}
function a5Move(dx,dz,dt){
  if(a5Hit(P.x,P.z,.34)){let ok=false;for(let r=.2;r<4&&!ok;r+=.2)for(let a=0;a<6.28&&!ok;a+=.4)if(!a5Hit(P.x+cos(a)*r,P.z+sin(a)*r,.36)){const k=min(1,dt*6)*.5+.04;P.x+=cos(a)*r*k;P.z+=sin(a)*r*k;ok=true;}}   // something moved onto him: slide out
  a5Slide(dx,dz);
  if(A5.dep>.18&&!A5.ride){const c=a5Cur(P.x,P.z),k=sstep(.15,1,A5.dep)*(A5.swim?1:P.mv?.5:hypot(c[0],c[1])>1.2?.4:.06);A5.cx+=(c[0]*k-A5.cx)*min(1,dt*2.5);A5.cz+=(c[1]*k-A5.cz)*min(1,dt*2.5);}else{A5.cx*=max(0,1-dt*6);A5.cz*=max(0,1-dt*6);}
  A5.push[0]*=max(0,1-dt*3.2);A5.push[1]*=max(0,1-dt*3.2);
  const ex=(A5.cx+A5.push[0])*dt,ez=(A5.cz+A5.push[1])*dt;if(ex||ez)a5Slide(ex,ez);
  if(A5.ride){const f=A5.ride;if(f.dx||f.dz)a5Slide(f.dx,f.dz);}
  const b=A5.bound;if(b&&!DEV.fly){P.x=clamp(P.x,b[0],b[2]);P.z=clamp(P.z,b[1],b[3]);}}
const a5Speed=()=>A5.swim?.56:lerp(1,.5,sstep(.12,1.25,A5.dep));
function a5Step(){const d=A5.dep;if(A5.swim){noise(.5,{f:700,to:260,vol:.09,att:.12});if(Math.random()<.4)SFX.bubbles();a5Ring(P.x,P.z,.28);return true;}
  if(d>.1){const k=min(1,d);noise(.22+.2*k,{f:1300-700*k,to:300,type:'bandpass',q:.8,vol:.06+.07*k,att:.03});tone(170-60*k,.16,{vol:.03,to:80});a5Ring(P.x,P.z,.16+.2*k);
    for(let i=0;i<4;i++)PT.add(1,P.x+sin(P.rot)*.4+rr(-.2,.2),a5WL()+.03,P.z+cos(P.rot)*.4+rr(-.2,.2),sin(P.rot)*1.4+rr(-.6,.6),.8+Math.random()*1.2,cos(P.rot)*1.4+rr(-.6,.6),.035+Math.random()*.04,.6,[.7,.8,.8,.6],9);return true;}
  const r=S.inside;if(r==='a5sea'&&A5.fy>-.5&&P.z<34||r==='a5hill'){noise(.12,{f:900+Math.random()*400,type:'bandpass',q:.9,vol:.05});return true;}   // wet sand, grass
  if(r==='a5sea'||r==='a5bell'){tone(120+Math.random()*30,.08,{vol:.07,to:70});noise(.07,{f:1700,type:'bandpass',q:2,vol:.05});if(r==='a5sea')noise(.3,{f:1100,type:'bandpass',q:3,vol:.014,delay:.17});return true;}   // stone; on the sea bed the echo comes late
  if(A5.ride){tone(150,.09,{vol:.08,to:90});return true;}return false;}
function a5Phys(dt){A5.clT=A5.swim?.6:max(0,(A5.clT||0)-dt);const wl=a5WL(),was=A5.swim,fl=a5Floor(P.x,P.z,a5Reach());const p=A5.on_;A5.ride=p&&p.fl&&A5.fy<=fl+.12?p.fl:null;A5.dep=wl-fl;
  A5.swim=A5.dep>(was?1.28:1.36)&&A5.fy<wl-1.2;
  if(A5.swim){A5.vy=0;A5.fy+=(wl-1.4+a5WaveY(P.x,P.z)+sin(S.t*1.7)*.03-A5.fy)*(1-exp(-dt*4));if(!was){a5Splash(P.x,P.z,.7);noise(.7,{f:900,to:200,vol:.16,att:.03});}if(S.crouch)S.crouch=false;}
  else if(A5.fy>fl+.03){A5.vy-=(A5.fy<wl?6:17)*dt;if(A5.fy<wl-.3)A5.vy*=max(0,1-dt*5);A5.fy+=A5.vy*dt;if(A5.fy<=fl){if(A5.vy<-4.5){S.shake=max(S.shake,.18);if(A5.dep>.15)a5Splash(P.x,P.z,1);else SFX.thud();}A5.fy=fl;A5.vy=0;}}
  else{A5.vy=0;A5.fy+=(fl-A5.fy)*(1-exp(-dt*(was?5:13)));}
  if(A5.dep>.75)S.crouch=false;
  P.eyeOffset=lerp(P.eyeOffset||0,A5.fy-(S.crouch?.54:0),1-exp(-dt*(abs(P.eyeOffset-A5.fy)>1.4?30:18)));}
function a5Snap(){const wl=a5WL();if(!A5.keepY){A5.swim=false;const f=a5Floor(P.x,P.z,A5.snapY!=null?A5.snapY:1e3);A5.fy=wl-f>1.36?wl-1.4:f;A5.swim=wl-f>1.36;}A5.snapY=null;A5.vy=0;A5.cx=A5.cz=0;A5.push[0]=A5.push[1]=0;P.eyeOffset=A5.fy;A5.trail.length=0;}
const a5Cp=(x,z)=>{S.cp=[x==null?P.x:x,z==null?P.z:z];S.cpRoom=S.inside;};
// ---------------------------------------------------------------- floating bodies: mass, drag, currents, collisions, the hero's push; a big one can be stood on
const A5F=[];
function a5Float(n,x,z,o={}){const f=Object.assign({n,x,z,hx:x,hz:z,y:0,rot:rr(0,6.28),vx:0,vz:0,w:rr(-.1,.1),r:.45,mass:1,dr:.2,oy:0,tx:0,tz:0,sc:1,ph:rnd()*6,room:null,leash:9,dx:0,dz:0},o);A5F.push(f);
  if(f.ride)f.p=a5Plat(f.room,0,0,0,0,0,{fl:f,hw:f.ride[0],hd:f.ride[1],top:f.ride[2]});return f;}
function a5FloatStep(dt){const wl=a5WL(),room=S.inside||null;for(const f of A5F){if(f.off||f.room!==room||hypot(f.x-P.x,f.z-P.z)>48){f.dx=f.dz=0;continue;}
    const fl=a5Base(f.x,f.z),ground=wl-f.dr<fl,c=a5Cur(f.x,f.z),k=ground?6:.9/f.mass,ox=f.x,oz=f.z;
    f.vx+=((ground?0:c[0]*.6)-f.vx)*min(1,dt*k);f.vz+=((ground?0:c[1]*.6)-f.vz)*min(1,dt*k);
    const hx=f.hx-f.x,hz=f.hz-f.z,hd=hypot(hx,hz);if(hd>f.leash){f.vx+=hx/hd*dt*1.6;f.vz+=hz/hd*dt*1.6;}   // eddies keep things in their yard
    const riding=A5.ride===f;
    if(!riding&&S.mode==='play'){const dx=f.x-P.x,dz=f.z-P.z,d=hypot(dx,dz),lim=f.r+.34;if(!f.p&&d<lim&&d>.01&&A5.fy<wl+.4){const q=(lim-d);f.vx+=dx/d*q*9/f.mass*dt*6+P.vx*.1/f.mass;f.vz+=dz/d*q*9/f.mass*dt*6+P.vz*.1/f.mass;f.w+=(dx*P.vz-dz*P.vx)*.08/f.mass;
        a5Slide(-dx/d*q*min(1,f.mass*.4),-dz/d*q*min(1,f.mass*.4));if(!f.bt||S.t-f.bt>1.2){f.bt=S.t;tone(140/sqrt(f.mass),.12,{vol:.1,to:70});a5Ring(f.x,f.z,.3);}}}
    const nx=f.x+f.vx*dt,nz=f.z+f.vz*dt;if(hitAt(nx,f.z,f.r))f.vx*=-.35;else f.x=nx;if(hitAt(f.x,nz,f.r))f.vz*=-.35;else f.z=nz;
    if(hitAt(f.x,f.z,f.r*.9)){f.x+=hx/(hd||1)*dt;f.z+=hz/(hd||1)*dt;}
    for(const g of A5F){if(g===f||g.off||g.room!==f.room)continue;const dx=f.x-g.x,dz=f.z-g.z,d=hypot(dx,dz),l=f.r+g.r;if(d<l&&d>.01){const q=(l-d)*2.4*dt*g.mass/(f.mass+g.mass)*4;f.vx+=dx/d*q;f.vz+=dz/d*q;}}
    f.w*=1-min(1,dt*.35);f.w+=(sin(f.ph+S.t*.3)*.02)*dt;f.rot+=f.w*dt*(ground?.1:1);
    const load=riding?.07:0,ty=(ground?fl+f.dr:wl)-f.dr-load+a5WaveY(f.x,f.z)*(ground?0:.9);f.y+=(ty-f.y)*min(1,dt*(ground?6:4));
    let ax=ground?0:sin(S.t*1.1+f.ph)*.05*A5.chop,az=ground?0:cos(S.t*.9+f.ph)*.05*A5.chop;if(riding){const l=a5Local(f,P.x,P.z);ax+=clamp(l[1]*.035,-.09,.09);az-=clamp(l[0]*.035,-.09,.09);}
    f.tx+=(ax-f.tx)*min(1,dt*3);f.tz+=(az-f.tz)*min(1,dt*3);f.dx=f.x-ox;f.dz=f.z-oz;}}
function a5FloatDraw(){const room=S.inside||null;for(const f of A5F){if(f.off||f.room!==room||hypot(f.x-P.x,f.z-P.z)>58)continue;draw(f.m||a5m(f.n,f.opt),mM(mT(f.x,f.y+f.oy,f.z),mRy(f.rot),mRx(f.tx+(f.lx||0)),mRz(f.tz+(f.lz||0)),mS(f.sc,f.sc,f.sc)),.02);}}
// ---------------------------------------------------------------- hinged falls: a wall, a pole, the crane. A body with mass turns about its foot, hits, bounces, settles
const A5H=[];
function a5Hinge(o){const h=Object.assign({x:0,y:0,z:0,ry:0,L:4,W:1,th:.0,om:0,go:false,done:false,end:PI/2,drag:0,room:null,kind:'wood',hits:0},o);A5H.push(h);return h;}
function a5Drop(h){if(h.go||h.done)return;h.go=true;h.th=max(h.th,.03);SFX.creak();noise(1.4,{f:500,to:140,vol:.16,att:.4,type:'bandpass',q:1.4});}
function a5HingeStep(dt){for(const h of A5H){if(!h.go||h.done)continue;const wl=a5WL(),tip=h.y+cos(h.th)*h.L,wet=tip<wl;h.om+=1.5*9.8/h.L*sin(max(.03,h.th))*dt;h.om*=1-min(1,dt*(h.drag+(wet?2.6:0)));h.th+=h.om*dt;
    const f=[sin(h.ry),cos(h.ry)],r=h.L*sin(h.th);
    if(!h.wetHit&&wet&&wl>.12){h.wetHit=1;for(let i=0;i<4;i++){const q=(i+.5)/4*h.L;if(!h.quiet)a5Splash(h.x+f[0]*q+rr(-1,1)*h.W*.3,h.z+f[1]*q+rr(-1,1)*h.W*.3,h.quiet?.3:1.6);else a5Ring(h.x+f[0]*q,h.z+f[1]*q,.5);}
      const d=hypot(P.x-h.x-f[0]*h.L*.6,P.z-h.z-f[1]*h.L*.6);if(!h.quiet){SFX.bigSplash();S.shake=max(S.shake,clamp(1.1-d*.05,.1,.8));if(d<9){const k=(9-d)*.55;A5.push[0]+=(P.x-h.x-f[0]*h.L*.5)/max(1,d)*k;A5.push[1]+=(P.z-h.z-f[1]*h.L*.5)/max(1,d)*k;}}}
    if(h.th>=h.end){h.th=h.end;h.hits++;if(!h.quiet){if(h.hits===1){SFX.stone(1);SFX.thud();for(let i=0;i<5;i++){const q=(i+.6)/5*h.L;debris(h.x+f[0]*q,h.y+.4,h.z+f[1]*q,h.kind==='stone'?5:4,h.kind,{sp:2.4,vy:3,sz:.2});dust(h.x+f[0]*q,h.y+.5,h.z+f[1]*q,2,1.4);}S.shake=max(S.shake,.35);}}
      if(h.om<.5||h.hits>4){h.om=0;h.done=true;h.go=false;if(h.on)h.on(h);}else h.om*=-.16;}}}
function a5HingeDraw(){const room=S.inside||null;for(const h of A5H){if(h.room!==room||h.hide)continue;const M=[mT(h.x,h.y,h.z),mRy(h.ry),mRx(h.th)];if(h.base)M.push(mRy(-h.ry),mT(-h.x,-h.y,-h.z));draw(h.m||a5m(h.n),mM(...M),.03);}}
// ---------------------------------------------------------------- the people of the act. n.m = 0..4 how far a person has changed; n.face = 'P' | [x,z]; n.pose(o,t) adds the gesture
const A5N=[];
function a5Npc(o){const n=Object.assign({x:0,z:0,y:null,rot:0,ph:rnd()*6,mv:0,sp:1.4,show:true,room:null,who:{},m:0,face:null},o);A5N.push(n);return n;}
const a5Man=(nm,v,o)=>a5Npc(Object.assign({ch:CH.v[NP[nm]],me:{base:CH.v[NP[nm]],bn:'vill_'+nm,v:MV[v||'std']}},o)),a5Wom=(i,v,o)=>a5Npc(Object.assign({ch:CHF.wom[i],me:{base:CHF.wom[i],bn:WOMB[i],v:MV[v||'std']}},o));
const a5Go=(n,pts,sp)=>new Promise(res=>{n.walk=pts[0];n.path=pts.slice(1);if(sp)n.sp=sp;n.arr=res;const L=pts.reduce((a,p,i)=>a+hypot(p[0]-(i?pts[i-1][0]:n.x),p[1]-(i?pts[i-1][1]:n.z)),0);n.lim=L/(sp||n.sp)*1.6+3;});   // resolves on arrival, or by itself after a time limit
function a5NpcStep(dt){for(const n of A5N){if(!n.show||(n.room||null)!==(S.inside||null))continue;const ph0=n.ph;
    if(n.follow){a5Follow(n,dt);}
    else if(n.walk){const dx=n.walk[0]-n.x,dz=n.walk[1]-n.z,d=hypot(dx,dz),wet=lerp(1,.72,sstep(.2,1,a5WL()-a5NpcY(n))),s=min(d,n.sp*wet*dt);if(d>.01){n.x+=dx/d*s;n.z+=dz/d*s;faceTo(n,atan2(dx,dz),dt,6);}n.mv=min(1,(n.mv||0)+dt*5);n.ph+=s*2.3;if(d<.12)n.walk=n.path&&n.path.length?n.path.shift():null;if(n.lim!=null&&(n.lim-=dt)<=0){n.walk=null;n.path=null;}
      if(!n.walk&&n.arr){const r=n.arr;n.arr=null;n.lim=null;r();}}
    else{n.mv=max(0,(n.mv||0)-dt*5);if(n.face){const t=n.face==='P'?[P.x,P.z]:n.face;faceTo(n,atan2(t[0]-n.x,t[1]-n.z),dt,n.turn||3.2);}}
    if(n.mv>.3&&floor(ph0/PI)!==floor(n.ph/PI)&&a5WL()-a5NpcY(n)>.1&&hypot(n.x-P.x,n.z-P.z)<18){a5Ring(n.x,n.z,.16);if(hypot(n.x-P.x,n.z-P.z)<8)noise(.25,{f:900,to:300,type:'bandpass',q:.8,vol:.035,att:.03});}}}
const a5NpcY=n=>n.y!=null?n.y:S.inside?a5Base(n.x,n.z):0;
// a companion walks over the hero's own footsteps: whatever the hero could pass, he can pass too
function a5Follow(n,dt){const T=A5.trail,d=hypot(P.x-n.x,P.z-n.z);let go=null;if(d>(n.gap||2.3)){let bi=-1;for(let i=T.length-1;i>=0;i--)if(hypot(T[i][0]-n.x,T[i][1]-n.z)<.9){bi=i;break;}go=T[bi+1]||(bi<0&&T.length?T[max(0,T.length-6)]:[P.x,P.z]);}
  if(d>26){const t=T[max(0,T.length-10)];if(t){n.x=t[0];n.z=t[1];}}   // left far behind: he catches up out of sight
  if(go){const dx=go[0]-n.x,dz=go[1]-n.z,l=hypot(dx,dz)||1,s=min(l,(d>6?5.4:3.3)*lerp(1,.75,sstep(.2,1,A5.dep))*dt);n.x+=dx/l*s;n.z+=dz/l*s;faceTo(n,atan2(dx,dz),dt,6);n.mv=min(1,n.mv+dt*5);n.ph+=s*2.3;}else{n.mv=max(0,n.mv-dt*5);faceTo(n,atan2(P.x-n.x,P.z-n.z),dt,2.5);}}
function a5NpcDraw(){const t=S.t;for(const n of A5N){if(!n.show||(n.room||null)!==(S.inside||null)||hypot(n.x-P.x,n.z-P.z)>(n.far||62))continue;const o={ph:n.ph,mv:n.mv,hw:n.hw||(n.hw=[])};if(n.look){const a=wrapA(atan2(n.look[0]-n.x,n.look[1]-n.z)-n.rot);o.look=clamp(a,-1.1,1.1);}
    if(n.pose)n.pose(o,t,n);const y=a5NpcY(n)+(n.dy||0);if(n.m>.02&&n.me)drawMorph(n.me,n.m,n.x,y,n.z,n.rot,Object.assign(o,{hunch:moRig(n.m,n.me.v).hunch+(o.hunch||0)}));else drawChar(n.ch,n.x,y,n.z,n.rot,Object.assign({who:n.who},o));if(n.after)n.after(n,t);}}
const HWALT=a5Npc({ch:CH.v[VW],show:false,id:'walter',who:{wpn:0}}),HBERN=a5Npc({ch:CHF.doc,show:false,id:'bern'}),HPAUL=a5Npc({ch:CHF.paul,show:false,id:'paul'}),HMATT=a5Npc({ch:CHF.matt,me:MTE,m:4,show:false,id:'matt'});
// the lantern: in Walter's hand, in Bernson's, in Edward's; the point is the hand of the one who carries it
const a5Hand=(n,h=.95,f=.42,s=-.26)=>n.hw&&n.hw[s<0?0:1]?mP(n.hw[s<0?0:1],[0,-.09*(n.ch.kz||1),0]):[n.x+sin(n.rot)*f+cos(n.rot)*s,a5NpcY(n)+h,n.z+cos(n.rot)*f-sin(n.rot)*s];
function a5Lantern(p,k=1,sw=0){if(!p)return;draw(a5m('a5_lantern'),mM(mT(p[0],p[1],p[2]),mRz(sw),mRx(sw*.6)),.01);const f=1+sin(S.t*11)*.05+sin(S.t*27)*.03;light(p[0],p[1]-.25,p[2],9.5*k*f,[1*k,.66*k,.3*k]);}
// rods and ropes: a unit cylinder stretched between two points; a rope sags
let M_rod=null;const a5Rod=(a,b,r,o=.004)=>{if(!M_rod){const g=new Geo(0);g.cyl(0,0,0,1,1,1,7,H('#8a7650'));M_rod=mesh(g);}const d=vSub(b,a),l=vLen(d);if(l>.01)draw(M_rod,mM(mT(...a),mAlignY(d),mS(r,l,r)),o);};
function a5Rope(a,b,sag=.3,n=5,r=.018){let p=a;for(let i=1;i<=n;i++){const u=i/n,q=vLerp(a,b,u);q[1]-=sin(u*PI)*sag;a5Rod(p,q,r);p=q;}}
// ---------------------------------------------------------------- scenes: whatever happens inside, control comes back
function a5Free(){a4shotEnd();S.frozen=false;S.seated=false;S.kneel=false;S.fpPose=null;S.focus=null;CAM.roll=0;const f=$('fade');if(f.style.opacity!=='0'){f.style.transitionDuration='600ms';f.style.opacity=0;}$('lids').style.display='none';if(S.mode!=='credits')S.mode='play';A5.talk=0;}
function a5Fail(){A5.busy=null;A5.hudFn=null;a5Free();}
async function a5Scene(name,fn,after){if(A5.busy)return false;const me=A5.busy={name,idle:0};A5.trail.length=0;S.mode='talk';S.crouch=false;P.vx=P.vz=0;let ok=true;
  try{await fn();}catch(e){ok=false;console.error('Акт V, сцена «'+name+'»',e);}
  if(A5.busy===me){A5.busy=null;a5Free();if(after)try{after();}catch(e){console.error('Акт V, после сцены «'+name+'»',e);}}return ok;}
function a5Guard(dt){if(S.pause||S.mode==='credits')return;const w=waits.length||sub;
  if(A5.busy){A5.busy.idle=w?0:A5.busy.idle+dt;if(A5.busy.idle>9){console.warn('Акт V: сцена «'+A5.busy.name+'» отпущена');const b=A5.busy;a5Fail();if(A5.fix[b.name])A5.fix[b.name]();}}
  else if(S.mode==='play'&&S.frozen&&!A5.hold&&!BT.go&&!LAB.turn){S.frozen=false;}
  else if(S.mode==='talk'&&!w){A5.talk+=dt;if(A5.talk>6)a5Free();}else A5.talk=0;}
A5.fix={};   // name → what must be true after the scene even if it broke
const E_=(t,v)=>say(HERO,t,v||VO.hero),Eps=t=>say(HERO,'(про себя) '+t,VO.hero),B_=t=>say(BD,t,VO.doc),W_=t=>say(WTR,t,WV),Sh_=t=>{tone(38,2.6,{type:'sawtooth',vol:.09,lp:140,att:.5,to:31});return say('Шёпот',t,SHV);};
const qE=t=>qSay([[HERO,'(про себя) '+t,VO.hero]]);
const a5Once=(k,c,f)=>{if(!A5.ev[k]&&c){A5.ev[k]=1;f();return true;}return false;};
// two people in frame: over the shoulder of one, at the face of the other; the distance and the height come from where they stand
function a5Face(n,o={}){const y=()=>a5NpcY(n)+1.56*(n.ch.kz||1)+(o.up||0);a4shot(()=>[P.x+(o.sx||0),(P.eyeOffset||0)+1.6,P.z+(o.sz||0)],()=>[n.x,y(),n.z],{d:o.d||7,fov:o.fov||.82,fv:o.fv,sh:.12,soft:1});}
function a5Two(a,b,o={}){const s=o.side||1,mx=(a.x+b.x)/2,mz=(a.z+b.z)/2,dx=b.x-a.x,dz=b.z-a.z,l=hypot(dx,dz)||1,D=o.dist||max(2.4,l*1.1);a4shot([mx+dz/l*D*s,(o.y||1.6)+(o.base||0),mz-dx/l*D*s],()=>[(a.x+b.x)/2,(o.ty||1.35)+(o.base||0),(a.z+b.z)/2],{d:o.d||9,fov:o.fov||.95,fv:o.fv,sh:.12,e2:o.e2});}
const heroN={get x(){return P.x;},get z(){return P.z;}};
// ---------------------------------------------------------------- skies: a dome of vertex colours with clouds, one per episode; the light eases from one state to the next
const SKY={
 dawnless:{top:[.035,.06,.075],mid:[.09,.135,.15],hor:[.16,.2,.2],cl:[.03,.05,.06],gl:[.42,.2,.1],ga:2.2,k:.9,seed:3},
 green:{top:[.02,.05,.06],mid:[.05,.13,.13],hor:[.11,.23,.2],cl:[.02,.045,.05],gl:[.12,.5,.36],ga:0,k:.8,seed:9},
 night:{top:[.02,.035,.06],mid:[.05,.085,.12],hor:[.12,.17,.19],cl:[.03,.045,.06],gl:[.5,.52,.44],ga:.4,k:1,seed:15},
 abyss:{top:[.03,.065,.07],mid:[.075,.16,.155],hor:[.2,.34,.29],cl:[.02,.05,.05],gl:[.2,.62,.45],ga:0,k:1,seed:21},
 last:{top:[.03,.02,.03],mid:[.08,.07,.075],hor:[.24,.2,.15],cl:[.03,.03,.035],gl:[.65,.3,.16],ga:0,k:1,seed:27},
 morning:{top:[.24,.36,.46],mid:[.48,.56,.6],hor:[.74,.66,.54],cl:[.4,.43,.46],gl:[.55,.42,.24],ga:1.35,k:.7,seed:33}};
const M_sky={};
function a5SkyMesh(k){if(M_sky[k])return M_sky[k];const s=SKY[k],g=new Geo(0),nx=72,ny=26,Pp=[],Cc=[];
  for(let j=0;j<=ny;j++){const e=-.12+(j/ny)**1.35*(PI/2+.12);for(let i=0;i<=nx;i++){const a=i/nx*2*PI,d=[cos(e)*sin(a),sin(e),cos(e)*cos(a)],u=clamp(sin(e),0,1);let c=u<.28?vLerp(s.hor,s.mid,sstep(0,.28,u)):vLerp(s.mid,s.top,sstep(.28,.95,u));
      const q=1/(d[1]+.22),n=(x,y)=>{const w=sstep(.9,1,i/nx);return lerp(fbm(x,y),fbm(d[0]*q*1.7+s.seed,d[2]*q*1.7+s.seed),1);},f=n(0,0),f2=fbm(d[0]*q*4.1+s.seed*2,d[2]*q*4.1);
      const cl=sstep(.44,.66,f*.75+f2*.25)*sstep(-.02,.12,d[1])*s.k;c=vLerp(c,s.cl,cl*.75);const da=wrapA(a-s.ga),gl=exp(-da*da*2.2)*exp(-max(0,u)*7);c=vAdd(c,vSc(s.gl,gl*.55*(1-cl*.35)));
      Pp.push(vSc(d,380));Cc.push([c[0],c[1],c[2],1]);}}
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=j*(nx+1)+i,b=a+nx+1;for(const v of[a,b+1,b,a,a+1,b+1])g.vert(Pp[v],vSc(Pp[v],-1/380),Cc[v],[0,0,0]);}
  return M_sky[k]=mesh(g,true);}
// the state of the air. d: metres to the fog, mn: least fog, den/top: the mist
const AIR={
 quay:{sky:'dawnless',fog:[.17,.195,.195],d:56,mn:.04,h:.08,amb:[.55,.58,.59],sun:[.6,.47,.36],den:.5,top:2.6,col:[.34,.36,.35],max:80,storm:.22,glow:.12,chop:.6,day:.35},
 church:{sky:'dawnless',fog:[.17,.195,.195],d:52,mn:.04,h:.09,amb:[.55,.58,.59],sun:[.6,.47,.36],den:.6,top:2.4,col:[.34,.36,.35],max:80,storm:.16,glow:.1,chop:.45,day:.35},
 walter:{sky:'night',fog:[.1,.14,.16],d:40,mn:.04,h:.1,amb:[.45,.52,.57],sun:[.38,.44,.5],den:.85,top:2.8,col:[.34,.4,.4],max:70,storm:.1,glow:.05,chop:.35,day:.3},
 flood:{sky:'green',fog:[.095,.195,.18],d:46,mn:.03,h:.07,amb:[.42,.55,.54],sun:[.34,.5,.45],den:.55,top:2.8,col:[.22,.36,.33],max:80,storm:.42,glow:.13,chop:.75,day:.15},
 hill:{sky:'green',fog:[.085,.2,.175],d:38,mn:.04,h:.07,amb:[.4,.54,.52],sun:[.3,.48,.43],den:.8,top:3,col:[.18,.36,.32],max:70,storm:.5,glow:.36,chop:.8,day:.1},
 room:{sky:null,fog:[.03,.05,.05],d:26,mn:0,h:.03,amb:[.4,.47,.46],sun:[.2,.28,.27],den:.25,top:2,col:[.2,.26,.26],max:40,storm:.2,glow:.18,chop:.3,day:.12},
 lab:{sky:null,fog:[.045,.03,.026],d:26,mn:0,h:.03,amb:[.5,.45,.43],sun:[.24,.2,.18],den:.45,top:2.6,col:[.3,.24,.22],max:40,storm:0,glow:1,chop:.35,day:.05},
 boat:{sky:'night',fog:[.1,.145,.165],d:74,mn:.03,h:.05,amb:[.47,.54,.6],sun:[.46,.52,.6],den:.4,top:7.4,col:[.32,.4,.44],max:100,storm:.06,glow:0,chop:.5,day:.45},
 bell:{sky:'night',fog:[.09,.13,.15],d:62,mn:.0,h:.03,amb:[.34,.39,.43],sun:[.36,.4,.46],den:.3,top:3,col:[.26,.33,.36],max:60,storm:.12,glow:.08,chop:.5,day:.3},
 road:{sky:'abyss',fog:[.12,.225,.195],d:130,mn:.01,h:.012,amb:[.56,.68,.63],sun:[.55,.72,.62],den:.24,top:3,col:[.2,.34,.3],max:100,storm:0,glow:.2,chop:.4,day:.25},
 deep:{sky:'abyss',fog:[.085,.18,.155],d:150,mn:.01,h:.012,amb:[.48,.62,.56],sun:[.44,.64,.54],den:.28,top:4,col:[.14,.3,.25],max:110,storm:0,glow:.55,chop:.6,day:.15},
 last:{sky:'last',fog:[.17,.15,.12],d:230,mn:.0,h:.008,amb:[.5,.5,.47],sun:[.64,.5,.38],den:.3,top:5,col:[.28,.25,.2],max:120,storm:0,glow:.5,chop:1.2,day:.25},
 silence:{sky:'night',fog:[.1,.13,.15],d:230,mn:.0,h:.01,amb:[.4,.45,.48],sun:[.36,.42,.46],den:.12,top:4,col:[.3,.36,.38],max:120,storm:0,glow:0,chop:.2,day:.5},
 morning:{sky:'morning',fog:[.42,.4,.36],d:260,mn:.0,h:.02,amb:[.6,.62,.64],sun:[.72,.58,.4],den:.22,top:3.4,col:[.42,.4,.36],max:110,storm:0,glow:0,chop:.18,day:1}};
const AT={key:null,cur:null,sky:null,prev:null,k:1};
function a5Air(key,now){AT.key=key;if(now||!AT.cur){AT.cur=JSON.parse(JSON.stringify(AIR[key]));AT.sky=AIR[key].sky;AT.prev=null;AT.k=1;}else if(AIR[key].sky!==AT.sky){AT.prev=AT.sky;AT.sky=AIR[key].sky;AT.k=0;}}
function a5Atmo(M){if(!AT.cur)a5Air(AT.key||'quay',true);const c=AT.cur,t=AIR[AT.key],k=1-exp(-(R.fxDt||.016)*.7);for(const n in t){if(n==='sky')continue;if(Array.isArray(t[n]))for(let i=0;i<3;i++)c[n][i]+=(t[n][i]-c[n][i])*k;else c[n]+=(t[n]-c[n])*k;}
  AT.k=min(1,AT.k+(R.fxDt||.016)*.22);R.fog=c.fog.slice();R.fogD=S.fogK/c.d;R.fogMin=c.mn*S.fogK;R.fogH=c.h;R.amb=c.amb.slice();R.sunC=c.sun.slice();M.den=c.den*S.fogK;M.top=c.top;M.col=c.col.slice();M.maxD=c.max;
  const br=.5+.5*sin(S.t*.9);A5.glow=c.glow*(.75+.25*br);A5.chop=c.chop;R.fl=[A5.flow*1.2,A5.glow,A5.chop,c.day];if(A5.atmo)A5.atmo(M,c);
  for(let i=0;i<8;i++){const r=RNG[i],o=i*4;R.rg[o]=r[0];R.rg[o+1]=r[1];R.rg[o+2]=r[2];R.rg[o+3]=r[3]*max(0,1-r[2]/3.2);}}
function a5SkyDraw(){if(!AT.sky&&!AT.prev)return;const E=CAM.eye,m=mT(E[0],-14,E[2]);if(AT.prev&&AT.k<1){draw(a5SkyMesh(AT.prev),m,0);R.items[R.items.length-1].nodepth=1;if(AT.sky)draw(a5SkyMesh(AT.sky),m,0,max(.004,AT.k*.995));}else if(AT.sky){draw(a5SkyMesh(AT.sky),m,0);R.items[R.items.length-1].nodepth=1;}}
// ---------------------------------------------------------------- sound: two long-lived loops (the pull of the water, the deep drone) and rare events on timers
let A5A=null;
function a5AudioInit(){if(A5A||!AU.ctx)return;const c=AU.ctx,mk=(type,f,q)=>{const s=c.createBufferSource();s.buffer=AU.nb;s.loop=true;const fl=c.createBiquadFilter();fl.type=type;fl.frequency.value=f;fl.Q.value=q;const g=c.createGain();g.gain.value=0;s.connect(fl);fl.connect(g);g.connect(AU.sfx);s.start();return{s,fl,g};};
  const o=c.createOscillator(),o2=c.createOscillator(),g=c.createGain(),lp=c.createBiquadFilter();o.type='sawtooth';o2.type='sine';o.frequency.value=33;o2.frequency.value=49.6;lp.type='lowpass';lp.frequency.value=130;g.gain.value=0;o.connect(lp);o2.connect(lp);lp.connect(g);g.connect(AU.sfx);o.start();o2.start();
  A5A={flow:mk('bandpass',420,.6),low:mk('lowpass',130,.7),drone:{g,lp,o}};}
function a5AudioStop(){if(!A5A)return;const t=AU.ctx.currentTime;for(const k in A5A)A5A[k].g.gain.setTargetAtTime(0,t,.6);}
A5.mix={flow:.1,low:.12,drone:.0};
function a5Snd(dt){if(S.mode==='credits')return;a5AudioInit();const s=A5.snd,tick=(k,a,b,f)=>{if(s[k]==null)s[k]=rr(a,b);s[k]-=dt;if(s[k]<=0){s[k]=rr(a,b);f();}},M=A5.mix;
  if(A5A){s.m=(s.m||0)-dt;if(s.m<=0){s.m=.25;const t=AU.ctx.currentTime,sp=hypot(A5.cx,A5.cz);A5A.flow.g.gain.setTargetAtTime(M.flow*(A5.dep>.1?1:.6)+min(.14,sp*.05),t,.5);A5A.flow.fl.frequency.setTargetAtTime(380+sp*160,t,.6);A5A.low.g.gain.setTargetAtTime(M.low,t,.8);A5A.drone.g.gain.setTargetAtTime(M.drone,t,1.2);}}
  const p=AT.key;if(p==='quay'||p==='church'||p==='flood'||p==='hill'){tick('gr',7,15,()=>{SFX4.groan(rr(2,3.4));if(Math.random()<.5)SFX.creak();});tick('far',9,19,()=>{noise(1.6,{f:360,to:80,vol:.1,att:.05,delay:.1});tone(46,1.4,{vol:.12,to:30});});}   // the town giving way, far off
  if(p==='flood'||p==='hill')tick('hum',5,9,()=>tone(rr(150,210),3.4,{type:'sine',vol:.022,to:rr(120,170),att:1.2,lp:500}));
  if(p==='room'||p==='lab')tick('drip',.9,2.6,()=>SFX4.drip());
  if(p==='road'||p==='deep'){tick('stone',6,13,()=>{tone(rr(52,76),3.8,{type:'triangle',vol:.05,to:rr(40,52),att:1.3,lp:240});noise(2.4,{f:180,to:70,vol:.07,att:.8});});tick('wind',5,8,()=>noise(3.6,{f:520,to:240,type:'bandpass',q:4,vol:.035,att:1.4}));}
  if(p==='morning'){tick('gull',5,12,()=>{const f=rr(900,1250);for(let i=0;i<3;i++)tone(f*(1-i*.06),.22,{type:'triangle',vol:.018,to:f*.72,delay:i*.3,att:.05,lp:2600});});tick('fire',.3,.8,()=>SFX.crackle(.35));tick('surf',4,6,()=>noise(3.4,{f:500,to:160,vol:.035,att:1.4}));}}
// the Sleeper's own voice: a slow beat under hearing, stone dragged under water, a breath of the whole sea
const SFX5={breath(k=1){noise(5,{f:90,to:340,vol:.34*k,att:2.4});noise(4.6,{f:260,to:60,vol:.3*k,att:.4,delay:4.4});tone(27,8,{type:'sawtooth',vol:.32*k,lp:90,att:2.6,to:22});},
  gaze(){tone(41,4.4,{type:'sawtooth',vol:.4,lp:170,att:1.2,to:36});tone(61.5,4,{type:'sine',vol:.16,att:1.4,to:55});tone(1180,3.2,{type:'sine',vol:.012,att:1.4,to:1120});},
  give(){tone(196,2.6,{type:'sine',vol:.09,att:.5,to:98});tone(294,2.2,{type:'sine',vol:.05,att:.7,to:147});noise(1.6,{f:1200,to:200,vol:.05,att:.5});},
  toll(d=1,v=1){const k=v*clamp(1.15-d*.0065,.18,1);tone(164,4.2,{type:'sine',vol:.17*k,att:.008,to:161});tone(164*2.76,2.6,{type:'sine',vol:.06*k,att:.006});tone(164*1.5,3.4,{type:'sine',vol:.05*k,att:.01});tone(82,3.6,{type:'sine',vol:.08*k,att:.02});if(d<14)noise(.08,{f:2600,type:'bandpass',q:2,vol:.12*k});},
  valve(){tone(rr(320,420),.35,{type:'sawtooth',vol:.05,to:rr(230,280),lp:1500});noise(.3,{f:1900,type:'bandpass',q:5,vol:.05});},
  steam(v=1){noise(1.8,{f:3600,to:1700,type:'highpass',vol:.13*v,att:.05});},
  surge(){noise(5,{f:300,to:900,vol:.5,att:2.6});noise(3,{f:1800,to:300,vol:.4,att:.2,delay:2.7});tone(34,5,{type:'sawtooth',vol:.35,lp:110,att:1.6});}};
// ---------------------------------------------------------------- per-frame hooks
function act5Tick(dt){if(!A5.on||S.mode==='credits')return;A5.t+=dt;STORM.k+=(AIR[AT.key||'quay'].storm*(a5Away()&&S.inside!=='a5bell'?0:1)-STORM.k)*min(1,dt*.6);
  A5.wl+=clamp(A5.wt-A5.wl,-A5.wr*dt,A5.wr*dt);A5.rw+=clamp(A5.rt-A5.rw,-A5.rr*dt,A5.rr*dt);for(const r of RNG)r[2]+=dt;
  A5.k5=(A5.k5||0)+dt;if(S.mode==='play'){const T=A5.trail,l=T[T.length-1];if(!l||hypot(l[0]-P.x,l[1]-P.z)>.5){T.push([P.x,P.z]);if(T.length>90)T.shift();}}
  else{A5.cx=A5.cz=0;if(!A5.keepY&&!DEV.fly){const wl=a5WL(),f=a5Floor(P.x,P.z,A5.fy+.62+(A5.swim?1.4:0)),t=wl-f>1.36?wl-1.4:f;A5.fy+=(t-A5.fy)*min(1,dt*6);P.eyeOffset=A5.fy;}}
  a5FloatStep(dt);a5HingeStep(dt);a5NpcStep(dt);a5Guard(dt);a5Snd(dt);if(A5.tick)A5.tick(dt);}
function act5Play(dt){if(!A5.on)return;if(A5.play)A5.play(dt);}
function drawAct5(){if(!A5.on)return;const t=S.t;a5SkyDraw();a5WaterMeshes();const r=S.inside&&A5R[S.inside];
  if(r){if(!r.m&&r.build)r.build();if(r.m)for(const m of[].concat(r.m))draw(m,null,.02);if(r.draw)r.draw(t);}else if(!S.inside&&A5.town)A5.town(t);
  a5FloatDraw();a5HingeDraw();a5NpcDraw();if(S.inside==='a5hill'){if(A5.wire)HWALT.wire5();if(HIL.hero){const w=HIL.hero===2;drawChar(CH.hero,P.x,A5.fy+.1,P.z,P.rot,{sit:1,aR:w?-1.2:-.95,aL:w?-.6:-.95,eR:w?.5:.95,eL:.95,cR:w?.15:.8,cL:.8,aRz:0,who:heroN,hw:HIL.hw||(HIL.hw=[]),look:0,hunch:HIL.hero===3?.15:0});}}
  if(!S.inside){draw(M_tide,mT(0,A5.wl,0),0,lerp(.55,.93,sstep(.2,1.1,A5.wl)),7);}
  else if(r&&r.pool&&A5.rw>.01){const q=r.pool;draw(M_a5pool,mM(mT((q[0]+q[2])/2,A5.rw,(q[1]+q[3])/2),mS(q[2]-q[0],1,q[3]-q[1])),0,lerp(.55,.9,sstep(.2,1.1,A5.rw)),7);}}
function act5Hud(c,w,h){if(!A5.on||S.mode==='credits')return;if(A5.hudFn)A5.hudFn(c,w,h);giveHud(c,w,h);
  if(A5.rec&&!HIL.rec&&S.mode==='play'){c.save();c.font='15px Georgia';c.textAlign='left';c.shadowColor='#000';c.shadowBlur=4;c.fillStyle='#e8e2d0';c.globalAlpha=.8;c.fillText('REC',38,33);c.fillStyle='#ff4a3a';c.globalAlpha=(S.t%1.6)<.9?1:.25;c.beginPath();c.arc(27,28,5,0,6.3);c.fill();c.restore();}
  if(S.mode==='play'&&!S.pause&&A5.bar){const b=A5.bar,x=w/2-90,y=h*.64;c.fillStyle='rgba(8,16,17,.62)';c.fillRect(x-3,y-3,186,14);c.fillStyle=b.col||'#7fd6c8';c.fillRect(x,y,180*clamp(b.v,0,1),8);c.font='15px Georgia';c.textAlign='center';c.fillStyle='#e6dcc2';c.fillText(b.t,w/2,y-10);}}
function act5Respawn(){if(!A5.on)return;A5.busy=null;S.hp=100;if(A5.respawn)A5.respawn();}
// a chapter card without a new screen: the line fades in over the picture and goes away by itself
let a5card=0;function a5Card(t,s){const c=$('chap');c.innerHTML='<div style="background:none"><small>Акт V · Последний прилив</small><i style="font-size:34px">'+t+'</i>'+(s?'<em style="display:block;margin-top:10px;font-size:18px;opacity:.75">'+s+'</em>':'')+'</div>';c.style.background='none';c.style.opacity=.92;const id=++a5card;wait(3.6).then(()=>{if(id===a5card){c.style.opacity=0;wait(1.6).then(()=>{if(id===a5card){c.style.background='';c.innerHTML=CHAP_HTML;}});}});}
const a5Note=(o)=>()=>{openNote(o.t,o.b);if(!A5.ev['n_'+o.t]){A5.ev['n_'+o.t]=1;S.noteCb=async()=>{addNote(o.note);if(o.then)await o.then();};}};
async function a5Room(room,x,z,rot,o={}){if(!o.black)await fade(1,o.ms||420);S.inside=room;P.x=x;P.z=z;P.rot=rot;CAM.pitch=0;A5.ride=null;A5.bound=o.bound||null;if(o.air)a5Air(o.air,true);if(o.y!=null)A5.snapY=o.y+.1;if(o.set)o.set();S.camFn=null;CAM.fp=false;camSnap();if(!o.stay)await fade(0,o.ms||520);}
