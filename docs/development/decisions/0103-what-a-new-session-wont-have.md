# 0103: What a new session won't have

**Built:** yes.

**Decision:** the report of `/handoff update` and `/handoff audit` starts with a line that says
whether the end user can start a new session: `**Ready for a new session:** yes`, or `not yet` and
what to do first. The last message says it again, as things stand by then. What a new session
won't have decides it, and so does a question still waiting. It names only what applies to this
session and what the agent can see, each with what to do first:

- anything this session started that's still running, such as a subagent or a background command:
  it stops, or its result comes back only to this session
- a scheduled job this session set up, such as a `/loop`: it stops when the session ends
- a file in the session's own temporary folder that the work still needs
- an offer nothing records, such as a knowledge candidate
- from a new `facts.py` topic, `local-work`, that only update and audit ask for, the project's
  uncommitted changes in each of its worktrees, its stashes, and every commit it has that no
  remote has, on any branch, a detached HEAD, or a tag: a new session on this PC still has them,
  but one on another PC or in the cloud doesn't

The topic also names the leftover files on this PC that no list names, which the update asks about
([0115: Leftover files](0115-leftover-files.md)); they don't decide the line. For the rest, it reads each
worktree's folder from git's own `worktrees/<id>/gitdir` files, with no git process, then runs at
once, all writing nothing: `git --no-optional-locks status --porcelain=v2 --branch --show-stash` in
the session's folder, `git --no-optional-locks status --porcelain=v2 --branch` in each other
worktree, and one `git --no-optional-locks log --exclude=refs/stash --all --not --remotes`, which
lists each commit that no remote-tracking ref has. `--exclude` applies only to the `--all` or
`--remotes` after it, so it comes first: after `--all`, a stash's commits showed as on no remote. A
branch with no upstream raises nothing by itself. What a new session starts without in general,
which the agent can't tell apart from saved settings, goes once in `docs/skills/handoff.md`, with
how to return to an old session. The list's instructions live in the handoff skill's
`update-issue.md`
([0104: The handoff skill's steps file](0104-the-handoff-skills-steps-file.md)). Decided by the
developer on 2026-12-19, and changed on 2026-12-19 (`--exclude` before `--all`) and 2026-12-24 (one
line, first and last).

**Why one line, first and last:** all 14 updates checked from 2026-12-20 on said something about a
new session, but in the middle of the report. The end user missed it there, and asked.

**Why:** the developer often runs an update right before starting a new session, and asked for a
check that starting one is safe (2026-12-19). An update already checks that the session's work has
a place in the handoff or the project ([0041](0041-what-a-handoff-update-reviews.md)), but nothing
looked at what's outside both:

- Running work: in one PC's Claude Code logs (2026-09-28 to 2026-12-19;
  [research](../research/handoff-skill-loads.md)), 4 of 29 updates and audits ran while background
  work the session started was still going, and one session ended with a task that never reported
  back. Claude Code stops background commands and monitors when it exits and doesn't bring them
  back on resume, and a `/loop` stops with its session (its docs, read 2026-12-19).
- The project's git state: the agent knew it only from memory, which can miss commits after a
  long session is summarized (0041's case of 2026-12-05). Work also sits outside the session's
  folder: on one of the developer's PCs, sessions start in the live folder while edits and commits
  happen in a worktree, and Claude Code and Codex make worktrees for agents
  (`isolation: "worktree"` in Claude Code's Agent tool, `codex exec --worktree`), which Claude Code
  keeps when the agent changed something. A commit on no remote is what a new session elsewhere
  can't get: that check flagged none of this repo's 22 local branches, all merged and none with an
  upstream, and found a commit on another worktree's detached HEAD, which `--branches` misses (in a
  throwaway clone, 2026-12-19; [research](../research/moving-work-to-another-pc.md)). A flag for a
  branch with no upstream would fire on every update run from that worktree, whose branch has none
  though all its commits are on `main`. A branch merged on GitHub by squash or rebase is flagged
  only once its remote branch is deleted and pruned here and the local branch kept: fetch prunes
  only when `fetch.prune` or `--prune` says so (git's docs), and `gh pr merge -d` deletes the local
  branch too.
- What resets in a new session, such as the permission mode, permissions given for one session
  only, or a model picked for one session only, goes in the docs rather than the list: the agent
  can't tell a choice made for one session from a saved one, so the list would guess, or repeat the
  same text on every update.

**Costs:** with the calls run at once, 58 ms per update and audit in this repo, with one other
worktree, against 38 ms for the status call alone; 193 ms with eight other worktrees, against
60 ms (medians of 8 runs from Python, on one PC, 2026-12-19). As built, without
`git worktree list`, the topic took 39 ms in this repo with one other worktree (median of 9, the
same PC, 2026-12-19). A local branch merged by squash and pruned, as above, is listed until it's
deleted. About 190 words of instructions, read only by update, audit, and issue: 156 for the
list, and the rest where an update and an audit give it. A few fact lines on update and audit.
The agent's review and the list itself, about 100 to 300 output tokens per update (estimated).

**Options set aside:**

- The list from the agent's memory alone: it misses project work the agent doesn't remember.
- A separate `/handoff ready` command: nothing shows a need for the list apart from the update run
  before switching, and each use loads the whole skill again, about 13,800 tokens in the logs.
- The docs alone, for the end user to check by hand: easy to miss, as the 4 updates in 29 with work
  still running show.
- No change.
- A session-end hook: it runs only as the session ends, too late to finish anything, and it can't
  see what the session knows.
- The session's folder and current branch only, with a flag for a branch with no upstream: misses
  work in other worktrees and commits on other branches, and flags a merged worktree branch on
  every update.
- Other worktrees without the commit check, or the commit check without other worktrees: each
  misses what the other catches.
- Each local branch against its upstream: flags every branch with no upstream, merged or not.
- Marking a branch whose remote branch is gone as likely merged: nothing shows a need.
- `git worktree list` before the status calls: about 33 ms more, for what git's own files say.

**Look again if:** agents report running work wrongly, the lists come back empty for weeks, an
agent product starts carrying background results into a new session, squash-merged branches get
listed often, or updates slow down in repos with many worktrees.
