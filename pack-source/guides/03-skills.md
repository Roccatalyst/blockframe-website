# 3. Turn research into your own skills

**You finish with:** a Claude that remembers how *you* make videos.

A prompt is used once. A **skill** is a small folder with instructions that Claude opens by itself when the job fits. This is how our system got better: every film taught one thing, and the lesson went into the skill.

## What is inside
```
my-skill/
  SKILL.md        name, when to use it, then the instructions
  references/     longer notes, opened only when needed
```
The `description` line decides when Claude uses it. Write the words you would really type.

## The loop
1. Collect 5 to 10 references (module 2).
2. Ask Claude to pull out **principles**, each with proof and a test.
3. Write them as checks with numbers, not as wishes. "Threat visible every 2 s until 20 s" works. "Make it exciting" does not.
4. Make a film with it.
5. Look at the film and at your numbers (module 12).
6. Change one line in the skill.

## Weak and strong instructions
| Weak | Strong |
|---|---|
| Good lighting | One warm main light with a crisp shadow edge, one cool light from the other side |
| Keep viewers watching | First change of situation by 22 s; a second example is not a change |
| Avoid mistakes | Look at every second frame of each fast move before the long render |

## Change a BlockFrame skill
Do not edit your only copy. Unzip it, change `SKILL.md`, raise the version in your changelog, zip the folder, upload it again. Or put your own lessons in `my-studio/what-works.md`: every BlockFrame skill reads that file first and lets it win.

Use `templates/skill-template/SKILL.md` for a new one and `prompts/03-skill-building.md` to write it with Claude.

**Done when** `what-works.md` has your first three lines.
