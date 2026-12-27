"""Python side of the renderer: detail maps, materials, meshes, faces, actors, camera."""
import ctypes, glob, json, os, sys, numpy as np, math, cairocffi as cairo, cv2
import packio
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.abspath(os.environ.get('FILM') or os.getcwd())   # kit folder, film folder
if FILM not in sys.path: sys.path.insert(1, FILM)
_so = os.path.join(HERE, 'librt.so')
if not os.path.exists(_so): sys.exit('librt.so is missing: run  bash setup.sh  in the kit folder first')
L = ctypes.CDLL(_so); L.rt_init()
P = lambda a: a.ctypes.data_as(ctypes.c_void_p)
IT = np.dtype([('mesh', 'i4'), ('kind', 'i4'), ('tex', 'i4'), ('flags', 'i4'), ('M', 'f4', (12,)), ('col', 'f4', (3,)), ('col2', 'f4', (3,)), ('ts', 'f4', (3,)), ('seed', 'f4'), ('par', 'f4', (4,))]); assert IT.itemsize == 120
FT = np.dtype([('o', 'f4', (3,)), ('r', 'f4', (3,)), ('u', 'f4', (3,)), ('d', 'f4', (3,)), ('tan', 'f4', (2,)), ('nl', 'i4'), ('li', 'f4', (8, 16)), ('amb0', 'f4', (3,)), ('amb1', 'f4', (3,)), ('amb2', 'f4', (3,)), ('fill', 'f4', (3,)), ('bounce', 'f4', (3,)), ('fogc', 'f4', (3,)), ('fog', 'f4', (3,)), ('shaft', 'f4', (16,)), ('expo', 'f4'), ('sat', 'f4'), ('pad', 'f4', (6,))])
FACE, UVTEX, PLANAR, NOSHADOW, NOCAM, ALPHA, NOGI = 1, 2, 4, 8, 16, 32, 64
def lin(c): c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
# ------------------------------------------------ tileable detail maps
def spec(n, beta, ax=1, ay=1, seed=0, lo=0):
    r = np.random.default_rng(seed); w = np.fft.fft2(r.normal(size=(n, n))); fy, fx = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n, indexing='ij'); d = np.sqrt((fx * ax) ** 2 + (fy * ay) ** 2); d[0, 0] = 1; k = d ** -beta; k[d < lo] = 0; k[0, 0] = 0; h = np.real(np.fft.ifft2(w * k)); return (h - h.mean()) / h.std()
def pack(alb, h, g=1.0):
    n = len(h); du = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5; dv = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5; return np.dstack([np.clip(.5 + alb * .5, 0, 1), du * g, dv * g, h * 0]).astype('f4')
