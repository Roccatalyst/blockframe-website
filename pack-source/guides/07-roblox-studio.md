# 7. The Roblox Studio route

**You finish with:** a populated place, staged people and vertical footage.

**Status: proven, manual.** We finished Duck Ferry this way. Claude can place parts, pose characters and move the camera through Studio's MCP server, but you must be at the computer, and Studio updates can change steps. Monster Under the Bed was **not** made this way.

## Connect Claude to Studio
1. Open a **copy** of your place.
2. Turn on the MCP server in Studio's Assistant settings and follow Roblox's current guide (create.roblox.com/docs/studio/mcp).
3. Ask Claude to list the open Studios. After every reconnect ask again: the id changes.

## Build a place that feels alive
- **Three depths** in every view: something near, the action, something far.
- **Repeat with changes.** Ten houses from one builder, each with its own colour, roof and mess in front.
- **Trim.** Window frames, gutters, signs, lamps, cables, steps.
- **Jobs, not dummies.** The baker sweeps, a kid bounces a ball, somebody waves from a window.
- **Close the view.** Hills, trees or roofs where the map ends.

## Stage it with time
Ask Claude for a director module with one function, `apply(t)`: it sets every pose, prop and the camera for second `t`. Then any moment can be shown again exactly, and a fix never breaks the rest.

## Film it upright
Studio records landscape, in short parts. For a sharp vertical picture: full screen, panels hidden, camera rolled 90 degrees, then turn and crop with FFmpeg (command in the `bf-studio` skill).

## Send it to Blender
Save the episode folder as a model. Position, size, rotation, colour and material travel well. Lights, terrain, particles and animation do not.

## Traps we hit
| Trap | Way out |
|---|---|
| "No space on device" while recording | The system drive is full. Captures always go there |
| Character walks backwards | The front is -Z |
| Camera pulled into a house | Aim at a point in front of the wall |
| Grey, flat picture | Raise editor graphics quality; add a sun and one coloured lamp |

**Done when** ten seconds play back twice, exactly the same.
