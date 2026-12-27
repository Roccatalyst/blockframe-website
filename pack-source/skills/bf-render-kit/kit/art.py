"""Flat pictures used as textures."""
import cairocffi as cairo, numpy as np, math, random
def cv(w, h): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)
def out(s): b = np.frombuffer(s.get_data(), 'u1').reshape(s.get_height(), s.get_width(), 4); a = np.maximum(b[..., 3:].astype('f4'), 1); c = np.clip(b[..., :3].astype('f4') * 255 / a, 0, 255).astype('u1'); return np.dstack([c[..., 2], c[..., 1], c[..., 0], b[..., 3]]).copy()
def C(g, c, a=1): g.set_source_rgba(c[0] / 255, c[1] / 255, c[2] / 255, a)
def star(g, x, y, r, c, rot=0, q=.45): [g.line_to(x + math.sin(i * math.pi / 5 + rot) * (r if i % 2 == 0 else r * q), y - math.cos(i * math.pi / 5 + rot) * (r if i % 2 == 0 else r * q)) for i in range(10)]; g.close_path(); C(g, c); g.fill()
def window():
    s, g = cv(640, 768); G = cairo.LinearGradient(0, 0, 0, 768); [G.add_color_stop_rgb(t, *[q / 255 for q in c]) for t, c in ((0, (10, 18, 56)), (.45, (28, 52, 118)), (.75, (74, 104, 170)), (1, (120, 140, 190)))]; g.set_source(G); g.paint(); R = random.Random(3)
    for _ in range(150): x, y = R.random() * 640, R.random() ** 1.4 * 480; g.arc(x, y, R.choice((1, 1.4, 2.3)), 0, 7); C(g, (255, 255, 240), R.uniform(.4, 1)); g.fill()
    H = cairo.RadialGradient(440, 170, 60, 440, 170, 230); H.add_color_stop_rgba(0, 1, .97, .82, .45); H.add_color_stop_rgba(1, 1, .97, .82, 0); g.set_source(H); g.paint(); g.arc(440, 170, 74, 0, 7); C(g, (255, 246, 210)); g.fill(); [(g.arc(440 + a, 170 + b, r, 0, 7), C(g, (232, 218, 176)), g.fill()) for a, b, r in ((-24, -20, 15), (20, 16, 20), (-12, 32, 10), (34, -26, 9))]
    for k, (y0, amp, c, sn) in enumerate(((470, 190, (70, 92, 152), 1), (540, 130, (48, 66, 118), 1), (610, 70, (28, 48, 74), 0))):
        R = random.Random(10 + k); pts = [(-20, 768)]; x = -20; up = 1
        while x < 680: pts.append((x, y0 - (amp * R.uniform(.55, 1) if up else amp * R.uniform(.0, .30)))); x += R.uniform(40, 90) * (1 + (k == 0) * .5); up = 1 - up
        pts.append((700, 768)); [g.line_to(*p) for p in pts]; g.close_path(); C(g, c); g.fill()
        if sn:
            for i in range(2, len(pts) - 2):
                (x, y), (xa, ya), (xb, yb) = pts[i], pts[i - 1], pts[i + 1]
                if y < ya and y < yb: q = .34; [g.line_to(*p) for p in ((x, y), (x + (xb - x) * q, y + (yb - y) * q), (x + (xb - x) * q * .4, y + (yb - y) * q * .75), (x, y + (yb - y) * q * 1.1), (x + (xa - x) * q * .5, y + (ya - y) * q * .7), (x + (xa - x) * q, y + (ya - y) * q))]; g.close_path(); C(g, (214, 226, 250)); g.fill()
    R = random.Random(8)
    for i in range(34): x = i * 20 + R.uniform(-8, 8); h = R.uniform(40, 86); y = 672; [(g.move_to(x - 15 * (1 - j * .22), y - h * j * .27), g.line_to(x, y - h * (j * .27 + .42)), g.line_to(x + 15 * (1 - j * .22), y - h * j * .27), g.close_path(), C(g, (16, 34, 48)), g.fill()) for j in range(3)]
    g.rectangle(0, 668, 640, 100); C(g, (18, 34, 44)); g.fill()
    for x, w, h, c in ((40, 120, 86, (120, 62, 70)), (210, 100, 70, (74, 88, 130)), (360, 130, 92, (136, 96, 62)), (530, 90, 74, (80, 106, 92))):
        y = 736 - h; g.rectangle(x, y, w, h); C(g, c); g.fill(); g.move_to(x - 12, y); g.line_to(x + w / 2, y - 48); g.line_to(x + w + 12, y); C(g, (40, 30, 48)); g.fill()
        for q in range(2): g.rectangle(x + 16 + q * (w - 54), y + 20, 22, 26); C(g, (255, 214, 110)); g.fill()
    return out(s)
