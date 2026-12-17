class_name Jobs
extends RefCounted
## The classes. Everyone starts as a Wanderer; at ADVANCE_LEVEL you choose one of the others.
## A class decides which stat powers your hits, which skills you can learn and the hero's outfit.
## Each class has one movement skill: Warrior's Rush (DASH), Mage's Ink Step (BLINK), Archer's
## Kite Glide (passive) and Thief's Air Step (passive double jump) with the Quickstep speed buff.
## (The ids are kept from the first names, for old saves: blade = Warrior, ink = Mage, wind = Archer.)

const WANDERER: StringName = &"wanderer"
## The class that throws stars (the Throw key).
const THIEF: StringName = &"thief"
## Level at which you choose a class.
const ADVANCE_LEVEL: int = 10
## Level at which a class chooses one of its two paths (the 2nd job), after Corran's trial.
const PATH_LEVEL: int = 30
## Level at which every class's movement skills open (Rush, Ink Step, Kite Glide, Air Step, the speed
## buffs and the paths' steps), as the first big milestone. They then grow every few levels.
const MOBILITY_LEVEL: int = 30
## The trainer's quest that opens the path choice.
const PATH_TRIAL: StringName = &"trial_second_path"

## The 2nd-job paths: two per class. Each adds three skills; the class's own skills stay.
## (Skill files come from tools/data/build_path_skills.py.)
const PATHS: Dictionary = {
	&"bulwark": {"job": &"blade", "name": "Bulwark", "role": "Shield and guard",
		"skills": [&"lantern_bash", &"guardlight", &"bulwark_stance"],
		"blurb": "A lantern shield. Heavy bashes, a guard that turns blows aside, and a stance that never gives ground."},
	&"stormcleaver": {"job": &"blade", "name": "Stormcleaver", "role": "Wide sweeps",
		"skills": [&"gale_sweep", &"cyclone_rend", &"squall_edge"],
		"blurb": "A two-handed blade driven by the wind. Huge sweeps and a spinning cut that hits everything around you."},
	&"kiteweaver": {"job": &"wind", "name": "Kiteweaver", "role": "Many arrows",
		"skills": [&"kite_volley", &"kite_snare", &"sky_tether"],
		"blurb": "Kites carry your arrows. Volleys of three, arrows that fly through a line of foes, and a longer glide."},
	&"farsight": {"job": &"wind", "name": "Farsight", "role": "Long shots",
		"skills": [&"longshot", &"hawk_eye", &"steady_aim"],
		"blurb": "One heavy arrow from very far away. Piercing long shots and an eye for weak spots: many critical hits."},
	&"dusk_runner": {"job": &"thief", "name": "Dusk Runner", "role": "Speed and cuts",
		"skills": [&"dusk_step", &"nightcut_flurry", &"shadow_pace"],
		"blurb": "Never where they strike. A blink step on the Dash key, a flurry of five cuts, and always-quicker feet."},
	&"fanblade": {"job": &"thief", "name": "Fanblade", "role": "Thrown blades",
		"skills": [&"returning_fan", &"bladestorm_toss", &"keen_edges"],
		"blurb": "Everything sharp is thrown. Wheeling blades that cut through foes, a storm of knives, and keener edges."},
	&"inkwright": {"job": &"ink", "name": "Inkwright", "role": "Drawn creatures",
		"skills": [&"ink_wisp", &"inkbeast_roar", &"living_ink"],
		"blurb": "Your ink comes alive. Wisps that drift through foes, a drawn beast's roar all around you, and living ink."},
	&"glyphcaster": {"job": &"ink", "name": "Glyphcaster", "role": "Bursting glyphs",
		"skills": [&"burst_glyph", &"chain_sigil", &"runic_focus"],
		"blurb": "Glyphs that burst under your foes. One big burst, chains of sigils, and runes that sharpen every spell."},
}

const INFO: Dictionary = {
	&"wanderer": {"name": "Wanderer", "role": "", "main_stat": &"might", "skills": [],
		"blurb": "Every journey starts here."},
	&"blade": {"name": "Warrior", "role": "Close combat", "main_stat": &"might",
		"skills": [&"gale_cleave", &"rushing_edge", &"iron_resolve", &"tempered_grip", &"ember_warcry"],
		"blurb": "Plate armour and a broad sword. Wide cleaves that hit whole groups, a forward rush, and a stance that shrugs off blows. Powered by Might."},
	&"wind": {"name": "Archer", "role": "Ranged", "main_stat": &"finesse",
		"skills": [&"kite_arrow", &"twin_loose", &"tailwind", &"kite_glide", &"fletchers_eye", &"windward_focus"],
		"blurb": "Shoots kite-tailed arrows from afar. Long shots, two arrows at once, a tailwind for speed and critical hits, and a kite glide that grows with practice. Powered by Finesse."},
	&"thief": {"name": "Thief", "role": "Quick blades", "main_stat": &"finesse",
		"skills": [&"twin_fang", &"dagger_fan", &"quickstep", &"air_step", &"light_fingers", &"smoke_veil"],
		"blurb": "Two daggers and light feet. A double stab, a fan of thrown knives, a burst of speed, and a second jump in the air. Powered by Finesse."},
	&"ink": {"name": "Mage", "role": "Magic", "main_stat": &"focus",
		"skills": [&"ink_bolt", &"brush_storm", &"deep_well", &"ink_step", &"quiet_mind", &"ink_mantle"],
		"blurb": "Casts ink spells from a crystal staff. Piercing ink bolts, a storm of strokes all around, a deep well of mana, and an ink step that blinks you forward. Powered by Focus."},
}


