// ================================================================ ACT IV, part 2 — «Пробуждение города», «Откуда они», «Настоящий план»
// The town wakes: every resident is a person with a name, a body and a build (CRW), who changes on their own schedule (c.mo 0..4, drawMorph) and then walks
// to the sea or turns on the living. Around them the town changes in three stages: isolated cases → mass awakening (a procession to the water) → catastrophe
// (fires, falling beams, overturned boats, the sea on the streets). Text: T7 (the town), T8 (the origin), T9–T10 (the quay and the end of the act).
const CITY={on:false,st:0,t:0,ts:{},fire:0,flood:0,sea:0,tw:0,int:0,snd:{},hz:[],v:0};
const CRW=[],GIRL={on:false,x:0,z:0,rot:0,ph:0,mv:0,follow:false,who:{},hide:false};
const MENB=['motel','redhead','patch','oldbench','well','oil','young','bald','cook','suit','passer','loader','sexton'];
const WOMB=['wom_body_0','wom_body_1','wom_body_2','wom_merch','wom_young','wom_teacher','wom_granny','wom_mother','wom_widow'];
const KIDB=['kid_body_0','kid_body_1','kid_curly','kid_pale'];
const P_SEA=[[-100,2],[-100,22],[-100,41],[-95,46],[-88,48],[-88,61],[-88,66]];   // the procession's road: the market → the cross road → the jetty → the water
function crwNew(o){const k=o.k||'m',vi=o.vi,base=k==='w'?CHF.wom[o.v]:k==='k'?CHF.kid[o.v]:CH.v[vi!=null?vi:NP[o.n]],bn=k==='w'?WOMB[o.v]:k==='k'?KIDB[o.v]:(vi!=null?'vill_body_'+vi:'vill_'+o.n);
  const c=Object.assign({k,x:0,z:0,rot:0,mo:0,goal:0,rate:.1,beh:'stand',ph:rnd()*6,mv:0,y:0,sp:1.5,pi:0,t:0,cv:0,on:true,bt:0,name:'',vo:'vil',sched:[],hs:'idle',seen:0,lost:0,lie:0,bi:0},o);
  c.base=base;c.bn=bn;c.bd=MV[o.b||'std'];c.me={base,bn,v:c.bd,ks:k==='k'?.74:0,wk:[{},{},{},{},{}]};c.hx=c.x;c.hz=c.z;CRW.push(c);return c;}
// schedule entries: [stage, delay s after the stage began, goal morph, rate/s, behaviour, path]
function crwInit(){if(CRW.length)return;
  // --- stage 1/2: the market and the road to the quay
  crwNew({n:'patch',b:'long',x:-98,z:8.5,rot:PI,beh:'hold',name:'Рыбак',sched:[[2,0,1.9,.07]],bk:['Руки… Это не мои руки. Смотри, Нэд, не мои. Я ими сорок лет узлы вязал.']});
  crwNew({n:'oldbench',x:-96.6,z:7.4,rot:-PI*.6,beh:'stand',name:'Прохожий',sched:[[2,0,.8,.05]],bk:['Давай, обопрись. До крыльца дойдём, а там Бог даст.']});
  crwNew({k:'w',v:1,x:-91.5,z:5.6,rot:-PI/2,beh:'hold',name:'Женщина у белья',vo:'wom',sched:[[2,0,1.5,.07]],bk:['*держится за забор* Земля качается. Как палуба. Да подержите меня кто-нибудь!']});
  crwNew({k:'w',v:6,b:'lanky',x:-90.5,z:1.5,rot:-PI/2,beh:'stand',name:'Пожилая женщина',vo:'wom',sched:[[2,0,1.2,.07],[2,16,2.6,.08,'walk',P_SEA]],bk:['Воды… Горло сохнет, будто весь день на солнце сидела. Солёной бы. Почему — солёной?']});
  crwNew({k:'w',v:7,b:'stub',x:-100.6,z:3.4,rot:0,beh:'stand',name:'Мать',vo:'wom',sched:[[2,6,3,.12,'walk',P_SEA.slice(1)]],bk:['Дети, ко мне! Держитесь за подол. Не за руку — за подол! За руку… не надо.']});
  crwNew({k:'k',v:2,x:-99.7,z:3.9,rot:0,beh:'stand',name:'Мальчик',vo:'kid',bk:['Мам, ты чего так дышишь? Мам? Не надо так дышать.']});
  crwNew({k:'w',v:4,b:'long',x:-102.2,z:-.4,rot:PI*.8,beh:'stand',name:'Женщина с корзиной',vo:'wom',sched:[[2,2,1.2,.08],[2,22,3,.1,'walk',P_SEA]],bk:['Господи, если Ты есть… *смотрит на свои руки* …Ты ведь есть? Скажи, что есть.']});
  crwNew({n:'suit',b:'mass',x:-100.2,z:14.5,rot:0,beh:'stand',name:'Отец',sched:[[2,0,.6,.05],[3,0,2.5,.1,'walk',P_SEA.slice(2)]],bk:['Джимми! Он только что держал меня за руку… ДЖИММИ!']});
  crwNew({n:'loader',b:'hunch',x:-97.4,z:11.6,rot:PI*.2,beh:'stand',name:'Грузчик',sched:[[2,0,.5,.05]],bk:['Бери за ноги, неси! Да не бросай ты его — он ещё наш, он дышит!']});
  crwNew({n:'cook',x:-98.6,z:12.6,rot:PI*.5,beh:'stand',name:'',lie:1,sched:[[2,0,2.2,.08],[3,2,3.4,.1]],bk:null});
  crwNew({n:'sexton',b:'stub',x:-91.4,z:8.8,rot:-PI/2,beh:'stand',name:'Старик у скамейки',sched:[[2,0,3.2,.1]],bk:['*сидит, не двигаясь* Куда вы бежите. Мы и так вода. Сядь, сынок. Отсюда лучше видно.']});
  crwNew({n:'well',b:'lanky',x:-103.2,z:39,rot:PI,beh:'stand',name:'Рыбак у крана',sched:[[2,0,1.4,.08]],bk:['К лодкам! Кто успеет на воду — уйдёт! На воде оно не достанет!']});
  crwNew({n:'bald',b:'mass',x:-92,z:44.4,rot:PI,beh:'stand',name:'Рыбак у пирса',sched:[[3,0,2.4,.1]],bk:['Лодки! Отвязывай все! …Куда ты? Куда ты пошёл — в воду?! Там же глубина!']});
  crwNew({k:'w',v:3,b:'mass',x:-97.6,z:-1.8,rot:PI*.5,beh:'stand',name:'Женщина у прилавка',vo:'wom',sched:[[3,0,2,.1]],bk:['Они идут к морю. Все. Рядами. Как в воскресенье на службу.']});
  // --- the procession: they have no names any more, but they have faces and gaits
  for(const[n,b,x,z,d]of[['motel','lanky',-100,8,0],['redhead','mass',-99.4,17,3],['oil','hunch',-100.8,26,1],['young','long',-99.6,34,5],['motel','stub',-100.4,-3,9],['redhead','long',-99,38,2]])
    crwNew({n,b,x,z,rot:PI,beh:'stand',mo:2.2+(x%1+1)%1,goal:3.2,rate:.06,sched:[[2,d,3,.06,'walk',P_SEA.filter(w=>w[1]>z-6)]]});
  crwNew({k:'w',v:0,b:'lanky',x:-99.8,z:20,rot:PI,mo:2.6,goal:3.4,beh:'stand',sched:[[2,4,3.2,.06,'walk',P_SEA.filter(w=>w[1]>14)]]});
  crwNew({k:'w',v:2,b:'stub',x:-101,z:29,rot:PI,mo:2.4,goal:3.4,beh:'stand',sched:[[2,7,3.2,.06,'walk',P_SEA.filter(w=>w[1]>24)]]});
  // --- the quay: ranks facing the sea (Hugh is among them)
  crwNew({n:'passer',b:'long',x:-88.7,z:55,rot:0,mo:3.5,goal:3.7,rate:.03,beh:'sea',name:'Хью'});
  for(const[n,b,x,z]of[['motel','mass',-87.2,55.4],['young','hunch',-88.4,57.2],['oil','stub',-87,57],['bald','lanky',-89.1,58.8],['cook','long',-87.4,59],['sexton','mass',-88.6,60.6]])crwNew({n,b,x,z,rot:0,mo:3.6,goal:3.9,rate:.03,beh:'sea'});
  crwNew({k:'w',v:8,b:'lanky',x:-85.8,z:51,rot:0,mo:3.4,goal:3.8,rate:.03,beh:'sea'});
  // --- hunters: deep ones that have turned on the living; they listen and look
  for(const[vi,b,x,z,pts]of[[0,'lanky',-96,24,[[-96,24],[-92,18],[-95,29]]],[2,'hunch',-111,41,[[-111,41],[-107,45],[-113,36]]],[1,'mass',-105,11,[[-105,11],[-110,16],[-108,6]]]])
    crwNew({vi,b,x,z,rot:PI,mo:4,goal:4,beh:'rage',pts,pi:0,sp:1.1,on:false,hunter:true});
  CRW.forEach(c=>{if(c.beh==='hold'||c.beh==='sea'||c.lie)c.hold=1;});}
