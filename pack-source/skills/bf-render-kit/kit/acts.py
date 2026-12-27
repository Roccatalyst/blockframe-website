"""Helpers for the director: timing curves, voices to mouths, people, bits that fly."""
from sets import *; import art; from sound import stems
_tl = os.path.join(FILM, 'au', 'tl.json'); TL = {l[0]: l for l in json.load(open(_tl))['lines']} if os.path.exists(_tl) else {}; ENV = {}   # TL[line id] = [id, start, end, words]
for n, x in stems().items():   # how loud each voice is on every frame: it opens the mouths
    m = len(x) // 1600; e = np.sqrt((x[:m * 1600].reshape(m, 1600) ** 2).mean(1)); e = np.convolve(e, [.22, .56, .22], 'same'); ENV[n] = np.clip(e / (np.percentile(e[e > 2e-3], 85) + 1e-9), 0, 1.1)
def voc(n, t): e = ENV.get(n); return 0. if e is None else float(np.interp(t * 30, np.arange(len(e)), e, 0, 0))
sin, cos, pi = math.sin, math.cos, math.pi
def kf(t, *p, e=ease):   # keyframes (time, value), smooth between
    if t <= p[0][0]: return np.array(p[0][1], float) if np.ndim(p[0][1]) else p[0][1]
    for (a, x), (b, y) in zip(p[:-1], p[1:]):
        if t < b: q = e((t - a) / (b - a)); return np.asarray(x, float) * (1 - q) + np.asarray(y, float) * q if np.ndim(x) else x * (1 - q) + y * q
    return np.array(p[-1][1], float) if np.ndim(p[-1][1]) else p[-1][1]
ln = lambda q: min(1, max(0, q)); fast = lambda q: 1 - (1 - ln(q)) ** 3; slow = lambda q: ln(q) ** 2.4
def shake(t, t0, a, d=.35): q = (t - t0) / d; return np.array([sin(t * 97), cos(t * 113), 0]) * (a * (1 - q) ** 2) if 0 <= q < 1 else np.zeros(3)
def C(t, eye, at, fov=48, roll=0., k=.022, sh=0): n = np.array([sin(t * 1.7) + .5 * sin(t * 3.1 + 1), sin(t * 2.1 + 2) + .5 * sin(t * 4.3), sin(t * 1.3)]) * k; return cam(np.asarray(eye, float) + n + sh, np.asarray(at, float) - n * .4 + sh, fov, roll + .004 * sin(t * 1.9))
class _Cast(dict):   # people are loaded when first used: A['Pip']
    def __missing__(s, n): s[n] = Actor(n, WHO[n]['size']); return s[n]
A = _Cast(); OFF = {n: w['idle'] for n, w in WHO.items()}   # idle offsets keep people from breathing in step
BARE = {}   # shoes off for the whole film: BARE['Gus'] = [('LLeg', sock colour, stripe colour, pattern), ('RLeg', ...)]
SHOE = {'sole', 'up', 'pom', 'line', 'toe', 'tongue', 'lace', 'swsh', 'buck', 'fur'}
def shoe(n, *legs): return tuple(i for i, p in enumerate(A[n].P) if p[0] in legs and p[2].split('.')[0] in SHOE)
def blink(n, t): q = (t + OFF[n] * 1.7) % 2.3; return max(0, 1 - abs(q - .07) / .07)
def _sole(base, dark, dots):
    s, g = art.cv(256, 304); C_ = art.C; C_(g, base); g.paint(); C_(g, dark); g.set_line_width(9)
    if dots: [(g.arc(24 + 42 * i + (21 if j % 2 else 0), 20 + 38 * j, 9, 0, 6.3), g.fill()) for j in range(8) for i in range(6)]
    else:
        for j in range(11):
            if j in (4, 5): continue
            y = 18 + 27 * j; g.move_to(0, y); [g.line_to(16 * i, y + (10 if i % 2 else -6)) for i in range(1, 17)]; g.stroke()
        g.arc(128, 139, 27, 0, 6.3); g.fill(); art.star(g, 128, 139, 17, base) if False else None; C_(g, (250, 240, 220)); g.arc(128, 139, 15, 0, 6.3); g.fill()
    g.set_line_width(12); C_(g, dark); g.rectangle(5, 5, 246, 294); g.stroke(); return texu(art.out(s))
