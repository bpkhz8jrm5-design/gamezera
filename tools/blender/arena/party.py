"""Things that DISCO and TICK share: palms, pines, mushrooms, corals, crystals, sweets, houses and small toys.
Every maker takes a matrix m (where it stands, y = 0 is its foot) and draws into group g."""
from kit import *
import kit
tau = math.tau; G = ['static']
def paints():
    mat('sand', '#ffd28c', '#f0b970', 'stone', scale=.8, rough=.95, spec=.05); mat('wet', '#c79257', '#a87642', 'stone', scale=.6); mat('sstone', '#e6b87c', '#b98450', 'stone'); mat('sstone2', '#d6a468', '#a87444', 'stone'); mat('groove', '#8a5a34', '#6b4326', 'stone')
    mat('bark', '#a8703e', '#6b4324', 'wood', scale=.8); mat('wood', '#b9793f', '#74471f', 'wood'); mat('wood2', '#d79a58', '#94602c', 'wood'); mat('darkwood', '#7a4a28', '#4a2a15', 'wood'); mat('rope', '#e0b878', '#a87f45', 'cloth', scale=1.5); mat('straw', '#f0c25e', '#b98230', 'wood', scale=1.4)
    mat('leaf', '#4fb83a', '#2b8a34', 'cloth', scale=.3); mat('leaf2', '#86d13f', '#4fae38', 'cloth', scale=.3); mat('bush', '#3f9f45', '#256f38', 'cloth'); mat('rock', '#8d8290', '#5e5668', 'stone'); mat('moss', '#7bbf4a', '#4c8f3a', 'stone')
    mat('red', '#ff4b3a'); mat('orange', '#ff8f2a'); mat('yellow', '#ffd23f'); mat('teal', '#23c4b4', '#12908c', 'stone', scale=.4); mat('blue', '#2f8dff'); mat('purple', '#8f4dff'); mat('pink', '#ff62b0'); mat('white', '#fff8ee', '#e6dccf'); mat('black', '#231d2b'); mat('gold', '#ffc83d', '#e59a22', rough=.3, spec=.7); mat('steel', '#a9b2c8', '#7c86a0', rough=.35, spec=.6); mat('iron', '#565066', '#3a3548', rough=.4, spec=.5)
    mat('flame', '#ffa42a', '#ff7a14', glow=1.45); mat('flame2', '#ff7a1f', glow=4); mat('winglow', '#ffcf7a', glow=2.2); mat('cyan', '#4ff0ff', glow=2.4); mat('magenta', '#ff4fd0', glow=2.4); mat('violet', '#a45cff', glow=2.2); mat('lime', '#b8ff5a', glow=1.8); mat('sun_', '#ffe05a', glow=2.4); mat('whiteglow', '#fff2d8', glow=2.6)
    mat('snow', '#f6faff', '#dce9ff', 'snow', sub=.0); mat('ice', '#bfe8ff', '#7cc0f0', 'ice', spec=.5, rough=.25); mat('icecube', '#c9efff', '#8ad0f5', 'ice', scale=.6); mat('pine', '#2f8a4c', '#1c5f3c', 'cloth', snow=.55); mat('pinetrunk', '#7a4a2c', '#4b2b18', 'wood'); mat('srock', '#8f98b8', '#666f92', 'stone', snow=.7); mat('swood', '#b06f40', '#7a4826', 'wood', snow=.3)
    mat('lava', '#ff7a14', '#f23c08', 'stone', glow=1.25, scale=1.5); mat('basalt', '#6a525c', '#4a3843', 'stone'); mat('basalt2', '#8d6a6c', '#634850', 'stone'); mat('char', '#4a3640', '#2c1f29', 'wood'); mat('ember', '#ff8c22', '#ff5a10', glow=1.4); mat('obsid', '#54408a', '#2f2354', rough=.2, spec=.8)
    mat('choco', '#8a5232', '#663620', 'cloth'); mat('cream', '#fff1dc', '#ffe0c4'); mat('frost', '#ff8cc4', '#ff6cb0'); mat('ginger', '#d08a48', '#a8642c', 'cloth'); mat('mint', '#7df0cf', '#4fd4b0'); mat('lilac', '#c79bff'); mat('wafer', '#f2c987', '#d59d58', 'stone', scale=.8); mat('candyred', '#ff3f5e')
    mat('moon', '#c9c3e6', '#aea6d2', 'stone', scale=.8); mat('moon2', '#d6d0f0', '#aaa2d0', 'stone', scale=.7); mat('panel', '#e4e8ff', '#c2c8ec'); mat('panel2', '#6c5fb8', '#4c4192'); mat('crys', '#7fe8ff', '#8f7cff', 'ice', glow=.55, scale=.5); mat('crys2', '#d88aff', '#7f6cff', 'ice', glow=.6, scale=.5)
    mat('coral', '#ff6f9c', '#e84a86', 'stone', scale=1.4); mat('coral2', '#ff9a4f', '#ea6a34', 'stone', scale=1.4); mat('coral3', '#a66cff', '#7a45dd', 'stone', scale=1.4); mat('kelp', '#2fc58a', '#178a6b', 'cloth'); mat('marble', '#e8eef5', '#b3c3d6', 'stone', scale=.8); mat('seasand', '#f0dfb4', '#dcc79c', 'stone', scale=.8); mat('pearl', '#fff2fb', '#ffd9f0', glow=.5, spec=.8); mat('searock', '#6a86b8', '#45608f', 'stone'); mat('tile1', '#2f7fd0', '#1f5fae'); mat('tile2', '#39c2d6', '#22a0bb')
    mat('capA', '#ff5fae', '#e0368e', glow=.25); mat('capB', '#38cfee', '#1a9ed0', glow=.25); mat('capC', '#a76bff', '#7a3fe6', glow=.25); mat('stalk', '#f4e4ff', '#c8a8ea', 'cloth', glow=.12); mat('gill', '#ffc6ee', glow=1.0); mat('dot', '#fff6ff', glow=.9); mat('grass', '#2a7f5a', '#175244', 'cloth')
def B(m, x, y, z, a, b, c, mt, rx=0, ry=0, rz=0, sub=None, g=None, **k): return ball(m @ M(x, y, z, rx, ry, rz, (a, b, c)), mt, g or G[0], sub or (3 if max(a, b, c) > .38 else 2), **k)
def X(m, x, y, z, a, b, c, mt, r=.04, rx=0, ry=0, rz=0, seg=2, g=None, wob=0): return box(m @ M(x, y, z, rx, ry, rz), (a, b, c), mt, r, g or G[0], seg, wob)
def L(m, prof, mt, n=16, g=None, **k): return lathe(m, prof, mt, n, g or G[0], **k)
def T(m, pts, r, mt, n=8, g=None, **k): return tube([m @ Vector(p) for p in pts], r * m.to_scale()[1], mt, g or G[0], n, **k)
def ring(m, r, t, mt, n=24, k=6, g=None): return T(m, [(math.sin(i / n * tau) * r, 0, math.cos(i / n * tau) * r) for i in range(n)], t, mt, k, g, closed=True)
def P(m, pts, d, mt, r=.02, g=None): return plate(m, pts, d, mt, g or G[0], r)
def sheet(m, verts, faces, mt, g=None, up=True):
    """a thin skin; every face is turned to look up"""
    bm = bmesh.new(); V = [bm.verts.new(v) for v in verts]
    for f in faces: bm.faces.new([V[i] for i in f])
    bm.normal_update()
    if up: bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.y < 0])
    return put(bm, m, mt, g or G[0], sharp=.5)
