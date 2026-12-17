class_name KeyBindings
extends RefCounted
## Rebindable keyboard controls. Each action keeps its keys in order; the first is the one shown
## on the HUD and in the key bindings window. Rebinding replaces that first key; if the new key
## belonged to another action, that action gets the old key instead (the two swap). Gamepad
## buttons are never touched. Choices are saved to user://keys.json.

const SAVE_PATH: String = "user://keys.json"

## Actions you can rebind, with the names the window shows. Pause (Esc) stays fixed so you can
## always reach the menu.
const ACTIONS: Array[Array] = [
	[&"move_left", "Move left"], [&"move_right", "Move right"], [&"move_up", "Up / rest"],
	[&"move_down", "Down"], [&"jump", "Jump"], [&"attack", "Strike"], [&"dash", "Dash"], [&"throw", "Throw (Thief)"],
	[&"interact", "Talk"], [&"pickup", "Pick up"], [&"inventory", "Inventory"],
	[&"stats_window", "Character"], [&"skills_window", "Skills"], [&"equip_window", "Equipment"], [&"world_map", "World map"], [&"quest_log", "Quest log"], [&"journal", "Journal"], [&"keys_window", "Key bindings"],
	[&"quick_1", "Quick slot 1"], [&"quick_2", "Quick slot 2"], [&"quick_3", "Quick slot 3"],
	[&"quick_4", "Quick slot 4"], [&"quick_5", "Quick slot 5"], [&"quick_6", "Quick slot 6"],
]


## Actions that must always keep at least one key (you'd be stuck without them).
const NEEDED: Array[StringName] = [&"move_left", &"move_right", &"move_up", &"move_down", &"jump", &"attack",
	&"interact", &"keys_window"]
## Short names for key caps.
const SHORT: Dictionary[StringName, String] = {&"move_left": "Left", &"move_right": "Right", &"move_up": "Up",
	&"move_down": "Down", &"jump": "Jump", &"attack": "Strike", &"dash": "Dash", &"throw": "Throw", &"interact": "Talk",
	&"pickup": "Pick up", &"inventory": "Items", &"stats_window": "Stats", &"skills_window": "Skills",
	&"equip_window": "Gear", &"world_map": "Map", &"quest_log": "Quests", &"journal": "Journal", &"keys_window": "Keys",
	&"quick_1": "Slot 1", &"quick_2": "Slot 2", &"quick_3": "Slot 3", &"quick_4": "Slot 4", &"quick_5": "Slot 5",
	&"quick_6": "Slot 6"}


## The rebindable action that has `key` (&"" if none).
static func action_on(key: Key) -> StringName:
	for action: StringName in action_names():
		if key in keys_of(action):
			return action
	return &""


## Moves one of the action's keys, `from`, to `to` (in the same place in its list). If `to` belonged to another
## action, that one gets `from` (they swap). Returns the action it swapped with, or &"".
static func move_key(action: StringName, from: Key, to: Key) -> StringName:
	if from == to:
		return &""
	var swapped: StringName = action_on(to)
	if swapped == action:
		_replace_key(action, to, KEY_NONE)
		swapped = &""
	elif swapped != &"":
		_replace_key(swapped, to, from)
	_replace_key(action, from, to)
	return swapped


## Takes `key` away from the action (it may be left with none: check NEEDED before).
static func remove_key(action: StringName, key: Key) -> void:
	_replace_key(action, key, KEY_NONE)


static func action_names() -> Array[StringName]:
	var names: Array[StringName] = []
	for entry: Array in ACTIONS:
		names.append(entry[0])
	return names


## Physical keys bound to `action`, in order.
static func keys_of(action: StringName) -> Array[Key]:
	var keys: Array[Key] = []
	for event: InputEvent in InputMap.action_get_events(action):
		var key_event: InputEventKey = event as InputEventKey
		if key_event != null:
			keys.append(key_event.physical_keycode if key_event.physical_keycode != KEY_NONE else key_event.keycode)
	return keys


