## Godot

Godot {{GODOT_VERSION}} for {{PLATFORMS}}, in GDScript. **It is already installed, and so is GUT:** Godot's
path is in `.agents/local/godot` and GUT is in `addons/gut/`. Never download or install either again.

- **Typed code,** since the check after each edit finds a wrong name or call only in typed code.
- **Text scenes and resources,** `.tscn` and `.tres`. Godot manages every `uid`.
- **Input:** {{INPUT_RULE}}
- **Numbers that decide how something feels live in `Resource` files (`.tres`),** where the dev mode can
  tune them. Hold them in a `var`: Godot freezes a number read through a `const`. Randomness comes from
  Godot's global generator or one seeded from it, so it can be repeated.
- **Text takes its look from a type role** in `assets/themes/ui_theme.tres`, never a font or size of its
  own. A screen with written text adds its longest to `tests/unit/text_fit_test.gd`.
- **Saves are opened as `user://…` each time,** never through a path worked out earlier, so the dev mode
  can move them to a copy.
- **The dev mode (F1) grows with the game:** a feature adds its lines to `tools/dev_mode/lines.gd`. The
  game never refers to anything in `tools/`, which players don't get.
- **Game logic gets a GUT test,** and one that uses chance fixes the seed.
- **The owner is using the screen.** Tests, imports and exports are `--headless`. What must draw goes through
  `python tools/windowed_run.py godot …`, which hides the window; `--show` is for when the owner asked to see it.

```bash
godot --headless --import                             # after a new class_name, scene edit or asset
godot --headless -s addons/gut/gut_cmdln.gd -gexit    # every test
python tools/ci/export_all.py --out build             # every export; fails if the dev mode is in one
```

Screenshots, and starting the game at a part with the dev mode: `tools/README.md`.
