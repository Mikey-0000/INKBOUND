class_name Room
extends Node2D
## One comic panel: solid geometry plus its backdrop. Built from plain data.

const SIZE := Vector2(1280, 720)
const SKY := Color("8fd0d6")
const HILL := Color("5f9e6e")
const BRICK := Color("d9885a")
const SUN := Color("f7c44c")

var index := 0
var solids: Array = []
var caption := ""
var colour := 0.0
var origin := Vector2(1000, 500)
var motif_done := false

func _ready() -> void:
	for r: Rect2 in solids:
		_solid(r)
	_solid(Rect2(-60, -200, 80, 920) if index == 0 else Rect2(-60, -200, 62, 1000))

func _solid(r: Rect2) -> void:
	var body := StaticBody2D.new()
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = r.size
	shape.shape = rect
	shape.position = r.get_center()
	body.add_child(shape)
	add_child(body)

func _tint(base: Color, hue: Color) -> Color:
	return base.lerp(hue, colour)

func _draw() -> void:
	var page := Rect2(Vector2.ZERO, SIZE)
	draw_rect(page, _tint(Ink.PAPER, SKY))
	# paper grain
	var rng := RandomNumberGenerator.new()
	rng.seed = 7 + index
	for i in 900:
		draw_circle(Vector2(rng.randf() * SIZE.x, rng.randf() * SIZE.y), rng.randf_range(0.5, 1.4), Color(0.2, 0.15, 0.1, 0.16))
	# sun or moon
	Ink.blob(self, Ink.ellipse(Vector2(1010 - index * 250, 190), 68, 68, 1.5), _tint(Ink.PAPER, SUN), Ink.BLACK, 3)
	# rooftops
	var x := -20.0
	while x < SIZE.x:
		var w := rng.randf_range(90, 180)
		var top := rng.randf_range(370, 520)
		var r := Rect2(x, top, w, 720 - top)
		draw_rect(r, _tint(Ink.SHADE, HILL))
		draw_polyline(PackedVector2Array([Vector2(x, 720), Vector2(x, top), Vector2(x + w / 2, top - 45), Vector2(x + w, top), Vector2(x + w, 720)]), Color(Ink.BLACK, 0.45), 2.5, true)
		draw_colored_polygon(PackedVector2Array([Vector2(x, top), Vector2(x + w / 2, top - 45), Vector2(x + w, top)]), _tint(Ink.SHADE, Ink.RED))
		for wx in range(int(x) + 18, int(x + w) - 24, 36):
			draw_rect(Rect2(wx, top + 28, 16, 24), _tint(Ink.PAPER, SUN))
			draw_rect(Rect2(wx, top + 28, 16, 24), Color(Ink.BLACK, 0.45), false, 2)
		x += w + 6
	for r: Rect2 in solids:
		Ink.box(self, r, _tint(Ink.PAPER, BRICK), Ink.BLACK, 5)
		Ink.hatch(self, Rect2(r.position + Vector2(0, 18), r.size - Vector2(0, 18)).grow(-3), Color(Ink.BLACK, 0.55))
		draw_rect(Rect2(r.position, Vector2(r.size.x, 12)), Ink.BLACK)
	# irregular panel border
	var k := [Vector2(16, 20), Vector2(1262, 12), Vector2(1268, 706), Vector2(12, 712)]
	for i in 4:
		Ink.line(self, k[i], k[(i + 1) % 4], Ink.BLACK, 14, 3.0)
	var font := preload("res://fonts/PatrickHand-Regular.ttf")
	var width := font.get_string_size(caption, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
	Ink.box(self, Rect2(44, 44, width + 36, 52), _tint(Color.WHITE, SUN))
	draw_string(font, Vector2(62, 80), caption, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Ink.BLACK)
