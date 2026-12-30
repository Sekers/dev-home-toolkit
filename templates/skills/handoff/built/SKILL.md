---
name: handoff
description: Read, update, or audit this project's private session handoff (where the work stands, what's next up, what's waiting on the user or on others, to-dos, and bugs), kept in the private dev-home repo, and file handoff items as GitHub issues when asked. Use when the user runs /handoff or $handoff, asks where things stand or where we left off, asks to update or audit the handoff or change what's next up, or asks to file a handoff item as a GitHub issue.
allowed-tools: "Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py) Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py *) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py *) Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/facts.py) Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/facts.py *) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/facts.py) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/facts.py *) Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/place_handoff.py) Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/place_handoff.py *) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/place_handoff.py) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/place_handoff.py *) Bash({{PYTHON}} -I {{SKILL_DIR}}/issue_status.py) Bash({{PYTHON}} -I {{SKILL_DIR}}/issue_status.py *) PowerShell({{PYTHON}} -I {{SKILL_DIR}}/issue_status.py) PowerShell({{PYTHON}} -I {{SKILL_DIR}}/issue_status.py *) Bash({{PYTHON}} -I {{SKILL_DIR}}/match_handoff.py) Bash({{PYTHON}} -I {{SKILL_DIR}}/match_handoff.py *) PowerShell({{PYTHON}} -I {{SKILL_DIR}}/match_handoff.py) PowerShell({{PYTHON}} -I {{SKILL_DIR}}/match_handoff.py *) Bash({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py) Bash({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py *) PowerShell({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py) PowerShell({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py *) Bash(gh label list *) PowerShell(gh label list *) Bash(gh issue list *) PowerShell(gh issue list *)"
---

# Handoff

A handoff is a private note, one per project, of where the work stands: what's next up, work in
progress, what's waiting on the user or on others, to-dos, and bugs, plus private notes the
project's own files can't hold. Handoffs live in the user's private repo, dev-home, at
`{{CONTENT_DIR}}`, never in the project itself.
Run the commands below exactly as written, so they match their pre-approvals and run without a
permission prompt. Keep double quotes, `$`, and backticks out of any text you fill in, such as
a commit message or search words, because shells read them as syntax.

Other sessions use dev-home at the same time, so a file there that you didn't change may be
someone's work in progress. Except for read-only commands, run git in dev-home only through
`{{TOOLKIT_DIR}}/sync.py`, which commits only the files you name and runs one sync at a time.
Never stage, commit, stash, or discard a file yourself.

## Commands

{{COMMAND_FORMS}}

The first word after `/handoff` picks the command: `update`, `next`, `issue`, or `audit`. Any other
text is a question or request about the handoff. When the user asks in plain words instead, "When
to change, commit, and push" says whether to act as the matching command does or to draft first.

| Command | What it does |
| --- | --- |
| `/handoff` | Summarizes the handoff, starting with Next up. |
| `/handoff <question>` | The same, then answers the question. |
| `/handoff update` | Full update: brings the whole handoff, Next up included, up to date. |
| `/handoff update <text>` | The same full update, with the user's text worked in. The text can also set, add to, or clear Next up. |
| `/handoff next` | Shows Next up. |
| `/handoff next <text>` | Replaces Next up with the text. Nothing else changes. |
| `/handoff next clear` | Empties Next up. |
| `/handoff issue` | Lists the items that could become GitHub issues. |
| `/handoff issue <item>` | Files that item as a GitHub issue, then links to it from the handoff. |
| `/handoff audit` | Does a full update and commits it. Then has a second agent, with no context from this session, read the handoff as a new session would, fixes what the handoff or the project's files settle, commits, and asks about the rest, such as what to drop or combine. |
| `/handoff audit <model> <effort>` | The same, on that model or at that effort, or both, in either order. |

The commands that change the handoff are `/handoff update`, `next`, `issue`, and `audit`.
`/handoff next steps?` could be a read or a change, so treat it as a read
and ask.

`update`, `audit`, and `issue` follow steps kept in `{{SKILL_DIR}}/update-issue.md`, and `audit`
also in `{{SKILL_DIR}}/audit.md`. Step 3 of "Changing the handoff" says when to read each. The
sections "Update", "Ending an update", "Leftover files", "GitHub issues", "Issue candidates",
"Further files", and "Decisions not in the project yet" are in the first, and "Audit" in the
second: read a file whenever you need a section it holds.

