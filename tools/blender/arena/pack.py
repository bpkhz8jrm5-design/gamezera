"""Compresses the exported models into a/ and writes the names into the game:  python pack.py out_dir game CONST
(needs gltfpack on the PATH or in GLTFPACK; SI=0.6 thins out the triangles of props.glb, or of the models named in SIG=a,b)"""
import sys, os, json, subprocess, re, hashlib, pathlib
out, game, name = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]; root = pathlib.Path(__file__).resolve().parents[3]; A = {}
for j in sorted(out.glob('*.json')): A.update(json.loads(j.read_text()))
for g in sorted(x for x in out.glob('*.glb') if '.pk.' not in x.name and not x.stem.endswith('_full')):
    q = str(out / f'{g.stem}.pk.glb')
    subprocess.run([os.environ.get('GLTFPACK', 'gltfpack'), '-i', str(g), '-o', q, '-cc', '-kn', '-vp', '16', '-vt', '15', '-vc', '10', '-vn', '10', '-kv', '-vtf', *(['-si', os.environ['SI']] if g.stem in os.environ.get('SIG', 'props').split(',') and os.environ.get('SI') else [])], check=True, stdout=subprocess.DEVNULL)
    d = pathlib.Path(q).read_bytes(); n = f'a/{hashlib.sha1(d).hexdigest()[:12]}.glb'; (root / n).write_bytes(d); os.remove(q); A['g_' + g.stem] = n; print(n, len(d) >> 10, 'KB', g.stem)
p = root / f'{game}.html'; s = p.read_text(encoding='utf-8'); line = f'const {name} = ' + json.dumps(A, separators=(',', ':')) + ';   // generated, see tools/blender/arena'
old = re.search(rf'^const {name} = (.*?);   // generated.*$', s, re.M)
if old:
    for f in re.findall(r'a/[0-9a-f]{12}\.\w+', old[0]):
        if f not in line: (root / f).unlink(missing_ok=True); print('old', f, 'removed')
    s = s[:old.start()] + line + s[old.end():]
else: raise SystemExit(f'put a line "const {name} = {{}};   // generated" in {game}.html first')
p.write_text(s, encoding='utf-8')
