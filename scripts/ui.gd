class_name Ui
extends CanvasLayer
## Torn-paper menus and the in-level HUD.

const TITLE := preload("res://fonts/Bangers-Regular.ttf")
const HAND := preload("res://fonts/PatrickHand-Regular.ttf")
const INK := Color("140d14")

var game
var root: Control
var overlay: ColorRect
var hud_draw: Control
var card: TitleCard
var wipe: ColorRect
var _wipe := 0.0
var page: PageTurn
var intro: Intro
var backdrop: TextureRect
var _drain := 0.0
var _bloom := 9.0
var _bloom_at := Vector2(0.5, 0.5)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	overlay = ColorRect.new()
	overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := Shader.new()
	sh.code = """shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, filter_linear;
uniform int style = 0;
uniform float frame = 0.0;
uniform float drain = 0.0;
uniform float bloom = 9.0;
uniform vec2 bloom_at = vec2(0.5);
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void fragment() {
	vec2 d = UV - 0.5;
	float vig = smoothstep(0.3, 0.82, length(d * vec2(1.0, 0.9)));
	float edge = 0.0;
	if (style == 0) {
		// old film, kept gentle: soft grain, a breath of flicker and a warm vignette
		float n = hash(floor(UV * vec2(640.0, 360.0)) + frame) - 0.5;
		float flick = (hash(vec2(frame, 1.0)) - 0.5) * 0.012;
		COLOR = vec4(0.09, 0.04, 0.02, clamp(vig * 0.36 + n * 0.03 + flick, 0.0, 1.0));
	} else if (style == 3) {
		// hand-drawn "boil": the whole drawing wobbles a few times a second
		vec2 cell = SCREEN_UV * vec2(38.0, 22.0);
		float s = floor(frame / 2.0);
		vec2 off = vec2(sin(cell.y * 2.3 + s * 2.1) + sin(cell.x * 1.7 + s), cos(cell.x * 2.1 + s * 1.7) + cos(cell.y * 1.9 + s));
		COLOR = vec4(texture(screen, SCREEN_UV + off * 0.00075).rgb, 1.0);
	} else {
		float k = style == 1 ? 0.6 : (style == 2 ? 0.22 : 0.42);
		COLOR = vec4(0.03, 0.0, 0.04, vig * k);
	}
	if (drain > 0.001) {
		// the boss has stolen the colour; it floods back out in a ragged ink ring
		vec2 q = (SCREEN_UV - bloom_at) * vec2(1.7778, 1.0);
		float ang = atan(q.y, q.x);
		float r = length(q) + sin(ang * 9.0) * 0.022 + sin(ang * 23.0) * 0.009;
		if (r > bloom) {
			vec3 base = mix(texture(screen, SCREEN_UV).rgb, COLOR.rgb, COLOR.a);
			float grey = dot(base, vec3(0.3, 0.59, 0.11));
			COLOR = vec4(mix(base, vec3(grey * 0.82 + 0.1), drain), 1.0);
			if (bloom > 0.001 && r - bloom < 0.016) COLOR.rgb = vec3(0.07, 0.04, 0.07);
		}
	}
}"""
	var mat := ShaderMaterial.new()
	mat.shader = sh
	overlay.material = mat
	add_child(overlay)
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	card = TitleCard.new()
	card.game = game
	add_child(card)
	wipe = ColorRect.new()
	wipe.set_anchors_preset(Control.PRESET_FULL_RECT)
	wipe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var w := ShaderMaterial.new()
	w.shader = preload("res://scripts/wipe.gdshader")
	wipe.material = w
	wipe.visible = false
	add_child(wipe)
	page = PageTurn.new()
	page.off = game.reduced
	add_child(page)

## Uncover the screen with this world's own transition.
func reveal() -> void:
	_wipe = 1.0
	wipe.visible = true
	var m: ShaderMaterial = wipe.material
	m.set_shader_parameter("style", game.world)
	m.set_shader_parameter("p", 1.0)

func banner(title: String, sub: String, boss := false) -> void:
	card.show_card(title, sub, game.world, boss)

