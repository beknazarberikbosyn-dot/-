// ================================================================ ACT V, episodes 1–3 and the boat: «Начало конца», «Возвращение Уолтера», «Затопленный Грейхейвен»
const a5Inter=(room,x,z,r,label,fn,on)=>{const o=addInter(x,z,r,label,fn,()=>A5.on&&!A5.busy&&(S.inside||null)===room&&(!on||on()));o.a5=true;return o;};
function a5Phase(ph,o={}){A5.ph=ph;A5.play=o.play||null;A5.tick=o.tick||null;A5.town=o.town||A5.town;A5.respawn=o.respawn||null;A5.hudFn=null;A5.bar=null;A5.atmo=null;A5.bound=o.bound||null;A5.keepY=false;S.mark=null;}
// ---------------------------------------------------------------- the entry: everything of the earlier acts is switched off, the hero is on the quay
function a5Begin(){A5.on=true;A4.on=false;A4.follow=false;A4.ph='done';A4.card=-1;A3.ph='act5';A3.encShow=false;CITY.on=false;A4Q.length=0;MWK.on=false;MT.on=false;MT.quake=0;GIRL.on=false;PLQ.show=false;
  for(const n of[MATT,PAUL,AD])n.show=false;for(const e of EN){e.active=false;e.show=false;if(e.kind!=='f')e.state='patrol';}DBR.length=0;
  Object.assign(S,{chased:0,tailed:false,rifle:false,disguise:false,weapon:null,tied:false,kneel:false,frozen:false,seated:false,crouch:false,hp:100,hud:true,mode:'play',camFn:null,focus:null,inside:null,vision:null,halluc:0,drug:false,curfew:true,explore:true,shake:0});P.lie=false;P.vis=true;CAM.fp=false;CAM.roll=0;R.uw=0;cv.style.filter='';
  $('hud').style.display='block';$('gear').style.display='';$('prompt').style.display='none';$('chap').style.opacity=0;$('fade').style.opacity=0;a5Rec(true);a5WaterMeshes();a5TownSet();setObj('');}
function a5Rec(on,big){A5.rec=on;const r=$('rec');r.style.display=on&&big?'block':'none';if(on){S.recT0=S.recT0||S.t;S.rec=true;}else S.rec=false;}
function act5Start(){a5Begin();a5Quay();}
// ---------------------------------------------------------------- the drowned town: what the sea has done to the streets (one static mesh), things that will still move
let M_a5t=null,M_pram=null,M_oar=null;const TWN={set:false,cols:[]};
const FIRE5=[[-103.4,23,1.3,.25,3.4],[-110,30,2.4,.4,5.4],[-108,24,1.8,.55,5.2],[-90,30,1.7,.5,5.2],[-55,16,1.6,.3,4.6],[-52,4,1.1,.7,4.8]];   // roofs that burn over the water
function a5TownSet(){if(TWN.set)return;TWN.set=true;const tc=(x0,z0,x1,z1,h=8,o)=>{const c=Object.assign(col(x0,z0,x1,z1,h),{a5:1},o);TWN.cols.push(c);return c;};
  for(const k of['h16','h24','h26']){GONE[k].off=true;GONE[k].cols.forEach(c=>c.off=true);}
  const g=new Geo(.02),pm=(n,x,y,z,ry=0,s=1,rx=0)=>g.at(mM(mT(x,y,z),mRy(ry),mRx(rx),mS(s,s,s)),()=>g.model(n));
  // the shop: two walls and a table that is still laid (its front is a hinged body, HF)
  pm('a5_ruin_a',-72.5,0,-17.6,0,1.12);tc(-77,-21.6,-68,-13.6);
  {const w=H('#5a4230'),w2=H('#463324'),pl=H('#d8d2c2'),sp=H('#a86a34',.1),cl=H('#8f8a78');g.bx(-72.5,.72,-15.6,1.9,.07,1.15,w);g.bx(-72.5,.79,-15.6,1.5,.012,.8,cl);for(const[a,b]of[[-.85,-.48],[.85,-.48],[-.85,.48],[.85,.48]])g.bx(-72.5+a,0,-15.6+b,.09,.72,.09,w2);
   for(const[a,b]of[[-.55,-.3],[.55,-.3],[-.55,.3],[.55,.3]]){g.cyl(-72.5+a,.8,-15.6+b,.1,.17,.045,14,pl);g.cyl(-72.5+a,.835,-15.6+b,.14,.14,.008,12,sp);g.bx(-72.5+a+.24,.802,-15.6+b,.03,.012,.2,H('#9aa0a0'));}
   g.cyl(-72.5,.8,-15.6,.14,.17,.2,14,H('#3c4448'));for(const[a,b,r]of[[-1.35,-.3,PI/2],[1.4,.3,-PI/2],[0,-1.05,0]])pm('chair',-72.5+a,0,-15.6+b,r);}
  // the house south of the road and the one by the lane
  pm('a5_ruin_b',-72,0,1.6,PI,1.1);tc(-75.9,-1.7,-68.1,4.9);pm('a5_ruin_b',-72,0,28.6,.1,1.15);tc(-76,25.2,-68,32);
  // rubble at the foot of the ruins, trunks, poles that already lie; traces of people who left in a hurry
  for(const[x,z,r,s]of[[-78.6,-14,.4,1.1],[-66.2,-15,1.2,1],[-77.6,.4,2,1],[-66.4,3.8,.7,.9],[-104.6,-12.6,.5,.9],[-106.6,8.4,.3,1],[-46.4,9.8,1.7,1]])pm('a5_rubble',x,0,z,r,s);
  pm('a5_pole',-45.2,.1,-4.6,.6,1,-PI/2+.03);pm('a5_pole',-113.4,0,-6.2,0,1,.16);pm('a5_pole',-93.6,0,-11.2,.3,1,-.06);pm('a5_trunk',-107.6,.2,12.4,1.1);
  for(const[x,z,r,n]of[[-86.2,-4.8,.7,'chair'],[-84.4,-5.6,2.2,'chair'],[-98.8,-5.4,.4,'nightstand'],[-60.6,-10.8,1.2,'chair'],[-52.6,-6.6,.2,'armchair']])pm(n,x,-.05,z,r,1,n==='chair'?1.4:.1);
  const bag=(x,z,r,c)=>g.at(mM(mT(x,0,z),mRy(r)),()=>{g.bx(0,0,0,.62,.4,.2,H(c));g.bx(0,.4,0,.2,.05,.05,H('#2a2018'));for(const s of[-.2,.2])g.bx(s,-.005,0,.05,.41,.215,H('#2e2218'));});
  bag(-90.6,-7.2,.4,'#6a4a30');bag(-83.2,-7,1.4,'#4a5648');bag(-56.4,-9.8,.9,'#7a5a38');bag(-43,-7.4,2,'#5a3a30');bag(-98.4,3,.2,'#5a5040');
  // a hat, a shoe trail, a lamp left on a step: they are small, the water has not taken them yet
  for(let i=0;i<9;i++)g.model&&pm('shoe',-88+i*1.7+sin(i*2)*.5,0,-8+cos(i*3)*1.6,i*1.3,.9);
  M_a5t=mesh(g);
  {const b=new Geo(.008),k=H('#23282a'),h=H('#38424a'),ch=H('#8a9090'),in_=H('#b9ac90'),bl=H('#7a8f86');b.cs=.3;   // the pram: a hull of ribs, a folding hood, four spoked wheels
   for(let i=0;i<10;i++){const z=-.42+i*.093,w=.21+.05*sin(i/9*PI),y=.52-.06*sin(i/9*PI);b.at(mT(0,y,z),()=>{b.prism?b.bx(0,0,0,w*2,.02,.1,h):0;b.bx(-w,0,0,.025,.26+.03*sin(i),.1,h);b.bx(w,0,0,.025,.26+.03*sin(i),.1,h);});}
   b.bx(0,.52,-.47,.42,.28,.03,h);b.bx(0,.52,.47,.42,.28,.03,h);b.bx(0,.66,.05,.4,.1,.74,bl);b.sph(0,.76,.12,.17,.05,.26,in_,10,6);b.sph(0,.74,-.3,.15,.06,.1,in_,8,5);
   for(let i=0;i<6;i++){const a=.15+i*.28;b.at(mM(mT(0,.78,-.22),mRx(-a)),()=>{b.bx(0,.3,0,.46,.022,.09,k);b.bx(-.235,0,0,.02,.31,.07,k);b.bx(.235,0,0,.02,.31,.07,k);});}
   for(const x of[-.27,.27])for(const z of[-.36,.36])b.at(mM(mT(x,.2,z),mRz(PI/2)),()=>{b.cyl(0,-.012,0,.2,.2,.024,18,k);b.cyl(0,-.016,0,.165,.165,.032,18,ch);b.cyl(0,-.03,0,.035,.035,.06,8,ch);});
   for(const s of[-1,1]){b.at(mM(mT(s*.2,.62,.5),mRx(.85)),()=>b.bx(0,0,0,.025,.5,.025,ch));b.at(mM(mT(s*.24,.2,0),mRx(0)),()=>b.bx(0,0,0,.02,.32,.02,ch));}b.at(mM(mT(0,.95,.87),mRz(PI/2)),()=>b.cyl(0,-.22,0,.018,.018,.44,7,k));M_pram=mesh(b);}
  {const o=new Geo(.006),w=H('#6a5138');o.cyl(0,-1.5,0,.03,.035,2.4,7,w);o.bx(0,-2.1,0,.16,.68,.03,w);M_oar=mesh(o);}
  tc(-94.4,-10.6,-93.4,-9.7,1.1);   // the pram
  // bodies that will fall: the front of the shop, a pole, the crane
  HF.front=a5Hinge({n:'a5_facade',x:-72.5,z:-12.3,L:4.6,W:7,kind:'wood',end:1.44,on:h=>{h.p=a5Plat(null,-76,-12.2,-69,-7.7,(x,z)=>.12+(-7.7-z)*.03);}});HF.fc=tc(-76,-12.6,-69,-12,5);
  HF.pole=a5Hinge({n:'a5_pole',x:-53.2,z:-11.6,ry:.5,L:7,W:.4,kind:'wood',end:1.5});HF.pole2=a5Hinge({n:'a5_pole',x:-100.6,z:-12,ry:-.4,L:7,W:.4,end:1.5});
  HF.crane=a5Hinge({m:GONE.crane.m,base:1,x:-116,z:44.4,ry:1.35,L:9.5,W:1.2,quiet:1,end:1.53,drag:.35,hide:true});
  // floating bodies in the streets
  const fl=(n,x,z,o)=>a5Float(n,x,z,o);
  fl('crate_a',-96,1.5,{r:.5,dr:.5,sc:.9});fl('crate_b',-91,-3,{r:.5,dr:.45,sc:.8});fl('barrel',-93.4,6.4,{r:.42,dr:.35,lx:PI/2,oy:.3});fl('barrel',-85,-7.6,{r:.42,dr:.35,lx:PI/2,oy:.3});fl('chair',-81.6,-8,{r:.4,dr:.3,lx:1.2,mass:.5});
  fl('door',-97.6,12,{r:.6,dr:.02,lx:PI/2,mass:.8});fl('barrel',-101,27,{r:.42,dr:.35,lx:PI/2,oy:.3});fl('crate_a',-99.6,33,{r:.5,dr:.5,sc:.8});fl('trap',-90.4,46.5,{r:.5,dr:.3});fl('buoy',-85.4,50,{r:.35,dr:.3});fl('crate_b',-64.6,-1,{r:.5,dr:.45,sc:.8});fl('wardrobe',-66.4,-6.2,{r:.75,dr:.25,lx:-PI/2,oy:.1,mass:3});
  fl('barrel',-48,-7.4,{r:.42,dr:.35,lx:PI/2,oy:.3});fl('crate_a',-41.6,-10,{r:.5,dr:.5,sc:.8});fl('boat_a',-92.6,13.2,{r:1.2,dr:.12,mass:5,w:0,rot:.5,leash:1.2,id:'log'});}
