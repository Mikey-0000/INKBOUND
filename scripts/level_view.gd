class_name LevelView
extends Node2D
## Parallax world, characters, lights and particles for the current level.

var game
var cam := 0.0
var cam_y := 0.0
var grove: GroveView
var reactive: Reactive
var restored := 0.0              ## seconds since the paint lantern was lit
var director := CameraDirector.new()
var hero := HeroAnim.new()      ## chapters 2-5
var courier := CourierAnim.new() ## The Inkwood's full animation library
var squashed: Array = []         ## [position, age] of stomped acorns
var bounced := {}                ## bouncer index -> seconds since used
var hide_hero := false
var fx: Fx
var clock := 0.0
var parts: Array = []
var motes: Array = []
var flash := 0.0
var pop := 0.0          ## door arriving after a boss falls
var _step := 0.0
var _poof := Vector2.ZERO
var dead := false
var trail: Array = []
var _tex := {}
var _add: Node2D

## One entry per world: rubber hose, gothic pixels, woodblock, crayon, cut paper.
const HERO_SCALE := [0.43, 1.0, 0.43, 0.43, 0.43]
const HERO_PIVOT := [Vector2(0.548, 0.917), Vector2(0.5, 0.914), Vector2(0.548, 0.917), Vector2(0.548, 0.917), Vector2(0.548, 0.917)]
const WALKER_SCALE := [0.42, 0.6667, 0.42, 0.42, 0.38]
const WALKER_PIVOT := [Vector2(0.5, 0.95), Vector2(0.5, 0.95), Vector2(0.5, 0.95), Vector2(0.5, 0.95), Vector2(0.5, 0.975)]
const FLYER_SCALE := [0.42, 0.6667, 0.42, 0.42, 0.42]
const PAPER := [Color("fff6dc"), Color("b8a8e0"), Color("f6ead0"), Color("fffdf4"), Color("f6e4c0")]
const ACCENT := [Color("f2c23a"), Color("e8a03a"), Color("d8432f"), Color("ee4a3c"), Color("e87a96")]
const DUST := [Color("140d14"), Color("8a76c0"), Color("e8553a"), Color("8a6a50"), Color("e8c48a")]
const GHOST := [Color(1, 0.95, 0.8), Color(0.75, 0.4, 1), Color(1, 0.55, 0.5), Color(0.55, 0.75, 1), Color(1, 0.85, 0.55)]

var glow: GradientTexture2D

func tex(n: String) -> Texture2D:
	if not _tex.has(n):
		var path := "res://art/%s.png" % n
		if not ResourceLoader.exists(path):
			path = "res://art/%s.webp" % n
		_tex[n] = load(path)
	return _tex[n]

## Texture from the current world's art set.
func art(n: String) -> Texture2D:
	return tex("w%d/%s" % [game.sim.level.world, n])

func _ready() -> void:
	fx = Fx.new(self)
	grove = GroveView.new(self)
	reactive = Reactive.new(self)
	_add = Node2D.new()
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_add.material = mat
	_add.draw.connect(_draw_light)
	add_child(_add)
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 0.8))
	g.set_color(1, Color(1, 1, 1, 0))
	glow = GradientTexture2D.new()
	glow.gradient = g
	glow.fill = GradientTexture2D.FILL_RADIAL
	glow.fill_from = Vector2(0.5, 0.5)
	glow.fill_to = Vector2(1.0, 0.5)
	for i in 70:
		motes.append(Vector3(randf() * 1400.0, randf() * 700.0, randf()))

func build() -> void:
	parts.clear()
	trail.clear()
	fx.clear()
	dead = false
	flash = 0.0
	pop = 0.0
	hero.reset()
	courier.reset()
	squashed.clear()
	bounced.clear()
	hide_hero = false
	restored = 0.0
	if game.sim.level.has("grove"):
		grove.build(game.sim.level)
	reactive.build(game.sim.level)
	snap_camera()

func snap_camera() -> void:
	dead = false
	director.snap(game.sim)
	director.apply(self)
	cam = director.x
	cam_y = director.y
	hero.reset()
	courier.reset()

