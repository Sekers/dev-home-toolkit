# 0096: What a handoff keeps

**Built:** yes.

**Decision:** a handoff keeps only what a later session needs: a fact stays while a session would
act differently without it, to do or avoid something, check something, or know where to look
(rule 2 of the handoff skill). Records fail that test though they stay true: what a session did, a
result a newer one replaced, what was true before a change, and when an item was found, raised, or
decided. A record stays only when it's also where a backup or an earlier copy is outside git, when
it isn't among the leftover files, which have a list of their own
([0115](0115-leftover-files.md)), a value a session will use again, something still there that needs doing, or a date a session acts
on. A rule or trap is written as what to do, not how it was found. Rule 2 leaves alone Next up,
the State line's date and commit, each kind's latest result in Check results
([0090](0090-what-the-state-line-holds.md)), what's done in Work in progress, in a few words, and
decision drafts ([0092](0092-decision-drafts.md)).

Who removes records, and when:

- **An update** keeps to rule 2 in what it writes, in each item its session's work changed, with
  its further file, and in the whole of each environment's subsection and file it changes. It
  leaves other items' records for an audit. Where an item mixes a record with something needed,
  it removes only the record, and a record that shows something still true becomes that fact. It
  removes nothing it's unsure of, and nothing from an item's opening words or text the end user
  approved word for word, and keeps a finding or a decision's reasons until they move into the
  project. After committing, it lists what it removed, one line per file or section. Next up has
  rules of its own ([0093](0093-keeping-next-up-current.md)).
- **An audit's second agent** lists the records in every item and further file, and the session
  removes them ([0042](0042-handoff-audit.md)). Nothing prompts an audit: the end user runs one
  when they choose.

A decision not to build something isn't a To do item. Its reasons wait in Private notes until the
end user says yes to moving them into the project's decision records, offered where its AGENTS.md
says decisions go, and stay there otherwise. A trigger to watch for it is a To do item,
`When <trigger>, decide again whether <what>`, saying where the reasons are, and never an issue
candidate.

Beyond rule 2, the paragraph that ends "Sections" in the handoff skill keeps out a project's
decisions and research, which go where its AGENTS.md says ([0092](0092-decision-drafts.md)), and
text drafted for the end user's review that they haven't seen: its item keeps what the draft would
change and what drafting found, and a later session drafts again against the files as they are
then. The end user's own words, wording they approved, a draft they've seen but not answered, and
anything they ask to keep stay word for word, except in Next up. An update carries none of that
text in from a session's scratchpad ([0041](0041-what-a-handoff-update-reviews.md)), and an audit's
second agent lists it.

Decided by the developer on 2026-12-05, changed on 2026-12-15 (drafts not seen), 2026-12-24 (Next
up), and 2026-12-25 (leftover files).

**Why:**

- Handoffs grew with records of finished work and earlier checks: in one dev-home on 2026-12-05,
  188,795 words in 25 handoffs, 77% of them in the five largest. An update kept "what's still
  true word for word", a record stays true for good, and only work items ever finished. Behind
  the five causes found, each earlier rule was written to stop information being lost, and none
  weighed what keeping it costs ([research](../research/handoff-growth.md)).
- Updates keep current what they touch, and an audit sweeps the rest: the two layers of keeping
  an agent's notes current, as Anthropic's memory tool asks of the agent that writes memory, with
  a periodic pass that prunes what's gone stale.
- In tests on excerpts of the two handoffs with the longest State lines and environment files
  ([tests](../research/handoff-keeping-tests.md)), no update wrote a record against the rule, and
  `HANDOFF.md` came out about the same size whether updates swept only what they touched or every
  item (966 and 950 words, 680 and 681). Sweeping every item would re-judge each old item on every
  update, each time a chance of removing a needed fact, for almost no saving in the file every
  command reads.
- The whole environment file an update changes is swept, not only the fact it changed:
  environment files are where records built up (30,529 words, 20,636 of them in two files), and
  a session working in that environment reads its file. In the tests, the sweep cut 22% and 28%
  of the two files and kept every fact that had to stay.
- An audit removes with two judges, its second agent finding and the session checking each
  finding. In the tests, the sweep flagged none of the facts that had to stay.
- Nothing prompts an audit: the files sessions use get cleaned as they're used, and what's left
  costs tokens only when read. A size reminder can't tell a tidy large handoff from a cluttered
  one, since under these rules `HANDOFF.md` grows mostly from real items, and a rolling sweep in
  updates would re-judge unused files on every update.
- The safeguards each answer a way the tests or the cold reads found to drop a needed fact: a
  record mixed with a fact still needed, a record that shows something still true, the opening
  words other items refer to, and the end user's own words.
- A decision not to build had no section, so it stayed in To do as if it were work, and the
  need test would keep it there, since it stops a later session deciding again.
- Drafts the end user hadn't seen waited for weeks and went stale: on 2026-12-15, seven files in
  one handoff held 4,849 words of them, most from 2026-10-23, and one patch no longer applied to
  the files it changed. They came in through an update's step that carries what a session's
  scratchpad holds into the handoff, which named no drafts.

**Costs:** with the changes to [0041](0041-what-a-handoff-update-reviews.md),
[0042](0042-handoff-audit.md), [0045](0045-closed-issues.md), and
[0090](0090-what-the-state-line-holds.md) made with it, 1,028 more words in the handoff skill's
`SKILL.md`, read on every handoff command. Records in items no session changes stay until an
audit. A session that picks up an item whose draft wasn't kept writes it again.

**Options set aside:**

- Sweeping every item of `HANDOFF.md` on every update: about the same size in the tests, more
  tokens per update, and each old item judged again every time.
- Sweeping only in audits, with updates unchanged: updates go on writing records, and audits run
  only when asked.
- Updates cleaning only the facts they change, with whole environment files left to audits: the
  files sessions read most keep their records.
- A history file beside the handoff: it repeats git history and grows without end.
- A size limit for each section or result: agents cut to fit a number, and
  [0091](0091-further-files.md)'s tests showed a word cap squeezing out rules that had to stay.
- A script that flags dates and "since `<commit>`" clauses: it can't tell a needed date from a
  record.
- A size reminder, or a sweep of one further file on each update, to stand in for audits: see
  above.
- A section of its own for decisions not to build: it would repeat the project's records. Keeping
  them in To do marked "Not now": decisions mixed with work.
- Keeping drafts the end user hasn't seen: they go stale, and every audit reads them.
- Asking about each such draft at the end of every update: more questions, one at a time, when
  the end user may be done for the day.
- Keeping them in the project, uncommitted or on a branch: uncommitted, a draft stays on one PC,
  and committing it asks the end user to approve text they haven't read.

**Look again if:** handoffs grow again between audits, a removal loses a fact a later session
needed, or sessions read cluttered files they don't change.
