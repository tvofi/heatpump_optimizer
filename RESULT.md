VERDICT: NOT RUN

# ciproxy-batchc-fcc82e02-mutation: result (stopped early by orchestrator)

head=fcc82e023d7a9c2d1dcb7313f6e47c72653dde74
main=4c8394524d74a8aa1228baface554ea3921ca99e
merged tree=1a334f1c26 (merge of main into head)

Orchestrator command 1: STOP ("this head is no longer the one under test. Publish what you have and end.").
This record is partial: the one planned command ran and was refused; nothing else was planned.

Planned commands and rc:
- git fetch --unshallow --tags origin; fetch main and handoff-wip/r12-batch-c-work: rc=0 (ran)
- detached checkout of fcc82e023d: rc=0 (ran)
- git merge --no-edit 4c8394524d: first attempt rc=1 ("Unable to write index"), tree left clean; retry rc=0 -> 1a334f1c26 (ran)
- python3 tests/mutation_table.py --base 4c8394524d74a8aa1228baface554ea3921ca99e --max 0: rc=1 seconds=6 on the merged tree (ran, refused). Earlier run on the unmerged head: rc=1 seconds=7 (same refusal).
- Survivor triage and unpinned-site list: NOT RUN (the table refused before a survivor list was produced; the run was then stopped).

FAIL mutation_table: MUTATION TABLE REFUSED -- 735 unpinned site(s) against 524 at the ratchet base 4c8394524d74a8aa1228baface554ea3921ca99e, 253 of them added by this diff.
    The refusal names the cause: new guards, clamps, removable returns, doubled constants or comparison bounds without a recorded disposition.
    Its own hint: record them under killed_by or survivor_triage; `--pin-killed` records every one a driver kills.
    Only the first 40 lines of the tail follow in logs/mutation-merged.log.

Not run in this seat: the 735-site list beyond what the log prints, survivors, and the full per-site disposition. Not claimed: any PASS.
Logs: logs/mutation-merged.log (merged tree), logs/mutation-first-unmerged.log (earlier run on the unmerged head). Host paths replaced with <box-path>.
