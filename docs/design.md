# תכנון משחק: Driftlight (שם עבודה)

Dec 14, 2026 · @Lior Weitsman

## תקציר

Driftlight (שם עבודה) הוא משחק פעולה ופלטפורמה דו-ממדי לשחקן יחיד, למחשב. הבסיס הוא חקירה של עולם מחובר אחד עם קרב הדוק ויכולות שפותחות אזורים חדשים, ומעליו שכבת RPG של רמות, סטטיסטיקות, שלל וציוד, מקצועות, משימות ועיירות.

המנוע המומלץ הוא Godot 4, והצעד הראשון הוא vertical slice: אזור אחד, תנועה, קרב, אויב אחד ויכולת אחת. רק אחרי שהחלק הקטן הזה מרגיש טוב מוסיפים את שכבת ה-RPG.

המשחק מושפע מז'אנר המטרוידווניה ומ-MMO צדדי קלאסי, אבל העולם, הדמויות, השמות, האמנות והמוזיקה מקוריים. שום שם, דמות, שלב או מראה לא נלקחים מ-Hollow Knight או מ-MapleStory.

## הקונספט: ארכיפלג הרוחות

אלפי איים צפים מעל ים עננים סמיך שנקרא "העמק". פעם רוחות קבועות חיברו בין האיים, והתושבים טסו ביניהם בעפיפונים. לפני דור ירדה "הדממה", כוח שבולע רוח וקול. הרוחות נעצרו, האיים מתחילים לשקוע לאט, ומה שנופל לעמק חוזר משם משונה.

המטרה של השחקן: להדליק מחדש את מגדלורי הרוח, המבנים העתיקים שמייצרים את הרוחות, אי אחרי אי. מגדלורים קטנים לאורך הדרך משמשים נקודות שמירה ותחייה, כך שהסיפור והמכניקה נשענים על אותו רעיון.

**שמות לבחירה:** Driftlight ("אור נסחף"), Kitewake, Saltwind.

### דמויות

| דמות | תפקיד |
| --- | --- |
| פֶּל | הדמות הראשית: בונת עפיפונים צעירה מעיירת מגדלור-הרוח, שגלימת העפיפון שלה עדיין תופסת שאריות רוח |
| תמסין | שומרת המגדלור הזקנה בעיירה; מנטורית ומקור משימות הסיפור |
| ביסק | סוחר שדג חפצים מהעננים; חנות, קנייה ומכירה של שלל |
| אוריו | סדנאית שמשדרגת ציוד ומלמדת את המקצועות |
| השקטים | האויבים הנפוצים: יצורי בד ואבק שהדממה מילאה |
| שומר העוגן | הבוס הראשון: מכונה ששומרת על המגדלור הראשון |
| הדממה | האנטגוניסט: נוכחות ולא דמות, מורגשת דרך שקט, צבע דהוי ואויבים |

### אזורים

| אזור | אופי | יכולת שמתקבלת שם |
| --- | --- | --- |
| מגדלור-הרוח | עיירה בטוחה ומרכז: חנות, לוח משימות, מאמנים, סדנה | — |
| שרטון החבלים | אזור הפתיחה: איים קטנים, גשרי חבל ועפיפונים שבורים | גלישה |
| יער הזכוכית | עצי גביש, משטחים חלקים, אור שנשבר לצבעים | משיכת רוח באוויר (dash) |
| מתחת לעננים | מערות בבטן האיים, חושך ואור פנסים | וו עוגן (grapple) |
| מגדל הדממה | האזור האחרון, שקט מוחלט ופאזלים של רוח | צלילה לתוך העמק |

### כיוון אמנותי

- **פיקסל ארט** ברזולוציה פנימית של 480×270, שמוגדלת בדיוק פי 4 למסך 1080p.
- **לכל אזור פלטה משלו**, צבעים מעומעמים עם צבע חם אחד: אור המגדלורים והפנסים.
- **רוח כשפה חזותית:** גלימות, סרטים, עשב ועננים זזים לפי כיוון הרוח. באזורי הדממה הכל קפוא.
- **דמויות קטנות** (כ-24 עד 32 פיקסלים) עם צללית ברורה, ושכבות פרלקסה של עננים ברקע.
- **סאונד:** הרוח היא הפסקול המרכזי, ושקט מוחלט מסמן סכנה.

