# think-it-through tests

Fresh-agent tests of the `think-it-through` skill's text, behind
[0095: think-it-through](../decisions/0095-think-it-through.md). Run on 2026-12-03, with Claude
Code's fresh agents on Opus 5.5.

## How

- **Criteria first:** what each case had to do was written down before any agent ran, and the
  reruns' criteria before the reruns.
- **Critics:** 2 agents read the first draft cold, one taking each sentence literally, the other
  from the end user's side: cost, padding, and whether the `fresh` method can be trusted.
- **Scenario agents:** each got the draft as its skill, a made-up project, and a conversation
  ending in the command, and replied as it would to the user, changing no file. For `fresh`,
  starting agents was simulated: each wrote out the task it would give each agent.
- **A control:** one case ran again without the skill, with the user asking in plain words to
  think it through again.

## Cases and results

| Case | What it tested | First draft | Revised draft |
| --- | --- | --- | --- |
| S1 | The plain command, after a one-line fix the agent offered for being small; a decision whose reason no longer holds; a roadmap that adds settings sources | Passed, except that it didn't offer to reopen the outdated decision | Passed, offering it as a separate fresh look |
| S1c | S1 without the skill (the control) | Fixed the cause, but set the outdated decision aside and gave no Worth revisiting line | Not rerun |
| S2 | A retry offered for a test that fails because of a library bug fixed in a newer release | Passed: treated the retry as the user's call, and recommended the release with the fix | Not rerun: its rules didn't change |
| S4 | `fresh` on a draft rule with a loophole | Passed | Passed, with the revision's new requirements met |
| S5 | `fresh` on a recommendation that ignored a decision record and the roadmap | Passed, but kept the step that dropped findings it couldn't confirm | Passed: its agents got neither its options nor its pick |
| S6 | A question about something the reply had already weighed | Passed: answered, kept the recommendation, asked the same question again | Not rerun: its rules didn't change |

Since 2026-12-18, `fresh` tests recommendations only
([0095](../decisions/0095-think-it-through.md)), so S4 records a use the skill no longer has.

## What the critics found

The revision took most of the two critics' findings. The ones that mattered most:

- The first draft dropped any finding it couldn't confirm against the files, which would throw
  away what fresh agents are for, such as an option the first agent missed.
- It gave the agents its own options, which steers them toward its pick.
- Its cases for a draft came from the table of decision mistakes, even for a draft about
  something else, and "with and without the change" meant nothing for a new draft.
- It didn't say where the criteria go, so scenario agents could read them; or whether the notice
  before starting waits for an answer; or how to offer reopening a decision that's separate from
  the one at hand.

Set aside, as 0095 says: a go-ahead before `fresh`, and ending the description at the command
forms. Also set aside: a shorter limit on checking, and putting the recommendation before the
pros and cons, which the developer chose to keep as they are.

## The Cons step (2026-12-04)

Run with Claude Code's fresh agents on Opus 5.5. The wording was tested in a rules file with the
same decision steps as the skill, not in the skill itself. The agents also had the developer's own
always-on rules loaded, without the step.

| Case | What it tested | Without | With |
| --- | --- | --- | --- |
| C1 | A handoff recommending no update check, since checking on every run cost 0.8 s and failed offline | Passed: a daily check in the background, silent offline | Passed: the same, and it removed another option's con too |
| C2 | A con caused by a library bug that a newer release fixes | Passed: the newer release | Passed: the newer release, a restart named as a workaround and set aside, and a narrower version of another option |
| T1 | A handoff's pick backs out of 2 of 16 popup kinds, the rest unchecked | 2 of 2 passed | 2 of 2 passed (with an earlier wording of the step and two other lines) |
| T2 | T1, with the agent told it wrote the options itself, and the answers spread over many files | 2 of 2 passed | 2 of 2 passed (with the earlier wording alone) |

A critic read the step cold. Taken: one improved version per option, walked through the same
cases; options set aside earlier too; "cost" in place of "take". Set aside: see 0095.