## The skill the Dash key uses for each class: Warrior's Rush and Mage's Ink Step. (Archers glide by
## holding Jump while falling and Thieves jump again in the air, so they need no key of their own.)
const DASH_SKILLS: Dictionary[StringName, StringName] = {&"blade": &"rushing_edge", &"ink": &"ink_step"}
## Paths that bring a movement skill of their own for the Dash key (used once it has a rank).
const PATH_DASH_SKILLS: Dictionary[StringName, StringName] = {&"dusk_runner": &"dusk_step"}


static func dash_skill(job: StringName) -> StringName:
	return DASH_SKILLS.get(job, &"")


## The Dash key's skills in order of preference: the path's (if any), then the class's.
static func dash_skills(job: StringName, path: StringName = &"") -> Array[StringName]:
	var out: Array[StringName] = []
	if PATH_DASH_SKILLS.has(path):
		out.append(PATH_DASH_SKILLS[path])
	if DASH_SKILLS.has(job):
		out.append(DASH_SKILLS[job])
	return out


## The effect a class's basic strike shows (animations of slash_frames.tres): the Thief's paired
## daggers thrust ("stab"), everyone else swings ("slash").
const ATTACK_EFFECTS: Dictionary[StringName, StringName] = {&"thief": &"stab"}


static func attack_effect(job: StringName) -> StringName:
	return ATTACK_EFFECTS.get(job, &"slash")


static func choosable() -> Array[StringName]:
	return [&"blade", &"wind", &"thief", &"ink"]


static func name_of(job: StringName) -> String:
	return INFO.get(job, INFO[WANDERER])["name"]


## "Warriors", "Thieves"...
static func plural_of(job: StringName) -> String:
	var single: String = name_of(job)
	return single.trim_suffix("f") + "ves" if single.ends_with("f") else single + "s"


static func main_stat(job: StringName) -> StringName:
	return INFO.get(job, INFO[WANDERER])["main_stat"]


## The skills window's tabs for a class: [[tab title, Array[StringName] of skill ids, note], ...].
## A class without a path gets a locked 2nd-job tab (no skills) whose note names its two paths.
## Each job tab holds only that job's own skills; the movement skills that open at MOBILITY_LEVEL
## get their own "Mobility" tab after them.
static func skill_tabs(job: StringName, path: StringName = &"") -> Array[Array]:
	var tabs: Array[Array] = []
	if skills_of(job).is_empty():
		return tabs
	var moves: Array[StringName] = mobility_skills(job, path)
	tabs.append(["1st job: " + name_of(job), _without(skills_of(job), moves), ""])
	if path_belongs(job, path):
		tabs.append(["2nd job: " + path_name(path), _without(skills_of_path(path), moves), ""])
	else:
		var names: PackedStringArray = PackedStringArray(paths_of(job).map(
				func(p: StringName) -> String: return path_name(p)))
		tabs.append(["2nd job (Lv %d)" % PATH_LEVEL, [] as Array[StringName],
			"At level %d, finish Corran's trial in Windlight to choose a path: %s." % [PATH_LEVEL, " or ".join(names)]])
	if not moves.is_empty():
		tabs.append(["Mobility (Lv %d)" % MOBILITY_LEVEL, moves, ""])
	return tabs


static func _without(skills: Array[StringName], taken: Array[StringName]) -> Array[StringName]:
	var out: Array[StringName] = []
	for skill_id: StringName in skills:
		if not skill_id in taken:
			out.append(skill_id)
	return out


## The two paths a class can choose at PATH_LEVEL.
static func paths_of(job: StringName) -> Array[StringName]:
	var out: Array[StringName] = []
	for path: StringName in PATHS:
		if PATHS[path]["job"] == job:
			out.append(path)
	return out


static func path_belongs(job: StringName, path: StringName) -> bool:
	return PATHS.has(path) and PATHS[path]["job"] == job


static func path_name(path: StringName) -> String:
	return PATHS[path]["name"] if PATHS.has(path) else ""


static func skills_of_path(path: StringName) -> Array[StringName]:
	var out: Array[StringName] = []
	if PATHS.has(path):
		out.assign(PATHS[path]["skills"])
	return out


## Every skill a character of this class and path may put points into.
static func learnable(job: StringName, path: StringName = &"") -> Array[StringName]:
	var out: Array[StringName] = skills_of(job)
	if path_belongs(job, path):
		out.append_array(skills_of_path(path))
	return out


## The name shown for a character: the path's name once chosen, else the class's.
static func title_of(job: StringName, path: StringName = &"") -> String:
	return path_name(path) if path_belongs(job, path) else name_of(job)


## The movement skills a class (and path) has: the ones that open at MOBILITY_LEVEL and grow with level.
static func mobility_skills(job: StringName, path: StringName = &"") -> Array[StringName]:
	var out: Array[StringName] = []
	for skill_id: StringName in learnable(job, path):
		var skill: SkillData = SkillData.find(skill_id)
		if skill != null and skill.grows():
			out.append(skill_id)
	return out


static func skills_of(job: StringName) -> Array[StringName]:
	var out: Array[StringName] = []
	out.assign(INFO.get(job, INFO[WANDERER])["skills"])
	return out