## לולאת המשחק והמכניקות

השחקן יוצא מהעיירה לאי, נלחם ואוסף ניסיון ושלל, מוצא יכולת או חפץ משימה, חוזר לעיירה לשדרג ולהגיש משימות, ואז משתמש ביכולת החדשה כדי להגיע לאי הבא.

*Diagram: יכולת חדשה סוגרת כל סיבוב ופותחת את הבא (לולאת המשחק · 5 שלבים)*

עיקרון מנחה: **יכולות פותחות את המפה, רמות רק עוזרות.** אין חובה לחזור על אותו אזור שוב ושוב כדי להתקדם, אבל מי שאוהב לאסוף שלל ולעלות רמות ירוויח מזה.

| מערכת | מה יש בה | ב-slice הראשון? |
| --- | --- | --- |
| תנועה | ריצה, קפיצה בגובה משתנה, coyote time, jump buffer, ומאוחר יותר גלישה, dash, וו וצלילה | כן, בלי dash/וו/צלילה |
| קרב | מכה קדימה, למעלה ולמטה; מכה למטה שמקפיצה מעל אויב; הדיפה; רגע חסינות אחרי פגיעה; מספרי נזק צפים | כן |
| משאבים | חיים (HP) ומיקוד (MP) למיומנויות; שיקויים במקש מהיר | רק חיים |
| רמות וסטטיסטיקות | ניסיון מאויבים וממשימות; 3 נקודות בכל רמה לחלוקה בין עוצמה (נזק מגע), זריזות (קריטי וטווח), מיקוד (מיומנויות) וחיוניות (חיים) | לא |
| מקצועות | בחירה ברמה 10 באחד משלושה: להב (מגע), דיו (קסם מטווח), רוח (חיצי עפיפון ותנועה). לכל אחד 4 עד 6 מיומנויות על סרגל מקשים | לא |
| שלל וציוד | נדירות: רגיל, משובח, נדיר, שריד, עם תכונות אקראיות. משבצות: נשק, כובע, גלימה ושני קמעות | לא |
| עיירה ומשימות | לוח משימות (חיסול, איסוף, משלוח), משימות סיפור שפותחות איים, חנות ושדרוג ציוד | לא |
| מוות ושמירה | מגדלורים קטנים הם נקודות שמירה ותחייה. במוות נופלות הגחלים (המטבע) שבידיים, ואפשר לחזור לאסוף אותן פעם אחת | כן |
| מפה | נחשפת תוך כדי חקירה, עם סימונים של השחקן | לא |

**מחוץ להיקף:** משחק רשת, עולם שנוצר אוטומטית, עץ ייצור (crafting) מורכב, דיבוב. כל אחד מהם מכפיל את העבודה בלי לשפר את הליבה.

## מנוע: Godot 4

ההמלצה היא Godot 4 (הגרסה היציבה האחרונה של 4.x) עם GDScript. הסיבה העיקרית: כל הפרויקט הוא קבצי טקסט, כך ש-Claude Code יכול לקרוא ולערוך הכל, ו-git מראה כל שינוי.

- **חינמי וקוד פתוח**, בלי רישיון, מנוי או אחוזים מהמכירות.
- **חזק ב-2D:** מפות אריחים, אנימציות, פיזיקה לדמות, מצלמה וייצוא ל-Windows, Mac ו-Linux מובנים.
- **הכל טקסט:** סצנות (.tscn), משאבים (.tres) וסקריפטים (.gd) נקראים ונערכים כמו קוד.
- **GDScript דומה לפייתון**, קל להתחיל בו בלי רקע בפיתוח משחקים.
- **אפשר להריץ מהטרמינל בלי חלון (headless)**, כך ש-Claude Code מריץ בדיקות ובודק שגיאות בעצמו לפני שהוא מסיים.

