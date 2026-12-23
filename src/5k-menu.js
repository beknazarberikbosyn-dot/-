// ================= MAIN MENU: the living harbour behind the list, the flock of ravens between scenes, saved progress =================
const MENU={on:false,busy:false,t:0,k:0,beam:0,face:0,sav:null,st:null,tk:0,off:/dev=/.test(location.hash),armed:0};   // off: the developer mode never touches the saved game
const LHX=50,LHZ=34,LHY=14.35,POLE=[33.5,58.3],PARM=-.6;   // the lamp of the lighthouse, the post with the lantern at the edge of the picture

// ---------------------------------------------------------------- saved progress: the stage names of the developer menu are the checkpoints
const ACTS5=[['town','Акт I','Грейхейвен'],['upstairs','Акт II','Дом доктора'],['return','Акт III','Возвращение'],['act4_chapel','Акт IV','Город утонувших'],['act5_quay','Акт V','Последний прилив']];
const A3ST={cave:'return',walk:'return',enc:'return',chase:'chase',house:'defense',escort:'escort',chapel:'chapelend'},
 A4ST={chapel:'act4_chapel',turn:'act4_chapel',chapel2:'act4_chapel',knife:'act4_chapel',cut:'act4_chapel',out:'act4_chapel',street:'act4_street',knock:'act4_church',church:'act4_church',siege:'act4_church',barricade:'act4_church',bar:'act4_church',
  vestry:'act4_records',talk6:'act4_records',first:'act4_first_change',door:'act4_first_change',fc:'act4_market',market:'act4_city',girl:'act4_city',girlT:'act4_city',escort:'act4_escort',deliver:'act4_escort',origin:'act4_revelation',talk8:'act4_revelation',origin2:'act4_revelation',quayT:'act4_revelation',quay:'act4_quay',finale:'act4_finale'},
 A5PH={flood:'act5_flood',lab:'act5_lab',boat:'act5_boat',bell:'act5_bell',road:'act5_road',last:'act5_last',hill:'act5_epilogue'};
function stageNow(){if(A5.on)return A5PH[A5.ph]||(A5.ev&&A5.ev.churchDone?'act5_walter':SHIP.st>=2?'act5_church':'act5_quay');
  if(A4.on)return A4ST[A4.ph]||null;if(A3.ph)return A3ST[A3.ph]||null;
  return S.caveTalk?'rlyeh':S.toCave?'cave':S.winBroken?'churchin':S.h1?'church':S.robe?'paul':S.up?'upstairs':S.injected&&S.curfew?'play':S.inDoc?'doctor':S.stalk?'stalk':S.cellarIn?'cellar':S.kicked?'back':S.pubKnown?'pub':S.explore?'town':null;}
const stIdx=s=>STAGES.indexOf(s),lsGet=k=>{try{return JSON.parse(localStorage.getItem(k)||'null');}catch(e){return null;}},lsSet=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}};
function savRead(){const v=lsGet('zovSave');MENU.sav=v&&typeof v==='object'?{st:stIdx(v.st)>=0?v.st:null,max:stIdx(v.max)>=0?v.max:null,eggs:v.eggs||{},notes:Array.isArray(v.notes)?v.notes:[],deaths:+v.deaths||0,hallN:+v.hallN||0,cut:v.cut,sec:+v.sec||0,obj:typeof v.obj==='string'?v.obj:''}:null;return MENU.sav;}
function savTick(dt){if(MENU.off||MENU.on||(MENU.tk-=dt)>0)return;MENU.tk=1;
  if(S.act5end){if(!MENU.done){MENU.done=1;const v=savRead()||{};lsSet('zovSave',{max:'act5_epilogue',st:null,eggs:v.eggs});}return;}
  if(S.mode!=='play')return;const st=stageNow();if(!st||MENU.st&&stIdx(st)<stIdx(MENU.st))return;const v=MENU.sav||{};MENU.st=st;
  const max=v.max&&stIdx(v.max)>stIdx(st)?v.max:st;MENU.sav={st,max,eggs:S.eggs,notes:S.notes,deaths:S.deaths,hallN:S.hallN||0,cut:A5.cut,sec:Math.round(S.t-(S.t0||0)),obj:S.obj};lsSet('zovSave',MENU.sav);}
