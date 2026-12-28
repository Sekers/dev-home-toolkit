# 0016: The root

**Built:** yes, except: `internal/.last-written/` ([0100: Kind first](0100-kind-first.md)).

**Decision:** the root holds only what must be there, the scripts end users run by hand, and
`development/`, everything for working on dev-home-toolkit. This page lists them, below, and
AGENTS.md has the rule to ask before adding anything there. Machinery nobody runs directly lives
under `internal/`: what setup can rebuild or do without in `internal/.generated/`; its copy of
what it last wrote into each file it owns in the agents' folders and in dev-home, in
`internal/.last-written/`; the Python link in `internal/.python/`; and the scripts' code in
`internal/shared/` ([0100: Kind first](0100-kind-first.md)).
`development/` holds the development tools' settings, the tests, the development tasks, such as
the one that runs the checks a change needs, and what they write: `.venv`, caches, and the test
sandboxes. Changed on 2026-10-21, 2026-10-22, 2026-12-01, 2026-12-02, 2026-12-17, and 2026-12-19.

**Why each item stays:**

- `.gitattributes` and `.gitignore`: git applies them to the whole repo only from the root.
- `.markdownlint.jsonc`: markdownlint looks for its rules in a Markdown file's folder and the
  folders above it, so only the root covers every Markdown file, for every program that runs it
  ([why](0082-markdownlints-rules.md)).
- `.vscode/`: VS Code reads a folder's workspace settings only from there. Its `settings.json`
  points VS Code at the development tools' environment
  ([why](0078-vs-code-settings.md)).
- `AGENTS.md` and `CLAUDE.md`: Codex and Claude Code read them from the root.
- `CHANGELOG.md`: Keep a Changelog names it so and puts it in the root, where people and programs
  look for one.
- `LICENSE`: GitHub's docs put it in the root.
- `README.md`: GitHub's front page, and where people look first. GitHub would also show one from
  `docs/` or `.github/`, so this one is convention.
- `setup.py`, `sync.py`, and `update.py`: people run them by hand. They're short entry points
  that load their code from `internal/shared/`. Python writes a `__pycache__` folder beside any
  file another script loads, and `prepare.py` loads the sync's code into its own process, so
  that code in the root would put that folder there. People run them as `py <path>\sync.py`,
  since the Python install manager's
  `py` is an app execution alias in `%LocalAppData%\Microsoft\WindowsApps`, which Windows puts
  on every Windows account's PATH by default (aliases arrived in Windows 10 version 1709), and
  as `python3` on macOS and Linux. An entry point checks the Python version before anything
  else, so an older Python gets a message instead of a syntax error.
- `templates/`: the repo's main content: only what setup fills in and then writes or links
  ([0100: Kind first](0100-kind-first.md)).
- `internal/`: machinery nobody runs directly, kept out of the root.
- `development/`: everything only developers use, and run (see below).
- `docs/`: GitHub Pages, without a build workflow, publishes only from the root or `docs/`.
- `local-settings.json`: setup adds it on each PC, and people edit it by hand to change a setting.
  Beside it goes a dated backup each time `--configure` changes it or setup sets aside a file in
  an older layout, such as `local-settings.json.bak-YYYYMMDD-HHMMSS`. Git ignores both.

**Why the list is here, not in AGENTS.md:** AGENTS.md keeps only the rule to ask before adding
anything to the root, so its "The two repos" section holds only what tells the two repos apart.

**Why `.generated/` moved, though every PC's links pointed into it:** that was only a reason
about the cost of moving, and on its merits the folder is machinery nobody runs or edits. It
moved in the same update as phase 1's other changes to it, so each PC goes through one
transition. On a PC set up before, the old folder is deleted by hand; setup then replaces the
links into it, as it does any link whose target is gone.

**Why `development/`, in the root, with the tests in it:** from 2026-10-21 to 2026-12-01 it was
`internal/development/`, the one part of `internal/` that people work in and run the development
tools from, so `internal/` meant two things: machinery nobody runs directly, and everything else
kept out of the root. In the root, each audience has its own place: the root's own files for end
users, `development/` for developers, and `internal/` for machinery (the developer, 2026-12-01).
VS Code's Python Environments extension, when it's on, looks for an environment one folder down
(`*/.venv`, [0078: VS Code settings](0078-vs-code-settings.md)), which finds `development/.venv`
on any OS, but not `internal/development/.venv`. Ruff finds its settings by looking in a file's
folder and the ones above it, so tests under the settings get them with no flag, in the editor
too. "development" matches `docs/development/`; `dev/` or `dev-tools/` would read like "dev-home"
or "dev-home-tools", the product's name then.

**What it costs:** a folder in the root that end users see and never need, and development
commands that name it (`uv run --directory development ...`). On each PC that had
`internal/development/`, the folders git ignores there, `.venv`, the caches, and `.test-sandbox`,
are deleted by hand once, since each test sandbox copies everything in the repo's folder that it
doesn't leave out by name.
Ruff has to be given its settings for the skill scripts, which aren't under them, and an editor's
ruff extension and test panel won't find them for those files without settings of its own. The
usual fix for the editor is a `.vscode/settings.json`, which holds VS Code's Python setting
([0078: VS Code settings](0078-vs-code-settings.md)) and no settings yet for the ruff extension or
the test panel.

**Options set aside:**

- `pyproject.toml` and `uv.lock` in the root, where Python projects usually keep them: the
  development tools would find them without flags, but the two files, and what the development
  tools write, would add seven entries to the root, and dev-home-toolkit isn't a package.
- The whole of sync's and update's code in the root, with `prepare.py` loading it without
  writing a cache: it would be compiled again on every skill command, and the code they share
  would still need a folder elsewhere.
- `prepare.py` starting `sync.py` as a process of its own: one more Python start, about 0.03 to
  0.1 s, on every skill command.
- The Python code in a folder of its own, such as `internal/lib/`, with `internal/shared/` left
  to setup's PowerShell files until phase 3: two folders doing one job until then.
- The whole of setup's code in the root: setup runs inside the sync's process too, so the same
  `__pycache__` reason applies.
- The tests staying in `internal/tests/`: ruff wouldn't find its settings for them.
- Development in `internal/development/`, as from 2026-10-21 to 2026-12-01: one folder fewer in
  the root, but `internal/` then held what people run, and an environment VS Code's search
  doesn't reach.
- Development commands in the root, such as a task file or a `scripts/` folder, as pip, FastAPI,
  and uv do: the root's commands are for end users (the developer, 2026-12-01).

**Look again if:** dev-home-toolkit becomes a Python package, or a `--configure` switch means
nobody edits `local-settings.json` by hand.
