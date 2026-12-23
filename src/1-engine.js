'use strict';
// ================= ENGINE: math, geometry, models, WebGL pipeline, particles, audio =================
const $=id=>document.getElementById(id);
const {sin,cos,abs,min,max,PI,hypot,atan2,floor,sqrt,exp,acos,pow}=Math;
const clamp=(v,a,b)=>v<a?a:v>b?b:v, lerp=(a,b,t)=>a+(b-a)*t, sstep=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
let seed=11;function rnd(){seed=(seed*16807)%2147483647;return(seed-1)/2147483646;}
const rr=(a,b)=>a+rnd()*(b-a);
// --- matrices (column-major)
const mT=(x,y,z)=>[1,0,0,0,0,1,0,0,0,0,1,0,x,y,z,1];
const mS=(x,y,z)=>[x,0,0,0,0,y,0,0,0,0,z,0,0,0,0,1];
const mRy=a=>{const c=cos(a),s=sin(a);return[c,0,-s,0,0,1,0,0,s,0,c,0,0,0,0,1];};
const mRx=a=>{const c=cos(a),s=sin(a);return[1,0,0,0,0,c,s,0,0,-s,c,0,0,0,0,1];};
const mRz=a=>{const c=cos(a),s=sin(a);return[c,s,0,0,-s,c,0,0,0,0,1,0,0,0,0,1];};




function mMul(a,b){const o=new Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o;}
const mM=(...m)=>m.reduce(mMul);
const mP=(m,p)=>[m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12],m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]];
const mD=(m,p)=>[m[0]*p[0]+m[4]*p[1]+m[8]*p[2],m[1]*p[0]+m[5]*p[1]+m[9]*p[2],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]];
function mPersp(fov,asp,n,f){const t=1/Math.tan(fov/2);return[t/asp,0,0,0,0,t,0,0,0,0,(f+n)/(n-f),-1,0,0,2*f*n/(n-f),0];}
function vNorm(v){const l=hypot(v[0],v[1],v[2])||1;return[v[0]/l,v[1]/l,v[2]/l];}
function vCross(a,b){return[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];}
const vSub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],vAdd=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],vSc=(a,s)=>[a[0]*s,a[1]*s,a[2]*s],vDot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],vLen=a=>hypot(a[0],a[1],a[2]),vLerp=(a,b,t)=>[lerp(a[0],b[0],t),lerp(a[1],b[1],t),lerp(a[2],b[2],t)];
function mLook(e,t,u){const f=vNorm([t[0]-e[0],t[1]-e[1],t[2]-e[2]]),s=vNorm(vCross(f,u)),v=vCross(s,f);
  return[s[0],v[0],-f[0],0,s[1],v[1],-f[1],0,s[2],v[2],-f[2],0,-(s[0]*e[0]+s[1]*e[1]+s[2]*e[2]),-(v[0]*e[0]+v[1]*e[1]+v[2]*e[2]),f[0]*e[0]+f[1]*e[1]+f[2]*e[2],1];}
// matrix that maps +Y to direction d
function mAlignY(d){d=vNorm(d);let a=abs(d[1])>.95?[1,0,0]:[0,1,0];const x=vNorm(vCross(a,d)),z=vCross(x,d);return[x[0],x[1],x[2],0,d[0],d[1],d[2],0,z[0],z[1],z[2],0,0,0,0,1];}
// basis from a "down" axis (local -Y) and a hint for local +Z
function mBasis(o,down,fwd){const y=vNorm(vSc(down,-1));let z=vSub(fwd,vSc(y,vDot(fwd,y)));z=vLen(z)<1e-4?vNorm(vCross([1,0,0],y)):vNorm(z);const x=vCross(y,z);return[x[0],x[1],x[2],0,y[0],y[1],y[2],0,z[0],z[1],z[2],0,o[0],o[1],o[2],1];}
function mInv(m){const a=m,o=new Array(16);const b00=a[0]*a[5]-a[1]*a[4],b01=a[0]*a[6]-a[2]*a[4],b02=a[0]*a[7]-a[3]*a[4],b03=a[1]*a[6]-a[2]*a[5],b04=a[1]*a[7]-a[3]*a[5],b05=a[2]*a[7]-a[3]*a[6],
  b06=a[8]*a[13]-a[9]*a[12],b07=a[8]*a[14]-a[10]*a[12],b08=a[8]*a[15]-a[11]*a[12],b09=a[9]*a[14]-a[10]*a[13],b10=a[9]*a[15]-a[11]*a[13],b11=a[10]*a[15]-a[11]*a[14];
  const d=1/(b00*b11-b01*b10+b02*b09+b03*b08-b04*b07+b05*b06);
  o[0]=(a[5]*b11-a[6]*b10+a[7]*b09)*d;o[1]=(a[2]*b10-a[1]*b11-a[3]*b09)*d;o[2]=(a[13]*b05-a[14]*b04+a[15]*b03)*d;o[3]=(a[10]*b04-a[9]*b05-a[11]*b03)*d;
  o[4]=(a[6]*b08-a[4]*b11-a[7]*b07)*d;o[5]=(a[0]*b11-a[2]*b08+a[3]*b07)*d;o[6]=(a[14]*b02-a[12]*b05-a[15]*b01)*d;o[7]=(a[8]*b05-a[10]*b02+a[11]*b01)*d;
  o[8]=(a[4]*b10-a[5]*b08+a[7]*b06)*d;o[9]=(a[1]*b08-a[0]*b10-a[3]*b06)*d;o[10]=(a[12]*b04-a[13]*b02+a[15]*b00)*d;o[11]=(a[9]*b02-a[8]*b04-a[11]*b00)*d;
  o[12]=(a[5]*b07-a[4]*b09-a[6]*b06)*d;o[13]=(a[0]*b09-a[1]*b07+a[2]*b06)*d;o[14]=(a[13]*b01-a[12]*b03-a[14]*b00)*d;o[15]=(a[8]*b03-a[9]*b01+a[10]*b00)*d;return o;}
function H(hex,e=0){const n=parseInt(hex.slice(1),16);return[(n>>16&255)/255,(n>>8&255)/255,(n&255)/255,e];}
// 2-bone IK: shoulder s, target t, bone lengths, pole hint -> elbow position
function ik2(s,t,l1,l2,pole){let d=vSub(t,s),L=vLen(d);const Lc=clamp(L,abs(l1-l2)+.01,l1+l2-.01);const u=vSc(d,1/(L||1));
  const a=acos(clamp((l1*l1+Lc*Lc-l2*l2)/(2*l1*Lc),-1,1));let p=vSub(pole,s);p=vSub(p,vSc(u,vDot(p,u)));p=vNorm(p);
  return{e:vAdd(s,vAdd(vSc(u,l1*cos(a)),vSc(p,l1*sin(a)))),t:vAdd(s,vSc(u,Lc))};}

// ---- materials: every triangle carries a material id. A row of MATS = [layer, tiles per metre, relief, tone], [roughness, gloss, metal, weathering],
// [second tone r, g, b, amount (peeled paint, rust, moss, mortar…)], [per-piece variation, light wrap, 0, 0]
const LY={plain:0,wood:1,peel:2,stone:3,plaster:4,metal:5,rust:6,weave:7,leather:8,skin:9,strand:10,bark:11,slate:12,brick:13,gravel:14,scale:15,ripple:16,soil:17,cobble:18},NLY=19;
const MTL={plain:0,wood:1,paint:2,stone:3,plaster:4,iron:5,brass:6,rust:7,cloth:8,leather:9,skin:10,hair:11,glass:12,paper:13,bark:14,leaf:15,slate:16,brick:17,rope:18,bone:19,flesh:20,tile:21,floor:22,eye:23,moss:24,felt:25,scaly:26,enamel:27};
const MATS=[
 /*plain  */[LY.plain,.6,.25,.16,  .6,.22,0,.3,  .2,.2,.17,.12,  .02,.0],
 /*wood   */[LY.wood,.95,.42,.34,    .62,.24,0,.5,  .13,.1,.075,.2, .17,.0],
 /*paint  */[LY.peel,.55,.5,.24,     .55,.28,0,.7, .3,.265,.22,.55, .09,.0],
 /*stone  */[LY.stone,.5,.9,.5,  .76,.2,0,.6,  .2,.27,.18,.4,   .13,.0],
 /*plaster*/[LY.plaster,.32,.5,.2, .88,.1,0,.5,  .2,.175,.13,.34, .01,.0],
 /*iron   */[LY.metal,1.1,.45,.4,  .4,.75,.6,.4, .27,.15,.085,.5, .06,.0],
 /*brass  */[LY.metal,1.6,.2,.3,   .26,1.15,1.,.2,.2,.22,.12,.25, .03,.0],
 /*rust   */[LY.rust,.9,1.05,.6,   .74,.25,.3,.4, .36,.18,.08,.5, .08,.0],
 /*cloth  */[LY.weave,7.,.22,.16,   .93,.05,0,.15, .16,.14,.12,.12,.0,.25],
 /*leather*/[LY.leather,9.,.18,.2,.48,.4,0,.2,  .3,.22,.15,.25,  .03,.05],
 /*skin   */[LY.skin,7.,.07,.06,   .58,.2,0,0,   .72,.4,.33,.13,  .0,.4],
 /*hair   */[LY.strand,3.5,.6,.45, .6,.2,0,0,  .1,.08,.06,.2,   .05,.2],
 /*glass  */[LY.plain,.7,.06,.2,   .1,1.5,0,.5,  .3,.31,.28,.22,  .04,.0],
 /*paper  */[LY.plain,2.2,.12,.12, .92,.04,0,.1, .45,.36,.2,.22,  .04,.3],
 /*bark   */[LY.bark,.75,1.3,.4,   .92,.08,0,.6, .19,.23,.15,.22, .05,.0],
 /*leaf   */[LY.strand,1.6,.4,.4,  .62,.2,0,.2,  .3,.27,.13,.3,   .1,.5],
 /*slate  */[LY.slate,.8,.9,.4,    .5,.42,0,.6,  .3,.33,.24,.32,  .15,.0],
 /*brick  */[LY.brick,1.,1.1,.35,  .86,.12,0,.6, .36,.345,.32,.8, .03,.0],
 /*rope   */[LY.strand,5.,.9,.5,   .92,.05,0,.3, .2,.17,.12,.25,  .04,.1],
 /*bone   */[LY.plain,2.5,.15,.22, .36,.5,0,.1,  .5,.4,.24,.25,   .03,.25],
 /*flesh  */[LY.scale,1.7,.75,.4,  .27,.95,0,0,  .1,.17,.15,.4,   .0,.25],
 /*tile   */[LY.stone,.6,.45,.35,  .4,.45,0,.5,  .13,.14,.12,.3,  .09,.0],
 /*floor  */[LY.wood,.9,.36,.34,  .42,.5,0,.4, .12,.09,.065,.2, .17,.0],
 /*eye    */[LY.plain,1.,0,0,      .1,1.4,0,0,   0,0,0,0,         .0,.3],
 /*moss   */[LY.soil,1.7,1.,.5,   .96,.03,0,.2, .2,.19,.1,.35,   .0,.35],
 /*felt   */[LY.plaster,2.4,.3,.22,  .95,.04,0,.12, .2,.17,.13,.16,  .0,.3],
 /*scaly  */[LY.scale,3.6,.55,.42,  .36,.5,0,.1,  .07,.11,.09,.35,  .0,.25],
 /*enamel */[LY.plain,.35,.05,.1,    .24,.85,0,.4,  .24,.22,.19,.18,  .05,.0]];
const MTAB=new Float32Array(MATS.length*16);MATS.forEach((m,i)=>{MTAB.set(m.slice(0,4),i*16);MTAB.set(m.slice(4,8),i*16+4);MTAB.set(m.slice(8,12),i*16+8);MTAB.set(m.slice(12),i*16+12);});
// material of a named palette entry of a Blender model; order matters: the first match wins
const MATRX=[[/^moss/,'moss'],[/^enamel/,'enamel'],[/^(glass_|glint|water_d)/,'glass'],[/^(jade|china)/,'bone'],[/^clay/,'plaster'],[/^(hat|hat2|cap_|labcoat|robe)\d*$/,'felt'],[/^engrave/,'plain'],[/^(pine|shroom|heath)/,'leaf'],[/^fd_(iris|pupil|eyewhite|glint|glow)|^eye|eyeball|^pupil/,'eye'],[/^fd_(brow|lash|stub|b[dlms]$|w[dlms]$|h[dlms]$)|^hair|^beard|^mustache/,'hair'],[/^fd_(frames|gold)/,'brass'],[/^fd_teeth|^teeth|^bone|^wax|^horn|^claw|^nail|^spike|^core$/,'bone'],[/^fd_|^skin|^face|^ear|^mound_skin/,'skin'],
 [/^(window|win|glass|unlit|lit|gl|glow|lamp|headlight|taillight|ice)$/,'glass'],[/^(iron|steel|silver|ink_m|mesh|metal|chain|anchor|dark_m|pipe|tool|mast_i|car|tire_i|frame_m|needle\d?|plate_m|lead)\d*$/,'iron'],[/^(brass|bronze|gold|badge|button|bell|buckle|chrome|knob|necklace|toggle|verdigris|engrave)/,'brass'],[/^rust/,'rust'],
 [/^(rope|net|reed|wrap|cattail)/,'rope'],[/^(brick|chim)/,'brick'],[/^(slate|roof|shingle)/,'slate'],[/^(bark|trunk|stalk|stem)/,'bark'],[/^(leaf|grass|fern|needle|pine|moss|veg|kelp|weed|petal|berry|center|cap)/,'leaf'],
 [/^(stone|rock|clay|cobble|c_|relief|jade|rune|glyph|sigil|coral|barn|mortar|coal|mound)/,'stone'],[/^(tile|floor_t)/,'tile'],[/^(plaster|white)/,'plaster'],[/^(paper|page|letter|note|name|tag|label|sign_p|stencil)/,'paper'],
 [/^(boot|shoe|sole|leather|belt|strap|glove|holster|cover|suspenders|tire|patch)/,'leather'],
 [/^(cloth|coat|vest|shirt|robe|skirt|shawl|apron|scarf|trousers|pants|stock|hat|cap_|hood|mantle|collar|cuff|whitecollar|labcoat|labseam|tie|bow|pockets|stripes|fabric|blanket|pillow|mattress|sail|flag|rug|rag|tarp|awn|curtain|kerchief|ribbon|body|trim_c|inner|ins|sash|lining|buttons)/,'cloth'],
 [/^(wood|woodd|board|plank|post|rail|crate|barrel|beam|mast|oar|shaft|club|stave|frame|door|cork|tray|picket)/,'wood'],[/^(wall|shutter|trim|hull|window|sash|picket|sign|box|panel)/,'paint'],[/^(slime|mem|fin|gill|sucker|tent|belly|vein|scale|fish|thing|tripo)/,'flesh']];
const matNamed=(n,mdl)=>{if(/^(house|chapel|lighthouse|a5_ruin|a5_facade)/.test(mdl)&&/^wall/.test(n)&&/chapel|lighthouse/.test(mdl))return MTL.stone;if(/^(deep[34]|imp|cth)/.test(mdl)&&!/eye|pupil|glint|teeth|claw|bone|cloth|coat|shirt|trousers|skirt|robe|rag|rope|belt|brass/.test(n))return/^scalehide/.test(n)?MTL.scaly:MTL.flesh;for(const[r,m]of MATRX)if(r.test(n))return MTL[m];return MTL.plain;};
// colours made in JS without a material: warm browns are wood, dull greys are stone, near-black and saturated ones stay plain
function matGuess(c){if(c[4]!=null)return c[4];if(c[3]>.25)return 0;const mx=max(c[0],c[1],c[2]),mn=min(c[0],c[1],c[2]);if(mx<.1)return 0;const s=(mx-mn)/mx;return c[0]>c[1]&&c[1]>c[2]&&s>.24&&s<.62&&mx<.62?MTL.wood:s<.17&&mx<.62?MTL.stone:0;}
const HM=(hex,m,e=0)=>{const c=H(hex,e);c[4]=MTL[m];return c;};   // a colour with a material: HM('#6b4f36','wood')

