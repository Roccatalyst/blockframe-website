"""Free voices, no account: Kokoro (open model, Apache 2.0). Good for learning and drafts; paid voices act better.
python3 <kit>/freevoice.py            speaks every line in story.py into au/<line id>.wav with word-safe timing
story.py:  FREE = dict(me=('am_puck', 1.15), Pip=('af_bella', 1.2))       voice name and speed for every speaker
python3 <kit>/freevoice.py --list     all voice names"""
import os, sys, wave, urllib.request, numpy as np
FILM = os.path.abspath(os.environ.get('FILM') or os.getcwd()); sys.path.insert(0, FILM); D = os.path.expanduser('~/.cache/blockframe-voice'); os.makedirs(D, exist_ok=True)
URL = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
for f in ('kokoro-v1.0.int8.onnx', 'voices-v1.0.bin'):
    p = os.path.join(D, f)
    if not os.path.exists(p): print('downloading', f, '(once)', flush=True); urllib.request.urlretrieve(URL + f, p + '.part'); os.replace(p + '.part', p)
from kokoro_onnx import Kokoro
K = Kokoro(os.path.join(D, 'kokoro-v1.0.int8.onnx'), os.path.join(D, 'voices-v1.0.bin'))
if '--list' in sys.argv: print(' '.join(sorted(K.get_voices()))); sys.exit()
from story import LINES, FREE
os.makedirs(os.path.join(FILM, 'au'), exist_ok=True)
for i, who, s, g in LINES:
    v, sp = FREE[who]; x, sr = K.create(s, voice=v, speed=sp, lang='en-us'); f = os.path.join(FILM, 'au', i + '.wav'); w = wave.open(f, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close(); print(f'{i:9}{len(x) / sr:5.2f} s  {v}  {s}')
