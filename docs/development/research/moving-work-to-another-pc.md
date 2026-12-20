# Moving work to another PC

Tests behind two designs for picking up work on another PC, both decided on 2026-12-19 and not
built yet: where the steps a PC must take before work there go in a handoff, and how a read on that
PC shows them; and how far an update's check reaches for work a new session elsewhere won't have.
Run on one Windows PC on 2026-12-19.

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

**Limits:** one handoff, one step, one decoy; reads only, not whether an update writes or removes
the items; A2's wording not run on Opus; Codex at 0.170.0, while 0.179.0 was the latest release.

**Redo when:** the read's wording changes, a new model or agent product is supported, or real
reads miss the items.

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