def rug():
    s, g = cv(512, 1024); C(g, (196, 40, 54)); g.paint(); R = random.Random(2)
    for i, (m, c) in enumerate(((16, (236, 190, 96)), (30, (140, 20, 36)), (64, (222, 74, 82)))): g.set_line_width((8, 14, 6)[i]); C(g, c); g.rectangle(m, m, 512 - 2 * m, 1024 - 2 * m); g.stroke()
    for j in range(5):
        y = 150 + j * 181
        for k, c in ((78, (140, 20, 36)), (56, (236, 190, 96)), (34, (196, 40, 54)), (16, (250, 226, 190))): g.move_to(256, y - k * 1.15); g.line_to(256 + k * 1.5, y); g.line_to(256, y + k * 1.15); g.line_to(256 - k * 1.5, y); g.close_path(); C(g, c); g.fill()
        for q in (-1, 1): star(g, 256 + q * 160, y + 90 if j < 4 else y, 20, (236, 190, 96))
    g.set_line_width(5); C(g, (140, 20, 36)); g.move_to(256, 40); g.line_to(256, 984); g.stroke(); return out(s)
def wallp(base=(52, 78, 128), st=(60, 90, 144), dot=(236, 206, 120)):
    s, g = cv(256, 256); C(g, base); g.paint(); [(g.rectangle(i * 64, 0, 32, 256), C(g, st), g.fill()) for i in range(4)]; star(g, 48, 60, 13, dot); star(g, 176, 188, 13, dot); [(g.arc(x, y, 3.4, 0, 7), C(g, dot, .75), g.fill()) for x, y in ((112, 128), (240, 20), (18, 200), (150, 30), (90, 230))]; return out(s)
def wallw():
    s, g = cv(256, 256); C(g, (104, 150, 138)); g.paint(); [(g.rectangle(i * 64, 0, 32, 256), C(g, (116, 162, 150)), g.fill()) for i in range(4)]
    for x, y in ((64, 64), (192, 192)): [(g.save(), g.translate(x, y), g.rotate(a), g.scale(9, 22), g.arc(0, -1.1, 1, 0, 7), g.restore(), C(g, (214, 226, 196)), g.fill()) for a in np.linspace(0, 6.283, 7)[:-1]]; g.arc(x, y, 9, 0, 7); C(g, (246, 206, 120)); g.fill()
    return out(s)
def blanket():   # original pattern: suns and drops on plum
    s, g = cv(256, 256); C(g, (126, 52, 110)); g.paint()
    for x, y, r in ((62, 66, 24), (192, 190, 24)):
        C(g, (255, 176, 74)); g.arc(x, y, r, 0, 7); g.fill(); g.set_line_width(7); [(g.move_to(x + 32 * math.cos(a), y + 32 * math.sin(a)), g.line_to(x + 43 * math.cos(a), y + 43 * math.sin(a)), g.stroke()) for a in np.linspace(0, 6.283, 9)[:-1]]
    [(g.arc(x, y, 9, 0, 7), C(g, (244, 206, 226)), g.fill()) for x, y in ((190, 60), (66, 192), (128, 128), (10, 128), (246, 128), (128, 10), (128, 246))]; return out(s)