החלופות: Unity כבד יותר, קבצי הסצנה שלו פחות נוחים לעריכה כטקסט ויש בו תנאי רישוי. מנוע ווב כמו Phaser מתאים למשחקי דפדפן, אבל בלי עורך שלבים הבנייה של עולם מחובר דורשת יותר עבודה ידנית.

### מה להתקין

| כלי | בשביל מה | הערה |
| --- | --- | --- |
| Godot 4.x, גרסת Standard (לא .NET) | המנוע והעורך | מ-godotengine.org. לשים את קובץ ההרצה ב-PATH בשם godot כדי ש-Claude Code יוכל להריץ אותו |
| Git וריפו פרטי ב-GitHub | גרסאות וגיבוי | commit אחרי כל שלב שעובד |
| Claude Code | כתיבת הקוד | רץ בטרמינל מתוך תיקיית הפרויקט |
| GUT (Godot Unit Test) | בדיקות אוטומטיות | תוסף שמותקן בתוך הפרויקט, Claude Code יכול להוסיף אותו |
| Aseprite (בתשלום), או LibreSprite או Pixelorama (חינם) | ציור פיקסלים ואנימציה | לא דחוף: בהתחלה עובדים עם מלבנים זמניים |
| jsfxr ו-Audacity (חינם) | אפקטים קוליים | לשלב הליטוש |

## תוכנית אבני דרך

שישה שלבים, וכל אחד נגמר כשיש משהו שאפשר לשחק בו. לא עוברים לשלב הבא לפני שתנאי המעבר מתקיים, כי כל שכבה נשענת על התחושה של הקודמת.

*Diagram: כל שלב נגמר במשהו שאפשר לשחק בו (תוכנית הבנייה · 6 שלבים עם תנאי מעבר)*

### שלב 1 בפירוט: ה-vertical slice

- [ ] חדר בדיקה עם מלבנים זמניים, מצלמה שעוקבת אחרי השחקן
- [ ] תנועה: ריצה, קפיצה בגובה משתנה, coyote time ו-jump buffer, כל המספרים כ-@export כדי לכוונן
- [ ] קרב: מכה קדימה, למעלה ולמטה, hitbox ו-hurtbox, הדיפה וחסינות קצרה
- [ ] אויב אחד ("שקט" זוחל): מסתובב בקצה פלטפורמה, פוגע במגע, מת אחרי 3 מכות
- [ ] חיים ומסך מוות, מגדלור קטן לשמירה ותחייה, גחלים שנופלות ונאספות
- [ ] שרטון החבלים: 6 עד 8 חדרים מחוברים, עם מעבר אחד שנפתח רק אחרי גלישה
- [ ] יכולת הגלישה: נאספת בחדר מסוים, ומאפשרת להגיע לחדר האחרון
- [ ] בדיקות GUT לחישובי נזק, חיים ומצב היכולות

## עבודה עם Claude Code

הדרך הבטוחה: פיצ'ר אחד בכל סשן, Claude Code בודק את עצמו בטרמינל, ואחר כך משחקים בעצמנו כמה דקות ונותנים פידבק על התחושה.

### מבנה ריפו מוצע

```
driftlight/
├── CLAUDE.md          # הוראות קבועות ל-Claude Code
├── README.md
├── project.godot
├── docs/
│   ├── design.md      # המסמך הזה, מיוצא כ-Markdown
│   ├── milestones.md  # מה נעשה ומה הבא
│   └── decisions.md   # החלטות ולמה
├── scenes/            # player/ enemies/ levels/ towns/ ui/
├── scripts/
│   ├── components/    # health, hitbox, hurtbox, knockback
│   └── systems/       # save, xp, loot, quests
├── data/              # קבצי .tres: חפצים, אויבים, מקצועות, משימות
├── assets/            # sprites/ tiles/ audio/ fonts/
├── addons/gut/
└── tests/
```

ב-CLAUDE.md כדאי לקבוע: GDScript עם טיפוסים, כל מספר שמשפיע על התחושה הוא @export, סקריפט אחד לכל סצנה, פקודת הבדיקות, ואיסור להוריד נכסים מהאינטרנט בלי לשאול.

