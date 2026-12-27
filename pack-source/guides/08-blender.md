# 8. The Blender route

**You finish with:** a Studio scene rendered with real light.

**Status: proven, slow, technical.** We finished Every Door Runs Away, Giant Seagull and New Year's Box this way. New Year's Box had to be rebuilt after its first look came out flat and clipped. Expect several rounds.

## Should you?
| Film | Route | Length | Stayed | Watched |
|---|---|---|---|---|
| Monster Under the Bed | Code | 51 s | 84 % | 93 % |
| Every Door Runs Away | Studio + Blender | 74 s | 70 % | 52 % |
| Giant Seagull | Studio + Blender | 112 s | 64 % | 48 % |

The Blender films were longer and told other stories, so this does not prove Blender is worse. It does show that a richer picture did not rescue the numbers.

## The pipeline
1. **Export** the episode folder from Studio (module 7).
2. **Import by script,** not by hand, so you can run it again. Keep 1 stud = 1 unit. Turn Y-up into Z-up once at the root. Move the scene to 0,0,0.
3. **Materials.** Roughness 0.6 or more, a little texture, bevelled edges.
4. **Faces and rigs.** Six blocky limbs with pivots at shoulders, hips and neck. Draw faces as pictures and swap them.
5. **Light.** One hard warm main light, one weak cool fill, one rim. Fog only in wide shots.
6. **Test** five stills, then 3 seconds at half size.
7. **Render frames, not video.** Skip frames that exist. Turn off PC sleep.
8. **Fix a shot:** delete its frames, run again.

Settings are in the `bf-blender` skill.

## Look for these
Clipping, sliding feet, floating props, a person who changes clothes, still backgrounds, flicker. Look at every second frame of every fast move at small size **before** the full render.

**Done when** a 3-second test survives the checklist `checklists/animation.md`.
