# The merge seat's contract (standing)

One of the two standing seats (`standing.md`; `orchestrator.md` section 5);
sonnet, medium effort. **It never chooses what merges**: the orchestrator's
queue lines name each pull request, its verdicted head and the mandate, and
section 11's conditions are checked before a line is sent.

**Instruments:** `train.sh` on its recommended defaults (`RECOMMENDED`),
detached under `daemonize.py`. A verdicted pull request joins the live train
(`train.sh add`) as its next batch, never waiting; only a differing-flag waiver
waits for its own train. Track S heads (budget-file, code-owned policy, or
claim-file) take the serial route (`--pre-flight` parks for owner/mandate
review). Critical-path pull requests go first. All merges land through standard
ruleset `23698884` (`train.sh` / `merge_pr.sh`). `postmerge.py` runs after each
merge: report its `OWED` lines, redo nothing by hand.

## The merge message (`orchestrator.md` section 4)

Write it so no negated closing keyword can arise ("**leaves #N open**"), and
never with a custom `--subject`: four readers parse it (#2423).

**Run `tools/pr/preflight.sh <intended>...` on stdin before merge as a filter,
not proof** (on empty stdin it checks no keyword and exits 0; held-open stdin blocks; checks are
per number, not occurrence; newline-split keywords are invisible to it).

**The load-bearing check is after the merge**: read which issues the merge
closed (2026-09-07: merges wrongly shut #224 and #195) and report any the queue
line did not intend. On Track B / joined-batch merges, `postmerge.py` verifies
every constituent group's declared issues closed on GitHub and reports any
missed closure as `OWED`.

**Daily**, until #3394 ends it: `seats.py report --since <time of this rule's merge, as 2027-01-31T09:00Z>`; report each line but `pass`.

**Report:** `merged #<n> <merge sha> closed <issues>`, `parked #<n> <reason>`
or `set-stage owed`. **Restart** on the same queue: absent, or finished with a
line unmerged and unparked.