// ---------------------------------------------------------------- behaviour
function crwSees(c){const dx=P.x-c.x,dz=P.z-c.z,dp=hypot(dx,dz),r=(S.crouch?5.5:P.running?15:10.5)*(c.hunter?(HKIND[c.b]||HKIND.lanky).see:1);let da=atan2(dx,dz)-c.rot;da=((da+PI)%(2*PI)+2*PI)%(2*PI)-PI;
  return{dp,vis:dp<r&&abs(da)<(c.hs==='search'?1.7:1.15)&&los(c.x,c.z,P.x,P.z,false),hear:dp<(S.crouch?1.8:P.running?6:3.6)+(c.hunter&&!S.crouch?(HKIND[c.b]||HKIND.lanky).hear:0),r};}
function crwGo(c,w,sp,dt){const ex=w[0]-c.x,ez=w[1]-c.z,d=hypot(ex,ez);if(d<.7)return true;const s=min(d,sp*dt);c.x+=ex/d*s;c.z+=ez/d*s;faceTo(c,atan2(ex,ez),dt,3);c.mv=1;c.ph+=dt*sp*2.3;return false;}
function crwUpd(c,dt){if(!c.on)return;
  while(c.sched.length&&CITY.st>=c.sched[0][0]&&CITY.t-(CITY.ts[c.sched[0][0]]||0)>=c.sched[0][1]){const s=c.sched.shift();c.goal=s[2];c.rate=s[3]||.08;if(s[4]){c.beh=s[4];c.path=s[5];c.pi=0;c.lie=0;}}
  const m0=c.mo;c.mo+=clamp(c.goal-c.mo,-c.rate*dt,c.rate*dt);
  if(floor(c.mo)>floor(m0)&&hypot(c.x-P.x,c.z-P.z)<18&&!S.inside){[SFX4.skin,SFX4.wet,SFX4.bone,SFX4.tear][min(3,floor(c.mo)-1)]();c.cv=1;}
  c.cv=max(0,c.cv-dt*.45);c.mv=0;
  // ordinary folk flee a nearby hunter in chase/alert, or Matthew mid-rampage, instead of standing like dolls
  if(c.beh!=='rage'&&!c.lie&&c.beh!=='sink'&&c.beh!=='sea'){let tx=null,tz=null,td=14;
    for(const h of CRW){if(h===c||!h.on||!h.hunter||h.beh!=='rage'||(h.hs!=='chase'&&h.hs!=='alert'))continue;const dd=hypot(h.x-c.x,h.z-c.z);if(dd<td){td=dd;tx=h.x;tz=h.z;}}
    if(MWK.on&&MATT.show&&(MWK.st==='chase'||MWK.st==='alert')){const dd=hypot(MATT.x-c.x,MATT.z-c.z);if(dd<td){td=dd;tx=MATT.x;tz=MATT.z;}}
    if(tx!=null){c.panic=.6;const ex=c.x-tx,ez=c.z-tz,d=hypot(ex,ez)||1,sp=c.sp*1.7;c.x+=ex/d*sp*dt;c.z+=ez/d*sp*dt;faceTo(c,atan2(ex,ez),dt,4);c.mv=1;c.ph+=dt*sp*2.3;
      if(!c.scrT||S.t-c.scrT>7){c.scrT=S.t;scream(.35);}
      return;}}
  c.panic=max(0,(c.panic||0)-dt);
  if(c.beh==='walk'){const w=c.path[c.pi];if(!w){c.beh=w===undefined&&c.path[c.path.length-1][1]>60?'sink':'sea';c.hold=1;}else{
      if(c.mo>=1.5&&c.mo<3.4&&c.cv>.4)c.mv=0;else if(crwGo(c,w,c.sp*(c.mo>3?1.15:c.mo>1.5?.85:1.4)*(c.cv>.3?.3:1),dt))c.pi++;}}
  else if(c.beh==='sink'){c.y-=dt*.45;c.mv=.3;if(c.y<-2.3){c.on=false;if(hypot(c.x-P.x,c.z-P.z)<40)SFX.bubbles();}}
  else if(c.beh==='rage')crwHunt(c,dt);
  else if(c.beh==='sea')faceTo(c,0,dt,2);
  else if(c.lie){}
  else if(c.beh==='stand'&&c.mo<1.2&&!c.hold&&Math.random()<dt*.1)c.rot+=rr(-.5,.5);}
// a hunter: wanders its points, hears, sees; once it has noticed it runs until the line of sight is broken or it catches. Idle, it also
// watches for an ordinary resident within reach (c.vt) and goes for them instead — it does not spare its own kind's victims.
// Three kinds of hunter. «lanky» — the listener: stands at every corner with its head on one side, then comes in rushes with short stops to
// scent. «hunch» — goes on all fours, low and weaving: hears far, sees poorly. «mass» — slow and heavy; roars, digs in and charges in a
// straight line, and is winded after a miss. All of them are slower than a running man over a distance.
const HKIND={lanky:{see:1,hear:0,walk:1.05},hunch:{see:.75,hear:2.4,walk:1.5},mass:{see:1,hear:0,walk:.85}};
function hunterGo(c,tx,tz,d,dt){const k=c.b;c.kt=(c.kt||0)+dt;
  if(k==='lanky'){const u=c.kt%2.5;if(u>2.05&&d>2.6){c.act='scent';faceTo(c,atan2(tx-c.x,tz-c.z),dt,6);return 0;}c.act='rush';goDir(c,tx,tz,5.3,dt);return 1;}
  if(k==='hunch'){c.act='crawl';const a=atan2(tx-c.x,tz-c.z)+(d>3.5?sin(c.kt*3.1)*.75:0);goDir(c,c.x+sin(a)*3,c.z+cos(a)*3,4.9,dt);return 1;}
  if(k==='mass'){if(c.act==='dig'){c.at-=dt;if(c.at>.25)faceTo(c,atan2(tx-c.x,tz-c.z),dt,7);if(c.at<=0){c.act='charge';c.at=1.15;c.ca=c.rot;SFX.roar(1.4,.8);}return 0;}
    if(c.act==='charge'){c.at-=dt;const x0=c.x,z0=c.z;goDir(c,c.x+sin(c.ca)*4,c.z+cos(c.ca)*4,7.6,dt);S.shake=max(S.shake,.22*clamp(1-d/14,0,1));if(c.at<=0||hypot(c.x-x0,c.z-z0)<dt*2){c.act='spent';c.at=1.3;if(d<16)SFX.thud();}return 1;}
    if(c.act==='spent'){c.at-=dt;if(c.at<=0){c.act='';c.cd=2.6;}return 0;}
    c.cd=(c.cd||0)-dt;if(c.cd<=0&&d<9&&d>3){c.act='dig';c.at=.85;SFX.roar(1.1,.7);return 0;}goDir(c,tx,tz,3.9,dt);return 1;}
  goDir(c,tx,tz,4.5,dt);return 1;}
function crwHunt(c,dt){const pr=S.mode==='play'&&!S.inside,vt=c.vt,tx=vt?vt.x:P.x,tz=vt?vt.z:P.z;
  const q=vt?{dp:hypot(tx-c.x,tz-c.z),vis:los(c.x,c.z,tx,tz,false),hear:false,r:9}:crwSees(c),M=c;
  if(c.hs==='idle'||c.hs==='search'){if(c.hs==='idle'){const w=c.pts[c.pi];c.mv=0;if(c.ear>0){c.ear-=dt;c.rot+=sin(S.t*.8+c.ph)*dt*.5;}else if(crwGo(c,w,c.sp*(HKIND[c.b]||HKIND.lanky).walk,dt)){c.pi=(c.pi+1)%c.pts.length;c.ear=c.b==='lanky'?3.2:c.b==='mass'?1.6:.7;}
      let best=null,bd=6.5;for(const o2 of CRW){if(o2===c||!o2.on||o2.hunter||o2.mo>=3.5||o2.lie)continue;const dd=hypot(o2.x-c.x,o2.z-c.z);if(dd<bd&&los(c.x,c.z,o2.x,o2.z,false)){bd=dd;best=o2;}}
      if(best){c.vt=best;c.hs='alert';c.t=.6;SFX.roar(1.6,1.25);return;}}
    else{c.t-=dt;c.rot+=sin(S.t*1.7)*dt*1.2;if(c.t<=0){c.hs='idle';c.vt=null;}}
    if(pr){if(q.vis||q.hear)c.seen=min(1.2,c.seen+dt*(q.vis?1.5:1)*(1.3-q.dp/q.r*.7)*(c.hs==='idle'?.6:1));else c.seen=max(0,c.seen-dt*.7);if(c.seen>=1){c.hs='alert';c.t=.8;c.vt=null;SFX.roar(2,1.2);S.shake=.4;toast('<b>Оно заметило вас.</b> Бегите — разорвите линию взгляда.',3.5);}}
    else c.seen=max(0,c.seen-dt);}
  else if(c.hs==='alert'){c.t-=dt;faceTo(c,atan2(tx-c.x,tz-c.z),dt,10);if(c.t<=0){c.hs='chase';c.lost=0;c.act='';c.cd=.4;c.kt=0;}}
  else if(c.hs==='chase'){c.mv=hunterGo(M,tx,tz,q.dp,dt);if(c.mv)c.ph+=dt*4;
    if(q.dp<1.25){if(vt){vt.lie=1;c.hs='search';c.t=3;c.vt=null;}else if(S.mode==='play'){c.hs='search';c.t=5;die(c);}return;}
    if(!q.vis||(!vt&&S.inside))c.lost+=dt;else c.lost=max(0,c.lost-dt*2);
    if(c.lost>3.6||q.dp>36||(!vt&&S.inside)){c.hs='search';c.t=4;c.seen=0;c.vt=null;}}
  if(c.mv&&c.hs!=='alert'){c.sc=(c.sc||0)-dt;if(c.sc<=0){c.sc=c.hs==='chase'?.3:.62;mwStep(clamp(1.1-hypot(c.x-P.x,c.z-P.z)/45,0,1));}}}