// the settings live between visits too
const SETS=['sVol','sAmb','sQ','sFog','sDiff','sSub','sOut','sHatch','sShake'];
function setsInit(){const v=lsGet('zovSet');if(v)for(const id of SETS){const e=$(id);if(!(id in v))continue;if(e.type==='checkbox')e.checked=!!v[id];else{const o=e.value;e.value=v[id];if(!e.value)e.value=o;}e.dispatchEvent(new Event(e.type==='range'?'input':'change'));}
  for(const id of SETS)$(id).addEventListener('change',()=>{const o={};for(const k of SETS)o[k]=$(k).type==='checkbox'?$(k).checked:$(k).value;lsSet('zovSet',o);});}

// ---------------------------------------------------------------- the harbour: camera, light and moving things
let M_mpole=null,M_mshade=null,M_mdrum=null,M_mboat=null,M_mboat2=null;
function menuMeshes(){if(M_mpole)return;let g=new Geo(.02);const w=PAL.woodD,x=0,z=0,ir=HM('#1c1d1d','iron');
  g.cyl(x,-3,z,.11,.085,6.35,9,w);g.at(mM(mT(x,2.95,z),mRz(PI/2)),()=>g.cyl(0,-.12,0,.05,.045,1.15,8,w));g.at(mM(mT(x,2.42,z),mRz(.86)),()=>g.cyl(0,0,0,.032,.032,.74,6,w));   // the arm and its brace
  for(const y of[2.86,1.1])g.cyl(x,y,z,.1,.1,.05,10,ir);for(let i=0;i<5;i++)g.cyl(x,.62+i*.055,z,.125,.125,.045,10,HM('#8a7650','rope'));M_mpole=mesh(g);
  // the lamp of the lighthouse: two blind plates that turn around the light and leave two windows for the beams
  g=new Geo(.02);for(const s of[0,PI])for(let i=0;i<7;i++){const a=s+.42+i*(PI-.84)/6;g.at(mM(mRy(a),mT(0,0,1.02)),()=>g.bx(0,-.72,0,.42,1.44,.03,ir));}
  for(const y of[-.76,.7])g.cyl(0,y,0,1.05,1.05,.06,18,ir);M_mdrum=mesh(g);
  // the hand lantern on the post: a brass half-shade that turns around the wick
  g=new Geo(.005);for(let i=0;i<6;i++){const a=-.95+i*.38;g.at(mM(mRy(a),mT(0,-.3,.079)),()=>g.bx(0,0,0,.032,.165,.004,HM('#a87a35','brass')));}M_mshade=mesh(g);
  M_mboat=modelMesh('boat_a',{pal:{hull:H('#5a4a3a')}});M_mboat2=modelMesh('boat_b',{pal:{hull:H('#4f5a56')}});}
function menuCam(){const t=MENU.t,as=innerWidth/innerHeight,tall=as<1,k=eas(min(1,t/5)),mx=FIN.mx*(tall?0:1),my=FIN.my*(tall?0:1);
  CAM.ge=[28.6+sin(t*.11)*.22+mx*.16,2.15+sin(t*.17)*.07-my*.06+(1-k)*.9,61.4+(1-k)*1.6];
  CAM.gt=tall?[48.6+mx,7.4+sin(t*.13)*.08,36]:[44.2+clamp(as-1.78,-.6,.5)*2.5+mx*.5,6.7+sin(t*.13)*.08-my*.25,38.5];CAM.fov=tall?1.18:.98;CAM.rate=3;}
function menuTick(dt){if(!MENU.on)return;MENU.t+=dt;const t=MENU.t;MENU.beam=(MENU.beam+dt*.62)%(2*PI);R.wave=.16;P.vis=false;
  // how squarely a beam looks at the camera (there are two, opposite each other)
  const a=atan2(CAM.eye[0]-LHX,CAM.eye[2]-LHZ),d=cos(MENU.beam-a);MENU.face=Math.pow(abs(d),26);
  $('title').style.setProperty('--glow',MENU.face.toFixed(3));
  if(Math.random()<dt*2.6){const x=rr(8,60);PT.add(4,x-14,rr(.3,1.6),rr(40,58),rr(.7,1.4),.02,rr(.1,.4),rr(5,10),rr(6,9),[.3,.4,.42,.075],-.004);}   // low rags of mist crossing the quay
  if(Math.random()<dt*3)PT.add(1,POLE[0]+rr(-.12,.12),-.5,POLE[1]+rr(-.12,.12),rr(-.3,.3),rr(.4,.9),rr(-.3,.3),.05,.3,[.6,.7,.72,.35],5);
  menuFlock(dt);}