// --- geometry builder. Packed vertex, 7 words = 28 bytes: pos3 float | nrm3 + material (int8) | rgba (uint8) | outline dir3 (int8) | grain dir3 + piece seed (int8)
const VST=7;let sd2=5;const rnd2=()=>{sd2=(sd2*16807)%2147483647;return(sd2-1)/2147483646;};   // a second stream: detail never shifts the layout made with rnd()
const rndSkip=n=>{for(let i=0;i<n;i++)rnd();};
class Geo{
  constructor(j=.08){this.alloc(1<<11);this.n=0;this.parts=[];this.m=null;this.j=j;this.tg=[0,1,0];this.sd=0;}
  alloc(L){const o=this.b;this.buf=new ArrayBuffer(L*4);this.v=new Float32Array(this.buf);this.b=new Int8Array(this.buf);this.u=new Uint8Array(this.buf);if(o)this.b.set(o.length>L*4?o.subarray(0,L*4):o);}
  free(){this.buf=this.v=this.b=this.u=this.parts=null;}
  X(p){return this.m?mP(this.m,p):p;}
  grow(k){if(this.n+k>this.v.length){let L=this.v.length*2;while(L<this.n+k)L*=2;this.alloc(L);}}
  piece(d){this.tg=vNorm(this.m?mD(this.m,d):d);this.sd=rnd2();}   // a new physical part: its own grain direction and tone
  vert(p,n,c,o){this.grow(VST);const v=this.v,B=this.b,U=this.u,i=this.n,k=i*4,t=this.tg;v[i]=p[0];v[i+1]=p[1];v[i+2]=p[2];
    B[k+12]=n[0]*127;B[k+13]=n[1]*127;B[k+14]=n[2]*127;B[k+15]=c[4]==null?matGuess(c):c[4];
    U[k+16]=clamp(c[0],0,1)*255+.5;U[k+17]=clamp(c[1],0,1)*255+.5;U[k+18]=clamp(c[2],0,1)*255+.5;U[k+19]=clamp(c[3]||0,0,1)*255+.5;
    const l=hypot(o[0],o[1],o[2])||1;B[k+20]=o[0]/l*127;B[k+21]=o[1]/l*127;B[k+22]=o[2]/l*127;
    B[k+24]=t[0]*127;B[k+25]=t[1]*127;B[k+26]=t[2]*127;B[k+27]=this.sd*127;this.n=i+VST;}
  tri(a,b,c,col,ctr,k){
    let n=vCross([b[0]-a[0],b[1]-a[1],b[2]-a[2]],[c[0]-a[0],c[1]-a[1],c[2]-a[2]]);const l=hypot(n[0],n[1],n[2]);if(l<1e-9)return;n=[n[0]/l,n[1]/l,n[2]/l];
    if(ctr){const d=[(a[0]+b[0]+c[0])/3-ctr[0],(a[1]+b[1]+c[1])/3-ctr[1],(a[2]+b[2]+c[2])/3-ctr[2]];if(n[0]*d[0]+n[1]*d[1]+n[2]*d[2]<0){const t=b;b=c;c=t;n=[-n[0],-n[1],-n[2]];}}
    if(k==null)k=1+(rnd()-.5)*2*this.j;const cc=[col[0]*k,col[1]*k,col[2]*k,col[3]||0,matGuess(col)];
    for(const p of[a,b,c])this.vert(p,n,cc,ctr?vNorm([p[0]-ctr[0],p[1]-ctr[1],p[2]-ctr[2]]):n);
  }
  quad(a,b,c,d,col,ctr,k){if(k==null)k=1+(rnd()-.5)*2*this.j;this.tri(a,b,c,col,ctr,k);this.tri(a,c,d,col,ctr,k);}
  // a box with softened edges: a narrow bevel catches the light, so nothing reads as a bare cube. Thin sheets stay plain
  box(x,y,z,sx,sy,sz,col){const hx=sx/2,hy=sy/2,hz=sz/2,ax=abs(sx),ay=abs(sy),az=abs(sz),mn=min(ax,ay,az),mxs=max(ax,ay,az),c=this.X([x,y,z]);this.piece(ax>=ay&&ax>=az?[1,0,0]:ay>=az?[0,1,0]:[0,0,1]);
    const K=[];for(let i=0;i<6;i++)K.push(1+(rnd()-.5)*2*this.j*.5);
    if(mn<.024||mxs<.07||this.plainBox){const p=[];for(let i=0;i<8;i++)p.push(this.X([x+(i&1?hx:-hx),y+(i&2?hy:-hy),z+(i&4?hz:-hz)]));
      [[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]].forEach((f,i)=>this.quad(p[f[0]],p[f[1]],p[f[2]],p[f[3]],col,c,K[i]));return;}
    const e=min(.022,mn*.17),H3=[hx,hy,hz],P=(s,a)=>{const q=[0,0,0];for(let i=0;i<3;i++)q[i]=s[i]*(abs(H3[i])-(i===a?0:e));return this.X([x+q[0],y+q[1],z+q[2]]);},S=(a,sa,b,sb,d,sd)=>{const s=[0,0,0];s[a]=sa;s[b]=sb;s[d]=sd;return s;};
    for(let a=0,f=0;a<3;a++){const b=(a+1)%3,d=(a+2)%3;for(const s of[-1,1]){this.quad(P(S(a,s,b,-1,d,-1),a),P(S(a,s,b,1,d,-1),a),P(S(a,s,b,1,d,1),a),P(S(a,s,b,-1,d,1),a),col,c,K[f++]);}
      for(const sb of[-1,1])for(const sd of[-1,1])this.quad(P(S(a,-1,b,sb,d,sd),b),P(S(a,1,b,sb,d,sd),b),P(S(a,1,b,sb,d,sd),d),P(S(a,-1,b,sb,d,sd),d),col,c,1.07);}
    for(let i=0;i<8;i++){const s=[i&1?1:-1,i&2?1:-1,i&4?1:-1];this.tri(P(s,0),P(s,1),P(s,2),col,c,1.07);}}
  bx(x,y0,z,sx,sy,sz,col){this.box(x,y0+sy/2,z,sx,sy,sz,col);} // base at y0
  cyl(x,y,z,rb,rt,h,n,col){const c=this.X([x,y+h/2,z]),cb=this.X([x,y,z]),ct=this.X([x,y+h,z]);this.piece([0,1,0]);
    // round things are round: the authored side count stays only for pyramids and tiny parts
    const R0=max(rb,rt),n0=n;if(n>4&&R0>.035)n=max(n,min(28,floor(10+R0*22)));const K=1+(rnd()-.5)*this.j;rndSkip(n0-1);const e=min(.014,R0*.14,abs(h)*.2),rim=(r,yy,dir,cap)=>{if(!(r>.03&&n>4))return[r,yy];return[r-e,yy];};
    const[rb2]=rim(rb),[rt2]=rim(rt),bev=n>4&&e>.002,ring=(r,yy)=>{const o=[];for(let i=0;i<n;i++){const a=i/n*2*PI;o.push(this.X([x+cos(a)*r,yy,z+sin(a)*r]));}return o;};
    const yb=bev&&rb>.03?y+e*sign1(h):y,yt=bev&&rt>.03?y+h-e*sign1(h):y+h,B0=ring(rb2,y),B1=ring(rb,yb),T1=ring(rt,yt),T0=ring(rt2,y+h);
    for(let i=0;i<n;i++){const j=(i+1)%n;this.quad(B1[i],B1[j],T1[j],T1[i],col,c,K);if(yb!==y)this.quad(B0[i],B0[j],B1[j],B1[i],col,c,K*1.04);if(yt!==y+h)this.quad(T1[i],T1[j],T0[j],T0[i],col,c,K*1.04);
      if(rb>0)this.tri(cb,B0[i],B0[j],col,c,K);if(rt>0)this.tri(ct,T0[i],T0[j],col,c,K);}}
  sph(x,y,z,rx,ry,rz,col,n=7,r=5){const c=this.X([x,y,z]);this.piece([0,1,0]);const n0=n*r,R0=max(rx,ry,rz);if(R0>.03){n=max(n,min(20,floor(9+R0*14)));r=max(r,min(14,floor(6+R0*10)));}const K=1+(rnd()-.5)*this.j;rndSkip(n0-1);
    const pt=(i,j)=>{const th=i/r*PI,ph=j/n*2*PI;return this.X([x+sin(th)*cos(ph)*rx,y+cos(th)*ry,z+sin(th)*sin(ph)*rz]);};
    for(let i=0;i<r;i++)for(let j=0;j<n;j++)this.quad(pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1),col,c,K);}
  prism(x0,z0,x1,z1,y,rh,col,ov=.45){x0-=ov;x1+=ov;z0-=ov;z1+=ov;const X=p=>this.X(p),c=X([(x0+x1)/2,y+rh/3,(z0+z1)/2]);this.piece(x1-x0>=z1-z0?[1,0,0]:[0,0,1]);
    if(x1-x0>=z1-z0){const zm=(z0+z1)/2,a=X([x0,y,z0]),b=X([x1,y,z0]),d=X([x0,y,z1]),e=X([x1,y,z1]),r0=X([x0+.3,y+rh,zm]),r1=X([x1-.3,y+rh,zm]);
      this.quad(a,b,r1,r0,col,c);this.quad(d,e,r1,r0,col,c);this.tri(a,d,r0,col,c);this.tri(b,e,r1,col,c);this.quad(a,b,e,d,col,c);}
    else{const xm=(x0+x1)/2,a=X([x0,y,z0]),b=X([x0,y,z1]),d=X([x1,y,z0]),e=X([x1,y,z1]),r0=X([xm,y+rh,z0+.3]),r1=X([xm,y+rh,z1-.3]);
      this.quad(a,b,r1,r0,col,c);this.quad(d,e,r1,r0,col,c);this.tri(a,d,r0,col,c);this.tri(b,e,r1,col,c);this.quad(a,b,e,d,col,c);}}
  at(m,fn){const o=this.m;this.m=o?mMul(o,m):m;const r=fn();this.m=o;return r;}
  // stamp a Blender model (tools/addmodel.py) with the current transform; opt.pal overrides colours by material name, opt.k tints, opt.sway marks vegetation sway weight
  // the copy is only written down here; mesh() turns it into vertices or, when a model repeats many times, into one sample with a list of matrices
  model(name,opt){const M=getModel(name);if(!M)return false;if(M.nn)this.keep=true;this.parts.push({at:this.n/VST,M,name,opt:opt||{},m:this.m||mT(0,0,0),s0:rnd2(),key:M.nn?'n':this.flat?'f':this.cs||.67});return true;}
}
const mDet=m=>m[0]*(m[5]*m[10]-m[6]*m[9])-m[4]*(m[1]*m[10]-m[2]*m[9])+m[8]*(m[1]*m[6]-m[2]*m[5]);
// vertices of one copy of a model
function stamp({M,opt,m,s0,key}){const tint=opt.k||1,pal=M.pal.map((p,i)=>{const o=opt.pal&&opt.pal[M.names[i]];const c=o||p;return[c[0]*tint,c[1]*tint,c[2]*tint,opt.em!=null?opt.em:(o?(o[3]||0):c[3]),M.mt[i]];});
    const P=M.pos,N=M.sn,ao=M.ao,vt=M.vt,sw=opt.sway||0,ht=M.h||1,fdm=M.names.map(nm=>nm.startsWith('fd_'));
    const C=corners(M,key),nu=C.vi.length,buf=new ArrayBuffer(nu*28),V_=new Float32Array(buf),B_=new Int8Array(buf),U_=new Uint8Array(buf);
    const det=mDet(m),PT_=M.pieces.map(q=>vNorm(mD(m,q))),sds=M.pieces.map((q,i)=>(s0+i*.6180339)%1);
    for(let i=0,o=0,k=0;i<nu;i++,o+=VST,k+=28){const w=C.vi[i]*3,x=P[w],y=P[w+1],z=P[w+2],tci=C.tc[i],col=pal[tci],nf=fdm[tci],tg=PT_[C.pt[i]];
      V_[o]=m[0]*x+m[4]*y+m[8]*z+m[12];V_[o+1]=m[1]*x+m[5]*y+m[9]*z+m[13];V_[o+2]=m[2]*x+m[6]*y+m[10]*z+m[14];
      const a=N[w],b=N[w+1],c=N[w+2];let nx=m[0]*a+m[4]*b+m[8]*c,ny=m[1]*a+m[5]*b+m[9]*c,nz=m[2]*a+m[6]*b+m[10]*c,l=Math.sqrt(nx*nx+ny*ny+nz*nz)||1;nx/=l;ny/=l;nz/=l;
      let ex=nx,ey=ny,ez=nz;
      if(C.nr){const a=C.nr[i*3],b=C.nr[i*3+1],c=C.nr[i*3+2];ex=m[0]*a+m[4]*b+m[8]*c;ey=m[1]*a+m[5]*b+m[9]*c;ez=m[2]*a+m[6]*b+m[10]*c;l=Math.sqrt(ex*ex+ey*ey+ez*ez)||1;ex/=l;ey/=l;ez/=l;}
      else if(C.ft){const t=C.ft[i]*3,a=M.idx[t]*3,b=M.idx[t+1]*3,c=M.idx[t+2]*3,q=vCross(mD(m,[P[b]-P[a],P[b+1]-P[a+1],P[b+2]-P[a+2]]),mD(m,[P[c]-P[a],P[c+1]-P[a+1],P[c+2]-P[a+2]]));l=(hypot(q[0],q[1],q[2])||1)*(det<0?-1:1);ex=q[0]/l;ey=q[1]/l;ez=q[2]/l;}
      B_[k+12]=ex*127;B_[k+13]=ey*127;B_[k+14]=ez*127;B_[k+15]=col[4]==null?matGuess(col):col[4];
      const oc=nf?1:ao[w/3]/255*.62+.38;U_[k+16]=min(255,col[0]*oc*(vt?vt[w]/128:1)*255+.5);U_[k+17]=min(255,col[1]*oc*(vt?vt[w+1]/128:1)*255+.5);U_[k+18]=min(255,col[2]*oc*(vt?vt[w+2]/128:1)*255+.5);U_[k+19]=clamp(sw?sw*clamp(y/ht,0,1):col[3]||0,0,1)*255+.5;
      if(!nf){B_[k+20]=nx*127;B_[k+21]=ny*127;B_[k+22]=nz*127;}   // 'fd_' face details: no outline shell, so eyes and lips are not ringed in black
      B_[k+24]=tg[0]*127;B_[k+25]=tg[1]*127;B_[k+26]=tg[2]*127;B_[k+27]=sds[C.pt[i]]*127;}
  return V_;}
const sign1=x=>x<0?-1:1;
// --- model decoding (data generated from Blender by tools/glb2js.py)
const MODEL_CACHE={};
function b64(s,T){const bin=atob(s),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);return new T(u.buffer);}
// loose parts of a model (planks, stones, straps) and the long axis of each: wood grain follows the plank, every stone has its own tone
function modelPieces(pos,idx){const nv=pos.length/3,nt=idx.length/3,par=new Int32Array(nv);for(let i=0;i<nv;i++)par[i]=i;const find=i=>{while(par[i]!==i){par[i]=par[par[i]];i=par[i];}return i;};
  for(let t=0;t<idx.length;t+=3){const a=find(idx[t]),b=find(idx[t+1]);par[b]=a;const c=find(idx[t+2]);par[c]=find(a);}
  const id=new Map(),of=new Int32Array(nv),S=[];for(let i=0;i<nv;i++){const r=find(i);let k=id.get(r);if(k==null){id.set(r,k=S.length);S.push([0,0,0,0,0,0,0,0,0,0]);}of[i]=k;const q=S[k],x=pos[i*3],y=pos[i*3+1],z=pos[i*3+2];q[0]++;q[1]+=x;q[2]+=y;q[3]+=z;q[4]+=x*x;q[5]+=y*y;q[6]+=z*z;q[7]+=x*y;q[8]+=x*z;q[9]+=y*z;}
  const pieces=S.map(q=>{const n=q[0],mx=q[1]/n,my=q[2]/n,mz=q[3]/n,xx=q[4]/n-mx*mx,yy=q[5]/n-my*my,zz=q[6]/n-mz*mz,xy=q[7]/n-mx*my,xz=q[8]/n-mx*mz,yz=q[9]/n-my*mz;let v=xx>=yy&&xx>=zz?[1,.01,.02]:yy>=zz?[.01,1,.02]:[.02,.01,1];
    for(let i=0;i<10;i++){const w=[xx*v[0]+xy*v[1]+xz*v[2],xy*v[0]+yy*v[1]+yz*v[2],xz*v[0]+yz*v[1]+zz*v[2]];if(vLen(w)<1e-12)break;v=vNorm(w);}return v;});
  const pt=new Uint16Array(nt);for(let t=0;t<nt;t++)pt[t]=min(65535,of[idx[t*3]]);return{pt,pieces};}
// packed numbers (tools/addmodel.py): differences of neighbours as variable-length integers; runs of equal bytes
function undelta(s,T,plane){const u=b64(s,Uint8Array);let n=0;for(let i=0;i<u.length;i++)if(u[i]<128)n++;const o=new T(n),nv=n/3;let l=0;
  for(let i=0,k=0;k<n;k++){let x=0,h=1,c;do{c=u[i++];x+=(c&127)*h;h*=128;}while(c>127);l+=x&1?-(x+1)/2:x/2;o[plane?(k%nv)*3+floor(k/nv):k]=l;}return o;}
function unrun(s,plane){const u=b64(s,Uint8Array);let i=0;const vi=()=>{let x=0,h=1,c;do{c=u[i++];x+=(c&127)*h;h*=128;}while(c>127);return x;},m=vi(),L=new Uint32Array(m);let n=0;for(let k=0;k<m;k++)n+=L[k]=vi();
  const o=new Uint8Array(n),nv=n/3;for(let k=0,q=0;k<m;k++)for(let e=0;e<L[k];e++,q++)o[plane?(q%nv)*3+floor(q/nv):q]=u[i+k];return o;}
// a model lies in the page as an inert <script type="m"> and is unpacked when it is needed; the unpacked copy is dropped by modelTrim()
const modelData=name=>{const e=document.getElementById('m-'+name);return e?JSON.parse(e.textContent):null;};

const modelTrim=()=>{for(const k in MODEL_CACHE)delete MODEL_CACHE[k];};
function getModel(name){if(MODEL_CACHE[name]!==undefined)return MODEL_CACHE[name];const D=modelData(name);if(!D){console.error('нет модели '+name);return MODEL_CACHE[name]=null;}
  const pos=undelta(D.p,Float32Array,true),nv=pos.length/3,[s,ox,oy,oz]=D.s;for(let i=0;i<nv;i++){pos[i*3]=pos[i*3]/32767*s+ox;pos[i*3+1]=pos[i*3+1]/32767*s+oy;pos[i*3+2]=pos[i*3+2]/32767*s+oz;}
  const idx=undelta(D.i,nv>65535?Uint32Array:Uint16Array),tc=unrun(D.c),ao=D.a?b64(D.a,Uint8Array):new Uint8Array(nv).fill(255),vt=D.t?unrun(D.t,true):null;   // vt: a tint per vertex, 128 = none (lips, cheeks, stubble)
  const sn=new Float32Array(nv*3),mn=D.m?b64(D.m,Int8Array):null;   // mn: normals made in Blender (heads, hands), used as they are
  if(mn)for(let i=0;i<mn.length;i++)sn[i]=mn[i]/127;
  if(mn)for(let t=0;t<idx.length;t++){const v=idx[t]*3;if(sn[v]||sn[v+1]||sn[v+2])continue;const q=t-t%3,a=idx[q]*3,b=idx[q+1]*3,c=idx[q+2]*3,n=vNorm(vCross([pos[b]-pos[a],pos[b+1]-pos[a+1],pos[b+2]-pos[a+2]],[pos[c]-pos[a],pos[c+1]-pos[a+1],pos[c+2]-pos[a+2]]));sn[v]=n[0];sn[v+1]=n[1];sn[v+2]=n[2];}   // a normal that cancelled out on the symmetry plane
  if(!mn)for(let t=0;t<idx.length;t+=3){const a=idx[t],b=idx[t+1],c=idx[t+2];const A=[pos[a*3],pos[a*3+1],pos[a*3+2]],n=vCross(vSub([pos[b*3],pos[b*3+1],pos[b*3+2]],A),vSub([pos[c*3],pos[c*3+1],pos[c*3+2]],A));for(const v of[a,b,c]){sn[v*3]+=n[0];sn[v*3+1]+=n[1];sn[v*3+2]+=n[2];}}
  let hy=0;for(let i=1;i<pos.length;i+=3)hy=max(hy,pos[i]);const names=D.n||[];
  return MODEL_CACHE[name]=Object.assign({pos,idx,tc,ao,sn,vt,nn:!!mn,pal:D.pal,names,mt:D.pal.map((p,i)=>matNamed(names[i]||'',name)),h:hy},modelPieces(pos,idx));}
