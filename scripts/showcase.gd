class_name Showcase
extends RefCounted
## The prologue's director: scripted, playable moments in The Inkwood.
## It drives a few actors and, briefly, the courier. The Sim stays the authority
## on movement whenever the player has control.

const TREE := Vector2(2050, 600)
const POT := Vector2(3520, 320)
const PERCH_Y := 600.0
const LEAVES := 8
const CHECKPOINTS := [Vector2(300, 600), Vector2(2480, 320), Vector2(3440, 320), Vector2(4640, 320), Vector2(6450, 500)]
const BIRD_HANG := 99.0      ## how far the courier's feet hang below the talons

var game
var view
var sim: Sim
var t := 0.0
var locked := false
var scene := ""              ## the scripted moment in progress
var scene_t := 0.0
var done := {}
var check := CHECKPOINTS[0]

var tree_state := "asleep"
var tree_t := 0.0
var flowers: Array = []
var birds: Array = []
var acorn := {"x": 3060.0, "state": "idle", "t": 0.0, "face": -1.0}
var eraser_x := 5200.0
var brush_x := 3380.0
var leaf_t: Array = []
var pot_state := "idle"
var pot_t := 0.0
var bird := Vector2(-500, 0)
var bird_state := ""
var bird_t := 0.0
var mail_state := "idle"
var mail_t := 0.0
var sketch: Sketch
var _from := Vector2.ZERO

func _init(owner) -> void:
	game = owner
	view = owner.view
	sim = owner.sim
	var r := RandomNumberGenerator.new()
	r.seed = 5
	for group: Array in [[760.0, 7, PERCH_Y], [1640.0, 3, PERCH_Y], [2620.0, 3, 320.0], [4700.0, 4, 320.0], [6560.0, 7, 500.0]]:
		for i in int(group[1]):
			flowers.append({"x": group[0] + i * 46.0 + r.randf_range(-10, 10), "y": group[2], "hue": r.randi() % 3, "off": r.randf() * 2.0,
				"size": r.randf_range(0.62, 0.82), "dance": 0.0, "wait": i * 0.09})
	for x: float in [940.0, 1000.0, 1760.0, 2900.0, 4560.0, 6380.0]:
		var y := 600.0 if x < 2410 else (320.0 if x < 5050 else 500.0)
		birds.append({"at": Vector2(x, y), "vel": Vector2.ZERO, "state": "perch", "t": r.randf() * 3.0, "face": 1.0 if r.randf() < 0.5 else -1.0})
	for i in LEAVES:
		leaf_t.append(-1.0)
	sketch = Sketch.new()
	sketch.view = view
	sketch.tools = draw_tools
	game.add_child(sketch)
	game.move_child(sketch, game.ui.get_index())

func close() -> void:
	sketch.queue_free()
	view.courier.force("")

# ---------------------------------------------------------------- logic

func _begin(name: String) -> void:
	scene = name
	scene_t = 0.0
	done[name] = true
	locked = true
	sim.vx = 0.0

func _end() -> void:
	scene = ""
	locked = false
	view.courier.force("")

func _cam(keys: Array) -> void:
	if not game.reduced:
		view.director.play(keys)

func _here() -> float:
	return view.director.x + 640.0

## Where the follow camera will want to be, as a look-at point.
func _home() -> float:
	return clampf(sim.x - 490.0, 0.0, float(sim.level.width) - 1280.0) + 640.0

func _say(text: String, at: Vector2, size := 44, col := Color("f2c23a")) -> void:
	view.fx.say(text, at, size, col)

## The panel has burst; look around before handing over.
func reveal() -> void:
	_begin("reveal")
	game.ui.banner("Prologue", sim.level.subtitle)
	_cam([[0.0, 300.0, 520.0, 1.7], [0.9, 300.0, 520.0, 1.7], [2.3, 900.0, 420.0, 1.12], [3.9, 2150.0, 340.0, 1.1], [4.7, 2150.0, 340.0, 1.1], [5.9, 640.0, 360.0, 1.0]])

## Called every physics tick. Returns true while the courier is not under player control.
func step() -> bool:
	var dt := Sim.DT
	t += dt
	scene_t += dt
	tree_t += dt
	pot_t += dt
	mail_t += dt
	bird_t += dt
	_critters(dt)
	_acorn(dt)
	for i in CHECKPOINTS.size():
		var c: Vector2 = CHECKPOINTS[i]
		if c.x > check.x and sim.grounded and absf(sim.x - c.x) < 90.0 and absf(sim.y + Sim.HH - c.y) < 40.0:
			check = c
	match scene:
		"":
			_triggers()
		"reveal":
			if scene_t > 1.4 and scene_t < 2.6:
				view.courier.force("wave")
			else:
				view.courier.force("")
			if scene_t > 5.9 or (scene_t > 0.6 and not view.director.cinematic()):
				_end()
		"tree":
			_tree_scene()
		"erase":
			_erase_scene()
		"paint":
			_paint_scene(dt)
		"bird":
			_bird_scene()
			return true
		"mail":
			_mail_scene()
	if locked:
		sim.vx = 0.0
		if sim.grounded:
			sim.t += dt
			sim.vy = 0.0
		else:       # finish the fall before standing to watch
			sim.step(0.0, false, false, false)
			if sim.grounded:
				view.courier.event("land")
				view.burst("land")
	return locked

