/* ZERA! ROCK in 3D: the open-air stage with its band, lamps, screen and crowd, and the road of notes that comes out of it.
   rock.html keeps the rules, the sound and the clock; this file only draws them:
     ROCK3.ready            promise: everything is there (models, figures, shaders)
     ROCK3.lay(W, H)        {yH, yS, W0, cx, K}: where the road lies on the screen (the touch lanes use the same numbers)
     ROCK3.start(G, k)      a new song: the band in its places, the colours of the song; k = its number
     ROCK3.frame(G, t, dt)  one picture at song time t
     ROCK3.hit(l, k) / .miss(l) / .cheer(n)   sparks at a button / a dull one / fire and confetti from the stage
   Measures are metres: a player is 1.75 tall, the deck lies at y = 0, Zera stands at the origin and looks toward +z. */
import * as Z from './zcore.js?v=273';
import {danceClip} from './zcostume.js?v=196';
const {THREE, FX} = Z, TAU = Math.PI * 2, S = Math.sin, C = Math.cos, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), fr = v => v - Math.floor(v), h1 = n => fr(S(n * 127.1) * 43758.5453), mix = (a, b, k) => a + (b - a) * k;
const LCOL = ['#ff8a1f', '#22e3d2', '#b04dff', '#ff3b4e'], K = 4.6, FAR = 1.03;
/* sky: top, middle, horizon; then the three colours of the lamps */
const MOOD = [
  ['#0d0b3a', '#2c2080', '#7a3fb0', '#2fe6ff', '#ff4fd0', '#8a6bff'], ['#260a4a', '#7a1f86', '#ff6aa0', '#ff3fd0', '#ffb03a', '#7a5cff'], ['#2a0a2e', '#a12c3a', '#ffa04a', '#ff7a1f', '#ffd23f', '#ff3b4e'],
  ['#06263e', '#0f5f86', '#4fd8c0', '#3dff8a', '#ff4fd0', '#2fe6ff'], ['#05081f', '#141a56', '#3a3f9a', '#8a7bff', '#2fb0ff', '#ff6ad0'], ['#1c0a3a', '#6a1f5a', '#ff7a5a', '#ff3b4e', '#ffb21f', '#2fe6ff'],
  ['#08204a', '#1f6ab0', '#ffb88a', '#2fe6ff', '#ffd23f', '#ff5a9a'], ['#1a0838', '#4a1f8a', '#d06ae0', '#b04dff', '#2fe6ff', '#ff8a1f'], ['#0a1a3a', '#2a3f8a', '#ff8ac0', '#ff4fd0', '#3dff8a', '#ffd23f']];
const hex = h => new THREE.Color().setStyle(h, THREE.LinearSRGBColorSpace);   // the shaders here work with the colours as they are written

/* ---------- the moves of the band, on the beat ---------- */
const hit = (p, n, o) => { const u = fr(p * n + (o || 0)), ez = window.ZWEAR.MOVE.ez; return u < .3 ? 1 - ez(u / .3) : ez((u - .3) / .7) };   // height of a stick: 0 = on the skin
const beats = p => { const r = hit(p, 4, .3), l = hit(p, 2, .3); return {R: {tip: [-.4, .69 + .12 * r, .24], hand: [-.27, .57 + .11 * r, .1]}, L: {tip: [.215, .4 + .3 * l, .19], hand: [.2, .47 + .22 * l, .07]}} };
function moves() { const Q = window.ZWEAR.MOVE, {Q: q, X, Y, Z: R, reach} = Q, both = f => { f('Left', 1); f('Right', -1) }; Object.assign(window.ZWEAR.POSES, {
  davul: {d: 1.2, pose(p, s, h) { const B = beats(p), k = hit(p, 2, .3); reach(s, 'Right', B.R.hand, [-1, -.5, -.3]); reach(s, 'Left', B.L.hand, [1, -.5, -.3]); both((n, e) => { s(n + 'UpLeg', q(X(-1.35 - (e < 0 ? .16 * k : 0)), R(e * .42))); s(n + 'Leg', X(1.3)) }); s('Hips', Y(.05 * S(p * TAU))); s('Spine', q(X(.06 + .05 * k), Y(-.1 + .1 * S(p * TAU)))); s('Head', q(X(-.06 + .16 * (1 - k)), R(.09 * S(p * TAU)))); h.air = 1; h.hop = -.015 - .008 * k }},
  tus: {d: 1.2, pose(p, s) { const a = Math.abs(S(p * 2 * TAU)), w = S(p * TAU), k = Math.abs(w); reach(s, 'Right', [-.13 + .05 * w, .465 + .03 * a, .19], [-1, -.5, -.1]); reach(s, 'Left', [.13 + .05 * w, .465 + .03 * (1 - a), .19], [1, -.5, -.1]); both((n, e) => { s(n + 'UpLeg', q(X(-.12 - .1 * k), R(e * .16))); s(n + 'Leg', X(.24 + .2 * k)); s(n + 'Foot', q(X(-.12 - .1 * k), R(-e * .12))) }); s('Spine', q(X(.1), R(-.1 * w))); s('Head', q(X(.1 + .12 * C(p * 2 * TAU)), R(.12 * w))) }},
  bas: {d: 1.2, pose(p, s) { const w = S(p * TAU), k = Math.abs(w); reach(s, 'Right', [-.06, .4 + .028 * C(p * 4 * TAU), .2], [-1, -.25, -.1]); reach(s, 'Left', [.165 + .03 * w, .505 + .02 * w, .185], [.5, -1, .1]); s('LeftUpLeg', q(X(-.16 - .1 * k), R(.24 + .06 * w))); s('LeftLeg', X(.3 + .2 * k)); s('LeftFoot', q(X(-.14 - .1 * k), R(-.2))); s('RightUpLeg', q(X(-.1 - .1 * k), R(-.24 + .06 * w))); s('RightLeg', X(.24 + .2 * k)); s('RightFoot', q(X(-.14 - .1 * k), R(.2))); s('Spine', q(X(.02), Y(.1 * w), R(-.07 * w))); s('Head', q(X(.06 + .16 * C(p * 2 * TAU)), R(.08 * w))) }}}) }

