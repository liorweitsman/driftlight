# Decisions

Format: date · decision · why.

- **2026-12-14 · Godot 4.8 Standard + GDScript.** Recommended in the design doc: all files are text,
  it's strong at 2D, and it runs headless so tests run in the terminal.
- **2026-12-14 · Compatibility renderer.** A 2D pixel-art game needs none of Forward+'s features;
  Compatibility runs on more (and older) hardware.
- **2026-12-14 · Window 1440×810 (×3), 480×270 internal.** Fits on most laptop screens; full
  screen at 1080p gives an exact ×4.
- **2026-12-14 · Platforms are one-way.** You can jump up through them from below and land on
  top, the usual feel in this genre. Floors and walls stay solid.
- **2026-12-14 · GUT 9.7.1.** Newest GUT release. It's built for Godot 4.7, and its tests
  pass on 4.8. Switch to a 4.8 release of GUT when one comes out.
- **2026-12-14 · Starting movement values** (player.gd): run 120 px/s, jump speed 360 px/s,
  gravity 900 px/s² rising and ×1.6 falling, so a full jump is about 72 px (3.6× Pell's height)
  and a tap is about a third of that. Raised from 64 px during Milestone 1: 3-tile climbs felt too tight.
- **2026-12-14 · Browser build on GitHub Pages.** So progress can be played from any computer
  without installing Godot. GitHub Actions builds it on every push to `main`, after the tests pass.
- **2026-12-14 · Single-threaded web export.** Multi-threaded web builds need special server
  headers that GitHub Pages can't send; single-threaded works everywhere and is plenty for this game.
- **2026-12-14 · Full scope confirmed.** Lior wants a dark, hand-crafted metroidvania feel plus a deep
  MMO-style RPG layer, all original (see the addendum at the end of `docs/design.md`). Lior approved
  building milestone after milestone without stopping between features.
- **2026-12-14 · Components are nodes, not scenes.** Health, Hitbox and Hurtbox are nodes with a
  `class_name` script, added directly inside the scenes that use them. Fewer files, and they're
  still easy to find in the editor's "Add Node" dialog.

- **2026-12-14 · Rooms are TileMapLayer scenes.** Each room is its own scene with a painted tile layer,
  so rooms can be edited by painting in the editor. The first 7 were generated from text sketches
  and are now ordinary scenes. Doorways (`RoomExit`) name the room and doorway they lead to.
- **2026-12-14 · One World scene.** The World keeps the player, HUD and menus, and swaps rooms in and
  out. Saves happen when resting at a lighthouse or finding an ability (`user://save.json`, which
  is browser storage on the web build).
- **2026-12-14 · Hazards return you to safe ground.** Spikes and the cloud sea cost 1 HP and put you
  back on the last solid ground. They do this even while invincible, so you can never fall out of
  the world. A safety net also catches any fall below a room.
- **2026-12-14 · Enemies pass through the player.** Touching an enemy hurts and knocks you back, but
  bodies don't block each other. That keeps movement smooth, as is usual in the genre.
- **2026-12-14 · Plain text on screen for now.** The browser build's default font lacks symbols like
  ◆ and ↑, so on-screen text stays plain ASCII and icons are drawn shapes until a custom pixel
  font is made.

- **2026-12-14 · Art style changed from pixel art to smooth hand-drawn-style 2D.** Lior played the
  first art pass and asked for a look that is "much more serious and less pixelated, closer to
  MapleStory". So: the game now renders at the screen's real resolution instead of an enlarged
  480×270 image (`canvas_items` stretch, linear filtering with mipmaps, no pixel snapping). The view
  still covers 480×270 world units, so movement, jumps, rooms and tests are unchanged. All art was
  redrawn at 4x detail with smooth anti-aliased edges, chibi proportions (big head, small body),
  dark outlines, soft cel shading and painted gradients. It's inspired by the feel of classic 2D
  MMO platformers; no characters, art or assets from MapleStory or any other game are used.
  The earlier pixel-art versions remain in git history.
- **2026-12-14 · RPG-style HUD.** Lior compared the game with classic MapleStory side by side and
  asked for a UI in a similar style. The HUD is now a full-width status bar (level badge, name and
  class, HP/MP/EXP gauges with numbers, embers), four quick slots, a location panel, bold outlined
  combat text and a name tag under Pell. It's an original design: our own layout, art and icons.
  It's laid out at 1920x1080 inside a control scaled to the 480x270 view, so it stays sharp.
- **2026-12-14 · Levels and EXP arrived early.** The EXP gauge needs something behind it, so a
  first slice of Milestone 2 landed now: `GameState` tracks level, EXP (each level needs 40% more,
  starting at 15) and mana; a Hush gives 4 EXP; levelling up heals you. MP isn't spent yet; skills
  will use it.
- **2026-12-14 · Scenery is scattered, not placed by hand.** Each area has a `DecorSet` (bushes,
  grass, ferns, rocks, kite posts, vines). When a room loads, `Room` puts pieces on open ground
  and under ledges, chosen by a hash of the cell, so a room looks the same every visit.
- **2026-12-14 · Ground art is a separate layer.** A TileSet's tile size must match the 16-unit world
  grid, but the smooth tiles are 64 px. Rooms keep their 16-unit `Tiles` layer for collision (hidden
  in game); `Room._decorate` builds a `TilesArt` layer at scale 0.25 with the right edge, corner or
  variant tile per cell.
- **2026-12-14 · Art is drawn in code (tools/art).** Every sprite, tile and backdrop is drawn by a
  Python script (Pillow + numpy, no third-party art), so it can be redrawn, recoloured or resized by editing
  the script and running it again. Sheets come with a JSON file; `make_spriteframes.py` turns them
  into Godot SpriteFrames. Don't hand-edit the generated PNGs: change the script instead.
- **2026-12-14 · Tiles pick their own edges.** Rooms are still painted with four base tiles; when a
  room loads, `Room._decorate` picks the right edge, corner or variant art tile for each cell from
  its neighbours. Quicker than painting 24 tiles by hand, and every room gets the same rules.
- **2026-12-14 · One painted backdrop per area.** Each area has a shared parallax scene
  (`scenes/levels/backdrops/`) instead of per-room background shapes, so the look is consistent and
  improving it improves every room.
- **2026-12-14 · Character design comes first.** Lior asked for more emphasis on character design.
  Pell was redrawn bigger (about 36 world units tall instead of 25; the collision box is unchanged)
  with visible copper hair, a teal coat with gold trim over a cream shirt, an amber scarf whose
  tails stream in the wind, belt, pouch, bracers, cuffed boots and a steel sword with a gold
  guard. Every part has its own line art (`Paint.ink`) and two-tone cel shading, and the outline
  is thicker. The Hush got the same treatment: a layered shroud with a floppy hood tip, a stitched
  patch, a rope collar with a bow, glowing eyes that blink and dust drifting behind it.

- **2026-12-14 · MMO-sized numbers.** With stats in, HP, damage and potions use bigger numbers
  (about 50 HP at level 1, hits of 10-16, a Hush has 40 HP), so stat points make visible
  differences. Damage is rolled per swing from Might (top damage), Finesse (lowest damage and
  critical chance) and the weapon's attack; critical hits deal 1.5x and show as big orange numbers.
- **2026-12-14 · Windows don't pause.** The inventory, character and key bindings windows stay
  open while you play, like a classic side-scrolling MMO; only Esc pauses. Each window is a
  `GameWindow` (shared frame, draggable title bar, close button) laid out in the HUD's 1920x1080 space.
- **2026-12-14 · Keys swap when rebound.** Rebinding replaces an action's first key; if another
  action used the new key, the two swap, so no key ever does two things. Gamepad buttons and
  Esc are fixed. Z moved from Jump to Pick up.

- **2026-12-15 · Progress saves itself.** Lior asked that progression is always kept. The game saves
  a moment after any change (level, item, skill, class...), every 20 seconds, and when the tab or
  window loses focus, including the room, position and HP, so the browser build continues where you
  left off. Tests never touch the real save (`autosave_enabled` is off unless the world turns it on).
- **2026-12-15 · Default keys don't overlap.** C opens the Character window, K the Skills window,
  so dash moved to Shift / L. Quick slots are 1-6.
- **2026-12-15 · Skill hits land once per enemy.** Skill hitboxes and projectiles remember who they
  hit and ignore enemy invincibility, so a cleave hits every enemy in range and multi-hit skills
  land each hit, without one hit counting twice.
- **2026-12-15 · Three skills per class for now.** Three skills (an attack, a group attack or rush,
  and a buff or passive) make each class feel different; a fourth comes with the trainer NPC.

## Sound effects stay soft and unpitched for frequent actions (2026-12-15)
Lior said the jump and portal sounds sounded like a cartoon platformer and should be calmer and
higher quality. Frequent sounds (jump, landing) are now short puffs of filtered air with no rising
pitch, since a pitched "boing" gets tiring fast. Portals and level-ups use warm pad chords in reverb
instead of bright bell arpeggios. New sounds should follow the same calm, airy style.

## Scenes use Array[String], not PackedStringArray (2026-12-15)
Godot's web export (which turns text scenes into binary ones) dropped PackedStringArray values set
on instanced scenes, so townspeople said "..." in the browser while the desktop run was fine.
Scene properties use `Array[String]`; `tests/unit/test_towns.gd` fails if a scene uses
PackedStringArray again.

## The windows have HUD buttons as well as keys (2026-12-15)
Lior couldn't find the inventory or key bindings from the keys alone. A menu bar in the top-right
corner (Items, Stats, Skills, Keys, Menu) opens each window and shows its key. Esc closes open
windows before it pauses. Townspeople can also be clicked to talk.

## Gear has fixed stats per item for now; rarity is per item (2026-12-15)
Lior asked for drops where some are common (Etc items, embers) and some rare (gear and weapons).
Each piece of gear is one data file with fixed bonuses and a rarity; the rarer it is, the stronger
and the less often it drops (Common about 3% per enemy, Legendary well under 0.1%). Gear doesn't
stack, so each piece takes one slot. Random bonus rolls per drop can come later without changing
the save format much (an equipped piece is saved by id). Gear files are generated from one table
in `tools/data/build_gear.py` so balance is easy to compare.

## Field maps are generated from short Python descriptions (2026-12-15)
Lior asked for many maps to explore. Writing each room by hand in the editor is slow and easy to
break (a doorway that leads nowhere), so field maps are described in a few lines each
(`tools/levels/build_meadows.py`: ground steps, planks, ledges, ropes, enemies, doorways) and
`tools/levels/roomgen.py` writes the scenes. The generator closes each map's edges with cliffs so
the player stays in and the room's size (which comes from its tiles) covers the whole map. To
change a map, edit its description and run the script again. `tests/unit/test_rooms.gd` still
checks every doorway, and `tests/unit/test_world_atlas.gd` checks every map is on the world map.

## Ropes put you on the ledge at the top (2026-12-15)
Ropes hang from ledges too high to jump onto. While climbing the player moves straight up and
down and ignores walls, so a rope can pass through the ledge it hangs from; reaching the top
puts you standing on the ledge, and Down at the top of a rope climbs back down. Getting hurt
knocks you off. Values (climb speed, jump-off speed) are exports on the Player.

## Continents are joined by a paid sky ferry (2026-12-15)
The game's world is islands in a sea of clouds, so the way to a new continent is a ferry: stand by
the boat and press Up, like a portal, but the trip costs embers (30 now). That gives embers a use
beyond potions and makes reaching a new continent feel like a journey. The ferry is a `Ferry`
(a `Portal` with a fare), so the doorway tests and the world map treat the route like any other.

## Each area has a theme for its art scripts (2026-12-15)
Tiles, scenery and buildings for a new area are the same drawing code in the area's own colours
(`THEMES` in `draw_tiles.py`, `themed(...)` in `draw_decor.py` and `draw_town.py`), plus a few
pieces of its own (the Glass Reach's crystals). Areas look different with little new code, and
fixes to the shapes improve every area at once.

## Quests come from townspeople, described in one script (2026-12-15)
Quests are `QuestData` resources in `data/quests/`, written by `tools/data/build_quests.py` (like gear),
so adding a quest means adding one row and re-running it. Three kinds cover most of what classic MMO
quests ask: hunt (count kills of one creature, by the enemy's `kind_id`), collect (have N of an item;
they're taken when you hand in) and deliver (you get a parcel item, the receiver takes it). Townspeople
show a gold "!" or "?" instead of a separate quest board, so quests stay part of the town. Rewards are
about one level's worth of EXP at the quest's level, so quests speed up levelling without replacing hunting.

## Gear rolls are stored with each piece, not as new items (2026-12-15)
A rolled piece is the same `ItemData` plus a small "bonus" Dictionary of changes ({attack: +2}) kept
in its inventory slot, in `GameState.equipped_bonus` while worn, and in the save. That keeps one
data file per item, keeps old saves working (pieces without a roll are ordinary), and lets the
tooltip show the change next to each number. Each bonus moves up to 20% either way (at least 1
point), uniformly, so better and worse copies are equally common; a quality word in the name makes
a good roll easy to spot. Rolls happen when gear enters the bag (drops, quests, shops); starting
gear is plain. Tuning lives in `data/gear_rolls.tres` (`GearRolls`).

## Upgrade scrolls work on worn gear and always use a slot (2026-12-15)
Scrolls are ordinary Use items whose own bonus fields say what they add, with `scroll_for` (the gear
slot) and `scroll_chance`. A piece's upgrades ({scroll, used, wins}) live next to its roll, in the
bag slot, in `GameState.equipped_extra` while worn, and in the save. A scroll always uses one
upgrade slot, whether it works or not, so risky scrolls are a real choice: a 10% scroll gives much
more but usually wastes the slot. Scrolls apply to the gear you're wearing (double-click, or drag
onto the Gear window); that keeps it to one simple action. Nothing is ever destroyed by a scroll.
The rules are plain functions in `Upgrades` so they're easy to test and tune.

## Bosses don't respawn in the room; their first defeat is saved (2026-12-15)
A boss is an `Enemy` with a `Boss` script (`scripts/enemies/boss.gd`) that picks attacks on a timer.
Rooms put bosses under a `Boss` node, not `Enemies`, so the room's respawn timer never brings them
back while you are there; leaving and coming back starts a new fight, so its rare drops can be
hunted, as in classic 2D MMOs. `GameState.bosses_defeated` (saved as "bosses") remembers each boss
by `kind_id`, for quests and the story. Every attack has a warning (wind-up pose, glint on the
ground) so the fight is about reading and dodging, as in classic 2D MMO boss fights.
Why: a boss that respawns every 10 seconds would make the fight meaningless; a boss run per visit
keeps the crown and weapons worth hunting without making them easy.

## Story quests are ordinary quests with a flag (2026-12-15)
The main story is a chain of `QuestData` rows with `story=True`, each requiring the one before. Story
quests are offered before side quests, get a blue mark instead of gold, show "[Story]" in their title
and come first in the quest log. Why: no new systems to learn or save; the chain reuses hunts,
collections and deliveries (the last step hunts the Prism Warden), and a player always knows where
the story continues.

## Each map's look is a re-coloured region backdrop plus its own sky and landmark (2026-12-15)
Maps share their region's painted layers (islands, hills, glass trees) but each gets its own sky
painting, an optional landmark layer, a colour for every shared layer (set as `modulate` in a
generated backdrop scene), weather particles and a light tint (`CanvasModulate`). Why: every map feels
like a different place and hour, while the download grows by only a sky and a landmark per map
(about 3 MB for all 23 looks) instead of seven full layers each.

## Pell is drawn in layers and tinted by a shader (2026-12-15)
Lior asked for customisation. Drawing every hairstyle x hair colour x skin x eyes x class as its own
sheet would be thousands of sheets, so Pell is three aligned layers (body per class, head per
hairstyle, front arm with the weapon per class) and hair, skin and eyes are painted in neutral
greys. A mask sheet per layer (made by drawing each region black and then white and comparing)
tells the `pell_tint` shader which pixels to colour. 4 + 4 + 4 sheets cover every combination, and
a new colour is one line in `Looks`. The look is saved in `GameState.look`; saves from before it
existed get the first Pell's colours and don't open the look window.

## Open decision for Lior: art at commercial quality
Rope Shoals now has self-drawn smooth 2D art (animated chibi Pell and the Hush, edge-aware tiles,
a six-layer painted backdrop, props with glowing lamps), and the other areas will get the same. It's original
and consistent, but one generalist drawing in code won't reach the polish of a dedicated pixel
artist.
Realistically, the options are:
1. **Hire a pixel artist** (freelance) once the slice feels good. This gives the best results.
   A full game is roughly 300 to 600+ sprites and animations, tilesets for 5 regions, UI and portraits.
   Expect weeks to months of paid work. Budget is Lior's call.
2. **Buy commercial asset packs** (itch.io, the Unity Asset Store with licenses that allow Godot use).
   This is cheap and fast, but the game looks less unique, and packs rarely match each other.
   Read each license.
3. **Learn pixel art** (Aseprite) and draw it yourself, region by region. This is free but slow,
   and the quality grows over time.
4. **AI-generated art.** Results vary, consistency across animations is hard, and storefront and
   legal rules for AI art keep changing. Steam requires disclosing it.

A common path is (3) or (2) for an early public demo, then (1) for the final look.
Claude won't download or add third-party art without Lior's explicit OK.

## Open decision for Lior: commercial-quality music and art
**What's being done now (free, by Claude):** music composed and rendered in code (a synthesizer
written in Python) with a distinct theme for each area, sound effects made the same way, and
2D art drawn by Claude as code-generated sprites, tiles and backgrounds. This gives the game a
real identity to build on and makes it feel much more finished. It will not, however, match a
top commercial game.

**What a truly commercial soundtrack needs beyond that:**
- A composer, freelance or indie. Typical scope is 8 to 12 area and boss tracks of 2 to 4 minutes,
  plus stingers, a title theme and ambience.
- Recorded or high-end sampled instruments, then mixing and mastering.
- Optionally, adaptive music: layers that fade in during combat, and boss phases.
- Cost varies widely by composer and scope, from a few thousand dollars to much more. Lior needs
  to set the budget and rights terms; a buy-out or license must cover the game and its soundtrack.

**What commercial-quality art needs beyond that:**
- A pixel artist (or a small team) for character animation (many frames per action), region
  tilesets, backgrounds, effects and UI, and an illustrator for key art (title, boss cards, store
  capsule images).
- An art bible: palette, proportions and lighting rules, so everything looks like one game.
- This usually takes months of paid work for a game of this scope.

**Ways to get there:** (1) keep Claude's self-made assets for the demo and replace them gradually,
(2) hire a composer and a pixel artist once the core game is fun, or (3) buy licensed asset packs
for some parts. Claude will only add third-party assets with Lior's OK.

## New biomes are new continents after the Glass Reach (2026-12-15)
Lior asked for forest, tropical, desert and snowy maps. Each one becomes its own continent with
its own level range: the Deepwood is 20-30, and the next ones follow. Every continent gets the
full set: tiles, trees, a town, music, creatures, gear and quests. It is reached by ferry, so the
world grows outward and the early maps stay as they were. Story quests are now sorted by their
`requires` chain rather than by file name, because file names put "story_10" before "story_2".

## The Sandsea sits at the top of the world map (2026-12-15)
The world map's free space is running out. The desert continent sits at the top centre, between
the Windward Isles and the Glass Reach. The top left is kept for the snowy peaks: high up and cold.
Cloudfloor keeps the bottom right for later. Coralcove has two ferries: the one by the pier goes
back to Mossbell, and a new one at the east end crosses to the Sandsea. That way each town links
the continent before it and the one after.
Aligned weather particles (`align=True`) turn their Y axis along the way they move, so the sprite
must be drawn upright, like the raindrop. The first sand streak was drawn lying down and blew
sideways while standing on end.
Frostpeak takes the top left of the world map. The Windward Isles' label moved down into the gap
above its islands to make room. The story now runs Windlight → Prism Hollow → Mossbell →
Coralcove → Dunehaven → Hollowfrost, each elder sending you on with a parcel. It ends at the Cold
Summit's tower, which points up toward Cloudfloor, the next continent.

## Base movement and glide as a class skill (2026-12-15)
Lior: everyone should have a base speed and jump; running this fast and jumping this high, with a
glide for all, didn't make sense. Glide should be one class's skill that improves over time, and
speed should rise only for a while through a skill, or through gear.
- Run speed 120 → 100 px/s, jump 360 → 282 px/s (a rise of about 44 px, 2.75 tiles; it was 4.5).
  Speed bonuses already came only from Tailwind (a timed buff) and the "speed" stat on gear; that stays.
- Glide is Kite Glide, a Wind passive (`data/skills/kite_glide.tres`, bonus stat "glide": 10 per rank,
  100 = full). `Player.glide_strength()` reads it; the fall cap moves from `glide_fall_speed_weak`
  (110) to `glide_fall_speed` (40), and gliding adds up to `glide_air_speed_bonus` (25%) sideways.
  The Kite Shrine's relic is kept as lore with a hint; old saves' "glide" ability does nothing now.
- With the lower jump some ledges could no longer be reached. `roomgen.py` now hangs a rope from any
  plank or ledge more than `JUMP_ROWS` (2) rows above everything under it, and
  `tests/unit/test_reachability.gd` walks each room (run, jump, drop, climb, with the player's real
  numbers and no glide or bonuses) to prove every doorway can be reached from every arrival point.
  It found the Kite Hill portal was already unreachable before this change. The hand-made Rope
  Shoals rooms got plank steps, the Rope Ladder got its ropes, and the Severed Span (glide-only
  before) got floating planks, because a class skill must never be needed to get through the world.

## Speed and jump as capped stats; a movement skill per class (2026-12-15)
Lior asked to take a lot of inspiration from classic 2D MMOs for movement. What we took is the
system, not any names or numbers tables: movement is two percent stats on top of a fixed base.
- `GameState.jump_multiplier()` joins `speed_multiplier()`: 1 + (buffs + gear) / 100, capped at
  `MAX_SPEED` 1.4 and `MAX_JUMP` 1.23, so gear and buffs help but the base movement stays what the
  maps are built for. Jump power multiplies the jump's launch speed.
- Shoes give jump at half their speed (`build_gear.py` adds it), shoe scrolls give both, Tailwind
  gives speed 10% (+2/rank), jump 5% (+1/rank) and crit. Skills can now raise a third stat
  (`bonus_stat_3`).
- Each class gets one way to move: Blade the rush it had, Wind the glide, Ink a new BLINK kind
  (`ink_step`: 64 px +4/rank, cheap and quick). A blink tests only against the world layer, so it
  goes through enemies but never into walls (`SkillCaster.blink_reach`, tested with plain values).
- The reachability test still uses the plain base movement, so none of this is ever needed to get
  through the world.

## Creature movement styles (2026-12-15)
Lior asked for much more varied monsters, each region with its own. The art already had a palette per
region, so the biggest gap was behaviour: everything either crawled or drifted. Rather than a new
script per creature, `Hush` (walkers) got a `gait` (CRAWL, HOP, CHARGE, SCUTTLE, AMBUSH, ROLL) and
`Floater` (fliers) a `flight` (DRIFT, FLUTTER, PULSE, SWOOP, ORBIT), each tuned with exports in the
creature's scene. Squash and stretch, leaning, waddling and spinning are done in code on the Visual
node, so the same drawn frames read very differently. Within a region no two creatures move the
same way (`tests/unit/test_creatures.gd` checks it), and each region mixes ground and air.
Ambushers switch their hurtbox and contact hitbox off while hidden, so you can't hit or be hit by
something under the ground; `Hurtbox` now skips its overlap check while switched off. Two new
creatures fill out the regions that had only two: the Tufthop (Windward) and the Geodite (Glass
Reach), each with its own drop (Tuft Down, Geode Chip). They take over some Hush and Shardling
spots on the maps.

## Livelier creatures (2026-12-15)
Lior felt the monsters looked cheap next to classic 2D MMO monsters. The gap was mostly life, not
shapes: they had no reaction to hits, vanished on death and never changed face. So every creature
sheet now carries three extra one-frame faces (`hurt`, `blink`, `attack`), made from the walk frame by
`hurt_face`/`blink_face`/`angry_face` in `draw_characters.py` using each creature's eye positions
(`HURT_FACES` in `draw_enemies.py`), rather than drawing new poses by hand. `Enemy` plays them
(`_show_hurt_face`, `_tick_life`, `_play_body`), and its defeat is a tween on the Visual node plus a
`defeat_puff` sprite, so new creatures get all of it for free. Attacks are short wind-ups (angry
face, tremble) before a lunge or dart, so players can read them and step away; all timings are
exports. Shading: `part()` has a `RICH` mode (four tones, gloss, rim light, lines in a dark version of
the piece's own colour) turned on for creatures only, so Pell and the townspeople are unchanged.

## Closer camera and a near foreground (2026-12-15)
Lior found the maps flat and alike, and the characters small and cheap-looking. The camera now
zooms in to 1.3 (`Player.camera_zoom`; about 370x208 world units on screen), so Pell and the
creatures appear bigger and sharper, closer to how classic 2D MMOs frame them; all art is drawn at 4x,
so it stays sharp. Every region's backdrop got a `Foreground` layer (`tools/art/draw_foreground.py`):
dark, blurred near silhouettes fixed to the bottom of the screen and sliding past at 1.3x the camera,
scaled back by the zoom in `World._fit_foreground`. Setting `camera_zoom` back to 1 restores the old view.

## Attack and defeat poses (2026-12-15)
Lior asked for real poses rather than face swaps, drawn by us (no artist or asset packs). Every creature
sheet now carries a crouched wind-up (`attack`), a two-frame lunge with speed arcs (`strike`) and a
four-frame defeat (`die`: hurt, then knocked out with X eyes, tipping over with dizzy stars). They are
made in `draw_enemies.write_sheet` from each creature's drawing with `posed()` (stretch, lean, tilt
about the feet) plus `ko_face`, so any new creature gets them by adding its eyes to `HURT_FACES`.
The Hush sheet moved from draw_characters.py to draw_enemies.py for this.

## Pell redrawn chibi (2026-12-15)
Lior chose to redraw Pell next. The "taller, more human" Pell 2.0 had a small head with tiny eyes, which
read as stiff next to classic 2D MMO heroes, and the art style calls for chibi proportions. Pell now has
a head about two fifths of the height (`HEAD_SCALE` 0.86) on a shorter body (shorter legs and arms),
big glossy eyes (iris gradient, two catch-lights, a sweeping lash line), soft blush, a halo of shine
on the hair, and more outfit detail: brass buttons, a gold hem, cloth folds and boot straps. Hair, skin
and eye tinting is unchanged: the new parts use the same palette entries, so the masks still work.

## 2026-12-16: The hero becomes four vector classes
- **What:** Pell is now the cloaked, masked hero with a kite of light, drawn as vector art (SVG bezier paths,
  two line weights, light from the upper left with four shade steps and a cool rim light) by
  `tools/art/draw_hero.py`. Each part sits in a rig group (legs, torso, arms, head, cape, tail, kite) with a
  pivot; a frame's pose turns the groups and the kite's thread is redrawn to the hand. Chromium renders each
  frame at 4x and Pillow scales it down. A fourth class, Thief, joins Warrior (blade), Archer (wind) and Mage
  (ink); the old ids stay so saves keep working.
- **Why:** Lior chose this direction after several samples (the painted-in-code Pell and a pixel version
  read as amateur; the vector Warrior read as clean and precise). Vector paths give precise curves, a
  consistent line weight and smooth edges at any size, and rigging the same drawing keeps every frame on
  model. It still has a ceiling: a 2D illustrator would add lines that vary in weight, painterly light and
  more expressive poses.
- **Movement:** each class keeps one way to move (Warrior Rush, Mage Ink Step, Archer Kite Glide) and the
  Thief gets Air Step (a second jump, 70% of a normal jump at rank 1 up to 97%) and the Quickstep speed buff.
  Rush and Ink Step are also on the Dash key so the move has a key of its own. Maps stay passable with base
  movement alone (`test_reachability.gd`).
- **Customisation:** hair, skin and eyes became the hood's windsock tail (four shapes, drawn behind the
  body) and its colour, the mask colour and the eye colour. The tint shader and the save keys did not change.
