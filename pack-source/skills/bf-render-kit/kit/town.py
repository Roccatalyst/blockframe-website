"""A street outdoors in the approved look: houses, road, lawns, trees, hills, mountains, 3D clouds and a 3D sun.
The street runs along x. House fronts z = -11, garden z = -11..1, pavement z = 1.5..4.5, road z = 5..15, then the other side mirrored (fronts at z = 31, facing back).
sc = street(t)               day_lights(), look DAY   |   dusk_lights(), look DUSK   |   night_lights(), look NIGHT  (street(t, mood='dusk'))
Good camera for a talk on the pavement: C(t, (2, 4.6, 14), (0, 3.2, 1), 42)."""
from sets import *
_r = lambda s: np.random.default_rng(abs(int(s))); vary = lambda c, k, s, a=.16: tuple(np.clip(np.array(c, float) * (1 - a + 2 * a * hsh(k, s)), 0, 255))
def _tuft(n=9, h=1., seed=1):   # a handful of grass blades, both sides
    R = _r(seed); V, F = [], []
    for i in range(n):
        a = R.random() * 6.28; b = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-b[2], 0, b[0]]) * .05; o = b * R.uniform(0, .16); k = h * R.uniform(.55, 1.05); m = len(V); V += [o - s, o + s, o + b * .10 * k + (0, k * .55, 0) - s * .7, o + b * .10 * k + (0, k * .55, 0) + s * .7, o + b * .34 * k + (0, k, 0)]; f = [(m, m + 1, m + 3), (m, m + 3, m + 2), (m + 2, m + 3, m + 4)]; F += f + [q[::-1] for q in f]
    V, F = np.array(V, float), np.array(F); return mesh(V, F, np.tile((0., 1., 0.), (len(V), 1)))
TUFT = [_tuft(seed=i) for i in range(3)]; LEAF = [_tuft(7, .8, 9 + i) for i in range(2)]
def scatter(s, M, ms, kind, cols, R, k=(.7, 1.2), tilt=.25, up=None, flags=0):   # M: points (n, 3)
    n = len(M); a = np.zeros(n, IT); y = np.tile((0., 1., 0.), (n, 1)) if up is None else np.asarray(up, float); y = y + R.normal(size=(n, 3)) * tilt; y /= np.linalg.norm(y, axis=1, keepdims=True); q = R.normal(size=(n, 3)); x = np.cross(q, y); x /= np.linalg.norm(x, axis=1, keepdims=True) + 1e-9; z = np.cross(x, y); w = R.uniform(*k, n); m = np.zeros((n, 3, 4)); m[:, :, 0], m[:, :, 1], m[:, :, 2], m[:, :, 3] = x * w[:, None], y * w[:, None], z * w[:, None], M; a['M'] = m.reshape(n, 12); a['mesh'] = np.array(ms)[R.integers(0, len(ms), n)]; c = lin(np.array(cols, float))[R.integers(0, len(cols), n)]; a['col'] = c * R.uniform(.8, 1.15, n)[:, None]; a['kind'] = KIND[kind]; a['tex'] = -1; a['ts'] = 1; a['seed'] = R.random(n) * 50; a['flags'] = flags; s.bulk(a)
def _pane(warm):
    s, g = art.cv(256, 320); G = art.cairo.LinearGradient(0, 0, 0, 320); a, b = (((255, 214, 130), (255, 170, 84)) if warm else ((176, 214, 240), (226, 240, 248))); G.add_color_stop_rgb(0, *[q / 255 for q in a]); G.add_color_stop_rgb(1, *[q / 255 for q in b]); g.set_source(G); g.paint()
    if not warm: g.move_to(0, 200); g.line_to(256, 60); g.line_to(256, 110); g.line_to(0, 250); g.close_path(); art.C(g, (255, 255, 255), .5); g.fill()
    for sx in (0, 1):
        g.save(); g.translate(256 * sx, 0); g.scale(-1 if sx else 1, 1); g.move_to(0, 0); g.line_to(112, 0); g.curve_to(100, 120, 70, 200, 34, 320); g.line_to(0, 320); g.close_path(); art.C(g, (250, 240, 226) if not warm else (232, 120, 84)); g.fill(); g.set_line_width(4); art.C(g, (190, 170, 150) if not warm else (170, 70, 50), .6); [(g.move_to(18 + 24 * i, 0), g.curve_to(16 + 22 * i, 120, 10 + 14 * i, 220, 6 + 8 * i, 320), g.stroke()) for i in range(4)]; g.restore()
    return texu(art.out(s))
