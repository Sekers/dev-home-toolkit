# 0097: uv for the development environment

**Built:** yes, except: `required-version`, which waits until uv is updated on one of the
developer's PCs.

**Decision:** uv makes the development environment, `development/.venv`, and keeps it in step,
from `development/pyproject.toml` and the lock file `development/uv.lock` beside it
([0015: Test framework](0015-test-framework.md)). End users never need uv: the scripts use only
Python's standard library.

- **Python:** uv uses a Python already installed on the PC, the one end users run, never one of
  its own, and never downloads one: `python-preference = "only-system"` and
  `python-downloads = "never"`.
- **Where the settings live:** in `[tool.uv]` of `development/pyproject.toml`, beside
  `package = false`, not in each PC's `uv.toml`.
- **uv itself:** stable releases only, with `required-version = ">=0.12.23"`, the latest stable
  when it was decided, as the minimum and no upper limit. It's installed by Astral's script from
  the versioned address (`https://astral.sh/uv/<version>/install.ps1`), and updated with
  `uv self update <exact version>`.
- **Packages:** from PyPI only, with nothing added to the settings, since `uv.lock` records PyPI
  and a hash for every file, and uv's default for pre-releases (`if-necessary`). The stable-only
  rule covers uv itself, not the packages.

uv came in with `5728df6`. The developer kept it, and decided these settings on 2026-10-07.

**Why:**

- One lock file, with a hash for every file, for every operating system.
- The environment is made and kept in step with no hand steps.
- The Python end users run stays untouched. After a rebuild on both of the developer's PCs,
  `.venv/pyvenv.cfg`'s `home` was the Python install manager's runtime, not anything of uv's.
- The settings live in the repo, so every developer gets the same ones with nothing to set by
  hand.
- Astral's versioned install script and `uv self update` work the same on Windows, macOS, and
  Linux.
- Checked on 2026-10-07: uv's settings reference (every setting here can go in `[tool.uv]`), and
  uv 0.12.0's release notes (no breaking change affects this repo).

**Costs:** one more company's program, as ruff is Astral's too; defaults that download and prefer
uv's own Python and register it in Windows' Python list, which the settings above stop; and files
outside the repo, in `~/.local/bin` and uv's cache.

**Options set aside:**

- pip and venv: `pip lock` is experimental and covers one operating system (pip 26.2.1's docs),
  so there's no hashed lock for every one.
- pip-tools: a requirements file for each operating system.
- PDM or Poetry: also programs from outside the project, for nothing gained.
- Pointing uv at `internal/.python/python.exe`: the installed Python that uv finds by itself is
  simpler.
- Installing uv with winget (`astral-sh.uv`): its hash check only guards against a release file
  swapped after a community bot recorded its hash, it disables `uv self update`, and it adds a
  `PATH` entry for each app on a PC without Developer Mode.

**Look again if:** pip's lock files leave experimental and cover more than one operating system,
or Astral's terms for uv change.
