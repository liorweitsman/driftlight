"""Writes the quest files (data/quests/<id>.tres) and the parcels you carry for deliveries
(data/items/<parcel>.tres) from one table, so quests are easy to read and balance side by side.

    python3 tools/data/build_quests.py

Kinds: SLAY (defeat `count` creatures of kind `target`), COLLECT (bring `count` of item `target`;
they're taken when you hand it in), DELIVER (carry the parcel to `turn_in`).
A quest's EXP is the table's number, but never more than QUEST_XP_SHARE of the EXP bar at the quest's level
(the curve in GameState: XP_BASE * XP_GROWTH^(level-1)), so quests help along without handing out levels.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SLAY, COLLECT, DELIVER = 0, 1, 2
# Most of the level's EXP bar one quest gives (0.35 = 35%), and GameState's xp_base / xp_growth.
QUEST_XP_SHARE = 0.35
XP_BASE, XP_GROWTH = 12, 1.2


def quest_xp(q):
    """The quest's EXP: its table number, capped at QUEST_XP_SHARE of the bar at its level."""
    bar = XP_BASE * XP_GROWTH ** (q.get("level", 1) - 1)
    return max(1, min(q["xp"], round(bar * QUEST_XP_SHARE)))


# parcel id, name, description (icons are drawn by tools/art/draw_items.py)
PARCELS = [
    ("tali_letter", "Tali's Letter", "A folded letter sealed with a kite stamp, addressed to Mira."),
    ("corran_letter", "Corran's Letter", "Sealed with grey wax and tied with kite-string. For Oren, the lamplighter of Prism Hollow."),
    ("corran_seed", "Lighthouse Seed", "A warm, faintly glowing seed from the garden of the old lighthouse. For Rowan, in Mossbell."),
    ("rowan_root", "Humming Root", "A living root from under the Elder Tree. It hums when you hold it to your ear. For Ama, in Coralcove."),
    ("star_compass", "Star Compass", "Tamsin's brass compass. Its needle points at stolen light. For Halden, in Hollowfrost."),
    ("tide_pearl", "Tide Pearl", "A sea-blue pearl that glows when stolen light passes near. For Tamsin, in Dunehaven."),
    ("bram_parcel", "Bram's Parcel", "A heavy little box wrapped in sailcloth. It clinks. For Mira, in Windlight."),
]