static func primary_key(action: StringName) -> Key:
	var keys: Array[Key] = keys_of(action)
	return keys[0] if not keys.is_empty() else KEY_NONE


static func key_text(key: Key) -> String:
	return OS.get_keycode_string(key) if key != KEY_NONE else "-"


## Binds `key` as the first key of `action`. Returns the action it swapped with, or &"".
static func rebind(action: StringName, key: Key) -> StringName:
	var old: Key = primary_key(action)
	if old == key:
		return &""
	var swapped: StringName = &""
	for other: StringName in action_names():
		if other != action and key in keys_of(other):
			_replace_key(other, key, old)
			swapped = other
	if key in keys_of(action):
		_replace_key(action, key, KEY_NONE)  # it moves to the front below
	if old != KEY_NONE:
		_replace_key(action, old, key)
	else:
		_set_keys(action, [key] as Array[Key])
	return swapped


## Replaces `from` with `to` among the action's keys, keeping their order (KEY_NONE removes it).
static func _replace_key(action: StringName, from: Key, to: Key) -> void:
	var keys: Array[Key] = keys_of(action)
	var at: int = keys.find(from)
	if at < 0:
		return
	if to == KEY_NONE or to in keys:
		keys.remove_at(at)
	else:
		keys[at] = to
	_set_keys(action, keys)


## Sets the action's keyboard keys, leaving gamepad and mouse events as they are.
static func _set_keys(action: StringName, keys: Array[Key]) -> void:
	var others: Array[InputEvent] = []
	for event: InputEvent in InputMap.action_get_events(action):
		if not event is InputEventKey:
			others.append(event)
	InputMap.action_erase_events(action)
	for key: Key in keys:
		var key_event := InputEventKey.new()
		key_event.physical_keycode = key
		InputMap.action_add_event(action, key_event)
	for event: InputEvent in others:
		InputMap.action_add_event(action, event)


static func save(path: String = SAVE_PATH) -> void:
	var data: Dictionary = {}
	for action: StringName in action_names():
		data[String(action)] = keys_of(action).map(func(k: Key) -> int: return int(k))
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	if file != null:
		file.store_string(JSON.stringify(data, "\t"))


## Applies saved bindings, if any. Unknown actions and bad entries are skipped.
static func load_saved(path: String = SAVE_PATH) -> void:
	if not FileAccess.file_exists(path):
		return
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary:
		return
	for action: StringName in action_names():
		var saved: Variant = data.get(String(action))
		if saved is Array and InputMap.has_action(action):
			var keys: Array[Key] = []
			for code: Variant in saved:
				keys.append(int(code) as Key)
			_set_keys(action, keys)
	settle_shared_keys()


## A key on two actions does both at once (old saved files had L on Dash and Journal): the action listed first
## keeps it; one left with no key gets back its default keys that are free.
static func settle_shared_keys() -> void:
	var owner: Dictionary[int, StringName] = {}
	var lost: Array[StringName] = []
	for action: StringName in action_names():
		for key: Key in keys_of(action):
			if owner.has(key):
				_replace_key(action, key, KEY_NONE)
				if keys_of(action).is_empty():
					lost.append(action)
			else:
				owner[key] = action
	for action: StringName in lost:
		for key: Key in default_keys(action):
			if action_on(key) == &"":
				var keys: Array[Key] = keys_of(action)
				keys.append(key)
				_set_keys(action, keys)


## The keys the project gives `action`.
static func default_keys(action: StringName) -> Array[Key]:
	var keys: Array[Key] = []
	var setting: Variant = ProjectSettings.get_setting("input/" + String(action))
	if setting is Dictionary:
		for event: Variant in setting.get("events", []):
			var key_event: InputEventKey = event as InputEventKey
			if key_event != null:
				keys.append(key_event.physical_keycode if key_event.physical_keycode != KEY_NONE else key_event.keycode)
	return keys


## Back to the keys set in the project, and forgets the saved file.
static func reset_to_defaults(path: String = SAVE_PATH) -> void:
	InputMap.load_from_project_settings()
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
