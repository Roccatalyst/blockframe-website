# Engine: writing direct.py

Contents: 1 a shot, 2 space and size, 3 time helpers, 4 people, 5 touching and holding, 6 things, 7 floors, ribbons, eyes, 8 debris, 9 street, 10 camera, 11 light and look, 12 pictures and textures, 13 new people and props, 14 speed

Everything below comes with `from acts import *` (add `from town import *` for the street, `from pose import cradle` for carrying). It is a small path tracer: one bounce of light, real shadows, fine surface detail, about 1.7 to 2.6 s per full-size frame on two cores.

## 1. A shot

```python
def s07(t, s, u):                      # t film second, s seconds into the shot, u 0..1 through the shot
    sc = bedroom(); boards(sc)         # a fresh scene every frame: place, then floor, then people and things
    per(sc, 'Pip', T(0, 0, 1) @ Ry(pi), 'shock', op=.8, t=t)
    return sc, C(t, kf(t, (8.7, (0, 5, 10)), (9.9, (0, 4.6, 8.6)), e=ln), (0, 2.6, 0), 44), bed_lights(.8), BED
SHOTS = [(0, 2.2, s01), ...]           # start, end, function; no gaps; the last end equals LENGTH in story.py
```

Nothing is remembered between frames. Everything is a function of `t`, which is why a render can stop, start and be repeated in any order. For continuity between shots, use the same numbers in both.

## 2. Space and size

y is up. The camera normally looks towards -z, so +z is nearer. One unit is one Roblox stud: an adult is about 5.4 tall, Pip 4, a door 7.2.

`T(x, y, z)` move, `S(k)` or `S(x, y, z)` size, `Rx Ry Rz(radians)` turn; join with `@`, read from right to left. `frame(foot, up, face)` builds a stand for a body in any direction: feet at `foot`, body along `up`, face towards `face` (lying, falling, being pulled). `mixM(A, B, q)` blends two stands.

A person with `Ry(pi)` faces the camera, `Ry(pi + a)` turns to screen right, `Ry(pi - a)` to screen left.

## 3. Time helpers

`kf(t, (time, value), ..., e=ease)` keys for numbers or points; `e` is `ease` (soft), `ln` (even), `fast` (hit), `slow` (heavy start), or your own function. `seg(t, a, b)` 0..1 between two times, `ease(q)`, `back(q)` pops past the end and returns, `bump(t, a, b)` one hill, `shake(t, when, strength, length=.35)` for `C(..., sh=)`. `hsh(a, b, c)` a fixed random number 0..1. `sin cos pi`. `TL['bed']` gives `[id, start, end, words]` of a line, so key times can follow the voice.

## 4. People

```python
per(sc, name, stand, face, op=0, t=t, say=None, gx=0, gy=0, tor=(0,0,0), head=(0,0,0), la=(.05,.07,0), ra=(.05,.07,0), ll=(0,0,0), rl=(0,0,0),
    bob=0, aimL=None, aimR=None, hide=(), loud=1, tear=0, idle=1, bl=None, sway=None, foot=False)
```

- names: Max, Pip, Nora, Gus, Ada, Otto, N1 to N4 (neighbours). See `kit/data/who.json` for size, look, voice.
- faces: neutral happy shock worried sad determined awe laugh sleep dead smug dizzy nervous. `op` opens the mouth 0..1. `say='me'` moves the mouth with that speaker's voice (the speaker name from `story.py`, not the person's name). `gx`, `gy` move the pupils (-1..1), `tear=1` cries, `bl=1` closes the eyes; blinking is automatic.
- angles in radians: `tor` and `head` are (forward or down, sideways, turn), arms and legs are (forward, outward, twist). Arm forward 1.57, straight up 2.9; sitting legs `(1.45, .08, 0)`. When both arms go up, a negative outward value brings the hands together.
- `idle` breathing and head sway, keep it above .4. `sway` swings strings and hair.
- `foot=True` one shoe off, sock on. `BARE['Gus'] = [...]` socks for the whole film, see `acts.py`.
- walking: `x = -4 + 5 * s` for the stand and `**gait('Pip', 5 * s)` for the limbs: give it the distance walked and the feet hardly slide (`a=.9` for running, longer steps). `walk(phase, a)` is the raw swing for walking on the spot.

## 5. Touching and holding

After `per(...)`: `A['Max'].hand('RArm')` is the world point of a hand, `A['Max'].M['Head']` the stand of a body part (put hats and socks there). `aimR=point` turns the arm so the hand points at a world point; the hand itself always sits 1.62 * size from the shoulder, so the target has to be at that distance to be touched. `cradle(sc, t, stand)` one person carries Pip. For handshakes, place both bodies from arm length first, then aim both hands at the same point.

## 6. Things

```python
sc.box((x, y, z), (w, h, d), 'wood', (150, 96, 54), Rz(.1), r=.05)       # the work horse: a rounded box, centre and size
put(sc, 'duck', T(0, 0, 2) @ Ry(.4) @ S(.8))                               # a ready prop, stands on y = 0; col=(r, g, b) recolours it
sc.add(prop('sph')['mesh'][0], T(0, 3, 0) @ S(.5), 'gold', (244, 204, 96)) # a ball
```

