# 0099: Showing what changed in dev-home

**Built:** yes.

**Decision:** agents see what changed in dev-home with git's own read-only commands, such as
`git diff` and `git log`. dev-home-toolkit has no output of its own for it.

- Agents run git in dev-home only through `sync.py`, except for read-only commands.
- When a sync lists a `STALE` file, the agent says what changed in it, then asks "Commit and push
  it?". The skills don't say how to look, since no single command shows every kind of change.
- Without the end user's yes, agents never stage, commit, stash, or discard a file there that they
  didn't change. The `STALE` step's question asks for that yes.

Decided by the developer on 2026-10-12, and changed on 2026-12-21 (read-only commands allowed, two
planned outputs of `facts.py` dropped, and the `STALE` step) and 2026-12-22 (the yes).

**Why:**

- Read-only commands: the rule protects other sessions' work in progress, which they can't change,
  and agents ran them anyway, often as a safety check, such as confirming that a file is committed
  before deleting it. On one PC, Claude Code's transcripts since 2026-09-27 hold about 200 such
  commands, in 49 sessions, and agents reported some of them to the end user as breaking a rule.
- Read-only commands don't get in a sync's way. `git status` and `git diff` briefly lock
  `.git/index` to refresh it, and `sync.py` waits out a lock. Measured on 2026-12-21 with git
  2.55.0 on Windows, in a test sandbox: 31 runs of `sync.py`, with 16 commits and 16 merges, had
  no problem while three loops ran `git status`, `git diff`, and `git log` there nonstop. Nor did
  17 runs while two loops ran `git fetch`, which isn't read-only but does no harm when an agent
  takes it for one.
- The `STALE` step: an agent could ask the end user to commit another session's change without
  saying what it was. One did on 2026-10-24, passing on only the sync's own words, that the file
  had changed and how long ago. "In it" is there so those words aren't enough.
- The yes: from the first version until 2026-12-22, the rule had no exception, so it forbade the
  commit the `STALE` step makes, as a fresh agent's read reported. No harm from it was found in 36
  syncs that listed such files on one PC, but an exception left out of a rule is what had agents
  reporting read-only commands as slips.

**Costs:** in Claude Code's Manual mode, git in another repo can bring up a prompt, even with
dev-home among the working directories
([its permissions page](https://code.claude.com/docs/en/permissions), read 2026-12-21). Codex's
sandbox on Windows trusts only the repo of the folder a command runs in
(`windows-sandbox-rs/src/sandbox_utils.rs`, read 2026-12-21), so there an agent has to run git from
dev-home's folder, since `git -C` from another project is refused.

**Options set aside:**

- Banning read-only commands too, as until 2026-12-21, because agents can misjudge what only reads,
  and a broad command pulls every project's notes into the session. In those transcripts,
  agents took one command for read-only that isn't, a `git fetch`, and half of the outputs were
  under about 550 characters.
- Other words for the exception: "Git commands that only read, such as `git log` or `git diff`, are
  fine there. Run any other git command there, even `git fetch`, only through" adds 21 words to
  every session instead of 4; "commands that change anything" bans `git status` when taken
  literally, since it refreshes `.git/index`; and "except to read" excuses a command that changes
  files in order to read them, such as `git checkout` of an old commit.
- Requiring `--no-optional-locks`: `git diff` refreshes the index even with it, and forgetting it
  would be one more slip to report.
- Two outputs of `facts.py`, planned until 2026-12-21: the changed lines of each uncommitted file,
  and the last 10 commits to the project's handoff and to `knowledge/`. They were planned because
  `sync.py` can't show a change, which had confused a fresh agent, and as fixed views because only
  a command with fixed text could be pre-approved then. Agents can now look for themselves, at
  more than two fixed views, and the need is rare: in those transcripts, the session had written
  or released the `STALE` file itself in 30 of 34 cases.
- `sync.py` printing the changed lines under each `STALE` file: it would mostly repeat what the
  agent just wrote, on every sync until the file is committed, and put other projects' notes into
  sessions that don't need them.
- Telling agents to run `git diff` in the `STALE` step: 13 words instead of 6, and it shows nothing
  for a staged, renamed, or new file, and fails when run from another project's folder.
- Leaving the `STALE` step as it was: the end user can be asked about a change nobody has
  described.
- For the yes: leaving the rule absolute, with the reason here, which an agent reading only the
  rules and the skills never sees; "ask me before committing or discarding", which invites
  questions about files agents now leave alone, and no longer names staging or stashing; and the
  exception in the skills only, in three places that every command reads, with the rule still
  against them.

**Look again if:** agents still ask without saying what changed, or call a command read-only that
changes dev-home, or changes that sessions leave uncommitted become common, or an agent takes a
broad yes, such as "commit everything", to cover another session's file.
