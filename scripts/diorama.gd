class_name Diorama
extends Control
## A living window into one chapter, built from that chapter's own art. Click things in it.

const W := 500.0
const H := 440.0
const FLOOR := 392.0

var game
var w := 0
var still := false
var age := 0.0
var _jump := -1.0
var _boss := 0.0
var _dart := 0.0
var _drop := 0.0
var _cache := {}
var _bits: Array[Dictionary] = []
var _look := 0.0

func _ready() -> void:
	size = Vector2(W, H)
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	show_world(w)

func show_world(n: int) -> void:
	w = n
	_cache.clear()
	_bits.clear()
	_jump = -1.0
	_boss = 0.0
	_dart = 0.0
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST if w == 1 else CanvasItem.TEXTURE_FILTER_LINEAR
	for i in (0 if still else 22):
		_bits.append({"p": Vector2(randf() * W, randf() * H), "s": randf_range(0.5, 1.0), "ph": randf() * TAU, "c": randi() % 4})

func tex(path: String) -> Texture2D:
	if not _cache.has(path):
		var file := "res://art/%s.png" % path
		if not ResourceLoader.exists(file):
			file = "res://art/%s.webp" % path
		_cache[path] = load(file)
	return _cache[path]

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		poke(event.position)

## The courier hops, the boss snaps, the flyer bolts.
func poke(at: Vector2) -> void:
	if at.x > W * 0.6 and at.y > 150.0:
		_boss = 0.9
		game.sound("boss_hit")
	elif at.y < 150.0:
		_dart = 1.2
		game.sound("turn")
	elif _jump < 0.0:
		_jump = 0.0
		game.sound("jump")

func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	if not still:
		age += delta
	if _jump >= 0.0:
		_jump += delta / 0.7
		if _jump >= 1.0:
			_jump = -1.0
	_boss = maxf(0.0, _boss - delta)
	_dart = maxf(0.0, _dart - delta)
	_look = lerpf(_look, 0.0 if still else clampf((get_local_mouse_position().x - W / 2) / W, -0.6, 0.6), minf(1.0, delta * 4.0))
	queue_redraw()

## A wide background layer, sliding past and leaning with the pointer.
func _layer(t: Texture2D, speed: float, lean: float, y: float, h: float) -> void:
	var width := t.get_width() * h / t.get_height()
	var x := -fposmod(age * speed + _look * lean + 200.0, width)
	while x < W:
		draw_texture_rect(t, Rect2(x, y, width + 1.0, h), false)
		x += width

## Feet at `at`. `box` is the frame's size on screen.
func _stand(t: Texture2D, src: Rect2, at: Vector2, scale_: float, foot: Vector2, flip := false) -> void:
	var sz := src.size * scale_
	var r := Rect2(at - foot * scale_, sz)
	if flip:
		r = Rect2(Vector2(at.x - (src.size.x - foot.x) * scale_, r.position.y), Vector2(-sz.x, sz.y))
	draw_texture_rect_region(t, r, src)

func _sprite(path: String, at: Vector2, height: float, flip := false) -> void:
	var t := tex(path)
	var used := t.get_image().get_used_rect() if not _cache.has(path + "#") else _cache[path + "#"] as Rect2i
	_cache[path + "#"] = used
	var k := height / used.size.y
	_stand(t, Rect2(used), at, k, Vector2(used.size.x / 2.0, used.size.y), flip)

