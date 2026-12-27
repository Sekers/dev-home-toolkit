# 0040: Answers to offers

**Built:** yes, except: knowledge candidates and update notices don't offer these answers yet, nor
does the offer that isn't built, copied skills; and built-in rules, with answers of their own,
aren't built.

**Decision:** every question that offers something a person can take or turn down uses the same
answers, built and planned offers alike: issue and knowledge candidates, setup's optional lists
(Claude Code folders and recommended settings), the `NEW` line, dev-home-toolkit updates, and
copied skills. Built-in rules, skills at a run of setup by hand, and an agent's offer to update the
handoff have answers of their own, departures below. Changed on 2026-10-16, 2026-10-18, 2026-10-24
(a recommended setting is an offer, with no diff to approve), 2026-11-09 (skills at a run by hand),
and 2026-12-26 (offers to update the handoff). Two terms:

- **Session:** one conversation with an agent. A new conversation, or `/clear`, starts a new
  one; resuming a conversation continues it. At a terminal, one run of setup is one session.
- **Trigger:** the moment a question comes up, which each offer defines, such as a
  `/handoff update` in which the session changed the item, or every session until answered for
  a `NEW` line.

| Answer | Remembered | Asked again |
| --- | --- | --- |
| Yes, in the offer's own words, such as "Create a GitHub issue for it" | It's done | Never, for that item |
| Skip (no reminder) | Nothing | Not in this session; later only when its trigger fires again |
| Remind me next session | Yes | The first time it comes up in a later session |
| Remind me in N days | Yes, with the date | The first time it comes up on or after that date |
| No (never ask again) | Yes | Never, for that item; for an item with versions, a newer version is a new offer |

- The yes answer says what it does and where, never only a verb such as "File it".
- Nothing is asked twice in one session, whatever the answer. Saying nothing changes nothing, not
  even an earlier answer: a reminder that's due stays due, so a later session asks again. Skip,
  by contrast, ends a reminder.
- A list of items of one type adds All, All recommended (when items have recommendations),
  None, and Ask for each, which asks the answers above for each item. Skip and the reminders
  can also answer the whole list. Items of different types are never in one list: each type
  gets its own question.
- A question lists only the answers that do something different for it, each with its note in
  parentheses, so it explains itself. A `NEW` line comes back every session anyway, so it offers
  no "remind me next session". That's part of the standard, not a departure.
- A knowledge candidate's reminder or no needs a record in dev-home of the finding and its
  evidence, with the answer; where it's kept is decided when it's built.

**Departure:** approving exact text, such as a draft's "Save, commit, and push this?" or the
change to `dev-home.json` that setup shows, stays yes or no. It's one change shown once, not an
offer that comes back.

**Departure:** the `NEW` line for a new skill is a notice, not an offer. The skill already works
at its default, so the line says once what happened and how to change it, with no answers, as a
new preference gets no line at all ([0036: New items](0036-new-items.md)). A folder setup hasn't
asked about is still an offer, with the answers above, so a folder can hold a reminder
([0049: Answers in the settings](0049-answers-in-the-settings.md)).

**Departure:** at a run of setup by hand, skills and preferences with no answer get one
question, "Change any of these? [y/N]", in place of these answers. Each already works at its
default, so there's nothing to take or turn down: Enter saves that default, and a yes opens the
settings menu's Skills section to change any of them
([0035: Skills per PC](0035-skills-per-pc.md),
[0033: Prompts for optional lists](0033-prompts-for-optional-lists.md)).

**Departure:** a new built-in rule is announced in one `NEW` line for its batch, once. Its answers
are `added`, `not added`, `default`, and `unanswered`, as for skills, with no reminders: a rule
loads in every session, so it never applies without a yes, and a line in every session would cost
attention for something optional ([0067: Built-in rules](0067-built-in-rules.md)).

**Departure:** an agent's offer to update the handoff, made outside the handoff skill's commands, can
come more than once in a session, and has no reminders. Its lasting no is the preference
`offerUpdates`. Each covers the work done by then, and one passed over waits for the next point
where the agent may offer
([0116: When agents offer a handoff update](0116-when-agents-offer-a-handoff-update.md)).

**Why:** the offers grew one at a time, with different words for the same idea ("decide later",
"remind me later", "skip this version"), and "later" never said when. Defining each answer by
what's remembered and when it comes back makes every question mean the same thing. One type per
list keeps a quick "All" from accepting something the person didn't look at.

**Options set aside:** a "later" with no time (nobody can tell when it comes back); "not now"
beside "remind me later" (both sound like a reminder will come); one answer for a list of mixed
types.

**Look again if:** an offer needs an answer these don't cover.
