"""Voices -> film time.   cd <film>; python3 <kit>/voice.py
Reads story.py (LINES, VOICE, NARRATOR). Sound files go in au/: one long take of the narrator as au/<narrator>.mp3 and one file per line for everybody else as au/<line id>.mp3
(a narrator line that has its own file uses that file: good for retakes). Writes au/stem_<who>.npy, au/tl.json (when every line starts and ends), au/words.json (when every word is said).
--draft: no sound files yet; every line gets a guessed length and a hum, so pictures, captions and the storyboard can be tested before any voice is paid for.
--nowhisper: no speech model at hand; word times then come from au/<file>.words.json (fetch.py writes it) or are spread by length."""
from sound import *
import difflib, re
sys.path.insert(0, FILM); from story import LINES, VOICE, NARRATOR
AU = os.path.join(FILM, 'au'); os.makedirs(AU, exist_ok=True); DRAFT = '--draft' in sys.argv; PLAIN = DRAFT or '--nowhisper' in sys.argv; key = lambda w: re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'"))
def path(n): return next((p for e in ('mp3', 'wav', 'ogg', 'm4a') if os.path.exists(p := os.path.join(AU, f'{n}.{e}'))), None)
_m = None
def hear(x, name):   # [word, start, end] of a sound: speech model, remembered between runs; else the times that came with the file; else nothing
    global _m
    if PLAIN: f = os.path.join(AU, name + '.words.json'); return json.load(open(f)) if os.path.exists(f) else []
    c = os.path.join(AU, 'heard.json'); H = json.load(open(c)) if os.path.exists(c) else {}; k = f'{name}:{len(x)}:{float(np.abs(x).sum()):.1f}'
    if k not in H:
        from faster_whisper import WhisperModel
        if _m is None: _m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=os.cpu_count())
        y = np.interp(np.arange(0, len(x) - 1, 3.), np.arange(len(x)), filt(x, lp=7000)).astype('f4'); s, _ = _m.transcribe(y, word_timestamps=True, beam_size=5, condition_on_previous_text=False); H[k] = [(w.word.strip(), round(w.start, 3), round(w.end, 3)) for g in s for w in g.words]; json.dump(H, open(c, 'w'))
    return H[k]
