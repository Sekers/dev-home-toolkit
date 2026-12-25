# 0104: The handoff skill's steps file

**Built:** yes.

**Decision:** the handoff skill's Update and GitHub issues sections, with Issue candidates, are in
`update-issue.md`, and its Audit section is in `audit.md`, both out of `SKILL.md`.
`update-issue.md` keeps the further-file and decision-draft rules ([0091](0091-further-files.md),
[0092](0092-decision-drafts.md)), and the Update section gains the instructions for what a new
session won't have ([0103: What a new session won't have](0103-what-a-new-session-wont-have.md)).
`SKILL.md` keeps what every command needs: the commands, when to change and commit, Sections,
finding and reading the handoff, "Changing the handoff", Next up, and the rules for every handoff,
with a pointer to the files near its top, saying to read one whenever a section it holds is
needed. Only update, audit, and issue need `update-issue.md`, and only audit needs `audit.md`.
They read all of each in the same turn as their reread of the handoff, unless they can reuse an
earlier read, and update and audit run `issue_status.py` in that turn, as `SKILL.md` says, since
an agent reading the file for the first time learns its steps only from that read.

A session reads each file once and reuses that read: an agent reads it unless its context still
holds the file's full text from an earlier read in the session, and no `RELOAD` line has come
since. The skill's stamp covers its other Markdown files as well as `SKILL.md`
([0013](0013-telling-a-session-its-skill-changed.md)), so a change to the file partway through a
session brings a `RELOAD`, and the command typed again reads the new steps. Decided by the
developer on 2026-12-19, and changed on 2026-12-20 (reuse until a `RELOAD`, in place of a
fingerprint in the facts) and 2026-12-24 (the audit's own file).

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
- **The audit's own file.** With the cleanup ([0042](0042-handoff-audit.md)), the audit's steps
  are about 1,600 words, which every update and issue would read for nothing. On one PC from
  2026-11-07 to 2026-12-24, 29 of 143 typed updates and audits were audits. An audit reads one
  file more.
- **One file for the rest, not two.** The further-file and decision-draft rules are rules for the
  same three commands, so one file named for them holds one subject. A second file would add a
  read on every update, audit, and issue (about 530 weighted tokens each, estimated) and three
  references from one file to the other, while the rename's edits are paid once.
- **The name** says which commands read it. The planned work (issues on other hosts, other
  trackers, more update rules) extends those three commands.
- **Read once, until a `RELOAD`.** 13 of 35 updates and audits came after another in the same
  session with no compaction between, and since `further-files.md` existed, agents reread it in 8
  of 9 such repeats. Claude Code's Read returns the whole file on a reread (47 rereads in the logs).
  Reading the file on every command would cost about 677,000 weighted tokens over the logs (about
  9,700 tokens a read, estimated), and reusing the read saves nearly all of it.
- **The stamp, not the agent, notices a change.** In tests, an agent repeating a command started
  step 3's reads together with step 1, before the facts came back, in every run, so a check it
  made from the facts came too late: with a fingerprint of the file in the facts, a changed file
  was read again in 0 of 2 runs. With the stamp covering the file, the `RELOAD` stopped the
  command in 2 of 2 runs, the command typed again read the file again, and the next one reused
  that read ([research](../research/handoff-steps-file-tests.md)). A `RELOAD` is rare: 2 of 89
  sessions in the logs saw any skill change partway through. A compaction removes the earlier
  read, and after one, the agent read the file again (1 of 1).
- **All of it.** Of 11 reads of the file in the tests, the one partial read was a reread after a
  `RELOAD`, which missed the changed text: an agent holding an earlier copy can't tell which part
  changed. "Read all of" says so for 2 words (untested).
- **Built before the restructure's three moves.** The moves leave the handoff skill's text alone,
  and the planned derivation of Codex's command rules reads `allowed-tools`, which stays in
  `SKILL.md`. None of the shared passages sit in the moved sections. Its savings then apply in the
  sessions that make the moves.

**Costs:** the update, audit, and issue steps depend on one file read. In the logs, updates read
`further-files.md` in 20 of 24 commands; of the other 4, 2 stopped after 3 or 4 steps, and 2 likely
relied on an earlier read in the session. The rename edits `SKILL.md`, `docs/skills/handoff.md`,
decisions 0042, 0088, 0090, 0091, 0092, and 0096, and the decisions README. `/handoff issue` loads
the Update and Audit text it doesn't use. About 100 words in `SKILL.md` for the pointer to the
file, the topic to add, `issue_status.py`, and the rule for reading the file, read on every
command. A `RELOAD`, and the command typed again, whenever a change to any of a skill's Markdown
files reaches a session partway through, such as the handoff template or the knowledge skill's
`filing-rules.md`, whose own rule doesn't yet say to read it again after one.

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
- A fingerprint of the file in the facts, from a `facts.py` topic, which the agent compares with
  the one before its earlier read: agents started their reads before the facts came back, and
  missed a changed file in 2 of 2 runs.
- The same, with agents told to wait for step 1's facts before step 3: an extra model call at
  every repeat, and agents compressed the steps' order in every run, so the rule may not hold
  (assumed).
- The stamp covering `SKILL.md` and the steps file alone: setup's code would name one skill's
  file, while every skill's other Markdown files are steps an agent may reuse in the same way.
- The script printing the instructions in its output: whether agents act on instructions found
  only in a script's output is untested.
- Building it after the restructure's moves, or after shared skill text: the savings would wait,
  and that build would fill passages into today's layout for this one to rework.

**Look again if:** agents skip the file, reuse a read after a `RELOAD`, or read only part of it
again, in tests or real updates; `RELOAD` lines come often, such as with frequent releases;
Claude Code or Codex start keeping a skill's other files current on their own; a new handoff
command needs these steps; or the skill is split one file per command.
