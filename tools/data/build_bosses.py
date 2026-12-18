"""Writes the area bosses (everything but the Prism Warden, which is hand-made): each boss's scene
(scenes/enemies/<id>.tscn, the Boss script with its numbers and attack lists), the hazards it makes
(scenes/enemies/<hazard>.tscn: bolts it throws, spikes it raises, things it drops from the sky,
shockwaves), its loot table (data/loot/<id>_loot.tres) and its trophy item (data/items/<trophy>.tres).

Art comes from tools/art/draw_bosses.py (same ids); the signature gear from build_gear.py.

    python3 tools/data/build_bosses.py

Tuning: a boss has about 18-20x the health of a creature of its area, hits about 1.6x as hard with
its body and about 1.25x with its hazards, and gives about 16x the EXP. Its trophy always drops; its
signature gear drops 12% of the time.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SLAM, RAIN, CHARGE, VOLLEY, ERUPT, SUMMON = 0, 1, 2, 3, 4, 5  # Boss.Attack
SIGNATURE_CHANCE = 0.12

# Hazards: id -> (kind, settings). Kinds: "bolt" (BossBolt), "spike" (GroundSpike), "rain" (FallingShard),
# "wave" (Shockwave). Bolt settings: gravity (px/s²), spin (turns/s), radius (px). Spike: warning tint.
HAZARDS = {
    "anchor_rivet": ("bolt", dict(gravity=380.0, spin=2.0, radius=5)),
    "foam_wave": ("wave", {}),
    "gust_bolt": ("bolt", dict(gravity=0.0, spin=0.0, radius=7)),
    "meadow_wave": ("wave", {}),
    "root_spike": ("spike", dict(tint="9affc8")),
    "spore_bomb": ("rain", dict(height=24)),
    "bubble_bolt": ("bolt", dict(gravity=160.0, spin=0.0, radius=7)),
    "tide_wave": ("wave", {}),
    "coral_chunk": ("rain", dict(height=32)),
    "sun_spear": ("rain", dict(height=32)),
    "sand_spike": ("spike", dict(tint="ffc870")),
    "icicle": ("rain", dict(height=32)),
    "ice_spike": ("spike", dict(tint="a8e8ff")),
    "frost_wave": ("wave", {}),
    "frost_bolt": ("bolt", dict(gravity=0.0, spin=0.0, radius=6)),
}

# Health, contact, hazard and xp come from tools/balance/balance_probe.gd -- apply (bosses take about
# 40 + level/2 normal hits; xp is the lower of the old reward and half the level's EXP bar).
# id: name, level, frame (w, h), feet y in the frame, body (w, h) in px, health, contact damage,
# hazard damage, EXP, embers, calm attacks, angry attacks, hazards {slam wave, rain, bolt, spike},
# minion, trophy (id, name, description, price), potions, extra boss settings
BOSSES = {
    "anchor_warden": dict(
        name="The Anchor Warden", level=8, frame=(300, 300), feet=290, body=(40, 52), health=4400, contact=44,
        hazard=34, xp=22, embers=90, calm=[SLAM, VOLLEY], angry=[SLAM, VOLLEY, CHARGE],
        wave="foam_wave", bolt="anchor_rivet", extra=dict(walk_speed=26.0, angry_walk_speed=38.0, charge_speed=190.0,
                                                          bolt_speed=190.0, bolt_origin="Vector2(20, -56)"),
        trophy=("anchor_cog", "Anchor Warden's Cog", "A heavy brass cog from the old keeper machine. Its amber lamp-glass "
                "still glows. Proof that you quieted the guardian of the Anchor Lighthouse.", 60),
        potions=["kelp_tonic", "skyberry_juice"]),
    "galebrow": dict(
        name="Galebrow, the Mill Ram", level=12, frame=(360, 300), feet=294, body=(52, 48), health=10000, contact=58,
        hazard=45, xp=45, embers=120, calm=[SLAM, VOLLEY, CHARGE], angry=[SLAM, VOLLEY, CHARGE, SUMMON],
        wave="meadow_wave", bolt="gust_bolt", minion="tufthop",
        extra=dict(walk_speed=34.0, angry_walk_speed=50.0, charge_speed=250.0, bolt_speed=150.0, bolt_spread=10.0,
                   bolt_origin="Vector2(40, -40)", leap_speed=300.0),
        trophy=("millsail_horn", "Millsail Horn", "A curl of Galebrow's horn with its little windmill sail. Blow "
                "through it and a breeze answers from far away.", 90),
        potions=["kelp_tonic", "skyberry_juice"]),
    "hollowhart": dict(
        name="Hollowhart", level=30, frame=(400, 380), feet=370, body=(60, 60), health=74000, contact=111, hazard=85,
        xp=1150, embers=300, calm=[ERUPT, RAIN, SLAM], angry=[ERUPT, RAIN, CHARGE, SUMMON],
        wave="meadow_wave", rain="spore_bomb", spike="root_spike", minion="sporepuff",
        extra=dict(walk_speed=30.0, angry_walk_speed=46.0, charge_speed=260.0, shard_spread=170.0),
        trophy=("heartwood_ember", "Heartwood Spirit-Light", "The green light that burned in Hollowhart's chest, held "
                "in a ring of its heartwood. The whole Deepwood seems to breathe easier.", 260),
        potions=["forest_tonic", "nectar_draught"]),
    "coralback": dict(
        name="Coralback, the Tide Hermit", level=40, frame=(400, 320), feet=308, body=(70, 52), health=160000,
        contact=231, hazard=178, xp=1900, embers=390, calm=[VOLLEY, SLAM], angry=[VOLLEY, SLAM, CHARGE, RAIN],
        wave="tide_wave", rain="coral_chunk", bolt="bubble_bolt",
        extra=dict(walk_speed=28.0, angry_walk_speed=42.0, charge_speed=270.0, charge_time=1.4, bolt_speed=170.0,
                   bolt_origin="Vector2(60, -40)", bolts_per_volley=4, angry_bolts_per_volley=6),
        trophy=("drowned_lantern", "Drowned Lantern", "The ship's lantern Coralback wore in its coral. It still burns, "
                "though nobody knows what feeds it.", 360),
        potions=["coconut_milk", "mango_nectar"]),
    "sunscarab": dict(
        name="Sunscarab, the Dune Sovereign", level=50, frame=(360, 360), feet=348, body=(66, 58), health=270000,
        contact=380, hazard=292, xp=2700, embers=480, calm=[RAIN, ERUPT, SLAM], angry=[RAIN, ERUPT, CHARGE, SUMMON],
        wave="meadow_wave", rain="sun_spear", spike="sand_spike", minion="scarabite",
        extra=dict(walk_speed=26.0, angry_walk_speed=40.0, charge_speed=290.0, shards_per_rain=6,
                   angry_shards_per_rain=9),
        trophy=("sundisc_shard", "Sundisc Shard", "A broken piece of the sun disc Sunscarab carried. It is warm in your "
                "hand, even at night.", 480),
        potions=["date_cake", "mint_tea"]),
    "rimeback": dict(
        name="Rimeback, the Glacier Bear", level=60, frame=(440, 400), feet=388, body=(80, 70), health=410000,
        contact=467, hazard=359, xp=4000, embers=600, calm=[RAIN, SLAM, ERUPT], angry=[RAIN, SLAM, ERUPT, CHARGE, VOLLEY],
        wave="frost_wave", rain="icicle", spike="ice_spike", bolt="frost_bolt",
        extra=dict(walk_speed=24.0, angry_walk_speed=38.0, charge_speed=280.0, bolt_speed=200.0, bolt_spread=12.0,
                   bolt_origin="Vector2(84, -50)", shards_per_rain=6, angry_shards_per_rain=9, spike_gap=50.0),
        trophy=("glacier_heart", "Glacier Heart", "The blue heart of the glacier on Rimeback's back, with a thread of "
                "frozen aurora inside. It never melts.", 600),
        potions=["hot_cocoa", "berry_cordial"]),
}
SIGNATURE = {"anchor_warden": "bellwright_helm", "galebrow": "galebrow_fleece", "hollowhart": "glowcap_antler_crown",
             "coralback": "coralback_crushers", "sunscarab": "sovereign_sunstriders", "rimeback": "rimeback_mantle"}


def color(hex_value: str, alpha: float = 1.0) -> str:
    r, g, b = (int(hex_value[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return f"Color({r:.3g}, {g:.3g}, {b:.3g}, {alpha:g})"


def hazard_scene(hid: str) -> str:
    kind, cfg = HAZARDS[hid]
    tex = f"res://assets/sprites/{hid}/{hid}.png"
    if kind == "bolt":
        return "\n".join([
            "[gd_scene format=3]", "",
            '[ext_resource type="Script" path="res://scripts/enemies/boss_bolt.gd" id="1_script"]',
            '[ext_resource type="Script" path="res://scripts/components/hitbox.gd" id="2_hitbox"]',
            f'[ext_resource type="Texture2D" path="{tex}" id="3_tex"]', "",
            '[sub_resource type="CircleShape2D" id="CircleShape2D_bolt"]', f"radius = {cfg['radius']}.0", "",
            f'[node name="{hid.title().replace("_", "")}" type="Node2D"]', "z_index = 3", 'script = ExtResource("1_script")',
            f"gravity = {cfg['gravity']}", f"spin = {cfg['spin']}", "",
            '[node name="Visual" type="Node2D" parent="."]', "",
            '[node name="Sprite" type="Sprite2D" parent="Visual"]', "scale = Vector2(0.25, 0.25)",
            'texture = ExtResource("3_tex")', "",
            '[node name="Hitbox" type="Area2D" parent="."]', "collision_layer = 16", "collision_mask = 0",
            "monitoring = false", 'script = ExtResource("2_hitbox")', "damage = 20", "knockback_force = 140.0",
            "knockback_lift = 110.0", "",
            '[node name="CollisionShape2D" type="CollisionShape2D" parent="Hitbox"]',
            'shape = SubResource("CircleShape2D_bolt")', ""])
    if kind == "spike":
        return "\n".join([
            "[gd_scene format=3]", "",
            '[ext_resource type="Script" path="res://scripts/enemies/ground_spike.gd" id="1_script"]',
            '[ext_resource type="Script" path="res://scripts/components/hitbox.gd" id="2_hitbox"]',
            f'[ext_resource type="Texture2D" path="{tex}" id="3_tex"]',
            '[ext_resource type="Texture2D" path="res://assets/sprites/ground_warning/ground_warning.png" id="4_warn"]', "",
            '[sub_resource type="RectangleShape2D" id="RectangleShape2D_spike"]', "size = Vector2(12, 34)", "",
            f'[node name="{hid.title().replace("_", "")}" type="Node2D"]', "z_index = 3", 'script = ExtResource("1_script")', "",
            '[node name="Warning" type="Sprite2D" parent="."]', f"modulate = {color(cfg['tint'])}",
            "position = Vector2(0, -4)", "scale = Vector2(0.25, 0.25)", 'texture = ExtResource("4_warn")', "",
            '[node name="Spike" type="Node2D" parent="."]', "",
            '[node name="Sprite" type="Sprite2D" parent="Spike"]', "position = Vector2(0, -20)",
            "scale = Vector2(0.25, 0.25)", 'texture = ExtResource("3_tex")', "",
            '[node name="Hitbox" type="Area2D" parent="Spike"]', "collision_layer = 16", "collision_mask = 0",
            "monitoring = false", 'script = ExtResource("2_hitbox")', "damage = 30", "knockback_force = 120.0",
            "knockback_lift = 260.0", "",
            '[node name="CollisionShape2D" type="CollisionShape2D" parent="Spike/Hitbox"]', "position = Vector2(0, -17)",
            'shape = SubResource("RectangleShape2D_spike")', ""])
    if kind == "rain":
        h = cfg["height"]
        return "\n".join([
            "[gd_scene format=3]", "",
            '[ext_resource type="Script" path="res://scripts/enemies/falling_shard.gd" id="1_script"]',
            '[ext_resource type="Script" path="res://scripts/components/hitbox.gd" id="2_hitbox"]',
            f'[ext_resource type="Texture2D" path="{tex}" id="3_tex"]',
            '[ext_resource type="Texture2D" path="res://assets/sprites/warden_glint/warden_glint.png" id="4_glint"]', "",
            '[sub_resource type="RectangleShape2D" id="RectangleShape2D_shard"]', f"size = Vector2(8, {h - 8})", "",
            f'[node name="{hid.title().replace("_", "")}" type="Node2D"]', "z_index = 3", 'script = ExtResource("1_script")', "",
            '[node name="Glint" type="Sprite2D" parent="."]', "scale = Vector2(0.25, 0.25)", 'texture = ExtResource("4_glint")', "",
            '[node name="Shard" type="Node2D" parent="."]', "",
            '[node name="Sprite" type="Sprite2D" parent="Shard"]', "scale = Vector2(0.25, 0.25)", 'texture = ExtResource("3_tex")', "",
            '[node name="Hitbox" type="Area2D" parent="Shard"]', "collision_layer = 16", "collision_mask = 0",
            "monitoring = false", 'script = ExtResource("2_hitbox")', "damage = 30", "knockback_force = 120.0",
            "knockback_lift = 100.0", "",
            '[node name="CollisionShape2D" type="CollisionShape2D" parent="Shard/Hitbox"]',
            'shape = SubResource("RectangleShape2D_shard")', "",
            '[node name="GroundRay" type="RayCast2D" parent="Shard"]', f"position = Vector2(0, {h // 4})",
            "target_position = Vector2(0, 8)", ""])
    return "\n".join([  # wave
        "[gd_scene format=3]", "",
        '[ext_resource type="Script" path="res://scripts/enemies/shockwave.gd" id="1_script"]',
        '[ext_resource type="Script" path="res://scripts/components/hitbox.gd" id="2_hitbox"]',
        f'[ext_resource type="Texture2D" path="{tex}" id="3_tex"]', "",
        '[sub_resource type="RectangleShape2D" id="RectangleShape2D_wave"]', "size = Vector2(36, 16)", "",
        f'[node name="{hid.title().replace("_", "")}" type="Node2D"]', "z_index = 3", 'script = ExtResource("1_script")', "",
        '[node name="Visual" type="Node2D" parent="."]', "",
        '[node name="Sprite" type="Sprite2D" parent="Visual"]', "position = Vector2(0, -12)", "scale = Vector2(0.25, 0.25)",
        'texture = ExtResource("3_tex")', "",
        '[node name="Hitbox" type="Area2D" parent="."]', "collision_layer = 16", "collision_mask = 0", "monitoring = false",
        'script = ExtResource("2_hitbox")', "damage = 34", "knockback_force = 200.0", "knockback_lift = 220.0", "",
        '[node name="CollisionShape2D" type="CollisionShape2D" parent="Hitbox"]', "position = Vector2(0, -8)",
        'shape = SubResource("RectangleShape2D_wave")', ""])


def boss_scene(bid: str, b: dict) -> str:
    ext = [('Script', "res://scripts/enemies/boss.gd", "1_boss"),
           ('Script', "res://scripts/components/health.gd", "2_health"),
           ('Script', "res://scripts/components/hurtbox.gd", "3_hurtbox"),
           ('Script', "res://scripts/components/hitbox.gd", "4_hitbox"),
           ('SpriteFrames', f"res://assets/sprites/{bid}/{bid}_frames.tres", "5_frames"),
           ('Resource', f"res://data/loot/{bid}_loot.tres", "6_loot")]
    props = []
    for key, prop in (("wave", "shockwave_scene"), ("rain", "shard_scene"), ("bolt", "bolt_scene"), ("spike", "spike_scene")):
        if key in b:
            ext.append(("PackedScene", f"res://scenes/enemies/{b[key]}.tscn", f"h_{key}"))
            props.append(f'{prop} = ExtResource("h_{key}")')
    if "minion" in b:
        ext.append(("PackedScene", f"res://scenes/enemies/{b['minion']}.tscn", "h_minion"))
        props.append('minion_scene = ExtResource("h_minion")')
    fw, fh = b["frame"]
    bw, bh = b["body"]
    sprite_y = -(b["feet"] - fh / 2) / 4
    attacks = lambda lst: "Array[int]([%s])" % ", ".join(str(a) for a in lst)
    lines = ["[gd_scene format=3]", ""]
    lines += [f'[ext_resource type="{t}" path="{p}" id="{i}"]' for t, p, i in ext]
    lines += ["",
              '[sub_resource type="RectangleShape2D" id="RectangleShape2D_body"]', f"size = Vector2({bw}, {bh})", "",
              '[sub_resource type="RectangleShape2D" id="RectangleShape2D_hurt"]', f"size = Vector2({bw + 12}, {bh + 10})", "",
              '[sub_resource type="RectangleShape2D" id="RectangleShape2D_contact"]', f"size = Vector2({bw + 2}, {bh - 4})", "",
              f'[node name="{bid.title().replace("_", "")}" type="CharacterBody2D"]', "collision_layer = 4", "collision_mask = 1",
              "floor_snap_length = 6.0", 'script = ExtResource("1_boss")', "puff_scale = 3.0", "death_time = 1.2",
              "death_pop = 14.0", "death_tilt = 0.25", f'display_name = "{b["name"]}"',
              f"calm_attacks = {attacks(b['calm'])}", f"angry_attacks = {attacks(b['angry'])}",
              f"hazard_damage = {b['hazard']}"] + props
    for k, v in b.get("extra", {}).items():
        lines.append(f"{k} = {v}")
    lines += [f'kind_id = &"{bid}"', f"level = {b['level']}", f"ember_drop = {b['embers']}", 'loot = ExtResource("6_loot")',
              f"xp_reward = {b['xp']}", "hurt_stun_time = 0.0", "knockback_taken = 0.05", "",
              '[node name="CollisionShape2D" type="CollisionShape2D" parent="."]', f"position = Vector2(0, {-bh / 2:g})",
              'shape = SubResource("RectangleShape2D_body")', "",
              '[node name="Visual" type="Node2D" parent="."]', "",
              '[node name="Sprite" type="AnimatedSprite2D" parent="Visual"]', f"position = Vector2(0, {sprite_y:g})",
              "scale = Vector2(0.25, 0.25)", 'sprite_frames = ExtResource("5_frames")', 'animation = &"walk"',
              'autoplay = "walk"', "",
              '[node name="Health" type="Node" parent="."]', 'script = ExtResource("2_health")',
              f"max_health = {b['health']}", "",
              '[node name="Hurtbox" type="Area2D" parent="."]', "collision_layer = 0", "collision_mask = 8",
              "monitorable = false", 'script = ExtResource("3_hurtbox")', "invincibility_time = 0.15", "",
              '[node name="CollisionShape2D" type="CollisionShape2D" parent="Hurtbox"]',
              f"position = Vector2(0, {-(bh + 10) / 2:g})", 'shape = SubResource("RectangleShape2D_hurt")', "",
              '[node name="ContactHitbox" type="Area2D" parent="."]', "collision_layer = 16", "collision_mask = 0",
              "monitoring = false", 'script = ExtResource("4_hitbox")', f"damage = {b['contact']}",
              "knockback_force = 240.0", "knockback_lift = 180.0", "",
              '[node name="CollisionShape2D" type="CollisionShape2D" parent="ContactHitbox"]',
              f"position = Vector2(0, {-bh / 2:g})", 'shape = SubResource("RectangleShape2D_contact")', ""]
    return "\n".join(lines)


def loot(bid: str, b: dict) -> str:
    rows = [(b["trophy"][0], 1.0, 1)] + [(p, 1.0, 4) for p in b["potions"]]
    rows += [(SIGNATURE[bid], SIGNATURE_CHANCE, 1)]
    rows += [(f"scroll_{s}_60", 0.35, 1) for s in ("weapon", "hat", "coat", "gloves", "shoes")]
    rows += [(f"scroll_{s}_10", 0.12, 1) for s in ("weapon", "coat")]
    return "\n".join([
        '[gd_resource type="Resource" script_class="LootTable" load_steps=2 format=3]', "",
        '[ext_resource type="Script" path="res://scripts/systems/loot_table.gd" id="1_script"]', "",
        "[resource]", 'script = ExtResource("1_script")',
        "item_ids = Array[StringName]([%s])" % ", ".join(f'&"{r[0]}"' for r in rows),
        "chances = Array[float]([%s])" % ", ".join(f"{r[1]:g}" for r in rows),
        "max_counts = Array[int]([%s])" % ", ".join(str(r[2]) for r in rows), ""])


def trophy(tid: str, name: str, about: str, price: int) -> str:
    return "\n".join([
        '[gd_resource type="Resource" script_class="ItemData" load_steps=3 format=3]', "",
        '[ext_resource type="Script" path="res://scripts/systems/item_data.gd" id="1_script"]',
        f'[ext_resource type="Texture2D" path="res://assets/items/{tid}.png" id="2_icon"]', "",
        "[resource]", 'script = ExtResource("1_script")', f'id = &"{tid}"', f'display_name = "{name}"',
        f'description = "{about}"', "kind = 2", 'icon = ExtResource("2_icon")', "max_stack = 20", "rarity = 3",
        f"price = {price}", ""])


def write(rel: str, text: str) -> None:
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print("wrote", rel)


if __name__ == "__main__":
    for hid in HAZARDS:
        write(f"scenes/enemies/{hid}.tscn", hazard_scene(hid))
    for bid, b in BOSSES.items():
        write(f"scenes/enemies/{bid}.tscn", boss_scene(bid, b))
        write(f"data/loot/{bid}_loot.tres", loot(bid, b))
        write(f"data/items/{b['trophy'][0]}.tres", trophy(*b["trophy"]))