func _clear() -> void:
	if card and game.state != "play":
		card.hide_card()
	for c in root.get_children():
		root.remove_child(c)
		c.queue_free()
	hud_draw = null

func _box(tex: String, margin := 26) -> StyleBoxTexture:
	var s := StyleBoxTexture.new()
	s.texture = load("res://art/%s.png" % tex)
	s.set_texture_margin_all(margin)
	return s

func _label(text: String, size: int, pos: Vector2, width: float, font: Font = HAND, col := INK, outline := 0) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.size = Vector2(width, size * 1.4)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	if outline:
		l.add_theme_color_override("font_outline_color", INK)
		l.add_theme_constant_override("outline_size", outline)
	root.add_child(l)
	return l

func _button(text: String, pos: Vector2, action: Callable, size := Vector2(380, 66), tex := "button", font_size := 32) -> Button:
	var b := Button.new()
	b.text = text
	b.position = pos
	b.size = size
	b.pivot_offset = size / 2
	b.add_theme_font_override("font", TITLE)
	b.add_theme_font_size_override("font_size", font_size)
	for c in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(c, INK)
	var on := "button_on" if tex == "button" else tex
	b.add_theme_stylebox_override("normal", _box(tex))
	for k in ["hover", "pressed", "hover_pressed"]:
		b.add_theme_stylebox_override(k, _box(on))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	var lift := func(up: bool):
		b.create_tween().tween_property(b, "scale", Vector2.ONE * (1.08 if up else 1.0), 0.1)
		b.add_theme_stylebox_override("normal", _box(on if up else tex))
	b.focus_entered.connect(lift.bind(true))
	b.focus_exited.connect(lift.bind(false))
	b.mouse_entered.connect(b.grab_focus)
	b.pressed.connect(func(): game.sound("post"); action.call())
	root.add_child(b)
	return b

func _card(rect: Rect2, tex := "card") -> void:
	var p := Panel.new()
	p.position = rect.position
	p.size = rect.size
	p.add_theme_stylebox_override("panel", _box(tex))
	root.add_child(p)

func _art(tex: String, pos: Vector2, scale := 1.0) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load("res://art/%s.png" % tex)
	t.position = pos
	t.scale = Vector2.ONE * scale
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(t)
	return t

## Colour returns outwards from this screen position.
func restore_from(at: Vector2) -> void:
	_bloom_at = at / Vector2(1280, 720)
	_bloom = 0.0

