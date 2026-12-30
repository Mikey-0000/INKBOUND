class_name Reactive
extends RefCounted
## Things in a level that answer the courier. Each chapter has its own, built from that
## chapter's art: birds, bushes, bats, lanterns, doodles, cogs. Purely scenery; the Sim
## never sees them.

const FLYERS := ["bird", "bat", "doodle"]
const SECRET := Rect2(1180, 560, 280, 180)

var view
var items: Array[Dictionary] = []
var bits: Array[Dictionary] = []   ## leaves, spores and scraps knocked loose
var _door := Vector2.ZERO
var _open := 0.0
var _secret := false
var _lit_rides := 0              ## movers whose lamp has been lit
var _lv: Dictionary = {}

func _init(owner) -> void:
	view = owner

## Scatter them over this layout's footholds, clear of anything that matters.
func build(lv: Dictionary) -> void:
	_lv = lv
	items.clear()
	bits.clear()
	_open = 0.0
	_secret = false
	_lit_rides = 0
	_door = Vector2(lv.door[0], lv.door[1])
	var busy: Array[Vector2] = [Vector2(lv.spawn[0], lv.spawn[1]), _door]
	for key in ["checkpoints", "bouncers", "pages", "switches"]:
		for at: Array in lv.get(key, []):
			busy.append(Vector2(at[0], at[1]))
	var r := RandomNumberGenerator.new()
	r.seed = 21
	var w: int = lv.world
	var n := 0
	for span in _footholds(lv):
		var p: Array = span[0]
		var x0: float = p[0][0]
		var x1: float = p[-1][0]
		var x := x0 + r.randf_range(50.0, 90.0)
		while x < x1 - 40.0:
			var at := Vector2(x, _height(p, x))
			var clear := busy.all(func(b: Vector2): return b.distance_to(at) > 130.0)
			if w == 4 and lv.has("boss") and x > lv.boss.arena:
				clear = false
			if clear:
				var kind: String = ["bird", "bush", "cap"][n % 3]
				if w > 0:
					kind = ["", "bat", "lantern", "doodle", "cog"][w]
				elif kind == "cap" and span[1] == "branch":
					kind = "bird"
				items.append({"kind": kind, "at": at, "t": 9.0, "gone": -1.0, "face": 1.0 if r.randf() < 0.5 else -1.0, "phase": r.randf() * 4.0, "near": false, "on": false, "spin": r.randf() * TAU})
				n += 1
			x += r.randf_range(190.0, 300.0) if w == 0 else r.randf_range(260.0, 420.0)

## Stretches of floor: painted ledges in the Inkwood, the tops of solid blocks elsewhere.
func _footholds(lv: Dictionary) -> Array:
	var out := []
	if lv.has("ledges"):
		for l: Dictionary in lv.ledges:
			if l.kind == "earth" or l.kind == "branch":
				out.append([l.p, l.kind])
		return out
	for s: Array in lv.solids:
		if s[1] > 150.0 and s[2] > 110.0:
			out.append([[[s[0], s[1]], [s[0] + s[2], s[1]]], "block"])
	return out

func _height(p: Array, x: float) -> float:
	for i in p.size() - 1:
		if x <= p[i + 1][0]:
			return lerpf(p[i][1], p[i + 1][1], clampf((x - p[i][0]) / (p[i + 1][0] - p[i][0]), 0.0, 1.0))
	return p[-1][1]

func _shed(at: Vector2, count: int, kind := "leaf") -> void:
	for i in count:
		bits.append({"p": at + Vector2(randf_range(-26, 26), randf_range(-12, 6)), "v": Vector2(randf_range(-70, 70), randf_range(-150, -40)),
			"life": randf_range(0.6, 1.2), "a": randf() * TAU, "kind": kind, "c": randi() % 2})

func _crumb(kind: String) -> String:
	return {"cap": "spore", "cog": "spark", "lantern": "spark"}.get(kind, "leaf")

## A landing, a stomp or a dash shakes whatever is close.
func event(kind: String, at: Vector2) -> void:
	if not (kind in ["land", "stomp", "dash", "bounce"]):
		return
	for it in items:
		var d: float = it.at.distance_to(at)
		if it.kind in FLYERS and it.gone < 0.0 and d < 260.0:
			it.gone = 0.0
			it.face = 1.0 if it.at.x >= at.x else -1.0
		elif not it.kind in FLYERS and d < 150.0:
			it.t = 0.0
			if it.kind == "bush" or it.kind == "cap":
				_shed(it.at + Vector2(0, -24), 5, _crumb(it.kind))