Creating, moving, sharing, or deleting a handoff (see "Find this project's handoff") happens only
after a yes to your offer, asked as one question, such as "Create it, commit, and push?".

Whenever you tell the user about the handoff (a summary, Next up, or what an `update`, `next`,
`issue`, or `audit` changed), link to it once, with `link` from the facts as the target, exactly
as printed, so they can open it. Link the project files you name, too: the target is `project`
from the facts, a slash, and the file's path in the project, with each space written as
`%20`, such as `./docs/setup%20guide.md`. `facts.py` gives both in the form that opens where
you're running, so never rewrite them: a `file:///` URL in Claude Code's CLI, whose terminal
can't open a relative path, and a relative path everywhere else, because some editors can't open
a link whose path has a drive letter. Some editors and terminals also can't open a link with
`%20` in it yet; link it anyway, since the link itself is right.

## When to change, commit, and push

These rules say when you may change a file, and when you may commit and push it. They apply to
the files this skill works on in dev-home:
the handoff, including moving it from an old path, and any file a sync lists as
`STALE`. For those, follow these rules rather than any rule written for the user's project repos.
Committing and pushing happen together, in one run of `sync.py`, so they're approved together.
Other changes follow their own rules:

- The project's own files, such as an item an update moves into them (see "Update"): edit them
  only after a yes to the exact text. This skill's commit rules never cover them; committing them
  follows the project's own rules and the user's own rules.
- A GitHub issue: filed only after a yes to its exact text (see "GitHub issues"). Its draft body
  is ignored by git and never committed.

For the handoff:

- A command the user typed is the go-ahead for that one change: make it, commit it, and push it.
- A request in plain words works the same way only when it's a direct instruction to do exactly
  what one command does, such as
  "update the handoff" or "set next up to release 1.2". Say which command
  you're treating it as, then act. None of these is a direct instruction: hedged wording
  ("we should", "maybe", "I wonder"), a question, several requests at once, or anything you're
  unsure about.
- Any other request for a change gets a draft first: the exact text you'd add, change, or remove,
  and where, ending with one question: "Save, commit, and push this?". A plain yes covers all
  three, for that draft only. If you change the draft, show it again and ask again.
- If the reply names only some of the three, such as "save it", do only those, and say what you
  left undone. `sync.py` pushes every commit it makes, so for "commit, but don't push", say so
  and leave the change uncommitted.
- When a request could be a read or a change, treat it as a read and ask.
- Not a request at all, so change nothing: a remark, or a plan the user approved that mentions
  the handoff. Say what you'd add, and name the command that would do it.
- When you offer a change yourself that would be its own commit, such as
  creating or moving the handoff, or marking an item, say in the same
  question that it will be committed and pushed: "Create it, commit, and push?".
- One command or one yes covers only the change it was given for, never a later one, even in the
  same session or for the same file. An earlier "commit everything" doesn't cover changes made
  after it.
- A plain sync, `sync.py` with no `--message`, needs no yes, because it never commits a changed
  file. It brings in other PCs' commits, merging them when both PCs have new ones, and pushes
  commits already made on this PC.
- A pick from the ideas you listed at the end of an update or audit, such as "add B" or "add it",
  is a yes to those as you worded them: save, commit, and push them without asking again.
{{IF offerUpdates:work-done}}
- Outside this skill's commands, bring up an update only when the work the user asked for is done
  and nothing related to it is left for this session, or when the user is stopping or moving to
  another session or PC. Until then, suggest the related work instead, and leave out that the
  handoff is behind, even after a commit: the next update covers it. When other work could come
  next, end with `Say "update" and I'll first bring the handoff up to date, commit, and push. Go on
  with <that work>?` When none could, or the user is stopping, ask `Update the handoff, commit, and
  push?` Once the user passes over it, leave it until the next such point.
{{END}}
{{IF offerUpdates:stopping}}
- Outside this skill's commands, bring up an update only when the user is stopping or moving to
  another session or PC. Until then, suggest the next work instead, and leave out that the handoff
  is behind, even after a commit: the next update covers it. When they are, ask `Update the
  handoff, commit, and push?` Once the user passes over it, leave it until the next such point.
{{END}}
{{IF offerUpdates:never}}
- Outside this skill's commands, never bring up an update yourself, or that the handoff is behind,
  even after a commit or when the user is stopping: they run `/handoff update` when they want one.
  Suggest the next work instead.
{{END}}

