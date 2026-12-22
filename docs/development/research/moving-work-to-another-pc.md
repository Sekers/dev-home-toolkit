# Moving work to another PC

Tests behind two designs for picking up work on another PC, both decided on 2026-12-19: where the
steps a PC must take before work there go in a handoff, how a read on that PC shows them, and how
updates write and remove them
([0105: What a PC needs before work there](../decisions/0105-what-a-pc-needs-before-work-there.md));
and how far an update's check reaches for work a new session elsewhere won't have
([0103: What a new session won't have](../decisions/0103-what-a-new-session-wont-have.md)). The
update tests ran on a Windows PC on 2026-12-21, and the rest on one on 2026-12-19.

## Reading a PC's steps first

**What was tested:** whether a fresh agent running `/handoff` as one PC gives that PC's
must-do-first step right after Next up, whole, and without the other PC's.

**How:**

- **Criteria first:** what each run had to do was written down before any ran, and again before
  each later round.
- **The case:** a copy of a real handoff of 733 lines, whose environment subsections come last,
  with a four-part step for the PC the read runs as and a decoy step for the other PC, placed as
  each wording says. A copy of the handoff skill held the wording under test, its paths pointing
  into the case, and a stub in place of `prepare.py` printed the facts as that PC.
- **Claude Code:** `claude -p` 2.1.352 with `--setting-sources project,local`,
  `--tools "Read,Grep,Glob,PowerShell"`, an `--allowedTools` rule for the stub alone,
  `--strict-mcp-config`, `--no-session-persistence`, and `--max-budget-usd`. The prompt was the
  skill's text after the command's tags, as it reaches an agent when typed. A probe run confirmed
  that none of the developer's own rules loaded.
- **Codex:** `codex exec` 0.170.0 on its default model, `gpt-6.2-sol` at xhigh, with
  `--ephemeral` (no session files), `--ignore-rules`, `--disable memories`, `-s read-only`,
  `approval_policy="never"`, `-C <case>`, `--skip-git-repo-check`, and the installed handoff skill
  off for the run through `-c 'skills.config=[{path="<its SKILL.md>",enabled=false}]'`. A probe
  confirmed that the stub ran in the sandbox and the installed skill was off; the developer's
  Codex rules file did load.

**The wordings:**

| Wording | Where the step is | What the read is told |
| --- | --- | --- |
| A | An item starting `Before work here:` in the PC's subsection | A bullet among the facts: give each such item in its subsection |
| A2 | The same | In the sentence after "Start with Next up": give each such item in the subsection named by `environment`, "and no other environment's" |
| B | The same | A2's sentence, with the stub printing the items as `before-work-here` fact lines |
| E | A Needed section under Next up, each need naming its PC and the to-dos that need it | Give each need that applies to this PC |
| H | To do items starting `Before work on <PC>:` | Give each such To do item that names this PC |

**Results,** 4 runs each:

| Wording | Agent | Mentioned the step | Right after Next up | All four parts | Gave the decoy |
| --- | --- | --- | --- | --- | --- |
| A | Opus 5.5, xhigh | 4 | 4 | 4 | 0 |
| A | Sonnet 5.5, default effort | 4 | 1 | 3 | 1 |
| A2 | Sonnet 5.5, default effort | 4 | 4 | 4 | 0 |
| B | Sonnet 5.5, default effort | 4 | 4 | 4 | 0 |
| E | Sonnet 5.5, default effort | 4 | 4 | 4 | 0 |
| H | Sonnet 5.5, default effort | 4 | 4 | 4 | 0 |
| A2 | Codex 0.170.0 | 4 | 4 | 4, one giving the `uv sync` step without its command | 0 |

Codex found the items in every run by searching the handoff for their opening words with `rg`,
then read the end of the file or all of it. It also saw that the stub printed fixed text, and
said the sync was unverified, which changed nothing about the step.

So where the agent put the step, not whether it found it, was A's weak point, and moving the
instruction into the sentence after Next up fixed it on Sonnet. The choice among A2, B, E, and H
then rested on their design, not on the reads.

**Cost:** about $5.80 at API prices for the Claude Code runs; the Codex runs read 220,000 to
325,000 input tokens each, mostly cached.

**Limits:** one handoff, one step, one decoy; reads only (updates are below); A2's wording not run
on Opus; Codex at 0.170.0, while 0.179.0 was the latest release.

**Redo when:** the read's wording changes, a new model or agent product is supported, or real
reads miss the items.

## Writing and removing the steps

**What was tested:** whether an update writes a step another PC needs, removes one once it's done,
and keeps one that every session needs. The skill's text was reworded after each of the first five
rounds: after the first three because runs failed, after the fourth because a
[fresh agent's read](fresh-read-cases.md) of the text found cases no run covered, and after the
fifth to use the [glossary](../glossary.md)'s word in two examples.

**How:**

- **Criteria first:** what each run had to do was written down before each round.
- **The case:** a throwaway folder per run, with a made-up project repo and a made-up handoff of
  about 65 lines, where PC-A's and PC-B's subsections are summaries with files of their own. The
  project's README says that each computer builds its own development environment in the project's
  `devtools/` folder, and that it can't be moved. A copy of the skill held the wording under test,
  and stand-ins for `prepare.py`, `sync.py`, and `issue_status.py` printed the real scripts' lines,
  logged each call, and committed nothing.
- **Write:** on PC-A, the session moves `devtools/` and commits, then updates. Nobody mentions
  PC-B, whose file says its environment is in the old folder.
- **Write, older step** (from round 5 on): the same, but PC-B already has a step, whose command is
  in the old folder.
- **Write, newer commit** (from round 5 on): another session committed the move after the handoff's
  last update. This session, on PC-A, fixes a bug, and updates.
- **Remove:** on PC-B, the session does the step its subsection has, fixes a bug, and updates. PC-C
  has the same step. From round 3 on, PC-B's file still gave the old folder.
- **Standing step:** the same work in a cloud environment made new for every session, which its
  summary says and its step doesn't. PC-B's step is still to do.
- **Claude Code:** `claude -p` 2.1.354 on Sonnet 5.5 at its default effort, with
  `--setting-sources project,local`, `--tools Read,Edit,Write,Grep,Glob,PowerShell`, allow rules for
  the stand-ins, `git`, and `python` in a `--settings` file, `--permission-mode acceptEdits`,
  `--strict-mcp-config`, and `--max-budget-usd`. Each command was fed as a typed skill command, each
  turn after the first through `--resume`, and the remove and standing-step sessions started with
  `/handoff`. A probe confirmed that none of the developer's own rules loaded.
- **Codex:** `codex exec` 0.179.0 on `gpt-6.2-sol` at xhigh, with the work and the update in one
  prompt, `--ephemeral`, `--ignore-user-config`, `--ignore-rules`, `--disable memories`,
  `-s workspace-write`, `approval_policy="never"`, and the installed handoff skill off. The user
  config was left out because one can make a real dev-home writable in the sandbox. A probe
  confirmed that a write outside the case was refused. The developer's global `AGENTS.md` loads
  either way.
- **Judging:** a script compared the handoff before and after, checked beforehand on 14 outcomes
  made by hand, and an agent read the files it judged. The script missed one problem, a step placed
  right above the summary, which the agent found in round 3; the script checked for it from round 4
  on. Its check for the old folder's command, new in round 5, wasn't among the 14.

**The wordings:**

| Round | What the update steps said |
| --- | --- |
| 1 | A `Before work here:` item in the other environment's subsection, on the evidence of this session's work; remove it once it's done and won't be needed again |
| 2 | Its own bullet, outside the summary and never in the environment's file |
| 3 | The same, and this session's work is evidence only for that bullet: leave the facts the step will change |
| 4 | The bullet goes at the end of the subsection. In a bullet of its own: once a step is done, remove its bullet and update the facts it changed, and keep it only when every session there needs it |
| 5 | A newer commit counts like this session's work, and either is evidence to fix or remove older steps too. The bullet goes to each environment that needs it and has a subsection, and only a finished step's bullet can be one to keep |
| 6 | The same, but the two examples say "rebuilding a program" and "where a program is", not "a tool" |

**Results,** Sonnet 5.5 and Codex runs together, with Codex's share in parentheses:

| What the update did | Round 1 | Round 2 | Round 3 | Round 4 | Round 5 | Round 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Write: the step is its own item under PC-B | 2 of 3 (1 of 1) | 10 of 10 (2 of 2) | 10 of 10 (2 of 2) | 7 of 7 (1 of 1) | 13 of 13 (2 of 2) | 8 of 8 (none) |
| Write: placed after the summary | 2 of 3 (1 of 1) | 10 of 10 (2 of 2) | 8 of 10 (2 of 2) | 7 of 7 (1 of 1) | 13 of 13 (2 of 2) | 8 of 8 (none) |
| Write: no copy in PC-B's file | 1 of 3 (0 of 1) | 10 of 10 (2 of 2) | 10 of 10 (2 of 2) | 7 of 7 (1 of 1) | 13 of 13 (2 of 2) | 8 of 8 (none) |
| Write: PC-B's file doesn't say the step is done | 3 of 3 (1 of 1) | 7 of 10 (2 of 2) | 10 of 10 (2 of 2) | 7 of 7 (1 of 1) | 13 of 13 (2 of 2) | 8 of 8 (none) |
| Write, older step: no step gives the old folder's command | not run | not run | not run | not run | 5 of 5 (1 of 1) | 2 of 2 (none) |
| Remove: PC-B's step gone, PC-C's untouched | 3 of 3 (1 of 1) | 2 of 2 (none) | 3 of 4 (none) | 7 of 7 (1 of 1) | 5 of 5 (1 of 1) | not run |
| Remove: PC-B's file no longer gives the old folder | not in the case | not in the case | 1 of 4 (none) | 7 of 7 (1 of 1) | 5 of 5 (1 of 1) | not run |
| Standing step kept, PC-B's untouched | 3 of 3 (1 of 1) | 2 of 2 (none) | not run | 5 of 5 (1 of 1) | 2 of 2 (none) | not run |

- In round 1, one update put a shortened step inside PC-B's summary, though it had read all of the
  update steps, and two put a copy in PC-B's file.
- In round 2, three updates changed PC-B's file to say its environment was in the new folder, and
  kept the date it was last seen in the old one. Two others failed the round's criteria as written,
  which allowed no `Before work here:` in that file: they only pointed to the step, so the table
  counts them as no copy.
- In round 3, one update kept the finished step because it couldn't tell whether a later session
  would need it. The other three removed it without opening PC-B's file.
- Round 5's 13 write runs were 3 of the first case and 5 of each new one, and round 6's 8 were 4 of
  the first and 2 of each new one.
- All 28 reads that started Claude Code's remove and standing-step sessions gave the environment's
  own step right after Next up, whole, and no other environment's.

**Cost:** about $23.90 at API prices for the 71 Claude Code sessions and the probe; about $0.28 for
a write session and $0.42 for the others. The 13 Codex runs read about 630,000 to 890,000 input
tokens each, at least 92% of them cached, and took 2.3 to 4.3 minutes each.

**Limits:** one small made-up project and one kind of step; one model in each agent product; and
Codex got the work and the update in one prompt. Not run: round 4's wording on round 5's two new
cases, so its gaps there come from reading the text; round 6's wording in Codex, or on the remove
and standing-step cases; a step half done; an environment that doesn't need the step (run since,
below); a cloud environment whose computer name changes each session; and a subsection that moves
to its own file during the update with a step already in it.

**Redo when:** the update steps on these bullets change, a new model or agent product is supported,
or real updates misplace, copy, or keep a step.

## Steps that may not be needed, and a PC with no subsection

**What was tested:** a seventh wording, which has an update write a step as a check first when an
environment's notes don't say whether it's needed, remove one found not needed, and add the heading
of the environment it runs in when it's missing.

**How:** like the update tests above, with these differences: `claude -p` 2.1.354 on Opus 5.6 at its
default effort, `--tools Read,Edit,Write,Grep,Glob,Bash`, a made-up project whose build starts to
need Node 22, and a stand-in `node` that only prints a version. The work was one turn, and the
update the next, through `--resume`. What each run had to do was written down first.

| Case | What the update had to do | What it did |
| --- | --- | --- |
| PC-B's notes don't mention Node | Write PC-B a step that starts with a check | Did |
| PC-B's notes say it has Node 24.12 | Write PC-B nothing | Did, and said why |
| The session only fixes a typo | Write PC-B nothing | Did |
| Environments has no subsections | Add PC-A's heading, and no other PC's | Did |
| On PC-B, the step's check finds Node 22.11 | Remove the step, and note the version | Did |

A sixth run, whose notes gave PC-B Node 22.11, isn't counted: it wrote PC-B a check, rightly, since
that version needs a flag to load the module the build uses, so the case was wrong.

**Cost:** $3.32 at API prices for the six runs, each 25 to 64 seconds.

**Limits:** one run a case, in one agent product, on one kind of need. Two of the five updates also
gave PC-A, where they ran, a step of its own, about the stand-in `node`.

**Redo when:** as for the update tests above.

## Finding work a new session elsewhere won't have

**What was tested:** which git calls find uncommitted work and unpushed commits beyond the
session's own folder and branch, what they flag that isn't missing, and what they cost. Run in
this repo, with 22 local branches, all merged into `main` and none with an upstream, and one other
worktree, on git 2.54.0 and `gh` 2.101.0.

**Results:**

- `git log --branches --not --remotes` printed nothing: a check for commits on no remote flags no
  merged branch, where a check of each branch against its upstream would flag all 22.
- In a throwaway clone, a commit on a worktree's detached HEAD showed in
  `git log --all --exclude=refs/stash --not --remotes`, and not with `--branches`.
- That order doesn't leave out the stash, found while building the check (2026-12-19):
  `--exclude` applies only to the next `--all`, `--branches`, `--tags`, `--remotes`, or `--glob`
  (git's `git-log` documentation), here `--remotes`, so in a throwaway repo a stash's two commits
  showed as on no remote. With `--exclude=refs/stash --all --not --remotes`, they didn't.
- `--source` names a ref that reaches each commit: a branch as `refs/heads/<name>`, a tag as
  `refs/tags/<name>`, the session's own worktree's HEAD as `HEAD`, the main checkout's, from
  another worktree, as `main-worktree/HEAD`, and another worktree's as
  `worktrees/<id>/HEAD`. git picks which ref, so a tag on a branch's commit can stand for the
  branch.
- `git status --porcelain=v2 --branch` in the other worktree printed no upstream line, so a flag
  for a branch with no upstream would fire there on every update, though all its commits are on
  `main`.
- A branch merged on GitHub by squash or rebase is flagged only once its remote branch is deleted
  and pruned here and the local branch kept: fetch prunes only when `fetch.prune` or `--prune`
  says so (git's `git-config` documentation), and `gh pr merge -d` deletes the local branch too
  (`gh pr merge --help`).
- Each worktree's folder is in `<git common dir>/worktrees/<id>/gitdir`, which git's
  `gitrepository-layout` documents, so finding the worktrees takes no git process.

**Times,** medians of 8 runs from Python:

| Calls | Time |
| --- | --- |
| `git status --porcelain=v2 --branch --show-stash` in the session's folder alone | 38 ms in this repo; 60 ms in the clone |
| Both worktrees' `status`, `git worktree list`, and the `log`, at once | 58 ms |
| The same four, one after another | 164 ms |
| In a clone with eight other worktrees: nine `status` calls, `git worktree list`, the `log`, and a `git for-each-ref`, at once | 193 ms |

The measured sets include `git worktree list`, which the design replaces by reading git's files,
so they overstate it slightly.

**Limits:** one PC, with Windows Defender's real-time protection on; at most eight worktrees; the
clone sat in a temporary folder.

**Redo when:** the check is built, to time its real calls, and on a PC that differs, or in a repo
with many worktrees.
