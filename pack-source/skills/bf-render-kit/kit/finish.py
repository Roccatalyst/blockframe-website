"""Finish: sharpen, grain, soft vignette, one-word captions, sound.   cd <film>; python3 <kit>/finish.py "out/Name.mp4"
story.py may set: NAMES (words that keep their capital), BIG (speakers with big orange words), CAPTION_LOW [(from, to, pixels lower)], FLASH [(second, (.55, .28))], MEMORY [(from, to)]"""
import cv2, numpy as np, json, re, subprocess, sys, difflib, os
import cairocffi as cairo
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.abspath(os.environ.get('FILM') or os.getcwd()); sys.path.insert(0, FILM)
import story
W, H = 1080, 1920; FR = os.path.join(FILM, 'fr'); opt = lambda n, d: getattr(story, n, d); NAMES, BIG, LOW, MEMORY = set(opt('NAMES', ())), opt('BIG', ()), opt('CAPTION_LOW', []), opt('MEMORY', [])
def words():   # [word on screen, from, to, big]
    S = [w for l in story.LINES for w in l[2].split()]; R = json.load(open(os.path.join(FILM, 'au', 'words.json'))); k = lambda w: re.sub(r"[^a-z0-9']", '', w.lower()); a, b = [k(w) for w in S], [k(w[0]) for w in R]; o = [None] * len(S)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == 'equal' or i2 - i1 == j2 - j1: [o.__setitem__(i1 + q, (R[j1 + q][1], R[j1 + q][2])) for q in range(i2 - i1)]
        elif i2 > i1: t0 = R[j1][1] if j1 < len(R) else o[i1 - 1][1]; t1 = R[max(j1, j2 - 1)][2] if j1 < len(R) else t0 + .1 * (i2 - i1); [o.__setitem__(i1 + q, (t0 + (t1 - t0) * q / (i2 - i1), t0 + (t1 - t0) * (q + 1) / (i2 - i1))) for q in range(i2 - i1)]
    TL = {l[0]: l for l in json.load(open(os.path.join(FILM, 'au', 'tl.json')))['lines']}; L = []; i = 0
    for id_, who, s, g in story.LINES:   # no word before its own line starts, none after it ends
        n = len(s.split()); s0, e0 = TL[id_][1], TL[id_][2]; st = [max(o[i + q][0], s0) for q in range(n)]; j = next((q for q in range(n) if o[i + q][0] >= s0), n)
        if j > 1 or (j == 1 and n > 1 and st[1] - st[0] < .10): m = max(j, 1); z = st[m] if m < n else e0; z = max(z, s0 + .10 * m); [st.__setitem__(q, s0 + (z - s0) * q / m) for q in range(m)]
        for q in range(n):
            e = st[q + 1] if q + 1 < n else max(st[q] + .22, min(max(o[i + q][1], st[q] + .22), e0 + .12)); t = re.sub(r'[.,;:"“”]', '', S[i + q]); t = t if t == 'I' or t[:2] in ("I'", 'I’') or re.sub(r"['’]s?$|[!?]+$", '', t) in NAMES else t.lower(); L.append([t, st[q], e, who in BIG])
        i += n
    for p, q in zip(L[:-1], L[1:]): p[2] = q[1] if 0 <= q[1] - p[2] < .22 else min(p[2], q[1])
    for i in range(len(L) - 1):   # every word stays at least 3 frames
        if L[i + 1][1] - L[i][1] < .10: L[i + 1][1] = L[i][1] + .10; L[i][2] = L[i + 1][1]; L[i + 1][2] = max(L[i + 1][2], L[i + 1][1] + .10)
    return [l for l in L if l[0]]
def cap(t, big=False, sz=96):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 900, 200); g = cairo.Context(s); g.select_font_face('Fredoka', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); sz = 122 if big else sz; g.set_font_size(sz); e = g.text_extents(t)
    if e[2] > 860: g.set_font_size(sz * 860 / e[2]); e = g.text_extents(t)
    x, y = 450 - e[2] / 2 - e[0], 100 + sz * .34; g.set_line_join(cairo.LINE_JOIN_ROUND)
    g.move_to(x + 3, y + 6); g.text_path(t); g.set_line_width(20); g.set_source_rgba(0, 0, 0, .34); g.stroke(); g.move_to(x, y); g.text_path(t); g.set_line_width(16); g.set_source_rgb(.05, .06, .08); g.stroke(); g.move_to(x, y); g.text_path(t); g.set_source_rgb(*((1, .72, .30) if big else (.808, 1, .886))); g.fill()
    b = np.frombuffer(s.get_data(), 'u1').reshape(200, 900, 4).copy(); return b[..., :3], b[..., 3]   # premultiplied BGR, alpha
