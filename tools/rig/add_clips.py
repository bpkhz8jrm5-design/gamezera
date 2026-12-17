"""Copy Blaze's animation clips into a rigged character GLB (output of tripo_to_blaze.py).

    python3 tools/rig/add_clips.py karakter_raw.glb blaze.glb cikti.glb

Only bone rotations and the hip translation are copied, so the character keeps its own
bone lengths. The result is an uncompressed GLB that every game can read: three.js in
lib/zcore.js and the small GLBM loader inside the canvas games (no meshopt there).
"""
import sys, os, json, struct
sys.path.insert(0, os.path.dirname(__file__))
from glb import GLB
import numpy as np

C = GLB(sys.argv[1]); B = GLB(sys.argv[2]); OUT = sys.argv[3]
cj, bj = C.j, B.j
cid = {n.get('name'): i for i, n in enumerate(cj['nodes'])}
binb = bytearray(C.bin)
def addacc(arr, typ, minmax=False):
    while len(binb) % 4: binb.append(0)
    b = np.ascontiguousarray(arr, np.float32).tobytes()
    cj['bufferViews'].append({'buffer': 0, 'byteOffset': len(binb), 'byteLength': len(b)}); binb.extend(b)
    a = {'bufferView': len(cj['bufferViews']) - 1, 'componentType': 5126, 'count': len(arr), 'type': typ}
    if minmax: a['min'] = [float(arr.min())]; a['max'] = [float(arr.max())]
    cj['accessors'].append(a); return len(cj['accessors']) - 1
anims = []
for an in bj['animations']:
    ch, sm, tin = [], [], {}
    for c in an['channels']:
        name = bj['nodes'][c['target']['node']].get('name'); path = c['target']['path']
        if name not in cid or not (path == 'rotation' or (path == 'translation' and name.endswith(':Hips'))): continue
        s = an['samplers'][c['sampler']]
        if s['input'] not in tin: tin[s['input']] = addacc(B.acc(s['input']).ravel(), 'SCALAR', True)
        sm.append({'input': tin[s['input']], 'output': addacc(B.acc(s['output']), 'VEC4' if path == 'rotation' else 'VEC3'), 'interpolation': s.get('interpolation', 'LINEAR')})
        ch.append({'sampler': len(sm) - 1, 'target': {'node': cid[name], 'path': path}})
    anims.append({'name': an['name'], 'channels': ch, 'samplers': sm})
cj['animations'] = anims
while len(binb) % 4: binb.append(0)
cj['buffers'] = [{'byteLength': len(binb)}]
js = json.dumps(cj, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binb)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(binb), 0x004E4942) + bytes(binb)
open(OUT, 'wb').write(out); print('wrote', OUT, len(out), 'clips', len(anims))
