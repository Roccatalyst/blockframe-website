"""Build people:   python3 make.py people.json out.xz [Name ...]
people.json = {"Name": {spec, see body.py}, ...}. Put out.xz in <film>/data/ (this film only) or <kit>/data/ (every film), and give each new name an entry in who.json next to it."""
import json, os, sys, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]
from body import *; import packio
S = json.load(open(sys.argv[1])); only = sys.argv[3:]; out = {}; tup = lambda v: tuple(tup(q) for q in v) if isinstance(v, list) else v
for n, sp in S.items():
    if only and n not in only: continue
    t = time.time(); P = build_actor(n, {k: tup(v) for k, v in sp.items()}, 1.0); out[n] = [dict(limb=p['k'], kind=p['m'], col=tuple(float(c) for c in p['c'][:3]), piv=p['d'], tag=p['me'].name, **arr(p['me'])) for p in P]; print(n, len(P), 'parts', sum(len(q['F']) for q in out[n]), 'triangles', round(time.time() - t, 1), 's', flush=True)
packio.save(sys.argv[2], out); print('wrote', sys.argv[2], os.path.getsize(sys.argv[2]) // 1024, 'KB')
