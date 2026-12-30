class_name InkwoodScene
extends RefCounted
## The Inkwood's living set: sky, clouds, watching trees, landmarks, plants and
## small animals. Decoration only; nothing here has collision.

var view
var marks: Array = MARKS
var trees: Array = []
var plants: Array = []
var birds: Array = []
var flies: Array = []
var leaves: Array = []
var mood := "calm"      ## how the sun and trees are reacting
var mood_time := 0.0
var clock := 0.0

## [art, level x, base y, size]
const MARKS := [["mark_house", 300.0, 650.0, 0.85], ["mark_mill", 2050.0, 660.0, 1.0], ["mark_village", 3550.0, 650.0, 0.95],
	["mark_arch", 4700.0, 670.0, 1.0], ["mark_oak", 6050.0, 670.0, 0.95]]

func _init(owner) -> void:
	view = owner

func build(lv: Dictionary) -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 11
	trees.clear()
	plants.clear()
	birds.clear()
	flies.clear()
	leaves.clear()
	mood = "calm"
	marks = lv.get("marks", MARKS)
	var x := 620.0
	while x < float(lv.width):
		var clear := true
		for span: Array in lv.get("clear", []):
			if x > span[0] and x < span[1]:
				clear = false
		for m in marks:
			if absf(x - m[1]) < 280.0:
				clear = false
		if clear:
			trees.append({"x": x, "kind": r.randi() % 3, "size": r.randf_range(0.72, 1.0), "shake": 0.0, "blink": r.randf() * 4.0, "flip": 1.0 if r.randf() < 0.5 else -1.0})
		x += r.randf_range(330.0, 520.0)
	for s in lv.solids:
		if s[3] < 100 or s[1] < 300:
			continue
		var px: float = s[0] + 24.0
		while px < s[0] + s[2] - 24.0:
			if _open(lv, px, s[1]):
				plants.append({"x": px, "y": float(s[1]) + 2.0, "kind": [0, 1, 2, 3, 5, 0, 1, 5, 4, 3][r.randi() % 10], "size": r.randf_range(0.5, 0.75), "bend": 0.0, "vel": 0.0})
				if r.randf() < 0.09 and not lv.has("nobirds"):
					birds.append({"at": Vector2(px + 20.0, s[1]), "vel": Vector2.ZERO, "gone": false})
				elif r.randf() < 0.1:
					flies.append({"home": Vector2(px, s[1] - 60.0), "seed": r.randf() * 10.0})
			px += r.randf_range(64.0, 150.0)

func _open(lv: Dictionary, x: float, y: float) -> bool:
	for h in lv.hazards:
		if x > h[0] - 30 and x < h[0] + h[2] + 30 and absf(h[1] + h[3] - y) < 40:
			return false
	return true

func react(kind: String, at: Vector2) -> void:
	var moods := {"hurt": "wow", "die": "wow", "slam": "wow", "boss_start": "wow", "stomp": "joy", "page": "joy", "post": "joy", "boss_down": "joy"}
	if moods.has(kind):
		mood = moods[kind]
		mood_time = 1.6
	if kind in ["stomp", "land", "slam", "boss_hit", "boss_down"]:
		for t in trees:
			var sx: float = 640.0 + (t.x - view.cam - 640.0) * 0.75
			if absf(sx - (at.x - view.cam)) < 320.0:
				t.shake = 1.0 if kind != "land" else 0.45
				for i in (2 if kind == "land" else 7):
					leaves.append({"at": Vector2(t.x + randf_range(-90, 90), randf_range(250, 360)), "seed": randf() * 10.0})

