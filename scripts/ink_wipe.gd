class_name InkWipe
extends Control
## A tide of ink that covers the screen, then hands over. Reusable by any menu.

var span := Vector2(1672, 941)
var t := -1.0
var _then: Callable

func _init(covering := Vector2(1672, 941)) -> void:
	span = covering
	size = covering
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func go(then: Callable) -> void:
	if t >= 0.0:
		return
	t = 0.0
	_then = then

func _process(delta: float) -> void:
	if t < 0.0:
		return
	t += minf(delta, 0.05) / 0.38
	if t >= 1.0:
		t = -1.0
		_then.call()
		return
	queue_redraw()

func _draw() -> void:
	if t < 0.0:
		return
	var x := lerpf(-260.0, span.x + 230.0, t * t * (3.0 - 2.0 * t))
	var step := span.y / 94.0
	for pass_ in [[46.0, Color("ee3b2b")], [0.0, Color("17111f")]]:
		# one slice per step, so the shape can never cross itself
		for i in 95:
			var a := maxf(_edge(x, i * step) + pass_[0], -9.0)
			var b := maxf(_edge(x, (i + 1) * step) + pass_[0], -9.0)
			draw_colored_polygon(PackedVector2Array([Vector2(-10, i * step - 4), Vector2(a, i * step - 4), Vector2(b, i * step + step - 3), Vector2(-10, i * step + step - 3)]), pass_[1])

func _edge(x: float, y: float) -> float:
	return x + 55.0 * sin(y * 0.014) + 26.0 * sin(y * 0.041 + 2.0) + 9.0 * sin(y * 0.13) + 60.0 * (1.0 - y / span.y)
