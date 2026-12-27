# 1. Set up your studio

**You finish with:** Claude ready, the BlockFrame skills installed, and an 11-second test film you made yourself.

## Pick a route first

| | Code route (start here) | Roblox Studio | Studio, then Blender |
|---|---|---|---|
| Your computer | Any. The work runs in Claude's workspace | Windows or Mac that runs Studio | Strong PC, best with a graphics card |
| Programs | None to install | Studio, FFmpeg | Studio, Blender 4.5, FFmpeg, Python |
| Used for | Monster Under the Bed, The Floor Eats Anything | Duck Ferry | Giant Seagull, New Year's Box |
| Render time | About 1 to 1.5 hours for 50 s | Real time, filmed in parts | About 3 to 5 hours for 50 s on our PC |

Most customers should finish one film on the code route before touching the others.

## Code route, step by step
1. Open Claude (claude.ai or the desktop app) and sign in. A paid plan is strongly advised: a film is a long job and free limits run out. Check current plans on Anthropic's site.
2. In Settings, find **Capabilities** and turn on code execution and file creation.
3. Install the skills. Look for **Skills** (under Customize or Plugins, the place moves between versions), choose **Upload**, and pick the files in `skills-to-upload/` one at a time. Start with `blockframe.zip` and `bf-render-kit.zip`, then the rest.
4. Start a new chat and write: **"Use the BlockFrame render kit. Set it up and make the first film, The Blink Rule."**
5. Claude should report `kit ready`, then build. When it ends, you get an MP4. Watch it with sound.

**Done when** the file check says `ALL GOOD` and the film plays on your phone.

## Voices
- Free: Kokoro, inside the kit. Good for learning.
- Better acting: ElevenLabs. Add the connector in Claude's settings and sign in there. You never paste a key into a chat. A film of 50 s has used about 900 to 1,800 credits for us, retakes and effects included.

## Folders
```
my-studio/
  series-bible.json      your world, cast, voices
  what-works.md          lessons from your own numbers
  rules-used.csv
  films/<name>/          one folder per film, never reused
```
Copy these from `templates/`. Keep them in a Claude Project so every chat can read them.

## Claude Code, only for the local routes
Install Node.js, then follow Anthropic's own install page for Claude Code. Open a terminal in your studio folder and type `claude`. Put skill folders in `.claude/skills/` in that folder. On Windows, run the render kit inside WSL2 with Ubuntu: `sudo apt-get install -y g++ ffmpeg python3-pip`.

## Not working?
See `troubleshooting.md`. Send Claude the exact last lines you see, not a description of them.
