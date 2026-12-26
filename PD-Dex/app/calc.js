// Team maths. A slot is {m:id, a:weapon id, lv, sup, lat:[...]}. No page code here, so it can be tested alone.
const MF={id:0,en:1,jp:2,fl:3,at:4,ty:5,rar:6,mx:7,hp:8,atk:9,rcv:10,lb:11,aw:12,sup:13,sync:14,sk:15,ls:16,col:17,sea:18,root:19,tags:20,from:21};
const has=(x,b)=>(x>>b&1)===1;
function units(list,map){let n=0;for(const a of list)n+=map[a]||0;return Math.round(n*100)/100}
function grants(ls){return ls?ls[2].filter(c=>c.g):[]}
// everything one slot has once its weapon is on
function slotInfo(s,M,badge,leaders){
  const m=s&&s.m&&M.get(s.m);if(!m)return null;
  const w=!badge.no&&s.a?M.get(s.a):null,wa=w&&(w[3]&2)?w[12]:[];
  const list=[...m[12]];if(s.sup)list.push(s.sup);list.push(...wa);
  const at=[...m[4]],ty=new Set(m[5]);
  for(const a of wa){if(a>=91&&a<=95)at[1]=a-91;if(a>=83&&a<=90)ty.add([4,5,7,8,1,6,2,3][a-83])}
  for(const g of leaders.flatMap(grants))if(at.some(x=>has(g.a||0,x))||[...ty].some(x=>has(g.t||0,x)))list.push(...g.g);
  return{m,w,list,at,ty:[...ty],s}
}
function stats(I,battle=1){
  const {m,w,list,s}=I,lv=s.lv||99,cnt=i=>list.filter(x=>x===i).length;
  const grow=(c,k,l)=>{let v=c[k];if(c[11]&&l>99){v+=c[k]*c[11]/100*Math.min(1,(l-99)/11);if(l>110)v+=c[k]*[.1,.05,.05][k-8]*(l-110)/10}return Math.round(v)};
  const same=w&&w[4][0]===m[4][0],share=same&&w[5].some(t=>m[5].includes(t));
  let mul=1.5**(cnt(127)+cnt(145)+cnt(146)+cnt(147))*1.8**cnt(142)*1.25**cnt(132);
  if(share)mul*=3**cnt(138);if(!w)mul*=3**cnt(139);
  if(battle>=10)mul*=2**cnt(130);else if(battle>=5)mul*=1.5**cnt(130);
  const L=s.lat||[],lc=i=>L.filter(x=>x===i).length;
  const lat=[.015*lc(1)+.03*lc(12)+.045*lc(28)+.10*lc(43),.01*lc(2)+.02*lc(12)+.03*lc(29)+.08*lc(44),.1*lc(3)+.2*lc(12)+.3*lc(30)+.35*lc(45)];
  const flat=[3000*cnt(1)-2500*cnt(65),1000*cnt(2)-1000*cnt(66),500*cnt(3)-2000*cnt(67)],plus=[990,495,297],asst=[.1,.05,.15],voice=1.1**cnt(63);
  return[8,9,10].map((k,i)=>{const b=grow(m,k,lv);let v=Math.round(b*voice)+plus[i]+Math.round(b*lat[i])+flat[i];if(same)v+=Math.round((w[k]+plus[i])*asst[i]);v=Math.floor(v*mul);return i<2?Math.max(1,v):v})
}
const hits=(c,I)=>!(c.a||c.t)||I.at.some(x=>has(c.a||0,x))||I.ty.some(x=>has(c.t||0,x));
const teamOnly=n=>!n||/^(All |Team |With )/.test(n);
// leader multipliers for one card. off = Set of "leader:index" conditions the person switched off
function lead(ls,I,all,off,side,stat){
  let x=1;(ls?ls[2]:[]).forEach((c,i)=>{
    if(c.pa!==undefined||c.pt!==undefined){let n=0;for(const J of all)if(J){n+=J.at.filter(a=>has(c.pa||0,a)).length+J.ty.filter(t=>has(c.pt||0,t)).length}if(c[stat])x*=1+c[stat]*n/100;return}
    if(!c[stat]||off.has(side+':'+i))return;if(stat==='h'&&!teamOnly(c.n))return;if(hits(c,I))x*=c[stat]/100});return x}