const HF={};
function a5TownDraw(t){draw(M_a5t,null,.02);if(!GONE.schooner.off){}else a5ShipDraw();draw(M_pram,mM(mT(-93.9,.02,-10.2),mRy(1.2),mRz(.09)),.01);
  for(const[x,z,s,ph,y]of FIRE5){if(hypot(x-P.x,z-P.z)<75){bigFire(x,y,z,s,ph*9,t);fireLight(x,y+1,z,16+6*s,ph*9,t);}}
  if(A5.wall)draw(M_wrk,null,.03);if(A5.car)a5CarDraw(t);if(A5.stand)a5StandDraw(t);if(A5.rope)a5RopeDraw();if(A5.boat)a5BoatDraw(t);if(HF.crane&&!HF.crane.hide){}}
// the schooner has slipped her ropes: a heavy body that the flood carries up the street
const SHIP={on:false,x:-106,z:57,rot:0,v:0,roll:0,st:0};
function a5ShipStep(dt){const s=SHIP;if(!s.on)return;if(s.st===0){const tx=-98.2,tz=47,dx=tx-s.x,dz=tz-s.z,d=hypot(dx,dz);s.v=min(1.7,s.v+dt*.4);s.x+=dx/max(d,.1)*s.v*dt;s.z+=dz/max(d,.1)*s.v*dt;if(d<.4)s.st=1;}
  else if(s.st===1){const go=P.z<45.5&&P.x<-93;s.v+=((go?1.9:0)-s.v)*min(1,dt*.5);s.z-=s.v*dt;s.rot=sin(S.t*.4)*.03;if(s.z<19.5){s.st=2;SFX.stone(1.3);SFX.creak();SFX4.groan(3);S.shake=max(S.shake,.5);for(let i=0;i<5;i++)a5Splash(s.x+rr(-2,2),12+rr(-1,1),1.5);debris(s.x,1.4,12,10,'wood',{sp:3,vy:4,sz:.25});}
    if(Math.random()<s.v*dt*6)a5Ring(s.x+rr(-2,2),s.z-7.4,.45);}
  else{s.v*=1-min(1,dt*2);s.z-=s.v*dt;s.roll+=(.2-s.roll)*min(1,dt*.7);}
  if(s.st&&!s.c){s.c=col(0,0,0,0,6);s.c.a5=1;}if(s.c){s.c.x0=s.x-1.75;s.c.x1=s.x+1.75;s.c.z0=s.z-7;s.c.z1=s.z+7;}}
function a5ShipDraw(){const s=SHIP,y=min(.0,-1.25+A5.wl*.9)+(s.st<2?a5WaveY(s.x,s.z):0);draw(GONE.schooner.m,mM(mT(s.x,y,s.z),mRy(s.rot),mRz(s.roll+sin(S.t*.7)*.02),mT(106,1.25,-57)),.035);light(s.x,y+4,s.z+2.8,8,[1,.72,.4]);}
// ---------------------------------------------------------------- EPISODE 1 — «Начало конца»: from the quay to the church, from the church to the crossroads
const MAY='Бабушка Мэй',FISHW='Торговка рыбой',WPIERCE='Вдова Пирс',vwom={pitch:158,vol:.15},vmay={pitch:138,vol:.16};
const RFG={};   // the people from the church, by name
function a5Folk(){if(RFG.may)return;const id=(k,n)=>(RFG[k]=n,n);
  id('may',a5Wom(6,'std',{x:-86.6,z:-9.6}));id('teach',a5Wom(5,'std',{x:-88.4,z:-9.8}));id('fish',a5Wom(3,'std',{x:-83.6,z:-9.2}));id('widow',a5Wom(8,'std',{x:-81.4,z:-10.2}));
  id('sammy',a5Npc({ch:CHF.kid[2],x:-89.6,z:-9.2}));id('billy',a5Npc({ch:CHF.kid[1],x:-90.6,z:-9.9}));id('girl',a5Npc({ch:CHF.kid[3],x:-85.6,z:-10.2}));id('nick',a5Npc({ch:CH.v[0],x:-92,z:-9.4}));
  for(const k in RFG){RFG[k].show=false;RFG[k].id=k;}
  RFG.may.pose=o=>{o.aR=-.75;o.eR=.9;o.cR=1.4;o.aL=-.2;};RFG.widow.pose=o=>{o.aR=-.5;o.aL=-.5;o.eR=1.3;o.eL=1.3;o.cR=1;o.cL=1;};RFG.fish.pose=(o,t)=>{o.aR=-.45+sin(t*2)*.05;o.eR=1.2;o.aL=-.4;o.eL=1.2;o.cR=1.2;o.cL=1.2;};}
const ROPE5=['may','girl','sammy','teach','billy','nick'];
function a5RopeDraw(){let p=null;for(const k of ROPE5){const n=RFG[k];if(!n||!n.show)continue;const q=a5Hand(n,n.ch.kz<.9||k==='sammy'||k==='billy'||k==='girl'?.66:.92,.2,-.24);if(p&&hypot(p[0]-q[0],p[2]-q[2])<9)a5Rope(p,q,.22,5,.016);p=q;}}
function a5Quay(mute){a5Phase('quay',{town:a5TownDraw,play:ep1Play,bound:[-138,-46,-27,61.4],respawn:()=>a5Snap()});a5Air('quay',true);S.inside=null;Object.assign(A5,{wl:.42,wt:.46,wr:.006,flow:.7,deep:0,stand:false,car:false,rope:true,wall:false});A5.mix={flow:.09,low:.16,drone:.03};a5Folk();
  P.x=-88;P.z=52.4;P.rot=.05;a5Cp();camSnap();Object.assign(HBERN,{show:true,room:null,x:-89.3,z:51.6,rot:.2,follow:false,face:[-87.4,62],walk:null,pose:null,y:null,dy:0});
  GONE.schooner.off=true;SHIP.on=true;HF.crane.hide=true;
  if(mute){HBERN.follow=true;HBERN.face=null;return;}
  a5Scene('причал',async()=>{a5Card('Начало конца');S.shake=.3;SFX4.groan(3);
    a4shot([-86.7,1.5,51.2],[-87.2,.35,61],{d:6,fov:1.0,fv:.86,sh:.15});for(let i=0;i<4;i++){a5Ring(-87+rr(-2,2),58+rr(-2,2),.5);await wait(.45);}SFX.bigSplash();a5Splash(-86.6,60.5,2);
    HBERN.face='P';HBERN.sp=1.6;await Promise.race([a5Go(HBERN,[[-89.1,49.8]]),wait(1.2)]);
    a5Face(HBERN,{fov:.86,fv:.74});HBERN.pose=(o,t)=>{o.aR=-1.25;o.eR=.35;o.cR=.2;o.aL=-.15;};
    await B_('*отступает от края* Снимайте на ходу. Кнехта уже не видно.');HBERN.pose=null;
    await E_('Вы говорили, до прилива четыре часа.');HBERN.pose=o=>{o.look=.9;};await B_('Я говорил о луне. Это не луна.');HBERN.pose=null;},()=>{HBERN.follow=true;HBERN.face=null;P.rot=atan2(HBERN.x-P.x,HBERN.z-P.z);camSnap();
    setObj('Дойти до церкви: там остались люди. Улицей к рынку, дальше на север.');S.mark=[-87,-8.6,null];toast('Город под водой. Глубже — медленнее; где дна нет, Эдвард поплывёт сам.',5);
    qSay([[HERO,'В церкви люди. Куда их вести?',VO.hero],[BD,'На север, мимо мотеля, ко второму мосту. Тому самому, где нашли четверых. Там высоко.',VO.doc],[HERO,'(про себя) Тёплая. Как ванна, из которой только что кто-то вышел.',VO.hero]]);});}
