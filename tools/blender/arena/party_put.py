"""copies what party_island.py, party_actors.py and party_hall.py made into a/ and writes the names into party.html.   python party_put.py out_dir"""
import sys, json, struct, hashlib, pathlib, re
OUT = pathlib.Path(sys.argv[1]); ROOT = pathlib.Path(__file__).resolve().parents[3]; page = ROOT / 'party.html'
def put(data, ext='bin'): p = ROOT / f'a/{hashlib.sha1(data).hexdigest()[:12]}.{ext}'; p.write_bytes(data); print(p.name, len(data) >> 10, 'KB'); return f'a/{p.name}'
b = (OUT / 'party.bin').read_bytes(); n = struct.unpack('<I', b[:4])[0]; h = json.loads(b[4:4 + n]); h['plants'] = {k: [[*q[:5], *(round(v / 255, 2) for v in q[5:])] for q in v] for k, v in json.loads((OUT / 'plants.txt').read_text()).items()}; j = json.dumps(h, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
A = {'party': put(struct.pack('<I', len(j)) + j + b[4 + n:]), 'actors': put((OUT / 'actors.bin').read_bytes()), 'hall': put((OUT / 'hall.bin').read_bytes()), **json.loads((OUT / 'land.json').read_text()), **json.loads((OUT / 'props.json').read_text()), 'hallT': json.loads((OUT / 'hall.json').read_text())['hall']}
s = page.read_text(); old = re.search(r"  const ART = \{.*?\};", s); 
for u in set(re.findall(r"a/[0-9a-f]{12}\.\w+", old[0])) - set(A.values()): (ROOT / u).unlink(missing_ok=True)
page.write_text(s.replace(old[0], '  const ART = {' + ', '.join(f"{k}: '{v}'" for k, v in A.items()) + '};'))