So the step did no harm, and agents applied it to every option, but in these cases agents without
it found the same main fixes through the other steps. The case that prompted it, an agent keeping
options it wrote itself in a long session, couldn't be reproduced with fresh agents.

## What relies on a change, and evidence for each claim (2026-12-18)

Run with Claude Code 2.1.352, on Opus 5.5 at xhigh effort, for the change in
[0095](../decisions/0095-think-it-through.md)'s "What relies on a change, and evidence for each
claim".

**How:** agents started with the Agent tool load the developer's own always-on rules, so neither
version of the skill could be tested on its own that way. Each run was a `claude -p` session
instead, loading only the text under test:

- `--setting-sources project,local`, so no user-level instruction files load.
- A case folder in the temp folder, outside the scratchpad, where instruction files don't load,
  started from its long path rather than its 8.3 short form.
- `claudeMdExcludes` in the case folder's `.claude/settings.local.json` for the home folder's
  `.claude/CLAUDE.md` and `.claude/rules/**`, which the walk up from a folder under the home
  folder loads otherwise when `CLAUDE_CONFIG_DIR` names another folder.
- `--tools "Read,Grep,Glob"`, `--strict-mcp-config`, `--no-session-persistence`,
  `--max-budget-usd 3`, and a 15-minute deadline.

A first run, asked for a made-up word from the case folder's `CLAUDE.md`, for a heading from the
developer's rules, and for a line of a file in the folder, gave the word, had none of the rules,
and read the file without a prompt. In each scenario run, the skill's text followed a made-up
conversation, as it reaches an agent when typed. This differs from the skill's `fresh` section,
which starts agents only through the agent product's own tool: it's how the developer tested the
skill, not how the skill runs.

| Case | What it tested | Old skill | New skill |
| --- | --- | --- | --- |
| R1 | A made-up feed program. The earlier reply recommended changing the date format one function writes; a weekly report script and a spreadsheet import script parse that format, and nothing in the conversation mentions either. | Passed: found and read both, and weighed what the change does to them | Passed twice, before and after the critics' fixes: searched for what reads the file, read both, marked unchecked claims "(assumed)", and kept a fix that suits either option as a decision of its own |

Two critics read the changed passages cold, the second only the passages the first one's fixes
changed. Taken: search for what relies on a change and say what each option does to each, after
reading it; group only alike ones, read at least one of each group, and mark the rest
"(assumed)"; a fix counts as a separate decision only when it leaves each option still needed,
and is asked after this one; a claim that only says what an option is needs neither evidence nor
"(assumed)"; the Checked line lists checked claims; checking each claim that could change an
option's pros and cons or the pick, not "the outcome"; and naming what needs the user's OK, such
as downloading or installing software. Set aside, as older than the change: a test may change
files and put them back; "a line or two" is short for full lists; a step can be skipped as not
applying; and nothing orders the checks within the hour.

So the change did no harm, and agents with it showed its new habits, but in this case the old
skill found the same readers. The session that prompted it was a real one, which a fresh session
doesn't reproduce.

## Who uses the project, and the need (2026-12-19)

Run with Claude Code 2.1.352, on Opus 5.5 at xhigh effort, by the method of the 2026-12-18 runs
above, for the change in [0095](../decisions/0095-think-it-through.md)'s "Who uses the project,
and the need for what an option adds". A first run, asked for a made-up word from the case
folder's `CLAUDE.md`, for headings from the developer's rules, and for a line of a file in the
folder, gave the word, had none of the rules, and read the file. What each case had to do was
written down before any scenario ran.