const LIGHTN={t:4};
function ep1Play(dt){const ev=a5Once;a5ShipStep(dt);
  if(P.z<49.5&&ev('crane',1,()=>{const c=HF.crane;GONE.crane.off=true;GONE.crane.cols.forEach(q=>q.off=true);c.hide=false;a5Drop(c);qSay([[BD,'Кран! В сторону!',VO.doc]]);wait(4.2).then(()=>{qE('Лёг в воду без плеска. Будто его там приняли.');A5.wt=.5;});}))0;
  ev('ship',SHIP.st===1&&P.z<44&&P.x<-94,()=>{SFX.creak();qE('Шхуна идёт вверх по улице. Сама. Держится правой стороны.');});
  ev('mkt',hypot(P.x+94,P.z-6)<13,()=>{qSay([[HERO,'Где они все? Здесь же была толпа.',VO.hero],[BD,'*смотрит под ноги, в воду* Здесь и есть. Идут вровень с нами.',VO.doc]]);A5.under=1;a5Drop(HF.pole2);});
  if(A5.under){A5.ut=(A5.ut||0)-dt;if(A5.ut<=0){A5.ut=rr(.8,1.7);const a=rr(0,6.28),r=rr(3,7);a5Ring(P.x+cos(a)*r,P.z+sin(a)*r,.28);if(Math.random()<.4)for(let i=0;i<5;i++)PT.add(1,P.x+cos(a)*r+rr(-.2,.2),A5.wl+.04,P.z+sin(a)*r+rr(-.2,.2),0,.5,0,.05,.5,[.5,.8,.7,.5],4);}}
  ev('church',hypot(P.x+87,P.z+8.6)<5.2,()=>a5Church());
  if(A5.ev.churchDone){ev('front',P.x>-83.5&&P.x<-60,()=>{HF.fc.off=true;a5Drop(HF.front);wait(4).then(()=>qE('Стена упала, а за ней накрыт стол. Четыре тарелки. Суп ещё парит.'));});
    if(HF.front.done&&Math.random()<dt*7)PT.add(4,-72.5+rr(-.6,.6),.95,-15.6+rr(-.3,.3),0,.35,0,.14,1.6,[.8,.8,.75,.16],-.1);
    ev('pole',P.x>-62,()=>a5Drop(HF.pole));ev('walter',P.x>-42.5&&P.z<0,()=>a5Walter());}
  else if(P.x>-60&&P.z<8){if(toastT<=0)toast('Сначала — к церкви: люди ждут там. Метка на краю экрана.',3);}
  if(P.z<47&&S.cp[1]>47)a5Cp(-93,44);if(P.z<12&&S.cp[1]>12)a5Cp();}
a5Inter(null,-93.9,-9.2,1.8,'Осмотреть детскую коляску',a5Note({t:'Брошенная коляска',b:'Коляска стоит поперёк дороги, колесо погнуто. Ребёнка в ней не везли. Внутри, под одеяльцем, подоткнутым со всех сторон, — настенные часы, швейная машинка и банка солёных огурцов.<br><br>Часы идут. <i>Кто-то завёл их перед самым уходом.</i>',note:'Коляска на дороге: часы, швейная машинка, банка огурцов. Часы заведены перед самым уходом.'}),()=>A5.ph==='quay'||A5.ph==='flood');
a5Inter(null,-86.2,-11.3,1.7,'Прочесть список на двери',a5Note({t:'Список мелом на двери церкви',b:'Мелом, ровным учительским почерком:<br><i>«Ушли на север, ко второму мосту:<br>Мэй. Гловер. Сэмми. Билли. Ник. Малышка, имени не говорит.<br><s>Пирс</s> — осталась сама».</i><br><br>Ниже — <i>«<s>Хью</s>»</i>. Зачёркнут, вписан снова и зачёркнут ещё раз.<br><br>В самом низу, другой рукой: <i>«Джек, я у моста. Суп на плите. М.»</i>',note:'Список на двери церкви: кто ушёл ко второму мосту. Хью зачеркнули дважды — кто-то не поверил с первого раза.'}),()=>A5.ev.churchDone);
function a5Church(){return a5Scene('церковь',async()=>{a5Air('church');for(const k in RFG)Object.assign(RFG[k],{show:true,face:[-86.5,-5]});const m=RFG.may,f=RFG.fish,w=RFG.widow,V=(who,t,v)=>say(who,t,v);
  HBERN.follow=false;a5Go(HBERN,[[-84.4,-6.4]],3);HBERN.face=[-86.6,-9.6];P.rot=atan2(-86.8-P.x,-9.6-P.z);
  a4shot([-80.6,1.75,-4.2],[-87.6,1.0,-9.8],{d:7,fov:1.0,fv:.86,e2:[-82.4,1.6,-5.2]});m.face=[-84,-9.4];
  await V(MAY,'По двое. Верёвку не выпускать. Кто выпустит — кричи сразу, а не когда страшно станет.',vmay);m.face='P';a5Face(m);
  await E_('Северная дорога, мимо мотеля и до второго моста. Не останавливайтесь.');await V(MAY,'Знаю я этот мост. Двадцать лет на него смотрю, как на тот свет.',vmay);
  f.face=[-78,-2];a4shot([-84.6,1.5,-7.1],()=>[f.x,1.35,f.z],{d:6,fov:.8,fv:.7});await V(FISHW,'Джек придёт, а дома никого. Вы идите. Я подожду и догоню.',vwom);
  a5Go(m,[[-84.5,-9.5]],1.5);m.face=[f.x,f.z];await wait(1);f.face=[m.x,m.z];const mp=m.pose;m.pose=o=>{o.aR=-1.15;o.eR=.25;o.cR=1.1;};a5Two(m,f,{side:-1,dist:2.4,fov:.85});
  await V(MAY,'*берёт её за локоть* Записку оставь. Он у тебя грамотный.',vmay);m.pose=mp;w.face='P';a4shot([-83.8,1.5,-7.6],()=>[w.x,1.4,w.z],{d:7,fov:.74,fv:.62});
  await V(WPIERCE,'А я останусь. Пять лет к воде ходила. Теперь она сама пришла.',{pitch:150,vol:.13});
  m.face=[HBERN.x,HBERN.z];HBERN.face=[m.x,m.z];a5Two(m,HBERN,{side:1,dist:3,fov:.86,fv:.7,d:11});await V(MAY,'*Бернсону* Вы, доктор, с нами не идёте. Тогда здесь скажите. Про Дэнни.',vmay);
  a4shot(()=>[m.x+.5,1.5,m.z+.7],()=>[HBERN.x,1.56,HBERN.z],{d:6,fov:.62,fv:.5});HBERN.pose=(o,t)=>{o.aR=-.5-sin(min(PI,(t%4)))*.2;o.eR=.9;o.look=sin(t*.9)*.3;};await V(BD,'*открывает рот и не может*',{});await wait(1.1);
  a4shot(()=>[HBERN.x-.4,1.5,HBERN.z-.8],()=>[m.x,1.35,m.z],{d:7,fov:.7});m.pose=o=>{o.aR=-1.9;o.eR=.5;o.cR=1.5;};await V(MAY,'Вот и сказали. *поднимает верёвку* Пошли, милые. По двое.',vmay);m.pose=mp;HBERN.pose=null;HBERN.face=null;},
  ()=>{A5.ev.churchDone=1;A5.wt=.6;A5.wr=.004;HBERN.follow=true;let i=0;for(const k of ROPE5){const n=RFG[k];n.walk=[-83-i*.2,-7.2];n.path=[[-79,-5.6],[-64,-5.8],[-34,-7.6]];n.sp=1.75;n.dl=0;n.x=min(n.x,-85.4-i*1.35);i++;}const f=RFG.fish;f.walk=[-79.5,-6];f.path=[[-64,-6.4],[-35.5,-6.4]];f.sp=1.6;RFG.widow.face=[-87,40];
    setObj('Идти с людьми на восток, к развилке у мотеля. Там — северная дорога.');S.mark=[-36,-8,null];a5Cp(-86,-7.5);});}
A5.fix['церковь']=()=>{};
// ---------------------------------------------------------------- EPISODE 2 — «Возвращение Уолтера»: headlights under water, a lantern, a thermos
const WCAR={x:-30.6,z:-9.4,rot:-PI/2};
function a5CarDraw(t){draw(M_car,mM(mT(WCAR.x,-.04,WCAR.z),mRy(WCAR.rot),mRx(.02)),.04);const f=[sin(WCAR.rot),cos(WCAR.rot)],s=[cos(WCAR.rot),-sin(WCAR.rot)];
  for(const q of[-.62,.62]){const x=WCAR.x+f[0]*2.2+s[0]*q,z=WCAR.z+f[1]*2.2+s[1]*q;light(x+f[0]*1.4,.5,z+f[1]*1.4,8,[1,.92,.62]);}light(WCAR.x+f[0]*6.5,.7,WCAR.z+f[1]*6.5,12,[.9,.84,.56]);light(WCAR.x-f[0]*2.6,.7,WCAR.z-f[1]*2.6,4,[.7,.08,.04]);
  if(Math.random()<.25)PT.add(4,WCAR.x-f[0]*2.7,.7,WCAR.z-f[1]*2.7,rr(-.2,.2),.5,rr(-.2,.2),.25,2,[.6,.62,.6,.2],-.1);}
