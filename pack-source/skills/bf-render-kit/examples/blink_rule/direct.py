"""One function per shot. t = film second, s = seconds into the shot, u = 0..1 through the shot. Return (scene, camera, lights, look).
The trick of this film: the monster has a list of places (WHERE). It changes place only while Pip's eyes are shut (BLINK).
So the viewer reads the rule from the picture, with the sound off."""
from monster import *
BLINK = [.62, 1.30, 1.92]                                                                      # she shuts her eyes at these seconds
def shut(t): return max([max(0, 1 - abs(t - b) / .10) for b in BLINK] + [0])
WHERE = [(2.3, -5.0, .64), (1.7, -3.7, .74), (-2.6, -2.2, .84), (-.9, -.9, .95)]                # x, z, size after 0, 1, 2, 3 blinks
def room(t): sc = bedroom(); boards(sc); rug_flat(sc, t); return sc
def beast(sc, t, look, k=None, **a): x, z, q = WHERE[sum(t >= b for b in BLINK) if k is None else k]; Grumble(sc, T(x, 0, z) @ Ry(pi - .10 * x) @ S(q), look, t=0, **a)   # t=0: it is frozen
NIGHT = {**BED, 'expo': 1.0}
def face_light(x, y, z, k=46): return light('point', (x + 2, y + 4, z + 5), (255, 214, 160), k, .3, soft=5)
def s01(t, s, u):   # the rule, in the first frame: she looks at us, it is behind her, every blink brings it closer
    sc = room(t); beast(sc, t, (-.6, 3.0, 2.6), arm=min(1, .35 * sum(t >= b for b in BLINK)), open=.15 + .25 * sum(t >= b for b in BLINK))
    per(sc, 'Pip', T(-.7, 0, 3.2) @ Ry(pi), 'nervous' if t < 1.92 else 'worried', t=t, bl=min(1, shut(t) * 1.6), head=(0, .05 * sin(t * 5), .10 * sin(t * 4)), la=(.9, .1, -.5), ra=(.9, .1, .5))
    return sc, C(t, kf(t, (0, (-.4, 4.3, 12.4)), (2.2, (-.6, 4.0, 10.6)), e=ln), (-.7, 3.5, 0), 48), bed_lights(.85), NIGHT
def s02(t, s, u):   # brother sees it, sister does not: he is still, she rubs her eyes
    sc = room(t); beast(sc, t, (.9, 3, 2.6), k=3, arm=.8, open=.7); per(sc, 'Pip', T(1.05, 0, 2.7) @ Ry(pi - .35), 'worried', t=t, bl=1, tor=(.10, 0, 0), head=(.18, .06 * sin(t * 9), 0))
    per(sc, 'Max', T(-2.35, 0, 3.5) @ Ry(pi + .55), 'shock', t=t, op=.25, gx=.8, bl=0, la=(.3, .15, 0), ra=(.5 + .12 * sin(t * 13), .25, 0))
    for i in range(7): q = (t * .8 + i / 7) % 1; sc.add(prop('sph')['mesh'][0], T(1.05 + .7 * sin(i * 2.4 + t), 3.5 + 1.8 * q, 1.7 + .5 * cos(i * 1.9)) @ S(.05 + .11 * hsh(i, 2)), 'plastic', (206, 232, 250), flags=NOSHADOW)   # soap bubbles
    return sc, C(t, kf(t, (2.2, (1.6, 4.7, 13.4)), (4.4, (.2, 4.4, 12.2))), (-.6, 3.6, .8), 47), bed_lights(.85) + [face_light(-2.3, 3.5, 3.5, 30)], NIGHT
def s03(t, s, u):   # close on her, eyes shut; a paw comes down into the picture
    sc = room(t); x = kf(t, (4.4, 0), (6.1, 1)); per(sc, 'Pip', T(-.9, 0, 3.0) @ Ry(pi + .08), 'worried', t=t, bl=1, say='Pip', head=(-.10, 0, .30 * sin(t * 2.4)), la=(.7, .3, 0), ra=(.7, .3, 0)); Grumble(sc, T(-.6, 0, -.2 - .3 * (1 - x)) @ Ry(pi) @ S(1.0), (-.9, 3.2, 3.0), arm=.5 + .5 * x, open=.4 + .4 * x, t=t)
    return sc, C(t, kf(t, (4.4, (-.7, 3.8, 10.0)), (6.15, (-.8, 4.2, 10.6)), e=ln), kf(t, (4.4, (-.8, 3.3, 1)), (6.15, (-.8, 4.0, 1))), 44), bed_lights(.8), NIGHT
