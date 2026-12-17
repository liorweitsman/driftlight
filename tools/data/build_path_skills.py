"""Writes the 2nd-job (path) skill files (data/skills/<id>.tres) from one table. At level 30 each class
chooses one of two paths (Jobs.PATHS in scripts/systems/jobs.gd); each path adds the three skills listed
here. Icons come from tools/art/draw_path_skills.py (same ids); shots reuse the 1st-job projectiles.

    python3 tools/data/build_path_skills.py

Kinds: 0 strike, 1 projectile, 2 dash, 3 buff, 4 passive, 5 blink. Bonus stats: damage, defense, crit,
speed, jump, glide, air_jump, max_mp (percent).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STRIKE, PROJECTILE, DASH, BUFF, PASSIVE, BLINK = range(6)
SHOTS = {"wind": "kite_arrow_shot", "thief": "dagger_shot", "ink": "ink_bolt_shot"}
COLOURS = {"blade": "Color(1.0, 0.88, 0.6, 1)", "wind": "Color(0.7, 1.0, 0.75, 1)",
           "thief": "Color(1.0, 0.72, 0.85, 1)", "ink": "Color(0.7, 0.55, 1.0, 1)"}

# path id, class id, [skills]; each skill: id, name, description, kind, fields
SKILLS = [
    ("bulwark", "blade", [
        ("lantern_bash", "Lantern Bash", "Slam your lantern shield into the enemies in front of you.", STRIKE,
         dict(mp_cost=12, mp_cost_per_rank=0.8, cooldown=0.6, damage_percent=210, damage_per_rank=14, reach=24,
              area_size="Vector2(56, 40)", cast_sound="cleave")),
        ("guardlight", "Guardlight", "Your shield's lantern flares: take much less damage and hit a little harder for a while.",
         BUFF, dict(mp_cost=16, mp_cost_per_rank=1.0, cooldown=1.0, bonus_stat="defense", bonus_base=14, bonus_per_rank=1.5,
                    bonus_stat_2="damage", bonus_2_base=5, bonus_2_per_rank=0.5, buff_duration=150, cast_sound="ability")),
        ("bulwark_stance", "Bulwark Stance", "Always braced: a little less damage taken and a little more dealt.", PASSIVE,
         dict(bonus_stat="defense", bonus_base=4, bonus_per_rank=0.8, bonus_stat_2="damage", bonus_2_base=3,
              bonus_2_per_rank=0.5)),
    ]),
    ("stormcleaver", "blade", [
        ("gale_sweep", "Gale Sweep", "A huge two-handed sweep that hits everything in a wide arc ahead, twice.", STRIKE,
         dict(mp_cost=15, mp_cost_per_rank=1.0, cooldown=0.75, damage_percent=150, damage_per_rank=10, hit_count=2,
              reach=30, area_size="Vector2(92, 44)", cast_sound="cleave")),
        ("cyclone_rend", "Cyclone Rend", "Spin like a squall: four cuts hit every enemy all around you.", STRIKE,
         dict(mp_cost=22, mp_cost_per_rank=1.2, cooldown=1.2, damage_percent=110, damage_per_rank=8, hit_count=4,
              reach=0, area_size="Vector2(120, 60)", cast_sound="cleave")),
        ("squall_edge", "Squall Edge", "The wind rides your blade: more damage and more critical hits, always.", PASSIVE,
         dict(bonus_stat="damage", bonus_base=6, bonus_per_rank=1.0, bonus_stat_2="crit", bonus_2_base=2,
              bonus_2_per_rank=0.3)),
    ]),
    ("kiteweaver", "wind", [
        ("kite_volley", "Kite Volley", "Loose three kite-tailed arrows at once.", PROJECTILE,
         dict(mp_cost=14, mp_cost_per_rank=0.9, cooldown=0.6, damage_percent=125, damage_per_rank=9, projectile_count=3,
              projectile_speed=420, projectile_range=250, cast_sound="arrow")),
        ("kite_snare", "Kite Snare", "An arrow trailing kite-string that flies on through up to three enemies.", PROJECTILE,
         dict(mp_cost=12, mp_cost_per_rank=0.8, cooldown=0.55, damage_percent=170, damage_per_rank=12, pierce=3,
              projectile_speed=400, projectile_range=260, cast_sound="arrow")),
        ("sky_tether", "Sky Tether", "Your kite pulls you along: a longer glide and quicker feet, always.", PASSIVE,
         dict(bonus_stat="glide", bonus_base=10, bonus_per_rank=2.0, bonus_stat_2="speed", bonus_2_base=3,
              bonus_2_per_rank=0.5)),
    ]),
    ("farsight", "wind", [
        ("longshot", "Longshot", "A long, heavy shot that flies very far and through up to two enemies.", PROJECTILE,
         dict(mp_cost=15, mp_cost_per_rank=1.0, cooldown=0.8, damage_percent=250, damage_per_rank=16, pierce=2,
              projectile_speed=560, projectile_range=380, cast_sound="arrow")),
        ("hawk_eye", "Hawk Eye", "See every weak spot: many more critical hits and more damage for a while.", BUFF,
         dict(mp_cost=16, mp_cost_per_rank=1.0, cooldown=1.0, bonus_stat="crit", bonus_base=10, bonus_per_rank=1.0,
              bonus_stat_2="damage", bonus_2_base=6, bonus_2_per_rank=0.6, buff_duration=150, cast_sound="ability")),
        ("steady_aim", "Steady Aim", "A calm hand: more critical hits and more damage, always.", PASSIVE,
         dict(bonus_stat="crit", bonus_base=3, bonus_per_rank=0.5, bonus_stat_2="damage", bonus_2_base=3,
              bonus_2_per_rank=0.6)),
    ]),
    ("dusk_runner", "thief", [
        ("dusk_step", "Dusk Step", "Vanish and step forward in an instant, even in mid-air. The Dash key uses it too.", BLINK,
         dict(mp_cost=7, mp_cost_per_rank=-0.3, cooldown=0.5, blink_distance=60, blink_per_rank=4, cast_sound="dash",
              unlock_level=30, growth_blink=5, growth_cooldown=0.025)),
        ("nightcut_flurry", "Nightcut Flurry", "Five lightning-quick cuts at the enemies in front of you.", STRIKE,
         dict(mp_cost=18, mp_cost_per_rank=1.0, cooldown=0.8, damage_percent=85, damage_per_rank=6, hit_count=5,
              reach=22, area_size="Vector2(52, 34)", cast_sound="cleave")),
        ("shadow_pace", "Shadow Pace", "Light as a shadow: faster feet and more critical hits, always.", PASSIVE,
         dict(bonus_stat="speed", bonus_base=4, bonus_per_rank=0.6, bonus_stat_2="crit", bonus_2_base=3,
              bonus_2_per_rank=0.4)),
    ]),
    ("fanblade", "thief", [
        ("returning_fan", "Wheeling Fan", "Throw two curved blades that cut through the first two enemies in their way.",
         PROJECTILE, dict(mp_cost=13, mp_cost_per_rank=0.8, cooldown=0.55, damage_percent=135, damage_per_rank=10,
                          projectile_count=2, pierce=2, projectile_speed=380, projectile_range=220, cast_sound="arrow")),
        ("bladestorm_toss", "Bladestorm Toss", "Hurl a storm of five knives ahead.", PROJECTILE,
         dict(mp_cost=20, mp_cost_per_rank=1.1, cooldown=0.9, damage_percent=80, damage_per_rank=6, projectile_count=5,
              projectile_speed=400, projectile_range=200, cast_sound="arrow")),
        ("keen_edges", "Keen Edges", "Blades honed to a whisper: more damage and more critical hits, always.", PASSIVE,
         dict(bonus_stat="damage", bonus_base=5, bonus_per_rank=0.8, bonus_stat_2="crit", bonus_2_base=2,
              bonus_2_per_rank=0.4)),
    ]),
    ("inkwright", "ink", [
        ("ink_wisp", "Ink Wisp", "Draw a little ink creature that drifts ahead, biting up to four enemies it passes.",
         PROJECTILE, dict(mp_cost=14, mp_cost_per_rank=0.9, cooldown=0.6, damage_percent=150, damage_per_rank=11, pierce=4,
                          projectile_speed=220, projectile_range=260, cast_sound="ink")),
        ("inkbeast_roar", "Inkbeast Roar", "A drawn beast roars out of your page: three blasts hit every enemy around you.",
         STRIKE, dict(mp_cost=22, mp_cost_per_rank=1.2, cooldown=1.1, damage_percent=135, damage_per_rank=9, hit_count=3,
                      reach=0, area_size="Vector2(112, 60)", cast_sound="cleave")),
        ("living_ink", "Living Ink", "Your ink fights back: more damage and a little less damage taken, always.", PASSIVE,
         dict(bonus_stat="damage", bonus_base=5, bonus_per_rank=0.8, bonus_stat_2="defense", bonus_2_base=2,
              bonus_2_per_rank=0.4)),
    ]),
    ("glyphcaster", "ink", [
        ("burst_glyph", "Burst Glyph", "A glyph flares on the ground ahead and bursts under every enemy on it.", STRIKE,
         dict(mp_cost=16, mp_cost_per_rank=1.0, cooldown=0.7, damage_percent=230, damage_per_rank=15, reach=48,
              area_size="Vector2(84, 40)", cast_sound="cleave")),
        ("chain_sigil", "Chain Sigil", "Linked sigils burst one after another: four hits on the enemies ahead.", STRIKE,
         dict(mp_cost=20, mp_cost_per_rank=1.1, cooldown=1.0, damage_percent=105, damage_per_rank=8, hit_count=4,
              reach=40, area_size="Vector2(96, 40)", cast_sound="cleave")),
        ("runic_focus", "Runic Focus", "Runes circle your staff: more damage and critical hits for a while.", BUFF,
         dict(mp_cost=16, mp_cost_per_rank=1.0, cooldown=1.0, bonus_stat="damage", bonus_base=10, bonus_per_rank=1.0,
              bonus_stat_2="crit", bonus_2_base=4, bonus_2_per_rank=0.5, buff_duration=150, cast_sound="ability")),
    ]),
]


def value(v) -> str:
    if isinstance(v, str) and not v.startswith("Vector2"):
        return f'&"{v}"'
    return str(v)


def tres(skill_id: str, name: str, description: str, kind: int, fields: dict, job: str) -> str:
    shot = SHOTS.get(job) if kind == PROJECTILE else None
    lines = [f'[gd_resource type="Resource" script_class="SkillData" load_steps={4 if shot else 3} format=3]', "",
             '[ext_resource type="Script" path="res://scripts/systems/skill_data.gd" id="1_script"]',
             f'[ext_resource type="Texture2D" path="res://assets/skills/{skill_id}.png" id="2_icon"]']
    if shot:
        lines.append(f'[ext_resource type="Texture2D" path="res://assets/skills/{shot}.png" id="3_shot"]')
    lines += ["", "[resource]", 'script = ExtResource("1_script")', f'id = &"{skill_id}"', f'display_name = "{name}"',
              f'description = "{description}"', f'job = &"{job}"', 'icon = ExtResource("2_icon")', f"kind = {kind}"]
    if kind == PASSIVE:
        lines += ["mp_cost = 0", "mp_cost_per_rank = 0.0"]
    lines += [f"{k} = {value(v)}" for k, v in fields.items() if k != "cast_sound"]
    if shot:
        lines.append('projectile_texture = ExtResource("3_shot")')
    lines += [f'cast_sound = &"{fields.get("cast_sound", "ability")}"', f"effect_color = {COLOURS[job]}"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    count = 0
    for _path, job, skills in SKILLS:
        for skill_id, name, description, kind, fields in skills:
            (ROOT / "data" / "skills" / f"{skill_id}.tres").write_text(tres(skill_id, name, description, kind, fields, job))
            count += 1
    print(f"wrote {count} path skills")
