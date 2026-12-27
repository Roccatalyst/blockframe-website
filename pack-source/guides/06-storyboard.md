# 6. Storyboard every shot

**You finish with:** a table that anyone, or any AI, could film from.

A 50 s film has about 40 shots. Fill one row of `templates/storyboard/shots.csv` for each: start, duration, place, people, movement, face, camera position, camera move, line, sound, light, props, purpose.

## A real opening, shot by shot
From Monster Under the Bed:

| Start | Dur. | Picture | Camera | Line | Purpose |
|---|---|---|---|---|---|
| 0.0 | 2.2 | Giant monster over the bed, boy under a star blanket, claws beside him | Slow push | ...can't touch you under your blanket | rule |
| 2.2 | 0.7 | Mom stuffs the star blanket into the washer, smiling | Side, close | And my mom just | danger |
| 2.9 | 0.9 | Boy on a bare bed, the monster's face slides in behind him | Push | put mine in the wash | danger |
| 3.8 | 1.1 | Memory: boy under a towel, monster behind | Still sway | I tried a towel last week | proof |
| 4.9 | 0.7 | Towel pulled away | Fast | It took the towel | proof, clue |
| 5.5 | 1.0 | Two bright socks on his feet, a paw takes one | Close, low | and my socks | joke, clue |

Seven seconds, six pictures, one idea in each.

## Test it before you build
1. Read only the *Picture* column. Is the story clear? If not, add pictures, not words.
2. Look for two rows in a row with the same size and place. Change one.
3. Cover the *Purpose* column and guess it. A shot you cannot name goes out.
4. Ask for a **board**: small frames with captions every half second. Show it to someone who has not read the script and ask them to tell the story back.

In one of our films three of five simulated viewers would have left during the first storyboard. We rebuilt the first shot around one clear action before rendering. That cost minutes instead of hours.

**Done when** no cell is empty and the story reads without sound.
