---
name: bf-render-kit
description: Make a finished vertical story Short entirely in code - blocky people, a furry monster, rooms, a street, free or paid voices, captions and a checked 1080x1920 MP4. No Roblox Studio, Blender or strong PC needed. Use to build, render, change or fix a video on the BlockFrame code route.
---

# BlockFrame render kit

A small 3D film workshop in Python and C++. It is the same kind of code route that made the Monster Under the Bed film, with an original starter cast, a starter monster and sounds made from maths.

## Needs
Linux with Python 3.10+, `g++` and `ffmpeg`: Claude with code execution has these; on Windows use WSL2 (Ubuntu). About 1 GB of free space. No graphics card.

## 1. Set up (1 to 5 minutes)
```bash
mkdir -p ~/film-work && cp -r <this skill>/kit <this skill>/examples ~/film-work/ && cd ~/film-work/kit && bash setup.sh --voice
```
Copy first: the skill folder may be read-only. The last line must say `kit ready`. If not, read `references/troubleshooting.md`.

## 2. First film: The Blink Rule (11 s)
Do this once with a new user before their own story. It proves the whole chain.
```bash
cd ~/film-work/examples/blink_rule
python3 ../../kit/freevoice.py                 # free voices (first run downloads about 120 MB)
python3 ../../kit/voice.py --nowhisper         # times every line
python3 ../../kit/look.py shots 4              # look at every shot, small
(setsid nohup python3 ../../kit/render.py > render.log 2>&1 &)      # 10 to 20 minutes on 2 cores; safe to stop and start again
python3 ../../kit/domix.py                     # sound
python3 ../../kit/finish.py "out/The Blink Rule.mp4" && python3 ../../kit/check.py "out/The Blink Rule.mp4"
```
`check.py` must end with `ALL GOOD`.

Next exercise: `examples/monster_over_bed.py` draws one big still with monster, person and blanket. Change it into the user's own idea.

## 3. Their film
1. Copy `examples/blink_rule` to `~/film-work/<name>` and work there. Commands become `python3 ../kit/...`.
2. Script approved first (bf-story, bf-hook, bf-retention). Write it into `story.py`.
3. `voice.py --draft` guesses the timing without any voice, so shots can be planned free of charge.
4. Voices: `freevoice.py`, or ElevenLabs files saved as `au/<line id>.mp3` (see `references/sound.md`). Then `voice.py`.
5. One function per shot in `direct.py`. Read `references/engine.md`, then copy the closest shot.
6. `look.py shots`, `look.py motion a b`, `look.py stills`. Fix until `references/checks.md` is clean. Show the user 3 big stills.
7. `look.py time` for the estimate, then render. A 50 s film takes about 1 to 1.5 hours on 2 cores. Work started in the background can stop when a reply ends, so stay and poll `render.log`; the same command carries on from where it stopped.
8. Mix, finish, check, then bf-review.

## Make it theirs
- New people: `bash setup.sh --people`, copy `kit/people/people.json`, change clothes, hair and colours, run `python3 kit/people/make.py mine.json <film>/data/cast.xz`, add names to `<film>/data/who.json`.
- New monster: copy `kit/monster.py` into the film folder and change fur, body balls, horns, eyes.
- The starter cast (Max, Pip, Nora, Gus, Ada, Otto) is for learning. Films stand out with their own cast.

## Never
Copy another channel's characters or scenes. Put API keys in the film folder. Publish for the user.
