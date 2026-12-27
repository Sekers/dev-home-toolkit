# 0042: /handoff audit

**Built:** yes.

**Decision:** `/handoff audit` first does a full update, as `/handoff update` does, and commits it,
then starts a second agent, with no context from the session, which reads the whole handoff, the
further files its items link to ([0091: Further files](0091-further-files.md)), and the project
files its items point to. It reports each item a new session couldn't act on: out of date,
contradicting another item, its own further file, or the project's files, leaving out a rule its
further file says always to follow, pointing to something that doesn't exist, unfinished work
without its next step, or a decision without its reasons. It then lists the text that the handoff
skill's rule 2, or the paragraph that ends its "Sections", keeps out of a handoff
([0096: What a handoff keeps](0096-what-a-handoff-keeps.md)), and any Check results bullet that
holds no kind ([0090](0090-what-the-state-line-holds.md)), one line per item with its file, line
range, first words, and kind of record, the longest first, and names the files and sections that
didn't fit in its report of at most 1,500 words. The session checks each finding, fixes what the
handoff or the project's files settle, removes that text from every item, or offers to move into
the project what belongs there, as 0096 says, commits, and asks about the rest. It treats Next up as
an update does ([0093: Keeping Next up current](0093-keeping-next-up-current.md)), and never rewords
other text the handoff keeps word for word (0096), which removing part of it does.

The audit also cleans up. The second agent says which items are finished, could be combined, belong
elsewhere, or could be dropped, never by age alone. The session does only what's clear-cut without
asking: it removes what's finished, merges two items that say the same thing, and moves items and
environments' subsections past 100 words into files of their own ([0091: Further
files](0091-further-files.md)), which a `facts.py` topic, `long-items`, finds. It asks about the
rest in groups of at most ten that need the same answer, in plain words, one question for each
group, its items numbered. [0114: Whose idea an item is](0114-whose-idea-an-item-is.md) says why
they aren't lettered, and how what the end user keeps is marked, so no later audit asks about it
again. "bring back 3" restores one from git. When they stop, or want to go on later, the questions
left are saved in one Work in progress item that names the items they cover, so a later session can
ask them.

