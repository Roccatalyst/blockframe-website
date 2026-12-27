"""Voices and effects: read, change, place, mix. A film's mix.py does  from sound import *  and then calls put(...) and mixdown(...)."""
import glob, json, os, subprocess, sys, wave, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.abspath(os.environ.get('FILM') or os.getcwd()); SR = 48000
def read(f):   # any sound file -> mono floats at 48 kHz
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True); assert p.returncode == 0, p.stderr.decode()[-300:]; return np.frombuffer(p.stdout, 'f4').copy()
def stems():   # one track per speaker, already on film time: au/stem_<who>.npy (or .ogg)
    D = {}
    for f in sorted(glob.glob(os.path.join(FILM, 'au', 'stem_*.ogg'))): D[os.path.basename(f)[5:-4]] = read(f)
    for f in sorted(glob.glob(os.path.join(FILM, 'au', 'stem_*.npy'))): D[os.path.basename(f)[5:-4]] = np.load(f, allow_pickle=False).astype('f4')
    return D
def env(x, w): h = int(w * SR); m = len(x) // h; return np.sqrt((x[:m * h].reshape(m, h) ** 2).mean(1))
def filt(x, lp=None, hp=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if lp: X *= 1 / (1 + (f / lp) ** 4)
    if hp: X *= 1 - 1 / (1 + (f / hp) ** 4)
    return np.fft.irfft(X, len(x)).astype('f4')
_L = {}
def load(n):   # an effect by name: the film's own sfx folder first, then the kit's; loudest part at -18 dB
    if n not in _L:
        f = [p for d in (FILM, HERE) for p in sorted(glob.glob(os.path.join(d, 'sfx', n + '.*')))]; assert f, f'no effect called {n}'; x = read(f[0]); _L[n] = x / (env(x, .02).max() + 1e-9) * 10 ** (-18 / 20)
    return _L[n]
def begin(length): global B, N; N = int(length * SR); B = np.zeros((N, 2), 'f4')
def put(n, t, db=0., at=0., rate=1., a=0., b=None, fi=.004, fo=.04, lp=None, hp=None, pan=0., rev=False):
    """play effect n so that its second `at` (the moment of the hit) lands on film second t; a..b is the part used; rate bends pitch and speed"""
    x = load(n); b = len(x) / SR if b is None else b; s = x[int(a * SR):int(b * SR)]; i = np.arange(0, len(s) - 1, rate); s = np.interp(i, np.arange(len(s)), s).astype('f4')
    if rev: s = s[::-1]
    if lp or hp: s = filt(s, lp, hp)
    k = min(len(s) // 2, int(fi * SR)); s[:k] *= np.linspace(0, 1, k); k = min(len(s) // 2, int(fo * SR)); s[-k:] *= np.linspace(1, 0, k) if k else 1; o = int((t - (at - a) / rate) * SR); c = 0
    if o < 0: c = -o; o = 0
    s = s[c:c + max(0, N - o)] * 10 ** (db / 20); B[o:o + len(s), 0] += s * min(1, 1 - pan); B[o:o + len(s), 1] += s * min(1, 1 + pan)
def mixdown(gain={}, hall=(), out='mix.wav'):
    """voices on top, effects step back while someone talks; hall = speakers who get a big-room echo; result at -14 LUFS"""
    V = np.zeros(N, 'f4'); H = np.zeros(N, 'f4'); D = {n: x[:N] for n, x in stems().items()}
    for n, x in D.items(): V[:len(x)] += x * gain.get(n, 1.)
    top = env(V, .05).max(); V *= 10 ** (-10 / 20) / (top + 1e-9); h = 240; e = np.sqrt((V[:N // h * h].reshape(-1, h) ** 2).mean(1)); e = np.clip(e / (np.percentile(e[e > 1e-3], 60) if (e > 1e-3).any() else 1), 0, 1); g = np.zeros_like(e); s = 0.
    for i, q in enumerate(e): s = max(q, s * .966); g[i] = s
    duck = np.interp(np.arange(N), np.arange(len(g)) * h, 1 - .56 * g)[:, None]; fl = filt(V, hp=75)
    for n in hall:
        x = D[n] / (np.abs(D[n]).max() + 1e-9) * np.abs(V).max()
        for d, k in ((.043, .22), (.087, .16), (.151, .10), (.233, .06)): o = int(d * SR); m = min(N - o, len(x)); H[o:o + m] += x[:m] * k
    M = B * duck * 1.55 + (fl + H * .8)[:, None]; pk = np.abs(M).max(); M = np.tanh(M / max(pk, 1) * 1.25) / np.tanh(1.25) * .9; raw = os.path.join(FILM, 'mix_raw.wav'); w = wave.open(raw, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((M * 32767).clip(-32768, 32767).astype('<i2').tobytes()); w.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=140:makeup=1.5,loudnorm=I=-14:TP=-1.2:LRA=8', '-ar', '48000', os.path.join(FILM, out)], check=True); os.remove(raw)
    r = lambda x, t: 20 * np.log10(np.sqrt((x[int(t * SR):int((t + .5) * SR)] ** 2).mean()) + 1e-6); print('effects / voice in dB:', ' '.join(f'{t:.0f}s:{r(B * duck, t):.0f}/{r(V, t):.0f}' for t in np.arange(0, N / SR - .5, 2.))); print('wrote', out)
