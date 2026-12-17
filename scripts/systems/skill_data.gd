class_name SkillData
extends Resource
## One class skill. Skills are data files in data/skills/<id>.tres; find one with
## SkillData.find(&"gale_cleave"). Values grow with the skill's rank (1..max_rank).

## What using the skill does.
enum Kind {
	STRIKE,      ## a big hit in front of (or around) you that can hit several enemies
	PROJECTILE,  ## shoots one or more projectiles forward
	DASH,        ## rushes forward, hitting everything on the way
	BUFF,        ## a timed bonus to yourself
	PASSIVE,     ## always on once learned
	BLINK,       ## steps instantly a short way forward, through enemies (not walls)
}

const FOLDER: String = "res://data/skills/"
## Character levels between two growth stages of a skill that grows with your level (movement skills).
const GROWTH_LEVELS: int = 5
## The last growth stage (stage 1 is the skill as it unlocks).
const MAX_STAGE: int = 8

static var _cache: Dictionary[StringName, SkillData] = {}

## Unique id, also the file name.
@export var id: StringName
@export var display_name: String = ""
## What the skill does, in a sentence (numbers are added by describe()).
@export_multiline var description: String = ""
## The class that learns it (&"blade", &"wind", &"thief" or &"ink").
@export var job: StringName
@export var icon: Texture2D
@export var kind: Kind = Kind.STRIKE
## Highest rank (each rank costs one skill point).
@export var max_rank: int = 10
@export_group("Cost")
## Mana per use at rank 1.
@export var mp_cost: int = 6
## Extra mana per use for each rank above 1.
@export var mp_cost_per_rank: float = 0.5
## Seconds before it can be used again.
@export var cooldown: float = 0.6
@export_group("Damage")
## Damage of each hit as a percent of a normal hit, at rank 1.
@export var damage_percent: int = 150
## Percent added per rank above 1.
@export var damage_per_rank: int = 10
## Hits each target takes.
@export var hit_count: int = 1
@export_group("Strike")
## Size of the strike area (px).
@export var area_size: Vector2 = Vector2(48, 28)
## Centre of the area in front of you (px); 0 centres it on you.
@export var reach: float = 22.0
@export_group("Projectile")
## Projectiles per use.
@export var projectile_count: int = 1
## Speed (px/s).
@export var projectile_speed: float = 320.0
## Distance before it fades (px).
@export var projectile_range: float = 180.0
## Extra enemies it passes through after the first.
@export var pierce: int = 0
## Its sprite (drawn at 4x, shown at 0.25).
@export var projectile_texture: Texture2D
@export_group("Dash")
## Speed of the rush (px/s).
@export var dash_speed: float = 420.0
## Seconds the rush lasts.
@export var dash_time: float = 0.18
@export_group("Blink")
## How far the step goes at rank 1 (px); it stops short of walls.
@export var blink_distance: float = 0.0
## Extra distance per rank above 1 (px).
@export var blink_per_rank: float = 0.0
@export_group("Bonus")
## What a buff or passive raises: &"damage", &"defense", &"crit", &"speed", &"jump" or &"max_mp" (percents), &"glide" (Kite Glide strength, 100 = full) or &"air_jump" (Air Step: the second jump's strength, percent of a normal jump).
@export var bonus_stat: StringName
## Bonus at rank 1 (percent).
@export var bonus_base: float = 0.0
## Bonus added per rank above 1 (percent).
@export var bonus_per_rank: float = 0.0
## A second bonus (optional), e.g. a buff that raises both defense and damage.
@export var bonus_stat_2: StringName
@export var bonus_2_base: float = 0.0
@export var bonus_2_per_rank: float = 0.0
## A third bonus (optional), e.g. a buff that raises speed, jump and critical hits.
@export var bonus_stat_3: StringName
@export var bonus_3_base: float = 0.0
@export var bonus_3_per_rank: float = 0.0
## Seconds a buff lasts.
@export var buff_duration: float = 60.0
@export_group("Unlock and growth")
## Character level the skill opens at (0 = as soon as the class has it). Movement skills open at
## Jobs.MOBILITY_LEVEL; until then they can't take skill points.
@export var unlock_level: int = 0
## Per growth stage after the first (one every GROWTH_LEVELS levels past unlock_level):
## extra blink distance (px).
@export var growth_blink: float = 0.0
## Extra rush time per stage (seconds): a longer rush.
@export var growth_dash_time: float = 0.0
## Seconds taken off the cooldown per stage.
@export var growth_cooldown: float = 0.0
## Added to the first bonus per stage (percent, e.g. glide or speed).
@export var growth_bonus: float = 0.0
## Extra buff time per stage (seconds).
@export var growth_duration: float = 0.0
## Character levels at which the skill gets one more use (Air Step: one more jump in the air).
@export var extra_use_levels: Array[int] = []
@export_group("Look")
## Sound played when it's used (a name in assets/audio/sfx).
@export var cast_sound: StringName = &"cleave"
## Tint of its effects.
@export var effect_color: Color = Color(0.75, 0.95, 1.0)


static func find(skill_id: StringName) -> SkillData:
	if skill_id == &"":
		return null
	if _cache.has(skill_id):
		return _cache[skill_id]
	var path: String = FOLDER + String(skill_id) + ".tres"
	if not ResourceLoader.exists(path):
		return null
	var skill: SkillData = load(path)
	_cache[skill_id] = skill
	return skill


func is_active() -> bool:
	return kind != Kind.PASSIVE


func mp_at(rank: int) -> int:
	return int(round(mp_cost + mp_cost_per_rank * maxi(0, rank - 1)))


func damage_at(rank: int) -> int:
	return damage_percent + damage_per_rank * maxi(0, rank - 1)


