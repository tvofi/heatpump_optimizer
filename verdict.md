Fix review: merge 94646949ab49d53b37d2c9dd752f63d9ce4f0bc1

Round 1, full review. Merge base `ed93672c04138000de371b57df5c5c09f228bab3`, which was also main's tip. pending-ci: gate

## What was checked and holds

- **#4579, the deferred gate** (ev/deferred-gate.txt): I drove `automerge_check` at both ends with one stub API of my own, not the author's. With `gate` red and a second `ci.yml` run in progress or queued, both `--hold` and `--require-green` exit 1 at the merge base and 3 at the head. With that run completed, or with another required check red, both exit 1 at both ends, so a settled red still refuses.
- **`nightly.yml`**: exit 0 and 3 leave the open record pull request alone, anything else rebuilds it. The new `tests/entities.py` row runs that shell block under the runner's own flags for exits 0, 3, 1 and 2. No permission changes in either workflow.
- **#4580 and #4581** (ev/hazard-plant.txt): in a scratch repository, a committed script with a suffixless `sed -i`, a planted `HOME=` before `python3` and a raw `wc -l` string compare is refused on all three lines, although no diff adds them. This tree passes `--check --all`.
- **#4582**: `cancel` reads the run first and refuses a branch outside `ci-probe/`, another repository's run and a run that does not read back. The self-test's null cancels a probe's own run.
- **#4553**, by reading: the merged tree is graded before anything is minted, a failing grade refuses, and an undecidable one falls to the full prepr. A `prepr.sh` without the new mode is recognised first, so the flag is never taken for a body file.
- **#4551**: the scanner counts the escaped newline and the one ending an unterminated string.
- **#4575** (ev/discovery.txt): `agreement.mjs --only discovery` is ok at this head.
- **With the other open heads**: this head merged with #4888, #4889, #4890, #4891, #4892 and #4893 has no conflict, and both whole-tree checks this diff adds or widens (`discovery`, `shell_hazard.py --check --all`) pass on that tree.
- No budget, `VERSION`, manifest version, notes heading or claim file is touched.

## Self-tests run here (ev/self-tests.txt)

`ci_probe.py`: 64 checks, 0 failed. `text_ledger.py`: 20 checks, 0 failed. `shell_hazard.py`: ok.

## Notes

- Note: home-shim-reach: the rule does not follow a bare `HOME=x` statement, or later statements after `export HOME=`. The body and the module's own text both say so. Carry: dismissed: a stated limit of a check that otherwise fails closed
- Note: recarry-cost: a recarry whose diff owes the prepr self-test now pays for the whole of it in the merge seat. The body states it. Carry: dismissed: that run is the finding's repair

## Not run

- `record_row.py --self-test` was stopped at 55 s on a loaded machine with no failure printed: not run to completion.
- The self-tests of `app_push.sh`, `merge_train.py`, `agreement.mjs`, `prepr.sh`, `bus.sh`, `pr_args.sh`, `app_approve.sh`, `body_push.sh`, `heartbeat.sh` and `seat_venv.sh`: not run.
- The finders' harnesses and the body's mutants: not re-run.
- `tests/entities.py` and the full gate: not run. pending-ci: gate

RESULT deferred_gate_exit_base=1
RESULT deferred_gate_exit_head=3
RESULT settled_red_exit_head=1
RESULT planted_hazards_refused=3
