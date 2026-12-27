#!/usr/bin/env bash
# One command to get ready:  bash setup.sh        (options: --voice installs the free voice; --people installs Blender's Python module, needed only for new characters or new sculpted props)
set -e
cd "$(dirname "$0")"
PIP="python3 -m pip install -q --break-system-packages"
python3 - 2>/dev/null <<"P" || $PIP numpy opencv-python-headless cairocffi embreex faster-whisper
import numpy, cv2, cairocffi, embreex, faster_whisper
P
command -v ffmpeg >/dev/null || { echo "ffmpeg is missing"; exit 1; }
command -v g++ >/dev/null || { echo "g++ is missing: apt-get install -y g++"; exit 1; }
mkdir -p ~/.fonts && cp -n fonts/*.ttf ~/.fonts/ 2>/dev/null || true; fc-cache -f ~/.fonts >/dev/null 2>&1 || true
EMB=$(python3 -c "import embreex,glob,os; d=os.path.dirname(os.path.dirname(embreex.__file__)); print(glob.glob(d+'/embreex.libs/libembree4*')[0])")
D=$(dirname "$EMB")
g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC -std=c++17 -I engine_include rt.cpp -o librt.so "$EMB" -Wl,-rpath,"$D" -Wl,--allow-shlib-undefined
[ -f sfx/snap.wav ] || python3 make_sfx.py
case " $* " in *" --voice "*) python3 -c "import kokoro_onnx" 2>/dev/null || $PIP kokoro-onnx;; esac
case " $* " in *" --people "*)  python3 -c "import bpy" 2>/dev/null || $PIP bpy;; esac
python3 - <<'P'
import eng, time; s = eng.Scene(); s.box((0, 0, 0), (2, 2, 2), 'wood', (200, 120, 60), eng.Ry(.6)); s.box((0, -1.1, 0), (9, .2, 9), 'paint', (120, 180, 110)); t = time.time()
im = eng.render(s, eng.cam((4, 3, 5), (0, 0, 0), 40), [eng.light('sun', (.5, .8, .4), (255, 230, 200), 3, .01)], 270, 480, 2); assert im.std() > 10; print('kit ready: engine works,', len(eng.CAST), 'people,', round(time.time() - t, 2), 's test picture')
P
