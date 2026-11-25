# 0039: What the knowledge base takes

**Built:** yes.

**Decision:** a fact belongs in the knowledge base when it helps any project that uses the same
language, platform, program, extension, library, or service, whoever makes it, the person's own
projects included, and it names no tenant, personal path, or other private detail. Judge the fact,
not the project where it came up. What only helps work on one project's own code (its internals, its
tests, why it was built that way) goes where that project's AGENTS.md says research goes. When a
finding is a normal docs item for a project whose docs the person can change, their own or one they
contribute to, the candidate asks whether it goes in those docs instead. A minor note that would
clutter the docs goes in the knowledge base without asking. A fact already in the knowledge base,
in the always-on rules every session loads, or in the knowledge skill or a skill made to work
with it isn't offered again. One that's only in another skill, or in one project's own
instructions, can be, once that session has checked it, and the knowledge base never links into
a skill (the developer, changed on 2026-11-24).

**Why:** the old general test ("still true in a brand-new project, and names none of your
functions, files, or tenants") shut out a person's own module even when other projects use it,
and read as if a fact that came up in one project belonged to that project, though facts about
someone else's SDK were already in the knowledge base. Ownership alone doesn't decide where a
fact goes: a person's repos can be shared, and they can be an author on someone else's. A
project's docs are the better home for what its users need, since they change with the code and
reach every user, but minor notes there confuse readers. A skill other than the knowledge skill
may not be installed in a later session, or may be removed, and a project's instructions load
only in that project, so a fact kept only there is missing wherever the knowledge base would have
had it; and a link from a note into such a skill breaks when the skill goes. The knowledge base
and other skills stay apart unless a skill is made to work with it (the developer, 2026-11-24).

**Options set aside:** always the project's docs (minor notes clutter them); always the
knowledge base (a fact that belongs in the docs never reaches the project's other users, and the
copy goes stale when the project changes); the old test (a person's shared modules stay out);
leaving out any fact already in a skill, as the knowledge skill did until 2026-11-24 (the fact
goes missing with the skill); and a one-line pointer from a note to the skill that holds a fact
(it ties the knowledge base to a skill the end user may not have).

**Look again if:** facts about a person's own projects go stale in the knowledge base as those
projects change.
