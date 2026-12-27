# 10. Edit and export

**You finish with:** one MP4 ready for all three apps.

## Format
1080 x 1920, 30 fps, H.264, yuv420p, AAC 48 kHz stereo, about -14 LUFS. On the code route `finish.py` does all of this and `check.py` proves it.

## Pace
Aim for a purposeful change every 1 to 3 seconds: a new shot, a new face, a new size, something entering. Our Monster film cuts about every 1.25 s. Fast is not the goal. If a viewer must read a face or a clue, hold it.

| Cut on | Avoid |
|---|---|
| the first word of a line | the middle of a word |
| the frame of a hit | two similar pictures in a row |
| a look to the side | a transition effect that says nothing |

Hard cuts for nearly everything. Keep a flash or a soft edge for memories.

## FFmpeg, if you assemble by hand
Join parts of the same format:
```bash
printf "file '%s'\n" part1.mp4 part2.mp4 > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy joined.mp4
```
Picture frames plus sound:
```bash
ffmpeg -framerate 30 -i frames/%05d.jpg -i mix.wav -c:v libx264 -crf 18 -preset medium \
  -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart film.mp4
```
Loudness:
```bash
ffmpeg -i film.mp4 -af loudnorm=I=-14:TP=-1.2:LRA=8 -c:v copy -c:a aac -b:a 256k film_loud.mp4
```
Burn captions from a subtitle file:
```bash
ffmpeg -i film.mp4 -vf "ass=captions.ass" -c:v libx264 -crf 18 -c:a copy film_caps.mp4
```
Measure it:
```bash
ffmpeg -hide_banner -i film.mp4 -vf blackdetect=d=0.1,freezedetect=d=0.4 -af ebur128=peak=true -f null -
```

**Done when** the check is clean and the file plays on a phone with sound.
