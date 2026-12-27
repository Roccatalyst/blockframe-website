---
name: bf-blender
description: Rebuild a Roblox Studio scene in Blender and render it as a vertical film. Use for import, scale, materials, light, camera, render settings and speeding up Blender renders.
---

# Blender route

Status: used on three finished films. It is the slowest route and needs the most fixing. Choose it for light and detail, not for speed. The two that are public did **not** hold viewers better than our simpler films (they were also longer, so this is a hint, not proof).

## Order
1. Blender 4.5, no window: `blender -b --factory-startup --python build.py -- --frames 30,300 --scale 50 --out test`
2. Import. Studs to units 1:1. Studio is Y up, Blender is Z up: turn the root by 90 degrees on X once, never each part. Subtract the episode's origin so the scene sits at 0,0,0.
3. Check with one still: does a person's height match the door? Does the front face the camera?
4. Join still parts that share a material; keep moving things separate.
5. Bevel edges. Give materials roughness 0.6 or more and a little texture. Plain shiny plastic looks cheap.
6. Light: one hard warm sun or lamp, one weak cool fill without shadow, one rim light. Add fog lightly in wide shots only.
7. Test: 5 stills, then one 3 s test at 50 % size. Fix. Only then the full film.

## Settings that worked for us
| Setting | Value |
|---|---|
| Engine | EEVEE, 16 samples, ray tracing on at half resolution |
| Size | 1080x1920, 30 fps, JPEG 95 frames, never straight to video |
| Colour | View transform Standard |
| Speed | persistent data on; still objects joined |
| Time | about 5 to 10 s a frame on our PC, so 3 to 5 hours for 50 s |

## Long renders
Save one file per frame and skip frames that exist, so a crash or a sleeping PC costs nothing. Turn PC sleep off. To fix a shot, delete its frames and run again.

## Faults we hit
| Fault | Fix |
|---|---|
| Objects jump owner between shots | one table: who holds what from second a to b |
| Hat or scarf through head or box | look at every 2nd frame of the move; move the object with the bone |
| Flat, "AI-looking" picture | hard sun, dry roughness, texture, grain, full backgrounds |
| Flicker | same random seed for every frame |
| Dark faces | a small warm light on each speaker |
