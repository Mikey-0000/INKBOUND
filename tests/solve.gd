extends SceneTree
## Searches the real Sim for a damage-free route through every level:
## every checkpoint, colour page and the exit door.

const FRAMES := 8
const LIMIT := 60000

func _init() -> void:
	var only := OS.get_cmdline_user_args()
	var fails := 0
	var jobs := []      # [label, level id, difficulty]
	for d in 4:
		jobs.append(["grove_%d" % d, "grove_%d" % d, d])
		jobs.append(["gate_%d" % d, "gate", d])
	for w in range(1, 5):
		jobs.append(["w%d" % w, "w%d" % w, 1])
	for job: Array in jobs:
		if only.size() and not job[0] in only:
			continue
		var w: String = job[0]
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://levels/%s.json" % job[1]))
		var sim := Sim.new()
		sim.rules = load("res://difficulty/%d.tres" % job[2])
		sim.load_level(data)
		var goals := []
		if data.has("route"):
			for p in data.route:
				goals.append([Vector2(p[0], p[1]), "waypoint"])
			if data.seal:
				pass      # the seal is an optional mastery extra, searched separately
		else:
			for p in data.pages:
				goals.append([Vector2(p[0], p[1]), "page"])
			goals.sort_custom(func(a, b): return a[0].x < b[0].x)
		if data.has("boss"):
			goals.append([Vector2(data.boss.arena + 60, data.boss.floor - Sim.HH), "arena"])
		var ok := true
		var started := Time.get_ticks_msec()
		for goal in goals:
			var best := search(sim, goal[0], false)
			if best.is_empty():
				print("FAIL %s: cannot reach %s at %s (got as far as %s)" % [w, goal[1], goal[0], reached])
				ok = false
				fails += 1
				break
			sim.load_state(best)
			if OS.has_environment("TRACE"):
				print("  %s reached %s at t=%.1f" % [w, goal[0], sim.t])
		if ok and data.get("seal", []):
			var side := Sim.new()
			side.rules = sim.rules
			side.load_level(data)
			side.switches = 2
			var from := Vector2(1675, 940) if data.seal[0] < 2500 else Vector2(3150, 736)
			side.spawn(from)
			if search(side, Vector2(data.seal[0], data.seal[1]), false).is_empty():
				print("FAIL %s: mastery seal unreachable (got as far as %s)" % [w, reached])
				fails += 1
		while ok and sim.bhp > 0:
			var before := sim.t
			var n := sim.bhp
			var best := fight(sim)
			if best.is_empty():
				print("FAIL %s: cannot land hit on boss with %d hp left" % [w, n])
				ok = false
				fails += 1
			else:
				sim.load_state(best)
				print("  %s boss hit %d after %.1fs" % [w, sim.boss_max() - sim.bhp, sim.t - before])
		if ok and search(sim, Vector2(data.door[0], data.door[1] - 40), true).is_empty():
			print("FAIL %s: cannot reach door" % w)
			ok = false
			fails += 1
		if ok:
			print("PASS %s %s: all pages and door reachable, %.1fs of play, searched in %.1fs" % [w, data.name, sim.t, (Time.get_ticks_msec() - started) / 1000.0])
	print("FAILURES: %d" % fails)
	quit(1 if fails else 0)

var reached := Vector2.ZERO

## Best-first search for a damage-free way to take one point off the boss.
func fight(sim: Sim) -> Array:
	var ab: Dictionary = sim.level.abilities
	var actions := []
	for ax in [1.0, -1.0, 0.0]:
		for j in [false, true]:
			actions.append([ax, j, false, false])
			if ab.get("dash", false) and ax != 0.0:
				actions.append([ax, j, true, false])
			if ab.get("flip", false):
				actions.append([ax, j, false, true])
	var start := sim.bhp
	var heap := []
	var seen := {}
	_push(heap, [0.0, sim.save_state(), 0])
	var count := 0
	while heap.size() and count < 250000:
		var node: Array = _pop(heap)
		count += 1
		for act in actions:
			sim.load_state(node[1])
			var bad := false
			for f in FRAMES:
				if sim.step(act[0], act[1], act[2] and f == 0, act[3] and f == 0) != "" or "hurt" in sim.events:
					bad = true
					break
				if sim.bhp < start:
					return sim.save_state()
			if bad:
				continue
			var key := [int(sim.x / 32), int(sim.y / 32), int(sim.vy / 300), sim.g, sim.dash_ready, sim.flip_ready, sim.held, sim.grounded, sim.bmode, int(sim.btime * 6.0), int(sim.bx / 60), sim.bn % 2]
			if seen.has(key):
				continue
			seen[key] = true
			var d := Vector2(sim.x, sim.y).distance_to(sim.boss_rect().get_center())
			if sim.bmode != "open":
				d = absf(d - 260.0)
			var cost: int = node[2] + 1
			_push(heap, [d + cost * 9.0, sim.save_state(), cost])
	return []