QUESTS = [
    # ---- Main story: "The Fading Lights" (blue marks). Lighthouses across the sky are dimming.
    dict(id="story_1_dim_lights", title="The Dim Lights", giver="Tali", kind=SLAY, target="hush", count=6, level=1,
         story=True,
         offer="Have you noticed? The lighthouse on the Shoals burns lower every night. And wherever it's darkest, the"
               " Hush gather. Drive off six of them near the light, and I'll tell Corran what we saw.",
         progress="Six Hush, out on the Rope Shoals near the lighthouse.",
         done="The flame steadied when they scattered! The Hush feed on light, I'm sure of it. Corran will want to"
              " hear this. He's on the hill.",
         xp=25, embers=30, items=[("kelp_tonic", 3)]),
    dict(id="story_2_hush_dust", title="What the Hush Leave", giver="Corran", kind=COLLECT, target="hush_dust",
         count=8, level=5, requires="story_1_dim_lights", story=True,
         offer="Tali told me. When a Hush fades, it leaves a grey dust that hums. If they truly drink light, the dust"
               " will remember it. Bring me eight pouches and I will listen to them.",
         progress="Eight pouches of Hush Dust. Every Hush on the isles carries some.",
         done="Listen... it hums with a lighthouse's song, but not ours. This light came from far over the Cloud Sea."
              " Something there is calling the light away.",
         xp=60, embers=60, items=[("skyberry_juice", 3)]),
    dict(id="story_3_over_the_sea", title="Letter to the Lamplighter", giver="Corran", kind=DELIVER,
         parcel="corran_letter", turn_in="Oren", level=10, requires="story_2_hush_dust", story=True,
         offer="There is an old friend in the Glass Reach: Oren, who keeps the lamps of Prism Hollow. If the light is"
               " flowing anywhere, he will have seen it. Take him this letter. Bram's ferry waits at the far dock.",
         progress="Oren keeps the lamps in Prism Hollow, across the Cloud Sea. Take the ferry from the Windward Isles.",
         done="Corran's hand, after all these years! ...So it's the same on the isles. Our lamps fade too, and every"
              " night the aurora over the Wood grows brighter. Brighter, and closer to the ground.",
         xp=90, embers=80),
    dict(id="story_4_lens", title="A Lens for the Deep", giver="Oren", kind=COLLECT, target="glass_shard", count=12,
         level=13, requires="story_3_over_the_sea", story=True,
         offer="I want to see where the light goes. With twelve clear Glass Shards I can grind a lens strong enough to"
               " look into Aurora Deep. The Shardlings grow the best ones.",
         progress="Twelve Glass Shards from the Shardlings, for the lens.",
         done="Look through it. There, past Aurora Deep: a heart of crystal, drinking the aurora down. And something"
              " huge sleeping around it. A warden.",
         xp=150, embers=150, items=[("glow_tonic", 3), ("scroll_weapon_60", 1)]),
    dict(id="story_5_warden", title="The Warden of the Heart", giver="Oren", kind=SLAY, target="prism_warden", count=1,
         level=18, requires="story_4_lens", story=True,
         offer="The Prism Warden guards the Aurora Heart, east past Aurora Deep. While it stands, every light in the"
               " sky drains into that crystal. Rest at the lighthouse before the arena. And watch the ground: it"
               " glints before the shards fall.",
         progress="The Prism Warden waits in the Aurora Heart, east of Aurora Deep. Watch for its leap and its charge.",
         done="The aurora is settling back into the sky, and my lamps... they're bright again! You did it.",
         xp=380, embers=500, items=[("crystal_dew", 5), ("scroll_coat_60", 1)]),
    dict(id="story_6_core", title="The Warden's Heart", giver="Oren", kind=COLLECT, target="warden_core", count=1,
         turn_in="Corran", level=18, requires="story_5_warden", story=True,
         offer="The Warden left its core behind. It still glows with all the light it swallowed. Corran will know what"
               " to do with it. Take it to him on the Windward Isles.",
         progress="Bring a Warden Core to Corran in Windlight.",
         done="So much light in so small a stone. The isles' lighthouse is burning bright again, thanks to you. But"
              " the Hush did not drink this light for themselves... someone taught them. We will speak of it again.",
         xp=300, embers=400, items=[("scroll_weapon_60", 2), ("glow_tonic", 5)]),
    dict(id="story_7_deepwood", title="Whispers in the Deepwood", giver="Corran", kind=DELIVER,
         parcel="corran_seed", turn_in="Rowan", level=20, requires="story_6_core", story=True,
         offer="The Warden was taught to drink the light, and the trail leads into the Deepwood. Take this seed from"
               " the old lighthouse garden to Rowan in Mossbell. Bram's ferry sails there from Prism Hollow.",
         progress="Take the seed to Rowan in Mossbell. Bram's ferry leaves from the east pier of Prism Hollow.",
         done="A lighthouse seed... I have not seen one in fifty years. Corran was right to send you. The forest is"
              " sick, child, and the sickness has a smell of old light.",
         xp=420, embers=300, items=[("forest_tonic", 5)]),
    dict(id="story_8_moss", title="Moss Gone Grey", giver="Rowan", kind=COLLECT, target="mossy_bark", count=12,
         level=21, requires="story_7_deepwood", story=True,
         offer="The Mosslings carry the forest's moss on their backs. Lately it has turned grey, like Hush dust. Bring"
               " me twelve pieces of their bark and I will read what is written in it.",
         progress="Twelve pieces of Mossy Bark, from the Mosslings on the Mossy Trail.",
         done="Grey to the root. Something is pulling the green out of them, the same way the Hush pulled the light"
              " from your lighthouses.",
         xp=520, embers=350, items=[("nectar_draught", 5)]),
    dict(id="story_9_thorns", title="Thorns on the Path", giver="Rowan", kind=SLAY, target="thornback", count=15,
         level=23, requires="story_8_moss", story=True,
         offer="The Thornbacks have gone wild and charge anything that moves on the Fallen Giant. The pilgrims to the"
               " Elder Tree cannot pass. Calm fifteen of them.",
         progress="Fifteen Thornbacks, on the Fallen Giant and in the Rootbound Ruins.",
         done="The path is open. You fight like the wind and wait like a tree. That is rare.",
         xp=640, embers=420, items=[("scroll_weapon_60", 1)]),
    dict(id="story_10_spores", title="The Glowing Rot", giver="Rowan", kind=COLLECT, target="spore_dust", count=10,
         level=25, requires="story_9_thorns", story=True,
         offer="The Sporepuffs of Glowcap Hollow shine brighter every night, brighter than any mushroom should. Bring"
               " me ten pinches of their dust. If they glow with stolen light, I will know.",
         progress="Ten pinches of Spore Dust. Glowcap Hollow is through the hollow trunk on the Fallen Giant.",
         done="Stolen light, just as I feared. It drains down the roots to the Elder Tree... and something there"
              " is drinking it.",
         xp=760, embers=500, items=[("forest_tonic", 5), ("scroll_coat_60", 1)]),
    dict(id="story_11_elder", title="Under the Elder Tree", giver="Rowan", kind=SLAY, target="thornback", count=20,
         level=27, requires="story_10_spores", story=True,
         offer="The Elder Grove is overrun. The oldest Thornbacks guard the roots now, as if someone set them there."
               " Clear twenty of them, and look closely at the Elder Tree while you are there.",
         progress="Twenty Thornbacks. The Elder Grove lies east of the Rootbound Ruins.",
         done="And the roots? Glowing, you say, and humming... Then the thief is not in the forest. It is under it,"
              " and under the sky itself. We will need to go further than any ferry sails.",
         xp=900, embers=650, items=[("eldergrove_circlet", 1)]),
    dict(id="story_12_tides", title="Where the Light Drains", giver="Rowan", kind=DELIVER,
         parcel="rowan_root", turn_in="Ama", level=30, requires="story_11_elder", story=True,
         offer="The Elder Tree's roots run deeper than the island. They drink from the sea of clouds itself, and"
               " the stolen light flows downhill, south, to the Sunfall Isles. Take this root to Ama in Coralcove."
               " Ama will know how to listen to it. Bram sails there from the east side of Mossbell.",
         progress="Take the root to Ama in Coralcove. Bram's ferry sails from the east side of Mossbell.",
         done="A living root, still humming... Yes. I hear it. The same song the sea sings at night, when it glows"
              " where it should be dark.",
         xp=1100, embers=700, items=[("coconut_milk", 6)]),
    dict(id="story_13_husks", title="Nutling Mischief", giver="Ama", kind=COLLECT, target="coconut_husk", count=15,
         level=31, requires="story_12_tides", story=True,
         offer="The Nutlings used to be shy. Now they hop about at night, glowing faintly. Bring me fifteen of their"
               " husks, and I will boil them and read the light inside.",
         progress="Fifteen Coconut Husks, from the Nutlings on Palm Shore.",
         done="Look at the steam. Gold, not white. Somebody has been feeding them stolen light, little by little.",
         xp=1300, embers=800, items=[("mango_nectar", 6)]),
    dict(id="story_14_jelly", title="The Glowing Tide", giver="Ama", kind=SLAY, target="jellybloom", count=20,
         level=33, requires="story_13_husks", story=True,
         offer="The Jellyblooms carry the light down to the Sunken Reef and leave it there, like bees with honey."
               " Calm twenty of them before they swarm the lagoon.",
         progress="Twenty Jellyblooms, at Lagoon Falls and in the Sunken Reef (through the portal by the water).",
         done="The lagoon is dark again, the way the night should be. But the reef... the reef is still shining.",
         xp=1500, embers=900, items=[("scroll_gloves_60", 1)]),
    dict(id="story_15_pincers", title="Claws on the Steps", giver="Ama", kind=COLLECT, target="snapclaw_pincer",
         count=15, level=35, requires="story_14_jelly", story=True,
         offer="The Snapclaws guard the old jungle steps now, the path the light takes inland. Bring me fifteen of"
               " their pincers so I can make a key for the stone faces.",
         progress="Fifteen Snapclaw Pincers, from the Snapclaws on the Jungle Steps and Stormbreak Cape.",
         done="Click, click... There. The faces will open their mouths for this. Inside, the old people kept maps"
              " of where the light goes.",
         xp=1700, embers=1000, items=[("coconut_milk", 6), ("scroll_coat_60", 1)]),
    dict(id="story_16_cape", title="Storm at the World's Edge", giver="Ama", kind=SLAY, target="snapclaw", count=25,
         level=37, requires="story_15_pincers", story=True,
         offer="The map in the stone shows the light flowing past Stormbreak Cape, over the edge of the isles, and"
               " on toward a desert of sand that floats on nothing. Clear the cape so we can watch where it goes.",
         progress="Twenty-five Snapclaws. Stormbreak Cape is east of the Jungle Steps.",
         done="I saw it from the cape, when the lightning flashed: a river of light, pouring toward the dunes far"
              " away. The thief is waiting at the end of it, child. We will find a way to follow.",
         xp=1900, embers=1200, items=[("sunfall_diadem", 1)]),
    dict(id="story_17_sands", title="Follow the River of Light", giver="Ama", kind=DELIVER,
         parcel="tide_pearl", turn_in="Tamsin", level=40, requires="story_16_cape", story=True,
         offer="This pearl grew where the light pooled in the reef. It glows when stolen light passes near."
               " Take it to Tamsin, the star-reader of Dunehaven, in the Sandsea. Bram's second ferry sails there"
               " from the east end of Coralcove.",
         progress="Take the Tide Pearl to Tamsin in Dunehaven. The ferry sails from the east end of Coralcove.",
         done="Ama's pearl... and it is glowing already, here in my hand. Then the river of light runs right past"
              " our town. The stars were not lying.",
         xp=2200, embers=1300, items=[("date_cake", 6)]),
    dict(id="story_18_shells", title="Golden Backs", giver="Tamsin", kind=COLLECT, target="scarab_shell", count=15,
         level=41, requires="story_17_sands", story=True,
         offer="The Scarabites roll their balls of sand toward the east every night now, as if something calls them."
               " Bring me fifteen of their shells. Old shells remember the paths they walked.",
         progress="Fifteen Scarab Shells, from the Scarabites on the Shimmer Dunes.",
         done="See how the spots line up when I lay them out? An arrow, pointing to the oasis. Clever beetles.",
         xp=2500, embers=1400, items=[("mint_tea", 6)]),
    dict(id="story_19_rays", title="Shadows over the Water", giver="Tamsin", kind=SLAY, target="duneray", count=20,
         level=43, requires="story_18_shells", story=True,
         offer="The Dunerays drink the light out of the oasis and glide it down into the old temple under the sand."
               " Twenty of them, before the pool dries up for good.",
         progress="Twenty Dunerays, at the Palm Oasis and in the Buried Temple (down the steps by the pool).",
         done="The water is blue again. But the temple... the temple below still hums like a hive.",
         xp=2800, embers=1600, items=[("scroll_shoes_60", 1)]),
    dict(id="story_20_flowers", title="A Key of Flowers", giver="Tamsin", kind=COLLECT, target="cactus_flower",
         count=15, level=45, requires="story_19_rays", story=True,
         offer="The temple's last door opens only for flowers that never wilt. The Cactlings carry them on their heads."
               " Fifteen, please, and mind the spines.",
         progress="Fifteen Cactus Flowers, from the Cactlings in the Buried Temple and the Red Canyon.",
         done="There. The door has opened, and behind it is a star chart older than this town, with one star"
              " painted black: over the ruins.",
         xp=3100, embers=1800, items=[("date_cake", 6), ("scroll_hat_60", 1)]),
    dict(id="story_21_starfall", title="Where the Stars Fall", giver="Tamsin", kind=SLAY, target="cactling", count=25,
         level=47, requires="story_20_flowers", story=True,
         offer="Every star that falls over the ruins is a drop of stolen light, gathered and thrown down to be hidden."
               " Clear the Starfall Ruins so I can watch the sky from the old tower.",
         progress="Twenty-five Cactlings. The Starfall Ruins are east of the Red Canyon.",
         done="I watched all night. The light rises from the ruins and flies north, to the snow, to the peaks"
              " where the cold keeps everything. Our thief is building something up there.",
         xp=3500, embers=2100, items=[("sandsea_crown", 1)]),
    dict(id="story_22_north", title="North, to the Snow", giver="Tamsin", kind=DELIVER,
         parcel="star_compass", turn_in="Halden", level=50, requires="story_21_starfall", story=True,
         offer="Take my star compass north to Halden of Hollowfrost. He has watched the peaks longer than I have"
               " watched the sky. The needle will lead you both. Bram's ferry sails from the east end of town.",
         progress="Take the Star Compass to Halden in Hollowfrost. The ferry sails from the east end of Dunehaven.",
         done="Tamsin's compass... and it points straight at the summit, as I feared. Sit, warm up. We have"
              " a mountain to climb.",
         xp=4000, embers=2400, items=[("hot_cocoa", 6)]),
    dict(id="story_23_fluff", title="Tracks in the Snow", giver="Halden", kind=COLLECT, target="snow_fluff", count=15,
         level=51, requires="story_22_north", story=True,
         offer="The Snowbuns used to sleep all winter. Now they hop about at night with glowing ears. Bring me"
               " fifteen tufts of their fluff, and I'll see what they have been rolling in.",
         progress="Fifteen Snow Fluff, from the Snowbuns on the Powder Slopes.",
         done="Gold dust in the fluff. They have been playing in the river of light as it flows uphill. Uphill!",
         xp=4500, embers=2600, items=[("berry_cordial", 6)]),
    dict(id="story_24_wisps", title="Lights in the Pines", giver="Halden", kind=SLAY, target="frostwisp", count=20,
         level=53, requires="story_23_fluff", story=True,
         offer="The Frostwisps carry the light through the pines like lanterns on a string. Calm twenty of them"
               " before the whole forest forgets what dark is.",
         progress="Twenty Frostwisps, in Pinewood Hollow and the Ice Caves (through the crack by the Frozen Falls).",
         done="The pines are dark and quiet again. Listen to that. Proper winter silence.",
         xp=5000, embers=2900, items=[("scroll_gloves_60", 1)]),
    dict(id="story_25_horns", title="A Key of Ice", giver="Halden", kind=COLLECT, target="ice_horn_shard", count=15,
         level=55, requires="story_24_wisps", story=True,
         offer="The path over Blizzard Ridge is sealed with ice that only Icehorn horn can cut. Fifteen shards"
               " and I'll carve you a key.",
         progress="Fifteen Ice Horn Shards, from the Icehorns at the Frozen Falls and in the Ice Caves.",
         done="There. A key of horn and ice. The ridge will open for you. What waits beyond, I can't say.",
         xp=5500, embers=3200, items=[("hot_cocoa", 6), ("scroll_hat_60", 1)]),
    dict(id="story_26_summit", title="The Tower that Drinks the Sky", giver="Halden", kind=SLAY, target="icehorn",
         count=25, level=57, requires="story_25_horns", story=True,
         offer="The Icehorns guard the last climb as if someone pays them to. Clear the way over the ridge and up to"
               " the Cold Summit, and look at that tower with your own eyes.",
         progress="Twenty-five Icehorns, on Blizzard Ridge and the Cold Summit.",
         done="You saw it. A tower of black glass, drinking light out of the sky and sending it up, above the"
              " clouds, to somewhere none of us has been. That is where our thief lives, child. Rest now. When"
              " the way up is found, you will be the one to take it.",
         xp=6000, embers=3600, items=[("frostpeak_tiara", 1)]),
    # ---- Townspeople's quests
    dict(id="tali_quiet_shoals", title="Quiet the Shoals", giver="Tali", kind=SLAY, target="hush", count=8, level=1,
         offer="The Hush have crept all over the Rope Shoals. Could you clear out eight of them? Then the kite-runners can"
               " practise again.",
         progress="Still Hush out on the Shoals? Keep at it!",
         done="You did it! Listen... you can hear the wind again. Here, take these tonics.",
         xp=30, embers=30, items=[("kelp_tonic", 3)]),
    dict(id="tali_letter", title="A Letter for Mira", giver="Tali", kind=DELIVER, parcel="tali_letter", turn_in="Mira",
         level=1,
         offer="Would you take this letter to Mira at the shop? I'd go, but I promised to watch the kites.",
         progress="Mira's shop is just down the road.",
         done="A letter from Tali? She still writes with a kite stamp. Thank you, dear, here's something for the walk.",
         xp=15, embers=20),
    dict(id="mira_thread", title="Thread for Mending", giver="Mira", kind=COLLECT, target="frayed_thread", count=5,
         level=2,
         offer="My tonic bags keep tearing. The Hush drop frayed kite thread. Could you bring me five pieces?",
         progress="Five pieces of frayed thread, dear. The Hush on the Shoals carry it.",
         done="Lovely, that's plenty for mending. Take some Skyberry Juice for your trouble.",
         xp=40, embers=40, items=[("skyberry_juice", 3)]),
    dict(id="corran_gusts", title="Restless Winds", giver="Corran", kind=SLAY, target="gustling", count=10, level=5,
         offer="The Gustlings in the Meadows grow restless and knock the kites from the sky. Calm ten of them,"
               " and learn something of the wind while you do.",
         progress="The Gustlings drift east of town, in Windlight Meadows.",
         done="Well done. The wind remembers kindness and firmness both. These gloves served me once.",
         xp=90, embers=80, items=[("rope_gloves", 1)]),
    dict(id="mira_wisps", title="Bottled Breezes", giver="Mira", kind=COLLECT, target="gust_wisp", count=6, level=6,
         requires="mira_thread",
         offer="I've an idea for a new tonic: a breath of wind in every bottle. Bring me six Gust Wisps from the"
               " Gustlings?",
         progress="Six Gust Wisps, dear. The Gustlings in the Meadows have them.",
         done="Oh, they're tugging at the jar! Perfect. Here, a few tonics to keep you on your feet.",
         xp=110, embers=90, items=[("kelp_tonic", 5)]),
    dict(id="oren_lamp_crystals", title="Lamp Crystals", giver="Oren", kind=COLLECT, target="glass_shard", count=10,
         level=10,
         offer="Three lamps went dark last night. Shardlings grow the right kind of crystal on their backs."
               " Could you bring me ten Glass Shards?",
         progress="Ten Glass Shards. The Shardlings on the Glimmer Path drop them.",
         done="These will glow for a year! Prism Hollow thanks you. Take some Glow Tonic, it's what I drink on long"
              " nights.",
         xp=180, embers=120, items=[("glow_tonic", 3)]),
    dict(id="vessa_dust", title="Dust for the Furnace", giver="Vessa", kind=COLLECT, target="prism_dust", count=8,
         level=11,
         offer="My glass furnace needs Prism Dust to make colours. The moths shed it. Eight pinches, please?",
         progress="Prism Moths, out in the Glass Wood. Their wings shed the dust.",
         done="Look at that sparkle! I'll make something beautiful. Here, I sewed this hood from moth silk.",
         xp=200, embers=150, items=[("glasswing_hood", 1)]),
    dict(id="bram_parcel", title="Over the Cloud Sea", giver="Bram", kind=DELIVER, parcel="bram_parcel", turn_in="Mira",
         level=10,
         offer="Got a parcel for Mira in Windlight, but I can't leave the boat. Carry it over for me? The fare's on"
               " me when you get back... well, half of it.",
         progress="Mira's shop is in Windlight, on the Windward Isles. Take the ferry back over.",
         done="From Bram? He remembered! It's the glass vials I ordered. Thank you for carrying it all that way.",
         xp=120, embers=60),
    dict(id="oren_swarm", title="Shardling Swarm", giver="Oren", kind=SLAY, target="shardling", count=15, level=12,
         requires="oren_lamp_crystals",
         offer="Too many Shardlings now. They've started climbing the Crystal Stair and chewing the lamp posts. Thin"
               " them out? Fifteen should do it.",
         progress="The Shardlings swarm the Shard Hollow and the Crystal Stair.",
         done="The paths are safe again. You're a true lamplighter now. Take these, you've earned them.",
         xp=320, embers=200, items=[("crystal_dew", 3)]),
    dict(id="vessa_moths", title="Moths at the Window", giver="Vessa", kind=SLAY, target="prism_moth", count=12,
         level=14, requires="vessa_dust",
         offer="The moths have found my shop's light and they're cracking the windows! Could you chase off twelve?",
         progress="They come from the Lantern Grove and the Moth Glade.",
         done="Quiet at last. Take these tonics, and come back for more whenever you like.",
         xp=450, embers=250, items=[("glow_tonic", 5)]),
    dict(id="tali_kites", title="Kites in the Meadow", giver="Tali", kind=SLAY, target="gustling", count=6, level=4,
         requires="tali_quiet_shoals",
         offer="The kite-runners want to fly in the Meadows now, but the Gustlings keep snatching the kites. Chase off"
               " six for us?",
         progress="Six Gustlings, in Windlight Meadows east of town.",
         done="Look at them climb! Thank you! The runners made you this, it's a little crooked.",
         xp=40, embers=50, items=[("gull_bandana", 1)]),
    dict(id="mira_dust", title="Grey Tonic", giver="Mira", kind=COLLECT, target="hush_dust", count=10, level=8,
         requires="mira_wisps",
         offer="Corran says Hush Dust remembers light. I wonder if it could make a tonic glow... Ten pouches, dear?",
         progress="Ten pouches of Hush Dust from the Hush.",
         done="It glows! Just a little, but it glows. Here, some proper tonic while I work out the rest.",
         xp=80, embers=100, items=[("kelp_tonic", 5), ("skyberry_juice", 5)]),
    dict(id="corran_test", title="A Teacher's Test", giver="Corran", kind=SLAY, target="hush", count=25, level=9,
         requires="corran_gusts",
         offer="Before you choose your path, show me patience. Twenty-five Hush, without hurry and without rest.",
         progress="Twenty-five Hush. Patience.",
         done="Good. Strength grows from many small steps. This scroll will strengthen the weapon you choose.",
         xp=110, embers=120, items=[("scroll_weapon_100", 2)]),
    # The road to the 2nd job: Corran -> Rowan -> Corran's trial (Jobs.PATH_TRIAL), which opens the path choice.
    dict(id="path_1_bristles", title="A Teacher's Letter", giver="Corran", kind=COLLECT, target="thorn_bristle",
         count=12, level=25, needs_class=True,
         offer="Every class splits in two when it grows strong enough, and Rowan of the Deepwood keeps the old"
               " stories of both roads. Bring her twelve Thorn Bristles from the Thornbacks: she won't talk to"
               " empty hands.",
         progress="Twelve Thorn Bristles from the Thornbacks of the Deepwood, for Rowan.",
         turn_in="Rowan",
         done="Corran's student, with gifts! Sit. There are two roads for every class, and you will have to"
              " choose one. First, show me you can keep your head when the air itself fights you.",
         xp=700, embers=400, items=[("forest_tonic", 5)]),
    dict(id="path_2_spores", title="Clear Heads", giver="Rowan", kind=SLAY, target="sporepuff", count=20,
         level=27, requires="path_1_bristles", needs_class=True,
         offer="The Sporepuffs cloud the forest with dreams. Clear twenty of them and keep your head while you do."
               " Then go back to Corran: tell him you are ready for his trial.",
         progress="Twenty Sporepuffs in the Deepwood, then back to Corran in Windlight.",
         turn_in="Corran",
         done="Rowan sent word ahead: you kept your head. Good. When you reach level 30, my trial is waiting.",
         xp=1000, embers=500, items=[("scroll_weapon_60", 1)]),
    dict(id="trial_second_path", title="The Second Path", giver="Corran", kind=SLAY, target="snapclaw", count=30,
         level=30, requires="path_2_spores", needs_class=True,
         offer="You have grown past what I can teach in this town. Every class splits in two from here, and the"
               " choice must be earned. Go to the Sunfall Isles and defeat thirty Snapclaws. Then come and choose.",
         progress="Thirty Snapclaws on the Sunfall Isles, then back to Corran.",
         done="Thirty! Your hands are steady now. Sit, and I will show you the two paths your class can walk."
              " Choose with care: a path is for good.",
         xp=1500, embers=800, items=[("scroll_weapon_60", 2)]),
    dict(id="bram_sails", title="Wind for the Sails", giver="Bram", kind=COLLECT, target="gust_wisp", count=8, level=10,
         offer="The ferry's sails go slack halfway over. A few Gust Wisps tied to the mast would fix that. Eight?",
         progress="Eight Gust Wisps, from the Gustlings on the Windward Isles.",
         done="Feel that? She's pulling already! Here, for your trouble. And the next crossing's smoother.",
         xp=100, embers=120, items=[("scroll_shoes_60", 1)]),
    dict(id="vessa_silk", title="Moth-Silk Commission", giver="Vessa", kind=COLLECT, target="prism_dust", count=15,
         level=16, requires="vessa_moths",
         offer="A traveller ordered a full coat of moth silk. I need fifteen pinches of Prism Dust to dye it.",
         progress="Fifteen pinches of Prism Dust from the Prism Moths.",
         done="It turned out beautiful. The traveller won't miss a pair of boots from the scraps, I think.",
         xp=260, embers=300, items=[("aurora_striders", 1)]),
    dict(id="fennel_mosslings", title="Shy Little Mosslings", giver="Fennel", kind=SLAY, target="mossling", count=12,
         level=20,
         offer="The Mosslings have wandered right up to the town gate and they keep eating the lamp moss! Could you"
               " shoo twelve of them back down the trail?",
         progress="Twelve Mosslings, on the Mossy Trail east of town.",
         done="The lamps are glowing again! Thank you. Hazel says these boots are too big for her, they should fit you.",
         xp=420, embers=260, items=[("fernstep_boots", 1)]),
    dict(id="hazel_bristles", title="Bristle Brushes", giver="Hazel", kind=COLLECT, target="thorn_bristle", count=10,
         level=22,
         offer="Nothing sweeps a hive like a Thornback bristle brush. Bring me ten bristles and I'll pay well.",
         progress="Ten Thorn Bristles, from the Thornbacks past the Mossy Trail.",
         done="Look at these, stiff as a broom! Here, your pay, and a little honey tonic besides.",
         xp=480, embers=400, items=[("forest_tonic", 6)]),
    dict(id="hazel_spores", title="Glow Honey", giver="Hazel", kind=COLLECT, target="spore_dust", count=12, level=24,
         requires="hazel_bristles",
         offer="If I stir spore dust into honey, it glows in the jar. The children love it. Twelve pinches?",
         progress="Twelve pinches of Spore Dust, from the Sporepuffs in Glowcap Hollow.",
         done="Ooh, it's glowing already! You've earned a jar. And these scrolls a traveller left me.",
         xp=600, embers=420, items=[("nectar_draught", 6), ("scroll_gloves_60", 1), ("scroll_hat_60", 1)]),
    dict(id="fennel_puffs", title="Spores on the Wind", giver="Fennel", kind=SLAY, target="sporepuff", count=15,
         level=25, requires="fennel_mosslings",
         offer="The Sporepuffs are drifting out of Glowcap Hollow and Mossbell's washing is all glittery. Fifteen"
               " should thin them out!",
         progress="Fifteen Sporepuffs, in Glowcap Hollow and Rootbound Ruins.",
         done="Clean sheets at last! My grandmother wove this hood, she'd want someone brave to wear it.",
         xp=700, embers=450, items=[("leafcrown_hood", 1)]),
    dict(id="nalu_nutlings", title="Coconut Chaos", giver="Nalu", kind=SLAY, target="nutling", count=15, level=30,
         offer="The Nutlings keep stealing the surfboards! I've no idea what they want with them. Chase off fifteen?",
         progress="Fifteen Nutlings, on Palm Shore east of town.",
         done="Boards are back and only a little bit bitten. Here, take my old sandals. They've seen every beach.",
         xp=1000, embers=600, items=[("sandstride_sandals", 1)]),
    dict(id="suri_jelly", title="Jelly for Lamps", giver="Suri", kind=COLLECT, target="jelly_drop", count=12, level=32,
         offer="A drop of Jellybloom jelly in a jar glows all night, and it's cheaper than oil. Bring me twelve?",
         progress="Twelve Jelly Drops, from the Jellyblooms at Lagoon Falls.",
         done="Beautiful! The whole shop will glow tonight. Take some mango nectar for the trouble.",
         xp=1150, embers=800, items=[("mango_nectar", 8)]),
    dict(id="suri_husks", title="Husk Rope", giver="Suri", kind=COLLECT, target="coconut_husk", count=20, level=34,
         requires="suri_jelly",
         offer="Coconut husk makes the best rope in the sky. Twenty husks and I'll twist enough for Bram's whole ferry.",
         progress="Twenty Coconut Husks, from the Nutlings.",
         done="Bram will be thrilled. Well, Bram will grunt. Same thing. These gloves came in a crate, they're yours.",
         xp=1400, embers=900, items=[("pearl_gloves", 1), ("scroll_weapon_60", 1)]),
    dict(id="nalu_claws", title="King of the Cape", giver="Nalu", kind=SLAY, target="snapclaw", count=20, level=36,
         requires="nalu_nutlings",
         offer="Nobody can surf at Stormbreak Cape with the Snapclaws pinching ankles. Twenty of them, please. For surfing!",
         progress="Twenty Snapclaws, on the Jungle Steps and Stormbreak Cape.",
         done="The cape's open! First wave's yours. And this crown of flowers, the kids made it for whoever did it.",
         xp=1700, embers=1000, items=[("hibiscus_crown", 1)]),
    dict(id="kesh_scarabs", title="Beetles on the Road", giver="Kesh", kind=SLAY, target="scarabite", count=15, level=40,
         offer="The caravans can't get out of town with Scarabites rolling all over the road. Fifteen of them, friend?",
         progress="Fifteen Scarabites, on the Shimmer Dunes east of town.",
         done="The road's clear! The camels thank you. I thank you. Here, a wrap for the sun.",
         xp=2100, embers=1300, items=[("linen_wrap", 1), ("date_cake", 5)]),
    dict(id="leyla_scales", title="Warm Scales", giver="Leyla", kind=COLLECT, target="ray_scale", count=12, level=42,
         offer="Duneray scales stay warm all night. Sew them into a blanket and the coldest desert night is nothing."
               " Twelve, please?",
         progress="Twelve Ray Scales, from the Dunerays at the Palm Oasis.",
         done="Feel that, still warm! My grandmother will sleep like a cat. Have some tea on me.",
         xp=2400, embers=1400, items=[("mint_tea", 8)]),
    dict(id="leyla_shells", title="Golden Buttons", giver="Leyla", kind=COLLECT, target="scarab_shell", count=20,
         level=44, requires="leyla_scales",
         offer="Scarab shell makes the finest buttons. Twenty shells and every robe in my shop will shine.",
         progress="Twenty Scarab Shells, from the Scarabites.",
         done="Shiny! Customers will come from three islands away. These gloves are on the house.",
         xp=2700, embers=1600, items=[("sandcloth_gloves", 1), ("scroll_weapon_60", 1)]),
    dict(id="kesh_canyon", title="Spines in the Canyon", giver="Kesh", kind=SLAY, target="cactling", count=20, level=46,
         requires="kesh_scarabs",
         offer="The canyon is the short way to the ruins, but the Cactlings have taken it. Twenty of them and the"
               " caravans can cut a day off the trip.",
         progress="Twenty Cactlings, in the Red Canyon and the Buried Temple.",
         done="A day saved on every trip! The merchants made a collection. It's a bracer full of spines, sorry.",
         xp=3000, embers=1800, items=[("spineguard_bracers", 1)]),
    dict(id="pip_snowbuns", title="Bunny Trouble", giver="Pip", kind=SLAY, target="snowbun", count=15, level=50,
         offer="The Snowbuns keep nibbling the post bags! I'm the courier, it's my job, it's my bags. Fifteen, please?",
         progress="Fifteen Snowbuns, on the Powder Slopes east of town.",
         done="The post goes through! Mostly un-nibbled! Here, a hat my gran knitted. She knits a lot of hats.",
         xp=3800, embers=2300, items=[("knit_beanie", 1), ("hot_cocoa", 5)]),
    dict(id="marit_crystals", title="Crystal Ornaments", giver="Marit", kind=COLLECT, target="frost_crystal", count=12,
         level=52,
         offer="Frost Crystals make the prettiest window ornaments, and they never melt. Twelve and I'll decorate the"
               " whole street.",
         progress="Twelve Frost Crystals, from the Frostwisps in Pinewood Hollow.",
         done="Look at them sparkle! The street will be the brightest on the mountain. Cordial's on me.",
         xp=4300, embers=2500, items=[("berry_cordial", 8)]),
    dict(id="marit_fluff", title="Warm Yarn", giver="Marit", kind=COLLECT, target="snow_fluff", count=20, level=54,
         requires="marit_crystals",
         offer="Snowbun fluff spins into the warmest yarn there is. Twenty tufts and I'll knit mittens for the"
               " whole village.",
         progress="Twenty Snow Fluff, from the Snowbuns.",
         done="So soft! Everyone gets mittens. You get the first pair, of course.",
         xp=4800, embers=2800, items=[("woolly_mittens", 1), ("scroll_weapon_60", 1)]),
    dict(id="pip_ridge", title="The Long Way Round", giver="Pip", kind=SLAY, target="icehorn", count=20, level=56,
         requires="pip_snowbuns",
         offer="I have a parcel for someone past Blizzard Ridge, and the Icehorns won't let me through. Twenty of them"
               " and I can deliver it. Probably. If I don't freeze.",
         progress="Twenty Icehorns, at the Frozen Falls and on Blizzard Ridge.",
         done="Delivered! Frozen, but delivered. The town chipped in for these, they're very fancy.",
         xp=5300, embers=3100, items=[("ramhorn_gauntlets", 1)]),
    # ---- the area bosses: one hunt each, from a townsperson near its arena
    dict(id="boss_anchor_warden", title="The Keeper Below", giver="Corran", kind=SLAY, target="anchor_warden", count=1,
         level=7,
         offer="The old keeper machine still walks the Anchor Deck, under the dark lighthouse at Silent Anchor. It"
               " swings that anchor at anyone who comes near. Take the portal by the lighthouse, and keep an eye on"
               " its lamp: it lights up before it strikes.",
         progress="The Anchor Warden waits on the Anchor Deck: take the portal by the Anchor Lighthouse at Silent Anchor.",
         done="Quiet at last. Poor old thing, it was only keeping the light. Here: you've earned these.",
         xp=180, embers=200, items=[("kelp_tonic", 6), ("scroll_hat_60", 1)]),
    dict(id="boss_galebrow", title="The Ram on the Hill", giver="Mira", kind=SLAY, target="galebrow", count=1,
         level=11,
         offer="There's a ram past Breezy Hollow as big as my house, with windmill sails for horns. It blows the kites"
               " out of the sky. When it lowers its head, get out of the way, and jump its gusts along the grass.",
         progress="Galebrow, the Mill Ram, grazes on the Mill Crown, east of Breezy Hollow.",
         done="The kites are flying again! And you even brought back some wool. Well, nearly.",
         xp=300, embers=320, items=[("skyberry_juice", 6), ("scroll_coat_60", 1)]),
    dict(id="boss_hollowhart", title="The Heart of the Wood", giver="Hazel", kind=SLAY, target="hollowhart", count=1,
         level=29,
         offer="The oldest stag in the Deepwood has woken in the Heartwood Hollow, past the Elder Grove, and the roots"
               " are rising with it. Watch the ground: where it glows green, roots will burst up.",
         progress="Hollowhart waits in the Heartwood Hollow, east of the Elder Grove.",
         done="The roots have gone back to sleep, and the bees have come home. Thank you.",
         xp=1500, embers=900, items=[("forest_tonic", 8), ("scroll_weapon_60", 1)]),
    dict(id="boss_coralback", title="The Lantern in the Coral", giver="Nalu", kind=SLAY, target="coralback", count=1,
         level=39,
         offer="A hermit crab the size of a boat has taken the Wreck Lagoon, east of Stormbreak Cape. It wears an old"
               " ship's lantern in its shell. It spits bubbles and spins like a top when it's angry.",
         progress="Coralback, the Tide Hermit, holds the Wreck Lagoon, east of Stormbreak Cape.",
         done="The boats can come home round the cape again. The whole harbour owes you!",
         xp=2800, embers=1400, items=[("coconut_milk", 8), ("scroll_gloves_60", 1), ("scroll_shoes_60", 1)]),
    dict(id="boss_sunscarab", title="The Sun Sovereign", giver="Kesh", kind=SLAY, target="sunscarab", count=1,
         level=49,
         offer="Beyond the Starfall Ruins sits the Sun Throne, and on it a scarab that rolls a sun across the sky."
               " When it raises its legs, the sun throws down spears. And the sand will rise under your feet.",
         progress="Sunscarab, the Dune Sovereign, waits on the Sun Throne, east of the Starfall Ruins.",
         done="The nights are cool again. Dunehaven will sing about you. Off-key, but loudly.",
         xp=4300, embers=2000, items=[("date_cake", 8), ("scroll_weapon_60", 1), ("scroll_coat_60", 1)]),
    dict(id="boss_rimeback", title="The Glacier Bear", giver="Marit", kind=SLAY, target="rimeback", count=1,
         level=58,
         offer="On the Glacier Crown, past the Cold Summit, sleeps a bear so old a glacier grew on its back. Something"
               " has woken it. Icicles fall when it roars, and ice bursts up from the ground. Dress warmly.",
         progress="Rimeback, the Glacier Bear, roams the Glacier Crown, east of the Cold Summit.",
         done="The snow has stopped roaring down the mountain. Sit by the fire, you've more than earned it.",
         xp=6500, embers=3000, items=[("hot_cocoa", 8), ("scroll_weapon_10", 1)]),
]


