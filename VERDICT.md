Fix review: merge e0cfca0e5af5a39d45b1f6c407dfea9a8b2048d5

bus-nonce: 93208ff6eff0c9bf3a760017da72188d

## Summary

Round 3. This is a delta review at e0cfca0e5a, measured against the `merge` verdict at cdf1ffdfd2 (probe/rev-3988-9ee0324e, round 2). The delta is one commit: e0cfca0e5a, a merge of main d507c2ac6a into cdf1ffdfd2. `review_carry.py cdf1ffdfd2 e0cfca0e5a` prints FRESH-REVIEW because the merge is not automatic. Its one hand resolution is in `tests/guard_pins.py`: in `main()`, it keeps both main's `_hold_hour_pins` loop and this PR's `_lrn_pins` loop (ev/resolution-vs-auto.diff). Every other path matches git's automatic merge of the two parents.

The PR's own three-dot diff against its merge base matches the diff at cdf1ffdfd2 line for line. Only hunk offsets, blob ids and that context change (77 files, 1603+/81- at both heads). The delta writes nothing under `custom_components/`, so the review does not widen (step 12).

The dispatch brief at 03392b42b1 (PROMPT.md) names the earlier head cdf1ffdf and nonce 9ee0324e. This seat followed the firing prompt instead, which names head e0cfca0e (equal to the PR head read from the API) and nonce 93208ff6.

## Findings

- Note: root-cause-unanswered: gate: `gate` attempt 1 at this head (job 142483525983, run 46600874259) concluded failure with `FAIL run(s) [46600871363] at this head are still being judged; their gate decides` (ev/gate-attempt1-tail.log). This is the gate's own ordering refusal while the sibling CI run was in progress, not a defect in the diff. Attempt 2 (job 142507801011) is success. The body's `## Red checks` covers the reds at 0ca71954a8 and does not name this one. Carry: dismissed: a transient ordering refusal of the gate aggregate, cleared on re-run at the same head, with no defect to root-cause

## Evidence

- RESULT head: the PR head read from the API before and after the review is e0cfca0e5af5a39d45b1f6c407dfea9a8b2048d5 (ev/HEAD.txt). The body's `## Head` section names this SHA (step 7).
- RESULT merge: `git merge-tree --write-tree origin/main e0cfca0e5a` exits 0 at origin/main 32a92978692f. The ledger driver printed `LEDGER-MERGE: resolved tests/closures.json` (ev/merge-tree.txt).
- RESULT resolution: comparing `git merge-tree` of cdf1ffdfd2 and d507c2ac6a with e0cfca0e5a shows that only `tests/guard_pins.py` differs (2+/5-). That difference is the removed conflict markers, with both loops kept (ev/resolution-vs-auto.diff, ev/delta_guard_pins.diff).
- RESULT guard pins at head: `env PYTHONPATH=tests/hastub python3 tests/guard_pins.py` printed `ALL 295 GUARD PIN CHECKS PASSED` in 11.1 s with rc=0. At cdf1ffdfd2 it was 285; the 10 added checks come from main's `_hold_hour_pins`, which still runs after the union (ev/guard_pins-at-head.log).
- RESULT doc_claims at head: `tests/doc_claims.py` printed `ALL 447 checks PASSED` with rc=0. This confirms that the round-1 ratchet block stays resolved after the merge (ev/doc_claims-at-head.log).
- RESULT CI: `merge_train.py classify e0cfca0e5a --pr 3988` printed WAIT (pending: gate) for 5 polls, then `GREEN e0cfca0e5af5a39d45b1f6c407dfea9a8b2048d5 pending: none red: none` at 08:40:53Z (ev/classify.log, ev/classify.txt).
- RESULT untouched: the three-dot diff at this head touches nothing under `custom_components/`, `VERSION`, `RELEASE_NOTES.md`, `tests/golden/` or any `*budgets.json`.
- Carried from round 2 and not re-run by this seat: the mutation proof (34/34 KILLED), the reviewer mutants, the ledger runs (38 sites/34 KILLED, 41/40, 2/2), and the part-F counts. Those results stand because the PR's own diff is unchanged. Round 2's two notes (stale-body kill table; the residual `damp <= 1e-3` mutant) were dismissed there and still apply unchanged.
