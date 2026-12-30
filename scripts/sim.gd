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
const APEX := 110.0          ## slower gravity at the top of a held jump
const ARENA := 1280.0
const CEILING := 70.0
const STROKE_W := 62.0       ## half the length of a drawn ledge
const STROKE_TIME := 1.8     ## how long the ink stays wet enough to stand on
const INK_MAX := 3

var level: Dictionary
var rules: Difficulty          ## only Chapter One reads these; other chapters play as written
static var _plain := Difficulty.new()   # the defaults are Adventure
var switches := 0              ## bit per paint lantern that has been lit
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
var ink := 0                  ## strokes the courier can still draw
var strokes: Array = []       ## [x, y, gone_at, gravity]
var events: Array[String] = []
# boss
var bhp := 0
var bx := 0.0
var by := 0.0          ## bottom edge of the boss
var bvy := 0.0
var bmode := "wait"    ## wait, intro, aim, leap, hover, swoop, open, rise, move, charge, slam, hit, dead
var btime := 0.0
var bn := 0
var bsurf := 1.0       ## 1 floor, -1 ceiling
var bsx := 0.0
var bsy := 0.0
var shots: Array = []  ## [x, y, vx, vy, kind]; kind 0 = floor shockwave, 1 = thrown thing

const STATE := ["t", "x", "y", "vx", "vy", "g", "face", "grounded", "ride", "coyote", "buffer", "held", "dash", "dash_ready", "flip_ready", "wall", "lock", "invuln", "gliding", "dead_mask", "eraser", "chase_wait", "bhp", "bx", "by", "bvy", "bmode", "btime", "bn", "bsurf", "bsx", "bsy", "shots", "switches", "ink", "strokes"]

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
	switches = 0
	ink = 0
	bhp = int(data.boss.hp) if data.has("boss") else 0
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
	strokes = []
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
	if level.has("boss") and bhp > 0:
		_reset_boss()

## The difficulty that applies here.
func rule() -> Difficulty:
	if rules != null and level.has("grove"):
		return rules
	return _plain

func save_state() -> Array:
	var a := []
	for k in STATE:
		a.append(get(k).duplicate(true) if k in ["shots", "strokes"] else get(k))
	return a

func load_state(a: Array) -> void:
	for i in STATE.size():
		set(STATE[i], a[i].duplicate(true) if STATE[i] in ["shots", "strokes"] else a[i])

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

func ledge_on(l: Dictionary, at: float) -> bool:
	if l.has("sw") and not switches & (1 << int(l.sw)):
		return false
	if l.has("cycle"):
		return fposmod(at / l.cycle[0] + l.cycle[2], 1.0) < l.cycle[1]
	return true

func ledge_height(p: Array, at_x: float) -> float:
	for i in range(1, p.size()):
		if at_x <= p[i][0] or i == p.size() - 1:
			return lerpf(p[i - 1][1], p[i][1], clampf((at_x - p[i - 1][0]) / (p[i][0] - p[i - 1][0]), 0.0, 1.0))
	return p[0][1]

## Where a charger or spitter is in its repeating act, 0..1.
func act(i: int, at: float) -> float:
	var e: Dictionary = level.enemies[i]
	return fposmod(at / e.period + e.get("phase", 0.0), 1.0)

## The spore a spitter has in the air, or an empty array.
func spore(i: int, at: float) -> Array:
	var e: Dictionary = level.enemies[i]
	var since: float = (act(i, at) - 0.6) * e.period
	if since < 0.0 or since > 1.15:
		return []
	return [e.x + e.aim * (18.0 + 210.0 * since), e.y - 40.0 - 330.0 * since + 380.0 * since * since]

func enemy_pos(i: int, at: float) -> Vector2:
	var e: Dictionary = level.enemies[i]
	if e.type == "spitter":
		return Vector2(e.x, e.y)
	if e.type == "charger":   # waits, winds up, lunges to the other end
		var u := act(i, at) * 2.0
		var back := u >= 1.0
		var k := smoothstep(0.6, 1.0, fposmod(u, 1.0))
		return Vector2(e.x + lerpf(-e.range, e.range, 1.0 - k if back else k), e.y)
	var span: float = e.range * 2.0
	var d: float = fposmod(at * e.speed, span * 2.0) if span > 0.0 else 0.0
	var off: float = (d if d < span else span * 2.0 - d) - e.range
	var bob: float = sin(at * 3.0 + i) * 26.0 if e.type == "flyer" else 0.0
	if e.type == "hopper":
		var u := fposmod(at / e.period, 1.0)
		if u > 0.55:
			bob = -sin((u - 0.55) / 0.45 * PI) * 96.0
	return Vector2(e.x + off, e.y + bob)