let M_thermos=null,M_beam=null;
function a5WalterProps(n){if(!M_thermos){const g=new Geo(.004);g.cyl(0,-.15,0,.045,.045,.24,14,H('#3d5a48'));g.cyl(0,.09,0,.045,.038,.03,14,H('#a8aca8',.1));g.cyl(0,.12,0,.04,.042,.07,14,H('#b8bcb8',.1));g.cyl(0,-.16,0,.047,.047,.02,14,H('#2a2e2c'));M_thermos=mesh(g);}
  if(n.lant)a5Lantern(a5Hand(n,n.lh||.86,n.lf||.36,-.3),1,sin(S.t*1.6+n.ph)*.07);if(n.th)draw(M_thermos,mM(mT(...a5Hand(n,n.th==='out'?1.24:1.02,n.th==='out'?.56:.3,.24)),mRy(n.rot),mRx(.15)),.004);}
HWALT.after=a5WalterProps;HBERN.after=n=>{if(n.lant)a5Lantern(a5Hand(n,.9,.38,-.3),1,sin(S.t*1.5)*.06);};
const poseW={lamp:o=>{o.aR=-1.45;o.eR=.3;o.cR=1.3;o.aL=-.15;},hold:o=>{o.aR=-.55;o.eR=.75;o.cR=1.3;},give:o=>{o.aR=-.5;o.eR=.8;o.cR=1.3;o.aL=-1.2;o.eL=.35;o.cL=1.1;},tell:(o,t)=>{o.aR=-.5;o.eR=.75;o.cR=1.3;o.aL=-.55+sin(t*2.1)*.22;o.eL=1.0+sin(t*1.7)*.2;o.cL=.35;},brow:(o,t)=>{o.aL=-1.9;o.eL=1.75;o.cL=.5;o.aR=-.4;o.eR=.6;o.cR=1.3;o.hunch=.08;o.look=.05+sin(t)*.05;},cross:o=>{o.aR=-.75;o.aL=-.75;o.eR=1.6;o.eL=1.6;o.aRz=.35;o.aLz=-.35;o.cR=.8;o.cL=.8;},zip:(o,t)=>{const u=.5+.5*sin(t*2.4);o.aR=-.7-.35*u;o.eR=1.5;o.aL=-.5;o.eL=1.5;o.cR=1.2;o.cL=1;o.aRz=.3;}};
function a5Walter(){A5.under=0;return a5Scene('Уолтер',async()=>{a5Air('walter');A5.car=true;A5.wt=.66;A5.wr=.02;A5.flow=.35;const W=HWALT,B=HBERN;Object.assign(W,{show:true,room:null,x:-34.4,z:-8.4,rot:-PI/2,face:'P',lant:1,lh:1.3,lf:.62,pose:poseW.lamp,th:null,y:null,dy:0});
  A5.mix={flow:.06,low:.1,drone:0};P.x=-40.2;P.z=-8.2;P.rot=PI/2;B.follow=false;B.x=-41.6;B.z=-6.6;B.walk=null;B.face=[-35,-8.2];let i=0;for(const k of ROPE5.concat('fish')){const n=RFG[k];n.walk=null;n.path=null;n.x=-31.6+(i%4)*1.25;n.z=-5.6+floor(i/4)*1.3;n.face=[-31,-8.6];i++;}
  a5Card('Возвращение Уолтера');SFX.creak();a4shot([-46,.95,-9.6],[-33.6,1.15,-8.8],{d:6,fov:1.0,fv:.78,e2:[-43.4,1.1,-9.2]});await wait(3.1);
  a5Face(W,{fov:.8});await W_('*светит в лицо* Стой там. Скажи что-нибудь, чего рыба не скажет.');await E_('У тебя в термосе суп. Ты всем врёшь, что кофе.');
  W.lh=.86;W.lf=.36;W.pose=poseW.give;W.th='out';await a5Go(W,[[-38.6,-8.3]],1.5);a5Two(heroN,W,{side:1,dist:2.3,fov:.9,ty:1.45});await W_('*опускает фонарь, суёт термос* Живой. Чёрт бы тебя побрал. Пей. Кофе.');
  a5Face(W,{fov:.76});W.th=null;await E_('*отпивает* Суп.');W.pose=poseW.tell;await W_('Одиннадцать звонков. Столько народу смотрело твой первый выпуск. И девять из них — я.');await E_('Уолтер. Зачем ты приехал?');
  W.pose=poseW.hold;W.look=[-28,-40];await W_('Был вчера в лечебнице, у Финча. Двадцать лет шпарил как по бумажке. А тут взял и замолчал.');W.look=null;a5Two(heroN,W,{side:-1,dist:2.7,fov:.84,fv:.7,d:14,ty:1.45});W.pose=poseW.tell;
  await W_('Потом просит: расскажи свой сон. Любой. Я ему — про собаку. А он плачет.');a5Face(W,{fov:.68,fv:.58,d:12});W.pose=poseW.brow;await W_('*трёт лоб* Они снов не видят, Эдвард. Все четверо. Двадцать лет — ни одного. В картах записано.');W.pose=poseW.hold;
  await E_('Может, им и это велели говорить.');W.pose=poseW.tell;await W_('Про кандалы — велели. А тут он шёпотом: «Мы не сбежали. С нас нечего стало взять».');W.pose=poseW.hold;await W_('«Меня во сне попросили вернуть. Вежливо. Я и вернул». Вот так. Слово в слово.');
  B.pose=(o,t)=>{o.aR=-.4;o.eR=1;o.look=0;};a5Go(B,[[-40.2,-6.7]],1.2);a4shot([-38.2,1.6,-5.7],()=>[B.x,1.52,B.z],{d:7,fov:.72,fv:.62});W.face=[-40.2,-6.7];await B_('*хрипло* Вернул… Двадцать лет я искал, почему у них всё остановилось.');
  await W_('А вы кто будете?');B.face=[W.x,W.z];B.pose=o=>{o.aR=-1.25;o.eR=.2;o.cR=.15;};a5Two(W,B,{side:1,dist:2.4,fov:.88,ty:1.4});await B_('Доктор Бернсон. *протягивает руку*');
  W.pose=o=>{poseW.hold(o);o.hunch=.06;};await W_('*смотрит на руку* «Доктору Э. Бернсону, раз в квартал». Я этот конверт вчера в руках держал.');
  a5Go(W,[[-39.2,-7.5]],1);W.pose=poseW.lamp;await wait(.8);W.lant=0;B.lant=1;SFX.click();W.pose=null;B.pose=o=>{o.aR=-.7;o.eR=.7;o.cR=1.3;};await W_('*вешает ему на пальцы фонарь* Подержите. Раз рука свободна.');
  W.face='P';a5Go(W,[[-36.4,-9.1]],1.6);a5Face(W,{fov:.82});W.pose=o=>{o.aL=-1.1;o.eL=.4;o.aLz=.5;};await W_('Стариков и детей — в машину, остальные пешком за фарами. И ты садись.');
  P.rot=PI/2;a4shot([-36.9,1.55,-6.4],()=>[P.x-.6,.75,P.z],{d:8,fov:.92,fv:.74});P.vis=true;const x0=P.x;SFX.surf&&0;say(HERO,'Не могу. Смотри. *отходит на три шага — вода у ног идёт за ним*',VO.hero);
  for(let q=0;q<30;q++){P.x=lerp(x0,x0-2.6,q/29);P.mv=1;P.ph+=.32;if(q%5===0){a5Ring(P.x+.9,P.z,.55);a5Splash(P.x+1.2,P.z,.35);SFX4.drip();}A5.pull=q/29;await wait(.1);}if(sub)await wait(1.2);
  a5Face(W,{fov:.62,fv:.55});W.pose=poseW.hold;await wait(1.3);await W_('*долго молчит* Я этого не видел. *пауза* Ещё раз покажи.');A5.pull=0;
  a4shot([-37.6,1.6,-8.9],()=>[B.x,1.52,B.z],{d:9,fov:.7,fv:.6});B.face='P';B.pose=(o,t)=>{o.aR=-.7;o.eR=.7;o.cR=1.3;o.aL=-.7+sin(t*1.6)*.15;o.eL=.8;o.cL=.5;};await B_('Она идёт за тем, что я ему вколол. А в моём подвале этого — полные баки. Они лопнули.');
  await B_('Двадцать лет вытяжки. Течёт в воду, вода — в город. Перекрыть и сжечь. Вдвоём, не меньше.');B.pose=o=>{o.aR=-.7;o.eR=.7;o.cR=1.3;};B.gone=a5Go(B,[[-46,-7.2],[-58,-7.6],[-70,-8]],1.9);
  a5Go(W,[[-39.8,-9.6]],1.5);W.face=[-60,-8];a4shot([-37.8,1.55,-7.3],()=>[lerp(W.x,B.x,.5),1.25,lerp(W.z,B.z,.5)],{d:7,fov:.95});await W_('*глядя ему вслед* Ты ему веришь?');await E_('Нет. Но баки настоящие. И если я уйду на запад — вода отстанет от дороги.');
  W.face='P';a5Face(W,{fov:.74});W.pose=poseW.zip;await W_('Отвезу людей и вернусь. *застёгивает куртку* Не спорь. И суп допей.');W.pose=null;
  SFX5.surge();S.shake=.35;a4shot([-38.6,1.5,-7.4],[-60,1.6,-8],{d:5,fov:1.05,fv:.8});await wait(1.9);a5Wreck();A5.wall=true;SFX.stone(1.2);SFX.bigSplash();S.shake=.7;for(let q=0;q<6;q++)a5Splash(-60+rr(-1,1),-22+q*3.6,1.6);A5.wt=1.02;A5.wr=.16;await wait(1.8);},
  ()=>{a5FloodGo();});}
