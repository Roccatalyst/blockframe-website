"""Builds blocky town people as detailed meshes (needs Blender's Python module: pip install bpy). Used by make.py.
Limb space: y up, face towards -z, torso 2 x 2 x 1. build_actor(name, spec, 1.0) returns the parts of one person.
spec: skin, top (hoodie puffer sweater cardigan chef coat jacket), tc top colour, trim, under, btn, emblem (star|heart, colour, size), scarf (c1, c2), pearls,
      bot (jeans jogger slack tights), bc colour, stripe, skirt, shoe (sneaker|boot|shoe|slipper, colour, second colour),
      hair (messy swoop bun long pony granny afro crop bob spiky, colour), muffs (headphones), glasses, stache, earring, bow, beanie, pom, party (c1, c2)"""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Matrix, Vector, noise
def shade(c, k): return tuple(max(0, min(255, v * k)) for v in c[:3])
# ---------------------------------------------------------------- geometry
EDGE = .36
class Geo:
    def __init__(self): self.v, self.f, self.n = [], [], 0
    def add(self, v, f): v = np.asarray(v, float).reshape(-1, 3); self.v.append(v); self.f += [tuple(i + self.n for i in q) for q in f]; self.n += len(v); return self
    def mesh(self, name, voxel=0, smooth=0, cv=True, flat=False):
        me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(self.v).tolist(), [], self.f); me.update()
        if voxel:
            o = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(o); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel
            if smooth: s = o.modifiers.new('s', 'SMOOTH'); s.iterations = smooth; s.factor = .5
            dg = bpy.context.evaluated_depsgraph_get(); dg.update(); n = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); me = n
        bm = bmesh.new(); bm.from_mesh(me)
        if not voxel: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        if cv:
            vals = [0.0] * len(bm.verts)
            for i, q in enumerate(bm.verts):
                if q.link_edges:
                    d = Vector(); L = 0
                    for e in q.link_edges: w = e.other_vert(q).co - q.co; d += w; L += w.length
                    vals[i] = max(-1, min(1, -d.dot(q.normal) / max(L, 1e-6) * 1.6))
        bm.to_mesh(me); bm.free()
        if cv: me.attributes.new('cv', 'FLOAT', 'POINT').data.foreach_set('value', vals)
        me.polygons.foreach_set('use_smooth', [not flat] * len(me.polygons)); me.materials.clear(); me.materials.append(None); me.update(); return me
def rbox(h, r=.12, n=6, k=3, at=(0, 0, 0), fn=None):
    """rounded box from half sizes with an even grid on every face"""
    r = min(r * EDGE if min(h) > .15 else r * .6, min(h) * .98); ax = []
    for i in range(3): e = [h[i] - r + r * math.tan(math.pi / 4 * j / k) for j in range(1, k + 1)]; ax.append([-q for q in e[::-1]] + list(np.linspace(-(h[i] - r), h[i] - r, max(2, n if h[i] > .2 else 2))) + e)
    idx, v, f = {}, [], []; inn = [h[i] - r for i in range(3)]
    def vid(p):
        key = tuple(round(q, 5) for q in p)
        if key not in idx:
            c = [max(-inn[i], min(inn[i], p[i])) for i in range(3)]; d = Vector([p[i] - c[i] for i in range(3)]); d.normalize(); q = Vector(c) + d * r
            if fn: q = Vector(fn(q, d))
            idx[key] = len(v); v.append((q.x + at[0], q.y + at[1], q.z + at[2]))
        return idx[key]
    for a in range(3):
        u, w = [i for i in range(3) if i != a]
        for s in (-1, 1):
            for i in range(len(ax[u]) - 1):
                for j in range(len(ax[w]) - 1):
                    q = []
                    for du, dw in ((0, 0), (1, 0), (1, 1), (0, 1)): p = [0, 0, 0]; p[a] = s * h[a]; p[u] = ax[u][i + du]; p[w] = ax[w][j + dw]; q.append(vid(p))
                    f.append(q)
    return v, f
def sweep(path, rad, seg=10, up=(0, 1, 0), closed=False, flat=1.0):
    """tube along points; rad(t) -> radius, flat squashes it along the surface normal 'up'"""
    P = [Vector(p) for p in path]; n = len(P); v, f = [], []
    for i, p in enumerate(P):
        t = (P[(i + 1) % n] - P[i - 1]) if closed else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); t.normalize(); U = Vector(up(i / max(n - 1, 1), p)) if callable(up) else Vector(up)
        s = t.cross(U); s = s.normalized() if s.length > 1e-4 else t.orthogonal().normalized(); q = s.cross(t).normalized(); r = rad(i / max(n - 1, 1)) if callable(rad) else rad
        for j in range(seg): a = 2 * math.pi * j / seg; v.append(tuple(p + s * math.cos(a) * r + q * math.sin(a) * r * flat))
    for i in range(n if closed else n - 1):
        for j in range(seg): a, b = i * seg, ((i + 1) % n) * seg; f.append((a + j, a + (j + 1) % seg, b + (j + 1) % seg, b + j))
    if not closed: f += [tuple(range(seg))[::-1], tuple((n - 1) * seg + j for j in range(seg))]
    return v, f
def bez(a, b, c, d, n=10):
    a, b, c, d = [Vector(q) for q in (a, b, c, d)]; return [a * (1 - t) ** 3 + b * 3 * t * (1 - t) ** 2 + c * 3 * t * t * (1 - t) + d * t ** 3 for t in [i / (n - 1) for i in range(n)]]