def frond(m, l, w, droop, mt, n=7, notch=.6, g=None):
    """a palm leaf along +x: folded in the middle, saw-toothed rim"""
    V, F = [], []
    for i in range(n * 2 + 1):
        u = i / (n * 2); x = l * (u - .12 * u * u); y = .42 * l * u * .9 - droop * l * u ** 2.1; k = math.sin(min(1, u * 1.15 + .12) * math.pi) ** .6 * w * (1 if i % 2 == 0 else notch) * (1 if u < .99 else .05); V += [(x, y, 0), (x + .16 * l * k, y - k * .42, k), (x + .16 * l * k, y - k * .42, -k)]
    for i in range(n * 2): a, b = i * 3, i * 3 + 3; F += [(a, a + 1, b + 1, b), (a, b, b + 2, a + 2)]
    sheet(m, V, F, mt, g); T(m, [(l * (u - .12 * u * u), .378 * l * u - droop * l * u ** 2.1 + .015, 0) for u in np.linspace(0, .96, 6)], .035, 'leaf2', 4, g, taper=lambda u: 1.3 - u)
def palm(m, h=3.4, bend=.5, big=1):
    pts = [(bend * u * u, h * u, 0) for u in np.linspace(0, 1, 9)]; T(m, pts, .2, 'bark', 9, taper=lambda u: 1.35 - .6 * u + .35 * max(0, .15 - u) * 6)
    for i in range(1, 11): u = i / 11; ring(m @ M(bend * u * u, h * u, 0, 0, 0, -bend * .5 * u), .2 * (1.42 - .6 * u), .035, 'darkwood' if i % 2 else 'bark', 10, 5)
    t = m @ M(bend, h, 0)
    for k in range(9): frond(t @ M(0, .02 + .05 * (k % 3), 0, 0, k / 9 * tau + R.uniform(-.15, .15), 0), (2.05 + .3 * (k % 2)) * big, .62 * big, .62 + .2 * (k % 3), 'leaf' if k % 3 else 'leaf2')
    for k in range(4): a = k * 1.7; B(t, math.cos(a) * .24, -.18, math.sin(a) * .24, .17, .19, .17, 'darkwood', sub=2)
def rock(m, a, b, c, mt='rock'): B(m, 0, b * .4, 0, a, b, c, mt, ry=R.uniform(0, 6), sub=3, wob=.2)
def flower(m, mt='red', s=1):
    for k in range(5): a = k / 5 * tau; B(m, math.sin(a) * .1 * s, .02, math.cos(a) * .1 * s, .085 * s, .03 * s, .11 * s, mt, .35, a, sub=1)
    B(m, 0, .05 * s, 0, .05 * s, .05 * s, .05 * s, 'yellow', sub=1)
def bush(m, s=1, mt='bush', fl='red'):
    for k in range(6): a = k * 1.05; B(m, math.cos(a) * .36 * s, (.22 + .16 * (k % 2)) * s, math.sin(a) * .36 * s, .34 * s, .3 * s, .34 * s, mt, sub=2, wob=.22)
    B(m, 0, .46 * s, 0, .36 * s, .32 * s, .36 * s, mt, sub=2, wob=.2)
    for k in range(4): a = k * 1.6 + .4; flower(m @ M(math.cos(a) * .4 * s, .56 * s, math.sin(a) * .4 * s, .5 * math.sin(a), 0, -.5 * math.cos(a)), fl, 1.25 * s)
def tiki(m, s=1, w='wood', w2='darkwood', eye='winglow'):
    m = m @ M(s=s); L(m, [(.62, 0), (.64, .3), (.56, .34)], 'rock', 9); L(m, [(.5, .3), (.56, .5), (.52, 1.5), (.58, 2.5), (.48, 2.72), (0, 2.74)], w, 12)
    X(m, 0, 2.18, .5, 1.02, .2, .22, w2, .06); X(m, 0, 1.68, .56, .24, .62, .3, w2, .08)
    for q in (-1, 1): B(m, q * .27, 1.95, .5, .17, .13, .1, 'black', sub=2); B(m, q * .27, 1.95, .56, .09, .08, .08, eye, sub=2); P(m @ M(q * .62, 1.8, 0, 0, q * .5), [(-.1, -.5), (.24, -.3), (.3, .45), (0, .55), (-.1, .2)], .18, w2, .04)
    X(m, 0, .98, .52, .84, .5, .16, 'black', .1); [X(m, -.3 + i * .2, 1.13, .6, .16, .18, .08, 'white', .03) for i in range(4)]; [X(m, -.2 + i * .2, .82, .6, .16, .16, .08, 'white', .03) for i in range(3)]
    for k in range(7): a = (k - 3) * .33; P(m @ M(math.sin(a) * .42, 2.68, .05 * math.cos(a), -.15, 0, -a), [(-.13, 0), (.13, 0), (.17, .45), (0, .78), (-.17, .45)], .07, ('red', 'yellow', 'teal')[k % 3], .02)
    for y in (.5, 1.38, 2.42): ring(m @ M(0, y, 0), .56, .05, 'rope', 18, 5)
def torch(m, h=1.6, post='wood', bowl='darkwood', fl=True):
    L(m, [(.11, 0), (.09, .1), (.075, h - .25)], post, 8); L(m, [(.08, h - .3), (.2, h - .02), (.23, h), (.2, h + .03), (.15, h - .02), (0, h - .04)], bowl, 10); ring(m @ M(0, h - .16, 0), .15, .035, 'rope', 10, 5)
    if fl: L(m, [(.15, h), (.2, h + .12), (.12, h + .32), (.05, h + .48), (0, h + .6)], 'flame', 9); q = m @ Vector((0, h + .3, 0)); lamp(q.x, q.y + .4, q.z + .1, '#ff9a3a', 22, .2)
