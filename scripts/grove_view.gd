class_name GroveView
extends RefCounted
## The Forgotten Inkwood: painted layers, painted ground, and everything on it
## that moves. It only draws; the Sim decides what is solid.

const INK := Color("140d14")

var view
var info: Dictionary
var factors: Array
var page := "1"
var _t := {}
var _cover := 1.0
var _leaves: Array = []

func _init(owner) -> void:
	view = owner
	info = JSON.parse_string(FileAccess.get_file_as_string("res://art/grove/index.json"))
	factors = info.factors
	var r := RandomNumberGenerator.new()
	r.seed = 9
	for i in 46:
		_leaves.append(Vector4(r.randf() * 1400.0, r.randf() * 800.0, r.randf(), r.randf() * TAU))

func tex(name: String) -> Texture2D:
	if not _t.has(name):
		_t[name] = load("res://art/grove/%s.webp" % name)
	return _t[name]

func build(lv: Dictionary) -> void:
	page = str(int(lv.grove))
	_cover = 1.0
	for n in ["sky", "far", "mid", "near", "front"]:
		tex(n)

func update(delta: float, sim: Sim) -> void:
	var inside := Rect2(1180, 560, 280, 180).has_point(Vector2(sim.x, sim.y))
	_cover = move_toward(_cover, 0.16 if inside else 1.0, delta * 2.6)

# ---------------------------------------------------------------- distance

func draw_back(cam: Vector2, calm: bool) -> void:
	var clock: float = 0.0 if calm else view.clock
	view.draw_texture(tex("sky"), Vector2.ZERO)
	var gate := "gate_" if page == "2" else ""
	view.draw_texture(tex(gate + "far"), -(cam * factors[0]).floor())
	_shafts(cam, clock)
	view.draw_texture(tex(gate + "mid"), -(cam * factors[1]).floor())
	if page == "1":
		for f: Array in info.falls:
			_fall(Vector2(f[0], f[1]) - cam * factors[1], f[2] - f[1], f[3], clock)
		view.draw_texture(tex("near"), -(cam * factors[2]).floor())

## Slow slanting light from the gap in the canopy.
func _shafts(cam: Vector2, clock: float) -> void:
	for i in 6:
		var x := fposmod(i * 310.0 - cam.x * 0.22, 1860.0) - 280.0
		var a := 0.05 + 0.035 * sin(clock * 0.6 + i * 2.1)
		var w := 46.0 + (i % 3) * 30.0
		var clear := Color(1.0, 0.85, 0.5, 0.0)
		var warm := Color(1.0, 0.9, 0.55, a)
		view.draw_polygon(PackedVector2Array([Vector2(x, -20), Vector2(x + w, -20), Vector2(x + w - 250, 740), Vector2(x - 250 - w, 740)]),
			PackedColorArray([warm, warm, clear, clear]))

func _fall(top: Vector2, height: float, width: float, clock: float) -> void:
	if top.x < -100.0 or top.x > 1380.0:
		return
	for i in 26:
		var u := fposmod(i * 0.137 + clock * (0.55 + (i % 4) * 0.07), 1.0)
		var x := top.x + (fposmod(i * 0.6180, 1.0) - 0.5) * width * (1.0 + 0.4 * u)
		var y := top.y + u * height
		view.draw_line(Vector2(x, y), Vector2(x, y + 22.0), Color(0.88, 1.0, 0.96, 0.55 * (1.0 - u * 0.5)), 2.5)
	for i in 7:
		var p := top + Vector2((i - 3) * width * 0.24, height + sin(clock * 5.0 + i * 1.7) * 4.0)
		view.draw_circle(p, 6.0 + 4.0 * fposmod(clock * 1.3 + i * 0.3, 1.0), Color(0.9, 1.0, 0.95, 0.35))

# ---------------------------------------------------------------- the play space

