class_name Runner
extends Control
## The courier jogging across the title page with a letter to deliver.

var age := 0.0
var frames: Array[Texture2D] = []      ## held so they stay alive between draws

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i in 12:
		frames.append(load("res://art/intro/run%d.png" % i))

func _process(delta: float) -> void:
	age += delta
	queue_redraw()

func _draw() -> void:
	var t := frames[int(age * 14.0) % 12]
	var x := lerpf(-260.0, 210.0, 1.0 - pow(1.0 - clampf(age / 1.6, 0.0, 1.0), 3.0))
	draw_set_transform(Vector2(x, 600), 0.0, Vector2.ONE * 0.62)
	draw_texture(t, Vector2(-230, -330))
