// ================================================================ ACT IV — «Город утонувших»
// 1) the deep ones: rig parts deep1..deep4_* (tools/zov_lib.py, deep_one cut by region tags) and a continuous morph 0..4 on the ordinary jointed rig
// 2) the mutants' crowd, the city's stages and the episodes (below)
// morph m: 0 a man, 1 scales on neck/hands, 2 gills, fins and webbed fingers, 3 a fish face and torn clothes, 4 a deep one. Between two stages the rig itself
// changes shape continuously (hunch, longer arms, wider head, bent knees: moRig) while the two meshes are cross-dissolved (drawMorph).
const DEEPS={};
function deepPal(bn){const h=HUMS[bn];if(!h)return null;const sl=H(h.sl),cf=h.cf?H(h.cf):dk(sl,.78),tr=H(h.tr||h.st||'#33302c');
  const o={cloth:sl,cloth2:cf,cuff:cf,trousers:tr,rag:dk(sl,.85),rag2:dk(tr,1.1),rag_in:dk(sl,.4),rag_dirt:dk(sl,.55)};
  const hd=getModel(bn+'_head');if(hd)hd.names.forEach((n,i)=>{if(/hair|brow|lash/.test(n))o[n]=hd.pal[i];});return o;}   // the hair keeps its colour until it falls out
function deepSet(st,bn){const key=st+'|'+(bn||'');if(DEEPS[key])return DEEPS[key];const n=p=>'deep'+st+'_'+p,pal=bn?deepPal(bn):null,mm=nm=>modelMesh(nm,pal?{pal}:null),sd=p=>[mm(n(p+'_R')),mm(n(p+'_L'))];
  if(!getModel(n('body')))return null;
  const D=DEEPS[key]={seg:true,model:true,sd:SEGN++,bn:'deep'+st,body:mm(n('body')),head:mm(n('head')),jaw:mm(n('jaw')),lids:null,arm:{up:sd('au'),lo:sd('al')},hand:sd('hd'),fing:sd('fg'),fist:sd('fg'),
    leg:{up:sd('lu'),lo:sd('ll'),foot:sd('ft')},wpn:null,sh:[.2,1.4],hip:[.095,.9],neck:RIG.headZ-.12,kz:1,w:1,f:false,skirt:false};
  if(st===1&&bn==='matt_body')Object.assign(D,{body:CHF.matt.body,arm:CHF.matt.arm,leg:CHF.matt.leg,sh:CHF.matt.sh,hip:CHF.matt.hip,neck:CHF.matt.neck,skirt:CHF.matt.skirt,w:CHF.matt.w,kz:CHF.matt.kz});   // the cassock holds out through the first stage
  return D;}
// builds of the deep ones: sc = body scale, hu = hunch, al = arm length, hw = head width, kn = bent knees
const MV={std:{sc:[1,1,1],hu:1,al:1,hw:1,kn:1},lanky:{sc:[.9,1.13,.9],hu:.8,al:1.3,hw:.88,kn:.8},mass:{sc:[1.2,.97,1.2],hu:1,al:.95,hw:1.18,kn:1.1},
  hunch:{sc:[1,.96,1],hu:1.7,al:1.12,hw:1,kn:1.3},long:{sc:[.98,1.04,.98],hu:1.2,al:1.65,hw:1.05,kn:1},stub:{sc:[1.1,.9,1.1],hu:1.3,al:1.05,hw:1.25,kn:1.4}};
// the rig's reshaping for a morph value m (continuous): drawChar params
function moRig(m,v){v=v||MV.std;const u=m/4,s2=sstep(1.4,4,m);return{hunch:v.hu*(.03*m+.2*s2),al:1+(.035*m+.12*s2)*(v.al-.8)*2.2*.5+(v.al-1)*u*.6,sw:1+.025*m,hs:[1+.03*m*v.hw,1-.018*m,1+.02*m],
  crouch:.14*sstep(1,4,m)*v.kn,sc3:[lerp(1,v.sc[0],u),lerp(1,v.sc[1],u),lerp(1,v.sc[2],u)],stride:1+.09*m};}
// a person turning (or turned): e.base the ordinary rig, e.bn its body name, e.v a build, e.wk pose memory per stage. Two meshes dissolve into each other:
// the first stays solid while the next grows in over it, then the old one thins out (no pop where it was bigger)
function drawMorph(e,m,x,y,z,rot,p){p=p||{};m=clamp(m,0,4);const k=min(3,floor(m)),f=m>=4?1:m-k,A_=k?deepSet(k,e.bn):e.base,B_=deepSet(k+1,e.bn);if(!A_||!B_)return drawChar(e.base,x,y,z,rot,Object.assign({who:e},p));
  const w=e.wk||(e.wk=[{},{},{},{},{}]),q0=Object.assign(moRig(m,e.v),p),go=(ch,who,a)=>{const q=e.ks&&ch!==e.base?Object.assign({},q0,{sc3:q0.sc3.map(s=>s*e.ks)}):q0;if(a<.012){if(m>0&&m<4){const od=draw;draw=()=>{};try{drawChar(ch,x,y,z,rot,Object.assign({who,noBlob:true},q));}finally{draw=od;}}return;}   // the hidden stage keeps its pose memory, so it joins without a lag
    if(a>.99)return drawChar(ch,x,y,z,rot,Object.assign({who},q));
    const od=draw;draw=(mm,mt,o,al,md)=>od(mm,mt,o,(al==null?1:al)*a,md);try{drawChar(ch,x,y,z,rot,Object.assign({who,noBlob:true},q));}finally{draw=od;}};
  if(m>=4)return go(B_,w[4],1);
  if(f<.55){go(A_,w[k],1);go(B_,w[k+1],f/.55);}else{go(B_,w[k+1],1);go(A_,w[k],1-(f-.55)/.45);}}
// ---------------------------------------------------------------- sounds of the change
const SFX4={
  skin(){for(let i=0;i<5;i++)noise(.02,{f:2400+Math.random()*2200,type:'bandpass',q:4,vol:.07,delay:i*.07+Math.random()*.05});},
  bone(){tone(70+Math.random()*30,.12,{type:'square',vol:.1,to:45,lp:600});noise(.05,{f:1200,type:'bandpass',q:2,vol:.12});},
  wet(d=1.2){noise(d,{f:500,to:180,vol:.14,att:.15,type:'bandpass',q:3});for(let i=0;i<4;i++)tone(180+Math.random()*120,.12,{vol:.05,to:90,delay:i*d/5});},
  tear(){noise(.45,{f:2600,to:700,vol:.2,att:.02,type:'bandpass',q:1.5});noise(.3,{f:4000,type:'highpass',vol:.08,delay:.1});},
  groan(d=2){tone(58,d,{type:'sawtooth',vol:.22,to:40,lp:260,att:.4});tone(87,d,{type:'sawtooth',vol:.1,to:55,lp:300,att:.5});},
  gasp(){noise(.4,{f:1800,to:600,vol:.14,att:.08,type:'bandpass',q:1});},
  drip(){tone(1500+Math.random()*500,.05,{vol:.05,to:900});tone(700,.08,{vol:.03,delay:.04});}};
// ---------------------------------------------------------------- 1. the end of act III: Matthew turns (called from chapelScene in 5d-act3.js)
// Paul's serum in the priest: nothing at first, then a slow change in front of two bound men. MT.mo is the morph value 0..4 (drawMorph) moved at MT.rate
// per second toward MT.goal; the camera is directed by a4shot(); the lines are set between the beats. No credits here: the scene runs on into act IV.
MV.matt={sc:[1.1,1.08,1.1],hu:1.35,al:1.45,hw:1.12,kn:1.15};
const MT={on:false,mo:0,goal:0,rate:.1,trem:0,tremG:0,pose:'hurt',kn:0,st:0,quake:0,glow:0,lamps:null,jolt:0,face:null,hide:false};
const MTE={base:CHF.matt,bn:'matt_body',v:MV.matt};
const mtHead=()=>[MATT.x,max(.55,1.72*(1+.08*MT.mo/4)-.62*MT.kn-.2*sstep(1,4,MT.mo)*(1-MT.kn)),MATT.z];
const mrel=(d,l,h)=>{const f=[sin(MATT.rot),cos(MATT.rot)];return[MATT.x+f[0]*d+f[1]*l,h,MATT.z+f[1]*d-f[0]*l];};   // d ahead of him, l to his side
// the director: eye E and target G are points or functions of u (0..1 over d seconds); o.e2/o.g2 slide to a second point
function a4shot(E,G,o={}){const s={t0:S.t,d:o.d||8,fov:o.fov||1.05,fv:o.fv,sh:o.sh||0},at=(v,v2,u)=>typeof v==='function'?v(u):v2?vLerp(v,v2,u):v;
  S.camFn=()=>{const u=sstep(0,1,(S.t-s.t0)/s.d),e=at(E,o.e2,u),g=at(G,o.g2,u),t=S.t,h=(s.sh+MT.quake*1.2)*.012;
    CAM.fp=true;CAM.rate=14;CAM.ge=[e[0]+sin(t*37)*h,e[1]+sin(t*29+1)*h,e[2]+sin(t*41+2)*h];CAM.gt=g;CAM.fov=s.fv?lerp(s.fov,s.fv,u):s.fov;};
  const eyeStart=at(E,o.e2,0);if(!o.soft&&hypot(CAM.eye[0]-eyeStart[0],CAM.eye[2]-eyeStart[2])>3)camSnap();}
