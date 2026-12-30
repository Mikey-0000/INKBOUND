class_name Ink
## Palette and hand-inked drawing helpers shared by every component.

const BLACK := Color("171215")
const PAPER := Color("f1e9d8")
const SHADE := Color("d9cfbb")
const RED := Color("e0432b")

## Deterministic wobble so linework looks drawn but never flickers.
static func _jit(a: float, b: float, amt: float) -> Vector2:
	return Vector2(sin(a * 12.9 + b * 4.1), cos(a * 7.3 + b * 9.7)) * amt

static func line(c: CanvasItem, a: Vector2, b: Vector2, col := BLACK, w := 4.0, wob := 1.8) -> void:
	var pts := PackedVector2Array()
	var n: int = max(2, int(a.distance_to(b) / 34.0))
	for i in n + 1:
		var p := a.lerp(b, float(i) / n)
		pts.append(p + (_jit(p.x * 0.05, p.y * 0.05, wob) if i > 0 and i < n else Vector2.ZERO))
	c.draw_polyline(pts, col, w, true)

static func box(c: CanvasItem, r: Rect2, fill: Color, col := BLACK, w := 4.0) -> void:
	c.draw_rect(r, fill)
	var p := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	for i in 4:
		line(c, p[i], p[(i + 1) % 4], col, w)

static func hatch(c: CanvasItem, r: Rect2, col := BLACK, gap := 14.0, w := 1.5) -> void:
	var d := gap
	while d < r.size.x + r.size.y:
		var a := Vector2(r.position.x + min(d, r.size.x), r.position.y + max(0.0, d - r.size.x))
		var b := Vector2(r.position.x + max(0.0, d - r.size.y), r.position.y + min(d, r.size.y))
		c.draw_line(a, b, col, w, true)
		d += gap

static func ellipse(centre: Vector2, rx: float, ry: float, wob := 0.0) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in 32:
		var t := TAU * i / 32.0
		pts.append(centre + Vector2(cos(t) * rx, sin(t) * ry) + _jit(i, rx, wob))
	return pts

static func blob(c: CanvasItem, pts: PackedVector2Array, fill: Color, col := BLACK, w := 4.0) -> void:
	c.draw_colored_polygon(pts, fill)
	var loop := pts.duplicate()
	loop.append(pts[0])
	c.draw_polyline(loop, col, w, true)