/* ---------- materials: painted corners, lit by the lamps of the show ---------- */
const U = {c1: {value: hex('#2fe6ff')}, c2: {value: hex('#ff4fd0')}, c3: {value: hex('#8a6bff')}, top: {value: hex('#0d0b3a')}, mid: {value: hex('#2c2080')}, low: {value: hex('#7a3fb0')}, beat: {value: 0}, pulse: {value: 0}, heat: {value: 0}, pow: {value: 0}, time: {value: 0}, look: {value: 0}};
const VS = `attribute vec4 aN;attribute vec4 aC;attribute float aG;varying vec3 vN;varying vec3 vV;varying vec4 vC;varying vec3 vW;varying float vG;uniform float beat,heat;
void main(){vec3 p=position,n=aN.xyz;vec4 c=aC;mat4 m=modelMatrix;
#ifdef USE_INSTANCING
m=m*instanceMatrix;
#endif
vec3 tn=vec3(1.);
#ifdef USE_INSTANCING_COLOR
tn=instanceColor;
#endif
c.rgb*=mix(vec3(1.),tn,max(aN.w,0.));
#ifdef CROWD
float ph=fract(m[3].x*3.17+m[3].z*1.93),b=beat*3.14159+ph*.9,up=clamp((p.y-.7)*.9,0.,1.2);p.x+=sin(b+ph*6.)*.07*up;p.z+=(abs(cos(b))-.5)*-.09*up;p.y+=abs(sin(b))*(.05+.16*heat*step(.25,ph));p.y-=up*up*.12*step(ph,.3)*(1.-heat);
#endif
vec4 w=m*vec4(p,1.);vW=w.xyz;vN=mat3(m)*n;vV=cameraPosition-w.xyz;vC=c;vG=aG;gl_Position=projectionMatrix*viewMatrix*w;}`;
const FS = `precision mediump float;uniform vec3 c1,c2,c3,mid,low;uniform float pulse,heat,glow;varying vec3 vN;varying vec3 vV;varying vec4 vC;varying vec3 vW;varying float vG;
void main(){vec3 n=normalize(vN),v=normalize(vV);float f=1.-max(dot(n,v),0.);
#ifdef CROWD
vec3 l=vC.rgb*(mid*.45+vec3(.48,.4,.44))*(.72+.4*clamp(n.y*.6+.5,0.,1.));float bk=max(dot(n,vec3(0.,.42,-.9)),0.),sd=max(dot(n,normalize(vec3(-vW.x,1.6,-vW.z-1.))),0.);l+=(vC.rgb*.7+.22)*mix(c1,c2,smoothstep(-2.5,2.5,vW.x))*(sd*sd*.8+bk*.4)*(.7+.5*pulse);l+=mix(c1,c3,.5)*pow(f,3.)*max(n.y+.35,0.)*.55;l=mix(l,vC.rgb*1.1,vC.a);
#elif defined(FARAWAY)
vec3 l=vC.rgb*mix(mid*.7,low*1.05,clamp(n.y*.5+.5,0.,1.))*1.15+vC.rgb*.07;l=mix(l,vC.rgb*(1.+.25*pulse),vC.a);l=mix(l,mix(mid,low,.6),clamp((-vW.z-14.)*.016,0.,.62)*(1.-vC.a*.8));
#else
float d=dot(n,vec3(-.25,.72,.64))*.5+.5;vec3 l=vC.rgb*mix(vec3(.3,.26,.46),vec3(.98,.94,.96),smoothstep(.05,.95,d));
float a=max(dot(n,normalize(vec3(-2.6-vW.x,3.6-vW.y,1.2-vW.z))),0.),b=max(dot(n,normalize(vec3(2.6-vW.x,3.6-vW.y,1.2-vW.z))),0.);l+=(vC.rgb*.8+.05)*(c1*a+c2*b)*(.34+.4*pulse);
vec3 r=reflect(-v,n);float room=smoothstep(-.1,.3,r.y)*.5+smoothstep(.42,.52,r.y)*(1.-smoothstep(.66,.8,r.y))*.9;l+=(vC.rgb*.55+.12)*room*vG*vG*mix(vec3(1.),mix(c1,c2,step(0.,r.x)),.45)*.8;l+=vec3(1.,.95,.85)*pow(max(dot(r,vec3(-.3,.74,.6)),0.),30.)*vG*.8;l+=c3*f*f*f*.3;l=mix(l,vC.rgb*(1.05+.35*pulse),vC.a);l+=vC.rgb*glow;
#endif
gl_FragColor=vec4(l,1.);}`;
const MATS = {}; function mat(kind = '', o = {}) { const k = kind + JSON.stringify(o); return MATS[k] || (MATS[k] = new THREE.ShaderMaterial({vertexShader: VS, fragmentShader: FS, uniforms: {...U, glow: {value: o.glow || 0}}, defines: kind ? {[kind]: 1} : {}, side: o.two ? THREE.DoubleSide : THREE.FrontSide, fog: false, toneMapped: false})) }
const soft = (vs, fs, u = {}, o = {}) => new THREE.ShaderMaterial({vertexShader: vs, fragmentShader: 'precision mediump float;' + fs, uniforms: {...U, ...u}, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false, ...o});

/* ---------- models (tools/blender/arena/things.py rock) ---------- */
const GEO = {}; async function models(url) { const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); const b = await r.arrayBuffer(), n = new Uint32Array(b, 0, 1)[0], H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), o = 4 + n;
  for (const k in H) { const [at, v, i, lo, hi] = H[k], q = new Uint16Array(b, o + at, v * 8), n8 = new Int8Array(b, o + at, v * 16), u8 = new Uint8Array(b, o + at, v * 16), P = new Float32Array(v * 3), N = new Int8Array(v * 4), D = new Uint8Array(v * 4), G = new Uint8Array(v);
    for (let j = 0; j < v; j++) { for (let a = 0; a < 3; a++) P[j * 3 + a] = lo[a] + q[j * 8 + a] / 65535 * (hi[a] - lo[a]); G[j] = q[j * 8 + 3] >> 8; for (let a = 0; a < 4; a++) { N[j * 4 + a] = n8[j * 16 + 8 + a]; D[j * 4 + a] = u8[j * 16 + 12 + a] } }
    const g = GEO[k] = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aN', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('aC', new THREE.BufferAttribute(D, 4, true)); g.setAttribute('aG', new THREE.BufferAttribute(G, 1, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(b.slice(o + at + v * 16, o + at + v * 16 + i * 2)), 1)) } }

/* ---------- the scene ---------- */
let W = null, V = {}, band = [], doors = null, A = {}, N0 = 0, kick = 0, cheerT = 0, seedT = 0, swx = 0, zipT = 0; const v3 = new THREE.Vector3(), w3 = new THREE.Vector3(), M4 = new THREE.Matrix4(), QT = new THREE.Quaternion(), EU = new THREE.Euler(), SC = new THREE.Vector3(), COL = new THREE.Color(), ZF = new THREE.Vector3(0, 0, 1);
const add = (geo, m, x = 0, y = 0, z = 0, s = 1, ry = 0) => { const o = new THREE.Mesh(typeof geo === 'string' ? GEO[geo] : geo, m); o.position.set(x, y, z); o.scale.setScalar(s); o.rotation.y = ry; o.frustumCulled = false; W.scene.add(o); return o };
const many = (geo, m, n, color = 1) => { const o = new THREE.InstancedMesh(typeof geo === 'string' ? GEO[geo] : geo, m, n); o.frustumCulled = false; o.count = 0; if (color) o.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3).fill(1), 3); W.scene.add(o); return o };
const LC = LCOL.map(hex), WH = hex('#ffffff');
function put(o, x, y, z, sx, sy = sx, sz = sx, col, rx = 0, ry = 0, rz = 0) { const i = o.count++; if (i >= o.instanceMatrix.count) { o.count--; return } QT.setFromEuler(EU.set(rx, ry, rz)); M4.compose(v3.set(x, y, z), QT, SC.set(sx, sy, sz)); o.setMatrixAt(i, M4); if (col) o.instanceColor.setXYZ(i, col.r, col.g, col.b); o.instanceMatrix.needsUpdate = true; if (o.instanceColor) o.instanceColor.needsUpdate = true }

