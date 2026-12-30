extends SceneTree
## Drives the real game with input actions and checks it can be completed.
var game: Node
var fails := 0

func _init() -> void:
	_run.call_deferred()

func check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		fails += 1

func frames(n: int) -> void:
	for i in n:
		await physics_frame

func tap(a: String, hold := 3) -> void:
	Input.action_press(a)
	await frames(hold)
	Input.action_release(a)

func until(cond: Callable, limit := 900) -> bool:
	for i in limit:
		if cond.call():
			return true
		await physics_frame
	return false

func x() -> float: return game.local_pos().x

func _run() -> void:
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await frames(10)
	game._start()
	var p = game.player

	# falling costs a smudge and returns to the checkpoint
	Input.action_press("right")
	check(await until(func(): return game.falls == 1), "fall in page 1 respawns")
	Input.action_release("right")
	await frames(20)

	Input.action_press("right")
	await until(func(): return x() > 440)
	await tap("jump", 30)
	await until(func(): return x() > 700 and p.is_on_floor())
	await tap("jump", 30)
	check(await until(func(): return game.current == 1), "page 1 completed")
	Input.action_release("right")
	check(game.falls == 1, "page 1 needs no further falls")
	await frames(40)

	# page 2: the exit cannot be reached without the balloon
	Input.action_press("right")
	await until(func(): return x() > 250)
	await tap("jump", 30)
	check(await until(func(): return game.falls == 2), "page 2 gap is not jumpable")
	Input.action_release("right")
	await frames(30)

	await until(func(): return game.balloon.position.x < 450 and game.balloon._dir < 0, 1200)
	Input.action_press("right")
	await until(func(): return x() > 330)
	Input.action_release("right")
	await frames(10)
	check(game.on_balloon(), "boarded balloon")
	check(await until(func(): return game.balloon.position.x > 850, 1200), "rode DRIFT across")
	var ev := InputEventAction.new()
	ev.action = "interact"
	ev.pressed = true
	Input.parse_input_event(ev)
	await frames(3)
	check(game.balloon.word == "RISE", "interact changes word")
	check(await until(func(): return game.balloon.position.y < 335, 1200), "rode RISE up")
	Input.action_press("right")
	await tap("jump", 20)
	check(await until(func(): return game.current == 2), "page 2 completed")
	Input.action_release("right")
	await frames(40)

	# page 3
	Input.action_press("right")
	check(await until(func(): return p.has_dash), "picked up ink dash")
	await until(func(): return x() > 425)
	await tap("jump", 40)
	check(await until(func(): return game.falls == 3), "page 3 gap needs the dash")
	Input.action_release("right")
	await frames(30)
	Input.action_press("right")
	await until(func(): return x() > 425)
	Input.action_press("jump")
	await frames(20)
	await tap("dash")
	await until(func(): return x() > 900 and p.is_on_floor())
	Input.action_release("jump")
	check(game.current == 2 and x() > 830, "dashed across")
	check(await until(func(): return game.finished), "colour fragment collected")
	Input.action_release("right")
	check(await until(func(): return game.rooms[0].colour > 0.99), "colour restored")

	game.restart_all()
	await frames(5)
	check(game.current == 0 and not p.has_dash and game.rooms[2].colour == 0.0, "restart resets everything")
	game._set_pause(true)
	var before: Vector2 = p.position
	Input.action_press("right")
	await frames(20)
	check(p.position == before, "pause freezes movement")
	Input.action_release("right")
	game._set_pause(false)
	print("FAILURES: %d" % fails)
	quit(1 if fails else 0)
