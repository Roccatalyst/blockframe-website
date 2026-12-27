# Look: why simple blocks can look rich

1. **Material on everything.** Knit, denim, wood, plaster, carpet. No plain colour on anything bigger than a hand.
2. **One warm main light with crisp shadow edges**, a cool light from the other side, one small lamp you can see in the picture.
3. **One colour per person**, and keep it off the wall behind them.
4. **Full pictures.** Wall pattern, posters, shelf, window with a view, lights on a string. Something in every third of the frame.
5. **Pieces, not planes.** Floors of single boards, roofs of single shingles.
6. **The finish:** sharpen, grain, a soft dark edge (`finish.py` does this).

| Place | Scene | Lights | Look |
|---|---|---|---|
| Bedroom, night | `bedroom()` + `boards(sc)` | `bed_lights(.8 to 1)` | `BED` |
| Living room | `living('chair')`, `'den'`, `'door'` | `liv_lights()` | `LIV` |
| Street | `street(t, 'day')`, `'dusk'`, `'night'` | `day_lights()` ... | `DAY` ... |
| Sock mountain | `world()` | `under_lights()` | `UND`, `UND2` |

Grey or green faces need their own warm light: `light('point', (x + 2, y + 4, z + 5), (255, 214, 160), 30 to 60, .3, soft=5)`. At most 8 lights in a shot.
Picture width at distance d is `1.125 * d * tan(lens / 2)`; with a 44 lens about `.45 * d`. A blocky body with arms is about 4 x its size wide: check before placing two people.
Captions sit between y 1240 and 1440 of 1920. Keep faces out, or move words with `CAPTION_LOW` in `story.py`.

**What looks cheap:** smooth plastic bodies, haze over faces, light from everywhere, an empty wall behind a talking head, a hand floating beside the thing it should hold.