function scenery() { const s = mat(), far = mat('FARAWAY'), lo = Z.LO();
  /* sky with stars and a moon */
  A.sky = add(new THREE.SphereGeometry(150, 28, 14), soft('varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', `uniform vec3 top,mid,low,c1;uniform float time,pulse;varying vec3 d;float h(vec2 p){return fract(sin(dot(p,vec2(12.7,78.2)))*43758.5);}
void main(){vec3 n=normalize(d);float y=n.y;vec3 c=mix(low,mid,smoothstep(-.02,.2,y));c=mix(c,top,smoothstep(.16,.62,y));vec2 g=vec2(atan(n.x,-n.z)*26.,y*30.),i=floor(g),f=fract(g)-.5;float r=h(i),s=step(.86,r)*smoothstep(.16*r,0.,length(f-(vec2(h(i+3.),h(i+7.))-.5)*.6));c+=s*(.45+.55*sin(time*2.+r*90.))*smoothstep(.08,.3,y);
float b=sin(g.x*.21+time*.02)*.5+sin(g.x*.47-time*.03)*.3;c+=low*.16*smoothstep(.12,0.,abs(y-.16-b*.05));vec3 mo=normalize(vec3(.62,.36,-.7));float k=dot(n,mo);c+=vec3(1.,.93,.8)*(smoothstep(.9972,.9978,k)*.85+pow(max(k,0.),90.)*.22);gl_FragColor=vec4(c,1.);}`, {}, {side: THREE.BackSide, transparent: false, blending: THREE.NoBlending})); A.sky.renderOrder = -5;
  add('tepe', far, 0, -2, 0, 1.25); add('dolap0', far, 17.2, -1.9, -17, 1, -.35); const wg = A.wheel = new THREE.Group(); wg.position.set(17.2, 3.3, -17); wg.rotation.y = -.35; W.scene.add(wg); const wm = A.whl = new THREE.Mesh(GEO.dolap1, far); wm.frustumCulled = false; wg.add(wm); A.cab = many('kabin', far, 12);
  const T = many('cadir', far, 7), G = many('agac', far, 26), cc = ['#ff5a8a', '#ffb03a', '#36c6ff', '#9a6bff', '#3ddc97'].map(hex); [[-11.5, -9, .95], [-16.5, -12, 1.25], [-13.5, -17, 1.4], [-22, -16, 1.5], [11.4, -8.4, .9], [23.5, -14, 1.3], [12, -20, 1.4]].forEach(([x, z, k], i) => put(T, x, -1.9, z, k, k, k, cc[i % 5], 0, i));
  for (let i = 0; i < 26; i++) { const q = i % 2 ? 1 : -1, z = -6 - h1(i) * 22, x = q * (9 + -z * .55 + h1(i + 40) * 12), k = 1.1 + h1(i + 9) * 1.3; put(G, x, -1.95, z, k, k * 1.15, k, WH, 0, i) }
  { const g = new THREE.PlaneGeometry(90, 60, 1, 1).rotateX(-Math.PI / 2); add(g, soft('varying vec3 w;void main(){w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}', 'uniform vec3 mid,low,c1;uniform float pulse;varying vec3 w;void main(){float d=clamp((-w.z-4.)*.03,0.,1.);gl_FragColor=vec4(mix(mid*.32+c1*.1*exp(-length(w.xz-vec2(0.,2.))*.4)*(.6+pulse),mix(mid,low,.5)*.75,d),1.);}', {}, {transparent: false, blending: THREE.NoBlending}), 0, -1.93, -18) }
  /* the stage */
  for (const k of ['deck', 'arch', 'ledf', 'amps']) add(k, s); A.riser = add('riser', s); A.mik = add('mik', s, .42, 0, .52);
  A.led = add(new THREE.PlaneGeometry(5.8, 2.92), soft('varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', `uniform vec3 c1,c2,c3,mid;uniform float beat,pulse,heat,pow_,look,time;varying vec2 u;
float h(float n){return fract(sin(n*91.7)*4375.5);}
void main(){vec2 g=vec2(58.,29.),q=(floor(u*g)+.5)/g,p=(q-.5)*vec2(2.,1.);float dot_=smoothstep(.5,.2,length(fract(u*g)-.5));float b=fract(beat),B=floor(beat);vec3 c=mid*.35;
if(look<.5){float i=floor(q.x*20.),e=.14+.62*h(i+floor(beat*2.)*.37)*(.55+.45*pulse);e=mix(e,.2+.5*abs(sin(i*.7+beat*1.57)),.4);c+=step(q.y,e)*mix(c1,c2,q.y*1.4);c+=step(abs(q.y-e-.03),.02)*vec3(1.);}
else if(look<1.5){float r=length(p);c+=mix(c1,c2,fract(r*1.2-beat*.25))*smoothstep(.35,.95,sin((r-beat*.25)*22.)*.5+.5);c+=c3*smoothstep(.2,.0,abs(r-b*1.1));}
else if(look<2.5){float s=sin((p.x+p.y*.6)*9.-beat*3.14159);c+=mix(c2,c3,q.x)*smoothstep(.1,.3,s)*.9;c+=c1*smoothstep(.93,1.,sin((p.x-p.y)*26.+time*3.));}
else{float a=atan(p.y,p.x)+beat*.4;c+=mix(c1,c3,smoothstep(.0,1.,length(p)))*smoothstep(-.1,.25,sin(a*10.));}
float a2=atan(p.x,p.y),st=cos(floor(.5+a2/1.2566)*1.2566-a2)*length(p);float r2=.2+.05*pulse+.14*pow_;c=mix(c,mix(vec3(1.),vec3(1.,.85,.3),.6),smoothstep(r2+.015,r2-.015,st)*max(pow_,step(1.5,look)*.9));
c*=.35+.65*dot_;gl_FragColor=vec4(c*(.62+.3*pulse+.35*pow_),1.);}`, {pow_: U.pow}, {transparent: false, blending: THREE.NoBlending}), 0, 1.78, -3.02);
  /* moving lamps and their light in the haze */
  A.hp = [[-3.1, 3.55, -2.45], [-2.4, 3.78, -2.45], [-1.45, 3.96, -2.45], [-.75, 3.96, -2.45], [.75, 3.96, -2.45], [1.45, 3.96, -2.45], [2.4, 3.78, -2.45], [3.1, 3.55, -2.45]]; const y0 = many('kafa0', s, 8); A.hd = many('kafa1', mat('', {glow: .15}), 12); A.hp.forEach(p => put(y0, ...p, 1.3, 1.3, 1.3, WH)); A.fl = [[-3.4, .12, -1.9], [-2.1, .12, -2.75], [2.1, .12, -2.75], [3.4, .12, -1.9]];
  if (!lo) { const g = new THREE.CylinderGeometry(.09, .95, 7, 16, 1, true).translate(0, -3.5, 0); A.beam = many(g, soft(`attribute vec3 aX;varying float k;varying vec3 vN;varying vec3 vV;varying vec3 c;void main(){k=-position.y/7.;mat4 m=modelMatrix*instanceMatrix;vec4 w=m*vec4(position,1.);vN=normalize(mat3(m)*normal);vV=normalize(cameraPosition-w.xyz);c=instanceColor;gl_Position=projectionMatrix*viewMatrix*w;}`, 'uniform float pulse;varying float k;varying vec3 vN;varying vec3 vV;varying vec3 c;void main(){float e=abs(dot(normalize(vN),normalize(vV)));gl_FragColor=vec4(c*pow(e,1.7)*pow(1.-k,1.6)*(.34+.3*pulse),1.);}', {}, {side: THREE.DoubleSide}), 12); A.beam.renderOrder = 6 }
  /* light pools of the lamps on the deck */
  A.pool = many(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), soft('varying vec2 u;varying vec3 c;void main(){u=position.xz;c=instanceColor;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}', 'uniform float pulse;varying vec2 u;varying vec3 c;void main(){float r=length(u);gl_FragColor=vec4(c*smoothstep(1.,.1,r)*(.3+.25*pulse),1.);}'), 8); A.pool.renderOrder = 2;
  crowd(); road() }

