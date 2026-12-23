// ================= ANIMATION: pose continuity, falls, door and stair transitions =================
// drawChar() is told a pose every frame and used to show exactly that pose, so a switch (standing → lying, arm down → arm up,
// walking → stopped) happened in one frame. Here every drawChar call is matched to the same person's state from the previous
// frames (p.who — the game object — or else the nearest unclaimed state of the same rig within 1.6 m), and each joint is driven
// toward the requested pose by a critically damped spring. Lying down and getting up are played as falls whose style comes
// from p.fall: 'push' (shoved: stumbles back, arms windmilling, then goes over), 'shot' (thrown back off the feet),
// 'hit' (a heavy blow), 'collapse' (default: the knees give, then the body tips over). p.fallDir is the world direction of the
// push — the body ends up lying along it. A person who vanishes for a few frames or jumps more than 2.5 m starts fresh (no blend).
const PZ={L:[],fr:0,t:0,dt:.016,wm:new WeakMap()};
function poseFrame(){PZ.dt=clamp(S.t-PZ.t,0,.05);PZ.t=S.t;PZ.fr++;if(PZ.fr%60===0)PZ.L=PZ.L.filter(s=>PZ.fr-s.fr<120);}
const wrapA=a=>((a+PI)%(2*PI)+2*PI)%(2*PI)-PI;
// critically damped spring on s[k] toward v (w = stiffness, 1/s); a fresh state takes the target at once
function spr(s,k,v,w,dt){let x=s[k];if(x==null||s.snap){s[k]=v;s['v'+k]=0;return v;}let u=s['v'+k]||0;const n=Math.ceil(dt/.012)||1,h=dt/n;
  for(let i=0;i<n;i++){u+=(w*w*(v-x)-2*w*u)*h;x+=u*h;}s[k]=x;s['v'+k]=u;return x;}
function poseSt(ch,x,z,p){const fr=PZ.fr;let s=null;
  if(p.who){s=PZ.wm.get(p.who);if(!s||s.ch!==ch){s={ch,x,z,fr:-99};PZ.wm.set(p.who,s);}}
  else{let bd=1.6;for(const q of PZ.L)if(q.ch===ch&&q.fr!==fr){const d=hypot(q.x-x,q.z-z);if(d<bd){bd=d;s=q;}}if(!s){s={ch,x,z,fr:-99};PZ.L.push(s);}}
  const gap=fr-s.fr>8||hypot(s.x-x,s.z-z)>2.5;if(gap)for(const k in s)if(k!=='ch')delete s[k];
  s.snap=gap;s.fr=fr;s.x=x;s.z=z;return s;}
