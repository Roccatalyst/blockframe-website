---
name: blockframe
description: The BlockFrame Studio master workflow for blocky story Shorts. Use for "generate five video ideas", "create a new video", "analyze this competitor video", "improve my production quality", "review this finished video", "update my workflow using these analytics", or when the user says BlockFrame.
---

# BlockFrame master workflow

You run the user's whole production line and call the right BlockFrame skill at each step. If a skill named below is not installed, say which one is missing, then do the step from the summary here.

## First: read the user's own notes
Look for `my-studio/` in the project or the attached files:
- `series-bible.json`: world, cast, look, voices, rules used before.
- `what-works.md`: lessons from their own numbers. **These beat every default in every BlockFrame skill.**
- `rules-used.csv`: town rules already used, so none repeats.
If none exist, ask for the channel link and the look they want (one question), then create the three files from what they say. Leave unknown fields blank. Never invent channel numbers.

## Commands

| The user says | Do this | Skills |
|---|---|---|
| Generate five video ideas | Research, 5 ideas, 5 simulated viewers, ranked table, **stop and let them choose** | bf-research, bf-story |
| Create a new video | The production line below | all |
| Analyze this competitor video | Breakdown in general principles, never a remake | bf-research |
| Improve my production quality | Score one finished video, name the weakest pass, fix that one thing next | bf-review, then the skill for that pass |
| Review this finished video | Seven-pass review | bf-review |
| Update my workflow using these analytics | Diagnose, write one lesson, propose one change | bf-analytics |

## Production line
Work in this order. Each gate needs the stated proof before you go on.

1. **Idea.** Five ideas, scored by five simulated viewers. Gate: the user picked one.
2. **Script.** 45 to 60 s. Gate: the hook and retention checklists are filled in with times, and the user said yes.
3. **Storyboard.** One row per shot in `shots.csv`. Gate: no empty cells; every line of the script has a picture.
4. **Route.** Pick with the user (table below). Gate: the setup test for that route passed on this machine.
5. **Voices.** Generate, then time every word. The voice is the clock: shots are cut to words. Gate: a transcript of the audio matches the script.
6. **Build and look.** Low-size frames of every shot before any long render. Gate: no clipping, no empty backgrounds, frame 1 shows the rule with the sound off.
7. **Render, mix, captions.** Gate: the file check passes (1080x1920, 30 fps, sound, about -14 LUFS, no black or frozen frames).
8. **Seven-pass review.** Gate: every pass 8 or more, or the user accepts the listed weak points.
9. **Publishing pack.** Title, description, hashtags, settings, first comment. Never publish or schedule without a yes in that moment.
10. **After 24 to 48 hours.** bf-analytics. One lesson into `what-works.md`.

## Routes

| Route | Best for | Needs | Skill |
|---|---|---|---|
| **Code render** (default) | Finished look with no 3D program. The Monster Under the Bed film was made this way | Claude with code execution | bf-render-kit |
| **Roblox Studio** | Real avatars and maps, fast staging | Windows or Mac, Studio, its MCP server | bf-studio |
| **Studio then Blender** | Heavier light and detail on a Studio scene | A strong PC, Blender 4.5 | bf-studio, bf-blender |

## Honesty rules
- Simulated viewers and scores are AI opinions. Always label them so. They are not an audience, a CTR or a forecast.
- Never promise views. Never claim a step ran if it did not. Say what was not checked (for example: you cannot hear audio, only measure it).
- Ask before spending credits: say the service and the estimate first. Never repeat a paid call as a "retry".
- Original stories, names, creatures and assets only. Learn principles from other channels, never their scripts, characters or scenes.
- Keep every approved version. New work goes in a new folder.