function a4shotEnd(){S.camFn=null;CAM.fp=false;CAM.rate=4;}
function mtCross(st){if(st===1){SFX4.skin();SFX4.gasp();}else if(st===2){SFX4.wet(1.8);SFX4.bone();SFX.bubbles();}
  else if(st===3){SFX4.tear();SFX4.bone();setTimeout(SFX4.bone,260);setTimeout(SFX4.bone,520);SFX4.groan(2.4);S.shake=max(S.shake,.25);}}
function mtTick(dt){if(!MT.on)return;MT.mo+=clamp(MT.goal-MT.mo,-dt*MT.rate,dt*MT.rate);MT.trem+=(MT.tremG-MT.trem)*min(1,dt*2);MT.jolt=max(0,MT.jolt-dt*3);
  const st=floor(MT.mo+1e-4);for(let i=MT.st+1;i<=st;i++)mtCross(i);MT.st=st;MT.glow=sstep(.3,3.2,MT.mo)*(.7+.3*sin(S.t*2.6));
  MT.kn+=((MT.pose==='knees'?1:0)-MT.kn)*min(1,dt*(MT.pose==='knees'?2.4:1.6));
  MT.quake=max(0,MT.quake-dt*.12);
  if(S.inside==='chapel'){if(Math.random()<MT.quake*dt*14)dust(rr(284,296),3,rr(-5,5),2,.6,[.5,.5,.45,.3]);if(Math.random()<MT.quake*dt*3)debris(rr(285,295),3.1,rr(-5,5),1,'stone',{sp:.3,vy:0,sz:.1,floor:0});}
  if(MT.face&&!MT.hide){const a=atan2(MT.face.x-MATT.x,MT.face.z-MATT.z);if(typeof faceTo==='function')faceTo(MATT,a,dt,3.5);else MATT.rot=a;}
  if(!PAUL.down&&PAUL.show&&MT.on&&S.inside==='chapel')faceTo(PAUL,atan2(MATT.x-PAUL.x,MATT.z-PAUL.z),dt,5);
  MATT.ph+=dt*(MATT.mv?MATT.sp*2.3:0);}
// Matthew's pose for the moment: drawChar parameters on top of moRig (the rig's own reshaping)
function mtParams(){const t=S.t,tr=MT.trem*(.55+.45*sin(t*27)),R=moRig(MT.mo,MTE.v),o={ph:MATT.ph,mv:MATT.mv},k=MT.kn;let hu=0;
  switch(MT.pose){
    case'hurt':o.aR=-.95;o.eR=1.55;o.cR=1.3;o.aL=-.1+tr*.15;o.cL=.7;o.look=.35*sin(t*.7);break;
    case'stand':o.aR=-.16+tr*.2;o.aL=-.12-tr*.2;o.cR=.8+tr;o.cL=.8+tr;break;
    case'knees':o.aR=-.62+tr*.15;o.aL=-.7-tr*.15;o.eR=.3;o.eL=.3;o.cR=1.3;o.cL=1.3;hu=.3;o.look=0;break;
    case'rise':o.aR=-.5;o.aL=-.4;o.eR=.5;o.eL=.5;o.cR=1.4;o.cL=1.4;hu=.15;break;
    case'face':o.aR=-.7;o.aL=-.55;o.eR=.45;o.eL=.5;o.cR=1.45;o.cL=1.45;hu=.1;break;
    case'claw':o.aR=-1.4;o.aL=-1.25;o.eR=.25;o.eL=.35;o.cR=1.5;o.cL=1.5;break;
    case'run':o.aR=-.9+sin(MATT.ph)*.5;o.aL=-.9-sin(MATT.ph)*.5;o.eR=.8;o.eL=.8;o.cR=1.4;o.cL=1.4;hu=.25;break;
    case'walk':hu=.1;break;
    case'listen':o.look=sin(t*.7)*.9;hu=.05;break;
    case'alert':o.aR=-1.7;o.aL=-1.55;o.aRz=.3;o.aLz=.3;o.cR=1.5;o.cL=1.5;hu=-.1;break;
    case'scratch':o.aR=-1.1+sin(t*5)*.35;o.aL=-1.0-sin(t*5)*.35;o.cR=1.5;o.cL=1.5;hu=.2;break;
    case'roar':o.aR=-1.75;o.aL=-1.6;o.aRz=.35;o.aLz=.35;o.eR=.2;o.eL=.2;o.cR=1.5;o.cL=1.5;hu=-.12;o.look=0;break;}
  const pj=MT.pose;o.jaw=(pj==='roar'?.62:pj==='alert'?.4:pj==='run'?.2+.12*sin(t*9):pj==='face'||pj==='claw'?.24:pj==='hurt'||pj==='knees'?.07+.07*tr:.03+.02*sin(t*1.6))*sstep(0,.6,MT.mo+(pj==='hurt'?.6:0));   // the mouth: panting, pain, the roar
  o.hunch=R.hunch+hu+MT.jolt*.5;o.crouch=max(R.crouch,k);if(k>.05){o.hunch+=.3*k;}return o;}
function drawMatt(x,z,rot,o){const p=Object.assign(mtParams(),o||{});if(MT.mo<.001&&MT.pose==='hurt')return drawChar(CHF.matt,x,0,z,rot,Object.assign({who:MATT},p));
  return drawMorph(MTE,MT.mo,x,0,z,rot,p);}
// a two-leaf chapel door that the priest breaks open
const M_cdoor=(()=>{const g=new Geo(.02),wd=H('#4a3626'),wd2=H('#3e2c20'),ir=H('#2a2e30');for(let i=0;i<5;i++)g.bx(.075+i*.15,0,0,.14,2.05,.07,i%2?wd2:wd);
  for(const y of[.4,1.55])g.bx(.39,y,.05,.76,.1,.025,ir);g.bx(.7,.95,.06,.06,.16,.03,ir);return mesh(g);})();
