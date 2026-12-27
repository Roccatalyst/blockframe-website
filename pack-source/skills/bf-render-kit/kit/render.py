"""Full render, one JPEG per frame, safe to stop and start again.   cd <film>; python3 <kit>/render.py [first-last]"""
from acts import *; from direct import SHOTS; import story, time
N = shots(SHOTS)[-1]; assert N == round(story.LENGTH * FPS), f'shots end at frame {N}, story.LENGTH says {story.LENGTH * FPS:.0f}'
a, b = [int(q) for q in sys.argv[1].split('-')] if len(sys.argv) > 1 else (0, N - 1); OUT = os.path.join(FILM, 'fr'); os.makedirs(OUT, exist_ok=True); T0 = time.time(); k = 0; todo = [n for n in range(a, b + 1) if not os.path.exists(f'{OUT}/{n:05d}.jpg')]
for n in todo:
    p = f'{OUT}/{n:05d}'; cv2.imwrite(p + '.tmp.jpg', one_frame(SHOTS, n, 900, 1600, 4), [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111]); os.replace(p + '.tmp.jpg', p + '.jpg'); k += 1
    if k % 20 == 0: q = (time.time() - T0) / k; print(f'frame {n}, {q:.2f} s each, {q * (len(todo) - k) / 60:.0f} min left', flush=True)
print('DONE', k, 'frames', round((time.time() - T0) / 60, 1), 'min', flush=True)
