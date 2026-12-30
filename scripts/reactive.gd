class_name Reactive
extends RefCounted
## Things in a level that answer the courier: birds that startle, bushes that rustle,
## little mushrooms that puff. Purely scenery; the Sim never sees them.

const BIRD_NOTICE := 170.0

var view
var items: Array[Dictionary] = []
var bits: Array[Dictionary] = []   ## leaves and spores knocked loose

func _init(owner) -> void:
	view = owner

## Scatter them along this layout's ledges, clear of anything that matters.
func build(lv: Dictionary) -> void:
	items.clear()
	bits.clear()
	var busy: Array[Vector2] = [Vector2(lv.spawn[0], lv.spawn[1]), Vector2(lv.door[0], lv.door[1])]
	for key in ["checkpoints", "bouncers", "pages", "switches"]:
		for at: Array in lv[key]:
			busy.append(Vector2(at[0], at[1]))
	var r := RandomNumberGenerator.new()
	r.seed = 21
	var n := 0
	for l: Dictionary in lv.ledges:
		if not (l.kind == "earth" or l.kind == "branch"):
			continue
		var p: Array = l.p
		var x0: float = p[0][0]
		var x1: float = p[-1][0]
		var x := x0 + r.randf_range(50.0, 90.0)
		while x < x1 - 40.0:
			var at := Vector2(x, _height(p, x))
			if busy.all(func(b: Vector2): return b.distance_to(at) > 130.0):
				var kind: String = ["bird", "bush", "cap"][n % 3]
				if kind == "cap" and l.kind == "branch":
					kind = "bird"
				items.append({"kind": kind, "at": at, "t": 9.0, "gone": -1.0, "face": 1.0 if r.randf() < 0.5 else -1.0, "phase": r.randf() * 4.0, "near": false})
				n += 1
			x += r.randf_range(190.0, 300.0)

func _height(p: Array, x: float) -> float:
	for i in p.size() - 1:
		if x <= p[i + 1][0]:
			return lerpf(p[i][1], p[i + 1][1], clampf((x - p[i][0]) / (p[i + 1][0] - p[i][0]), 0.0, 1.0))
	return p[-1][1]

func _shed(at: Vector2, count: int, spores := false) -> void:
	for i in count:
		bits.append({"p": at + Vector2(randf_range(-26, 26), randf_range(-12, 6)), "v": Vector2(randf_range(-70, 70), randf_range(-150, -40)),
			"life": randf_range(0.6, 1.2), "a": randf() * TAU, "spore": spores, "c": randi() % 2})

## A landing, a stomp or a dash shakes whatever is close.
func event(kind: String, at: Vector2) -> void:
	if not (kind in ["land", "stomp", "dash", "bounce"]):
		return
	for it in items:
		var d: float = it.at.distance_to(at)
		if it.kind == "bird" and it.gone < 0.0 and d < 260.0:
			it.gone = 0.0
			it.face = 1.0 if it.at.x >= at.x else -1.0
		elif it.kind != "bird" and d < 150.0:
			it.t = 0.0
			_shed(it.at + Vector2(0, -24), 5 if it.kind == "bush" else 6, it.kind == "cap")

func update(delta: float, sim: Sim, calm: bool) -> void:
	if calm:
		bits.clear()
		return
	var me := Vector2(sim.x, sim.y + Sim.HH * sim.g)
	var moving := absf(sim.vx) > 60.0 or absf(sim.vy) > 120.0
	for it in items:
		it.t += delta
		var near: bool = absf(me.x - it.at.x) < (BIRD_NOTICE if it.kind == "bird" else 46.0) and absf(me.y - it.at.y) < (130.0 if it.kind == "bird" else 70.0)
		if it.gone >= 0.0:
			it.gone += delta
			# it settles again once it has been left alone, out of sight
			if it.gone > 8.0 and absf(me.x - it.at.x) > 900.0:
				it.gone = -1.0
		elif near and not it.near:
			if it.kind == "bird":
				it.gone = 0.0
				it.face = 1.0 if it.at.x >= me.x else -1.0
			elif moving:
				it.t = 0.0
				_shed(it.at + Vector2(0, -24), 4 if it.kind == "bush" else 5, it.kind == "cap")
		it.near = near
	for b in bits:
		b.life -= delta
		b.v.y += (90.0 if b.spore else 260.0) * delta
		b.v *= pow(0.25, delta)
		b.p += b.v * delta
		b.a += delta * 5.0
	bits = bits.filter(func(b): return b.life > 0.0)

func draw(o: Vector2, cam: Vector2, clock: float) -> void:
	var seen := Rect2(cam - Vector2(400, 400), Vector2(2080, 1520))
	var grove: GroveView = view.grove
	for it in items:
		if not seen.has_point(it.at):
			continue
		var at: Vector2 = it.at + o
		var shake: float = 0.0 if it.t > 0.7 else sin(it.t * 26.0) * (0.7 - it.t)
		match it.kind:
			"bush":
				var t := grove.tex("cover")
				view.draw_set_transform(at + Vector2(0, 6), shake * 0.22, Vector2(0.44, 0.36 + shake * 0.05))
				view.draw_texture(t, Vector2(-t.get_width() / 2.0, -t.get_height() + 10.0))
				view.draw_set_transform(Vector2.ZERO)
			"cap":
				var t := grove.tex("bouncer")
				view.draw_set_transform(at + Vector2(0, 4), 0.0, Vector2(0.44 * (1.0 + shake * 0.7), 0.44 * (1.0 - shake * 0.7)))
				view.draw_texture(t, Vector2(-t.get_width() / 2.0, -t.get_height()))
				view.draw_set_transform(Vector2.ZERO)
			"bird":
				var gone: float = it.gone
				if gone < 0.0:
					Flipbook.draw_cast(view, "bird", "perch", clock + it.phase, at, 0.8, it.face)
				elif gone < 0.36:
					Flipbook.draw_cast(view, "bird", "startle", gone, at, 0.8, it.face)
				elif gone < 3.0:
					var u: float = gone - 0.36
					var away := Vector2(it.face * (140.0 * u + 90.0 * u * u), -200.0 * u - 40.0 * u * u)
					Flipbook.draw_cast(view, "bird", "fly", u, at + away, 0.8, it.face)
	for b in bits:
		var fade: float = minf(1.0, b.life * 2.5)
		if b.spore:
			view.draw_circle(b.p + o, 3.0, Color(1.0, 0.93, 0.72, fade * 0.9))
		else:
			view.draw_set_transform(b.p + o, b.a, Vector2(1.0, 0.45))
			view.draw_circle(Vector2.ZERO, 7.0, Color(Color("d99a3a") if b.c else Color("8fae46"), fade))
			view.draw_set_transform(Vector2.ZERO)