- materials: skin cloth knit denim puffer leather rubber hair fur gold wood paint wall carpet paper plastic metal sock eye dark stone blanket, and `flat` for things that shine.
- extra options for any piece: `ts=(a, a, a)` size of the surface detail (raise it on tiny things, lower on huge), `seed=` another piece of wood, `par=(glow, pattern, count, 0)` with `col2=lin((r, g, b))`: pattern 1 sock stripes, 2 plaid, 3 dots, 4 checks, 5 level stripes; `flags=NOSHADOW | NOGI` for lamps and far things.
- props with rough size: bframe wheel hbar (bike parts, or `bike(sc, stand)`), teddy robot car rocket ball chest blk0..4 (toys, 0.7 to 3), sock0..2, bed 4.5 x 6.6, pillow, ntable, lamp, shelf 3.8 x 7, chair, sofa 7.4, tv, pad (game controller), basket, mug, plant, door 3.2 x 7.2, stairs, key remote umb glass mitt spoon coin phone slip dslip (slippers), eyeball lid ring tooth0..3 throat (for creatures).
- stacks of boxes with small colour changes look better than one smooth shape. `kit/town.py` builds a whole house from about 200.

## 7. Floors, ribbons, eyes

- `boards(sc, x0, x1, z0, z1, H=None, mouth=None, hole=None)` a floor of single boards. `H=lambda x, z: height` bends it (`bmp(x, z, height, width)` is one bump); put toys on `H(x, z)`. `hole=(x, z, half width, half depth)` leaves a dark gap. `mouth=dict(x=, z=, a=half width, b=half depth, open=0..1.4, lip=, swell=, chew=)` opens it with board teeth.
- `creature(sc, mouth)` floor with throat and eyes, `peep(...)` two eyes coming through the boards, `big_floor(sc, floorq(t, ...))` a wall-size face (floorq is a dict like `mouth`).
- `eye(sc, centre, size, look_at_point, lid=.2, ang=)` one eye with wooden lids: put it on anything to make it alive.
- `Ribbon(points, half_widths, side=, cup=, thick=).draw(sc)` a carpet, tongue, scarf or rope along a path.

## 8. Debris

`chips(sc, point, seconds_since_hit, count, seed, speed, col=(...))`, `puff(sc, point, 0..1, count, size)`, `spray(sc, point, seconds, count, seed, direction, speed_range, cone, sizes, gravity, duration, ground=)` flying socks, `zzz(sc, point, t)` sleep letters. All work backwards in time too, because they only depend on the seconds you pass.

## 8b. Monster

`from monster import *` gives `Grumble(sc, stand, look, mood='mean' | 'soft', open=0..1, arm=0..1, t=t, lid=None)`. `stand` works like a person's: `Ry(pi)` faces the camera. It is about 8 units tall at size 1. `t=0` freezes it. `ball(centre, radii, tufts, length)` covers any ball with hanging fur: build your own creature from three or four. `drape(...)` returns a blanket sheet that lies over a person in bed. `examples/monster_over_bed.py` shows bed, person, blanket and monster in one picture: start from it for any under-the-bed story.

## 9. Street

`street(t, mood='day' | 'dusk' | 'night')` with `day_lights()`, `DAY` and so on. Pavement z 1.5 to 4.5, road 5 to 15, gardens behind z 1, house fronts at z -11, other side mirrored. Single pieces for new places: `house tree bush fence lamp_post mailbox(sc, stand, colour, jaw=0..1) sky`.

## 10. Camera

`C(t, eye, look_at, lens, roll=0, k=.022, sh=0)`: always use this one, it adds the hand-held sway. Give `eye` and `look_at` as `kf(...)` so it travels.

## 11. Light and look

`light('point', pos, colour, strength, rad, soft=)` falls off with distance squared: 90 at 8 units is a bright room. `light('sun', direction_to_the_sun, colour, 1.5 to 3)`. `light('spot', pos, colour, 100 to 300, rad, d=direction, co=cos outer, ci=cos inner)`. `rad` softens the shadow edge, `noshadow=1` is a cheap fill. The look is a dict: `amb` (sky, horizon, ground colours) with `ak` strength, `fill` light from the camera, `fog` (colour, thickness, height, falloff, amount), `expo`, `sat`. Change one with `{**BED, 'expo': 1.2}`.

## 12. Pictures

Draw with cairo: `s, g = art.cv(512, 640)`, draw on `g` (`art.C(g, colour)`, `art.text(g, 'DAD', x, y, size, colour)`, `art.star`), then `tex = texu(art.out(s))` once at the top of the file, and hang it with `pic(sc, tex, stand, width, height)`. `flags=ALPHA | NOSHADOW` cuts out clear parts. Signs, notes, screens, labels: always drawn, never typed letters in 3D.

## 13. New people and props

`bash setup.sh --people` installs Blender's Python module (no window). Then write the person into a json like `kit/people/people.json` (the words are explained at the top of `body.py`) and run `python3 ../kit/people/make.py mine.json data/cast_mine.xz`; under a second per person. Add size, idle, look and voice in `<film>/data/who.json`. The film finds both by itself. If the person will come back, put both files into `kit/data`. Sculpted props: copy `kit/people/props.py`.


## 14. Speed

A place is built once and cached, so put everything that never moves into a `_static` function. Time grows with the number of lights and with fur, not much with the number of pieces (28,000 on the street). Look at small stills first; full size only in the render.
