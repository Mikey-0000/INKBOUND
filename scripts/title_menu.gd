class_name TitleMenu
extends Control
## The title screen: the approved illustration cut into layers, with live things to poke.
## Everything is laid out in the concept's own 1672x941 pixels and scaled to the window.

const SERIF := preload("res://fonts/serif.woff2")
const CREAM := Color("fde9c9")
const RED := Color("ee3b2b")
const DARK := Color("17111f")
const K := 1280.0 / 1672.0
const EYES := [[Vector2(1042.5, 389), Vector2(10.5, 32)], [Vector2(1116, 370), Vector2(13.5, 27)]]
const PATH := [Vector2(822, 775), Vector2(818, 792), Vector2(805, 806), Vector2(783, 817), Vector2(761, 828), Vector2(755, 838), Vector2(773, 845), Vector2(805, 841), Vector2(827, 828), Vector2(842, 812), Vector2(860, 798), Vector2(882, 795), Vector2(899, 804), Vector2(907, 827)]
const FACE := Vector2(1090, 385)
const SATCHEL := Vector2(1232, 652)
const MAP := Vector2(825, 815)
const DOOR := Vector2(1450, 742)

var game
var still := false           ## reduced motion
var age := 0.0
var buttons: Array[InkButton] = []
var _art: Control            ## everything that drifts with the pointer
var _logo: TextureRect
var _branch: TextureRect
var _live: Control           ## eyes, letters, map ink and door light
var _front: Control          ## falling leaves and the ink wipe
var _settings: Control
var _column: Control
var _mouse := Vector2(836, 470)
var _look := Vector2.ZERO
var _blink := 2.5
var _wink := 0.0
var _map := 0.0
var _door := 0.0
var _leaf_tex := tex("leaf")
var _letters: Array[Dictionary] = []
var _leaves: Array[Dictionary] = []
var _wipe := -1.0
var _then: Callable

static func tex(n: String) -> Texture2D:
	return load("res://art/title/%s.png" % n)

func _ready() -> void:
	size = Vector2(1672, 941)
	scale = Vector2.ONE * K
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	var back := ColorRect.new()
	back.color = DARK
	back.size = size
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(back)
	_art = _holder(self)
	_art.pivot_offset = Vector2(1672, 941) / 2
	_picture(_art, "art", Vector2.ZERO)
	_live = _holder(_art)
	_live.draw.connect(_draw_live)
	var sh := Shader.new()
	sh.code = """shader_type canvas_item;
uniform float amount = 1.0;
void vertex() {
	// pinned at the collar, freer towards the tail
	float k = smoothstep(0.22, 1.0, UV.x) * amount;
	VERTEX.y += sin(TIME * 4.2 - UV.x * 7.0) * 11.0 * k;
	VERTEX.x += sin(TIME * 2.9 - UV.y * 5.0) * 4.0 * k;
}"""
	var m := ShaderMaterial.new()
	m.shader = sh
	m.set_shader_parameter("amount", 0.0 if still else 1.0)
	# a mesh with enough points for the ripple to bend
	var cloth := MeshInstance2D.new()
	cloth.name = "cloth"
	cloth.texture = tex("cape")
	cloth.material = m
	cloth.mesh = _grid(tex("cape").get_size(), 24, 18)
	cloth.position = Vector2(1006, 17)
	_art.add_child(cloth)
	_branch = _picture(_art, "branch", Vector2(3, 0))
	_column = _holder(self)
	_logo = _picture(_column, "logo", Vector2(49, 133))
	_logo.pivot_offset = _logo.texture.get_size() / 2
	_menu()
	_front = _holder(self)
	_front.draw.connect(_draw_front)
	for i in (0 if still else 16):
		_leaves.append(_leaf(true))
	if not still:
		_logo.modulate.a = 0.0
		_logo.scale = Vector2.ONE * 1.14
		var t := _logo.create_tween().set_parallel()
		t.tween_property(_logo, "modulate:a", 1.0, 0.45).set_delay(0.15)
		t.tween_property(_logo, "scale", Vector2.ONE, 0.6).set_delay(0.15).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		for i in buttons.size():
			var b := buttons[i]
			var at := b.position
			b.position = at - Vector2(700, 0)
			b.create_tween().tween_property(b, "position", at, 0.5).set_delay(0.5 + i * 0.09).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _grid(s: Vector2, nx: int, ny: int) -> ArrayMesh:
	var v := PackedVector2Array()
	var uv := PackedVector2Array()
	var idx := PackedInt32Array()
	for y in ny + 1:
		for x in nx + 1:
			var p := Vector2(float(x) / nx, float(y) / ny)
			v.append(p * s)
			uv.append(p)
	for y in ny:
		for x in nx:
			var a := y * (nx + 1) + x
			idx.append_array([a, a + 1, a + nx + 1, a + 1, a + nx + 2, a + nx + 1])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return mesh

