# INKBOUND

A cartoon platformer about a courier delivering colour to a world that is being erased. Made with Godot 4.4.

**Play in the browser:** https://mikey-0000.github.io/INKBOUND/

| Chapter | New move |
|---|---|
| 1. The Inkwood | stomping, bounce caps, speech balloons |
| 2. Under the Floorboards | paper glider |
| 3. After Hours | wall jump, ink dash |
| 4. Dreamwalker | gravity flip |
| 5. The Clockwork Eraser | a chase using your moves |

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
    cd tools && python3 -c "import worlds, sprites; worlds.build('../art'); sprites.build('../art')"
    godot --headless --import .
    godot --headless -s tests/solve.gd                    # every page and exit is reachable
    godot --headless --fixed-fps 60 -s tests/flow.gd      # menus, damage, saving
    godot --headless --export-release Web build/web/index.html

The art tools need `pycairo`, `numpy` and `Pillow`; audio needs `ffmpeg`. The web build is served from the `gh-pages` branch.

## Not done yet
No touch controls. Frame rate has not been measured on real hardware and controller input has not been tried on a physical pad.
