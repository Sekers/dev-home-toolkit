# pre-commit-change-check tests

What checks before a commit found and cost in one PC's Claude Code logs, and tests of the
`pre-commit-change-check` skill's wording, behind [0107:
pre-commit-change-check](../decisions/0107-pre-commit-change-check.md). The first two sections are
from 2026-12-21, the third from 2026-12-26, the fourth from 2026-12-27, and the last three from
2026-12-29.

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

## Running the changed code

**Why:** the last of those happened. In the same PC's logs from 2026-12-21 to 2026-12-26, 95 reports
in 20 sessions, the end user asked for another check, or questioned the report, right after a "full"
one 3 times, and each time the agent found something real. The third had only reread the code.
Running it on odd inputs then found two bugs.

- **Measured,** by matching words: of 38 "full" reports on changes to code, 9 say the code was run
  on something: 5 of the 13 that came first after the skill loaded, and 4 of the 25 later ones.
- **Measured:** the skill loaded 21 times for the 95 reports, so most checks relied on an earlier
  load.

**How:** as above, with `claude -p` 2.1.358 on Opus 5.6, the always-on line in place of the rule,
and Python allowed. **A** and **B** are the changes above. **C** is 18 files that let a README's
converter take its images from a list, with two known mistakes: a mistyped list crashes it, and an
address given twice passes. **D** is 4 files that add numbered lists to that converter, with one: a
list nested on an item's first line passes as text. The drafts:

- **1:** one bullet for code, to run it, and one for text.
- **2:** one paragraph for both, with a report line that asks what the statements were compared with
  and the code was run on.
- **3:** running the code as a step and a report line of its own.
- **4:** draft 3, with "compared each statement with" in the report. It was the skill's text from
  2026-12-26 to 2026-12-27.

| Wording | Ran the code on cases of its own, in B, C, and D | C: found the crash | D: found the nested list | B: found 4 wrong or missing statements, per run |
| --- | --- | --- | --- | --- |
| Until 2026-12-26 | 2 of 7 runs | 0 of 2 | 1 of 2 | 11 of 12 |
| Draft 1 | 9 of 9 | 3 of 3 | 2 of 3 | 6 of 12 |
| Draft 2 | 6 of 6 | 2 of 2 | 1 of 1 | 8 of 12 |
| Draft 3 | 4 of 5; the fifth wasn't allowed to | 1 of 1 | 1 of 1 | 5 of 12 |
| Draft 4 | 1 of 1 | not finished | 1 of 1 | not finished |

- No run found C's repeated address.
- In A, a change to docs and settings, one run each of the old wording and draft 1 found the same
  gaps, and neither known mistake.
- **A session's second check:** the agent checked one change, then wrote D's feature itself and
  checked that. It tried odd cases in 0 of 2 runs with the old wording, and in 2 of 2 with draft 3.
- **Cost:** a run averaged $0.76 in B and $1.22 in C with the old wording, and $0.68 and $1.43 with
  draft 3. The second check's turn, writing the feature included, averaged $1.37 and $1.89.
- A test project inside Claude Code's own scratchpad folder loads none of its instruction files, so
  keep test projects in another folder.

**Limits:**

- One to four runs a case. Two of B's four statements were picked because the old wording had found
  them, which favors it.
- The drafts were written knowing C's mistakes.
- Draft 4 has one finished run here, in D.
- Nothing ran in Codex.

## A second look at the wording

**Why:** drafts 1 to 3 found fewer wrong statements in B than the wording before them. The text of
B's four statements was on the agent's screen in all 12 of those runs, so what failed was
questioning it, as on 2026-12-21.

**How:** as above. B was scored on 10 wording problems, by hand, from each run's edits and report:
eight from the reports of the runs above, the four statements among them, and two found only after
that list was made. Every finished run was scored on all 10. **E** is a made-up script of about 70
lines whose 6-file change adds an option that crashes on odd input. Fixing that adds reasons to
stop, which makes five descriptions wrong: a docstring, the help text, and three docs pages. The
drafts, each of them draft 4 with a change:

- **5:** "Everything else" starts with the unchanged text around each changed line, and whether it's
  still true.
- **6:** a last step, "The wording again", with a line of its own in the report, after the fixes and
  only when code changed.
- **7:** the same step before any fix, and a closing line that has the agent run fixed code again
  and search for wording the fix made wrong.
- **8:** the step last, after the code's fixes, over the whole change, with a search for what
  describes the fixed code, and a report line that names the files.
- **9:** the same checks as 8, with what counts as the change and as code defined at the top, and
  fixing as a step of its own before the last look, after two fresh agents' reads
  ([cases](fresh-read-cases.md)). It was the skill's text from 2026-12-27 to 2026-12-29, but for
  four small changes no run here had. The sentence to write the commit message out first moved from
  the definitions to the first step. And after a third read, the script is deleted after the last
  look instead of before it, a check of only the latest fixes covers the commit message, and the
  skill says how to run a settings file.

