Fix review: merge 592147060b13bfb292174392c0c7c2bb1a8bcec1

bus-nonce: e78cd07cae021acb35794d504557badc
pending-ci: gate

## Evidence

- Scope: a delta round over 6e684980. That verdict had one finding, the `mutation-vacuous` block on M2_OBSERVE_WATER_METER_POWER_DROPPED (`coordinator.py:6648`). The branch's own commits since then are three test commits to `tests/features_inputs.py` (b95e0ab66, d86a38abc, 21abc136c) plus main merges. The own diff over `custom_components/` and `www/` at each head's merge base has 0 added or removed lines changed; only main's context lines differ (`ev/prod_interdiff.txt`). So no production delta, and nothing widens the scope (step 12).
- Previous block resolved: RESULT M2 KILLED. `coordinator.py:6648`'s `heat_energy.meter_of(self), self._measured_power,` became `None, None,`. `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` then reads `1 of 95 FEATURE CHECKS (inputs) FAILED`. The failing check is the new "the coordinator's cycle read weighs the sensor's readings into the counter span through observe_water ...", and every arm read `(None, True)` at the close (`ev/M2.txt`). Unmutated, it reads `ALL 95 FEATURE CHECKS (inputs) PASSED` (`ev/baseline.txt`).
- Two half-mutants of my own: RESULT M2a KILLED (meter only dropped to `None`: every arm loses the span, `ev/M2a.txt`). RESULT M2b KILLED (power only dropped to `None`: the power-only arm publishes `None`, the counter and both arms still publish 4.5, `ev/M2b.txt`). The check fails for the reason the fix states, the span's weighted mean not reaching `FlowCurveBias.span_cop`. M2 is the fix reverted at its call site, so no pinned check passes with the fix reverted.
- D12 rows of the new check: a power meter only, an electric counter only, both, neither, and the null control with no COP sensor. Each row's expected value is asserted.
- Kernels: `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_inputs.py` reads `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels.txt`).
- vacuous_probe (proto/vacuous-probe) at the head against its merge base reads `VACUOUS-PROBE: PASS -- 9 changed production file(s); rule A 0, B 0, C 0 (17 line revert(s), 0 hand-owed)` (`ev/vp.log`).
- Claims: `python3 tests/env_drift.py --all origin/main` reads `CLAIMED config_flow: 9 leaves moved`, `NO UNCLAIMED DRIFT: 56`, `NO STALE FIXTURE: 56` (`ev/env_drift.txt`). `tests/golden/claimed_drift.txt` is main's file plus the one `config_flow` line. `card_claimed_drift.txt` is byte-identical to main's.
- `python3 tests/structure.py` reads STRUCTURE RATCHET PASSED. The budget raise is not in the delta.
- VERSION, the manifest version and RELEASE_NOTES.md are untouched in the three-dot diff.
- Merge: `git merge-tree --write-tree origin/main 592147060b13` rc=0 (`ev/merge_tree.txt`).
- Head: the PR head is now dbfa223dad6c (`ci: merge main`). `review_carry.py 592147060b13 dbfa223dad6c` reads CARRY: 0 of 1 branch-only commits are non-merge (`ev/review_carry_head.txt`).
- CI: 592147060b13 has no check runs on the `check-runs` API, because CI moved to dbfa223dad6c. `merge_train.py classify` read `WAIT ... pending: gate red: none` at both heads for the whole polling window (`ev/classify_poll.txt`). `owed-reds` prints `tests / mutation`, `tests / typing`, `validate / validate-hacs`. None of them was red at either head when last read.
- Round: this is the PR's fifth review verdict (blocked eba27052, merge 5f7c80ee, seat-stopped e41f2537, blocked 6e684980, this one). From the fourth, `fix-review.md` owes a re-cut.
- review_packet render refused `head-ready` (classify reads the live head over GraphQL, and this session gets HTTP 403) and `moved-head` (dbfa223dad6c, answered above).
