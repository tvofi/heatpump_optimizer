Fix review: merge 5f7c80ee43938923fb3a9a7f183bf756d5526ed8

bus-nonce: 36ed22c369186845683e1164c7e47da4

Round 2 review of PR #4175, a delta round over the reviewed head eba27052119b6359af7e883a5e5024ec35b02f2e (round 1: `blocked ... mutation-vacuous`, M13). Merge base 11409a606b93b5972910688360c0a1b252dcc870.

## Scope

The delta `git diff eba2705211 5f7c80ee43` is three branch commits (2c281c0131 and 3be6829498, test-only in `tests/features_inputs.py`; 474a44c90d, `translations/de.json` one string and `dev/audit/config/supported_installs.json` two declarations) plus seven merges of main. Every merge is git-resolved: `git merge-tree --write-tree <p1> <p2>` equals each merge's tree for all seven (`ev/merge_resolutions.txt`). The PR's own production diff (three-dot, `custom_components/`) at the two heads differs in only the de.json `heat_pump_cop_source` quote. Main's merged coordinator delta replaces `x.value if x.ok else None` with `.ok_value` (same behaviour) and adds no edit to `_fold_measured_cop`, `_freeze_facts` or the observe/fold ordering, so no widening is owed. The production delta is one translation string, so it puts no reviewed code at a non-obvious risk.

## Evidence

- Previous block resolved: the M13 hand mutant (`ev/m13_mutant.diff`, `CONF_COP_ENTITY` dropped from `_fold_measured_cop`'s `_learning_frozen` keys, coordinator.py:5299 at this head) on a `git archive` of the head: `tests/features_inputs.py` `1 of 65 FEATURE CHECKS (inputs) FAILED`, the new check "an unavailable, stale or missing COP sensor read through the input reader freezes the COP fold on its own key ...", with the mutant's result `{'unavailable': ('no_cop_reading', 0, 'unavailable:heat_pump_cop_entity', ['release', 'probe']), 'missing': (... 'missing_entity:...'), 'stale': (... 'stale:...') ...}` (`ev/m13_features_inputs.txt`). That is the reason the fix states: the freeze reason is present but the fold does not freeze on its key, so release and probe run and the tally stays 0. Null at the head: `ALL 65 FEATURE CHECKS (inputs) PASSED` (`ev/null_features_inputs.txt`). The check's own null arms (idle 0 refuses `no_cop_reading` unfrozen; a live reading folds) read the same at head and mutant, so the spies are not vacuous.
- The D12 row the block named is corrected in the body: the unusable cases (unavailable, stale, missing) freeze with `learners_frozen` and the tally; out-of-range readings refuse `no_cop_reading`. Both are pinned by the arms above.
- Kernels: `cloud-setup.sh --kernels python3 tests/features_inputs.py` at the head: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_features_inputs.txt`).
- `supported_installs.json`: `tests/doc_claims.py` in a worktree at the head `ALL 461 checks PASSED` (`ev/doc_claims_head.txt`). With the `<lambda> heat_pump_cop_sees_dhw` declaration removed: `2 of 461 checks FAILED`, `every options-field gate is a row's or a declared not-user-facing one [<lambda> heat_pump_cop_sees_dhw]` (`ev/doc_claims_gate_removed.txt`). The declaration is required, and the reasons match the gates (`when=` reveal on `CONF_COP_ENTITY`).
- de.json: the `„estimat“` quote matches de.json's style; CI's `tests / fast (3.14, 1/4)` (`tests/entities.py` D4-s3-07) is green at this head. This is cited from CI, not re-run.
- Vacuous probe (`proto/vacuous-probe`), base 11409a606b, the live PR body: `VACUOUS-PROBE: PASS -- 9 changed production file(s); rule A 0, B 0, C 0 (16 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- CI: `python3 tools/audit/seat/merge_train.py classify 5f7c80ee43938923fb3a9a7f183bf756d5526ed8 --pr 4175` exit 0, `GREEN 5f7c80ee43938923fb3a9a7f183bf756d5526ed8 pending: none red: none`, read twice (`ev/classify1.txt`, `ev/classify2.txt`). The packet's `tests / nightly-status` failure is outside the owed-reds set. The body's `## Red checks` answers the owed reds read at e3d6087fef (the two fast-lane reds fixed at 474a44c90d, `budget-raise-gate`, `gate`) and names `tests / mutation`.
- Merge with main: `git merge-tree --write-tree origin/main 5f7c80ee43` rc=0 at origin/main 8ce7daeccd (`ev/merge_tree.txt`).
- Structure: `python3 tests/structure.py` at the head reads `class_excess_loc=16941`, `max_class_loc=7599`, `module_excess_loc=21528`, which equal the body's figures at 474a44c90d (`ev/structure_head.txt`). The budget-raise gate is green at this head.
- Claims, VERSION, manifest and notes heading: the delta adds no claim-file or version edit. Round 1's three-dot check stands, and main's merges carry the manifest's version.
- Head: the live PR head is 5f7c80ee43938923fb3a9a7f183bf756d5526ed8 (REST `pulls/4175`), and the body's `## Head` names it.
- `tests / mutation` draws no mutant from this delta: it adds no production `.py` line. The only production-logic mutant at issue is the hand mutant M13 above.
- Round 1 harness figures (`dev/audit/harnesses/r11_cop_source.py`) are not re-taken. The delta changes no production line the harness reads (one translation string only), so they carry.

## Findings

- Note: root-cause-answered: the two fast-lane reds at e3d6087fef (D4-s3-07 de quote; doc_claims undeclared reveal gates) are answered in the body with the cheaper detector (the scoped gate the authoring seat did not run). That is noted, not checked further. Carry: dismissed: owed-red trigger answered in the body; the answer is root-cause.md's to judge