- **Thief weapons:** Thieves wore the Warrior's swords at first; they got their own daggers the same day (below).

## 2026-12-16: Character slots and creation
- **What:** a start screen (`scenes/ui/start_screen.tscn`, the new main scene) with 4 slots, each a file
  `user://save_slot_N.json`; `GameState.slot` says which one `save_game`/`load_game` use. Creating a character
  picks a name (plain ASCII, 14 letters), a class and a look, saves it and enters the world. The old
  `user://save.json` moves into slot 1 once. The pause menu's "Characters" saves and goes back.
- **Class at creation:** you start as that class, but class skill points begin at level 10, the same as a
  Wanderer who chooses then, so early balance does not change. Wanderers still exist for old saves.
- **Look:** the hero is now four layers: windsock tail, body (per class), **head** (per head shape: hood and
  mask) and arm (per class, now also the eyes and helm). Clothing colour is a fourth tint channel stored in
  the mask sheet's alpha (cloth = 1 - alpha), so the cloth on every sheet is drawn in neutral grey and coloured
  by `pell_tint.gdshader`. The mask textures import with `fix_alpha_border` off (`enable_mipmaps.py` sets it),
  or Godot would change their colours where the alpha is clear.
- **Why:** Lior asked for creation with clothing, head shape, skin colour and class, and 4 saved characters.
  A shared `LookPicker` keeps the mirror and creation the same.
