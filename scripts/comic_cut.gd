class_name ComicCut
extends Control
## Two comic panels for the big moments: a boss arriving, and a chapter won.
## The camera pushes in on each panel; jump skips. Reduced motion never shows it.

const CREAM := Color("fde9c9")
const RED := Color("ee3b2b")
const DARK := Color("17111f")

var game
var w := 0
var age := 0.0
var life := 0.0
var _wait := 0.0
var _title := ""
var _sub := ""
var _ending := false
var _panels: Array[Control] = []
var _shade: ColorRect
var _front: Control

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_shade = ColorRect.new()
	_shade.color = Color(0.04, 0.02, 0.07, 0.6)
	_shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_shade)
	for i in 2:
		var p := Control.new()
		p.clip_contents = true
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.draw.connect(_draw_panel.bind(i))
		add_child(p)
		_panels.append(p)
	_front = Control.new()
	_front.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_front.draw.connect(_draw_front)
	add_child(_front)
	stop()

func boss(world: int, title: String, tip: String) -> void:
	_start(world, title, tip, false, 1.8, 0.0)

func ending(world: int) -> void:
	_start(world, "Delivered!" if world != 4 else "Colour returns!", "", true, 1.4, 0.4)

func _start(world: int, title: String, sub: String, is_ending: bool, seconds: float, delay: float) -> void:
	w = world
	_title = title
	_sub = sub
	_ending = is_ending
	life = seconds
	_wait = delay
	age = 0.0
	# pixel art stays crisp
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST if w == 1 else CanvasItem.TEXTURE_FILTER_LINEAR
	for p in _panels:
		p.size = Vector2.ZERO
	_front.visible = false
	_shade.visible = false
	visible = true

func showing() -> bool:
	return visible and _wait <= 0.0

func stop() -> void:
	visible = false
	life = 0.0

func _process(delta: float) -> void:
	if not visible:
		return
	modulate.a = 0.0 if get_tree().paused else clampf((life - age) / 0.18, 0.0, 1.0)
	if get_tree().paused:
		return
	delta = minf(delta, 0.05)
	if _wait > 0.0:
		_wait -= delta
		return
	age += delta
	if age >= life:
		stop()
		return
	_shade.visible = true
	_front.visible = true
	var rects := [Rect2(64, 92, 500, 452), Rect2(592, 140, 624, 452)]
	for i in 2:
		var t := clampf((age - i * 0.14) / 0.24, 0.0, 1.0)
		var off := (1.0 - (1.0 - pow(1.0 - t, 3.0))) * (-720.0 if i == 0 else 720.0)
		_panels[i].position = rects[i].position + Vector2(off, 0)
		_panels[i].size = rects[i].size
		_panels[i].queue_redraw()
	_front.queue_redraw()

func _tex(path: String) -> Texture2D:
	var file := "res://art/%s.png" % path
	if not ResourceLoader.exists(file):
		file = "res://art/%s.webp" % path
	return load(file)

var _held: Dictionary = {}   ## textures and their used areas, kept alive while drawn

func _cut(key: String) -> Array:
	if not _held.has(key):
		var t: Texture2D
		if key.begins_with("courier/"):
			var f := Flipbook.courier()
			var anim := key.get_slice("/", 1)
			t = f.get_frame_texture(anim, f.get_frame_count(anim) - 1)
		else:
			t = _tex(key)
		_held[key] = [t, Rect2(t.get_image().get_used_rect())]
	return _held[key]

## Sky, then rays of ink bursting from behind whoever is in the panel.
func _backdrop(p: Control, centre: Vector2, burst: Color) -> void:
	var sky := _cut("grove/sky" if w == 0 else "w%d/sky" % w)[0] as Texture2D
	var k := maxf(p.size.x / sky.get_width(), p.size.y / sky.get_height()) * (1.06 + age * 0.03)
	var sz := Vector2(sky.get_width(), sky.get_height()) * k
	p.draw_texture_rect(sky, Rect2((p.size - sz) / 2.0, sz), false)
	var turn := age * 0.25
	for i in 16:
		var a := i * TAU / 16.0 + turn
		p.draw_colored_polygon(PackedVector2Array([centre, centre + Vector2.from_angle(a) * 700.0, centre + Vector2.from_angle(a + 0.16) * 700.0]), burst)

