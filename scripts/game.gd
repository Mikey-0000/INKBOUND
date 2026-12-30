extends Node2D
## Menus, saving, level flow and audio. LevelView draws the world.

const SAVE := "user://inkbound.cfg"
const NAMES := ["The Inkwood", "The Moonlit Keep", "After Hours", "Dreamwalker", "The Clockwork Eraser"]
const BLURB := ["Stomp and ride", "Cape glide", "Wall jump + dash", "Flip gravity", "The great escape"]

var sim := Sim.new()
var view: LevelView
var ui: Ui
var state := "title"
var world := 0
var hp := 3
var drops := 0
var taken := {}
var pages := 0
var check := Vector2.ZERO
var check_index := -1
var play_time := 0.0
var reduced := false
var best_pages := [0, 0, 0, 0, 0]
var cleared := [false, false, false, false, false]
var _music: AudioStreamPlayer
var _sfx: Array[AudioStreamPlayer] = []
var _next_sfx := 0
var _dash := false
var _flip := false
var _respawn_wait := 0.0
var freeze := 0          ## hit-stop frames
var slow := 0.0          ## slow motion after a boss falls
var _tick := 0
var _finish := 0.0       ## time left to celebrate before the results page
const BOSS_NAMES := ["The Acorn King", "Baron von Tome", "The Lantern Lord", "The Scribble Monster", "The Great Eraser"]
const BOSS_TIPS := ["Stomp him while he is dizzy.", "Stomp him from above.", "Dash into him when his tongue is out.", "Flip with him. Stomp when he rests.", "Stomp the key while he is stuck."]
const STOP := {"stomp": 4, "hurt": 7, "boss_hit": 11, "boss_down": 26}

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_setup_input()
	var cfg := ConfigFile.new()
	if cfg.load(SAVE) == OK:
		best_pages = cfg.get_value("p", "pages", best_pages)
		cleared = cfg.get_value("p", "cleared", cleared)
		reduced = cfg.get_value("p", "reduced", false)
	_music = AudioStreamPlayer.new()
	_music.volume_db = -8
	add_child(_music)
	for i in 6:
		var p := AudioStreamPlayer.new()
		add_child(p)
		_sfx.append(p)
	view = LevelView.new()
	view.process_mode = Node.PROCESS_MODE_PAUSABLE
	view.game = self
	add_child(view)
	ui = Ui.new()
	ui.game = self
	add_child(ui)
	show_title()