def hut(m, s=1):
    m = m @ M(s=s); [L(m @ M(x, 0, z), [(.12, -.6), (.12, .55)], 'darkwood', 8) for x in (-1.25, 0, 1.25) for z in (-.9, .9, 1.45)]
    for i in range(9): X(m, -1.4 + i * .35, .55, .25, .32, .12, 2.7, ('wood', 'wood2')[i % 2], .03)
    for i in range(8): X(m, -1.13 + i * .32, 1.35, -.95, .28, 1.5, .1, 'wood2', .03); [X(m, q * 1.22, 1.35, -.85 + i * .25, .1, 1.5, .23, 'wood2', .03) for q in (-1, 1)]
    for x in (-.85, .85): [X(m, x + i * .23, 1.35, .85, .21, 1.5, .1, 'wood', .03) for i in (-1, 0, 1)]
    X(m, 0, 1.2, .8, .7, 1.2, .06, 'winglow', 0); L(m @ M(0, 2.02, .9, 0, 0, tau / 4), [(.09, -1.35), (.09, 1.35)], 'darkwood', 8)
    for lay in range(5):
        y = 1.95 + lay * .3; w = 1.95 - lay * .3; d = 1.55 - lay * .27
        for sx in (-1, 1): [X(m, sx * w * (i / 7 * 2 - 1), y - .04 * (i % 2), d, .56 - lay * .05, .1, .62, 'straw', .04, rx=.72, ry=0) for i in range(4, 8)]
        for sz in (-1, 1): [X(m, sz * w, y - .04 * (i % 2), d * (i / 5 * 2 - 1), .62, .1, .56 - lay * .05, 'straw', .04, rz=-sz * .72) for i in range(6)]
    X(m, 0, 3.42, 0, 1.5, .22, .5, 'straw', .09); [X(m, 0, .3 - i * .22, 1.75 + i * .24, .9, .1, .3, 'wood2', .03) for i in range(3)]; q = m @ Vector((0, 1.2, 1.4)); lamp(q.x, q.y, q.z, '#ffb45a', 40, .3)
def parasol(m, a='red', b='white', s=1):
    m = m @ M(s=s) @ M(0, 0, 0, .1, 0, -.22); L(m, [(.05, 0), (.045, 2)], 'white', 8); n = 8
    for k in range(n):
        V, F = [], []; 
        for i in range(5):
            for j in range(5): u = i / 4; q = (k + j / 4) / n * tau; r = 1.15 * u * (1 - .06 * math.sin(j / 4 * math.pi) * u); V.append((math.sin(q) * r, 2.1 - .55 * u ** 1.8, math.cos(q) * r))
        for i in range(4):
            for j in range(4): F.append((i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5))
        sheet(m, V, F, a if k % 2 else b)
    B(m, 0, 2.14, 0, .08, .08, .08, a, sub=2)
def towel(m, a='blue', b='white'): [X(m, 0, .04, -.6 + i * .2, .75, .05, .2, a if i % 2 else b, .015) for i in range(7)]; X(m, 0, .12, -.62, .5, .16, .26, 'yellow', .07)
def surf(m, a, b, h=1.9):
    pts = [(math.sin(t) * .28 * (1 - .25 * math.cos(t)), h / 2 - math.cos(t) * h / 2) for t in np.linspace(0, tau, 21)[:-1]]; P(m, pts, .09, a, .03); P(m @ M(0, 0, .05), [(-.07, .12), (.07, .12), (.07, h - .15), (-.07, h - .15)], .03, b, .01); P(m @ M(0, h * .55, .06, s=.17), star(), .15, 'white', .02)
def castle(m, mt='sand', s=1, flag='red'):
    m = m @ M(s=s); X(m, 0, .22, 0, 1.0, .5, .8, mt, .06); X(m, 0, .6, 0, .55, .5, .5, mt, .05)
    for x, z, h, r in ((-.5, .38, .85, .2), (.5, .38, .85, .2), (-.5, -.38, .95, .2), (.5, -.38, .95, .2), (0, -.05, 1.3, .24)):
        L(m @ M(x, 0, z), [(r * 1.15, 0), (r, h * .75), (r * 1.25, h * .8), (r * 1.25, h), (0, h)], mt, 14); [X(m @ M(x, 0, z), math.sin(k / 6 * tau) * r * 1.05, h + .05, math.cos(k / 6 * tau) * r * 1.05, .1, .13, .1, mt, .02, ry=k / 6 * tau) for k in range(6)]
    X(m, 0, .22, .4, .24, .36, .06, 'groove', .06); T(m, [(0, 1.3, -.05), (0, 1.75, -.05)], .02, 'white', 5); P(m @ M(.14, 1.63, -.05), [(-.14, -.1), (.2, 0), (-.14, .1)], .03, flag, 0)
def chest(m, s=1, open_=True):
    m = m @ M(s=s); X(m, 0, .3, 0, 1.2, .58, .8, 'wood', .05); [X(m, x, .3, 0, .14, .62, .84, 'gold', .03) for x in (-.5, 0, .5)]; X(m, 0, .08, 0, 1.26, .14, .86, 'gold', .03)
    k = m @ M(0, .6, -.38, -1.0); [X(k, 0, .06 + .2 * math.sin(i / 5 * math.pi), .1 + i * .14, 1.2, .1, .2, 'wood', .03) for i in range(6)]; [T(k, [(x, .1 + .2 * math.sin(i / 6 * math.pi), i / 6 * .8) for i in range(7)], .06, 'gold', 5) for x in (-.55, .55)]
    for i in range(34): B(m, R.uniform(-.5, .5), .6 + R.uniform(0, .14), R.uniform(-.28, .32), .1, .03, .1, 'gold', R.uniform(-.7, .7), 0, R.uniform(-.7, .7), 1)
    for x, z, c in ((-.3, .1, 'red'), (.12, .2, 'cyan'), (.35, -.05, 'purple')): L(m @ M(x, .72, z, .3), [(0, -.1), (.1, 0), (.07, .06), (0, .06)], c, 6, sharp=.1)
def drum(m, s=1):
    m = m @ M(s=s); L(m, [(.42, 0), (.5, .2), (.52, .7), (.46, .9)], 'red', 18); L(m, [(.48, .86), (.5, .93), (.42, .97), (0, .97)], 'cream', 18)
    for i in range(12): a = i / 12 * tau; b = a + tau / 24; T(m, [(math.sin(a) * .5, .88, math.cos(a) * .5), (math.sin(b) * .52, .12, math.cos(b) * .5)], .025, 'rope', 5); T(m, [(math.sin(b) * .52, .12, math.cos(b) * .5), (math.sin(a + tau / 12) * .5, .88, math.cos(a + tau / 12) * .5)], .025, 'rope', 5)
    for y in (.1, .88): ring(m @ M(0, y, 0), .5, .045, 'gold', 20, 5)
    for q in (-1, 1): T(m, [(q * .3, 1.02, .2), (-q * .12, 1.12, -.25)], .035, 'wood2', 6); B(m, q * .3, 1.04, .2, .08, .08, .08, 'white', sub=2)
