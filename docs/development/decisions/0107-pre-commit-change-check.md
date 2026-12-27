# 0107: pre-commit-change-check

**Built:** yes.

**Decision:** dev-home-toolkit ships a skill, `pre-commit-change-check`, that has the agent check a
project change before it's committed: the change itself, its claims included, and everything else
in the project that it breaks or leaves wrong.

- It runs only when the end user, or a rule of theirs, asks, unless they turn on its preference
  `runBeforeCommit`, off by default. An always-on line then has agents run it before they commit
  a project change, or ask to
  ([0117: Settings for what skills do unasked](0117-settings-for-what-skills-do-unasked.md)).
- The same agent does the check, piece by piece. It starts no built-in review and no second agent
  unless the end user asks. It makes only fixes it can confirm, and reports the rest.
- It runs changed code on a few cases its tests leave out, unless that can't be done there or could
  touch something real, such as a live system.
- It ends with a report in fixed words, `Pre-commit change check:` and `full`, `fixes only`, or
  `skipped`, with what it compared statements with, what it ran the code on, and what it searched
  for, so the end user can tell what was checked.

Decided by the developer on 2026-12-21, and changed on 2026-12-26 (a preference, in place of a
built-in rule) and again on 2026-12-26 (running the changed code, and saying so in the report).

**Why:**

- Agents asked to commit changes that still had mistakes, after saying they had checked. In one end
  user's sessions, about 80 of the 100 checks they asked for found something to fix, mostly text
  that claimed more than the evidence or that the change had made wrong elsewhere, and in 71 the
  agent had just said it checked something ([the logs and the
  tests](../research/pre-commit-change-check-tests.md)).
- Always checking before a commit is a choice about how someone works, and it costs tokens on each
  commit, so having the skill doesn't decide it.
- The built-in reviews look for bugs in code. Neither Claude Code's `/code-review` nor Codex's
  `/review` is documented to check what docs and commit messages claim, or docs elsewhere that a
  change made wrong (read 2026-12-21). In the same sessions they, and second agents, cost four to
  six times what a check by the same agent did.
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

**Costs:**

- The description's 56 words, in every session where the skill is added; the skill's 525 words, each
  time it loads; the check itself; and, with the preference on, about 28 words in every session.
- Drafts that ask for the code to be run found fewer wrong statements: 5 to 8 of 12 in one past
  change, against 11 of 12 before. The report's "compared each statement with" is meant to make up
  for that, and no finished test shows whether it does.
- An agent may ask the end user before it runs a throwaway script, as Claude Code does in its Manual
  mode.

**Options set aside:**

- An operating rule for everyone who has the skill: it takes away the choice of having the skill
  without the check at every commit.
- A built-in rule ([0067](0067-built-in-rules.md)), or a line on the skill's page for end users to
  copy into their own rules, as until 2026-12-26: 0117 says why.
- Calling the built-in reviews: see Why. They also differ by agent.
- Only a rule, with the steps in it: every session would load them, long before the commit.
- Loading the skill again for each commit: Claude Code adds only a note when its text hasn't
  changed, unless the call's arguments differ (its skills page, read 2026-12-26), and in a session's
  second check agents ran the code without it, in 2 of 2 runs.
- The names "Change check", which doesn't say when it runs, and "Pre-commit check", also a git
  hook's name.
