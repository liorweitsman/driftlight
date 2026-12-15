class_name Jobs
extends RefCounted
## The classes. Everyone starts as a Wanderer; at ADVANCE_LEVEL you choose one of the others.
## A class decides which stat powers your hits and which skills you can learn.

const WANDERER: StringName = &"wanderer"
## Level at which you choose a class.
const ADVANCE_LEVEL: int = 10

const INFO: Dictionary = {
	&"wanderer": {"name": "Wanderer", "role": "", "main_stat": &"might", "skills": [],
		"blurb": "Every journey starts here."},
	&"blade": {"name": "Blade", "role": "Close combat", "main_stat": &"might",
		"skills": [&"gale_cleave", &"rushing_edge", &"iron_resolve"],
		"blurb": "Fights up close. Wide cleaves that hit whole groups, a rushing strike, and a stance that shrugs off blows. Powered by Might."},
	&"ink": {"name": "Ink", "role": "Magic", "main_stat": &"focus",
		"skills": [&"ink_bolt", &"brush_storm", &"deep_well", &"ink_step"],
		"blurb": "Paints spells from a brush. Piercing ink bolts, a storm of strokes all around, a deep well of mana, and an ink step that blinks you forward. Powered by Focus."},
	&"wind": {"name": "Wind", "role": "Ranged", "main_stat": &"finesse",
		"skills": [&"kite_arrow", &"twin_loose", &"tailwind", &"kite_glide"],
		"blurb": "Shoots kite-tailed arrows from afar. Long shots, two arrows at once, a tailwind for speed and critical hits, and a kite glide that grows with practice. Powered by Finesse."},
}


static func choosable() -> Array[StringName]:
	return [&"blade", &"ink", &"wind"]


static func name_of(job: StringName) -> String:
	return INFO.get(job, INFO[WANDERER])["name"]


static func main_stat(job: StringName) -> StringName:
	return INFO.get(job, INFO[WANDERER])["main_stat"]


static func skills_of(job: StringName) -> Array[StringName]:
	var out: Array[StringName] = []
	out.assign(INFO.get(job, INFO[WANDERER])["skills"])
	return out