- **Later:** 2nd and 3rd job advancements are planned in `docs/design.md` (Addendum 3) and Milestone 7.

## 2026-12-16: The Thief's daggers
- **What:** a paired-dagger weapon line for Thieves only (14 pieces, `DAGGERS` in `tools/data/build_gear.py`),
  one to match each bow at the same level, rarity and attack (Finesse, like bows), plus a level 1 and a level 6
  pair to match the early swords and the Prism Warden's Heartshard Fangs. Each drops wherever its bow drops, at
  the same chance, and the town shops that sell a bow sell its daggers (Windlight sells Driftwood Shivs).
  Swords and greatswords are now Warrior (and Wanderer) gear only. A save whose Thief wears a sword gets it put
  back in the bag on load (`GameState._remove_unwearable_gear`).
- **Attack:** the Thief's strike is a crouched wind-up with the dagger at the hip and a lunging stab with the
  off-hand dagger swung back (`ATTACKS["thief"]` in `draw_hero.py`), with a "stab" effect of two quick thrust
  streaks instead of the sword's arc (`Jobs.attack_effect`, `slash_frames.tres`).
- **Rule kept in the art script:** a class may only change arm, leg, cape and kite keys of a pose
  (`CLASS_POSE_KEYS`), because the head and windsock layers are shared by every class.
