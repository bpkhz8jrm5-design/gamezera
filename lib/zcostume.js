/* GAMEZERA wardrobe for the three.js games and the hub shop: puts the outfits, accessories and dances
   of lib/zwear.js (window.ZWEAR) on a skinned Zera model. */
import * as THREE from './zthree.js';
const Z = () => window.ZWEAR, short = n => n.replace(/^mixamorig:?/, '');
export const IDS = Object.keys(Z() ? Z().ACCS : {});
const GEO = {}; function geo(id) { if (GEO[id]) return GEO[id]; const m = Z().accMesh(id); if (!m) return null; const g = new THREE.BufferGeometry(), c = new THREE.Color(), col = new Float32Array(m.C.length);
  for (let i = 0; i < m.C.length; i += 3) { c.setRGB(m.C[i] / 255, m.C[i + 1] / 255, m.C[i + 2] / 255, THREE.SRGBColorSpace); col[i] = c.r; col[i + 1] = c.g; col[i + 2] = c.b }
  g.setAttribute('position', new THREE.BufferAttribute(m.P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(m.N, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); if (m.I) g.setIndex(new THREE.BufferAttribute(m.I, 1)); return GEO[id] = g }
let MAT = null;
/* The model must be in its rest pose. Returns {list, top}: top = highest point in model space, for name tags. */
export function dress(model, ids) { const bones = {}; let mesh = null; model.traverse(o => { if (o.isBone) bones[short(o.name)] = o; if (o.isSkinnedMesh && !mesh) mesh = o }); if (!mesh) return {list: [], top: 0};
  if (!MAT) MAT = new THREE.MeshStandardMaterial({vertexColors: true, roughness: .5, side: THREE.DoubleSide, envMapIntensity: .5}); model.updateMatrixWorld(true); mesh.geometry.computeBoundingBox(); let top = mesh.geometry.boundingBox.max.y; const list = [];
  for (const id of ids || []) { const g = geo(id), d = Z().ACC(id); if (!g || !bones[d.bone || 'Head']) continue; const m = new THREE.Mesh(g, MAT); m.castShadow = true; m.frustumCulled = false; m.userData.d = d; mesh.parent.add(m); m.position.copy(mesh.position); m.quaternion.copy(mesh.quaternion); m.scale.copy(mesh.scale); m.updateMatrixWorld(true); bones[d.bone || 'Head'].attach(m); m.userData.q = m.quaternion.clone(); m.userData.s = m.scale.clone(); list.push(m); top = Math.max(top, Z().accMesh(id).top) }
  return {list, top} }
const QX = new THREE.Quaternion(), AX = new THREE.Vector3(1, 0, 0);
export function animateCostumes(list, t, speed = 0) { for (const m of list) { const d = m.userData.d; if (d.flap) m.scale.x = m.userData.s.x * (1 - .16 * (1 + Math.sin(t * 6)) / 2 * 1.6); if (d.sway) { const a = Math.min(.55, speed * .06) + Math.sin(t * 3.2) * .03; m.quaternion.copy(m.userData.q).multiply(QX.setFromAxisAngle(AX, a)) } } }
/* the body without Zera's head, for the characters that bring their own */
const HL = new WeakMap(); function headless(g) { let h = HL.get(g); if (!h) { h = new THREE.BufferGeometry(); for (const n in g.attributes) h.setAttribute(n, g.attributes[n]); const P = g.attributes.position.array, I = g.index.array, K = []; for (let i = 0; i < I.length; i += 3) if (!Z().isHead(P, I[i], I[i + 1], I[i + 2])) K.push(I[i], I[i + 1], I[i + 2]); h.setIndex(K); HL.set(g, h) } return h }
/* body texture (three) for rider k in outfit fit; made once per look */
const SK = new WeakMap();
export function wearOutfit(model, k, fit, size = 512) { model.traverse(o => { if (!o.isSkinnedMesh || !o.material || !o.material.map) return; const src = o.userData.map0 || (o.userData.map0 = o.material.map); let m = SK.get(src); if (!m) SK.set(src, m = {}); const key = k + fit + size;
    if (!m[key]) { const c = document.createElement('canvas'); c.width = c.height = size; c.getContext('2d').drawImage(src.image, 0, 0, size, size); const A = o.geometry.attributes, cv = Z().bodyTex(c, {P: A.position.array, N: A.normal.array, U: A.uv.array, I: o.geometry.index ? o.geometry.index.array : null}, k, fit, null, null, size);
      const t = new THREE.CanvasTexture(cv); t.flipY = src.flipY; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = src.wrapS; t.wrapT = src.wrapT; t.channel = src.channel; t.anisotropy = 4; m[key] = t }
    o.material.map = m[key]; const g0 = o.userData.geo0 || (o.userData.geo0 = o.geometry); o.geometry = fit.includes('/') ? headless(g0) : g0; o.material.needsUpdate = true }) }
/* three.js clip for a dance (null when it is one of the model's own clips: then use DANCES[id].clip) */
const DC = {}; export function danceClip(id, scene) { if (DC[id]) return DC[id]; const L = []; const walk = (o, par) => { let i = null; if (o.isBone) { i = L.length; L.push({name: o.name, par, t: o.position.toArray(), r: o.quaternion.toArray()}) } for (const c of o.children) walk(c, i == null ? par : i) }; walk(scene, null);
  const c = Z().danceClip(id, L); if (!c) return null; return DC[id] = new THREE.AnimationClip(c.name, c.dur, c.ch.map(h => new (h.path === 'rotation' ? THREE.QuaternionKeyframeTrack : THREE.VectorKeyframeTrack)(L[h.node].name + (h.path === 'rotation' ? '.quaternion' : h.path === 'scale' ? '.scale' : '.position'), h.ti, h.vo))) }
/* Recolor a plain-colored body: kept for old saves, Zera uses wearOutfit */
export function tintBody() {}
