# 0108: What issue offers leave out

**Built:** yes.

**Decision:** each PC can leave kinds of items out of the handoff skill's GitHub issue offers, or
stop the offers altogether, with the skill's preference `omitFromIssueOffers`: any of `bug`,
`security`, `feature`, and `all`, and none unless set
([0109: Preferences with options](0109-preferences-with-options.md)). It takes the place of
`includeSecurityBugsInIssueOffers`, which covered only security bugs. Decided by the developer on
2026-12-22.

- `bug` leaves out every item from the handoff's Bugs, security bugs included, and `feature` every
  item from To do. `security` leaves out security bugs, wherever they are, but not an item that
  only may be one ([0044: Security bugs in issue offers](0044-security-bugs-in-issue-offers.md)).
  `all` leaves out everything, kinds added later included.
- It covers only what an update or an audit suggests. `/handoff issue` lists every kind, whatever
  is left out, each security bug with its warning, and `/handoff issue <item>` files any item named.
  A reminder that's due for a kind left out stays as it is.
- Each offer says how to stop it, just before its question: "You can stop issue offers for bugs, or
  altogether, with /dev-home configure (the "Leave out of GitHub issue offers" setting)." It says
  "security bugs", or "features and other to-dos", where that fits.
- The skill's steps say what each value means once, in the steps file's tests for what qualifies.
  `SKILL.md`, which every handoff command reads, only points there.

**Why:**

- Offers get turned down as a whole, not only for security bugs: on one PC, 18 offers in two months
  led to no issue.
- Kinds matter apart from each other. Of the 14 issues the developer had opened in their own repos,
  12 were enhancements and 2 bugs, while an update offers a bug first
  ([0043: Issue candidates](0043-issue-candidates.md)).
- The handoff's own sections tell a bug from a feature, so sorting an item takes no judgment, and
  only a security bug needs any, as before.
- Leaving kinds out, rather than naming the kinds to offer, means a kind added later is still
  offered to someone who left out only one, where with a list of kinds to offer they'd miss it
  without knowing.
- `/handoff issue` is asked for, unlike an offer, and with `all` it would have nothing to list.
  Showing a security bug there makes nothing public.
- The line beside each offer is how end users who never run setup by hand learn of the setting. It
  says what they can do, then the command, since `/dev-home configure` takes a change in plain
  words, and it never says "offers like this", since it comes before the offer. It isn't a question,
  so the message has one.

**Options set aside:**

- A yes-or-no preference for every offer, beside the one for security bugs: one could say yes while
  doing nothing, and neither could say "features only".
- One of three choices, every item, every item but security bugs, or none: covering every mix takes
  six, and each new kind doubles that.
- One yes-or-no preference for every offer, and none for security bugs: anyone who wants offers but
  not those would turn each down.
- Removing the offers, and keeping `/handoff issue`: only one person's use shows they aren't taken.
- Mentioning an item without asking about it: it's still a suggestion.
- A kind of its own for improvements, such as tests and docs: two of the five to-dos offered fit
  "feature" and "improvement" equally well.
- `/handoff issue` leaving out the same kinds, and saying so, as it did for security bugs.
- `leaveOutOfIssueOffers`, which matches the label but runs "out of" together, and
  `excludeFromIssueOffers`: npm's `omit` is the same kind of setting, a list of types to leave out.
- A line naming the value to pick, such as `the kind "bug"`: the reader has to learn a value and a
  setting before reaching the command.

**Look again if:** people want offers in some projects and not in others, or a kind is added that
the handoff's sections don't tell apart.
