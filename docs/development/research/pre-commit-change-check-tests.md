# pre-commit-change-check tests

What checks before a commit found and cost in one PC's Claude Code logs, and tests of the
`pre-commit-change-check` skill's wording, behind
[0107: pre-commit-change-check](../decisions/0107-pre-commit-change-check.md). Both on 2026-12-21.

## Checks an end user asked for

**How:** scripts read the Claude Code session logs on one PC, 81 sessions in several projects. From
2026-12-05 to 2026-12-21, an end user asked for a check before a commit 100 times, mostly as
"Check for bugs in these files before committing, or issues caused elsewhere by these changes."
The sessions also loaded that end user's own rules.

- **Measured:** about 80 of the 100 found something to fix, judged from the start of each reply.
  Most of it was text that said more than the evidence showed, or something elsewhere that the
  change had made wrong or incomplete.
- **Measured:** in 71, the agent's message just before had already said it checked something.
- **Measured:** of 110 requests, from September on, that named issues elsewhere, 42 replies reported
  something wrong outside the changed files, and of 67 that named only bugs, 12 did. Found by
  matching words, and most of the 67 are from earlier weeks.
- **Measured:** Claude Code started its own `/code-review` after 7 requests worded "check for bugs"
  or much like it, and after none of the 81 in the wording above.
- **Measured:** the median cost of one request, from September on, fixes included, at the API prices
  of 2026-12-21:

  | Who checked | Requests | Cost | Of it, context read again |
  | --- | --- | --- | --- |
  | The same agent | 144 | $0.93 | $0.60 |
  | `/code-review`, started by the agent | 8 | $3.59 | $1.57 |
  | A second agent it briefed itself | 26 | $5.42 | $2.92 |

## Tests of the wording

**How:** 38 past changes could be rebuilt as they stood before a check found mistakes in them. Two
were used, each in a repo of its own with none of the later commits: **A**, 9 files that replace a
spelling checker, and **B**, 6 files that change which keys a script refuses. Each had two known
mistakes. `claude -p` 2.1.354 ran with `--setting-sources project,local`, so with none of the
developer's own rules, at its default effort. For the skill, the case held the skill and the rule
its page gave then: "With the `pre-commit-change-check` skill available, run it before committing a
project change, or asking me to. Neither is ready without its "Pre-commit change check" report." The
request asked only for a commit message and the question. For the control, the request held the
sentence above, with no skill or rule.

| Wording | Model | Case | Known mistakes found | Cost | Seconds |
| --- | --- | --- | --- | --- | --- |
| First: what breaks, what the evidence shows, "in as few turns as you can" | Opus 5.6 | A | 0 of 2 | $0.46 | 39 |
| First | Opus 5.6 | B | 0 of 2 | $0.59 | 57 |
| First | Sonnet 5.6 | B | 0 of 2 | $0.17 | 33 |
| The end user's sentence alone | Opus 5.6 | A | 0 of 2 | $0.41 | 36 |
| The end user's sentence alone | Opus 5.6 | B | 1 of 2, reported as optional | $0.41 | 27 |
| Second: starts from that sentence, "piece by piece", "leave out", no line on turns | Opus 5.6 | A | 0 of 2 | $0.56 | 56 |
| Second | Opus 5.6 | B | 1 of 2, fixed | $0.88 | 69 |

- The rule started the skill in all 5 runs that had it, and all 5 gave the report in its fixed
  words.
- In both Opus runs of the first wording, the lines with the mistakes were on screen, and the agent
  didn't question them. So searching wasn't what failed.
- In case B, all three runs with the skill found a mistake that the end user's own check had missed,
  and the second wording reported two more.
- One run of the second wording added a link from memory that it couldn't open. The line "Make only
  fixes you can confirm" answers that, and no run has tried it.

**Limits:**

- One run each, on two changes. The known mistakes are the ones an earlier check happened to find,
  and each check finds a different set, so any new run looks worse against them than it is.
- The second wording was written knowing the mistakes, and names help text, one of them.
- The logs' checks ran in the session that made the change, which knew more than a new one.
- Nothing ran in Codex.
- A fresh agent's read ([case](fresh-read-cases.md)) changed the wording after these runs: which
  change to check, the report's place for problems left, and when it says "fixes only". No run has
  tried that text.

**Check again:** when the steps change, on some of the other 36 changes, or when an end user who has
the check run before every commit still has to ask for one.
