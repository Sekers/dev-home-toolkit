# 0100: Kind first

**Built:** yes, except: Codex's command rules derived by setup, `internal/.last-written/`, and, in
the table of agents, each agent's command form and which of its skills folders wins, which come
with [0112: Agent texts](0112-agent-texts.md).

**Decision:** the repo is organized kind first: each kind of thing has its folder, and inside a
kind, a folder for each agent or skills folder appears only where that kind differs between
them. Decided by the developer on 2026-12-01, 2026-12-02, and 2026-12-03, and changed on
2026-12-17 (only `last-written/` leaves `internal/.generated/`).

- The root holds what must be there, the scripts end users run by hand, and `development/`,
  everything only developers use and run ([0016: The root](0016-the-root.md)).
- `templates/` holds only what setup fills in and then writes or links: the skills and the
  scripts they share, the operating rules, built-in rules
  ([0067: Built-in rules](0067-built-in-rules.md)), and the files each dev-home gets
  (`templates/dev-home/`).
- Codex's command rules have no template: setup derives them from the skills' pre-approvals
  ([0094: Pre-approved commands](0094-pre-approved-commands.md)), so `templates/per-agent/` goes.
- `recommended-settings.json` moves to `internal/shared/`, beside `recommended_settings.py`,
  which reads it, as `setting-definitions.json` sits beside the code that reads it and
  [0060: The release data file](0060-the-release-data-file.md) puts `release.json`.
