/* GAMEZERA living skin: fur, wet skin, scales, brushed metal, cloth and real eyes for the characters of lib/zchars.js (three.js only; the WebGL games keep the painted look).
   Every vertex carries what it is made of (aK), how long its fur is (aF), where it sits in an eye (aE) and how loosely it hangs (aW: sway, ear).
   life = the uniforms one character shares between body and parts: blink, look, ears, breath. animateLife() moves them. */
import * as THREE from './zthree.js';
export const KIND = {plain: 0, fur: 1, wet: 2, shark: 3, scale: 4, metal: 5, cloth: 6, gold: 7, eye: 8, old: 9, gloss: 10, ice: 11, glow: 12};
const COMMON = `
float zh(vec3 p){ p = fract(p * .3183099 + vec3(.71, .113, .419)); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
vec3 zh3(vec3 p){ return vec3(zh(p), zh(p + 37.2), zh(p + 71.9)); }
float zn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(zh(i), zh(i + vec3(1,0,0)), f.x), mix(zh(i + vec3(0,1,0)), zh(i + vec3(1,1,0)), f.x), f.y), mix(mix(zh(i + vec3(0,0,1)), zh(i + vec3(1,0,1)), f.x), mix(zh(i + vec3(0,1,1)), zh(i + vec3(1,1,1)), f.x), f.y), f.z); }
`;
const VERT = `
uniform vec3 uSway; uniform vec2 uEar; uniform float uBreath;
attribute float aK, aF; attribute vec3 aE; attribute vec2 aW;
varying vec3 vB, vBN, vE; varying float vK, vS, vL;
#ifdef BODY
uniform sampler2D uMask;
#endif
#ifdef SHELL
attribute float aS; uniform float uHat, uLen;
#endif
`;
/* p = the vertex before bones */
const MOVE = `
vB = position; vBN = normal; vS = 0.;
#ifdef BODY
vK = 6.; vE = vec3(0.); vL = .0135; transformed += normal * uBreath * smoothstep(.41, .5, position.y) * smoothstep(.6, .53, position.y) * smoothstep(.13, .07, abs(position.x));
#else
vK = aK; vE = aE; vL = aF;
#endif
#ifdef SHELL
{ vS = aS; vec3 N0 = normalize(normal), C;
#ifdef BODY
float L = texture2D(uMask, uv).r * (position.y > .45 && abs(position.x) > .28 ? .009 : .0135) * smoothstep(.0, .03, position.y); C = abs(position.x) > .1 && position.y > .46 ? vec3(sign(position.x), -.5, 0.) : vec3(0., -1., -.15);
#else
float L = aF * (1. - uHat * smoothstep(.9, .95, position.y)); C = position.y > .6 ? normalize(position - vec3(0., .77, .34)) + vec3(0., -.35, 0.) : normalize(position - vec3(0., .4, 0.));
#endif
L *= uLen; vL = L; C -= N0 * dot(C, N0); float w = zn(position * 34.) - .5, w2 = zn(position * 34. + 9.) - .5; C += (vec3(w, w2, -w) - N0 * dot(vec3(w, w2, -w), N0)) * .9;
transformed += N0 * L * aS * (1. - .25 * aS) + C * L * aS * aS * .75; if (L < .0012) transformed = position - N0 * .004; }
#endif
#ifndef BODY
{ float s = sign(position.x), e = s < 0. ? uEar.x : uEar.y; transformed += uSway * aW.x + vec3(s * .3, -.25, -1.) * e * aW.y; }
#endif
`;
const FRAG = `
varying vec3 vB, vBN, vE; varying float vK, vS, vL;
uniform float uBlink, uHappy, uSkin; uniform vec2 uLook; uniform vec3 uLid; uniform vec4 uEye;
#ifdef BODY
uniform sampler2D uMask;
#endif
` + COMMON + `
float zK, zR, zM, zGlow, zH;
/* relief of a material, in metres */
float relief(float k, vec3 p){
  if (k < .5) return 0.;
  if (k < 1.5) { vec3 d = normalize(p - vec3(0., .77, .34)); vec3 q = p * 210.; q -= d * dot(q, d) * .86; return zn(q) * .0035 + zn(q * 2.3) * .0015; }
  if (k < 2.5) return smoothstep(.35, 1., zn(p * 60.)) * .0011;
  if (k < 3.5) return zn(p * vec3(260., 90., 260.)) * .0005;
  if (k < 4.5) { vec3 q = p * 46.; vec3 i = floor(q), f = fract(q); float a = 9., b = 9.; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) { vec3 g = vec3(x, y, z); vec3 r = g + .5 + (zh3(i + g) - .5) * .62 - f; float d = dot(r, r); if (d < a) { b = a; a = d; } else if (d < b) b = d; } return smoothstep(.0, .34, sqrt(b) - sqrt(a)) * .0036 + (1. - sqrt(a)) * .0012; }
  if (k < 5.5) return zn(p * 24.) * .0006;
  if (k < 6.5) return (sin(p.x * 1150.) * sin(p.y * 1150.) + sin(p.z * 1150.) * sin(p.y * 1150.)) * .00028 + zn(p * vec3(38., 26., 38.)) * .0042;
  if (k > 10.5 && k < 11.5) return zn(p * 60.) * .002 + zn(p * 210.) * .001;
  return 0.; }
/* what the surface is made of at this point */
void surface(inout vec3 c){ zK = floor(vK + .5); zR = .5; zM = 0.; zGlow = 0.;
#ifdef BODY
  if (texture2D(uMask, vMapUv).r > .5) zK = uSkin;
#endif
  vec3 p = vB; 
#ifndef SHELL
  zH = length(fwidth(p)) < .009 ? relief(zK, p) : 0.;
#endif
  float big = zn(p * 13.) - .5, mid = zn(p * 42.) - .5;
#ifdef SHELL
  if (zK > 1.5 || zK < .5) discard; vec3 q = mat3(.36, .48, -.8, -.8, .6, 0., .48, .64, .6) * p * DENS; q += (zn(p * 90.) - .5) * vS * .5; vec3 i = floor(q), h = zh3(i), f = fract(q) - .5 - (h - .5) * .5; float tall = .55 + .45 * h.x; if (length(f) > .6 * (1. - vS / tall * .92) || vS > tall) discard;
  float t = vS; c *= mix(.96, .5 + .62 * t, smoothstep(.002, .011, vL)) * (.86 + .28 * h.y) * (1. + big * .22 + mid * .16); c = mix(c, c * vec3(1.06, 1., .93), h.z * .5); zR = .82; return;
#endif
  if (zK == 1.) { c *= mix(1., UNDER, smoothstep(.008, .02, vL)) * (1. + big * .2 + mid * .14); zR = .85; }
  else if (zK == 2.) { c *= 1. + big * .3 + mid * .22; c = mix(c, c * vec3(.62, .74, .55), smoothstep(.62, .72, zn(p * 24. + 4.)) * smoothstep(-.2, .5, vBN.y - vBN.z * .4) * .75); zR = .24; }
  else if (zK == 3.) { c *= 1. + big * .24 + mid * .1; zR = .3; }
  else if (zK == 4.) { float e = zH; c *= .66 + e * 92.; c = mix(c, c * vec3(1.25, .85, 1.2), big + .3); zR = .36; }
  else if (zK == 5.) { float w = smoothstep(.74, .8, zn(p * 70.) * .55 + zn(p * 210.) * .45); c = mix(c * (.92 + mid * .2), vec3(.55), w * .5); zR = .27 + zn(p * vec3(30., 520., 30.)) * .08 + w * .2; zM = .62; }
  else if (zK == 6.) { c *= 1. + mid * .12 + big * .1; zR = .88; }
  else if (zK == 7.) { zR = .24 + mid * .1; zM = .72; c *= 1.12; }
  else if (zK == 10.) zR = .18;
  else if (zK == 11.) { c *= 1. + mid * .08; zR = .6; zGlow = step(.988, zh(floor(p * 230.))) * .5 * step(.6, max(c.r, c.b)); }
  else if (zK == 12.) { zR = .3; zGlow = .25; }
  else if (zK == 8.) { float as = abs(vE.z), sd = sign(vE.z); vec2 e = vE.xy, g = e - uLook * vec2(1. , as) * .32; float r = length(g) / uEye.x, y = e.y / as, an = atan(g.y, g.x);
    vec3 scl = mix(vec3(.93, .91, .9), vec3(.72, .5, .5), smoothstep(.55, 1.15, length(vec2(e.x, y)))), ir = c * (.42 + .75 * smoothstep(1., .35, r)) * (.72 + .56 * zn(vec3(an * 7., r * 2.5, 3.))) * (1.05 - .5 * smoothstep(-.7, .8, g.y / uEye.x)); ir = mix(ir, c * vec3(1.45, 1.25, .9), smoothstep(.62, .38, r) * .45); ir *= 1. - .82 * smoothstep(.8, .98, r);
    vec3 o = mix(ir, scl, smoothstep(.96, 1.04, r)); float pu = length(g / vec2(uEye.y * uEye.z, uEye.y / sqrt(uEye.z))); o = mix(vec3(.012, .01, .02), o, smoothstep(.9, 1.06, pu)); float top = mix(uEye.w, -.75, uBlink) - e.x * e.x * .42 + e.x * sd * .0, bot = -1.02 + uHappy * .62 + uBlink * .1 - e.x * e.x * -.25;
    o *= 1. - .6 * smoothstep(.55, -.02, top - y); zGlow = (smoothstep(.2, .13, length(e - vec2(.26, .36 * as))) + .55 * smoothstep(.1, .05, length(e - vec2(-.24, -.3 * as)))) * step(y, top - .04); float ld = max(smoothstep(-.01, .02, y - top), smoothstep(.01, -.02, y - bot)); float ln = max(smoothstep(.09, .02, abs(y - top)), smoothstep(.06, .02, abs(y - bot)));
    vec3 lid = uLid * (.72 + .22 * mid + .25 * smoothstep(0., .5, y - top)); o = mix(o, lid, ld); o = mix(o, vec3(.03, .02, .03), ln * .92); zGlow *= 1. - ld; zR = mix(.06, .8, ld); c = o; }
}
`;
/* one material per mesh, few programs: they differ by body / part / shell only */
function make(o, {body = 0, shell = 0, dens = 230, under = 0} = {}) { const m = new THREE.MeshStandardMaterial(o); m.defines = {...(m.defines || {}), ...(body ? {BODY: 1} : {}), ...(shell ? {SHELL: 1, DENS: dens.toFixed(1)} : {}), UNDER: under ? '.62' : '.92'}; m.envMapIntensity = shell ? .35 : .85;
  m.onBeforeCompile = s => { Object.assign(s.uniforms, m.userData.u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT + COMMON).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + MOVE);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n#ifdef USE_MAP\n#endif\n').replace('#include <clipping_planes_pars_fragment>', '#include <clipping_planes_pars_fragment>\n' + FRAG).replace('#include <color_fragment>', '#include <color_fragment>\nsurface(diffuseColor.rgb);').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = zR;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = zM;')
      .replace('#include <normal_fragment_maps>', shell ? '#include <normal_fragment_maps>' : `#include <normal_fragment_maps>
{ float px = length(fwidth(vB)); if (zK > .5 && zK < 7. || zK == 11.) { float a = 1. - smoothstep(.002, .009, px), h = zH; vec3 dx = dFdx(-vViewPosition), dy = dFdy(-vViewPosition); float sc = length(dx) / max(1e-6, length(dFdx(vB))); vec2 dh = vec2(dFdx(h), dFdy(h)) * a * sc; vec3 r1 = cross(dy, normal), r2 = cross(normal, dx); float det = dot(dx, r1) * faceDirection; normal = normalize(abs(det) * normal - sign(det) * (dh.x * r1 + dh.y * r2)); } }`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
totalEmissiveRadiance += vec3(zGlow); if (zK == 7.) totalEmissiveRadiance += diffuseColor.rgb * .22; { float fr = pow(1. - clamp(dot(normal, normalize(vViewPosition)), 0., 1.), 3.); if (zK == 1.) totalEmissiveRadiance += diffuseColor.rgb * fr * .3; else if (zK == 2. || zK == 3. || zK == 4.) totalEmissiveRadiance += diffuseColor.rgb * fr * .22; }`) };
  m.customProgramCacheKey = () => 'zskin' + body + shell + dens + under; return m }
export const lifeOf = model => model.userData.life || (model.userData.life = {uBlink: {value: 0}, uHappy: {value: 0}, uLook: {value: new THREE.Vector2()}, uEar: {value: new THREE.Vector2()}, uBreath: {value: 0}, uMask: {value: null}, uMap: {value: null}, uSkin: {value: 1}, uHat: {value: 0}, uLen: {value: 1}, uLid: {value: new THREE.Color()}, uEye: {value: new THREE.Vector4(.7, .4, 1, .8)}, st: {t: -1, next: 1.5, ear: 2, look: 1}});
const uni = (L, x = {}) => { const {st, uMap, ...u} = L; return {...u, uSway: {value: new THREE.Vector3()}, ...x} };
export function bodyMat(map, L, fur) { const m = make({map, roughness: .75, side: THREE.DoubleSide}, {body: 1, under: fur}); m.userData.u = uni(L); return m }
export function partMat(L, fur) { const m = make({vertexColors: true, side: THREE.DoubleSide}, {under: fur}); m.userData.u = uni(L); return m }
/* n copies of a furry surface, each a bit further out and thinner */
export function shells(mesh, L, n, {body = 0, dens} = {}) { const g0 = mesh.geometry, g = new THREE.InstancedBufferGeometry(); for (const k in g0.attributes) g.setAttribute(k, g0.attributes[k]); g.setIndex(g0.userData.fur || g0.index); g.setAttribute('aS', new THREE.InstancedBufferAttribute(Float32Array.from({length: n}, (_, i) => (i + .6) / n), 1)); g.instanceCount = n;
  const m = make(body ? {map: L.uMap.value} : {vertexColors: true}, {body, shell: 1, dens: dens || (body ? 260 : 215)}); m.userData.u = uni(L, mesh.material.userData.u ? {uSway: mesh.material.userData.u.uSway} : {}); let o; if (body) { o = new THREE.SkinnedMesh(g, m); o.bind(mesh.skeleton, mesh.bindMatrix); o.position.copy(mesh.position); o.quaternion.copy(mesh.quaternion); o.scale.copy(mesh.scale); mesh.parent.add(o) } else { o = new THREE.Mesh(g, m); mesh.add(o) }
  o.frustumCulled = false; o.castShadow = false; o.renderOrder = 1; return o }
/* three.js geometry of a sculpted part */
export function partGeo(g, m) { const n = m.P.length / 3, f = (a, k) => new THREE.BufferAttribute(a, k); g.setAttribute('aK', f(m.K, 1)); g.setAttribute('aF', f(m.F, 1)); g.setAttribute('aE', f(m.E, 3)); g.setAttribute('aW', f(m.W, 2)); g.setIndex(f(m.J, 1)); if (m.JF.length) g.userData.fur = f(m.JF, 1); return g }
const wq = new THREE.Quaternion(), wp = new THREE.Vector3(), ws = new THREE.Vector3(), v1 = new THREE.Vector3();
/* blink, glance, breathe, flick an ear, let ears, manes and tails swing behind the body */
export function animateLife(L, list, t, speed = 0) { const s = L.st, dt = s.t < 0 ? 0 : Math.min(.05, Math.max(0, t - s.t)); s.t = t; const R = Math.random;
  if (t > s.next + .2) { s.next = t + (R() < .18 ? .32 : 1.6 + R() * 3.4) } const b = (t - s.next) / .2; L.uBlink.value = b > 0 && b < 1 ? Math.sin(b * Math.PI) ** .7 : 0;
  if (t > s.look) { s.look = t + .7 + R() * 2.6; s.gx = R() < .45 ? 0 : (R() - .5) * 1.1; s.gy = R() < .6 ? 0 : (R() - .5) * .6 } const k = Math.min(1, dt * 16); L.uLook.value.x += ((s.gx || 0) - L.uLook.value.x) * k; L.uLook.value.y += ((s.gy || 0) - L.uLook.value.y) * k;
  if (t > s.ear + .34) { s.ear = t + 1.2 + R() * 4; s.es = R() < .3 ? 2 : R() < .5 ? 0 : 1 } const e = (t - s.ear) / .34, fl = e > 0 && e < 1 ? Math.sin(e * 9.42) * (1 - e) * .035 : 0, back = Math.min(.05, speed * .006); L.uEar.value.set(back + (s.es !== 1 ? fl : 0), back + (s.es !== 0 ? fl : 0)); L.uBreath.value = (Math.sin(t * (speed > 5 ? 9 : 2.3)) * .5 + .5) * .0065;
  if (dt > 0) for (const m of list) { const u = m.material.userData.u; if (!u || !m.userData.soft) continue; m.matrixWorld.decompose(wp, wq, ws); const o = m.userData, c = o.c; v1.copy(c).applyMatrix4(m.matrixWorld); if (!o.p) { o.p = v1.clone(); o.x = new THREE.Vector3(); o.v = new THREE.Vector3(); continue } const jump = v1.distanceTo(o.p) > ws.x * 1.2; wp.copy(v1).sub(o.p).divideScalar(-ws.x || 1); o.p.copy(v1); if (jump) wp.set(0, 0, 0); wp.applyQuaternion(wq.invert());
    o.v.addScaledVector(wp, 16).addScaledVector(o.x, -dt * 190).multiplyScalar(Math.exp(-dt * 7)); o.x.addScaledVector(o.v, dt); const l = o.x.length(); if (l > .16) o.x.multiplyScalar(.16 / l); u.uSway.value.copy(o.x); if (o.tail) { u.uSway.value.x += Math.sin(t * (speed > 3 ? 11 : 2.1)) * .055 + Math.sin(t * .9) * .02; u.uSway.value.y += Math.sin(t * 1.7 + 1) * .018 } } }
