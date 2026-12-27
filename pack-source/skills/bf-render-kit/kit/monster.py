"""A big soft monster from code: a body of a few balls covered with thousands of fur tufts, wooden-lidded eyes, horns, claws, one tooth.
from monster import *      Grumble(sc, stand, look, mood='mean', open=0..1, arm=0..1, t=t)
Change FUR, the balls in BODY, horns and teeth to make your own. Do not copy another creator's creature."""
from acts import *
FUR = ((54, 128, 118), (74, 158, 138), (38, 96, 100)); BELLY = (190, 214, 170)
#        centre            radii            how many tufts  length
BODY = [((0, 2.6, 0), (2.5, 2.7, 2.0), 2100, .62), ((0, 5.9, -.1), (2.05, 1.85, 1.8), 1700, .50), ((-.95, 7.5, .1), (.55, .5, .5), 170, .34), ((.95, 7.5, .1), (.55, .5, .5), 170, .34)]
def _tuft():   # one curved lock of fur, root at 0, tip up
    V, F = [], []
    for k in range(5):
        q = k / 4; w = .20 * (1 - q) ** .7 + .004; [V.append((w * cos(a), q, w * .7 * sin(a) - .34 * q * q)) for a in np.linspace(0, 6.283, 7)[:-1]]
    for k in range(4):
        for i in range(6): a, b = k * 6 + i, k * 6 + (i + 1) % 6; F += [(a, a + 6, b), (b, a + 6, b + 6)]
    V = np.array(V, 'f4'); F = np.array(F); return mesh(V, F, vnorm(V, F))
TUFT = _tuft(); _K = {}
def ball(c, r, n, L, seed=0, cols=FUR, belly=False):
    """tufts on a ball, laid so that the fur hangs down"""
    key = (tuple(c), tuple(r), n, L, seed, belly)
    if key not in _K:
        R = np.random.default_rng(seed); i = np.arange(n) + .5; y = 1 - 2 * i / n; a = i * 2.39996 + R.normal(size=n) * .15; h = np.sqrt(1 - y * y); D = np.stack([h * np.cos(a), y, h * np.sin(a)], 1); P_ = D * r + c; N = D / np.asarray(r); N /= np.linalg.norm(N, axis=1, keepdims=True)
        up = N * .62 + np.array([0, -.62, 0]) + R.normal(size=(n, 3)) * .16; up /= np.linalg.norm(up, axis=1, keepdims=True); x = np.cross(up, N); x /= np.linalg.norm(x, axis=1, keepdims=True) + 1e-9; z = np.cross(x, up); k = L * R.uniform(.75, 1.3, n); M = np.zeros((n, 3, 4)); M[:, :, 0], M[:, :, 1], M[:, :, 2], M[:, :, 3] = x * k[:, None], up * k[:, None], z * k[:, None], P_ - N * .05
        o = np.zeros(n, IT); o['mesh'] = TUFT; o['M'] = M.reshape(n, 12); o['kind'] = KIND['fur']; o['tex'] = -1; o['ts'] = 1; o['seed'] = R.random(n) * 40; c_ = lin(np.array(cols))[R.integers(0, len(cols), n)]
        if belly: q = np.clip((D[:, 2] - .62) * 5, 0, 1)[:, None] * np.clip(1.4 - abs(D[:, 0:1]) * 2, 0, 1); c_ = c_ * (1 - q) + lin(BELLY) * q
        o['col'] = c_ * R.uniform(.8, 1.18, n)[:, None]; core = np.zeros(1, IT); core['mesh'] = prop('sph')['mesh'][0]; core['M'][0] = (T(*c) @ S(*(np.asarray(r) * .97)))[:3].ravel(); core['kind'] = KIND['cloth']; core['tex'] = -1; core['ts'] = 1; core['col'] = lin(cols[-1]) * .6; _K[key] = np.concatenate([core, o])
    return _K[key]
