"""Rooms, the living floor and the sock world."""
from eng import *; import art, random
PR = {}; [PR.update(packio.load(f)) for f in sorted(glob.glob(os.path.join(HERE, 'data', 'props*.xz')) + glob.glob(os.path.join(FILM, 'data', 'props*.xz')))]; PM = {}
TX = {k: texu(v) for k, v in dict(window=art.window(), rug=art.rug(), wallp=art.wallp(), wallw=art.wallw(), blanket=art.blanket(), p0=art.poster(0), p1=art.poster(1), p2=art.poster(2), home=art.homework(), family=art.family(), game=art.game(0), eye=art.eye(), eyes=art.eye(.42, .5), pile=art.pile()).items()}
_dad = art.cv(256, 128); art.text(_dad[1], 'MAX', 128, 66, 108, (200, 40, 44)); TX['dad'] = texu(art.out(_dad[0]))
def prop(n):
    if n not in PM:
        a = np.zeros(len(PR[n]), IT); a['M'] = np.eye(4)[:3].ravel()
        for i, p in enumerate(PR[n]):
            a['mesh'][i] = mesh(p['V'], p['F'], p['N'], p['cv'], p['uv']); a['kind'][i] = KIND[p['kind']]; a['tex'][i] = -1; a['col'][i] = lin(p['col']); a['ts'][i] = 1; a['seed'][i] = i * .7 + len(n); a['par'][i] = p['extra'].get('par', 0); a['flags'][i] = p['extra'].get('flags', 0)
            if p['extra'].get('tag') == 'blanket': a['tex'][i] = TX['blanket']; a['flags'][i] |= PLANAR; a['par'][i] = (0, 0, .62, .62)
        PM[n] = a
    return PM[n]
def put(sc, n, M=np.eye(4), ts=None, col=None, **k):
    a = xform(prop(n), M)
    if ts: a['ts'] = ts
    if col is not None: a['col'] = lin(col)
    for q, v in k.items(): a[q] = v
    sc.bulk(a); return a
def grid(nx, ny, fn):   # sheet from a function (u, v in 0..1) -> xyz, seen from +z
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny)); V = np.array([fn(a, b) for a, b in zip(u.ravel(), v.ravel())], 'f4'); i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); F = np.concatenate([np.stack([i, i + nx + 1, i + 1], 1), np.stack([i, i + nx, i + nx + 1], 1)]); return V, F, vnorm(V, F), np.stack([u.ravel(), v.ravel()], 1)
def sheet(nx, ny, fn): V, F, N, uv = grid(nx, ny, fn); return mesh(V, F, N, None, uv)
QUAD = sheet(2, 2, lambda u, v: (u - .5, .5 - v, 0)); PAPER = sheet(9, 12, lambda u, v: (u - .5, .5 - v, .05 * math.sin(u * 3.1) + .04 * math.sin(v * 4 + u * 2))); CURT = sheet(70, 12, lambda u, v: (u - .5, .5 - v, .055 * math.sin(u * 44) * (.55 + .45 * v) + .02 * math.sin(u * 13 + v * 3)))
def pic(sc, tex, M, w, h, kind='paper', emi=0., flags=0, m=None): return sc.add(QUAD if m is None else m, M @ S(w, h, 1), kind, (255, 255, 255), tex=TX[tex] if isinstance(tex, str) else tex, flags=UVTEX | flags, ts=(w, h, 1), par=(emi, 0, 0, 0))
def wallmesh(w, h, t, holes=()):   # flat wall w x h (origin at centre bottom) with square holes (x, y, w, h)
    xs = sorted({-w / 2, w / 2, *[q for x, y, a, b in holes for q in (x - a / 2, x + a / 2)]}); ys = sorted({0, h, *[q for x, y, a, b in holes for q in (y, y + b)]}); V, F = [], []
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(abs(cx - x) < a / 2 and y < cy < y + b for x, y, a, b in holes): continue
            n = len(V); V += [(xs[a], ys[b], c * t / 2) for c in (-1, 1) for b in (j, j + 1) for a in (i, i + 1)]; F += [(n + q[0], n + q[1], n + q[2]) for q in ((0, 2, 3), (0, 3, 1), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3), (0, 4, 6), (0, 6, 2), (1, 3, 7), (1, 7, 5))]
    return mesh(*flat(np.array(V, float), np.array(F)))