/* ---------- the crowd: five figures, many times, jumping in the shader ---------- */
function crowd() { const m = mat('CROWD'); A.fans = ['', 'u'].flatMap(u => [0, 1, 2, 3, 4].map(i => many('fan' + i + u, m, 60))) }   // five near ones with round arms, then the same five with fewer triangles for the back
function seatCrowd() { const {D, f, lw} = V, half = V.W / 2 / f, sh = ['#ff5a8a', '#ffb03a', '#36c6ff', '#9a6bff', '#3ddc97', '#ff7a4a', '#e8e4ff', '#4a7bff'].map(hex); for (const o of A.fans) o.count = 0; let n = 0; const max = Z.LO() ? 60 : 130;
  for (let r = 0, z = 2.15; z < D - (V.tall ? 1.7 : 1.45) && n < max; r++, z += .68 + r * .014) { const d = D - z, w = half * d + .5, in_ = lw * 2.15 * 1 + .3, step = .66; for (let k = 0; in_ + k * step < w && n < max; k++) for (const q of [-1, 1]) { const i = r * 31 + k * 7 + (q > 0 ? 3 : 0), x = q * (in_ + k * step + h1(i) * .2 + (r % 2) * .2); if (Math.abs(x) > w) continue; const o = A.fans[Math.floor(h1(i + 5) * 5) + (d > 3.4 || Z.LO() ? 5 : 0)], hh = .9 + h1(i + 11) * .16; put(o, x, -2.02 - Math.max(0, z - D + 3) * .1, z + h1(i + 17) * .24 - .12, hh, hh, hh, sh[Math.floor(h1(i + 23) * 8)], 0, (h1(i + 29) - .5) * .5 + Math.atan2(x, z + 3) * .6); n++ } } }