function hunterPose(c,o,t,al,ch,hu){o.jaw=.05+.03*sin(t*1.7+c.ph);
  if(al){o.jaw=.62*sstep(0,.25,.8-c.t);o.aR=-1.75;o.aL=-1.6;o.aRz=-.3;o.aLz=.3;o.eR=.3;o.eL=.3;return-.12;}
  if(!ch){if(c.b==='hunch'){o.crouch=.75;o.aR=-.95+sin(c.ph)*.35*c.mv;o.aL=-.95-sin(c.ph)*.35*c.mv;o.eR=.3;o.eL=.3;return .5;}return hu;}
  o.jaw=.22+.12*sin(t*9);
  if(c.act==='crawl'){o.crouch=.9;o.aR=-1.15+sin(c.ph)*.6;o.aL=-1.15-sin(c.ph)*.6;o.eR=.25;o.eL=.25;o.cR=.5;o.cL=.5;o.look=0;return .62;}
  if(c.act==='scent'){o.aR=-.35;o.aL=-.3;o.eR=.9;o.eL=.9;o.look=.5*sin(t*7);o.jaw=.12;return -.02;}
  if(c.act==='rush'){o.aR=-1.35+sin(c.ph)*.35;o.aL=-1.3-sin(c.ph)*.35;return .22;}
  if(c.act==='dig'){o.crouch=.5;o.aR=.5;o.aL=.5;o.eR=.9;o.eL=.9;o.jaw=.55;o.look=0;return .42;}
  if(c.act==='charge'){o.aR=.35;o.aL=.3;o.eR=.8;o.eL=.8;o.jaw=.35;o.look=0;return .55;}
  if(c.act==='spent'){o.crouch=.35;o.aR=-.5;o.aL=-.45;o.eR=.2;o.eL=.2;o.jaw=.3+.2*sin(t*5);return .4+.05*sin(t*5);}
  return hu;}
function crwPose(c){const t=S.t,r=moRig(c.mo,c.bd),o={ph:c.ph,mv:c.mv},cv=c.cv*(.5+.5*sin(t*33+c.ph));let hu=0;
  if(c.lie){o.lie=true;o.fall='collapse';o.fallDir=c.rot;o.mv=0;}
  else if(c.panic>0){o.aR=-1.2+sin(c.ph)*.4;o.aL=-1.2-sin(c.ph)*.4;o.eR=.65;o.eL=.65;o.cR=1.1;o.cL=1.1;hu=.2;}
  else if(c.beh==='hold'){o.aR=-.85+sin(t*1.3+c.ph)*.08;o.eR=.7;o.cR=1;o.aL=-.15;o.look=sin(t*.5+c.ph)*.5;hu=.12;}
  else if(c.beh==='sea'){o.aR=-.18+sin(t*.8+c.ph)*.05;o.aL=-.16;o.look=sin(t*.35+c.ph)*.12;hu=.05;o.mv=0;}
  else if(c.beh==='rage'){const ch=c.hs==='chase',al=c.hs==='alert';if(ch||al){o.aR=-1.15+sin(c.ph)*.5;o.aL=-1.15-sin(c.ph)*.5;o.eR=.5;o.eL=.5;o.cR=1.4;o.cL=1.4;hu=.25;}else{o.look=sin(t*.9+c.ph)*.8;hu=.1;if(c.ear>0){o.look=sin(t*.6+c.ph)*1.1;hu=c.b==='lanky'?-.04:.16;}}
    if(c.hunter)hu=hunterPose(c,o,t,al,ch,hu);}
  else if(c.beh==='walk'||c.beh==='sink'){o.aR=-.12;o.aL=-.1;hu=c.mo>2.5?.12:0;}
  else{o.look=sin(t*.4+c.ph)*.45;if(c.mo>.6){o.aR=-.2+sin(t*.9+c.ph)*.06;o.aL=-.2;hu=.08;}}
  if(c.cv>.05){o.aR=(o.aR||0)-.6*c.cv;o.aL=(o.aL||0)-.5*c.cv;o.eR=.8*c.cv;o.eL=.8*c.cv;o.cR=1.2;o.cL=1.2;hu+=cv*.3;}
  o.hunch=r.hunch+hu;return o;}
function drawCrowd(){if(S.inside)return;let n=0;for(const c of CRW){if(!c.on||c.y<-2.2)continue;const d=hypot(c.x-P.x,c.z-P.z);if(d>78)continue;const p=crwPose(c);
  if(c.mo<.02){drawChar(c.base,c.x,c.y,c.z,c.rot,Object.assign({who:c.me.wk[0]},p));continue;}
  drawMorph(c.me,d>36?Math.round(c.mo):c.mo,c.x,c.y,c.z,c.rot,p);
  if(c.hunter&&c.hs==='chase'&&n++<2)light(c.x,1.2,c.z,3,[.1,.5,.4]);}}
// the crowd pushes: touching a walking body shoves the hero sideways
function crwPush(dt){if(S.inside||S.mode!=='play')return;for(const c of CRW){if(!c.on||c.lie||c.hunter||c.beh==='sink')continue;const dx=P.x-c.x,dz=P.z-c.z,d=hypot(dx,dz);if(d<.95&&d>.01){const k=(.95-d)/.95*4.2*dt;moveC(P,dx/d*k*3,dz/d*k*3);if(!c.pushed||S.t-c.pushed>3){c.pushed=S.t;SFX.thud();}}}}
// proximity barks: each resident says their line once
function crwBark(dt){if(sub||S.inside||S.mode!=='play')return;for(const c of CRW){c.bt-=dt;if(c.on&&c.bk&&c.bt<=0&&hypot(P.x-c.x,P.z-c.z)<4.4){c.bt=900;qSay([[c.name,c.bk[c.bi++%c.bk.length],VO[c.vo]]]);break;}}}
// ---------------------------------------------------------------- the church's people (REF, 5f) change too
const REFB=['wom_granny','wom_young','kid_body_1','vill_suit','wom_merch','vill_cook','wom_teacher','kid_curly','kid_pale','wom_widow','vill_passer','vill_body_0'];
REF.forEach((c,i)=>{c.bn=REFB[i];c.mo=0;c.goal=0;c.rate=.08;if(c.k==='k')c.ks=.74;});
REF[10].mv=MV.long;REF[5].mv=MV.stub;REF[4].mv=MV.mass;REF[8].mv=MV.lanky;
const refBy=n=>REF.find(c=>c.name===n);
function refTick(dt){for(const c of REF)if(c.goal!==c.mo){const m0=c.mo;c.mo+=clamp(c.goal-c.mo,-c.rate*dt,c.rate*dt);if(floor(c.mo)>floor(m0)&&S.inside==='church'){[SFX4.skin,SFX4.wet][min(1,floor(c.mo)-1)]();}}}
// ---------------------------------------------------------------- 7. episode 5: the first changes in the church (T7-01..08)
const rs=(c,dx=0,f=.85)=>a4shot(()=>[c.x+dx+sin(S.t*.3)*.15,1.5,c.z-2.5],()=>[c.x,1.4,c.z],{d:6,fov:f});   // a shot of a person in the church, from the altar side
async function firstChanges(){A4.ph='fc';crwInit();cityMeshes();S.mode='talk';S.mark=null;CITY.st=1;CITY.on=true;const hv=VO.hero,dv=VO.doc,hu=refBy('Хью'),fi=refBy('Рыбак у прилавка'),me=refBy('Мужчина у церкви'),tr=refBy('Торговка рыбой'),bi=refBy('Билли');
  AD.x=215.6;AD.z=-29;rs(hu);hu.goal=1.7;hu.rate=.28;fi.goal=2.1;fi.rate=.22;tr.goal=1.4;tr.rate=.2;bi.goal=1.2;bi.rate=.16;
  await say('Хью','Не усидел я за засовом, доктор. Вышел за сыном — в окно. Не нашёл. *трёт ладони* Пальцы ломит. Как к погоде.',VO.vil);
  await say(HERO,'(про себя) Рыбак у сетей. С ним я говорил в первый вечер. «Рыба сама приходит, когда зовут».',hv);
  a4shot([hu.x+.5,1.25,hu.z-1.25],[hu.x,1.0,hu.z-.1],{d:5,fov:.6,sh:.1});
  await say(HERO,'(про себя) Тогда я решил, что перепонки мне померещились. Не померещились.',hv);
  SFX4.skin();await wait(.7);
  rs(fi);
  await say('Рыбак у прилавка','Руки… *смотрит на них* Это не мои руки. Я ими сорок лет узлы вязал.',VO.vil);
  await say('Мужчина у церкви','Давай, обопрись. До крыльца дойдём, а там Бог даст.',VO.vil);
  rs(tr);
  await say('Торговка рыбой','Воды… Горло сохнет, будто весь день на солнце сидела. Солёной бы. Почему — солёной?',VO.wom);
  rs(hu,.7);
  await say('Хью','*прячет руки за спину* Доктор. Ты ведь знаешь, что это. Ты всегда всё знал.',VO.vil);
  await say(BD,'Знаю, Хью. *тише, Эдварду* Пока только перепонки и жажда. Первые часы они похожи на простуду.',dv);
  await say(HERO,'А последние?',hv);
  await say(BD,'Последние я видел один раз. В часовне. Сегодня.',dv);
  a4shotEnd();S.mode='play';
  // Hugh goes for his son again: the bolt is drawn back, the street is open
  S.mode='talk';await say('Хью','Он у сетей. Он сказал — догонит. Я пойду.',VO.vil);
  SFX.door();A4.barred=false;hu.hide=1;hu.x=214;hu.z=-24;await wait(.6);
  await say(BD,'Он пойдёт по дороге к причалу. Через рынок. Идите за ним, Крейн, пока дорога ещё дорога.',dv);
  A4.ph='market';CITY.st=2;CITY.t=0;CITY.ts[2]=0;A4.cs=0;S.mode='play';S.cp=[214,-28.6];S.cpRoom='church';
  setObj('Догнать Хью. Он пошёл по дороге к причалу: через рынок, потом на юг, вдоль каменного забора.');S.mark=[214,-26.7,'church'];}