- `last-written/`, setup's copy of what it last wrote into each file it owns in the agents'
  folders and in dev-home ([0064: Each agent's rules file](0064-each-agents-rules-file.md)),
  moves to `internal/.last-written/`: it's the one thing in `internal/.generated/` that setup can't
  rebuild. Everything else stays there: the copies setup rebuilds from `templates/`, the records
  it rewrites on every run, such as `skill-states.json`, the records it can lose for one more
  check, `failed-pythons.json` and `update-check.json`, and the lock `new-dev-home.lock`. So
  deleting `internal/.generated/` loses nothing for good, and its README says so. Git ignores
  `internal/.last-written/`, and the tests' sandbox copy leaves it out by name, as both do
  `internal/.generated/`.
- Each agent's facts and code live in `internal/shared/agents/`: one table, with each agent's
  name, command form, the skills folders it reads and which one wins, its own folders, and its
  settings keys, which setup and the skill scripts read (the scripts through setup's record); and
  one module per agent, such as `claude_code.py` (its settings, recommended settings, and rules
  file) and `codex.py` (its `config.toml`, command rules, and `AGENTS.md`). Setup works through
  every agent in the table the same way, following
  [0073: Agents added later](0073-agents-added-later.md), and calls the agent's own module where
  agents differ. The `Agent` class and `AGENTS` move there from `internal/shared/settings.py`, and
  the code in `setup.py` and `configure.py` written for each agent by name, such as
  `AgentFolders`'s `claude_dirs` and `codex_homes`, goes through the table.
- dev-home's host code lives in `internal/shared/hosts/`: a table of hosts, each with its name and
  the program it needs, and `github.py`, GitHub's own code: the sign-in check, cloning, and
  creating a private repo through `gh`. Setup's offer to clone or create a dev-home calls it, and
  the lines of setup, sync, and `configure.py` take the host's name from the table instead of
  writing "GitHub". Until a second host is built, dev-home's host is GitHub; how setup tells which
  host a dev-home is on is decided then ([0086: dev-home's host](0086-dev-homes-host.md)). The
  GitHub code that's about projects (`issue_status.py`, and `facts.py`'s finding of where a
  project is hosted) and `update.py`'s check of dev-home-toolkit's own repo stay as they are.

**Why:**

- Two principles were in the repo and conflicted: agent first, mirroring the agent's folder
  (`templates/per-agent/`, from decision 0094), and kind first (`templates/skills/<name>/`, and
  dev-home's `rules/`, which holds `_all-agents/`, `claude-code/`, `codex/`, and `pcs/<pc>/` with
  the same agent folders inside, as
  [0065: Where end users' rules live](0065-where-end-users-rules-live.md) says). Each per-agent
  layout question had been a choice between them, made one place at a time. Kind first keeps
  everything about a skill in its folder, where developers edit it constantly, even where its
  text differs between agents; adding an agent, which decision 0073 says will come (changed
  2026-12-03, `41a5ca1`), touches each kind that differs.
- One table and one module per agent (the developer, 2026-12-03): adding an agent becomes one
  table entry, one module, and its tests, as decision 0073 intends; setup and the scripts read
  each agent's facts from one place; and code still to come for what differs between agents,
  such as skill text, is written into this shape from the start, not moved later. On 2026-12-03,
  `setup.py` named `CODEX`, `CLAUDE_CODE`, or their folders 68 times, and `configure.py` 23 times.
- A table of hosts with `github.py` (the developer, 2026-12-03): decision 0086 asks that another
  host go beside GitHub's code without reworking what's built around it, and today adding one
  would rework setup's offer to clone or create a dev-home and every line naming GitHub (35
  mentions in `sync.py`, 24 in `setup.py`, and 7 in `configure.py` on 2026-12-03).
- `recommended-settings.json` is a list of declarations setup reads, with labels and texts for
  end users, like `setting-definitions.json`; it's the only thing in `templates/` that setup never
  copies or links as a file (it merges values into each Claude Code folder's `settings.json`, one
  setting at a time after a yes). Decision 0032 gives no reason for its old place.
- `last-written/` can't be rebuilt. Without a copy, setup takes its own older text for an end
  user's edit: an agent's rules file that starts with the operating rules' heading gets a question
  about every line that differs from what setup writes now, as if the end user had added it
  ("though they may be setup's own older text", `to_move` in `internal/shared/rules.py`);
  dev-home's `AGENTS.md` and `CLAUDE.md` go to the Recycle Bin when they differ (`Guidance.edited`
  in `setup.py`); and Codex's rules file goes to the Recycle Bin when it differs, in a home
  answered yes (`sync_agent_file` in `setup.py`), or stays as not setup's in one answered no
  (`remove_agent_file`). Read 2026-12-17. So a folder whose name promises it can be rebuilt can't
  hold it. It moves alone, under the name the code and decisions 0054 and 0064 already give it:
  the other files there cost at most one more check if they're lost, and setup rewrites
  `skill-states.json` on every run (the developer, 2026-12-17).

**Costs:** one more folder in `internal/`; a second file setup can't rebuild would need a folder
of its own, or a shared one. The steps every agent goes through are designed from
two built agents, though the docs of Gemini CLI, GitHub Copilot, Cursor, and OpenCode, read
2026-12-03, lower the risk; those for hosts from one, kept to what GitHub does today. Loading the
code from more files, and checking them for changes, adds about 1.7 ms to a sync that commits and
1.9 ms to one that also runs setup, measured on a PC faster than most (the developer accepted about
2 ms on 2026-12-24).

**Options set aside:**

- Agent first everywhere, as decision 0094 did for `templates/per-agent/`: what differs between
  agents in a skill would sit in another tree from the skill, and dev-home's `rules/` is kind
  first.
- Keeping `recommended-settings.json` in `templates/`, with the things dev-home-toolkit ships to
  agents: it's declarations, not a file that's copied.
- Keeping `last-written/` in `internal/.generated/` and correcting its README: the name would
  still mislead people and agents into deleting it.
- Moving everything that isn't a copy of a template, `last-written/`, `skill-states.json`,
  `failed-pythons.json`, `new-dev-home.lock`, and `update-check.json`, to `internal/.state/`
  (decided on 2026-12-02, replaced on 2026-12-17): "state" already names an answer that isn't a
  plain value, a skill's state, and an issue's state on GitHub; and records setup rewrites on
  every run, such as `skill-states.json`, would sit beside what it can't rebuild.
- Moving what setup doesn't rewrite on every run, `last-written/`, `failed-pythons.json`,
  `new-dev-home.lock`, and `update-check.json`, to a folder such as `internal/.kept/`: a new word,
  for gains that come only if something deleted `internal/.generated/` during a clone on Linux or
  macOS just as a second setup run started (Windows refuses to delete the lock file while it's
  held), or if a second file setup can't rebuild comes along.
- Growing the table of agents in `settings.py`, and leaving the code for each agent where it is
  until a third agent is built: adding one would mean edits throughout `setup.py`'s flow, and the
  code for what differs between agents would be built into today's spread, then reworked.
- Leaving GitHub's code inline until a second host is built: adding a host would rework setup's
  offer and every line naming GitHub.
- Making the JSON settings editor part of `claude_code.py`, since only Claude Code uses it so far:
  Gemini CLI and GitHub Copilot CLI also keep user settings in a `settings.json` (their docs, read
  2026-12-24), so adding an agent like those would mean moving it out. It's in `json_settings.py`
  instead.
