---
name: bf-studio
description: Build and film story scenes in Roblox Studio with an AI assistant over Studio's MCP server. Use for maps, avatars, staging, lighting and capture in Studio, or exporting a Studio scene to Blender.
---

# Roblox Studio route

Status: used on finished films (Duck Ferry, Every Door Runs Away). It needs the user's own computer with Studio open. The steps below come from those builds; Studio changes often, so test each on a copy first.

## Connect
1. Studio: Assistant settings, turn on the MCP server. Follow Roblox's own page for the current steps (create.roblox.com/docs/studio/mcp).
2. Check the connection by listing open Studios. The id changes after every reconnect: list again, never reuse an old id.
3. Work in a **saved copy** of the place.

## Organise
- One folder per episode in Workspace, far from the others (for example 3,000 studs away). Never edit an old episode's folder.
- Code in modules: a **builder** (places parts), a **director** (`apply(t)`: every pose and camera for second t), a **recorder** script that is off by default.
- Everything is a function of time `t`. Then any second can be shown again exactly.

## Make it alive
Foreground, middle, background in every view. Trim, signs, lamps, bushes, cables, people with jobs. No visible map edge: hills, trees or buildings close every view. Sun plus one coloured lamp per scene. Outdoors: clouds and a sun you can see.

## Characters
Set joints so code poses work (test one arm first). Faces: draw your own set; the same person always has the same clothes and colour. The front of a Roblox character is -Z.

## Record
- Built-in capture is short (about 30 s) and landscape. Film in parts that overlap by nothing, then join.
- Sharper vertical: full-screen Studio, hide the panels, **roll the camera 90 degrees**, record landscape, then turn the file upright: `ffmpeg -i in.mp4 -vf "transpose=1,crop=592:1052,scale=1080:1920" out.mp4` (change the crop to your window). On our PC this was about twice as sharp as cropping the middle.
- Capture writes to the system drive. "No space on device" means that drive is full, even if another has room.
- Turn off other recorder scripts first, and turn them back on after.

## To Blender
Save the episode folder as a model file (`.rbxm`) or export meshes. Keep: name, size, position and rotation, colour, material. Lights, terrain, particles and animation do not travel well: rebuild them. See bf-blender.

## Rights
Use free assets only when their licence allows it, and note the source. Do not upload images or change place permissions without the user's yes.
