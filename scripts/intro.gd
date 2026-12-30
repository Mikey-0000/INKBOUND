class_name Intro
extends Control
## The opening pages: comic panels slide in, speak, and lose their colour.

signal finished

const INK := Color("140d14")
const PAPER := Color("f6ecd2")
const BIG := preload("res://fonts/w0.woff2")
const HAND := preload("res://fonts/PatrickHand-Regular.ttf")
const PAGE_2 := 8.6
const END := 17.2
const DRAIN := """shader_type canvas_item;
uniform float drain = 0.0;
uniform float front = 1.3;
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float wave = front - SCREEN_UV.x + sin(SCREEN_UV.y * 17.0) * 0.025 + sin(SCREEN_UV.y * 41.0) * 0.01;
	float grey = dot(c.rgb, vec3(0.3, 0.59, 0.11));
	float k = drain * step(wave, 0.0);
	c.rgb = mix(c.rgb, vec3(grey * 0.6 + 0.38), k);
	c.rgb = mix(c.rgb, vec3(0.08, 0.05, 0.08), drain * (1.0 - smoothstep(0.0, 0.012, abs(wave))));
	COLOR = c;
}"""

var game
var age := 0.0
var panels: Array = []
var _page := 1
var _played := {}
var _drain: Array[ShaderMaterial] = []
var _over: Control
var _art := {}

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	for n in ["sky.webp", "far.webp", "mid.webp", "sun2.png", "sun3.png", "mark_mill.png", "blades.png", "mark_house.png", "mark_village.png", "mark_oak.png", "s0.webp"]:
		_art[n.get_slice(".", 0)] = load("res://art/w0/" + n)
	_over = Control.new()
	_over.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_over.draw.connect(_draw_over)
	add_child(_over)
	_build_page_one()

func _sh(drained: bool) -> ShaderMaterial:
	var s := Shader.new()
	s.code = DRAIN
	var m := ShaderMaterial.new()
	m.shader = s
	if drained:
		_drain.append(m)
	return m

## A framed window onto a small scene. It slides in from `from` at time `at`.
func _panel(rect: Rect2, from: Vector2, at: float, tilt: float) -> Control:
	var p := Control.new()
	p.position = rect.position + from
	p.size = rect.size
	p.pivot_offset = rect.size / 2.0
	p.rotation = tilt
	p.clip_contents = true
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(p)
	move_child(_over, -1)
	var frame := Control.new()
	frame.size = rect.size
	frame.z_index = 1
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.draw.connect(func():
		frame.draw_rect(Rect2(Vector2.ZERO, rect.size), INK, false, 14.0)
		frame.draw_rect(Rect2(Vector2(10, 10), rect.size - Vector2(20, 20)), Color(PAPER, 0.8), false, 2.0))
	p.add_child(frame)
	panels.append({"node": p, "to": rect.position, "from": rect.position + from, "at": at})
	return p

## Adds a drawn layer to a panel. `paint` gets the layer and the shot's own clock.
func _layer(p: Control, at: float, paint: Callable, mat: Material = null) -> Control:
	var c := Control.new()
	c.size = p.size
	c.pivot_offset = p.size / 2.0
	c.material = mat
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func(): paint.call(c, maxf(0.0, age - at)))
	c.set_meta("at", at)
	p.add_child(c)
	return c

## Slow camera moves: zoom from a to b while sliding by `slide`, over `secs`.
func _camera(c: Control, a: float, b: float, slide: Vector2, secs: float) -> void:
	c.set_meta("cam", [a, b, slide, secs])

func _tex(c: CanvasItem, name: String, at: Vector2, scale := 1.0) -> void:
	var t: Texture2D = _art[name]
	c.draw_texture_rect(t, Rect2(at, t.get_size() * scale), false)

## Sky and two ranks of hills, sliding at different speeds.
func _country(c: CanvasItem, size: Vector2, x: float, scale: float) -> void:
	_tex(c, "sky", Vector2(-40 - fmod(x * 0.05, 40.0), -60 * scale), scale)
	_tex(c, "far", Vector2(-fmod(x * 0.25 + 200.0, 500.0), size.y - 690 * scale), scale)
	_tex(c, "mid", Vector2(-fmod(x * 0.6 + 300.0, 700.0), size.y - 660 * scale), scale)

func _ground(c: CanvasItem, y: float, x: float) -> void:
	var t: Texture2D = _art["s0"]
	var w := t.get_width() - 48.0
	var start := -fmod(x, w)
	while start < 1300.0:
		c.draw_texture(t, Vector2(start - 24.0, y - 24.0))
		start += w