def starfish(m, s, mt): 
    for k in range(5): a = k / 5 * tau; T(m, [(0, .06 * s, 0), (math.sin(a) * .5 * s, .05 * s, math.cos(a) * .5 * s), (math.sin(a) * s, .02 * s, math.cos(a) * s)], .24 * s, mt, 7, taper=lambda u: 1 - .72 * u)
def scallop(m, s, mt='teal', rim='white'):
    """a fan shell that lies on the ground, open side to +z"""
    for i in range(9): a = (i - 4) * .27; T(m, [(0, .05 * s, .62 * s), (math.sin(a) * .5 * s, .17 * s, (.62 - math.cos(a) * .75) * s), (math.sin(a) * .98 * s, .06 * s, (.62 - math.cos(a) * 1.4) * s)], .15 * s, mt if i % 2 == 0 else rim, 6, taper=lambda u: .3 + .8 * u)
    B(m, 0, .06 * s, .66 * s, .3 * s, .1 * s, .14 * s, mt, sub=2)
# ---------------------------------------------------------------- winter
def pine(m, h=3.4, star_=True, lights=True):
    L(m, [(.26, 0), (.2, .7)], 'pinetrunk', 9)
    for k in range(5):
        r = (1.28 - k * .22) * h / 3.4; y = (.5 + k * .58) * h / 3.4; n = 18; ph = R.uniform(0, 6); L(m @ M(0, y, 0, 0, ph), [(r * .5, .1), (r, -.06), (r * .92, .06), (r * .5, .46), (.1, .98 * h / 3.4)], 'pine', n, f=lambda a, z, r=r: 1 + .1 * math.cos(a * 9))
        if lights:
            for i in range(6 - k // 2): a = i / (6 - k // 2) * tau + k; B(m, math.sin(a) * r * .96, y + .02, math.cos(a) * r * .96, .085, .095, .085, ('red', 'sun_', 'cyan', 'magenta')[(i + k) % 4], sub=1)
    if star_: P(m @ M(0, 3.46 * h / 3.4 + .1, 0, -.15, 0, 0, .3), star(), .3, 'sun_', .05)
def snowman(m, s=1, scarf='red', hat='black'):
    m = m @ M(s=s); B(m, 0, .55, 0, .68, .6, .66, 'snow', sub=4); B(m, 0, 1.38, 0, .5, .47, .48, 'snow', sub=4); B(m, 0, 2.02, 0, .38, .36, .37, 'snow', sub=4); ring(m @ M(0, 1.7, 0), .34, .1, scarf, 16, 7); X(m, .28, 1.35, .42, .2, .62, .1, scarf, .04, rz=.2)
    L(m @ M(0, 2.3, 0, .0, 0, -.12), [(.46, 0), (.46, .06), (.29, .07), (.27, .5), (0, .5)], hat, 18); ring(m @ M(.01, 2.42, 0, 0, 0, -.12), .285, .045, 'red', 14, 5); L(m @ M(0, 2.02, .36, tau / 4), [(.08, 0), (0, .42)], 'orange', 8)
    for q in (-1, 1): B(m, q * .14, 2.12, .33, .05, .06, .04, 'black', sub=2); T(m, [(q * .42, 1.45, .05), (q * .8, 1.7, .1), (q * 1.0, 1.95, .12)], .045, 'pinetrunk', 5); T(m, [(q * .8, 1.7, .1), (q * .98, 1.72, .2)], .03, 'pinetrunk', 5)
    [B(m, 0, 1.2 + i * .2, .47 - .03 * abs(i - 1), .05, .05, .04, 'black', sub=1) for i in range(3)]; [B(m, (i - 2) * .07, 1.86 + abs(i - 2) * .022, .355, .025, .025, .02, 'black', sub=1) for i in range(5)]
def igloo(m, s=1):
    m = m @ M(s=s)
    for r_ in range(6):
        e0 = r_ / 6 * tau / 4; e1 = (r_ + 1) / 6 * tau / 4; n = max(4, round(14 * math.cos(e0)));
        for i in range(n):
            a = (i + .5 * (r_ % 2)) / n * tau; e = (e0 + e1) / 2
            if abs(math.sin(a / 2)) < .3 and r_ < 3: continue
            X(m @ M(math.sin(a) * math.cos(e) * 1.45, math.sin(e) * 1.45, math.cos(a) * math.cos(e) * 1.45, 0, a) @ M(rx=-e), 0, 0, 0, tau * 1.45 * math.cos(e) / n * .96, .37, .34, 'icecube' if (i + r_) % 3 else 'snow', .07)
    B(m, 0, 0, 0, 1.38, 1.36, 1.38, 'iron', sub=3)
    for i in range(7): a = (i - 3) / 6 * math.pi; [X(m, math.sin(a) * .62, math.cos(a) * .72 + .1, z, .36, .3, .4, 'icecube', .06, rz=-a) for z in (1.4, 1.8)]
    X(m, 0, .4, 1.36, .9, .9, .05, 'winglow', .1); T(m, [(0, 1.4, 0), (0, 2.2, 0)], .035, 'wood', 6); P(m @ M(.24, 2.02, 0), [(-.24, -.16), (.3, 0), (-.24, .16)], .04, 'red', 0); q = m @ Vector((0, .6, 2.1)); lamp(q.x, q.y, q.z, '#ffb45a', 40, .3)
def lamppost(m, h=1.6):
    L(m, [(.17, 0), (.16, .12), (.07, .2), (.055, h - .3), (.12, h - .22), (.05, h - .16)], 'iron', 10); L(m, [(.13, h - .14), (.18, h + .16)], 'whiteglow', 6, sharp=.1); L(m, [(.24, h + .16), (.1, h + .32), (.03, h + .42), (0, h + .42)], 'snow', 8); q = m @ Vector((0, h, 0)); lamp(q.x, q.y + .2, q.z + .3, '#ffc87a', 20, .2)
def gift(m, s, a, b): X(m, 0, .5 * s, 0, s, s, s, a, .05 * s); X(m, 0, .5 * s, 0, s * .2, s * 1.03, s * 1.03, b, .02 * s); X(m, 0, .5 * s, 0, s * 1.03, s * 1.03, s * .2, b, .02 * s); [B(m, q * .2 * s, 1.1 * s, 0, .2 * s, .12 * s, .1 * s, b, rz=q * .5, sub=2) for q in (-1, 1)]; B(m, 0, 1.06 * s, 0, .08 * s, .08 * s, .08 * s, b, sub=2)
def sled(m):
    for q in (-1, 1): T(m, [(-1.1, .1, q * .4), (.8, .1, q * .4), (1.15, .25, q * .4), (1.2, .55, q * .4), (1.0, .62, q * .4)], .055, 'gold', 7); [X(m, x, .28, q * .4, .08, .36, .08, 'red', .02) for x in (-.8, 0, .7)]
    for i in range(4): X(m, -.05, .48, -.42 + i * .28, 2.0, .1, .25, 'red', .03)
    gift(m @ M(-.55, .53, 0, 0, .2), .62, 'blue', 'yellow'); gift(m @ M(.2, .53, .05, 0, -.15), .5, 'purple', 'white'); gift(m @ M(-.2, 1.1, 0, 0, .5), .36, 'leaf2', 'red'); gift(m @ M(.72, .53, -.05, 0, .1), .4, 'yellow', 'pink')
def penguin(m, s=1):
    m = m @ M(s=s); B(m, 0, .6, 0, .42, .56, .38, '#2b3a66', sub=3); B(m, 0, .55, .12, .33, .46, .3, 'white', sub=3); B(m, 0, 1.18, .02, .33, .32, .31, '#2b3a66', sub=3); [B(m, q * .12, 1.2, .2, .15, .16, .13, 'white', sub=2) for q in (-1, 1)]; [B(m, q * .11, 1.24, .32, .045, .055, .03, 'black', sub=2) for q in (-1, 1)]; L(m @ M(0, 1.13, .3, tau / 4), [(.08, 0), (0, .2)], 'orange', 8)
    [B(m, q * .16, .05, .14, .15, .06, .2, 'orange', sub=2) for q in (-1, 1)]; [B(m, q * .43, .65, .05, .09, .34, .18, '#2b3a66', rz=q * .4, sub=2) for q in (-1, 1)]; ring(m @ M(0, .95, .02), .3, .07, 'red', 14, 6)
def iceshards(m, s=1, mt='ice'): 
    for k in range(6): a = k * 1.05; h = s * R.uniform(.7, 1.5) * (1.5 if k == 0 else 1); q = 0 if k == 0 else .36 * s; L(m @ M(math.cos(a) * q, 0, math.sin(a) * q, math.sin(a) * .35 * (k > 0), k, -math.cos(a) * .35 * (k > 0)), [(.17 * s, 0), (.22 * s, h * .7), (0, h)], mt, 6, sharp=.1)
# ---------------------------------------------------------------- fire
def burnt(m, h=3.2):
    def br(p, d, l, r, n):
        q = p + d * l; mid = p + d * l * .5 + Vector([R.uniform(-.1, .1) for _ in range(3)]); T(m, [p, mid, q], r, 'char', 7, taper=lambda u: 1 - .38 * u)
        if n == 0: L(m @ Matrix.Translation(q), [(0, -.1), (.13, .05), (.1, .2), (0, .5)], 'ember', 7); return
        for k in range(3 if n > 1 else 2): a = k * tau / 3 + R.uniform(-.5, .5) + n; br(q, (d * .8 + Vector((math.cos(a) * .7, .35, math.sin(a) * .7))).normalized(), l * .66, r * .62, n - 1)
    br(Vector((0, -.1, 0)), Vector((R.uniform(-.1, .1), 1, 0)).normalized(), h * .42, .28, 2); T(m, [(.05, .1, .26), (-.03, .5, .25), (.05, .9, .22), (0, 1.2, .2)], .05, 'lava', 5); q = m @ Vector((0, h * .8, .6)); lamp(q.x, q.y, q.z, '#ff7a2a', 30, .5)
def demon(m, s=1): tiki(m, s, 'basalt2', 'basalt', 'ember'); [T(m, [(q * .4 * s, 2.5 * s, 0), (q * .85 * s, 2.7 * s, 0), (q * .95 * s, 3.25 * s, .1)], .17 * s, 'white', 7, taper=lambda u: 1.05 - u * .95) for q in (-1, 1)]
def volcano(m, s=1):
    m = m @ M(s=s); L(m, [(2.0, -.5), (1.75, .2), (1.2, 1.2), (.75, 2.2), (.62, 2.6), (.48, 2.6), (.4, 2.35), (0, 2.3)], 'basalt', 28, f=lambda a, y: 1 + .07 * math.sin(a * 5) + .05 * math.sin(a * 11 + y * 2)); L(m, [(.46, 2.36), (.46, 2.45), (0, 2.5)], 'lava', 18)
    for a in (-.3, .5, 1.5, -1.4): T(m, [(math.sin(a + .12 * math.sin(y * 4)) * r, y, math.cos(a + .12 * math.sin(y * 4)) * r) for r, y in ((.6, 2.62), (.72, 2.35), (.98, 1.75), (1.26, 1.2), (1.55, .65), (1.8, .2))], .13, 'lava', 6, taper=lambda u: 1.1 - .35 * u + .25 * math.sin(u * 14))
    for i in range(5): B(m, math.sin(i * 2) * .25, 2.85 + i * .22, 0, .3 + .07 * i, .24 + .05 * i, .3 + .06 * i, 'basalt2', sub=2, wob=.2)
    q = m @ Vector((0, 3, 1)); lamp(q.x, q.y, q.z, '#ff6a1f', 90, .5)
# ---------------------------------------------------------------- sweets
def swirl(m, r, a, b, d=.22):
    """a round sweet with a spiral, facing +z"""
    L(m @ M(0, 0, 0, tau / 4), [(r * .8, -d / 2), (r, -d * .2), (r, d * .2), (r * .8, d / 2), (0, d / 2 + .02)], b, 28)
    for k in range(5): pts = [(math.cos(k / 5 * tau + u * 2.2) * r * (.08 + .88 * u), math.sin(k / 5 * tau + u * 2.2) * r * (.08 + .88 * u), d / 2 + .015 - .06 * max(0, u - .75) * 4 * d) for u in np.linspace(0, 1, 9)]; T(m, pts, r * .15, a, 6, taper=lambda u: .25 + .95 * u)
def lolly(m, h=3.2, a='candyred', b='white'):
    T(m, [(0, 0, 0), (0, h - .7, 0)], .1, 'white', 9); [T(m, [(math.cos(i * .9) * .1, i * .11, math.sin(i * .9) * .1) for i in range(int((h - .8) / .11))], .035, a, 5)]; swirl(m @ M(0, h, 0, -.25), .82, a, b, .32); T(m, [(-.45, h - .95, .1), (0, h - .82, .16), (.45, h - .95, .1)], .1, 'lilac', 7); B(m, 0, h - .84, .2, .11, .11, .11, 'lilac', sub=2)
    for q, y, c in ((-1, h * .52, 'mint'), (1, h * .4, 'yellow')): T(m, [(0, y - .4, 0), (q * .5, y, .05)], .06, 'white', 6); swirl(m @ M(q * .68, y + .3, .05, -.2), .42, c, 'white', .2)
def cane(m, h=1.6):
    pts = [(0, u * h, 0) for u in np.linspace(0, .84, 5)] + [(.24 - math.cos(t) * .24, h * .86 + math.sin(t) * .24, 0) for t in np.linspace(.3, math.pi, 6)]; T(m, pts, .1, 'white', 9)
    for i in range(9): y = .1 + i * .15 * h / 1.6; ring(m @ M(0, y, 0, .5, 0, .35), .108, .04, 'candyred', 10, 5)
def gingerman(m, s=1):
    m = m @ M(s=s); [B(m, x, y, 0, a, b, .17, 'ginger', rz=r) for x, y, a, b, r in ((0, 2.2, .55, .52, 0), (0, 1.2, .5, .62, 0), (-.62, 1.45, .45, .2, .4), (.62, 1.45, .45, .2, -.4), (-.27, .4, .22, .48, -.12), (.27, .4, .22, .48, .12))]; [B(m, q * .19, 2.28, .15, .07, .08, .05, 'black', sub=2) for q in (-1, 1)]; T(m, [(math.sin(a) * .26, 2.18 - math.cos(a) * .2, .16) for a in np.linspace(-1, 1, 7)], .035, 'white', 5)
    [B(m, 0, 1.0 + i * .28, .17, .08, .08, .05, c, sub=2) for i, c in enumerate(('candyred', 'mint', 'yellow'))]; [T(m, [(q * .9 + math.cos(1.1) * -.02, 1.38 - q * 0, .16), (q * .84, 1.62, .15)], .035, 'white', 5) for q in (-1, 1)]; [T(m, [(q * .16, .12, .15), (q * .42, .16, .15)], .035, 'white', 5) for q in (-1, 1)]; B(m, 0, 1.68, .14, .1, .09, .07, 'candyred', sub=2); [B(m, q * .16, 1.7, .13, .14, .1, .05, 'candyred', sub=2) for q in (-1, 1)]
def gingerhouse(m, s=1):
    m = m @ M(s=s); X(m, 0, .9, 0, 2.2, 1.8, 1.8, 'ginger', .05); P(m @ M(0, 1.8, 0), [(-1.1, 0), (1.1, 0), (0, 1.15)], 1.75, 'ginger', .03); X(m, 0, .6, .92, .66, 1.15, .1, 'choco', .1); B(m, .18, .6, 1.0, .06, .06, .05, 'yellow', sub=2)
    for q in (-1, 1):
        k = m @ M(q * .62, 2.38, 0, 0, 0, -q * .82); X(k, 0, 0, 0, 1.75, .16, 2.3, 'cream', .07)
        for i in range(5):
            for j in range(4): B(k, -.62 + j * .42, .12, -.9 + i * .45, .12, .1, .12, ('candyred', 'mint', 'yellow', 'pink', 'blue')[(i + j) % 5], sub=1)
        T(m, [(q * 1.18, 0, .95), (q * 1.18, 1.75, .95)], .1, 'white', 8); [ring(m @ M(q * 1.18, .15 + i * .24, .95, .4, 0, .4), .11, .045, 'candyred', 9, 5) for i in range(7)]; X(m, q * .7, 1.0, .93, .4, .45, .06, 'winglow', .05); T(m, [(q * .7 - .2, 1.24, .97), (q * .7 + .2, 1.24, .97)], .05, 'white', 5); T(m, [(q * .7 - .2, .76, .97), (q * .7 + .2, .76, .97)], .05, 'white', 5)
        T(m, [(q * 1.25, 1.82, .98), (0, 3.04, .98)], .1, 'white', 7)
    [B(m, -1.1 + i * .275, 1.78 - .06 * (i % 2), .96, .11, .13, .1, 'cream', sub=2) for i in range(9)]; X(m, .62, 3.0, -.3, .4, .8, .4, 'choco', .04); B(m, .62, 3.45, -.3, .26, .14, .26, 'cream', sub=2); swirl(m @ M(0, 2.35, .92), .3, 'candyred', 'white', .14); q = m @ Vector((0, 1, 1.9)); lamp(q.x, q.y, q.z, '#ffc07a', 30, .3)
def cupcake(m, s=1, c='frost'):
    m = m @ M(s=s); L(m, [(.42, 0), (.62, .6), (0, .6)], 'choco', 22, f=lambda a, y: 1 + .05 * math.cos(a * 11)); [L(m @ M(0, .56 + i * .24, 0), [(.7 - i * .18, 0), (.74 - i * .18, .12), (.6 - i * .18, .28), (0, .3)], c, 22, f=lambda a, y: 1 + .05 * math.sin(a * 5 + y * 9)) for i in range(4)]; B(m, 0, 1.62, 0, .16, .16, .16, 'candyred', sub=2)
    for i in range(16): a = i * 2.4; r = .66 - .035 * i; B(m, math.sin(a) * r, .82 + i * .045, math.cos(a) * r, .06, .025, .025, ('yellow', 'mint', 'blue', 'white')[i % 4], ry=a, sub=1)
def gumdrops(m, s=1): [L(m @ M(x * s, 0, z * s, s=q * s), [(.36, 0), (.36, .2), (.26, .52), (.12, .64), (0, .66)], c, 14) for x, z, q, c in ((0, 0, 1.1, 'mint'), (.48, .2, .8, 'pink'), (-.44, .22, .9, 'lilac'), (.1, .5, .7, 'yellow'))]
# ---------------------------------------------------------------- space
def crystals(m, s=1):
    rock(m, .8 * s, .3 * s, .7 * s, 'moon')
    for k in range(8): a = k * .79; q = 0 if k == 0 else (.32 + .1 * (k % 2)) * s; h = s * (2.7 if k == 0 else R.uniform(1.0, 1.9)); w = s * (.34 if k == 0 else .2); t = .32 * (k > 0); L(m @ M(math.cos(a) * q, .1, math.sin(a) * q, math.sin(a) * t, k, -math.cos(a) * t), [(w * .75, 0), (w, h * .72), (0, h)], 'crys' if k % 2 == 0 else 'crys2', 6, sharp=.1)
    q = m @ Vector((0, 1.2 * s, .9 * s)); lamp(q.x, q.y, q.z, '#8fd8ff', 34 * s, .5)
def robot(m, s=1, c='panel', up=True):
    m = m @ M(s=s); X(m, 0, 1.05, 0, .9, .85, .66, c, .16, seg=3); X(m, 0, 1.08, .32, .56, .42, .08, 'black', .06); T(m, [(-.22, 1.08, .38), (-.08, 1.08, .38), (-.02, 1.2, .38), (.06, .96, .38), (.12, 1.08, .38), (.22, 1.08, .38)], .025, 'cyan', 5); X(m, 0, 1.95, 0, 1.12, .78, .8, c, .24, seg=3); X(m, 0, 1.95, .38, .84, .46, .1, 'black', .14)
    for q in (-1, 1): B(m, q * .2, 1.97, .43, .09, .12, .05, 'cyan', sub=2); L(m @ M(q * .56, 1.95, 0, 0, 0, -q * tau / 4), [(.2, 0), (.2, .1), (0, .12)], 'orange', 12); L(m @ M(q * .24, 0, .05), [(.24, 0), (.24, .14), (.13, .2), (.13, .66)], 'steel', 12); hi = up and q > 0; T(m, [(q * .5, 1.35, 0), (q * .82, 1.2 if not hi else 1.5, .1), (q * .8, .82 if not hi else 2.05, .16)], .09, 'steel', 7); B(m, q * .8, .75 if not hi else 2.15, .18, .15, .15, .15, 'orange', sub=2)
    T(m, [(0, 2.3, 0), (0, 2.6, 0)], .035, 'steel', 6); B(m, 0, 2.68, 0, .1, .1, .1, 'magenta', sub=2)
def rocket(m, s=1):
    m = m @ M(s=s); L(m, [(.3, .55), (.52, .8), (.66, 1.6), (.6, 2.5), (.38, 3.1)], 'panel', 22); L(m, [(.4, 3.05), (.2, 3.5), (.05, 3.8), (0, 3.85)], 'orange', 22); L(m, [(.3, .3), (.36, .58), (0, .6)], 'iron', 16); ring(m @ M(0, 1.05, 0), .575, .05, 'orange', 22, 6); ring(m @ M(0, 2.6, 0), .575, .05, 'orange', 22, 6)
    for k in range(4): a = k * tau / 4 + .5; P(m @ M(math.sin(a) * .5, 0, math.cos(a) * .5, 0, a - tau / 4), [(0, .75), (0, 1.6), (.45, .8), (.62, 0), (.4, .1)], .12, 'orange', .04)
    L(m @ M(0, 2.0, .58, tau / 4 - .05), [(.27, 0), (.27, .1), (.2, .12)], 'gold', 18); B(m, 0, 2.0, .6, .2, .2, .1, 'cyan', sub=2)
def dome(m, s=1): m = m @ M(s=s); L(m, [(1.05, 0), (1.05, .3), (.95, .34)], 'panel2', 24); B(m, 0, .32, 0, .92, .72, .92, 'crys', sub=4, flat=0); [T(m, [(math.sin(a) * math.cos(e) * .94, .32 + math.sin(e) * .75, math.cos(a) * math.cos(e) * .94) for e in np.linspace(0, tau / 4, 6)], .035, 'panel', 5) for a in [i / 6 * tau for i in range(6)]]; X(m, 0, .32, .95, .5, .6, .3, 'panel', .08); X(m, 0, .3, 1.1, .3, .44, .04, 'cyan', .04)
def dish(m, s=1): m = m @ M(s=s); [T(m, [(math.sin(a) * .5, 0, math.cos(a) * .5), (0, .9, 0)], .05, 'steel', 6) for a in (0, 2.1, 4.2)]; k = m @ M(0, 1.05, 0, .75, .4); L(k, [(.12, -.12), (.6, .08), (.95, .4), (.98, .42), (.9, .4), (.55, .14), (0, .02)], 'panel', 24); T(k, [(0, 0, 0), (0, .75, 0)], .035, 'steel', 6); B(k, 0, .8, 0, .11, .11, .11, 'magenta', sub=2)
def flagpole(m, a='purple', b='yellow'): T(m, [(0, 0, 0), (0, 2.1, 0)], .045, 'steel', 7); B(m, 0, 2.14, 0, .08, .08, .08, 'gold', sub=2); P(m @ M(.55, 1.7, 0), [(-.52, -.35), (-.2, -.3), (.2, -.38), (.52, -.33), (.52, .33), (.2, .28), (-.2, .36), (-.52, .33)], .05, a, .01); P(m @ M(.55, 1.68, .04, s=.24), star(), .1, b, .02)
def alien(m, s=1): m = m @ M(s=s); B(m, 0, .4, 0, .33, .42, .28, '#7fe06a'); B(m, 0, 1.05, 0, .52, .44, .42, '#7fe06a'); [B(m, q * .2, 1.08, .33, .14, .19, .1, 'black', rz=-q * .3, sub=2) for q in (-1, 1)]; [B(m, q * .22, 1.15, .42, .035, .045, .03, 'white', sub=1) for q in (-1, 1)]; [T(m, [(q * .2, 1.4, 0), (q * .3, 1.7, 0)], .03, '#7fe06a', 5) for q in (-1, 1)]; [B(m, q * .3, 1.76, 0, .09, .09, .09, 'magenta', sub=2) for q in (-1, 1)]; T(m, [(math.sin(a) * .16, .93 - math.cos(a) * .05, .41) for a in (-1, 0, 1)], .02, 'black', 4); T(m, [(.28, .55, .05), (.55, .75, .1), (.6, 1.05, .15)], .07, '#7fe06a', 6); T(m, [(-.28, .55, .05), (-.5, .35, .15)], .07, '#7fe06a', 6)
# ---------------------------------------------------------------- under water
def coral(m, h=2.4, mt='coral'):
    def br(p, d, l, r, n):
        q = p + d * l; T(m, [p, p + d * l * .5 + Vector((0, .05, 0)), q], r, mt, 7, taper=lambda u: 1 - .25 * u)
        if n == 0: B(m, *q, r * .95, r * .95, r * .95, mt, sub=2); return
        for k in range(3): a = k * tau / 3 + R.uniform(-.4, .4) + n; br(q, (d + Vector((math.cos(a) * .75, .3, math.sin(a) * .45))).normalized(), l * .72, r * .72, n - 1)
    rock(m, .7, .3, .6, 'searock'); br(Vector((0, 0, 0)), Vector((0, 1, 0)), h * .36, .2 * h / 2.4, 2)
def kelp(m, h=2.2, n=4): 
    for k in range(n): a = k * 1.7; V, F = [], []; N_ = 10; x0, z0 = math.cos(a) * .25, math.sin(a) * .25; hh = h * R.uniform(.7, 1.1); ph = R.uniform(0, 6); [V.extend([(x0 + math.sin(u * 7 + ph) * .16 * u - w, u * hh, z0 + .05), (x0 + math.sin(u * 7 + ph) * .16 * u + w, u * hh, z0 + .05)]) for u, w in ((i / N_, .14 * math.sin(min(1, i / N_ + .15) * math.pi) + .01) for i in range(N_ + 1))]; F = [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(N_)]; sheet(m, V, F, 'kelp', up=False)
def column(m, h=2.6, broken=True, s=1):
    m = m @ M(s=s); X(m, 0, .12, 0, 1.15, .24, 1.15, 'marble', .05); L(m, [(.5, .22), (.52, .36), (.42, .42), (.38, h - .4)], 'marble', 24, f=lambda a, y: 1 + .05 * math.cos(a * 12) * (1 if .45 < y < h - .45 else 0))
    if not broken: L(m, [(.38, h - .4), (.52, h - .24), (0, h - .24)], 'marble', 20); X(m, 0, h - .12, 0, 1.1, .24, 1.1, 'marble', .05)
    else: B(m, .05, h - .38, 0, .37, .16, .37, 'marble', sub=2, wob=.5)
    [B(m, math.cos(a) * .55, .2, math.sin(a) * .55, .16, .1, .14, 'kelp', sub=1) for a in (0, 1.4, 3)]; T(m, [(math.sin(u * 5) * .42, .2 + u * h * .6, math.cos(u * 5) * .42) for u in np.linspace(0, 1, 12)], .05, 'kelp', 5)
def wreck(m, s=1):
    m = m @ M(s=s) @ M(0, .1, 0, 0, 0, .16)
    for i in range(6):
        y = i * .24; w = .55 + .5 * (y / 1.3) ** .6
        for q in (-1, 1): T(m, [(x, y + .28 * (x / 1.7) ** 2, q * w * (1 - .75 * abs(x / 1.9) ** 3)) for x in np.linspace(-1.75, 1.75, 9)], .13, 'wood' if i % 2 else 'darkwood', 6)
    [X(m, x, .95, 0, .3, .08, 1.7, 'wood2', .02) for x in np.arange(-1.2, 1.3, .33)]; X(m, -1.3, 1.5, 0, .8, .8, 1.4, 'wood', .06); X(m, -1.3, 1.95, 0, .95, .1, 1.6, 'gold', .03); [X(m, -1.3 + .0, 1.5, .72, .3, .3, .05, 'winglow', .04)]
    L(m @ M(.15, .9, 0), [(.12, 0), (.09, 2.3)], 'darkwood', 8); T(m, [(-.75, 2.55, .05), (1.0, 2.6, .05)], .06, 'darkwood', 6); V = [(-.7 + i * .4, 2.55 - j * .32, .12 + .28 * math.sin(j / 4 * math.pi)) for j in range(5) for i in range(5)]; sheet(m, V, [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in range(4) for i in range(4) if (i, j) != (3, 3)], 'white', up=False); B(m, .1, 2.05, .46, .22, .2, .04, 'black', sub=2); P(m @ M(.38, 3.1, 0), [(-.24, -.16), (.36, 0), (-.24, .16)], .04, 'purple', 0)
def clam(m, s=1):
    m = m @ M(s=s)
    for k, (rx, y) in enumerate(((.12, .12), (-1.0, .5))):
        q = m @ M(0, y, -.35 if k else 0, rx)
        for i in range(9): a = (i - 4) * .33; T(q, [(0, 0, -.45), (math.sin(a) * .55, -.12 if not k else .16, -.45 + math.cos(a) * .6), (math.sin(a) * 1.0, .08 if not k else 0, -.45 + math.cos(a) * 1.2)], .19, 'coral3' if i % 2 else 'lilac', 7, taper=lambda u: .35 + .75 * u)
    B(m, 0, .42, .15, .27, .27, .27, 'pearl'); q = m @ Vector((0, .8, .8)); lamp(q.x, q.y, q.z, '#ffd0f0', 14, .2)
def anchor(m, s=1): m = m @ M(0, .15, 0, -.2, .3, .3, s); T(m, [(0, 0, 0), (0, 1.7, 0)], .11, 'iron', 9); T(m, [(math.sin(a) * .8, .75 - math.cos(a) * .75, 0) for a in np.linspace(-1.35, 1.35, 11)], .11, 'iron', 9, taper=lambda u: .6 + .9 * math.sin(u * math.pi)); [P(m @ M(q * .8, .62, 0, 0, 0, -q * .3), [(-.2, -.12), (.2, -.12), (0, .32)], .14, 'iron', .03) for q in (-1, 1)]; T(m, [(-.45, 1.4, 0), (.45, 1.4, 0)], .08, 'gold', 8); ring(m @ M(0, 1.88, 0, tau / 4), .2, .06, 'gold', 14, 6)
def helmet(m, s=1): m = m @ M(s=s); L(m, [(.72, 0), (.74, .18), (.5, .32)], 'gold', 20); B(m, 0, .78, 0, .58, .56, .56, 'gold'); L(m @ M(0, .8, .42, tau / 4), [(.34, 0), (.36, .16), (.28, .18)], 'steel', 18); B(m, 0, .8, .52, .28, .28, .08, 'cyan', sub=2); [L(m @ M(q * .5, .8, .05, 0, 0, -q * tau / 4), [(.2, 0), (.2, .12), (0, .14)], 'steel', 14) for q in (-1, 1)]; [T(m, [(x, .5, .6), (x, 1.08, .6)], .03, 'steel', 5) for x in (-.12, .12)]
def jelly(m, s=1, c='capA'): m = m @ M(s=s); L(m, [(.5, -.05), (.52, .05), (.42, .32), (.2, .48), (0, .52)], c, 20, f=lambda a, y: 1 + .05 * math.cos(a * 8) * (y < .1), cap=False); L(m, [(.44, 0), (0, .02)], 'gill', 16); [T(m, [(math.sin(a) * .3 + math.sin(u * 6 + k) * .06, -u * .9, math.cos(a) * .3) for u in np.linspace(0, 1, 7)], .04, 'gill', 5, taper=lambda u: 1 - .7 * u) for k, a in enumerate([i / 6 * tau for i in range(6)])]; [B(m, q * .14, .16, .42, .05, .07, .04, 'black', sub=2) for q in (-1, 1)]
def seashell(m, s=1): scallop(m, s, 'coral2', 'cream')
# ---------------------------------------------------------------- mushroom wood
def mushroom(m, h=2.6, c='capA'):
    bend = R.uniform(-.25, .25); T(m, [(bend * u * u, h * u, 0) for u in np.linspace(0, 1, 7)], .3 * h / 2.6, 'stalk', 12, taper=lambda u: 1.35 - .75 * u + .5 * max(0, .15 - u) * 4); t = m @ M(bend, h, 0, .1, 0, -bend * .4, h / 2.6); L(t, [(1.28, -.12), (1.36, .02), (1.2, .4), (.8, .78), (.36, .96), (0, 1.0)], c, 30, cap=False); L(t, [(1.27, -.11), (.6, .02), (.2, .06)], 'gill', 30, cap=False); ring(m @ M(bend * .5, h * .72, 0), .3 * h / 2.6, .07, 'stalk', 16, 6)
    for i in range(11): a = i * 2.4; e = .25 + (i % 4) * .3; r = 1.33 * math.cos(e); B(t, math.sin(a) * r, .08 + math.sin(e) * .9, math.cos(a) * r, .17, .06, .17, 'dot', math.cos(a) * (1.35 - e), 0, -math.sin(a) * (1.35 - e), 2)
    q = t @ Vector((0, -.5, .9)); lamp(q.x, q.y, q.z, {'capA': '#ff8ad0', 'capB': '#6fe4ff', 'capC': '#b98aff'}[c], 26 * h / 2.6, .5)
def fern(m, s=1): [frond(m @ M(0, 0, 0, 0, k / 7 * tau), 1.1 * s, .24 * s, .5, 'kelp' if k % 2 else 'leaf', 6, .5) for k in range(7)]
