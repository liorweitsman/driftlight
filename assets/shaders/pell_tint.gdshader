shader_type canvas_item;
// Colours the hero's windsock, mask, eyes and clothes. They are painted in neutral greys; the mask sheet
// (same layout as the sprite sheet) says how much of each pixel is windsock (red), mask (green), eyes
// (blue) or cloth (1 - alpha). Each grey is turned into the chosen colour: darker greys give its shade,
// lighter ones its highlight. (The uniforms keep the first Pell's names: hair = windsock, skin = mask.)

uniform sampler2D mask : filter_linear_mipmap;
uniform vec4 hair_color = vec4(0.769, 0.349, 0.173, 1.0);
uniform vec4 skin_color = vec4(0.925, 0.906, 0.855, 1.0);
uniform vec4 eye_color = vec4(0.23, 0.58, 0.66, 1.0);
uniform vec4 cloth_color = vec4(0.165, 0.184, 0.255, 1.0);
// The grey each region was painted with (keep in step with tools/art/draw_hero.py).
uniform float hair_reference = 0.722;
uniform float skin_reference = 0.878;
uniform float eye_reference = 0.57;
uniform float cloth_reference = 0.502;
// How far the lightest greys go toward white (0 = stay the chosen colour).
uniform float highlight_strength = 0.75;
// Cloak pattern: a sheet in the same layout whose R, G and B are three patterns on the cloth (class body
// layers only); pattern_pick chooses one (all zero = plain). It is coloured like cloth, in pattern_color.
uniform sampler2D pattern_tex : filter_linear_mipmap;
uniform vec3 pattern_pick = vec3(0.0);
uniform vec4 pattern_color = vec4(0.769, 0.349, 0.173, 1.0);
uniform float pattern_strength = 0.85;
// Eye glow (0 = off): the eyes brighten and a soft halo of their colour spreads around them. The halo is
// the eye channel read from a small mip level of the mask (a blur); glow_reach is that level.
uniform float eye_glow = 0.0;
uniform float glow_reach = 2.2;
uniform float halo_strength = 5.0;

vec3 tint(vec3 grey, vec3 target, float reference) {
	float t = dot(grey, vec3(1.0 / 3.0)) / reference;
	if (t <= 1.0) {
		return target * t;
	}
	float lift = clamp((t - 1.0) / (1.0 / reference - 1.0), 0.0, 1.0) * highlight_strength;
	return mix(target, vec3(1.0), lift);
}

varying vec4 tint_modulate;

void vertex() {
	tint_modulate = COLOR;
}

void fragment() {
	vec4 base = texture(TEXTURE, UV);
	vec4 m = texture(mask, UV);
	vec3 c = base.rgb;
	float cloth = 1.0 - m.a;
	// Cloth keeps the shade steps by multiplying (light folds are just a lighter cloth colour).
	c = mix(c, min(cloth_color.rgb * (dot(base.rgb, vec3(1.0 / 3.0)) / cloth_reference), vec3(1.0)), cloth);
	c = mix(c, tint(base.rgb, hair_color.rgb, hair_reference), m.r);
	c = mix(c, tint(base.rgb, skin_color.rgb, skin_reference), m.g);
	float pat = dot(texture(pattern_tex, UV).rgb, pattern_pick) * cloth * pattern_strength;
	c = mix(c, min(pattern_color.rgb * (dot(base.rgb, vec3(1.0 / 3.0)) / cloth_reference), vec3(1.0)), pat);
	c = mix(c, tint(base.rgb, eye_color.rgb, eye_reference), m.b);
	vec4 out_color = vec4(c, base.a) * COLOR;
	if (eye_glow > 0.0) {
		// Added after the usual colouring, so the halo also shows where the sprite is clear; it follows the
		// node's modulate (fades, flashes) through tint_modulate.
		vec3 lit = (eye_color.rgb * 1.45 + vec3(0.12)) * tint_modulate.rgb;
		out_color.rgb = mix(out_color.rgb, lit, m.b * clamp(eye_glow, 0.0, 1.0));
		float halo = clamp(textureLod(mask, UV, glow_reach).b * halo_strength * eye_glow, 0.0, 1.0) * (1.0 - m.b);
		float halo_a = halo * 0.7 * tint_modulate.a;
		out_color.rgb += lit * halo * 0.3 * out_color.a;
		float a = out_color.a + halo_a * (1.0 - out_color.a);
		out_color.rgb = (out_color.rgb * out_color.a + lit * halo_a * (1.0 - out_color.a)) / max(a, 0.001);
		out_color.a = a;
	}
	COLOR = out_color;
}
