---
name: bf-animation
description: Make blocky characters act - poses, faces, walks, holding things, reactions - without clipping, sliding or frozen people. Use for character animation in any route.
---

# Character animation

## Nobody stands still
Breathing, blinking every 2 to 4 s, small head sway, a lean towards what matters. Give each person a different rhythm. Background people do something of their own.

## One move, three parts
Small move the other way, the hit, a wobble that settles. A sneeze: lean back twice, then forward hard.

## Faces
- Change the expression **inside** the shot at the moment something happens, in one frame, no blend.
- Eyes move first, the head follows.
- Mouth opens with that speaker's loudness only. Nobody else's mouth moves.
- Core set: neutral, happy, shock, worried, sad, determined, awe, laugh, sleep, smug, nervous.

## Contact
- Hands touch what they hold. Read the hand's position from the rig and put the object there; do not guess.
- Two people touching: place the bodies from arm length first, then turn the arms.
- Feet: step length follows distance walked, or feet slide.
- Debris, dust or a cloth wobble sells every landing.

## Find faults before the long render
Every second frame of each fast move, small size, one sheet. Look for:
| Fault | Usual fix |
|---|---|
| Arm through body or wall | move the body, not only the arm |
| Floating object | parent it to the hand or drop it to the floor height |
| Prop jumps between shots | write who wears and holds what, per scene |
| Same pose in a crowd | offset time and pose per person |
| Character changes look | one spec file per person, never typed twice |
