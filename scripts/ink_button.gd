class_name InkButton
extends Button
## A notched paper plate that fills with red ink when chosen.

const CREAM := Color("fde9c9")
const RED := Color("ee3b2b")
const DARK := Color("17111f")

var label: Texture2D      ## lettering cut from the concept, or
var words := ""           ## plain lettering
var label_at := Vector2.ZERO
var icon_kind := ""
var link := false
var still := false
var solid := false        ## backed with ink, for use over busy pictures
var _k := 0.0             ## how chosen it looks, 0..1
var _hit := 0.0

func _ready() -> void:
	for s in ["normal", "hover", "pressed", "hover_pressed", "focus", "disabled"]:
		add_theme_stylebox_override(s, StyleBoxEmpty.new())
	mouse_entered.connect(func():
		if focus_mode != Control.FOCUS_NONE:
			grab_focus())
	button_down.connect(func(): _hit = 1.0)
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND

func _process(delta: float) -> void:
	var want := 1.0 if has_focus() else 0.0
	_k = want if still else move_toward(_k, want, delta * 7.0)
	_hit = move_toward(_hit, 0.0, delta * 6.0)
	queue_redraw()

func _plate(grow: float, notch := 14.0) -> PackedVector2Array:
	var r := Rect2(Vector2.ZERO, size).grow(grow)
	var a := r.position
	var b := r.end
	return PackedVector2Array([a + Vector2(notch, 0), Vector2(b.x - notch, a.y), Vector2(b.x - notch, a.y + notch * 0.7), Vector2(b.x, a.y + notch),
		Vector2(b.x, b.y - notch), Vector2(b.x - notch, b.y - notch * 0.7), Vector2(b.x - notch, b.y), Vector2(a.x + notch, b.y),
		Vector2(a.x + notch, b.y - notch * 0.7), Vector2(a.x, b.y - notch), Vector2(a.x, a.y + notch), Vector2(a.x + notch, a.y + notch * 0.7)])

func _draw() -> void:
	var push := Vector2(_k * 12.0, _hit * 4.0)
	draw_set_transform(push, 0.0, Vector2.ONE)
	if link:
		if _k > 0.01:
			draw_line(Vector2(56, size.y - 3), Vector2(56 + 272 * _k, size.y - 3), RED, 6.0, true)
	else:
		if solid:
			draw_colored_polygon(_plate(2.0), Color(DARK, 0.94))
		if _k > 0.04:
			var p := _plate(0.0)
			# the ink floods in from the left
			var clip := PackedVector2Array([Vector2(-4, -4), Vector2(size.x * _k + 30, -4), Vector2(size.x * _k - 6, size.y + 4), Vector2(-4, size.y + 4)])
			for part in Geometry2D.intersect_polygons(p, clip):
				draw_colored_polygon(part, RED)
		var line := _plate(0.0)
		line.append(line[0])
		draw_polyline(line, CREAM, 3.0, true)
		var inner := _plate(-8.0, 10.0)
		inner.append(inner[0])
		draw_polyline(inner, Color(CREAM, 0.45), 1.5, true)
		if _k > 0.01:  # little flicks of excitement off the corner
			var at := Vector2(size.x + 6, -8)
			for d in [Vector2(0.15, -1), Vector2(0.75, -0.7), Vector2(1, -0.05)]:
				var v: Vector2 = d.normalized()
				draw_line(at + v * 10, at + v * (10 + 24 * _k), CREAM, 5.0, true)
	var mid := Vector2(26, size.y / 2) if link else Vector2(72, size.y / 2)
	if icon_kind:
		_icon(mid, 0.55 if link else 1.0)
	draw_set_transform(push, 0.0, Vector2.ONE)
	if icon_kind and not link:
		draw_line(Vector2(122, 24), Vector2(122, size.y - 24), Color(CREAM, 0.7), 2.0)
	if label:
		# the cut lettering starts after the icon column
		var left := 54.0 if link else 150.0
		var at := Vector2(left, label_at.y)
		var trim := Vector2(left - label_at.x, 0)
		var src := Rect2(trim, label.get_size() - trim)
		draw_texture_rect_region(label, Rect2(at, src.size), src, CREAM)
	if words:
		var f := TitleMenu.SERIF
		var px := 32
		while px > 14 and f.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > size.x - 40.0:
			px -= 1
		var w := f.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		draw_string(f, Vector2(size.x / 2 - w / 2, size.y / 2 + px * 0.34), words, HORIZONTAL_ALIGNMENT_LEFT, -1, px, CREAM)

func _icon(at: Vector2, s: float) -> void:
	var tilt := sin(Time.get_ticks_msec() * 0.008) * 0.14 * _k if not still else 0.0
	draw_set_transform(Vector2(_k * 12.0, _hit * 4.0) + at, tilt, Vector2.ONE * s)
	var c := CREAM
	var back := RED if (_k > 0.5 and not link) else DARK
	match icon_kind:
		"envelope":
			draw_rect(Rect2(-28, -19, 56, 38), c)
			draw_polyline(PackedVector2Array([Vector2(-27, -17), Vector2(0, 4), Vector2(27, -17)]), back, 4.0, true)
		"book":
			for side in [-1.0, 1.0]:
				draw_colored_polygon(PackedVector2Array([Vector2(side * 2, -16), Vector2(side * 16, -23), Vector2(side * 30, -19), Vector2(side * 30, 17), Vector2(side * 16, 13), Vector2(side * 2, 21)]), c)
				for i in 3:
					draw_line(Vector2(side * 8, -9 + i * 9), Vector2(side * 24, -12 + i * 9), back, 2.5, true)
		"gear":
			for i in 8:
				var a := i * TAU / 8 + (Time.get_ticks_msec() * 0.002 * _k)
				draw_line(Vector2.from_angle(a) * 14, Vector2.from_angle(a) * 27, c, 11.0, true)
			draw_circle(Vector2.ZERO, 20, c)
			draw_circle(Vector2.ZERO, 8, back)
		"clapper":
			draw_rect(Rect2(-26, -8, 52, 32), c)
			draw_colored_polygon(PackedVector2Array([Vector2(-27, -13), Vector2(23, -28), Vector2(27, -17), Vector2(-23, -2)]), c)
			for i in 3:
				draw_line(Vector2(-12 + i * 15, -17 - i * 4), Vector2(-5 + i * 15, -12 - i * 4), back, 4.0, true)
			draw_line(Vector2(-18, 8), Vector2(18, 8), back, 3.0)
