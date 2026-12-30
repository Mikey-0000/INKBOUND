class_name ChapterBook
extends Control
## Chapter select: a storybook whose right-hand page is alive.

const SERIF := preload("res://fonts/serif.woff2")
const CREAM := Color("fde9c9")
const RED := Color("ee3b2b")
const DARK := Color("17111f")
const PAGE := Rect2(70, 96, 1140, 492)
const WINDOW := Vector2(668, 122)

var game
var still := false
var age := 0.0
var chapter := 0
var tabs: Array[InkButton] = []
var view: Diorama
var _ink: Control       ## writing on the left page
var _flap: Control      ## the turning leaf, or the cover as the book opens
var _turn := -1.0
var _dir := 1
var _next := -1
var _open := -1.0
var _stamp := 0.0
var _wipe: InkWipe
var _entering := false

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var back := Control.new()
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	back.draw.connect(_draw_desk.bind(back))
	add_child(back)
	view = Diorama.new()
	view.game = game
	view.still = still
	view.w = chapter
	view.position = WINDOW
	add_child(view)
	_ink = _layer(_draw_ink)
	_flap = _layer(_draw_flap)
	for i in 5:
		var b := InkButton.new()
		b.name = "Chapter%d" % (i + 1)
		b.words = ["1  INKWOOD", "2  KEEP", "3  HOURS", "4  DREAM", "5  ERASER"][i]
		b.still = still
		b.position = Vector2(80 + i * 196, 612)
		b.size = Vector2(178, 58)
		b.focus_entered.connect(_select.bind(i))
		b.pressed.connect(enter.bind(i))
		add_child(b)
		tabs.append(b)
	var out := InkButton.new()
	out.name = "Back"
	out.words = "BACK"
	out.still = still
	out.position = Vector2(1070, 612)
	out.size = Vector2(132, 58)
	out.pressed.connect(func(): game.sound("post"); _leave(game.show_title))
	add_child(out)
	_wipe = InkWipe.new(Vector2(1280, 720))
	add_child(_wipe)
	if not still:
		_open = 0.0
		_stamp = 0.0
	tabs[chapter].grab_focus()

func _layer(painter: Callable) -> Control:
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(painter.bind(c))
	add_child(c)
	return c

func _leave(then: Callable) -> void:
	if still:
		then.call()
	else:
		_wipe.go(then)

func _select(i: int) -> void:
	if i == chapter or _entering:
		return
	game.sound("page")
	_dir = 1 if i > chapter else -1
	chapter = i
	_stamp = 0.0
	if still:
		view.show_world(i)
	else:
		_next = i
		_turn = 0.0

## The illustration grows to fill the screen, and the story begins there.
func enter(i: int) -> void:
	if _entering:
		return
	game.sound("turn")
	var go := func(): game.choose_difficulty(game.play.bind(i), game.show_map)
	if still:
		go.call()
		return
	_entering = true
	if _next >= 0:
		view.show_world(_next)
		_next = -1
		_turn = -1.0
	_open = -1.0
	view.position = WINDOW
	move_child(view, get_child_count() - 2)
	var k := 1280.0 / Diorama.W
	var t := create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	t.tween_property(view, "position", Vector2(0, (720.0 - Diorama.H * k) / 2.0), 0.55)
	t.tween_property(view, "scale", Vector2.ONE * k, 0.55)
	t.chain().tween_callback(_wipe.go.bind(go)).set_delay(0.2)

func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	age += delta
	if _open >= 0.0:
		_open += delta / 0.6
		if _open >= 1.0:
			_open = -1.0
	if _turn >= 0.0:
		_turn += delta / 0.42
		if _turn >= 0.5 and _next >= 0:
			view.show_world(_next)
			_next = -1
		if _turn >= 1.0:
			_turn = -1.0
	if _turn < 0.0 and _open < 0.0:
		_stamp = minf(1.0, _stamp + delta * 2.6)
	view.visible = _open < 0.0 or _open > 0.6
	_ink.visible = view.visible
	_ink.queue_redraw()
	_flap.queue_redraw()

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		_leave(game.show_title)

func _draw_desk(c: Control) -> void:
	c.draw_rect(Rect2(0, 0, 1280, 720), DARK)
	var branch := TitleMenu.tex("branch")
	c.draw_texture_rect(branch, Rect2(0, 0, 292, 97), false)
	c.draw_texture_rect(branch, Rect2(1280, 0, -292, 97), false)
	var title := "Chapters"
	var tw := SERIF.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 46).x
	c.draw_string(SERIF, Vector2(640 - tw / 2, 66), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 46, CREAM)
	c.draw_line(Vector2(640 - tw / 2, 78), Vector2(640 + tw / 2, 78), RED, 5.0, true)
	# cover, page stack, two pages and the gutter
	c.draw_rect(PAGE.grow(14), RED)
	c.draw_rect(PAGE.grow(7), DARK)
	c.draw_rect(PAGE.grow(3), Color("e6cfa6"))
	c.draw_rect(PAGE, CREAM)
	for i in 14:
		c.draw_rect(Rect2(640 - 28 + i * 2, PAGE.position.y, 2, PAGE.size.y), Color(DARK, 0.16 * (1.0 - absf(i - 13.5) / 14.0)))
		c.draw_rect(Rect2(640 + i * 2, PAGE.position.y, 2, PAGE.size.y), Color(DARK, 0.16 * (1.0 - i / 14.0)))
	c.draw_line(Vector2(640, PAGE.position.y), Vector2(640, PAGE.end.y), Color(DARK, 0.6), 2.0)

