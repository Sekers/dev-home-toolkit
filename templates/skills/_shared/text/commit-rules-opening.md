These rules say when you may change a file, and when you may commit and push it. They apply to
the files this skill works on in dev-home:
{{phrase:covered-files}}, and any file a sync lists as
`STALE`. For those, follow these rules rather than any rule written for the user's project repos.
Committing and pushing happen together, in one run of `sync.py`, so they're approved together.