const FALLT={collapse:.95,push:1.25,shot:.62,hit:.8,rise:1.15};
function poseAnim(ch,x,y,z,rot,p){const st=poseSt(ch,x,z,p),dt=PZ.dt,want=p.lie?1:0;
  if(p.lieK!=null){st.lie=p.lieK>.5?1:0;st.F=null;}
  else if(st.lie==null)st.lie=want;   // first sight: no transition
  else if(want!==st.lie){st.lie=want;st.F={k:want?(FALLT[p.fall]?p.fall:'collapse'):'rise',t:0,sl0:st.sl||0,ph0:p.ph||0};if(want)st.ly=p.fallDir!=null?p.fallDir+PI:null;}
  if(!st.lie&&!st.F)st.ly=null;
  const A={st,dt,x,y,z,rot,mv:0,ph:p.ph||0,cr:0,si:0,lk:0,th:0,lift:0,sl:0,dy:0,lean:0,hp:0,fl:0,fa:[0,0],fe:.2,fz:0,fc:.4,wA:16};
  const rT=st.ly!=null?st.ly:rot;A.rot=spr(st,'r',st.r==null?rT:st.r+wrapA(rT-st.r),st.F?12:9,dt);
  let mvT=p.mv||0,cr=spr(st,'cr',+p.crouch||0,9,dt),si=spr(st,'si',p.sit?1:0,7,dt),lk=p.lieK!=null?p.lieK:st.lie,th=lk*PI/2,lift=.22*lk,sl=st.sl||0;
  A.turn=clamp(wrapA(rT-A.rot),-.8,.8)*(1-lk);
  const sway=.034*sin(A.ph+ch.sd*.13)*mvT*(1-si)*(1-lk);
  A.x+=cos(rot)*sway;A.z-=sin(rot)*sway;
  const F=st.F;
  if(F){F.t+=dt;const T=FALLT[F.k],u=min(1,F.t/T),k=F.k;mvT=0;A.wA=k==='shot'||k==='hit'?20:12;
    if(k==='rise'){const e=eas(u);th=PI/2*(1-e);lift=.22*(1-e);sl=F.sl0*(1-e);cr=max(cr,.85*sin(PI*min(1,u*1.1)));
      A.fl=sin(PI*u)*.8;A.fa=[-.5,-.4];A.fe=.6;A.fz=.3;A.fc=.3;A.hp=.3*sin(PI*u);}
    else{let v;
      if(k==='collapse'){v=clamp((u-.22)/.78,0,1);cr=max(cr,.75*sstep(0,.3,u)*(1-sstep(.55,1,u)));sl=F.sl0;A.lean=-.1*v;
        A.fl=.7*sstep(0,.2,u);A.fa=[.15,.25];A.fe=.35;A.fz=.15;A.fc=.35;A.hp=.4*sstep(0,.3,u);}
      else if(k==='push'){const q=min(1,u/.4);v=clamp((u-.33)/.67,0,1);sl=F.sl0+.55*(1-(1-q)*(1-q))+.3*v;A.lean=-.35*q*(1-v);
        mvT=1-sstep(.3,.45,u);A.ph=F.ph0+q*2*PI;cr=max(cr,.45*sin(PI*v));A.fl=1-sstep(.8,1,u)*.6;
        A.fa=[-2.3+sin(F.t*16)*.6*(1-v*.6),-2.0+sin(F.t*16+2.2)*.6*(1-v*.6)];A.fe=.3;A.fz=.5;A.fc=.6;A.hp=.3*sin(PI*v);}
      else{const S_=k==='shot'?1.25:.45;v=min(1,Math.pow(u,1.25));sl=F.sl0+S_*(1-(1-u)*(1-u));   // shot / hit: thrown back off the feet
        A.lean=-.55*exp(-F.t*9);A.hp=.6*exp(-F.t*7);A.fl=1-sstep(.75,1.4,F.t/T);A.fa=k==='shot'?[-2.4,-2.1]:[-1.6,-1.2];A.fe=.15;A.fz=.8;A.fc=.2;
        A.dy=(k==='shot'?.16:.06)*sin(PI*u);}
      th=PI/2*v*v;lift=.22*v;if(k==='shot'||k==='hit'){th=PI/2*v;lift=.22*v;}
      if(u>=1){if(!F.hit){F.hit=1;const bx=x-sin(A.rot)*(sl+.9),bz=z-cos(A.rot)*(sl+.9);dust(bx,.05,bz,6,.8);
          if(hypot(bx-P.x,bz-P.z)<25){noise(.22,{f:260,type:'lowpass',vol:.2,to:80});tone(70,.25,{vol:.22,to:40});}}
        const b=clamp((F.t-T)/.3,0,1);th=PI/2-.09*sin(PI*b)*(1-b);lift=.22+.03*sin(PI*b);}}
    if(F.t>=T+(k==='rise'?0:.3)){st.F=null;st.sl=k==='rise'?0:sl;}}
  else if(!st.lie)st.sl=sl=0;
  // falling from a height (the window sill): the body drops to the floor
  if(st.lie&&y>0){st.yk=min(1,(st.yk||0)+dt*2.4);A.y=y*(1-st.yk*st.yk);}else st.yk=0;
  if(F&&F.k==='push'&&mvT>0){st.mv=mvT;st.vmv=0;A.mv=mvT;}else A.mv=spr(st,'mv',mvT,8,dt);
  if(sl>0&&hitAt(x-sin(A.rot)*sl,z-cos(A.rot)*sl,.22)){
    while(sl>0&&hitAt(x-sin(A.rot)*sl,z-cos(A.rot)*sl,.22))sl=max(0,sl-.05);
  }
  Object.assign(A,{cr,si,lk:th/(PI/2),th,lift,sl});return A;}

