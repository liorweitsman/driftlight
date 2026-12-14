extends Node
## Plays music and sound effects. Registered as the autoload "Audio".
## - Music: Audio.play_music(stream) crossfades to a new track (same track = keeps playing).
## - Effects: Audio.play_sfx(&"jump") plays assets/audio/sfx/jump.ogg.

const SFX_DIR: String = "res://assets/audio/sfx/"
const MUSIC_BUS: StringName = &"Music"
const SFX_BUS: StringName = &"SFX"

## Seconds to crossfade between music tracks.
@export var crossfade_time: float = 1.5
## Music volume at full (dB).
@export var music_volume_db: float = -4.0
## Random pitch change for effects so repeats don't sound identical (± fraction).
@export var sfx_pitch_variation: float = 0.06
## How many effects can play at once.
@export var sfx_voices: int = 12

var _music_players: Array[AudioStreamPlayer] = []
var _active_music: int = 0
var _sfx_players: Array[AudioStreamPlayer] = []
var _next_sfx: int = 0
var _sfx_cache: Dictionary = {}
var _fade_tween: Tween = null
## Headless runs (tests, CI) have no speakers, so nothing is played there.
var _enabled: bool = DisplayServer.get_name() != "headless"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i: int in 2:
		var player: AudioStreamPlayer = AudioStreamPlayer.new()
		player.bus = _bus_or_master(MUSIC_BUS)
		player.volume_db = -80.0
		add_child(player)
		_music_players.append(player)
	for i: int in sfx_voices:
		var player: AudioStreamPlayer = AudioStreamPlayer.new()
		player.bus = _bus_or_master(SFX_BUS)
		add_child(player)
		_sfx_players.append(player)


func _exit_tree() -> void:
	# Release playing streams so nothing is left holding them when the game quits.
	if _fade_tween != null:
		_fade_tween.kill()
	for player: AudioStreamPlayer in _music_players + _sfx_players:
		player.stop()
		player.stream = null
	_sfx_cache.clear()


## Crossfades to `stream`. Passing the track that's already playing does nothing.
func play_music(stream: AudioStream) -> void:
	if not _enabled:
		return
	var current: AudioStreamPlayer = _music_players[_active_music]
	if stream == null:
		stop_music()
		return
	if current.stream == stream and current.playing:
		return
	_active_music = 1 - _active_music
	var incoming: AudioStreamPlayer = _music_players[_active_music]
	incoming.stream = stream
	incoming.volume_db = -40.0
	incoming.play()
	_fade(incoming, current)


func stop_music() -> void:
	_fade(null, _music_players[_active_music])


func current_music() -> AudioStream:
	var player: AudioStreamPlayer = _music_players[_active_music]
	return player.stream if player.playing else null


func play_sfx(sound: StringName, volume_db: float = 0.0) -> void:
	if not _enabled:
		return
	var stream: AudioStream = _get_sfx(sound)
	if stream == null:
		return
	var player: AudioStreamPlayer = _sfx_players[_next_sfx]
	_next_sfx = (_next_sfx + 1) % _sfx_players.size()
	player.stream = stream
	player.volume_db = volume_db
	player.pitch_scale = 1.0 + randf_range(-sfx_pitch_variation, sfx_pitch_variation)
	player.play()


func _get_sfx(sound: StringName) -> AudioStream:
	if not _sfx_cache.has(sound):
		var path: String = SFX_DIR + String(sound) + ".ogg"
		_sfx_cache[sound] = load(path) if ResourceLoader.exists(path) else null
		if _sfx_cache[sound] == null:
			push_warning("Missing sound effect: " + path)
	return _sfx_cache[sound]


func _fade(incoming: AudioStreamPlayer, outgoing: AudioStreamPlayer) -> void:
	if _fade_tween != null:
		_fade_tween.kill()
	_fade_tween = create_tween().set_parallel()
	if incoming != null:
		_fade_tween.tween_property(incoming, "volume_db", music_volume_db, crossfade_time).set_trans(Tween.TRANS_SINE)
	if outgoing != null and outgoing != incoming:
		_fade_tween.tween_property(outgoing, "volume_db", -60.0, crossfade_time).set_trans(Tween.TRANS_SINE)
		_fade_tween.chain().tween_callback(outgoing.stop)


func _bus_or_master(bus: StringName) -> StringName:
	return bus if AudioServer.get_bus_index(bus) >= 0 else &"Master"
