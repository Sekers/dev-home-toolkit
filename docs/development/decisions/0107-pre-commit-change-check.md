# 0107: pre-commit-change-check

**Built:** yes.

**Decision:** dev-home-toolkit ships a skill, `pre-commit-change-check`, that has the agent check a
project change before it's committed: the change itself, its claims included, and everything else
in the project that it breaks or leaves wrong.

- An always-on line has agents run it before they commit a project change, or ask to, unless the end
  user turns off its preference `runBeforeCommit`, on by default. It then runs only when they, or a
  rule of theirs, ask
  ([0117: Settings for what skills do unasked](0117-settings-for-what-skills-do-unasked.md)).
- The same agent does the check, piece by piece. It starts no built-in review and no second agent
  unless the end user asks. It makes only fixes it can confirm, and reports the rest.
- It runs changed code on a few cases its tests leave out, unless that can't be done there or could
  touch something real, such as a live system. A settings file that a program reads counts as code.
- Its steps are in the order the work happens: check the change, run its code, check everything
  else, fix, then go over the wording again.
- When the change includes code, it goes over the wording a second time, last, once the code is
  fixed: every statement in the whole change, and a search for what describes any code it fixed.
- It ends with a report in fixed words, `Pre-commit change check:` and `full`, `fixes only`, or
  `skipped`, with what it compared statements with, what it ran the code on, what it searched for,
  and which files' wording it went over again, so the end user can tell what was checked.

Decided by the developer on 2026-12-21, and changed on 2026-12-26 (a preference, in place of a
built-in rule), again on 2026-12-26 (running the changed code, and saying so in the report), on
2026-12-27 (the second look at the wording, fixing as a step of its own, and settings files as
code), and on 2026-12-29 (the preference on by default).

**Why:**

- Agents asked to commit changes that still had mistakes, after saying they had checked. In one end
  user's sessions, about 80 of the 100 checks they asked for found something to fix, mostly text
  that claimed more than the evidence or that the change had made wrong elsewhere, and in 71 the
  agent had just said it checked something ([the logs and the
  tests](../research/pre-commit-change-check-tests.md)).