def s04(t, s, u):   # his lie: teeth, sweat, thumbs up
    sc = room(t); per(sc, 'Max', T(-.2, 0, 3.0) @ Ry(pi - .10), 'nervous', t=t, say='me', gx=.5 * (1 if t < 6.7 else -1), head=(0, .06, .05 * sin(t * 12)), ra=(1.2 + .05 * sin(t * 15), .1, 0), la=(.2, .15, 0))
    for i in range(3): q = (t * 1.1 + i / 3) % 1; sc.add(prop('sph')['mesh'][0], T(-.95 + .85 * i, 5.0 - 1.0 * q, 1.95) @ S(.07, .11, .07), 'plastic', (150, 214, 250), flags=NOSHADOW)
    return sc, C(t, kf(t, (6.15, (.2, 4.6, 10.4)), (7.35, (-.1, 4.5, 9.2)), e=ln), (-.2, 4.0, 2), 42), bed_lights(.9), NIGHT
CH = 8.18                                                                                       # the second of the "choo"
def s05(t, s, u):   # breath in, breath in, sneeze: body goes back twice, then forward hard
    sc = room(t); lean = kf(t, (7.35, 0), (7.62, -.20), (7.80, -.12), (8.05, -.40), (CH, .42, ), (8.6, .15), e=ease); per(sc, 'Pip', T(-.8, max(0, 1.2 * (t - CH) - 4 * (t - CH) ** 2) if t > CH else 0, 2.6) @ Ry(pi), 'shock' if t < CH else 'laugh', t=t, bl=1 if t >= CH - .05 else .0, say='Pip', tor=(lean, 0, 0), head=(lean * 1.1, 0, 0), la=(.3 - lean, .4, 0), ra=(.3 - lean, .4, 0)); Grumble(sc, T(-.6, 0, -1.5 if t < CH else -.7) @ Ry(pi) @ S(1.0), (-.8, 3, 2.6), arm=1 if t < CH else .7, open=.9 if t < CH else .2, t=t, lid=None if t < CH else .8); puff(sc, (-.8, 2.6, 4.2), seg(t, CH, CH + .45), 12, 1.6, (240, 246, 250), 2)
    return sc, C(t, kf(t, (7.35, (-.5, 3.8, 12.6)), (8.1, (-.7, 3.9, 11.4)), (8.9, (-.6, 4.4, 12.0))), (-.7, 3.9, .8), 48, sh=shake(t, CH, .22)), bed_lights(.85), NIGHT
def s06(t, s, u):   # nothing bad happens: it gives her a tissue
    sc = room(t); q = ease(seg(t, 8.9, 9.35)); Grumble(sc, T(1.15, 0, -1.0) @ Ry(pi + .30) @ S(.90), (-1.2, 3.2, 3.2), 'soft', open=.25 * voc('Grumble', t) * 2, arm=.62 + .05 * sin(t * 2), t=t); per(sc, 'Pip', T(-1.75, 0, 2.7) @ Ry(pi - .45), 'awe' if t < 9.6 else 'happy', t=t, gx=.7, gy=-.6, head=(-.12, 0, -.18), ra=(1.1 * q, .1, 0), la=(.2, .2, 0))
    p = (-.30 - .25 * q, 3.05 + .10 * sin(t * 3), 2.75); [sc.add(PAPER, T(p[0] + .06 * i, p[1] + .10 * i, p[2] - .05 * i) @ Rz(.25 - .35 * i) @ Ry(.3 * sin(t * 2 + i)) @ S(.95, .95, 2.2), 'paper', (252, 252, 250), seed=i) for i in range(2)]
    return sc, C(t, kf(t, (8.9, (.7, 4.5, 15.2)), (10.8, (.4, 4.6, 13.8)), e=ln), (.15, 4.1, 1), 47), bed_lights(1.0) + [face_light(-1.7, 3, 2.7, 26)], {**BED, 'expo': 1.1}
SHOTS = [(0, 2.2, s01), (2.2, 4.4, s02), (4.4, 6.15, s03), (6.15, 7.35, s04), (7.35, 8.9, s05), (8.9, 10.8, s06)]