func update(delta: float, sim: Sim, calm: bool) -> void:
	clock += delta
	mood_time -= delta
	if mood_time <= 0.0:
		mood = "calm"
	for t in trees:
		t.shake = move_toward(t.shake, 0.0, delta * 1.8)
	var hero := Vector2(sim.x, sim.y)
	for p in plants:
		var d: float = p.x - sim.x
		if absf(d) < 34.0 and absf(sim.y + Sim.HH - p.y) < 40.0:
			p.vel += signf(d + 0.01) * absf(sim.vx) * delta * 0.16 + signf(d + 0.01) * delta * 3.0
		p.vel += (-p.bend * 90.0 - p.vel * 6.0) * delta
		p.bend = clampf(p.bend + p.vel * delta, -0.8, 0.8)
	for b in birds:
		if not b.gone and hero.distance_to(b.at) < 190.0:
			b.gone = true
			b.vel = Vector2(signf(b.at.x - sim.x + 0.01) * 170.0, -190.0)
		if b.gone:
			b.at += b.vel * delta
			b.vel.y -= 60.0 * delta
	if not calm and randf() < delta * 1.6:
		leaves.append({"at": Vector2(view.cam + randf_range(0, 1400), -20.0), "seed": randf() * 10.0})
	for l in leaves:
		l.at += Vector2(-28.0 + sin(clock * 2.0 + l.seed) * 60.0, 62.0 + sin(clock * 3.0 + l.seed) * 20.0) * delta
	leaves = leaves.filter(func(l): return l.at.y < 740.0)

func _img(n: String, at: Vector2, size := Vector2.ONE, pivot := Vector2(0.5, 1.0), rot := 0.0, mod := Color.WHITE) -> void:
	var t: Texture2D = view.art(n)
	view.draw_set_transform(at, rot, size)
	view.draw_texture(t, -Vector2(t.get_size()) * pivot, mod)

func _par(x: float, factor: float) -> float:
	return 640.0 + (x - view.cam - 640.0) * factor

func draw_back(calm: bool) -> void:
	var t := 0.0 if calm else clock
	var cam: float = view.cam
	view.draw_set_transform(Vector2.ZERO)
	view.draw_texture(view.art("sky"), Vector2.ZERO)
	for i in 6:
		var cx := fposmod(i * 310.0 + t * (7.0 + i % 3 * 5.0) - cam * (0.04 + 0.02 * (i % 3)), 1900.0) - 260.0
		_img("cloud%d" % (i % 3), Vector2(cx, 130.0 + (i * 67) % 190), Vector2.ONE * (0.55 + (i % 3) * 0.18), Vector2(0.5, 0.5), 0.0, Color(1, 1, 1, 0.92))
	var blink := fmod(clock, 4.2) > 4.05
	var face: int = {"wow": 2, "joy": 3}.get(mood, 1 if blink else 0)
	_img("sun%d" % face, Vector2(900.0 - cam * 0.01, 150.0 + sin(t * 1.3) * 5.0), Vector2.ONE * 0.85, Vector2(0.5, 0.5), sin(t * 0.4) * 0.05)
	view.draw_set_transform(Vector2.ZERO)
	view.layer("far", 0.12)
	view.layer("mid", 0.34)
	for m in marks:
		var sx := _par(m[1], 0.55)
		if sx < -320.0 or sx > 1600.0:
			continue
		_img(m[0], Vector2(sx, m[2]), Vector2.ONE * float(m[3]))
		if m[0] == "mark_mill":
			_img("blades", Vector2(sx, m[2] - 214.0 * m[3]), Vector2.ONE * 0.85, Vector2(0.5, 0.5), t * 0.9)
	_trees(t)
	# a wash of morning haze pushes the whole set behind the playable ground
	view.draw_rect(Rect2(0, 0, 1280, 720), Color(0.72, 0.83, 0.76, 0.2))

