/* GAMEZERA 3D costumes: hats, glasses, wings and capes that ride on the skeleton.
   Works on any character that uses the Mixamo bone names (Blaze, Pofi, ...).
   Items are built from three.js shapes (nothing to download), or loaded from a .glb
   when an item has `glb` (a costume made in Tripo/Blender: centered, Y up, facing +Z).
   The ids match the hub shop accessories (ZG.acc()), so what the player equips there
   shows up on their 3D character. */
import * as THREE from './zthree.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({color, roughness: .45, ...o});
const GOLD = () => std('#ffcf3f', {metalness: .75, roughness: .25, emissive: '#5a3a00', emissiveIntensity: .35});
const TX = {};
function stripeTex(a, b, n = 6, vertical = false) {
  const k = a + b + n + vertical; if (TX[k]) return TX[k];
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
  for (let i = 0; i < n; i++) { x.fillStyle = i % 2 ? b : a; if (vertical) x.fillRect(i * 64 / n, 0, 64 / n + 1, 64); else x.fillRect(0, i * 64 / n, 64, 64 / n + 1) }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return TX[k] = t }
function rainbowTex() {
  if (TX.rb) return TX.rb; const c = document.createElement('canvas'); c.width = 8; c.height = 128; const x = c.getContext('2d');
  const g = x.createLinearGradient(0, 0, 0, 128); ['#ff3b6b', '#ff9a3c', '#ffe23c', '#4ce06a', '#3cb8ff', '#8a5cff'].forEach((col, i) => g.addColorStop(i / 5, col));
  x.fillStyle = g; x.fillRect(0, 0, 8, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return TX.rb = t }
function star(ro, ri, n = 5) { const s = new THREE.Shape(); for (let i = 0; i <= n * 2; i++) { const r = i % 2 ? ri : ro, a = Math.PI / 2 + i * Math.PI / n; const px = Math.cos(a) * r, py = Math.sin(a) * r; i ? s.lineTo(px, py) : s.moveTo(px, py) } return s }

/* Each builder gets the fitted body box B and returns a Group placed in model space
   (Y up, facing +Z, at rest pose). `bone` says which bone it follows. */
export const COSTUMES = {
  crown: {slot: 'head', bone: 'Head', build(B) { const s = B.hw, g = new THREE.Group(), m = GOLD();
    const ring = new THREE.Mesh(new THREE.CylinderGeometry(.3 * s, .28 * s, .15 * s, 24, 1, true), m); ring.material.side = THREE.DoubleSide; g.add(ring);
    for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2, sp = new THREE.Mesh(new THREE.ConeGeometry(.05 * s, .16 * s, 6), m); sp.position.set(Math.sin(a) * .29 * s, .15 * s, Math.cos(a) * .29 * s); g.add(sp);
      const gem = new THREE.Mesh(new THREE.SphereGeometry(.03 * s, 8, 6), std(['#ff3fd0', '#36d6ff', '#7dff5a'][i % 3], {emissive: '#222'})); gem.position.set(Math.sin(a) * .305 * s, 0, Math.cos(a) * .305 * s); g.add(gem) }
    g.position.set(B.hc.x, B.top - .1 * s, B.hc.z); return g }},
  cap: {slot: 'head', bone: 'Head', build(B) { const s = B.hw, g = new THREE.Group(), m = std('#ff3fd0', {emissive: '#5a0040', emissiveIntensity: .4});
    const dome = new THREE.Mesh(new THREE.SphereGeometry(.53 * s, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), m); dome.scale.y = .8; g.add(dome);
    const brim = new THREE.Mesh(new THREE.CylinderGeometry(.3 * s, .3 * s, .035 * s, 24), std('#36d6ff', {emissive: '#004a5a', emissiveIntensity: .5})); brim.scale.z = 1.2; brim.position.set(0, .01 * s, .42 * s); brim.rotation.x = .12; g.add(brim);
    const btn = new THREE.Mesh(new THREE.SphereGeometry(.05 * s, 8, 6), std('#36d6ff')); btn.position.y = .42 * s; g.add(btn);
    g.position.set(B.hc.x, B.hc.y + .2 * B.hh, B.hc.z); return g }},
  party: {slot: 'head', bone: 'Head', build(B) { const s = B.hw, g = new THREE.Group();
    const cone = new THREE.Mesh(new THREE.ConeGeometry(.2 * s, .55 * s, 20, 1, true), new THREE.MeshStandardMaterial({map: stripeTex('#ffd23f', '#ff4fae', 8, true), roughness: .5, side: THREE.DoubleSide})); cone.position.y = .27 * s; g.add(cone);
    const pom = new THREE.Mesh(new THREE.SphereGeometry(.07 * s, 10, 8), std('#36d6ff')); pom.position.y = .56 * s; g.add(pom);
    g.position.set(B.hc.x + .1 * s, B.top - .07 * s, B.hc.z); g.rotation.z = -.28; return g }},
  phones: {slot: 'ears', bone: 'Head', build(B) { const s = B.hw, g = new THREE.Group(), m = std('#2a1f45', {roughness: .3});
    const band = new THREE.Mesh(new THREE.TorusGeometry(.55 * s, .045 * s, 8, 28, Math.PI), m); g.add(band);
    for (const k of [-1, 1]) { const cup = new THREE.Mesh(new THREE.CylinderGeometry(.15 * s, .15 * s, .12 * s, 20), std('#ff4fae', {emissive: '#ff2a9a', emissiveIntensity: .5})); cup.rotation.z = Math.PI / 2; cup.position.x = k * .53 * s; g.add(cup) }
    g.position.set(B.hc.x, B.hc.y, B.hc.z); return g }},
  glasses: {slot: 'face', bone: 'Head', build(B) { const s = B.hw, g = new THREE.Group(), geo = new THREE.ExtrudeGeometry(star(.14 * s, .07 * s), {depth: .03 * s, bevelEnabled: false}), m = GOLD();
    const lens = std('#ff3fd0', {transparent: true, opacity: .55, emissive: '#ff3fd0', emissiveIntensity: .4});
    for (const k of [-1, 1]) { const f = new THREE.Mesh(geo, m); f.position.x = k * .19 * s; g.add(f); const l = new THREE.Mesh(new THREE.CircleGeometry(.08 * s, 16), lens); l.position.set(k * .19 * s, 0, .032 * s); g.add(l) }
    const br = new THREE.Mesh(new THREE.BoxGeometry(.12 * s, .025 * s, .025 * s), m); br.position.set(0, .03 * s, .02 * s); g.add(br);
    g.position.set(B.hc.x, B.eyeY, B.front + .01 * s); return g }},
  horns: {slot: 'head2', bone: 'Head', build(B) { const s = B.hw, g = new THREE.Group(), m = std('#e8203c', {emissive: '#5a0010', emissiveIntensity: .5, roughness: .3});
    for (const k of [-1, 1]) { const h = new THREE.Mesh(new THREE.ConeGeometry(.075 * s, .3 * s, 12), m); h.position.set(k * .22 * s, .1 * s, 0); h.rotation.z = -k * .45; g.add(h) }
    g.position.set(B.hc.x, B.top - .12 * s, B.hc.z + .04 * s); return g }},
  wings: {slot: 'back', bone: 'Spine2', build(B) { const s = Math.max(B.tw, B.hw * .8) * 1.5, g = new THREE.Group();
    const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.bezierCurveTo(.25, .35, .7, .45, .95, .3); sh.bezierCurveTo(.75, .2, .8, .05, .65, -.05); sh.bezierCurveTo(.55, -.15, .4, -.25, .2, -.3); sh.bezierCurveTo(.12, -.18, .05, -.08, 0, 0);
    const geo = new THREE.ExtrudeGeometry(sh, {depth: .03, bevelEnabled: true, bevelSize: .02, bevelThickness: .02, bevelSegments: 2}); geo.scale(s * .9, s * .9, s * .9);
    const m = std('#ffffff', {emissive: '#9fd8ff', emissiveIntensity: .35, roughness: .6});
    for (const k of [-1, 1]) { const piv = new THREE.Group(), w = new THREE.Mesh(geo, m); if (k < 0) w.scale.x = -1; piv.add(w); piv.position.x = k * .06 * s; piv.rotation.y = k * -.35; piv.userData.flap = k; g.add(piv) }
    g.position.set(B.bc.x, B.sy - .2 * B.th, B.back - .01 * s); return g }},
  cape: {slot: 'back2', bone: 'Spine2', build(B) { const s = B.tw, g = new THREE.Group(), h = B.sy - .02;
    const geo = new THREE.PlaneGeometry(s * 1.05, h * .9, 1, 6); geo.translate(0, -h * .45, 0);
    const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const t = -p.getY(i) / h; p.setX(i, p.getX(i) * (1 + t * .35)) }
    const cape = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({map: rainbowTex(), roughness: .7, side: THREE.DoubleSide})); cape.rotation.x = .18; cape.userData.sway = 1; g.add(cape);
    g.position.set(B.bc.x, B.sy, B.back - .03 * s); return g }},
};
export const IDS = Object.keys(COSTUMES);