- **Icons:** `daggers()` in `draw_items.py` draws a crossed pair with the same blade code as `sword()`.


## 2026-12-16: Playing on a phone
- **Bug (Lior):** on a phone the world map (and other windows) could not be opened. The only way in was the
  menu bar's small buttons (about 12 CSS pixels tall on a phone), and there were no touch controls at all.
- **Fix:** `TouchControls` (`scenes/ui/touch_controls.tscn`), shown only on touch screens
  (`DisplayServer.is_touchscreen_available()`). Godot's `TouchScreenButton`s press the normal input actions
  (`move_left`, `jump`, `attack`…), so the player code doesn't know about touch. On touch screens the menu bar is
  replaced by a Menu button that opens a grid of eight big buttons. The grid sits above open windows, and the
  action buttons hide while a window is open so tapping inside a window doesn't also jump or strike.
- **Double taps:** some phone browsers report one tap twice (as a touch and as a click), which could open a
  window and close it again at once. `GameWindow.toggle_guard` (0.3 s) ignores the second toggle.
- **World map:** a tap picks the nearest visited pin (`tap_distance`, bigger than the mouse's `hover_distance`).
- **Button art:** `touch_button()` in `tools/art/draw_ui.py` (round, see-through, gold rim, white icon).

## 2026-12-16: Throwing stars for Thieves
- **Ammo, not a skill:** stars are Use items that stack to 500. The Throw key (H; a touch button on phones) throws
  one and uses it up, so a Thief has a ranged attack from the day they choose the class, with no skill points.
  It works like the basic Strike: a normal hit with the star's `throw_attack` added to the weapon's attack, at
  `Player.throw_damage_percent` (90%).
- **Which stars:** the stack you double-clicked (`GameState.star_id`, saved), or else the first stack in the bag
  you're high enough level for. The HUD shows them beside Strike, in the glide slot Thieves don't use.
- **Elements** live on the hit (`Hitbox.element`), and the creature reacts (`Enemy.apply_element`): fire burns
  for 3 more ticks of 25% of the hit, frost freezes it (a stun) for 0.9 s, storm flies through 2 more enemies.
  The numbers are exports on `Enemy` (Elements group) and `Player` (Throwing stars group).
- **Where:** 9 kinds (`tools/data/build_stars.py`). The cheaper ones are sold in towns ("Buy 10" and "Buy 100");
  every kind drops in bunches from creatures in its level range. Thunderwing Stars only drop on Frostpeak.
- **Art:** `_star()` in `draw_items.py` draws the blades, hub and glow; the icon is a stack of three, and
  `<id>_thrown.png` is one star that spins in flight.

## 2026-12-16: The character and skills windows, redone
- **Honest point previews:** the old sheet said Might "raises the damage of every hit", but damage comes from the
  class's main stat (Might, Finesse or Focus). Each stat row now says what the next point gives for *this*
  character (`GameState.preview_stat_point` adds the point, measures, takes it back), and the main stat is marked.
- **Spending is quick:** +1 and +5 buttons sized for a thumb (72 px in the 1920 layout), and "Auto" puts every
  point into the main stat (`GameState.auto_assign`).
- **Skills:** one tab per advancement (`Jobs.skill_tabs`, ready for the 2nd job), cards with rank pips and a big +,
  and a detail panel with now / next rank. Hovering shows the same as a tooltip. Dragging is awkward on a phone, so
  the panel has 1-6 buttons that put the skill on that quick slot; tapping again takes it off.
- **Phones:** the touch Menu button moved to the top-left corner (the place name moves right to make room),
  because windows keep their close buttons in the top-right corner, where it used to sit.

## 2026-12-16: The 2nd job (two paths per class)
- **Names from the design:** the eight paths in `docs/design.md` (Addendum 3) are `Jobs.PATHS`, two per class.
  Each adds three skills (`tools/data/build_path_skills.py`, icons `tools/art/draw_path_skills.py`); the
  class's own skills and the points in them stay.
- **How you get it:** at level 30 Corran offers "The Second Path" (30 Snapclaws, Sunfall Isles; only for heroes
  with a class: `QuestData.needs_class`). Once it's handed in he shows "Choose your path", which opens the path
  window (two cards, then "are you sure?", because a path is for good). The HUD reminds you at level 30.
- **Save:** `GameState.job_path` is saved as "path" beside "job". Old saves have none, and a path that doesn't
  belong to the class is dropped on load. (The field isn't called `path` because GameState already uses that
  word for file paths.)
- **Skills window:** a "2nd job" tab, locked with a note naming both paths until you choose. Points go only into
  your class's and your path's skills (`Jobs.learnable`).
- **Movement:** Dusk Runner's Dusk Step is a blink that the Dash key uses once it has a rank (`Jobs.dash_skills`).
- **Kept simple for now:** the skills use the kinds the game already has (strike, shot, buff, passive, blink), so
  the kites, boomerang blades, ink creatures and waiting glyphs of the design are, for now, shots and strikes that
  hit at once. Per-path weapon art and a trial map are still to do (see `docs/milestones.md`).

## 2026-12-16: Long-term goals (achievements, dailies, elites, collection)
- **One record:** `Progress` (`scripts/systems/progress.gd`) is saved in the slot as "progress": counters
  (kills, elites, pickups, quests, casts, embers earned, room entries, deaths, scroll wins...), kills per creature
  kind, items found, unlocked achievements and the day's challenges. Old saves have none and start at zero; the
  achievements that depend on what you already are (level, class, places visited) unlock on the next check.
- **Counting:** `GameState.record(counter)` adds and calls `check_progress()`, which unlocks what's reached and pays
  at once (no "claim" step: fewer taps, nothing to forget). Reward embers don't count as "earned", and nor do
  recovered embers, so rewards can't feed the ember achievements.
- **Renown:** every `Achievements.RENOWN_STEP` (3) achievements is a rank, +1% damage each
  (`GameState.renown_damage_percent`), so every unlock also makes you a little stronger.
- **Dailies** are picked from the date with a fixed seed, so they're the same all day and can't be rerolled by
  reloading. Each counts its counter from where it stood when the day began. Targets grow a little with level.
  The streak only grows on consecutive days with all three done.
- **Elites** only roll when a creature is in a `Room` (never in tests, previews or for bosses). They scale the whole
  creature node (30%), tint it gold and add an "Elite" tag; all numbers are exports in the Elite group of `Enemy`.
- **Tests:** `GameState.progress_enabled` turns the checking off in tests of other rules (ember and quest amounts),
  because achievement rewards would change the numbers they check.
- **The 2nd-job road:** the trial now needs two short quests first (Corran, then Rowan), so the goal panel always
  has a next step between level 25 and 30.

## 2026-12-16: No bottomless pits; falls hurt instead (Lior)
- **Rule:** every map has solid ground all along its bottom row, so the player can never fall out of the world.
  `tests/unit/test_no_pits.gd` checks every room in `WorldAtlas` and that no hazard sits at the bottom of a map
  like a kill zone.
- **What changed:** only two hand-made rooms had pits, Frayed Bridge and Severed Span, each with a "cloud sea"
  hazard that sent you back. They now have a floor no more than 2 tiles below the ground beside the pit (the base
  jump clears 2, so you can always climb out), and the cloud sea is a harmless cloud bank you wade through. The
  spikes in Wind Hollow stay: they sit on solid ground and hurt, they aren't a pit.
- **Fall damage:** a fall measures from the highest point since you last stood, climbed or glided. Up to 7 tiles
  is free, then 4% of max HP per tile, at most 50%, and by default a fall can't take your last hit point
  (`fall_can_kill`). Gliding and ropes reset the fall, so the Archer's glide also saves you from it.
- The old "fell below the room" safety net in `World` stays as a last resort; it should never trigger now.

## One boss per area (2026-12-16)
- **Windward Isles has two bosses.** It is the continent that holds Rope Shoals and Windlight Meadows, so each of
  those regions got its own (Anchor Warden, Galebrow) instead of a third boss on the same continent.
- **Bosses share one script.** New attack kinds (VOLLEY bolts, ERUPT ground spikes with a warning, SUMMON with a
  cap) live in `Boss`, and each boss scene picks its calm and angry attack lists. A new boss is data and art,
  not code.
- **Boss rooms are separate arenas** reached by an east doorway from each region's last map (Anchor Deck through a
  portal at the Silent Anchor). That way the hunting maps stay as they were, and every arena is flat ground with
  planks and a lighthouse at the door.
