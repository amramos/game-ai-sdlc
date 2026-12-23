extends GutTest

## The dev mode's promises: its lines still point at something, it never writes to the real saves,
## and the game doesn't depend on it, since an exported game doesn't have it.

const DEV_MODE: String = "res://tools/dev_mode/dev_mode.gd"
const LINES: String = "res://tools/dev_mode/lines.gd"
const SAVE_FOLDER: String = "user://dev_mode_test"
const SAVE: String = SAVE_FOLDER + "/save.txt"
const NOT_THE_GAME: PackedStringArray = ["tools", "tests", "addons", "build", "export", "captures"]
const USER_DIR_SETTINGS: PackedStringArray = [
	"application/config/use_custom_user_dir", "application/config/custom_user_dir_name"
]


func test_every_line_points_at_something() -> void:
	var dev: Node = autofree((load(DEV_MODE) as GDScript).new())
	dev.add_lines()
	assert_eq(dev.problems, PackedStringArray(), "lines that can't work")
	var code: String = RegEx.create_from_string("(?m)^\\s*#.*$").sub(
		FileAccess.get_file_as_string(LINES), "", true
	)
	for path: RegExMatch in RegEx.create_from_string('"(res://[^"%]+)"').search_all(code):
		assert_true(ResourceLoader.exists(path.get_string(1)), path.get_string(1) + " exists")


## The dev mode moves user://. A path the game worked out earlier would still lead to real saves.
func test_the_game_reaches_its_saves_through_user() -> void:
	var fixed: RegEx = RegEx.create_from_string(
		"get_user_data_dir\\(|get_data_dir\\(|globalize_path\\(\\s*[\"']user:"
	)
	var found: PackedStringArray = []
	for path: String in _game_files("res://"):
		if fixed.search(FileAccess.get_file_as_string(path)):
			found.append(path)
	assert_eq(found, PackedStringArray(), "open saves as user://…, or the dev mode can't move them")


## Godot freezes a number read through a constant, so tuning it would change nothing, silently.
func test_no_tuned_number_is_held_in_a_constant() -> void:
	var dev: Node = autofree((load(DEV_MODE) as GDScript).new())
	dev.add_lines()
	var frozen: PackedStringArray = []
	for entry: Dictionary in dev.tuned:
		var path: String = entry.target.resource_path
		var uid: String = ResourceUID.id_to_text(ResourceLoader.get_resource_uid(path))
		var constant: RegEx = RegEx.create_from_string(
			"(?m)^\\s*const\\b.*load\\(\\s*[\"'](%s|%s)[\"']" % [path, uid]
		)
		for file: String in _game_files("res://"):
			if constant.search(FileAccess.get_file_as_string(file)):
				frozen.append("%s holds %s in a constant" % [file, path])
	assert_eq(frozen, PackedStringArray(), "hold it in a variable, so the dev mode can tune it")


func test_the_real_saves_are_never_written() -> void:
	var before: Array = Array(USER_DIR_SETTINGS).map(ProjectSettings.get_setting)
	DirAccess.make_dir_absolute(SAVE_FOLDER)
	_write("real")
	var dev: Node = autofree((load(DEV_MODE) as GDScript).new())
	assert_true(dev.turn_on(), "the saves were copied")
	var copied: String = FileAccess.get_file_as_string(SAVE)
	_write("changed in the dev mode")
	for index: int in USER_DIR_SETTINGS.size():
		ProjectSettings.set_setting(USER_DIR_SETTINGS[index], before[index])
	assert_eq(copied, "real", "the dev mode starts from a copy of the real save")
	assert_eq(FileAccess.get_file_as_string(SAVE), "real", "the real save is as it was")
	DirAccess.remove_absolute(SAVE)
	DirAccess.remove_absolute(SAVE_FOLDER)


func test_the_game_never_refers_to_the_tools() -> void:
	var names: Array[String] = ["res://tools/"]
	var started: ConfigFile = ConfigFile.new()
	assert_eq(started.load("res://override.cfg"), OK, "override.cfg starts the dev mode")
	for autoload: String in started.get_section_keys("autoload_prepend"):
		names.append(autoload)
	for script: Dictionary in ProjectSettings.get_global_class_list():
		if (script.path as String).begins_with("res://tools/"):
			names.append(script["class"])
	var found: PackedStringArray = []
	for path: String in _game_files("res://"):
		var text: String = FileAccess.get_file_as_string(path)
		for tool_name: String in names:
			if tool_name in text:
				found.append("%s refers to %s" % [path, tool_name])
	assert_eq(found, PackedStringArray(), "an exported game doesn't have tools/, so these break it")


func _write(text: String) -> void:
	var file: FileAccess = FileAccess.open(SAVE, FileAccess.WRITE)
	file.store_string(text)
	file.close()


func _game_files(folder: String) -> PackedStringArray:
	var files: PackedStringArray = []
	for file: String in DirAccess.get_files_at(folder):
		if file.get_extension() in ["gd", "tscn", "tres"] or file == "project.godot":
			files.append(folder.path_join(file))
	for inner: String in DirAccess.get_directories_at(folder):
		if not inner.begins_with(".") and not (folder == "res://" and inner in NOT_THE_GAME):
			files.append_array(_game_files(folder.path_join(inner)))
	return files
