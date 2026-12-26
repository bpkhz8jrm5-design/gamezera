"""ZERA! CROWN: crown, boxing glove, trampoline, tomato and floodlight.   python crown_actors.py out_dir"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau; GD, G2, WH = '#ffc62e', '#f0a018', '#ffffff'
S = lambda g, x, y, z, a, b, d, m, rx=0, ry=0, rz=0, sub=2: ball(M(x, y, z, rx, ry, rz, (a, b, d)), m, g, sub)
def ring(g, r, y, t, m, n=28, k=6): tube([(math.sin(i / n * tau) * r, y, math.cos(i / n * tau) * r) for i in range(n)], t, m, g, k, closed=True)
# the crown: a band and five points, open on top
g = 'crown'; n = 40; h = lambda i: .2 + .3 * abs(math.cos(i / n * math.pi * 5)) ** 1.7; bm = bmesh.new(); V = []
for i in range(n): a = i / n * tau; V.append([bm.verts.new((math.cos(a) * r, y, math.sin(a) * r)) for r, y in ((.4, 0), (.42, h(i) * .5), (.47, h(i)), (.42, h(i)), (.37, h(i) * .5), (.35, 0))])
for i in range(n):
    p, q = V[i], V[(i + 1) % n]
    for k in range(6): bm.faces.new([p[k], p[(k + 1) % 6], q[(k + 1) % 6], q[k]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, M(), GD, g, sharp=.7); ring(g, .405, .03, .05, G2); ring(g, .42, .15, .032, '#ffe07a')
for i in range(5):
    a = i / 5 * tau; S(g, math.cos(a) * .47, .54, math.sin(a) * .47, .075, .075, .075, '#fff0b0'); b = a + tau / 10; S(g, math.cos(b) * .425, .1, math.sin(b) * .425, .075, .085, .075, ('#2fd8ff', '#ff3b5c')[i % 2], sub=2)
    S(g, math.cos(a) * .43, .27, math.sin(a) * .43, .045, .06, .045, '#7a3fff', sub=1)
S(g, 0, .06, 0, .36, .16, .36, '#c22a4a', sub=3)
# a boxing glove, white so the game can paint it
g = 'glove'; S(g, 0, .09, .06, .21, .2, .24, WH, sub=3); S(g, 0, .02, .14, .19, .14, .18, '#e8e8e8', sub=3); S(g, .15, .1, -.03, .08, .09, .15, '#dcdcdc', ry=.3); lathe(M(0, .07, -.31, tau / 4), [(.15, 0), (.165, .03), (.15, .12), (.14, .16)], '#fff2dc', 18, g); lathe(M(0, .07, -.24, tau / 4), [(.16, -.02), (.172, 0), (.172, .03), (.16, .05)], '#8a8a8a', 18, g, cap=False)
# the trampoline: rim with springs and legs, and the cloth that gives way
g = 'trim'; ring(g, 1.15, .28, .115, GD, 32, 8); ring(g, 1.15, .28, .075, '#d8352a', 32, 6)
for i in range(8): a = i / 8 * tau; tube([(math.cos(a) * 1.12, .24, math.sin(a) * 1.12), (math.cos(a) * 1.18, 0, math.sin(a) * 1.18)], .06, '#7a7488', g, 7); S(g, math.cos(a) * 1.15, .39, math.sin(a) * 1.15, .07, .04, .07, '#fff0d0', sub=1)
g = 'tmat'
for i in range(16): a, b = i / 16 * tau, (i + 1) / 16 * tau; plate(M(rx=-tau / 4), [(0, 0), (math.cos(a) * 1.1, math.sin(a) * 1.1), (math.cos(b) * 1.1, math.sin(b) * 1.1)], .04, '#d8352a' if i % 2 else '#fff0d0', g, 0)
plate(M(0, .03, 0, -tau / 4), star(.52, .23), .03, GD, g, .01); ring(g, 1.0, .02, .03, '#2f9a9c', 32, 5)
g = 'tomato'; bm = None; lathe(M(), [(0, -.8), (.45, -.8), (.85, -.5), (1, 0), (.88, .5), (.5, .8), (.12, .74), (0, .66)], '#ec3a24', 20, g, f=lambda a, y: 1 + .05 * math.sin(a * 5), sharp=2); [plate(M(math.cos(a) * .28, .8, math.sin(a) * .28, -tau / 4 - .15, -a - tau / 4), [(-.12, -.2), (.12, -.2), (0, .42)], .05, '#4fa838', g, 0) for a in [i / 5 * tau for i in range(5)]]; tube([(0, .7, 0), (.05, 1.02, 0)], .07, '#3f8a30', g, 6)
g = 'flood'; box(M(-.06, 0, 0), (.3, 1.2, 1.5), '#4a4656', .06, g, 2)
for y in (-.3, .3):
    for z in (-.37, .37): lathe(M(.08, y, z, 0, 0, -tau / 4), [(.2, 0), (.27, .16), (.25, .18), (.2, .12)], GD, 16, g); lathe(M(.2, y, z, 0, 0, -tau / 4), [(.24, 0), (0, .05)], '#ffffff', 16, g, cap=False)
O = [join(k) for k in list(PARTS)]
for o in O: kit.shade(o, 40, .7); print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
export(O, OUT + '/actors.glb', colors=True)
