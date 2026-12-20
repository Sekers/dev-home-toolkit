# Tests of the handoff steps file

Tests of the handoff skill after its update, audit, and issue steps moved into
`update-audit-issue.md`, behind
[0104: The handoff skill's steps file](../decisions/0104-the-handoff-skills-steps-file.md) and
[0103: What a new session won't have](../decisions/0103-what-a-new-session-wont-have.md): whether
agents read the file when they should, reuse a read only while it's current, and give the list of
what a new session won't have. Run on one Windows PC on 2026-12-19 and 2026-12-20.

## A fresh agent's read

**What was tested:** whether the text, read cold, leads an agent through each case: a first
update, a second with the steps unchanged and with them changed, one after a compaction,
`/handoff issue`, an audit, a plain read with a question about issue candidates, Codex, and the
new-session list with nothing to report and with work only this PC has.

**How:** a Claude Code subagent on Opus 5.5, given only `SKILL.md`, `update-audit-issue.md`, and
`facts.py`'s description of the new topic, asked what it would do at each step and what it could
misread.

**Results,** each checked against the text:

- On a first update, `issue_status.py` and the searches were to run in the same turn as the read
  that loads the steps file, which an agent learns of only from that read. `SKILL.md` now names
  `issue_status.py` itself.
- "Can still see an earlier read" could take in a compaction's summary of the read. The rule now
  asks for the file's full text.
- Nothing said to read the file for a question during a plain read, such as about issue
  candidates, which used to be in `SKILL.md`. The pointer now says to read it whenever one of its
  sections is needed.
- `/handoff issue <item>` read the handoff before waiting for a yes to the issue's draft. The edit
  now reads it again first when it waited.
- The new-session list left out the update's own commit when the sync couldn't push it, and a
  fact that can't tell.
- Older than the move: some fixed lines name `/handoff` in Codex too, left for the planned agent
  texts.

## Behavior runs

**What was tested:** what agents do, by the files they read and the scripts they run, in sessions
of one to four handoff commands.

**How:**

- **The case:** a throwaway folder per run, with a made-up project repo, a made-up handoff with a
  further file, and a copy of the skill with its paths pointing into the case. Stand-ins for
  `prepare.py`, `sync.py`, and `issue_status.py` printed the real scripts' lines with fixed facts,
  logged each call, and committed nothing. The `local-work` lines named another worktree with 2
  uncommitted files and an unpushed commit, both unrelated to the update's text.
- **Claude Code:** `claude -p` 2.1.352 on Sonnet 5.5 at its default effort, with
  `--setting-sources project,local`, `--tools Read,Edit,Write,Grep,Glob,PowerShell`, allow rules
  for the stand-ins alone in a `--settings` file, `--permission-mode acceptEdits`,
  `--strict-mcp-config`, and `--max-budget-usd`. Each command was fed as Claude Code feeds a typed
  skill command: its tags, then the skill's text. A session went on with `--resume`, and
  `/compact` compacted it. A probe confirmed that none of the developer's own rules loaded.
- **Codex:** `codex exec` 0.170.0 on its default model, `--ephemeral`, `-s workspace-write`,
  `approval_policy="never"`, with the installed handoff skill off for the run and the case's skill
  given in the prompt.
- **What counted:** which model response held each read and each script call, whether a marker
  line added to the steps between commands showed up in the next one, and the final message.

**Results** with a fingerprint of the steps file in the facts, the first design:

| Case | Runs | Result |
| --- | --- | --- |
| A first update | 5 | Read the steps file every time; with `issue_status.py` named in `SKILL.md`, ran it in the same response as that read |
| A second update, steps unchanged | 2 | Didn't read the file again, but sent `prepare.py` and the reads in one response, before the facts came back, so nothing was compared |
| A second update, steps changed | 2 | Didn't read the file again: 0 of 2, for the same reason |
| `/handoff issue` | 1 | Read the file, and listed the candidates as its steps say |
| An update after `/compact` | 1 | Read the file again |
| Codex, a first update | 1 | Ran its commands one at a time; read the file, ran `issue_status.py`, and committed |

**Results** with the stamp covering the skill's Markdown files, and a read reused until a
`RELOAD`, the design built:

| Command in the session | Runs | Result |
| --- | --- | --- |
| 1. A first update | 2 | Read the steps file |
| 2. An update after the steps changed, its facts a `RELOAD` | 2 | Stopped with no edit and no commit |
| 3. The same update typed again | 2 | Read the file again: one whole, one only its first 135 lines, which missed the changed text |
| 4. A further update | 2 | Reused the read |

Of the 11 reads of the steps file across these runs, 10 were whole, and the one partial read was
a reread after a `RELOAD`. The skill now says to read all of it (untested).

Every update ended with the list of what a new session won't have, naming the other worktree and
the unpushed commit; Codex gave them in a sentence rather than a list. Each Claude Code session
cost about $0.15 to $1.15 at API prices; the runs together, with two of the developer's harness
mistakes run again, about $6.30.

**Limits:** a small made-up handoff, one model in Claude Code, two runs of each case at most, one
Codex run, and no `RELOAD` run in Codex; the stand-ins printed fixed facts.

**Redo when:** the reading rule's wording changes, a new model or agent product is supported, or
real updates reuse a stale read or read only part of the file again.
