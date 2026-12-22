# 0106: Questions from an update or audit

**Built:** yes.

**Decision:** before `/handoff update` or `/handoff audit` asks anything, it counts every question
waiting for the end user, whatever it's about: its own, each offer, and any question but an offer
that the session asked earlier and that's still unanswered. It asks one per message, each under a
line such as `**Question 2 of 4**`, even when there's only one.

- Questions that belong together come one after another, and one that others depend on comes before
  them, even where that changes the order a step gives. Two become one question only when one answer
  settles both.
- A question asked again, and a follow-up its answer brings, such as approving exact text or a
  commit, keep the question's number.
- One count covers the whole command. When the total changes, the agent says so and counts on. An
  audit's first questions come while its second agent runs ([0042](0042-handoff-audit.md)), so they
  say that more may come.
- When the end user turns to something else, the agent does that, then goes on. It asks the open
  question again, but never an offer, which nothing repeats in one session
  ([0040](0040-answers-to-offers.md)).
- Moving text into the project's files takes two answers for each commit: one for the exact text of
  all its edits, and a follow-up to commit and push. The agent drafts the text without asking first
  whether to, unless that takes more reading than the rest of the update, and checks it before
  showing it.

Decided by the developer on 2026-12-21.

**Why:**

- Only an audit's last step asked for a count. In sessions from 2026-12-06 to 2026-12-21, all 15
  audits that asked anything gave one at some point, but of about 8 updates that asked two or more
  questions, only 2 gave one first. One audit gave none with its first question, then said "4
  questions are waiting" after the second agent's report. Those sessions also loaded an end user's
  own rules, so they don't show how agents do without them.
- A number on every question, not only a count at the start: one question often takes several
  answers. In one of those audits, three questions took seven messages, with text to approve, a
  correction, and a commit among them.
- One question per message: [0042](0042-handoff-audit.md) says why.
- Text for the project is checked before it's shown: in the same sessions the end user asked for a
  check of such text seven times, in six runs, and each check found mistakes in what they had
  already been shown, four times only when the agent asked to commit. Asking first whether to draft
  it added a round for nothing: it was asked four times, and answered yes each time.
- The session's own open questions count too, since the end user wants to know how many answers are
  still needed, not which step asks.

**Costs:** about 365 words in the update steps, read once in a session that updates, audits, or
files an issue. An audit's total can grow partway. Each move into the project costs a check, wasted
when the answer is no.

**Options set aside:**

- Only saying how many are coming, where that was missing: it leaves nothing to keep the end user's
  place through the follow-ups.
- Counting from 1 again after the second agent's report: one command would ask two questions
  numbered 1.
- Leaving it to an end user's own rules: nobody else would get it.
- One answer for the text, its commit, and its push: a mistake the check missed would go straight
  into the project, with nobody having seen the edit in place, and the project's checks can change
  the text after the yes.
- Editing the project first, then asking once to commit: text nobody approved would sit in the
  project, where other sessions and an audit's second agent read it as the project's own.
- The operating rules, or the part of the skill every handoff command loads: only updates and audits
  ask a series of questions, and every session, or every handoff command, would pay for the words.

**Look again if:** agents drop the number partway through a question's follow-ups, another command
starts asking a series of questions, or updates start using an agent product's question tool.