const LEAD=['a','b'];
function baseForm(m,M){let g=0;while(m[21]&&m[21].length&&g++<6){const p=m[21].map(i=>M.get(i)).filter(Boolean).sort((a,b)=>a[0]-b[0])[0];if(!p||p[0]>m[0]||p===m)break;m=p}return m}
function team(t,M,LS,o={}){
  const B=(BADGE[t.badge]||BADGE[0])[1],off=new Set(t.off||[]),get=i=>t.slots[i]&&M.get(t.slots[i].m),ls=[get(0),get(5)].map(m=>m?LS.get(m[16]):null);
  const I=t.slots.map(s=>slotInfo(s,M,B,ls.filter(Boolean))),all=I.flatMap(x=>x?x.list:[]),n=i=>all.filter(x=>x===i).length,lat=t.slots.flatMap(s=>s&&s.m?s.lat||[]:[]),ln=i=>lat.filter(x=>x===i).length;
  const st=I.map(x=>x&&stats(x,o.battle)),bt=(x,k)=>!B[k]||(B.ty&&!x.ty.includes(B.ty))?1:B[k];
  let hp=0,rcv=0;I.forEach((x,i)=>{if(!x)return;hp+=Math.round(st[i][0]*lead(ls[0],x,I,off,'a','h')*lead(ls[1],x,I,off,'b','h')*bt(x,'h')*(1+.05*n(46)));rcv+=Math.round(st[i][2]*lead(ls[0],x,I,off,'a','r')*lead(ls[1],x,I,off,'b','r')*bt(x,'r')*(1+.2*n(47)))});
  let keep=1,combo=0,fixed=0,fix=0,time=6+(B.t||0)+.5*n(19)+n(53)+2*n(147)+.05*ln(4)+.12*ln(31),big=false;
  ls.forEach((l,si)=>(l?l[2]:[]).forEach((c,i)=>{if(c.mf)fix=fix?Math.min(fix,c.mf):c.mf;if(c.m)time+=c.m;if(c.b)big=true;if(off.has(LEAD[si]+':'+i))return;if(c.s&&!c.sa)keep*=1-c.s/100;combo+=c.c||0;fixed+=c.f||0}));
  keep*=1-Math.min(.9,.02*n(155));
  const first=I.flatMap((x,i)=>x?(baseForm(x.m,M)===x.m?x.list:[...baseForm(x.m,M)[12],...(x.w&&(x.w[3]&2)?x.w[12]:[])]):[]);const sb=(B.sb||0)+units(first,TILE[21][1])-first.filter(x=>x===105).length+3*t.slots.reduce((q,s,i)=>q+(I[i]&&I[i].list.includes(59)?(s.lat||[]).filter(x=>x===47).length:0),0);
  return{I,st,ls,all,n,hp,rcv,keep,combo,fixed,time:fix||time,timeFixed:!!fix,big,sb,B,off,lat,bt}
}
function damage(t,M,LS,o){ // o: combos,colors[Set 0-5],shape,heart,hp,types[],eattr,def,red,atkx,cap,fast,battle,enh,two,jam,poi
  const T=team(t,M,LS,o),C=o.combos+T.combo+(o.shape==='column'?1:0),nAt=[0,1,2,3,4].filter(a=>o.colors.has(a)).length;
  const N={three:3,tpa:4,L:5,cross:5,T:5,box:9,row:6,column:5,link:12}[o.shape];
  const res=T.I.map((I,i)=>{if(!I)return null;const main=I.at[0];if(main>4)return null;const c=k=>I.list.filter(x=>x===k).length;
    if(!o.colors.has(main))return{I,main,dmg:0,cap:0,raw:0};
    let v=T.st[i][1]*(1+.25*(N-3))*(1+.25*(C-1));
    const u=k=>units(T.all,TILE[k][1]);if(o.enh)v*=(1+.06*N)*(1+.07*u(14+main));if(o.shape==='row')v*=1+.9*u(22+main);if(o.two)v*=1+.6*u(73+main);
    const w=(k,x)=>{v*=x**c(k)};
    if(C>=7){w(43,C>=14?2.5:2);w(107,C>=14?6.25:4)}if(C>=10){w(61,5);w(111,25)}if(C>=15)w(144,100);
    if(o.shape==='tpa'){w(27,2.2);w(96,4.84)}if(o.shape==='L'){w(60,2.2);w(108,4.84)}if(o.shape==='cross'){w(78,3);w(110,9);w(154,100)}if(o.shape==='box'){w(48,3.5);w(109,12.25)}if(o.shape==='T')w(126,8);if(N>=12)w(82,12);if(o.shape==='column')w(149+main,7);
    if(nAt>=3){w(79,2.5);w(112,6.25)}if(nAt>=4){w(80,4);w(113,16)}if(nAt>=5){w(81,5);w(114,25);w(44,3)}
    const pr=(a,b,k)=>o.colors.has(a)&&o.colors.has(b)&&w(k,50);pr(0,1,133);pr(1,2,134);pr(2,0,135);
    if(o.fast&&[...o.colors].filter(x=>x<6).length>=4)w(141,o.fast==='5'?100:50);
    w(o.hp>=50?57:58,10);if(o.hp===50)w(58,10);
    if(o.heart==='box')w(50,8);if(o.heart==='row')w(20,4);if(o.heart==='L')w(59,3);if(o.jam)w(71,10);if(o.poi)w(72,10);
    const b=o.battle||1;w(143,b>=15?150:b>=12?120:b>=9?90:b>=6?60:b>=3?30:1);
    let capx=1;for(const k in KILL)if(c(+k)&&o.types.includes(KILL[k])){w(+k,25);capx=10}
    const L=I.s.lat||[];for(const x of L)if(LKILL[x]!==undefined&&o.types.includes(LKILL[x]))v*=2;
    v*=lead(T.ls[0],I,T.I,T.off,'a','k')*lead(T.ls[1],I,T.I,T.off,'b','k')*T.bt(I,'k')*(o.atkx||1);
    const e=o.eattr;if(e>=0){if([2,0,1,4,3][main]===e)v*=2;else if([1,2,0][main]===e)v*=.5}
    v*=1-(o.red||0)/100;const ign=(o.shape==='box'&&false)||(nAt>=5&&c(44));if(!ign)v-=o.def||0;v=Math.max(1,v);
    const lc=L.includes(49)?10:L.includes(42)?5:L.some(x=>[37,38,39,13,14,15,40,41,46,47,48].includes(x))?2:1,base=2147483647*(I.s.lv>=120?lc:1),cap=Math.max(base,(o.cap||0)*1e9)*capx;
    return{I,main,raw:v,cap,dmg:Math.min(v,cap)}});
  return{T,C,res,total:res.reduce((a,r)=>a+(r?r.dmg:0),0)+T.fixed}
}
if(typeof module!=='undefined')module.exports={team,damage,stats,slotInfo,lead};
