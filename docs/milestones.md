# Milestones

Each milestone ends with something playable, passing tests, and a push to `main`.
(The design doc's roadmap diagram didn't survive the Markdown export. This roadmap replaces it
and follows the scope addendum at the end of `docs/design.md`.)

## Milestone 0: project setup ✅ (2026-12-14)
- Godot 4.8 project with the folder layout from `docs/design.md`.
- 480×270 internal resolution, integer scaling, nearest filtering, pixel-snapped 2D.
- Input actions (keyboard and gamepad): move_left, move_right, move_up, move_down, jump,
  attack, dash, interact, pause.
- `CLAUDE.md` with project conventions.
- GUT 9.7.1 installed, with one passing test (`tests/unit/test_player.gd`).
- Test room (`scenes/levels/test_room.tscn`): floor, two one-way platforms, side walls,
  and a placeholder player that runs and jumps, with a following camera.

## Extra: browser build ✅ (2026-12-14)
- Web export preset and a GitHub Actions workflow that tests, builds and publishes to
  GitHub Pages on every push to `main` (publishing waits on Lior turning Pages on).

## Milestone 1: vertical slice, Rope Shoals ✅ (2026-12-14)
- [x] Movement feel: variable jump height, faster fall, coyote time, jump buffer
- [x] Combat: forward, up and down strikes, hitbox and hurtbox, knockback, invincibility, pogo, damage numbers
- [x] One enemy, the Hush crawler: turns at edges, hurts on touch, dies after 3 hits, drops embers
- [x] HP and a death screen, small lighthouse to save and respawn, embers that drop and are recovered once
- [x] Rope Shoals: 7 connected rooms, with one passage that only opens after the glide
      (later, 2026-12-15: glide became the Wind class's Kite Glide skill, so the Severed Span got
      floating planks and every room is crossable on foot)
- [x] Glide ability: found in the Kite Shrine, needed to cross the Severed Span to the last room
      (now a relic with a hint; see "Base movement" below)
- [x] GUT tests for damage, health, embers, saving, abilities and room links (30 tests)

Map: Landing Isle ↔ Frayed Bridge ↔ Rope Ladder ↔ Wind Hollow ↔ Kite Shrine (glide).
Rope Ladder (bottom right) ↔ Severed Span (planks across) ↔ Silent Anchor (goal).

Known limits: enemies respawn whenever you re-enter a room; no title menu yet
(the game continues from your last lighthouse; see README to start fresh).

## Extra: original soundtrack and art pass ✅ (2026-12-14)
- [x] A theme for each area (Windlight, Rope Shoals, Glass Wood, Under the Clouds, Silent Tower,
      Anchor Warden), plus 12 sound effects, all made with our own synthesizer (`tools/audio/`)
- [x] Music crossfades between areas and keeps playing between rooms of one area
- [x] Art direction changed to smooth, hand-drawn-style 2D at full screen resolution (Lior's
      feedback: "more serious, less pixelated, closer to MapleStory"); gameplay unchanged
- [x] Animated chibi Pell (20 frames: idle, run, jump, fall, glide, 3 attacks, hurt), the Hush,
      the slash and embers (`tools/art/`)
- [x] Rope Shoals ground: grass-topped stone with rounded edges and depth shading, picked
      automatically per cell; rope-lashed planks; cloud-sea surface and spikes
- [x] Painted six-layer parallax backdrop for Rope Shoals (dusk sky, islands, cloud sea, fog)
- [x] Props: wind lighthouse (unlit/lit with a breathing glow), kite shrine and relic, Anchor Lighthouse
- [x] RPG-style HUD: status bar with level, name and class, HP/MP/EXP gauges with numbers, embers,
      quick slots, location panel; bold combat text; name tag under Pell
- [x] Denser scenery: bushes, flowers, ferns, rocks, kite posts and vines scattered along
      platforms; a foliage layer of trees and bushes in the backdrop
- [ ] Still plain: menus (pause, death screen); no particles yet (wind streaks, dust on landing).
      These come with Milestone 6's polish.

## Milestone 2: RPG core (fields, stats, inventory, keys) ✅ (2026-12-14)
Re-planned 2026-12-14 after Lior asked for gameplay close to a classic side-scrolling MMO
(see design.md, Addendum 2). Started early: levels, EXP and mana in `GameState`, the HUD gauges.
- [x] Natural ground art (earth, rock, grassy tops)
- [x] Enemies respawn in fields; drops (embers and items) fall to the ground and are picked up (Z)
- [x] Items as data (`data/items/*.tres`), an inventory (I) with Equip / Use / Etc tabs and item details
- [x] Potions (HP and MP) on quick slots 1-4 (drag from the inventory)
- [x] Ability points on level-up and a Character window (C): Might, Finesse, Focus, Vitality
- [x] Key bindings window (O): rebind actions, windows and hotkeys; saved to user://keys.json

