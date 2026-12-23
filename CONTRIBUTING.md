# Contributing

Thanks for wanting to help. Issues and pull requests are welcome: bug reports from real runs are the
most useful thing you can send.

## Reporting a problem

Open an issue with what you ran (which skill, which mode), what happened, and what you expected. A
transcript excerpt or a screenshot helps a lot. For anything security-related, see
[SECURITY.md](SECURITY.md) instead.

## Pull requests

- Keep each pull request to one change, and say why in its description.
- A skill's name is an instruction that says what it does: `lock-the-look`, `design-ui`, `playtest`. Not the document
  it makes (`gdd`), a thing (`style-catalog`) or an "-ing" word (`issue-tracking`). Leave out "game": every skill here
  is for games. Some tools drop a skill whose plain name another pack already uses, so avoid one a popular pack has,
  like `prototype`. When one is renamed, its description says which name it replaces, so older projects still find it.
  The names that don't follow this yet are being changed one at a time.
- Write skills in plain, direct English. Constrain mechanisms, never creative taste.
- Run the checks before opening it. CI runs the same three:

  ```bash
  python scripts/check_package.py
  python -m unittest discover -s scripts/tests
  python scripts/test_template.py
  ```

- Don't bump versions or edit `CHANGELOG.md`. That happens when a release is cut.

`main` is protected: every change goes through a pull request, CI must pass, and the maintainer
reviews and merges.

## The style catalog

Whole entries live in [their own repository](https://github.com/amramos/game-sdlc-styles), which publishes the site.
The plugin ships only what an agent needs to choose a look and try it, and gets it from there. The scripts are in
`plugins/amramos-game-skills/skills/browse-styles/scripts/`. After changing an entry:

1. `build_gallery.py <site folder>` rebuilds the gallery page. `embed_images.py` packs a demo's images, because Chrome
   blocks textures loaded from neighbouring files.
2. `check_entries.py <site folder>` checks fields, files, word budgets, frames and that demo pages are safe. The site's
   CI runs it, pinned to a release.
3. `export_plugin.py <site folder>` rewrites the plugin's `styles/` and checks it. Open a pull request here with that.

An entry lists `godot` only with a Godot render compared with its web frame. When the web frame changes, the check
fails until the port is rendered and compared again. Rebuild it from the entry's `godot-port/`.

## Versions

The plugin's version is `MAJOR.MINOR.PATCH`. A release bumps it, because auto-update only
delivers a change that comes with a new version. How to cut one is in the README.

- **Patch** (0.7.0 → 0.7.1): existing behavior now does what it already promised. A skill misread,
  a run that stopped when it shouldn't, a wrong default, a check that refused what it should allow.
  Nothing new to learn, and nothing an existing project has to change by hand.
- **Minor** (0.6 → 0.7): something new, or a change to what a skill produces or asks. A new skill,
  new steps or sections, a new template file. Also any change an existing project has to adopt by
  hand, since project files don't auto-update.
- **Major** (0 → 1): 1.0 marks the skills' contracts as stable: skill names, the markers the hooks
  read, and the files a project is set up with. After that, a major bump means one of those breaks.
  Until then, a breaking change is a minor bump, called out in the changelog.

When a change sits between two, take the higher one.