function cornerN(M,cs){const C=M.cn||(M.cn={});if(C[cs])return C[cs];const nv=M.idx.length,P=M.pos,buf=new ArrayBuffer(nv*VST*4),g={cs,v:new Float32Array(buf),b:new Int8Array(buf),n:nv*VST};
  for(let t=0;t<nv;t+=3){const a=M.idx[t]*3,b=M.idx[t+1]*3,c=M.idx[t+2]*3,ux=P[b]-P[a],uy=P[b+1]-P[a+1],uz=P[b+2]-P[a+2],vx=P[c]-P[a],vy=P[c+1]-P[a+1],vz=P[c+2]-P[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx,l=127/(Math.sqrt(x*x+y*y+z*z)||1);
    for(let q=0;q<3;q++){const w=M.idx[t+q]*3,o=(t+q)*VST,k=o*4+12;g.v[o]=P[w];g.v[o+1]=P[w+1];g.v[o+2]=P[w+2];g.b[k]=x*l;g.b[k+1]=y*l;g.b[k+2]=z*l;}}
  smoothNormals(g);const out=new Int8Array(nv*3);for(let i=0;i<nv;i++){const k=i*28+12;out[i*3]=g.b[k];out[i*3+1]=g.b[k+1];out[i*3+2]=g.b[k+2];}return C[cs]=out;}
// distinct corners of a model: the same vertex, colour, piece and normal are kept once. key: 'n' normals from Blender, 'f' flat faces, a number — the crease limit of cornerN
function corners(M,key){const K=M.co||(M.co={});if(K[key])return K[key];const ix=M.idx,nt=ix.length/3,P=M.pos,cn=typeof key==='number'?cornerN(M,key):null,flat=key==='f';
  const vi=new Int32Array(nt*3),ci=new Uint8Array(nt*3),pt=new Uint16Array(nt*3),kn=new Int32Array(nt*3),ft=flat?new Int32Array(nt*3):null,next=new Int32Array(nt*3),head=new Int32Array(P.length/3).fill(-1),out=new Uint32Array(nt*3);let nu=0,o=0;
  for(let t=0;t<nt;t++){const a=ix[t*3]*3,b=ix[t*3+1]*3,c=ix[t*3+2]*3,ux=P[b]-P[a],uy=P[b+1]-P[a+1],uz=P[b+2]-P[a+2],wx=P[c]-P[a],wy=P[c+1]-P[a+1],wz=P[c+2]-P[a+2],x=uy*wz-uz*wy,y=uz*wx-ux*wz,z=ux*wy-uy*wx,l=Math.sqrt(x*x+y*y+z*z);if(l<1e-12)continue;
    const fk=flat?(Math.round(x/l*127)&255)|(Math.round(y/l*127)&255)<<8|(Math.round(z/l*127)&255)<<16:0;
    for(let q=0;q<3;q++){const h=t*3+q,v=ix[h],k=cn?(cn[h*3]&255)|(cn[h*3+1]&255)<<8|(cn[h*3+2]&255)<<16:fk;let j=head[v];while(j>=0&&(kn[j]!==k||ci[j]!==M.tc[t]||pt[j]!==M.pt[t]))j=next[j];
      if(j<0){j=nu++;vi[j]=v;ci[j]=M.tc[t];pt[j]=M.pt[t];kn[j]=k;if(ft)ft[j]=t;next[j]=head[v];head[v]=j;}out[o++]=j;}}
  let nr=null;if(cn){nr=new Int8Array(nu*3);for(let i=0;i<nu;i++){const k=kn[i];nr[i*3]=k<<24>>24;nr[i*3+1]=k<<16>>24;nr[i*3+2]=k<<8>>24;}}
  M.cn=null;return K[key]={vi:vi.slice(0,nu),tc:ci.slice(0,nu),pt:pt.slice(0,nu),ft:ft&&ft.slice(0,nu),nr,ix:nu<65536?new Uint16Array(out.subarray(0,o)):out.slice(0,o)};}
// people and creatures are organic: normals blend across much sharper turns than on buildings, so no facets show
const SOFT=/^(hero|vill|cult|wom|kid|doc|paul|matt|arm|leg|robe|hand|fing|fist|foot|shoe|stock|imp|cth|deep\d)_?/;
function modelMesh(name,opt){const g=new Geo(0);if(SOFT.test(name))g.cs=/_(head|jaw|lids)$|^(hand|fing|fist|foot|shoe)/.test(name)?-1.1:.2;if(!g.model(name,opt||{}))return null;return mesh(g);}
// --- WebGL 2
const cv=$('gl');const gl=cv.getContext('webgl2',{antialias:false,alpha:false,preserveDrawingBuffer:false,powerPreference:'high-performance'});
if(!gl){$('err').style.display='flex';throw new Error('no webgl2');}
cv.addEventListener('webglcontextlost',e=>{e.preventDefault();const b=$('err');b.style.display='flex';b.innerHTML='<div>Видеокарта сбросила игру.<br><button class="b" onclick="location.reload()">Перезапустить</button></div>';});
const HDR=!!gl.getExtension('EXT_color_buffer_float');
const NL=12;
const WAVE=`float wv(vec2 p,float t,float a){return a*(sin(p.x*.11+t*.8)*.55+sin(p.y*.19-t*1.15+p.x*.06)*.38+sin((p.x+p.y)*.33+t*1.9)*.16+sin((p.x*.7-p.y)*.61-t*2.7)*.09*(.3+uWave));}
float wh(vec2 p){float t=uTime,a=(.1+uWave*1.1)*mix(.35,1.,smoothstep(48.,62.,p.y));float h=wv(p,t,a);float d=distance(p,uRip.xy);h+=uRip.z*sin(d*.21-t*2.6)*exp(-d*.018)*smoothstep(uRip.w*30.+20.,uRip.w*30.,d);return h;}`;
// GPU skinning (variant SKIN of the vertex shaders): 3 bones per vertex, each bone = 3 rows of a 3x4 matrix in uB
const SKG=`#ifdef SKIN
layout(location=5) in vec3 aBi;layout(location=6) in vec3 aBw;uniform vec4 uB[72];
vec4 skr(float r){return uB[int(aBi.x*3.+r+.5)]*aBw.x+uB[int(aBi.y*3.+r+.5)]*aBw.y+uB[int(aBi.z*3.+r+.5)]*aBw.z;}
#endif`;
// one model drawn many times (trees, grass, crates): each copy brings its own matrix (3 rows), tint and seed. Meshes without copies use the constant values set after the programs
const ING=`layout(location=7) in vec4 aI0;layout(location=8) in vec4 aI1;layout(location=9) in vec4 aI2;layout(location=10) in vec3 aIk;
vec3 ip(vec3 p){vec4 h=vec4(p,1.);return aIk.z<.5?vec3(dot(aI0,h),dot(aI1,h),dot(aI2,h)):p;}
vec3 id(vec3 d){vec3 r=vec3(dot(aI0.xyz,d),dot(aI1.xyz,d),dot(aI2.xyz,d));return aIk.z<.5?r/max(length(r),1e-5):d;}`;
// cloth over the legs: coat tails, skirts and robes are pushed by the thigh and the shin under them. uLg[0] right, [1] left leg: (knee z, knee y, foot z, foot y)
// in the space of the body, uLg[2] = (hip y, half the hip width, strength, -)
const COAT=`uniform vec4 uLg[3];float lgz(vec4 k,float y){return y>k.y?k.x*clamp((uLg[2].x-y)/max(uLg[2].x-k.y,.05),0.,1.):mix(k.x,k.z,clamp((k.y-y)/max(k.y-k.w,.05),0.,1.));}
vec3 coat(vec3 p){if(uLg[2].z<=0.||p.y>uLg[2].x)return p;float a=lgz(uLg[0],p.y),b=lgz(uLg[1],p.y),w=smoothstep(-uLg[2].y,uLg[2].y,p.x),d=smoothstep(-.07,.07,p.z);
 float bk=mix(min(a,0.),min(b,0.),w),fr=mix(max(a,0.),max(b,0.),w),t=uLg[2].w*smoothstep(0.,.09,uLg[2].x-p.y);fr+=t*(.35+smoothstep(0.,.05,fr));bk-=t*smoothstep(0.,.05,-bk);p.z+=uLg[2].z*mix(bk,fr,d);return p;}`;
const lgU=(U,it)=>{if(it.lg){gl.uniform4fv(U.uLg,it.lg);U.lgOn=1;}else if(U.lgOn){gl.uniform4fv(U.uLg,LG0);U.lgOn=0;}},LG0=new Float32Array(12);
const VS=`layout(location=0) in vec3 aP;layout(location=1) in vec4 aN;layout(location=2) in vec4 aC;layout(location=3) in vec4 aO;layout(location=4) in vec4 aT;
uniform mat4 uVP,uM;uniform float uOut,uTime,uMat,uWave;uniform vec2 uWind;uniform vec4 uRip,uFl;out vec3 vW,vN,vNl;out vec4 vC;out vec3 localPos;flat out vec4 vT;flat out int vMt;
${WAVE}
${SKG}
#ifndef SKIN
${COAT}
${ING}
#endif
void main(){vec3 p=aP,nl=aN.xyz,ol=aO.xyz;vec4 tg=aT;localPos=aP;vNl=nl;vec4 c=aC;
#ifdef SKIN
 vec4 r0=skr(0.),r1=skr(1.),r2=skr(2.),h=vec4(aP,1.);p=vec3(dot(r0,h),dot(r1,h),dot(r2,h));
 nl=vec3(dot(r0.xyz,aN.xyz),dot(r1.xyz,aN.xyz),dot(r2.xyz,aN.xyz));ol=vec3(dot(r0.xyz,aO.xyz),dot(r1.xyz,aO.xyz),dot(r2.xyz,aO.xyz));
#else
 p=ip(aP);localPos=p;nl=id(nl);vNl=nl;ol=id(ol);tg.xyz=id(tg.xyz);tg.w+=aIk.y;if(tg.w>1.)tg.w-=1.;c.rgb=min(c.rgb*aIk.x,1.);p=coat(p);
#endif
 vec4 w=uM*vec4(p,1.);vec3 n=mat3(uM)*nl;
 if(uMat>1.5&&uMat<2.5){float h=wh(w.xz);w.y+=h;n=normalize(vec3(h-wh(w.xz+vec2(.6,0.)),.6,h-wh(w.xz+vec2(0.,.6))));c.a=h;}
 if(uMat>6.5&&uMat<7.5)w.y+=(sin(w.x*.47+uTime*1.15)*.5+sin(w.z*.61-uTime*.93+w.x*.2)*.5)*uFl.z*.16;
 if(uMat>2.5&&uMat<3.5){float k=c.a;float ph=dot(w.xz,vec2(.31,.23));w.xz+=uWind*(sin(uTime*2.1+ph)*.45+.55+sin(uTime*5.3+ph*2.)*.15)*k*.35;}
 vec3 o=mat3(uM)*ol;w.xyz+=normalize(o+vec3(1e-5))*uOut;vT=tg;vMt=int(aN.w*127.+.5);vW=w.xyz;vN=n;vC=c;gl_Position=uVP*w;}`;
const FS=`precision highp float;precision highp sampler2DArray;precision highp sampler2DShadow;
in vec3 vW,vN,vNl;in vec4 vC;in vec3 localPos;flat in vec4 vT;flat in int vMt;uniform sampler2D uNz,uAO;uniform sampler2DArray uMx;uniform sampler2DShadow uS0,uS1,uS2;out vec4 fragColor;
uniform mat4 uM,uSM0,uSM1,uSM2;uniform vec4 uSk,uMT[${MATS.length*4}];uniform ivec2 uLs;uniform vec2 uRes;
uniform vec3 uFog,uAmb,uSunD,uSunC,uFocus,uCam,uSkyT;uniform float uFogD,uOut,uHatch,uAlpha,uFogMin,uMat,uTime,uFlash,uWet,uFogH,uDet,uWave;uniform vec4 uL[${NL}];uniform vec3 uLC[${NL}];uniform vec4 uRg[8],uFl;
float pcf(sampler2DShadow s,vec3 p,float r){float k=r/float(textureSize(s,0).x);float a=0.;
 a+=texture(s,p+vec3(-.94,-.4,0.)*k);a+=texture(s,p+vec3(.94,-.77,0.)*k);a+=texture(s,p+vec3(-.09,.93,0.)*k);a+=texture(s,p+vec3(.34,.29,0.)*k);a+=texture(s,p+vec3(-.6,.5,0.)*k);a+=texture(s,p+vec3(.2,-.6,0.)*k);return a/6.;}
float spot(sampler2DShadow s,mat4 M,vec3 w){vec4 q=M*vec4(w,1.);if(q.w<.05)return 1.;vec3 p=q.xyz/q.w;float e=max(abs(p.x),abs(p.y));if(e>.995||p.z>1.)return 1.;p=p*.5+.5;return mix(pcf(s,p-vec3(0.,0.,.0009),2.2),1.,smoothstep(.9,.995,e));}
// relief of a material in the frame of its own piece: x runs along the grain. rg = slope, b = height, a = mask of the second tone
vec4 relief(vec3 p,vec3 n,vec3 T,float L,float sd,out vec3 g){vec3 B=normalize(cross(T,abs(T.y)<.9?vec3(0.,1.,0.):vec3(1.,0.,0.))),C=cross(T,B);
 vec3 q=vec3(dot(p,T),dot(p,B),dot(p,C))+sd*vec3(7.31,3.17,5.73),w=abs(vec3(dot(n,T),dot(n,B),dot(n,C)));w*=w;w*=w;w=max(w/(w.x+w.y+w.z)-.07,0.);w/=w.x+w.y+w.z;vec3 dx=dFdx(q),dy=dFdy(q);vec4 r=vec4(0.),s;g=vec3(0.);
 if(w.z>0.){s=textureGrad(uMx,vec3(q.xy,L),dx.xy,dy.xy);r+=w.z*s;g+=w.z*((s.x-.5)*T+(s.y-.5)*B);}
 if(w.y>0.){s=textureGrad(uMx,vec3(q.xz,L),dx.xz,dy.xz);r+=w.y*s;g+=w.y*((s.x-.5)*T+(s.y-.5)*C);}
 if(w.x>0.){s=textureGrad(uMx,vec3(q.yz,L),dx.yz,dy.yz);r+=w.x*s;g+=w.x*((s.x-.5)*B+(s.y-.5)*C);}
 return r;}
vec4 mx(vec2 q,float L){return texture(uMx,vec3(q,L));}
void main(){float al=uAlpha;if(uMat>5.5&&uMat<6.5){fragColor=vec4(.012,.014,.016,uAlpha*(1.-smoothstep(.06,.55,length(localPos.xz))));return;}
 if(uMat>7.5){   // a tongue of fire on a card turned to the eye: noise runs up through a tapering body, white-hot at the root, red at the torn edges
  vec2 p=vec2(localPos.x/.23,localPos.y/.56);float sd=dot(uM[3].xyz,vec3(.37,.61,.53)),a=texture(uNz,vec2(p.x*.05+sd,p.y*.07-uTime*.11)).r-.5,b=texture(uNz,vec2(p.x*.13-sd,p.y*.15-uTime*.23)).r-.5,c=texture(uNz,vec2(p.x*.3+sd*2.,p.y*.27-uTime*.4)).b-.5;
  p.x+=(a*1.9+b*.9)*p.y*(1.2-p.y*.3);float w=.74*pow(max(1.-p.y,0.),.62)*(.55+.45*smoothstep(0.,.22,p.y)),f=1.-abs(p.x)/max(w,.02);f+=(b*1.5+c*1.1)*smoothstep(.05,.8,p.y)-.12*p.y;
  float k=smoothstep(0.,.34,f)*smoothstep(0.,.07,p.y)*smoothstep(1.,.8,p.y),h=clamp(min(f,.8)*1.15-p.y*.5+.06+(b+c)*1.1,0.,1.);
  vec3 fc=mix(vec3(.95,.13,.015),vec3(1.5,.52,.07),smoothstep(0.,.45,h));fc=mix(fc,vec3(1.42,.86,.27),smoothstep(.5,1.,h));
  fragColor=vec4(mix(fc,uFog,clamp((1.-exp(-distance(vW,uCam)*uFogD*.35)),0.,.8)),k*(.5+.34*h)*uAlpha);return;}
 vec3 col;float em=vC.a;vec3 n=dot(vN,vN)>1e-6?normalize(vN):normalize(cross(dFdx(vW),dFdy(vW))+vec3(0.,1e-6,0.)),vL=dot(vNl,vNl)>1e-6?normalize(vNl):vec3(0.,1.,0.);if(uMat>2.5&&uMat<3.5&&!gl_FrontFacing)n=-n;vec3 V=normalize(uCam-vW);float dist=distance(vW,uCam);
 if(uOut>0.){col=vec3(.02,.045,.05);em=0.;}
 else{vec3 base=vC.rgb;float rough=.6,gloss=.22,metal=0.,wrap=0.,wetK=0.,ao=uDet>.5?texture(uAO,gl_FragCoord.xy/uRes).r:1.;float sky=.5+.5*n.y;
  if(uMat<.5||uMat>2.5&&uMat<3.5){bool veg=uMat>2.5;if(veg)em=0.;vec4 A,Bm,C2,D;int k=(veg?${MTL.leaf}:vMt)*4;A=uMT[k];Bm=uMT[k+1];C2=uMT[k+2];D=uMT[k+3];rough=Bm.x;gloss=Bm.y;metal=Bm.z;wrap=D.y;
   if(em<.9&&!veg){if(vMt==${MTL.cloth}||vMt==${MTL.felt})base=mix(vec3(dot(base,vec3(.3,.5,.2))),base,.74);if(vMt==${MTL.skin})base*=vec3(.86,.80,.76);vec3 g;float sd=vT.w;vec4 r=relief(localPos*A.y,vL,normalize(vT.xyz+vec3(1e-5)),A.x,sd,g);
    base*=1.+(r.b-.5)*2.*A.w;base*=1.+(sd-.5)*2.*D.x;float mask=r.a*C2.a;
    // weather: damp and dirt gather low on walls and under eaves
    float low=Bm.w*(1.-smoothstep(.05,1.1,vW.y+r.b*.5-.2))*(1.-abs(n.y))*.55;mask=clamp(mask+low*r.a*.6,0.,1.);base*=1.-low*.45;
    float bl=dot(base,vec3(.33));base=mix(base,C2.rgb*(.45+1.3*bl),mask);rough=clamp(rough+(r.b-.5)*-.25+mask*.25,.06,1.);metal*=1.-mask*.8;gloss*=1.-mask*.55;
    vec3 gw=mat3(uM)*g;gw/=max(length(mat3(uM)*vec3(.577)),1e-4);gw-=n*dot(n,gw);n=normalize(n-gw*A.z*uDet*2.6);
    wetK=uWet*Bm.w*smoothstep(.2,.8,n.y);base*=1.-wetK*.3;rough=mix(rough,.16,wetK*.7);gloss=mix(gloss,.8,wetK*.7);ao*=mix(1.,.55+.9*r.b,.35*A.z);}
   if(veg){float t=texture(uNz,vW.xz*.31).b;base*=.72+.5*t;}}
  else if(uMat<1.5){em=0.;float road=vC.a;vec4 a=texture(uNz,vW.xz*.017),b=texture(uNz,vW.xz*.11);vec4 gr=mx(vW.xz*.42,${LY.gravel}.),gr2=mx(vW.zx*.17+.3,${LY.gravel}.),so=mx(vW.xz*.83,${LY.soil}.),so2=mx(vW.zx*.21+.7,${LY.soil}.);
   float sand=smoothstep(43.6,45.4,vW.z+(a.g-.5)*2.)*step(vW.x,120.);float rd=clamp(max(smoothstep(.3,.7,road+(so.b-.5)*.7),sand*.75),0.,1.);
   vec3 gs=base*(.62+.85*so.b)*(.75+.5*so2.b);gs=mix(gs,gs*vec3(1.25,1.1,.66),smoothstep(.45,.75,a.g)*.6);gs=mix(gs,vec3(.17,.14,.1)*(.6+.8*so2.b),smoothstep(.56,.78,b.g*.6+so2.a*.4)*.55);
   vec3 rs=base*(.5+.62*gr.b)*(.8+.4*gr2.b);rs*=mix(vec3(1.),vec3(.8,.86,.95)*1.12,gr.a);
   base=mix(gs,rs,rd);vec2 sl=mix((so.rg-.5)*1.1+(so2.rg-.5)*.7,(gr.rg-.5)*1.5+(gr2.rg-.5)*.6,rd);
   // puddles stand in the ruts: flat dark mirrors with soaked rims
   float pud=smoothstep(.615,.66,b.r*.62+a.b*.38+(1.-gr2.b)*.06)*rd*(1.-sand)*uFl.w,rim7=smoothstep(.54,.64,b.r*.62+a.b*.38)*rd*uFl.w;
   base*=1.-rim7*.35;base=mix(base,vec3(.02,.028,.031),pud*.85);rough=mix(mix(.95,.8,rd),.5,max(rim7*.6,uWet*.6));gloss=mix(.05,.3,max(rim7,uWet));rough=mix(rough,.05,pud);gloss=mix(gloss,1.6,pud);
   vec2 rp=(mx(vW.xz*.5+uTime*.03,${LY.ripple}.).rg-.5)*(.05+uWet*.5);n=normalize(n+vec3(-mix(sl,rp,pud).x,0.,-mix(sl,rp,pud).y)*uDet*1.1);}
  else if(uMat<2.5){em=0.;float h=vC.a,shore=smoothstep(46.,64.,vW.z);vec2 q=vW.xz;
   vec2 s1=mx(q*.045+vec2(uTime*.011,uTime*.007),${LY.ripple}.).rg-.5,s2=mx(q.yx*.13-vec2(uTime*.021,-uTime*.012),${LY.ripple}.).rg-.5,s3=mx(q*.41+vec2(-uTime*.05,uTime*.043),${LY.ripple}.).rg-.5;
   vec4 a=texture(uNz,q*.03+vec2(uTime*.01,uTime*.006)),b=texture(uNz,q*.09-vec2(uTime*.02,0.));float fd=exp(-dist*.012);
   vec2 g=s1*(.55+uWave*.6)+s2*(.42+uWave*.4)*mix(.4,1.,fd)+s3*.3*fd;n=normalize(n+vec3(-g.x,0.,-g.y)*1.25);
   base=mix(vec3(.055,.105,.1),vec3(.012,.042,.052),shore);base+=vec3(.02,.075,.07)*smoothstep(.0,.9,h+.25)*(.4+uWave);   // light through the crests
   float run=sin(vW.z*1.3-uTime*.7+a.r*7.)*.5+.5,lw=abs(texture(uNz,q*.16+s1*.12+uTime*.006).g-.5),lace=(1.-smoothstep(.0,.075,lw))*smoothstep(.38,.62,a.g*.5+b.b*.5);
   float foam=smoothstep(.62,.95,b.r+h*.5+.1*a.g)*(.05+.55*clamp(h,0.,1.))*(.4+lace)+(1.-smoothstep(47.,51.5,vW.z))*smoothstep(.55,1.,run)*lace*.75;
   base=mix(base,vec3(.42,.52,.51),clamp(foam,0.,.7));rough=mix(.11,.6,clamp(foam*1.6,0.,1.));gloss=1.5;wrap=.2;}
  else if(uMat<5.5){vec3 g;vec4 r=relief(localPos*.12,normalize(vNl),vec3(0.,1.,0.),${LY.scale}.,0.,g),r2=relief(localPos*.55,normalize(vNl),vec3(0.,1.,0.),${LY.leather}.,0.,g);vec3 g1;relief(localPos*.12,normalize(vNl),vec3(0.,1.,0.),${LY.scale}.,0.,g1);
   base*=.5+.75*r.b;base*=.75+.5*r2.b;float bl=texture(uNz,localPos.xy*.03).g;base=mix(base,base*vec3(.62,1.12,1.05),bl*.6);base=mix(base,base*vec3(1.25,.95,.8),r.a*.3);
   vec3 gw=mat3(uM)*(g1*1.3+g*.6);gw/=max(length(mat3(uM)*vec3(.577)),1e-4);gw-=n*dot(n,gw);n=normalize(n-gw*1.6);rough=.3+.25*(1.-r2.b);gloss=1.15;wrap=.15;}
  // flood water: vC.rg = direction of the current, vC.b = foam at walls and rapids; uFl = (current, green glow, chop, daylight), uRg = rings (x, z, age, height)
  else{em=0.;vec2 fl=(vC.rg-.5)*2.*uFl.x;float t1=fract(uTime*.31),t2=fract(t1+.5),w=abs(t1*2.-1.);bool up7=abs(n.y)>.5;vec3 n0=n;vec2 q=up7?vW.xz*.083+vec2(uTime*.004,-uTime*.003):vec2((vW.z+vW.x)*.09,vW.y*.034+uTime*.16);
   vec4 a=mix(texture(uNz,q-fl*t1*.5),texture(uNz,q+.37-fl*t2*.5),w),b=mix(texture(uNz,q*3.3-fl*t1*1.7),texture(uNz,q*3.3+.21-fl*t2*1.7),w);
   vec2 f1=mix(mx(q*2.-fl*t1,${LY.ripple}.).rg,mx(q*2.+.4-fl*t2,${LY.ripple}.).rg,w)-.5,f2=mx(q*5.+vec2(uTime*.03,-uTime*.02),${LY.ripple}.).rg-.5;
   vec2 g=f1*(.55+uFl.z*.6)+f2*(.3+uFl.z*.4)*exp(-dist*.03);float rh=0.;
   for(int i=0;i<8;i++){vec2 dv=vW.xz-uRg[i].xy;float dd=length(dv)+.001,r=dd-uRg[i].z*1.35,k=uRg[i].w*exp(-r*r*5.)*cos(r*8.);g+=dv/dd*k;rh+=max(k,0.);}
   n=up7?normalize(vec3(-g.x,1.,-g.y)):normalize(n0+vec3(g.y,g.x,g.y)*.9);float fr=pow(1.-max(dot(n,V),0.),3.);vec3 deep=mix(vec3(.02,.052,.054),vec3(.06,.115,.12),uFl.w),up=mix(vec3(.055,.11,.1),vec3(.15,.22,.21),uFl.w);
   base=mix(deep,up,a.g);float sp7=length(fl);float lace=(1.-smoothstep(.0,.09,abs(b.g-.5)))*smoothstep(.42,.68,a.b)*.8;
   float foam=smoothstep(.62,.95,b.r*.6+lace*.22+vC.b*.42+min(sp7,2.)*.09+rh*.8);base=mix(base,vec3(.5,.58,.56),foam*.65);
   base+=uFl.y*vec3(.03,.62,.38)*(smoothstep(.35,.85,a.g)*.55+smoothstep(.5,.8,b.b)*.35);rough=mix(up7?.09:.42,.6,foam);gloss=up7?1.5:1.;al=clamp(uAlpha+fr*.45+foam*.25,0.,1.)*(1.-vC.a);}
  float ndv=max(dot(n,V),0.),fr5=pow(1.-ndv,5.),sx=length(fwidth(n));rough=min(1.,sqrt(rough*rough+min(sx*sx*.5,.35)));float ex=2./max(pow(rough,4.),.0012)-1.5;ex=clamp(ex,2.,900.);float nrmS=(ex+8.)*.04;vec3 f0=mix(vec3(1.),base*2.2+.1,metal);
  // moonlight with its shadow map; outside the map the light is unshadowed and lost in the fog
  float shS=1.;if(uSk.x>0.){vec3 p=(uSM0*vec4(vW+normalize(vN)*.05,1.)).xyz;float e=max(abs(p.x),abs(p.y));if(e<1.&&p.z<1.)shS=mix(pcf(uS0,p*.5+.5-vec3(0.,0.,.0007),1.9),1.,smoothstep(.8,1.,e));shS=mix(1.,shS,uSk.x);}
  float nl=dot(n,uSunD);vec3 l=uAmb*mix(vec3(.62,.58,.55),vec3(1.1,1.15,1.22),sky)*ao+uSunC*1.25*clamp((nl+wrap)/(1.+wrap),0.,1.)*shS;
  vec3 sp=uSunC*pow(max(dot(n,normalize(uSunD+V)),0.),ex)*nrmS*step(0.,nl)*shS;
  float sl0=1.,sl1=1.;if(uSk.y>0.)sl0=mix(1.,spot(uS1,uSM1,vW+normalize(vN)*.025),uSk.y);if(uSk.z>0.)sl1=mix(1.,spot(uS2,uSM2,vW+normalize(vN)*.025),uSk.z);
  vec3 sss=vec3(0.);
  for(int i=0;i<${NL};i++){vec3 d=uL[i].xyz-vW;float ds=length(d);float a=max(0.,1.-ds/uL[i].w);if(a<=0.)continue;a*=a;vec3 L=d/max(ds,.001);float sh=i==uLs.x?sl0:i==uLs.y?sl1:1.,q=dot(n,L);
   l+=uLC[i]*a*(.13*ao+1.08*clamp((q+wrap)/(1.+wrap),0.,1.)*mix(.12,1.,sh));if(wrap>.3)sss+=uLC[i]*a*max(0.,.35-abs(q-.02))*sh;
   if(q>0.)sp+=uLC[i]*a*sh*pow(max(dot(n,normalize(L+V)),0.),ex)*nrmS;}
  if(uMat<.5&&vMt==${MTL.skin})l+=sss*vec3(.55,.12,.07);
  l+=uFlash*vec3(.75,.85,1.)*(.3+.7*max(n.y,0.)+.5*pow(1.-ndv,2.))*mix(.5,1.,shS);sp+=uFlash*vec3(.8,.9,1.)*pow(max(n.y,0.),10.)*.6*(1.-rough);
  l/=1.+.42*max(0.,max(l.r,max(l.g,l.b))-.85);   // a surface right by a lamp keeps its colour instead of burning out
  // the sky and the fog seen in glossy surfaces
  vec3 R=reflect(-V,n);vec3 env=mix(uFog*.55+uAmb*.05,uSkyT+uFog*.5,smoothstep(-.25,.55,R.y))*mix(.5,1.,ao)+uSunC*.35*pow(max(dot(R,uSunD),0.),6.);float gk=(1.-rough);
  sp/=1.+.3*max(sp.r,max(sp.g,sp.b));col=base*(1.-metal*.75)*l+f0*gloss*(sp*mix(.35,1.,ao)+env*(.16+.95*fr5)*gk*1.5);
  col+=vec3(.03,.055,.062)*pow(1.-ndv,3.)*sky*ao*(uMat>1.5&&uMat<2.5?0.:1.);
  if(uHatch>0.){float lum=dot(col,vec3(.3,.6,.1)),h=step(.55,fract((gl_FragCoord.x+gl_FragCoord.y)/7.)),h2=step(.6,fract((gl_FragCoord.x-gl_FragCoord.y)/9.));col*=1.-uHatch*(1.-em)*(.34*h*(1.-smoothstep(.05,.2,lum))+.3*h2*(1.-smoothstep(.02,.09,lum)));}
  col=mix(col,vC.rgb*(1.+uFlash*.3)*(1.+em*em*.55),em);}
 float d=distance(vW,uFocus)*uFogD;float f=1.-exp(-d*d);float hf=exp(-max(vW.y,0.)*uFogH);f=max(f,uFogMin*(.6+.4*hf))*(1.-em*.75);
 fragColor=vec4(mix(col,uFog*(1.+uFlash*.8),clamp(f,0.,1.)),al);if(uAlpha>=1.&&uMat<6.5)fragColor.a=clamp(dist/320.,0.,1.);}`;
// depth pass: distance from camera packed into 2 bytes
const DVS=`layout(location=0) in vec3 aP;uniform mat4 uVP,uM;uniform float uMat,uTime,uWave;uniform vec4 uRip;out vec3 vW;
${WAVE}
${SKG}
#ifndef SKIN
${COAT}
${ING}
#endif
void main(){vec3 p=aP;
#ifdef SKIN
 vec4 h=vec4(aP,1.);p=vec3(dot(skr(0.),h),dot(skr(1.),h),dot(skr(2.),h));
#else
 p=coat(ip(p));
#endif
 vec4 w=uM*vec4(p,1.);if(uMat>1.5&&uMat<2.5)w.y+=wh(w.xz);vW=w.xyz;gl_Position=uVP*w;}`;
const DFS=`precision highp float;in vec3 vW;uniform vec3 uCam;out vec4 fragColor;void main(){float d=clamp(distance(vW,uCam)/320.,0.,1.)*65535.;float hi=floor(d/256.);fragColor=vec4(hi/255.,(d-hi*256.)/255.,0.,1.);}`;
const SFS=`precision mediump float;void main(){}`;
const UND=`float dep(sampler2D s,vec2 u){vec4 q=texture(s,u);if(q.b>.5)return 320.;return (q.r*255.*256.+q.g*255.)/65535.*320.;}`;
const QVS=`layout(location=0) in vec2 aQ;out vec2 vUV;void main(){vUV=aQ*.5+.5;gl_Position=vec4(aQ,0.,1.);}`;
// ambient occlusion at half resolution: corners, furniture feet, eaves and folds sit in their own shade
const AFS=`precision highp float;in vec2 vUV;uniform sampler2D uD;uniform mat4 uIVP,uVP;uniform vec3 uCam;uniform vec2 uRes;uniform float uRad;out vec4 fragColor;
${UND}
vec3 wp(vec2 u){vec4 a=uIVP*vec4(u*2.-1.,1.,1.);return uCam+normalize(a.xyz/a.w-uCam)*dep(uD,u);}
void main(){float d0=dep(uD,vUV);if(d0>70.){fragColor=vec4(1.,0.,0.,1.);return;}vec2 px=1./uRes;vec3 p=wp(vUV),r1=wp(vUV+vec2(px.x,0.))-p,r2=p-wp(vUV-vec2(px.x,0.)),u1=wp(vUV+vec2(0.,px.y))-p,u2=p-wp(vUV-vec2(0.,px.y));
 vec3 n=normalize(cross(dot(r1,r1)<dot(r2,r2)?r1:r2,dot(u1,u1)<dot(u2,u2)?u1:u2));
 float a0=fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.06711,.00584))))*6.283,occ=0.;float R=uRad*mix(1.,2.2,smoothstep(6.,40.,d0));
 for(int i=0;i<12;i++){float t=(float(i)+.5)/12.,a=a0+float(i)*2.4,cz=1.-t*.92,sz=sqrt(1.-cz*cz);vec3 h=vec3(cos(a)*sz,sin(a)*sz,cz),t1=normalize(abs(n.y)<.9?cross(n,vec3(0.,1.,0.)):cross(n,vec3(1.,0.,0.))),t2=cross(n,t1);
  vec3 s=p+n*.02+(t1*h.x+t2*h.y+n*h.z)*R*(.12+.88*fract(t*5.+a0*.3));vec4 c=uVP*vec4(s,1.);if(c.w<.05)continue;vec2 u=c.xy/c.w*.5+.5;if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)continue;
  float ds=distance(s,uCam),dd=dep(uD,u),df=ds-dd;occ+=step(.015+d0*.0025,df)*smoothstep(R*2.2,R*.5,df);}
 float o=1.-occ/12.*1.25;fragColor=vec4(mix(clamp(o,0.,1.),1.,smoothstep(45.,70.,d0)),0.,0.,1.);}`;
const ABS_=`precision highp float;in vec2 vUV;uniform sampler2D uT,uD;uniform vec2 uRes;out vec4 fragColor;
${UND}
void main(){vec2 px=1./uRes;float d0=dep(uD,vUV),s=0.,w=0.;for(int y=-2;y<2;y++)for(int x=-2;x<2;x++){vec2 u=vUV+(vec2(x,y)+.5)*px;float k=exp(-abs(dep(uD,u)-d0)*(7./(1.+d0*.25)))+1e-4;s+=texture(uT,u).r*k;w+=k;}fragColor=vec4(s/w);}`;
// volumetric mist: ray-march a ground-hugging slab of world-anchored noise, lit by the lanterns (half resolution, joined to the picture by depth)
const MFS=`precision highp float;in vec2 vUV;uniform sampler2D uD,uNz;uniform mat4 uIVP;uniform vec3 uCam,uMistC;uniform float uTime,uDen,uTop,uSteps,uFlash,uMaxD;uniform vec2 uWind;uniform vec4 uL[${NL}];uniform vec3 uLC[${NL}];out vec4 fragColor;
${UND}
float hash(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){vec4 a=uIVP*vec4(vUV*2.-1.,1.,1.);vec3 dir=normalize(a.xyz/a.w-uCam);float d=dep(uD,vUV);if(d<=0.)d=320.;
 float t0=0.,t1=min(d,uMaxD);float yb=-.6;
 if(abs(dir.y)>1e-4){float ta=(yb-uCam.y)/dir.y,tb=(uTop-uCam.y)/dir.y;t0=max(t0,min(ta,tb));t1=min(t1,max(ta,tb));}else if(uCam.y>uTop||uCam.y<yb){fragColor=vec4(0.);return;}
 if(t1<=t0){fragColor=vec4(0.);return;}
 float st=(t1-t0)/uSteps,j=fract(hash(gl_FragCoord.xy)+fract(uTime*7.1)*.0);vec3 acc=vec3(0.);float T=1.;
 for(int i=0;i<20;i++){if(float(i)>=uSteps)break;float t=t0+(float(i)+j)*st;vec3 p=uCam+dir*t;
  // domain warp: slow curls so the banks roll instead of sliding; the top surface billows
  vec2 wp=textureLod(uNz,p.xz*.0045+uWind*uTime*.0025,0.).gb-.5;vec2 pq=p.xz+wp*14.;
  float n1=textureLod(uNz,pq*.013+uWind*uTime*.006,0.).r,n2=textureLod(uNz,pq*.041+vec2(p.y*.05)-uWind*uTime*.013,0.).g,n3=textureLod(uNz,pq*.11+uWind*uTime*.03,0.).b;
  float top=uTop+(n1-.5)*uTop*.45;float h=clamp(1.-(p.y-yb)/(top-yb),0.,1.);
  float den=max(0.,n1*.95+n2*.55+n3*.25-.62)*h*h*uDen;
  if(den>.0005){vec3 lc=uMistC*(1.+uFlash*2.5)*mix(1.08,.72,h*n2);   // denser, lower parts of a bank sit in their own shade
   for(int k=0;k<${NL};k++){vec3 q=uL[k].xyz-p;float r=uL[k].w*.6;float dd=dot(q,q)/(r*r);if(dd>1.6)continue;
    float ph=.55+1.5*pow(max(dot(dir,normalize(q)),0.),6.);   // forward scatter: haloes around lamps and flames seen through the fog
    lc+=uLC[k]*.42*ph*exp(-dd*3.2);}lc=lc/(1.+dot(lc,vec3(.2)));
   float al=1.-exp(-den*st);acc+=T*al*lc;T*=1.-al;if(T<.03)break;}}
 fragColor=vec4(acc,1.-T);}`;
// night sky: a gradient out of the fog, two sheets of torn cloud and the moon behind them
const YFS=`precision highp float;in vec2 vUV;uniform sampler2D uNz;uniform mat4 uIVP;uniform vec3 uCam,uFog,uSkyT;uniform vec4 uMoon;uniform float uTime,uFlash,uCl;uniform vec2 uWind;out vec4 fragColor;
void main(){vec4 a=uIVP*vec4(vUV*2.-1.,1.,1.);vec3 d=normalize(a.xyz/a.w-uCam);float y=max(d.y,0.);vec3 c=mix(uFog,uSkyT,smoothstep(.02,.55,y));
 vec2 p=d.xz/(y+.12)*.09;float n1=texture(uNz,p*.55+uWind*uTime*.0011).r,n2=texture(uNz,p*1.7-uWind*uTime*.0017+n1*.12).g,n3=texture(uNz,p*4.1+n2*.1).b,cl=smoothstep(.42,.86,n1*.62+n2*.34+n3*.12)*uCl;
 float m=max(dot(d,uMoon.xyz),0.),halo=pow(m,14.)*.3+pow(m,160.)*.55,disc=smoothstep(.99905,.99935,m);float thin=1.-cl;
 c=mix(c,uFog*(.42+.5*n2)+uSkyT*.4+vec3(.5,.62,.66)*halo*.9,cl*smoothstep(.03,.3,y));c+=vec3(.55,.68,.72)*uMoon.w*(halo*(.35+thin*.65)+disc*thin*thin*1.6*(.8+.3*n3))*smoothstep(.03,.2,y);
 vec2 q=floor(d.xz/(y+.3)*260.);float s=fract(sin(dot(q,vec2(12.9898,78.233)))*43758.5453);c+=vec3(.7,.8,.85)*step(.9975,s)*thin*thin*smoothstep(.25,.7,y)*.35*uMoon.w;
 fragColor=vec4(c*(1.+uFlash*(.8+cl*2.)),1.);}`;
// bloom: bright parts, halved and blurred three times, then added back up
const BFS=`precision highp float;in vec2 vUV;uniform sampler2D uT;uniform vec2 uRes;uniform float uTh;out vec4 fragColor;
void main(){vec2 p=1./uRes;vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(i&1,i>>1)*2.-1.;c+=min(texture(uT,vUV+o*p).rgb,vec3(6.));}c*=.25;if(uTh>0.){float l=max(c.r,max(c.g,c.b));c*=smoothstep(uTh,uTh+.55,l);}fragColor=vec4(c,1.);}`;
const UFS=`precision highp float;in vec2 vUV;uniform sampler2D uT;uniform vec2 uRes;out vec4 fragColor;
void main(){vec2 p=1./uRes;vec3 c=texture(uT,vUV).rgb*4.;for(int i=0;i<4;i++){float a=float(i)*1.5708;c+=texture(uT,vUV+vec2(cos(a),sin(a))*p*1.6).rgb*2.;c+=texture(uT,vUV+vec2(cos(a+.785),sin(a+.785))*p*1.6).rgb;}fragColor=vec4(c/16.,1.);}`;
// the last step: mist joined by depth, bloom, filmic shoulder, colour grade, vignette, grain
const CFS=`precision highp float;in vec2 vUV;uniform sampler2D uT,uMi,uD,uBl;uniform vec2 uRes,uHr;uniform vec4 uGr;uniform vec3 uK;uniform float uTime;out vec4 fragColor;
${UND}
void main(){vec4 s=texture(uT,vUV);vec3 c=s.rgb;
 if(uK.x>.5){vec4 m;if(uK.x>1.5){float d0=s.a*320.;vec2 q=vUV*uHr-.5,b=floor(q),f=q-b;float w=0.;m=vec4(0.);for(int i=0;i<4;i++){vec2 o=vec2(i&1,i>>1),u=(b+o+.5)/uHr;float k=mix(1.-f.x,f.x,o.x)*mix(1.-f.y,f.y,o.y)*exp(-abs(min(dep(uD,u),90.)-min(d0,90.))*.9)+1e-4;m+=texture(uMi,u)*k;w+=k;}m/=w;}else m=texture(uMi,vUV);c=c*(1.-m.a)+m.rgb;}
 if(uK.y>0.)c+=texture(uBl,vUV).rgb*uK.y;
 c*=uGr.w;c=mix(c,.55+.45*(1.-exp(-(c-.55)/.45)),step(.55,c));float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,uGr.x);c=mix(c,c*c*(3.-2.*c),uGr.y);
 c*=mix(vec3(.93,1.,1.05),vec3(1.05,1.,.93),smoothstep(.04,.5,l));vec2 v=vUV-.5;c*=1.-uGr.z*smoothstep(.12,.62,dot(v,v)*1.5);
 float g=fract(sin(dot(gl_FragCoord.xy+fract(uTime)*61.,vec2(12.9898,78.233)))*43758.5453)-.5;c+=g*uK.z*(1.-l*.7);fragColor=vec4(c,1.);}`;
// particles: soft points, streaks and additive ribbons
const PVS=`layout(location=0) in vec3 aP;layout(location=1) in vec4 aC;layout(location=2) in float aS;uniform mat4 uVP;uniform vec3 uCam,uFog;uniform float uFogD,uPx;out vec4 vC;
void main(){gl_Position=uVP*vec4(aP,1.);gl_PointSize=max(1.,aS*uPx/max(gl_Position.w,.1));float d=distance(aP,uCam)*uFogD;vC=vec4(mix(aC.rgb,uFog,(1.-exp(-d*d))*.8),aC.a);}`;
const PFS=`precision mediump float;in vec4 vC;uniform float uPt;out vec4 fragColor;void main(){float a=vC.a;if(uPt>.5){vec2 c=gl_PointCoord-.5;float r=dot(c,c)*4.;if(r>1.)discard;a*=(1.-r)*(1.-r)*1.25;}fragColor=vec4(vC.rgb*a,a);}`;
// ---- relief maps, drawn once by the GPU into a texture array: rg = slope, b = height, a = mask of the second tone. All of them tile.
const TFS=`precision highp float;precision highp int;in vec2 vUV;uniform int uLy;uniform float uPxl;out vec4 fragColor;
float hs(vec3 p){p=fract(p*vec3(.1031,.1130,.0973));p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec2 u,vec2 P,float s){u*=P;vec2 i=floor(u),f=fract(u);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(hs(vec3(mod(i,P),s)),hs(vec3(mod(i+vec2(1.,0.),P),s)),f.x),mix(hs(vec3(mod(i+vec2(0.,1.),P),s)),hs(vec3(mod(i+1.,P),s)),f.x),f.y);}
float fb(vec2 u,vec2 P,float s){float a=.5,r=0.;for(int i=0;i<5;i++){r+=a*vn(u,P,s+float(i)*7.);P*=2.;a*=.5;}return r/.97;}
float fb2(vec2 u,vec2 P,float s){return vn(u,P,s)*.62+vn(u,P*2.,s+3.)*.38;}
vec3 vo(vec2 u,vec2 P,float s){u*=P;vec2 i=floor(u),f=fract(u);float a=9.,b=9.,id=0.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 o=vec2(x,y),c=mod(i+o,P);vec2 r=o+vec2(hs(vec3(c,s)),hs(vec3(c,s+9.)))*.86+.07-f;float d=dot(r,r);if(d<a){b=a;a=d;id=hs(vec3(c,s+4.));}else if(d<b)b=d;}return vec3(sqrt(a),sqrt(b),id);}
float rdg(float x){return 1.-abs(x*2.-1.);}
vec2 H(vec2 u){float s=float(uLy)*11.+3.;
 if(uLy==1||uLy==2){float w=fb(u,vec2(2.,5.),s);vec3 kn=vo(u+vec2(0.,.02*w),vec2(2.,5.),s+40.);float kk=kn.z>.62?exp(-kn.x*kn.x*26.):0.;
  float y=u.y+(w-.5)*.032+kk*.016;float ring=sin((y*13.+w*1.4)*6.2832)*.5+.5;ring=pow(ring,2.);float fib=fb2(vec2(u.x,y),vec2(2.,120.),s+1.)*.6+fb2(vec2(u.x,y),vec2(3.,46.),s+2.)*.4;
  float cr=smoothstep(.71,.8,vn(vec2(u.x,y),vec2(2.,40.),s+5.))*smoothstep(.45,.6,vn(u,vec2(2.,4.),s+6.));float h=.36+.34*fib+.12*ring-.3*cr-.2*smoothstep(.55,1.,kk);
  if(uLy==1)return vec2(h,clamp(smoothstep(.45,.9,fb2(u,vec2(2.,6.),s+7.))*.7+kk*.8+cr*.6,0.,1.));
  float pe=smoothstep(.62,.66,fb(u,vec2(3.,11.),s+8.)*.8+fib*.24);float br=vn(u,vec2(5.,160.),s+9.);return vec2(mix(.7+br*.06-cr*.12,h*.72,pe),pe);}
 if(uLy==3){float a=fb(u,vec2(5.),s),b=fb(u,vec2(22.),s+1.);vec3 c=vo(u+(vec2(a,b)-.5)*.09,vec2(4.),s+2.);float ck=(1.-smoothstep(.0,.045,c.y-c.x))*smoothstep(.48,.62,fb(u,vec2(3.),s+3.)),pit=1.-smoothstep(.08,.24,vo(u,vec2(26.),s+4.).x);
  float ch=floor(a*7.)/7.;return vec2(.22+.36*a+.3*b+.14*ch-.3*ck-.13*pit*step(.45,a),clamp(smoothstep(.52,.74,fb(u,vec2(4.),s+6.))*.9+ck*.5,0.,1.));}
 if(uLy==4){float a=fb(u,vec2(6.),s),t=fb(u+vec2(a*.12,0.),vec2(9.,22.),s+1.);vec3 c=vo(u+(vec2(a,t)-.5)*.16,vec2(3.),s+2.);float ck=(1.-smoothstep(0.,.02,c.y-c.x))*smoothstep(.5,.6,fb(u,vec2(3.),s+3.));
  return vec2(.5+.22*(a-.5)+.3*(t-.5)+.1*(vn(u,vec2(120.),s+4.)-.5)-.4*ck,clamp(smoothstep(.5,.85,fb(u,vec2(9.,2.),s+5.))*.75+ck,0.,1.));}
 if(uLy==5){float a=fb(u,vec2(6.),s),sc=smoothstep(.8,.92,vn(u,vec2(3.,150.),s+1.))+smoothstep(.84,.95,vn(u,vec2(130.,4.),s+2.))*.7,d=vn(u,vec2(9.),s+3.);float ru=smoothstep(.54,.68,fb(u,vec2(6.),s+4.)*.8+fb(u,vec2(30.),s+5.)*.24);
  return vec2(.5+.25*(a-.5)+.12*(d-.5)-.14*sc+ru*.12*(vn(u,vec2(60.),s+6.)-.2),ru);}
 if(uLy==6){float a=fb(u,vec2(9.),s),b=fb(u,vec2(34.),s+1.);float pit=1.-smoothstep(.1,.42,vo(u,vec2(18.),s+2.).x);return vec2(.3+.34*a+.36*b-.3*pit*step(.5,a),smoothstep(.42,.7,b*.5+a*.5));}
 if(uLy==7){vec2 N=vec2(56.),q=u*N;float ck=mod(floor(q.x)+floor(q.y),2.);vec2 f=fract(q)-.5;float th=ck>.5?(1.-f.y*f.y*4.)*(.72+.28*cos(f.x*3.14)):(1.-f.x*f.x*4.)*(.72+.28*cos(f.y*3.14));float wr=fb(u+vec2(0.,.05*vn(u,vec2(3.),s)),vec2(3.,5.),s+1.);
  return vec2(.12+.2*th+.62*rdg(wr)*.75,smoothstep(.5,.8,fb(u,vec2(5.),s+3.)));}
 if(uLy==8){vec3 c=vo(u+(fb(u,vec2(8.),s)-.5)*.02,vec2(30.),s);float cr=rdg(fb(u,vec2(5.),s+2.));return vec2(.35+.35*smoothstep(0.,.35,c.y-c.x)-.3*smoothstep(.86,1.,cr)+.15*fb(u,vec2(7.),s+3.),smoothstep(.52,.8,fb(u,vec2(6.),s+4.)));}
 if(uLy==9){vec3 c=vo(u,vec2(48.),s);float a=fb(u,vec2(6.),s+1.),fi=rdg(fb(u,vec2(14.,20.),s+2.));return vec2(.42+.2*smoothstep(0.,.3,c.y-c.x)+.25*a-.12*smoothstep(.8,1.,fi)-.12*(1.-smoothstep(.0,.14,vo(u,vec2(30.),s+5.).x)),smoothstep(.45,.8,a));}
 if(uLy==10){float w=fb(u,vec2(2.,4.),s);vec2 q=vec2(u.x,u.y+(w-.5)*.05);return vec2(.15+.45*fb2(q,vec2(2.,90.),s+1.)+.4*vn(q,vec2(2.,22.),s+2.),smoothstep(.5,.9,vn(q,vec2(2.,40.),s+3.)));}
 if(uLy==11){float w=fb(u,vec2(3.,6.),s);vec3 c=vo(vec2(u.x,u.y+(w-.5)*.12),vec2(4.,15.),s+1.);float e=smoothstep(.02,.4,c.y-c.x);return vec2(.05+.55*e+.32*fb(u,vec2(7.,40.),s+2.)*e+.08*w,clamp(smoothstep(.5,.75,fb(u,vec2(3.),s+3.))*e,0.,1.));}
 if(uLy==12){float a=fb(u,vec2(5.,3.),s),st=floor((a+.06*vn(u,vec2(20.),s+1.))*9.)/9.,ln=fb2(u,vec2(6.,64.),s+2.);vec3 c=vo(u,vec2(11.),s+4.);return vec2(.2+.42*st+.22*ln+.12*vn(u,vec2(70.),s+3.),(1.-smoothstep(.2,.34,c.x+.12*vn(u,vec2(40.),s+5.)))*step(.62,c.z));}
 if(uLy==13){vec2 P=vec2(4.,12.),q=u*P;float r=floor(q.y);q.x+=mod(r,2.)*.5;vec2 id=vec2(mod(floor(q.x),4.),mod(r,12.)),f=fract(q);float jx=(vn(u,vec2(40.),s)-.5)*.05;vec2 e=min(f,1.-f)*vec2(1./4.,1./12.);float m=smoothstep(.005,.013,min(e.x,e.y)+jx*.12);
  float k=hs(vec3(id,s+2.));return vec2(m*(.5+.2*k+.24*fb(u,vec2(24.),s+3.))+(1.-m)*.12*vn(u,vec2(80.),s),1.-m);}
 if(uLy==14){vec3 c=vo(u,vec2(15.),s),d=vo(u+.37,vec2(38.),s+3.);float p1=c.z>.55?1.-smoothstep(.05,.42+.15*c.z,c.x):0.,p2=1.-smoothstep(.1,.5,d.x);return vec2(.16+.5*p1*(.7+.5*c.z)+.24*p2+.2*fb(u,vec2(9.),s+5.),clamp(p1*1.6*step(.7,c.z)+p2*step(.8,d.z),0.,1.));}
 if(uLy==15){vec3 c=vo(u+(vec2(fb(u,vec2(4.),s),fb(u,vec2(4.),s+1.))-.5)*.1,vec2(13.),s+2.),d=vo(u,vec2(34.),s+3.);float e=smoothstep(0.,.32,c.y-c.x);return vec2(.1+.46*e*(1.-.45*c.x)+.2*smoothstep(0.,.3,d.y-d.x)+.16*fb(u,vec2(6.),s+4.),(1.-e)*.8+.3*smoothstep(.5,.8,fb(u,vec2(5.),s+6.)));}
 if(uLy==16){float a=fb(u,vec2(4.),s),b=rdg(fb2(u+(a-.5)*.12,vec2(7.),s+1.)),c=rdg(fb2(u.yx+(a-.5)*.1,vec2(13.),s+2.));return vec2(.25+.28*a+.26*b*b+.2*c*c,b);}
 if(uLy==17){float a=fb(u,vec2(7.),s),b=fb(u,vec2(30.),s+1.);float bl=0.;for(int i=0;i<3;i++){float t=float(i)*1.05+.3;vec2 k=floor(vec2(cos(t),sin(t))*3.+.5);float ph=dot(u,k);bl=max(bl,vn(vec2(ph,dot(u,vec2(-k.y,k.x))),vec2(9.,64.),s+3.+float(i))*vn(u,vec2(11.),s+8.+float(i)));}return vec2(.12+.32*a+.26*b+.42*bl*bl*1.6,smoothstep(.45,.7,a));}
 if(uLy==18){vec3 c=vo(u,vec2(9.),s);float e=smoothstep(.02,.24,c.y-c.x);return vec2(.1+e*(.55-.35*c.x*c.x+.2*c.z)+.14*fb(u,vec2(26.),s+2.),1.-e);}
 float a=fb(u,vec2(5.),s);return vec2(.5+.4*(a-.5)+.16*(vn(u,vec2(70.),s+1.)-.5)+.1*(fb(u,vec2(20.),s+2.)-.5),smoothstep(.5,.82,fb(u,vec2(4.),s+3.)));}
void main(){vec2 u=vUV,e=vec2(uPxl,0.);vec2 h=H(u);float dx=H(u+e.xy).x-H(u-e.xy).x,dy=H(u+e.yx).x-H(u-e.yx).x;vec2 g=vec2(dx,dy)/(2.*uPxl)*.034;g/=1.+length(g)*.7;fragColor=vec4(clamp(g+.5,0.,1.),clamp(h.x,0.,1.),clamp(h.y,0.,1.));}`;
function sh(t,s){const o=gl.createShader(t),d=s.startsWith('#define SKIN\n');gl.shaderSource(o,'#version 300 es\n'+(d?'#define SKIN\n'+s.slice(13):s));gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;}
function program(vs,fs){const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,vs));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,fs));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
  const U={};const nu=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);for(let i=0;i<nu;i++){const n=gl.getActiveUniform(p,i).name.replace(/\[0\]$/,'');U[n]=gl.getUniformLocation(p,n);}return{p,U};}
