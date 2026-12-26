// Finds a team template in a picture: rows of equal square icons. Plain image work, no AI.
// Returns blocks, best first: {top:[{x,y,z}], bot:[...] or null, n}
function finder(D,W,H){
  const N=W*H,g=new Uint8Array(N),s=new Uint8Array(N);for(let i=0,p=0;i<N;i++,p+=4){const r=D[p],a=D[p+1],b=D[p+2],mx=Math.max(r,a,b);g[i]=(r*77+a*150+b*29)>>8;s[i]=mx?255*(mx-Math.min(r,a,b))/mx:0}
  // thin outlines: strong brightness steps, kept only at the crest of each step
  const edge=v=>{const G=new Uint16Array(N),V=new Uint8Array(N),o=new Uint16Array(N);for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){const i=y*W+x,a=v[i-W-1],b=v[i-W],c=v[i-W+1],d=v[i-1],e=v[i+1],f=v[i+W-1],h=v[i+W],k=v[i+W+1],X=c+2*e+k-a-2*d-f,Y=f+2*h+k-a-2*b-c,ax=Math.abs(X),ay=Math.abs(Y);G[i]=ax+ay;V[i]=ay<ax*.414?0:ay>ax*2.414?1:(X>0)===(Y>0)?2:3}
    const dl=[1,W,W+1,W-1];for(let i=W+1;i<N-W-1;i++){const m=G[i];if(m<40)continue;const q=dl[V[i]];if(m>G[i-q]&&m>=G[i+q])o[i]=m}return o};
  const eg=edge(g),es=edge(s),Q=[],lab=new Int32Array(N),lo=30,hi=Math.min(330,H*.6);
  // connected areas of a mask; keep those that fill a square
  const comps=t=>{const par=[0],root=i=>{while(par[i]!==i)i=par[i]=par[par[i]];return i};
    for(let y=0,i=0;y<H;y++)for(let x=0;x<W;x++,i++){if(!t(i)){lab[i]=0;continue}let m=0;const l=x?lab[i-1]:0,u=y?lab[i-W]:0;for(const v of[l,u,u||!x||!y?0:lab[i-W-1],u||!y||x===W-1?0:lab[i-W+1]])if(v){if(!m)m=root(v);else{const r=root(v);if(r!==m){const c=Math.min(r,m);par[Math.max(r,m)]=c;m=c}}}if(!m){m=par.length;par.push(m)}lab[i]=m}
    const n=par.length,x0=new Int32Array(n).fill(W),x1=new Int32Array(n).fill(-1),y0=new Int32Array(n).fill(H),y1=new Int32Array(n).fill(-1);for(let i=1;i<n;i++)par[i]=root(i);
    for(let y=0,i=0;y<H;y++)for(let x=0;x<W;x++,i++){let l=lab[i];if(!l)continue;l=lab[i]=par[l];if(x<x0[l])x0[l]=x;if(x>x1[l])x1[l]=x;if(y<y0[l])y0[l]=y;if(y>y1[l])y1[l]=y}
    for(let l=1;l<n;l++){if(par[l]!==l)continue;const w=x1[l]-x0[l]+1,h=y1[l]-y0[l]+1;if(w<lo||h<lo||w>hi||h>hi||w/h<.88||w/h>1.14)continue;let a=0;for(let y=y0[l];y<=y1[l];y++){let p=x0[l],q=x1[l];const o=y*W;while(p<=q&&lab[o+p]!==l)p++;while(q>p&&lab[o+q]!==l)q--;if(p<=q)a+=q-p+1}if(a>.87*w*h)Q.push([x0[l]+w/2,y0[l]+h/2,(w+h)/2])}};
  for(const t of[25,45,70,200,220,235]){comps(i=>g[i]>t);comps(i=>g[i]<=t)}
  for(const e of[eg,es])for(const t of[45,90,160])comps(i=>e[i]>t)
  const med=a=>{a=[...a].sort((x,y)=>x-y);return a[a.length>>1]},cl=[];
  for(const c of Q.sort((a,b)=>b[2]-a[2])){const k=cl.find(k=>Math.abs(k[0][0]-c[0])<.12*k[0][2]&&Math.abs(k[0][1]-c[1])<.12*k[0][2]&&c[2]>.8*k[0][2]);k?k.push(c):cl.push([c])}
  const P=cl.map(k=>({x:med(k.map(c=>c[0])),y:med(k.map(c=>c[1])),z:med(k.map(c=>c[2])),v:k.length})).sort((a,b)=>b.v-a.v),rows=[];
  for(const p of P){let hit=0;for(const r of rows){const y=med(r.map(q=>q.y)),z=med(r.map(q=>q.z));if(Math.abs(y-p.y)<.1*z&&Math.abs(z-p.z)<.12*z){hit=1;if(r.every(q=>Math.abs(q.x-p.x)>.8*z)){r.push(p);break}hit=2}}if(hit!==1&&hit!==2)rows.push([p])}
  // each row: even spacing, holes filled
  let R=[];for(const r of rows){if(r.length<2)continue;r.sort((a,b)=>a.x-b.x);const z=med(r.map(p=>p.z)),y=med(r.map(p=>p.y)),near=[];for(let i=1;i<r.length;i++)for(const n of[1,2,3]){const v=(r[i].x-r[i-1].x)/n;if(v>.97*z&&v<1.45*z){near.push(v);break}}if(!near.length)continue;const p=med(near);let run=[r[0].x],runs=[run];
    for(let i=1;i<r.length;i++){const a=run[run.length-1],n=Math.round((r[i].x-a)/p);if(n>=1&&n<=4&&Math.abs(r[i].x-a-n*p)<.16*z){for(let k=1;k<n;k++)run.push(a+(r[i].x-a)*k/n);run.push(r[i].x)}else{run=[r[i].x];runs.push(run)}}
    for(const xs of runs)if(xs.length>=2)R.push({xs,y,z,p,v:xs.length})}
  R.sort((a,b)=>b.xs.length*b.z-a.xs.length*a.z);R=R.filter((r,i)=>!R.slice(0,i).some(k=>Math.abs(k.y-r.y)<.7*k.z&&r.xs[0]>k.xs[0]-k.z&&r.xs[r.xs.length-1]<k.xs[k.xs.length-1]+k.z)).slice(0,40);
  // two rows in the same columns make a team: assists above, monsters below
  const same=(a,b)=>a.z/b.z>.5&&a.z/b.z<2&&Math.abs(a.p-b.p)<.06*a.p&&a.xs.some(x=>b.xs.some(y=>Math.abs(x-y)<.12*a.z)),out=[];
  const box=(r,xs)=>xs.map(x=>({x:x-r.z/2,y:r.y-r.z/2,z:r.z}));
  for(const a of R)for(const b of R){const dy=b.y-a.y;if(dy<.45*(a.z+b.z)||dy>1.6*(a.z+b.z)||!same(a,b))continue;const xs=[...a.xs];for(const x of b.xs)if(!xs.some(y=>Math.abs(x-y)<.4*a.z))xs.push(x);xs.sort((p,q)=>p-q);if(xs.length<3)continue;out.push({top:box(a,xs),bot:box(b,xs),p:(a.p+b.p)/2,n:xs.length,s:Math.min(xs.length,6)*2*Math.sqrt(a.z)-Math.max(0,xs.length-6)*9-(dy/a.z)})}
  for(const a of R)if(a.xs.length>=4)out.push({top:null,bot:box(a,a.xs),p:a.p,n:a.xs.length,s:Math.min(a.xs.length,6)*Math.sqrt(a.z)*.8-Math.max(0,a.xs.length-6)*9});
  out.sort((a,b)=>b.s-a.s);const keep=[];for(const o of out)if(!keep.some(k=>[...(k.top||[]),...k.bot].some(q=>o.bot.some(m=>Math.abs(m.x-q.x)<.5*q.z&&Math.abs(m.y-q.y)<.5*q.z)||(o.top||[]).some(m=>Math.abs(m.x-q.x)<.5*q.z&&Math.abs(m.y-q.y)<.5*q.z))))keep.push(o);return keep.slice(0,6)
}