# ------------------------------------------------ boards
RW = .56; hsh = lambda *a: (math.sin(sum(v * k for v, k in zip(a, (12.9898, 78.233, 37.719))) + 4.1) * 43758.5453) % 1
WOOD = lin((152, 96, 56))
def boards(sc, x0=-7.7, x1=7.7, z0=-7.3, z1=10, mouth=None, H=None, wood=None, segl=2.7, hole=None):
    """every board is its own piece, so the floor can ripple, bulge and open; mouth = dict or list, open < 0 is a trapdoor"""
    wood = WOOD if wood is None else wood; out = []; Q = [mouth] if isinstance(mouth, dict) else (mouth or []); O = [hole] if hole and not isinstance(hole[0], (tuple, list)) else (hole or [])
    def hf(x, z):
        h = H(x, z) if H else 0.
        for q in Q: r = math.hypot((x - q['x']) / q['a'], (z - q['z']) / q['b']); op = max(0, q['open']); sw = q.get('swell', 0); h += q.get('lip', .35) * math.exp(-((r - 1.08) / .34) ** 2) * min(1, op * 3 + sw) + sw * .5 * math.exp(-(r * .8) ** 2) * (1 - min(1, op * 3))
        return h
    for k in range(int(math.floor(z0 / RW)), int(math.ceil(z1 / RW))):
        z = (k + .5) * RW; iv = [(x0, x1)]; cuts = []
        for q in Q:
            if abs(z - q['z']) < q['b'] * .985: L = max(.35, q['a'] * math.sqrt(1 - ((z - q['z']) / q['b']) ** 2)); cuts.append((q['x'] - L, q['x'] + L)); teeth(sc, q, z, L, k, hf, wood)
        for o in O:
            if abs(z - o[1]) < o[3]: L = o[2] * math.sqrt(1 - ((z - o[1]) / o[3]) ** 2) * (.8 + .4 * hsh(k, 5)); cuts.append((o[0] - L, o[0] + L))
        for p, q in cuts: iv = [s for (c, d) in iv for s in ((c, min(d, p)), (max(c, q), d)) if s[1] - s[0] > .05]
        for a, b in iv:
            j = [a]; c = math.floor(a / segl) * segl + hsh(k, 1) * segl
            while c < b: (j.append(c) if c > a + .3 and c < b - .3 else None); c += segl
            j.append(b)
            for p, q_ in zip(j[:-1], j[1:]): out.append((p, q_, z, k))
    a = np.zeros(len(out), IT); flatf = not (H or Q)
    for i, (p, q_, z, k) in enumerate(out):
        L = q_ - p - .018; Lr = max(.2, round(L * 2.5) / 2.5); m = (p + q_) / 2; ya, yb = (0, 0) if flatf else (hf(p, z), hf(q_, z)); dz = 0 if flatf else (hf(m, z + .26) - hf(m, z - .26)) / .52; M = T(m, (ya + yb) / 2 - .085, z) @ Rz(math.atan2(yb - ya, L)) @ Rx(-math.atan(dz)) @ S(L / Lr, 1, 1); a['mesh'][i] = box(Lr, .17, RW - .022, .022); a['M'][i] = M[:3].ravel(); s = hsh(k, round(p, 1) * 3.1) if flatf or not Q else hsh(k, math.floor(m / segl) * 1.7); a['col'][i] = wood * (.78 + .44 * s) * (1, .97 + .06 * hsh(k, 7), .94 + .1 * hsh(k, 3)); a['seed'][i] = s * 37 + k * 1.3
    a['kind'] = KIND['wood']; a['tex'] = -1; a['ts'] = 1; sc.bulk(a); return hf
def teeth(sc, q, z, L, k, hf, wood):
    f = (z - q['z']) / q['b']; op = q['open']; ch = q.get('chew', 0); tw = q.get('white', 0)
    for s in (-1, 1):
        t = prop(f'tooth{(k * 7 + (s > 0) * 3) % 4}'); ln = L * (.985 if op < .03 else 1.0 + .10 * hsh(k, s) * min(1, op * 4)); an = op * (1.35 if op < 0 else 1.12 + .22 * f * f + .20 * (hsh(k, s, 2) - .5)) + ch * .16 * math.sin(k * 1.7 + s); hx = q['x'] + s * L; M = T(hx, hf(hx, z) - .085 + .02 * max(0, op), z) @ (Ry(math.pi) if s > 0 else np.eye(4)) @ Rz(an) @ S(ln, 1, (RW - .022) / .5); a = xform(t, M); a['ts'] = (ln, 1, 1.07); c = wood * (1.0 + .55 * min(1, abs(op) * 2) + .25 * (hsh(k, s) - .5)); a['col'] = c * (1 - tw) + lin((214, 160, 100)) * (.85 + .3 * hsh(k, s)) * tw; a['seed'] = k * 1.7 + s; sc.bulk(a)
def eye(sc, c, s, target, lid=.15, ang=0., small=False, side=1, ring=None, up=(0, 1, 0), lidcol=(126, 78, 46)):
    c = np.asarray(c, float); f = nz(np.asarray(target, float) - c); u = nz(np.asarray(up, float) - f * np.dot(up, f)); E = frame(c, u, f) @ S(s); a = xform(prop('eyeball'), E); a['tex'] = TX['eyes' if small else 'eye']; a['flags'] = FACE; a['par'][:, 0] = .38; sc.bulk(a)
    for sg, l0 in ((1, lid), (-1, lid * .55)):   # upper and lower wooden lids
        M = E @ Rz(side * ang) @ (np.eye(4) if sg > 0 else Rz(math.pi)) @ Rx(1.05 - 1.85 * l0); a = xform(prop('lid'), M); a['col'] = lin(lidcol); a['ts'] = 1.4 * s; sc.bulk(a)
    if ring is not None: a = xform(prop('ring'), frame(c + np.asarray(ring[1]) * s, ring[2], ring[0]) @ S(s)); a['ts'] = 2 * s; sc.bulk(a)