func _setup_input() -> void:
	var keys := {"left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "jump": [KEY_SPACE, KEY_W, KEY_UP], "dash": [KEY_SHIFT, KEY_K], "flip": [KEY_E, KEY_J], "pause": [KEY_ESCAPE, KEY_P]}
	var pads := {"left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT, "jump": JOY_BUTTON_A, "dash": JOY_BUTTON_X, "flip": JOY_BUTTON_Y, "pause": JOY_BUTTON_START}
	for action: String in keys:
		InputMap.add_action(action, 0.3)
		for k in keys[action]:
			var e := InputEventKey.new()
			e.physical_keycode = k
			InputMap.action_add_event(action, e)
		var b := InputEventJoypadButton.new()
		b.button_index = pads[action]
		b.device = -1
		InputMap.action_add_event(action, b)
	for side: Array in [["left", -1.0], ["right", 1.0]]:
		var m := InputEventJoypadMotion.new()
		m.axis = JOY_AXIS_LEFT_X
		m.axis_value = side[1]
		m.device = -1
		InputMap.action_add_event(side[0], m)

func save() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("p", "pages", best_pages)
	cfg.set_value("p", "cleared", cleared)
	cfg.set_value("p", "reduced", reduced)
	cfg.save(SAVE)

func music(track: String) -> void:
	var s: AudioStreamOggVorbis = load("res://audio/%s.ogg" % track)
	s.loop = true
	if _music.stream != s:
		_music.stream = s
		_music.play()

func sound(sfx: String) -> void:
	var p := _sfx[_next_sfx]
	_next_sfx = (_next_sfx + 1) % _sfx.size()
	p.stream = load("res://audio/%s.ogg" % sfx)
	p.play()

## The prologue: a comic panel, then the showcase stretch of The Inkwood.
func play_showcase() -> void:
	ui.page.turn()
	sound("turn")
	get_tree().paused = false
	world = 0
	load_level("show")
	state = "play"
	music("w0")
	ui.hud()
	view.show = Showcase.new(self)
	view.hide_hero = true
	view.show.locked = true
	view.show.scene = "panel"
	var panel := PanelBreak.new()
	panel.game = self
	add_child(panel)
	panel.finished.connect(func():
		if view.show:
			view.hide_hero = false
			view.courier.event("land")
			view.burst("slam_small")
			view.show.reveal(), CONNECT_DEFERRED)

func finish_showcase() -> void:
	play(0)

func _drop_showcase() -> void:
	if view.show:
		view.show.close()
		view.show = null
	for c in get_children():
		if c is PanelBreak:
			c.queue_free()

func begin_story() -> void:
	ui.page.turn()
	sound("turn")
	state = "intro"
	music("menu")
	ui.show_intro(play_showcase)

func show_title() -> void:
	get_tree().paused = false
	state = "title"
	load_world(0)
	music("menu")
	ui.title()

func show_map() -> void:
	ui.page.turn()
	sound("turn")
	get_tree().paused = false
	state = "map"
	music("menu")
	ui.map()

## Every drawing, played on its own.
func show_room() -> void:
	ui.page.turn()
	sound("turn")
	state = "room"
	ui.room()

func load_world(w: int) -> void:
	world = w
	load_level("w%d" % w)

func load_level(id: String) -> void:
	_drop_showcase()
	sim.load_level(JSON.parse_string(FileAccess.get_file_as_string("res://levels/%s.json" % id)))
	hp = 3
	drops = 0
	pages = 0
	taken = {}
	play_time = 0.0
	check = Vector2(sim.level.spawn[0], sim.level.spawn[1])
	check_index = -1
	_respawn_wait = 0.0
	freeze = 0
	slow = 0.0
	_finish = 0.0
	view.build()

func play(w: int) -> void:
	ui.page.turn()
	sound("turn")
	get_tree().paused = false
	load_world(w)
	state = "play"
	music("w%d" % w)
	ui.hud()
	ui.banner(NAMES[w], sim.level.subtitle)
	_opening_shot()

## A short look ahead down the path before settling on the courier.
func _opening_shot() -> void:
	if reduced:
		return
	view.director.play([[0.0, 1900.0, 420.0, 1.16], [1.1, 1750.0, 430.0, 1.13], [2.8, 640.0, 360.0, 1.0]])

func toggle_reduced() -> void:
	reduced = not reduced
	save()

func set_pause(on: bool) -> void:
	get_tree().paused = on
	if on:
		ui.pause()
	else:
		ui.hud()

func respawn() -> void:
	sim.spawn(check)
	view.snap_camera()
	ui.reveal()
	if sim.level.has("boss") and sim.bhp > 0:
		music("w%d" % world)

func _unhandled_input(event: InputEvent) -> void:
	if state != "play" or (view.show and view.hide_hero and view.show.scene == "panel"):
		return
	if view.director.cinematic() and (event.is_action_pressed("jump") or event.is_action_pressed("left") or event.is_action_pressed("right")):
		view.director.skip()
	if event.is_action_pressed("pause"):
		set_pause(not get_tree().paused)
	elif event.is_action_pressed("dash"):
		_dash = true
	elif event.is_action_pressed("flip"):
		_flip = true

func _physics_process(_delta: float) -> void:
	if _finish > 0.0 and not get_tree().paused:
		_finish -= Sim.DT
		if _finish <= 0.0 and state == "done":
			ui.complete()
	if get_tree().paused or state != "play":
		_dash = false
		_flip = false
		return
	if freeze > 0:
		freeze -= 1
		return
	_tick += 1
	if slow > 0.0:
		slow -= Sim.DT
		if _tick % 3 != 0:
			return
	play_time += Sim.DT
	if _respawn_wait > 0.0:
		_respawn_wait -= Sim.DT
		if _respawn_wait <= 0.0:
			if hp <= 0:
				hp = 3
			respawn()
		return
	var died := ""
	if view.show and view.show.step():
		sim.events.clear()      # a scripted moment is moving him
	else:
		var dead_before := sim.dead_mask
		died = sim.step(Input.get_axis("left", "right"), Input.is_action_pressed("jump"), _dash, _flip)
		if sim.dead_mask != dead_before:
			view.squash_enemies(dead_before)
	_dash = false
	_flip = false
	for e in sim.events:
		sound(e)
		view.burst(e)
		if not reduced:
			freeze = maxi(freeze, STOP.get(e, 0))
		if e == "boss_down":
			ui.restore_from((sim.boss_rect().get_center() - Vector2(view.cam, 0)))
		if e == "boss_start":
			hp = 3
			music("boss")
			ui.banner(BOSS_NAMES[world], BOSS_TIPS[world], true)
		elif e == "boss_down":
			slow = 0.0 if reduced else 0.7
			music("w%d" % world)
		if e == "hurt":
			hp -= 1
			if hp <= 0:
				died = "hurt"
	if died != "" and view.show:
		view.show.fell()
		return
	if died != "":
		if died == "fall":
			hp -= 1
			sound("hurt")
		_respawn_wait = 0.55
		view.die()
		return
	_collect()

func _collect() -> void:
	var me := Vector2(sim.x, sim.y)
	var lv := sim.level
	for i in lv.inks.size():
		if not taken.has("i%d" % i) and me.distance_to(Vector2(lv.inks[i][0], lv.inks[i][1])) < 38:
			taken["i%d" % i] = true
			drops += 1
			sound("drop")
			view.sparkle(Vector2(lv.inks[i][0], lv.inks[i][1]), Color("ffd23a"))
	for i in lv.pages.size():
		if not taken.has("p%d" % i) and me.distance_to(Vector2(lv.pages[i][0], lv.pages[i][1])) < 48:
			taken["p%d" % i] = true
			pages += 1
			hp = mini(3, hp + 1)
			sound("page")
			view.sparkle(Vector2(lv.pages[i][0], lv.pages[i][1]), Color("ff6a4a"))
	for i in lv.checkpoints.size():
		var c := Vector2(lv.checkpoints[i][0], lv.checkpoints[i][1])
		if i > check_index and absf(sim.x - c.x) < 40 and absf(sim.y + Sim.HH - c.y) < 90:
			check_index = i
			check = c
			sound("post")
			view.sparkle(c + Vector2(0, -60), Color("fff1a0"))
	var door := Vector2(lv.door[0], lv.door[1] - 50)
	if sim.bhp <= 0 and me.distance_to(door) < 55:
		state = "done"
		sound("win")
		cleared[world] = true
		best_pages[world] = maxi(best_pages[world], pages)
		save()
		view.fx.say("DELIVERED!", Vector2(sim.x, sim.y - 90), 56, Color("ffd23a"))
		for i in 10:
			view.fx.add("twinkle", Vector2(sim.x, sim.y - 20), 1.0, Color("ffd23a"), Vector2.from_angle(i * TAU / 10.0) * 420.0, 0.0, 1.0, 7.0)
		_finish = 1.8
