// Small shell is cached on install; games and their assets are cached the first time they are opened.
const C='gz-v597',AS='gz-assets-1';   // AS: content-addressed files, kept across updates so games are downloaded once
const SHELL=['./','./index.html','./gz-i18n.js','./gz-fx.js','./lib/zwear.js','./lib/zchars.js','./lib/zfx.js','./lib/zflair.js','./lib/zthings.js','./lib/zportal.js','./lib/ztext.js','./lib/zsnowarena.js','./lib/zarena.js','./lib/zlive.js','./lib/zcoach.js','./lib/gzload.js','./lib/zshop.js','./lib/zhub.js','./lib/znet.js','./lib/zroom.js','./lib/znplay.js','./lib/zseason.js','./manifest.webmanifest','./icon-192.png','./icon-512.png','./apple-touch-icon.png','./lib/zmath.js','./lib/ztouch.js','./lib/zjuice.js','./lib/zreward.js','./lib/zchest.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C&&x!==AS).map(x=>caches.delete(x)))).then(()=>trim()).then(()=>self.clients.claim()))});
// old pictures are forgotten first once the store gets big
const trim=()=>caches.open(AS).then(c=>c.keys().then(k=>k.length>1400?Promise.all(k.slice(0,k.length-1000).map(x=>c.delete(x))):0)).catch(()=>{});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
 // a/ and as/ files are content-addressed (name = hash), so the cached copy is always right.
 const fixed=/\/(a|as|gzc)\//.test(u.pathname);
 const net=()=>fetch(r).then(n=>{if(n.ok&&n.status===200){const cp=n.clone();caches.open(fixed?AS:C).then(c=>c.put(r,cp)).catch(()=>{})}return n});
 if(fixed){e.respondWith(caches.match(r,{ignoreSearch:true}).then(c=>c||net()));return}
 // pages and scripts: network first so updates show up; the saved copy when offline or when the line is silent for 3 s
 const kept=()=>caches.match(r,{ignoreSearch:true});
 e.respondWith(new Promise((ok,no)=>{const n=net(),tm=setTimeout(()=>kept().then(c=>{if(c)ok(c)}),3000);n.then(x=>{clearTimeout(tm);ok(x)},er=>{clearTimeout(tm);kept().then(c=>c||(r.mode==='navigate'?caches.match('./index.html'):null)).then(c=>c?ok(c):no(er))})}))});
