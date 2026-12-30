extends SceneTree
## Drive every menu with only a keyboard, then only a controller.
var g
var fails := 0
func wait(n: int) -> void:
	for i in n:
		await process_frame
func key(code: int) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.keycode = code
		e.physical_keycode = code
		e.pressed = down
		Input.parse_input_event(e)
		await wait(3)
func pad(btn: int) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = btn
		e.pressed = down
		e.pressure = 1.0 if down else 0.0
		Input.parse_input_event(e)
		await wait(3)
func press(keys: bool, what: String) -> void:
	var k := {"down": KEY_DOWN, "right": KEY_RIGHT, "ok": KEY_ENTER, "pause": KEY_ESCAPE, "jump": KEY_SPACE, "ink": KEY_Q}
	var j := {"down": JOY_BUTTON_DPAD_DOWN, "right": JOY_BUTTON_DPAD_RIGHT, "ok": JOY_BUTTON_A, "pause": JOY_BUTTON_START, "jump": JOY_BUTTON_A, "ink": JOY_BUTTON_RIGHT_SHOULDER}
	if keys:
		await key(k[what])
	else:
		await pad(j[what])
func focus() -> String:
	var f := root.gui_get_focus_owner()
	return "-" if f == null else str(f.name)
func check(ok: bool, what: String) -> void:
	print("%s %s (focus=%s state=%s)" % ["PASS" if ok else "FAIL", what, focus(), g.state])
	if not ok:
		fails += 1
func _init() -> void:
	_run.call_deferred()
func _run() -> void:
	g = load("res://scenes/main.tscn").instantiate()
	root.add_child(g)
	await wait(60)
	for device in ["keys", "pad"]:
		var k: bool = device == "keys"
		g.ui.title()
		g.state = "title"
		await wait(60)
		var a := focus()
		await press(k, "down")
		check(a != "-" and focus() != a, device + ": title focus moves")
		g.show_map()
		await wait(120)
		a = focus()
		await press(k, "right")
		check(a != "-" and focus() != a, device + ": chapter tabs move")
		g.set_difficulty(1)
		g.play(0, false)
		g.view.director.skip()
		g.sim.invuln = 999.0
		await wait(30)
		await press(k, "pause")
		check(paused and focus() == "Keep", device + ": pause opens on Keep reading")
		await press(k, "down")
		check(focus() == "Checkpoint", device + ": pause list moves")
		for i in 2:
			await press(k, "down")
		await press(k, "ok")
		await wait(6)
		check(focus() == "Motion", device + ": settings open")
		await press(k, "down")
		await press(k, "down")
		await press(k, "ok")
		await wait(6)
		check(focus() == "Keep", device + ": back returns to the list")
		await press(k, "ok")
		await wait(6)
		check(not paused, device + ": keep reading resumes")
		var strokes: int = g.sim.ink
		await press(k, "jump")
		g.sim.vy = -300.0
		g.sim.grounded = false
		await press(k, "ink")
		await wait(4)
		check(g.sim.ink < strokes, device + ": draw a ledge")
		g._finish_chapter()
		await wait(180)
		check(focus() == "Next", device + ": results open on Next chapter")
		await press(k, "right")
		check(focus() == "Again", device + ": results buttons move")
		await press(k, "ok")
		await wait(30)
		check(g.state == "play", device + ": play again starts the chapter")
	print("FAILURES: %d" % fails)
	quit()
