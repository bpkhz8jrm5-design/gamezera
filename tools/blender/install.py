"""Puts a finished model into the game:  python tools/blender/install.py out_dir old_id
Stores zera.glb as as/<id>.txt, points every page and script at it and writes the clothes into lib/zwear.js."""
import sys, base64, hashlib, re, pathlib
out, old = pathlib.Path(sys.argv[1]), sys.argv[2]; root = pathlib.Path(__file__).resolve().parents[2]; g = (out / 'zera.glb').read_bytes(); nid = hashlib.sha1(g).hexdigest()[:12]
(root / f'as/{nid}.txt').write_text(base64.b64encode(g).decode())
for f in [*root.glob('*.html'), *root.glob('lib/*.js')]:
    s = f.read_text(encoding='utf-8')
    if old in s and nid != old: f.write_text(s.replace(old, nid), encoding='utf-8'); print(f.name)
if nid != old: (root / f'as/{old}.txt').unlink(missing_ok=True)
p = root / 'lib/zwear.js'; s = p.read_text(encoding='utf-8'); line = 'const HERO = ' + (out / 'wear.json').read_text() + ';   // generated, see tools/blender'
s = re.sub(r'^const HERO = .*$', lambda _: line, s, flags=re.M) if '\nconst HERO = ' in s else s.replace("/* Zera's own clothes, modelled in Blender", line + "\n/* Zera's own clothes, modelled in Blender", 1); p.write_text(s, encoding='utf-8'); print(nid, len(g) >> 10, 'KB, zwear.js', len(s) >> 10, 'KB')
