# 0104: The handoff skill's steps file

**Built:** not yet.

**Decision:** the handoff skill's Update, Audit, and GitHub issues sections, with Issue
candidates, move out of `SKILL.md` into `update-audit-issue.md`, which is today's `further-files.md`
renamed. It keeps the further-file and decision-draft rules
([0091](0091-further-files.md), [0092](0092-decision-drafts.md)), and the Update section gains the
instructions for what a new session won't have
([0103: What a new session won't have](0103-what-a-new-session-wont-have.md)). `SKILL.md` keeps
what every command needs: the commands, when to change and commit, Sections, finding and reading
the handoff, "Changing the handoff", Next up, and the rules for every handoff. Only update, audit,
and issue need the file. They read it in the same turn as their reread of the handoff, as they read
`further-files.md` today, unless they can reuse an earlier read.

A session reads the file once and reuses that read. For update, audit, and issue, `prepare.py`
prints a fingerprint of the file, from a new `facts.py` topic, and the agent reads the file unless
it read it after an earlier command whose facts showed the same fingerprint, and can still see
both. The skill's stamp stays a fingerprint of `SKILL.md` alone
([0013](0013-telling-a-session-its-skill-changed.md)). Decided by the developer on 2026-12-19.

**Why:** measured in one PC's Claude Code logs (2026-09-28 to 2026-12-19;
[research](../research/handoff-skill-loads.md)): 58 loads of the handoff skill, 35 updates or
audits and 23 reads or `next`, typed or started by the agent, each counted with the model calls
after it until the session ended or compacted, at the API's prices, with cached reads at a tenth of
normal.

- **Off every read.** Every handoff command loads all of `SKILL.md`: Claude Code adds it again
  whenever a command's text differs (its docs), and in the logs every handoff command added it
  again. Of its 8,529 words, 4,161 are in Update, Audit, and GitHub issues, which only update,
  audit, and issue use. Moving them saves about 85,800 weighted tokens per read, and about 1.8
  million over the logs, after about 5,300 more per update for the line numbers that Claude Code's
  Read adds to a file it reads.
- **Safe from compaction.** After an auto-compaction, Claude Code re-attaches only the first 5,000
  tokens of a skill (its docs). The handoff skill loads at about 13,800 tokens (the median of 42
  loads), and Update starts about 5,700 tokens in (estimated from the words before it), so Update
  and Audit weren't in what was re-attached. Steps read from their own file don't depend on it.
- **One file, not two.** The further-file and decision-draft rules are rules for the same three
  commands, so one file named for them holds one subject. A second file would add a read on every
  update, audit, and issue (about 530 weighted tokens each, estimated) and three references from
  one file to the other, while the rename's edits are paid once.
- **The name** says which commands read it. The planned work (issues on other hosts, other
  trackers, more update rules) extends those three commands.
- **Read once, checked by fingerprint.** 13 of 35 updates and audits came after another in the same
  session with no compaction between, and since `further-files.md` existed, agents reread it in 8
  of 9 such repeats. Claude Code's Read returns the whole file on a reread (47 rereads in the logs).
  Reading the file on every command would cost about 677,000 weighted tokens over the logs (about
  9,700 tokens a read, estimated), and the fingerprint check saves nearly all of it. A compaction
  removes the earlier fingerprint along with the earlier read: Claude Code's docs describe no other
  way old tool results go, and the logs show none, so the agent reads again with nothing to judge.
  A changed file gets read again with no `RELOAD`. Hashing the file takes about 50 microseconds.
- **Built before the restructure's three moves.** The moves leave the handoff skill's text alone,
  and the planned derivation of Codex's command rules reads `allowed-tools`, which stays in
  `SKILL.md`. None of the shared passages sit in the moved sections, and agent texts can sit in
  another file of the skill. Its savings then apply in the sessions that make the moves.

**Costs:** the update, audit, and issue steps depend on one file read. In the logs, updates read
`further-files.md` in 20 of 24 commands; of the other 4, 2 stopped after 3 or 4 steps, and 2 likely
relied on an earlier read in the session. The rename edits `SKILL.md`, `docs/skills/handoff.md`,
decisions 0042, 0088, 0090, 0091, 0092, and 0096, and the decisions README. `/handoff issue` loads
the Update and Audit text it doesn't use. A `facts.py` topic, with tests, and about 30 words in
`SKILL.md` for the rule (estimated), read on every command.

**Options set aside:**

- The new-session instructions in `SKILL.md`, in a new file of their own, or in `further-files.md`
  as it is, renamed or not: each leaves the update-only sections on every read. A new file costs a
  read on every update, and `further-files.md` would hold an unrelated subject.
- Two files, `further-files.md` unchanged beside a steps file: an extra read on every update,
  audit, and issue, paid by every end user, and references between the files.
- A file per command group: an update would read three files.
- The name `updates-and-issues.md`: it fits less well as other trackers' cards, tasks, and work
  items come in. `changing.md`: the section it echoes also covers `next`, which doesn't read the
  file. Generic names such as `steps.md` say nothing about which steps.
- Reading the file on every command: about 677,000 weighted tokens over the logs, at the repeats.
- Reading once with the stamp covering both files: a `RELOAD` whenever only the file changes, and
  agents judging whether a compaction removed their earlier read, with nothing to check.
- A fingerprint written into `SKILL.md` by setup: every change to the file changes `SKILL.md`,
  which brings a `RELOAD`, and it relies on how each agent adds a skill again.
- The script printing the instructions in its output: whether agents act on instructions found
  only in a script's output is untested.
- Building it after the restructure's moves, or after shared skill text: the savings would wait,
  and the later builds would fill passages and agent texts into today's layout for this one to
  rework.

**Look again if:** agents skip the file or misjudge the fingerprint, in tests or real updates;
Claude Code or Codex start keeping a skill's other files current on their own; a new handoff
command needs these steps; or the skill is split one file per command.