def esc(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def quest_tres(q: dict) -> str:
    items = q.get("items", [])
    lines = [
        '[gd_resource type="Resource" script_class="QuestData" load_steps=2 format=3]', "",
        '[ext_resource type="Script" path="res://scripts/systems/quest_data.gd" id="1_script"]', "",
        "[resource]", 'script = ExtResource("1_script")', f'id = &"{q["id"]}"', f'title = "{esc(q["title"])}"',
        f'giver = "{q["giver"]}"', f"kind = {q['kind']}", f'target = &"{q.get("target", "")}"', f"count = {q.get('count', 1)}",
        f'parcel = &"{q.get("parcel", "")}"', f'turn_in = "{q.get("turn_in", "")}"', f"min_level = {q['level']}",
        f'requires = &"{q.get("requires", "")}"', f"story = {'true' if q.get('story') else 'false'}",
        *(["needs_class = true"] if q.get("needs_class") else []), f'offer_text = "{esc(q["offer"])}"',
        f'progress_text = "{esc(q["progress"])}"', f'done_text = "{esc(q["done"])}"',
        f"reward_xp = {quest_xp(q)}", f"reward_embers = {q['embers']}",
        "reward_items = Array[StringName]([%s])" % ", ".join(f'&"{i}"' for i, _ in items),
        "reward_counts = Array[int]([%s])" % ", ".join(str(n) for _, n in items),
    ]
    return "\n".join(lines) + "\n"


def parcel_tres(item_id: str, name: str, description: str) -> str:
    return "\n".join([
        '[gd_resource type="Resource" script_class="ItemData" load_steps=3 format=3]', "",
        '[ext_resource type="Script" path="res://scripts/systems/item_data.gd" id="1_script"]',
        f'[ext_resource type="Texture2D" path="res://assets/items/{item_id}.png" id="2_icon"]', "",
        "[resource]", 'script = ExtResource("1_script")', f'id = &"{item_id}"', f'display_name = "{name}"',
        f'description = "{esc(description)} (Quest item.)"', "kind = 2", 'icon = ExtResource("2_icon")',
        "max_stack = 1", "price = 0", ""])


if __name__ == "__main__":
    folder = ROOT / "data" / "quests"
    folder.mkdir(parents=True, exist_ok=True)
    for q in QUESTS:
        (folder / f"{q['id']}.tres").write_text(quest_tres(q))
    for item_id, name, description in PARCELS:
        (ROOT / "data" / "items" / f"{item_id}.tres").write_text(parcel_tres(item_id, name, description))
    print(f"wrote {len(QUESTS)} quests and {len(PARCELS)} parcels")