const PM=program(VS,FS),PD=program(DVS,DFS),PMS=program('#define SKIN\n'+VS,FS),PDS=program('#define SKIN\n'+DVS,DFS),PSH=program(DVS,SFS),PSS=program('#define SKIN\n'+DVS,SFS),PMI=program(QVS,MFS),PP=program(PVS,PFS),PAO=program(QVS,AFS),PAB=program(QVS,ABS_),PSK=program(QVS,YFS),PBD=program(QVS,BFS),PBU=program(QVS,UFS),PCO=program(QVS,CFS);
for(const P of[PM,PMS]){gl.useProgram(P.p);[['uNz',0],['uMx',1],['uAO',2],['uS0',3],['uS1',4],['uS2',5]].forEach(([n,i])=>P.U[n]&&gl.uniform1i(P.U[n],i));gl.uniform4fv(P.U.uMT,MTAB);}
for(const[P,l]of[[PMI,{uD:0,uNz:1}],[PAO,{uD:0}],[PAB,{uT:0,uD:1}],[PSK,{uNz:0}],[PBD,{uT:0}],[PBU,{uT:0}],[PCO,{uT:0,uMi:1,uD:2,uBl:3}]]){gl.useProgram(P.p);for(const k in l)if(P.U[k])gl.uniform1i(P.U[k],l[k]);}
// tileable noise texture: R/G/B = fbm at three scales, A = cellular (scales / cobbles)
const NZ=(()=>{const S=256,d=new Uint8Array(S*S*4);let s2=7;const r=()=>{s2=(s2*16807)%2147483647;return(s2-1)/2147483646;};
  const lat=P=>{const L=new Float32Array(P*P);for(let i=0;i<L.length;i++)L[i]=r();return L;};
  function vn(L,P,x,y){const xi=floor(x),yi=floor(y),xf=x-xi,yf=y-yi,u=xf*xf*(3-2*xf),v=yf*yf*(3-2*yf),g=(i,j)=>L[((j%P+P)%P)*P+((i%P+P)%P)];return lerp(lerp(g(xi,yi),g(xi+1,yi),u),lerp(g(xi,yi+1),g(xi+1,yi+1),u),v);}
  const fb=(base)=>{const Ls=[1,2,4,8].map(k=>lat(base*k));return(x,y)=>{let a=0,w=.5,t=0;for(let o=0;o<4;o++){a+=w*vn(Ls[o],base<<o,x*(base<<o),y*(base<<o));t+=w;w*=.5;}return a/t;};};
  const f1=fb(4),f2=fb(8),f3=fb(16);const CP=24,pts=[];for(let i=0;i<CP;i++)for(let j=0;j<CP;j++)pts.push([(i+r())/CP,(j+r())/CP]);
  for(let y=0;y<S;y++)for(let x=0;x<S;x++){const u=x/S,v=y/S,k=(y*S+x)*4;const c=n=>clamp((n-.5)*1.9+.5,0,1)*255;d[k]=c(f1(u,v));d[k+1]=c(f2(u,v));d[k+2]=c(f3(u,v));
    const ci=floor(u*CP),cj=floor(v*CP);let best=9;for(let dj=-1;dj<=1;dj++)for(let di=-1;di<=1;di++){const ii=(ci+di+CP)%CP,jj=(cj+dj+CP)%CP,p=pts[ii*CP+jj];let dx=p[0]+(ci+di-ii)/CP-u,dy=p[1]+(cj+dj-jj)/CP-v;if(ci+di<0)dx=p[0]-1-u;if(ci+di>=CP)dx=p[0]+1-u;if(cj+dj<0)dy=p[1]-1-v;if(cj+dj>=CP)dy=p[1]+1-v;best=min(best,dx*dx+dy*dy);}
    d[k+3]=clamp(sqrt(best)*CP*1.4,0,1)*255;}
  const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,S,S,0,gl.RGBA,gl.UNSIGNED_BYTE,d);gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.REPEAT);return t;})();
