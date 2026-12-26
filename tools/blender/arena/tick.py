"""ZERA! TICK: six islands on one plan.   python tools/blender/arena/tick.py out_dir island [quality 0..1] [view|floor|props]
islands: kum (sand), win, lav, sek (sweets), ay (moon), dip (sea floor)"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *; import party; from party import *
OUT, I = sys.argv[1], sys.argv[2]; Q = float(sys.argv[3]) if len(sys.argv) > 3 else 1; ONLY = sys.argv[4] if len(sys.argv) > 4 else ''; os.makedirs(OUT, exist_ok=True); sc = start(); sc.cycles.diffuse_bounces = 2; paints(); R.seed(5)
AR = 9.5; at = lambda a, r: (math.cos(a) * r, math.sin(a) * r)
# ground, ring stone, ring stone 2, joint, inlay 1, inlay 2, rock, post, post top, rope, emblem
K = {'kum': ('sand', 'sstone', 'sstone2', 'groove', 'teal', 'coral2', 'rock', 'wood', 'wood2', 'rope', 'sstone2'), 'win': ('snow', 'swood', 'swood', 'darkwood', 'blue', 'red', 'srock', 'pinetrunk', 'snow', 'red', 'white'), 'lav': ('basalt', 'basalt2', 'basalt2', 'char', 'lava', 'ember', 'basalt', 'char', 'basalt2', 'iron', 'lava'),
     'sek': ('cream', 'frost', 'frost', 'choco', 'mint', 'yellow', 'lilac', 'white', 'candyred', 'candyred', 'frost'), 'ay': ('moon', 'panel', 'panel2', 'black', 'cyan', 'magenta', 'moon', 'steel', 'magenta', 'cyan', 'panel'), 'dip': ('seasand', 'marble', 'marble', 'searock', 'tile1', 'coral3', 'searock', 'marble', 'gold', 'kelp', 'tile2')}[I]
GR, S1, S2, JO, IN1, IN2, RK, PO, PT, RO, EM = K
# ---------------------------------------------------------------- the ground, photographed from above
def arc(r0, r1, a0, a1, h, mt, y=0, r=.05, n=5):
    A = np.linspace(a0, a1, n); P(M(0, y + h / 2, 0, -tau / 4), [(math.cos(a) * r1, -math.sin(a) * r1) for a in A] + [(math.cos(a) * r0, -math.sin(a) * r0) for a in A[::-1]], h, mt, r, 'floor')
def flat(pts, h, mt, x=0, z=0, a=0, s=1, y=0, r=.03): P(M(x, y + h / 2, z, -tau / 4, 0, a, (s, s, 1)), pts, h, mt, r, 'floor')
def ground():
    n = 220; V = []; F = []; S = 15.5
    for j in range(n + 1):
        for i in range(n + 1):
            x, z = (i / n * 2 - 1) * S, (j / n * 2 - 1) * S; r = math.hypot(x, z); q = noise.noise(Vector((x * .35, z * .35, 1))) * .1 + noise.noise(Vector((x * 1.1, z * 1.1, 5))) * .035
            if I in ('kum', 'dip'): q += .028 * math.sin(z * 4.2 + x * 1.1 + noise.noise(Vector((x * .5, z * .5, 3))) * 6) * (.5 + noise.noise(Vector((x * .3, z * .3, 9))))
            if I == 'win' and r < 7.1: q = 0
            if I == 'sek' and r < 7.1: q = -.02
            if I == 'ay':
                for cx, cz, cr in ((-3.2, 1.6, 1.0), (2.4, -4.2, .8), (4.0, 3.7, .7), (-1.8, -4.8, .55), (1.0, 5.6, .5), (-5.2, -2.2, .45), (5.4, -.9, .45), (-3.4, 4.6, .4), (-11, 5, .9), (10.5, 6, .8), (0, 11.6, .9), (-4, 11, .5), (6, 10.4, .5)): d = math.hypot(x - cx, z - cz) / cr; q += (-.34 * cr * (1 - d * d) if d < 1 else .16 * cr * math.exp(-(d - 1) * 5)) + (.16 * cr * d ** 6 if d < 1 else 0)
            y = q * (1 if r < 11.2 else .6) - max(0, r - 11.4) * .56; V.append((x, y, z))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1))
    sheet(Matrix(), V, F, {'win': 'snow', 'sek': 'cream'}.get(I, GR), 'floor')
    # the middle: another floor and a big emblem
    if I == 'win': L(M(0, .03, 0), [(7.15, 0), (7.1, .03), (0, .03)], 'ice', 96, 'floor'); [T(M(0, .065, 0), [(math.cos(a0 + u) * r, 0, math.sin(a0 + u) * r) for u in np.linspace(0, l, 12)], .025, 'white', 4, 'floor') for a0, r, l in ((.4, 3.9, 1.3), (2, 4.6, .9), (3.6, 3.4, 1.4), (5, 5.2, .8), (1, 6, .7))]
    if I == 'sek':
        L(M(0, .0, 0), [(8.6, 0), (8.6, .02), (0, .02)], 'wafer', 96, 'floor')
        for k in range(-9, 10): [box(M(k * .95 * c, .03, k * .95 * s, 0, w), (17.5 * math.sqrt(max(.01, 1 - (k * .95 / 8.6) ** 2)), .06, .09), 'ginger', .03, 'floor') for c, s, w in ((.707, .707, -tau / 8 + tau / 4), (-.707, .707, tau / 8 - tau / 4))]
    y = .05 if I in ('win', 'sek') else .03
    if I in ('kum', 'lav'):
        T(M(0, y, 0), [(math.cos(u) * (.22 + u * .115), 0, math.sin(u) * (.22 + u * .115)) for u in np.linspace(0, 4.2 * math.pi, 70)], .13, EM, 6, 'floor'); ring(M(0, y, 0), 2.15, .14, EM, 60, 6, 'floor')
        for k in range(12): b = k % 2; flat([(-.42 if b else -.3, 0), (-.1, 1.0 if b else .7), (.22, 1.95 if b else 1.1), (.16, .9 if b else .6), (.42 if b else .3, 0)], .12, EM, math.sin(k / 12 * tau) * 2.45, math.cos(k / 12 * tau) * 2.45, math.pi + k / 12 * tau, y=-.02)
    if I == 'win':
        for k in range(6):
            q = M(0, y, 0, 0, k / 6 * tau); T(q, [(0, 0, 0), (0, 0, 3.1)], .11, 'white', 6, 'floor'); [T(q, [(0, 0, d), (e * l, 0, d + l)], .085, 'white', 6, 'floor') for d, l in ((1.1, .55), (1.8, .7), (2.5, .45)) for e in (-1, 1)]
        ring(M(0, y, 0), .8, .09, 'white', 40, 6, 'floor'); ring(M(0, y, 0), 6.3, .06, 'blue', 90, 6, 'floor')
    if I == 'sek':
        for k in range(12): pts = [(math.cos(k / 12 * tau + u * .9) * (.2 + u * 3.6), math.sin(k / 12 * tau + u * .9) * (.2 + u * 3.6)) for u in np.linspace(0, 1, 9)] + [(math.cos((k + 1) / 12 * tau + u * .9) * (.2 + u * 3.6), math.sin((k + 1) / 12 * tau + u * .9) * (.2 + u * 3.6)) for u in np.linspace(1, 0, 9)]; flat(pts, .1, ('candyred', 'white', 'frost', 'white')[k % 4], y=.0, r=.04)
        ring(M(0, .06, 0), 3.85, .13, 'white', 70, 6, 'floor')
    if I == 'ay': flat(star(2.5, 1.1), .1, 'panel', y=.0, r=.05); ring(M(0, .04, 0), 3.0, .08, 'cyan', 70, 6, 'floor'); [arc(3.5, 3.72, k / 6 * tau, k / 6 * tau + .6, .09, 'panel2') for k in range(6)]
    if I == 'dip':
        for q in (-1, 1): T(M(0, y, 0), [(q * 1.3, 0, -2.3), (q * 1.35, 0, -.9), (q * .8, 0, -.2), (0, 0, 0)], .16, 'tile2', 6, 'floor'); flat([(-.35, -.35), (0, .45), (.35, -.35)], .12, 'tile2', q * 1.3, -2.45)
        T(M(0, y, 0), [(0, 0, -2.6), (0, 0, 2.9)], .17, 'tile2', 6, 'floor'); flat([(-.4, -.35), (0, .5), (.4, -.35)], .12, 'tile2', 0, -2.75); T(M(0, y, 0), [(-.6, 0, 1.5), (.6, 0, 1.5)], .13, 'gold', 6, 'floor'); [arc(3.5, 3.75, k / 36 * tau, k / 36 * tau + .11, .08, ('tile1', 'tile2', 'gold')[k % 3]) for k in range(36)]
    # the ring of slabs under the fence
    if I == 'sek':
        L(M(), [(9.95, 0), (9.95, .1), (9.6, .22), (7.9, .22), (7.4, .16), (7.1, .02)], 'frost', 120, 'floor', f=lambda a, h: 1 + (.045 * math.sin(a * 9) + .025 * math.sin(a * 17 + 1) if h < .2 else 0) * (1 if h < .21 else 0), cap=False)
        for k in range(170): a = R.uniform(0, tau); x, z = at(a, R.uniform(7.7, 9.6)); T(M(x, .24, z, 0, R.uniform(0, 6)), [(-.13, 0, 0), (.13, 0, 0)], .045, ('white', 'yellow', 'mint', 'blue', 'candyred', 'lilac')[k % 6], 6, 'floor')
        for a in (.8, 2.35, 3.9, 5.5): x, z = at(a, 8.7); swirl(M(x, .24, z, -tau / 4), .75, 'candyred', 'white', .16) if 0 else [flat([(0, 0), (math.cos(j / 8 * tau) * .75, math.sin(j / 8 * tau) * .75), (math.cos((j + .5) / 8 * tau) * .8, math.sin((j + .5) / 8 * tau) * .8), (math.cos((j + 1) / 8 * tau) * .75, math.sin((j + 1) / 8 * tau) * .75)], .14, 'candyred' if j % 2 else 'white', x, z, y=.2, r=.02) for j in range(8)]
        return
    r0, r1 = 7.45, 9.35; L(M(), [(r0 - .12, 0), (r0 - .1, .04), (r1 + .1, .04), (r1 + .12, 0)], JO, 120, 'floor', cap=False); n = 28; a = 0; k = 0; W_ = [1.0, 1.0, 1.75, 1.0, 1.0, 1.25] * 5; W_ = W_[:n]; tot = sum(W_)
    while k < n:
        w = W_[k] / tot * tau; big = W_[k] > 1.5; mid = 1.2 < W_[k] < 1.5; e = .012; o = R.uniform(-.05, .05); am = a + w / 2
        arc(r0 + o - (.12 if big else 0), r1 + o + (.22 if big else 0), a + e, a + w - e, .14 + R.uniform(0, .03), (S1, S2)[k % 2] if I != 'ay' else ('panel', 'panel2')[k % 2], .02, .06); x, z = at(am, (r0 + r1) / 2); f = -am + tau / 4
        if big:
            arc(r0 + .22, r1 - .1, a + .05, a + w - .05, .03, JO, .15, .01)
            if I in ('kum', 'lav', 'dip'): scallop(M(x, .16, z, 0, f), .62, IN1 if I != 'dip' else 'coral3', {'kum': 'teal', 'lav': 'ember', 'dip': 'lilac'}[I])
            elif I == 'win': L(M(x, .16, z), [(.72, 0), (.7, .06), (0, .07)], IN1 if k % 4 else IN2, 40, 'floor'); [T(M(x, .24, z, 0, j / 3 * math.pi), [(0, 0, -.55), (0, 0, .55)], .05, 'white', 5, 'floor') for j in range(3)]; [T(M(x, .24, z, 0, j / 6 * tau), [(-.16, 0, .48), (0, 0, .3), (.16, 0, .48)], .04, 'white', 5, 'floor') for j in range(6)]
            else: L(M(x, .16, z), [(.62, 0), (.6, .1), (.5, .12)], 'steel', 32, 'floor', cap=False); B(M(x, .16, z), 0, 0, 0, .5, .16, .5, 'cyan', g='floor')
        elif mid or k % 3 == 0:
            arc(r0 + .3, r1 - .35, a + .06, a + w - .06, .03, IN1 if I != 'dip' else 'tile1', .16, .02)
            if I in ('kum', 'lav'): T(M(x, .2, z, 0, f), [(math.cos(u) * (.05 + u * .055), 0, math.sin(u) * (.05 + u * .055)) for u in np.linspace(0, 3 * math.pi, 24)], .05, 'cream' if I == 'kum' else 'basalt2', 5, 'floor')
            elif I == 'dip': [box(M(x, .18, z, 0, f) @ M((i - 2) * .2, 0, (j - 2.5) * .2), (.17, .07, .17), ('tile1', 'tile2', 'white', 'gold', 'coral')[R.randrange(5)], .02, 'floor') for i in range(5) for j in range(6)]
            elif I == 'win': flat(star(.42, .2, 6), .06, 'white', x, z, y=.18)
            else: arc(r0 + .7, r1 - .75, a + .1, a + w - .1, .04, IN2, .18, .02)
        a += w; k += 1
    ring(M(0, .1, 0), r0 - .1, .07, {'kum': 'sstone2', 'win': 'white', 'lav': 'lava', 'ay': 'cyan', 'dip': 'gold'}[I], 120, 6, 'floor')
    # what lies about: leaves, flowers, starfish, pebbles, cracks of fire
    if I == 'kum':
        for a in (.35, 1.05, 2.05, 2.75, 3.6, 4.4, 5.1, 5.85): x, z = at(a, 7.5); [frond(M(x, .05, z, 0, -a + b), 1.1, .26, .4, 'leaf' if b else 'leaf2', 6, .5, 'floor') for b in (-.6, 0, .6)]; flower(M(x, .2, z), 'red' if a < 3 else 'pink', 2.3)
        for x, z, s, c in ((-3.6, 5.3, .32, 'coral2'), (6.3, 2.2, .28, 'pink'), (-6.2, -2.4, .3, 'yellow'), (2.9, -6.0, .26, 'coral2')): starfish(M(x, .02, z, 0, x), s, c)
        G[0] = 'floor'; [scallop(M(x, .02, z, 0, x), .22, 'cream', 'pink') for x, z in ((6, 4), (-6.5, 1.6), (1.6, 6.5), (-1.5, -6.6))]; G[0] = 'static'
    if I == 'lav':
        for k in range(16):
            a = k / 16 * tau + R.uniform(-.1, .1); p = [at(a + R.uniform(-.09, .09), r) for r in np.linspace(4.7, 7.2, 6)]; T(M(0, .0, 0), [(x, 0, z) for x, z in p], .09, 'lava', 5, 'floor', taper=lambda u: .3 + .9 * u)
        for k in range(12): a = k / 12 * tau + .2; p = [at(a + R.uniform(-.06, .06), r) for r in np.linspace(10.1, 13.6, 7)]; T(M(0, 0, 0), [(x, .02 - max(0, math.hypot(x, z) - 11.4) * .56, z) for x, z in p], .17, 'lava', 5, 'floor', taper=lambda u: .4 + u)
    if I == 'dip': [starfish(M(x, .02, z, 0, x), s, c) for x, z, s, c in ((-4.6, 3.7, .36, 'coral2'), (6.2, 1.6, .32, 'pink'), (-5.8, -3, .3, 'coral'), (3, -5.7, .3, 'yellow'))]
    for k in range(70 if I != 'win' else 20): a = R.uniform(0, tau); r = R.uniform(4.2, 7.0) if k % 2 else R.uniform(10, 13); x, z = at(a, r); s = R.uniform(.05, .13); B(M(x, .0 - max(0, r - 11.4) * .56, z), 0, 0, 0, s, s * .6, s * .8, RK, g='floor', sub=2, wob=.2)
    if I == 'kum': [B(M(4.4 + (k % 2) * .3 - k * .33, .0, 5.0 - k * .42, 0, .6), 0, 0, 0, .13, .035, .2, 'groove', g='floor') for k in range(6)]
# ---------------------------------------------------------------- what stands on it
def fence():
    NP, PR = 28, AR + .45; posts = [at(k / NP * tau + .06, PR) for k in range(NP)]
    for k, (x, z) in enumerate(posts):
        m = M(x, 0, z, R.uniform(-.05, .05), k, R.uniform(-.05, .05))
        if I == 'sek': T(m, [(0, 0, 0), (0, .95, 0)], .13, 'white', 9); [ring(m @ M(0, .16 + i * .2, 0, .45, 0, .3), .14, .045, 'candyred', 10, 5) for i in range(4)]; B(m, 0, 1.08, 0, .2, .2, .2, ('mint', 'yellow', 'lilac', 'frost')[k % 4], sub=2)
        elif I == 'ay': L(m, [(.2, 0), (.18, .12), (.09, .18), (.08, .85), (.16, .9), (.16, .98), (0, 1)], 'steel', 12); B(m, 0, 1.08, 0, .14, .14, .14, 'magenta' if k % 2 else 'cyan', sub=2)
        elif I == 'dip': L(m, [(.22, 0), (.22, .1), (.14, .16), (.12, .85), (.2, .95), (.2, 1.04), (0, 1.04)], 'marble', 14); B(m, 0, 1.13, 0, .13, .13, .13, 'pearl', sub=2)
        else: L(m, [(.18, 0), (.16, .5), (.155, 1.02), (.12, 1.07), (0, 1.07)], PO, 9, f=lambda a, y: 1 + .05 * math.sin(a * 3 + k)); L(m, [(.13, 1.06), (.1, 1.09), (0, 1.1)] if I != 'win' else [(.19, 1.0), (.2, 1.1), (.12, 1.2), (0, 1.22)], PT, 9)
        if I not in ('ay',): [ring(m @ M(0, y, 0), .175, .045, RO, 12, 5) for y in (.7, .79)]
    for k in range(NP):
        (x0, z0), (x1, z1) = posts[k], posts[(k + 1) % NP]; T(Matrix(), [(x0 + (x1 - x0) * u, .75 - math.sin(u * math.pi) * .25, z0 + (z1 - z0) * u) for u in np.linspace(0, 1, 9)], .055 if I != 'ay' else .035, RO, 6)
        if I == 'win' and k % 2: [B(Matrix(), x0 + (x1 - x0) * u, .75 - math.sin(u * math.pi) * .25 - .1, z0 + (z1 - z0) * u, .08, .1, .08, ('sun_', 'cyan', 'magenta')[i], sub=1) for i, u in enumerate((.25, .5, .75))]
def shore():
    for k in range(34):
        a = k / 34 * tau + R.uniform(-.08, .08); r = AR + R.uniform(2.3, 3.4); x, z = at(a, r); s = R.uniform(.38, .72); m = M(x, -.55, z)
        rock(m, s * R.uniform(.9, 1.3), s, s * R.uniform(.8, 1.2), RK); 
        if k % 3 == 0 and I in ('kum', 'dip'): B(m, .1, s * 1.05, .1, s * .6, s * .25, s * .55, 'moss' if I == 'kum' else 'kelp', sub=2, wob=.3)
        if I == 'lav' and k % 3 == 0: L(m @ M(.4, .3, .5, .2, 0, -.2), [(.2, 0), (.24, .7), (0, 1.2)], 'obsid', 6, sharp=.1)
    for k in range(14):
        a = k / 14 * tau + .2 + R.uniform(-.1, .1); x, z = at(a, AR + R.uniform(1.15, 1.5)); m = M(x, 0, z, 0, R.uniform(0, 6)); s = R.uniform(.8, 1.05)
        if I == 'kum': bush(m, s, 'bush', ('red', 'pink', 'yellow')[k % 3])
        elif I == 'win': rock(m, s * .75, s * .5, s * .6, 'snow') if k % 2 else iceshards(m, s * .55)
        elif I == 'lav': rock(m, s * .6, s * .5, s * .55, 'basalt2') if k % 2 else iceshards(m, s * .6, 'obsid')
        elif I == 'sek': gumdrops(m, s) if k % 2 else cupcake(m, .55 * s, ('frost', 'mint', 'lilac')[k // 2 % 3])
        elif I == 'ay': rock(m, s * .6, s * .4, s * .5, 'moon2') if k % 2 else crystals(m, .38 * s)
        else: coral(m, 1.1 * s, ('coral2', 'coral3')[k // 2 % 2]) if k % 2 else kelp(m, 1.2 * s, 5)
TREES = [(-2.55, 2.3, 1.12), (-1.75, 2.6, 1.0), (-1.32, 3.4, 1.12), (-.42, 3.3, 1.08), (.62, 3.0, .92), (2.55, 2.9, .95), (3.3, 2.6, .98)]
TORCH = [-2.75, -1.95, -1.15, -.3, .55, 2.15, 2.95, 3.75]
def sights():
    def pl(a, r, y=0, ry=None, s=1): x, z = at(a, AR + r); return M(x, y - max(0, r - 1.9) * .5 - .04, z, 0, (math.atan2(-x, 14 - z) * .45 if ry is None else ry), 0, s)
    for k, (a, r, s) in enumerate(TREES):
        m = pl(a, r, 0, R.uniform(0, 6) if I in ('kum', 'lav', 'win') else None)
        if I == 'kum': m = pl(a, r, 0, 0 if math.cos(a) > 0 else math.pi); palm(m, 3.4 * s, .75, 1.05 * s)
        elif I == 'win': pine(m, 3.5 * s)
        elif I == 'lav': burnt(m, 3.6 * s)
        elif I == 'sek': lolly(m, 3.1 * s, ('candyred', 'lilac', 'frost', 'mint')[k % 4])
        elif I == 'ay': crystals(m, 1.12 * s)
        else: coral(m, 3.0 * s, ('coral', 'coral3', 'coral2')[k % 3]); kelp(pl(a + .09, r + .4), 2.2)
    ST = {'kum': lambda m: tiki(m, 1.0), 'win': lambda m: snowman(m, 1.05), 'lav': lambda m: demon(m, .95), 'sek': lambda m: gingerman(m, .98), 'ay': lambda m: robot(m, .98), 'dip': lambda m: column(m, 2.8)}[I]; ST(pl(-2.2, 2.4)); ST(pl(-.05, 2.6))
    m = pl(-.78, 3.6); {'kum': lambda: hut(m, 1.05), 'win': lambda: igloo(m, 1.15), 'lav': lambda: volcano(m, 1.1), 'sek': lambda: gingerhouse(m, .95), 'ay': lambda: (rocket(m, .95), dome(pl(-.98, 3.2), .8)), 'dip': lambda: wreck(m, 1.1)}[I]()
    for a in TORCH:
        m = pl(a, 1.05)
        if I in ('kum', 'lav'): torch(m, 1.62, 'wood' if I == 'kum' else 'char', 'darkwood' if I == 'kum' else 'iron', True)
        elif I == 'win': lamppost(m, 1.55)
        elif I == 'sek': cane(m, 1.75)
        elif I == 'ay': L(m, [(.16, 0), (.07, .1), (.06, 1.4), (.16, 1.5), (.16, 1.56)], 'steel', 10); B(m, 0, 1.72, 0, .22, .22, .22, 'cyan', sub=2); x, z = at(a, AR + 1.05); lamp(x, 1.9, z + .3, '#7fe8ff', 18, .2)
        else: jelly(m @ M(0, 1.6, 0), .62, ('capA', 'capC')[TORCH.index(a) % 2]); x, z = at(a, AR + 1.05); lamp(x, 1.7, z + .4, '#ff9ae0', 16, .2)
    a1, a2, a3, a4, a5, a6 = pl(1.02, 2.3), pl(1.36, 2.25), pl(2.36, 2.3), pl(.1, 2.3), pl(-2.95, 2.35), pl(2.78, 2.2)
    if I == 'kum': parasol(a1, 'red', 'white', .95); towel(a1 @ M(.65, 0, .45, 0, .4)); castle(a2, 'sand', .95); surf(a3 @ M(-.45, 0, 0, -.12, .2, .12), 'red', 'yellow'); surf(a3 @ M(.05, 0, .05, -.1, 0, -.02), 'teal', 'white', 2.05); surf(a3 @ M(.55, 0, 0, -.12, -.2, -.16), 'yellow', 'orange', 1.8); chest(a4, .95); drum(a5, .95); T(a6, [(0, 0, 0), (0, 1.1, 0)], .07, 'wood', 7); T(a6, [(-.4, 1.05, 0), (.4, 1.05, 0)], .05, 'wood', 7); parrot(a6 @ M(0, 1.1, 0))
    elif I == 'win': sled(a1); penguin(a2, .95); [P(a3 @ M(x, 0, 0, -.1, 0, r), [(-.09, 0), (.09, 0), (.1, 1.8), (0, 2.05), (-.1, 1.8)], .06, c, .02) for x, r, c in ((-.3, -.2, 'red'), (0, -.14, 'red'), (.4, .15, 'blue'), (.7, .2, 'blue'))]; gift(a3 @ M(.1, 0, .6), .5, 'purple', 'yellow'); chest(a4, .95); gift(a5, .7, 'red', 'yellow'); gift(a5 @ M(.7, 0, .3, 0, .5), .5, 'leaf2', 'white'); penguin(a6, .9)
    elif I == 'lav': iceshards(a1, 1.1, 'obsid'); castle(a2, 'basalt2', .95, 'orange'); L(a3 @ M(0, .75, .1, tau / 4 - .25), [(.72, 0), (.7, .1), (.2, .2), (0, .22)], 'red', 24); ring(a3 @ M(0, .75, .14, tau / 4 - .25), .7, .07, 'gold', 24, 6); P(a3 @ M(0, .78, .34, -.2, 0, 0, .32), star(), .2, 'gold'); [T(a3, [(q * .75, .02, -.1), (-q * .7, 1.7, -.15)], .06, 'steel', 6) for q in (-1, 1)]; chest(a4, .95); drum(a5, .95); rock(a6, .5, .7, .5, 'basalt2'); B(a6, 0, .62, .1, .3, .2, .3, 'lava')
    elif I == 'sek': cupcake(a1, 1.0); castle(a2, 'frost', .95, 'mint'); lolly(a3 @ M(-.3, 0, 0, s=.55), 3, 'mint'); lolly(a3 @ M(.5, 0, .1, s=.5), 2.8, 'yellow'); chest(a4, .95); cupcake(a5, .85, 'mint'); [swirl(a6 @ M(x, y, 0, -.3, r), .42, c, 'white', .24) for x, y, r, c in ((-.4, .42, .2, 'candyred'), (.42, .42, -.2, 'lilac'), (0, 1.0, 0, 'mint'))]
    elif I == 'ay': dish(a1, 1.05); flagpole(a3); chest(a4, .95); dome(a2, .7); alien(a6, 1.0); X(a5, 0, .35, 0, .8, .7, .7, 'panel2', .1); X(a5, 0, .4, .36, .5, .3, .04, 'cyan', .03); X(a5, .1, .9, 0, .5, .4, .5, 'panel', .08)
    else: clam(a1, 1.0); helmet(a2, 1.0); anchor(a3, 1.0); chest(a4, .95); L(a5, [(.2, 0), (.42, .4), (.4, .75), (.18, 1.0), (.17, 1.2), (.26, 1.3), (.16, 1.3), (0, 1.1)], 'coral2', 18); [ring(a5 @ M(0, y, 0), r, .035, 'tile1', 18, 5) for y, r in ((.45, .43), (.65, .425))]; octo(a6)
def parrot(m):
    B(m, 0, .32, 0, .2, .32, .2, 'red'); B(m, 0, .72, .03, .19, .19, .19, 'red'); [B(m, q * .2, .3, -.02, .07, .27, .15, 'blue', rz=q * .15) for q in (-1, 1)]; [B(m, q * .1, .74, .15, .08, .09, .05, 'white', sub=2) for q in (-1, 1)]; [B(m, q * .1, .75, .2, .035, .045, .025, 'black', sub=1) for q in (-1, 1)]; B(m, 0, .67, .22, .07, .1, .1, 'yellow', sub=2); B(m, 0, -.15, -.12, .1, .36, .06, 'yellow', .35); B(m, 0, .28, .16, .13, .2, .07, 'yellow', sub=2); [P(m @ M(0, .85, 0, -.3, 0, k * .3), [(-.04, 0), (.04, 0), (0, .22)], .03, 'yellow', 0) for k in (-1, 0, 1)]
def octo(m):
    B(m, 0, .72, 0, .42, .46, .4, 'coral2'); [B(m, q * .16, .72, .33, .11, .13, .08, 'white', sub=2) for q in (-1, 1)]; [B(m, q * .15, .72, .4, .05, .07, .03, 'black', sub=1) for q in (-1, 1)]; [T(m, [(math.sin(a) * .25, .4, math.cos(a) * .25), (math.sin(a) * .5, .12, math.cos(a) * .5), (math.sin(a) * .78, .1, math.cos(a) * .78), (math.sin(a) * .85, .28, math.cos(a) * .85)], .12, 'coral2', 7, taper=lambda u: 1 - .6 * u) for a in [i / 8 * tau for i in range(8)]]
ground(); fence(); shore(); sights()
if I == 'ay':   # the rock that carries the moon base
    L(M(), [(1.5, -8), (4.2, -6.6), (7.6, -4.6), (10.6, -2.6), (12.9, -1.75), (13.0, -1.5), (12.4, -1.35)], 'moon', 60, 'under', f=lambda a, y: 1 + .05 * math.sin(a * 7 + y) + .035 * math.sin(a * 17 + y * 3), cap=False)
# ---------------------------------------------------------------- light
top, low, pw, sc_, sp, EXP = {'kum': ('#8fc4ff', '#ffd9a8', .78, '#ffe0ac', 3.1, 1.0), 'win': ('#9fc0ff', '#dfe6ff', .72, '#ffe2bd', 2.5, .92), 'lav': ('#c07a8a', '#ff8a4a', .75, '#ffb880', 2.6, 1.25), 'sek': ('#c8c4ff', '#ffd0e6', .74, '#fff0d8', 2.5, .95), 'ay': ('#8f96ff', '#b08aff', .5, '#fff2e4', 2.9, .92), 'dip': ('#6fc8ff', '#3f7fd0', .7, '#d8f6ff', 2.5, .92)}[I]
sky(top, low, pw); SUN = (-13, 22, 8); sun(SUN, sc_, sp, .07); sun((9, 10, 16), top, .5, .6)
fl, st = join('floor'), join('static'); un = join('under') if I == 'ay' else None; print('tris', sum(len(p.vertices) - 2 for p in st.data.polygons), 'floor', len(fl.data.polygons))
if ONLY == 'view': kit.look((.6, 12, 19), (.6, .6, 1.2), 46, OUT + '/view-' + I, 1280, 720, EXP, 20); sys.exit()
FS = 14.0
if ONLY in ('', 'floor'): px = kit.camera(-FS, FS, -FS, FS, int(2048 * Q), int(26 * max(Q, .6)), [st] + ([un] if un else []), OUT + f'/f-{I}.exr'); json.dump({I + '_f': store(film(px, EXP), q=86)}, open(OUT + f'/f-{I}.json', 'w'))
if ONLY in ('', 'props'):
    if un: bpy.ops.object.select_all(action='DESELECT'); st.select_set(True); un.select_set(True); bpy.context.view_layer.objects.active = st; bpy.ops.object.join()
    kit.VIEW[:] = [Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) for a in (-.85, -.4, 0, .4, .85) for e in (.35, .65, 1.0)]
    cull(st, -8 if un else -1.05); st.name = st.data.name = 'props'; print('culled', sum(len(p.vertices) - 2 for p in st.data.polygons)); px = bake([st], int(2048 * Q), int(26 * max(Q, .6))); json.dump({I + '_p': store(film(tidy(px, .1), EXP), q=85)}, open(OUT + f'/p-{I}.json', 'w')); export([st], OUT + f'/{I}.glb')