const A4={on:false,ph:null,lab:null,dr:0,drV:0,knife:null,title:false};
// ---------------------------------------------------------------- the scene (text: scenarist, T1/T2)
const floorSyr={x:290.55,z:-3.55};
const CHP={ed:[290,.95,-1.9],bern:[288.8,1.05,-2]};
const mto=(g,secs)=>{MT.goal=g;MT.rate=max(.02,abs(g-MT.mo)/secs);};
async function matthewTurn(){
  Object.assign(MT,{on:true,mo:0,goal:0,rate:.1,trem:0,tremG:0,pose:'hurt',kn:0,st:0,quake:0,jolt:0,face:PAUL,hide:false});A4.on=true;A4.ph='turn';A4.dr=0;A4.drV=0;P.vis=false;
  Object.assign(MATT,{sp:1.2,faceP:0});PAUL.faceP=0;PAUL.down=false;PAUL.gun=false;PAUL.syr=true;PAUL.spread=false;
  const pv=VO.paul,dv=VO.doc,hv=VO.hero,mv=()=>({pitch:lerp(104,54,sstep(.3,3.6,MT.mo)),vol:lerp(.17,.3,sstep(1,3.5,MT.mo))}),M='Отец Мэттью',PL='Отец Пол',BD='Доктор Бернсон';
  // 1. the needle is out and nothing happens
  a4shot([293.7,1.75,-.3],[290.3,1.2,-4],{d:9,e2:[293.1,1.6,-1.1],sh:.3});PAUL.walk=[290.3,-5.3];await wait(2.2);SFX4.drip();
  mto(.25,9);MT.tremG=.2;a4shot(()=>mrel(1.1,.5,mtHead()[1]+.05),()=>mtHead(),{d:12,fov:.8,sh:.4});
  await say(M,'*держится за шею* …И всё? *смешок, слишком громкий* Комар в июле злее кусает.',mv());
  a4shot([291.5,1.35,-4.7],()=>mrel(0,0,1.65),{d:5,fov:.9});await say(PL,'Не спеши, святой отец. Он никогда не спешит.',pv);
  a4shot([287.6,1.3,-3.3],CHP.bern,{d:7,fov:.8,sh:.35});await say(BD,'Мэттью. Смотри на меня. Сколько пальцев? Мэттью!',dv);
  // 2. the senses go first: a candle too loud, a silence too deep; the skin of the neck and the backs of the hands begins to change
  mto(1.15,16);MT.pose='stand';MT.tremG=.5;
  a4shot(()=>mrel(.5,-.45,1.2),()=>mrel(0,0,1.0),{d:7,fov:.55,sh:.5});await say(M,'Три, Эд. Три. *моргает* Только свеча… Почему она так громко горит?',mv());
  a4shot([289.6,1.05,-3.6],[289.9,.95,-5.2],{d:5,fov:.6,sh:.3});await say(HERO,'(про себя) Свеча горит ровно. Ни треска. Он слушает что-то другое.',hv);
  a4shot(()=>mrel(.9,.45,mtHead()[1]+.1),()=>[mtHead()[0],mtHead()[1]-.1,mtHead()[2]],{d:6,fov:.55,sh:.4});
  await say(M,'*поднимает голову* Тихо стало. Совсем тихо. Эд… так вот как ты слышишь?',mv());
  a4shot([287.7,1.2,-3.4],CHP.bern,{d:8,fov:.7,sh:.5});await say(BD,'Нет. Не так. Жабры — на четвёртый день, речь — на шестой. Так было у всех. У всех до одного.',dv);
  // 3. he jerks upright and prays; the brothers' priest spreads his arms; the voice sinks into the throat
  mto(2.1,17);MT.jolt=.9;MT.quake=.3;MT.tremG=.8;
  a4shot([291.9,1.5,-2.6],()=>mrel(0,0,1.45),{d:5,fov:.95,sh:.6});await say(M,'*встаёт рывком, будто его дёрнули за ворот* Отче наш, сущий… сущий… на небесах…',mv());
  PAUL.spread=true;a4shot([293.2,1.5,-.9],[290.2,1.5,-4.7],{d:6,fov:.9,sh:.4});
  await say(PL,'*раскидывает руки, к двери* Смотрите, братья! Не в подвале, не в котле — в молитве. Вот как Он входит в достойного!',pv);PAUL.spread=false;
  a4shot([287.7,1.25,-3.3],CHP.bern,{d:6,fov:.7,sh:.5});await say(BD,'Минуты, Пол. Не дни — минуты! Ты хоть понимаешь, что ты ему вколол?',dv);
  a4shot([290.6,1.7,-3.1],[290.2,1.75,-4.6],{d:5,fov:.75,sh:.3});await say(PL,'То, что ты сварил, Эдмунд. Своей рукой. Я только донёс.',pv);
  MT.pose='knees';a4shot(()=>mrel(1.3,.3,.6),()=>mtHead(),{d:9,fov:.85,sh:.6});
  await say(M,'Да святится… имя… *голос проваливается вниз, в горло* …тво-о…',{pitch:62,vol:.3});SFX4.wet(1.4);
  // 4. the doctor does not know either
  a4shot(CHP.ed,()=>mtHead(),{d:5,fov:1.05,sh:.8});await say(HERO,'Бернсон. Что с ним? Что это?!',hv);
  a4shot([287.7,1.2,-3.3],CHP.bern,{d:6,fov:.55,sh:.4});await say(BD,'*очень тихо* Я не знаю. Слышите, Крейн? Я. Не знаю.',dv);
  // 5. Paul orders him down; he turns toward the priest with the whole body, like a fish in a tank
  mto(2.9,9);MT.pose='rise';MT.quake=.5;a4shot([290.1,1.7,-3],[290.2,1.75,-4.5],{d:6,fov:.7,sh:.4});
  await say(PL,'Мэттью. Ко мне. *твёрже* На колени, сын мой. Я сказал — на колени!',pv);
  MT.pose='face';MT.face=PAUL;a4shot([292.3,.55,-2.2],()=>mrel(0,0,1.5),{d:7,fov:1.1,sh:.7,e2:[292.0,.7,-2.5]});await wait(1.8);
  mto(3.4,9);await say(M,'От… че… на… *звук без согласных, низкий; в окнах дрожат стёкла*',{pitch:56,vol:.34});S.shake=.6;MT.quake=.7;
  MT.pose='cross';a4shot(()=>mrel(1,.9,1.4),()=>mrel(0,0,1.15),{d:7,fov:.6,sh:.6});await say(HERO,'(про себя) Он крестится. Пальцы срослись в одну лопасть. А он всё равно крестится.',hv);
  PAUL.walk=[290,-5.9];a4shot([290.1,1.7,-2.9],[290.2,1.7,-5.4],{d:6,fov:.7,sh:.5});await say(PL,'*отступает к алтарю* Я крестил тебя, мальчик. Из этой купели. Ты мой. Слышишь? Мой!',pv);
  // 6. he looks at the doctor, then at the door. The shot hits, he does not turn
  MT.pose='stand';a4shot([287.8,1.25,-3],CHP.bern,{d:6,fov:.65,sh:.5});await say(BD,'Мэттью… Это Эд. Ты же всегда мне открывал. Всегда.',dv);
  MT.face=AD;a4shot(()=>mrel(1.3,.4,mtHead()[1]),()=>mtHead(),{d:6,fov:.7,sh:.4});await wait(2.6);
  MT.face={x:290,z:7};mto(4,6);await wait(1.8);
  a4shot([293,1.45,-1.8],[290.4,1.2,-4.8],{d:5,fov:.95,sh:.5});
  await say(PL,'*почти шёпотом* Почему он меня не слышит…',{pitch:70,vol:.22});
  PAUL.syr=false;PAUL.gun=true;A4.syr={...floorSyr};SFX.click();await wait(.8);SFX.shot();S.shake=.9;PAUL.flash=.14;MT.jolt=.3;await wait(.9);
  await say(HERO,'(про себя) Пулю он не заметил. Он заметил дверь.',hv);
  return act4Start();}
// ---------------------------------------------------------------- 2. act IV opens: the title over the live scene, the chapel door, the ropes (text: T2)
const CHAP_HTML=$('chap').innerHTML;
function act4Title(){const c=$('chap');c.innerHTML='<div><small>«За гранью» · выпуск первый</small><b>АКТ IV</b><i>Город утонувших</i></div>';c.style.opacity=1;A4.title=S.fast?.01:6;}
function a4TitleTick(dt){if(A4.title>0){A4.title-=dt;if(A4.title<=0){const c=$('chap');c.style.opacity=0;A4.title=-1.6;}}else if(A4.title<0){A4.title+=dt;if(A4.title>=0){A4.title=0;$('chap').innerHTML=CHAP_HTML;}}}
async function act4Start(){const pv=VO.paul,dv=VO.doc,hv=VO.hero,cv=VO.cult,PL='Отец Пол';A4.ph='chapel';a4Clear();act4Title();
  // the door flies out together with its frame
  MT.pose='roar';MT.face={x:290,z:7};MT.quake=1;
  a4shot([290.9,1.05,-.9],()=>mrel(0,0,mtHead()[1]-.1),{d:3,fov:1.1,fv:.85,sh:1});SFX.roar(4.8,1.25);S.shake=1.1;SFX.stone(1.4);await wait(1.8);
  MT.pose='run';MT.face=null;MATT.sp=4.8;MATT.walk=[290,6.4];
  a4shot([288.9,1.1,-.6],()=>[MATT.x,1.45,MATT.z],{d:3,fov:1.05,sh:.5});
  while(MATT.z<5.4)await wait(.05);
  a4shot([290,1.5,1.2],[290,1.35,7],{d:3,fov:.95,sh:.3});A4.drV=11;SFX.door();SFX.stone(1.6);S.shake=1.6;
  MATT.walk=[290,12];debris(290,1.2,6.8,26,'wood',{vz:4.5,sp:2.4,vy:2,sz:.2});dust(290,1.4,6.6,18,1.5,[.55,.55,.5,.4]);
  while(MATT.z<7.8)await wait(.05);MATT.show=false;MT.hide=true;MT.quake=.2;
  say('Брат в робе','*снаружи* Господи… Отче Пол?! Что это?! ЧТО ЭТО?!',cv);await wait(2.4);scream(.6);await wait(1.6);   // the brothers scatter, torches roll over the stones
  SFX.roar(3,.8);await wait(1.2);a4shot([290,1.5,-1.4],[290,1.4,6],{d:6,fov:1.0,sh:.2});
  PAUL.walk=[290,3.2];await say(PL,'*в пустой проём, вслед* Стой! Он послушен мне! Слышите вы?! Он — мой!',pv);
  await say(PL,'*тише* Вернётся. Голодный пёс всегда возвращается к тому, кто кормил.',pv);
  await say('Доктор Бернсон','Он не голоден, Пол. Ты видел его глаза? Он что-то… вспомнил.',dv);
  a4shotEnd();P.vis=true;S.kneel=true;P.x=290;P.z=-1.9;lookAt(floorSyr.x,.1,floorSyr.z);await wait(.4);
  await say(HERO,'(про себя) Шприц. Пол уронил шприц. Стекло… Ну же. Ну же.',hv);
  return act4Chapel();}
async function act4Chapel(){const pv=VO.paul,dv=VO.doc;A4.ph='chapel2';
  PAUL.rot=PI;await say('Отец Пол','*оборачивается, револьвер в руке дрожит* Вы двое — сидеть. Я… вернусь за вами.',pv);
  await say('Доктор Бернсон','Куда ты, старик? Он и тебя не узнает.',dv);
  PAUL.walk=[290,6.6];await say('Отец Пол','Кто-то должен держать вожжи, Эдмунд. Пусть даже последний человек в этом городе. *уходит в туман*',pv);
  while(walking(PAUL))await wait(.1);PAUL.show=false;
  setObj('Освободиться от верёвок. Шприц Пола лежит на полу.');S.frozen=true;S.mode='play';A4.ph='knife';}
