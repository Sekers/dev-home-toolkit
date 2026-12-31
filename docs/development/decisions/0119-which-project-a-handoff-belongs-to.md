# 0119: Which project a handoff belongs to

**Built:** yes.

**Decision:** a handoff is filed by its project's address or folder
([0089: Where a handoff lives](0089-where-a-handoff-lives.md)), and a `project.json` beside it
records what tells the project apart when that changes. Three things use it: the search when
`/handoff` finds nothing, sharing one handoff between PCs, and `/dev-home check-handoffs`. Decided
by the developer on 2026-12-30.

**`project.json`** is written only by a script, and committed with the handoff. It holds only what
its project needs:

| Key | For | What it says |
| --- | --- | --- |
| `repo.host`, `repo.id` | a repo on GitHub | the server's address, such as `github.com`, and the repo's permanent ID there: GitHub's text ID (`node_id`), which `node` and `nodes` look up |
| `repo.keepWhenGone` | a repo that's gone from GitHub | `true` once the end user said to keep its handoff and never ask again |
| `folder` | a handoff under `pcs/` | the folder's path, resolved as 0089's hash resolves it, with `/`, and `~` for the home folder |
| `sharedHandoff` | a PC that uses another PC's handoff | that handoff's folder in dev-home. There's no `HANDOFF.md` beside this one |

- It has no version of its own: `handoffs/` has one layout version
  ([0068: Versions and layouts in dev-home](0068-versions-and-layouts-in-dev-home.md)), and the
  layout list for `handoffs/` names the file and its keys.
- It never says when it was written or by which PC, so two PCs that write a repo's file write the
  same text.
- The script asks GitHub for the ID when it creates or moves a handoff. When GitHub can't be reached
  or `gh` isn't signed in, it leaves the ID out, and `check-handoffs` adds it later. When the ID is
  already another handoff's, it creates nothing and names that one.

**When `/handoff` finds no handoff** at a project's path, a script looks for it, in place of the
agent listing every handoff:

1. `facts.py`, in the command's first call and with no network, looks for:
   - a `project.json` there with a `sharedHandoff`: that handoff is the project's, and when it has
     moved, dev-home's history says where
   - where dev-home's history says the handoff at this path moved to
   - the handoff under `pcs/` for this folder, for a repo just published
   - for a git repo, a handoff whose State line names a commit this clone has
   - for a folder outside git, a handoff under `pcs/` for a folder of the same name
2. With no match, the agent offers to create one, listing nothing.
3. With matches, `match_handoff.py`, which `prepare.py` runs in the same call once the facts are
   printed, says what each is, and what to ask and run. When the project and the match are both
   repos on GitHub, it compares their IDs, looking up by its address any that isn't saved:
   - the same: the agent offers to move the handoff or, when it already moved, to give this clone
     the new address
   - different: it's another repo, such as a fork, and the match is dropped
4. Any other match, or one GitHub couldn't be asked about, is only a clue. The agent shows where
   each folder is and on which PC, the handoff's first to-dos, and how many of the files it names
   are in this folder, and asks.

When a clone lacks the commit its handoff's State line names, and the handoff has an ID,
`match_handoff.py` compares the IDs too, before any `/handoff` command uses or changes the handoff.
The same means the clone is behind. Different means a new repo has the old name, so the agent asks
whether the handoff is still this repo's, as it is when someone deletes a repo and makes it again.
If it isn't, the agent offers to move it to its own repo's place, or to delete it when that repo is
gone, and to create a new one here.

**Sharing a handoff:** when a project's handoff goes under `pcs/`, and the match is another PC's,
the answers are the same folder, on both PCs; move the handoff here; and a different folder. For
the first, the handoff stays where it is, and this PC gets a `project.json` that points to it, until
the end user has it stop sharing. A script that moves a handoff updates what points to it, in the
same commit.

**`/dev-home check-handoffs`** looks at every handoff, only when it's run. It:

- offers to move the handoffs of renamed repos
- asks about each repo that's gone: delete the handoff, leave it for now, or keep it and never ask
  again ([0040: Answers to offers](0040-answers-to-offers.md); a reminder would do nothing, since
  the command runs only when asked). It calls a repo gone only when the account signed in to GitHub
  owns it
- asks whether a folder that's missing from this PC was moved or deleted, and names any other PC
  that uses its handoff, since a delete takes it from there too. It checks only this PC's folders,
  and none on a network
- names the handoffs that are for the same repo, and asks which one to keep
- lists up to ten handoffs not updated in 60 days, with each repo's last push
- adds the IDs that are missing, replaces those in GitHub's old format, and says what it couldn't
  check