def horn(sc, M, k=1., col=(236, 220, 180)): [sc.add(prop('sph')['mesh'][0], M @ T(.10 * j * j * .16 * k, .30 * j * k, 0) @ S(.34 * (1 - j / 7.5) * k), 'rubber', col if j % 2 else (206, 180, 134), seed=j) for j in range(7)]
def Grumble(sc, stand, look, mood='mean', open=0., arm=0., t=0., lid=None, claws=True):
    """stand: its feet (local -z is the front, like people). look: world point the eyes watch. mood: mean | soft. arm: 0 hangs, 1 both paws up to grab"""
    br = 1 + .018 * sin(t * 2.1); B = stand @ Ry(pi) @ S(1, br, 1)                                     # Ry(pi): built looking to +z
    for i, (c, r, n, L) in enumerate(BODY): sc.bulk(xform(ball(c, r, n, L, i, belly=(i == 0)), B))
    for s in (-1, 1):                                                                                      # arms: three balls and claws, swing up with `arm`
        A_ = B @ T(s * 2.25, 4.0, .3) @ Rz(s * (.25 + .25 * arm)) @ Rx(-.35 - 1.35 * arm - .05 * sin(t * 3 + s)); [sc.bulk(xform(ball((0, -y, 0), (w, .85, w), n, .42, 10 + j), A_)) for j, (y, w, n) in enumerate(((.3, .72, 330), (1.35, .66, 330), (2.4, .80, 420)))]
        if claws: [sc.add(prop('sph')['mesh'][0], A_ @ T(x, -2.95, .30) @ Rx(-.35) @ S(.15, .50, .15), 'rubber', (240, 230, 206), seed=x) for x in (-.42, 0, .42)]
        sc.bulk(xform(ball((s * 1.15, .35, .7), (.85, .55, 1.0), 330, .36, 20), B)); horn(sc, B @ T(s * 1.35, 7.35, .1) @ Rz(-s * .55) @ (np.eye(4) if s > 0 else Ry(pi)), 1.0)
    F = B[:3, :3] @ np.array([0, 0, 1]); up = B[:3, 1]
    for s in (-1, 1): c = (B @ np.array([s * .82, 6.35, 1.62, 1]))[:3]; eye(sc, c, .62, look, lid=(.34 if mood == 'mean' else .04) if lid is None else lid, ang=.42 if mood == 'mean' else -.28, side=-s, small=(mood == 'mean'), up=up, lidcol=(44, 104, 100))
    sc.add(prop('sph')['mesh'][0], B @ T(0, 5.78, 1.98) @ S(.30, .20, .20), 'rubber', (232, 128, 110)); m = .10 + .62 * open                                      # nose, mouth, one tooth
    sc.add(prop('sph')['mesh'][0], B @ T(0, 5.18 - .25 * open, 1.72) @ S(.98, m, .34), 'eye', (70, 18, 30)); sc.box((0, 0, 0), (.42, .46, .16), 'tooth' if 'tooth' in KIND else 'eye', (250, 246, 228), None, r=.05) if False else sc.add(box(.42, .5, .16, .05), B @ T(.36, 5.26 + .05 * sin(t * 9) * (mood == 'soft'), 2.02), 'eye', (250, 246, 228))
def drape(top=2.1, w=2.3, z0=-2.6, z1=2.6, foot=.35, body=.75, t=0.):
    """a blanket lying over somebody in bed: returns a sheet mesh. x across the bed, z along it"""
    def f(u, v): x = (u - .5) * 2 * w; z = z0 + (z1 - z0) * v; h = top + body * math.exp(-(x / 1.05) ** 4) * (1 - .35 * v) + .10 * sin(x * 3.1 + z * 1.7) * .5 + .02 * sin(t * 2.2 + z); return (x, h - 1.25 * max(0, abs(x) - w * .80) ** 1.1, z)
    return sheet(46, 46, f)