func _triggers() -> void:
	if not done.has("tree") and sim.x > 1790.0 and sim.grounded:
		_begin("tree")
		sim.face = 1.0
		_cam([[0.0, _here(), 360.0, 1.0], [0.7, 2130.0, 390.0, 1.22], [3.6, 2160.0, 380.0, 1.22], [4.3, _home(), 360.0, 1.0]])
	elif not done.has("erase") and sim.x > 3380.0 and sim.grounded and sim.y < 320.0:
		_begin("erase")
		sim.face = 1.0
		eraser_x = 5100.0
		sketch.erase_world = 5300.0
		sketch.on = true
		game.music("boss")
		_cam([[0.0, _here(), 360.0, 1.0], [0.8, 4150.0, 320.0, 1.08], [2.4, 3800.0, 320.0, 1.08], [3.2, _home(), 360.0, 1.0]])
	elif done.has("erase") and not done.has("paint") and pot_state == "idle" and sim.vy > 0.0 and absf(sim.x - POT.x) < 50.0 and sim.y + Sim.HH > POT.y - 84.0 and sim.y + Sim.HH < POT.y - 24.0:
		pot_state = "splash"
		pot_t = 0.0
		_begin("paint")
		sim.vy = -620.0
		sim.grounded = false
		view.courier.event("bounce")
		game.sound("bounce")
		_say("SPLOSH!", POT + Vector2(0, -130), 52, Color("4fb3b0"))
		_cam([[0.0, _here(), 360.0, 1.0], [0.6, 3700.0, 320.0, 1.12], [3.6, 4350.0, 320.0, 1.05], [4.3, _home(), 360.0, 1.0]])
		brush_x = 3450.0
	elif not done.has("bird") and sim.x > 4940.0 and sim.x < 5050.0 and sim.grounded:
		_begin("bird")
		sim.face = 1.0
		_from = Vector2(sim.x, sim.y + Sim.HH)
		bird_state = "swoop"
		bird_t = 0.0
		game.sound("flip")
	elif not done.has("mail") and sim.x > 6920.0 and sim.grounded:
		_begin("mail")
		sim.face = 1.0

func _tree_scene() -> void:
	if scene_t > 0.5 and tree_state == "asleep":
		tree_state = "wake"
		tree_t = 0.0
		game.sound("slam")
		view.director.shake = 0.0 if game.reduced else 6.0
	if scene_t > 0.8 and scene_t < 2.3:
		view.courier.force("surprise")
	elif scene_t >= 2.3:
		view.courier.force("wave")
	if tree_state == "wake" and tree_t > 2.8:
		tree_state = "awake"
		for p: Array in Flipbook.cast_info("tree").palms:
			sim.solids.append(Rect2(TREE.x + p[0] - 75.0, TREE.y + p[1], 150.0, 22.0))
		view.wood.react("page", Vector2(sim.x, sim.y))
		game.sound("page")
		_say("HOP ON!", TREE + Vector2(200, -330))
	if scene_t > 3.7:
		_end()

func _erase_scene() -> void:
	eraser_x = lerpf(5100.0, 3900.0, smoothstep(0.3, 2.4, scene_t))
	sketch.erase_world = eraser_x - 260.0 if scene_t < 2.4 else lerpf(3640.0, -900.0, smoothstep(2.4, 3.1, scene_t))
	if scene_t > 0.5:
		view.courier.force("surprise")
	if int(scene_t * 60.0) % 24 == 12 and scene_t < 2.4:
		game.sound("erase")
		_say("SKRRUB!", Vector2(eraser_x, 120), 56, Color("ef8fa8"))
	if scene_t > 3.3:
		tree_state = "worried"
		_end()

func _paint_scene(dt: float) -> void:
	if scene_t < 0.6:
		return
	brush_x += 360.0 * dt
	sketch.paint_world = brush_x
	view.courier.force("wave" if scene_t > 1.4 else "")
	for i in LEAVES:
		var x := 3600.0 + i * 112.0
		if leaf_t[i] < 0.0 and brush_x > x + 40.0:
			leaf_t[i] = t
			sim.solids.append(Rect2(x, 320.0, 112.0, 22.0))
			game.sound("drop")
			view.sparkle(Vector2(x + 56, 310), Color("93b45c"))
	if scene_t > 4.2:
		sketch.on = false
		brush_x = 9000.0
		tree_state = "awake"
		game.music("w0")
		game.sound("win")
		view.wood.react("boss_down", Vector2(sim.x, sim.y))
		_say("COLOUR'S BACK!", Vector2(sim.x + 200, 150), 60)
		_end()