func _process(delta: float) -> void:
	clock += delta
	var sim: Sim = game.sim
	var w: int = sim.level.world
	if game.state == "title" or game.state == "map":
		cam = pingpong(clock * 34.0, float(sim.level.width) - 1280.0)
		cam_y = float(sim.level.get("height", 720)) - 720.0 - 60.0 * (0.5 + 0.5 * sin(clock * 0.2))
		scale = Vector2.ONE
		position = Vector2.ZERO
	else:
		if not dead:
			director.update(delta, sim, game.state == "done", game.reduced)
		director.apply(self)
		cam = director.x
		cam_y = director.y
		var ax := Input.get_axis("left", "right") if game.state == "play" else 0.0
		if w == 0:
			courier.update(delta, sim, game.state == "done", ax)
		else:
			hero.update(delta, sim, game.state == "done", ax)
			hero.step_cape(minf(delta, 0.033), sim, w)
	flash = move_toward(flash, 0.0, delta * 3.0)
	pop = move_toward(pop, 0.0, delta * 2.0)
	fx.update(delta)
	if sim.level.has("grove"):
		grove.update(delta, sim)
		if sim.switches != 0:
			restored += delta
	if game.state == "play" and not dead:
		reactive.update(delta, sim, game.reduced)
	_step -= delta
	if game.state == "play" and not dead and sim.grounded and absf(sim.vx) > 200.0 and _step <= 0.0:
		_step = 0.17
		fx.add("puff", Vector2(sim.x - sim.face * 20.0, sim.y + Sim.HH * sim.g - 8.0 * sim.g), 0.32, PAPER[w], Vector2(-sim.face * 60.0, -20.0 * sim.g))
	for p in parts:
		p.pos += p.vel * delta
		p.vel.y += p.grav * delta
		p.life -= delta
	parts = parts.filter(func(p): return p.life > 0.0)
	for s in squashed:
		s[1] += delta
	squashed = squashed.filter(func(s): return s[1] < 1.4)
	for k in bounced.keys():
		bounced[k] += delta
	if sim.dash > 0.0 and w != 0:
		trail.append([Vector2(sim.x, sim.y), "hero_" + hero.frame, sim.face, sim.g, 0.2])
	for t in trail:
		t[4] -= delta
	trail = trail.filter(func(t): return t[4] > 0.0)
	var reward: Color = game.trail_colour()
	if reward.a > 0.0 and game.state == "play" and not game.reduced and absf(sim.vx) > 60.0 and randf() < delta * 22.0:
		_puff(Vector2(sim.x - sim.face * 16.0, sim.y + randf_range(-20, 20)), reward, 1, 40.0, -30.0, 5.0)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST if w == 1 else CanvasItem.TEXTURE_FILTER_LINEAR
	queue_redraw()
	_add.queue_redraw()

func _puff(at: Vector2, col: Color, n: int, speed: float, grav := 500.0, size := 6.0) -> void:
	for i in n:
		var v := Vector2.from_angle(randf() * TAU) * randf_range(speed * 0.4, speed)
		parts.append({"pos": at, "vel": v, "life": randf_range(0.25, 0.6), "col": col, "size": randf_range(size * 0.5, size), "grav": grav})

func sparkle(at: Vector2, col: Color) -> void:
	fx.add("twinkle", at, 0.9, col.lightened(0.35))
	_puff(at, col, 7, 240, 250, 6)