addInter(214,-26.7,1.5,'Выйти на улицу',()=>churchOut(),()=>S.inside==='church'&&A4.on&&(A4.ph==='market'||A4.ph==='origin2'));
async function churchOut(){S.mark=null;await leaveRoom(XD.church);SFX.door();S.cp=[-86,-9.6];S.cpRoom=null;A4.follow=true;Object.assign(AD,{show:true,x:P.x+1.2,z:P.z+.5,walk:null});
  setObj(A4.ph==='market'?'Догнать Хью. Он пошёл по дороге к причалу: на юг от рынка, по дороге вдоль каменного забора.':'Идти на причал. Дорога на юг — через рынок и вдоль амбаров.');S.mark=[-100,40,null];}
// ---------------------------------------------------------------- the town's visible changes
let M_cd2=null,M_cd3=null,M_cboat=null,M_cbeam=null,M_cpud=null,M_cflood=null,M_ctow=null,M_ctrail=null;
const FIRES=[[-103.6,28.5,1.8,.1],[-103.4,23,1.4,.25],[-96.3,30,1.5,.35],[-102.8,10.5,1.1,.2],[-96.8,-2.6,1,.3],[-97.3,19,1.2,.5],[-103.2,35,1.6,.6],[-93.5,41,1.3,.7],[-110,30,2.7,.4],[-108,22,2.3,.55],[-87.5,-4,1,.8],[-84.5,-21,2.6,.35],[-90,-22,2,.5]];
function cityMeshes(){if(M_cd2)return;const wd=H('#4a3626'),wd2=H('#3a2a1e'),wd3=H('#6b4c36'),dk=H('#1a1a18'),pl=H('#8a7452'),wt=H('#0e242b');
  let g=new Geo(.012);   // stage 2: baskets, a toppled drying rack, wet footprints toward the sea, shoes
  const dropped=[[-95.2,2.2],[-101.3,6],[-97.6,10],[-103.5,3.2],[-99.2,17],[-101,24]];for(const[x,z]of dropped){g.cyl(x,0,z,.22,.18,.28,6,wd3);g.bx(x+.3,0,z+.2,.4,.04,.3,pl);}
  g.at(mM(mT(-93.2,.1,6.6),mRy(.5),mRz(.9)),()=>{g.bx(0,0,0,1.8,.06,.06,wd);g.bx(0,0,.6,1.8,.06,.06,wd);g.bx(0,0,1.2,1.8,.06,.06,wd);});

  M_cd2=mesh(g);
  g=new Geo(.012);   // stage 3: door slabs, shutters, crates smashed, a burnt beam across the road, a dragged net
  for(const[x,z,a]of[[-96,15.4,.3],[-107.6,19,1.2],[-92.2,29,.1],[-99.5,-6,.5]])g.at(mM(mT(x,.04,z),mRy(a)),()=>{for(let i=0;i<4;i++)g.bx(-.4+i*.27,0,0,.25,.07,1.9,i%2?wd:wd2);g.bx(0,.07,.5,1.1,.04,.12,dk);});
  for(const[x,z,a]of[[-101.4,12,.6],[-98.2,27.5,1.4],[-103,35,.2],[-94,-1,.9],[-100.8,-2.5,.4]])g.at(mM(mT(x,0,z),mRy(a)),()=>{g.bx(0,0,0,.7,.5,.7,wd3);g.bx(.5,0,.6,.3,.06,.8,wd);g.bx(-.4,.02,.8,.9,.06,.12,wd2);g.bx(.7,0,-.4,.12,.06,.9,wd);});
  g.at(mM(mT(-100.2,.3,31.5),mRy(1.5),mRz(.08)),()=>{g.bx(0,0,0,.28,.26,5.4,H('#241a14'));g.bx(.1,.2,.8,.3,.12,1.4,H('#2a1e16'));});
  g.at(mM(mT(-101,.06,-.2),mRy(.4)),()=>{for(let i=0;i<9;i++)g.bx(-1.2+i*.3,0,sin(i*1.7)*.3,.26,.02,2.4,H('#3b4a3e'));});
  M_cd3=mesh(g);
  g=new Geo(.012);const hl=H('#4a3a2c'),hl2=H('#33271d');   // an overturned boat: the keel up
  g.bx(0,.05,0,1.5,.12,3.4,hl);g.bx(-.6,.0,0,.2,.6,3.2,hl2);g.bx(.6,.0,0,.2,.6,3.2,hl2);g.bx(0,.17,0,.16,.12,3.1,dk);g.bx(0,.45,0,1.3,.12,.18,wd);g.bx(0,.45,1.1,1.3,.12,.18,wd);g.bx(0,.45,-1.1,1.3,.12,.18,wd);M_cboat=mesh(g);
  g=new Geo(.012);g.bx(0,0,0,.26,.24,3.4,H('#2c2118'));g.bx(.04,.22,.2,.2,.1,2.6,H('#3a2a1e'));M_cbeam=mesh(g);
  // water that stands and creeps in the streets: uneven sheets that thin out to nothing at the rim (colour = current, foam; alpha = the rim)
  g=new Geo(0);const up_=[0,1,0],wq=(a,b)=>[.5,.5+.12*b,.04+.1*a,a];
  for(const[x,z,s]of[[-92.4,3.6,1.7],[-97.8,6.6,1.2],[-103.2,2.4,1.3],[-101.8,14.8,1.6],[-95.6,13.4,1],[-98,36.6,2],[-104,40,1.6],[-93,41,1.8]]){const N=26,rd=i=>{const a=(i%N)/N*2*PI;return s*1.25*(1+.22*sin(a*2+x)+.13*sin(a*3+z*1.7)+.08*sin(a*5+x*z));},pt=(i,k)=>{const a=(i%N)/N*2*PI,r=rd(i)*k;return[x+cos(a)*r*1.15,.028,z+sin(a)*r*.9];};
    for(let i=0;i<N;i++)for(const[k0,k1,a0,a1]of[[0,.62,0,0],[.62,1,0,1]])for(const[j,k,a]of[[i,k0,a0],[i+1,k1,a1],[i,k1,a1],[i,k0,a0],[i+1,k0,a0],[i+1,k1,a1]])g.vert(pt(j,k),up_,wq(a,0),up_);}
  M_cpud=mesh(g,true);
  const F=new Geo(0),c=H('#14353a');for(let x=-122;x<-54;x+=2)for(let z=22;z<46;z+=2)for(const t of[[[x,0,z],[x,0,z+2],[x+2,0,z+2]],[[x,0,z],[x+2,0,z+2],[x+2,0,z]]])for(const p of t)F.vert(p,[0,1,0],c,[0,1,0]);M_cflood=mesh(F);
  g=new Geo(.4);const tw=H('#0d1c19'),tw2=H('#12261f'),lt=H('#8dffc0',1);   // the towers of the drowned city: far on the horizon, rising
  for(const[x,z,h,r]of[[-70,230,95,9],[-30,260,130,12],[10,215,80,8],[55,250,120,11],[100,225,70,8],[-5,300,170,15],[-120,270,85,9]]){g.cyl(x,0,z,r,r*.45,h,7,tw);g.cyl(x,h*.6,z,r*.7,r*.25,h*.5,7,tw2);for(let i=0;i<5;i++)g.bx(x-r*.3+((i*37)%7)*.6,h*(.16+i*.13),z-r*.45,2.4,4,.5,lt);}
  M_ctow=mesh(g);
  g=new Geo(0);const tz=z=>-100+sin(z*.5)*.5+sin(z*.19+1)*.7,tw7=(z,u)=>[tz(z)+u*(1.25+.45*sin(z*.83)+.25*sin(z*1.9+u)),.02,z],ta=(z,u)=>max(abs(u)>.9?1:0,sstep(-6,-10,z));
  for(let z=46;z>-10;z-=.8)for(const[u0,u1]of[[-1,-.5],[-.5,.5],[.5,1]])for(const[z0,u]of[[z,u0],[z,u1],[z-.8,u1],[z,u0],[z-.8,u1],[z-.8,u0]])g.vert(tw7(z0,u),up_,wq(ta(z0,u),1),up_);
  M_ctrail=mesh(g,true);}
