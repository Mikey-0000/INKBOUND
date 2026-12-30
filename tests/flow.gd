extends SceneTree
## Game-flow checks: menus, difficulty, damage, respawn, pickups, pause, completion, saving.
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

func start_game():
	var g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await frames(5)
	return g

func buttons(g) -> Array:
	return g.ui.root.find_children("*", "Button", true, false)

func _run() -> void:
	# a save written by the previous version, before difficulties existed
	DirAccess.remove_absolute("user://inkbound.cfg")
	var old := ConfigFile.new()
	old.set_value("p", "pages", [3, 2, 0, 0, 0])
	old.set_value("p", "cleared", [true, true, false, false, false])
	old.set_value("p", "reduced", false)
	old.save("user://inkbound.cfg")
	var g = await start_game()
	check(g.cleared == [true, true, false, false, false] and g.best_pages == [3, 2, 0, 0, 0], "old save keeps its progress")
	check(g.records[1].cleared == g.cleared and g.records[1].pages == g.best_pages, "old progress is filed under Adventure")
	check(not g.records[3].cleared[0] and g.difficulty == 1, "harder books start unstamped, Adventure selected")
	g.save()
	var cfg := ConfigFile.new()
	cfg.load("user://inkbound.cfg")
	check(cfg.get_value("p", "cleared") == [true, true, false, false, false], "re-saving leaves the old section intact")
	g.queue_free()
	await frames(3)

	DirAccess.remove_absolute("user://inkbound.cfg")
	g = await start_game()
	check(g.state == "title", "opens on title")
	g.begin_story()
	await frames(10)
	check(g.state == "choose" and buttons(g).size() == 5, "Begin asks for a difficulty first")
	var books := buttons(g).filter(func(b): return b.size.y > 300)
	books.sort_custom(func(a, b): return a.position.x < b.position.x)   # the focused book moves to the front
	books[2].pressed.emit()
	await frames(30)
	check(g.difficulty == 2 and g.state == "intro" and g.ui.intro != null, "choosing Inkstorm starts the comic")
	g.ui.intro.done()
	await frames(5)
	check(g.state == "play" and g.locked and g.sim.level.grove == 1, "comic panel holds the game on page 1")
	await frames(200)
	check(not g.locked and g.hp == 2, "the courier bursts out with Inkstorm's two hearts")
	g.show_title()
	g.show_room()
	await frames(3)
	var room = g.ui.root.get_children().back()
	check(room is AnimRoom and room.entries.size() > 40, "animation room opens")
	for i in room.entries.size():
		room.pick(i)
		room.step_frame(1)
		await process_frame
	g.show_title()
	g.show_map()
	await frames(3)
	check(g.state == "map", "chapter map opens")
	buttons(g)[1].pressed.emit()
	await frames(3)
	check(g.state == "choose", "entering a chapter asks for a difficulty")

	for d in 4:
		g.set_difficulty(d)
		g.play(0)
		await frames(10)
		var n: int = g.rules.hearts
		check(g.hp == n and g.sim.level.grove == 1 and g.sim.rules == g.rules, "%s: page 1 with %d hearts" % [g.rules.title, n])
		var p: Array = g.sim.level.pages[0]
		g.sim.x = p[0]
		g.sim.y = p[1]
		g.sim.vy = 0.0
		g.sim.invuln = 1.0
		await frames(2)
		check(g.pages == 1, "%s: page pickup" % g.rules.title)
		# fall into the water until the hearts are gone
		for i in n:
			g.sim.y = float(g.sim.level.height) + 180.0
			await frames(60)
		check(g.hp == n and g.sim.y < g.sim.level.height, "%s: losing every heart recovers" % g.rules.title)
		check((g.pages == 0) == g.rules.restart_page, "%s: page restart rule" % g.rules.title)
		var door: Array = g.sim.level.door
		g.sim.x = door[0]
		g.sim.y = door[1] - 40.0
		g.sim.vy = 0.0
		await frames(40)
		check(g.state == "play" and g.sim.level.grove == 2, "%s: page 1 gate leads to the sanctuary" % g.rules.title)
		var lv: Dictionary = g.sim.level
		g.sim.spawn(Vector2(lv.door[0], lv.boss.floor))
		g.sim.invuln = 99.0
		await frames(3)
		check(g.sim.boss_active() and g.state == "play", "%s: exit locked while the King stands" % g.rules.title)
		g.sim.bhp = 0
		g.sim.spawn(Vector2(lv.door[0], lv.boss.floor))
		await frames(3)
		check(g.state == "done" and g.records[d].cleared[0] and g.records[d].time[0] > 0.0, "%s: chapter completes and is recorded" % g.rules.title)
		await frames(130)
		check(buttons(g).size() >= 1, "%s: results page" % g.rules.title)

	g.set_difficulty(1)
	for w in range(1, 5):
		g.play(w)
		await frames(20)
		check(g.state == "play" and g.world == w and g.hp == 3, "chapter %d starts" % (w + 1))
		var lv: Dictionary = g.sim.level
		var p: Array = lv.pages[0]
		g.sim.x = p[0]
		g.sim.y = p[1]
		g.sim.vy = 0.0
		await frames(2)
		check(g.pages == 1, "chapter %d page pickup" % (w + 1))
		g.sim.y = 900.0
		await frames(60)
		check(g.hp == 2 and g.sim.y < 700.0, "chapter %d fall costs a heart and respawns" % (w + 1))
		g.set_pause(true)
		var t: float = g.sim.t
		await frames(10)
		check(g.sim.t == t, "chapter %d pause stops the world" % (w + 1))
		g.set_pause(false)
		var fy: float = lv.boss.floor
		g.sim.spawn(Vector2(lv.door[0], fy))
		g.sim.invuln = 99.0
		await frames(3)
		check(g.state == "play" and g.sim.boss_active() and g.hp == 3, "chapter %d boss starts, exit locked" % (w + 1))
		g.sim.y = 900.0
		await frames(90)
		check(g.sim.bmode == "wait" and g.sim.bhp == g.sim.boss_max(), "chapter %d boss resets after a fall" % (w + 1))
		g.sim.bhp = 0
		g.sim.spawn(Vector2(lv.door[0], fy))
		await frames(3)
		check(g.state == "done" and g.cleared[w], "chapter %d door completes" % (w + 1))
		await frames(130)

	cfg = ConfigFile.new()
	check(cfg.load("user://inkbound.cfg") == OK and cfg.get_value("p", "cleared") == [true, true, true, true, true], "progress saved")
	check(cfg.get_value("r3", "cleared")[0] and cfg.get_value("p", "difficulty") == 1, "per-difficulty records saved")
	DirAccess.remove_absolute("user://inkbound.cfg")
	print("FAILURES: %d" % fails)
	quit(1 if fails else 0)