## Dark leaves close to the lens.
func _foreground(c: CanvasItem, size: Vector2, x: float) -> void:
	for i in 14:
		var at := Vector2(fposmod(i * 137.0 - x, size.x + 200.0) - 100.0, size.y + 16.0)
		for k in 3:
			var a := -PI / 2.0 + (k - 1) * 0.5 + sin(age * 1.7 + i + k) * 0.08
			var tip := at + Vector2.from_angle(a) * (52.0 + (i % 3) * 16.0)
			var side := Vector2.from_angle(a + PI / 2.0) * 13.0
			c.draw_colored_polygon(PackedVector2Array([at - side * 0.4, at.lerp(tip, 0.55) - side, tip, at.lerp(tip, 0.55) + side, at + side * 0.4]), Color("24361f"))

func _build_page_one() -> void:
	# wide: the whole country, waking up
	var a := _panel(Rect2(60, 36, 1160, 350), Vector2(0, -460), 0.2, -0.008)
	var wide := _layer(a, 0.2, func(c: Control, t: float):
		_country(c, c.size, t * 26.0, 1.0)
		_tex(c, "sun3", Vector2(860, 26 - minf(t, 2.0) * 3.0 + sin(t * 2.0) * 4.0), 0.75)
		_tex(c, "mark_mill", Vector2(150 - t * 8.0, 70), 0.95)
		var hub := Vector2(150 - t * 8.0, 70) + Vector2(32, 26)
		var blades: Texture2D = _art["blades"]
		c.draw_set_transform(hub, t * 0.9, Vector2.ONE * 0.8)
		c.draw_texture(blades, -blades.get_size() / 2.0)
		c.draw_set_transform(Vector2.ZERO)
		_tex(c, "mark_house", Vector2(420 - t * 10.0, 90), 0.92)
		_tex(c, "mark_village", Vector2(780 - t * 12.0, 150), 0.8)
		for i in 5:
			var at := Vector2(-80 + t * (90.0 + i * 8.0) - i * 70.0, 70 + i * 17.0 + sin(t * 3.0 + i) * 9.0)
			Flipbook.draw_cast(c, "bird", "fly", t + i * 0.13, at, 0.55)
		_ground(c, 322, t * 14.0)
		Flipbook.draw_courier(c, "walk", Flipbook.index(Flipbook.courier(), "walk", t), Vector2(300 + t * 46.0, 322), 0.36)
		for i in 9:
			Flipbook.draw_cast(c, "flower%d" % (i % 3), "dance", t + i * 0.2, Vector2(640 + i * 56.0 - t * 14.0, 326), 0.55)
		_foreground(c, c.size, t * 60.0))
	_camera(wide, 1.12, 1.0, Vector2(24, 0), 6.0)
	# medium: he reads the address, then waves
	var b := _panel(Rect2(60, 408, 470, 280), Vector2(-560, 0), 2.4, 0.012)
	var medium := _layer(b, 2.4, func(c: Control, t: float):
		_country(c, c.size, 620.0 + t * 8.0, 0.8)
		_ground(c, 252, 300.0)
		for i in 6:
			Flipbook.draw_cast(c, "flower%d" % (i % 3), "dance" if t > 2.6 else "sway", t + i * 0.3, Vector2(30 + i * 84.0, 262), 0.85)
		var f := Flipbook.courier("cine")
		var read := 2.6
		var anim := "read_letter" if t < read else "wave"
		Flipbook.draw_courier(c, anim, Flipbook.index(f, anim, t if t < read else t - read), Vector2(215, 268), 0.98, 1.0, 1.0, Color.WHITE, "cine")
		_foreground(c, c.size, 40.0 + t * 10.0))
	_camera(medium, 1.0, 1.14, Vector2(-8, 16), 6.0)
	# tracking: off he goes, and straight out of the frame
	var d := _panel(Rect2(556, 408, 664, 280), Vector2(760, 0), 5.0, -0.012)
	_layer(d, 5.0, func(c: Control, t: float):
		_country(c, c.size, 900.0 + t * 420.0, 0.8)
		_ground(c, 244, t * 520.0)
		var k := clampf((t - 0.5) / 3.0, 0.0, 1.0)
		var at := Vector2(lerpf(-110, 790, k * k * 0.6 + k * 0.4), 250)
		if k > 0.0 and k < 1.0:
			for i in 4:
				c.draw_line(at + Vector2(-90 - i * 26, -40 - i * 18), at + Vector2(-190 - i * 40, -40 - i * 18), Color(1, 1, 1, 0.8), 5.0, true)
		Flipbook.draw_courier(c, "run", Flipbook.index(Flipbook.courier("cine"), "run", t), at, 0.82, 1.0, 1.0, Color.WHITE, "cine")
		_foreground(c, c.size, t * 800.0))

