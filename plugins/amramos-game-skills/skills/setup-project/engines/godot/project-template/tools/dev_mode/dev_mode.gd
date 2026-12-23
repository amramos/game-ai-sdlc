extends Node

## The dev mode: jump to a part, change the state, tune a number while playing. F1 opens it.
## The game's lines are in lines.gd; panel.gd draws them.
##
## override.cfg starts it. Godot leaves that file out of an exported game, so no game file refers to
## the dev mode. The first time anything is used, the run moves to a copy of the saves, and stays
## there until the game closes: real progress is never written. That works for saves the game opens
## through user:// each time, which dev_mode_test.gd checks. Anything kept elsewhere, such as
## achievements or online scores, has to be switched off by a line on `turned_on` in lines.gd.
##
## The same lines work from the command line, in the order given, after a lone `--`:
##   --dev-jump="Second level" --dev-change="Full health" --dev-speed=2 --dev-seed=7
## A seed repeats everything drawn from Godot's global generator, or from one seeded by it.

signal turned_on

const LINES: String = "res://tools/dev_mode/lines.gd"
const PANEL: String = "res://tools/dev_mode/panel.gd"
const TUNING_FILE: String = "res://tools/dev_mode/tuning.json"
## Godot writes its own files here and expects the folders, but what is in them isn't a save.
const ONLY_FOLDERS: PackedStringArray = ["logs", "shader_cache", "vulkan"]
const DAY: int = 86400

var jumps: Dictionary[String, Callable] = {}
var changes: Dictionary[String, Callable] = {}
var switches: Dictionary[String, Callable] = {}
## Each: name, target, property, from, to, was.
var tuned: Array[Dictionary] = []
## Lines that can't work, such as a number that no longer exists. dev_mode_test.gd fails on any.
var problems: PackedStringArray = []
var is_on: bool = false
var _asked: bool = false
var _failed: bool = false


## Godot creates this before the game's own autoloads, which may open a save as they are created.
func _init() -> void:
	if not OS.is_debug_build():
		return
	for argument: String in _arguments():
		if argument.begins_with("--dev-"):
			_asked = true
		if argument.begins_with("--dev-seed="):
			seed(argument.get_slice("=", 1).to_int())
	if _asked:
		turn_on()


## By now the game's autoloads exist and none has started, so a line can still reach them first.
func _enter_tree() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if not OS.is_debug_build():
		queue_free()
		return
	if _asked and not is_on:
		get_tree().quit(1)
		return
	add_lines()
	if is_on:
		turned_on.emit()


func _ready() -> void:
	if is_queued_for_deletion():
		return
	for problem: String in problems:
		push_error("Dev mode: " + problem)
	var panel: CanvasLayer = (load(PANEL) as GDScript).new()
	panel.dev = self
	add_child(panel)
	_run_command_line()


func add_lines() -> void:
	(load(LINES) as GDScript).new().add_to(self)


# --- What a line in lines.gd can be


func jump(line: String, action: Callable) -> void:
	_add(jumps, line, action)


func change(line: String, action: Callable) -> void:
	_add(changes, line, action)


## `action` takes a bool: on or off.
func switch_line(line: String, action: Callable) -> void:
	_add(switches, line, action)


func tune(line: String, target: Resource, property: StringName, from: float, to: float) -> void:
	if target == null or not property in target:
		problems.append("'%s' tunes %s, which isn't there" % [line, property])
		return
	if tuned.any(func(entry: Dictionary) -> bool: return entry.name == line):
		problems.append("two lines are called '%s'" % line)
		return
	(
		tuned
		. append(
			{
				"name": line,
				"target": target,
				"property": property,
				"from": from,
				"to": to,
				"was": target.get(property),
			}
		)
	)


func open_scene(path: String) -> void:
	var error: Error = get_tree().change_scene_to_file(path)
	if error != OK:
		_failed = true
		push_error("Dev mode: can't open %s (%s)" % [path, error_string(error)])


func main_scene() -> String:
	return ProjectSettings.get_setting("application/run/main_scene")


# --- Using a line


## Runs a jump, a change or a switch. False when there's no such line, when the saves can't be
## copied, or when it opens a scene that isn't there.
func use(line: String, on: bool = true) -> bool:
	var action: Callable = jumps.get(line, changes.get(line, Callable()))
	if switches.has(line):
		action = switches[line].bind(on)
	if not action.is_valid() or not turn_on():
		return false
	_failed = false
	await action.call()
	return not _failed


func set_speed(speed: float) -> void:
	if turn_on():
		Engine.time_scale = speed


func set_tuned(entry: Dictionary, value: float) -> void:
	if value != float(entry.target.get(entry.property)) and turn_on():
		entry.target.set(entry.property, value)


func reset_tuned() -> void:
	for entry: Dictionary in tuned:
		entry.target.set(entry.property, entry.was)


