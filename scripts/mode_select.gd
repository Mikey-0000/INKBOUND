class_name ModeSelect
extends Control
## Difficulty: the same illustration, with the weather and the courier's face changing to match.

const SERIF := preload("res://fonts/serif.woff2")
const CREAM := Color("fde9c9")
const RED := Color("ee3b2b")
const DARK := Color("17111f")
## sky, far forest, general wash
const MOODS := [
	[Color("ffe9b8"), Color("4f7a6a"), Color(1.0, 1.0, 1.0)],
	[Color("fde9c9"), Color("322f5c"), Color(1.0, 1.0, 1.0)],
	[Color("8d93ad"), Color("232848"), Color(0.82, 0.84, 0.95)],
	[Color("a8262a"), Color("2a0f26"), Color(0.86, 0.68, 0.72)],
]
const K := 1280.0 / 1672.0

var game
var still := false
var picked: Callable
var back: Callable
var age := 0.0
var mode := 1
var buttons: Array[InkButton] = []
var _art: Control
var _live: Control
var _words: Control
var _mat: ShaderMaterial
var _sky: Color
var _wood: Color
var _wash: Color
var _bits: Array[Dictionary] = []
var _flash := 0.0
var _next_flash := 1.5
var _blink := 2.0
var _wipe: InkWipe
var _info: Array[Difficulty] = []

func _ready() -> void:
	size = Vector2(1672, 941)
	scale = Vector2.ONE * K
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for d in 4:
		_info.append(load("res://difficulty/%d.tres" % d))
	var bg := ColorRect.new()
	bg.color = DARK
	bg.size = size
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	_art = _holder()
	var picture := TextureRect.new()
	picture.texture = TitleMenu.tex("art")
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := Shader.new()
	sh.code = """shader_type canvas_item;
uniform sampler2D mask : filter_linear;
uniform vec3 sky; uniform vec3 wood; uniform vec3 wash; uniform float flash;
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec3 m = texture(mask, UV).rgb;
	c.rgb = mix(c.rgb, sky + flash, m.r);
	c.rgb = mix(c.rgb, wood + flash * 0.4, m.g);
	c.rgb *= mix(wash, vec3(1.0), flash);
	COLOR = c;
}"""
	_mat = ShaderMaterial.new()
	_mat.shader = sh
	_mat.set_shader_parameter("mask", TitleMenu.tex("mood"))
	picture.material = _mat
	_art.add_child(picture)
	var cape := TextureRect.new()
	cape.texture = TitleMenu.tex("cape")
	cape.position = Vector2(1006, 17)
	cape.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_art.add_child(cape)
	_live = _holder()
	_live.draw.connect(_draw_live)
	_words = _holder()
	_words.draw.connect(_draw_words)
	for d in 4:
		var b := InkButton.new()
		b.name = "Mode%d" % d
		b.words = _info[d].title.to_upper()
		b.still = still
		b.position = Vector2(57, 190 + d * 108)
		b.size = Vector2(500, 86)
		b.focus_entered.connect(_select.bind(d))
		b.pressed.connect(func(): game.sound("page"); _leave(picked.bind(d)))
		_words.add_child(b)
		buttons.append(b)
	var out := InkButton.new()
	out.name = "Back"
	out.words = "BACK"
	out.still = still
	out.position = Vector2(57, 828)
	out.size = Vector2(200, 66)
	out.pressed.connect(func(): game.sound("post"); _leave(back))
	_words.add_child(out)
	_wipe = InkWipe.new()
	add_child(_wipe)
	mode = game.difficulty
	_sky = MOODS[mode][0]
	_wood = MOODS[mode][1]
	_wash = MOODS[mode][2]
	_scatter()
	buttons[mode].grab_focus()

func _holder() -> Control:
	var c := Control.new()
	c.size = Vector2(1672, 941)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)
	return c

func _leave(then: Callable) -> void:
	if still:
		then.call()
	else:
		_wipe.go(then)

func _select(d: int) -> void:
	if d != mode:
		game.sound("turn")
		mode = d
		_scatter()
		_next_flash = 0.35

