# Godot

Everything here is tested on Godot 4.7.1 with GUT 9.7.1.

## 1. Find what's installed

```bash
python <skill>/engines/godot/find_installed.py --near <where the owner's games are> <the new project's folder>
```

It lists each Godot on this machine and whether its export templates are there, the copies of GUT in the
owner's other projects, and gdtoolkit. **Use what it finds.** They are large downloads,
and a second copy only makes it unclear which one the project uses.

- **Godot:** the newest stable version listed that has its export templates, from 4.6 up: the dev mode needs a
  setting that came with it. If GitHub has a newer release, say
  so in one line of the approval list and stay on the installed one.
- **GUT:** check in its README that the newest listed is for that Godot, then copy its folder to
  `addons/gut/`, leaving out its `*.import` files. Each project needs its own copy, since GUT runs from
  inside the project.
- **Nothing found:** it goes in the approval list as a download, with its size, and the line asks them to say
  so if they have it somewhere else: Godot and its templates from `github.com/godotengine/godot-builds`
  (`gh release view <version>-stable -R godotengine/godot-builds --json assets`; the templates are over
  1 GB), GUT from `github.com/bitwes/Gut` in the version its README pairs with that Godot, and gdtoolkit
  with `pip install "gdtoolkit==4.*"`. Templates go into the folder the script names.

## 2. Choose from the game

| Choice | How to pick |
|---|---|
| Renderer | `gl_compatibility` for anything with a web build, and for most 2D; `forward_plus` for desktop 3D that needs its lighting; `mobile` for phones |
| Display, pixel art | the style guide's canvas (640×360 if it has none), `viewport` stretch, `keep` aspect, `integer` scale, texture filter `0` (nearest) |
| Display, anything else, or no look yet | 1920×1080, `canvas_items` stretch, `expand` aspect, `fractional` scale, texture filter `1` (linear). The style guide wins where it says otherwise, such as no smoothing |
| Presets | Windows, Linux and Web come ready. Remove those the GDD doesn't ship, except Linux, because the release workflow has to start a build: when the game doesn't ship there, name it `Linux (test only)` and put `build/test-only/linux/` in its `export_path`, so it's never uploaded. macOS needs signing, so it's added in the editor when it's wanted |

## 3. Create

Values for `instantiate.py --engine godot`, besides the shared ones:

- `GODOT_VERSION` (`4.7.1`), `GODOT_FEATURE` (`4.7`), `RENDERING_METHOD`, and `RENDERER_FEATURE`
  (`GL Compatibility`, `Forward Plus` or `Mobile`);
- `WIDTH`, `HEIGHT`, `STRETCH_MODE`, `STRETCH_ASPECT`, `SCALE_MODE`, `TEXTURE_FILTER`;
- `PROJECT_SLUG` (`snake_case`, for file names) and `INPUT_RULE`: the devices, then what follows from them.
  With a gamepad: "mouse, keyboard and gamepad. Anything clickable also takes focus and answers `ui_accept`
  through the function its click calls."

Then copy GUT in, and write Godot's full path, with forward slashes, to `.agents/local/godot`. The hooks and
tools read it there, so nobody's `PATH` or settings change.

Put an empty `.gdignore` in `docs/prototype/` and `docs/art/`, or Godot imports what's in them.

## 4. Prove it

`godot` stands for the path in `.agents/local/godot`.

```bash
godot --headless --import      # twice: by the second no ERROR is left ("invalid UID" warnings from addons/gut are GUT's own)
godot --headless -s addons/gut/gut_cmdln.gd -gexit                  # 11 tests in 4 scripts
python -m gdtoolkit.formatter --check scenes tests tools            # and gdtoolkit.linter, on the same
python tools/windowed_run.py godot --path . -s res://tools/capture/capture.gd -- --scene=res://scenes/main.tscn --dev-jump="Start of the game"
python tools/ci/export_all.py --out build                           # fails if the dev mode is in a build
bash tools/ci/export_smoke_test.sh build/windows                    # on Linux, no folder: starts, no errors
```

- **Look at `captures/main.png`:** the title, in the middle, with the dev mode's yellow line in the corner.
  That shows the dev mode runs here; `export_all.py` shows players don't get it. With no display, say it
  couldn't be captured.
- **Nothing opened on the screen** in any of these. The capture ran on a hidden desktop.
- **"No export template found"** is a missing download, not a wrong preset.
- **Nothing here that this machine can start,** such as a web game set up on Windows: serve `build/web` with
  `python -m http.server` and open it in a browser. It starts, with no errors.
- Delete `build/` and `captures/` afterwards.

`tests/unit/dev_mode_test.gd` proves the dev mode's other promise, that the real saves are never written.

## What setup leaves in the project

| Needed for | Where |
|---|---|
| Checking an edit, protected and generated paths | `.agents/hooks/engine.py` |
| The tests CI runs | `.github/actions/setup-engine/`, and the engine's steps in `ci.yml` |
| Exporting, and proving a build starts | `tools/ci/export_all.py`, `tools/ci/export_smoke_test.sh` |
| Reading the game's version, and setting it for a release | `tools/ci/version.py` |
| Drawing without a window on the owner's screen | `tools/windowed_run.py`, `tools/hidden_desktop.py`, and `command_reason` in `.agents/hooks/engine.py` |
| A screenshot at the game's own resolution | `tools/capture/`, through `tools/windowed_run.py` |
| The dev mode | `tools/dev_mode/`, started by `override.cfg` |
| What fails silently | `docs/traps.md`, and `docs/godot-compatibility.md` for drawing in the Compatibility renderer |
