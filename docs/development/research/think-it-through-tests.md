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

## Limits

- One run per case and version: a strong hint, not proof.
- The agents had the developer's own always-on rules loaded, so the control shows what the skill
  adds on top of those, not what it adds for an end user with none.
- Only Claude Code was tested. Codex, and agents added later, weren't.
- The `fresh` runs stopped before starting agents, so grading and reruns after the agents report
  weren't exercised.

**Redo** when the skill's steps or its `fresh` section change, or a new agent is added.