def text(g, t, x, y, sz, c, f='Bangers', rot=0): g.save(); g.translate(x, y); g.rotate(rot); g.select_font_face(f, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); g.set_font_size(sz); e = g.text_extents(t); g.move_to(-e[2] / 2 - e[0], e[3] / 2); g.text_path(t); C(g, c); g.fill(); g.restore()
def poster(k):   # three original wall posters: cactus, kite, robot
    s, g = cv(384, 512); C(g, ((255, 196, 120), (96, 190, 176), (60, 48, 96))[k]); g.paint(); g.set_line_width(16); C(g, (255, 250, 236)); g.rectangle(8, 8, 368, 496); g.stroke(); g.set_line_cap(cairo.LINE_CAP_ROUND); g.set_line_join(cairo.LINE_JOIN_ROUND)
    if k == 0:
        C(g, (64, 138, 92)); g.set_line_width(62); g.move_to(192, 330); g.line_to(192, 120); g.stroke(); g.set_line_width(38); [(g.move_to(192, y), g.line_to(192 + d * 82, y), g.line_to(192 + d * 82, y - 62), g.stroke()) for d, y in ((-1, 250), (1, 214))]
        [(g.arc(x, y, 7, 0, 7), C(g, (20, 24, 20)), g.fill()) for x, y in ((180, 160), (206, 160))]; C(g, (190, 92, 60)); g.rectangle(132, 318, 120, 66); g.fill(); text(g, 'STAY SHARP', 192, 446, 62, (150, 60, 44))
    elif k == 1:
        g.move_to(192, 70); g.line_to(292, 190); g.line_to(192, 330); g.line_to(92, 190); g.close_path(); C(g, (250, 104, 92)); g.fill(); g.move_to(192, 70); g.line_to(192, 330); g.move_to(92, 190); g.line_to(292, 190); C(g, (255, 236, 200)); g.set_line_width(7); g.stroke(); g.move_to(192, 330); g.curve_to(250, 360, 130, 380, 200, 400); g.stroke(); text(g, 'FLY', 192, 448, 84, (255, 250, 236))
    else:
        C(g, (150, 214, 226)); g.rectangle(112, 130, 160, 150); g.fill(); g.rectangle(136, 292, 112, 70); g.fill(); g.set_line_width(9); g.move_to(192, 130); g.line_to(192, 92); g.stroke(); [(g.arc(x, y, r, 0, 7), C(g, c), g.fill()) for x, y, r, c in ((192, 84, 13, (255, 120, 100)), (156, 196, 22, (255, 250, 236)), (228, 196, 22, (255, 250, 236)), (158, 198, 9, (30, 26, 50)), (226, 198, 9, (30, 26, 50)))]; C(g, (30, 26, 50)); g.set_line_width(8); g.move_to(158, 248); g.line_to(226, 248); g.stroke(); text(g, 'BEEP', 192, 440, 84, (255, 214, 120))
    return out(s)
def homework():
    s, g = cv(512, 660); C(g, (252, 250, 242)); g.paint(); g.set_line_width(2); [(C(g, (170, 200, 236)), g.move_to(0, y), g.line_to(512, y), g.stroke()) for y in range(120, 660, 44)]; C(g, (240, 120, 120)); g.move_to(76, 0); g.line_to(76, 660); g.stroke(); text(g, 'MATH', 250, 66, 84, (50, 60, 130)); [text(g, t, 250, 170 + i * 88, 62, (60, 60, 80), 'Fredoka') for i, t in enumerate(('7 x 6 = 42', '9 + 8 = 17', '5 x 5 = 25', '12 - 4 = 8', '3 x 8 = 24'))]; g.set_line_width(12); g.arc(420, 84, 58, 0, 7); C(g, (226, 40, 44)); g.stroke(); text(g, 'A+', 420, 86, 74, (226, 40, 44)); return out(s)
def family():
    s, g = cv(512, 400); C(g, (150, 206, 232)); g.paint(); g.rectangle(0, 300, 512, 100); C(g, (120, 180, 96)); g.fill()
    for x, k, sh, hr, m in ((90, .72, (250, 196, 60), (150, 62, 40), 0), (196, .92, (36, 150, 160), (40, 34, 40), 0), (312, 1.0, (232, 112, 88), (60, 40, 34), 0), (430, 1.08, (92, 110, 70), (120, 112, 106), 1)):
        y = 400; w = 78 * k; hh = 120 * k; g.rectangle(x - w / 2, y - hh, w, hh); C(g, sh); g.fill(); q = 58 * k; g.rectangle(x - q / 2, y - hh - q, q, q); C(g, (252, 208, 168)); g.fill(); g.rectangle(x - q / 2 - 3, y - hh - q - 12 * k, q + 6, 24 * k); C(g, hr); g.fill(); [(g.arc(x + e * 11 * k, y - hh - q * .52, 3.6 * k, 0, 7), C(g, (30, 20, 24)), g.fill()) for e in (-1, 1)]; g.set_line_width(3.6); C(g, (30, 20, 24)); g.arc(x, y - hh - q * .42, 11 * k, .4, 2.75); g.stroke()
        if m: g.rectangle(x - 17, y - hh - q * .40, 34, 8); C(g, hr); g.fill()
    return out(s)