func _build_page_two() -> void:
	for p in panels:
		p.node.queue_free()
	panels.clear()
	# low angle: something very large, seen from the ground
	var at := PAGE_2 + 0.1
	var a := _panel(Rect2(60, 36, 780, 648), Vector2(0, 760), at, -0.01)
	var back := _layer(a, at, func(c: Control, t: float):
		_country(c, c.size, 500.0 + t * 6.0, 1.4)
		_tex(c, "sun2", Vector2(450, 40), 0.9)
		_tex(c, "mark_oak", Vector2(60, 250), 1.0)
		_ground(c, 590, 0.0), _sh(true))
	var front := _layer(a, at, func(c: Control, t: float):
		var k := clampf((t - 1.0) / 3.2, 0.0, 1.0)
		var shake := 0.0 if game.reduced or k <= 0.0 else 1.0
		var pos := Vector2(lerpf(1150, 470, k) + sin(age * 17.0) * 16.0 * shake, 600 + sin(age * 9.0) * 30.0 * shake)
		Flipbook.draw_cast(c, "eraser", "rub", t, pos, 2.1, -1.0, Color.WHITE, -0.1)
		var f := Flipbook.courier("cine")
		var anim := "surprise" if t > 1.3 else "idle_look"
		Flipbook.draw_courier(c, anim, Flipbook.index(f, anim, maxf(0.0, t - 1.3)), Vector2(130, 606), 0.62, 1.0, 1.0, Color.WHITE, "cine")
		for i in 16:
			var u := fposmod(t * 0.7 + i * 0.137, 1.0)
			if k > 0.1:
				c.draw_circle(pos + Vector2(-190 - u * 230, -260 + (i % 7) * 50 + u * u * 190), 5.0 + (i % 3) * 3.0, Color("ef8fa8")))
	_camera(back, 1.0, 1.12, Vector2(0, -22), 7.0)
	_camera(front, 1.0, 1.08, Vector2(0, -12), 7.0)
	# close-up: fright, then a set jaw
	var at_b := PAGE_2 + 3.6
	var b := _panel(Rect2(866, 36, 354, 648), Vector2(520, 0), at_b, 0.014)
	var close := _layer(b, at_b, func(c: Control, t: float):
		c.draw_rect(Rect2(Vector2.ZERO, c.size), Color("f2c23a") if age > PAGE_2 + 5.4 else Color("b9c4c0"))
		var centre := Vector2(c.size.x / 2.0, 330)
		for i in 20:
			var ang := i * TAU / 20.0 + (age * 0.4 if not game.reduced else 0.0)
			c.draw_colored_polygon(PackedVector2Array([centre, centre + Vector2.from_angle(ang) * 700.0, centre + Vector2.from_angle(ang + 0.14) * 700.0]), Color(1, 1, 1, 0.28))
		var f := Flipbook.courier("cine")
		var anim := "determined" if age > PAGE_2 + 5.4 else "surprise"
		var since := age - PAGE_2 - 5.4 if anim == "determined" else t
		Flipbook.draw_courier(c, anim, Flipbook.index(f, anim, since), Vector2(c.size.x / 2.0 - 30, 770), 2.2, 1.0, 1.0, Color.WHITE, "cine"))
	_camera(close, 1.0, 1.12, Vector2(0, 30), 5.0)

func _once(key: String, sfx: String) -> void:
	if not _played.has(key):
		_played[key] = true
		game.sound(sfx)

func _process(delta: float) -> void:
	age += delta
	if _page == 1 and age >= PAGE_2:
		_page = 2
		game.ui.page.turn()
		game.sound("turn")
		_drain.clear()
		_build_page_two()
	for p in panels:
		var t := clampf((age - p.at) / 0.55, 0.0, 1.0)
		if game.reduced:
			t = 1.0 if age >= p.at else 0.0
		var back := 1.0 + 2.0 * pow(t - 1.0, 3) + pow(t - 1.0, 2)
		p.node.position = (p.from as Vector2).lerp(p.to, back)
		if t > 0.0:
			_once("p%.1f" % p.at, "land")
		for c in p.node.get_children():
			if not c.has_meta("at"):
				continue
			if c.has_meta("cam") and not game.reduced:
				var cam: Array = c.get_meta("cam")
				var u := smoothstep(0.0, 1.0, (age - float(c.get_meta("at"))) / float(cam[3]))
				c.scale = Vector2.ONE * lerpf(cam[0], cam[1], u)
				c.position = (cam[2] as Vector2) * u
			c.queue_redraw()
	if age > 5.6:
		_once("zip", "dash")
	if _page == 2:
		var k := clampf((age - PAGE_2 - 1.1) / 3.2, 0.0, 1.0)
		if k > 0.0:
			_once("erase", "erase")
		for m in _drain:
			m.set_shader_parameter("drain", minf(1.0, k * 4.0))
			m.set_shader_parameter("front", lerpf(0.78, -0.05, k))
		if age > PAGE_2 + 5.4:
			_once("grit", "jump")
	_over.queue_redraw()
	if age >= END:
		done()

