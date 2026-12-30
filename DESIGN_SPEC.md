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

Reduced motion stops the flicker, boil and drifting effects.