func enemy_facing(i: int, at: float) -> float:
	return 1.0 if enemy_pos(i, at + 0.05).x >= enemy_pos(i, at).x else -1.0

func enemy_rect(i: int, at: float) -> Rect2:
	var p := enemy_pos(i, at)
	if level.enemies[i].type == "spitter":
		return Rect2(p.x - 22, p.y - 46, 44, 46)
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
func step(ax: float, jump: bool, do_dash: bool, do_flip: bool, do_ink := false) -> String:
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
		buffer = rule().buffer
	if lock > 0.0:
		ax = 0.0
	elif ax != 0.0:
		face = signf(ax)
	if grounded:
		coyote = rule().coyote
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
	# draw a ledge under the feet in mid-air
	if do_ink and ink > 0 and not grounded and dash <= 0.0:
		ink -= 1
		strokes.append([x, y + HH * g + 5.0 * g, t + STROKE_TIME, g])
		vy = minf(vy, 60.0)
		events.append("ink")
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
		var grav := GRAVITY * (1.25 if vy > 0.0 else 1.0)
		if jump and absf(vy) < APEX:
			grav *= 0.6
		vy = minf(vy + grav * DT, 1100.0)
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
	var prev_feet := y + HH * g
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
	if level.has("ledges") and g > 0.0 and vy >= 0.0:
		# one-way boughs and slopes: feet find the highest surface they have crossed
		var snap := 12.0 if was_grounded else 0.0
		var grace := HW * 0.5 + rule().ledge_grace
		var best := 1e9
		for l: Dictionary in level.ledges:
			var p: Array = l.p
			if x + grace < p[0][0] or x - grace > p[-1][0] or not ledge_on(l, t):
				continue
			var sy := ledge_height(p, x)
			if prev_bottom <= ledge_height(p, x - vx * DT) + 7.0 and y + HH >= sy - snap:
				best = minf(best, sy)
		if best < 1e9:
			y = best - HH
			vy = 0.0
			grounded = true
	if g > 0.0 and vy >= 0.0:
		for i in level.movers.size():
			var r := mover_rect(i, t)
			var before := mover_rect(i, t - DT).position.y
			if x + HW > r.position.x and x - HW < r.end.x and prev_bottom <= before + 4.0 and y + HH >= r.position.y:
				y = r.position.y - HH
				vy = 0.0
				grounded = true
				ride = i
	if not strokes.is_empty():
		strokes = strokes.filter(func(s): return s[2] > t)
		for s: Array in strokes:
			if s[3] != g or vy < 0.0 or absf(x - s[0]) > STROKE_W + HW:
				continue
			# one-way, from whichever side gravity makes "above"
			if (prev_feet - s[1]) * g <= 1.0 and (y + HH * g - s[1]) * g >= 0.0:
				y = s[1] - HH * g
				vy = 0.0
				grounded = true
				ride = -1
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
	if y > float(level.get("height", 720)) + 100.0 or y < -110.0:
		return "fall"
	var me := body().grow(-3)
	for s: Array in level.get("switches", []):
		if not switches & (1 << int(s[2])) and Vector2(x - s[0], y - s[1]).length() < 46.0:
			switches |= 1 << int(s[2])
			events.append("switch")
	for i in level.enemies.size():
		if level.enemies[i].type == "spitter" and not dead_mask & (1 << i) and invuln <= 0.0:
			var at := spore(i, t)
			if at and Rect2(at[0] - 10, at[1] - 10, 20, 20).intersects(me):
				_hurt()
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
	if level.has("boss"):
		_step_boss()
	if level.has("chase") and not (level.has("boss") and x > level.boss.arena - 250.0):
		chase_wait -= DT
		if chase_wait <= 0.0:
			eraser = maxf(eraser + level.chase.speed * DT, x - 900.0)
		if x < eraser:
			return "fall"
	return ""

# ---------------------------------------------------------------- bosses

func boss_max() -> int:
	return int(level.boss.hp)

func boss_active() -> bool:
	return level.has("boss") and bhp > 0 and bmode != "wait"

