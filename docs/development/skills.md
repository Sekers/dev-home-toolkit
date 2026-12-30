# Skills and everything else under templates/

The rules for changing anything under `templates/`: the skills, the scripts they share, the
operating rules, and the files in `templates/dev-home/`, and for adding a script anywhere.
AGENTS.md points here; its rules apply too.

## Where things go

- Where a script goes depends on who runs it. The only scripts in the root are the ones a person
  may run by hand; agents run those too. A script that only agents run goes under
  `templates/`: in its skill's folder when one skill uses it, and in
  `templates/skills/_shared/scripts/` when skills share it. The same goes for anything else a
  skill has: one skill's in its own folder, and what several skills share in a folder for its kind
  in `templates/skills/_shared/`
  ([0011: Folders for shared skill files](decisions/0011-folders-for-shared-skill-files.md)). A
  script only for working on dev-home-toolkit, such as `run_checks.py`, goes in `development/`.
- `templates/dev-home/` holds only files dev-home-toolkit owns in a dev-home: those a new one
  starts with, and `AGENTS.md` and `CLAUDE.md`, which setup writes on every run
  ([0070: Who owns each file in dev-home](decisions/0070-who-owns-each-file-in-dev-home.md)).
  An end user's own file, such as the knowledge index or a `my-rules.md`, never goes there:
  setup's code creates it when it's missing.
- A change to `README.md`, `.gitignore`, or `.gitattributes` in `templates/dev-home/` raises their
  version, which is how it reaches the dev-homes there are: add the new fingerprint at the end of
  `internal/shared/dev-home-files.json`. `test_dev_home_files.py` fails until you do, and gives it.
  They hold no placeholders, since they're the same on every PC.
- A file only one agent gets, such as Codex's command rules, has no template: that agent's module
  in `internal/shared/agents/` makes it, in `agent_files`, from the commands the skills pre-approve
  ([0094: Pre-approved commands](decisions/0094-pre-approved-commands.md)).

## Templates, generated files, and names

- Every file under `templates/` is a template: setup replaces these placeholders, the paths among
  them with forward-slash absolute ones.
  - `{{TOOLKIT_DIR}}`: this repo's folder on that PC.
  - `{{CONTENT_DIR}}`: that person's dev-home folder.
  - `{{SKILL_DIR}}`: the skill's own folder under `internal/.generated/skills/` (skills only).
  - `{{SHARED_SKILL_SCRIPTS_DIR}}`: the shared scripts' folder,
    `internal/.generated/skills/_shared/scripts/`.
  - `{{PYTHON}}`: `internal/.python/python.exe` in this repo's folder, the Python the scripts
    run with. `internal/.python/` is a junction setup makes to a Python 3.12 or later, so the
    path is short, has no spaces, and is the same on every PC.
  - `{{SKILL_STAMP}}`: the skill's stamp, `s` and a fingerprint of its `SKILL.md` and its other
    Markdown files (skills only). See "Skills" below.
  - `{{COMMAND_FORMS}}`: how to write a skill command in each agent set up on that PC that doesn't
    take `/` (skills only). See "Skills" below.
  - `{{IF <preference>}}`, `{{ELSE}}`, and `{{END}}`: text that depends on that PC's answer to one
    of the skill's own preferences (skills only). They go inside a line, or each on a line of its
    own, and never one inside another. Use them only where the skill's text would go against the
    answer. A test checks that each is whole and names a preference of that skill's.
    - For a yes-or-no one, such as `{{IF offerCandidates}}`, the text before `{{ELSE}}` is for a yes
      and the text after it for a no, and `{{ELSE}}` can be left out. `{{IF NOT <preference>}}`
      swaps the two.
    - For a single-select, `{{IF <preference>:<option>}}`, such as `{{IF offerUpdates:stopping}}`,
      asks whether that option is the one picked. A skill that uses it has text for every option.
- The skills in `templates/skills/`, and the scripts they share in its `_shared/scripts/`, are
  filled in on every setup run and written to `internal/.generated/`, at the same paths. The skills
  there are what gets linked into the agents, and the skills run the shared scripts from there.
  Setup takes a folder in `templates/skills/` for a skill only when it holds a `SKILL.md`, so
  `_shared/` is never linked. `templates/operating-rules/` is
  filled in on every setup run too, but goes straight into each agent's rules file (see
  "Operating rules", below). `templates/dev-home/` has no copy there either: setup writes its
  files straight into dev-home, and fills in `AGENTS.md` and `CLAUDE.md`, which hold each PC's
  commands and are never committed.
  Python adds `__pycache__` folders under `internal/.generated/` when the scripts run, and setup
  leaves those, and any link, alone.