func burst(kind: String) -> void:
	var sim: Sim = game.sim
	var w: int = sim.level.world
	var g := sim.g
	var mid := Vector2(sim.x, sim.y)
	var feet := Vector2(sim.x, sim.y + Sim.HH * g)
	var calm: bool = game.reduced
	if not calm:
		reactive.event(kind, feet)
	hero.event(kind)
	courier.event(kind)
	if kind == "bounce":
		for i in sim.level.bouncers.size():
			if absf(sim.x - sim.level.bouncers[i][0]) < 70.0:
				bounced[i] = 0.0
	match kind:
		"jump":
			for side: float in [-1.0, 1.0]:
				fx.add("puff", feet + Vector2(side * 14, -8 * g), 0.42, PAPER[w], Vector2(side * 130, 0), 0.0, side)
		"land":
			for side: float in [-1.0, 1.0]:
				fx.add("puff", feet + Vector2(side * 20, -10 * g), 0.55, PAPER[w], Vector2(side * 210, -10), 0.0, side)
		"stomp":
			fx.add("impact", feet, 0.85, Color("fff1a0"))
			fx.add("splash", feet, 0.8, DUST[w])
			fx.say(["BOP!", "SQUISH!", "PLOP!"][randi() % 3], feet + Vector2(0, -44), 40, ACCENT[w])
			director.shake = 0.0 if calm else 5.0
		"bounce":
			fx.add("impact", feet, 0.6, PAPER[w])
			fx.say("BOING!", feet + Vector2(0, -30), 34, ACCENT[w])
		"dash":
			fx.add("smear", mid - Vector2(sim.face * 60, 0), 0.9, PAPER[w], Vector2.ZERO, 0.0, sim.face, 14.0)
			fx.add("puff", mid - Vector2(sim.face * 24, 0), 0.5, PAPER[w])
		"flip":
			fx.add("twinkle", mid, 1.1, ACCENT[w])
		"hurt":
			fx.add("splash", mid, 1.0, Color("ef4a32"))
			fx.say("OW!", mid + Vector2(0, -50), 44, Color("ef4a32"))
			director.shake = 0.0 if calm else 9.0
			flash = 0.0 if calm else 0.35
		"slam":
			var at := Vector2(sim.bx, sim.level.boss.floor)
			for side: float in [-1.0, 1.0]:
				fx.add("puff", at + Vector2(side * 90, -26), 1.25, PAPER[w], Vector2(side * 260, 0), 0.0, side, 12.0)
			fx.say("THOOM!", at + Vector2(0, -190), 58, PAPER[w])
			director.shake = 0.0 if calm else 12.0
		"boss_start":
			director.shake = 0.0 if calm else 8.0
		"boss_hit", "boss_down":
			var at := sim.boss_rect().get_center()
			fx.add("impact", at, 2.0, Color("fff1a0"), Vector2.ZERO, 0.0, 1.0, 13.0)
			fx.add("splash", at, 1.8, ACCENT[w], Vector2.ZERO, 0.0, 1.0, 12.0)
			fx.say("CRACK!" if kind == "boss_hit" else "KA-POW!", at + Vector2(0, -110), 70, ACCENT[w])
			director.shake = 0.0 if calm else 14.0
			director.punch = 0.0 if calm else 0.05
			flash = 0.0 if calm else 0.55
			_puff(at, PAPER[w], 14, 420, 300, 9)
			if kind == "boss_down":
				pop = 1.0
				for i in 12:
					fx.add("twinkle", at + Vector2.from_angle(i * TAU / 12.0) * 120.0, 1.2, ACCENT[w], Vector2.from_angle(i * TAU / 12.0) * 500.0, 0.0, 1.0, 7.0)
	if kind == "switch":
		restored = 0.0
		fx.say("PAINTED!", mid + Vector2(-60, -90), 48, ACCENT[w])
		for i in 8:
			fx.add("twinkle", mid + Vector2(0, -40), 1.0, ACCENT[w], Vector2.from_angle(i * TAU / 8.0) * 360.0, 0.0, 1.0, 7.0)

## Ledges the courier has painted: a fat brush stroke that dries and flakes away.
func _draw_strokes(o: Vector2, sim: Sim) -> void:
	for s: Array in sim.strokes:
		var left: float = s[2] - sim.t
		if left < 0.0 or (left < 0.5 and not game.reduced and int(left * 14.0) % 2 == 0):
			continue
		var grown := 1.0 if game.reduced else clampf((Sim.STROKE_TIME - left) / 0.12, 0.15, 1.0)
		var at := Vector2(s[0], s[1]) + o
		var w := Sim.STROKE_W + 6.0
		var top := PackedVector2Array()
		var bottom := PackedVector2Array()
		for i in 13:
			var u := i / 12.0
			var x := lerpf(-w, -w + 2.0 * w * grown, u)
			var thick: float = 4.0 + 11.0 * sin(clampf(u * 0.86 + 0.07, 0.0, 1.0) * PI)
			top.append(at + Vector2(x, (-1.0 + sin(i * 2.3) * 1.5) * s[3]))
			bottom.append(at + Vector2(x, (thick + sin(i * 4.1) * 2.0) * s[3]))
		bottom.reverse()
		var poly := top + bottom
		draw_colored_polygon(poly, Color("ee3b2b"))      # red ink, so it reads on any page
		poly.append(poly[0])
		draw_polyline(poly, Color("17111f"), 4.0, true)
		draw_line(at + Vector2(-w + 14, 3 * s[3]), at + Vector2(-w + 14 + (2.0 * w - 34) * grown, 4 * s[3]), Color("fde9c9"), 1.5, true)