addInter(floorSyr.x,floorSyr.z,3.2,'Дотянуться до шприца',()=>cutRopes(),()=>A4.ph==='knife'&&S.inside==='chapel');
async function cutRopes(){A4.ph='cut';S.frozen=false;S.mode='talk';const dv=VO.doc,hv=VO.hero;
  S.kneel=true;for(let i=0;i<22;i++){P.x+=(290.5-P.x)*.14;P.z+=(-3.1-P.z)*.14;await wait(.06);}SFX.step();
  const pickup=S.t;
  while(!S.fast&&A4.syr&&S.t-pickup<.48){A4.syr.lift=eas((S.t-pickup)/.48);await wait(.015);}
  A4.syr=null;
  for(let i=0;i<4;i++){SFX.swing();noise(.12,{f:1800,type:'bandpass',q:3,vol:.05});await wait(.6);}
  S.tied=false;A4.syr=null;SFX.click();await wait(.6);
  await say(HERO,'*верёвка лопается* Руки. Есть. Повернитесь, доктор.',hv);S.kneel=false;
  await say('Доктор Бернсон','Двадцать лет я считал дни. Сколько дней нужно, чтобы человек перестал быть человеком.',dv);
  await say('Доктор Бернсон','А Мэттью хватило половины молитвы.',dv);
  await say(HERO,'Куда он пошёл?',hv);
  await say('Доктор Бернсон','*растирает запястья* Туда, где люди. В церковь. Там все, кто ему верил.',dv);
  await say(HERO,'(про себя) Женщины. Дети. Засов, который он сам задвигал.',hv);
  await say('Доктор Бернсон','Мне нужно понять, что я сделал, Крейн. Не остановить — понять. Сначала понять.',dv);
  await say(HERO,'Понимайте на ходу.',hv);
  S.mode='play';S.frozen=false;A4.ph='out';setObj('Выйти из часовни. Мэттью пошёл в новую церковь.');}
// ---------------------------------------------------------------- hooks (the episodes below fill them)
function adPose(){const t=S.t,fr=A4.ph==='out'||A4.ph==='street'||A4.ph==='cut'&&!S.tied,tr=sin(t*31)*.03;let look;if(MT.on&&!MT.hide&&!fr){let a=atan2(MATT.x-AD.x,MATT.z-AD.z)-AD.rot;a=((a+PI)%(2*PI)+2*PI)%(2*PI)-PI;look=clamp(a,-1.05,1.05);}
  return fr?{ph:AD.ph,mv:AD.mv}:{crouch:1,aR:-.45+tr,aL:-.4-tr,cR:1.2,cL:1.2,look,hunch:MT.mo>1?.12:0};}
function a4PaulPose(o){if(PAUL.spread){o.aR=-1.2;o.aL=-1.2;o.aRz=.85;o.aLz=.85;o.eR=.2;o.eL=.2;o.armed=false;}}
function act4Tick(dt){if(A4.on)citySceneTick(dt);mtTick(dt);a4TitleTick(dt);a4QTick(dt);PAUL.flash=max(0,(PAUL.flash||0)-dt);
  if(A4.drV){A4.dr+=A4.drV*dt;A4.drV*=1-min(1,dt*2.2);if(A4.dr>1.5){A4.dr=1.5;A4.drV*=-.3;}if(abs(A4.drV)<.25&&A4.dr>1.2)A4.drV=0;}}
// the chapel's changes of light: lamps stutter with the change, the priest glows faintly green, a flash in the revolver's mouth
function a4Lamps(){const on=MT.on&&S.inside==='chapel';if(!MT.lamps){if(!on)return;MT.lamps=LAMPS.filter(l=>l[0]>281&&l[0]<299&&l[2]>-7&&l[2]<7).map(l=>[l,l[3]]);}
  const fl=on?sstep(.5,3.5,MT.mo)*.55+MT.quake*.4:0;MT.lamps.forEach(([l,r],i)=>{l[3]=r*(1-fl*(.5+.5*sin(S.t*43+i*2.1)*sin(S.t*11.3+i)));});if(!on&&MT.lamps)MT.lamps=null;}
function drawAct4(){
  if(A4.lab){const L=A4.lab;for(let i=0;i<(L.n||5);i++){const e=L.e[i%L.e.length];drawMorph(e,L.m!=null?L.m:i,L.x+i*(L.sp||1.3),0,L.z,L.rot==null?PI:L.rot,L.p);}}
  if(A4.on&&S.inside==='chapel'){
    for(const[hx,s]of[[289.25,1],[290.75,-1]])draw(M_cdoor,mM(mT(hx,0,7.02),mRy(s>0?-A4.dr:PI+A4.dr)),.02);
    if(A4.syr){const k=A4.syr;const lift=k.lift||0;
      draw(M_syr,mM(mT(k.x-.18*lift,.065+.43*lift,k.z+.2*lift),mRy(.95+.45*lift),mRx(-.48*lift),mRz(PI),mS(2,2,2)),.012);
      if(A4.ph==='knife'||A4.ph==='chapel2')light(k.x,.35,k.z,2.4+sin(S.t*3)*.5,[.55,.8,.7]);}
    if(MT.on&&!MT.hide){const g=MT.glow;if(g>.01)light(MATT.x,1.3,MATT.z,3+MT.mo*1.3,[.15*g,.7*g,.55*g]);}
    if(PAUL.flash>0)light(PAUL.x+sin(PAUL.rot)*.8,1.5,PAUL.z+cos(PAUL.rot)*.8,9,[1,.82,.5]);
    a4Lamps();}
  else if(MT.lamps)a4Lamps();
  if(A4.on)a4World();}
// ================================================================ helpers shared by the episodes
async function enterRoom(room,x,z,rot){S.mode='talk';SFX.door();await fade(1,350);S.inside=room;P.x=x;P.z=z;P.rot=rot;CAM.pitch=0;if(AD.show){AD.x=x-sin(rot)*1.4+cos(rot)*.8;AD.z=z-cos(rot)*1.4-sin(rot)*.8;}camSnap();await fade(0,450);S.mode='play';}
const A4Q=[];let a4qd=0;
function qSay(list){for(const l of list)A4Q.push(l);}
function a4QTick(dt){a4qd-=dt;if(a4qd>0||sub||!A4Q.length)return;const[w,t,v]=A4Q.shift();say(w,t,v);a4qd=.7;}
const V4={h:()=>VO.hero,d:()=>VO.doc,w:()=>VO.wom,v:()=>VO.vil,k:()=>VO.kid};
const BD='Доктор Бернсон';
// ---------------------------------------------------------------- 3. episode 1, the street: the priest ahead of the hero along the road, the town behind its shutters (text: T3)
// Matthew is not hunting: he walks to the church, stops to listen, once looks back. Stay behind him and out of his sight; if he notices, run and break the line of sight.
const MWK={on:false,st:'walk',wi:0,t:0,seen:0,lost:0,held:{},path:[],stop:{},step:0,turn:0};
const MW_ROAD=[[24,-8.6],[8,-8.4],[-12,-8.4],[-30,-8.4],[-50,-8.4],[-68,-8.4],[-84,-8.6],[-87,-10.6]];
const MW_STOP={2:5,4:7,6:4};
const MW_QUAY=[[-87,-8.6],[-100,-8.4],[-100,12],[-100,30],[-96,43]];
function mwReset(i){Object.assign(MWK,{on:true,st:'walk',wi:i,t:0,seen:0,lost:0,held:{},path:MW_ROAD,stop:MW_STOP,turn:0});const w=MWK.path[max(0,i-1)];
  Object.assign(MATT,{show:true,x:w[0],z:w[1],rot:-PI/2,walk:null,sp:2,mv:0});MT.hide=false;MT.on=true;MT.mo=MT.goal=4;MT.pose='walk';MT.face=null;MT.kn=0;MT.quake=0;}
function mwStep(k){if(k>.05){noise(.16,{f:260,to:110,vol:.22*k});tone(52,.22,{vol:.25*k,to:36});if(Math.random()<.5)noise(.06,{f:2400,type:'bandpass',q:2,vol:.05*k,delay:.08});}}
function mwPlay(dt){if(!MWK.on||!MATT.show)return;const M=MATT,dx=P.x-M.x,dz=P.z-M.z,dp=hypot(dx,dz);M.mv=0;
  const sees=()=>{const seeR=S.crouch?5.5:P.running?15:10.5;let da=atan2(dx,dz)-M.rot;da=((da+PI)%(2*PI)+2*PI)%(2*PI)-PI;
    return{vis:dp<seeR&&abs(da)<(MWK.st==='listen'?1.7:1.15)&&los(M.x,M.z,P.x,P.z,false),hear:dp<(S.crouch?1.8:P.running?6:3.6),r:seeR};};
  const go=(w,sp)=>{const ex=w[0]-M.x,ez=w[1]-M.z,d=hypot(ex,ez);if(d<.6)return true;const s=min(d,sp*dt);M.x+=ex/d*s;M.z+=ez/d*s;faceTo(M,atan2(ex,ez),dt,3);M.mv=1;M.ph+=dt*sp*2.3;return false;};
  if(MWK.st==='walk'||MWK.st==='listen'||MWK.st==='search'){
    if(S.mode==='play'&&!S.inside){const q=sees();if(q.vis||q.hear)MWK.seen=min(1.2,MWK.seen+dt*(q.vis?1.5:1)*(1.3-dp/q.r*.7));else MWK.seen=max(0,MWK.seen-dt*.7);
      if(MWK.seen>=1){MWK.st='alert';MWK.t=.9;MWK.seen=1;MT.pose='alert';SFX.roar(2.2,1.1);S.shake=.5;toast('<b>Он заметил вас.</b> Бегите — разорвите линию взгляда.',3.5);}}
    else MWK.seen=max(0,MWK.seen-dt*.7);}
  if(MWK.st==='walk'){MT.pose='walk';const w=MWK.path[MWK.wi];
    if(!w){MWK.st=MWK.path===MW_ROAD?'church':'gone';MWK.t=0;}
    else if(go(w,2.0)){if(MWK.stop[MWK.wi]&&!MWK.held[MWK.wi]){MWK.held[MWK.wi]=1;MWK.st='listen';MWK.t=MWK.stop[MWK.wi];MWK.turn=MWK.wi===4?1:0;MWK.rot0=M.rot;}else MWK.wi++;}}
  else if(MWK.st==='listen'){MT.pose='listen';MWK.t-=dt;if(MWK.turn){const k=MWK.t/MWK.stop[MWK.wi];M.rot=MWK.rot0+PI*sstep(.8,.6,k)*sstep(.1,.3,k);}if(MWK.t<=0){MWK.st='walk';MWK.wi++;}}
  else if(MWK.st==='church'){MT.pose='scratch';faceTo(M,PI,dt,4);MWK.t+=dt;if(MWK.t>1&&MWK.t<1.3)SFX.thud();if(Math.floor(MWK.t*1.4)!==Math.floor((MWK.t-dt)*1.4)){noise(.9,{f:1500,to:420,vol:.1*clamp(1.2-dp/50,0,1),type:'bandpass',q:2});}
    if(MWK.t>16&&dp>0&&(A4.ph==='street'||A4.ph==='door')&&hypot(P.x-M.x,P.z-M.z)<34||MWK.t>60){MWK.st='walk';MWK.path=MW_QUAY;MWK.wi=0;MWK.held={};MWK.stop={};MT.pose='walk';}}
  else if(MWK.st==='alert'){MWK.t-=dt;faceTo(M,atan2(dx,dz),dt,10);if(MWK.t<=0){MWK.st='chase';MWK.lost=0;MT.pose='run';}}
  else if(MWK.st==='chase'){MT.pose='run';const m0=hypot(M.x,M.z);goDir(M,P.x,P.z,4.7,dt);M.ph+=dt*4.7*1.2;
    if(dp<1.25&&S.mode==='play'){MWK.st='search';MWK.t=5;die(M);return;}
    if(!los(M.x,M.z,P.x,P.z,false)||S.inside)MWK.lost+=dt;else MWK.lost=max(0,MWK.lost-dt*2);
    if(MWK.lost>3.6||dp>34||S.inside){MWK.st='search';MWK.t=4;MT.pose='listen';MWK.seen=0;}}
  if(MWK.st==='search'){MT.pose='listen';MWK.t-=dt;if(MWK.t<=0){MWK.st='walk';MT.pose='walk';}}
  if(M.mv){MWK.step-=dt;if(MWK.step<=0){MWK.step=MWK.st==='chase'?.3:.62;mwStep(clamp(1.1-dp/45,0,1));}}}
