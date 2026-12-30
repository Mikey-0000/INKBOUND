class_name Sim
extends RefCounted
## Deterministic game rules. The game renders it and the test solver searches it.

const DT := 1.0 / 60.0
const HW := 16.0
const HH := 28.0
const RUN := 340.0
const ACCEL := 2600.0
const DECEL := 3200.0
const GRAVITY := 1800.0
const JUMP := 720.0
const BOUNCE := 1050.0
const DASH_SPEED := 900.0
const DASH_TIME := 0.18
const GLIDE_FALL := 130.0

var level: Dictionary
var solids: Array[Rect2] = []
var hazards: Array[Rect2] = []

# mutable state
var t := 0.0
var x := 0.0
var y := 0.0
var vx := 0.0
var vy := 0.0          ## positive = in the direction of gravity
var g := 1.0
var face := 1.0
var grounded := false
var ride := -1
var coyote := 0.0
var buffer := 0.0
var held := false
var dash := 0.0
var dash_ready := true
var flip_ready := true
var wall := 0
var lock := 0.0
var invuln := 0.0
var gliding := false
var dead_mask := 0
var eraser := -100000.0
var chase_wait := 0.0
var events: Array[String] = []

const STATE := ["t", "x", "y", "vx", "vy", "g", "face", "grounded", "ride", "coyote", "buffer", "held", "dash", "dash_ready", "flip_ready", "wall", "lock", "invuln", "gliding", "dead_mask", "eraser", "chase_wait"]

func load_level(data: Dictionary) -> void:
	level = data
	solids.clear()
	hazards.clear()
	for r in data.solids:
		solids.append(Rect2(r[0], r[1], r[2], r[3]))
	for r in data.hazards:
		hazards.append(Rect2(r[0], r[1], r[2], r[3]))
	t = 0.0
	dead_mask = 0
	spawn(Vector2(data.spawn[0], data.spawn[1]))

## Place the player with feet at `at`.
func spawn(at: Vector2) -> void:
	x = at.x
	y = at.y - HH
	vx = 0.0
	vy = 0.0
	g = 1.0
	face = 1.0
	grounded = true
	ride = -1
	coyote = 0.0
	buffer = 0.0
	dash = 0.0
	dash_ready = true
	flip_ready = true
	wall = 0
	lock = 0.0
	invuln = 1.0
	gliding = false
	if level.has("chase"):
		eraser = at.x - 700.0
		chase_wait = 1.5

func save_state() -> Array:
	var a := []
	for k in STATE:
		a.append(get(k))
	return a

func load_state(a: Array) -> void:
	for i in STATE.size():
		set(STATE[i], a[i])

func body() -> Rect2:
	return Rect2(x - HW, y - HH, HW * 2, HH * 2)

func mover_rect(i: int, at: float) -> Rect2:
	var m: Dictionary = level.movers[i]
	var u: float = at / m.period + m.phase
	var p: Vector2
	if m.path == "circle":
		p = Vector2(m.a[0], m.a[1]) + Vector2.from_angle(u * TAU) * m.r
	else:
		p = Vector2(m.a[0], m.a[1]).lerp(Vector2(m.b[0], m.b[1]), 0.5 - 0.5 * cos(u * TAU))
	return Rect2(p.x - m.w / 2.0, p.y, m.w, 26)

func enemy_pos(i: int, at: float) -> Vector2:
	var e: Dictionary = level.enemies[i]
	var span: float = e.range * 2.0
	var d: float = fposmod(at * e.speed, span * 2.0) if span > 0.0 else 0.0
	var off: float = (d if d < span else span * 2.0 - d) - e.range
	var bob: float = sin(at * 3.0 + i) * 26.0 if e.type == "flyer" else 0.0
	return Vector2(e.x + off, e.y + bob)

func enemy_facing(i: int, at: float) -> float:
	return 1.0 if enemy_pos(i, at + 0.05).x >= enemy_pos(i, at).x else -1.0

func enemy_rect(i: int, at: float) -> Rect2:
	var p := enemy_pos(i, at)
	if level.enemies[i].type == "flyer":
		return Rect2(p.x - 24, p.y - 18, 48, 36)
	return Rect2(p.x - 25, p.y - 40, 50, 40)

func _touch_wall(dir: int) -> bool:
	var probe := Rect2(x + dir * HW - (0.0 if dir > 0 else 3.0), y - HH + 6, 3, HH * 2 - 12)
	for s in solids:
		if s.size.y > 90 and s.intersects(probe):
			return true
	return false