SOLE = {}
def feet(sc, a, n, foot):
    """shoe soles with tread, so feet pointing at the camera read as feet; people in BARE wear socks"""
    if n not in SOLE: SOLE[n] = _sole(*WHO[n].get('sole', ((214, 176, 128), (150, 104, 62), 1)))
    if n in BARE:
        for l, c, c2, p in BARE[n]: sc.add(box(.92, .42, 1.24, .15), a.M[l] @ T(0, -.79, -.14), 'sock', c, ts=(.9, .9, .9), par=(0, p, 3.6, 0), col2=c2)
        return
    for l in ('LLeg', 'RLeg'):
        if not (foot and l == 'LLeg'): pic(sc, SOLE[n], a.M[l] @ T(0, -1.006, -.09) @ Rx(pi / 2), .93, 1.12, kind='rubber')
def per(sc, n, M, ex='neutral', op=0., t=0., say=None, gx=0., gy=0., tor=(0, 0, 0), head=(0, 0, 0), la=(.05, .07, 0), ra=(.05, .07, 0), ll=(0, 0, 0), rl=(0, 0, 0), bob=0., aimL=None, aimR=None, hide=(), loud=1., tear=0, idle=1., bl=None, sway=None, foot=False):
    a = A[n]; h = OFF[n] * 3; v = voc(say, t) if say else 0
    if say: op = min(1.05, .08 + .92 * v * loud) if v > .07 else op
    head = (head[0] + idle * .025 * sin(t * 1.9 + h) - .07 * v, head[1] + idle * .02 * sin(t * 1.3 + h * 2), head[2] + idle * .03 * sin(t * .8 + h)); tor = (tor[0] + idle * .014 * sin(t * 2.3 + h), tor[1], tor[2]); bob += idle * .012 * sin(t * 2.3 + h); a.limbs(M, tor, head, la, ra, ll, rl, bob)
    if aimL is not None: la = a.aim('LArm', aimL)
    if aimR is not None: ra = a.aim('RArm', aimR)
    if aimL is not None or aimR is not None: a.limbs(M, tor, head, la, ra, ll, rl, bob)
    fc = dict(ex=ex, op=round(op, 2), bl=blink(n, t) if bl is None else bl, gx=gx, gy=gy, tear=tear, t=t if ex in ('sleep', 'dizzy') or tear else 0.); a.draw(sc, fc, sway=.10 * sin(t * 3.1 + h) if sway is None else sway, hide=(shoe(n, *[q[0] for q in BARE[n]]) if n in BARE else shoe(n, 'LLeg') if foot else ()) + tuple(hide)); feet(sc, a, n, foot)
    if foot: sc.add(box(.88, .36, 1.02, .12), a.M['LLeg'] @ T(0, -.82, -.05), 'sock', (250, 244, 236), ts=(.8, .8, .8))
    return a
def walk(ph, a=.62): s_ = sin(ph); return dict(ll=(a * s_, 0, 0), rl=(-a * s_, 0, 0), la=(-a * .9 * s_, .07, 0), ra=(a * .9 * s_, .07, 0), bob=.10 * abs(cos(ph)))
def gait(n, dist, a=.62): return walk(dist * 2 * pi / (8 * WHO[n]['size'] * sin(a)), a)   # walking pose after `dist` units of way: feet hardly slide
def Zed(sc, p, s, r, yaw=0.):
    M = T(*p) @ Ry(yaw) @ Rz(r) @ S(s); [sc.add(box(w, .24, .22, .05), M @ T(0, y, 0) @ Rz(a), 'flat', (255, 255, 255), par=(.55, 0, 0, 0), flags=NOSHADOW | NOGI) for w, y, a in ((1.0, .46, 0), (1.0, -.46, 0), (1.12, 0, .78))]
