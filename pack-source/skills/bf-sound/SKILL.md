---
name: bf-sound
description: Voices, emotional delivery, word timing, sound effects, mixing and captions for story Shorts. Use for ElevenLabs or free voices, audio sync, loudness and caption timing.
---

# Voice and sound

## Cast voices once
One voice per person, written in `series-bible.json`, never swapped. The narrator is the channel's sound: choose it first.
Free: Kokoro (open model, runs with code). Paid: ElevenLabs acts better. Commercial use needs a paid ElevenLabs plan: check their current terms.

## Keys
The user adds their own key through the connector or an environment variable. Never ask for a key in chat, never write one in a file that is shared, never print it.

## Record
- Narrator: one long take, so the voice stays even. Everyone else: one file per line.
- Directions in brackets if the voice model supports them: `[worried]`, `[deadpan]`, `[whispering]`. Put the first mood at the start; it sets the take.
- Say the credit estimate before generating. Retake only the wrong line. Never repeat a call because it looks slow.
- Listen back with speech recognition: a wrong name or rule word must be fixed. Then **the user listens once**; software cannot judge acting.

## Timing
Word times come first; shots and captions follow them. Aim for 3.8 to 4.4 words a second. Leave two or three gaps of about 1 s and fill them with the biggest action.

## Effects and mix
- Every visible hit has a sound on that exact frame. Layer big ones: crack plus thud plus whoosh.
- Quiet room air under everything, or silence sounds broken.
- Effects drop while someone speaks; voices stay about 10 dB above.
- Master to about -14 LUFS, peaks under -1 dB.
- ElevenLabs effects may be used **inside** a film, but their terms do not allow selling or sharing them as separate files.

## Captions
One word at a time, large, lower case, dark edge, same place. Each word stays at least 3 frames. Use the script's spelling, not the speech model's. Move them down when they would cover a face.

## Music
Leave it out of the master. Add a sound inside each app at 10 to 15 %. An in-app song is cleared for that app only.
