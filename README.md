# INKBOUND

A black-and-white comic where the panels are rooms. A three-page vertical slice made with Godot 4.4 and GDScript.

**Play in the browser:** https://mikey-0000.github.io/inkbound/

## Controls
| Action | Keyboard | Controller |
|---|---|---|
| Move | A / D, arrows | D-pad, left stick |
| Jump | Space, W, Up | A |
| Change the balloon's word | E | Y |
| Ink dash (page 3) | Shift, K | X |
| Restart panel | R | Back |
| Pause | Esc, P | Start |

## Run and test
Open `project.godot` in Godot 4.4, or:

    godot --headless --import .
    godot --headless --fixed-fps 60 -s tests/playthrough.gd
    godot --headless --export-release Web build/web/index.html

The web build is served from the `gh-pages` branch.

## Layout
- `scripts/player.gd` movement (tuning values are exported)
- `scripts/balloon.gd` speech-balloon platform
- `scripts/room.gd` one comic panel, built from data in `scripts/game.gd`
- `scripts/hud.gd` title, pause and ending cards
- `docs/concept-pack/` the original concept documents

## Not done yet
No sound or music, no touch controls, no save data. Frame rate has not been measured on real hardware and controller input has not been tried on a physical pad.
