# AGENTS.md

## Project layout

- `app/main.py` is the entry point for the Python 3.12 and PySide6 application.
- `app/ui/` contains windows and widgets.
- `app/generation/` handles quest generation.
- `app/config/` contains settings and constants.

## Running and checking the project

- Run commands from the repository root.
- Run `uv sync` if the project environment has not been set up.
- Launch the application with `uv run python app/main.py`.
- After changing Python code, run `uv run ruff check`,
  `uv run ruff format --check`, and `uv run ty check`.
- When changing dependencies, update `uv.lock` and run `uv lock --check`.
- Testing text generation requires a configured Ollama instance or API.
  Testing icon generation requires ComfyUI. If a required service is
  unavailable, report which scenario you could not verify.
- For headless Qt checks, set `QT_QPA_PLATFORM=offscreen`. Use temporary
  application data for checks that write files.

## Python formatting

- Do not write docstrings for Python modules, classes, functions, or methods.
- Use one blank line between distinct logical steps within a function or
  method. Separate setup from the checks that follow and consecutive guard
  clauses from each other. Keep statements that implement the same step together.

## Configuration

- When changing the application configuration format, do not add migration code
  for existing configuration files.

## Qt translations and resources

- Use `ui(...)` for translatable interface strings and `err(...)` for
  translatable errors.
- After changing translatable strings or moving files that contain them, run
  `uv run python scripts/generate_translation.py` and review the changes in
  `app/resources/translations/`. If you edit any `.ts` files, rerun the
  command to rebuild the `.qm` files.
- After changing resources or rebuilding `.qm` files, run
  `uv run python scripts/generate_resources.py` to regenerate
  `app/resources/main.qrc` and `app/resources/rc_main.py`.

## Commit title

- Write commit titles as entries for `CHANGELOG.md`.
- In `fix` commit titles, state the bug or incorrect behavior that was fixed.
- At the end of each session that changes code, include one suggested commit
  title in the final response that summarizes all changes made across the
  current thread. Review the repository's recent commits and match the style
  of titles for similar changes.