def ring_path(hx, hz, r, n=8, y=0):
    p = []
    for cx, cz, a0 in ((hx - r, hz - r, 0), (-hx + r, hz - r, 90), (-hx + r, -hz + r, 180), (hx - r, -hz + r, 270)):
        for i in range(n + 1): a = math.radians(a0 + 90 * i / n); p.append((cx + r * math.cos(a), y, cz + r * math.sin(a)))
    return p
def dense(p, step):
    out = []
    for i in range(len(p)):
        a, b = Vector(p[i]), Vector(p[(i + 1) % len(p)]); m = max(1, round((b - a).length / step))
        out += [tuple(a.lerp(b, j / m)) for j in range(m)]
    return out
def rib(hx, hz, y0, y1, r=.12, amp=.022, step=.028, puff=.02):
    """ribbed cuff or hem: closed band with vertical ridges"""
    p = dense(ring_path(hx, hz, r), step); n = len(p) // 2 * 2; p = p[:n]; v, f = [], []; prof = [(0, -.05), (.12, .0), (.5, 1), (.88, .0), (1, -.05)]
    for i, (x, _, z) in enumerate(p):
        a, b = Vector(p[i - 1]), Vector(p[(i + 1) % n]); t = (b - a).normalized(); nn = Vector((t.z, 0, -t.x)); o = amp if i % 2 else 0
        for u, k in prof: q = Vector((x, y0 + (y1 - y0) * u, z)) + nn * (o + puff * k); v.append(tuple(q))
    m = len(prof)
    for i in range(n):
        for j in range(m - 1): a, b = i * m, ((i + 1) % n) * m; f.append((a + j, a + j + 1, b + j + 1, b + j))
    f += [tuple(i * m for i in range(n)), tuple(i * m + m - 1 for i in range(n))[::-1]]
    return v, f
def star_xy(n=5, r=1, q=.45): return [(math.sin(i * math.pi / n) * (r if i % 2 == 0 else r * q), math.cos(i * math.pi / n) * (r if i % 2 == 0 else r * q)) for i in range(2 * n)]
def heart_xy():
    return [((16 * math.sin(t) ** 3) / 17, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2) / 17) for t in [i / 36 * 2 * math.pi for i in range(36)]]