function drawCity(){if(S.inside||CITY.st<1)return;cityMeshes();const t=S.t;
  if(CITY.st>=2){draw(M_cd2,null,.02);if(!A5.on)R.fl=[.35,0,.3,.12];draw(M_cpud,null,0,.88,7);draw(M_ctrail,null,0,.86,7);}
  if(CITY.st>=3){draw(M_cd3,null,.02);
    for(const[x,z,a]of[[-60,53.4,.2],[-93,56,.5],[-80,50.5,-.3],[-123,52,.1],[-108,48,.7]])draw(M_cboat,mM(mT(x,.72,z),mRy(a),mRz(PI)),.02);
    draw(M_cboat,mM(mT(-101.6,.72,40.4),mRy(1.1),mRz(PI)),.02);}
  if(CITY.flood>.01){const k=CITY.flood;draw(M_cflood,mM(mT(0,.05+k*.1,46),mS(1,1,k*.95),mT(0,0,-46)),0,1,2);}
  if(CITY.tw>0)draw(M_ctow,mT(0,-78+78*CITY.tw+sin(t*.2)*1.5,0),0,min(1,CITY.tw*3),0);
  // fires
  if(CITY.fire>.02){let n=0;const ls=[];for(const[x,z,sc,at]of FIRES){const k=sstep(at,at+.25,CITY.fire);if(k<.02)continue;const d=hypot(x-P.x,z-P.z);if(d>70)continue;bigFire(x,.05,z,sc*k,x+z,t,true);if(sc>1.3){bigFire(x+.7*sc,.05,z-.5*sc,sc*k*.6,x*2+z,t,false);bigFire(x-.6*sc,.05,z+.6*sc,sc*k*.5,z*3+x,t,false);}ls.push([d,x,z,sc*k]);}
    ls.sort((a,b)=>a[0]-b[0]);for(const[d,x,z,s]of ls.slice(0,3))fireLight(x,1.4,z,9+s*3,x,t);
    if(Math.random()<.5*CITY.fire)PT.add(5,P.x+rr(-30,30),rr(1,6),P.z+rr(-30,30),R.wind[0]+rr(-.3,.3),.5+Math.random(),R.wind[1]+rr(-.3,.3),.04,3+Math.random()*2,[1,.5,.15,.7],-.2);}
  // falling beams
  for(const h of CITY.hz){if(h.ph<0||h.ph>2)continue;draw(M_cbeam,mM(mT(h.x,h.y,h.z),mRy(h.a),mRx(h.ph===1?.31*clamp((h.y-.18)/3.22,0,1):h.ph===2?.065*sin(h.rest*23)*exp(-h.rest*7):0)),.02);if(h.ph===0&&h.t>h.per-1.6)light(h.x,2.2,h.z,5,[.8*(.5+.5*sin(t*30)),.12,.05]);}
  // the sea on the streets: a wet shine of the nearest puddles
  }
function drawCityActors(){if(GIRL.on&&!S.inside)drawChar(CHF.kid[3],GIRL.x,0,GIRL.z,GIRL.rot,{ph:GIRL.ph,mv:GIRL.mv,who:GIRL.who,crouch:GIRL.hide?1:0,aR:GIRL.hide?-.9:null,aL:GIRL.hide?-.9:null,eR:GIRL.hide?1.4:null,eL:GIRL.hide?1.4:null});
  if(PLQ.show&&!S.inside)drawChar(CHF.paul,PLQ.x,0,PLQ.z,PLQ.rot,{ph:PLQ.ph,mv:PLQ.mv,aR:-.35,aL:-.35,eR:1.9,eL:1.9,hunch:.1,look:sin(S.t*.6)*.3});}
// the fire's tint on the air, the green of the sea at the end
function a4Atmo(M){if(!A4.on||S.inside)return;const f=CITY.fire,g=CITY.tw,s=CITY.sea;
  if(f>0){R.fog=[lerp(R.fog[0],.17,f*.55),lerp(R.fog[1],.1,f*.5),lerp(R.fog[2],.09,f*.55)];R.amb=[R.amb[0]+.14*f,R.amb[1]+.02*f,R.amb[2]-.06*f];M.col=[lerp(M.col[0],.34,f*.5),lerp(M.col[1],.22,f*.5),lerp(M.col[2],.2,f*.5)];R.fogD=R.fogD*(1-.25*f);}
  if(g>0){R.fog=[lerp(R.fog[0],.05,g*.6),lerp(R.fog[1],.14,g*.6),lerp(R.fog[2],.13,g*.6)];R.fogD=R.fogD/(1+g*13);R.fogMin=R.fogMin*(1-g*.8);M.den=M.den*(1-g*.6);}
  if(s>0)R.amb=[R.amb[0]-.04*s,R.amb[1]+.05*s,R.amb[2]+.05*s];}
// ---------------------------------------------------------------- the hazards: roof beams of the burning cannery that fall on a timer (T7-31..33)
function hzInit(){CITY.hz=[{x:-101.4,z:21,a:.1,per:6.2,t:0,y:3.4,ph:-1},{x:-98.2,z:15.6,a:-.1,per:7.4,t:2.6,y:3.4,ph:-1},{x:-101.6,z:27.5,a:.15,per:5.6,t:4.1,y:3.4,ph:-1}];}
function hzTick(dt){if(CITY.st<3)return;for(const h of CITY.hz){h.t+=dt;
  if(h.ph===-1||h.ph===3){if(h.t>h.per-1.6){h.ph=0;h.y=3.4;}else continue;}
  if(h.ph===0){if(Math.floor(h.t*2)!==Math.floor((h.t-dt)*2)){noise(.5,{f:900,to:300,vol:.07,type:'bandpass',q:3});}if(Math.random()<dt*14)dust(h.x+rr(-1,1),3.2,h.z,1,.5,[.2,.18,.16,.4]);
    if(h.t>=h.per){h.ph=1;h.v=0;}}
  if(h.ph===1){h.y-=h.v*dt+15*dt*dt;h.v+=dt*30;if(h.y<=.18){h.y=.18;h.ph=2;h.rest=0;SFX.thud();S.shake=max(S.shake,.5*clamp(1-hypot(h.x-P.x,h.z-P.z)/20,0,1));debris(h.x,.3,h.z,10,'wood',{sp:3,vy:3,sz:.12});dust(h.x,.4,h.z,12,1.4,[.3,.28,.25,.35]);
      const dx=P.x-h.x,dz=P.z-h.z,side=dx*cos(h.a)-dz*sin(h.a),along=dx*sin(h.a)+dz*cos(h.a);
      const near=clamp(1-hypot(dx,dz)/24,0,1);
      if(near){tone(76,.65,{vol:.24*near,to:30});noise(.42,{f:610,to:105,vol:.18*near,type:'lowpass'});}
      if(hypot(max(0,abs(side)-.13),max(0,abs(along)-1.7))<.36&&S.mode==='play'){toast('Балка рухнула прямо перед вами…',2.5);die({x:h.x,z:h.z});}}}
  if(h.ph===2){h.rest+=dt;if(h.rest>2.2){h.ph=3;h.t=0;h.per=5.4+rr(0,2.2);}}}}
// ---------------------------------------------------------------- the girl who was never found (T7-25..30) and the way back through the burning part of the town
const GIRL_AT=[-113.4,43.3];
addInter(-113.4,43.3,2.6,'Позвать девочку',()=>girlScene(),()=>!S.inside&&A4.ph==='girl');
async function girlScene(){A4.ph='girlT';S.mode='talk';S.mark=null;const hv=VO.hero,gv=VO.kid;GIRL.on=true;GIRL.x=GIRL_AT[0];GIRL.z=GIRL_AT[1];GIRL.hide=true;GIRL.rot=PI*.7;lookAt(GIRL.x,.75,GIRL.z);CAM.pitch=-.45;
  a4shot(()=>[P.x,1.2,P.z],()=>[GIRL.x,.7,GIRL.z],{d:8,fov:.8});
  await say('Девочка','Дяденька, вы водите? *шёпотом* Мама сказала: прятаться, пока не найдут. А меня никто не находит.',gv);
  S.kneel=true;await say(HERO,'Я нашёл. Значит, ты выиграла. Пошли в церковь, там тепло. Держись за куртку.',hv);GIRL.hide=false;S.kneel=false;
  await say('Девочка','А почему у вас нет жабр? Теперь у всех есть. У мамы есть.',gv);
  await say(HERO,'У меня не выросли. Не смотри туда. Смотри мне в спину.',hv);
  await say('Девочка','Это не страшно. Мама говорит, там внизу тихо. Мама уже ушла, а меня взять забыла.',gv);
  await say(HERO,'(про себя) Она не плачет. Хуже этого я сегодня ничего не видел.',hv);
  a4shotEnd();GIRL.follow=true;A4.ph='escort';A4.esc=0;S.mode='play';S.cp=[-100,43];S.cpRoom=null;
  setObj('Отвести девочку в церковь. Дорога на север — мимо горящего склада. Не бегите под крышей, когда она скрипит.');S.mark=[-87,-11.8,null];}