def _sky(mood):
    top, mid, low = dict(day=((28, 104, 226), (84, 164, 246), (186, 224, 250)), dusk=((74, 84, 168), (228, 140, 142), (255, 204, 134)), night=((12, 18, 52), (28, 42, 100), (62, 80, 148)))[mood]; s, g = art.cv(1024, 512); G = art.cairo.LinearGradient(0, 0, 0, 512); [G.add_color_stop_rgb(p, *[q / 255 for q in c]) for p, c in ((0, top), (.55, mid), (.86, low), (1, low))]; g.set_source(G); g.paint(); R = random.Random(4)
    if mood == 'night': [(g.arc(R.random() * 1024, R.random() ** 1.3 * 430, R.choice((.8, 1.1, 1.8)), 0, 7), art.C(g, (255, 255, 240), R.uniform(.4, 1)), g.fill()) for _ in range(420)]
    return texu(art.out(s))
def _rock():   # rock with a ragged snow line
    s, g = art.cv(512, 512); [(g.rectangle(0, 8 * i, 512, 9), art.C(g, tuple(np.array((104, 118, 150)) * (.86 + .26 * hsh(i, 1)))), g.fill()) for i in range(64)]; R = random.Random(6); x = 0; g.move_to(0, 0)
    while x < 512: g.line_to(x, 150 + R.uniform(-50, 50)); x += R.uniform(8, 22)
    g.line_to(512, 170); g.line_to(512, 0); g.close_path(); art.C(g, (248, 251, 255)); g.fill(); return texu(art.out(s))
