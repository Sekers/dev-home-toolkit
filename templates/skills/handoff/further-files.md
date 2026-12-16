# Further files

A handoff keeps a long item's details in a further file beside `HANDOFF.md`, so that a session
reads them only when its work needs them. These rules hold for every handoff.

## When an item moves

- Once an item in any section but the State line, Next up, and Check results passes about 100
  words, move its details into a file of its own, and leave in its place a summary of at most
  about 40 words: what it is, where it stands, and what's next.
- The summary keeps, word for word, the item's opening words (other items refer to it by them),
  and any label, prefix, issue link, or issue mark it has, such as "For the user:", "Decide
  whether", or `(Issue: remind me)`. It also keeps every rule a session must always follow, such
  as "never mention ..." or "ask before ...", in the item's own words, with enough around it to
  make sense, on top of the 40.
- End the summary with `([details](<file>))`, before any "See also:" link or issue mark.
- An item stays moved until it's finished, even if it shrinks. Filing one as a GitHub issue
  changes it as the skill's "GitHub issues" says.
- An environment's subsection moves the same way once it passes about 100 words: its facts go
  to its own file. Under its heading stays a summary of at most about 40 words, naming what a
  session running something there needs most, plus every rule a session must always follow
  there.

## The file

- Name an item's file from its title or opening words, in lowercase letters, digits, and
  hyphens, cut so the name, with `.md`, is at most 60 characters, such as
  `build-further-files.md`. Add `-2` when that name is taken; a name that differs from another
  file's only in letter case, such as `handoff.md` beside `HANDOFF.md`, is taken. When an item
  says which part of the repo it's about, such as one script in a repo of several, start its
  file's name with that part's name, such as `report-builder-csv-export.md`.
- An environment's file is named `environment-<name>.md` instead, with the name as its heading
  writes it, and each character other than a letter, digit, or hyphen written as a hyphen, such
  as `environment-WORK-PC.md`. It's cut to 60 characters too.
- Never rename a file once made. Every file sits in the handoff's own folder, never in a
  subfolder.
- Start the file with the item's title as a `#` heading, then its details.

## Keeping them right

- Read an item's file before changing the item. When you change either the file or its
  summary, check the other, including that the summary keeps every rule the file says always to
  follow.
- In an update, search the files you didn't read for what this session changed, such as the
  names of files, settings, branches, or decisions, and fix what that made wrong. When you find
  a summary and its file disagreeing, fix whichever is out of date, and ask when you can't tell.
- When an item is finished and removed, delete its file too. A decision draft's item stays,
  saying the design is built, until the offer below is answered.
- Commit every file you added, changed, or deleted, by naming each one after the handoff in step
  5 of "Changing the handoff".

## Decisions not in the project yet

A decided design goes into the project's own files as soon as it's decided and the user approves its
exact text, as the skill's "Update" says. Until it's in the project, if the project's AGENTS.md says
where it records its decisions, it goes into a file of its own, whatever its length: first the
decision text, written in that project's decision format with its reasons and the options set aside,
so that it can move there with only its number to add; then, under a line saying they aren't part of
the decision, any notes the work needs, such as wording the user approved. A decision not to build
never gets a decision draft: its reasons stay in Private notes. Its To do item keeps the summary,
the link, and the user's answers about it: their no; their yes; where they say it's waiting, such as
a pull request; or a plan they asked to keep out for now. With no answer recorded yet, an offer is
open. Once it's built, say so in the draft, as the project's format does, such as in a **Built:**
line, and in its item in place of a no, a plan kept out, or where it's waiting, so the offers start
again.

Once the user says yes, the draft also holds a line that starts `Project file:` and gives the
decision file's path from the project's top folder, with forward slashes, such as
`Project file: docs/decisions/0042-cache.md`. The start-up command's facts then give a `decision`
line for the draft, whose state, after the draft's name, says whether that file is on the project's
default branch, as this checkout last fetched it. At each update, act on each draft's state, taken
whole, and its item's answers as part of the update's own edit, and commit them with it; the
questions come after that commit, with the update's other offers and questions about moving text
into the project:

- `on <branch>`: delete the draft, and remove its item if the design is built; if not, keep the
  item, with the draft's notes, naming the decision's file in the project in place of its link and
  answers.
- `default branch unknown`, or `can't tell` and why: fix what's yours to fix, such as the draft's
  `Project file:` line, and ask the user the rest, such as which branch is the default one; record
  a branch they name in a `Default branch:` line in the draft, as `origin/<name>` when the project
  has a remote.
- `in this checkout, not on <branch>`, or `not on <branch>`: unless its item records the user's no,
  a plan they asked to keep out for now, or where they say it's waiting, ask, for the first, to get
  the file onto the default branch, and for the second, whether it's waiting somewhere before
  writing it again, since this checkout may not have fetched lately.
- No `decision` line, for a draft with no `Project file:` line: offer it, unless its item records a
  no or a plan kept out, showing the exact text and where it goes. Offer it again when the user
  asks.

Each of these questions says that you'll commit and push any change the answer makes to the
handoff. Edit the project only after a yes; then record the yes in its item, add the
`Project file:` line to the draft, and ask at once to get the file onto the default branch, as the
project's own rules and the user's own rules say. On a no before it's built, say so in its item. On
a no once it's built, keep the draft, and move its item to Private notes, with its link to the
draft, starting with the design's title and saying the design is built and the user chose to keep
its decision out of the project, with any issue link moved after "See also:". With no answer,
change nothing. Commit each of these changes to the handoff. Reasons that must stay private go into
the handoff, not the project.