function act4Respawn(){cityRespawn();if(!MWK.on)return;const x=S.cp[0]-24;let i=MWK.path.findIndex(w=>w[0]<x);if(MWK.path===MW_ROAD){mwReset(i<0?MWK.path.length-1:max(1,i));MWK.held={};MWK.st='walk';}else{MWK.st='walk';MWK.wi=min(MWK.path.length-1,MWK.wi);}A4Q.length=0;}
// the beats on the road: Edward and the doctor talk as they walk, the town speaks from behind its shutters
const BEATS=[
 {x:20,l:[[HERO,'Тихо. Для комендантского часа слишком тихо. Где ваши братья?','h'],[BD,'Видели то же, что и мы. Факелы бросили у часовни. Сидят по домам, за засовами.','d']]},
 {x:4,l:[[HERO,'(про себя) На мостовой мокрый след. Широкий. Ведёт к рынку.','h'],[BD,'Пахнет отливом. Посреди улицы, за милю от воды.','d']]},
 {x:-16,l:[[HERO,'Сколько у нас времени, доктор? Честно.','h'],[BD,'Честно? Двадцать лет я точно знал, сколько. Сегодня не знаю ничего.','d']]},
 {x:-34,l:[[HERO,'(про себя) Фонарь у колодца погнут. На высоте плеча.','h'],[BD,'Держитесь середины улицы. Он не охотится, он куда-то идёт. Не вставайте у него на пути.','d']]},
 {x:-54,l:[['Женщина за ставней','Мама, там человек… Нет. Не смотри. Не смотри, я сказала.','w'],['Голос из окна','Это ж отец Мэттью! Я по сутане узнал. Только по сутане…','v'],['Мальчишка на заборе','Мам, он пел? Он так странно пел. Как в ракушке.','k'],['Старик на крыльце','*не уходит с крыльца* Всю жизнь ждал. Думал, страшнее будет. *закрывает дверь не сразу*','v']]}];
function a4Beats(){if(A4.ph!=='street')return;for(const b of BEATS)if(!b.done&&P.x<b.x&&P.x>b.x-30&&!S.inside){b.done=1;qSay(b.l.map(([w,t,v])=>[w,t,V4[v]()]));}}
// ---------------------------------------------------------------- 4. episode 2, the new church: the people behind the bolt (text: T4)
async function streetStart(){A3.ph='act4';A4.ph='street';A4.follow=true;S.cp=[26,-10.4];S.cpRoom=null;Object.assign(AD,{show:true,x:P.x+1.2,z:P.z+.6,walk:null,pose:'walk'});
  mwReset(1);BEATS.forEach(b=>b.done=0);setObj('Дойти до новой церкви. Мэттью пошёл туда, где люди. Держитесь за ним — не вплотную.');S.mark=[-87,-10.6,null];
  toast('Мэттью идёт по улице впереди. Не приближайтесь: <b>присядьте</b> (<span class="kb">C</span>), если он остановится и оглянется.',6);}
const REF=[
 {k:'w',v:6,x:209,z:-30,rot:PI,pose:'sit',name:'Бабушка Мэй',vo:'wom',bk:['Мой Дэнни тоже задавал вопросы. Как вы. А потом сказали: уехал. Двенадцать лет ни письма.','Доктор, вы же его тогда от кашля лечили. Может, он вам писал? Хоть строчку?']},
 {k:'w',v:4,x:211.6,z:-31.6,rot:PI,pose:'hug',name:'Женщина с дочкой',vo:'wom',bk:['*прижимает дочь* Она с вечера не моргает. Я считала. Это от страха, да? Скажите, что от страха.']},
 {k:'k',v:1,x:212.8,z:-31.6,rot:PI,pose:'sit',name:'Девочка',vo:'kid',bk:['Мам, а мне не страшно. Там, внизу, кто-то поёт.']},
 {k:'m',v:FM[1],x:216.4,z:-30,rot:PI,pose:'sit',name:'Мужчина у церкви',vo:'vil',bk:['Мы пять лет ходили сюда, чтобы не ходить к Полу. Думали, тут другой Бог.','*тише* А Бог, выходит, один. Дверь только другая.']},
 {k:'w',v:3,x:218.5,z:-31.6,rot:PI,pose:'sit',name:'Торговка рыбой',vo:'wom',bk:['Мой Джек ушёл на «Агнессе» ещё до колокола. Если он у причала — он же не знает, что тут…','*перебирает монеты в переднике, не считая* Говорила ему: не ходи ночью. Двадцать лет говорю.']},
 {k:'m',v:FM[0],x:219.2,z:-36.4,rot:PI,pose:'sit',name:'Рыбак у прилавка',vo:'vil',bk:['Это не Мэттью. Мэттью мне сеть на удачу крестил. Мэттью муху не прибьёт.','Пьяный кто-то. Сутана — мало ли сутан. *никто не отвечает* Ну мало ли!']},
 {k:'w',v:5,x:210.6,z:-37.6,rot:PI*.6,pose:'count',name:'Учительница',vo:'wom',bk:['Дети, считаем до ста. Вслух. Громче, чем там. Раз, два…','Это от страха, Сэмми. У всех от страха. *прячет свои ладони в рукава* Три, четыре…']},
 {k:'k',v:2,x:212,z:-38.2,rot:-PI*.6,pose:'stand',name:'Сэмми',vo:'kid',bk:['Мисс Гловер, а у Билли руки холодные. И мокрые. Он говорит, так и надо.']},
 {k:'k',v:3,x:209.4,z:-38.4,rot:PI*.2,pose:'stand',name:'Билли',vo:'kid',bk:null},
 {k:'w',v:8,x:220.2,z:-42,rot:-PI/2,pose:'stand',name:'Вдова Пирс',vo:'wom',bk:['Томаса море не отдало. Так мне сказали. Пятый год хожу на пирс — вдруг отдаст.','*смотрит на алтарь* Отец Мэттью ставил за него свечку каждое воскресенье. Сам. Я не просила.']},
 {k:'m',v:FM[2],x:213.4,z:-29.4,rot:PI,pose:'door',name:'Хью',vo:'vil',bk:['Сын у сетей остался. Сказал, догонит. Не догнал. *трёт ладони о штаны, снова и снова*','Засов-то дубовый. А стены — доска. Отец Мэттью сам их ставил. Он знает, где тонко.']},
 {k:'m',v:0,x:215.4,z:-29.4,rot:PI,pose:'door',name:'Ник',vo:'vil',bk:null}].map(c=>Object.assign(c,{ph:rnd()*6,bt:0,i:0,fl:0,who:{}}));
function refPose(c){const t=S.t,o={ph:c.ph,who:c.who},d=hypot(P.x-c.x,P.z-c.z);c.fl+=(((d<2.2&&P.running)?1:0)-c.fl)*.12;
  switch(c.pose){case'sit':o.sit=1;o.aR=-.7;o.aL=-.75;break;case'hug':o.sit=1;o.aR=-1.1;o.aL=-1.05;o.eR=1.2;o.eL=1.2;break;
    case'count':o.aR=-.6;o.aL=-.6;o.eR=1.3;o.eL=1.3;o.cR=.9;o.cL=.9;o.look=sin(t*.5)*.5;break;
    case'door':o.aR=-.22+sin(t*2.6)*.1;o.aL=-.18-sin(t*2.6)*.1;o.eR=.35;o.eL=.35;o.cR=.85;o.cL=.85;break;
    case'hide':o.aR=.3;o.aL=.3;o.eR=.2;o.eL=.2;break;}
  o.hunch=(o.hunch||0)+c.fl*.22+(c.hide?.1:0);return o;}
