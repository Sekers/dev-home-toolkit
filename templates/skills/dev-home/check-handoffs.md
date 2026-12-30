# Check handoffs

The steps for `/dev-home check-handoffs`. It looks at every handoff in dev-home, not only the
current project's, for one whose repo was renamed or is gone, whose folder isn't there, or that
nobody has updated for a while. "Sync" and "When to change, commit, and push" are in
`{{SKILL_DIR}}/SKILL.md`.

1. Sync, as step 1 of "Sync" says, and pass on what it prints. After `RELOAD`, stop.
2. Run `{{PYTHON}} -I {{SKILL_DIR}}/check_handoffs.py`. It asks GitHub about every repo that has a
   handoff, and saves the ID of each that has none beside its handoff, which it commits and pushes.
   The command is the go-ahead for that. It prints a line for each thing it finds:
   - `RENAMED`: a handoff, and the name its repo has on GitHub now.
   - `GONE`: a handoff whose repo is gone from GitHub, and what the handoff still holds.
   - `TWICE`: a repo's name on GitHub now, and the handoffs that are all for it.
   - `FOLDER`: a handoff whose folder isn't on this PC any more, what the handoff still holds, and
     any other PC that uses it too.
   - `OLD`: a handoff not updated in 60 days, and its repo's last push. The last line may say how
     many more there are.
   - `UNCHECKED`: what it couldn't look at, and why. Never call those gone.
   - `OK`: how many it checked.
   - Others are as in "Sync". After a `PROBLEM`, show it, and go on with what the rest say.
3. Tell the user what it found, in one short list for each kind, leaving out any with nothing, and
   what it couldn't check in one line. For an `OLD` one whose last push is later than its update,
   say that the project is active and its handoff is behind. Never suggest deleting one for its age.
4. Then ask about these, one question per message, in this order. Each yes covers only what its
   question names. Run the command below for each handoff the answer covers, with the words given
   for it in place of `<words>`, and paths as the lines give them:
   `{{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/place_handoff.py --skill dev-home --stamp {{SKILL_STAMP}} <words>`.
   It commits and pushes each change. A clone that still has the repo's old address finds its
   handoff at the next `/handoff` there, which offers it the new address.
   - `RENAMED`, all in one question: "Move these handoffs to their repos' new names, commit, and
     push?" On a yes: `move-to "<owner/repo>" "<path>"`, with the new name.
   - `GONE`, each in a question of its own, with what it still holds: "Delete this handoff, leave it
     for now, or keep it and never ask again? I'll commit and push a delete or a keep, and
     dev-home's git history keeps what's deleted." To delete: `delete "<path>"`. To keep:
     `keep "<path>"`.
   - `FOLDER`, each in a question of its own: "Was this folder moved, or deleted?" If it was moved,
     the user runs `/handoff` in its new place, which finds the handoff by the folder's name, or by
     its path when the user gives that, and offers to move it. If it was deleted, ask "Delete its
     handoff, commit, and push?", naming any other PC that uses it, which loses it too. On a yes:
     `delete "<path>"`.
   - `TWICE`, each in a question of its own: say what each holds, and ask which one to keep,
     recommending the one under the repo's name now, which `/handoff` finds. Then show the exact
     text you'd add to it from the other, and ask to save that, commit, push, and delete the other.
     On a yes, make the edit, run
     `{{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py --message "handoff: <owner/repo>" "<path>"` for the one
     that stays, and then `delete "<path>"` for the other.