def plate(xy, k, z, d, at=(0, 0)):
    """raised emblem facing -z with a bevelled rim"""
    n = len(xy); v = []; mx, my = sum(x for x, y in xy) / n, sum(y for x, y in xy) / n
    for s, zz in ((1, z), (1, z - d * .6), (.93, z - d)): v += [(at[0] + (mx + (x - mx) * s) * k, at[1] + (my + (y - my) * s) * k, zz) for x, y in xy]
    f = [(i + l * n, (i + 1) % n + l * n, (i + 1) % n + (l + 1) * n, i + (l + 1) * n) for l in (0, 1) for i in range(n)]; v.append((at[0] + mx * k, at[1] + my * k, z - d)); f += [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
    return v, f
def ball(c, r, sub=2, amp=0, fr=3, sd=0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); r = r if isinstance(r, (tuple, list)) else (r, r, r)
    v = []
    for q in bm.verts: k = 1 + (amp * noise.noise(q.co * fr + Vector((sd * 3.1, sd * 1.7, sd))) if amp else 0); v.append((c[0] + q.co.x * r[0] * k, c[1] + q.co.y * r[1] * k, c[2] + q.co.z * r[2] * k))
    f = [tuple(w.index for w in p.verts) for p in bm.faces]; bm.free(); return v, f
def torus(c, R, r, normal=(0, 0, 1), n=24, seg=8, arc=(0, 360), sq=(1, 1)):
    N = Vector(normal).normalized(); U = N.orthogonal().normalized(); U = Vector((1, 0, 0)) if abs(N.z) > .9 or abs(N.y) > .9 else U; V = N.cross(U); full = arc[1] - arc[0] >= 360; m = n if full else n + 1
    p = [Vector(c) + U * math.cos(a) * R * sq[0] + V * math.sin(a) * R * sq[1] for a in [math.radians(arc[0] + (arc[1] - arc[0]) * i / n) for i in range(m)]]
    return sweep(p, r, seg, up=tuple(N), closed=full)

# ---------------------------------------------------------------- hair
def surf(phi, th, off=0.0, R=.665, H=.67, p=5.0):
    """point on the rounded head; phi 0 = front (-z), +90 = +x; th from the crown"""
    st, ct = math.sin(th), math.cos(th); k = ((abs(st) / R) ** p + (abs(ct) / H) ** p) ** (-1 / p) + off
    return Vector((math.sin(phi) * st * k, ct * k, -math.cos(phi) * st * k))
def out(p): d = Vector(p); return d.normalized() if d.length > 1e-6 else Vector((0, 1, 0))
def strand(g, ph0, th0, ph1, th1, w, off=.05, lift=0, tip=.12, th_=.72, n=11, curl=0):
    w *= 1.06; tip = max(tip, .16)
    P = []
    for i in range(n): t = i / (n - 1); e = t * t * (3 - 2 * t); P.append(surf(ph0 + (ph1 - ph0) * e + curl * math.sin(t * 6), th0 + (th1 - th0) * t, off * (1 - .3 * t) + lift * t ** 3))
    g.add(*sweep(P, lambda t: w * (tip + (1 - tip) * (math.sin(min(1, t * 1.9 + .25) * math.pi / 2) if t < .4 else (1 - ((t - .4) / .6) ** 1.8))) + .008, 8, up=lambda t, p: out(p), flat=th_))
def cap(g, front=52, side=88, back=112, off=.03):
    """skull cap that stops at the hairline"""
    v, f = [], []; n, m = 40, 14
    for i in range(n):
        ph = 2 * math.pi * i / n; c = math.cos(ph); lim = side + (front - side) * max(0, c) ** .8 + (back - side) * max(0, -c) ** .8
        for j in range(m + 1): v.append(tuple(surf(ph, math.radians(lim) * j / m, off)))
        for j in range(m, -1, -1): v.append(tuple(surf(ph, math.radians(lim) * j / m, -.12)))
    k = 2 * (m + 1)
    for i in range(n):
        for j in range(k): a, b = i * k, ((i + 1) % n) * k; f.append((a + j, a + (j + 1) % k, b + (j + 1) % k, b + j))
    g.add(v, f)
D = math.radians
def hair(style, seed=1):
    R = random.Random(seed); g = Geo(); extra = []
    if style == 'messy':            # tousled boy hair, fringe swept aside
        cap(g, 50, 84, 106)
        for i in range(30):
            ph = D(i * 12 + R.uniform(-5, 5)); fr = math.cos(ph); th = 58 + 4 * R.random() if fr > .55 else (86 + 14 * R.random() if fr > -.4 else 104 + 14 * R.random())
            strand(g, ph - D(38), D(8), ph + D(R.uniform(2, 14)), D(th), .15 + .03 * R.random(), .055, R.uniform(.03, .13), .08)
        for i in range(13): ph = D(i * 28 + 9); strand(g, ph - D(50), D(4), ph, D(R.uniform(40, 62)), .12, .11, R.uniform(.08, .2), .06, n=9)
        for x, t in ((-30, 62), (-12, 66), (8, 64), (26, 67), (42, 70)): strand(g, D(x - 46), D(18), D(x + 6), D(t), .13, .09, .05, .06)
    elif style == 'swoop':          # narrator: textured quiff swept to one side, short sides
        cap(g, 54, 92, 108)
        for i in range(34): ph = D(58 + i * 244 / 33 + R.uniform(-3, 3)); strand(g, ph - D(10), D(34), ph + D(7), D((92 if math.cos(ph) > -.3 else 104) + 7 * R.random()), .085, .05, .02, .12, n=8)
        for r in range(4):
            for i in range(10):
                x = -62 + i * 13 + r * 4 + R.uniform(-3, 3); a = surf(D(x), D(62 - r * 13), .02); up_ = .17 - .02 * r + R.uniform(-.03, .05); m1 = surf(D(x + 6), D(54 - r * 12), .13) + Vector((0, up_, -.05)); m2 = surf(D(x + 22), D(34 - r * 9), .18) + Vector((.04, up_ + .04, .02)); e = surf(D(x + 46 + R.uniform(-6, 10)), D(24 + 8 * R.random()), .10 + .10 * R.random())
                g.add(*sweep(bez(a, m1, m2, e, 11), lambda t: .088 * (1 - t ** 3) * (.55 + .45 * min(1, t * 4)) + .012, 8, up=lambda t, p: out(p), flat=.62))
        for x, t in ((-44, 66), (-30, 69), (30, 67), (46, 70)): strand(g, D(x - 20), D(34), D(x + 4), D(t), .085, .08, .05, .06)
    elif style == 'bun':            # Mom: pulled back with loose face locks
        cap(g, 50, 92, 112); B = Vector((0, .80, .40))
        for i in range(30):
            ph = D(i * 12 + 6); c = math.cos(ph); th = D(54 if c > .5 else (70 + 26 * (.5 - c) if c > -.35 else 108)); a = surf(ph, th, .035); m1 = surf(ph, th * .62, .10); m2 = B + (m1 - B) * .45 + Vector((0, .05, 0))
            g.add(*sweep(bez(a, m1, m2, B, 11), lambda t: .105 * (1 - .45 * t), 8, up=lambda t, p: out(p), flat=.6))
        for i in range(3):
            g.add(*sweep([B + Vector((math.cos(t * 9 + i * 2.09) * .25 * math.sin(.25 + t * 2.6), -.12 + t * .46, math.sin(t * 9 + i * 2.09) * .25 * math.sin(.25 + t * 2.6))) for t in [j / 26 for j in range(27)]], .115, 8))
        g.add(*ball(B + Vector((0, .1, 0)), (.27, .25, .27)))
        for s in (-1, 1): g.add(*sweep(bez(surf(D(s * 20), D(48), .05), surf(D(s * 46), D(62), .10), Vector((s * .60, .02, -.56)), Vector((s * .53, -.34, -.52)), 12), lambda t: .085 * (1 - t ** 2.2) + .012, 8, up=lambda t, p: out((p.x, 0, p.z)), flat=.6))
        strand(g, D(-34), D(20), D(26), D(60), .13, .09, .03, .08); strand(g, D(-20), D(22), D(40), D(66), .11, .09, .04, .08); strand(g, D(-46), D(22), D(4), D(57), .12, .085, .02, .08)
    elif style in ('long', 'pony'): # parted fringe, long wavy back
        cap(g, 50, 96, 118)
        for s in (-1, 1):
            for i in range(6): strand(g, D(s * 4), D(10 + i * 4), D(s * (12 + i * 14)), D(57 + i * 6), .13, .075, .03, .1)
        if style == 'long':
            for r in range(2):
                for i in range(13):
                    ph = D(96 + i * 14); a = surf(ph, D(26), .06); b = surf(ph, D(84), .11 + .05 * r); w = R.uniform(-.05, .05); e = Vector((b.x * 1.06 + w, -1.02 - .16 * math.sin(i * 1.7) + .22 * r, max(b.z * .92, .20) + .10 + .07 * r))
                    P = bez(a, surf(ph, D(56), .16), Vector((b.x * 1.1, -.3, b.z + .06)), e, 16); P = [p + Vector((.035 * math.sin(j * .9 + i), 0, .02 * math.cos(j * .8 + i))) for j, p in enumerate(P)]
                    g.add(*sweep(P, lambda t: .135 * (1 - max(0, t - .5) ** 2 * 3.2) + .01, 8, up=lambda t, p: out((p.x, .2, p.z)), flat=.6))
        else:
            for i in range(26): ph = D(i * 13.8); c = math.cos(ph); a = surf(ph, D(56 if c > .5 else 92 + 16 * max(0, -c)), .035); B = Vector((0, .40, .70)); g.add(*sweep(bez(a, surf(ph, D(50), .1), B + Vector((0, .15, -.1)), B, 10), lambda t: .1 * (1 - .4 * t), 8, up=lambda t, p: out(p), flat=.6))
            for i in range(9): a = i * .7; g.add(*sweep(bez((0, .40, .68), (.12 * math.cos(a), .42, 1.0), (.2 * math.cos(a), -.1 + .1 * math.sin(a), 1.05), (.10 * math.cos(a), -.62 - .1 * math.sin(a * 2), .86), 13), lambda t: .11 * (1 - t ** 3) + .01, 8, up=(0, 0, 1), flat=.8))
    elif style == 'granny':         # soft set curls and a bun
        cap(g, 50, 92, 110)
        for i in range(64):
            z = 1 - i / 63 * 1.35; ph = i * 2.39996; c = math.cos(ph); th = math.acos(max(-1, min(1, z)))
            if math.degrees(th) > (55 if c > .5 else 100): continue
            q = surf(ph, th, .055); T = out(q); g.add(*torus(q, .10, .062, T, 10, 6)); g.add(*ball(q + T * .02, .065, 1))
        B = Vector((0, .80, .30)); g.add(*ball(B, (.28, .25, .28)))
        for i in range(3): g.add(*sweep([B + Vector((math.cos(t * 7 + i * 2.09) * .29 * math.sin(.35 + t * 2.4), -.18 + t * .42, math.sin(t * 7 + i * 2.09) * .29 * math.sin(.35 + t * 2.4))) for t in [j / 20 for j in range(21)]], .085, 7))
    elif style == 'afro':
        for i in range(90):
            z = 1 - i / 89 * 1.5; ph = i * 2.39996; th = math.acos(max(-1, z)); c = math.cos(ph)
            if math.degrees(th) > (52 if c > .45 else 112): continue
            g.add(*ball(surf(ph, th, .12), .15 + .03 * R.random(), 2))
        cap(g, 50, 96, 114, .08)
    elif style == 'crop':
        cap(g, 48, 86, 106)
        for i in range(34): ph = D(i * 10.6); c = math.cos(ph); strand(g, ph - D(14), D(14), ph + D(6), D(54 if c > .5 else (86 if c > -.3 else 104)), .13, .045, .012, .3, n=8)
        for i in range(8): strand(g, D(-52 + i * 13), D(34), D(-46 + i * 14), D(57), .10, .09, .07, .1, n=7)
    elif style == 'bob':
        cap(g, 50, 100, 118)
        for r in range(2):
            for i in range(20):
                ph = D(62 + i * 236 / 19); b = surf(ph, D(88), .10 + .04 * r); e = Vector((b.x * 1.02, -.52 + .1 * r, b.z * 1.0)) - Vector((b.x, 0, b.z)).normalized() * .05
                g.add(*sweep(bez(surf(ph, D(12), .05), surf(ph, D(52), .15), Vector((b.x * 1.12, -.1, b.z * 1.12)), e, 13), lambda t: .13 * (1 - max(0, t - .7) ** 2 * 6) + .01, 8, up=lambda t, p: out((p.x, .1, p.z)), flat=.6))
        for i in range(8): strand(g, D(-30 + i * 4), D(12), D(-50 + i * 14), D(58), .12, .085, .02, .12)
    elif style == 'spiky':          # thick spikes standing up and out
        cap(g, 50, 88, 108)
        for r, (th, n, ln_) in enumerate(((6, 4, .46), (30, 8, .46), (56, 12, .38), (80, 13, .27), (100, 11, .18))):
            for i in range(n):
                ph = D(i * 360 / n + r * 19 + R.uniform(-5, 5)); c = math.cos(ph)
                if (th > 70 and c > .20) or (th > 50 and c > .62): continue   # keep the face clear
                a = surf(ph, D(th), -.05); o = out(a); q = a + o * ln_ * R.uniform(.9, 1.12) + Vector((0, .10 + .06 * R.random(), 0)) * (th > 20)
                g.add(*sweep(bez(a, a + o * ln_ * .35, a + (q - a) * .7, q, 9), lambda t: .185 * (1 - t) ** .75 + .012, 8, up=lambda t, p: out(p), flat=.85))
        for x, t, w in ((-44, 60, .11), (-26, 64, .12), (-8, 66, .12), (10, 65, .12), (28, 63, .12), (45, 60, .11)): strand(g, D(x * .8), D(22), D(x), D(t), w, .10, .05, .05, n=9)
    return g.mesh('hair_' + style, .025, 0)

# ---------------------------------------------------------------- clothes
def folds(amp=.02, sd=0, clampx=None, belly=0, puff=0, seg=.42):
    def f(q, d):
        k = amp * .62 * (noise.noise(Vector((q.x * 1.7 + sd, q.y * 2.6, q.z * 1.7))) + .7 * noise.noise(Vector((q.x * 3 + q.y * 3.4 + sd, q.y * 1.4, q.z * 2 + 7))))
        if puff: k += puff * (abs(math.cos((q.y + .1) / seg * math.pi)) ** .6 - .75)
        if belly: k += belly * math.exp(-((q.y + .72) / .16) ** 2)
        p = q + d * k
        if clampx: p.x = max(-clampx, min(clampx, p.x))
        return p
    return f
def build_actor(name, spec, scale):
    """returns parts: dict(k limb, me mesh, m material, c colour, d dangle pivot or None, tag)"""
    P = []; sd = sum(map(ord, name)) % 97; S = dict(spec); skin = S['skin']
    def add(k, me, m, c, d=None, tag=''): P.append(dict(k=k, me=me, m=m, c=c, d=d, tag=tag))
    def G(*items):
        g = Geo()
        for it in items: g.add(*it)
        return g
    top, tc, tr = S['top'], S['tc'], S.get('trim', shade(S['tc'], .82)); cloth = {'hoodie': 'cloth', 'puffer': 'puffer', 'sweater': 'knit', 'cardigan': 'cloth', 'chef': 'cloth', 'coat': 'cloth', 'jacket': 'cloth'}[top]; pf = .07 if top == 'puffer' else 0
    hy = -.80
    # torso
    add('Torso', G(rbox((1.0, .9, .52 if not pf else .55), .15, 13, 3, (0, .10, 0), folds(.022, sd, .998, .03 if top == 'hoodie' else 0, pf))).mesh('t', 0), cloth, tc)
    add('Torso', G(rib(.965, .50, -1.0, hy, .13, .02 if top != 'chef' else 0, .034)).mesh('hem'), 'cloth' if top != 'sweater' else 'knit', tr)
    # arms
    for a, sx in (('LArm', -1), ('RArm', 1)):
        add(a, G(rbox((.492, .78, .50 if not pf else .53), .15, 9, 3, (0, .22, 0), folds(.026, sd + sx, .495, 0, pf, .36))).mesh('a'), cloth, S.get('sleeve', tc))
        add(a, G(rib(.44, .45, -.70, -.50, .13, .02, .034)).mesh('cuff'), 'cloth' if top != 'sweater' else 'knit', tr)
        add(a, G(rbox((.42, .21, .43), .15, 4, 3, (0, -.79, 0))).mesh('hand'), 'skin' if not S.get('glove') else 'knit', S.get('glove', skin))
    # details per garment
    if top in ('hoodie',):
        hood = [(-.60, .96, -.50), (-.70, 1.06, -.12), (-.60, 1.10, .34), (0, 1.12, .60), (.60, 1.10, .34), (.70, 1.06, -.12), (.60, .96, -.50)]
        q = []
        for i in range(len(hood) - 1):
            a, b = hood[max(i - 1, 0)], hood[min(i + 2, len(hood) - 1)]; c, e = Vector(hood[i]), Vector(hood[i + 1]); q += [c.lerp(e, t) + (e - c).cross(Vector((0, 1, 0))) * 0 + (Vector(hood[i]) * 2 - Vector(a) - Vector(hood[i + 1])) * .5 * t * (1 - t) * .5 + (Vector(hood[i + 1]) * 2 - c - Vector(b)) * .5 * t * (1 - t) * .5 for t in (0, .25, .5, .75)]
        q.append(Vector(hood[-1])); add('Torso', G(sweep(q, lambda t: .13 + .13 * math.sin(math.pi * t) ** 2, 12, flat=.8), rbox((.52, .30, .16), .14, 5, 3, (0, .78, .60), folds(.03, sd))).mesh('hood', .045, 3), cloth, tr)
        pk = [(-.56, -.72), (.56, -.72), (.56, -.42), (.36, -.08), (-.36, -.08), (-.56, -.42)]; add('Torso', G(plate(pk, 1, -.50, .075)).mesh('pocket', 0, 0), cloth, shade(tc, .93))
        for s in (-1, 1):
            add('Torso', G(sweep([(s * .57, -.42, -.585), (s * .47, -.25, -.585), (s * .37, -.09, -.585)], .016, 6)).mesh('st'), 'cloth', S.get('string', (250, 244, 236)))
            add('Torso', G(sweep(bez((s * .24, .0, 0), (s * .245, -.12, -.03), (s * .22, -.3, -.02), (s * .25, -.52, -.01), 10), .030, 8), sweep([(s * .25, -.50, -.01), (s * .252, -.60, -.01)], .042, 8)).mesh('string'), 'cloth', S.get('string', (250, 244, 236)), (0, .86, -.585))
            add('Torso', G(torus((s * .24, .87, -.565), .045, .014, (0, 0, 1), 14, 6)).mesh('eyelet'), 'gold', (214, 214, 220))
    if top == 'puffer':
        add('Torso', G(rib(.70, .58, .86, 1.08, .3, 0, .06, .10)).mesh('collar'), 'fur', S.get('fur', (250, 240, 226)))
        add('Torso', G(sweep([(0, .92, -.60), (0, 0, -.625), (0, -.95, -.60)], .035, 6)).mesh('zip'), 'gold', (225, 225, 232)); add('Torso', G(rbox((.05, .10, .02), .02, 2, 2, (0, .66, -.665))).mesh('pull'), 'gold', (255, 214, 90))
        for s in (-1, 1): add('Torso', G(rbox((.26, .035, .03), .03, 3, 2, (s * .52, -.42, -.60))).mesh('pk'), 'puffer', shade(tc, .75))
    if top in ('sweater', 'chef'): add('Torso', G(rib(.52, .47, .88, 1.10, .3, .018, .034, .06)).mesh('collar'), 'knit' if top == 'sweater' else 'cloth', tr)
    if top in ('cardigan', 'coat', 'jacket'):
        add('Torso', G(rbox((.30, .86, .05), .05, 6, 2, (0, .06, -.50), folds(.01, sd))).mesh('shirt'), 'knit' if top != 'jacket' else 'cloth', S.get('under', (250, 240, 232)))
        for s in (-1, 1): add('Torso', G(sweep([(s * .30, y, -.545 - .012 * math.sin(y * 9)) for y in np.linspace(.86, -.97, 16)], .055, 8, up=(0, 0, 1), flat=.6)).mesh('edge'), 'knit' if top == 'cardigan' else cloth, tr)
        for s in (-1, 1): add('Torso', G(sweep(bez((s * .30, .12, -.57), (s * .40, .45, -.62), (s * .50, .78, -.64), (s * .58, 1.00, -.46), 12) + bez((s * .58, 1.00, -.46), (s * .72, 1.12, -.1), (s * .66, 1.12, .4), (0, 1.10, .52), 10)[1:], lambda t: .06 + .09 * min(1, t * 3), 8, up=lambda t, p: (0, .35, -1) if p.z < -.4 else (p.x, .8, p.z), flat=.42)).mesh('lapel'), cloth, tr)
        for i in range(3): add('Torso', G(ball((.30, .08 - i * .32, -.60), (.062, .062, .03)), torus((.30, .08 - i * .32, -.61), .05, .016, (0, 0, 1), 12, 6)).mesh('btn'), 'gold', S.get('btn', (255, 214, 90)))
        for s in (-1, 1): add('Torso', G(rbox((.22, .17, .035), .04, 3, 2, (s * .64, -.50, -.53))).mesh('pk'), cloth, shade(tc, .9))
    if top == 'chef':
        for s in (-1, 1):
            for i in range(2): add('Torso', G(ball((s * .26, .48 - i * .42, -.55), (.075, .075, .045))).mesh('btn'), 'leather', S.get('btn', (214, 60, 60)))
        add('Torso', G(sweep([(.46, .9, -.54), (.44, 0, -.555), (.44, -.9, -.54)], .014, 6)).mesh('seam'), 'cloth', shade(tc, .72))
        add('Torso', G(rib(.62, .52, .82, 1.08, .3, .0, .05, .09)).mesh('kerch'), 'cloth', (206, 44, 44)); add('Torso', G(ball((0, .82, -.62), (.13, .12, .1)), sweep(bez((0, .8, -.62), (-.1, .7, -.68), (-.2, .56, -.62), (-.26, .42, -.58), 8), lambda t: .05 + .07 * t, 8, flat=.45), sweep(bez((0, .8, -.62), (.1, .7, -.68), (.16, .56, -.62), (.2, .40, -.58), 8), lambda t: .05 + .07 * t, 8, flat=.45)).mesh('knot', .03, 2), 'cloth', (206, 44, 44))
        add('Torso', G(rbox((.92, .46, .03), .04, 7, 2, (0, -.60, -.555), folds(.02, sd + 3))).mesh('apron'), 'cloth', (236, 230, 220)); add('Torso', G(rib(.99, .55, -.24, -.12, .14, 0, .06, .015)).mesh('tie'), 'cloth', (206, 44, 44))
    e = S.get('emblem')
    if e: add('Torso', G(plate(star_xy() if e[0] == 'star' else heart_xy(), e[2] if len(e) > 2 else .36, -.515, .055, (0, .12 if top != 'hoodie' else .28))).mesh('emb', 0, 0, cv=False), 'knit' if top == 'sweater' else 'cloth', e[1])
    if S.get('pearls'): add('Torso', G(*[ball((math.sin(t) * .46, .80 - .10 * math.cos(t), -.42 - .22 * math.cos(t)), .058, 2) for t in np.linspace(-1.25, 1.25, 13)]).mesh('pearls'), 'leather', (255, 250, 240))
    if S.get('scarf'):
        c1, c2 = S['scarf']; q = [(math.sin(t) * .74, .93 + .07 * math.sin(t * 2 + 1), -math.cos(t) * .56) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]; q2 = [(math.sin(t) * .70, 1.06 + .05 * math.sin(t + 2), -math.cos(t) * .53) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
        add('Torso', G(sweep(q, .165, 10, closed=True, flat=.95), sweep(q2, .13, 10, closed=True)).mesh('scarf'), 'knit', c1); add('Torso', G(ball((.30, .84, -.62), (.2, .17, .14))).mesh('sknot'), 'knit', c1)
        g = Geo(); g.add(*rbox((.20, .44, .055), .05, 6, 2, (0, -.44, 0), folds(.03, sd))); add('Torso', g.mesh('stail'), 'knit', c1, (.32, .80, -.66)); add('Torso', G(rbox((.205, .06, .06), .05, 3, 2, (0, -.62, 0)), rbox((.205, .06, .06), .05, 3, 2, (0, -.36, 0)), *[sweep([(x, -.86, 0), (x * 1.05, -1.0, -.01)], .022, 6) for x in np.linspace(-.16, .16, 7)]).mesh('sfr'), 'knit', c2, (.32, .80, -.66))
    # legs
    bot, bc = S['bot'], S['bc']; bm_ = {'jeans': 'denim', 'jogger': 'cloth', 'slack': 'cloth', 'tights': 'knit'}[bot]; sh, s1, s2 = S['shoe']
    for l, sx in (('LLeg', -1), ('RLeg', 1)):
        lo = -.62 if sh != 'boot' else -.30; add(l, G(rbox((.488, (1.0 - lo) / 2, .488), .13, 9, 3, (0, (1.0 + lo) / 2, 0), folds(.024, sd + sx * 5, .492))).mesh('leg'), bm_, bc)
        if bot == 'jeans' and sh != 'boot': add(l, G(rib(.475, .475, -.70, -.54, .12, 0, .06, .03)).mesh('roll'), 'denim', shade(bc, 1.45))
        if bot == 'jogger': add(l, G(rib(.44, .44, -.72, -.58, .12, .018, .034)).mesh('cuff'), 'cloth', shade(bc, .8)); add(l, G(rbox((.012, .74, .07), .012, 6, 1, (sx * .490, .16, 0))).mesh('stripe'), 'cloth', S.get('stripe', (240, 236, 230)))
        if bot == 'jeans': add(l, G(sweep([(sx * .28, .82, -.495), (sx * .34, .62, -.505), (sx * .47, .52, -.48)], .013, 6), sweep([(sx * .488, .9, -.02), (sx * .50, 0, -.02), (sx * .488, -.5, -.02)], .012, 6)).mesh('stitch'), 'cloth', (226, 170, 92))
        if sh == 'sneaker':
            add(l, G(rbox((.475, .085, .57), .07, 6, 3, (0, -.915, -.09))).mesh('sole'), 'rubber', (246, 244, 238)); add(l, G(rib(.482, .592, -.90, -.872, .16, 0, .06, .012)).mesh('line') if False else G(rbox((.482, .018, .577), .02, 6, 2, (0, -.90, -.09))).mesh('line'), 'rubber', s2)
            add(l, G(rbox((.465, .20, .47), .14, 6, 3, (0, -.68, .0)), rbox((.46, .13, .30), .14, 6, 3, (0, -.745, -.33))).mesh('up'), 'leather', s1); add(l, G(rbox((.40, .09, .13), .085, 5, 3, (0, -.79, -.60))).mesh('toe'), 'rubber', (246, 244, 238)); add(l, G(rbox((.17, .05, .19), .05, 4, 2, (0, -.60, -.40))).mesh('tongue'), 'cloth', shade(s1, .85))
            add(l, G(*[sweep([(-.17, -.555 - .018 * i, -.27 - .1 * i), (0, -.53 - .018 * i, -.28 - .1 * i), (.17, -.555 - .018 * i, -.27 - .1 * i)], .024, 6) for i in range(4)]).mesh('lace'), 'cloth', (250, 248, 244)); add(l, G(*[rbox((.012, .05, .16), .012, 3, 1, (s * .462, -.70, -.02)) for s in (-1, 1)]).mesh('swsh'), 'leather', s2)
        elif sh == 'boot':
            add(l, G(rbox((.49, .07, .58), .06, 6, 3, (0, -.93, -.08))).mesh('sole'), 'rubber', (70, 52, 46)); add(l, G(rbox((.475, .28, .475), .13, 6, 3, (0, -.60, 0)), rbox((.46, .17, .32), .15, 6, 3, (0, -.74, -.32))).mesh('up', .035, 2), 'leather', s1); add(l, G(rib(.47, .47, -.42, -.26, .14, .02, .05, .06)).mesh('fur'), 'fur', s2)
            add(l, G(*[sweep([(-.15, -.55 - .06 * i, -.475 - .035 * i), (.15, -.55 - .06 * i, -.475 - .035 * i)], .02, 6) for i in range(2)]).mesh('lace'), 'cloth', shade(s1, .5))
        elif sh == 'shoe': add(l, G(rbox((.48, .06, .60), .05, 6, 3, (0, -.94, -.10))).mesh('sole'), 'rubber', (40, 34, 36)); add(l, G(rbox((.455, .15, .45), .13, 6, 3, (0, -.75, .02)), rbox((.44, .12, .32), .11, 6, 3, (0, -.78, -.36))).mesh('up', .035, 2), 'leather', s1); add(l, G(rbox((.18, .03, .06), .03, 3, 2, (0, -.60, -.34))).mesh('buck'), 'gold', s2)
        elif sh == 'slipper': add(l, G(rbox((.48, .06, .60), .05, 6, 3, (0, -.94, -.10))).mesh('sole'), 'rubber', (240, 226, 214)); add(l, G(rbox((.47, .16, .56), .15, 6, 3, (0, -.79, -.10))).mesh('up'), 'fur', s1); add(l, G(ball((0, -.62, -.52), .13, 2, .25, 7)).mesh('pom'), 'fur', s2)
    if S.get('skirt'):
        n = 72; v, f = [], []; rp = dense(ring_path(1, 1, .3), .108)[:n]; n = len(rp) // 2 * 2; rp = rp[:n]
        for i, (x, _, z) in enumerate(rp):
            o = .05 if i % 2 else 0
            for y, hx, hz in ((-.62, .99, .54), (-.80, 1.03, .60), (-1.05, 1.10, .70), (-1.26, 1.15, .77), (-1.24, 1.10, .72), (-.9, .98, .55)): v.append((x * (hx + o), y, z * (hz + o)))
        for i in range(n):
            for j in range(5): a, b = i * 6, ((i + 1) % n) * 6; f.append((a + j, a + j + 1, b + j + 1, b + j))
        add('Torso', Geo().add(v, f).mesh('skirt'), 'cloth', S['skirt'])
    # head
    hr, hc = S['hair']; add('Head', hair(hr, sd), 'hair', hc)
    if S.get('bow'): add('Head', G(ball((.42, .60, -.36), .08), sweep(bez((.42, .60, -.36), (.62, .90, -.40), (.86, .74, -.30), (.42, .60, -.36), 14), lambda t: .05 + .10 * math.sin(math.pi * t), 8, up=(0, 0, 1), flat=.5), sweep(bez((.42, .60, -.36), (.24, .92, -.42), (.0, .78, -.44), (.42, .60, -.36), 14), lambda t: .05 + .10 * math.sin(math.pi * t), 8, up=(0, 0, 1), flat=.5), sweep(bez((.42, .6, -.37), (.5, .5, -.5), (.56, .42, -.56), (.62, .34, -.58), 7), lambda t: .05 + .04 * t, 8, up=(0, 0, 1), flat=.4)).mesh('bow', .028, 2), 'puffer', S['bow'])
    if S.get('muffs'):
        mc = S['muffs']; add('Head', G(*[rbox((.10, .27, .27), .16, 6, 4, (s * .765, -.02, .02)) for s in (-1, 1)]).mesh('muff'), 'rubber', mc); add('Head', G(*[rbox((.045, .225, .225), .06, 4, 2, (s * .695, -.02, .02)) for s in (-1, 1)]).mesh('mring'), 'rubber', shade(mc, .7))
        add('Head', G(sweep([(math.sin(t) * .80, .10 + math.cos(t) * .86, .03) for t in np.linspace(-1.42, 1.42, 26)], .10, 10, up=lambda t, p: (p.x, p.y, 0), flat=.42)).mesh('mband'), 'knit' if S.get('mknit') else 'rubber', shade(mc, .82))
    if S.get('glasses'): gc = S['glasses']; add('Head', G(*[torus((s * .25, .10, -.735), .205, .026, (0, 0, 1), 30, 8) for s in (-1, 1)], sweep(bez((-.05, .12, -.735), (-.03, .17, -.76), (.03, .17, -.76), (.05, .12, -.735), 7), .022, 6), *[sweep(bez((s * .45, .12, -.73), (s * .60, .14, -.66), (s * .69, .12, -.4), (s * .69, .08, -.05), 8), .02, 6) for s in (-1, 1)]).mesh('glasses'), 'gold', gc)
    if S.get('stache'): add('Head', G(*[sweep(bez((0, -.17, -.70), (s * .16, -.10, -.80), (s * .34, -.26, -.74), (s * .52, -.10, -.62), 12), lambda t: .095 * math.sin(math.pi * (.22 + .74 * t)) + .012, 8, up=(0, 0, 1), flat=.8) for s in (-1, 1)], ball((0, -.16, -.70), (.09, .07, .07))).mesh('stache', .024, 2), 'hair', S['stache'])
    if S.get('earring'): add('Head', G(*[torus((s * .665, -.24, -.10), .06, .016, (1, 0, 0), 14, 6) for s in (-1, 1)]).mesh('ear'), 'gold', (255, 210, 90))
    if S.get('beanie'): bc_ = S['beanie']; g = Geo(); cap(g, 56, 60, 66, .16); add('Head', g.mesh('beanie'), 'knit', bc_); add('Head', G(rib(.80, .80, .27, .50, .62, .02, .045, .05)).mesh('brim'), 'knit', shade(bc_, .82)); add('Head', G(ball((0, .98, 0), .21, 3, .22, 7)).mesh('pom'), 'fur', S.get('pom', (250, 244, 236)))
    if S.get('party'):
        c1, c2 = S['party']; h = 1.05; v = [(0, .60 + h, 0)]; n = 24; v += [(math.cos(i / n * 2 * math.pi) * .46, .60, math.sin(i / n * 2 * math.pi) * .46) for i in range(n)]; add('Head', Geo().add(v, [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [tuple(range(1, n + 1))]).mesh('party', cv=False), 'rubber', c1)
        add('Head', G(*[torus((0, .60 + h * u, 0), .47 * (1 - u), .035, (0, 1, 0), 24, 6) for u in (.02, .30, .56)]).mesh('pstripe'), 'puffer', c2); add('Head', G(ball((0, .62 + h, 0), .14, 2, .3, 8)).mesh('ppom'), 'fur', c2)
    # skull
    prof = [(0, -.5), (.30, -.5), (.40, -.485), (.455, -.445), (.488, -.38), (.5, -.29), (.5, .29), (.488, .38), (.455, .445), (.40, .485), (.30, .5), (0, .5)]; n = 40; v, f = [], []
    for r, y in prof[1:-1]: v += [(math.cos(i / n * 2 * math.pi) * r * 1.3, y * 1.3, math.sin(i / n * 2 * math.pi) * r * 1.3) for i in range(n)]
    for l in range(len(prof) - 3):
        for i in range(n): f.append((l * n + i, l * n + (i + 1) % n, (l + 1) * n + (i + 1) % n, (l + 1) * n + i))
    f += [tuple(range(n)), tuple((len(prof) - 3) * n + i for i in range(n))]; add('Head', Geo().add(v, f).mesh('head', cv=False), 'skin', skin)
    return P
# ---------------------------------------------------------------- meshes to plain arrays
def arr(me, flat=False):
    me.calc_loop_triangles(); n = len(me.vertices); V = np.empty(n * 3, 'f4'); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); m = len(me.loop_triangles); F = np.empty(m * 3, 'i4'); me.loop_triangles.foreach_get('vertices', F); F = F.reshape(-1, 3); cv = np.zeros(n, 'f4')
    if 'cv' in me.attributes: me.attributes['cv'].data.foreach_get('value', cv)
    if flat: V2 = V[F].reshape(-1, 3); a = np.cross(V2[1::3] - V2[::3], V2[2::3] - V2[::3]); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-12; return dict(V=V2, F=np.arange(len(V2), dtype='i4').reshape(-1, 3), N=np.repeat(a, 3, 0).astype('f4'), cv=cv[F].reshape(-1))
    N = np.empty(n * 3, 'f4'); me.vertices.foreach_get('normal', N); return dict(V=V, F=F, N=N.reshape(-1, 3), cv=cv)
bpy.ops.wm.read_factory_settings(use_empty=True)
