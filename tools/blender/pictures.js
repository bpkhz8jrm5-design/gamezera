/* Shop pictures of Zera (outfits, accessories, dances, trails, victory shows, portrait, winter season) and of the other characters, taken with the game's own 3D stage.
   Run it after install.py:  node tools/blender/pictures.js        (needs playwright)
   Writes a/<sha1>.webp files, puts the new names in lib/zshop.js, lib/zwear.js, lib/zseason.js and lib/zchars.js and removes the pictures they replace. */
const {chromium} = require('playwright'), fs = require('fs'), http = require('http'), path = require('path'), crypto = require('crypto');
const root = path.join(__dirname, '../..'), TYPE = {js: 'text/javascript', html: 'text/html', webp: 'image/webp'};
const PAGE = `<body><script src="/lib/gzload.js"></script><script src="/lib/zwear.js"></script><script src="/lib/zchars.js"></script><script src="/lib/zflair.js"></script><script type="module">
import {stage} from '/lib/zshow.js';
let seed = 7; Math.random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const Z = window.ZWEAR, FL = window.ZFLAIR, W = 720, H = 900, VH = 2.4, CY = .72, c = document.createElement('canvas'), V = await stage(c, {pedestal: false, dpr: 1, fov: 12, fur: 16});
V.R.setSize(W, H, false); V.cam.aspect = W / H; const d = VH / 2 / Math.tan(6 * Math.PI / 180); V.cam.position.set(0, CY + .02 * d, d); V.cam.lookAt(0, CY, 0); V.cam.updateProjectionMatrix();
const el = (w, h) => Object.assign(document.createElement('canvas'), {width: w, height: h}), PX = H / VH, ground = H / 2 + CY * PX;
const shot = (l, clip, p, yaw) => { V.set(Z.full({k: 0, fit: 'klasik', acc: [], ...l})); V.mx.stopAllAction(); const a = V.act(clip); a.reset().setEffectiveWeight(1).play(); V.mx.setTime(Math.max(.001, p * a.getClip().duration)); V.face(yaw); V.step(0); V.draw(); const o = el(W, H); o.getContext('2d').drawImage(c, 0, 0); return o };
/* cut to the hero; 'cut' = height (in the model's units) below which nothing is shown */
const fit = (im, w, h, cut) => { const bot = cut == null ? H : Math.round(ground - cut * PX), D = im.getContext('2d').getImageData(0, 0, W, bot).data; let x0 = W, x1 = 0, y0 = H, y1 = 0; for (let y = 0; y < bot; y++) for (let x = 0; x < W; x++) if (D[(y * W + x) * 4 + 3] > 20) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y) }
  const m = 6, s = Math.min((w - 2 * m) / (x1 - x0 + 1), (h - (cut == null ? 2 * m : m)) / (y1 - y0 + 1), h / PX / (cut == null ? 1.25 : .8)), o = el(w, h), g = o.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(im, x0, y0, x1 - x0 + 1, y1 - y0 + 1, (w - (x1 - x0 + 1) * s) / 2, cut == null ? (h - (y1 - y0 + 1) * s) / 2 : h - (y1 - y0 + 1) * s, (x1 - x0 + 1) * s, (y1 - y0 + 1) * s); return o };
const url = o => o.toDataURL('image/webp', .88);
const POSE = [['wave', .55, .2], ['run', 0, .75], ['victory', .07, .2], ['idle', 0, .35], ['kazanma', .7, .1], ['cheer', .3, .1], ['jump punch', .44, .8], ['taunt', .3, .3]];
const AT = {zeybek: [.45, 3.14], selam: [.55, .1], takla: [.5, .4], halay: [.65, .2], aydayuru: [.3, .5], gitar: [.65, .1], zipla: [.17, .1], robot: [.65, .2], firildak: [.65, .2], zafer: [.25, 0], dalga: [.3, 0], disko: [.65, 0], tavuk: [.3, .3], horon: [.3, .1], kartopu: [.55, .4]};
const heroAt = (g, im, x, y, px) => { const s = px / (1.17 * PX); g.drawImage(im, x - W / 2 * s, y - ground * s, W * s, H * s) };
window.make = {
  fit(id) { const [n, p, y] = id === 'klasik' ? ['kazanma', .7, .1] : POSE[Object.keys(Z.OUTFITS).indexOf(id) % POSE.length]; return url(fit(shot({fit: id}, n, p, y), 240, 300)) },
  acc(id) { const s = Z.ACCS[id].s; return url(s === 'back' ? fit(shot({acc: [id]}, 'idle', 0, 2.65), 240, 300) : fit(shot({acc: [id]}, 'idle', 0, s === 'face' ? .25 : .4), 240, 300, s === 'neck' ? .4 : .53)) },
  dance(id) { const [p, y] = AT[id] || [.3, .15]; return url(fit(shot({fit: 'forma'}, id, p, y), 240, 300)) },
  por() { const o = el(246, 474), im = shot({}, 'idle', 0, .22), g = o.getContext('2d'); g.imageSmoothingQuality = 'high'; heroAt(g, im, 123, 466, 447); return url(o) },
  chr(id) { const o = el(246, 474), im = shot({ch: id}, 'idle', 0, .22), g = o.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(fit(im, 246, 474), 0, 0); return url(o) },
  season() { return url(fit(shot({fit: 'buzkral', acc: ['buztac', 'karkanat']}, 'idle', 0, .1), 200, 381)) },
  iz(id) { FL.clear(); const v = 3.4, dt = 1 / 60, im = shot({}, 'run', .0, 1.25), o = el(240, 240), g = o.getContext('2d'); let t = 0; for (; t < 1.2; t += dt) { FL.trail(id, 'pic', t * v, 0, 0, v, 0, dt); FL.step(dt) } const U = 170 / 1.75; FL.c2d(g, (x, y) => [172 + (x - t * v) * U, 214 - y * U, U]); heroAt(g, im, 172, 214, 170); return url(o) },
  win(id) { FL.clear(); const dt = 1 / 60, im = shot({}, 'cheer', .3, 0), o = el(240, 240), g = o.getContext('2d'); for (let t = dt; t < 1.9; t += dt) { FL.win(id, t, dt, 0, 0, 0); FL.step(dt) } const U = 125 / 1.75, at = (x, y, z) => [120 + x * U, 200 - y * U + z * U * .25, U]; FL.c2d(g, at, 'back'); heroAt(g, im, 120, 200, 125); FL.c2d(g, at, 'front'); return url(o) }};
window.list = [...Object.keys(Z.OUTFITS).map(i => ['fit', i]), ...Object.keys(Z.ACCS).map(i => ['acc', i]), ...Object.keys(Z.DANCES).map(i => ['dance', i]), ...Object.keys(FL.TRAILS).filter(i => FL.TRAILS[i]).map(i => ['iz', i]), ...Object.keys(FL.WINS).map(i => ['win', i]), ['por', 'por'], ...Object.keys(Z.CHARS).map(i => ['chr', i]), ['season', 'season']].map(([k, i]) => [k, i, ((k === 'fit' ? Z.OUTFITS : k === 'acc' ? Z.ACCS : k === 'dance' ? Z.DANCES : {})[i] || {}).pic]);
window.ready = 1;</script>`;
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); if (u === '/pictures.html') { r.writeHead(200, {'content-type': 'text/html;charset=utf-8'}); return r.end(PAGE) } fs.readFile(path.join(root, u), (e, b) => { r.writeHead(e ? 404 : 200, {'content-type': TYPE[u.split('.').pop()] || 'application/octet-stream'}); r.end(b) }) }).listen(0, async () => {
  const b = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']}), p = await b.newPage(); p.on('pageerror', e => console.log('page error', e.message));
  await p.goto(`http://localhost:${srv.address().port}/pictures.html`); await p.waitForFunction('window.ready');
  const shop = path.join(root, 'lib/zshop.js'), wear = path.join(root, 'lib/zwear.js'), season = path.join(root, 'lib/zseason.js'), chars = path.join(root, 'lib/zchars.js'); let S = fs.readFileSync(shop, 'utf8'), Wr = fs.readFileSync(wear, 'utf8'), Se = fs.readFileSync(season, 'utf8'), Ch = fs.readFileSync(chars, 'utf8'); const old = [], fresh = new Set(), miss = []; let kb = 0;
  /* the table of one kind can be spread over several literals: "fit":{...} */
  const swap = (kind, id, name) => { let done = 0; if (kind === 'por') S = S.replace(/("por":")(a\/[^"]+)"/, (m, a, f) => { old.push(f); done = 1; return a + name + '"' }); else S = S.replace(new RegExp(`"${kind}":\\{[^}]*\\}`, 'g'), t => t.replace(new RegExp(`("${id}":")(a/[^"]+)"`), (m, a, f) => { old.push(f); done = 1; return a + name + '"' })); return done };
  for (const [kind, id, pic] of await p.evaluate('list')) { const u = await p.evaluate(([k, i]) => window.make[k](i), [kind, id]), buf = Buffer.from(u.split(',')[1], 'base64'), name = `a/${crypto.createHash('sha1').update(buf).digest('hex').slice(0, 12)}.webp`; kb += buf.length / 1024;
    fs.writeFileSync(path.join(root, name), buf); fresh.add(name); if (kind === 'season') Se = Se.replace(/(id: 1,.*?art: ')(a\/[^']+)'/, (m, a, f) => { old.push(f); return a + name + "'" }); else if (kind === 'chr') Ch = Ch.replace(new RegExp(`(const POR = .*?\\b${id}: ')(a/[^']+)'`), (m, a, f) => { old.push(f); return a + name + "'" }); else if (pic) { Wr = Wr.replace(`pic: '${pic}'`, `pic: '${name}'`); old.push(pic) } else if (!swap(kind, id, name)) miss.push(kind + ':' + id) }
  fs.writeFileSync(shop, S); fs.writeFileSync(wear, Wr); fs.writeFileSync(season, Se); fs.writeFileSync(chars, Ch);
  const all = ['.', 'lib'].flatMap(d => fs.readdirSync(path.join(root, d)).filter(f => /\.(js|html|css|webmanifest)$/.test(f)).map(f => fs.readFileSync(path.join(root, d, f), 'utf8'))).join('\n'); let gone = 0;
  for (const f of new Set(old)) if (!fresh.has(f) && !all.includes(f) && fs.existsSync(path.join(root, f))) { fs.unlinkSync(path.join(root, f)); gone++ }
  for (const f of fresh) if (!all.includes(f)) fs.unlinkSync(path.join(root, f));
  console.log(fresh.size, 'pictures,', Math.round(kb), 'KB;', gone, 'old ones removed; no place for:', miss.join(' ') || '-'); await b.close(); process.exit() });
