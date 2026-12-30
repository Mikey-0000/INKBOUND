extends Node2D
## Menus, saving, level flow and audio. LevelView draws the world.

const SAVE := "user://inkbound.cfg"
const NAMES := ["The Forgotten Inkwood", "The Moonlit Keep", "After Hours", "Dreamwalker", "The Clockwork Eraser"]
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
var difficulty := 1       ## 0 Storybook, 1 Adventure, 2 Inkstorm, 3 The Final Draft
var rules: Difficulty
var records: Array = []   ## per difficulty: completion, best times and stamps
var got_seal := false
var deaths := 0           ## hearts lost this chapter, for the flawless stamp
var new_stamps: Array = []
var locked := false       ## the comic panel is still on screen
var _page_wait := 0.0
var _music: AudioStreamPlayer
var _sfx: Array[AudioStreamPlayer] = []
var _next_sfx := 0
var _dash := false
var _flip := false
var _ink := false
var _ink_drops := 0       ## drops counted towards the next stroke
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
		difficulty = clampi(cfg.get_value("p", "difficulty", 1), 0, 3)
	_load_records(cfg)
	set_difficulty(difficulty)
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
	var keys := {"left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "jump": [KEY_SPACE, KEY_W, KEY_UP], "dash": [KEY_SHIFT, KEY_K], "flip": [KEY_E, KEY_J], "ink": [KEY_Q, KEY_L], "pause": [KEY_ESCAPE, KEY_P]}
	var pads := {"left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT, "jump": JOY_BUTTON_A, "dash": JOY_BUTTON_X, "flip": JOY_BUTTON_Y, "ink": JOY_BUTTON_RIGHT_SHOULDER, "pause": JOY_BUTTON_START}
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
	# the engine gives menus no controller button to confirm or go back with
	for pair: Array in [["ui_accept", JOY_BUTTON_A], ["ui_cancel", JOY_BUTTON_B]]:
		var b := InputEventJoypadButton.new()
		b.button_index = pair[1]
		b.device = -1
		if not InputMap.action_has_event(pair[0], b):
			InputMap.action_add_event(pair[0], b)

func save() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("p", "pages", best_pages)
	cfg.set_value("p", "cleared", cleared)
	cfg.set_value("p", "reduced", reduced)
	cfg.set_value("p", "difficulty", difficulty)
	for d in 4:
		for key: String in records[d]:
			cfg.set_value("r%d" % d, key, records[d][key])
	cfg.save(SAVE)

static func blank_record() -> Dictionary:
	return {"cleared": [false, false, false, false, false], "pages": [0, 0, 0, 0, 0], "time": [0.0, 0.0, 0.0, 0.0, 0.0], "flawless": [false, false, false, false, false], "seal": false}

## A save from before difficulties existed was played on what is now Adventure.
func _load_records(cfg: ConfigFile) -> void:
	records = [blank_record(), blank_record(), blank_record(), blank_record()]
	for d in 4:
		for key: String in records[d]:
			if cfg.has_section_key("r%d" % d, key):
				records[d][key] = cfg.get_value("r%d" % d, key)
	if not cfg.has_section("r1") and not cfg.has_section_key("p", "difficulty"):
		records[1].cleared = cleared.duplicate()
		records[1].pages = best_pages.duplicate()

func set_difficulty(d: int) -> void:
	difficulty = clampi(d, 0, 3)
	rules = load("res://difficulty/%d.tres" % difficulty)
	sim.rules = rules

## There is always one stroke to hand, except on the Final Draft, where it must be earned.
func fill_nib() -> void:
	if difficulty < 3:
		sim.ink = maxi(sim.ink, 1)

## Stamps for finishing chapter one on the two hard settings change the courier's trail.
func trail_colour() -> Color:
	if records[3].cleared[0]:
		return Color("ff7ad9")
	if records[2].cleared[0]:
		return Color("ffd23a")
	return Color(0, 0, 0, 0)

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

## Choose how the story should be told, then carry on with `after`.
func choose_difficulty(after: Callable, back: Callable) -> void:
	sound("turn")
	get_tree().paused = false
	state = "choose"
	ui.choose(func(d: int):
		set_difficulty(d)
		save()
		after.call(), back)

func begin_story() -> void:
	choose_difficulty(_tell_intro, show_title)

func _tell_intro() -> void:
	ui.page.turn()
	sound("turn")
	state = "intro"
	music("menu")
	ui.show_intro(_break_out)

## The comic panel the courier bursts out of, straight into Page 1.
func _break_out() -> void:
	play(0, false)
	locked = true
	view.hide_hero = true
	view.director.skip()
	view.snap_camera()
	var panel := PanelBreak.new()
	panel.game = self
	add_child(panel)
	panel.finished.connect(func():
		locked = false
		view.hide_hero = false
		view.courier.event("land")
		ui.banner(sim.level.name, sim.level.subtitle)
		_opening_shot(), CONNECT_DEFERRED)

func _drop_panel() -> void:
	locked = false
	for c in get_children():
		if c is PanelBreak:
			c.queue_free()

func show_title() -> void:
	get_tree().paused = false
	state = "title"
	load_level("grove_1")
	world = 0
	music("menu")
	ui.title()

func show_map() -> void:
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
	drops = 0
	pages = 0
	play_time = 0.0
	deaths = 0
	got_seal = false
	load_level("grove_%d" % difficulty if w == 0 else "w%d" % w)

func load_level(id: String) -> void:
	_drop_panel()
	if ui and ui.cut:
		ui.cut.stop()
	sim.load_level(JSON.parse_string(FileAccess.get_file_as_string("res://levels/%s.json" % id)))
	hp = rules.hearts
	taken = {}
	check = Vector2(sim.level.spawn[0], sim.level.spawn[1])
	check_index = -1
	_ink_drops = 0
	fill_nib()
	_respawn_wait = 0.0
	_page_wait = 0.0
	freeze = 0
	slow = 0.0
	_finish = 0.0
	view.build()

func play(w: int, announce := true) -> void:
	ui.page.turn()
	sound("turn")
	get_tree().paused = false
	load_world(w)
	state = "play"
	music("w%d" % w)
	ui.hud()
	if announce:
		ui.banner(sim.level.get("name", NAMES[w]), sim.level.subtitle)
		_opening_shot()

## A short look ahead down the path before settling on the courier.
func _opening_shot() -> void:
	if reduced:
		return
	if sim.level.get("grove", 0) == 1:     # down from the canopy to the doorstep
		view.director.play([[0.0, 4640.0, 560.0, 1.12], [1.0, 4200.0, 640.0, 1.08], [3.0, 640.0, 1080.0, 1.0]])
	elif not sim.level.has("grove"):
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
	fill_nib()
	view.snap_camera()
	ui.reveal()
	if sim.level.has("boss") and sim.bhp > 0:
		music("w%d" % world)

func _unhandled_input(event: InputEvent) -> void:
	if state == "done" and _finish > 0.0 and event.is_action_pressed("jump"):
		_finish = Sim.DT      # straight to the results
	if state != "play" or locked:
		return
	if view.director.cinematic() and (event.is_action_pressed("jump") or event.is_action_pressed("left") or event.is_action_pressed("right")):
		view.director.skip()
	if event.is_action_pressed("jump") and ui.cut.showing():
		ui.cut.stop()
	if event.is_action_pressed("pause"):
		set_pause(not get_tree().paused)
	elif event.is_action_pressed("dash"):
		_dash = true
	elif event.is_action_pressed("flip"):
		_flip = true
	elif event.is_action_pressed("ink"):
		_ink = true
		if sim.ink == 0 and not sim.grounded:
			view.fx.say("NO INK", Vector2(sim.x, sim.y - 60), 30, Color("fff1d6"))

func _physics_process(_delta: float) -> void:
	if _finish > 0.0 and not get_tree().paused:
		_finish -= Sim.DT
		if _finish <= 0.0 and state == "done":
			ui.complete()
	if get_tree().paused or state != "play" or locked:
		_dash = false
		_flip = false
		_ink = false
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
	if _page_wait > 0.0:
		_page_wait -= Sim.DT
		if _page_wait <= 0.0:
			_next_page()
		return
	if _respawn_wait > 0.0:
		_respawn_wait -= Sim.DT
		if _respawn_wait <= 0.0:
			if hp <= 0 and rules.restart_page and sim.level.has("grove"):
				_restart_page()
			else:
				if hp <= 0:
					hp = rules.hearts
				respawn()
		return
	var dead_before := sim.dead_mask
	var died := sim.step(Input.get_axis("left", "right"), Input.is_action_pressed("jump"), _dash, _flip, _ink)
	if sim.dead_mask != dead_before:
		view.squash_enemies(dead_before)
	_dash = false
	_flip = false
	_ink = false
	for e in sim.events:
		sound({"switch": "post", "ink": "turn"}.get(e, e))
		view.burst(e)
		if not reduced:
			freeze = maxi(freeze, STOP.get(e, 0))
		if e == "boss_down":
			ui.restore_from((sim.boss_rect().get_center() - Vector2(view.cam, 0)))
		if e == "boss_start":
			hp = rules.hearts
			music("boss")
			ui.banner(BOSS_NAMES[world], BOSS_TIPS[world], true)
		elif e == "boss_down":
			slow = 0.0 if reduced else 0.7
			music("w%d" % world)
		if e == "hurt":
			hp -= 1
			deaths += 1
			if hp <= 0:
				died = "hurt"
	if died != "":
		if died == "fall":
			hp -= 1
			deaths += 1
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
			_ink_drops += 1
			if _ink_drops >= 8:       # eight drops fill the nib once more
				_ink_drops = 0
				sim.ink = mini(Sim.INK_MAX, sim.ink + 1)
			view.sparkle(Vector2(lv.inks[i][0], lv.inks[i][1]), Color("ffd23a"))
	for i in lv.pages.size():
		if not taken.has("p%d" % i) and me.distance_to(Vector2(lv.pages[i][0], lv.pages[i][1])) < 48:
			taken["p%d" % i] = true
			pages += 1
			hp = mini(rules.hearts, hp + 1)
			sound("page")
			view.sparkle(Vector2(lv.pages[i][0], lv.pages[i][1]), Color("ff6a4a"))
	for i in lv.checkpoints.size():
		var c := Vector2(lv.checkpoints[i][0], lv.checkpoints[i][1])
		if i > check_index and absf(sim.x - c.x) < 40 and absf(sim.y + Sim.HH - c.y) < 90:
			check_index = i
			check = c
			sound("post")
			view.sparkle(c + Vector2(0, -60), Color("fff1a0"))
	if not got_seal and not lv.get("seal", []).is_empty() and me.distance_to(Vector2(lv.seal[0], lv.seal[1])) < 46:
		got_seal = true
		sound("page")
		view.sparkle(Vector2(lv.seal[0], lv.seal[1]), Color("ffd23a"))
		view.fx.say("GOLDEN SEAL!", Vector2(sim.x, sim.y - 80), 40, Color("ffd23a"))
	var door := Vector2(lv.door[0], lv.door[1] - 50)
	if sim.bhp <= 0 and me.distance_to(door) < 55:
		if sim.level.get("grove", 0) == 1:
			sound("turn")
			ui.page.turn()
			_page_wait = 0.25
			return
		_finish_chapter()

func _next_page() -> void:
	var keep := taken
	load_level("gate")
	taken = {}
	for k: String in keep:       # pages already found stay found
		if k.begins_with("p"):
			taken["was_" + k] = true
	ui.banner(sim.level.name, sim.level.subtitle)
	ui.reveal()

## Inkstorm: losing every heart sends you back to the top of the page.
func _restart_page() -> void:
	var id := "gate" if sim.level.grove == 2 else "grove_%d" % difficulty
	if id != "gate":
		drops = 0
		pages = 0
		got_seal = false
	load_level(id)
	ui.reveal()
	music("w0")
	ui.banner("Once more", "Inkstorm: the page begins again.")

func _finish_chapter() -> void:
	state = "done"
	sound("win")
	var rec: Dictionary = records[difficulty]
	var w := world
	new_stamps = []
	if not rec.cleared[w]:
		new_stamps.append("COMPLETED")
	if deaths == 0 and not rec.flawless[w]:
		new_stamps.append("FLAWLESS")
		rec.flawless[w] = true
	if got_seal and not rec.seal:
		new_stamps.append("GOLDEN SEAL")
		rec.seal = true
	if rec.time[w] == 0.0 or play_time < rec.time[w]:
		rec.time[w] = play_time
	rec.cleared[w] = true
	rec.pages[w] = maxi(rec.pages[w], pages)
	cleared[w] = true
	best_pages[w] = maxi(best_pages[w], pages)
	save()
	view.fx.say("DELIVERED!", Vector2(sim.x, sim.y - 90), 56, Color("ffd23a"))
	for i in 10:
		view.fx.add("twinkle", Vector2(sim.x, sim.y - 20), 1.0, Color("ffd23a"), Vector2.from_angle(i * TAU / 10.0) * 420.0, 0.0, 1.0, 7.0)
	_finish = 1.8
	if not reduced:
		ui.cut.ending(world)