def zzz(sc, p, t, yaw=0.):
    for i in range(3): q = (t * .55 + i / 3) % 1; Zed(sc, (p[0] - .25 * sin(q * 6 + i) - .5 * q, p[1] + .3 + 1.9 * q, p[2] + .2 * q), .16 + .34 * q * min(1, (1 - q) * 5), .25 * sin(q * 7 + i), yaw)
def puff(sc, c, q, n=9, r=1.2, col=(236, 222, 200), seed=0, flat_=.35):
    if 0 < q < 1:
        for i in range(n): a = i / n * 6.283 + hsh(i, seed); d = r * (1 - (1 - q) ** 2.2) * (.7 + .5 * hsh(i, seed, 1)); s = .34 * r * (1 - q) * (.6 + .6 * hsh(i, 2, seed)); sc.add(prop('sph')['mesh'][0], T(c[0] + d * cos(a), c[1] + flat_ * r * q * hsh(i, 4) + .05, c[2] + d * sin(a)) @ S(s), 'cloth', col, seed=i)
def chips(sc, c, s, n, seed, v=6., col=((150, 92, 54), (196, 142, 92)), k=.16, g=20):
    if s <= 0: return
    for i in range(n):
        a = hsh(i, seed) * 6.283; el = .5 + .9 * hsh(i, seed, 2); w = v * (.5 + .7 * hsh(i, seed, 3)); p = np.array(c) + np.array([cos(a) * cos(el), sin(el), sin(a) * cos(el)]) * w * s - np.array([0, .5 * g * s * s, 0])
        if p[1] > .02: q = k * (.5 + hsh(i, seed, 4)); sc.box(p, (.3, .1, .16), 'wood', col[i % len(col)], Rz(s * 11 + i) @ Ry(s * 9 + i) @ S(q / .16))
def rotv(ax, an): c, s = np.cos(an)[:, None, None], np.sin(an)[:, None, None]; z = np.zeros(len(ax)); K = np.stack([np.stack([z, -ax[:, 2], ax[:, 1]], 1), np.stack([ax[:, 2], z, -ax[:, 0]], 1), np.stack([-ax[:, 1], ax[:, 0], z], 1)], 1); return np.eye(3) + s * K + (1 - c) * (K @ K)
def spray(sc, c, s, n, seed, d=(0, 1, 0), v=(10, 18), cone=.4, k=(.6, 1.0), g=18., dur=.3, ground=None, spin=7.):
    """socks thrown from a point, s seconds after the start"""
    R = np.random.default_rng(seed); t0 = R.random(n) * dur; tau = s - t0; dd = nz(d) + R.normal(size=(n, 3)) * cone; dd /= np.linalg.norm(dd, axis=1, keepdims=True); w = R.uniform(*v, n); ax = R.normal(size=(n, 3)); ax /= np.linalg.norm(ax, axis=1, keepdims=True); an0 = R.random(n) * 6; kk = R.uniform(*k, n); ci = R.integers(0, len(art.SOCKS), n); mi = R.integers(0, 3, n); sp = R.uniform(.4, 1.4, n) * spin; fq = R.choice([5., 7., 9.], n); sd = R.random(n) * 50
    p = np.asarray(c, float) + dd * w[:, None] * tau[:, None]; p[:, 1] -= .5 * g * tau * tau; ok = tau > 0; an = an0 + sp * tau
    if ground is not None:
        gy = ground(p[:, 0], p[:, 2]) if callable(ground) else np.full(n, float(ground)); down = (p[:, 1] < gy + .12) & (dd[:, 1] * w - g * tau < 0); vy = dd[:, 1] * w; tl = (vy + np.sqrt(np.maximum(0, vy * vy + 2 * g * (c[1] - .12 - (0 if callable(ground) else ground))))) / g
        if callable(ground): ok &= ~down
        else: q = np.minimum(tau, tl); p = np.asarray(c, float) + dd * w[:, None] * q[:, None]; p[:, 1] -= .5 * g * q * q; p[:, 1] = np.maximum(p[:, 1], gy + .13); an = an0 + sp * q
    if not ok.any(): return
    Rm = rotv(ax, an) * kk[:, None, None]; a = np.zeros(n, IT); M = np.zeros((n, 3, 4)); M[:, :, :3] = Rm; M[:, :, 3] = p - Rm @ np.array([.4, .4, 0]); a['M'] = M.reshape(n, 12); ms = np.array([prop(f'sock{i}')['mesh'][0] for i in range(3)]); a['mesh'] = ms[mi]; P_ = lin(np.array(art.SOCKS)); a['col'], a['col2'] = P_[ci, 0], P_[ci, 1]; a['kind'] = KIND['sock']; a['tex'] = -1; a['ts'] = kk[:, None]; a['seed'] = sd; a['par'][:, 1] = 1; a['par'][:, 2] = fq; sc.bulk(a[ok])