func _holder(parent: Control) -> Control:
	var c := Control.new()
	c.size = Vector2(1672, 941)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(c)
	return c

func _picture(parent: Control, n: String, at: Vector2) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex(n)
	t.position = at
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(t)
	return t

func _menu() -> void:
	var specs := [
		["BEGIN STORY", "t_begin", "envelope", Vector2(55, 405), Vector2(522, 98), func(): _leave(game.begin_story)],
		["CHAPTERS", "t_chapters", "book", Vector2(57, 533), Vector2(495, 89), func(): _leave(game.show_map)],
		["SETTINGS", "t_settings", "gear", Vector2(58, 648), Vector2(494, 89), func(): _open_settings(true)],
		["ANIMATION ROOM", "t_room", "clapper", Vector2(68, 772), Vector2(336, 44), func(): _leave(game.show_room)],
	]
	for i in specs.size():
		var s: Array = specs[i]
		var b := InkButton.new()
		b.text = ""
		b.name = s[0].capitalize().replace(" ", "")
		b.label = tex(s[1])
		b.label_at = [Vector2(90, 425), Vector2(90, 548), Vector2(90, 662), Vector2(65, 772)][i] - s[3]
		b.icon_kind = s[2]
		b.link = i == 3
		b.still = still
		b.position = s[3]
		b.size = s[4]
		b.pressed.connect(func(): game.sound("post"); s[5].call())
		_column.add_child(b)
		buttons.append(b)
	var v := _picture(_column, "t_version", Vector2(30, 885))
	v.modulate = Color(CREAM, 0.6)
	for i in buttons.size():
		buttons[i].focus_neighbor_top = buttons[i].get_path_to(buttons[(i + buttons.size() - 1) % buttons.size()])
		buttons[i].focus_neighbor_bottom = buttons[i].get_path_to(buttons[(i + 1) % buttons.size()])

func start_focus(i: int) -> void:
	buttons[i].grab_focus()

## Flood the screen with ink, then go.
func _leave(then: Callable) -> void:
	if _wipe >= 0.0:
		return
	if still:
		then.call()
		return
	_wipe = 0.0
	_then = then

func _open_settings(on: bool) -> void:
	for b in buttons:
		b.focus_mode = Control.FOCUS_NONE if on else Control.FOCUS_ALL
		b.visible = not on
	if _settings:
		_settings.queue_free()
		_settings = null
	if not on:
		buttons[2].grab_focus()
		return
	_settings = _holder(_column)
	var head := Label.new()
	head.text = "Settings"
	head.position = Vector2(58, 380)
	head.add_theme_font_override("font", SERIF)
	head.add_theme_font_size_override("font_size", 54)
	head.add_theme_color_override("font_color", CREAM)
	_settings.add_child(head)
	var rows: Array[InkButton] = []
	for i in 3:
		var b := InkButton.new()
		b.words = ["REDUCED MOTION: " + ("ON" if game.reduced else "OFF"), "SOUND: " + ("OFF" if AudioServer.is_bus_mute(0) else "ON"), "BACK"][i]
		b.name = ["Motion", "Sound", "Back"][i]
		b.still = still
		b.position = Vector2(57, 475 + i * 112)
		b.size = Vector2(520, 89)
		_settings.add_child(b)
		rows.append(b)
	rows[0].pressed.connect(func():
		game.sound("post")
		game.toggle_reduced()
		game.ui.title(2, true))
	rows[1].pressed.connect(func():
		AudioServer.set_bus_mute(0, not AudioServer.is_bus_mute(0))
		game.sound("post")
		rows[1].words = "SOUND: " + ("OFF" if AudioServer.is_bus_mute(0) else "ON")
		rows[1].queue_redraw())
	rows[2].pressed.connect(func(): game.sound("post"); _open_settings(false))
	for i in 3:
		rows[i].focus_neighbor_top = rows[i].get_path_to(rows[(i + 2) % 3])
		rows[i].focus_neighbor_bottom = rows[i].get_path_to(rows[(i + 1) % 3])
	rows[0].grab_focus()

func open_settings() -> void:
	_open_settings(true)

