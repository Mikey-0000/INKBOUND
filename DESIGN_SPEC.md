# Design spec

Rule: one courier, one rule set, five completely different art styles. All characters and places are original; historical styles are used for technique and mood only.

The courier always has the ink-drop hood with a curl, cream face, red scarf, blue coat, satchel and big red-brown shoes. Poses and proportions come from one skeleton (`tools/styles/common.py`).

| World | Style | Signature details | Screen effect |
|---|---|---|---|
| 1 The Forgotten Inkwood | painted woodland with rubber-hose characters | twisted trunks, teal shadow, amber light, tree hamlets, giant mushrooms, pencil where erased | grain, vignette |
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
- `panel_break.gd` is the burst out of the comic.
- `anim_room.gd` previews every animation.
- `camera_director.gd` follows with look-ahead, plays the chapter opening shot, closes in on boss arrivals and victory.
- `grove_view.gd` draws chapter one: parallax layers, waterfalls, water, ground tiles and everything that moves on them.
- `fx.gd` plays drawn effects and lettered sound words.
- A boss drains the page to grey; beating it floods the colour back in an inked ring.
- `intro.gd` (skippable comic), `page_turn.gd`, `logo.gd` and the cover shelf in `ui.gd` make the storybook front end.

Chapter one, page 1, is the reference for new work.

## Standard for chapter one pages 2 and 3
Art:
- Layers: sky 0, far 0.15, middle 0.35, near 0.6, play space 1.0, blurred foliage in front.
- Palette: shadow `#16101c` and teal `#1b4a4c`, leaf `#2f6a4c` to `#a9a840`, light `#f2c46a`, red `#b93a2c` only for things that act (red caps, the scarf).
- Painted brush strokes and broken ink lines; platforms grow from something and show a bright top edge.
- Erased areas turn to pencil on paper, always with a readable footing.
- Page 2, Beneath the Roots: dim, warm lamp pools, root arches, an underground town. Page 3, the Sanctuary: a palace inside one tree, tall amber windows, living roots.

Level design: at least one vertical route, one optional branch with a hidden room, one puzzle, and no flat run longer than a screen.

Difficulty: each harder setting adds behaviour or removes footing, never only speed or health. Every hazard shows a warning first. The solver must finish all four.

Reduced motion also stops the camera shot and zooms, page turns, panel slides, shake and flashes.

Reduced motion stops the flicker, boil and drifting effects.
