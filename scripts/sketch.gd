class_name Sketch
extends CanvasLayer
## Turns the erased stretch of the page into rough pencil, and paints it back.

const CODE := """shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, filter_linear;
uniform float erase_edge = 2.0;
uniform float paint_edge = -1.0;
uniform vec2 hero = vec2(-9.0);
uniform float boil = 0.0;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float lum(vec2 uv) { return dot(texture(screen, uv).rgb, vec3(0.3, 0.59, 0.11)); }
void fragment() {
	vec2 uv = SCREEN_UV;
	float ragged = (noise(uv * vec2(9.0, 16.0)) - 0.5) * 0.09 + (noise(uv * vec2(30.0, 55.0)) - 0.5) * 0.025;
	float x = uv.x + ragged;
	bool erased = x > erase_edge && x > paint_edge;
	vec4 col = vec4(0.0);
	// the courier keeps his own colour
	float keep = smoothstep(0.052, 0.085, length((uv - hero) * vec2(1.6, 1.0)));
	if (erased && keep > 0.001) {
		vec2 px = vec2(1.6 / 1280.0, 1.6 / 720.0);
		vec2 jit = (vec2(noise(uv * 60.0 + boil), noise(uv * 60.0 - boil)) - 0.5) * px * 2.6;
		vec2 p = uv + jit;
		float gx = lum(p + vec2(px.x, 0)) - lum(p - vec2(px.x, 0));
		float gy = lum(p + vec2(0, px.y)) - lum(p - vec2(0, px.y));
		float line = smoothstep(0.09, 0.3, length(vec2(gx, gy)));
		float l = lum(uv);
		vec2 s = uv * vec2(1280.0, 720.0) + boil * 13.0;
		float hatch = step(0.72, fract((s.x + s.y * 1.3) / 9.0 + noise(s / 23.0) * 0.5)) * step(l, 0.52);
		float cross_h = step(0.78, fract((s.x - s.y) / 8.0)) * step(l, 0.3);
		vec3 paper = vec3(0.945, 0.915, 0.83) - noise(s / 2.5) * 0.06 - (1.0 - l) * 0.1;
		vec3 pencil = vec3(0.23, 0.21, 0.24);
		vec3 c = mix(paper, pencil, clamp(line * 0.95 + hatch * 0.35 + cross_h * 0.3, 0.0, 1.0));
		col = vec4(c, keep);
	}
	// the wet edge where paint meets pencil
	float d = x - paint_edge;
	if (paint_edge > -0.2 && paint_edge < 1.2 && d > -0.035 && d < 0.02) {
		float band = floor(fract(uv.y * 2.3 + noise(uv * 7.0) * 0.6) * 5.0);
		vec3 ink = band < 1.0 ? vec3(0.86, 0.25, 0.17) : band < 2.0 ? vec3(0.95, 0.76, 0.23) : band < 3.0 ? vec3(0.31, 0.7, 0.69) : band < 4.0 ? vec3(0.58, 0.71, 0.36) : vec3(0.91, 0.48, 0.59);
		col = vec4(ink, (1.0 - smoothstep(0.0, 0.02, d)) * smoothstep(-0.035, -0.012, d) * keep);
	}
	// the rubbed edge
	float e = x - erase_edge;
	if (erase_edge > 0.0 && erase_edge < 1.0 && abs(e) < 0.008 && x > paint_edge) col = vec4(0.93, 0.56, 0.66, 0.9);
	COLOR = col;
}"""

var view
var on := false
var erase_world := 99999.0
var paint_world := -99999.0
var _rect: ColorRect
var _top: Node2D            ## the eraser and brush stay in full colour, above the pencil
var tools: Callable

func _ready() -> void:
	layer = 1
	_rect = ColorRect.new()
	_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := Shader.new()
	sh.code = CODE
	var m := ShaderMaterial.new()
	m.shader = sh
	_rect.material = m
	_rect.visible = false
	add_child(_rect)
	_top = Node2D.new()
	_top.draw.connect(func(): tools.call(_top))
	add_child(_top)

func _uv(world_x: float) -> float:
	return (view.position.x + (world_x - view.cam) * view.scale.x) / 1280.0

func _process(_delta: float) -> void:
	_rect.visible = on and view.game.state == "play"
	_top.scale = view.scale
	_top.position = view.position - Vector2(view.cam * view.scale.x, 0)
	_top.visible = view.game.state == "play"
	_top.queue_redraw()
	if not _rect.visible:
		return
	var m := _rect.material as ShaderMaterial
	var sim: Sim = view.game.sim
	m.set_shader_parameter("erase_edge", _uv(erase_world))
	m.set_shader_parameter("paint_edge", _uv(paint_world))
	m.set_shader_parameter("hero", (view.position + Vector2(sim.x - view.cam, sim.y - 20.0) * view.scale.x) / Vector2(1280, 720))
	m.set_shader_parameter("boil", 0.0 if view.game.reduced else floorf(Time.get_ticks_msec() / 110.0))
