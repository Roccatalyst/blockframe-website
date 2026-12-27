"""One still: a giant monster over the bed, a small person, a blanket between them. Threat, victim and shield in one picture.
cd ~/film-work/kit && PYTHONPATH=. python3 ../examples/monster_over_bed.py      writes monster_over_bed.jpg
Practice: change who is in danger, the monster and the shield until it is your own idea."""
from monster import *; import cv2
sc = bedroom(); boards(sc); put(sc, 'bed', T(0, 0, 0) @ Ry(pi))
per(sc, 'Pip', T(0, 1.35, -1.9) @ Ry(pi), 'shock', t=1, op=.6, ll=(1.45, .08, 0), rl=(1.45, .08, 0), la=(.8, .1, 0), ra=(.8, .1, 0))                 # sits up in bed
sc.add(drape(), T(0, 0, .6), 'cloth', (255, 255, 255), tex=TX['blanket'], flags=UVTEX, ts=(3, 3, 3))                                                   # blanket over the legs
Grumble(sc, T(0, 0, -5.2) @ Ry(pi), (0, 3.5, 0), 'mean', open=.6, arm=.8, t=1)                                                                         # behind her, claws up
cv2.imwrite('monster_over_bed.jpg', render(sc, C(0, (0, 6.4, 11.5), (0, 4.2, -1), 50), bed_lights(.9), 1080, 1920, 4, **BED)); print('monster_over_bed.jpg')
