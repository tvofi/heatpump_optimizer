Fix review: merge 10cce3c1f543efa53a87eda836c887998440d182

bus-nonce: b4aa8cde879361c3bdd353f0ab690b7b
pending-ci: gate

Round 3 of this PR's review: a delta round over the reviewed head 9a417e05fb8108cdf001e6837508061a9926b2b5 (packet `## Review scope: delta`).

## Findings

- Follow-up: D12 row m7 (mapped role, cooling) is still not driven by a check; round 1's structural verification at `pump_arbiter.py:1364` stands, because the PR's own production diff is unchanged in this delta (ev/own_prod_diff_delta.txt). Carry: dismissed: structurally verified at pump_arbiter.py:1364, the flag path is m6's; carried over from rounds 1 and 2 unchanged

## Evidence

- HEAD reviewed: 10cce3c1f543efa53a87eda836c887998440d182 (ev/HEAD.txt). The REST read of #4223 printed the same head, state `open`. The PR body was read by REST.
- `review_carry.py 9a417e05fb 10cce3c1f5` printed `FRESH-REVIEW`. The PR's own delta is three test commits: 39c42aa1b5 (`tests/features_plan.py`, a new `future start, short hot water` row), 7df3aaacff and 4026e0c272 (`tests/features.py` census, arbiter fixtures and the `_solve_record` source pin), and 73af0d19cb (17 `tests/mutation_ledger/killed_by/` pins). The rest comes from main merges. Compared at both heads, the PR's own `custom_components/` diff differs only in the card's hunk-context lines that main moved (ev/own_prod_diff_delta.txt). There is no production delta, so the review is not widened.
- Round-2 block 1 is resolved. On a `git archive` copy of the head with `duty_switch.py:662`'s third disjunct disabled (`< 0.0` -> `< -1e9`, ev/M7_mutant.diff), `env PYTHONPATH=tests/hastub python3 tests/features_plan.py` printed `1 of 188 FEATURE CHECKS (PLAN SEAM) FAILED`, rc=1. The failing check is `#3529 m3/m8`, with `'future start, short hot water': 'space'`, where the head expects `dhw`. So the check fails for the reason the fix states. The unmutated head printed `ALL 188 FEATURE CHECKS (PLAN SEAM) PASSED`, rc=0 (ev/features_plan_m1.txt, ev/features_plan_head.txt).
- Round-2 block 2 is resolved. `vacuous_probe.py --head 10cce3c1f5 --base <merge-base> --body <PR body>` printed `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt). I re-ran the body's line-revert claim myself: reverting `coordinator.py:6190`'s `solve_fields` call to its base text (ev/M_coord6190_revert.diff) made `features_plan.py` fail 1 of 188 checks, on `#3529: the coordinator hands a scheduled solve the observed charge ...` with `'charge observed': False` (ev/features_plan_m2_coord6190.txt).
- A spot check of one of the 17 new pins: `_current_leg.CMP_BOUND.f0fae033` (`< 0.0` -> `<= 0.0`) made `features_plan.py` fail 1 of 188 checks, on `a charge observed from this very instant is kept (age 0)` (ev/features_plan_m3_cmpbound.txt). This matches the pin's `killed_by`. I did not re-run the other 16 pins. CI's `tests / mutation` lane reads them.
- `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py` at the head printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels_features_plan.txt).
- `git merge-tree --write-tree origin/main 10cce3c1f5` returned rc=0: the head merges cleanly, and origin/main is the merge base 2ebc53eb34 (ev/merge_tree.txt).
- Red checks: the body's `## Red checks` answers `tests / fast (3.14, 3/4)`, `tests / coverage-ratchet`, `tests / mutation` and `budget-raise-gate / budget-raise-gate`. Each is in the `owed-reds` set (ev/owed_reds.txt). This seat checked that each red was answered, not the answers themselves. The `tests/features.py` figure `ALL 6462 FEATURE CHECKS PASSED` was not re-run here. It rests on CI's `tests / fast` shards at this head, per the ruling to cite CI's heavy runs.
- CI at this head: `merge_train.py classify 10cce3c1f5 --pr 4223` was polled every 90 s (ev/classify.txt). After about 30 minutes it still printed `WAIT 10cce3c1f543efa53a87eda836c887998440d182 pending: gate red: none` (rc 3, last run 18:33:55Z), so the verdict carries `pending-ci: gate`. A red at this head voids it at the relay. `budget-raise-gate` is red by design until an approving review lands, which follows this verdict.
- `review_packet.py render` refused `head-ready`/`required-red` because its live-head read uses GraphQL, which this seat cannot reach. The packet was still written. I confirmed the head by REST and re-read CI through classify.
- Seat comms: init ran (`resumed 735c05acf11a`), the heartbeat loop ran under Monitor, and ckpt and inbox ran with no commands received.
