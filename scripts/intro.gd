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

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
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

func _img(on: Control, path: String, pos: Vector2, scale := 1.0, mat: Material = null) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load(path)
	t.position = pos
	t.scale = Vector2.ONE * scale
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.material = mat
	on.add_child(t)
	return t

func _pan(t: TextureRect, to: Vector2, secs: float) -> void:
	t.create_tween().tween_property(t, "position", to, secs).set_trans(Tween.TRANS_SINE)

func _meadow(p: Control, shift: float, scale: float, drained: bool) -> void:
	var m := _sh(drained)
	var sky := _img(p, "res://art/w0/sky.webp", Vector2(-shift * 0.3, -60 * scale), scale, m)
	var far := _img(p, "res://art/w0/far.webp", Vector2(-shift, p.size.y - 690 * scale), scale, m)
	var mid := _img(p, "res://art/w0/mid.webp", Vector2(-shift * 1.4, p.size.y - 670 * scale), scale, m)
	_pan(sky, sky.position + Vector2(-20, 0), 9.0)
	_pan(far, far.position + Vector2(-50, 0), 9.0)
	_pan(mid, mid.position + Vector2(-110, 0), 9.0)

func _build_page_one() -> void:
	var a := _panel(Rect2(60, 36, 1160, 350), Vector2(0, -460), 0.2, -0.008)
	_meadow(a, 300, 1.0, false)
	_img(a, "res://art/w0/sun3.png", Vector2(860, 20), 0.75)
	_img(a, "res://art/w0/mark_mill.png", Vector2(150, 70), 0.95)
	_img(a, "res://art/w0/blades.png", Vector2(98, 14), 0.8)
	_img(a, "res://art/w0/mark_house.png", Vector2(420, 90), 0.92)
	_img(a, "res://art/w0/mark_village.png", Vector2(780, 150), 0.8)
	var b := _panel(Rect2(60, 408, 470, 280), Vector2(-560, 0), 2.6, 0.012)
	_meadow(b, 900, 0.8, false)
	var face := _img(b, "res://art/intro/face_calm.webp", Vector2(-20, -100), 0.45)
	face.name = "face"
	var c := _panel(Rect2(556, 408, 664, 280), Vector2(760, 0), 5.2, -0.012)
	_meadow(c, 1400, 0.8, false)
	_img(c, "res://art/w0/s0.webp", Vector2(-16, 216), 1.0)
	var run := _img(c, "res://art/intro/run2.png", Vector2(-260, 30), 0.72)
	run.name = "run"

func _build_page_two() -> void:
	for p in panels:
		p.node.queue_free()
	panels.clear()
	var a := _panel(Rect2(60, 36, 780, 648), Vector2(0, 760), PAGE_2 + 0.1, -0.01)
	_meadow(a, 500, 1.4, true)
	_img(a, "res://art/w0/sun2.png", Vector2(450, 40), 0.9, _sh(true))
	_img(a, "res://art/w0/mark_oak.png", Vector2(180, 190), 1.0, _sh(true))
	_img(a, "res://art/w0/s0.webp", Vector2(-16, 570), 1.0, _sh(true))
	var rubber := _img(a, "res://art/w4/boss_attack.png", Vector2(820, 90), 1.5)
	rubber.name = "eraser"
	var b := _panel(Rect2(866, 36, 354, 648), Vector2(520, 0), PAGE_2 + 3.6, 0.014)
	_meadow(b, 1800, 1.1, false)
	var face := _img(b, "res://art/intro/face_shock.webp", Vector2(-105, 190), 0.47)
	face.name = "face2"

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
	var face := find_child("face", true, false) as TextureRect
	if face:
		var want := "calm"
		if age > 4.2:
			want = "happy"
		elif age > 3.4 and age < 3.6:
			want = "blink"
		face.texture = load("res://art/intro/face_%s.webp" % want)
		face.position.y = -100 + absf(sin(age * 6.0)) * (-10.0 if want == "happy" else 0.0)
	var run := find_child("run", true, false) as TextureRect
	if run:
		var k := clampf((age - 5.6) / 2.6, 0.0, 1.0)
		run.texture = load("res://art/intro/run%d.png" % (int(age * 14.0) % 12))
		run.position = Vector2(lerpf(-280, 520, k), 30)
	var eraser := find_child("eraser", true, false) as TextureRect
	if eraser:
		var k := clampf((age - PAGE_2 - 1.2) / 3.2, 0.0, 1.0)
		if k > 0.0:
			_once("erase", "erase")
		var shudder := 0.0 if game.reduced else 1.0
		eraser.position = Vector2(lerpf(800, 190, k) + sin(age * 17.0) * 16.0 * shudder, 90 + sin(age * 9.0) * 34.0 * shudder)
		for m in _drain:
			m.set_shader_parameter("drain", minf(1.0, k * 4.0))
			m.set_shader_parameter("front", lerpf(0.78, -0.05, k))
	var face2 := find_child("face2", true, false) as TextureRect
	if face2 and age > PAGE_2 + 5.4:
		face2.texture = load("res://art/intro/face_grit.webp")
		_once("grit", "dash")
		face2.position = Vector2(-135, 160)
		face2.scale = Vector2.ONE * 0.52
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
	var rad := Vector2(width / 2.0 + 34, 46) * k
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
	_bubble("Morning! Letters to deliver!", Vector2(300, 450), Vector2(270, 510), 4.0, PAGE_2)
	_word("ZIP!", Vector2(1040, 520), 62, 6.3, Color("f2c23a"))
	_caption("Then something began to rub it all out.", Vector2(92, 62), PAGE_2 + 1.0, END)
	_word("SKRRUB!", Vector2(420, 330), 84, PAGE_2 + 2.0, Color("ef8fa8"))
	_bubble("Not on my round.", Vector2(1040, 190), Vector2(1045, 300), PAGE_2 + 5.6, END)
	var skip := "Press Jump or click to skip"
	var w := HAND.get_string_size(skip, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x
	_over.draw_string_outline(HAND, Vector2(1260 - w, 712), skip, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, 8, INK)
	_over.draw_string(HAND, Vector2(1260 - w, 712), skip, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color("fff1d6"))
