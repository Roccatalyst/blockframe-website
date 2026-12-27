"""Sheet of rendered frames, to watch the whole film in one look.   cd <film>; python3 <kit>/qa.py out.jpg cols width n1 n2 ... or a-b/step   (12 cols, width 180, step 3 shows everything)"""
import sys, cv2, numpy as np, os
out, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); N = []
for a in sys.argv[4:]:
    if '-' in a: r, st = (a.split('/') + ['1'])[:2]; p, q = map(int, r.split('-')); N += list(range(p, q + 1, int(st)))
    else: N.append(int(a))
o = []
for n in N:
    p = os.path.join(os.environ.get('FILM') or os.getcwd(), 'fr', f'{n:05d}.jpg')
    if not os.path.exists(p): continue
    im = cv2.resize(cv2.imread(p, cv2.IMREAD_REDUCED_COLOR_2), (w, w * 16 // 9), interpolation=cv2.INTER_AREA); cv2.putText(im, f'{n} {n / 30:.2f}', (4, 14), 0, .42, (0, 0, 0), 3); cv2.putText(im, f'{n} {n / 30:.2f}', (4, 14), 0, .42, (255, 255, 255), 1); o.append(im)
o += [np.zeros_like(o[0])] * ((-len(o)) % c); cv2.imwrite(out, np.vstack([np.hstack(o[i:i + c]) for i in range(0, len(o), c)]), [1, 88]); print(len(o), o[0].shape)