func _trees(t: float) -> void:
	var sim: Sim = view.game.sim
	for tree in trees:
		var sx := _par(tree.x, 0.75)
		if sx < -260.0 or sx > 1540.0:
			continue
		var k: int = tree.kind
		var s: float = tree.size
		var lean: float = [-18.0, 20.0, 4.0][k]
		var wob: float = sin(clock * 26.0) * tree.shake * 0.035
		var base := Vector2(sx, 690.0)
		_img("trunk%d" % k, base, Vector2(s, s * (1.0 + sin(t * 2.4 + tree.x) * 0.008)), Vector2(0.5, 418.0 / 420.0), wob * 0.4)
		# the face watches the courier
		var head := base + Vector2(lean * 0.35, -196.0) * s
		var to := (Vector2(sim.x - view.cam, sim.y) - head).normalized()
		var happy: bool = mood == "joy"
		var blink: bool = fmod(t + tree.blink, 4.0) > 3.85
		view.draw_set_transform(head, wob * 0.4, Vector2.ONE * s)
		for side: float in [-1.0, 1.0]:
			var eye := Vector2(side * 16.0 + 1.0, 0)
			if happy or blink:
				view.draw_circle(eye, 14.0, Color("9a6a44"))
				view.draw_arc(eye + Vector2(0, 5 if happy else -5), 10.0, PI * 1.1 if happy else PI * 0.1, PI * 1.9 if happy else PI * 0.9, 12, Color("140d14"), 5.0, true)
			else:
				view.draw_circle(eye + to * Vector2(5.0, 9.0), 6.0 if mood == "wow" else 8.0, Color("140d14"))
				view.draw_circle(eye + to * Vector2(5.0, 9.0) + Vector2(2.5, -3.0), 2.4, Color.WHITE)
		if mood == "wow":
			view.draw_circle(Vector2(1, 44), 15.0, Color("140d14"))
			view.draw_circle(Vector2(1, 46), 9.0, Color("7a2a20"))
		elif happy:
			view.draw_colored_polygon(PackedVector2Array([Vector2(-24, 32), Vector2(26, 32), Vector2(14, 56), Vector2(-12, 56)]), Color("140d14"))
		else:
			view.draw_arc(Vector2(1, 30), 20.0, 0.35, PI - 0.35, 14, Color("140d14"), 5.0, true)
		var crown := base + Vector2(lean, -350.0) * s
		_img("canopy%d" % k, crown, Vector2(s * tree.flip, s), Vector2(0.5, 0.56), sin(t * 1.1 + tree.x * 0.01) * 0.025 + wob)
	view.draw_set_transform(Vector2.ZERO)

## Things standing on the ground, drawn behind the courier.
func draw_ground(o: Vector2, calm: bool) -> void:
	var t := 0.0 if calm else clock
	for p in plants:
		var sx: float = p.x + o.x
		if sx < -100.0 or sx > 1380.0:
			continue
		var wind: float = sin(t * 2.2 + p.x * 0.02) * 0.07
		_img("plant%d" % p.kind, Vector2(p.x, p.y) + o, Vector2.ONE * float(p.size), Vector2(0.5, 1.0), wind + p.bend)
	for b in birds:
		var at: Vector2 = b.at + o
		if at.x < -60.0 or at.x > 1340.0 or at.y < -60.0:
			continue
		var f: int = int(clock * 14.0) % 2 if b.gone else 1
		_img("bird%d" % f, at + Vector2(0, -12), Vector2(signf(b.vel.x) if b.gone else 1.0, 1.0), Vector2(0.5, 0.5))
	for fly in flies:
		var h: Vector2 = fly.home
		var at := h + Vector2(sin(t * 1.3 + fly.seed) * 46.0, sin(t * 2.6 + fly.seed * 2.0) * 22.0) + o
		if at.x > -40.0 and at.x < 1320.0:
			_img("fly%d" % (int(clock * 10.0 + fly.seed) % 2), at, Vector2.ONE * 0.9, Vector2(0.5, 0.5), sin(t * 3.0 + fly.seed) * 0.3)
	for l in leaves:
		_img("leaf", l.at + o, Vector2.ONE, Vector2(0.5, 0.5), clock * 3.0 + l.seed)
	view.draw_set_transform(Vector2.ZERO)
