// Real monster icons. The computer version links to the icon sheets on the web. The online page blocks outside
// pictures, so there the owner adds an icon pack once and it is kept in their account.
// game icon sheets: awakenings, orbs, types, skill effects, latents
const GS={awoken:'awoken',orbs:'icon-orbs',type:'type',skill:'icon-skills',latent:'icon-latent',frame:'CARDFRAME2'};
const ICON={src:{},state:{},pack:null,link:!!window.PD_LINKED,web:n=>'https://mapaler.github.io/PADDashFormation/images/'+(GS[n]?GS[n]+'.png':`cards_ja/CARDS_${String(n).padStart(3,'0')}.PNG`),
 at(id){const n=Math.ceil(id/100),k=(id-1)%100;return{n,x:k%10,y:Math.floor(k/10)}},
 url(n){return this.link?this.web(n):this.src[n]||''},
 // starts one sheet loading; the letters stay until the picture is really there
 need(n){if(this.state[n]||!this.url(n))return;this.state[n]='wait';const im=new Image();im.onload=()=>{this.state[n]='ok';for(const e of document.querySelectorAll(`.face[data-sh="${n}"]`))this.paint(e,n)};im.onerror=()=>{this.state[n]='bad'};im.src=this.url(n)},
 paint(e,n){e.classList.add('img');e.querySelector('i').style.backgroundImage=`url("${this.url(n)}")`},
 // a game sheet is switched on for the whole page at once
 ui(){for(const k in GS){const u=this.url(k);if(!u||this.state[k])continue;this.state[k]='wait';const im=new Image();im.onload=()=>{this.state[k]='ok';const st=document.createElement('style');st.textContent=`.gi[data-gs=${k}]${k==='frame'?',.face s':''}{background-image:url("${u}")!important}`;document.head.append(st);document.body.classList.add('gs-'+k)};im.onerror=()=>{this.state[k]='bad'};im.src=u}},
 reset(){this.state={};this.ui();for(const e of document.querySelectorAll('.face'))this.need(+e.dataset.sh)}};
new MutationObserver(l=>{for(const m of l)for(const a of m.addedNodes)if(a.querySelectorAll)for(const e of [...(a.matches('.face')?[a]:[]),...a.querySelectorAll('.face')]){const n=+e.dataset.sh;if(ICON.state[n]==='ok')ICON.paint(e,n);else ICON.need(n)}}).observe(document.body,{childList:true,subtree:true});
// computer version: shrink the linked sheets into one file for the online page
async function makePack(max,tell){const out={};let bad=0;const one=async n=>{try{const r=await fetch(ICON.web(n));if(!r.ok)throw 0;const b=await createImageBitmap(await r.blob()),c=document.createElement('canvas'),ui=!!GS[n];c.width=ui?b.width:768;c.height=ui?b.height:768;c.getContext('2d').drawImage(b,0,0,c.width,ui?c.height:768*b.height/b.width);out[n]=c.toDataURL('image/webp',ui?1:.82)}catch{bad++}tell(Object.keys(out).length+bad)};
 const q=[...Object.keys(GS),...Array.from({length:max},(_,i)=>i+1)];await Promise.all([1,2,3,4].map(async()=>{while(q.length)await one(q.shift())}));return{out,bad}}