const QB=gl.createBuffer(),QV=gl.createVertexArray();gl.bindVertexArray(QV);gl.bindBuffer(gl.ARRAY_BUFFER,QB);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);gl.bindVertexArray(null);
const quad=()=>{gl.bindVertexArray(QV);gl.drawArrays(gl.TRIANGLES,0,3);};
const texP=(t,min_,mag,wrap)=>{gl.texParameteri(t,gl.TEXTURE_MIN_FILTER,min_);gl.texParameteri(t,gl.TEXTURE_MAG_FILTER,mag);gl.texParameteri(t,gl.TEXTURE_WRAP_S,wrap);gl.texParameteri(t,gl.TEXTURE_WRAP_T,wrap);};
// relief maps of all materials (see TFS)
const MX=(()=>{const S=matchMedia('(pointer:coarse)').matches?256:512,A=gl.TEXTURE_2D_ARRAY,t=gl.createTexture(),fb=gl.createFramebuffer(),P=program(QVS,TFS);gl.bindTexture(A,t);gl.texStorage3D(A,floor(Math.log2(S))+1,gl.RGBA8,S,S,NLY);
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,S,S);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.useProgram(P.p);gl.uniform1f(P.U.uPxl,1/512);for(let i=0;i<NLY;i++){gl.framebufferTextureLayer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,t,0,i);gl.uniform1i(P.U.uLy,i);quad();}
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.deleteFramebuffer(fb);gl.deleteProgram(P.p);gl.generateMipmap(A);texP(A,gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR,gl.REPEAT);
  const an=gl.getExtension('EXT_texture_filter_anisotropic');if(an)gl.texParameterf(A,an.TEXTURE_MAX_ANISOTROPY_EXT,4);return t;})();
