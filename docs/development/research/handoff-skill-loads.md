# Handoff skill loads

What each handoff command loads, how updates reread `further-files.md`, and how often an update
ran with background work still going, measured in one PC's Claude Code session logs, behind
[0103: What a new session won't have](../decisions/0103-what-a-new-session-wont-have.md) and
[0104: The handoff skill's steps file](../decisions/0104-the-handoff-skills-steps-file.md). Run on
2026-12-19, over the logs from 2026-09-28 to 2026-12-19.

## How

- **The logs:** the 67 session logs in one Claude Code folder,
  `<Claude Code folder>/projects/*/*.jsonl`, read by one-off Python scripts that printed only
  counts. Codex's session logs on the same PC held no handoff update or audit, so nothing here
  covers Codex.
- **A load:** a typed `/handoff`, found by its `<command-name>/handoff</command-name>` tag, with
  the first word of its arguments; or a Skill tool call for the handoff skill, with the first word
  of its `args`.
- **Model calls:** the distinct request ids of a log's assistant entries, in order.
- **A compaction:** an entry with `isCompactSummary`, or a `compact_boundary` entry. The logs held
  26.
- **A load's size:** the context of the first model call after the skill's text arrived, less the
  context and output of the last call before it.
- **Weight:** what one token loaded at a command costs for the rest of its session, at the API's
  prices: 1.25 for writing it to the cache, plus 0.1 for each later model call until the session
  ended or compacted. Tokens times a weight give "weighted tokens", as on
  [Handoff further files](handoff-further-files.md).
- **Words to tokens:** about 1.6 tokens per word, from the median load and `SKILL.md`'s 8,529
  words.

## What each command loads

| What | Measured |
| --- | --- |
| Loads of the handoff skill | 58: 35 updates or audits, 21 reads, and 2 `next` |
| Typed | 28 updates, 1 audit, 8 plain reads, 9 reads with text after `/handoff`, and 2 `next` |
| Started by the agent through the Skill tool | 6 updates or audits, and 4 reads |
| A load's size | median 13,853 tokens over the 42 loads whose size could be measured; quartiles 13,313 and 16,314 |
| The skill's whole text added again | after every load; none was a short note that the skill was already loaded |

| Loads | Count | Weight, summed | Weight, average |
| --- | --- | --- | --- |
| Updates and audits | 35 | 229.8 | 6.6 |
| Reads and `next` | 23 | 297.7 | 12.9 |

## What moving the update-only sections saves

Estimates from the weights above, for decision 0104's move of Update, Audit, and GitHub issues out
of `SKILL.md`:

- The three sections, with Issue candidates, are 4,161 of `SKILL.md`'s 8,529 words, about 6,650
  tokens.
- Each read or `next` saves about 6,650 times 12.9, about 85,800 weighted tokens; the 23 together,
  about 2.0 million.
- Each update or audit pays for the line numbers Claude Code's Read adds to a file it reads: about
  800 tokens for the moved text's about 310 lines (assumed), times 6.6, about 5,300 weighted
  tokens; the 35 together, about 0.18 million.
- Net over the logs: about 1.8 million weighted tokens.
- A second file read beside the steps file, the layout set aside: about 530 weighted tokens per
  update, audit, or issue (assumed), about 18,500 over the logs.
- Update starts about 5,750 tokens into `SKILL.md`: its 3,593 words before Update, at 1.6 tokens a
  word. Claude Code re-attaches only a skill's first 5,000 tokens after an auto-compaction (its
  docs, read 2026-12-19), so Update and Audit fall outside it.

## Repeated updates and rereads

- 13 of the 35 updates and audits came after another one in the same session with no compaction
  between. Their weights sum to 69.8.
- From 2026-11-08, when `further-files.md` was in use, there were 24 typed updates and audits. 20
  read it during the command: 12 of the 15 that were the first in their session or since a
  compaction, and 8 of the 9 that weren't. Of the other 4, 2 stopped after 3 or 4 model calls
  without reading `HANDOFF.md`, and 2 long ones edited further files with no read of
  `further-files.md` during that command, likely relying on an earlier read. Counting a read
  anywhere earlier in the session, 23 of the 24 had read it.
- Each of the 47 later reads of `further-files.md` in a session returned the file's text again,
  the whole file or the part asked for: none came back as a short note that it was unchanged.
- Reading the steps file on every update, audit, and issue would cost about 9,700 tokens a read
  (its about 5,400 words at 1.6 tokens a word, plus line numbers, estimated), times 69.8: about
  677,000 weighted tokens over the logs.
- From 2026-11-04, when `issue_status.py` first ran in these logs, there were 27 typed updates and
  audits: 20 read `further-files.md`, 24 ran `issue_status.py`, and all 19 that did both did them in
  the same turn.
- A SHA-256 of `SKILL.md`, 49,456 bytes, took 46 microseconds at least and 64 at the median over
  20 runs.

## Work still running at an update

- Of the 29 typed updates and audits, 4 ran while background tasks the session had started hadn't
  reported back yet: 2, 3, 3, and 3 tasks.
- 1 session's log ended with a task that never reported back.
- A task counted as started when a `tool_result` entry named its task id along with "background"
  or "launched successfully", and as done when a `<task-id>` completion notice named it, in any
  entry.
  Over the logs, 89 tasks were started and 92 notices named a task, 86 of them a task seen started.

## Limits

- One PC, one Claude Code folder, and one developer's sessions; none in Codex.
- Commands were found by text patterns, so a load whose tags differ would be missed.
- Token counts from words are estimates at 1.6 tokens a word; the line numbers' size and a second
  read's cost are assumed.
- The weights leave out output tokens, and count every later call alike.
- The scripts were one-offs and aren't kept; the method above is enough to redo them.

## Redo when

- The steps file is built and in use: whether updates, audits, and issues read it, and whether a
  repeat in a session reuses its read rightly.
- Claude Code changes how it adds a skill again, or what it re-attaches after a compaction.
- Codex sessions run handoff updates.
