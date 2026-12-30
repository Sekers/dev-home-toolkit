---
name: dev-home
description: Sync the private dev-home repo with GitHub, list the user's skills, check every project's handoff, or see and change dev-home-toolkit's settings on this PC, such as how often syncs check GitHub, whether updates install themselves, or whether dev-home is in use on more than one PC. Use when the user runs /dev-home or $dev-home, asks to sync dev-home (their handoffs and knowledge base) with GitHub, asks which skills dev-home gives them or which handoffs are for renamed or deleted projects, or asks about or wants to change a dev-home-toolkit setting.
allowed-tools: "Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py) Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py *) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py *) Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/facts.py) Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/facts.py *) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/facts.py) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/facts.py *) Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/place_handoff.py) Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/place_handoff.py *) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/place_handoff.py) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/place_handoff.py *) Bash({{PYTHON}} -I {{SKILL_DIR}}/check_handoffs.py) Bash({{PYTHON}} -I {{SKILL_DIR}}/check_handoffs.py *) PowerShell({{PYTHON}} -I {{SKILL_DIR}}/check_handoffs.py) PowerShell({{PYTHON}} -I {{SKILL_DIR}}/check_handoffs.py *) Bash({{PYTHON}} -I {{TOOLKIT_DIR}}/setup.py) Bash({{PYTHON}} -I {{TOOLKIT_DIR}}/setup.py *) PowerShell({{PYTHON}} -I {{TOOLKIT_DIR}}/setup.py) PowerShell({{PYTHON}} -I {{TOOLKIT_DIR}}/setup.py *) Bash({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py) Bash({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py *) PowerShell({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py) PowerShell({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py *)"
---

# dev-home

dev-home is the user's private repo, at `{{CONTENT_DIR}}`, which keeps their handoffs, knowledge
base, own rules, and own skills on GitHub. dev-home-toolkit, at `{{TOOLKIT_DIR}}`, is the tooling
that syncs it and sets it up on each PC. This skill syncs dev-home when the user asks, lists each
skill and whether it's added to the user's agents, checks every handoff, and shows and changes
dev-home-toolkit's settings.
Run the commands below exactly as written, so they match their pre-approvals and run without a
permission prompt. Keep double quotes, `$`, and backticks out of any text you fill in, such as
a commit message, because shells read them as syntax.

Other sessions use dev-home at the same time, so a file there that you didn't change may be
someone's work in progress. Except for read-only commands, run git in dev-home only through
`{{TOOLKIT_DIR}}/sync.py`, which commits only the files you name and runs one sync at a time.
Never stage, commit, stash, or discard a file yourself.

## Commands

{{COMMAND_FORMS}}

The first word after `/dev-home` picks the command: `sync`, `configure`, `skills`, or
`check-handoffs`.

| Command | What it does |
| --- | --- |
| `/dev-home` | Lists these commands, and runs nothing. |
| `/dev-home sync` | Syncs dev-home with GitHub: brings in commits from its other copies, pushes this PC's, and lists the files left uncommitted. Also checks for dev-home-toolkit updates, and runs setup. |
| `/dev-home configure` | Shows dev-home-toolkit's settings, and changes one after the user's yes to the exact change. |
| `/dev-home configure <change>` | The same, starting from the change the user describes, such as "check GitHub every 6 hours". |
| `/dev-home skills` | Lists each skill, dev-home-toolkit's own and then the user's, and whether it's added to the user's agents. Changes nothing. |
| `/dev-home check-handoffs` | Checks every project's handoff: offers to move those whose repo was renamed, and to delete those whose repo or folder is gone, and lists those not updated in a while. |

With `/dev-home` alone, list these commands in a short reply and run nothing, so typing the
skill's name never reaches GitHub. Any other text is a question or a request: answer it, and when
it asks for a sync, a settings change, the list of skills, or a check of the handoffs, follow the
matching command below.

## When to change, commit, and push

These rules cover the files this skill works with in dev-home, which are any a sync lists as
`STALE` or `LEFT`, the handoffs a check finds, and dev-home-toolkit's settings. For those, follow
these rules rather than any rule written for the user's project repos.

- `/dev-home sync`, or a plain request to sync dev-home, is all the go-ahead a sync needs. A sync
  never commits a changed file: it brings in other copies' commits, merging them when both have
  new ones, and pushes commits already made on this PC.
- A file the sync lists as `STALE` is committed and pushed only after a yes to "Commit and push
  it?", naming the file and what changed in it.
- A file listed as `LEFT` changed in the last 15 minutes, so another session may be editing it.
  Leave it alone, unless the user says it's theirs and finished: then ask about it as for
  `STALE`.
- A setting changes only after the user's yes to the exact change that `--what-if` showed (see
  "Configure"). Setup makes the change: never edit a settings file yourself.
- `/dev-home check-handoffs`, or a plain request for that check, is the go-ahead for it to save
  repos' IDs beside their handoffs, commit, and push. Anything else it changes, such as moving or
  deleting a handoff, waits for the user's yes to that.
- One yes covers only the change it was given for, never a later one, even in the same session.

## Sync

