# Claim one job of the round-12 queue

`<q>` is the queue named in your prompt.

1. `git fetch -q origin refs/heads/dispatch/q12-<q> && Q=$(git rev-parse FETCH_HEAD) && git ls-tree --name-only $Q`: files `<NNN>-<name>.md`.
2. Lowest number first, try `git push origin --force-with-lease=refs/heads/claim/q12/<name>: $Q:refs/heads/claim/q12/<name>`. The empty
   lease creates the ref only if it is absent. "Everything up-to-date" or a rejection means another seat holds it: try the next file.
   A `[new branch]` line means the job is yours. Claim one job only.
3. `git show $Q:<file>` is your full brief. Read all of it and follow it exactly.
4. If no job is free, end your turn at once.
