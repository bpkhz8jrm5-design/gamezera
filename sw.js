// Small shell is cached on install; games and their assets are cached the first time they are opened.
const C='gz-v185';
const SHELL=['./','./index.html','./gz-i18n.js','./gz-fx.js','./lib/zhue.js','./manifest.webmanifest','./icon-192.png','./icon-512.png','./apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
 // a/ and as/ files are content-addressed (name = hash), so the cached copy is always right.
 const fixed=/\/(a|as|gzc)\//.test(u.pathname);
 const net=()=>fetch(r).then(n=>{if(n.ok){const cp=n.clone();caches.open(C).then(c=>c.put(r,cp))}return n});
 if(fixed){e.respondWith(caches.match(r,{ignoreSearch:true}).then(c=>c||net()));return}
 // pages and scripts: network first so updates show up, cache when offline
 e.respondWith(net().catch(()=>caches.match(r,{ignoreSearch:true}).then(c=>c||caches.match('./index.html'))))});