function drawRefs(){for(const c of REF){if(c.off)continue;const ch=c.k==='w'?CHF.wom[c.v]:c.k==='k'?CHF.kid[c.v]:CH.v[c.v];if(!ch)continue;
  if(c.mo>.02){drawMorph(c.me||(c.me={base:ch,bn:c.bn,v:c.mv||MV.std,ks:c.ks}),c.mo,c.x,0,c.z,c.rot,refPose(c));}else drawChar(ch,c.x,0,c.z,c.rot,refPose(c));}}
function refBarks(dt){if(A4.ph!=='church'&&A4.ph!=='siege'&&A4.ph!=='barricade'&&A4.ph!=='vestry')return;if(sub)return;
  for(const c of REF){c.bt-=dt;if(!c.off&&c.bk&&c.bt<=0&&hypot(P.x-c.x,P.z-c.z)<2.6){const t=c.bk[c.i%c.bk.length];c.i++;c.bt=40;if(c.i===1)A4.talked++;say(c.name,t,VO[c.vo]);break;}}}
addInter(-87,-11.05,1.7,'Постучать в дверь церкви',()=>churchKnock(),()=>!S.inside&&(A4.ph==='street'||A4.ph==='door')&&MWK.st!=='church'&&MWK.st!=='alert'&&MWK.st!=='chase'&&(MWK.st==='gone'||MWK.path===MW_QUAY||hypot(MATT.x+87,MATT.z+10.6)>16));
async function churchKnock(){A4.ph='knock';S.mode='talk';S.mark=null;lookAt(-87,1.4,-12);const hv=VO.hero,dv=VO.doc;SFX.door();await wait(.4);
  await say(HERO,'*стучит* Откройте! Это Крейн. Я был у вас ночью — через окно.',hv);
  await say('Голос за дверью','Святой отец ушёл! Мы никого не… Это доктор? С вами доктор?',{pitch:100,vol:.24});
  await say(BD,'Откройте, Хью. Это я. *тише, Эдварду* Они ещё не знают. Не говорите им. Пока.',dv);
  SFX.click();await wait(.5);A4.ph='church';A4.talked=0;A4.inT=0;await enterRoom('church',214,-28.6,PI);
  S.cp=[214,-28.6];S.cpRoom='church';setObj('Поговорите с людьми в церкви. Кто-то из них видел Мэттью.');}
// the siege: something outside, the people go silent, then work together
async function churchSiege(){A4.ph='siege';S.mode='talk';const hv=VO.hero;REF.forEach(c=>{c.hide=1;});
  a4shot(()=>[P.x,1.55,P.z],[214,1.6,-26],{d:12,fov:1});SFX.thud();S.shake=.7;await wait(.5);SFX.thud();S.shake=.6;await wait(.9);noise(1.2,{f:1400,to:380,vol:.12,type:'bandpass',q:2});
  await say('Снаружи','*удар в дверь. Ещё. Пауза — и что-то медленно скребёт по доскам сверху вниз*',{pitch:60,vol:.2,dur:3.4});
  await say('Голос снаружи','Пустите! Христа ради, у меня ребёнок! Оно за нами… ПУСТИТЕ!',{pitch:110,vol:.3,dur:3});
  glassBreak();scream(.8);await say('Снаружи','*на улице звенит стекло; кто-то зовёт: «Ада! Ада!» — и голос обрывается*',{pitch:90,vol:.14,dur:3});
  SFX.roar(3.4,.8);S.shake=.5;await say('Снаружи','*низкий гул, как в часовне; дрожат стёкла в рамах; дети перестают считать*',{pitch:50,vol:.2,dur:3.2});
  a4shotEnd();REF.forEach(c=>{c.hide=0;});S.mode='play';
  await say('Хью','Помоги с засовом, Ник. Скамью под него, вот так. Ноги береги.',VO.vil);
  await say('Торговка рыбой','Шаль давайте. Окно заткнуть, которое этот приезжий выбил. *Эдварду* Да, вы. Спасибо большое.',VO.wom);
  await say('Бабушка Мэй','Детей — к алтарю, подальше от окон. Сэмми, бери малую за руку. И не отпускай, слышишь.',VO.wom);
  A4.ph='barricade';setObj('Помогите Хью подпереть дверь скамьёй.');S.mark=[214,-27.4,'church'];}
addInter(214,-27.6,2.2,'Подпереть дверь скамьёй',()=>barricade(),()=>S.inside==='church'&&A4.ph==='barricade');
async function barricade(){A4.ph='bar';S.mode='talk';S.mark=null;const hv=VO.hero,dv=VO.doc;lookAt(214,1.2,-26.2);await wait(.4);
  for(let i=0;i<3;i++){SFX.stone(.6);S.shake=.25;await wait(.7);}A4.barred=true;
  await say('Хью','Держит. Пока держит.',VO.vil);
  await say(BD,'Мэттью хранил книги прихода отдельно от всех. В вестиарии, справа от алтаря. Двадцать лет я обходил эту дверь, Крейн.',dv);
  await say(HERO,'Что там?',hv);
  await say(BD,'Всё, что он слышал и не мог сказать. Читайте. А я постою среди людей — пока могу.',dv);
  A4.ph='vestry';A4.dn=0;setObj('Прочесть книги прихода в вестиарии (дверь справа от алтаря): 0 / 6');S.mark=[220.2,-43.7,'church'];S.mode='play';}
// ---------------------------------------------------------------- 5. episode 3, the clerk's room behind the altar: twenty years of lies (text: T5)
Object.assign(ROOMS,{vestry:{x0:302,z0:-5.2,x1:314,z1:6.3,amb:[.36,.32,.27],fog:[.03,.026,.022],mist:.1}});
{const r=ROOMS.vestry,W1=H('#8b7b63'),W2=H('#7b6d57'),wd=PAL.wood,wd2=PAL.woodD,pp=H('#e6dcc0');
 IG.bx(308,-.12,0,44,.06,34,H('#030506'));iPlanks(302,-5.2,314,6.3,['#5a4a3a','#52443a','#60503f']);iShell(r,3,W1,W2);iDoor(302.1,0,PI/2);
 ip('desk',308.6,0,1.6,0,[1.52,1,1.3],null,()=>IG.bx(0,0,0,3,.84,1.3,wd2));ip('chair',308.6,0,2.85,PI,1,null,null);   // desk, chair
 ip('ledger',308.2,.815,1.3,PI,1.25,null,null);iPapers(309.7,.815,1.55,.2,.9);ip('bookpile',307.4,.815,1.85,.5,1,null,null);
 for(const x of[304.45,306.8])ip('bookcase',x,0,-4.82,0,1,null,()=>IG.bx(0,0,0,2.3,2.5,.36,wd));   // shelves of ledgers
 for(const x of[311.95,312.82])ip('filecab',x,0,-4.55,0,[1,1.15,1],null,()=>IG.bx(0,0,0,.85,1.6,.7,H('#3e3228')));
 IG.bx(302.12,.9,-4,.05,1.3,1.8,H('#8a7050'));for(let k=0;k<6;k++)IG.bx(302.17,1.15+(k%3)*.3,-4.6+(k*.31)%1.6,.02,.22,.17,pp);   // the cork board and the clippings
 ip('cot',313,0,4.4,PI,1,null,()=>IG.bx(0,0,0,1.4,.55,2.4,wd2));   // a cot with a grey blanket
 ip('coatrack',303.6,0,5.6,.3,1,null,null);for(const[x,z]of[[305,5.2],[306.4,5.7]])ip('crate_a',x,0,z,x,.6,null,()=>IG.bx(0,0,0,1.1,1,1.1,wd));iLampH(308.6,2.92,1);ip('pic_man',310.4,1.75,-5.02,0,1,null,null);ip('curtain_win',311,1.6,6.14,PI,1,null,null);
 ip('candelabra',313.4,0,-1.6,0,1,null,null);iCol(313.2,-1.8,313.6,-1.4,1.4);ip('candle',309.4,.815,1.9,0,1.4,null,null);ip('inkset',308.95,.815,1.15,0,1,null,null);
 LAMPS.push([309.4,1.32,1.9,2.3,[1,.55,.22]]);
 LAMPS.push([308.6,1.9,1.2,9,[1,.74,.46]],[304,2.4,-4,5,[.8,.7,.5]]);iCol(307,.9,310.2,2.4,.9);iCol(303.4,-5.2,308,-4.4,2);iCol(311.3,-5.2,313.5,-3.9,2);iCol(312.3,2.2,314,6.15,.5);}
