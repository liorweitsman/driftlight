extends GutTest
## The quest tracker, hints and map marks (QuestTracker, QuestPlaces, WorldMapWindow.quest_marks).


func before_each() -> void:
	GameState.reset()
	GameState.progress_enabled = false


func after_each() -> void:
	GameState.reset()
	GameState.progress_enabled = true
	QuestPlaces.here_path = ""


func test_quest_places_is_current() -> void:
	var saved: QuestPlaces = QuestPlaces.get_places()
	var fresh: QuestPlaces = QuestPlaces.build()
	assert_eq(JSON.stringify(saved.creature_rooms, "", true), JSON.stringify(fresh.creature_rooms, "", true), "re-run tools/data/build_quest_places.gd")
	assert_eq(JSON.stringify(saved.drop_creatures, "", true), JSON.stringify(fresh.drop_creatures, "", true), "re-run tools/data/build_quest_places.gd")
	assert_eq(JSON.stringify(saved.npc_rooms, "", true), JSON.stringify(fresh.npc_rooms, "", true), "re-run tools/data/build_quest_places.gd")


func test_every_quest_says_where_to_go() -> void:
	var places: QuestPlaces = QuestPlaces.get_places()
	for quest: QuestData in QuestData.all():
		assert_ne(places.room_of_npc(quest.giver), "", "%s: where is %s?" % [quest.id, quest.giver])
		assert_ne(places.room_of_npc(quest.turn_in_name()), "", "%s: where is %s?" % [quest.id, quest.turn_in_name()])
		if quest.kind == QuestData.Kind.SLAY:
			assert_false(places.rooms_of(quest.target).is_empty(), "%s: no map has %s" % [quest.id, quest.target])


func test_level_span_and_best_room() -> void:
	assert_eq(QuestPlaces.level_span("5-7"), Vector2i(5, 7))
	assert_eq(QuestPlaces.level_span("60"), Vector2i(60, 60))
	assert_eq(QuestPlaces.level_span("60+"), Vector2i(60, 999))
	assert_eq(QuestPlaces.level_span("Town"), Vector2i(-1, -1))
	var rooms: Array[String] = QuestPlaces.get_places().rooms_of(&"hush")
	assert_false(rooms.is_empty())
	assert_eq(QuestPlaces.best_room(rooms, 1, rooms[-1]), rooms[-1], "the room you're in wins")


func test_tracker_counts_and_announces_ready_once() -> void:
	var tracker := QuestTracker.new()
	add_child_autofree(tracker)
	var heard: Array[QuestData] = []
	tracker.became_ready.connect(func(quest: QuestData) -> void: heard.append(quest))
	assert_false(tracker.visible, "hidden with no quests")
	GameState.accept_quest(&"tali_quiet_shoals")
	tracker.refresh()
	assert_true(tracker.visible)
	var quest: QuestData = QuestData.find(&"tali_quiet_shoals")
	assert_string_contains(QuestTracker.row_of(quest)[1], "0/8")
	assert_string_contains(QuestTracker.row_of(quest)[3], "Hunt them in ")
	for i: int in 3:
		GameState.record_kill(&"hush")
	assert_string_contains(QuestTracker.row_of(quest)[1], "3/8")
	assert_almost_eq(float(QuestTracker.row_of(quest)[2]), 3.0 / 8.0, 0.001)
	for i: int in 10:
		GameState.record_kill(&"hush")
	tracker.refresh()
	tracker.refresh()
	assert_eq(heard.size(), 1, "announced once")
	assert_true(QuestTracker.row_of(quest)[4])
	assert_string_contains(QuestTracker.row_of(quest)[3], "See Tali in Windlight")


func test_world_map_marks() -> void:
	var marks: Dictionary = WorldMapWindow.quest_marks()
	var windlight: String = "res://scenes/levels/windward_isles/windlight.tscn"
	assert_true(marks.has(windlight) and not marks[windlight]["offer"].is_empty(), "a new hero has quests to take in town")
	GameState.accept_quest(&"tali_quiet_shoals")
	marks = WorldMapWindow.quest_marks()
	var hunts: Array = marks.keys().filter(func(path: String) -> bool: return not marks[path]["hunt"].is_empty())
	assert_eq(hunts.size(), 1, "one hunting ground per quest")
	for i: int in 8:
		GameState.record_kill(&"hush")
	marks = WorldMapWindow.quest_marks()
	assert_false(marks[windlight]["ready"].is_empty(), "hand it in to Tali in Windlight")


func test_quest_log_cards() -> void:
	GameState.accept_quest(&"tali_quiet_shoals")
	assert_string_contains(QuestLogWindow.describe(), "Hunt them in")
	assert_eq(QuestLogWindow.active_quests().size(), 1)