_hz = _rock()
def _range(nx=150, nz=20):   # a mountain range with sharp facets, far behind the hills
    x, w = np.linspace(-430, 430, nx), np.linspace(0, 1, nz); X, W = np.meshgrid(x, w); f = lambda q, k, a: 1 - np.abs(np.sin(q * k + a) * .6 + np.sin(q * k * 2.17 + a * 3) * .4); pk = 44 + 72 * f(x, .021, 1.) ** 1.5 + 22 * f(x, .067, 2.); R = _r(12); Y = pk[None] * np.sin(W * math.pi * .5) ** 1.25 * (1 + .20 * R.normal(size=X.shape) * W * (1 - W) * 2.2) + 7 * np.sin(X * .11 + W * 9) * W * (1 - W); V = np.stack([X + 5 * R.normal(size=X.shape) * (1 - W), Y - 4, -200 - 70 * W + 7 * R.normal(size=X.shape)], -1).reshape(-1, 3); i = (np.arange(nz - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); F = np.concatenate([np.stack([i, i + 1, i + nx + 1], 1), np.stack([i, i + nx + 1, i + nx], 1)]); uv = np.stack([V[:, 0] / 90, np.clip(1 - V[:, 1] / 118, 0, .999)], 1); P_, F2, N = flat(V, F); return mesh(P_, F2, N, None, uv[F].reshape(-1, 2))
RANGE = _range()
DOME = sheet(49, 17, lambda u, v: (-420 * math.cos(u * 2 * math.pi) * math.cos((1 - v) * 1.5), -20 + 400 * math.sin((1 - v) * 1.5), 420 * math.sin(u * 2 * math.pi) * math.cos((1 - v) * 1.5)))
def glow(sc, m, M, tex, k, **q): return sc.add(m, M, 'flat', (39, 39, 39), tex=tex, flags=UVTEX | NOSHADOW | NOGI, par=(k * 49, 0, 0, 0), **q)   # a picture that shines by itself and takes no light
SKY, PANE = {}, {}
def house(sc, x, zf, w=15., d=12., H=10., wall=(236, 200, 122), trim=(248, 244, 234), roof=(170, 78, 66), door=(48, 118, 150), shut=(70, 130, 120), seed=0, back=False, mood='day', two=False):
    s = Scene(); H = H + (7.2 if two else 0); n = int(round((H - .8) / .8)); s.box((0, .4, -d / 2), (w + .5, .8, d + .5), 'stone', (158, 152, 146))
    for i in range(n): s.box((0, 1.2 + .8 * i, -d / 2), (w, .79, d), 'paint', vary(wall, i, seed, .07), r=.07, seed=i + seed)
    for a in (-1, 1): [s.box((a * (w / 2 - .15), .8 + (H - .8) / 2, b), (.7, H - .8, .7), 'paint', trim) for b in (-.18, -d + .18)]
    rise = d * .36; m = int(rise / .8); [s.box((0, H + .4 + .8 * j, -d / 2), (w, .79, d * (1 - (j + .55) / (m + .6))), 'paint', vary(wall, j + 40, seed, .07), r=.07) for j in range(m)]
    an = math.atan2(rise + .5, d / 2 + 1.1); Ls = math.hypot(rise + .5, d / 2 + 1.1); nr = int(Ls / 1.05)
    for sg in (1, -1):
        for k in range(nr + 1):
            f = (k + .4) / nr; y, z = H - .30 + (rise + .75) * f, -d / 2 + sg * (d / 2 + 1.1) * (1 - f); px = -w / 2 - 1.1; j = 0
            while px < w / 2 + 1.05: q = min(1.3 + 1.0 * hsh(k, j, seed), w / 2 + 1.1 - px); s.box((px + q / 2, y + .03 * hsh(j, k), z), (max(.2, round(q - .03, 1)), .22, 1.36), 'wood', vary(roof, k * 7 + j, seed + 3, .20), Rx(sg * (an + .07)), r=.05, seed=j + k * 3.1, ts=(.6, .6, .6)); px += q; j += 1
        s.box((0, H - .42, -d / 2 + sg * (d / 2 + 1.28)), (w + 2.3, .5, .26), 'paint', trim)
    s.box((0, H + rise + .46, -d / 2), (w + 2.3, .34, .7), 'wood', vary(roof, 1, 2, .3)); s.box((w * .28, H + rise * .9, -d * .62), (1.9, 4.6, 1.9), 'stone', (176, 92, 76), ts=(1.6, 1.6, 1.6)); s.box((w * .28, H + rise * .9 + 2.4, -d * .62), (2.3, .5, 2.3), 'stone', (120, 116, 116))
    def win(cx, cy, ww=2.9, hh=3.5, box_=True):
        s.box((cx, cy, .06), (ww + .7, hh + .7, .36), 'paint', trim); glow(s, QUAD, T(cx, cy, .28) @ S(ww, hh, 1), PANE.setdefault(mood != 'day', _pane(mood != 'day') if (mood != 'day') not in PANE else 0), .62 if mood == 'day' else 1.5); s.box((cx, cy, .30), (.14, hh, .10), 'paint', trim); s.box((cx, cy + .2, .30), (ww, .14, .10), 'paint', trim); s.box((cx, cy - hh / 2 - .42, .34), (ww + 1.1, .26, .7), 'paint', trim)
        for a in (-1, 1): X = cx + a * (ww / 2 + .95); s.box((X, cy, .10), (1.0, hh + .5, .22), 'paint', shut); [s.box((X, cy - hh / 2 + .3 + .55 * i, .23), (.74, .16, .08), 'paint', vary(shut, i, 1, .12)) for i in range(int(hh / .55) + 1)]
        if box_:
            s.box((cx, cy - hh / 2 - .75, .62), (ww + .5, .62, .74), 'wood', (140, 88, 54)); R = _r(int(seed * 7 + cx * 10 + cy)); p = np.stack([cx + R.uniform(-ww / 2, ww / 2, 26), np.full(26, cy - hh / 2 - .5), .62 + R.uniform(-.25, .3, 26)], 1); scatter(s, p, LEAF, 'carpet', [(70, 150, 66), (96, 172, 72)], R, (.6, .95), .5)
            for q in range(9): c = ((250, 90, 110), (255, 214, 90), (250, 250, 250), (180, 120, 240))[(q + int(seed)) % 4]; s.add(prop('sph')['mesh'][0], T(cx + R.uniform(-ww / 2, ww / 2), cy - hh / 2 + R.uniform(-.25, .10), .72 + R.uniform(-.1, .3)) @ S(.15), 'cloth', c)
    dx = -w * .02 if seed % 2 else w * .02; [win(a * w * .32, 5.6) for a in (-1, 1)]
    if two: [win(a * w * .32, 13.0, 2.9, 3.3, False) for a in (-1, 0, 1)]
    s.box((dx, 4.55, .08), (4.4, 7.9, .5), 'paint', trim); s.box((dx, 4.4, .30), (3.5, 7.2, .30), 'paint', door); [s.box((dx + a * .80, y, .47), (1.15, h_, .10), 'paint', vary(door, a, y, .12), r=.05) for a in (-1, 1) for y, h_ in ((2.6, 2.6), (6.0, 2.9))]; s.add(prop('sph')['mesh'][0], T(dx + 1.42, 4.3, .62) @ S(.17), 'gold', (244, 204, 96))
    s.box((dx, .42, 1.5), (5.6, .84, 3.2), 'stone', (176, 170, 162)); s.box((dx, .20, 3.6), (4.6, .42, 1.3), 'stone', (166, 160, 154)); [s.box((dx + a * 2.45, 4.8, 2.6), (.42, 8.0, .42), 'paint', trim) for a in (-1, 1)]; s.box((dx, 9.0, 1.5), (6.2, .42, 3.6), 'paint', trim)
    for k in range(4): [s.box((dx - 2.6 + 1.31 * j, 9.34 + .173 * k, 3.3 - .95 * k), (1.26, .18, 1.2), 'wood', vary(roof, k * 9 + j, seed + 5, .2), Rx(.18), r=.05, seed=j + k) for j in range(5)]
    s.box((dx + 2.35, 6.6, .45), (.30, .55, .42), 'metal', (54, 54, 62)); s.add(prop('sph')['mesh'][0], T(dx + 2.35, 6.2, .72) @ S(.26, .34, .26), 'flat', (255, 224, 160), par=(1.2 if mood == 'day' else 4., 0, 0, 0), flags=NOSHADOW | NOGI); s.box((dx, .87, 2.2), (2.6, .08, 1.3), 'carpet', (176, 92, 62))
    sc.bulk(xform(np.concatenate(s.b), T(x, 0, zf) @ (Ry(math.pi) if back else np.eye(4))))
def tree(sc, x, z, k=1., seed=0, cols=((66, 142, 58), (92, 170, 66), (50, 120, 54)), y=0., leaves=900):
    R = _r(seed + 50); s = Scene(); s.box((0, 2.9, 0), (1.05, 6.4, 1.05), 'wood', (122, 80, 52), Ry(.3), r=.12); [s.box((a * .55, .3, b * .5), (.7, .8, .7), 'wood', (112, 72, 46), Ry(a * b)) for a, b in ((-1, 1), (1, .4), (.2, -1))]; s.box((1.0, 5.0, .1), (.45, 2.4, .45), 'wood', (122, 80, 52), Rz(-.8)); P, U = [], []
    for i, (a, b, c, q) in enumerate(((0, 8.4, 0, 5.4), (-2.3, 7.0, .5, 3.6), (2.4, 7.3, -.3, 3.8), (.4, 6.6, 1.9, 3.4), (-.3, 6.9, -2.0, 3.6), (.3, 11.2, .1, 3.6), (-1.5, 9.8, .9, 2.8), (1.6, 10.0, .6, 2.9))):
        c_ = np.array([a, b, c]) + R.normal(size=3) * .25; q = q * R.uniform(.9, 1.1); s.box(c_, (round(q, 1), round(q * .80, 1), round(q, 1)), 'carpet', tuple(np.array(vary(cols[i % len(cols)], i, seed, .10)) * .86), Ry(R.uniform(-.5, .5)), r=.55, seed=i); m = leaves // 8; d = R.normal(size=(m, 3)); d /= np.abs(d).max(1, keepdims=True); P.append(c_ + d * np.array([q, q * .8, q]) * .47); U.append(d)
    scatter(s, np.concatenate(P), LEAF, 'carpet', cols, R, (.55, 1.05), .55, np.concatenate(U)); sc.bulk(xform(np.concatenate(s.b), T(x, y, z) @ Ry(seed * 1.3) @ S(k)))
def bush(sc, x, z, k=1., seed=0, flowers=((250, 100, 130), (255, 255, 255), (255, 214, 90))):
    R = _r(seed + 9); s = Scene(); g = ((66, 142, 62), (88, 164, 68)); [s.box((a, .75 * q, b), (1.9 * q, 1.5 * q, 1.8 * q), 'carpet', vary(g[i % 2], i, seed, .1), Ry(i * .7), r=.42) for i, (a, b, q) in enumerate(((0, 0, 1.1), (-1.1, .2, .85), (1.1, .1, .9)))]; p = np.stack([R.uniform(-1.9, 1.9, 60), R.uniform(.5, 1.65, 60), R.uniform(-.6, 1.05, 60)], 1); scatter(s, p, LEAF, 'carpet', g, R, (.5, .8), .8)
    for i in range(12): s.add(prop('sph')['mesh'][0], T(R.uniform(-1.8, 1.8), R.uniform(.7, 1.7), R.uniform(.75, 1.05)) @ S(.14), 'cloth', flowers[i % len(flowers)])
    sc.bulk(xform(np.concatenate(s.b), T(x, 0, z) @ S(k)))
def fence(sc, x0, x1, z, col=(250, 248, 240)):
    n = int(abs(x1 - x0) / .82)
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; sc.box((x, 1.12, z), (.46, 2.1, .14), 'paint', vary(col, i, z, .05), Rz(.02 * (hsh(i, 2) - .5)), r=.05, seed=i); sc.box((x, 2.22, z), (.33, .33, .13), 'paint', col, Rz(.785), r=.03)
    [sc.box(((x0 + x1) / 2, y, z - .14), (abs(x1 - x0) + .4, .26, .12), 'paint', col) for y in (.65, 1.6)]
def lamp_post(sc, x, z, on=0.):
    sc.box((x, .35, z), (.9, .7, .9), 'metal', (52, 60, 70)); sc.box((x, 5.6, z), (.28, 10.4, .28), 'metal', (58, 66, 78)); sc.box((x, 10.7, z), (1.5, .24, 1.5), 'metal', (52, 60, 70)); sc.box((x, 10.0, z), (.95, 1.2, .95), 'flat', (255, 232, 180), r=.2, par=(.5 + 3.4 * on, 0, 0, 0), flags=NOSHADOW | NOGI); sc.box((x, 9.35, z), (1.1, .16, 1.1), 'metal', (52, 60, 70))
def mailbox(sc, M, col=(214, 56, 52), jaw=0.):   # M = where it stands; jaw 0..1 opens the lid (it can bite)
    [sc.add(box(*b, .1), M @ T(*a), k, c) for a, b, k, c in (((0, 1.4, 0), (.34, 2.8, .34), 'wood', (140, 94, 60)), ((0, 3.2, .1), (1.15, 1.15, 1.9), 'plastic', col), ((0, 3.2, 1.03), (.86, .86, .08), 'flat', (34, 14, 18)), ((.64, 3.55, .2), (.08, .75, .22), 'plastic', (255, 214, 70)))]; J = M @ T(0, 2.68, 1.08) @ Rx(1.75 * jaw); sc.add(box(1.02, 1.02, .10, .05), J @ T(0, .52, 0), 'plastic', vary(col, 1, 1, .2)); sc.add(box(.3, .12, .10, .03), J @ T(0, .74, .08), 'metal', (230, 230, 236))
STY = [dict(wall=(240, 204, 124), roof=(172, 80, 66), door=(48, 118, 150), shut=(66, 126, 146)), dict(wall=(150, 196, 214), roof=(84, 92, 116), door=(226, 92, 70), shut=(250, 246, 236), two=True), dict(wall=(240, 168, 150), roof=(112, 76, 66), door=(70, 140, 100), shut=(120, 72, 72)), dict(wall=(176, 206, 150), roof=(146, 96, 62), door=(240, 180, 60), shut=(84, 110, 74), two=True), dict(wall=(246, 238, 220), roof=(66, 104, 126), door=(196, 60, 66), shut=(66, 104, 126)), dict(wall=(196, 172, 220), roof=(98, 80, 120), door=(250, 214, 90), shut=(250, 246, 240))]
def street_static(mood='day'):
    if ('street', mood) in CACHE: return CACHE[('street', mood)]
    s = Scene(); R = _r(3); s.box((0, -.55, -30), (420, 1., 64), 'carpet', (92, 160, 66)); s.box((0, -.55, 50), (420, 1., 66), 'carpet', (92, 160, 66)); g = [(98, 172, 66), (118, 188, 76), (80, 152, 62)]
    path = lambda x, z: (np.abs((np.asarray(x) + 11) % 22 - 11) < 2.1) & (np.asarray(z) < 2)
    for z0, z1, n in ((-10.5, .9, 9000), (19.4, 30, 2200)): p = np.stack([R.uniform(-52, 52, n) * R.uniform(.35, 1, n), np.full(n, -.07), R.uniform(z0, z1, n)], 1); p = p[~path(p[:, 0], p[:, 2])]; scatter(s, p, TUFT, 'carpet', g, R, (.28, .62), .28)
    for i in range(130):
        x, z = R.uniform(-46, 46), R.uniform(-9.5, .4)
        if path(x, z): continue
        c = ((255, 255, 255), (255, 214, 80), (250, 130, 160), (180, 140, 250))[i % 4]; s.add(prop('sph')['mesh'][0], T(x, .46, z) @ S(.13, .09, .13), 'cloth', c); s.box((x, .20, z), (.05, .5, .05), 'carpet', (84, 150, 62), r=.01)
    for zc, z in ((3., 1), (17., 1)):   # pavements, slab by slab
        s.box((0, -.12, zc), (420, .2, 3.6), 'stone', (96, 90, 84), r=.02)
        for i in range(-36, 36): s.box((i * 3. + 1.5, -.02, zc), (2.94, .24, 3.05), 'stone', vary((196, 190, 182), i, zc, .07), r=.05, seed=i, ts=(.6, .6, .6))
    for z in (4.8, 15.2): [s.box((i * 4., -.04, z), (3.95, .30, .55), 'stone', vary((214, 210, 204), i, z, .06), r=.08, seed=i) for i in range(-30, 30)]
    for i in range(-9, 9): s.box((i * 12. + 6, -.30, 10), (11.97, .34, 10.2), 'stone', vary((74, 76, 88), i, 5, .06), r=.03, seed=i * 3, ts=(7, 7, 7))
    [s.box((i * 6.5, -.115, 10), (3.2, .03, .42), 'paint', (250, 236, 190), r=.01, seed=i) for i in range(-16, 17)]; s.box((9.2, -.115, 12.3), (1.9, .05, 1.9), 'metal', (70, 72, 80), Ry(.4), r=.02)
    for i, x in enumerate((-66, -44, -22, 0, 22, 44, 66)): house(s, x, -11, seed=i, mood=mood, **STY[(i + 3) % 6]); house(s, x + 9, 31, seed=i + 7, back=True, mood=mood, **STY[(i + 1) % 6]); s.box((x + (-.3 if i % 2 else .3), -.02, -3.2), (3.4, .20, 8.6), 'stone', (186, 178, 168), r=.05, ts=(.8, .8, .8))
    for i, x in enumerate((-55, -33, -11, 11, 33, 55)): tree(s, x, -8.6, .95 + .15 * hsh(i, 4), i); tree(s, x + 9, 27.5, 1.05, i + 9); fence(s, x - 7.0, x - 1.6, .9) if i % 2 else fence(s, x + 1.6, x + 7.0, .9)
    for i, x in enumerate((-50, -39, -28, -17, -6.2, 6.2, 17, 28, 39, 50)): bush(s, x, -9.4, .9 + .2 * hsh(i, 1), i)
    for x in (-40, -14.5, 14.5, 40): lamp_post(s, x, 4.0, mood != 'day'); lamp_post(s, x + 13, 16.2, mood != 'day')
    [mailbox(s, T(x, 0, .6), c) for x, c in ((-26, (60, 120, 210)), (3.6, (214, 56, 52)), (26, (250, 190, 50)))]
    far = lambda x: 5 + 4 * math.sin(x * .035) + 3 * math.sin(x * .083 + 1)   # hills with trees, then mountains with snow
    for z, h, c in ((-44, 7, (96, 160, 74)), (-78, 15, (92, 148, 92)), (-118, 24, (100, 146, 118))):
        s.add(sheet(90, 9, lambda u, v: ((u - .5) * 520, (h + far((u - .5) * 520 + z) * h / 9) * math.sin((1 - v) * 1.5) - 2, z - (1 - v) * 26 + 8)), np.eye(4), 'carpet', c, ts=(.4, .4, .4)); [tree(s, x, z + 5 * hsh(i, z) - 8, .9 + .6 * hsh(i, 5, z), i, ((78, 146, 72), (92, 160, 80)) if z > -60 else ((84, 140, 90), (96, 152, 100)), y=(h + far(x + z) * h / 9) * (.45 + .3 * hsh(i, 8)) - 2, leaves=0) for i, x in enumerate(np.linspace(-150, 150, 26) + 9 * hsh(z, 2))]
    s.add(RANGE, np.eye(4), 'stone', (226, 232, 250), tex=_hz, flags=UVTEX, ts=(.25, .25, .25), par=(.10, 0, 1, 1))
    CACHE[('street', mood)] = np.concatenate(s.b); return CACHE[('street', mood)]
CLOUDS = [(-150, 92, -190, 1.5), (-60, 118, -220, 1.9), (40, 96, -190, 1.3), (120, 124, -215, 1.8), (-105, 70, -150, .9), (88, 74, -160, 1.0), (0, 150, -200, 1.6), (-190, 120, -120, 1.7), (190, 112, -110, 1.6)]
def sky(sc, t=0., mood='day', sun=(118, 150, -330)):
    """dome, a round 3D sun (moon at night) and blocky 3D clouds that drift"""
    glow(sc, DOME, np.eye(4), SKY.setdefault(mood, _sky(mood) if mood not in SKY else 0), dict(day=.92, dusk=.95, night=.8)[mood]); c, k, r = dict(day=((255, 214, 84), 1.9, 17), dusk=((255, 206, 120), 4.4, 23), night=((250, 246, 224), 1.5, 14))[mood]; sph = prop('sph')['mesh'][0]; sc.add(sph, T(*sun) @ S(r), 'flat', c, par=(k, 0, 0, 0), flags=NOSHADOW | NOGI)
    base = dict(day=((255, 255, 255), .34), dusk=((255, 206, 190), .22), night=((96, 112, 170), .10))[mood]
    for i, (x, y, z, k) in enumerate(CLOUDS):
        x = (x + t * 1.6 + 230) % 460 - 230
        for a, b, w, h in ((0, 0, 30, 11), (-15, -1.5, 20, 8), (16, -1, 22, 8.5), (-5, 5.5, 16, 9), (8, 5, 13, 8), (-24, -3, 11, 5), (26, -3, 12, 5)): sc.box((x + a * k, y + b * k, z + 4 * hsh(i, a)), (round(w * k, 1), round(h * k, 1), round(w * k * .6, 1)), 'cloth', base[0], r=2.6 * k, par=(base[1], 0, 0, 0), flags=NOSHADOW, ts=(.08, .08, .08), seed=i + a)
def street(t=0., mood='day', **k): sc = Scene(); sc.bulk(street_static(mood)); sky(sc, t, mood, **k); return sc
def day_lights(k=1., extra=()): return [light('sun', (-.58, .70, .52), (255, 230, 188), 2.15 * k, .006), *extra]
DAY = dict(amb=((92, 146, 240), (150, 184, 230), (84, 92, 62)), ak=.50, fill=((255, 246, 232), .06), bounce=((226, 236, 196), .05), fog=((168, 206, 250), .0007, 4, .010, .60), expo=.90, sat=1.16)
def dusk_lights(k=1., extra=()): return [light('sun', (-.80, .36, .46), (255, 184, 112), 2.6 * k, .008), light('point', (14.5, 9.6, 4.0), (255, 206, 130), 26, .3, soft=1), light('point', (-14.5, 9.6, 4.0), (255, 206, 130), 26, .3, soft=1), *extra]
DUSK = dict(amb=((92, 92, 176), (206, 142, 146), (70, 60, 62)), ak=.52, fill=((255, 226, 208), .07), bounce=((255, 206, 180), .05), fog=((236, 164, 140), .0014, 4, .010, .55), expo=1.02, sat=1.10)
def night_lights(k=1., extra=()): return [light('sun', (-.40, .72, .56), (132, 164, 255), .82 * k, .008), light('point', (14.5, 9.6, 4.6), (255, 200, 120), 120, .3, soft=1), light('point', (-14.5, 9.6, 4.6), (255, 200, 120), 120, .3, soft=1), light('point', (0, 6.6, -8.4), (255, 190, 110), 26, .25, soft=.8), *extra]
NIGHT = dict(amb=((26, 38, 92), (52, 64, 124), (18, 20, 34)), ak=.62, fill=((210, 220, 255), .05), bounce=((150, 170, 230), .05), fog=((44, 56, 118), .0016, 4, .010, .5), expo=1.14, sat=1.08)
