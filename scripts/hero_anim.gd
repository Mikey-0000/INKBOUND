class_name HeroAnim
extends RefCounted
## Picks the courier's drawing and simulates his cape. Pure presentation:
## it reads the Sim and never changes it.

const CAPE_NODES := 8
const CAPE := [Color("d8402c"), Color("e0324a"), Color("c8372d"), Color("ee4a3c"), Color("d8432f")]
const LINE := [Color("140d14"), Color("12081a"), Color("181020"), Color("8a1a20"), Color(0.2, 0.05, 0.04, 0.6)]

static var anchors: Dictionary = {}

var frame := "idle0"
var cape := PackedVector2Array()
var clock := 0.0
var land := 1.0      ## seconds since the last landing
var air := 1.0       ## seconds since the last jump
var turn := 1.0      ## seconds since facing flipped
var run_time := 0.0
var run_dist := 0.0
var hurt := 1.0
var dash_age := 0.0
var victory := 0.0
var _face := 1.0

func _init() -> void:
	if anchors.is_empty():
		anchors = JSON.parse_string(FileAccess.get_file_as_string("res://art/anchors.json"))

func reset() -> void:
	cape = PackedVector2Array()
	land = 1.0
	air = 1.0
	turn = 1.0
	hurt = 1.0
	victory = 0.0
	run_time = 0.0

func event(kind: String) -> void:
	match kind:
		"jump", "bounce", "stomp":
			air = 0.0
		"land":
			land = 0.0
		"hurt":
			hurt = 0.0

func update(delta: float, sim: Sim, won: bool, ax: float) -> void:
	clock += delta
	land += delta
	air += delta
	turn += delta
	hurt += delta
	if sim.face != _face:
		_face = sim.face
		if sim.grounded:
			turn = 0.0
	var moving := absf(sim.vx) > 30.0
	run_time = run_time + delta if moving and sim.grounded else 0.0
	run_dist += absf(sim.vx) * delta
	dash_age = dash_age + delta if sim.dash > 0.0 else 0.0
	victory = victory + delta if won else 0.0
	frame = _pick(sim, won, ax, moving)

func _pick(sim: Sim, won: bool, ax: float, moving: bool) -> String:
	if won:
		var k := int(victory * 10.0)
		return "victory%d" % (k if k < 8 else 6 + (k % 2))
	if hurt < 0.3:
		return "hurt%d" % mini(2, int(hurt * 10.0))
	if sim.dash > 0.0:
		return "dash%d" % mini(2, int(dash_age / 0.06))
	if sim.gliding:
		return "glide%d" % (int(clock * 8.0) % 4)
	if sim.wall != 0:
		return "wall%d" % mini(2, int(fposmod(clock * 8.0, 3.0)))
	if not sim.grounded and sim.coyote < 0.05:
		if air < 0.05:
			return "antic0"
		if absf(sim.vy) < 150.0:
			return "apex%d" % (int(clock * 8.0) % 2)
		if sim.vy < 0.0:
			return "jump%d" % mini(2, int((air - 0.05) / 0.08))
		return "fall%d" % (int(clock * 10.0) % 3)
	if land < 0.2 and not (moving and land > 0.07):
		return "land%d" % mini(3, int(land / 0.05))
	if turn < 0.11 and moving:
		return "turn%d" % (0 if turn < 0.055 else 1)
	if moving:
		if ax == 0.0 or signf(ax) != signf(sim.vx):
			return "skid%d" % mini(2, int(fposmod(clock * 14.0, 3.0)))
		if run_time < 0.1:
			return "start%d" % (0 if run_time < 0.05 else 1)
		return "run%d" % (int(run_dist / 19.0) % 12)
	if sim.ride >= 0:
		return "ride%d" % (int(clock * 8.0) % 4)
	if fmod(clock, 3.4) > 3.27:
		return "idle8"
	return "idle%d" % (int(clock * 7.0) % 8)

## Where the cape is tied, in screen space.
func anchor(sim: Sim, world: int) -> Vector2:
	var a: Array = anchors[frame]
	var k := 0.4615 if world == 1 else 0.43
	return Vector2(sim.x + a[0] * k * sim.face, sim.y + (Sim.HH + a[1] * k) * sim.g)

## A verlet ribbon: it trails behind movement, billows and settles under gravity.
func step_cape(delta: float, sim: Sim, world: int) -> void:
	var root := anchor(sim, world)
	if cape.is_empty() or cape[0].distance_to(root) > 140.0:
		cape = PackedVector2Array()
		for i in CAPE_NODES:
			cape.append(root + Vector2(-sim.face * i * 7.0, i * 2.0))
		return
	var link := 7.5
	var wind := Vector2(-sim.vx * 1.5 - sim.face * 260.0, -sim.vy * sim.g * 1.1 + 330.0 * sim.g)
	cape[0] = root
	for i in range(1, CAPE_NODES):
		var flutter := Vector2(0, sin(clock * 16.0 - i * 1.1) * (90.0 + absf(sim.vx) * 0.5) * (float(i) / CAPE_NODES))
		var want := cape[i - 1] + (wind + flutter).normalized() * link
		var p := cape[i].lerp(want, 1.0 - exp(-delta * (30.0 - i * 2.0)))
		var d := p - cape[i - 1]
		cape[i] = cape[i - 1] + d.normalized() * link

func draw_cape(on: CanvasItem, offset: Vector2, world: int) -> void:
	if cape.size() < CAPE_NODES:
		return
	var top := PackedVector2Array()
	var bottom := PackedVector2Array()
	for i in CAPE_NODES:
		var p := cape[i] + offset
		var dir := (cape[mini(i + 1, CAPE_NODES - 1)] - cape[maxi(i - 1, 0)]).normalized()
		var n := dir.orthogonal()
		var w := lerpf(5.0, 13.0, sin(float(i) / CAPE_NODES * PI * 0.8)) if i < CAPE_NODES - 1 else 9.0
		if world == 1:
			p = (p / 3.0).round() * 3.0
		top.append(p + n * w)
		bottom.append(p - n * w)
	# swallow-tail notch at the end
	var tip := cape[CAPE_NODES - 2] + offset
	var shade: Color = CAPE[world].darkened(0.28)
	for i in CAPE_NODES - 1:
		var a := top[i]
		var b := top[i + 1]
		var c := bottom[i + 1]
		var d := bottom[i]
		if i == CAPE_NODES - 2:
			_tri(on, a, b, tip, CAPE[world])
			_tri(on, a, tip, d, CAPE[world])
			_tri(on, d, tip, c, shade)
		else:
			_tri(on, a, b, c, CAPE[world])
			_tri(on, a, c, d, CAPE[world])
			_tri(on, d, (d + a) * 0.5, c, shade)
	var outline := top.duplicate()
	outline.append(tip)
	var back := bottom.duplicate()
	back.reverse()
	outline.append_array(back)
	on.draw_polyline(outline, LINE[world], 3.0 if world != 1 else 3.0, world != 1)

func _tri(on: CanvasItem, a: Vector2, b: Vector2, c: Vector2, col: Color) -> void:
	if absf((b - a).cross(c - a)) > 1.0:
		on.draw_colored_polygon(PackedVector2Array([a, b, c]), col)