# ------------------------------------------------ the rug, which is the floor's tongue
RK, RC = 64, 13
_u = np.linspace(-1, 1, RC); _i = (np.arange(RK - 1)[:, None] * RC + np.arange(RC - 1)).ravel(); _n = RK * RC
_F = np.concatenate([np.stack([_i, _i + RC, _i + 1], 1), np.stack([_i + 1, _i + RC, _i + RC + 1], 1)]); _F = np.concatenate([_F, _F[:, ::-1] + _n]); _e = [(k * RC + c, (k + 1) * RC + c) for k in range(RK - 1) for c in (0, RC - 1)]; _F = np.concatenate([_F, np.array([t for (p, q), c in zip(_e, [0, 1] * (RK - 1)) for t in (((p, p + _n, q), (q, p + _n, q + _n)) if c == 0 else ((p, q, p + _n), (q, q + _n, p + _n)))]), np.array([t for r in (0, RK - 1) for c in range(RC - 1) for t in ((r * RC + c, r * RC + c + 1, r * RC + c + _n), (r * RC + c + 1, r * RC + c + 1 + _n, r * RC + c + _n))])])
_uv = np.tile(np.stack([np.tile((_u + 1) / 2, RK), np.repeat(np.linspace(0, 1, RK), RC)], 1), (2, 1)); RUG = mesh(np.zeros((2 * _n, 3)), _F, np.zeros((2 * _n, 3)) + (0, 1, 0), None, _uv)
class Ribbon:
    """strip along a path; P(k) points, W(k) half widths, side vector(s)"""
    def __init__(s, pts, wid, side=(1, 0, 0), cup=0., thick=.10, warp=1.):
        p = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = d[-1] * (1 - (1 - np.linspace(0, 1, RK)) ** warp); s.len = d[-1]; s.P = np.stack([np.interp(t, d, p[:, i]) for i in range(3)], 1)
        for _ in range(2): s.P[1:-1] = (s.P[:-2] + s.P[1:-1] * 2 + s.P[2:]) / 4
        w = np.interp(t, d, wid) if np.ndim(wid) else np.full(RK, wid); tip = np.clip((d[-1] - t) / 1.0, 0, 1); s.W = w * np.sqrt(np.clip(1 - (1 - tip) ** 2.4, .10, 1)); tg = np.gradient(s.P, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9; sd = np.asarray(side, float); sd = np.tile(sd, (RK, 1)) if sd.ndim == 1 else np.stack([np.interp(t, d, sd[:, i]) for i in range(3)], 1); sd = sd - tg * (sd * tg).sum(1, keepdims=True); sd /= np.linalg.norm(sd, axis=1, keepdims=True); s.N = np.cross(tg, sd); s.N *= 1; s.T, s.S = tg, sd; c = np.asarray(cup) if np.ndim(cup) else np.full(RK, cup)
        base = s.P[:, None] + sd[:, None] * (s.W[:, None] * _u)[..., None] + s.N[:, None] * ((c[:, None] * _u ** 2 * s.W[:, None]))[..., None]; top = base + s.N[:, None] * thick / 2; bot = base - s.N[:, None] * thick / 2; s.V = np.concatenate([top.reshape(-1, 3), bot.reshape(-1, 3)])
    def draw(s, sc): V = s.V; upd(RUG, V, vnorm(V, _F)); sc.add(RUG, np.eye(4), 'carpet', (255, 255, 255), tex=TX['rug'], flags=UVTEX, ts=(1, 1, 1), seed=1)
    def at(s, f, off=0.): i = min(RK - 1, max(0, f * (RK - 1))); a = int(i); b = min(a + 1, RK - 1); q = i - a; mixv = lambda A: A[a] * (1 - q) + A[b] * q; m = np.eye(4); z = -nz(mixv(s.T)); y = nz(mixv(s.N)); x = np.cross(y, z); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, mixv(s.P) + y * off; return m
def creature(sc, q, H=None, wood=None, eyes=True, cam_at=(0, 6, 9), **k):
    hf = boards(sc, mouth=q, H=H, wood=wood, **k); QQ = [q] if isinstance(q, dict) else q
    for q in QQ:
        if abs(q['open']) > .02: a = xform(prop('throat'), T(q['x'], -.16, q['z']) @ S(q['a'] * 1.04, 1.1, q['b'] * 1.06)); a['ts'] = 1.5; sc.bulk(a)
    q = QQ[0]
    e = q.get('eyes', 0)
    if eyes and e > .02:
        for s in (-1, 1):
            c = np.array([q['x'] + s * q.get('ex', 1.35), -.55 + 1.05 * e, q['z'] - q['b'] - .62]); eye(sc, c, q.get('es', .92), q.get('look', cam_at), lid=q.get('lid', .3), ang=q.get('ang', .35), small=q.get('small', False), side=s, ring=((0, 1, -.35), (0, .08 - (c[1] - .05) / q.get('es', .92), .0), (0, .35, 1)))
# ------------------------------------------------ bedroom
BW = wallmesh(15.6, 10.4, .3, [(-1.3, 3.1, 3.5, 4.2)]); SW = wallmesh(18, 10.4, .3); CACHE = {}
def bulbs(sc, x0, x1, y, z, n=15, sag=.55, t=0.):
    pal = [(255, 90, 80), (255, 210, 90), (110, 220, 130), (110, 180, 255), (240, 130, 230)]
    for i in range(n):
        f = i / (n - 1); x = x0 + (x1 - x0) * f; yy = y - sag * abs(math.sin(f * math.pi * 3)); on = .75 + .25 * math.sin(t * 3 + i * 1.9); sc.add(prop('sph')['mesh'][0], T(x, yy - .10, z) @ S(.10, .14, .10), 'flat', pal[i % 5], par=(2.6 * on, 0, 0, 0), flags=NOSHADOW | NOGI)
        if i: x2 = x0 + (x1 - x0) * (i - 1) / (n - 1); y2 = y - sag * abs(math.sin((i - 1) / (n - 1) * math.pi * 3)); d = math.hypot(x - x2, yy - y2); sc.box(((x + x2) / 2, (yy + y2) / 2, z), (max(.1, round(d, 1)), .035, .035), 'plastic', (40, 44, 60), Rz(math.atan2(yy - y2, x - x2)), r=.01)
def bedroom_static():
    if 'bed' in CACHE: return CACHE['bed']
    s = Scene(); z = -7.3; tile = dict(tex=TX['wallp'], flags=PLANAR, par=(0, 0, .42, .42)); s.add(BW, T(0, 0, z), 'wall', (255, 255, 255), **tile); [s.add(SW, T(x, 0, 1.6) @ Ry(math.pi / 2), 'wall', (255, 255, 255), seed=x, **tile) for x in (-7.8, 7.8)]; s.box((0, 10.5, 1.5), (16, .3, 18), 'wall', (214, 212, 222))
    for a, b in (((0, .35, z + .2), (15.6, .7, .14)), ((0, 10.1, z + .2), (15.6, .45, .2))): s.box(a, b, 'paint', (238, 236, 230))
    for x in (-7.6, 7.6): s.box((x, .35, 1.6), (.14, .7, 18), 'paint', (238, 236, 230))
    pic(s, 'window', T(-1.3, 5.3, z - .55), 4.4, 5.28, 'flat', 1.0, NOSHADOW | NOGI)
    for a, b in (((-1.3, 3.0, z + .22), (4.3, .22, .60)), ((-1.3, 7.42, z + .12), (4.0, .26, .30)), ((-3.15, 5.2, z + .12), (.24, 4.4, .30)), ((.55, 5.2, z + .12), (.24, 4.4, .30)), ((-1.3, 5.2, z), (.12, 4.2, .12)), ((-1.3, 5.3, z), (3.5, .12, .12))): s.box(a, b, 'paint', (240, 238, 232))
    for sx in (-1, 1): s.add(CURT, T(-1.3 + sx * 2.35, 5.0, z + .52) @ S(1.55, 5.6, 1.6), 'cloth', (232, 96, 84), ts=(1.5, 5, 1.6), seed=sx)
    s.box((-1.3, 7.95, z + .5), (6.6, .13, .13), 'wood', (120, 74, 42)); put(s, 'bed', T(4.75, 0, z + 3.45) @ Ry(math.pi)); [put(s, 'pillow', T(4.75 + d * .92, 1.98 + .1 * (d > 0), z + 1.15) @ Ry(.06 * d) @ Rx(-.30) @ S(.78, 1, 1)) for d in (-1, 1)]; put(s, 'ntable', T(1.75, 0, z + .95) @ Ry(math.pi)); put(s, 'lamp', T(1.75, 2.08, z + .95)); put(s, 'shelf', T(-5.75, 0, z + .85) @ Ry(math.pi)); put(s, 'robot', T(-4.75, 6.98, z + .8) @ S(.62)); put(s, 'duck', T(-6.4, 6.98, z + .8) @ Ry(2.6) @ S(.8)); put(s, 'chest', T(-6.55, 0, -2.3) @ Ry(-math.pi / 2)); put(s, 'teddy', T(-6.5, 1.75, -2.3) @ Ry(-1.9) @ S(.75))
    for t, x, y, r in (('p0', 3.4, 6.7, .03), ('p1', 5.6, 7.0, -.04)): s.box((x, y, z + .17), (1.74, 2.3, .05), 'paint', (250, 246, 236), Rz(r)); pic(s, t, T(x, y, z + .21) @ Rz(r), 1.6, 2.13)
    pic(s, 'p2', T(-7.62, 5.6, -2.3) @ Ry(math.pi / 2), 1.7, 2.26); s.box((-7.62, 3.6, 2.6), (.10, 7.2, 3.3), 'flat', (255, 206, 130), flags=NOSHADOW, par=(1.15, 0, 0, 0)); [s.box(a, b, 'paint', (244, 240, 230)) for a, b in (((-7.55, 3.7, .80), (.34, 7.5, .32)), ((-7.55, 3.7, 4.40), (.34, 7.5, .32)), ((-7.55, 7.35, 2.6), (.34, .32, 3.9)))]; put(s, 'door', T(-7.45, 0, 4.35) @ Ry(math.pi / 2 - 1.75) @ T(-1.6, 0, 0)); bulbs(s, -7.5, 7.5, 9.6, z + .35); s.box((0, 9.9, -.8), (.06, 1.1, .06), 'plastic', (40, 40, 50), r=.01); put(s, 'lamp', T(0, 8.05, -.8) @ S(1.5, 1.0, 1.5), par=0)
    a = s.b[-1]; a['par'][1:, 0] = 2.2; s.b[-1] = a[1:]
    CACHE['bed'] = np.concatenate(s.b); return CACHE['bed']
def bed_lights(warm=1., moon=1., mouth=None, mk=0.):
    L = [light('point', (2.6, 8.6, 6.4), (255, 204, 148), 92 * warm, .22, soft=8), light('sun', (-.16, .50, -.86), (110, 160, 255), 1.5 * moon, .006), light('point', (1.75, 3.7, -6.2), (255, 176, 96), 5.5 * warm, .18, soft=.6)]
    if mouth and mk > 0: L.append(light('point', (mouth[0], -1.1, mouth[1]), (255, 92, 46), 9 * mk, .35, soft=.8))
    return L
BED = dict(amb=((40, 52, 92), (54, 58, 84), (18, 10, 8)), ak=.7, fill=((230, 224, 255), .055), bounce=((255, 210, 170), .05), expo=1.08, sat=1.06)

# ------------------------------------------------ living room
LW = wallmesh(17, 11, .3, [(-5.4, 0, 3.7, 9.6)])
def living_static(kind='chair'):
    if kind in CACHE: return CACHE[kind]
    s = Scene(); z = -6.6; tile = dict(tex=TX['wallw'], flags=PLANAR, par=(0, 0, .34, .34)); s.add(LW, T(0, 0, z), 'wall', (255, 255, 255), **tile); [s.add(SW, T(x, 0, 2.2) @ Ry(math.pi / 2), 'wall', (255, 255, 255), seed=x, **tile) for x in (-8.5, 8.5)]; s.box((0, 11.0, 2), (17.5, .3, 18), 'wall', (226, 222, 214)); s.box((-5.4, 5, z - 7.6), (5, 12, .3), 'wall', (70, 96, 104)); [s.box((x, 5, z - 3.8), (.2, 12, 7.6), 'wall', (84, 118, 116)) for x in (-7.4, -3.4)]
    s.box((2.7, .35, z + .2), (11.4, .7, .14), 'paint', (240, 236, 226)); s.box((0, 10.6, z + .22), (17, .5, .24), 'paint', (240, 236, 226)); [s.box((x, 4.8, z + .06), (.34, 9.7, .5), 'paint', (240, 236, 226)) for x in (-7.35, -3.42)]
    put(s, 'stairs', T(-5.4, 0, z + 1.1) @ Ry(math.pi) @ S(1.0, 1, 1))
    def frm(t, x, y, w, h, r=0.): s.box((x, y, z + .2), (w + .30, h + .30, .10), 'paint', (150, 96, 54), Rz(r)); pic(s, t, T(x, y, z + .27) @ Rz(r), w, h)
    if kind == 'chair':
        put(s, 'chair', T(1.0, 0, -3.6) @ Ry(math.pi + .12)); put(s, 'ntable', T(4.3, 0, -4.6) @ Ry(math.pi)); put(s, 'lamp', T(4.3, 2.08, -4.6) @ S(1.15)); put(s, 'plant', T(6.9, 0, -4.9) @ S(1.35)); frm('family', 1.0, 6.9, 3.5, 2.73, -.02); frm('p1', 4.9, 7.1, 1.35, 1.8, .03)
    elif kind == 'den':
        put(s, 'sofa', T(1.2, 0, -3.6) @ Ry(math.pi)); put(s, 'plant', T(6.6, 0, -5.0) @ S(1.4)); frm('p2', -.5, 7.6, 1.6, 2.13, .02); frm('p0', 2.6, 7.7, 1.6, 2.13, -.03); s.box((5.4, 1.2, -5.3), (.14, 5.8, .14), 'metal', (80, 80, 90)); put(s, 'lamp', T(5.4, 3.6, -5.3) @ S(1.1)); 
    else: put(s, 'door', T(1.5, 0, z + .28) @ Ry(math.pi) @ S(1.12, 1.1, 1)); [s.box(a, b, 'paint', (244, 240, 230)) for a, b in (((-.5, 4.0, z + .3), (.34, 8.2, .4)), ((3.5, 4.0, z + .3), (.34, 8.2, .4)), ((1.5, 8.1, z + .3), (4.4, .36, .4)))]; frm('family', 5.9, 6.6, 2.5, 1.95, .02); put(s, 'plant', T(5.9, 0, -5.0) @ S(1.1)); frm('p1', -1.9, 6.4, 1.3, 1.73, -.03)
    CACHE[kind] = np.concatenate(s.b); return CACHE[kind]
def liv_lights(warm=1., tv=0., tvp=(0, 3, 6), key=(2.2, 9.0, 6.4)):
    L = [light('point', key, (255, 212, 160), 98 * warm, .22, soft=8), light('point', (4.3, 4.2, -4.0), (255, 180, 100), 9 * warm, .2, soft=.8), light('point', (-5.4, 8.5, -9), (150, 180, 255), 16 * warm, .3, soft=2)]
    if tv: L.append(light('point', tvp, (90, 170, 255), tv, .5, soft=1))
    return L
LIV = dict(amb=((92, 90, 96), (96, 92, 96), (22, 14, 10)), ak=.62, fill=((255, 244, 230), .07), bounce=((255, 226, 196), .06), expo=1.04, sat=1.05)
# ------------------------------------------------ the world under the floor
_rn = np.random.default_rng(11); PEAKS = [(-26, -30, 21, 13), (27, -36, 27, 15), (-48, -62, 34, 20), (6, -70, 40, 21), (54, -72, 36, 20), (-34, 4, 9, 11), (33, -4, 11, 12), (-14, -52, 19, 11), (22, 26, 6, 12), (-20, 30, 5, 10), (-80, -92, 36, 34), (0, -112, 40, 36), (84, -96, 38, 34), (-74, 20, 30, 28), (76, 24, 28, 28), (-30, 74, 26, 30), (36, 78, 28, 30)]
def hill(x, z):
    r = np.hypot(x, z); h = 15 * np.clip(1 - (np.maximum(r - 2.1, 0) / 17.) ** 1.15, 0, 1) ** 1.25
    for a, b, k, w in PEAKS: d = np.hypot(x - a, z - b) / w; h = np.maximum(h, k * np.clip(1.25 - d, 0, 1.25) ** 1.35 / 1.35) + .10 * k * np.exp(-d * d)
    m = np.clip((r - 2.4) / 3, 0, 1); return h + m * (.55 * np.sin(x * .55 + 1.3 * np.sin(z * .31)) * np.cos(z * .47) + .28 * np.sin(x * 1.3 + 2) * np.sin(z * 1.17))
def _terrain():
    n = 300; g = np.sign(np.linspace(-1, 1, n)) * np.abs(np.linspace(-1, 1, n)) ** 1.7 * 105; X, Z = np.meshgrid(g, g - 18); Y = hill(X, Z); V = np.stack([X, Y, Z], -1).reshape(-1, 3); i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.concatenate([np.stack([i, i + n + 1, i + 1], 1), np.stack([i, i + n, i + n + 1], 1)]); return mesh(V, F, vnorm(V, F))
def under_static():
    if 'under' in CACHE: return CACHE['under']
    s = Scene(); s.add(_terrain(), np.eye(4), 'sock', (255, 255, 255), tex=TX['pile'], flags=PLANAR, par=(0, 0, .085, .085)); R = _rn; S3 = [prop(f'sock{i}')[0] for i in range(3)]
    def scatter(n, rad, r0, sc0, sc1, cx=0, cz=0, lift=.10):
        r = r0 + (rad - r0) * np.sqrt(R.random(n)); a = R.random(n) * 6.283; x, z = cx + r * np.cos(a), cz + r * np.sin(a); e = .15; y = hill(x, z); nx, nz_ = -(hill(x + e, z) - hill(x - e, z)) / (2 * e), -(hill(x, z + e) - hill(x, z - e)) / (2 * e); N = np.stack([nx, np.ones(n), nz_], 1) + R.normal(size=(n, 3)) * .28; N /= np.linalg.norm(N, axis=1, keepdims=True); q = R.normal(size=(n, 3)); X = np.cross(q, N); X /= np.linalg.norm(X, axis=1, keepdims=True); Y = np.cross(N, X); k = R.uniform(sc0, sc1, n); a = np.zeros(n, IT); M = np.zeros((n, 3, 4)); M[:, :, 0], M[:, :, 1], M[:, :, 2] = X * k[:, None], Y * k[:, None], N * k[:, None]; M[:, :, 3] = np.stack([x, y, z], 1) + N * (R.random(n) * lift * k)[:, None] - X * .3 * k[:, None] - Y * .4 * k[:, None]; a['M'] = M.reshape(n, 12); t = R.integers(0, 3, n); a['mesh'] = np.array([q['mesh'] for q in S3])[t]; c = R.integers(0, len(art.SOCKS), n); P_ = lin(np.array(art.SOCKS)); a['col'], a['col2'] = P_[c, 0], P_[c, 1]; a['kind'] = KIND['sock']; a['tex'] = -1; a['ts'] = k[:, None]; a['seed'] = R.random(n) * 50; a['par'][:, 1] = 1; a['par'][:, 2] = R.choice([5., 7., 9.], n); s.bulk(a)
    scatter(900, 3.2, 0, .62, .86, lift=.12); scatter(4200, 13, 2.0, .72, 1.1, lift=.3); scatter(8200, 32, 11, 1.0, 1.7, lift=.35); scatter(6500, 84, 27, 1.8, 3.6, cz=-14, lift=.4)
    it = ['key', 'remote', 'umb', 'glass', 'mitt', 'spoon', 'coin', 'duck', 'phone', 'ball', 'car', 'teddy', 'rocket', 'blk0', 'blk2', 'mug', 'robot', 'blk3', 'pad']
    for i in range(124):
        near = i < 70; r = R.uniform(4.8, 14) if near else R.uniform(16, 46); a = R.random() * 6.283; x, z = r * math.cos(a), r * math.sin(a) - (0 if near else 8); k = R.uniform(.9, 1.5) if near else R.uniform(1.8, 3.2); n = it[i % len(it)]; k *= {'coin': 1.3, 'key': 1.2, 'umb': 1.0, 'spoon': 1.3}.get(n, 1); put(s, n, T(x, float(hill(x, z)) + .05 * k, z) @ Ry(R.random() * 6.28) @ Rx(R.uniform(-.7, .7)) @ Rz(R.uniform(-.6, .6)) @ S(k), ts=k)
    # underside of the boards, far above, with light falling through the gaps
    hx, hz_ = SUN[0] / SUN[1] * 32, SUN[2] / SUN[1] * 32
    for i in range(-27, 9):
        x = -150 + 40 * hsh(i, 4)
        while x < 150:
            L = 26 + 14 * hsh(i, x); a, b = x, x + L - .5; z = i * 6.0; x += L
            for p, q in ((a, b),) if abs(z - hz_) > 8 else ((a, min(b, hx - 8 + 3 * hsh(i, 8))), (max(a, hx + 8 - 3 * hsh(i, 9)), b)):
                if q - p > .8: s.box(((p + q) / 2, 47, z), (q - p, 1.6, 5.15), 'dark', tuple(np.array((92, 56, 40)) * (.75 + .45 * hsh(i, p, 2))), r=.08, flags=NOSHADOW, seed=i + p, ts=(.35, .35, .35))
    [s.box((0, 47, i * 6.0), (640, 1.6, 5.15), 'dark', tuple(np.array((92, 56, 40)) * (.75 + .45 * hsh(i, 1, 2))), r=.08, flags=NOSHADOW, seed=i, ts=(.35, .35, .35)) for i in range(-62, -27)]
    s.box((-10, 50.5, -100), (640, .5, 400), 'flat', (255, 224, 170), flags=NOSHADOW | NOGI, par=(2.2, 0, 0, 0)); CACHE['under'] = np.concatenate(s.b); return CACHE['under']
SUN = nz((.20, 1., .16)); SHAFT = [1, 47, *SUN, 6.0, .52, .017, *(lin((255, 210, 140)) * 1.5), 6.4, .055, 95, 14, 1.0]
def under_lights(k=1., extra=(), key=1.): return [light('sun', SUN, (255, 222, 168), 3.1 * k * key, .004, gobo=1), light('point', (10, 30, 28), (176, 186, 255), 420 * k, .8, soft=60, noshadow=1), light('point', (-20, 24, -16), (255, 120, 110), 300 * k, .8, soft=60, noshadow=1), *extra]
UND = dict(amb=((80, 66, 140), (100, 84, 156), (34, 24, 52)), ak=.52, fill=((214, 204, 255), .06), bounce=((190, 170, 220), .05), fog=((78, 60, 132), .0062, 4, .022, .55), shaft=SHAFT, expo=1.16, sat=1.12, gi=1)
def big_floor(sc, q, M=None, k=3.3, target=(0, 17, 4), lit=1., shadow=False):
    """the Floor's own face, pushing down through the boards. Local +y looks at the boys, local -z is up."""
    M = FACEM if M is None else M; t = Scene(); w = lin((150, 92, 54)); mq = dict(q, x=-q['z'], z=q['x'], a=q['b'], b=q['a'], white=.8); boards(t, -11.5, 13, -13, 13, mouth=mq, wood=w, segl=6.4, H=q.get('H')); bd = xform(np.concatenate(t.b), Ry(math.pi / 2)); a = xform(prop('throat'), T(q['x'], -.16, q['z']) @ S(q['a'] * 1.10, 1.1, q['b'] * 1.14)); b = xform(np.concatenate([bd, a]), M @ S(k)); b['ts'] = b['ts'] * k * .55; b['flags'] |= 0 if shadow else NOSHADOW; sc.bulk(b); MM = M @ S(k); inv = lambda p: (MM @ np.append(p, 1))[:3]; up = nz((M @ np.array([0, 0, -1, 0]))[:3]); nm = nz((M @ np.array([0, 1, 0, 0]))[:3])
    for sd in (-1, 1):
        ex, es = q.get('ex', 2.5), q.get('es', 1.55) * k; c = inv(np.array([q['x'] + sd * ex, .10 + q.get('pop', .35), q['z'] - q['b'] - 1.55 + q.get('ey', 0)])); eye(sc, c, es, q.get('look', target), lid=q.get('lid', .3) if np.ndim(q.get('lid', .3)) == 0 else q['lid'][(sd + 1) // 2], ang=q.get('ang', .35), small=q.get('small', False), side=sd, up=up, ring=(nm, -nm * .30, up), lidcol=(168, 104, 60))
        if q.get('brow') is not None: f = nz(np.asarray(q.get('look', target), float) - c); u = nz(up - f * np.dot(up, f)); br = q['brow'] if np.ndim(q['brow']) == 0 else q['brow'][(sd + 1) // 2]; M2 = frame(c, u, f) @ Rz(sd * q.get('ang', .35) * 1.15) @ T(0, (.86 + .42 * br) * es, -.42 * es); a = np.zeros(1, IT); a['mesh'] = box(1.7, .36, .34, .06); a['kind'] = KIND['wood']; a['tex'] = -1; a['M'] = (M2 @ S(es))[:3].ravel(); a['col'] = lin((112, 66, 40)); a['ts'] = es * .6; a['seed'] = sd; a['flags'] = NOSHADOW; sc.bulk(a)
    sc.add(box(1, 1, 1, .01), MM @ T(0, -7.5, 0) @ S(60, .3, 50), 'flat', (30, 10, 12), flags=NOSHADOW | NOGI)
    ma, z0, z1 = q['a'] * 1.06, q['z'] - q['b'] * 1.10, q['z'] + q['b'] * 1.10
    for xa, xb, za, zb in ((-16, 16, -14, z0), (-16, 16, z1, 13.5), (-16, q['x'] - ma, z0, z1), (q['x'] + ma, 16, z0, z1)): sc.add(box(1, 1, 1, .01), MM @ T((xa + xb) / 2, -.50 if q.get('swell', 0) < .1 else -.42, (za + zb) / 2) @ S(xb - xa, .08, zb - za), 'flat', (34, 12, 12), flags=NOSHADOW | NOGI)
FACEM = np.eye(4); FACEM[:3, 0], FACEM[:3, 1], FACEM[:3, 2], FACEM[:3, 3] = (1, 0, 0), nz((0, -.30, .954)), -nz((0, .954, .30)), (0, 31, -26)

_C = CAST
def _slip(name, who, idx):
    a = np.zeros(len(idx), IT)
    for i, j in enumerate(idx): p = _C[who][j]; a['mesh'][i] = mesh(p['V'] + np.array([0, 1, 0]), p['F'], p['N'], p['cv']); a['M'][i] = np.eye(4)[:3].ravel(); a['kind'][i] = KIND[p['kind']]; a['tex'][i] = -1; a['col'][i] = lin(p['col']); a['ts'][i] = 1; a['seed'][i] = i
    PM[name] = a
FACEM[:3, 3] = (0, 31, -26)
def bike(sc, M, steer=.2, spin=0., parts=('bframe', 'w0', 'w1', 'hbar')):
    if 'bframe' in parts: put(sc, 'bframe', M)
    if 'w0' in parts: put(sc, 'wheel', M @ T(-1.35, 0, 0) @ Rz(spin))
    if 'w1' in parts: put(sc, 'wheel', M @ T(1.35, 0, 0) @ Ry(steer) @ Rz(.7 + spin))
    if 'hbar' in parts: put(sc, 'hbar', M @ T(1.02, 1.55, 0) @ Ry(steer) @ Rz(.2))

def _slipper(name, col, sole, pomc, plaid=False):
    parts = []
    out = lambda a, k=1.: (.44 * k * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)) * (1.04 if math.sin(a) < 0 else .92), .84 * k * math.copysign(abs(math.sin(a)) ** .85, math.sin(a)))   # outline, toe at -z
    n = 40; A_ = np.linspace(0, 2 * math.pi, n, endpoint=False)
    def slab(k, y0, y1, r, c, kind):   # rounded slab with the slipper outline
        pr = [(k - r, y0), (k, y0 + r * .6), (k, y1 - r * .6), (k - r, y1), (0.02, y1 + .004)]; V = [(x, y, z) for q, y in pr for x, z in (out(a, q) for a in A_)]; F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n) for j in range(len(pr) - 1) for i in range(n)] + [(j * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(pr) - 1) for i in range(n)]; V, F = np.array(V, float), np.array(F); parts.append((mesh(V, F, vnorm(V, F)), kind, c))
    slab(1.04, 0, .13, .05, sole, 'rubber'); slab(.93, .12, .19, .03, (252, 236, 206), 'fur')
    # toe cap: half dome over the front, open at the back
    m, l = 22, 16; V = []
    for j in range(l):
        for i in range(m): u = math.pi * i / (m - 1); w = j / (l - 1); z = -.86 + 1.02 * w; half = out(math.asin(max(-1, min(1, z / .84))) if abs(z) < .84 else -math.pi / 2)[0]; half = max(.03, abs(half)) * 1.03; hgt = .12 + .46 * math.sin(math.pi / 2 * min(1, (w * 1.25 + .02))) ** .6; V.append((math.cos(u) * half, .10 + math.sin(u) ** .8 * (hgt - .10), z))
    F = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1) for j in range(l - 1) for i in range(m - 1)] + [(j * m + i, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(l - 1) for i in range(m - 1)]; V, F = np.array(V, float), np.array(F); parts.append((mesh(V, F, vnorm(V, F)), 'fur', col))
    # dark inside and a soft rim
    e = [(math.cos(u) * .40, .16 + math.sin(u) ** .8 * .36, .10) for u in np.linspace(0, math.pi, 20)]; V = np.array(e + [(0, .18, .10)], float); F = np.array([(i, i + 1, 20) for i in range(19)] + [(i + 1, i, 20) for i in range(19)]); parts.append((mesh(V, F, np.tile((0, 0, 1.), (21, 1))), 'cloth', (70, 40, 34)))
    V, F = [], []
    for i, u in enumerate(np.linspace(0, math.pi, 22)):
        c = np.array([math.cos(u) * .43, .12 + math.sin(u) ** .8 * .46, .16]); d = nz((math.cos(u), math.sin(u), 0)); V += [c + (d * math.cos(b) + np.array([0, 0, 1]) * math.sin(b)) * .055 for b in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    F = [q for i in range(21) for b in range(8) for q in ((i * 8 + b, (i + 1) * 8 + b, (i + 1) * 8 + (b + 1) % 8), (i * 8 + b, (i + 1) * 8 + (b + 1) % 8, i * 8 + (b + 1) % 8))]; V, F = np.array(V, float), np.array(F); parts.append((mesh(V, F, vnorm(V, F)), 'fur', (252, 244, 226)))
    a = np.zeros(len(parts) + 1, IT)
    for i, (me, kind, c) in enumerate(parts): a['mesh'][i] = me; a['M'][i] = np.eye(4)[:3].ravel(); a['kind'][i] = KIND[kind]; a['tex'][i] = -1; a['col'][i] = lin(c); a['ts'][i] = 1; a['seed'][i] = i
    a['mesh'][-1] = prop('sph')['mesh'][0]; a['M'][-1] = (T(0, .60, -.34) @ S(.17))[:3].ravel(); a['kind'][-1] = KIND['fur']; a['tex'][-1] = -1; a['col'][-1] = lin(pomc); a['ts'][-1] = .17; PM[name] = a
_slipper('slip', (252, 200, 40), (250, 246, 236), (255, 255, 250)); _slipper('dslip', (120, 74, 48), (240, 228, 206), (214, 190, 150))

UND2 = {**UND, 'fog': ((78, 60, 132), .0022, 4, .02, .5), 'shaft': [*SHAFT[:7], .005, *SHAFT[8:]], 'ak': .44, 'expo': 1.03}
def face_lights(k=1.): return [light('sun', (-.60, .60, .72), (255, 218, 176), 1.62 * k, .010), light('point', (0, 20, -14), (255, 92, 46), 46 * k, .5, soft=6, noshadow=1), light('point', (16, 32, 2), (110, 130, 255), 230 * k, .6, soft=40, noshadow=1)]