func _bird_scene() -> void:
	sim.t += Sim.DT
	var hang := Vector2(0, -BIRD_HANG)
	if bird_state == "swoop":
		var u := smoothstep(0.0, 1.0, minf(1.0, bird_t / 1.2))
		var start := _from + Vector2(-760, -520)
		bird = start.lerp(_from + hang, u) + Vector2(0, sin(u * PI) * 70.0)
		view.courier.force("surprise" if bird_t > 0.4 else "")
		if bird_t >= 1.2:
			bird_state = "carry"
			bird_t = 0.0
			view.courier.force("glide")
			sim.grounded = false
			view.fx.add("impact", _from + Vector2(0, -60), 0.8, Color("fff1a0"))
			_say("HOLD TIGHT!", _from + Vector2(40, -200))
			game.sound("jump")
	else:
		var u := minf(1.0, bird_t / 4.6)
		var e := u * u * (3.0 - 2.0 * u)
		var a := _from
		var b := Vector2(6440, 500)
		var feet := a.lerp(b, e) + Vector2(0, -sin(e * PI) * 40.0 - sin(u * PI * 6.0) * 12.0 * sin(u * PI))
		sim.x = feet.x
		sim.y = feet.y - Sim.HH
		bird = feet + hang
		if u >= 1.0:
			sim.grounded = true
			view.courier.event("land")
			view.burst("land")
			bird_state = "leave"
			bird_t = 0.0
			_end()

func _mail_scene() -> void:
	if scene_t > 0.3 and mail_state == "idle":
		view.courier.force("celebrate")
		game.sound("post")
	if scene_t > 1.2 and mail_state == "idle":
		mail_state = "happy"
		mail_t = 0.0
		game.sound("win")
		_say("DELIVERED!", Vector2(sim.x + 40, sim.y - 180), 64)
		view.wood.react("boss_down", Vector2(sim.x, sim.y))
		for i in 10:
			view.fx.add("twinkle", Vector2(7060, 390), 1.0, Color("ffd23a"), Vector2.from_angle(i * TAU / 10.0) * 380.0, 0.0, 1.0, 7.0)
	if scene_t > 4.2:
		scene = "over"
		game.finish_showcase.call_deferred()

func fell() -> void:
	sim.spawn(check)
	view.snap_camera()
	view.courier.event("hurt")
	game.ui.reveal()
	game.sound("hurt")

func _critters(dt: float) -> void:
	var hero := Vector2(sim.x, sim.y)
	for f in flowers:
		if absf(hero.x - f.x) < 130.0 and absf(hero.y - f.y) < 130.0 and f.dance <= 0.0:
			f.dance = 3.0 + f.wait
		f.dance -= dt
	for b in birds:
		b.t += dt
		if b.state == "perch" and hero.distance_to(b.at) < 180.0:
			b.state = "startle"
			b.t = 0.0
			b.face = signf(b.at.x - sim.x + 0.1)
		elif b.state == "startle" and b.t > 0.36:
			b.state = "fly"
			b.vel = Vector2(b.face * 190.0, -170.0)
		elif b.state == "fly":
			b.at += b.vel * dt
			b.vel.y -= 50.0 * dt

func _acorn(dt: float) -> void:
	acorn.t += dt
	var st: String = acorn.state
	var floor_y := 320.0
	var on_bank := sim.y < 330.0 and sim.x > 2420.0 and sim.x < 3600.0
	match st:
		"idle":
			if on_bank and sim.x > 2720.0 and scene == "":
				_acorn_to("notice")
				acorn.face = signf(sim.x - acorn.x + 0.1)
				game.sound("page")
		"notice":
			if acorn.t > 0.75:
				_acorn_to("antic")
		"antic":
			acorn.face = signf(sim.x - acorn.x + 0.1)
			if acorn.t > 1.0:
				_acorn_to("charge")
				game.sound("dash")
		"charge":
			acorn.x += acorn.face * 420.0 * dt
			if (acorn.x - sim.x) * acorn.face > 170.0 or acorn.x < 2480.0 or acorn.x > 3340.0:
				_acorn_to("skid")
		"skid":
			acorn.x = clampf(acorn.x + acorn.face * 300.0 * maxf(0.0, 1.0 - acorn.t / 0.5) * dt, 2450.0, 3370.0)
			if acorn.t > 0.6:
				_acorn_to("dizzy")
		"dizzy":
			if acorn.t > 2.6:
				_acorn_to("notice")
				acorn.face = signf(sim.x - acorn.x + 0.1)
		"squash":
			if acorn.t > 1.0:
				_acorn_to("walk")
				acorn.face = -1.0
		"walk":   # off home, thoroughly beaten
			acorn.x -= 110.0 * dt
	if locked or acorn.state in ["squash", "walk"]:
		return
	var box := Rect2(acorn.x - 28.0, floor_y - 62.0, 56.0, 62.0)
	if not box.intersects(sim.body()):
		return
	if sim.vy > 40.0 and sim.y + Sim.HH < box.position.y + 34.0:
		_acorn_to("squash")
		sim.vy = -560.0
		sim.grounded = false
		sim.held = false
		view.burst("stomp")
		game.sound("stomp")
		game.freeze = 0 if game.reduced else 5
	elif acorn.state == "charge" and sim.invuln <= 0.0:
		sim.invuln = 1.2
		sim.vx = acorn.face * 330.0
		sim.vy = -400.0
		sim.lock = 0.25
		sim.grounded = false
		view.burst("hurt")
		game.sound("hurt")
		_acorn_to("skid")

