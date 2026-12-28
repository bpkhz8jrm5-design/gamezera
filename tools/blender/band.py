"""The instruments of the ROCK band: drum kit, stage keyboard, bass and electric guitar.
Usage: python tools/blender/band.py out.glb      (tools/blender/arena/things.py rock calls it)
Coordinates are the game's: metres of the hero model (1.17 tall), feet y = 0, x = the hero's left, z = front."""
import bpy, sys, math
from mathutils import Matrix, Vector
OUT = sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
TO = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); TAU = math.tau
MAT = {}; group = None
def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
def mat(col, rough=.4, metal=0):
    k = (col, rough, metal)
    if k not in MAT:
        m = bpy.data.materials.new(col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; MAT[k] = m
    return MAT[k]
CHROME, BRASS, BLACK = ('#e4e8f2', .16, 1), ('#f0bc45', .24, 1), ('#1b1c24', .45, 0)
def put(M, m, bev=0, smooth=True):
    o = bpy.context.object; o.matrix_world = TO @ M; o.data.materials.append(mat(*m)); o.parent = group
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3; b.limit_method = 'ANGLE'
    if smooth: bpy.ops.object.shade_smooth_by_angle(angle=.7)
    return o
T = lambda x, y, z: Matrix.Translation((x, y, z)); RX, RY, RZ = (lambda a: Matrix.Rotation(a, 4, 'X')), (lambda a: Matrix.Rotation(a, 4, 'Y')), (lambda a: Matrix.Rotation(a, 4, 'Z'))
def new(name): global group; group = bpy.data.objects.new(name, None); sc.collection.objects.link(group)
def box(M, x, y, z, m, bev=.004): bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.data.transform(Matrix.Diagonal((x, y, z, 1))); return put(M, m, bev)
def cyl(M, r, h, m, bev=0, n=40, r2=None): bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=h); bpy.context.object.data.transform(Matrix.Rotation(-math.pi / 2, 4, 'X')); return put(M, m, bev)   # axis = y
def ring(M, r, t, m, n=48): bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, major_segments=n, minor_segments=10); bpy.context.object.data.transform(Matrix.Rotation(-math.pi / 2, 4, 'X')); return put(M, m)
def ball(M, r, m): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=16, ring_count=10); return put(M, m)
def rod(a, b, r, m): a, b = Vector(a), Vector(b); d = b - a; return cyl(Matrix.Translation((a + b) / 2) @ Vector((0, 1, 0)).rotation_difference(d).to_matrix().to_4x4(), r, d.length, m, n=14)
def plate(M, pts, h, m, bev=.006):
    """flat shape in the xy plane, h thick along z"""
    n = len(pts); me = bpy.data.meshes.new('p'); me.from_pydata([(x, y, z) for z in (-h / 2, h / 2) for x, y in pts], [], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]); o = bpy.data.objects.new('p', me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); return put(M, m, bev)

def drum(M, r, h, col, lugs=8, head='#f6f2e8'):
    cyl(M, r, h, (col, .22, .15)); cyl(M @ T(0, h / 2 + .001, 0), r * .97, .006, (head, .5, 0))
    for s in (-1, 1): ring(M @ T(0, s * h / 2, 0), r * 1.01, .0065, CHROME)
    cyl(M, r * 1.004, h * .12, ('#ffd23f', .3, .3))
    for i in range(lugs): a = i / lugs * TAU; rod(M @ Vector((math.cos(a) * r * 1.05, -h * .42, math.sin(a) * r * 1.05)), M @ Vector((math.cos(a) * r * 1.05, h * .5, math.sin(a) * r * 1.05)), .0035, CHROME)
def stand(x, z, top, sp=.1):
    rod((x, .1, z), (x, top, z), .006, CHROME); cyl(T(x, .16, z), .011, .03, BLACK)
    for i in range(3): a = i * TAU / 3 + .5; e = (x + math.cos(a) * sp, .008, z + math.sin(a) * sp); rod((x, .14, z), e, .005, CHROME); ball(T(*e), .01, BLACK)
def cymbal(M, r):
    bpy.ops.mesh.primitive_cone_add(vertices=56, radius1=r, radius2=r * .22, depth=.018, end_fill_type='NOTHING'); bpy.context.object.data.transform(Matrix.Rotation(-math.pi / 2, 4, 'X')); o = put(M, BRASS); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .003
    ball(M @ T(0, .006, 0) @ Matrix.Diagonal((1, .6, 1, 1)), r * .24, BRASS); cyl(M @ T(0, .026, 0), .008, .02, BLACK)
    for k in (.45, .62, .8): ring(M @ T(0, .0095 - (k - .22) / .78 * .018 + .0035, 0), r * k, .0011, ('#c98f22', .3, 1))

