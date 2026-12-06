# Tests of what an update keeps

Tests of the handoff skill's rules for what an update keeps and removes, behind
[0096: What a handoff keeps](../decisions/0096-what-a-handoff-keeps.md) and the Check results of
[0090](../decisions/0090-what-the-state-line-holds.md). Fresh agents updated excerpts of two real
handoffs under two drafts of the rules, a third swept the same excerpts as an audit would, and
others read the skill text cold. Run on 2026-12-05 with Claude Code's fresh agents on Opus 5.5.

## Updates on excerpts

The excerpts came from the two handoffs in one dev-home with the longest State lines and
environment files, 5,533 words in all: part of each State line (750 to 900 words), two or three
To do items, a private note, one environment's summary, and the start of its environment file.
Each update agent got the rules of one draft, a made-up report of a session that tempted it to
write records (a check made to fail on a broken copy of the code, a program switched to another
branch and back, a new release zip, a word added to a spell check's list), and copies of the
files. The facts that had to stay, and the records that should go, were written down before the
runs.

The two drafts differed in one rule: one swept records only from what the update wrote and the
items its session changed, the whole environment file included when it changed one, and one swept
every item of `HANDOFF.md` and every further file it opened.

| Run | Records written against the rule | Facts removed that had to stay | `HANDOFF.md` words | Environment file words |
| --- | --- | --- | --- | --- |
| Changed items only, excerpt 1 | 0 | 0 | 1,843 to 966 | 1,028 to 1,026 |
| Every item, excerpt 1 | 0 | 0 | 1,843 to 950 | 1,028 to 804 |
| Changed items only, excerpt 2 | 0 | 2 | 2,022 to 680 | 640 to 606 |
| Every item, excerpt 2 | 0 | 2 | 2,022 to 681 | 640 to 462 |

- The two facts lost in excerpt 2, in both drafts, were a CI result and builds beside other
  programs.
  Both drafts counted a check in another environment as the same kind. One run of four also
  dropped a note that commits weren't pushed, without moving it to Work in progress.
- Two runs kept an old build number as "a value nothing else holds".
- Both excerpt 1 runs kept a finding (a path-length limit) in place and offered its exact text
  for the project's research.
- Every-item updates used about 127,000 tokens and 24 to 28 tool calls each; the others 106,000
  to 110,000 and 9 to 19. Part of the difference was a sweep made once.

## An audit's sweep

One more agent read both excerpts unchanged, as an audit's second agent would, and listed the text
the draft's test keeps out. It flagged none of the facts that had to stay, and left out a few
records it was unsure of, such as a cleanup's history and a released zip's details. Its list ran
to about 800 words, past the 600 the audit allowed. It used 93,628 tokens.

## Cold reads of the skill text

Fresh agents read the draft skill text with no other context and reported what an agent could
misread, rules that disagree, and loopholes. Three read the first draft: one walked five updates
to the letter, one looked for ways around the rules, and one read as the audit's second agent, as
Codex, and as a plain read. Two read the second draft, the first of them with a sixth case. They
used 286,285 and 203,721 tokens.

Confirmed and fixed:

- First draft: Next up, the end user's word-for-word text, and an item's opening words weren't
  kept from removal; one sentence about mixed items read either way; the list of what stays
  overlapped the list of records; a check's "target" was undefined; a run of part of a check could
  replace a full run's result; the question after a completed close pointed to a flow whose
  details only not-planned closes print; a decision not to build had no place while its offer
  waited; reasons could be made up after a session was summarized; the audit's removals didn't
  keep findings until moved; "rule 2" was ambiguous in the audit's task; and the audit's report had
  no plan for running over.
- Second draft: a run on another branch, or a run made only to prove a change, could still stand
  as a kind's latest result; "may have changed since" let almost any date stay; an earlier copy
  in git, and a commit-by-commit log in Work in progress, could stay; a record that shows
  something still true could vanish with it; a decision found in a commit the session didn't
  remember could be recorded as its own; the questions after an update had no order, and holding
  one back lost an issue candidate for good; a trigger to decide again could become an issue
  candidate; rule 4's date couldn't be known without dev-home's git log; and rule 6 didn't leave
  check results out of Environments.

Set aside: naming the git command for newer commits (it would bring in pre-approvals), marking
which text the end user approved word for word (nothing marks it today), and gaps that came before
this change, such as several "See also:" links on one item.

## In real use

The first real update under the rules, of one handoff, carried its old State line's one-off
checks into Check results, such as a coverage run that confirmed a fix and a new skill loading
once, and put several kinds in one bullet. The conversion said only to keep each kind's latest,
and the only example of a one-off was a broken copy of the code. The wording now names a fix or
new feature tried once, the conversion drops such runs, and one bullet holds one kind.

The first audit then called checks of how agent products handle the project one-offs, where the
session called them kinds, so the wording now says when such a check is a kind. It also asked
everything only the end user could answer in one list, and the end user asked for one question
at a time, as the update's questions already were.

## Limits

- One run per case, on excerpts, on one model. Codex wasn't run.
- The fixes after the second cold read weren't read again.
- No test covered many updates in a row, so whether repeated sweeps of an environment file
  eventually remove a needed fact is unknown.
- The facts that had to stay were chosen from the excerpts, not by the end user whose handoffs
  they were.

## When to redo it

After a change to what an update keeps or removes, or once audits of large handoffs show a removal
that a later session needed.