The update's own questions, such as the text of an item to move into the project's own files, wait
until the second agent is running, and are then asked one at a time, each answer's change
committed on its own; in Codex, whose chat waits for the second agent, they come after the audit.
[0106](0106-questions-from-an-update-or-audit.md) says how both sets are counted and numbered. Its
report starts by saying whether the end user can start a new session, which its update holds back
([0103: What a new session won't have](0103-what-a-new-session-wont-have.md)). Then it asks one
question per message: first each held question still waiting, then each thing only the person can
answer, such as a missing reason. It runs only when asked, after a message saying it takes minutes
and costs more than most commands. In Claude Code it runs in the background; in Codex the chat
waits, as OpenAI's docs describe. It runs on the session's model and effort, unless the command
names a model or effort, such as `/handoff audit sonnet xhigh`; a model named without an effort
runs at xhigh. There is no setting for either. Changed by the developer on 2026-10-23 (the update
first, and when its questions are asked), 2026-11-07 (the example of a held question, the report's
ending, and further files), 2026-12-05 (text no session needs, and its questions one per message),
2026-12-15 (text that belongs in the project or that the person hasn't seen), 2026-12-19 (what a
new session won't have), 2026-12-21 (numbered questions), 2026-12-24 (Next up, and cleaning up),
and 2026-12-26 (the questions left when the end user stops, and who gets the list of items).

**Why:**

- Cleaning up: 25 audits traced from 2026-11-07 on, each with its update, removed 18 to-dos and
  added 14, and only 7 removed any. The second agent looked for what's wrong, never for whether an
  item belongs. Combining matters most: in a trial on 131 to-dos, one agent would have combined 28
  into 8, and dropped or moved 15. It asks, because at least two of those 15 were the end user's
  own, and most items don't say whose they are. Age doesn't decide: some of the oldest were ones
  the end user asked for.
- The cleanup's one test, on 2026-12-24: a fresh agent on Opus 5.6, given this task on a copy of a
  handoff with 146 items, would have combined 42 into 12, moved 4, and dropped 4, none of them
  marked as the end user's, each with its reason ([costs](../research/fresh-read-cases.md)). A real
  audit on 2026-12-25 asked the questions that follow, and its 146 items became 104.
- The questions left when the end user stops: the steps saved nothing about them, so asking them
  again took another audit or a search of the session's log. In the sessions checked, nobody
  stopped an audit partway, but on 2026-12-22 and 2026-12-25 an end user put off a question from
  other work, meaning to go on later.
- Only the session gets a list, and only of the items to move. From 2026-12-24 to 2026-12-26, the
  second agent was meant to get a line for every item, with its length, who it's from, and its age.
  In both runs that had those lines, it then read the whole handoff, which holds all of that but the
  lengths and ages, and neither report used either one. Copying 146 lines into its task would have
  taken about 7,400 tokens. No cleanup has run without them yet.
- The list includes environments' subsections, which 0091 moves the same way. On 2026-12-26, 8 of
  the 38 in one dev-home's handoffs were past 100 words with no file of their own, 7 of them since
  before that rule. Updates leave those for an audit, whose steps had never named them.

- An update fixes what its session did, so items that earlier sessions left out of date pile up.
  On a 900-line handoff, on 2026-10-08, a second agent found four such problems that every update
  had kept.
- The update first: a second agent reading an out-of-date handoff spends its time on what an
  update fixes more cheaply, such as items that commits since the State line's check have
  overtaken. It can't catch closed GitHub issues, which only the update checks, or anything only
  the session knows. Even a session that did nothing may find commits and closed issues that came
  in since the last update. The update reads the whole handoff, a good share of the audit's cost
  on a long one (a 2,000-line handoff is about 62,000 tokens), but an audit of an out-of-date
  handoff wastes more.
- The questions while the second agent runs: the person has just typed the command and is likely
  there, and the minutes of waiting aren't wasted. The second agent only reads, and a finding
  whose text changed after it read it is dropped, so an answer given meanwhile can't clash with
  the audit. Codex's chat waits for the second agent, so there the questions come after it.
- The example of a held question is one an update asks before committing, which an audit's update
  holds back; an issue candidate comes after the commit anyway.
- One question per message: in the first audit under 0096 (2026-12-05), a list ending "Answer
  any of these" made the person ask for one at a time, and a short reply such as "yes" to a list
  is ambiguous.
- It fixes rather than only proposing, because a handoff is a status note kept in git, and
  `update` already edits on a typed command. Claude Code's `/doctor prompt-audit` only proposes,
  because the instruction files it edits change every later session.
- The session reads only the parts of the handoff that the findings point to, not the whole file
  again. In the first real audit, on 2026-10-08, re-reading all 900 lines was three-quarters of
  what the session itself read, and its share came to about half of what the second agent cost.
  An edit that replaces only its target keeps what other sessions changed elsewhere, and Claude
  Code 2.1.295 lets a file be edited after reading only part of it (checked on 2026-10-09).
- On request, because of the cost: on that handoff, on 2026-10-08 with Claude Code 2.1.295, one
  audit took 0.6 to 15 minutes, and $0.03 to $1.12 at that day's API prices, by model and effort.
- The first real audit, later the same day on the same handoff, ran on Opus 5.5 at xhigh: 3.6
  minutes and about $1.44 at the same prices. It found 7 of the 9 known problems still there,
  plus 3 no test run had reported, and nothing it reported was wrong.
- Model and effort, from 11 runs on the same handoff on 2026-10-08, with Opus 5.5, Sonnet 5.5,
  and Haiku 5.5, scored against 12 known problems:
  - Effort mattered more than the model: Sonnet found 2 at medium and 8 at xhigh, and Haiku found
    4 and 6. Opus found 6 at both medium and xhigh, at medium in under half the time.
  - Max was slower and found no more.
  - No run found everything, and two identical runs found different problems.
  - Naming the kinds of problems in the prompt didn't raise the scores, but it made the runs cover
    every section, and gives the skill one list of what counts.
- A model named without an effort runs at xhigh, because Claude Code would otherwise run it at the
  level saved for that model, or its default, which is medium for the 5.5 models (Claude Code
  2.1.295, 2026-10-08). The session's own effort can't be read by a script, so the skill can't
  carry it over to another model.
- The name: Claude Code uses "audit" for the same kind of check; "check" is used loosely across
  the skill; and "review" is both agents' command for reviewing code.
- Text no session needs: updates leave records in items they don't change
  ([0096](0096-what-a-handoff-keeps.md)), and the second agent already reads every item and further
  file. Two judges remove more safely than one: in the tests, the second agent flagged none of the
  facts that had to stay ([tests](../research/handoff-keeping-tests.md)). Its report grew to 1,000
  words because that list, for 5,500 words of handoff, ran past 600. One line per item, with its
  line range, lets the session read only those lines, not whole sections.

**Options set aside:**

- An audit on every update: minutes and cost every time.
- Reporting without fixing: a second round for every audit.
- Two second agents at once, with their findings merged: about a third more found in the same
  time, at twice the cost. Running the audit again does the same when wanted.
- A setting for the audit's model and effort: the command's options cover the occasional change,
  and each agent product has a default for every second agent (Claude Code's
  `CLAUDE_CODE_SUBAGENT_MODEL`; Codex's `agents.default_subagent_model` and
  `agents.default_subagent_reasoning_effort`).
- A fixed model for each agent product: names go stale, and none was tested in Codex.
- Asking before starting: the typed command is the go-ahead, and the message says the cost.
- The names `check`, `review`, and `fresh-read`.
- A separate `/handoff update audit` command, also typed as `/handoff audit update` (decided on
  2026-10-09, never built): one more command to learn and to tell apart from an update's own text,
  while a plain audit would still read a handoff that may be out of date.
- An update only when something changed: the issue check is needed on every audit anyway, and a
  wrong guess about the session's work audits an out-of-date handoff.
- Typing `/handoff update`, then `/handoff audit`: two commands, and nothing makes the update come
  first.
- The update's questions before the audit: it waits until they're answered, so someone who walked
  away comes back to nothing done. After it: minutes of waiting for questions that were ready at
  the start.
- One commit when the audit finishes, for the update, the answers, and the fixes (2026-11-07): it
  saves one sync, about 1.7 seconds, on a rare command, while the update's work would wait
  uncommitted for the audit's minutes. It was weighed while an update still asked before clearing
  Next up, which a single commit would have let share the update's commit
  ([0093](0093-keeping-next-up-current.md)).
- The invitation and a held question in one message, as approved on 2026-10-23; or no invitation
  at all, which leaves the person unsure that answering a listed item gets it added.
- A list of what only the person can answer, ending "Answer any of these and I'll add it, commit,
  and push." (2026-10-23 to 2026-12-05): the person asked for one at a time.
- A line suggesting an audit once a handoff passes a size (2026-12-05): size can't tell a tidy
  large handoff from a cluttered one, so it would suggest audits that find little.
- Records grouped by section rather than listed by item: the session would read whole sections
  again to check them.
- Saving the audit's questions before asking the first: it covers a session that just ends, but
  every audit with several questions would write a list and keep it up to date. Of 19 updates and
  audits with numbered questions, none ended with an answer missing.
- A line for every item for the second agent, whether copied into its task, saved in a file, or
  printed by a script it runs: it reads the whole handoff anyway.
- Naming subsections in the steps without listing them: the session would have to notice their
  length, and 9 of the 14 updates checked for 0114 left items that were too long.
- Listing long subsections that already have a file: they're long mostly from the rules 0091 keeps
  in the handoff, so every audit would list them again.

**Look again if:** people type the same options on most audits, Codex runs second agents in the
background, new models or prices change which model and effort suit an audit, an audit's session
ends with questions neither answered nor saved, or audits miss items that clearly belong together.
