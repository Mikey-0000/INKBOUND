class_name LevelView
extends Node2D
## Parallax world, characters, lights and particles for the current level.

var game
var cam := 0.0
var clock := 0.0
var parts: Array = []
var motes: Array = []
var squash := 0.0
var shake := 0.0
var dead := false
var trail: Array = []
var _tex := {}
var _add: Node2D

const GLOW_TINT := [Color(0.85, 1, 0.8), Color(1, 0.9, 0.65), Color(1, 0.5, 0.85), Color(1, 0.95, 0.65), Color(0.4, 1, 0.7)]

func tex(n: String) -> Texture2D:
	if not _tex.has(n):
		var path := "res://art/%s.png" % n
		if not ResourceLoader.exists(path):
			path = "res://art/%s.webp" % n
		_tex[n] = load(path)
	return _tex[n]

func _ready() -> void:
	_add = Node2D.new()
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_add.material = mat
	_add.draw.connect(_draw_light)
	add_child(_add)
	for i in 70:
		motes.append(Vector3(randf() * 1400.0, randf() * 700.0, randf()))

func build() -> void:
	parts.clear()
	trail.clear()
	dead = false
	snap_camera()

func snap_camera() -> void:
	dead = false
	cam = _cam_target()

func _cam_target() -> float:
	var sim: Sim = game.sim
	return clampf(sim.x - 520.0 + sim.face * 70.0, 0.0, float(sim.level.width) - 1280.0)

func _process(delta: float) -> void:
	clock += delta
	var sim: Sim = game.sim
	if game.state == "title" or game.state == "map":
		cam = fposmod(clock * 30.0, float(sim.level.width) - 1280.0)
	elif not dead:
		cam = lerpf(cam, _cam_target(), 1.0 - exp(-7.0 * delta))
	squash = move_toward(squash, 0.0, delta * 2.6)
	shake = move_toward(shake, 0.0, delta * 30.0)
	for p in parts:
		p.pos += p.vel * delta
		p.vel.y += p.grav * delta
		p.life -= delta
	parts = parts.filter(func(p): return p.life > 0.0)
	if sim.dash > 0.0 or sim.gliding:
		trail.append([Vector2(sim.x, sim.y), _hero_frame(), sim.face, sim.g, 0.22])
	for t in trail:
		t[4] -= delta
	trail = trail.filter(func(t): return t[4] > 0.0)
	queue_redraw()
	_add.queue_redraw()

func _puff(at: Vector2, col: Color, n: int, speed: float, grav := 500.0, size := 6.0) -> void:
	for i in n:
		var v := Vector2.from_angle(randf() * TAU) * randf_range(speed * 0.4, speed)
		parts.append({"pos": at, "vel": v, "life": randf_range(0.25, 0.6), "col": col, "size": randf_range(size * 0.5, size), "grav": grav})

func sparkle(at: Vector2, col: Color) -> void:
	_puff(at, col, 16, 260, 250, 7)

func burst(kind: String) -> void:
	var sim: Sim = game.sim
	var feet := Vector2(sim.x, sim.y + Sim.HH * sim.g)
	match kind:
		"jump":
			squash = -0.22
			_puff(feet, Color(1, 0.97, 0.9), 7, 120, 0, 9)
		"land":
			squash = 0.3
			_puff(feet, Color(1, 0.97, 0.9), 9, 150, 0, 10)
		"stomp":
			_puff(feet, Color("2a1540"), 22, 330, 700, 11)
			shake = 0.0 if game.reduced else 7.0
		"bounce":
			squash = -0.35
			_puff(feet, Color("ffe9a8"), 14, 240, 300, 8)
		"dash", "flip":
			_puff(Vector2(sim.x, sim.y), Color("7ffff0"), 14, 220, 0, 7)
		"hurt":
			_puff(Vector2(sim.x, sim.y), Color("ef4a32"), 18, 300, 600, 8)
			shake = 0.0 if game.reduced else 10.0

func die() -> void:
	dead = true
	_puff(Vector2(game.sim.x, clampf(game.sim.y, 20, 690)), Color("221a2e"), 34, 380, 600, 12)

func _layer(n: String, factor: float, dy := 0.0, a := 1.0) -> void:
	var t := tex("w%d_%s" % [game.sim.level.world, n])
	var w := float(t.get_width())
	var off := -fposmod(cam * factor, w)
	while off < 1280.0:
		draw_texture(t, Vector2(off, dy), Color(1, 1, 1, a))
		off += w

func _hero_frame() -> String:
	var s: Sim = game.sim
	if s.invuln > 0.9 and s.lock > 0.0:
		return "hero_hurt0"
	if s.dash > 0.0:
		return "hero_dash0"
	if s.gliding:
		return "hero_glide0"
	if s.wall != 0:
		return "hero_wall0"
	if not s.grounded and s.coyote < 0.05:
		return "hero_jump0" if s.vy < 0.0 else "hero_fall0"
	if absf(s.vx) > 30.0:
		return "hero_run%d" % (int(clock * 14.0) % 8)
	return "hero_idle%d" % (int(clock * 3.0) % 4)

