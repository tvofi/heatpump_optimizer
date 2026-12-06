Fix review: merge 715bda27f17bb882734afdf6248a9a7a1118fb15

bus-nonce: 98dc06f95b95d4888c466a2271659b0f

## Summary

Round 1 (first review of #4125; no --reviewed-head). Test-only diff: `tests/features_model.py` (4 new checks), 6 `killed_by` ledger entries for `custom_components/heatpump_optimizer/drift.py`, and `dev/programme/delivery/4125.md`. No `custom_components/` or `www/` line changes, so `cloud-setup.sh --kernels` and the D12 matrix do not apply. The body's statement that the D12 matrix is n/a holds: the checks drive the `Cusum` primitive alone.

## Evidence

- RESULT mutation proof at head (ev/mutants-head.txt, my own driver ev/mut.sh, which applies each body-named mutant to drift.py in turn and runs `PYTHONPATH=tests/hastub python3 tests/features_model.py`): NULL rc=0 `ALL 70 ... PASSED`. L228 CMP_BOUND rc=1 fails 2 of 70 (trip edge, release edge). L236 CMP_BOUND rc=1 fails 1 (release edge). L304 GUARD_OFF rc=1 fails 1 (untripped starvation). L310 RETURN_DEL rc=1 fails 1 (zero-hour first sight). Each fails on the check that names the reason the body states.
- RESULT tests-reverted control at merge base f6ac703681 (ev/mutants-base.txt): the same five mutants all rc=0 with `ALL 66 ... PASSED`, so every kill belongs to the new checks, and none of the four checks passes vacuously.
- RESULT drained pins (ev/drained-pins.txt): `stored_instant GUARD_OFF` (drift.py:112) takes `tests/debug_collect.py` from `ALL 194 ... PASSED` rc=0 to rc=1, with 6 FAIL/Error lines. `Cusum.update RETURN_DEL` (drift.py:240) takes `tests/typing_ruler.py` from `ALL 12 ... PASSED` to `1 of 12 ... FAILED` rc=1. Both match their `reason`.
- RESULT unpinned drift.py sites, `mutation_table.py --list <KIND> | grep 'UNPINNED .../drift.py' | grep -c .` (ev/unpinned.txt): base CMP_BOUND 2, GUARD_OFF 2, RETURN_DEL 2, others 0. Head: all 0. This matches the body's 6 -> 0 and its 6/6 kill rate.
- RESULT figures (ev/figures.txt): `closure.py select --diff f6ac703681` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out.`. `structure.py` prints `STRUCTURE RATCHET PASSED`. `mutation_table.py --normalize` leaves `git status --short` empty. `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`. `tests/features.py`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and `tests/golden/` are untouched (three-dot diff empty). Claim files are untouched and no fixture moves, so there is nothing for `env_drift.py --all` to reconcile.
- RESULT vacuous probe (ev/vacuous-probe.txt): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. The probe has no production lines to read for a test-only diff; the mutant runs above are the binding proof.
- RESULT metric earned (step 14): every new `killed_by` entry was reproduced by a mutant that fails under the head's tests and survives with them reverted. No budget, closure, INERT entry or golden moves.
- RESULT merge with main: `git merge-tree --write-tree origin/main <head>` rc=0, no conflict (ev/merge-tree.txt).
- RESULT CI: `merge_train.py classify 715bda27f17bb882734afdf6248a9a7a1118fb15 --pr 4125` printed `GREEN 715bda27f17bb882734afdf6248a9a7a1118fb15 pending: none red: none` rc=0 (ev/classify1.txt). The live check-runs list has 67 runs, every one success or skipped (ev/check-runs.txt). No owed red (ev/owed-reds.txt), so no `## Red checks` answer is owed. The body's `## Red checks: none` agrees.
- RESULT head: the PR API reads head 715bda27f17bb882734afdf6248a9a7a1118fb15, which is what I measured, and the body's `## Head` names it.
- `review_packet.py` refused `head-ready` because its classify read used GraphQL (HTTP 403 in this session). I re-read the live state over REST and ran classify directly, as above. The packet is in ev/review-packet.md.
- Finder's harness: none named. This is a mutation-pin group, and the finder's harness is the mutation table's UNPINNED listing, which I re-ran at both ends above.
- Forward-carry: none named in the body, and none owed.