### פרומפט ראשון

לפני הסשן הראשון: לייצא את המסמך הזה כ-Markdown ולשמור אותו בתור docs/design.md בתיקייה ריקה. אז לפתוח שם את Claude Code ולהדביק (אפשר גם בעברית):

```
I'm starting a new 2D action-platformer in Godot 4 (GDScript) called Driftlight.
I have no game-dev experience, so briefly explain what you do and why.

Read docs/design.md first. Then do Milestone 0 only, and stop:
1. Create a Godot 4 project in this folder with the folder structure from docs/design.md.
2. Set the internal resolution to 480x270 with integer scaling and pixel-perfect (nearest) filtering.
3. Add input actions: move_left, move_right, move_up, move_down, jump, attack, dash, interact, pause (keyboard and gamepad).
4. Write CLAUDE.md with our conventions: typed GDScript, @export for every value that affects game feel, one script per scene, small commits.
5. Add GUT with one passing test. Tell me the exact terminal commands to run the tests and to launch the game.
6. Build a test room from placeholder rectangles: a floor, two platforms, and a player rectangle that can run and jump.

Use placeholder shapes only, no downloaded assets. Propose a plan before writing code.
When you finish, list what you created and what I should try in the editor.
```

### איך ממשיכים מכאן

1. **סשן אחד לכל פריט** ברשימת שלב 1. לפתוח כל סשן ב: "קרא את docs/milestones.md, הצע תוכנית לפריט הבא, וחכה לאישור".
2. **Claude Code מריץ בדיקות** ואת המשחק בלי חלון לפני שהוא אומר שסיים, ומתקן שגיאות בעצמו.
3. **לשחק 5 דקות** ולתת פידבק במילים ובמספרים: "הקפיצה צפה מדי, תגביר את הכבידה בירידה".
4. **צילומי מסך ושגיאות:** לגרור צילום מסך או להדביק שגיאה מחלון ה-Output של Godot ישר לשיחה.
5. **commit אחרי כל שלב שעובד**, ו-branch נפרד לניסויים שאולי נזרקים.
6. **בסוף כל סשן** לבקש לעדכן את docs/milestones.md ו-docs/decisions.md, כדי שהסשן הבא יתחיל מאותה נקודה.

## החלטות היקף

שלוש ההחלטות שקובעות את ההיקף נסגרו ב-14 בדצמבר 2026: שחקן יחיד, פיקסל ארט ו-RPG בינוני.

| נושא | ההחלטה | למה | החלופה ומחירה |
| --- | --- | --- | --- |
| שחקן יחיד או אונליין | שחקן יחיד, בלי רשת | קרב הדוק ותזמון מדויק קלים הרבה יותר בלי סנכרון בין מחשבים | אונליין דורש שרת, סנכרון ואבטחה, ומכפיל את העבודה. co-op על אותו מחשב אפשר להוסיף בהמשך |
| סגנון אמנותי | פיקסל ארט ב-480×270 | אדם אחד יכול לצייר אותו, יש חבילות חינמיות לשימוש זמני, ו-Godot מטפל בו היטב | ציור יד ברזולוציה גבוהה נראה עשיר יותר, אבל דורש הרבה יותר שעות אמנות או מאייר |
| כמה RPG | באמצע: רמות, שלל ומקצועות עוזרים, אבל רק יכולות פותחות את המפה | שומר על זרימת החקירה ועדיין נותן את הכיף של לעלות רמות ולאסוף ציוד | RPG כבד (הרבה גריינד וציוד) מאריך את המשחק אבל מאט את הבנייה; RPG קל (רק שדרוגים) פשוט יותר אבל מאבד את הצד של העיירות והמקצועות |

גם שם המשחק פתוח: Driftlight הוא שם עבודה, ואפשר להחליף אותו בכל שלב.

---

## Addendum (2026-12-14): full scope, confirmed by Lior

*Added in English after the export above. When it differs from the Hebrew text above, this addendum wins.*