/* Measure the head and torso of a skinned model at rest (model space). */
export function fit(model) {
  model.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(model.matrixWorld).invert();
  const H = new THREE.Box3(), T = new THREE.Box3(), v = new THREE.Vector3(), m = new THREE.Matrix4(); let mesh = null;
  model.traverse(o => { if (o.isSkinnedMesh && !mesh) mesh = o });
  if (!mesh) return null;
  const bones = mesh.skeleton.bones, bi = n => bones.findIndex(b => b.name.replace(/^mixamorig:?/, '') === n);
  const head = bi('Head'), torso = new Set(['Spine', 'Spine1', 'Spine2'].map(bi));
  const P = mesh.geometry.attributes.position, J = mesh.geometry.attributes.skinIndex, Wt = mesh.geometry.attributes.skinWeight;
  m.multiplyMatrices(inv, mesh.matrixWorld);
  for (let i = 0; i < P.count; i++) { let best = 0, bw = -1; for (let k = 0; k < 4; k++) { const w = Wt.getComponent(i, k); if (w > bw) { bw = w; best = J.getComponent(i, k) } }
    if (best === head) H.expandByPoint(v.fromBufferAttribute(P, i).applyMatrix4(m)); else if (torso.has(best)) T.expandByPoint(v.fromBufferAttribute(P, i).applyMatrix4(m)) }
  const hc = H.getCenter(new THREE.Vector3()), hs = H.getSize(new THREE.Vector3()), bc = T.getCenter(new THREE.Vector3()), ts = T.getSize(new THREE.Vector3());
  return {hc, hw: hs.x, hh: hs.y, top: H.max.y, front: H.max.z, eyeY: hc.y - hs.y * .02, bc, tw: ts.x, th: ts.y, sy: T.max.y, back: T.min.z, bones, bi} }