- **Achievements count each boss** through a `boss:<id>` counter read from `bosses_defeated`, so old saves that
  already beat the Prism Warden unlock "Lightbearer" right away and nothing new is saved.

## Equipment as its own objects (2026-12-16)
- **Every icon is its own drawing.** The old icons came from nine shared shapes (sword, daggers, brush, bow, cap, coat,
  gloves, boots, crown) in different colours. Now each item id has its own vector function in `draw_gear.py`, with
  its own outline; a test fails if two gear icons are the same picture.
- **Renamed by display name only.** Saves store item ids, so 77 items got new names and descriptions while every id
  stayed the same: old saves load untouched with no mapping table. `SAVED_GEAR_IDS` in `test_gear.gd` locks the ids.
- **Two greatswords shared the id `tidebreaker`** (Lv 10 and Lv 36), so only the Lv 36 one really existed. The
  Lv 10 one is now `rudder_cleaver` (Rudder Cleaver) in the early drop tables; saves holding `tidebreaker` keep the
  Lv 36 surfboard they already had.
- **Icons are fitted automatically**: drawn on a bigger canvas, cropped to the solid shape and scaled to the same
  size, with the last few pixels faded so glows never end in a square edge.
- **Worn gear wasn't drawn on the hero** then (the hero showed a fixed class weapon); see the next section.