def change(x, pitch, tempo):
    f = [f'asetrate={int(SR * pitch)},aresample={SR}'] * (pitch != 1) + [f'atempo={tempo}'] * (tempo != 1)
    if not f: return x
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', ','.join(f), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], input=x.astype('f4').tobytes(), capture_output=True, check=True).stdout, 'f4').copy()
def match(S, R):   # script words -> heard word numbers (first, last), also where the model heard something else
    a, b = [key(w) for w in S], [key(w[0]) for w in R]; o = [None] * len(S)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        for q in range(i1, i2): o[q] = (j1 + q - i1, j1 + q - i1) if tag == 'equal' else (min(j1 + (q - i1) * max(1, j2 - j1) // (i2 - i1), len(R) - 1), max(j1, min(j2, len(R)) - 1) if q == i2 - 1 else min(j1 + (q - i1) * max(1, j2 - j1) // (i2 - i1), len(R) - 1))
    return o
own = {} if DRAFT else {i: path(i) for i, w, s, g in LINES if path(i)}; take = [] if DRAFT else [l for l in LINES if l[1] == NARRATOR and l[0] not in own]; cut = {}
for i, w, s, g in LINES: assert DRAFT or i in own or w == NARRATOR, f'no sound file au/{i}.mp3 for the line "{s}"'
if take:
    f = path(NARRATOR); assert f, f'need au/{NARRATOR}.mp3 (one long take)'; nar = read(f); R = hear(nar, NARRATOR); assert R, f'no word times for au/{NARRATOR}.mp3: run without --nowhisper, or give every line its own file'
    e = np.sqrt(np.convolve(nar ** 2, np.ones(480) / 480, 'same'))[::48]; th = .012 * float(np.abs(nar).max()) / .5; L = len(nar) / SR; S = [w for l in take for w in l[2].split()]; o = match(S, R); p = 0; rng = []
    for l in take: n = len(l[2].split()); rng.append((o[p][0], o[p + n - 1][1])); p += n
    def gap(j):   # longest silence between heard word j and the next one
        A, C = int((R[j][1] + .1) * 1000), int(R[j + 1][2] * 1000); z = np.where(e[A:C] < th)[0]
        if not len(z): m = (R[j][2] + R[j + 1][1]) / 2; return m, m
        r = max((q for q in np.split(z, np.where(np.diff(z) > 1)[0] + 1) if len(q)), key=len); return (A + r[0]) / 1000, (A + r[-1]) / 1000
    for l, (i, j) in zip(take, rng): s0 = max(0, (gap(i - 1)[1] if i else 0.) - .02); e0 = min(L, (gap(j)[0] if j + 1 < len(R) else L) + .05); cut[l[0]] = (nar[int(s0 * SR):int(e0 * SR)], s0, R[i:j + 1])
t = 0.; parts, tl, spread = [], [], []
for i, who, s, g in LINES:
    s0, Q = 0., []
    if DRAFT: d = max(.35, .0428 * sum(len(key(w)) + 1.6 for w in s.split())); q = np.arange(int(d * SR)) / SR; x = (.10 * np.sin(q * 2 * np.pi * 170) * np.abs(np.sin(q * np.pi * 4.6))).astype('f4')
    elif i in cut: x, s0, Q = cut[i]
    else: x = read(own[i]); Q = hear(x, i) if PLAIN else []; z = np.where(np.abs(x) > .02 * np.abs(x).max())[0]; s0 = max(0, z[0] / SR - .02); x = x[int(s0 * SR):z[-1] + int(.06 * SR)]
    if not DRAFT: x = change(x, *VOICE[who])
    f = min(240, len(x) // 4); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); d = len(x) / SR; parts.append((t, x, who)); tl.append((i, round(t, 3), round(t + d, 3), s)); W = s.split(); r = VOICE[who][0] * VOICE[who][1]
    if Q: spread += [(w, round(t + max(0, a - s0) / r, 3), round(t + min(d, (b - s0) / r), 3)) for w, a, b in Q]
    else: c = np.cumsum([0] + [len(key(w)) + 1.6 for w in W]); spread += [(w, round(t + d * a / c[-1], 3), round(t + d * b / c[-1], 3)) for w, a, b in zip(W, c[:-1], c[1:])]
    t += d + g
END = tl[-1][2]; D = {}; [os.remove(f) for f in glob.glob(os.path.join(AU, 'stem_*'))]
for a, x, who in parts: D.setdefault(who, np.zeros(int((END + 1.5) * SR), 'f4')); k = int(a * SR); D[who][k:k + len(x)] += x
for n, x in D.items(): np.save(os.path.join(AU, f'stem_{n}.npy'), x)
json.dump(dict(end=END, lines=tl), open(os.path.join(AU, 'tl.json'), 'w'), indent=0)
W = spread
if not PLAIN:
    mix = sum(D.values()); W = hear(mix / np.abs(mix).max() * .8, 'film'); a, b = [key(w) for l in LINES for w in l[2].split()], [key(w[0]) for w in W]; bad = [(' '.join(a[i1:i2]) or '(nothing)', ' '.join(b[j1:j2]) or '(nothing)') for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if tag != 'equal']; print('a stranger would hear:', 'every word right' if not bad else '; '.join(f'"{p}" as "{q}"' for p, q in bad))
json.dump(W, open(os.path.join(AU, 'words.json'), 'w')); n = sum(len(l[2].split()) for l in LINES)
for l in tl: print(f'{l[0]:9}{l[1]:6.2f} -{l[2]:6.2f}  {l[3]}')
print(f'{n} words in {END:.1f} s = {n / END:.2f} words a second (aim 3.8 to 4.4); film length {END + .15:.2f} s or more' + ' (DRAFT: guessed times, humming voices)' * DRAFT)
