extends SceneTree
## A simple bot plays the whole prologue with real inputs and times it.
var g
var ticks := 0

func _init() -> void:
	_run.call_deferred()

func _press(a: String, on: bool) -> void:
	if on:
		Input.action_press(a)
	else:
		Input.action_release(a)

func _run() -> void:
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	for i in 5:
		await physics_frame
	g.play_showcase()
	var jump := 0
	var seen := {}
	var last_x := 0.0
	var stuck := 0
	var falls := 0
	while g.view.show != null and ticks < 60 * 200:
		await physics_frame
		ticks += 1
		var s = g.view.show
		if s == null:
			break
		var sim: Sim = g.sim
		if s.scene != "" and not seen.has(s.scene):
			seen[s.scene] = true
			print("%5.1fs  %-7s x=%d" % [ticks / 60.0, s.scene, sim.x])
		if s.locked or s.scene == "bird":
			_press("right", false)
			_press("jump", false)
			jump = 0
			continue
		var dir := 1.0
		var x := sim.x
		var want := false
		var feet := sim.y + Sim.HH
		# the climb, the paint pot and the gaps
		if x > 2030.0 and x < 2420.0 and feet > 325.0:
			want = true
		if s.done.has("erase") and s.pot_state == "idle" and not s.done.has("paint"):
			if absf(x - 3520.0) > 30.0:
				dir = signf(3520.0 - x)
				want = absf(x - 3520.0) < 130.0 and sim.grounded and feet < 321.0
			else:
				dir = 0.0
		elif s.done.has("paint") and x > 3560.0 and x < 4500.0:
			want = false
		if s.acorn.x > x and s.acorn.x - x < 130.0 and s.acorn.state != "walk" and x > 2420.0 and x < 3400.0 and feet < 325.0:
			want = true
		if absf(x - last_x) < 0.2 and dir != 0.0:
			stuck += 1
		else:
			stuck = 0
		last_x = x
		if stuck > 8:
			want = true
		if want and sim.grounded and jump <= 0:
			jump = 34
		elif want and sim.grounded and jump < 20:
			jump = 0
		_press("right", dir > 0.0)
		_press("left", dir < 0.0)
		_press("jump", jump > 0)
		jump -= 1
		if int(ticks) % 600 == 0:
			print("       at x=%d y=%d" % [sim.x, sim.y])
	var ok: bool = g.view.show == null and g.sim.level.has("boss")
	print("%s prologue finishes into chapter 1 in %.1f s of game time; scenes: %s" % ["PASS" if ok else "FAIL", ticks / 60.0, ", ".join(seen.keys())])
	quit(0 if ok else 1)