func boss_size() -> Vector2:
	match int(level.boss.type):
		0: return Vector2(170, 95) if bmode == "open" else Vector2(160, 150)
		1: return Vector2(150, 100)
		2: return Vector2(130, 170)
		3: return Vector2(150, 92)
		_: return Vector2(190, 110) if bmode == "open" else Vector2(180, 150)

func boss_rect() -> Rect2:
	var s := boss_size()
	return Rect2(bx - s.x / 2.0, by - s.y, s.x, s.y)

func _reset_boss() -> void:
	var a: float = level.boss.arena
	var fy: float = level.boss.floor
	bhp = boss_max()
	bx = a + 980.0
	by = fy - [0.0, 300.0, 110.0, 0.0, 250.0][int(level.boss.type)]
	bvy = 0.0
	bmode = "wait"
	btime = 0.0
	bn = 0
	bsurf = 1.0
	bsx = bx
	bsy = by
	shots = []

func _mode(m: String) -> void:
	bmode = m
	btime = 0.0
	bsx = bx
	bsy = by

func _far_side() -> float:
	var a: float = level.boss.arena
	return a + (220.0 if bx > a + ARENA / 2.0 else 1060.0)

func _waves(speed := 340.0) -> void:
	shots.append([bx - 90.0, level.boss.floor, -speed, 0.0, 0])
	shots.append([bx + 90.0, level.boss.floor, speed, 0.0, 0])
	events.append("slam")

## True once per attack, when btime passes `at`.
func _beat(at: float, rate: float) -> bool:
	return btime >= at and btime - DT * rate < at

func _throw(from: Vector2, speed: float) -> void:
	var v := (Vector2(x, y) - from).normalized() * speed
	shots.append([from.x, from.y, v.x, v.y, 1])
	events.append("spit")

func _step_boss() -> void:
	var a: float = level.boss.arena
	var fy: float = level.boss.floor
	var type := int(level.boss.type)
	if bhp <= 0:
		shots = []
		return
	if bmode == "wait":
		if x > a + 110.0:
			_mode("intro")
			events.append("boss_start")
		return
	x = clampf(x, a + HW, a + ARENA - HW)
	var rate := 1.0 if bmode in ["intro", "hit"] else 1.0 + (boss_max() - bhp) * 0.16
	btime += DT * rate
	var near := clampf(x, a + 120.0, a + 1160.0)
	if bmode == "intro":
		if btime >= 1.8:
			_mode(["aim", "hover", "hover", "charge", "hover"][type])
	elif bmode == "hit":
		if btime >= 0.9:
			_mode(["aim", "rise", "move", "leap", "rise"][type])
	else:
		match type:
			0:  # giant acorn: leaps, slams, gets dizzy
				var r := rule()
				if bmode == "aim" and r.boss_echo and bn > 0 and _beat(0.34, rate):
					_waves(r.boss_wave * 0.8)
				if bmode == "aim" and btime >= 0.7:
					_mode("leap")
					bvy = near   # landing spot
				elif bmode == "leap":
					var u := minf(btime / 1.0, 1.0)
					bx = lerpf(bsx, bvy, u)
					by = fy - sin(u * PI) * 300.0
					if u >= 1.0:
						by = fy
						_waves(r.boss_wave)
						for k in r.boss_acorns:     # knocked loose from the roots above
							shots.append([a + 140.0 + fposmod(bx - a + 260.0 + k * 370.0, 1000.0), -40.0 - k * 130.0, 0.0, 330.0, 1])
						bn += 1
						_mode("open" if bn % r.boss_leaps == 0 else "aim")
				elif bmode == "open" and btime >= r.boss_dizzy:
					_mode("aim")
			1:  # tome: rains pages, swoops, rests on the floor
				if bmode == "hover":
					bx = move_toward(bx, near, 220.0 * DT)
					for at in [0.5, 1.0, 1.5]:
						if _beat(at, rate):
							shots.append([bx, by, 0.0, 300.0, 1])
							events.append("spit")
					if btime >= 2.0:
						_mode("swoop")
						bvy = _far_side()
				elif bmode == "swoop":
					var u := minf(btime / 1.5, 1.0)
					bx = lerpf(bsx, bvy, u)
					by = lerpf(bsy, fy, sin(u * PI / 2.0))
					if u >= 1.0:
						_mode("open")
				elif bmode == "open" and btime >= 1.7:
					_mode("rise")
				elif bmode == "rise":
					by = lerpf(bsy, fy - 300.0, minf(btime / 0.8, 1.0))
					if btime >= 0.8:
						_mode("hover")
			2:  # lantern: spits fire, then tires and sinks
				if bmode == "hover":
					by = fy - 110.0 + sin(btime * 4.0) * 24.0
					for at in [0.5, 0.95, 1.4]:
						if _beat(at, rate):
							_throw(Vector2(bx, by - 80.0), 310.0)
					if btime >= 2.0:
						_mode("open")
				elif bmode == "open":
					by = move_toward(by, fy, 260.0 * DT)
					if btime >= 2.4:
						_mode("move")
						bvy = _far_side()
				elif bmode == "move":
					if bsx == bx and btime <= DT * rate * 1.5:
						bvy = _far_side()
					var u := minf(btime / 0.9, 1.0)
					bx = lerpf(bsx, bvy, u)
					by = lerpf(bsy, fy - 110.0, u) - sin(u * PI) * 150.0
					if u >= 1.0:
						_mode("hover")
			3:  # scribble: charges along floor or ceiling, rests, swaps
				var home: float = fy if bsurf > 0.0 else CEILING + boss_size().y
				if bmode == "charge":
					if btime <= DT * rate * 1.5:
						bvy = _far_side()
					by = home
					bx = move_toward(bx, bvy, 430.0 * rate * DT)
					if absf(bx - bvy) < 1.0:
						_mode("open")
				elif bmode == "open" and btime >= 2.0:
					bsurf = -bsurf
					_mode("leap")
				elif bmode == "leap":
					var u := minf(btime / 1.0, 1.0)
					var to: float = fy if bsurf > 0.0 else CEILING + boss_size().y
					by = lerpf(bsy, to, u)
					if _beat(0.45, rate):
						_throw(Vector2(bx, by - 46.0), 260.0)
					if u >= 1.0:
						by = to
						_mode("charge")
			_:  # the great eraser: hunts, slams, sticks
				if bmode == "hover":
					bx = move_toward(bx, near, 380.0 * rate * DT)
					if btime >= 1.5:
						bvy = 0.0
						_mode("slam")
				elif bmode == "slam":
					bvy += 3600.0 * DT
					by = minf(by + bvy * DT, fy)
					if by >= fy:
						_waves()
						_mode("open")
				elif bmode == "open" and btime >= 1.7:
					_mode("rise")
				elif bmode == "rise":
					by = lerpf(bsy, fy - 250.0, minf(btime / 0.8, 1.0))
					if btime >= 0.8:
						_mode("hover")
	_boss_contact(type)
	_step_shots(a)

