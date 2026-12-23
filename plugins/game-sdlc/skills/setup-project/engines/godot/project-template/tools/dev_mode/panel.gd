extends CanvasLayer

## Draws the dev mode's lines, plain on purpose: it's a tool, and must never look like the game.
## Its buttons don't take focus, so the keys and the gamepad keep playing the game.

const KEY: Key = KEY_F1
const SPEEDS: Array[float] = [0.25, 0.5, 1.0, 2.0, 5.0]
const TIMING_SECONDS: float = 0.5

var dev: Node

var _panel: PanelContainer
var _column: VBoxContainer
var _badge: Label
var _timing: Label
var _message: Label
var _why: LineEdit
var _sliders: Array[Range] = []
var _elapsed: float = 0.0
var _frames: int = 0
var _slowest: float = 0.0
var _last_tick: int = 0
var _mouse_mode: Input.MouseMode = Input.MOUSE_MODE_VISIBLE


func _ready() -> void:
	layer = 128
	var height: float = get_viewport().get_visible_rect().size.y
	var theme: Theme = _own_theme(maxi(8, roundi(height / 48.0)))
	_badge = Label.new()
	_badge.theme = theme
	_badge.text = "DEV MODE ON: this run plays on a copy of your saves"
	_badge.add_theme_color_override("font_color", Color.YELLOW)
	_badge.add_theme_color_override("font_outline_color", Color.BLACK)
	_badge.add_theme_constant_override("outline_size", 4)
	_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_badge.visible = dev.is_on
	add_child(_badge)
	dev.turned_on.connect(_badge.show)

	_panel = PanelContainer.new()
	_panel.theme = theme
	_panel.anchor_left = 0.6
	_panel.anchor_right = 1.0
	_panel.anchor_bottom = 1.0
	_panel.hide()
	add_child(_panel)
	var scroll: ScrollContainer = ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_panel.add_child(scroll)
	_column = VBoxContainer.new()
	_column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_column)
	_fill()


func _input(event: InputEvent) -> void:
	var key: InputEventKey = event as InputEventKey
	if key == null or not key.pressed or key.echo or key.keycode != KEY:
		return
	get_viewport().set_input_as_handled()
	_panel.visible = not _panel.visible
	if _panel.visible:
		_mouse_mode = Input.mouse_mode
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		_show_values()
	else:
		_why.release_focus()
		Input.mouse_mode = _mouse_mode


## Measured on the clock, since the game's own delta follows the speed.
func _process(_delta: float) -> void:
	var now: int = Time.get_ticks_usec()
	var frame: float = (now - _last_tick) / 1000000.0
	_last_tick = now
	if not _panel.visible:
		return
	_elapsed += frame
	_frames += 1
	_slowest = maxf(_slowest, frame)
	if _elapsed < TIMING_SECONDS:
		return
	_timing.text = (
		"%d frames a second, slowest %.1f ms" % [roundi(_frames / _elapsed), _slowest * 1000.0]
	)
	_elapsed = 0.0
	_frames = 0
	_slowest = 0.0


func _fill() -> void:
	_text("Dev mode (F1 closes it)")
	_timing = _text("")
	_heading("Jump")
	for line: String in dev.jumps:
		_button(_column, line, _use.bind(line))
	if not dev.changes.is_empty() or not dev.switches.is_empty():
		_heading("Change")
	for line: String in dev.changes:
		_button(_column, line, _use.bind(line))
	for line: String in dev.switches:
		var box: CheckButton = CheckButton.new()
		box.text = line
		box.focus_mode = Control.FOCUS_NONE
		box.toggled.connect(func(on: bool) -> void: dev.use(line, on))
		_column.add_child(box)
	_heading("Speed")
	var speeds: HFlowContainer = HFlowContainer.new()
	_column.add_child(speeds)
	for speed: float in SPEEDS:
		_button(speeds, "x" + str(speed).trim_suffix(".0"), dev.set_speed.bind(speed))
	_why = LineEdit.new()
	if dev.tuned.is_empty():
		add_child(_why)
		_why.hide()
		return
	_heading("Tune")
	for entry: Dictionary in dev.tuned:
		_tuner(entry)
	_why.placeholder_text = "What were you after?"
	_why.focus_mode = Control.FOCUS_CLICK
	_column.add_child(_why)
	_button(_column, "Save these numbers", _save)
	_button(_column, "Use the numbers saved earlier", _change_all.bind(dev.use_saved_tuning))
	_button(_column, "Back to the defaults", _change_all.bind(dev.reset_tuned))
	_message = _text("")


func _tuner(entry: Dictionary) -> void:
	var label: Label = _text("")
	var slider: HSlider = HSlider.new()
	slider.focus_mode = Control.FOCUS_NONE
	slider.min_value = entry.from
	slider.max_value = entry.to
	slider.step = 1.0 if entry.was is int else (entry.to - entry.from) / 200.0
	slider.allow_greater = true
	slider.allow_lesser = true
	slider.set_meta("entry", entry)
	slider.set_meta("label", label)
	# A drag is the only thing that writes a number: showing one rounds it to the slider's step.
	slider.value_changed.connect(
		func(value: float) -> void:
			dev.set_tuned(entry, value)
			_name_value(slider)
	)
	_column.add_child(slider)
	_sliders.append(slider)


func _show_values() -> void:
	for slider: Range in _sliders:
		var entry: Dictionary = slider.get_meta("entry")
		slider.set_value_no_signal(entry.target.get(entry.property))
		_name_value(slider)


func _name_value(slider: Range) -> void:
	var entry: Dictionary = slider.get_meta("entry")
	var now: Variant = entry.target.get(entry.property)
	var text: String = "%s: %s" % [entry.name, _short(now)]
	if now != entry.was:
		text += " (was %s)" % _short(entry.was)
	(slider.get_meta("label") as Label).text = text


func _short(value: Variant) -> String:
	return str(value) if value is int else String.num(value, 3)


func _use(line: String) -> void:
	dev.use(line)


func _save() -> void:
	_message.text = dev.save_tuned(_why.text)
	_why.release_focus()


func _change_all(action: Callable) -> void:
	action.call()
	_show_values()


func _heading(text: String) -> void:
	_column.add_child(HSeparator.new())
	_text(text).add_theme_color_override("font_color", Color.YELLOW)


func _text(text: String) -> Label:
	var label: Label = Label.new()
	label.text = text
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_column.add_child(label)
	return label


func _button(parent: Control, text: String, action: Callable) -> void:
	var button: Button = Button.new()
	button.text = text
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(action)
	parent.add_child(button)


## Godot's own plain theme, so the game's fonts and styles never make the panel unreadable.
func _own_theme(font_size: int) -> Theme:
	var theme: Theme = Theme.new()
	theme.merge_with(ThemeDB.get_default_theme())
	for type: String in ["Label", "Button", "CheckButton", "LineEdit"]:
		theme.set_font("font", type, ThemeDB.fallback_font)
		theme.set_font_size("font_size", type, font_size)
	return theme