## Gear worn on the hero (2026-12-16)
- **Paper doll, not baked sheets.** Each piece is one picture placed every frame with the transform of the body part it
  sits on (head, torso, arm, leg), exported from the same rig that draws the hero (`draw_worn.py` -> `pieces.json`).
  Baking gear into sprite sheets would need a sheet per item, class and frame (thousands); this needs 119 pictures.
- **Pieces reuse the icon drawings**, so worn gear always matches its icon; weapons are drawn upright and paired
  daggers once (a Thief holds the second one in the back hand).
- **The hero was split into more layers** (back hand, helm, front arm, class weapon, front hand) so a weapon sits in
  the hand with the fingers over the grip, a hat replaces the class helm, and gloves cover the hands.
- **With nothing in a slot the class kit shows** (its own blade, bow, daggers, staff and helm), so new characters and
  the creation screen still look like their class. Gear keeps its own colours; only the hero's cloth is tinted.
- **Old saves need nothing new**: the slot summary reads the saved `equipped` ids (unknown ids are skipped).

## Grander gear for higher levels (2026-12-16)
- **One grandeur score per piece: level + 8 per rarity step**, cut into four tiers (humble, brass, silver, gold). Level
  counts most, so every Lv 50+ piece is at least silver, and an epic or legendary piece still stands out a tier early.
