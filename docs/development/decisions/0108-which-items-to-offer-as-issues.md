# 0108: Which items to offer as issues

**Built:** yes.

**Decision:** each PC picks the kinds of items the handoff skill offers to file as GitHub issues,
with the skill's preference `offerIssues`: none, which is the default, `all`, or any of `bug`,
`security`, and `feature` ([0109: Preferences with options](0109-preferences-with-options.md)). Its
earlier forms were `includeSecurityBugsInIssueOffers`, which covered only security bugs, and
`omitFromIssueOffers`, which listed the kinds to leave out. Decided by the developer on 2026-12-22,
and changed on 2026-12-27 (no line on how to stop the offers,
[0117](0117-settings-for-what-skills-do-unasked.md)) and 2026-12-29 (the kinds to offer, not the
kinds to leave out, and none by default).

- `security` is every security bug, wherever it is. `bug` is every other item from the handoff's
  Bugs, and `feature` every other item from To do, so improvements such as tests and docs too. An
  item that only may be a security bug goes by its section
  ([0044: Security bugs in issue offers](0044-security-bugs-in-issue-offers.md)). `all` is every
  kind, those added later included.
- It covers only what an update or an audit suggests. `/handoff issue` lists every kind, whatever
  is picked, each security bug with its warning, and `/handoff issue <item>` files any item named.
  A reminder that's due for a kind that isn't picked stays as it is.
- The skill's steps say what each value means once, in the steps file's tests for what qualifies.
  `SKILL.md`, which every handoff command reads, only points there.
- The dev-home-toolkit update that adds a kind has to tell end users. Someone who picked kinds of
  their own doesn't get the new one, someone on `all` does, and the notice of changed defaults
  covers neither, since the default stays none.

**Why:**

- None is the default (the developer): whether someone wants an issue depends on them and on the
  project, and `/handoff issue` lists the same items whenever it's asked for. On one PC, none of 20
  offers in 198 updates led to an issue (its session logs, 2026-12-29). All 20 were in private
  projects, so that shows nothing about public ones.
- Kinds matter apart from each other. Of the 14 issues the developer had opened in their own repos,
  12 were enhancements and 2 bugs, while an update offers a bug first
  ([0043: Issue candidates](0043-issue-candidates.md)). GitHub advises people who find a security
  bug not to disclose it publicly before a fix is out (its page on coordinated disclosure, read
  2026-12-29), so someone may want every kind but that one.
- The handoff's own sections tell a bug from a feature, so sorting an item takes no judgment, and
  only a security bug needs any, as before.
- Picking what to offer reads the way it works: `all` offers everything, and none offers nothing.
  With the kinds to leave out, none meant every offer and `all` meant no offers, and the developer
  found the label hard to read.
- `all` stays true when a kind is added, where a list of every kind wouldn't. Stripe's webhooks have
  a similar choice: a list of events, or `*` for all but those that have to be picked by name (its
  API specification, read 2026-12-29).
- `/handoff issue` is asked for, unlike an offer, and with no kind picked it would have nothing to
  list. Showing a security bug there makes nothing public.

**Costs:**

- Someone who'd want the offers has to find the setting: in setup's list of what has no answer yet,
  in its menu, or in the docs.
- Someone with a list of their own, such as every kind but security bugs, isn't offered a kind added
  later until they pick it.

**Options set aside:**

- The kinds to leave out, as until 2026-12-29: someone who left out one kind is still offered a kind
  added later, but the answers read backwards, and someone who left out all but one is offered the
  new kind too.
- `all` as the default: everyone gets the offers, in every project, until they find the setting.
- `all` as the default, with offers only where an issue would reach someone, such as in a public
  repo: each update would have to ask GitHub about the repo, and whether someone wants an issue
  there still depends on them.
- The three kinds with no `all`: someone who picks all three isn't offered a kind added later.
- One of a few ready-made mixes, such as every item, every item but security bugs, or none: it's the
  simplest to answer, and "every item but security bugs" stays true when a kind is added. But a mix
  that isn't listed can't be picked, each new kind doubles how many mixes there are to list, and
  moving to a list of kinds later would mean converting every saved answer.
- A yes-or-no preference for every offer, beside the one for security bugs: one could say yes while
  doing nothing, and neither could say "features only".
- One yes-or-no preference for every offer, and none for security bugs: anyone who wants offers but
  not those would turn each down.
- Removing the offers, and keeping `/handoff issue`: only one person's use shows they aren't taken.
- Mentioning an item without asking about it: it's still a suggestion.
- A kind of its own for improvements, such as tests and docs: two of the five to-dos offered fit
  "feature" and "improvement" equally well.
- `/handoff issue` listing only the kinds picked, and saying so, as it did for security bugs.

**Look again if:** people want offers in some projects and not in others, a kind is added that the
handoff's sections don't tell apart, or people only ever pick everything or nothing.