One shared script moves handoffs for both skills. It stops when a handoff has uncommitted changes,
or when one already exists at the new place.

**Why:**

- An address isn't the project. GitHub redirects a renamed repo's old address only until a new repo
  takes the name; GitLab's redirects end the same way; and Bitbucket's and Azure DevOps' docs say
  each clone has to be given the new address. All four can look a repo up by its ID (their docs,
  read 2026-12-30), and GitHub's found a repo that had been renamed (tested the same day).
- The text ID, not the number: GitHub's REST API description has no lookup by number (read
  2026-12-30), though one answered.
- Every request asks for GitHub's new ID format, with the header `X-Github-Next-Global-ID: 1`.
  Without it, a repo from before that format gets its old ID, which GitHub is retiring
  ([its guide](https://docs.github.com/en/graphql/guides/migrating-graphql-global-node-ids), read
  2026-12-30), so one repo could have two, and the old one could one day read as a repo that's gone.
  `check-handoffs` replaces a saved old one.
- The host with the ID: an ID is unique only on its own server, and a project can be on any.
- Looking on this PC first: in one dev-home, 30 handoffs had been created and 8 moved, so nothing
  found mostly means a new project, which now costs no network call and no list. The commits found
  the right handoff in 15 of 20 clones, in about 27 ms, and dev-home's history answered in 26 to
  116 ms (measured 2026-12-30).
- `prepare.py` runs the comparison, not the agent: a check that keeps an agent from changing another
  repo's handoff shouldn't depend on the agent noticing a rare case, 1 of 505 `/handoff` starts on
  one PC (counted 2026-12-30). It also saves a turn, and a script for Codex to list in every
  session. `facts.py` still never uses the network.
- The IDs decide, never the commits: two repos that share history match each other's handoffs.
- Asking about a folder: two PCs can have unrelated folders with the same path. The files a handoff
  names are a clue too, not proof: with 16 handoffs, 0% to 69% of them were in the right repo, and
  none in 366 of 448 checks of a wrong one, but 67% in one closely related repo (2026-12-30).
- Pointing to a shared handoff works with any sync program, and with a folder reached through a
  network share or, later, WSL. It changes nothing on the PC that has the handoff.
- `~` keeps the end user's name out, and lets the same place match on two PCs.
- The command is the `dev-home` skill's, since every `/handoff` command is about one project. And
  `/handoff` takes free text, which could start with the command's word: 4 of 71 such requests in
  one PC's sessions started with "check".
- Skipping network folders: checking one on a share that was offline took 42 seconds.

**Costs:** a small file for each repo on GitHub and each folder under `pcs/`; about 0.4 to 0.6
seconds to compare IDs, only on a match, for a clone that lacks the State line's commit, or when a
handoff is created; and one question for each further PC that shares a folder. A wrong answer to it
mixes two folders' work in one handoff, which has to be sorted out by hand. On a host whose IDs
aren't looked up yet, a match by commit is always asked about.

**Options set aside:**

- One index of every project, for all of `handoffs/` or for each service: two PCs that each add a
  project conflict in it, a moved handoff or a renamed PC leaves rows behind, and it needs code to
  repair them.
- The ID in `HANDOFF.md`: agents rewrite that file, and dev-home-toolkit's data and the end user's
  content never share one
  ([0070: Who owns each file in dev-home](0070-who-owns-each-file-in-dev-home.md)).
- Folders named by ID: nobody could read them, and every `/handoff` would need the network.
- For the comparison: the agent running `match_handoff.py` as a command of its own (see "Why"); a
  shorter limit than the 60 seconds `gh` gets elsewhere, which could leave the check out on a slow
  connection; and skipping it when the sync couldn't reach GitHub, which would save next to nothing:
  with no network, `gh` fails within 0.1 seconds, and when a firewall drops the connection, after 21
  (measured 2026-12-30).
- Asking GitHub first whenever nothing is found: a request for every new project, and no help on
  another host.
- For a shared handoff: a `shared/` folder whose `project.json` lists each PC's folder (two PCs that
  join at once conflict, and so do a join and a PC's rename); a marker file in the folder itself (it
  writes in the end user's folders, where colleagues see it); and finding each sync program's folder
  (code for each one, and none for a network share).
- For the check: a `/handoff` command; a part of `/dev-home sync`, which would slow it and ask
  about deleting; a check in every `/handoff update`; and the name `handoffs`, which doesn't say
  that it offers changes.
- Offering to delete handoffs with no items: the only one found was for a repo in active use.

**Look again if:** dev-home needs to remember something about a project with no handoff, end users
share so many folders that a question for each PC is a burden, or a dev-home is used by more than
one person.