## Draws a texture with its bottom centre (or centre) at `at`.
func _sprite(t: Texture2D, at: Vector2, scale := Vector2.ONE, pivot := Vector2(0.5, 1.0), mod := Color.WHITE, rot := 0.0) -> void:
	draw_set_transform(at, rot, scale)
	draw_texture(t, -Vector2(t.get_width(), t.get_height()) * pivot, mod)
	draw_set_transform(Vector2.ZERO)

func _draw() -> void:
	var sim: Sim = game.sim
	var lv := sim.level
	var w: int = lv.world
	var jitter := Vector2(randf_range(-1, 1), randf_range(-1, 1)) * shake
	draw_texture(tex("w%d_sky" % w), Vector2.ZERO)
	_layer("far", 0.15)
	_layer("mid", 0.45, 0.0)
	var o := Vector2(-cam, 0) + jitter
	var vis := Rect2(cam - 200, -200, 1680, 1200)
	# goal, checkpoints
	var door := Vector2(lv.door[0], lv.door[1])
	_sprite(tex("door"), door + o + Vector2(0, 4))
	for i in lv.checkpoints.size():
		_sprite(tex("post%d" % (1 if i <= game.check_index else 0)), Vector2(lv.checkpoints[i][0], lv.checkpoints[i][1]) + o + Vector2(0, 4), Vector2(0.8, 0.8))
	for i in lv.solids.size():
		var r: Array = lv.solids[i]
		if vis.intersects(Rect2(r[0], r[1], r[2], r[3])):
			draw_texture(tex("l%d_s%d" % [w, i]), Vector2(r[0] - 16, r[1] - 16) + o)
	for i in lv.hazards.size():
		var r: Array = lv.hazards[i]
		draw_texture(tex("l%d_h%d" % [w, i]), Vector2(r[0] - 8, r[1] - 8) + o)
	for i in lv.movers.size():
		var r := sim.mover_rect(i, sim.t)
		if lv.movers[i].path == "circle":
			var c := Vector2(lv.movers[i].a[0], lv.movers[i].a[1]) + o
			draw_arc(c, lv.movers[i].r, 0, TAU, 48, Color(0.05, 0.03, 0.05, 0.45), 5)
			draw_circle(c, 14, Color("140d14"))
		draw_texture(tex("l%d_m%d" % [w, i]), r.position + o - Vector2(20, 8))
	for b in lv.bouncers:
		var near: bool = absf(sim.x - b[0]) < 60 and sim.vy < -700
		_sprite(tex("bounce%d" % (1 if near else 0)), Vector2(b[0], b[1] + 4) + o)
	for i in lv.inks.size():
		if not game.taken.has("i%d" % i):
			var p := Vector2(lv.inks[i][0], lv.inks[i][1] + sin(clock * 3.0 + i) * 4.0) + o
			_sprite(tex("drop%d" % (int(clock * 10.0 + i) % 8)), p, Vector2(0.62, 0.62), Vector2(0.5, 0.5))
	for i in lv.pages.size():
		if not game.taken.has("p%d" % i):
			var p := Vector2(lv.pages[i][0], lv.pages[i][1] + sin(clock * 2.0 + i) * 7.0) + o
			_sprite(tex("page"), p, Vector2(0.7, 0.7), Vector2(0.5, 0.5), Color.WHITE, sin(clock * 1.6 + i) * 0.15)
	for i in lv.enemies.size():
		if sim.dead_mask & (1 << i):
			continue
		var e: Dictionary = lv.enemies[i]
		var p := sim.enemy_pos(i, sim.t)
		var f := sim.enemy_facing(i, sim.t)
		var frame := int(clock * 9.0 + i) % 4
		if e.type == "flyer":
			_sprite(tex("flyer%d_%d" % [w, frame]), p + o, Vector2(0.55 * f, 0.55), Vector2(0.5, 0.5))
		else:
			_sprite(tex("walker%d_%d" % [w, frame]), p + o + Vector2(0, 5), Vector2(0.52 * f, 0.52 * (1.0 + sin(clock * 9.0 + i) * 0.04)), Vector2(0.5, 0.95))
	for t in trail:
		_sprite(tex(t[1]), t[0] + o + Vector2(0, Sim.HH * t[3]), Vector2(0.55 * t[2], 0.55 * t[3]), Vector2(0.5, 0.9), Color(0.5, 1, 1, t[4] * 1.6))
	if game.state in ["play", "done"] and not dead and (sim.invuln <= 0.0 or int(clock * 14.0) % 3 != 0):
		var s := Vector2((1.0 + squash * 0.7) * sim.face, (1.0 - squash) * sim.g) * 0.55
		_sprite(tex(_hero_frame()), Vector2(sim.x, sim.y + Sim.HH * sim.g) + o, s, Vector2(0.5, 0.9))
	for p in parts:
		draw_circle(p.pos + o, p.size * minf(1.0, p.life * 3.0) + 2.0, Color("140d14"))
		draw_circle(p.pos + o, p.size * minf(1.0, p.life * 3.0), p.col)
	if lv.has("chase") and game.state == "play":
		_draw_eraser(o)
	_layer("near", 1.2, 34.0 if w != 4 else 12.0, 0.96)
	# chalk signs
	var font := preload("res://fonts/PatrickHand-Regular.ttf")
	for h in lv.hints:
		var x: float = h[0] + 140.0 - cam
		if game.state == "play" and x > -700 and x < 1280:
			var width := font.get_string_size(h[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
			var at := Vector2(clampf(x, 30, 1250 - width) if sim.x >= h[0] - 200 else x, 160)
			if sim.x >= h[0] - 200 and sim.x < h[0] + 620:
				draw_style_box(_note(), Rect2(at - Vector2(26, 40), Vector2(width + 56, 66)))
				draw_string(font, at, h[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color("140d14"))

func _note() -> StyleBoxTexture:
	var s := StyleBoxTexture.new()
	s.texture = tex("strip")
	s.set_texture_margin_all(16)
	return s

func _draw_eraser(o: Vector2) -> void:
	var x: float = game.sim.eraser + o.x
	if x < -120:
		return
	var edge := PackedVector2Array([Vector2(-200, -20)])
	for i in 25:
		var y := i * 31.0 - 10.0
		edge.append(Vector2(x + sin(clock * 7.0 + i * 1.7) * 18.0 + (20.0 if i % 2 else 0.0), y))
	edge.append(Vector2(-200, 750))
	if x > -150:
		draw_colored_polygon(edge, Color("fbf6ea"))
		draw_polyline(edge, Color("ef8fa8"), 16.0)
		draw_polyline(edge, Color("140d14"), 5.0)
		for i in 30:
			draw_circle(Vector2(x + 30 + fposmod(i * 53.0 + clock * 90.0, 130.0), fposmod(i * 97.0, 720.0)), 3.0 + i % 4, Color("ef8fa8"))

## Additive glows, light shafts and drifting motes.
func _draw_light() -> void:
	var sim: Sim = game.sim
	var lv := sim.level
	var w: int = lv.world
	var glow := tex("glow%d" % w)
	var tint: Color = GLOW_TINT[w]
	var still: bool = game.reduced
	for i in 4:
		var x := fposmod(i * 410.0 - cam * 0.3, 1700.0) - 200.0
		var a := 0.055 + (0.0 if still else sin(clock * 0.7 + i) * 0.02)
		_add.draw_polygon(PackedVector2Array([Vector2(x, -20), Vector2(x + 90, -20), Vector2(x - 110, 700), Vector2(x - 320, 700)]),
			PackedColorArray([Color(tint, a * 1.6), Color(tint, a * 1.6), Color(tint, 0), Color(tint, 0)]))
	for m in motes:
		var drift := 0.0 if still else clock
		var p: Vector2
		if w == 2:
			p = Vector2(fposmod(m.x - cam * 0.8 - drift * 120.0, 1340.0) - 30, fposmod(m.y + drift * (600.0 + m.z * 300.0), 760.0) - 20)
			_add.draw_line(p, p + Vector2(-5, 22), Color(0.6, 0.8, 1, 0.22 + m.z * 0.2), 1.6)
		else:
			p = Vector2(fposmod(m.x - cam * (0.3 + m.z * 0.6) + sin(drift * 0.6 + m.z * 20.0) * 30.0, 1340.0) - 30, fposmod(m.y + sin(drift * 0.4 + m.x) * 24.0 - drift * 8.0 * m.z, 720.0))
			var r: float = 8.0 + m.z * 22.0
			_add.draw_texture_rect(glow, Rect2(p - Vector2(r, r), Vector2(r, r) * 2), false, Color(1, 1, 1, 0.35 + 0.35 * sin(clock * 2.0 + m.x)))
			_add.draw_circle(p, 1.0 + m.z * 1.6, Color(tint, 0.8))
	var o := Vector2(-cam, 0)
	var lights := []
	for i in lv.pages.size():
		if not game.taken.has("p%d" % i):
			lights.append([Vector2(lv.pages[i][0], lv.pages[i][1]), 80.0])
	for i in lv.inks.size():
		if not game.taken.has("i%d" % i):
			lights.append([Vector2(lv.inks[i][0], lv.inks[i][1]), 30.0])
	lights.append([Vector2(lv.door[0], lv.door[1] - 45), 150.0])
	for i in lv.checkpoints.size():
		if i <= game.check_index:
			lights.append([Vector2(lv.checkpoints[i][0], lv.checkpoints[i][1] - 55), 70.0])
	if game.state == "play":
		lights.append([Vector2(sim.x, sim.y), 110.0])
	for l in lights:
		var r: float = l[1]
		_add.draw_texture_rect(glow, Rect2(l[0] + o - Vector2(r, r), Vector2(r, r) * 2), false, Color(1, 1, 1, 0.5))