function girlFollow(dt){if(!GIRL.on||!GIRL.follow||S.mode==='credits')return;const d=hypot(P.x-GIRL.x,P.z-GIRL.z);GIRL.mv=0;
  if(d>1.5){const tx=P.x-sin(P.rot)*1.1+cos(P.rot)*.5,tz=P.z-cos(P.rot)*1.1-sin(P.rot)*.5;if(goDir(GIRL,tx,tz,max(3,d*1.5),dt)===false&&d>10){GIRL.x=tx;GIRL.z=tz;}GIRL.mv=1;}else GIRL.rot=atan2(P.x-GIRL.x,P.z-GIRL.z);
  GIRL.far=d>8?(GIRL.far||0)+dt:0;if(GIRL.far>3&&A4.ph==='escort'&&!sub){GIRL.far=-6;say('Девочка','*издали* Дяденька! Не уходите!',VO.kid);}}
async function passageT(){A4.esc=1;const hv=VO.hero,dv=VO.doc;S.mode='talk';
  await say(BD,'Крыша склада держится на честном слове. Под ней — быстро и не останавливаясь.',dv);
  await say(HERO,'Через огонь. Отличный план, доктор. *без улыбки* Идите первым.',hv);
  AD.x=P.x-1;await say(BD,'*оборачивается в дыму* Я всегда иду первым, Крейн. Только это у меня и получается.',dv);S.mode='play';}
async function visionT(){A4.esc=2;const hv=VO.hero,dv=VO.doc;S.mode='talk';S.cp=[-100,4];
  lookAt(-87,8,-14);a4shot(()=>[P.x,1.55,P.z],[-87.5,6.5,-14],{d:9,fov:.95,sh:.2});SFX.stone(1.2);R.flash=.4;
  await say(HERO,'*останавливается* Стойте. Эта улица. Этот угол крыши. Этот дым над колокольней.',hv);
  await say(HERO,'Я это видел. У вас в кабинете, на полу. Город горит — я это уже видел.',hv);
  await say(HERO,'(про себя) Значит, дальше будут крылья над крышами. Не смотри вверх. Не смотри вверх.',hv);
  await say(BD,'*долго смотрит на огонь* Он не лгал мне. Тридцать лет — и ни слова лжи.',dv);
  await say(BD,'Он показывал мне другой конец. Позже. Когда всё это остынет под водой.',dv);
  a4shotEnd();S.mode='play';}
addInter(-87,-11.05,1.9,'Передать девочку бабушке Мэй',()=>deliver(),()=>!S.inside&&A4.ph==='escort');
async function deliver(){A4.ph='deliver';S.mode='talk';S.mark=null;GIRL.follow=false;const hv=VO.hero,dv=VO.doc;SFX.door();await fade(1,350);S.inside='church';P.x=214;P.z=-28.4;P.rot=PI;AD.x=213;AD.z=-29;GIRL.on=false;GIRL.hide=false;lookAt(209.5,1.2,-31);camSnap();
  const g=refBy('Девочка');g.mo=0;await fade(0,450);
  await say('Бабушка Мэй','Господи… Ты откуда, милая? Иди сюда, иди. Ты холодная, как рыба. *осекается*',VO.wom);
  await say(HERO,'Она одна. Мать «ушла вниз». Побудьте с ней.',hv);
  await say('Бабушка Мэй','Побуду, Эдвард. Уж я-то никуда не денусь. *поправляет платок на руках, прячет под ним узловатые пальцы*',VO.wom);
  await say(BD,'Крейн. В вестиарии, в той же тетради Мэттью, на подоконнике лежало ещё три листа. Я не успел сказать. Прочтите.',dv);
  A4.ph='origin';A4.dn2=0;S.mode='play';S.cp=[214,-28.6];S.cpRoom='church';setObj('Прочесть листы Мэттью в вестиарии: 0 / 3');S.mark=[220.2,-43.7,'church'];}
// ---------------------------------------------------------------- 8. episode 6: where the people of Greyhaven come from (T8)
const VD2=[
 {x:306.2,z:4.6,label:'Взять церковную книгу',t:'Церковная книга Грейхейвена, 1692',
  b:'<i>«Лета 1692-го, в месяц Жатвы, пришли мы, двадцать семь семейств, к бухте без имени. Застали тут дюжину дворов. Народ бледный, пастыря не знает, лет своих не считает, речь его никому не внятна. Сети у них полны всякий день, и в шторм они не тонут.<br>Пастор Колби брать у них жён запретил. На другую весну сам венчал первую пару.<br>Наречено место Грейхейвен. Береговых не крестить: сказали, им не надобно».</i>',
  note:'Церковная книга, 1692: до города здесь жил другой народ — бледный, без речи, чьи сети были полны. Потом на них переженились. «Береговых не крестить: им не надобно».',after:[[HERO,'Здесь кто-то жил до города. Потом город на них переженился.','h']]},
 {x:312.4,z:-3.78,label:'Выдвинуть ящик комода',t:'Книга крещений, 1846',
  b:'<i>«Крещено в сём году девятнадцать младенцев. У одиннадцати за ухом складка, как бы от сети; у матерей их такая же, и у бабок. Повитуха говорит: береговая метка, к добру, такие не тонут.<br>Пастор Э. Мэйхью велел впредь о складке не писать. Пишу последний раз».</i><br><br>Приписка другой рукой: <i>«1871. Великий шторм. Из сорока лодок не вернулись три. На всех трёх были приезжие».</i>',
  note:'Книга крещений, 1846: у одиннадцати из девятнадцати младенцев складка за ухом — «береговая метка, к добру». 1871: шторм унёс только лодки с приезжими.',after:[[HERO,'Складка за ухом «к добру». А шторм забрал только приезжих.','h']]},
 {x:305.4,z:-4.3,label:'Раскрыть папку Э. Б. на полке',t:'Папка Э. Б.: «Откуда»',
  b:'<i>Карандашом, на обороте приходского листа; почерк скачет:</i><br><i>«Тридцать лет я думал, что дар во мне. Он во всех.<br>Береговые жили здесь до всякого счёта. Когда Его запирали, Он успел оставить им долю, как ключ под камнем у порога. Двести лет браков развели её до капли. Её не видно, её не лечат.<br>Сыворотка ничего не даёт. Она будит.<br>„Чужая кровь отторгает“. Я читал это как химию. Это родословная.<br>Почему Грейхейвен? Потому что порог здесь».</i>',
  note:'Папка Э. Б.: «Тридцать лет я думал, что дар во мне. Он во всех. Сыворотка ничего не даёт. Она будит. Почему Грейхейвен? Потому что порог здесь».',after:[[HERO,'Он написал это сегодня, при мне. «Сыворотка ничего не даёт. Она будит».','h']]}];
VD2.forEach((d,i)=>addInter(d.x,d.z,1.5,d.label,()=>i===1?drawerRead(()=>readDoc2(i)):readDoc2(i),()=>S.inside==='vestry'&&A4.ph==='origin'&&!d.seen));
function readDoc2(i){const d=VD2[i];d.seen=1;const lastSheet=++A4.dn2===VD2.length;S.noteCb=async()=>{addNote(d.note);setObj('Прочесть листы Мэттью в вестиарии: '+A4.dn2+' / 3');for(const[w,t,v]of d.after)await say(w,t,V4[v]());if(lastSheet&&A4.ph==='origin')return originTalk();};openNote(d.t,d.b);}
async function originTalk(){A4.ph='talk8';S.mode='talk';S.mark=null;const hv=VO.hero,dv=VO.doc;await wait(.4);
  AD.x=P.x-2.2;AD.z=P.z-.4;AD.rot=atan2(P.x-AD.x,P.z-AD.z);lookAt(AD.x,1.5,AD.z);a4shot(()=>[P.x+sin(P.rot)*.3,1.5,P.z+cos(P.rot)*.3],()=>[AD.x,1.55,AD.z],{d:9,fov:.85,sh:.2});
  await say(HERO,'«Береговые люди». На них женились, и через двести лет у половины города перепонки.',hv);
  await say(BD,'Не у половины. У всех. У большинства так мало, что не видно. Капля в бочке, от деда к внуку.',dv);
  await say(HERO,'Значит, никакая это не болезнь. Это… наследство.',hv);
  await say(BD,'Он оставил его, когда Его запирали. Ключ под порогом. А мы двести лет жили на этом пороге.',dv);
  await say(HERO,'А сыворотка?',hv);
  await say(BD,'Та же капля, только собранная. Я выжал её из своих братьев. Она ничего не создаёт. Она зовёт свою половину.',dv);
  await say(BD,'На Мэттью остатки сыворотки. Кого он коснётся, в том капля узнаёт каплю. Дальше они будят друг друга сами.',dv);
  await say(HERO,'(про себя) «Чужая кровь отторгает». Моя — нет. Я не спросил его почему. Пока не спросил.',hv);
  a4shotEnd();await say(BD,'Вода, Крейн. Дно слушает, а слышно его только с причала. Я должен увидеть, что Он делает с морем, пока она не дошла до церкви.',dv);
  A4.ph='origin2';S.mode='play';CITY.st=3;setObj('Выйти из церкви и дойти до причала. Весь город уже горит и меняется — идите в обход.');S.mark=[214,-26.7,'church'];}
