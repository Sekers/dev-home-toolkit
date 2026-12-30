# Fresh agents' reads and reviews

What fresh agents' reads of a change, and independent reviews, cost and found in this repo, as
evidence for deciding when to offer one (AGENTS.md's "Clarity for agents", and
[A fresh agent's read](../fresh-agent-reads.md) for how to run one). Each case comes from the
session that ran it, from 2026-10-12 to 2026-12-30. Token counts are as each agent product
reported them.

## Reads that ran

| Change | When | Agent | Material | Cost | Found |
| --- | --- | --- | --- | --- | --- |
| AGENTS.md's "AI usage" and "Clarity for agents" drafts | 2026-10-12 | Sonnet, xhigh | about 10,000 tokens: AGENTS.md, then about 32 KB, and the drafts | 79,164 tokens, about 2.5 minutes | 20 problems, most of them real |
| The same drafts, a check of the fixes | 2026-10-12 | Sonnet, xhigh, the same agent | the fixed drafts | 89,183 tokens, about a minute | 5 new problems the rewording had introduced, and 4 only half fixed; a third round was declined |
| The rules design's decision files | 2026-10-19, `4fb72ea` | Sonnet, xhigh | about 22,000 tokens: ten new files and the diff of nine updates | 139,515 tokens, 26 tool calls, about 5 minutes | 15 problems: 12 right as wording fixes, and 3 real gaps, which the developer then decided |
| The glossary change | 2026-10-19, `f44447c` | Sonnet, xhigh | about 6,000 tokens: the glossary, its decision, and the diff of AGENTS.md, the operating rules, and the three skills; six scenarios | 73,887 tokens, 4 tool calls, about 1.8 minutes | 9 points: 2 real gaps the developer then decided, a wrong claim that uv is pinned, a word count understated by one, and wording fixes |
| The rules work's part 6c | 2026-10-23, `331aa9e` | Sonnet, xhigh | about 4,000 tokens: the dev-home skill, a sample listing, and the changed lines; ten scenarios | 67,569 tokens, 3 tool calls, about 1.9 minutes | 10 points: 5 real, which led to new wording for two texts already approved, and 5 set aside as covered elsewhere or wrong |
| The rules work's commit 7 | 2026-10-23, `3c46e7c` | Sonnet, xhigh | about 1,400 words: the operating rules as an agent gets them with both skills, each alone, and neither, and the two skills' descriptions; ten scenarios | 59,300 tokens, 2 tool calls, about 73 seconds | 9 points: 1 real, which led to a sentence the developer added, and 8 set aside as intended or about text the commit didn't change |
| The recommended settings' listing for agents, asked for by the developer | 2026-10-28, before `b36adc1` | Sonnet, its default effort | two captured listings and the `dev-home` skill; ten scenarios | 79,445 tokens, 4 tool calls, about 2.7 minutes | 6 real points, all fixed in the commit, and the rest set aside as covered elsewhere or decided |
| The handoff skill's steps file | 2026-12-19, before `f61e86c` | Opus 5.5, the session's effort | about 10,500 words: `SKILL.md`, `update-audit-issue.md`, and two sections of `facts.py`'s description; ten scenarios | 97,425 tokens, 4 tool calls, about 2.8 minutes | 8 points: 6 fixed before the commit, 1 older than the change and left for agent texts, and 1 minor count left |
| The steps an environment needs first, in the handoff skill ([0105](../decisions/0105-what-a-pc-needs-before-work-there.md)) | 2026-12-21, before its commit | Opus 5.6, the session's effort | about 11,700 words: `SKILL.md`, `update-audit-issue.md`, and decisions 0105 and 0008; eleven scenarios | 96,401 tokens, 4 tool calls, about 2 minutes | 9 points: 5 real, which led to new wording and another round of update tests before the commit, and 4 set aside; and 3 places where 0105 didn't match the skill, fixed |
| Numbered questions and text for the project, in the handoff skill ([0106](../decisions/0106-questions-from-an-update-or-audit.md)), and the new `pre-commit-change-check` skill ([0107](../decisions/0107-pre-commit-change-check.md)) | 2026-12-21, before their commits | Opus 5.6, its default effort, through `claude -p` with none of the developer's own rules | about 12,400 words: the handoff skill's `SKILL.md` and `update-audit-issue.md`, the new skill, and the two decisions; fourteen scenarios | 46,130 tokens, 5 tool calls, 78 seconds, $0.42 at API prices | 12 points: 9 real and one of small wording, fixed before the commits, and 2 set aside as covered elsewhere |
| Read-only git and the `STALE` step, in the operating rules and three skills ([0099](../decisions/0099-showing-what-changed-in-dev-home.md)) | 2026-12-21, before `6b5ccd5` | Opus 5.6, the session's effort | about 9,300 words: the operating rules, dev-home's `AGENTS.md`, and the `dev-home`, `handoff`, and `knowledge` skills; eleven scenarios | 89,823 tokens, 6 tool calls, 67 seconds | 4 points, none in the new words: 1 real gap in the rule, fixed in the commit, and 3 in older text, left for later |
| What issue offers leave out, in the handoff skill's issue steps ([0108](../decisions/0108-which-items-to-offer-as-issues.md)) | 2026-12-22, before `9f42e2f` | Opus 5.6, the session's effort | about 10,900 words: `SKILL.md` and `update-audit-issue.md`, and a small made-up handoff; ten scenarios | 91,397 tokens, 3 tool calls, 86 seconds | all ten scenarios right; 1 point in the new text, fixed before the commit, and 10 in older text, left for later |
| Correcting whatever is settled in Next up, in the handoff skill, a wording later set aside ([0093](../decisions/0093-keeping-next-up-current.md)) | 2026-12-24 | Opus 5.6, the session's effort | about 11,000 words: `SKILL.md` and `update-audit-issue.md`; sixteen scenarios, twelve from real updates | 95,144 tokens, 3 tool calls, about 1.8 minutes | it added work and removed an open choice without asking, which led to another design |
| Next up's upkeep and suggestions, the design that replaced it (0093) | 2026-12-24, before its commit | Opus 5.6, the session's effort | about 11,200 words: the same two files; the same sixteen scenarios and eight new ones | 98,837 tokens, 3 tool calls, about 2.1 minutes | no change to the plan without asking in the 7 scenarios meant to tempt it; 6 points led to new wording before the commit |
| Settings for what skills do unasked, in the operating rules and the `knowledge` and `handoff` skills ([0117](../decisions/0117-settings-for-what-skills-do-unasked.md)) | 2026-12-26, before its commit | Opus 5.6, its default effort, through `claude -p` with none of the developer's own rules | about 4,700 words: the operating rules and the `knowledge` skill as two PCs with opposite answers get them, the `pre-commit-change-check` skill, one handoff step, and the decision; fifteen scenarios | 41,773 tokens, leaving out those read from the cache, 9 turns, 51 seconds, $0.42 at API prices | 12 points: 3 led to new wording and 3 to fixes in the decision, before the commit, and 6 set aside, 2 of them in older text |
| The second look at the wording, in the `pre-commit-change-check` skill ([0107](../decisions/0107-pre-commit-change-check.md)) | 2026-12-27, after `a05de26` | Opus 5.6, the session's effort | about 1,300 words: the skill and its page; fifteen scenarios | 68,446 tokens, 2 tool calls, about 70 seconds | 9 points in the skill: 4 led to new wording, 3 more to changes after the next read, and 2 set aside; and a line on the page that the skill doesn't bear out, fixed |
| The same skill with the first read's four changes | 2026-12-27, before its commit | Opus 5.6, the session's effort, another agent | about 1,350 words: the skill and its page; the same fifteen scenarios | 68,241 tokens, 2 tool calls, about 67 seconds | 7 points, 6 of them raised by the first read too: 2 of the four changes were incomplete, which led to restructuring the steps instead of adding more exceptions; 3 set aside |
| The same skill, restructured | 2026-12-27, before its commit | Opus 5.6, the session's effort, a third agent | about 1,350 words: the skill and its page; the same fifteen scenarios | 68,520 tokens, 2 tool calls, about 74 seconds | 6 points: 3 fixed before the commit, 2 of them brought in by the restructuring, and 3 set aside; 8 scenarios fully clear, against 5 in the first read and 4 in the second |
| Finding, sharing, and checking handoffs, in the `handoff` and `dev-home` skills ([0119](../decisions/0119-which-project-a-handoff-belongs-to.md)) | 2026-12-30, after `670dd3c` | Opus 5.6, the session's effort | about 9,000 words: both skills' `SKILL.md`, `check-handoffs.md`, and three scripts' descriptions and printed lines; ten scenarios | 94,336 tokens, 7 tool calls, about 2.1 minutes | 11 points, all with something real in them: 10 led to new wording, and one, in a skill's description, partly waits for the developer |

## Reviews and audits that ran

| What | When | Agent | Cost | Found |
| --- | --- | --- | --- | --- |
| A bug review of the recommended settings' diff, beside the read above | 2026-10-28 | the session's model | 255,367 tokens | 6 real bugs, all fixed |
| A bug review of `fcd4c2c` | 2026-10-28 | the session's model | 158,201 tokens, 44 tool calls, about 8 minutes | no bug in the new behavior; 3 smaller points, all fixed before the commit |
| A bug review of `bc46971` | 2026-10-28 | the session's model | 148,567 tokens, 43 tool calls, about 4 minutes | no bug in the new behavior; 3 smaller points, all fixed before the commit |
| `/handoff audit`'s second agent, on this repo's handoff and its 74 further files | 2026-12-20 | Opus 5.5, the session's effort | 298,551 tokens, 72 tool calls, about 11 minutes | 8 findings: 7 confirmed and fixed, and 1 that the file it cited disproved; and a list of records, most removed, with 6 left as uncertain |
| `/handoff audit`'s second agent with the cleanup added to its task, on a copy of this repo's handoff and its 85 further files ([0042](../decisions/0042-handoff-audit.md)) | 2026-12-24 | Opus 5.6, the session's effort | 366,901 tokens, 50 tool calls, about 6 minutes | 10 findings, 5 of them checked and right; and a cleanup that would combine 42 items into 12, move 4, and drop 4 |

## Offered and not run, or not offered

- Codex's Pylance entry for the decisions (2026-10-12): Codex offered a read, the developer didn't
  follow what it was for and questioned the rule's scope, and no read ran.
- The Pylance research page (`bd0cb15`): offered and declined by the developer, since the page
  records findings rather than telling agents what to do.
- Giving each decision its own file (`8abf5a6`): not offered, as a smaller change: word-for-word
  moves, a list of links, and two short rule edits.
- Part 6c's notes in six decisions (2026-10-20, `a5b3cb4`), two of them new "Changed on"
  sections: offered, with the agent recommending against it for short records of choices made
  that day; not run.
- "Without my yes", added to the read-only git rule after its read (`6b5ccd5`): offered, with the
  agent recommending against it, since the words fix what that read found; not run.

## What the cases show

- A read costs far more than the text it reads, because of the agent's own instructions,
  reasoning, tool calls, and report: about 10,000 tokens of material took 79,164, and about
  1,400 words took 59,300. For Codex's Pylance write-up, the material was about 1,470 tokens,
  and the whole JSON about 9,080.
- A second round on the same change found less and cost more, as the agent's context grew.
- Every read that ran found at least one real problem; in two, most points were set aside.
- A bug review costs about two to three times a read, and found real bugs in one of three.

## Limits

- Which points were real is the session's own judgment, each checked against the files.
- Six of the 19 reads ran on Sonnet at xhigh in October 2026; models, efforts, and prices have
  changed since.
- The cases are the ones sessions recorded, not every read or review that ran.

## Add to it

Each read or review that runs before the decision on when to offer one, as a row of its own.
