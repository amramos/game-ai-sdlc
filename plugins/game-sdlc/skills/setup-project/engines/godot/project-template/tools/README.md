# tools/

For making the game, **never in it**: the export presets leave this folder out, and game code never
refers to it.

- `dev_mode/` — F1 in a game run from this folder. `lines.gd` holds what it offers. The same lines work
  from the command line, for a proof that starts at the right part:

  ```bash
  python tools/windowed_run.py godot --path . -s res://tools/capture/capture.gd -- \
      --scene=res://scenes/main.tscn --dev-jump="Start of the game" --name=start
  ```

  Also `--dev-change="<line>"` (as many as needed), `--dev-speed=2` and `--dev-seed=7`. A line that
  doesn't exist stops the run and lists the ones that do. Everything runs on a copy of the saves.
- `ci/export_all.py` — exports every preset into `build/<channel>/`, and fails if the dev mode is in one.
- `ci/export_smoke_test.sh <folder>` — starts an exported Windows or Linux build and fails on any error, or if
  there is no build to start. The release workflow runs it on the Linux build, which `build/test-only/` holds
  when the game does not ship there.
- `windowed_run.py` — for every run that has to draw. On Windows the game runs on a **hidden desktop**
  (`hidden_desktop.py`): drawn by the graphics card, silent, and never on the owner's screen. `--show`, right
  after `windowed_run.py`, puts it on the screen with its sound, for when the owner asked. macOS and Linux have
  no hidden desktop, so the window does show there: say so before a long run.
  - One run at a time. It waits up to `--timeout` seconds (default 600) for the one before, and exits with the
    command's code, or 75 if the wait ran out.
  - `godot` means the project's Godot (`GODOT_BIN`, then `.agents/local/godot`, then `PATH`). For an exported
    build, give its path.
  - Tests, imports and exports are `--headless` and don't need it. A hook refuses a Godot command that would
    open a window any other way.
- `capture/` — a screenshot of one scene at the project's native resolution, for judging a screen
  by eye (`design-ui` skill). It has to draw, so it runs through `windowed_run.py`:

  ```bash
  python tools/windowed_run.py godot --path . -s res://tools/capture/capture.gd -- \
      --scene=res://scenes/main.tscn
  ```

  It writes four PNGs to `captures/` (git-ignored): `main.png` at 1:1, the one to judge;
  `main_x3.png`, enlarged without smoothing, for reading detail; `main_grey.png` and
  `main_blur.png`, which must still show the key objects and their roles. Options:
  `--state=res://<path>.gd` (a script extending `CaptureState` that sets the scene up first: the
  longest text, the most items), `--out=<folder>`, `--name=<file name>`, `--frames=<n>` (frames to
  wait before the shot, default 10).
