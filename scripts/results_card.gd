class_name ResultsCard
extends Control
## The end of a chapter, sent as a postcard: a living picture on one side, the
## delivery slip on the other, with stamps thumped down for anything new.

const CREAM := Color("fde9c9")
const RED := Color("ee3b2b")
const DARK := Color("17111f")

var game
var still := false
var age := 0.0
var rows: Array[InkButton] = []
var picture: Diorama
var _card: Control
var _face: Control
var _landed := 0
var _hop := 0.9

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var shade := ColorRect.new()
	shade.color = Color(0.05, 0.03, 0.08, 0.8)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	_card = Control.new()
	_card.draw.connect(_draw_card)
	add_child(_card)
	picture = Diorama.new()
	picture.game = game
	picture.still = still
	picture.w = game.world
	picture.position = Vector2(122, 70)
	_card.add_child(picture)
	_face = Control.new()
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.draw.connect(_draw_slip)
	_card.add_child(_face)
	var last: bool = game.world == 4
	var entries := []
	if not last:
		entries.append(["Next", "NEXT CHAPTER", game.choose_difficulty.bind(game.play.bind(game.world + 1), game.show_map)])
	entries.append(["Again", "PLAY AGAIN", game.play.bind(game.world)])
	entries.append(["Chapters", "CHAPTER SELECT", game.show_map])
	var x := 640.0 - (entries.size() * 330.0 - 30.0) / 2.0
	for i in entries.size():
		var b := InkButton.new()
		b.name = entries[i][0]
		b.words = entries[i][1]
		b.still = still
		b.solid = true
		b.position = Vector2(x + i * 330.0, 602)
		b.size = Vector2(300, 74)
		var act: Callable = entries[i][2]
		b.pressed.connect(func():
			game.sound("post")
			act.call(), CONNECT_DEFERRED)
		add_child(b)
		rows.append(b)
	for i in rows.size():
		rows[i].focus_neighbor_left = rows[i].get_path_to(rows[(i + rows.size() - 1) % rows.size()])
		rows[i].focus_neighbor_right = rows[i].get_path_to(rows[(i + 1) % rows.size()])
	rows[0].grab_focus()
	_place()

func _stamps() -> Array:
	return game.new_stamps

func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	age += delta
	_place()
	if not still:
		_hop -= delta
		if _hop <= 0.0:     # the courier keeps celebrating in the picture
			_hop = 1.7
			picture._jump = 0.0
		var due := clampi(int((age - 1.35) / 0.42) + 1, 0, _stamps().size()) if age > 1.35 else 0
		while _landed < due:
			_landed += 1
			game.sound("post")
	_card.queue_redraw()
	_face.queue_redraw()

func _place() -> void:
	var k := 1.0 if still else clampf(age / 0.45, 0.0, 1.0)
	_card.position = Vector2(0, 760.0 * pow(1.0 - k, 3.0))

func _text(s: String, at: Vector2, px: int, col: Color, width := -1.0, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	_face.draw_string(TitleMenu.SERIF, at, s, align, width, px, col)

func _draw_card() -> void:
	_card.draw_rect(Rect2(112, 62, 1080, 524), Color(0, 0, 0, 0.4))
	_card.draw_rect(Rect2(100, 48, 1080, 524), CREAM)
	_card.draw_rect(Rect2(116, 64, 512, 452), DARK)

## How far a number has counted up.
func _counted(total: int, from: float) -> int:
	return total if still else int(round(total * clampf((age - from) / 0.6, 0.0, 1.0)))

func _draw_slip() -> void:
	_face.draw_rect(Rect2(122, 70, 500, 440), DARK, false, 3.0)
	_text("Greetings from %s" % str(game.NAMES[game.world]), Vector2(116, 550), 24, DARK, 512, HORIZONTAL_ALIGNMENT_CENTER)
	_face.draw_line(Vector2(656, 80), Vector2(656, 540), Color(DARK, 0.35), 2.0)
	_text("Colour returns!" if game.world == 4 else "Delivered!", Vector2(686, 140), 66 if game.world != 4 else 54, RED)
	_text(game.rules.title.to_upper(), Vector2(688, 180), 22, DARK)
	var secs := _counted(int(game.play_time), 0.45)
	var lines := [["Time", "%d:%02d" % [secs / 60, secs % 60]], ["Ink drops", str(_counted(game.drops, 0.65))]]
	for i in lines.size():
		var y := 236.0 + i * 56.0
		_text(lines[i][0], Vector2(688, y), 28, DARK)
		_text(lines[i][1], Vector2(900, y + 2), 36, DARK, 250, HORIZONTAL_ALIGNMENT_RIGHT)
		_face.draw_dashed_line(Vector2(688, y + 16), Vector2(1150, y + 16), Color(DARK, 0.4), 1.5, 6.0)
	_text("Colour pages", Vector2(688, 348), 28, DARK)
	var page: Texture2D = game.view.art("page")
	for i in 3:
		var got: bool = i < game.pages and (still or age > 0.9 + i * 0.14)
		_face.draw_texture_rect(page, Rect2(968 + i * 62, 312, 52, 57), false, Color.WHITE if got else Color(0.2, 0.2, 0.25, 0.25))
	var names := _stamps()
	if names.is_empty():
		_text("No new stamps this time.", Vector2(688, 440), 24, Color(DARK, 0.6))
		return
	for i in names.size():
		var t := 1.0 if still else (age - 1.2 - i * 0.42) / 0.16
		if t <= 0.0:
			continue
		t = minf(t, 1.0)
		var at := Vector2(752 + i * 164, 462 + (i % 2) * 14)
		var col := Color(RED if i != 2 else Color("b9831a"), t)
		_face.draw_set_transform(at, -0.2 + i * 0.17, Vector2.ONE * (1.0 + (1.0 - t) * 1.4))
		_face.draw_arc(Vector2.ZERO, 72, 0, TAU, 48, col, 6.0, true)
		_face.draw_arc(Vector2.ZERO, 62, 0, TAU, 48, col, 2.0, true)
		var words := str(names[i]).split(" ")
		for j in words.size():
			var px := 22
			while TitleMenu.SERIF.get_string_size(words[j], HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > 108.0:
				px -= 1
			_face.draw_string(TitleMenu.SERIF, Vector2(-60, 8 + (j - (words.size() - 1) / 2.0) * 26), words[j], HORIZONTAL_ALIGNMENT_CENTER, 120, px, col)
		_face.draw_set_transform(Vector2.ZERO)
