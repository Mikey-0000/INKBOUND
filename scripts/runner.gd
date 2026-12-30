class_name Runner
extends Control
## The courier running onto the title page, skidding up and waving a letter.

var age := 0.0

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	Flipbook.courier("cine")

func _process(delta: float) -> void:
	age += delta
	queue_redraw()

func _draw() -> void:
	var f := Flipbook.courier("cine")
	var u := clampf(age / 1.6, 0.0, 1.0)
	var x := lerpf(-260.0, 230.0, 1.0 - pow(1.0 - u, 3.0))
	var anim := "run"
	var t := age
	if age >= 1.6:
		var rest := fmod(age - 1.6, 9.0)
		var wave := Flipbook.length(f, "wave")
		var look := Flipbook.length(f, "idle_look")
		if rest < wave:
			anim = "wave"
			t = rest
		elif rest < wave + 2.5:
			anim = "determined"
			t = rest - wave
		else:
			anim = "idle_look"
			t = minf(rest - wave - 2.5, look - 0.01)
	Flipbook.draw_courier(self, anim, Flipbook.index(f, anim, t), Vector2(x, 660), 0.95, 1.0, 1.0, Color.WHITE, "cine")