/* ---------- the road ---------- */
function road() { const s = mat(), g = new THREE.PlaneGeometry(1, 1, 1, 1).rotateX(-Math.PI / 2).translate(0, 0, .5);
  A.lane = {value: new THREE.Vector4()}; A.scr = {value: 0}; A.road = add(g, soft('varying vec2 u;varying vec3 w;void main(){u=vec2(position.x+.5,1.-position.z);vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}', `uniform vec3 c1,c2,c3;uniform vec4 lane;uniform float scr,pulse,pow_,time,len;varying vec2 u;varying vec3 w;const vec3 A0=vec3(1.,.54,.12),A1=vec3(.13,.89,.82),A2=vec3(.69,.3,1.),A3=vec3(1.,.23,.3);
void main(){float x=u.x*4.16-.08,l=floor(x),z=u.y*len;vec3 c=mix(vec3(.13,.065,.24),vec3(.055,.03,.12),u.y);float e=abs(fract(x)-.5)*2.;vec3 lc=l<.5?A0:l<1.5?A1:l<2.5?A2:A3;float on=l<.5?lane.x:l<1.5?lane.y:l<2.5?lane.z:lane.w;
float g=fract((z+scr)*.5);c+=vec3(.05,.03,.1)*smoothstep(.5,0.,abs(g-.5));c+=lc*(.05+.05*pulse+.1*smoothstep(.62,.0,u.y))*(1.-e*e);c+=mix(lc,vec3(1.),.35)*smoothstep(.9,1.,e)*.16;float gl=fract(x*.5+z*.11-time*.06);c+=vec3(.5,.42,.8)*smoothstep(.06,.0,abs(gl-.5))*.07;c+=lc*on*(.5+.2*(1.-e))*(1.-u.y*.55);
float r=exp(-pow((x-2.)*.75,2.));c+=mix(c1,c2,smoothstep(.0,4.,x))*r*smoothstep(.35,1.,u.y)*(.22+.2*pulse);c=mix(c,c*.6+vec3(.1,.55,.75)*(.55+.2*sin(time*9.-z*1.5)),pow_*.7);gl_FragColor=vec4(c,1.);}`, {lane: A.lane, scr: A.scr, pow_: U.pow, len: A.len = {value: 20}}, {transparent: false, blending: THREE.NoBlending}));
  const bx = new THREE.BoxGeometry(1, 1, 1), paint = (g, c, glow, gloss = .9) => { const n = g.attributes.position.count, N = g.attributes.normal.array, a = new Int8Array(n * 4), d = new Uint8Array(n * 4), q = new THREE.Color().setStyle(c, THREE.LinearSRGBColorSpace); for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) a[i * 4 + k] = N[i * 3 + k] * 127; a[i * 4 + 3] = 127; d.set([q.r * 255, q.g * 255, q.b * 255, glow * 255], i * 4) } g.setAttribute('aN', new THREE.BufferAttribute(a, 4, true)); g.setAttribute('aC', new THREE.BufferAttribute(d, 4, true)); g.setAttribute('aG', new THREE.BufferAttribute(new Uint8Array(n).fill(gloss * 255), 1, true)); return g };
  A.fret = many(paint(bx.clone(), '#cfd2ea', .15), s, 44); A.str = many(paint(bx.clone(), '#ffffff', .55), s, 5); A.rail = many(paint(bx.clone(), '#ffffff', 1), s, 2); A.edge = many(paint(bx.clone(), '#8f96bc', 0, 1), s, 4);
  A.tail = many(paint(new THREE.CylinderGeometry(1, 1, 1, 12, 1).rotateX(Math.PI / 2), '#ffffff', .75), s, 24); A.core = many(paint(new THREE.CylinderGeometry(1, 1, 1, 10, 1).rotateX(Math.PI / 2), '#ffffff', 1), s, 8);
  A.note = many('nota', mat('', {glow: .12}), 60); A.star = many('notas', mat('', {glow: .2}), 40); A.b0 = many('dugme0', mat('', {glow: .1}), 4); A.b1 = many('dugme1', mat('', {glow: .05}), 4);
  /* light that stands on a button after a hit, and the wave that runs out of it */
  A.pil = many(new THREE.PlaneGeometry(1, 1).translate(0, .5, 0), soft('varying vec2 u;varying vec3 c;void main(){u=uv;c=instanceColor;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}', 'varying vec2 u;varying vec3 c;void main(){float x=abs(u.x-.5)*2.;gl_FragColor=vec4(c*pow(1.-x,1.6)*pow(1.-u.y,1.4),1.);}', {}, {side: THREE.DoubleSide}), 8); A.wav = many(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), soft('varying vec2 u;varying vec3 c;void main(){u=position.xz;c=instanceColor;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}', 'varying vec2 u;varying vec3 c;void main(){float r=length(u);gl_FragColor=vec4(c*(smoothstep(.7,.93,r)*smoothstep(1.,.95,r)+.22*smoothstep(1.,.0,r)),1.);}'), 12); A.pil.renderOrder = A.wav.renderOrder = 7; A.wv = [] }

/* ---------- where things are: the lens is moved instead of tilted, so upright things stay upright and the road lies exactly where the fingers expect it ---------- */
function lay(w, h) { const tall = h > w, nw = w > h * 1.2 ? Math.min(w * .52, h * 1.15, 560) : Math.min(w * .84, h * .46, 420), yH = h * (tall ? .455 : .47), yS = h - Math.max(92, h * .13); return {yH, yS, W0: nw, cx: w / 2, K} }
function aim() { const w = innerWidth, h = innerHeight, L = lay(w, h), sf = 1 / (1 + K), hor = L.yH - (L.yS - L.yH) * sf / (1 - sf), tall = h > w, zh = tall ? Math.min(w * .47, h * .25) : h * .33, f = h * (tall ? 1 : 1.12), D = f * 1.75 / zh, d0 = D / (1 + K * FAR);
  const old = V.key; V = {...V, W: w, H: h, L, hor, f, D, d0, lw: L.W0 * d0 / 4 / f, eye: (L.yS - hor) * d0 / f, tall, key: w + 'x' + h}; if (old === V.key || !A.road) return; const {lw} = V, zs = D - d0;
  A.road.scale.set(lw * 4.16, 1, zs + d0 * .92 - .3); A.road.position.set(0, .012, .3); A.len.value = A.road.scale.z / lw; const z0 = .3, z1 = D - d0 * .1, zm = (z0 + z1) / 2, zl = z1 - z0;
  A.str.count = A.rail.count = A.edge.count = 0; for (let i = 1; i < 4; i++) put(A.str, (i - 2) * lw, .018, zm, lw * .025, .012, zl, hex('#b9a4ff')); for (const q of [-1, 1]) { put(A.edge, q * lw * 2.16, .02, zm, lw * .17, lw * .2, zl, WH); put(A.rail, q * lw * 2.16, .02 + lw * .11, zm, lw * .07, lw * .06, zl, hex(q < 0 ? '#ff3fd0' : '#2fe6ff')); put(A.edge, q * lw * 2.02, -.05 - lw * .1, zm, lw * .1, lw * .2, zl, hex('#4a3a80')) }
  places(); seatCrowd() }
const zAt = z => V.D - V.d0 * (1 + K * z), xAt = l => (l - 1.5) * V.lw;
function places() { const P = V.tall ? {bas: [-1.18, 0, -.55, .12], davul: [-.72, .235, -2.0, .1], tus: [1.2, 0, -.75, -.2]} : {bas: [-2.35, 0, -.5, .2], davul: [-1.25, .235, -1.75, .1], tus: [1.95, 0, -.8, -.25]}; for (const b of band) if (P[b.pose]) { const [x, y, z, r] = P[b.pose]; b.x = x; b.y = y; b.z = z; b.yaw = r } A.riser.position.set(P.davul[0], 0, P.davul[2] + .22) }
function lens(t, B) { if (OVER) B = 0; const cam = W.cam, {f, hor, eye, D, d0} = V; W.shakeK = 0; const tx = S(B * Math.PI / 8) * .16 + S(t * .31) * .08, ty = eye * (1 + .05 * S(t * .23)); swx += (tx - swx) * .06; const kx = kick * S(t * 70) * .012; cam.position.set(swx, ty, D); cam.rotation.set(0, 0, 0);
  const n = .06, F = 260, e = cam.projectionMatrix.elements; e.fill(0); e[0] = 2 * f / V.W; e[5] = 2 * f / V.H; e[8] = -(2 * f / V.W) * (swx / d0 + kx); e[9] = -((1 - 2 * hor / V.H) + (2 * f / V.H) * (ty - eye) / d0); e[10] = -(F + n) / (F - n); e[11] = -1; e[14] = -2 * F * n / (F - n); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.updateMatrixWorld(true) }

