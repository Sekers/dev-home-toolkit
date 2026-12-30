# Handoffs

These read and update the current project's handoff, which lives in your dev-home. The exact
steps agents follow are in the skill itself:
[`SKILL.md`](../../templates/skills/handoff/built/SKILL.md), with the steps for `update` and `issue` in
[`update-issue.md`](../../templates/skills/handoff/update-issue.md), and for `audit` in
[`audit.md`](../../templates/skills/handoff/audit.md).

| Command | What it does |
| --- | --- |
| `/handoff` | Syncs your dev-home, then summarizes this project's handoff, starting with Next up, with a link to the file. Right after Next up, it gives any step this PC needs before you work there, such as rebuilding a program after a change made on another PC. If the project has commits since the one the handoff last checked, it says how many and what they cover. If this copy of the project lacks commits that check had, it says to pull first. When Next up is empty or no longer fits, it ends with what it would start with and why, and saves none of that. |
| `/handoff <question>` | The same, then answers the question. |
| `/handoff update` | Brings the whole handoff up to date, including what this session decided, built, changed, and learned, and lists where each went so you can spot a gap. Checks each commit since the last update against the handoff, and says which items each one changed. Keeps Next up current, and suggests a new one when the plan should change. Removes records a later session won't need from what it changes, and lists them. Its report starts by saying whether you're ready for a new session (see [Starting a new session](#starting-a-new-session)), and ends with any ideas of the agent's own, which it adds only if you pick them. |
| `/handoff update <text>` | The same, with your text worked in, in any words. The text can also set, add to, or clear Next up. |
| `/handoff next` | Shows Next up. When it's empty or no longer fits, suggests what to start with. |
| `/handoff next <text>` | Replaces Next up. Nothing else changes. |
| `/handoff next clear` | Empties Next up. |
| `/handoff issue` | Lists the items that could become GitHub issues. |
| `/handoff issue <item>` | Files an item as an issue in the project's GitHub repo, and replaces the item with a link to it, keeping any notes the issue couldn't hold. For projects on GitHub, with `gh` signed in. |
| `/handoff audit` | Updates the handoff first, as `/handoff update` does, then has a fresh agent read it as a new session would, then fixes what it can, cleans up, and asks you about the rest. See [Audits](#audits). |
| `/handoff audit <model> <effort>` | The same, on that model or at that effort, or both, such as `/handoff audit sonnet xhigh`. |

A command that changes the handoff saves, commits, and pushes only that file: typing the command
is your go-ahead. Some examples:

| You type | What happens |
| --- | --- |
| `/handoff what's left before the release?` | Summarizes the handoff, then answers. |
| `/handoff update the vendor says the fix ships Friday` | Updates the handoff, with that under Waiting on others. |
| `/handoff update next: release 1.2.0` | Updates the handoff, and Next up becomes "Release 1.2.0". |
| `/handoff next also push the wiki after the release` | Adds that to Next up. |
| `/handoff next clear the old wiki pages` | Next up becomes "Clear the old wiki pages". Only `clear` on its own empties Next up. |
| `/handoff next steps?` | Reads as a question, so the agent answers it and asks before changing anything. |
| `/handoff issue Bugs 1` | Drafts an issue from that item, files it after your yes, and replaces the item with a link. |
| `add B`, after an update lists the agent's ideas | Saves that one, as it was worded, with no second question. |
| `/handoff audit the to-dos` | Reads as a question, so the agent answers it and asks before starting an audit. |

- **A command changes the handoff right away,** and commits and pushes it. So does a request in
  plain words that matches one command exactly, such as "update the handoff"; the agent says
  which command it took it as. Anything else, such as "we should add a to-do for this", gets a
  draft first, ending with "Save, commit, and push this?". A yes covers that one change only,
  never later ones, and "save it" saves without committing. A plan you approved, or a passing
  remark, never changes the handoff.
- **Agents offer an update when the work is done, not in the middle of it.** They bring it up once
  what you asked for is finished with nothing related left for the session, or when you say you're
  stopping or moving to another session or PC. When there's other work to go on with, the question
  offers that too: say yes to go on, or "update" to bring the handoff up to date first. You can
  run `/handoff update` whenever you like. You can have them offer only when you're stopping, or
  never, with [`/dev-home configure`](dev-home.md), such as
  `/dev-home configure stop offering handoff updates`. The setting is "When to offer a handoff
  update" (`skills.handoff.preferences.offerUpdates`), and takes `work-done`, the default,
  `stopping`, or `never`. Each PC has its own. Restart your agents after a change, so they load it.
- **Commits cover only the handoff.** If an update moves an item into your project's own files,
  such as a decision into its AGENTS.md, the agent checks the text, then shows it to you with
  anything it couldn't check, and edits nothing before your yes. Edits for the same commit come as
  one question. Then it asks once to commit and push. Your project's own rules, and your own rules,
  decide how those files are committed; for a decision, the agent asks right after your yes to get
  it onto your project's default branch, and keeps its draft in the handoff until it's there.
- **Questions come one at a time, numbered.** An update or an audit asks one question per
  message, under a line such as **Question 2 of 4**, so you know how many are coming. Questions
  that belong together come one after another. A follow-up your answer brings, such as approving
  exact text, keeps its question's number. When the total changes, such as when an audit's second
  agent finds more to ask, the agent says so. When you turn to something else, it does
  that first, then goes on with the questions.
- **You decide what goes in To do and Bugs.** Without asking, an agent adds only what you asked
  for or decided, work left over from something you approved, and bugs it confirmed. Its own ideas
  come at the very end of an update or audit, five at most, and only the ones you pick go in: say
  `add` and their letters, or `add all`. When there's only one, say `add it`. Say nothing, and none
  do. Each new item says who it's from: `(the user)` for you, `(agent, agreed)` for an idea you
  picked or kept, or `(agent)`. Saving a handoff checks for that, and commits nothing until it's
  there. How you like to work never goes in a handoff: it belongs in your own rules.
- **You decide what's next, and the agent keeps Next up current.** An update removes what's
  finished, even part of a step, whether the session did it or found it done in the project, such
  as in commits it pulled. It writes in what you clearly decided, and corrects words that are out
  of date, such as a version, when what to do and its order stay the same. Its report quotes each
  change, and `/handoff next` changes it back. Any other change to what gets done, or when, is a
  suggestion: the agent shows you the whole Next up as it would read, says why, and saves it only
  after your yes. When it can't tell which kind a change is, it asks. It leaves out what you've put
  off.
- **A handoff keeps only what a later session needs.** Records of what was done, results a newer
  one replaced, what was true before a change, and when something was found or decided stay in
  git history, not the handoff. An update writes none, and removes them from what it changes,
  such as an item or a whole environment's notes, and its report lists what it removed. It keeps
  anything it isn't sure of, and never removes anything from text you approved word for word,
  except in Next up, as above. Records in items no session changes wait for an
  [audit](#audits). Your project's decisions, built or not, and its research go where its
  AGENTS.md says: the agent offers a decision's exact text as soon as it's made. Until you say yes,
  a decision still to build waits in its to-do, and a decision not to build waits in Private notes,
  with a to-do watching for the moment to decide again. A draft the agent wrote for your review that you haven't seen isn't
  kept: its item says what the draft would change and what drafting found. Your own words,
  wording you approved, a draft you've seen but not answered, and anything you ask to keep stay
  word for word, except in Next up.
- **Long items move into further files.** Once an item passes about 100 words (never the State
  line, Next up, or Check results), its details move to a file of their own (an update moves the
  ones it makes too long, and an audit moves the rest) beside `HANDOFF.md`, and the item keeps a
  short summary ending in a `details` link, so a session reads the details only when it needs
  them. The summary keeps any rule that must always be followed. A long environment section moves
  the same way, to `environment-<name>.md`, but any step that environment needs first stays in
  `HANDOFF.md`. In a project whose AGENTS.md says where it records its decisions, a decided design
  that isn't in your project yet, such as one you said no to or asked to keep out for now, is
  drafted as a decision file beside the handoff. The agent offers it at each update until it's on
  your project's default branch, or you say no or where it's waiting, and again once it's built.
  Say no once it's built, and it stays in the handoff, under Private notes. These rules are under
  "Further files" in the handoff skill's
  [`update-issue.md`](../../templates/skills/handoff/update-issue.md).
- **Every handoff has the same sections,** from `templates/skills/handoff/template.md`; the
  handoff skill says what goes in each. The State line at the top is one line: the date of the
  last update and the commit the handoff is up to date with. Check results, right after Next up,
  keeps the latest result of each kind of check, one line each, such as the tests or CI: a new
  run replaces the old one, and a check run once to prove a change isn't kept. `/handoff update`
  brings an older handoff in line, and asks before it moves anything out.
- **Environment notes follow the evidence.** An environment can be a computer, VM, container,
  remote server, or cloud service. An agent normally updates the environment it's working in,
  but it can update another environment when it has reliable evidence about it, such as your
  report, output from there, direct inspection, or a project-wide change. It never infers one
  environment's state from another.
- **Steps a PC needs first.** When a session's work, or a commit made since the last update, means
  that another PC, or any other environment, must do something before you work there, such as
  rebuild a program, the update writes that step in that environment's notes, starting
  `Before work here:`. When it can't tell whether that PC needs the step, it writes what to check
  there first. It also corrects or removes an older step that the work or commit made wrong.
  `/handoff` there gives the step right after Next up. Once the step is done there, or turns out
  not to be needed, the next update there removes it and corrects the notes. A step that every
  session needs, such as in a cloud environment made new each time, stays. An update writes these
  steps only for environments that have a section in the handoff. Each PC gets one at its first
  update there, even with nothing to note yet.
- **Files left on a PC stay out of the handoff.** Sessions leave test scripts, builds, recordings,
  and backups in folders git ignores. The handoff only names the folder, such as your project's
  `temp/`, and a `README.md` there lists what's kept and why. At the end of an update, the agent
  shows you one plan for what isn't on that list, whichever session left it: add it to your
  project, keep it, or delete it. It looks for code worth adding first, and says which code a
  deletion would take along. Nothing is deleted without your yes. What you keep goes on the list,
  so you aren't asked about it again. If a session ends without an update, the next update on that
  PC asks about its files. In a cloud session, though, they're gone once it ends.
- **Issues.** `/handoff issue` lists the items that could become issues, and
  `/handoff issue <item>` files anything you name, decided or not. Agents suggest one on their own
  only if you turn that on (see the next point). Then, after an update, the agent may suggest one
  item, only when filing one really makes sense: a bug, a feature, or an improvement to the
  project's own files, such as tests or docs, never a decision still to make. A bug comes first.
  When more items qualify, it says how many. You can create a GitHub issue for the suggested item,
  skip it (no reminder), have it suggested again next session or in a number of days, or say no
  (never ask again). Whatever you answer, the item stays in the handoff; a new issue turns it into
  a link to the issue. Skip leaves no trace, so the item comes up again only if a later session
  changes it. A reminder or a no marks the item, and the mark is committed and pushed; the question
  says so. No item is suggested twice in one session. Filing always shows you the draft and waits
  for your yes. Then Claude Code or Codex checks the command as your permission mode says: it asks
  you, or, in a mode that decides for you, such as Claude Code's auto mode, its own reviewer
  decides ([how to always be asked](../reference/approvals.md#filing-an-issue)). Issues work for
  projects on GitHub, with `gh` signed in.
- **You choose which items agents suggest as issues,** if any, with
  [`/dev-home configure`](dev-home.md), such as `/dev-home configure offer bugs as issues`. The
  setting is "Which items to offer as GitHub issues" (`skills.handoff.preferences.offerIssues`).
  Unless you change it, it's `none`. Pick `all` for every kind, including any added later, or any
  of these kinds: `bug` for bugs other than security bugs, `security` for security bugs, and
  `feature` for features and other improvements, from To do. Each PC has its own.
  `/handoff issue` lists every kind, whatever you pick.
- **Security bugs come with a warning,** when they're suggested and when you file one: a public
  issue tells everyone about the hole before it's fixed, and GitHub's draft security advisories
  keep it private instead. A security bug is one that could let someone else read, change, or do
  what they shouldn't, or stop it working with crafted input, such as a leak of private data, an
  injection (text that steers an AI agent included), or a way around a sign-in. An item that
  only may be one gets the warning too, and may be suggested even when you haven't picked
  `security`.
- **Closed issues.** Each update checks the issues the handoff links to. An item filed as an
  issue that closed as completed is removed. Another item that tracks that issue, or depends on
  it, such as the bug it fixed, is rewritten around what the fix leaves to do, or removed when
  that's nothing; one that records your decision stays until you answer whether to remove it.
  One closed as a duplicate moves to the original
  issue, which GitHub links back to the duplicate. For one closed as not planned, the agent
  shows who closed it and their last comments, and asks whether to remove the item, link it to
  where the work moved, or keep it. An item can also link related issues that hold part of
  what's known, after "See also:" at the end of the item, when its own issue doesn't link to
  them; those links stay until the item is done, and closing changes nothing for them.
- **How often it checks GitHub depends on how many copies of dev-home you use.** Every handoff
  command syncs first. With dev-home in active use on several copies, such as two PCs, that sync
  checks GitHub every time, so you see your other copies' latest changes. With one, no other copy
  can change dev-home, so it waits a set number of hours after each check, 12 by default, before
  checking again. `/dev-home configure` switches between the two, and sets the hours. See
  [How often a sync checks GitHub](../reference/scripts.md#how-often-a-sync-checks-github).
- **Handoff commands work the same in Claude Code and in Codex,** committing and pushing as
  above. [Commands that run without asking](../reference/approvals.md) says how each agent
  allows dev-home-toolkit's commands without a permission prompt. A file you edit by hand in
  dev-home is committed only with your yes: the next `/handoff` lists it, and offers to commit
  and push it once nobody has touched it for 15 minutes.

## Audits

**`/handoff audit` brings the handoff up to date, then has a second agent read it as a new session
would.** The update goes first, as `/handoff update` does, so the audit checks the handoff as it
stands, this session's work included. Its questions, such as the text of an item to move into
the project's own files, come while the second agent works; in Codex, after it. The second agent
knows nothing about your sessions. It reads the whole handoff, its further files, and the project
files its items point to, then reports every item a new session couldn't act on without asking you: one that's out of
date, one that contradicts another item or your project's files, or one that doesn't say what to
do next, or why. It also lists records no later session needs, and text that belongs in your
project or that you haven't seen yet, in every item and further file. Your agent then checks each
finding, fixes what the handoff or your project's files settle, removes those records, offers to
move into your project what belongs there, cuts drafts you haven't seen down to what they'd
change, commits, and lists what it changed. Then it asks what
only you can answer, one question at a time. It treats Next up as an update does, and never rewords
other text the handoff keeps word for word, such as your own words or text you approved, even to
remove part of it; it asks instead.

**An audit also cleans up.** On its own, it removes finished items it can prove are finished,
merges two that say the same thing, and moves long ones into files of their own. For anything else
it would combine, move somewhere else, or drop, it asks you, up to ten items at a time, and says
in plain words what each one is and why. Answer for the whole group, or say which to keep. What
you keep is marked, so no later audit asks about it again. Say `stop`, or that you'll go on later,
and the rest stays as it is, with the questions left saved under Work in progress so a later
session can ask them. Say `bring back 3`, and it restores that one. An item's age alone is never a
reason: old ones are often yours.

An update fixes what the current session changed, and an audit finds what earlier sessions left
behind, so an audit does both. Neither can find something nobody wrote down. Nothing reminds you
to run one.

**When it's worth running:**

- before someone else, another PC, or another agent picks up the work
- after many sessions since the last audit, or when the handoff has grown long, to clear out
  records in parts no session has changed
- when a session was misled by something wrong in the handoff

**What it costs:** it takes minutes rather than seconds, and costs more than most commands. The
longer the handoff, and the more project files its items name, the more it costs, since the
update it starts with reads the whole handoff. So run one now
and then, not after every update. In Claude Code you can keep working while it runs; in Codex,
the chat waits.

**Choosing a model and effort:** an audit runs on your session's model and effort. To choose
others, name them: `/handoff audit sonnet xhigh`. A model named on its own runs at xhigh. In
Claude Code, on one long handoff, tested on 2026-10-08 with the 5.5 models (newer models and
prices may change this):

- **Opus at medium:** quick and thorough; the best balance of time and results.
- **Sonnet at xhigh:** the most thorough, and about as slow as Opus at xhigh.
- **Haiku at xhigh:** the cheapest by far, but the slowest of the useful choices.
- **Avoid** low or medium effort on Sonnet or Haiku, which missed most problems, and max on any
  model, which was slower and found no more.

No audit found every problem, and two identical audits found different ones, so a second audit
often finds more.

## Starting a new session

**The first line of an update's or audit's report says whether you're ready for a new session,**
and so does its last message, once any questions are answered. When you're not, it says what to do
first. These count against it, and so does a question still waiting:

- work the session started that's still running, such as a subagent or a background command,
  which stops, or reports back only to that session
- a scheduled job, such as a `/loop`, which stops with the session
- a file in the session's temporary folder that the work still needs
- an offer nothing records yet, such as a knowledge candidate
- from git, changes not committed in any of the project's worktrees, stashes, and commits that
  no remote has, on any branch: a new session on the same PC still has them, but one on another
  PC or in the cloud doesn't

When nothing applies, it says yes. An idea you didn't pick never counts against it.

**Some choices reset in every new session,** and the list can't tell them from your saved
settings, so check them yourself. In Claude Code:

- the permission mode: a new session in the terminal starts from your `defaultMode` setting, and
  the VS Code extension keeps the last of Manual, Accept edits, or Auto, but not Plan or Bypass
- permissions you gave for one session only, such as "allow all edits during this session"
- a model or effort you picked for one session only, and max effort, unless an environment
  variable sets it
- folders added with `/add-dir` without remembering them
- the session's scratchpad folder

To go back to an earlier session, run `/resume` in Claude Code. It keeps sessions for 30 days,
unless the `cleanupPeriodDays` setting says otherwise, and brings back the conversation, its
model, and its scheduled jobs, but not its background commands or added folders. In Codex, run
`codex resume`.

## Where handoffs are kept

The handoff skill finds each project's handoff from the address the repo syncs with (its
`origin`). When that address names another computer, the handoff is the same on every PC with the
repo, whatever its folder is called. Anything else has a handoff on each PC of its own.

| Project | Its handoff in dev-home |
| --- | --- |
| On GitHub | `handoffs/github/<owner>/<repo>/` |
| On GitLab | `handoffs/gitlab/<group>/<project>/` (subgroups add levels) |
| On Bitbucket | `handoffs/bitbucket/<workspace>/<repo>/` |
| On Azure DevOps | `handoffs/azure-devops/<org>/<project>/<repo>/` |
| On any other server, or a network share | `handoffs/other/<server>/<path>/`, such as `handoffs/other/git.example.com/team/app/` |
| Anything else: a folder outside git, a repo with no remote, or one whose remote is a folder on this PC, or one on this PC's WSL or `localhost` | `handoffs/pcs/<pc>/<folder>-<code>/` |

A handoff under `pcs/` is used only on that PC, unless you share it: dev-home syncs it, but no
other PC's sessions go by it. `<pc>` is the PC's name, written as `rules/pcs/` writes it, and
`<code>` is made from the folder's full path, so two folders with the same name get handoffs of
their own, and a folder gets the same one however you reach it, such as through a link, or with its
drive letter in either case. A remote on a mapped drive, such as `Z:`, counts as a folder on this
PC, since the same letter can mean another place on another PC.

A project whose folder would be too long for every PC to open keeps the folders above its last
one, such as the owner's on GitHub, and only the last is cut to fit, then ended with a code made
from the project's full name, so two long names that start the same still get folders of their
own. On GitHub, that happens only past 61 characters of owner and repository together. When the
folders above leave no room at all, as long Azure DevOps or GitLab names can, the last folder
joins the one above it, with a hyphen, only as far as it must. The full name stays in use
everywhere else, such as in commit messages and the issues the skill files. A folder under `pcs/`
already ends with its code, so only the folder's name before it is cut.

### When a project is renamed or moved

A project's path in dev-home changes when its repo is renamed, transferred, or published for the
first time, or its folder moves. So when there's no handoff at a project's path, a script looks for
an earlier one of its own before the agent offers to create one. It asks before it changes anything,
then commits and pushes.

| What the script finds | What the agent offers |
| --- | --- |
| Nothing | To create a handoff. You can also name an earlier one yourself. |
| This repo's handoff, under its old name | To move it here, with its further files. |
| This repo's handoff, moved already, while this clone still has the repo's old address | To give the clone the new address. Nothing moves back. |
| One that may be this project's, such as for a folder of the same name on another PC | It shows you what helps to tell: where both folders are, when the handoff was updated, its first to-dos, and how many of the files it names are in this folder. You say whether it's this project's. |

It looks on your PC first: at dev-home's history, at the commits your handoffs name, and at the
names of the folders they're for. Only for a repo on GitHub, and only when it finds something, does
it ask GitHub whether both are the same repo. Two repos that share history, such as a fork and its
original, aren't. On another host, or when GitHub can't be reached, you decide.

GitHub lets a new repo take a renamed one's old name. When your clone lacks the commit its handoff
was last checked against, every `/handoff` command also asks GitHub whether the handoff is still
this repo's, before it uses or changes it. If it's the other repo's, the agent offers to move it
there and create a new one here.

What tells a project apart is in a small `project.json` beside its handoff, for a repo on GitHub or
a folder under `pcs/`: the repo's permanent ID on GitHub, which a rename doesn't change, or where
the folder is, written from your home folder, such as `~/Documents/Notes`. When GitHub can't be
reached, or you aren't signed in to `gh`, a new handoff is made without the ID.

To check every project's handoff at once, such as for repos you've since deleted, run
[`/dev-home check-handoffs`](dev-home.md#checking-your-handoffs). It also saves the IDs that are
missing.

### One folder on two PCs

A folder that isn't in a repo on a server can still be on two PCs, such as when OneDrive, Dropbox,
or another program keeps it in sync. When you run `/handoff` in it on the second PC, the agent finds
the first PC's handoff by the folder's name, or for a git repo by its commits, and asks whether it's
the same folder. Say it is, and both PCs use the one handoff from then on. Each PC's own facts still
go under its name in the handoff's Environments.

A matching name or path proves nothing: two PCs can each have a `~/Documents/Notes` of their own.
If you share one by mistake, ask the agent to stop sharing it. What was written there meanwhile
stays until you take it out. The handoff can also reach a PC before your sync program has brought
the files it describes.
