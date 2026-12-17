"""Writes the 1st-job passive and buff skills added to every class (data/skills/<id>.tres): each class gets one
passive (always on once learned) and one buff (a timed bonus you cast), on top of its attacks and movement skill.
Jobs.CLASSES lists them in each class's skills. Icons come from tools/art/draw_class_skills.py (same ids).

    python3 tools/data/build_class_skills.py

Bonus stats are percents: damage, defense, crit, speed, jump, max_mp, max_hp.
"""
from build_path_skills import BUFF, PASSIVE, ROOT, tres

# class id, [skills]; each skill: id, name, description, kind, fields
SKILLS = [
    ("blade", [
        ("tempered_grip", "Tempered Grip", "Years at the practice post: you hit harder and can take more, always.", PASSIVE,
         dict(max_rank=10, bonus_stat="damage", bonus_base=4, bonus_per_rank=0.6, bonus_stat_2="max_hp", bonus_2_base=5,
              bonus_2_per_rank=1.0)),
        ("ember_warcry", "Ember Warcry", "A roar that stokes the fire in you: more damage and more critical hits for a while.",
         BUFF, dict(max_rank=10, mp_cost=14, mp_cost_per_rank=0.8, cooldown=1.0, bonus_stat="damage", bonus_base=8,
                    bonus_per_rank=0.8, bonus_stat_2="crit", bonus_2_base=4, bonus_2_per_rank=0.4, buff_duration=120,
                    cast_sound="ability")),
    ]),
    ("wind", [
        ("fletchers_eye", "Fletcher's Eye", "You know a true arrow by sight: more critical hits and a little more damage, always.",
         PASSIVE, dict(max_rank=10, bonus_stat="crit", bonus_base=4, bonus_per_rank=0.5, bonus_stat_2="damage",
                       bonus_2_base=3, bonus_2_per_rank=0.5)),
        ("windward_focus", "Windward Focus", "Read the breeze: more damage and quicker feet for a while.", BUFF,
         dict(max_rank=10, mp_cost=14, mp_cost_per_rank=0.8, cooldown=1.0, bonus_stat="damage", bonus_base=8,
              bonus_per_rank=0.8, bonus_stat_2="speed", bonus_2_base=4, bonus_2_per_rank=0.4, buff_duration=120,
              cast_sound="ability")),
    ]),
    ("thief", [
        ("light_fingers", "Light Fingers", "Quick hands find the gaps: more critical hits and a little more damage, always.",
         PASSIVE, dict(max_rank=10, bonus_stat="crit", bonus_base=4, bonus_per_rank=0.5, bonus_stat_2="damage",
                       bonus_2_base=2, bonus_2_per_rank=0.4)),
        ("smoke_veil", "Smoke Veil", "Wrap yourself in drifting smoke: blows glance off and you move quicker for a while.",
         BUFF, dict(max_rank=10, mp_cost=14, mp_cost_per_rank=0.8, cooldown=1.0, bonus_stat="defense", bonus_base=10,
                    bonus_per_rank=1.0, bonus_stat_2="speed", bonus_2_base=4, bonus_2_per_rank=0.4, buff_duration=120,
                    cast_sound="ability")),
    ]),
    ("ink", [
        ("quiet_mind", "Quiet Mind", "A calm, steady mind: more life and a few more critical hits, always.", PASSIVE,
         dict(max_rank=10, bonus_stat="max_hp", bonus_base=5, bonus_per_rank=1.0, bonus_stat_2="crit", bonus_2_base=2,
              bonus_2_per_rank=0.4)),
        ("ink_mantle", "Ink Mantle", "Paint a cloak of living ink around you: take less damage and hit harder for a while.",
         BUFF, dict(max_rank=10, mp_cost=16, mp_cost_per_rank=0.9, cooldown=1.0, bonus_stat="defense", bonus_base=10,
                    bonus_per_rank=1.0, bonus_stat_2="damage", bonus_2_base=5, bonus_2_per_rank=0.6, buff_duration=120,
                    cast_sound="ability")),
    ]),
]


if __name__ == "__main__":
    count = 0
    for job, skills in SKILLS:
        for skill_id, name, description, kind, fields in skills:
            (ROOT / "data" / "skills" / f"{skill_id}.tres").write_text(tres(skill_id, name, description, kind, fields, job))
            count += 1
    print(f"wrote {count} class passives and buffs")