/* ---------- the band ---------- */
const HOLD = {gitar: 'gitar', bas: 'bas'};
async function figures() { moves(); const gl = await Z.blaze(), NET = Z.NET, me = NET.on ? NET.seat : 0, o = [0, 1, 2, 3].filter(i => i !== me); band.forEach(b => b.av.dispose()); band = [];
  for (const [pose, k] of [['gitar', me], ['davul', o[0]], ['bas', o[1]], ['tus', o[2]]]) { const av = new Z.Avatar(W, gl, Z.COLS[k], false, {k, clips: gl.animations}); av.ring.visible = av.halo.visible = false; const b = {k, pose, av, x: 0, y: 0, z: 0, yaw: 0, w: {}, act: {}};
    av.mixer.stopAllAction(); av.model.traverse(q => { if (q.isSkinnedMesh) { q.skeleton.pose(); q.castShadow = false } }); const h = b.h = new THREE.Group(); h.scale.setScalar(av.mk); h.position.copy(av.model.position); av.root.add(h); av.root.updateMatrixWorld(true); const bone = n => { let r = null; av.model.traverse(q => { if (q.isBone && q.name.replace(/^mixamorig:?/, '') === n) r = q }); return r }, inst = n => { const q = new THREE.Mesh(GEO[n], mat('', {two: 1})); q.frustumCulled = false; h.add(q); return q };
    if (HOLD[pose]) { const q = inst(HOLD[pose]); q.position.set(-.05, .4, .152); q.rotation.z = .5; q.scale.setScalar(1.1); q.updateMatrixWorld(true); bone('Spine2').attach(q) } if (pose === 'davul') { inst('davul'); b.st = ['Right', 'Left'].map(s => ({o: inst('baget'), b: bone(s + 'Hand'), s: s[0]})) } if (pose === 'tus') inst('klavye');
    for (const n of pose === 'gitar' ? ['gitar', 'gitarsolo', 'gitarzip'] : [pose]) { const a = av.mixer.clipAction(danceClip(n, av.src)); a.timeScale = 0; a.setEffectiveWeight(0).play(); b.act[n] = a; b.w[n] = 0 } for (const n of ['win', 'cheer', 'sad']) if (av.act[n]) { b.act[n] = av.act[n]; b.w[n] = 0; av.act[n].timeScale = 1; av.act[n].setEffectiveWeight(0).play() } b.w[pose] = 1; band.push(b) }
  W.heads.length = 0; places() }
function play(b, B, dt) { const want = OVER === 2 ? 'sad' : OVER && b.pose === 'gitar' ? 'win' : OVER && b.pose === 'bas' ? 'cheer' : b.pose !== 'gitar' ? b.pose : U.pow.value > .4 ? 'gitarsolo' : zipT > 0 ? 'gitarzip' : 'gitar'; for (const n in b.act) { const a = b.act[n]; b.w[n] = cl(b.w[n] + (n === want ? dt : -dt) * 7); a.setEffectiveWeight(b.w[n]); if (LIVE.has(n)) continue; a.time = fr(n === 'gitarsolo' ? B : B / 2) * a.getClip().duration }
  const q = window.ZPORTAL.pose(b), r = b.av.root, jy = b.pose === 'gitar' ? Math.max(zipT > 0 ? Math.abs(S(B * Math.PI)) * .22 : 0, 0) : 0; b.sx = b.pose === 'gitar' ? S(B * Math.PI / 8) * .16 * (V.tall ? .5 : 1) : 0; r.visible = q.s > .01; r.position.set(b.x + b.sx, b.y + q.y * 1.1 + jy, b.z); r.rotation.y = b.yaw + q.spin + (b.pose === 'gitar' ? .14 * S(B * Math.PI / 8 + 1) : 0); r.scale.setScalar(Math.max(.001, q.s)); if (b.st) b.p = fr(B / 2) }
function sticks() { for (const b of band) if (b.st) { const T = beats(b.p || 0); b.av.root.updateMatrixWorld(true); for (const s of b.st) { s.b.getWorldPosition(v3); b.h.worldToLocal(v3); w3.set(...T[s.s].tip).sub(v3).normalize(); v3.addScaledVector(w3, .02); s.o.position.copy(v3); s.o.quaternion.setFromUnitVectors(ZF, w3); s.o.updateMatrixWorld(true) } } }

