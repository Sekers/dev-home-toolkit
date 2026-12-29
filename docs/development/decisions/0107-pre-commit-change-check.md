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
  else, fix, then go over the wording.
- It goes over the wording once, last: every statement in the whole change, compared with the
  evidence and with what the code did when run. After a code fix, it also searches for what
  describes the code it fixed.
- A commit message that already exists is checked like the rest of the change. The skill doesn't ask
  for a new one, which agents write with the report, and the report doesn't say it was checked.
- It ends with a report in fixed words, `Pre-commit change check:` and `full`, `fixes only`, or
  `skipped`, with which files it went through, what it ran the code on, what it searched for, and
  what it compared the statements with, so the end user can tell what was checked.

Decided by the developer on 2026-12-21, and changed on 2026-12-26 (a preference, in place of a
built-in rule), again on 2026-12-26 (running the changed code, and saying so in the report), on
2026-12-27 (a second look at the wording, fixing as a step of its own, and settings files as code),
and on 2026-12-29 (the preference on by default, one look at the wording, last, and a commit message
checked only when there already is one).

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
- The wording comes last because a fix to the code can make a comment, help text, or a docs page
  wrong. With the wording checked in the first step only, the agent never went back to it in any of
  the 5 runs of one past change where the check fixed code. Going over it at the start also finds
  less: of 10 wording problems in another change, 11 runs that ran the code too found 1 to 5, 3.5 on
  average, with the wrong text on screen. At the end, 4 runs found 3 to 7, 5.75 on average
  ([the tests](../research/pre-commit-change-check-tests.md#one-look-at-the-wording-last)).
- One look does nearly as much as the two that code changes got from 2026-12-27 to 2026-12-29, one
  in the first step and one last, which found 5 to 7, 6.4 on average, over 8 runs. In 41 real
  checks, the second look found something in 12, mostly minor, and never a bug in code. The end user
  couldn't tell from its report line, "Wording again, after any code fixes", why the wording was
  gone over again. One look needs no such line, and takes about 1.6 fewer turns.
- Checking the wording after the code runs hasn't been seen to cost the code check anything: all 5
  runs on three changes with bugs in their code found the bugs that earlier wordings had.
- Fixing is a step of its own, just before the wording. Its rules used to be spread over the last
  step, a paragraph after it, and the report section, and each change to one had to make an
  exception in another. In both runs of a draft where two of them disagreed, the agent reread only
  its own fixes, and 6 of the 16 points two fresh agents' reads raised came from where they met.
- The skill asks for no new commit message because agents write one anyway, once they know what the
  check found. Asked to write it first, they often didn't: in 26 of 72 real reports, and in all 9
  test runs with that sentence in the first step, the message first appeared with the report, and
  many of those reports said it had been checked. Written with the report, it held up as well: 1 of
  25 real messages was changed before the commit, against 5 of 42 written earlier. Checking a
  message changed something in about 1 in 10, and never found a mistake that affected code
  ([the numbers](../research/pre-commit-change-check-tests.md#when-the-commit-message-is-written)).
- A settings file counts as code because both reads expected an agent to report "no code changed"
  for one, without trying it in the program that reads it.

**Costs:**

- The description's 61 words, in every session where the skill is added; the skill's 688 words, each
  time it loads; the check itself; and, with the preference on, about 28 words in every session.
- Someone who doesn't want the check pays for it, in usage and a few minutes a commit, until they
  turn it off. The report doesn't say how to, or what the check cost.
- One look may find a little less than two did, or vary more: one run of 4 found only 3 of the 10
  wording problems, where none with two looks found fewer than 5.
- It still misses things, and its report doesn't show what: that run named what it fixed, and
  nothing about the rest.
- Nothing goes over a new commit message once it's written, so a slip in it can go unnoticed.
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
- Two looks at the wording for a change with code, with a clearer report line: see Why.
- A second look only after a code fix: for the other changes it leaves the one look at the start,
  which found the least. Of the 41 checks above, 6 say running the code led to a fix.
- Going over the wording last, but before any fix: it can't see wording that a fix makes wrong. A
  line after the fixes to search for that wording would be missing from the report's form, so later
  checks in a session would likely lose it.
- Having the agent save a new commit message to a file before it goes over the wording: 1 of 3 test
  runs saved none, and its report still said the message was checked.
- Telling the agent to write a new commit message last, from what the check confirmed: it writes it
  then without being told, and nothing shows that the rest would help.
- A second agent at every commit: two separate runs with one look at the end found 8.2 of the 10
  between them on average, against 5.75 for one, but 64 agents asked to check a change on one PC
  cost $2.13 each at the median, on top of the check. An end user can ask for one.
- A copy of the conversation for the wording (a fork, in Claude Code): not tested. It knows what the
  agent knows, so it may share its blind spots, and each of its turns reads the conversation again.
- A script that gathers the whole change for the agent: it adds time and a permission to every
  check, and none of the 30 test runs cut the change short.
- The names "Change check", which doesn't say when it runs, and "Pre-commit check", also a git
  hook's name.
