# Studio and Blender prompts

## Build a living place (Studio)
> In my saved copy of the place, create a new folder in Workspace called [EPISODE] at [POSITION], far from everything else. Do not change any other folder. Build [PLACE] with something near, the action area and something far in every direction the camera will look. Add trim, signs and lamps, and four people who each do a job. Close every view with hills, trees or roofs. Show me four screenshots from the planned camera positions before you add anything else.

## Stage by time (Studio)
> Write a module with one function apply(t) that sets every pose, prop and the camera for second t of this shot list: [PASTE]. The same t must always give the same picture. Show me the first frame, middle and last frame of each shot.

## Bring it to Blender
> Write a Blender 4.5 Python script that rebuilds this exported folder: [FILE]. Keep 1 stud as 1 unit, turn Y-up to Z-up once at the root, move the scene to the origin, bevel edges, roughness at least 0.6. EEVEE, 1080x1920, 30 fps, one JPEG per frame, skip frames that exist. First render three stills at half size and stop.

## Find animation faults
> Look at every second frame from [A] to [B] at small size. List each case of clipping, floating, sliding feet, hands not touching, or a prop that changes. Give the time and the smallest fix. Change nothing yet.