def bmp(x0, z0, a, w): return lambda x, z: a * math.exp(-(((x - x0) ** 2 + (z - z0) ** 2) / (w * w)))
def mixM(A_, B_, q):   # blend two poses
    p = A_[:3, 3] * (1 - q) + B_[:3, 3] * q; y = nz(A_[:3, 1] * (1 - q) + B_[:3, 1] * q); f = nz(-A_[:3, 2] * (1 - q) - B_[:3, 2] * q); return frame(p, y, f)
def rug_flat(sc, t, tip=0., cup=0., z0=.35):
    P = [(0, -2.2, -1.2), (0, -.9, -.6), (0, .10, .35), (0, .42, .78), (0, .16, 1.35), (0, .07, 2.0), (0, .07, 5.2)] if z0 else [(0, .07, .9), (0, .07, 3), (0, .07, 5.2)]
    P += [(0, .07 + tip * .5 * q ** 2, 5.2 + 1.2 * q - tip * .25 * q ** 2) for q in (.25, .5, .75, 1.)]; w = ([1.2, 1.5, 1.8, 1.95, 2.1, 2.2, 2.2] if z0 else [2.2] * 3) + [2.2] * 4; r = Ribbon(P, w, cup=np.linspace(0, 1, RK) ** 6 * cup if cup else 0.); r.draw(sc); return r

def peep(sc, x, z, e, gap, s, look, H=None, lid=.15, ang=-.2, up=1.0, small=False, dz=0., wob=0.):
    """the floor's two eyes coming up through the boards; e = 0 hidden, 1 out"""
    if e < .32: return
    for sd in (-1, 1): px, pz = x + sd * gap, z + dz * sd; h = H(px, pz) if H else 0.; c = np.array([px, -.72 * s + (.72 * s + up * .62 * s + h) * e + wob, pz]); eye(sc, c, s * min(1, e * 1.6), look, lid=lid, ang=ang, small=small, side=sd, ring=((0, 1, 0), (0, (h - c[1]) / (s * min(1, e * 1.6)) + .03, 0), (0, 0, 1)))
# places, ready to fill with people (floors are separate: call boards(...) so the film can bend them)
def bedroom(): sc = Scene(); sc.bulk(bedroom_static()); return sc                    # lights bed_lights(), look BED
def living(kind='chair'): sc = Scene(); sc.bulk(living_static(kind)); return sc      # chair | den | door; lights liv_lights(), look LIV; boards(sc, -8.4, 8.4, -6.6, 9)
def world(): sc = Scene(); sc.bulk(under_static()); return sc                        # the sock world; lights under_lights(), look UND or UND2
FPS = 30
def shots(L):
    """L = [(start, end, function), ...] in seconds -> first frame of every shot, plus the film length in frames"""
    for (a, b, f), (c, d, g) in zip(L[:-1], L[1:]): assert abs(b - c) < 1e-6, f'gap between shots at {b} and {c}'
    return [round(a * FPS) for a, b, f in L] + [round(L[-1][1] * FPS)]
def one_frame(L, n, W, H, spp=4):
    cut = shots(L); i = max(j for j in range(len(L)) if cut[j] <= n); t = n / FPS; a, b, f = L[i]; sc, cm, lights, look = f(t, t - a, (t - a) / (b - a)); return render(sc, cm, lights, W, H, spp, fr=n % 64, **look)