func _boss_contact(type: int) -> void:
	if bmode == "intro":
		return
	var me := body().grow(-3)
	var r := boss_rect()
	if not r.intersects(me):
		return
	var open := bmode == "open"
	var feet := y + HH * g
	var from_above := vy > 0.0 and (feet < r.get_center().y if g > 0.0 else feet > r.get_center().y)
	if dash > 0.0:
		if type == 2 and open:
			dash = 0.0
			vx = -face * 330.0
			vy = -420.0
			lock = 0.2
			_hit_boss()
	elif from_above:
		vy = -720.0
		grounded = false
		held = false
		dash_ready = true
		flip_ready = true
		if bmode != "hit" and (open or (type == 1 and bmode in ["hover", "swoop"])):
			_hit_boss()
		else:
			events.append("bounce")
	elif not bmode in ["hit", "open"]:
		_hurt()

func _hit_boss() -> void:
	bhp -= 1
	dash_ready = true
	shots = []
	invuln = maxf(invuln, 0.8)
	if bhp <= 0:
		_mode("dead")
		events.append("boss_down")
	else:
		_mode("hit")
		events.append("boss_hit")

func _hurt() -> void:
	if invuln > 0.0:
		return
	invuln = 1.2
	vx = -face * 320.0
	vy = -380.0
	lock = 0.18
	grounded = false
	events.append("hurt")

func _step_shots(a: float) -> void:
	var me := body().grow(-3)
	var keep := []
	for s in shots:
		s[0] += s[2] * DT
		s[1] += s[3] * DT
		var hit: Rect2 = Rect2(s[0] - 17, s[1] - 34, 34, 34) if s[4] == 0 else Rect2(s[0] - 11, s[1] - 11, 22, 22)
		if bhp > 0 and hit.intersects(me) and dash <= 0.0:
			_hurt()
			continue
		if s[0] > a - 40.0 and s[0] < a + ARENA + 40.0 and s[1] > -440.0 and s[1] < level.boss.floor + 4.0:
			keep.append(s)
	shots = keep