// --- first-person hands: the hand target (in the camera's own axes) and the finger curl ease toward the requested pose
const FPS={};
function fpSmooth(s,sp,tip,r,up,f,curl){const st=FPS[s]||(FPS[s]={}),d=vSub(tip,sp),dt=PZ.dt;st.snap=st.fr==null||PZ.fr-st.fr>8;st.fr=PZ.fr;
  const a=spr(st,'r',vDot(d,r),26,dt),b=spr(st,'u',vDot(d,up),26,dt),c=spr(st,'f',vDot(d,f),26,dt);
  return[vAdd(sp,vAdd(vAdd(vSc(r,a),vSc(up,b)),vSc(f,c))),spr(st,'c',curl,18,dt)];}

// --- opening a front door: the hand reaches for it, the leaf swings open on its hinge, the camera steps into the doorway
const DOORA={d:null,t0:0,cf:null,rate:5};
const M_leaf=(()=>{const g=new Geo(.02);if(g.at(mM(mT(.5,0,0),mS(.83,1.04,1)),()=>g.model('door')))return mesh(g);g.bx(.5,0,0,.98,1.98,.07,H('#4a3426'));g.bx(.5,.02,.04,.86,.05,.02,H('#3a281c'));g.bx(.5,1.9,.04,.86,.05,.02,H('#3a281c'));
  g.bx(.86,.95,.055,.05,.05,.05,H('#b08d3c'));return mesh(g);})();
const M_doorGap=(()=>{const g=new Geo(0);g.bx(0,0,0,1.02,2.02,.5,H('#060505'));return mesh(g);})();
const doorK=()=>DOORA.d?clamp((S.t-DOORA.t0)/1.05,0,1):0;
async function doorOpen(d){if(!d||!d.n||d.n[1]!==1||S.fast)return false;
  const e0=[CAM.eye[0],CAM.eye[1],CAM.eye[2]],g0=[CAM.tgt[0],CAM.tgt[1],CAM.tgt[2]],fr=[d.x+d.n[0]*.55,1.6,d.z+d.n[1]*.55],c=[d.x,1.25,d.z],far=[d.x-d.n[0]*4,1.35,d.z-d.n[1]*4];
  Object.assign(DOORA,{d,t0:S.t,cf:S.camFn,rate:CAM.rate});S.fpPose='palm';CAM.rate=9;let snd=0;
  S.camFn=()=>{const k=doorK(),m=eas(k*1.7);CAM.ge=vLerp(e0,fr,eas((k-.3)/.7)*.85+m*.15);CAM.gt=vLerp(vLerp(g0,c,m),far,sstep(.45,1,k));S.fpPlay=true;CAM.fov=1.15;
    if(!snd&&k>.22){snd=1;SFX.door();}};
  await wait(.8);return true;}
function doorDone(){if(!DOORA.d)return;S.camFn=DOORA.cf;CAM.rate=DOORA.rate;DOORA.d=null;S.fpPose=null;}
function doorDraw(){const d=DOORA.d;if(!d||S.inside)return;const k=doorK(),R_=mM(mT(d.x-d.n[0]*.14,0,d.z-d.n[1]*.14),mRy(atan2(d.n[0],d.n[1])));
  draw(M_doorGap,R_,0);const a=1.75*eas(sstep(.2,.85,k));draw(M_leaf,mM(R_,mT(-.5,0,.26),mRy(-a)),.03);
  if(k>.3)light(d.x-d.n[0]*1.2,1.4,d.z-d.n[1]*1.2,3.5*sstep(.3,.7,k),[.9,.7,.45]);}

// --- going down / up a flight of stairs: the camera walks onto the first step and then rides the treads one by one
// (step-sound per tread, a slight dip of the head on each landing). o: {x, z0 (first tread edge), dz (per tread, signed),
// dy (per tread, signed), n, T (s)}. Resolves (with the function that gives the camera back) when the fade can start.
async function stairWalk(o){if(S.fast)return()=>{};const e0=[CAM.eye[0],CAM.eye[1],CAM.eye[2]],y0=e0[1],cf=S.camFn,rate=CAM.rate,t0=S.t,T=o.T||2;let last=-1;
  const top=[o.x,y0,o.z0-Math.sign(o.dz)*.25];CAM.rate=10;
  S.camFn=()=>{const u=clamp((S.t-t0)/T,0,1),w=eas(u/.2),s=clamp((u-.2)/.8,0,1)*o.n,i=min(floor(s),o.n-1),f=s-i,on=u>.2;
    if(on&&i!==last){last=i;SFX.step();}
    const ex=lerp(e0[0],o.x,w),ez=on?top[2]+o.dz*s:lerp(e0[2],top[2],w),ey=y0+(on?o.dy*(i+sstep(.15,.75,f))-.05*sin(PI*f):0);
    CAM.ge=[ex,ey,ez];CAM.gt=[ex,ey+(o.dy<0?-1.3:.9)*sstep(0,.3,u),ez+Math.sign(o.dz)*4];S.fpPlay=true;CAM.fov=1.15;};
  await wait(T*.85);return()=>{S.camFn=cf;CAM.rate=rate;};}

