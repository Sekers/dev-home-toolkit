Other sessions use dev-home at the same time, so a file there that you didn't change may be
someone's work in progress. Except for read-only commands, run git in dev-home only through
`{{TOOLKIT_DIR}}/sync.py`, which commits only the files you name and runs one sync at a time.
Never stage, commit, stash, or discard a file yourself.