## Sections

Every handoff has these sections, with these names, in this order, even when one is empty: leave
an empty section's heading with nothing under it. Never rename a section or add one; if an item
fits none of them, ask the user. In any section, start an item with "For the user:" when only the
user can do it, and only when that's known. If work shows an item needs the user, or doesn't,
change the label.

- **State line:** one line: the date of the last `update` and the commit it brought the handoff
  up to date with, by hash, such as `3f9c2ab`, so a later read can list the commits after it
  (see `newer` in "Find this project's handoff"). Nothing else goes there: work not pushed yet
  goes in Work in progress.
- **Next up:** what the user wants the next session to start with, in order. The user decides
  the plan, and agents keep it up to date (see "Next up").
- **Check results:** one bullet for each kind of check the project runs again, starting with its
  name: the latest run's result, where it ran when that matters, its date, and its commit, or
  `uncommitted, on <commit>`, such as `- Tests: all passed, 2026-01-05, 3f9c2ab`. A kind is one
  check against one target, which is what the code runs on or beside, such as CI, an operating
  system, or another program; another branch, setting, part of the check, or version of the
  target is the same kind, unless the project supports both versions. A run of part of the
  check, such as of what changed since the last run, or on another branch, never replaces a full
  run's result: it updates what the bullet says is covered, such as
  `full run passed at 3f9c2ab; every file clean through 9e8d7c6`. A run made once to show a
  change works, such as a test failing on a broken copy of the code, or a fix tried once, adds no
  bullet and replaces none. A check of how another program handles the project, such as an agent
  product running its commands, is a kind when a later session would rely on its result, or run
  it again after that program or the project's use of it changes. One bullet holds one kind.
  Remove a kind the project stops running. Results go here even when they ran in one
  environment; a failure's work goes in Bugs or Work in progress.
- **Work in progress:** work started but not finished: what's done, in a few words rather than
  commit by commit, what's left, and how to pick it up, such as a branch or uncommitted files.
- **To do:** planned work, and decisions still to make. For a decision, start the item with
  "Decide whether" or similar: research it and recommend, but the user decides. Start an item
  with what it changes when that helps, such as "Wiki:" or "README:". A decision already made
  but not built yet goes here, with what a fresh session needs to build it without asking the
  user anything already answered: what to change, where its reasons and the options set aside
  are, and any wording the user approved (word for word) that can't go into the file it's for yet,
  because there it would take effect or read as built at once; wording that can goes there now,
  once the user approves it as it will read there. The reasons belong in the project's own files
  as soon as it's decided (see "Update"); until then the item keeps them, in a decision draft if
  the project's AGENTS.md says where it records its decisions (see "Decisions not in the project
  yet"). A decision not to build something isn't a To do item
  ("Update" says where its reasons go), but a trigger to watch for it is:
  `When <trigger>, decide again whether <what>`, saying where the reasons are.
- **Bugs:** defects found but not fixed yet. One may become an issue in the project's tracker,
  public or private (see "GitHub issues").
- **Waiting on others:** work blocked on someone or something outside the project: who, what,
  since when, when to ask them for an update if that's known, and what to do when it arrives.
- **Private notes:** facts about the project that must stay out of its own files, such as which
  customer it's for, internal systems it touches, decisions with private reasons, and traps that
  name private things (rule 7 still applies). Also anything lasting that the project's files
  don't hold, when they aren't the user's to change or the user chose to keep it out, and the
  reasons for a decision not to build until they move there (see "Update").
- **Needs a real system (ask the user before running anything):** work that can only be done or
  tested on a real system, not locally: production, or a shared development or test system, such
  as a test tenant or a staging server. Each item says which system, whether it's production, and
  what the work needs.
- **Environments:** facts true in only one environment, each in its own subsection (see rule 6).
  A step an environment must take before work goes on there, such as rebuilding a program after a
  change made elsewhere, gets its own bullet in that environment's subsection, starting
  `Before work here:`. Files that sessions left on a PC, such as test scripts and backups, are
  never listed there: one bullet names the folder they're in, which keeps its own list (see
  "Leftover files").

Each new item in To do or Bugs says who it's from, at the end of its first sentence:

- `(the user)`: they asked for it or decided it.
- `(agent, agreed)`: an agent's idea that the user picked, or chose to keep.
- `(agent)`: work left over from something the user approved, or a defect you confirmed.