n = 512; y, x = np.mgrid[0:n, 0:n] / n; DET = {}
def reg(name, a): a = np.ascontiguousarray(a); DET[name] = L.rt_det(P(a), a.shape[0])
s2 = lambda v: np.sin(2 * np.pi * v)
k = 32; wv = (s2(x * k) * (np.floor(y * k) % 2 * 2 - 1) * .0 + np.maximum(np.abs(s2(x * k / 2)), 0) * ((np.floor(x * k) + np.floor(y * k)) % 2) + np.abs(s2(y * k / 2)) * ((np.floor(x * k) + np.floor(y * k) + 1) % 2)); f1 = spec(n, 1.0, seed=1); reg('weave', pack((wv - .32) * .9 + f1 * .22, wv * .9 + f1 * .35, .8))
c = 20; u = (x * c) % 1 - .5; vv = (y * c * 1.4 + np.abs(u) * 1.1) % 1; kn = np.exp(-((vv - .5) / .30) ** 2) * (1 - np.exp(-((np.abs(u) - .5) / .13) ** 2) * .8) * (1 - np.exp(-(u / .06) ** 2) * .55); kn2 = kn + spec(n, .9, seed=2) * .07; reg('knit', pack((kn2 - .55) * 1.5, kn2, 1.7))
tw = s2((x + y) * 40) * .5 + spec(n, .8, seed=3) * .4; reg('denim', pack(tw * .7, tw, .5))
gr = spec(n, .75, seed=4, lo=3); reg('grain', pack(gr * .5, gr, .35))
w0 = spec(n, 1.25, .10, 1.0, seed=5); w1 = spec(n, .6, .03, 1.0, seed=6, lo=2); rings = s2(y * 9 + w0 * .55 + .25 * spec(n, 2.0, .35, 1, seed=8)); wd = rings * .42 + w0 * .25 + w1 * .34; pores = np.clip(w1 - 1.5, 0, 1); reg('wood', pack(wd * .62 - pores * .9, wd * .6 - pores * 1.2, .55))
hr = spec(n, .85, 1.0, .06, seed=9, lo=3); reg('hair', pack(hr * .55, hr, .7))
fu = spec(n, .35, seed=10, lo=16); reg('fur', pack(fu * .55, fu, .55))
pl = spec(n, 1.5, seed=11) * .6 + spec(n, .5, seed=12, lo=20) * .4; reg('plaster', pack(pl * .5, pl, .5))
# ------------------------------------------------ materials: det, su, sv, albedo, bump, grunge, gscale, cv, spec, gloss, metal, -, uvmode
KIND = {}
def mat(name, det=None, su=1, sv=None, alb=0, bump=0, gr=0, gs=1, cv=0, sp=0, gl=16, me=0, uv=0): KIND[name] = len(KIND); a = np.array([DET[det] if det else -1, su, sv or su, alb, bump, gr, gs, cv, sp, gl, me, 0, uv, 0, 0, 0], 'f4'); L.rt_mat(KIND[name], P(a))
mat('skin', 'grain', .8, alb=.06, bump=.10, gr=.12, gs=1.6, cv=.25, sp=.03, gl=10); mat('cloth', 'weave', .95, alb=.20, bump=.34, gr=.42, gs=1.5, cv=.95); mat('knit', 'knit', .62, alb=.34, bump=.42, gr=.30, gs=1.3, cv=.7); mat('denim', 'denim', .9, alb=.30, bump=.3, gr=.45, gs=1.6, cv=.9)
mat('puffer', 'grain', .8, alb=.12, bump=.3, gr=.3, gs=1.4, cv=.8); mat('leather', 'grain', 1.1, alb=.16, bump=.3, gr=.45, gs=2, cv=.6, sp=.05, gl=18); mat('rubber', 'grain', 1.0, alb=.10, bump=.18, gr=.30, gs=2.2, cv=.5, sp=.06, gl=22); mat('hair', 'hair', .8, .8, alb=.42, bump=.55, gr=.22, gs=2, cv=1.35, sp=.04, gl=14)
mat('fur', 'fur', .9, alb=.55, bump=.75, gr=.25, gs=1.6, cv=.7); mat('gold', 'grain', 1.0, alb=.15, bump=.10, gr=.35, gs=3, cv=.4, sp=.55, gl=34, me=.55)
mat('wood', 'wood', .24, .62, alb=.52, bump=.42, gr=.55, gs=.8, cv=.55, sp=.035, gl=16); mat('paint', 'wood', .30, .5, alb=.12, bump=.22, gr=.42, gs=1.1, cv=.8, sp=.05, gl=20); mat('wall', 'plaster', .22, alb=.14, bump=.22, gr=.36, gs=.45); mat('carpet', 'fur', .55, alb=.42, bump=.62, gr=.30, gs=.8, cv=.4)
mat('paper', 'grain', .7, alb=.05, bump=.08, gr=.16, gs=1.4); mat('plastic', 'grain', .7, alb=.05, bump=.05, gr=.24, gs=1.8, cv=.5, sp=.16, gl=40); mat('metal', 'grain', .8, .2, alb=.18, bump=.10, gr=.45, gs=2, cv=.5, sp=.40, gl=28, me=.35); mat('sock', 'knit', .85, alb=.42, bump=.42, gr=.42, gs=1.2, cv=.6)
mat('eye', sp=1.2, gl=120); mat('dark', 'wood', .3, .6, alb=.4, bump=.4, gr=.6, gs=.7); mat('flat'); mat('stone', 'plaster', .35, alb=.4, bump=.6, gr=.6, gs=.8, cv=.4); mat('blanket', 'weave', .7, alb=.18, bump=.30, gr=.34, gs=.9, cv=1.0)
# ------------------------------------------------ meshes and textures
def mesh(V, F, N, cv=None, uv=None):
    V = np.ascontiguousarray(V, 'f4'); F = np.ascontiguousarray(F, 'u4'); N = np.ascontiguousarray(N, 'f4'); c = None if cv is None else P(np.ascontiguousarray(cv, 'f4')); q = None if uv is None else P(np.ascontiguousarray(uv, 'f4')); return L.rt_mesh(P(V), len(V), P(F), len(F), P(N), c, q)