- Always checking before a commit is a choice about how someone works, and it costs tokens on each
  commit, so it's a preference. It's on by default because only "off" hides what it does: with it
  on, each report shows the end user what the check found, and they can turn it off, while with it
  off nothing shows what it would have caught. On one PC, 25 of 27 reports said something was fixed,
  and checking took an estimated 4 to 6% of all usage
  ([measurements](../research/pre-commit-change-check-tests.md#what-share-of-all-usage-it-takes)).
- The built-in reviews look for bugs in code. Neither Claude Code's `/code-review` nor Codex's
  `/review` is documented to check what docs and commit messages claim, or docs elsewhere that a
  change made wrong (read 2026-12-21, and again 2026-12-27). In the same sessions they, and second
  agents, cost four to six times what a check by the same agent did.
- Its wording starts from the sentence that end user typed. A first wording asked for "as few turns
  as you can", to save the conversation being read again, and what breaks. It found none of the
  known mistakes in its tests, with the lines on screen, so the steps now go piece by piece and ask
  what's missing too.
- The report has fixed words because an agent's "I checked" meant so little, and a commit question
  without it is plainly incomplete.
- Running the code is a step of its own because "full" could mean the code was only reread. One such
  report came just before a check with odd inputs that found two bugs. In tests, agents with the
  wording until 2026-12-26 ran changed code on cases of their own in 2 of 7 runs, and with the
  drafts that ask for it in 20 of 21 ([the tests](../research/pre-commit-change-check-tests.md)).
- The report asks what the statements were compared with, and what the code was run on, because
  agents seem to do what it makes them account for. The skill mostly loads once a session, so in
  later checks the report's form is what they still repeat.
- The second look at the wording makes up for wording problems missed once the check ran code too.
  Drafts with the code run but no second look found 1 to 5 of 10 in one past change, over 11 runs,
  against 4 to 8 before. With a second look, 8 runs found 5 to 7 each, 6.4 on average against 3.5,
  and all ran the code. The wrong text had been on screen, and a draft that told agents where else
  to look did no better
  ([the tests](../research/pre-commit-change-check-tests.md#a-second-look-at-the-wording)).
- That look comes last because a fix to the code can make a comment, help text, or a docs page
  wrong. In all 5 runs of one past change where the check fixed code, with no second look, the agent
  ran the tests again and never went back to the wording.
- Fixing is a step of its own, just before that look. Its rules used to be spread over the last
  step, a paragraph after it, and the report section, and each change to one had to make an
  exception in another. In both runs of a draft where two of them disagreed, the agent reread only
  its own fixes, and 6 of the 16 points two fresh agents' reads raised came from where they met.
- The first step has the agent write the commit message out. In 8 runs of drafts that didn't ask for
  that, the message first appeared in the same reply as the report. With the sentence among the
  definitions, one run of 3 wrote the message's first line before checking, and all 3 reports said
  the message had been checked. No run has tried it in the first step.
- A settings file counts as code because both reads expected an agent to report "no code changed"
  for one, without trying it in the program that reads it.

**Costs:**

- The description's 61 words, in every session where the skill is added; the skill's 707 words, each
  time it loads; the check itself; and, with the preference on, about 28 words in every session.
- Someone who doesn't want the check pays for it, in usage and a few minutes a commit, until they
  turn it off. The report doesn't say how to, or what the check cost.
- The second look added about $0.16 to a test run's $0.70. In a long session it costs more, since
  each extra turn reads the conversation again: about $0.25 a check with code, estimated for one
  end user's sessions, which held about 500,000 tokens at the median check.
- It still misses things. One run said its second look found nothing more, with two wrong sentences
  left.
- An agent may ask the end user before it runs a throwaway script, as Claude Code does in its Manual
  mode.

**Options set aside:**

- An operating rule for everyone who has the skill: it takes away the choice of having the skill
  without the check at every commit.
- The preference off by default, as until 2026-12-29: see Why.
- Asking about it in a question of its own in setup, with no answer filled in: end users would
  choose before they've seen it work, and whoever says no never finds out what it catches.
- Having agents offer it at each commit: one more question every time.
- Leaving out small commits: of 94 in two projects from 2026-12-22 to 2026-12-29, 4 changed 5 lines
  or fewer, so it would save little.
- A built-in rule ([0067](0067-built-in-rules.md)), or a line on the skill's page for end users to
  copy into their own rules, as until 2026-12-26: 0117 says why.
- Calling the built-in reviews: see Why. They also differ by agent.
- Only a rule, with the steps in it: every session would load them, long before the commit.
- Loading the skill again for each commit: Claude Code adds only a note when its text hasn't
  changed, unless the call's arguments differ (its skills page, read 2026-12-26), and in a session's
  second check agents ran the code without it, in 2 of 2 runs.
- The second look before any fix: it found about as much, but can't see wording that a fix makes
  wrong. A line after the fixes to search for that wording would be missing from the report's form,
  so later checks in a session would likely lose it.
- One look at the wording, moved to the end: cheaper, but no test had it, and two looks are what the
  tests support.
- The second look for changes without code too: it would cost more on about 6 in 10 of one end
  user's checks, for a gain expected to be small. In the past change above, the wording that rarely
  ran code averaged 5.7 of 10 with one look, against 6.4 with two and the code run. No test has
  tried it on a change without code.
- A separate agent for the wording: it costs extra every time, and two separate runs with one look
  each found about 4.5 of the 10 between them, fewer than one run with two looks.
- A script that gathers the whole change for the agent: it adds time and a permission to every
  check, and none of the 30 test runs cut the change short.
- The names "Change check", which doesn't say when it runs, and "Pre-commit check", also a git
  hook's name.