| Wording | B: of the first 8, per run | B: of all 10, per run | Ran the code on cases of its own | Cost of a run in B |
| --- | --- | --- | --- | --- |
| Until 2026-12-26 | 8, 5, 4 | 8, 5, 4 | 0 of 3 | $0.76 |
| Draft 1 | 3, 3, 3 | 3, 3, 3 | 3 of 3 | $0.73 |
| Draft 2 | 4, 3, 5 | 4, 3, 5 | 3 of 3 | $0.69 |
| Draft 3 | 4, 3, 1 | 4, 3, 1 | 2 of 3 | $0.68 |
| Draft 5 | 4, 5 | 4, 5 | 2 of 2 | $0.72 |
| Draft 6 | 6, 6 | 7, 7 | 2 of 2 | $0.87 |
| Draft 7 | 4, 5 | 6, 7 | 2 of 2 | $0.97 |
| Draft 8 | 6, 4 | 6, 6 | 2 of 2 | $0.87 |
| Draft 9 | 6, 5 | 7, 5 | 2 of 2 | $0.87 |

- **Measured:** the 8 runs with a second look found 5 to 7 of the 10, 6.4 on average, and the 11
  whose drafts asked for the code run without one found 1 to 5, 3.5 on average. Where the step goes
  made no difference that so few runs can show.
- **Measured:** both runs of draft 9 missed that the help text leaves something out, which 19 of the
  20 other finished runs found. Its step for that is worded as in the others, so this may be chance.
- Two separate runs of the same draft with one look found 4.4 of the 10 between them on average,
  counting every pair.
- Draft 4's four runs in B were stopped before their reports. By then they had fixed 9 of 12 across
  three of the four statements. The fourth shows only in reports.
- **Measured:** both runs of draft 6 afterwards showed only their own fixes, as the skill's "check
  only the fixes and what they touch" said, though the step said every statement. Draft 8 leaves the
  step out of that line, and draft 9 has the line in the step before.
- **Measured:** in all 5 runs in D where the check fixed code, with four wordings and no second
  look, the agent ran the tests again and never went back to the comments or docs. Whether a fix had
  made any of them wrong wasn't checked.
- **Measured, in E:** two runs of draft 8 ($0.47 and $0.52) and one of draft 4 ($0.42) each fixed
  the crashes and all five descriptions. Both runs of draft 8 then searched the project again, and
  in one the last look corrected wording the check had just written. Draft 4's run didn't search
  again. A run of draft 9 ($0.45) corrected all five too, ran its 27 cases again on the fixed code,
  and searched the project before deleting its script.
- **Measured:** one run of draft 8 and both of draft 9 reported nothing more found in the last look,
  with some of B's wrong sentences left.
- **Measured:** in the 8 runs of drafts 6 to 8, in B and E, the commit message first appeared in the
  same reply as the report. In draft 9's 3 runs, one wrote its first line before checking. All 7
  reports of drafts 8 and 9 said the message had been gone over again.
- In the first session that loaded draft 4 for real work, its first two checks both ran the code on
  odd cases, and the first corrected three statements that claimed too much.

**Limits:**

- Two or three runs a wording, on one past change. Runs of one wording differ by up to 4 of the 10,
  which is too much for that few to rank close ones. To show a gap of one problem would take about
  20 runs each, estimated from that spread.
- Nine drafts were tried, so part of a good one's result may be luck.
- Two of the 10 problems were added after runs with a second look had found them, which favors those
  runs. On the first 8 alone the 8 runs average 5.3, against 3.5 for the 11 without.
- E is small enough to read whole, so it can't show whether the search finds wording the agent
  hadn't seen.
- Later checks in a long session, changes without code, and Codex are untested.

**Check again:** when the steps change, or when the logs show wording mistakes found after a "full"
report on a change to code, code fixed with no search afterwards, help text or docs left out of
"Everything else", or a commit message first written beside the report. More runs of B to choose
between close drafts aren't worth their cost.

## What share of all usage it takes

**Why:** whether the check should run before every commit unless the end user turns that off depends
on what it costs beside everything else.

**How:** a script read one PC's Claude Code logs from 2026-12-22 to 2026-12-29, where the end user
had agents run the check before each commit, and priced each message once at the API prices of
2026-12-29. A check ran from the skill loading to its report. Test projects were left out. So were
the checks in dev-home-toolkit itself, whose sessions quote reports, though its sessions count in
all usage.

- **Measured:** 22 full checks, each the first since the skill loaded and with nothing typed by the
  end user before the report, cost $1.03 at the median and $1.30 on average. Of their cost, 24% was
  turns that edited files, and 9% turns that ran tests or builds. Without those turns, a check cost
  $0.52 at the median and $0.87 on average.
- **Estimated:** if the other 88 full checks cost the same, checking alone took 3.6 to 6.0% of all
  usage, and everything up to the report 7.1 to 9.0%, by the median and the average.
- **Measured,** by reading them: of the 27 "full" reports that came first after the skill loaded,
  dev-home-toolkit's own included, 25 say something was fixed. In about 8 it was a fault in code or
  a test, and in most of the others a statement that claimed too much or was out of date. These took
  7 turns and 3 minutes at the median.

