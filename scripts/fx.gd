class_name Fx
extends RefCounted
## Short drawn animations and hand lettering, played over the action.

const FRAMES := {"puff": 6, "impact": 5, "splash": 6, "twinkle": 6, "smear": 4}

var view
var items: Array = []
var words: Array = []

func _init(owner) -> void:
	view = owner

func clear() -> void:
	items.clear()
	words.clear()

func add(kind: String, at: Vector2, scale := 1.0, tint := Color.WHITE, vel := Vector2.ZERO, rot := 0.0, flip := 1.0, fps := 16.0) -> void:
	items.append({"kind": kind, "at": at, "scale": scale, "tint": tint, "vel": vel, "rot": rot, "flip": flip, "fps": fps, "t": 0.0})

func say(text: String, at: Vector2, size := 40, col := Color("fff1d6")) -> void:
	words.append({"text": text, "at": at, "size": size, "col": col, "t": 0.0, "tilt": randf_range(-0.2, 0.2)})

func update(delta: float) -> void:
	for f in items:
		f.t += delta
		f.at += f.vel * delta
		f.vel *= 1.0 - 4.0 * delta
	items = items.filter(func(f): return f.t * f.fps < FRAMES[f.kind])
	for w in words:
		w.t += delta
	words = words.filter(func(w): return w.t < 0.7)

func draw(o: Vector2, world: int) -> void:
	for f in items:
		var t: Texture2D = view.tex("fx/%s%d" % [f.kind, int(f.t * f.fps)])
		view.draw_set_transform(f.at + o, f.rot, Vector2(f.flip, 1.0) * f.scale)
		view.draw_texture(t, -Vector2(t.get_size()) / 2.0, f.tint)
	var font: Font = TitleCard.FONTS[world]
	for w in words:
		var pop: float = minf(1.0, w.t / 0.09)
		var s: float = (0.4 + 0.75 * pop) - 0.15 * minf(1.0, maxf(0.0, w.t - 0.09) / 0.1)
		var alpha: float = clampf((0.7 - w.t) / 0.2, 0.0, 1.0)
		var size: int = w.size if world != 1 else int(w.size * 0.55)
		var width: float = font.get_string_size(w.text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
		view.draw_set_transform(w.at + o + Vector2(0, -w.t * 46.0), w.tilt, Vector2.ONE * s)
		view.draw_string_outline(font, Vector2(-width / 2.0, 0), w.text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 12, Color(0.08, 0.05, 0.08, alpha))
		view.draw_string(font, Vector2(-width / 2.0, 0), w.text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(w.col, alpha))
	view.draw_set_transform(Vector2.ZERO)