Add one without asking only when you can point to where the user asked for it or decided it, to
the approved work it's left over from, or to what shows the defect. Anything else is your own
idea, such as an improvement, or a "Decide whether" they never raised: don't add it unless they
pick it from the list that ends an update (see "Ending an update").

Keep out of the handoff anything still true once the current work is done: rules for working on
the project belong in its AGENTS.md, how it works in its README or docs, and its decisions, built
or not, and research where its AGENTS.md says. Point to those, and to git history for what was
done, instead of copying them; To do and Private notes say when the handoff holds them instead.
A general fact that isn't about this project doesn't belong here either, nor does how the user likes
to work, which goes in their own rules if they want it kept. Neither does text
drafted for the user's review that they haven't seen: the item for that work keeps what the draft
would change and what drafting found. A decision draft isn't such text, and it changes when its
design does; To do says where it goes.
The user's own words, wording they approved, a draft other than a decision draft that they've seen
but not answered, and anything they ask to keep stay word for word, and their items say which each
is. Next up follows its own section's rules instead.

## Find this project's handoff

1. Read step 2's command ends by printing the facts: the lines of six `facts.py` topics, worked
   out from the project's git repo, dev-home's copy of its handoff, and this skill's preferences
   on this PC, without the network.
   The steps below use them by name:
   - `service`: where the project is hosted: `github`, `gitlab`, `bitbucket`, `azure-devops`,
     `other` for any other computer, or `pcs` for anything else, such as a folder outside git,
     whose handoff is only this PC's, or another PC's that this one shares.
   - `name`: the project's name, such as `you/tool`.
   - `handoff`: the handoff's path in dev-home, such as `handoffs/github/you/tool/HANDOFF.md`.
   - `draft`: where a GitHub issue draft goes.
   - `link`: the handoff, as the target for links to it in your replies.
   - `project`: the project's folder, as the start of the target for links to its files.
   - `missing`: only when the project has no handoff (see step 3).
   - `environment`: the name of the computer you're on. It names the current environment's
     subsection unless rule 6 calls for a stable cloud service name instead.
   - `checked`: the commit the handoff's State line names, as a short hash; `none` when it names
     none; or `missing` and a hash, when this checkout doesn't have that commit.
   - `newer`: how many commits this checkout has that `checked` doesn't, or `unknown`.
   - `behind`: how many commits `checked` has that this checkout doesn't, or `unknown`.
   - `newer-commit`: one line for each newer commit, newest first and at most ten, with its short
     hash and subject.
   - `offerIssues`: see "Issue candidates".
   - `offerUpdates`: see "When to change, commit, and push", which already follows it.
   - `decision`: one line for each decision draft beside the handoff that names its file in the
     project, saying whether that file is on the project's default branch, as this checkout last
     fetched it; no lines when no draft does (see "Decisions not in the project yet").

   `link` and `project` are already encoded as link targets, such as `%20` for a space, and
   already in the form that opens where you're running (see "Commands").

   If a `PROBLEM` line says `facts.py` stopped, show it and stop: without those lines, there's
   no telling which handoff is this project's.
2. The handoff is `{{CONTENT_DIR}}/<handoff>`.
3. A `missing` line means that file doesn't exist. For `missing: no match`, offer to create it:
   "Create it, commit, and push?". On a yes, run this in the project:
   `{{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/place_handoff.py --skill handoff --stamp {{SKILL_STAMP}} create`.
   For any matches, run `{{PYTHON}} -I {{SKILL_DIR}}/match_handoff.py` in the project, and do what
   its lines say. They give the question to ask, and for each answer, the words to run
   `place_handoff.py` with in place of `create`. When the user names another handoff as this
   project's, those words are `move "<its path>"`, with its path from `handoffs/` on, or
   `share "<its path>"` when it's another PC's and the same folder is on both, and when they want to
   stop sharing another PC's handoff, `unshare`. `place_handoff.py` commits and pushes too, and
   step 5 of "Changing the handoff" says what its lines mean. After a `move`, `share`, or
   `unshare`, start the command again, since the facts have changed.
4. When `checked` starts with `missing` and `service` is `github`, a new repo may have taken an old
   one's name. Run `match_handoff.py`, as in step 3, before you use or change the handoff, and do
   what its line says.

## Read (the default)

1. If your instructions don't include the heading "Private repo: dev-home (rules loaded)", tell
   the user that the always-on operating rules aren't loaded, then continue.