// ---------------------------------------------------------------- 9–10. episode 7: the real plan, the quay, the end of the act (T9, T10)
const PLQ={show:false,x:-88,z:40,rot:0,ph:0,mv:0};
async function quayScene(){A4.ph='quayT';S.mode='talk';S.mark=null;const hv=VO.hero,dv=VO.doc,sh=(w)=>a4shot(()=>[P.x+sin(P.rot)*.3,1.55,P.z+cos(P.rot)*.3],()=>[AD.x,1.55,AD.z],{d:8,fov:w||.85,sh:.15});
  P.x=-88;P.z=52.4;P.rot=0;AD.x=-89.2;AD.z=51.2;AD.rot=0;AD.walk=null;camSnap();CITY.v=1;SFX4.groan(3);
  lookAt(-88,.6,70);a4shot(()=>[P.x,1.5,P.z],[-86,-.2,90],{d:7,fov:1.0,sh:.2});
  await say(HERO,'(про себя) Хью. Стоит в третьем ряду. Руки больше не прячет.',hv);
  sh();AD.rot=PI;P.rot=atan2(AD.x-P.x,AD.z-P.z);
  await say(BD,'Вода поднялась на три ступени. За час. Так не бывает, Крейн. Луна сегодня не та.',dv);
  await say(HERO,'Говорите. Всё, что знаете. Не то, во что верите.',hv);
  await say(BD,'Его заперли давно, до всякого счёта. Те, кто старше Его. Не цепями. Людьми.',dv);
  await say(BD,'Особыми людьми, связанными с Ним, как мы. Береговые были частью замка. И город — часть замка.',dv);
  await say(BD,'Пока капля спит в каждом, замок держит. Если проснётся во всех разом…',dv);
  await say(HERO,'…замок открывается. А город?',hv);
  await say(BD,'Город идёт к Нему. Вниз. Как ключ к скважине. *тише* Дальше я не знаю. Клянусь, не знаю.',dv);
  PLQ.show=true;PLQ.x=-88;PLQ.z=36;PLQ.rot=0;PLQ.walk=[-86.6,49.4];AD.rot=PI;
  a4shot([-87.4,1.6,53.6],()=>[PLQ.x,1.5,PLQ.z],{d:6,fov:.8,sh:.1});await wait(.4);
  await say('Отец Пол','*из тумана; без робы, мокрый по пояс* Клянётся. Он всегда красиво клялся, наш мальчик.',VO.paul);
  sh();await say(HERO,'Где ваше стадо, пастух?',hv);
  a4shot(()=>[P.x,1.55,P.z],()=>[PLQ.x,1.6,PLQ.z],{d:7,fov:.75});
  await say('Отец Пол','*не сразу* Ушли в воду. Все. Я кричал им слово — то самое, сорок лет его берёг. Ни один не обернулся.',VO.paul);
  await say(BD,'Твой «дар повелевать», Пол. Вот они, внизу, у свай. Прикажи им.',dv);
  await say('Отец Пол','*смотрит на воду* Они бы послушали. Если б ты не испортил варево. Это твоя игла, Эдмунд. Твоя!',VO.paul);
  await say(HERO,'Вкололи её вы. Своей рукой. Я видел.',hv);
  await say('Отец Пол','Я хотел народ. Тихий, послушный, мой. А вышло море. Морем не правят, сынок. Его только ждут.',VO.paul);
  await say(BD,'Ты знал, что дар во всех? Что ты такая же капля в бочке, как они?',dv);
  await say('Отец Пол','*усмехается, но улыбка не держится* Я знаю одно: я ещё человек. Последний на этом причале. Завидуйте, господа.',VO.paul);
  await say(HERO,'(про себя) Он прячет руки в рукава. Как пришёл, ни разу не показал ладоней.',hv);
  return finale();}
async function finale(){A4.ph='finale';const hv=VO.hero,dv=VO.doc,wv={pitch:56,vol:.22};
  CITY.v=2;a4shot(()=>[P.x,1.5,P.z],[-86,.2,90],{d:30,fov:1.05,sh:.3});S.shake=.4;SFX4.groan(4);
  for(let i=0;i<60;i++){CITY.sea=min(.8,CITY.sea+.012);CITY.int=min(1,CITY.int+.02);await wait(.1);}
  await say(BD,'Прилив не останавливается. Вода уже над нижним кнехтом. И она тёплая, Крейн. Потрогайте. Тёплая.',dv);
  SFX.roar(5,.5);S.shake=.7;await say(HERO,'Что там гремит? Неба не видно. Какой может быть гром?',hv);
  await say(BD,'Это не небо. Это дно. Оно… поворачивается.',dv);
  a4shot(()=>[P.x,1.65,P.z],[-30,24,230],{d:12,fov:1.15,sh:.25});CITY.tw=.01;for(let i=0;i<50;i++){CITY.tw=min(1,CITY.tw+.016);CITY.sea=min(1,CITY.sea+.003);await wait(.1);}
  await say(HERO,'(про себя) На горизонте огни. Зелёные. Для кораблей стоят слишком ровными рядами.',hv);
  S.shake=.5;SFX4.groan(4);await say('Шёпот','…ты… видел… огонь… теперь… увидишь… воду…',wv);
  await say(BD,'Башни. Мои башни, Крейн. Он поднимает их… или опускает нас. Я уже не понимаю, где верх.',dv);
  PLQ.walk=[-88,38];await say('Шёпот','…двое… одна… кровь… иди…',wv);
  $('rec').style.display='block';await say(HERO,'*на груди снова загорается красный огонёк камеры* Снимаю.',hv);
  await wait(1.2);return actCard();}
function actCard(){S.hud=false;for(const id of ['hud','gear','rec','prompt'])$(id).style.display='none';const c=$('chap');c.innerHTML='<div><small>Конец четвёртого акта</small><b>АКТ V</b><i>Последний прилив</i><em style="display:block;margin-top:18px;font-size:19px;opacity:.8;font-style:italic">Море не приходит. Море возвращается за своим.</em></div>';c.style.opacity=1;A4.card=9;}
function cardTick(dt){if(A4.card>0){A4.card-=dt;if(A4.card<=0){A4.card=-1;$('chap').style.opacity=0;$('rec').style.display='none';S.act4end=1;act5Start();}}}
// ---------------------------------------------------------------- the town's sound: hum, wet creaks, far cries, crashes, the bell, the sea (grows with CITY.int)
function citySnd(dt){const k=CITY.int,I=S.inside?.35:1,sn=CITY.snd;if(S.mode==='credits'||k<=0)return;
  sn.hum=(sn.hum||0)-dt;if(sn.hum<=0){sn.hum=3.6;tone(41,4.6,{type:'sine',vol:(.02+.06*k)*I,att:1.6});tone(43.7,4.6,{type:'sine',vol:(.015+.05*k)*I,att:1.8});if(k>.35)tone(82,4,{type:'triangle',vol:.02*k*I,att:2,lp:200});}
  sn.sea=(sn.sea||0)-dt;if(sn.sea<=0){sn.sea=2.4;noise(3.2,{f:200+260*k,to:90,type:'lowpass',vol:(.025+.08*k+.06*CITY.sea)*I,att:1.2});}
  sn.wet=(sn.wet||0)-dt;if(sn.wet<=0){sn.wet=rr(1.2,3.6)/(.4+k*1.6);if(k>.15&&Math.random()<.75){const w=Math.random();w<.5?SFX4.wet(.8+Math.random()):w<.8?SFX4.drip():SFX4.gasp();}}
  if(k>.3){sn.cry=(sn.cry||0)-dt;if(sn.cry<=0){sn.cry=rr(4,11)/(k+.2);tone(rr(280,520),rr(.9,1.6),{type:'sine',vol:(.02+.04*k)*I,to:rr(200,380),att:.15,lp:900,delay:rr(0,.4)});if(k>.55&&Math.random()<.5)scream(.1+.1*k);}}
  if(k>.5){sn.cr=(sn.cr||0)-dt;if(sn.cr<=0){sn.cr=rr(5,14);if(Math.random()<.5)glassBreak();else{SFX.thud();noise(.8,{f:700,to:200,vol:.08*I,type:'bandpass',q:2,delay:.1});}}}
  if(CITY.st>=3){sn.bell=(sn.bell||0)-dt;if(sn.bell<=0){sn.bell=6.2;tone(196,3.4,{type:'sine',vol:.09*I,att:.01,to:190});tone(196*2.76,2.4,{type:'sine',vol:.035*I,att:.01});tone(196*1.5,3,{type:'sine',vol:.03*I,att:.01});}}
  if(CITY.v>=2){sn.rm=(sn.rm||0)-dt;if(sn.rm<=0){sn.rm=rr(3.6,7);tone(30,3.4,{type:'sawtooth',vol:.12,lp:110,att:.8,to:24});noise(2.4,{f:90,type:'lowpass',vol:.12,att:.6});}}}
