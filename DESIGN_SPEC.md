# Design spec

Rule: one courier, one rule set, five completely different art styles. All characters and places are original; historical styles are used for technique and mood only.

The courier always has the ink-drop hood with a curl, cream face, red scarf, blue coat, satchel and big red-brown shoes. Poses and proportions come from one skeleton (`tools/styles/common.py`).

| World | Style | Signature details | Screen effect |
|---|---|---|---|
| 1 The Inkwood | 1930s rubber hose | pie-cut eyes, hose limbs, white gloves, faces on trees and sun, muted washes | grain, flicker, scratches, heavy vignette |
| 2 The Moonlit Keep | gothic pixel art | 3x hard pixels, dithered sky, huge moon, castle spires, stained glass | dust pixels, candle glow |
| 3 After Hours | woodblock print | indigo gradation, red sun, mountain, wave pattern, flat colour with sumi line, washi grain | falling petals |
| 4 Dreamwalker | crayon drawing | paper tooth, scribble fill, corner sun, rainbow, upside-down houses | line "boil", drawn twinkles |
| 5 Clockwork Eraser | cut paper | layered card with drop shadows, split pins, stripes and dots, corrugated platforms | paper scraps, soft light |

Each world also has its own lettering (`fonts/w0-w4`), title card, screen transition, boss health bar and a moving piece of scenery (notes, bats, sky carp, doodle birds, gears).

Game feel: hit-stop and camera punch on impacts, slow motion when a boss falls, speed lines, running dust, a slightly floatier jump apex.

## Presentation layer
Art and camera never touch the simulation (`scripts/sim.gd`).

- `courier_anim.gd` picks chapter 1's courier drawing from real speed, direction and state; `flipbook.gd` loads the sheets. `hero_anim.gd` does the same for chapters 2 to 5 and simulates the cape.
- Drawings are posed key by key (`tools/rig/anim.py`), with eased breakdowns, smear frames on fast actions and follow-through on cape, scarf, hood and satchel.
- `showcase.gd` scripts the prologue's set pieces; `sketch.gd` is the pencil-and-paint shader; `panel_break.gd` is the burst out of the comic.
- `anim_room.gd` previews every animation.
- `camera_director.gd` follows with look-ahead, plays the chapter opening shot, closes in on boss arrivals and victory.
- `inkwood_scene.gd` is chapter 1's living set: trees that watch and react, a sun with moods, swaying plants, birds, butterflies, falling leaves, a windmill. Background gets a haze wash so platforms stay readable.
- `fx.gd` plays drawn effects and lettered sound words.
- A boss drains the page to grey; beating it floods the colour back in an inked ring.
- `intro.gd` (skippable comic), `page_turn.gd`, `logo.gd` and the cover shelf in `ui.gd` make the storybook front end.

The Inkwood is the reference slice. Chapters 2 to 5 share the animation, camera, effects, covers and transitions, but still use their earlier scenery.

Reduced motion also stops the camera shot and zooms, page turns, panel slides, shake and flashes.

Reduced motion stops the flicker, boil and drifting effects.