## Leave a flattened acorn where one was just stomped.
func squash_enemies(before: int) -> void:
	var sim: Sim = game.sim
	for i in sim.level.enemies.size():
		if sim.dead_mask & (1 << i) and not before & (1 << i) and sim.level.enemies[i].type != "flyer":
			squashed.append([sim.enemy_pos(i, sim.t), 0.0])

func die() -> void:
	dead = true
	var at := Vector2(game.sim.x, clampf(game.sim.y, cam_y + 20.0, cam_y + 690.0))
	fx.add("splash", at, 1.6, Color("cdf3ea") if game.sim.level.has("grove") else DUST[game.sim.level.world])
	fx.add("impact", at, 1.0, PAPER[game.sim.level.world])

func layer(n: String, factor: float, dy := 0.0, a := 1.0) -> void:
	var t := art(n)
	var w := float(t.get_width())
	var off := -fposmod(cam * factor, w)
	if game.sim.level.world == 1:
		off = floorf(off / 3.0) * 3.0
	while off < 1280.0:
		draw_texture(t, Vector2(off, dy), Color(1, 1, 1, a))
		off += w

## Draws a texture with its bottom centre (or centre) at `at`.
func _sprite(t: Texture2D, at: Vector2, scale := Vector2.ONE, pivot := Vector2(0.5, 1.0), mod := Color.WHITE, rot := 0.0) -> void:
	draw_set_transform(at, rot, scale)
	draw_texture(t, -Vector2(t.get_width(), t.get_height()) * pivot, mod)
	draw_set_transform(Vector2.ZERO)

