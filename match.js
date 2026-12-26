// Finds which monster an icon in a picture is. Runs in a worker so the page stays smooth.
// Each icon has a small fingerprint (20x16 brightness, 5x4 colour, and which parts are see-through).
function matcher(){
  const X0=.12,X1=.88,Y0=.10,Y1=.76,NF=320,NC=80,NH=20,CW=3;let N=0,ids,G,M,C,CM,P,W,WP,nP,S,pen,hub,cov,ok;
  const load=rows=>{N=rows.reduce((n,r)=>n+r[0].length,0);ids=new Int32Array(N);G=new Uint8Array(N*NF);M=new Float32Array(N*NF);C=new Float32Array(N*40);CM=new Float32Array(N*NH);P=new Float32Array(N*120);W=new Float32Array(N*120);WP=new Float32Array(N*120);nP=new Float32Array(N);S=new Float32Array(N);pen=new Float32Array(N);hub=new Float32Array(N);cov=new Float32Array(N);let k=0,mx=0;
    for(const [I,b,h] of rows){const s=atob(b);for(let q=0;q<I.length;q++,k++){const o=q*240;ids[k]=I[q];hub[k]=(h?h[q]:0)/1000;let c=0;
      for(let i=0;i<NF;i++){const v=s.charCodeAt(o+(i>>1));G[k*NF+i]=((i&1)?v&15:v>>4)*17;const x=i%20,y=i/20|0,p=y<4&&x<5?.3:y<4&&x>=8?.5:1,m=(s.charCodeAt(o+200+(i>>3))>>(7-(i&7))&1)*p;M[k*NF+i]=m;c+=m}cov[k]=c/NF;mx=Math.max(mx,cov[k]);
      for(let i=0;i<40;i++)C[k*40+i]=s.charCodeAt(o+160+i)-128;
      let sw=0,sm=0;for(let i=0;i<NC;i++){const x=i%10,y=i/10|0;let w=0,g=0;for(let a=0;a<2;a++)for(let e=0;e<2;e++){const j=(y*2+a)*20+x*2+e,m=M[k*NF+j];w+=m;g+=m*G[k*NF+j]}P[k*120+i]=g/Math.max(w,.01);W[k*120+i]=w/4;sw+=w/4;sm+=P[k*120+i]*w/4}
      S[k]=Math.max(sw,1);const mu=sm/S[k];for(let i=0;i<NC;i++)P[k*120+i]-=mu;
      for(let i=0;i<NH;i++){const x=i%5,y=i/5|0;let w=0;for(let a=0;a<4;a++)for(let e=0;e<4;e++)w+=M[k*NF+(y*4+a)*20+x*4+e];CM[k*NH+i]=w/16;for(const z of[0,20]){P[k*120+NC+z+i]=C[k*40+z+i];W[k*120+NC+z+i]=w/16*CW}}
      let n=0;for(let i=0;i<120;i++){const j=k*120+i;WP[j]=W[j]*P[j];n+=WP[j]*P[j]}nP[k]=n}}
    for(let i=0;i<N;i++){pen[i]=.06*(1-cov[i]/mx)+hub[i];}
  };
  // picture as running sums, so the mean of any box is quick
  let I=null,IW=0,IH=0;const pic=(d,w,h)=>{IW=w;IH=h;I=new Float64Array((w+1)*(h+1)*3);for(let y=0;y<h;y++){let r=0,g=0,b=0;for(let x=0;x<w;x++){const p=(y*w+x)*4;r+=d[p];g+=d[p+1];b+=d[p+2];const o=((y+1)*(w+1)+x+1)*3,u=(y*(w+1)+x+1)*3;I[o]=I[u]+r;I[o+1]=I[u+1]+g;I[o+2]=I[u+2]+b}}};
  const K=new Float64Array(21*17*3),XA=new Int32Array(21),XU=new Float64Array(21);
  const grid=(x,y,z,gx,gy)=>{const L=x+X0*z,T=y+Y0*z,w=(X1-X0)*z/gx,h=(Y1-Y0)*z/gy,W3=(IW+1)*3,A=1/(w*h),o=new Float64Array(gx*gy*3),n=gx+1;
    for(let i=0;i<=gx;i++){const v=Math.min(IW,Math.max(0,L+i*w)),a=Math.min(IW-1,v|0);XA[i]=a*3;XU[i]=v-a}
    for(let j=0,k=0;j<=gy;j++){const v=Math.min(IH,Math.max(0,T+j*h)),b=Math.min(IH-1,v|0),t=v-b,r=b*W3;for(let i=0;i<=gx;i++){const p=r+XA[i],q=p+W3,u=XU[i];for(let c=0;c<3;c++,k++){const e=I[p+c],f=I[q+c];K[k]=(e+(I[p+3+c]-e)*u)*(1-t)+(f+(I[q+3+c]-f)*u)*t}}}
    for(let j=0,k=0;j<gy;j++)for(let i=0;i<gx;i++){const p=(j*n+i)*3,q=p+n*3;for(let c=0;c<3;c++,k++)o[k]=(K[q+3+c]-K[q+c]-K[p+3+c]+K[p+c])*A}return o};
  const desc=(x,y,z)=>{if(z<16||x<-z*.1||y<-z*.1||x+z*.9>IW||y+z*.76>IH)return null;const f0=grid(x,y,z,20,16),f=new Float32Array(320);for(let i=0,k=0;i<320;i++,k+=3)f[i]=.299*f0[k]+.587*f0[k+1]+.114*f0[k+2];let u=0,v=0;for(const t of f){u+=t;v+=t*t}if(v/320-(u/320)**2<50)return null;const c=grid(x,y,z,5,4),q=new Float32Array(120);for(let i=0;i<NC;i++){const a=i%10*2,b=(i/10|0)*2;q[i]=(f[b*20+a]+f[b*20+a+1]+f[b*20+20+a]+f[b*20+21+a])/4}for(let i=0,k=0;i<20;i++,k+=3){const r=c[k],b=c[k+2],l=.299*r+.587*c[k+1]+.114*b;q[NC+i]=(b-l)*.564;q[NC+20+i]=(r-l)*.713}return{f,q}};
  const coarse=(q,out)=>{const q2=q.map(v=>v*v);for(let k=0;k<N;k++){if(cov[k]<=.15){out[k]=9;continue}const o=k*120;let n=0,m=0,e=0;for(let i=0;i<NC;i++){const w=W[o+i];n+=WP[o+i]*q[i];m+=w*q[i];e+=w*q2[i]}for(let i=NC;i<120;i++){n+=WP[o+i]*q[i];e+=W[o+i]*q2[i]}m/=S[k];out[k]=1-n/Math.sqrt(Math.max(1,nP[k]*(e-m*m*S[k])))+pen[k]}};
  const E=new Float32Array(NF),w2=new Float32Array(NF);
  const fine=(k,d)=>{const o=k*NF,f=d.f;let r=0,u=null;for(let it=0;it<2;it++){const w=it?w2:null;let t=0,a=0,b=0;for(let i=0;i<NF;i++){const m=w?w[i]:M[o+i];t+=m;a+=m*G[o+i];b+=m*f[i]}t=Math.max(t,1);a/=t;b/=t;let vg=0,vq=0,c=0;for(let i=0;i<NF;i++){const m=w?w[i]:M[o+i],g=G[o+i]-a,q=f[i]-b;vg+=m*g*g;vq+=m*q*q;c+=m*g*q}r=c/Math.sqrt(Math.max(1,vg*vq));if(!it){const s=Math.min(2,Math.max(.5,Math.sqrt(vq/Math.max(vg,1))));for(let i=0;i<NF;i++)E[i]=M[o+i]?Math.abs(f[i]-b-s*(G[o+i]-a)):0;u=Float32Array.from(E).sort()[Math.floor(.85*(NF-1))];for(let i=0;i<NF;i++)w2[i]=E[i]<=u?M[o+i]:0}}
    let s=0,n=0;for(let i=0;i<NH;i++){const w=CM[k*NH+i],x=C[k*40+i]-d.q[NC+i],y=C[k*40+20+i]-d.q[NC+20+i];s+=w*(x*x+y*y);n+=2*w}return 1-r+Math.sqrt(s/Math.max(n,1))/128*1.2+pen[k]};
  // box is roughly right; look around it for the best fit
  const find=(x,y,z,near)=>{const cx=x+z/2,cy=y+z/2,A=new Map(),out=new Float32Array(N),step=near===2?.03:near?.05:.1,R=near?1:2;
    for(const s of near===2?[.97,1.03]:near?[.93,1,1.07]:[.78,.88,1,1.13,1.27])for(let i=-R;i<=R;i++)for(let j=-R;j<=R;j++){const p=[cx-z*s/2+i*step*z,cy-z*s/2+j*step*z,z*s],d=desc(...p);if(!d)continue;coarse(d.q,out);const top=[];for(let k=0;k<N;k++){const v=out[k];if(top.length<14||v<top[top.length-1][0]){let t=top.length;while(t&&top[t-1][0]>v)t--;top.splice(t,0,[v,k]);if(top.length>14)top.pop()}}for(const [v,k] of top)if(!(A.get(k)?.[0]<=v))A.set(k,[v,p])}
    const B=new Map();const L=[...A].sort((a,b)=>a[1][0]-b[1][0]).slice(0,near?90:260),by=new Map();for(const [k,[,p]] of L)(by.get(p)||by.set(p,[]).get(p)).push(k);
    const go=(p,ks,sc,ds,sf)=>{for(const s of sf)for(const i of ds)for(const j of ds){const q=[p[0]+i*sc*z-(s-1)*p[2]/2,p[1]+j*sc*z-(s-1)*p[2]/2,p[2]*s],d=desc(...q);if(d)for(const k of ks){const v=fine(k,d);if(!(B.get(k)?.[0]<=v))B.set(k,[v,q])}}};
    for(const [p,ks] of by)near?go(p,ks,.025,[-1,0,1],[1]):go(p,ks,.05,[-1,0,1],[.94,1,1.06]);
    for(const [k,[,p]] of [...B].sort((a,b)=>a[1][0]-b[1][0]).slice(0,14))go(p,[k],.02,[-1,0,1],[.97,1,1.03]);
    return[...B].sort((a,b)=>a[1][0]-b[1][0]).slice(0,8).map(([k,[v,p]])=>({id:ids[k],s:+v.toFixed(3),p}))};
  // whole picture: find the team, then name every icon in it
  const good=r=>r.length&&(r[0].s<.17||r[0].s<.24&&(!r[1]||r[1].s-r[0].s>.05)),md=a=>[...a].sort((x,y)=>x-y)[a.length>>1];
  const team=(B,from,tell)=>{const memo=new Map();for(let b=from;b<B.length;b++){const o=B[b],rows=[o.top,o.bot].map(r=>r&&r.slice(0,6).map(q=>({q,r:null}))),all=rows.filter(Boolean).flat();let n=0;const ask=c=>{if(c.r)return;const z=c.q.z,k=[c.q.x/z/.06|0,c.q.y/z/.06|0,Math.log(z)/.05|0]+'';if(!memo.has(k))memo.set(k,find(c.q.x,c.q.y,z,1));c.r=memo.get(k);tell(++n,all.length)},tr=[rows[1][1],rows[0]?.[1],rows[1][3],rows[0]?.[3],rows[1][2],rows[0]?.[2]].filter(Boolean);for(const c of tr)ask(c);if(!tr.some(c=>good(c.r)))continue;for(const c of all)ask(c);
      const ok=all.filter(c=>good(c.r));if(ok.length<Math.max(2,all.length*.3))continue;if(rows[0]&&!rows[0].some(c=>good(c.r))&&rows[1].filter(c=>good(c.r)).length>=2)rows[0]=null;else if(rows[0]&&!rows[1].some(c=>good(c.r))){rows[1]=rows[0];rows[0]=null}
      // the certain icons show how far the outlines were off: move every box by that much
      const off=rows.map(r=>{const g=r?.filter(c=>good(c.r))||[],u=g.length>1?g:ok;return[0,1,2].map(i=>md(u.map(c=>i<2?(c.r[0].p[i]-c.q[i?'y':'x'])/c.q.z:c.r[0].p[2]/c.q.z)))}),fix=(q,i)=>({x:q.x+off[i][0]*q.z,y:q.y+off[i][1]*q.z,z:q.z*off[i][2]});
      const again=c=>{const f=c.q=fix(c.q,c.i),r=find(f.x,f.y,f.z,2);if(!c.r?.length||r[0]&&r[0].s<=c.r[0].s+.01)c.r=r};
      rows.forEach((r,i)=>r?.forEach(c=>{c.i=i;if(!good(c.r)||c.r[0].s>.12)again(c)}));
      // a team is six wide: when a column was missed, take the side that really holds icons
      const add=side=>rows.map((r,i)=>{if(!r)return null;const e=side>0?r[r.length-1]:r[0],q={x:e.q.x+side*o.p,y:e.q.y,z:e.q.z};if(q.x<-.08*q.z||q.x+q.z>IW+.08*q.z)return null;return{q,i,r:find(q.x,q.y,q.z,2)}}),val=a=>{const g=a.filter(Boolean);return g.length&&g.some(c=>good(c.r))?g.reduce((t,c)=>t+(c.r[0]?.s??1),0)/g.length:9};
      // the game's own team screen: four subs in a row, the leader apart on the left, small assists over the lower edge, the friend top right
      if(!rows[0]&&rows[1].length===4){const S=rows[1],h=o.p,c0=S[0].q,cx=q=>q.x+q.z/2,cy=q=>q.y+q.z/2,Y=md(S.map(c=>cy(c.q))),Z=md(S.map(c=>c.q.z)),at=(x,y,z)=>{const q={x:x-z/2,y:y-z/2,z};let r=find(q.x,q.y,q.z,1);if(!good(r)){const f=find(q.x,q.y,q.z);if(f[0]&&(!r[0]||f[0].s<r[0].s))r=f}return{q,r}},l=at(cx(c0)-1.375*h,Y,Z);
        if(good(l.r)){const m=[l,...S],f=at(cx(S[3].q)+.165*h,Y-1.135*h,.66*h),w=m.map(c=>{const a=at(cx(c.q),Y+.44*h,.485*h);return good(a.r)&&(!a.r[1]||a.r[1].s-a.r[0].s>.05)?a:null});return{b,game:1,top:w.some(Boolean)?w:null,bot:[...m,good(f.r)?f:null]}}}
      while(rows[1].length<6){const L=add(-1),K=add(1),l=val(L),k=val(K);if(Math.min(l,k)>.24)break;const w=l<k?L:K;rows.forEach((r,i)=>{if(r)l<k?r.unshift(w[i]||{q:{...r[0].q,x:r[0].q.x-o.p},r:[]}):r.push(w[i]||{q:{...r[r.length-1].q,x:r[r.length-1].q.x+o.p},r:[]})})}
      // no second row was outlined: try the places where people put the small assist icons
      if(!rows[0]){const L=rows[1],z=md(L.map(c=>c.q.z)),pos=[[.47,.53],[.45,.5],[.8,.6],[-.8,.6],[.9,.62],[-.9,.62],[1.03,1],[-1.03,1],[1.35,1],[-1.35,1],[1.6,1],[-1.6,1],[1.15,.8],[-1.15,.8]],cs=[0,L.length>>1,L.length-1],at=(c,[dy,s],m)=>{const e={x:c.q.x+z/2-z*s/2,y:c.q.y+z/2+dy*z-z*s/2,z:z*s};return e.y<-.1*e.z||e.y+e.z>IH+.1*e.z?null:{q:e,r:find(e.x,e.y,e.z,m)}};let best=null;
        for(const p of pos){let n=0,t=0;for(const i of cs){const a=at(L[i],p,1);if(a&&good(a.r)&&a.r[0].s<.2&&(!a.r[1]||a.r[1].s-a.r[0].s>.03)){n++;t+=a.r[0].s}}if(n>=2&&(!best||n>best.n||n===best.n&&t/n<best.t))best={n,t:t/n,p};if(best?.n===3&&best.t<.12)break}
        if(best){const w=L.map(c=>{const a=at(c,best.p,1);return a&&good(a.r)?a:a?{q:a.q,r:a.r[0]&&a.r[0].s<.24?a.r:[]}:null});if(w.filter(c=>c&&c.r.length).length>=2)rows[0]=w}}
      return{b,top:rows[0],bot:rows[1]}}return null};
  return{load,pic,find,team}
}
