class_name CourierAnim
extends RefCounted
## Chooses which of the courier's drawings to show from what he is really doing:
## speed, acceleration, direction and state. It never changes the game.

const IDLES := ["idle_look", "idle_tap", "idle_stretch", "idle_yawn"]

var anim := "idle"
var time := 0.0
var forced := ""          ## a scripted performance, set by the showcase
var _face := 1.0
var _turn := 9.0
var _land := 9.0
var _jump := 9.0
var _stomp := 9.0
var _bounce := 9.0
var _hurt := 9.0
var _fall_speed := 0.0
var _hard := false
var _recover := false
var _run := 0.0
var _still := 0.0
var _blink := 2.0
var _idle_pick := 0

func reset() -> void:
	anim = "idle"
	time = 0.0
	forced = ""
	_turn = 9.0
	_land = 9.0
	_jump = 9.0
	_stomp = 9.0
	_bounce = 9.0
	_hurt = 9.0
	_run = 0.0
	_still = 0.0
	_recover = false

func event(kind: String) -> void:
	match kind:
		"jump":
			_jump = 0.0
		"stomp":
			_stomp = 0.0
		"bounce":
			_bounce = 0.0
		"land":
			_land = 0.0
			_hard = _fall_speed > 880.0
		"hurt":
			_hurt = 0.0
			_recover = true

func force(name: String) -> void:
	forced = name
	if anim != name and name != "":
		_play(name)

func _play(name: String) -> void:
	anim = name
	time = 0.0

func _length(name: String) -> float:
	return Flipbook.length(Flipbook.courier(), name)

func frame() -> int:
	return Flipbook.index(Flipbook.courier(), anim, time)

func update(delta: float, sim: Sim, won: bool, ax: float) -> void:
	time += delta
	_turn += delta
	_land += delta
	_jump += delta
	_stomp += delta
	_bounce += delta
	_hurt += delta
	if sim.face != _face:
		_face = sim.face
		if sim.grounded:
			_turn = 0.0
	if not sim.grounded:
		_fall_speed = sim.vy
	var speed := absf(sim.vx)
	var moving := speed > 25.0
	_run = _run + delta if speed > 250.0 and sim.grounded else (_run if not sim.grounded else 0.0)
	_still = _still + delta if not moving and sim.grounded else 0.0
	var want := forced if forced != "" else _pick(sim, won, ax, moving, speed)
	if want != anim:
		_play(want)

func _pick(sim: Sim, won: bool, ax: float, moving: bool, speed: float) -> String:
	if won:
		return "celebrate"
	if _hurt < _length("hurt"):
		return "hurt"
	if sim.dash > 0.0:
		return "dash"
	if sim.gliding:
		return "glide"
	if sim.wall != 0:
		return "wall"
	if not sim.grounded and sim.coyote < 0.05:
		if _stomp < 0.45:
			return "stomp"
		if _bounce < 0.55:
			return "bounce"
		if _jump < 0.09:
			return "antic"
		if absf(sim.vy) < 170.0:
			return "apex"
		return "ascent" if sim.vy < 0.0 else "fall"
	if _recover and not moving and sim.grounded:
		if anim != "recover":
			return "recover"
		if time < _length("recover"):
			return "recover"
	if _recover and (moving or anim == "recover"):
		_recover = false
	var impact := "land_hard" if _hard else "land"
	if _land < (_length(impact) if not moving else 0.1):
		return impact
	if moving:
		if _turn < _length("turn") * 0.7:
			return "turn"
		if (ax == 0.0 or signf(ax) != signf(sim.vx)) and speed > 90.0:
			return "skid"
		if speed < 170.0:
			return "walk" if anim != "idle" else "start"
		if (anim == "idle" or anim == "start") and time < _length("start"):
			return "start"
		return "sprint" if _run > 2.2 else "run"
	if sim.ride >= 0:
		return "ride"
	if _turn < _length("turn"):
		return "turn"
	return _idle()

## Standing still, he finds things to do.
func _idle() -> String:
	if anim in IDLES:
		var long := _length(anim) * (3.0 if anim == "idle_tap" else 1.0)
		return anim if time < long else "idle"
	if anim == "idle_blink":
		return anim if time < _length(anim) else "idle"
	if anim != "idle":
		_blink = 1.6
		return "idle"
	if _still > 3.5 and time > 2.2:
		_idle_pick = (_idle_pick + 1) % IDLES.size()
		return IDLES[_idle_pick]
	if time > _blink:
		_blink = randf_range(1.8, 3.6)
		return "idle_blink"
	return "idle"