## The bonus to `stat` this skill gives at `rank` (0 if it doesn't raise that stat). A character
## `level` adds the skill's growth (movement skills grow with your level).
func bonus_at(stat: StringName, rank: int, level: int = 0) -> float:
	if rank <= 0:
		return 0.0
	var total: float = 0.0
	if bonus_stat == stat:
		total += bonus_base + bonus_per_rank * (rank - 1) + growth_bonus * _growth_steps(level)
	if bonus_stat_2 == stat:
		total += bonus_2_base + bonus_2_per_rank * (rank - 1)
	if bonus_stat_3 == stat:
		total += bonus_3_base + bonus_3_per_rank * (rank - 1)
	return total


## How far a blink steps at `rank` (px), with the growth of a character at `level`.
func blink_at(rank: int, level: int = 0) -> float:
	return blink_distance + blink_per_rank * maxi(0, rank - 1) + growth_blink * _growth_steps(level)


## How long a rush lasts at `level` (seconds).
func dash_time_at(level: int = 0) -> float:
	return dash_time + growth_dash_time * _growth_steps(level)


## Seconds before it can be used again, at `level`.
func cooldown_at(level: int = 0) -> float:
	return maxf(0.1, cooldown - growth_cooldown * _growth_steps(level)) if cooldown > 0.0 else cooldown


## How long a buff lasts at `level` (seconds).
func duration_at(level: int = 0) -> float:
	return buff_duration + growth_duration * _growth_steps(level)


## Extra uses at `level` (Air Step: extra jumps in the air).
func extra_uses(level: int) -> int:
	return extra_use_levels.filter(func(at: int) -> bool: return level >= at).size()


## True while a character at `level` is too low to learn or use this skill.
func is_locked(level: int) -> bool:
	return level < unlock_level


## True for skills that grow with the character's level (the movement skills).
func grows() -> bool:
	return unlock_level > 0


## The growth stage at `level`: 0 while locked (or for skills that don't grow), 1 when it unlocks,
## one more every GROWTH_LEVELS levels, up to MAX_STAGE.
func growth_stage(level: int) -> int:
	if not grows() or is_locked(level):
		return 0
	return mini(1 + (level - unlock_level) / GROWTH_LEVELS, MAX_STAGE)


## The level at which the next growth stage (or the unlock) comes, or 0 if there's none left.
func next_growth_level(level: int) -> int:
	if not grows():
		return 0
	if is_locked(level):
		return unlock_level
	var stage: int = growth_stage(level)
	var next_use: int = 0
	for at: int in extra_use_levels:
		if at > level and (next_use == 0 or at < next_use):
			next_use = at
	var next_stage: int = unlock_level + stage * GROWTH_LEVELS if stage < MAX_STAGE else 0
	if next_stage == 0 or (next_use > 0 and next_use < next_stage):
		return next_use
	return next_stage


## What growing from `level` to `next_level` brings, e.g. "Distance +5, cooldown -0.03s".
func growth_text(level: int, next_level: int) -> String:
	var steps: int = _growth_steps(next_level) - _growth_steps(level)
	var parts: Array[String] = []
	if steps > 0:
		if growth_blink > 0.0:
			parts.append("Distance +%d" % int(round(growth_blink * steps)))
		if growth_dash_time > 0.0:
			parts.append("Rush %d%% longer" % int(round(100.0 * growth_dash_time * steps / maxf(dash_time, 0.01))))
		if growth_bonus > 0.0 and bonus_stat != &"":
			parts.append("%s +%d%%" % [stat_label(bonus_stat), int(round(growth_bonus * steps))])
		if growth_duration > 0.0:
			parts.append("+%ds" % int(round(growth_duration * steps)))
		if growth_cooldown > 0.0 and cooldown > 0.0:
			parts.append("cooldown -%ss" % String.num(growth_cooldown * steps, 2))
	var uses: int = extra_uses(next_level) - extra_uses(level)
	if uses > 0:
		parts.append("%d more %s" % [uses, "jump in the air" if bonus_stat == &"air_jump" else "use"])
	return ", ".join(parts)


## Growth stages past the first at `level`.
func _growth_steps(level: int) -> int:
	return maxi(0, growth_stage(level) - 1)


## One or two lines with this rank's numbers (with a character at `level`'s growth), for the skills window.
func describe(rank: int, level: int = 0) -> String:
	var shown: int = maxi(1, rank)
	var parts: Array[String] = []
	match kind:
		Kind.STRIKE, Kind.PROJECTILE, Kind.DASH:
			var hits: String = " x%d" % (hit_count * projectile_count) if hit_count * projectile_count > 1 else ""
			parts.append("Damage %d%%%s" % [damage_at(shown), hits])
		Kind.BUFF, Kind.PASSIVE:
			for stat: StringName in [bonus_stat, bonus_stat_2, bonus_stat_3]:
				if stat != &"":
					parts.append("%s +%d%%" % [stat_label(stat), int(round(bonus_at(stat, shown, level)))])
			if kind == Kind.BUFF:
				parts.append("%ds" % int(duration_at(level)))
		Kind.BLINK:
			parts.append("Distance %d" % int(round(blink_at(shown, level))))
	if is_active():
		parts.append("MP %d" % mp_at(shown))
	return "  ".join(parts)


static func stat_label(stat: StringName) -> String:
	return {&"damage": "Damage", &"defense": "Defense", &"crit": "Critical", &"speed": "Speed",
		&"max_mp": "Max MP", &"max_hp": "Max HP", &"glide": "Glide", &"jump": "Jump", &"air_jump": "Air jump"}.get(stat, String(stat))
