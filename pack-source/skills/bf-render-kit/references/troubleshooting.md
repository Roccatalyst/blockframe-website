# Troubleshooting

| You see | Do |
|---|---|
| `g++ is missing` | Ubuntu or WSL: `sudo apt-get install -y g++ ffmpeg` |
| `pip` refuses (externally managed) | `setup.sh` already passes `--break-system-packages`; on your own PC use a virtual environment: `python3 -m venv v && . v/bin/activate` and run `setup.sh` again |
| `kit ready` never shows | run `bash -x setup.sh`, give Claude the last 20 lines |
| Voice download fails | the network blocks GitHub releases. Allow it, or record lines yourself as `au/<line id>.wav` |
| Speech model download fails | give every line its own file and use `voice.py --nowhisper` |
| `shots end at frame X, story.LENGTH says Y` | the last shot in `SHOTS` must end at `LENGTH` |
| `N of M frames are there` | run `render.py` again, it fills the gaps |
| Fixed a shot but nothing changed | delete that shot's frames in `fr/` first |
| Picture is black or grey | no light near the people; add a warm point light |
| Render is slow | fewer lights, less fur, or fewer shots with the street |
| Workspace was reset | run the same commands again; keep a copy of the film folder in your project |