def game(t=0.):
    s, g = cv(640, 384); C(g, (92, 178, 246)); g.paint(); o = int(t * 150); [(g.arc((x * 170 - o * .3) % 800 - 80 + d, 80 + (x % 2) * 34, 26, 0, 7), C(g, (255, 255, 255)), g.fill()) for x in range(5) for d in (0, 28, 54)]
    for i in range(26): x = i * 40 - o % 40; g.rectangle(x, 304, 38, 80); C(g, (164, 96, 50)); g.fill(); g.rectangle(x, 304, 38, 14); C(g, (84, 190, 74)); g.fill()
    for i in range(5): x = (i * 190 - o) % 950 - 100; g.rectangle(x, 200, 90, 26); C(g, (232, 160, 60)); g.fill(); g.arc(x + 45, 172, 14, 0, 7); C(g, (255, 220, 60)); g.fill()
    y = 268 - abs(math.sin(t * 5)) * 90; g.rectangle(200, y, 36, 36); C(g, (226, 50, 44)); g.fill(); g.rectangle(206, y - 20, 26, 22); C(g, (252, 208, 168)); g.fill(); text(g, 'SCORE 9900', 520, 36, 34, (255, 255, 255)); return out(s)
def eye(pup=1., red=0.):
    s, g = cv(320, 320); G = cairo.RadialGradient(160, 160, 30, 160, 160, 190); G.add_color_stop_rgb(0, 1, .97, .78); G.add_color_stop_rgb(1, 1, .80 - .3 * red, .40 - .3 * red); g.set_source(G); g.paint(); r = 78 * (.62 + .38 * pup); g.arc(160, 160, r + 7, 0, 7); C(g, (96, 44, 12)); g.fill(); g.arc(160, 160, r, 0, 7); C(g, (244, 138, 26)); g.fill(); [(g.move_to(160, 160), g.line_to(160 + math.cos(a) * r, 160 + math.sin(a) * r), g.set_line_width(3), C(g, (206, 92, 14)), g.stroke()) for a in np.linspace(0, 6.283, 25)[:-1]]; g.arc(160, 160, 44 * pup, 0, 7); C(g, (18, 10, 12)); g.fill(); g.arc(160 + 26, 160 - 30, 15, 0, 7); C(g, (255, 255, 255)); g.fill(); return out(s)
def pile():
    s, g = cv(1024, 1024); C(g, (92, 70, 86)); g.paint(); R = random.Random(7); PAL = SOCKS
    for i in range(5200):
        x, y, a = R.random() * 1024, R.random() * 1024, R.random() * 6.283; c, c2 = R.choice(PAL); k = R.uniform(.55, .62 + .5 * i / 5200)
        for ox in (-1024, 0, 1024):
            for oy in (-1024, 0, 1024):
                if -60 < x + ox < 1084 and -60 < y + oy < 1084:
                    g.save(); g.translate(x + ox, y + oy); g.rotate(a); g.scale(k, k); g.set_line_cap(cairo.LINE_CAP_ROUND); g.set_line_join(cairo.LINE_JOIN_ROUND)
                    for w, q, d in ((21, (30, 20, 34), 2.5), (17, c, 0)): g.set_line_width(w); C(g, q, .55 if d else 1); g.move_to(d, -30 + d); g.line_to(d, 6 + d); g.curve_to(d, 16 + d, 8 + d, 18 + d, 26 + d, 18 + d); g.stroke()
                    g.set_line_cap(cairo.LINE_CAP_BUTT); g.set_line_width(17); C(g, c2); [(g.move_to(0, v), g.line_to(0, v + 5), g.stroke()) for v in (-34, -20, -8)]; g.move_to(24, 18); g.line_to(34, 18); g.stroke(); g.restore()
    return out(s)
SOCKS = [((230, 62, 58), (250, 244, 236)), ((52, 118, 214), (250, 214, 70)), ((250, 196, 52), (226, 84, 60)), ((66, 170, 98), (246, 244, 236)), ((146, 86, 200), (250, 180, 210)), ((246, 246, 240), (226, 62, 66)), ((244, 246, 250), (60, 110, 200)), ((240, 126, 52), (60, 60, 90)), ((40, 46, 70), (120, 200, 220)), ((238, 120, 166), (250, 240, 240)), ((80, 186, 200), (244, 100, 80)), ((250, 250, 246), (80, 170, 100)), ((120, 74, 48), (240, 200, 130))]