function menuDraw(){if(!MENU.on)return;menuMeshes();const t=MENU.t,b=MENU.beam;
  draw(M_mpole,mM(mT(POLE[0],0,POLE[1]),mRy(PARM)),.02);
  // gusts push the lantern off the plumb line, it swings back past it and turns a little on its hook
  const gust=.5+.5*sin(t*.37+sin(t*.21)*2),sw=(sin(t*1.9)*.13+sin(t*1.31+1)*.06)*(.35+gust)+gust*.07,sx=sin(t*1.63+.6)*.07*(.4+gust),p=[POLE[0]-cos(PARM)*1.02,2.93,POLE[1]+sin(PARM)*1.02],K_=1.75;
  const M=mM(mT(p[0],p[1],p[2]),mRy(PARM),mRz(sw),mRx(sx),mRy(sin(t*.7)*.35),mS(K_,K_,K_)),sp=t*1.7;
  draw(a5m('a5_lantern'),M,.01);draw(M_mshade,mM(M,mRy(sp)),0);
  const fl=1+sin(t*11)*.05+sin(t*27)*.03,c=mP(M,[-sin(sp)*.12,-.22,-cos(sp)*.12]);light(c[0],c[1],c[2],8.5*fl,[1,.62,.27]);
  // boats on their moorings
  for(const[m,x,z,r,q]of[[M_mboat,25.2,54.8,1.05,0],[M_mboat2,40.2,51.6,.5,2]])draw(m,mM(mT(x+sin(t*.4+q)*.12,waveH(x,z)+.36,z),mRy(r+sin(t*.3+q)*.06),mRx(sin(t*.9+q)*.045),mRz(sin(t*1.2+q)*.07)),.02);
  // the lighthouse: the drum turns inside the glass, the two beams go round with it
  draw(M_mdrum,mM(mT(LHX,LHY,LHZ),mRy(b)),.01);
  for(const s of[0,PI]){const d=[sin(b+s),-.055,cos(b+s)],o=[LHX+d[0]*1.9,LHY,LHZ+d[2]*1.9],e=vAdd(o,vSc(d,95)),f=sstep(-1,.9,(d[0]*(CAM.eye[0]-LHX)+d[2]*(CAM.eye[2]-LHZ))/hypot(CAM.eye[0]-LHX,CAM.eye[2]-LHZ));
    PT.ribs.push({a:o,b:e,wa:.7,wb:9.5,c:[1,.86,.56],k:.3+f*.2});PT.ribs.push({a:o,b:vAdd(o,vSc(d,40)),wa:.35,wb:2.2,c:[1,.93,.74],k:.3+f*.15});
    const g=vAdd(o,vSc(d,21));light(g[0],2.6,g[2],15,[.62,.54,.36]);R.lights[R.lights.length-1].ns=1;}
  const gl_=R.lights;light(LHX+sin(b)*2.6,LHY+.3,LHZ+cos(b)*2.6,9,[.9,.74,.42]);gl_[gl_.length-1].ns=1;}
function menuAtmo(M){R.fog=[.062,.112,.13];R.amb=[.27,.35,.385];R.sunC=[.36,.46,.55];R.sky={top:[.018,.036,.054],moon:[-.62,.42,-.35],m:.9,cl:1.1};R.fogH=.13;R.fogD=1/60;R.fogMin=0;M.den=.5;M.top=3.4;M.col=[.27,.38,.395];M.maxD=95;R.grade=[1.04,.15,.4,1.32];}

