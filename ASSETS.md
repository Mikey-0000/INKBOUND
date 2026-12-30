# Asset manifest

All artwork is **placeholder art drawn in code**, not finished art.

| Asset | Where | Replace with |
|---|---|---|
| Courier (idle, run, jump, fall, dash) | `player.gd` `_draw` | `art/courier_<state>.png` via AnimatedSprite2D, pivot at the feet |
| Speech balloon | `balloon.gd` `_draw` | `art/balloon.png`, top edge at y = 0 |
| Backdrops, platforms, panel borders | `room.gd` `_draw` | `art/page<n>_bg.png`, `art/platform_*.png` |
| Ink pot, colour fragment | `game.gd` `_draw_props` | `art/prop_*.png` |

Naming: lower_snake_case, `<thing>_<state>.png`.

## Third-party
- Bangers and Patrick Hand fonts, SIL Open Font License 1.1 (`fonts/OFL-Bangers.txt`, `fonts/OFL.txt`).
- Godot Engine, MIT licence.
