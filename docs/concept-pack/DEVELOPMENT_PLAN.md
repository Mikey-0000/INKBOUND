# Godot 4 development plan
1. Create a clean Godot 4 project using GDScript and a 2D renderer. Set up Git and a README. Use original temporary shapes until the art pipeline is ready.
2. Implement CharacterBody2D movement: acceleration, deceleration, variable jump height, coyote time, jump buffering and dash. Expose tuning values. Add keyboard and controller input actions.
3. Create one playable level using reusable scenes, collision layers, camera bounds, checkpoints and restart. For INKBOUND, add panel transitions, speech-balloon platforms and colour restoration.
4. Replace placeholder art with original sprites. Use AnimationPlayer or AnimatedSprite2D, parallax backgrounds and restrained particles. Add sound cues and accessibility settings.
5. Add title screen, pause, settings, completion screen and save data where needed. Test exported desktop builds.
6. Playtest with friends; record completion time, confusing routes, missed jumps and bugs. Improve the first minute before adding more content.

## Acceptance criteria
Project opens without errors; keyboard and controller movement works; no unavoidable softlocks; checkpoints reset correctly; camera transitions are readable; first level can be completed; placeholder assets are explicitly identified; performance is measured rather than assumed. Aim for 60 fps on target hardware and verify it.
