"""Drops what no camera of the game can ever see from props.glb: faces behind walls, under roofs, inside piles.
    python slim.py out_dir game        (after the props are baked, before pack.py; writes props.glb again, keeps props_full.glb)
Every corner of every face is tried from many places the game's camera can be; a face stays when one of them sees it, and so do its neighbours."""
import sys, os, math, random, shutil, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT, GAME = sys.argv[1:3]; R = random.Random(4); F, B = OUT + '/props.glb', OUT + '/props_full.glb'
# game: half size of the ground the camera looks at (x, z), its middle (z), distances, heights in radians, turn to the side
CAM = {'blast': (6.5, 6.5, .3, (17, 41), (.95, 1.1), .72), 'crown': (10, 6.5, -.7, (10, 27), (.28, .95), .02), 'gift': (9, 7, .4, (10, 27), (.25, .97), .02), 'laser': (7, 5, .5, (10, 35), (.34, 1.06), .62)}[GAME]
if not os.path.exists(B): shutil.copy(F, B)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=B); obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
def cams(n=44):
    X, Z, m, D, E, T = CAM; L = []
    for i in range(n):
        x, z = R.uniform(-X, X), R.uniform(-Z, Z) + m; d = D[0] + (D[1] - D[0]) * R.random(); e = E[0] + (E[1] - E[0]) * (R.random() ** .5); a = R.uniform(0, T) if i % 3 == 0 else 0
        if i < 8: x, z, d, e, a = x * .1, m, D[1] * (.7 + .04 * i), E[1] - .05, 0
        L.append(Vector((x + math.sin(a) * math.cos(e) * d, -(z + math.cos(a) * math.cos(e) * d), math.sin(e) * d)))
    return L
C = cams()
for o in obs:
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bm.faces.ensure_lookup_table(); bm.normal_update(); tree = BVHTree.FromBMesh(bm); cast = tree.ray_cast; seen = set(); n0 = len(bm.faces); order = C[:]
    for f in bm.faces:
        n = f.normal; c = f.calc_center_median(); P = [c] + [v.co.lerp(c, .12) for v in f.verts]; hit = False
        for k, e in enumerate(order):
            if n.dot(e - c) <= 0: continue
            for p in P:
                d = e - p; l = d.length; d /= l
                if cast(p + d * .012, d, l)[0] is None: hit = True; break
            if hit: order.insert(0, order.pop(k)); break       # the next face is most likely seen from the same place
        if hit: seen.add(f.index)
    key = lambda v: (round(v.co.x, 3), round(v.co.y, 3), round(v.co.z, 3)); near = {key(v) for f in bm.faces if f.index in seen for v in f.verts}
    drop = [f for f in bm.faces if f.index not in seen and sum(key(v) in near for v in f.verts) < 2]; bmesh.ops.delete(bm, geom=drop, context='FACES')
    bm.transform(o.matrix_world.inverted()); bm.to_mesh(o.data); print(o.name, n0, 'faces, seen', len(seen), 'kept', len(bm.faces)); bm.free()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=F, export_format='GLB', use_selection=True, export_materials='PLACEHOLDER', export_yup=True, export_apply=True, export_normals=False, export_vertex_color='NONE', export_animations=False, export_skins=False, export_morph=False)
