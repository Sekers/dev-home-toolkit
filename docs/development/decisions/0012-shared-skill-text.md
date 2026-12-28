# 0012: Shared skill text

**Built:** yes.

**Decision:** text that several of dev-home-toolkit's skills need, word for word or apart from a
few phrases, is written once, and a development task fills it into each skill before a commit.

- Each shared passage is one Markdown file in `templates/skills/_shared/text/`, named for what it
  says. Passages are cut by the rule each one serves, such as "a skill that runs `prepare.py`
  handles these start-up lines", not by where identical text happens to sit.
- A skill's `SKILL.md` puts `{{passage:<name>}}` on a line of its own where a passage goes. The
  task puts the passage's lines there, each indented as that line was, so a list stays whole and
  a command stays on one line. A skill's own rules go after a passage, never in the middle of
  one, so that a passage stays whole.
- Inside a passage, `{{phrase:<name>}}` marks words that differ from skill to skill, such as "the
  handoff" or "the knowledge base". The task puts in the skill's own phrase, or else the phrase's
  default wording, or else reports it as a placeholder it doesn't know. A skill lists its phrases
  once, in `phrases.toml` beside its `SKILL.md`, and gives a phrase only where it differs from the
  default wording. The default wordings are in `templates/skills/_shared/text/phrases.toml`, the
  same name in the shared place.
- Both take the form `{{kind:name}}`, in lowercase, while the PC placeholders, such as `{{PYTHON}}`,
  stay as they are. A placeholder that can't be filled, in either form, fails the task and the
  tests.
- The task is `build-skills`, run as `uv run --directory development tasks.py build-skills`.
  `development/tasks.py` is the one entry point for development tasks, the jobs only developers run,
  each a subcommand, listed by `--help`. Another is `run-checks`, which picks the checks a change
  needs before a commit and runs them. The release step joins them later.
- `build-skills` writes each skill's built copy, such as `templates/skills/handoff/built/SKILL.md`:
  its `SKILL.md` with passages and phrases filled in, and PC placeholders left as written. One copy
  serves every agent ([0112: Text that differs between
  agents](0112-text-that-differs-between-agents.md)). The template and its built copy are
  committed. A test fails when a built copy differs from what the task would write, and its message
  names both causes: a template edited without running the task, or a built copy edited by hand.
- `build-skills` replaces a built copy only when its current text is the committed one (git's
  `HEAD`) or exactly what the task last wrote there, which it records for each checkout in git's
  own folder (`git rev-parse --git-path build-skills.json`). Otherwise it leaves that copy, names
  the file, and says to move the change into the template, a passage, or `phrases.toml`, or to run
  it again with `--force` to discard it, such as after a merge conflict or `git stash pop`.
- Setup makes each skill's generated copy, `internal/.generated/skills/<name>/`, from the skill's
  template folder, with the built copy as its `SKILL.md`, and without `phrases.toml` or the
  `built/` folder. It fills in the PC placeholders and takes the skill's stamp from the result, so
  a changed passage brings `RELOAD` in every skill that uses it.
- What the skills share lives with them: the shared scripts in `templates/skills/_shared/scripts/`,
  and their generated copies in `internal/.generated/skills/_shared/scripts/`. The passage text is
  used only by the task, so setup doesn't copy it. Setup finds skills by their `SKILL.md`, and
  keeps `_shared`; skill names can't contain `_`, so it can't clash with a skill.
- Text that differs in what it says stays each skill's own. There are no markers inside the
  skills, and setup fills in no passages.
- Tests check that every placeholder fills, that every passage and phrase is used, that each
  skill has the passages its kind needs, such as the start-up lines in a skill that runs
  `prepare.py`, and that each built copy is current. Tests that read a skill's text read its
  built copy.
- The built copies are the review copies: a commit's diff shows what it does to every skill, and
  the pages under `docs/skills/` link to them as the steps agents follow.
- It covers dev-home-toolkit's own skills only: not the operating rules, dev-home's `AGENTS.md`,
  or any other template.

Decided by the developer on 2026-10-10, changed on 2026-11-12, 2026-11-30, 2026-12-01,
2026-12-02, 2026-12-03, 2026-12-17, 2026-12-24, and 2026-12-28.

**Why:**

- Wording that matters, such as when an agent may commit and push, can't drift between skills,
  even where skills differ by a phrase: the commit rules' nine bullets differ between `handoff`
  and `knowledge` only in four phrases. A change is one edit however many skills use it, and more
  skills are coming.
- Filled in at build time (the developer, 2026-12-01): each kind of difference is filled in where
  it's known, the differences between skills in the repo, and those between PCs on each PC. Nothing
  new runs on end users' PCs, and a mistake in a passage or phrase fails a test on the developer's
  PC before it ships. The built copies are what setup ships to end users.
