# INKBOUND

A cartoon platformer about a courier delivering colour to a world that is being erased. Made with Godot 4.4.

**Play in the browser:** https://mikey-0000.github.io/INKBOUND/

Same courier, same game, but every chapter is drawn from scratch in its own art style.

| Chapter | Art style | New move |
|---|---|---|
| 1. The Inkwood | 1930s rubber-hose cartoon | stomping, mushroom bounces, sleepy clouds |
| 2. The Moonlit Keep | gothic pixel art | cape glide |
| 3. After Hours | Japanese woodblock print | wall jump, ink dash |
| 4. Dreamwalker | child's crayon drawing | gravity flip |
| 5. The Clockwork Eraser | cut-paper craft | a chase using your moves |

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
| Pause | Esc, P | Start |

## Build and test
    python3 tools/levels.py   # run inside tools/: level JSON and platform art
    python3 tools/audio.py    # music and sound effects
    cd tools && python3 ui_art.py          # menu paper
    cd tools/styles && python3 build.py    # backdrops, courier, enemies, items, effects
    cd tools && python3 covers.py          # chapter covers, comic close-ups
    godot --headless --import .
    godot --headless -s tests/solve.gd                    # every page, boss and exit is beatable
    godot --headless --fixed-fps 60 -s tests/flow.gd      # menus, damage, saving
    godot --headless --export-release Web build/web/index.html

The art tools need `pycairo`, `numpy` and `Pillow`; audio needs `ffmpeg`. The web build is served from the `gh-pages` branch.

## Not done yet
No touch controls. Frame rate has not been measured on real hardware and controller input has not been tried on a physical pad.