## Advance one frame. Returns "" or how the player died ("fall", "hurt").
func step(ax: float, jump: bool, do_dash: bool, do_flip: bool) -> String:
	events.clear()
	var ab: Dictionary = level.abilities
	t += DT
	if ride >= 0:
		var now := mover_rect(ride, t)
		var was := mover_rect(ride, t - DT)
		x += now.position.x - was.position.x
		y += now.position.y - was.position.y
	var pressed := jump and not held
	var released := held and not jump
	held = jump
	lock -= DT
	invuln -= DT
	buffer -= DT
	if pressed:
		buffer = 0.12
	if lock > 0.0:
		ax = 0.0
	elif ax != 0.0:
		face = signf(ax)
	if grounded:
		coyote = 0.10
		dash_ready = true
		flip_ready = true
	else:
		coyote -= DT
	wall = 0
	if ab.get("walljump", false) and not grounded:
		if ax > 0.0 and _touch_wall(1):
			wall = 1
		elif ax < 0.0 and _touch_wall(-1):
			wall = -1
	if do_flip and ab.get("flip", false) and flip_ready:
		g = -g
		vy = 80.0
		flip_ready = grounded
		grounded = false
		coyote = 0.0
		ride = -1
		events.append("flip")
	if do_dash and ab.get("dash", false) and dash_ready and dash <= 0.0:
		dash = DASH_TIME
		dash_ready = false
		events.append("dash")
	gliding = false
	if dash > 0.0:
		dash -= DT
		vx = face * DASH_SPEED
		vy = 0.0
		if dash <= 0.0:
			vx = face * RUN
	else:
		if lock <= 0.0:
			vx = move_toward(vx, ax * RUN, (ACCEL if ax != 0.0 else DECEL) * DT)
		vy = minf(vy + GRAVITY * (1.25 if vy > 0.0 else 1.0) * DT, 1100.0)
		if buffer > 0.0 and coyote > 0.0:
			vy = -JUMP
			buffer = 0.0
			coyote = 0.0
			ride = -1
			events.append("jump")
		elif pressed and wall != 0:
			vy = -JUMP * 0.97
			vx = -wall * 380.0
			face = -wall
			lock = 0.14
			buffer = 0.0
			dash_ready = true
			events.append("jump")
		if released and vy < -200.0:
			vy *= 0.5
		if wall != 0 and vy > 170.0:
			vy = 170.0
		if ab.get("glide", false) and jump and vy > GLIDE_FALL and not grounded:
			vy = GLIDE_FALL
			gliding = true
	# horizontal
	x += vx * DT
	x = maxf(x, HW)
	for s in solids:
		if s.intersects(body()):
			if vx > 0.0:
				x = s.position.x - HW
			else:
				x = s.end.x + HW
			vx = 0.0
	# vertical
	var was_grounded := grounded
	var prev_bottom := y + HH
	var dy := vy * DT * g
	y += dy
	grounded = false
	for s in solids:
		if s.intersects(body()):
			if dy > 0.0:
				y = s.position.y - HH
			else:
				y = s.end.y + HH
			if dy * g > 0.0:
				grounded = true
			vy = 0.0
	ride = -1
	if g > 0.0 and vy >= 0.0:
		for i in level.movers.size():
			var r := mover_rect(i, t)
			var before := mover_rect(i, t - DT).position.y
			if x + HW > r.position.x and x - HW < r.end.x and prev_bottom <= before + 4.0 and y + HH >= r.position.y:
				y = r.position.y - HH
				vy = 0.0
				grounded = true
				ride = i
	for b in level.bouncers:
		if vy > 0.0 and g > 0.0 and absf(x - b[0]) < 56.0 and y + HH >= b[1] - 46.0 and prev_bottom <= b[1] - 30.0:
			y = b[1] - 46.0 - HH
			vy = -BOUNCE
			grounded = false
			dash_ready = true
			held = false
			events.append("bounce")
	if grounded and not was_grounded:
		events.append("land")
	# dangers
	if y > 820.0 or y < -110.0:
		return "fall"
	var me := body().grow(-3)
	for h in hazards:
		if h.intersects(me):
			return "fall"
	for i in level.enemies.size():
		if dead_mask & (1 << i):
			continue
		var r := enemy_rect(i, t)
		if not r.intersects(me):
			continue
		var feet := y + HH * g
		var from_above := vy > 0.0 and (feet < r.get_center().y + 8.0 if g > 0.0 else feet > r.get_center().y - 8.0)
		if dash > 0.0 or from_above:
			dead_mask |= 1 << i
			if dash <= 0.0:
				vy = -560.0
				dash_ready = true
				grounded = false
				held = false
			events.append("stomp")
		elif invuln <= 0.0:
			invuln = 1.2
			vx = -face * 320.0
			vy = -380.0
			lock = 0.18
			grounded = false
			events.append("hurt")
	if level.has("chase"):
		chase_wait -= DT
		if chase_wait <= 0.0:
			eraser = maxf(eraser + level.chase.speed * DT, x - 900.0)
		if x < eraser:
			return "fall"
	return ""
