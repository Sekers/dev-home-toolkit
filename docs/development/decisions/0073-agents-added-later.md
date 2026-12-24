# 0073: Agents added later

**Built:** yes, except: the page of the developer's steps, and a function that derives an agent's
pre-approvals. No agent has been added yet; the tests add a made-up one.

**Decision:** dev-home-toolkit will support more agents later, such as Gemini CLI, and each works
the way Claude Code and Codex do. Design for them now, whether or not one is scheduled, so adding
one doesn't mean reworking what's built. Decided by the developer on 2026-10-18, and changed on
2026-12-03.

- Setup asks before setting up its folders, and saves the answers per PC.
- Skills are linked into the folders it reads skills from.
- Its rules go into one file setup writes in its own folder, joined from the end user's rules in
  dev-home
  ([0064: Each agent's rules file](0064-each-agents-rules-file.md)).
- It gets a `rules/<agent>/` folder in dev-home, named as in `supportedOn` and following the naming
  rule in [0072: Fields in skill and rule files](0072-fields-in-skill-and-rule-files.md).
- A no for one of its folders removes what setup owns there.
- Everything not limited to an agent reaches it once the end user says yes: rules in
  `_all-agents/`, and skills with no `agent` entry, built-in ones included.
- An agent that can't take part of this, such as one whose global rules aren't kept in a file, is
  supported for what it can take, and the docs say what's missing.
- A page in `docs/development/` lists the developer's steps:
  - check every built-in skill and rule in the new agent, and give an `agent` limit to any that
    won't work there
  - add its entry to the table of agents and its module in `internal/shared/agents/`
    ([0100: Kind first](0100-kind-first.md)), with a function that derives its pre-approvals
    from the skills' `allowed-tools`, as Codex's are
    ([0094: Pre-approved commands](0094-pre-approved-commands.md))
  - update AGENTS.md's list of supported agents,
    [0014: Supported versions of Claude Code and Codex](0014-supported-versions-of-claude-code-and-codex.md),
    the docs, and the tests

**Why:** every agent works the same way, so end users learn it once, and adding one is mostly
following steps. Since setup asks before setting up a new agent's folders, nothing reaches it
without the end user's yes. A design that leaves added agents out has to be reworked when one
comes, which costs more than designing for them from the start.

**Options set aside:** designing each agent's setup when it's added: each would fit its agent
exactly, but agents would end up working differently, and every addition would need its own round
of decisions.

**Look again if:** an agent is added whose way of loading skills or rules fits none of this.