A5.fix['Уолтер']=()=>{if(A5.ph!=='flood')a5FloodGo();};
// ---------------------------------------------------------------- EPISODE 3 — «Затопленный Грейхейвен»: the way west to the doctor's house
let M_wrk=null;const WRK=[];
function a5Wreck(){if(M_wrk)return;const g=new Geo(.02),pm=(n,x,y,z,ry=0,s=1,rx=0,rz=0)=>g.at(mM(mT(x,y,z),mRy(ry),mRx(rx),mRz(rz),mS(s,s,s)),()=>g.model(n));
  // what the wave has piled across the road between the motel and the post office
  pm('a5_rubble',-60.4,0,-24,.3,1.25);pm('a5_trunk',-60,.55,-20.4,.35,1,.05);pm('boat_b',-60.8,1.3,-17,1.1,1.15,0,2.6);pm('a5_rubble',-59.8,.1,-15.6,1.4,1.2);pm('a5_trunk',-60.6,.8,-11.8,-.25,1,-.08);pm('a5_roofraft',-60,.75,-8.4,1.3,1,.35,.2);pm('a5_rubble',-60.6,0,-8.6,.7,1.35);pm('a5_pole',-61.4,.9,-13,.12,1,PI/2-.16);
  pm('wardrobe',-59.2,.3,-5.6,.7,1,.5);pm('a5_rubble',-60,0,-4,.2,1.15);pm('cart',-61.4,.6,-10,1.9,1,.9);pm('a5_trunk',-60.2,1.1,-5,.5,.9,.1);
  // the trunk that bridges the lane south of the post office, and what holds it
  pm('a5_trunk',-62.2,.95,9.4,PI/2,1.02,.02);pm('a5_trunk',-67,.98,9.7,PI/2+.08,1.02,-.03);pm('a5_rubble',-69.9,0,9.2,.8,1);pm('a5_rubble',-59.4,0,9.6,.8,.85);M_wrk=mesh(g);
  WRK.push(col(-61.6,-26.4,-58.6,-2,6));a5Plat(null,-65.6,8.75,-59,10.05,1.34,{id:'log'});a5Plat(null,-70.4,9,-64.8,10.4,1.36,{id:'log'});}
const BELL5={t:3,i:0,win:0,look:0,near:0};const BPAT=[5.4,3.8,6.2,1.3,4.8,5.8,1.2,4.2];
function a5BellTick(dt,d){const b=BELL5;b.t-=dt;b.win=max(0,b.win-dt);if(b.t<=0){b.t=BPAT[b.i++%BPAT.length];b.win=max(b.win,2.9);SFX5.toll(d);b.hit=S.t;}
  b.look+=((b.win>0?1:0)-b.look)*min(1,dt*(b.win>0?3.6:1.6));}
// the changed people stand in the streets up to the chest; at every stroke of the old chapel's bell they turn their heads to it
const STD=[];
function a5StandSet(){if(STD.length)return;const mk=(k,x,z,rot,v,m=4)=>{const o=typeof k==='number'?{base:CHF.wom[k],bn:WOMB[k]}:{base:CH.v[NP[k]],bn:'vill_'+k};STD.push({me:Object.assign(o,{v:MV[v]}),x,z,hx:x,hz:z,rot,m,ph:rnd()*6,wait:0,wom:typeof k==='number'});};
  mk('cook',-88.6,-6.2,.3,'std',3.6);mk('well',-77.6,-9.6,.1,'lanky');mk(3,-79.4,-6.7,-.3,'hunch');mk('passer',-83,-9.8,.2,'mass');mk('loader',-92.4,-9.8,-.2,'long');mk('oldbench',-95.8,-6.4,.4,'std');mk(6,-98.8,-10,.1,'stub');
  mk('well',-94,3,0,'std');mk(3,-87.4,2.6,.2,'lanky');mk('passer',-84.6,8.6,-.2,'hunch');mk('cook',-99.4,8.4,.1,'mass');mk('loader',-97,12.6,0,'std');mk('oldbench',-90.6,8.8,.3,'long');mk('well',-104.8,-1,.2,'mass');}
function a5StandStep(dt){const b=BELL5;let mx=0;for(const s of STD){const dx=P.x-s.x,dz=P.z-s.z,d=hypot(dx,dz);if(d>30)continue;const look=b.win<=0&&d<3.4&&!A5.swim;s.w=(s.w||0)+((look?1:0)-(s.w||0))*min(1,dt*2);if(b.win<=0&&d<2.9&&A5.fy<1.3)mx=max(mx,(P.running?1.25:P.mv?.75:.45)*(1.2-d*.18));
    if(d<.95&&d>.01){const k=(.95-d)*5*dt;a5Slide(dx/d*k,dz/d*k);}if(look&&d<3)faceTo(s,atan2(dx,dz),dt,.8);else faceTo(s,s.r0==null?(s.r0=s.rot):s.r0,dt,.6);}
  b.near=clamp(b.near+(mx>0?mx*dt*.62:-dt*.9),0,1.05);A5.bar=b.near>.04?{v:b.near,t:'они тянутся к вам — отойдите или ждите удара',col:b.near>.65?'#d4503c':'#7fd6c8'}:b.win>0&&STD.some(s=>hypot(P.x-s.x,P.z-s.z)<9)?{v:b.win/2.9,t:'колокол: они отвернулись — идите',col:'#d8b06a'}:null;
  if(b.near>=1&&!A5.busy){b.near=0;a5Pushed();}}
function a5Pushed(){SFX4.wet(2);SFX4.gasp();S.shake=.6;a5Splash(P.x,P.z,1.6);const c=A5.safe||S.cp;a5Scene('оттеснили',async()=>{await fade(1,260);P.x=c[0];P.z=c[1];camSnap();await wait(.35);await fade(0,420);},()=>toast('Холодные ладони развернули вас и вынесли назад — вежливо, как пьяного из гостей. Проходите, <b>пока звучит колокол</b>.',5));}
function a5StandDraw(t){if(S.inside)return;const b=BELL5;for(const s of STD){const d=hypot(s.x-P.x,s.z-P.z);if(d>48)continue;const r=moRig(s.m,s.me.v),el=atan2(22-s.x,-15-s.z),a=clamp(wrapA(el-s.rot),-1.25,1.25),toP=clamp(wrapA(atan2(P.x-s.x,P.z-s.z)-s.rot),-1.1,1.1);
    drawMorph(s.me,s.m,s.x,-.12+sin(t*.7+s.ph)*.03,s.z,s.rot+sin(t*.4+s.ph)*.04,{ph:s.ph,mv:0,jaw:.04+.3*(s.w||0)*(1-b.look),hunch:r.hunch+.04,look:lerp(lerp(sin(t*.3+s.ph)*.15,toP,s.w||0),a,b.look),aR:-.2-.75*(s.w||0)*(1-b.look)+sin(t*.8+s.ph)*.04,aL:-.18,eR:.3,eL:.3});
    if(d<20&&Math.random()<.004)a5Ring(s.x,s.z,.2);}}
function a5FloodGo(){a5Phase('flood',{town:a5TownDraw,play:ep3Play,bound:[-138,-46,-40,46.5],respawn:()=>{BELL5.near=0;}});a5Air('flood');a5Wreck();a5StandSet();Object.assign(A5,{wall:true,stand:true,rope:false,car:true,wt:1.12,wr:.16,flow:1,deep:1,under:0});A5.mix={flow:.17,low:.17,drone:.05};S.inside=null;
  if(P.x>-39)P.x=-42;P.rot=-PI/2;const B=HBERN;B.follow=false;B.show=B.x>-58;a5Cp(-44,-8);A5.safe=[-44,-8];BELL5.t=6;SHIP.on=true;SHIP.st=2;SHIP.x=-98.2;SHIP.z=19;SHIP.roll=.2;if(!SHIP.c){a5ShipStep(.001);}GONE.schooner.off=true;GONE.crane.off=true;GONE.crane.cols.forEach(q=>q.off=true);Object.assign(HF.crane,{hide:false,th:1.53,done:true,go:false});HF.fc.off=true;
  for(const h of[HF.front,HF.pole,HF.pole2]){if(!h.done){h.th=h.end;h.done=true;h.go=false;if(h.on&&!h.p)h.on(h);}}
  if(!A5.ev.drift){A5.ev.drift=1;for(let i=0;i<4;i++)a5Float(['crate_a','barrel','door','crate_b'][i],-110+rr(-1.6,1.6),-30+i*5,{r:.5,dr:i===2?.02:.35,lx:i===1||i===2?PI/2:0,oy:i===1?.3:0,sc:.85,leash:99,run:1});a5Float('a5_roofraft',-107,-8.6,{r:1.8,dr:.12,mass:9,ride:[2.5,1.7,.24],leash:4.5,rot:.3,w:.03});a5Float('a5_roofraft',-64.4,15.5,{r:1.8,dr:.12,mass:9,ride:[2.5,1.7,.24],leash:4,rot:1.2,w:-.03});a5Float('boat_b',-119,-6.4,{r:1.1,dr:.12,mass:6,leash:3});a5Float('armchair',-82,-5,{r:.5,dr:.5,lx:.5,leash:5});a5Float('bed',-101.5,2,{r:.9,dr:.35,mass:3,leash:4});}
  a5Card('Затопленный Грейхейвен');setObj('Дойти до дома доктора на Холмовой. Дорогу перегородило — ищите обход: <b>через почту</b> (разбитое окно) или <b>южнее, по бревну</b>.');S.mark=[-49,2.4,null];wait(3).then(()=>{if(A5.ph==='flood')qE('Я на запад — и она на запад. Хорошо. Иди, иди. За мной.');});}