// ---------------------------------------------------------------- ravens. Eight wing positions are painted once; far birds circle the tower, the flock is hundreds of the same
const FLK={cv:null,c:null,spr:null,far:[],b:[],ph:0,u:0,run:0};
function ravenSprites(){if(FLK.spr)return;FLK.spr=[];for(let i=0;i<8;i++){const c=document.createElement('canvas');c.width=c.height=200;const g=c.getContext('2d'),f=sin(i/8*2*PI),q=cos(i/8*2*PI);g.translate(100,100);g.fillStyle='#030506';g.strokeStyle='#030506';g.lineJoin='round';g.lineWidth=2;
  for(const s of[-1,1]){const tx=s*(82-abs(f)*16),ty=-f*52-6,ex=s*42,ey=-f*34-13-q*5;g.beginPath();g.moveTo(s*4,-7);g.quadraticCurveTo(s*22,ey*.5-11,ex,ey);g.quadraticCurveTo((ex+tx)/2,(ey+ty)/2-7,tx,ty);   // shoulder, wrist, tip; then the separate feathers back to the body
    for(let k=0;k<5;k++){const u=(k+1)/5,x=lerp(tx,s*8,u),y=lerp(ty,12,u)+16*sin(u*PI)+(1-u)*7;g.lineTo(x+s*5,y-7);g.lineTo(x-s*1,y+5);}g.closePath();g.fill();g.stroke();}
  g.beginPath();g.ellipse(0,2,7.5,20,0,0,7);g.fill();g.beginPath();g.arc(0,-19,6.6,0,7);g.fill();g.beginPath();g.moveTo(-4,-23);g.lineTo(0,-36);g.lineTo(4,-23);g.fill();   // body, head, the heavy beak
  g.beginPath();g.moveTo(-5,16);g.lineTo(-12,41);g.lineTo(-5,38);g.lineTo(0,44);g.lineTo(5,38);g.lineTo(12,41);g.lineTo(5,16);g.fill();FLK.spr.push(c);}}
function flkSize(){const c=FLK.cv||(FLK.cv=$('flock'),FLK.c=FLK.cv.getContext('2d'),FLK.cv),k=min(1.5,devicePixelRatio||1),w=Math.round(innerWidth*k),h=Math.round(innerHeight*k);if(c.width!==w||c.height!==h){c.width=w;c.height=h;}return FLK.c;}
function raven(g,x,y,s,a,ph){const i=((floor(ph*8)%8)+8)%8;g.save();g.translate(x,y);g.rotate(a);g.drawImage(FLK.spr[i],-s/2,-s/2,s,s);g.restore();}
function menuFlock(dt){if(FLK.run)return;ravenSprites();const g=flkSize(),W_=FLK.cv.width,H_=FLK.cv.height,t=MENU.t;g.clearRect(0,0,W_,H_);if(!R.vp)return;
  // the glare when a beam passes over the eye
  const q=proj(LHX,LHY,LHZ);if(q.w>0){const x=q.x*W_,y=q.y*H_,r=H_*(.05+MENU.face*.5),l=g.createRadialGradient(x,y,0,x,y,r),k=.32+MENU.face*.55;l.addColorStop(0,'rgba(255,236,190,'+k+')');l.addColorStop(.12,'rgba(255,214,140,'+k*.42+')');l.addColorStop(.45,'rgba(240,190,120,'+k*.1+')');l.addColorStop(1,'rgba(240,190,120,0)');g.globalCompositeOperation='lighter';g.fillStyle=l;g.fillRect(x-r,y-r,r*2,r*2);g.globalCompositeOperation='source-over';}
  if(!FLK.far.length)for(let i=0;i<9;i++)FLK.far.push({r:rr(4,13),h:rr(15.5,23),w:rr(.16,.34)*(i%4?1:-1),p:rr(0,6.28),f:rr(1.4,2.3),y:rr(0,6)});
  const at=(b,t)=>{const a=b.p+t*b.w;return proj(LHX+sin(a)*b.r*1.5,b.h+sin(t*.4+b.y)*.9,LHZ+cos(a)*b.r);};
  g.globalAlpha=.88;for(const b of FLK.far){const a=at(b,t),n=at(b,t+.12);if(a.w<1)continue;const glide=sin(t*.5+b.y)>.35;raven(g,a.x*W_,a.y*H_,H_*1.15/a.w,atan2((n.x-a.x)*W_,-(n.y-a.y)*H_)*.55,glide?.02:t*b.f+b.p);}g.globalAlpha=1;}
