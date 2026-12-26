"""ZERA! DISCO: the stage and what lies under the dance floor.   python tools/blender/arena/disco.py out_dir part [quality 0..1] [view|floor|props]
parts: sahne (the stage, the same every night), sehir (city), orman (mushroom wood), retro, uzay (space), deniz (sea), kis (winter)"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *; import party; from party import *
OUT, I = sys.argv[1], sys.argv[2]; Q = float(sys.argv[3]) if len(sys.argv) > 3 else 1; ONLY = sys.argv[4] if len(sys.argv) > 4 else ''; os.makedirs(OUT, exist_ok=True); sc = start(); sc.cycles.diffuse_bounces = 2; paints(); R.seed(5)
mat('deck', '#5a2fa8', '#3c1f7c', 'stone', scale=.4, rough=.4, spec=.5); mat('deck2', '#3a2470', '#261650', rough=.4, spec=.5); mat('curtain', '#8d2fc8', '#5a1a94', 'cloth'); mat('cab', '#3a3048', '#241c30', 'wood'); mat('cone', '#4b4660', '#2c2838', rough=.4); mat('pinkg', '#ff3fa8', glow=1.5); mat('cyang', '#22d8f0', glow=1.4); mat('goldg', '#ffb52a', '#ff9a1a', glow=1.3); mat('violg', '#8a3cff', glow=1.3); mat('greeng', '#4ae05a', glow=1.2); mat('curtain2', '#c23fd0', '#8a2aa8', 'cloth')
HALF, SZ, FY = 6.9, -8.8, -.75; GY = {'sehir': -21, 'orman': -3.4, 'retro': -3.4, 'uzay': -3.4, 'deniz': -4.6, 'kis': -3.4}.get(I, -3.4)
def stage():
    # deck with neon lips and three steps down to the dance floor
    X(M(), 0, FY - .3, -10.1, 13, .6, 5.6, 'deck', .12); X(M(), 0, FY - .85, -10.1, 12.4, .6, 5.2, 'deck2', .1); X(M(), 0, FY - .12, -7.28, 12.9, .1, .1, 'pinkg', .04); X(M(), 0, FY - .5, -7.27, 12.9, .09, .1, 'cyang', .04)
    for i in range(16): X(M(), -6 + i * .8, FY - .31, -7.27, .5, .2, .06, ('pinkg', 'violg', 'cyang', 'goldg')[i % 4], .04)
    for i in range(13):
        for j in range(5): X(M(), -6 + i, FY + .01, -12.4 + j * 1.0, .94, .05, .94, 'deck' if (i + j) % 2 else 'deck2', .03)
    # curtain and star wall, leaning back a little
    w = M(0, FY, -11.6, -.3); n = 26
    for i in range(n): a = (i / (n - 1) - .5) * 2; h = 4.1 * math.sqrt(max(.05, 1 - (a * .93) ** 2)) + .3; T(w, [(a * 4.6, 0, -.15 * math.cos(a * 1.4)), (a * 4.6, h, -.15 * math.cos(a * 1.4))], .24, 'curtain' if i % 2 else 'curtain2', 8)
    for rr, mt, r_ in ((4.95, 'steel', .12), (5.35, 'steel', .12), (5.15, 'gold', .09)): T(w, [(math.cos(a) * rr, max(0, math.sin(a) * rr * .9), .25) for a in np.linspace(0, math.pi, 31)], r_, mt, 7)
    for i in range(25): a = i / 24 * math.pi; b = a + math.pi / 48; T(w, [(math.cos(a) * 4.95, math.sin(a) * 4.45, .25), (math.cos(b) * 5.35, math.sin(b) * 4.82, .25)], .05, 'steel', 5); B(w, math.cos(a) * 5.15, math.sin(a) * 4.63, .42, .16, .16, .12, 'whiteglow' if i % 2 else 'goldg', sub=2)
    def st(x, y, s, mt, rim): P(w @ M(x, y, .3, 0, 0, 0, s), star(1, .5), .16, rim, .05); P(w @ M(x, y, .4, 0, 0, 0, s * .78), star(1, .5), .16, mt, .04)
    st(0, 1.75, 1.55, 'pinkg', 'gold'); st(-2.45, 1.75, .85, 'cyang', 'violg'); st(2.45, 1.75, .85, 'cyang', 'violg'); st(-1.75, 3.35, .5, 'goldg', 'gold'); st(1.75, 3.35, .5, 'goldg', 'gold')
    # booth
    b = M(0, FY, SZ + .35); X(b, 0, .55, 0, 3.5, 1.1, .95, 'deck2', .14, seg=3); X(b, 0, 1.13, 0, 3.8, .12, 1.15, 'gold', .05); X(b, 0, .1, .1, 3.8, .2, 1.0, 'gold', .05); P(b @ M(0, .62, .52, s=.36), star(1, .5), .1, 'pinkg', .04)
    for q in (-1, 1):
        for i in range(5): h = (.62, .35, .74, .48, .26)[i]; X(b, q * (.55 + i * .24), .24 + h / 2, .5, .17, h, .07, ('cyang', 'violg', 'pinkg', 'goldg', 'greeng')[i], .03)
        L(b @ M(q * 1.15, 1.18, .05), [(.46, 0), (.46, .06), (0, .06)], 'steel', 26); L(b @ M(q * 1.15, 1.24, .05), [(.41, 0), (.41, .03), (.16, .035), (.15, .045), (0, .045)], 'black', 26); L(b @ M(q * 1.15, 1.285, .05), [(.14, 0), (0, .01)], 'pinkg', 16); T(b, [(q * 1.15 + .5, 1.3, -.25), (q * 1.15 + .42, 1.32, .1), (q * 1.15 + .22, 1.3, .2)], .028, 'white', 5)
    X(b, 0, 1.22, .05, .95, .12, .8, 'iron', .04); [B(b, (i - 1.5) * .2, 1.3, .2 - j * .22, .055, .05, .055, ('pinkg', 'cyang', 'goldg', 'greeng')[(i + j) % 4], sub=1) for i in range(4) for j in range(3)]
    # guests: jukebox, smoke machine, spotlight, the golden record, flight cases
    j = M(4.95, FY, SZ + .35, 0, -.25); X(j, 0, .75, 0, 1.15, 1.5, .8, 'wood', .1, seg=2); L(j @ M(0, 1.5, 0, tau / 4), [(.57, -.4), (.57, .4), (0, .4)], 'wood', 30); T(j, [(math.cos(a) * .56, 1.5 + math.sin(a) * .56, .4) for a in np.linspace(0, math.pi, 15)], .1, 'goldg', 7); T(j, [(-.56, 1.5, .4), (-.56, .2, .4)], .1, 'pinkg', 7); T(j, [(.56, 1.5, .4), (.56, .2, .4)], .1, 'cyang', 7); X(j, 0, 1.45, .4, .72, .5, .08, 'winglow', .06); L(j @ M(0, 1.5, .46, tau / 4), [(.24, 0), (0, .02)], 'black', 18); X(j, 0, .95, .42, .8, .16, .1, 'white', .03); [T(j, [(-.3 + i * .15, .2, .42), (-.3 + i * .15, .78, .42)], .04, 'gold', 5) for i in range(5)]; X(j, 0, .08, 0, 1.3, .16, .95, 'gold', .05)
    for q in (-1, 1):   # side islands with the big lights
        p = M(q * 9.3, FY, -7.4); L(p, [(.2, -1.7), (.9, -.9), (1.75, -.5), (1.85, -.3), (1.85, -.05), (1.75, 0), (0, 0)], 'deck', 34); ring(p @ M(0, -.17, 0), 1.86, .07, 'pinkg' if q < 0 else 'cyang', 34, 6); X(M(), q * 7.05, FY - .22, -8.4, 1.6, .2, 1.5, 'deck2', .06)
        k = p @ M(q * .75, 0, -.75); [T(k, [(0, 1.0, 0), (math.sin(a) * .5, 0, math.cos(a) * .5)], .05, 'iron', 6) for a in (.4, 2.5, 4.6)]; h = k @ M(0, 1.15, 0, -.9, 0, -q * .3); L(h, [(.3, -.45), (.36, -.2), (.42, .3), (.5, .35), (.5, .42), (.4, .42)], 'iron', 22); L(h, [(.4, .36), (0, .4)], 'violg' if q < 0 else 'cyang', 22)
    r = M(9.0, FY, -6.7, -.12, -.2); X(r, 0, .12, 0, .9, .24, .6, 'purple', .06); L(r @ M(0, .95, 0, tau / 4), [(.72, -.05), (.72, .05), (0, .05)], 'gold', 36); [ring(r @ M(0, .95, .055, tau / 4), rr, .015, 'orange', 30, 4) for rr in (.35, .46, .57)]; L(r @ M(0, .95, .05, tau / 4), [(.25, 0), (0, .03)], 'pinkg', 20); P(r @ M(0, .95, .1, s=.13), star(), .1, 'white', .01)
    s = M(-9.1, FY, -6.7, 0, .5); X(s, 0, .4, 0, .75, .5, 1.0, 'purple', .1, seg=2); L(s @ M(0, .42, .5, tau / 4), [(.2, 0), (.26, .3), (.2, .32), (.16, .1)], 'steel', 16); T(s, [(-.3, .62, 0), (-.2, .95, 0), (.2, .95, 0), (.3, .62, 0)], .05, 'gold', 6); X(s, .39, .45, 0, .04, .16, .3, 'greeng', .02)
    # golden rail around the dance floor, a hand lower than the pads
    e = HALF + .24
    for q in (-1, 1): X(M(), q * e, -.42, 0, .3, .42, 2 * e + .3, 'gold', .08); X(M(), 0, -.42, q * e, 2 * e + .3, .42, .3, 'gold', .08); X(M(), q * (e + .16), -.42, 0, .04, .14, 2 * e, 'pinkg', .02); X(M(), 0, -.42, q * (e + .16), 2 * e, .14, .04, 'pinkg' if q > 0 else 'cyang', .02)
    for x in (-1, 1):
        for z in (-1, 1): L(M(x * e, 0, z * e), [(.12, -1.5), (.34, -1.0), (.34, -.2), (.28, -.12), (0, -.1)], 'gold', 16); B(M(), x * e, -1.6, z * e, .26, .3, .26, 'cyang')
    for q, g in ((-1, 'spkL'), (1, 'spkR')):
        G[0] = g; k = M(q * 3.1, FY, SZ - .2, 0, -q * .12)
        for y, h, w_ in ((0, 1.5, 1.35), (1.52, 1.0, 1.15)):
            X(k, 0, y + h / 2, 0, w_, h, .95, 'cab', .08, seg=2); X(k, 0, y + h / 2, .47, w_ * .9, h * .9, .05, 'black', .05); rr = min(w_, h) * .36; L(k @ M(0, y + h * .46, .48, tau / 4), [(rr * 1.14, 0), (rr * 1.12, .09), (rr, .08), (rr * .85, .02), (rr * .4, -.12)], 'steel' if y else 'gold', 26, cap=False); L(k @ M(0, y + h * .46, .48, tau / 4), [(rr * .98, .05), (rr * .4, -.06), (rr * .3, .02), (0, .07)], 'cone', 26); ring(k @ M(0, y + h * .46, .57, tau / 4), rr * 1.06, .03, 'cyang' if y else 'pinkg', 28, 5)
            [B(k, a * w_ * .39, y + h * .9, .5, .05, .05, .03, 'gold', sub=1) for a in (-1, 1)]
        G[0] = 'static'
# ---------------------------------------------------------------- what lies below
SPOTS = []
def slab(x, z, a, b, mt, y=.0, h=.1, ry=0, r=.03): box(M(x, GY + y + h / 2, z, 0, ry), (a, h, b), mt, r, 'floor')
def winmat(name, wall, c1, c2, su=1.5, sv=1.25, on=.55, glow=1.5):
    m = mat(name, wall, wall); k = N(m); b = [n for n in k.n if n.type == 'BSDF_PRINCIPLED'][0]; p = k.add('SeparateXYZ', {0: k.add('NewGeometry').outputs['Position']}).outputs; u = k.math('MULTIPLY', k.math('ADD', p[0], p[1]), su); v = k.math('MULTIPLY', p[2], sv)
    cell = k.add('TexWhiteNoise', {'Vector': k.add('CombineXYZ', {0: k.math('FLOOR', u), 1: k.math('FLOOR', v)}).outputs[0]}); fu, fv = k.math('FRACT', u), k.math('FRACT', v); up = k.math('ABSOLUTE', k.add('SeparateXYZ', {0: k.add('NewGeometry').outputs['Normal']}).outputs[2])
    f = k.math('MULTIPLY', k.math('MULTIPLY', k.math('GREATER_THAN', fu, .22), k.math('LESS_THAN', fu, .78)), k.math('MULTIPLY', k.math('GREATER_THAN', fv, .25), k.math('LESS_THAN', fv, .8))); f = k.math('MULTIPLY', f, k.math('LESS_THAN', up, .5)); lit = k.math('MULTIPLY', f, k.math('LESS_THAN', cell.outputs[0], on)); col = k.mix(k.math('GREATER_THAN', cell.outputs[0], on * .6), lin(c1), lin(c2))
    base = b.inputs['Base Color'].links[0].from_socket; k.l.new(k.mix(f, base, lin('#1d2450')), b.inputs['Base Color']); k.l.new(col, b.inputs['Emission Color']); k.l.new(k.math('MULTIPLY', lit, glow), b.inputs['Emission Strength'])
def ground(h, mt, x0=-32, x1=32, z0=-44, z1=20, n=170):
    V, F = [], []
    for j in range(n + 1):
        for i in range(n + 1): x, z = x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * j / n; V.append((x, GY + h(x, z), z))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1))
    sheet(Matrix(), V, F, mt, 'floor')
def flat(h, *holes, low=-.12):   # the ground lies low where a pond will be
    def f(x, z):
        v = h(x, z)
        for px, pz, a, b in holes: k = min(1, max(0, (math.hypot((x - px) / a, (z - pz) / b) - 1.05) / .25)); v = low + (v - low) * k * k * (3 - 2 * k)
        return v
    return f
nz = lambda x, z, s, k=0: noise.noise(Vector((x * s, z * s, k)))
MARK = (-32, 32, -44, 20)
def city():
    global MARK; MARK = (-44, 44, -62, 18); mat('road', '#2b2c58', '#23234a', 'stone', scale=.5); mat('walk', '#6a62a8', '#514a8c', 'stone', scale=.5); mat('roof', '#5a4f98', '#443a7a', 'stone', scale=.6); mat('roof2', '#7a5aa8', '#5c4188', 'stone', scale=.6); mat('lawn', '#2f9a72', '#1f7058', 'cloth'); mat('lane', '#ffd45a', glow=.9); mat('street', '#ffb45a', glow=1.2)
    winmat('w1', '#4a4596', '#ffd27a', '#ff9ad8'); winmat('w2', '#6a3f96', '#ffb45a', '#ffe6a8', 1.2, 1.1, .6); winmat('w3', '#2f5fa0', '#8ff0ff', '#ffe08a', 1.8, 1.4, .5); winmat('w4', '#8a4590', '#ffd98a', '#ff8ac8', 1.4, 1.0, .55)
    def tower(x, g, k):
        G[0] = g; w = ('w1', 'w2', 'w3', 'w4', 'w1', 'w3')[k]; h = (10, 7.5, 9, 6, 5, 11.5)[k]; m = M(x, 0, 0); X(m, 0, .4, 0, 5.6, .8, 5.6, 'roof', .08); X(m, 0, h / 2 + .6, 0, 5, h, 5, w, .06)
        if k in (0, 5, 2): X(m, 0, h + 1.6, 0, 3.6, 2.4, 3.6, w, .06); top = h + 2.8; X(m, 0, h + .66, 0, 5.2, .25, 5.2, 'roof2', .06); X(m, 0, top + .06, 0, 3.8, .25, 3.8, 'roof2', .06)
        else: top = h + .6; X(m, 0, top + .1, 0, 5.2, .3, 5.2, 'roof2', .06)
        if k == 0: T(m, [(0, top, 0), (0, top + 2.6, 0)], .09, 'steel', 6); B(m, 0, top + 2.7, 0, .2, .2, .2, 'red' if 0 else 'pinkg'); X(m, 0, top + .5, 0, 1.5, .8, 1.5, 'roof', .06)
        if k == 1: L(m @ M(1, top + .2, -1), [(.8, .5), (.85, 1.7), (.1, 2.2), (0, 2.2)], 'wood', 16); [T(m, [(1 + a * .5, top, -1 + b * .5), (1 + a * .5, top + .8, -1 + b * .5)], .07, 'iron', 5) for a in (-1, 1) for b in (-1, 1)]; [X(m, -1.4, top + .45, z, 1.2, .5, .8, 'steel', .06) for z in (-1.2, .4)]
        if k == 2: L(m @ M(0, top + .15, 0), [(1.6, 0), (1.6, .1), (0, .1)], 'deck2', 28); ring(m @ M(0, top + .28, 0), 1.35, .07, 'goldg', 28, 5); [X(m, q * .4, top + .3, 0, .2, .06, 1.2, 'white', .02) for q in (-1, 1)]; X(m, 0, top + .3, 0, .7, .06, .2, 'white', .02)
        if k == 3: X(m, 0, top + .2, 0, 4.4, .16, 4.4, 'lawn', .05); [party.bush(m @ M(a, top + .2, b), .75, 'bush', 'pink') for a, b in ((-1.5, -1.5), (1.6, -1.3), (-1.5, 1.5))]; X(m, .7, top + .33, .8, 1.9, .12, 1.4, 'cyang', .05); parasol(m @ M(-.2, top + .2, -.6), 'pink', 'white', .8)
        if k == 4: X(m, 0, top + 1.3, -.6, 4.2, 1.9, .3, 'deck2', .1); [T(m, [(q * 1.6, top, -.6), (q * 1.6, top + .5, -.6)], .1, 'iron', 5) for q in (-1, 1)]; [P(m @ M(-1.4 + i * 1.4, top + 1.3, -.4, s=.55), star(1, .5), .12, c, .03) for i, c in enumerate(('cyang', 'pinkg', 'goldg'))]; X(m, 0, top + 2.3, -.6, 4.3, .1, .36, 'pinkg', .03); X(m, 0, top + .32, -.6, 4.3, .1, .36, 'pinkg', .03)
        if k == 5: L(m @ M(0, top, 0), [(1.5, 0), (1.2, .6), (.35, 2.0), (.08, 3.6), (0, 3.7)], 'roof2', 8, sharp=.1); B(m, 0, top + 3.7, 0, .16, .16, .16, 'cyang')
        lamp(x, 1.2, 4.4, '#ffb060', 220, .6); lamp(x - 4, 3, 2.6, '#c060ff', 130, 1)
        G[0] = 'static'
    for k in range(6): tower(200 + k * 24, f'b{k}', k)
    ground(lambda x, z: 0, 'road', -44, 44, -62, 18, 20); p = 8
    for i in range(-5, 6):
        for j in range(-8, 3):
            x, z = i * p, j * p; park = (i * 7 + j * 5) % 6 == 0 or (i, j) in ((0, 0), (0, 1)); slab(x, z, 6.3, 6.3, 'walk', 0, .16)
            if park: slab(x, z, 5.4, 5.4, 'lawn', .1, .12); [B(M(x + R.uniform(-2.2, 2.2), GY + .5, z + R.uniform(-2.2, 2.2)), 0, 0, 0, .6, .6, .6, 'bush', g='floor', sub=2, wob=.25) for _ in range(6)]; L(M(x, GY + .2, z), [(1.1, 0), (1.1, .2), (.9, .2), (.9, .1), (0, .1)], 'walk', 24, 'floor'); L(M(x, GY + .3, z), [(.88, 0), (0, .02)], 'cyang', 20, 'floor')
            else: SPOTS.append([x, GY, z, (1, 3, 4)[(i + j * 2) % 3] if abs(x) < 12 and -14 < z < 12 else (i * 3 + j * 7) % 6])   # nothing tall right under the dance floor
            for a, b in ((-1, -1), (1, 1)): B(M(x + a * 3.05, GY + .5, z + b * 3.05), 0, 0, 0, .13, .13, .13, 'street', g='floor', sub=1); lamp(x + a * 3.4, GY + 1.6, z + b * 3.4, '#ffa04a', 26, .4)
    for i in range(-6, 7):
        for j in range(-32, 9): slab(i * p - 4, j * 2, .12, .9, 'lane', .02, .04)
    for j in range(-9, 3):
        for i in range(-22, 23): slab(i * 2, j * p - 4, .9, .12, 'lane', .02, .04)
def wood():
    mat('soil', '#1f6b5c', '#123f46', 'cloth', scale=.5); mat('mossy', '#35a06a', '#1c6a54', 'cloth', scale=.5); mat('pond', '#2ab8d8', '#1470b0', glow=.35)
    PONDS = ((-11.5, 2.6, 2.6, 1.7), (12, 3.2, 2.7, 1.8), (1, 12.4, 3.2, 1.6), (0, 0, 3, 2)); ground(flat(lambda x, z: nz(x, z, .16) * .9 + nz(x, z, .6, 3) * .22 - .1, *PONDS), 'soil')
    for k in range(420): x, z = R.uniform(-30, 30), R.uniform(-40, 18); s = R.uniform(.35, 1.1); B(M(x, GY - .05, z), 0, 0, 0, s, s * .35, s, 'mossy', g='floor', sub=2, wob=.3)
    G[0] = 'floor'
    for k in range(150):
        x, z = R.uniform(-26, 26), R.uniform(-34, 17); h = R.uniform(.3, .75); T(M(x, GY, z), [(0, 0, 0), (0, h, 0)], .07, 'stalk', 5); L(M(x, GY + h, z, 0, 0, 0, h), [(.55, -.05), (.4, .25), (0, .4)], ('capA', 'capB', 'capC')[k % 3], 10); 
        if k % 4 == 0: lamp(x, GY + 1.0, z, ('#ff70c8', '#50d8ff', '#a878ff')[k % 3], 14, .3)
    for k in range(260): B(M(R.uniform(-28, 28), GY + .35, R.uniform(-36, 17)), 0, 0, 0, .06, .06, .06, ('lime', 'cyan', 'sun_')[k % 3], sub=1)
    for x, z, a, b in PONDS: L(M(x, GY + .1, z, 0, 0, 0, (a, 1, b)), [(1, 0), (.95, .12), (0, .12)], 'pond', 40, f=lambda q, h: 1 + .06 * math.sin(q * 3)); [L(M(x + math.cos(q) * a * .6, GY + .24, z + math.sin(q) * b * .6), [(.42, 0), (.42, .05), (0, .06)], 'leaf', 14) for q in (.5, 2.4, 4)]; [B(M(x + math.cos(q) * a * 1.03, GY + .1, z + math.sin(q) * b * 1.03), 0, 0, 0, .28, .22, .26, 'moon2', sub=2, wob=.2) for q in np.arange(0, 6.2, .42)]
    G[0] = 'static'
    for c, h, x, z in (('capA', 4.4, -13.2, -4.6), ('capB', 4.1, 13.4, -4.8), ('capC', 4.6, -16.6, .6), ('capA', 4.8, 16.6, 1.0), ('capB', 3.4, -12.4, 7.4), ('capC', 3.5, 12.8, 7.6), ('capC', 2.7, -6.2, 13.2), ('capA', 2.8, 6.4, 13.4), ('capB', 5.2, -21, -8), ('capC', 5.2, 21, -8.5), ('capA', 4, -11, -16), ('capB', 4.2, 11, -17), ('capC', 3.6, 0, -21)):
        m = M(x, GY, z); mushroom(m, h, c); mushroom(M(x + 1.7, GY, z + 1.0), h * .42, ('capB', 'capC', 'capA')[R.randrange(3)]); mushroom(M(x - 1.5, GY, z + .9), h * .3, ('capB', 'capC', 'capA')[R.randrange(3)])
    for x, z in ((-10.4, -1.8), (10.6, -1.4), (-14.2, 4.0), (14.6, 4.4), (-3.4, 14), (3.4, 14.4), (-18.5, -4), (18.6, -3.6), (-9, 10.4), (9.2, 10.4)): fern(M(x, GY, z, 0, x), 1.35)
def retro():
    mat('ngrid', '#2a1150', '#1c0a3c', rough=.4); mat('npink', '#ff3fc4', glow=1.4); mat('ncyan', '#19d8ff', glow=1.4); mat('pyr', '#4a1f8a', '#2c1160', 'stone', scale=.5)
    for x, z, h in ((14.4, -7, 5.2), (14.8, -.6, 5.6), (15, 5.8, 5.6), (7.8, 12.8, 4.4)):
        for d in (-1, 1):
            m = M(d * x, GY, z, 0, 0 if d < 0 else math.pi); b = .7; T(m, [(b * u * u, h * u * .8, 0) for u in np.linspace(0, 1, 8)], .15, 'violg', 8, taper=lambda u: 1.4 - .6 * u); [ring(m @ M(b * u * u, h * .8 * u, 0), .22 * (1.35 - .6 * u), .035, 'npink', 12, 5) for u in np.linspace(.08, .95, 9)]; t = m @ M(b, h * .8, 0)
            for k in range(9): q = t @ M(0, 0, 0, 0, k / 9 * tau); V = [(u * 2.2, .75 * u - 1.35 * u * u, 0) for u in np.linspace(0, 1, 7)]; T(q, V, .06, 'ncyan', 6); [T(q, [(u * 2.2, .75 * u - 1.35 * u * u, 0), (u * 2.2 + .28, .75 * u - 1.35 * u * u - .38 * math.sin(u * 3), s * .5 * math.sin(u * 2.9))], .035, 'cyang', 4) for u in (.25, .4, .55, .7, .85) for s in (-1, 1)]
            [B(t, math.cos(a) * .22, -.12, math.sin(a) * .22, .16, .16, .16, 'goldg', sub=2) for a in (0, 2, 4)]
    for x, z, s in ((-20, -3.4, 3), (20, -3.4, 3), (0, 13.4, 1.7), (-22, -15, 4), (22, -15, 4)):
        c = [(-s, 0, -s), (s, 0, -s), (s, 0, s), (-s, 0, s)]; m = M(x, GY, z, 0, .5); tip = (0, s * 1.35, 0); sheet(m, c + [tip], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'pyr')
        for a in c: T(m, [a, tip], .08, 'npink', 6)
        for f in (.3, .55, .78): q = [tuple(a[i] * (1 - f) + tip[i] * f for i in range(3)) for a in c]; [T(m, [q[i], q[(i + 1) % 4]], .05, 'ncyan', 5) for i in range(4)]
        T(m, [(*a,) for a in c], .08, 'npink', 6, closed=True)
def space():
    mat('gas', '#ffb06a', '#e0609a', 'cloth'); mat('gas2', '#ff86b8', '#a84fd0', 'cloth'); mat('sea_', '#2f9ae8', '#1f62c8', 'stone', scale=.5); mat('land', '#5fd08a', '#2f9a6a', 'stone', scale=.6); mat('crat', '#8d87ad', '#6a648c', 'stone')
    def planet(x, z, r, kind, y=GY - 1.5):
        m = M(x, y, z, .3, .4, .3, r)
        if kind == 'halka':
            L(m, [(max(1e-5, math.cos(e)), math.sin(e)) for e in np.linspace(-tau / 4, tau / 4, 25)], 'gas', 48)
            for h, t, c in ((-.62, .1, 'gas2'), (-.3, .13, 'cream'), (0, .1, 'gas2'), (.28, .15, 'cream'), (.6, .1, 'gas2')): e = math.asin(h); L(m, [(math.cos(e - t) * 1.004, math.sin(e - t)), (math.cos(e) * 1.012, h), (math.cos(e + t) * 1.004, math.sin(e + t))], c, 48, cap=False)
            L(m, [(1.35, .0), (1.36, .02), (1.95, .02), (1.96, 0)], 'gold', 64, cap=False); L(m, [(1.52, .028), (1.62, .028)], 'violg', 64, cap=False)
        elif kind == 'mavi':
            B(m, 0, 0, 0, 1, 1, 1, 'sea_', sub=5); s0 = R.uniform(0, 9)
            for k in range(16): d = Vector((R.uniform(-1, 1), R.uniform(-.8, 1), R.uniform(-1, 1))).normalized(); B(m @ Matrix.Translation(d * .74), 0, 0, 0, R.uniform(.3, .42), R.uniform(.3, .42), R.uniform(.3, .42), 'land', sub=3, wob=.12)
        else:
            B(m, 0, 0, 0, 1, 1, 1, 'moon2', sub=4, wob=.03)
            for k in range(16): d = Vector((R.uniform(-1, 1), R.uniform(-.5, 1), R.uniform(-.6, 1))).normalized(); q = m @ Matrix.Translation(d * .985) @ d.to_track_quat('Y', 'X').to_matrix().to_4x4(); s = R.uniform(.09, .24); L(q, [(s * 1.15, -.02), (s, .045), (s * .8, -.0), (0, -.01)], 'crat', 16, cap=False)
    G[0] = 'pA'; planet(-13.2, 3.4, 2.6, 'halka'); G[0] = 'pB'; planet(13.0, 5.4, 2.3, 'mavi'); G[0] = 'pC'; planet(12.6, -3.6, 1.35, 'ay'); G[0] = 'pD'; planet(1.2, 14.0, 1.5, 'halka'); G[0] = 'pE'; planet(-13.6, -12, 1.8, 'mavi'); G[0] = 'static'
    for k in range(40):
        a = k / 40 * tau; r = R.uniform(17, 24); x, z = math.cos(a) * r, -4 + math.sin(a) * r * .8; s = R.uniform(.2, .7); rock(M(x, GY - 3 + R.uniform(-1.5, 1.5), z), s, s, s * .9, 'crat')
    for x, z, s in ((-9.8, 9.2, .8), (10.2, 10.6, .6), (-17, -3, 1), (17.5, 1, .9)): m = M(x, GY - 1, z); rock(m, 1.3 * s, .8 * s, 1.1 * s, 'moon'); crystals(m @ M(0, .8 * s, 0), .55 * s)
    robot(M(-9.4, GY - .1, 9.0, 0, .3), .65); rocket(M(10.8, GY - 1.6, 11, -.3, 0, .75), .8)
    satellite = M(-10.8, GY - .4, -3.2, .5, .4, .4); X(satellite, 0, 0, 0, .7, .7, 1, 'gold', .08); [X(satellite, q * 1.35, 0, 0, 1.6, .06, .8, 'tile1', .02) for q in (-1, 1)]; [X(satellite, q * (.85 + i * .4), .04, 0, .04, .04, .8, 'white', .01) for q in (-1, 1) for i in range(4)]; dish(satellite @ M(0, .2, .1, .3, 0, 0, .5), 1)
def sea():
    ground(lambda x, z: nz(x, z, .13) * 1.0 + .07 * math.sin(z * 3 + nz(x, z, .4, 2) * 6 + x * .6) - .1, 'seasand'); G[0] = 'floor'
    for k in range(90): x, z = R.uniform(-29, 29), R.uniform(-40, 18); (starfish(M(x, GY + .1, z, 0, x), .4, ('coral2', 'pink', 'yellow')[k % 3]) if k % 3 == 0 else rock(M(x, GY - .1, z), R.uniform(.2, .6), R.uniform(.15, .4), R.uniform(.2, .5), 'searock') if k % 3 == 1 else scallop(M(x, GY + .1, z, 0, x), .35, 'coral3', 'lilac'))
    G[0] = 'static'
    for x, z, h, c in ((-13, 6, 3.6, 'coral'), (13.6, 5.4, 3.8, 'coral2'), (-15.5, -2, 4, 'coral3'), (15.8, -3, 4, 'coral'), (-5.4, 13, 2.6, 'coral2'), (5.4, 13.4, 2.7, 'coral3'), (-10.5, 10.4, 2.4, 'coral3'), (10.8, 10.6, 2.5, 'coral'), (-13, -14, 4, 'coral2'), (13, -15, 4, 'coral3'), (-21, 3, 4, 'coral2'), (21, 2, 4, 'coral2')): coral(M(x, GY, z), h, c); kelp(M(x + 1.5, GY, z + .5), h, 5); coral(M(x - 1.5, GY, z + .9), h * .45, ('coral3', 'coral', 'coral2')[R.randrange(3)])
    wreck(M(-17.5, GY + .3, -8, 0, .5), 2.2); column(M(11.8, GY, -.2), 3.6, 1, 1.2); column(M(17, GY, -7.5, 0, .4), 4, 0, 1.4); column(M(-11.6, GY, 1.2), 3, 1, 1.1); clam(M(-9.6, GY, 7.6, 0, .4), 1.3); chest(M(10.4, GY, 7.4, 0, -.4), 1.2); helmet(M(.4, GY, 13.2), 1.2); anchor(M(18.5, GY, 6), 1.6)
def winter():
    ground(flat(lambda x, z: nz(x, z, .12) * 1.5 + nz(x, z, .5, 4) * .18 - .1, (0, 2, 9, 10.35)), 'snow'); G[0] = 'floor'
    L(M(0, GY + .3, 2, 0, 0, 0, (1, 1, 1.15)), [(9, -.4), (8.8, .1), (8.4, .12), (8.3, .02), (0, .02)], 'ice', 80, f=lambda a, h: 1 + .05 * math.sin(a * 5) + .03 * math.sin(a * 11))
    G[0] = 'static'
    for x, z, h in ((-12.4, -3.4, 5.2), (12.6, -3, 5.4), (-15.2, 1.4, 5.8), (15.4, 1.8, 5.6), (-13.0, 7.4, 4.8), (13.2, 7.8, 5), (-6, 13.6, 3.8), (6.2, 13.8, 4), (-20, -5, 6), (20, -5.5, 6), (-11, -15, 5), (11, -16, 5.2), (-17, -14, 6), (17.4, -13, 6), (-20.5, 7, 5.6), (20.8, 7, 5.6)): pine(M(x, GY - .1, z, 0, x), h)
    for x, z, s in ((-10.6, 2.6, 1.15), (10.9, 3.4, 1.2), (.2, 13.4, 1.1)): G[0] = 'adam'; snowman(M(x, GY, z, 0, -x * .02), s, 'red' if x < 5 else 'blue')
    G[0] = 'static'; igloo(M(-17.6, GY, -8.6, 0, .5), 2.0); gingerhouse(M(17, GY, -8.4, 0, -.45), 1.45); sled(M(10.9, GY, 7.0, 0, -.4)); 
    for x, z, s, a, b in ((-10.8, 5.6, .9, 'red', 'yellow'), (-11.8, 6.3, .7, 'blue', 'white'), (-2.6, 14, .8, 'purple', 'yellow'), (2.9, 13.8, .8, 'leaf2', 'red'), (-10.8, -1.2, .8, 'pink', 'white'), (11.2, -.6, .85, 'yellow', 'red')): gift(M(x, GY, z, 0, x), s, a, b)
    for x, z in ((-9.6, 8.4), (9.7, 9.2), (-13.6, -6.6), (13.8, -6.4), (-3.8, 12.2), (4, 12.2)): lamppost(M(x, GY, z, s=1.4), 2)
    for x, z in ((-10, .2), (10.4, .8), (-8.8, 11), (8.8, 11.6)): iceshards(M(x, GY, z), 1.0)
{'sahne': stage, 'sehir': city, 'orman': wood, 'retro': retro, 'uzay': space, 'deniz': sea, 'kis': winter}[I]()
# ---------------------------------------------------------------- light
top, low, pw, sc_, sp, EXP, BG = {'sahne': ('#9a86ff', '#d060ff', .75, '#ffe6f4', 1.5, 1.15, '#000000'), 'sehir': ('#6a78ff', '#a050e0', .75, '#b8b0ff', 1.1, 1.3, '#1a1450'), 'orman': ('#58c8d8', '#5a60d0', .6, '#a8e8ff', .9, 1.3, '#0a2a3c'), 'retro': ('#8a50ff', '#ff50c8', .6, '#ffb0f0', .8, 1.1, '#170638'), 'uzay': ('#7080ff', '#a050ff', .4, '#fff0e0', 3.4, 1.05, '#0a0a2a'), 'deniz': ('#4aa0ff', '#2a50d0', .6, '#8fd0ff', 1.5, 1.0, '#0b3a94'), 'kis': ('#8090ff', '#a088ff', .8, '#ffe0c8', 1.1, 1.05, '#3a3a92')}[I]
sky(top, low, pw); sun((-8, 14, 9), sc_, sp, .1)
if I == 'sahne':
    for x, y, z, c, p_ in ((-4, 3.5, -7, '#ff60c0', 260), (4, 3.5, -7, '#50d8ff', 260), (0, 5, -6, '#fff0d8', 260), (0, 1.5, -10.6, '#ff70d0', 70), (-9.3, 1.5, -5.6, '#c070ff', 60), (9.3, 1.5, -5.6, '#50e0ff', 60)): lamp(x, y, z, c, p_, .5)
names = [g for g in PARTS if g != 'floor']; O = {g: join(g) for g in names}; fl = join('floor') if 'floor' in PARTS else None; print('tris', {g: sum(len(p.vertices) - 2 for p in o.data.polygons) for g, o in O.items()})
if I == 'sehir':
    COP = []
    for x, y, z, k in SPOTS: c = bpy.data.objects.new('c', O[f'b{k}'].data); c.location = TO @ Vector((x - 200 - k * 24, y, z)); sc.collection.objects.link(c); COP.append(c)
if ONLY == 'view': kit.look((0, 17.4, 12.4), (0, 0, -1.45), 46, OUT + '/view-' + I, 1280, 720, EXP, 16); sys.exit()
if ONLY in ('', 'floor') and fl:
    x0, x1, z0, z1 = MARK; hid = [o for o in sc.objects if o.type == 'MESH' and o is not fl]; W_ = int(2048 * Q); px = kit.camera(x0, x1, z0, z1, W_, int(26 * max(Q, .6)), hid, OUT + f'/f-{I}.exr'); u8 = film(px, EXP).astype('f'); h, w = u8.shape[:2]
    # the rim melts into the colour of the night
    yy, xx = np.mgrid[0:h, 0:w]; X_ = x0 + (xx + .5) / w * (x1 - x0); Z_ = z0 + (yy + .5) / h * (z1 - z0); s = (x1 - x0) / 64; r = np.hypot(X_ / s, (Z_ + 3 * s) / (1.12 * s) * np.where(Z_ > -3 * s, 1.0, .82)); k = np.clip((r - 15) / 13, 0, 1); k = (k * k * (3 - 2 * k))[..., None]; bg = np.array([int(BG[i:i + 2], 16) for i in (1, 3, 5)], 'f'); u8 = u8 * (1 - k) + bg * k
    json.dump({I + '_f': store((u8 + .5).astype('u1'), q=85)}, open(OUT + f'/f-{I}.json', 'w'))
if I == 'sehir': [bpy.data.objects.remove(c) for c in COP]; json.dump({'spots': SPOTS}, open(OUT + '/spots.json', 'w'))
if ONLY in ('', 'props'):
    if fl and I == 'sehir': bpy.data.objects.remove(fl)
    elif fl:   # in the game the ground is a flat photo: hills must not shade the feet of things
        up = fl.matrix_world.inverted()
        for v in fl.data.vertices: q = fl.matrix_world @ v.co; q.z = min(q.z, GY + .02); v.co = up @ q
    kit.VIEW[:] = [Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) for a in (-.85, -.4, 0, .4, .85) for e in (.5, .8, 1.15)]; L_ = list(O.values())
    for o in L_: cull(o, -99)
    print('culled', sum(len(p.vertices) - 2 for o in L_ for p in o.data.polygons)); px = bake(L_, int(2048 * Q), int(26 * max(Q, .6)), weight=(lambda n: 1.7 if n[:3] == 'spk' else 1) if I == 'sahne' else None); json.dump({I + '_p': store(film(tidy(px, .1), EXP), q=85)}, open(OUT + f'/p-{I}.json', 'w'))
    if I == 'sehir':
        for k in range(6): O[f'b{k}'].data.transform(Matrix.Translation((-200 - k * 24, 0, 0)))
    for o in L_: o.name = o.data.name = I + '_' + o.name.replace('static', 's')
    export(L_, OUT + f'/{I}.glb')
