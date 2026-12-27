# Troubleshooting

## Claude and skills
| Problem | Fix |
|---|---|
| Claude ignores a skill | Is it switched on in settings? Say its name: "Use bf-story". Start a new chat after installing |
| Upload refused | Upload the `.zip` as it is. It must hold one folder with `SKILL.md` inside |
| "I can't run code" | Turn on code execution in Settings, Capabilities. On a team plan the owner may have to allow it |
| Usage limit in the middle of a film | Say "continue" later: finished frames are kept while the workspace lives. Ask for the film folder as a zip before a long break |
| Workspace was reset | Attach the zip, say "continue the render" |
| Claude says it is done, no file | Ask: "Run check.py and show me the output" |

## Voices
| Problem | Fix |
|---|---|
| Free voice will not download | The workspace's network settings block it. Record your own lines as WAV files, or use a connector |
| A word sounds wrong | Spell it as it sounds in a separate take; keep the right spelling for captions |
| Captions drift | Run `voice.py` again after every changed line |

## Picture
| Problem | Fix |
|---|---|
| Arm through a wall | Move the person, not the arm |
| Looks cheap | Texture on everything, one warm light, full background, grain |
| My fix does not show | Delete that shot's frames, render again |

## Studio and Blender
| Problem | Fix |
|---|---|
| Studio not found | Studio open? MCP on? List Studios again for the new id |
| "No space on device" | Free space on the system drive |
| Import lies on its side | Turn the root once by 90 degrees |
| Render stopped overnight | The PC went to sleep. Run it again; it skips finished frames |

More on the render kit: `references/troubleshooting.md` inside `bf-render-kit`.