addInter(220.4,-43.7,1.7,'Войти в вестиарий',()=>enterRoom('vestry',303.7,0,PI/2),()=>S.inside==='church'&&(A4.ph==='vestry'||A4.ph==='first'||A4.ph==='origin'));
addInter(302.7,0,1.5,'Выйти в церковь',()=>enterRoom('church',219.7,-43.7,-PI/2),()=>S.inside==='vestry'&&(A4.ph==='vestry'||A4.ph==='first'||A4.ph==='origin'||A4.ph==='origin2'||A4.ph==='back'));
const parishDrawer=(()=>{
  const g=new Geo(.01),wood=H('#493426'),brass=H('#bb9450',.08);
  g.bx(0,0,0,1.8,.5,.055,H('#2f261e'));
  g.bx(0,0,-.28,1.76,.04,.54,wood);
  g.bx(0,.04,-.25,.58,.045,.36,H('#cebb91'));
  for(const side of [-1,1]){
    g.bx(side*.85,0,-.28,.045,.32,.54,wood);
    g.bx(side*.4,.23,.06,.14,.035,.08,brass);
  }
  return mesh(g);
})();
async function drawerRead(read){
  const before=S.mode;
  S.mode='talk';S.drawerStart=S.t;
  try{SFX.creak();await wait(.46);read();SFX.click();}
  finally{S.mode=before;S.drawerStart=null;S.drawerClose=S.t;}
}
const VD=[
 {x:303.5,z:-4,label:'Осмотреть доску с вырезками',t:'«Аркхем Эдвертайзер», сентябрь 1908',
  b:'<b>ГРЕЙХЕЙВЕН: ЛЕТО БЕЗ ВОЗВРАЩЕНИЙ</b><br><i>«С июня в окрестностях рыбацкого посёлка бесследно пропали двадцать три человека: коммивояжёры, художник, две семьи из Бостона. Констебль Харгрейв винит туман и неосторожность. Четверо, найденные на Аркхемской дороге, помещены в лечебницу; их рассказ о подвале и клетках редакция не печатает из уважения к читателю».</i><br><br>На обороте карандашом: <i>«Запрос из Бостона, ноябрь 1927. Копию выслать. Спросить у П., кто интересуется».</i>',
  note:'Вырезка «Аркхем Эдвертайзер», сентябрь 1908: двадцать три пропавших за лето. На обороте: «Запрос из Бостона, ноябрь 1927 … спросить у П., кто интересуется».',
  after:[[HERO,'(про себя) Та самая статья, что читал Уолтер. И «запрос из Бостона»… Кто-то здесь знал, что мы ищем.','h'],[HERO,'Двадцать лет. Уолтер так и сказал. Это я в камеру сказал «десять». Чтобы свежее.','h'],[HERO,'(про себя) Я соврал зрителям на десять лет. А город соврал мне во всём остальном.','h']]},
 {x:308.4,z:.6,label:'Раскрыть приходскую книгу',t:'Приходская книга. Лето 1908',
  b:'<i>Писано рукою приходского писаря Э. Колби.<br><br>«Не вернулись в лето Господне 1908-е:<br>1. Х. Ламберт, коммивояжёр, Провиденс.<br>2. Р. Ламберт, жена его.<br>3. Дж. Оукс, художник.<br>4. Мисс Л. Прайс, учительница, Салем.<br>5. Т. Бриггс, землемер.<br>6–8. Семья Холден: отец, мать, сын.<br>9. Назвался „Смит“.<br>10. С. Уоллес, газетчик.<br>И ещё тринадцать, имён коих не спросили.<br><br>Поминать не велено».</i>',
  note:'Приходская книга, лето 1908: поимённо десять из двадцати трёх, остальных «не спросили». «Поминать не велено».',
  after:[[HERO,'(про себя) Двадцать три, и все одним летом. «Поминать не велено». Кем велено?','h']]},
 {x:305.5,z:-3.8,label:'Достать папку с полки',t:'Рапорт констебля Харгрейва, 1908',
  b:'<i>«1 октября 1908. На Аркхемской дороге, у второго моста, подобраны четверо: А. Пеннингтон (рыжий), М. Хейл, С. Уоррен, Дж. Финч. Босые, истощены, на шеях сыпь. Ушли, по их словам, ночью, все разом, через сломанную клетку. Рассказ у всех один, слово в слово, что записываю в их пользу. Направлены в лечебницу Аркхема. Претензий к жителям Грейхейвена не имеют. Дело закрыть. Сыпь не лечить — так велел молодой Бернсон».</i>',
  note:'Рапорт Харгрейва, 1 окт. 1908: четверо (Пеннингтон, Хейл, Уоррен, Финч) вышли «все разом, через сломанную клетку». «Дело закрыть. Сыпь не лечить — так велел молодой Бернсон».',
  after:[[HERO,'(про себя) Рыжий — это Пеннингтон. Ушли все разом, двадцать лет назад. «Дело закрыть».','h']]},
 {x:312.3,z:-3.0,label:'Выдвинуть ящик шкафа',t:'Решение старших. Ноябрь 1908',
  b:'<i>«Братьям, на хранение.<br>Чужих впредь не брать. Четверо унесли с собой лицо подвала, и за ними придут спрашивать. Пускай спрашивают у сумасшедших.<br>Работу Эдмунда не прерывать: Спящему надобна его наука, пусть мальчик варит. Но кровь отныне — своя. Добровольцев принимать с почестью. Должникам прощать долг службою. Отступников не на костёр, а к доктору: пусть и от них будет польза.<br>Прочее — молчанием.<br>— О. П. · Т. Г. · Р. М.»</i>',
  note:'Решение старших, ноя. 1908 (подписи: О. П., Т. Г., Р. М.): чужих больше не брать; работу Эдмунда не прерывать, но «кровь отныне — своя»: добровольцы, должники, отступники.',
  after:[[HERO,'(про себя) Чужих — нельзя, своих — можно. Под приказом три подписи. Одна — «Р. М.»','h']]},
 {x:312.2,z:3.6,label:'Приподнять подушку на койке',t:'Тетрадь о. Мэттью (не для прихода)',
  b:'<i>«Четверг. Э. снова приходил после полуночи. Записывать не могу и не стану.<br>Запишу только своё: после я час мыл руки, хотя ни к чему не прикасался.<br><br>Спросил вдову Пирс, не отслужить ли по Томасу. Она сказала: „Так тела же нет“. Я сказал: „Бог найдёт“. Я солгал в доме Божьем, зная, где тело.<br><br>Господи, если тайна исповеди — Твой засов, почему за ним так тесно?»</i>',
  note:'Тетрадь о. Мэттью: «Э. снова приходил после полуночи». Он знал, где тело Томаса Пирса, и солгал вдове. «Если тайна исповеди — Твой засов, почему за ним так тесно?»',
  after:[[HERO,'(про себя) Мэттью знал, где Томас. И каждое воскресенье ставил за него свечку.','h']]},
 {x:309.9,z:.8,label:'Вынуть лист из переплёта книги',t:'Журнал Э. Б., лист без начала',
  b:'<i>«Б-11. Д. М., 26 л., отступник (письмо в Бостон перехвачено). Доставлен отцом. Чистота 1:40. Видение: дно. Сердце — день 3.<br>Б-17. Т. П., 38 л., доброволец. Просил не говорить жене. Чистота 1:12. Видение: дно. День 9.<br>Б-22. С. К., 31 г., долг товариществу (лодка). Чистота 1:6. Видение: дно. День 5.<br><br>Каждый раз дно. Каждый раз одно и то же. Значит, Он не лжёт».</i>',
  note:'Лист из журнала Э. Б.: Б-11 (Д. М., отступник, доставлен отцом), Б-17 (Т. П., доброволец), Б-22 (С. К., долг за лодку). «Каждый раз дно. Значит, Он не лжёт».',
  after:[[HERO,'(про себя) «Б» — не серия. «Брат». Двадцать лет он работал на своих, под инициалами.','h']]}];
VD.forEach((d,i)=>addInter(d.x,d.z,1.5,d.label,()=>i===3?drawerRead(()=>readDoc(i)):readDoc(i),()=>S.inside==='vestry'&&A4.ph==='vestry'&&A4.dn===i&&!d.seen));
function readDoc(i){const d=VD[i];d.seen=1;A4.dn=i+1;S.noteCb=async()=>{addNote(d.note);setObj('Прочесть книги прихода в вестиарии: '+A4.dn+' / 6');for(const[w,t,v]of d.after)await say(w,t,V4[v]());if(i===5&&A4.ph==='vestry')return vestryEnd();};openNote(d.t,d.b);}
async function vestryEnd(){A4.ph='talk6';S.mode='talk';S.mark=null;const hv=VO.hero;await wait(.4);
  await say(HERO,'Вступление. «Четверо выживших рассказывают». Двадцать лет рассказывают. Им разрешили. Им велели.',hv);
  await say(HERO,'Подвал. «Б-19». Я думал, это буква серии. Это «брат». В тех клетках сидели свои. Соседи.',hv);
  await say(HERO,'А бирку от моего ключа с мертвеца не снимали. Её на него надели. Так мотель докладывает: «гость в третьем».',hv);
  await say(HERO,'Лаборатория. «На своих не поднимается рука». Девятьсот восьмой год. Я даже не посмотрел на дату.',hv);
  return vestryTalk();}
