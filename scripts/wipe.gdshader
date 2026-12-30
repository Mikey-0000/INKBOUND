shader_type canvas_item;
// p = 1 covers the screen, 0 is clear. One transition per art style.
uniform float p = 0.0;
uniform int style = 0;
float hash(vec2 q) { return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
void fragment() {
	vec2 uv = UV;
	float cover = 0.0;
	vec3 col = vec3(0.05, 0.03, 0.05);
	if (style == 0) {          // iris out, like an old cartoon
		float d = length((uv - 0.5) * vec2(1.7778, 1.0));
		cover = step((1.0 - p) * 1.08, d);
	} else if (style == 1) {   // blocks breaking away
		vec2 cell = floor(uv * vec2(32.0, 18.0));
		cover = step(1.0 - p, hash(cell) * 0.6 + (1.0 - uv.y) * 0.4);
		col = vec3(0.07, 0.03, 0.12);
	} else if (style == 2) {   // a broad brush stroke pulling away
		float edge = uv.x + sin(uv.y * 23.0) * 0.02 + hash(vec2(floor(uv.y * 160.0), 1.0)) * 0.12;
		cover = step(1.0 - p, edge * 0.82);
		col = vec3(0.07, 0.11, 0.22);
	} else if (style == 3) {   // scribbled away
		float line = fract((uv.x + uv.y * 0.6) * 9.0 + sin(uv.y * 40.0) * 0.08);
		float row = floor((uv.x + uv.y * 0.6) * 9.0) / 15.0;
		cover = step(1.0 - p, row * 0.7 + line * 0.3);
		col = vec3(0.96, 0.55, 0.3) + (hash(floor(uv * 300.0)) - 0.5) * 0.2;
	} else {                   // torn paper pulled apart
		float tear = sin(uv.x * 31.0) * 0.012 + hash(vec2(floor(uv.x * 90.0), 2.0)) * 0.03;
		float gap = (1.0 - p) * 0.6;
		cover = step(gap, abs(uv.y - 0.5 + tear));
		col = vec3(0.91, 0.62, 0.45);
		col *= 1.0 - 0.25 * step(abs(uv.y - 0.5 + tear) - gap, 0.012);
	}
	COLOR = vec4(col, cover * step(0.001, p));
}