1. Run
   `{{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py --skill dev-home --stamp {{SKILL_STAMP}} --fetch always`.
   It syncs dev-home with GitHub, checking GitHub every time, then checks dev-home-toolkit for
   updates as every sync does, runs setup, and checks that this skill hasn't changed since you
   loaded it.
   If it can't start because `{{PYTHON}}` doesn't exist, tell the user that dev-home-toolkit needs
   Python 3.12 or later: to install it if they have none, then run `py {{TOOLKIT_DIR}}/setup.py` in
   a terminal. Then stop.
   Pass on anything it prints beyond `OK`:
   - `RELOAD`: this skill has changed since you loaded it, so these steps are out of date. Show
     the line, and stop: the user runs the command again to load the new steps.
   - `OFFLINE`: GitHub couldn't be reached. When the line is about dev-home, nothing was
     synced: pass on what it says, that dev-home may be behind, or, with one active copy, that
     nothing should be missing. When it's about dev-home-toolkit, say its updates weren't checked.
   - `SETTING`: dev-home is set to one active copy, but the sync brought in commits from
     another. Pass the line on, with its advice to run `/dev-home configure` if another copy is
     in use, and never change the setting yourself.
   - `LEFT` and `STALE`: see "When to change, commit, and push". To commit a file, run
     `{{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py --message "sync: <what changed>" "<path>"`, which
     commits only that file, then syncs. After it, `OFFLINE` or `PENDING` means the commit is
     safe on this PC, and a later sync pushes it.
   - `UPDATE`, `NEW`, `LARGE`, and `LONG`: tell the user each such line once per session, as its
     own line, and continue.
   - `PROBLEM`: show it.
2. Tell the user in one line where dev-home stands: up to date, pulled, merged, pushed, or not
   synced and why. Then, each on its own line, name what any `UPDATE` (dev-home-toolkit), `NEW`
   (this PC's setup), or `LARGE` (your rules' size) line says is still waiting, even if told
   earlier this session, without asking again.

Commits in dev-home are unsigned on purpose: setup turns signing off in that repo's own git
config. That is not bypassing signing, and the project repos keep signing as usual.

## Configure

This PC's settings are in `{{TOOLKIT_DIR}}/local-settings.json`. One more, whether dev-home is in
active use anywhere besides this PC (`multiMachine`), is shared by every copy, in dev-home's
`dev-home.json`. Change them only through setup, as below: it checks each value, keeps a dated
backup of this PC's settings, and commits and pushes the shared one.

1. Run `{{PYTHON}} -I {{TOOLKIT_DIR}}/setup.py --configure`. With nobody at a console to answer, it
   prints every setting with its value, then how to change one, and changes nothing. When it has
   a "Waiting for your answer" section, follow that section first, then go on. Run each item's
   `--configure` as step 5 does, with no `--what-if` and no other yes. Show the user the settings,
   briefly.
2. Agree on one change: a setting's name and its new value, written as that output writes them.
   If the user described a change, check that it maps onto one setting and value; when it
   doesn't, or the value is unclear, ask. Never guess a folder. For several changes, make them
   one at a time, with steps 2 to 5 for each. Before a switch from several copies to one
   (`multiMachine=false` while it's set to several), ask whether every other copy has been
   retired, so this PC is the only one using dev-home. If not, keep it at several, and stop: a
   copy still in use would go hours without seeing this one's changes.
3. Run `{{PYTHON}} -I {{TOOLKIT_DIR}}/setup.py --configure '<name>=<value>' --what-if`, with the
   setting in single quotes, as step 1's output writes it, such as
   `--configure 'devHome.checkEveryHours=6' --what-if` or
   `--configure 'claudeCode.folders+=~/.claude-second' --what-if`. It shows the exact change and
   makes none. If it prints a `PROBLEM`, show it, then agree on another
   value or stop. If it says the setting is already that way, tell the user, and stop.
4. Show the change, and ask one question: "Make this change?". For `multiMachine`, which every
   copy shares, ask "Make this change, commit, and push it?".
5. On a yes, run the same command without `--what-if`:
   `{{PYTHON}} -I {{TOOLKIT_DIR}}/setup.py --configure '<name>=<value>'`. It makes the change, then
   runs the rest of setup quietly. Pass on what it prints: `SET`, with where it saved the
   change; any `PROBLEM`; and for `multiMachine`, the sync's lines for its commit, as in "Sync".
   After a switch to several copies, it says to run `/dev-home sync` on each other copy: pass
   that on.

## Skills

1. Run
   `{{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/facts.py --skill dev-home --stamp {{SKILL_STAMP}} skills`.
   It only reads files on this PC: no sync, and no network. It prints a `skill:` line for each
   skill, dev-home-toolkit's own first, then the user's own from `{{CONTENT_DIR}}/skills/`, each
   with whose it is, its state, and its summary, in quotes after `summary`, or else its
   description. The state says whether the skill is added to the user's agents on this PC, and if
   not, why, then what it needs that's missing here, such as a program that isn't on the PATH. A
   line may end with the skill's compatibility text. If it prints anything else, show it and
   stop; when it says this skill has changed since you loaded it, the user runs the command again
   to load the new steps.
2. Show the skills in a table: the command that runs each (`/<name>`),
   whose it is, its state in full, and what it's for: its summary word for word, or else one
   short sentence from its description. Below the table, give each compatibility text. When a
   program is missing, add that one installed since the agent started is found only once the
   agent, and any editor it runs in, is restarted. To add a skill to their agents, or take one
   out, the user changes `skills.<name>.addToAgents` (see "Configure"). If the user has none of
   their own, say where one goes: `{{CONTENT_DIR}}/skills/<name>/SKILL.md`. The list is this PC's
   copy, so a skill added on another PC shows up after the next sync.

## Check handoffs

Read all of `{{SKILL_DIR}}/check-handoffs.md`, which holds this command's steps, and follow it.
