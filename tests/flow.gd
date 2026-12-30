extends SceneTree
## Game-flow checks: menus, damage, respawn, pickups, pause, completion, saving.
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

func _run() -> void:
	DirAccess.remove_absolute("user://inkbound.cfg")
	var g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await frames(5)
	check(g.state == "title", "opens on title")
	g.begin_story()
	await frames(30)
	check(g.state == "intro" and g.ui.intro != null, "opening comic plays")
	g.ui.intro.done()
	await frames(5)
	check(g.state == "play" and g.view.show != null, "skipping the comic starts the prologue")
	g.set_pause(true)
	await frames(3)
	g.set_pause(false)
	g.finish_showcase()
	await frames(5)
	check(g.state == "play" and g.world == 0 and g.view.show == null and g.sim.level.has("boss"), "skipping the prologue starts chapter 1")
	g.show_title()
	g.show_room()
	await frames(3)
	var room = g.ui.root.get_children().back()
	check(room is AnimRoom and room.entries.size() > 50, "animation room opens")
	for i in room.entries.size():
		room.pick(i)
		room.step_frame(1)
		await process_frame
	g.show_title()
	g.show_map()
	await frames(3)
	check(g.state == "map", "chapter map opens")
	for w in 5:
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
		check(g.hp == 2 and g.sim.y < 700.0, "chapter %d fall costs a bottle and respawns" % (w + 1))
		g.set_pause(true)
		var t: float = g.sim.t
		await frames(10)
		check(g.sim.t == t, "chapter %d pause stops the world" % (w + 1))
		g.set_pause(false)
		var a: float = lv.boss.arena
		var fy: float = lv.boss.floor
		g.sim.spawn(Vector2(lv.door[0], fy))
		g.sim.invuln = 99.0
		await frames(3)
		check(g.state == "play", "chapter %d exit is locked while the boss stands" % (w + 1))
		check(g.sim.boss_active() and g.hp == 3, "chapter %d boss fight starts with full hearts" % (w + 1))
		g.sim.y = 900.0
		await frames(90)
		check(g.sim.bmode == "wait" and g.sim.bhp == g.sim.boss_max(), "chapter %d boss resets after a fall" % (w + 1))
		g.sim.bhp = 0
		g.sim.spawn(Vector2(lv.door[0], fy))
		await frames(3)
		check(g.state == "done" and g.cleared[w], "chapter %d door completes" % (w + 1))
		await frames(130)
		check(g.ui.root.find_children("*", "Button", true, false).size() >= 1, "chapter %d results page follows the cheer" % (w + 1))
	var cfg := ConfigFile.new()
	check(cfg.load("user://inkbound.cfg") == OK and cfg.get_value("p", "cleared") == [true, true, true, true, true], "progress saved")
	DirAccess.remove_absolute("user://inkbound.cfg")
	print("FAILURES: %d" % fails)
	quit(1 if fails else 0)