## Adds the changed numbers to tuning.json, for an agent to make them the game's defaults. Numbers
## saved earlier stay in it. Returns what to tell the person playing.
func save_tuned(why: String) -> String:
	var saved: Array = _saved_tuning()
	var count: int = 0
	for entry: Dictionary in tuned:
		var now: Variant = entry.target.get(entry.property)
		if now == entry.was:
			continue
		var file: String = entry.target.resource_path
		saved = saved.filter(
			func(old: Dictionary) -> bool:
				return old.file != file or old.property != String(entry.property)
		)
		(
			saved
			. append(
				{
					"name": entry.name,
					"file": file,
					"property": entry.property,
					"was": entry.was,
					"now": now,
					"why": why,
				}
			)
		)
		count += 1
	if count == 0:
		return "Nothing is different from the defaults."
	var file: FileAccess = FileAccess.open(TUNING_FILE, FileAccess.WRITE)
	if file == null:
		return "Couldn't write " + TUNING_FILE
	file.store_string(JSON.stringify(saved, "\t", false) + "\n")
	return "Saved %d. Ask the agent to make them the defaults." % count


## Puts back the numbers saved in tuning.json that the game doesn't have yet.
func use_saved_tuning() -> void:
	for old: Dictionary in _saved_tuning():
		for entry: Dictionary in tuned:
			if entry.target.resource_path == old.file and String(entry.property) == old.property:
				set_tuned(entry, old.now)


# --- The saves


## Moves the run to a copy of the saves, once. False when it can't: then nothing may be used.
func turn_on() -> bool:
	if is_on:
		return true
	var data: String = OS.get_data_dir()
	var real: String = OS.get_user_data_dir()
	if not real.begins_with(data + "/"):
		push_error(
			"Dev mode: the saves aren't where Godot usually keeps them, so it can't copy them"
		)
		return false
	var copies: String = real.trim_prefix(data + "/") + "-dev"
	var copy: String = "%s/%d-%d" % [copies, Time.get_unix_time_from_system(), OS.get_process_id()]
	_tidy_copies(data.path_join(copies))
	if not _copy_folder(real, data.path_join(copy)):
		push_error("Dev mode: couldn't copy the saves to " + data.path_join(copy))
		return false
	ProjectSettings.set_setting("application/config/use_custom_user_dir", true)
	ProjectSettings.set_setting("application/config/custom_user_dir_name", copy)
	if OS.get_user_data_dir() != data.path_join(copy):
		push_error("Dev mode: Godot didn't move to the copy of the saves. Close the game now")
		return false
	is_on = true
	turned_on.emit()
	return true


func _copy_folder(from: String, to: String, with_files: bool = true) -> bool:
	if DirAccess.make_dir_recursive_absolute(to) != OK:
		return false
	for file: String in DirAccess.get_files_at(from) if with_files else PackedStringArray():
		if DirAccess.copy_absolute(from.path_join(file), to.path_join(file)) != OK:
			return false
	for folder: String in DirAccess.get_directories_at(from):
		var wanted: bool = with_files and not folder in ONLY_FOLDERS
		if not _copy_folder(from.path_join(folder), to.path_join(folder), wanted):
			return false
	return true


## Copies are named for when they were made. Yesterday's go to the bin, so they can't pile up.
func _tidy_copies(folder: String) -> void:
	if not DirAccess.dir_exists_absolute(folder):
		return
	for copy: String in DirAccess.get_directories_at(folder):
		var made: int = copy.get_slice("-", 0).to_int()
		if made > 0 and Time.get_unix_time_from_system() - made > DAY:
			OS.move_to_trash(folder.path_join(copy))


# --- Helpers


func _add(lines: Dictionary[String, Callable], line: String, action: Callable) -> void:
	if jumps.has(line) or changes.has(line) or switches.has(line):
		problems.append("two lines are called '%s'" % line)
	lines[line] = action


func _saved_tuning() -> Array:
	if not FileAccess.file_exists(TUNING_FILE):
		return []
	var saved: Variant = JSON.parse_string(FileAccess.get_file_as_string(TUNING_FILE))
	return saved if saved is Array else []


func _arguments() -> PackedStringArray:
	return OS.get_cmdline_user_args()


func _run_command_line() -> void:
	for argument: String in _arguments():
		if not argument.begins_with("--dev-"):
			continue
		# The first scene is still being added while autoloads get ready.
		await get_tree().process_frame
		while get_tree().current_scene == null:
			await get_tree().process_frame
		var value: String = argument.get_slice("=", 1)
		var worked: bool = false
		match argument.get_slice("=", 0):
			"--dev-jump", "--dev-change":
				worked = await use(value)
			"--dev-speed":
				set_speed(value.to_float())
				worked = is_on
			"--dev-seed":
				worked = turn_on()
		if not worked:
			var lines: Array = jumps.keys() + changes.keys() + switches.keys()
			push_error("Dev mode: can't do %s. The lines are: %s" % [argument, ", ".join(lines)])
			get_tree().quit(1)
			return
