extends Node2D
## Owns the page: rooms, checkpoints, panel transitions, puzzle and ending.

const GAP := 1400.0
const SPAWNS := [Vector2(120, 600), Vector2(120, 600), Vector2(100, 600)]
const EXIT_X := 1245.0
const INKPOT := Vector2(230, 570)
const FRAGMENT := Vector2(1150, 540)

var rooms: Array[Room] = []
var player: Player
var balloon: Balloon
var hud: Hud
var camera: Camera2D
var current := 0
var falls := 0
var clock := 0.0
var playing := false
var finished := false
var reduced_motion := false
var _props: Node2D
var _ending: Tween

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_setup_input()
	var data := [
		["PAGE 1. The courier wakes on a page with no colour.", [Rect2(0, 600, 470, 130), Rect2(640, 600, 640, 130), Rect2(760, 490, 170, 34)]],
		["PAGE 2. Out here, words are solid. And they obey.", [Rect2(0, 600, 280, 130), Rect2(970, 320, 310, 410)]],
		["PAGE 3. The last drop of colour is over there.", [Rect2(0, 600, 440, 130), Rect2(830, 600, 450, 130)]],
	]
	for i in data.size():
		var room := Room.new()
		room.index = i
		room.caption = data[i][0]
		room.solids = data[i][1]
		room.position.x = i * GAP
		room.process_mode = Node.PROCESS_MODE_PAUSABLE
		add_child(room)
		rooms.append(room)
	balloon = Balloon.new()
	balloon.home = Vector2(380, 601)
	balloon.drift_range = Vector2(380, 860)
	balloon.rise_range = Vector2(330, 601)
	balloon.process_mode = Node.PROCESS_MODE_PAUSABLE
	rooms[1].add_child(balloon)
	_props = Node2D.new()
	_props.draw.connect(_draw_props)
	add_child(_props)
	player = preload("res://scenes/player.tscn").instantiate()
	player.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(player)
	camera = Camera2D.new()
	add_child(camera)
	hud = Hud.new()
	add_child(hud)
	hud.started.connect(_start)
	hud.resume_requested.connect(_set_pause.bind(false))
	hud.restart_room_requested.connect(func(): _set_pause(false); _respawn())
	hud.restart_all_requested.connect(restart_all)
	hud.motion_toggled.connect(toggle_motion)
	restart_all()
	hud.show_title(reduced_motion)

func _setup_input() -> void:
	var keys := {"left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "jump": [KEY_SPACE, KEY_W, KEY_UP], "dash": [KEY_SHIFT, KEY_K], "interact": [KEY_E], "pause": [KEY_ESCAPE, KEY_P], "restart": [KEY_R]}
	var pads := {"left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT, "jump": JOY_BUTTON_A, "dash": JOY_BUTTON_X, "interact": JOY_BUTTON_Y, "pause": JOY_BUTTON_START, "restart": JOY_BUTTON_BACK}
	for action: String in keys:
		if not InputMap.has_action(action):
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

func restart_all() -> void:
	if _ending:
		_ending.kill()
	get_tree().paused = false
	current = 0
	falls = 0
	clock = 0.0
	finished = false
	player.has_dash = false
	player.frozen = not playing
	player.facing = 1.0
	for r in rooms:
		r.colour = 0.0
		r.queue_redraw()
	hud.close()
	camera.position = Room.SIZE / 2
	hud.hint.visible = false
	_respawn(false)

func _start() -> void:
	playing = true
	player.frozen = false
	hud.close()

func toggle_motion() -> void:
	reduced_motion = not reduced_motion
	player.reduced_motion = reduced_motion
	hud.set_motion_label(reduced_motion)

func _set_pause(on: bool) -> void:
	get_tree().paused = on
	if on:
		hud.show_pause(reduced_motion)
	else:
		hud.close()

func _respawn(count := false) -> void:
	if count:
		falls += 1
	player.reset(Vector2(current * GAP, 0) + SPAWNS[current])
	balloon.reset()

func _enter(i: int) -> void:
	current = i
	_respawn()
	var target := Vector2(i * GAP, 0) + Room.SIZE / 2
	if reduced_motion:
		camera.position = target
	else:
		create_tween().tween_property(camera, "position", target, 0.55).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)

## Position of the player inside the current panel.
func local_pos() -> Vector2:
	return player.position - rooms[current].position

func on_balloon() -> bool:
	return current == 1 and player.is_on_floor() and _riding()

func _riding() -> bool:
	var d := local_pos() - balloon.position
	return absf(d.x) < Balloon.HALF + 15 and absf(d.y) < 12

func _unhandled_input(event: InputEvent) -> void:
	if not playing or finished:
		return
	if event.is_action_pressed("pause"):
		_set_pause(not get_tree().paused)
	elif not get_tree().paused:
		if event.is_action_pressed("restart"):
			_respawn()
		elif event.is_action_pressed("interact") and on_balloon():
			balloon.say_next()

func _physics_process(delta: float) -> void:
	if not playing or finished or get_tree().paused:
		return
	clock += delta
	var p := local_pos()
	if p.y > 800:
		_respawn(true)
	elif p.x > EXIT_X and current < rooms.size() - 1:
		_enter(current + 1)
	elif p.x > Room.SIZE.x - 30:
		player.position.x = rooms[current].position.x + Room.SIZE.x - 30
	if current == 2 and not player.has_dash and p.distance_to(INKPOT) < 55:
		player.has_dash = true
	if current == 2 and player.has_dash and (p + Vector2(0, -28)).distance_to(FRAGMENT) < 55:
		_finish()
	_update_hint()
	_props.queue_redraw()

func _update_hint() -> void:
	var t := ""
	match current:
		0: t = "Run with A / D. Jump with Space. Hold it to go higher."
		1:
			t = "Press E to change the word." if on_balloon() else "Hop on the balloon."
		2: t = "INK DASH: Jump, then Shift in mid air." if player.has_dash else "Take the ink pot."
	hud.hint.text = t
	hud.hint.visible = true

func _finish() -> void:
	finished = true
	player.frozen = true
	hud.hint.visible = false
	_props.queue_redraw()
	_ending = create_tween()
	var fade := func(v: float):
		for r in rooms:
			r.colour = v
			r.queue_redraw()
	_ending.tween_method(fade, 0.0, 1.0, 0.4 if reduced_motion else 2.2)
	_ending.tween_interval(1.2)
	_ending.tween_callback(func(): if finished: hud.show_end(clock, falls))

func _draw_props() -> void:
	var o := Vector2(2 * GAP, 0)
	if not player.has_dash:
		var c := o + INKPOT
		Ink.box(_props, Rect2(c.x - 18, c.y - 4, 36, 34), Ink.BLACK)
		Ink.box(_props, Rect2(c.x - 9, c.y - 16, 18, 12), Ink.PAPER)
		_props.draw_circle(c + Vector2(0, 12), 7, Ink.RED)
	if not finished:
		var c := o + FRAGMENT + Vector2(0, 0 if reduced_motion else sin(clock * 3.0) * 6.0)
		var star := PackedVector2Array()
		for i in 10:
			star.append(c + Vector2.from_angle(TAU * i / 10.0 - PI / 2) * (30.0 if i % 2 == 0 else 13.0))
		Ink.blob(_props, star, Ink.RED)
