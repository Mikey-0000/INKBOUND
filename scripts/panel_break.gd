class_name PanelBreak
extends CanvasLayer
## A comic page with the live game inside one panel. The courier bursts out of it
## and the page flies apart, leaving you playing.

signal finished

const INK := Color("140d14")
const PAPER := Color("f6ecd2")
const HAND := preload("res://fonts/PatrickHand-Regular.ttf")
const BIG := preload("res://fonts/w0.woff2")
const HOLE := Rect2(250, 130, 780, 450)
const BREAK := 1.7
const LAND := 2.55

var game
var age := 0.0
var _draw_on: Control
var _shards: Array = []
var _burst := false

func _ready() -> void:
	layer = 4
	_draw_on = Control.new()
	_draw_on.set_anchors_preset(Control.PRESET_FULL_RECT)
	_draw_on.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_draw_on.draw.connect(_paint)
	add_child(_draw_on)

func _process(delta: float) -> void:
	age += delta
	if age >= BREAK and not _burst:
		_burst = true
		game.sound("slam")
		game.sound("turn")
		for i in 26:
			var a := randf_range(-1.1, 1.1)
			_shards.append({"at": Vector2(1030, randf_range(180, 530)), "vel": Vector2.from_angle(a) * randf_range(250, 800), "spin": randf_range(-9, 9), "size": randf_range(14, 48)})
	for s in _shards:
		s.at += s.vel * delta
		s.vel.y += 900.0 * delta
	_draw_on.queue_redraw()
	if age >= LAND:
		set_process(false)
		finished.emit()
		queue_free()

func _feet() -> Vector2:
	var view: LevelView = game.view
	return view.position + Vector2(game.sim.x - view.cam, game.sim.y + Sim.HH) * view.scale.x

func _paint() -> void:
	var u := clampf((age - BREAK) / (LAND - BREAK), 0.0, 1.0)
	var grow := u * u
	var hole := Rect2(HOLE.position.lerp(Vector2(-60, -60), grow), HOLE.size.lerp(Vector2(1400, 840), grow))
	var run_frame := int(age * 16.0) % 16
	# before the break he is inside the panel, so the page is painted over him
	if age < BREAK - 0.25:
		var k := clampf(age / (BREAK - 0.25), 0.0, 1.0)
		Flipbook.draw_courier(_draw_on, "run", run_frame % 16, Vector2(lerpf(230, 760, k), lerpf(520, 560, k)), lerpf(0.55, 1.15, k * k), 1.0, 1.0, Color.WHITE, "cine")
	elif age < BREAK:
		Flipbook.draw_courier(_draw_on, "bounce", 0 if age < BREAK - 0.12 else 1, Vector2(790, 565), 1.2, 1.0, 1.0, Color.WHITE, "cine")
	_page(hole)
	if age >= BREAK:
		var from := Vector2(800, 560)
		var to := _feet()
		var e := u * u * (3.0 - 2.0 * u)
		var at := from.lerp(to, e) + Vector2(sin(u * PI) * 330.0, -sin(u * PI) * 190.0)
		var size := lerpf(1.3, 0.43 * game.view.scale.x, e)
		var f := 2 + int(u * 6.9)
		Flipbook.draw_courier(_draw_on, "bounce" if u < 0.7 else "fall", f if u < 0.7 else run_frame % 6, at, size, 1.0, 1.0, Color.WHITE, "cine")
		for s in _shards:
			var z: float = s.size
			var tri := PackedVector2Array()
			for k in 3:
				tri.append(s.at + Vector2.from_angle(age * s.spin + k * TAU / 3.0) * z * (1.0 if k else 1.6))
			_draw_on.draw_colored_polygon(tri, PAPER)
			tri.append(tri[0])
			_draw_on.draw_polyline(tri, INK, 4.0, true)
		if age < BREAK + 0.6:
			_draw_on.draw_set_transform(Vector2(980, 200), -0.16, Vector2.ONE * (0.7 + minf(0.3, (age - BREAK) * 3.0)))
			_draw_on.draw_string_outline(BIG, Vector2.ZERO, "KRAKK!", HORIZONTAL_ALIGNMENT_LEFT, -1, 92, 18, INK)
			_draw_on.draw_string(BIG, Vector2.ZERO, "KRAKK!", HORIZONTAL_ALIGNMENT_LEFT, -1, 92, Color("f2c23a"))
			_draw_on.draw_set_transform(Vector2.ZERO)

func _page(hole: Rect2) -> void:
	var c := _draw_on
	c.draw_rect(Rect2(0, 0, 1280, maxf(0.0, hole.position.y)), PAPER)
	c.draw_rect(Rect2(0, hole.end.y, 1280, maxf(0.0, 720.0 - hole.end.y)), PAPER)
	c.draw_rect(Rect2(0, hole.position.y, maxf(0.0, hole.position.x), hole.size.y), PAPER)
	c.draw_rect(Rect2(hole.end.x, hole.position.y, maxf(0.0, 1280.0 - hole.end.x), hole.size.y), PAPER)
	# inked border, hand ruled, cracking open on the right
	var pts := PackedVector2Array()
	var corners := [hole.position, Vector2(hole.end.x, hole.position.y), hole.end, Vector2(hole.position.x, hole.end.y), hole.position]
	for side in 4:
		var a: Vector2 = corners[side]
		var b: Vector2 = corners[side + 1]
		for i in 12:
			var jag := Vector2.ZERO
			if side == 1 and age >= BREAK - 0.12 and i > 2 and i < 10:
				jag = Vector2((34.0 if i % 2 else -8.0), 0)
			pts.append(a.lerp(b, i / 12.0) + jag + Vector2(sin(i * 7.3 + side), cos(i * 5.1 + side)) * 1.8)
	pts.append(pts[0])
	c.draw_polyline(pts, INK, 13.0, true)
	if age < BREAK:
		c.draw_rect(Rect2(266, 146, 370, 50), Color("fff4d2"))
		c.draw_rect(Rect2(266, 146, 370, 50), INK, false, 4.0)
		c.draw_string(HAND, Vector2(284, 182), "One last letter, for the old oak.", HORIZONTAL_ALIGNMENT_LEFT, -1, 28, INK)