func _hero() -> void:
	var at := Vector2(150.0 + _look * 16.0, FLOOR)
	var lift := 0.0
	if _jump >= 0.0:
		lift = sin(_jump * PI) * 110.0
	var shadow := 34.0 * (1.0 - lift / 220.0)
	draw_set_transform(Vector2(at.x, FLOOR + 3), 0.0, Vector2(1.0, 0.24))
	draw_circle(Vector2.ZERO, shadow, Color(0.05, 0.02, 0.08, 0.35))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	at.y -= lift
	var frame := int(age * 14.0) % 12
	if w == 0:
		var name := "run"
		if _jump >= 0.0:
			name = "ascent" if _jump < 0.4 else ("apex" if _jump < 0.6 else "fall")
			frame = 0
		var t := tex("courier/" + name)
		_stand(t, Rect2(frame % 8 * 324, frame / 8 * 247, 324, 247), at, 0.66, Vector2(162, 228))
	else:
		var name := "hero_run%d" % frame
		if _jump >= 0.0:
			name = "hero_jump1" if _jump < 0.4 else ("hero_apex0" if _jump < 0.6 else "hero_fall1")
		var t := tex("w%d/%s" % [w, name])
		var big := w > 1
		_stand(t, Rect2(Vector2.ZERO, t.get_size()), at, 0.45 if big else 1.0, Vector2(t.get_width() / 2.0, 333.0 if big else 194.0))

func _draw() -> void:
	var sky := tex("grove/sky" if w == 0 else "w%d/sky" % w)
	draw_texture_rect(sky, Rect2(-190 - _look * 8.0, 0, 880, 495), false)
	if w == 0:
		_layer(tex("grove/far"), 6.0, 14.0, 40.0, 330.0)
		_layer(tex("grove/mid"), 16.0, 30.0, -10.0, 420.0)
	else:
		_layer(tex("w%d/far" % w), 9.0, 14.0, 20.0, 390.0)
		_layer(tex("w%d/mid" % w), 26.0, 30.0, 10.0, 400.0)
	# something overhead
	var bolt := (1.2 - _dart) * 520.0 if _dart > 0.0 else 0.0
	var fly := Vector2(360.0 + sin(age * 0.8) * 70.0 + bolt, 96.0 + sin(age * 2.1) * 18.0 - bolt * 0.25)
	if w == 0:
		var t := tex("cast/bird_fly")
		var n := int(t.get_width() / 140)
		var fw := t.get_width() / float(maxi(n, 1))
		_stand(t, Rect2(int(age * 14.0) % n * fw, 0, fw, t.get_height()), fly, 0.7, Vector2(fw / 2.0, t.get_height() / 2.0), true)
	else:
		_sprite("w%d/flyer_%d" % [w, int(age * 10.0) % 4], fly, [0, 44.0, 70.0, 66.0, 60.0][w], true)
	# the chapter's villain, waiting
	var boss := "boss_idle%d" % (int(age * 2.5) % 2)
	var lunge := 0.0
	if _boss > 0.0:
		boss = "boss_attack" if _boss > 0.35 else "boss_hurt"
		lunge = sin(clampf((0.9 - _boss) * 3.0, 0.0, 1.0) * PI) * 46.0
	_sprite("w%d/%s" % [w, boss], Vector2(392.0 - lunge + _look * 24.0, FLOOR + 2), 180.0, false)
	_ground()
	_hero()
	_weather()

