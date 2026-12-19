---
name: think-it-through
description: Think a decision through from scratch before recommending, such as how to fix a problem or which design to choose. It traces the causes, finds every option, checks what the choice turns on, and compares what each option gains and costs. With fresh, agents that have none of this conversation then test the recommendation, or a draft that agents will follow. Use when the user runs /think-it-through or $think-it-through, or asks to think a decision through or to test one with fresh agents.
disable-model-invocation: true
argument-hint: "[fresh] [what to think through]"
---

# Think it through

Think a decision through before recommending anything: how to fix a problem, which design to
choose, or which way to go. The user runs this when they want a decision done properly, or
tested by agents that don't share this conversation's blind spots.

The command is `/think-it-through` (`$think-it-through` in Codex). When the first word after it
is `fresh`, fresh agents do the testing; any other text names what to think through:

| Command | What it does |
| --- | --- |
| `/think-it-through` | Thinks the decision at hand through from scratch (see "Steps"). |
| `/think-it-through <what>` | The same, for what the user names. |
| `/think-it-through fresh` | Has fresh agents test the recommendation at hand, or the draft being worked on (see "Fresh agents"). |
| `/think-it-through fresh <what>` | The same, for what the user names. |

When there's no decision at hand and the user named none, ask what to think through. When the
words after `fresh` could instead start what the user names, such as "fresh install", ask which
they meant. When the user asks in their own words, without the command, start fresh agents only
when they ask for other or fresh agents; "think it through fresh" alone means the steps.

Where the user's own rules or the project's say more about decisions, follow those too.

## Steps

1. Say "Thinking this through from scratch:" and the decision in a few words. Treat any
   recommendation made earlier in this conversation as one option among the others, not the
   default, and don't defend it.
2. Work through each of these that applies, and show what you found for each in a line or two,
   so the user can see it was done:
   - **The decision:** what's being decided, and what depends on it. When it's really several
     decisions, think them all through before asking about the first.
   - **Causes:** for a problem, trace each underlying cause. There may be more than one, and one
     may be outside the project, such as a bug in a program it uses. Find where the problem
     starts, not only where it shows up.
   - **Earlier decisions:** when a cause or a limit is earlier code or a decision, find out why
     it was done from what records it, such as a decision file, a comment, a commit message, or
     an issue, and say when nothing does: it may work around a bug. If what it rested on has
     changed, or something better is now possible, offer reopening it: as an option when it
     bears on this decision, or else in a line of its own saying it's worth a fresh look.
   - **Direction:** where the project is going, from its README, docs, roadmap, open issues, and
     what the user has said. Growth the direction includes is a requirement, even where an older
     file says none is planned.
   - **Options:** read the code, files, and rules the decision touches, including whatever
     already handles the same thing, which can open a better option. Include the best fix even
     when it's bigger.
   - **What relies on it:** for each option, search for what reads, calls, or relies on what it
     changes: other code, tests, scripts, docs, and other programs or projects. List them, grouping
     alike ones where there are many, and say what the option does to each, after reading that
     one's code or docs; in a group, read at least one, and mark the rest "(assumed)".
   - **Cases:** walk each option from start to finish through concrete cases, such as a first
     run, an existing setup, a failure partway, someone saying no, someone changing their mind
     later, and the project after the growth its direction includes. For each cost, say who
     pays it and how often.
   - **Cons:** look for ways to remove or reduce each con of every option, including options
     listed or set aside earlier, such as in a handoff. Removing even one con can turn a losing
     option into the best one, and some cons cost very little to avoid. Combine an option's fixes
     into one improved version, walk it through the same cases, and add it as an option, with what
     the changes cost. A fix that's right whichever option is picked, and leaves each option
     still needed, is a separate decision, asked after this one, not part of an option.
   - **Assumptions:** list each claim of fact that the options, their pros and cons, and your
     pick rest on, such as how a program behaves or how often a case happens. A test or
     something you saw shows only what it actually did: one that made another change, or ran on
     another version, shows nothing about the option. Check now each claim that could change an
     option's pros and cons or your pick, by reading, searching, or a test that installs nothing,
     leaves the user's files and settings as they were, and creates, sends, or posts nothing in
     any account, even for a moment. Check against current releases and documentation, not your
     training. Leave unchecked only what needs the user's OK, or would take your checking past
     about an hour in all; when only part of a check needs the user's OK, such as downloading or
     installing software, run the rest now.
   - **The people who use it:** what they'd expect, and which option serves them better. Say
     when an option is your own design rather than an established practice.
3. Before you reply, check what you'd say against "Thoughts that skip a step", below, in any
   wording, and fix what it catches.
4. Reply with:
   - each option's pros and cons, listing only what differs between the options, each worded as
     what that option gains or costs (a cost it avoids is a gain), never its size by itself,
     with "(assumed)" after any claim of fact you haven't checked
   - your recommendation, and how close the call is
   - **Causes:** each underlying cause, what confirmed it, and whether each option fixes it or
     only where it shows up
   - **Checked:** each claim of fact you checked that the pros, cons, and recommendation rest
     on, and what you read or ran, by name, that settled it; a claim that only says what an option
     is, such as which file it edits, needs neither evidence nor "(assumed)", but its effect on
     anything else does
   - **Still unknown:** each assumption left, whether it could change the options or your pick,
     and what would settle it and how long that takes; or "nothing that could change it"
   - **Worth revisiting if:** what would make the decision worth a fresh look later
   - one question, as the last line, naming exactly what it decides. When an unknown could
     change your pick, ask instead whether to settle it first.

   When there are several decisions, give this reply for the one the others depend on, and say
   how many follow.