func _scatter() -> void:
	_bits.clear()
	var n: int = 0 if still else [26, 20, 120, 34][mode]
	for i in n:
		_bits.append({"p": Vector2(randf_range(620, 1672), randf() * 941), "s": randf_range(0.5, 1.0), "ph": randf() * TAU})

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		_leave(back)

func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	age += delta
	var k := 1.0 if still else minf(1.0, delta * 5.0)
	_sky = _sky.lerp(MOODS[mode][0], k)
	_wood = _wood.lerp(MOODS[mode][1], k)
	_wash = _wash.lerp(MOODS[mode][2], k)
	_flash = maxf(0.0, _flash - delta * 2.2)
	if mode == 2 and not still:
		_next_flash -= delta
		if _next_flash < 0.0:
			_next_flash = randf_range(2.2, 4.5)
			_flash = 0.55
	_mat.set_shader_parameter("sky", Vector3(_sky.r, _sky.g, _sky.b))
	_mat.set_shader_parameter("wood", Vector3(_wood.r, _wood.g, _wood.b))
	_mat.set_shader_parameter("wash", Vector3(_wash.r, _wash.g, _wash.b))
	_mat.set_shader_parameter("flash", _flash)
	_art.get_child(1).modulate = _wash
	_blink -= delta
	if _blink < -0.13:
		_blink = randf_range(2.0, 4.5)
	_live.queue_redraw()
	_words.queue_redraw()