## Each medium draws its own floor.
func _ground() -> void:
	var roll := -fposmod(age * 90.0, 70.0)
	match w:
		0:  # ink-washed earth with grass tufts
			draw_rect(Rect2(0, FLOOR, W, H - FLOOR), Color("2a1c2e"))
			draw_rect(Rect2(0, FLOOR - 4, W, 10), Color("5f8f4a"))
			for i in 9:
				var x := roll + i * 70.0
				draw_colored_polygon(PackedVector2Array([Vector2(x, FLOOR), Vector2(x + 7, FLOOR - 13), Vector2(x + 12, FLOOR)]), Color("7fae52"))
		1:  # pixel bricks
			draw_rect(Rect2(0, FLOOR - 2, W, H - FLOOR + 2), Color("2c1d46"))
			for row in 3:
				for i in 16:
					draw_rect(Rect2(floorf((roll + i * 40.0 + row % 2 * 20.0) / 4.0) * 4.0, FLOOR + row * 18.0, 36, 14), Color("5a3f7d") if row else Color("8a68a8"))
		2:  # woodblock waves
			draw_rect(Rect2(0, FLOOR - 2, W, H - FLOOR + 2), Color("274a6e"))
			for row in 3:
				for i in 14:
					var c := Vector2(-fposmod(age * (50.0 + row * 20.0), 44.0) + i * 44.0 + row * 11.0, FLOOR + 16.0 + row * 17.0)
					draw_arc(c, 20, PI, TAU, 16, Color("e8e2cc"), 3.0, true)
					draw_arc(c, 12, PI, TAU, 12, Color("e8e2cc"), 2.0, true)
			draw_line(Vector2(0, FLOOR - 2), Vector2(W, FLOOR - 2), Color("17111f"), 4.0)
		3:  # crayon scribble
			var j := floorf(age * 6.0)
			draw_rect(Rect2(0, FLOOR, W, H - FLOOR), Color("8fc36a"))
			for i in 40:
				var x := roll + i * 16.0 - 40.0
				var wob := sin(i * 7.3 + j * 2.0) * 3.0
				draw_line(Vector2(x, H), Vector2(x + 30 + wob, FLOOR + 4), Color("6aa64c"), 4.0)
			var line := PackedVector2Array()
			for i in 26:
				line.append(Vector2(i * 20.0, FLOOR + sin(i * 2.1 + j) * 3.0))
			draw_polyline(line, Color("3f6b34"), 5.0)
		4:  # torn paper strips
			for layer in [[0.0, Color("e9dcc0")], [14.0, Color("b84a34")], [30.0, Color("2f5866")]]:
				var poly := PackedVector2Array([Vector2(0, H)])
				for i in 27:
					var k := i + int(floorf(age * 90.0 / 20.0))
					poly.append(Vector2(i * 20.0 - fposmod(age * 90.0, 20.0), FLOOR + layer[0] + sin(k * 12.9) * 4.0))
				poly.append(Vector2(W, H))
				draw_colored_polygon(poly, layer[1])

func _weather() -> void:
	for b in _bits:
		var p: Vector2 = b.p
		match w:
			0:  # drifting leaves
				p = Vector2(fposmod(p.x - age * 30.0 * b.s, W), fposmod(p.y + age * 34.0 * b.s, FLOOR))
				draw_set_transform(p, sin(age * 2.0 + b.ph), Vector2(1.0, 0.5))
				draw_circle(Vector2.ZERO, 5.0 * b.s, [Color("c9d86a"), Color("e8a03a"), Color("8fb85a"), Color("d0603a")][b.c])
			1:  # square fireflies
				p = Vector2(fposmod(p.x + sin(age + b.ph) * 24.0, W), fposmod(p.y - age * 14.0 * b.s, FLOOR))
				if fmod(age + b.ph, 2.0) < 1.4:
					draw_rect(Rect2((p / 4.0).floor() * 4.0, Vector2(4, 4)), Color("ffd27a"))
			2:  # blossom petals
				p = Vector2(fposmod(p.x - age * 46.0 * b.s, W), fposmod(p.y + age * 26.0 * b.s + sin(age * 2.0 + b.ph) * 9.0, FLOOR))
				draw_set_transform(p, age * 1.5 + b.ph, Vector2(1.0, 0.6))
				draw_circle(Vector2.ZERO, 5.0 * b.s, Color("f2b8b0"))
			3:  # doodled stars
				if b.c < 2:
					var r: float = 7.0 * b.s * (1.0 + 0.2 * sin(age * 4.0 + b.ph))
					p.y *= 0.55
					for i in 3:
						var d := Vector2.from_angle(i * PI / 3.0 + b.ph) * r
						draw_line(p - d, p + d, Color("e8a82c"), 2.5)
			4:  # paper scraps
				p = Vector2(fposmod(p.x + sin(age + b.ph) * 30.0, W), fposmod(p.y + age * 40.0 * b.s, FLOOR))
				draw_set_transform(p, age + b.ph, Vector2(1.0, cos(age * 3.0 + b.ph)))
				draw_rect(Rect2(-5, -4, 11, 8), [Color("e9dcc0"), Color("b84a34"), Color("e8a82c"), Color("7fb0b8")][b.c])
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