# ---------------------------------------------------------------- drums (the drummer sits behind them)
RED = '#ff7a1a'
new('davul'); K = T(0, .185, .36) @ RX(math.pi / 2)
drum(K, .18, .17, RED, 10, '#22232c'); ring(K @ T(0, .087, 0), .176, .011, ('#ffb23a', .3, .2))
bolt = [(.022, .11), (-.06, -.012), (-.012, -.012), (-.03, -.11), (.062, .022), (.012, .022), (.052, .11)]; plate(T(0, .185, .452), [(x * 1.05, y * 1.05) for x, y in bolt], .008, ('#ffc531', .35, 0), .002)
for k in (-1, 1): rod((k * .13, .1, .4), (k * .2, .008, .45), .006, CHROME); ball(T(k * .2, .01, .45), .011, BLACK)
for k in (-1, 1): drum(T(k * .1, .415, .3) @ RX(.42) @ RZ(-k * .1), .083, .085, RED, 6); rod((k * .1, .36, .31), (0, .33, .34), .006, CHROME)
drum(T(-.265, .235, .2), .105, .2, RED, 8)
for i in range(3): a = i * TAU / 3 + .3; rod((-.265 + math.cos(a) * .112, .2, .2 + math.sin(a) * .112), (-.265 + math.cos(a) * .125, .008, .2 + math.sin(a) * .125), .005, CHROME)
drum(T(.215, .36, .19) @ RX(.12), .088, .065, '#d9dde8', 8); stand(.215, .19, .32, .08)
stand(.375, .2, .5); cymbal(T(.375, .478, .2), .098); cymbal(T(.375, .495, .2) @ RX(math.pi), .098)
stand(-.4, .25, .66, .11); cymbal(T(-.4, .665, .25) @ RX(.25) @ RZ(.18), .135); stand(.47, .3, .69, .1); cymbal(T(.47, .7, .3) @ RX(.25) @ RZ(-.2), .12)
cyl(T(0, .2, -.06), .1, .05, ('#2a2350', .6, 0), .015); rod((0, 0, -.06), (0, .2, -.06), .014, CHROME); cyl(T(0, .01, -.06), .08, .02, BLACK, .005)
# the stick: grip at 0, tip along +z
new('baget'); rod((0, 0, -.045), (0, 0, .15), .0062, ('#f1d3a0', .5, 0)); rod((0, 0, .15), (0, 0, .185), .0045, ('#f1d3a0', .5, 0)); ball(T(0, 0, .19), .0085, ('#f1d3a0', .5, 0))

# ---------------------------------------------------------------- keyboard on an X stand
new('klavye'); D = T(0, .4, .275) @ RX(.14)
box(D, .7, .05, .17, ('#d7263d', .25, .1), .012); box(D @ T(0, -.012, 0), .71, .02, .176, BLACK, .006); box(D @ T(0, .026, -.035), .62, .006, .085, ('#14151c', .5, 0), .002)
for i in range(22): box(D @ T(-.3 + i * .0286, .03, -.036), .0268, .011, .08, ('#fbf8ef', .3, 0), .002)
for i in range(21):
    if i % 7 not in (2, 6): box(D @ T(-.2857 + i * .0286, .038, -.022), .015, .012, .05, ('#17171f', .3, 0), .002)
box(D @ T(0, .0265, .045), .16, .005, .035, ('#4fe0ff', .2, 0), .001)
for i in range(6): cyl(D @ T(-.28 + i * .032, .031, .045), .009, .014, ('#ffd23f' if i % 2 else '#f4f4fa', .3, .2), .002, 18)
for i in range(6): box(D @ T(.12 + i * .034, .028, .045), .024, .007, .022, (['#ff5a8a', '#3fe0a0', '#ffd23f'][i % 3], .35, 0), .002)
box(D @ T(0, .002, .0865), .3, .022, .004, ('#ffd23f', .3, .2), .001)
for z in (.24, .315):
    for k in (-1, 1): rod((-k * .2, .37, z), (k * .24, .012, z), .0105, ('#3a3c4a', .3, .7))
for k in (-1, 1): rod((k * .24, .012, .21), (k * .24, .012, .345), .0115, ('#3a3c4a', .3, .7)); rod((k * .2, .37, .21), (k * .2, .37, .345), .0105, ('#3a3c4a', .3, .7)); [ball(T(k * .24, .012, z), .0145, BLACK) for z in (.205, .35)]
cyl(T(0, .19, .278) @ RX(math.pi / 2), .02, .1, CHROME, .003, 20)

