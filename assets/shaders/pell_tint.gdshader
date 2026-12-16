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

vec3 tint(vec3 grey, vec3 target, float reference) {
	float t = dot(grey, vec3(1.0 / 3.0)) / reference;
	if (t <= 1.0) {
		return target * t;
	}
	float lift = clamp((t - 1.0) / (1.0 / reference - 1.0), 0.0, 1.0) * highlight_strength;
	return mix(target, vec3(1.0), lift);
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
	c = mix(c, tint(base.rgb, eye_color.rgb, eye_reference), m.b);
	COLOR = vec4(c, base.a) * COLOR;
}