func update(delta: float, sim: Sim, calm: bool) -> void:
	var me := Vector2(sim.x, sim.y + Sim.HH * sim.g)
	var near_door: bool = absf(me.x - _door.x) < 280.0 and absf(me.y - _door.y) < 220.0 and sim.bhp <= 0
	_open = move_toward(_open, 1.0 if near_door else 0.0, delta * (9.0 if calm else 1.8))
	if sim.ride >= 0:
		_lit_rides |= 1 << sim.ride
	if not _secret and _lv.get("grove", 0) == 1 and SECRET.has_point(Vector2(sim.x, sim.y)):
		_secret = true
		view.fx.say("SECRET!", Vector2(sim.x, sim.y - 80), 44, Color("ffd23a"))
		view.game.sound("page")
		if not calm:
			_shed(Vector2(sim.x, sim.y - 40), 16)
	var moving := absf(sim.vx) > 60.0 or absf(sim.vy) > 120.0
	for it in items:
		it.t += delta
		var flies: bool = it.kind in FLYERS
		var near: bool = absf(me.x - it.at.x) < (170.0 if flies else 60.0) and absf(me.y - it.at.y) < (130.0 if flies else 90.0)
		if it.kind == "cog":
			it.spin += delta * (7.0 * maxf(0.0, 1.0 - it.t / 2.5) if not calm else 0.0)
		if it.gone >= 0.0:
			it.gone += delta
			# it settles again once it has been left alone, out of sight
			if it.gone > 8.0 and absf(me.x - it.at.x) > 900.0:
				it.gone = -1.0
		elif near and not it.near:
			if flies and not calm:
				it.gone = 0.0
				it.face = 1.0 if it.at.x >= me.x else -1.0
			elif it.kind == "lantern":
				if not it.on:
					it.on = true
					view.game.sound("drop")
				it.t = 0.0
			elif moving or it.kind == "cog":
				it.t = 0.0
				_shed(it.at + Vector2(0, -24), 4, _crumb(it.kind))
		it.near = near
	for b in bits:
		b.life -= delta
		b.v.y += (90.0 if b.kind == "spore" else 260.0) * delta
		b.v *= pow(0.25, delta)
		b.p += b.v * delta
		b.a += delta * 5.0
	bits = bits.filter(func(b): return b.life > 0.0)
	if calm:
		bits.clear()

func draw(o: Vector2, cam: Vector2, clock: float) -> void:
	var seen := Rect2(cam - Vector2(400, 400), Vector2(2080, 1520))
	var calm: bool = view.game.reduced
	for it in items:
		if not seen.has_point(it.at):
			continue
		var at: Vector2 = it.at + o
		var shake: float = 0.0 if it.t > 0.7 or calm else sin(it.t * 26.0) * (0.7 - it.t)
		match it.kind:
			"bush":
				var t: Texture2D = view.grove.tex("cover")
				view.draw_set_transform(at + Vector2(0, 6), shake * 0.22, Vector2(0.44, 0.36 + shake * 0.05))
				view.draw_texture(t, Vector2(-t.get_width() / 2.0, -t.get_height() + 10.0))
			"cap":
				var t: Texture2D = view.grove.tex("bouncer")
				view.draw_set_transform(at + Vector2(0, 4), 0.0, Vector2(0.44 * (1.0 + shake * 0.7), 0.44 * (1.0 - shake * 0.7)))
				view.draw_texture(t, Vector2(-t.get_width() / 2.0, -t.get_height()))
			"bird":
				_bird(it, at, clock)
			"bat":
				_wings(it, at + Vector2(0, -16), clock, 1.0, 14.0)
			"doodle":
				_wings(it, at + Vector2(0, -20), clock, 0.8, 9.0)
			"lantern":  # a paper lantern on a cane; it lights as you pass and swings
				var t: Texture2D = view.art("critter%d" % (0 if it.on else 1))
				view.draw_set_transform(at, 0.0, Vector2.ONE)
				view.draw_line(Vector2(0, 0), Vector2(0, -102), Color("3a2418"), 7.0)
				view.draw_line(Vector2(0, -100), Vector2(30, -100), Color("3a2418"), 6.0)
				view.draw_set_transform(at + Vector2(30, -100), shake * 0.6 + sin(clock * 1.5 + it.phase) * 0.05, Vector2(0.78, 0.86))
				view.draw_line(Vector2.ZERO, Vector2(0, 16), Color("17111f"), 3.0)
				view.draw_texture(t, Vector2(-t.get_width() / 2.0, 4.0))
			"cog":
				var t: Texture2D = view.art("critter0")
				view.draw_set_transform(at + Vector2(0, -28), it.spin, Vector2.ONE * 0.74)
				view.draw_texture(t, -t.get_size() / 2.0)
		view.draw_set_transform(Vector2.ZERO)
	_draw_door(o)
	_draw_lamps(o)
	for b in bits:
		var fade: float = minf(1.0, b.life * 2.5)
		match b.kind:
			"spore":
				view.draw_circle(b.p + o, 3.0, Color(1.0, 0.93, 0.72, fade * 0.9))
			"spark":
				var d := Vector2.from_angle(b.a) * 7.0
				view.draw_line(b.p + o - d, b.p + o + d, Color(1.0, 0.82, 0.35, fade), 3.0, true)
			_:
				view.draw_set_transform(b.p + o, b.a, Vector2(1.0, 0.45))
				view.draw_circle(Vector2.ZERO, 7.0, Color(Color("d99a3a") if b.c else Color("8fae46"), fade))
				view.draw_set_transform(Vector2.ZERO)

