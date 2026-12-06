# Why handoffs grow

Why handoffs keep records of finished work and earlier checks, not only where the work stands:
one dev-home's handoffs measured, and what in the handoff skill's text leads there. Done on
2026-12-05, against the skill at `33a6f95`. No change to the skill was tested here; the change
that followed was, in [Tests of what an update keeps](handoff-keeping-tests.md).

## What the handoffs hold

All 25 handoffs in one dev-home, counted by a script that splits each `HANDOFF.md` at its `##`
headings, with the text before Next up as the State line, and counts every other `.md` file in a
handoff's folder as a further file:

| What | Measured |
| --- | --- |
| Words in all | 188,795: 57,822 in the `HANDOFF.md` files and 130,973 in 204 further files |
| A handoff's words, further files included | median 2,991; the five largest 11,119 to 51,277, together 77% of all |
| State lines | 11,166 words. Three are over 1,000 (4,181, 2,850, and 1,558) and hold 77% of them; the other 22 average 117 |
| Environments' further files | 30,529 words, 20,636 of them in the two largest (11,472 and 9,164) |
| Dates written `YYYY-MM-DD` | 2,859, 1,204 of them in one handoff |
| A commit named after "since", "before", "until", or "after" | 108, in five handoffs |

Every handoff command reads `HANDOFF.md`, State line included; a further file is read when a
session's work needs it.

Read by hand: the opening of each of the three long State lines, the openings of the two large
environment files, one large handoff whole, and part of another's To do section. What they show:

- The long State lines are running accounts. Beside each kind of check's latest result they keep
  earlier runs of it in other forms: on another PC, with a setting changed, with a fix taken out
  to see a test fail. Each form counts as a kind of its own.
- The two large environment files mix what a session needs there, such as where a program is
  and what a check uses, with dated records, such as what a cleanup deleted, which versions have
  since left an install, and what was used before.
- Items say when they were found, raised, proposed, or decided, and what was true before a
  commit, beside where they stand.
- By the counts, the handoffs below the five largest hold little of this: none names a commit
  after "since" or the like, and none has more than 62 dates.

## Causes

Each quote is from the handoff skill's `SKILL.md` or `further-files.md` at `33a6f95`.

1. **An update keeps text that's true, not text that's needed.** It's told to "keep what's still
   true word for word, change what changed, remove what's finished", because "Rewording unchanged
   text makes it drift, and makes merges between PCs more likely to conflict." A record of
   finished work, or of when an item was found, stays true for good, and only work items get
   finished, so no step removes such a record. Keeping old words exactly also makes adding to
   them the easiest way to record a change, such as a clause saying what was true before a
   commit. Rule 2 forbids "done" markers, dated entries, and running logs, but its examples are
   narrow ("a check's result that a newer one replaced, or a list of commits"), and agents work
   through the update's own steps. The wording "keep what's still true word for word" dates back
   at least to `2be527f` (2026-09-29).
2. **The State line keeps a result for each kind of check, and nothing bounds the kinds.** An
   update is to "replace the result of each kind of check this session ran" and keep the others
   ([0090](../decisions/0090-what-the-state-line-holds.md)). A new test, a review, or a check run
   once in another form counts as a kind of its own, so nothing replaces it. The line becomes the
   running log rule 2 forbids while keeping to its words. 0090 came when one State line had
   reached 1,345 words, and its "Look again if" is "State lines still grow".
3. **Further files move text instead of trimming it.** An item over about 100 words moves to a
   file of its own ([0091](../decisions/0091-further-files.md)). That keeps `HANDOFF.md` quick to
   read, and takes away the pressure a long `HANDOFF.md` put on cutting. A file goes only "When an
   item is finished and removed", and in the files an update didn't read, it fixes only what the
   session "made wrong". An environment's file has no item to finish, so it only grows. No line
   warns when a handoff grows: `LARGE` is about an end user's rules.
4. **Every review looks for what's missing, none for what's unneeded.** An update's review
   ([0041](../decisions/0041-what-a-handoff-update-reviews.md)) makes sure a new session will find
   what this one did. The audit's second agent ([0042](../decisions/0042-handoff-audit.md)) reports
   items out of date, contradictory, pointing nowhere, or missing a next step or reasons. Neither
   asks whether a session would act differently without an item.
5. **Environments has no test for what belongs.** "Facts true in only one environment" fits a
   dated record of a run as well as a fact a session needs there.

Behind all five: 0041, 0090, and 0091 each answer information lost or too costly to read (in
0090's tests, its earlier wording dropped a result that nothing else held), and nothing weighs
information kept after it stops being needed.

Not confirmed: the dates on single items may come from updates that keep an item without
checking it again. Rule 4 says facts "were true on the 'State as of' date", but an item kept word
for word wasn't checked on that date, so a date on the item itself is the only honest one.

## Limits

- One dev-home, nearly all of it one end user's projects. Other people's handoffs may grow
  differently.
- The counts are rough: a date or a commit after "since" isn't always history, such as a
  reminder's due date or how long something has waited, which the skill asks for.
- Nobody judged item by item what a session still needs, which takes knowing each project's work.
  The causes come from the skill's text and the passages read, not from a test of agents updating
  a handoff.
- Growth over time wasn't measured.

## When to redo it

After a change to what an update keeps or removes, or to the State line, further files, or the
audit: count again the same way, and read the largest handoffs' State lines and environment files
after their next updates.