_y, _x = np.mgrid[0:H, 0:W].astype('f4'); _r = np.sqrt(((_x - W / 2) / (W * .72)) ** 2 + ((_y - H / 2) / (H * .62)) ** 2); VIG = cv2.merge([np.clip(255 * (1 - .13 * np.clip(_r - .35, 0, 1) ** 1.6 * 1.6), 0, 255).astype('u1')] * 3)
R_ = np.random.default_rng(4); GR = []
for _ in range(6): z = R_.normal(size=(H, W)).astype('f4'); z = z * .8 + cv2.GaussianBlur(R_.normal(size=(H, W)).astype('f4'), (0, 0), 1.0) * 1.9; z = z / z.std() * 3.7; GR.append((cv2.merge([np.clip(z, 0, 60).astype('u1')] * 3), cv2.merge([np.clip(-z, 0, 60).astype('u1')] * 3)))
_m = np.clip((np.sqrt(((_x - W / 2) / (W * .60)) ** 2 + ((_y - H * .5) / (H * .56)) ** 2) - .62) / .55, 0, 1) ** 1.5 * .80; DR = (cv2.merge([(255 * (1 - _m)).astype('u1')] * 3), cv2.merge([(_m * q).astype('u1') for q in (238, 246, 255)]))
WL = words(); CC = {}; FLASH = {int(t * 30) + i: k for t, ks in opt('FLASH', []) for i, k in enumerate(ks)}
def drop(s): return next((d for a, b, d in LOW if a <= s < b), 0)
def finish(im, n):
    t = n / 30; im = cv2.bilateralFilter(im, 5, 11, 1.4); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); im = cv2.addWeighted(im, 1.60, cv2.GaussianBlur(im, (0, 0), 1.45), -.60, 0); im = cv2.multiply(im, VIG, scale=1 / 255.); p, m = GR[(n * 5 + n // 7) % 6]; im = cv2.subtract(cv2.add(im, p), m)
    if any(a <= t < b for a, b in MEMORY): im = cv2.add(cv2.multiply(im, DR[0], scale=1 / 255.), DR[1])   # memory: soft bright edge
    if n in FLASH: im = cv2.addWeighted(im, 1 - FLASH[n], np.full_like(im, (214, 240, 255)), FLASH[n], 0)
    for w, s, e, o in WL:
        if s <= t + 1e-4 < e:
            if (w, o) not in CC: CC[(w, o)] = cap(w, o)
            c, a = CC[(w, o)]; q = (t - s) * 30; k = .80 + .27 * min(1, q / 2) if q < 2 else 1.07 - .07 * min(1, (q - 2) / 2); M = np.float32([[k, 0, 450 - 450 * k], [0, k, 100 - 100 * k]]); c = cv2.warpAffine(c, M, (900, 200), flags=cv2.INTER_LINEAR); a = cv2.warpAffine(a, M, (900, 200), flags=cv2.INTER_LINEAR); y0 = 1240 + drop(s); r = im[y0:y0 + 200, 90:990]; r[:] = cv2.add(cv2.multiply(r, cv2.merge([255 - a] * 3), scale=1 / 255.), c); break
    return im
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(FILM, 'out', story.TITLE + '.mp4')); os.makedirs(os.path.dirname(out), exist_ok=True); N = round(story.LENGTH * 30); F = sorted(int(f[:5]) for f in os.listdir(FR) if f.endswith('.jpg') and '.tmp' not in f); assert F == list(range(N)), f'{len(F)} of {N} frames are there; run render.py again'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', os.path.join(FILM, 'mix.wav'), '-map', '0:v', '-map', '1:a', *'-c:v libx264 -preset medium -crf 18 -maxrate 15M -bufsize 30M -pix_fmt yuv420p -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart'.split(), out + '.tmp.mp4'], stdin=subprocess.PIPE)
    for n in F: p.stdin.write(cv2.cvtColor(finish(cv2.imread(f'{FR}/{n:05d}.jpg'), n), cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(out + '.tmp.mp4', out); print('ok', out)