func _draw_words() -> void:
	var c := _words
	c.draw_string(SERIF, Vector2(58, 96), "How shall the", HORIZONTAL_ALIGNMENT_LEFT, -1, 52, CREAM)
	c.draw_string(SERIF, Vector2(58, 152), "story go?", HORIZONTAL_ALIGNMENT_LEFT, -1, 52, CREAM)
	var info := _info[mode]
	c.draw_string(SERIF, Vector2(62, 656), info.tagline, HORIZONTAL_ALIGNMENT_LEFT, -1, 34, RED)
	var lines := info.lines.split("\n")
	for i in lines.size():
		c.draw_string(SERIF, Vector2(62, 700 + i * 32), lines[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 24, CREAM)
	for i in info.hearts:
		var at := Vector2(360 + i * 36, 858)
		c.draw_circle(at + Vector2(-7, -5), 9, RED)
		c.draw_circle(at + Vector2(7, -5), 9, RED)
		c.draw_colored_polygon(PackedVector2Array([at + Vector2(-15.5, -2), at + Vector2(15.5, -2), at + Vector2(0, 17)]), RED)
	var rec: Dictionary = game.records[mode]
	var n: int = rec.cleared.count(true)
	if n > 0:
		c.draw_string(SERIF, Vector2(360, 896), "%d of 5 delivered" % n, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color(CREAM, 0.7))

func _ellipse(at: Vector2, r: Vector2, col: Color) -> void:
	var p := PackedVector2Array()
	for i in 28:
		p.append(at + Vector2(cos(i * TAU / 28), sin(i * TAU / 28)) * r)
	_live.draw_colored_polygon(p, col)

## The face first, then whatever the sky is doing.
func _draw_live() -> void:
	var c := _live
	var skin := CREAM * _wash
	var ink := DARK
	var left: Vector2 = TitleMenu.EYES[0][0]
	var right: Vector2 = TitleMenu.EYES[1][0]
	var shut := _blink < 0.0 and not still
	match mode:
		0:  # happy: both eyes closed in little arches, rosy cheeks
			for e in [left + Vector2(0, 8), right + Vector2(0, 12)]:
				c.draw_arc(e, 17, PI + 0.4, TAU - 0.4, 16, ink, 8.0, true)
			_ellipse(Vector2(1052, 438), Vector2(17, 8), Color(RED, 0.45))
			_ellipse(Vector2(1152, 410), Vector2(17, 8), Color(RED, 0.45))
		1:
			for i in 2:
				if shut:
					c.draw_line(TitleMenu.EYES[i][0] + Vector2(-12, 2), TitleMenu.EYES[i][0] + Vector2(12, -3), ink, 7.0, true)
				else:
					_ellipse(TitleMenu.EYES[i][0], TitleMenu.EYES[i][1], ink)
		2:  # narrowed and set
			_ellipse(left + Vector2(0, 8), Vector2(11, 3 if shut else 19), ink)
			_ellipse(right + Vector2(0, 6), Vector2(14, 3 if shut else 17), ink)
			c.draw_line(left + Vector2(-20, -24), left + Vector2(22, -10), ink, 11.0, true)
		3:  # wide-eyed, mouth open, one bead of sweat
			for i in 2:
				var at: Vector2 = TitleMenu.EYES[i][0] + Vector2(sin(age * 23.0 + i) * 1.6, 0) * (0.0 if still else 1.0)
				_ellipse(at, Vector2(17, 30), ink)
				_ellipse(at, Vector2(12, 24), skin)
				_ellipse(at + Vector2(0, 2), Vector2(6, 9), ink)
			# cover the smirk, then a small round mouth
			c.draw_line(Vector2(1090, 427), Vector2(1145, 392), skin, 17.0, true)
			_ellipse(Vector2(1110, 428), Vector2(11, 15), ink)
			var drop := Vector2(1003, 340 + fposmod(age * 26.0, 36.0))
			_ellipse(drop, Vector2(8, 11), Color("bfe4f2"))
			c.draw_colored_polygon(PackedVector2Array([drop + Vector2(-6, -6), drop + Vector2(0, -23), drop + Vector2(6, -6)]), Color("bfe4f2"))
	var leaf := TitleMenu.tex("leaf")
	for b in _bits:
		var p: Vector2 = b.p
		match mode:
			0:  # butterflies
				p += Vector2(sin(age * 0.7 + b.ph) * 46.0, sin(age * 1.3 + b.ph * 2.0) * 30.0)
				var open := absf(sin(age * 9.0 * b.s + b.ph))
				var col: Color = Color("ffc23d") if b.ph < PI else Color("ee6a8a")
				for side in [-1.0, 1.0]:
					_ellipse(p + Vector2(side * (3.0 + 8.0 * open) * b.s, -3), Vector2(2.0 + 8.0 * open, 11) * b.s, col)
				c.draw_line(p + Vector2(0, -10) * b.s, p + Vector2(0, 8) * b.s, ink, 3.0)
			1:  # leaves
				p = Vector2(fposmod(p.x - 620.0 - age * 40.0 * b.s, 1052.0) + 620.0, fposmod(p.y + age * 55.0 * b.s, 941.0))
				c.draw_set_transform(p, age * b.s + b.ph, Vector2(b.s, b.s * (0.55 + 0.45 * absf(cos(age * 2.0 + b.ph)))))
				c.draw_texture(leaf, -leaf.get_size() / 2)
				c.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
			2:  # rain
				p = Vector2(fposmod(p.x - 620.0 - age * 260.0 * b.s, 1052.0) + 620.0, fposmod(p.y + age * 900.0 * b.s, 941.0))
				c.draw_line(p, p + Vector2(-12, 40) * b.s, Color(0.82, 0.86, 1.0, 0.75), 2.5, true)
			3:  # eyes opening in the dark, and ink running down
				if b.s > 0.8:
					var x: float = b.p.x
					var drip: float = 40.0 + fposmod(age * 30.0 * b.s + b.ph * 60.0, 190.0) * b.s
					c.draw_line(Vector2(x, 0), Vector2(x, drip), ink, 11.0 * b.s, true)
					c.draw_circle(Vector2(x, drip), 9.0 * b.s, ink)
				elif b.p.x < 900.0 or b.p.x > 1420.0:
					var open := clampf(sin(age * 0.9 + b.ph * 3.0) * 4.0, 0.0, 1.0)
					for side in [-9.0, 9.0]:
						_ellipse(p + Vector2(side, 0), Vector2(6, 0.5 + 4.0 * open), CREAM)