func draw_world(o: Vector2, cam: Vector2, calm: bool) -> void:
	var sim: Sim = view.game.sim
	var lv := sim.level
	var clock: float = 0.0 if calm else view.clock
	var key := "t" if page == "1" else "gate_t"
	var size := float(info.tile)
	for at: Array in info.tiles[page]:
		if Rect2(cam - Vector2(60, 60), Vector2(1400, 840)).intersects(Rect2(at[0], at[1], size, size)):
			view.draw_texture(tex("%s_%d_%d" % [key, int(at[0]), int(at[1])]), Vector2(at[0], at[1]) + o)
	for l: Dictionary in lv.ledges:
		match l.kind:
			"restored":
				_bridge(l, o, sim)
			"phantom":
				_phantom(l, o, sim, calm)
			"safety":
				var p: Array = l.p
				view.draw_texture_rect(tex("board"), Rect2(p[0][0] + o.x, p[0][1] + o.y - 9.0, p[-1][0] - p[0][0], 34.0), false)
	for i in lv.movers.size():
		var r := sim.mover_rect(i, sim.t)
		view.draw_line(Vector2(r.get_center().x, r.position.y - 900.0) + o, Vector2(r.get_center().x, r.position.y) + o, Color("2d5a38"), 4.0)
		view.draw_texture(tex("mover"), r.position + o - Vector2(10, 14))
	for t: Array in lv.thorns:
		var x: float = t[0]
		while x < t[0] + t[2] - 1.0:
			var w := minf(128.0, t[0] + t[2] - x)
			view.draw_texture_rect(tex("thorns"), Rect2(Vector2(x, t[1] - 20.0) + o, Vector2(w, 44.0)), false)
			x += w
	for s: Array in lv.switches:
		var lit: bool = sim.switches & (1 << int(s[2])) != 0
		view.draw_texture(tex("lantern_on" if lit else "lantern_off"), Vector2(s[0] - 52.0, s[1] - 82.0) + o)
		if not lit:
			var bob := sin(clock * 4.0) * 5.0
			view.draw_colored_polygon(PackedVector2Array([Vector2(s[0] - 9, s[1] - 82 + bob) + o, Vector2(s[0] + 9, s[1] - 82 + bob) + o, Vector2(s[0], s[1] - 68 + bob) + o]), Color("ffd978"))
	for i in lv.checkpoints.size():
		var c: Array = lv.checkpoints[i]
		view.draw_texture(tex("lantern_on" if i <= view.game.check_index else "lantern_off"), Vector2(c[0] - 40.0, c[1] - 114.0) + o)
	if sim.bhp <= 0:
		view.draw_texture(tex("gate"), Vector2(lv.door[0] - 150.0, lv.door[1] - 298.0) + o)
	if not lv.seal.is_empty() and not view.game.got_seal:
		var p := Vector2(lv.seal[0], lv.seal[1] + sin(clock * 2.4) * 6.0) + o
		view.draw_texture(tex("seal"), p - Vector2(30, 30))

func _bridge(l: Dictionary, o: Vector2, sim: Sim) -> void:
	var p: Array = l.p
	var a := Vector2(p[0][0], p[0][1]) + o
	var b := Vector2(p[-1][0], p[-1][1]) + o
	var n := int((b.x - a.x) / 26.0)
	var lit: bool = sim.ledge_on(l, sim.t)
	var since: float = view.restored
	for i in n:
		var x := a.x + i * (b.x - a.x) / n
		var painted := lit and since > i * 0.028
		var drop := maxf(0.0, 1.0 - (since - i * 0.028) * 5.0) * -26.0 if painted else 0.0
		var r := Rect2(x + 1.0, a.y - 1.0 + drop + sin(i * 2.3) * 1.5, (b.x - a.x) / n - 2.0, 13.0)
		if painted:
			view.draw_rect(r, Color("a4743e") if i % 3 else Color("8c5f36"))
			view.draw_rect(r, INK, false, 2.0)
			view.draw_line(r.position + Vector2(3, 3), Vector2(r.end.x - 3, r.position.y + 3), Color("e2b76c"), 1.5)
		else:     # only the pencil guide is left
			view.draw_dashed_line(r.position, Vector2(r.end.x, r.position.y), Color(0.86, 0.84, 0.78, 0.5), 2.0, 6.0)
			view.draw_line(r.position, r.position + Vector2(0, 12), Color(0.86, 0.84, 0.78, 0.35), 1.5)
	view.draw_line(a + Vector2(0, 15), b + Vector2(0, 15), Color("caa15e") if lit and since > n * 0.028 else Color(0.86, 0.84, 0.78, 0.3), 3.0)