- Committed review copies (the developer, 2026-11-30 and 2026-12-01): once a skill holds a
  passage placeholder, its template no longer shows what agents read, and on a PC where work
  happens in a separate worktree, setup fills in only the live folder. Committing the built copies
  is snapshot testing, whose snapshots Jest's documentation says to commit and review; the layout
  lists in `tests/layout-lists/` are committed and test-checked too, though edited by hand.
- A development task, not a pytest flag (the developer, 2026-12-01 and 2026-12-02): generated files
  a project ships are made by a command of their own, as CPython's `make regen-all` (its CI check,
  bpo-42212, names it on failure), Ruff's `cargo dev generate-all`, and rust-analyzer's `cargo xtask
  codegen` do; the release step will be a development command too, and can't be a pytest flag; and
  the tests keep writing only into their sandboxes. One entry point with subcommands, as `cargo dev`
  and `xtask` are, lists every task with `--help` and lets the release step reuse the build's code.
  It lives in `development/`, since the root's commands are for end users and `internal/` is
  machinery nobody runs ([0016: The root](0016-the-root.md)). `tasks.py` says what it holds, read
  with its folder as "development tasks" (the developer, 2026-12-02); `build-skills` says what it
  builds, and leaves room for another kind of build.
- `run-checks` runs the checks, rather than printing their commands (the developer, 2026-12-28):
  one command does it all, and the release step, which has to run the four checks, can use the
  same code. In one PC's session logs from 2026-12-19 to 2026-12-28, agents started the checks in
  a later step in 25 of 44 runs of the script that printed them, and about 38 of 45 full test runs
  had `-n 4` added to the printed command.
- The guard keeps the task from overwriting what isn't committed: a built copy is
  where the whole text reads, so a hand edit there is likely, and the test's message points to the
  task. The guard is dev-home-toolkit's own design; CPython's and rust-analyzer's generators simply
  overwrite. Its record sits in git's own folder for each checkout, so nothing appears in the
  working tree.
- The layout (the developer, 2026-12-01 and 2026-12-02): one folder per skill holds its source, its
  phrases, and its built copy, so adding, renaming, or removing a skill carries everything along,
  and `SKILL.md` keeps its name at every stage. Everything the skills share sits with them under
  `templates/skills/`, kind first; an underscore marks it as not a skill, as dev-home's
  `rules/_all-agents/` does. Before 1.0.0 is the cheapest time to move.
- Cut by rule, the test can check that a skill has what its kind needs, and a new skill gets each
  rule from one placeholder.
- A default wording: when a new skill differs where every other agrees, it gives its own phrase,
  instead of every skill gaining one. "Default" is the word the project's formats already use (the
  developer, 2026-12-03), as in a preference's `default` in `dev-home-skill.json`.
- Tried on 2026-11-12, and again on 2026-12-01 with today's skills, in a prototype outside the
  repo: the ten passages filled back into the three skills gave each word for word what it says
  today, apart from two approved rewordings, with every list and pre-approved command intact.
  The 2026-11-12 run also showed: a made-up third skill got the commit bullets from three phrases;
  changing one passage changed the stamp of exactly the skills that use it; the fill-in code was
  about 30 lines of the standard library, filling all three skills in under 3 ms.
- How much the skills share, measured on 2026-11-30: `handoff` and `knowledge` share 35
  identical sentences (569 words) and 14 nearly identical ones (304 words), about 43% of
  `knowledge`; `handoff` and `dev-home` 14 (240 words) and 9 (159); `knowledge` and `dev-home` 17
  (292) and 6 (107). Of the 46 commits that changed a skill's `SKILL.md`, 15 changed two or more
  skills, and 7 since 2026-10-15 changed all three; no commit message records a fix for drift.
- A phrase names what one skill works on; the rule around it is the same. `f99d666` added "They
  apply to the files this skill works on in dev-home: ..." to both skills, each naming its own
  files, after agents applied the commit rules to project files; generic words would undo that.
- dev-home-toolkit fills it in, because nothing the agents offer gives both of them the same
  skill (docs read 2026-11-30): the Agent Skills specification has a skill link its own files,
  which the agent reads when it chooses; Codex's skills page describes no substitution; and
  Claude Code's `${CLAUDE_SKILL_DIR}`, `$ARGUMENTS`, and `` !`command` `` output reach Codex as
  plain text.
- Skills only (the developer, 2026-11-30): the operating rules share one sentence with the knowledge
  skill word for word, the docs question, in the middle of a sentence in both, and shortening the
  operating rules' knowledge-candidate block will likely make the wording differ on purpose.
  dev-home's `AGENTS.md` covers the same git ground for a different reader, and says more.