Lior's direction: **the mood and tight combat of a dark, hand-crafted metroidvania, combined with the
depth of a classic side-scrolling MMO's RPG layer**, at the visual quality of a commercial (Steam) 2D game.
Driftlight stays an **original** game: its own world (the Wind Archipelago), names, characters, art,
music, systems and levels. No names, characters, art, music, maps or levels are taken from any existing game.

Full scope (single-player, PC, browser build for playtesting):

| System | Scope |
| --- | --- |
| Open world | One large, seamlessly connected world of islands. You can explore it freely; new movement abilities (glide, dash, grapple, dive) open new routes. No level-select screens. |
| Combat | Tight melee (forward, up and down strikes, pogo off enemies), knockback, invincibility frames, floating damage numbers. |
| Resources | HP and MP (Focus). MP fuels skills; potions go on quick-use keys. |
| Levels and stats | XP from enemies and quests. Each level gives 3 points to spend on **Might** (melee damage), **Finesse** (crit chance and reach), **Focus** (MP and skill power) and **Vitality** (HP). |
| Classes and skills | At level 10, choose one of three: **Blade** (melee), **Ink** (ranged magic), **Wind** (kite arrows and mobility). Each has 4 to 6 skills on a skill bar, unlocked and ranked up with skill points. |
| Loot and gear | Drops from enemies and bosses. Rarities: Common, Fine, Rare, Relic, with random bonus stats. Slots: weapon, hat, cloak, two charms. |
| Quests | A quest board (slay, gather, deliver) and story quests from the town's NPCs; story quests open new islands. |
| Bosses | A boss guards each great lighthouse, starting with the **Anchor Warden**. Bosses drop guaranteed loot and give abilities or story progress. |
| Towns | Windlight is the hub, with Tamsin (story), Bisk (shop), Orio (gear upgrades and class training) and the quest board. |
| Death and saving | Small lighthouses are save and respawn points. When you die you drop the embers (money) you carry, and you can get them back once. |
| Map | Fills in as you explore, and you can place your own markers. |

### Audio and art requirement (Lior, 2026-12-14)
- **A unique soundtrack for every area.** Each region (Windlight, Rope Shoals, Glass Wood, Under the
  Clouds, the Silent Tower) and each boss gets its own original musical theme with its own
  instruments and mood, so you can tell where you are with your eyes closed. Music crossfades
  between areas. Silence is used on purpose: the Silence's domains get quieter, not louder.
- **High-quality, original, striking art.** Smooth, hand-drawn-style 2D at full screen resolution
  (changed from pixel art on 2026-12-14 after Lior asked for a more serious, less pixelated look,
  closer to the feel of MapleStory, without copying it): chibi-proportioned animated
  characters, region-specific tilesets, layered parallax backgrounds, lighting and particle effects
  (wind, embers, cloth), and illustrated key art (title screen, boss intros, area title cards).
- Everything is original. Nothing is copied from existing games. Third-party or bought assets are
  only used with Lior's explicit OK and a license that allows it.

### Addendum 2 (Lior, 2026-12-14): play like a classic side-scrolling MMO
Lior's words: a world map with towns and continents; a leveling system with stats, and skills that
depend on the class you pick; real progression; gameplay very close to classic MapleStory; an
inventory and key bindings; "implement everything so it looks amazing". This changes the shape of
the game, not its originality: every name, map, class, skill, item and piece of art stays our own.

What that means in practice:
- **World:** several **continents** (island groups), each with a **town** and **field maps** around
  it. Maps join through doorways and portals; a **world map** window (M) shows the continents,
  towns and where you are. First continent: **the Windward Isles** (town: Windlight; fields: Rope
  Shoals). Later: **the Glass Reach** (town: Prism Hollow; fields: Glass Wood) and **Cloudfloor**
  (town: Underbell; fields: Under the Clouds), then the Silent Tower.
- **Fields:** enemies respawn a few seconds after they're defeated, so you can train in a map;
  defeated enemies drop embers (money) and items on the ground, which you pick up (Z by default).
