"""Zera's shapes as soft (signed distance) solids, in the game's space: metres, feet y = 0, x = the hero's left, z = front.
Used by build_zera.py, which turns them into clean Blender meshes."""
import numpy as np
from skimage.measure import marching_cubes

def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def rot(rx=0, ry=0, rz=0):
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def egg(c, r, *a):
    R, c, r = rot(*a), np.array(c), np.array(r)
    def f(p):
        q = (p - c) @ R; k = np.linalg.norm(q / r, axis=-1); g = np.linalg.norm(q / r / r, axis=-1)
        return np.where(g < 1e-9, -r.min(), k * (k - 1) / np.maximum(g, 1e-9))
    return f
def box(c, h, r, *a):
    R, c, h = rot(*a), np.array(c), np.array(h)
    def f(p):
        q = np.abs((p - c) @ R) - h + r
        return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    return f
def cone(a, b, ra, rb, flat=None):
    """round cone; flat = (direction, factor) makes it thinner along a direction"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = d @ d
    def f(p):
        q = p - a; t = np.clip(q @ d / L, 0, 1); v = q - t[..., None] * d
        if flat is not None:
            n = np.array(flat[0], float); n = n / np.linalg.norm(n); v = v + (v @ n)[..., None] * n * (1 / flat[1] - 1)
        return np.linalg.norm(v, axis=-1) - (ra + (rb - ra) * t)
    return f
def ring(c, R, r, squash=1, *a):
    M, c = rot(*a), np.array(c)
    def f(p):
        q = (p - c) @ M; return np.hypot(np.hypot(q[..., 0], q[..., 2]) - R, q[..., 1] / squash) - r
    return f
def join(k, *s):
    def f(p):
        d = s[0](p)
        for g in s[1:]: d = smin(d, g(p), k)
        return d
    return f
def cut(k, a, b): return lambda p: smax(a(p), -b(p), k)
def both(k, a, b): return lambda p: smax(a(p), b(p), k)
def mir(fn): return [fn(1), fn(-1)]
def tuft(base, mid, tip, r, k=.012, flat=None, n=5, power=.75):
    """a lock of hair: thick at the root, pointed, bent through mid"""
    P = [np.array(v, float) for v in (base, mid, tip)]; q = lambda t: P[0] * (1 - t) ** 2 + P[1] * 2 * t * (1 - t) + P[2] * t * t
    R = lambda t: r * (1 - t) ** power + .0015
    return join(k, *[cone(q(i / n), q((i + 1) / n), R(i / n), R((i + 1) / n), flat) for i in range(n)])
def mesh(f, lo, hi, q):
    """zero surface of f as (verts, faces), faces turned outwards"""
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / q).astype(int) + 1
    g = np.stack(np.meshgrid(*[lo[i] + q * np.arange(n[i]) for i in range(3)], indexing='ij'), -1)
    d = np.concatenate([f(s) for s in np.array_split(g, max(1, n[0] // 16))])
    v, t, _, _ = marching_cubes(d, 0, spacing=(q, q, q)); return v + lo, t

# ---------------------------------------------------------------- body (shared by every hero)
def body():
    torso = join(.05, egg((0, .505, .036), (.098, .1, .066)), egg((0, .43, .038), (.1, .075, .07)), egg((0, .37, .034), (.118, .062, .078)), cone((0, .55, .025), (0, .588, .018), .058, .05))
    arms = mir(lambda s: cone((s * .085, .546, .02), (s * .29, .547, .022), .0425, .037))
    legs = mir(lambda s: join(.03, cone((s * .066, .34, .033), (s * .09, .215, .03), .068, .064), cone((s * .09, .215, .03), (s * .105, .09, .024), .064, .056)))
    def foot(s):
        a = join(.035, egg((s * .112, .05, .012), (.066, .055, .07)), egg((s * .117, .046, .076), (.077, .05, .07)), egg((s * .118, .036, .1), (.066, .036, .05)))
        return both(.012, a, lambda p: .0 - p[..., 1])
    def hand(s):
        palm = egg((s * .312, .546, .022), (.036, .024, .038))
        fin = [cone((s * .33, .548, z), (s * (.33 + l), .546, z + e), .0165, .0145) for z, l, e in ((.047, .05, .004), (.021, .056, 0), (-.004, .048, -.004))]
        th = join(.01, cone((s * .3, .542, .042), (s * .322, .534, .066), .017, .0155), cone((s * .322, .534, .066), (s * .347, .53, .076), .0155, .014))
        return join(.012, palm, *fin[:1], *fin[1:2], *fin[2:], th)
    def fingers_apart(f):   # keep a groove between the fingers
        return f
    L = join(.03, torso, *arms, *legs); L = join(.025, L, *mir(foot)); return join(.014, L, *mir(hand))

# ---------------------------------------------------------------- Zera's head
def skull():
    f = join(.07, egg((0, .835, -.005), (.2, .2, .185)), egg((0, .735, .022), (.186, .122, .158)))
    f = join(.03, f, cone((0, .5925, .016), (0, .66, .012), .0465, .06))
    f = both(.004, f, lambda p: .5865 - p[..., 1])
    ears = mir(lambda s: cut(.012, egg((s * .203, .75, -.004), (.034, .05, .026), 0, s * .45, 0), egg((s * .214, .748, .02), (.02, .032, .014), 0, s * .45, 0)))
    f = join(.018, f, *ears)
    return join(.014, f, egg((0, .72, .186), (.0145, .0115, .012)))
def hair_cap():
    cap = egg((0, .865, -.028), (.219, .19, .198)); return cut(.025, cap, egg((0, .72, .16), (.19, .16, .19)))
def hair():
    T = []; t = lambda b, m, e, r, n=(0, 0, 1), w=.62: T.append(tuft(b, m, e, r, flat=(n, w), n=6, power=.85))
    # crown: big locks swept up and to the right
    t((.03, .985, .03), (.06, 1.11, .05), (-.07, 1.165, .0), .098); t((-.075, .975, .0), (-.115, 1.09, .01), (-.225, 1.095, -.03), .086); t((.105, .965, .0), (.165, 1.06, .01), (.155, 1.135, -.03), .08)
    t((0, .98, -.08), (.05, 1.09, -.13), (-.02, 1.12, -.2), .09, (0, .7, 1)); t((.09, .94, -.1), (.17, 1.02, -.15), (.18, 1.075, -.19), .075, (-.5, .5, 1)); t((-.1, .94, -.1), (-.18, 1.0, -.15), (-.22, 1.03, -.2), .075, (.5, .5, 1))
    for s in (1, -1):
        t((s * .15, .92, .01), (s * .25, .93, .015), (s * .3, 1.01 if s > 0 else .985, -.02), .074); t((s * .165, .855, -.03), (s * .265, .845, -.03), (s * .312, .905, -.065), .068); t((s * .16, .785, -.065), (s * .245, .755, -.085), (s * .285, .795, -.13), .058)
        t((s * .187, .85, .065), (s * .216, .79, .085), (s * .192, .715, .082), .036, (1, 0, 0), .7)   # in front of the ears
    # back, layered downwards like feathers
    for x, y, r in ((0, .9, .078), (-.1, .88, .068), (.1, .88, .068), (-.05, .8, .066), (.055, .8, .066), (-.115, .765, .05), (.115, .765, .05), (0, .735, .055)):
        z = -.028 - .165 * np.sqrt(max(0, 1 - (x / .22) ** 2 - ((y - .865) / .19) ** 2)); t((x * .9, y + .02, z + .02), (x * 1.15, y - .035, z - .075), (x * 1.45, y - .02, z - .115), r, (0, 1, -.5), .6)
    # fringe: swept to one side, with a point between the eyes
    F = (0, .2, 1)
    t((.09, .985, .11), (.06, .94, .2), (-.012, .832, .208), .066, F, .55); t((-.03, .985, .11), (-.095, .955, .2), (-.15, .852, .165), .062, (-.4, .2, 1), .6); t((.1, .975, .1), (.155, .93, .17), (.168, .84, .14), .056, (.7, .2, 1), .6); t((-.1, .95, .1), (-.175, .92, .13), (-.2, .82, .1), .05, (-1, .1, .6), .6)
    return join(.012, hair_cap(), *T)

# ---------------------------------------------------------------- what Zera wears (outfit "klasik")
def scarf():
    def wave(p):
        a = np.arctan2(p[..., 0], p[..., 2]); return p - np.stack([0 * a, .006 * np.sin(a * 3 + .5) - .012 * np.cos(a), 0 * a], -1)
    f = join(.008, ring((0, .583, .018), .075, .031, .82, -.05), ring((0, .558, .026), .088, .028, .84, .1)); return lambda p: f(wave(p))
def scarf_tail():
    # two ends that blow behind the back
    n = 7; A = []
    for (x, y, z, dx, L, w) in ((-.035, .565, -.052, -.3, .28, .062), (.03, .56, -.052, .12, .2, .05)):
        P = [np.array([x + dx * t * L * 1.6, y - .62 * L * t - .05 * np.sin(t * 3.0), z - .78 * L * t - .012 * np.sin(t * 6)]) for t in np.linspace(0, 1, n)]
        A += [cone(P[i], P[i + 1], w * (.55 + .75 * i / n), w * (.55 + .75 * (i + 1) / n), ((0, .78, -.62), .17)) for i in range(n - 1)]
    return join(.012, *A)
def goggle_strap():
    return both(.004, cut(.004, egg((0, .872, -.024), (.243, .212, .232)), egg((0, .872, -.024), (.222, .195, .212))), lambda p: np.abs((p - np.array([0, .935, 0])) @ np.array([0, .955, -.297])) - .022)
GOG = [(s * .088, 1.004, .17) for s in (1, -1)]
def goggle_frame():
    out = []
    for s in (1, -1):
        c = np.array([s * .088, 1.004, .168]); R = rot(-.62, s * .4, 0); ax = R @ np.array([0, 0, 1.]); 
        def f(p, c=c, R=R):
            q = (p - c) @ R; r = np.hypot(q[..., 0] / 1.12, q[..., 1]); rimm = np.hypot(r - .056, np.maximum(np.abs(q[..., 2] - .012) - .014, 0)) - .0135
            tube = np.maximum(r - .06, np.maximum(q[..., 2] - .008, -.05 - q[..., 2])); return smin(rimm, tube, .008)
        out.append(f)
    return join(.01, *out, cone((-.03, 1.012, .195), (.03, 1.012, .195), .013, .013))
def shoe(s):
    sole = both(.005, lambda p: np.abs(p[..., 1] - .012) - .0145, lambda p: join(.03, egg((s * .112, .012, .008), (.081, .4, .086)), egg((s * .118, .012, .085), (.0985, .4, .0955)))(p)); return sole
def shoe_cap(s): return both(.006, egg((s * .1175, .04, .083), (.0925, .068, .0925)), lambda p: np.maximum((.064 - p[..., 2]) + .25 * (p[..., 1] - .03), .012 - p[..., 1]))
def shoe_strap(s, z, y, w): 
    a = join(.035, egg((s * .112, .052, .012), (.0775, .0665, .081)), egg((s * .117, .046, .076), (.0885, .0625, .0815)))
    n = np.array([0, .55, 1.]); n = n / np.linalg.norm(n); return both(.005, a, lambda p: np.maximum(np.abs((p - np.array([0, y, z])) @ n) - w, .034 - p[..., 1]))
def shoe_cuff(s): return ring((s * .1055, .1, .022), .054, .018, 1.2, .05, 0, 0)
def cuff(s): return cone((s * .262, .547, .022), (s * .287, .547, .022), .049, .0475)
def belt(): return both(.004, egg((0, .424, .037), (.1135, .5, .086)), lambda p: np.abs(p[..., 1] - .424) - .0125)
def buckle(): return cut(.003, box((0, .424, .12), (.024, .0185, .008), .005), box((0, .424, .127), (.013, .0085, .01), .003))
def star(c, R, th, rx=0):
    M = rot(rx); c = np.array(c)
    def f(p):
        q = (p - c) @ M; a = np.arctan2(q[..., 0], q[..., 1]); k = np.pi / 5; a = np.abs((a + k) % (2 * k) - k); r = np.hypot(q[..., 0], q[..., 1]); x, y = r * np.cos(a), r * np.sin(a)
        A, B = np.array([R, 0]), np.array([R * .5 * np.cos(k), R * .5 * np.sin(k)]); e = B - A; nn = np.array([-e[1], e[0]]); nn = nn / np.linalg.norm(nn); nn = nn if nn @ A > 0 else -nn
        d = (x - A[0]) * nn[0] + (y - A[1]) * nn[1]; return smax(d, np.abs(q[..., 2]) - th * (1.2 - .7 * np.clip(r / R, 0, 1)), .006)
    return f
def vest(s):
    shell = cut(.003, join(.03, egg((0, .5, .035), (.118, .125, .09)), egg((0, .43, .036), (.125, .07, .096))), join(.03, egg((0, .5, .036), (.1, .12, .072)), egg((0, .43, .037), (.108, .075, .08))))
    return both(.006, shell, lambda p: np.maximum.reduce([(.034 + np.maximum(0, .5 - p[..., 1]) * .28 + np.maximum(0, p[..., 1] - .54) * .5) - np.where(p[..., 2] > .02, s * p[..., 0], np.maximum(.05, s * p[..., 0]) + s * p[..., 0] * 0), p[..., 1] - .568, .441 - p[..., 1], -s * p[..., 0], (np.abs(p[..., 0]) - .104) + 0 * p[..., 0]]))
