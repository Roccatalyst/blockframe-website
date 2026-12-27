"""Look before you render.   cd <film>; python3 <kit>/look.py ...
  stills 1.2 3.4 ...      big stills at these film seconds        -> look_stills.jpg
  shots [n]               n frames of every shot (3)              -> look_shots.jpg
  motion a b [step]       every step-th frame (2) between seconds -> look_motion.jpg
  board                   captioned picture every half second     -> look_board_1.jpg ...
  time                    how long the full render will take"""
from acts import *; from direct import SHOTS; import time
CUT = shots(SHOTS); N = CUT[-1]; m = sys.argv[1] if len(sys.argv) > 1 else 'shots'; arg = sys.argv[2:]; T0 = time.time()
def tag(im, s, k=.5): cv2.putText(im, s, (5, 18), 0, k, (0, 0, 0), 4); cv2.putText(im, s, (5, 18), 0, k, (255, 255, 255), 1); return im
def sheet_(o, c, f): o = o + [np.zeros_like(o[0])] * (-len(o) % c); f = os.path.join(FILM, f); cv2.imwrite(f, np.vstack([np.hstack(o[i:i + c]) for i in range(0, len(o), c)]), [1, 90]); print(f, o[0].shape[:2], round(time.time() - T0), 's')
if m == 'stills': sheet_([tag(one_frame(SHOTS, min(N - 1, round(float(t) * FPS)), 450, 800, 4), t) for t in arg], min(5, len(arg)), 'look_stills.jpg')
elif m == 'shots':
    k = int(arg[0]) if arg else 3; sheet_([tag(one_frame(SHOTS, n, 270, 480, 1), f'{i + 1} {SHOTS[i][2].__name__} {n / FPS:.2f}') for i in range(len(SHOTS)) for n in [CUT[i] + int((CUT[i + 1] - 1 - CUT[i]) * j / max(1, k - 1)) for j in range(k)]], 9 if k == 3 else 8, 'look_shots.jpg')
elif m == 'motion': a, b, st = float(arg[0]), float(arg[1]), int(arg[2]) if len(arg) > 2 else 2; sheet_([tag(one_frame(SHOTS, n, 180, 320, 1), f'{n / FPS:.2f}', .4) for n in range(round(a * FPS), min(N, round(b * FPS)), st)], 14, 'look_motion.jpg')
elif m == 'board':
    from finish import WL, cap; o = []
    for n in range(0, N, FPS // 2):
        im = one_frame(SHOTS, n, 270, 480, 1); t = n / FPS
        for w, s, e, big in WL:
            if s <= t + .05 < e: c, a = [cv2.resize(q, (225, 50), interpolation=cv2.INTER_AREA) for q in cap(w, big)]; r = im[310:360, 22:247]; r[:] = cv2.add(cv2.multiply(r, cv2.merge([255 - a] * 3), scale=1 / 255.), c); break
        o.append(tag(im, f'{t:.1f}s'))
    [sheet_(o[k:k + 35], 7, f'look_board_{k // 35 + 1}.jpg') for k in range(0, len(o), 35)]
elif m == 'time':
    tot = 0
    for i in range(0, len(SHOTS), 3): t = time.time(); one_frame(SHOTS, (CUT[i] + CUT[i + 1]) // 2, 900, 1600, 4); d = time.time() - t; tot += d * (CUT[min(len(SHOTS), i + 3)] - CUT[i]); print(f'{SHOTS[i][2].__name__}:{d:.1f}s', end=' ', flush=True)
    print(f'\nfull render about {tot / 60:.0f} minutes for {N} frames')
else: print(__doc__)