## A figure framed from its head down, the camera easing closer.
func _figure(p: Control, key: String, height: float, top: float, x: float, flip := false) -> void:
	var cut := _cut(key)
	var t: Texture2D = cut[0]
	var used: Rect2 = cut[1]
	var push := 1.0 + clampf(age / life, 0.0, 1.0) * 0.09
	var k := height / used.size.y * push
	var face := Vector2(used.get_center().x, used.position.y + used.size.y * 0.3)
	var at := Vector2(x, top + height * 0.3)
	p.draw_set_transform(at, 0.0, Vector2(-k if flip else k, k))
	p.draw_texture(t, -face)
	p.draw_set_transform(Vector2.ZERO)

func _draw_panel(i: int) -> void:
	var p := _panels[i]
	if p.size.x < 1.0:
		return
	var tint: Color = [Color("e8a03a"), Color("8a5ab0"), Color("c8372d"), Color("3a8fe0"), Color("d8432f")][w]
	var hero := ("courier/celebrate" if _ending else "courier/determined") if w == 0 else "w%d/%s" % [w, "hero_victory3" if _ending else "hero_antic0"]
	var villain := "w%d/%s" % [w, "boss_hurt" if _ending else "boss_attack"]
	if _ending:
		if i == 0:      # the villain, beaten
			_backdrop(p, p.size * Vector2(0.5, 0.55), Color(DARK, 0.3))
			_figure(p, villain, 330.0, 90.0, p.size.x / 2.0)
		else:           # and the courier, delighted
			_backdrop(p, p.size * Vector2(0.5, 0.45), Color(CREAM, 0.34))
			_figure(p, hero, 470.0, 36.0, p.size.x / 2.0)
	elif i == 0:
		_backdrop(p, p.size * Vector2(0.45, 0.4), Color(tint, 0.3))
		_figure(p, hero, 640.0 if w != 1 else 500.0, 40.0, p.size.x / 2.0)   # pixels need less zoom
	else:
		_backdrop(p, p.size * 0.5, Color(DARK, 0.34))
		_figure(p, villain, 390.0, 30.0, p.size.x / 2.0)

func _frame(p: Control) -> void:
	var r := Rect2(p.position, p.size)
	_front.draw_rect(r.grow(7), CREAM, false, 12.0)
	_front.draw_rect(r.grow(14), DARK, false, 4.0)
	_front.draw_rect(r, DARK, false, 4.0)

func _caption(text: String, at: Vector2, px: int, bg: Color, ink: Color) -> void:
	var f := TitleMenu.SERIF
	var tw := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var box := Rect2(at - Vector2(tw / 2.0 + 24.0, px * 0.95), Vector2(tw + 48.0, px * 1.45))
	_front.draw_rect(Rect2(box.position + Vector2(8, 8), box.size), Color(0, 0, 0, 0.4))
	_front.draw_rect(box, bg)
	_front.draw_rect(box, DARK, false, 4.0)
	_front.draw_string(f, at - Vector2(tw / 2.0, 0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, ink)

func _draw_front() -> void:
	for p in _panels:
		if p.size.x >= 1.0:
			_frame(p)
	var t := clampf((age - 0.34) / 0.16, 0.0, 1.0)
	if t <= 0.0:
		return
	var drop := (1.0 - t) * -40.0
	if _ending:
		_caption(_title, Vector2(640, 634 + drop), 62, RED, CREAM)
		return
	_caption(_title, Vector2(904, 596 + drop), 46, RED, CREAM)
	_caption(_sub, Vector2(640, 674 - drop), 24, CREAM, DARK)
	_front.draw_string(TitleMenu.SERIF, Vector2(1090, 710), "Space to skip", HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(CREAM, 0.8))
