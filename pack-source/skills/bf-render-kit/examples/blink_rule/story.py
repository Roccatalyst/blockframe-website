"""Lesson film: The Blink Rule. A complete small story in about 11 seconds. Copy the folder, then change everything."""
TITLE = 'The Blink Rule'
LENGTH = 10.8                       # seconds, same as the end of the last shot in direct.py
NARRATOR = 'me'                     # a paid voice can be one long take in au/me.mp3; free voices are one file per line
VOICE = dict(me=(1.0, 1.0), Pip=(1.10, 1.0), Grumble=(.74, 1.12))      # pitch, speed for every speaker
FREE = dict(me=('am_puck', 1.22), Pip=('af_bella', 1.05), Grumble=('am_onyx', 1.0))   # used by freevoice.py
LINES = [                           # line id, who, words exactly as spoken, pause after it in seconds
    ('rule', 'me', "In this town, monsters only move when you blink.", .15),          # rule, seen in frame 1
    ('love', 'me', "And my little sister just got soap in her eyes.", .20),           # someone I love, made worse
    ('PIP1', 'Pip', "Max? Is it still far away?", .25),                               # the viewer knows more than she does
    ('dont', 'me', "Yep. Just don't sneeze.", .15),                                   # tiny lie and the next danger
    ('PIP2', 'Pip', "Ah... ah... choo!", .55),                                        # the bad thing, no explaining
    ('GRUM', 'Grumble', "Bless you.", .60)]                                           # reversal is also the joke
NAMES = ('Max', 'Pip')              # words that keep their capital in the captions
BIG = ('Grumble',)                  # speakers with big orange captions
CAPTION_LOW = []                    # (from, to, pixels): push words down in shots where they would cover a face
FLASH, MEMORY = [], []
