class_name Hud
extends CanvasLayer
## Title card, hint strip, pause menu and ending card, styled as comic lettering.

signal started
signal resume_requested
signal restart_room_requested
signal restart_all_requested
signal motion_toggled

const TITLE := preload("res://fonts/Bangers-Regular.ttf")
const HAND := preload("res://fonts/PatrickHand-Regular.ttf")

var hint: Label
var _panel: PanelContainer
var _box: VBoxContainer
var motion_button: Button

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	hint = _label("", HAND, 28)
	hint.add_theme_stylebox_override("normal", _style(Ink.PAPER, 3))
	hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	hint.grow_horizontal = Control.GROW_DIRECTION_BOTH
	hint.offset_top = 118
	hint.offset_bottom = 162
	hint.visible = false
	add_child(hint)

func _style(fill: Color, border: int) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fill
	s.border_color = Ink.BLACK
	s.set_border_width_all(border)
	s.shadow_color = Ink.BLACK
	s.shadow_size = 1
	s.shadow_offset = Vector2(7, 7)
	s.content_margin_left = 22
	s.content_margin_right = 22
	s.content_margin_top = 8
	s.content_margin_bottom = 8
	return s

func _label(text: String, font: Font, size: int) -> Label:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", Ink.BLACK)
	return l

func _button(text: String, action: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.add_theme_font_override("font", TITLE)
	b.add_theme_font_size_override("font_size", 30)
	for c in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]:
		b.add_theme_color_override(c, Ink.BLACK)
	b.add_theme_stylebox_override("normal", _style(Color.WHITE, 3))
	b.add_theme_stylebox_override("hover", _style(Color("f7c44c"), 4))
	b.add_theme_stylebox_override("pressed", _style(Color("f7c44c"), 4))
	var focus := _style(Color(0, 0, 0, 0), 6)
	focus.border_color = Ink.RED
	focus.shadow_size = 0
	b.add_theme_stylebox_override("focus", focus)
	b.pressed.connect(action)
	_box.add_child(b)
	return b

func _card(title: String, body: String) -> void:
	close()
	_panel = PanelContainer.new()
	_panel.add_theme_stylebox_override("panel", _style(Ink.PAPER, 8))
	_panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	_box = VBoxContainer.new()
	_box.add_theme_constant_override("separation", 16)
	_box.custom_minimum_size.x = 540
	_panel.add_child(_box)
	_box.add_child(_label(title, TITLE, 84))
	_box.add_child(_label(body, HAND, 28))
	add_child(_panel)

func close() -> void:
	if is_instance_valid(_panel):
		_panel.queue_free()
		_panel = null

func show_title(reduced: bool) -> void:
	_card("INKBOUND", "Somebody is erasing the pages.\nCarry the last drop of colour.\n\nMove: A D / arrows / stick     Jump: Space / A\nTalk: E / Y     Dash: Shift / X     Pause: Esc / Start")
	_button("OPEN THE COMIC", func(): started.emit()).grab_focus()
	motion_button = _button(_motion_text(reduced), func(): motion_toggled.emit())

func show_pause(reduced: bool) -> void:
	_card("HOLD THAT PAGE", "")
	_button("KEEP READING", func(): resume_requested.emit()).grab_focus()
	_button("RESTART PANEL", func(): restart_room_requested.emit())
	motion_button = _button(_motion_text(reduced), func(): motion_toggled.emit())
	_button("START THE COMIC OVER", func(): restart_all_requested.emit())

func show_end(seconds: float, falls: int) -> void:
	_card("COLOUR RETURNS!", "Delivered in %d:%02d with %d smudge%s.\nEnd of issue one." % [int(seconds) / 60, int(seconds) % 60, falls, "" if falls == 1 else "s"])
	_button("READ IT AGAIN", func(): restart_all_requested.emit()).grab_focus()

func set_motion_label(reduced: bool) -> void:
	motion_button.text = _motion_text(reduced)

func _motion_text(reduced: bool) -> String:
	return "REDUCED MOTION: " + ("ON" if reduced else "OFF")