func _draw() -> void:
	var sim: Sim = game.sim
	var lv := sim.level
	var w: int = lv.world
	var jitter := Vector2(randf_range(-1, 1), randf_range(-1, 1)) * director.shake
	var view_at := Vector2(cam, cam_y)
	if lv.has("grove"):
		grove.draw_back(view_at, game.reduced)
	else:
		draw_texture(art("sky"), Vector2.ZERO)
		layer("far", 0.15)
		_draw_scenery(w)
		layer("mid", 0.45, 0.0)
	var o := -view_at + jitter
	if w == 1:
		o = (o / 3.0).floor() * 3.0
	var vis := Rect2(cam - 200, cam_y - 200, 1680, 1200)
	if lv.has("grove"):
		grove.draw_world(o, view_at, game.reduced)
	else:
		# goal, checkpoints
		var door := Vector2(lv.door[0], lv.door[1])
		if sim.bhp <= 0:
			_sprite(art("door"), door + o + Vector2(0, 4), Vector2(1.0 + pop * 0.3, 1.0 - pop * 0.5))
		for i in lv.checkpoints.size():
			_sprite(art("post%d" % (1 if i <= game.check_index else 0)), Vector2(lv.checkpoints[i][0], lv.checkpoints[i][1]) + o + Vector2(0, 4), Vector2(0.8, 0.8))
		for i in lv.solids.size():
			var r: Array = lv.solids[i]
			if vis.intersects(Rect2(r[0], r[1], r[2], r[3])):
				var pad := 16
				draw_texture(art("s%d" % i), Vector2(r[0] - pad, r[1] - pad) + o)
		for i in lv.hazards.size():
			var r: Array = lv.hazards[i]
			draw_texture(art("h%d" % i), Vector2(r[0] - 8, r[1] - 8) + o)
		for i in lv.movers.size():
			var r := sim.mover_rect(i, sim.t)
			if lv.movers[i].path == "circle":
				var c := Vector2(lv.movers[i].a[0], lv.movers[i].a[1]) + o
				draw_arc(c, lv.movers[i].r, 0, TAU, 48, Color(0.05, 0.03, 0.05, 0.45), 5)
				draw_circle(c, 14, Color("140d14"))
			draw_texture(art("m%d" % i), r.position + o - Vector2(20, 8))
	for i in lv.bouncers.size():
		var b: Array = lv.bouncers[i]
		if lv.has("grove"):
			var since: float = bounced.get(i, 9.0)
			var wob := 0.0 if since > 0.55 else sin(since * 28.0) * (0.55 - since) * 0.6
			_sprite(grove.tex("bouncer"), Vector2(b[0], b[1] + 4) + o, Vector2(1.0 + wob, 1.0 - wob))
		else:
			var near: bool = absf(sim.x - b[0]) < 60 and sim.vy < -700
			_sprite(art("bounce%d" % (1 if near else 0)), Vector2(b[0], b[1] + 4) + o)
	_draw_strokes(o, sim)
	reactive.draw(o, view_at, 0.0 if game.reduced else clock)
	for i in lv.inks.size():
		if not game.taken.has("i%d" % i):
			var p := Vector2(lv.inks[i][0], lv.inks[i][1] + sin(clock * 3.0 + i) * 4.0) + o
			_sprite(art("drop%d" % (int(clock * 10.0 + i) % 4)), p, Vector2.ONE * (0.6667 if w == 1 else 0.62), Vector2(0.5, 0.5))
	for i in lv.pages.size():
		if not game.taken.has("p%d" % i):
			var p := Vector2(lv.pages[i][0], lv.pages[i][1] + sin(clock * 2.0 + i) * 7.0) + o
			_sprite(art("page"), p, Vector2.ONE * (0.6667 if w == 1 else 0.68), Vector2(0.5, 0.5), Color.WHITE, 0.0 if w == 1 else sin(clock * 1.6 + i) * 0.15)
	for i in lv.enemies.size():
		if sim.dead_mask & (1 << i):
			continue
		var e: Dictionary = lv.enemies[i]
		var p := sim.enemy_pos(i, sim.t)
		var f := sim.enemy_facing(i, sim.t)
		var frame := int(clock * 9.0 + i) % 4
		if lv.has("grove"):
			_grove_enemy(sim, i, p + o, f)
		elif e.type == "flyer":
			_sprite(art("flyer_%d" % frame), p + o, Vector2(f, 1) * FLYER_SCALE[w], Vector2(0.5, 0.5))
		else:
			var bob := 1.0 if w == 1 else 1.0 + sin(clock * 9.0 + i) * 0.04
			_sprite(art("walker_%d" % frame), p + o + Vector2(0, 3), Vector2(f, bob) * WALKER_SCALE[w], WALKER_PIVOT[w])
	if w == 0:
		for s in squashed:
			Flipbook.draw_cast(self, "acorn", "squash", s[1], s[0] + o + Vector2(0, 2), 0.68, 1.0, Color(1, 1, 1, clampf((1.4 - s[1]) * 3.0, 0.0, 1.0)))
	var scale_h: float = HERO_SCALE[w]
	var pivot: Vector2 = HERO_PIVOT[w]
	if lv.has("boss"):
		_draw_boss(o)
	if sim.vy < -850.0:
		for i in 7:
			var off := (i - 3) * 9.0
			var top := Vector2(sim.x + off, sim.y + 50.0 + fposmod(i * 37.0 + clock * 400.0, 40.0)) + o
			draw_line(top, top + Vector2(0, 40), Color(PAPER[w], 0.8), 3.0)
	for t in trail:
		_sprite(art(t[1]), t[0] + o + Vector2(0, Sim.HH * t[3]), Vector2(t[2], t[3]) * scale_h, pivot, Color(GHOST[w], t[4] * 1.6))
	var visible_now: bool = game.state in ["play", "done"] and not dead and not hide_hero and (sim.invuln <= 0.0 or int(clock * 14.0) % 3 != 0)
	if w == 0:
		if visible_now:
			Flipbook.draw_courier(self, courier.anim, courier.frame(), Vector2(sim.x, sim.y + Sim.HH * sim.g) + o, 0.43, sim.face, sim.g)
	elif visible_now:
		_sprite(art("hero_" + hero.frame), Vector2(sim.x, sim.y + Sim.HH * sim.g) + o, Vector2(sim.face, sim.g) * scale_h, pivot)
	for p in parts:
		_draw_particle(w, p.pos + o, p.size * minf(1.0, p.life * 3.0), p.col, p.vel)
	fx.draw(o, w)
	if lv.has("grove"):
		grove.draw_front(o, view_at, game.reduced)
	if lv.has("chase") and game.state == "play":
		_draw_eraser(o)
	if not lv.has("grove"):
		layer("near", 1.2, [8.0, 0.0, 10.0, 16.0, 12.0][w], 0.96)
	if flash > 0.0:
		draw_rect(Rect2(-40, -40, 1360, 800), Color(1, 0.97, 0.9, flash * 0.6))
	# chalk signs
	var font := preload("res://fonts/PatrickHand-Regular.ttf")
	for h in lv.hints:
		var x: float = h[0] + 140.0 - cam
		if game.state == "play" and x > -700 and x < 1280:
			var width := font.get_string_size(h[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
			var at := Vector2(clampf(x, 30, 1250 - width) if sim.x >= h[0] - 200 else x, 160)
			if sim.x >= h[0] - 200 and sim.x < h[0] + 620 and not sim.boss_active() and not game.ui.card.visible:
				draw_style_box(_note(), Rect2(at - Vector2(26, 40), Vector2(width + 56, 66)))
				draw_string(font, at, h[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color("140d14"))

func _note() -> StyleBoxTexture:
	var s := StyleBoxTexture.new()
	s.texture = tex("strip")
	s.set_texture_margin_all(16)
	return s

## A small moving thing behind the action, different in every world.
func _draw_scenery(w: int) -> void:
	var t := 0.0 if game.reduced else clock
	var f := int(t * 6.0) % 2
	var tex_c := art("critter%d" % f)
	match w:
		0:  # notes bobbing to the music
			for i in 6:
				var p := Vector2(fposmod(i * 260.0 - cam * 0.3 + t * 30.0, 1500.0) - 100.0, 200.0 + (i % 3) * 60.0 - absf(sin(t * 4.8 + i)) * 34.0)
				_sprite(tex_c, p, Vector2.ONE * 0.8, Vector2(0.5, 0.5), Color(1, 1, 1, 0.75), sin(t * 4.8 + i) * 0.2)
		1:  # a flock of bats across the moon
			for i in 9:
				var p := Vector2(fposmod(-t * 110.0 - i * 47.0 - cam * 0.2, 1900.0) - 200.0, 150.0 + sin(t * 3.0 + i * 1.3) * 26.0 + (i % 4) * 22.0)
				_sprite(art("critter%d" % (int(t * 9.0 + i) % 2)), (p / 3.0).floor() * 3.0, Vector2.ONE * (0.6667 if i % 2 else 1.0), Vector2(0.5, 0.5))
		2:  # a great carp swimming the sky
			var head := fposmod(t * 90.0 - cam * 0.1, 2100.0) - 300.0
			for i in range(13, -1, -1):
				var x := head - i * 34.0
				var p := Vector2(x, 210.0 + sin(x * 0.012 + t) * 60.0)
				_sprite(art("critter%d" % (i % 2)), p, Vector2.ONE * (1.1 - i * 0.05), Vector2(0.5, 0.5), Color(1, 1, 1, 0.92), cos(x * 0.012 + t) * 0.6)
		3:  # doodled birds
			for i in 5:
				var p := Vector2(fposmod(i * 330.0 + t * 60.0 - cam * 0.25, 1600.0) - 150.0, 150.0 + (i % 3) * 55.0 + sin(t * 2.0 + i) * 12.0)
				_sprite(art("critter%d" % (int(t * 4.0 + i) % 2)), p, Vector2.ONE, Vector2(0.5, 0.5))
		4:  # spinning paper gears
			for i in 5:
				var p := Vector2(fposmod(i * 360.0 - cam * 0.3, 1800.0) - 200.0, 170.0 + (i % 2) * 190.0)
				_sprite(art("critter0"), p, Vector2.ONE * (0.8 + (i % 3) * 0.4), Vector2(0.5, 0.5), Color.WHITE, t * (0.8 if i % 2 else -0.6))

func _draw_boss(o: Vector2) -> void:
	var sim: Sim = game.sim
	var lv := sim.level
	for s in sim.shots:
		var f := int(clock * 10.0) % 2
		var at := Vector2(s[0], s[1]) + o
		if int(s[4]) == 0:
			_sprite(art("wave%d" % f), at + Vector2(0, 2), Vector2(signf(s[2]), 1), Vector2(0.5, 0.97))
		else:
			_sprite(art("shot%d" % f), at, Vector2.ONE, Vector2(0.5, 0.5))
	if sim.bhp <= 0:
		return
	var type := int(lv.boss.type)
	var frame := "idle%d" % (int(clock * 4.0) % 2)
	match sim.bmode:
		"open": frame = "open"
		"hit": frame = "hurt"
		"leap", "swoop", "slam", "charge": frame = "attack"
		"intro": frame = "attack" if int(sim.btime * 5.0) % 2 == 0 else "idle0"
		"hover":
			if not sim.shots.is_empty():
				frame = "attack"
	var breathe := 1.0 + sin(clock * 6.0) * 0.025
	var size := Vector2(1.0 / breathe, breathe)
	if type == 1:
		size = Vector2.ONE
	var pivot := Vector2(0.5, float(300) / 320.0)
	var mod := Color.WHITE
	if sim.bmode == "hit" and int(clock * 18.0) % 2 == 0:
		mod = Color(1, 0.55, 0.55)
	var at := Vector2(sim.bx, sim.by) + o
	if sim.bmode == "intro":
		at.y -= maxf(0.0, 1.0 - sim.btime) * 500.0 * (-1.0 if type == 3 and sim.bsurf < 0 else 1.0)
	if type == 3:
		var up := sim.bsurf < 0.0
		if sim.bmode == "leap" and sim.btime < 0.5:
			up = not up
		if up:
			at.y -= sim.boss_size().y
			size.y = -size.y
	if type == 0 and sim.bmode != "leap":
		draw_set_transform(Vector2(sim.bx, lv.boss.floor) + o, 0, Vector2(1, 0.2))
		draw_circle(Vector2.ZERO, 90, Color(0, 0, 0, 0.25))
		draw_set_transform(Vector2.ZERO)
	_sprite(art("boss_" + frame), at, size, pivot, mod)

func _draw_particle(w: int, at: Vector2, r: float, col: Color, vel: Vector2) -> void:
	if r < 1.0:
		return
	match w:
		1:  # square pixels
			var q := maxf(3.0, floorf(r / 3.0) * 3.0)
			draw_rect(Rect2((at / 3.0).floor() * 3.0, Vector2(q, q)), col)
		2:  # blossom petals
			draw_set_transform(at, vel.angle(), Vector2(1.5, 0.8))
			draw_circle(Vector2.ZERO, r, col)
			draw_set_transform(Vector2.ZERO)
		3:  # crayon strokes
			var d := vel.normalized() * (r * 1.8)
			draw_line(at - d, at + d, Color(col, 0.85), maxf(2.0, r * 0.7))
		4:  # paper scraps with a shadow
			var pts := PackedVector2Array()
			for k in 4:
				pts.append(at + Vector2.from_angle(vel.angle() + k * 1.7) * r * 1.4)
			draw_polygon(Transform2D(0, Vector2(4, 6)) * pts, PackedColorArray([Color(0, 0, 0, 0.3)]))
			draw_polygon(pts, PackedColorArray([col]))
		_:
			draw_circle(at, r + 2.0, Color("140d14"))
			draw_circle(at, r, col)

## The giant rubber sweeping the Clockwork level.
func _draw_eraser(o: Vector2) -> void:
	var x: float = game.sim.eraser + o.x
	if x < -80:
		return
	draw_rect(Rect2(-40, -20, maxf(0.0, x - 440.0), 760), Color("e87a96"))
	draw_texture(art("eraser"), Vector2(x - 480.0 + sin(clock * 7.0) * 6.0, -20.0 + sin(clock * 11.0) * 4.0))

## Glows and drifting things, different for every art style.
func _draw_light() -> void:
	var sim: Sim = game.sim
	var lv := sim.level
	var w: int = lv.world
	var drift: float = 0.0 if game.reduced else clock
	var o := Vector2(-cam, -cam_y)
	match w:
		1:  # violet dust and candle glow
			for m in motes:
				var p := Vector2(fposmod(m.x - cam * (0.3 + m.z * 0.5), 1290.0), fposmod(m.y - drift * (6.0 + 20.0 * m.z), 720.0))
				_add.draw_rect(Rect2((p / 3.0).floor() * 3.0, Vector2(3, 3)), Color(0.75, 0.6, 1.0, 0.25 + 0.4 * m.z))
			for l in _lights(lv, sim):
				var r: float = l[1] * (1.0 + sin(drift * 9.0 + l[0].x) * 0.05)
				_add.draw_texture_rect(glow, Rect2(l[0] + o - Vector2(r, r), Vector2(r, r) * 2), false, Color(1.0, 0.6, 0.35, 0.38))
		2:  # falling petals and warm lantern light
			for i in 40:
				var m: Vector3 = motes[i]
				var p := Vector2(fposmod(m.x - cam * 0.7 - drift * (20.0 + 30.0 * m.z), 1320.0) - 20, fposmod(m.y + drift * (30.0 + 50.0 * m.z), 740.0) - 10)
				_add.draw_set_transform(p, drift * (1.0 + m.z) + i, Vector2(1.6, 0.8))
				_add.draw_circle(Vector2.ZERO, 3.0 + m.z * 3.0, Color(0.95, 0.45, 0.5, 0.5))
			_add.draw_set_transform(Vector2.ZERO)
		0, 4:  # soft light on the things worth collecting
			for l in _lights(lv, sim):
				var r: float = l[1] * 0.8
				_add.draw_texture_rect(glow, Rect2(l[0] + o - Vector2(r, r), Vector2(r, r) * 2), false, Color(1.0, 0.85, 0.5, 0.2))
		3:  # twinkles scribbled around the collectables
			var step := int(drift * 4.0)
			for l in _lights(lv, sim):
				var at: Vector2 = l[0] + o
				for k in 3:
					var d := Vector2.from_angle(k * 2.1 + step * 0.9) * minf(l[1], 70.0) * 0.6
					_add.draw_line(at + d - Vector2(7, 0), at + d + Vector2(7, 0), Color(0.5, 0.35, 0.0, 0.6), 3.0)
					_add.draw_line(at + d - Vector2(0, 7), at + d + Vector2(0, 7), Color(0.5, 0.35, 0.0, 0.6), 3.0)

func _lights(lv: Dictionary, sim: Sim) -> Array:
	var out := []
	for i in lv.pages.size():
		if not game.taken.has("p%d" % i):
			out.append([Vector2(lv.pages[i][0], lv.pages[i][1]), 80.0])
	for i in lv.inks.size():
		if not game.taken.has("i%d" % i):
			out.append([Vector2(lv.inks[i][0], lv.inks[i][1]), 34.0])
	out.append([Vector2(lv.door[0], lv.door[1] - 45), 140.0])
	for i in lv.checkpoints.size():
		if i <= game.check_index:
			out.append([Vector2(lv.checkpoints[i][0], lv.checkpoints[i][1] - 55), 80.0])
	if game.state == "play":
		out.append([Vector2(sim.x, sim.y), 110.0])
	return out

## Grumps, hoppers, chargers, spore pods and moths, each showing what comes next.
func _grove_enemy(sim: Sim, i: int, at: Vector2, face: float) -> void:
	var e: Dictionary = sim.level.enemies[i]
	match e.type:
		"flyer":
			Flipbook.draw_cast(self, "moth", "fly", clock + i * 0.3, at, 0.8, face)
		"spitter":
			var u := sim.act(i, sim.t)
			var state := "idle"
			var since: float = clock + i
			if u > 0.33 and u < 0.6:
				state = "antic"
				since = (u - 0.33) * e.period
			elif u >= 0.6 and u < 0.72:
				state = "spit"
				since = (u - 0.6) * e.period
			Flipbook.draw_cast(self, "pod", state, since, at + Vector2(0, 3), 0.72)
			var spore := sim.spore(i, sim.t)
			if not spore.is_empty():
				var p := Vector2(spore[0], spore[1]) - Vector2(cam, cam_y)
				draw_circle(p, 15.0, Color(0.95, 0.75, 0.35, 0.3))
				draw_circle(p, 10.0, Color("140d14"))
				draw_circle(p, 7.0, Color("e8c04a"))
				draw_circle(p + Vector2(-2, -3), 2.5, Color("fff1b0"))
		"charger":
			var h := fposmod(sim.act(i, sim.t) * 2.0, 1.0)
			var dir := 1.0 if sim.act(i, sim.t) < 0.5 else -1.0
			var state := "idle" if h < 0.25 else ("antic" if h < 0.6 else "charge")
			var since: float = clock if h < 0.25 else (h - (0.25 if h < 0.6 else 0.6)) * e.period * 0.5
			Flipbook.draw_cast(self, "acorn", state, since, at + Vector2(0, 2), 0.76, dir, Color(1.0, 0.72, 0.62))
			if h >= 0.25 and h < 0.6:
				draw_string(preload("res://fonts/w0.woff2"), at + Vector2(-7, -82), "!", HORIZONTAL_ALIGNMENT_LEFT, -1, 40, Color("ffd23a"))
		"hopper":
			var u := fposmod(sim.t / e.period, 1.0)
			var state := "walk"
			var since: float = clock + i * 0.37
			if u > 0.40 and u <= 0.55:
				state = "antic"
				since = (u - 0.40) * e.period
			elif u > 0.55:
				state = "notice"
				since = (u - 0.55) * e.period
			Flipbook.draw_cast(self, "acorn", state, since, at + Vector2(0, 2), 0.66, face, Color(0.82, 0.95, 0.78))
		_:
			Flipbook.draw_cast(self, "acorn", "walk", clock + i * 0.37, at + Vector2(0, 2), 0.68, face)