## What sits under the pointer, if anything.
func _spot(p: Vector2) -> String:
	if p.distance_to(FACE) < 105.0: return "face"
	if p.distance_to(SATCHEL) < 80.0: return "satchel"
	if Rect2(720, 750, 220, 115).has_point(p): return "map"
	if Rect2(1385, 660, 135, 160).has_point(p): return "door"
	return ""

func poke(what: String) -> void:
	match what:
		"face":
			_wink = 0.9
			game.sound("jump")
		"satchel":
			game.sound("post")
			for i in 5:
				_letters.append({"p": SATCHEL + Vector2(0, -30), "v": Vector2(randf_range(-260, 190), randf_range(-620, -380)), "a": randf_range(-0.5, 0.5), "s": randf_range(-3, 3), "t": 0.0})
		"map":
			_map = 0.001
			game.sound("turn")
		"door":
			_door = 1.6
			game.sound("page")

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var what := _spot(_art.get_global_transform().affine_inverse() * event.position)
		if what:
			poke(what)
	elif event.is_action_pressed("ui_cancel") and _settings:
		_open_settings(false)

func _leaf(anywhere: bool) -> Dictionary:
	return {"p": Vector2(randf_range(580, 1672), randf_range(0, 941) if anywhere else -40.0), "v": Vector2(randf_range(-55, -15), randf_range(30, 75)), "push": Vector2.ZERO, "a": randf() * TAU, "s": randf_range(0.4, 1.0), "ph": randf() * TAU}

func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	age += delta
	var was := _mouse
	_mouse = get_local_mouse_position()
	var spot := _spot(_mouse)
	Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if spot else Input.CURSOR_ARROW)
	if spot == "map" and _map == 0.0:
		_map = 0.001
	if spot == "door":
		_door = maxf(_door, 0.6)
	var aim := (_mouse - FACE).limit_length(400.0) / 400.0
	_look = _look.lerp(Vector2(aim.x * 6.0, aim.y * 8.0), minf(1.0, delta * 9.0))
	_blink -= delta
	if _blink < -0.13:
		_blink = randf_range(2.0, 4.5)
	_wink = maxf(0.0, _wink - delta)
	_door = maxf(0.0, _door - delta)
	if _map > 0.0:
		_map = minf(_map + delta * 0.75, 3.0)
		if _map >= 3.0 and spot != "map":
			_map = 0.0
	if not still:
		var lean := (_mouse / Vector2(1672, 941) - Vector2(0.5, 0.5)).clamp(Vector2(-0.5, -0.5), Vector2(0.5, 0.5))
		_art.scale = Vector2.ONE * 1.016
		_art.position = _art.position.lerp(-lean * Vector2(16, 10), minf(1.0, delta * 3.0))
		_branch.rotation = sin(age * 1.1) * 0.012
	var speed := (_mouse - was) / maxf(delta, 0.001)
	for i in _leaves.size():
		var l := _leaves[i]
		if l.p.distance_to(_mouse) < 90.0 and speed.length() > 80.0:
			l.push += speed.limit_length(900.0) * delta * 6.0
		l.push *= pow(0.2, delta)
		l.p += (l.v + l.push + Vector2(sin(age * 1.6 + l.ph) * 30.0, 0)) * delta
		l.a += (0.7 + l.push.length() * 0.01) * delta * signf(l.v.x + 35.0)
		if l.p.y > 980.0 or l.p.x < 540.0 or l.p.x > 1720.0:
			_leaves[i] = _leaf(false)
	for e in _letters:
		e.t += delta
		e.v.y += 900.0 * delta
		e.p += e.v * delta
		e.a += e.s * delta
	_letters = _letters.filter(func(e): return e.t < 1.6)
	if _wipe >= 0.0:
		_wipe += delta / 0.38
		if _wipe >= 1.0:
			_wipe = -1.0
			_then.call()
			return
	_live.queue_redraw()
	_front.queue_redraw()

func _ellipse(c: CanvasItem, at: Vector2, r: Vector2, col: Color) -> void:
	var p := PackedVector2Array()
	for i in 28:
		p.append(at + Vector2(cos(i * TAU / 28), sin(i * TAU / 28)) * r)
	c.draw_colored_polygon(p, col)
	p.append(p[0])
	c.draw_polyline(p, col, 1.2, true)

