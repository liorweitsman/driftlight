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

const INFO: Dictionary = {
	&"wanderer": {"name": "Wanderer", "role": "", "main_stat": &"might", "skills": [],
		"blurb": "Every journey starts here."},
	&"blade": {"name": "Warrior", "role": "Close combat", "main_stat": &"might",
		"skills": [&"gale_cleave", &"rushing_edge", &"iron_resolve"],
		"blurb": "Plate armour and a broad sword. Wide cleaves that hit whole groups, a forward rush, and a stance that shrugs off blows. Powered by Might."},
	&"wind": {"name": "Archer", "role": "Ranged", "main_stat": &"finesse",
		"skills": [&"kite_arrow", &"twin_loose", &"tailwind", &"kite_glide"],
		"blurb": "Shoots kite-tailed arrows from afar. Long shots, two arrows at once, a tailwind for speed and critical hits, and a kite glide that grows with practice. Powered by Finesse."},
	&"thief": {"name": "Thief", "role": "Quick blades", "main_stat": &"finesse",
		"skills": [&"twin_fang", &"dagger_fan", &"quickstep", &"air_step"],
		"blurb": "Two daggers and light feet. A double stab, a fan of thrown knives, a burst of speed, and a second jump in the air. Powered by Finesse."},
	&"ink": {"name": "Mage", "role": "Magic", "main_stat": &"focus",
		"skills": [&"ink_bolt", &"brush_storm", &"deep_well", &"ink_step"],
		"blurb": "Casts ink spells from a crystal staff. Piercing ink bolts, a storm of strokes all around, a deep well of mana, and an ink step that blinks you forward. Powered by Focus."},
}


## The skill the Dash key uses for each class: Warrior's Rush and Mage's Ink Step. (Archers glide by
## holding Jump while falling and Thieves jump again in the air, so they need no key of their own.)
const DASH_SKILLS: Dictionary[StringName, StringName] = {&"blade": &"rushing_edge", &"ink": &"ink_step"}


static func dash_skill(job: StringName) -> StringName:
	return DASH_SKILLS.get(job, &"")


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


## The skills window's tabs for a class: [[tab title, Array[StringName] of skill ids], ...].
static func skill_tabs(job: StringName) -> Array[Array]:
	var tabs: Array[Array] = []
	if not skills_of(job).is_empty():
		tabs.append(["1st job: " + name_of(job), skills_of(job)])
	return tabs


static func skills_of(job: StringName) -> Array[StringName]:
	var out: Array[StringName] = []
	out.assign(INFO.get(job, INFO[WANDERER])["skills"])
	return out