// ---------------------------------------------------------------- per-frame (called from act4Play) and drawing hooks
// the meshes of every deep-one stage are built one per frame in advance (the first appearance of a person must not stall the frame)
const WARM=[];
function warmStart(){crwInit();const seen={};for(const c of[...REF,...CRW])if(c.bn&&!seen[c.bn]){seen[c.bn]=1;for(let s=1;s<=4;s++)WARM.push([s,c.bn]);}}
function citySceneTick(dt){
  if(S.mode==='credits')return;
  refTick(dt);
  if(PLQ.show){if(PLQ.walk){const w=PLQ.walk,ex=w[0]-PLQ.x,ez=w[1]-PLQ.z,d=hypot(ex,ez);if(d>.15){const s=min(d,1.5*dt);PLQ.x+=ex/d*s;PLQ.z+=ez/d*s;PLQ.mv=1;PLQ.ph+=dt*3.4;faceTo(PLQ,atan2(ex,ez),dt,4);}else{PLQ.mv=0;PLQ.walk=null;faceTo(PLQ,PI*.5*0,dt,3);}}}
  citySnd(dt);cardTick(dt);
}
function cityPlay(dt){if(!A4.on)return;const ph=A4.ph;
  if(WARM.length){const w=WARM.shift();deepSet(w[0],w[1]);}if(!A4.warm&&(A4.ph==='street'||A4.ph==='door'||A4.ph==='first'||A4.ph==='vestry')){A4.warm=1;warmStart();}
  if(CITY.st>=2){CITY.t+=dt;if(CITY.st>=2&&CITY.ts[2]==null)CITY.ts[2]=0;}
  CITY.int=max(CITY.int,CITY.st>=3?.75:CITY.st>=2?.4+.3*sstep(0,40,CITY.t):CITY.st>=1?.15:0);if(CITY.st>=3)CITY.fire=min(1,CITY.fire+dt*.045);
  if(CITY.st>=2)CITY.flood=max(CITY.flood,min(1,.05+(CITY.st>=3?(CITY.t-(CITY.ts[3]||0))*.012:0)));
  if(CITY.v<1&&CITY.st>=3)CITY.sea=max(CITY.sea,min(.12,(CITY.t-(CITY.ts[3]||0))*.002));
  if(CITY.st>=1)for(const c of CRW)crwUpd(c,dt);
  if(A4.ph==='market'||A4.ph==='girl'||A4.ph==='escort'||A4.ph==='origin2'||A4.ph==='quay'){crwPush(dt);crwBark(dt);hzTick(dt);}

  if(GIRL.on&&A4.ph==='escort')girlFollow(dt);
  if(S.mode!=='play'||S.inside)return;
  if(ph==='market'){
    if(!A4.cs0&&P.x<-80&&P.z>-6){A4.cs0=1;S.cp=[-99,-4];CITY.t3=0;}
    if(!A4.t17&&CITY.st>=2&&CRW.some(c=>c.on&&c.beh==='walk'&&hypot(c.x-P.x,c.z-P.z)<11)){A4.t17=1;qSay([[HERO,'(про себя) Никто не нападает. Никто не кричит «бей». Они просто меняются. Посреди фразы.',VO.hero]]);}
    if(!A4.t10&&hypot(P.x+99,P.z-3)<8){A4.t10=1;qSay([['Голос из толпы','В церковь! Там засов, там отец… *осекается* Там засов.',VO.vil]]);}
    if(P.z>12&&S.cp[1]<12)S.cp=[-100,12];
    if(P.z>25&&P.x<-85)cityCatastrophe();}
  if(ph==='escort'){if(P.z<30&&S.cp[1]>30)S.cp=[-100,30];if(!A4.esc&&P.z<27&&P.z>12)passageT();if(A4.esc===1&&P.z<11)S.cp=[-100,10];if(A4.esc===1&&P.z<3.5)visionT();
    if(A4.esc===2&&P.z<-3)S.cp=[-99,-5];}
  if(ph==='origin2'||ph==='quay'){if(ph==='origin2'&&!S.inside){A4.ph='quay';S.mark=[-88,55,null];}}
  if(A4.ph==='quay'){if(P.z>31&&S.cp[1]<31)S.cp=[-100,31];if(P.z>12&&S.cp[1]<12)S.cp=[-100,12];if(!A4.t22&&P.z>34){A4.t22=1;qSay([[BD,'*считает шёпотом* Прилив должен быть через четыре часа. А вода уже у рынка.',VO.doc]]);}
    if(P.z>50.6&&abs(P.x+88)<5)quayScene();}
  if(A4.ph==='girl'&&P.z>36&&!GIRL.on){GIRL.on=true;GIRL.x=GIRL_AT[0];GIRL.z=GIRL_AT[1];GIRL.hide=true;GIRL.rot=PI*.7;}}
// the second stage ends: the sky turns, fires start, hunters leave their holes, the bell rings
function cityCatastrophe(){if(CITY.st>=3)return;CITY.st=3;CITY.ts[3]=CITY.t;hzInit();for(const c of CRW)if(c.hunter){c.on=true;c.x=c.hx;c.z=c.hz;c.hs='idle';}
  SFX.roar(4.2,.6);S.shake=.6;S.cp=[-100,24];A4.ph='girl';setObj('Дойти до крана на пристани: оттуда кто-то тихо зовёт. По дороге бродят изменившиеся — держитесь за укрытиями, не бегите без нужды.');S.mark=[-113.4,43.3,null];
  GIRL.on=false;qSay([[HERO,'Склад горит. Лампа упала, и никто её не поднял.',VO.hero],['В порту','*длинный низкий звук, как рог; на миг стихает всё, даже огонь*',{pitch:40,vol:.22,dur:3.4}],[HERO,'(про себя) Колокол новой церкви звонит. Ветра нет. Звонарь за засовом.',VO.hero]]);
  toast('Что-то горит. По дороге бродят те, кто уже изменился: <b>не шумите</b>, держитесь за укрытиями.',6);}
// hooks for the ordinary draw (5f a4World)
function cityWorld(){drawCity();drawCrowd();drawCityActors();}
function cityRespawn(){if(!CITY.on)return;for(const c of CRW)if(c.hunter&&c.on){c.x=c.hx;c.z=c.hz;c.hs='idle';c.seen=0;c.pi=0;}
  if(A4.ph==='escort'&&GIRL.on){GIRL.x=P.x-1;GIRL.z=P.z-1;}for(const h of CITY.hz){h.ph=-1;h.t=0;}}
// ---------------------------------------------------------------- dev stages
const CITYST=['act4_first_change','act4_market','act4_city','act4_escort','act4_revelation','act4_quay','act4_finale'];ACT4ST.push(...CITYST);STAGES.push(...CITYST);
function citySkip(st){CITY.on=true;crwInit();cityMeshes();hzInit();REF.forEach(c=>{c.mo=c.goal=0;c.hide=0;});
  const out=(x,z)=>{S.inside=null;P.x=x;P.z=z;P.rot=PI;AD.show=true;AD.x=x+1.2;AD.z=z+.5;A4.follow=true;S.cp=[x,z];S.cpRoom=null;};
  if(st==='act4_first_change'){S.inside='vestry';P.x=303.7;P.z=0;P.rot=PI/2;AD.x=303;AD.z=-.9;A4.ph='first';A4.barred=true;S.mark=null;setObj('Вернуться в церковь. Что-то происходит с людьми.');S.cp=[303.7,0];S.cpRoom='vestry';}
  else if(st==='act4_market'){S.inside='church';P.x=214;P.z=-28.6;P.rot=PI;AD.x=213;AD.z=-29;A4.ph='fc';firstChanges();}
  else if(st==='act4_city'){CITY.st=2;CITY.t=0;CITY.ts[2]=0;out(-99,18);A4.ph='market';A4.barred=false;setObj('Догнать Хью. Он пошёл по дороге к причалу.');}
  else if(st==='act4_escort'){CITY.st=3;CITY.ts[3]=0;CITY.fire=1;CITY.t=60;out(-100,42);GIRL.on=true;GIRL.x=-101;GIRL.z=43;GIRL.follow=true;A4.ph='escort';A4.esc=0;for(const c of CRW)if(c.hunter){c.on=true;c.x=c.hx;c.z=c.hz;}
    setObj('Отвести девочку в церковь. Дорога на север — мимо горящего склада.');S.mark=[-87,-11.8,null];}
  else if(st==='act4_revelation'){CITY.st=3;CITY.fire=1;A4.ph='origin';A4.dn2=0;VD2.forEach(d=>d.seen=0);S.inside='vestry';P.x=303.7;P.z=0;P.rot=PI/2;AD.x=303;AD.z=-.9;S.cp=[303.7,0];S.cpRoom='vestry';setObj('Прочесть листы Мэттью в вестиарии: 0 / 3');}
  else if(st==='act4_quay'){CITY.st=3;CITY.ts[3]=0;CITY.fire=1;CITY.t=120;CITY.int=.9;out(-98,10);A4.ph='quay';for(const c of CRW)if(c.hunter){c.on=true;c.x=c.hx;c.z=c.hz;}setObj('Дойти до причала. Он на юге, за амбарами.');S.mark=[-88,58,null];}
  else if(st==='act4_finale'){CITY.st=3;CITY.ts[3]=0;CITY.fire=1;CITY.t=160;CITY.int=1;out(-88,52);A4.ph='quay';P.rot=0;}
  camSnap();}