# ---------------------------------------------------------------- guitars: body centre at 0, neck along +x, strings toward +z
def catmull(P, n=7):
    out = []; L = len(P)
    for i in range(L):
        a, b, c, d = (Vector(P[(i + k) % L]) for k in (-1, 0, 1, 2))
        for j in range(n): t = j / n; out.append(tuple(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out
def neck(L, w, frets, m='#5a2a10'):
    box(T(.06 + L / 2, 0, .012), L, w, .022, (m, .4, 0), .007); box(T(.06 + L / 2, 0, .0245), L, w * .9, .005, ('#2b130a', .5, 0), .001)
    for i in range(frets): box(T(.06 + L - .012 - L * (1 - .86 ** i) * .98, 0, .0275), .0028, w * .88, .002, CHROME, 0)
    for i in (2, 4, 6): cyl(T(.06 + L - L * (1 - .86 ** (i + .5)) * .98, 0, .0268) @ RX(math.pi / 2), .0035, .002, ('#fff6dc', .3, 0), 0, 12)
def strings(x0, x1, w, n):
    for i in range(n): y = (i / (n - 1) - .5) * w; rod((x0, y * 1.3, .037), (x1, y, .0305), .0011, ('#f4f4fa', .2, 1))
new('gitar')
B = catmull([(.105, .03), (.085, .075), (.03, .07), (-.02, .062), (-.085, .088), (-.14, .06), (-.15, 0), (-.14, -.06), (-.085, -.088), (-.02, -.064), (.02, -.072), (.055, -.08), (.075, -.055), (.062, -.028), (.105, -.022)])
plate(T(0, 0, 0), B, .046, ('#c44a08', .2, .05), .009); plate(T(0, 0, .0225), [(x * .9 - .002, y * .88) for x, y in B], .006, ('#ff9a2a', .16, .05), .003); plate(T(.02, -.045, .0275), catmull([(-.05, -.012), (.02, -.022), (.045, -.004), (.03, .018), (-.04, .014)], 4), .004, ('#fff4dc', .3, 0), .001)
neck(.27, .03, 11); box(T(.062, 0, .0265), .016, .052, .012, CHROME, .003); box(T(.0, 0, .0265), .016, .052, .012, CHROME, .003); box(T(-.055, 0, .0285), .011, .05, .012, BRASS, .003); box(T(-.09, 0, .0275), .013, .045, .009, BRASS, .003)
for x, y in ((-.1, -.045), (-.075, -.062), (-.12, -.02), (-.055, -.072)): cyl(T(x, y, .031) @ RX(math.pi / 2), .009, .012, BRASS, .002, 18)
plate(T(.365, 0, .01), catmull([(-.035, .015), (.03, .03), (.045, .012), (.036, 0), (.045, -.012), (.03, -.03), (-.035, -.015)], 4), .018, BLACK, .003)
for k in (-1, 1):
    for i in range(3): rod((.345 + i * .02, k * .02, .012), (.345 + i * .02, k * .042, .012), .003, CHROME); ball(T(.345 + i * .02, k * .044, .012), .0072, BRASS)
strings(-.09, .33, .02, 6)
new('bas')
B = catmull([(.12, .03), (.15, .078), (.11, .094), (.05, .062), (-.02, .06), (-.08, .085), (-.145, .062), (-.158, 0), (-.14, -.062), (-.075, -.088), (-.02, -.066), (.03, -.07), (.075, -.09), (.1, -.07), (.075, -.03), (.1, -.022)])
plate(T(0, 0, 0), B, .044, ('#18b7b0', .2, .05), .01); plate(T(.0, -.012, .0235), catmull([(.08, .03), (.02, .04), (-.05, .03), (-.1, -.02), (-.06, -.06), (.01, -.048), (.06, -.04), (.08, -.02)], 5), .005, ('#fffaf0', .3, 0), .002)
neck(.33, .032, 12, '#d9a05a'); box(T(.03, .009, .029), .022, .028, .012, BLACK, .003); box(T(.052, -.009, .029), .022, .028, .012, BLACK, .003); box(T(-.09, 0, .028), .034, .055, .01, CHROME, .003)
for i in range(3): cyl(T(-.055 + i * .03, -.055, .031) @ RX(math.pi / 2), .009, .012, CHROME, .002, 18)
plate(T(.435, 0, .01), catmull([(-.045, .015), (-.02, .035), (.045, .03), (.06, .005), (.045, -.016), (-.045, -.015)], 4), .018, ('#18b7b0', .25, .05), .003)
for i in range(4): rod((.41 + i * .021, .02, .012), (.41 + i * .021, .05, .012), .0035, CHROME); box(T(.41 + i * .021, .056, .012), .013, .016, .006, CHROME, .002)
strings(-.09, .39, .02, 4)
n = 0
dg = bpy.context.evaluated_depsgraph_get()
for o in sc.objects:
    if o.type == 'MESH': n += len(o.evaluated_get(dg).data.polygons)
bpy.ops.export_scene.gltf(filepath=OUT, export_apply=True, export_yup=True); print('faces', n)
