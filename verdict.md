Fix review: merge 2a509d25d21a9efcc3d5ef687af64c525257b8e8

bus-nonce: 6d55f20aa7033d19515bd27a22f5f611
pending-ci: gate

## Scope

First round, full review. This is a root-cause record (`dev/audit/rca/r11-carries-open.md`), its scripts and outputs, one `rca` entry in `dev/audit/config/bugclasses.json`, and a delivery row. No `custom_components/`, test, tool or policy file changes (`ev/diffstat.txt`). `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so the contract is current.

## Findings

- The P1 control's body (`<scratch>/bodies/3945-disposed.md`, 4 of 5 carries keyed) and the replay bodies are not committed. The control's 4-of-5 figure could not be re-run exactly. A rebuilt control (3 keyed lines, the 3 carries whose text holds an 8-hex item) gives the same shape: main queues 3 marks and prints `nothing owed`, and the overlay queues 3 marks and owes only carry[3] and carry[4] (`ev/replay_*_control.rerun`). Paperwork only: the record's conclusion holds under the rebuilt control. Carry: dismissed: paperwork on an RCA record; the claim reproduces under a rebuilt control

## Evidence

- RESULT head: measured `2a509d25d21a9efcc3d5ef687af64c525257b8e8` (`ev/HEAD.txt`). The body names the authored head `757a1b33b9`, which this head merges.
- RESULT merge-tree: `git merge-tree --write-tree origin/main <head>` rc=0, with no conflict (`ev/merge_tree.txt`).
- RESULT version: `VERSION`, the manifest and `RELEASE_NOTES.md` are not in the diff.
- RESULT mutation: there is no production line to mutate. Mutant on the measured change: with the overlay's inserted block deleted, the 22 defect replays go from 22 owed to 0 owed (`ev/replay_mutant_defect.rerun`), so the replay detects the change.
- RESULT replay: the rebuilt cases from `build_cases.py 2a229c4189` match the committed `cases_defect.tsv` (22 rows) and `cases_null.tsv` (12 rows) on pr/group/commit. On main's `postmerge.py`, which is unchanged since `b34a7a2386`, the defect cases give owed=0 of 22 and the null cases owed=0 of 12. On the overlay they give owed=22 of 22 and owed=0 of 12. The overlay rebuilt by `make_overlay.py` from `b34a7a2386`'s postmerge is byte-identical to the committed `overlay/postmerge.py`. The bodies were stubbed (no DISPOSED line), which is faithful only where the real bodies hold none. Spot check: #3953's carry lines (`- Carry 0 (...): built here.`) do not match `DISPOSED` (`ev/disposed_3953.txt`). The figure `2 of 66` was not re-derived over all 66 bodies.
- RESULT figures: `census.py` and `timeline.py` at `2a229c4189` are byte-identical to `census.out` and `timeline.out` (35 pending, 25 issues, 9 groups). `dwell.py` matches except for 0.1 h on two open dwells, from my tip timestamp (46 moved, 40 implemented, 12 dismissed; n=23, closed=16, median 24.9 h). `r12_life.sh` shows not-started at `d31aebd826` (17:16) and absorbed at `29040db038` (00:02), which is 6.8 h. `round_name_proto.py` is identical: 25 ops, 1 refused, control passes. `run_proto.sh` was not re-run, because its inputs (`groups_prs.txt` and the bodies) are scratch.
- RESULT agreement: `python3 -I tools/policy/agreement_py.py --run` at the head gives `divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok` (`ev/agreement.rerun`). This confirms the body's repair of the earlier `wave-script` red.
- RESULT claims and goldens: the diff touches no fixture or claim file.
- Red checks: the body answers the earlier reds on `ba4b9a0cda` (`governance / wave-script`, `instrument-self-tests`), naming the cheaper detector (`prepr.sh`'s agreement run). `nightly-status` is not in `owed-reds` (`ev/owed_reds.txt`).
- CI: `merge_train.py classify` printed `WAIT ... pending: gate red: none` on every run from 16:06 to 16:38 UTC (`ev/classify.rc`, `ev/classify.txt`). There is no red at this head. `pending-ci: gate` is set above.
- The forward-carry is n/a by the body: there is no live owner of the postmerge/roster_lib/template seam. `carry_audit` at the head: 0 finding items (packet).
