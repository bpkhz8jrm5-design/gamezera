"""ZERA! SNOW: the five places behind the ice drum, modelled and photographed for wide and upright screens.   python snow.py out_dir place(0-4) w|u [quality]
0 lantern canyon, 1 arctic sea, 2 crystal cave, 3 peaks above the clouds, 4 the canyon at new year. Prints where the crystals and the penguins' ledges are in the picture (GEM and CROWD in snow.html)."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
from scipy import ndimage as nd
OUT, WHERE, UP = sys.argv[1], int(sys.argv[2]), sys.argv[3] == 'u'; Q = float(sys.argv[4]) if len(sys.argv) > 4 else 1; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau; G = 'static'; R.seed(11 + WHERE % 4 * 7 + UP)
SIZE = (1080, 1642) if UP else ((1920, 1080) if WHERE in (0, 4) else (1800, 1190)); MARK = []; HAZE = []
def haze(col, f): HAZE.append((col, f))
def finish_haze():
    """mist without a volume: every surface melts into a colour, more the deeper or the further away it lies"""
    for m in {m for m in MATS.values()}:
        k = N(m); out = [n for n in k.n if n.type == 'OUTPUT_MATERIAL'][0]; s = out.inputs[0].links[0].from_socket; p = k.add('SeparateXYZ', {0: k.add('NewGeometry').outputs['Position']}).outputs
        for col, (axis, a, b, top) in HAZE:
            v = {'y': p[2], 'z': k.math('MULTIPLY', p[1], -1)}[axis]; n = k.add('TexNoise', {'Vector': k.add('NewGeometry').outputs['Position'], 'Scale': .16, 'Detail': 4}).outputs[0]; v = k.math('ADD', v, k.math('MULTIPLY', k.math('SUBTRACT', n, .5), abs(b - a) * .5)); f = k.math('MULTIPLY', k.ramp(v, a, b), top)
            e = k.add('Emission', {0: (*lin(col), 1), 1: 1}); x = k.add('MixShader'); k.l.new(f, x.inputs[0]); k.l.new(s, x.inputs[1]); k.l.new(e.outputs[0], x.inputs[2]); s = x.outputs[0]
        k.l.new(s, out.inputs[0])
def shot(pos, pitch, fov, samples, exp=1, bloom=.5, thr=1.0, sat=1.1):
    finish_haze(); w, h = (int(v * Q) for v in SIZE); at = Vector(pos) + Vector((0, -math.sin(math.radians(pitch)), -math.cos(math.radians(pitch)))) * 10; name = f'{OUT}/s{WHERE}{"u" if UP else "w"}'; t = math.tan(math.radians(fov / 2)); f, r, u = (Vector(at) - Vector(pos)).normalized(), Vector((1, 0, 0)), None; u = r.cross(f)
    def uv(p): d = Vector(p) - Vector(pos); z = d.dot(f); return round(.5 + d.dot(r) / z / t / (w / h) / 2, 3), round(.5 - d.dot(u) / z / t / 2, 3), round(1 / z / t / 2, 5)
    out = {}
    for tag, p, size, *rest in MARK: a = uv(p); out.setdefault(tag, []).append([a[0], a[1], round(a[2] * size, 3), *rest])
    json.dump(out, open(name + '.json', 'w')); print(json.dumps(out)); sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .06; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    if 'again' not in sys.argv: kit.look(pos, at, fov, name, w, h, exp, int(samples * max(Q, .35)), 1.425 if UP else 1)
    i = bpy.data.images.load(name + '.exr', check_existing=False); a = kit._px(i)[..., :3].copy(); b = np.maximum(a - thr, 0); b = np.minimum(b, 6); g = sum(nd.gaussian_filter(b, (s * h / 1080, s * h / 1080, 0)) * k for s, k in ((5, .5), (18, .45), (60, .5))); a = a + g * bloom; Image.fromarray(film(a, exp, sat, .12)).save(name + '.png')
def rnd(a, b): return R.uniform(a, b)
# ---------------------------------------------------------------- pieces
def crag(x, z, r, top, m='rock', cap='snow', deep=-30, ice=1, n=11, sn=.55):
    """a pillar of rock under a pillow of snow, with icicles"""
    s = R.uniform(0, 99); f = lambda a, h: 1 + .22 * noise.noise(Vector((math.sin(a) * 1.3, h * .16 + s, math.cos(a) * 1.3))) + .1 * noise.noise(Vector((math.sin(a) * 3, h * .5 + s, math.cos(a) * 3)))
    L = [(r * (1.12 + .02 * k), top - 1.6 * k - rnd(0, .8) * (k > 0)) for k in range(16, 0, -1) if top - 1.6 * k > deep] + [(r * 1.0, top - .5), (r * .97, top - .1), (0, top)]; lathe(M(x, 0, z, 0, rnd(0, 6)), L, m, n, G, f=f, sharp=.35)
    if cap: ry = rnd(0, 6); g = lambda a, h: 1 + .16 * noise.noise(Vector((math.sin(a) * 1.4 + s, 3, math.cos(a) * 1.4))); t = sn * (.8 + r * .1); lathe(M(x, top - .22, z, 0, ry), [(r * .9, -t * .3), (r * 1.08, -t * .25), (r * 1.17, t * .1), (r * 1.13, t * .55), (r * .98, t * .92), (r * .6, t * 1.18), (0, t * 1.25)], cap, 26, G, f=g, sharp=2)
    if ice:
        for i in range(int(r * 5)):
            a = rnd(-1.9, 1.9); q = r * 1.1 * (1 + .1 * math.sin(a * 5 + s)); l = rnd(.3, 1.5) ** 1.3 * (1 + r * .08); lathe(M(x + math.sin(a) * q, top - .25, z + math.cos(a) * q), [(0, -l), (.05 + l * .05, -l * .45), (.12 + l * .04, .1)], 'icicle', 6, G, cap=False)
def pine(x, y, z, h, snow_=1, lights=0):
    lathe(M(x, y - .3, z), [(.09 * h, 0), (.05 * h, .3 * h)], 'wood', 8, G, cap=False); n = 5; tw = rnd(0, 6)
    for i in range(n):
        u = i / n; b = y + h * (.14 + u * .7); rr = h * .34 * (1 - u * .8); q = h * .3; ph = rnd(0, 6); f = lambda a, v, ph=ph, rr=rr: 1 + (.16 * math.cos(a * 8 + ph) + .06 * math.cos(a * 3 + ph)) * (v < .1); lathe(M(x, b, z, rnd(-.05, .05), tw + i, rnd(-.05, .05)), [(rr * .5, .05 * h), (rr, -.035 * h), (rr * .66, q * .4), (rr * .22, q * .85), (0, q)], 'pine', 32, G, f=f, sharp=2)
        if snow_: lathe(M(x, b + .022 * h, z, rnd(-.05, .05), tw + i, rnd(-.05, .05)), [(rr * .5, .06 * h), (rr * .93, -.028 * h), (rr * .9, .0), (rr * .6, q * .45), (rr * .16, q * .9), (0, q * 1.02)], 'snow', 32, G, f=lambda a, v, ph=ph: 1 + (.2 * math.cos(a * 8 + ph) + .1 * math.cos(a * 5 + ph * 2) - .1) * (v < .1), sharp=2)
        for j in range(lights and int(4 + (1 - u) * 7)): a = rnd(-1.8, 1.8); e = rr * .98; c = R.choice(BULB); ball(M(x + math.sin(a) * e, b + .01 * h, z + math.cos(a) * e, s=.035 * h), c, G, 2)
def crystal(x, y, z, s, m, tag=0, n=6, light=1):
    for k in range(n):
        a = k * 2.4 + x; d = s * .42 if k else 0; h = s * (rnd(.75, 1.5) if k else 2.3); w = s * (rnd(.17, .25) if k else .32); t = .32 * (k > 0); lathe(M(x + math.sin(a) * d, y - .3 * s, z + math.cos(a) * d * .8, math.cos(a) * t, rnd(0, 6), -math.sin(a) * t), [(w * .8, 0), (w, h * .5), (w * .92, h * .74), (0, h)], m, 6, G, sharp=.1)
    if light: lamp(x, y + s * 1.1, z + s * 1.1, MATS[m]['lc'], light * 90 * s * s, s * .5)
    if tag is not None: MARK.append(('gem', (x, y + s * .9, z), s * 2.4, tag))
def lantern(x, y, z, f=1, s=1, p=340):
    m = M(x, y, z, 0, 0, 0, s); T = lambda *p: m @ Vector(p); tube([T(0, -.6, 0), T(.03, 1.5, 0), T(0, 3.3, 0)], .17 * s, 'wood', G, 9); tube([T(-.3 * f, 3.05, 0), T(1.5 * f, 3.12, 0)], .13 * s, 'wood', G, 8); tube([T(0, 2.2, 0), T(.75 * f, 3.05, 0)], .09 * s, 'wood', G, 7); ball(m @ M(.1 * f, 3.42, 0, s=(.34, .2, .3)), 'snow', G, 2, .1); ball(m @ M(.95 * f, 3.3, 0, s=(.62, .15, .2)), 'snow', G, 2, .1); tube([T(1.25 * f, 3.1, 0), T(1.25 * f, 2.72, 0)], .035 * s, 'iron', G, 5)
    k = m @ M(1.25 * f, 1.85, 0); lathe(k, [(.3, 0), (.34, .06), (.3, .13)], 'iron', 6, G, sharp=.2); lathe(k, [(.24, .13), (.31, .62)], 'flame', 6, G, cap=False, sharp=.2); lathe(k, [(.42, .6), (.36, .72), (.12, .9), (.05, .98), (0, .98)], 'iron', 6, G, sharp=.2); [tube([k @ Vector((math.sin(a) * .27, .1, math.cos(a) * .27)), k @ Vector((math.sin(a) * .34, .64, math.cos(a) * .34))], .028 * s, 'iron', G, 4) for a in np.arange(6) / 6 * tau]; ball(k @ M(0, .92, 0, s=(.36, .12, .36)), 'snow', G, 2, .1); lamp(x + 1.25 * f * s, y + 2.1 * s, z + .55 * s, '#ffa040', p * s * s, .25)
def cabin(x, y, z, ry, s=1, xmas=0):
    m = M(x, y, z, 0, ry, 0, s); W, D, H, RH = 3.6, 3.2, 2.0, 1.75
    for i in range(6): [tube([m @ Vector((-W / 2 - .22, .18 + i * .34, q * D / 2)), m @ Vector((W / 2 + .22, .18 + i * .34, q * D / 2))], .185 * s, 'wood', G, 9) for q in (-1, 1)]; [tube([m @ Vector((q * W / 2, .02 + i * .34, -D / 2 - .22)), m @ Vector((q * W / 2, .02 + i * .34, D / 2 + .22))], .185 * s, 'wood', G, 9) for q in (-1, 1)]
    for q in (-1, 1): plate(m @ M(0, H, q * (D / 2 - .05)), [(-W / 2 - .1, 0), (W / 2 + .1, 0), (0, RH)], .18, 'wood2', G, .01)
    sl = math.atan2(RH, W / 2); L = math.hypot(RH, W / 2) + .55
    for q in (-1, 1): box(m @ M(q * W / 4 * 1.12, H + RH / 2 - .02, 0, 0, 0, -q * sl), (L, .14, D + 1.1), 'wood2', .03, G); box(m @ M(q * W / 4 * 1.1, H + RH / 2 + .26, 0, 0, 0, -q * sl), (L + .1, .42, D + 1.25), 'snow', .19, G, 4, .04)
    tube([m @ Vector((0, H + RH + .3, -D / 2 - .6)), m @ Vector((0, H + RH + .3, D / 2 + .6))], .24 * s, 'snow', G, 10); box(m @ M(W * .26, H + RH * .95, -D * .2), (.6, 1.5, .6), 'rock2', .05, G); ball(m @ M(W * .26, H + RH + .78, -D * .2, s=(.42, .22, .42)), 'snow', G, 2, .1)
    def win(k, w, h): plate(k, [(-w, -h), (w, -h), (w, h), (-w, h)], .1, 'window', G, 0); [box(k @ M(a, b, .06), (c, d, .1), 'wood3', .02, G) for a, b, c, d in ((0, h + .06, 2 * w + .3, .14), (0, -h - .06, 2 * w + .36, .16), (w + .06, 0, .13, 2 * h + .2), (-w - .06, 0, .13, 2 * h + .2), (0, 0, .07, 2 * h), (0, 0, 2 * w, .07))]; ball(k @ M(0, -h + .06, .12, s=(w * 1.1, .1, .14)), 'snow', G, 2, .1)
    win(m @ M(-.85, 1.12, D / 2 + .2), .42, .42); win(m @ M(.75, 1.12, D / 2 + .2), .42, .42) if xmas else None; box(m @ M(.8, .82, D / 2 + .2), (.85, 1.55, .12), 'wood3', .03, G) if not xmas else None; win(m @ M(0, H + .62, D / 2 + .1), .28, .28); [win(m @ M(q * (W / 2 + .2), 1.12, 0, 0, q * tau / 4), .5, .42) for q in (-1, 1)]
    for v, p in (((-.85, 1.1, D / 2 + 1.0), 130), ((-W / 2 - 1, 1.1, 0), 90), ((W / 2 + 1, 1.1, 0), 90)): a = m @ Vector(v); lamp(*a, '#ffa648', p * s * s, .4)
    for q in (-1, 1): [lathe(m @ M(q * (W / 2 + .62), H - .32, t), [(0, -rnd(.3, .9)), (.08, .1)], 'icicle', 6, G, cap=False) for t in np.linspace(-D / 2 - .4, D / 2 + .5, 9)]
    if xmas: [ball(m @ M(q * u * (W / 2 + .5), H + RH + .12 - u * (RH + .5), D / 2 + .68, s=.1), BULB[i % 5], G, 2) for q in (-1, 1) for i, u in enumerate(np.linspace(0, 1, 8))]
def crate(x, y, z, s, ry=0): m = M(x, y + s / 2, z, 0, ry, 0, s); box(m, (.94, .94, .94), 'wood2', .02, G); [box(m @ M(a, b, .49), (c, d, .07), 'wood', .015, G) for a, b, c, d in ((0, .43, 1, .14), (0, -.43, 1, .14), (.43, 0, .14, .74), (-.43, 0, .14, .74))]; [box(m @ M(.49 * q, b, 0), (.07, .14, 1), 'wood', .015, G) for q in (-1, 1) for b in (.43, -.43)]; box(m @ M(0, 0, .49, 0, 0, .78), (1.05, .12, .05), 'wood', .01, G); ball(m @ M(0, .52, 0, s=(.6, .2, .6)), 'snow', G, 3, .1)
def fence(P, s=1):
    P = [Vector(p) for p in P]
    for p in P: tube([p + Vector((0, -.5, 0)), p + Vector((rnd(-.06, .06), 1.35 * s, 0))], .17 * s, 'wood', G, 9); ball(M(p.x, p.y + 1.42 * s, p.z, s=(.27 * s, .17 * s, .27 * s)), 'snow', G, 2, .1); tube([p + Vector((-.19 * s, .85 * s, 0)), p + Vector((.19 * s, .85 * s, 0))], .19 * s, 'rope', G, 8)
    for a, b in zip(P, P[1:]): [tube([a.lerp(b, t) + Vector((0, h * s - .28 * s * math.sin(t * math.pi), 0)) for t in np.linspace(0, 1, 9)], .055 * s, 'rope', G, 6) for h in (.95, .5)]
def falls(x, z, w, top, low):
    plate(M(x, 0, z), [(-w * .5, low + 4), (-w * .3, low + 1), (0, low + 2), (w * .3, low), (w * .5, low + 4), (w * .5, top), (-w * .5, top)], .3, 'fall', G, .05)
    for i in range(int(w * 5)):
        u = (i + .5) / (w * 5); X = x - w / 2 + u * w; a = rnd(.12, .3); l = low + rnd(0, 2.5) * (1 if .2 < u < .8 else 2.4); P = [(X + rnd(-.1, .1), top + .35, z - 1.2), (X, top + .3, z - .2), (X + rnd(-.1, .1), top - .4, z + .28 + rnd(0, .3))] + [(X + rnd(-.13, .13), top - .4 - (top - .4 - l) * k, z + .35 + rnd(0, .35)) for k in (.2, .4, .6, .8, 1)]; tube(P, a, ('fall', 'fall2')[i % 2], G, 7, taper=lambda t: 1.15 - t * .75 + .15 * math.sin(t * 19 + X))
BULB = ['b0', 'b1', 'b2', 'b3', 'b4']
def garland(a, b, sag, n, flags=1):
    a, b = Vector(a), Vector(b); P = [a.lerp(b, i / n) - Vector((0, sag * 4 * (i / n) * (1 - i / n), 0)) for i in range(n + 1)]; tube(P, .04, 'rope', G, 5)
    for i, (p, q) in enumerate(zip(P, P[1:])):
        c = p.lerp(q, .5)
        if flags: L = (q - p).length; k = M(c.x, c.y, c.z, 0, math.atan2(-(q.z - p.z), q.x - p.x), math.asin((q.y - p.y) / L)); plate(k, [(-L * .36, 0), (L * .36, 0), (0, -L * .95)], .03, ('red', 'gold', 'pink')[i % 3], G, 0)
        else: ball(M(c.x, c.y - .16, c.z, s=(.13, .17, .13)), BULB[i % 5], G, 2)
def snowman(x, y, z, s, ry):
    m = M(x, y, z, 0, ry, 0, s); ball(m @ M(0, .6, 0, s=(.8, .72, .8)), 'snow', G, 3, .02); ball(m @ M(0, 1.6, 0, s=(.58, .55, .58)), 'snow', G, 3, .02); ball(m @ M(0, 2.4, 0, s=.45), 'snow', G, 3, .01); [ball(m @ M(q * .16, 2.5, .41, s=.055), 'iron', G, 1) for q in (-1, 1)]; lathe(m @ M(0, 2.38, .42, tau / 4), [(.08, 0), (0, .5)], 'carrot', 8, G); [ball(m @ M(math.sin(a) * .24, 2.38 - math.cos(a) * .2, .41, s=.035), 'iron', G, 1) for a in (-.9, -.45, 0, .45, .9)]; [ball(m @ M(0, 1.45 + i * .25, .55, s=.06), 'iron', G, 1) for i in range(3)]
    lathe(m @ M(0, 2.0, 0), [(.4, 0), (.5, .1), (.4, .2)], 'red', 16, G, cap=False); box(m @ M(.28, 1.72, .5, .15), (.2, .62, .1), 'red', .04, G); lathe(m @ M(0, 2.7, 0, 0, 0, .12), [(.4, 0), (.36, .12), (.2, .5), (.02, .78)], 'red', 16, G); tube([m @ Vector((math.sin(a) * .42, 2.72, math.cos(a) * .42)) for a in np.arange(14) / 14 * tau], .11 * s, 'snow', G, 7, closed=True); ball(m @ M(-.1, 3.5, 0, s=.13), 'snow', G, 2); [tube([m @ Vector((q * .5, 1.7, 0)), m @ Vector((q * 1.0, 2.05, .1)), m @ Vector((q * 1.2, 2.4, .1))], .045 * s, 'wood2', G, 5) for q in (-1, 1)]
def gift(x, y, z, s, a, b, ry): m = M(x, y + s / 2, z, 0, ry, 0, s); box(m, (1, .9, 1), a, .03, G); box(m, (.2, .93, 1.03), b, .01, G); box(m, (1.03, .93, .2), b, .01, G); [tube([m @ Vector((0, .46, 0)), m @ Vector((q * .3, .85, 0)), m @ Vector((q * .42, .55, 0)), m @ Vector((0, .46, 0))], .07 * s, b, G, 6) for q in (-1, 1)]
def floor(y, m='hill'): bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-200, y, 60), (200, y, 60), (200, y, -140), (-200, y, -140))]); put(bm, Matrix(), m, G)
# ---------------------------------------------------------------- the places
def canyon(xmas):
    mat('rock', '#5e6fc0', '#33408c', 'stone', snow=.35, scale=.35); mat('rock2', '#6a78bb', '#434d90', 'stone', snow=.5); mat('snow', '#f2f7ff', '#cfe0ff', 'snow', rough=.65, sub=.15); mat('icicle', '#a9e4ff', '#5fb8f4', 'plain', rough=.15, spec=.8, glow=.12); mat('fall', '#a8e8ff', '#4fb0f2', 'plain', rough=.15, spec=.8, glow=.3); mat('fall2', '#d6f6ff', '#7fcaf8', 'plain', rough=.12, spec=.8, glow=.25)
    mat('wood', '#96552f', '#5e3018', 'wood', snow=.25); mat('wood2', '#7a4124', '#4c2612', 'wood', snow=.2); mat('wood3', '#b06c3a', '#7a4422', 'wood'); mat('iron', '#2c2c46', '#1c1c30'); mat('rope', '#caa066', '#94703e', 'cloth'); mat('flame', '#ffc04d', glow=6); mat('window', '#ffb840', glow=3.4); mat('pine', '#2c7f80', '#174c62', 'cloth', scale=.4); mat('red', '#e0304a', '#b01c34', 'cloth'); mat('gold', '#ffc23c', '#e09a20'); mat('pink', '#f04ab0', '#b82c84', 'cloth'); mat('carrot', '#ff8a2a'); mat('green', '#34b45a', '#1f8a40'); mat('blue', '#3f8cff', '#2a66cc'); mat('white', '#ffffff')
    mat('cry', '#5fe0ff', '#2fa8f4', rough=.12, spec=.8, glow=1.1)['lc'] = '#4fd0ff'
    for i, c in enumerate(('#ff4d5e', '#ffd23f', '#4dd8ff', '#7dff7a', '#ff7ae0')): mat(f'b{i}', c, glow=5)
    mat('hill', '#8fb0f4', '#5674cc', 'snow', scale=.05); mat('star', '#dcecff', glow=5)
    if not UP:
        # ledges: high and far away outside, low and near the viewer in front
        C = []
        for q in (-1, 1):
            for z, x, r, t in ((-26, 24, 6, 6.2), (-27, 15.5, 4.6, 3.4), (-20, 29, 6.5, 7.6), (-17, 20.5, 5, 4), (-11, 25.5, 5, 4.4), (-11.5, 17, 3.7, 1.4), (-5, 20.8, 3.8, 1.2), (-3, 26, 4.6, 3), (1.5, 19.6, 2.7, -1.2), (4, 22.5, 3.4, .1), (8.2, 15.4, 2.6, -2.2), (7, 19, 3, -.8), (12.2, 13.6, 2.5, -2.6), (12.5, 17, 2.8, -.9), (-33, 32, 8, 10), (-34, 20, 6, 7)): C.append((q * (x + 2.6 + rnd(-.4, .4)), z, r, t + rnd(-.3, .3) + (.5 if q > 0 else 0)))
        for c in C: crag(*c)
        for c in C[:]:
            for i in range(3): a = rnd(-1.4, 1.4); r = rnd(.7, 1.5); crag(c[0] + math.sin(a) * c[2] * 1.05, c[1] + math.cos(a) * c[2] * 1.05, r, c[3] - rnd(1.6, 5), n=8, sn=.45)
        tp = lambda i: (C[i][0], C[i][3] + .55, C[i][1]); L, RR = 0, 16
        cabin(*tp(L + 3), .45, 1.1, xmas); cabin(tp(RR + 5)[0] + 2.8, tp(RR + 5)[1] + .2, tp(RR + 5)[2] + 1.2, -.5, 1.25, xmas); cabin(*tp(RR + 1), -.3, 1.0, xmas)
        for i, dx, dz, h in ((0, -2, 1, 6), (0, 2.4, -1, 5), (1, 1, 0, 4.4), (1, -2, -1, 5), (2, 0, 2, 7), (2, 3, 0, 6), (3, -3.4, -2, 5.6), (4, -1, 1, 6.4), (4, 2, -1.4, 4.2), (7, -1, 1.4, 6.2), (7, 2, -1, 5), (9, -1.4, 0, 5), (14, 3, 3, 7), (15, 2, 2, 6), (15, -2, 3, 6), (13, -1.4, -.6, 3.4)):
            for b in (L, RR): x, y, z = tp(b + i); q = -1 if b else 1; pine(x + dx * q, y, z + dz, h * rnd(.88, 1.12), 1, 0)
        for i, dx, f, s in ((8, .4, 1, 1.15), (5, .6, 1, .95), (24, -.6, -1, 1.15), (21, -1.4, -1, .95)): x, y, z = tp(i); lantern(x + dx, y - .1, z + 1, f, s)
        for i, dx, s in ((5, -1.2, .95), (12, 1.2, .95), (28, .8, .85), (22, -.8, 1.0), (17, 0, .9), (1, 2, .8)): x, y, z = tp(i); crystal(x + dx, y, z + 1.4, s, 'cry', None)
        crate(*tp(11), 1.5, .2); crate(tp(11)[0] - 1.7, tp(11)[1], tp(11)[2] + .4, 1.3, -.2); crate(*tp(27), 1.5, -.3); crate(tp(27)[0] + 1.6, tp(27)[1], tp(27)[2], 1.2, .3)
        x, y, z = tp(26); fence([(x - 1.9, y - .1, z + 1.8), (x - .2, y, z + 1.9), (x + 1.6, y + .3, z + 1.2), (x + 3.2, y + 1.0, z + .2)]); x, y, z = tp(1); fence([(x - 1, y, z + 3.6), (x + .8, y, z + 3.7), (x + 2.6, y, z + 3)], .9); x, y, z = tp(17); fence([(x - 2.4, y, z + 3), (x - .8, y, z + 3.7), (x + 1, y, z + 3.7)], .9)
        falls(tp(4)[0] + 4.6, tp(4)[2] + 1.6, 2.6, tp(4)[1] - .6, -9); falls(tp(16)[0] - 4.8, tp(16)[2] + 2.6, 3.6, tp(16)[1] - .6, -10); falls(tp(18)[0] - 5.6, tp(18)[2] + 2, 2.6, tp(18)[1] - .6, -10)
        for i, dx, s in ((6, -.8, 1), (6, 1.6, .88), (22, -1.8, .88), (22, .7, 1)): x, y, z = tp(i); MARK.append(('crowd', (x + dx, y + .2, z + 1.7), 2.5 * s))
        if xmas:
            garland((tp(3)[0], tp(3)[1] + 5.4, tp(3)[2] + 2), (tp(1)[0] + 3, tp(1)[1] + 5.2, tp(1)[2] + 2), 1.4, 13, 0); garland((tp(1)[0] + 3, tp(1)[1] + 5.2, tp(1)[2] + 2), (tp(17)[0] - 3, tp(17)[1] + 5.2, tp(17)[2] + 2), 3.4, 26, 0); garland((tp(17)[0] - 3, tp(17)[1] + 5.2, tp(17)[2] + 2), (tp(19)[0], tp(19)[1] + 5.4, tp(19)[2] + 2), 1.4, 13, 0); snowman(tp(10)[0] - .1, tp(10)[1] - .1, tp(10)[2] + .8, 1.05, .35); x, y, z = tp(28); gift(x - .5, y - .1, z + 1.2, .95, 'red', 'gold', .3); gift(x - 1.6, y - .1, z + .6, .75, 'green', 'white', -.3); x, y, z = tp(12); gift(x + 1.8, y - .1, z + .2, .8, 'blue', 'gold', .2); x, y, z = tp(6); pine(x - 2.2, y, z - .6, 4.6, 1, 1)
        floor(-13)
        for i in range(9): x = -60 + i * 15 + rnd(-4, 4); h = rnd(9, 17); lathe(M(x, -8, -88 + rnd(-8, 8)), [(rnd(13, 18), 0), (7, h * .5), (2.4, h * .85), (0, h)], 'hill', 9, G, f=lambda a, v, x=x: 1 + .3 * noise.noise(Vector((math.sin(a) * 2 + x, v * .2, math.cos(a) * 2))), sharp=.5)
        for i in range(70): ball(M(rnd(-75, 75), rnd(10, 34), -100, s=rnd(.08, .24)), 'star', G, 1)
        sky('#16277c', '#3f6ad6', .85); sun((-9, 13, -3), '#b4ccff', 2.3, .1); sun((4, 9, 14), '#6f8cff', .5, .5); haze('#4f7de0', ('z', -30, -95, .72)); haze('#1b3a9c', ('y', -2.5, -11, .97)); return dict(pos=(0, 10.5, 27), pitch=17, fov=41, samples=28, exp=1.12, bloom=.55)
    C = []
    for q in (-1, 1):
        for z, x, r, t in ((-15, 7.4, 3.6, 4.6), (-20, 11, 4.5, 8), (-10.5, 9.4, 3.2, 2.6), (-6.5, 7.6, 2.3, .4), (-5, 10.6, 3, 1.8), (-1.6, 8.6, 2.2, -1.2), (2.2, 9.2, 2, -2.8), (-22, 5, 3.4, 9.4), (-26, 10, 5, 13)): C.append((q * (x + rnd(-.3, .3)), z, r, t + rnd(-.25, .25)))
    C.append((0, -21.5, 4.6, 7.4)); [crag(*c) for c in C]
    for c in C[:-1]:
        for i in range(3): a = rnd(-1.5, 1.5); crag(c[0] + math.sin(a) * c[2] * 1.05, c[1] + math.cos(a) * c[2] * 1.05, rnd(.5, 1.2), c[3] - rnd(1.2, 4), n=8, sn=.4)
    tp = lambda i: (C[i][0], C[i][3] + .5, C[i][1]); falls(0, -16.6, 5.4, 7.2, -9)
    for i, dx, dz, h in ((1, 0, 0, 5), (1, 2.5, 1, 4.2), (10, 0, 0, 5), (10, -2.4, 1, 4.2), (0, -1.4, -.6, 4.6), (2, -1.2, -.8, 3.6), (11, 1.2, -.8, 3.6), (8, 1, 1, 5), (17, -1, 1, 5), (4, -1, 0, 3.4), (13, 1.2, -.5, 3.2)): x, y, z = tp(i); pine(x + dx, y, z + dz, h, 1, xmas and i == 0)
    lantern(tp(0)[0] + 1.2, tp(0)[1], tp(0)[2] + 1.6, 1, 1.0); lantern(tp(3)[0] - .4, tp(3)[1], tp(3)[2] + .4, 1, .95); lantern(tp(9)[0] + .4, tp(9)[1], tp(9)[2] + 1.4, -1, 1.0); lantern(tp(12)[0] + .5, tp(12)[1], tp(12)[2] + .2, -1, .9)
    for i, dx, s in ((0, 3, .6), (5, .6, .7), (14, -.4, .75), (9, -2.4, .6), (6, .4, .6)): x, y, z = tp(i); crystal(x + dx, y - .1, z + 1.4, s, 'cry', None)
    x, y, z = tp(2); fence([(x + .2, y, z + 2.2), (x + 1.7, y, z + 1.9), (x + 2.8, y, z + .8)], .8); x, y, z = tp(11); fence([(x - 2.8, y, z + .8), (x - 1.7, y, z + 1.9), (x - .2, y, z + 2.2)], .8); crate(tp(11)[0] + .6, tp(11)[1], tp(11)[2] + .6, 1.2, .3); crate(tp(4)[0] + .6, tp(4)[1], tp(4)[2] + 1.6, 1.1, -.2)
    floor(-12)
    a, b = (tp(0)[0] - 1, tp(0)[1] + 4, tp(0)[2] + 1.6), (tp(9)[0] + 1, tp(9)[1] + 4, tp(9)[2] + 1.6); garland(a, b, 1.7, 17, 0 if xmas else 1)
    if xmas: snowman(tp(14)[0] + .6, tp(14)[1], tp(14)[2] + .3, .85, -.4); snowman(tp(2)[0] - .6, tp(2)[1], tp(2)[2] + 1.2, .8, .4); x, y, z = tp(9); gift(x - 1.2, y, z + 2.4, .9, 'red', 'gold', .3); gift(x - 2.2, y, z + 2.2, .7, 'green', 'white', -.3); x, y, z = tp(5); gift(x - .5, y, z + 1, .8, 'blue', 'gold', .2)
    sky('#16277c', '#3f6ad6', .85); sun((-9, 13, 3), '#b4ccff', 2.3, .1); sun((4, 9, 14), '#6f8cff', .5, .5); haze('#1b3a9c', ('y', -1.5, -10, .97)); return dict(pos=(0, 15.5, 19), pitch=29, fov=50, samples=28, exp=1.12, bloom=.55)
def ridge(x, z, r, h, m, seed, y0=-3, n=90, sharp_=1.0):
    """a mountain with sharp ridges running down from its top"""
    bm = bmesh.new(); rows = []; K = 40
    for k in range(K + 1):
        u = k / K; row = []
        for i in range(n):
            a = i / n * tau; p = Vector((math.sin(a) * (1 - u) * 2.2 + seed, math.cos(a) * (1 - u) * 2.2, seed * .7)); g = 0; am = .55
            for o in range(5): g += am * (1 - abs(noise.noise(p) * 2)) ; p = p * 2.05 + Vector((3.1, 1.7, 0)); am *= .5
            y = h * ((1 - (1 - u)) ** 1.25) * (.62 + .5 * g) * (1 - (1 - u) ** 6 * .3); rr = r * (1 - u) * (1 + .3 * noise.noise(Vector((math.sin(a) * 1.4 + seed, math.cos(a) * 1.4, u * 1.5)))); row.append(bm.verts.new((x + math.sin(a) * rr, y0 + y, z + math.cos(a) * rr)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]): [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-3); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, Matrix(), m, G, sharp=.45)
def peaks():
    mat('rock', '#8a5a86', '#583a72', 'stone', snow=.92, scale=.3, snowc='#fff0f0', flakes=.35); mat('cloud', '#fff6f4', '#ffe6ee', 'plain', rough=1, spec=0, sub=.5); mat('sunb', '#ffe9a8', glow=5)
    B = []
    for i in range(5):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); s0 = Vector((i * 7.3, i * 3.1, 1.7))
        for v in bm.verts: p = v.co.normalized(); d = sum(a * abs(noise.noise(p * f + s0 * f)) for a, f in ((.6, 1.1), (.26, 2.2), (.09, 4.4))); v.co = p * (.86 + d * .62)
        put(bm, M(), 'cloud', f'cl{i}', sharp=3); B.append(join(f'cl{i}'))
    W = 13 if UP else 30
    for i in range(900 if UP else 1500):
        z = 22 - (i / (900 if UP else 1500)) ** 1.7 * 150; x = rnd(-1, 1) * (W + max(0, 14 - z) * (.42 if UP else .75)); s = rnd(1.6, 4.6) * (1 + max(0, 6 - z) * .02); y = -9.6 + 1.6 * noise.noise(Vector((x * .09, z * .09, 3))) * 2 + (abs(x) / W) ** 2 * 1.4; o = bpy.data.objects.new('c', R.choice(B).data); o.matrix_world = TO @ M(x, y - s * .3, z, rnd(0, 6), rnd(0, 6), rnd(0, 6)) @ Matrix.Diagonal((s, s * rnd(.7, .9), s, 1)); sc.collection.objects.link(o)
    for o in B: o.hide_render = True
    S = ((-9.5, -9, 6.5, 15), (10.6, -13, 7.4, 16), (-5.2, -40, 9, 16), (8, -46, 10, 17), (-11.5, 5.5, 3.6, 8), (11.8, 4, 3.4, 8.6)) if UP else ((-29, -14, 11, 19), (30, -19, 12, 18), (-13, -52, 11, 15), (11, -60, 11, 14.5), (28, 1, 6.5, 10.5), (-28, 4.5, 5.5, 8.5), (-40, -46, 14, 20), (42, -52, 14, 19))
    for i, (x, z, r, h) in enumerate(S): ridge(x, z, r * 1.5, h * 1.45, 'rock', i * 3.7 + 1.3, -13)
    sky('#ff8a4a', '#ffc27a', 1.0); w = sc.world.node_tree; k = N(sc.world); bg = [n for n in w.nodes if n.type == 'BACKGROUND'][0]; z = [n for n in w.nodes if n.type == 'SEPXYZ'][0].outputs[2]; k.l.new(k.mix(k.ramp(z, .0, .3), lin('#ffc08a'), lin('#e8609a')), bg.inputs[0]); lp = k.add('LightPath').outputs[0]; k.l.new(k.math('ADD', .62, k.math('MULTIPLY', lp, .38)), bg.inputs[1])
    ball(M(0, 17 if UP else 13.5, -150, s=8.5 if UP else 8), 'sunb', G, 4); sun((-3, 5.5, -9), '#ff9a62', 4.2, .06); sun((6, 9, 9), '#b9a6ff', 1.5, .6); haze('#ffb08a', ('z', -30, -135, .7)); haze('#c79af0', ('y', -8.5, -14, .55)); return dict(pos=(0, 9, 26), pitch=14 if not UP else 21, fov=40 if not UP else 52, samples=26, exp=.9, bloom=.6, thr=1.1)
def arctic():
    from scipy.spatial import Voronoi
    mat('floe', '#ffffff', '#e4f2ff', 'snow', rough=.6, sub=.1); mat('side', '#7fd8f0', '#3fa8dc', 'plain', rough=.3, spec=.6); mat('under', '#7ffff0', '#5fe8e0', 'plain', glow=.35); mat('berg', '#c2e6ff', '#74b2ec', 'stone', snow=.7, scale=.12, rough=.4, spec=.5, snowc='#ffffff'); mat('deep', '#0c6a9c', '#0a4f88')
    m = mat('sea', '#1a8cb8'); k = N(m); k.n.clear(); pos = k.add('NewGeometry').outputs['Position']; n1 = k.add('TexNoise', {'Vector': k.add('Mapping', {'Vector': pos, 'Scale': (.6, 1.5, 1)}).outputs[0], 'Scale': 1.5, 'Detail': 6}).outputs[0]; bmp = k.add('Bump', {'Height': n1, 'Strength': .35, 'Distance': .25}).outputs[0]; big = k.add('TexNoise', {'Vector': pos, 'Scale': .13, 'Detail': 3}).outputs[0]
    p = k.add('BsdfPrincipled', {'Base Color': k.mix(k.ramp(big, .35, .65), lin('#0c6fa8'), lin('#2cb4cc')), 'Roughness': .16, 'Specular IOR Level': .5, 'Normal': bmp}); t = k.add('BsdfTransparent', {0: (*lin('#8ff0f0'), 1)}); x = k.add('MixShader', {0: .5}); k.l.new(t.outputs[0], x.inputs[1]); k.l.new(p.outputs[0], x.inputs[2]); k.l.new(x.outputs[0], k.add('OutputMaterial').inputs[0]); bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-160, 0, 40), (160, 0, 40), (160, 0, -260), (-160, 0, -260))]); put(bm, Matrix(), 'sea', G); bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-160, -4, 40), (160, -4, 40), (160, -4, -260), (-160, -4, -260))]); put(bm, Matrix(), 'deep', G)
    # the drifting ice: cells of a crooked net, pulled apart, open water in front
    S = 4.2; P = np.array([(x * S + rnd(-1.5, 1.5), z * S + rnd(-1.5, 1.5)) for x in range(-34, 35) for z in range(-34, 9)]); V = Voronoi(P)
    BG = ((-7.5, -7, 3.6, 7), (8.6, -9, 4.6, 9.5), (-3, -26, 5, 8), (7, -33, 4, 6.5), (-10.5, 7.5, 2.4, 3.4), (-13, -24, 5, 9)) if UP else ((-17.5, -7, 5.2, 9), (19.5, -9, 6, 12), (-9, -36, 5.4, 8.6), (10, -44, 5, 7.6), (-15, 7.5, 2.8, 4.6), (30, -34, 8, 13), (-32, -32, 7, 11), (15.6, 6.5, 2.4, 3.4), (-24, -20, 4, 6))
    def open_(x, z): a = noise.noise(Vector((x * .11, z * .11, 4.2))); return ((z > (-3.5 if UP else -5.5) + a * 7 and abs(x + 2) < (5.5 if UP else 10.5) + a * 6) and R.random() < .97) or (R.random() < .06)
    for i, (x, z) in enumerate(P):
        reg = V.regions[V.point_region[i]]
        if -1 in reg or not reg or z > 26 or abs(x) > 16 + (28 - z) * 1.1 or open_(x, z) or any(math.hypot(x - b[0], z - b[1]) < b[2] * .8 for b in BG): continue
        q = V.vertices[reg] - (x, z); q = q[np.argsort(np.arctan2(q[:, 1], q[:, 0]))]; k_ = rnd(.8, .9); e = []
        for a, b in zip(q, np.roll(q, -1, 0)): e += [a * .91 + b * .09, a * .5 + b * .5, a * .09 + b * .91]
        e = [Vector((v[0] * k_ * rnd(.97, 1.03), 0, v[1] * k_ * rnd(.97, 1.03))) for v in e]; n = len(e); h = rnd(.32, .6); y = rnd(-.04, .06); tx, tz = rnd(-.02, .02), rnd(-.02, .02); bm = bmesh.new(); rings = [[bm.verts.new((x + v.x * s, y + hh + v.x * tx + v.z * tz, z + v.z * s)) for v in e] for s, hh in ((.95, -.3), (1.0, h * .82), (.95, h), (.4, h + .06))]
        for a, b, mt in zip(rings, rings[1:], ('side', 'floe', 'floe')):
            fs = [bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])) for j in range(n)]
        bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); o = put(bm, Matrix(), 'floe', G, sharp=.5); o.data.materials.append(MATS['side'])
        for f in o.data.polygons: f.material_index = 1 if f.index < n else 0
        bm = bmesh.new(); bm.faces.new([bm.verts.new((x + v.x * 1.1, -.7, z + v.z * 1.1)) for v in e]); put(bm, Matrix(), 'under', G)
    for i, (x, z, r, h) in enumerate(BG):
        R.seed(i * 5 + 3); ang = [rnd(0, tau) for _ in range(4)]; bm = bmesh.new()
        for j in range(13): a = rnd(0, tau); q = rnd(.2, 1) ; bm.verts.new((x + math.sin(a) * r * q, -1.5, z + math.cos(a) * r * q)); u = rnd(0, 1); bm.verts.new((x + math.sin(a) * r * (1 - u) * .92 + r * .12, h * u ** .8 * rnd(.8, 1.05), z + math.cos(a) * r * (1 - u) * .92))
        bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
        for v in bm.verts: d = noise.noise(v.co * .45) * .1; v.co += Vector((d, d * .6, d)) * r * .24
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .35], offset=.06, segments=1, affect='EDGES'); put(bm, Matrix(), 'berg', G, sharp=.28); bm = bmesh.new(); bm.faces.new([bm.verts.new((x + math.sin(a) * r * 1.12, -.7, z + math.cos(a) * r * 1.12)) for a in np.arange(20) / 20 * tau]); put(bm, Matrix(), 'under', G)
    sky('#5fb4f4', '#d8f0ff', .95); sun((-8, 9, -3), '#fff0d8', 3.4, .04); haze('#dff2ff', ('z', -24, -120, .85)); return dict(pos=(0, 13, 24), pitch=26 if not UP else 34, fov=40 if not UP else 52, samples=32, exp=.92, bloom=.2, thr=1.3, sat=1.12)
def cave():
    mat('rock', '#6a4fd0', '#3a2696', 'stone', scale=.4, rough=.6); mat('ledge', '#b7a4ff', '#8f7ae8', 'snow', scale=.6, rough=.5); mat('wall', '#7a58e8', '#3a24a0', 'stone', scale=.25, rough=.7); mat('icicle', '#a8a4ff', '#6f6af0', rough=.15, spec=.8, glow=.08)
    mat('cy', '#4fe8ff', '#1fb8f0', rough=.1, spec=.9, glow=.34)['lc'] = '#3fdcff'; mat('pk', '#ff6ad4', '#e03cb4', rough=.1, spec=.9, glow=.34)['lc'] = '#ff5ac8'
    m = mat('sea', '#1c1a80'); k = N(m); k.n.clear(); pos = k.add('NewGeometry').outputs['Position']; wr = k.add('VectorMath', {0: pos, 1: k.add('VectorMath', {0: k.add('TexNoise', {'Vector': pos, 'Scale': .35, 'Detail': 2}).outputs[1], 'Scale': 4.4}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]
    v = k.add('TexVoronoi', {'Vector': wr, 'Scale': .42}, feature='DISTANCE_TO_EDGE').outputs[0]; v2 = k.add('TexVoronoi', {'Vector': wr, 'Scale': .9}, feature='DISTANCE_TO_EDGE').outputs[0]; ca = k.math('ADD', k.math('MULTIPLY', k.math('POWER', k.math('SUBTRACT', 1, k.ramp(v, 0, .13)), 2), .7), k.math('MULTIPLY', k.math('POWER', k.math('SUBTRACT', 1, k.ramp(v2, 0, .09)), 2), .25)); n1 = k.add('TexNoise', {'Vector': pos, 'Scale': 1.1, 'Detail': 3}).outputs[0]
    p = k.add('BsdfPrincipled', {'Base Color': (*lin('#1c1f8e'), 1), 'Roughness': .06, 'Specular IOR Level': .8, 'Normal': k.add('Bump', {'Height': n1, 'Strength': .12, 'Distance': .2}).outputs[0], 'Emission Color': k.mix(ca, lin('#1a35a8'), lin('#52b4ff')), 'Emission Strength': .5}); k.l.new(p.outputs[0], k.add('OutputMaterial').inputs[0]); bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-60, -6, 40), (60, -6, 40), (60, -6, -60), (-60, -6, -60))]); put(bm, Matrix(), 'sea', G)
    E = lambda z: 7.2 - .2 * z if UP else 12.4 - .44 * z; X = E(-22)
    # shore ledges, back wall, roof of stone teeth
    for q in (-1, 1):
        for z, r, t in ((-21, 4, -2.6), (-15, 3.6, -2), (-9.5, 3.2, -2.8), (-4.5, 2.7, -3.4), (0, 2.3, -4), (4, 2.1, -4.3), (8, 2, -4.6), (12, 2, -4.8), (16, 1.9, -4.8)): e = E(z) + r * .5; crag(q * (e + rnd(-.4, .4)), z, r, t + rnd(-.3, .3), 'rock', 'ledge', -12, 0, 12, .5); crag(q * (e + r * 1.1 + rnd(-.3, .3)), z - 1.2, r * 1.15, t + 2.2 + rnd(-.5, .5), 'rock', 'ledge', -12, 0, 12, .5); crag(q * (e + r * 2.5), z - 1, r * 1.6, t + 7.5, 'wall', None, -12, 0, 12)
    for i in range(13 if not UP else 9): u = i / (12 if not UP else 8) * 2 - 1; crag(u * (X + 5), -27 - 3 * (1 - u * u) + rnd(-.5, .5), rnd(3.2, 4.4), 14 + rnd(-2, 3), 'wall', None, -10, 0, 12); crag(u * (X + 2), -23.5 - 3.5 * (1 - u * u), rnd(1.8, 2.8), -4 + rnd(-.6, 1), 'rock', 'ledge', -10, 0, 11, .4)
    for i in range(90 if not UP else 60): x = rnd(-1, 1) * (X + 7); z = rnd(-26, -4); l = rnd(3, 6.4) * (1 + (abs(x) > X * .55) * .7) * (1 if z < -9 else .5); lathe(M(x, 11.5, z), [(0, -l), (.1 * l ** .7, -l * .5), (.3 * l ** .7, 0)], ('wall', 'icicle')[i % 3 == 0], 9, G, f=lambda a, h: 1 + .18 * math.cos(a * 3), cap=False)
    bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-60, 16, 0), (60, 16, 0), (60, 16, -60), (-60, 16, -60))]); put(bm, Matrix(), 'wall', G); bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-60, -12, -33), (60, -12, -33), (60, 20, -33), (-60, 20, -33))]); put(bm, Matrix(), 'wall', G)
    L = [(q * (E(z) + dx), y, z, k * (.8 if UP else 1.2), c) for q, z, dx, y, k, c in ((-1, -4.5, .4, -2.9, 2.0, 1), (1, -5.5, .5, -2.9, 2.1, 0), (-1, -15, .8, -1.5, 2.9, 0), (1, -15, .8, -1.5, 2.9, 1), (1, 6.5, .1, -4.0, 1.05, 1), (-1, 6, .2, -4.0, 1.1, 0))]; L[4:4] = [(-3.6 if UP else -8.5, -3.6, -21.5, 2.3, 1), (3.6 if UP else 8, -3.6, -21.5, 2.4, 0)]
    for x, y, z, s, c in L: crystal(x, y, z, s, 'pk' if c else 'cy', c, 7, 1.5)
    for i in range(14): q = R.choice((-1, 1)); z = rnd(-20, 12); crystal(q * (E(z) + 3.6 + rnd(-.6, .6)), -.6 - (z + 20) * .06, z, rnd(.4, .9), R.choice(('pk', 'cy')), None, 5, .8)
    for u, s in ((-.95, 1.5), (-.62, 1.1), (-.18, 1.0), (.14, 1.3), (.66, 1.2), (.97, 1.6)): crystal(u * (X + 1), -3.4, -23.2 - 2 * (1 - u * u), s, 'cy' if s in (1.5, 1.0, 1.2) else 'pk', None, 6, 1)
    if not UP: MARK.append(('crowd', (-E(.6) - .9, -3.3, .6), 2.2)); MARK.append(('crowd', (-E(1.8) + .8, -3.6, 1.8), 1.9)); MARK.append(('yeti', (E(2) + .6, -3.7, 2.4), 5))
    sky('#5a3cff', '#3a1cc0', .5); sun((2, 12, 5), '#8f7aff', .9, .5); lamp(0, 11, -12, '#b06aff', 1500, 3); sun((0, 9, 12), '#6a8cff', 1.1, .8); lamp(-9, 1, -20, '#38d8ff', 900, 2); lamp(9, 1, -20, '#ff5ac8', 900, 2); lamp(0, 5, -24, '#a08aff', 900, 3); lamp(-9, 8, 4, '#c08aff', 700, 2); lamp(9, 8, 4, '#c08aff', 700, 2); haze('#5a34d8', ('z', -12, -48, .6)); [setattr(o, 'visible_glossy', False) for o in bpy.data.objects if o.type == 'LIGHT']; return dict(pos=(0, 11, 22), pitch=26 if not UP else 34, fov=42 if not UP else 54, samples=28, exp=1.5, bloom=.5, thr=.9)
shot(**{0: lambda: canyon(0), 1: arctic, 2: cave, 3: peaks, 4: lambda: canyon(1)}[WHERE]())
