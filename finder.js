// Finds a team template in a picture: rows of equal square icons. Plain image work, no AI.
// Returns blocks, best first: {top:[{x,y,z}] or null, bot:[...], n}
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
  // second way: every place where four straight sides of equal length meet, on a copy of at most 1400 pixels
  {const f=Math.min(1,1400/Math.max(W,H)),w=Math.round(W*f),h=Math.round(H*f),n=w*h,c=[new Float32Array(n),new Float32Array(n),new Float32Array(n)];
    if(f===1)for(let i=0,p=0;i<n;i++,p+=4)for(let k=0;k<3;k++)c[k][i]=D[p+k];
    else for(let y=0,i=0;y<h;y++){const y0=y/f|0,y1=Math.min(H,Math.max(y0+1,(y+1)/f|0));for(let x=0;x<w;x++,i++){const x0=x/f|0,x1=Math.min(W,Math.max(x0+1,(x+1)/f|0));let r=0,a=0,b=0,q=0;for(let v=y0;v<y1;v++)for(let u=x0;u<x1;u++){const p=(v*W+u)*4;r+=D[p];a+=D[p+1];b+=D[p+2];q++}c[0][i]=r/q;c[1][i]=a/q;c[2][i]=b/q}}
    // counts of strong side-to-side steps down each column, and top-to-bottom steps along each row
    const V=new Uint16Array((h+1)*w),U=new Uint16Array(h*(w+1)),ev=new Uint8Array(n),eh=new Uint8Array(n),T=26;
    for(let y=1;y<h-1;y++)for(let x=1;x<w-1;x++){const i=y*w+x;let a=0,b=0;for(let k=0;k<3;k++){const C=c[k];a=Math.max(a,Math.abs(C[i+1]-C[i-1]));b=Math.max(b,Math.abs(C[i+w]-C[i-w]))}if(a>T&&a>b*.8)ev[i]=1;if(b>T&&b>a*.8)eh[i]=1}
    for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x;V[i+w]=V[i]+(ev[i]||x&&ev[i-1]||x<w-1&&ev[i+1]?1:0);U[i+y+1]=U[i+y]+(eh[i]||y&&eh[i-w]||y<h-1&&eh[i+w]?1:0)}
    const found=[],zs=[];for(let z=26;z<Math.min(300,h*.75);z=Math.max(z+1,z*1.035))zs.push(Math.round(z));
    for(const z of zs){const S=new Float32Array(n),m=z*.09|0,l=z-2*m;
      for(let y=1;y+z<h-1;y++)for(let x=1;x+z<w-1;x++){const i=y*w+x,L=V[i+(z-m)*w]-V[i+m*w];if(L<l*.42)continue;const r=V[i+z+(z-m)*w]-V[i+z+m*w];if(r<l*.42)continue;const u=i+y,t=U[u+z-m]-U[u+m];if(t<l*.42)continue;const v=u+z*(w+1),b=U[v+z-m]-U[v+m];if(b<l*.2)continue;const q=(L+r+t+b)/(4*l);if(q>.62)S[i]=q}
      const R=Math.max(2,z*.07|0);for(let y=1;y+z<h-1;y++)for(let x=1;x+z<w-1;x++){const i=y*w+x,q=S[i];if(!q)continue;let top=1;for(let v=-R;v<=R&&top;v+=1)for(let u=-R;u<=R;u++){const k=(y+v)*w+x+u;if(k>=0&&k<n&&(S[k]>q||S[k]===q&&k<i)){top=0;break}}if(top)found.push([(x+z/2)/f,(y+z/2)/f,z/f,q])}}
    found.sort((a,b)=>b[3]-a[3]);for(const q of found.slice(0,2600))Q.push(q)}
  const med=a=>{a=[...a].sort((x,y)=>x-y);return a[a.length>>1]},cl=[];
  for(const c of Q.map(q=>[q[0],q[1],q[2],q[3]||.95]).sort((a,b)=>b[3]-a[3])){const k=cl.find(k=>Math.abs(k[0]-c[0])<.07*k[2]&&Math.abs(k[1]-c[1])<.07*k[2]&&Math.abs(c[2]/k[2]-1)<.07);if(k)k[4]++;else cl.push([...c,1])}
  const P=cl.map(k=>({x:k[0],y:k[1],z:k[2],v:k[3]+Math.min(.25,k[4]*.03)})).sort((a,b)=>a.y-b.y);
  // rows: squares of one size at one height, with an even step between them
  let R=[];for(let i=0;i<P.length;i++){const a=P[i],G=[];for(let j=i-1;j>=0&&a.y-P[j].y<.08*a.z;j--)if(Math.abs(P[j].z/a.z-1)<.09)G.push(P[j]);for(let j=i+1;j<P.length&&P[j].y-a.y<.08*a.z;j++)if(Math.abs(P[j].z/a.z-1)<.09)G.push(P[j]);
    for(const b of G){const p0=b.x-a.x;if(p0<.96*a.z||p0>2.5*a.z)continue;let p=p0,xs=[a.x,b.x],hit=[a,b],last=b.x,miss=0;while(miss<3&&xs.length<14){const x=last+p*(miss+1);let q=null;for(const g of G)if(Math.abs(g.x-x)<.09*a.z&&(!q||Math.abs(g.x-x)<Math.abs(q.x-x)))q=g;if(!q){miss++;continue}for(let k=1;k<=miss;k++)xs.push(last+(q.x-last)*k/(miss+1));xs.push(q.x);hit.push(q);last=q.x;p=(last-a.x)/(xs.length-1);miss=0}
      const v=hit.reduce((t,q)=>t+q.v,0);R.push({xs,y:med(hit.map(q=>q.y)),z:med(hit.map(q=>q.z)),p,v,h:hit.length/xs.length})}}
  const val=r=>r.v*(.5+.5*r.h)*(r.xs.length>7?.6:1);R.sort((a,b)=>val(b)-val(a));
  const kept=[];for(const r of R){if(kept.length>=60)break;if(!kept.some(k=>Math.abs(k.y-r.y)<.12*r.z&&Math.abs(k.z/r.z-1)<.12&&(Math.abs(k.p/r.p-1)<.05||r.xs.length<k.xs.length)&&r.xs.filter(x=>k.xs.some(y=>Math.abs(x-y)<.12*r.z)).length>=r.xs.length*.5))kept.push(r)}R=kept;
  // two rows in the same columns make a team: assists above, monsters below
  const same=(a,b)=>a.z/b.z>.4&&a.z/b.z<2.5&&Math.abs(a.p-b.p)<.05*a.p&&a.xs.filter(x=>b.xs.some(y=>Math.abs(x-y)<.12*a.p)).length>=Math.min(2,a.xs.length,b.xs.length),out=[];
  const box=(r,xs)=>xs.map(x=>({x:x-r.z/2,y:r.y-r.z/2,z:r.z})),six=n=>Math.min(n,6)-Math.max(0,n-6)*.7;
  for(const a of R)for(const b of R){const dy=b.y-a.y,lo=Math.min(a.z,b.z)/Math.max(a.z,b.z)<.68?.33*Math.max(a.z,b.z):.45*(a.z+b.z);if(dy<lo||dy>1.7*(a.z+b.z)||!same(a,b))continue;const xs=[...a.xs];for(const x of b.xs)if(!xs.some(y=>Math.abs(x-y)<.4*a.p))xs.push(x);xs.sort((p,q)=>p-q);if(xs.length<3)continue;out.push({top:box(a,xs),bot:box(b,xs),p:(a.p+b.p)/2,n:xs.length,s:(six(xs.length)+(a.v+b.v)*.5)*Math.sqrt(Math.max(a.z,b.z))-(dy/Math.max(a.z,b.z))*2})}
  for(const a of R)if(a.xs.length>=4)out.push({top:null,bot:box(a,a.xs),p:a.p,n:a.xs.length,s:(six(a.xs.length)+a.v*.5)*Math.sqrt(a.z)*.62});
  out.sort((a,b)=>b.s-a.s);const near=(m,q)=>Math.abs(m.x-q.x)<.5*q.z&&Math.abs(m.y-q.y)<.5*q.z,uniq=(L,n)=>{const keep=[];for(const o of L){if(keep.length>=n)break;const mine=[...(o.top||[]),...o.bot];if(!keep.some(k=>{const K=[...(k.top||[]),...k.bot];return mine.filter(m=>K.some(q=>near(m,q)&&Math.abs(m.z/q.z-1)<.15)).length>=mine.length*.6}))keep.push(o)}return keep};
  // pairs of rows first, with single rows taking turns so that a plain list of monsters is not starved
  const A=uniq(out.filter(o=>o.top),9),B=uniq(out.filter(o=>!o.top),9),L=[];for(let i=0;i<9;i++){if(A[i])L.push(A[i]);if(i&&B[i-1])L.push(B[i-1])}if(B[8])L.push(B[8]);return L
}