## Milestone 3: classes and skills ✅ (2026-12-15)
- [x] Classes as data (`Jobs`): Wanderer, then Blade (Might), Ink (Focus) or Wind (Finesse) at level 10
- [x] 3 skills per class (`data/skills/*.tres`): strikes, projectiles, a rush, buffs, a passive;
      3 skill points per level once you have a class
- [x] Skills cost MP and have cooldowns; six quick slots (1-6) hold potions and skills
- [x] Skills window (K) with "+" and drag-to-slot; class choice window (opens at level 10)
- [x] Pell's outfit and weapon change with his class (sword, broadsword, brush, bow)
- [x] HP and MP refill slowly; buffs raise defense, speed, damage and critical chance
- [x] Progress saves itself (after changes, every 20 s, when the tab loses focus), including location
- [ ] Later: a 4th skill per class and a trainer NPC in town (Milestone 4)

## Milestone 4: world map, towns and continents
Windlight town (NPCs, shop, trainer, quest board), portals between maps, the world map window with
continents, the second continent (the Glass Reach) with its own town and fields.
- [x] Windlight town: townspeople you talk to (E or click), Mira's shop, Corran the class trainer,
      a portal back to the Rope Shoals
- [x] World map window (M): three continents, a pin per map with its level range, paths read from
      the rooms' doorways, "?" on maps you haven't visited yet, "you are here"
- [x] Ropes to climb (Up to grab, Up/Down to climb, Jump + direction to let go)
- [x] Windlight Meadows, five field maps east of town (levels 5-12), built by a generator
      (`tools/levels/roomgen.py`, `build_meadows.py`) with their own music and sunny backdrop