function ep3Play(dt){const ev=a5Once;if(!S.inside){
    a5BellTick(dt,hypot(P.x-22,P.z+15));a5StandStep(dt);
    for(const f of A5F)if(f.run&&(f.z>-9||hypot(f.x+110,f.z+20)>14)){f.x=f.hx=-110+rr(-1.8,1.8);f.z=f.hz=-31;f.vz=1;f.vx=0;}
    ev('car',P.x<-66,()=>{A5.car=false;HWALT.show=false;for(const k in RFG)if(k!=='widow')RFG[k].show=false;HBERN.show=false;});
    ev('over',(P.x<-61&&P.z>-3)||P.x<-63,()=>{setObj('Пройти рынок и дорогу у церкви. Изменённые стоят в воде: <b>идите, пока звучит колокол</b>.');S.mark=[-104,-8,null];a5Cp(-64,-1);A5.safe=[-64.4,-7.4];toast('На каждый удар колокола они поворачивают головы. Это ваше время.',5);});
    ev('bell1',P.x<-46&&BELL5.i>0,()=>qSay([[HERO,'(про себя) Старая часовня. Кто-то бьёт в колокол. Без счёта, как пьяный в дверь.',VO.hero],[HERO,'(про себя) Удар — и все поворачивают головы. Вот сейчас. Пока звук не стих.',VO.hero]]));
    ev('cur',A5.dep>.3&&hypot(A5.cx,A5.cz)>1.1,()=>{qE('Тянет к морю. Ровно, без рывков. Как за рукав.');if(P.x>-100)toast('Течение сносит к морю. <span class="kb">Shift</span> — идти сильнее; у стен тянет слабее.',5);});
    ev('deep',A5.swim&&P.x<-99,()=>qE('Дна нет. Вчера тут стоял забор, я за ним прятался.'));if(A5.swim&&!A5.ev.swimT){A5.ev.swimT=1;toast('Вы плывёте. <span class="kb">Shift</span> — грести сильнее. На плавучую крышу можно выбраться: просто плывите к ней.',5);}
    ev('raft',A5.ride,()=>{S.mode==='play'&&qE('Труба ещё тёплая. Внизу топили до последнего.');});
    ev('cook',hypot(P.x+88.6,P.z+6.2)<5,()=>qE('Этот продавал мне рыбу и отводил глаза. Теперь не отводит.'));
    if(P.x<-80&&P.x>-84&&P.z<-3)A5.safe=[-81.2,-8.1];if(P.x<-100&&A5.safe[0]>-100)A5.safe=[-101,-8];
    ev('past',P.x<-102,()=>{setObj('Подняться по Холмовой к дому доктора (9). Течение сносит вниз — держитесь стены.');S.mark=[-110,-33.4,null];a5Cp(-103,-8);});
    ev('hill',P.z<-13&&P.x<-104,()=>{a5Air('hill');a5Cp(-110,-14);});ev('door',P.z<-24&&P.x<-104,()=>qE('Холмовая, девять. В подвале свет, зелёный. Он уже там.'));if(P.z>-10&&AT.key==='hill')a5Air('flood');}
  }
// ---- flooded interiors: the post office and the school
const a5Shell=(g,r,h,wall,o={})=>{const[x0,z0,x1,z1]=[r.x0,r.z0,r.x1,r.z1],cx=(x0+x1)/2,cz=(z0+z1)/2,w=x1-x0,d=z1-z0,W1=H(wall),W2=H(o.wall2||wall),F1=H(o.floor||'#4a3b2c'),F2=H(o.floor2||'#423427'),tr=H(o.trim||'#33281e');
  for(let i=0,n=Math.ceil(d/.32);i<n;i++)g.bx(cx,-.1,z0+(i+.5)*d/n,w,.1,d/n-.012,i%3?F1:F2);g.bx(cx,-.16,cz,w,.05,d,H('#0c0f0e'));
  const gap=o.gaps||[],seg=(ax,a0,a1,fix,out)=>{const cuts=gap.filter(q=>q[0]===out).sort((p,q)=>p[1]-q[1]);let a=a0;const put=(b0,b1,y0,y1,col)=>{if(b1-b0<.02)return;const m=(b0+b1)/2,l=b1-b0;ax==='x'?g.bx(m,y0,fix,l,y1-y0,.16,col):g.bx(fix,y0,m,.16,y1-y0,l,col);};
    const full=(b0,b1)=>{put(b0,b1,0,1.05,W2);put(b0,b1,1.05,h,W1);put(b0,b1,1.03,1.11,tr);};for(const q of cuts){full(a,q[1]);if(q[3]>0)put(q[1],q[2],0,q[3],W2);if(q[4]<h)put(q[1],q[2],q[4],h,W1);a=q[2];}full(a,a1);};
  seg('x',x0,x1,z0-.08,'n');seg('x',x0,x1,z1+.08,'s');seg('z',z0,z1,x0-.08,'w');seg('z',z0,z1,x1+.08,'e');
  if(!o.open){g.bx(cx,h,cz,w,.1,d,H(o.ceil||'#5a5548'));for(let x=x0+1.2;x<x1;x+=2.4)g.bx(x,h-.16,cz,.18,.16,d,tr);}
  col(x0-.4,z0-.4,x1+.4,z0,h);col(x0-.4,z1,x1+.4,z1+.4,h);col(x0-.4,z0,x0,z1,h);col(x1,z0,x1+.4,z1,h);};
// a window frame with torn sashes; outside it — grey light
const a5Win=(g,x,z,side,y0=.9,y1=2.2,w=1.5,em=.35)=>{const f=H('#6a5a44'),L=H('#6f9088',em);g.at(mM(mT(x,0,z),mRy(side)),()=>{g.bx(0,y0,-.3,w,y1-y0,.04,L);g.bx(0,y0-.06,0,w+.2,.08,.26,f);g.bx(0,y1,0,w+.2,.09,.24,f);for(const s of[-1,1])g.bx(s*(w/2+.05),y0,0,.1,y1-y0,.24,f);});};
A5R.a5post={pool:[340,-6,356,6],cur:(x,z)=>[-.35,.1*sin(z)],build(){const g=new Geo(.02),r=ROOMS.a5post,pm=(n,x,y,z,ry=0,s=1,rx=0)=>g.at(mM(mT(x,y,z),mRy(ry),mRx(rx),mS(s,s,s)),()=>g.model(n));
   a5Shell(g,r,3,'#6e7466',{wall2:'#4a4a3a',floor:'#54442f',gaps:[['e',1.4,2.9,.9,2.2],['w',-3.4,-1.9,.9,2.2],['s',346,347.6,1.1,2.2]]});a5Win(g,356,2.15,-PI/2);a5Win(g,340,-2.65,PI/2);a5Win(g,346.8,6,PI,1.1,2.2,1.6,.2);
   pm('counter',348.2,0,.6,PI/2,1);pm('a5_pigeonholes',343.8,0,-5.7,0,1);pm('a5_pigeonholes',347,0,-5.7,0,1);pm('a5_pigeonholes',350.2,0,-5.7,0,1);pm('noticeboard',353.4,.2,-5.8,0,.9);pm('a5_rubble',354.6,0,4.6,.4,.7);pm('safe',341.2,0,4.6,PI/2,1);
   g.bx(350.4,2.35,3,.05,.65,.05,H('#2a2620'));g.cyl(350.4,2.1,3,.26,.1,.26,12,H('#3c5a4c'));g.sph(350.4,2.08,3,.09,.1,.09,H('#ffe0a0',.9),8,5);
   const br=H('#8a6e36');g.bx(348.2,1.05,-1.2,.3,.34,.2,H('#2c2a26'));g.cyl(348.2,1.39,-1.2,.16,.16,.02,14,br);this.m=mesh(g);col(347.5,-2.1,348.9,3.2,1.2);col(342,-6,352,-5.2,2.4);col(340.6,4,341.9,5.4,1.4);
   const pa=['#d8ceb0','#cfc6ac','#e0d8c2'];this.let=[];for(let i=0;i<34;i++)this.let.push([rr(340.6,355.4),rr(-4.8,5.6),rr(0,6),i%3]);this.lm=pa.map(c=>{const q=new Geo(0);q.bx(0,-.004,0,.2,.012,.12,H(c));q.bx(.065,.009,.03,.035,.004,.03,H('#8a3a2a'));return mesh(q);});},
  draw(t){light(350.4,1.9,3,7,[.75*(.7+.3*sin(t*13)*sin(t*3.1)),.5,.24]);light(354.6,1.7,2.1,6,[.26,.42,.4]);light(341.4,1.7,-2.6,6,[.26,.42,.4]);light(347,.7,-3,5,[.05,.3,.2]);
   for(const l of this.let){l[0]-=.11*(R.fxDt||0);l[1]+=sin(t*.3+l[2])*.03*(R.fxDt||0);if(l[0]<340.4)l[0]=355.4;draw(this.lm[l[3]],mM(mT(l[0],A5.rw+.01+a5WaveY(l[0],l[1]),l[1]),mRy(l[2]+t*.05)),0);}}};
