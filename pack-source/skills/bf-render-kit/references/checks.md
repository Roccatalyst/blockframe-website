# Checks

## Before the render
- [ ] Frame 1 shows the rule, readable at thumb size with no sound
- [ ] Every shot can be told in one sentence, and it is the sentence being said
- [ ] Everybody moves and blinks; mouths move only on their own line
- [ ] Nothing passes through anything (`look.py motion` for every fast move)
- [ ] Hands touch what they hold; feet do not slide
- [ ] Props and clothes match from shot to shot
- [ ] Backgrounds full in every direction the camera sees
- [ ] No face under a caption

## After it
1. `python3 ../../kit/qa.py sheet.jpg 12 180 0-600/3` until every third frame was seen.
2. `check.py` says `ALL GOOD`.
3. Three frames from the finished MP4: captions sit right.
4. The user listens once with sound.
