class_name AnimRoom
extends Control
## The animation preview room: every drawn animation on its own, with
## play / pause, single-frame stepping, speed and onion skin.

const INK := Color("140d14")
const PAPER := Color("f6ecd2")
const HAND := preload("res://fonts/PatrickHand-Regular.ttf")
const PER_PAGE := 19

var game
var entries: Array = []      ## [group, name]
var current := 0
var frame := 0.0
var playing := true
var speed := 1.0
var onion := false
var _buttons: Array[Button] = []
var _theme_font_size := 22

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	for n: String in Flipbook.courier().get_animation_names():
		entries.append(["courier", n])
	var cast: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/cast/manifest.json"))
	for who: String in cast:
		for n: String in cast[who].anims:
			entries.append([who, n])
	var x := 330.0
	for b: Array in [["BACK", game.show_title], ["PREV", step_entry.bind(-1)], ["NEXT", step_entry.bind(1)], ["PLAY / PAUSE", func(): playing = not playing],
			["< FRAME", step_frame.bind(-1)], ["FRAME >", step_frame.bind(1)], ["SPEED", cycle_speed], ["ONION SKIN", func(): onion = not onion]]:
		var btn := _small(b[0], Vector2(x, 660), b[1])
		x += btn.size.x + 8.0
	_list()

func _small(text: String, pos: Vector2, action: Callable, width := 0.0) -> Button:
	var b := Button.new()
	b.text = text
	b.position = pos
	b.add_theme_font_override("font", HAND)
	b.add_theme_font_size_override("font_size", _theme_font_size)
	b.custom_minimum_size = Vector2(width if width > 0.0 else text.length() * 11.0 + 30.0, 40)
	b.size = b.custom_minimum_size
	b.pressed.connect(action)
	add_child(b)
	return b

## The list of names, one screenful around the selection.
func _list() -> void:
	for b in _buttons:
		b.queue_free()
	_buttons.clear()
	var first := (current / PER_PAGE) * PER_PAGE
	for i in range(first, mini(first + PER_PAGE, entries.size())):
		var e: Array = entries[i]
		var b := _small("%s: %s" % [e[0], e[1]], Vector2(16, 16 + (i - first) * 35.0), pick.bind(i), 280)
		b.size.y = 33
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.disabled = i == current
		_buttons.append(b)

func pick(i: int) -> void:
	current = posmod(i, entries.size())
	frame = 0.0
	playing = true
	_list()

func step_entry(by: int) -> void:
	pick(current + by)

func step_frame(by: int) -> void:
	playing = false
	frame = posmod(int(frame) + by, _frames().get_frame_count(entries[current][1]))

func cycle_speed() -> void:
	speed = {1.0: 0.5, 0.5: 0.25, 0.25: 2.0, 2.0: 1.0}[speed]

func _frames() -> SpriteFrames:
	var who: String = entries[current][0]
	return Flipbook.courier("cine" if _cine() else "courier") if who == "courier" else Flipbook.cast(who)

func _cine() -> bool:
	return entries[current][0] == "courier" and Flipbook.courier("cine").has_animation(entries[current][1])

func _process(delta: float) -> void:
	if playing:
		var f := _frames()
		var anim: String = entries[current][1]
		var n := f.get_frame_count(anim)
		frame += delta * f.get_animation_speed(anim) * speed
		# one-shot animations hold their last drawing for a moment, then replay
		var hold := 0.0 if f.get_animation_loop(anim) else f.get_animation_speed(anim) * 0.8
		if frame >= n + hold:
			frame = 0.0
	queue_redraw()

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		game.show_title()

func _draw() -> void:
	draw_rect(Rect2(0, 0, 1280, 720), PAPER)
	for i in 36:
		draw_line(Vector2(0, i * 20.0 + 6), Vector2(1280, i * 20.0 + 6), Color(0.45, 0.3, 0.15, 0.06), 2.0)
	var who: String = entries[current][0]
	var anim: String = entries[current][1]
	var f := _frames()
	var n := f.get_frame_count(anim)
	var i := mini(int(frame), n - 1)
	var floor_at := Vector2(790, 540)
	draw_line(Vector2(360, floor_at.y), Vector2(1230, floor_at.y), Color(INK, 0.35), 3.0)
	var scale_to := 1.0
	var anchor: Vector2
	var folder := "cine" if _cine() else "courier"
	if who == "courier":
		scale_to = 1.25 / Flipbook.courier_scale(folder)
		anchor = Flipbook.courier_anchor(folder)
	else:
		var info := Flipbook.cast_info(who)
		scale_to = minf(1.0, 500.0 / float(info.frame[1])) * (1.0 if who in ["tree", "bigbird", "eraser", "brush"] else 2.0)
		anchor = Vector2(info.anchor[0], info.anchor[1])
		if who == "brush":
			anchor.y = info.frame[1] * 0.95
		if who == "leaf":
			anchor.y += 120
	draw_set_transform(floor_at, 0.0, Vector2.ONE * scale_to)
	if onion:
		draw_texture(f.get_frame_texture(anim, posmod(i - 1, n)), -anchor, Color(1, 0.3, 0.2, 0.3))
		draw_texture(f.get_frame_texture(anim, posmod(i + 1, n)), -anchor, Color(0.2, 0.5, 1, 0.3))
	draw_texture(f.get_frame_texture(anim, i), -anchor)
	draw_set_transform(Vector2.ZERO)
	draw_string(HAND, Vector2(330, 52), "%s / %s" % [who, anim], HORIZONTAL_ALIGNMENT_LEFT, -1, 40, INK)
	draw_string(HAND, Vector2(330, 88), "drawing %d of %d     %d fps     speed x%s%s%s" % [i + 1, n, int(f.get_animation_speed(anim)), str(speed),
		"     loops" if f.get_animation_loop(anim) else "", "" if playing else "     PAUSED"], HORIZONTAL_ALIGNMENT_LEFT, -1, 24, INK)