// --- render targets. Everything is allocated on resize or on a change of quality
const tgt=(w,h,fmt,lin)=>{const t=gl.createTexture(),f=gl.createFramebuffer();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,fmt,w,h);texP(gl.TEXTURE_2D,lin?gl.LINEAR:gl.NEAREST,lin?gl.LINEAR:gl.NEAREST,gl.CLAMP_TO_EDGE);gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);return{t,f,w,h};};
const tgtDel=q=>{if(!q)return;gl.deleteTexture(q.t);gl.deleteFramebuffer(q.f);if(q.rb)gl.deleteRenderbuffer(q.rb);if(q.r2)gl.deleteRenderbuffer(q.r2);};
const DF={fb:null,w:0,h:0,ok:false};
function depthFB(w,h){if(DF.w===w&&DF.h===h)return;DF.w=w;DF.h=h;for(const k of['d','ao','ao2','mi'])tgtDel(DF[k]);
  DF.d=tgt(w,h,gl.RGBA8);DF.d.rb=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,DF.d.rb);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,DF.d.rb);
  DF.ok=gl.checkFramebufferStatus(gl.FRAMEBUFFER)===gl.FRAMEBUFFER_COMPLETE;DF.fb=DF.d.f;DF.ao=tgt(w,h,gl.R8,1);DF.ao2=tgt(w,h,gl.R8,1);DF.mi=tgt(w,h,HDR?gl.RGBA16F:gl.RGBA8,1);gl.bindFramebuffer(gl.FRAMEBUFFER,null);}
const SF={w:0,h:0,s:-1};
function sceneFB(w,h,sm){if(SF.w===w&&SF.h===h&&SF.s===sm)return;SF.w=w;SF.h=h;SF.s=sm;tgtDel(SF.ms);tgtDel(SF.c);(SF.bl||[]).forEach(tgtDel);const fmt=HDR?gl.RGBA16F:gl.RGBA8;SF.c=tgt(w,h,fmt,1);const f=gl.createFramebuffer(),rb=gl.createRenderbuffer(),r2=gl.createRenderbuffer(),n=min(sm,gl.getInternalformatParameter(gl.RENDERBUFFER,fmt,gl.SAMPLES)[0]||0);
  gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.bindRenderbuffer(gl.RENDERBUFFER,rb);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,n,fmt,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.RENDERBUFFER,rb);gl.bindRenderbuffer(gl.RENDERBUFFER,r2);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,n,gl.DEPTH_COMPONENT24,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,r2);
  SF.ms={f,rb,r2};SF.ok=gl.checkFramebufferStatus(gl.FRAMEBUFFER)===gl.FRAMEBUFFER_COMPLETE;SF.bl=[];for(let i=1;i<=3;i++)SF.bl.push(tgt(max(1,w>>(i+1)),max(1,h>>(i+1)),fmt,1));gl.bindFramebuffer(gl.FRAMEBUFFER,null);}
// shadow maps: 0 the moon, 1–2 the nearest strong lamps
const SH=[{},{},{}];
gl.vertexAttrib4f(10,1,0,1,1);   // no copies: z marks a mesh drawn once
function shadowTex(q,s){if(q.s===s)return;q.s=s;if(q.t){gl.deleteTexture(q.t);gl.deleteFramebuffer(q.f);}q.t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,q.t);gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,s,s);texP(gl.TEXTURE_2D,gl.LINEAR,gl.LINEAR,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);q.f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,q.f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,q.t,0);gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);gl.bindFramebuffer(gl.FRAMEBUFFER,null);}
SH.forEach(q=>shadowTex(q,16));
// smooth shading: corners that share a position average their face normals weighted by face area, unless the faces meet at a hard edge (> ~48°),
// so rounded shapes read as smooth surfaces, flat walls stay flat and a narrow bevel carries the highlight between them
function smoothNormals(g){const cs=g.cs||.67,v=g.v,B=g.b,nv=g.n/VST,qx=new Int32Array(nv),qy=new Int32Array(nv),qz=new Int32Array(nv),ar=new Float32Array(nv);if(!nv)return;let hs=1024;while(hs<nv)hs*=2;const head=new Int32Array(hs).fill(-1),next=new Int32Array(nv);
  for(let t=0;t+2<nv;t+=3){const a=t*VST,b=a+VST,c=b+VST,ux=v[b]-v[a],uy=v[b+1]-v[a+1],uz=v[b+2]-v[a+2],wx=v[c]-v[a],wy=v[c+1]-v[a+1],wz=v[c+2]-v[a+2];ar[t]=ar[t+1]=ar[t+2]=hypot(uy*wz-uz*wy,uz*wx-ux*wz,ux*wy-uy*wx)+1e-9;}
  for(let i=0;i<nv;i++){const o=i*VST;qx[i]=Math.round(v[o]*500);qy[i]=Math.round(v[o+1]*500);qz[i]=Math.round(v[o+2]*500);const h=((qx[i]*73856093^qy[i]*19349663^qz[i]*83492791)>>>0)&(hs-1);next[i]=head[h];head[h]=i;}
  const out=new Int8Array(nv*3),c2=cs*127*127;
  for(let i=0;i<nv;i++){const o=i*28+12,nx=B[o],ny=B[o+1],nz=B[o+2],h=((qx[i]*73856093^qy[i]*19349663^qz[i]*83492791)>>>0)&(hs-1);let sx=0,sy=0,sz=0;
    for(let j=head[h];j>=0;j=next[j]){if(qx[j]!==qx[i]||qy[j]!==qy[i]||qz[j]!==qz[i])continue;const p=j*28+12;if(nx*B[p]+ny*B[p+1]+nz*B[p+2]<c2)continue;const w=ar[j];sx+=B[p]*w;sy+=B[p+1]*w;sz+=B[p+2]*w;}
    const l=hypot(sx,sy,sz)||1;out[i*3]=Math.round(sx/l*127);out[i*3+1]=Math.round(sy/l*127);out[i*3+2]=Math.round(sz/l*127);}
  for(let i=0;i<nv;i++){const o=i*28+12;B[o]=out[i*3];B[o+1]=out[i*3+1];B[o+2]=out[i*3+2];}}
function vao(m){m.va=gl.createVertexArray();gl.bindVertexArray(m.va);gl.bindBuffer(gl.ARRAY_BUFFER,m.b);for(let i=0;i<5;i++)gl.enableVertexAttribArray(i);gl.vertexAttribPointer(0,3,gl.FLOAT,false,28,0);gl.vertexAttribPointer(1,4,gl.BYTE,true,28,12);gl.vertexAttribPointer(2,4,gl.UNSIGNED_BYTE,true,28,16);gl.vertexAttribPointer(3,4,gl.BYTE,true,28,20);gl.vertexAttribPointer(4,4,gl.BYTE,true,28,24);
  if(m.sk){gl.bindBuffer(gl.ARRAY_BUFFER,m.sk);gl.enableVertexAttribArray(5);gl.enableVertexAttribArray(6);gl.vertexAttribPointer(5,3,gl.FLOAT,false,24,0);gl.vertexAttribPointer(6,3,gl.FLOAT,false,24,12);}gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,m.ib);gl.bindVertexArray(null);return m;}
// loose triangles → distinct vertices + indices. sd: 6 more floats per corner (bones and weights), they must match too
function weld(g,sd){const n=g.n/VST,W=new Int32Array(g.buf,0,g.n),S6=sd&&new Int32Array(sd.buffer),ix=new Uint32Array(n);let hs=1024;while(hs<n*1.4)hs*=2;const T=new Int32Array(hs).fill(-1);let nu=0;
  for(let i=0;i<n;i++){const o=i*VST;let h=Math.imul(W[o],73856093)^Math.imul(W[o+1],19349663)^Math.imul(W[o+2],83492791)^Math.imul(W[o+3],1540483477)^Math.imul(W[o+4],668265263);h^=h>>>15;h&=hs-1;let j;
    while((j=T[h])>=0){const p=j*VST;let same=W[p]===W[o]&&W[p+1]===W[o+1]&&W[p+2]===W[o+2]&&W[p+3]===W[o+3]&&W[p+4]===W[o+4]&&W[p+5]===W[o+5]&&W[p+6]===W[o+6];if(same&&S6)for(let k=0;k<6;k++)if(S6[j*6+k]!==S6[i*6+k])same=false;if(same)break;h=h+1&hs-1;}
    if(j<0){j=nu++;T[h]=j;if(j!==i){W.copyWithin(j*VST,o,o+VST);if(S6)S6.copyWithin(j*6,i*6,i*6+6);}}ix[i]=j;}
  return{ix,nu};}
// Geo → GPU: one vertex buffer and one index buffer. The parts go up one by one, so the whole mesh is never copied in memory.
// cell > 0: the triangles of a big static mesh are sorted into square cells, and only the cells in view are drawn
function mesh(g,flat,cell,sd){if(!flat&&g.n&&!g.keep)smoothNormals(g);const w=weld(g,sd),inst=cell?copies(g,cell):null,PS=g.parts;let nu=w.nu,n=w.ix.length;for(const p of PS){p.C=corners(p.M,p.key);p.o=nu;nu+=p.C.vi.length;n+=p.C.ix.length;}
  const ix=nu<65536?new Uint16Array(n):new Uint32Array(n),lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9],grow=(v,m)=>{for(let i=0;i<m*VST;i+=VST)for(let k=0;k<3;k++){const q=v[i+k];if(q<lo[k])lo[k]=q;if(q>hi[k])hi[k]=q;}};
  const C=cell&&n?new Map():null,of=C&&new Int32Array(n/3);let o=0,ro=0;
  const put=(v,s,off,a,b,flip)=>{for(let i=a;i<b;i+=3){const A=s[i],B=s[i+(flip?2:1)],D=s[i+(flip?1:2)];
    if(C){const p=A*VST,q=B*VST,r=D*VST,k=floor((v[p]+v[q]+v[r])/3/cell)*4096+floor((v[p+2]+v[q+2]+v[r+2])/3/cell);let c=C.get(k);if(!c)C.set(k,c={n:0,lo:[1e9,1e9,1e9],hi:[-1e9,-1e9,-1e9]});c.n+=3;of[o/3]=k;for(const e of[p,q,r])for(let j=0;j<3;j++){const x=v[e+j];if(x<c.lo[j])c.lo[j]=x;if(x>c.hi[j])c.hi[j]=x;}}
    ix[o++]=A+off;ix[o++]=B+off;ix[o++]=D+off;}};
  const buf=(d,t)=>{const b=gl.createBuffer();gl.bindBuffer(t,b);gl.bufferData(t,d,gl.STATIC_DRAW);return b;};gl.bindVertexArray(null);
  const b=buf(nu*28,gl.ARRAY_BUFFER);if(w.nu)gl.bufferSubData(gl.ARRAY_BUFFER,0,g.v.subarray(0,w.nu*VST));grow(g.v,w.nu);
  for(const p of PS){const v=stamp(p);gl.bufferSubData(gl.ARRAY_BUFFER,p.o*28,v);put(g.v,w.ix,0,ro,p.at);ro=p.at;put(v,p.C.ix,p.o,0,p.C.ix.length,mDet(p.m)<0);grow(v,p.C.vi.length);}put(g.v,w.ix,0,ro,w.ix.length);
  let ch=null,ib=ix;if(C){let k=0;ch=[...C.values()];for(const c of ch){c.o=c.w=k;k+=c.n;}ib=new ix.constructor(n);for(let t=0;t<n;t+=3){const c=C.get(of[t/3]);ib[c.w]=ix[t];ib[c.w+1]=ix[t+1];ib[c.w+2]=ix[t+2];c.w+=3;}}
  const m={b,n,nu,ty:ix.BYTES_PER_ELEMENT===2?gl.UNSIGNED_SHORT:gl.UNSIGNED_INT,by:ix.BYTES_PER_ELEMENT,ch,inst};
  if(sd)m.sk=buf(sd.subarray(0,w.nu*6),gl.ARRAY_BUFFER);m.ib=buf(ib,gl.ELEMENT_ARRAY_BUFFER);g.free();vao(m);
  if(inst)for(const q of inst){m.n+=q.m.n;for(const c of q.ch)for(let k=0;k<3;k++){lo[k]=min(lo[k],c.lo[k]);hi[k]=max(hi[k],c.hi[k]);}}m.n0=n;
  m.lo=lo;m.hi=hi;m.c=[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2];m.r=hypot(hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2])/2;return m;}
// models of a static mesh that repeat so often that a sample with a list of copies is much smaller; they are taken out of g.parts
const INS=14;   // floats per copy: 3 matrix rows, tint, seed
function copies(g,cell){const by=new Map();for(const p of g.parts){if(mDet(p.m)<=0)continue;const k=p.name+'|'+p.key+'|'+(p.opt.sway||0)+'|'+(p.opt.em??'')+'|'+(p.opt.pal?JSON.stringify(p.opt.pal):'');let L=by.get(k);if(!L)by.set(k,L=[]);L.push(p);}
  const out=[],cs=max(cell,24);for(const L of by.values()){const C=corners(L[0].M,L[0].key);if((L.length-1)*(C.vi.length*28+C.ix.length*4)<9e5)continue;
    const q=new Geo(0);q.parts.push(Object.assign({},L[0],{at:0,m:mT(0,0,0),s0:0,opt:Object.assign({},L[0].opt,{k:1})}));const m=mesh(q,true),K=p=>floor(p.m[12]/cs)*4096+floor(p.m[14]/cs);
    for(const p of L)p.out=true;L.sort((a,b)=>K(a)-K(b));const d=new Float32Array(L.length*INS),ch=[];let c=null;
    L.forEach((p,i)=>{const a=p.m,k=K(p);d.set([a[0],a[4],a[8],a[12],a[1],a[5],a[9],a[13],a[2],a[6],a[10],a[14],p.opt.k||1,p.s0],i*INS);if(!c||c.k!==k)ch.push(c={k,o:i,n:0,lo:[1e9,1e9,1e9],hi:[-1e9,-1e9,-1e9]});c.n++;
      for(let j=0;j<8;j++){const x=mP(a,[j&1?m.hi[0]:m.lo[0],j&2?m.hi[1]:m.lo[1],j&4?m.hi[2]:m.lo[2]]);for(let e=0;e<3;e++){c.lo[e]=min(c.lo[e],x[e]);c.hi[e]=max(c.hi[e],x[e]);}}});
    const b=gl.createBuffer();gl.bindVertexArray(m.va);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,d,gl.STATIC_DRAW);for(let i=7;i<11;i++){gl.enableVertexAttribArray(i);gl.vertexAttribDivisor(i,1);}gl.bindVertexArray(null);out.push({m,b,ch});}
  if(out.length)g.parts=g.parts.filter(p=>!p.out);return out.length?out:null;}
const R={items:[],lights:[],fog:[.075,.15,.165],fogD:1/30,fogMin:0,fogH:.15,focus:[0,0,0],amb:[.36,.47,.5],sunC:[.34,.42,.46],scale:1,outline:false,hatch:false,vp:null,w:1,h:1,
  t:0,wind:[1,.35],wave:0,flash:0,wet:0,rip:[0,0,0,0],rg:new Float32Array(32),fl:[0,0,0,1],mist:{on:true,den:1,top:3.4,col:[.32,.44,.45],steps:10,maxD:90},eye:[0,0,0],uw:0,
  // picture quality: sm MSAA samples, sh moon shadow map, ls lamp shadows, ao, bl bloom, det relief of materials; sky, grade [saturation, contrast, vignette, exposure]
  q:{sm:4,sh:2048,ls:2,ao:1,bl:1,det:1},sky:null,grade:[1.04,.16,.55,1.08],damp:0,sun:[-.4,.8,.45],puddle:1,stat:{draws:0,tris:0}};
const I4=mT(0,0,0);
// mat: 0 default, 1 ground, 2 water, 3 vegetation (sway), 5 creature skin
// fire is a card that turns to the eye about its own upward axis; the size and the lean come from the matrix it is drawn with
function fireM(a){const y=[a[4],a[5],a[6]],v=vSub(R.eye,[a[12],a[13],a[14]]);let x=[y[1]*v[2]-y[2]*v[1],y[2]*v[0]-y[0]*v[2],y[0]*v[1]-y[1]*v[0]];const l=hypot(x[0],x[1],x[2]);x=l>1e-4?vSc(x,1/l):[1,0,0];const s=hypot(a[0],a[1],a[2]),yl=hypot(y[0],y[1],y[2])||1;
  const z=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]];return new Float32Array([x[0]*s,x[1]*s,x[2]*s,0,y[0],y[1],y[2],0,z[0]/yl,z[1]/yl,z[2]/yl,0,a[12],a[13],a[14],1]);}
function draw(m,mat,out=.035,alpha=1,mode=0){if(!m)return;if(m.fire){mat=fireM(mat||I4);out=0;alpha=min(alpha,.99);mode=8;}R.items.push({m,mat:mat||I4,out,alpha,mode});if(m.sleeve)R.items.push({m:m.sleeve,mat:mat||I4,out:0,alpha:alpha*.42,mode});}
function light(x,y,z,r,c){R.lights.push([x,y,z,r,c[0],c[1],c[2]]);}
function resize(){const w=max(1,floor(innerWidth*R.scale)),h=max(1,floor(innerHeight*R.scale));if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;}R.w=w;R.h=h;const hc=$('hud2d');if(hc.width!==innerWidth||hc.height!==innerHeight){hc.width=innerWidth;hc.height=innerHeight;}}
function setCommon(U,vp){gl.uniformMatrix4fv(U.uVP,false,vp||R.vp);if(U.uTime)gl.uniform1f(U.uTime,R.t);if(U.uWave)gl.uniform1f(U.uWave,R.wave);if(U.uRip)gl.uniform4fv(U.uRip,R.rip);if(U.uWind)gl.uniform2fv(U.uWind,R.wind);if(U.uFl)gl.uniform4fv(U.uFl,R.fl);if(U.uRg)gl.uniform4fv(U.uRg,R.rg);if(U.uCam)gl.uniform3fv(U.uCam,R.eye);}
// view volume of a matrix: six planes, normals inwards
function planes(m){const o=[];for(const[i,s]of[[0,1],[0,-1],[1,1],[1,-1],[2,1],[2,-1]]){const a=m[3]+s*m[i],b=m[7]+s*m[4+i],c=m[11]+s*m[8+i],d=m[15]+s*m[12+i],l=hypot(a,b,c)||1;o.push([a/l,b/l,c/l,d/l]);}return o;}
const seeS=(P,x,y,z,r)=>{for(let i=0;i<6;i++){const p=P[i];if(p[0]*x+p[1]*y+p[2]*z+p[3]<-r)return false;}return true;};
const seeB=(P,lo,hi)=>{for(let i=0;i<6;i++){const p=P[i];if(p[0]*(p[0]>0?hi[0]:lo[0])+p[1]*(p[1]>0?hi[1]:lo[1])+p[2]*(p[2]>0?hi[2]:lo[2])+p[3]<0)return false;}return true;};
function itemBall(it){const m=it.m,t=it.mat,c=m.c;if(!c)return;it.x=t[0]*c[0]+t[4]*c[1]+t[8]*c[2]+t[12];it.y=t[1]*c[0]+t[5]*c[1]+t[9]*c[2]+t[13];it.z=t[2]*c[0]+t[6]*c[1]+t[10]*c[2]+t[14];it.r=m.r*sqrt(max(t[0]*t[0]+t[1]*t[1]+t[2]*t[2],t[4]*t[4]+t[5]*t[5]+t[6]*t[6],t[8]*t[8]+t[9]*t[9]+t[10]*t[10]))+(it.mode===2||it.mode===7?4:.1);}
function drawItem(it,P,far){const m=it.m,D=R.stat,f=R.focus,stat=it.mat===I4;
  if(!m.ch&&!m.inst){gl.bindVertexArray(m.va);gl.drawElements(gl.TRIANGLES,m.n,m.ty,0);D.draws++;D.tris+=m.n/3;return;}
  // neighbours in the buffer are merged into one call
  const runs=(ch,put)=>{let s=-1,e=0;for(const c of ch){let ok=!stat||seeB(P,c.lo,c.hi);if(ok&&far&&stat){const dx=max(c.lo[0]-f[0],0,f[0]-c.hi[0]),dz=max(c.lo[2]-f[2],0,f[2]-c.hi[2]);if(dx*dx+dz*dz>far*far)ok=false;}
    if(ok){if(e===c.o&&s>=0)e+=c.n;else{if(s>=0)put(s,e-s);s=c.o;e=c.o+c.n;}}}if(s>=0)put(s,e-s);};
  if(m.ch){gl.bindVertexArray(m.va);runs(m.ch,(s,n)=>{gl.drawElements(gl.TRIANGLES,n,m.ty,s*m.by);D.draws++;D.tris+=n/3;});}
  if(m.inst)for(const q of m.inst){let on=false;runs(q.ch,(s,n)=>{if(!on){on=true;gl.bindVertexArray(q.m.va);gl.bindBuffer(gl.ARRAY_BUFFER,q.b);}const o=s*INS*4,z=INS*4;gl.vertexAttribPointer(7,4,gl.FLOAT,false,z,o);gl.vertexAttribPointer(8,4,gl.FLOAT,false,z,o+16);gl.vertexAttribPointer(9,4,gl.FLOAT,false,z,o+32);gl.vertexAttribPointer(10,2,gl.FLOAT,false,z,o+48);
    gl.drawElementsInstanced(gl.TRIANGLES,q.m.n,q.m.ty,0,n);D.draws++;D.tris+=q.m.n/3*n;});}}