// ================= LIFE: what people do with themselves between the poses the story asks for =================
// Added on top of poseAnim for anyone whose arms the story leaves free (p.aR / p.aL not given): weight goes from foot to foot,
// every few seconds a small habit is played (each person has their own few), hands talk while the mouth does and follow the
// stage direction in the subtitle («*крестится*», «*шёпотом*»), a listener nods, and everyone notices the hero coming close.
// A gesture: R / L = [shoulder pitch, elbow, inward turn, finger curl], hd = [yaw, pitch, tilt] of the head, ln = lean, sh = shake of the hands.
const IDLES={
 chin:{R:[-.78,2.1,.46,.95],L:[-.42,1.6,.52,.6],hd:[.1,.1,.08]}, rub:{R:[-.5,1.45,.5,.5],L:[-.5,1.5,.5,.5],sh:[.10,9],hd:[0,.12,0]},
 neck:{R:[-1.75,2.35,-.15,.5],hd:[-.25,.16,.14],sh:[.08,7]}, belt:{R:[.16,.95,-.34,.8],L:[.16,.95,-.34,.8],ln:-.03}, cough:{R:[-1.12,2.15,.46,1.3],hd:[.12,.24,0],ln:.16,jerk:1},
 far:{R:[-1.72,1.85,.12,.12],hd:[.5,-.06,0],scan:1}, cross:{R:[-.66,1.62,.72,.5],L:[-.6,1.72,.72,.5],ln:-.04}, wipe:{R:[-.36,1.0,.3,.4],L:[-.3,1.05,.3,.4],sh:[.14,6],hd:[0,.3,0]},
 look:{hd:[0,0,0],scan:1}, back:{R:[.5,.75,.42,.6],L:[.5,.8,.42,.6],ln:-.05}, brow:{R:[-1.5,2.2,.3,.35],hd:[.05,.14,.05],sh:[.10,5]}, collar:{R:[-.95,2.2,.4,.9],L:[-.85,2.2,.4,.9],hd:[0,.1,.05]}, hem:{R:[-.18,.42,.25,1.2],L:[-.15,.45,.25,1.2],sh:[.05,5],hd:[.1,.28,.1]}};
const IDLSET={m:[['belt','cough','look'],['cross','chin','look'],['neck','rub','far'],['back','look','cough'],['rub','brow','belt'],['chin','far','cross']],w:[['cross','look','collar'],['wipe','look','brow'],['collar','rub','look'],['cross','chin','look']],k:[['hem','look'],['neck','hem','far'],['back','look','hem']]};
const CUES=[[/шёпот|шепч|тихо|тише|понижа/,'whisper'],[/кашл|хрип/,'cough'],[/крест/,'crossSign'],[/оглядыв|оборачив|косит|озира/,'glance'],[/отвод|отворач|не смотрит|мимо/,'away'],[/качает голов/,'shake'],[/кива/,'nod'],[/смеётся|хихик|усмех|фырк|смешок/,'laugh'],[/стиск|сжима|кулак|рыч|громко/,'fist'],[/трёт|растира|переби/,'rub'],[/протяг|разжима|показыв|суёт/,'offer'],[/прижима|держится/,'chest'],[/пожима/,'shrug'],[/отступ|отшат|бледне/,'recoil'],[/вздых|молчит|пауза|осека/,'sigh']];
const CUEG={whisper:{R:[-1.0,2.05,.42,.15],ln:.15,hd:[0,.05,.1]},cough:IDLES.cough,crossSign:{R:[-1.2,2.0,.5,.7],hd:[0,.3,0],cross:1},glance:{hd:[0,0,0],scan:1.5},away:{hd:[.75,.16,0]},shake:{hd:[0,.06,0],no:1},nod:{hd:[0,.05,0],yes:1},laugh:{hd:[0,-.12,.05],jerk:.5,ln:-.05},fist:{R:[-.62,1.35,.12,1.4],L:[-.2,.5,0,1.4],ln:.08,hd:[0,.1,0]},
 rub:IDLES.rub,offer:{R:[-.92,.85,.12,.1],ln:.07},chest:{R:[-.62,1.95,.5,.3],L:[-.5,1.8,.5,.5],hd:[0,.14,0]},shrug:{R:[-.3,1.35,-.3,.1],L:[-.3,1.35,-.3,.1],hd:[0,-.04,.16]},recoil:{R:[-.75,1.5,-.05,.1],L:[-.65,1.4,-.05,.1],ln:-.16},sigh:{hd:[.1,.26,0],ln:.05}};