func title() -> void:
	_clear()
	var logo := Logo.new()
	logo.still = game.reduced
	root.add_child(logo)
	var sub := _label("Somebody is erasing the world. Deliver the colour.", 34, Vector2(0, 268), 1280, HAND, Color("fff1d6"), 10)
	root.add_child(Runner.new())
	var buttons := [
		_button("BEGIN THE STORY", Vector2(450, 366), game.begin_story),
		_button("CHAPTERS", Vector2(450, 448), game.show_map),
		_button("REDUCED MOTION: " + ("ON" if game.reduced else "OFF"), Vector2(450, 530), func(): pass, Vector2(380, 56), "button", 24),
		_button("ANIMATION ROOM", Vector2(450, 602), game.show_room, Vector2(380, 56), "button", 24),
	]
	var m: Button = buttons[2]
	m.pressed.connect(func(): game.toggle_reduced(); m.text = "REDUCED MOTION: " + ("ON" if game.reduced else "OFF"))
	if not game.reduced:
		sub.modulate.a = 0.0
		sub.create_tween().tween_property(sub, "modulate:a", 1.0, 0.5).set_delay(1.3)
		for i in 4:
			var button: Button = buttons[i]
			var at := button.position
			button.position = at + Vector2(0, 420)
			button.create_tween().tween_property(button, "position", at, 0.55).set_delay(1.4 + i * 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	buttons[1 if game.cleared.has(true) else 0].grab_focus()

func show_intro(after: Callable) -> void:
	_clear()
	intro = Intro.new()
	intro.game = game
	root.add_child(intro)
	intro.finished.connect(func(): intro = null; after.call(), CONNECT_ONE_SHOT | CONNECT_DEFERRED)

func room() -> void:
	_clear()
	var r := AnimRoom.new()
	r.game = game
	root.add_child(r)

## A shelf of five illustrated books; the page behind takes on the chosen one.
func map() -> void:
	_clear()
	backdrop = TextureRect.new()
	backdrop.texture = load("res://art/covers/back0.webp")
	backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(backdrop)
	var shade := ColorRect.new()
	shade.color = Color(0.08, 0.04, 0.08, 0.34)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(shade)
	var head := _label("PICK A CHAPTER", 62, Vector2(0, 48), 1280, TitleCard.FONTS[0], Color("fff1d6"), 18)
	var name_tag := _label("", 44, Vector2(0, 548), 1280, TitleCard.FONTS[0], Color("fff1d6"), 14)
	var info := _label("", 28, Vector2(0, 610), 1280, HAND, Color("fff1d6"), 8)
	var first: Button
	for i in 5:
		var at := Vector2(30 + i * 247, 190)
		var b := Button.new()
		b.position = at
		b.size = Vector2(232, 300)
		b.pivot_offset = b.size / 2
		for k in ["normal", "hover", "pressed", "focus", "hover_pressed"]:
			b.add_theme_stylebox_override(k, StyleBoxEmpty.new())
		var cover := TextureRect.new()
		cover.texture = load("res://art/covers/cover%d.png" % i)
		cover.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(cover)
		var badge := Control.new()
		badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
		badge.draw.connect(_draw_badge.bind(badge, i))
		b.add_child(badge)
		root.add_child(b)
		var lift := func(up: bool):
			var t := b.create_tween().set_parallel().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			t.tween_property(b, "scale", Vector2.ONE * (1.12 if up else 1.0), 0.25)
			t.tween_property(b, "position:y", at.y - (22.0 if up else 0.0), 0.25)
			t.tween_property(b, "rotation", (-0.025 if i % 2 else 0.025) if up else 0.0, 0.25)
			if up:
				b.move_to_front()
				name_tag.text = game.NAMES[i]
				name_tag.add_theme_font_override("font", TitleCard.FONTS[i])
				name_tag.add_theme_font_size_override("font_size", [46, 28, 46, 52, 38][i])
				info.text = "%s     Boss: %s     %s" % [game.BLURB[i], game.BOSS_NAMES[i], _best(i)]
				backdrop.texture = load("res://art/w%d/sky.webp" % i if i else "res://art/covers/back0.webp")
				backdrop.modulate.a = 0.3
				backdrop.create_tween().tween_property(backdrop, "modulate:a", 1.0, 0.35)
		b.focus_entered.connect(lift.bind(true))
		b.focus_exited.connect(lift.bind(false))
		b.mouse_entered.connect(b.grab_focus)
		b.pressed.connect(func(): game.sound("post"); game.choose_difficulty(game.play.bind(i), game.show_map))
		if not game.reduced:
			b.position.y = 760
			b.create_tween().tween_property(b, "position:y", at.y, 0.5).set_delay(0.08 * i).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		if not first:
			first = b
	_button("BACK", Vector2(540, 658), game.show_title, Vector2(200, 50), "button", 24)
	head.move_to_front()
	name_tag.move_to_front()
	info.move_to_front()
	first.grab_focus()

## Best time on the difficulty last played, if there is one.
func _best(i: int) -> String:
	var t: float = game.records[game.difficulty].time[i]
	if t <= 0.0:
		return ""
	return "Best (%s) %d:%02d" % [game.rules.title, int(t) / 60, int(t) % 60]

## Four books on a lectern: one for each way of telling the story.
func choose(picked: Callable, back: Callable) -> void:
	_clear()
	var bg := TextureRect.new()
	bg.texture = load("res://art/covers/back0.webp")
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(bg)
	var shade := ColorRect.new()
	shade.color = Color(0.03, 0.05, 0.07, 0.55)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(shade)
	_label("HOW SHALL THE STORY GO?", 52, Vector2(0, 14), 1280, TitleCard.FONTS[0], Color("fff1d6"), 16)
	var tagline := _label("", 32, Vector2(0, 458), 1280, HAND, Color("ffe6ae"), 10)
	var lines := _label("", 25, Vector2(140, 500), 1000, HAND, Color("fff1d6"), 8)
	lines.size.y = 90
	var books: Array[Button] = []
	for d in 4:
		var mode: Difficulty = load("res://difficulty/%d.tres" % d)
		var at := Vector2(70 + d * 295, 102)
		var b := Button.new()
		b.position = at
		b.size = Vector2(256, 350)
		b.pivot_offset = b.size / 2
		for k in ["normal", "hover", "pressed", "focus", "hover_pressed"]:
			b.add_theme_stylebox_override(k, StyleBoxEmpty.new())
		var cover := TextureRect.new()
		cover.texture = load("res://art/covers/mode%d.webp" % d)
		cover.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(cover)
		var marks := Control.new()
		marks.mouse_filter = Control.MOUSE_FILTER_IGNORE
		marks.draw.connect(_draw_mode.bind(marks, mode))
		b.add_child(marks)
		root.add_child(b)
		books.append(b)
		var lift := func(up: bool):
			var t := b.create_tween().set_parallel().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			t.tween_property(b, "scale", Vector2.ONE * (1.1 if up else 0.94), 0.25)
			t.tween_property(b, "position:y", at.y - (16.0 if up else 0.0), 0.25)
			t.tween_property(b, "rotation", (-0.02 if d % 2 else 0.02) if up else 0.0, 0.25)
			b.modulate = Color.WHITE if up else Color(0.72, 0.72, 0.78)
			if up:
				b.move_to_front()
				tagline.text = mode.tagline
				lines.text = mode.lines
		b.focus_entered.connect(lift.bind(true))
		b.focus_exited.connect(lift.bind(false))
		b.mouse_entered.connect(b.grab_focus)
		b.pressed.connect(func(): game.sound("page"); picked.call(d))
		b.scale = Vector2.ONE * 0.94
		b.modulate = Color(0.72, 0.72, 0.78)
		if not game.reduced:
			b.position.y = 780
			b.create_tween().tween_property(b, "position:y", at.y, 0.5).set_delay(0.09 * d).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_button("BACK", Vector2(540, 652), back, Vector2(200, 50), "button", 24)
	books[game.difficulty].grab_focus()

## Title, hearts and the stamps earned in this book.
func _draw_mode(on: Control, mode: Difficulty) -> void:
	var font: Font = TitleCard.FONTS[0]
	var size := 30 if mode.title.length() < 12 else 24
	var tw := font.get_string_size(mode.title, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	on.draw_string_outline(font, Vector2(128 - tw / 2, 52), mode.title, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 10, INK)
	on.draw_string(font, Vector2(128 - tw / 2, 52), mode.title, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color("fff1d6"))
	var heart: Texture2D = game.view.tex("w0/heart1")
	for i in mode.hearts:
		on.draw_texture_rect(heart, Rect2(128 - mode.hearts * 19 + i * 38, 296, 36, 36), false)
	var rec: Dictionary = game.records[mode.index]
	var n := 0
	for i in 5:
		if rec.cleared[i]:
			n += 1
	if n > 0:
		_stamp(on, Vector2(196, 96), "%d/5" % n, Color("d8402c"))
	if rec.seal:
		_stamp(on, Vector2(60, 250), "SEAL", Color("c8901c"))
	if rec.flawless.has(true):
		_stamp(on, Vector2(196, 250), "PURE", Color("2f8f78"))

func _stamp(on: Control, at: Vector2, text: String, col: Color) -> void:
	on.draw_set_transform(at, -0.2)
	on.draw_circle(Vector2.ZERO, 33, Color("f6ecd2"))
	on.draw_arc(Vector2.ZERO, 33, 0, TAU, 32, col, 5.0, true)
	on.draw_arc(Vector2.ZERO, 26, 0, TAU, 32, col, 2.0, true)
	var w := TITLE.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
	on.draw_string(TITLE, Vector2(-w / 2, 8), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, col)
	on.draw_set_transform(Vector2.ZERO)

## Progress on a cover: colour pages as stars, a ribbon once delivered.
func _draw_badge(on: Control, i: int) -> void:
	for k in 3:
		var c := Vector2(86 + k * 30, 276)
		var pts := PackedVector2Array()
		for j in 10:
			pts.append(c + Vector2.from_angle(j * PI / 5.0 - PI / 2.0) * (13.0 if j % 2 == 0 else 6.0))
		on.draw_colored_polygon(pts, Color("ffd23a") if k < game.best_pages[i] else Color(0.1, 0.07, 0.1, 0.85))
		pts.append(pts[0])
		on.draw_polyline(pts, Color("140d14"), 3.0, true)
	on.draw_string_outline(TitleCard.FONTS[0], Vector2(22, 48), str(i + 1), HORIZONTAL_ALIGNMENT_LEFT, -1, 36, 10, Color("140d14"))
	on.draw_string(TitleCard.FONTS[0], Vector2(22, 48), str(i + 1), HORIZONTAL_ALIGNMENT_LEFT, -1, 36, Color("fff1d6"))
	if game.cleared[i]:
		var ribbon := PackedVector2Array([Vector2(186, -4), Vector2(218, -4), Vector2(218, 86), Vector2(202, 70), Vector2(186, 86)])
		on.draw_colored_polygon(ribbon, Color("d8402c"))
		ribbon.append(ribbon[0])
		on.draw_polyline(ribbon, Color("140d14"), 4.0)
		on.draw_circle(Vector2(202, 36), 9, Color("fff1d6"))

func hud() -> void:
	_clear()
	hud_draw = Control.new()
	hud_draw.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud_draw.draw.connect(_draw_hud)
	root.add_child(hud_draw)

func _process(delta: float) -> void:
	if _wipe > 0.0:
		_wipe = maxf(0.0, _wipe - delta / 0.75)
		(wipe.material as ShaderMaterial).set_shader_parameter("p", _wipe)
		wipe.visible = _wipe > 0.0
	var mat: ShaderMaterial = overlay.material
	page.off = game.reduced
	mat.set_shader_parameter("style", game.sim.level.world)
	var taken: bool = game.state == "play" and game.sim.boss_active()
	if taken:
		_drain = move_toward(_drain, 0.6, delta * 0.8)
		_bloom = 0.0
	elif _drain > 0.0 and game.state in ["play", "done"] and game.sim.level.has("boss") and game.sim.bhp <= 0:
		_bloom += delta * 1.1
		if _bloom > 2.4:
			_drain = 0.0
	else:
		_drain = 0.0
		_bloom = 0.0
	mat.set_shader_parameter("drain", _drain)
	mat.set_shader_parameter("bloom", _bloom)
	mat.set_shader_parameter("bloom_at", _bloom_at)
	mat.set_shader_parameter("frame", 0.0 if game.reduced else floorf(Time.get_ticks_msec() / 83.0))
	if is_instance_valid(hud_draw):
		hud_draw.queue_redraw()

func _draw_hud() -> void:
	var sim: Sim = game.sim
	if sim.boss_active():
		var w: int = game.world
		var n := sim.boss_max()
		var font: Font = TitleCard.FONTS[w]
		var size: int = [30, 16, 30, 30, 26][w]
		var name: String = game.BOSS_NAMES[w]
		var tw := font.get_string_size(name, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
		var at := Vector2(640, 672)
		hud_draw.draw_string_outline(font, at + Vector2(-tw / 2, -14), name, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 10, INK)
		hud_draw.draw_string(font, at + Vector2(-tw / 2, -14), name, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color("fff1d6"))
		var seg := 420.0 / n
		var frame: Color = [Color("f3dfb4"), Color("e8a03a"), Color("f1e6cc"), Color("ffffff"), Color("f4cd62")][w]
		var fill: Color = [Color("d8402c"), Color("e0324a"), Color("c8372d"), Color("ee4a3c"), Color("e87a96")][w]
		hud_draw.draw_rect(Rect2(at.x - 218, at.y - 4, 436, 28), INK)
		hud_draw.draw_rect(Rect2(at.x - 214, at.y, 428, 20), frame)
		for i in n:
			hud_draw.draw_rect(Rect2(at.x - 210 + i * seg + 2, at.y + 4, seg - 4, 12), fill if i < sim.bhp else Color(0, 0, 0, 0.35))
	for i in game.rules.hearts:
		var t: Texture2D = game.view.art("heart%d" % (1 if i < game.hp else 0))
		hud_draw.draw_texture(t, Vector2(26 + i * 58, 20 + (sin(game.view.clock * 5.0) * 2.0 if game.hp == 1 else 0.0)))
	hud_draw.draw_texture_rect(game.view.art("drop0"), Rect2(1070, 22, 52, 52), false)
	hud_draw.draw_string_outline(TITLE, Vector2(1126, 66), str(game.drops), HORIZONTAL_ALIGNMENT_LEFT, -1, 44, 12, INK)
	hud_draw.draw_string(TITLE, Vector2(1126, 66), str(game.drops), HORIZONTAL_ALIGNMENT_LEFT, -1, 44, Color("fff1d6"))
	for i in 3:
		var t: Texture2D = game.view.art("page")
		hud_draw.draw_texture_rect(t, Rect2(560 + i * 56, 14, 52, 57), false, Color.WHITE if i < game.pages else Color(0.45, 0.45, 0.5, 0.6))
	var mode: String = game.rules.title.to_upper()
	hud_draw.draw_string_outline(HAND, Vector2(30, 112), mode, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, 8, INK)
	hud_draw.draw_string(HAND, Vector2(30, 112), mode, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, game.rules.colour.lightened(0.3))

func pause() -> void:
	_clear()
	_card(Rect2(350, 90, 580, 540))
	_label("BOOKMARKED", 80, Vector2(350, 130), 580, TITLE)
	_button("KEEP READING", Vector2(450, 260), game.set_pause.bind(false)).grab_focus()
	_button("BACK TO LAST CHECKPOINT", Vector2(450, 340), func():
		game.set_pause(false)
		game.respawn())
	_button("RESTART CHAPTER", Vector2(450, 420), game.play.bind(game.world))
	_button("CHAPTER SELECT", Vector2(450, 500), game.show_map)

func complete() -> void:
	_clear()
	var last: bool = game.world == 4
	_card(Rect2(330, 80, 620, 560))
	_label("COLOUR RETURNS!" if last else "DELIVERED!", 82, Vector2(330, 115), 620, TITLE)
	var secs := int(game.play_time)
	var found: int = game.pages
	_label("Time %d:%02d     Ink drops %d\nColour pages %d/3     %s" % [secs / 60, secs % 60, game.drops, found, game.rules.title], 34, Vector2(330, 222), 620).size.y = 110
	if not game.new_stamps.is_empty():
		_label("New stamp: " + ", ".join(game.new_stamps), 28, Vector2(330, 322), 620, TITLE, Color("a8321f"))
	if game.world == 0:
		var frames := Flipbook.courier()
		var pic := TextureRect.new()
		pic.texture = frames.get_frame_texture("celebrate", frames.get_frame_count("celebrate") - 1)
		pic.position = Vector2(640, 498) - Flipbook.courier_anchor()
		root.add_child(pic)
	var h: TextureRect = null
	if game.world != 0:
		h = _art("w%d/hero_victory3" % game.world, Vector2(520, 320) if game.world != 1 else Vector2(520, 330), 0.5 if game.world != 1 else 1.0)
	if game.world == 1:
		h.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if last:
		_button("CHAPTER SELECT", Vector2(450, 540), game.show_map).grab_focus()
	else:
		_button("NEXT CHAPTER", Vector2(450, 500), game.choose_difficulty.bind(game.play.bind(game.world + 1), game.show_map)).grab_focus()
		_button("CHAPTER SELECT", Vector2(450, 572), game.show_map, Vector2(380, 56), "button", 26)