// the flock: rises from the lower right corner, closes the picture, `mid` runs in the dark, then the tail of the flock leaves to the upper left and opens the new scene
function flockSound(d){if(!AU.ctx)return;for(let i=0;i<26;i++)noise(.09+Math.random()*.06,{f:rr(240,620),to:140,type:'bandpass',q:.8,vol:.05+.11*Math.random(),delay:Math.random()*d,att:.03});noise(d+.5,{f:260,to:900,type:'bandpass',q:.5,vol:.16,att:d*.6});
  for(let i=0;i<4;i++){const t=.05+i*.23+Math.random()*.1,f=rr(560,760);for(let k=0;k<2;k++){tone(f,.17,{type:'sawtooth',to:f*.66,vol:.045,delay:t+k*.21,lp:1700,att:.02});noise(.15,{f:1300,type:'bandpass',q:3,vol:.05,delay:t+k*.21});}}}
function flkPaint(p,out,now){const g=flkSize(),W_=FLK.cv.width,H_=FLK.cv.height,L=hypot(W_,H_),ux=-W_/L,uy=-H_/L,nx=-uy,ny=ux,hw=L*.56,front=lerp(-.42,1.36,p)*L;g.clearRect(0,0,W_,H_);g.fillStyle='#030506';
  // solid dark behind the birds, with a torn edge; `front` runs along the diagonal from the lower right corner
  const pt=(u,v)=>[W_+ux*u+nx*v,H_+uy*u+ny*v],far=out?L*2:-L;g.beginPath();g.moveTo(...pt(far,-hw*1.4));for(let i=0;i<=26;i++){const v=lerp(-hw*1.4,hw*1.4,i/26),e=(sin(i*2.1+now*3)*.5+sin(i*.83-now*2)*.5)*.04+(i%2?.018:-.018);g.lineTo(...pt(front+(out?.17:-.17)*L+e*L,v));}g.lineTo(...pt(far,hw*1.4));g.closePath();g.fill();
  const base=atan2(ux,-uy);for(const b of FLK.b){const u=front+b.u*L+sin(now*b.w+b.q)*.012*L,[x,y]=pt(u,b.v*hw+sin(now*1.7*b.w+b.q)*.02*L);const s=b.s*L;if(x<-s||y<-s||x>W_+s||y>H_+s)continue;raven(g,x,y,s,base+b.a+sin(now*2*b.w+b.q)*.14,now*b.f+b.q);}}
const twoFrames=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
async function flock(mid){const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;FLK.run=1;ravenSprites();const c=(flkSize(),FLK.cv);c.style.zIndex=95;c.style.display='block';
  if(!FLK.b.length)for(let i=0;i<430;i++){const e=i<46,m=i>339;   // scouts ahead, the body of the flock, a dense row over the edge of the dark
    FLK.b.push({u:e?rr(.02,.34):m?rr(-.2,-.08):rr(-.25,.08),v:m?lerp(-1.15,1.15,(i-339.5)/90):rr(-1.15,1.15),s:e?rr(.035,.085):m?rr(.17,.24):rr(.09,.21),a:rr(-.42,.42),f:rr(2.2,3.6),w:rr(.8,1.6),q:rr(0,6.28)});}
  const go=(ms,out)=>new Promise(r=>{let t0=0;const st=n=>{if(!t0)t0=n;const k=min(1,(n-t0)/ms);if(calm){const g=flkSize();g.clearRect(0,0,c.width,c.height);g.globalAlpha=out?1-k:k;g.fillStyle='#030506';g.fillRect(0,0,c.width,c.height);g.globalAlpha=1;}else{for(const b of FLK.b)b.m=0;flkPaint(k,out,n/1000);}if(k<1)requestAnimationFrame(st);else r();};requestAnimationFrame(st);});
  flockSound(1.3);await go(calm?500:1500,false);const g=FLK.c;g.fillStyle='#030506';g.fillRect(0,0,c.width,c.height);await twoFrames();
  try{await mid();}finally{await twoFrames();flockSound(1);for(const b of FLK.b)b.u=-b.u;await go(calm?600:1650,true);for(const b of FLK.b)b.u=-b.u;g.clearRect(0,0,c.width,c.height);c.style.display='none';FLK.run=0;}}

