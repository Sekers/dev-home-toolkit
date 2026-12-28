# 0093: Keeping Next up current

**Built:** yes.

**Decision:** Next up is the end user's plan: what to do next, and in what order, is theirs to decide.
Agents keep it current in two ways, in `/handoff update` and `/handoff audit`:

- **Upkeep,** made without asking, and quoted in the report: removing what's finished, even part of a
  step; writing in what the end user clearly decided in the session, and no more; and correcting
  words that are out of date, such as a version, a count, or a pointer, when what to do and its order
  stay the same.
- **A suggestion,** which needs a yes: any change to what gets done, or when, that the end user hasn't
  clearly decided. An update makes one only when the session's work, a newer commit, or new
  information gives a reason, or when no step is left and the handoff shows what comes next. It shows
  the whole Next up as it would read, says why, and asks once, for a yes or no, as for any exact text
  ([0040](0040-answers-to-offers.md)). A change that could be either kind is a suggestion.

When Next up is empty or its plan no longer fits, `/handoff` and `/handoff next` say what the agent
would start with and why, and save nothing. An update suggests nothing for a Next up that was already
empty, since the next read does. Suggestions leave out what the end user has put off. A step an agent
writes is short: the work, and the item that holds its details. Text after `/handoff update`, such as
"keep next up", still decides. There's no setting. Decided by the developer on 2026-11-07, changed on
2026-12-24 (everything but removing what's finished).

**Why:**

- Next up exists to answer "what's next?", and mostly couldn't. In one end user's Claude Code sessions
  on one PC, from 2026-11-07 to 2026-12-24, they asked that in some form 50 times, and Next up was
  empty 36 of those times. It was empty in 13 of 26 plain `/handoff` reads. No step told an agent to
  suggest a plan.
- Next up went out of date mostly because it repeated details that other items hold. Of 12 cases
  found in those sessions, 8 were repeated details, such as a version, and 4 were about the plan, such
  as the order of steps. All 12 came from a Next up of over 60 words.
- Only the end user could reword it, so agents left words they knew were wrong: at least 8 reports
  named a step that was out of date, or might be finished, and left it. That rule was in the skill's
  first version, with no reason recorded. The reason given later, that the plan is in the end user's
  own words, mostly didn't hold: of five requests that set it, four had the agent write it.
- What separates the two kinds is whether what gets done, or when, would change. A line between facts
  and the plan doesn't work: a version is a fact, but can change what a test runs on.
- Asking works for what's left: of 85 updates and audits that ended with a question, 8 got no answer.
- Finished work comes out without asking: the question "Next up looks done: clear it?" was answered
  yes 6 times in 7 and never no, in transcripts from 2026-10-02 to 2026-11-04, and with no answer it
  left finished work for the next session to start on.
- Work found finished in the project counts, not only the session's own, and so does part of a step:
  in tests, a step a contributor had finished stayed, and an agent kept a half-finished step whole, so
  the next session would have started by adding something that already existed.

**Costs:** about 150 words in `SKILL.md`, read on every handoff command, and about 225 in the update
steps, read once in a session that updates, audits, or files an issue. A wrong upkeep change stands
until the end user reads the report; git keeps the old text, and `/handoff next` restores it. A no to
a suggestion isn't recorded, so a later session can raise it again when new work gives it a reason.

**Options set aside:**

- Leaving out-of-date words and only reporting them, as before 2026-12-24: the next session starts
  from a wrong step.
- Asking about every out-of-date word: a question for corrections that were never turned down.
- Correcting whatever is already settled, with a list of what counts: in a test, an agent added work
  worded as a condition, and removed something the end user still had to decide.
- Letting agents rewrite Next up freely: it stops being the end user's plan.
- Suggesting only in updates and audits: a session that opens with an empty Next up still leaves the
  end user to ask.
- Saving suggestions in Next up, marked as such, without asking: it mixes the plan with ideas nobody
  approved, which go out of date too, to help with the few questions that get no answer.
- Keeping the question before removing what's finished, or asking only about work finished
  elsewhere: the question comes back for something nobody turned down.
- A setting for asking: a per-PC setting for a file every PC shares, skill text for both behaviors,
  and tests and docs for both, while the text after `/handoff update` already covers an exception.
- Removing only the session's own work: steps finished elsewhere stay.

**Tests:** on 2026-12-24, on paper only, one fresh agent each, on Opus 5.6
([costs](../research/fresh-read-cases.md)). The wording that corrects whatever is settled failed on
the two points above. This wording, before its last changes, changed no plan without asking in the 7
cases of 24 meant to tempt it, and suggested in each case that called for one. In two others, where
the end user had decided an order, the agent also narrowed a step and dropped a waiting one, so "and
no more" was added. The final wording was right in one real update in Claude Code, on 2026-12-24,
and in one run in Codex, on 2026-12-28 (0.180.0-alpha.5.1 through `codex exec`): each took out
what was finished without asking, and asked before saving a new order.

**Look again if:** end users often turn suggestions down or undo upkeep, or agents make plan changes
as upkeep.
