/* Arenas modelled and lit in Blender (tools/blender/arena). Their light is already in the pictures, so a phone draws textured
   meshes without any lamp maths; only the players and the things that move are lit live and throw live shadows. */
export function arenas(Z) { const {THREE, loadGLB, loadImg, LO} = Z;
/* one baked picture; on the low setting it is halved to save memory */
async function bakedTex(src) { let i = await loadImg(src); if (!i) throw new Error('arena ' + src); if (LO()) { const c = document.createElement('canvas'); c.width = i.width >> 1; c.height = i.height >> 1; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, c.width, c.height); i = c }
  const t = new THREE.Texture(i); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = LO() ? 1 : 4; t.needsUpdate = true; return t }
/* geometry by name, already turned into the game's space */
async function shapes(src) { const g = await loadGLB(src), o = {}; g.scene.updateMatrixWorld(true); g.scene.traverse(m => { if (m.isMesh) { const n = (m.parent.name || m.name).replace(/\.?\d{3}$/, '');   // gltfpack names the parent; Blender may add .001
     o[n] = m.geometry.clone(); const a = o[n].attributes; for (const k in a) if (k !== 'color' && !(a[k].array instanceof Float32Array) || a[k].isInterleavedBufferAttribute) { const s = a[k], f = new Float32Array(s.count * s.itemSize); for (let i = 0; i < s.count; i++) for (let j = 0; j < s.itemSize; j++) f[i * s.itemSize + j] = s.getComponent(i, j); o[n].setAttribute(k, new THREE.BufferAttribute(f, s.itemSize)) } o[n].applyMatrix4(m.matrixWorld) } }); return o }
const baked = (map, o = {}) => new THREE.MeshBasicMaterial({map, toneMapped: false, ...o});
function fixed(W, g, m, order = 0) { const o = new THREE.Mesh(g, m); o.matrixAutoUpdate = false; o.renderOrder = order; o.userData.live = true; W.scene.add(o); return o }
/* the same baked thing many times: list of [x, y, z, scale] */
function plant(W, g, m, list) { const o = new THREE.InstancedMesh(g, m, list.length), d = new THREE.Object3D(); list.forEach(([x, y, z, s], i) => { d.position.set(x, y, z); d.scale.setScalar(s); d.updateMatrix(); o.setMatrixAt(i, d.matrix) }); o.computeBoundingSphere(); o.matrixAutoUpdate = false; W.scene.add(o); return o }
/* catches the live shadows of players and presents on the baked floor */
function catcher(W, w, h, y = .024, color = '#1c2f78', opacity = .42) { if (LO()) return null; const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({color, opacity, depthWrite: false, toneMapped: false})); o.position.y = y; o.receiveShadow = true; o.renderOrder = 0; W.scene.add(o); return o }
/* fairy lights: list of [x, y, z, colour]; they twinkle on the graphics card, all in one draw */
function bulbs(W, list, cols, r = .085, parent = W.scene) { const g = new THREE.SphereGeometry(r, 8, 6), t = {value: 0}, m = new THREE.MeshBasicMaterial({toneMapped: false}); g.scale(1, 1.25, 1); m.onBeforeCompile = s => { s.uniforms.bt = t; s.vertexShader = 'uniform float bt;\n' + s.vertexShader.replace('#include <color_vertex>', '#include <color_vertex>\n{ float k = float(gl_InstanceID); vColor.rgb *= .75 + .55 * max(0., sin(bt * 2.6 + k * 2.1)); vColor.rgb += .22 * max(0., normal.y); }') };
  const o = new THREE.InstancedMesh(g, m, list.length), d = new THREE.Matrix4(), c = new THREE.Color(); list.forEach(([x, y, z, k], i) => { o.setMatrixAt(i, d.makeTranslation(x, y, z)); o.setColorAt(i, c.set(cols[k])) }); o.frustumCulled = false; W.upd.push((dt, tm) => { t.value = tm }); parent.add(o); return o }
return {bakedTex, shapes, baked, fixed, plant, catcher, bulbs} }