// ---------------------------------------------------------------- 6. episode 4, the doctor's real work (text: T6)
async function vestryTalk(){const hv=VO.hero,dv=VO.doc,sh=(who,pt)=>a4shot(()=>[P.x+sin(P.rot)*.3,1.5,P.z+cos(P.rot)*.3],()=>[AD.x,1.55,AD.z],{d:7,fov:pt||.85,sh:.2});
  AD.x=P.x-2.2;AD.z=P.z-.4;AD.rot=atan2(P.x-AD.x,P.z-AD.z);P.rot=atan2(AD.x-P.x,AD.z-P.z);lookAt(AD.x,1.5,AD.z);sh();
  SFX.page();await say(HERO,'*бросает журнал на стол* Б-11. Дэниел Мэй. Его мать сидит за этой стеной и спрашивает, писал ли он вам.',hv);
  await say(BD,'*не берёт журнал* Он писал. В Бостон. Письмо принесли мне, а не на почту. Как и его самого.',dv);
  await say(HERO,'Принёс отец. «Р. М.» под приказом — это он?',hv);
  await say(BD,'Роберт держал его за плечо, пока я готовил руку. И молчал. Совет решил, отец исполнил.',dv);
  await say(HERO,'А вы? Что исполняли вы двадцать лет?',hv);
  await say(BD,'Работу. После тех четверых совет сказал: чужих — нет, работу — да. Мне оставили только своих.',dv);
  await say(BD,'Я мог отказаться. Сказал себе, что мне нужна чистота. Один к сорока. Один к двенадцати. Один к шести.',dv);
  await say(HERO,'Томас Пирс. Б-17. Его вдова сидит у второй скамьи и пятый год ходит на пирс.',hv);
  await say(BD,'Томас пришёл сам. Сам! «Хочу подняться, доктор, пока Он не встал». Он в меня верил.',dv);
  S.shake=.3;await say(BD,'*срывается* Они все верили! Сэм Коул пришёл за лодку. За лодку, Крейн! Я списал ему долг иглой!',{pitch:128,vol:.34});
  await say(HERO,'Не кричите. Тут дети.',hv);
  await say(BD,'*тише* Я думал, что очищаю дар. Двадцать лет выжимал из крови то, что Он оставил. До капли.',dv);
  await say(BD,'Я хотел держать перемену, как вожжи. А был иглой. Его иглой. Заточил то, что в них дремало.',dv);
  await say(HERO,'В них — это в ком?',hv);
  a4shot(()=>[P.x,1.55,P.z],[303,1.5,-1],{d:6,fov:.95});
  await say(BD,'*кивает на стену, за которой прихожане* В них. Мэттью вспыхнул первым. Не последним.',dv);
  await say(HERO,'А я? «Тридцать три, вопрос». Совет же запретил чужих.',hv);
  sh(0,.8);await say(BD,'Вы первый чужой за двадцать лет. Я нарушил запрет. «?» — это ваш Уолтер. И то, что совет такого не прощает.',dv);
  await say(BD,'*смотрит на ваши руки* У чужих сыворотка — вода. А вы видели огонь. Я не знаю, кто ваша бабка, Крейн.',dv);
  a4shotEnd();A4.ph='first';S.mode='play';setObj('Вернуться в церковь. Что-то происходит с людьми.');S.mark=[302.7,0,'vestry'];}
// ---------------------------------------------------------------- the street, the church and the clerk's room: what is drawn
let M_bent=null;
function a4Meshes(){if(M_bent)return;const b=new Geo(.02),pl=H('#2c2b28');b.cyl(-36,0,-6.4,.07,.06,1.6,6,pl);b.at(mM(mT(-36,1.6,-6.4),mRx(.9),mRz(.15)),()=>{b.cyl(0,0,0,.06,.05,1.3,6,pl);b.sph(0,1.3,0,.2,.2,.2,H('#6a6a58'),5,3);});M_bent=mesh(b);}
function a4World(){
  if(S.inside==='vestry'){
    const open=S.drawerStart!=null?sstep(0,.46,S.t-S.drawerStart):S.drawerClose!=null?1-sstep(0,.38,S.t-S.drawerClose):0;
    draw(parishDrawer,mT(312.4,.78,-3.98+.42*open),.01);
  }
  if(!S.inside){a4Meshes();if(A3.ph==='act4'||A4.ph==='street'||A4.ph==='door'){draw(M_bent,null,.03);light(-36.8,2.2,-6.4,4,[.7,.62,.4]);}
    if(MWK.on&&MATT.show&&!MT.hide){drawMatt(MATT.x,MATT.z,MATT.rot,{ph:MATT.ph,mv:MATT.mv});if(MT.glow>.1)light(MATT.x,1.2,MATT.z,3.5,[.12,.5,.4]);}
    cityWorld();if(A4.follow&&AD.show&&A3.ph==='act4')drawChar(CHF.doc,AD.x,0,AD.z,AD.rot,{ph:AD.ph,mv:AD.mv});}
  else if(S.inside==='church'||S.inside==='vestry'){if(S.inside==='church')drawRefs();if(A4.follow&&AD.show)drawChar(CHF.doc,AD.x,0,AD.z,AD.rot,{ph:AD.ph,mv:AD.mv});}}
// ---------------------------------------------------------------- per-frame hooks
function act4Play(dt){if(!A4.on)return;
  if(A4.follow&&AD.show&&S.mode==='play')adFollow(dt);
  mwPlay(dt);a4Beats();refBarks(dt);cityPlay(dt);if(A4.ph==='first'&&S.inside==='church'&&S.mode==='play')firstChanges();
  if(A4.ph==='out'&&!S.inside&&S.mode==='play')streetStart();
  if(A4.ph==='street'){for(const x of[-14,-44,-72])if(P.x<x&&S.cp[0]>x+1)S.cp=[x+3,-9.4];if(P.x<-68&&hypot(P.x+87,P.z+10.6)<16){A4.ph='door';if(MWK.st==='church')toast('Мэттью у двери церкви. <b>Не подходите</b> — подождите, пока он уйдёт.',5);}}
  if(A4.ph==='church'){A4.inT+=dt;if((A4.talked>=3&&A4.inT>6)||A4.inT>80)churchSiege();}}
function act4Hud(c,w,h){if(MWK.on&&MWK.seen>.03&&S.mode==='play'&&!S.inside){const k=min(1,MWK.seen),x=w/2-60,y=h*.78;c.fillStyle='rgba(0,0,0,.45)';c.fillRect(x-2,y-2,124,10);c.fillStyle=k>.7?'#d4503c':'#d8b06a';c.fillRect(x,y,120*k,6);c.font='13px Georgia';c.fillStyle='#d9cdb0';c.textAlign='center';c.fillText('он вас замечает',w/2,y-8);}}
// ---------------------------------------------------------------- dev stages
const ACT4ST=['act4_chapel','act4_street','act4_church','act4_records'];STAGES.push(...ACT4ST);
function a4Clear(){for(const e of EN){if(e.kind==='f')continue;e.active=false;e.show=false;e.state='patrol';}S.chased=0;}   // the old patrols of acts I–III are gone: the town hides behind its shutters
function act4Skip(st){a4Clear();S.up=S.paulScene=S.paul=S.robe=true;S.h1=S.h2=S.h3=S.knock=S.rock=S.winBroken=S.church=S.toCave=S.inCave=S.caveTalk=true;tearRobe();S.cp=[-87,-9.4];
  A4.on=true;A4.follow=false;A4.dn=0;A4.talked=0;A4.inT=0;A4.barred=false;S.tied=false;S.kneel=false;S.frozen=false;P.vis=true;S.hp=100;S.mode='play';S.camFn=null;CAM.fp=false;VD.forEach(d=>d.seen=0);if(typeof VD2!=='undefined')VD2.forEach(d=>d.seen=0);BEATS.forEach(b=>b.done=0);
  Object.assign(MT,{on:true,mo:4,goal:4,rate:.1,pose:'stand',kn:0,st:4,quake:0,face:null,hide:false,jolt:0,trem:0,tremG:0});
  Object.assign(PAUL,{show:false,down:false,gun:false,syr:false,spread:false});
  if(st==='act4_chapel'){A4.syr={...floorSyr};setObj('Старая часовня отца Пола.');S.inside='chapel';A3.ph='chapel';P.x=290;P.z=-1.9;P.rot=PI;S.kneel=true;S.tied=true;P.vis=false;S.mode='talk';
    Object.assign(PAUL,{show:true,x:290,z:-5.9,rot:0,gun:true});Object.assign(AD,{show:true,x:288.8,z:-2,rot:PI,walk:null});Object.assign(MATT,{show:true,x:290.7,z:-3.8,rot:atan2(-.7,3.8),walk:null});MT.face={x:290,z:7};camSnap();act4Start();}
  else if(st==='act4_street'){A3.ph='act4';S.inside=null;P.x=26;P.z=-11.5;P.rot=0;Object.assign(AD,{show:true,x:27,z:-11,walk:null});A4.follow=true;camSnap();streetStart();}
  else{A3.ph='act4';A4.follow=true;MWK.on=false;MATT.show=false;Object.assign(AD,{show:true,walk:null});
    if(st==='act4_church'){S.inside='church';P.x=214;P.z=-28.6;P.rot=PI;AD.x=213;AD.z=-29;A4.ph='church';S.cp=[214,-28.6];S.cpRoom='church';setObj('Поговорите с людьми в церкви. Кто-то из них видел Мэттью.');}
    else if(st==='act4_records'){S.inside='vestry';P.x=303.7;P.z=0;P.rot=PI/2;AD.x=303;AD.z=-.9;A4.ph='vestry';A4.barred=true;setObj('Прочесть книги прихода в вестиарии: 0 / 6');S.cp=[303.7,0];S.cpRoom='vestry';}
    else citySkip(st);
    camSnap();}}