const GLBC = new Map();
/* Put costumes on an Avatar-like object {model}. Returns {list, top} where top is the
   highest point (model space) so name tags / halos can sit above a tall hat. */
export function dress(model, ids, loadGLB) {
  const B = model.userData.zfit || (model.userData.zfit = fit(model)); if (!B) return {list: [], top: 0};
  const used = new Set(), list = []; let top = B.top;
  for (const id of ids || []) { const d = COSTUMES[id]; if (!d || used.has(d.slot)) continue; used.add(d.slot);
    const bone = B.bones[B.bi(d.bone)]; if (!bone) continue;
    let g;
    if (d.glb && loadGLB) { g = new THREE.Group(); const k = d.glb, pos = d.place ? d.place(B) : B.hc; g.position.copy(pos); if (!GLBC.has(k)) GLBC.set(k, loadGLB(k).catch(() => null));
      GLBC.get(k).then(gl => { if (!gl) return; const o = gl.scene.clone(true), bx = new THREE.Box3().setFromObject(o), sc = (d.fit || 1) * B.hw / Math.max(1e-6, bx.max.x - bx.min.x); o.scale.setScalar(sc); o.position.set(-(bx.min.x + bx.max.x) / 2 * sc, -bx.min.y * sc, -(bx.min.z + bx.max.z) / 2 * sc); o.traverse(q => { if (q.isMesh) q.castShadow = true }); g.add(o) }) }
    else g = d.build(B);
    g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false } });
    model.add(g); g.updateMatrixWorld(true); const bb = new THREE.Box3().setFromObject(g); if (!bb.isEmpty()) top = Math.max(top, bb.applyMatrix4(model.matrixWorld.clone().invert()).max.y);
    bone.attach(g); list.push(g) }
  return {list, top} }
/* small idle motion: wings flap, cape sways */
export function animateCostumes(list, t, speed = 0) {
  for (const g of list) g.traverse(o => { if (o.userData.flap) o.rotation.y = o.userData.flap * (-.35 + Math.sin(t * 6) * .25);
    if (o.userData.sway) o.rotation.x = .18 + Math.min(.9, speed * .09) + Math.sin(t * 3.2) * .05 }) }

/* Recolor a plain-colored body (Pofi) on the GPU: rotates the hue of saturated pixels only,
   so the black eyes stay black. hue in turns (0..1). */
export function tintBody(model, hue, sat = 1) {
  model.traverse(o => { if (!o.isSkinnedMesh || !o.material) return; const mt = o.material;
    mt.userData.hue = {value: hue}; mt.userData.sat = {value: sat};
    mt.onBeforeCompile = sh => { sh.uniforms.zHue = mt.userData.hue; sh.uniforms.zSat = mt.userData.sat;
      sh.fragmentShader = 'uniform float zHue; uniform float zSat;\n' + sh.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      { vec3 c = diffuseColor.rgb; float mx = max(c.r, max(c.g, c.b)), mn = min(c.r, min(c.g, c.b)), s = mx > 0. ? (mx - mn) / mx : 0.;
        float a = zHue * 6.2831853, k = smoothstep(.18, .35, s); vec3 kk = vec3(.57735);
        vec3 r = c * cos(a) + cross(kk, c) * sin(a) + kk * dot(kk, c) * (1. - cos(a));
        float l = dot(r, vec3(.299, .587, .114)); r = mix(vec3(l), r, zSat);
        diffuseColor.rgb = mix(c, max(r, 0.), k); }`) };
    mt.customProgramCacheKey = () => 'zhue'; mt.needsUpdate = true }) }
