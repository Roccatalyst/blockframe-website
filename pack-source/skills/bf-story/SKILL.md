---
name: bf-story
description: Create and rank original "one strange rule" story ideas and write the full script for a 45 to 60 second story Short. Use for video ideas, titles, scripts, or turning a premise into a script.
---

# Story

## Five ideas
A good rule is one a 7-year-old **already half believes**: a childhood fear, a saying, a thing adults say. It needs no explaining. An invented rule can work but starts slower.

For each idea give: title, first sentence (12 words or fewer), frame 1, who I love is in danger, the shield or loophole, the turn, the last line.
Throw away the first ideas everyone has. Check `rules-used.csv`.

## Five independent simulated viewers
Use five separate agents if you can; otherwise answer as each one before looking at the others. Give them only title, first words and first picture. Mix the order for each viewer. Include two past weak titles as a control if the user has some.
Viewers: a 7-year-old, a 10-year-old player, a 12-year-old who knows every cliche, a bored 15-year-old, a parent.
Each scores 0 to 10: **hook, clarity, curiosity, picture, payoff**, plus stay or swipe and one honest sentence.
Show the average, the lowest score and the stays (for example 4 of 5). Label it: *AI opinions, not audience data.* The user picks.

## The shape (about 50 s)

| Time | Beat |
|---|---|
| 0 to 2 s | The rule, happening in the picture |
| 2 to 4 s | It is about to hit me or someone I love. If there is a shield, it is gone now |
| 4 to 8 s | One or two proofs. One is a joke that hides a clue |
| 8 to 14 s | The deadline or problem, **in one sentence** |
| 14 to 25 s | The bad thing, a risky choice, the chase |
| about 25 s | One question is answered and a bigger one opens |
| 70 to 80 % | The turn: the villain, the rule or the helper is not what we thought |
| after it | The hero gives up what they fought for, or uses the loophole with the body |
| last line | The first problem again, as a joke. Hard stop |

## Rules for the words
- Every sentence follows the last with "so" or "but". If "and then" fits, cut it.
- One sentence is one or two pictures. If it cannot be shown, cut it.
- 4 to 12 words a sentence. 3.8 to 4.4 words a second. 180 to 230 words for 50 to 58 s.
- Plant at least three clues for the turn that look like jokes or scares.
- Four speaking people at most. No moral, no "wait for it", no "follow for more".
- Scary is fine, cruel is not. Original names.

## Hand over
Script with times, the three clues with times, the question chain, word count and words per second, title plus one backup. Then run bf-hook and bf-retention on it.