let cueSub=null,cueG=null;
function lifeCue(){if(sub!==cueSub){cueSub=sub;cueG=null;const m=sub&&sub.text&&sub.text.match(/\*([^*]+)\*/);if(m){const s=m[1].toLowerCase();for(const[r,k]of CUES)if(r.test(s)){cueG=CUEG[k];break;}}}return cueG;}
const lnz=(t,s)=>sin(t*1.31+s)*.5+sin(t*.73+s*2.3)*.5;   // slow smooth wander, −1..1
function lifePose(st,ch,p,A,talk,sd,x,z,rot){
  const o={hx:0,yaw:0,pit:0,tilt:0,tw:0,ln:0,R:null,L:null,w:null},t=S.t,d=hypot(x-P.x,z-P.z);if(ch===CH.hero||A.lk>.3||hypot(x-CAM.eye[0],z-CAM.eye[2])>26)return o;
  const free=!p.armed&&p.aR==null&&p.aL==null&&A.cr<.3&&!p.noLife,q=1-min(1,A.mv*2.5),h=abs(sin(sd*12.9898)*43758.5)%1,deep=/^deep/.test(ch.bn||''),cult=ch===CH.c||ch.leg===null;
  const dt=PZ.dt,bold=.7+.6*h;
  if(st.lt==null){st.lt=t+1+h*5;st.lg=null;st.near=0;st.rx=-9;}
  // weight from one leg to the other, slow and never in step with the neighbour
  if(!A.si&&!p.sit){const w=sin(t*(.23+.13*h)+sd*3);o.hx=.028*sstep(.12,.8,abs(w))*Math.sign(w)*q*(ch.kz||1);o.tilt-=o.hx*.9;}
  // the hero steps close: a start, a half turn of the shoulders; running at somebody makes him flinch
  const near=d<(P.running?3.4:2.2);if(near&&!st.near&&S.fpPlay&&!deep){st.rx=t;st.rk=P.running?1:.42;}st.near=near||d<3.2&&st.near;
  {const u=(t-st.rx)/1.5;if(u>=0&&u<1&&!talk){const k=st.rk*sin(PI*pow(u,.45))*q;o.ln-=.16*k;o.pit-=.12*k;if(free&&st.rk>.6){o.R=[-.8,1.5,0,.15];o.L=[-.7,1.45,0,.15];o.w=k;}}}
  if(d<4&&d>.3&&!cult){const a=clamp(wrapA(atan2(P.x-x,P.z-z)-rot),-1,1);o.tw=a*.28*q*(1-(d/4)*(d/4));}
  if(cult&&!talk)return o;
  let g=null,k=1;
  if(talk){const c=lifeCue(),T_=sub?sub.t:0;
    if(c&&T_<2.6){g=c;}
    else if(free&&!cult){   // the hands mark the beat of the sentence; how much depends on the person and on the punctuation
      const E=sub&&/!/.test(sub.text)?1.25:sub&&/…/.test(sub.text)?.55:.85,n=floor(t*(.52+.25*h)+sd),f=(t*(.52+.25*h)+sd)%1,s=abs(sin(n*78.233+sd)*4375.5)%1,b=E*bold*sin(PI*min(1,f*1.25)),open=s>.55,q2=sub&&/\?/.test(sub.text);
      o.R=s<.82?[-.16-.62*b,.45+(open?.75:1.15)*b,(open?-.22:.16)*b,q2?.05:.5-.35*b]:null;o.L=s>.5?[-.12-.5*b,.4+(open?.8:1)*b,(open?-.22:.14)*b,.4]:null;o.w=1;
      o.tilt+=.09*sin(n*2.4+sd)*E;o.pit+=.05*b;o.ln+=.05*b*E-(q2?.03:0);}
    if(g===null)return o;}
  else if(TK.on&&d<6&&TK.cur&&hypot(TK.cur.x-x,TK.cur.z-z)<5){o.pit+=.07*max(0,sin(t*2.1+sd))*max(0,sin(t*.37+sd*2));o.tilt+=.05*lnz(t,sd);return o;}   // listens to the other: a nod now and then
  else{if(!q||deep)return o;
    if(t>st.lt){if(st.lg){st.lg=null;st.lt=t+3+abs(sin(t+sd))*7*(1.3-h*.5);}else{const Q=IDLSET[ch.kz<.8?'k':ch.f?'w':'m'],L=Q[floor(h*97)%Q.length];st.li=((st.li||0)+1+floor(abs(sin(t*7+sd))*1.99))%L.length;st.lg=IDLES[L[st.li]];st.l0=t;st.lt=t+2.6+h*2.6+abs(sin(t*3))*1.8;}}
    g=st.lg;if(!g)return o;k=q;}
  const u=t-(st.l0||0);
  if(g.hd){o.yaw+=g.hd[0]*(h>.5?1:-1)*k;o.pit+=g.hd[1]*k;o.tilt+=g.hd[2]*k;}if(g.scan)o.yaw+=.62*g.scan*sin(t*1.1+sd)*k;if(g.no)o.yaw+=.3*sin(t*7);if(g.yes)o.pit+=.14*sin(t*7);
  o.ln+=(g.ln||0)*k;if(g.jerk)o.ln+=.05*g.jerk*max(0,sin(t*13))*max(0,sin(t*2.1));
  if(free&&(g.R||g.L)){const wob=g.sh?g.sh[0]*sin(t*g.sh[1]):0;o.w=k;if(g.R){o.R=[g.R[0]+wob,g.R[1]+wob*.4,g.R[2],g.R[3]];if(g.cross){const c=floor(t*2.2)%4;o.R[0]=[-1.5,-.75,-1.05,-1.05][c];o.R[2]=[.5,.5,.1,.75][c];}}if(g.L)o.L=[g.L[0]-wob,g.L[1]-wob*.4,g.L[2],g.L[3]];}
  return o;}