const seen=(it,P)=>it.m.sk||it.mode===2||it.r===undefined||seeS(P,it.x,it.y,it.z,it.r);
const L4=new Float32Array(NL*4),LC3=new Float32Array(NL*3);
const LSH=[{k:0},{k:0}];let lastT=0;
const mOrtho=(r,n,f)=>[1/r,0,0,0,0,1/r,0,0,0,0,-2/(f-n),0,0,0,-(f+n)/(f-n),1];
// which lamps cast shadows: the strongest near the hero; a lamp keeps its map until another is clearly stronger, and changes fade in
function pickLamps(dt){const f=R.focus,n=R.q.ls,C=[];for(let i=0;i<NL&&i<R.lights.length;i++){const l=R.lights[i];if(l[1]<1.25||l[3]<3.5||l.ns)continue;const d=hypot(l[0]-f[0],l[2]-f[2]),a=max(0,1-d/(l[3]*1.35));C.push({i,l,s:(l[4]+l[5]+l[6])*a*a});}
  for(const q of LSH){q.i=-1;if(q.p)for(const c of C)if(hypot(c.l[0]-q.p[0],c.l[1]-q.p[1],c.l[2]-q.p[2])<.7){c.s*=1.35;c.old=q;break;}}
  C.sort((a,b)=>b.s-a.s);const T=C.slice(0,n).filter(c=>c.s>.05);for(const c of T)if(c.old&&c.old.i<0){c.old.i=c.i;c.old.p=c.l;c.done=1;}
  for(const c of T)if(!c.done){const q=LSH.slice(0,n).find(q=>q.i<0);if(q){q.i=c.i;q.p=c.l;q.k=0;}}for(const q of LSH)if(q.i<0){q.k=0;q.p=null;}else q.k=min(1,q.k+dt*3);}
function shadowPass(q,size,vp,items,near){shadowTex(q,size);gl.bindFramebuffer(gl.FRAMEBUFFER,q.f);gl.viewport(0,0,size,size);gl.clear(gl.DEPTH_BUFFER_BIT);const P=planes(vp);
  for(const Pg of[PSH,PSS]){const sk=Pg===PSS;let on=false;for(const it of items){if(!it.m.sk===sk||!near&&it.mode===5&&!sk||!seen(it,P))continue;if(!on){on=true;gl.useProgram(Pg.p);setCommon(Pg.U,vp);gl.uniform1f(Pg.U.uMat,0);}if(sk)gl.uniform4fv(Pg.U.uB,it.m.bones);else lgU(Pg.U,it);gl.uniformMatrix4fv(Pg.U.uM,false,it.mat);drawItem(it,P,0);}}}
function render(eye,tgt,fov,up){
  resize();R.eye=eye;R.vp=mMul(mPersp(fov,R.w/R.h,R.near||.12,900),mLook(eye,tgt,up||[0,1,0]));R.stat.draws=R.stat.tris=0;const Q=R.q,dt=clamp(R.t-lastT,0,.1);lastT=R.t;
  const f=R.focus;R.lights.sort((a,b)=>(hypot(a[0]-f[0],a[2]-f[2])-a[3])-(hypot(b[0]-f[0],b[2]-f[2])-b[3]));
  const L=L4,LC=LC3;for(let i=0;i<NL&&i<R.lights.length;i++){const l=R.lights[i];for(let j=0;j<4;j++)L[i*4+j]=l[j];for(let j=0;j<3;j++)LC[i*3+j]=l[j+4];}
  for(let i=R.lights.length;i<NL;i++){LC.fill(0,i*3,i*3+3);L[i*4+1]=-999;L[i*4+3]=1;}
  const IT=R.items,V=planes(R.vp),far=R.fogD>0?3.1/R.fogD:0;for(const it of IT)itemBall(it);const solid=IT.filter(it=>it.alpha>=1&&it.mode!==2&&it.mode!==7),cast=solid.filter(it=>it.mode!==3&&it.mode!==1&&!it.nodepth&&!it.ns);
  gl.bindVertexArray(null);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.disable(gl.BLEND);gl.enable(gl.CULL_FACE);gl.cullFace(gl.BACK);
  // 0) shadow maps: the moon over ±26 m around the hero, the two nearest strong lamps looking down
  const SM=[I4,I4,I4],sk=[0,0,0,0],sun=vNorm(R.sun),big=Q.sh>0&&R.sunC[1]>.16&&!R.uw;gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.6,3);gl.disable(gl.CULL_FACE);
  if(big){const r=R.sunR||26,tx=2*r/Q.sh,bx=vNorm(vCross([0,1,0],sun)),by=vCross(sun,bx),dx=R.vp?vNorm([tgt[0]-eye[0],0,tgt[2]-eye[2]]):[0,0,0],c0=[f[0]+dx[0]*r*.45,f[1]||0,f[2]+dx[2]*r*.45],u=floor(vDot(c0,bx)/tx)*tx,v=floor(vDot(c0,by)/tx)*tx,w=vDot(c0,sun),c=vAdd(vAdd(vSc(bx,u),vSc(by,v)),vSc(sun,w));
    SM[0]=mMul(mOrtho(r,-70,70),mLook(c,vSub(c,sun),[0,1,0]));shadowPass(SH[0],Q.sh,SM[0],cast,0);sk[0]=1;}
  pickLamps(dt);LSH.forEach((q,i)=>{if(q.i<0||i>=Q.ls)return;const l=q.p,r=l[3];SM[i+1]=mMul(mPersp(2.5,1,.42,r+3),mLook([l[0],l[1],l[2]],[l[0],l[1]-1,l[2]+.001],[0,0,1]));shadowPass(SH[i+1],Q.sh>1500?1024:512,SM[i+1],cast,1);sk[i+1]=q.k;});
  gl.disable(gl.POLYGON_OFFSET_FILL);gl.enable(gl.CULL_FACE);
  const mist=R.mist.on&&R.mist.den>0,ao=Q.ao&&R.scale>.5,tx=(i,t,k)=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(k||gl.TEXTURE_2D,t);};
  const dw=max(1,floor(R.w/2)),dh=max(1,floor(R.h/2));depthFB(dw,dh);
  // 1) depth at half resolution, for the ambient occlusion and the mist
  if(mist||ao){gl.bindFramebuffer(gl.FRAMEBUFFER,DF.fb);gl.viewport(0,0,dw,dh);gl.clearColor(1,1,1,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    for(const P of[PD,PDS]){const s=P===PDS;gl.useProgram(P.p);setCommon(P.U);
      for(const it of IT)if(!it.m.sk===!s&&(it.alpha>=1||it.mode===7&&it.alpha>.9)&&it.mode!==3&&!it.nodepth&&seen(it,V)){if(s)gl.uniform4fv(P.U.uB,it.m.bones);else lgU(P.U,it);gl.uniformMatrix4fv(P.U.uM,false,it.mat);gl.uniform1f(P.U.uMat,it.mode);drawItem(it,V,far);}}
    gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);const iv=mInv(R.vp);
    if(ao){gl.bindFramebuffer(gl.FRAMEBUFFER,DF.ao.f);let U=PAO.U;gl.useProgram(PAO.p);tx(0,DF.d.t);gl.uniformMatrix4fv(U.uIVP,false,iv);gl.uniformMatrix4fv(U.uVP,false,R.vp);gl.uniform3fv(U.uCam,eye);gl.uniform2f(U.uRes,dw,dh);gl.uniform1f(U.uRad,R.aoR||.55);quad();
      gl.bindFramebuffer(gl.FRAMEBUFFER,DF.ao2.f);U=PAB.U;gl.useProgram(PAB.p);tx(0,DF.ao.t);tx(1,DF.d.t);gl.uniform2f(U.uRes,dw,dh);quad();}
    if(mist){gl.bindFramebuffer(gl.FRAMEBUFFER,DF.mi.f);const M=PMI.U;gl.useProgram(PMI.p);tx(0,DF.d.t);tx(1,NZ);gl.uniformMatrix4fv(M.uIVP,false,iv);gl.uniform3fv(M.uCam,eye);
      gl.uniform3fv(M.uMistC,R.mist.col);gl.uniform1f(M.uTime,R.t);gl.uniform1f(M.uDen,R.mist.den);gl.uniform1f(M.uTop,R.mist.top);gl.uniform1f(M.uSteps,R.mist.steps);gl.uniform1f(M.uFlash,R.flash);gl.uniform1f(M.uMaxD,R.mist.maxD);gl.uniform2fv(M.uWind,R.wind);
      gl.uniform4fv(M.uL,L);gl.uniform3fv(M.uLC,LC);quad();}
    gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);}
  // 2) main pass: the sky, static meshes, skinned ones
  sceneFB(R.w,R.h,R.scale<.5?0:Q.sm);gl.bindFramebuffer(gl.FRAMEBUFFER,SF.ms.f);gl.viewport(0,0,R.w,R.h);const fc=R.fog.map(c=>c*(1+R.flash*.8)),skT=R.sky?R.sky.top:R.fog;gl.clearColor(fc[0],fc[1],fc[2],1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  if(R.sky){const U=PSK.U;gl.disable(gl.DEPTH_TEST);gl.useProgram(PSK.p);tx(0,NZ);gl.uniformMatrix4fv(U.uIVP,false,mInv(R.vp));gl.uniform3fv(U.uCam,eye);gl.uniform3fv(U.uFog,R.fog);gl.uniform3fv(U.uSkyT,skT);const mo=vNorm(R.sky.moon||R.sun);gl.uniform4f(U.uMoon,mo[0],mo[1],mo[2],R.sky.m==null?1:R.sky.m);gl.uniform1f(U.uTime,R.t);gl.uniform1f(U.uFlash,R.flash);gl.uniform1f(U.uCl,R.sky.cl==null?1:R.sky.cl);gl.uniform2fv(U.uWind,R.wind);quad();gl.enable(gl.DEPTH_TEST);}
  tx(0,NZ);tx(1,MX,gl.TEXTURE_2D_ARRAY);tx(2,DF.ao2.t);SH.forEach((q,i)=>tx(3+i,q.t));
  const scene=P=>{gl.useProgram(P.p);const U=P.U;setCommon(U);gl.uniform4fv(U.uFl,[R.fl[0],R.fl[1],R.fl[2],R.flW??R.fl[3]]);
    gl.uniform3fv(U.uFog,R.fog);gl.uniform3fv(U.uAmb,R.amb);gl.uniform3fv(U.uSunD,sun);gl.uniform3fv(U.uSunC,R.sunC);gl.uniform3fv(U.uSkyT,skT);
    gl.uniform3fv(U.uFocus,R.focus);gl.uniform1f(U.uFogD,R.fogD);gl.uniform1f(U.uFogMin,R.fogMin);gl.uniform1f(U.uFogH,R.fogH);gl.uniform1f(U.uHatch,R.hatch?1:0);gl.uniform1f(U.uFlash,R.flash);gl.uniform1f(U.uWet,max(R.wet,R.damp));
    gl.uniform1f(U.uDet,ao?1:Q.det*.45);gl.uniform2f(U.uRes,R.w,R.h);gl.uniform4fv(U.uSk,sk);gl.uniform2i(U.uLs,sk[1]?LSH[0].i:-1,sk[2]?LSH[1].i:-1);gl.uniformMatrix4fv(U.uSM0,false,SM[0]);gl.uniformMatrix4fv(U.uSM1,false,SM[1]);gl.uniformMatrix4fv(U.uSM2,false,SM[2]);
    gl.uniform4fv(U.uL,L);gl.uniform3fv(U.uLC,LC);gl.uniform1f(U.uOut,0);gl.uniform1f(U.uAlpha,1);return U;};
  for(const P of[PMS,PM]){const s=P===PMS,its=IT.filter(it=>!it.m.sk===!s&&it.alpha>=1&&seen(it,V));if(!its.length&&s)continue;
    const U=scene(P),one=it=>{if(s)gl.uniform4fv(U.uB,it.m.bones);else lgU(U,it);gl.uniformMatrix4fv(U.uM,false,it.mat);gl.uniform1f(U.uMat,it.mode);drawItem(it,V,far);};
    for(const it of its){if(it.mode===3)gl.disable(gl.CULL_FACE);one(it);if(it.mode===3)gl.enable(gl.CULL_FACE);}
    if(R.outline){gl.cullFace(gl.FRONT);for(const it of its)if(it.out>0){gl.uniform1f(U.uOut,it.out);one(it);}gl.cullFace(gl.BACK);gl.uniform1f(U.uOut,0);}}
  const U=PM.U;   // the static program is the last one bound: transparent items follow. Alpha of the target keeps the distance of the solid surface
  gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE);gl.depthMask(false);gl.uniform1f(U.uOut,0);
  for(const it of IT)if(it.alpha<1&&seen(it,V)){lgU(U,it);gl.uniformMatrix4fv(U.uM,false,it.mat);gl.uniform1f(U.uMat,it.mode);gl.uniform1f(U.uAlpha,it.alpha);drawItem(it,V,far);}
  gl.uniform1f(U.uAlpha,1);
  // 3) particles (rain, spray, embers, lightning)
  PT.draw();gl.disable(gl.BLEND);gl.depthMask(true);
  // 4) resolve, bloom, the final grade
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER,SF.ms.f);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,SF.c.f);gl.blitFramebuffer(0,0,R.w,R.h,0,0,R.w,R.h,gl.COLOR_BUFFER_BIT,gl.NEAREST);gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);
  const bl=Q.bl&&R.scale>.5?.62:0;if(bl){let src=SF.c;gl.useProgram(PBD.p);for(let i=0;i<3;i++){const d=SF.bl[i];gl.bindFramebuffer(gl.FRAMEBUFFER,d.f);gl.viewport(0,0,d.w,d.h);tx(0,src.t);gl.uniform2f(PBD.U.uRes,src.w,src.h);gl.uniform1f(PBD.U.uTh,i?0:.62);quad();src=d;}
    gl.useProgram(PBU.p);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);for(let i=1;i>=0;i--){const d=SF.bl[i],s=SF.bl[i+1];gl.bindFramebuffer(gl.FRAMEBUFFER,d.f);gl.viewport(0,0,d.w,d.h);tx(0,s.t);gl.uniform2f(PBU.U.uRes,s.w,s.h);quad();}gl.disable(gl.BLEND);}
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,R.w,R.h);gl.useProgram(PCO.p);const C=PCO.U;tx(0,SF.c.t);tx(1,DF.mi.t);tx(2,DF.d.t);tx(3,SF.bl[0].t);gl.uniform2f(C.uRes,R.w,R.h);gl.uniform2f(C.uHr,dw,dh);gl.uniform4fv(C.uGr,R.grade);gl.uniform3f(C.uK,mist?HDR?2:1:0,bl,.022);gl.uniform1f(C.uTime,R.t);quad();
  gl.activeTexture(gl.TEXTURE0);gl.bindVertexArray(null);gl.enable(gl.DEPTH_TEST);R.items.length=0;R.lights.length=0;
}
function proj(x,y,z){const m=R.vp,w=m[3]*x+m[7]*y+m[11]*z+m[15];return{x:(m[0]*x+m[4]*y+m[8]*z+m[12])/w*.5+.5,y:.5-(m[1]*x+m[5]*y+m[9]*z+m[13])/w*.5,w};}

