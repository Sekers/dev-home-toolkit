# Testing

How the tests work, and the rules for writing them. AGENTS.md says how to pick the checks to run
before proposing a commit, and points here; its rules apply too.

- uv installs the development tools pinned in `development/pyproject.toml` and
  `uv.lock`, for development only: people who use dev-home-toolkit never need them. They run from
  that folder, so their settings, `.venv`, and caches stay in it. Ruff looks for settings
  only in each file's own folder and the ones above it, so the ruff commands name them, and
  check the whole repo from its root, skipping what git ignores. The tests check the working
  tree, uncommitted changes included, and need no network or GitHub.
- pytest is the one entry point. It runs the tests in `development/tests/`, which
  share `helpers.py`, with a worker for each core, up to four. `conftest.py` gives every
  test process the environment the scripts get in the sandbox, for the tests that run the scripts'
  code in that process, and checks after each worker's tests that nothing in the real profile
  points into a sandbox.
- `tasks.py run-checks` picks the checks a change needs from what changed since the last commit, so
  a change that can't affect most tests skips them: seconds instead of minutes. Then it runs them
  all at once. It prints the last line of each that passes, such as how many tests ran, and
  everything from one that fails.
  - Only `test_docs.py` reads `README.md` and the pages under `docs/`, and ruff and mypy check
    only Python, so a change only to those runs `test_docs.py` alone.
  - Of a skill's built copy, setup and the skill scripts act only on its frontmatter, its
    placeholders, and its text in backticks, copying the rest as it is, but for the text a
    placeholder leaves out by the answer to a preference, and the tests of setup
    and sync check only those. So a change only to the rest of skills'
    built copies, their prose, and to what they're made from, with or without the docs, runs
    `test_docs.py`, which checks their links and words, and `test_skill_scripts.py`, some of whose
    tests check sentences in them word for word, and one that each is current.
  - Anything else, even another file in a skill's folder, runs the four checks.

  Keep it that way: put any new test that reads the docs in `test_docs.py`, and any that checks a
  skill's prose in one of those two files.
- The tests never run the scripts in this folder. They copy the repo into
  `development/.test-sandbox/` (git ignores it), leaving out `development/`
  and what's set up for this PC, and run the copy, whose `local-settings.json` sets
  `testHomeDir`, so every setup run from the copy uses a scratch profile instead of the real
  one. A module's sandbox is deleted when its tests pass, and kept for a look when one fails;
  the next run that passes removes the kept ones that haven't changed for an hour
  ([why](decisions/0079-old-test-sandboxes.md)).
- Run the skills' commands word for word from the sandbox's generated skills, as `helpers.py`
  does. It starts each with the test environment's Python, by its real path, in place of
  `internal/.python/python.exe`, because a virtual environment's `python.exe` can't run through
  a junction; that also lets coverage measure the scripts. One test runs a command unchanged.
  Adding `--cov` to the pytest command reports coverage, on demand and with no minimum.
- A script that should only report, `facts.py` or the handoff skill's `issue_status.py` or
  `match_handoff.py`, runs through `tests/read_only_launcher.py` whenever `run_command` runs it,
  and the test fails at anything the script changes, or at a kind of audit event the launcher
  hasn't sorted yet, such as one a new Python version raises; the failure says how to sort it
  ([why](decisions/0050-testing-scripts-that-only-report.md)).
- Fake only what needs a person or an outside service, such as a console answer, `gh`,
  Developer Mode, or another platform; git and the file system stay real. Use `monkeypatch` and
  small typed fakes first, and `unittest.mock` only with `autospec`, where recording calls saves
  real work.
- The layout tests keep a list of what the code writes into each file another version of
  dev-home-toolkit may read: so far `local-settings.json` and `dev-home.json`, by their
  `schemaVersion`, the files setup creates in dev-home's `rules/`, and the handoff paths
  `facts.py` names, with the `project.json` beside a handoff and the handoff template's sections.
  The lists are in `tests/layout-lists/`, and `tests/layouts.py` says how they're written. Every
  script a test runs is checked afterwards: each key path it added to one of those files or a
  `project.json`, each file it created in `rules/`, and each handoff path it printed has to be on
  its list, and `layouts_checked` in `helpers.py` does the same for code a test runs in its own
  process. A test that writes one of those files during such a run, standing in for another run,
  does it inside `writing_meanwhile`, so what it writes isn't counted as the run's.
  `test_layouts.py` checks that the code still writes everything on each list, and that the check
  works. A change in what a key means, or in which files the code reads, is a layout change too,
  though the lists can't see it. Before 1.0.0, a layout change updates the current layout's list in
  place, in the same commit; from 1.0.0 it raises the file's `schemaVersion`, or the layout version
  of `rules/` or `handoffs/`, saves a list for the new layout, and adds a conversion step
  ([0068](decisions/0068-versions-and-layouts-in-dev-home.md),
  [0080](decisions/0080-compatibility-before-1-0-0.md)).
- What needs a person is tested with a fake for them: setup's questions, a yes or no to a
  settings change, and creating dev-home with a faked gh (`test_setup_questions.py`, which runs
  setup's code in the test process from the sandbox's copy). What the tests can't reach, so it
  gets checked by hand: a real console's prompts, a real clone or repo creation on GitHub,
  finding a Python through the registry, which a test profile skips, and sending a file to the
  real Recycle Bin, which the tests leave alone: a test profile's bin is its `Recycle Bin`
  folder, and a file in that folder's place stands for a bin that can't take anything. Say which
  of those a change affects.
