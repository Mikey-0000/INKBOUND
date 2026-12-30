class_name TitleCard
extends Control
## Chapter and boss introductions, lettered differently in every world.

const FONTS := [preload("res://fonts/w0.woff2"), preload("res://fonts/w1.woff2"), preload("res://fonts/w2.woff2"), preload("res://fonts/w3.woff2"), preload("res://fonts/w4.woff2")]
const INK := Color("140d14")
const LIFE := 2.6

var game
var title := ""
var sub := ""
var w := 0
var boss := false
var age := 99.0

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false

func show_card(a: String, b: String, world: int, is_boss: bool) -> void:
	title = a
	sub = b
	w = world
	boss = is_boss
	age = 0.0
	visible = true
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR

func hide_card() -> void:
	visible = false
	age = 99.0

func _process(delta: float) -> void:
	if not visible:
		return
	self_modulate.a = 0.0 if get_tree().paused else 1.0
	if get_tree().paused:
		return
	age += delta
	if age > LIFE:
		visible = false
	queue_redraw()

func _width(text: String, size: int) -> float:
	return FONTS[w].get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x

func _text(text: String, y: float, size: int, col: Color, outline := 0, x := 640.0) -> void:
	var at := Vector2(x - _width(text, size) / 2.0, y)
	if outline:
		draw_string_outline(FONTS[w], at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, outline, INK)
	draw_string(FONTS[w], at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)

func _draw() -> void:
	var t := minf(age / 0.35, 1.0)
	var back := 1.0 + 2.2 * pow(t - 1.0, 3) + 1.2 * pow(t - 1.0, 2)  # overshoot
	var fade := clampf((LIFE - age) / 0.3, 0.0, 1.0)
	modulate.a = fade
	if boss:  # letterbox
		var h := 74.0 * t * fade
		draw_rect(Rect2(0, 0, 1280, h), INK)
		draw_rect(Rect2(0, 720 - h, 1280, h), INK)
	var size: int = [72, 38, 80, 82, 60][w]
	var small: int = [28, 16, 30, 36, 26][w]
	var wide := maxf(_width(title, size), _width(sub, small)) + 120.0
	var box := Rect2(640 - wide / 2, 170, wide, 190)
	draw_set_transform(Vector2(640, 265) * (1.0 - back), 0.0, Vector2.ONE * back)
	match w:
		0:  # silent-film intertitle
			draw_rect(box, Color("17100e"))
			var cream := Color("f3dfb4")
			draw_rect(box.grow(-10), cream, false, 3.0)
			draw_rect(box.grow(-18), cream, false, 1.0)
			for c in [box.position, Vector2(box.end.x, box.position.y), box.end, Vector2(box.position.x, box.end.y)]:
				draw_circle(c, 18, Color("17100e"))
				draw_arc(c, 14, 0, TAU, 24, cream, 3.0)
				draw_circle(c, 5, cream)
			_text(title, 265, size, cream)
			_text(sub, 325, small, cream)
		1:  # gothic text box, typed out
			draw_rect(box.grow(6), Color("12081a"))
			draw_rect(box, Color("e8a03a"))
			draw_rect(box.grow(-6), Color("1a1038"))
			draw_rect(box.grow(-12), Color("8a5ab0"), false, 3.0)
			for c in [box.position, Vector2(box.end.x - 18, box.position.y), box.end - Vector2(18, 18), Vector2(box.position.x, box.end.y - 18)]:
				draw_rect(Rect2(c, Vector2(18, 18)), Color("e0324a"))
			var n := int(age * 38.0)
			_text(title.left(n), 258, size, Color("ffd45a"), 12)
			_text(sub.left(maxi(0, n - title.length())), 318, small, Color("f6e2c0"))
		2:  # printed cartouche with a red seal
			draw_rect(box, Color("f1e6cc"))
			draw_rect(box, INK, false, 6.0)
			draw_rect(Rect2(box.position.x + 14, box.position.y + 14, box.size.x - 28, box.size.y - 28), Color("22486e"), false, 2.0)
			draw_rect(Rect2(box.position.x + 40, 286, (box.size.x - 80) * t, 7), Color("c8372d"))
			draw_rect(Rect2(box.end.x - 46, box.position.y - 20, 66, 66), Color("c8372d"))
			var s := Vector2(box.end.x - 13, box.position.y + 13)
			draw_colored_polygon(PackedVector2Array([s + Vector2(-24, 20), s + Vector2(0, -12), s + Vector2(24, 20)]), Color("f1e6cc"))
			draw_circle(s + Vector2(12, -14), 8, Color("f1e6cc"))
			_text(title, 268, size, INK)
			_text(sub, 334, small, Color("22486e"))
		3:  # lined paper with crayon letters
			var rng := RandomNumberGenerator.new()
			rng.seed = int(age * 8.0)
			draw_rect(box, Color("fdfaee"))
			for y in range(int(box.position.y) + 26, int(box.end.y), 26):
				draw_line(Vector2(box.position.x, y), Vector2(box.end.x, y), Color("9ac8ee"), 2.0)
			for k in 2:
				var pts := PackedVector2Array()
				for c in [box.position, Vector2(box.end.x, box.position.y), box.end, Vector2(box.position.x, box.end.y), box.position]:
					pts.append(c + Vector2(rng.randf_range(-6, 6), rng.randf_range(-6, 6)))
				draw_polyline(pts, Color("ee4a3c") if k == 0 else Color("3a8fe0"), 6.0)
			var x := 640.0 - _width(title, size) / 2.0
			var cols := [Color("ee4a3c"), Color("f0901e"), Color("2e9a40"), Color("3a6ac0"), Color("8a56c8")]
			for i in title.length():
				var ch := title[i]
				draw_string(FONTS[w], Vector2(x, 268 + rng.randf_range(-3, 3)), ch, HORIZONTAL_ALIGNMENT_LEFT, -1, size, cols[i % 5])
				x += _width(ch, size)
			_text(sub, 332, small, Color("2a2230"))
		4:  # every letter cut out and pinned on its own scrap
			var x := 640.0 - (_width(title, size) + title.length() * 6.0) / 2.0
			var cols := [Color("d8432f"), Color("3566a0"), Color("e8a83c"), Color("4f8c80"), Color("e87a96")]
			var back_at := Vector2(640, 265) * (1.0 - back)
			for i in title.length():
				var ch := title[i]
				var cw := _width(ch, size) + 6.0
				if ch != " ":
					var drop := maxf(0.0, 1.0 - age * 4.0 + i * 0.07) * -200.0
					var centre := Vector2(x + cw / 2.0, 250 + drop)
					var tilt := sin(i * 2.7) * 0.12
					draw_set_transform(back_at + (centre + Vector2(5, 8)) * back, tilt, Vector2.ONE * back)
					draw_rect(Rect2(-cw / 2 - 1, -44, cw + 2, 84), Color(0, 0, 0, 0.35))
					draw_set_transform(back_at + centre * back, tilt, Vector2.ONE * back)
					draw_rect(Rect2(-cw / 2 - 1, -44, cw + 2, 84), cols[i % 5])
					draw_string(FONTS[w], Vector2(-cw / 2 + 3, 22), ch, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color("fdf6e4"))
					draw_circle(Vector2(0, -36), 5, Color("f4cd62"))
				x += cw
			draw_set_transform(back_at, 0.0, Vector2.ONE * back)
			var sw := _width(sub, small) + 40.0
			draw_rect(Rect2(640 - sw / 2, 316, sw, 44), Color("fdf6e4"))
			_text(sub, 348, small, Color("3a2320"))
	draw_set_transform(Vector2.ZERO)
