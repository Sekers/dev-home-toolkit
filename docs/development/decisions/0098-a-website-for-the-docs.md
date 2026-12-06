# 0098: A website for the docs

**Built:** nothing to build.

**Decision:** `docs/` isn't published as a website for now, and not at 1.0.0 either. It waits
until dev-home-toolkit has found its footing and a site of its own seems worth it, or until
making its pages on GitHub nicer turns out to be enough. Meanwhile `docs/` stays ready to
publish, as [Writing the docs](../writing-docs.md) says. Decided by the developer, and its timing
on 2026-12-05.

**Why:** a site earns its cost only once the project has found its footing, and making its pages
on GitHub nicer may serve its readers as well.

**Costs of a site,** for when it's decided again:

- A `docs/index.md` home page, and the parts of the README that a site would need moved into
  `docs/guide/`: setup, a typical day, troubleshooting, and "Your own rules and skills", since
  the root README isn't part of a site.
- Links from a docs page to files outside `docs/` break on a site. Each skill page links to its
  `SKILL.md`, which would become a full GitHub address, the developer's leaning.
- AGENTS.md's privacy rule allows the repo's address only in the README's clone command, so it
  would need widening first.

**Look again if:** dev-home-toolkit has found its footing, and a site of its own, or nicer pages
on GitHub, would serve its readers better. The routes then: GitHub Pages building from `docs/` on
`main` with Jekyll, which needs nothing installed, or a generator such as MkDocs or DocFX run by
a GitHub Actions workflow.
