class_name Balloon
extends AnimatableBody2D
## A speech balloon you can stand on. It moves the way its word says.

const HALF := 90.0
@export var home := Vector2.ZERO
@export var drift_range := Vector2(0, 0)
@export var rise_range := Vector2(0, 0)
@export var speed := 130.0

var word := "DRIFT"
var _dir := 1.0

func _ready() -> void:
	sync_to_physics = false
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(HALF * 2, 16)
	shape.shape = rect
	shape.position.y = 8
	shape.one_way_collision = true
	add_child(shape)
	reset()

func reset() -> void:
	position = home
	word = "DRIFT"
	_dir = 1.0
	queue_redraw()

func say_next() -> void:
	word = "RISE" if word == "DRIFT" else "DRIFT"
	_dir = -1.0 if word == "RISE" else 1.0
	queue_redraw()

func _physics_process(delta: float) -> void:
	var axis := 0 if word == "DRIFT" else 1
	var lim := drift_range if word == "DRIFT" else rise_range
	var v := position[axis] + _dir * speed * delta
	if v >= lim.y:
		_dir = -1.0
	elif v <= lim.x:
		_dir = 1.0
	position[axis] = clampf(v, lim.x, lim.y)

func _draw() -> void:
	Ink.blob(self, Ink.ellipse(Vector2(0, 30), HALF + 6, 32, 2.0), Color.WHITE)
	draw_colored_polygon(PackedVector2Array([Vector2(-40, 58), Vector2(-8, 61), Vector2(-52, 86)]), Color.WHITE)
	draw_polyline(PackedVector2Array([Vector2(-40, 59), Vector2(-52, 86), Vector2(-8, 62)]), Ink.BLACK, 4, true)
	draw_line(Vector2(-HALF + 8, 1), Vector2(HALF - 8, 1), Ink.BLACK, 5, true)
	draw_string(preload("res://fonts/Bangers-Regular.ttf"), Vector2(-HALF, 45), word + "!", HORIZONTAL_ALIGNMENT_CENTER, HALF * 2, 40, Ink.BLACK)