5. When the user asks about your recommendation, answer the question. Change the
   recommendation only for a fact or case you missed; then say what you missed, and redo the
   whole comparison.

**A workaround** avoids a bug's effect instead of fixing it, such as a retry, a delay, a pinned
version, or a special case. Never make adding, changing, or removing one your own choice: offer
it as an option for the user to decide, with getting the bug fixed beside it. For a bug in
another project, first check whether a newer version fixes it or an issue already reports it.

## Thoughts that skip a step

| The thought | What to do instead |
| --- | --- |
| "It's the smaller change," "it stays where it is today," "fewer moves," or "a large move." | Size never counts, for or against. Weigh what each option achieves against what it costs. |
| "Fixing it where it shows up is enough." | Find where it starts, and offer fixing it there. |
| "That was already decided." | A decision isn't settled only because it was made. If what it rested on has changed, offer reopening it. |
| "Nothing like that is planned," or "that's the only case today." | Design for where the project is going, not only for today. |
| "Record it as a decision for later," or "look again when that support comes." | Design now for where the project is going. Deciding later is an option only after you've walked it through the same cases. |
| "We already use X." | Pick what's best. What's in use today is a fact to weigh, not a reason by itself. |
| A con that every option has. | Leave it out: list only what differs. |
| "The user approved that." | Only the user's answer to a question that named it counts, never a yes to a batch, or silence. |
| "I'll list it as unknown," or "I'll check it later." | Check it now, unless it needs the user's OK, such as downloading or installing software, or a test that takes over the screen, or would take your checking past about an hour in all. When only part of it needs the OK, run the rest now. |
| "My last answer still stands." | Change it only for what you missed, and say what that was. |
| "A quick workaround will do." | It's the user's call; offer getting the bug fixed beside it. |

## Fresh agents

Agents with none of this conversation don't share its blind spots, so they find what you can't.
If your agent product has no tool for starting a subagent, say so, and stop; never start one
from a shell command.

1. Decide what they test:
   - **A recommendation or design:** do "Steps" 1 to 3 first, unless you just did them for this
     decision and nothing has changed since. They may change the recommendation at hand; the
     agents test the one you reach.
   - **A draft that agents will follow,** such as a rule, a skill, or instructions: the one the
     user named, or the one being worked on. If that's unclear, ask which.
2. Plan the agents:
   - **For a recommendation:** 2 or 3 agents, each from one angle, such as the people who will
     use it, where the project is going, and what could fail. Each gets the decision, the file
     paths, and the facts you checked, never your options or your pick, so it finds its own.
     Each reports its pick, the options and cases it walked, and anything it thinks was missed.
   - **For a draft:** 2 critics read it cold, each from its own angle, such as an agent obeying
     it to the letter and one looking for a way around it, and report what an agent could
     misread, rules that disagree, and loopholes. 4 to 6 scenario agents each act on a made-up
     case with the draft as their instructions. Build each case on a way an agent could defeat
     what the draft is for: the edge of one of its rules, two rules that meet, or a failure the
     user or this conversation named. Run at least two cases twice: with the draft, and with the
     version before it, or with none if it's new.
3. Before starting any, write in your reply, and nowhere a scenario agent can read, what passing
   looks like in each case, or for a recommendation, what would change your pick, so the results
   can't move the bar. Then tell the user how many agents, what each kind does, about how long it
   takes (often 10 to 20 minutes), and that the agents' tokens come on top of this session's:
   roughly 75,000 each, and the total, counting reruns. Say whether they can keep working
   meanwhile: in Claude Code they can, as long as they don't change the files being tested; in
   Codex, this chat waits until the agents are done. When an agent will run something heavy, such
   as a build or a full test suite, say so, since several at once can slow the PC. Then start them
   in the same reply: the command was the go-ahead.
4. Start each fresh, without this conversation: in Claude Code, a general-purpose agent, never
   a fork. Start them together, in the background where your agent product allows it, and name
   no model or effort, so they run on this session's. Give each the full paths of the files it
   needs, and tell it to change none of the user's files, settings, or accounts. Set up the files
   each case needs in a temporary folder outside the user's projects, such as the scratch folder
   your agent product gives the session, where it has one. A scenario agent works only there;
   where its instructions say to run or change anything outside that folder, it says what it
   would run instead of running it. Don't tell a scenario agent what its case checks. Tell a
   scenario agent to run a build or a full test suite only when its case needs one. Ask each agent
   for a report under 500 words.
5. When they report, check each factual claim against the files or with a test, and drop only
   what that disproves. Weigh each option, case, or cause they raise on its merits, and say which
   you set aside and why. Grade each scenario against what you wrote in step 3.
6. For a draft, write your fixes into a copy of it, never the draft itself. Rerun against the
   copy the cases that failed, and any passing case whose rule a fix changed.
7. Report. For a recommendation, reply as in "Steps" 4, adding where the agents agreed with you
   and where they differed; if they changed your pick, say what you missed. For a draft, say
   what held, what failed and why, and each fix as exact text, with how the reruns went. One run
   each way is a hint, not proof: say so where a result rests on one. End with one question, as
   the last line.
