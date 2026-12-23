# Traps

What fails here **without saying so**: the run stays green, or the error names something else. Read it
before working in the editor, the tests or an export. Add a trap when one costs real time, and take out
one that a new version fixed. Advice and design rules don't belong here.

## Tests

- **A test file that doesn't load is skipped, and the run stays green.** One renamed function is enough.
  Compare the number of scripts and tests with `docs/current-status.md` whenever either moves.
- **`-gtest=res://…` still runs everything,** because `.gutconfig.json` names the whole folder. To run one
  file: `-gconfig= -gtest=res://tests/unit/<name>_test.gd`. `-gselect` matches part of a name, and a list
  of names selects nothing.
- **The parse check passes a script that uses a function or variable that's gone from another class.**
  Only running that code shows it.

## Editor and import

- **Saving a scene can delete nodes added inside an instanced scene.** Godot keeps them only when the
  `.tscn` ends with an `[editable path="…"]` line for that instance. Look at `git diff` after an editor
  session, and restore a scene that lost nodes instead of adding them again.
- **A new `class_name` isn't known until `godot --headless --import`.** Until then unrelated scripts fail
  with "Nonexistent function 'new' in base 'GDScript'".
- **A fresh clone can fail with "invalid UID".** An asset's uid lives in its `.import` file, which git
  ignores, so a new import can draw another one. Copy the `uid=` from a checkout that works into the
  local `.import` file. After moving an asset, delete the old `uid=` from what refers to it.
- **Godot imports every `.csv` as a translation.** Keep data in another format.

## Drawing

- **Colours, lights, fog, blending and textures come out wrong in the Compatibility renderer,** with no error.
  Before a shader, a light or a blended effect in it: [godot-compatibility.md](godot-compatibility.md).

## Playing and exporting

- **A number read through a constant is frozen.** After `const NUMBERS = preload("….tres")`,
  `NUMBERS.speed` is fixed when the script compiles, so the dev mode can't tune it and nothing says so.
  Hold the resource in a variable.
- **`ui_accept` has no gamepad button** (checked on Godot 4.7.1): menus work with keys and mouse and do
  nothing on a pad until one is added in the Input Map.
- **An export leaves out files Godot has no type for,** such as `.txt`, though the game reads them fine
  from the editor. Name them in each preset's `include_filter`, or use `.json` or `.tres`. Start the
  exported build, not only the project.
