"""Starter sound effects, made from maths (no recordings, no paid service), so you may use and change them freely.
python3 make_sfx.py      writes sfx/*.wav. Better sounds of your own: put a file with the same name in <film>/sfx/."""
import os, wave, numpy as np
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); R = np.random.default_rng(7); T = lambda d: np.arange(int(d * SR)) / SR; HIT = {}
def noise(d, lo=20, hi=12000):
    x = R.normal(size=int(d * SR)); X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)); x = np.fft.irfft(X, len(x)); return x / np.abs(x).max()
def tone(d, f0, f1=None, k=1.): t = T(d); f = f0 if f1 is None else f0 * (f1 / f0) ** ((t / d) ** k); return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR)
def dec(d, tau, at=.002): t = T(d); return np.minimum(t / at, 1) * np.exp(-t / tau)
def put(d, *parts):
    o = np.zeros(int(d * SR))
    for at, x, g in parts: i = int(at * SR); x = x[:len(o) - i]; o[i:i + len(x)] += x * g
    return o
def save(n, x, hit): x = x / np.abs(x).max() * .85; k = 240; x[-k:] *= np.linspace(1, 0, k); w = wave.open(os.path.join(HERE, 'sfx', n + '.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close(); HIT[n] = hit
def main():
    os.makedirs(os.path.join(HERE, 'sfx'), exist_ok=True)
    save('snap', put(.4, (.10, noise(.25, 700) * dec(.25, .02), 1), (.10, tone(.2, 320, 120) * dec(.2, .04), .8)), .10)
    save('thud', put(.9, (.10, tone(.7, 105, 38) * dec(.7, .16), 1), (.10, noise(.3, 60, 900) * dec(.3, .05), .5)), .10)
    save('pop', tone(.14, 260, 980, .6) * dec(.14, .035), .0)
    save('swish', noise(.5, 500, 6000) * np.exp(-((T(.5) - .24) / .085) ** 2), .24)
    save('chomp', put(1.0, (.30, noise(.3, 300, 5000) * dec(.3, .04), 1), (.30, tone(.4, 150, 60) * dec(.4, .09), 1), *[(.34 + .045 * i, noise(.08, 900) * dec(.08, .012), .4) for i in range(5)]), .30)
    t = T(1.8); g = (.55 + .45 * np.sign(np.sin(2 * np.pi * 23 * t + 2 * np.sin(t * 7)))) * (tone(1.8, 74, 52) + .5 * tone(1.8, 111, 78) + .5 * noise(1.8, 60, 700)); save('growl', g * np.sin(np.pi * t / 1.8) ** .6, .8)
    t = T(2.4); c = np.zeros(len(t)); p = np.cumsum(R.uniform(.010, .045, 110)); [c.__setitem__(slice(int(q * SR), int(q * SR) + 900), c[int(q * SR):int(q * SR) + 900] + (noise(.02, 500, 3500)[:900] * np.exp(-np.arange(900) / 160.))) for q in p if q < 2.3]; save('creak', c * np.sin(np.pi * t / 2.4) ** .5, 1.2)
    save('rumble', noise(2.2, 25, 130) * np.sin(np.pi * T(2.2) / 2.2), 1.1)
    save('gulp', put(.7, (.10, tone(.18, 190, 70) * dec(.18, .08), 1), (.30, tone(.16, 90, 240) * dec(.16, .06), .8)), .10)
    save('sneeze', put(.9, (.30, noise(.5, 900, 9000) * dec(.5, .10), 1), (.30, tone(.25, 520, 210) * dec(.25, .08), .5)), .30)
    save('blink', put(.2, (.0, tone(.09, 900, 1500) * dec(.09, .02), 1), (.07, tone(.09, 1500, 800) * dec(.09, .02), .7)), .0)
    save('shimmer', put(1.6, *[(.06 * i, tone(1.2, f) * dec(1.2, .35), .5) for i, f in enumerate((1047, 1319, 1568, 2093, 2637))]), .30)
    save('heart', put(1.0, (.05, tone(.25, 72, 44) * dec(.25, .07), 1), (.33, tone(.25, 62, 40) * dec(.25, .07), .7)), .05)
    save('step', put(.25, (.02, noise(.12, 120, 1800) * dec(.12, .02), 1), (.02, tone(.12, 130, 70) * dec(.12, .03), .6)), .02)
    save('bell', sum(tone(2.0, f) * dec(2.0, d) * g for f, d, g in ((660, .7, 1), (1322, .5, .6), (1990, .3, .4), (2650, .2, .3))), .0)
    a = noise(30, 30, 260); save('air', a * (.8 + .2 * np.sin(T(30) * .9)), .0)
    print('effects and the second of their hit:', ' '.join(f'{n}={h}' for n, h in HIT.items()))
if __name__ == '__main__': main()
