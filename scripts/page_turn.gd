class_name PageTurn
extends CanvasLayer
## Peels a picture of the old screen away like a page, revealing the new one.

const CODE := """shader_type canvas_item;
uniform float p = 0.0;
void fragment() {
	float edge = 1.12 - p * 1.35 + (UV.y - 0.5) * 0.16 * (1.0 - p);
	float curl = 0.17 * sin(clamp(p, 0.0, 1.0) * 3.14159) + 0.001;
	if (UV.x < edge) {
		vec4 c = texture(TEXTURE, UV);
		c.rgb *= 1.0 - 0.35 * smoothstep(edge - 0.07, edge, UV.x);
		COLOR = c;
	} else if (UV.x < edge + curl) {
		float t = (UV.x - edge) / curl;
		vec3 back = mix(texture(TEXTURE, vec2(edge - t * curl, UV.y)).rgb, vec3(0.96, 0.91, 0.79), 0.86);
		back *= 0.72 + 0.34 * sin(t * 3.0 + 0.3);
		COLOR = vec4(back, 1.0);
	} else {
		float shadow = 0.45 * (1.0 - smoothstep(edge + curl, edge + curl + 0.07, UV.x)) * step(0.001, p);
		COLOR = vec4(0.0, 0.0, 0.0, shadow);
	}
}"""

var sheet: TextureRect
var t := 1.0
var off := false      ## set when reduced motion is on

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 5
	sheet = TextureRect.new()
	sheet.set_anchors_preset(Control.PRESET_FULL_RECT)
	sheet.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := Shader.new()
	sh.code = CODE
	var m := ShaderMaterial.new()
	m.shader = sh
	sheet.material = m
	sheet.visible = false
	add_child(sheet)

## Call before changing what is on screen.
func turn() -> bool:
	if off or DisplayServer.get_name() == "headless":
		return false
	var img := get_viewport().get_texture().get_image()
	if img == null or img.is_empty():
		return false
	sheet.texture = ImageTexture.create_from_image(img)
	(sheet.material as ShaderMaterial).set_shader_parameter("p", 0.0)
	sheet.visible = true
	t = 0.0
	return true

func _process(delta: float) -> void:
	if not sheet.visible:
		return
	t = minf(1.0, t + delta / 0.8)
	(sheet.material as ShaderMaterial).set_shader_parameter("p", t * t * (3.0 - 2.0 * t))
	if t >= 1.0:
		sheet.visible = false
