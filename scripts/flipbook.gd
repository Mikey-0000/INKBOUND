class_name Flipbook
extends RefCounted
## Loads the drawn sprite sheets as Godot SpriteFrames, one set per character.

static var _sets := {}
static var _info := {}

static func _manifest(folder: String) -> Dictionary:
	if not _info.has(folder):
		_info[folder] = JSON.parse_string(FileAccess.get_file_as_string("res://art/%s/manifest.json" % folder))
	return _info[folder]

static func _add(frames: SpriteFrames, anim: String, path: String, a: Dictionary, size: Vector2, cols: int) -> void:
	var sheet: Texture2D = load(path)
	frames.add_animation(anim)
	frames.set_animation_speed(anim, a.fps)
	frames.set_animation_loop(anim, a.loop)
	for i in int(a.n):
		var at := AtlasTexture.new()
		at.atlas = sheet
		at.region = Rect2(Vector2(i % cols, i / cols) * size, size)
		at.filter_clip = true
		frames.add_frame(anim, at)

## "courier" (gameplay size) or "cine" (close shots).
static func courier(folder := "courier") -> SpriteFrames:
	if not _sets.has(folder):
		var m := _manifest(folder)
		var f := SpriteFrames.new()
		f.remove_animation("default")
		for n: String in m.anims:
			_add(f, n, "res://art/%s/%s.png" % [folder, n], m.anims[n], Vector2(m.frame[0], m.frame[1]), int(m.cols))
		_sets[folder] = f
	return _sets[folder]

## Where the feet are inside a courier frame, and pixels per drawing unit.
static func courier_anchor(folder := "courier") -> Vector2:
	var a: Array = _manifest(folder).anchor
	return Vector2(a[0], a[1])

static func courier_scale(folder := "courier") -> float:
	return _manifest(folder).scale

static func cast_info(name: String) -> Dictionary:
	return _manifest("cast")[name]

static func cast(name: String) -> SpriteFrames:
	var key := "cast/" + name
	if not _sets.has(key):
		var m: Dictionary = cast_info(name)
		var f := SpriteFrames.new()
		f.remove_animation("default")
		for n: String in m.anims:
			_add(f, n, "res://art/cast/%s_%s.png" % [name, n], m.anims[n], Vector2(m.frame[0], m.frame[1]), int(m.anims[n].cols))
		_sets[key] = f
	return _sets[key]

## Frame index for an animation that has been running for `t` seconds.
static func index(f: SpriteFrames, anim: String, t: float) -> int:
	var n := f.get_frame_count(anim)
	var i := int(t * f.get_animation_speed(anim))
	return i % n if f.get_animation_loop(anim) else mini(i, n - 1)

static func length(f: SpriteFrames, anim: String) -> float:
	return f.get_frame_count(anim) / f.get_animation_speed(anim)

## Draws a cast member standing at `at`. `size` is screen pixels per drawing unit.
static func draw_cast(on: CanvasItem, name: String, anim: String, t: float, at: Vector2, size := 1.0, face := 1.0, mod := Color.WHITE, rot := 0.0) -> void:
	var info := cast_info(name)
	var f := cast(name)
	var k: float = size / float(info.scale)
	on.draw_set_transform(at, rot, Vector2(face * k, k))
	on.draw_texture(f.get_frame_texture(anim, index(f, anim, t)), -Vector2(info.anchor[0], info.anchor[1]), mod)
	on.draw_set_transform(Vector2.ZERO)

## Draws the courier with his feet at `at`. `size` is screen pixels per drawing unit.
static func draw_courier(on: CanvasItem, anim: String, frame: int, at: Vector2, size := 0.43, face := 1.0, up := 1.0, mod := Color.WHITE, folder := "courier", rot := 0.0) -> void:
	var f := courier(folder)
	var k: float = size / courier_scale(folder)
	on.draw_set_transform(at, rot, Vector2(face * k, up * k))
	on.draw_texture(f.get_frame_texture(anim, clampi(frame, 0, f.get_frame_count(anim) - 1)), -courier_anchor(folder), mod)
	on.draw_set_transform(Vector2.ZERO)