/* ---------- every picture ---------- */
const LIVE = new Set(['win', 'cheer', 'sad']); let OVER = 0, WV = [], GL_ = [0, 0, 0, 0], PR = [0, 0, 0, 0], beam = 0, last = 0;
function start(G, k) { const m = MOOD[k % MOOD.length]; ['top', 'mid', 'low', 'c1', 'c2', 'c3'].forEach((n, i) => U[n].value.copy(hex(m[i]))); const c = n => new THREE.Color().copy(U[n].value).convertSRGBToLinear(); W.hemi.color.copy(c('low')).lerp(new THREE.Color('#ffffff'), .62); W.hemi.groundColor.copy(c('mid')); A.l1.color.copy(c('c1')); A.l2.color.copy(c('c2')); WV = []; GL_ = [0, 0, 0, 0]; kick = cheerT = zipT = 0; U.heat.value = U.pow.value = 0; FX.clear(); A.nx = 0; G.band = [band[0], band[1], band[2], band[3]]; for (const b of band) delete b._pz; aim(); return G.band }
function pulse(o, k) { return U.pulse.value }
/* end: the song is over, 1 = the band celebrates, 2 = it did not work out */
function frame(G, t, dt, end = 0) { OVER = end; aim(); const T0 = V, {lw, d0} = V, B = t * G.S.bpm / 60, L = G.L; U.time.value += dt; U.beat.value = B; const p = 1 - fr(B); U.pulse.value = t < 0 ? .25 : p * p; U.heat.value += (cl(end ? 2 - end : G.combo / 30 + (G.pOn > 0 ? .5 : 0)) - U.heat.value) * Math.min(1, dt * 3); U.pow.value += ((G.pOn > 0 ? 1 : 0) - U.pow.value) * Math.min(1, dt * 6); U.look.value = Math.floor(Math.max(0, B) / 16) % 4; kick = Math.max(0, kick - dt * 5); zipT = Math.max(0, zipT - dt);
  lens(U.time.value, B);
  /* road */
  A.scr.value = t / L * K * d0 / lw; const lv = A.lane.value; for (let l = 0; l < 4; l++) { PR[l] += ((G.lanes[l] ? 1 : 0) - PR[l]) * Math.min(1, dt * 24); GL_[l] = Math.max(0, GL_[l] - dt * 4) } lv.set(PR[0] * .55 + GL_[0] * .5, PR[1] * .55 + GL_[1] * .5, PR[2] * .55 + GL_[2] * .5, PR[3] * .55 + GL_[3] * .5);
  A.fret.count = 0; { const BT = 60 / G.S.bpm; for (let b = Math.ceil((t - .2 * L) / BT); b < 1e5; b++) { const z = (b * BT - t) / L; if (z > .99 || end) break; const bar = (b % 4 + 4) % 4 === 0; put(A.fret, 0, .016, zAt(z), lw * 4.1, lw * (bar ? .05 : .03), lw * (bar ? .085 : .045), bar ? A.cBar : A.cBt) } }
  /* notes */
  A.note.count = A.star.count = A.tail.count = A.core.count = 0; const spin = U.time.value * 2.2;
  for (const n of G.notes) { const z = (n.t - t) / L; if (z > 1.02 || end) break; if (n.d && !(n.done && !n.hold)) { const za = Math.max(n.hold ? 0 : -.1, z), zb = Math.min((n.t + n.d - t) / L, .985); if (zb > za) { const a = zAt(za), b = zAt(zb), r = lw * (n.hold ? .17 + .03 * S(U.time.value * 40) : .13); put(A.tail, xAt(n.l), r * .8, (a + b) / 2, r, r, a - b, n.miss ? A.cOff : LC[n.l]); if (n.hold) put(A.core, xAt(n.l), r * 1.5, (a + b) / 2, r * .45, r * .45, a - b, WH) } }
    if (n.hit || z < -.17) continue; const k = lw * 1.08 * cl((1.02 - z) * 9, .05), y = .02 + lw * .03, dim = n.miss ? A.cOff : LC[n.l]; if (n.st) put(A.star, xAt(n.l), y, zAt(z), k, k * 1.25, k, dim, 0, S(spin + n.t) * .5); else put(A.note, xAt(n.l), y, zAt(z), k, k * 1.35, k, dim, 0, spin * .5 + n.t) }
  A.b0.count = A.b1.count = 0; if (!end) for (let l = 0; l < 4; l++) { const c = LC[l], g = GL_[l], k = lw * (1 + .1 * g); put(A.b0, xAt(l), .014, zAt(0), k, k, k, COL.copy(c).lerp(WH, g * .6)); put(A.b1, xAt(l), .014 - lw * .055 * PR[l], zAt(0), k, k, k, COL.copy(c).multiplyScalar(.82 + .22 * U.pulse.value + .3 * PR[l] + g).lerp(WH, g * .4)) }
  A.pil.count = A.wav.count = 0; WV = WV.filter(w => (w.t += dt) < .42); for (const w of WV) { const k = w.t / .42, e = 1 - (1 - k) ** 3; put(A.wav, xAt(w.l), .03 + lw * .1, zAt(0), lw * (.45 + e * w.s), 1, lw * (.45 + e * w.s), COL.copy(LC[w.l]).lerp(WH, .25).multiplyScalar((1 - k) * 1.3)); put(A.pil, xAt(w.l), .02, zAt(0) - lw * .05, lw * (.95 - .5 * k), lw * (.6 + w.s * 2.6) * (1 - k * .3), 1, COL.copy(LC[w.l]).lerp(WH, .2).multiplyScalar((1 - k) ** 1.5 * .9)) } for (const n of G.notes) if (n.hold && !n.done && !end) put(A.pil, xAt(n.l), .02, zAt(0), lw * .8, lw * (1.7 + .3 * S(U.time.value * 30)), 1, COL.copy(LC[n.l]).multiplyScalar(.7));
  /* lamps */
  const cs = [U.c1.value, U.c2.value, U.c3.value], show = t < 0 ? .5 : 1; A.hd.count = A.pool.count = 0; if (A.beam) A.beam.count = 0; A.hp.forEach(([x, y, z], i) => { const q = i < 4 ? -1 : 1, m = Math.floor(Math.max(0, B) / 8) % 4, a = m === 0 ? S(B * Math.PI / 4 + i * .8) * .5 : m === 1 ? q * (.25 + .35 * S(B * Math.PI / 4)) : m === 2 ? S(B * Math.PI / 2 + (i % 2) * Math.PI) * .42 : -x * .16 + S(B * Math.PI / 4) * .12, rx = -.5 - .28 * S(B * Math.PI / 8 + i * (m === 3 ? 0 : .5)), c = U.pow.value > .4 ? (i % 2 ? WH : cs[0]) : cs[(i + Math.floor(Math.max(0, B) / 4)) % 3], k = show * (m === 2 && (Math.floor(B * 2) + i) % 2 ? .25 : 1); put(A.hd, x, y - .32, z, 1.35, 1.35, 1.35, COL.copy(c).lerp(WH, .35), rx, 0, a); if (A.beam) put(A.beam, x, y - .48, z, 1, 1, 1, COL.copy(c).multiplyScalar(k), rx, 0, a);
    const len = y - .4, px = x + Math.tan(a) * len, pz = z - Math.tan(rx) * len; if (pz < .95 && Math.abs(px) < 4.4) put(A.pool, px, .014, pz, .75, 1, .95, COL.copy(c).multiplyScalar(k)) });
  A.fl.forEach(([x, y, z], i) => { const a = Math.PI - (x > 0 ? 1 : -1) * (.18 + .3 * Math.abs(S(B * Math.PI / 8 + i))), c = cs[(i + 1) % 3]; put(A.hd, x, y, z, 1.3, 1.3, 1.3, COL.copy(c).lerp(WH, .35), .18, 0, a); if (A.beam) put(A.beam, x, y + .1, z, .8, .85, .8, COL.copy(c).multiplyScalar(.75 * show), .18, 0, a) });
  A.l1.intensity = 9 + 9 * U.pulse.value; A.l2.intensity = 9 + 9 * U.pulse.value;
  /* fair */
  const wr = A.whl.rotation.z = U.time.value * .16; A.cab.count = 0; for (let i = 0; i < 12; i++) { const a = wr + i / 12 * TAU, x = C(a) * 4.4, y = S(a) * 4.4, c = C(-.35); put(A.cab, 17.2 + x * c, 3.3 + y, -17 - x * S(-.35), 1, 1, 1, A.cc[i % 5], 0, 0, S(U.time.value * 1.3 + i) * .08) }
  /* fire, sparks, fireworks */
  if (cheerT > 0) { cheerT -= dt; for (const q of [-1, 1]) for (let i = 0; i < 2; i++) FX.add(W, {x: q * (V.tall ? 1.25 : 3.0), y: .05, z: .75, c: ['#ffdf6a', '#ff8a1f', '#ff5a2a'][Math.random() * 3 | 0], vx: Z.rnd(-.25, .25), vz: Z.rnd(-.2, .2), vy: Z.rnd(4.5, 6.6), g: 5, s: .34, s1: .06, l: Z.rnd(.35, .6), add: true, tex: 'soft'}) }
  if ((G.combo >= 20 || end === 1) && B > A.nx) { A.nx = Math.ceil(B / 4) * 4 + (G.combo >= 30 ? 2 : 6); const x = Z.rnd(-1, 1) * (V.tall ? 4 : 12), y = Z.rnd(5.5, 8), c = [G.S && MOODHEX(), '#ffffff', '#ffd23f']; for (let i = 0; i < 34; i++) { const a = Math.random() * TAU, u = Math.acos(2 * Math.random() - 1), v = Z.rnd(3.4, 4.2); FX.add(W, {x, y, z: -11, c: c[i % 3], vx: C(a) * S(u) * v, vy: C(u) * v + .6, vz: 0, g: 2.6, s: .34, s1: .04, l: Z.rnd(.8, 1.3), add: true, tex: 'soft'}) } }
  if (!Z.LO() && Math.random() < dt * 5) FX.add(W, {x: Z.rnd(-3, 3), y: 3.2, z: Z.rnd(-1.5, 2.5), c: Z.COLS[Math.random() * 4 | 0], vx: Z.rnd(-.3, .3), vz: Z.rnd(-.1, .3), vy: -.2, g: .35, s: .045, s1: .045, l: 3.6, tex: 'rect', vr: Z.rnd(-6, 6)});
  for (const b of band) play(b, Math.max(0, B), dt); doors(b => [b.x + (b.sx || 0), b.y + .03, b.z, .78]); W.render(dt); if (window.__zr) window.__zr() }
