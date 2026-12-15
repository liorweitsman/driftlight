extends GutTest
## Towns: townspeople have something to say, and scene files avoid a value type that the
## web export drops.


func test_townspeople_have_lines() -> void:
	var room: Node = (load("res://scenes/levels/windward_isles/windlight.tscn") as PackedScene).instantiate()
	add_child_autofree(room)
	for npc: Node in room.get_node("Npcs").get_children():
		assert_gt((npc as Npc).lines.size(), 0, "%s has lines" % npc.name)


## Godot's export (text scene to binary) dropped PackedStringArray overrides on instanced
## scenes, so townspeople said "..." in the browser. Use Array[String] in scenes instead.
func test_no_packed_string_arrays_in_scenes() -> void:
	for dir: String in ["res://scenes/", "res://data/"]:
		for path: String in _files_under(dir):
			if path.ends_with(".tscn") or path.ends_with(".tres"):
				var text: String = FileAccess.get_file_as_string(path)
				assert_false(text.contains("PackedStringArray("), path)


func _files_under(dir: String) -> Array[String]:
	var found: Array[String] = []
	for file: String in DirAccess.get_files_at(dir):
		found.append(dir + file)
	for sub: String in DirAccess.get_directories_at(dir):
		found.append_array(_files_under(dir + sub + "/"))
	return found
