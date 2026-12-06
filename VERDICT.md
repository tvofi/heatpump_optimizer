Fix review: merge b5128c7290647d642d044dc26d8c5bd0954e53b2

bus-nonce: 58432aee7b6d73ee9066bf531a4ad769

Round: first review of #4143 (no reviewed head). Scope: tests/ and the mutation ledger only; no `custom_components/`, `www/`, VERSION, manifest, RELEASE_NOTES or golden path in the three-dot diff, so neither the kernel sweep nor a D12 matrix is owed (D12 matrix: n/a, no production line moves).

## Evidence

- RESULT head: PR #4143 head read back by REST as b5128c7290647d642d044dc26d8c5bd0954e53b2 before and after the review; `ev/HEAD.txt`.
- RESULT ci: `merge_train.py classify b5128c7290647d642d044dc26d8c5bd0954e53b2 --pr 4143` rc=0: `GREEN b5128c7290647d642d044dc26d8c5bd0954e53b2 pending: none red: none` (`ev/classify.txt`). The packet's `tests / nightly-status` failure is outside `merge_train.py owed-reds` (coverage-ratchet, fast (3.14), mutation, typing, validate-hacs), so it is owed no answer.
- RESULT merge: `git merge-tree --write-tree origin/main b5128c7290647d642d044dc26d8c5bd0954e53b2` rc=0, no conflict (`ev/merge-tree.txt`).
- RESULT mutation proof, step 1: each of the five spec mutants applied to a `git archive` copy of the head, `tests/features_surface.py` run under `PYTHONPATH=tests/hastub`: every one fails exactly 1 of 509, and the failing check is the one written for it (CONST 16, observe_bias CMP_BOUND >=, best_restore BOOLOP or, best_restore CMP_BOUND >, best_restore GUARD_OFF if False). NULL passes all 509. `ev/mutant-*.txt`, driver `ev/mut.sh.txt` (reviewer-built).
- RESULT adversarial extra mutants (reviewer's own): RING_SIZE = 9 killed by the ring-size check (taken 9, loaded 9); dropping `self.alarmed and` from the streak filter killed by the pre-alarm restore check. `ev/mutant-X_*.txt`.
- RESULT drained pins: best_restore RETURN_DEL and observe_bias RETURN_DEL each take `tests/typing_ruler.py` to 1 of 12 failed (NULL 12/12 pass); observe_bias GUARD_OFF `if not out_of_band` fails ten-plus features.py checks (drift rollback, #1936, #2258); from_dict GUARD_OFF fails the features.py loader-warning check. `ev/mutant-D_*.txt`.
- RESULT figures: unpinned snapshots.py sites by `mutation_table.py --list <KIND> | grep -c` read 9 at merge base c6e70c0b9c (BOOLOP 1, CMP_BOUND 2, CONST 1, GUARD_OFF 3, RETURN_DEL 2, CLAMP_DROP 0, RAISE_DEL 0) and 0 at the head, matching the body. snapshots.py is byte-identical between c6e70c0b9c and the head.
- RESULT cheap checks at the head (`ev/cheap-checks.txt`): vacuous probe `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`; `FEATURES FREEZE: HOLDS (0 refusal(s))`; `mutation_table.py --normalize` 0 retired keys with `git status --short` empty; `STRUCTURE RATCHET PASSED`; `env_drift.py --all` NO UNCLAIMED DRIFT and NO STALE FIXTURE over 56; `closure.py select` `MODE: SCOPED -- 3 script(s) run, 37 scoped out`.
- RESULT step 14: the ledger moves (five new killed_by files) are each earned: removing the new span (the base's features_surface.py) leaves the five mutants surviving there, since the only failing check under each mutant at the head is a new one.
- The body's merge base 8a9c9a5e5 predates the orchestrator's main merge (merge base now c6e70c0b9c); every figure was re-taken at c6e70c0b9c and holds.
- Finder's harness: this group's harness is the committed `tests/mutation_table.py` inventory and `mutant_run.py`; both re-run here at the head.

## Findings

none
