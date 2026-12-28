# 0114: Whose idea an item is

**Built:** yes.

**Decision:** what goes into a handoff's To do and Bugs is the end user's to decide, and each item
says who it's from.

- **Added without asking:** only what the end user asked for or decided, work left over from
  something they approved (checks of how agents behave included), and defects the agent confirmed.
  The agent has to be able to point to the end user's words, the approved work, or what shows the
  defect.
- **An agent's own ideas** are shown, not added. They end the last message of an update or audit,
  after any questions, as a lettered list of at most five, each worded as it would be saved. "add
  B" saves one with no second question, and so does "add it" when there's only one, which has no
  letter. They aren't questions: nothing waits for an answer, and silence is a no.
- **Who it's from** ends the item's first sentence: `(the user)`, `(agent, agreed)` for an idea
  the end user picked or kept, or `(agent)`. No date: git has it.
- **How the end user likes to work** stays out of handoffs. It belongs in their own rules.
- **The save enforces it.** When `sync.py` commits a handoff for the handoff skill, it compares
  the file with the last commit, and commits nothing while this change has added an item to To do
  or Bugs that doesn't say who it's from, or pushed an item past 100 words. Its `FIX` lines say
  what to change. It never objects to what was there before, which is the audit's work
  ([0042](0042-handoff-audit.md)), nor to a file the end user edited by hand.

Decided by the developer on 2026-12-24, and changed on 2026-12-26 (letters, and one idea alone).

**Why:**

- Nothing asked before adding a to-do: typing `/handoff update` approved whatever the agent added,
  and the steps had it list everything the session "learned" and say where each went. An end user
  found their own working preferences saved as project to-dos, and couldn't tell which items they
  had asked for.
- Nothing recorded it. In 27 handoffs in one dev-home on 2026-12-24, 51 of 404 to-dos named the end
  user. Git shows when an item was first saved, not who thought of it, and old sessions are deleted.
- Shown rather than dropped, because agents' ideas are often useful: by a rough sorting of to-dos
  traced to their sessions, 10 of 25 that came from agents were later dealt with, against 18 of 43
  that came from the end user.
- Shown last, because the middle of a report gets missed: the end user missed a line there that
  said a new session was safe. They left right after only 10 of 144 updates and audits, so a list
  at the end gets seen.
- Lettered, because a number can be a count: with numbers, an end user answered a list of two with
  "Add 2" and meant both, and had to stop the agent. Two things likely led to it: the line gave "add
  2" as its example, and nothing is asked, so there's no "yes" that means all of them. A list of one
  has its own words, since 2 of 10 lists in one PC's logs had one idea.
- Only this list is lettered. An audit's cleanup questions ([0042](0042-handoff-audit.md)) and the
  plan for leftover files ([0115](0115-leftover-files.md)) number their items, because each ends
  with a question whose "yes" means all of them, and neither gives an example. In the same logs, of
  23 short replies that picked by number, only "Add 2" meant a count, and no reply to those two
  lists was misread. The two kinds of label also keep an idea apart from a cleanup item in one
  audit, as in "add B" and "keep 3". They ask little of people: about 20 replies in those logs
  picked by letter just as easily.
- Checked at the save, because agents do what's a command and skip what they have to notice. In 14
  updates from 2026-12-20 on, all 14 read the steps file and ran both checks, while 9 left items
  that were too long. A check before the edits can't see what the update itself adds. The save
  already refuses the knowledge index in the same way
  ([0056](0056-checking-the-knowledge-index.md)).
- Only those two checks: replayed over 626 saves since 2026-11-07, 115 added an item that didn't
  say who it was from, and 71 pushed one past 100 words. None added a link to a missing file or
  dropped a section, so neither is checked.

**Tests:** on 2026-12-24, one fresh agent on Opus 5.6 ran a real update in a made-up project, with
the real save check. It kept out its own three ideas and a preference the end user had stated,
marked every new item, listed the ideas last, and saved them on "add all". Stopped by the check,
with the limit lowered to force it, it fixed the item and saved on the second try. On 2026-12-26,
after the change to letters, two runs of one message each, on Opus 5.6 with no tools, ended an
update as it says: one lettered its three ideas, and one gave its only idea with no letter. In a
third, answered "add 2" on a lettered list of two, the agent took the second, and said how to add
the first. In Codex, three runs of one message each did as it says on 2026-12-28, with
0.180.0-alpha.5.1 through `codex exec`: one lettered its three ideas, one gave its only idea with
no letter, and one saved the idea picked by "add B" with no second question.

**Costs:** about 20 ms for each save of the largest handoff, on a fast PC, and a call or two when
a save is refused. An idea the end user doesn't pick is gone, though a later session can have it
again. An agent can still call its own idea the end user's, but only in writing, where they can
see it.

**Options set aside:**

- Adding agents' ideas marked as theirs: they still go in without the end user's say.
- Asking about them as a question in every update: one more answer to give each time, when the
  list is seen anyway.
- Numbers, with the agent asking when a reply could be a count: nearly every "add 2" would bring a
  second question.
- Numbers in every list, with no example in the line: "add 2" could still be a count where nothing
  is asked, and "2" could be an idea or a cleanup item in the same audit.
- Letters in every list: "C" could be either in the same audit, and the numbered lists have worked.
- A section or file for suggestions, as Linear's Triage inbox works: a second list to go through,
  which every session or update would also read.
- Listing problems before the edits, from `issue_status.py`: it misses what the update adds.
- A second agent checking every update: minutes and cost each time, as 0042 says.

**Look again if:** the end user often wants an idea they didn't pick, people keep answering with
numbers, someone mixes up an audit's two kinds of list or a reply to a numbered one is misread, or
saves are refused often even once agents know the rule.