- **Progression:** EXP and levels; each level gives **5 ability points** for Might, Finesse,
  Focus and Vitality (a Character window, C) and, once you have a class, **3 skill points** (a skills
  window, K). Everyone starts as a **Wanderer**; at level 10 you choose **Blade**, **Ink** or
  **Wind** from a trainer in town. Each class has its own skills that cost MP, put on hotkeys.
- **Inventory (I):** tabs for **Equip**, **Use** (potions, scrolls) and **Etc** (materials and
  quest items), item tooltips, potions usable from hotkeys, gear slots (weapon, hat, cloak, two charms).
- **Key bindings (a key config window):** every action, window and hotkey slot can be rebound, and
  the choice is saved.
- **Look:** every window shares one original UI skin (dark navy panels with gold trim, like the HUD).

### Addendum 3 (Lior, 2026-12-16): characters and job advancements
**Character creation (built):** the game opens on a character-select screen with **4 slots**, each its own save.
A new character gets a **name**, a **class** (Warrior, Archer, Thief or Mage; class skill points start at level 10)
and a **look**: head shape (hood and mask), windsock, clothing colour, windsock colour, mask colour ("skin") and eyes.

**2nd and 3rd job advancement (2nd built 2026-12-16: paths, skills, trial quest, save; 3rd planned).** In the spirit of classic 2D MMOs, each class later
branches into two paths with new skills, a new outfit detail and a stronger way to move. The names, skills and
looks are our own. Proposed (to be confirmed with Lior):

| Class | 2nd advancement (level 30), choose one | 3rd advancement (level 60) |
| --- | --- | --- |
| Warrior | **Bulwark**: a lantern shield, guard and counter-strikes | **Beacon Guard**: a shield that flares light, pulls enemies in |
| | **Stormcleaver**: a two-handed blade, wide wind-driven sweeps | **Tempest Edge**: cleaves that leave lingering gusts |
| Archer | **Kiteweaver**: kites that fly beside you and shoot | **Kite Sovereign**: a flock of kites, a longer glide |
| | **Farsight**: charged long shots that pierce | **Horizon Eye**: shots from off-screen, marks weak spots |
| Thief | **Dusk Runner**: chained steps, speed and bleeding cuts | **Galeshade**: vanishes in a gust and strikes from behind |
| | **Fanblade**: thrown blades that return like boomerangs | **Thousand Edges**: a storm of circling knives |
| Mage | **Inkwright**: draws ink creatures that fight for you | **Living Script**: bigger drawn allies that combine |
| | **Glyphcaster**: glyphs on the ground that burst | **Sigil Sage**: chains glyphs into great seals |

Each advancement is a short quest from the class trainer (Corran) and a trial map; it adds 3 to 4 skills and a
mark on the hero's art (a new arm/weapon layer per path). The first class's skills stay.

בעברית: מסך יצירת דמות עם 4 משבצות שמירה כבר קיים (שם, מקצוע ומראה). בהמשך, לא עכשיו: התקדמות מקצוע שנייה
(רמה 30) ושלישית (רמה 60), שבהן כל מקצוע מתפצל לשני מסלולים עם מיומנויות, מראה ותנועה חדשים, בשמות ובעיצוב משלנו.

### Addendum 4 (Lior, 2026-12-16): reasons to keep playing (built)
Achievements with rewards and a Renown rank that makes you stronger, three daily challenges with a bonus chest and
a streak, rare elite creatures with better drops, a collection log of creatures and items, a Journal window for all
of it, goals shown on screen, and a quest road (Corran, Rowan) leading to the 2nd-job trial.

בעברית: הישגים עם פרסים ודרגת מוניטין שמחזקת את הדמות, שלושה אתגרים יומיים עם תיבת בונוס ורצף ימים, יצורי עילית
נדירים עם שלל טוב יותר, יומן אוסף של יצורים ופריטים, חלון יומן, מטרות על המסך ושרשרת משימות לקראת המקצוע השני.

Out of scope remains: online play, procedurally generated worlds, complex crafting, voice acting.

The roadmap that delivers this is in `docs/milestones.md`.