## A bough that is rubbed out and drawn again. It flickers shortly before going.
func _phantom(l: Dictionary, o: Vector2, sim: Sim, calm: bool) -> void:
	var p: Array = l.p
	var rect := Rect2(p[0][0] - 14.0 + o.x, p[0][1] - 12.0 + o.y, p[-1][0] - p[0][0] + 28.0, 70.0)
	var on: bool = sim.ledge_on(l, sim.t)
	var warn: bool = on and l.has("cycle") and not sim.ledge_on(l, sim.t + 0.9)
	view.draw_texture_rect(tex("phantom_faded"), rect, false, Color(1, 1, 1, 0.38 if not on else 1.0))
	if on:
		var a := 1.0
		if warn:
			a = 0.35 if not calm and int(view.clock * 9.0) % 2 == 0 else 0.7
		view.draw_texture_rect(tex("phantom"), rect, false, Color(1, 1, 1, a))

## Water in the gaps, foliage against the lens, drifting leaves and fireflies.
func draw_front(o: Vector2, cam: Vector2, calm: bool) -> void:
	var sim: Sim = view.game.sim
	var lv := sim.level
	var clock: float = 0.0 if calm else view.clock
	for w: Array in lv.water:
		var x0: float = w[0] + o.x
		var x1: float = w[0] + w[2] + o.x
		var y: float = w[1] + o.y
		if x1 < 0.0 or x0 > 1280.0 or y > 760.0:
			continue
		var pts := PackedVector2Array()
		var cols := PackedColorArray()
		var n := int((x1 - x0) / 22.0)
		for i in n + 1:
			var x := lerpf(x0, x1, float(i) / n)
			pts.append(Vector2(x, y + sin(clock * 2.6 + (x - o.x) * 0.035) * 4.0))
			cols.append(Color(0.33, 0.68, 0.66, 0.82))
		var surface := pts.duplicate()
		pts.append(Vector2(x1, y + 420.0))
		pts.append(Vector2(x0, y + 420.0))
		cols.append(Color(0.03, 0.12, 0.18, 0.96))
		cols.append(Color(0.03, 0.12, 0.18, 0.96))
		view.draw_polygon(pts, cols)
		view.draw_polyline(surface, Color(0.86, 1.0, 0.94, 0.85), 3.0, true)
		for i in int((x1 - x0) / 46.0):
			var sx := x0 + fposmod(i * 46.0 + clock * (24.0 + (i % 3) * 14.0), x1 - x0 - 30.0)
			var sy := y + 14.0 + (i % 4) * 15.0
			view.draw_line(Vector2(sx, sy), Vector2(sx + 16.0 + (i % 3) * 8.0, sy), Color(0.8, 1.0, 0.92, 0.3), 2.0)
	for i in _leaves.size():
		var m: Vector4 = _leaves[i]
		var p := Vector2(fposmod(m.x - cam.x * 0.9 + sin(clock * 0.8 + m.w) * 40.0 - clock * 14.0 * m.z, 1320.0) - 20.0,
			fposmod(m.y - cam.y * 0.9 + clock * (16.0 + 34.0 * m.z), 760.0) - 20.0)
		if i < 18:
			view.draw_set_transform(p, clock * (1.0 + m.z * 2.0) + m.w, Vector2(1.0, 0.45))
			view.draw_circle(Vector2.ZERO, 5.0 + m.z * 3.0, Color("d99a3a") if i % 3 else Color("8fae46"))
			view.draw_set_transform(Vector2.ZERO)
		else:
			var f := p + Vector2(sin(clock * 1.7 + m.w) * 18.0, cos(clock * 1.3 + m.w * 2.0) * 14.0)
			var a := 0.55 + 0.45 * sin(clock * 3.0 + m.w * 5.0)
			view.draw_circle(f, 6.0, Color(1.0, 0.9, 0.45, a * 0.18))
			view.draw_circle(f, 1.8, Color(1.0, 0.96, 0.72, a))
	if page == "1":
		var cover := Vector2(1170, 570) + o
		view.draw_texture(tex("cover"), cover, Color(1, 1, 1, _cover))
		var max_y := float(lv.height) - 720.0
		var off := -fposmod(cam.x * 1.18, 1536.0)
		while off < 1280.0:
			view.draw_texture(tex("front"), Vector2(off, 548.0 + (max_y - cam.y) * 0.9))
			off += 1536.0