def upd(i, V, N): L.rt_upd(i, P(np.ascontiguousarray(V, 'f4')), P(np.ascontiguousarray(N, 'f4')))
def vnorm(V, F): a = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, i], a) for i in range(3)]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def flat(V, F): W = V[F].reshape(-1, 3); a = np.cross(W[1::3] - W[::3], W[2::3] - W[::3]); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-12; return W, np.arange(len(W)).reshape(-1, 3), np.repeat(a, 3, 0)
def texu(img): img = np.ascontiguousarray(img, 'u1'); return L.rt_tex(P(img), img.shape[1], img.shape[0])   # RGBA
BX = {}
def box(w, h, d, r=.05):
    """rounded box, cached by size; returns mesh id"""
    key = (round(w, 2), round(h, 2), round(d, 2), r)
    if key in BX: return BX[key]
    H = np.array([w, h, d]) / 2; r = min(r, H.min() * .95); g = [np.array([-H[i], -H[i] + r * .3, -H[i] + r, H[i] - r, H[i] - r * .3, H[i]]) for i in range(3)]; V, F, N = [], [], []; b = 0
    for a in range(3):
        u, w_ = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1):
            U, W = np.meshgrid(g[u], g[w_], indexing='ij'); p = np.zeros((36, 3)); p[:, a] = s * H[a]; p[:, u] = U.ravel(); p[:, w_] = W.ravel(); c = np.clip(p, -(H - r), H - r); q = p - c; nn = q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-12); V.append(c + nn * r); N.append(nn); i = np.arange(25) + np.arange(25) // 5; f = np.stack([i, i + 6, i + 7, i, i + 7, i + 1], 1).reshape(-1, 3); F.append((f if s > 0 else f[:, ::-1]) + b); b += 36
    V, F, N = map(np.concatenate, (V, F, N)); e = (np.abs(np.abs(V) - H) < r * .5).sum(1); BX[key] = mesh(V, F, N, (e >= 2) * .45); return BX[key]