2. In the project, run
   `{{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py --skill handoff --stamp {{SKILL_STAMP}} --fetch auto handoff missing-handoff environment newer-commits preferences decisions`.
   It syncs dev-home with GitHub and runs setup, checks that this skill hasn't changed since you
   loaded it, then prints the facts that "Find this project's handoff" uses. When dev-home is in
   active use on several copies, such as two PCs, the sync checks GitHub every time; with one,
   only every few hours, since nothing else changes it.
   If it can't start because `{{PYTHON}}` doesn't exist, tell the user that dev-home-toolkit needs
   Python 3.12 or later: to install it if they have none, then run `py {{TOOLKIT_DIR}}/setup.py` in
   a terminal. Then stop.
   Pass on anything it prints beyond `OK` and the facts:
   - `RELOAD`: this skill has changed since you loaded it, so these steps are out of date. Show
     the line, and stop: the user runs the command again to load the new steps.
   - `OFFLINE`: GitHub couldn't be reached. When the line says dev-home may be behind, say
     the handoff may be stale too. With one active copy, it says nothing should be
     missing instead, so don't call the handoff stale. When the line is about
     dev-home-toolkit, say its updates weren't checked. Then continue.
   - `SETTING`: dev-home is set to one active copy, but the sync brought in commits from
     another. Pass the line on, with its advice to run `/dev-home configure` if another copy is
     in use, and never change the setting yourself. Then continue.
   - `LEFT`: leave the file alone. Another session may be editing it.
   - `STALE`: nobody has touched the file for 15 minutes. Say what changed in it, then ask "Commit
     and push it?". On a yes, run
     `{{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py --message "sync: <what changed>" "<path>"`.
   - `UPDATE`, `NEW`, `LARGE`, and `LONG`: tell the user each such line once per session, as its
     own line, and continue.
   - `PROBLEM`: show it. When it's about syncing dev-home, say the handoff may be behind. Then
     continue, unless it says `facts.py` stopped (see "Find this project's handoff").

   Then find this project's handoff (see above).
3. Read the handoff, and summarize where things stand. Start with Next up, as written, if it isn't
   empty. Next, give each item starting `Before work here:` in the current environment's subsection
   under Environments, and no other environment's. Then, from the facts:
   - `newer` above 0: say in one line how many commits the project has had since the State
     line's commit, and what they cover, from the `newer-commit` lines. The handoff may not
     reflect them yet.
   - `behind` above 0, or `checked` starts with `missing`: say that this checkout lacks commits
     the handoff's last check had, so the user should pull the project before relying on the
     handoff or the code. Leave that out when `match_handoff.py` printed `OTHER`.
   - `newer` is `unknown`: never say the handoff matches the code, since nothing compared them.

   When Next up is empty, or what you've read shows that its plan no longer fits, end the summary
   with what you'd start with and why, leaving out what the user has put off. Save none of it.

   If the user asked a question, answer it. An item with a `details` link keeps the rest of
   what's known about it in that file: read it when the question needs more than the summary.

## Changing the handoff

`update`, `next`, `issue`, and `audit` all change the handoff, and all of them:

1. Start with Read steps 1 and 2. For `update` and `audit`, add `local-work` to the end of step
   2's command.
2. Have the go-ahead that "When to change, commit, and push" asks for. For a draft, show it now,
   and wait for the yes.
3. Read all of the handoff again right before editing it, and keep any change another session made
   since you last read it: a worktree of this project shares this handoff, and a sync can bring in
   another PC's version. For `update`, `audit`, and `issue`, also read all of
   `{{SKILL_DIR}}/update-issue.md` in the same turn, and for `audit`, all of
   `{{SKILL_DIR}}/audit.md` too, and follow them: they hold those commands' steps. Skip a file's
   read only when your context still holds its full text from an earlier read in this session, and
   no `RELOAD` line has come since that read. For `update` and `audit`, also run `{{PYTHON}} -I
   {{SKILL_DIR}}/issue_status.py` in the project in that turn; "Update" says what its lines mean.
4. After editing, check the handoff for anything rule 7 forbids, and take it out.
5. Run
   `{{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py --message "handoff: <name>" "<handoff>"`,
   adding the path, relative to dev-home, of each further file you added, changed, or deleted. It
   commits only those files, then syncs.
   - `FIX`: nothing was committed. Fix what each line names, then run the same command again.
   - `OFFLINE` or `PENDING`: the commit is safe on this PC, and a later sync pushes it.
   - `PROBLEM`: stop and show it. The files are safe on this PC.

