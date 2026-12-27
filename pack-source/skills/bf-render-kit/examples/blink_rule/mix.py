"""Effects, cut to the picture: put(name, film second, dB, second of the hit inside the effect, rate). Hit times: python3 ../../kit/make_sfx.py prints them."""
from sound import *; from story import LENGTH
begin(LENGTH)
put('air', 0, -24, 0, b=LENGTH)                                              # room air all the way, so silence never sounds broken
for i, t in enumerate((.62, 1.30, 1.92)): put('blink', t - .05, -9); put('thud', t + .06, -5 + 2.5 * i, .10, 1.0 - .12 * i)
put('pop', 2.2, -12); [put('pop', 2.5 + .33 * i, -18, rate=1.2 + .2 * (i % 3)) for i in range(5)]
put('creak', 5.0, -9, 1.2, .8); put('growl', 5.6, -12, .8, .8); put('heart', 6.3, -6, .05); put('heart', 6.9, -6, .05)
put('sneeze', 8.18, 2, .30); put('thud', 8.22, 1, .10, .7); put('swish', 8.95, -10, .24); put('shimmer', 9.35, -13, .3)
mixdown(gain=dict(Grumble=1.0), hall=('Grumble',))
