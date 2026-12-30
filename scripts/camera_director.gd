class_name CameraDirector
extends RefCounted
## Frames the action: follow with look-ahead, keyframed intros and reveals,
## and a little impact movement. It only moves the picture, never the game.

const VIEW := Vector2(1280, 720)

var x := 0.0                 ## left edge of the scrolled world
var y := 0.0                 ## top edge; only tall levels scroll down
var zoom := 1.0
var focus := VIEW / 2.0      ## screen point the zoom is centred on
var shake := 0.0
var punch := 0.0
var _look := 0.0
var _still := 0.0
var _shot: Array = []        ## keyframes: [time, world_x, screen_y, zoom]
var _shot_t := 0.0

func cinematic() -> bool:
	return not _shot.is_empty()

func skip() -> void:
	_shot = []

## Keyframes of [time, level x to look at, screen height to look at, zoom].
func play(keys: Array) -> void:
	_shot = keys
	_shot_t = 0.0

func snap(sim: Sim) -> void:
	_look = sim.face * 70.0
	x = _follow_x(sim)
	y = _follow_y(sim)
	zoom = 1.0
	focus = VIEW / 2.0
	_shot = []

func _max_x(sim: Sim) -> float:
	return float(sim.level.width) - VIEW.x

func _follow_x(sim: Sim) -> float:
	var lv := sim.level
	if lv.has("boss") and sim.x > lv.boss.arena + 60.0 and (sim.bmode != "wait" or sim.bhp <= 0):
		return lv.boss.arena
	return clampf(sim.x - 560.0 + _look, 0.0, _max_x(sim))

func _max_y(sim: Sim) -> float:
	return float(sim.level.get("height", 720)) - VIEW.y

## Keep him a little below centre, so there is room to see the next climb.
func _follow_y(sim: Sim) -> float:
	return clampf(sim.y - 440.0, 0.0, _max_y(sim))

func update(delta: float, sim: Sim, won: bool, calm: bool) -> void:
	shake = move_toward(shake, 0.0, delta * 30.0)
	punch = move_toward(punch, 0.0, delta * 0.35)
	_still = _still + delta if absf(sim.vx) < 20.0 and sim.grounded else 0.0
	_look = lerpf(_look, sim.face * 70.0 + sim.vx * 0.28, 1.0 - exp(-2.6 * delta))
	var want_zoom := 1.0
	var want_focus := VIEW / 2.0
	var target := _follow_x(sim)
	var hero := Vector2(sim.x - x, sim.y - y)
	if not _shot.is_empty():
		_shot_t += delta
		var i := 0
		while i < _shot.size() - 1 and _shot_t > _shot[i + 1][0]:
			i += 1
		var a: Array = _shot[i]
		var b: Array = _shot[mini(i + 1, _shot.size() - 1)]
		var u := 0.0 if b[0] == a[0] else clampf((_shot_t - a[0]) / (b[0] - a[0]), 0.0, 1.0)
		u = u * u * (3.0 - 2.0 * u)
		var wx := lerpf(a[1], b[1], u)
		x = clampf(wx - 640.0, 0.0, _max_x(sim))
		zoom = lerpf(a[3], b[3], u)
		var wy := lerpf(a[2], b[2], u)
		y = clampf(wy - 360.0, 0.0, _max_y(sim))
		focus = Vector2(wx - x, wy - y)
		if _shot_t >= _shot.back()[0]:
			_shot = []
		return
	if won:
		want_zoom = 1.55
		want_focus = hero + Vector2(0, -30)
	elif sim.boss_active() and sim.bmode == "intro":
		# close on the boss as he arrives, then pull back to the whole arena
		if sim.btime < 1.2:
			want_zoom = 1.2
			want_focus = sim.boss_rect().get_center() - Vector2(x, y)
	elif sim.bmode == "hit":
		want_zoom = 1.08
		want_focus = sim.boss_rect().get_center() - Vector2(x, y)
	elif _still > 2.0 and not sim.boss_active():
		want_zoom = 1.09   # lean in while the courier catches his breath
		want_focus = hero
	if calm:
		want_zoom = 1.0
	var k := 1.0 - exp(-(5.0 if want_zoom > zoom else 3.0) * delta)
	zoom = lerpf(zoom, want_zoom, k)
	focus = focus.lerp(want_focus, 1.0 - exp(-5.0 * delta))
	x = lerpf(x, target, 1.0 - exp(-7.0 * delta))
	# vertical: follow quickly on the ground, lag a little in mid-jump
	var up := _follow_y(sim)
	y = lerpf(y, up, 1.0 - exp(-(7.0 if sim.grounded or absf(up - y) > 200.0 else 3.0) * delta))

## Puts the zoom and punch on a canvas item without ever showing past the edges.
func apply(on: Node2D) -> void:
	var z := zoom + punch
	var half := VIEW / (2.0 * z)
	var c := Vector2(clampf(focus.x, half.x, VIEW.x - half.x), clampf(focus.y, half.y, VIEW.y - half.y))
	on.scale = Vector2.ONE * z
	on.position = VIEW / 2.0 - c * z
