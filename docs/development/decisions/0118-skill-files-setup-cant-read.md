# 0118: Skill files setup can't read

**Built:** yes.

**Decision:** when setup can't read one file of dev-home-toolkit's skills or of the scripts they
share, it updates none of them. It reads every one of their files, and the generated copies there
now, before it changes any copy. When it can't read one, such as a file another program has locked:

- Every generated copy stays as setup last wrote it. So do Codex's command rules, which come from
  the skills, and any generated folder whose templates are gone, since the skills may still use it.
- Setup goes on with everything else, the end user's rules and the skills' links included, but
  links no skill that has no generated copy yet.
- A `PROBLEM` line names the file and says that setup tries again on its next run.

Decided by the developer on 2026-12-28.

**Why:**

- A skill can need the shared scripts of its own version: of the 83 commits that changed a
  skill's Markdown by 2026-12-28, 21 also changed the shared scripts. In a sandbox, with
  an update that renamed a `facts.py` topic in both and one skill's file locked, `/handoff` failed
  when only one of the two had been updated, and worked otherwise.
- A file of dev-home-toolkit's own shouldn't hold up the end user's rules and links. Setup already
  goes on without a rule file of theirs that it can't read.
- Nothing waits long: every skill command that syncs runs setup first, so the next one after the
  file can be read brings every copy up to date.

**Costs:** one file setup can't read holds back an update to all of the skills. When a copy can't be
written, or is a link that isn't setup's, setup reports it and goes on with the others, so an
update can still land in part.

**Options set aside:**

- Stopping setup there, as any other unexpected error does: the end user's rules and links wait
  too, and the skills already written can be newer than the scripts they share.
- Leaving out only the skill that can't be read: its old steps can run with new shared scripts,
  and Codex would lose the commands that skill pre-approves.
- Building this with the opt-in for end users' own skills
  ([0110: Generating end users' skills](0110-generating-end-users-skills.md)): no commit of its
  own, but the fault would stay until then.

**Look again if:** end users' own skills come to be generated (0110). They don't use the shared
scripts, so one that can't be read could be left out by itself.
