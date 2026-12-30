class_name Logo
extends Control
## The INKBOUND wordmark: letters drop onto the page like ink, then breathe.

const FONT := preload("res://fonts/w0.woff2")
const WORD := "INKBOUND"
const INK := Color("140d14")
var age := 0.0
var still := false

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func _process(delta: float) -> void:
	age += delta
	queue_redraw()

func _draw() -> void:
	var size_px := 150
	var total := FONT.get_string_size(WORD, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x
	var x := 640.0 - total / 2.0
	for i in WORD.length():
		var ch := WORD[i]
		var w := FONT.get_string_size(ch, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x
		var t := clampf((age - 0.25 - i * 0.09) / 0.35, 0.0, 1.0)
		if still:
			t = 1.0
		if t > 0.0:
			var fall := (1.0 - t * t) * -330.0
			var squash := sin(clampf((age - 0.6 - i * 0.09) / 0.3, 0.0, 1.0) * PI) * 0.22
			var bob := 0.0 if still else sin(age * 2.2 + i * 0.7) * 5.0
			var at := Vector2(x + w / 2.0, 205.0 + fall + bob + absf(i - 3.5) * 5.0)
			# ink splat where the letter struck
			var s := clampf((age - 0.6 - i * 0.09) / 0.2, 0.0, 1.0)
			if s > 0.0 and not still:
				for k in 7:
					var a := k * TAU / 7.0 + i
					draw_circle(Vector2(at.x, 205) + Vector2.from_angle(a) * Vector2(70, 58) * s, 7.0 * (1.0 - s) + 0.5, INK)
			draw_set_transform(at, (i - 3.5) * 0.028, Vector2(1.0 + squash, 1.0 - squash))
			var o := Vector2(-w / 2.0, 0)
			draw_string_outline(FONT, o + Vector2(10, 13), ch, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, 30, INK)
			draw_string(FONT, o + Vector2(10, 13), ch, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, Color("d8402c"))
			draw_string_outline(FONT, o, ch, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, 26, INK)
			draw_string(FONT, o, ch, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, Color("fff1d6"))
			draw_set_transform(Vector2.ZERO)
		x += w