- A file and its folder keep the same name at every stage: template, generated copy, and link,
  such as `skills/handoff/SKILL.md`.
- Pre-approvals in `allowed-tools` match the start of a command's text literally, so write every
  command with a placeholder where the path goes, never a variable or `~`. After setup fills it
  in, each command in the steps starts with its pre-approval's text exactly.

## Shared passages and built copies (templates/skills/)

[0012: Shared skill text](decisions/0012-shared-skill-text.md) says why skills are written this way.

- Text that several skills need, word for word or apart from a few phrases, is a passage: one
  Markdown file in `templates/skills/_shared/text/`, named for what it says. A skill's `SKILL.md`
  takes it with `{{passage:<name>}}` on a line of its own, whose indent each of its lines gets.
- `{{phrase:<name>}}` in a passage stands for words that differ from skill to skill. A skill gives
  its own in the `phrases.toml` beside its `SKILL.md`, only where they differ from the default in
  `_shared/text/phrases.toml`. Start a long phrase on a new line in the passage, so that no
  filled-in line passes 100 characters.
- After changing a skill's `SKILL.md`, a passage, or a phrase, run
  `uv run --directory development tasks.py build-skills`. It writes each skill's built copy,
  `built/SKILL.md`, which is what setup installs, so commit the built copies in the same commit (a
  test fails when one isn't current). Never edit a built copy: the task keeps one with an edit
  that's nowhere else until it's run with `--force`.
- Read the built copies to review a change to a passage: they show what it does to every skill.
- A new skill that syncs dev-home, or saves changes there, takes the passages its kind needs (a
  test says which). Rules of its own go after a passage, never in the middle of one.

## Skills (templates/skills/)

- Frontmatter uses the standard fields, `name`, `description`, and `allowed-tools`, plus a field
  an agent documents for its own use where a skill needs it and no other agent reads that field
  differently, such as Claude Code's `disable-model-invocation`, which OpenCode and Cursor also
  document, and `argument-hint`. Codex ignores both
  ([0095: think-it-through](decisions/0095-think-it-through.md)). A skill only ever typed also
  needs an `agents/openai.yaml` that turns off Codex's own use of it (a test checks). The name
  matches the folder name, and follows the rule for names in
  [0072: Fields in skill and rule files](decisions/0072-fields-in-skill-and-rule-files.md)
  (a test checks).
- A skill's preferences, declared in a `dev-home-skill.json` in its folder, follow
  [settings.md](settings.md). What it needs to run goes in the same file, as `supportedOn` and
  `dependsOn`
  ([0057: Requirements](decisions/0057-requirements.md)).
  A test reads each skill's file, and fails at anything the reader can't use, or doesn't know.
  [A skill's dev-home-skill.json](../reference/dev-home-skill-json.md) describes every field.
  Only `dev-home` declares `alwaysAddedToAgents`, since every PC needs it to change its answers
  in chat.
- A field in `dev-home-skill.json` never changes meaning: a new meaning gets a new name, so the
  file needs no version number.
- To rename a skill, rename its folder and its `name`, and add the old name to `formerNames` in
  its `dev-home-skill.json`: each PC's setup moves the old name's answers to the new one, and
  removes the old name's links. Codex records a skill turned off by its path,
  `internal/.generated/skills/<name>`, so a skill keeps that path while its name stays the same,
  added to the agents or not (a test checks). To remove a skill, delete its folder: each PC's
  setup removes its links, and its next sync deletes its answers. Never give a new skill a
  removed one's name: a PC that gets both changes in one update would give the new skill the old
  one's answers.
- Refer to a skill's own files through `{{SKILL_DIR}}`, to a shared script through
  `{{SHARED_SKILL_SCRIPTS_DIR}}`, and to anything else through `{{TOOLKIT_DIR}}` or
  `{{CONTENT_DIR}}`.
- Run a shared script as `{{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/<script>.py`, followed by
  `--skill <the skill's name> --stamp {{SKILL_STAMP}}` and its own arguments. Setup stamps each
  skill with a fingerprint of its `SKILL.md` and its other Markdown files, the text agents read,
  and the script compares the stamp it's given with the one on disk, so a session following
  steps that have changed since it loaded or read them is told to stop. A skill's steps that an
  agent reads once per session, such as the handoff skill's `update-issue.md`, belong in
  a Markdown file for that reason. Every skill command that syncs starts with `prepare.py`.
  Tests check all of this.
- Run a script in the skill's own folder as `{{PYTHON}} -I {{SKILL_DIR}}/<script>.py`. It takes
  no stamp when it runs only after the skill's start-up command, which has just checked it.
  The shared scripts' rules for code apply to it too: Python 3.12 or later, the standard library
  only, and ASCII only (tests check both).
- Write steps in plain language, and write commands exactly as they will be run, with
  forward-slash paths, so they work in Git Bash, PowerShell, and Codex.
- Write each command, in a skill or in what a script prints for agents, so Codex can match its
  rules in every shell: Codex takes a command apart into words first, and runs it inside its
  sandbox when it can't. An unquoted word may hold only letters, digits, and `/ . _ : = -`, and
  may start with neither `=` nor, unless it's a whole number, a digit. Anything else goes in
  single quotes, or in double quotes with no `$`, backtick, or backslash
  ([0094: Pre-approved commands](decisions/0094-pre-approved-commands.md)). What setup fills in
  keeps to this too: each stamp starts with `s`, and setup's folder check allows no other
  characters in paths. A test checks every command the skills, the operating rules, and the files
  in `templates/dev-home/` give.
- Leave commands that publish outside dev-home, such as `gh issue create`, out of
  `allowed-tools`, which Codex's command rules are made from, so each end user's own permission mode
  decides, whether that's a prompt or the agent product's own reviewer, and have the skill tell a
  Codex agent to request escalation for them
  ([0094: Pre-approved commands](decisions/0094-pre-approved-commands.md)). Never make one ask,
  or run without asking, on the end user's behalf: anyone can do either in their own settings or
  rules. [Commands that run without asking](../reference/approvals.md) explains this to end
  users; keep it in step.
- Pre-approve each script a skill runs by its path, alone and with any arguments, such as
  `Bash({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py)` and `Bash({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py *)`,
  never a command's whole text, so a change to a script's options changes no pre-approval
  ([0094: Pre-approved commands](decisions/0094-pre-approved-commands.md)).
- End each command's pre-approval with its only wildcard, as `Bash(gh issue list *)` does. Setup
  makes one of Codex's command rules from each of those, for the words before the wildcard. A
  command pre-approved only in another form, such as without the wildcard, gets no rule, since a
  rule could allow more than the skill does, and a test fails.
- Give each command both a `Bash(...)` and a `PowerShell(...)` pre-approval, as the Python
  commands and `gh issue list` have (a test checks the Python ones). Add no command that starts
  PowerShell (`pwsh`): dev-home-toolkit doesn't need it, and Claude Code's PowerShell tool asks
  before running any command that starts another PowerShell, even one a `PowerShell(...)` rule
  matches exactly (a test checks the generated skills).
- Each skill stands on its own. Mention another skill only where that's part of how this one
  works.
- Write one text for every agent
  ([0112: Text that differs between agents](decisions/0112-text-that-differs-between-agents.md)).
  For what differs, use the first of these that fits:
  - Say what an agent can do, not which agent it is, such as "where your agent product allows it".
  - Write each skill command with `/`, as in `/handoff next`, everywhere but in the description,
    which names every supported agent's form. A skill that names one holds `{{COMMAND_FORMS}}`
    once, as a paragraph of its own (a test checks). The paragraph's wording was picked by tests,
    so test a new one before changing it ([how](research/command-form-tests.md)).
  - Label a short difference where it applies, such as "In Codex, request escalation for it."
  - Put longer steps that only one agent needs in a Markdown file of their own in the skill's
    folder, and have the step that needs them tell that agent to read it.
- A skill's rules for when it may change, commit, and push live in that skill, not in the
  operating rules or an end user's own rules.
- Some skills have similar rules that differ on purpose, so they aren't a passage. When you change
  one in one skill, check whether another skill has a similar rule that might need the same change. That it does is never a given: decide from
  how each skill works.
- After changing a skill, read it as AGENTS.md's "Clarity for agents" says, looking for anything
  an agent could misread or slip through: two rules that disagree, a question whose answer is
  unclear, a step the scripts can't do, or wording that only fits Claude Code.
- Every question that offers something a person can take or turn down uses the answers in
  [0040: Answers to offers](decisions/0040-answers-to-offers.md). To depart from them,
  ask the developer first, then add the departure and its reason to that decision.
- When you propose a commit that changes a skill's built copy, say in chat about how many words
  it gained or lost.
- A skill that starts a second agent, as `/handoff audit` does, tells the end user before it
  starts, since that agent's tokens come on top of the session's.
- The handoff template has no line pointing agents to the handoff skill; the operating rules'
  `handoff` block does that, in every session where the skill is added.

## Scripts the skills share (templates/skills/_shared/scripts/)

- These are scripts that only agents run, and that more than one skill may run. Skills point to
  the one generated copy; never copy a script into each skill's folder.
  [0003: Scripts the skills share](decisions/0003-scripts-the-skills-share.md)
  says why, and why they aren't at the root or in `internal/`.
- One job per script, named for the job. `facts.py` reports facts about where a session is
  running, one topic at a time. `prepare.py` prepares dev-home for a skill command: it runs the
  sync inside its own process, checks the skill's stamp, then prints the facts for the topics
  it's given, and when they leave open whose handoff it is, runs the handoff skill's
  `match_handoff.py`. `place_handoff.py` creates, moves, shares, keeps, or deletes a handoff, only
  after the end user's yes.
- Every skill command that syncs starts with `prepare.py`, so the agent gets everything it needs
  before its own work in one call. Anything a skill needs at that point that takes no judgment
  goes in the scripts, not in steps for the agent. `prepare.py` always exits 0 and says
  everything in its lines, and it never commits: skills commit through `sync.py --message`, and
  through `place_handoff.py` and the `dev-home` skill's `check_handoffs.py`, whose commits are the
  sync's own.
- `facts.py` only reports, and only from this PC: it changes nothing and never uses the network.
  That's what makes it safe to pre-approve. The tests read its code, and watch it as it runs (see
  [0050: Testing scripts that only report](decisions/0050-testing-scripts-that-only-report.md)).
  Adding a name to what it may use (`REPORTING_NAMES`, `REPORTING_METHODS`, or
  `REPORTING_ATTRIBUTES` in `development/tests/helpers.py`) is a safety change: say so
  in the commit. Anything a skill needs done, rather than told, goes
  in a script of its own.
- `prepare.py` loads `facts.py`, and `match_handoff.py` when it's needed, into its own process,
  after a sync that may have brought in newer copies than the `prepare.py` already running. So keep
  the names and arguments of what `prepare.py` calls there, and `facts.py` changes nothing the whole
  process shares, such as environment variables or the current folder, outside its `__main__` block
  (a test checks).
- Python 3.12 or later, the standard library only, and ASCII only (tests check both). The
  scripts write UTF-8, and read git's output as UTF-8, so an accented letter reaches the agent as
  it is. They find a program such as git by its full path in `PATH`, never in the current folder,
  which is a project's.
- A topic's lines are what skills build on. Add a topic freely: it costs nothing until a skill's
  command asks for it, and that's the change to ask the developer about (AGENTS.md's "AI
  usage"). Change or remove a line only after reading every skill that asks for its topic.
- Each script's description has a "Called by:" line naming the skills that run it. Read those
  skills before changing what the script takes or prints, and update the line when a skill starts
  or stops running it. A test compares the line with the skills.

## Operating rules (templates/operating-rules/operating-rules.md)

- These are the rules every session follows so that a person's dev-home and this tooling work
  together: the same for everyone, and not theirs to edit.
- Keep the first heading, "Private repo: dev-home (rules loaded)". The handoff skill checks for
  it.
- Only rules the skills and scripts depend on belong here. Personal preferences go in each end
  user's own rules, in `rules/` in their dev-home, which load after these.
- A skill's always-on lines go in a block of its own, opened by a line of only
  `<!-- skill: <name> -->` and running to the next such line or the end. Setup gives each agent
  only the blocks of the skills added for it, each under the heading "When the `<name>` skill is
  available" in place of its marker
  ([0058: Skills' always-on lines](decisions/0058-skills-always-on-lines.md)). A block that not
  everyone who has the skill would want names a yes-or-no preference of the skill's, as
  `<!-- skill: <name>, preference: <preference> -->`, and is there only while the answer is yes
  ([0117](decisions/0117-settings-for-what-skills-do-unasked.md)). Everything before
  the first marker is the general part, which every agent gets: keep there every rule about
  something that must never happen, so it holds where a skill isn't added too.
- A skill gets a block only when agents must act without being asked, such as making an offer.
  Everything else goes in its description or its steps. Only dev-home-toolkit's own skills have
  blocks (a test checks each marker): an end user's own lines go in their rules.
- Setup joins the two into one file for each agent: `dev-home-rules.md` in each Claude Code
  folder's `rules/`, and `AGENTS.md` in each Codex home
  ([0064: Each agent's rules file](decisions/0064-each-agents-rules-file.md)). Keep the operating
  rules short: they load in every session.
- A Codex home's own `rules/` folder holds Codex's command rules, not these operating rules. Setup
  writes only its own file there, `dev-home-toolkit.rules`
  ([0094: Pre-approved commands](decisions/0094-pre-approved-commands.md)).
