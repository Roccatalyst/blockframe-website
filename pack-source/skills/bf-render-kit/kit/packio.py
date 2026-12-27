"""Small, safe mesh files (no pickle): {name: [part, ...]} <-> one .xz file. Positions and normals are 16 bit."""
import json, lzma, numpy as np
def _enc(a, delta):   # difference along the first axis, then split high and low bytes: packs much smaller
    a = np.ascontiguousarray(a); d = a.copy()
    if delta: d[1:] = a[1:] - a[:-1]
    return np.frombuffer(d.tobytes(), 'u1').reshape(-1, a.itemsize).T.tobytes()
def _dec(b, dt, shape, delta):
    n = np.dtype(dt).itemsize; a = np.frombuffer(np.frombuffer(b, 'u1').reshape(n, -1).T.tobytes(), dt).reshape(shape).copy(); return np.cumsum(a, 0, dtype=dt) if delta else a
def save(path, D):
    M, B, off = {}, [], 0
    for n, parts in D.items():
        M[n] = []
        for p in parts:
            V = np.asarray(p['V'], 'f8'); lo, hi = V.min(0), V.max(0); sp = np.maximum(hi - lo, 1e-9); c = np.asarray(p['cv'], 'f8'); g = float(np.abs(c).max()) or 1.; m = {q: v for q, v in p.items() if not isinstance(v, np.ndarray)}; m.update(lo=lo.tolist(), sp=sp.tolist(), cg=g, a={})
            F = np.asarray(p['F']); A = dict(V=np.round((V - lo) / sp * 65535).astype('<u2'), N=np.round(np.clip(p['N'], -1, 1) * 32767).astype('<i2'), F=F.astype('<u2' if len(V) < 65536 else '<u4'), C=np.round(c / g * 32767).astype('<i2'))
            if p.get('uv') is not None: A['U'] = np.asarray(p['uv'], '<f4')
            for k, a in A.items(): b = _enc(a, k != 'U'); m['a'][k] = [off, len(b), a.dtype.str, list(a.shape)]; B.append(b); off += len(b)
            M[n].append(m)
    h = json.dumps(M).encode(); open(path, 'wb').write(lzma.compress(len(h).to_bytes(8, 'little') + h + b''.join(B), preset=9 | lzma.PRESET_EXTREME))
def load(path):
    R = lzma.decompress(open(path, 'rb').read()); k = int.from_bytes(R[:8], 'little'); M = json.loads(R[8:8 + k]); R = memoryview(R)[8 + k:]; D = {}; tup = lambda v: tuple(tup(q) for q in v) if isinstance(v, list) else v
    for n, parts in M.items():
        D[n] = []
        for m in parts:
            A = {q: _dec(R[o:o + l], dt, sh, q != 'U') for q, (o, l, dt, sh) in m['a'].items()}; p = {q: ({a: tup(b) for a, b in v.items()} if isinstance(v, dict) else tup(v)) for q, v in m.items() if q not in ('lo', 'sp', 'cg', 'a')}; N = A['N'].astype('f4') / 32767
            p.update(V=(A['V'].astype('f8') / 65535 * m['sp'] + m['lo']).astype('f4'), N=N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12), F=A['F'].astype('i4'), cv=A['C'].astype('f4') / 32767 * m['cg'], uv=A.get('U')); D[n].append(p)
    return D