// --- particles: pool of points / streaks plus rain and lightning ribbons
const PT=(()=>{const MAX=9000,F=8;const pts={x:new Float32Array(MAX*3),v:new Float32Array(MAX*3),c:new Float32Array(MAX*4),s:new Float32Array(MAX),life:new Float32Array(MAX),max:new Float32Array(MAX),g:new Float32Array(MAX),k:new Uint8Array(MAX),n:0};
  const buf=gl.createBuffer(),va=gl.createVertexArray(),data=new Float32Array(MAX*2*F),bolts=[],ribs=[];let rainN=0;const RAIN=new Float32Array(2600*3);let rainInit=false;
  function add(kind,x,y,z,vx,vy,vz,size,life,col,grav=0){let i=pts.n<MAX?pts.n++:floor(Math.random()*MAX);pts.x[i*3]=x;pts.x[i*3+1]=y;pts.x[i*3+2]=z;pts.v[i*3]=vx;pts.v[i*3+1]=vy;pts.v[i*3+2]=vz;
    pts.c.set(col,i*4);pts.s[i]=size;pts.life[i]=life;pts.max[i]=life;pts.g[i]=grav;pts.k[i]=kind;}
  function update(dt,cam){let j=0;for(let i=0;i<pts.n;i++){pts.life[i]-=dt;if(pts.life[i]<=0)continue;
      pts.v[i*3+1]-=pts.g[i]*dt;for(let a=0;a<3;a++)pts.x[i*3+a]+=pts.v[i*3+a]*dt;
      if(pts.k[i]===2&&pts.x[i*3+1]>R.surf){pts.life[i]=0;continue;}
      if(i!==j){pts.x.copyWithin(j*3,i*3,i*3+3);pts.v.copyWithin(j*3,i*3,i*3+3);pts.c.copyWithin(j*4,i*4,i*4+4);pts.s[j]=pts.s[i];pts.life[j]=pts.life[i];pts.max[j]=pts.max[i];pts.g[j]=pts.g[i];pts.k[j]=pts.k[i];}j++;}pts.n=j;
    // rain: box around the camera, world anchored
    rainN=floor(2600*clamp(R.rain||0,0,1));const box=[34,30,34];if(rainN&&!rainInit){for(let i=0;i<2600;i++){RAIN[i*3]=cam[0]+(Math.random()-.5)*box[0]*2;RAIN[i*3+1]=cam[1]+(Math.random()-.5)*box[1]*2;RAIN[i*3+2]=cam[2]+(Math.random()-.5)*box[2]*2;}rainInit=true;}
    const vy=-26,vx=R.wind[0]*5,vz=R.wind[1]*5;for(let i=0;i<rainN;i++){RAIN[i*3]+=vx*dt;RAIN[i*3+1]+=vy*dt;RAIN[i*3+2]+=vz*dt;for(let a=0;a<3;a++){const d=RAIN[i*3+a]-cam[a];if(d>box[a])RAIN[i*3+a]-=box[a]*2;else if(d<-box[a])RAIN[i*3+a]+=box[a]*2;}
      if(RAIN[i*3+1]<-.4){if(Math.random()<.05)add(1,RAIN[i*3],0,RAIN[i*3+2],rr(-.36,.36),rr(.7,1.7),rr(-.36,.36),.09,.23,[.6,.7,.72,.35],5);RAIN[i*3+1]+=box[1]*2;}}
    for(const b of bolts)b.t-=dt;for(let i=bolts.length-1;i>=0;i--)if(bolts[i].t<=0)bolts.splice(i,1);}
  function bolt(x0,y0,z0,x1,y1,z1,width=1.4){const segs=[];const sub=(a,b,d,w)=>{if(d===0){segs.push([a,b,w]);return;}const m=vLerp(a,b,.5),L=vLen(vSub(b,a));m[0]+=(Math.random()-.5)*L*.35;m[1]+=(Math.random()-.5)*L*.12;m[2]+=(Math.random()-.5)*L*.25;sub(a,m,d-1,w);sub(m,b,d-1,w);
      if(d>2&&Math.random()<.35){const e=vAdd(m,[(Math.random()-.5)*L*.7,-L*(.25+Math.random()*.3),(Math.random()-.5)*L*.5]);sub(m,e,d-2,w*.5);}};
    sub([x0,y0,z0],[x1,y1,z1],6,width);bolts.push({segs,t:.32+Math.random()*.2,max:.5});}
  function draw(){let n=0;const cam=R.eye,px=R.h*.9;
    gl.useProgram(PP.p);gl.bindVertexArray(va);for(let i=0;i<3;i++)gl.enableVertexAttribArray(i);const U=PP.U;gl.uniformMatrix4fv(U.uVP,false,R.vp);gl.uniform3fv(U.uCam,cam);gl.uniform3fv(U.uFog,R.fog);gl.uniform1f(U.uFogD,R.fogD*.6);gl.uniform1f(U.uPx,px);
    gl.bindBuffer(gl.ARRAY_BUFFER,buf);const bind=()=>{gl.vertexAttribPointer(0,3,gl.FLOAT,false,32,0);gl.vertexAttribPointer(1,4,gl.FLOAT,false,32,12);gl.vertexAttribPointer(2,1,gl.FLOAT,false,32,28);};
    const put=(x,y,z,r,g,b,a,s)=>{const o=n*F;data[o]=x;data[o+1]=y;data[o+2]=z;data[o+3]=r;data[o+4]=g;data[o+5]=b;data[o+6]=a;data[o+7]=s;n++;};
    gl.enable(gl.BLEND);gl.depthMask(false);gl.enable(gl.DEPTH_TEST);
    // streaks (rain + falling water)
    gl.blendFuncSeparate(gl.ONE,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE);gl.uniform1f(U.uPt,0);
    const wx=R.wind[0]*5*.03,wz=R.wind[1]*5*.03;for(let i=0;i<rainN&&n<MAX*2-2;i++){const rl=.38+.055*(i%11),x=RAIN[i*3],y=RAIN[i*3+1],z=RAIN[i*3+2];put(x,y,z,.62,.72,.78,.26+R.flash*.4,1);put(x-wx*rl*10,y+rl,z-wz*rl*10,.62,.72,.78,0,1);}
    for(let i=0;i<pts.n&&n<MAX*2-2;i++){if(pts.k[i]!==3)continue;const a=pts.life[i]/pts.max[i],x=pts.x[i*3],y=pts.x[i*3+1],z=pts.x[i*3+2],L=pts.s[i];const c=pts.c.subarray(i*4,i*4+4);
      put(x,y,z,c[0],c[1],c[2],c[3]*min(1,a*3),1);put(x-pts.v[i*3]*.05*L,y-pts.v[i*3+1]*.05*L,z-pts.v[i*3+2]*.05*L,c[0],c[1],c[2],0,1);}
    if(n){gl.bufferData(gl.ARRAY_BUFFER,data.subarray(0,n*F),gl.DYNAMIC_DRAW);bind();gl.drawArrays(gl.LINES,0,n);}
    // soft points (spray, embers, bubbles)
    n=0;gl.uniform1f(U.uPt,1);for(let i=0;i<pts.n;i++){if(pts.k[i]===3)continue;const a=pts.life[i]/pts.max[i],c=pts.c.subarray(i*4,i*4+4);const fade=pts.k[i]===1?a:min(1,a*2.5)*min(1,(1-a)*6+.2);put(pts.x[i*3],pts.x[i*3+1],pts.x[i*3+2],c[0],c[1],c[2],c[3]*fade,pts.s[i]*(pts.k[i]===4?(1.4-a*.6):1));}
    if(n){gl.blendFuncSeparate(gl.ONE,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE);gl.bufferData(gl.ARRAY_BUFFER,data.subarray(0,n*F),gl.DYNAMIC_DRAW);bind();gl.drawArrays(gl.POINTS,0,n);}
    // beams of light: soft across (bright axis, dark edges) and fading along; hidden by solid things
    n=0;gl.uniform1f(U.uPt,0);for(const b of ribs){const d=vNorm(vSub(b.b,b.a)),s=vNorm(vCross(d,vNorm(vSub(cam,vLerp(b.a,b.b,.3)))));const N=10,row=i=>{const u=i/N,p=vLerp(b.a,b.b,u*u),w=lerp(b.wa,b.wb,u*u),k=b.k*Math.pow(1-u*u,1.7)/(1+u*2.2);return[p,w,k];};
      for(let i=0;i<N;i++){const[p,w,k]=row(i),[q,v,m]=row(i+1);for(const e of[-1,1])for(let j=0;j<4;j++){const x0=j/4,x1=(j+1)/4,f=x=>(1-x*x)*(1-x*x),V=(P,W,K,x)=>{const o=vAdd(P,vSc(s,W*x*e));put(o[0],o[1],o[2],b.c[0],b.c[1],b.c[2],K*f(x),1);};V(p,w,k,x0);V(p,w,k,x1);V(q,v,m,x0);V(p,w,k,x1);V(q,v,m,x1);V(q,v,m,x0);}}}
    ribs.length=0;if(n){gl.blendFuncSeparate(gl.ONE,gl.ONE,gl.ZERO,gl.ONE);gl.disable(gl.CULL_FACE);gl.bufferData(gl.ARRAY_BUFFER,data.subarray(0,n*F),gl.DYNAMIC_DRAW);bind();gl.drawArrays(gl.TRIANGLES,0,n);gl.enable(gl.CULL_FACE);}
    // lightning ribbons (additive)
    n=0;gl.uniform1f(U.uPt,0);for(const b of bolts){const fl=(b.t>b.max*.6||Math.random()<.7)?1:.25;for(const[a,c,w]of b.segs){const d=vNorm(vSub(c,a)),toC=vNorm(vSub(cam,a)),s=vSc(vNorm(vCross(d,toC)),w);
      const p0=vAdd(a,s),p1=vSub(a,s),p2=vAdd(c,s),p3=vSub(c,s),al=fl*min(1,b.t*6);for(const p of[p0,p1,p2,p1,p3,p2])put(p[0],p[1],p[2],.85,.92,1,al,1);
      const s2=vSc(s,4);const q0=vAdd(a,s2),q1=vSub(a,s2),q2=vAdd(c,s2),q3=vSub(c,s2);for(const p of[q0,q1,q2,q1,q3,q2])put(p[0],p[1],p[2],.35,.45,.9,al*.18,1);if(n>MAX*2-24)break;}}
    if(n){gl.blendFuncSeparate(gl.ONE,gl.ONE,gl.ZERO,gl.ONE);gl.disable(gl.DEPTH_TEST);gl.bufferData(gl.ARRAY_BUFFER,data.subarray(0,n*F),gl.DYNAMIC_DRAW);bind();gl.drawArrays(gl.TRIANGLES,0,n);gl.enable(gl.DEPTH_TEST);}
    ;}
  return{add,update,draw,bolt,ribs,clear(){pts.n=0;},get n(){return pts.n;},bolts};})();
// kinds: 1 splash point (gravity), 2 bubble (rises, dies at surface), 3 falling-water streak, 4 spray/mist puff, 5 ember
R.surf=-.3;

// --- Audio (all synthesized)
const AU={ctx:null,vol:.8,ambVol:.7};
function auInit(){if(AU.ctx)return;const C=window.AudioContext||window.webkitAudioContext;if(!C)return;try{
  const c=AU.ctx=new C();AU.master=c.createGain();AU.mfl=c.createBiquadFilter();AU.mfl.type='lowpass';AU.mfl.frequency.value=20000;AU.master.connect(AU.mfl);AU.mfl.connect(c.destination);
  AU.amb=c.createGain();AU.amb.connect(AU.master);AU.sfx=c.createGain();AU.sfx.connect(AU.master);
  // shared reverb send: a generated impulse (decaying noise, darker at the tail); auRoom() sets how much of the effects bus goes into it
  {const L=c.sampleRate*2.6,ir=c.createBuffer(2,L,c.sampleRate);for(let ch=0;ch<2;ch++){const d=ir.getChannelData(ch);let lp=0;for(let i=0;i<L;i++){const k=i/L;lp+=((Math.random()*2-1)-lp)*(.9-k*.75);d[i]=lp*Math.pow(1-k,2.6)*(i<c.sampleRate*.012?.2:1);}}
   AU.cv=c.createConvolver();AU.cv.buffer=ir;AU.rvb=c.createGain();AU.rvb.gain.value=.15;AU.sfx.connect(AU.rvb);AU.rvb.connect(AU.cv);AU.cv.connect(AU.master);}
  const b=c.createBuffer(1,c.sampleRate*2,c.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;AU.nb=b;
  const loop=(type,f,q,vol,hz,dest)=>{const s=c.createBufferSource();s.buffer=b;s.loop=true;const fl=c.createBiquadFilter();fl.type=type;fl.frequency.value=f;fl.Q.value=q;const g=c.createGain();g.gain.value=vol;
    const lf=c.createOscillator();lf.frequency.value=hz;const lg=c.createGain();lg.gain.value=vol*.7;lf.connect(lg);lg.connect(g.gain);lf.start();s.connect(fl);fl.connect(g);g.connect(dest||AU.amb);s.start();return{g,fl};};
  AU.wind=loop('bandpass',480,.7,.07,.11);AU.sea=loop('lowpass',380,.4,.09,.085);
  // storm layers start silent and are raised by stormAudio()
  AU.rainL=loop('highpass',2600,.4,0,.3);AU.gust=loop('bandpass',300,1.2,0,.07);AU.surf=loop('lowpass',220,.6,0,.05);
  for(const f of[49,49.7,73.6]){const o=c.createOscillator();o.type='sawtooth';o.frequency.value=f;const fl=c.createBiquadFilter();fl.type='lowpass';fl.frequency.value=170;const g=c.createGain();g.gain.value=.045;o.connect(fl);fl.connect(g);g.connect(AU.amb);o.start();}
  auVol();}catch(e){console.error('Web Audio',e);AU.ctx?.close();AU.ctx=null;}}
function auVol(){if(!AU.ctx)return;AU.master.gain.value=AU.vol;AU.amb.gain.value=AU.ambVol;}
// room acoustics: wet reverb in stone halls and the cave, a short dry room indoors, open air outside
function auRoom(){if(!AU.ctx||!AU.rvb)return;const r=S.inside,w=r==='cave'||r==='rlyeh'||r==='a5sea'?.85:r==='a5hill'?.1:r==='a5bell'||r==='a5lab'?.55:r==='church'||r==='cellar'?.6:r?.28:S.halluc||S.vision?.5:.12;AU.rvb.gain.setTargetAtTime(w,AU.ctx.currentTime,.4);}
function stormAudio(k,uw){if(!AU.ctx)return;const t=AU.ctx.currentTime;AU.rainL.g.gain.setTargetAtTime(.16*k,t,.5);AU.gust.g.gain.setTargetAtTime(.22*k,t,.5);AU.gust.fl.frequency.setTargetAtTime(260+k*320,t,.8);AU.surf.g.gain.setTargetAtTime(.25*k,t,.6);
  AU.wind.g.gain.setTargetAtTime(.07+.12*k,t,.6);AU.mfl.frequency.setTargetAtTime(uw?420:20000,t,uw?.08:.3);}
function tone(f,d,o={}){if(!AU.ctx||!isFinite(f)||!isFinite(d)||d<=0||(o.to!=null&&!(o.to>0))||!isFinite(o.delay||0))return;const c=AU.ctx,t=c.currentTime+(o.delay||0),os=c.createOscillator(),g=c.createGain();os.type=o.type||'sine';os.frequency.setValueAtTime(f,t);if(o.to)os.frequency.exponentialRampToValueAtTime(o.to,t+d);
  g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(o.vol||.2,t+min(o.att||.02,d/3));g.gain.exponentialRampToValueAtTime(.001,t+d);os.connect(g);let out=g;
  if(o.lp){const fl=c.createBiquadFilter();fl.type='lowpass';fl.frequency.value=o.lp;g.connect(fl);out=fl;}out.connect(o.dest||AU.sfx);os.start(t);os.stop(t+d+.05);}
function noise(d,o={}){if(!AU.ctx||!isFinite(d)||d<=0||(o.to!=null&&!(o.to>0))||!isFinite(o.delay||0)||!isFinite(o.f||800))return;const c=AU.ctx,t=c.currentTime+(o.delay||0),s=c.createBufferSource();s.buffer=AU.nb;s.loop=true;const fl=c.createBiquadFilter();fl.type=o.type||'lowpass';fl.frequency.setValueAtTime(o.f||800,t);if(o.to)fl.frequency.exponentialRampToValueAtTime(o.to,t+d);fl.Q.value=o.q||.7;
  const g=c.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(o.vol||.2,t+(o.att||.01));g.gain.exponentialRampToValueAtTime(.001,t+d);s.connect(fl);fl.connect(g);g.connect(AU.sfx);s.start(t,Math.random());s.stop(t+d+.05);}
let mumG=null;
function mumbleStop(){if(mumG&&AU.ctx){mumG.gain.setTargetAtTime(0,AU.ctx.currentTime,.03);mumG=null;}}
function mumble(dur,pitch,phone,vol=.16,keep){if(!AU.ctx)return;const c=AU.ctx;if(!keep)mumbleStop();const mg=c.createGain();mg.gain.value=phone?vol*.55:vol;let out=mg;
  if(phone){const hp=c.createBiquadFilter();hp.type='bandpass';hp.frequency.value=1700;hp.Q.value=1.6;mg.connect(hp);out=hp;}out.connect(AU.sfx);if(!keep)mumG=mg;
  let t=c.currentTime+.03;const end=t+dur;while(t<end){const len=.06+Math.random()*.08,os=c.createOscillator(),fl=c.createBiquadFilter(),g=c.createGain();os.type='sawtooth';const p=pitch*(.86+Math.random()*.34);
    os.frequency.setValueAtTime(p,t);os.frequency.linearRampToValueAtTime(p*(.92+Math.random()*.16),t+len);fl.type='bandpass';fl.frequency.value=420+Math.random()*900;fl.Q.value=4;
    g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(1,t+.02);g.gain.setValueAtTime(1,t+len);g.gain.linearRampToValueAtTime(0,t+len+.03);os.connect(fl);fl.connect(g);g.connect(mg);os.start(t);os.stop(t+len+.05);
    t+=len+.03+(Math.random()<.14?.16:Math.random()*.04);}}
const SFX={
  step(){if(S.inside&&S.inside!=='cave'&&S.inside!=='rlyeh'){tone(95+Math.random()*30,.07,{vol:.07,to:60});noise(.05,{f:900+Math.random()*300,type:'bandpass',q:2,vol:.04});}   // boards
    else{noise(.09,{f:1800+Math.random()*900,type:'bandpass',q:1.4,vol:.035});noise(.07,{f:260+Math.random()*160,vol:.05,delay:.015});for(let i=0;i<3;i++)noise(.025,{f:3200+Math.random()*2000,type:'highpass',vol:.012,delay:Math.random()*.06});}},   // gravel crunch
  shot(){noise(.06,{f:6000,type:'highpass',vol:.7,att:.002});noise(.4,{f:2400,to:160,vol:.65,att:.003});tone(62,.45,{vol:.6,to:30,att:.004});tone(130,.12,{type:'square',vol:.12,to:50,lp:900,att:.002});
    noise(1.6,{f:700,to:90,vol:.16,att:.08,delay:.18});noise(1.2,{f:400,to:70,vol:.08,att:.1,delay:.55});},   // crack, body, then the echo off the houses
  bolt(){tone(1400,.03,{type:'square',vol:.05,lp:3000});noise(.08,{f:2200,type:'bandpass',q:3,vol:.09,delay:.04});tone(420,.05,{type:'square',vol:.05,lp:1800,delay:.22});noise(.12,{f:1500,type:'bandpass',q:2,vol:.08,delay:.24});},
  crackle(v=1){for(let i=0,n=2+floor(Math.random()*4);i<n;i++)noise(.02+Math.random()*.03,{f:1500+Math.random()*3500,type:'bandpass',q:3,vol:(.04+Math.random()*.08)*v,delay:Math.random()*.25,att:.002});if(Math.random()<.3)noise(.5,{f:300,to:120,vol:.05*v,att:.2});},
  stone(v=1){noise(.5,{f:260,to:50,vol:.45*v,att:.005});tone(48,.5,{vol:.4*v,to:28});for(let i=0;i<4;i++)noise(.05,{f:1200+Math.random()*1400,type:'bandpass',q:2,vol:.06*v,delay:.08+Math.random()*.35});},
  hit(){noise(.12,{f:900,to:200,vol:.3});tone(110,.12,{type:'square',vol:.12,to:60});},
  hurt(){noise(.2,{f:500,to:120,vol:.4});tone(70,.25,{vol:.35,to:40});},
  parry(){tone(880,.1,{type:'triangle',vol:.18});noise(.08,{f:3000,type:'highpass',vol:.12});},
  swing(){noise(.14,{f:1200,type:'bandpass',q:2,vol:.09,to:500});},
  alert(){tone(220,.5,{type:'sawtooth',vol:.11,to:330,lp:1200});tone(233,.5,{type:'sawtooth',vol:.09,to:349,lp:1200});},
  pick(){tone(520,.1,{type:'triangle',vol:.15});tone(780,.14,{type:'triangle',vol:.14,delay:.08});},
  click(){tone(300,.05,{type:'square',vol:.07});},
  solve(){[262,311,392,523].forEach((f,i)=>tone(f,.9,{type:'triangle',vol:.12,delay:i*.12}));tone(65,1.6,{type:'sawtooth',vol:.14,lp:300});},
  page(){noise(.25,{f:2500,type:'bandpass',q:1,vol:.06,to:900});},
  thud(){tone(90,.5,{vol:.7,to:30});noise(.3,{f:400,to:80,vol:.6});},
  heart(v=1){tone(58,.14,{vol:.35*v});tone(52,.16,{vol:.28*v,delay:.2});},
  door(){tone(240,.5,{type:'sawtooth',vol:.04,to:150,lp:1100});tone(310,.35,{type:'sawtooth',vol:.025,to:260,lp:1300,delay:.08});noise(.25,{f:300,vol:.28,to:100,delay:.42});tone(80,.2,{vol:.3,to:50,delay:.42});tone(900,.04,{type:'square',vol:.04,lp:2500,delay:.44});},
  splash(){noise(2.2,{f:2500,to:200,vol:.5,att:.05});},
  bigSplash(){noise(3.5,{f:1800,to:120,vol:.8,att:.04});noise(2.5,{f:300,to:60,vol:.9,att:.02});tone(55,1.5,{vol:.5,to:28});},
  rumble(d){noise(d,{f:90,vol:.9,att:1.5,to:60});tone(31,d,{type:'sawtooth',vol:.5,lp:120});},
  thunder(dist=1,delay=0){const v=clamp(1.3-dist*.5,.25,1.1);noise(.25,{f:4000,to:600,vol:.55*v,delay,att:.005});noise(3.2+dist,{f:600,to:45,vol:.95*v,att:.04,delay:delay+.05});noise(2.4,{f:120,to:40,vol:.8*v,att:.3,delay:delay+.3});tone(38,2.6,{type:'sawtooth',vol:.25*v,lp:110,delay:delay+.1});},
  creak(){const f=150+Math.random()*60;tone(f,.55,{type:'sawtooth',vol:.05,to:f*.75,lp:900});tone(f*1.5,.4,{type:'sawtooth',vol:.02,to:f*1.2,lp:1400,delay:.1});},
  bubbles(){for(let i=0;i<8;i++)tone(300+Math.random()*500,.08,{type:'sine',vol:.08,to:600+Math.random()*600,delay:i*.07+Math.random()*.05});},
  roar(dur=5.5,pk=1){if(!AU.ctx)return;for(const[f,v]of[[62,.5],[93,.35],[47,.5],[140,.16],[31,.45]]){tone(f*1.5*pk,dur,{type:'sawtooth',vol:v,to:f*.55*pk,lp:700,att:.4});}noise(dur,{f:1400,to:150,vol:.6,att:.5,type:'bandpass',q:1.2});noise(dur,{f:300,to:70,vol:.9,att:.3});},
};
