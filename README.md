# INKBOUND

A cartoon platformer about a courier delivering colour to a world that is being erased. Made with Godot 4.4.

**Play in the browser:** https://mikey-0000.github.io/INKBOUND/

Same courier, same game, but every chapter is drawn from scratch in its own art style.

| Chapter | Art style | New move |
|---|---|---|
| 1. The Forgotten Inkwood | painted woodland, vintage cartoon characters | climbing, red-cap bounces, paint lantern, faded boughs |
| 2. The Moonlit Keep | gothic pixel art | cape glide |
| 3. After Hours | Japanese woodblock print | wall jump, ink dash |
| 4. Dreamwalker | child's crayon drawing | gravity flip |
| 5. The Clockwork Eraser | cut-paper craft | a chase using your moves |

## Chapter one
Begin the story asks for a difficulty, plays a comic, and the courier bursts out of its last panel onto **Page 1, The Forgotten Grove**: a tall page with a climb inside a hollow tree, a hidden nook, a bough lift, a bridge that has been rubbed out until you light the paint lantern, and faded boughs that come and go. It ends at the Sanctuary Gate, where the Acorn King waits.

Pages 2 (Beneath the Roots) and 3 (The Acorn King's Sanctuary) and the redesigned King are **not built yet**. The King is still the earlier design, in a repainted arena.

The **Animation Room** on the title screen plays the courier and cast animations.

## Difficulty
| | Storybook | Adventure | Inkstorm | The Final Draft |
|---|---|---|---|---|
| Hearts | 5 | 3 | 2 | 1 |
| Jump forgiveness | most | standard | tighter | tightest |
| Page 1 | extra boards, more lanterns | the standard page | new enemies, thorns, tighter boughs | smallest boughs, fewest lanterns, ambushes |
| Losing all hearts | last lantern | last lantern | the page starts again | last lantern |
| The King | slow, long dizzy spells | standard | more leaps, falling acorns | most leaps, echo shockwaves, more acorns |

Chapters 2 to 5 currently change only the number of hearts. Completion, best time, flawless runs and the golden seal (Inkstorm and Final Draft) are recorded per difficulty. Finishing chapter one on Inkstorm gives the courier a gold trail, and on The Final Draft a pink one. A save from the earlier version counts as Adventure.

The settings live in `difficulty/*.tres`; Page 1's layouts per difficulty are in `tools/grove.py`.

## Bosses
Each chapter ends in a boss room, and each boss is beaten with that chapter's move.

| Chapter | Boss | How to hurt it |
|---|---|---|
| 1 | The Acorn King | stomp him while he is dizzy |
| 2 | Baron von Tome | stomp him from above, using the springs |
| 3 | The Lantern Lord | dash into him when his tongue is out |
| 4 | The Scribble Monster | flip gravity and stomp when he rests |
| 5 | The Great Eraser | stomp the key while he is stuck |

## Controls
| Action | Keyboard | Controller |
|---|---|---|
| Move | A / D, arrows | D-pad, left stick |
| Jump (hold to glide) | Space, W, Up | A |
| Dash | Shift, K | X |
| Flip gravity | E, J | Y |
| Draw a ledge (in mid-air) | Q, L | RB |
| Pause | Esc, P | Start |
| Frame rate counter | F3 | |

Drawn ledges last under two seconds. You start with one, eight ink drops refill one (three at most), and The Final Draft gives none free.

## Build and test
    cd tools && python3 levels.py          # chapters 2 to 5: level JSON and platform art
    python3 tools/grove.py                 # chapter one: layouts and painted art
    python3 tools/paint/ui_art.py          # book covers and comic backdrops (after grove.py)
    sh tools/paint/import_settings.sh      # lossy import for the painted art
    python3 tools/audio.py    # music and sound effects
    cd tools/rig && python3 bake.py && python3 cast.py   # courier and cast animation
    cd tools && python3 ui_art.py          # menu paper
    cd tools/styles && python3 build.py    # backdrops, courier, enemies, items, effects
    python3 tools/rig/prep_nib.py && (cd tools/rig && python3 concept_frames.py && python3 bake.py && python3 chapter_heroes.py)   # the drawn courier, after the style builds
    cd tools && python3 covers.py          # covers for chapters 2 to 5
    godot --headless --import .
    godot --headless -s tests/solve.gd                    # every page is completable, all four difficulties
    godot --headless --fixed-fps 60 -s tests/flow.gd      # menus, damage, saving
    godot --headless --fixed-fps 60 -s tests/nav.gd       # every menu by keyboard and by controller
    godot --headless --export-release Web build/web/index.html

The art tools need `pycairo`, `numpy` and `Pillow`; audio needs `ffmpeg`. The web build is served from the `gh-pages` branch.

## Not done yet
Pages 2 and 3 of chapter one and the new Acorn King. The painted art is made by code, not by an illustrator. The courier has drawn 12-frame walk, run and sprint cycles; every other action holds one drawing (see `docs/courier_animation_prompts.md`). Erasing obstacles, travelling between panels and switching mediums are not built. Chapters 2 to 5 finish the same drawings in their own styles and keep their earlier scenery. No touch controls. Frame rate has not been measured on real hardware and controller input has only been tested with simulated button presses.
