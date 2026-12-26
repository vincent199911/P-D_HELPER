"""Turns the page into an app for the home screen: works offline and updates by itself."""
import os,hashlib,json
REG='<script>window.PD_LINKED=true;if("serviceWorker" in navigator){let had=navigator.serviceWorker.controller;navigator.serviceWorker.register("sw.js").then(r=>document.addEventListener("visibilitychange",()=>{if(!document.hidden)r.update().catch(()=>{})})).catch(()=>{});navigator.serviceWorker.addEventListener("controllerchange",()=>{if(!had){had=1;return}if(document.getElementById("newver"))return;const b=document.createElement("button");b.id="newver";b.className="go";b.textContent="New monster data is ready. Tap to update";b.style.cssText="position:fixed;z-index:40;left:50%;transform:translateX(-50%);bottom:calc(98px + env(safe-area-inset-bottom,0px));width:max-content;max-width:94vw";b.onclick=()=>location.reload();document.body.append(b)})}navigator.storage?.persist?.()</script>'
SW='''// keeps the app and every icon sheet you have seen on the phone. An update downloads only the files that changed.
const FILES=%s,APP="pd-dex-app",PIC="pd-dex-pictures",SRC="https://mapaler.github.io/PADDashFormation/images/",key=f=>new URL((f==="index.html"?"":f)+"?v="+FILES[f],registration.scope).href;
self.addEventListener("install",e=>e.waitUntil(caches.open(APP).then(c=>Promise.all(Object.keys(FILES).map(async f=>{if(await c.match(key(f)))return;const r=await fetch(key(f),{cache:"reload"});if(!r.ok)throw Error(f);await c.put(key(f),r)}))).then(()=>self.skipWaiting())));
self.addEventListener("activate",e=>e.waitUntil(caches.open(APP).then(async c=>{const keep=new Set(Object.keys(FILES).map(key));for(const r of await c.keys())if(!keep.has(r.url))await c.delete(r)}).then(()=>self.clients.claim())));
self.addEventListener("fetch",e=>{const r=e.request;if(r.method!=="GET")return;
  if(r.url.startsWith(SRC)){e.respondWith(caches.open(PIC).then(async c=>{const h=await c.match(r.url),get=()=>fetch(r.url,{mode:"cors"}).then(n=>{if(n.ok)c.put(r.url,n.clone());return n});if(!h)return get();const age=Date.now()-Date.parse(h.headers.get("date")||0);if(age>6048e5)e.waitUntil(get().catch(()=>{}));return h}).catch(()=>Response.error()));return}
  const u=new URL(r.url);if(u.origin!==location.origin||!r.url.startsWith(registration.scope))return;
  const f=r.mode==="navigate"?"index.html":u.pathname.slice(new URL(registration.scope).pathname.length);if(!FILES[f])return;
  e.respondWith(caches.open(APP).then(async c=>await c.match(key(f))||fetch(r)))});
'''
def wrap(O):
    h=open(O+'/index.html').read()
    def R(a,b):
        nonlocal h
        assert h.count(a)==1,a; h=h.replace(a,b)
    R('<title>P&D Dex</title>','<title>P&D Dex</title><meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#0f2342"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="P&amp;D Dex"><meta name="apple-mobile-web-app-status-bar-style" content="black"><link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-180.png"><link rel="icon" href="icon-192.png">')
    R('<script src="meta.js">',REG+'\n<script src="meta.js">')
    open(O+'/index.html','w').write(h)
    open(O+'/manifest.webmanifest','w').write('{"name":"P&D Dex","short_name":"P&D Dex","start_url":"./","scope":"./","display":"standalone","background_color":"#2a1a0f","theme_color":"#0f2342","icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"}]}')
    files={f:hashlib.sha256(open(f'{O}/{f}','rb').read()).hexdigest()[:12] for f in sorted(os.listdir(O)) if f!='sw.js'}
    open(O+'/sw.js','w').write(SW%json.dumps(files,separators=(',',':')))
    open(O+'/.nojekyll','w').close()
