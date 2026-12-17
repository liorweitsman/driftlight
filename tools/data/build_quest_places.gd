extends SceneTree
## Writes data/quest_places.tres (QuestPlaces): where creatures live, what drops what, where townspeople stand.
## Re-run it after adding or changing maps, creatures, loot or townspeople:
##   godot --headless --path . -s res://tools/data/build_quest_places.gd
## QuestPlaces is loaded here, not named, because its hints use the GameState autoload, which only
## exists once _initialize runs.


func _initialize() -> void:
	var script: GDScript = load("res://scripts/systems/quest_places.gd")
	var places: Resource = script.call(&"build")
	var path: String = script.get(&"PATH")
	var error: Error = ResourceSaver.save(places, path)
	print("wrote %s: %d creatures, %d drops, %d townspeople (%s)" % [path, places.get(&"creature_rooms").size(),
		places.get(&"drop_creatures").size(), places.get(&"npc_rooms").size(), error_string(error)])
	quit()