A5R.a5school={pool:[370,-7,390,7],cur:(x,z)=>[0,.12],build(){const g=new Geo(.02),r=ROOMS.a5school,pm=(n,x,y,z,ry=0,s=1,rx=0)=>g.at(mM(mT(x,y,z),mRy(ry),mRx(rx),mS(s,s,s)),()=>g.model(n));
   a5Shell(g,r,3.4,'#7a7f70',{wall2:'#4c5a4c',floor:'#5a4a34',gaps:[['s',372,373.8,1,2.5],['s',376,377.8,1,2.5],['s',382,383.8,1,2.5],['s',386,387.8,1,2.5]]});for(const x of[372.9,376.9,382.9,386.9])a5Win(g,x,7,PI,1,2.5,1.8,.3);
   const bd=H('#1f2a26'),fr=H('#5a4632'),ck=H('#c8ccc0',.12);g.bx(380,.95,-6.86,5.2,1.55,.08,fr);g.bx(380,1.03,-6.82,5,1.38,.08,bd);for(let i=0;i<5;i++)for(let j=0;j<11;j++)if((i*7+j*5)%9)g.bx(378+j*.38+(i%2)*.08,2.18-i*.22,-6.775,.2+.1*((i+j)%2),.022,.01,ck);   // rows of a dictation
   pm('a5_labdesk',380,0,-4.6,PI,.92);g.cyl(371.6,0,-5.6,.42,.46,1.25,14,H('#2a2c2c'));g.cyl(371.6,1.25,-5.6,.12,.12,2.2,10,H('#232525'));g.bx(371.6,.42,-5.16,.34,.26,.06,H('#c0502a',.45));
   for(let i=0;i<6;i++){g.bx(371.2+i*.7,1.5,-6.84,.5,.36,.03,H(['#b0a88a','#9aa890','#c0b490'][i%3]));g.sph(371.2+i*.7,1.66,-6.81,.12,.08,.012,H(['#4a6a7a','#3a5a6a','#51707a'][i%3]),8,5);}pm('a5_rubble',388.6,0,-5.4,.6,.8);this.m=mesh(g);
   col(378.2,-5.2,381.8,-4,1.3);col(371,-6.2,372.2,-5,3);
   for(let i=0;i<3;i++)for(let j=0;j<5;j++)a5Float('a5_schooldesk',373.6+j*3.2,-1+i*2.7,{room:'a5school',r:.62,dr:.34,mass:2,w:0,rot:PI+.0,leash:.5,still:1});a5Float('chair',384.6,-4,{room:'a5school',r:.4,dr:.3,lx:1.3,leash:3});},
  draw(t){light(371.6,1.2,-4.6,6,[.7,.3,.12]);for(const x of[373,379,385])light(x,1.8,5.6,7,[.28,.42,.4]);light(380,2,-5,5,[.3,.36,.3]);}};
const enterI=(room,x,z,rot,rw)=>()=>a5Scene('вход',async()=>{glassBreak&&noise(.5,{f:1800,to:500,type:'bandpass',q:1,vol:.12});await a5Room(room,x,z,rot,{air:'room',set:()=>{A5.rw=A5.rt=rw;A5.mix={flow:.07,low:.12,drone:.02};}});},()=>{BELL5.near=0;});
const leaveI=(x,z,rot)=>()=>a5Scene('выход',async()=>{await a5Room(null,x,z,rot,{air:'flood',bound:[-138,-46,-40,46.5],set:()=>{A5.mix={flow:.17,low:.17,drone:.05};}});});
a5Inter(null,-47.5,2.4,1.8,'Влезть в окно почты',enterI('a5post',354.8,2.1,-PI/2,.95),()=>A5.ph==='flood');a5Inter('a5post',355.2,2.1,1.5,'Вылезти на улицу, к мотелю',leaveI(-46.6,2.4,PI/2));a5Inter('a5post',340.8,-2.6,1.5,'Вылезти в переулок за завалом',leaveI(-61.3,2,-PI/2));a5Inter(null,-60.6,2,1.6,'Влезть в окно почты',enterI('a5post',341.6,-2.6,PI/2,.95),()=>A5.ph==='flood');
a5Inter(null,-127,9,1.9,'Войти в школу',enterI('a5school',388.6,5.2,PI,.92),()=>A5.ph==='flood');a5Inter('a5school',389,6,1.7,'Выйти на улицу',leaveI(-127,9.8,0));
a5Inter('a5post',350.2,-4.7,1.7,'Вынуть связку писем из ячейки',a5Note({t:'Неотправленное письмо. Почта Грейхейвена',b:'<i>«Дэнни, сынок,<br>пишу в Бостон опять, хоть ты и не отвечаешь. Отец говорит — не пиши, занят человек. Я связала тебе варежки. Размер взяла старый: руки ведь у взрослых уже не растут, да?<br>Напиши одно слово. Можно без подписи, я почерк узнаю.<br>Мама».</i><br><br>В связке таких сто сорок четыре. На верхнем — карандашом, рукой почтмейстера: <i>«Не отправлять. Матери не говорить. Марки ей вернуть я не придумал как».</i>',note:'Почта: сто сорок четыре письма бабушки Мэй сыну в Бостон. Ни одно не отправили. «Матери не говорить».',then:()=>Eps('Письма плавают. Чернила сошли, марки целы. Теперь все адресованы никому.')}));
a5Inter('a5school',380,-3.6,1.8,'Раскрыть школьный журнал',a5Note({t:'Школьный журнал мисс Гловер. Последняя запись',b:'<i>«Вторник. Присутствуют девятнадцать.<br>Билли просил пересадить его от печки к окну. Говорит, жарко. На окне лёд.<br>Диктант. Я диктовала: „Лодка стоит у причала“. Четырнадцать детей написали: „Лодка стоит на дне“. Почерк у всех разный, никто не списывал. Ошибок нет.<br>Я поставила всем пять.<br>Сэмми написал как надо. Подошёл после урока и спросил, не двойка ли у него».</i>',note:'Школьный журнал: учительница диктовала «Лодка стоит у причала», четырнадцать детей написали «на дне». «Я поставила всем пять».',then:()=>Eps('Парты всплыли и встали рядами. Лицом к морю.')}));
a5Inter(null,-128.5,-12.1,1.9,'Прочесть записку на двери пекарни',a5Note({t:'Записка на двери пекарни',b:'<i>«Закрыто. Хлеб на столе, берите, кто голодный. Денег не кладите.<br>Печь прошу не гасить: Анна с девочками, может, ещё вернётся, а она мёрзнет.<br>Если вода дойдёт до порога, переложите хлеб на верхнюю полку.<br>Тесто сегодня вышло солёное. Соль я не клал.<br>Дверь не заперта и не будет.<br>Оуэн».</i><br><br>Верхняя полка полна. <i>Кто-то переложил. Мокрой рукой: на каждой корке пять вмятин и плёнка между ними.</i>',note:'Пекарня: Оуэн просил не гасить печь и переложить хлеб повыше. Кто-то из изменённых переложил.'}),()=>A5.ph==='flood');
a5Inter(null,-92.6,12.6,2.4,'Поднять журнал из лодки',a5Note({t:'Судовой журнал «Агнессы»',b:'<i>«1:20. Улова нет. Марте обещал ночью не ходить. Двадцать лет обещаю.<br>2:05. Стоят в воде вокруг борта. Билл тоже, мой матрос. Час назад сам туда шагнул.<br>2:40. Забил колокол старой часовни. Все повернулись и пошли на него. Между ударами встают и ждут, как коровы у закрытых ворот.<br>3:00. Пока звонит, они там, а не на дороге. Кто бы ни звонил — не бросай.<br>3:10. Пальцы не держат карандаш. Билл машет».</i>',note:'Журнал «Агнессы»: изменённые идут на колокол старой часовни, а между ударами стоят. «Пока звонит, они там, а не на дороге».'}),()=>A5.ph==='flood');
a5Inter(null,-110,-33.7,1.9,'Войти в дом доктора',()=>a5LabEnter(),()=>A5.ph==='flood');
// ---------------------------------------------------------------- INTERLUDE — the boat: from the doctor's roof to the old chapel over the drowned streets
const BT={x:0,z:0,rot:0,v:0,lat:0,vl:0,i:0,done:false},BPATH=[[-109.6,-26.6],[-109.8,-13.4],[-105,-8.4],[-94,-7.6],[-60,-7.6],[-30,-8.4],[0,-8],[16,-7.4],[21.6,-8.4]];
const BOB=[[-97,-8.6,1.1,'a5_trunk'],[-84,-5.6,1.7,'a5_roofraft'],[-74,-10.4,1,'wardrobe'],[-66,-6.4,1.1,'a5_trunk'],[-52,-9.8,1.7,'a5_roofraft'],[-43,-6,.9,'barrel'],[-34,-9.6,1.1,'a5_trunk'],[-21,-6.4,1.2,'boat_b'],[-9,-10.2,1.6,'a5_roofraft'],[4,-6.2,1.1,'a5_trunk']];
function a5BoatDraw(t){const b=BT,y=A5.wl-.16+a5WaveY(b.x,b.z);const M=mM(mT(b.x,y,b.z),mRy(b.rot),mRz(-b.vl*.05+sin(t*1.3)*.02),mRx(sin(t*1.1)*.02));draw(a5m('boat_a'),M,.02);
  const st=sin((b.st||0));for(const s of[-1,1]){const p=mP(M,[s*.7,.6,-.12]),h=a5Hand(HWALT,.95,.5,-s*.3);draw(M_oar,mM(mT(...p),mAlignY(vNorm(vSub(h,p))),mT(0,-.12,0)),.006);}
  const L=mP(M,[.1,.3,1.62]);if(A5.boatL)a5Lantern([L[0],L[1]+.44,L[2]],1,sin(t*1.2)*.05);}
