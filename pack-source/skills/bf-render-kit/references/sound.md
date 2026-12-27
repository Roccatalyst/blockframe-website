# Sound

## Free voices
`freevoice.py` reads `FREE` in `story.py` and writes one file per line. `python3 ../../kit/freevoice.py --list` shows all names. Then `voice.py --nowhisper`.

## ElevenLabs
Connect it in Claude's connector settings, or use the user's own key from an environment variable. Never print or save a key. Say the credit estimate first (about half a credit to one credit a character, check the plan).
Save each line as `au/<line id>.mp3`. The narrator can be one long take: `au/<NARRATOR>.mp3`; then run `voice.py` without `--nowhisper` so it can find the lines. `fetch.py` brings finished files in from the connector.

## Timing
`VOICE` in `story.py` holds pitch and speed. `voice.py` prints the start and end of every line: cut shots to these numbers. Set `LENGTH` a little after the last word; the last shot ends exactly there.

## Effects
Made by `make_sfx.py`; it prints each name and the second of its hit. `put('thud', 1.36, -5, .10)` makes the hit land on film second 1.36 at -5 dB.
names: snap thud pop swish chomp growl creak rumble gulp sneeze blink shimmer heart step bell air
Your own sounds go in `<film>/sfx/` and win over the kit's. Use sounds you may use: your own recordings, or a library whose licence allows it.

`mixdown(gain=dict(Name=1.1), hall=('Name',))` sets a speaker louder or gives them a big-room echo. Result: -14 LUFS.
