shader_type canvas_item;
// Plants swaying in the wind: shifts where the picture is read sideways, most at the free end
// (the top of a standing plant, the bottom of a hanging vine) and not at all where it is rooted.
// Used by backdrop foliage strips (wrap on, `waves` whole waves across the picture so repeats meet)
// and by single decor pieces (phase from their place in the world, so neighbours don't move as one).

// How far the free end moves, in texture pixels.
uniform float amplitude = 6.0;
// Sways per second.
uniform float speed = 0.35;
// Whole waves across the picture's width (strips that repeat side by side).
uniform float waves = 3.0;
// True for hanging pieces (rooted at the top).
uniform bool anchor_top = false;
// Read the picture wrapped around sideways (strips with texture repeat on).
uniform bool wrap = false;
// Each piece gets its own phase from where it stands (single pieces).
uniform bool phase_from_world = false;
// How much a slow gust swells the sway (0 = steady).
uniform float gust = 0.35;

varying float world_phase;

void vertex() {
	world_phase = phase_from_world ? MODEL_MATRIX[3].x * 0.05 : 0.0;
}

void fragment() {
	float free = anchor_top ? UV.y : 1.0 - UV.y;
	free = free * free;
	float t = TIME * speed * 6.2831853;
	float swell = 1.0 + gust * sin(TIME * 0.21 + world_phase * 0.3);
	float shift = sin(t + UV.x * waves * 6.2831853 + world_phase) * 0.75
		+ sin(t * 1.7 + UV.x * waves * 12.566 + world_phase * 1.3) * 0.25;
	vec2 uv = UV;
	uv.x += shift * amplitude * swell * free * TEXTURE_PIXEL_SIZE.x;
	if (wrap) {
		uv.x = fract(uv.x);
	}
	COLOR = texture(TEXTURE, uv) * COLOR;
}