function a5BoatSeat(){const f=[sin(BT.rot),cos(BT.rot)];HWALT.x=BT.x-f[0]*.55;HWALT.z=BT.z-f[1]*.55;HWALT.y=A5.wl-.12;HWALT.rot=BT.rot;HWALT.dy=-.05;P.x=BT.x+f[0]*1.05;P.z=BT.z+f[1]*1.05;A5.fy=A5.wl-.02+a5WaveY(BT.x,BT.z);P.eyeOffset=A5.fy;}
const rowPose=o=>{const s=sin(BT.st||0),c=cos(BT.st||0);o.sit=1;o.aR=-1.12-.2*c;o.aL=-1.12-.2*c;o.eR=.5+.4*s;o.eL=.5+.4*s;o.cR=1.4;o.cL=1.4;o.hunch=.12+.16*s;o.look=0;};
function a5BoatGo(){a5Phase('boat',{town:a5TownDraw,play:boatPlay,tick:dt=>{if(A5.boat)BT.st=(BT.st||0)+dt*(BT.v>.2?2.3:.5);}});a5Air('boat',true);S.inside=null;Object.assign(A5,{wl:4.35,wt:4.35,deep:0,flow:.4,stand:false,car:false,wall:false,rope:false,boat:true,boatL:false,lant:1,keepY:false});A5.mix={flow:.07,low:.1,drone:0};A5F.forEach(f=>f.off=!f.boat);for(const k in RFG)RFG[k].show=false;HBERN.show=false;
  if(!A5.roofP){A5.roofP=a5Plat(null,-113,-35,-107,-30.8,4.52);for(const[x,z,r,n]of BOB)a5Float(n,x,z,{boat:1,r,dr:n==='barrel'?.35:.14,lx:n==='barrel'?PI/2:n==='wardrobe'?-PI/2:0,oy:n==='barrel'?.3:0,mass:n==='a5_roofraft'?7:3,leash:2,w:.02});}for(const f of A5F)if(f.boat){f.off=false;f.x=f.hx;f.z=f.hz;f.y=4.2;}
  WRK.forEach(c=>c.off=true);Object.assign(BT,{pi:-1,pa:0,pt:0,gh:0,x:-109.7,z:-13,rot:PI,v:0,lat:0,vl:0,i:0,done:false,k:0});Object.assign(HWALT,{show:true,room:null,face:null,walk:null,follow:false,pose:rowPose,lant:0,th:null,look:null});
  A5.snapY=5;P.x=-110;P.z=-32;P.rot=.6;CAM.pitch=0;camSnap();
  a5Scene('крыша',async()=>{A5.boatWait=true;await fade(0,900);await Eps('Вода гаснет. Просто вода. И никто больше не кричит.');await Eps('Его ещё слышно, через трубу. Отто Вебер. Тридцать два. Дочитал.');
    const x0=BT.x,z0=BT.z;a4shot([-110.6,6.1,-33.2],()=>[BT.x,5,BT.z],{d:7,fov:.95,fv:.82});for(let i=0;i<=50;i++){const u=eas(i/50);BT.x=lerp(x0,-109,u);BT.z=lerp(z0,-28.9,u);BT.rot=lerp(PI,PI*1.5,u*u);const f=[sin(BT.rot),cos(BT.rot)];HWALT.x=BT.x-f[0]*.55;HWALT.z=BT.z-f[1]*.55;HWALT.y=A5.wl-.12;HWALT.rot=BT.rot;if(i%9===0)a5Ring(BT.x,BT.z,.4);await wait(.07);}
    await W_('*упирается веслом в конёк крыши* Прыгай. Она тонет медленнее, чем кажется.');await fade(1,300);S.seated=true;S.frozen=true;A5.keepY=true;A5.boatWait=false;A5.boatL=true;A5.lant=0;BT.x=-109.4;BT.z=-27.5;BT.rot=0;a5BoatSeat();a4shotEnd();P.rot=BT.rot;CAM.pitch=-.05;await fade(0,500);},
    ()=>{S.seated=true;S.frozen=true;A5.keepY=true;A5.boatWait=false;A5.boatL=true;A5.lant=0;BT.go=true;setObj('Плыть к колоколу старой часовни.');S.mark=[22,-15,null];toast('Правьте лодкой: <span class="kb">A</span> / <span class="kb">D</span> — левее и правее. Обходите крыши и брёвна.',6);A5.bt=0;});}
const BOATL=[[4,()=>W_('Люди у моста. Сорок один. Я два раза пересчитал.')],[9,()=>E_('Их была тысяча.')],[12,()=>W_('*не отвечает, гребёт* А этот где? Доктор.')],[17,()=>{E_('*ставит фонарь на скамью* Просил вернуть. Сказал — подержал.');}],[23,()=>W_('*долго гребёт* Руки я ему так и не подал.')],[28,()=>E_('Ты мог уехать. Мост, дорога, сухие носки.')],[32.5,()=>W_('Мог. Радио в машине сломано. Скучно. *слушает колокол* Кто там лупит? Ни такта, ни совести.')],[39.5,()=>E_('Вот туда и греби.')]];
function boatPlay(dt){if(!BT.go)return;const b=BT;S.seated=true;S.frozen=true;A5.bt+=dt;while(b.k<BOATL.length&&A5.bt>BOATL[b.k][0]&&!sub)BOATL[b.k++][1]();a5BellTick(dt,hypot(b.x-22,b.z+15));
  const t=BPATH[b.i];if(!t){if(!b.done){b.done=true;BT.go=false;a5BellGo();}return;}const pr=b.i?BPATH[b.i-1]:[-109.4,-27.6],dx=t[0]-pr[0],dz=t[1]-pr[1],l=hypot(dx,dz),ux=dx/l,uz=dz/l;let inp=(K.KeyD||K.ArrowRight?1:0)-(K.KeyA||K.ArrowLeft?1:0);if(TJ.on&&abs(TJ.x)>.2)inp=TJ.x;
  b.v+=(2.9-b.v)*min(1,dt*.8);b.vl+=(inp*2.2-b.vl)*min(1,dt*1.6);const ox=b.x,oz=b.z,al=(b.x-pr[0])*ux+(b.z-pr[1])*uz,la=(b.x-pr[0])*-uz+(b.z-pr[1])*ux;
  let vl=b.vl;const lim=b.i<3?1.3:4.2;if(la>lim)vl=min(vl,-.8);if(la<-lim)vl=max(vl,.8);
  let vx=ux*b.v-uz*vl,vz=uz*b.v+ux*vl;for(const f of A5F){if(!f.boat||f.off)continue;const ex=b.x-f.x,ez=b.z-f.z,d=hypot(ex,ez),r=f.r+1;if(d<r){const q=(r-d)*3;vx+=ex/d*q;vz+=ez/d*q;f.vx-=ex/d*1.4/f.mass;f.vz-=ez/d*1.4/f.mass;if(!f.ht||S.t-f.ht>1.5){f.ht=S.t;b.v*=.35;SFX.thud();SFX.creak();S.shake=max(S.shake,.35);a5Splash((b.x+f.x)/2,(b.z+f.z)/2,.8);}}}
  const gh=b.gh>0;b.gh=max(0,(b.gh||0)-dt);if(b.pi!==b.i||al>(b.pa||0)+.4){b.pi=b.i;b.pa=al;b.pt=0;}else if((b.pt+=dt)>3.5){b.pt=0;b.gh=3;}   // no headway for a while: the current lifts the boat over whatever holds it
  if(gh||!hitAt(b.x+vx*dt,b.z,.9))b.x+=vx*dt;else b.z+=(t[1]-b.z>0?1:-1)*dt*1.2;if(gh||!hitAt(b.x,b.z+vz*dt,.9))b.z+=vz*dt;else b.x+=(t[0]-b.x>0?1:-1)*dt*1.2;
  if(al>l-1)b.i++;const tr=atan2(ux*b.v-uz*vl*.6,uz*b.v+ux*vl*.6);const d0=wrapA(tr-b.rot)*min(1,dt*1.5);b.rot+=d0;P.rot+=d0;b.rg=(b.rg||0)-dt;if(b.rg<=0){b.rg=.55;a5Ring(b.x,b.z,.3);if(sin(b.st)>0)noise(.5,{f:800,to:300,type:'bandpass',q:.8,vol:.05,att:.1});}
  b.sk=(ox===b.x&&oz===b.z)?(b.sk||0)+dt:0;if(b.sk>2.5){b.x=t[0];b.z=t[1];b.sk=0;}a5BoatSeat();}
