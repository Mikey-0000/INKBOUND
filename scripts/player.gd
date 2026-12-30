class_name Player
extends CharacterBody2D
## Courier movement. Every tuning value is exported.

@export var run_speed := 340.0
@export var acceleration := 2600.0
@export var deceleration := 3200.0
@export var gravity := 1800.0
@export var fall_multiplier := 1.25
@export var jump_speed := 700.0
@export var jump_cut := 0.45
@export var coyote_time := 0.10
@export var jump_buffer := 0.12
@export var dash_speed := 900.0
@export var dash_time := 0.18

var has_dash := false
var reduced_motion := false
var facing := 1.0
var frozen := false
var _coyote := 0.0
var _buffer := 0.0
var _dash := 0.0
var _dash_ready := true
var _anim := 0.0

func reset(at: Vector2) -> void:
	position = at
	velocity = Vector2.ZERO
	_dash = 0.0
	_buffer = 0.0
	_coyote = 0.0
	_dash_ready = true

func _physics_process(delta: float) -> void:
	if frozen:
		return
	var axis := Input.get_axis("left", "right")
	if axis != 0.0:
		facing = signf(axis)
	if is_on_floor():
		_coyote = coyote_time
		_dash_ready = true
	else:
		_coyote -= delta
	_buffer -= delta
	if Input.is_action_just_pressed("jump"):
		_buffer = jump_buffer
	if Input.is_action_just_pressed("dash") and has_dash and _dash_ready and _dash <= 0.0:
		_dash = dash_time
		_dash_ready = false
	if _dash > 0.0:
		_dash -= delta
		velocity = Vector2(facing * dash_speed, 0)
		if _dash <= 0.0:
			velocity.x = facing * run_speed
	else:
		var rate := acceleration if axis != 0.0 else deceleration
		velocity.x = move_toward(velocity.x, axis * run_speed, rate * delta)
		velocity.y += gravity * (fall_multiplier if velocity.y > 0.0 else 1.0) * delta
		velocity.y = minf(velocity.y, 1100.0)
		if _buffer > 0.0 and _coyote > 0.0:
			velocity.y = -jump_speed
			_buffer = 0.0
			_coyote = 0.0
		if Input.is_action_just_released("jump") and velocity.y < 0.0:
			velocity.y *= jump_cut
	move_and_slide()
	_anim += delta * (absf(velocity.x) / 26.0 if is_on_floor() else 4.0)
	queue_redraw()

## Placeholder character art: idle, run, jump, fall and dash poses drawn in code.
func _draw() -> void:
	var f := facing
	var air := not is_on_floor()
	var run := is_on_floor() and absf(velocity.x) > 20.0
	var s := sin(_anim) if run else 0.0
	var bob := absf(s) * -3.0 if run else (sin(_anim) * 1.2 if not air else 0.0)
	if _dash > 0.0:
		if not reduced_motion:
			for i in 4:
				draw_line(Vector2(-f * 26, -44 + i * 11), Vector2(-f * (70 + i * 9), -44 + i * 11), Ink.BLACK, 3)
		draw_set_transform(Vector2.ZERO, 0, Vector2(1.3, 0.8))
	var hip := Vector2(0, -18 + bob)
	var feet := [Vector2(-7 + s * 13, 0), Vector2(7 - s * 13, 0)]
	if air:
		feet = [Vector2(-10 * f, -8 if velocity.y < 0 else -2), Vector2(11 * f, -14 if velocity.y < 0 else -4)]
	for foot in feet:
		draw_line(hip, foot, Ink.BLACK, 6, true)
		draw_circle(foot, 4, Ink.BLACK)
	var wave := sin(_anim * 1.7) * 5.0
	var trail := clampf(absf(velocity.x) / run_speed, 0.25, 1.0)
	var neck := Vector2(2 * f, -38 + bob)
	draw_colored_polygon(PackedVector2Array([neck, neck + Vector2(-f * 38 * trail, -4 + wave), neck + Vector2(-f * 30 * trail, 9 + wave), neck + Vector2(0, 8)]), Ink.RED)
	Ink.blob(self, PackedVector2Array([Vector2(-12, -38 + bob), Vector2(12, -38 + bob), Vector2(15, -16 + bob), Vector2(-15, -16 + bob)]), Ink.BLACK)
	Ink.box(self, Rect2(-f * 16 - 7, -28 + bob, 14, 12), Ink.PAPER, Ink.BLACK, 2.5)
	var head := Vector2(2 * f, -48 + bob)
	Ink.blob(self, Ink.ellipse(head, 12, 12), Ink.PAPER, Ink.BLACK, 3.5)
	draw_colored_polygon(PackedVector2Array([head + Vector2(-13, -4), head + Vector2(-6, -15), head + Vector2(9, -13), head + Vector2(13 * f, -6), head + Vector2(18 * f, -3)]), Ink.BLACK)
	draw_circle(head + Vector2(5 * f, 1), 2.2, Ink.BLACK)
	draw_line(Vector2(-13, -38 + bob), Vector2(13, -38 + bob), Ink.RED, 6)
