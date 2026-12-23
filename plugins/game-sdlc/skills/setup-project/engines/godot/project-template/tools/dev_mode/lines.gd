extends RefCounted

## What this game's dev mode offers. Each feature adds the lines that let the owner try it, and
## takes out the ones that no longer do anything:
##
##   dev.jump("Second level", func() -> void: dev.open_scene("res://levels/second.tscn"))
##   dev.change("Full health", func() -> void: player().heal(player().max_health))
##   dev.switch_line("Take no damage", func(on: bool) -> void: player().invulnerable = on)
##   dev.tune("How high you jump", load("res://data/player.tres"), &"jump_height", 40, 200)
##
## Call the functions the game itself uses: a shortcut around them makes bugs that aren't real.
## Look nodes up inside the function, since a jump replaces the scene. A tuned number lives in a
## Resource file the game reads while it plays, held in a variable: Godot freezes a number read
## through a constant. Name a line for what the player notices.
##
## The dev mode copies the saves. What the game sends elsewhere (achievements, online scores, cloud
## saves) it can't: when the game gets one, switch it off here before anything else can use it:
##
##   dev.turned_on.connect(func() -> void: Scores.offline = true)


func add_to(dev: Node) -> void:
	dev.jump("Start of the game", func() -> void: dev.open_scene(dev.main_scene()))