func _acorn_to(state: String) -> void:
	acorn.state = state
	acorn.t = 0.0

# ---------------------------------------------------------------- drawing

func draw_back(o: Vector2) -> void:
	_draw_tree(o)
	for f in flowers:
		var x: float = f.x + o.x
		if x < -80.0 or x > 1360.0:
			continue
		var dancing: bool = f.dance > 0.0 and f.dance < 3.0
		Flipbook.draw_cast(view, "flower%d" % f.hue, "dance" if dancing else "sway", t + (0.0 if dancing else f.off), Vector2(x, f.y + o.y + 3), f.size)
	for b in birds:
		var at: Vector2 = b.at + o
		if at.x > -80.0 and at.x < 1360.0 and at.y > -80.0:
			Flipbook.draw_cast(view, "bird", b.state, b.t, at, 0.85, b.face)
	Flipbook.draw_cast(view, "mailbox", mail_state, mail_t, Vector2(7060, 500) + o, 0.95)
	if done.has("erase"):
		Flipbook.draw_cast(view, "inkpot", pot_state, pot_t, POT + o + Vector2(0, 3), 0.7)
		if pot_state == "splash" and pot_t > 0.6:
			pot_state = "idle"
	for i in LEAVES:
		if leaf_t[i] >= 0.0:
			var at := Vector2(3600.0 + i * 112.0 + 56.0, 320.0 + sin(t * 2.0 + i) * 1.5) + o
			Flipbook.draw_cast(view, "leaf", "unfold", t - leaf_t[i], at + Vector2(0, 8), 0.94)
	if acorn.x > 2470.0:
		var anim: String = acorn.state
		Flipbook.draw_cast(view, "acorn", anim, acorn.t, Vector2(acorn.x, 322) + o, 0.72, acorn.face)

func _draw_tree(o: Vector2) -> void:
	var at := TREE + o
	if at.x < -500.0 or at.x > 1600.0:
		return
	Flipbook.draw_cast(view, "tree", tree_state, tree_t, at, 1.0)
	if tree_state in ["awake", "worried"] or (tree_state == "wake" and tree_t > 1.0):
		var blink := fmod(t, 3.7) > 3.55
		for e: Array in Flipbook.cast_info("tree").eyes:
			var eye := at + Vector2(e[0], e[1])
			var look := (Vector2(sim.x, sim.y - 20.0) + o - eye).normalized() * Vector2(8, 12)
			if blink:
				view.draw_circle(eye, 23.0, Color("946944"))
				view.draw_arc(eye + Vector2(0, -6), 18.0, 0.3, PI - 0.3, 14, Color("140d14"), 7.0, true)
			else:
				view.draw_circle(eye + look, 9.0 if tree_state == "worried" else 12.0, Color("140d14"))
				view.draw_circle(eye + look + Vector2(4, -4), 3.5, Color.WHITE)

func draw_front(o: Vector2) -> void:
	if bird_state != "":
		var at := bird
		if bird_state == "leave":
			at += Vector2(bird_t * 420.0, -bird_t * bird_t * 170.0)
		Flipbook.draw_cast(view, "bigbird", "carry" if bird_state == "carry" else "fly", t, at + o, 1.0)
		if bird_state == "leave" and bird_t > 2.5:
			bird_state = ""
## Drawn above the pencil layer, in level coordinates.
func draw_tools(on: CanvasItem) -> void:
	if scene == "erase":
		Flipbook.draw_cast(on, "eraser", "rub", t, Vector2(eraser_x, 430.0 + sin(t * 11.0) * 30.0), 1.05, -1.0)
	if scene == "paint" and scene_t > 0.6:
		Flipbook.draw_cast(on, "brush", "sweep", t, Vector2(brush_x, 330.0 + sin(t * 7.0) * 22.0), 1.0)