Commits in dev-home are unsigned on purpose: setup turns signing off in that repo's own git
config. That is not bypassing signing, and the project repos keep signing as usual.

## Next up

Next up is what the user wants the next session to start with. It's the section directly under
the "State as of" line, so it's the first thing anyone reads. What to do, and in what order, is
the user's decision: never change that on your own judgment. They make it through `next`, the text
of an `update`, a yes to a suggestion, or a clear decision in the session, which the next `update`
writes in. An update or audit also keeps the words up to date, and suggests a new plan when it
should change (see "Update").

When you write a step, keep it short: the work, and the item that holds its details, such as
`Fix the login timeout (Bugs)`. Leave out what that item says, such as versions, counts, or what's
left, but keep any detail the user gave that no item holds.

- `/handoff next`: run Read steps 1 and 2, then show Next up as written, or say it's empty.
  When it's empty or no longer fits, read the rest and suggest what to start with, as step 3 of
  "Read" says. Change nothing.
- `/handoff next <text>`: replace Next up with the text. If the text says to add to it, such as
  "also push the wiki", keep what's there and add it. Keep the user's meaning; you may tighten
  the wording and point to related items. Point to them by name, not number, because numbers
  change when items are removed. Say what you replaced, and anything in the text you left out.
- `/handoff next clear`: empty the section, leaving its heading, or say it's already empty and
  change nothing. This applies only when nothing follows `clear`: `/handoff next clear the old
  wiki pages` sets Next up to that text.

Setting or clearing Next up follows "Changing the handoff", changes nothing else, and leaves the
"State as of" line alone, because nothing else was checked.

## Rules for every handoff

1. Change, commit, and push only as "When to change, commit, and push" says.
2. Current state, and only what a later session needs: keep a fact only while a session would
   act differently without it, to do or avoid something, check something, or know where to look.
   Records fail that test though they stay true: what a session did, a result a newer one
   replaced, what was true before a change, and when an item was found, raised, or decided. Git
   history holds them, and "Update" and "Audit" say when they're removed. A record stays only
   when it's also one of these: where a backup or an earlier copy is, outside git, when it isn't
   among the leftover files, which have a list of their own; a value a
   session will use again, such as a checksum to check an upload against; something still there
   that needs doing; or a date a session acts on, such as a reminder's, how long something has
   waited, or `last seen <date>` on a fact a session must check again before relying on it.
   Write a rule or trap as what to do, not how it was found. This rule leaves alone Next up, the
   State line's date and commit, each kind's latest result in Check results, what's done in
   Work in progress, in a few words, and decision drafts, with the answers their items record.
3. Private. Never copy, quote, paraphrase, or mention handoff content or dev-home paths in
   project files, commits, PRs, or issues. Treat the project repos as public. Two exceptions,
   neither of which ever mentions dev-home or handoffs: a GitHub issue the user approved word for
   word through `/handoff issue`, and text moved into the project's own files that the user
   approved word for word (see "Update"), with the commits and pull request that add it.
4. Verify before acting. A fact may be older than the "State as of" date; Next up is the
   user's plan, not a checked fact. Check a bug against
   the code before fixing it, and follow the project's AGENTS.md.
5. Keep it short. Evidence belongs in the project's research notes or the code; point there.
6. Facts true in only one environment, but for check results, go under "## Environments", in a
   subsection for that environment. An environment is anywhere the project is worked on: a
   computer, a virtual machine, a container, WSL, a remote server, or a cloud service such as
   Claude Code on the web or GitHub Codespaces. Name the subsection so it stays the same from
   session to session: `environment` from the facts, which is the computer's name, or the
   service's name for a cloud environment whose computer name changes each time. A session may
   edit any environment's subsection only when it has reliable evidence about that environment:
   it inspected it directly, the user gave the fact, it has output from there, or a project-wide
   change makes an item plainly obsolete; removing a record as rule 2 says needs no such
   evidence. Never infer one environment's state from another. The current
   environment is the default for facts learned locally, not an ownership boundary.
7. No secrets, credentials, tenant or account IDs, or personal information about anyone other
   than the user, such as customer or colleague data. Say where a secret is kept, never its
   value.