- **Shared effects come from the tier** (piping inside the outline, aura, rays, sparkles), so every piece steps up the
  same way; **the jewels and studs are written into each top piece's own drawing**, so each stays its own object.
- **Worn pieces use the drawing without the backdrop** (no aura square behind a hat); on the hero, epic, legendary
  and Lv 50+ pieces get a small particle sparkle instead, coloured by rarity (`PellLook` Sparkles exports).

## QA, big maps and waystones (2026-12-16)
- **Doorways are safe places**: builders move creatures away from every arrival point (`clear_arrivals`), you get
  `arrival_grace` seconds of invincibility on arrival, and a hit never pushes you through a doorway
  (`Player.doorway_guard_time`): you leave a room only by walking out.
- **Loading a save never pays rewards**: GameState skips achievement checks until the whole save is read.
- **Hidden passages are a separate "Secret" layer of fake rock** with no collision, painted over the hero and faded
  while you're inside, so the hidden spot looks solid from outside. Reachability tests ignore it (it's air).
- **Chests remember themselves through Progress counters** (`chest:<room>:<id>`), so old saves needed no new field.
- **Waystones need a visit** (`Portal.needs_visit`): the hub links every town without letting a new hero skip ahead.
  Town stones to the hub always work, since you're standing in a place you've already reached.
- **Big maps get their own looks** (a new sky each) because every map keeps its own backdrop.

## UI polish (2026-12-16)
- **One set of builders for the UI's look** (`UiStyle`): the menu bar, the phone Menu and the pause menu use the same
  menu button and keycap, so they can't drift apart. Scroll bars, text boxes and tooltips come from
  `assets/ui/hud_theme.tres`; all the pictures from `tools/art/draw_ui.py`.
- **Windows hide at once and a copy fades**: `GameWindow.close()` still sets `visible = false` straight away (the
  game, tests and the phone buttons rely on that), and a frame-only "ghost" plays the closing animation.
- **The controls list is built from the key bindings**, so it is right after rebinding, and only shows the
  movement move of your own class.
- **Pictures by a bot**: `tools/shots/ui_shots.tscn` builds sample characters and photographs every screen, at
  computer and phone size, so before/after comparisons are repeatable. It overwrites save slots 1-3: back them up.

## Boss themes and the level 30 movement milestone (2026-12-17)
- **Every boss its own theme**, written by `compose_music.py` like the area music, in the instruments of its area.
- **Movement skills open at 30, not at the class choice**: they make the first 29 levels about the base run and
  jump, and make level 30 (with the 2nd job) a big moment. Growth is by level, not by rank, so it keeps coming
  without skill points: one stage every 5 levels, capped at stage 8 (level 65).
- **Locked skills are refunded on load** rather than kept dormant: a character below 30 can't use the points, so
  they go back to spend elsewhere, and quick slots holding those skills are cleared.
- **A test checks that everything you need is reachable on foot** (chests, townspeople, lighthouses, shrines),
  because maps were built when movement skills were available from level 10.

## Quest prizes and number format (2026-12-17)
- **Quest prizes are rolled at hand-in, not written into each quest**: the prize follows the class you are when
  you hand it in, so a Wanderer who takes a quest and becomes a Mage gets a Mage prize. The prize level is the
  quest's level, up to 5 more if you're higher, and only gear you can wear now.
- **A full bag turns the prize into embers** (its shop price) rather than losing it or blocking the hand-in.
- **One formatter (`Fmt.num`)** for every on-screen number, so commas are the same everywhere.

## Windows build (2026-12-17)
- **One moving "latest" release** rather than a release per push: the download link never changes.
- **The .exe has the game packed inside** (`embed_pck`), so the zip is one program and a README.
- **Not code-signed**: a certificate costs money, so Windows SmartScreen asks once ("More info" > "Run anyway").
- **Browser and desktop saves are separate**: the browser keeps saves in its own storage, the desktop build in
  %APPDATA%\Godot\app_userdata\Driftlight.

## Every screen shape (2026-12-17)
- **Wider screens see more world, not bars** (`expand` aspect): the height stays 270 units, so a 32:9 player sees
  twice as far sideways. Small rooms zoom in instead of showing past their walls.
- **The HUD is pinned by position, not hand-placed per screen**: each piece stays at the edge it was drawn near,
  so new pieces work without extra code. The HP/MP/EXP gauges are kept together at the left on purpose.
- **Art stays at its 4x drawing size**: it is sharp up to 1440p and a little soft at 4K (text and UI are crisp at any
  size). Redrawing everything at 8x would roughly quadruple the download, so it waits until it's asked for.

## Saves always keep loading (2026-12-17)
Lior's standing rule: every update keeps existing saves and progress, in the browser and the Windows build.
Format changes migrate old data in `GameState.from_dict` (missing keys get defaults, nothing is reset);
`tests/fixtures/saves/` holds frozen real saves (an early Wanderer save from before 2nd job, stars and
the progress log, and a level 45 Thief in the current format) that `test_old_saves.gd` must keep loading.

## Hero motion (2026-12-17)
The hero is drawn facing the viewer, so a side-on run looked like a scissor. The run now keeps the near leg mostly
reaching forward and the far leg mostly pushing back (no X of crossed legs), lifts and shortens the passing leg (the
rig has no knee) and times the dip and rise like a real stride. Squash and stretch live in code (`Player`), not in the
art, so they stay exportable and can scale with the fall speed. The climb is a separate back view rather than a
mirrored front: the face, chest and second dagger hide, both arms reach over the hood, and the weapon is slung (the same
transform moves the class's own weapon and worn ones, so every piece follows). Coats and hats keep their one drawing
from behind. Level-up effects are drawn in code (`_draw`, particles), with normal blending: additive light washed out
on the bright skies.

## Spikes and death (2026-12-17)
Spikes used to teleport the hero to the last safe ground, which was recorded while standing on the spikes, so they
could trap and drain you. Now they throw you out (towards their nearer edge) and grant a safe window; safe ground is
never recorded on a hazard. Death costs 10% of the level's EXP bar (Lior's choice), floored at 0 so a level is
never lost; it is not saved separately, so old saves need nothing.

## Foreground bushes behind the terrain (2026-12-17)
The near "foreground" layer (in front of everything, pinned to the bottom of the screen) read as a mistake: it
covered cliff faces and bobbed with the camera. It now sits behind the terrain, fixed to the world vertically and
slightly slower than the ground sideways, standing on each room's main ground line (the middle floor height). The
hanging vines at the top of the forest textures are cropped off, since a world-fixed band can't hang from the screen
top. The paintings are unchanged.

