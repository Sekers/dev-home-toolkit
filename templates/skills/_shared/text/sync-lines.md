- `OFFLINE`: GitHub couldn't be reached. When the line says dev-home may be behind, say
  {{phrase:what-it-keeps}} may be stale too. With one active copy, it says nothing should be
  missing instead, so don't call {{phrase:what-it-keeps}} stale. When the line is about
  dev-home-toolkit, say its updates weren't checked. Then continue.
- `SETTING`: dev-home is set to one active copy, but the sync brought in commits from
  another. Pass the line on, with its advice to run `/dev-home configure` if another copy is
  in use, and never change the setting yourself. Then continue.
- `LEFT`: leave the file alone. Another session may be editing it.
- `STALE`: nobody has touched the file for 15 minutes. Say what changed in it, then ask "Commit
  and push it?". On a yes, run
  `{{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py --message "sync: <what changed>" "<path>"`.