let MH = '#ffffff'; const MOODHEX = () => '#' + COL.copy(U.c1.value).getHexString(THREE.LinearSRGBColorSpace);
function hitFx(l, k) { const good = k === 'perfect', c = LCOL[l], {lw} = V; GL_[l] = 1; WV.push({l, t: 0, s: good ? .62 : .4}); const n = good ? 13 : 7; for (let i = 0; i < n; i++) { const a = Math.random() * TAU, v = Z.rnd(1.2, 3.4) * lw; FX.add(W, {x: xAt(l), y: lw * .25, z: zAt(0), c: i % 5 ? c : '#ffffff', vx: C(a) * v, vz: S(a) * v * .6, vy: Z.rnd(2.4, 5.6) * lw, g: 15 * lw, s: lw * (good ? .19 : .14), s1: lw * .03, l: Z.rnd(.35, .6), add: true, tex: i % 2 ? 'star' : 'soft', vr: Z.rnd(-5, 5)}) } }
function missFx(l) { kick = 1; const {lw} = V; for (let i = 0; i < 4; i++) FX.add(W, {x: xAt(l), y: lw * .15, z: zAt(0), c: '#6a5a90', vx: Z.rnd(-1, 1) * lw, vz: Z.rnd(-1, 1) * lw, vy: Z.rnd(1, 2) * lw, g: 0, s: lw * .4, s1: lw * .9, l: .45, tex: 'puff', a: .5}) }
function cheer(n) { zipT = Math.max(zipT, .75); cheerT = Math.max(cheerT, n > 1 ? 1.2 : .5); if (n > 1) for (const q of [-1, 1]) for (let i = 0; i < 24; i++) FX.add(W, {x: q * (V.tall ? 1.4 : 3.2), y: .4, z: .6, c: Z.COLS[i % 4], vx: -q * Z.rnd(.2, 2.6), vz: Z.rnd(-.6, 1.6), vy: Z.rnd(4, 7), g: 5.2, s: .085, s1: .085, l: Z.rnd(1.6, 2.6), tex: 'rect', vr: Z.rnd(-8, 8)}) }

async function build(url) { W = new Z.World({grad: ['#2a2070', '#7a4fc0', '#3a2060', '#ffd0f0'], hemiI: 1.5, sunI: 1.5, sunC: '#fff0dc', exposure: 1.1}); W.sun.castShadow = false; W.r.shadowMap.enabled = false; W.sun.position.set(-2, 6, 7); if (W.dome) W.dome.visible = false; W.cam.matrixAutoUpdate = true; W.rimC.value.set('#ffffff');
  await Promise.all([models(url), Z.blaze()]); A.cBar = hex('#ffffff'); A.cBt = hex('#8d7cc4'); A.cOff = hex('#4a4460'); A.cc = ['#ff5a8a', '#ffb03a', '#36c6ff', '#9a6bff', '#3ddc97'].map(hex);
  /* coloured lamps for the figures from behind, left and right */
  for (const [n, x] of [['l1', -3.4], ['l2', 3.4]]) { const l = A[n] = new THREE.PointLight('#ffffff', 12, 9, 1.4); l.position.set(x, 2.6, -1.9); W.scene.add(l) }
  scenery(); doors = window.ZPORTAL.three(THREE, W.scene); if (doors.warm) doors.warm(); await figures(); W.upd.push(sticks); FX.warm(W); aim(); lens(0, 0); W.r.compile(W.scene, W.cam); ROCK3.ok = true }
const ROCK3 = window.ROCK3 = {ok: false, lay, start, frame, hit: hitFx, miss: missFx, cheer, figures, pace: ms => W.pace(ms), get W() { return W }, boot(url) { return this.ready || (this.ready = build(url).catch(e => { this.ready = null; console.error('rock3', e); throw e })) }};
window.dispatchEvent(new Event('rock3'));