- The names (the developer, 2026-11-30): each placeholder names what it fills in. Lowercase
  `{{kind:name}}` keeps each placeholder in one case, with the name matching its file or TOML key,
  while PC placeholders are uppercase because their values come from the PC.

**Costs:**

- A template shows a placeholder where a passage goes, so reading a whole skill means reading a
  built copy.
- Every edit to a skill means running the task, and each skill's text is kept twice in the
  repo, its template and its built copy (the three skills were 10,910 words on 2026-12-01). A merge
  conflict in a template comes with one in its built copy, settled by running
  the task again with `--force`.
- A change to a passage changes every skill that uses it at once, so its review reads each built
  copy.
- The checks read the working tree, not the commit, so a commit that leaves out a rebuilt copy
  passes them and ships the old text. `docs/development/skills.md` says that a commit changing a
  skill's text includes its built copy, and the release step should run the four checks on a
  clean checkout of the commit it releases.
- Phrases hold both kinds of quotation marks, so they need TOML's quoting. A passage line that
  holds a long phrase is kept short, so no filled-in line passes 100 characters.
- If end users' own skills ever use passages (undecided; the opt-in settles it), setup would fill
  those in itself, with the same function, so filling-in would happen in two places.
- A session open while an update moves the shared scripts fails its start-up command once, since
  the old path is gone; running the skill's command again loads the new paths.

**Options set aside:**

- Filling in at setup, with committed snapshots for review (the 2026-11-12 design): the same edits
  and committed copies, plus a step on every setup run on every PC, and the most code.
- Each skill keeping its full text written out, with a test that it matches the passages: every
  change to a shared rule edited by hand in each skill.
- The first design (2026-10-10): a marker in each skill with a committed copy under it, a copy
  script that stops at a hand edit, and setup removing the markers.
- The built copies in a tree of their own, such as `templates/built/skills/<name>/SKILL.md`: a
  skill's built copy away from the skill. `SKILL.built.md` beside `SKILL.md`: the file is renamed
  on its way to agents. The finished text in `SKILL.md`, with the source under another name: the
  file anyone would naturally edit is the generated one.
- Keeping `templates/shared-skill-scripts/` and adding `templates/shared-skill-text/` beside it,
  as decision 0011 set: three skill folders at the top of `templates/`, and more as skills come.
- Splitting a passage around rules only one skill has, as `handoff` has two among the commit
  rules (2026-12-28): each skill would need every part, in order, and one left out would drop
  rules for when to commit.
- Passages cut where identical text happens to sit; sharing only identical text; shared passages
  in TOML; moving text every skill needs into the operating rules; a pointer to a
  shared file (an agent may act before reading it); building each skill from a list of fragments;
  passages in the operating rules or dev-home's `AGENTS.md` too.
- Other placeholder names: `{{shared:<name>}}`, `{{skill:<name>}}`, `{{include:<name>}}`,
  `usual-wordings.toml`, all uppercase, and one pattern for every placeholder.
- A pytest flag, `--update-built`, as snapshot tools such as Jest (`-u`) and syrupy do: it keeps
  pytest the one entry point only until the release step needs a command of its own, and has the
  test runner write files that ship. A test that rewrites stale built copies itself
  (rust-analyzer's non-check mode, matklad's "self-modifying code"): it overwrites a hand edit with
  no copy, and the run that rewrites has tested stale text everywhere else, so every edit costs
  two full runs.
- A script per task, such as `build_skills.py` and later `release.py`: no listing of the tasks,
  and code they share needs a module of its own.
- A task that only prints the checks to run, as a script did before `run-checks`: whoever reads
  them runs each by hand. `uv check` (an experimental type checker) and uv as a task runner
  ([not built](https://github.com/astral-sh/uv/issues/5903), read 2026-12-28) don't replace it.
- Names for the entry point: `development.py` (doesn't say what it does), `devtasks.py` ("dev"
  reads like dev-home, and the glossary avoids "dev tools"), `commands.py` ("command" is a skill's
  word), `manage.py` (Django's). For the task: `build` (in Python, building a package).
- For a hand-edited built copy: sending it to the Recycle Bin before replacing it (an edit lands
  there unnoticed), and no guard (the task would overwrite it silently).

**Look again if:** a passage needs a difference that a phrase can't carry, or reviews of the
built copies keep missing mistakes; end users' own skills come to use passages; the operating
rules' knowledge-candidate block is reworked, or text outside the skills comes to share whole
lines word for word; or the agents, or the Agent Skills standard, document a way to include a
shared file.
