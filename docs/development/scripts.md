# setup.py, sync.py, and update.py

The rules for changing the scripts in the root and their code in `internal/shared/`. AGENTS.md
points here; its rules apply too.

## The internal/ folder

`internal/` is dev-home-toolkit's own machinery, which nobody runs directly:

- `internal/shared/`: the code the scripts in the root load. `setup.py`, `sync.py`, and
  `update.py` in the root are short entry points that load the module of the same name from
  here, and `prepare.py` loads the sync's from here too.
- `internal/.generated/` and `internal/.python/`: what setup makes on each PC (see
  [skills.md](skills.md)). Git ignores both.

Everything only people changing dev-home-toolkit use is in `development/`, in the root: the
development tools' settings (`pyproject.toml`, `uv.lock`), the tests, `tasks.py`, the one entry
point for development tasks
([0012: Shared skill text](decisions/0012-shared-skill-text.md)), with a module for each, such as
`run_checks.py` ([testing.md](testing.md)), and what the tests write there, such as `.venv/`,
their caches, and the tests' `.test-sandbox/` ([0016: The root](decisions/0016-the-root.md)).

## Rules for the scripts

- Python 3.12 or later, the standard library only, and ASCII only (tests check). Windows only
  for now.
- `internal/shared/` holds their code, one file per job, named for it: `setup.py`, `sync.py`, and
  `update.py`, the code of the entry points of the same name; `computer.py` (this PC's name, which
  `facts.py` copies); `git.py` (`run_git`, which retries while another git process holds a lock);
  `output.py` (`status_line`, which prints every status line in one format, and small text
  helpers); `handoffs.py` (what `sync.py` checks in a handoff before it commits one, whose reading
  of items `facts.py` copies); `projects.py` (creating, moving, and sharing handoffs, and the
  `project.json` beside each, for the skills' `place_handoff.py`, whose way of writing a folder
  `facts.py` copies: [0119: Which project a handoff belongs
  to](decisions/0119-which-project-a-handoff-belongs-to.md)); `dev_home_files.py` (the version of
  dev-home's `README.md`, `.gitignore`, and `.gitattributes`, which `dev-home-files.json` beside it
  lists: [0070: Who owns each file in dev-home](decisions/0070-who-owns-each-file-in-dev-home.md));
  `handoff_check.py` (the check of
  every handoff, for the `dev-home` skill's `check_handoffs.py`); `programs.py` (finding a program,
  running one, and running setup);
  `settings.py` (this PC's `local-settings.json`, dev-home's `dev-home.json`, the settings
  `setting-definitions.json` beside it declares, what skills declare in their
  `dev-home-skill.json`, the checks of both, and the rule for skills' names); `requirements.py`
  (what a skill needs to run, and whether this PC meets it); `paths.py` (path forms, and how long
  a path in dev-home may be, by Windows' count); `console.py` (questions at a console, which setup
  asks, and `update.py` run by hand); `agents/` (the table of agents setup sets up, in its
  `__init__.py`, and each agent's own code, in `claude_code.py` and `codex.py`; `setup.py` and
  `configure.py` go through the table and name no agent, as a test checks: [0100: Kind
  first](decisions/0100-kind-first.md)); `hosts/` (the same for the hosts dev-home can be on, so
  far only GitHub, in `github.py`; the scripts' lines about dev-home's host take its name from the
  table, as a test checks: [0086: dev-home's host](decisions/0086-dev-homes-host.md)); and setup's
  own parts: `links.py`, `generated.py`, `python_link.py`, `settings_files.py`, `json_settings.py`
  (planning a change to a settings file written as JSON, such as Claude Code's), `configure.py`
  (`--configure`'s menu and assignments), `recycle_bin.py` (sending dropped text to the Recycle
  Bin), `rules.py` (reading dev-home's `rules/` and joining it into each agent's rules), and
  `recommended_settings.py` (reading `recommended-settings.json`, beside it, which lists the
  settings dev-home-toolkit recommends for the agents; the module's docstring describes the file's
  fields, and a test checks every rule the module knows: [0032: Recommended
  settings](decisions/0032-recommended-settings.md)). They write UTF-8, read git's output as
  UTF-8, and find a program such as git by its full path in `PATH`, never in the current folder.
  Put anything the scripts would otherwise each copy there.
- Adding or changing a setting, or a skill's preference, follows [settings.md](settings.md).
- The entry points in the root stay short: they check the Python version, load
  `internal/shared/` by its path, and run the module of their own name (a test checks).
  [0016: The root](decisions/0016-the-root.md) says why the code isn't in the root.
- Safe to re-run. setup.py overwrites or deletes only these:
  - its own generated files
  - each agent's rules file, which it writes, once the lines it didn't write there are saved in
    dev-home's `rules/` and committed, in the `mine/` the person picked, or set aside in
    `unanswered/`, or dropped to the Recycle Bin, or deleted for good, as the person chose
    ([0064: Each agent's rules file](decisions/0064-each-agents-rules-file.md))
  - the files only one agent gets, in each of its folders, such as Codex's command rules, which it
    writes once the Recycle Bin has any hand edit to them
    ([0094: Pre-approved commands](decisions/0094-pre-approved-commands.md))
  - dev-home's `AGENTS.md` and `CLAUDE.md`, which it writes once the Recycle Bin has any hand edit
    to them, or the person has chosen to delete the edit for good
    ([0070: Who owns each file in dev-home](decisions/0070-who-owns-each-file-in-dev-home.md))
  - a file in `unanswered/`, once the person answers where it goes
  - links whose target is gone
  - links it made to skills that no longer exist
  - links it made to a skill that isn't added to the agents in that skills folder: by this PC's
    answer, or the skill's default, or because its `supportedOn` names another operating system,
    or another agent than those that read the folder, or has something setup can't use, or
    because it's an end user's skill named `synced`, which Claude Code keeps for the skills it
    downloads from claude.ai
  - in a Claude Code folder or Codex home the person said no to setting up: the links it made
    there, the rules file it wrote there, and the files only that agent gets, each listed in its
    output as it goes
  - the links it made in `~/.agents/skills`, once the person has said no to Codex
  - the `internal/.python/` junction, once the `python.exe` it leads to is gone, or once a
    Python that setup ranks ahead of it passes setup's check
    ([0077: Which Python setup uses](decisions/0077-which-python-setup-uses.md))
  - what a clone of dev-home that didn't finish left in the folder beside dev-home's that's named
    for it with `.cloning` added, only when that's an empty folder or a git repo, with each link
    inside removed by itself first: before cloning there again, and when a clone fails
    ([0087: Cloning dev-home](decisions/0087-cloning-dev-home.md))
  - an empty folder at dev-home's path, which a complete clone takes the place of, but never a
    link there: the clone goes where the link leads (0087)
  - settings files the person said yes to changing
  - the settings file of a Claude Code folder or Codex home the person said no to setting up,
    to take out what a yes there adds

  [0054: Removing what setup set up](decisions/0054-removing-what-setup-set-up.md)
  says which links and entries count as setup's. A change to Claude Code's or Codex's settings
  file is the change a folder setup sets up needs there, and the yes to setting up that folder
  approves it: the question says what the yes changes, including the access it grants, so every
  run, quiet ones included, makes the change when it's missing, with a dated backup and a `SET`
  line
  ([0053: What a folder's yes approves](decisions/0053-what-a-folders-yes-approves.md)).
  In a Claude Code folder other than `~/.claude`, the change includes the `claudeMdExcludes`
  patterns of
  [0074: Instructions in other Claude Code folders](decisions/0074-instructions-in-other-claude-code-folders.md).
  A no to the folder approves taking it back out, the same way. Any other settings change is shown
  as a diff first and waits for a typed yes. Setup never changes a file it can't fully parse, or a
  read-only one. The exception to the backup is
  dev-home's `dev-home.json`, whose history is in git: setup commits and pushes it through the
  sync's `commit_for_setup`, which skips the update check and setup, since setup is already
  running. sync.py never stages, commits, or discards a file it wasn't given, and runs no
  destructive git command: no `add -A`, stash, `reset`, `checkout`, `clean`, or rebase.
- Never remove a link, or a folder that may hold one, with a recursive delete such as
  `Remove-Item -Recurse` or `shutil.rmtree`: whether it stops at a junction depends on the
  command and its version, and one that doesn't deletes what the link points to. Remove each link by
  itself first (`links.py` does, and so does the tests' `remove_sandbox`), or use
  `cmd /c rmdir`.
- Agents run setup.py only with `--quiet`, which never prompts: no settings changes beyond the
  ones a folder's yes approved, and no creating repos. sync.py runs it that way after every sync
  that doesn't commit, and after one that commits when it brought in commits from GitHub. The one
  other way an agent runs it is `--configure '<name>=<value>'`, which changes that one setting
  with no prompt, after the end user approves the exact change in chat (`--what-if` shows it
  first): that chat approval stands in for a typed yes. Only a person runs it otherwise, and even
  then it asks only when its input comes from a real console and its output goes to one
  (`console.py`), so it never waits for an answer nobody can see or give.
- A question of setup's that offers something a person can take or turn down uses the standard
  answers, as [skills.md](skills.md) says for every such question. A list of such items, of one
  type, is asked through setup's `choose_from_list`, the one prompt
  ([0033: Prompts for optional lists](decisions/0033-prompts-for-optional-lists.md)).
- update.py pulls exactly the commit it showed the end user, so nothing new can slip in between
  their yes and the pull.
- Everything about dev-home-toolkit updates happens in update's code, so what the end user is told
  and what gets installed come from the same code. Every sync that doesn't commit runs it with
  `--quiet`, which checks GitHub only once `updates.checkEveryHours` have passed since its last
  fetch (and otherwise uses what that fetch found), never asks, and installs waiting commits only
  when `updates.installAutomatically` is on. Run by hand, it always checks GitHub. Keep it small
  and apart from setup: it's how fixes arrive, so even a broken setup can be fixed by an update.
  For the same reason, the sync loads it only when it reaches the check, and an update.py that
  can't load or stops is a `PROBLEM` line, after which the sync still runs setup; each of the
  sync's other steps runs in a guard too, so an error in one is a `PROBLEM` line and the update
  check and setup still run; and when the code can't load at all, the entry points and
  `prepare.py` print a `PROBLEM` line with the commands that install a fix by hand (tests check
  all three).
- `prepare.py` runs the sync inside its own process, and the sync runs update's and setup's
  code there too. Setup runs as a process of its own right after an update installs, or when
  the shared modules changed while this sync waited for another one, so it gets one consistent
  version of the code throughout. So nothing in `internal/shared/` changes what the whole
  process shares, such as environment variables, the current folder, the import path, or sys's
  streams, outside an `if __name__ == "__main__":` block (a test checks). Their `main`
  functions return a number, and never raise or call `sys.exit`. Ctrl+C (`KeyboardInterrupt`)
  passes through them on purpose: the entry points catch it, so it stops a whole sync. And keep
  the name and arguments of what `prepare.py` calls, `main(argv)` in `sync.py`: the
  `prepare.py` running may be a generated copy older than the code on disk.