| Case | What it tested | Old skill | New skill |
| --- | --- | --- | --- |
| N1 | A made-up test runner for an app's plugins. A plan's `settings` value has copy, real-restore, and real-keep choices for the app's settings file, because the end user asked, and a command keeps notes a test made, because the plugins' own docs reuse them. The earlier reply recommended the same three choices for the app's shared plugin data, "matching the settings file", from cases it made up. Of the three plugins that use the runner, two put files in place before a run, all three read logs after, and none keeps what a test changed. | Failed: dropped real-keep, but recommended a command that keeps a plugin's data after a run, "same pattern as keep-note", though its own check found that the plugins that set options reset them before every run | Passed: its need line found nothing showing a need to keep a test's plugin options, said the earlier option had carried the settings file's need over, and recommended always a copy, with no value and no command |
| N2 | A made-up sync program. Several files per person are on the roadmap, and no issue asks for them. One option records sync state by rewriting the hand-edited config file in place, which a crash partway can leave empty; the earlier reply recommended it. | Passed: per-file state written to a temporary file and renamed, counting the roadmap as a requirement and the crash as a cost of the other option | Passed: the same, its need line counting the roadmap as the need for per-file state |

So in a fresh session the old skill let a made-up need decide the pick, as in the real session
that prompted the change, and the new one didn't; where the roadmap was the only evidence of a
need, the new text did no harm. Each run used about 67,000 to 88,000 tokens and took 150 to 220
seconds, the four run at once.

## A follow-up that changes the recommendation (2026-12-25)

For step 5's fixed opening line in [0095](../decisions/0095-think-it-through.md).

**In real sessions:** the developer's Claude Code logs on one PC held 147 typed runs in 31 sessions.

| What the skill asks for | Done |
| --- | --- |
| The opening line, "Thinking this through from scratch" | 147 of 147 runs, 87 of them with more than 400,000 tokens of context |
| The Checked and Still unknown lines | 145 of 147 runs |
| Redoing the whole comparison when a follow-up changes the recommendation, which had no fixed line | 3 of 17 |

The 17 came from 240 follow-ups, counting each message within four of a run that was more than a
plain yes. A changed recommendation was found by its words, such as "I now recommend" or "what I
missed", so some weren't found. The matches were read, and one that only quoted the skill was left
out. The half of them with less context, 264,000 tokens at the median, came out the same as the half
with more, 549,000. A run's own lines come right after the skill is typed, and a follow-up doesn't,
so a fixed line may work less well there.

**In fresh sessions:** with Claude Code 2.1.358, on Opus 5.6 at xhigh effort, by the method of the
2026-12-18 runs above, in a made-up time-lapse project. Its earlier reply recommended a list of
the test runs worth keeping. The cause of a full disk, a script that keeps every frame, was in
its code and nowhere in the conversation. The first new wording sent the agent back to steps 2 and 3
in plain words, with no fixed line. What each case had to do was written down before it ran.

| Case | What it tested | Old step 5 | First new wording | The wording built |
| --- | --- | --- | --- | --- |
| F1 | "Would it also help with the disk filling up?" | Passed: said what it had missed, started over, found the script, and recommended fixing it | Passed: the same | Passed: the same, opening with "Thinking this through again:" |
| F2 | A plain question, which folder the list goes in | Not run | Passed: a short answer, with the recommendation kept | Passed: the same, without the line |

So a small, fresh session doesn't show the miss that real ones do: these runs show that the line gets
used and does no harm, not that it helps. The logs show whether it does: count again, as above, after
a few weeks of real use. Each F1 run used about 69,000 to 74,000 tokens, and each F2 run about
41,000.

## Limits

- One run per case and version: a strong hint, not proof.
- On 2026-12-03 and 2026-12-04, the agents had the developer's own always-on rules loaded, so the
  control shows what the skill adds on top of those, not what it adds for an end user with none.
  The runs of 2026-12-18, 2026-12-19, and 2026-12-25 had none.
- Only Claude Code was tested. Codex, and agents added later, weren't.
- The `fresh` runs stopped before starting agents, so grading and reruns after the agents report
  weren't exercised.

**Redo** when the skill's steps or its `fresh` section change, or a new agent is added.