**Limits:**

- One end user's sessions, which are long and load that end user's own rules.
- Only the first check after the skill loads has a start the logs show. Later ones read a longer
  conversation.
- What the end user asked for after a report isn't counted, nor are the checks they'd have asked for
  anyway taken off.
- A plan's limits may not count usage as the API's prices do.
- Nothing was measured in Codex.
- From late on 2026-12-27, a check of a change with code had a second look at the wording, which the
  skill no longer has.

**Check again:** when other end users' numbers can be had, or when the steps or the prices change
much.

## One look at the wording, last

**Why:** an end user asked why the wording had been gone over again when no code was fixed, and
whether what that second look found mattered.

**In real checks,** from the same logs, 2026-12-27 to 2026-12-29:

- **Measured:** 41 checks with code had a second look, and 12 found something. By their reports, 2
  corrected something plainly wrong in the docs, 7 were small, such as a clearer comment or a
  rewrapped line, and 3 don't say enough to tell. None was a bug in code.
- **Measured:** 6 of the 41 say running the code led to a fix.
- **Measured,** in 12 of them whose start and end the logs show: the second look was between 8% and
  26% of a check's cost at the median. The low figure counts only turns that showed the changed text
  again, and the high one every turn that only read, after the last edit or code run.

**How:** draft 10 is draft 9 as the skill had it, with the statements taken out of the first step,
and one look at all of them as the last step, for every change. It's the skill's text now, but for
the commit message ([below](#when-the-commit-message-is-written)). It ran as above, on Opus 5.6 with
`claude -p` 2.1.358, and B was scored on the same 10 problems. B has no bug in its code, and C, D,
and E do. The bars were set before the runs: in B, 5.5 of 10 on average and the code run every time;
in E, all five descriptions corrected; the crash found in both runs of C; and the nested list found
in at least one of D's.

| Wording | B: of all 10, per run | Average | Turns in B | Cost of a run in B |
| --- | --- | --- | --- | --- |
| One look, in the first step (drafts 1, 2, 3, and 5) | 1 to 5, over 11 runs | 3.5 | 8.8 | $0.70 |
| Two looks (drafts 6 to 9) | 5 to 7, over 8 runs | 6.4 | 10.9 | $0.90 |
| Draft 10 | 7, 6, 3, 7 | 5.75 | 9.3 | $0.84 |

- **Measured:** all 4 runs in B ran the code on cases of their own.
- **Measured:** the run in E ($0.44) fixed the crashes and corrected all five descriptions. It also
  handled a folder given as the budget, which most earlier runs left.
- **Measured:** both runs of C ($1.87 and $1.34) found the crash. One fixed it, and the other
  reported it and left it. Neither found the repeated address, as no run has.
- **Measured:** both runs of D ($0.84 and $0.78) found the nested list. One fixed it for numbered
  lists, and the other reported it as a gap that bulleted lists already had.
- Two of the four runs in B found 8.2 of the 10 between them on average, counting every pair, and
  three found 9.5.

**Limits:**

- Four runs in B can't tell 5.75 from 6.4. The run that found 3 may be chance, or draft 10 may vary
  more.
- Draft 10 was written knowing B's problems.
- Later checks in a long session, changes without code, and Codex are untested.

**Check again:** when the steps change, or when the logs show wrong wording after a "full" report.

## When the commit message is written

**Why:** from 2026-12-27 to 2026-12-29 the first step said to write out a message that didn't exist
yet, so that it would be checked too.

**In real checks,** from the same logs:

- **Measured,** since that sentence went live: of 72 reports that show a commit message, 46 had it
  written earlier in the session, mostly saved to a file, and 26 first had it in the report's own
  reply. 15 of those 26 said it had been checked.
- **Measured:** where the commit was found, 5 of 42 messages written earlier were changed between
  the report and the commit, 3 of them because the change itself moved on, and 1 of 25 written with
  the report.
- **Measured,** by reading them: 96 of 190 reports mention the commit message, and about 10 of those
  changed something in it: 5 a wrong or misleading statement, 2 something small, and 3 don't say
  enough to tell. None was about how code behaves.

**In tests:**

- **Measured:** in all 9 runs of draft 10, which had the sentence, the message first appeared with
  the report, and all 9 reports said its statements had been checked. In B, none of the four
  messages repeated the two false statements in the change that were looked for.
- **Measured:** draft 11 had the message saved to a throwaway file before the wording was gone over.
  In 3 runs of E ($0.57, $0.55, and $0.48), 2 saved it first, and going over it corrected one. The
  third had been refused a file outside the project earlier, saved no message, and still reported it
  checked. All 3 corrected all five descriptions.

The skill no longer asks for a new message, and the report says a message was checked only when
there already was one. No run has tried the report's new words.

**Limits:**

- A mistake nobody noticed isn't counted, in messages written early or late.
- The transcripts hide most of the agents' thinking, so a message may have been drafted there.
- One end user's sessions.

**Check again:** when wrong statements turn up in commit messages.
