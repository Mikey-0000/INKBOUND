class_name PauseMenu
extends Control
## The pause screen: a ribbon bookmark slipped into the page, with a note of
## what has been collected so far.

const CREAM := Color("fde9c9")
const RED := Color("ee3b2b")
const DARK := Color("17111f")

var game
var still := false
var age := 0.0
var rows: Array[InkButton] = []
var _ribbon: Control
var _note: Control
var _settings := false

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var shade := ColorRect.new()
	shade.color = Color(0.05, 0.03, 0.08, 0.62)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	_ribbon = Control.new()
	_ribbon.draw.connect(_draw_ribbon)
	add_child(_ribbon)
	_note = Control.new()
	_note.draw.connect(_draw_note)
	add_child(_note)
	_list(false)
	_place()

func _list(settings: bool) -> void:
	_settings = settings
	for b in rows:
		_ribbon.remove_child(b)
		b.queue_free()
	rows.clear()
	var entries: Array
	if settings:
		entries = [
			["Motion", "REDUCED MOTION: " + ("ON" if game.reduced else "OFF"), _toggle_motion],
			["Sound", "SOUND: " + ("OFF" if AudioServer.is_bus_mute(0) else "ON"), _toggle_sound],
			["Back", "BACK", _list.bind(false)]]
	else:
		entries = [
			["Keep", "KEEP READING", game.set_pause.bind(false)],
			["Checkpoint", "LAST CHECKPOINT", func():
				game.set_pause(false)
				game.respawn()],
			["Restart", "RESTART CHAPTER", game.play.bind(game.world)],
			["Settings", "SETTINGS", _list.bind(true)],
			["Chapters", "CHAPTER SELECT", game.show_map]]
	for i in entries.size():
		var b := InkButton.new()
		b.name = entries[i][0]
		b.words = entries[i][1]
		b.still = still
		b.position = Vector2(135, 168 + i * 88)
		b.size = Vector2(340, 66)
		var act: Callable = entries[i][2]
		b.pressed.connect(func():
			game.sound("post")
			act.call(), CONNECT_DEFERRED)
		_ribbon.add_child(b)
		rows.append(b)
	for i in rows.size():
		rows[i].focus_neighbor_top = rows[i].get_path_to(rows[(i + rows.size() - 1) % rows.size()])
		rows[i].focus_neighbor_bottom = rows[i].get_path_to(rows[(i + 1) % rows.size()])
	rows[0].grab_focus()

func _toggle_motion() -> void:
	game.toggle_reduced()
	still = game.reduced
	_list(true)

func _toggle_sound() -> void:
	AudioServer.set_bus_mute(0, not AudioServer.is_bus_mute(0))
	_list(true)
	rows[1].grab_focus()

func _process(delta: float) -> void:
	age += minf(delta, 0.05)
	_place()
	_ribbon.queue_redraw()
	_note.queue_redraw()

## The ribbon drops from the top edge and the note slides in from the side.
func _place() -> void:
	var k := 1.0 if still else clampf(age / 0.32, 0.0, 1.0)
	var e := 1.0 - pow(1.0 - k, 3.0)
	_ribbon.position = Vector2(0, -720.0 * (1.0 - e))
	_note.position = Vector2(660.0 * (1.0 - e), 0)

func _text(on: Control, s: String, at: Vector2, px: int, col: Color, width := -1.0, align := HORIZONTAL_ALIGNMENT_LEFT, font: Font = TitleMenu.SERIF) -> void:
	on.draw_string(font, at, s, align, width, px, col)

func _draw_ribbon() -> void:
	var sway := 0.0 if still else sin(age * 1.6) * 4.0
	var shape := PackedVector2Array([Vector2(105, -10), Vector2(505, -10), Vector2(505, 692 + sway), Vector2(305, 640), Vector2(105, 692 - sway)])
	var shadow := PackedVector2Array()
	for p in shape:
		shadow.append(p + Vector2(10, 10))
	_ribbon.draw_colored_polygon(shadow, Color(0, 0, 0, 0.35))
	_ribbon.draw_colored_polygon(shape, DARK)
	shape.append(shape[0])
	_ribbon.draw_polyline(shape, CREAM, 3.0, true)
	_ribbon.draw_rect(Rect2(108, 0, 394, 26), RED)
	_ribbon.draw_line(Vector2(122, 30), Vector2(122, 620), Color(CREAM, 0.25), 1.5)
	_ribbon.draw_line(Vector2(488, 30), Vector2(488, 620), Color(CREAM, 0.25), 1.5)
	_text(_ribbon, "Settings" if _settings else "Bookmarked", Vector2(105, 112), 54, CREAM, 400, HORIZONTAL_ALIGNMENT_CENTER)
	_ribbon.draw_line(Vector2(190, 134), Vector2(420, 134), RED, 4.0, true)

func _draw_note() -> void:
	var sim: Sim = game.sim
	_note.draw_rect(Rect2(632, 112, 540, 500), Color(0, 0, 0, 0.35))
	_note.draw_rect(Rect2(620, 100, 540, 500), CREAM)
	_note.draw_rect(Rect2(636, 116, 508, 468), DARK, false, 2.0)
	_text(_note, str(sim.level.get("name", game.NAMES[game.world])), Vector2(636, 176), 40, DARK, 508, HORIZONTAL_ALIGNMENT_CENTER)
	_text(_note, game.rules.title.to_upper(), Vector2(636, 210), 22, RED, 508, HORIZONTAL_ALIGNMENT_CENTER)
	_note.draw_line(Vector2(670, 232), Vector2(1110, 232), Color(DARK, 0.4), 1.5)
	var page: Texture2D = game.view.art("page")
	_text(_note, "Colour pages", Vector2(678, 284), 26, DARK)
	for i in 3:
		_note.draw_texture_rect(page, Rect2(912 + i * 62, 246, 50, 55), false, Color.WHITE if i < game.pages else Color(0.2, 0.2, 0.25, 0.28))
	_text(_note, "Ink drops", Vector2(678, 340), 26, DARK)
	_note.draw_texture_rect(game.view.art("drop0"), Rect2(912, 308, 42, 42), false)
	_text(_note, str(game.drops), Vector2(970, 342), 32, DARK)
	_text(_note, "Time", Vector2(678, 392), 26, DARK)
	var secs := int(game.play_time)
	_text(_note, "%d:%02d" % [secs / 60, secs % 60], Vector2(912, 394), 32, DARK)
	_note.draw_line(Vector2(670, 420), Vector2(1110, 420), Color(DARK, 0.4), 1.5)
	var keys := [["A / D", "run"], ["Space", "jump"], ["Q", "draw a ledge"]]
	if sim.level.abilities.get("dash", false):
		keys.append(["Shift", "dash"])
	if sim.level.abilities.get("flip", false):
		keys.append(["E", "flip gravity"])
	if sim.level.abilities.get("glide", false):
		keys.append(["Hold Space", "glide"])
	for i in keys.size():
		var at := Vector2(678 + (i % 2) * 234, 456 + (i / 2) * 40)
		var w := maxf(34.0, TitleMenu.SERIF.get_string_size(keys[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x + 16.0)
		_note.draw_rect(Rect2(at.x, at.y - 22, w, 30), DARK)
		_text(_note, keys[i][0], Vector2(at.x, at.y), 18, CREAM, w, HORIZONTAL_ALIGNMENT_CENTER)
		_text(_note, keys[i][1], Vector2(at.x + w + 10, at.y + 1), 20, DARK)