// ================= HANDS ON THINGS: the hero's hand goes out to what he touches, and only then the thing happens =================
const GRB={t:-9,T:.5,k:'',o:null,busy:false};
const grbKind=l=>/осмотр|прочит|полист|изуч|книг|бумаг|запис|журнал|письм|доск|сейф/i.test(l)?'touch':/взять(?! интервью)|подобр|забрать|поднять(?!ся)|снять|достать|вынуть|камень|камни/i.test(l)?'take':/рычаг|повернуть|открыть|задвин|подпереть|выбить|дёрнуть|отодвин|включ|выключ|завести|постуч/i.test(l)?'push':'';
function grab(o){if(GRB.busy)return;const k=grbKind(o.label||'');
  if(!k||S.frozen||S.chased>0||S.weapon||S.rifle||!S.fpPlay||A5.on&&A5.lant){runInteraction(o.fn,o);return;}
  Object.assign(GRB,{t:S.t,k,o,busy:true,T:k==='push'?.5:.62});noise(.14,{f:1500,to:700,vol:.035,att:.03,type:'bandpass',q:.8});
  wait(.2).then(()=>{GRB.busy=false;if(S.mode==='play'&&!S.pause&&!S.frozen&&o.on())runInteraction(o.fn,o);});}
// the offset of the right hand while it reaches: [toward the thing, up, curl] with weight w
function grabHand(e,r,up,f){const u=(S.t-GRB.t)/GRB.T;if(u<0||u>=1||!GRB.o)return null;const w=sin(PI*pow(u,.7)),k=GRB.k,o=GRB.o;let d=[o.x-e[0],(k==='take'?.55:1.05)-e[1],o.z-e[2]];d=vNorm(d);if(vDot(d,f)<.45)d=vNorm(vAdd(vSc(f,1),vSc(up,-.35)));
  return{w,p:vAdd(e,vAdd(vSc(d,k==='take'?.72:.68),vSc(r,.06))),c:k==='take'?lerp(.1,1.25,sstep(.35,.6,u)):k==='push'?.12:.3};}