func done() -> void:
	set_process(false)
	finished.emit()

func _unhandled_input(event: InputEvent) -> void:
	if age > 0.4 and (event.is_action_pressed("jump") or event.is_action_pressed("pause") or event.is_action_pressed("ui_accept")):
		get_viewport().set_input_as_handled()
		done()

func _gui_input(event: InputEvent) -> void:
	if age > 0.4 and event is InputEventMouseButton and event.pressed:
		done()

func _draw() -> void:
	draw_rect(Rect2(0, 0, 1280, 720), PAPER)
	for i in 36:
		draw_line(Vector2(0, i * 20.0 + 6), Vector2(1280, i * 20.0 + 6), Color(0.45, 0.3, 0.15, 0.05), 2.0)

func _caption(text: String, at: Vector2, start: float, stop: float) -> void:
	if age < start or age > stop:
		return
	var shown := text.left(int((age - start) * 34.0))
	var width := HAND.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 32).x
	var r := Rect2(at, Vector2(width + 40, 56))
	_over.draw_rect(Rect2(r.position + Vector2(6, 7), r.size), Color(0, 0, 0, 0.35))
	_over.draw_rect(r, Color("fff4d2"))
	_over.draw_rect(r, INK, false, 4.0)
	_over.draw_string(HAND, at + Vector2(20, 39), shown, HORIZONTAL_ALIGNMENT_LEFT, -1, 32, INK)

func _bubble(text: String, centre: Vector2, tail: Vector2, start: float, stop: float) -> void:
	if age < start or age > stop:
		return
	var t := clampf((age - start) / 0.25, 0.0, 1.0)
	var k := 1.0 + 2.6 * pow(t - 1.0, 3) + 1.6 * pow(t - 1.0, 2)
	var width := HAND.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
	var rad := Vector2(width / 2.0 + 46, 46) * k
	var pts := PackedVector2Array()
	for i in 40:
		var a := i * TAU / 40.0
		pts.append(centre + Vector2(cos(a), sin(a)) * rad * (1.0 + sin(a * 7.0) * 0.025))
	var spike := PackedVector2Array([centre + Vector2(-20, rad.y * 0.7), tail, centre + Vector2(24, rad.y * 0.6)])
	_over.draw_colored_polygon(spike, Color.WHITE)
	_over.draw_polyline(spike, INK, 5.0, true)
	_over.draw_colored_polygon(pts, Color.WHITE)
	pts.append(pts[0])
	_over.draw_polyline(pts, INK, 5.0, true)
	if t >= 1.0:
		_over.draw_string(HAND, centre + Vector2(-width / 2.0, 10), text.left(int((age - start - 0.25) * 30.0)), HORIZONTAL_ALIGNMENT_LEFT, -1, 30, INK)

func _word(text: String, at: Vector2, size_px: int, start: float, col: Color) -> void:
	if age < start or age > start + 1.4:
		return
	var s := 0.4 + 0.6 * minf(1.0, (age - start) / 0.12)
	_over.draw_set_transform(at, -0.12, Vector2.ONE * s)
	_over.draw_string_outline(BIG, Vector2.ZERO, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, 16, INK)
	_over.draw_string(BIG, Vector2.ZERO, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, col)
	_over.draw_set_transform(Vector2.ZERO)

func _draw_over() -> void:
	_caption("Once, every page was full of colour.", Vector2(92, 62), 1.0, PAGE_2)
	_bubble("Morning! Letters to deliver!", Vector2(352, 446), Vector2(262, 505), 4.0, PAGE_2)
	_word("ZIP!", Vector2(1040, 520), 62, 6.6, Color("f2c23a"))
	_caption("Then something began to rub it all out.", Vector2(92, 62), PAGE_2 + 1.0, END)
	_word("SKRRUB!", Vector2(420, 330), 84, PAGE_2 + 2.0, Color("ef8fa8"))
	_bubble("Not on my round.", Vector2(1040, 160), Vector2(1045, 262), PAGE_2 + 5.6, END)
	var skip := "Press Jump or click to skip"
	var w := HAND.get_string_size(skip, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x
	_over.draw_string_outline(HAND, Vector2(1260 - w, 712), skip, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, 8, INK)
	_over.draw_string(HAND, Vector2(1260 - w, 712), skip, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color("fff1d6"))