- [x] The Gustling: a flying enemy that drifts back and forth, with its own drops
- [x] The sky ferry: Captain Bram's boat at Ferry Landing sails to the Glass Reach for 30 embers
- [x] Prism Hollow, the Glass Reach town: its own crystal ground tiles, glass scenery, an evening
      backdrop with aurora, a town waltz, and three new townspeople (Bram, Oren, Vessa's shop)
- [x] The Glass Wood: six field maps east of Prism Hollow (levels 10-20): Glimmer Path, Shard Hollow,
      Lantern Grove, Crystal Stair, Moth Glade, Aurora Deep
- [x] Two new creatures: the Shardling (crystal beetle, crawls) and the Prism Moth (flies), tougher
      and worth more than the Windward Isles' creatures
- [x] Glass Reach loot: Glass Shard and Prism Dust (Etc), Glow Tonic and Crystal Dew (sold by Vessa
      too), and 9 pieces of level 12-18 gear from Uncommon up to the Legendary Halo Circlet
- [x] Quests from townspeople instead of a quest board (see Milestone 5)

## Milestone 5: gear, loot and quests
- [x] Gear: five slots (weapon, hat, coat, gloves, shoes), an Equipment window (G), double-click or
      drag to wear; level and class requirements; attack, defense, stat, HP/MP and speed bonuses
- [x] Rarity (Common, Uncommon, Rare, Epic, Legendary): coloured names and frames, glowing drops,
      a pillar of light and a chime for rare finds; rarer gear drops far less often
- [x] Gear data from one table (`tools/data/build_gear.py`): 35 pieces in all, plus 4 boss pieces
- [x] Random bonus rolls on gear: every piece you find, buy or earn rolls its bonuses a little up or
      down, and may gain an extra stat line (likelier on rarer gear). Its name says how good the roll
      is: Chipped, Fine, Superb or (rarely) Flawless. Rolls are saved, shown in tooltips, and each
      piece sells on its own. Tuning in `data/gear_rolls.tres`.
- [x] Upgrade scrolls: 15 scrolls (weapon, hat, coat, gloves, shoes; 100%, 60% and 10%). Read one
      onto the gear you're wearing (double-click, or drag it onto the Gear window). It adds its bonus
      if it works, and uses one of the piece's upgrade slots (5-9) either way; the name shows "(+3)".
      100% scrolls sold in Windlight, 60% in Prism Hollow, all of them dropped by creatures (10% only
      dropped). Upgrades stay with the piece and are saved. Tables: `tools/data/build_scrolls.py`.
- [x] More gear per region: 20 pieces for the Windward Isles, 15 for the Glass Reach plus 4 from the
      Prism Warden. Every area drops something for every slot (weapon, hat, coat, gloves, shoes), and
      each class has a rare weapon at level 10. Windlight and Prism Hollow shops now sell basic gear
      (common and uncommon), rolled like found gear.
- [x] Quests from townspeople: hunt (slay N creatures), collect (bring N items) and deliver (carry a
      parcel to someone). A gold "!" over a townsperson means a quest for you, "?" means you can hand
      one in. Quest log window (Q). Rewards: EXP, embers and items. Saved with the game.
- [x] 10 quests (`tools/data/build_quests.py`): Tali, Mira, Corran in Windlight; Oren, Vessa, Bram in
      Prism Hollow; some unlock at a level or after an earlier quest
- [x] Main story, "The Fading Lights" (6 quests, blue "!" marks, listed first): the sky's lighthouses
      are dimming. Starts with Tali at level 1, goes from Corran over the Cloud Sea to Oren, and ends
      by defeating the Prism Warden and bringing its core home to Corran (level 18-20).
- [x] 21 quests in all: 5 more side quests (Tali, Mira, Corran, Bram, Vessa) with gear and scroll rewards
- [ ] Quests in the field (talking to creatures, finding things)

## Milestone 6: bosses, the wider world and polish
The Anchor Warden and later bosses, Cloudfloor, menus and settings, particles, audio and art pass.
- [x] First boss: the Prism Warden, a crystal giant in Aurora Heart (east end of Aurora Deep, level 20).
      Three attacks with clear warnings: a leaping slam with shockwaves, a rain of falling shards
      (each glints first) and a charge. It attacks faster below half health. Boss health bar at the
      top, its own music, a lighthouse checkpoint before the fight. Always drops the Warden Core, and
      may drop the Wardenglass Crown or a class weapon (Warden Edge, Aurora Quill, Heartglass Bow).
      Its first defeat is saved; it fights again each time you re-enter the arena.
- [x] A distinct look for every map: its own sky and hour, a landmark, weather particles and light
  - [x] Rope Shoals: dawn and a lighthouse (feathers), noon and rope bridges (leaves), golden hour and
        hanging ladders (seed fluff), a grey gale, twilight full of kites (petals), a thunderstorm
        (rain, lightning) and moonlit night with a giant anchor chain (fireflies)
  - [x] Windlight Meadows: morning with birds, kite-filled noon, golden-hour windmills, sunset with sky
        ferries, moonlit evening with fireflies
  - [x] Glass Reach: a rainbow-lit day, a crystal cave (Shard Hollow), icy spires with glass snow, a
        lantern-strung night grove, a pink-moon moth glade, the aurora, and the Aurora Heart's giant crystal
  - [x] Towns: Windlight at dusk under paper lanterns and petals; Prism Hollow at golden hour with rainbows
  - [x] Music per part of each region: 6 new tracks (a storm, a kite-day romp, a dusk lullaby, a glass
        stair, a lantern-night music box, the aurora) plus the cave and silent themes now in use;
        15 tracks across 23 maps
- [x] Character 2.0: Pell redrawn taller and more human (smaller head, longer body and legs, smaller
      eyes), in three layers so it can be customised: 4 hairstyles (windswept, side-swept, ponytail,
      long), 9 hair colours, 6 skin tones, 7 eye colours. Chosen in a "Your look" window when a new
      game starts, changed later at the mirror in Windlight or Prism Hollow; saved (old saves keep the
      first Pell's copper hair and teal eyes)
- [ ] Biomes: Deepwood forest, tropical coast, desert, snowy peaks
  - [x] Big trees on every field map (round, tall, and glass-leaved in the Glass Reach), planted behind
        the ground and spaced apart; towns stay clear
  - [x] The Deepwood (levels 20-30), a forest continent reached by Bram's ferry from Prism Hollow:
        Mossbell, a lantern-lit town among giant trunks (mushroom house, moss cottages, shop, mirror),
        and five field maps (Mossy Trail, Fallen Giant, Glowcap Hollow, Rootbound Ruins, Elder Grove),
        each with its own sky, weather and light. Forest tiles, trees and undergrowth, three creatures
        (Mossling, Thornback, Sporepuff), 15 pieces of gear, 2 tonics, 3 music tracks, the world map,
        5 new story quests (story 7-11) and 4 side quests
  - [x] The Sunfall Isles (levels 30-40), a tropical continent reached by ferry from Mossbell:
        Coralcove, a beach town (coral cottages, a hut on stilts, tiki torches, shop, mirror), and five
        field maps (Palm Shore, Lagoon Falls, Sunken Reef, Jungle Steps, Stormbreak Cape) with a volcano,
        a shipwreck, a waterfall, carved stone faces, coral arches and a storm. Palm trees and beach
        plants, three creatures (Nutling, Snapclaw, Jellybloom), 15 pieces of gear, 2 drinks, 3 music
        tracks (steel pan and marimba), story quests 12-16 and 4 side quests
  - [x] The Sandsea (levels 40-50), a desert continent reached by a second ferry from Coralcove:
        Dunehaven, a market town (domed houses, windcatcher towers, a striped market tent, brass
        lanterns, shop, mirror), and five field maps (Shimmer Dunes, Palm Oasis, Buried Temple, Red
        Canyon, Starfall Ruins) with wrecked sand-ships, an oasis, a sunken temple, a sandstorm and a
        night of falling stars. Date palms and cacti, three creatures (Scarabite, Cactling, Duneray),
        15 pieces of gear, 2 drinks, 3 music tracks (oud and frame drum, two new synth voices), story
        quests 17-21 and 4 side quests
  - [x] Frostpeak (levels 50-60), a snowy continent reached by a second ferry from Dunehaven:
        Hollowfrost, a mountain village (log chalets, a fire pit, snowy cottages, lamp posts, shop,
        mirror), and six field maps (Powder Slopes, Pinewood Hollow under the aurora, Frozen Falls,
        Ice Caves, Blizzard Ridge, Cold Summit) with cabins, a frozen waterfall, ice arches, a
        blizzard and the thief's tower. Snowy pines, three creatures (Snowbun, Icehorn, Frostwisp),
        15 pieces of gear, 2 drinks, 3 music tracks (sleigh bells, a fireside waltz, a cold summit
        theme), story quests 22-26 and 4 side quests
  - [ ] Next for the story: the way up from the Cold Summit to the thief above the clouds (Cloudfloor,
        60+) and a boss at the tower
  - [x] Base movement (2026-12-15, Lior's request): a plain run speed (100) and jump (about 2.75
        tiles) for everyone. Speed only rises with Tailwind (for a while) or speed gear. Glide is now
        Kite Glide, a Wind-class passive skill: rank 1 falls at 103 px/s, rank 10 at 40 px/s and
        drifts 25% faster. Ledges too high to jump get ropes automatically (`roomgen.JUMP_ROWS`),
        the hand-made Rope Shoals rooms got plank steps and ropes, and a test walks every map to
        check each doorway can be reached on foot
  - [x] Movement stats, in the spirit of classic 2D MMOs (2026-12-15, Lior: "take a lot of inspiration"):
        a Jump stat beside Speed, both shown in the Character window (100% = base) and capped at
        140% speed and 123% jump. Shoes carry both (jump about half their speed), the shoe scrolls
        are now "Stride" scrolls (speed and jump), and Tailwind lifts speed, jump and critical hits
        for 120 s. Each class has a way to move: Blade's Rushing Edge, Ink's new Ink Step (an
        instant step forward through enemies, stopping at walls, even in mid-air) and Wind's Kite
        Glide. The HUD's glide slot only shows once Kite Glide is learned
  - [x] Varied creatures (2026-12-15, Lior: each region's monsters should feel its own): every region
        has three creatures that each move differently, with squash, stretch, leaning and spinning
        on top of their frames. Windward: Hush crawls, Gustling drifts, new Tufthop (a dandelion
        puff) hops. Glass Reach: Shardling scuttles, Prism Moth flutters, new Geodite hides in the
        ground as a rock and bursts out. Deepwood: Mossling waddles, Thornback paws and charges,
        Sporepuff floats like a balloon. Sunfall: Nutling rolls, Snapclaw scuttles sideways,
        Jellybloom swims in pulses. Sandsea: Scarabite lies buried in the sand, Cactling waddles,
        Duneray dives at you. Frostpeak: Snowbun hops, Icehorn charges, Frostwisp circles and spins
  - [x] Livelier creatures (2026-12-15, Lior compared them with classic 2D MMO monsters: "why do ours
        look cheap and simple?"), in four steps: (1) a defeat animation for every creature (white
        flash, pop up, tilt, fall, fade, with a puff of smoke) and damage numbers; (2) a hurt face, a
        squash on each hit; (3) life: blinking, breathing while standing, walkers that stop to look
        about, an angry face and tremble before a lunge or charge, fliers that puff up and dart at
        you; (4) richer shading on all 18 creatures (four tones, gloss, rim light, coloured lines)
  - [x] Art pass for Lior's "top tier" ask (2026-12-15): a near foreground layer per region, a closer
        camera (1.3x), four-tone shading on icons, Pell and townspeople, attack and defeat poses for
        every creature, and Pell redrawn chibi with big expressive eyes and more outfit detail
  - [x] The Thief's daggers (2026-12-16, Lior's request): 14 paired daggers from level 1 to 56, one to match
        each bow, dropped and sold where it is, with their own icons; a dagger stab attack (wind-up at the hip,
        lunge) with a two-streak thrust effect; swords are now Warrior gear (old Thief saves get theirs back in the bag)
  - [x] Character select and creation (2026-12-16, Lior's request): the game opens on a start screen with
        4 character slots (Play, Delete, Create). A new character gets a name, a class (Warrior, Archer,
        Thief, Mage; skill points from level 10) and a look: 4 head shapes (hood and mask), 4 windsocks,
        10 clothing colours (the class's own first), windsock, mask and eye colours. The mirror uses the
        same editor; the pause menu has a "Characters" button; the old save becomes slot 1
  - [x] The hero as four vector classes (2026-12-16, Lior picked the cloaked, masked hero with a kite of
        light from the art samples): Pell is now drawn as vector art (SVG bezier paths, cel shading,
        rigged and rendered at 4x) in a look per class: Warrior (plate and broad sword), Archer (leaf
        capelet and recurve bow), Thief (new class: scarf, face wrap and two daggers), Mage (robe and
        crystal staff), plus a plain Wanderer. Each has idle, run, jump, fall, glide, attack, climb and
        hurt frames. Blade/Wind/Ink are shown as Warrior/Archer/Mage (same ids, saves still load). The
        Thief learns Twin Fang, Dagger Fan, Quickstep (speed buff) and Air Step (double jump) and can
        use Warrior swords. Warrior Rush and Mage Ink Step are also on the Dash key. The look window
        now chooses the hood's windsock tail and its colour, the mask and the eyes
  - [x] Thief daggers as their own weapon line (done 2026-12-16, see above)
  - [x] Throwing stars for Thieves (2026-12-16, Lior's request): 9 kinds from level 10 to 55, three plain tiers
        and two each of Fire (burns), Frost (freezes) and Storm (flies through two more enemies). The Throw key (H,
        and a touch button) throws one; double-click a stack to choose it. Sold in towns, dropped by creatures
  - [x] New character and skills windows (2026-12-16, Lior's request): a character sheet with a header, stat
        tiles, big + / +5 buttons, the class's main stat marked, what the next point gives, and Auto; skills as
        cards in a tab per advancement, a detail panel (now / next rank, cooldown), tooltips, and 1-6 buttons to
        put a skill on a key without dragging
  - [x] Phones (2026-12-16, Lior's bug report: the world map wouldn't open on a phone): on-screen touch
        buttons (direction pad, Strike, Jump, Dash, Talk, Pick up) and a Menu button that opens a grid of
        big buttons for every window; map pins can be tapped
  - [ ] Next for art: redraw a few favourite creatures one by one with separately drawn poses

## Milestone 7: job advancements (2nd job built 2026-12-16 at Lior's request)
Each class branches twice, in our own words and designs (see the table in `docs/design.md`, Addendum 3).
- [x] 2nd advancement at level 30: choose one of two paths per class (Warrior: Bulwark or Stormcleaver;
      Archer: Kiteweaver or Farsight; Thief: Dusk Runner or Fanblade; Mage: Inkwright or Glyphcaster).
      Corran's trial quest "The Second Path" (30 Snapclaws on the Sunfall Isles), then a path window with
      two cards and a confirm step; 3 new skills per path (24 skills, each with its own icon)
- [x] Save: `path` beside `job` (old saves have none; a path that doesn't fit the class is dropped); the
      skills window has a 2nd-job tab (locked until the path is chosen); the HUD, character sheet and
      character slots show the path's name
- [ ] 2nd job, still to do: a trial map of its own (the trial is a hunt for now), a new arm/weapon art layer
      per path, kites that fly beside a Kiteweaver, blades that come back like boomerangs for a Fanblade,
      drawn creatures that stay and fight for an Inkwright, glyphs that wait on the ground for a Glyphcaster
      (for now these are shots and strikes that hit at once), and bleeding cuts for a Dusk Runner
- [ ] 3rd advancement at level 60: Beacon Guard, Tempest Edge, Kite Sovereign, Horizon Eye, Galeshade,
      Thousand Edges, Living Script, Sigil Sage; a stronger movement skill for each

## Milestone 8: reasons to keep playing (2026-12-16, Lior: "a game you can sit with for hours")
- [x] Achievements: 43 milestones (levels, class and path, creatures, kinds, elites, the boss, quests,
      places, items, embers, skills, scroll upgrades, daily challenges, streaks), each paying embers and
      an item at once; every 3 unlocked is a Renown rank (+1% damage for good)
- [x] Daily challenges: three a day (picked by date, fitted to the class), embers and EXP each; all three
      give a bonus chest (an upgrade scroll and 5 tonics) and grow a streak
- [x] Elite creatures: about 3 in 100 on any map; golden, 30% bigger, 4x hit points, 5x EXP and embers,
      three loot rolls and a chance of an upgrade scroll (sometimes a rare 10% one)
- [x] Collection log: every creature (silhouettes until met) and item you've found, with counts
- [x] The Journal window (L, menu bar, phone Menu) for all of the above; a goal panel on screen (next big
      step, story quest, nearest achievement, next daily challenge) and a banner for each unlock
- [x] A quest road to the 2nd job: Corran (Lv 25) -> Rowan in the Deepwood (Lv 27) -> Corran's trial (Lv 30)
- [ ] Next ideas: weekly challenges, titles to show under the name, an elite "champion" per region with
      a guaranteed rare drop, a bestiary page per creature (where it lives, what it drops)
- [x] No bottomless pits (Lior, 2026-12-16): every map has ground along its bottom, the two cloud-sea pits got a
      floor, and long falls deal damage instead (a test checks every room)
- [x] A boss for every area (Lior, 2026-12-16): Anchor Warden (Rope Shoals, Lv 8), Galebrow (Windlight Meadows,
      Lv 12), the Prism Warden (Glass Reach, Lv 20), Hollowhart (Deepwood, Lv 30), Coralback (Sunfall, Lv 40),
      Sunscarab (Sandsea, Lv 50), Rimeback (Frostpeak, Lv 60). Each has its own attacks, a boss room with a
      lighthouse and solid ground, a trophy and a rare signature item, a quest and an achievement
      (plus "Warden of the Isles" for all seven). Pictures: `docs/bosses/`.
- [x] Every piece of equipment redrawn as its own object (Lior, 2026-12-16): 119 vector icons (`tools/art/draw_gear.py`)
      where no two share a shape, many of them everyday things put to use (Fishing-Rod Bow, Barrel Plate, Flowerpot
      Boots, Pincer Oven Mitts); 77 pieces renamed to match. Contact sheets per type: `docs/equips/`.
- [x] All equipment shows on the hero (Lior, 2026-12-16): weapon, hat, coat, gloves and shoes are drawn on the
      character from the same drawing as their icon, in every animation, for every class (2nd-job paths use their
      class's body) and on the character-slot, creation, mirror and equipment portraits. Pictures: `docs/worn_gear/`.
- [x] Top gear looks pro (Lior, 2026-12-16): the higher a piece's level and rarity, the grander it is drawn - brass,
      then silver, then gold piping on its shapes, set jewels and studs, an aura in its rarity colour, light rays on the
      very top pieces, and sparkles in the icon and on the hero. Starter gear stays plain. Pictures: `docs/pro_gear/`.
- [x] QA pass (Lior, 2026-12-16): a play-bot walked every doorway and portal of every room, cast every class's and
      path's skills (dash and blink into walls, glide, air step), fought all seven bosses, opened and closed every
      window and the phone menu, and loaded old and round-tripped saves. Fixed: creatures waiting by doorways
      (and knock-backs) could push you straight back out; loading a save paid achievement rewards a second time.
      New tests: every quest can be finished in order, no reachable spot in any room is a trap, arrivals are clear.
- [x] Big maps to explore (Lior, 2026-12-16): Gullwing Heights (meadows, Lv 8-12, wide hills and a sky path),
      Rootdeep Tangle (Deepwood, Lv 24-30, a 100-row climb up a hollow tree) and the Sunken Caravan (Sandsea,
      Lv 44-50, dunes over a buried road). Each has side paths, hidden passages through fake rock (`secret()`)
      and treasure chests that open once per character (`chest()`).
- [x] Waystone Crossroads (Lior, 2026-12-16): a hub with a waystone to every town and big map. Each town has a
      waystone there; the hub's stones stay dark until you've reached the place on foot. The big maps have 3
      portals each (two neighbouring maps and the Crossroads), so there's more than one way between areas.
      Pictures: `docs/maps/`.
- [x] UI polish (Lior, 2026-12-16): one look across the whole UI. Slim dark menu buttons with an icon and a key
      badge (the bar now fits the screen), windows that pop open and fade away with a soft shadow, gold-rimmed
      scroll bars, text boxes and tooltips from the shared theme, a framed pause menu (Resume, Key bindings,
      Characters, and the controls as key badges for your own class and bindings), a phone Menu of big icon tiles,
      a starry stage behind the hero on the character cards and the creation screen, and an HP bar that shows how
      much a hit took and pulses when HP is low. Before and after pictures: `docs/ui/`.
- [x] A theme for every boss (Lior, 2026-12-17): Galebrow (a fast barn dance), Hollowhart (a dark 6/8 forest drum
      piece), Coralback (steel pans in a minor key), Sunscarab (oud and frame drums) and Rimeback (bells in a cold
      waltz) join the two older boss tracks, so all seven fights sound different.
- [x] Movement skills are a level 30 milestone (Lior, 2026-12-17): Ink Step, Rushing Edge, Kite Glide, Air Step,
      Quickstep, Tailwind and Dusk Step open at level 30 with a banner and a burst of light, then grow every 5
      levels (8 stages: farther blinks, longer rushes, shorter cooldowns, stronger glide and air jumps, bigger and
      longer speed buffs; Air Step gets a second air jump at 50). The Skills window shows the lock and the next
      upgrade. Old characters below 30 got those skill points back. Two big-map spots that needed a movement skill
      (Gullwing's sod hollow, the Sunken Caravan's middle dunes and lookout) got a rope and a well shaft.
- [x] Quest prizes for your class (Lior, 2026-12-17): every quest now also gives a random prize the hero's class can
      use: a class weapon, a piece of armour or upgrade scrolls, near the quest's level (rarer pieces by luck). Gear
      for other classes is never given, since there's no trading.
- [x] Thousands separators (Lior, 2026-12-17): EXP, embers, HP/MP, damage numbers, stats, prices and counts show
      commas (12,500).
- [x] Windows download (Lior, 2026-12-17): every push to main builds Driftlight-Windows.zip and publishes it as the
      "latest" GitHub Release. Fullscreen with F11, Alt+Enter or the pause menu (remembered).
- [x] Every resolution (Lior, 2026-12-17): 1080p, 1440p and 4K render at full resolution; ultrawide (21:9, 32:9) and
      16:10 show more of the world instead of black bars, with the HUD pinned to the screen edges and the sky stretched
      to cover. A Display window in the pause menu sets the screen mode (window, borderless or exclusive fullscreen),
      window size and UI scale (70-100%). Pictures: `docs/resolutions/`.
- [x] Natural movement, a back-view climb and a real level-up (Lior, 2026-12-17): the hero walks at low speed and
      runs with an 8-frame stride (knees lift, the body dips and rises, arms swing against the legs, cape and
      windsock stream behind; the cycle speeds up with the run). Jumps push off, tuck, float at the top, reach down
      while falling and land with a knee bend, with squash and stretch on take-off and landing. On ropes and ladders
      the hero is seen from behind, climbing hand over hand, weapon slung across the back and worn gear still on.
      Levelling up now fires a pillar of light, turning rays, rings and sparks around the hero, a warm flash, a
      "LEVEL UP! Level N" splash, a camera push-in and a new fanfare. Pictures: `docs/motion/` (before/after).
- [x] Fair spikes and a death cost (Lior, 2026-12-17): spikes hurt once and throw the hero up and out of them, with
      1.2 s of safety (they used to send you back to a "safe" spot that could be on the spikes, draining all HP).
      Dying now also costs 10% of the current level's EXP bar (shown on the death screen), never a whole level.
- [x] Bushes stay behind the ground (Lior, 2026-12-17): the dark foreground plants were drawn over cliff faces and
      followed the camera up and down. Now they are a row of bushes just behind the terrain on every map, standing on
      the room's ground line and fixed to the world vertically. Pictures: `docs/foreground/`.
- [x] Item hover cards (Lior, 2026-12-17): resting the mouse on an item in the bag, equipment, quick bar, a shop or
      on the ground shows its name, rarity, type, required level and class (red when you don't meet them), every
      stat with its roll and scroll upgrades, and green/red changes compared with what you wear. Pictures: `docs/ui/tooltips/`.
- [x] Small tooltips on every screen (Lior, 2026-12-17): stat, skill and button tooltips showed as a giant banner on big
      screens. All tooltips now use the same small card as items, near the cursor, wrapped and kept on screen.
      Checked at 1080p, 2K, 4K and ultrawide: `docs/ui/tooltips/tooltips_all_resolutions.jpg`.
- [x] Skills window tabs (Lior, 2026-12-17): the level-30 movement skills moved out of the job tabs into their own
      "Mobility (Lv 30)" tab for every class; below level 10 the counter says "No skill points yet: 1 per level from
      Lv 10". Pictures: `docs/ui/skills/`.
- [x] Minimap (Lior, 2026-12-17): every map shows a minimap in the top-left panel under the area name: ground,
      planks, ropes, portals, NPCs, shops, the hero's live position and a legend; wide maps scroll. Pictures:
      `docs/minimap/minimap_overview.jpg` (1080p, 2K, 4K, ultrawide).
- [x] Livelier animations (Lior, 2026-12-17): hit sparks, hit-pause and camera kick; creatures tip away from blows and
      fidget when idle; the hero leans, kicks up dust, leaves afterimages when dashing; skills flash as they go off;
      damage numbers fan out. Pictures: `docs/motion/after_life.jpg`.
- [x] Quality tiers (Lior, 2026-12-17): gear with a good roll shines a tier higher (Fine +1, Superb +2, Flawless
      always Legendary): coloured glow, pillar and twinkles on the ground, coloured pickup lines with a glow from Rare
      up, tinted and glowing bag and equipment slots, and the tooltip's name, rim and a "Shines Epic: a Superb roll"
      line. Pictures: `docs/ui/quality/quality_overview.jpg`.
- [x] Balance pass (Lior, 2026-12-17): creatures take about 4 normal hits at the start rising to about 7 at level 50,
      a blow takes 15-21% of your HP, bosses take 40-70 hits; one kill, quest or reward gives at most one level (the
      rest stops at 99% of the next bar); boss EXP is at most half a level, quest EXP at most 35% of one.
      Numbers: `tools/balance/balance_probe.gd`.
- [x] Training grounds (Lior, 2026-12-17): six dense one-creature maps (Lv 5-10 Tufthop Warren .. Lv 50-55 Icehorn
      Ridge), tougher than the field, reached from the Waystone Crossroads. Pictures: `docs/training/`.
- [x] Smooth movement (Lior, 2026-12-17): physics interpolation draws the hero, creatures and camera between physics
      steps, so movement is smooth at 60, 120 or 144 Hz; backdrop hills, rocks and bushes move with the ground.
- [x] Bug fixes (Lior, 2026-12-17): bag tabs, dropping through planks (never the floor), knock-backs stop at room
      edges, and rooms remember their creatures, items on the ground and boss timers (a boss returns 10 min later).
- [x] Build stamp (2026-12-17): the start screen shows the commit and date; browsers never keep an old build.
- [x] Combat polish (Lior, 2026-12-17): a real 5-frame swing for every class, the creature's name and health bar over
      its head while you fight it, shop services (bag space, Lantern Wisp pet, skill and stat reset tomes), rare
      throwing-star drops.
- [x] Living backgrounds (Lior, 2026-12-17): drifting clouds and fog, swaying plants, motes of light, slowly
      shifting light.
- [x] Class passives and buffs (Lior, 2026-12-17) for every class's 1st job; a whole-keyboard Key Bindings window (O)
      where skills and items go on any key by drag and drop.
- [x] Clearer quests (Lior, 2026-12-17): an on-screen tracker with counts and where-to-go hints, "!"/"?" on the
      minimap and world map, a "ready to hand in" banner and sound, a card-style quest log.
      Pictures: `docs/ui/quests_before/`, `docs/ui/quests_after/`.
- [x] Item actions (Lior, 2026-12-17): drag an upgrade scroll onto gear in the bag or Equipment window (success/fail
      effect and sound), stat cards with green/red arrows and upgrade pips, drop items by right-click or by dragging
      them out (asks how many; asks again for Rare+). Pictures: `docs/ui/items_before/`, `docs/ui/items_after/`.
- [x] Hero customization (2026-12-18): mask markings in five colours, accessories (horns, feather, scarf, talisman),
      cloak patterns and glowing eyes, at creation, the mirror and Ilse the Maskwright in Windlight; old heroes keep
      the kite marking they always wore. Pictures: `docs/looks/`.
- [x] Kill EXP in the pickup log (2026-12-18): "Hush +12 EXP" beside the items each kill drops.
      Picture: `docs/combat/after_kill_log.png`.
- [x] New sounds (2026-12-18): embers crackle and glow, items swish into the bag, defeated creatures come apart
      into wind and motes of light (an airy version for fliers), and every creature and boss has its own hit
      sound from what it's made of (glass, shell, moss, snow, stone...). Pictures: `docs/sounds/`.
- [x] Creature levels (2026-12-18): the tag over a creature you hit reads "Lv. 12 Mossling"; the level is grey far
      below you, white near you, orange above and red far above. Bosses show theirs on the boss bar.
      Picture: `docs/combat/after_creature_tag.png`.
- [x] The capital (2026-12-18): the Waystone Crossroads became a city at dusk, three screens of street and two of
      terrace: Waystone Plaza with its fountain, Market Street with stalls and a rooftop walk, Crafters' Row (forge,
      leatherworks, alchemy shops), a long stair to the Upper Ward (Guild Hall, the vault's storage keeper, the job
      instructor, the bell tower), the Kite Lookout and the training wing. 20 new townspeople with titles and speech
      bubbles; the inn, guild hall and market hall can be entered; birds, strung lights, a skyline with lit windows.
      A storage vault (48 slots a tab) keeps items for each character. Pictures: `docs/town/before_*`, `after_*`.
- [x] Hero redesign (Lior, 2026-12-17): smaller, leaner and more menacing (smaller head, slanted eyes), same cloak,
      mask and worn gear; feet stand exactly on the ground when standing, walking and running on every map.
      Pictures: `docs/hero/before_*.png`, `docs/hero/after_*.png`.