func _bird(it: Dictionary, at: Vector2, clock: float) -> void:
	var gone: float = it.gone
	if gone < 0.0:
		Flipbook.draw_cast(view, "bird", "perch", clock + it.phase, at, 0.8, it.face)
	elif gone < 0.36:
		Flipbook.draw_cast(view, "bird", "startle", gone, at, 0.8, it.face)
	elif gone < 3.0:
		var u: float = gone - 0.36
		var away := Vector2(it.face * (140.0 * u + 90.0 * u * u), -200.0 * u - 40.0 * u * u)
		Flipbook.draw_cast(view, "bird", "fly", u, at + away, 0.8, it.face)

## Two-frame fliers from the chapter's own art: they rest, then flap away.
func _wings(it: Dictionary, at: Vector2, clock: float, size: float, beat: float) -> void:
	var gone: float = it.gone
	if gone > 3.0:
		return
	var frame := 0
	if gone >= 0.0:
		frame = int(gone * beat) % 2
		at += Vector2(it.face * (150.0 * gone + 80.0 * gone * gone), -220.0 * gone - 30.0 * gone * gone + sin(gone * 14.0) * 10.0)
	elif fmod(clock + it.phase, 3.0) > 2.75:
		frame = 1
	var t: Texture2D = view.art("critter%d" % frame)
	view.draw_set_transform(at, 0.0, Vector2(it.face, 1.0) * size)
	view.draw_texture(t, -t.get_size() / 2.0)

## The Inkwood's gate is hung with leaves that part for him.
func _draw_door(o: Vector2) -> void:
	if not _lv.has("grove") or float(_lv.get("boss", {}).get("hp", 0)) > 0 and view.game.sim.bhp > 0:
		return
	var t: Texture2D = view.grove.tex("cover")
	for side in [-1.0, 1.0]:
		var at: Vector2 = _door + o + Vector2(side * (34.0 + _open * 62.0), -150.0)
		view.draw_set_transform(at, side * _open * 0.5, Vector2(0.3 * side, 0.66))
		view.draw_texture(t, -t.get_size() / 2.0, Color(1, 1, 1, 1.0 - _open * 0.35))
	view.draw_set_transform(Vector2.ZERO)

## A lamp hangs under each lift and stays lit once he has ridden it.
func _draw_lamps(o: Vector2) -> void:
	var sim: Sim = view.game.sim
	if not _lv.has("grove"):
		return
	for i in _lv.movers.size():
		var r := sim.mover_rect(i, sim.t)
		var at := Vector2(r.get_center().x, r.end.y + 4.0) + o
		var lit: bool = _lit_rides & (1 << i) != 0
		view.draw_line(at, at + Vector2(0, 14), Color("17111f"), 3.0)
		if lit:
			view.draw_circle(at + Vector2(0, 26), 24.0, Color(1.0, 0.82, 0.4, 0.22))
		view.draw_circle(at + Vector2(0, 26), 12.0, Color("17111f"))
		view.draw_circle(at + Vector2(0, 26), 9.0, Color("ffd978") if lit else Color("4a4a58"))