# ------------------------------------------------ transforms
def T(x, y=0, z=0): m = np.eye(4); m[:3, 3] = (x, y, z); return m
def S(x, y=None, z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.])
def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
def nz(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def frame(o, y, fwd=(0, 0, -1)):   # local y axis along y, local -z towards fwd
    y = nz(y); z = -np.asarray(fwd, float); x = np.cross(y, z); x = nz(x) if np.linalg.norm(x) > 1e-5 else nz(np.cross(y, (1, 0, .01))); z = np.cross(x, y); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, o; return m
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def seg(t, a, b): return min(1, max(0, (t - a) / (b - a)))
def back(t, k=1.7): t = min(1, max(0, t)) - 1; return t * t * ((k + 1) * t + k) + 1
def bump(t, a, b): return math.sin(math.pi * seg(t, a, b))
class Scene:
    def __init__(s): s.b = []; s.n = 0
    def add(s, m, M, kind, col, tex=-1, flags=0, col2=(0, 0, 0), ts=(1, 1, 1), seed=0, par=(0, 0, 0, 0)):
        a = np.zeros(1, IT); a['mesh'] = m; a['kind'] = KIND[kind] if isinstance(kind, str) else kind; a['tex'] = tex; a['flags'] = flags; a['M'][0] = np.asarray(M)[:3].ravel(); a['col'][0] = lin(col); a['col2'][0] = lin(col2); a['ts'][0] = ts; a['seed'] = seed; a['par'][0] = par; s.b.append(a); return a
    def bulk(s, a): s.b.append(a)
    def box(s, c, size, kind, col, rot=None, r=.05, **k): M = T(*c) if rot is None else T(*c) @ rot; return s.add(box(*size, r), M, kind, col, **k)
def xform(a, M):   # move a block of instances by a 4x4
    o = a.copy(); m = np.zeros((len(a), 4, 4)); m[:, :3] = a['M'].reshape(-1, 3, 4); m[:, 3, 3] = 1; o['M'] = (np.asarray(M) @ m)[:, :3].reshape(-1, 12); return o
def light(kind, pos, col, k, rad=.1, d=(0, -1, 0), co=0., ci=0., soft=.05, gobo=0, noshadow=0): c = lin(col) * k; return [dict(point=0, sun=1, spot=2)[kind], *pos, *c, rad, *nz(d), co, soft, ci, gobo, noshadow]
def cam(eye, at, fov=50, roll=0, asp=9 / 16):
    e = np.asarray(eye, float); d = nz(np.asarray(at, float) - e); r = nz(np.cross(d, (0, 1, 0))); u = np.cross(r, d); c, s = math.cos(roll), math.sin(roll); r, u = r * c + u * s, u * c - r * s; t = math.tan(math.radians(fov) / 2); return e, r, u, d, (t * asp, t)
def render(sc, C, lights, W=540, H=960, spp=4, amb=((90, 110, 150), (90, 100, 130), (60, 50, 50)), ak=1., fill=((255, 240, 220), .1), bounce=((255, 230, 210), .06), fog=None, shaft=None, expo=1., sat=1.08, fr=0, gi=2):
    a = np.concatenate(sc.b); F = np.zeros(1, FT); q = F[0]; q['o'], q['r'], q['u'], q['d'], q['tan'] = C; q['nl'] = len(lights)
    for i, l in enumerate(lights): q['li'][i] = l
    q['amb0'], q['amb1'], q['amb2'] = [lin(c) * ak for c in amb]; q['fill'] = lin(fill[0]) * fill[1]; q['bounce'] = lin(bounce[0]) * bounce[1]
    if fog: q['fogc'] = lin(fog[0]) * fog[4]; q['fog'] = fog[1:4]
    if shaft is not None: q['shaft'][:len(shaft)] = shaft
    q['expo'], q['sat'] = expo, sat; q['pad'][0] = fr; q['pad'][1] = gi; out = np.empty((H, W, 3), 'u1'); L.rt_render(P(a), len(a), P(F), W, H, spp, P(out), None); return out
# ------------------------------------------------ drawn faces (200 x 200 canvas)
E4 = dict(neutral=(31, 17, 56, 0, 30), happy=(30, 17, 52, -6, 42), shock=(17, 14, 38, -8, 28), worried=(29, 16, 55, -20, 26), sad=(27, 16, 57, -22, 28), determined=(23, 17, 62, 17, 30), awe=(18, 15, 42, -4, 26), laugh=(12, 28, 50, -4, 52), sleep=(4, 26, 58, -4, 22), dead=(16, 18, 60, 2, 30), smug=(20, 18, 56, 10, 36), dizzy=(26, 18, 50, -12, 30), nervous=(28, 16, 50, -16, 40))
FS = 320
def face(ex='neutral', op=0., bl=0., gx=0., gy=0., brow=(60, 40, 34), tear=0, t=0., my=0):
    su = cairo.ImageSurface(cairo.FORMAT_ARGB32, FS, FS); g = cairo.Context(su); g.scale(FS / 200, FS / 200); g.set_line_cap(cairo.LINE_CAP_ROUND); eh, ew, by, ba, mw = E4[ex]; INK = (.10, .065, .08)
    def el(x, y, w, h, c, a=1): g.save(); g.translate(x, y); g.scale(max(w, .1) / 2, max(h, .1) / 2); g.arc(0, 0, 1, 0, 7); g.restore(); g.set_source_rgba(*c, a); g.fill()
    def arc(x, y, w, h, up, lw, c=INK): g.save(); g.translate(x, y); g.scale(w / 2, h / 2); (g.arc(0, 0, 1, math.pi * 1.12, math.pi * 1.88) if up else g.arc(0, 0, 1, math.pi * .12, math.pi * .88)); g.restore(); g.set_line_width(lw); g.set_source_rgb(*c); g.stroke()
    big = ex in ('shock', 'awe', 'dizzy') and bl < .5; joy = ex == 'laugh' or (ex == 'happy' and op > .55); gx *= 9; gy *= 7; ez = 84 + gy * .4; h = eh * (1 - .9 * bl)
    for i, X in ((-1, 72), (1, 128)):
        x = X + gx * .5
        if ex == 'sleep' or bl > .85: arc(x, ez - 4, ew + 8, 20, False, 6)
        elif joy: arc(x, ez + 8, 36, 34, True, 7.5)
        else:
            if big: el(x, ez, 42, 46, INK); el(x, ez, 36, 40, (.985, .975, .95))
            if ex == 'dizzy': g.set_line_width(3.2); g.set_source_rgb(*INK); [g.line_to(x + math.cos(a * .55 + t * 6) * a * .55, ez + math.sin(a * .55 + t * 6) * a * .6) for a in range(26)]; g.stroke()
            else: el(x + gx * (1 if big else .6), ez + gy * (.9 if big else .6), ew, max(3.6, h), INK); (el(x + gx * .8 + ew * .17, ez + gy * .6 - h * .22, 5, 5.6, (1, 1, 1)) if h > 12 else None)
            if ex in ('dead', 'smug', 'determined') and not big: g.rectangle(x - 16, ez - 24, 32, 24 - h * (.30 if ex != 'determined' else .34)); g.set_source_rgba(0, 0, 0, 0); g.set_operator(cairo.OPERATOR_CLEAR); g.fill(); g.set_operator(cairo.OPERATOR_OVER); g.set_line_width(4.5); g.set_source_rgb(*INK); g.move_to(x - 12, ez - h * .32); g.line_to(x + 12, ez - h * .32); g.stroke()
        a = math.radians(ba) * -i; g.set_line_width(7.5); g.set_source_rgb(*[q / 255 for q in brow]); cx, cy = x, by + gy * .3; g.move_to(cx - 15 * math.cos(a), cy - 15 * math.sin(a)); g.line_to(cx + 15 * math.cos(a), cy + 15 * math.sin(a)); g.stroke()
        if tear: el(X + i * 7, 104 + (t * 60 + i * 13) % 34, 7, 10, (.55, .80, 1.0), .95)
    g.translate(0, my); mx = 100 + gx * .3; DM, TE, TO = (.36, .09, .13), (.965, .95, .91), (.88, .38, .41)
    def oval(w, h, yy): el(mx, yy, w + 5, h + 5, INK); el(mx, yy, w, h, DM); g.save(); g.translate(mx, yy); g.scale(w / 2, h / 2); g.arc(0, 0, 1, 0, 7); g.restore(); g.save(); g.clip(); (g.rectangle(mx - w / 2, yy - h / 2 - 1, w, min(9, h * .3)), g.set_source_rgb(*TE), g.fill()) if h > 13 else None; (el(mx, yy + h * .42, w * .62, h * .42, TO) if h > 13 else None); g.restore()
    def grin(w, h, yy): g.move_to(mx - w / 2, yy); g.curve_to(mx - w * .42, yy + h * 1.25, mx + w * .42, yy + h * 1.25, mx + w / 2, yy); g.close_path(); g.set_source_rgb(*DM); g.fill_preserve(); g.save(); g.clip_preserve(); g.new_path(); g.rectangle(mx - w / 2, yy - 2, w, h * .32 + 2); g.set_source_rgb(*TE); g.fill(); el(mx, yy + h * .92, w * .55, h * .5, TO); g.restore(); g.move_to(mx - w / 2, yy); g.curve_to(mx - w * .42, yy + h * 1.25, mx + w * .42, yy + h * 1.25, mx + w / 2, yy); g.close_path(); g.set_source_rgb(*INK); g.set_line_width(4); g.set_line_join(cairo.LINE_JOIN_ROUND); g.stroke()
    if ex in ('happy', 'laugh'):
        if op > .05 or ex == 'laugh': grin(46 + 8 * op, 15 + 20 * max(op, .3), 130)
        else: arc(mx, 126, 46, 34, False, 6)
    elif ex == 'nervous' and op < .1: g.rectangle(mx - 21, 130, 42, 13); g.set_source_rgb(*TE); g.fill_preserve(); g.set_source_rgb(*INK); g.set_line_width(3.6); g.set_line_join(cairo.LINE_JOIN_ROUND); g.stroke(); g.set_line_width(2); [(g.move_to(mx - 21 + q * 8.4, 130), g.line_to(mx - 21 + q * 8.4, 143), g.stroke()) for q in range(1, 5)]
    elif op > .06 or big: w, hh = (mw, 30 if ex == 'shock' else 20) if op <= .06 else (max(26, mw * .95), max(8, 7 + op * 30)); oval(w, hh, 139 + min(hh, 30) * .2)
    elif ex == 'smug': g.set_line_width(6); g.set_source_rgb(*INK); g.move_to(mx - 18, 139); g.curve_to(mx - 4, 146, mx + 12, 143, mx + 20, 131); g.stroke()
    elif ex in ('sad', 'worried', 'nervous'): arc(mx, 150, 36, 28, True, 6)
    elif ex == 'sleep': oval(13 + 5 * abs(math.sin(t * 2.2)), 9 + 6 * abs(math.sin(t * 2.2)), 140)
    else: g.set_line_width(6); g.set_source_rgb(*INK); g.move_to(mx - 14, 139); g.line_to(mx + 14, 139); g.stroke()
    b = np.frombuffer(su.get_data(), 'u1').reshape(FS, FS, 4).astype('f4'); a = b[..., 3:]; c = np.where(a > 0, b[..., :3] * 255 / np.maximum(a, 1), 0); return np.dstack([c[..., 2], c[..., 1], c[..., 0], a[..., 0]]).clip(0, 255).astype('u1')
# ------------------------------------------------ actors (R6 body: legs 2, torso 2, head 1.3)
CAST = {}; [CAST.update(packio.load(f)) for f in sorted(glob.glob(os.path.join(HERE, 'data', 'cast*.xz')) + glob.glob(os.path.join(FILM, 'data', 'cast*.xz')))]
WHO = json.load(open(os.path.join(HERE, 'data', 'who.json')))
_w = os.path.join(FILM, 'data', 'who.json'); WHO.update(json.load(open(_w)) if os.path.exists(_w) else {})   # a film can add its own people
LIMB = dict(Torso=((0, 3, 0), (0, 2, 0)), Head=((0, 4.62, 0), (0, 4.02, 0)), LArm=((-1.5, 3, 0), (-1.42, 3.72, 0)), RArm=((1.5, 3, 0), (1.42, 3.72, 0)), LLeg=((-.5, 1, 0), (-.5, 2, 0)), RLeg=((.5, 1, 0), (.5, 2, 0)))
class Actor:
    def __init__(s, name, scale):
        s.n, s.s, s.P = name, scale, []; s.tex = texu(face()); s.key = None; s.brow = next(tuple(int(q * .72) for q in p['col']) for p in CAST[name] if p['kind'] == 'hair'); a = np.zeros(len(CAST[name]), IT)
        for i, p in enumerate(CAST[name]):
            a['mesh'][i] = mesh(p['V'], p['F'], p['N'], p['cv']); a['kind'][i] = KIND[p['kind']]; a['tex'][i] = -1; a['col'][i] = lin(p['col']); a['ts'][i] = 1; a['seed'][i] = i * .37 + len(name)
            if p['tag'].startswith('head'): a['tex'][i] = s.tex; a['flags'][i] = FACE
            for tag, (pat, freq, c2) in WHO.get(name, {}).get('pattern', {}).items():   # 2 plaid, 3 dots, 4 checks, 5 stripes
                if p['tag'].split('.')[0] == tag: a['col2'][i] = lin(c2); a['par'][i] = (0, pat, freq, 0)
            s.P.append((p['limb'], p['piv'], p['tag']))
        s.a = a; s.limb = [q[0] for q in s.P]
    def limbs(s, root, tor=(0, 0, 0), head=(0, 0, 0), la=(0, 0, 0), ra=(0, 0, 0), ll=(0, 0, 0), rl=(0, 0, 0), bob=0, lie=None):
        """root = 4x4 at the feet. Angles are (pitch forward, roll out, yaw) in radians"""
        R = np.asarray(root) @ S(s.s) @ T(0, bob); M = {}; hip = T(0, 2, 0) @ Ry(tor[2]) @ Rz(tor[1]) @ Rx(-tor[0]) @ T(0, -2, 0); c = lambda l: T(*LIMB[l][0]); pv = lambda l, A: T(*LIMB[l][1]) @ A @ T(*(-np.array(LIMB[l][1])))
        M['Torso'] = R @ hip @ c('Torso'); M['Head'] = R @ hip @ pv('Head', Ry(head[2]) @ Rz(head[1]) @ Rx(-head[0])) @ c('Head')
        for l, q, sx in (('LArm', la, -1), ('RArm', ra, 1)): M[l] = R @ hip @ (pv(l, q) if isinstance(q, np.ndarray) else pv(l, Rz(sx * q[1]) @ Rx(q[0]) @ Ry(q[2]))) @ c(l)
        for l, q, sx in (('LLeg', ll, -1), ('RLeg', rl, 1)): M[l] = R @ pv(l, Rz(sx * q[1]) @ Rx(q[0]) @ Ry(q[2])) @ c(l)
        s.M = M; s.R = R; s.hip = hip; return M
    def aim(s, l, target, tw=0):   # rotation for an arm so the hand points at a world position (call after limbs once)
        A = np.linalg.inv(s.R @ s.hip); d = nz((A @ np.append(target, 1))[:3] - np.array(LIMB[l][1])); y = -d; M = frame((0, 0, 0), y, (0, 0, -1)); return M @ Ry(tw)
    def hand(s, l): return (s.M[l] @ np.array([0, -.9, 0, 1]))[:3]
    def draw(s, sc, fc=None, sway=0., skip=(), hide=()):
        fc = fc or {}; k = tuple(sorted((a, round(b, 2) if isinstance(b, (int, float)) else b) for a, b in fc.items()))
        if k != s.key: im = np.ascontiguousarray(face(brow=s.brow, my=WHO.get(s.n, {}).get('mouth', 0), **fc)); L.rt_utex(s.tex, P(im)); s.key = k
        a = s.a.copy()
        for i, (l, piv, tag) in enumerate(s.P):
            m = s.M[l]
            if piv is not None: m = m @ T(*piv) @ Rx(sway) @ Rz(sway * .4)
            a['M'][i] = m[:3].ravel()
        if skip: a = a[[i for i, q in enumerate(s.P) if not any(q[2].startswith(z) or q[0] == z for z in skip)]]
        elif hide: a = a[[i for i in range(len(a)) if i not in hide]]
        sc.bulk(a); return a
