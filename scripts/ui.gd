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
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void fragment() {
	vec2 d = UV - 0.5;
	float vig = smoothstep(0.3, 0.82, length(d * vec2(1.0, 0.9)));
	if (style == 0) {
		// old film: flicker, grain and the odd scratch
		float n = hash(floor(UV * vec2(640.0, 360.0)) + frame) - 0.5;
		float line = step(0.93, hash(vec2(frame, 3.0))) * (1.0 - step(0.0012, abs(UV.x - hash(vec2(frame, 7.0)))));
		float flick = (hash(vec2(frame, 1.0)) - 0.5) * 0.035;
		COLOR = vec4(vec3(0.07, 0.03, 0.0) + line * 0.8, clamp(vig * 0.7 + n * 0.09 + flick + line * 0.4, 0.0, 1.0));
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

func title() -> void:
	_clear()
	var l := _label("INKBOUND", 170, Vector2(0, 90), 1280, TITLE, Color("fff1d6"), 34)
	l.add_theme_color_override("font_shadow_color", Color("ef4a32"))
	l.add_theme_constant_override("shadow_offset_x", 9)
	l.add_theme_constant_override("shadow_offset_y", 11)
	_label("Somebody is erasing the world. Deliver the colour.", 36, Vector2(0, 300), 1280, HAND, Color("fff1d6"), 10)
	var hero := _art("w0/hero_run2", Vector2(90, 330), 0.75)
	hero.create_tween().set_loops().tween_property(hero, "position:y", 312.0, 0.5).set_trans(Tween.TRANS_SINE)
	_art("w0/walker_0", Vector2(960, 440), 0.9)
	_button("START READING", Vector2(450, 420), game.show_map).grab_focus()
	var m := _button("REDUCED MOTION: " + ("ON" if game.reduced else "OFF"), Vector2(450, 510), func(): pass)
	m.pressed.connect(func(): game.toggle_reduced(); m.text = "REDUCED MOTION: " + ("ON" if game.reduced else "OFF"))

func map() -> void:
	_clear()
	_label("PICK A CHAPTER", 84, Vector2(0, 40), 1280, TITLE, Color("fff1d6"), 22)
	var spots := [Vector2(60, 200), Vector2(305, 340), Vector2(530, 190), Vector2(755, 350), Vector2(990, 210)]
	var first: Button
	for i in 5:
		var at: Vector2 = spots[i]
		var b := _button("", at, game.play.bind(i), Vector2(230, 220), "ticket%d" % i)
		b.rotation = [-0.05, 0.04, -0.02, 0.05, -0.04][i]
		if not first:
			first = b
		var icon := _art("w%d/walker_0" % i, [Vector2(45, 6), Vector2(46, 14), Vector2(45, 6), Vector2(45, 6), Vector2(45, 14)][i], [0.5, 1.0, 0.5, 0.5, 0.5][i])
		if i == 1:
			icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		var parts := [icon]
		parts.append(_label("%d" % (i + 1), 52, Vector2(8, 0), 50, TITLE, Color("fff1d6"), 12))
		parts.append(_label(BLURBS(i), 22, Vector2(0, 142), 230))
		parts.append(_label("pages %d/3%s" % [game.best_pages[i], "   CLEARED" if game.cleared[i] else ""], 22, Vector2(0, 172), 230))
		for p in parts:
			root.remove_child(p)
			p.mouse_filter = Control.MOUSE_FILTER_IGNORE
			b.add_child(p)
		var n := _label(game.NAMES[i], 30, at + Vector2(-20, 232), 270, TITLE, Color("fff1d6"), 10)
		n.autowrap_mode = TextServer.AUTOWRAP_WORD
		n.size = Vector2(270, 80)
	_button("BACK", Vector2(450, 610), game.show_title)
	first.grab_focus()

func BLURBS(i: int) -> String:
	return game.BLURB[i]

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
	mat.set_shader_parameter("style", game.sim.level.world)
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
	for i in 3:
		var t: Texture2D = game.view.art("heart%d" % (1 if i < game.hp else 0))
		hud_draw.draw_texture(t, Vector2(26 + i * 58, 20 + (sin(game.view.clock * 5.0) * 2.0 if game.hp == 1 else 0.0)))
	hud_draw.draw_texture_rect(game.view.art("drop0"), Rect2(1070, 22, 52, 52), false)
	hud_draw.draw_string_outline(TITLE, Vector2(1126, 66), str(game.drops), HORIZONTAL_ALIGNMENT_LEFT, -1, 44, 12, INK)
	hud_draw.draw_string(TITLE, Vector2(1126, 66), str(game.drops), HORIZONTAL_ALIGNMENT_LEFT, -1, 44, Color("fff1d6"))
	for i in 3:
		var t: Texture2D = game.view.art("page")
		hud_draw.draw_texture_rect(t, Rect2(560 + i * 56, 14, 52, 57), false, Color.WHITE if i < game.pages else Color(0.45, 0.45, 0.5, 0.6))

func pause() -> void:
	_clear()
	_card(Rect2(350, 90, 580, 540))
	_label("BOOKMARKED", 80, Vector2(350, 130), 580, TITLE)
	_button("KEEP READING", Vector2(450, 260), game.set_pause.bind(false)).grab_focus()
	_button("BACK TO LAST POSTBOX", Vector2(450, 340), func(): game.set_pause(false); game.respawn())
	_button("RESTART CHAPTER", Vector2(450, 420), game.play.bind(game.world))
	_button("CHAPTER SELECT", Vector2(450, 500), game.show_map)

func complete() -> void:
	_clear()
	var last: bool = game.world == 4
	_card(Rect2(330, 80, 620, 560))
	_label("COLOUR RETURNS!" if last else "DELIVERED!", 82, Vector2(330, 115), 620, TITLE)
	var secs := int(game.play_time)
	_label("Time %d:%02d     Ink drops %d/%d\nColour pages %d/3" % [secs / 60, secs % 60, game.drops, game.sim.level.inks.size(), game.pages], 34, Vector2(330, 230), 620).size.y = 110
	var h := _art("w%d/hero_jump0" % game.world, Vector2(520, 320) if game.world != 1 else Vector2(520, 330), 0.5 if game.world != 1 else 1.0)
	if game.world == 1:
		h.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if last:
		_button("CHAPTER SELECT", Vector2(450, 540), game.show_map).grab_focus()
	else:
		_button("NEXT CHAPTER", Vector2(450, 500), game.play.bind(game.world + 1)).grab_focus()
		_button("CHAPTER SELECT", Vector2(450, 572), game.show_map, Vector2(380, 56), "button", 26)