func _draw_live() -> void:
	var c := _live
	# the courier's eyes
	for i in 2:
		var at: Vector2 = EYES[i][0] + _look
		var r: Vector2 = EYES[i][1]
		if i == 0 and _wink > 0.0:
			c.draw_arc(at + Vector2(0, 10), 15, PI + 0.5, TAU - 0.5, 14, DARK, 8.0, true)
		elif _blink < 0.0:
			c.draw_line(at + Vector2(-r.x - 2, 2), at + Vector2(r.x + 2, -3), DARK, 7.0, true)
		else:
			_ellipse(c, at, r, DARK)
	# ink racing along the map
	if _map > 0.0:
		var total := 0.0
		for i in PATH.size() - 1:
			total += PATH[i].distance_to(PATH[i + 1])
		var left := total * clampf(_map, 0.0, 1.0)
		var tip: Vector2 = PATH[0]
		for i in PATH.size() - 1:
			var seg: float = PATH[i].distance_to(PATH[i + 1])
			var to: Vector2 = PATH[i].lerp(PATH[i + 1], clampf(left / seg, 0.0, 1.0))
			c.draw_line(PATH[i], to, RED, 6.0, true)
			c.draw_circle(to, 3.0, RED)
			tip = to
			left -= seg
			if left <= 0.0:
				break
		c.draw_circle(tip, 8.0, RED)
		if _map > 1.0:  # delivered: a wax seal lands on the last dot
			var k := minf((_map - 1.0) * 5.0, 1.0)
			var end: Vector2 = PATH[-1]
			c.draw_circle(end, lerpf(34.0, 17.0, k), Color(RED, k))
			c.draw_arc(end, lerpf(22.0, 10.0, k), 0.4, 5.6, 20, Color(CREAM, k), 2.5, true)
	# the doorway wakes
	if _door > 0.0:
		var k := minf(_door * 2.0, 1.0)
		for i in 8:
			var d := Vector2.from_angle(i * TAU / 8 + age * 0.8)
			c.draw_line(DOOR + d * 30.0, DOOR + d * (33.0 + 12.0 * k + 4.0 * sin(age * 9.0 + i)), Color(CREAM, k), 3.0, true)
		_star(c, DOOR, 30.0 + 6.0 * sin(age * 7.0), Color(CREAM, k))

func _star(c: CanvasItem, at: Vector2, r: float, col: Color) -> void:
	var p := PackedVector2Array()
	for i in 8:
		p.append(at + Vector2.from_angle(i * TAU / 8 - PI / 2) * (r if i % 2 == 0 else r * 0.24))
	c.draw_colored_polygon(p, col)

func _draw_front() -> void:
	var c := _front
	var leaf := _leaf_tex
	for l in _leaves:
		c.draw_set_transform(l.p, l.a, Vector2(l.s * (0.55 + 0.45 * absf(cos(age * 2.0 + l.ph))), l.s))
		c.draw_texture(leaf, -leaf.get_size() / 2)
	for e in _letters:
		var fade := clampf((1.6 - e.t) * 2.5, 0.0, 1.0)
		c.draw_set_transform(e.p, e.a, Vector2.ONE)
		c.draw_rect(Rect2(-32, -22, 64, 44), Color(CREAM, fade))
		c.draw_rect(Rect2(-32, -22, 64, 44), Color(DARK, fade), false, 4.0)
		c.draw_polyline(PackedVector2Array([Vector2(-31, -21), Vector2(0, 4), Vector2(31, -21)]), Color(DARK, fade), 3.5, true)
		c.draw_circle(Vector2(0, 4), 8.0, Color(RED, fade))
	c.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if _wipe >= 0.0:  # a ragged tide of ink from the left
		var x := lerpf(-260.0, 1900.0, _wipe * _wipe * (3.0 - 2.0 * _wipe))
		var edge: Array[float] = []
		for i in 97:
			var y := i * 10.0
			edge.append(x + 55.0 * sin(y * 0.014) + 26.0 * sin(y * 0.041 + 2.0) + 9.0 * sin(y * 0.13) + 60.0 * (1.0 - y / 941.0))
		for pass_ in [[46.0, RED], [0.0, DARK]]:
			# one slice per step, so the shape can never cross itself
			for i in 96:
				var a: float = maxf(edge[i] + pass_[0], -9.0)
				var b: float = maxf(edge[i + 1] + pass_[0], -9.0)
				c.draw_colored_polygon(PackedVector2Array([Vector2(-10, i * 10.0 - 4), Vector2(a, i * 10.0 - 4), Vector2(b, i * 10.0 + 7), Vector2(-10, i * 10.0 + 7)]), pass_[1])

func _exit_tree() -> void:
	Input.set_default_cursor_shape(Input.CURSOR_ARROW)