func _text(c: Control, text: String, at: Vector2, size_: int, col: Color, font: Font = SERIF) -> void:
	c.draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, col)

func _draw_ink(c: Control) -> void:
	var i := chapter
	# picture frame around the living page
	if not _entering:
		c.draw_rect(Rect2(WINDOW, Vector2(Diorama.W, Diorama.H)).grow(3), DARK, false, 6.0)
		c.draw_rect(Rect2(WINDOW, Vector2(Diorama.W, Diorama.H)).grow(10), DARK, false, 1.5)
	_text(c, "CHAPTER %d" % (i + 1), Vector2(112, 156), 24, RED)
	var font: Font = SERIF
	var name: String = game.NAMES[i]
	var size_ := 46
	while font.get_string_size(name, HORIZONTAL_ALIGNMENT_LEFT, -1, size_).x > 480.0:
		size_ -= 2
	_text(c, name, Vector2(110, 210), size_, DARK, font)
	c.draw_line(Vector2(112, 232), Vector2(560, 232), Color(DARK, 0.5), 2.0)
	_text(c, ["A forest the Eraser has begun to unwrite.", "A keep drawn in squares, under a paper moon.", "A print that wakes when the lamps go out.", "A crayon dream that will not stay the right way up.", "Cut paper and cogs, at the end of the story."][i], Vector2(112, 272), 21, DARK)
	_text(c, "You will learn", Vector2(112, 324), 18, Color(DARK, 0.6))
	_text(c, game.BLURB[i], Vector2(112, 352), 26, DARK)
	_text(c, "Waiting at the end", Vector2(112, 398), 18, Color(DARK, 0.6))
	_text(c, game.BOSS_NAMES[i], Vector2(112, 426), 26, DARK)
	_text(c, "Colour pages", Vector2(112, 476), 18, Color(DARK, 0.6))
	for k in 3:
		var at := Vector2(130 + k * 48, 510)
		var got: bool = k < game.best_pages[i]
		var pts := PackedVector2Array()
		for j in 10:
			pts.append(at + Vector2.from_angle(j * PI / 5.0 - PI / 2.0) * (19.0 if j % 2 == 0 else 8.5))
		if got:
			c.draw_colored_polygon(pts, RED)
		pts.append(pts[0])
		c.draw_polyline(pts, DARK, 2.5, true)
	var time: float = game.records[game.difficulty].time[i]
	_text(c, "Best %d:%02d" % [int(time) / 60, int(time) % 60] if time > 0.0 else ("Delivered" if game.cleared[i] else "Not yet delivered"), Vector2(112, 562), 20, Color(DARK, 0.75))
	_text(c, "Click the picture", Vector2(WINDOW.x + 190, 586), 16, Color(DARK, 0.55))
	if game.cleared[i] and _stamp > 0.0:  # the stamp comes down with a thump
		var k := 1.0 + (1.0 - _stamp) * 1.6
		c.draw_set_transform(Vector2(480, 490), -0.22, Vector2.ONE * k)
		var col := Color(RED, _stamp)
		c.draw_arc(Vector2.ZERO, 70, 0, TAU, 48, col, 6.0, true)
		c.draw_arc(Vector2.ZERO, 60, 0, TAU, 48, col, 2.0, true)
		var tw := SERIF.get_string_size("DELIVERED", HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x
		_text(c, "DELIVERED", Vector2(-tw / 2, 7), 21, col)
		c.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

## A leaf of paper crossing the spine, or the cover swinging open.
func _leaf(c: Control, from_spine: float, width: float, col: Color, lift: float) -> void:
	var x := from_spine + width
	var top := PAGE.position.y
	var bottom := PAGE.end.y
	var poly := PackedVector2Array([Vector2(from_spine, top), Vector2(lerpf(from_spine, x, 0.5), top - lift * 0.8), Vector2(x, top - lift), Vector2(x, bottom - lift), Vector2(lerpf(from_spine, x, 0.5), bottom - lift * 0.8), Vector2(from_spine, bottom)])
	if absf(width) < 2.0:
		return
	c.draw_colored_polygon(poly, col)
	poly.append(poly[0])
	c.draw_polyline(poly, DARK, 3.0, true)

func _draw_flap(c: Control) -> void:
	if _turn >= 0.0:
		var a := _turn * PI
		var width := cos(a) * PAGE.size.x / 2.0 * _dir
		_leaf(c, 640.0, width, CREAM.darkened(0.12 * sin(a)), sin(a) * 34.0)
	if _open >= 0.0:
		# the closed book widens into two pages
		var k := 1.0 - pow(1.0 - _open, 3.0)
		if k < 0.6:
			var left := PAGE.position.x - 14.0
			c.draw_rect(Rect2(left, PAGE.position.y - 14, 640.0 - left, PAGE.size.y + 28), DARK)
		var width := cos(k * PI) * (PAGE.size.x / 2.0 + 14.0)
		var lift := sin(k * PI) * 40.0
		var col := RED if width > 0.0 else CREAM
		_leaf(c, 640.0, width, col, lift)
		if width > 200.0:  # the nib on the front cover
			var at := Vector2(640.0 + width * 0.5, 320.0 - lift * 0.8)
			var s := width / 584.0
			c.draw_colored_polygon(PackedVector2Array([at + Vector2(0, -80), at + Vector2(44 * s, 0), at + Vector2(20 * s, 54), at + Vector2(-20 * s, 54), at + Vector2(-44 * s, 0)]), CREAM)
			c.draw_line(at + Vector2(0, -80), at + Vector2(0, -8), DARK, 4.0 * s)
			c.draw_circle(at, 9.0 * s, DARK)