## A page only counts once the courier has also landed somewhere safe again,
## so the route never leaves him doomed in mid-air.
func search(sim: Sim, goal: Vector2, is_door: bool) -> Array:
	var ab: Dictionary = sim.level.abilities
	var actions := []
	for ax in [1.0, -1.0, 0.0]:
		for j in [false, true]:
			actions.append([ax, j, false, false])
			if ab.get("dash", false) and ax != 0.0:
				actions.append([ax, j, true, false])
			if ab.get("flip", false):
				actions.append([ax, j, false, true])
	var heap := []
	var seen := {}
	_push(heap, [0.0, sim.save_state(), 0, false])
	var count := 0
	var closest := 1e9
	while heap.size() and count < LIMIT:
		var node: Array = _pop(heap)
		count += 1
		for act in actions:
			sim.load_state(node[1])
			var bad := false
			var got: bool = node[3]
			for f in FRAMES:
				if sim.step(act[0], act[1], act[2] and f == 0, act[3] and f == 0) != "" or "hurt" in sim.events:
					bad = true
					break
				if absf(sim.x - goal.x) < 34.0 and absf(sim.y - goal.y) < 46.0:
					got = true
				if got and (is_door or sim.grounded):
					return sim.save_state()
			if bad:
				continue
			var timed := false     # near something that runs on a clock
			for l: Dictionary in sim.level.get("ledges", []):
				if l.has("cycle") and absf(l.p[0][0] - sim.x) < 420.0:
					timed = true
			for e: Dictionary in sim.level.enemies:
				if absf(e.x - sim.x) < 420.0 and absf(e.y - sim.y) < 200.0 and sim.level.has("grove"):
					timed = true
			var moving := false
			for m in sim.level.movers:
				if absf(m.a[0] - sim.x) < 800.0:
					moving = true
			var key := [int(sim.x / 24), int(sim.y / 24), int(signf(sim.vx)), int(sim.vy / 250), sim.g, sim.dash_ready, sim.flip_ready, sim.held, sim.grounded, sim.wall, sim.ride, sim.switches, int(sim.t * 4.0) % 144 if timed else (int(sim.t * 2.0) % 28 if moving else 0), got]
			if seen.has(key):
				continue
			seen[key] = true
			var d := Vector2(sim.x, sim.y).distance_to(goal)
			if d < closest:
				closest = d
				reached = Vector2(sim.x, sim.y)
			var cost: int = node[2] + 1
			_push(heap, [(0.0 if got else absf(goal.x - sim.x) + absf(goal.y - sim.y) * 0.5) + cost * 6.0, sim.save_state(), cost, got])
	return []

func _push(h: Array, item: Array) -> void:
	h.append(item)
	var i := h.size() - 1
	while i > 0:
		var p := (i - 1) / 2
		if h[p][0] <= h[i][0]:
			break
		var tmp = h[p]
		h[p] = h[i]
		h[i] = tmp
		i = p

func _pop(h: Array) -> Array:
	var top: Array = h[0]
	var last = h.pop_back()
	if h.size():
		h[0] = last
		var i := 0
		while true:
			var c := i * 2 + 1
			if c >= h.size():
				break
			if c + 1 < h.size() and h[c + 1][0] < h[c][0]:
				c += 1
			if h[i][0] <= h[c][0]:
				break
			var tmp = h[c]
			h[c] = h[i]
			h[i] = tmp
			i = c
	return top