## Item hover cards (2026-12-17)
One hover layer (`ItemHover`) polls what the mouse is over each frame instead of Godot's built-in tooltips: those
show only plain text after a long delay, can't reach items lying in the world, and wouldn't match the UI scale. UI
pieces just carry a meta Callable that says what item they hold, so new windows join with one line. The card is a
solid dark panel (the translucent tooltip style let busy windows show through). Phones have no hover; there the
inventory's details panel still shows the same facts when an item is tapped.

## All tooltips in one hover card (2026-12-17)
Godot's built-in tooltip popup is sized in view units (the 480x270 world), so with the canvas_items stretch its
24 px font became ~96 px on a 4K screen, a full-width banner. Rather than give every control a custom tooltip
script, the HoverCards autoload takes over any hovered `tooltip_text` (moving it to a meta so Godot's popup never
opens) and shows it in the ItemTooltip card at the UI's own scale. Code keeps setting `tooltip_text` as before.

## Mobility skills in their own tab (2026-12-17)
The level-30 movement skills sat in the 1st-job tab, marked "Unlocks at Lv 30", which read as locked job skills.
`Jobs.skill_tabs` now leaves them out of the job tabs and lists them in a Mobility tab; what a skill point can buy
(`Jobs.learnable`) and the level-30 gate are unchanged, so saves and learned ranks are untouched.

## Minimap inside the location panel (2026-12-17)
The minimap goes under the area and room names in the same panel rather than in a second box, so the two can't
collide on any screen shape and the panel keeps its UiFrame pin (top-left). It's drawn from the room's own tiles each
time a room loads (one pixel per tile, scaled), so every map, generated or hand-made, gets one with no extra data.
Secret rock is drawn as rock so the map doesn't give hidden passages away. Wide rooms scroll instead of shrinking
below `min_cell`, because a 300-tile field squeezed into 380 px was an unreadable strip.

## Hit-pause, sparks and dust (2026-12-17)
Hits felt soft: a short global hit-pause (Engine.time_scale for a few hundredths of a second, released on a real-time
timer), a spark where the blow lands, a small camera kick, and a tilt away from the blow make each hit read. The
effects are drawn in code (like SkillEffect), so no new art files were needed.

## Quality tier = rarity lifted by the roll (2026-12-17)
Good rolls were only a word before the name ("Superb"). Now a roll lifts the colour tier shown everywhere, so a great
find stands out at a glance. It is computed from the saved roll each time (`ItemData.tier`), so nothing new is saved
and every old save shows its gear in the right colours at once. The base rarity still shows on the card's type line
("Uncommon Hat", then "Shines Epic: a Superb roll"), so drop rates and shop prices keep meaning what they did.
Drops now roll when they fall (not when picked up) so the ground glow can show the tier; drops on the ground
aren't saved, so this doesn't touch the save format either.

## Balance from targets, not hand-tuned numbers (2026-12-17)
Creatures were tuned one by one when each area was made, while gear and stats kept growing, so from level 10 on
nearly everything died in one hit (0.4 hits at level 50) and kills per level ran from 2 to 455. Now each creature's
numbers come from targets at the level of the maps it lives on, measured against a typical hero (best gear for the
level, points in the main stat): about 4 normal hits rising to about 7, a blow worth 15-21% of HP, about 8 + 3x level
kills per level. `balance_probe.gd -- apply` writes them, so after new gear or creatures the pass is re-run, not redone.
Skills hit 1.5-3x harder than a normal hit, so with skills a fight is 2-4 blows.

## One level per gain, bar stops at 99% (2026-12-17)
A boss or a big quest used to give several levels at once. `add_xp` now gives at most one and leaves at most 99%
of the next bar, so the next level always needs more play. Saves hold level and EXP as before, so nothing to migrate:
an old save loads exactly where it was. Boss EXP is the lower of the old reward and half the boss level's bar; quest
EXP at most 35% of the quest level's bar.

## Training grounds as their own maps (2026-12-17)
Grinding spots are separate maps reached from the Crossroads (open to everyone, labelled with levels) rather than
denser field maps, so exploring stays relaxed and grinding is a choice. One creature per ground so you learn its
pattern; the Room "Training" exports (x1.5 health, x1.3 damage, 10% elites, 4 s respawn, x1.25 EXP) make it the
harder, faster option.

## Hero feet planted by the art, not the code (2026-12-17)
The feet floated up to 1.75 px because each pose was drawn on its own and its lowest sole landed wherever the rig
put it. Rather than nudging the sprite in code per frame, `draw_hero.py` now shifts every grounded pose so its lowest
sole touches the collision floor (`plant_shift`); the game needs no change and `test_hero_feet.gd` measures the real
sheets. The hero became smaller (scale 0.22) with a smaller head, which reads more serious than the big-headed
chibi, while keeping the cloak, mask and every worn piece (worn gear is re-rendered from the same rig).

## Hero drops last 3 minutes and keep their roll (2026-12-17)
Items you drop yourself keep their roll and scrolls (no re-roll, so dropping can't be used to fish for rolls), wait
1.5 s before you can pick them up again, and fade after 3 minutes; the Wisp pet ignores them. Rare or better asks
to confirm, so a misplaced drag never loses good gear. Quest parcels can't be dropped.

## The capital: one long room plus small rooms indoors (2026-12-18)
The Waystone Crossroads keeps its path and every doorway id, so every portal and save that points at it still works;
only its shape changed. Buildings you enter are their own small rooms (one screen, a drawn back wall) rather than
a hidden layer inside the city: rooms already load, remember and show on the minimap, and a door is just a Portal
without the swirl. A save made while standing in the old, smaller hub would now land in mid-air or rock, so the
World sets saved spots down on the floor beneath them (or at the room's start if inside rock) on load and respawn,
which also protects any room that changes later. Storage is per character (save version 6); older saves start with
an empty vault.

## Sounds by material, matched by loudness (2026-12-18)
The old pickup and ember sounds were short rising sine "pops" and two-note bells, which read as cartoon coins. The
new ones avoid rising two-note intervals: embers are crackling sparks under one warm tone that settles down, items
are cloth and leather, defeats are wind and faint glass motes. Each creature's hit is built from parts that match
its body (a glass ring for shardlings, a double clack for snapclaws, snow grains for snowbuns), so you can tell
what you hit with your eyes closed. Hits are matched by loudness (RMS), not by peak, so ringing ones don't come
out louder than dull ones. The creature plays its own hit (Enemy._on_hurt), so every source of damage sounds right.

## A creature's level is where it lives (2026-12-18)
Lior asked for each creature's level next to its name. A creature's level is the lowest level of the maps it is
placed on, the same number the balance targets already use for its health, damage and EXP, so the shown level and
how hard it hits always agree. `balance_probe.gd -- levels` writes it into each creature scene (`-- apply` does too);
bosses take theirs from build_bosses.py. The level is coloured against the hero's (grey, white, orange, red), as
MMOs do, so you can see at a glance which creatures are worth fighting. Levels aren't saved, so saves are untouched.
