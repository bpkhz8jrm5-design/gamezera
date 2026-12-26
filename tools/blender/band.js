/* Films the ROCK band: four players in the colours of the game with the instruments of band.py, moving on the beat.
   node tools/blender/band.js band.glb [sheet.png]        (needs playwright)
   Each strip becomes as/<id>.txt and its entry in the A table of rock.html: {src, w, h (one frame), n: {clip: [first, frames]}, foot, cx}. One loop lasts two beats. */
const {chromium} = require('playwright'), fs = require('fs'), http = require('http'), path = require('path'), crypto = require('crypto');
const root = path.join(__dirname, '../..'), TYPE = {js: 'text/javascript'}, [,, GLB, TEST] = process.argv;
const PAGE = `<body style="margin:0"><script src="/lib/gzload.js"></script><script src="/lib/zwear.js"></script><script src="/lib/zchars.js"></script><script type="module">
import * as THREE from '/lib/zthree.js'; import {stage} from '/lib/zshow.js';
const Z = window.ZWEAR, {S, Co, TAU, Q, X, Y, Z: ZR, reach, ez} = Z.MOVE, both = f => { f('Left', 1); f('Right', -1) };
const hit = (p, n, o) => { const u = ((p * n + (o || 0)) % 1 + 1) % 1; return u < .3 ? 1 - ez(u / .3) : ez((u - .3) / .7) };   // height of a stick: 0 = on the skin
/* where the tip of each stick is, and the hands behind it */
const beats = p => { const r = hit(p, 4, .3), l = hit(p, 2, .3); return {R: {tip: [-.4, .69 + .12 * r, .24], hand: [-.27, .57 + .11 * r, .1]}, L: {tip: [.215, .4 + .3 * l, .19], hand: [.2, .47 + .22 * l, .07]}} };
Object.assign(Z.POSES, {
  davul: {d: 1.2, pose(p, s, h) { const B = beats(p), k = hit(p, 2, .3); reach(s, 'Right', B.R.hand, [-1, -.5, -.3]); reach(s, 'Left', B.L.hand, [1, -.5, -.3]); both((n, q) => { s(n + 'UpLeg', Q(X(-1.35 - (q < 0 ? .16 * k : 0)), ZR(q * .42))); s(n + 'Leg', X(1.3)) }); s('Hips', Y(.05 * S(p * TAU))); s('Spine', Q(X(.06 + .05 * k), Y(-.1 + .1 * S(p * TAU)))); s('Head', Q(X(-.06 + .16 * (1 - k)), ZR(.09 * S(p * TAU)))); h.air = 1; h.hop = -.015 - .008 * k }},
  tus: {d: 1.2, pose(p, s, h) { const a = Math.abs(S(p * 2 * TAU)), w = S(p * TAU), k = Math.abs(S(p * TAU)); reach(s, 'Right', [-.13 + .05 * w, .465 + .03 * a, .19], [-1, -.5, -.1]); reach(s, 'Left', [.13 + .05 * w, .465 + .03 * (1 - a), .19], [1, -.5, -.1]); both((n, q) => { s(n + 'UpLeg', Q(X(-.12 - .1 * k), ZR(q * .16))); s(n + 'Leg', X(.24 + .2 * k)); s(n + 'Foot', Q(X(-.12 - .1 * k), ZR(-q * .12))) }); s('Spine', Q(X(.1), ZR(-.1 * w))); s('Head', Q(X(.1 + .12 * Co(p * 2 * TAU)), ZR(.12 * w))) }},
  bas: {d: 1.2, pose(p, s, h) { const w = S(p * TAU), k = Math.abs(w); reach(s, 'Right', [-.06, .4 + .028 * Co(p * 4 * TAU), .2], [-1, -.25, -.1]); reach(s, 'Left', [.165 + .03 * w, .505 + .02 * w, .185], [.5, -1, .1]); s('LeftUpLeg', Q(X(-.16 - .1 * k), ZR(.24 + .06 * w))); s('LeftLeg', X(.3 + .2 * k)); s('LeftFoot', Q(X(-.14 - .1 * k), ZR(-.2))); s('RightUpLeg', Q(X(-.1 - .1 * k), ZR(-.24 + .06 * w))); s('RightLeg', X(.24 + .2 * k)); s('RightFoot', Q(X(-.14 - .1 * k), ZR(.2))); s('Spine', Q(X(.02), Y(.1 * w), ZR(-.07 * w))); s('Head', Q(X(.06 + .16 * Co(p * 2 * TAU)), ZR(.08 * w))) }}
});
const FW = 380, FH = 380, c = document.createElement('canvas'), V = await stage(c, {pedestal: false, dpr: 2, fov: 10}); V.R.setSize(FW, FH, false);
const wh = 1.62, d = wh / 2 / Math.tan(5 * Math.PI / 180), cy = .66, el = .09; V.cam.aspect = 1; V.cam.position.set(0, cy + Math.sin(el) * d, Math.cos(el) * d); V.cam.lookAt(0, cy, 0); V.cam.updateProjectionMatrix();
/* stage light: the lamps hang above and behind */
{ const s = new THREE.Scene(), b = (h, i, x, y, z, w, l) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, l), new THREE.MeshBasicMaterial({color: new THREE.Color(h).multiplyScalar(i), side: THREE.DoubleSide})); q.position.set(x, y, z); q.lookAt(0, 0, 0); s.add(q) }; s.background = new THREE.Color('#2c2244'); b('#fff0d8', 7, 3, 4, 4, 3, 2.4); b('#7fc4ff', 5, -4, 2, 1, 1.6, 3.4); b('#ffffff', 3, 0, 6, 0, 5, 3); b('#ff8a3a', 4, 3, 3, -4, 3, 3); b('#120c22', 1, 0, -5, 0, 9, 9); const g = new THREE.PMREMGenerator(V.R), e = g.fromScene(s, .03).texture; g.dispose(); window.ENVT = e }
{ const a = new THREE.DirectionalLight('#ff9a4a', 1.6); a.position.set(2.4, 2.6, -2.6); V.S.add(a) }
const {GLTFLoader} = THREE, buf = await (await fetch('/band.glb')).arrayBuffer(), G = await new Promise((a, b) => new GLTFLoader().parse(buf, '', a, b)), I = n => { const o = G.scene.getObjectByName(n).clone(true); o.traverse(q => { if (q.isMesh) { q.material = q.material.clone(); q.material.envMap = ENVT; q.material.envMapIntensity = 1; q.frustumCulled = false } }); return o };
const bone = n => { let b = null; V.m.traverse(o => { if (o.isBone && o.name.replace(/^mixamorig:?/, '') === n) b = o }); return b }, v = new THREE.Vector3(), w = new THREE.Vector3();
/* who: clip -> [move, frames, yaw, side step of the picture] */
const WHO = {
  m_davul: {k: 1, add: 'davul', clips: {r: ['davul', 10, 0]}}, m_tus: {k: 3, add: 'klavye', clips: {r: ['tus', 10, -.22]}}, m_bas: {k: 2, hold: 'bas', clips: {r: ['bas', 10, .12]}},
  zera: {k: 0, hold: 'gitar', clips: {r: ['gitar', 10, 0], s: ['gitarsolo', 8, 0], z: ['gitarzip', 2, 0]}}};
window.make = id => { const W = WHO[id], used = []; V.set({fit: 'klasik', acc: [], k: W.k}); V.mx.stopAllAction(); V.m.traverse(o => { if (o.isSkinnedMesh) o.skeleton.pose() }); V.face(0); V.root.updateMatrixWorld(true);
  if (W.hold) { const o = I(W.hold); o.position.set(-.05, .4, .152); o.rotation.z = .5; o.scale.setScalar(1.1); V.root.add(o); o.updateMatrixWorld(true); bone('Spine2').attach(o); used.push(o) }
  if (W.add) { const o = I(W.add); V.root.add(o); used.push(o) } let st = null; if (id === 'm_davul') { st = ['Right', 'Left'].map(() => { const o = I('baget'); V.root.add(o); used.push(o); return o }) }
  const fr = [], n = {}, out = document.createElement('canvas'); for (const q in W.clips) { const [mv, N, yaw] = W.clips[q], a = V.act(mv), D = a.getClip().duration; n[q] = [fr.length, N];
    for (let i = 0; i < N; i++) { V.mx.stopAllAction(); a.reset().setEffectiveWeight(1).play(); V.mx.setTime(Math.max(.0005, D * i / N)); V.face(yaw); V.root.updateMatrixWorld(true);
      if (st) { const B = beats(i / N); ['Right', 'Left'].forEach((h, j) => { const o = st[j], t = B[h[0]].tip; bone(h + 'Hand').getWorldPosition(v); V.root.worldToLocal(v); w.set(...t).sub(v).normalize(); v.addScaledVector(w, .02); o.position.copy(v); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), w) }) }
      V.draw(); const f = document.createElement('canvas'); f.width = FW; f.height = FH; const x = f.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(c, 0, 0, FW, FH); fr.push(f) } }
  used.forEach(o => o.removeFromParent());
  /* the common frame of all pictures of this player */
  let x0 = FW, x1 = 0, y0 = FH, y1 = 0; for (const f of fr) { const D = f.getContext('2d').getImageData(0, 0, FW, FH).data; for (let y = 0; y < FH; y++) for (let x = 0; x < FW; x++) if (D[(y * FW + x) * 4 + 3] > 12) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y) } }
  x0--; y0--; const fw = x1 - x0 + 2, fh = y1 - y0 + 2, cols = 5; out.width = fw * cols; out.height = fh * Math.ceil(fr.length / cols); const g = out.getContext('2d'); fr.forEach((f, i) => g.drawImage(f, x0, y0, fw, fh, i % cols * fw, Math.floor(i / cols) * fh, fw, fh)); v.set(0, 0, 0).project(V.cam);
  return {u: out.toDataURL('image/webp', .86), w: fw, h: fh, c: cols, n, foot: Math.round((1 - v.y) / 2 * FH - y0), cx: Math.round(FW / 2 - x0), px: Math.round(1.17 / wh * FH)} };
window.ready = 1;</script>`;
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); if (u === '/band.html') { r.writeHead(200, {'content-type': 'text/html;charset=utf-8'}); return r.end(PAGE) } fs.readFile(u === '/band.glb' ? GLB : path.join(root, u), (e, b) => { r.writeHead(e ? 404 : 200, {'content-type': TYPE[u.split('.').pop()] || 'application/octet-stream'}); r.end(b) }) }).listen(0, async () => {
  const b = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']}), p = await b.newPage(); p.on('pageerror', e => console.log('page error', e.message)); p.on('console', m => m.type() === 'error' && console.log(m.text()));
  await p.goto(`http://localhost:${srv.address().port}/band.html`); await p.waitForFunction('window.ready'); const F = path.join(root, 'rock.html'); let R = fs.readFileSync(F, 'utf8');
  for (const id of ['m_davul', 'm_tus', 'm_bas', 'zera']) { const o = await p.evaluate(i => window.make(i), id), buf = Buffer.from(o.u.split(',')[1], 'base64'); console.log(id, o.w, o.h, 'foot', o.foot, 'cx', o.cx, buf.length >> 10, 'KB');
    if (TEST) { fs.writeFileSync(`${TEST}/${id}.webp`, buf); continue }
    const name = crypto.createHash('sha1').update(buf).digest('hex').slice(0, 12); fs.writeFileSync(path.join(root, `as/${name}.txt`), buf.toString('base64')); const {u, ...rest} = o, e = `"${id}": ${JSON.stringify({src: `data:image/webp;base64,@@GZA:${name}@@`, ...rest})}`, at = new RegExp(`"${id}": \\{"src": ?"data:image/webp;base64,@@GZA:(\\w+)@@"(?:[^{}]|\\{[^{}]*\\})*\\}`), was = R.match(at); if (was) { R = R.replace(at, () => e); if (was[1] !== name) fs.rmSync(path.join(root, `as/${was[1]}.txt`), {force: true}) } else R = R.replace('const A = {', () => 'const A = {' + e + ', ') }
  if (!TEST) fs.writeFileSync(F, R); await b.close(); process.exit() });