// ---------------------------------------------------------------- the list
const mItems=()=>[...document.querySelectorAll('#mBox button:not([disabled])')].filter(b=>b.offsetParent);
function menuPage(p){for(const e of document.querySelectorAll('#mBox>div'))e.hidden=e.dataset.p!==p;MENU.page=p;MENU.armed=0;$('mNew').firstChild.textContent='Новая игра';
  const L=mItems();if(L[0]&&matchMedia('(hover:hover)').matches)L[0].focus({preventScroll:true});}
function menuFill(){const v=savRead(),on=v&&v.st;$('mCont').hidden=!on;$('mChap').hidden=!(v&&v.max);
  if(on){let a=ACTS5[0];for(const q of ACTS5)if(stIdx(v.st)>=stIdx(q[0]))a=q;$('mCont').lastChild.textContent=a[1]+' · '+(DEV_ST.flatMap(g=>g[1]).find(q=>q[0]===v.st)||[0,a[2]])[1];}
  const box=$('mActs');box.innerHTML='';for(const[st,n,t]of ACTS5){const open=v&&v.max&&stIdx(v.max)>=stIdx(st),b=el('button',{disabled:!open},n,el('small',{textContent:open?t:'ещё не пройден путь сюда'}));b.onclick=()=>menuGo(st);box.append(b);}}
// st — a stage to load, empty — the story from the very beginning
async function menuGo(st,cont){if(MENU.busy)return;MENU.busy=true;auInit();$('title').classList.add('gone');
  await flock(async()=>{$('title').style.display='none';MENU.on=false;MENU.st=st||null;R.wave=0;CAM.fov=.72;CAM.rate=5;PT.clear();const v=MENU.sav;
    if(!st){S.t0=S.t;intro();return;}
    S.fast=true;await intro();S.fast=false;if(cont&&v){Object.assign(S.eggs,v.eggs);S.notes=v.notes.slice();S.deaths=v.deaths;S.hallN=v.hallN;}
    storySkip(st);const old=S.obj;if(stIdx(st)>stIdx('upstairs')&&/второй этаж дома доктора/.test(old))setObj(cont&&v&&v.st===st?v.obj:'');   // a scene that sets its goal later must not show the old one
    if(A5.on&&cont&&v&&v.cut!=null)A5.cut=v.cut;S.t0=S.t-(cont&&v?v.sec:0);await new Promise(r=>setTimeout(r,350));});}
function menuBoot(){setsInit();$('sMenu').onclick=()=>{MENU.tk=0;savTick(1);location.reload();};if(MENU.off)return;
  MENU.on=true;menuFill();S.camFn=menuCam;S.focus=()=>[40,0,46];menuCam();camSnap();$('fade').style.transitionDuration='2600ms';requestAnimationFrame(()=>requestAnimationFrame(()=>{$('fade').style.opacity=0;$('title').classList.add('in');}));$('flock').style.display='block';menuPage('main');
  $('mCont').onclick=()=>menuGo(MENU.sav.st,true);
  $('mNew').onclick=()=>{if(MENU.sav&&MENU.sav.st&&!MENU.armed){MENU.armed=1;$('mNew').firstChild.textContent='Начать заново?';SFX.click();return;}menuGo();};
  $('mSet').onclick=()=>{auInit();SFX.click();$('settings').style.display='flex';};
  for(const b of document.querySelectorAll('#mBox [data-go]'))b.onclick=()=>{auInit();SFX.page();menuPage(b.dataset.go);};
  // the first touch of the page wakes the sound of the sea; hovering moves the same light as the arrow keys
  addEventListener('pointerdown',()=>auInit(),{once:true});$('mBox').addEventListener('pointermove',e=>{const b=e.target.closest('button');if(b&&!b.disabled&&e.pointerType==='mouse'&&document.activeElement!==b){b.focus({preventScroll:true});}});
  addEventListener('keydown',e=>{if(!MENU.on||MENU.busy||$('settings').style.display==='flex')return;const L=mItems(),i=L.indexOf(document.activeElement),d=e.code==='ArrowDown'||e.code==='KeyS'?1:e.code==='ArrowUp'||e.code==='KeyW'?-1:0;
    if(d&&L.length){e.preventDefault();L[i<0?0:(i+d+L.length)%L.length].focus();}else if(e.code==='Space'&&i>=0&&!e.repeat){e.preventDefault();L[i].click();}else if(e.code==='Escape'&&MENU.page!=='main'){SFX.page();menuPage('main');}});}
